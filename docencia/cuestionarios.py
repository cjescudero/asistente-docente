"""Selección reproducible y salidas de cuestionario desde un único modelo ordenado."""

from __future__ import annotations

import hashlib
import html
import json
import random
from pathlib import Path

from .banks import (coverage_report, load_catalog, load_selection, select_models,
                    select_flat_models, selection_diversity, serialize_bank, validate_variants)
from .language_context import with_diagnostics
from .quiz_language import QuizText, diagnostic, model_options
from .gift import parse_gift
from .render import document, external_output, fragment, print_pdf

SUPPORTED = {"single", "multiple", "truefalse", "numerical"}


def number(value: float) -> str:
    """Representación decimal que conserva el valor binario al releerlo."""
    return str(float(value))


def model_id(index: int) -> str:
    result = ""
    while index >= 0:
        result = chr(65 + index % 26) + result
        index = index // 26 - 1
    return result


def prepare(question: dict, number: int, rng: random.Random, metadata: dict, language="es") -> dict:
    info = metadata.get("questions", {}).get(question["id"], {})
    result = {"number": number, "source_id": question["id"],
              "source_category": question["category"], "concepts": info.get("concepts", []),
              "type": question["type"], "prompt": question["prompt"],
              "format": question["format"]}
    for field in ("source_bank_id", "source_question_id", "source_refs", "difficulty", "objective",
                  "family_id", "source_family_id", "variant_id"):
        if field in info:
            result[field] = info[field]
    if question["type"] == "numerical":
        result["numerical"] = question["numerical"]
        return result
    options = model_options(question, language)
    order = list(range(len(options)))
    rng.shuffle(order)
    result["options"] = [{"label": model_id(i), "text": options[j]["text"],
                          "weight": options[j]["weight"], "source_index": j}
                         for i, j in enumerate(order)]
    return result


def numeric_body(values: list[dict]) -> str:
    lines = []
    for item in values:
        value = (f"{number(item['min'])}..{number(item['max'])}" if "min" in item
                 else f"{number(item['value'])}:{number(item.get('tolerance', 0))}")
        weight = item.get("weight", 100)
        lines.append(f"=%{number(weight)}%{value}")
    return "#\n" + "\n".join(lines)


def reference(identifier: str, position: int) -> str:
    return f"{identifier}-P{position:03d}"


def obfuscated_gift(model: dict) -> str:
    t = QuizText(model.get("language", "es"))
    chunks = [f"$CATEGORY: {model.get('moodle_category', 'cuestionario/' + model['id'])}"]
    for q in model["questions"]:
        if q["type"] == "numerical":
            body = numeric_body(q["numerical"])
        else:
            lines = []
            for option in q["options"]:  # El orden visible es la autoridad.
                weight = option["weight"]
                if q["type"] != "multiple" and weight == 100:
                    prefix = "="
                else:
                    prefix = "~" if weight == 0 else f"~%{number(weight)}%"
                lines.append(f"{prefix}{t('Respuesta')} {option['label']}")
            body = "\n" + "\n".join(lines)
        chunks.append(f"::{reference(model['id'], q['number'])}::[plain]{t('Pregunta')} {q['number']:02d} {{{body}\n}}")
    return "\n\n".join(chunks) + "\n"


def moodle_gift(models: list[dict]) -> str:
    """One import file, with a blank line before each new category."""
    if len({m["id"] for m in models}) != len(models):
        raise ValueError("ID de modelo duplicado / Duplicate form ID")
    if len({m["moodle_category"] for m in models}) != len(models):
        raise ValueError("Categoría duplicada / Duplicate category")
    blocks = []
    for model in models:
        block = obfuscated_gift(model)
        verify_obfuscated(model, block)
        blocks.append(block)
    return "\n".join(blocks)


def verify_obfuscated(model: dict, text: str):
    t = QuizText(model.get("language", "es"))
    parsed = parse_gift(text)
    if len(parsed) != len(model["questions"]):
        raise ValueError(diagnostic("Error interno: recuento GIFT inconsistente."))
    for source, exported in zip(model["questions"], parsed):
        if exported["id"] != reference(model["id"], source["number"]):
            raise ValueError("Referencia GIFT incorrecta / Incorrect GIFT reference")
        if "moodle_category" in model and exported["category"] != model["moodle_category"]:
            raise ValueError(diagnostic("La categoría Moodle no coincide con el manifiesto."))
        if exported["prompt"] != f"{t('Pregunta')} {source['number']:02d}":
            raise ValueError(diagnostic("La numeración GIFT no coincide con el modelo."))
        if source["type"] == "numerical":
            actual = [{k:v for k,v in x.items() if k != "feedback"} for x in exported["numerical"]]
            expected = [{k:v for k,v in x.items() if k != "feedback"} for x in source["numerical"]]
            if actual != expected:
                raise ValueError(diagnostic("Los criterios numéricos cambiaron al exportar GIFT."))
        else:
            expected_type = "single" if source["type"] == "truefalse" else source["type"]
            expected = [(f"{t('Respuesta')} {o['label']}", o["weight"]) for o in source["options"]]
            actual = [(o["text"], o["weight"]) for o in exported["options"]]
            if exported["type"] != expected_type or actual != expected:
                raise ValueError(diagnostic("El tipo, el orden o los pesos cambiaron al exportar GIFT."))


def render_model(model: dict, title: str, *, teacher: bool) -> str:
    t = QuizText(model.get("language", "es"))
    body = ["<div class='questionnaire'>",
            f"<header class='questionnaire-header'><h1>{html.escape(title)}</h1>"
            f"<div class='model-id'>{html.escape(model.get('name', t('Modelo') + ' ' + str(model['id'])))}</div></header>"]
    if teacher:
        body.append(f"<p class='eyebrow'>{t('SOLUCIONARIO DOCENTE')}</p>")
    else:
        body.append(f"<div class='identity-grid'><div>{t('APELLIDOS Y NOMBRE')}<span></span></div>"
                    "<div>EMAIL<span></span></div></div>")
        instructions = " ".join([
            str(len(model["questions"])), t("pregunta." if len(model["questions"]) == 1 else "preguntas."),
            t("Marque sus respuestas en papel y traslade la misma opción o valor a Moodle."),
            t("Círculo: una respuesta; cuadrado: varias respuestas."),
            t("Las respuestas en blanco valen 0. Los créditos corresponden a una pregunta de 1 punto."),
        ])
        body.append(f"<aside class='instructions'>{instructions}</aside>")
    for q in model["questions"]:
        kind = {"single": "UNA RESPUESTA", "multiple": "VARIAS RESPUESTAS", "truefalse": "VERDADERO/FALSO", "numerical": "NUMÉRICA"}[q["type"]]
        body.append(f"<section class='question'><div class='question-heading'><h2>{t('Pregunta')} {q['number']:02d}</h2><span>{t(kind)}</span></div>")
        body.append(fragment(q["prompt"], q["format"]))
        if not teacher:
            if q["type"] == "numerical":
                credits = sorted({a.get("weight", 100) / 100 for a in q["numerical"]})
                instruction = t("Escriba un valor numérico. Crédito aceptado:") + " " + ", ".join(number(x) for x in credits) + "; " + t("fuera de los valores admitidos: 0.")
            else:
                positive = sorted({o["weight"] / 100 for o in q["options"] if o["weight"] > 0})
                other = sorted({o["weight"] / 100 for o in q["options"] if o["weight"] <= 0})
                instruction = (t("Marque las opciones que correspondan. Se suman los créditos de las opciones marcadas.")
                               if q["type"] == "multiple" else t("Marque una sola opción."))
                instruction += " " + t("Crédito por acierto:") + " " + ", ".join(number(x) for x in positive)
                instruction += "; " + t("por error:") + " " + ", ".join(number(x) for x in other) + "."

            body.append("<p class='scoring'>" + html.escape(instruction) + "</p>")
        if q["type"] == "numerical":
            body.append(f"<p class='numeric'>{t('Respuesta')}: __________________________</p>")
            if teacher:
                answers = []
                for answer in q["numerical"]:
                    value = (f"{t('Intervalo')}: {number(answer['min'])} {t('a')} {number(answer['max'])}" if "min" in answer
                             else f"{t('Valor')}: {number(answer['value'])}; {t('tolerancia')}: ±{number(answer.get('tolerance',0))}")
                    answers.append(f"{value}; {t('crédito')}: {number(answer.get('weight',100))}%")
                body.append(f"<p class='answer'>{'<br>'.join(html.escape(x) for x in answers)}</p>")
        else:
            shape = "square" if q["type"] == "multiple" else "circle"
            body.append(f"<ul class='options {shape}'>")
            for option in q["options"]:
                body.append(f"<li><span class='label'>{option['label']}</span> "
                            + fragment(option["text"], q["format"]) + "</li>")
            body.append("</ul>")
            if teacher:
                weights = "; ".join(f"{o['label']}: {number(o['weight'])}%" for o in q["options"])
                body.append(f"<p class='answer'>{t('Crédito')}: {html.escape(weights)}</p>")
        body.append("</section>")
    body.append("</div>")
    content = "".join(body)
    return document(title, content, language=t.language, math="\\(" in content or "\\[" in content)


def validate_metadata(metadata: dict, bank: list[dict]):
    if not isinstance(metadata, dict) or metadata.get("schema_version") != 1:
        raise ValueError(diagnostic("Metadatos: se requiere schema_version 1."))
    entries = metadata.get("questions", {})
    concepts = metadata.get("concepts", {})
    if not isinstance(entries, dict) or not isinstance(concepts, dict):
        raise ValueError(diagnostic("Metadatos questions y concepts deben ser objetos."))
    ids = {q["id"] for q in bank}
    if set(entries) - ids:
        raise ValueError(diagnostic("Los metadatos contienen identificadores que no existen en el banco."))
    for qid, entry in entries.items():
        if not isinstance(entry, dict) or not isinstance(entry.get("concepts", []), list):
            raise ValueError(diagnostic("Metadatos no válidos para {qid}.", qid=qid))
        if any(not isinstance(x, str) or x not in concepts for x in entry.get("concepts", [])):
            raise ValueError(diagnostic("Concepto no declarado en {qid}.", qid=qid))
    validate_variants(metadata, bank)
    for key, concept in concepts.items():
        if not isinstance(concept, dict) or not isinstance(concept.get("label", key), str):
            raise ValueError(diagnostic("Concepto no válido: {key}.", key=key))


@with_diagnostics
def build_cuestionarios(bank_path: str | Path | None, output_dir: str | Path, *, title: str | None = None,
                models: int = 4, questions: int = 5, seed: int = 42,
                metadata_path: str | Path | None = None, per_category: dict | None = None,
                html_only: bool = False, catalog_path: str | Path | None = None,
                selection_path: str | Path | None = None,
                project_root: str | Path | None = None, layout: str = "flat", direct_materials=None,
                language: str = "es") -> dict:
    from .course_outputs import course_output
    t = QuizText(language)
    if title is None:
        title = t("Cuestionario")
    base = external_output(course_output(output_dir, "generated", inputs=(project_root, bank_path, catalog_path)))
    if layout not in ("flat", "curso-v3", "curso-v4"):
        raise ValueError(diagnostic("layout debe ser flat, curso-v3 o curso-v4."))
    selection_target = base / "_datos_internos/seleccion.json"
    if layout != "flat" and catalog_path is not None:
        if selection_path is None or Path(selection_path).resolve() != selection_target.resolve():
            raise ValueError(diagnostic("En el formato de curso guarda --selection en <cuestionario>/_datos_internos/seleccion.json."))
        if selection_target.is_symlink() or not selection_target.is_file():
            raise ValueError(diagnostic("La selección previa debe ser un archivo regular."))
    if base.exists():
        if not base.is_dir() or base.is_symlink():
            raise ValueError(diagnostic("El destino del cuestionario debe ser una carpeta regular."))
        allowed = (layout != "flat" and catalog_path is not None
                   and {p.name for p in base.iterdir()} == {"_datos_internos"}
                   and selection_target.parent.is_dir() and not selection_target.parent.is_symlink()
                   and {p.name for p in selection_target.parent.iterdir()} == {"seleccion.json"})
        if any(base.iterdir()) and not allowed:
            raise ValueError(diagnostic("La carpeta de cuestionario debe estar vacía salvo la selección previa; no se sobrescriben modelos."))
    output = base / "_datos_internos" if layout != "flat" else base
    teacher_dir = base / t("docente") if layout != "flat" else output
    if (type(models) is not int or type(questions) is not int
            or not 1 <= models <= 100 or questions < 1):
        raise ValueError(diagnostic("Usa entre 1 y 100 modelos y al menos una pregunta."))
    catalog = selection = None
    if catalog_path is not None:
        if bank_path is not None or metadata_path is not None or per_category is not None:
            raise ValueError(diagnostic("El catálogo no se combina con banco único, metadatos externos o cuotas por categoría."))
        if selection_path is None:
            raise ValueError(diagnostic("El catálogo requiere un archivo de selección explícita."))
        selection = load_selection(selection_path, questions)
        catalog = load_catalog(catalog_path, project_root=project_root, direct_materials=direct_materials,
                               bank_ids=selection["selection"]["banks"])
        bank, metadata = catalog["bank"], catalog["metadata"]
        raw = serialize_bank(bank)
    else:
        if bank_path is None or selection_path is not None:
            raise ValueError(diagnostic("Indica un banco GIFT o un catálogo con su selección."))
        from .banks import validate_course_bank_files
        validate_course_bank_files(bank_path, metadata_path, project_root=project_root)
        raw = Path(bank_path).read_bytes()
        bank = parse_gift(raw.decode("utf-8-sig"))
        metadata = (json.loads(Path(metadata_path).read_text(encoding="utf-8-sig"))
                    if metadata_path else {"schema_version": 1, "questions": {}, "concepts": {}})
        validate_metadata(metadata, bank)
    available = [q for q in bank if q["type"] in SUPPORTED]
    excluded = [q["id"] for q in bank if q["type"] not in SUPPORTED]
    if len(available) < questions:
        raise ValueError(diagnostic("Banco insuficiente: {available} preguntas compatibles para {questions} solicitadas.", available=len(available), questions=questions))
    if per_category is not None:
        if (not isinstance(per_category, dict) or
            any(not isinstance(v, int) or isinstance(v, bool) or v < 0 for v in per_category.values()) or
            sum(per_category.values()) != questions):
            raise ValueError(diagnostic("Las cuotas por categoría deben ser enteros no negativos y sumar --questions."))
        for category, count in per_category.items():
            if sum(q["category"] == category for q in available) < count:
                raise ValueError(diagnostic("Banco insuficiente en categoría {category}.", category=category))
    rng = random.Random(seed)
    built = []
    if catalog is not None:
        selections, used = select_models(bank, metadata, selection["selection"], models, rng)
    else:
        selections, used = select_flat_models(bank, metadata, questions, per_category, models, rng)
    if not title.strip() or any(c in title for c in "\r\n/{}\\"):
        raise ValueError(diagnostic("El título debe ser un nombre de cuestionario sin saltos de línea ni /, llaves o barras inversas para su categoría Moodle."))
    by_id = {q["id"]: q for q in bank}
    for i in range(models):
        selected = [by_id[qid] for qid, _ in selections[i]]
        model = {"id": model_id(i), "language": language, "questions": [prepare(q, j+1, rng, metadata, language)
                 for j, q in enumerate(selected)], "files": {}, "pdf_status": {}}
        model["name"] = f"{t('Modelo')} {i + 1:02d}"
        model["moodle_category"] = f"$course$/top/{t('RespuestasCuestionariosOffline')}/{title}/{model['name']}"
        if catalog is not None:
            for prepared, (_, quota) in zip(model["questions"], selections[i]):
                prepared["quota_label"] = selection["selection"]["quotas"][quota]["label"]
            model["coverage"] = coverage_report(selections[i], metadata, selection["selection"]["quotas"])
        built.append(model)
    # Validar todos los modelos antes de escribir cualquier resultado.
    gift = moodle_gift(built)
    rendered = [(render_model(model, title, teacher=False),
                 render_model(model, title, teacher=True)) for model in built]
    if layout != "flat" and catalog is not None and selection_target.read_bytes() != selection["selection_bytes"]:
        raise ValueError(diagnostic("La selección cambió durante la preparación del cuestionario."))
    output.mkdir(parents=True, exist_ok=True)
    if layout != "flat":
        (base / t("alumnado")).mkdir()
    if layout != "flat":
        teacher_dir.mkdir()
    (output / "source").mkdir()
    (output / "source/bank.gift").write_bytes(raw)
    manifest = {"schema_version": 1, "language": language, "title": title, "seed": seed,
                "bank_sha256": hashlib.sha256(raw).hexdigest(), "bank_snapshot": "source/bank.gift",
                "metadata": metadata, "excluded_question_ids": excluded, "models": built}
    if catalog is not None:
        (output / "source/banks").mkdir()
        manifest["source_banks"] = []
        for original in catalog["banks"]:
            entry = {"id": original["id"], "questions": original["questions"]}
            for field, suffix in (("gift", ".gift"), ("metadata", ".metadata.json")):
                snapshot = f"source/banks/{original['id']}{suffix}"
                content = original[f"{field}_bytes"]
                (output / snapshot).write_bytes(content)
                entry[f"{field}_snapshot"] = snapshot
                entry[f"{field}_sha256"] = hashlib.sha256(content).hexdigest()
            manifest["source_banks"].append(entry)
        for kind, content in (("catalog", catalog["catalog_bytes"]),
                              ("selection", selection["selection_bytes"])):
            if layout != "flat" and kind == "selection":
                manifest[f"{kind}_snapshot"] = "seleccion.json"
                manifest[f"{kind}_sha256"] = hashlib.sha256(content).hexdigest()
                continue
            snapshot = f"source/{kind}.json"
            (output / snapshot).write_bytes(content)
            manifest[f"{kind}_snapshot"] = snapshot
            manifest[f"{kind}_sha256"] = hashlib.sha256(content).hexdigest()
    manifest["selection_report"] = selection_diversity(built, metadata, used)
    if catalog is not None:
        manifest["selection_report"]["coverage"] = {model["id"]: model["coverage"] for model in built}
    gift_path = teacher_dir / "moodle.gift"
    gift_path.write_text(gift, encoding="utf-8", newline="\n")
    gift_ref = (f"../{teacher_dir.name}/" if layout != "flat" else "") + gift_path.name
    for model, (student, teacher) in zip(built, rendered):
        stem = f"{t('modelo')}-{model['id']}"
        for role, content in [("student", student), ("teacher", teacher)]:
            role_dir = (base / t("alumnado") if layout != "flat" and role == "student"
                        else teacher_dir if layout != "flat" and role == "teacher" else output)
            file = role_dir / f"{stem}-{role}.html"
            file.write_text(content, encoding="utf-8")
            prefix = f"../{role_dir.name}/" if role_dir != output else ""
            model["files"][f"{role}_html"] = prefix + file.name
            pdf = file.with_suffix(".pdf")
            ok, status = (False, "not_requested") if html_only else print_pdf(file, pdf, language=language)
            model["pdf_status"][role] = status
            if ok:
                model["files"][f"{role}_pdf"] = prefix + pdf.name
        model["files"]["gift"] = gift_ref
    (output / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    if catalog is not None:
        (output / "coverage.json").write_text(
            json.dumps(manifest["selection_report"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if layout != "flat":
        record = {"schema_version": 1, "id": base.name, "type": "cuestionario", "status": "borrador"}
        record_path = output / "material-docente.json"
        record_path.write_text(
            json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        links = ["## " + t("Modelos y archivos") + "\n"]
        links.append(f"[{t('GIFT para Moodle')}]({gift_ref.removeprefix('../')})\n")
        for model in built:
            files = model["files"]
            name = model["id"]
            labels = [("student_html", f"{t('Modelo')} {name} (HTML)"),
                      ("student_pdf", t("PDF para imprimir")), ("teacher_html", t("Solucionario")),
                      ("teacher_pdf", t("PDF docente"))]
            items = [f"[{label}]({files[key].removeprefix('../')})" for key, label in labels if key in files]
            links.append(f"- **{model['name']} (ID {name}):** " + " · ".join(items)
                         + f". {t('Categoría Moodle')}: `{model['moodle_category']}`")
            refs = " → ".join(f"`{reference(name, q['number'])}`" for q in model["questions"])
            links.append("  - " + ("Question order" if language == "en" else "Orden de preguntas")
                         + f" ({len(model['questions'])}): " + refs)
        controls = [f"[{t('Manifiesto')}](_datos_internos/manifest.json)"]
        if catalog is not None:
            controls = [f"[{t('Selección')}](_datos_internos/seleccion.json)", *controls,
                        f"[{t('Informe de cobertura')}](_datos_internos/coverage.json)"]
        links.append("\n" + " · ".join(controls) + "\n")
        intro = (
            "# Prepared quiz\n\nStatus: **draft**.\n\n"
            "Open the printable models in `students/` and the answer keys and Moodle GIFT file in "
            "`instructor/`. The manifest and frozen sources are in `_datos_internos/`. "
            "Check each model and its answer mappings before use. Update the status here and "
            "in the material record.\n\n"
            "Ask for step-by-step guidance as you set up Moodle. "
            "Import moodle.gift once for all forms with ‘Get category from file’ enabled. Create one hidden quiz per form. Disable both "
            "question and answer shuffling. Compare every reference and option with the printed "
            "form in preview before making it available.\n\n"
            "After marking, use the manifest, question-level results and Moodle gradebook to prepare "
            "feedback. The overall grade alone cannot identify topics to review.\n\n"
            if language == "en" else
            "# Cuestionario preparado\n\nEstado: **borrador**.\n\n"
            "Abre los modelos imprimibles en `alumnado/` y los solucionarios y GIFT en `docente/`. "
            "La selección, el manifiesto y los bancos congelados están en `_datos_internos/`. "
            "Revisar modelos y correspondencias antes de utilizarlos. Actualizar el estado en este "
            "documento y en el registro técnico, sin mover los archivos.\n\n"
            "Pide al asistente que te guíe mientras preparas Moodle paso a paso. "
            "Importa moodle.gift una sola vez para todos los modelos con «Obtener categoría del archivo». Crea un cuestionario oculto por modelo. "
            "Desactiva la mezcla de preguntas y respuestas. Antes de habilitarlo, compara todas las "
            "referencias y opciones de la vista previa con el papel.\n\n"
            "Después de la evaluación, se podrá preparar feedback con el manifiesto, el detalle por "
            "pregunta y la hoja de calificaciones de Moodle. Una nota global no basta para identificar "
            "dificultades conceptuales. Si ya hay resultados o feedback, comprobar su modelo y "
            "convocatoria antes de sugerir una nueva generación. La siguiente tarea requiere un encargo del docente.\n\n"
        )
        readme = "README.md" if language == "en" else "LEEME.md"
        (base / readme).write_text(intro + "\n".join(links) + "\n", encoding="utf-8")
    return manifest
