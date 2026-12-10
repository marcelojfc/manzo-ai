from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
root=Path(sys.argv[1]).resolve()
with sync_playwright() as pw:
 browser=pw.chromium.launch()
 for lang in ("it","en","es"):
  for n in range(1,5):
   page=browser.new_page(viewport={"width":390,"height":900})
   folder=root if lang=="it" else root/lang
   page.goto((folder/f"unita{n:02}"/"index.html").as_uri())
   assert page.locator("html").get_attribute("lang")==lang
   assert page.locator("main").count()==1
   assert page.locator("h1").count()==1
   page.keyboard.press("Tab")
   assert page.evaluate("document.activeElement.matches('.ps-skip')"),(lang,n,"skip focus")
   page.keyboard.press("Enter")
   assert page.evaluate("location.hash")=="#main"
   missing=page.locator("input:not([type=hidden]),select,textarea").evaluate_all("""els=>els.filter(e=>!(e.getAttribute('aria-label')||e.getAttribute('aria-labelledby')||[...e.labels||[]].some(l=>l.textContent.trim()))).map(e=>e.id||e.outerHTML)""")
   assert not missing,(lang,n,missing)
   assert page.locator("svg[role=img][aria-label]").count()==4
   cells=page.locator("#crossword input[data-letter]");cell=cells.first
   cell.fill("Z" if cell.get_attribute("data-letter")!="Z" else "X")
   page.locator("#checkcross").click();assert cell.get_attribute("aria-invalid")=="true"
   cell.fill(cell.get_attribute("data-letter"));page.locator("#checkcross").click();assert cell.get_attribute("aria-invalid")=="false"
   page.locator("#resetcross").click();assert cell.get_attribute("aria-invalid") is None
   page.close()
   print("PASS targeted accessibility",lang,n)
 browser.close()
