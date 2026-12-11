#!/usr/bin/env python3
from pathlib import Path
from playwright.sync_api import sync_playwright
from academy_catalog import inventory,LOCALES
BASE="http://127.0.0.1:8765/manzo-ai/"
FIELDS={"build-safely":"pa-governance-note","autonomy":"pa-governance-note","compliance":"ft-owner","augmented":"ft-prior"}
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    context=browser.new_context(viewport={"width":390,"height":900})
    page=context.new_page();errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
    for loc in LOCALES:
        for row in inventory(loc):
            kind=row["id"]
            if kind not in FIELDS and kind!="human-intelligence-lab":continue
            page.goto(BASE+row["route"]+"/",wait_until="load")
            assert page.locator("[data-ma-pedagogy-block]").evaluate_all("(a)=>a.map(e=>e.dataset.maPedagogyBlock)")==["orientation","transparency","case","sequence","practice","closure"]
            assert page.locator(".ps-reading").count()==6
            if kind=="human-intelligence-lab":
                assert page.locator("[data-hil-stage]").count()==4
                assert page.locator("[data-pa-legacy-draft]").count()==0
                assert page.locator("[data-hil-export]").count()==1
                assert page.locator("#hil-answer-1").is_visible()
                assert not page.locator("#hil-answer-4").is_visible()
            else:
                field=page.locator("#"+FIELDS[kind]);initial=field.input_value()
                value="QA verified evidence "+loc+" "+kind
                field.fill(value);page.reload(wait_until="load");assert field.input_value()==value
                with page.expect_download() as downloaded:page.locator("[data-pa-legacy-export]").click()
                assert value in Path(downloaded.value.path()).read_text()
                page.once("dialog",lambda d:d.accept());page.locator("[data-pa-legacy-reset]").click();assert field.input_value()==initial
                page.reload(wait_until="load");assert field.input_value()==initial
            for width in (390,1280):
                page.set_viewport_size({"width":width,"height":900})
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+2"),(loc,kind,width)
            page.set_viewport_size({"width":390,"height":900})
    assert not errors,errors
    context.close();browser.close()
print("PASS PA03 F6: 15 native editions, saved work and export where applicable, HIL staged and deferred exercise retained")
