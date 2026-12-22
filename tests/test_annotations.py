import json
from pathlib import Path
import tempfile
import unittest

from docencia.annotations import Exam
from examples.anotaciones.demo import create


class AnnotationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)/"case"
        create(self.root)
        self.exam = Exam(self.root)
        self.token = self.exam.state(draft=True)["token"]
        self.initial = self.exam.state(confirm=self.token)

    def update(self, name, fun):
        path = self.root/name
        data = json.loads(path.read_text(encoding="utf-8"))
        fun(data)
        path.write_text(json.dumps(data),encoding="utf-8")

    def test_cross_page_and_adjustments(self):
        a,b,c = self.initial["pages"]
        self.assertIn("6 / 8",a["subtotals"])
        self.assertIn(a["subtotals"],b["subtotals"])
        self.assertEqual(a["marks"][0]["kind"],"correct")
        self.assertEqual(b["marks"][0]["kind"],"partial")
        self.assertEqual(c["marks"][0]["score"],"0 / 4")
        self.assertIsNone(c["marks"][0]["box"])
        self.assertEqual(self.initial["total"],"? / 10")
        self.assertNotIn("PRIVATE",json.dumps(self.initial))

    def test_note_and_regrade(self):
        before=(self.root/"evaluation.json").read_bytes()
        change=dict(revision=self.initial["revision"],id="1",note="Nueva")
        self.exam.state(change=change)
        with self.assertRaises(ValueError):
            self.exam.state(change=change)
        self.assertEqual(Exam(self.root).state()["pages"][0]["marks"][0]["note"],"Nueva")
        self.assertEqual(before,(self.root/"evaluation.json").read_bytes())
        def adjust(d):
            d["indicators"]["I"]["rows"]["X"]["adjustment"]["score"]=0
        self.update("evaluation.json",adjust)
        with self.assertRaises(ValueError):
            self.exam.state()
        draft=self.exam.state(draft=True)
        self.assertNotEqual(draft["pages"][0]["marks"][0]["note"],"Nueva")
        self.assertEqual(draft["pages"][0]["marks"][0]["kind"],"error")
        with self.assertRaises(ValueError):
            self.exam.state(confirm=self.token)

    def test_approval_and_omission(self):
        def resolve(d):
            d["indicators"]["P"]["rows"]["X"].update(status="evidence",score=0)
        self.update("evaluation.json",resolve)
        self.update("annotations.json",lambda d:d["exercises"][1]["marks"][0].update(mode="omission"))
        draft=self.exam.state(draft=True)
        self.assertEqual((draft["state"],draft["total"]),("provisional","6 / 10"))
        self.update("evaluation.json",lambda d:d["approved"].update(X=True))
        self.assertEqual(self.exam.state(draft=True)["state"],"approved")

    def test_source_changes(self):
        for name in ("rubric.txt","p3.png","transcription.json"):
            p=self.root/name
            raw=p.read_bytes()
            p.write_bytes(raw+(b"!" if name!="transcription.json" else raw.replace(b"7",b"8")))
            with self.assertRaises(ValueError):
                self.exam.state()
            p.write_bytes(raw)
        self.update("transcription.json",lambda d:d.update(closed=False))
        with self.assertRaises(ValueError):
            self.exam.state(draft=True)

    def test_invalid_coordinates_and_false_blanks(self):
        p=self.root/"annotations.json"
        raw=p.read_bytes()
        for change in (lambda d:d["exercises"][0]["marks"][0].update(box=[0,0,1.1,1]),
                       lambda d:d["exercises"][2].update(blank_verified=False),
                       lambda d:d["exercises"][1]["marks"][0].update(mode="omission"),
                       lambda d:d["exercises"][0]["marks"][1].update(criteria=["I"]),
                       lambda d:d["pages"].pop()):
            self.update("annotations.json",change)
            with self.assertRaises(ValueError):
                self.exam.state(draft=True)
            p.write_bytes(raw)
