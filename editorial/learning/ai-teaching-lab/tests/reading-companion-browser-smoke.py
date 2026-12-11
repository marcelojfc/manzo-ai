"""Exercise native reading companions without JavaScript, desktop and mobile."""
import os
from playwright.sync_api import sync_playwright, expect
BASE = os.environ.get("MANZO_COMPANION_TEST_BASE", "http://127.0.0.1:8767/manzo-ai/")
ROUTES = {"en": "en/learning/ai-teaching-lab-reading/", "es": "es/formacion/ai-teaching-lab-lecturas/"}

def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for locale, route in ROUTES.items():
            for width in (1280, 390):
                page = browser.new_page(java_script_enabled=False, viewport={"width":width,"height":844})
                response = page.goto(BASE+route, wait_until="load")
                assert response and response.status == 200
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator("h1")).to_have_count(1)
                levels=page.locator("h1,h2,h3,h4,h5,h6").evaluate_all("(nodes)=>nodes.map(n=>Number(n.tagName.slice(1)))")
                assert all(b<=a+1 for a,b in zip(levels,levels[1:])),(locale,width,levels)
                expect(page.locator("[data-ma-reading-module]")).to_have_count(5)
                expect(page.locator("[data-ma-text-slide]")).to_have_count(15)
                expect(page.locator(".atl-alert")).to_be_visible()
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+3"), (locale,width,"overflow")
                page.locator('a[href="#slides"]').click()
                expect(page).to_have_url(BASE+route+"#slides")
                other = "es" if locale == "en" else "en"
                page.locator(f'a[hreflang="{other}"]').click()
                expect(page.locator("html")).to_have_attribute("lang",other)
                page.locator('a[hreflang="it"]').click()
                expect(page.locator("html")).to_have_attribute("lang","it")
                page.close()
        browser.close()
    print("PASS IA04: 2 localized textual companions × 2 viewports, no JS, scope disclosure, fragments and language navigation")

if __name__ == "__main__":
    main()
