"""Only synthetic local submissions. The raw decision record stays untouched."""
from copy import deepcopy
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

from docencia.evidence_links import bind, check_export, project, read
from docencia.grading import export_grades
from docencia.annotations import Exam
from examples.evidencias import create, write
from examples.anotaciones.demo import create as scans
from scripts.resumen import Batch
from scripts.calibracion import report


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)/"batch"
        self.matrix=self.root/"matrix.json"
        self.data=create(self.root)
        self.one,self.two=self.data["indicators"]
        self.b=self.root/"doc-B.json"
        self.source=read(self.b)
        self.parts=self.source["pages"][0]["parts"]
        bind(self.data,self.matrix)
        write(self.matrix,self.data)
        self.batch=Batch(self.matrix)

    def test_selective_cross_and_control(self):
        before=self.matrix.read_bytes()
        s,_,details,_,_=self.batch.snapshot()
        self.assertIn("Complementaria",details["E002"][self.one]["evidence"])
        self.assertIn("6000 / 3",details["E002"][self.one]["evidence"])
        self.parts[2]="Unrelated edit"
        write(self.b,self.source)
        self.assertEqual(self.batch.snapshot()[0],s)
        self.parts[1]["equation"]="6000 / 3 = 2000"
        write(self.b,self.source)
        fresh,_,detail,view,_=self.batch.snapshot()
        self.assertEqual(fresh["invalid"],1)
        self.assertIsNone(fresh["rows"][1]["cells"]["total"]["value"])
        self.assertEqual(detail["E002"][self.two]["value"],1)
        self.assertIsNone(detail["E002"][self.one]["proposal"])
        self.assertEqual(s["rows"][0],fresh["rows"][0])
        self.assertNotIn("2000 mL/s",report(view))
        self.assertIn("Comparación pendiente",report(view))
        with self.assertRaises(ValueError):
            self.batch.serve("detail",dict(id="E002",node="total",revision=s["revision"]))
        self.assertEqual(before,self.matrix.read_bytes())
        with self.assertRaises(ValueError):
            bind(self.data,self.matrix)

    def test_own_and_decisions_preserved(self):
        file=self.root/"doc-A.json"
        doc=read(file)
        doc["pages"][0]["parts"][0]="Cambio"
        write(file,doc)
        s,_,details,view,_=self.batch.snapshot()
        self.assertEqual(s["rows"][0]["status"],"pending")
        self.assertNotIn("Ajuste ficticio",report(view))
        self.assertEqual(details["E001"][self.two]["value"],0)
        self.assertTrue(read(self.matrix)["approved"]["A"])
        self.assertIn("adjustment",read(self.matrix)["indicators"][self.one]["rows"]["A"])

    def test_deleted_or_unclosed(self):
        self.source["closed"]=False
        write(self.b,self.source)
        self.assertEqual(self.batch.snapshot()[0]["invalid"],2)
        self.b.unlink()
        self.assertEqual(self.batch.snapshot()[0]["invalid"],2)

    def test_reject_cross_and_lost_link(self):
        draft=read(self.root/"draft.json")
        for key in ("code","activity_id","attempt_id"):
            write(self.b,dict(self.source,**{key:"Other"}))
            with self.assertRaises(ValueError):
                bind(deepcopy(draft),self.matrix)
        write(self.b,self.source)
        draft["indicators"][self.one]["rows"]["B"]["links"][1]["source"]="A"
        with self.assertRaises(ValueError):
            bind(draft,self.matrix)
        self.data["indicators"][self.one]["rows"]["B"]["links"].pop()
        self.assertEqual(project(self.data,self.matrix),{("B",self.one)})

    def test_drawing_and_second_source(self):
        draft=read(self.root/"draft.json")
        source=dict(draft["transcripts"]["B"],path="annex.json",phase="Anexo")
        draft["transcripts"]["annex"]=source
        file=self.root/"annex.json"
        write(file,dict(source,closed=True,pages=[dict(page=2,parts=[dict(drawing="plot.png")])]))
        image=self.root/"plot.png"
        from examples.manuscritos.demo import png
        png(image,[],(0,0,20,20))
        link=draft["indicators"][self.one]["rows"]["B"]["links"][1]
        link.update(source="annex",page=2,parts=[1],quote="plot.png")
        bind(draft,self.matrix)
        self.assertFalse(project(deepcopy(draft),self.matrix))
        png(image,[[(4,4),(12,12)]],(0,0,20,20))
        self.assertEqual(project(deepcopy(draft),self.matrix),{("B",self.one)})
        file.unlink()
        self.assertEqual(project(draft,self.matrix),{("B",self.one)})

    def test_annotation_blocks_stale_cross(self):
        root=self.root/"exam"
        scans(root)
        file=root/"evaluation.json"
        matrix=read(file)
        matrix.update(activity_id="test",attempt_id="demo",transcripts={})
        for sid in ("own","annex"):
            matrix["transcripts"][sid]=dict(code="X",activity_id="test",attempt_id="demo",
                phase=sid,verified=True,path="transcription.json" if sid=="own" else "annex.json")
        write(root/"annex.json",dict(closed=True,pages=[dict(page=5,parts=["7"])]))
        for item in matrix["indicators"].values():
            item["rows"]["X"]["links"]=[dict(kind="own",source="own",page=2,parts=[1],quote="x",
                section="1",concept="variable",relation="local")]
        matrix["indicators"]["I"]["rows"]["X"]["links"].append(dict(
            kind="related",source="annex",page=5,parts=[1],quote="7",section="2",concept="x",relation="value"))
        bind(matrix,file)
        write(file,matrix)
        exam=Exam(root)
        exam.state(confirm=exam.state(draft=True)["token"])
        (root/"annex.json").unlink()
        with self.assertRaises(ValueError):
            exam.state(draft=True)

    def test_export_blocks_stale_feedback(self):
        file=self.root/"export.json"
        data=dict(activity_id="caudal",attempt_id="demo",schema_version=1,
            evidence_matrix=dict(verified=True,path=self.matrix.name,codes={"001":"B"}),
            rubric=[dict(id=k,weight=v["weight"],max_score=v["max_score"]) for k,v in self.data["indicators"].items()],
            evaluations=[dict(student_id="001",status="evaluated",feedback="SYNTHETIC_COMMENT",justification="OK",
                criteria=[dict(id=self.one,score=3,evidence=["1"]),dict(id=self.two,score=1,evidence=["2"])])])
        check_export(data,file,seal=True)
        write(file,data)
        config=self.root/"profile.json"
        write(config,dict(schema_version=1,profile="worksheet",activity_id="caudal",attempt_id="demo",
              identifier_column="id",grade_column="grade",feedback_column="text",grade_max=10,decimals=2,
              rounding="half_up",advanced_grading=False,delimiter=";"))
        original=self.root/"original.csv"
        original.write_text("id;grade;text\n001;;\n")
        self.assertEqual(export_grades(file,original,config,self.root/"ok")["updated"],1)
        self.parts[1]="changed"
        write(self.b,self.source)
        audit=export_grades(file,original,config,self.root/"blocked")
        self.assertEqual(audit["status"],"blocked")
        self.assertFalse(audit["outputs"])
        self.assertNotIn("SYNTHETIC_COMMENT",json.dumps(audit))

    def test_cli(self):
        scripts=Path(__file__).resolve().parents[1]/"scripts"
        cmd=[sys.executable,"-S",str(scripts/"evidencias.py")]
        subprocess.run(cmd+["bind","draft.json","out.json"],cwd=self.root,check=True)
        self.b.unlink()
        result=subprocess.run(cmd+["check","out.json"],cwd=self.root,capture_output=True)
        self.assertEqual(result.returncode,1)
        self.assertEqual(len(json.loads(result.stdout)["pending"]),2)
        subprocess.run([sys.executable,"-S",str(scripts/"calibracion.py"),"out.json","report.html"],
            cwd=self.root,check=True)
        self.assertIn("Revalidar",(self.root/"report.html").read_text(encoding="utf-8"))
