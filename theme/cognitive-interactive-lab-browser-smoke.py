#!/usr/bin/env python3
"""Cognitive Interactive Lab: real browser interactions using synthetic local data."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from academy_catalog import inventory
BASE="http://127.0.0.1:8765/manzo-ai"
OUT=Path("home-magic-v2-qa")
KEYS=("goal","audience","deliverable","constraints","decisions","evidence","done","pending","next","checks","version","openQuestions")
def open_page(page,row):
    response=page.goto(f"{BASE}/{row['route']}/",wait_until="domcontentloaded")
    assert response and response.status==200,row["route"]
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+2"),(row["route"],"overflow")
def text(page,id):
    return page.locator("#"+id).text_content()
def payload(page,id):
    return json.loads(text(page,id))
def download(page,id,extension):
    with page.expect_download() as info:
        page.locator("#"+id).click()
    item=info.value
    assert item.suggested_filename.endswith(extension)
    return Path(item.path()).read_text(encoding="utf-8")
def docs(page):
    t=payload(page,"dc-data")
    page.locator("#dc-check").click()
    expect(page.locator("#dc-result")).to_have_text(t["ui"]["incomplete"])
    for i,claim in enumerate(t["claims"],1):
        page.locator(f"#status-{i}").select_option(claim["status"])
        page.locator(f"#source-{i}").select_option(claim["source"])
        page.locator(f"#reason-{i}").fill("QA evidence "+str(i))
    page.locator("#dc-check").click()
    assert "12 / 12" in text(page,"dc-result")
    expect(page.locator(".dc-answer:visible")).to_have_count(6)
    page.locator("#reason-1").fill("QA changed")
    expect(page.locator(".dc-answer:visible")).to_have_count(0)
    assert "QA changed" in download(page,"dc-export",".md")
def numbers(page):
    t=payload(page,"nc-data")
    d=t["dataset"];a,b=d["completion"]
    ar=a["completed"]/a["enrolled"]*100
    br=b["completed"]/b["enrolled"]*100
    groups=d["survey"]["groups"];r=sum(g["respondents"] for g in groups)
    expected=[br,br-ar,(br-ar)/ar*100,sum(g["mean"]*g["respondents"] for g in groups)/r,d["survey"]["invited"]-r,r/d["survey"]["invited"]*100]
    for i,value in enumerate(expected):page.locator(f"#nc-q{i}").fill(f"{value:.4f}")
    page.locator("#nc-check").click()
    assert "6 / 6" in text(page,"nc-score")
    page.locator("#nc-q0").fill("invalid")
    page.locator("#nc-check").click()
    expect(page.locator("#nc-q0")).to_have_attribute("aria-invalid","true")
    page.locator("#nc-baseline").select_option("0")
    assert page.locator("#nc-bar-a").evaluate("(e)=>e.style.width")=="60%"
    assert page.locator("#nc-bar-b").evaluate("(e)=>e.style.width")=="75%"
    assert "0%" in text(page,"nc-axis-start")
    page.locator("#nc-conclusion").fill("QA conclusion")
    assert "QA conclusion" in download(page,"nc-export",".md")
def credits(page):
    t=payload(page,"nc-data")
    for key in ("tool","model","settings","task","date","source","change"):
        loc=page.locator("#cr-"+key)
        if loc.evaluate("(e)=>e.tagName")== "SELECT":
            loc.select_option(index=1)
        elif loc.get_attribute("type")=="date":
            loc.fill("2026-12-10")
        else:loc.fill("QA "+key)
    page.locator("#cr-unit").select_option("credits")
    page.locator("#cr-mode").select_option("used")
    for run,before,after in (("a","10","30"),("b","30","40")):
        page.locator(f"#cr-{run}-material").fill("QA sample")
        page.locator(f"#cr-{run}-before").fill(before)
        page.locator(f"#cr-{run}-after").fill(after)
        for i in range(3):page.locator(f"#cr-{run}-q{i}").select_option("pass")
    page.locator("#cr-same").check()
    page.locator("#cr-compare").click()
    result=text(page,"cr-result")
    assert "20" in result and "10" in result and "50" in result
    assert t["ui"]["qualityPass"] in result
    page.locator("#cr-b-after").fill("1")
    page.locator("#cr-compare").click()
    assert t["ui"]["reset"] in text(page,"cr-result")
    assert download(page,"cr-export",".md")
def context(page):
    fields={key:"QA "+key for key in KEYS}
    for key,value in fields.items():page.locator("#pc-"+key).fill(value)
    page.locator("#pc-check").click()
    t=payload(page,"pc-data")
    expect(page.locator("#pc-status")).to_have_text(t["ui"]["complete"])
    out=json.loads(download(page,"pc-json",".json"))
    assert out["fields"]==fields and out["format"]=="manzo-project-context"
    altered=dict(out,fields=dict(fields,goal="QA imported"))
    page.locator("#pc-file").set_input_files({"name":"qa.json","mimeType":"application/json","buffer":json.dumps(altered).encode()})
    expect(page.locator("#pc-goal")).to_have_value("QA imported")
    page.locator("#pc-undo").click()
    expect(page.locator("#pc-goal")).to_have_value(fields["goal"])
    assert fields["goal"] in download(page,"pc-md",".md")
    page.locator("#pc-file").set_input_files({"name":"invalid.json","mimeType":"application/json","buffer":b'{"invalid":true}'})
    expect(page.locator("#pc-status")).to_have_text(t["ui"]["importError"])
    expect(page.locator("#pc-goal")).to_have_value(fields["goal"])
def main():
    OUT.mkdir(exist_ok=True)
    tests={"document-literacy":docs,"numbers-charts":numbers,"credits-formats":credits,"project-context":context}
    total=0
    with sync_playwright() as p:
        browser=p.chromium.launch()
        for locale in ("it","en","es"):
            for row in inventory(locale):
                if row["id"] not in tests:continue
                for width,height in ((1440,900),(375,812)):
                    page=browser.new_page(viewport={"width":width,"height":height},accept_downloads=True)
                    errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
                    open_page(page,row)
                    tests[row["id"]](page)
                    assert not errors,(locale,row["id"],errors)
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+2")
                    page.screenshot(path=str(OUT/f"interactive-lab-{locale}-{row['id']}-{width}.png"))
                    page.close();total+=1
        browser.close()
    assert total==24,total
    print(f"PASS T05 Interactive Lab: {total} page/viewport checks, real assessment, arithmetic, charts, A/B log and local file round-trip")
if __name__=="__main__":
    main()
