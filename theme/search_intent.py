"""SG02: authored search intents, truthful metadata and source-grounded answers.

No keyword stuffing, generated routes, new CSS, simulated metrics or FAQ schema.
The 75 localized intents resolve to 73 native resources + two reading companions.
"""
from functools import lru_cache
from html import escape, unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re

BASE="https://marcelojfc.github.io/manzo-ai/"
ROOT=Path(__file__).resolve().parents[1]
COMPANIONS={"en":"en/learning/ai-teaching-lab-reading","es":"es/formacion/ai-teaching-lab-lecturas"}
LABELS={"it":"Approfondisci il metodo","en":"Explore the method","es":"Consulta el método"}
SCHEMA=re.compile(r'(<script\b(?=[^>]*\btype\s*=\s*["\']application/ld\+json["\'])[^>]*>)(.*?)(</script\s*>)',re.I|re.S)
class Structure(HTMLParser):
    def __init__(self,html):
        super().__init__();self.ids=[];self.lang="";self.private=False;self.feed(html)
    def handle_starttag(self,tag,attributes):
        a=dict(attributes)
        if "id" in a:self.ids.append(a["id"])
        if tag=="html":self.lang=a.get("lang","").split("-")[0]
        if tag=="meta" and a.get("name","").lower() in ("robots","googlebot") and "noindex" in a.get("content","").lower():self.private=True

@lru_cache(maxsize=1)
def plan():
    from academy_catalog import inventory, PATH_BY_ID, LOCALES
    data=json.loads((ROOT/"product/learning-experience/search-intent.json").read_text(encoding="utf-8"))
    cfg=data["resources"]
    if data["version"]!=1 or set(cfg)!=set(PATH_BY_ID):raise RuntimeError("SG02 identity coverage")
    result={};titles=set();queries=set()
    for locale in LOCALES:
        for row in inventory(locale):
            rid=row["id"]
            if set(cfg[rid])!=set(LOCALES):raise RuntimeError("SG02 locale coverage "+rid)
            entry=dict(cfg[rid][locale])
            companion=rid=="teaching" and locale in COMPANIONS
            if companion:
                if entry.get("scope")!="reading_companion":raise RuntimeError("SG02 false Teaching Lab parity")
                route=COMPANIONS[locale]
                description=entry["description"]
            else:
                if row["language"]!=locale or entry.get("scope"):raise RuntimeError("SG02 native locale mismatch")
                route=row["route"]
                description=row["summary"]
            if not (1<=len(entry["title"])<=70 and 100<=len(description)<=160) or entry["title"] in titles or entry["query"] in queries:
                raise RuntimeError("SG02 invalid/duplicate title, description or intent "+rid+"/"+locale)
            titles.add(entry["title"]);queries.add(entry["query"])
            if route in result:raise RuntimeError("SG02 duplicate target "+route)
            if "answer" in entry and (not entry["answer"]["question"].endswith("?") or not entry["answer"]["text"].strip() or not re.fullmatch(r"[A-Za-z0-9_-]+",entry["answer"]["anchor"])):raise RuntimeError("SG02 invalid answer")
            result[route]=dict(entry,id=rid,locale=locale,route=route,description=description,
                               outcome=row["outcome"] if not companion else None,companion=companion)
    return result

def set_meta(html,attr,key,value):
    pattern=r'<meta\b(?=[^>]*\b'+attr+r'\s*=\s*["\']'+re.escape(key)+r'["\'])[^>]*>'
    tag='<meta '+attr+'="'+key+'" content="'+escape(value,quote=True)+'">'
    matches=list(re.finditer(pattern,html,re.I))
    if len(matches)>1:raise RuntimeError("SG02 duplicated metadata "+key)
    if matches:return re.sub(pattern,lambda _:tag,html,count=1,flags=re.I)
    return html.replace("</head>",tag+"</head>",1)

def apply(html,entry):
    """Patch one published target; original body bytes retained except one visible paragraph."""
    structure=Structure(html)
    if structure.private or structure.lang!=entry["locale"]:raise RuntimeError("SG02 invalid public target "+entry["route"])
    head,sep,body=html.partition("</head>")
    if not sep or len(re.findall(r'<title\b[^>]*>.*?</title>',head,re.I|re.S))!=1:raise RuntimeError("SG02 invalid head")
    head=head+"</head>"
    head=re.sub(r'<title\b[^>]*>.*?</title>',lambda _: "<title>"+escape(entry["title"])+"</title>",head,count=1,flags=re.I|re.S)
    for attr,key,val in (("name","description",entry["description"]),("property","og:title",entry["title"]),("property","og:description",entry["description"]),("name","twitter:title",entry["title"]),("name","twitter:description",entry["description"])):
        head=set_meta(head,attr,key,val)
    canonical=BASE+entry["route"]+"/";updated=0
    def sync(m):
        nonlocal updated
        data=json.loads(m[2])
        if data.get("url")!=canonical or data.get("@type") not in ("Course","LearningResource","Article","WebPage"):return m[0]
        data["description"]=entry["description"]
        data.setdefault("publisher",{"@id":BASE+"#organization"})
        if entry["outcome"] and data["@type"] in ("Course","LearningResource"):data.setdefault("teaches",entry["outcome"])
        updated+=1
        return m[1]+json.dumps(data,ensure_ascii=False).replace("<","\\u003c")+m[3]
    head=SCHEMA.sub(sync,head)
    if updated!=1:raise RuntimeError("SG02 expected one primary resource schema "+canonical)
    answer=entry.get("answer")
    if answer:
        if structure.ids.count(answer["anchor"])!=1:raise RuntimeError("SG02 missing evidence anchor "+canonical)
        paragraph='<p data-ma-search-answer="1"><strong>'+escape(answer["question"])+'</strong> '+escape(answer["text"])+' <a href="#'+answer["anchor"]+'">'+LABELS[entry["locale"]]+'</a></p>'
        if body.count('data-ma-search-answer="1"')>1:raise RuntimeError("SG02 duplicate answer "+canonical)
        if 'data-ma-search-answer="1"' in body:
            if paragraph not in body:raise RuntimeError("SG02 stale answer "+canonical)
        else:
            # Put the answer in the existing case section, after transparency
            # and before readings, never in the hero or the Home.
            opening=re.search(r'<section\b(?=[^>]*\bdata-ma-pedagogy-block="case")[^>]*>',body,re.I)
            if not opening:raise RuntimeError("SG02 case block missing "+canonical)
            # All seven selected course families have a native case H2.
            match=re.match(r'(?:\s*<div\b[^>]*>)*\s*<h2\b[^>]*>.*?</h2>',body[opening.end():],re.I|re.S)
            if not match:raise RuntimeError("SG02 case heading missing "+canonical)
            offset=opening.end()+match.end()
            body=body[:offset]+paragraph+body[offset:]
    return head+body

def audit(site):
    entries=plan();records=[]
    for route,entry in entries.items():
        path=site/route/"index.html"
        if not path.is_file():raise RuntimeError("SG02 target missing "+route)
        original=path.read_text(encoding="utf-8")
        if apply(original,entry)!=original:raise RuntimeError("SG02 candidate not synchronized "+route)
        records.append({"url":BASE+route+"/","resource":entry["id"],"locale":entry["locale"],"scope":"reading_companion" if entry["companion"] else "native_resource","query_hypothesis":entry["query"],"title":entry["title"],"description":entry["description"],"answer_anchor":entry.get("answer",{}).get("anchor"),"rank":None,"volume":None,"ai_citations":None})
    return {"targets":len(records),"native_resources":sum(r["scope"]=="native_resource" for r in records),"reading_companions":sum(r["scope"]=="reading_companion" for r in records),"answer_blocks":sum(bool(r["answer_anchor"]) for r in records),"scope":"Editorial query hypotheses and local rendered evidence only; not traffic, volume, rankings or AI citations.","pages":records}
