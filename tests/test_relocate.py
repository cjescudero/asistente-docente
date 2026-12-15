import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from docencia import catalog, project, relocate as r, spaces


class RelocateTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.dir = self.root / project.MANAGEMENT_DIR
        self.dir.mkdir()
        data = spaces.defaults()
        data["spaces"] = dict(sources=["Old files"], generated=["AI"], submissions=["Grades"])
        data["map"] = "AI/wiki"
        (self.root / "AI/wiki").mkdir(parents=True)
        (self.root / "AI/wiki/index.md").write_text("Index")
        (self.dir / project.CONFIG_NAME).write_text(json.dumps(data))
        for d in ("Old files/Theory", "AI", "Grades"):
            (self.root / d).mkdir(parents=True, exist_ok=True)
        (self.root / "AI/index.md").write_text("../Old%20files/Theory/a.pdf")
        (self.root / "Old files/Theory/a.pdf").write_bytes(b"fixture")
        self.moves = {"AI": "03-ai", "Old files": "01-files", "Old files/Theory": "01-files/theory",
                      project.MANAGEMENT_DIR: "project-management"}
        db = catalog._empty()
        db["materials"]["id"] = {"path": "Old files/Theory/a.pdf", "content_version": 1}
        (self.dir / catalog.CATALOG).write_text(json.dumps(db))

    def test_move(self):
        plan = r.preview(self.root, self.moves, ["AI/index.md"], "en")
        self.assertFalse((self.root / "01-files").exists())
        with self.assertRaises(ValueError):
            r.apply(self.root, plan, "changed")
        with patch.object(catalog.CatalogTransaction, "flush", side_effect=InterruptedError):
            with self.assertRaises(InterruptedError):
                r.apply(self.root, plan, r.token(plan))
        r.apply(self.root, plan, r.token(plan))
        self.assertEqual((self.root / "03-ai/index.md").read_text(), "../01-files/theory/a.pdf")
        file = self.root / "project-management" / catalog.CATALOG
        row = json.loads(file.read_bytes())["materials"]["id"]
        self.assertEqual(row["path"], "01-files/theory/a.pdf")
        self.assertEqual((self.root / row["path"]).read_bytes(), b"fixture")
        self.assertEqual(row["content_version"], 1)
        self.assertEqual(project.load_project(self.root)["spaces"]["sources"], ["01-files"])

    def test_partial_and_conflicts(self):
        (self.root / "01-files").mkdir()
        for target in ("01-files", "../outside", "Old files/child"):
            with self.assertRaises(ValueError):
                r.preview(self.root, {"Old files": target})
        with self.assertRaises(ValueError):
            r.preview(self.root, {"Old files/Theory": "Grades/theory"})
        plan = r.preview(self.root, {"Grades": "grades-new"})
        r.apply(self.root, plan, r.token(plan))
        self.assertTrue((self.root / "grades-new").is_dir())
        self.assertTrue((self.root / "Old files").is_dir())
