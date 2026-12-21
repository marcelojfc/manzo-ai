"""Meaningful inventory and beginner prerequisite checks; no copy snapshots."""
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from academy_catalog import LOCALES, FEATURED, FOUNDATIONS, inventory, foundational_route, PATHS, GUIDED

class CatalogTests(unittest.TestCase):
    def test_editorial_contract(self):
        for locale in LOCALES:
            rows=inventory(locale,include_enterprise=True)
            self.assertEqual(len(rows),25)
            self.assertEqual(len({r["summary"] for r in rows}),25)
            for row in rows:
                self.assertTrue(130<=len(row["summary"])<=155)
                self.assertLessEqual(len(row["title"].rstrip(". ")),60)
                self.assertTrue(row["duration_minutes"],row["id"])
            by_id={r["id"]:r for r in rows}
            self.assertEqual(by_id["intro"]["duration_minutes"],[20])
            self.assertEqual(by_id["document-literacy"]["duration_minutes"],[45,90])
            self.assertEqual(by_id["enterprise-nervous-system"]["duration_minutes"],[1200])
            self.assertEqual(by_id["skill-workshop"]["duration_minutes"],[90])
            self.assertEqual(by_id["workflow"]["duration_minutes"],[25,30] if locale=="en" else [45])
            self.assertEqual(by_id["reliability"]["duration_minutes"],[150,180])
            self.assertEqual(by_id["prompt-primer"]["duration_minutes"],[20])
            self.assertEqual(by_id["numbers-charts"]["duration_minutes"],[75])
            self.assertEqual(by_id["credits-formats"]["duration_minutes"],[60])
            self.assertEqual(by_id["project-context"]["duration_minutes"],[90])
            self.assertEqual(by_id["prompt-skill"]["duration_minutes"],[150])
            self.assertEqual(by_id["centroni"]["duration_minutes"],[180])
            self.assertEqual(by_id["build-safely"]["duration_minutes"],[150])
            self.assertEqual(by_id["autonomy"]["duration_minutes"],[150])

    def test_inventory_and_prerequisites(self):
        for locale in LOCALES:
            rows = inventory(locale)
            by_id = {row['id']: row for row in rows}
            self.assertEqual(len(by_id), len(rows))
            self.assertEqual(len({row['route'] for row in rows}), len(rows))
            self.assertEqual({r['id'] for r in rows if r['featured']}, set(FEATURED))
            self.assertIn('skill-workshop', by_id)
            self.assertIn('teaching', by_id)
            for row in rows:
                self.assertTrue(row['outcome'].strip())
                self.assertIn(row['language'], LOCALES)
                if row['id'] == 'teaching':
                    self.assertTrue(row['route'].startswith('it/'))
                else:
                    self.assertTrue(row['route'].startswith(locale + '/'))
                seen = set()
                cursor = row
                while cursor['prerequisite']:
                    self.assertNotIn(cursor['id'], seen, 'Cyclic prerequisites')
                    seen.add(cursor['id'])
                    self.assertIn(cursor['prerequisite'], by_id)
                    cursor = by_id[cursor['prerequisite']]

    def test_path_partition_and_guided_prerequisites(self):
        for locale in LOCALES:
            for enterprise in (False, True):
                rows = inventory(locale, include_enterprise=enterprise)
                by_id = {r["id"]: r for r in rows}
                self.assertEqual(len(rows), 25 if enterprise else 24)
                for path, ids in PATHS.items():
                    expected = set(ids) & set(by_id)
                    self.assertEqual({r["id"] for r in rows if r["path"] == path}, expected)
                for seq in GUIDED:
                    seen = set()
                    for key in seq:
                        self.assertTrue(by_id[key]["prerequisite"] is None or by_id[key]["prerequisite"] in seen)
                        seen.add(key)
                self.assertEqual(tuple(map(len, GUIDED)), (5, 5, 6))

    def test_enterprise_course_discovery(self):
        for locale in LOCALES:
            rows=inventory(locale, include_enterprise=True)
            self.assertEqual([r["id"] for r in rows[:len(FOUNDATIONS)]],list(FOUNDATIONS))
            course=rows[len(FOUNDATIONS)]
            self.assertEqual(course["id"],"enterprise-nervous-system")
            self.assertEqual(course["level"],"advanced")
            self.assertEqual(course["kind_key"],"course")
            self.assertIn("ERP",course["keywords"])
            self.assertFalse(course["featured"])
            self.assertNotIn("enterprise-nervous-system",[r["id"] for r in inventory(locale,include_enterprise=False)])

    def test_foundations_fulfil_each_next_prerequisite(self):
        for locale in LOCALES:
            by_id = {row['id']: row for row in inventory(locale)}
            learnt = set()
            for key in FOUNDATIONS:
                prerequisite = by_id[key]['prerequisite']
                self.assertTrue(prerequisite is None or prerequisite in learnt)
                learnt.add(key)
            self.assertIn(by_id['intro']['route'], foundational_route(locale))
            self.assertTrue(foundational_route(locale).endswith('?journey=0'))

if __name__ == '__main__':
    unittest.main()
