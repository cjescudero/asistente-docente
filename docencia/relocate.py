"""Preview explicit course renames, then commit or resume with a reviewed plan."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import quote

from . import catalog, project, spaces

JOURNAL = ".course-migration.json"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def checked(root, path):
    return project._safe_path(root, project._relative(path))


def rewrite(value, pairs):
    """Match complete path components once, including URL-encoded paths."""
    if isinstance(value, dict):
        result = {rewrite(k, pairs): rewrite(v, pairs) for k, v in value.items()}
        if len(result) != len(value):
            raise ValueError("Duplicate key after migration")
        return result
    if isinstance(value, list):
        return [rewrite(v, pairs) for v in value]
    if not isinstance(value, str):
        return value
    return pairs.sub(value)


class Paths:
    def __init__(self, moves):
        self.table = {}
        for old, new in moves.items():
            for fn in (str, quote):
                self.table[fn(old)] = fn(new)
        self.pattern = re.compile(r"(?<![\w.-])(" + "|".join(
            re.escape(k) for k in sorted(self.table, key=len, reverse=True)
        ) + r")(?=$|[/#?\x60>\"'\s)])")

    def sub(self, value):
        return self.pattern.sub(lambda m: self.table[m[0]], value)


def preview(root, moves, documents=(), language=None):
    if not moves or language not in (None, "es", "en"):
        raise ValueError("Expected moves and optional language es/en")
    for old, new in moves.items():
        if project._relative(old) != old or project._relative(new) != new:
            raise ValueError("Use canonical paths")
        if any(part.startswith(".") for part in (*Path(old).parts, *Path(new).parts)):
            raise ValueError("Reserved path")
        if (old in project.MANAGEMENT_NAMES) != (new in project.MANAGEMENT_NAMES):
            raise ValueError("Unknown management folder")
        if old == "AGENTS.md" or any(old.startswith(m + "/") for m in project.MANAGEMENT_NAMES):
            raise ValueError("Reserved path")
    pairs = Paths(moves)
    operations, targets = [], set()
    for old in sorted(moves, key=lambda x: -x.count("/")):
        new = moves[old]
        src = checked(root, old)
        checked(root, new)
        if not src.exists() or old == new or spaces.key(new) in targets:
            raise ValueError(f"Missing source or duplicate destination: {old} -> {new}")
        targets.add(spaces.key(new))
        # Descendants are renamed before their parent. Resolve the physical
        # destination as it exists before any of the approved operations.
        parent = Path(new).parent.as_posix()
        for a, b in sorted(moves.items(), key=lambda item: -len(item[1])):
            if parent == b or parent.startswith(b + "/"):
                parent = a + parent[len(b):]
                break
        dest = checked(root, (Path(parent) / Path(new).name).as_posix())
        if not dest.parent.is_dir() or src in dest.parents:
            raise ValueError(new)
        if pairs.sub(dest.parent.relative_to(root).as_posix()) != Path(new).parent.as_posix():
            raise ValueError(f"Unstable destination: {new}")
        if src.as_posix() == dest.as_posix():
            continue
        for other in dest.parent.iterdir():
            if spaces.key(other.name) == spaces.key(dest.name) and other.name != src.name:
                raise ValueError(f"Collision: {other}")
        if dest.exists() and not src.samefile(dest):
            raise ValueError(new)
        if dest.exists() and src.parent != dest.parent:
            raise ValueError(new)
        temp = src.with_name(".rename-" + digest(old.encode())[:20])
        if temp.exists() or temp.is_symlink():
            raise ValueError(temp)
        operations.append([old, temp.relative_to(root).as_posix(),
                           dest.relative_to(root).as_posix(), src.stat().st_ino])
    mgmt = project.management_dir(root)
    config = f"{mgmt}/{project.CONFIG_NAME}"
    data = json.loads(checked(root, config).read_bytes())
    for role, roots in data["spaces"].items():
        for base in roots:
            for old, new in moves.items():
                if spaces.under(old, base) != spaces.under(new, pairs.sub(base)):
                    raise ValueError(f"Cannot cross {role} boundary: {old}")
    edits = {}
    for name in [config, *documents]:
        path = checked(root, name)
        if name != config and name != "AGENTS.md" and not any(
                spaces.under(name, base) for base in data["spaces"]["generated"]):
            raise ValueError(name)
        if path.suffix not in (".md", ".json"):
            raise ValueError(name)
        raw = path.read_bytes()
        new = pairs.sub(raw.decode("utf-8"))
        if path.suffix == ".json":
            obj = rewrite(json.loads(raw), pairs)
            if name == config:
                if language:
                    obj["naming"] = {"language": language, "charset": "ascii", "style": "kebab-case", "numbered_roots": True}
                index = data["map"] + "/index.md" if data.get("map") else None
                if index and pairs.sub(index) != obj["map"] + "/index.md":
                    raise ValueError("Keep the map index")
                spaces.validate_config(root, obj, preview_index=index)
            new = json.dumps(obj, ensure_ascii=False, indent=2) + "\n"
        if raw != new.encode():
            edits[pairs.sub(name)] = [digest(raw), new]
    cat = checked(root, f"{mgmt}/{catalog.CATALOG}")
    if cat.exists():
        rewrite(json.loads(cat.read_bytes()), pairs)
    return dict(moves=moves, operations=operations, edits=edits,
                catalog_sha=digest(cat.read_bytes()) if cat.exists() else None,
                management=pairs.sub(mgmt), root=str(root))


def token(plan):
    return digest(json.dumps(plan, sort_keys=True).encode())


def apply(root, plan, approval):
    if approval != token(plan) or str(root) != plan["root"]:
        raise ValueError("Preview changed. Review the new plan.")
    journal = checked(root, JOURNAL)
    with catalog._writer(root) as directory:
        if journal.exists():
            if json.loads(journal.read_bytes()) != plan:
                raise ValueError("A different migration is pending")
        else:
            if (directory / catalog.PENDING_TX).exists():
                raise ValueError("Complete pending catalog transaction first")
            catalog._atomic(journal, catalog._bytes(plan))
        # Parents are processed last. If a parent already moved, its
        # descendants completed before it, even during a case-only rename.
        moved = set()
        for old, tmp, target, inode in reversed(plan["operations"]):
            if any(parent.as_posix() in moved for parent in Path(old).parents):
                continue
            for candidate in (tmp, target):
                path = checked(root, candidate)
                if (path.exists() and path.stat().st_ino == inode
                        and path.name in {p.name for p in path.parent.iterdir()}):
                    if candidate == target:
                        moved.add(old)
                    break
        for old, tmp, target, inode in plan["operations"]:
            if any(parent.as_posix() in moved for parent in Path(old).parents):
                continue
            # An ancestor may have already moved on a previous run.
            final = checked(root, plan["moves"][old])
            if final.exists() and final.stat().st_ino == inode and final.name in {
                    p.name for p in final.parent.iterdir()}:
                continue
            src, mid, dst = (checked(root, p) for p in (old, tmp, target))
            if dst.exists() and dst.stat().st_ino == inode and dst.name in {
                    p.name for p in dst.parent.iterdir()}:
                continue
            if not mid.exists() and not dst.exists():
                if src.stat().st_ino != inode:
                    raise ValueError(old)
                src.rename(dst)
                continue
            if not mid.exists():
                if src.stat().st_ino != inode:
                    raise ValueError(old)
                src.rename(mid)
            if mid.stat().st_ino != inode or dst.exists():
                raise ValueError(target)
            mid.rename(dst)
        directory = checked(root, plan["management"])
        for name, (before, text) in plan["edits"].items():
            file = checked(root, name)
            raw = file.read_bytes()
            if raw != text.encode():
                if digest(raw) != before:
                    raise ValueError(f"Changed document: {name}")
                catalog._atomic(file, text.encode())
        spaces.validate_config(root, json.loads((directory / project.CONFIG_NAME).read_bytes()))
        catalog._recover(directory)
        db = directory / catalog.CATALOG
        tx = catalog.CatalogTransaction(directory)
        if (digest(db.read_bytes()) if db.exists() else None) == plan["catalog_sha"]:
            tx.data = rewrite(tx.data, Paths(plan["moves"]))
            tx.event("portable-migration", plan_sha=approval)
            tx.flush()
        elif not any(approval in line for line in (directory / catalog.HISTORY).read_text(encoding="utf-8").splitlines()[-1:]):
            raise ValueError("Catalog changed")
        journal.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("spec", type=Path)
    parser.add_argument("--apply", metavar="PREVIEW_SHA256")
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    spec = json.loads(args.spec.read_bytes())
    journal = checked(root, JOURNAL)
    if journal.exists():
        if not args.apply:
            raise ValueError("Resume with the original approved digest")
        plan = json.loads(journal.read_bytes())
        if spec["moves"] != plan["moves"]:
            raise ValueError("Resume pending migration with its original spec")
    else:
        moves = spec["moves"]
        if moves and all(not checked(root, a).exists() and checked(root, b).exists()
                         for a, b in moves.items()):
            history = checked(root, f"{project.management_dir(root)}/{catalog.HISTORY}")
            if args.apply and history.is_file() and any(
                op.get("kind") == "portable-migration" and op.get("plan_sha") == args.apply
                for line in history.read_text(encoding="utf-8").splitlines() for op in json.loads(line)["operations"]
            ):
                print("Already applied")
                return
        plan = preview(root, **spec)
    if args.apply:
        apply(root, plan, args.apply)
    else:
        print(json.dumps(dict(moves=plan["moves"], documents=list(plan["edits"]),
                              sha256=token(plan)), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
