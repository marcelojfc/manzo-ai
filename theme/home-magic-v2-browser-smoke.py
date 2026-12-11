#!/usr/bin/env python3
"""Trilingual MANZO Home staging checks, without publishing to production."""
from __future__ import annotations
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect

BASE="http://127.0.0.1:8765/manzo-ai"
OUT=Path("home-magic-v2-qa")
import importlib.util
_spec=importlib.util.spec_from_file_location("home_copy",Path(__file__).with_name("publish-home-magic-v2.py"))
_home=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(_home)
TITLE={loc:d["h1"] for loc,d in _home.PAGES.items()}
LEAD={loc:d["lead"] for loc,d in _home.PAGES.items()}
LABEL={
 "it":"Conoscenza e prompt",
 "en":"Knowledge & Prompt Lab",
 "es":"Conocimiento y prompts",
}
COURSE={"it":"academy","en":"academy","es":"academia"}

def test_page(page,loc,width):
 response=page.goto(f"{BASE}/{loc}/",wait_until="domcontentloaded")
 assert response and response.status==200,(loc,width,response.status if response else None)
 assert page.locator("html").get_attribute("lang").lower().startswith(loc)
 assert page.locator("h1").count()==1 and page.locator("h1").inner_text()==TITLE[loc]
 assert all(not text.rstrip().endswith(".") for text in
  page.locator("h1,h2,h3,h4,h5,h6").all_inner_texts()),(loc,"forbidden terminal full stop in visible heading")
 assert page.locator(".ma-v2-hero .ma-v2-lead").inner_text()==LEAD[loc],(loc,"new promise subtitle differs")
 assert page.locator('.ma-v5-entry-facts li').all_inner_texts()==_home.ENTRY[loc]['facts']
 primary=page.locator('.ma-v2-actions .ma-v2-primary')
 assert primary.get_attribute('href')==_home.foundational_route(loc)
 if width==375:
  assert primary.bounding_box()['y']+primary.bounding_box()['height']<=page.viewport_size['height'],(loc,'first lesson must be reachable in the first screen')
  assert page.locator('.ma-v5-entry-facts').bounding_box()['y']<primary.bounding_box()['y']
 trial=page.locator('.ma-v5-reasoning')
 assert trial.locator('p').first.is_hidden()
 trial.locator('summary').focus();page.keyboard.press('Enter')
 assert trial.locator('p').first.inner_text()==_home.ENTRY[loc]['feedback']
 assert trial.locator('p').first.is_visible()
 trial.locator('summary').press('Enter')
 assert page.title()==_home.PAGES[loc]["title"],(loc,"SEO page title not synchronized")
 assert page.locator(".ma-v2-hero h1").evaluate("""el=>{
   const cs=getComputedStyle(el),size=parseFloat(cs.fontSize),
   tracking=parseFloat(cs.letterSpacing),leading=parseFloat(cs.lineHeight);
   return Number.isFinite(tracking)&&tracking/size>=-.04&&leading/size>=1.095;
 }"""),(loc,"hero title is still too compressed")

 assert page.locator("[data-ma-v2-section]").count()==5
 assert page.locator('.ma-v2-questions').count()==0,(loc,"duplicate questions still visible")
 assert page.locator('[data-ma-v2-section="hero"] .ma-v2-magic').count()==1
 # The legacy box is replaced by one decorative, accessible flow SVG.
 art=page.locator('[data-ma-cognitive-flow="v1"]')
 assert art.count()==1 and art.is_visible()
 assert art.get_attribute('aria-hidden')=='true'
 assert art.get_attribute('focusable')=='false'
 assert art.locator('[data-ma-cf-node]').count()==3
 assert page.locator('[data-ma-cf-step]').all_inner_texts()==_home.PAGES[loc]['magic_steps']
 assert page.locator('.ma-cf-signal').count()==1
 assert page.locator('.ma-cf-signal').evaluate("(el)=>getComputedStyle(el).animationName")=='ma-cf-signal-flow'
 if width==1440 and loc=="it":
  OUT.mkdir(exist_ok=True)
  page.locator(".ma-v2-magic-stage").screenshot(path=str(OUT/"cognitive-flow-artwork-it.png"))
 
 # The selection is intentionally collapsed; the three guided entries stay visible.
 goals=page.locator('.ma-v4-goal-grid .ma-course-card')
 assert goals.count()==3
 assert page.locator('.ma-v4-routes').count()==0
 for goal in goals.all():
  assert goal.is_visible()
  assert goal.locator('a.ma-course-link').count()==1
  assert goal.locator('.ma-course-art').count()==1
  assert goal.locator('.ma-course-cta b').count()==1
  assert goal.locator('h3').inner_text()
 first_link=goals.first.locator('a').get_attribute('href')
 assert first_link.endswith('?journey=0')
 if width==1440:
  # Keyboard scrolling can move a card under the pointer. Compare the resting
  # grid after the native hover transition; its lift is tested separately below.
  page.mouse.move(0,0)
  page.wait_for_function("""()=>[...document.querySelectorAll('.ma-v4-goal-grid .ma-course-card')]
   .every(card=>card.getAnimations().every(animation=>animation.playState!=='running'))""")
  # Capture all three in the same frame and in document coordinates. Native
  # details can trigger scroll anchoring between separate browser RPC reads.
  boxes=goals.evaluate_all("""cards=>cards.map(card=>{
   const r=card.getBoundingClientRect();return {y:r.y+scrollY,width:r.width,height:r.height};
  })""")
  for field in ('y','width','height'):
   assert max(box[field] for box in boxes)-min(box[field] for box in boxes)<2,(loc,field,'unequal Home cards',boxes)
 page.locator('.ma-v4-selection > summary').click()
 # Exact Academy components — not a similar Home-specific card template.
 native=page.locator(".ma-v4-selection .ma-course-card")
 assert native.count()==6,(loc,"six native Academy cards expected")
 assert page.locator(".ma-v2-courses .ma-course-grid").count()==2
 assert page.locator(".ma-v4-selection .ma-course-link").count()==6
 assert page.locator(".ma-v4-selection .ma-course-art").count()==6
 assert page.locator(".ma-v4-selection .ma-course-info h3").count()==6
 assert page.locator(".ma-v4-selection .ma-course-cta b").count()==6
 assert page.locator(".ma-v2-courses .ma-v2-course").count()==0,(loc,"old card system survived")
 assert page.locator('link[href*="learning-experience/guide.css"]').count()>=1
 home_cards=[(c.locator("h3").inner_text(),c.locator("a.ma-course-link").get_attribute("href")) for c in native.all()]
 assert len(set(x[1] for x in home_cards))==6,(loc,"duplicate card destination")
 # Academy provides the source of both actual HTML and interaction styles.
 if width==1440:
  # Same component treatment as the Academy cards already on this Home.
  for selector in ('','.ma-course-info','.ma-course-info h3','.ma-course-info p','.ma-course-cta','.ma-course-cta b'):
   properties=['borderRadius','padding','fontSize','fontWeight','lineHeight']
   read_styles="(el,keys)=>Object.fromEntries(keys.map(key=>[key,getComputedStyle(el)[key]]))"
   sample=native.first.locator(selector) if selector else native.first
   expected=sample.evaluate(read_styles,properties)
   for goal in goals.all():
    actual=goal.locator(selector) if selector else goal
    assert actual.evaluate(read_styles,properties)==expected,(loc,selector,'card style differs from Academy')
  first=native.first
  first.hover()
  page.wait_for_timeout(400)
  assert first.evaluate("(el)=>getComputedStyle(el).transform")!="none",(loc,"Academy hover lift missing")
  shine=first.locator(".ma-course-art")
  assert shine.evaluate("(el)=>getComputedStyle(el,'::after').backgroundImage")!="none",(loc,"Academy shine missing")
 assert page.locator(".rail").count()==1 and page.locator(".topbar").count()==1
 assert page.locator("footer.site-footer").count()==1
 assert page.locator(".topbar").is_hidden()
 assert page.locator(".topbar .top-label").text_content()==LABEL[loc]
 assert page.locator("h1").evaluate("(el)=>getComputedStyle(el).visibility")=="visible"
 assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth+2"),(loc,width,"horizontal overflow")
 assert page.locator(".ma-v2-courses .ma-course-card").first.evaluate("(el)=>getComputedStyle(el).display")!="none"
 links=page.locator('[data-ma-v2-section] a[href^="/manzo-ai/"]')
 assert links.count()>=14,(loc,"too few working links")
 for link in links.all():
  assert urlsplit(link.get_attribute("href")).path.endswith('/'),(loc,"malformed local route")
 assert page.locator('meta[name="description"]').get_attribute("content")
 if width==768:
  # Read both rectangles in the same frame and document coordinates.
  # Separate bounding-box calls are vulnerable to scroll anchoring after details expand.
  page.mouse.move(0,0)
  geometry=page.evaluate("""()=>{
    const copy=document.querySelector('.ma-v2-hero-copy').getBoundingClientRect();
    const art=document.querySelector('.ma-v2-magic').getBoundingClientRect();
    return {copyBottom:copy.bottom+scrollY,artTop:art.top+scrollY};
  }""")
  assert geometry["artTop"]>=geometry["copyBottom"]-2,(loc,"tablet hero must be stacked",geometry)
  for action in page.locator(".ma-v2-actions a").all():
   assert action.bounding_box()["height"]<110,(loc,"tablet CTA too tall")
  assert page.locator(".ma-v2-hero h1").evaluate(
   "(el)=>getComputedStyle(el).hyphens")=="none",(loc,"title hyphenated")
 if width==375:
  nav=page.locator(".manzo-mobile-bar").bounding_box()
  menu=page.locator(".manzo-mobile-toggle").bounding_box()
  assert nav and menu,(loc,"mobile navigation missing")
  assert nav["x"]>=-1 and nav["x"]+nav["width"]<=width+1,(loc,"bar clipped")
  assert menu["x"]>=-1 and menu["x"]+menu["width"]<=width+1,(loc,"menu clipped")
  visible=page.locator(".ma-v2-actions a").first.evaluate("""el=>{
    const r=el.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2;
    if(y<0||y>=innerHeight)return true;
    return el.contains(document.elementFromPoint(x,y));
  }""")
  assert visible,(loc,"primary hero CTA obscured at initial scroll")
 toggle=page.locator("[data-ma-v2-motion-control]")
 assert toggle.count()==1 and toggle.is_visible()
 assert toggle.get_attribute("aria-pressed")=="false"
 toggle.click()
 assert toggle.get_attribute("aria-pressed")=="true"
 assert page.locator('.ma-cf-signal').evaluate('(el)=>getComputedStyle(el).animationPlayState')=='paused'
 assert toggle.get_attribute("aria-label")
 assert page.locator(".ma-v2-magic").evaluate("(el)=>el.classList.contains('ma-v2-motion-paused')")
 toggle.click()
 assert toggle.get_attribute("aria-pressed")=="false"
 OUT.mkdir(exist_ok=True)
 page.evaluate("window.scrollTo(0,0)")
 page.wait_for_timeout(150)
 page.screenshot(path=str(OUT/f"home-v2-{loc}-{width}.png"),full_page=True)
 academy=page.goto(BASE+"/"+loc+"/"+COURSE[loc]+"/",wait_until="domcontentloaded")
 assert academy and academy.status==200
 unified=page.locator('[data-ma-unified-catalog="v1"]').count()==1
 if unified:
  from academy_catalog import inventory, home_showcase_ids
  assert page.locator('[data-ma-resource-id]').count()==len(inventory(loc))
  selected=[page.locator(f'[data-ma-resource-id="{key}"]') for key in home_showcase_ids(inventory(loc))]
 else:
  assert page.locator('[data-ma-v2-academy="preview"] .ma-v2-extra-link').count()==7
  assert page.locator('[data-ma-course-card="1"]').count()==6
  selected=page.locator('[data-ma-course-card="1"]').all()
 if width==1440:
  academy_cards=[(c.locator("h3").inner_text(),c.locator("a.ma-course-link").get_attribute("href"))
    for c in selected]
  assert academy_cards==home_cards,(loc,"Home and Academy no longer share the same six titles and routes")

def main():
 with sync_playwright() as p:
  browser=p.chromium.launch()
  for lang in TITLE:
   for width,height in ((1440,900),(1024,900),(768,950),(375,812),(320,800)):
    page=browser.new_page(viewport={"width":width,"height":height})
    errors=[]
    page.on("pageerror",lambda error: errors.append(str(error)))
    test_page(page,lang,width)
    assert not errors,(lang,width,errors)
    page.close()
   page=browser.new_page(viewport={"width":375,"height":812},reduced_motion="reduce")
   page.goto(BASE+"/"+lang+"/",wait_until="domcontentloaded")
   assert page.locator('[data-ma-v2-motion-control]').is_hidden()
   assert page.locator(".ma-cf-signal").evaluate("(el)=>getComputedStyle(el).animationName")=="none"
   assert page.locator('[data-ma-cf-node]').count()==3
   page.emulate_media(reduced_motion="no-preference")
   expect(page.locator('[data-ma-v2-motion-control]')).to_be_visible(timeout=5000)
   expect(page.locator('.ma-cf-signal')).to_have_css("animation-name","ma-cf-signal-flow",timeout=5000)
   page.emulate_media(reduced_motion="reduce")
   expect(page.locator('[data-ma-v2-motion-control]')).to_be_hidden(timeout=5000)
   expect(page.locator('.ma-cf-signal')).to_have_css("animation-name","none",timeout=5000)
   page.close()
   page=browser.new_page(viewport={"width":375,"height":812},java_script_enabled=False)
   page.goto(BASE+"/"+lang+"/",wait_until="domcontentloaded")
   assert page.locator('[data-ma-v2-section]').count()==5
   assert page.locator(".ma-v2-motion-toggle").is_hidden()
   assert page.locator(".ma-cf-signal").evaluate("(el)=>getComputedStyle(el).animationName")=="none"
   assert page.locator(".ma-v4-selection .ma-course-card").count()==6
   assert page.locator(".ma-v4-goal-grid .ma-course-card").count()==3
   page.locator('.ma-v5-reasoning > summary').click()
   assert page.locator('.ma-v5-reasoning p').first.is_visible(),(lang,'source-check exercise must work without JavaScript')
   assert page.locator('.ma-v5-reasoning p').first.inner_text()==_home.ENTRY[lang]['feedback']
   page.close()
  browser.close()
 print("PASS staged Home V2: five sections x three locales x five widths, tablet/mobile, motion and no-JS")

if __name__=="__main__":
 main()
