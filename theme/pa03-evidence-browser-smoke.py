from pathlib import Path
from playwright.sync_api import sync_playwright
from academy_catalog import inventory,LOCALES
BASE="http://127.0.0.1:8765/manzo-ai/"
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for lang in LOCALES:
        for row in inventory(lang):
            if row["id"] not in ("hallucinations","coding"):continue
            kind="core" if row["id"]=="hallucinations" else "coding"
            page=browser.new_page(viewport={"width":390,"height":900})
            errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
            page.goto(BASE+row["route"]+"/",wait_until="load")
            assert page.locator("[data-ma-pedagogy-block]").evaluate_all("(xs)=>xs.map(x=>x.dataset.maPedagogyBlock)")==["orientation","transparency","case","sequence","practice","closure"]
            selector="#hx-case-answer-1" if kind=="core" else "#hc-response-1"
            text="QA decision: verify the source and keep the result before release."
            page.locator(selector).fill(text)
            page.reload(wait_until="load")
            assert page.locator(selector).input_value()==text
            with page.expect_download() as downloaded:page.locator("[data-pa-evidence-export]").click()
            assert text in Path(downloaded.value.path()).read_text(encoding="utf-8")
            reveal=page.locator(".hx-reveal" if kind=="core" else "[data-hc-review]").first
            feedback=page.locator(".hx-case-feedback" if kind=="core" else "[data-hc-solution]").first
            reveal.click();assert feedback.is_visible()
            page.once("dialog",lambda d:d.dismiss());page.locator("[data-pa-evidence-reset]").click();assert page.locator(selector).input_value()==text
            assert feedback.is_visible()
            page.once("dialog",lambda d:d.accept());page.locator("[data-pa-evidence-reset]").click();assert page.locator(selector).input_value()==""
            assert not feedback.is_visible()
            assert reveal.is_disabled()
            if kind=="core":assert page.locator("#hx-case-progress").inner_text()=="0 / 10"
            page.reload(wait_until="load");assert page.locator(selector).input_value()==""
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+2"),(lang,kind)
            assert not errors,errors;page.close()
    browser.close()
print("PASS PA03 F3: 6 editions; evidence mapping, written draft, export, cancel/reset and mobile")
