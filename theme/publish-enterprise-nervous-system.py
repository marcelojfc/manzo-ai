#!/usr/bin/env python3
"""Native production route adapter; release manifest blocks public generation."""
from pathlib import Path
from html import escape
import argparse, importlib.util, json, shutil, re
from enterprise_release import ROOT, ROUTES, TITLE, LEAD, ready
from enterprise_preview_overview import overview
BASE="https://marcelojfc.github.io/manzo-ai/"
def load(name,file):
    spec=importlib.util.spec_from_file_location(name,ROOT/"theme"/file)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
p=load("enterprise_preview","preview-enterprise-nervous-system.py")
p.route=lambda unit,lang:Path(ROUTES[lang])/f"unita{unit:02}"
ACADEMY={"it":"it/academy","en":"en/academy","es":"es/academia"}
ACADEMY_LABEL={"it":"AI Academy","en":"AI Academy","es":"AI Academia"}
def e(s):return escape(str(s),quote=True)
def route(lang,unit=None):
    return ROUTES[lang]+(f"/unita{unit:02}" if unit else "")
def metadata(html,lang,unit,candidate):
    title=p.source(unit,lang)[0] if unit else TITLE[lang]
    url=BASE+route(lang,unit)+"/"
    desc=(LEAD[lang]+" · "+{"it":"Corso avanzato di 20 ore con laboratori e progetto finale.","en":"Advanced 20-hour course with laboratories and a final project.","es":"Curso avanzado de 20 horas con laboratorios y proyecto final."}[lang]) if not unit else title+" · "+LEAD[lang]
    tags=f'<meta name="description" content="{e(desc)}"><meta name="theme-color" content="#ffffff"><link rel="canonical" href="{e(url)}">'
    tags+="".join(f'<link rel="alternate" hreflang="{l}" href="{BASE}{route(l,unit)}/">' for l in ROUTES)
    tags+=f'<link rel="alternate" hreflang="x-default" href="{BASE}{route("it",unit)}/">'
    tags+=f'<meta property="og:type" content="article"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{e(url)}">'
    if not unit:
        data={"@context":"https://schema.org","@type":"Course","name":title,"description":desc,"inLanguage":lang,"url":url,"isAccessibleForFree":True,"provider":{"@type":"Organization","name":"MANZO AI"}}
        tags+='<script type="application/ld+json">'+json.dumps(data,ensure_ascii=False).replace("<","\\u003c")+'</script>'
    html=re.sub(r"<title>.*?</title>",f"<title>{e(title)} · MANZO AI</title>",html,count=1)
    html=html.replace("</head>",tags+"</head>",1)
    html=html.replace('<span class="ps-brand">MANZO<span>AI</span></span>',f'<a class="ps-brand" href="/manzo-ai/{lang}/">MANZO<span>AI</span></a>',1)
    html=html.replace("</nav></div></header>",f'<a class="enx-academy" href="/manzo-ai/{ACADEMY[lang]}/">{ACADEMY_LABEL[lang]}</a></nav></div></header>',1)
    if not candidate:
        html=html.replace('content="noindex,nofollow"','content="index,follow"',1)
        # Search discovery walks canonical directory URLs, not index.html aliases.
        html=re.sub(r'href="((?:\.\.?/|unita\d{2}/)[^"]*?)index\.html"',r'href="\1"',html)
        html=html.replace(p.UI[lang]["notice"],{"it":"Livello avanzato professionale · dati simulati","en":"Advanced professional level · simulated data","es":"Nivel profesional avanzado · datos simulados"}[lang])
        html=html.replace("MANZO AI · RC1 · "+p.UI[lang]["footer"],"MANZO AI · v1.0").replace("MANZO AI · RC1</div>","MANZO AI · v1.0</div>")
        notes={"it":"Edizione didattica v1.0. Laboratori simulati, nessuna certificazione. Revisione legale integrale, revisione linguistica indipendente e collaudo umano con tecnologie assistive non eseguiti.","en":"Educational edition v1.0. Simulated laboratories, no certification. Full legal review, independent language review and human assistive-technology testing have not been performed.","es":"Edición didáctica v1.0. Laboratorios simulados, sin certificación. No se han realizado revisión jurídica integral, revisión lingüística independiente ni pruebas humanas con tecnologías de apoyo."}
        html=html.replace("</main>",f'<section class="ps-shell ft-markdown" aria-label="MANZO AI v1.0"><p>{e(notes[lang])}</p></section></main>',1)
    return html
def publish(site,candidate=False):
    if not candidate and not ready():
        print("Enterprise release gate PENDING: no pages, no Academy registration");return False
    if candidate and site.name in ("_site","docs","public","dist"):
        raise ValueError("Candidate needs isolated directory")
    assets=site/"assets";assets.mkdir(parents=True,exist_ok=True)
    for src,name in [(ROOT/"editorial/learning/prompt-vs-skill/course.css","prompt-vs-skill.css"),(ROOT/"theme/final-two-courses.css","final-two-courses.css"),(ROOT/"theme/enterprise-preview.css","enterprise-preview.css")]:
        dest=assets/name
        if dest.exists() and dest.read_bytes()!=src.read_bytes():raise ValueError("native asset mismatch "+name)
        shutil.copy2(src,dest)
    for lang in ROUTES:
        titles=[p.source(n,lang)[0] for n in range(1,5)]
        for unit in (None,1,2,3,4):
            path=site/route(lang,unit)/"index.html"
            path.parent.mkdir(parents=True,exist_ok=True)
            html=overview(lang,titles,native_routes=ROUTES,asset_prefix="/manzo-ai/assets",published=not candidate) if unit is None else p.render(unit,"/manzo-ai/assets",lang)
            path.write_text(metadata(html,lang,unit,candidate),encoding="utf-8")
    print("Enterprise native routes: 15 pages; candidate="+str(candidate))
    return True
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--site",type=Path,required=True);a.add_argument("--candidate",action="store_true");args=a.parse_args();publish(args.site,args.candidate)
