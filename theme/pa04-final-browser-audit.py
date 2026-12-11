#!/usr/bin/env python3
"""PA04 final-site audit. No external requests or automated WCAG certification.
All 90 native course/unit pages, two partial companions, 3 Academy and 3 Home pages.
Functional blockers fail the job; accessibility/semantic observations remain explicit.
"""
import argparse,asyncio,csv,json
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse
from playwright.async_api import async_playwright
from pedagogical_structure import BLOCKS

BASE="http://127.0.0.1:8765/manzo-ai/"
VIEWPORTS=(("mobile",390,900),("desktop",1440,1000))
AX_ROLES={"button","link","textbox","searchbox","combobox","listbox","checkbox","radio","spinbutton","slider","switch"}
LANGS=("it","en","es")
HUB={"it":"it/academy","en":"en/academy","es":"es/academia"}
def targets(report):
    result=[]
    for group,kind in (("native_targets","course"),("supporting_units","unit"),("partial_companions","partial")):
        result.extend(dict(route=x["route"],lang=x["native_locale"],kind=kind,id=x.get("id","teaching-companion")) for x in report[group])
    for lang in LANGS:
        result.extend([dict(route=HUB[lang],lang=lang,kind="academy",id="academy"),dict(route=lang,lang=lang,kind="home",id="home")])
    assert len(result)==98 and len({r["route"] for r in result})==98
    return result
async def inspect(browser,entry,viewport):
    label,width,height=viewport
    result={**entry,"viewport":label,"width":width,"blockers":[],"observations":[]}
    context=await browser.new_context(viewport={"width":width,"height":height},reduced_motion="reduce")
    page=await context.new_page();errors=[];failed=[];external=set()
    page.on("pageerror",lambda e:errors.append(str(e)))
    def response(r):
        if r.url.startswith(BASE) and r.status>=400:failed.append(str(r.status)+" "+r.url)
    page.on("response",response)
    async def route_request(route):
        u=urlparse(route.request.url)
        if u.scheme in ("http","https") and u.netloc!="127.0.0.1:8765": 
            external.add(u.netloc);await route.abort()
        else:await route.continue_()
    await context.route("**/*",route_request)
    try:
        response=await page.goto(BASE+entry["route"]+"/",wait_until="load",timeout=30000)
        if response is None or response.status!=200:result["blockers"].append("PAGE_HTTP_STATUS")
        await page.locator("h1").first.wait_for(state="visible",timeout=5000)
        data=await page.evaluate("""() => {
            const visible = el => !!(el.getClientRects().length && getComputedStyle(el).visibility!=='hidden' && !el.closest('[hidden]'));
            const heads=[...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].filter(visible);
            const jumps=[];for(let i=1;i<heads.length;i++){let a=+heads[i-1].tagName.slice(1),b=+heads[i].tagName.slice(1);if(b>a+1)jumps.push(heads[i].textContent.trim().slice(0,100))}
            const blocks=[...document.querySelectorAll('[data-ma-pedagogy-block]')].map(e=>({role:e.dataset.maPedagogyBlock,visible:visible(e),text:e.textContent.trim().length}));
            return {lang:document.documentElement.lang,h1:document.querySelectorAll('h1').length,main:document.querySelectorAll('main').length,
              scrollWidth:document.documentElement.scrollWidth,innerWidth:innerWidth,blocks,
              imagesWithoutAlt:[...document.querySelectorAll('img:not([alt])')].filter(visible).map(x=>x.getAttribute('src')),
              headingJumps:jumps,links:document.querySelectorAll('a[href]').length};
        }""")
        result["measurements"]=data
        if data["lang"] not in (entry["lang"],entry["lang"]+"-IT"):result["blockers"].append("LANGUAGE")
        if data["h1"]!=1:result["blockers"].append("H1_COUNT")
        if data["scrollWidth"]>data["innerWidth"]+2:result["blockers"].append("HORIZONTAL_OVERFLOW")
        if entry["kind"] in ("course","unit"):
            if tuple(x["role"] for x in data["blocks"])!=BLOCKS:result["blockers"].append("PEDAGOGY_SEQUENCE")
            if any(not x["visible"] or not x["text"] for x in data["blocks"]):result["blockers"].append("PEDAGOGY_BLOCK_HIDDEN_OR_EMPTY")
        if data["main"]!=1:result["observations"].append({"type":"MAIN_LANDMARK","count":data["main"]})
        if data["imagesWithoutAlt"]:result["observations"].append({"type":"IMAGE_ALT_MISSING","items":data["imagesWithoutAlt"]})
        if data["headingJumps"]:result["observations"].append({"type":"HEADING_JUMP","items":data["headingJumps"]})
        # Chromium accessibility tree, rather than a label-only heuristic.
        cdp=await context.new_cdp_session(page)
        tree=await cdp.send("Accessibility.getFullAXTree")
        unnamed=[{"role":n.get("role",{}).get("value"),"node":n.get("backendDOMNodeId")} for n in tree["nodes"] if not n.get("ignored") and n.get("role",{}).get("value") in AX_ROLES and not str(n.get("name",{}).get("value","")).strip()]
        if unnamed:result["observations"].append({"type":"AX_UNNAMED_INTERACTIVE","items":unnamed})
        if errors:result["blockers"].append("PAGE_JS_ERROR")
        if failed:result["blockers"].append("LOCAL_RESOURCE_HTTP_ERROR")
        result["page_errors"]=errors;result["failed_local_resources"]=failed;result["blocked_external_hosts"]=sorted(external)
    except Exception as exc:
        result["blockers"].append("AUDIT_EXECUTION_ERROR");result["error"]=str(exc)
    finally:
        await context.close()
    return result
async def main(report,out):
    entries=targets(report)
    async with async_playwright() as pw:
        browser=await pw.chromium.launch()
        sem=asyncio.Semaphore(5)
        async def bounded(entry,v):
            async with sem:return await inspect(browser,entry,v)
        results=await asyncio.gather(*(bounded(entry,v) for entry in entries for v in VIEWPORTS))
        await browser.close()
    counts=Counter(b for r in results for b in r["blockers"]);observations=Counter(o["type"] for r in results for o in r["observations"])
    summary={"route_count":len(entries),"viewport_checks":len(results),"functional_pass":sum(not r["blockers"] for r in results),"functional_fail":sum(bool(r["blockers"]) for r in results),"blocker_counts":dict(counts),"observation_counts":dict(observations),"scope":"Automated final candidate, Chromium desktop/mobile. External hosts blocked; no live source verification, manual accessibility, translation or learning effectiveness certification.","results":results}
    out.mkdir(parents=True,exist_ok=True)
    (out/"pa04-browser-audit.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    fields=["route","id","lang","kind","viewport","width","blockers","observations"]
    with (out/"pa04-browser-audit.csv").open("w",encoding="utf-8-sig",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=fields,delimiter=";");writer.writeheader()
        for row in results:
            record={k:row[k] for k in fields};record["blockers"]="; ".join(record["blockers"]);record["observations"]=json.dumps(record["observations"],ensure_ascii=False);writer.writerow(record)
    print("PA04",json.dumps({k:v for k,v in summary.items() if k!="results"},ensure_ascii=False))
    if counts:
        for r in results:
            if r["blockers"]:print("BLOCKER",r["route"],r["viewport"],r["blockers"],r.get("error",""),r.get("page_errors",[]),r.get("failed_local_resources",[]))
        raise SystemExit(1)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--map",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    asyncio.run(main(json.loads(a.map.read_text(encoding="utf-8")),a.output))
