"""Offline cross-check of one printed form's Moodle import and observed slot order."""
from __future__ import annotations

import hashlib
import json
from itertools import zip_longest
from pathlib import Path

from .cuestionarios import moodle_gift, reference
from .feedback import _check_question
from .gift import parse_gift


def check_moodle(manifest_path, model_id, order=None, *, legacy_base=None, legacy_evidence=None):
    """No login or remote state. Observations must come from the quiz, not the bank."""
    original_path = Path(manifest_path)
    manifest_path = original_path.resolve()
    directory = manifest_path.parent
    base = directory.parent if directory.name == "_datos_internos" else directory

    def local_file(relative):
        path = (directory / relative).resolve()
        if Path(relative).is_absolute() or not path.is_relative_to(base) or not path.is_file():
            raise ValueError("Archivo ausente o fuera del cuestionario / Missing or external quiz file")
        return path

    manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    legacy = None
    if isinstance(manifest, dict) and "versions" in manifest and "schema_version" not in manifest:
        from .legacy_quizzes import read_legacy
        manifest, questions, legacy = read_legacy(original_path, legacy_base, legacy_evidence)
        bank = {q["id"]: q for q in questions}
    elif legacy_base is not None or legacy_evidence is not None:
        raise ValueError("Se esperaba un manifiesto heredado / Expected legacy manifest")
    if not isinstance(manifest, dict) or not isinstance(manifest.get("models"), list):
        raise ValueError("Faltan modelos / Missing models")
    models = manifest["models"]
    matches = [model for model in models if model["id"] == model_id]
    if len(matches) != 1:
        raise ValueError("Modelo desconocido o repetido / Unknown or duplicate form")
    model = matches[0]
    if sum(m["moodle_category"] == model["moodle_category"] for m in models) != 1:
        raise ValueError("Categoría duplicada / Duplicate category")
    if legacy is None:
        raw = local_file(manifest["bank_snapshot"]).read_bytes()
        if hashlib.sha256(raw).hexdigest() != manifest["bank_sha256"]:
            raise ValueError("Banco congelado alterado / Changed bank snapshot")
        bank = {q["id"]: q for q in parse_gift(raw.decode("utf-8-sig"))}
    slots = []
    for n, question in enumerate(model["questions"], 1):
        if question["number"] != n:
            raise ValueError("Numeración discontinua / Non-consecutive numbering")
        _check_question(question, bank[question["source_id"]], model["language"])
        slots.append({"position": n, "reference": question["reference"] if legacy else reference(model_id, n), "type": question["type"],
                      "labels": [o["label"] for o in question.get("options", [])]})
    gift = Path(model["files"]["gift"]) if legacy else local_file(model["files"]["gift"])
    if legacy is None:
        text = gift.read_text(encoding="utf-8-sig")
        # Previously issued quizzes may have a separate file for each form.
        group = [m for m in models if m["files"]["gift"] == model["files"]["gift"]]
        if not slots or text != moodle_gift(group):
            raise ValueError("GIFT distinto del modelo generado / GIFT differs from generated form")
    differences = []
    if order is not None:
        for i, (expected, observed) in enumerate(zip_longest((s["reference"] for s in slots), order), 1):
            if expected != observed:
                differences.append({"position": i, "expected": expected, "observed": observed})
    status = "unverified" if legacy and not legacy["verified"] else "ok"
    return {**({"legacy": legacy} if legacy else {}), "status": "mismatch" if differences else status, "model": model_id,
            "name": model["name"], "category": model["moodle_category"], "gift": gift.name,
            "slots": slots, "order_checked": order is not None, "differences": differences,
            "moodle_verified": False}


def check_feedback(config, report, model_id, before, upload, after=None, *, reviewed_edits=False):
    """Compare the teacher-reviewed subset with the audit and full gradebook exports."""
    from .feedback import _number, _read_csv

    profile = json.loads(Path(config).read_text(encoding="utf-8-sig"))["gradebook"]
    audit = json.loads(Path(report).read_text(encoding="utf-8-sig"))
    if audit["status"] != "ok" or hashlib.sha256(Path(before).read_bytes()).hexdigest() != audit["gradebook_sha256"]:
        raise ValueError("Repetir el cruce con el libro vigente / Rebuild with the current gradebook")
    if audit.get("gradebook_profile", profile) != profile:
        raise ValueError("El perfil ha cambiado / Gradebook profile changed")
    fields = [profile[name] for name in ("identifier_column", "grade_column", "feedback_column")]
    model_field = profile.get("model_column")
    if len(set(fields)) != 3 or model_field in fields or (not model_field and profile["default_model"] != model_id):
        raise ValueError("Perfil o modelo incorrecto / Wrong profile or form")

    def read(path, minimal=False):
        header, rows, _ = _read_csv(Path(path), profile.get("delimiter"))
        if minimal and set(header) != set(fields):
            raise ValueError("El CSV debe contener solo ID, nota y comentario / Expected only ID, grade and feedback")
        values = {}
        for line, row in rows:
            cells = dict(zip(header, row))
            if not minimal and model_field and cells[model_field] != model_id:
                continue
            key, grade, comment = (cells[f] for f in fields)
            if not key or key.strip() != key or key in values:
                raise ValueError(f"Identificación ambigua / Ambiguous ID ({line})")
            values[key] = (grade, comment)
        return values

    original = read(before)
    changes = read(upload, minimal=True)
    allowed = {r["identifier"]: r for r in audit["audit"] if r["model"] == model_id and r["after"].strip()}
    if not changes or not changes.keys() <= allowed.keys() or not changes.keys() <= original.keys():
        raise ValueError("Sin detalle verificado para la carga / Missing verified detail for upload")
    replacements = edits = 0
    for key, (grade, comment) in changes.items():
        previous = original[key]
        _number(grade)
        if (grade != previous[0] or grade != allowed[key]["grade_preserved"]
                or previous[1] != allowed[key]["before"] or not comment.strip() or comment == previous[1]):
            raise ValueError("Nota alterada o comentario vacío o sin cambios / Changed grade or empty or unchanged feedback")
        replacements += bool(previous[1].strip())
        edits += comment != allowed[key]["after"]
    if edits and not reviewed_edits:
        raise ValueError("Revisar comentarios que difieren del informe / Review comments differing from the audit")
    if after is not None and read(after) != {**original, **changes}:
        raise ValueError("Diferencias tras importar / Unexpected changes after import")
    return {"status": "ok", "model": model_id, "rows": len(changes),
            "replaced_comments": replacements, "edited_comments": edits, "after_checked": after is not None,
            "upload_sha256": hashlib.sha256(Path(upload).read_bytes()).hexdigest()}
