#!/usr/bin/env python3
"""MANZO AI "Spot the error in 20 minutes": pre-test, guided practice, post-test.

The texts and cases live in editorial/learning/spot-the-error/{it,es,en}.json.
Every case is invented and labelled as such. The page keeps the learner's answers
in sessionStorage only: nothing is sent anywhere and nothing outlives the tab.

Runs before publish-home-2027.py (the Homes link here) and before the final
search gate (it adds the three URLs to the authoritative sitemap.xml). It also
adds one link to the practice from the three "How to verify AI answers" lessons.

  python3 theme/publish-spot-the-error.py --site _site
  python3 theme/publish-spot-the-error.py --site _site --verify-only
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import shutil
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / "editorial" / "learning" / "spot-the-error"
BASE = "/manzo-ai/"
ORIGIN = "https://marcelojfc.github.io"
CSS, JS = ROOT / "spot-the-error.css", ROOT / "spot-the-error.js"
HOME_CSS = ROOT / "home-2027.css"
LOCALES = ("it", "es", "en")
MARKER = 'data-ma-spot-error="1"'
LESSON = {
    "it": "it/impara/come-verificare-le-risposte-ai",
    "es": "es/aprende/como-verificar-las-respuestas-de-ia",
    "en": "en/learn/how-to-verify-ai-answers",
}
LESSON_LINK = {
    "it": "Allenati: trova l’errore in 20 minuti",
    "es": "Entrena: encuentra el error en 20 minutos",
    "en": "Practise: spot the error in 20 minutes",
}
OG_LOCALE = {"it": "it_IT", "es": "es_ES", "en": "en_US"}
TYPES = ("added", "number", "general", "cause", "who")


def e(text: object) -> str:
    return escape(str(text), quote=True)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def home_module():
    spec = importlib.util.spec_from_file_location("home_2027", ROOT / "publish-home-2027.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load(loc: str) -> dict:
    return json.loads((DATA / f"{loc}.json").read_text(encoding="utf-8"))


def errors(case: dict) -> list:
    return [part for part in case["parts"] if part.get("type")]


def check_data(loc: dict) -> None:
    """Pre- and post-test must be comparable: same size and same kinds of error."""
    shape = None
    for code, data in loc.items():
        if set(data["ui"]) != set(loc["it"]["ui"]) or set(data["ui"]["types"]) != set(TYPES):
            raise RuntimeError(f"{code}: interface texts differ from Italian")
        sets = data["sets"]
        if set(sets) != {"A", "B"}:
            raise RuntimeError(f"{code}: two sets A and B expected")
        kinds = {name: sorted(p["type"] for case in cases for p in errors(case)) for name, cases in sets.items()}
        sizes = {name: [len(case["parts"]) for case in cases] for name, cases in sets.items()}
        if kinds["A"] != kinds["B"] or sorted(kinds["A"]) != sorted(TYPES) or sizes["A"] != sizes["B"]:
            raise RuntimeError(f"{code}: sets A and B are not parallel")
        for cases in sets.values():
            for case in cases:
                if not errors(case) or not all(p.get("why") for p in case["parts"]):
                    raise RuntimeError(f"{code}: every case needs an error and every part a reason")
        if [step["type"] for step in data["lesson"]] != list(TYPES):
            raise RuntimeError(f"{code}: one practice step per kind of error, in order")
        for step in data["lesson"]:
            if len(errors(step["practice"])) != 1 or step["example"]["wrong"] not in step["example"]["answer"]:
                raise RuntimeError(f"{code}: practice needs exactly one error and a visible example")
        if len(errors(data["bonus"])) < 2:
            raise RuntimeError(f"{code}: the extra test needs at least two errors")
        current = (sizes["A"], [len(step["practice"]["parts"]) for step in data["lesson"]], len(data["bonus"]["parts"]))
        if shape is None:
            shape = current
        elif current != shape:
            raise RuntimeError(f"{code}: cases differ in shape from Italian")


def head(loc: str, data: dict, routes: dict) -> str:
    url = f"{ORIGIN}{BASE}{routes[loc]}/"
    title, desc = e(data["meta"]["title"]), e(data["meta"]["description"])
    alternates = "".join(
        f'<link rel="alternate" hreflang="{code}" href="{ORIGIN}{BASE}{routes[code]}/">' for code in LOCALES)
    return (
        f'<!doctype html><html lang="{loc}"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<title>{title}</title><meta name="description" content="{desc}"><meta name="robots" content="index,follow">'
        f'{alternates}<link rel="canonical" href="{url}"><link rel="icon" type="image/svg+xml" href="{BASE}logo.svg">'
        '<meta name="theme-color" content="#ffffff"><meta property="og:type" content="website"><meta property="og:site_name" content="MANZO AI">'
        f'<meta property="og:locale" content="{OG_LOCALE[loc]}"><meta property="og:title" content="{title}">'
        f'<meta property="og:description" content="{desc}"><meta property="og:url" content="{url}">'
        f'<meta property="og:image" content="{ORIGIN}{BASE}og-{loc}.png"><meta name="twitter:card" content="summary_large_image">'
        f'<link rel="stylesheet" href="{BASE}assets/{HOME_CSS.name}?v={digest(HOME_CSS)}">'
        f'<link {MARKER} rel="stylesheet" href="{BASE}assets/{CSS.name}?v={digest(CSS)}">'
        f'<script defer src="{BASE}assets/{JS.name}?v={digest(JS)}"></script></head>'
    )


def page(site: Path, loc: str, data: dict, routes: dict, home) -> str:
    t, ui = home.T[loc], data["ui"]
    go = lambda sub: home.route(site, f"{BASE}{loc}/{sub}/")
    links = "".join(f'<a href="{go(sub)}">{e(label)}</a>' for sub, label in t["nav"])
    langs = "".join(
        f'<a href="{BASE}{routes[code]}/" lang="{code}" hreflang="{code}" aria-label="{home.T[code]["name"]}"'
        f'{" aria-current=" + chr(34) + "page" + chr(34) if code == loc else ""}>{code.upper()}</a>' for code in LOCALES)
    steps = "".join(f"<li>{e(step)}</li>" for step in ui["steps"])
    payload = {key: data[key] for key in ("ui", "sets", "lesson", "bonus")}
    payload["lessonHref"] = f"{BASE}{LESSON[loc]}/"
    blob = json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c")
    return head(loc, data, routes) + f'''<body data-ma-surface="lab" class="spot">
<a class="skip" href="#content">{e(t["skip"])}</a>
<header class="bar">{home.brand(home.route(site, f"{BASE}{loc}/"))}
<nav class="bar-links" aria-label="{e(t["main_nav"])}">{links}</nav>
<nav class="bar-langs" aria-label="{e(t["langs"])}">{langs}</nav>
<details class="bar-menu"><summary>{e(t["menu"])}</summary><nav aria-label="{e(t["menu"])}">{links}</nav></details></header>
<main id="content" class="spot-main">
<section class="spot-intro" data-spot-intro><p class="spot-eyebrow">{e(ui["eyebrow"])}</p><h1>{e(ui["h1"])}</h1>
<p class="spot-lead">{e(ui["lead"])}</p><ol class="spot-steps">{steps}</ol>
<p class="spot-note">{e(ui["privacy"])}</p><p class="spot-note">{e(ui["honest"])}</p>
<p class="actions" data-spot-actions hidden><button type="button" class="button" data-spot-start>{e(ui["start"])}</button></p>
<noscript><p class="spot-note">{e(ui["noscript"])} <a href="{BASE}{LESSON[loc]}/">{e(home.T[loc]["learn"])}</a></p></noscript></section>
<section class="spot-app" data-spot-app aria-live="polite" hidden></section>
<script type="application/json" id="spot-data">{blob}</script>
</main>
<footer class="site-footer"><p>{e(t["independent"])}</p><p><a href="mailto:{home.MAIL}">{e(t["contact"])}: {home.MAIL}</a></p>
{home.signature()}<span class="footer-links">{" · ".join(f'<a href="{go(sub)}">{e(label)}</a>' for sub, label in t["links"])} · <a href="{BASE}">{e(t["gate"])}</a></span></footer>
</body></html>'''


def link_lesson(site: Path, loc: str, routes: dict) -> None:
    path = site / LESSON[loc] / "index.html"
    html = path.read_text(encoding="utf-8")
    if MARKER in html:
        return
    anchor = '<div class="dc-actions">'
    if html.count(anchor) != 1:
        raise RuntimeError("Lesson actions not found: " + LESSON[loc])
    link = f'<a {MARKER} href="{BASE}{routes[loc]}/">{e(LESSON_LINK[loc])}</a>'
    start = html.index(anchor)
    end = html.index("</div>", start)
    path.write_text(html[:end] + link + html[end:], encoding="utf-8")


def add_to_sitemap(site: Path, routes: dict) -> None:
    path = site / "sitemap.xml"
    xml = path.read_text(encoding="utf-8")
    entries = "".join(
        f"  <url>\n    <loc>{ORIGIN}{BASE}{routes[loc]}/</loc>\n  </url>\n"
        for loc in LOCALES if f"<loc>{ORIGIN}{BASE}{routes[loc]}/</loc>" not in xml)
    if entries:
        path.write_text(xml.replace("</urlset>", entries + "</urlset>", 1), encoding="utf-8")


def publish(site: Path) -> None:
    home = home_module()
    datas = {loc: load(loc) for loc in LOCALES}
    check_data(datas)
    routes = {loc: datas[loc]["route"] for loc in LOCALES}
    for source in (CSS, JS, HOME_CSS):
        shutil.copyfile(source, site / "assets" / source.name)
    for loc in LOCALES:
        target = site / routes[loc] / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(page(site, loc, datas[loc], routes, home), encoding="utf-8")
        link_lesson(site, loc, routes)
    add_to_sitemap(site, routes)


def verify(site: Path) -> None:
    datas = {loc: load(loc) for loc in LOCALES}
    check_data(datas)
    routes = {loc: datas[loc]["route"] for loc in LOCALES}
    sitemap = (site / "sitemap.xml").read_text(encoding="utf-8")
    for loc in LOCALES:
        rel = routes[loc] + "/index.html"
        html = (site / rel).read_text(encoding="utf-8")

        def need(ok: bool, message: str) -> None:
            if not ok:
                raise RuntimeError(f"{rel}: {message}")

        need(html.count(MARKER) == 1, "page marker missing or doubled")
        need(html.count("<h1") == 1 and html.count("<main") == 1, "one h1 and one main expected")
        need(f'<link rel="canonical" href="{ORIGIN}{BASE}{routes[loc]}/">' in html, "canonical missing")
        need(html.count('data-manzo-signature="1"') == 1, "one signature expected")
        need("fetch(" not in JS.read_text(encoding="utf-8") and "localStorage" not in JS.read_text(encoding="utf-8"),
             "the practice must not send or keep answers")
        need(f"<loc>{ORIGIN}{BASE}{routes[loc]}/</loc>" in sitemap, "not in sitemap.xml")
        lesson = (site / LESSON[loc] / "index.html").read_text(encoding="utf-8")
        need(lesson.count(f'{MARKER} href="{BASE}{routes[loc]}/"') == 1, "lesson does not link the practice")
        for title in re.findall(r"<h[1-3]\b[^>]*>(.*?)</h[1-3]>", html, re.S):
            need(not re.sub(r"<[^>]+>", "", title).strip().endswith("."), "heading ends with a full stop")
    for source in (CSS, JS, HOME_CSS):
        if (site / "assets" / source.name).read_bytes() != source.read_bytes():
            raise RuntimeError("Published asset differs: " + source.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--site", type=Path, required=True)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    if not args.verify_only:
        publish(args.site)
    verify(args.site)
    print("PASS Spot the error: three languages, parallel tests, linked from the lessons")
