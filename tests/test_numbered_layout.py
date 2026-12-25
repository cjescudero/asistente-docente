"""Portable layouts with synthetic teaching materials."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from docencia.portable import layout, standard_roles
from docencia.project import check_project, initialize_course, project_config_path


class NumberedLayoutTests(unittest.TestCase):
    def cases(self):
        for lang in ("es", "en"):
            with self.subTest(lang=lang), TemporaryDirectory() as folder:
                root = Path(folder)
                paths = layout(lang)
                roles = standard_roles(paths)
                roles.pop("notes")
                (root / paths[0]).mkdir()
                (root / paths[0] / "demo.md").write_text("demo", encoding="utf-8")
                yield root, paths, dict(language=lang, spaces=roles, portable=True, include=[paths[0]])

    def test_existing_plan_repeat_and_repair(self):
        for root, paths, args in self.cases():
            plan = root / paths[1] / "plan.md"
            plan.parent.mkdir()
            plan.write_bytes(b"plan")
            preview = initialize_course(root, **args, dry_run=True)
            self.assertFalse((root / paths[4]).exists())
            result = initialize_course(root, **args)
            self.assertEqual(preview["would_create"], result["created"])
            self.assertEqual("numbered", result["config"]["layout"])
            self.assertTrue(all((root / d).is_dir() for d in paths))
            self.assertEqual(check_project(root)["selected_files"], [paths[0] + "/demo.md"])
            self.assertEqual(initialize_course(root, **args)["created"], [])
            cfg = project_config_path(root)
            previous = cfg.read_bytes()
            agents = root / "AGENTS.md"
            manual = agents.read_bytes() + b"\nmanual\n"
            agents.write_bytes(manual)
            plan.rename(root / "plan.md")
            missing = [d for d in paths if d.startswith("02-")]
            for d in reversed(missing):
                (root / d).rmdir()
            self.assertEqual(check_project(root)["missing_directories"], missing)
            preview = initialize_course(root, dry_run=True)
            self.assertEqual(preview["would_create"], [d + "/" for d in missing])
            self.assertFalse(plan.parent.exists())
            self.assertEqual(initialize_course(root)["created"], preview["would_create"])
            self.assertEqual(cfg.read_bytes(), previous)
            self.assertEqual(agents.read_bytes(), manual)
            self.assertEqual((root / "plan.md").read_bytes(), b"plan")

    def test_custom_legacy_and_opt_in(self):
        for root, paths, args in self.cases():
            initial = initialize_course(root, layout_mode="custom", **args)["config"]
            self.assertFalse((root / paths[1]).exists())
            self.assertEqual(check_project(root)["status"], "ok")
            self.assertEqual(initialize_course(root, **args)["created"], [])
            initial.pop("layout")
            cfg = project_config_path(root)
            cfg.write_text(json.dumps(initial), encoding="utf-8")
            self.assertIn(paths[1], check_project(root)["optional_directories"])
            self.assertEqual(initialize_course(root)["created"], [])
            before = cfg.read_bytes()
            preview = initialize_course(root, layout_mode="numbered", dry_run=True)
            self.assertEqual(before, cfg.read_bytes())
            result = initialize_course(root, layout_mode="numbered")
            self.assertEqual(result["created"], preview["would_create"])
            self.assertTrue(all((root / d).is_dir() for d in paths))
            for field in ("sources", "spaces", "source_bindings"):
                self.assertEqual(result["config"].get(field), initial.get(field))

    def test_reserved_area_and_collision(self):
        for root, paths, args in self.cases():
            with self.assertRaises(ValueError):
                initialize_course(root, **dict(args, include=[paths[1]]))
            with self.assertRaises(ValueError):
                initialize_course(root, **dict(args, spaces=dict(args["spaces"], sources=[paths[1]]),
                                                include=[paths[1]]))
            (root / paths[1]).write_bytes(b"keep")
            with self.assertRaises(ValueError):
                initialize_course(root, **args)
            self.assertEqual((root / paths[1]).read_bytes(), b"keep")
            self.assertFalse((root / paths[2]).exists())
