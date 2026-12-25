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

    def test_active_plugin_in_new_and_adapted_courses(self):
        for lang in ("es", "en"):
            for mode in ("numbered", "custom"):
                for existing in (True, False):
                    with self.subTest(lang=lang, mode=mode, existing=existing), TemporaryDirectory() as tmp:
                        root = Path(tmp)
                        roles = standard_roles(layout(lang))
                        if mode == "custom":
                            roles["sources"] = ["originals"]
                        if existing:
                            (root / roles["sources"][0]).mkdir()
                        initialize_course(root, portable=True, spaces=roles, language=lang, layout_mode=mode)
                        text = (root / "AGENTS.md").read_text(encoding="utf-8")
                        self.assertEqual(text.count("Codex"), 1)
                        for phrase in (("instalada y habilitada", "propios scripts y referencias",
                                        "selección del anfitrión", "probar otra copia", "sin mezclar versiones")
                                       if lang == "es" else ("installed and enabled", "own scripts and references",
                                        "host’s selection", "test of another copy", "without mixing versions")):
                            self.assertIn(phrase, text)
                        self.assertFalse(initialize_course(root)["proposals"])

    def test_existing_manual_preference_and_approval(self):
        from docencia.project import plugin_rule
        manual = ("En este curso, dar preferencia a la versión de `asistente-docente` instalada y habilitada "
                  "en Codex. Si una habilidad también está disponible en una copia de desarrollo, usar la "
                  "del plugin activo con sus propios scripts y referencias.")
        for lang in ("es", "en"):
            for outside in (manual, plugin_rule(lang)):
                with self.subTest(lang=lang, outside=outside), TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    agents = root / "AGENTS.md"
                    original = "# Manual\n" + outside + "\n\n"
                    agents.write_text(original, encoding="utf-8")
                    kwargs = dict(language=lang, portable=True, spaces=standard_roles(layout(lang)))
                    preview, = initialize_course(root, **kwargs, dry_run=True)["proposals"]
                    proposal, = initialize_course(root, **kwargs)["proposals"]
                    self.assertEqual(preview, proposal)
                    self.assertEqual(agents.read_text(encoding="utf-8"), original)
                    approved = proposal["proposed_content"]
                    self.assertTrue(approved.startswith(original))
                    self.assertEqual(approved.count("Codex"), 1)
                    self.assertIn("otra copia" if lang == "es" else "another copy", approved)
                    agents.write_text(approved, encoding="utf-8")
                    self.assertFalse(initialize_course(root)["proposals"])

    def test_upgrade_and_manual_conflict_after_block(self):
        from docencia.project import plugin_rule
        for lang, conflict in (("es","Usar siempre la copia de desarrollo."),
                               ("en","Always use the development copy.")):
            with self.subTest(lang=lang), TemporaryDirectory() as tmp:
                root = Path(tmp)
                initialize_course(root, language=lang)
                agents = root / "AGENTS.md"
                text = agents.read_text(encoding="utf-8")
                old = text.replace(plugin_rule(lang) + "\n\n", "") + "\nManual.\n"
                agents.write_text(old, encoding="utf-8")
                preview, = initialize_course(root, dry_run=True)["proposals"]
                self.assertEqual(agents.read_text(encoding="utf-8"),old)
                self.assertEqual(preview["proposed_content"], text + "\nManual.\n")
                agents.write_text(preview["proposed_content"], encoding="utf-8")
                self.assertFalse(initialize_course(root)["proposals"])
                agents.write_text(text + conflict, encoding="utf-8")
                for dry in (True,False):
                    proposal, = initialize_course(root, dry_run=dry)["proposals"]
                    self.assertIsNone(proposal["proposed_content"])
                    self.assertEqual(agents.read_text(encoding="utf-8"),text + conflict)
