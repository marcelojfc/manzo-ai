#!/usr/bin/env python3
"""Original document-literacy course: 3 full locales, fictional dossier, evidence work."""
from __future__ import annotations
import argparse
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import shutil
import zipfile

ROOT=Path(__file__).resolve().parent.parent
SOURCE=ROOT/'editorial/learning/document-literacy'
BASE='/manzo-ai/'
ROUTES={'it':'it/formazione/leggere-verificare-documenti-ia','en':'en/learning/read-verify-documents-ai','es':'es/formacion/leer-verificar-documentos-ia'}
HUBS={'it':'it/academy','en':'en/academy','es':'es/academia'}
SOURCES=('https://www.w3.org/WAI/WCAG22/Techniques/pdf/PDF7','https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence','https://www.unesco.org/en/articles/guidance-generative-ai-education-and-research')

def e(value):return escape(str(value),quote=True)
def safe_json(value):return json.dumps(value,ensure_ascii=False).replace('<','\\u003c')

def load(locale):
    t=json.loads((SOURCE/(locale+'.json')).read_text(encoding='utf-8'))
    if len(t['units'])!=6 or len(t['documents'])!=3 or len(t['claims'])!=6 or len(t['rubric'])!=4:
        raise ValueError('Incomplete course: '+locale)
    for unit in t['units']:
        if len(unit['paragraphs'])!=3 or any(len(p)<100 for p in unit['paragraphs']) or not unit.get('output'):
            raise ValueError('Incomplete reading: '+locale+' '+unit['title'])
    if [c['status'] for c in t['claims']]!=['supported','contradicted','supported','contradicted','missing','missing']:
        raise ValueError('Claim parity changed: '+locale)
    return t

def options(values,label):
    return '<option value="">'+e(label)+'</option>'+''.join(f'<option value="{e(k)}">{e(v)}</option>' for k,v in values.items())

def page(locale,t):
    u=t['ui'];url='https://marcelojfc.github.io'+BASE+ROUTES[locale]+'/'
    alternate=''.join(f'<link rel="alternate" hreflang="{lang}" href="https://marcelojfc.github.io{BASE}{route}/">' for lang,route in ROUTES.items())
    languages=''.join(f'<a href="{BASE}{route}/" lang="{lang}" hreflang="{lang}"'+(' aria-current="page"' if lang==locale else '')+f'>{lang.upper()}</a>' for lang,route in ROUTES.items())
    nav=''.join(f'<a href="#{anchor}">{e(u[key])}</a>' for anchor,key in (('path','path'),('dossier','documents'),('assessment','lab')))
    toc=''.join(f'<a href="#unit-{i}" data-open-unit="unit-{i}"><span>{i:02}</span>{e(unit["title"])}</a>' for i,unit in enumerate(t['units'],1))
    units=[]
    for i,unit in enumerate(t['units'],1):
        next_reading=f'<a href="#unit-{i+1}" data-open-unit="unit-{i+1}">{e(u["next"])}</a>' if i<6 else f'<a href="#assessment">{e(u["lab"])}</a>'
        units.append(f'''<details class="dc-unit" id="unit-{i}" {'open' if i==1 else ''}><summary><span>{i:02}</span><h3>{e(unit['title'])}</h3></summary><div class="dc-reading" data-ma-pedagogy-reading="{i}"><p class="dc-goal"><strong>{e(u['goal'])}:</strong> {e(unit['goal'][0].lower()+unit['goal'][1:])}</p><p><strong>{e(u['method'])}</strong></p>{''.join('<p>'+e(p)+'</p>' for p in unit['paragraphs'])}<aside class="dc-task"><h4>{e(u['try'])}</h4><p>{e(unit['task'])}</p><p><strong>{e(u['output'])}:</strong> {e(unit['output'])}</p><p>{e(u['before'])}</p><button type="button" class="dc-button dc-outline" data-dc-consult hidden>{e(u['consult'])}</button><details><summary>{e(u['feedback'])}</summary><p>{e(unit['feedback'])}</p></details></aside>{next_reading}</div></details>''')
    docs=[]
    for doc in t['documents']:
        parts=''.join(f'<p id="{e(key)}"><strong>{e(doc["id"])} {e(u["section"])}{j}</strong> {e(text)}</p>' for j,(key,text) in enumerate(doc['sections'],1))
        docs.append(f'<article class="dc-document" id="{doc["id"]}"><header><span>{doc["id"]}</span><h3>{e(doc["title"])}</h3><p>{e(doc["status"])}</p></header>{parts}</article>')
    matrix = f'<div class="dc-matrix"><table><caption>{e(u["matrix"])}</caption><thead><tr><th scope="col">{e(u["doc"])}</th><th scope="col">{e(u["status"])}</th><th scope="col">{e(u["authority"])}</th></tr></thead><tbody>'+"".join(f'<tr><th scope="row">{e(d["id"])}</th><td>{e(d["status"])}</td><td>{e(info)}</td></tr>' for d,info in zip(t["documents"],u["sourceInfo"]))+"</tbody></table></div>"
    quick_docs = "".join(f'<details><summary>{e(d["id"])} · {e(d["title"])}</summary><p>{e(d["status"])}</p>'+"".join(f'<p><strong>{e(d["id"])} §{j}</strong> {e(text)}</p>' for j,(_,text) in enumerate(d["sections"],1))+"</details>" for d in t["documents"])
    claims=[]
    for i,c in enumerate(t['claims'],1):
        claims.append(f'''<article class="dc-claim" data-claim="{i}"><h3>{i:02} · {e(c['text'])}</h3><div class="dc-choices"><div><label for="status-{i}">{e(u['classification'])}</label><select id="status-{i}" aria-label="{e(u['classification'])} {i}">{options(u['statuses'],u['choose'])}</select></div><div><label for="source-{i}">{e(u['source'])}</label><select id="source-{i}" aria-label="{e(u['source'])} {i}">{options(dict(D1='D1',D2='D2',D3='D3',all=u['all']),u['choose'])}</select></div></div><label for="reason-{i}">{e(u['reason'])}</label><textarea id="reason-{i}" rows="2"></textarea><p class="dc-answer" id="feedback-{i}" hidden></p></article>''')
    rubric=''.join(f'<div class="dc-rubric-row"><div><label for="rubric-{i}">{e(title)}</label><p>{e(text)}</p></div><select id="rubric-{i}" aria-label="{e(title)}">{options(dict(zip(("0","1","2"),u["levels"])),u["unrated"])}</select></div>' for i,(title,text) in enumerate(t['rubric'],1))
    schema={'@context':'https://schema.org','@type':'LearningResource','name':t['title'],'description':t['lead'],'inLanguage':locale,'url':url,'isAccessibleForFree':True,'learningResourceType':'Course','publisher':{'@type':'Organization','name':'MANZO AI'}}
    return f'''<!doctype html><html lang="{locale}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(t['title'])} | MANZO AI</title><meta name="description" content="{e(t['lead'])}"><link rel="canonical" href="{url}">{alternate}<link rel="alternate" hreflang="x-default" href="https://marcelojfc.github.io{BASE}{ROUTES['it']}/"><meta property="og:type" content="article"><meta property="og:title" content="{e(t['title'])}"><meta property="og:description" content="{e(t['lead'])}"><meta property="og:url" content="{url}"><link rel="stylesheet" href="{BASE}assets/document-literacy/course.css"><script defer src="{BASE}assets/document-literacy/course.js"></script><script type="application/ld+json">{safe_json(schema)}</script></head>
<body data-document-course="v1"><a class="dc-skip" href="#content">{e(u['skip'])}</a><header class="dc-header"><div class="dc-shell"><a class="dc-brand" href="{BASE}{locale}/">MANZO<span>AI</span></a><a href="{BASE}{HUBS[locale]}/">{e(u['academy'])}</a><nav aria-label="{e(u['languages'])}">{languages}</nav></div></header>
<main id="content"><section class="dc-hero" data-ma-pedagogy-block="orientation"><div class="dc-shell dc-hero-grid"><div><p class="dc-eyebrow">{e(u['eyebrow'])}</p><p class="dc-audience">{e(u['level'])}</p><h1>{e(t['title'])}</h1><p class="dc-lead">{e(t['lead'])}</p><div class="dc-actions"><a class="dc-button" href="#path">{e(u['begin'])}</a><a href="#dossier">{e(u['openCase'])}</a></div><p class="dc-audience">{e(t['audience'])}</p></div><figure class="dc-flow"><figcaption>{e(t['outcome'])}</figcaption><ol>{''.join('<li>'+e(x)+'</li>' for x in u['flow'])}</ol></figure></div></section>
<nav class="dc-section-nav" aria-label="{e(t['title'])}"><div class="dc-shell">{nav}<button type="button" class="dc-button dc-outline" data-dc-consult hidden>{e(u['consult'])}</button></div></nav><div class="dc-shell"><section class="dc-section dc-note" data-ma-pedagogy-block="transparency"><p>{e(u['scope'])}</p><p>{e(u['privacy'])}</p></section><section class="dc-section dc-case" data-ma-pedagogy-block="case"><h2>{e(t['caseTitle'])}</h2><p>{e(t['caseLead'])}</p><p class="dc-note">{e(t['fiction'])}</p></section>
<section class="dc-section" id="path" data-ma-pedagogy-block="sequence"><p class="dc-eyebrow">{e(u['path'])}</p><h2>{e(u['readings'])}</h2><nav class="dc-toc" aria-label="{e(u['path'])}">{toc}</nav>{''.join(units)}</section>
<section class="dc-section" id="dossier"><p class="dc-eyebrow">{e(u['documents'])}</p><h2>{e(u['openCase'])}</h2><p>{e(u['sourceNote'])}</p><p class="dc-note">{e(t['fiction'])}</p>{matrix}<div class="dc-documents">{''.join(docs)}</div><a class="dc-button dc-outline" href="dossier-kit.zip" download>{e(u['kit'])}</a></section>
<section class="dc-section"><h2>{e(u['copyPrompt'])}</h2><pre id="dc-prompt"><code>{e(u['prompt'])}</code></pre><button type="button" class="dc-button dc-outline" id="dc-copy" disabled>{e(u['copyPrompt'])}</button><p id="dc-copy-status" role="status" aria-live="polite"></p></section>
<section class="dc-section" id="assessment" data-ma-pedagogy-block="practice"><p class="dc-eyebrow">{e(u['lab'])}</p><h2>{e(u['labTitle'])}</h2><p>{e(u['labLead'])}</p><noscript><p class="dc-note">{e(u['noJs'])}</p></noscript><form id="dc-form"><fieldset id="dc-fields" disabled><legend class="dc-sr">{e(u['labTitle'])}</legend>{''.join(claims)}<button type="button" class="dc-button" id="dc-check">{e(u['check'])}</button><p id="dc-result" role="status" aria-live="polite"></p><p class="dc-note">{e(u['resultLimit'])}</p><div class="dc-rewrite"><label for="dc-rewrite">{e(u['rewrite'])}</label><p id="dc-rewrite-hint">{e(u['rewriteHint'])}</p><textarea id="dc-rewrite" rows="8" aria-describedby="dc-rewrite-hint"></textarea></div><div data-ma-pedagogy-block="closure"><h3>{e(u['rubric'])}</h3><p>{e(u['rubricLead'])}</p>{rubric}<button type="button" class="dc-button" id="dc-export">{e(u['export'])}</button><button type="button" class="dc-button dc-outline" id="dc-print">{e(u['print'])}</button><button type="button" class="dc-button dc-outline" id="dc-reset">{e(u['clear'])}</button><p id="dc-draft-status" role="status" aria-live="polite">{e(u['notSaved'])}</p><p id="dc-export-status" role="status" aria-live="polite"></p></div></fieldset></form><p>{e(u['privacy'])}</p></section>
<section class="dc-section dc-sources" id="sources"><h2>{e(u['sources'])}</h2><p>{e(u['sourcesLead'])}</p><ul>{''.join(f'<li><a href="{url}">{e(label)}</a></li>' for url,label in zip(SOURCES,u['sourceLabels']))}</ul><a href="{BASE}{HUBS[locale]}/">{e(u['academy'])}</a></section></div></main><footer class="dc-footer"><div class="dc-shell">MANZO AI · {e(u['footer'])}</div></footer><dialog id="dc-quick-dossier" aria-labelledby="dc-quick-heading"><h2 id="dc-quick-heading">{e(u['consult'])}</h2><form method="dialog"><button class="dc-button dc-outline">{e(u['close'])}</button></form>{matrix}{quick_docs}</dialog><script type="application/json" id="dc-data">{safe_json(t)}</script></body></html>'''

def kit(dest,t):
    u=t['ui'];files={}
    for doc in t['documents']:
        files[doc['id']+'.txt']=t['fiction']+'\n\n'+doc['title']+'\n'+doc['status']+'\n\n'+'\n\n'.join(f'{doc["id"]} §{i}: {text}' for i,(_,text) in enumerate(doc['sections'],1))+'\n'
    files['worksheet.md']='# '+u['workingSheet']+'\n\n'+t['fiction']+'\n\n'+t['outcome']+'\n\n'+'\n\n'.join(f'## {i}. {c["text"]}\n\n{u["classification"]}:\n\n{u["source"]}:\n\n{u["reason"]}:\n' for i,c in enumerate(t['claims'],1))+'\n## '+u['rewrite']+'\n\n\n## '+u['rubric']+'\n\n'+'\n'.join('- '+title+': '+text for title,text in t['rubric'])
    files['review-guide.md']='# '+u['feedback']+'\n\n'+u['resultLimit']+'\n\n'+'\n\n'.join(f'## {i}. {c["text"]}\n\n{u["statuses"][c["status"]]} · {c["reference"]}\n\n{c["feedback"]}' for i,c in enumerate(t['claims'],1))
    files['brief.txt']=u['prompt']+'\n'
    with zipfile.ZipFile(dest/'dossier-kit.zip','w',zipfile.ZIP_DEFLATED) as z:
        for name,text in files.items():
            info=zipfile.ZipInfo(name,date_time=(2026,12,2,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,text.encode('utf-8'))

class Inspect(HTMLParser):
    def __init__(self):super().__init__();self.ids=[];self.h1=0
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if 'id' in d:self.ids.append(d['id'])
        if tag=='h1':self.h1+=1

def verify(site):
    shape=None
    for locale,route in ROUTES.items():
        t=load(locale);keys=set(t['ui'])
        if shape is None:shape=keys
        if keys!=shape:raise ValueError('Incomplete translated interface: '+locale)
        p=site/route/'index.html';doc=p.read_text(encoding='utf-8');parsed=Inspect();parsed.feed(doc)
        if parsed.h1!=1 or len(parsed.ids)!=len(set(parsed.ids)):raise ValueError('Invalid course DOM: '+locale)
        for target in ('unit-1','unit-6','D1-S2','D2-S2','D3-S4','assessment','dc-rewrite','dc-data'):
            if target not in parsed.ids:raise ValueError('Missing course component: '+target)
        for lang,dest in ROUTES.items():
            if f'hreflang="{lang}"' not in doc or BASE+dest+'/' not in doc:raise ValueError('Language continuity missing')
        with zipfile.ZipFile(p.parent/'dossier-kit.zip') as z:
            if len(z.namelist())!=6 or z.testzip():raise ValueError('Invalid course kit')
    for name in ('course.css','course.js'):
        if (site/'assets/document-literacy'/name).read_bytes()!=(SOURCE/name).read_bytes():raise ValueError('Course asset drift')
    print('PASS document course: 3 full locales, 18 readings, 9 source documents, 18 explained claims, 3 kits, unique IDs')

def publish(site):
    assets=site/'assets/document-literacy';assets.mkdir(parents=True,exist_ok=True)
    for name in ('course.css','course.js'):shutil.copyfile(SOURCE/name,assets/name)
    for locale,route in ROUTES.items():
        t=load(locale);dest=site/route;dest.mkdir(parents=True,exist_ok=True)
        (dest/'index.html').write_text(page(locale,t),encoding='utf-8');kit(dest,t)
    verify(site)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--site',type=Path,required=True);p.add_argument('--verify-only',action='store_true');a=p.parse_args();verify(a.site) if a.verify_only else publish(a.site)
