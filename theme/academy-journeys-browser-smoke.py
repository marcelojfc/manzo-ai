#!/usr/bin/env python3
"""Chromium QA for MANZO AI Academy's three guided routes (IT/EN/ES)."""
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE="http://127.0.0.1:8765/manzo-ai"
LANG={"it":"academy","en":"academy","es":"academia"}
DEST=Path("design-review-screenshots")

def test(page,lang,route,width):
 page.set_viewport_size({"width":width,"height":844 if width<500 else 900})
 errors=[]
 page.on("pageerror",lambda err:errors.append(str(err)))
 resp=page.goto(f"{BASE}/{lang}/{route}/",wait_until="domcontentloaded")
 assert resp and resp.status==200
 section=page.locator('[data-ma-journeys="v1"]')
 assert section.count()==1
 # Course discovery must be the first Academy section, not a specialist promotion.
 order=page.locator("main#content").evaluate("""main=>Array.from(main.children)
   .filter(el=>el.matches('.ma-academy-catalog,.ma-learning-journey,.atl-academy-feature'))
   .map(el=>el.classList.contains('ma-academy-catalog')?'catalog':
     el.classList.contains('ma-learning-journey')?'journeys':'teaching')""")
 unified=page.locator("[data-ma-unified-catalog]").count()==1
 if unified:
  assert section.evaluate('el=>Boolean(el.compareDocumentPosition(document.getElementById("ma-catalog-grid-heading")) & Node.DOCUMENT_POSITION_FOLLOWING)')
 else:
  assert order==["catalog","journeys","teaching"],(lang,width,"Academy content order",order)
 assert section.locator("h2").count()==1
 assert not section.locator("h2").inner_text().strip().endswith(".")
 options=section.locator("[data-ma-journey-choice]")
 panels=section.locator("[data-ma-journey-panel]")
 assert options.count()==3 and panels.count()==3
 assert page.locator("[data-ma-course-card='1']").count()==(25 if unified else 6), "Original catalog changed"
 for i in range(3):
  options.nth(i).click()
  assert options.nth(i).get_attribute("aria-pressed")=="true"
  assert panels.nth(i).is_visible()
  assert sum(panel.is_visible() for panel in panels.all())==1
  links=panels.nth(i).locator("ol a.ma-journey-step-title")
  assert links.count()==(5,5,6)[i]
  for link in links.all():
   url=link.get_attribute("href")
   assert url and url.startswith(f"/manzo-ai/{lang}/")
   assert f"?journey={i}" in url,(lang,width,"selected path context missing",url)
   assert link.is_visible()
 assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 3"),f"Overflow {lang}/{width}"
 options.first.click()
 options.first.press("ArrowRight")
 assert options.nth(1).get_attribute("aria-pressed")=="true"
 options.nth(1).press("End")
 assert options.last.get_attribute("aria-pressed")=="true"
 options.last.press("Home")
 assert options.first.get_attribute("aria-pressed")=="true"
 page.evaluate("window.__maPrinted=false;window.print=()=>{window.__maPrinted=true}")
 section.locator("[data-ma-journey-print]").click()
 assert page.evaluate("window.__maPrinted")
 assert page.evaluate("document.body.classList.contains(\"ma-print-journey-mode\")")
 page.evaluate("window.dispatchEvent(new Event(\"afterprint\"))")
 assert not page.evaluate("document.body.classList.contains(\"ma-print-journey-mode\")")
 # Follow a real learning path into a lesson, its next lesson, and back.
 # All three routes are exercised across the 3 locales × 2 viewport sizes.
 journey=(["it","en","es"].index(lang)+(1 if width<500 else 0))%3
 options.nth(journey).click()
 first_url=panels.nth(journey).locator("ol a.ma-journey-step-title").first.get_attribute("href")
 student=page.context.browser.new_page()
 student.set_viewport_size({"width":width,"height":844 if width<500 else 900})
 student.goto("http://127.0.0.1:8765"+first_url,wait_until="load")
 foot=student.locator("[data-ma-journey-continuity]:visible")
 assert foot.count()==1,(lang,width,"guided path footer is not visible")
 assert foot.get_attribute("data-ma-journey-continuity")==str(journey)
 assert foot.locator(".ma-journey-follow-previous").count()==0
 next_url=foot.locator(".ma-journey-follow-next").get_attribute("href")
 assert f"?journey={journey}" in next_url,(lang,width,next_url)
 student.goto("http://127.0.0.1:8765"+next_url,wait_until="load")
 foot=student.locator("[data-ma-journey-continuity]:visible")
 assert foot.count()==1 and foot.locator(".ma-journey-follow-previous").count()==1
 return_url=foot.locator(".ma-journey-follow-back").get_attribute("href")
 student.goto("http://127.0.0.1:8765"+return_url,wait_until="load")
 assert student.locator(f'[data-ma-journey-choice="{journey}"]').get_attribute("aria-pressed")=="true"
 assert student.locator(f'[data-ma-journey-panel="{journey}"]').is_visible()
 # A direct course visit must never display optional guided continuation
 student.goto("http://127.0.0.1:8765"+first_url.split("?")[0],wait_until="load")
 assert student.locator("[data-ma-journey-continuity]:visible").count()==0
 student.close()
 assert not errors,errors
 DEST.mkdir(parents=True,exist_ok=True)
 page.screenshot(path=str(DEST/f"academy-journeys-{lang}-{width}.png"),full_page=True)

def main():
 with sync_playwright() as p:
  browser=p.chromium.launch()
  for lang,route in LANG.items():
   for width in (1440,390):
    page=browser.new_page()
    test(page,lang,route,width)
    page.close()
  page=browser.new_page(reduced_motion="reduce")
  page.goto(f"{BASE}/it/academy/",wait_until="domcontentloaded")
  first=page.locator('[data-ma-journey-choice="0"]')
  first.hover()
  assert first.evaluate("(x)=>getComputedStyle(x).transitionDuration.split(\",\").every(v=>{const t=v.trim();return t.endsWith(\"ms\")?parseFloat(t)<=1:parseFloat(t)<=0.001})"), "Reduced-motion transitions must be imperceptible (under 1ms)"
  page.close()
  browser.close()
 print("PASS: 3 guided journeys × IT/EN/ES, choices, steps, print, mobile, focus, reduced motion")

if __name__=="__main__":main()
