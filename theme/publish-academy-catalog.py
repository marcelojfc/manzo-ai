#!/usr/bin/env python3
"""Final Academy assembly: one inventory, one search and one set of native cards.

Run after all legacy course/Home publishers. Keep their source content intact,
replace only the catalogue main, and synchronise the Home's six featured cards.
"""
from __future__ import annotations
import argparse
import hashlib
from html import escape
from html.parser import HTMLParser
import importlib.util
import json
from pathlib import Path
import re
import shutil

from academy_catalog import BASE, ROOT, LOCALES, HUBS, FEATURED, FOUNDATIONS, inventory, foundational_route, home_showcase_ids
from teaching_reading_companion import ROUTES as READING_ROUTES

SOURCE = ROOT / "product/learning-experience"
MARKER = 'data-ma-unified-catalog="v1"'
SEO_TITLES = {"it":"AI Academy: corsi e laboratori gratuiti | MANZO AI", "en":"Free AI courses and practical labs | MANZO AI Academy", "es":"Cursos de inteligencia artificial gratis | MANZO AI"}

CARD = re.compile(r'<article\b(?=[^>]*\bdata-ma-course-card=["\']1["\'])[^>]*>.*?</article\s*>', re.I | re.S)

def module(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / "theme" / filename)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded

CARD_RENDERER = module("academy_card_renderer", "publish-learning-experience.py").course_card

def e(value):
    return escape(str(value), quote=True)

def section(doc, attribute):
    start = re.search(r'<section\b(?=[^>]*' + re.escape(attribute) + r')[^>]*>', doc)
    if not start:
        raise RuntimeError("Required Academy section missing: " + attribute)
    depth = 1
    for token in re.finditer(r'</?section\b[^>]*>', doc[start.end():], re.I):
        depth += -1 if token.group().startswith("</") else 1
        if depth == 0:
            return doc[start.start():start.end() + token.end()]
    raise RuntimeError("Unbalanced Academy section")

PUBLIC_ORIGIN = "https://marcelojfc.github.io/"
DISCOVERY_MARKER = 'data-ma-academy-discovery="1"'

def iso_minutes(n):
    hours,minutes=divmod(n,60)
    return "PT"+(str(hours)+"H" if hours else "")+(str(minutes)+"M" if minutes else "")

def duration_markup(row,t):
    label=t["durationLabel"];minutes=row["duration_minutes"]
    if minutes is None:
        return f'<span data-ma-duration="unknown">{e(t["durationUnknown"])}</span>'
    def one(n):
        h,m=divmod(n,60)
        value=" ".join(part for part in (f"{h} h" if h else "",f"{m} min" if m else "") if part)
        return f'<time datetime="{iso_minutes(n)}">{e(value)}</time>'
    body="–".join(one(n) for n in minutes)
    return f'<span data-ma-duration="estimated">{e(label)} · {body}</span>'

def discovery_data(locale, rows, t):
    """Describe only the actual rendered catalogue; preserve native edition URLs."""
    hub = PUBLIC_ORIGIN.rstrip("/") + BASE + HUBS[locale] + "/"
    items = []
    native = {r["id"]: r for r in inventory("it")}
    for position, row in enumerate(rows, 1):
        content_row = native[row["id"]] if row["language"] != locale else row
        item = {
            "@type": ["Course", "LearningResource"] if row["kind_key"] == "course" else "LearningResource",
            "url": PUBLIC_ORIGIN.rstrip("/") + BASE + row["route"] + "/",
            "name": content_row["title"],
            "description": content_row["summary"],
            "teaches": content_row["outcome"],
            "provider": {"@type": "Organization", "@id": PUBLIC_ORIGIN.rstrip("/") + BASE + "#organization", "name": "MANZO AI"},
            "educationalLevel": content_row["level"],
            "learningResourceType": content_row["kind_key"],
            "inLanguage": row["language"],
            "isAccessibleForFree": True,
        }
        if row["prerequisite"]:
            prerequisite = next(r for r in (inventory(row["language"]) if row["language"] != locale else rows) if r["id"] == row["prerequisite"])
            # The prerequisite is an editorial recommendation, not a mandatory
            # competency or enrolment requirement. Keep that distinction in JSON-LD.
            labels = {"it": "Modulo consigliato", "en": "Recommended module", "es": "Módulo recomendado"}
            item["mentions"] = {"@type": "LearningResource",
                "url": PUBLIC_ORIGIN.rstrip("/") + BASE + prerequisite["route"] + "/",
                "name": prerequisite["title"], "inLanguage": row["language"],
                "description": labels[row["language"]] + ": " + prerequisite["outcome"]}
        minutes=content_row["duration_minutes"]
        if minutes is not None and len(minutes)==1:
            item["timeRequired"]=iso_minutes(minutes[0])
        items.append({"@type": "ListItem", "position": position, "item": item})
    return {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "@id": hub + "#collection",
        "url": hub,
        "name": SEO_TITLES[locale],
        "description": t["lead"].format(total=len(rows)),
        "inLanguage": locale,
        "isAccessibleForFree": True,
        "publisher": {"@type": "Organization", "name": "MANZO AI", "url": PUBLIC_ORIGIN.rstrip("/") + BASE},
        "mainEntity": {"@type": "ItemList", "numberOfItems": len(items), "itemListElement": items},
    }

def inject_discovery(doc, locale, rows, t):
    doc = re.sub(r'<script\b(?=[^>]*' + DISCOVERY_MARKER + r')[^>]*>.*?</script\s*>', "", doc, flags=re.S | re.I)
    payload = json.dumps(discovery_data(locale, rows, t), ensure_ascii=False).replace("<", "\\u003c")
    if "</head>" not in doc:
        raise RuntimeError("Academy head missing: " + locale)
    return doc.replace("</head>", '<script type="application/ld+json" ' + DISCOVERY_MARKER + '>' + payload + '</script></head>', 1)

def render_card(row, rows, t, *, presentation=None):
    previous = next((r for r in rows if r["id"] == row["prerequisite"]), None)
    required = previous["title"].rstrip(". ?") if previous else t["noPrerequisite"]
    level = t["levels"][row["level"]]
    facts = [level]
    if row["language"] != row["route"].split("/")[0]:
        raise RuntimeError("Incorrect edition language: " + row["id"])
    if row["id"] == "teaching":
        facts.append(t["italianOnly"])
    elif row.get("facts") and row["id"]!="enterprise-nervous-system":
        facts.append(row["facts"][0])
    item = dict(row, kind=t["formats"][row["kind_key"]], facts=facts,
                description=row["summary"], pathHint=required)
    if presentation:
        item.update(presentation)
    labels = dict(featured=level, orientationLabel=t["prerequisite"], open=item.get("cta", {"it": {"lesson":"Inizia la lezione","course":"Inizia il corso","lab":"Apri il laboratorio"}, "en":{"lesson":"Start lesson","course":"Start course","lab":"Open the lab"}, "es":{"lesson":"Inicia la lección","course":"Inicia el curso","lab":"Abre el laboratorio"}}[t["locale"]][row["kind_key"]]))
    markup = CARD_RENDERER(item, labels, 2)
    if not presentation:
        markup=markup.replace('<div class="ma-course-facts">', '<div class="ma-course-facts">'+duration_markup(row,t),1)
    if row["language"] != t["locale"]:
        markup = markup.replace('<a class="ma-course-link"', f'<a hreflang="{e(row["language"])}" class="ma-course-link"', 1)
    # One type badge; the shared renderer's second badge repeats it for non-featured cards.
    markup = re.sub(r'<span class="ma-course-series">.*?</span>', "", markup)
    attributes = f' data-ma-path="{e(row["path"])}" data-ma-resource-id="{e(row["id"])}" data-ma-level="{e(row["level"])}" data-ma-format="{e(row["kind_key"])}"'
    if row["id"] in FEATURED:
        attributes += f' data-ma-featured-order="{FEATURED.index(row["id"]) + 1}"'
    # Search includes the task, prerequisite, level and resource type in this language.
    search = " ".join((row["title"], row["description"], row["summary"], row["outcome"], required, level, item["kind"], row["id"], row.get("keywords",""), t["paths"][row["path"]], t["topics"][row["category"]]))
    markup = re.sub(r'data-ma-search="[^"]*"', lambda _: 'data-ma-search="' + e(search) + '"', markup)
    skills = t["skills"].get(row["id"])
    if skills:
        hint = f'<span class="ma-course-orientation"><strong>{e(t["skillsLabel"])}</strong> · {e(skills)}</span>'
        markup = markup.replace('<div class="ma-course-facts">', hint + '<div class="ma-course-facts">', 1)
    if row["id"] == "enterprise-nervous-system":
        attributes += ' id="enterprise-nervous-system"'
    return markup.replace("<article", "<article" + attributes, 1)

def render(locale, rows, t, journeys):
    options = lambda values: '<option value="all">' + e(t["all"]) + '</option>' + "".join(f'<option value="{e(key)}">{e(label)}</option>' for key, label in values.items())
    path_options = {f"path:{key}": f"{label} ({sum(row['path'] == key for row in rows)})" for key, label in t["paths"].items()}
    topic_options = options({}) + f'<optgroup label="{e(t["pathGroup"])}">' + "".join(f'<option value="{e(key)}">{e(label)}</option>' for key, label in path_options.items()) + '</optgroup>' + f'<optgroup label="{e(t["topicGroup"])}">' + "".join(f'<option value="{e(key)}">{e(label)}</option>' for key, label in t["topics"].items()) + '</optgroup>'
    selectors = "".join(f'<label class="ma-catalog-select-label" for="ma-select-{key}">{e(t[key])}<select id="ma-select-{key}" aria-label="{e(t[key])}" data-ma-select="{key}">{topic_options if key == "topic" else options(t[plural])}</select></label>' for key, plural in (("topic", "topics"), ("level", "levels"), ("format", "formats")))
    cards = "".join(render_card(row, rows, t) for row in rows)
    native_count = sum(row["language"] == locale for row in rows)
    availability = f'<p data-ma-native-count="{native_count}">{e(t["nativeCount"].format(native=native_count,total=len(rows)))}</p>'
    companion = ""
    if locale in READING_ROUTES:
        companion = f'<p data-ma-teaching-companion="1">{e(t["teachingPartial"])} <a href="{BASE}{READING_ROUTES[locale]}">{e(t["teachingRead"])}</a></p>'
    return f'''<section class="ma-pathways ma-academy-catalog" data-ma-pathways="v1" {MARKER} data-ma-academy-locale="{locale}" aria-labelledby="ma-catalog-title">
<header class="ma-catalog-hero"><p class="ma-catalog-kicker">MANZO AI / ACADEMY</p><h1 id="ma-catalog-title">{e(t["title"])}</h1><p class="ma-catalog-lead">{e(t["lead"].format(total=len(rows)))}</p><p>{e(t["disclosure"])}</p></header>
<div class="ma-catalog-body"><aside class="ma-catalog-first" aria-labelledby="ma-catalog-first-title"><div><p>{e(t["first"])}</p><h2 id="ma-catalog-first-title">{e(t["beginner"])}</h2><p>{e(t["beginnerLead"])}</p><small>{e(t["noPrerequisite"])}</small></div><div class="ma-catalog-first-actions"><a class="ma-journey-start" href="{e(foundational_route(locale))}">{e(t["begin"])}</a><a href="#ma-journey-title-{locale}">{e(t["seePlan"])}</a><a href="#ma-catalog-grid-heading">{e(t["browse"])}</a></div></aside>
{journeys}
<div class="ma-catalog-heading"><h2 id="ma-catalog-grid-heading">{e(t["catalog"])}</h2><p class="ma-catalog-count" role="status" aria-live="polite" aria-atomic="true"><strong data-ma-count>{len(rows)}</strong> {e(t["count"].format(total=len(rows)))}</p></div>
{availability}{companion}
<fieldset class="ma-unified-controls" disabled><legend class="ma-visually-hidden">{e(t["search"])}</legend><label class="ma-unified-search" for="ma-course-search">{e(t["search"])}<input id="ma-course-search" type="search" placeholder="{e(t["placeholder"])}" autocomplete="off"></label>{selectors}<button type="button" data-ma-clear hidden>{e(t["reset"])}</button></fieldset>
<noscript><p>{e(t["noJs"])}</p></noscript><div class="ma-catalog-empty" data-ma-empty hidden><h3>{e(t["empty"])}</h3><p>{e(t["emptyHint"])}</p></div>
<div class="ma-course-grid" data-ma-course-grid>{cards}</div><p class="ma-catalog-disclaimer">{e(t["disclosure"])}</p></div></section>'''

def featured_cards(doc):
    return {int(re.search(r'data-ma-featured-order="(\d+)"', card).group(1)): card for card in CARD.findall(doc) if "data-ma-featured-order=" in card}

def showcase_cards(doc, locale):
    by_id={re.search(r'data-ma-resource-id="([^"]+)"', card).group(1):card for card in CARD.findall(doc)}
    return {i:by_id[key] for i,key in enumerate(home_showcase_ids(inventory(locale)),1)}

def synchronise_home(site, locale, cards):
    page = site / locale / "index.html"
    doc = page.read_text(encoding="utf-8")
    def replace(match):
        old = match.group()
        order = re.search(r'data-ma-v2-card="(\d+)"', old)
        if order:
            number = int(order.group(1))
            return cards[number].replace("<article", f'<article data-ma-v2-card="{number}"', 1)
        return old
    if 'data-ma-home-v2="preview"' in doc:
        doc = CARD.sub(replace, doc)
    page.write_text(doc, encoding="utf-8")

class Inspect(HTMLParser):
    def __init__(self):
        super().__init__(); self.ids = []; self.resources = []; self.h1 = 0
    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if "id" in data: self.ids.append(data["id"])
        if "data-ma-resource-id" in data: self.resources.append(data["data-ma-resource-id"])
        if tag == "h1": self.h1 += 1

def verify(site):
    for locale in LOCALES:
        rows = inventory(locale)
        doc = (site / HUBS[locale] / "index.html").read_text(encoding="utf-8")
        parsed = Inspect(); parsed.feed(doc)
        t = dict(json.loads((SOURCE / "catalog-ui.json").read_text(encoding="utf-8"))[locale], locale=locale)
        blocks = re.findall(r'<script\b(?=[^>]*' + DISCOVERY_MARKER + r')[^>]*>(.*?)</script\s*>', doc, flags=re.S | re.I)
        if len(blocks) != 1 or json.loads(blocks[0]) != discovery_data(locale, rows, t):
            raise RuntimeError("Academy discovery metadata drift: " + locale)
        if doc.count(MARKER) != 1 or parsed.resources != [row["id"] for row in rows]:
            raise RuntimeError("Incomplete or duplicated public inventory: " + locale)
        if doc.index('data-ma-journeys="v1"') >= doc.index('id="ma-catalog-grid-heading"'):
            raise RuntimeError("Guided discovery must precede catalogue: " + locale)
        if parsed.h1 != 1 or len(parsed.ids) != len(set(parsed.ids)):
            raise RuntimeError("Invalid Academy document structure: " + locale)
        if CARD.findall(doc)!=[render_card(row, rows, t) for row in rows]:
            raise RuntimeError("Rendered editorial card drift: "+locale)
        for row in rows:
            if len(row["title"].rstrip(". "))>60:raise RuntimeError("Card title exceeds editorial limit: "+row["id"])
            target = site / row["route"] / "index.html"
            if not target.is_file():
                raise RuntimeError("Unpublished Academy resource: " + row["route"])
            target_html = target.read_text(encoding="utf-8")
            if not re.search(r'<html\b[^>]*\blang=["\']' + re.escape(row["language"]) + r'["\']', target_html, re.I):
                raise RuntimeError("Incorrect target page language: " + row["route"])
        native_count = sum(row["language"] == locale for row in rows)
        if doc.count(f'data-ma-native-count="{native_count}"') != 1:
            raise RuntimeError("Native edition count drift: " + locale)
        if locale in READING_ROUTES and (doc.count('data-ma-teaching-companion="1"') != 1 or not (site / READING_ROUTES[locale] / "index.html").is_file()):
            raise RuntimeError("Missing localized teaching materials: " + locale)
        if f'<strong data-ma-count>{len(rows)}</strong>' not in doc or doc.count('id="ma-course-search"') != 1:
            raise RuntimeError("Incorrect public count/search: " + locale)
        for removed in ('data-ma-v2-academy="preview"', 'class="ps-academy-discovery"', 'data-atl-feature="2026-11"'):
            if removed in doc: raise RuntimeError("Fragmented legacy catalogue survived: " + locale)
        if foundational_route(locale) not in doc:
            raise RuntimeError("M01 entry missing: " + locale)
        feature = featured_cards(doc)
        if len(feature) != len(FEATURED): raise RuntimeError("Home featured selection lost")
        home = (site / locale / "index.html").read_text(encoding="utf-8")
        if 'data-ma-home-v2="preview"' in home:
            for index, card in showcase_cards(doc, locale).items():
                if card.replace("<article", f'<article data-ma-v2-card="{index}"', 1) not in home:
                    raise RuntimeError("Home/Academy component drift")
            if e(foundational_route(locale)) not in home:
                raise RuntimeError("Home still starts after M01")
    for name in ("catalog.js", "catalog.css"):
        if (site / "assets/learning-experience" / name).read_bytes() != (SOURCE / name).read_bytes():
            raise RuntimeError("Unified Academy asset drift: " + name)
    print(f"PASS unified Academy: {len(inventory('it'))} unique resources × 3 locales, one search, published routes, M01 entry, shared featured cards")

def publish(site):
    translations = json.loads((SOURCE / "catalog-ui.json").read_text(encoding="utf-8"))
    revision = hashlib.sha256(b"".join((SOURCE / name).read_bytes() for name in ("catalog.js", "catalog.css"))).hexdigest()[:12]
    assets = site / "assets/learning-experience"; assets.mkdir(parents=True, exist_ok=True)
    for name in ("catalog.js", "catalog.css"):
        shutil.copyfile(SOURCE / name, assets / name)
    for locale in LOCALES:
        path = site / HUBS[locale] / "index.html"
        doc = path.read_text(encoding="utf-8")
        journeys = section(doc, 'data-ma-journeys="v1"')
        t = dict(translations[locale], locale=locale)
        match = re.search(r'(<main\b[^>]*>).*?(</main\s*>)', doc, re.I | re.S)
        if not match: raise RuntimeError("Academy main missing")
        doc = doc[:match.start()] + match.group(1) + render(locale, inventory(locale), t, journeys) + match.group(2) + doc[match.end():]
        doc = re.sub(r'<(?:link|script)\b[^>]*data-ma-unified-assets=["\'][^"\']+["\'][^>]*(?:></script>|>)', "", doc)
        links = f'<link data-ma-unified-assets="css" rel="stylesheet" href="{BASE}assets/learning-experience/catalog.css?v={revision}"><script data-ma-unified-assets="js" src="{BASE}assets/learning-experience/catalog.js?v={revision}" defer></script>'
        doc = doc.replace("</head>", links + "</head>", 1)
        doc = re.sub(r'<title\b[^>]*>.*?</title>', '<title>' + e(SEO_TITLES[locale]) + '</title>', doc, count=1, flags=re.I | re.S)
        lead=t["lead"].format(total=len(inventory(locale)))
        for attribute, key, value in (("name", "description", lead),
                                      ("property", "og:title", SEO_TITLES[locale]),
                                      ("property", "og:description", lead),
                                      ("name", "twitter:title", SEO_TITLES[locale]),
                                      ("name", "twitter:description", lead)):
            pattern = r'<meta\b(?=[^>]*' + attribute + r'=["\']' + re.escape(key) + r'["\'])[^>]*>'
            doc = re.sub(pattern, f'<meta {attribute}="{key}" content="{e(value)}">', doc, flags=re.I)
        doc = inject_discovery(doc, locale, inventory(locale), t)
        # All existing lesson/course URLs and the Academy canonical identity remain stable.
        path.write_text(doc, encoding="utf-8")
        synchronise_home(site, locale, showcase_cards(doc, locale))
    verify(site)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(); parser.add_argument("--site", type=Path, required=True); parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args(); verify(args.site) if args.verify_only else publish(args.site)
