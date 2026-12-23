"""Offline desktop and compact navigation with fictional records only."""
import json
from pathlib import Path
import sys
import tempfile
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.portal import Course, preparar


def check(browser,root):
    for category in ("labs","exams"):
        (root/"04-assessments"/category/"grading"/"optics").mkdir(parents=True)
    course=Course(root)
    for key in course.folders:
        path=course.jsonpath(key)
        path.parent.mkdir(parents=True)
        rows=[dict(code=f"S{n}",person=f"verified-{n}",name=f"Example {n}",shareable=True,
                   max=8,score=n+3,feedback=f"Feedback {n}",executive=f"Balance {n}",
                   criteria=[dict(id="A",max=8,score=n+3,reason="Measured",evidence="Figure 2")])
              for n in range(3)]
        path.write_text(json.dumps(dict(rows=rows,executive="Group analysis",title=key)),encoding='utf-8')
    preparar(root,"en")
    ctx=browser.new_context(offline=True)
    p=ctx.new_page()
    p.set_default_timeout(4000)
    p.goto(course.home.as_uri())
    p.locator(".card").first.click()
    p.locator("#filter").fill("S1")
    p.locator(".cell").first.click()
    assert "Balance 1" in p.inner_text("main")
    with ctx.expect_page() as tab:
        p.locator("[data-go=review]").click()
    q=tab.value
    q.wait_for_selector("article")
    for value in ("Example 1","Group analysis","Feedback 2","verified-1"):
        assert value not in q.content()
    q.locator("[data-go=home]").click()
    assert q.locator("article").count()==2
    with q.expect_download() as job:
        q.locator("[data-go=pdf]").click()
    assert job.value.path().read_bytes().startswith(b"%PDF-")
    q.close()
    p.locator("[data-go=back]").click()
    assert p.locator("#filter").input_value()=="S1"
    p.set_viewport_size(dict(width=390,height=844))
    p.locator("#names").click()
    p.wait_for_selector("#names[aria-pressed=true]")
    assert "Example 1" in p.inner_text("#matrix")
    assert p.evaluate("document.documentElement.scrollWidth <= 390")
    ctx.close()


if __name__=="__main__":
    with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
        browser=pw.chromium.launch()
        check(browser, Path(tmp)/"Curso de óptica")
        browser.close()
    print("Portal OK")
