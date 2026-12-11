#!/usr/bin/env python3
"""Build the complete IT/EN/ES prompt-to-skill workshop and its text-only kits."""
from __future__ import annotations

import argparse
import csv
import hashlib
from html import escape
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import re
import shutil
import pa03_prompt as pa_prompt
import zipfile

from prompt_skill_i18n import ROUTES, ACADEMY, BASE

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "editorial/learning/prompt-vs-skill/skill-workshop"
SLUGS = {"it": "creare-skill-da-prompt", "en": "build-skill-from-prompt", "es": "crear-skill-desde-prompt"}
KEYS = ("inputs", "procedure", "output", "checks")
MARKER = 'data-skill-workshop-link="v1"'
SOURCES = ("https://agentskills.io/specification", "https://agentskills.io/home", "https://code.claude.com/docs/en/skills")


def e(value):
    return escape(str(value), quote=True)


def route(locale):
    return ROUTES[locale] + "/" + SLUGS[locale]


def load(locale):
    data = json.loads((SOURCE / f"{locale}.json").read_text(encoding="utf-8"))
    if len(data["steps"]) != 6 or len(data["tests"]) != 5:
        raise ValueError(f"Incomplete workshop content: {locale}")
    return data


def skill_text(t):
    d = t["defaults"]
    # JSON double-quoted strings are valid YAML scalars, including embedded colons.
    return "\n".join([
        "---", "name: " + d["name"],
        "description: " + json.dumps(d["description"], ensure_ascii=False), "---", "",
        "# " + d["name"], "",
        *[f'## {t["headings"][key]}\n\n{d[key]}\n' for key in KEYS],
    ])


def write_kit(dest, t):
    name = t["defaults"]["name"]
    cases = "\n\n".join(f'## {row[0]}\n\n{row[1]}\n\n{row[2]}' for row in t["tests"])
    instructions = "\n\n".join(f"{i}. {item}" for i, item in enumerate(t["install"], 1))
    records = io.StringIO(newline="")
    csv.writer(records).writerow(t["recordColumns"])
    files = {
        f"{name}/SKILL.md": skill_text(t),
        "START-HERE.md": f'# {t["title"]}\n\n{t["testFile"]}\n\n{instructions}\n\n## {t["testTitle"]}\n\n{cases}\n\n{t["testRecord"]}\n\n' + "\n".join(SOURCES) + "\n",
        "original-prompt.txt": t["prompt"] + "\n",
        "fixtures/complete.txt": t["fixture"] + "\n",
        "fixtures/insufficient.txt": t["fixtureShort"] + "\n",
        "fixtures/adversarial.txt": t["fixture"] + "\n\n" + t["tests"][4][1] + "\n",
        "test-results.csv": records.getvalue(),
    }
    with zipfile.ZipFile(dest / "example-kit.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for path, content in files.items():
            info = zipfile.ZipInfo(path, date_time=(2026, 12, 2, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, content.encode("utf-8"))


def cards(items, class_name="sw-cards"):
    return f'<div class="{class_name}">' + "".join(f'<article><h3>{e(title)}</h3><p>{e(body)}</p></article>' for title, body in items) + "</div>"


def build_page(locale, t, revision):
    parent = BASE + ROUTES[locale] + "/"
    canonical = "https://marcelojfc.github.io" + BASE + route(locale) + "/"
    alternates = "".join(f'<link rel="alternate" hreflang="{lang}" href="https://marcelojfc.github.io{BASE}{route(lang)}/">' for lang in SLUGS)
    languages = "".join(f'<a href="{BASE}{route(lang)}/" lang="{lang}" hreflang="{lang}"' + (' aria-current="page"' if lang == locale else "") + f'>{lang.upper()}</a>' for lang in SLUGS)
    anchors = ("method", "anatomy", "workshop", "tests")
    nav = "".join(f'<a href="#{anchor}">{e(label)}</a>' for anchor, label in zip(anchors, t["nav"]))
    flow = "".join(f'<li><strong>{e(title)}</strong><span>{e(body)}</span></li>' for title, body in t["flow"])
    steps = "".join(f'<article class="sw-step"><h3>{e(title)}</h3><p>{e(body)}</p><p class="sw-takeaway">{e(takeaway)}</p></article>' for title, body, takeaway in t["steps"])
    fields = []
    for key, label in t["fields"].items():
        hint = t["nameHint"] if key == "name" else t["descriptionHint"] if key == "description" else ""
        described = f' aria-describedby="hint-{key}"' if hint else ""
        control = (f'<input id="field-{key}" name="{key}" type="text" spellcheck="false" maxlength="64" value="{e(t["defaults"][key])}" required{described}>' if key == "name" else
                   f'<textarea id="field-{key}" name="{key}" rows="{3 if key == "description" else 5}"' + (' maxlength="1024"' if key == "description" else "") + f' required{described}>{e(t["defaults"][key])}</textarea>')
        fields.append(f'<div class="sw-field"><label for="field-{key}">{e(label)}</label>{control}' + (f'<small id="hint-{key}">{e(hint)}</small>' if hint else "") + "</div>")
    tests = "".join(f'<tr><th scope="row">{e(name)}</th><td>{e(probe)}</td><td>{e(result)}</td></tr>' for name, probe, result in t["tests"])
    sources = "".join(f'<li><a href="{e(url)}">{e(label)}</a></li>' for url, label in zip(SOURCES, t["sourceLabels"]))
    pc=pa_prompt.COPY[locale]
    config = json.dumps({**{key: t[key] for key in ("defaults", "headings", "valid", "invalidName", "invalidDescription", "required", "copied", "copyFailed", "downloaded", "resetDone", "converterCopied")}, "draft": {k:pc[k] for k in ("workshopConfirm","workshopCleared","workshopSaved","workshopRestored","workshopNone","workshopError")}}, ensure_ascii=False).replace("<", "\\u003c")
    schema = json.dumps({"@context": "https://schema.org", "@type": "LearningResource", "name": t["title"], "description": t["description"], "inLanguage": locale, "url": canonical, "learningResourceType": "Workshop", "isAccessibleForFree": True, "isPartOf": {"@type": "Course", "name": "Prompt vs Skill", "url": "https://marcelojfc.github.io" + parent}, "publisher": {"@type": "Organization", "name": "MANZO AI"}}, ensure_ascii=False).replace("<", "\\u003c")
    initial = e(skill_text(t))
    return f'''<!doctype html>
<html lang="{locale}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(t["title"])} · {e(t["nav"][2])} | MANZO AI</title><meta name="description" content="{e(t["description"])}">
<meta name="theme-color" content="#f6f8fc"><link rel="canonical" href="{canonical}">
{alternates}<link rel="alternate" hreflang="x-default" href="https://marcelojfc.github.io{BASE}{route("it")}/">
<meta property="og:type" content="article"><meta property="og:title" content="{e(t["title"])} | MANZO AI"><meta property="og:description" content="{e(t["description"])}"><meta property="og:url" content="{canonical}">
<link rel="stylesheet" href="{BASE}assets/skill-workshop.css?v={revision}"><script src="{BASE}assets/skill-workshop.js?v={revision}" defer></script>
<script type="application/ld+json">{schema}</script></head>
<body data-skill-workshop="v1"><a class="sw-skip" href="#content">{e(t["skip"])}</a>
<header class="sw-header"><div class="sw-shell sw-header-row"><a class="sw-brand" href="{BASE}{locale}/">MANZO<span>AI</span></a><a class="sw-back" href="{parent}">{e(t["back"])}</a><nav class="sw-languages" aria-label="{e(t["languages"])}">{languages}</nav></div></header>
<main id="content"><section class="sw-hero" data-ma-pedagogy-block="orientation"><div class="sw-shell sw-hero-grid"><div><p class="sw-eyebrow">{e(t["eyebrow"])}</p><h1>{e(t["headline"])}</h1><p class="sw-lead">{e(t["lead"])}</p><div class="sw-actions"><a class="sw-button" href="#workshop">{e(t["start"])}</a><a class="sw-text-link" href="#method">{e(t["exampleCta"])}</a></div><ul class="sw-meta">{"".join(f'<li>{e(item)}</li>' for item in t["meta"])}</ul></div>
<figure class="sw-flow"><figcaption>{e(t["flowLabel"])}</figcaption><ol>{flow}</ol><p><code>SKILL.md</code><span>{e(t["flowNote"])}</span></p></figure></div></section>
<div class="sw-section-nav"><nav class="sw-shell" aria-label="{e(t["title"])}">{nav}</nav></div>
<div class="sw-shell sw-body">{pa_prompt.workshop_intro(locale,t["prompt"])}<section class="sw-outcome"><h2>{e(t["outcomeTitle"])}</h2><p>{e(t["outcome"])}</p></section>
<section class="sw-section" aria-labelledby="decision-title"><p class="sw-eyebrow">PROMPT / TEMPLATE / SKILL</p><h2 id="decision-title">{e(t["decisionTitle"])}</h2>{cards(t["decision"], "sw-decision")}<p class="sw-note">{e(t["decisionNote"])}</p></section>
<section class="sw-section" id="method" data-ma-pedagogy-block="sequence"><p class="sw-eyebrow">{e(t["nav"][0])}</p><h2>{e(t["methodTitle"])}</h2><p class="sw-section-lead">{e(t["methodLead"])}</p><div class="sw-original"><p class="sw-eyebrow">{e(t["promptLabel"])}</p><blockquote>{e(t["prompt"])}</blockquote></div><div class="sw-steps">{steps}</div></section>
<section class="sw-section" id="anatomy"><p class="sw-eyebrow">SKILL.md</p><h2>{e(t["anatomyTitle"])}</h2><p class="sw-section-lead">{e(t["anatomyLead"])}</p>{cards(t["anatomy"], "sw-anatomy")}<div class="sw-folder-grid"><div><h3>{e(t["foldersTitle"])}</h3><p>{e(t["foldersLead"])}</p><pre class="sw-tree"><code>{e(t["defaults"]["name"])}/\n└── SKILL.md</code></pre></div><dl>{"".join(f'<div><dt><code>{e(name)}</code></dt><dd>{e(body)}</dd></div>' for name, body in t["folders"])}</dl></div><p class="sw-note">{e(t["loading"])}</p></section>
<section class="sw-section sw-lab" id="workshop" data-ma-pedagogy-block="practice"><p class="sw-eyebrow">{e(t["nav"][2])}</p><h2>{e(t["labTitle"])}</h2><p class="sw-section-lead">{e(t["labLead"])}</p><noscript><p class="sw-note">{e(t["noJs"])}</p></noscript>
<div class="sw-editor-grid"><form id="skill-form" class="sw-form"><h3>{e(t["formTitle"])}</h3><fieldset id="skill-fields" disabled><legend class="sw-sr">{e(t["formTitle"])}</legend>{"".join(fields)}</fieldset></form><div class="sw-preview"><div class="sw-preview-bar"><h3>{e(t["previewTitle"])}</h3><span>MARKDOWN</span></div><pre id="skill-preview" tabindex="0" aria-label="{e(t["previewTitle"])}"><code>{initial}</code></pre></div></div>
<div class="sw-lab-actions"><button class="sw-button" type="button" id="copy-skill" disabled>{e(t["copy"])}</button><button class="sw-button sw-button-light" type="button" id="download-skill" disabled>{e(t["download"])}</button><button class="sw-reset" type="button" id="reset-skill" disabled>{e(pc["resetExample"])}</button></div><p id="skill-draft-status" role="status" aria-live="polite">{e(pc["workshopNone"])}</p><p id="skill-validation" role="status" aria-live="polite"></p><p id="skill-status" role="status" aria-live="polite"></p>
<script type="application/json" id="skill-config">{config}</script></section>
<section class="sw-section sw-kit"><div><p class="sw-eyebrow">DOWNLOAD</p><h2>{e(t["packTitle"])}</h2><p>{e(t["packLead"])}</p><a class="sw-button" href="example-kit.zip" download>{e(t["packCta"])}</a></div><ol>{"".join(f'<li>{e(item)}</li>' for item in t["install"])}</ol></section>
<section class="sw-section" id="tests" data-ma-pedagogy-block="closure"><p class="sw-eyebrow">{e(t["nav"][3])}</p><h2>{e(t["testTitle"])}</h2><p class="sw-section-lead">{e(t["testLead"])}</p><div class="sw-table-wrap" tabindex="0" role="region" aria-label="{e(t["testTitle"])}"><table><caption class="sw-sr">{e(t["testTitle"])}</caption><thead><tr>{"".join(f'<th scope="col">{e(label)}</th>' for label in t["testColumns"])}</tr></thead><tbody>{tests}</tbody></table></div><p class="sw-note">{e(t["testRecord"])}</p><p class="sw-note">{e(pc["criteria"])}</p></section>
<section class="sw-section"><h2>{e(t["errorsTitle"])}</h2>{cards(t["errors"])}</section>
<section class="sw-section sw-converter"><h2>{e(t["converterTitle"])}</h2><p class="sw-section-lead">{e(t["converterLead"])}</p><pre id="conversion-prompt" tabindex="0"><code>{e(t["converter"])}</code></pre><button class="sw-button sw-button-light" type="button" id="copy-converter" disabled>{e(t["copyConverter"])}</button><p id="converter-status" role="status" aria-live="polite"></p></section>
<section class="sw-section sw-sources"><h2>{e(t["sourcesTitle"])}</h2><p>{e(t["sourcesLead"])}</p><ul>{sources}</ul><a class="sw-text-link" href="{parent}">{e(t["back"])}</a></section></div></main>
<footer class="sw-footer"><div class="sw-shell"><strong>{e(t["footer"])}</strong><p>{e(t["footerNote"])}</p></div></footer></body></html>'''


def link_parent(site, locale, t):
    path = site / ROUTES[locale] / "index.html"
    doc = path.read_text(encoding="utf-8")
    # Replace just this extension, preserving readings, activities and course progress.
    doc = re.sub(r'<aside\b[^>]*data-skill-workshop-link="v1".*?</aside>', "", doc, flags=re.S)
    aside = f'''<aside {MARKER} class="sw-parent" aria-labelledby="sw-parent-title"><p class="sw-eyebrow">{e(t["nav"][2])}</p><h2 id="sw-parent-title">{e(t["parentTitle"])}</h2><p>{e(t["parentLead"])}</p><a class="sw-button" href="{BASE}{route(locale)}/">{e(t["parentCta"])}</a></aside>'''
    token = '<section class="ps-shell ps-cross"'
    if token not in doc:
        raise RuntimeError(f"Course insertion point missing: {locale}")
    doc = doc.replace(token, aside + token, 1)
    if "assets/skill-workshop.css" not in doc:
        doc = doc.replace("</head>", f'<link rel="stylesheet" href="{BASE}assets/skill-workshop.css"></head>', 1)
    path.write_text(doc, encoding="utf-8")


class Inspect(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.h1 = 0
        self.lang = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "h1":
            self.h1 += 1
        if tag == "html":
            self.lang = attrs.get("lang")


def verify(site):
    for locale in SLUGS:
        t = load(locale)
        page = site / route(locale) / "index.html"
        doc = page.read_text(encoding="utf-8")
        parsed = Inspect()
        parsed.feed(doc)
        if parsed.lang != locale or parsed.h1 != 1 or len(parsed.ids) != len(set(parsed.ids)):
            raise RuntimeError(f"Invalid workshop document: {locale}")
        for anchor in ("method", "anatomy", "workshop", "tests", "skill-config"):
            if anchor not in parsed.ids:
                raise RuntimeError(f"Missing workshop section: {locale}/{anchor}")
        for lang in SLUGS:
            if f'hreflang="{lang}"' not in doc or BASE + route(lang) + "/" not in doc:
                raise RuntimeError(f"Missing reciprocal language: {locale}/{lang}")
        with zipfile.ZipFile(page.parent / "example-kit.zip") as kit:
            if kit.testzip() is not None or len(kit.namelist()) != 7:
                raise RuntimeError("Invalid example kit")
            if kit.read(t["defaults"]["name"] + "/SKILL.md").decode() != skill_text(t):
                raise RuntimeError(f"Kit/example mismatch: {locale}")
        parent = (site / ROUTES[locale] / "index.html").read_text(encoding="utf-8")
        if parent.count(MARKER) != 1 or BASE + route(locale) + "/" not in parent:
            raise RuntimeError(f"Missing parent-course discovery: {locale}")
    for name in ("skill-workshop.css", "skill-workshop.js"):
        if (site / "assets" / name).read_bytes() != (SOURCE / name).read_bytes():
            raise RuntimeError(f"Workshop asset mismatch: {name}")
    print("PASS skill workshop: 3 complete locales, reciprocal routes, 3 kits, parent discovery, unique IDs")


def publish(site):
    expected_keys = set(load("it"))
    revision = hashlib.sha256(b"".join((SOURCE / name).read_bytes() for name in ("skill-workshop.css", "skill-workshop.js"))).hexdigest()[:12]
    (site / "assets").mkdir(parents=True, exist_ok=True)
    for name in ("skill-workshop.css", "skill-workshop.js"):
        shutil.copyfile(SOURCE / name, site / "assets" / name)
    for locale in SLUGS:
        t = load(locale)
        if set(t) != expected_keys:
            raise RuntimeError(f"Incomplete translation keys: {locale}")
        dest = site / route(locale)
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "index.html").write_text(build_page(locale, t, revision), encoding="utf-8")
        write_kit(dest, t)
        link_parent(site, locale, t)
    verify(site)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--site", type=Path, required=True)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    verify(args.site) if args.verify_only else publish(args.site)
