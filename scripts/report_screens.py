"""Capture the actual user interface and verify the proof points in the paper."""
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from server import make_server

OUT = ROOT / "docs/ieee"
FIG = ROOT / "docs/figures"
with make_server(0) as server, sync_playwright() as pw:
    Thread(target=server.serve_forever, daemon=True).start()
    browser = pw.chromium.launch(channel="chrome", headless=True, args=["--disable-lcd-text"])
    try:
        page = browser.new_page(viewport={"width": 1340, "height": 1030},
                                device_scale_factor=2, reduced_motion="reduce")
        page.set_default_timeout(10000)
        page.goto("http://127.0.0.1:" + str(server.server_port))
        page.wait_for_selector(".ring")
        page.evaluate("document.fonts.ready")
        assert "3 of 8" in page.inner_text("#summary")
        page.mouse.move(2,2)
        page.screenshot(path=FIG/"match.png")
        page.click('[data-view="jobs"]')
        page.locator("details", has_text="PK024").locator("summary").click()
        assert "Option" in page.inner_text("#details")
        page.mouse.move(1,1)
        page.locator("article").screenshot(path=FIG/"evidence.png")
        page.click('[data-view="plan"]')
        page.mouse.move(1,1)
        assert page.locator(".steps li").count()==6
        page.locator("article").screenshot(path=FIG/"roadmap.png")
        page.click('[data-graph="ModelEvaluation"]')
        page.wait_for_selector("#diagram svg")
        page.mouse.move(1,1)
        page.locator("#diagram").screenshot(path=OUT/"dependencies.png")
        page.locator("#graph").screenshot(path=FIG/"graph.png")
        page.select_option("#route","NextJS")
        page.locator("#diagram").screenshot(path=FIG/"frontend-graph.png")
        page.set_viewport_size({'width':1340,'height':1600})
        page.click('nav a[href="#queries"]')
        for query, rows, fn in [("05-evidence",7,"query"),("09-wikidata",5,"federation"),("10-dbpedia",12,"dbpedia")]:
            page.select_option("#preset",query)
            page.click("#execute")
            page.wait_for_selector("#result tbody tr")
            assert page.locator("#result tbody tr").count()==rows
            page.mouse.move(1,1)
            page.evaluate("window.scrollTo(0,0)")
            if query=="09-wikidata":
                page.locator("#result").screenshot(path=OUT/"wikidata.png")
            # Scroll the editor like a presenter and keep every captured table row intact.
            if query.startswith(("09","10")):
                page.locator("#editor").evaluate("el=>el.scrollTop=el.scrollHeight")
            page.evaluate("window.scrollTo(0,0)")
            page.wait_for_timeout(220)
            if rows==12:
                last=page.locator("#result tbody tr").nth(8).bounding_box()
                page.screenshot(path=FIG/(fn+".png"),clip={"x":0,"y":0,"width":1340,"height":last["y"]+last["height"]})
                page.locator("#result .scroll").evaluate("el=>el.scrollTop=el.scrollHeight")
                tenth=page.locator("#result tbody tr").nth(9).bounding_box()
                end=page.locator("#result tbody tr").last.bounding_box()
                page.screenshot(path=FIG/"dbpedia-end.png",clip={**tenth, "height":end["y"]+end["height"]-tenth["y"]})
            else:
                bottom=page.locator("footer").bounding_box()
                page.screenshot(path=FIG/(fn+".png"),clip={"x":0,"y":0,"width":1340,"height":bottom["y"]+bottom["height"]})
        page.set_viewport_size({"width":390,"height":850})
        page.click('nav a[href="#match"]')
        page.click('#reset')
        page.wait_for_selector('[data-evidence="PythonProgramming"]')
        page.screenshot(path=FIG/"mobile-match.png",full_page=True)
        page.click('nav a[href="#graph"]')
        page.select_option("#route","ModelEvaluation")
        page.screenshot(path=FIG/"mobile-graph.png",full_page=True)
        for path in [*OUT.glob("*.png"),*FIG.glob("*.png")]:
            print(path.name,path.stat().st_size)
    finally:
        browser.close()
        server.shutdown()
