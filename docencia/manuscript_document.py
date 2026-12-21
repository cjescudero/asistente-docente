"""Editable and printable representations of ordered manuscript blocks."""
import base64
import html
import re

from .render import document


def atoms(part, level="page"):
    """Read in page order, retaining the actual doubt objects."""
    if isinstance(part, str):
        yield part
    elif isinstance(part, dict) and ("id" in part or ("drawing" in part and level == "page")):
        yield part
    elif isinstance(part, list) and part and level in ("cell", "formula"):
        for token in part:
            yield from atoms(token, "inline" if level == "cell" else "symbol")
    elif isinstance(part, dict) and set(part) == {"equation"} and level in ("page", "cell", "inline"):
        yield from atoms(part["equation"], "formula")
    elif isinstance(part, dict) and set(part) == {"heading"} and level == "page":
        yield from atoms(part["heading"], "cell")
        yield "\n"
    elif isinstance(part, dict) and set(part) == {"table", "header"} and level == "page":
        rows = part["table"]
        if not (isinstance(rows, list) and rows and isinstance(part["header"], bool)
                and all(isinstance(row, list) and row and len(row) == len(rows[0]) for row in rows)):
            raise ValueError("Invalid table / Tabla no rectangular")
        yield "\n"
        for row in rows:
            for i, cell in enumerate(row):
                if i:
                    yield "\t"
                yield from atoms(cell, "cell")
            yield "\n"
    else:
        raise ValueError("Invalid manuscript block / Bloque de manuscrito no válido")


def resolved(block, decisions):
    if isinstance(block, list):
        return [resolved(x, decisions) for x in block]
    if isinstance(block, dict):
        if "id" in block:
            return dict(id=block["id"], **decisions[block["id"]])
        return {k: resolved(v, decisions) for k, v in block.items()}
    return block


def render(pages, drawings, language):
    en = language == "en"
    label = "Page" if en else "Página"
    title = "Digital exam" if en else "Examen digitalizado"
    figure = "Figure" if en else "Figura"
    math = False

    def inline(value, md=False, tex=False):
        nonlocal math
        if isinstance(value, list):
            return "".join(inline(v, md, tex) for v in value)
        if isinstance(value, dict) and "equation" in value:
            math = True
            raw = inline(value["equation"], md, True)
            if md:
                return "$" + raw + "$"
            return r'<span class="mathjax_process">\(' + raw + r'\)</span>'
        if isinstance(value, dict):
            value = value["text"]
        if not md:
            return html.escape(value)
        if tex:
            return re.sub(r"<(?=[A-Za-z!/])", lambda m: r"\lt ", value)
        return re.sub(r"([\\*_$#\[\]\x60!|~])", r"\\\1", html.escape(value, quote=False))

    def table(block, md):
        rows = block["table"]
        if md and block["header"] and all("\n" not in inline(c, True) and "|" not in inline(c, True)
                                          for row in rows for c in row):
            lines = ["| " + " | ".join(inline(c, True) for c in row) + " |" for row in rows]
            lines.insert(1, "|" + "---|" * len(rows[0]))
            return "\n\n" + "\n".join(lines) + "\n\n"
        out = ["<table>"]
        for i, row in enumerate(rows):
            tag = "th" if i == 0 and block["header"] else "td"
            out.append("<tr>" + "".join(f"<{tag}>{inline(c)}</{tag}>" for c in row) + "</tr>")
        return "\n\n" + "".join(out) + "</table>\n\n"

    def part(value, md):
        if isinstance(value, dict):
            if "drawing" in value:
                name = value["drawing"]
                if md:
                    return f"\n\n![{figure}]({name})\n\n"
                mime = "image/png" if name.endswith(".png") else "image/jpeg"
                data = base64.b64encode(drawings[name]).decode("ascii")
                return f'<figure><img alt="{figure}" src="data:{mime};base64,{data}"></figure>'
            if "heading" in value:
                heading = inline(value["heading"], md)
                return f"\n\n### {heading}\n\n" if md else f"<h3>{heading}</h3>"
            if "table" in value:
                return table(value, md)
        text = inline(value, md)
        return text.replace("\n", "  \n") if md else text

    nav, sections, markdown = [], [], ["# " + title]
    for page in pages:
        n = page["page"]
        tag = f"{label} {n}"
        nav.append(f'<a href="#p{n}">{tag}</a>')
        body = "".join(part(v, False) for v in page["parts"])
        sections.append(f'<section id="p{n}"><h2>{tag}</h2><div class="content mathjax_ignore">{body}</div></section>')
        markdown.extend(["## " + tag, "".join(part(v, True) for v in page["parts"])])
    style = """<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{padding:1rem;color:#173c39}nav a{color:#006954;margin-right:1em}
section{border-top:2px solid #337568;margin-top:1.6em}
.content,td,th{white-space:pre-wrap;overflow-wrap:anywhere}
.content{font-size:12pt}h2{font-size:10pt;color:#446561}
table{white-space:normal}th{background:#e8f4ed}figure{margin:1em 0}
img{max-width:100%;max-height:70vh}tr,figure{break-inside:avoid}
mjx-container{max-width:100%;overflow-x:auto;overflow-y:hidden}
@media print{body{padding:0}nav{display:none}section+section{break-before:page}}
</style>"""
    body = f"<h1>{title}</h1><nav>{''.join(nav)}</nav>" + "".join(sections)
    page_html = document(title, body, math=math, language=language)
    return "\n\n".join(markdown), page_html.replace("</head>", style + "</head>", 1)
