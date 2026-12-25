"""Read-only checks for complete, privately relocated legacy assessment sets."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

from .migration import LINK, REFERENCE
from .project import PLUGIN_ROOT, _has_symlink, _relative, _root, _safe_path


def _path(parent, value):
    path = Path(value)
    if path.is_absolute():
        path = path.relative_to(parent)
    return parent if path == Path(".") else _safe_path(parent, _relative(path.as_posix()))


def _entries(path):
    if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
        raise ValueError("Unsafe link / Enlace inseguro")
    if path.is_dir():
        for entry in path.iterdir():
            yield from _entries(entry)
    elif path.is_file() and path.stat().st_nlink == 1:
        yield path
    else:
        raise ValueError("Unsafe entry / Entrada insegura")


def _dependency(value):
    if not isinstance(value, str) or ":" in value or "#" in value or unquote(value) != value:
        raise ValueError("Unsafe dependency / Dependencia insegura")
    return _relative(value)


def _paths(path):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or not isinstance(data.get("versions"), list) or not data["versions"]:
        raise ValueError("Invalid manifest / Manifiesto no válido")
    refs = {_dependency(data.get("input"))}
    for model in data["versions"]:
        if not isinstance(model, dict):
            raise ValueError("Invalid model / Modelo no válido")
        for key in ("gift_path", "pdf_path"):
            refs.add(_dependency(model.get(key)))
    return refs


def inspect_set(root, folder, base=None):
    """Match the whole manifest against one base, never by global filename."""
    root = _root(root)
    folder = _path(root, folder)
    if folder == root:
        raise ValueError("Select a set / Selecciona un conjunto")
    files = set(_entries(folder))
    manifests = []
    used = set()
    for path in sorted(files):
        if not path.name.lower().endswith("_manifest.json"):
            continue
        if folder.is_file():
            raise ValueError("Select the complete set / Selecciona el conjunto completo")
        refs = _paths(path)
        # A supplied base must be in the set. Automatic candidates are limited
        # to the manifest's own ancestors inside the selected transfer unit.
        candidates = ([_path(folder, base)] if base is not None else
                      [p for p in path.parents if p.is_relative_to(folder)])
        found = [p for p in candidates if all(p / ref in files for ref in refs)]
        if len(found) != 1:
            raise ValueError("Missing or ambiguous base. Confirm the whole set / "
                             "Base ausente o ambigua. Confirma la raíz del conjunto")
        directory, = found
        resolved = {directory / ref for ref in refs}
        used.update(resolved)
        manifests.append({
            "path": path.relative_to(folder).as_posix(),
            "base": directory.relative_to(folder).as_posix(),
            "dependencies": sorted(f.relative_to(folder).as_posix() for f in resolved),
        })
    # Preserve unlisted language variants without assigning a model or language
    # by filename. The caller transfers the entire tree, not this subset.
    additional = sorted(f.relative_to(folder).as_posix() for f in files - used
                        if f.suffix.lower() in {".pdf", ".gift"} and f != folder)
    return {"manifests": manifests, "additional": additional}


_SKILL = re.compile(r"(?:\$|\bskills/)([a-z0-9]+(?:-[a-z0-9]+)+)\b")


def _project(path, moves):
    for src, dst in moves.items():
        if path.is_relative_to(src):
            return dst / path.relative_to(src)
    return path


def link_state(root, moves):
    """Compare local Markdown targets before and after the same transfer.

    Can run before, between, or after disjoint moves. Limit content reads to
    moved Markdown and instruction/index files on the original ancestor chain.
    """
    root = _root(root)
    plan, staged, pages = {}, {}, set()
    for origin, target in moves.items():
        src = _safe_path(root, _relative(origin))
        dst = _safe_path(root, _relative(target))
        if src.exists() == dst.exists():
            raise ValueError("Conflicting move / Traslado en conflicto")
        plan[src] = dst
        if dst.exists():
            staged[src] = dst
        for f in _entries(staged.get(src, src)):
            if f.suffix.lower() == ".md":
                pages.add(src / f.relative_to(staged.get(src, src)))
        for parent in src.parents:
            if not parent.is_relative_to(root):
                break
            for name in ("AGENTS.md", "LEEME.md", "README.md", "index.md"):
                f = parent / name
                if f.is_file() and not _has_symlink(root, f):
                    pages.add(f)
    skills = {p.parent.name for p in (PLUGIN_ROOT / "skills").glob("*/SKILL.md")}
    historical, new, missing = set(), set(), set()
    for page in pages:
        physical = _project(page, staged)
        if physical.stat().st_nlink != 1:
            raise ValueError("Unsafe link / Enlace inseguro")
        content = physical.read_text(encoding="utf-8-sig")
        missing.update(set(_SKILL.findall(content)) - skills)
        for pattern in (LINK, REFERENCE):
            for match in pattern.finditer(content):
                url = urlsplit(match.group(1) or match.group(2))
                relative = unquote(url.path)
                if url.scheme or url.netloc or not relative or relative.startswith(("/", "\\")):
                    continue
                old = Path(os.path.normpath(page.parent / relative))
                future = Path(os.path.normpath(_project(page, plan).parent / relative))
                label = f"{page.relative_to(root).as_posix()} → {relative}"
                if not old.is_relative_to(root):
                    historical.add(label)
                    continue
                current = _project(old, staged)
                if (_has_symlink(root, current) or not current.exists() or
                        any(old.is_relative_to(dst) for dst in plan.values())):
                    historical.add(label)
                elif _project(old, plan) != future:
                    new.add(label)
    return {"historical": sorted(historical), "new": sorted(new), "missing_skills": sorted(missing)}
