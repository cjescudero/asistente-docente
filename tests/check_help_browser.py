"""Exercise the offline teaching guide in Chromium. Pass --screenshots DIR to keep previews."""
from __future__ import annotations

import argparse
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

GUIDE = Path(__file__).resolve().parents[1] / "docs/ayuda-visual.html"
ROUTES = ["curso", "mapa", "cambios", "actividad", "entregas",
          "banco", "campus", "aula", "comentarios", "apoyos"]


def check(directory=None):
    if directory:
        directory.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("ASISTENTE_DOCENTE_CHROMIUM"))
        page = browser.new_page(offline=True)
        page.set_default_timeout(4000)
        errors, requests = [], []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("request", lambda request: requests.append(request.url))
        page.goto(GUIDE.as_uri())
        assert page.locator("#routes a").count() == len(ROUTES), errors
        for width in (1340, 900, 390, 320):
            page.set_viewport_size({"width": width, "height": 900})
            for lang in ("es", "en"):
                page.locator("#" + lang).click()
                for key in ROUTES:
                    if width > 860:
                        page.locator(f'#routes a[href="#{key}"]').click()
                    else:
                        page.locator("#topics").select_option(key)
                    page.wait_for_function(
                        "key => document.querySelector('#routes [aria-current]').hash === '#' + key", arg=key)
                    assert page.locator(".step").count() == 3 and page.locator(".outcome").count() == 2
                    assert page.locator("#request").inner_text() and page.locator("#gate").inner_text()
                    if key in ("entregas", "campus", "comentarios"):
                        for i in range(5):
                            page.locator("#lms").select_option(str(i))
                            name = page.locator("#lms option:checked").inner_text()
                            assert name in page.locator("#campusTip").inner_text()
                            assert "{LMS}" not in page.locator("#request").inner_text()
                            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (lang, key, width, i)
                        page.locator("#lms").select_option("1")
                    else:
                        assert not page.locator("#campusTip").is_visible()
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (lang, key, width)
                    if directory and width in (1340, 390) and key in ("curso", "campus"):
                        page.screenshot(path=str(directory / f"{key}-{lang}-{width}.png"), full_page=True)
                    if directory and width == 1340 and key == "campus" and lang == "es":
                        page.pdf(path=str(directory / "campus.pdf"), format="A4", print_background=True)
        page.locator("#copy").click()
        page.wait_for_function("() => document.querySelector('#copyLabel').textContent !== 'Copy'")
        page.locator("#next").click()
        page.wait_for_function("() => location.hash === '#curso'")
        assert not errors, errors
        assert all(url.startswith("file:") for url in requests), requests
        browser.close()
        print("OK: 10 workflows, 2 languages, 4 viewport widths, 5 LMS choices, navigation, copy and offline use.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screenshots", type=Path)
    check(parser.parse_args().screenshots)
