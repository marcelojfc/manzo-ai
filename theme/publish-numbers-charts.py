#!/usr/bin/env python3
"""Publish the evidence-first data course and its manual cross-tool usage workshop."""
import argparse
import csv
from html import escape
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import shutil
import pa03_labs as pa
ROOT=Path(__file__).resolve().parent.parent
SOURCE=ROOT/'editorial/learning/numbers-charts'
BASE='/manzo-ai/'
ROUTES={'it':'it/formazione/numeri-grafici-ia','en':'en/learning/numbers-charts-ai','es':'es/formacion/numeros-graficos-ia'}
SLUGS={'it':'crediti-formati','en':'credits-formats','es':'creditos-formatos'}
HUBS={'it':'it/academy','en':'en/academy','es':'es/academia'}
SOURCES=[('ONS · Axes and gridlines','https://service-manual.ons.gov.uk/data-visualisation/guidance/axes-and-gridlines'),('OpenStax · Measures of Center','https://openstax.org/books/principles-finance/pages/13-1-measures-of-center')]
def e(s):return escape(str(s),quote=True)
def js(s):return json.dumps(s,ensure_ascii=False).replace('<','\\u003c')
def load(lang,credit=False):
 t=json.loads((SOURCE/(('credits-' if credit else '')+lang+'.json')).read_text())
 if credit:
  assert len(t['tools'])==6 and len(t['formats'])==5 and len(t['steps'])==4 and len(t['fields'])==9
  assert len(t['language']['paragraphs'])==3 and len(t['language']['sources'])==3
 else:
  assert len(t['units'])==6 and len(t['cards'])==3 and len(t['questions'])==6 and len(t['rubric'])==4
  for title,goal,paras,task,feedback in t['units']:assert all([title,goal,task,feedback]) and len(paras)==2 and all(len(p)>100 for p in paras)
 return t

def shell(lang,t,content,credit=False):
 u=load(lang)['ui'];c=t['ui'];routes={key:route+('/'+SLUGS[key] if credit else '') for key,route in ROUTES.items()};url='https://marcelojfc.github.io'+BASE+routes[lang]+'/'
 langs=''.join(f'<a href="{BASE}{route}/" lang="{key}" hreflang="{key}"'+(' aria-current="page"' if key==lang else '')+f'>{key.upper()}</a>' for key,route in routes.items())
 alternates=''.join(f'<link rel="alternate" hreflang="{key}" href="https://marcelojfc.github.io{BASE}{route}/">' for key,route in routes.items())
 targets=['tools','formats','method','log'] if credit else ['path','case','lab']
 nav=''.join(f'<a href="#{x}">{e(c[x])}</a>' for x in targets)
 schema={'@context':'https://schema.org','@type':'LearningResource','name':t['title'],'description':t['lead'],'inLanguage':lang,'url':url,'isAccessibleForFree':True,'learningResourceType':'Workshop' if credit else 'Course','publisher':{'@type':'Organization','name':'MANZO AI'}}
 conf={**t,'locale':lang,'dataset':json.loads((SOURCE/'dataset.json').read_text())}
 return f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(t['title'])} | MANZO AI</title><meta name="description" content="{e(t['lead'])}"><link rel="canonical" href="{url}">{alternates}<link rel="alternate" hreflang="x-default" href="https://marcelojfc.github.io{BASE}{routes['it']}/"><meta property="og:type" content="article"><meta property="og:title" content="{e(t['title'])}"><meta property="og:description" content="{e(t['lead'])}"><meta property="og:url" content="{url}"><link rel="stylesheet" href="{BASE}assets/document-literacy/course.css"><link rel="stylesheet" href="{BASE}assets/numbers-charts/course.css"><script defer src="{BASE}assets/numbers-charts/course.js"></script><script defer src="{BASE}assets/pa03-labs.js"></script><script type="application/ld+json">{js(schema)}</script></head><body data-document-course="numbers-charts" data-nc-page="{'credits' if credit else 'numbers'}"><a class="dc-skip" href="#content">{e(u['skip'])}</a><header class="dc-header"><div class="dc-shell"><a class="dc-brand" href="{BASE}{lang}/">MANZO<span>AI</span></a><a href="{BASE}{HUBS[lang]}/">{e(u['academy'])}</a><nav aria-label="{e(u['languages'])}">{langs}</nav></div></header><main id="content"><section class="dc-hero" data-ma-pedagogy-block="orientation"><div class="dc-shell dc-hero-grid"><div><p class="dc-eyebrow">{e(c['eyebrow'])}</p><h1>{e(t['title'])}</h1><p class="dc-lead">{e(t['lead'])}</p><div class="dc-actions"><a class="dc-button" href="#{'method' if credit else 'path'}">{e(c['start'])}</a><a href="#{'log' if credit else 'lab'}">{e(c['openLab'])}</a></div><p class="dc-audience">{e(t['audience'])}</p></div><figure class="dc-flow"><figcaption>{e(t['outcome'])}</figcaption><ol>{''.join('<li>'+e(x)+'</li>' for x in t['flow'])}</ol></figure></div></section><nav class="dc-section-nav" aria-label="{e(t['title'])}"><div class="dc-shell">{nav}</div></nav><div class="dc-shell">{pa.scope(lang)}{content}</div></main><footer class="dc-footer"><div class="dc-shell">MANZO AI · {e(u['footer'])}</div></footer><script type="application/json" id="nc-data">{js(conf)}</script></body></html>'''

def numbers(lang,t):
 u=t['ui'];toc=''.join(f'<a href="#unit-{i}" data-nc-unit="unit-{i}"><span>{i:02}</span>{e(unit[0])}</a>' for i,unit in enumerate(t['units'],1));readings=''
 for i,(title,goal,paras,task,feedback) in enumerate(t['units'],1):
  nxt=f'<a href="#unit-{i+1}" data-nc-unit="unit-{i+1}">{e(u["next"])}</a>' if i<6 else f'<a href="#lab">{e(u["openLab"])}</a>'
  readings+=f'<details class="dc-unit" id="unit-{i}"'+(' open' if i==1 else '')+f'><summary><span>{i:02}</span><h3>{e(title)}</h3></summary><div class="dc-reading"><p class="dc-goal"><strong>{e(u["goal"])}:</strong> {e(goal)}</p>'+''.join('<p>'+e(x)+'</p>' for x in paras)+f'<aside class="dc-task"><h4>{e(u["tryIt"])}</h4><p>{e(task)}</p>{pa.output(lang,"numbers",i)}<details><summary>{e(u["feedback"])}</summary><p>{e(feedback)}</p></details></aside>{nxt}</div></details>'
 cards=''.join(f'<article class="dc-document"><h3>{e(a)}</h3><p>{e(b)}</p></article>' for a,b in t['cards'])
 questions=''.join(f'<div class="nc-field"><label for="nc-q{i}">{e(label)}</label><input id="nc-q{i}" inputmode="decimal" type="text" maxlength="30" autocomplete="off" aria-describedby="nc-answer{i}"><p id="nc-answer{i}" class="nc-feedback"></p></div>' for i,(label,_) in enumerate(t['questions']))
 solutions=''.join('<li>'+e(text)+'</li>' for _,text in t['questions'])
 rubric=''.join(f'<li><strong>{e(a)}</strong><p>{e(b)}</p></li>' for a,b in t['rubric'])
 return shell(lang,t,f'''<section class="dc-section dc-case" data-ma-pedagogy-block="case"><h2>{e(t['caseTitle'])}</h2><p>{e(t['caseLead'])}</p><p class="dc-note">{e(t['fiction'])}</p><div class="dc-documents">{cards}</div><a href="#case">{e(u['case'])} ↘</a></section><section id="path" class="dc-section" data-ma-pedagogy-block="sequence"><p class="dc-eyebrow">{e(u['path'])}</p><h2>{e(u['readings'])}</h2><nav class="dc-toc" aria-label="{e(u['path'])}">{toc}</nav>{readings}</section><section id="case" class="dc-section"><p class="dc-eyebrow">{e(u['case'])}</p><h2>{e(t['caseTitle'])}</h2><a class="dc-button dc-outline" download href="{BASE}assets/numbers-charts/dataset.csv">{e(u['csv'])}</a></section><section class="dc-section" id="chart" data-ma-pedagogy-block="practice"><h2>{e(u['chart'])}</h2><p>{e(u['chartLead'])}</p><div class="nc-chart"><label for="nc-baseline">{e(u['baseline'])}</label><select id="nc-baseline" disabled><option value="0">{e(u['zero'])}</option><option value="55">{e(u['cropped'])}</option></select><figure aria-describedby="nc-chart-note"><div class="nc-chart-row"><span>{e(u['edition'])} A</span><div class="nc-track"><div id="nc-bar-a" style="width:60%"></div></div><strong>60%</strong></div><div class="nc-chart-row"><span>{e(u['edition'])} B</span><div class="nc-track"><div id="nc-bar-b" style="width:75%"></div></div><strong>75%</strong></div><div class="nc-chart-row nc-axis" aria-hidden="true"><span></span><div><span id="nc-axis-start">0%</span><span id="nc-axis-middle">50%</span><span>100%</span></div><span></span></div><figcaption id="nc-chart-note" role="status">{e(u['chartNotes'][0])}</figcaption></figure><table><caption>D1 · {e(u['value'])}</caption><thead><tr><th scope="col">{e(u['edition'])}</th><th scope="col">{e(u['value'])}</th></tr></thead><tbody><tr><th scope="row">A</th><td>60 / 100 = 60%</td></tr><tr><th scope="row">B</th><td>75 / 100 = 75%</td></tr></tbody></table></div></section><section id="lab" class="dc-section"><p class="dc-eyebrow">{e(u['lab'])}</p><h2>{e(u['practice'])}</h2><p>{e(u['practiceLead'])}</p><p class="dc-note">{e(pa.COPY[lang]['local'])}</p><noscript><p>{e(u['noJs'])}</p></noscript><form id="nc-form"><fieldset id="nc-fields" disabled><legend class="dc-sr">{e(u['practice'])}</legend><div class="nc-grid">{questions}</div><button type="button" class="dc-button" id="nc-check">{e(u['check'])}</button><p id="nc-score" role="status"></p><p>{e(u['calculationOnly'])}</p><div class="nc-field nc-conclusion" data-ma-pedagogy-block="closure"><h3>{e(pa.COPY[lang]["closure"])}</h3><label for="nc-conclusion">{e(u['conclusion'])}</label><textarea id="nc-conclusion" rows="6" maxlength="5000"></textarea></div><button type="button" class="dc-button dc-outline" id="nc-export">{e(u['export'])}</button><p id="nc-status" role="status"></p>{pa.controls(lang,"numbers")}</fieldset></form><details class="nc-example"><summary>{e(u['solutions'])}</summary><ol>{solutions}</ol></details><h3 class="nc-subtitle">{e(u['rubric'])}</h3><ul class="nc-rubric">{rubric}</ul><details class="nc-example"><summary>{e(u['example'])}</summary><p>{e(t['example'])}</p></details></section><section class="dc-section nc-transfer"><p class="dc-eyebrow">{e(u['transfer'])}</p><h2>{e(load(lang,True)['title'])}</h2><p>{e(load(lang,True)['lead'])}</p><a class="dc-button" href="{BASE}{ROUTES[lang]}/{SLUGS[lang]}/">{e(u['creditsLink'])}</a></section><section class="dc-section dc-sources"><h2>{e(u['source'])}</h2><p>{e(u['sourceLead'])}</p><ul>{''.join(f'<li><a href="{url}">{e(label)}</a></li>' for label,url in SOURCES)}</ul><a href="{BASE}{HUBS[lang]}/">{e(u['academy'])}</a></section>''')

def credits(lang,t):
 u=t['ui'];language='<section id="language" class="dc-section"><h2>'+e(t['language']['title'])+'</h2>'+''.join('<p>'+e(x)+'</p>' for x in t['language']['paragraphs'])+'<aside class="dc-task"><p>'+e(t['language']['task'])+'</p></aside><ul>'+''.join('<li><a href="'+e(url)+'">'+e(label)+'</a></li>' for label,url in t['language']['sources'])+'</ul></section>';tools=''.join(f'<article class="dc-document"><h3>{e(name)}</h3><p>{e(text)}</p><a class="nc-source" href="{e(url)}">{e(u["official"])} ↗</a></article>' for name,text,url in t['tools'])
 formats=''.join(f'<article class="dc-document"><h3>{e(a)}</h3><p>{e(b)}</p></article>' for a,b in t['formats']);steps=''.join(f'<article class="dc-document"><h3>{e(a)}</h3><p>{e(b)}</p></article>' for a,b in t['steps'])
 fields=''
 for key,label in t['fields']:
  if key in ('unit','mode'):
   opts=u['unitLabels'] if key=='unit' else u['modeLabels'];values=['credits','tokens','messages','minutes','quota'] if key=='unit' else ['remaining','used']
   control='<select id="cr-'+key+'">'+''.join(f'<option value="{v}">{e(s)}</option>' for v,s in zip(values,opts))+'</select>'
  else:control=f'<textarea id="cr-{key}" rows="2" maxlength="1500" required></textarea>'
  fields+=f'<div class="nc-field"><label for="cr-{key}">{e(label)}</label>{control}</div>'
 attempts=''
 for run in ('a','b'):
  counters=''.join(f'<div class="nc-field"><label for="cr-{run}-{key}">{e(u[key])}</label><input id="cr-{run}-{key}" type="text" inputmode="decimal" maxlength="30" autocomplete="off" required></div>' for key in ('before','after'))
  checks=''.join(f'<div class="nc-field"><label for="cr-{run}-q{i}">{e(label)}</label><select id="cr-{run}-q{i}">'+''.join(f'<option value="{v}">{e(s)}</option>' for v,s in zip(('unknown','pass','fail'),u['qualityOptions']))+'</select></div>' for i,label in enumerate(u['qualityItems']))
  attempts+=f'<fieldset class="nc-group"><legend>{e(u["attempt"])} {run.upper()}</legend><div class="nc-field"><label for="cr-{run}-material">{e(u["material"])}</label><textarea id="cr-{run}-material" rows="2" maxlength="1500" required></textarea></div><div class="nc-grid">{counters}</div><h3 class="nc-subtitle">{e(u["quality"])}</h3>{checks}</fieldset>'
 return shell(lang,t,f'''<section class="dc-section" data-ma-pedagogy-block="case"><a href="{BASE}{ROUTES[lang]}/">← {e(u['back'])}</a><h2 class="nc-subtitle">{e(t['intro'])}</h2><p>{e(t['introText'])}</p><h3>{e(t['exerciseTitle'])}</h3><p>{e(t['exercise'])}</p><p><strong>{e(pa.COPY[lang]["output"])}:</strong> {e(pa.COPY[lang]["ab"])}</p></section><section id="tools" class="dc-section" data-ma-pedagogy-block="sequence"><p class="dc-eyebrow">{e(u['tools'])}</p><h2>{e(u['toolsTitle'])}</h2><p>{e(u['consulted'])}</p><div class="nc-tools">{tools}</div></section><section id="formats" class="dc-section"><h2>{e(u['formatsTitle'])}</h2><p>{e(u['formatsLead'])}</p><div class="dc-documents">{formats}</div></section>{language}<section id="method" class="dc-section"><h2>{e(u['methodTitle'])}</h2><div class="dc-documents">{steps}</div><p class="dc-note">{e(t['warning'])}</p><h3 class="nc-subtitle">{e(t['exerciseTitle'])}</h3><p>{e(t['exercise'])}</p><a href="{BASE}{ROUTES[lang]}/#case">{e(u['back'])} · D1–D3</a><div class="nc-prompts"><div><h4>{e(u['promptA'])}</h4><pre><code>{e(t['promptA'])}</code></pre></div><div><h4>{e(u['promptB'])}</h4><pre><code>{e(t['promptB'])}</code></pre></div></div><details class="nc-example"><summary>{e(u['worked'])}</summary><p>{e(t['example'])}</p></details></section><section id="log" class="dc-section" data-ma-pedagogy-block="practice"><p class="dc-eyebrow">{e(u['log'])}</p><h2>{e(u['register'])}</h2><p>{e(u['registerLead'])}</p><p class="dc-note">{e(pa.COPY[lang]['local'])}</p><noscript><p>{e(u['noJs'])}</p></noscript><form id="cr-form"><fieldset id="cr-fields" disabled><legend class="dc-sr">{e(u['register'])}</legend><fieldset class="nc-group"><legend>{e(u['context'])}</legend><div class="nc-grid">{fields}</div></fieldset><div class="nc-grid nc-attempts">{attempts}</div><label class="nc-confirm" for="cr-same"><input id="cr-same" type="checkbox"><span>{e(u['same'])}</span></label><div class="nc-actions"><button type="button" class="dc-button" id="cr-compare">{e(u['calculate'])}</button><button type="button" class="dc-button dc-outline" id="cr-export">{e(u['export'])}</button></div><div id="cr-result" class="nc-result" role="status" aria-live="polite"></div><p>{e(u['limit'])}</p><div class="nc-field nc-conclusion" data-ma-pedagogy-block="closure"><h3>{e(pa.COPY[lang]["closure"])}</h3><p>{e(pa.COPY[lang]["criteria"])}</p><label for="cr-notes">{e(u['notes'])}</label><textarea id="cr-notes" rows="5" maxlength="5000"></textarea></div><p id="cr-status" role="status"></p>{pa.controls(lang,"credits")}</fieldset></form></section>''',True)

class Inspect(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.h1=0
 def handle_starttag(self,tag,attrs):
  d=dict(attrs)
  if 'id' in d:self.ids.append(d['id'])
  if tag=='h1':self.h1+=1

def verify(site):
 for credit in (False,True):
  ref=load('it',credit)
  for lang,route in ROUTES.items():
   t=load(lang,credit);assert set(t)==set(ref) and set(t['ui'])==set(ref['ui'])
   if credit:assert [x[0] for x in t['fields']]==[x[0] for x in ref['fields']]
   doc=(site/route/SLUGS[lang]/'index.html' if credit else site/route/'index.html').read_text();p=Inspect();p.feed(doc)
   assert p.h1==1 and len(p.ids)==len(set(p.ids))
   for key,target in ROUTES.items():assert BASE+target+('/'+SLUGS[key] if credit else '')+'/' in doc
   required=['cr-'+x for x,_ in t['fields']] if credit else ['nc-q'+str(i) for i in range(6)]
   assert all(x in p.ids for x in required)
 for name in ('course.css','course.js'):assert (site/'assets/numbers-charts'/name).read_bytes()==(SOURCE/name).read_bytes()
 print('PASS data and usage: 3 complete locales, 6 pages, 18 readings, 6 tools per lab, reciprocal routes and controls')
def publish(site):
 pa.publish_asset(site)
 assets=site/'assets/numbers-charts';assets.mkdir(parents=True,exist_ok=True)
 for name in ('course.css','course.js','dataset.json'):shutil.copyfile(SOURCE/name,assets/name)
 d=json.loads((SOURCE/'dataset.json').read_text());out=io.StringIO();w=csv.writer(out);w.writerow(['record','item','count','value'])
 for row in d['completion']:w.writerow(['D1',row['edition'],row['enrolled'],row['completed']])
 w.writerow(['D2','invited',d['survey']['invited'],''])
 for row in d['survey']['groups']:w.writerow(['D2',row['id'],row['respondents'],row['mean']])
 (assets/'dataset.csv').write_text(out.getvalue())
 for lang,route in ROUTES.items():
  for credit in (False,True):
   dest=site/route/SLUGS[lang] if credit else site/route;dest.mkdir(parents=True,exist_ok=True);(dest/'index.html').write_text((credits if credit else numbers)(lang,load(lang,credit)))
 verify(site)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--site',required=True,type=Path);p.add_argument('--verify-only',action='store_true');a=p.parse_args();verify(a.site) if a.verify_only else publish(a.site)
