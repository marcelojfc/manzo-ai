"""F7 native course and static navigation without JavaScript."""
from playwright.sync_api import sync_playwright
ROOT="http://127.0.0.1:8765/manzo-ai/it/formazione/ia-per-la-didattica/"
BLOCKS=["orientation","transparency","case","sequence","practice","closure"]
with sync_playwright() as p:
    browser=p.chromium.launch()
    for width in (390,1440):
        page=browser.new_page(viewport={"width":width,"height":900},java_script_enabled=False)
        page.goto(ROOT)
        assert page.locator("[data-ma-pedagogy-block]").evaluate_all("(a)=>a.map(e=>e.dataset.maPedagogyBlock)")==BLOCKS
        assert page.locator(".pa-teaching-map a").count()==5
        assert page.locator(".pa-teaching-map").is_visible()
        for i in range(1,6):
            page.goto(ROOT+f"modulo-{i:02}/")
            assert page.locator("[data-ma-pedagogy-block]").evaluate_all("(a)=>a.map(e=>e.dataset.maPedagogyBlock)")==BLOCKS
            assert page.locator('[data-ma-pedagogy-block="closure"]').is_visible()
            assert "Consegna:" in page.locator('[data-ma-pedagogy-block="closure"]').inner_text()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+2")
        page.close()
    browser.close()
print("PASS PA03 F7: 6 Italian pages, 5 module links, source artifacts, static navigation, mobile and desktop")
