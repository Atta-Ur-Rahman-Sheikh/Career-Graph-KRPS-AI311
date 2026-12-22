"""Run against node deployment/preview.mjs with Chrome and Playwright installed."""
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(channel="chrome",headless=True)
 p=b.new_page(reduced_motion="reduce")
 p.set_default_timeout(7000)
 errors=[]
 p.on("pageerror",lambda e:errors.append(str(e)))
 p.goto("http://127.0.0.1:5066/")
 p.wait_for_selector(".ring")
 p.evaluate("document.fonts.ready")
 def check():
  assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"),(p.url,p.viewport_size)
 for w in [320,375,560,768,881,1000,1440]:
  p.set_viewport_size(dict(width=w,height=820))
  p.click('nav a[href="#match"]')
  for role in p.locator('#mobile-role option').evaluate_all("a=>a.map(b=>b.value)"):
   if w<=880:p.select_option("#mobile-role",role)
   else:p.click(f'[data-role="{role}"]')
   p.wait_for_selector(f'[data-role="{role}"].on',state="attached")
   check()
   p.click('[data-view="jobs"]')
   p.locator('details summary').first.click()
   check()
   p.click('[data-view="plan"]')
   check()
  p.click('nav a[href="#graph"]')
  for id in p.locator("#route option").evaluate_all("e=>e.map(o=>o.value)"):
   p.select_option("#route",id)
   check()
   clipped=p.locator(".node").evaluate_all("""nodes=>nodes.filter(n=>{let r=n.querySelector("rect").getBoundingClientRect(),t=n.querySelector("text").getBoundingClientRect();return t.left<r.left || t.right>r.right || t.bottom>r.bottom || t.top<r.top}).map(n=>n.textContent)""")
   if clipped:errors.append([w,id,clipped])
  p.click('nav a[href="#queries"]')
  for preset in ['05-evidence','09-wikidata','10-dbpedia']:
   p.select_option("#preset",preset);p.click("#execute");p.wait_for_selector('#result tbody tr');check()
  print(w,'passed',flush=True)
 p.click('nav a[href="#match"]')
 p.click('#reset')
 p.fill('#search','Statistics');p.keyboard.press('ArrowDown');p.keyboard.press('Enter')
 p.wait_for_selector('[data-remove="Statistics"]')
 p.click('[data-remove="Statistics"]')
 p.wait_for_selector('[data-view="plan"][data-count="6"]')
 p.click('[data-add="MachineLearning"]');p.wait_for_function("document.querySelector('.ring').innerText==='50%'")
 p.click('.row [data-remove="MachineLearning"]')
 p.wait_for_function("document.querySelector('.ring').innerText==='38%'")
 p.click('[data-evidence="PythonProgramming"]')
 assert p.input_value("#filter")=="PythonProgramming"
 p.click('#about');p.keyboard.press("Escape");assert not p.locator('dialog').is_visible()
 b.close()
 print('Errors',errors[:6])
 assert not errors