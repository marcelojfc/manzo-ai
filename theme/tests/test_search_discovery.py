import importlib.util
from pathlib import Path
import tempfile
import unittest

spec=importlib.util.spec_from_file_location('search',Path(__file__).parents[1]/'finalize-search-index.py')
search=importlib.util.module_from_spec(spec);spec.loader.exec_module(search)

class SearchDiscoveryTests(unittest.TestCase):
    def test_public_description_replaces_legacy_preview_metadata(self):
        html='<html><head><meta name="description" content="Private preview"><meta name="description" content="Current public course"></head><body><main>Lesson</main></body></html>'
        updated=search.enhance(html,'it/formazione/ia-per-la-didattica/index.html')
        self.assertNotIn('Private preview',updated)
        self.assertEqual(1,updated.count('name="description"'))
        self.assertIn('<body><main>Lesson</main></body>',updated)
        self.assertEqual(updated,search.enhance(updated,'it/formazione/ia-per-la-didattica/index.html'))

    def test_private_page_is_untouched_and_excluded(self):
        html='<html><head><meta name="robots" content="noindex,nofollow"></head><body>Private</body></html>'
        self.assertEqual(html,search.enhance(html,'it/prodotto/accesso/index.html'))
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'index.html';path.write_text(html)
            self.assertEqual({},search.inventory(Path(folder)))

    def test_footer_repair_preserves_lesson_and_is_idempotent(self):
        html='<html><head></head><body><main><svg>Scatola</svg><article>Lesson</article></main><footer class="site-footer">Sources</footer></body></html>'
        result=search.enhance(html,'it/index.html')
        self.assertIn('<main><svg>Scatola</svg><article>Lesson</article></main>',result)
        self.assertIn('/manzo-ai/it/mappa-del-sito/',result)
        self.assertEqual(result,search.enhance(result,'it/index.html'))

    def test_sitemaps_reject_missing_translation_and_have_no_fake_dates(self):
        base=search.BASE
        page=search.Page('<link rel="alternate" hreflang="es" href="'+base+'es/">')
        with self.assertRaisesRegex(RuntimeError,'missing or noindex'):search.sitemap_files({base+'it/':page})
        maps=search.sitemap_files({base:search.Page('')})
        self.assertEqual(5,len(maps))
        self.assertNotIn(b'lastmod',b''.join(maps.values()))
        self.assertIn(base.encode(),maps['sitemap-common.xml'])

    def test_schema_fallback_is_truthful_and_idempotent(self):
        html='<html lang="en"><head><title>Real title</title><meta name="description" content="Real description"></head></html>'
        url=search.BASE+'en/about/'
        result=search.ensure_schema(html,url,'en')
        schema=search.schema_payloads(result)[0]
        self.assertEqual(schema['@type'],'AboutPage')
        self.assertEqual(schema['url'],url)
        self.assertEqual(schema['name'],'Real title')
        self.assertNotIn('timeRequired',schema)
        self.assertEqual(result,search.ensure_schema(result,url,'en'))
    def test_schema_parser_rejects_bad_json(self):
        with self.assertRaisesRegex(RuntimeError,'Invalid JSON-LD'):
            search.schema_payloads('<script type="application/ld+json">{bad}</script>')

    def test_sitemaps_reject_one_way_alternates(self):
        base=search.BASE
        it=search.Page('<link rel="alternate" hreflang="es" href="'+base+'es/">')
        with self.assertRaisesRegex(RuntimeError,'not reciprocal'):
            search.sitemap_files({base+'it/':it,base+'es/':search.Page('')})

if __name__=='__main__':unittest.main()
