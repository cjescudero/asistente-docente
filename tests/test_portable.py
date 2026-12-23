import sys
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

    def test_folder_language_independent_of_conversation_and_materials(self):
        for conversation, folders, materials in (("es", "en", "es"), ("en", "es", "es")):
            with self.subTest(folders=folders), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp) / "course"
                options = dict(layout_language=folders, output_language=materials)
                preview = setup(root, conversation, **options)
                self.assertFalse(root.exists())
                result = setup(root, conversation, apply=True, **options)
                self.assertEqual(preview["would_create"], result["created"])
                config = load_project(root)
                self.assertEqual(config["languages"], {"conversation": conversation, "materials": materials})
                self.assertEqual(config["naming"]["language"], folders)
                self.assertTrue(all((root / d).is_dir() for d in layout(folders)))
                self.assertFalse((root / layout(conversation)[0]).exists())
                self.assertFalse(config["sources"]["selected"])
                self.assertIsNone(config["map"])
                self.assertEqual(setup(root, conversation, apply=True, **options)["created"], [])
                self.assertEqual(load_project(root), config)

    def test_portal_follows_layout_and_does_not_change_on_repeat(self):
        for conversation, folders, viewer, editor in (
            ("es", "en", "review-grades.html", "Edit grades.app"),
            ("en", "es", "consultar-correcciones.html", "Editar correcciones.app"),
        ):
            with self.subTest(layout=folders), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp) / "Curso de física"
                assessment = layout(folders)[3]
                preview = setup(root, conversation, layout_language=folders)
                self.assertIn(f"{assessment}/{viewer}", preview["would_create"])
                self.assertFalse(root.exists())
                result = setup(root, conversation, layout_language=folders, apply=True)
                self.assertEqual(preview["would_create"], result["created"])
                for name in result["created"]:
                    self.assertTrue((root / name).exists(), name)
                index = root / assessment / viewer
                self.assertIn(f'lang="{conversation}"', index.read_text(encoding="utf-8"))
                self.assertTrue(index.is_file())
                if sys.platform == "darwin":
                    self.assertTrue((root / assessment / editor).is_dir())
                contents = index.read_bytes()
                self.assertTrue(contents.strip())
                setup(root, conversation, layout_language=folders, apply=True)
                self.assertEqual(index.read_bytes(), contents)

    def test_repeat_restores_missing_instructions_only_on_apply(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            setup(root, "en", apply=True)
            agents = root / "AGENTS.md"
            original = agents.read_bytes()
            agents.unlink()
            self.assertEqual(setup(root, "en")["would_create"], ["AGENTS.md"])
            self.assertFalse(agents.exists())
            self.assertEqual(setup(root, "en", apply=True)["created"], ["AGENTS.md"])
            self.assertEqual(agents.read_bytes(), original)

    def test_preserve(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "original").touch()
            with self.assertRaises(ValueError):
                setup(root, "en", apply=True)
            (root / "original").unlink()
            (root / "AGENTS.md").write_text("teacher")
            self.assertTrue(setup(root, "en", apply=True)["proposals"])
            self.assertFalse((root / layout("en")[3] / "review-grades.html").exists())
            self.assertEqual((root / "AGENTS.md").read_text(encoding="utf-8"), "teacher")
