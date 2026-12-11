"""Verify the textual companion separately from full-course localization."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parents[4]
SPEC = importlib.util.spec_from_file_location("reading_companion", ROOT / "theme/teaching_reading_companion.py")
COMPANION = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(COMPANION)

class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.ids = []
        self.hrefs = []
        self.alternates = {}
        self.h1 = 0
        self.headings = []
        self.feed(html)
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a: self.ids.append(a["id"])
        if tag == "h1": self.h1 += 1
        if tag in ("h1","h2","h3","h4","h5","h6"): self.headings.append(int(tag[1]))
        if tag == "a": self.hrefs.append(a.get("href", ""))
        if tag == "link" and a.get("rel") == "alternate": self.alternates[a["hreflang"]] = a["href"]

class CompanionTests(unittest.TestCase):
    def test_native_scope_and_fragments(self):
        for locale in ("en", "es"):
            with self.subTest(locale=locale):
                html = COMPANION.render(locale)
                page = Page(html)
                self.assertEqual(page.h1, 1)
                self.assertTrue(all(b<=a+1 for a,b in zip(page.headings,page.headings[1:])),page.headings)
                self.assertEqual(len(page.ids), len(set(page.ids)))
                self.assertEqual(html.count("data-ma-reading-module="), 5)
                self.assertEqual(html.count("data-ma-text-slide="), 15)
                self.assertTrue(all(h[1:] in page.ids for h in page.hrefs if h.startswith("#")))
                self.assertEqual(set(page.alternates), {"en", "es"})
                for lang, route in COMPANION.ROUTES.items():
                    self.assertEqual(page.alternates[lang], COMPANION.ORIGIN + COMPANION.BASE + route)
                self.assertIn(COMPANION.BASE + COMPANION.ITALIAN, page.hrefs)
                self.assertIn(COMPANION.e(COMPANION.COPY[locale]["notice"]), html)
                self.assertNotIn('"@type": "Course"', html)
                self.assertNotIn('"timeRequired":', html)

    def test_heading_normalization_preserves_text_and_later_hierarchy(self):
        raw='<p>Intro</p><h4>Study independently</h4><h4>Method</h4><h3>Reading</h3><h4>Part 1</h4>'
        expected='<p>Intro</p><h3>Study independently</h3><h3>Method</h3><h3>Reading</h3><h4>Part 1</h4>'
        self.assertEqual(COMPANION.normalize_intro_headings(raw),expected)
        self.assertEqual(COMPANION.normalize_intro_headings(expected),expected)

    def test_source_hashes_and_idempotent_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            COMPANION.publish(site)
            COMPANION.publish(site, verify=True)
            for locale, route in COMPANION.ROUTES.items():
                target = site / route / "index.html"
                doc = target.read_text(encoding="utf-8")
                for _, _, digest in COMPANION.source_material(locale)[0]:
                    self.assertIn(digest, doc)
            # Missing or incomplete output fails closed.
            target.write_text("<html></html>", encoding="utf-8")
            with self.assertRaises(RuntimeError):
                COMPANION.publish(site, verify=True)

if __name__ == "__main__":
    unittest.main()
