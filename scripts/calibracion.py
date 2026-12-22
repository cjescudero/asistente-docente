"""Private, read-only batch review. The agent supplies judgements, never this tool."""
import argparse
import json
from fractions import Fraction
from html import escape
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from docencia.evidence_links import project


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(key)
        result[key] = value
    return result


def require(condition, field):
    if not condition:
        raise ValueError(field)


def text(value):
    require(isinstance(value, str) and value.strip(), "text")
    return escape(value).replace("\n", "<br>")


def number(value):
    require(type(value) in (str, int), "number")
    return Fraction(value)


def interpretation(row, maximum, language):
    """Check the recorded decision, never infer an interpretation or a grade."""
    if "interpretation" not in row:
        return ""
    record = row["interpretation"]
    require(isinstance(record, dict), "interpretation")
    labels = {
        "prompt": ("Enunciado", "Prompt"), "reading": ("Lectura", "Reading"),
        "requirement": ("Exigencia", "Requirement"), "initial": ("Cumplimiento inicial", "Initial work"),
        "remedy": ("Subsanación", "Later correction"), "exception": ("Excepción docente", "Teacher exception"),
        "scope": ("Alcance", "Scope"),
    }
    decisions = {
        "essential": ("Esencial acreditado", "Essential requirements met"),
        "unmet": ("Requisito incumplido", "Unmet requirement"),
        "conflict": ("Conflicto obligatorio", "Conflicting rules"),
        "unresolved": ("Evidencia pendiente", "Missing evidence"),
    }
    decision = record.get("decision")
    require(decision in decisions and record.keys() <= set(labels) | {"decision"}, "decision")
    require("prompt" in record and "reading" in record, "prompt/reading")
    for a, b in (("initial", "remedy"), ("exception", "scope")):
        require((a in record) == (b in record), a + "/" + b)
    if decision in ("conflict", "unmet"):
        require("requirement" in record, "requirement")
    if decision in ("conflict", "unresolved"):
        require(row["status"] == "pending" and row.get("score") is None
                and "adjustment" not in row, "pending")
    else:
        require(row["status"] != "pending", "decision")
        score = number(row.get("adjustment", row)["score"])
        require(score == maximum if decision == "essential" else score < maximum, "decision/score")
    lang = int(language == "en")
    fields = [decisions[decision][lang]]
    for key, label in labels.items():
        if key in record:
            value = record[key]
            require(isinstance(value, str) and value.strip(), key)
            fields.append(f"{label[lang]} · {value}")
    return "\n".join(fields)


def report(data, language="es"):
    def tr(es, en):
        return en if language == "en" else es

    require("transcripts" not in data, "Verify evidence first / Verifica primero las evidencias")
    codes = data["codes"]
    require(isinstance(codes, list) and codes and len(set(codes)) == len(codes), "codes")
    maximum = number(data["grade_max"])
    indicators = data["indicators"]
    require(isinstance(indicators, dict) and indicators and maximum > 0, "indicators")
    require(sum(number(i["weight"]) for i in indicators.values()) == 100, "weight")
    totals = dict.fromkeys(codes, Fraction())
    adjusted = totals.copy()
    missing = {c: [] for c in codes}
    sections = []
    statuses = {"evidence": tr("Evidencia", "Evidence"), "blank": tr("Blanco confirmado", "Verified blank"),
                "pending": tr("Pendiente", "Pending")}
    headers = tr("Código|Respuesta|Evidencia|Propuesta y motivo|Ajuste docente",
                 "Code|Response|Evidence|Proposal and rationale|Teacher adjustment")
    for key, item in indicators.items():
        rows = item["rows"]
        limit, weight = number(item["max_score"]), number(item["weight"])
        require(limit > 0 and weight > 0 and set(rows) == set(codes), key)
        levels = {number(x) for x in item.get("levels", [])}
        if "levels" in item:
            require(levels and min(levels) >= 0 and max(levels) == limit, key)
        require(type(item.get("check_original", False)) is bool, key)
        scores = {}
        body = []
        for code in codes:
            row = rows[code]
            status = row["status"]
            answer = text(row["answer"]) if status == "evidence" else "—"
            evidence = text(row["evidence"])
            reason = text(row["reason"])
            reading = interpretation(row, limit, language)
            if reading:
                reason += "<br>" + text(reading)
            adjustment = proposal = "—"
            if status == "pending":
                require(row.get("score") is None and "adjustment" not in row, code)
                missing[code].append(f"{text(key)} ({maximum * weight / 100}) · {reason}")
                if row.get("answer"):
                    answer = text(row["answer"])
            else:
                require(status in ("blank", "evidence"), code)
                if item.get("check_original"):
                    evidence += "<br>" + text(row.get("original"))
                score = number(row["score"])
                require(0 <= score <= limit and (not levels or score in levels), code)
                if status == "blank":
                    require(not row.get("answer"), code)
                else:
                    scores[code] = score
                proposal = str(score)
                final = score
                if "adjustment" in row:
                    change = row["adjustment"]
                    final = number(change["score"])
                    require(0 <= final <= limit and (not levels or final in levels), code)
                    adjustment = f'{final} · {text(change["reason"])}'
                factor = maximum * weight / (100 * limit)
                totals[code] += score * factor
                adjusted[code] += final * factor
            body.append(f"<tr><th>{text(code)}</th><td>{statuses[status]}<br>{answer}</td>"
                        f"<td>{evidence}</td><td>{proposal} / {limit}<br>{reason}</td><td>{adjustment}</td></tr>")
        refs = item["references"]
        require(isinstance(refs, list) and len(set(refs)) == len(refs), key)
        if item.get("comparison_pending"):
            require(not refs, key)
        elif len(scores) >= 2:
            best = max(scores.values())
            require(refs and all(scores.get(c) == best for c in refs), key)
        else:
            require(not refs, key)
        anchors = ", ".join(map(text, refs)) or tr("Sin comparación", "No comparison")
        if item.get("comparison_pending"):
            anchors = tr("Comparación pendiente", "Comparison pending")
        sections.append(f'<h2>{text(key)} · {weight}%</h2><p>{text(item["threshold"])}</p>'
                        f'<p>{tr("Referencias", "References")} · {anchors} · {text(item["rationale"])}</p><table><tr><th>'
                        + headers.replace("|", "</th><th>") + "</th></tr>" + "".join(body) + "</table>")
    title = tr("Calibración privada · Propuestas", "Private calibration · Proposals")
    summary = tr("Código|Propuesta|Con ajustes|Pendientes (máximo) y motivo",
                 "Code|Proposal|With adjustments|Pending (maximum) and reason")
    labels = "".join(
        f'{selector} td:nth-child({index})::before{{content:"{label}";display:block;font-weight:bold}}'
        for selector, titles in (("table:first-of-type", summary), ("h2+p+p+table", headers))
        for index, label in enumerate(titles.split("|")[1:], 2)
    )
    out = [f'<!doctype html><html lang="{language}"><meta charset="utf-8"><title>{title}</title>',
           '<meta name="viewport" content="width=device-width, initial-scale=1">',
           '<style>body{font:1rem/1.5 system-ui;margin:3%;color:#17324b}table{border-collapse:collapse;'
           'width:100%}td,th{padding:.6rem;vertical-align:top;border:1px solid #bbc;overflow-wrap:break-word}th:first-child{min-width:5em}'
           'th{background:#edf4fa}h2{border-top:2px solid #177;padding-top:1rem}'
           '@media(max-width:760px){table,tbody,tr,th,td{display:block;box-sizing:border-box;overflow-wrap:anywhere}'
           'tr:first-child{display:none}tr{margin-bottom:1rem}' + labels + '}</style>',
           f'<h1>{title}</h1><p>{text(data["basis"])} · {tr("Máximo","Maximum")} {maximum}</p>',
           '<table><tr><th>' + summary.replace("|", "</th><th>") + "</th></tr>"]
    for code in codes:
        prefix = tr("Subtotal", "Subtotal") + " " if missing[code] else ""
        out.append(f'<tr><th>{text(code)}</th><td>{prefix}{totals[code]}</td>'
                   f'<td>{prefix}{adjusted[code]}</td><td>{"<br>".join(missing[code]) or "—"}</td></tr>')
    return "".join(out + ["</table>"] + sections + ["</html>"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--language", choices=["es", "en"], default="es")
    args = parser.parse_args()
    try:
        batch = json.loads(args.input.read_text(encoding="utf-8"), object_pairs_hook=unique, parse_float=str)
        project(batch, args.input, args.language)
        html = report(batch, args.language)
        with args.output.open("x", encoding="utf-8") as target:
            target.write(html)
    except (ValueError, KeyError, TypeError, OSError, ZeroDivisionError) as error:
        parser.error(str(error))
