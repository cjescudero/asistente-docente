"""Read-only cross-check of historical forms. Never create a purported snapshot."""
import hashlib
import json
import re
from decimal import Decimal
from pathlib import Path

from .gift import parse_gift
from .legacy_gift import parse_legacy_gift
from .legacy_links import _dependency
from .project import _safe_path, _unique_json
from .quiz_language import model_options


def require(ok, message):
    if not ok:
        raise ValueError(message)


def _json(raw):
    obj = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_unique_json)
    require(isinstance(obj, dict), "JSON object required / Se requiere objeto JSON")
    return obj


def _decimal(value):
    require(isinstance(value, str) and re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?", value),
            "Número heredado inválido / Invalid legacy number")
    return Decimal(value)


def _percentage(raw):
    require(isinstance(raw, str), "weight")
    if raw.startswith("%"):
        require(raw.endswith("%") and len(raw) > 2, "weight delimiters")
        raw = raw[1:-1]
    else:
        raw = raw.removesuffix("%")
    return _decimal(raw)


def _masked(raw):
    text = raw.decode("utf-8-sig").replace("\r\n","\n")
    groups = {}
    # GIFT titles are local to a single category in this historical format.
    pieces = re.split(r"(?m)(?=^[ \t]*\$CATEGORY:)", text)
    for part in pieces:
        if all(not line.strip() or line.lstrip().startswith("//") for line in part.splitlines()):
            continue
        require(part.lstrip().startswith("$CATEGORY:"), "Falta categoría / Missing category")
        rows = parse_gift(part)
        require(rows and rows[0]["category"] not in groups, "Categoría vacía o repetida / Empty or duplicate category")
        groups[rows[0]["category"]] = rows
    return groups


def _plain(text):
    paragraph = re.fullmatch(r"<p>\s*([^<>]+?)\s*</p>", text, re.I)
    return paragraph[1] if paragraph else text


def _question(q, bank, masked, n, language):
    src = bank[q["source_name"]]
    require(type(q["question_number"]) is int and q["question_number"] == n, "question_number")
    require(src["category"] == q["source_category"], "source_category")
    for field in ("prompt", "id"):
        require(re.fullmatch(r"(?:Pregunta|Question)\s+0*" + str(n), _plain(masked[field])), field)
    require(not masked.get("feedback") and not any(o.get("feedback") for o in
            masked.get("options", masked.get("numerical", []))), "Unexpected masked feedback")
    result = dict(number=n, source_id=src["id"], type=src["type"], reference=masked["id"])
    options = q["option_mapping"]
    require(isinstance(options, list), "option_mapping")
    if q["type"] == "numerical":
        require(not options and src["type"] == masked["type"] == "numerical", "numerical")
        for record in (src, masked):
            values = record["numerical"]
            require(len(values) == 1 and values[0]["weight"] == 100, "numerical weight")
            for key, name in (("value","numeric_answer"), ("tolerance","numeric_tolerance")):
                require(_decimal(q[name]) == Decimal(str(values[0][key])), name)
        result["numerical"] = src["numerical"]
        return result
    tf = q["type"] == "truefalse"
    require((tf and src["type"] == "truefalse") or
            (q["type"] == "choice" and src["type"] in ("single","multiple")), "type")
    require(masked["type"] == ("single" if tf else src["type"]), "masked type")
    originals = model_options(src, language)
    require(2 <= len(options) == len(originals) == len(masked["options"]) <= 26, "option count")
    result["options"] = []
    used = set()
    if tf:
        by_label = {entry["label"]: entry for entry in options}
        labels = [_plain(o["text"]).split()[-1] for o in masked["options"]]
        require(len(options) == 2 and set(by_label) == set(labels) == {"A","B"}, "TF labels")
        options = [by_label[label] for label in labels]
    for pos, (entry, visible) in enumerate(zip(options, masked["options"])):
        label = entry["label"] if tf else chr(65 + pos)
        index = entry["source_index"]
        require(type(index) is int and 1 <= index <= len(options) and index not in used, "source_index")
        used.add(index)
        original = originals[index-1]
        require(entry["label"] == label and _plain(visible["text"]) in (label,"Respuesta "+label,"Answer "+label), "label")
        if tf:
            require(type(entry["is_correct"]) is bool, "is_correct")
            weight = 100 if entry["is_correct"] else 0
        else:
            kind, raw = entry["kind"], entry["weight"]
            require(kind in ("=", "~"), "kind")
            weight = 100 if kind == "=" else 0
            if raw is not None:
                weight = _percentage(raw)
            require((kind == "=") == (src["type"] == "single" and weight == 100), "kind/weight")
        require(Decimal(str(original["weight"])) == weight == Decimal(str(visible["weight"])), "weight")
        result["options"].append(dict(label=label, source_index=index-1,
                                      text=original["text"], weight=original["weight"]))
    return result


def read_legacy(path, base, evidence=None):
    """Return an ephemeral model view, original bank and provenance report."""
    require(base is not None, "Indica la raíz comprobada del conjunto / Provide --legacy-base")
    base = Path(base).expanduser().absolute()
    path = Path(path).expanduser().absolute()
    require(base.is_dir() and not base.is_symlink() and path.is_relative_to(base), "Invalid --legacy-base")
    base, path = base.resolve(), base.resolve() / path.relative_to(base)
    hashes = {}

    def read(name):
        relative = _dependency(name)
        file = _safe_path(base, relative)
        require(file.is_file() and file.stat().st_nlink == 1, f"Ausente o inseguro / Missing or unsafe: {relative}")
        raw = file.read_bytes()
        hashes[relative] = hashlib.sha256(raw).hexdigest()
        return raw

    try:
        data = _json(read(path.relative_to(base).as_posix()))
        require("schema_version" not in data and "models" not in data and
                isinstance(data["versions"], list) and data["versions"], "Invalid legacy versions")
        proof = _json(Path(evidence).read_bytes()) if evidence is not None else {}
        language = proof.get("language", "es")
        require(language in ("es","en"), "language")
        bank = parse_legacy_gift(read(data["input"]).decode("utf-8-sig"), language=language)
        by_id = {row["id"]: row for row in bank}
        require(len(bank) == len(by_id) > 0, "Invalid source IDs")
        models, gifts, categories, slugs, pdfs = [], {}, set(), set(), set()
        for version in data["versions"]:
            require(isinstance(version["version_name"],str) and version["version_name"].strip(), "version_name")
            slug, category = version["version_slug"], version["moodle_category"]
            require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*",slug) and slug.casefold() not in slugs, "version_slug")
            slugs.add(slug.casefold())
            require(category and category not in categories, "moodle_category")
            categories.add(category)
            gift = _dependency(version["gift_path"])
            if gift not in gifts:
                gifts[gift] = _masked(read(gift))
            require(category in gifts[gift], f"{slug}: moodle_category / {category}")
            slots = gifts[gift].pop(category)
            rows = version["questions"]
            require(isinstance(rows,list) and len(rows) == len(slots) > 0, f"{slug}: question count")
            pdf = _dependency(version["pdf_path"])
            extras = proof.get("extra_pdfs", {}).get(slug, [])
            require(isinstance(extras, list), "extra_pdfs")
            for name in [pdf, *extras]:
                name = _dependency(name)
                require(name not in pdfs and read(name).startswith(b"%PDF-"), f"PDF: {name}")
                pdfs.add(name)
            questions = []
            for n, (row, slot) in enumerate(zip(rows, slots), 1):
                try:
                    questions.append(_question(row, by_id, slot, n, language))
                except (KeyError, ValueError, TypeError, AttributeError) as exc:
                    raise ValueError(f"{slug} · {n}: {exc}") from exc
            models.append(dict(id=slug,name=version["version_name"],language=language,
                               moodle_category=category,questions=questions,files=dict(gift=gift,pdf=pdf)))
        require(not any(gifts.values()), "Categorías sobrantes / Unexpected categories")
        audit = dict(sha256=hashes, verified=False, required=[
            "Contrastar banco archivado, manifiesto, GIFT y PDF distribuidos con evidencia independiente. "
            "Confirmar orden, textos, opciones y categorías / Compare archived bank and issued files independently. "
            "Provide --legacy-evidence (sha256, attestation, language)."])
        if evidence is not None:
            require(set(proof) <= {"sha256","attestation","language","extra_pdfs"}
                    and set(proof.get("extra_pdfs",{})) <= {m["id"] for m in models}, "Unexpected evidence fields")
            require(isinstance(proof["attestation"], str) and proof["attestation"].strip()
                    and proof["language"] == language, "attestation / language")
            require(isinstance(proof["sha256"], dict), "sha256")
            mismatch = sorted(k for k in set(hashes) | set(proof["sha256"])
                              if k not in hashes or hashes[k] != proof["sha256"].get(k))
            require(not mismatch, "Contrastar huellas / Check sha256: " + ", ".join(mismatch))
            audit.update(verified=True, required=[], attestation=proof["attestation"],language=language)
        return {"models":models}, bank, audit
    except (KeyError, TypeError, AttributeError, IndexError, ArithmeticError) as exc:
        raise ValueError(f"Contrastar manifiesto o evidencia / Check legacy fields: {exc}") from exc
