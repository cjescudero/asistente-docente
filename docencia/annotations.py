"""Private overlays on closed scans. Never write to the grading record."""
from __future__ import annotations

import base64
import hashlib
import json
import os
import secrets
import sqlite3
from contextlib import closing
from fractions import Fraction
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .evidence_links import project
from .manuscripts import PLUGIN, image, literal, require

STALE = "Review sources, positions and notes / Revisa fuentes, posiciones y notas"


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=True).encode()).hexdigest()


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, key)
        result[key] = value
    return result


def points(value):
    require(type(value) in (str, int, float))
    return Fraction(str(value))


def fmt(value):
    # Keep recurring fractions exact, and finite decimals readable.
    for places in range(7):
        scaled = value * 10**places
        if scaled.denominator == 1:
            digits = str(scaled.numerator).zfill(places + 1)
            return digits[:-places] + "." + digits[-places:] if places else digits
    return str(value)


def brief(value):
    require(len(literal(value)) <= 80 and not any(ord(c) < 32 for c in value))
    return value


class Exam:
    def __init__(self, folder):
        self.root = Path(folder).resolve()
        require(self.root.is_dir() and not self.root.is_relative_to(PLUGIN))
        self.db = self.root / "annotation-notes.sqlite3"
        require(not self.db.is_symlink())
        with closing(sqlite3.connect(self.db)) as db:
            db.execute("CREATE TABLE IF NOT EXISTS review (id INTEGER PRIMARY KEY, token TEXT, edits TEXT)")

    def read(self, name):
        require(Path(name).name == name and name not in ("", ".", ".."))
        path = self.root / name
        require(not path.is_symlink() and path.is_file())
        return path.read_bytes()

    def load(self, name):
        return json.loads(self.read(name), object_pairs_hook=unique)

    def prepare(self):
        plan = self.load("annotations.json")
        lang = plan["language"]
        require(lang in ("es", "en"))
        transcript = self.load("transcription.json")
        require(transcript["closed"] is True, "Close transcription / Cierra la transcripción")
        evaluation = self.load("evaluation.json")
        code = plan["code"]
        require(isinstance(evaluation["codes"], list) and evaluation["codes"].count(code) == 1)
        invalid = project(evaluation, self.root / "evaluation.json", lang)
        require(not any(owner == code for owner, _ in invalid), STALE)
        criteria = evaluation["indicators"]
        scale = points(evaluation["grade_max"])
        require(scale > 0 and criteria and sum(points(i["weight"]) for i in criteria.values()) == 100)
        require(isinstance(plan["sources"], list))
        sources = {literal(name): hashlib.sha256(self.read(name)).hexdigest()
                   for name in plan["sources"]}
        require(sources, "Rubric required / Falta la rúbrica")
        pages = {}
        last = 0
        for p in plan["pages"]:
            n = p["number"]
            require(type(n) is int and n > last)
            last = n
            raw = image(self.root, p["file"])
            mime = "png" if p["file"].endswith(".png") else "jpeg"
            pages[n] = dict(number=n, image=f"data:image/{mime};base64," + base64.b64encode(raw).decode(),
                            marks=[], subtotals="")
        require(pages and list(pages) == [p["page"] for p in transcript["pages"]], STALE)
        require(len({p["file"] for p in plan["pages"]}) == len(pages))
        total = Fraction()
        pending = False
        used = set()
        exercise_ids = set()
        count = 0
        for exercise in plan["exercises"]:
            title = literal(exercise["id"])
            require(title not in exercise_ids)
            exercise_ids.add(title)
            scope = exercise["pages"]
            require(scope and scope == sorted(set(scope)) and set(scope) <= pages.keys())
            subtotal = possible = Fraction()
            incomplete = False
            marks = exercise["marks"]
            require(marks)
            for mark in marks:
                ids = mark["criteria"]
                n, box = mark["page"], mark.get("box")
                require(ids and type(n) is int and n in pages and isinstance(ids, list))
                mode = mark["mode"]
                require(mode in ("passage", "blank", "omission", "pending"))
                require(len(ids) == 1 or mode == "blank")
                if mode == "blank":
                    require(len(marks) == 1 and exercise.get("blank_verified") is True)
                if mode == "passage":
                    require(isinstance(box, list) and len(box) == 4)
                    x, y, w, h = map(points, box)
                    require(0 <= x < x+w <= 1 and 0 <= y < y+h <= 1)
                    box = list(map(float, (x, y, w, h)))
                else:
                    require(box is None)
                score = maximum = Fraction()
                for key in ids:
                    require(key in criteria and key not in used, str(key))
                    used.add(key)
                    item = criteria[key]
                    row = item["rows"][code]
                    limit, weight = points(item["max_score"]), points(item["weight"])
                    require(weight > 0 and limit > 0)
                    maximum += limit
                    possible += weight * scale / 100
                    status = row["status"]
                    if mode == "pending":
                        require(status == "pending" and row.get("score") is None and "adjustment" not in row)
                        incomplete = pending = True
                        continue
                    require(status == ("blank" if mode == "blank" else "evidence"))
                    effective = points(row.get("adjustment", row)["score"])
                    require(0 <= effective <= limit and (mode != "blank" or effective == 0))
                    if mode == "omission":
                        require(effective < limit)
                    if "levels" in item:
                        require(effective in map(points, item["levels"]))
                    score += effective
                    subtotal += effective * weight * scale / (limit * 100)
                kind = ("pending" if mode == "pending" else "correct" if score == maximum
                        else "error" if not score else "partial")
                count += 1
                label = "?" if kind == "pending" else fmt(score)
                pages[n]["marks"].append(dict(id=str(count), number=count, codes=", ".join(ids),
                    score=f"{label} / {fmt(maximum)}", note=brief(mark["note"]),
                    comment=literal(mark["comment"]), locator=literal(mark["locator"]), kind=kind, box=box))
            total += subtotal
            line = f"{title} · {'?' if incomplete else fmt(subtotal)} / {fmt(possible)}"
            for n in scope:
                pages[n]["subtotals"] = (pages[n]["subtotals"] + "   " + line).strip()
        require(used == criteria.keys() and all(p["subtotals"] or p["marks"] for p in pages.values()))
        state = "pending" if pending else "approved" if evaluation.get("approved", {}).get(code) is True else "provisional"
        data = dict(language=lang, pages=list(pages.values()), state=state,
                    total=f"{'?' if pending else fmt(total)} / {fmt(scale)}")
        return data, digest([plan, transcript, evaluation, sources, data])

    def state(self, *, draft=False, confirm=None, change=None):
        data, token = self.prepare()
        with closing(sqlite3.connect(self.db)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT token, edits FROM review WHERE id=1").fetchone()
            edits = json.loads(row[1]) if row and row[0] == token else {}
            if confirm is not None:
                require(secrets.compare_digest(token, confirm), STALE)
            elif not draft:
                require(row and row[0] == token, STALE)
            if change is not None:
                require(not draft and change["revision"] == digest([token, edits]), STALE)
                require(change["id"] in {m["id"] for p in data["pages"] for m in p["marks"]})
                edits[change["id"]] = brief(change["note"])
            if confirm is not None or change is not None:
                db.execute("INSERT OR REPLACE INTO review VALUES(1,?,?)", (token, json.dumps(edits)))
        for page in data["pages"]:
            for mark in page["marks"]:
                mark["note"] = edits.get(mark["id"], mark["note"])
        return dict(data, revision=digest([token, edits]), draft=draft, token=token,
                    tracked="transcripts" in self.load("evaluation.json"))


def server(exam, draft=False):
    prefix = "/" + secrets.token_urlsafe(24) + "/"

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def handle_route(self):
            host = f"127.0.0.1:{self.server.server_port}"
            if self.headers.get("Host") != host:
                return self.send_error(403)
            try:
                if self.command == "POST":
                    require(not draft and self.path == prefix+"note" and
                            self.headers.get("Origin") == "http://"+host and
                            self.headers.get_content_type() == "application/json")
                    size = int(self.headers.get("Content-Length", "0"))
                    require(0 < size < 4096)
                    body = json.dumps(exam.state(change=json.loads(self.rfile.read(size))))
                    mime = "application/json"
                else:
                    if self.path == prefix+"current":
                        state = exam.state(draft=draft)
                        body = json.dumps({"revision": state["revision"]})
                        mime = "application/json"
                    else:
                        require(self.path == prefix)
                        data = json.dumps(exam.state(draft=draft)).replace("<", "\\u003c")
                        body = (PLUGIN/"assets/anotaciones.html").read_text(encoding="utf-8").replace("/*DATA*/null", data)
                        mime = "text/html; charset=utf-8"
            except (KeyError, TypeError, ValueError, OSError, ArithmeticError, sqlite3.Error):
                return self.send_error(409, "Check revision / Revisa la version")
            payload = body.encode()
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'unsafe-inline'; "
                             "style-src 'unsafe-inline'; img-src data:; connect-src 'self'; frame-ancestors 'none'")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        do_GET = do_POST = handle_route

    http = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    return http, f"http://127.0.0.1:{http.server_port}{prefix}"


def export(exam, output):
    """Render only public-facing marks, never the grading matrix or long explanations."""
    from playwright.sync_api import sync_playwright
    data = exam.state()
    target = Path(output).resolve()
    require(target.suffix.lower() == ".pdf" and not target.is_relative_to(PLUGIN) and not target.exists())
    for page in data["pages"]:
        for mark in page["marks"]:
            del mark["comment"], mark["locator"]
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("ASISTENTE_DOCENTE_CHROMIUM") or None)
        page = browser.new_page(offline=True)
        page.set_content((PLUGIN/"assets/anotaciones-pdf.html").read_text(encoding="utf-8"))
        page.evaluate("data=>render(data)", data)
        body = page.pdf(prefer_css_page_size=True, print_background=True)
        browser.close()
    require(exam.state()["revision"] == data["revision"], STALE)
    with target.open("xb") as stream:
        stream.write(body)
