"""Private read-only grade summary / Resumen privado de un lote ya evaluado."""
import argparse
import hashlib
import json
import re
import secrets
import sys
from fractions import Fraction
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from docencia.evidence_links import project
from scripts.calibracion import interpretation, unique, number, report, require

UI = Path(__file__).resolve().parents[1] / "assets/resumen.html"


def read(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique, parse_float=str)


def aggregate(data, language, revision, names=False):
    """Use exact weighted points up to the browser boundary. Never derive grades from text."""
    require("transcripts" not in data, "Verify evidence first / Verifica primero las evidencias")
    items = data["indicators"]
    codes = data["codes"]
    approvals = data.get("approved", {})
    require(isinstance(approvals, dict) and approvals.keys() <= set(codes)
            and all(type(v) is bool for v in approvals.values()), "approved")
    require(isinstance(codes, list) and codes and len(set(codes)) == len(codes)
            and all(isinstance(c, str) and c.strip() for c in codes), "codes")
    maximum = number(data["grade_max"])
    weights = {k: number(i["weight"]) for k, i in items.items()}
    require(sum(weights.values()) == 100 and min(weights.values()) > 0 and maximum > 0, "weight")
    groups = {}
    leaves = {}
    # Use explicit hierarchy only. Existing flat rubrics keep their indicator columns.
    def node(label, keys, children, limit, key=None):
        require(isinstance(label, str) and label.strip() and limit > 0, "label/max")
        uid = "total" if key == "total" else f"n{len(groups)}"
        groups[uid] = (keys, limit, sum(weights[k] for k in keys))
        return dict(id=uid, label=label, max=float(limit), children=children)

    def branch(group, depth):
        parts = group["sections"] if depth == 1 else group["indicators"]
        require(isinstance(parts, list) and parts, "sections/indicators")
        children = [branch(p, 2) if depth == 1 else leaves[p] for p in parts]
        keys = [k for child in children for k in groups[child["id"]][0]]
        default = maximum * sum(weights[k] for k in keys) / 100
        return node(group["label"], keys, children, number(group["max_score"]) if "max_score" in group else default)

    for k, item in items.items():
        require(set(item["rows"]) == set(codes), "rows")
        leaves[k] = node(k, [k], [], number(item["max_score"]))
    if "exercises" in data:
        require(isinstance(data["exercises"], list), "exercises")
        children = [branch(g, 1) for g in data["exercises"]]
    else:
        children = list(leaves.values())
    keys = [k for child in children for k in groups[child["id"]][0]]
    require(len(keys) == len(items) and set(keys) == set(items), "indicator coverage")
    tree = node("Total", keys, children, maximum, "total")
    rows, details = [], {}
    for index, code in enumerate(codes, 1):
        alias = f"E{index:03d}"
        ratios, details[alias] = {}, {}
        for k, item in items.items():
            raw = item["rows"][code]
            change = raw.get("adjustment")
            limit = number(item["max_score"])
            if raw["status"] == "pending":
                require(raw.get("score") is None and "adjustment" not in raw, "pending")
                proposal = actual = None
            else:
                require(raw["status"] in ("evidence", "blank"), "status")
                proposal = number(raw["score"])
                actual = number(change["score"]) if change is not None else proposal
                require(0 <= actual <= limit and 0 <= proposal <= limit, "score")
                if "levels" in item:
                    require({proposal, actual} <= set(map(number, item["levels"])), "levels")
                ratios[k] = (proposal * weights[k] / limit, actual * weights[k] / limit)
            reason = raw["reason"]
            reading = interpretation(raw, limit, language)
            if reading:
                reason += "\n" + reading
            details[alias][k] = dict(label=k, status=raw["status"], reason=reason, evidence=raw["evidence"],
                proposal=None if proposal is None else float(proposal),
                value=None if actual is None else float(actual), max=float(limit),
                adjustment=change["reason"] if change is not None else "")
        cells = {}
        for uid, (keys, limit, weight) in groups.items():
            valid = all(k in ratios for k in keys)
            def amount(pos):
                return float(limit * sum(ratios[k][pos] for k in keys) / weight) if valid else None
            cells[uid] = dict(proposal=amount(0), value=amount(1),
                              adjusted=any("adjustment" in items[k]["rows"][code] for k in keys))
        status = ("pending" if cells["total"]["value"] is None else
                  "approved" if approvals.get(code) is True else "provisional")
        rows.append(dict(id=alias, status=status, cells=cells))
    return dict(language=language, revision=revision, names=names, tree=tree, rows=rows), groups, details


class Batch:
    def __init__(self, path, language="es", roster=None):
        self.path, self.language, self.roster = Path(path), language, roster
        self.secret = secrets.token_bytes(32)

    def snapshot(self):
        raw = self.path.read_bytes()
        data = json.loads(raw, object_pairs_hook=unique, parse_float=str)
        names = {}
        if self.roster:
            official = read(self.roster)
            require(official.get("verified") is True and official.get("official") is True
                    and official.get("basis") == data["basis"] and
                    set(official["names"]) == set(data["codes"]), "official roster / lista oficial")
            for i, code in enumerate(data["codes"], 1):
                name = official["names"][code]
                require(isinstance(name, str) and name.strip(), "name")
                names[f"E{i:03d}"] = name
        tracked = "transcripts" in data
        invalid = project(data, self.path, self.language)
        revision = hashlib.blake2b(raw + json.dumps([names, sorted(invalid)]).encode(),
                                   key=self.secret, digest_size=16).hexdigest()
        require(isinstance(data["codes"], list) and all(isinstance(code,str) and code.strip()
                for code in data["codes"]) and len(set(data["codes"])) == len(data["codes"]), "codes")
        aliases = {code: f"E{i:03d}" for i, code in enumerate(data["codes"], 1)}
        # Never pass the original roster or code keys through to the calibration page.
        data["codes"] = list(aliases.values())
        data["approved"] = {aliases[c]: value for c, value in data.get("approved", {}).items()}
        for item in data["indicators"].values():
            item["rows"] = {aliases[c]: r for c, r in item["rows"].items()}
            item["references"] = [aliases[c] for c in item["references"]]
        summary, groups, details = aggregate(data, self.language, revision, bool(names))
        summary["tracked"] = tracked
        summary["invalid"] = len(invalid)
        return summary, groups, details, data, names

    def serve(self, route, request=None):
        summary, groups, details, data, names = self.snapshot()
        if request is not None:
            require(request["revision"] == summary["revision"], "stale")
            if route == "current":
                return b"{}"
            if route == "names":
                require(names, "names")
                return json.dumps(names).encode()
            require(route == "detail", "route")
            row = details[request["id"]]
            response = json.dumps(dict(items=[row[k] for k in groups[request["node"]][0]]), ensure_ascii=False)
        elif route == "review":
            label = "Resumen interactivo" if self.language == "es" else "Interactive summary"
            response = report(data, self.language).replace("<h1>", f'<a href="./">← {label}</a><h1>', 1)
            if summary["tracked"]:
                response = response.replace("</html>", f"""<script>
                async function verify(){{
                  if(document.hidden)return;
                  try{{
                    const result=await fetch('current',{{method:'POST',headers:{{'Content-Type':'application/json'}},
                      body:JSON.stringify({{revision:'{summary["revision"]}'}})}});
                    if(!result.ok)throw Error();
                  }}catch{{document.body.textContent='Review sources and reload / Revisa fuentes y recarga'}}
                }}
                window.addEventListener('focus',verify);setInterval(verify,30000)
                </script></html>""")
        else:
            require(route == "", "route")
            response = UI.read_text(encoding="utf-8").replace("/*DATA*/null", json.dumps(summary, ensure_ascii=False).replace("<", "\\u003c"))
        # Free text must already be de-identified. Reject a known name rather than leaking it.
        if names:
            from html import unescape
            content = unescape(response).casefold()
            require(not any(re.search(r"(?<!\w)" + re.escape(name.casefold()) + r"(?!\w)", content) for name in names.values()), "Check identifying text")
        return response.encode()


def server(batch):
    prefix = "/" + secrets.token_urlsafe(24) + "/"

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def handle_route(self):
            host = f"127.0.0.1:{self.server.server_port}"
            if self.headers.get("Host") != host or not self.path.startswith(prefix):
                return self.send_error(403)
            route = self.path[len(prefix):]
            try:
                request = None
                if self.command == "POST":
                    require(route in ("names", "detail", "current") and self.headers.get("Origin") == "http://" + host
                            and self.headers.get_content_type() == "application/json", "origin")
                    size = int(self.headers.get("Content-Length", "0"))
                    require(0 < size <= 4096, "size")
                    request = json.loads(self.rfile.read(size))
                    require(isinstance(request, dict), "request")
                else:
                    require(route in ("", "review"), "route")
                payload = batch.serve(route, request)
            except (KeyError, TypeError, ValueError, OSError, ArithmeticError, AttributeError):
                return self.send_error(409, "Check batch and reload / Revisa el lote y recarga")
            self.send_response(200)
            self.send_header("Content-Type","application/json" if request is not None else "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'unsafe-inline'; "
                             "style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        do_GET = do_POST = handle_route

    http = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    return http, f"http://127.0.0.1:{http.server_port}{prefix}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch",type=Path)
    parser.add_argument("--verified-roster",type=Path)
    parser.add_argument("--language",choices=["es","en"],default="es")
    args = parser.parse_args()
    batch = Batch(args.batch, args.language, args.verified_roster)
    try:
        batch.serve("review")
        http, url = server(batch)
        with http:
            print(url, flush=True)
            http.serve_forever()
    except KeyboardInterrupt:
        pass
    except (ValueError, KeyError, TypeError, OSError, ArithmeticError, AttributeError):
        parser.error("Check batch, roster and de-identification / Revisa lote, lista y anonimización")
