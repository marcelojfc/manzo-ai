#!/usr/bin/env python3
"""Exercise scoped persistence and reset in all F2 native editions."""
from playwright.sync_api import sync_playwright
from academy_catalog import inventory,LOCALES
BASE="http://127.0.0.1:8765/manzo-ai/"
IDS={"numbers-charts":("nc-q0","numbers"),"credits-formats":("cr-a-material","credits"),"project-context":("pc-goal","project")}
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    context=browser.new_context(viewport={"width":390,"height":900})
    page=context.new_page()
    errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
    for lang in LOCALES:
        for row in inventory(lang):
            if row["id"] not in IDS:continue
            target,kind=IDS[row["id"]];url=BASE+row["route"]+"/"
            page.goto(url,wait_until="load")
            assert page.locator("[data-ma-pedagogy-block]").evaluate_all("(xs)=>xs.map(x=>x.dataset.maPedagogyBlock)")==["orientation","transparency","case","sequence","practice","closure"]
            field=page.locator("#"+target);assert field.input_value()==""
            value="75" if kind=="numbers" else "QA "+kind+" "+lang
            field.fill(value)
            page.reload(wait_until="load")
            assert field.input_value()==value
            assert page.evaluate("(key)=>localStorage.getItem(key)!==null","manzo-pa03-draft-v1:"+kind+":"+lang)
            page.once("dialog",lambda d:d.dismiss());page.locator("[data-pa-reset]").click();assert field.input_value()==value
            page.once("dialog",lambda d:d.accept());page.locator("[data-pa-reset]").click();assert field.input_value()==""
            page.reload(wait_until="load");assert field.input_value()==""
            assert page.evaluate("(key)=>localStorage.getItem(key)===null","manzo-pa03-draft-v1:"+kind+":"+lang)
            for width in (390,1280):
                page.set_viewport_size({"width":width,"height":900})
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+2"),(lang,kind,width)
            page.set_viewport_size({"width":390,"height":900})
    assert not errors,errors
    context.close();browser.close()
print("PASS PA03 F2: 9 native lab editions; ordered blocks, local draft, restore, cancel/reset, locale keys and responsive widths")
