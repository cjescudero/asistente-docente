"""Section-scoped checks against closed transcripts, without changing assessments."""
from __future__ import annotations

import copy
import hashlib
import json
from fractions import Fraction
from pathlib import Path, PureWindowsPath


def check(ok, label="Invalid evidence link / Enlace de evidencia no válido"):
    if not ok:
        raise ValueError(label)


def unique(pairs):
    result = {}
    for key, value in pairs:
        check(key not in result)
        result[key] = value
    return result


def read(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique, parse_float=str)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=True,
                                     separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def local(root, name):
    check(isinstance(name, str) and name and not PureWindowsPath(name).drive and "\\" not in name)
    path = root / name
    check(not Path(name).is_absolute() and ".." not in Path(name).parts and
          not path.is_symlink() and path.resolve().is_relative_to(root.resolve()) and path.is_file())
    return path


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for v in value:
            yield from strings(v)
    elif isinstance(value, dict):
        for k, v in value.items():
            if k not in ("id", "status"):
                yield from strings(v)


class Sources:
    def __init__(self, path, matrix):
        self.root = Path(path).resolve().parent
        self.cache = {}
        self.registry = matrix["transcripts"]
        owners = {}
        for sid, source in self.registry.items():
            code = source["code"]
            check(code in matrix["codes"] and source["verified"] is True)
            for key in ("activity_id", "attempt_id"):
                check(source[key] == matrix[key] and isinstance(matrix[key], str) and matrix[key].strip())
            check(isinstance(source["phase"], str) and source["phase"].strip())
            key = (self.root / source["path"]).resolve()
            check(key not in owners)
            owners[key] = sid

    def section(self, code, criterion, link):
        src = self.registry[link["source"]]
        check(src["code"] == code)
        file = local(self.root, src["path"])
        if file not in self.cache:
            self.cache[file] = read(file)
        doc = self.cache[file]
        check(doc["closed"] is True)
        for key in ("code", "activity_id", "attempt_id", "phase"):
            check(key not in doc or doc[key] == src[key])
        check(type(link["page"]) is int and link["page"] > 0)
        page, = [p for p in doc["pages"] if p["page"] == link["page"]]
        check(isinstance(page["parts"], list))
        indexes = link["parts"]
        check(isinstance(indexes, list) and indexes and sorted(set(indexes)) == indexes)
        check(all(type(n) is int and 1 <= n <= len(page["parts"]) for n in indexes))
        blocks = [page["parts"][n-1] for n in indexes]
        drawings = {}
        for block in blocks:
            if isinstance(block, dict) and "drawing" in block:
                name = block["drawing"]
                drawings[name] = hashlib.sha256(local(file.parent, name).read_bytes()).hexdigest()
        check(link["kind"] in ("own", "related"))
        for key in ("section", "concept", "relation", "quote"):
            check(isinstance(link[key], str) and link[key].strip())
        # Literal excerpt or original drawing filename. Never treat a paraphrase as a quotation.
        content = "".join(strings(blocks))
        check(link["quote"] in content or
              (link["kind"] == "own" and not content.strip() and link["quote"] == "[blank]"))
        locator = {k:v for k,v in link.items() if k != "version"}
        return digest([criterion, src, locator, blocks, drawings])


def bind(matrix, path):
    """Seal a new draft only. A changed version must be reviewed, never silently resealed."""
    sources = Sources(path, matrix)
    for criterion, item in matrix["indicators"].items():
        check(set(item["rows"]) == set(matrix["codes"]))
        for code, row in item["rows"].items():
            links = row["links"]
            check(isinstance(links, list) and any(x["kind"] == "own" for x in links))
            for link in links:
                version = sources.section(code, criterion, link)
                check(link.get("version", version) == version, "Revalidation required / Revalidación necesaria")
                link["version"] = version
            versions = [link["version"] for link in links]
            check(len(set(versions)) == len(versions))
            bound = digest([code, criterion, versions])
            check(row.get("link_set", bound) == bound)
            row["link_set"] = bound


def project(matrix, path, language="es"):
    """Build a disposable current view, preserving the original private decisions on disk."""
    if "transcripts" not in matrix:
        check(not any("links" in row or "link_set" in row for item in matrix["indicators"].values() for row in item["rows"].values()))
        return set()
    sources = Sources(path, matrix)
    invalid = set()
    en = language == "en"
    label = "Revalidate evidence" if en else "Revalidar evidencia"
    for criterion, item in matrix["indicators"].items():
        affected = False
        for code, row in list(item["rows"].items()):
            links = row.pop("links", [])
            citations = []
            try:
                check(isinstance(links, list) and any(x["kind"] == "own" for x in links))
                check(row.pop("link_set", None) == digest([code, criterion, [link["version"] for link in links]]))
                for link in links:
                    check(link["version"] == sources.section(code, criterion, link))
                    phase = sources.registry[link["source"]]["phase"]
                    tag = ("Related" if en else "Complementaria") if link["kind"]=="related" else ("Own" if en else "Propia")
                    citations.append(f'{tag} · {phase} · {link["section"]} · p. {link["page"]} '
                                     f'[{",".join(map(str,link["parts"]))}] · «{link["quote"]}» · '
                                     f'{link["concept"]} → {link["relation"]} · {link["version"][:12]}')
            except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError, RuntimeError):
                affected = True
                invalid.add((code, criterion))
                matrix.get("approved", {}).pop(code, None)
                why = ("Missing, changed or unverified transcript. Review decisions before reuse." if en else
                       "Transcripción ausente, modificada o sin verificar. Revisar las decisiones antes de reutilizarlas.")
                # Keep the locator, never the outdated quote or score.
                locations = []
                if isinstance(links, list):
                    for link in links:
                        if isinstance(link, dict):
                            locations.append(f'{link.get("section","?")} · p. {link.get("page","?")}')
                item["rows"][code] = dict(status="pending", evidence=" · ".join([label]+locations), reason=why)
            else:
                row["evidence"] += "\n" + "\n".join(citations)
        if affected:
            item.update(references=[], threshold=label, rationale=label, comparison_pending=True)
    del matrix["transcripts"]
    return invalid


def exported(matrix, code):
    """Bind the export to the exact decision for this person, not the entire class."""
    return digest([matrix["activity_id"],matrix["attempt_id"],matrix["grade_max"],
                   matrix.get("approved",{}).get(code),
                   {key:[item["weight"],item["max_score"],item["rows"][code]]
                    for key,item in matrix["indicators"].items()}])


def check_export(evaluation, path, *, seal=False, grade_max=None):
    if "evidence_matrix" not in evaluation:
        check(not seal)
        return
    link = evaluation.pop("evidence_matrix")
    source = local(Path(path).resolve().parent, link["path"])
    matrix = read(source)
    check("transcripts" in matrix and all(matrix[k] == evaluation[k] for k in ("activity_id","attempt_id")))
    if grade_max is not None:
        check(Fraction(str(grade_max)) == Fraction(str(matrix["grade_max"])), "grade_max")
    mapping = link["codes"]
    check(link["verified"] is True and len(set(mapping.values())) == len(mapping))
    affected = {code for code, _ in project(copy.deepcopy(matrix), source)}
    rubric = {item["id"]:item for item in evaluation["rubric"]}
    check(set(rubric) == set(matrix["indicators"]))
    for key, item in matrix["indicators"].items():
        check(all(Fraction(str(item[k])) == Fraction(str(rubric[key][k])) for k in ("max_score","weight")))
    revisions = {}
    for entry in evaluation["evaluations"]:
        if entry["status"] != "evaluated":
            continue
        check("student_id" in entry)
        code = mapping[entry["student_id"]]
        check(code in matrix["codes"] and code not in affected, "Stale evidence / Revalidar evidencia")
        for criterion in entry["criteria"]:
            row = matrix["indicators"][criterion["id"]]["rows"][code]
            check(row["status"] != "pending" and Fraction(str(criterion["score"])) ==
                  Fraction(str(row.get("adjustment", row)["score"])))
        revisions[code] = digest([exported(matrix, code), entry])
    if seal:
        check("revisions" not in link)
        evaluation["evidence_matrix"] = dict(link, revisions=revisions)
    else:
        check(link["revisions"] == revisions, "Revalidate feedback / Revalidar comentarios")
