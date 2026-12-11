#!/usr/bin/env python3
"""PA02: reconcile curated teaching map against the actual final published build.

Anchor presence verifies location, not instructional quality or equivalence of
translation. Never silently infer a case, mastery, storage or certification.
"""
import argparse
import csv
import hashlib
from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path
from academy_catalog import inventory, ROOT, LOCALES
from pedagogical_structure import BLOCKS

MODEL=json.loads((ROOT/"product/learning-experience/pedagogy-content-map.json").read_text(encoding="utf-8"))
RES=MODEL["resources"]

class Page(HTMLParser):
    def __init__(self,html):
        super().__init__(convert_charrefs=True)
        self.ids=set();self.lang="";self.blocks=[];self.headings=[];self.links=[];self.controls=Counter();self._heading=None;self._parts=[]
        self.feed(html)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="html":self.lang=a.get("lang","")
        if a.get("id"):self.ids.add(a["id"])
        if a.get("data-ma-pedagogy-block"):self.blocks.append(a["data-ma-pedagogy-block"])
        if tag in ("h1","h2","h3"):
            self._heading=(tag,a.get("id",""));self._parts=[]
        if tag=="a" and a.get("href"):self.links.append(a["href"])
        if tag in ("form","textarea","select","input","button"):self.controls[tag]+=1
    def handle_data(self,data):
        if self._heading:self._parts.append(data)
    def handle_endtag(self,tag):
        if self._heading and self._heading[0]==tag:
            self.headings.append({"tag":tag,"id":self._heading[1],"text":" ".join(" ".join(self._parts).split())})
            self._heading=None
def read(site,route):
    raw=(site/route/"index.html").read_bytes()
    return Page(raw.decode("utf-8")),hashlib.sha256(raw).hexdigest()

def validate():
    all_rows=inventory("it")
    if set(RES)!={r["id"] for r in all_rows}:raise ValueError("PA02 inventory drift")
    profiles=Counter(r["profile"] for r in RES.values())
    if profiles!=Counter({"L":7,"A":16,"B":2}):raise ValueError("Pedagogical profiles drift")
    if sum(r["stage"]=="PA01_STRUCTURAL_PASS" for r in RES.values())!=2:raise ValueError("Pilot drift")
    required={"goal","scenario","method","artifact","assessment","gap","publisher","anchors","limitations"}
    for id,r in RES.items():
        if not required<=r.keys() or not all(r[k] for k in required):raise ValueError("Incomplete map "+id)
        for key in ("publisher","localized_publisher","source_archive"):
            if key in r and not (ROOT/r[key]).is_file():raise ValueError("Missing publisher "+r[key])
        if not {"case","sequence","practice","closure"}<=r["anchors"].keys():raise ValueError("Missing anchor roles "+id)
        if r["stage"] not in ("PA01_STRUCTURAL_PASS","PA02_MAPPED_NOT_STANDARDIZED","PA03_STRUCTURAL_PASS"):raise ValueError("Invalid status "+id)
    return all_rows,profiles

def audit(site,output):
    rows,profiles=validate()
    target_records=[];unique={};companion_records=[];supporting=[]
    for locale in LOCALES:
        for row in inventory(locale):
            id=row["id"];r=RES[id];lang=row["language"];route=row["route"]
            if route not in unique:
                page,hash_=read(site,route)
                if page.lang!=lang:raise RuntimeError("Incorrect target language: "+route)
                anchors=r.get("locale_anchors",{}).get(lang,r["anchors"])
                missing=[role+":"+anchor for role,refs in anchors.items() for anchor in refs if anchor not in page.ids]
                if missing:raise RuntimeError("PA02 evidence anchors changed: "+route+" "+", ".join(missing))
                h1=[h["text"] for h in page.headings if h["tag"]=="h1"]
                if len(h1)!=1:raise RuntimeError("Missing or repeated H1 "+route)
                if r["stage"] in ("PA01_STRUCTURAL_PASS","PA03_STRUCTURAL_PASS") and tuple(page.blocks)!=BLOCKS:
                    raise RuntimeError("Pilot standard regressed: "+route)
                unique[route]={"id":id,"route":route,"native_locale":lang,"h1":h1[0],"sha256":hash_,"anchors":anchors,"pedagogy_blocks":page.blocks,"headings":page.headings,"controls":dict(page.controls),"external_http_links":len(set(a for a in page.links if a.startswith(("https://","http://")) and "github.io/manzo-ai/" not in a)),"external_http_urls":sorted(set(a for a in page.links if a.startswith(("https://","http://")) and "github.io/manzo-ai/" not in a))}
            target_records.append({"id":id,"catalogue_locale":locale,"native_locale":lang,"route":route,"stage":r["stage"]})
    for lang,route in RES["teaching"]["companions"].items():
        page,hash_=read(site,route)
        if page.lang!=lang or not {"module-"+str(i) for i in range(1,6)}|{"slides"}<=page.ids:raise RuntimeError("Teaching companion drift: "+route)
        companion_records.append({"route":route,"native_locale":lang,"sha256":hash_,"scope":"PARTIAL_READINGS_AND_SLIDES_ONLY","headings":page.headings})
    # Audit supporting unit targets explicitly: 12 Enterprise and 5 Italian
    # Teaching Lab modules. Do not count them as separate Academy resources.
    for row in target_records:
        if row["id"]=="enterprise-nervous-system":
            for n in range(1,5):
                route=row["route"]+f"/unita{n:02}"
                page,hash_=read(site,route)
                if page.lang!=row["native_locale"] or tuple(page.blocks)!=BLOCKS:raise RuntimeError("Unit pilot drift "+route)
                supporting.append({"id":row["id"],"route":route,"native_locale":page.lang,"sha256":hash_,"scope":"PA01_UNIT","headings":page.headings,"pedagogy_blocks":page.blocks})
    teaching=next(x for x in target_records if x["id"]=="teaching" and x["catalogue_locale"]=="it")
    for n in range(1,6):
        route=teaching["route"]+f"/modulo-{n:02}"
        page,hash_=read(site,route)
        if page.lang!="it":raise RuntimeError("Teaching module language drift "+route)
        migrated=RES["teaching"]["stage"]=="PA03_STRUCTURAL_PASS"
        if migrated and tuple(page.blocks)!=BLOCKS:raise RuntimeError("Teaching module six-block drift "+route)
        supporting.append({"id":"teaching","route":route,"native_locale":"it","sha256":hash_,"scope":"PA03_NATIVE_MODULE" if migrated else "PA02_MODULE_NOT_STANDARDIZED","headings":page.headings,"pedagogy_blocks":page.blocks})
    if len(target_records)!=75 or len(unique)!=73 or len(supporting)!=17 or len(companion_records)!=2:raise RuntimeError("PA02 target counts drift")
    report={"baseline":MODEL["baseline"],"scope":MODEL["scope"],"profiles":dict(profiles),"catalogue_cards":target_records,"native_targets":list(unique.values()),"supporting_units":supporting,"partial_companions":companion_records,"resources":RES}
    output.mkdir(parents=True,exist_ok=True)
    (output/"pedagogy-content-map.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    fields=["id","title","format","profile","wave","stage","goal","scenario","method","artifact","assessment","gap","publisher","localized_publisher","source_archive","limitations","it_route","en_route","es_route","native_editions","anchors_it","anchors_en","anchors_es"]
    with (output/"pedagogy-register.csv").open("w",encoding="utf-8-sig",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=fields,delimiter=";");writer.writeheader()
        for row in rows:
            id=row["id"];r=RES[id];d={k:r.get(k,"") for k in fields}
            d.update(id=id,title=row["title"],format=row["kind_key"])
            records=[x for x in target_records if x["id"]==id]
            for x in records:
                loc=x["catalogue_locale"];d[loc+"_route"]=x["route"]
                d["anchors_"+loc]=json.dumps(unique[x["route"]]["anchors"],ensure_ascii=False)
            d["native_editions"]=len({x["native_locale"] for x in records})
            writer.writerow(d)
    print(f"PASS PA02: {len(RES)} mapped resources; {len(target_records)} cards, {len(unique)} native targets, {len(supporting)} unit pages, {len(companion_records)} partial companions; {sum(r['stage']=='PA01_STRUCTURAL_PASS' for r in RES.values())} pilots, {sum(r['stage']=='PA03_STRUCTURAL_PASS' for r in RES.values())} migrated, {sum(r['stage']=='PA02_MAPPED_NOT_STANDARDIZED' for r in RES.values())} mapped not standardized")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--site",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args();audit(a.site,a.output)
