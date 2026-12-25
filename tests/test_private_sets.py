import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from docencia import catalog, private_sets as ps, project
from docencia.portable import layout, standard_roles


class PrivateSets(unittest.TestCase):
    def course(self, language="es"):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        paths = layout(language)
        project.initialize_course(root, portable=True, spaces=standard_roles(paths),
                                  language=language, include=[paths[0]])
        return root, paths[3]

    def test_partial_and_resume(self):
        for lang in ("es", "en"):
            root, area = self.course(lang)
            folder = root/"Mixed"
            src = folder/"Quiz"
            src.mkdir(parents=True)
            (folder/"report.md").write_text("Private",encoding="utf-8")
            (src/"notes.md").write_text("[old](gone.pdf)",encoding="utf-8")
            parent = ps.preview(root,"Mixed",area+"/other")
            pair = root,"Mixed/Quiz",area+"/quiz"
            plan = ps.preview(*pair)
            self.assertTrue(plan["links"]["historical"])
            with self.assertRaises(ValueError):
                ps.apply(*pair, approval=parent["approval"])
            rename = ps._rename_new
            def interrupted(a,b):
                rename(a,b)
                raise InterruptedError()
            with patch.object(ps,"_rename_new",interrupted), self.assertRaises(InterruptedError):
                ps.apply(*pair, approval=plan["approval"])
            for _ in range(2):
                self.assertEqual(ps.apply(*pair,approval=plan["approval"])["status"],"verified")
            with self.assertRaises(ValueError):
                ps.apply(root,"Mixed",area+"/other",parent["approval"])
            self.assertTrue((folder/"report.md").is_file())
            self.assertEqual(ps.preview(root,"Mixed",area+"/other")["snapshot"]["files"],1)
            self.assertFalse(catalog.snapshot(root)["materials"])
            self.assertFalse(project.check_project(root)["selected_files"])

    def test_preconditions(self):
        root, area = self.course()
        src = root/"old"
        src.mkdir()
        file = src/"data.txt"
        file.write_bytes(b"old")
        pair = root,"old",area+"/model"
        plan = ps.preview(*pair)
        mode = file.stat().st_mode
        file.chmod(0o400)
        try:
            with self.assertRaises(ValueError):
                ps.apply(*pair,approval=plan["approval"])
        finally:
            file.chmod(mode)
        file.write_bytes(b"new")
        with self.assertRaises(ValueError):
            ps.apply(*pair,approval=plan["approval"])
        plan = ps.preview(*pair)
        (root/area/"model").mkdir()
        with self.assertRaises(ValueError):
            ps.apply(*pair,approval=plan["approval"])
        self.assertEqual(file.read_bytes(),b"new")
        with self.assertRaises(ValueError):
            ps.preview(root,"old","01-material-docente/other")
        with self.assertRaises(ValueError):
            ps.preview(root,"01-material-docente",area+"/copy")

    def test_manifest_units(self):
        root,area = self.course()
        for name in ("one","two"):
            src = root/name
            src.mkdir()
            for f in ("bank.txt","q.gift","es.pdf","en.pdf"):
                (src/f).write_bytes(name.encode())
            (src/"q_manifest.json").write_text(json.dumps(dict(input="bank.txt",
                versions=[dict(gift_path="q.gift",pdf_path="es.pdf")])),encoding="utf-8")
        for name in ("one","two"):
            pair = root,name,area+"/"+name
            plan = ps.preview(*pair)
            self.assertIn("en.pdf",plan["dependencies"]["additional"])
            ps.apply(*pair,approval=plan["approval"])
            self.assertEqual((root/area/name/"en.pdf").read_bytes(),name.encode())

    def test_diagnose_and_broken_link(self):
        root,area = self.course()
        for name in ("Talleres/Cuestionarios","Talleres/Examen final","Talleres/recursos"):
            (root/name).mkdir(parents=True)
        (root/"informe-IDFICTICIO.md").write_text("Private",encoding="utf-8")
        with patch.object(Path,"read_text",side_effect=AssertionError):
            # Unconfigured root, no configuration to read.
            groups = ps.diagnose(root/"Talleres")
        self.assertEqual(len(groups),3)
        hints = json.dumps(ps.diagnose(root))
        self.assertNotIn("IDFICTICIO",hints)
        for tag in ("results","teaching","quizzes","final"):
            self.assertIn(tag,hints)
        (root/"README.md").write_text("[quiz](Talleres/Cuestionarios)",encoding="utf-8")
        pair = root,"Talleres",area+"/legacy"
        plan = ps.preview(*pair)
        self.assertTrue(plan["links"]["new"])
        with self.assertRaises(ValueError):
            ps.apply(*pair,approval=plan["approval"])

    def test_custom_privacy_and_cli(self):
        import subprocess
        import sys
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            project.initialize_course(root, spaces={"sources":["Materials"],"generated":["Work"],
                "submissions":["Private-IDFICTICIO"]}, language="en")
            (root/"Quiz").mkdir()
            (root/"Quiz"/"model.pdf").write_bytes(b"demo")
            cli = [sys.executable,"-B",str(Path(__file__).resolve().parents[1]/"scripts/private_sets.py"),str(root)]
            def run(*args):
                return json.loads(subprocess.check_output([*cli,*args],cwd=root))
            self.assertNotIn("IDFICTICIO",json.dumps(run()))
            pair = ("Quiz","Private-IDFICTICIO/Exam")
            preview = run(*pair)
            self.assertTrue((root/"Quiz").exists())
            self.assertEqual(run(*pair,"--approve",preview["approval"])["status"],"verified")
            self.assertEqual((root/pair[1]/"model.pdf").read_bytes(),b"demo")
