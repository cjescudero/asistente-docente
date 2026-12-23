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
                   criteria=[dict(id="A",label="Explain <optics> & focus",max=8,score=n+3,reason="Measured",evidence="Figure 2")])
              for n in range(3)]
        title=key
        if key.startswith("exams/"):
            title="Lab defense"
            for row in rows:
                row["criteria"]=[dict(id="2b."+code,section="2b",label="Evidence "+code,
                                      max=4,score=row["score"]/2) for code in ("D1","C1")]
        path.write_text(json.dumps(dict(rows=rows,executive="Group analysis",title=title)),encoding='utf-8')
    preparar(root,"en")
    ctx=browser.new_context(offline=True)
    p=ctx.new_page()
    p.set_default_timeout(4000)
    p.goto(course.home.as_uri())
    p.locator(".card").first.click()
    assert "Reading the criteria" in p.inner_text(".rubric-key")
    header=p.locator("#matrix [data-rubric]").first
    header.hover()
    assert "Explain <optics> & focus" in p.inner_text("#rubric-tip")
    p.keyboard.press("Escape")
    assert not p.locator("#rubric-tip").count()
    header.click()
    assert "↑" in header.inner_text()
    p.locator("#filter").fill("S1")
    p.locator(".cell").first.click()
    assert "Balance 1" in p.inner_text("main")
    assert "S1" in p.inner_text("#identity") and "4 / 8" in p.inner_text("#identity")
    assert "Example" not in p.inner_text("#identity")
    p.locator("#student").focus()
    p.keyboard.press("Tab")
    assert p.locator("article [data-rubric]:focus").count()==1
    assert "Maximum 8" in p.inner_text("#rubric-tip")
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
    p.locator(".cell").first.click()
    assert "Example 1" in p.inner_text("#identity")
    p.locator("[data-go=next]").click()
    assert "Example 2" in p.inner_text("#identity") and "5 / 8" in p.inner_text("#identity")
    p.locator("#names").click()
    assert "Example" not in p.inner_text("#identity")
    assert p.evaluate("document.documentElement.scrollWidth <= 390")
    p.goto(course.home.as_uri())
    for bars in p.locator(".hist .bars").all():
        assert sum(int(x or 0) for x in bars.locator("span").all_inner_texts()) == 3
    assert p.locator(".hist").count() == 2
    p.locator(".card",has_text="Lab defense").click()
    assert "Mastery and completion" in p.inner_text(".rubric-key")
    assert "Current competence" in p.inner_text(".rubric-key")
    p.set_viewport_size(dict(width=1100,height=820))
    p.locator("#matrix [data-rubric]").last.hover()
    assert "2b.C1 · Evidence C1" in p.inner_text("#rubric-tip")
    ctx.close()


if __name__=="__main__":
    with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
        browser=pw.chromium.launch()
        check(browser, Path(tmp)/"Curso de óptica")
        browser.close()
    print("Portal OK")
