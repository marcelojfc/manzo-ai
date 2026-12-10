#!/usr/bin/env python3
"""Read-only browser verification of Cognitive Learning Canvas."""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from academy_catalog import inventory
BASE="http://127.0.0.1:8765/manzo-ai"
OUT=Path("home-magic-v2-qa")
WIDTHS=((1440,900),(1024,900),(768,950),(375,812),(320,800))
def common(page,route):
    response=page.goto(f"{BASE}/{route}/",wait_until="domcontentloaded")
    assert response and response.status==200,route
    expect(page.locator("h1")).to_have_count(1)
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2"),(route,page.viewport_size,"overflow")
    expect(page.locator(".dc-flow figcaption")).to_have_css("color","rgb(19, 36, 63)")
    expect(page.locator(".dc-flow")).to_have_css("background-color","rgb(241, 246, 250)")
    units=page.locator(".dc-unit")
    assert units.count()>0
    assert units.first.evaluate("(e)=>e.open")
    return units
def foundation(page,row):
    units=common(page,row["route"])
    expect(page.locator("body")).to_have_attribute("data-foundation-course","v1")
    assert page.locator("[data-fd-source-sha256]").count()==1
    assert units.count()==page.locator(".fd-toc a").count()
    for link in page.locator(".fd-toc a").all():
        href=link.get_attribute("href")
        assert href and href.startswith("#")
        link.click()
        assert page.evaluate("(hash)=>{const target=document.getElementById(decodeURIComponent(hash.slice(1)));return Boolean(target&&target.closest('details')?.open)}",href), (row["route"],href)
    unit=units.first
    summary=unit.locator("summary")
    summary.focus()
    before=unit.evaluate("(e)=>e.open")
    summary.press("Enter")
    assert unit.evaluate("(e)=>e.open")!=before
def document_course(page,row):
    units=common(page,row["route"])
    expect(page.locator("body")).to_have_attribute("data-document-course","v1")
    expect(units).to_have_count(6)
    expect(page.locator(".dc-document")).to_have_count(3)
    expect(page.locator(".dc-claim")).to_have_count(6)
    expect(page.locator("#dc-fields input, #dc-fields select").first).to_be_enabled()
    assert page.locator("#sources a").count()>=3
    page.locator(".dc-toc a").last.click()
    assert units.last.evaluate("(e)=>e.open")
def main():
    OUT.mkdir(exist_ok=True)
    total=0
    with sync_playwright() as p:
        browser=p.chromium.launch()
        for loc in ("it","en","es"):
            rows=inventory(loc)
            foundational=[r for r in rows if r["level"]=="base" and r["kind_key"]=="lesson"]
            assert len(foundational)==7
            document=next(r for r in rows if r["id"]=="document-literacy")
            for row in foundational+[document]:
                is_doc=row["id"]=="document-literacy"
                sizes=WIDTHS if row["id"] in ("intro","document-literacy") else ((1024,900),)
                for width,height in sizes:
                    page=browser.new_page(viewport={"width":width,"height":height})
                    errors=[]
                    page.on("pageerror",lambda e: errors.append(str(e)))
                    (document_course if is_doc else foundation)(page,row)
                    assert not errors,(row["route"],errors)
                    if row["id"] in ("intro","document-literacy"):
                        page.evaluate("scrollTo(0,0)")
                        page.screenshot(path=str(OUT/f"learning-canvas-{loc}-{row['id']}-{width}.png"))
                    page.close()
                    total+=1
        browser.close()
    print(f"PASS T04 Learning Canvas: {total} page/viewport checks, anchors, keyboard, documents, assessment controls")
if __name__=="__main__":
    main()
