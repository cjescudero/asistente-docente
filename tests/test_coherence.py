"""Synthetic courses only. Check effects across tasks, never require a running host."""
import json
import os
from pathlib import Path
import tempfile
import subprocess
import sys
import unittest
from unittest.mock import patch

from docencia import catalog, coherence, coherence_preview, course_baselines, dependencies, project
from docencia.portable import setup


class CoherenceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        project.initialize_course(self.root, spaces={
            "sources": ["Temas"], "generated": ["IA"], "submissions": ["Evaluación"], "notes": ["Ideas"]
        }, include=["Temas"], exclude=["Temas/Reservado"])
        self.management = self.root / project.management_dir(self.root)
        self.lesson = "Temas/Métodos.md"
        self.activity = "IA/Taller/alumnado/guion.md"
        self.rubric = "IA/Taller/docente/rubrica.md"
        self.bank = "IA/banco.gift"
        self.write(self.lesson, "Aceptar x < 2 mm.")
        self.write(self.activity, "Justificar la medida.")
        self.write(self.rubric, "Explicación 6, diagrama 4.")
        self.write(self.bank, "::01-A::¿Se acepta 2 mm?{=No ~Sí}")

    def write(self, name, value):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value, encoding="utf-8")
        return path

    def files(self):
        return {p.relative_to(self.root): (p.read_bytes(), p.stat().st_mtime_ns)
                for p in self.root.rglob("*") if p.is_file()}

    def scan(self, **kw):
        return coherence.check(self.root, sync=True, **kw)

    @staticmethod
    def rows(report):
        return {r["path"]: r for r in report["materials"]}

    def review(self, path, version=1, **kw):
        return {"material": path, "content_version": version, "status": "current",
                "change": "new" if version == 1 else "conceptual",
                "summary": "Criterio para la medida.", "evidence": "Unidad 1 §2", **kw}

    def register(self, *reviews):
        report = self.scan()
        return coherence.record(self.root, {"token": report["token"], "reviews": list(reviews)})

    def prepare(self):
        self.register(self.review(self.lesson, concepts=["Medición"]),
                      self.review(self.activity, depends_on=[self.lesson]),
                      self.review(self.rubric, depends_on=[self.activity]),
                      self.review(self.bank, concepts=["MEDICIÓN"]))
        result = self.scan(details=True)
        self.assertEqual(result["status"], "ok", result)
        return self.rows(result)

    def test_preview_on_empty_inventory_and_repeated_check_do_not_write(self):
        before = self.files()
        result = coherence.check(self.root)
        self.assertTrue(result["read_only"])
        self.assertNotIn("token", result)
        self.assertEqual(result["counts"], {"new": 4})
        self.assertEqual(self.files(), before)
        initial = self.scan()
        before = self.files()
        with patch.object(catalog, "_digest", side_effect=AssertionError("Unnecessary re-read")):
            again = self.scan()
        self.assertEqual(initial["token"], again["token"])
        self.assertEqual(self.files(), before)

    def test_metadata_check_never_opens_materials_and_warns_before_a_large_job(self):
        for i in range(60):
            self.write(f"Temas/Unidad{i}.md", f"Concepto {i}")
        before = self.files()
        with patch.object(catalog, "_digest", side_effect=AssertionError("premature hash")), \
                patch.object(catalog, "_infer", side_effect=AssertionError("premature reading")), \
                patch.object(coherence, "_coverage", side_effect=AssertionError("premature map review")):
            first = coherence_preview.preview(self.root)
        self.assertTrue(first["initial_inventory"])
        self.assertTrue(first["notify_changes"])
        self.assertTrue(first["warn_before_processing"])
        self.assertEqual(first["changes"], {"added": 64})
        self.assertLessEqual(len(first["examples"]), 3)
        self.assertLess(len(json.dumps(first)), 1000)
        self.assertEqual(before, self.files())
        report = coherence_preview.summary(self.scan())
        self.assertIn("token", report)
        self.assertNotIn("materials", report)
        self.assertLess(len(json.dumps(report)), 500)
        quiet = coherence_preview.preview(self.root)
        self.assertEqual(quiet["changes"], {})
        self.assertNotIn("notify_changes", quiet)
        self.assertLess(len(json.dumps(quiet)), 150)

    def test_large_single_change_scope_timing_and_privacy(self):
        self.prepare()
        selected = self.write("Temas/Libro.pdf", "")
        with selected.open("wb") as stream:
            stream.truncate(coherence_preview.LARGE_BYTES)
        self.write("Temas/Calificaciones-Alumnado.csv", "privado")
        self.write(self.lesson, "Corrección")
        focused = coherence_preview.preview(self.root, scope=[self.rubric])
        self.assertEqual(focused["changes"], {"modified": 1})
        self.assertTrue(focused["notify_changes"])
        self.assertNotIn("warn_before_processing", focused)
        whole = coherence_preview.preview(self.root)
        self.assertTrue(whole["warn_before_processing"])
        self.assertEqual(whole["changes"]["privacy_review"], 1)
        self.assertNotIn("Alumnado", json.dumps(whole))

    def test_fast_check_differentiates_moves_missing_and_persistent_dependencies(self):
        self.prepare()
        (self.root / self.lesson).rename(self.root / "Temas/Otro.md")
        (self.root / self.bank).unlink()
        result = coherence_preview.preview(self.root)
        self.assertEqual(result["changes"], {"possible_move": 1, "missing": 1})
        self.assertTrue(result["notify_changes"])
        self.write("Temas/Otro.md", "Cambió la explicación.")
        self.scan()
        self.assertTrue(coherence_preview.preview(self.root)["pending"]["dependencies"])

    def test_move_with_same_size_and_preserved_mtime_still_checks_the_file(self):
        mid = self.prepare()[self.lesson]["material_id"]
        source = self.root / self.lesson
        old = source.stat()
        moved = source.rename(source.with_name("Otro.md"))
        moved.write_bytes(b"Aceptar x > 2 mm.")
        os.utime(moved, ns=(old.st_atime_ns, old.st_mtime_ns))
        self.assertEqual(moved.stat().st_size, old.st_size)
        with patch.object(catalog, "_digest", wraps=catalog._digest) as digest:
            result = self.scan(details=True)
        self.assertEqual([call.args[0] for call in digest.call_args_list], [moved])
        self.assertEqual(result["changes"]["modified"], [mid])
        self.assertEqual(self.rows(result)["Temas/Otro.md"]["content_version"], 2)
        self.assertEqual(self.rows(result)[self.rubric]["affected_by"], [mid])
        self.assertEqual(catalog.snapshot(self.root)["materials"][mid]["sha256"], catalog._digest(moved))

    def test_identity_pending_is_not_a_repeated_change(self):
        self.prepare()
        self.write("Temas/Temporal.md", "Sustitución").replace(self.root / self.lesson)
        self.assertTrue(coherence_preview.preview(self.root)["notify_changes"])
        self.assertTrue(coherence_preview.summary(self.scan())["notify_changes"])
        for result in (coherence_preview.preview(self.root), coherence_preview.summary(self.scan())):
            self.assertEqual(result["status"], "review")
            self.assertTrue(result["pending"])
            self.assertEqual(result["changes"], {})
            self.assertNotIn("notify_changes", result)
        self.write(self.lesson, "Otra sustitución diferente")
        self.assertTrue(coherence_preview.preview(self.root)["notify_changes"])
        self.assertTrue(coherence_preview.summary(self.scan())["notify_changes"])

    def activity_record(self, source):
        return self.write("IA/Taller/_datos_internos/actividad.json", json.dumps({
            "schema_version": 1, "sources": [{"path": "../../../" + source}],
            "files": {"statement": {"path": "../alumnado/guion.md"}},
        }))

    def test_register_appearance_absence_and_recovery_without_repeated_notifications(self):
        self.prepare()
        record = self.activity_record("Temas/inexistente.md")
        self.write("IA/Congelado/_datos_internos/manifest.json", "{}")
        self.write("IA/Congelado/_datos_internos/actividad.json", "{}")
        scope = [self.activity]
        with patch.object(dependencies, "_render", side_effect=AssertionError("Premature parsing")), \
                patch.object(catalog, "_digest", side_effect=AssertionError("Premature hash")):
            self.assertEqual(coherence_preview.preview(self.root)["changes"], {"record": 1})
            self.assertEqual(coherence_preview.preview(self.root, scope=scope)["changes"], {"record": 1})
            self.assertEqual(coherence_preview.preview(self.root, scope=[self.bank])["changes"], {})
        self.assertEqual(self.scan(scope=scope)["status"], "review")
        self.activity_record(self.lesson)
        self.assertEqual(self.scan()["status"], "ok")
        backup = record.rename(record.with_name("reserva.json"))
        self.assertEqual(coherence_preview.preview(self.root, scope=scope)["changes"], {"unavailable": 1})
        self.assertEqual(self.scan(scope=[self.bank])["status"], "ok")
        self.assertTrue(coherence_preview.preview(self.root, scope=scope)["notify_changes"])
        result = self.scan(scope=scope, details=True)
        self.assertEqual(result["status"], "review")
        self.assertTrue(result["links"]["needs_review"])
        self.assertEqual(self.rows(result)[self.activity]["status"], "needs_review")
        quiet = coherence_preview.preview(self.root, scope=scope)
        self.assertEqual(quiet["status"], "review")
        self.assertNotIn("notify_changes", quiet)
        backup.rename(record)
        self.assertEqual(coherence_preview.preview(self.root, scope=scope)["changes"], {"record": 1})
        self.assertEqual(self.scan(scope=scope)["status"], "ok")
        self.assertEqual(coherence_preview.preview(self.root)["status"], "ok")

    def test_new_upstream_dependency_is_not_verified_by_an_old_scope(self):
        self.prepare()
        extra = "Temas/Segundo.md"
        self.write(extra, "Regla 2")
        self.activity_record(self.lesson)
        self.register(self.review(extra))
        self.write(extra, "Regla 3: nueva versión")
        self.activity_record(extra)
        for sync in (False, True):
            with patch.object(catalog, "_digest", side_effect=AssertionError("Outside scope")):
                report = coherence.check(self.root, scope=[self.activity], details=True, sync=sync)
            self.assertEqual(report["status"], "review")
            self.assertEqual(report["dependencies_to_check"], [extra])
            self.assertEqual(coherence_preview.summary(report)["dependencies_to_check"], 1)
            self.assertEqual(self.rows(report)[self.activity]["status"], "needs_review")
        verified = self.scan(scope=[self.activity], details=True)
        self.assertEqual(verified["dependencies_to_check"], [])
        self.assertEqual(self.rows(verified)[extra]["content_version"], 2)
        self.assertEqual(self.rows(verified)[self.activity]["status"], "needs_review")

    def test_new_link_does_not_expand_a_scope_that_already_covers_its_source(self):
        self.prepare()
        extra = "Temas/Segundo.md"
        self.write(extra, "Regla 2")
        self.register(self.review(extra))
        self.activity_record(extra)
        report = self.scan(scope=[self.activity, "Temas"])
        self.assertEqual(report["dependencies_to_check"], [])
        self.assertEqual(report["status"], "ok")

    def test_direct_indirect_conceptual_and_unrelated_impact(self):
        initial = self.prepare()
        mid = initial[self.lesson]["material_id"]
        other = "Temas/Otro.md"
        self.write(other, "Historia")
        self.register(self.review(other, concepts=["historia"]))
        self.write(self.lesson, "Aceptar x ≤ 2 mm.")
        result = self.scan(details=True)
        rows = self.rows(result)
        self.assertEqual(result["changes"]["modified"], [mid])
        self.assertEqual(rows[self.lesson]["last_review"]["version"], 1)
        self.assertEqual(rows[self.lesson]["content_version"], 2)
        for key in (self.activity, self.rubric):
            self.assertEqual(rows[key]["affected_by"], [mid])
        self.assertEqual(rows[self.bank]["concept_matches"], [mid])
        self.assertEqual(rows[self.bank]["status"], "needs_review")
        self.assertEqual(rows[other]["status"], "current")
        self.register(self.review(self.lesson, 2, concepts=["Umbral"]),
                      self.review(self.bank, status="confirmed", change="assessment",
                                  evidence="La pregunta 01-A contradice el umbral en §2."))
        updated = self.rows(self.scan())
        self.assertEqual(updated[self.bank]["status"], "confirmed")
        self.assertEqual(updated[self.activity]["status"], "needs_review")
        self.register(self.review(self.activity, change="assessment"))
        self.assertNotIn(self.rubric, self.rows(self.scan()))

    def test_edited_ai_outputs_and_prior_semantic_change_survive_typo_fix(self):
        self.prepare()
        self.write(self.lesson, "Aceptar x ≤ 2 mm.")
        self.register(self.review(self.lesson, 2, concepts=["Medición"]))
        self.write(self.lesson, "Aceptar  x ≤ 2 mm.")
        self.register(self.review(self.lesson, 3, change="editorial", concepts=["Medición"]))
        self.write(self.rubric, "Edición manual del profesor.")
        rows = self.rows(self.scan())
        self.assertTrue(rows[self.rubric]["protect_edits"])
        self.assertIn("affected_by", rows[self.activity])
        self.assertEqual((self.root / self.rubric).read_text(encoding="utf-8"), "Edición manual del profesor.")

    def test_verified_presentation_edit_does_not_invalidate_the_chain(self):
        self.prepare()
        self.write(self.lesson, "**Aceptar** x < 2 mm.")
        self.register(self.review(self.lesson, 2, change="presentation"))
        self.assertEqual(self.scan()["counts"], {"current": 4})
        rows = self.rows(self.scan(details=True))
        self.assertEqual(rows[self.lesson]["last_review"]["concepts"], ["Medición"])

    def test_links_survive_reviewed_editorial_changes_but_moves_require_authorized_repair(self):
        body = "[Unidad](../../../Temas/M%C3%A9todos.md)"
        activity = self.write(self.activity, body)
        initial = self.prepare()
        self.write(self.lesson, "**Aceptar** x < 2 mm.")
        self.assertTrue(coherence.check(self.root)["links"]["needs_review"])
        self.register(self.review(self.lesson, 2, change="editorial"))
        self.assertEqual(self.scan()["status"], "ok")
        self.write(self.lesson, "**Aceptar** x ≤ 2 mm.")
        self.register(self.review(self.lesson, 3, concepts=["Medición"]))
        self.assertTrue(self.scan()["links"]["needs_review"])
        self.register(self.review(self.activity, change="assessment"))
        self.assertFalse(self.scan()["links"]["needs_review"])
        (self.root / self.lesson).rename(self.root / "Temas/Nuevo.md")
        for sync in (False, True, True):
            report = coherence.check(self.root, sync=sync, details=True)
            self.assertEqual(report["links"]["pending_links"], [self.activity])
            self.assertEqual(self.rows(report)["Temas/Nuevo.md"]["material_id"],
                             initial[self.lesson]["material_id"])
            self.assertEqual(activity.read_text(encoding="utf-8"), body)

    def test_distributed_materials_are_flagged_by_changes_in_direct_or_upstream_evidence(self):
        rows = self.prepare()
        sitting = {"assessment": "practica", "sitting": "ordinaria"}
        course_baselines.capture(self.root, **sitting, files={"rubric": self.rubric})
        self.assertEqual(self.scan()["sittings_to_compare"], [])
        self.write(self.lesson, "Aceptar x ≤ 2 mm.")
        report = self.scan()
        expected = [{**sitting, "materials": [rows[self.rubric]["material_id"]]}]
        self.assertEqual(report["sittings_to_compare"], expected)
        self.assertEqual(course_baselines.check(self.root, **sitting)["status"], "current")
        self.write(self.rubric, "Explicación 8, diagrama 2.")
        self.assertEqual(self.scan()["sittings_to_compare"], expected)
        self.assertEqual(course_baselines.check(self.root, **sitting)["status"], "review")

    def test_new_source_matches_an_existing_concept_without_explicit_link(self):
        self.prepare()
        other = "Temas/Nuevo.md"
        self.write(other, "Ampliación de la unidad")
        self.register(self.review(other, change="extension", concepts=["medición"]))
        result = self.rows(self.scan(details=True))
        self.assertEqual(result[self.bank]["concept_matches"], [result[other]["material_id"]])
        self.assertNotIn("affected_by", result[self.bank])

    def test_missing_source_is_not_deleted_and_blocks_validation(self):
        self.prepare()
        (self.root / self.lesson).unlink()
        rows = self.rows(self.scan())
        self.assertEqual(rows[self.lesson]["presence"], "missing")
        self.assertEqual(rows[self.rubric]["status"], "needs_review")
        with self.assertRaises(ValueError):
            self.register(self.review(self.activity))
        self.assertEqual(self.rows(self.scan())[self.lesson]["status"], "unverified")

    def test_missing_link_at_first_check_is_retired_when_source_appears(self):
        body = "[Apoyo](../../../Temas/Apoyo.md) y [web](https://example.org/)."
        self.write(self.activity, body)
        report = self.scan()
        self.assertIn("unavailable_reference", self.rows(report)[self.activity]["affected_by"])
        self.assertEqual(report["links"]["needs_review"][0]["path"], self.activity)
        with self.assertRaisesRegex(ValueError, "Dependency outside scope"):
            self.register(self.review(self.activity))
        self.write("Temas/Apoyo.md", "Documento incorporado después")
        report = self.scan(details=True)
        self.assertEqual(report["links"]["needs_review"], [])
        rows = self.rows(report)
        self.assertEqual(rows[self.activity]["dependencies"], [rows["Temas/Apoyo.md"]["material_id"]])

    def test_explicit_source_hash_cannot_be_overridden_by_a_review(self):
        record = "IA/Taller/_datos_internos/actividad.json"
        def link():
            return self.write(record, json.dumps({
                "schema_version": 1,
                "sources": [{"path": "../../../" + self.lesson,
                             "sha256": catalog._digest(self.root / self.lesson)}],
                "files": {"statement": {"path": "../alumnado/guion.md"}},
            }))
        path = link()
        self.register(self.review(self.lesson), self.review(self.activity))
        old = path.read_bytes()
        self.write(self.lesson, "Aceptar x ≤ 2 mm.")
        self.register(self.review(self.lesson, 2))
        with self.assertRaisesRegex(ValueError, "Dependency outside scope"):
            self.register(self.review(self.activity, change="assessment"))
        self.assertEqual(path.read_bytes(), old)
        link()
        self.register(self.review(self.activity, change="assessment"))
        report = self.scan(details=True)
        self.assertFalse(report["links"]["needs_review"])
        self.assertEqual(self.rows(report)[self.activity]["status"], "current")

    def test_focus_includes_upstream_and_skips_other_materials(self):
        self.prepare()
        self.write(self.lesson, "Nueva regla")
        self.write("Temas/Extra.md", "Fuera del alcance de la tarea")
        result = self.scan(scope=[self.rubric])
        self.assertEqual(set(result["scope"]), {self.rubric, self.activity, self.lesson})
        self.assertIn("affected_by", self.rows(result)[self.rubric])
        self.assertNotIn("Temas/Extra.md", {r["path"] for r in catalog.snapshot(self.root)["materials"].values()})
        with self.assertRaises(ValueError):
            self.scan(scope=["Evaluación"])

    def test_scoped_source_lists_impacted_materials_without_reading_them_as_current(self):
        self.prepare()
        self.write(self.lesson, "Aceptar x ≤ 2 mm.")
        self.write(self.activity, "Versión nueva sin revisar")
        with patch.object(catalog, "_digest", wraps=catalog._digest) as digest:
            report = coherence.check(self.root, scope=[self.lesson])
        self.assertEqual([arg.args[0] for arg in digest.call_args_list], [self.root / self.lesson])
        self.assertEqual(list(self.rows(report)), [self.lesson])
        todo = {item["path"]: item for item in report["dependents_to_check"]}
        self.assertEqual(set(todo), {self.activity, self.rubric, self.bank})
        self.assertTrue(todo[self.rubric]["affected_by"])
        self.assertTrue(todo[self.bank]["concept_matches"])

    def test_scope_empty_or_not_selected_cannot_be_reported_as_checked(self):
        self.write("Temas/Historico/Antiguo.md", "Fuera del temario")
        selected = self.write("Temas/Actual/Unidad.md", "Vigente")
        project.initialize_course(self.root, include=["Temas/Actual"], exclude=[])
        with patch.object(catalog, "_digest", wraps=catalog._digest) as digest:
            data = self.scan(scope=["Temas"])
        self.assertEqual(list(self.rows(data)), ["Temas/Actual/Unidad.md"])
        self.assertEqual([arg.args[0] for arg in digest.call_args_list], [selected])
        for path in ("Temas/Historico", "IA/Falta", "IA/Vacio"):
            if path == "IA/Vacio":
                (self.root / path).mkdir()
            report = self.scan(scope=[path])
            self.assertEqual(report["status"], "review")
            self.assertEqual(report["unavailable_scope"], [path])
            self.assertFalse(report["materials"])

    def test_cyclic_dependencies_terminate_and_keep_the_original_signal(self):
        self.register(self.review(self.lesson), self.review(self.activity, depends_on=[self.rubric]),
                      self.review(self.rubric, depends_on=[self.activity, self.lesson]))
        self.write(self.lesson, "Condición incompatible")
        rows = self.rows(self.scan())
        for name in (self.activity, self.rubric):
            self.assertEqual(rows[name]["affected_by"], [rows[self.lesson]["material_id"]])

    def test_privacy_exclusions_and_possible_duplicates(self):
        self.write("Temas/Reservado/privado.md", "Excluido")
        self.write("Temas/calificaciones.csv", "No se puede abrir")
        self.write("Evaluación/alumno.md", "Entrega")
        self.write("Ideas/Borrador.md", "Notas privadas")
        self.write("Temas/Copia.md", "Aceptar x < 2 mm.")
        with patch.object(catalog, "_digest", wraps=catalog._digest) as digest:
            report = self.scan()
        self.assertEqual({arg.args[0].relative_to(self.root).as_posix() for arg in digest.call_args_list},
                         {self.lesson, self.activity, self.rubric, self.bank, "Temas/Copia.md"})
        self.assertEqual(report["privacy_review"], ["Temas/calificaciones.csv"])
        for name in (catalog.CATALOG, catalog.HISTORY):
            self.assertNotIn("calificaciones.csv", (self.management / name).read_text(encoding="utf-8"))
        self.assertEqual(len(report["duplicate_candidates"][0]), 2)
        self.assertFalse(any("Entrega" in str(doc) for doc in self.rows(report)))
        with self.assertRaises(ValueError):
            self.register(self.review("Temas/calificaciones.csv"))

    def test_privacy_on_withdrawal_of_previously_accessible_material(self):
        self.prepare()
        project.initialize_course(self.root, exclude=[self.lesson])
        report = self.scan(details=True)
        self.assertNotIn(self.lesson, self.rows(report))
        self.assertIn("unavailable_reference", self.rows(report)[self.activity]["affected_by"])
        self.assertNotIn("Aceptar x", json.dumps(report))

    def test_stale_token_and_manual_edit_after_check(self):
        report = self.scan()
        old = {"token": report["token"], "reviews": [self.review(self.lesson)]}
        self.register(self.review(self.bank))
        with self.assertRaisesRegex(ValueError, "Stale"):
            coherence.record(self.root, old)
        old["token"] = self.scan()["token"]
        self.write(self.lesson, "Edición simultánea")
        with self.assertRaisesRegex(ValueError, "Changed"):
            coherence.record(self.root, old)

    def test_known_contradiction_cannot_be_cleared_downstream(self):
        self.prepare()
        self.register(self.review(self.lesson, status="confirmed", evidence="Reglas opuestas en §§2–3"))
        with self.assertRaisesRegex(ValueError, "Unresolved"):
            self.register(self.review(self.activity))
        self.assertEqual(self.rows(self.scan())[self.lesson]["status"], "confirmed")

    def test_monthly_offer_is_persisted_only_with_acknowledgement(self):
        with patch.object(coherence, "_calendar", return_value=("2026-W52", "2026-12")):
            self.assertFalse(self.scan()["monthly_review_offer_due"])
        with patch.object(coherence, "_calendar", return_value=("2026-W53", "2027-01")):
            self.assertTrue(coherence.check(self.root)["monthly_review_offer_due"])
            self.assertTrue(self.scan()["monthly_review_offer_due"])
            report = self.scan()
            coherence.record(self.root, {"token": report["token"], "monthly": "offered"})
            self.assertFalse(self.scan()["monthly_review_offer_due"])

    def test_reject_stale_catalogue_and_conflicted_copies(self):
        self.scan()
        path = self.management / catalog.CATALOG
        backup = path.read_bytes()
        self.register(self.review(self.lesson))
        self.write((self.management / "catalogo_materiales-PC.json").relative_to(self.root), "{}")
        with self.assertRaisesRegex(ValueError, "sync conflict"):
            self.scan()
        (self.management / "catalogo_materiales-PC.json").unlink()
        path.write_bytes(backup)
        with self.assertRaisesRegex(ValueError, "history conflict"):
            self.scan()
        self.assertEqual(path.read_bytes(), backup)

    def test_interrupted_transaction_never_recovers_in_read_only_check(self):
        self.scan()
        marker = self.management / catalog.PENDING_TX
        marker.write_bytes(b"{}")
        before = self.files()
        with self.assertRaisesRegex(ValueError, "Check catalogue"):
            coherence.check(self.root)
        self.assertEqual(self.files(), before)

    def test_bilingual_project_and_preservation_of_existing_instructions(self):
        for lang in ("es", "en"):
            with self.subTest(lang=lang):
                folder = self.root / lang
                setup(folder, lang, apply=True)
                agents = folder / "AGENTS.md"
                text = agents.read_text(encoding="utf-8")
                self.assertEqual(text.count("proyecto-docente-revision-coherencia"), 1)
                self.assertIn("Avisar siempre de los cambios" if lang == "es" else "Always tell the teacher", text)
                self.assertIn("Advertir antes" if lang == "es" else "Warn before", text)
                self.assertIn("metadatos" if lang == "es" else "metadata", text)
                agents.write_text("Personal\n", encoding="utf-8")
                report = project.initialize_course(folder)
                self.assertIn("proyecto-docente-revision-coherencia", report["proposals"][0]["block"])
                self.assertEqual(agents.read_text(encoding="utf-8"), "Personal\n")

    def test_cli_no_site_packages_and_no_implicit_writes(self):
        cli = Path(__file__).resolve().parents[1] / "scripts/docencia.py"
        def run(*args):
            return subprocess.run([sys.executable, "-S", str(cli), *args], cwd=self.root.parent,
                                  capture_output=True, text=True, encoding="utf-8")
        before = self.files()
        preview = run("coherence-check", self.root)
        self.assertEqual(preview.returncode, 2, preview.stderr)
        self.assertEqual(json.loads(preview.stdout)["phase"], "metadata")
        self.assertNotIn("materials", json.loads(preview.stdout))
        details = run("coherence-check", self.root, "--details", "--scope", self.lesson)
        self.assertEqual(details.returncode, 2, details.stderr)
        self.assertEqual(len(json.loads(details.stdout)["materials"]), 1)
        self.assertEqual(self.files(), before)
        result = run("coherence-check", self.root, "--sync")
        self.assertEqual(result.returncode, 2, result.stderr)
        with tempfile.TemporaryDirectory() as work:
            payload = Path(work) / "review.json"
            payload.write_text(json.dumps({"token": json.loads(result.stdout)["token"],
                                           "reviews": [self.review(self.lesson)]}), encoding="utf-8")
            done = run("coherence-record", self.root, "--input", payload)
            self.assertEqual(done.returncode, 0, done.stderr)
            stale = run("coherence-record", self.root, "--input", payload)
            self.assertEqual(stale.returncode, 1)
            self.assertIn("Stale", stale.stderr)
