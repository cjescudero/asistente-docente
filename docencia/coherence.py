"""Course consistency at point of use. No background worker or edits to teaching files."""
from __future__ import annotations

from collections import defaultdict, deque
from contextlib import nullcontext
from datetime import datetime, timezone
import hashlib
import json
from pathlib import PurePosixPath
import re
import unicodedata

from . import catalog, dependencies, project, spaces
from .knowledge import _dependent_pages, _source_path
from scripts.validate_library import registry_path


STATUSES = {"current", "needs_review", "possible", "confirmed", "unverified"}
CHANGES = {"new", "editorial", "presentation", "extension", "conceptual",
           "assessment", "administrative", "retired", "unknown"}
DETAILS = {"concepts", "objectives", "claims", "procedures", "criteria"}
# Triage only. Do not open a file to decide whether it might contain student data.
_PRIVATE = re.compile(
    r"\b(calificaciones|grades|gradebook|student submissions|student records|"
    r"entregas|expedientes|listado (?:de )?alumn[oa]s?|listado de alumnado|roster|"
    r"participants|participantes|notas (?:de )?alumnos|moodle submissions)\b"
)


def _words(text):
    return " ".join(re.findall(r"\w+", unicodedata.normalize("NFC", text).casefold().replace("_", " ")))


def suspected_private(path):
    return any(_PRIVATE.search(_words(part)) for part in PurePosixPath(path).parts)


def preflight(root):
    """Fail closed on visible sync conflicts. Never select the newest copy by date."""
    directory = project._safe_path(root, project.management_dir(root))
    if (root / ".course-migration.json").exists():
        raise ValueError("Migración pendiente / Pending migration.")
    controls = (catalog.CATALOG, catalog.HISTORY, catalog.PENDING_TX, project.CONFIG_NAME)
    if directory.exists():
        for path in directory.iterdir():
            if any(path.name.casefold().startswith(PurePosixPath(name).stem.casefold())
                   and path.suffix.casefold() == PurePosixPath(name).suffix and path.name != name
                   for name in controls):
                raise ValueError("Posibles copias de sincronización / Possible sync conflict: " + path.name)
    data = catalog.snapshot(root)
    if data.get("dependency_write") or data.get("wiki", {}).get("repair"):
        raise ValueError("Reparación pendiente / Pending link repair.")
    return data


def _token(data, config):
    return hashlib.sha256(json.dumps([data, config], sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def _state(data):
    state = data.setdefault("coherence", {"schema_version": 1, "observed": {}, "profiles": {}})
    if state.get("schema_version") != 1:
        raise ValueError("Versión de coherencia desconocida / Unknown consistency schema.")
    return state


def _eligible(config, row):
    path = row.get("path")
    return (path and spaces._source_domain(config, path)
            and (not config["sources"]["selected"]
                 or any(spaces.under(path, x) for x in
                        config["spaces"]["generated"] + config["sources"]["include"]))
            and not any(spaces.under(path, x) for x in config["sources"]["exclude"])
            and not suspected_private(path))


def _inventory_roots(config, paths):
    """Intersect the task with approved sources before reading or hashing any files."""
    policy = config["sources"]
    if not policy["selected"]:
        return paths
    available = config["spaces"]["generated"] + policy["include"]
    roots = set()
    for base in available:
        for requested in paths or [base]:
            if spaces.under(requested, base):
                roots.add(requested)
            elif spaces.under(base, requested):
                roots.add(base)
    return sorted(p for p in roots if not any(spaces.under(p, x) for x in policy["exclude"]))


def _documents(config, data):
    return {mid: row for mid, row in data["materials"].items()
            if row["kind"] == "file" and _eligible(config, row)}


def _observe(data, docs):
    """Remember versions across independent catalogue syncs. Moves do not reset reviews."""
    state = _state(data)
    for mid, row in docs.items():
        last = state["observed"].get(mid, {})
        version = row["content_version"]
        if last.get("version") == version:
            continue
        revision = data["revision"] + 1
        state["observed"][mid] = {
            "version": version, "changed": revision, "impact": revision,
            "prior": last.get("impact", 0),
        }


def _graph(data, docs):
    """Read direct evidence only. Concept coincidences are evaluated separately."""
    edges = defaultdict(set)
    for mid, profile in _state(data)["profiles"].items():
        if mid in docs:
            edges[mid].update(profile.get("depends_on", []))
    units = defaultdict(set)
    for mid, row in docs.items():
        units[row["physical_parent_id"]].add(mid)
    for key, binding in data.get("derived_documents", {}).items():
        owner, _, suffix = key.partition("/")
        refs = {item["material_id"] for item in binding["refs"].values()}
        if binding.get("missing") or binding.get("unresolved") or any(
                item.get("reviewed_hash") and item["reviewed_hash"] != docs.get(item["material_id"], {}).get("sha256")
                for item in binding["refs"].values()):
            refs.add("unavailable_reference")
        if owner in docs:
            edges[owner].update(refs - {owner})
        elif suffix.endswith(("actividad.json", "metadatos.json")):
            # Statements, solutions and rubrics referenced by a shared activity
            # record belong to that unit even when kept in different subfolders.
            folder = data["materials"].get(owner, {}).get("path")
            if not folder:
                continue
            members = units[owner] | {r for r in refs if r in docs and spaces.under(docs[r]["path"], folder)}
            for mid in members:
                edges[mid].update(refs - {mid})
    for mid, refs in edges.items():
        # A link to an existing folder is a navigational reference. It does
        # not make every document underneath a dependency of the referring file.
        refs.difference_update({ref for ref in refs if ref not in docs
                                and data["materials"].get(ref, {}).get("kind") == "folder"
                                and data["materials"][ref].get("presence") == "present"})
    return edges


def _closure(seeds, edges):
    seen = set(seeds)
    queue = deque(seen)
    while queue:
        for mid in edges.get(queue.popleft(), ()):
            if mid not in seen:
                seen.add(mid)
                queue.append(mid)
    return seen


def _expand(scope, docs, edges):
    if not scope:
        return None
    requested = [scope] if isinstance(scope, str) else scope
    paths = project._paths(requested, "scope")
    seeds = {mid for mid, row in docs.items() if any(spaces.under(row["path"], p) for p in paths)}
    # Include known upstream documents in a focused check, never the whole
    # parent or sibling folders merely because one document is needed.
    extra = {docs[mid]["path"] for mid in _closure(seeds, edges) - seeds if mid in docs}
    return sorted(set(paths) | extra)


def _coverage(root, config, data, docs, scope):
    """Calculate wiki coverage without repairing a link, rewriting a page or building a view."""
    guide_name = config.get("map")
    if not guide_name:
        return {"status": "no_map"}
    wiki = data.get("wiki", {})
    if wiki.get("map") != guide_name:
        return {"status": "unregistered"}
    guide = project._safe_path(root, guide_name)
    try:
        index = registry_path(guide)
        if catalog.unreadable_entry(index.lstat()):
            return {"status": "unavailable"}
        registry = json.loads(index.read_text(encoding="utf-8-sig"), object_pairs_hook=project._unique_json)
        if (registry["schema_version"] != 2 or not isinstance(registry["sources"], list)
                or not isinstance(registry["pages"], list)
                or len({s["id"] for s in registry["sources"]}) != len(registry["sources"])):
            return {"status": "unavailable"}
        def relevant(name):
            return not scope or any(spaces.under(name, base) for base in scope)

        selected = {mid for mid, row in docs.items() if relevant(row["path"]) and row["presence"] == "present"
                    and (row["origin"] == "teacher" or row.get("consolidation") == "consolidated")
                    and project._source_path_allowed(root, config, root / row["path"])}
        changed, moved, incomplete = set(), set(), set()
        linked = set()
        for source in registry["sources"]:
            key = source["id"]
            ref = wiki["sources"].get(key, {})
            mid = ref.get("material_id")
            if scope and mid not in selected and not relevant(ref.get("path", "")):
                continue
            if source.get("reading") != "completa":
                incomplete.add(key)
            if mid not in selected:
                changed.add(key)
                continue
            linked.add(mid)
            row = docs[mid]
            if (ref["content_version"] != row["content_version"]
                    or _source_path(guide, registry, source) != root / ref["path"]
                    or source.get("sha256") and source["sha256"] != row["sha256"]
                    or row.get("access_confirmed") and row["access"] != "estudiante"
                    and source.get("access") == "estudiante"):
                changed.add(key)
            if ref["path"] != row["path"]:
                moved.add(key)
        removed = wiki["sources"].keys() - {s["id"] for s in registry["sources"]}
        changed.update(key for key in removed if relevant(wiki["sources"][key]["path"]))
        new = sorted(selected - linked)
        missing_pages = []
        seen = set()
        for page in registry["pages"]:
            name = project._relative(page["path"])
            if name in seen or name != page["path"] or not name.endswith(".md"):
                return {"status": "unavailable"}
            seen.add(name)
            path = project._safe_path(guide, name)
            if not path.is_file() or catalog.unreadable_entry(path.lstat()):
                missing_pages.append(name)
        if not scope:
            missing_pages.extend({s["page"] for s in registry["sources"] if s.get("page")} - seen)
        pages = _dependent_pages(guide, registry, changed, skip=missing_pages)
        status = "review" if changed or moved or new or incomplete or missing_pages else (
            "partial" if scope else "indexed")
        return {"status": status, "changed_sources": sorted(changed), "new_sources": new,
                "affected_pages": pages, "pending_links": sorted(moved),
                "incomplete_reading": sorted(incomplete), "missing_pages": sorted(missing_pages)}
    except (ValueError, KeyError, TypeError, AttributeError, OSError, ImportError) as error:
        return {"status": "unavailable", "reason": str(error)}


def _calendar():
    now = datetime.now(timezone.utc).date()
    year, week, _ = now.isocalendar()
    return f"{year}-W{week:02d}", now.isoformat()[:7]


def map_stamp(root, config):
    """Track entry points without opening the wiki or any of its sources."""
    try:
        guide = project._safe_path(root, config["map"])
        result = []
        for path in (guide / "index.md", registry_path(guide)):
            st = path.lstat()
            result.append([st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns])
        return result
    except (ValueError, OSError):
        return "unavailable"


def _periods(state, coverage, *, full, sync):
    week, month = _calendar()
    weekly = coverage["status"] != "no_map" and state.get("week") != week
    monthly = state.get("month", month) != month
    if sync and full:
        # The first full run establishes the starting month. Record a later
        # offer only when the agent reports actually having made it.
        state.setdefault("month", month)
        if coverage["status"] in {"indexed", "review"}:
            state["week"] = week
    return {"weekly_coverage_due": weekly, "monthly_review_offer_due": monthly}


def _impact(data, docs, graph):
    """Propagate revision-specific signals, not verdicts, including through cycles."""
    state = _state(data)
    profiles, observed = state["profiles"], state["observed"]
    reverse, reasons, peers = defaultdict(set), defaultdict(set), defaultdict(set)
    topics, signals = defaultdict(set), {}
    statuses = {}
    for mid, row in docs.items():
        marker = observed[mid]
        profile = profiles.get(mid, {})
        reviewed = profile.get("version") == row["content_version"]
        for term in profile.get("concepts", []):
            topics[_words(term)].add(mid)
        if row["presence"] != "present":
            statuses[mid] = "unverified"
            signals[mid] = None  # unresolved access, missing or ambiguous identity
        elif reviewed:
            statuses[mid] = profile["status"]
            if profile["status"] in {"confirmed", "possible", "needs_review", "unverified"} or profile["change"] == "retired":
                signals[mid] = None
        elif row["content_version"] > 1:
            statuses[mid] = "needs_review"
        else:
            statuses[mid] = "new"
        if row["content_version"] > 1 and marker["impact"]:
            signals.setdefault(mid, marker["impact"])
    for target, sources in graph.items():
        for mid in sources:
            if mid in docs:
                reverse[mid].add(target)
            else:
                reasons[target].add("unavailable_reference")
                signals[target] = None
    # A shared concept suggests a check. It never proves a contradiction.
    for mid, profile in profiles.items():
        if mid not in docs or docs[mid]["origin"] != "teacher" and docs[mid]["consolidation"] != "consolidated":
            continue
        terms = profile.get("concepts", []) + profile.get("previous_concepts", [])
        for term in terms:
            for target in topics[_words(term)]:
                if mid == target or mid in graph.get(target, ()):
                    continue
                stamp = signals.get(mid, observed[mid]["impact"])
                if stamp is None or stamp > profiles[target]["reviewed"]:
                    peers[target].add(mid)
    # A reviewed compatible intermediate stops further propagation. A missing
    # source or unresolved contradiction cannot be cleared with a later date.
    for source, stamp in signals.items():
        seen = {source}
        queue = deque([source])
        while queue:
            for target in reverse[queue.popleft()]:
                if target in seen:
                    continue
                seen.add(target)
                if stamp is not None and profiles.get(target, {}).get("reviewed", 0) >= stamp:
                    continue
                reasons[target].add(source)
                queue.append(target)
    # Keep only IDs for the next fast metadata pass. It must not walk the
    # semantic graph again merely to remember an unresolved dependency.
    state["pending_dependencies"] = sorted(mid for mid in docs if reasons.get(mid) or peers.get(mid))
    return statuses, reasons, peers


def _results(data, docs, graph, scope, details):
    state = _state(data)
    statuses, reasons, peers = _impact(data, docs, graph)
    counts, records, others = defaultdict(int), [], 0
    in_scope = {mid for mid, row in docs.items()
                if not scope or any(spaces.under(row["path"], p) for p in scope)}
    # A changed register or Markdown file can point to sources that were not
    # in the pre-scan graph. Report the new paths without silently reading them.
    unchecked = (_closure(in_scope, graph) & docs.keys()) - in_scope if scope else set()
    if unchecked:
        reverse = defaultdict(set)
        for owner, refs in graph.items():
            for ref in refs:
                reverse[ref].add(owner)
        for source in unchecked:
            for target in _closure([source], reverse) & in_scope:
                reasons[target].add(source)
    dependents = []
    duplicates = defaultdict(list)
    for mid, row in docs.items():
        if row["presence"] == "present":
            duplicates[row["sha256"]].append(mid)
    for mid, row in sorted(docs.items(), key=lambda pair: pair[1]["path"]):
        profile = state["profiles"].get(mid, {})
        status = statuses[mid]
        if (reasons[mid] or peers[mid]) and status not in {"confirmed", "possible"} and row["presence"] == "present":
            status = "needs_review"
        if mid not in in_scope:
            if status in {"possible", "confirmed", "needs_review"}:
                others += 1
            if (reasons[mid] | peers[mid]) & in_scope:
                # The catalogue points to these documents. We have not scanned
                # their current contents and must not present them as verified.
                dependents.append({"material_id": mid, "path": row["path"],
                                   "affected_by": sorted(reasons[mid] & in_scope),
                                   "concept_matches": sorted(peers[mid] & in_scope)})
            continue
        counts[status] += 1
        if not details and status == "current" and not scope:
            continue
        item = {"material_id": mid, "path": row["path"], "content_version": row["content_version"],
                "presence": row["presence"], "origin": row["origin"], "status": status}
        if reasons[mid]:
            item["affected_by"] = sorted(reasons[mid])
        if peers[mid]:
            item["concept_matches"] = sorted(peers[mid])
        if row["origin"] == "ai" and row["content_version"] > profile.get("version", 1):
            item["protect_edits"] = True
        if details:
            item["dependencies"] = sorted(dep for dep in graph.get(mid, ()) if dep in docs)
            if profile:
                item["last_review"] = {k: v for k, v in profile.items() if k != "depends_on"}
        records.append(item)
    affected = []
    for sitting in data.get("issued_materials", {}).values():
        ids = []
        for mid, digest in sitting["documents"].items():
            row = docs.get(mid)
            if scope and mid not in in_scope and not (reasons[mid] | peers[mid]) & in_scope:
                continue
            if (not row or row["presence"] != "present" or row["sha256"] != digest
                    or reasons[mid] or peers[mid] or statuses[mid] in {"possible", "confirmed"}):
                ids.append(mid)
        if ids:
            affected.append({"assessment": sitting["assessment"], "sitting": sitting["sitting"],
                             "materials": sorted(ids)})
    return {"counts": dict(counts), "materials": records, "outside_scope_pending": others,
            "sittings_to_compare": affected, "dependents_to_check": dependents,
            "dependencies_to_check": sorted(docs[mid]["path"] for mid in unchecked),
            "duplicate_candidates": [sorted(group) for group in duplicates.values() if len(group) > 1
                                     and (not scope or any(spaces.under(docs[m]["path"], p)
                                                           for m in group for p in scope))]}


def check(root, *, sync=False, scope=None, details=False):
    """Preview by default. --sync commits one private inventory transaction, not repairs."""
    root = project._root(root)
    stored = preflight(root)
    config = project.load_project(root)
    context = (catalog.transaction(root) if sync else nullcontext(
        catalog.CatalogTransaction(root / project.management_dir(root), preview=stored)))
    with context as tx:
        if sync and stored != tx.original:
            raise ValueError("El catálogo ha cambiado / Catalogue changed.")
        policy = spaces.corpus_policy(root, config)
        effective = {**config, "sources": policy}
        previous = _documents(effective, tx.data)
        paths = _expand(scope, previous, _graph(tx.data, previous))
        private = set()

        def screen(path):
            if suspected_private(path):
                private.add(path)
                return True
            return False

        if paths:
            catalog._selection(effective, paths)  # Reject a scope in a private or excluded space.
            if any(suspected_private(p) for p in paths):
                raise ValueError("Revisa la privacidad del alcance / Check scope for private data.")
        changes = catalog.reconcile(root, scope=_inventory_roots(effective, paths), tx=tx, screen=screen)
        # Reconciliation can add bindings for newly excluded items. Reload the
        # effective selection before looking at links or pedagogical profiles.
        current = project.load_project(root)
        if any(config.get(k) != current.get(k) for k in ("map", "sources", "spaces")):
            raise ValueError("Ha cambiado el alcance / Course scope changed.")
        effective = {**current, "sources": spaces.corpus_policy(root, current)}
        docs = _documents(effective, tx.data)
        _observe(tx.data, docs)
        links = dependencies.refresh_dependencies(root, changes["moves"], observe=tx, scope=paths,
                                                  screen=suspected_private)
        coverage = _coverage(root, effective, tx.data, docs, paths)
        state = _state(tx.data)
        if sync and not paths:
            if effective.get("map"):
                state["map_stamp"] = map_stamp(root, effective)
            else:
                state.pop("map_stamp", None)
        periods = _periods(state, coverage, full=not paths, sync=sync)
        report = _results(tx.data, docs, _graph(tx.data, docs), paths, details)
        if any(tx.original.get(field, {}).get(item["path"]) != tx.data.get(field, {}).get(item["path"])
               for item in changes["pending"] for field in ("incidents", "identity_questions")):
            report["new_incidents"] = True
        report["unavailable_scope"] = [p for p in paths or []
                                       if not any(spaces.under(r["path"], p) for r in docs.values())]
        if tx.original.get("coherence") != state:
            tx.event("coherence_check", scope=paths, counts=report["counts"],
                     coverage=coverage["status"])
        if sync:
            tx.flush()
            report["token"] = _token(tx.data, current)
        elif preflight(root) != tx.original:
            raise ValueError("Catálogo modificado durante la lectura / Catalogue changed during review.")
        changes.pop("revision", None)
        flagged = (changes["pending"] or report["duplicate_candidates"] or links["pending_links"]
                   or report["unavailable_scope"] or report["sittings_to_compare"] or report["dependents_to_check"]
                   or report["dependencies_to_check"]
                   or links["needs_review"] or coverage["status"] not in {"no_map", "indexed", "partial"}
                   or any(k != "current" for k in report["counts"]))
        return {**report, "status": "review" if flagged else "ok", "read_only": not sync,
                "revision": tx.data["revision"], "scope": paths, "changes": changes,
                "privacy_review": sorted(private), "links": links, "map": coverage, **periods}


def _text(value, label, limit=2000):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError(f"Texto no válido / Invalid text: {label}")
    return value.strip()


def _strings(items, label):
    if not isinstance(items, list):
        raise ValueError(f"Se requiere una lista / Expected a list: {label}")
    return list(dict.fromkeys(_text(item, label, 400) for item in items))


def _verified(root, row):
    path = project._safe_path(root, row["path"])
    if (row["presence"] != "present" or not path.is_file() or catalog.unreadable_entry(path.lstat())
            or catalog._digest(path) != row["sha256"]):
        raise ValueError("Material cambiado o inaccesible / Changed or unavailable material: " + row["path"])


def _acknowledge_links(data, docs, changed):
    """Advance evidence for reviewed Markdown without rewriting it or overriding pinned hashes."""
    for mid, binding in data.get("derived_documents", {}).items():
        if mid not in docs or docs[mid]["sha256"] != binding["sha256"]:
            continue
        resolved = set()
        for ref in binding["refs"].values():
            source = ref["material_id"]
            if source not in docs or docs[source]["presence"] != "present" or ref.get("reviewed_hash"):
                continue
            if (changed.get(mid, {}).get("status") == "current"
                    or (changed.get(source, {}).get("status") == "current"
                        and changed[source]["change"] in {"editorial", "presentation"}
                        and ref["content_version"] == docs[source]["content_version"] - 1)):
                ref["content_version"] = docs[source]["content_version"]
                resolved.add(source)
        binding["issues"] = sorted(set(binding["issues"]) - resolved)


def _profile(entry, mid, resolve, data):
    if set(entry) - (DETAILS | {"material", "content_version", "status", "change", "evidence",
                                "summary", "depends_on"}):
        raise ValueError("Campo de revisión desconocido / Unknown review field.")
    version = entry.get("content_version")
    if type(version) is not int or data["materials"][mid]["content_version"] != version:
        raise ValueError("La versión ya no coincide / Material version mismatch.")
    status, change = entry.get("status"), entry.get("change")
    if (not isinstance(status, str) or status not in STATUSES
            or not isinstance(change, str) or change not in CHANGES
            or status == "current" and change in {"retired", "unknown"}
            or change == "new" and version != 1):
        raise ValueError("Revisa el estado y el cambio / Check review status and change.")
    previous = _state(data)["profiles"].get(mid, {})
    profile = {"version": version, "status": status, "change": change,
               "evidence": _text(entry.get("evidence"), "evidence"),
               "summary": _text(entry.get("summary"), "summary"),
               "reviewed": data["revision"] + 1}
    retain = previous.get("version") == version or change in {"editorial", "presentation"}
    for key in DETAILS:
        profile[key] = _strings(entry.get(key, previous.get(key, []) if retain else []), key)
    profile["previous_concepts"] = (previous.get("concepts", []) if previous.get("version") != version
                                    else previous.get("previous_concepts", []))
    # Preserve the teacher's explicit dependencies until a replacement is supplied.
    profile["depends_on"] = (sorted({resolve(ref) for ref in _strings(entry["depends_on"], "depends_on")})
                             if "depends_on" in entry else previous.get("depends_on", []))
    if mid in profile["depends_on"]:
        raise ValueError("Autorreferencia / Self-reference.")
    return profile


def record(root, report):
    """Record grounded agent/teacher judgments. No inference from timestamps or grades."""
    root = project._root(root)
    stored = preflight(root)
    if not isinstance(report, dict) or set(report) - {"token", "reviews", "monthly"}:
        raise ValueError("Formato de revisión no válido / Invalid review format.")
    entries = report.get("reviews", [])
    monthly = report.get("monthly")
    if (monthly not in (None, "offered", "completed") or not isinstance(entries, list)
            or not entries and not monthly):
        raise ValueError("Revisión vacía o inválida / Empty or invalid review.")
    with catalog.transaction(root) as tx:
        config = project.load_project(root)
        data = tx.data
        if stored != data or report.get("token") != _token(data, config):
            raise ValueError("Repetir la comprobación / Stale consistency check.")
        effective = {**config, "sources": spaces.corpus_policy(root, config)}
        docs = _documents(effective, data)
        state = _state(data)
        names = {row["path"]: mid for mid, row in docs.items()}

        def resolve(value):
            if not isinstance(value, str):
                raise ValueError("Identificador de material no válido / Invalid material reference.")
            key = names.get(value, value)
            if key not in docs or key not in state["observed"]:
                raise ValueError("Material sin verificar o fuera de ámbito / Unverified or excluded material.")
            return key

        changed = {}
        for entry in entries:
            if not isinstance(entry, dict):
                raise ValueError("Revisión no válida / Invalid review.")
            mid = resolve(entry.get("material"))
            if mid in changed:
                raise ValueError("Revisión duplicada / Duplicate review.")
            changed[mid] = _profile(entry, mid, resolve, data)
        for mid, profile in changed.items():
            state["profiles"][mid] = profile
            marker = state["observed"][mid]
            if marker["version"] != profile["version"]:
                raise ValueError("Repetir la comprobación / Rescan material.")
            marker["impact"] = (marker["prior"] if profile["change"] in {"editorial", "presentation"}
                                else marker["changed"])
        graph = _graph(data, docs)
        # Recheck the actual files, not just the catalogue revision. Only a
        # judgment of currency requires access to the full upstream chain.
        required = _closure({key for key, value in changed.items() if value["status"] == "current"}, graph)
        for key in required | changed.keys():
            if key not in docs:
                raise ValueError("Dependencia fuera de alcance / Dependency outside scope.")
            _verified(root, docs[key])
        _, reasons, _ = _impact(data, docs, graph)
        if any(reasons[mid] and item["status"] == "current" for mid, item in changed.items()):
            raise ValueError("Dependencia pendiente / Unresolved dependency.")
        _acknowledge_links(data, docs, changed)
        if monthly:
            state["month"] = _calendar()[1]
        if project.load_project(root) != config:
            raise ValueError("Configuración modificada / Course settings changed.")
        tx.event("coherence_review", monthly=monthly, reviews=changed)
        tx.flush()
        return {"status": "recorded", "reviewed": sorted(changed), "revision": data["revision"]}
