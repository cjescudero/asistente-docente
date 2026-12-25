#!/usr/bin/env python3
"""CLI portable. Ejecutable por ruta absoluta, sin instalación del paquete."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main(argv=None):
    # Contrato UTF-8 también cuando Windows redirige stdout/stderr a una tubería.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Asistente docente / Teaching Assistant — course projects, question banks, printable quizzes and feedback.")
    commands = parser.add_subparsers(dest="command", required=True)
    project = commands.add_parser("init-project", help="Preparar un curso sin crear la wiki")
    project.add_argument("root", type=Path)
    selection = project.add_mutually_exclusive_group()
    selection.add_argument("--include", action="append", help="Carpeta relativa elegida; se puede repetir")
    selection.add_argument("--no-sources", action="store_true", help="Elegir explícitamente ninguna fuente")
    exclusions = project.add_mutually_exclusive_group()
    exclusions.add_argument("--no-exclusions", action="store_true", help="Retirar expresamente todas las exclusiones opcionales")
    exclusions.add_argument("--exclude", action="append", help="Archivo o subcarpeta relativa; sin patrones")
    project.add_argument("--dry-run", action="store_true")
    project.add_argument("--spaces", type=Path, help="JSON con raíces de sources, generated, submissions y notes opcional")
    project.add_argument("--wiki-mode", choices=("manual", "cumulative", "automatic"), help="Mejora continua del mapa / Course map improvement mode")
    project.add_argument("--portable", action="store_true", help="Usar el árbol numerado o adaptar las raíces acordadas en --spaces")
    project.add_argument("--layout", choices=("numbered", "custom"),
                         help="Esquema numerado completo o personalizado / Complete numbered or custom layout")
    project.add_argument("--notes", nargs="?", const=True, metavar="CARPETA",
                         help="Asignar una carpeta de notas del profesor (por defecto «Notas del curso»)")
    project.add_argument("--adopt-v3", action="store_true", help="Aplicar una adopción previamente aceptada")
    from docencia.catalog_cli import add_commands, dispatch, read_json
    add_commands(commands)
    consistency = commands.add_parser("coherence-check", help="Vista rápida de cambios / Quick metadata check")
    consistency.add_argument("root", type=Path)
    consistency.add_argument("--scope", action="append", help="Ruta relativa / Course-relative path")
    consistency.add_argument("--details", action="store_true", help="Verificar archivos y mostrar el detalle / Verify files and show full evidence")
    consistency.add_argument("--sync", action="store_true", help="Update private inventory only (default: read-only)")
    reviews = commands.add_parser("coherence-record", help="Registrar revisiones / Save reviewed evidence")
    reviews.add_argument("root", type=Path)
    reviews.add_argument("--input", type=Path, required=True)
    for action, label in (("freeze", "Preservar una convocatoria / Preserve issued materials"),
                          ("compare", "Verificar una convocatoria / Verify issued materials")):
        sitting = commands.add_parser("coherence-" + action, help=label)
        sitting.add_argument("root", type=Path)
        sitting.add_argument("--assessment", required=True)
        sitting.add_argument("--sitting", required=True)
        if action == "freeze":
            sitting.add_argument("--files", type=Path, required=True)
    check = commands.add_parser("check-project", help="Diagnosticar estructura y entradas sin modificarlas")
    check.add_argument("root", type=Path)
    migration = commands.add_parser("plan-migration", help="Previsualizar movimientos y enlaces; nunca mover")
    migration.add_argument("root", type=Path)
    migration.add_argument("--moves", type=Path, required=True, help="Lista JSON de objetos from/to")
    register = commands.add_parser("register-map", help="Registrar un mapa real ya validado")
    register.add_argument("root", type=Path)
    register.add_argument("map_dir", type=Path)
    register.add_argument("--dry-run", action="store_true")
    bank = commands.add_parser("validate-bank", help="Validar un banco GIFT sin modificarlo")
    bank.add_argument("--legacy-html", action="store_true")
    bank.add_argument("bank", type=Path)
    catalog = commands.add_parser("validate-catalog", help="Validar catálogo, procedencia y metadatos de bancos")
    catalog.add_argument("catalog", type=Path)
    catalog.add_argument("--project", type=Path, help="Raíz del curso para resolver materiales y selección")
    questionnaire = commands.add_parser("build-cuestionarios",
                                        help="Generar modelos de cuestionario en papel y GIFT ofuscado")
    questionnaire.add_argument("bank", type=Path, nargs="?")
    questionnaire.add_argument("--catalog", type=Path)
    questionnaire.add_argument("--selection", type=Path, help="Selección de bancos y cuotas de cobertura/dificultad")
    questionnaire.add_argument("--project", type=Path, help="Raíz del curso del catálogo")
    questionnaire.add_argument("--output", type=Path, required=True)
    questionnaire.add_argument("--metadata", type=Path)
    questionnaire.add_argument("--title", help="Quiz title / Título del cuestionario")
    questionnaire.add_argument("--models", type=int, default=4, help="Número de modelos acordado (predeterminado: 4)")
    questionnaire.add_argument("--questions", type=int, required=True, help="Preguntas por modelo, tras acordar cobertura y duración")
    questionnaire.add_argument("--seed", type=int, default=42)
    questionnaire.add_argument("--per-category", type=Path, help="JSON: categoría -> cantidad; suma --questions")
    questionnaire.add_argument("--html-only", action="store_true")
    questionnaire.add_argument("--layout", choices=("flat", "curso-v3", "curso-v4"), default="flat",
                      help="El formato de curso agrupa selección, manifiesto y snapshots en el cuestionario")
    feedback = commands.add_parser("build-feedback", help="Preparar comentarios CSV sin modificar notas")
    feedback.add_argument("manifest", type=Path)
    feedback.add_argument("--input", action="append", type=Path, required=True)
    feedback.add_argument("--config", type=Path, required=True)
    feedback.add_argument("--output", type=Path, required=True)
    feedback.add_argument("--detailed", action="store_true")
    feedback.add_argument("--consolidated", action="store_true")
    feedback.add_argument("--gradebook", type=Path, help="CSV de calificaciones para cruzar con el detalle")
    grades = commands.add_parser("export-grades", help="Comprobar una evaluación y preparar una copia de la hoja Moodle")
    grades.add_argument("evaluation", type=Path)
    grades.add_argument("--input", type=Path, required=True)
    grades.add_argument("--roster", type=Path, help="Listado oficial XLSX/CSV separado de la plantilla del libro")
    grades.add_argument("--config", type=Path, required=True)
    grades.add_argument("--output", type=Path, required=True)
    markdown = commands.add_parser("render-markdown", help="Convertir Markdown a HTML autocontenido y PDF")
    markdown.add_argument("input", type=Path)
    markdown.add_argument("--output", type=Path, required=True)
    markdown.add_argument("--title")
    markdown.add_argument("--html-only", action="store_true")
    moodle = commands.add_parser("check-moodle", help="Contrastar GIFT y orden observado / Check masked GIFT and observed order offline")
    moodle.add_argument("manifest", type=Path)
    moodle.add_argument("--model", required=True, help="ID técnico / Form ID")
    moodle.add_argument("--order", nargs="+", help="Referencias en el orden observado / Observed references in slot order")
    for tool in (moodle, feedback):
        tool.add_argument("--legacy-base", type=Path)
        tool.add_argument("--legacy-evidence", type=Path)
    review = commands.add_parser("check-moodle-feedback", help="Verificar comentarios y notas / Check quiz feedback and grades offline")
    for field in ("config", "report", "before", "upload", "after"):
        review.add_argument("--" + field, type=Path, required=field != "after")
    review.add_argument("--reviewed-edits", action="store_true", help="Cambios editoriales revisados / Reviewed editorial changes")
    review.add_argument("--model", required=True)
    doctor = commands.add_parser("doctor", help="Comprobar capacidades locales sin instalar dependencias")
    doctor.add_argument("--pdf", action="store_true", help="Exigir también las capacidades PDF")
    doctor.add_argument("--test-pdf", action="store_true", help="Probar un PDF temporal / Test a temporary PDF offline")
    doctor.add_argument("--project", type=Path, help="Añadir diagnóstico del curso")
    for command in (catalog, questionnaire):
        command.add_argument("--direct-material", action="append", help="Actividad generada autorizada como entrada directa (ruta relativa o UUID)")
    for command in (project, check, register, bank, catalog, questionnaire, feedback, grades, markdown):
        command.add_argument("--language", choices=("en", "es"),
                             help="Language for this operation (course conversation language during setup)")
    project.add_argument("--layout-language", choices=("en", "es"),
                         help="Language of new portable folders, independent of the conversation")
    project.add_argument("--output-language", choices=("en", "es"),
                         help="Save a default language for course materials")
    args = parser.parse_args(argv)
    if args.command == "build-cuestionarios":
        if bool(args.bank) == bool(args.catalog):
            parser.error("build-cuestionarios requiere un banco GIFT o --catalog, de forma excluyente.")
        if args.catalog and not args.selection:
            parser.error("--catalog requiere --selection con el reparto acordado.")
        if args.catalog and (args.metadata or args.per_category):
            parser.error("Con --catalog, los metadatos y las cuotas proceden del catálogo y --selection.")
        if not args.catalog and (args.selection or args.project or args.direct_material):
            parser.error("--selection y --project requieren --catalog.")
    try:
        from docencia.project import course_language
        status = 0
        if args.command == "init-project":
            from docencia.project import initialize_course
            from docencia.portable import empty_course, setup
            options = dict(include=[] if args.no_sources else args.include,
                           exclude=[] if args.no_exclusions else args.exclude,
                           output_language=args.output_language, wiki_mode=args.wiki_mode,
                           layout_language=args.layout_language)
            if not args.spaces and not isinstance(args.notes, str) and empty_course(args.root):
                if args.layout == "custom":
                    raise ValueError("Custom layout requires --spaces / Indica las raíces con --spaces.")
                result = setup(args.root, args.language or "es", apply=not args.dry_run, **options)
            else:
                if args.portable and not args.spaces:
                    from docencia.project import project_config_path
                    if not project_config_path(args.root):
                        raise ValueError("Existing or custom folders require --spaces / Indica las raíces con --spaces.")
                result = initialize_course(args.root, language=args.language, **options,
                                           spaces=read_json(args.spaces) if args.spaces else None, notes=args.notes,
                                           adopt_v3=args.adopt_v3, dry_run=args.dry_run, portable=args.portable,
                                           layout_mode=args.layout)
            status = 2 if result["status"] == "pending_approval" else 0
        elif args.command.startswith("coherence-"):
            from docencia import coherence, coherence_preview, course_baselines
            from docencia.project import _unique_json
            if args.command == "coherence-check":
                if args.sync or args.details:
                    result = coherence.check(args.root, scope=args.scope, details=args.details, sync=args.sync)
                    if not args.details:
                        result = coherence_preview.summary(result)
                else:
                    result = coherence_preview.preview(args.root, scope=args.scope)
            elif args.command == "coherence-record":
                report = json.loads(args.input.read_text(encoding="utf-8-sig"), object_pairs_hook=_unique_json)
                result = coherence.record(args.root, report)
            elif args.command == "coherence-freeze":
                files = json.loads(args.files.read_text(encoding="utf-8-sig"), object_pairs_hook=_unique_json)
                result = course_baselines.capture(args.root, assessment=args.assessment,
                                                  sitting=args.sitting, files=files)
            else:
                result = course_baselines.check(args.root, assessment=args.assessment, sitting=args.sitting)
            status = 2 if result["status"] in {"review", "missing", "blocked"} else 0
        elif args.command.startswith(("catalog-", "organize-")):
            result = dispatch(args)
            status = 2 if isinstance(result, dict) and result.get("status") == "needs_review" else 0
        elif args.command == "check-project":
            from docencia.project import check_project
            result = check_project(args.root, language=args.language)
            status = {"ok": 0, "incomplete": 2, "invalid": 1}[result["status"]]
        elif args.command == "plan-migration":
            from docencia.project import plan_migration
            moves = json.loads(args.moves.read_text(encoding="utf-8-sig"))
            result = plan_migration(args.root, moves)
            status = 1 if result["status"] == "invalid" else 0
        elif args.command == "register-map":
            from docencia.project_map import register_map
            result = register_map(args.root, args.map_dir, dry_run=args.dry_run, language=args.language)
        elif args.command == "validate-bank":
            if args.legacy_html:
                from docencia.legacy_gift import parse_legacy_gift as parse_gift, validate_location as validate_course_bank_files
            else:
                from docencia.gift import parse_gift
                from docencia.banks import validate_course_bank_files
            language = course_language(args.bank, language=args.language)
            validate_course_bank_files(args.bank, language=language)
            questions = parse_gift(args.bank.read_text(encoding="utf-8-sig"), language=language)
            types = {}
            for question in questions:
                types[question["type"]] = types.get(question["type"], 0) + 1
            result = {"status": "ok", "questions": len(questions), "types": types}
        elif args.command == "validate-catalog":
            from docencia.banks import validate_catalog
            result = validate_catalog(args.catalog, project_root=args.project, direct_materials=args.direct_material,
                                      language=course_language(args.project or args.catalog, language=args.language))
        elif args.command == "build-cuestionarios":
            from docencia.cuestionarios import build_cuestionarios
            quotas = json.loads(args.per_category.read_text(encoding="utf-8-sig")) if args.per_category else None
            language = course_language(args.project or args.output, language=args.language)
            manifest = build_cuestionarios(args.bank, args.output, title=args.title, models=args.models, language=language,
                                   questions=args.questions, seed=args.seed, metadata_path=args.metadata,
                                   per_category=quotas, html_only=args.html_only,
                                   catalog_path=args.catalog, selection_path=args.selection,
                                   project_root=args.project, layout=args.layout, direct_materials=args.direct_material)
            statuses = {m["id"]: m["pdf_status"] for m in manifest["models"]}
            pending = any(str(s).startswith(("PDF pendiente", "PDF pending")) for states in statuses.values() for s in states.values())
            manifest_dir = (args.output.resolve() / "_datos_internos" if args.layout != "flat"
                            else args.output.resolve())
            result = {"status": "pdf_pending" if pending else "ok", "manifest": str(manifest_dir / "manifest.json"),
                      "excluded_question_ids": manifest["excluded_question_ids"], "pdf_status": statuses}
            status = 2 if pending else 0
        elif args.command == "check-moodle":
            from docencia.moodle import check_moodle
            result = check_moodle(args.manifest, args.model, args.order, legacy_base=args.legacy_base,
                                  legacy_evidence=args.legacy_evidence)
            status = 0 if result["status"] == "ok" else 1
        elif args.command == "check-moodle-feedback":
            from docencia.moodle import check_feedback
            result = check_feedback(args.config, args.report, args.model, args.before, args.upload, args.after,
                                    reviewed_edits=args.reviewed_edits)
        elif args.command == "build-feedback":
            from docencia.feedback import build_feedback
            result = build_feedback(args.manifest, args.input, args.config, args.output,
                                    legacy_base=args.legacy_base, legacy_evidence=args.legacy_evidence,
                                    detailed=args.detailed, consolidated=args.consolidated,
                                    gradebook_path=args.gradebook, language=course_language(args.manifest, language=args.language))
            status = 0 if result["status"] == "ok" else 1
        elif args.command == "export-grades":
            from docencia.grading import export_grades
            result = export_grades(args.evaluation, args.input, args.config, args.output,
                                   roster_path=args.roster,
                                   language=course_language(args.evaluation, language=args.language))
            status = 0 if result["status"] == "ok" else 1
        elif args.command == "render-markdown":
            from docencia.render import render_markdown
            result = render_markdown(args.input, args.output, title=args.title, html_only=args.html_only,
                                     language=course_language(args.output, language=args.language))
            status = 2 if str(result["pdf_status"]).startswith(("PDF pendiente", "PDF pending")) else 0
        else:
            from docencia.capabilities import diagnose
            result = diagnose(test_pdf=args.test_pdf)
            require_pdf = args.pdf or args.test_pdf
            status = 0 if result["pdf_ready" if require_pdf else "basic_ready"] else 2
            if args.project:
                from docencia.project import check_project
                result["project"] = check_project(args.project)
                result["project_tools_ready"] = result["python_supported"]
                if result["project"]["status"] == "invalid":
                    status = 1
                elif result["project"]["status"] != "ok" and status == 0:
                    status = 2
        if args.command == "coherence-check" and not args.details:
            print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
        else:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        return status
    except KeyError as exc:
        print(json.dumps({"status": "error", "message": f"Identificador o campo desconocido: {exc}."}, ensure_ascii=False), file=sys.stderr)
        return 1
    except (ValueError, OSError, RuntimeError) as exc:
        print(json.dumps({"status": "error", "message": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
