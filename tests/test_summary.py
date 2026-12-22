import json
from pathlib import Path
import tempfile
import unittest

from examples.resumen import fixture
from scripts.resumen import Batch


class SummaryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.file = root/"matrix.json"
        self.roster = root/"roster.json"
        self.data = fixture()
        self.batch = Batch(self.file)
        self.write()

    def write(self):
        self.file.write_text(json.dumps(self.data), encoding="utf-8")

    def test_scales_and_missing(self):
        original = self.file.read_bytes()
        s = self.batch.snapshot()[0]
        a,b,c,d = s["rows"]
        self.assertEqual([x["status"] for x in s["rows"]],["approved","provisional","approved","pending"])
        self.assertEqual([x["cells"]["total"]["value"] for x in s["rows"]],[2,8,0,None])
        self.assertEqual(a["cells"]["total"]["proposal"],6)
        self.assertTrue(a["cells"]["total"]["adjusted"])
        first, second = s["tree"]["children"]
        self.assertEqual([first["max"],second["max"]],[6,4])
        section = first["children"][0]
        leaf = section["children"][0]
        self.assertEqual(leaf["max"],3)
        self.assertEqual(d["cells"][section["id"]]["value"],2)
        self.assertEqual(d["cells"][leaf["id"]]["value"],1)
        self.assertIsNone(d["cells"][second["id"]]["value"])
        self.assertEqual(original,self.file.read_bytes())

    def test_multi_section_and_native_max(self):
        ex = self.data["exercises"]
        ex[0]["sections"].extend(ex.pop()["sections"])
        ex[0]["max_score"]=20
        self.write()
        s = self.batch.snapshot()[0]
        node, = s["tree"]["children"]
        self.assertEqual(s["rows"][1]["cells"][node["id"]]["value"],16)
        self.assertEqual(len(node["children"]),2)
        ex[0]["sections"][0]["indicators"].extend(ex[0]["sections"][1]["indicators"])
        self.write()
        with self.assertRaises(ValueError):
            self.batch.snapshot()

    def test_flat_and_stale(self):
        del self.data["exercises"]
        self.write()
        s = self.batch.snapshot()[0]
        node = s["tree"]["children"][0]
        req=dict(revision=s["revision"],id="E001",node=node["id"])
        detail=json.loads(self.batch.serve("detail",req))["items"][0]
        self.assertEqual((detail["value"],detail["proposal"]),(1,3))
        self.assertTrue(detail["adjustment"])
        next(iter(self.data["indicators"].values()))["rows"]["A"].pop("adjustment")
        self.data["approved"]["A"]=False
        self.write()
        with self.assertRaises(ValueError):
            self.batch.serve("detail",req)
        a=self.batch.snapshot()[0]["rows"][0]
        self.assertEqual(a["cells"]["total"]["value"],6)
        self.assertEqual(a["status"],"provisional")

    def test_private_roster(self):
        s=self.batch.snapshot()[0]
        self.assertFalse(s["names"])
        with self.assertRaises(ValueError):
            self.batch.serve("names",dict(revision=s["revision"]))
        roster=dict(official=True,verified=False,basis=self.data["basis"],
                    names={code:"Fictional "+code for code in self.data["codes"]})
        self.batch.roster=self.roster
        for changes in (dict(verified=False),dict(verified=True,basis="wrong"),dict(verified=True,names={})):
            self.roster.write_text(json.dumps({**roster,**changes}))
            with self.assertRaises(ValueError):
                self.batch.snapshot()
        roster["verified"]=True
        self.roster.write_text(json.dumps(roster))
        s=self.batch.snapshot()[0]
        self.assertTrue(s["names"])
        self.assertNotIn("Fictional",json.dumps(s))
        self.assertNotIn(b"Fictional",self.batch.serve("review"))
        req=dict(revision=s["revision"])
        self.assertEqual(json.loads(self.batch.serve("names",req))["E003"],"Fictional C")
        self.assertNotIn(b"Fictional",self.batch.serve("detail",dict(req,id="E003",node="total")))

    def test_multiple_indicators_pending(self):
        first, second=self.data["exercises"]
        first["sections"][0]["indicators"].extend(second["sections"][0]["indicators"])
        self.data["exercises"]=[first]
        self.write()
        s=self.batch.snapshot()[0]
        section=s["tree"]["children"][0]["children"][0]
        self.assertIsNone(s["rows"][-1]["cells"][section["id"]]["value"])
        self.assertEqual(s["rows"][0]["cells"][section["id"]]["value"],2)
        self.assertEqual(len(section["children"]),2)
