"""Optional visual smoke test, requires Playwright installed; no network."""
import importlib.util,json,tempfile,os
from pathlib import Path
from playwright.sync_api import sync_playwright
base=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("center",base/"scripts/center.py"); c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
fixture=c.load(base/"tests/fixture.json")
with tempfile.TemporaryDirectory() as temp, sync_playwright() as p:
  b=p.chromium.launch(headless=True,executable_path=os.environ.get("CHROMIUM_PATH") or None,args=["--no-sandbox"])
  f=Path(temp)/"view.html"
  checks=0
  for locale in ("pt-BR","en","es"):
    fixture["locale"]=locale;f.write_text(c.render(fixture))
    for width in (320,390,768):
      for scheme in ("light","dark"):
        page=b.new_page(viewport={"width":width,"height":900},color_scheme=scheme);errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(f.as_uri());page.wait_for_selector(".module-button")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"),(locale,width,"home overflow")
        page.locator(".tree-branch").first.click();assert page.locator(".tree-branch[open]").count()==1
        # All modules render and are horizontally bounded.
        for i in range(1,len(fixture["modules"])+1):
          page.locator(".module-button").nth(i).click()
          assert page.locator(".module-heading").count()==1
          assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"),(locale,width,i)
        page.locator(".module-button").nth(2).click()
        assert page.locator(".lane .task").count()==4
        page.locator(".filters input").fill("navegação");assert page.locator(".lane .task").count()==1
        page.locator(".lane .task summary").click();assert page.locator(".lane .task[open]").count()==1
        assert not errors,errors
        checks+=1;page.close()
  b.close();print(f"{checks} locale/viewport/theme combinations passed")
