"""Optional end-to-end check (capture with scripts/report_screens.py) against a running local server."""
import os
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page(viewport={"width": 1366, "height": 965})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.set_default_timeout(8000)
    page.goto(os.getenv("CAREERGRAPH_URL","http://127.0.0.1:5050"))
    page.wait_for_selector(".ring")
    assert "3 of 8" in page.inner_text("#summary")

    page.click('[data-view="jobs"]')
    page.locator("details", has_text="PK024").locator("summary").click()
    assert "Option" in page.inner_text("#details")
    page.click('[data-view="plan"]')
    assert len(page.query_selector_all(".steps li")) == 6
    page.click('[data-graph="ModelEvaluation"]')
    page.wait_for_selector("#diagram svg")
    page.click('nav a[href="#match"]')
    page.fill("#search", "Statistics")
    page.click('[data-add="Statistics"]')
    page.wait_for_function("document.querySelectorAll('.steps li').length===5")
    page.click("#clear")
    page.wait_for_function("document.querySelector('.ring')?.innerText==='0%'")
    page.click('[data-role="DataAnalyst"]')
    page.wait_for_selector('[data-role="DataAnalyst"].on')
    page.click("#reset")
    page.click('nav a[href="#queries"]')
    page.click("#execute")
    page.wait_for_selector("#result tbody tr")
    assert len(page.query_selector_all("#result tbody tr")) == 7
    page.select_option("#preset","09-wikidata")
    page.click("#execute")
    page.wait_for_selector("#result tbody tr")
    assert len(page.query_selector_all("#result tbody tr")) == 5
    page.set_viewport_size({"width":390,"height":844})
    for link in ["match","graph","queries"]:
        page.click('nav a[href="#'+link+'"]')
        page.wait_for_selector("#"+link)
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), link
    assert not errors, errors
    print("Browser checks passed at desktop and phone width")
    browser.close()
