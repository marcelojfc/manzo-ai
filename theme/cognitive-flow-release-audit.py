#!/usr/bin/env python3
"""Release evidence: axe WCAG A/AA checks, real viewport screenshots and local metrics.
No live accounts, external requests or production deployment.
"""
import json, os
from pathlib import Path
from playwright.sync_api import sync_playwright
from academy_catalog import inventory,HUBS
BASE="http://127.0.0.1:8765/manzo-ai"
OUT=Path("home-magic-v2-qa")
TAGS=["wcag2a","wcag2aa","wcag21a","wcag21aa","wcag22aa"]
SAMPLE={"intro","document-literacy","numbers-charts","credits-formats","project-context","human-intelligence-lab","enterprise-nervous-system","technical-prompts"}
def run():
    OUT.mkdir(exist_ok=True)
    records=[]
    with sync_playwright() as p:
        browser=p.chromium.launch()
        for loc in ("it","en","es"):
            rows=[("home",loc),("academy",HUBS[loc])]+[(r["id"],r["route"]) for r in inventory(loc) if r["id"] in SAMPLE]
            for label,route in rows:
                for width,height in ((1440,900),(375,812)):
                    page=browser.new_page(viewport={"width":width,"height":height},reduced_motion="reduce")
                    errors=[]
                    page.on("pageerror",lambda e: errors.append(str(e)))
                    page.route("**/*",lambda req:req.continue_() if req.request.url.startswith(BASE+"/") or req.request.url.startswith("data:") else req.abort())
                    rec={"locale":loc,"resource":label,"route":route,"width":width,"errors":errors}
                    try:
                        response=page.goto(f"{BASE}/{route}/",wait_until="load",timeout=30000)
                        rec["http_status"]=response.status if response else None
                        page.evaluate("document.fonts.ready")
                        page.evaluate("window.scrollTo(0,0)")
                        page.add_script_tag(path=os.environ["CF_AXE_PATH"])
                        audit=page.evaluate("(tags)=>axe.run(document,{runOnly:{type:'tag',values:tags}})",TAGS)
                        rec["violations"]=[{"id":v["id"],"impact":v["impact"],"help":v["help"],"nodes":[{"target":n["target"],"failure":n.get("failureSummary")} for n in v["nodes"]]} for v in audit["violations"]]
                        rec["incomplete"]=[{"id":v["id"],"nodes":len(v["nodes"])} for v in audit["incomplete"]]
                        rec["overflow"]=page.evaluate("document.documentElement.scrollWidth>innerWidth+2")
                        rec["metrics"]=page.evaluate("""()=>{
                          const nav=performance.getEntriesByType('navigation')[0];
                          const resources=performance.getEntriesByType('resource').filter(r=>r.name.startsWith(location.origin));
                          return {domContentLoadedMs:Math.round(nav.domContentLoadedEventEnd),loadMs:Math.round(nav.loadEventEnd),
                            localTransferBytes:resources.reduce((n,r)=>n+(r.transferSize||0),nav.transferSize||0),
                            localResourceCount:resources.length};
                        }""")
                        # Capture the initial viewport, never a full-page screenshot at a
                        # scrolled sticky-header position.
                        page.evaluate("window.scrollTo({top:0,left:0,behavior:'instant'})")
                        if label in ("home","academy","intro"):
                            rec["navigation"]=page.evaluate("""()=>{
                              const rail=document.querySelector('#rail.rail');
                              const bar=document.querySelector('.manzo-mobile-bar');
                              const h=document.querySelector('h1');
                              const desktop=innerWidth>760;
                              if(desktop){
                                if(!rail||!h)return {valid:false,reason:'missing rail or heading'};
                                const r=rail.getBoundingClientRect(),s=getComputedStyle(rail);
                                const main=document.querySelector('main');
                                const m=main?.getBoundingClientRect();
                                return {valid:r.width>0&&r.left>=-1&&r.right<=innerWidth+1&&
                                  Number.parseFloat(s.borderTopLeftRadius)>=20&&(!m||m.left>=r.right-2),
                                  radius:s.borderTopLeftRadius,railRight:r.right,mainLeft:m?.left};
                              }
                              if(!bar||!h)return {valid:false,reason:'missing bar or heading'};
                              const a=bar.getBoundingClientRect(),b=h.getBoundingClientRect();
                              return {valid:scrollY<=1&&a.width>0&&a.left>=-1&&a.right<=innerWidth+1&&
                                  b.top>=a.bottom-2,scrollY:scrollY,barBottom:a.bottom,titleTop:b.top};
                            }""")
                        page.screenshot(path=str(OUT/f"rc-{loc}-{label}-{width}.png"))
                    except Exception as e:
                        rec["audit_error"]=str(e)
                    finally:
                        records.append(rec);page.close()
                        print(f"AUDIT {loc} {label} {width}: {len(rec.get('violations',[]))} findings; error={rec.get('audit_error','none')}",flush=True)
                        (OUT/"release-audit.json").write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding="utf-8")
        browser.close()
    blockers=[r for r in records if r.get("audit_error") or r.get("http_status")!=200 or r.get("overflow") or r["errors"] or any(v["impact"] in ("critical","serious") for v in r.get("violations",[])) or ("navigation" in r and not r["navigation"].get("valid"))]
    summary={"checks":len(records),"blocked":len(blockers),"violations":sum(len(r.get("violations",[])) for r in records),"manual_review_required":True,"performance_scope":"local Chromium; not production Core Web Vitals"}
    (OUT/"release-summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print("Cognitive Flow release audit:",json.dumps(summary))
    if blockers:raise SystemExit(1)
if __name__=="__main__":run()
