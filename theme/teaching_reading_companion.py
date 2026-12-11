"""Publish localized reading companions, not falsely advertised as the complete course."""
from pathlib import Path
from html import escape
import hashlib
import json
import re
from markdown import markdown

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "editorial/learning/ai-teaching-lab"
BASE = "/manzo-ai/"
ORIGIN = "https://marcelojfc.github.io"
ITALIAN = "it/formazione/ia-per-la-didattica/"
ROUTES = {"en": "en/learning/ai-teaching-lab-reading/", "es": "es/formacion/ai-teaching-lab-lecturas/"}
COPY = {
    "en": {
        "title": "AI Teaching Lab — Readings and presentation",
        "description": "Read five AI Teaching Lab modules and the accessible text of 15 slides in English. Interactive course activities remain available in Italian only.",
        "notice": "This is a textual study companion, not the complete translated course. The five readings are localized adaptations, not a certified line-by-line translation. The interactive quizzes, branching simulations, glossary, multimedia tools and original media remain in Italian. The estimated 20 hours refer to the full Italian course, not to this reading companion.",
        "index": "Contents", "module": "Module", "slides": "Presentation — 15 slides", "back": "Back to Academy",
        "skip": "Skip to readings", "it": "Full interactive course (Italian)", "other": "Español",
        "source": "Source and editorial policy", "safety": "Use fictional or synthetic learner data only. Do not upload identifiable student information to unauthorized tools. No accredited certificate is awarded.",
    },
    "es": {
        "title": "AI Teaching Lab — Lecturas y presentación",
        "description": "Lee cinco módulos de AI Teaching Lab y el texto accesible de 15 diapositivas en español. Las actividades interactivas siguen disponibles solo en italiano.",
        "notice": "Este es un material de estudio textual, no la traducción del curso completo. Las cinco lecturas son adaptaciones localizadas, no una traducción línea por línea certificada. Los cuestionarios interactivos, las simulaciones ramificadas, el glosario, las herramientas multimedia y los medios originales siguen en italiano. Las 20 horas estimadas corresponden al curso completo en italiano, no a estas lecturas.",
        "index": "Índice", "module": "Módulo", "slides": "Presentación — 15 diapositivas", "back": "Volver a la Academia",
        "skip": "Ir a las lecturas", "it": "Curso interactivo completo (italiano)", "other": "English",
        "source": "Fuente y política editorial", "safety": "Utiliza únicamente datos ficticios o sintéticos. No subas información identificable de estudiantes a herramientas no autorizadas. No se emiten certificados acreditados.",
    },
}

def e(text):
    return escape(str(text), quote=True)

def normalize_intro_headings(html):
    """The module supplies h2. Promote leading orphan h4 headings to h3.
    Leave the later in-depth reading h3/h4 hierarchy and source text intact.
    """
    first_parent=re.search(r'<h3\b',html)
    boundary=first_parent.start() if first_parent else len(html)
    intro=re.sub(r'<(/?)h4\b',lambda m:"<"+m[1]+"h3",html[:boundary])
    return intro+html[boundary:]

def source_material(locale):
    readings = []
    for i in range(1, 6):
        path = SOURCE / locale / f"module-{i:02}.md"
        raw = path.read_text(encoding="utf-8")
        if len(raw) < 1500 or re.search(r'<\s*(?:script|iframe|style|object|embed)\b|javascript:', raw, re.I):
            raise RuntimeError("Missing or unsafe reading: " + str(path))
        lines = raw.splitlines()
        if not lines[0].startswith("# "):
            raise RuntimeError("Missing source title: " + str(path))
        title_line = next((line for line in lines[1:] if line.startswith("## ")), None)
        if not title_line:
            raise RuntimeError("Missing module heading: " + str(path))
        body_lines = lines[1:]
        body_lines.remove(title_line)
        # No toc extension: do not generate colliding heading IDs across modules.
        source = "\n".join(body_lines)
        # Existing bibliography URLs at the end of list entries become native links.
        source = re.sub(r"(?m)^(\s*(?:\d+\.|-)\s+[^\n]*?)(?<![<(])(https?://[^\s<>]+)\s*$",
                        lambda m:m[1]+"<"+m[2]+">", source)
        html = markdown(source, extensions=["tables", "fenced_code", "sane_lists"])
        html = re.sub(r"<(/?)h([2-5])\b", lambda m: "<" + m[1] + "h" + str(int(m[2])+1), html)
        html = normalize_intro_headings(html)
        readings.append((title_line[3:], html, hashlib.sha256(raw.encode("utf-8")).hexdigest()))
    slides = json.loads((SOURCE / locale / "presentation.json").read_text(encoding="utf-8"))
    if slides.get("locale") != locale or slides.get("slides_count") != 15 or len(slides.get("slides", [])) != 15:
        raise RuntimeError("Missing or mislabeled presentation: " + locale)
    for slide in slides["slides"]:
        if not all(isinstance(slide.get(k), str) and slide[k].strip() for k in ("title", "eyebrow", "lead", "takeaway")) or not slide.get("points") or not all(isinstance(p, str) and p.strip() for p in slide["points"]):
            raise RuntimeError("Incomplete slide: " + locale)
    return readings, slides

def render(locale):
    t = COPY[locale]
    readings, deck = source_material(locale)
    other = "es" if locale == "en" else "en"
    hub = "en/academy/" if locale == "en" else "es/academia/"
    url = ORIGIN + BASE + ROUTES[locale]
    links = "".join(f'<link rel="alternate" hreflang="{lang}" href="{ORIGIN}{BASE}{route}">' for lang,route in ROUTES.items())
    schema = {"@context":"https://schema.org","@type":"LearningResource","name":t["title"],"description":t["description"],"url":url,"inLanguage":locale,"learningResourceType":"Reading material","isAccessibleForFree":True,"publisher":{"@type":"Organization","name":"MANZO AI","url":ORIGIN+BASE}}
    ld = json.dumps(schema, ensure_ascii=False).replace("<", "\\u003c")
    index = "".join(f'<a href="#module-{i}">{e(t["module"])} {i:02} · {e(title)}</a>' for i,(title,_,_) in enumerate(readings,1))
    sections = "".join(f'<section id="module-{i}" data-ma-reading-module="{i}" data-source-sha256="{digest}"><h2>{e(t["module"])} {i:02} · {e(title)}</h2>{html}</section>' for i,(title,html,digest) in enumerate(readings,1))
    slide_html = "".join(f'<section data-ma-text-slide="{i}"><h3>{i:02} · {e(slide["title"])}</h3><p>{e(slide["eyebrow"])}</p><p>{e(slide["lead"])}</p><ul>'+"".join(f'<li>{e(point)}</li>' for point in slide["points"])+f'</ul><blockquote>{e(slide["takeaway"])}</blockquote></section>' for i,slide in enumerate(deck["slides"],1))
    return f'''<!doctype html><html lang="{locale}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(t["title"])} | MANZO AI</title><meta name="description" content="{e(t["description"])}"><meta name="robots" content="index,follow">
<link rel="canonical" href="{url}">{links}<script type="application/ld+json">{ld}</script>
<link rel="stylesheet" href="{BASE}{ITALIAN}assets.css"><link rel="stylesheet" href="{BASE}{ITALIAN}lesson.css"><style>html:has(body[data-ma-reading-companion]){{scroll-behavior:auto!important}}body[data-ma-reading-companion] .atl-side-index{{position:static!important}}body[data-ma-reading-companion] a{{scroll-margin-top:1rem}}</style></head>
<body class="atl-lesson" data-ma-reading-companion="{locale}"><a class="skip-link" href="#readings">{e(t["skip"])}</a>
<header class="site-head"><div class="wrap head-inner"><a class="brand" href="{BASE}{locale}/">MANZO AI</a><a href="{BASE}{hub}">{e(t["back"])}</a></div></header>
<main id="readings" class="wrap atl-lesson-wrap"><div class="atl-lesson-hero"><span class="eyebrow">AI TEACHING LAB</span><h1>{e(t["title"])}</h1><p>{e(t["description"])}</p><div class="atl-bottom-nav" data-ma-companion-language="1"><a href="{BASE}{ROUTES[other]}" hreflang="{other}">{e(t["other"])}</a><a href="{BASE}{ITALIAN}" hreflang="it">{e(t["it"])}</a></div></div>
<div class="atl-learn-shell"><aside class="atl-side-index"><strong>{e(t["index"])}</strong><nav aria-label="{e(t["index"])}">{index}<a href="#slides">{e(t["slides"])}</a></nav></aside>
<article class="atl-reading"><p class="atl-alert">{e(t["notice"])}</p><p>{e(t["safety"])}</p>{sections}<section id="slides"><h2>{e(t["slides"])}</h2><p><strong>{e(t["source"])}</strong> · {e(deck["source"])}. {e(deck["editorial_policy"])}</p>{slide_html}</section></article></div></main>
<footer class="site-footer footer"><div class="wrap"><a href="{BASE}{hub}">{e(t["back"])}</a> · MANZO AI</div></footer></body></html>'''

def publish(site, verify=False):
    for locale,route in ROUTES.items():
        path = site / route / "index.html"
        html = render(locale)
        if not verify:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(html, encoding="utf-8")
        if not path.is_file():
            raise RuntimeError("Missing reading companion: "+locale)
        actual = path.read_text(encoding="utf-8")
        if actual.count("data-ma-reading-module=") != 5 or actual.count("data-ma-text-slide=") != 15:
            raise RuntimeError("Incomplete reading companion: "+locale)
        for _,_,digest in source_material(locale)[0]:
            if f'data-source-sha256="{digest}"' not in actual:
                raise RuntimeError("Stale reading source: "+locale)
        if f'<html lang="{locale}">' not in actual or e(COPY[locale]["notice"]) not in actual:
            raise RuntimeError("Misleading locale or scope: "+locale)
    print("PASS Teaching Lab companions: 10 localized readings, 30 textual slide adaptations; full interactive course remains Italian.")
