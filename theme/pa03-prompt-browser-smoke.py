#!/usr/bin/env python3
"""F4 final candidate regression, preserving actual learning and artifact boundaries."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from academy_catalog import inventory, LOCALES
BASE="http://127.0.0.1:8765/manzo-ai/"
BLOCKS=["orientation","transparency","case","sequence","practice","closure"]
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    context=browser.new_context(viewport={"width":390,"height":900})
    page=context.new_page();errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    for loc in LOCALES:
        rows={r["id"]:r for r in inventory(loc)}
        for id in ("prompt-skill","skill-workshop","technical-prompts"):
            page.goto(BASE+rows[id]["route"]+"/",wait_until="load")
            assert page.locator("[data-ma-pedagogy-block]").evaluate_all("(a)=>a.map(e=>e.dataset.maPedagogyBlock)")==BLOCKS,(loc,id)
            if id=="prompt-skill":
                assert page.locator(".ps-reading").count()==6
                assert page.locator("#ps-quiz-data").count()==1
                field=page.locator("#pa-prompt-decision")
                field.fill("QA decision "+loc)
                page.reload(wait_until="load")
                assert field.input_value()=="QA decision "+loc
                with page.expect_download() as downloaded:page.locator("[data-pa-evidence-export]").click()
                assert "QA decision "+loc in Path(downloaded.value.path()).read_text()
                page.once("dialog",lambda d:d.accept());page.locator("[data-pa-evidence-reset]").click()
                assert field.input_value()==""
            elif id=="skill-workshop":
                field=page.locator("#field-name");original=field.input_value()
                field.fill("qa-skill-"+loc)
                page.reload(wait_until="load")
                assert field.input_value()=="qa-skill-"+loc
                assert "qa-skill-"+loc in page.locator("#skill-preview").inner_text()
                with page.expect_download() as downloaded:page.locator("#download-skill").click()
                assert "qa-skill-"+loc in Path(downloaded.value.path()).read_text()
                page.once("dialog",lambda d:d.dismiss());page.locator("#reset-skill").click()
                assert field.input_value()=="qa-skill-"+loc
                page.once("dialog",lambda d:d.accept());page.locator("#reset-skill").click()
                assert field.input_value()==original
                page.reload(wait_until="load");assert field.input_value()==original
            else:
                assert page.locator(".fd-unit").count()==11
                assert page.locator("#lab-section-9").count()==1
                page.locator('.fd-toc a[href="#lab-section-9"]').click()
                assert page.locator("#lab-section-9").is_visible()
            for width in (390,1280):
                page.set_viewport_size({"width":width,"height":900})
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+2"),(loc,id,width)
            page.set_viewport_size({"width":390,"height":900})
    assert not errors,errors
    context.close();browser.close()
print("PASS PA03 F4: 9 native editions, original readings and technical anchors, decision/skill export, local draft and reset")
