import json
from pathlib import Path
import tempfile
import threading
import unittest
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from docencia.manuscripts import Review, server
from examples.manuscritos.demo import create


class ManuscriptTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "sample"
        self.out = self.root.parent / "result"
        create(self.root)
        self.review = Review(self.root)

    def act(self, action, text=""):
        return self.review.change(dict(action=action, text=text, revision=self.review.state()["revision"]))

    def test_rounds_defer_resume_close(self):
        original = (self.root/"revision.json").read_bytes()
        with self.assertRaises(ValueError):
            self.act("close")
        self.act("interpret", "trazo")
        pending = self.review.pending()
        self.assertTrue(Path(pending["current"]["crop"]).exists())
        reply = dict(revision=pending["revision"], id="a", options=["7", "1"], reason="barra")
        self.act("interpret", "travesaño")
        with self.assertRaises(ValueError):
            self.review.change(reply, agent=True)
        for i in range(2):
            if i:
                self.act("interpret", "comparar con y")
            reply["revision"] = self.review.pending()["revision"]
            state = self.review.change(reply, agent=True)
            self.assertEqual(state["done"], 0)
            self.assertEqual(state["current"]["id"], "a")
        self.assertEqual(self.act("defer")["current"]["id"], "b")
        self.review = Review(self.root)
        self.assertEqual(self.review.state()["current"]["id"], "b")
        back = self.act("illegible")
        self.assertEqual(back["pass"], 2)
        self.assertEqual(len(back["current"]["rounds"]), 2)
        self.act("accept", " 7² ")
        with self.assertRaises(ValueError):
            self.review.export(self.out)
        self.act("close")
        with self.assertRaises(ValueError):
            self.act("close")
        self.review.export(self.out)
        text = (self.out/"transcription.txt").read_text(encoding="utf-8")
        self.assertIn("x =  7²     y = [ilegible]\n[fig.png]", text)
        self.assertIn("Página 3", text)
        self.assertIn("4\t3\t6", text)
        md = (self.out/"document.md").read_text(encoding="utf-8")
        self.assertIn(r"$A=\frac{x y}{2}$", md)
        self.assertIn("| 4 | 3 | 6 |", md)
        web = (self.out/"document.html").read_text(encoding="utf-8")
        self.assertIn("data:image/png;base64,", web)
        self.assertIn("<td>2</td><td></td>", web)
        self.assertEqual((self.out/"fig.png").read_bytes(), (self.root/"fig.png").read_bytes())
        self.assertEqual((self.root/"revision.json").read_bytes(), original)
        exported = (self.out/"transcription.json").read_text(encoding="utf-8")
        for token in ("barra", "travesaño", "hint", "choices", "reason", "crop"):
            self.assertNotIn(token, exported)
        with self.assertRaises(ValueError):
            self.review.export(self.out)

    def test_uncertain_formula_in_table_and_untrusted_text(self):
        folder = self.root.parent/"table"
        create(folder, "en")
        file = folder/"revision.json"
        doc = json.loads(file.read_text())
        first = doc["pages"][0]["parts"][1]
        doc["pages"] = [dict(page=4, parts=["<script>test()</script>",
                              dict(header=False, table=[[first, ""]])])]
        file.write_text(json.dumps(doc))
        review = Review(folder)
        self.assertEqual(review.state()["current"]["page"], 4)
        review.change(dict(action="accept", revision=0, text="3"))
        self.assertIn("x = 3", review.digital()[-1])
        self.assertNotIn("<script>test()", review.digital()[-1])
        self.assertNotIn("<th>", review.digital()[-1])
        self.assertFalse(review.state()["closed"])

    def test_protect_evidence(self):
        (self.root/"a.png").write_bytes((self.root/"b.png").read_bytes())
        with self.assertRaises(ValueError):
            self.act("accept", "1")
        self.assertEqual(self.review.state()["revision"], 0)

    def test_invalid_or_identifying_inputs(self):
        file = self.root/"revision.json"
        for field, value in (("anonymized", False), ("name", "Test"), ("id", "b"), ("crop", "../a.png")):
            doc = json.loads(file.read_text(encoding="utf-8"))
            if field in ("crop", "id"):
                doc["pages"][0]["parts"][1]["equation"][1][field] = value
            else:
                doc[field] = value
            temp = self.root.parent/field
            create(temp)
            (temp/"revision.json").write_text(json.dumps(doc), encoding="utf-8")
            with self.assertRaises(ValueError):
                Review(temp)

    def test_local_access_and_stale_tabs(self):
        http, url = server(self.review)
        self.addCleanup(http.server_close)
        thread = threading.Thread(target=http.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(http.shutdown)
        origin = url.rsplit("/", 2)[0]
        for path in (url+"revision.json", url+"b.png", url+"fig.png", origin+"/state"):
            with self.assertRaises(HTTPError):
                urlopen(path, timeout=4)
        with urlopen(url+"state", timeout=4) as response:
            self.assertEqual(json.load(response)["current"]["id"], "a")
        for site, ok in [("https://example.invalid", False), (origin, True), (origin, False)]:
            req = Request(url+"action", data=b'{"revision":0,"action":"defer"}',
                          headers={"Origin":site, "Content-Type":"application/json"})
            if ok:
                with urlopen(req, timeout=4) as response:
                    self.assertEqual(json.load(response)["current"]["id"], "b")
            else:
                with self.assertRaises(HTTPError):
                    urlopen(req, timeout=4)
