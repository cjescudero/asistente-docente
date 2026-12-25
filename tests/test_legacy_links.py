"""Private legacy units, exclusively synthetic cases."""
import json
from pathlib import Path
import tempfile
import unittest

from docencia.legacy_links import inspect_set, link_state


class LegacyLinks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.doc = {
            "input": "bank.gift",
            "versions": [{"gift_path": "questions.gift", "pdf_path": "model-es.pdf"}],
        }

    def write_set(self, name):
        folder = self.root / name
        (folder / "logs").mkdir(parents=True)
        for file in ("bank.gift", "questions.gift", "model-es.pdf", "model-en.pdf"):
            (folder / file).write_text(name, encoding="utf-8")
        (folder / "logs/test_manifest.json").write_text(json.dumps(self.doc), encoding="utf-8")
        return folder

    def test_isolated_identical_names_and_extra_pdf(self):
        a = self.write_set("a")
        b = self.write_set("b")
        result = inspect_set(self.root, a)
        self.assertEqual(result, inspect_set(self.root, "b"))
        self.assertEqual(result["additional"], ["model-en.pdf"])
        self.assertEqual(result["manifests"], [{
            "path": "logs/test_manifest.json", "base": ".",
            "dependencies": ["bank.gift", "model-es.pdf", "questions.gift"],
        }])
        (b / "bank.gift").unlink()
        with self.assertRaises(ValueError):
            inspect_set(self.root, b)
        self.assertEqual(result, inspect_set(self.root, a))

    def test_one_base_for_all_fields(self):
        folder = self.write_set("quiz")
        for f in folder.glob("*.*"):
            (folder / "logs" / f.name).touch()
        with self.assertRaisesRegex(ValueError, "ambigua"):
            inspect_set(self.root, folder)
        for base in (".", "logs"):
            result = inspect_set(self.root, folder, base)
            self.assertEqual(result["manifests"][0]["base"], base)
        (folder / "logs/bank.gift").unlink()
        (folder / "model-es.pdf").unlink()
        with self.assertRaises(ValueError):
            inspect_set(self.root, folder)

    def test_unsafe_legacy_references(self):
        folder = self.write_set("a")
        for path in ("../bank.gift", "/bank", "C:/file", "https://example.org/a",
                     "%2e%2e/bank", "file:bank", "C:\\file", "", None):
            with self.subTest(path=path), self.assertRaises(ValueError):
                (folder / "logs/test_manifest.json").write_text(
                    json.dumps(dict(self.doc, input=path)), encoding="utf-8")
                inspect_set(self.root, folder)

    def test_comparison_before_and_after(self):
        folder = self.write_set("a")
        instructions = self.root / "AGENTS.md"
        text = "[Quiz](a/model-es.pdf) $actividades-evaluacion $skill-ausente"
        instructions.write_text(text, encoding="utf-8")
        (folder / "index.md").write_text(
            "[PDF](model-en.pdf) [GIFT][g]\n[g]: missing.gift\n[doc](../AGENTS.md)", encoding="utf-8")
        moves = {"a": "private/a"}
        expected = {
            "historical": ["a/index.md → missing.gift"],
            "new": ["AGENTS.md → a/model-es.pdf", "a/index.md → ../AGENTS.md"],
            "missing_skills": ["skill-ausente"],
        }
        self.assertEqual(link_state(self.root, moves), expected)
        (self.root / "private").mkdir()
        folder.rename(self.root / "private/a")
        self.assertEqual(link_state(self.root, moves), expected)
        self.assertEqual(instructions.read_text(encoding="utf-8"), text)

    def test_partial_move_and_preserved_references(self):
        a = self.write_set("a")
        b = self.write_set("b")
        (a / "info.md").write_text("[model](../b/model-en.pdf)", encoding="utf-8")
        moves = {"a": "p/a", "b": "p/b"}
        original = link_state(self.root, moves)
        self.assertFalse(original["new"])
        self.assertTrue(link_state(self.root, {"a":"p/a"})["new"])
        (self.root / "p").mkdir()
        b.rename(self.root / "p/b")
        self.assertEqual(link_state(self.root, moves), original)
        a.rename(self.root / "p/a")
        self.assertEqual(link_state(self.root, moves), original)
