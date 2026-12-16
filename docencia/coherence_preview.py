"""Small, read-only first pass for an agent. Never parse teaching files or produce a full listing."""
from __future__ import annotations

from collections import Counter

from . import catalog, coherence, dependencies, project, spaces

# Hints for a heads-up, not quotas, hard limits, or predictions of elapsed time.
MANY_FILES = 50
LARGE_BYTES = 32 * 1024 * 1024
MAX_SAMPLES = 3


def _sample(samples, kind, path):
    if len(samples) < MAX_SAMPLES and not coherence.suspected_private(path):
        samples.append([kind, path if len(path) <= 120 else "…" + path[-119:]])


def _flags(result, source):
    for field in ("weekly_coverage_due", "monthly_review_offer_due"):
        if source.get(field):
            result[field] = True


def preview(root, *, scope=None):
    """Compare local filesystem metadata with the existing catalogue before expensive work."""
    root = project._root(root)
    data = coherence.preflight(root)
    config = project.load_project(root)
    config = {**config, "sources": spaces.corpus_policy(root, config)}
    docs = coherence._documents(config, data)
    graph = coherence._graph(data, docs) if scope else {}
    paths = coherence._expand(scope, docs, graph)
    if paths:
        catalog._selection(config, paths)
    roots, excluded = catalog._selection(config, coherence._inventory_roots(config, paths))
    withheld = set()

    def screen(path):
        if coherence.suspected_private(path):
            withheld.add(path)
            return True
        return False

    areas = config["spaces"]["sources"] + config["spaces"]["generated"]
    entries, unavailable = catalog._scan(root, roots, excluded, areas, screen=screen)
    files = {path: st for path, (_, kind, st) in entries.items() if kind == "file"}
    known = {row["path"]: row for row in docs.values()
             if not paths or any(spaces.under(row["path"], p) for p in paths)}
    by_identity = {}
    for path, row in known.items():
        key = catalog._physical(row)
        if key and path not in files and row["presence"] == "present":
            by_identity[key] = path if key not in by_identity else None
    changes, pending = Counter(), Counter()
    samples, relocated = [], set()
    volume = 0
    count = 0

    def note(kind, path, *, size=None):
        nonlocal count, volume
        changes[kind] += 1
        if size is not None:
            volume += size
            count += 1
        _sample(samples, kind, path)

    for path, st in files.items():
        old = known.get(path)
        if data.get("identity_questions", {}).get(path, {}).get("stat") == st:
            if not old or old["presence"] == "present":
                pending["identity"] += 1
            continue
        if not old:
            prior = by_identity.get(catalog._physical(st))
            if prior and known[prior].get("birthtime_ns") == st.get("birthtime_ns"):
                relocated.add(prior)
                note("possible_move", path, size=st["size"])
            else:
                note("added", path, size=st["size"])
        elif old["presence"] != "present":
            note("reappeared", path, size=st["size"])
        elif (not catalog._stable_metadata(old, st) or catalog._physical(old) != catalog._physical(st)
              or any(old.get(k) != st.get(k) for k in ("birthtime_ns", "ctime_ns"))):
            note("modified", path, size=st["size"])
    for path, old in known.items():
        if (old["presence"] == "present" and path not in files and path not in relocated
                and not any(spaces.under(path, base) for base in unavailable)):
            note("missing", path)
    for name in set(unavailable) - withheld:
        if any(i["reason"] == "inaccessible" for i in data.get("incidents", {}).get(name, ())):
            if name not in known:
                pending["unavailable"] += 1
        else:
            note("unavailable", name)
    if withheld:
        changes["privacy_review"] = len(withheld)
    if config["sources"].get("review"):
        changes["selection_review"] = len(config["sources"]["review"])

    state = coherence._state(data)
    found, frozen = dependencies._registers(
        root, (path for path, (origin, kind, _) in entries.items() if origin == "ai" and kind == "folder"))
    tracked = {binding["path"]: binding for key, binding in data.get("derived_documents", {}).items()
               if "/" in key and dependencies._generated(binding["path"], config)
               and dependencies._in_scope(binding["path"].split("/_datos_internos/")[0], paths)
               and not coherence.suspected_private(binding["path"])}
    for name in sorted(found | tracked.keys()):
        if any(spaces.under(name, base) for base in frozen):
            continue
        binding = tracked.get(name, {})
        try:
            st = project._safe_path(root, name).lstat()
            if binding.get("missing") or binding.get("stat") != [st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns]:
                note("record", name, size=st.st_size)
        except (ValueError, OSError):
            if binding.get("missing"):
                pending["unavailable"] += 1
            else:
                note("unavailable", name)
    if config.get("map") and not paths and state.get("map_stamp") != coherence.map_stamp(root, config):
        changes["map"] = 1

    affected = set(state.get("pending_dependencies", []))
    for row in known.values():
        mid = row["material_id"]
        profile = state["profiles"].get(mid)
        if row["presence"] != "present":
            pending["unverified"] += 1
        elif mid in affected:
            pending["dependencies"] += 1
        elif profile and profile["version"] == row["content_version"]:
            if profile["status"] != "current":
                pending[profile["status"]] += 1
        elif row["content_version"] > 1:
            pending["needs_review"] += 1
        elif paths or mid not in state["observed"]:
            pending["unreviewed"] += 1
    if paths:
        missing = sum(not any(spaces.under(name, base) for name in files) for base in paths)
        if missing:
            pending["empty_scope"] = missing
    if paths and any(dep not in docs for row in known.values() for dep in graph.get(row["material_id"], ())):
        pending["unknown_dependency"] = 1
    result = {"phase": "metadata", "read_only": True, "checked": len(files), "changes": dict(changes),
              "status": "review" if changes or pending else "ok"}
    if paths:
        result["partial"] = True
    if samples:
        result["examples"] = samples
    if pending:
        result["pending"] = dict(pending)
    if changes:
        if not data["materials"]:
            result["initial_inventory"] = True
        result["notify_changes"] = True
        result["bytes_to_check"] = volume
        if count >= MANY_FILES or volume >= LARGE_BYTES or len(unavailable) >= MANY_FILES:
            result["warn_before_processing"] = True
    _flags(result, coherence._periods(state, {"status": "present" if config.get("map") else "no_map"},
                                       full=not paths, sync=False))
    return result


def summary(report):
    """Bound the agent-facing response, even for thousands of unreviewed materials."""
    result = {k: report[k] for k in ("status", "read_only", "token", "revision", "counts") if k in report}
    result["phase"] = "inventory"
    if report["scope"]:
        result["partial"] = True
    changes = report["changes"]
    result["changes"] = {key: len(changes[key]) for key in ("created", "modified", "moves")
                         if changes[key]}
    if changes["pending"]:
        result["pending"] = len(changes["pending"])
    if result["changes"] or report.get("new_incidents"):
        result["notify_changes"] = True
    for field in ("sittings_to_compare", "privacy_review", "duplicate_candidates",
                  "unavailable_scope", "dependents_to_check", "dependencies_to_check"):
        if report[field]:
            result[field] = len(report[field])
    for field in ("pending_links", "needs_review"):
        if report["links"][field]:
            result[field] = len(report["links"][field])
    coverage = report["map"]
    if coverage["status"] != "no_map":
        result["map"] = {"status": coverage["status"], **{k: len(v) for k, v in coverage.items()
                                                          if isinstance(v, list) and v}}
    _flags(result, report)
    return result
