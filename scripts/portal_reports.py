"""Versioned teacher reports. Requires the optional PDF environment."""
from pathlib import Path
import argparse
import html
import json
import os
import re
import statistics
import tempfile

if __package__:
    from .portal import Course, safe, sha, dump, write
else:
    from portal import Course, safe, sha, dump, write


def text(s):
    return re.sub(r"([\\|*_\[\]#\x60~])",r"\\\1",html.escape(" ".join(str(s).split()),quote=False))


def document(a,en=False):
    """No personal identifiers beyond the teacher's local display codes."""
    def t(es,eng):return eng if en else es
    def n(v,places=4):
        if v is None:return "—"
        s=f"{v:.{places}f}".rstrip('0').rstrip('.')
        return s if en else s.replace('.',',')
    def matrix(header,items):
        def row(v):return "| "+" | ".join(map(str,v))+" |"
        return "\n".join([row(header),row(["---"]+["---:"]*(len(header)-1))]+[row(r) for r in items])
    rows=a["rows"]
    if not rows or a["blocked"] or a.get("stale"):
        raise ValueError("Revisar antes de generar / Check before generating: "+a["id"])
    title=text(a["title"])
    head=[t("**USO DOCENTE**","**TEACHER COPY**")+"  ·  "+t("Revisión ","Review ")+a["revision"][:10],
          "# "+title,"## "+t("Resumen ejecutivo","Executive summary")]
    if a.get('provisional'):
        head.append(t("**Calificaciones propuestas, pendientes de validación.**","**Proposed grades pending approval.**"))
    scores=[r["score"] for r in rows if r["score"] is not None]
    def stat(values):
        return [len(values)]+([n(op(values),3) for op in (statistics.mean,statistics.median,min,max)] if values else ['—']*4)
    cols=['N',t("Media","Mean"),t("Mediana","Median"),t("Mínimo","Minimum"),t("Máximo","Maximum")]
    head.append(text(a.get("executive") or t("Síntesis cualitativa pendiente.","Qualitative summary pending.")))
    head.append(matrix(cols,[stat(scores)]))
    head.append("## "+t("Calificaciones","Grades"))
    head.append(matrix([t("Estudiante","Student"),t("Nota","Grade"),t("Escala","Scale"),t("Incidencias","Issues")],
        [[text(r["code"]),n(r["score"]),n(r['max']),sum(bool(c.get("issue")) for c in r.get("criteria",[]))] for r in rows]))
    criteria={c['id']:c for r in rows for c in r.get("criteria",[])}
    groups={}
    for c in criteria.values():
        if c.get('section'):
            groups.setdefault(c['section'],[]).append(c['id'])
    def grid(groups):
        table=[]
        for code,ids in groups.items():
            cells=[[c for c in r.get("criteria",[]) if c['id'] in ids] for r in rows]
            cells=[v for v in cells if v]
            total=[sum(c['score'] for c in v) for v in cells]
            mx={sum(c['max'] for c in v) for v in cells}
            achieved=[sum(c['score'] for c in v)/sum(c['max'] for c in v) for v in cells]
            table.append([text(code),n(next(iter(mx))) if len(mx)==1 else "—",*stat(total),n(statistics.mean(achieved)*100,3)+" %"])
        return matrix([t("Indicador","Indicator"),t("Puntos","Points"),*cols,t("Logro","Attainment")],table)
    exercises={}
    for section,ids in groups.items():
        match=re.match(r"^(\d+)[a-z]",str(section),re.I)
        if match:exercises.setdefault(match[1],[]).extend(ids)
    if exercises:
        head+=["## "+t("Por ejercicio","By exercise"),grid(exercises)]
    if groups:
        head+=["## "+t("Por apartado","By section"),grid(groups)]
    items=list(criteria.values())
    if items:
        head+=['## '+t("Comparación por criterio","Criterion comparison"),
               t("Las columnas muestran puntos de la rúbrica. El logro expresa el porcentaje medio del máximo de cada criterio.","Columns use rubric points. Attainment is the mean percentage of the maximum for each criterion.")]
    codes=[c['id'] if len(c['id'])<=14 else f"C{i+1}" for i,c in enumerate(items)]
    if len(set(codes))!=len(items):codes=[f"C{i+1}" for i in range(len(items))]
    for start in range(0,len(items),8):
        batch=items[start:start+8]
        labels=codes[start:start+8]
        head.append(grid({code:[c['id']] for c,code in zip(batch,labels)}))
        head.append(matrix([t("Ficha","Record")]+[text(k) for k in labels],
            [[text(r['code'])]+[n(next((v['score'] for v in r.get('criteria',[]) if v['id']==c['id']),None)) for c in batch] for r in rows]))
        head.append("\n".join("- **"+text(code)+"** · "+text(c.get("label") or c['id']) for c,code in zip(batch,labels)))
    issues=[f"- **{text(r['code'])} · {text(c['id'])}**. {text(c['issue'])}" for r in rows for c in r.get('criteria',[]) if c.get('issue')]
    head.append('## '+t('Revisión docente','Teacher review'))
    head.append('\n'.join(issues) or t("Sin discrepancias registradas entre los resultados y las evidencias revisadas.","No discrepancies recorded for the reviewed evidence."))
    return '\n\n'.join(head)+'\n'


CSS="""
@page{size:A4;margin:19mm 16mm 20mm}body{font:11pt/1.49 system-ui;color:#183a34}
h1,h2{font:normal 26pt/1.2 Georgia;color:#064c42;break-after:avoid;margin:12pt 0 8pt}
h2{font-size:17pt}strong{color:#00685b}p:first-child{font-size:9pt;letter-spacing:1pt}
li{margin-bottom:5pt}ul{padding-left:17pt}li,tr,table{break-inside:avoid}
table{width:100%;border-collapse:collapse;font-size:9pt;text-align:right;font-variant-numeric:tabular-nums;margin:10pt 0 14pt}
td,th{padding:4pt;border-bottom:1px solid #dfeae5}th{background:#14554d;color:white}
tr:nth-child(even){background:#f1f7f3}td:first-child,th:first-child{text-align:left}
p,li,td,th{overflow-wrap:anywhere}*{print-color-adjust:exact;-webkit-print-color-adjust:exact}
"""


def reports(course, keys=None):
    from markdown_it import MarkdownIt
    from playwright.sync_api import sync_playwright
    md=MarkdownIt("commonmark",{"html":False}).enable('table')
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        page=browser.new_page(offline=True)
        for card in course.model(edit=True)["activities"]:
            key=card["id"]
            if keys and key not in keys:continue
            if not card.get('rows') and not card.get('blocked'):continue
            folder,base=course.folders[key]
            index=safe(course.root,base/"informes-portal.json")
            old=json.loads(index.read_bytes()) if index.exists() else {}
            body=document(card,course.lang=='en')
            page.set_content('<!doctype html><meta charset="utf-8"><style>'+CSS+'</style>'+md.render(body))
            pdf=page.pdf(prefer_css_page_size=True,print_background=True,display_header_footer=True,
                         header_template='<span></span>',footer_template='<div style="font:9px sans-serif;text-align:center;width:100%;color:#335950"><span class="pageNumber"></span> / <span class="totalPages"></span></div>')
            if course.get(key)[1]!=card["revision"]:raise ValueError("Revisión modificada / Revision changed")
            outputs={"informe-general.md":body.encode(),"informe-general.pdf":pdf}
            for f in outputs:
                dest=safe(course.root,folder/f)
                if dest.exists() and (f not in old or old[f][1]!=sha(dest.read_bytes())):raise FileExistsError(f)
            for f,raw in outputs.items():
                with tempfile.NamedTemporaryFile(dir=folder,delete=False) as tmp:
                    tmp.write(raw)
                Path(tmp.name).replace(folder/f)
            write(index,dump({f:[card["revision"],sha(raw)] for f,raw in outputs.items()}))
            print(key)
        browser.close()
    course.build()


if __name__=="__main__":
    os.umask(0o077)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("course")
    parser.add_argument("--actividad",action="append")
    args=parser.parse_args()
    reports(Course(args.course),args.actividad)
