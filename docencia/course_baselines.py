"""Evidencia docente por convocatoria. Solo una captura explícita puede escribirla."""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import stat
import tempfile
from pathlib import Path, PurePosixPath

from . import catalog, coherence, project, spaces
from .organization import _rename_new, _space


def _identifier(value):
    # También se usarán como nombres de archivo en otros equipos.
    if (not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}", value)
            or re.fullmatch(r"con|aux|nul|prn|com[0-9]|lpt[0-9]", value, re.I)):
        raise ValueError("Identificador no portable / Invalid portable identifier")
    return value


def _relative(value):
    name = project._relative(value)
    if name != value or any(":" in p or p.endswith((" ", ".")) for p in PurePosixPath(name).parts):
        raise ValueError("Ruta no canónica / Non-canonical path")
    return name


def _regular(root, relative):
    file = project._safe_path(root, _relative(relative))
    st = file.lstat()
    if not stat.S_ISREG(st.st_mode) or catalog.unreadable_entry(st):
        raise ValueError("Se requiere un archivo local sin enlaces / Expected a local unlinked file")
    return file


def _policy(root):
    config = project.load_project(root)
    if config["structure"] != "curso-v4":
        raise ValueError("Se requiere curso-v4 / Requires curso-v4")
    return {**config, "sources": spaces.corpus_policy(root, config)}


def _permitted(config, data, name):
    """Una ruta explícita no amplía la selección de la wiki ni levanta exclusiones."""
    path = PurePosixPath(_relative(name))
    internal = path.parts[-2:] == (project.INTERNAL_MATERIAL_DIR, "manifest.json")
    base = path.parent.parent.as_posix() if internal else name
    role = _space(base, config)
    policy = config["sources"]
    if (coherence.suspected_private(name)
            or any(spaces.under(name, item) for item in policy["exclude"])
            or any(spaces.under(name, item) for item in data.get("identity_questions", {}))
            or (role == "sources" and policy["selected"]
                and not any(spaces.under(name, item) for item in policy["include"]))):
        raise ValueError("Documento fuera del alcance / Document outside scope")
    return base


def _related(root, config, data, name, manifest):
    """Huellas de bancos, metadatos y modelos que el cuestionario ya conserva."""
    directory = PurePosixPath(name).parent
    internal = directory.name == project.INTERNAL_MATERIAL_DIR
    base = directory.parent if internal else directory
    hashes = {}

    def add(relative, expected=None):
        target = (base / _relative(relative)).as_posix()
        if (coherence.suspected_private(target)
                or any(spaces.under(target, item) for item in config["sources"]["exclude"])
                or any(spaces.under(target, item) for item in data.get("identity_questions", {}))):
            raise ValueError("Referencia excluida / Excluded reference")
        digest = catalog._digest(_regular(root, target))
        if expected is not None and digest != expected:
            raise ValueError("Fuente congelada alterada / Changed quiz snapshot")
        hashes[relative] = digest

    def snapshot(item, field):
        path = _relative(item[field + "_snapshot"])
        expected = item[field + "_sha256"]
        if (not isinstance(expected, str) or
                not (path.startswith("source/") or (field == "selection" and path == "seleccion.json"))
                or any(part.startswith(".") for part in PurePosixPath(path).parts)
                or spaces.reserved(path)):
            raise ValueError("Referencia de cuestionario inválida / Invalid quiz reference")
        add(directory.name + "/" + path if internal else path, expected)

    try:
        if manifest["schema_version"] != 1 or not isinstance(manifest["models"], list) or not manifest["models"]:
            raise ValueError("Manifiesto inválido / Invalid quiz manifest")
        snapshot(manifest, "bank")
        for field in ("catalog", "selection"):
            if field + "_snapshot" in manifest or field + "_sha256" in manifest:
                snapshot(manifest, field)
        for bank in manifest.get("source_banks", []):
            snapshot(bank, "gift")
            snapshot(bank, "metadata")
        for model in manifest["models"]:
            files = model["files"]
            if "gift" not in files or not ({"student_html", "student_pdf"} & files.keys()):
                raise ValueError("Modelo incompleto / Incomplete quiz form")
            for key, path in files.items():
                if not isinstance(path, str):
                    raise ValueError("Modelo inválido / Invalid form")
                if internal:
                    folders = ("alumnado", "students") if key.startswith("student_") else ("docente", "instructor")
                    if not path.startswith("../") or PurePosixPath(path[3:]).parent.as_posix() not in folders:
                        raise ValueError("Ruta fuera del modelo / Path outside quiz form")
                    path = path[3:]
                elif "/" in path:
                    raise ValueError("Ruta fuera del modelo / Path outside quiz form")
                if PurePosixPath(path).name.startswith("."):
                    raise ValueError("Archivo oculto / Hidden file")
                if path not in hashes:
                    add(path)
    except (AttributeError, KeyError, TypeError) as exc:
        raise ValueError("Manifiesto inválido / Invalid quiz manifest") from exc
    return hashes


def _location(root, assessment, sitting):
    # Evitar dos capturas que colisionarían al sincronizar con Windows o macOS.
    pair = (_identifier(assessment).lower(), _identifier(sitting).lower())
    directory = f"{project.management_dir(root)}/convocatorias/{pair[0]}/{pair[1]}"
    key = hashlib.sha256(catalog._bytes(pair)).hexdigest()
    return directory, key


def _current(entry, data):
    if not entry.get("material_id"):
        return entry["path"]
    row = data["materials"].get(entry["material_id"])
    if not row or row.get("presence") != "present" or not row.get("path"):
        return None
    return row["path"] + entry["suffix"]


def _compare(root, config, data, entry, folder):
    name = _current(entry, data)
    try:
        _permitted(config, data, name or entry["path"])
    except ValueError:
        # Una exclusión posterior también impide recomendar la copia al agente.
        return {"status": "restricted"}
    try:
        private = f"{folder}/{entry['copy']}"
        saved = _regular(root, private)
        if catalog._digest(saved) != entry["sha256"]:
            return {"status": "damaged"}
    except (OSError, ValueError):
        return {"status": "damaged"}
    result = {"snapshot": private, "sha256": entry["sha256"]}
    quiz = "related" in entry
    if not name:
        return {**result, "status": "damaged" if quiz else "unavailable"}
    try:
        file = _regular(root, name)
        result["path"] = name
        equal = catalog._digest(file) == entry["sha256"]
        if quiz and equal:
            value = json.loads(saved.read_bytes(), object_pairs_hook=project._unique_json)
            equal = _related(root, config, data, name, value) == entry["related"]
        status = "current" if equal else ("damaged" if quiz else "changed")
    except (OSError, ValueError):
        status = "damaged" if quiz else "unavailable"
    return {**result, "status": status}


def _report(root, config, data, assessment, sitting):
    folder, key = _location(root, assessment, sitting)
    record = folder + "/registro.json"
    result = {"assessment": assessment, "sitting": sitting, "record": record, "files": {}}
    expected = data.get("course_baselines", {}).get(key)
    if not expected:
        return {**result, "status": "blocked" if project._safe_path(root, folder).exists() else "missing"}
    try:
        raw = _regular(root, record).read_bytes()
        if hashlib.sha256(raw).hexdigest() != expected:
            return {**result, "status": "blocked"}
        saved = json.loads(raw, object_pairs_hook=project._unique_json)
        if (saved["schema_version"] != 1 or saved["assessment"] != assessment
                or saved["sitting"] != sitting or not saved["files"]):
            return {**result, "status": "blocked"}
        result["files"] = {name: _compare(root, config, data, entry, folder)
                           for name, entry in saved["files"].items()}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return {**result, "status": "blocked"}
    statuses = {row["status"] for row in result["files"].values()}
    status = "current" if statuses == {"current"} else "review"
    if statuses & {"damaged", "restricted"}:
        status = "blocked"
    return {**result, "status": status, "captured_at": saved["captured_at"]}


def check(root, *, assessment, sitting):
    """Comparación sin escritura, ni siquiera para recuperar un catálogo interrumpido."""
    root = project._root(root)
    data = coherence.preflight(root)
    return _report(root, _policy(root), data, assessment, sitting)


def _associate(root, config, tx, files):
    """Track only the requested documents and declared quiz forms, never a whole directory."""
    digests, bases = {}, {}
    for label, item in files.items():
        name = item["path"]
        base = _permitted(config, tx.data, name)
        bases[label] = base
        if name == base:
            digests[name] = item["sha256"]
        for path, digest in item.get("related", {}).items():
            # Frozen banks and metadata remain inside the original quiz.
            if "/" in path and path.split("/")[0] not in {"students", "instructor", "docente", "alumnado"}:
                continue
            parent = PurePosixPath(base) if base != name else PurePosixPath(name).parent
            form = (parent / path).as_posix()
            _permitted(config, tx.data, form)
            digests[form] = digest

    rows = {r["path"]: r for r in tx.data["materials"].values() if r.get("path")}
    missing = digests.keys() - rows.keys()
    if missing:
        catalog.reconcile(root, tx=tx, scope=sorted(missing), screen=coherence.suspected_private)
        rows = {r["path"]: r for r in tx.data["materials"].values() if r.get("path")}
    for name in set(bases.values()) | set(digests):
        row = rows.get(name)
        if not row or row["presence"] != "present":
            raise ValueError("Identidad pendiente / Unresolved identity")
        if name in digests and row["sha256"] != digests[name]:
            raise ValueError("Reconciliar el archivo modificado / Reconcile the changed file")
    for label, base in bases.items():
        row = rows[base]
        item = files[label]
        item.update(material_id=row["material_id"], content_version=row["content_version"],
                    suffix=item["path"][len(base):])
    return {rows[name]["material_id"]: digest for name, digest in digests.items()}


def capture(root, *, assessment, sitting, files):
    """Preservar una única versión confirmada por convocatoria, nunca una carpeta de entregas."""
    root = project._root(root)
    folder, key = _location(root, assessment, sitting)
    if (not isinstance(files, dict) or not files
            or len({_identifier(label).lower() for label in files}) != len(files)
            or len({spaces.key(_relative(path)) for path in files.values()}) != len(files)):
        raise ValueError("Se requieren documentos y etiquetas únicos / Unique files and labels required")
    data = coherence.preflight(root)
    with catalog.transaction(root) as tx:
        if data != tx.data:
            raise ValueError("El catálogo cambió durante la captura / Catalogue changed during capture")
        config = _policy(root)
        result = _report(root, config, tx.data, assessment, sitting)
        if result["status"] != "missing":
            if result["status"] == "current" and {k: v["path"] for k, v in result["files"].items()} == files:
                return {**result, "status": "unchanged"}
            raise ValueError("Convocatoria ya registrada o en conflicto / Existing or conflicting sitting")
        record = {"schema_version": 1, "assessment": assessment, "sitting": sitting,
                  "captured_at": catalog._now(), "files": {}}
        target = project._safe_path(root, folder)
        with tempfile.TemporaryDirectory(dir=tx.directory, prefix=".convocatoria-") as tmp:
            stage = Path(tmp) / "documentos"
            stage.mkdir()
            for label, name in files.items():
                _permitted(config, tx.data, name)
                source = _regular(root, name)
                extension = source.suffix if re.fullmatch(r"\.[a-zA-Z0-9]{1,12}", source.suffix) else ".bin"
                copy = stage / f"doc-{label}{extension}"
                shutil.copyfile(source, copy)
                entry = {"path": name, "copy": copy.name, "sha256": catalog._digest(copy)}
                if source.name == "manifest.json":
                    manifest = json.loads(copy.read_bytes(), object_pairs_hook=project._unique_json)
                    entry["related"] = _related(root, config, tx.data, name, manifest)
                record["files"][label] = entry
            issued = _associate(root, config, tx, record["files"])
            raw = catalog._bytes(record)
            (stage / "registro.json").write_bytes(raw)
            digest = hashlib.sha256(raw).hexdigest()
            tx.data.setdefault("course_baselines", {})[key] = digest
            # Only catalogue IDs for proactive review. Keep private paths, copies
            # and quiz manifests exclusively in the evidence directory.
            tx.data.setdefault("issued_materials", {})[key] = {
                "assessment": assessment, "sitting": sitting,
                "documents": issued}
            if (target.exists() or _policy(root) != config
                    or any(catalog._digest(_regular(root, e["path"])) != e["sha256"]
                           for e in record["files"].values())):
                raise ValueError("La convocatoria cambió durante la captura / Sitting changed during capture")
            target.parent.mkdir(parents=True, exist_ok=True)
            _rename_new(stage, target)
            tx.event("course_baseline", assessment=assessment, sitting=sitting, sha256=digest)
        result = _report(root, config, tx.data, assessment, sitting)
    return {**result, "status": "frozen"} if result["status"] == "current" else result
