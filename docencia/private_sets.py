"""Private, one-pair-at-a-time adoption of uncatalogued assessment sets."""
import hashlib
import json
import os
from collections import Counter
from pathlib import Path

from . import catalog, project as p
from .legacy_links import inspect_set, link_state
from .organization import _overlap, _rename_new, _witness
from .portable import layout
from .spaces import key, reserved, under


def _check(condition, reason):
    if not condition:
        raise ValueError(reason)


def _protected(config):
    paths = [s for values in config.get("spaces", {}).values() for s in values]
    paths.extend(config.get("sources", {}).get("include", []))
    if config.get("map"):
        paths.append(config["map"])
    for language in ("es", "en"):
        paths.extend(layout(language)[:7])
    return paths


def _control(relative):
    return reserved(relative) or any(t.startswith(".") or key(t) in
        {"agents.md", "claude.md", "readme.md", "leeme.md", "proyecto-docente.json"}
        for t in Path(relative).parts)


# Only aggregate hints leave the metadata-only pass. Never return file names.
HINTS = (
    ("results", ("calific", "resultado", "grade", "result", "informe", "report", "feedback")),
    ("banks", ("banco", "bank")),
    ("models", ("manifest", "modelo", "model", "version", "oficial")),
    ("archive", ("historic", "histór", "archive")),
    ("final", ("final", "examen", "exam")),
    ("quizzes", ("cuestion", "quiz", ".gift")),
    ("solutions", ("solucion", "solution")),
    ("teaching", ("enunciado", "recursos", "resource", "handout")),
)


def diagnose(root):
    root = p._root(root)
    config = p.load_project(root) if p.project_config_path(root) else {}
    protected = _protected(config)
    lang = config.get("naming", {}).get("language", "es")
    paths = layout(lang)
    # Custom paths may themselves include names or identification numbers.
    numbered = config.get("layout") == "numbered"
    area = paths[3] if numbered else "submissions"
    en = lang == "en"
    suggestions = {
        "teaching": paths[0] if numbered else "sources",
        "solutions": area + (" / restricted solutions" if en else " / soluciones reservadas"),
        "quizzes": area + (" / quizzes" if en else " / cuestionarios"),
        "banks": area + (" / banks by activity" if en else " / bancos por actividad"),
        "results": area + (" / grading or private records" if en else " / correcciones o informes reservados"),
        "final": area + ("/examenes" if lang == "es" else "/exams"),
        "models": area + (" / complete sets" if en else " / conjuntos completos"),
        "archive": paths[6] if numbered else ("archive" if en else "archivo"),
    }
    groups = []
    for item in sorted(root.iterdir()):
        if _control(item.name) or any(under(item.name, x) for x in protected):
            continue
        counts = Counter()

        def scan(path):
            relative = path.relative_to(root).as_posix()
            if _control(relative) or any(under(relative, x) for x in protected):
                return
            try:
                p._safe_path(root, relative)
                label = key(path.name)
                role = next((role for role, words in HINTS if any(w in label for w in words)), "unknown")
                counts[role] += 1
                if path.is_dir():
                    for child in path.iterdir():
                        scan(child)
            except (ValueError, OSError):
                counts["unavailable"] += 1

        scan(item)
        if counts:
            groups.append({"group": len(groups)+1, "hints": dict(counts),
                           "suggestions": {role: suggestions.get(role, "review") for role in counts}})
    return groups


def _signature(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def _parent(path):
    st = path.stat()
    _check(path.is_dir() and st.st_mode & 0o222 and os.access(path, os.W_OK | os.X_OK),
           "Permissions / Permisos")
    return [st.st_dev, st.st_ino, st.st_mode, st.st_uid, st.st_gid]


def _snapshot(path):
    witness = _witness(path)
    # Bind approval to permissions as well as file identities and bytes.
    permissions = []
    for child in [path, *sorted(path.rglob("*"))] if path.is_dir() else [path]:
        st = child.lstat()
        permissions.append([st.st_mode, st.st_uid, st.st_gid])
    return dict(witness, permissions=_signature(permissions))


def _pair(root, source, destination):
    cfg = p.load_project(root)
    _check(cfg["structure"] == "curso-v4", "curso-v4")
    for value in (source, destination):
        _check(p._relative(value) == value and not _control(value), "Reserved / Reservado")
    _check(not any(_overlap(source, x) for x in _protected(cfg)), "Assigned / Asignado")
    _check(any(under(destination, x) and key(destination) != key(x)
               for x in cfg["spaces"]["submissions"]), "Private assessments / Evaluaciones privadas")
    for row in catalog.snapshot(root)["materials"].values():
        if row.get("path"):
            _check(not any(_overlap(row["path"], x) for x in (source, destination)), "Catalogue / Catálogo")
    src, dst = p._safe_path(root, source), p._safe_path(root, destination)
    parents = [_parent(src.parent), _parent(dst.parent)]
    _check(parents[0][0] == parents[1][0], "Same volume / Mismo volumen")
    return src, dst, dict(source=source, destination=destination, parents=parents, config=_signature(cfg))


def preview(root, source, destination, base=None):
    root = p._root(root)
    src, dst, pair = _pair(root, source, destination)
    _check(not any(key(x.name) == key(dst.name) for x in dst.parent.iterdir()), "Collision / Colisión")
    for parent in src.parents:
        if parent == root:
            break
        _check(not any(f.name.lower().endswith("_manifest.json") for f in parent.iterdir()),
               "Select the whole set / Selecciona el conjunto completo")
    snapshot = _snapshot(src)
    details = inspect_set(root, src, base)
    links = link_state(root, {source: destination})
    remaining = sorted(item.name for item in src.iterdir()) if src.is_dir() else []
    plan = dict(pair, snapshot=snapshot, dependencies=details, links=links, base=base,
                contents=remaining)
    return dict(plan, approval=_signature(plan))


def apply(root, source, destination, approval, base=None):
    root = p._root(root)
    _check(isinstance(approval, str) and len(approval) == 64 and
           all(c in "0123456789abcdef" for c in approval), "Approval / Aprobación")
    with catalog._writer(root) as directory:
        journal = p._safe_path(root, f"{directory.name}/private-{approval}.json")
        src, dst, pair = _pair(root, source, destination)
        if journal.exists():
            entry = json.loads(journal.read_bytes())
            plan = entry["plan"]
            _check(_signature(plan) == approval and all(plan[k] == v for k,v in pair.items())
                   and plan["base"] == base, "Changed plan / Plan modificado")
        else:
            plan = preview(root, source, destination, base)
            _check(plan.pop("approval") == approval, "Replan / Replanificar")
            _check(not plan["links"]["new"], "New broken links / Nuevos enlaces rotos")
            entry = dict(plan=plan, status="prepared")
            catalog._atomic(journal, catalog._bytes(entry))
        if src.exists():
            _check(entry["status"] == "prepared" and
                   preview(root, source, destination, base)["approval"] == approval,
                   "Replan / Replanificar")
            _rename_new(src, dst)
        _check(not src.exists() and _snapshot(dst) == plan["snapshot"], "Verify integrity / Revisar integridad")
        _check(inspect_set(root, dst, base) == plan["dependencies"], "Dependencies / Dependencias")
        after = link_state(root, {source: destination})
        _check(not after["new"] and after == plan["links"], "Review links / Revisar enlaces")
        if entry["status"] != "verified":
            entry.update(status="verified", links_after=after)
            catalog._atomic(journal, catalog._bytes(entry))
        return {"status": "verified", "approval": approval, "links": after}
