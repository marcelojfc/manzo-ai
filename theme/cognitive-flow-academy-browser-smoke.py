#!/usr/bin/env python3
"""Cognitive Flow T03: browser-level catalogue and shared card regression."""
import unicodedata
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
BASE="http://127.0.0.1:8765/manzo-ai"
OUT=Path("home-magic-v2-qa")
ROUTES={"it":"academy","en":"academy","es":"academia"}
WIDTHS=((1440,900),(1024,900),(768,950),(375,812),(320,800))
def normalized(text):
    return "".join(c for c in unicodedata.normalize("NFD", text.lower()) if unicodedata.category(c)!="Mn").strip()
def visible_ids(cards):
    return cards.evaluate_all("(els)=>els.filter(e=>!e.hidden).map(e=>e.dataset.maResourceId)")
def test(page,loc,width):
    errors=[]
    page.on("pageerror",lambda error: errors.append(str(error)))
    response=page.goto(f"{BASE}/{loc}/{ROUTES[loc]}/",wait_until="domcontentloaded")
    assert response and response.status==200
    catalog=page.locator('[data-ma-unified-catalog="v1"]')
    cards=catalog.locator("[data-ma-resource-id]")
    expect(cards).to_have_count(25)
    expect(catalog.locator("fieldset")).to_be_enabled()
    expect(catalog.locator("[data-ma-count]")).to_have_text("25")
    rows=cards.evaluate_all("(els)=>els.map(e=>({id:e.dataset.maResourceId,topic:e.dataset.maCategory,path:e.dataset.maPath,level:e.dataset.maLevel,format:e.dataset.maFormat,text:e.dataset.maSearch}))")
    assert len({r["id"] for r in rows})==25
    assert catalog.locator("h1").count()==1
    assert all(c.locator("a.ma-course-link").count()==1 for c in cards.all())
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+2"),(loc,width,"catalog overflow")
    assert catalog.locator(".ma-catalog-hero h1").evaluate("(e)=>getComputedStyle(e).color")=="rgb(19, 36, 63)"
    # Uniform artwork and title styling across all catalogue resource cards.
    styles=cards.evaluate_all("""els=>els.map(e=>{
      const a=e.querySelector('.ma-course-art'), h=e.querySelector('h3');
      return [getComputedStyle(e).borderRadius,getComputedStyle(a).minHeight,
              getComputedStyle(a).padding,getComputedStyle(h).fontSize];
    })""")
    assert len({tuple(s) for s in styles})==1,(loc,width,"unequal card component styles",styles)
    OUT.mkdir(exist_ok=True)
    page.screenshot(path=str(OUT/f"academy-cf-{loc}-{width}.png"),full_page=True)
    q=catalog.locator("#ma-course-search")
    count=catalog.locator("[data-ma-count]")
    empty=catalog.locator("[data-ma-empty]")
    reset=catalog.locator("[data-ma-clear]")
    def check(expected):
        expect(count).to_have_text(str(len(expected)))
        assert visible_ids(cards)==expected,(loc,width,expected,visible_ids(cards))
    token=normalized(rows[0]["text"]).split()[0]
    q.fill(token)
    check([r["id"] for r in rows if token in normalized(r["text"])])
    q.fill("zzzz_cf_no_match_984")
    check([])
    expect(empty).to_be_visible()
    reset.click()
    check([r["id"] for r in rows])
    expect(q).to_be_focused()
    expect(empty).to_be_hidden()
    for key in ("topic","level","format"):
        select=catalog.locator(f'[data-ma-select="{key}"]')
        value=rows[0][key]
        select.select_option(value)
    check([r["id"] for r in rows if all(r[k]==rows[0][k] for k in ("topic","level","format"))])
    reset.click()
    check([r["id"] for r in rows])
    expect(reset).to_be_hidden()
    for path in ("foundations","verification","development"):
        catalog.locator('[data-ma-select="topic"]').select_option("path:"+path)
        check([r["id"] for r in rows if r["path"]==path])
        reset.click()
    assert not errors,(loc,width,errors)
def main():
    with sync_playwright() as p:
        browser=p.chromium.launch()
        for loc in ROUTES:
            for width,height in WIDTHS:
                page=browser.new_page(viewport={"width":width,"height":height})
                test(page,loc,width)
                page.close()
            page=browser.new_page(java_script_enabled=False,viewport={"width":375,"height":812})
            page.goto(f"{BASE}/{loc}/{ROUTES[loc]}/",wait_until="domcontentloaded")
            expect(page.locator("[data-ma-resource-id]")).to_have_count(25)
            assert page.locator("fieldset.ma-unified-controls").evaluate("(e)=>e.disabled"),"No-JS fieldset must remain disabled"
            expect(page.locator("#ma-course-search")).to_be_disabled()
            expect(page.locator("[data-ma-clear]")).to_be_disabled()
            assert len(visible_ids(page.locator("[data-ma-resource-id]")))==25
            page.close()
        browser.close()
    print("PASS T03 Academy: 25 resources x 3 locales x 5 widths, shared styles, combined filters, reset, no-JS")
if __name__=="__main__":
    main()
