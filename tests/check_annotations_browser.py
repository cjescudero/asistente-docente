"""Offline smoke test on anonymous, synthetic pages only."""
import json
import os
from pathlib import Path
import sys
import tempfile
import threading

from playwright.sync_api import sync_playwright
from pypdf import PdfReader

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from docencia.annotations import Exam, export, server
from examples.anotaciones.demo import create


def check(root, lang, width):
    create(root, lang, dense=True)
    exam = Exam(root)
    original = (root/"p2.png").read_bytes()
    evaluation = (root/"evaluation.json").read_bytes()
    exam.state(confirm=exam.state(draft=True)["token"])
    http, url = server(exam)
    threading.Thread(target=http.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=os.getenv("ASISTENTE_DOCENTE_CHROMIUM"))
            page = browser.new_page(viewport=dict(width=width,height=920))
            page.set_default_timeout(6000)
            errors = []
            page.on("pageerror",lambda e: errors.append(str(e)))
            page.goto(url)
            page.wait_for_selector(".mark")
            assert "PRIVATE" not in page.content()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            page.click("#original")
            assert not page.is_visible("#marks")
            page.click("#annotated")
            page.click("#zoomIn")
            assert page.inner_text("#zoom")=="125%"
            page.click("#zoom")
            page.click("#next")
            page.click('.mark[data-id="2"]')
            assert "DETAIL" in page.inner_text("#comment")
            page.select_option("#criterion","1")
            assert page.input_value("#page")=="0"
            page.fill("#note","Exacto" if lang=="es" else "Exactly")
            with page.expect_response(url+"note") as event:
                page.click("#save")
            assert event.value.ok
            page.reload()
            assert page.input_value("#note").startswith("Exact")
            assert not errors, errors
            if len(sys.argv)>1:
                page.screenshot(path=str(Path(sys.argv[1])/f"{lang}.png"),full_page=True)
            browser.close()
    finally:
        http.shutdown()
        http.server_close()
    target=root/"review.pdf"
    export(exam,target)
    pages=PdfReader(target).pages
    text=" ".join(p.extract_text() for p in pages)
    assert len(pages)>3 and "Exact" in text and "PRIVATE" not in text and "DETAIL" not in text
    assert "5 / 8" in text and "? / 10" in text and "0 / 4" in text, text
    assert all(f"II.{i} " in text for i in range(1,21)), text
    assert original==(root/"p2.png").read_bytes() and evaluation==(root/"evaluation.json").read_bytes()
    if len(sys.argv)>1:
        (Path(sys.argv[1])/f"{lang}.pdf").write_bytes(target.read_bytes())
    saved = target.read_bytes()
    record = json.loads(evaluation)
    record["indicators"]["I"]["rows"]["X"]["adjustment"]["score"] = 1
    record["indicators"]["P"]["rows"]["X"].update(status="evidence",score=0)
    record["approved"]["X"] = True
    (root/"evaluation.json").write_text(json.dumps(record),encoding="utf-8")
    plan = json.loads((root/"annotations.json").read_bytes())
    plan["exercises"][0]["marks"][0].update(note="Revisar / Check",comment="DETAIL")
    plan["exercises"][1]["marks"][0].update(mode="omission",note="Anexo / Appendix")
    (root/"annotations.json").write_text(json.dumps(plan),encoding="utf-8")
    revised = root/"revised.pdf"
    try:
        export(exam,revised)
    except ValueError:
        assert not revised.exists()
    else:
        raise AssertionError("Stale revision")
    exam.state(confirm=exam.state(draft=True)["token"])
    export(exam,revised)
    new_text = PdfReader(revised).pages[0].extract_text()
    assert "3 / 10" in new_text and "3 / 8" in new_text and "Exact" not in new_text, new_text
    assert ("Aprobado" if lang=="es" else "Approved") in new_text
    assert target.read_bytes()==saved
    print(lang,width,len(pages),"OK")


with tempfile.TemporaryDirectory() as folder:
    for language, size in [("es",1280),("en",390)]:
        check(Path(folder)/language,language,size)
