#!/usr/bin/env python3
"""MANZO AI Home 2027: the entrance and the three language Homes.

Runs after every course, navigation and pedagogy publisher and before the final
search gate, so the gate checks the pages that are really published. It keeps
the authored head (title, description, canonical, hreflang, Open Graph, JSON-LD)
and replaces the old stylesheets, scripts and body with one sheet and one script.

Course titles, routes and levels come from the Academy inventory. No course,
duration, number or certification is written by hand here.

  python3 theme/publish-home-2027.py --site _site
  python3 theme/publish-home-2027.py --site _site --verify-only
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import re
import shutil
from html import escape
from pathlib import Path

from academy_catalog import foundational_route, inventory

ROOT = Path(__file__).resolve().parent
BASE = "/manzo-ai/"
CSS, JS = ROOT / "home-2027.css", ROOT / "home-2027.js"
MARKER = 'data-ma-home-2027="1"'
MAIL = "marcelo2020.it@gmail.com"
LOCALES = ("it", "es", "en")
LESSONS = ("intro", "model", "prompt", "checking", "workflow")
SPOT = {"it": "it/impara/trova-l-errore", "es": "es/aprende/encuentra-el-error", "en": "en/learn/spot-the-error"}
SKILLS = ("document-literacy", "skill-workshop", "numbers-charts", "project-context", "coding", "enterprise-nervous-system")

T = {
    "it": {
        "name": "Italiano", "promise": "Impara a usare l’IA con metodo", "enter": "Inizia in italiano",
        "free": "{n} risorse gratuite, senza account",
        "lead": "Lezioni gratuite e laboratori per distinguere ciò che è vero da ciò che l’IA inventa. Parti da zero, senza account.",
        "start": "Inizia la prima lezione", "all": "Vedi le {n} risorse",
        "nav": [("academy", "Academy"), ("laboratorio", "Laboratorio"), ("pensiero-critico", "Pensiero critico"), ("risorse", "Risorse"), ("chi-siamo", "Chi siamo")],
        "menu": "Menu", "main_nav": "Navigazione principale", "langs": "Lingua", "skip": "Vai al contenuto",
        "quiz": "Una parte di questa risposta è inventata. Quale?",
        "before": "Il laboratorio si terrà", "parts": ["sabato", "alle 10,", "nella sala A"],
        "again": "Questo è scritto nell’avviso. Cerca ancora", "found": "Trovata", "learn": "Impara a verificare", "drill": "Allenati: trova l’errore in 20 minuti",
        "lessons": "Parti da zero", "lessons_lead": "Cinque lezioni, in ordine. Ognuna prepara la successiva.", "min": "min",
        "skills": "Che cosa vuoi saper fare?",
        "goals": ["Controllare un documento", "Trasformare un prompt in una skill", "Smontare un grafico", "Portare avanti un progetto", "Rivedere il codice scritto dall’IA", "Governare l’IA in azienda"],
        "levels": {"base": "Base", "intermediate": "Intermedio", "advanced": "Avanzato"},
        "teach": "Insegni?", "team": "Decidi per un team?",
        "rule": "Un tono sicuro non è una prova", "rule_cta": "Allena il pensiero critico", "critical": "pensiero-critico",
        "links": [("metodo", "Metodo editoriale"), ("fonti", "Fonti"), ("privacy", "Privacy e note legali")],
        "about": "chi-siamo", "contact": "Contatti e servizi", "gate": "Scegli la lingua",
        "independent": "Un progetto educativo di MARCELUS AI LAB · Non affiliato ai produttori citati",
    },
    "es": {
        "name": "Español", "promise": "Aprende a usar la IA con método", "enter": "Empieza en español",
        "free": "{n} recursos gratuitos, sin cuenta",
        "lead": "Lecciones gratuitas y talleres para distinguir lo verdadero de lo que inventa la IA. Empieza desde cero, sin cuenta.",
        "start": "Empieza la primera lección", "all": "Ver los {n} recursos",
        "nav": [("academia", "Academia"), ("laboratorio", "Laboratorio"), ("pensamiento-critico", "Pensamiento crítico"), ("recursos", "Recursos"), ("quienes-somos", "Quiénes somos")],
        "menu": "Menú", "main_nav": "Navegación principal", "langs": "Idioma", "skip": "Ir al contenido",
        "quiz": "Una parte de esta respuesta es inventada. ¿Cuál?",
        "before": "El taller tendrá lugar", "parts": ["el sábado", "a las 10,", "en la sala A"],
        "again": "Esto aparece en el aviso. Sigue buscando", "found": "La encontraste", "learn": "Aprende a verificar", "drill": "Entrena: encuentra el error en 20 minutos",
        "lessons": "Empieza desde cero", "lessons_lead": "Cinco lecciones, en orden. Cada una prepara la siguiente.", "min": "min",
        "skills": "¿Qué quieres saber hacer?",
        "goals": ["Comprobar un documento", "Convertir un prompt en una skill", "Desmontar un gráfico", "Dar continuidad a un proyecto", "Revisar el código escrito por la IA", "Gobernar la IA en la empresa"],
        "levels": {"base": "Básico", "intermediate": "Intermedio", "advanced": "Avanzado"},
        "teach": "¿Enseñas?", "team": "¿Decides por un equipo?",
        "rule": "Un tono seguro no es una prueba", "rule_cta": "Entrena el pensamiento crítico", "critical": "pensamiento-critico",
        "links": [("metodo", "Método editorial"), ("fuentes", "Fuentes"), ("privacidad", "Privacidad y aviso legal")],
        "about": "quienes-somos", "contact": "Contacto y servicios", "gate": "Elige el idioma",
        "independent": "Un proyecto educativo de MARCELUS AI LAB · Sin afiliación con los fabricantes citados",
    },
    "en": {
        "name": "English", "promise": "Learn to use AI with method", "enter": "Start in English",
        "free": "{n} free resources, no account",
        "lead": "Free lessons and labs that help you tell what is true from what AI makes up. Start from zero, without an account.",
        "start": "Start the first lesson", "all": "See all {n} resources",
        "nav": [("academy", "Academy"), ("lab", "Lab"), ("critical-thinking", "Critical thinking"), ("resources", "Resources"), ("about", "About")],
        "menu": "Menu", "main_nav": "Main navigation", "langs": "Language", "skip": "Skip to content",
        "quiz": "One part of this answer is made up. Which one?",
        "before": "The workshop will take place", "parts": ["on Saturday", "at 10,", "in room A"],
        "again": "The notice does say this. Keep looking", "found": "You found it", "learn": "Learn to verify", "drill": "Practise: spot the error in 20 minutes",
        "lessons": "Start from zero", "lessons_lead": "Five lessons, in order. Each one prepares the next.", "min": "min",
        "skills": "What do you want to be able to do?",
        "goals": ["Check a document", "Turn a prompt into a skill", "Take a chart apart", "Carry a project forward", "Review code written by AI", "Govern AI in a company"],
        "levels": {"base": "Beginner", "intermediate": "Intermediate", "advanced": "Advanced"},
        "teach": "Do you teach?", "team": "Do you decide for a team?",
        "rule": "Confident wording is not evidence", "rule_cta": "Train your critical thinking", "critical": "critical-thinking",
        "links": [("method", "Editorial method"), ("sources", "Sources"), ("privacy", "Privacy and legal notes")],
        "about": "about", "contact": "Contact and services", "gate": "Choose your language",
        "independent": "An educational project by MARCELUS AI LAB · Not affiliated with the vendors mentioned",
    },
}
ARROW = '<span aria-hidden="true">→</span>'


def e(text: object) -> str:
    return escape(str(text), quote=True)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def approved_copy():
    """Exercise, teaching and author texts already approved for the previous Home."""
    spec = importlib.util.spec_from_file_location("home_magic_v2", ROOT / "publish-home-magic-v2.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.PAGES, module.ENTRY


def route(site: Path, href: str) -> str:
    path = href.split("?")[0]
    if not path.startswith(BASE) or not (site / path[len(BASE):] / "index.html").is_file():
        raise RuntimeError("Unpublished Home destination: " + href)
    return e(href)


def head(doc: str) -> str:
    """Keep authored metadata, drop every earlier sheet and script except JSON-LD."""
    top = doc[: doc.lower().index("</head>")]
    top = re.sub(r'<link\b(?=[^>]*\brel="stylesheet")[^>]*>', "", top)
    top = re.sub(r"<style\b[^>]*>.*?</style>", "", top, flags=re.S)
    top = re.sub(r"<script\b(?![^>]*ld\+json)[^>]*>.*?</script>", "", top, flags=re.S)
    return top + (
        f'<link {MARKER} rel="stylesheet" href="{BASE}assets/{CSS.name}?v={digest(CSS)}">'
        f'<script defer src="{BASE}assets/{JS.name}?v={digest(JS)}"></script></head>'
    )


def brand(href: str) -> str:
    return (f'<a class="brand" href="{href}"><img src="{BASE}assets/manzo-mark.svg" alt="" width="40" height="39">'
            "<span>MANZO AI</span></a>")


def signature() -> str:
    # One signature per page, as required by theme/inject-signature.py.
    return (f'<div class="manzo-identity-signature" data-manzo-signature="1"><a href="https://marcelojfc.github.io/manzo-ai/">'
            f'<img src="{BASE}assets/manzo-mark.svg" alt="" aria-hidden="true" width="34" height="33" loading="lazy">'
            "<span>Un progetto dell'ecosistema MANZO AI</span></a></div>")


def home(site: Path, loc: str, doc: str, pages: dict, entry: dict) -> str:
    t, old, quiz = T[loc], pages[loc], entry[loc]
    rows = inventory(loc)
    by_id = {row["id"]: row for row in rows}
    n = len(rows)
    go = lambda sub: route(site, f"{BASE}{loc}/{sub}/")
    course = lambda key: route(site, f"{BASE}{by_id[key]['route']}/")
    first = route(site, foundational_route(loc))
    links = "".join(f'<a href="{go(sub)}">{e(label)}</a>' for sub, label in t["nav"])
    langs = "".join(
        f'<a href="{route(site, f"{BASE}{code}/")}" lang="{code}" hreflang="{code}" aria-label="{T[code]["name"]}"'
        f'{" aria-current=" + chr(34) + "page" + chr(34) if code == loc else ""}>{code.upper()}</a>' for code in LOCALES)
    minutes = by_id["intro"]["duration_minutes"][0]

    lessons = "".join(
        f'<li><a href="{first if key == "intro" else course(key)}"><span class="lesson-title">{e(by_id[key]["title"])}</span>'
        + (f'<span class="lesson-note">{minutes} {t["min"]}</span>' if key == "intro" else "")
        + f"{ARROW}</a></li>" for key in LESSONS)
    skills = "".join(
        f'<li><a href="{course(key)}"><strong>{e(goal)}</strong><span>{e(by_id[key]["title"])}</span>'
        f'<small>{e(t["levels"][by_id[key]["level"]])}</small></a></li>' for key, goal in zip(SKILLS, t["goals"]))
    parts = " ".join(
        f'<button type="button" data-part{" data-invented" if i == 2 else ""}>{e(part)}</button>'
        for i, part in enumerate(t["parts"]))
    note = f'<small>{e(old["teacher_note"])}</small>' if loc != "it" else ""

    return head(doc) + f'''<body data-ma-surface="landing" class="home">
<a class="skip" href="#content">{e(t["skip"])}</a>
<header class="bar">{brand(route(site, f"{BASE}{loc}/"))}
<nav class="bar-links" aria-label="{e(t["main_nav"])}">{links}</nav>
<nav class="bar-langs" aria-label="{e(t["langs"])}">{langs}</nav>
<details class="bar-menu"><summary>{e(t["menu"])}</summary><nav aria-label="{e(t["menu"])}">{links}</nav></details></header>
<main id="content">
<section class="opening"><h1>{e(t["promise"])}</h1>
<div class="opening-say"><p>{e(t["lead"])}</p>
<p class="actions"><a class="button" href="{first}">{e(t["start"])}</a><a class="button quiet" href="{go(t["nav"][0][0])}">{e(t["all"].format(n=n))}</a></p></div></section>
<section class="trial" aria-labelledby="trial-title">
<h2 id="trial-title">{e(t["quiz"])}</h2>
<div class="trial-source"><h3>{e(quiz["sourceLabel"])}</h3><p>{e(quiz["source"])}</p></div>
<div class="trial-answer"><h3>{e(quiz["responseLabel"])}</h3><p class="claim">{e(t["before"])} {parts}</p></div>
<div class="trial-result" role="status" data-again="{e(t["again"])}"></div>
<div class="trial-solution" data-solution><p><strong>{e(t["found"])}</strong> {e(quiz["feedback"])}</p><a class="drill" href="{route(site, f"{BASE}{SPOT[loc]}/")}">{e(t["drill"])} {ARROW}</a> <a href="{course("checking")}">{e(t["learn"])} {ARROW}</a></div>
</section>
<section class="lessons" aria-labelledby="lessons-title"><div class="lead"><h2 id="lessons-title">{e(t["lessons"])}</h2><p>{e(t["lessons_lead"])}</p></div><ol>{lessons}</ol></section>
<section class="skills" aria-labelledby="skills-title"><h2 id="skills-title">{e(t["skills"])}</h2><ul>{skills}</ul>
<a class="button quiet" href="{go(t["nav"][0][0])}">{e(t["all"].format(n=n))}</a></section>
<section class="rule"><h2>{e(t["rule"])}</h2><a class="button" href="{go(t["critical"])}">{e(t["rule_cta"])}</a></section>
<section class="people">
<div><h2>{e(t["teach"])}</h2><p>{e(old["teacher"])}</p>{note}<a class="more" href="{course("teaching")}">{e(old["teacher_cta"])} {ARROW}</a></div>
<div><h2>{e(t["team"])}</h2><p>{e(old["professional_text"])}</p><a class="more" href="{course("build-safely")}">{e(old["professional_cta"])} {ARROW}</a></div></section>
<section class="author"><img src="{BASE}assets/manzo-mark.svg" alt="" width="240" height="234" loading="lazy">
<div><h2>{e(old["closing"])}</h2><p>{e(old["closing_text"])}</p><a class="more" href="{go(t["about"])}">{e(old["about"])} {ARROW}</a></div></section>
</main>
<footer class="site-footer"><p>{e(t["independent"])}</p><p><a href="mailto:{MAIL}">{e(t["contact"])}: {MAIL}</a></p>
{signature()}<span class="footer-links">{" · ".join(f'<a href="{go(sub)}">{e(label)}</a>' for sub, label in t["links"])} · <a href="{BASE}">{e(t["gate"])}</a></span></footer>
</body></html>'''


def entrance(site: Path, doc: str) -> str:
    n = len(inventory("en"))
    doors = "".join(
        f'<a class="door door-{loc}" lang="{loc}" hreflang="{loc}" href="{route(site, f"{BASE}{loc}/")}">'
        f'<span class="door-name">{T[loc]["name"]}</span><strong>{e(T[loc]["promise"])}</strong>'
        f'<span>{e(T[loc]["free"].format(n=n))}</span><b>{e(T[loc]["enter"])} {ARROW}</b></a>' for loc in LOCALES)
    return head(doc) + f'''<body data-ma-surface="portal" class="gate">
<header class="gate-top"><h1><img src="{BASE}assets/manzo-mark.svg" alt="" width="64" height="62"><span>MANZO AI</span></h1></header>
<main id="content" class="doors">{doors}</main>
<footer class="gate-foot">{signature()}<a href="mailto:{MAIL}">{MAIL}</a></footer>
</body></html>'''


def publish(site: Path) -> None:
    pages, entry = approved_copy()
    for source in (CSS, JS):
        shutil.copyfile(source, site / "assets" / source.name)
    outputs = {}
    for loc in LOCALES:
        path = site / loc / "index.html"
        outputs[path] = home(site, loc, path.read_text(encoding="utf-8"), pages, entry)
    path = site / "index.html"
    outputs[path] = entrance(site, path.read_text(encoding="utf-8"))
    for path, html in outputs.items():
        path.write_text(html, encoding="utf-8")


def verify(site: Path, final: bool) -> None:
    for rel in ("index.html", *(f"{loc}/index.html" for loc in LOCALES)):
        html = (site / rel).read_text(encoding="utf-8")

        def need(ok: bool, message: str) -> None:
            if not ok:
                raise RuntimeError(f"{rel}: {message}")

        need(html.count(MARKER) == 1, "Home 2027 missing or published twice")
        need(re.findall(r'<link\b[^>]*rel="stylesheet"[^>]*>', html).__len__() == 1, "more than one stylesheet")
        need(html.count("<h1") == 1 and html.count("<main") == 1, "one h1 and one main expected")
        need('rel="canonical"' in html, "canonical lost")
        # The entrance receives its JSON-LD from finalize-search-index.py, which runs next.
        need(not final or "application/ld+json" in html, "structured data missing")
        need(html.count('data-manzo-signature="1"') == 1, "one signature expected")
        for title in re.findall(r"<h[1-3]\b[^>]*>(.*?)</h[1-3]>", html, re.S):
            need(not re.sub(r"<[^>]+>", "", title).strip().endswith("."), "heading ends with a full stop")
        for href in re.findall(r'href="(/manzo-ai/[^"#]*)"', html):
            if not re.search(r"\.\w+(\?|$)", href):
                route(site, href)
        if rel != "index.html":
            need(html.count("data-part") == 3 and html.count("data-invented") == 1, "exercise incomplete")
            need(html.count('class="lesson-title"') == 5, "five lessons expected")
    for source in (CSS, JS):
        if (site / "assets" / source.name).read_bytes() != source.read_bytes():
            raise RuntimeError("Published asset differs: " + source.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--site", type=Path, required=True)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    if not args.verify_only:
        publish(args.site)
    verify(args.site, final=args.verify_only)
    print("PASS Home 2027: entrance and three language Homes")
