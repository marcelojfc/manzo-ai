#!/usr/bin/env python3
"""Trilingual context and memory course, with a portable learner-owned handover."""
import argparse
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import shutil
import pa03_labs as pa

ROOT=Path(__file__).resolve().parent.parent
SOURCE=ROOT/'editorial/learning/project-context'
BASE='/manzo-ai/'
ROUTES={'it':'it/formazione/contesto-memoria-progetti-ia','en':'en/learning/context-memory-ai-projects','es':'es/formacion/contexto-memoria-proyectos-ia'}
HUBS={'it':'it/academy','en':'en/academy','es':'es/academia'}
SOURCES=('https://aclanthology.org/2024.tacl-1.9/','https://www.unesco.org/en/articles/ai-competency-framework-students')

def e(value):return escape(str(value),quote=True)
def safe_json(value):return json.dumps(value,ensure_ascii=False).replace('<','\\u003c')
def load(locale):
 t=json.loads((SOURCE/(locale+'.json')).read_text(encoding='utf-8'))
 if len(t['units'])!=6 or len(t['caseCards'])!=3 or len(t['fieldIds'])!=12 or len(t['fields'])!=12 or len(t['rubric'])!=4:raise ValueError('Incomplete context course: '+locale)
 if len(set(t['fieldIds']))!=12 or set(t['example'])!=set(t['fieldIds']):raise ValueError('Invalid handover fields')
 for title,goal,paragraphs,task,feedback in t['units']:
  if len(paragraphs)!=3 or any(len(p)<100 for p in paragraphs) or not all((title,goal,task,feedback)):raise ValueError('Incomplete reading: '+locale)
 return t

def page(locale,t):
 u=t['ui'];url='https://marcelojfc.github.io'+BASE+ROUTES[locale]+'/'
 languages=''.join(f'<a href="{BASE}{route}/" lang="{lang}" hreflang="{lang}"'+(' aria-current="page"' if lang==locale else '')+f'>{lang.upper()}</a>' for lang,route in ROUTES.items())
 alternates=''.join(f'<link rel="alternate" hreflang="{lang}" href="https://marcelojfc.github.io{BASE}{route}/">' for lang,route in ROUTES.items())
 nav=''.join(f'<a href="#{target}">{e(u[key])}</a>' for target,key in (('path','path'),('case','case'),('lab','lab')))
 toc=''.join(f'<a href="#unit-{i}" data-pc-unit="unit-{i}"><span>{i:02}</span>{e(unit[0])}</a>' for i,unit in enumerate(t['units'],1))
 readings=[]
 for i,(title,goal,paragraphs,task,feedback) in enumerate(t['units'],1):
  following=f'<a href="#unit-{i+1}" data-pc-unit="unit-{i+1}">{e(u["next"])}</a>' if i<6 else f'<a href="#lab">{e(u["openLab"])}</a>'
  readings.append(f'<details class="dc-unit" id="unit-{i}"'+(' open' if i==1 else '')+f'><summary><span>{i:02}</span><h3>{e(title)}</h3></summary><div class="dc-reading"><p class="dc-goal"><strong>{e(u["goal"])}:</strong> {e(goal[0].lower()+goal[1:])}</p>'+''.join('<p>'+e(p)+'</p>' for p in paragraphs)+f'<aside class="dc-task"><h4>{e(u["try"])}</h4><p>{e(task)}</p>{pa.output(locale,"project",i)}<details><summary>{e(u["feedback"])}</summary><p>{e(feedback)}</p></details></aside>{following}</div></details>')
 case=''.join(f'<article class="dc-document"><h3>{e(title)}</h3><p>{e(text)}</p></article>' for title,text in t['caseCards'])
 fieldsets=[]
 for group,title in enumerate(u['groups']):
  fields=''
  for index in range(group*4,(group+1)*4):
   key=t['fieldIds'][index];label,hint=t['fields'][index]
   fields+=f'<div class="pc-field"><label for="pc-{key}">{e(label)}</label><p id="pc-hint-{key}">{e(hint)}</p><textarea id="pc-{key}" rows="3" maxlength="1500" aria-describedby="pc-hint-{key}"></textarea></div>'
  fieldsets.append(f'<fieldset class="pc-group"><legend>{e(title)}</legend><div class="pc-grid">{fields}</div></fieldset>')
 example=''.join(f'<dt>{e(label)}</dt><dd>{e(t["example"][key])}</dd>' for key,(label,_) in zip(t['fieldIds'],t['fields']))
 rubric=''.join(f'<li><strong>{e(title)}</strong><p>{e(text)}</p></li>' for title,text in t['rubric'])
 schema={'@context':'https://schema.org','@type':'LearningResource','name':t['title'],'description':t['lead'],'inLanguage':locale,'url':url,'isAccessibleForFree':True,'learningResourceType':'Course','publisher':{'@type':'Organization','name':'MANZO AI'}}
 return f'''<!doctype html><html lang="{locale}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(t['title'])} | MANZO AI</title><meta name="description" content="{e(t['lead'])}"><link rel="canonical" href="{url}">{alternates}<link rel="alternate" hreflang="x-default" href="https://marcelojfc.github.io{BASE}{ROUTES['it']}/"><meta property="og:type" content="article"><meta property="og:title" content="{e(t['title'])}"><meta property="og:description" content="{e(t['lead'])}"><meta property="og:url" content="{url}"><link rel="stylesheet" href="{BASE}assets/document-literacy/course.css"><link rel="stylesheet" href="{BASE}assets/project-context/course.css"><script defer src="{BASE}assets/project-context/course.js"></script><script defer src="{BASE}assets/pa03-labs.js"></script><script type="application/ld+json">{safe_json(schema)}</script></head>
<body data-document-course="project-context" data-project-course="v1"><a class="dc-skip" href="#content">{e(u['skip'])}</a><header class="dc-header"><div class="dc-shell"><a class="dc-brand" href="{BASE}{locale}/">MANZO<span>AI</span></a><a href="{BASE}{HUBS[locale]}/">{e(u['academy'])}</a><nav aria-label="{e(u['languages'])}">{languages}</nav></div></header>
<main id="content"><section class="dc-hero" data-ma-pedagogy-block="orientation"><div class="dc-shell dc-hero-grid"><div><p class="dc-eyebrow">{e(u['eyebrow'])}</p><h1>{e(t['title'])}</h1><p class="dc-lead">{e(t['lead'])}</p><div class="dc-actions"><a class="dc-button" href="#path">{e(u['start'])}</a><a href="#lab">{e(u['openLab'])}</a></div><p class="dc-audience">{e(t['audience'])}</p></div><figure class="dc-flow"><figcaption>{e(t['outcome'])}</figcaption><ol>{''.join('<li>'+e(x)+'</li>' for x in u['groups'])}</ol></figure></div></section>
<nav class="dc-section-nav" aria-label="{e(t['title'])}"><div class="dc-shell">{nav}</div></nav><div class="dc-shell">{pa.scope(locale)}<section class="dc-section dc-case" data-ma-pedagogy-block="case"><h2>{e(t['caseTitle'])}</h2><p>{e(t['caseLead'])}</p><p class="dc-note">{e(t['fiction'])}</p><div class="dc-documents">{case}</div></section>
<section class="dc-section" id="path" data-ma-pedagogy-block="sequence"><p class="dc-eyebrow">{e(u['path'])}</p><h2>{e(u['readings'])}</h2><nav class="dc-toc" aria-label="{e(u['path'])}">{toc}</nav>{''.join(readings)}</section>
<section class="dc-section" id="case"><p class="dc-eyebrow">{e(u['case'])}</p><h2>{e(u['caseHeading'])}</h2><p class="dc-note">{e(t['fiction'])}</p></section>
<section class="dc-section" id="lab" data-ma-pedagogy-block="practice"><p class="dc-eyebrow">{e(u['lab'])}</p><h2>{e(u['builderTitle'])}</h2><p>{e(u['builderLead'])}</p><p class="dc-note">{e(pa.COPY[locale]['local'])}</p><noscript><p>{e(u['noJs'])}</p></noscript><p class="pc-limit" id="pc-limit">{e(u['fieldLimit'])}</p><form id="pc-form"><fieldset id="pc-fields" disabled><legend class="dc-sr">{e(u['lab'])}</legend>{''.join(fieldsets)}<div class="pc-actions" data-ma-pedagogy-block="closure"><h3>{e(pa.COPY[locale]["closure"])}</h3><button type="button" class="dc-button" id="pc-check">{e(u['check'])}</button><button type="button" class="dc-button dc-outline" id="pc-md">{e(u['exportMd'])}</button><button type="button" class="dc-button dc-outline" id="pc-json">{e(u['exportJson'])}</button></div><div class="pc-import"><label for="pc-file">{e(u['importJson'])}</label><input id="pc-file" type="file" accept=".json,application/json"><button type="button" class="dc-button dc-outline" id="pc-undo" hidden>{e(u['undo'])}</button></div>{pa.controls(locale,"project")}</fieldset></form><p id="pc-status" role="status" aria-live="polite" aria-label="{e(u['status'])}"></p><p>{e(u['limit'])}</p>
<details class="pc-example"><summary>{e(u['example'])}</summary><p>{e(u['exampleNote'])}</p><dl>{example}</dl></details><h3 class="pc-rubric-title">{e(u['rubricTitle'])}</h3><p>{e(u['rubricLead'])}</p><ul class="pc-rubric">{rubric}</ul></section>
<section class="dc-section"><h2>{e(u['promptTitle'])}</h2><pre class="pc-prompt"><code>{e(u['prompt'])}</code></pre><button type="button" class="dc-button dc-outline" id="pc-copy" disabled>{e(u['copy'])}</button><p id="pc-copy-status" role="status" aria-live="polite"></p></section>
<section class="dc-section dc-sources"><h2>{e(u['sources'])}</h2><p>{e(u['sourcesLead'])}</p><ul><li><a href="{SOURCES[0]}">{e(u['paper'])}</a></li><li><a href="{SOURCES[1]}">{e(u['unesco'])}</a></li></ul><a href="{BASE}{HUBS[locale]}/">{e(u['academy'])}</a></section></div></main><footer class="dc-footer"><div class="dc-shell">MANZO AI · {e(u['footer'])}</div></footer><script type="application/json" id="pc-data">{safe_json(t)}</script></body></html>'''

class Inspect(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.h1=0
 def handle_starttag(self,tag,attrs):
  d=dict(attrs)
  if 'id' in d:self.ids.append(d['id'])
  if tag=='h1':self.h1+=1

def verify(site):
 reference=load('it')
 for locale,route in ROUTES.items():
  t=load(locale)
  if set(t['ui'])!=set(reference['ui']) or t['fieldIds']!=reference['fieldIds']:raise ValueError('Locale parity: '+locale)
  doc=(site/route/'index.html').read_text(encoding='utf-8');p=Inspect();p.feed(doc)
  if p.h1!=1 or len(p.ids)!=len(set(p.ids)):raise ValueError('Invalid project course DOM')
  if any('pc-'+key not in p.ids for key in t['fieldIds']):raise ValueError('Missing project field')
  for lang,target in ROUTES.items():
   if f'hreflang="{lang}"' not in doc or BASE+target+'/' not in doc:raise ValueError('Course language continuity')
 for name in ('course.css','course.js'):
  if (site/'assets/project-context'/name).read_bytes()!=(SOURCE/name).read_bytes():raise ValueError('Project course asset drift')
 print('PASS project context course: 3 locales, 18 readings, 9 case records, 36 project fields, complete interface and reciprocal routes')

def publish(site):
 pa.publish_asset(site)
 assets=site/'assets/project-context';assets.mkdir(parents=True,exist_ok=True)
 for name in ('course.css','course.js'):shutil.copyfile(SOURCE/name,assets/name)
 for locale,route in ROUTES.items():
  dest=site/route;dest.mkdir(parents=True,exist_ok=True);(dest/'index.html').write_text(page(locale,load(locale)),encoding='utf-8')
 verify(site)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--site',required=True,type=Path);p.add_argument('--verify-only',action='store_true');a=p.parse_args();verify(a.site) if a.verify_only else publish(a.site)
