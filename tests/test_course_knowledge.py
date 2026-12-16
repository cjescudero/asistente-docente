"""Una misma cita tras mover, modificar, retirar o consolidar un documento."""
import hashlib
import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from docencia.catalog import classify, read_catalog, reconcile
from docencia import coherence
from docencia.knowledge import refresh_knowledge, repair_markdown
from docencia.organization import apply_organization, plan_organization
from docencia.project import initialize_course
from docencia.project_map import register_map
from scripts.build_graph import build_graph
from scripts.validate_library import validate_library


class CourseKnowledgeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.course = Path(temp.name).resolve()
        self.config = {"sources": ["Programa", "Temas"], "generated": ["Producción"],
                       "submissions": ["Trabajos privados"]}
        initialize_course(self.course, spaces=self.config, include=["Programa", "Temas"])
        self.guide = self.course / "Producción/mapa"
        self.source = self.course / "Programa/guía.md"
        self.source.write_text("# Guía\n\nNota sobre el concepto de evidencia.", encoding="utf-8")
        self.digest = hashlib.sha256(self.source.read_bytes()).hexdigest()
        self.registry = {"schema_version": 2, "title": "Evidencia", "course": None,
                         "source_roots": {"programa": "../../Programa"},
                         "sources": [{"id": "guia", "title": "Guía", "path": "guía.md", "kind": "apuntes",
                                      "course": None, "currency": "vigente", "access": "docente",
                                      "reading": "completa", "reviewed_locators": ["Guía"],
                                      "sha256": self.digest, "page": "reservado/ficha.md", "root": "programa"}],
                         "pages": [{"path": "reservado/ficha.md", "title": "Ficha", "kind": "apuntes",
                                    "access": "docente", "source_ids": ["guia"]},
                                   {"path": "reservado/tema.md", "title": "Tema", "kind": "tema",
                                    "access": "docente", "source_ids": []}]}
        (self.guide / "reservado").mkdir(parents=True)
        for name in ("LEEME.md", "log.md", "incidencias.md", "index.md"):
            (self.guide / name).write_text("# Índice\n\n[Conceptos](reservado/tema.md)", encoding="utf-8")
        (self.guide / "reservado/ficha.md").write_text("# Ficha\n\n[Fuente](../../../Programa/gu%C3%ADa.md#inicio)", encoding="utf-8")
        (self.guide / "reservado/tema.md").write_text("# Tema\n\n[Referencia](ficha.md)", encoding="utf-8")
        self.file = self.guide / "fuentes.json"
        self.file.write_text(json.dumps(self.registry), encoding="utf-8")
        register_map(self.course, self.guide)
        self.mid = read_catalog(self.course)["wiki"]["sources"]["guia"]["material_id"]

    def test_consistency_checks_weekly_without_writing_to_the_wiki(self):
        before = {p: p.read_bytes() for p in self.guide.rglob("*") if p.is_file()}
        with patch.object(coherence, "_calendar", return_value=("2026-W32", "2026-08")):
            initial = coherence.check(self.course, sync=True)
            self.assertTrue(initial["weekly_coverage_due"])
            self.assertEqual(initial["map"]["status"], "indexed")
            self.assertFalse(coherence.check(self.course)["weekly_coverage_due"])
        self.source.write_text("# Guía revisada", encoding="utf-8")
        (self.course / "Temas/nueva.md").write_text("Nueva materia", encoding="utf-8")
        with patch.object(coherence, "_calendar", return_value=("2026-W33", "2026-08")):
            report = coherence.check(self.course)
            self.assertTrue(report["weekly_coverage_due"])
            self.assertTrue(coherence.check(self.course, sync=True)["weekly_coverage_due"])
        self.assertEqual(report["map"]["changed_sources"], ["guia"])
        self.assertEqual(report["map"]["affected_pages"], ["reservado/ficha.md", "reservado/tema.md"])
        self.assertEqual(len(report["map"]["new_sources"]), 1)
        self.assertEqual({p: p.read_bytes() for p in self.guide.rglob("*") if p.is_file()}, before)

    def test_consistency_detects_map_link_move_and_withdrawal_without_repair(self):
        before = self.file.read_bytes()
        self.source.rename(self.source.with_name("Original.md"))
        report = coherence.check(self.course, sync=True)
        self.assertEqual(report["map"]["pending_links"], ["guia"])
        self.assertEqual(report["map"]["changed_sources"], [])
        self.assertEqual(self.file.read_bytes(), before)
        initialize_course(self.course, exclude=["Programa/Original.md"])
        report = coherence.check(self.course, sync=True)
        self.assertEqual(report["map"]["changed_sources"], ["guia"])
        self.assertEqual(report["map"]["new_sources"], [])
        self.assertEqual(self.file.read_bytes(), before)

    def test_partial_reading_or_a_missing_page_prevents_claiming_full_coverage(self):
        self.registry["sources"][0]["reading"] = "parcial"
        self.file.write_text(json.dumps(self.registry), encoding="utf-8")
        page = self.guide / "reservado/tema.md"
        page.unlink()
        report = coherence.check(self.course)["map"]
        self.assertEqual(report["status"], "review")
        self.assertEqual(report["incomplete_reading"], ["guia"])
        self.assertEqual(report["missing_pages"], ["reservado/tema.md"])
        self.assertFalse(page.exists())

    def test_scoped_check_does_not_certify_an_unvisited_unit_or_mark_the_week_done(self):
        (self.course / "Temas/Otro.md").write_text("Unidad nueva", encoding="utf-8")
        report = coherence.check(self.course, sync=True, scope=["Programa"])
        self.assertEqual(report["map"]["status"], "partial")
        self.assertFalse(report["map"]["new_sources"])
        report = coherence.check(self.course)
        self.assertTrue(report["weekly_coverage_due"])
        self.assertEqual(len(report["map"]["new_sources"]), 1)

    def test_reassigned_registry_path_cannot_be_trusted_by_id_alone(self):
        self.registry["sources"][0]["path"] = "otro.md"
        self.file.write_text(json.dumps(self.registry), encoding="utf-8")
        result = coherence.check(self.course)["map"]
        self.assertEqual(result["changed_sources"], ["guia"])
        self.assertEqual(result["affected_pages"], ["reservado/ficha.md", "reservado/tema.md"])

    def test_improvement_queue(self):
        from docencia.wiki_improvements import review
        args = dict(text="Aclarar evidencia, sección Guía", sources=["guia"])
        before = self.file.read_bytes()
        self.assertEqual(review(self.course), {"mode": "cumulative", "pending": []})
        proposal = review(self.course, "add", **args)
        self.assertEqual(review(self.course, "add", **args), proposal)
        self.assertEqual(review(self.course)["pending"], [proposal])
        self.assertEqual(self.file.read_bytes(), before)
        item = proposal["id"]
        self.assertEqual(review(self.course, "check", item=item), proposal)
        with self.assertRaises(ValueError):
            review(self.course, "applied", item=item)
        self.source.write_text("Cambio", encoding="utf-8")
        for action in ("check", "applied"):
            with self.assertRaises(ValueError):
                review(self.course, action, item=item, approved=True)
        review(self.course, "rejected", item=item, approved=True)
        self.assertEqual(review(self.course)["pending"], [])

    def test_modes_and_source_limits(self):
        from docencia.wiki_improvements import review
        args = dict(text="Evidencia, Guía", sources=["guia"])
        initialize_course(self.course, wiki_mode="manual")
        initialize_course(self.course)
        self.assertEqual(review(self.course)["mode"], "manual")
        with self.assertRaises(ValueError):
            review(self.course, "add", **args)
        proposal = review(self.course, "add", approved=True, **args)
        self.assertEqual(review(self.course, "applied", item=proposal["id"], approved=True)["status"], "applied")
        initialize_course(self.course, wiki_mode="automatic")
        self.assertEqual(review(self.course)["mode"], "automatic")
        with self.assertRaises(ValueError):
            initialize_course(self.course, wiki_mode="auto")
        with self.assertRaises(ValueError):
            review(self.course, "add", text="Test", sources=["unknown"])
        initialize_course(self.course, exclude=["Programa"])
        with self.assertRaises(ValueError):
            review(self.course, "add", **args)

    def test_manual_move_repairs_links_and_html_then_changed_content_marks_dependents(self):
        graph = self.guide / "grafo-docente.html"
        reader = self.guide / "index.html"
        build_graph(self.guide, graph, wiki_output=reader)
        target = self.course / "Temas/Nueva guía.md"
        self.source.rename(target)
        reconcile(self.course)
        report = refresh_knowledge(self.course)
        self.assertEqual(report["repaired_links_to"], ["guia"])
        self.assertEqual(report["changed_sources"], [])
        self.assertEqual(self.registry["sources"][0]["sha256"], self.digest)
        self.assertIn("Nueva%20gu%C3%ADa.md#inicio", (self.guide / "reservado/ficha.md").read_text(encoding="utf-8"))
        self.assertIn("Nueva%20gu%C3%ADa.md", reader.read_text(encoding="utf-8"))
        self.assertEqual(validate_library(self.guide)["status"], "ok")
        self.assertEqual(read_catalog(self.course)["wiki"]["sources"]["guia"]["content_version"], 1)
        self.assertEqual(refresh_knowledge(self.course)["repaired_links_to"], [])
        target.write_text("Otra explicación", encoding="utf-8")
        reconcile(self.course)
        self.assertEqual(refresh_knowledge(self.course)["affected_pages"], ["reservado/ficha.md", "reservado/tema.md"])
        self.assertEqual(read_catalog(self.course)["materials"][self.mid]["content_version"], 2)
        self.assertEqual(validate_library(self.guide)["status"], "invalid")

    def test_interrupted_wiki_repair_can_be_retried_without_rewriting_the_page(self):
        target = self.course / "Temas/nuevo.md"
        self.source.rename(target)
        reconcile(self.course)
        from docencia.knowledge import _replace_config
        def interrupted(path, text):
            if path == self.file:
                raise OSError("corte simulado")
            _replace_config(path, text)
        with patch("docencia.knowledge._replace_config", side_effect=interrupted):
            with self.assertRaisesRegex(OSError, "corte simulado"):
                refresh_knowledge(self.course)
        page = self.guide / "reservado/ficha.md"
        stat_after_write = page.stat().st_mtime_ns
        refresh_knowledge(self.course)
        self.assertEqual(stat_after_write, page.stat().st_mtime_ns)
        self.assertEqual(validate_library(self.guide)["status"], "ok")

    def test_audience_change_blocks_student_view_even_without_content_change(self):
        self.registry["sources"][0]["access"] = "estudiante"
        self.file.write_text(json.dumps(self.registry), encoding="utf-8")
        classify(self.course, self.mid, primary="Teoría", confirmed=True, evidence="Decisión docente", access="docente")
        self.assertIn("guia", refresh_knowledge(self.course)["changed_sources"])
        report = validate_library(self.guide)
        self.assertEqual(report["status"], "invalid")
        graph = self.guide / "grafo-estudiante.html"
        with self.assertRaises(ValueError):
            build_graph(self.guide, graph, audience="estudiante")
        self.assertFalse(graph.exists())

    def test_promotion_is_new_source_but_submissions_never_enter_knowledge(self):
        draft = self.course / "Producción/apuntes.md"
        draft.write_text("Una síntesis", encoding="utf-8")
        (self.course / "Trabajos privados/confidencial.md").write_text("Privado", encoding="utf-8")
        reconcile(self.course)
        mid = next(i for i,r in read_catalog(self.course)["materials"].items() if r["path"] == "Producción/apuntes.md")
        plan = plan_organization(self.course, [{"material_id": mid, "destination": "Temas/apuntes.md"}], mode="promote")
        apply_organization(self.course, plan["plan_id"], accepted="all")
        report = refresh_knowledge(self.course)
        self.assertEqual(report["new_sources"], [mid])
        self.assertEqual(json.loads(self.file.read_text(encoding="utf-8"))["sources"], self.registry["sources"])
        self.assertFalse(any("confidencial" in str(r["path"]) for r in read_catalog(self.course)["materials"].values()))

    def test_notes_stay_out_of_existing_map_student_graph_and_reader(self):
        from scripts.build_wiki import build_wiki
        initialize_course(self.course, notes="Cuaderno")
        note = self.course / "Cuaderno/idea.md"
        note.write_text("BORRADOR_DOCENTE_SINTETICO", encoding="utf-8")
        graph = self.guide / "alumnado.html"
        build_graph(self.guide, graph, audience="estudiante")
        original_graph = graph.read_bytes()
        self.assertNotIn(b"BORRADOR_DOCENTE_SINTETICO", original_graph)
        self.assertEqual(refresh_knowledge(self.course)["new_sources"], [])
        reader = self.guide / "lector.html"
        build_wiki(self.guide, reader)
        self.assertNotIn("BORRADOR_DOCENTE_SINTETICO", reader.read_text(encoding="utf-8"))
        (self.guide / "index.md").write_text("[Idea](../../Cuaderno/idea.md)", encoding="utf-8")
        original_open = Path.open

        def guard(path, *args, **kwargs):
            if path.resolve().is_relative_to(note.parent):
                raise AssertionError("Se ha abierto un archivo del cuaderno.")
            return original_open(path, *args, **kwargs)

        with patch.object(Path, "open", guard):
            report = validate_library(self.guide)
            self.assertIn("index.md", report["project_policy"]["affected_pages"])
            with self.assertRaises(ValueError):
                build_graph(self.guide, graph, audience="estudiante")
            self.assertEqual(graph.read_bytes(), original_graph)
            self.assertEqual(validate_library(note.parent)["status"], "invalid")
            (self.guide / "index.md").write_text("# Índice", encoding="utf-8")
            self.registry["source_roots"]["notas"] = "../../Cuaderno"
            self.file.write_text(json.dumps(self.registry), encoding="utf-8")
            self.assertEqual(validate_library(self.guide)["status"], "invalid")
            self.registry["sources"][0].update(root="notas", path="idea.md", access="estudiante")
            self.file.write_text(json.dumps(self.registry), encoding="utf-8")
            self.assertIn("guia", validate_library(self.guide)["project_policy"]["excluded_source_ids"])
            with self.assertRaises(ValueError):
                build_wiki(self.guide, reader)

    def test_examples_of_links_remain_literal(self):
        content = "[A](old.md)\n\n`[A](old.md)`\n\n~~~\n[A](old.md)\n~~~\n"
        page = self.course
        new = repair_markdown(content, page, page, {page/"old.md": page/"new.md"})
        self.assertEqual(new, content.replace("[A](old.md)", "[A](new.md)", 1))
