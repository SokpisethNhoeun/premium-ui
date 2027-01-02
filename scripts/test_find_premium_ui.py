import json
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'references/premium-ui-index.json'
LOOKUP = ROOT / 'scripts/find_premium_ui.py'

class CatalogLookupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = json.loads(CATALOG.read_text())
        cls.items = cls.catalog['items']

    def lookup(self, query, *args):
        result = subprocess.check_output([sys.executable,str(LOOKUP),query,'--json',*args], text=True)
        return json.loads(result)

    def test_pinned_archive_and_unique_ids(self):
        source = self.catalog['source']
        self.assertEqual(source['version'],'0.1.27')
        self.assertEqual(len(source['sha256']),64)
        self.assertEqual(source['archive'],'https://premiumui.shop/cli/premium-ui-0.1.27.tgz')
        self.assertEqual(len(self.items),3107)
        self.assertEqual(len({row['id'] for row in self.items}),len(self.items))
        self.assertEqual(Counter(row['kind'] for row in self.items),self.catalog['counts'])
        self.assertEqual(self.catalog['counts']['primitive'],1)
        self.assertEqual(self.catalog['counts']['component-family'],74)
        self.assertEqual(self.catalog['counts']['statistics-demo'],28)
        self.assertEqual(self.catalog['counts']['ai-demo'],199)

    def test_metadata_schema(self):
        for row in self.items:
            self.assertTrue(row['id'] and row['title'] and row['kind'])
            self.assertIn(row['metadata'],('gallery','documented','identifier','skill-atlas'))
            if row.get('preview'):
                self.assertTrue(row['preview'].startswith('#'))
            self.assertFalse({'code','rawCss','assets','source'} & row.keys())

    def test_exact_id_precedes_text_search(self):
        for id in ['select-11','pricing-component-01','ai-generative-chart-area','statistics-component-01']:
            self.assertEqual(self.lookup(id,'--limit','1')[0]['id'], id)

    def test_select_input_uses_reusable_primitive(self):
        self.assertEqual(self.lookup('select input','--limit','1')[0]['id'],'shared-select')

    def test_specific_requirements_change_candidate_ranking(self):
        cases = {
            "select multiple clear": "select-33",
            "select avatar": "select-31",
            "select disabled options": "select-20",
            "sales orders export": "datatable-export-02",
            "four plan comparison pricing": "pricing-component-05",
            "AI tool command approval": "ai-approval-card--command",
            "three pane mail navigation": "application-shell-30",
        }
        for query, expected in cases.items():
            with self.subTest(query=query):
                self.assertEqual(self.lookup(query,'--limit','1')[0]['id'], expected)

    def test_family_and_requirement_filters(self):
        rows=self.lookup("multiple clear","--family","Select","--require","multiple","--require","clear","--exclude","native")
        self.assertEqual([row['id'] for row in rows],["select-33"])
        self.assertEqual(self.lookup("avatar","--family","Select","--require","animated flame"),[])
        self.assertTrue(all(row["family"]=="Pricing Component" for row in self.lookup("pricing","--family","Pricing Component")))

    def test_explains_metadata_without_claiming_selection(self):
        result=subprocess.check_output([sys.executable,str(LOOKUP),'select multiple clear','--limit','2'],text=True)
        self.assertIn('not an automatic component choice',result)
        self.assertIn('Query terms matched',result)
        self.assertIn('Inspect unconfirmed terms',result)

    def test_pricing_and_admin_shell(self):
        self.assertTrue(any(i['id'].startswith('pricing-component-') for i in self.lookup('pricing')))
        self.assertTrue(any(i['id'].startswith('application-shell-') for i in self.lookup('admin shell')))

    def test_ai_stats_and_kind_filter(self):
        self.assertTrue(any(i['id'].startswith('ai-assistant-') for i in self.lookup('ai chat')))
        stats=self.lookup('statistics','--kind','statistics-demo')
        self.assertTrue(stats)
        self.assertTrue(all(i['kind']=='statistics-demo' for i in stats))
        self.assertTrue(self.lookup('select','--kind','primitive'))
        self.assertTrue(all(i['kind']=='primitive' for i in self.lookup('select','--kind','primitive')))

    def test_negative_and_fallback_wording(self):
        self.assertEqual(self.lookup('garbagezqxfoo'),[])
        result=subprocess.check_output([sys.executable,str(LOOKUP),'garbagezqxfoo'],text=True)
        self.assertIn('current public gallery',result)
        self.assertIn('fallback',result)

if __name__=='__main__':
    unittest.main()
