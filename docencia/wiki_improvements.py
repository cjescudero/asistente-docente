"""Private review queue. Only the map maintenance skill edits the wiki."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from .catalog import _atomic, _bytes, _writer, read_catalog
from .project import _safe_path, load_project, management_dir, source_allowed
from scripts.validate_library import registry_path


def evidence(root, config, ids):
    guide = _safe_path(root, config["map"])
    catalog = read_catalog(root)
    wiki = catalog.get("wiki", {})
    if wiki.get("map") != config["map"]:
        raise ValueError("Registra el mapa / Register the map")
    registry = json.loads(registry_path(guide).read_text(encoding="utf-8-sig"))
    sources = {s["id"]: s for s in registry["sources"]}
    result = {}
    for key in sorted(set(ids)):
        link = wiki["sources"].get(key)
        source = sources.get(key)
        if not link or not source or source["reading"] not in ("completa", "parcial"):
            raise ValueError("Fuente sin verificar / Unverified source")
        row = catalog["materials"][link["material_id"]]
        path = _safe_path(root, row["path"])
        original = guide / registry["source_roots"][source["root"]] / source["path"]
        if (row["presence"] != "present" or not source_allowed(root, config, path)
                or original.resolve() != path or row["content_version"] != link["content_version"]
                or not path.is_file() or source.get("sha256", row["sha256"]) != row["sha256"]):
            raise ValueError("Revisa la fuente / Review source")
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        if digest.hexdigest() != row["sha256"]:
            raise ValueError("Fuente modificada / Changed source")
        result[key] = dict(material_id=row["material_id"], version=row["content_version"],
                           access=source["access"], sha256=digest.hexdigest())
    return result


def review(root, action="list", *, text="", sources=(), item=None, approved=False):
    root = Path(root).resolve()
    config = load_project(root)
    mode = config.get("wiki_mode", "cumulative")
    if not config.get("map"):
        raise ValueError("Falta el mapa / Missing course map")
    path = _safe_path(root, management_dir(root) + "/mejoras-mapa.json")

    def read():
        data = json.loads(path.read_bytes()) if path.exists() else {"schema_version": 1, "items": {}}
        if data.get("schema_version") != 1:
            raise ValueError("Formato desconocido / Unknown format")
        return data

    if action == "list":
        return {"mode": mode, "pending": [r for r in read()["items"].values() if r["status"] == "pending"]}
    if action == "check":
        record = read()["items"].get(item)
        if not record or record["status"] != "pending" or evidence(root, config, record["sources"]) != record["sources"]:
            raise ValueError("Revisar propuesta / Review proposal")
        return record
    if action not in ("add", "applied", "rejected"):
        raise ValueError(action)
    if mode == "manual" and not approved:
        raise ValueError("Se necesita permiso / Approval required")
    with _writer(root):
        data = read()
        items = data["items"]
        now = datetime.now(timezone.utc).isoformat()
        if action == "add":
            text = " ".join(text.split())
            if not text or not sources:
                raise ValueError("Faltan propuesta o fuentes / Missing proposal or sources")
            refs = evidence(root, config, sources)
            item = hashlib.sha256(_bytes([config["map"], text.casefold(), refs])).hexdigest()[:20]
            if item in items:
                return items[item]
            items[item] = dict(id=item, text=text, sources=refs, status="pending", created=now, mode=mode)
        else:
            if not approved or item not in items or items[item]["status"] != "pending":
                raise ValueError("Revisar decisión / Check decision")
            record = items[item]
            if action == "applied" and evidence(root, config, record["sources"]) != record["sources"]:
                raise ValueError("Evidencia desactualizada / Stale evidence")
            record.update(status=action, closed=now)
        _atomic(path, _bytes(data))
        return items[item]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root")
    parser.add_argument("action", choices=("list", "check", "add", "applied", "rejected"))
    parser.add_argument("--text", default="")
    parser.add_argument("--sources", nargs="+", default=[])
    parser.add_argument("--item")
    parser.add_argument("--approved", action="store_true")
    print(json.dumps(review(**vars(parser.parse_args())), ensure_ascii=False))
