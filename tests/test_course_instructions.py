"""Private areas and layout instructions in courses of either language."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from docencia.portable import layout, standard_roles
from docencia.project import initialize_course


class CourseInstructionsTests(unittest.TestCase):
    def test_conversation_language_and_paths_independent(self):
        for lang, folders in (("en", "es"), ("es", "en")):
            for mode in ("numbered", "custom"):
                with self.subTest(lang=lang, mode=mode), TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    tree = layout(folders)
                    (root / tree[0]).mkdir()
                    initialize_course(root, portable=True, spaces=standard_roles(tree),
                                      language=lang, layout_language=folders, layout_mode=mode)
                    text = (root / "AGENTS.md").read_text(encoding="utf-8")
                    self.assertIn(f"({mode})", text)
                    self.assertIn("student views" if lang == "en" else "vistas del alumnado", text)
                    self.assertEqual(tree[1] in text, mode == "numbered")
                    self.assertFalse(initialize_course(root)["proposals"])

    def test_proposed_layout_change_never_replaces_existing_instructions(self):
        for lang in ("es", "en"):
            with self.subTest(lang=lang), TemporaryDirectory() as tmp:
                root = Path(tmp)
                tree = layout(lang)
                (root / tree[0]).mkdir()
                initialize_course(root, portable=True, spaces=standard_roles(tree),
                                  language=lang, layout_mode="custom")
                agents = root / "AGENTS.md"
                manual = agents.read_bytes() + b"\nPersonal instructions.\n"
                agents.write_bytes(manual)
                for dry in (True, False):
                    result = initialize_course(root, layout_mode="numbered", dry_run=dry)
                    proposal, = result["proposals"]
                    self.assertIn("(numbered)", proposal["block"])
                    self.assertIn("Personal instructions.", proposal["proposed_content"])
                    self.assertEqual(agents.read_bytes(), manual)
