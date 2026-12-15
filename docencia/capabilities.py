"""Local diagnostics. No downloads, course inventory or global configuration changes."""
from __future__ import annotations

import importlib.util
import os
import platform
import shutil
import sys
import tempfile
from pathlib import Path

from . import render


def _probe_pdf():
    """Exercise the actual renderer on synthetic input, outside the course."""
    with tempfile.TemporaryDirectory(prefix="asistente-docente-") as directory:
        html = Path(directory) / "test.html"
        pdf = html.with_suffix(".pdf")
        html.write_text(render.document("PDF", r"<p>Ámbito \(x^2\)</p>", math=True), encoding="utf-8")
        ok, message = render.print_pdf(html, pdf)
        if not ok:
            raise RuntimeError(message)
        if not pdf.is_file() or not pdf.read_bytes().startswith(b"%PDF-"):
            raise ValueError("PDF inválido / Invalid PDF")


def diagnose(*, test_pdf=False):
    system = platform.system()
    report = {
        "system": system, "python": sys.version.split()[0],
        "python_supported": sys.version_info >= (3, 10),
        "mathjax": render.MATHJAX.is_file(), "chromium": False,
        "pdf_test": "not_requested", "errors": {},
    }
    if system == "Linux":
        try:
            report["distribution"] = platform.freedesktop_os_release().get("PRETTY_NAME")
        except OSError:
            report["distribution"] = None

    def probe(key, operation):
        try:
            operation()
            return True
        except Exception as exc:
            # One broken optional installation must not suppress the other checks.
            report["errors"][key] = f"{type(exc).__name__}: {str(exc)[:240]}"
            return False

    def markdown():
        from markdown_it import MarkdownIt
        MarkdownIt("commonmark").enable("table").enable("strikethrough").render("# Test")

    def excel():
        from openpyxl import load_workbook
        if not callable(load_workbook):
            raise ImportError("openpyxl.load_workbook")

    def playwright():
        from playwright.sync_api import sync_playwright
        with sync_playwright() as driver:
            executable = os.environ.get("ASISTENTE_DOCENTE_CHROMIUM") or driver.chromium.executable_path
            report["chromium"] = Path(executable).is_file() and os.access(executable, os.X_OK)

    for name, module, check in (("markdown", "markdown_it", markdown),
                                ("excel", "openpyxl", excel),
                                ("playwright", "playwright", playwright)):
        report[name] = importlib.util.find_spec(module) is not None and probe(name, check)

    # Discovery only. The host may have equivalent built-in readers.
    report["optional_commands_found"] = {
        command: shutil.which(command) is not None
        for command in ("pdftotext", "pdftoppm", "tesseract", "soffice", "libreoffice", "pandoc")
    }
    report["optional_modules_found"] = {
        module: importlib.util.find_spec(module) is not None
        for module in ("pypdf", "docx", "pptx", "PIL")
    }
    report["setup_modules_found"] = {
        module: importlib.util.find_spec(module) is not None
        for module in ("venv", "ensurepip", "pip")
    }
    report["basic_ready"] = all(report[k] for k in ("python_supported", "mathjax", "markdown"))
    report["pdf_ready"] = report["basic_ready"] and report["playwright"] and report["chromium"]
    if test_pdf:
        report["pdf_test"] = "missing_requirements"
        if report["pdf_ready"]:
            report["pdf_ready"] = probe("pdf", _probe_pdf)
            report["pdf_test"] = "passed" if report["pdf_ready"] else "failed"
    return report
