#!/usr/bin/env python3
"""Native Academy HIL preview. Reuses the existing course renderer components.
Public synthetic learning tasks; no generative runtime or research records.
Do not publish without editorial, browser and accessibility review.
"""
from pathlib import Path
import argparse, importlib.util, itertools, json, re, shutil
ROOT=Path(__file__).resolve().parent.parent
spec=importlib.util.spec_from_file_location("hil_shared_renderer",ROOT/"theme/publish-final-two-courses.py")
p=importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)
e,md,diagram,language_nav,canonical,crossword=p.e,p.md,p.diagram,p.language_nav,p.canonical,p.crossword
BASE,LOCALES,ACADEMY,SHARED,CONTENT_UI,COURSES,QUIZ,JS_NAME,CSS_NAME=p.BASE,p.LOCALES,p.ACADEMY,p.SHARED,p.CONTENT_UI,p.COURSES,p.QUIZ,p.JS_NAME,p.CSS_NAME
KEY="hil"
SOURCE=ROOT/"editorial/learning/human-intelligence-lab"
ROUTES={"it":"it/formazione/human-intelligence-lab","en":"en/learning/human-intelligence-lab","es":"es/formacion/human-intelligence-lab"}
COURSES[KEY]={"routes":ROUTES,"related":COURSES["augmented"]["routes"]}
CONTENT_UI[KEY]={}
QUIZ[KEY]={}
MAPS={
"it":[("Prestazione e apprendimento","Misure differenti, non intercambiabili",[("Prestazione","Qualità del risultato nelle condizioni date"),("Apprendimento","Capacità mostrata in una prova successiva"),("Trasferimento","Adattamento a un nuovo contesto")]),("Governare la delega","Decidi secondo il compito e l'obiettivo",[("Delegare","Operazioni ripetitive"),("Verificare","Dati, fonti e ipotesi"),("Esercitare","Comprensione e giudizio")]),("Cinque passaggi HAF","Dal primo tentativo alla nuova prova",[("Pensare","Ipotesi autonoma"),("Interagire","Suggerimenti"),("Verificare","Controlli e alternative"),("Interiorizzare","Spiegazione propria"),("Riprodurre","Nuovo compito")]),("Le otto competenze HAF","Quattro macroaree, profilo non psicometrico",[("Comprendere","Comprensione e ragionamento"),("Valutare","Pensiero critico e metacognizione"),("Agire","Problem solving e giudizio"),("Evolvere","Creatività e trasferimento")])],
"en":[("Performance and learning","Different, non-interchangeable measures",[("Performance","Quality under given conditions"),("Learning","Capability in a later task"),("Transfer","Adaptation to a new context")]),("Govern delegation","Decide according to task and goal",[("Delegate","Repetitive operations"),("Verify","Data, sources and assumptions"),("Practise","Comprehension and judgement")]),("Five HAF steps","From the first attempt to a new task",[("Think","Independent hypothesis"),("Interact","Hints"),("Verify","Checks and alternatives"),("Internalise","Own explanation"),("Reproduce","New task")]),("Eight HAF competencies","Four domains, not a psychometric profile",[("Understand","Comprehension and reasoning"),("Evaluate","Critical thinking and metacognition"),("Act","Problem solving and judgement"),("Grow","Creativity and transfer")])],
"es":[("Rendimiento y aprendizaje","Medidas distintas, no intercambiables",[("Rendimiento","Calidad en las condiciones dadas"),("Aprendizaje","Capacidad en una tarea posterior"),("Transferencia","Adaptación a un contexto nuevo")]),("Gobernar la delegación","Decidir según tarea y objetivo",[("Delegar","Operaciones repetitivas"),("Verificar","Datos, fuentes y supuestos"),("Practicar","Comprensión y criterio")]),("Cinco pasos HAF","Del primer intento a otra tarea",[("Pensar","Hipótesis autónoma"),("Interactuar","Pistas"),("Verificar","Controles y alternativas"),("Interiorizar","Explicación propia"),("Reproducir","Tarea nueva")]),("Ocho competencias HAF","Cuatro áreas, no un perfil psicométrico",[("Comprender","Comprensión y razonamiento"),("Evaluar","Pensamiento crítico y metacognición"),("Actuar","Resolución de problemas y juicio"),("Evolucionar","Creatividad y transferencia")])]
}
NEXT={"it":"Salva la risposta e continua","en":"Lock answer and continue","es":"Guarda la respuesta y continúa"}
EMPTY={"it":"Scrivi una risposta prima di continuare.","en":"Write an answer before continuing.","es":"Escribe una respuesta antes de continuar."}
REVIEW={"it":"Riflessione formativa","en":"Formative reflection","es":"Reflexión formativa"}
EXPORT={"it":"Scheda esportata","en":"Worksheet exported","es":"Ficha exportada"}
def source_content(course,locale):
    d=CONTENT_UI[KEY][locale]
    source=SOURCE/(locale+".md")
    if source.stat().st_size<19000:raise RuntimeError(locale+": editorial depth gate")
    text=source.read_text(encoding="utf-8")
    # Markdown's default renderer does not autolink bare URLs.
    text=re.sub(r'(?<![<(])https://[^\s<>]+',lambda m:"<"+m.group()+">",text)
    matches=list(re.finditer(r"(?m)^## "+d["head"]+r" ([1-6]) · ([^\n]+)\n",text))
    if [int(m.group(1)) for m in matches]!=list(range(1,7)):
        raise RuntimeError(locale+": six ordered readings required")
    toolkit_pos=text.index("\n## "+d["tools"]+"\n",matches[-1].end())
    readings=[(m.group(2),text[m.end():(matches[i+1].start() if i<5 else toolkit_pos)].strip()) for i,m in enumerate(matches)]
    if any(len(body)<1200 or "https://" not in body for _,body in readings):
        raise RuntimeError(locale+": incomplete reading/source")
    return text.split("\n",1)[1][:matches[0].start()-text.index("\n")-1],readings,text[toolkit_pos:]
def prepare():
    for locale in LOCALES:
        d=json.loads((SOURCE/(locale+".json")).read_text(encoding="utf-8"))
        CONTENT_UI[KEY][locale]=d
        text=(SOURCE/(locale+".md")).read_text(encoding="utf-8")
        headings=re.findall(r"(?m)^## "+d["head"]+r" [1-6] · (.+)$",text)
        if len(headings)!=6 or len(d["cross"])!=8 or len(d["quiz"])!=10 or len(d["lab"])!=4:
            raise RuntimeError(locale+": incomplete source")
        if any(not isinstance(a,int) or not 0<=a<len(opts) or not why for q,opts,a,why in d["quiz"]):
            raise RuntimeError(locale+": invalid quiz key")
        d.update(hero=e(d["title"]),homeDescription=d["lead"],homeTags=d["tags"],short=headings,
                 readIntro=d["lead"],hint=d["notice"],copyTitle=REVIEW[locale],
                 mapTitles=[m[0] for m in MAPS[locale]])
        QUIZ[KEY][locale]=d["quiz"]
def visual_maps(course,locale):
    return [diagram(i,title,desc,steps,"framework" if i==4 else "flow") for i,(title,desc,steps) in enumerate(MAPS[locale],1)]
def crossword_safe(course,locale):
    # Use the shared real-crossing algorithm; vary order only if necessary.
    d=CONTENT_UI[KEY][locale]; words=list(d["cross"])
    for order in itertools.permutations(words):
        d["cross"]=list(order)
        try:
            return p.crossword(course,locale)
        except RuntimeError as err:
            if "cannot fit" not in str(err):raise
    raise RuntimeError(locale+": no valid crossword")
def lab(course,locale):
    d=CONTENT_UI[KEY][locale]
    stations=[]
    for i,(title,task) in enumerate(zip(d["lab"],d["prompts"]),1):
        next_button=f'<button class="ft-button" type="button" data-hil-next="{i}">{e(NEXT[locale])}</button>' if i<4 else ""
        hidden=' hidden' if i>1 else ''
        stations.append(f'<section class="ft-station" data-hil-stage="{i}"{hidden}><h3>{e(title)}</h3><p>{e(task)}</p><div class="ft-field"><label for="hil-answer-{i}">{e(d["field"])}</label><textarea id="hil-answer-{i}" rows="5" maxlength="4000" required autocomplete="off"></textarea></div>{next_button}</section>')
    return f'''<section class="ps-shell ft-lab" id="ft-lab" data-hil-lab data-empty="{e(EMPTY[locale])}" data-exported="{e(EXPORT[locale])}">
<h2>{e(SHARED[locale]["lab"])}</h2><p>{e(d["notice"])}</p><p>{e(SHARED[locale]["note"])}</p>
<noscript><p>{e(d["notice"])}</p></noscript>{''.join(stations)}
<p id="hil-status" role="status" aria-live="polite"></p>
<div data-hil-finish hidden><h3>{e(REVIEW[locale])}</h3><p>{e(d["check"])}</p><button class="ft-button" type="button" data-hil-export>{e(d["save"])}</button></div></section>'''

def page(site,course,locale):
    s=SHARED[locale];t=CONTENT_UI[course][locale];conf=COURSES[course]
    introduction,readings,toolkit=source_content(course,locale)
    maps=visual_maps(course,locale)
    # Maps appear at the point where their ideas are taught, not all at the end.
    positions={1:0,2:1,4:2,5:3}
    panels=[];nav=[]
    map_target=[]
    for index,(heading,body) in enumerate(readings,1):
        marker="ft-reading-"+str(index)
        nav.append(f'''<a class="ps-toc-card" href="#{marker}" data-open-reading="{marker}">
<span class="ps-toc-count">{e(s["reading"])}</span><strong>{e(t["short"][index-1])}</strong>
<small>{e(s["open"])} <span aria-hidden="true">↗</span></small></a>''')
        map_html=maps[positions[index]] if index in positions else ""
        panels.append(f'''<section class="ps-reading" id="{marker}"><details {"open" if index==1 else ""}>
<summary><span class="ps-reading-index">{e(s["reading"])} <em>{index} / 6</em></span>
<span class="ps-reading-title">{e(heading)}</span><span class="ps-reading-toggle" aria-hidden="true">+</span></summary>
<div class="ps-reading-copy">{md(body)}{map_html}
<label class="ps-completion"><input type="checkbox" class="ps-read-check"> {e(s["done"])}</label>
<a href="#ft-readings" class="ps-back">{e(s["back"])} ↑</a></div></details></section>''')
    map_to_reading={value:key for key,value in positions.items()}
    for idx,title in enumerate(t["mapTitles"]):
        n=map_to_reading[idx]
        map_target.append(f'<a href="#ft-map-{idx+1}" data-open-reading="ft-reading-{n}">{e(title)} ↗</a>')
    quizzes=QUIZ[course][locale]
    if len(quizzes)!=10:raise RuntimeError(course+" "+locale+": incomplete quiz bank")
    data={"kind":course,"ui":{**s,**t},
          "quiz":[{"q":q,"options":options,"answer":answer,"why":why}
                  for q,options,answer,why in quizzes]}
    payload=json.dumps(data,ensure_ascii=False).replace("<","\\u003c")
    schema={"@context":"https://schema.org","@type":"Course",
            "name":t["title"]+" — "+t["subtitle"],"description":t["lead"],
            "inLanguage":locale,"isAccessibleForFree":True,"url":canonical(course,locale),
            "provider":{"@type":"Organization","name":"MANZO AI"},
            "dateCreated":"2026-12-07"}
    schema_json=json.dumps(schema,ensure_ascii=False).replace("<","\\u003c")
    alternates=''.join(f'<link rel="alternate" hreflang="{lang}" href="{e(canonical(course,lang))}">' for lang in LOCALES)
    alternates+='<link rel="alternate" hreflang="x-default" href="'+e(canonical(course,"it"))+'">'
    intro_html=md(introduction)
    toolkit_html=md(toolkit)
    preroute=conf["related"][locale]
    pills=''.join('<span>'+e(item)+'</span>' for item in s["readPills"])
    html=f'''<!doctype html><html lang="{locale}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(t["title"])} · MANZO AI</title><meta name="description" content="{e(t["lead"])}">
<meta name="robots" content="index,follow"><meta name="theme-color" content="#ffffff">
<link rel="canonical" href="{e(canonical(course,locale))}">{alternates}
<meta property="og:type" content="article"><meta property="og:title" content="{e(t["title"])}">
<meta property="og:url" content="{e(canonical(course,locale))}">
<link rel="stylesheet" href="{BASE}assets/prompt-vs-skill.css">
<link rel="stylesheet" href="{BASE}assets/{CSS_NAME}">
<link rel="stylesheet" href="{BASE}assets/human-intelligence-lab.css">
<script type="application/ld+json">{schema_json}</script></head>
<body data-ma-prompt-skill="course-v1" data-ma-final-course="{course}" data-ft-version="v1">
<a class="ps-skip" href="#ft-main">{e(s["skip"])}</a>
<header class="ps-topbar"><div class="ps-shell ps-topbar-row">
<a class="ps-brand" href="{BASE}{locale}/">MANZO<span>AI</span></a>
<nav aria-label="{e(s["courseNav"])}"><a href="{BASE}{ACADEMY[locale]}/">{e(s["academy"])}</a>
<a href="#ft-readings">{e(s["readings"])}</a><a href="#ft-lab">{e(s["lab"])}</a>
<a href="#ft-quiz">{e(s["quiz"])}</a></nav></div></header>
<main id="ft-main">
<section class="ps-hero ft-hero ft-hero-{course}"><div class="ps-shell">{language_nav(course,locale)}
<p class="ps-eyebrow">MANZO AI / {e(s["tag"])}</p><p class="ps-context">{e(t["subtitle"])}</p>
<h1>{t["hero"]}</h1><p class="ps-subtitle">{e(t["lead"])}</p>
<div class="ps-hero-bottom">{pills}</div>
<a class="ps-main-cta" href="#ft-readings">{e(s["start"])} <span aria-hidden="true">↘</span></a></div></section>
<section class="ps-shell ft-related"><a href="{BASE}{preroute}/">{e(s["previous"])} <span aria-hidden="true">↗</span></a>
<p>{e(t["hint"])}</p></section>
<section class="ps-shell ft-overview"><details><summary>{e(t["title"])} · {e(s["sources"])} <span aria-hidden="true">+</span></summary>
<div class="ft-markdown">{intro_html}</div></details></section>
<section class="ps-shell ps-guide" id="ft-readings"><div class="ps-section-heading">
<div><p class="ps-overline">MANZO AI / AI ACADEMY</p><h2>{e(s["readings"])}</h2></div>
<p>{e(t["readIntro"])}</p></div><div class="ps-toc">{"".join(nav)}</div>
<nav class="ft-map-nav" aria-label="{e(s["maps"])}"><strong>{e(s["maps"])}</strong>{"".join(map_target)}</nav>
<p class="ps-counter" id="ft-progress" role="status" aria-live="polite">0 / 6</p></section>
<div class="ps-shell ps-readings">{"".join(panels)}</div>
{lab(course,locale)}
<section class="ps-shell ft-tools" id="ft-tools"><details><summary>{e(s["sources"])} · {e(t["copyTitle"])} <span aria-hidden="true">+</span></summary>
<div class="ft-markdown">{toolkit_html}</div></details></section>
{crossword(course,locale)}
<section class="ps-shell ft-quiz-section" id="ft-quiz">
<p class="ft-overline">MANZO AI / ASSESSMENT</p><h2>{e(s["quiz"])}</h2>
<p>{e(s["quizNote"])}</p><div id="ft-quiz-host"></div>
<script type="application/json" id="ft-payload">{payload}</script></section>
<section class="ps-shell ft-conclusion"><h2>{e(t["title"])}</h2><p>{e(t["hint"])}</p>
<p>{e(s["notCertificate"])}</p><a href="{BASE}{ACADEMY[locale]}/">{e(s["academy"])} ↗</a></section></main>
<footer class="ps-footer"><div class="ps-shell"><p><strong>MANZO AI</strong> · {e(t["title"])}</p>
<p>{e(s["footer"])}</p><a href="{BASE}{ACADEMY[locale]}/">{e(s["academy"])}</a></div></footer>
<script src="{BASE}assets/{JS_NAME}" defer></script><script src="{BASE}assets/human-intelligence-lab.js" defer></script></body></html>'''
    dest=site/conf["routes"][locale]/"index.html"
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(html,encoding="utf-8")


def run(site):
    prepare()
    (site/"assets").mkdir(parents=True,exist_ok=True)
    for name in (JS_NAME,CSS_NAME,"human-intelligence-lab.js","human-intelligence-lab.css"):
        shutil.copy2(ROOT/"theme"/name,site/"assets"/name)
    # Bind the reused page template to the safe shared crossword generator.
    globals()["crossword"]=crossword_safe
    for locale in LOCALES:
        page(site,KEY,locale)
        path=site/ROUTES[locale]/"index.html"
        html=path.read_text(encoding="utf-8")
        assert html.count('class="ps-reading"')==6
        assert html.count('class="ft-station"')==4
        assert html.count('class="ft-cross-cell"')>=27
        assert all(html.count('id="ft-map-'+str(i)+'"')==1 for i in range(1,5))
        assert all(f'hreflang="{l}"' in html for l in LOCALES)
        payload=json.loads(re.search(r'<script type="application/json" id="ft-payload">(.+?)</script>',html).group(1))
        assert len(payload["quiz"])==10
        print("HIL structural preview:",locale,"PASS")
if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--site",type=Path,required=True)
    args=ap.parse_args()
    run(args.site)
