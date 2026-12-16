"""Revisión de una convocatoria con originales y cuestionarios sintéticos."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from docencia import catalog, coherence, course_baselines as archive, project
from docencia.cuestionarios import build_cuestionarios


class CourseBaselinesTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        project.initialize_course(self.root, spaces={
            "sources": ["Material docente"], "generated": ["IA"],
            "submissions": ["Evaluaciones"], "notes": ["Notas"],
        })
        self.folder = self.root / project.management_dir(self.root)
        self.args = {"assessment": "taller-1", "sitting": "2026-ordinaria"}
        self.files = {"brief": "Material docente/Tema/Guía.md", "rubric": "IA/Rúbrica.md"}
        for label, name in self.files.items():
            path = self.root / name
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_text(label, encoding="utf-8")

    def capture(self, files=None):
        return archive.capture(self.root, **self.args, files=self.files if files is None else files)

    def check(self):
        return archive.check(self.root, **self.args)

    def inventory(self):
        return {p.relative_to(self.root): (p.read_bytes(), p.stat().st_mtime_ns) if p.is_file() else None
                for p in self.root.rglob("*")}

    def test_cli_exit_codes_and_duplicate_json_keys(self):
        script = Path(__file__).resolve().parents[1] / "scripts/docencia.py"
        with tempfile.TemporaryDirectory() as work:
            spec = Path(work) / "files.json"

            def run(action, code, status):
                args = [sys.executable, "-S", str(script), "coherence-" + action, str(self.root),
                        "--assessment", self.args["assessment"], "--sitting", self.args["sitting"]]
                if action == "freeze":
                    args.extend(["--files", str(spec)])
                result = subprocess.run(args, cwd=work, capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(result.returncode, code, result.stderr)
                data = json.loads(result.stderr if code == 1 else result.stdout)
                self.assertEqual(data["status"], status)

            run("compare", 2, "missing")
            spec.write_text('{"a":"uno","a":"dos"}', encoding="utf-8")
            run("freeze", 1, "error")
            spec.write_text(json.dumps(self.files, ensure_ascii=False), encoding="utf-8-sig")
            run("freeze", 0, "frozen")
            run("compare", 0, "current")
            (self.root / self.files["rubric"]).write_bytes(b"edited")
            run("compare", 2, "review")
            (self.root / self.check()["record"]).write_bytes(b"damaged")
            run("compare", 2, "blocked")

    def test_explicit_freeze_without_map_is_read_only_on_comparison_and_retry(self):
        before = self.inventory()
        self.assertEqual(self.check()["status"], "missing")
        self.assertEqual(self.inventory(), before)
        frozen = self.capture()
        self.assertEqual(frozen["status"], "frozen")
        self.assertTrue((self.root / frozen["record"]).is_relative_to(self.folder))
        self.assertFalse(project.load_project(self.root)["sources"]["selected"])
        inventory = self.inventory()
        self.assertEqual(self.check()["status"], "current")
        self.assertEqual(self.capture()["status"], "unchanged")
        self.assertEqual(self.inventory(), inventory)
        self.assertIn("course_baseline", (self.folder / catalog.HISTORY).read_text(encoding="utf-8"))

    def test_modified_rubric_and_removed_original_do_not_change_evidence(self):
        frozen = self.capture()
        (self.root / self.files["rubric"]).write_text("new", encoding="utf-8")
        (self.root / self.files["brief"]).unlink()
        report = self.check()
        self.assertEqual(report["status"], "review")
        self.assertEqual(report["files"]["brief"]["status"], "unavailable")
        self.assertEqual(report["files"]["rubric"]["status"], "changed")
        with self.assertRaises(ValueError):
            self.capture()
        for key, entry in frozen["files"].items():
            self.assertEqual((self.root / entry["snapshot"]).read_text(encoding="utf-8"), key)

    def test_new_exclusion_is_not_bypassed_using_the_private_copy(self):
        self.capture()
        project.initialize_course(self.root, include=["Material docente"], exclude=[self.files["brief"]])
        report = self.check()
        self.assertEqual(report["status"], "blocked")
        self.assertEqual(report["files"]["brief"], {"status": "restricted"})

    def test_sittings_are_independent_and_stale_catalogue_requires_reconciliation(self):
        catalog.reconcile(self.root)
        frozen = self.capture()
        (self.root / self.files["rubric"]).write_bytes(b"new")
        with self.assertRaises(ValueError):
            archive.capture(self.root, assessment="taller-1", sitting="extra", files=self.files)
        catalog.reconcile(self.root)
        later = archive.capture(self.root, assessment="taller-1", sitting="extra", files=self.files)
        self.assertNotEqual(frozen["files"]["rubric"]["sha256"], later["files"]["rubric"]["sha256"])
        self.assertEqual(self.check()["status"], "review")
        self.assertEqual(archive.check(self.root, assessment="taller-1", sitting="extra")["status"], "current")

    def test_move_preserves_identity_without_rewriting_snapshot(self):
        catalog.reconcile(self.root)
        self.capture()
        target = self.root / "IA/Otra rúbrica.md"
        (self.root / self.files["rubric"]).rename(target)
        catalog.reconcile(self.root)
        check = self.check()
        self.assertEqual(check["status"], "current")
        self.assertEqual(check["files"]["rubric"]["path"], "IA/Otra rúbrica.md")

    def test_damaged_snapshot_or_header_blocks_assessment(self):
        frozen = self.capture()
        copy = self.root / frozen["files"]["rubric"]["snapshot"]
        copy.write_bytes(b"edited")
        self.assertEqual(self.check()["status"], "blocked")
        copy.write_bytes(b"rubric")
        record = self.root / frozen["record"]
        record.write_bytes(record.read_bytes() + b"\n")
        self.assertEqual(self.check()["status"], "blocked")
        record.unlink()
        self.assertEqual(self.check()["status"], "blocked")
        with self.assertRaises(ValueError):
            self.capture()

    def test_ids_unsafe_paths_hidden_files_and_repeated_labels(self):
        for bad in ("..", "../outside", "A/B", "/absolute", "C:temp", "X.", "a\\b", "NUL", ".metadata", ""):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                archive.capture(self.root, assessment=bad, sitting="one", files=self.files)
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.capture({bad: self.files["brief"]})
        for bad in ("../outside", "IA/../Notas/texto", "/outside", "IA//texto", "IA/test:file"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.capture({"source": bad})
        with self.assertRaises(ValueError):
            self.capture({"a": self.files["brief"], "A": self.files["rubric"]})
        with self.assertRaises(ValueError):
            self.capture({})

    def test_notes_submissions_management_and_exclusions_never_copied(self):
        names = ["Evaluaciones/listado.csv", "Notas/privado.md", f"{self.folder.name}/gestion.json",
                 "IA/_datos_internos/notas.md", "IA/.oculto", "Material docente/Tema/excluido.md",
                 "Material docente/Fuera.md", "IA/otro.txt", "afuera.txt",
                 "Material docente/Tema/participantes.csv", "IA/gradebook.xlsx"]
        for name in names:
            path = self.root / name
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_bytes(b"private")
        project.initialize_course(self.root, include=["Material docente/Tema"],
                                  exclude=["Material docente/Tema/excluido.md", "IA/otro.txt"])
        with patch.object(archive.shutil, "copyfile", side_effect=AssertionError("private content read")):
            for name in names:
                with self.subTest(name=name), self.assertRaises(ValueError):
                    self.capture({"file": name})
        self.assertEqual(self.check()["status"], "missing")
        self.assertEqual(self.capture()["status"], "frozen")

    def test_aliases_never_read(self):
        private = self.root / "Evaluaciones/nota.csv"
        private.write_bytes(b"do not copy")
        link = self.root / "IA/alias.csv"
        try:
            os.link(private, link)
        except OSError as exc:
            self.skipTest(str(exc))
        with self.assertRaises(ValueError):
            self.capture({"file": "IA/alias.csv"})
        link.unlink()
        try:
            link.symlink_to(private)
        except OSError as exc:
            self.skipTest(str(exc))
        with self.assertRaises(ValueError):
            self.capture({"file": "IA/alias.csv"})

    def test_no_recovery_during_read_only_comparison(self):
        self.capture()
        (self.folder / catalog.PENDING_TX).write_bytes(b"pending")
        before = self.inventory()
        with self.assertRaises(ValueError):
            self.check()
        self.assertEqual(self.inventory(), before)

    def test_conflicting_catalogue_copy_blocks_capture_and_comparison(self):
        conflict = self.folder / "catalogo_materiales - conflicto.json"
        conflict.write_bytes(b"{}")
        before = self.inventory()
        with self.assertRaises(ValueError):
            self.capture()
        with self.assertRaises(ValueError):
            self.check()
        self.assertEqual(self.inventory(), before)

    def test_student_facing_handout_can_be_frozen(self):
        path = self.root / "IA/taller/alumnado/enunciado.md"
        path.parent.mkdir(parents=True)
        path.write_text("Mide la altura.", encoding="utf-8")
        files = {"brief": path.relative_to(self.root).as_posix()}
        self.assertEqual(self.capture(files)["status"], "frozen")

    def test_no_partial_registry_or_replacement_on_failure(self):
        with patch.object(archive.shutil, "copyfile", side_effect=OSError("interrupted")):
            with self.assertRaises(OSError):
                self.capture()
        self.assertEqual(self.check()["status"], "missing")
        self.assertFalse(any(self.folder.glob(".convocatoria-*")))
        self.capture()
        with self.assertRaises(ValueError):
            self.capture({"brief": self.files["brief"]})
        with self.assertRaises(ValueError):
            archive.capture(self.root, assessment="Taller-1", sitting=self.args["sitting"], files=self.files)

    def quiz(self, language="es"):
        bank = self.root / "IA/banco.gift"
        bank.write_text("::p01::[plain]¿Es un ejemplo?{TRUE}\n", encoding="utf-8")
        folder = self.root / "IA/Prueba"
        build_cuestionarios(bank, folder, questions=1, models=1, layout="curso-v4",
                            html_only=True, language=language)
        manifest = folder / "_datos_internos/manifest.json"
        return {"manifest": manifest.relative_to(self.root).as_posix()}, manifest

    def test_frozen_quiz_does_not_duplicate_bank_or_use_mutable_bank(self):
        files, manifest = self.quiz(language="en")
        self.assertEqual(self.capture(files)["status"], "frozen")
        self.assertFalse(list(self.folder.rglob("*.gift")))
        (self.root / "IA/banco.gift").write_bytes(b"new bank")
        self.assertEqual(self.check()["status"], "current")
        self.assertEqual(coherence.check(self.root)["sittings_to_compare"], [])
        (manifest.parent / "source/bank.gift").write_bytes(b"changed")
        self.assertEqual(self.check()["status"], "blocked")

    def test_quiz_move_preserves_model_associations(self):
        files, manifest = self.quiz()
        catalog.reconcile(self.root)
        self.capture(files)
        manifest.parent.parent.rename(self.root / "IA/Cuestionario")
        catalog.reconcile(self.root)
        result = self.check()
        self.assertEqual(result["status"], "current")
        self.assertIn("IA/Cuestionario/", result["files"]["manifest"]["path"])

    def test_changed_moodle_copy_is_detected(self):
        files, manifest = self.quiz()
        self.capture(files)
        name = json.loads(manifest.read_bytes())["models"][0]["files"]["gift"]
        (manifest.parent / name).write_bytes(b"changed")
        affected = coherence.check(self.root)["sittings_to_compare"]
        self.assertEqual(len(affected), 1)
        self.assertEqual(affected[0]["assessment"], self.args["assessment"])
        self.assertEqual(len(affected[0]["materials"]), 1)
        self.assertEqual(self.check()["status"], "blocked")

    def test_freezing_untracked_documents_links_only_those_documents_to_the_catalogue(self):
        extra = self.root / "IA" / "unrelated.md"
        extra.write_text("extra", encoding="utf-8")
        self.capture()
        names = {r["path"] for r in catalog.snapshot(self.root)["materials"].values() if r["kind"] == "file"}
        self.assertEqual(names, set(self.files.values()))
        (self.root / self.files["rubric"]).write_text("new version", encoding="utf-8")
        self.assertEqual(len(coherence.check(self.root)["sittings_to_compare"]), 1)

    def test_manifest_cannot_point_to_other_course_areas(self):
        files, manifest = self.quiz()
        record = json.loads(manifest.read_bytes())
        record["bank_snapshot"] = "../../../Evaluaciones/private.csv"
        manifest.write_text(json.dumps(record), encoding="utf-8")
        with self.assertRaises(ValueError):
            self.capture(files)
        self.assertEqual(self.check()["status"], "missing")
