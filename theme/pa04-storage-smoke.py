#!/usr/bin/env python3
"""Isolation, malformed draft and storage-unavailable tests on the final candidate."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from academy_catalog import inventory
BASE="http://127.0.0.1:8765/manzo-ai/"
def url(lang):
    return BASE+next(x["route"] for x in inventory(lang) if x["id"]=="hallucinations")+"/"
PREFIX="manzo-pa03-evidence-v1:core:"
FIELD="#hx-case-answer-1"
STATUS="[data-pa-evidence-status]"
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    context=browser.new_context()
    page=context.new_page()
    page.goto(url("it"),wait_until="load")
    page.locator(FIELD).fill("QA isolated IT")
    page.goto(url("en"),wait_until="load")
    assert page.locator(FIELD).input_value()==""
    page.locator(FIELD).fill("QA isolated EN")
    page.goto(url("it"),wait_until="load")
    assert page.locator(FIELD).input_value()=="QA isolated IT"
    page.once("dialog",lambda d:d.accept());page.locator("[data-pa-evidence-reset]").click()
    assert page.evaluate("(k)=>localStorage.getItem(k)",PREFIX+"it") is None
    page.goto(url("en"),wait_until="load");assert page.locator(FIELD).input_value()=="QA isolated EN"
    page.evaluate("(k)=>localStorage.setItem(k,JSON.stringify({version:1,values:[42,...Array(9).fill('')] }))",PREFIX+"en")
    page.reload(wait_until="load")
    assert page.locator(FIELD).input_value()==""
    assert page.locator(STATUS).inner_text()==page.locator("[data-pa-evidence]").evaluate("(el)=>JSON.parse(el.dataset.paEvidenceCopy).error")
    context.close()
    context=browser.new_context()
    context.add_init_script("for(const method of ['getItem','setItem','removeItem']) Storage.prototype[method]=function(){throw new DOMException('QA blocked','SecurityError')}")
    page=context.new_page();page.goto(url("es"),wait_until="load")
    page.locator(FIELD).fill("QA browser storage unavailable")
    assert page.locator(STATUS).inner_text()==page.locator("[data-pa-evidence]").evaluate("(el)=>JSON.parse(el.dataset.paEvidenceCopy).error")
    with page.expect_download() as downloaded:page.locator("[data-pa-evidence-export]").click()
    assert "QA browser storage unavailable" in Path(downloaded.value.path()).read_text(encoding="utf-8")
    context.close();browser.close()
print("PASS PA04 storage: locale isolation, scoped reset, corrupted draft rejected, storage denied and independent Markdown export")
