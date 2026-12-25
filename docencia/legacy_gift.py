"""Opt-in reader for archived, line-oriented [html] source banks.

Only protect identifiable HTML/code/math literals. Delegate grading syntax and
validation to the current GIFT parser. Never convert or write a source file.
"""
from __future__ import annotations

import re
from html.parser import HTMLParser

from .gift import GiftError, _decode, _positions, escape_gift, parse_gift
from .render import SafeHTML


class _Passive(HTMLParser):
    def handle_starttag(self, tag, attrs):
        if tag in SafeHTML.DROP | {"img", "link", "meta", "base", "form", "video", "audio"}:
            raise GiftError("Unsafe HTML / HTML inseguro")
        for key, value in attrs:
            if key.startswith("on") or key in {"href", "src", "srcdoc", "srcset", "action", "formaction"}:
                raise GiftError("Active HTML attribute / Atributo HTML activo")
            if key == "style" and re.search(r"url\s*\(|expression\s*\(|@import", value or "", re.I):
                raise GiftError("External style / Estilo externo")


_CODE = re.compile(r"<(/?)(pre|code)\b[^>]*>|&lt;(/?)(pre|code)&gt;", re.I)
_MATH = re.compile(r"(?:&(?:amp;)?|\\)(?:bar|overline|hat|text|mathrm|sqrt)\{[^{}\n=~#]+\}"
                   r"|\\frac\{[^{}\n=~#]+\}\{[^{}\n=~#]+\}")
_HTML = re.compile(r"^::[^\n]+?::\s*\[html\]", re.I)
_SUP = re.compile(r"(?:<|&lt;)(?:sup|sub)(?:>|&gt;)", re.I)
_BOUNDARY = re.compile(r"(?m)^[ \t]*(?=::|\$CATEGORY:)")


def _literal(match):
    return escape_gift(_decode(match.group()))


def _protect_code(text):
    """Make literal code opaque to GIFT syntax. Permit nested pre/code."""
    output = []
    pos = 0
    stack = []
    for tag in _CODE.finditer(text):
        closing = bool(tag.group(1) or tag.group(3))
        name = (tag.group(2) or tag.group(4)).lower()
        if not closing:
            if not stack:
                start = tag.start()
            stack.append(name)
        elif not stack or stack.pop() != name:
            raise GiftError("Unbalanced code / Bloque de código descompensado")
        elif not stack:
            output.extend([text[pos:start], escape_gift(_decode(text[start:tag.end()]))])
            pos = tag.end()
    if stack:
        raise GiftError("Unclosed code / Bloque de código sin cierre")
    return "".join(output) + text[pos:]


def _protect_html(block):
    header = _HTML.match(block)
    if not header:
        return block
    body = _MATH.sub(_literal, block[header.end():])
    braces = _positions(body, "{")
    if len(braces) != 1:
        return header.group() + body  # strict parser rejects nested blocks
    prompt = body[:braces[0] + 1]
    choices = body[len(prompt):]
    if not choices.lstrip().startswith(("=", "~")) or not choices.lstrip(" \t").startswith("\n"):
        return header.group() + body  # ordinary compact, numeric or true/false
    lines = []
    for line in choices.split("\n"):
        stripped = line.lstrip()
        if stripped.startswith(("=", "~")):
            # One marker per line. Only protect an equality whose right-hand
            # operand carries the formatted superscript or subscript.
            answer = stripped[1:]
            equals = _positions(answer, "=")
            if _positions(answer, "~"):
                raise GiftError("Mixed inline markers / Marcadores mezclados")
            if equals:
                at = equals[0]
                if (len(equals) != 1 or not _SUP.search(answer)
                        or not re.search(r"[\w)]\s*$", answer[:at])
                        or not re.match(r"\s*[\w.()+-]+\s*(?:<|&lt;)su[pb](?:>|&gt;)",
                                        answer[at+1:], re.I)):
                    raise GiftError("Ambiguous option / Opción ambigua")
                line = stripped[0] + answer[:at] + "\\=" + answer[at+1:]
        lines.append(line)
    return header.group() + prompt + "\n".join(lines)


def parse_legacy_gift(text: str, *, language=None):
    """Parse archived sources, enforcing globally unique IDs across categories."""
    text = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    if "\x00" in text:
        raise GiftError("NUL")
    passive = _Passive()
    passive.feed(_decode(text))
    passive.close()
    if not re.search(r"\[html\]", text, re.I):
        return parse_gift(text, language=language)
    # Parsing records separately avoids repeatedly scanning large banks.
    questions = []
    seen = set()
    category = ""
    for record in _BOUNDARY.split(text):
        record = record.strip()
        if not record:
            continue
        if record.startswith("$CATEGORY:"):
            parse_gift(record, language=language)
            category = record.split("\n", 1)[0] + "\n"
            continue
        if _HTML.match(record):
            record = _protect_html(_protect_code(record))
        for question in parse_gift(category + record, language=language):
            if question["id"] in seen:
                raise GiftError(f"Duplicate ID / Identificador duplicado: {question['id']!r}")
            seen.add(question["id"])
            questions.append(question)
    return questions


def validate_location(path, *, language=None):
    """Allow explicit read-only checks in private assessments without selecting them as sources."""
    from pathlib import Path
    from .project import find_project, load_project
    from .banks import validate_course_bank_files
    from .spaces import resolve_space, under
    path = Path(path).expanduser().absolute()
    root = find_project(path)
    if root:
        cfg = load_project(root)
        for parent in path.parents:
            if parent.resolve() == root:
                relative = path.relative_to(parent).as_posix()
                if any(under(relative, area) for area in cfg.get("spaces", {}).get("submissions", [])):
                    resolve_space(root, "submissions", relative, config=cfg)
                    if path.suffix.lower() not in (".gift", ".txt") or path.stat().st_nlink != 1:
                        raise ValueError("Private GIFT only / Solo GIFT privado")
                    return
                break
    validate_course_bank_files(path, language=language)
