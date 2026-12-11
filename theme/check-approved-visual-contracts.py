#!/usr/bin/env python3
"""Sprint 2 MANZO AI release gate: protect approved visual/editorial components.

Read-only QA on the FINAL GitHub Pages bundle, after all course and Home
publishers. Does not impose a new design or rewrite content.
"""
from __future__ import annotations

import argparse
import hashlib
from html import unescape
from pathlib import Path
import re

BASE = Path(__file__).resolve().parent
LOCALES = {"it": "academy", "en": "academy", "es": "academia"}
ACADEMY_CARD = re.compile(
    r'<article\b(?=[^>]*\bdata-ma-course-card=["\']1["\'])[^>]*>.*?</article\s*>',
    re.I | re.S,
)
HOME_CARD = re.compile(
    r'<article\b(?=[^>]*\bdata-ma-v2-card=["\'][1-6]["\'])[^>]*>.*?</article\s*>',
    re.I | re.S,
)
TITLE = re.compile(r'<h([1-6])\b[^>]*>(.*?)</h\1>', re.I | re.S)
TEXT = re.compile(r'<[^>]+>')
SHEETS = (
    ("assets/design-system.css", "theme/design-system.css"),
    ("assets/mobile-nav.css", "theme/mobile-nav.css"),
    ("assets/home-magic-v2.css", "theme/home-magic-v2.css"),
    ("assets/academy-journeys.css", "theme/academy-journeys.css"),
    ("assets/learning-experience/guide.css", "product/learning-experience/guide.css"),
)


def check(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def text(html: str) -> str:
    return unescape(TEXT.sub("", html)).strip()


def inspect(site: Path) -> None:
    # Protect one common interaction system and its keyboard/motion alternatives.
    for staged, original in SHEETS:
        target, source = site / staged, BASE.parent / original
        check(target.is_file() and source.is_file(),
              "Missing approved stylesheet: " + staged)
        check(target.read_bytes() == source.read_bytes(),
              "Visual source drift: " + staged)
        css = target.read_text(encoding="utf-8")
        check(":focus-visible" in css and "prefers-reduced-motion:reduce" in css,
              "Missing accessible interaction fallback: " + staged)

    # Lock exact artwork and animation assets against the approved production release.
    visual_hashes={"assets/home-magic-v2.css":"d04744833149ba9dc654bcc33cb476f0fe12c1559def22ca0521a03d386986ca","assets/home-magic-v2.js":"69183d311b9f1501d6a6aec1f65e835e414cc6703f5ad60cad5a7ff4e847455f"}
    for path,expected in visual_hashes.items():
        check(hashlib.sha256((site/path).read_bytes()).hexdigest()==expected,"Approved Home asset changed: "+path)
    checked = 0
    for locale, segment in LOCALES.items():
        home = (site / locale / "index.html").read_text(encoding="utf-8")
        academy = (site / locale / segment / "index.html").read_text(encoding="utf-8")
        artwork=re.findall(r'<svg\b[^>]*data-ma-cognitive-flow="v1"[^>]*>.*?</svg>',home,re.S)
        check(len(artwork)==1 and hashlib.sha256(artwork[0].encode("utf-8")).hexdigest()=="0aa828fcaf24c8240543dc0be1fdba6f67f547eb827158fcd9fad674fc535de2","Approved Cognitive Flow SVG changed: "+locale)
        check('data-ma-surface="landing"' in home,
              "Missing branded Home surface: " + locale)
        check('data-ma-surface="learning"' in academy,
              "Missing Academy design surface: " + locale)
        check("assets/learning-experience/guide.css" in home and
              "assets/learning-experience/guide.css" in academy,
              "Home/Academy must share the approved course card CSS: " + locale)

        original = ACADEMY_CARD.findall(academy)
        unified = 'data-ma-unified-catalog="v1"' in academy
        if unified:
            from academy_catalog import inventory, home_showcase_ids
            check(len(original) == len(inventory(locale)), "Unified inventory incomplete: " + locale)
            selected = {re.search(r'data-ma-resource-id="([^"]+)"', card).group(1):card for card in original}
            original = [selected[key] for key in home_showcase_ids(inventory(locale))]
        featured = HOME_CARD.findall(home)
        check(len(original) == len(featured) == 6,
              "Exactly six native Academy cards expected: " + locale)
        for number, (src, displayed) in enumerate(zip(original, featured), 1):
            expected = re.sub(
                r"<article\b", f'<article data-ma-v2-card="{number}"',
                src, count=1, flags=re.I,
            )
            check(displayed == expected,
                  f"{locale}: Home card {number} differs from the Academy source")
            headings = TITLE.findall(src)
            check(len(headings) == 1 and headings[0][0] == "3" and
                  text(headings[0][1]) and not text(headings[0][1]).endswith("."),
                  f"{locale}: invalid Academy card title {number}")
            check(src.count('class="ma-course-cta"') == 1 and
                  src.count('class="ma-course-link"') == 1,
                  f"{locale}: approved single-link card/CTA contract lost {number}")
            checked += 1

        for title in TITLE.findall(home) + TITLE.findall(academy):
            check(not text(title[1]).endswith("."),
                  f"{locale}: terminal full stop reintroduced in a heading")
        title_tag = re.search(r"<title\b[^>]*>(.*?)</title\s*>", home, re.I | re.S)
        check(title_tag is not None and
              not text(title_tag.group(1).partition("|")[0]).endswith("."),
              "Home SEO headline ends with a forbidden full stop: " + locale)

        # The mobile entry point is the course catalog, not the teaching promotion.
        positions = [academy.find(value) for value in (
            'data-ma-pathways="v1"',
            'data-ma-journeys="v1"',
        ) + (() if unified else ('data-atl-feature="2026-11"',))]
        check(-1 not in positions and positions == sorted(positions) and
              len(set(positions)) == len(positions),
              "Academy catalog/paths/specialist order changed: " + locale)

        if unified:
            check(academy.index('data-ma-journeys="v1"') < academy.index('id="ma-catalog-grid-heading"'),
                  "Guided orientation must precede full inventory: " + locale)

    print("PASS Sprint 2 visual contract: 3 Home + 3 Academy, "
          f"{checked} canonical card instances, original CSS parity, "
          "keyboard focus, reduced motion, editorial punctuation and guided discovery UX")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--site", required=True, type=Path)
    inspect(p.parse_args().site)
