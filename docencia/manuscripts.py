"""Private, local manuscript review. The visual reader is the host agent."""
from __future__ import annotations

import hashlib
import json
import re
import secrets
import sqlite3
from contextlib import closing, contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .manuscript_document import atoms, render, resolved

PLUGIN = Path(__file__).resolve().parents[1]
UI = PLUGIN / "assets/manuscritos.html"


def require(condition, message="Invalid review data / Datos de revisión no válidos"):
    if not condition:
        raise ValueError(message)


def literal(value, optional=False):
    require(isinstance(value, str) and (optional or value.strip()) and len(value) <= 10000)
    return value


def options(values):
    require(isinstance(values, list) and len(values) <= 8)
    return [literal(v) for v in values]


def image(root, name):
    require(isinstance(name, str) and re.fullmatch(r"[a-zA-Z0-9_-]+\.(png|jpg|jpeg)", name))
    path = root / name
    require(not path.is_symlink() and path.is_file() and path.resolve().parent == root)
    data = path.read_bytes()
    require(data.startswith(b"\x89PNG\r\n\x1a\n" if name.endswith(".png") else b"\xff\xd8\xff"))
    return data


def prepare(root):
    source = root / "revision.json"
    require(source.is_file() and not source.is_symlink())
    doc = json.loads(source.read_text(encoding="utf-8"))
    require(isinstance(doc, dict) and set(doc) == {"language", "anonymized", "pages"})
    require(doc["language"] in ("es", "en") and doc["anonymized"] is True)
    require(isinstance(doc["pages"], list) and doc["pages"])
    queue, hashes = [], {}
    last = 0
    for page in doc["pages"]:
        require(isinstance(page, dict) and set(page) == {"page", "parts"})
        require(type(page["page"]) is int and page["page"] > last)
        last = page["page"]
        require(isinstance(page["parts"], list) and page["parts"])
        for part in (token for block in page["parts"] for token in atoms(block)):
            if isinstance(part, str):
                literal(part, True)
                continue
            require(isinstance(part, dict))
            if set(part) == {"drawing"}:
                names = [part["drawing"]]
            else:
                require(set(part) == {"id", "text", "choices", "crop", "context"})
                key = literal(part["id"])
                require(re.fullmatch(r"[A-Za-z0-9_-]{1,48}", key) and key not in queue)
                queue.append(key)
                literal(part["text"])
                options(part["choices"])
                names = [part["crop"], part["context"]]
                require(names[0] != names[1])
            for name in names:
                require(isinstance(name, str))
                if name not in hashes:
                    hashes[name] = hashlib.sha256(image(root, name)).hexdigest()
    return dict(document=doc, queue=queue, later=[], rounds={}, decisions={}, revision=0,
                closed=False, hashes=hashes, cycle=1)


class Review:
    def __init__(self, directory):
        self.root = Path(directory).resolve(strict=True)
        require(self.root.is_dir() and not self.root.is_relative_to(PLUGIN))
        self.path = self.root / "revision.sqlite3"
        require(not self.path.is_symlink())
        if not self.path.exists():
            initial = prepare(self.root)
            with self.path.open("xb"):
                pass
            with closing(sqlite3.connect(self.path)) as db, db:
                db.execute("CREATE TABLE review (data TEXT NOT NULL)")
                db.execute("INSERT INTO review VALUES (?)", (json.dumps(initial),))

    @contextmanager
    def transaction(self, revision=None):
        with closing(sqlite3.connect(self.path)) as db, db:
            if revision is not None:
                db.execute("BEGIN IMMEDIATE")
            s = json.loads(db.execute("SELECT data FROM review").fetchone()[0])
            if revision is not None:
                require(type(revision) is int and revision == s["revision"] and not s["closed"],
                        "Reload the current review / Recarga la revisión actual")
            yield s
            if revision is not None:
                s["revision"] += 1
                db.execute("UPDATE review SET data=?", (json.dumps(s, ensure_ascii=False),))

    def evidence(self, s, name):
        require(name in s["hashes"])
        data = image(self.root, name)
        require(hashlib.sha256(data).hexdigest() == s["hashes"][name],
                "Evidence changed / Ha cambiado la imagen")
        return data

    @staticmethod
    def reading(s, part):
        if isinstance(part, str):
            return part
        if "drawing" in part:
            return "[" + part["drawing"] + "]"
        return s["decisions"].get(part["id"], part)["text"]

    def view(self, s):
        doc = s["document"]
        done = len(s["decisions"])
        total = done + len(s["queue"]) + len(s["later"])
        result = dict(revision=s["revision"], language=doc["language"], total=total,
                      done=done, closed=s["closed"], current=None)
        result["pass"] = s["cycle"]
        if not s["queue"]:
            return result
        key = s["queue"][0]
        for page in doc["pages"]:
            parts = [token for block in page["parts"] for token in atoms(block)]
            for i, part in enumerate(parts):
                if isinstance(part, dict) and part.get("id") == key:
                    texts = [self.reading(s, p) for p in parts]
                    result["current"] = dict(part, page=page["page"], before="".join(texts[:i])[-400:],
                                              after="".join(texts[i+1:])[:400],
                                              rounds=s["rounds"].get(key, []))
                    return result
        raise ValueError("Invalid queue")

    def state(self):
        with self.transaction() as s:
            return self.view(s)

    def pending(self):
        with self.transaction() as s:
            view = self.view(s)
            item = view["current"]
            require(item and item["rounds"] and not item["rounds"][-1]["options"],
                    "No pending request / Sin solicitud pendiente")
            for field in ("crop", "context"):
                self.evidence(s, item[field])
                item[field] = str(self.root / item[field])
            return view

    def change(self, request, *, agent=False):
        require(isinstance(request, dict) and type(request.get("revision")) is int)
        with self.transaction(request["revision"]) as s:
            action = request.get("action")
            item = self.view(s)["current"]
            if agent:
                require(item and request.get("id") == item["id"] and item["rounds"]
                        and not item["rounds"][-1]["options"])
                choices = options(request.get("options"))
                require(choices and len(set(choices)) == len(choices))
                for field in ("crop", "context"):
                    self.evidence(s, item[field])
                item["rounds"][-1].update(options=choices, reason=literal(request.get("reason")))
            elif action == "close":
                require(not item)
                for name in s["hashes"]:
                    self.evidence(s, name)
                s["closed"] = True
            else:
                require(item)
                key = item["id"]
                if action == "interpret":
                    hint = literal(request.get("text", ""), True)
                    rounds = s["rounds"].setdefault(key, [])
                    if rounds and not rounds[-1]["options"]:
                        require(hint.strip(), "Request pending / Solicitud pendiente")
                        rounds[-1]["hint"] += "\n" + hint
                    else:
                        rounds.append(dict(hint=hint, options=[], reason=""))
                else:
                    require(action in ("accept", "defer", "illegible"))
                    s["queue"].pop(0)
                    if action == "defer":
                        s["later"].append(key)
                    else:
                        for field in ("crop", "context"):
                            self.evidence(s, item[field])
                        value = literal(request.get("text")) if action == "accept" else (
                            "[ilegible]" if s["document"]["language"] == "es" else "[illegible]")
                        s["decisions"][key] = dict(text=value, status=action)
                    if not s["queue"] and s["later"]:
                        s["queue"], s["later"] = s["later"], []
                        s["cycle"] += 1
        return self.state()

    def digital(self):
        with self.transaction() as s:
            require(not s["queue"] and not s["later"])
            pages = resolved(s["document"]["pages"], s["decisions"])
            drawings = {p["drawing"]: self.evidence(s, p["drawing"])
                        for page in pages for p in page["parts"] if isinstance(p, dict) and "drawing" in p}
            lang = s["document"]["language"]
            label = "Página" if lang == "es" else "Page"
            text = "\n\n".join(f"{label} {p['page']}\n" + "".join(
                self.reading(s, token) for block in p["parts"] for token in atoms(block)) for p in pages)
            md, web = render(pages, drawings, lang)
            return s["closed"], lang, pages, drawings, text, md, web

    def export(self, destination, *, pdf=False):
        closed, lang, pages, drawings, text, md, web = self.digital()
        require(closed, "Close review first / Cierra primero la revisión")
        target = Path(destination).resolve()
        require(not target.is_relative_to(PLUGIN) and not target.exists())
        target.mkdir(mode=0o700)
        for name, data in drawings.items():
            (target / name).write_bytes(data)
        for filename, body in [("transcription.txt", text), ("document.md", md), ("document.html", web)]:
            (target / filename).write_text(body, encoding="utf-8", newline="\n")
        (target / "transcription.json").write_text(json.dumps(dict(closed=True, pages=pages),
                                                    ensure_ascii=False, indent=2), encoding="utf-8")
        if pdf:
            from .render import print_pdf
            return print_pdf(target/"document.html", target/"document.pdf", language=lang)
        return False, "not_requested"


def server(review):
    """Expose one review via an unguessable loopback URL. No directory listing."""
    prefix = "/" + secrets.token_urlsafe(24) + "/"

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def respond(self, obj, mime="application/json", status=200):
            body = obj if isinstance(obj, bytes) else json.dumps(obj).encode()
            self.send_response(status)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'unsafe-inline'; "
                             "style-src 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; "
                             "frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
            self.end_headers()
            self.wfile.write(body)

        def handle_request(self):
            host = f"127.0.0.1:{self.server.server_port}"
            if self.headers.get("Host") != host or not self.path.startswith(prefix):
                return self.respond({"error": "Forbidden"}, status=403)
            route = self.path[len(prefix):].split("?", 1)[0]
            try:
                if self.command == "POST":
                    require(route == "action" and self.headers.get("Origin") == "http://" + host
                            and self.headers.get_content_type() == "application/json")
                    size = int(self.headers.get("Content-Length", "0"))
                    require(0 < size <= 100000)
                    return self.respond(review.change(json.loads(self.rfile.read(size))))
                if not route:
                    return self.respond(UI.read_bytes(), "text/html; charset=utf-8")
                if route == "document":
                    return self.respond(review.digital()[-1].encode(), "text/html; charset=utf-8")
                if route == "state":
                    return self.respond(review.state())
                with review.transaction() as s:
                    current = review.view(s)["current"]
                    require(current and route in (current["crop"], current["context"]))
                    data = review.evidence(s, route)
                return self.respond(data, "image/png" if route.endswith(".png") else "image/jpeg")
            except (ValueError, TypeError, OSError, sqlite3.Error):
                self.respond({"error": "Check images and reload / Comprueba las imágenes y recarga"}, status=409)

        do_GET = do_POST = handle_request

    http = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    return http, f"http://127.0.0.1:{http.server_port}{prefix}"
