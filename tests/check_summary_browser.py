"""Private batch viewer on synthetic data, offline apart from loopback."""
import json
import math
import os
from pathlib import Path
import statistics
import sys
import tempfile
import threading

from playwright.sync_api import sync_playwright

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from examples.resumen import fixture
from examples.evidencias import create, write
from docencia.evidence_links import bind
from scripts.resumen import Batch, server


def check(browser, root, lang, width):
    batch = fixture()
    first = next(iter(batch["indicators"].values()))
    first["rows"]["B"]["interpretation"] = dict(prompt="Calcula el caudal.",
        reading="mL/s = 0,001 L/s", decision="essential")
    path = root/"batch.json"
    path.write_text(json.dumps(batch))
    original = path.read_bytes()
    roster = None
    if lang=="es":
        roster=root/"mapping.json"
        roster.write_text(json.dumps(dict(basis=batch["basis"],verified=True,official=True,
            names={key:"Ficticio "+key for key in batch["codes"]})))
    http,url=server(Batch(path,lang,roster))
    threading.Thread(target=http.serve_forever,daemon=True).start()
    page=browser.new_page(viewport=dict(width=width,height=944))
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.set_default_timeout(5000)
    try:
        assert page.goto(url).ok
        assert "Ficticio" not in page.content()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        def stat(key):
            return float(page.inner_text(f'[data-stat="{key}"]').replace(",",".").replace("%","").strip())
        scores=[2,8,0]
        for key,expected in dict(n=3,mean=10/3,median=2,min=0,max=8,
            sd=statistics.pstdev(scores),percent=100/3,half=100/3).items():
            assert math.isclose(stat(key),expected,abs_tol=.0001), key
        if len(sys.argv)>1:
            page.screenshot(path=str(Path(sys.argv[1])/f"summary-{lang}.png"),full_page=True)
        page.click('[data-sort="total"]')
        assert page.locator("tbody tr").first.get_attribute("data-id")=="E003"
        page.click('[data-sort="total"]')
        assert page.locator("tbody tr").last.get_attribute("data-id")=="E004"
        page.click('[data-bin="4"]')
        assert stat("n")==1 and stat("mean")==8
        page.click("#clear")
        for _ in range(3):
            page.locator("#comparison button").first.click()
            assert stat("n")==4
        assert stat("max")==3
        page.locator('tr[data-id="E001"] button').last.click()
        page.wait_for_selector("#items article")
        assert "Ajuste ficticio" in page.inner_text("#items")
        page.click("#back")
        assert stat("n")==4
        page.locator('tr[data-id="E002"] button').last.click()
        page.wait_for_selector("#items article")
        assert "mL/s = 0,001 L/s" in page.inner_text("#items")
        assert ("Esencial acreditado" if lang=="es" else "Essential requirements met") in page.inner_text("#items")
        page.click("#back")
        page.click("#up")
        if roster:
            page.click("#names")
            page.wait_for_selector(".identity")
            assert "Ficticio" in page.inner_text("tbody")
            page.click("#names")
            assert "Ficticio" not in page.content()
            page.click("#names")
            page.wait_for_selector(".identity")
            page.evaluate("window.dispatchEvent(new Event('pagehide'))")
            assert "Ficticio" not in page.content()
        else:
            assert page.locator("#names").count()==0
        page.locator('tr[data-id="E003"] button').first.click()
        page.wait_for_selector("#items article")
        assert ("Blanco comprobado" if lang=="es" else "Verified blank") in page.inner_text("#items")
        page.click("#back")
        page.click("#review")
        page.click('a[href="./"]')
        assert stat("n")==3 and "Ficticio" not in page.content()
        assert not errors and path.read_bytes()==original, errors
        print(lang,width,"OK")
    finally:
        page.close()
        http.shutdown()
        http.server_close()


def linked(browser, root):
    data=create(root)
    file=root/"matrix.json"
    bind(data,file)
    write(file,data)
    http,url=server(Batch(file))
    threading.Thread(target=http.serve_forever,daemon=True).start()
    page=browser.new_page()
    page.set_default_timeout(5000)
    try:
        page.goto(url)
        page.locator('tr[data-id="E002"] button').first.click()
        page.wait_for_selector("#items article")
        assert "Complementaria" in page.inner_text("#items")
        page.click("#back")
        page.click("#review")
        assert "Complementaria" in page.inner_text("body")
        (root/"doc-B.json").unlink()
        page.evaluate("window.dispatchEvent(new Event('focus'))")
        page.wait_for_function("document.body.innerText.includes('Revisa fuentes')")
        page.goto(url)
        assert page.inner_text('[data-stat="n"]')=="2"
        assert "Pendiente" in page.inner_text('tr[data-id="E002"]')
        assert "6000 / 3" not in page.content()
        page.locator('tr[data-id="E002"] button').first.click()
        page.wait_for_selector("#items article")
        assert "Revalidar" in page.inner_text("#items")
    finally:
        page.close()
        http.shutdown()
        http.server_close()


with sync_playwright() as pw,tempfile.TemporaryDirectory() as tmp:
    browser=pw.chromium.launch(executable_path=os.getenv("ASISTENTE_DOCENTE_CHROMIUM"))
    for lang,width in [("es",1280),("en",390)]:
        check(browser,Path(tmp),lang,width)
    linked(browser, Path(tmp)/"linked")
    browser.close()
