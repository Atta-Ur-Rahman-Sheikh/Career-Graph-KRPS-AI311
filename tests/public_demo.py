"""Check public Worker behavior with a fresh Chrome profile. Live tests are opt-in."""
import argparse
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('url',nargs='?',default="http://127.0.0.1:5066")
p.add_argument('--live',action='store_true')
args=p.parse_args()
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel="chrome",headless=True)
    page=browser.new_page(viewport={'width':1366,'height':940})
    page.set_default_timeout(48000)
    errors=[]
    page.on("pageerror",lambda exc:errors.append(str(exc)))
    page.on("requestfailed",lambda r:print(r.url.split('?')[0],r.failure))
    page.on("console",lambda m:print(m.text[:180]) if m.type=='error' else None)
    page.goto(args.url)
    page.wait_for_selector(".ring")
    assert "3 of 8" in page.inner_text("#summary")
    page.fill("#search","Statistics")
    page.click("[data-add=Statistics]")
    page.wait_for_selector(".ring")
    page.click("[data-view=plan]")
    assert page.locator(".steps li").count()==5
    page.click("#reset")
    page.wait_for_selector(".ring")
    page.click('nav a[href="#queries"]')
    for preset,n in [("09-wikidata",5),("10-dbpedia",12)]:
        page.select_option("#preset",preset)
        for live in ([False,True] if args.live else [False]):
            page.set_checked('#offline',not live)
            page.click("#execute")
            page.wait_for_function("!document.getElementById('execute').disabled")
            print(preset,live,page.inner_text('#result')[:100],flush=True)
            if page.locator("#result tbody tr").count()!=n:errors.append(preset)
            if live and 'Live browser join' not in page.inner_text('#result'):errors.append("Missing live label")
    page.fill('#editor','ASK { ?s ?p ?o }')
    assert page.inner_text('#result')==''
    page.click('#execute')
    page.wait_for_function("document.getElementById('result').textContent==='true'")
    page.set_viewport_size({'width':375,'height':812})
    for link in ['match','graph','queries']:
        page.click('nav a[href="#'+link+'"]')
        page.wait_for_selector('#'+link)
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),link
    browser.close()
    assert not errors,errors
    print("Public browser checks passed")
