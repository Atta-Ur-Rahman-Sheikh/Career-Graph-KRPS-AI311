"""Record real external browser joins. This script never substitutes saved data."""
from pathlib import Path
from playwright.sync_api import sync_playwright

out = Path(__file__).resolve().parents[1] / "docs/figures"
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome", headless=True, args=["--disable-lcd-text"])
    page = browser.new_page(viewport={"width":1350,"height":1320}, device_scale_factor=2, reduced_motion="reduce")
    page.goto("https://careergraph-pakistan.atta-dev.workers.dev/#queries")
    page.wait_for_selector("#preset")
    page.evaluate("document.fonts.ready")
    for name, count in [("09-wikidata", 5), ("10-dbpedia", 12)]:
        page.select_option("#preset", name)
        page.uncheck("#offline")
        page.click("#execute")
        page.wait_for_function("!document.querySelector('#execute').disabled", timeout=45000)
        assert 'Live browser join' in page.inner_text("#result"), page.inner_text("#result")[:150]
        assert page.locator("#result tbody tr").count() == count
        page.mouse.move(3,3)
        rect=page.locator("#result").bounding_box()
        if count == 12:
            last=page.locator("#result tbody tr").nth(8).bounding_box()
            rect["height"]=last["y"]+last["height"]-rect["y"]
        page.screenshot(path=out/("live-"+name+".png"),clip=rect)
        print(name,count)
    browser.close()