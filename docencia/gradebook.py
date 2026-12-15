"""Moodle gradebook templates, independent marking and one current course CSV."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import re
import tempfile
import unicodedata
from pathlib import Path

from .assessment import assessment_paths
from .course_outputs import course_output
from .feedback import _PACKAGE_ROOT, _read_csv
from .language_context import current_language


def _export_timestamp(name):
    """Match only Moodle's timeexported metadata, never a graded activity."""
    normalized = unicodedata.normalize("NFC", " ".join(name.split())).casefold()
    return normalized in {
        "última descarga de este curso",
        "última descarga deste curso",
        "last downloaded from this course",
    }


def _msg(es, en):
    return en if current_language() == "en" else es


def _check(condition, es, en):
    if not condition:
        raise ValueError(_msg(es, en))


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def _csv_bytes(rows):
    stream = io.StringIO(newline="")
    csv.writer(stream).writerows(rows)
    return stream.getvalue().encode("utf-8-sig")


def _header(names):
    _check(names and all(isinstance(s, str) and s.strip() for s in names)
           and len(names) == len(set(names)),
           "Se necesitan cabeceras de texto únicas y no vacías.",
           "Expected unique, non-empty text headers.")
    return list(names)


def _table(path, sheet, *, template=False, delimiter=None):
    """For a template, never iterate beyond the first row or use cached grades."""
    if path.suffix.lower() == ".csv":
        if template:
            with path.open(encoding="utf-8-sig", newline="") as stream:
                return _header(next(csv.reader(stream, delimiter=delimiter or ",", strict=True), [])), []
        header, entries, _ = _read_csv(path, delimiter)
        return _header(header), [values for _, values in entries]
    _check(path.suffix.lower() == ".xlsx", "Usa XLSX o CSV.", "Use XLSX or CSV.")
    try:
        from openpyxl import load_workbook
    except ImportError as exc:
        raise ValueError(_msg("Falta openpyxl. Instala las dependencias del plugin.",
                              "Missing openpyxl. Install the plugin dependencies.")) from exc
    try:
        book = load_workbook(path, read_only=True, data_only=False, keep_links=False)
        try:
            if sheet is None:
                _check(len(book.worksheets) == 1, "Indica la hoja que se debe usar.",
                       "Specify the worksheet to use.")
                ws = book.worksheets[0]
            else:
                _check(sheet in book.sheetnames, "No se encuentra la hoja.", "Worksheet not found.")
                ws = book[sheet]
            first = next(ws.iter_rows(max_row=1), ())
            names = [cell.value if cell.data_type != "f" else None for cell in first]
            while names and names[-1] is None:
                names.pop()
            header = _header(names)
            if template:
                return header, []
            rows = []
            for cells in ws.iter_rows(min_row=2, max_col=len(header)):
                if all(cell.value is None for cell in cells):
                    continue
                rows.append([_cell(cell) for cell in cells])
            return header, rows
        finally:
            book.close()
    except (OSError, ValueError):
        raise
    except Exception as exc:
        raise ValueError(_msg("No se pudo leer el Excel.", "Could not read the workbook.")) from exc


def _cell(cell):
    if cell.value is None:
        return ""
    if cell.data_type in ("e", "f"):
        return None  # reject only if selected as an identity field
    if isinstance(cell.value, int) and re.fullmatch("0+", cell.number_format):
        return str(cell.value).zfill(len(cell.number_format))
    if cell.data_type == "n" and cell.number_format != "General":
        return None
    return str(cell.value)


def _index(header, rows, key):
    _check(key in header, "Falta el identificador.", "Missing identifier column.")
    result = {}
    for values in rows:
        record = dict(zip(header, values, strict=True))
        value = record[key]
        _check(value and value.strip() == value and value not in result,
               "Identificador ausente, ambiguo o duplicado en el listado o acumulado.",
               "Missing, ambiguous or duplicate identifier in roster or course grades.")
        result[value] = record
    return result


def _read(path):
    _check(not path.is_symlink(), "Destino enlazado no permitido.", "Symlink output is not allowed.")
    return path.read_bytes() if path.exists() else None


def _publish(files, snapshots, stage):
    """Validate all bytes before replacing anything. Restore on ordinary I/O failure."""
    prepared = {}
    for dest, data in files.items():
        path = stage / dest.name
        path.write_bytes(data)
        if path.suffix == ".csv":
            header, rows = _table(path, None, delimiter=",")
            if _csv_bytes([header, *rows]) != data:
                raise ValueError(_msg("Fallo al releer el CSV.", "CSV read-back failed."))
        else:
            json.loads(path.read_bytes())
        prepared[dest] = path
    for dest in files:
        _check(_read(dest) == snapshots[dest],
               "El destino cambió durante la operación.", "Output changed during export.")
    replaced = []
    try:
        for dest, path in prepared.items():
            os.replace(path, dest)
            replaced.append(dest)
    except OSError:
        for dest in reversed(replaced):
            if snapshots[dest] is None:
                dest.unlink(missing_ok=True)
            else:
                rollback = stage / dest.name
                rollback.write_bytes(snapshots[dest])
                os.replace(rollback, dest)
        raise


def export_book(evaluation, template, config_path, output_dir, roster):
    """Use only the template header. Keep unrelated results after grading succeeds."""
    from .grading import _export_grades, _validate_config

    inputs = [Path(p).expanduser().resolve() for p in (evaluation, template, config_path)]
    evaluation, template, config_path = inputs
    if roster is not None:
        roster = Path(roster).expanduser().resolve()
        inputs.append(roster)
    report = {"status": "blocked", "outputs": [], "incidents": [], "audit": [],
              "rows": 0, "updated": 0, "input_sha256": {}}
    try:
        output = course_output(output_dir, "submissions", inputs=inputs)
        parent = course_output(output.parent, "submissions", inputs=inputs)
        _check(parent != _PACKAGE_ROOT and _PACKAGE_ROOT not in parent.parents
               and output != parent and output.parent == parent,
               "Usa una carpeta de actividad dentro de Correcciones.", "Use an activity folder inside Marking.")
        config = json.loads(config_path.read_text(encoding="utf-8-sig"))
        _validate_config(config)
        _check(config["profile"] == "gradebook" and "activity_column" not in config
               and "attempt_column" not in config and roster != template,
               "Se requiere un libro por columnas y un listado independiente.",
               "A column-based gradebook and a separate roster are required.")
        label = config.get("activity_label")
        _check(isinstance(label, str) and label and label.strip() == label
               and not re.search(r'[<>:"/\\|?*\x00-\x1f]', label),
               "Indica un activity_label válido.", "Specify a valid activity_label.")
        key = config["identifier_column"]
        ids = config.get("identity_columns")
        pair = [config["grade_column"], config["feedback_column"]]
        _check(isinstance(ids, list) and key in _header(ids) and not set(ids).intersection(pair),
               "Revisa identity_columns e identifier_column.",
               "Check identity_columns and identifier_column.")
        template_header, _ = _table(template, config.get("template_sheet"), template=True,
                                    delimiter=config.get("delimiter"))
        # Moodle validates even an unmapped timestamp. A template has no export date.
        header = [s for s in template_header if not _export_timestamp(s)]
        missing = [s for s in ids + pair if s not in header]
        _check(not missing, f"Faltan columnas en la plantilla: {missing}", f"Missing template columns: {missing}")
        full = parent / _msg("Calificaciones y comentarios de todas las entregas.csv",
                             "Grades and feedback for all assignments.csv")
        single = output / _msg(f"Calificaciones y comentarios de la {label}.csv",
                               f"Grades and feedback for {label}.csv")
        portable = assessment_paths(output, template, single)
        if portable:
            full, single = portable
            course_output(full, "submissions", inputs=inputs)
        audit = output / "grading-report.json"
        _check(not any(p in inputs for p in (full, single, audit)),
               "Una salida coincide con una entrada.", "Output would replace an input.")
        other = parent / ("Grades and feedback for all assignments.csv" if current_language() == "es"
                          else "Calificaciones y comentarios de todas las entregas.csv")
        # A stale output path after a rename must not start a second course CSV.
        folder = unicodedata.normalize("NFC", parent.name)
        alternative = {"Correcciones": "Corrección", "Corrección": "Correcciones"}.get(folder)
        if alternative:
            sibling = parent.with_name(alternative)
            _check(not any((sibling / f.name).is_file() for f in (full, other)),
                   f"Ya hay un acumulado en {alternative}. Revisa la ruta antes de exportar a {folder}.",
                   f"A gradebook already exists in {alternative}. Check the path before exporting to {folder}.")
        _check(not other.exists(), "Utiliza el idioma del acumulado existente.",
               "Use the language of the existing cumulative gradebook.")
        if not portable and parent.is_dir():
            for sibling in parent.iterdir():
                if sibling.is_dir() and not sibling.is_symlink() and sibling.resolve() != output:
                    _check(not (sibling / single.name).exists(),
                           "La actividad ya tiene otra carpeta de corrección. Reutilízala.",
                           "This assignment already has a marking folder. Reuse it.")
        output.mkdir(parents=True, exist_ok=True)
        _check(not full.is_symlink() and (roster is None or not roster.samefile(template)),
               "Se requiere un listado independiente.", "Use a separate roster.")
        source = roster if roster else full
        _check(source.is_file(), "Falta el listado oficial o un acumulado verificado.",
               "Provide an official roster or a verified cumulative file.")
        cols, values = _table(source, config.get("roster_sheet"),
                              delimiter=config.get("roster_delimiter") if roster else ",")
        students = _index(cols, values, key)
        _check(all(field in cols for field in ids)
               and all(person[field] is not None for person in students.values() for field in ids),
               "No se puede verificar la identificación del listado.",
               "Could not verify the roster identity fields.")
        # Give the grading engine only identities and empty cells, never previous marks.
        fields = [s for s in header if s in ids] + pair
        rows = [[person[s] for s in fields[:-2]] + ["", ""] for person in students.values()]
        with tempfile.TemporaryDirectory(dir=output, prefix=".grade-") as tmp:
            stage = Path(tmp)
            blank = stage / "participants.csv"
            blank.write_bytes(_csv_bytes([fields, *rows]))
            report = _export_grades(evaluation, blank, config_path, stage / "check", template_mode=True)
            if report["status"] != "ok":
                return report
            _, entries = _table(Path(report["outputs"][0]), None, delimiter=",")
            report["outputs"] = []
            snapshots = {path: _read(path) for path in (full, single, audit)}
            if snapshots[audit] is not None:
                marker = json.loads(snapshots[audit]).get("gradebook", {})
                _check(marker.get("activity_id") == config["activity_id"]
                       and marker.get("attempt_id") == config["attempt_id"]
                       and marker.get("file") == single.name and marker.get("columns") == pair,
                       "La carpeta corresponde a otra actividad, convocatoria o perfil.",
                       "This directory belongs to another activity, attempt or profile.")
            if snapshots[full] is not None:
                cols, values = _table(full, None, delimiter=",")
                previous = _index(cols, values, key)
                lost = [s for s in cols if s not in header and not _export_timestamp(s)
                        and any(v[s] for v in previous.values())]
                _check(not lost, f"Columnas con datos que se perderían: {lost}",
                       f"Nonempty columns would be lost: {lost}")
                _check(previous.keys() <= students.keys(),
                       "El listado omite participantes del acumulado.", "Roster omits existing participants.")
            else:
                _check(snapshots[single] is None and snapshots[audit] is None,
                       "Falta el acumulado del curso. Revisa su ubicación antes de sustituir resultados.",
                       "Cumulative book missing. Check its location before replacing results.")
                previous = {}
            if snapshots[single] is not None and snapshots[audit] is None:
                # Adopt a verified, pre-plugin extract only when it exactly matches the book.
                existing_header, existing_rows = _table(single, None, delimiter=",")
                existing = _index(existing_header, existing_rows, key)
                _check(set(existing_header) == set(fields) and previous.keys() == existing.keys()
                       and all(all(previous[k].get(s) == row[s] for s in fields)
                               for k, row in existing.items()),
                       "El CSV individual no coincide con el acumulado. Revisa las diferencias.",
                       "Assignment CSV differs from cumulative grades. Review the differences.")
            merged = []
            assessed = {item["identifier"] for item in report["audit"]}
            for entry in entries:
                new = dict(zip(fields, entry, strict=True))
                identifier = new[key]
                prior = previous.get(identifier, {})
                _check(all(not prior.get(s) or new[s] == prior[s] for s in ids),
                       "Hay discrepancias de identidad entre listado y acumulado.",
                       "Identity mismatch between roster and cumulative gradebook.")
                _check(identifier in assessed or not any(prior.get(s) for s in pair),
                       "Falta una valoración de la actividad. Revisa la cobertura del lote.",
                       "Missing assessment for this activity. Check batch coverage.")
                merged.append([new[s] if s in new else prior.get(s, "") for s in header])
            data = {single: _csv_bytes([fields, *entries]), full: _csv_bytes([header, *merged])}
            report["input_sha256"].pop("moodle")
            report["input_sha256"]["template_header"] = _digest(_csv_bytes([template_header]))
            report["input_sha256"]["identities"] = _digest(blank.read_bytes())
            report["gradebook"] = {"activity_id": config["activity_id"], "attempt_id": config["attempt_id"],
                                   "file": single.name, "columns": pair, "identity_columns": fields[:-2],
                                   "template": template.name, "header_only": True,
                                   "excluded_columns": [s for s in template_header if _export_timestamp(s)]}
            report["outputs"] = [str(full), str(single)]
            report["output_sha256"] = {p.name: _digest(b) for p, b in data.items()}
            data[audit] = (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode()
            _publish(data, snapshots, stage)
        return report
    except (ValueError, KeyError, TypeError, OSError, csv.Error, AttributeError) as exc:
        report.update(status="blocked", outputs=[], updated=0)
        report["incidents"].append({"code": "GRADEBOOK", "level": "error", "message": str(exc)})
        return report
