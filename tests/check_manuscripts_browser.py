"""Offline browser test with synthetic fixtures and simulated agent replies."""
import os
from pathlib import Path
import sys
import tempfile
import threading

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from docencia.manuscripts import Review, server
from examples.manuscritos.demo import create

with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
    browser = pw.chromium.launch(executable_path=os.getenv("ASISTENTE_DOCENTE_CHROMIUM"))
    for lang, width in [("es", 1280), ("en", 390)]:
        root = Path(tmp)/lang
        create(root, lang)
        review = Review(root)
        http, url = server(review)
        threading.Thread(target=http.serve_forever, daemon=True).start()
        page = browser.new_page(viewport=dict(width=width, height=920))
        page.set_default_timeout(6000)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        try:
            page.goto(url)
            page.wait_for_function("['crop','context'].every(id=>document.getElementById(id).naturalWidth>0)")
            assert page.locator("#text").inner_text() == "7"
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            if len(sys.argv)>1:
                page.screenshot(path=str(Path(sys.argv[1])/f"{lang}.png"), full_page=True)
            page.click("#crop")
            page.click("#more")
            page.click("#back")
            page.locator("#choices button").last.click()
            assert page.input_value("#literal") == "1"
            for n in (1, 2):
                page.fill("#hint", f"pista {n}")
                page.click("#interpret")
                page.wait_for_selector(".pending")
                request = review.pending()
                assert request["current"]["rounds"][-1]["hint"] == f"pista {n}"
                review.change(dict(id="a", revision=request["revision"], options=["7"],
                                   reason="Barra transversal"), agent=True)
                page.wait_for_function("n=>document.querySelectorAll('#rounds button').length===n", arg=n)
                assert page.input_value("#literal") == "1"
            page.locator("#rounds button").last.click()
            page.click("#defer")
            page.wait_for_function("()=>document.getElementById('text').textContent==='1'")
            page.reload()
            page.click("#illegible")
            page.wait_for_function("()=>document.getElementById('text').textContent==='7'")
            page.fill("#literal", "7²")
            page.click("#accept")
            page.wait_for_selector("#finish")
            preview = browser.new_page(viewport=dict(width=width, height=920))
            preview.goto(url + "document")
            preview.wait_for_selector("mjx-container svg", timeout=10000)
            assert preview.locator("mjx-container").count() == 3
            assert not preview.locator("[data-mjx-error]").count()
            assert preview.locator("table tr").count() == 3
            assert preview.locator("figure img").evaluate("img=>img.naturalWidth") > 0
            preview.close()
            page.click("#finish")
            page.wait_for_function("()=>document.getElementById('finish').hidden")
            assert review.state()["closed"] and not errors, errors
            print(lang, width, "OK")
        finally:
            page.close()
            http.shutdown()
            http.server_close()
    browser.close()
