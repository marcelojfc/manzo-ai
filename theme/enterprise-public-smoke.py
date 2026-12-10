#!/usr/bin/env python3
"""Verify the actual current-owner public artifact, not only the old repository build."""
from html.parser import HTMLParser
from urllib.request import Request,urlopen
from concurrent.futures import ThreadPoolExecutor
from enterprise_release import ROUTES,ready
from academy_catalog import HUBS,inventory,FOUNDATIONS
import json,time
BASE="https://marcelojfc.github.io/manzo-ai/"
class Page(HTMLParser):
    def __init__(self,body):
        super().__init__();self.tags=[];self.feed(body)
    def handle_starttag(self,tag,attrs):self.tags.append((tag,dict(attrs)))
    def get(self,tag,**attrs):return [a for t,a in self.tags if t==tag and all(a.get(k)==v for k,v in attrs.items())]
def check(task):
    lang,unit=task
    route=HUBS[lang] if unit=="academy" else ROUTES[lang]+(f"/unita{unit:02}" if unit else "")
    url=BASE+route+"/"
    try:
        req=Request(url,headers={"User-Agent":"MANZO-AI-Enterprise-Release-QA/1.0","Cache-Control":"no-cache"})
        with urlopen(req,timeout=20) as res:
            assert res.status==200 and res.geturl()==url
            p=Page(res.read().decode("utf-8"))
        assert p.get("html")[0]["lang"]==lang
        assert p.get("link",rel="canonical")==[{"rel":"canonical","href":url}]
        if unit=="academy":
            cards=[a for t,a in p.tags if t=="article" and "data-ma-resource-id" in a]
            ids=[a["data-ma-resource-id"] for a in cards]
            assert ids==[r["id"] for r in inventory(lang)],("public inventory",ids)
            assert ids[len(FOUNDATIONS)]=="enterprise-nervous-system"
            card=cards[len(FOUNDATIONS)]
            assert "ma-course-card" in card["class"].split()
            assert card.get("id")=="enterprise-nervous-system"
            assert p.get("a",href="/manzo-ai/"+ROUTES[lang]+"/")
        else:
            assert not any("noindex" in a.get("content","") for a in p.get("meta",name="robots"))
            alt={a["hreflang"]:a["href"] for a in p.get("link",rel="alternate")}
            assert all(alt[l]==BASE+ROUTES[l]+(f"/unita{unit:02}" if unit else "")+"/" for l in ROUTES)
            if unit:
                assert len([a for t,a in p.tags if t=="section" and a.get("class")=="ps-reading"])==6
                assert p.get("p",id="enx-contribution-status")
            else:
                assert len([a for t,a in p.tags if t=="a" and "ps-toc-card" in a.get("class","").split()])==4
                assert p.get("section",id="capstone",**{"data-enterprise-project":"v2"})
                assert not p.get("input",type="file")
                assert len([a for t,a in p.tags if t=="textarea" and a.get("id","").startswith("reflection-")])==5
        return {"url":url,"status":"PASS"}
    except Exception as e:return {"url":url,"status":"FAIL","reason":str(e)}
if __name__=="__main__":
    if not ready():raise SystemExit("Course release not authorized")
    tasks=[(l,n) for l in ROUTES for n in ("academy",None,1,2,3,4)]
    for attempt in range(1,9):
        with ThreadPoolExecutor(max_workers=6) as pool:results=list(pool.map(check,tasks))
        print(json.dumps({"attempt":attempt,"checks":results},ensure_ascii=False),flush=True)
        if all(r["status"]=="PASS" for r in results):
            print("ENTERPRISE LIVE PASS: 3 Academy inventories and 15 course pages");break
        if attempt==8:raise SystemExit("Public release not verified")
        time.sleep(10)
