import tempfile
import unittest
from pathlib import Path

from docencia.portable import activity_name, layout, portable_name, setup
from docencia.project import load_project


class PortableTests(unittest.TestCase):
    def test_names(self):
        self.assertEqual(portable_name("Práctica 1 – Diseño", ".PDF"), "practica-01-diseno.pdf")
        for value in ("NUL", "con", "???", "x" * 256):
            with self.assertRaises(ValueError):
                portable_name(value)
        with self.assertRaises(ValueError):
            portable_name("práctica", existing=["practica"])

    def test_activity(self):
        self.assertEqual(activity_name("Práctica", 1, "Herramienta medida WiFi"),
                         "practica-01-herramienta-medida-wifi")
        self.assertEqual(activity_name("Lab", "04", "Antennas"), "lab-04-antennas")
        for number, title in [("X", "Title"), (1, "")]:
            with self.assertRaises(ValueError):
                activity_name("Lab", number, title)
        self.assertEqual(layout("es")[1:3], ["02-organizacion-curso-academico", "03-material-generado-ia"])
        self.assertEqual(layout("en")[2], "03-ai-generated-materials")

    def test_layout(self):
        for language in ("es", "en"):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp) / "course"
                report = setup(root, language)
                self.assertFalse(root.exists())
                self.assertEqual(report["would_create"], setup(root, language, apply=True)["created"])
                self.assertTrue(all((root / d).is_dir() for d in layout(language)))
                config = load_project(root)
                self.assertFalse(config["sources"]["selected"])
                self.assertEqual(config["naming"]["language"], language)
                self.assertEqual(setup(root, language, apply=True)["created"], [])
                self.assertNotIn("Correcciones/", (root / "AGENTS.md").read_text(encoding="utf-8"))

    def test_preserve(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "original").touch()
            with self.assertRaises(ValueError):
                setup(root, "en", apply=True)
            (root / "original").unlink()
            (root / "AGENTS.md").write_text("teacher")
            self.assertTrue(setup(root, "en", apply=True)["proposals"])
            self.assertEqual((root / "AGENTS.md").read_text(encoding="utf-8"), "teacher")
