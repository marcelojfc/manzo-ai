"""Tests for SG02: scope, content preservation, evidence, and idempotence."""
import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import search_intent

class SearchIntentTests(unittest.TestCase):
    def test_inventory(self):
        plan=search_intent.plan()
        self.assertIn(len(plan),(72,75))
        self.assertEqual(sum(r["companion"] for r in plan.values()),2)
        self.assertEqual(sum("answer" in r for r in plan.values()),21 if len(plan)==75 else 18)
        self.assertEqual(len(set(r["query"] for r in plan.values())),len(plan))
        for r in plan.values():
            self.assertLessEqual(len(r["title"]),70)
            self.assertLessEqual(len(r["description"]),160)
            if r["companion"]:self.assertIsNone(r["outcome"])

    def test_preserve_authorship_and_body(self):
        entry=dict(route="it/test",locale="it",title="Nuovo titolo | MANZO AI",description="Descrizione del contenuto reale",outcome="Verificare una fonte")
        original={"@context":"https://schema.org","@type":"Course","url":search_intent.BASE+"it/test/","name":"Titolo originale","author":{"@type":"Person","name":"Existing author"},"datePublished":"2025-01-01","description":"old"}
        body='<body><main><svg>original image</svg><p>original text</p></main></body></html>'
        html='<html lang="it"><head><title>Old</title><meta name="description" content="old"><script type="application/ld+json">'+json.dumps(original)+'</script></head>'+body
        updated=search_intent.apply(html,entry)
        self.assertTrue(updated.endswith(body))
        self.assertEqual(updated,search_intent.apply(updated,entry))
        result=json.loads(search_intent.SCHEMA.search(updated)[2])
        self.assertEqual(result["author"],original["author"])
        self.assertEqual(result["name"],original["name"])
        self.assertEqual(result["datePublished"],original["datePublished"])
        self.assertEqual(result["teaches"],entry["outcome"])
        entry["answer"]={"question":"Come si verifica?","text":"Una risposta verificabile.","anchor":"proof"}
        with self.assertRaisesRegex(RuntimeError,"missing evidence anchor"):search_intent.apply(html,entry)
        test=html.replace("<p>original text</p>",'<section data-ma-pedagogy-block="case"><h2>Case</h2><p id="proof">original text</p></section>')
        new=search_intent.apply(test,entry)
        self.assertIn('<p id="proof">original text</p>',new)
        self.assertEqual(new.count('data-ma-search-answer="1"'),1)
        self.assertIn('href="#proof"',new)
        self.assertEqual(new,search_intent.apply(new,entry))

if __name__=="__main__":unittest.main()
