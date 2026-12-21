#!/usr/bin/env python3
"""Read-only, bounded public HTTP probe, not a search engine index test.

Run from a normal networked CI runner. Fetch only the MANZO project and the
host's robots/sitemap. Never use authentication, spoof crawler identity, submit
URLs or collect personal data. Network failure is distinct from a page failure.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib import request,error,robotparser
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
from search_intent import plan,BASE
HOST="https://marcelojfc.github.io/"
UA="MANZO-AI-Public-Discovery-Audit/1.0"
NS="{http://www.sitemaps.org/schemas/sitemap/0.9}"
AGENTS=("Googlebot","bingbot","OAI-SearchBot","ChatGPT-User","GPTBot","Google-Extended","PerplexityBot","Claude-SearchBot","ClaudeBot")
HUBS=("it/","en/","es/","it/academy/","en/academy/","es/academia/")
LIMIT=2_000_000

class PublicRedirect(request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        if not newurl.startswith(BASE) and newurl not in (HOST+"robots.txt",HOST+"sitemap.xml"):
            raise error.HTTPError(newurl,code,"Outside audit scope",headers,fp)
        return super().redirect_request(req,fp,code,msg,headers,newurl)

def fetch(url):
    record={"url":url,"http":None,"final_url":None,"error":None}
    try:
        if not url.startswith(BASE) and url not in (HOST+"robots.txt",HOST+"sitemap.xml"):
            raise ValueError("outside project")
        opener=request.build_opener(PublicRedirect())
        req=request.Request(url,headers={"User-Agent":UA,"Accept":"text/html,application/xml,text/xml,text/plain;q=0.9,*/*;q=0.1"})
        with opener.open(req,timeout=12) as response:
            raw=response.read(LIMIT+1)
            if len(raw)>LIMIT:raise ValueError("response exceeds bound")
            record.update(http=response.status,final_url=response.geturl(),content_type=response.headers.get("Content-Type",""),x_robots=response.headers.get("X-Robots-Tag",""),sha256=sha256(raw).hexdigest())
            return record,raw.decode("utf-8-sig",errors="replace")
    except error.HTTPError as ex:
        record.update(http=ex.code,final_url=ex.geturl(),error="HTTP "+str(ex.code))
    except (OSError,ValueError,error.URLError) as ex:
        record["error"]=type(ex).__name__+": "+str(ex)[:250]
    return record,None

class Page(HTMLParser):
    def __init__(self,body):
        super().__init__();self.canonical=[];self.lang="";self.noindex=False;self.h1=0;self.answers=0;self.description=False;self.feed(body)
    def handle_starttag(self,tag,attributes):
        a=dict(attributes)
        if tag=="html":self.lang=a.get("lang","").split("-")[0]
        if tag=="link" and a.get("rel","").lower()=="canonical":self.canonical.append(a.get("href"))
        if tag=="meta" and a.get("name","").lower() in ("robots","googlebot","bingbot") and "noindex" in a.get("content","").lower():self.noindex=True
        if tag=="meta" and a.get("name","").lower()=="description" and a.get("content","").strip():self.description=True
        if tag=="h1":self.h1+=1
        if a.get("data-ma-search-answer")=="1":self.answers+=1

def inspect_page(url):
    record,body=fetch(url)
    if body is None:
        record["result"]="HTTP_ERROR" if record["http"] is not None else "UNAVAILABLE"
        return record
    page=Page(body)
    lang=url[len(BASE):].split("/")[0]
    noindex=page.noindex or "noindex" in record["x_robots"].lower()
    record.update(canonical=page.canonical,lang=page.lang,noindex=noindex,h1=page.h1,description=page.description,answer_blocks=page.answers)
    record["result"]="PASS" if record["http"]==200 and record["final_url"]==url and page.canonical==[url] and (lang=="" or lang==page.lang) and not noindex and page.h1==1 and page.description else "REVIEW"
    return record

def xml_locs(text,kind):
    root=ET.fromstring(text)
    if root.tag!=NS+kind:raise ValueError("unexpected sitemap root")
    return [x.text for x in root.findall(".//"+NS+"loc") if x.text]

def main(output):
    intents=plan()
    targets=sorted({BASE+route+"/" for route,entry in intents.items() if entry.get("answer") or entry["companion"]}|{BASE+h for h in HUBS}|{BASE})
    records={}
    for name,url in (("robots",HOST+"robots.txt"),("host_sitemap",HOST+"sitemap.xml"),("project_sitemap",BASE+"sitemap.xml"),("language_index",BASE+"sitemap-index.xml")):
        record,body=fetch(url)
        records[name]=record
        if body is None:continue
        try:
            if name=="robots":
                # robotparser is used only for the simple rules it can faithfully interpret.
                # Complex wildcard/group precedence requires manual evaluation.
                parser=robotparser.RobotFileParser();parser.parse(body.splitlines())
                complex_policy=any(re.search(r"[*$]",line.split(":",1)[1]) for line in body.splitlines() if re.match(r"(?i)^\s*(allow|disallow)\s*:",line))
                record["policy_scope"]="manual_review_required" if complex_policy else "simple_robots_rules_only"
                record["rules"]=body[:10000]
                record["agent_path_checks"]=None if complex_policy else {agent:all(parser.can_fetch(agent,url) for url in targets) for agent in AGENTS}
            else:
                urls=xml_locs(body,"urlset" if name=="project_sitemap" else "sitemapindex")
                record.update(loc_count=len(urls),unique_count=len(set(urls)))
                if name=="host_sitemap":record["includes_project"]=BASE+"sitemap.xml" in urls
                if name=="project_sitemap":record.update(in_project=all(u.startswith(BASE) for u in urls),missing_sample=sorted(set(targets)-set(urls)))
                if name=="language_index":record["languages"]=urls
        except (ValueError,ET.ParseError) as ex:
            record["error"]="Parse error: "+str(ex)
    with ThreadPoolExecutor(max_workers=4) as pool:
        pages=list(pool.map(inspect_page,targets))
    # This file was found in the prior production artifact. Presence is not account ownership.
    verification,body=fetch(BASE+"googlee8540704606dd6ec.html")
    verification["matches_expected_public_file"]=bool(body and body.strip()=="google-site-verification: googlee8540704606dd6ec.html" and verification["http"]==200)
    result={"schema":1,"observed_at":datetime.now(timezone.utc).isoformat(),"scope":"Current public production, not unmerged candidate; sample only; not indexing, rankings, crawler authentication, traffic or AI citations.","network":records,"verification":verification,"sample_count":len(pages),"counts":{k:sum(p["result"]==k for p in pages) for k in ("PASS","REVIEW","HTTP_ERROR","UNAVAILABLE")},"pages":pages,"search_console":None,"bing_index":None,"ai_mentions":None,"ai_citations":None}
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("SG03 "+json.dumps({k:v for k,v in result.items() if k not in ("pages",)},ensure_ascii=False))

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);main(p.parse_args().output)
