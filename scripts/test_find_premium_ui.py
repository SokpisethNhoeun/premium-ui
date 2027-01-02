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

    def test_repaired_block_descriptors_and_confirmed_routes(self):
        expected = {"kanban-app-07":"Feature board","kanban-app-08":"Workstreams",
                    "kanban-app-09":"Release board","kanban-app-10":"Deal board",
                    "blog-component-21":"Release log","timeline-component-07":"Stacks and experience",
                    "bento-cards-09":"Sync themes with design"}
        records = {row["id"]:row for row in self.items}
        for id, title in expected.items():
            row=records[id]
            self.assertEqual(row["title"], title)
            self.assertEqual(row["metadata"], "gallery")
            self.assertEqual(row["kind"], "block-demo")
            self.assertEqual(row["preview"], "#"+id)
            self.assertTrue(row["description"])
            self.assertTrue(row["metadata_source"].startswith("https://premiumui.shop/assets/"))
        self.assertFalse(any(row["metadata"]=="identifier" for row in self.items))
        self.assertEqual(sum(row["metadata"]=="gallery" for row in self.items),3078)
        self.assertEqual(sum(bool(row.get("preview")) for row in self.items),3106)

    def test_generator_discovers_abbreviated_chunks_and_layout_descriptors(self):
        from build_premium_ui_index import abbreviated_block_module, parse_gallery_descriptors
        stems={"kanban-app","blog-component","timeline-component","bento-cards"}
        self.assertTrue(abbreviated_block_module("/assets/kanban07-10-vhqCWSde.js",stems))
        self.assertTrue(abbreviated_block_module("/assets/blog21-timeline07-CgNrBjrj.js",stems))
        self.assertFalse(abbreviated_block_module("/assets/unrelated12-example0.js",stems))
        source = "{slug:`bento-cards-09`,defaultSize:`2×1`,title:`Sample title`,description:`Sample description`},{slug:`kanban-app-07`,title:`Feature board`,description:`Local board`}"
        self.assertEqual(parse_gallery_descriptors(source),[
            ("bento-cards-09","","Sample title","Sample description",True),
            ("kanban-app-07","","Feature board","Local board",False)])

    def test_exact_id_precedes_text_search(self):
        for id in ['select-11','pricing-component-01','ai-generative-chart-area','statistics-component-01']:
            self.assertEqual(self.lookup(id,'--limit','1')[0]['id'], id)

    def test_select_input_uses_reusable_primitive(self):
        self.assertEqual(self.lookup('select input','--limit','1')[0]['id'],'shared-select')

    def test_generic_primitive_preference_not_tied_to_select_or_any_id(self):
        from find_premium_ui import item_is_generic_primitive
        new_owner = {"id": "future-reusable-button", "kind": "primitive", "family": "Button"}
        self.assertTrue(item_is_generic_primitive(new_owner, {"button", "reusable"}))
        self.assertFalse(item_is_generic_primitive(new_owner, {"button", "loading"}))
        self.assertFalse(item_is_generic_primitive(new_owner, {"select", "input"}))
        self.assertFalse(item_is_generic_primitive({**new_owner, "kind": "component-variant"}, {"button"}))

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

    def test_broad_capability_retrieval(self):
        # Independent requests cover actual families, not an ID-based exception table.
        cases = {
            "button loading state": ("button-",),
            "password visibility toggle": ("field-", "input-"),
            "drag and drop file uploads": ("file-upload-",),
            "radio card choice": ("radio-group",),
            "date range picker with time": ("date-picker-",),
            "responsive sidebar collapsible": ("dashboard-sidebar-", "application-shell-"),
            "table CSV export": ("data-table-", "datatable-export-"),
            "login social account": ("login-page-",),
            "hero landing page with image": ("hero-section-", "landing-page-"),
            "chart stacked bars": ("chart-component-",),
            "voice chat audio input": ("ai-voice-", "ai-composer-"),
            "AI weather widget": ("ai-generative-weather-",),
            "statistics inventory metrics": ("statistics-component-",),
        }
        for query, prefixes in cases.items():
            with self.subTest(query=query):
                first = self.lookup(query, "--limit", "1")[0]
                self.assertTrue(first["id"].startswith(prefixes), first["id"])
        date = self.lookup("date range picker with time", "--limit", "1")[0]
        self.assertIn("time", date["match"]["matched"])
        stats = self.lookup("statistics inventory metrics", "--limit", "1")[0]
        self.assertIn("inventory", stats["match"]["matched"])

    def test_partial_and_family_only_are_not_positive_specificity(self):
        rows = self.lookup("select holographic dragons", "--limit", "3")
        self.assertTrue(rows)
        for row in rows:
            self.assertEqual(row["match"]["quality"], "partial-literal")
            self.assertIn("holographic", row["match"]["unconfirmed"])
            self.assertIn("dragons", row["match"]["unknown_to_catalog"])
        text = subprocess.check_output([sys.executable, str(LOOKUP), "select holographic dragons", "--limit", "2"], text=True)
        self.assertIn("Only incomplete metadata matches", text)
        self.assertIn("absent from this pinned catalog metadata", text)
        # Family label Date and Time Picker must not prove time support in a date-only item.
        partial = self.lookup("date-picker-02", "--limit", "1")[0]
        self.assertEqual(partial["match"]["quality"], "exact-id")
        rejected = self.lookup("date-picker-02", "--family", "Date and Time Picker", "--require", "time")
        self.assertNotIn("date-picker-02", [row["id"] for row in rejected])
        self.assertEqual(self.lookup("holographic dragons"), [])

    def test_negative_and_fallback_wording(self):
        self.assertEqual(self.lookup('garbagezqxfoo'),[])
        result=subprocess.check_output([sys.executable,str(LOOKUP),'garbagezqxfoo'],text=True)
        self.assertIn('current public gallery',result)
        self.assertIn('fallback',result)

    def test_group_partition_counts(self):
        counts=json.loads(subprocess.check_output([sys.executable,str(LOOKUP),"--list-groups","--json"],text=True))
        self.assertEqual(sum(counts.values()),3107)
        self.assertEqual(counts["Action tools, lifecycle and approval"],30)
    def test_group_lookup(self):
        rows=self.lookup("tool approval","--group","Action tools, lifecycle and approval","--limit","8")
        self.assertTrue(rows)
        self.assertIn("ai-approval-card",[r["id"] for r in rows])
        self.assertTrue(all(r["kind"]=="ai-demo" for r in rows))
    def test_toast_cross_family(self):
        rows=self.lookup("toast","--family","Sileo","--family","Sonner","--limit","40")
        self.assertIn("sileo",[r["id"] for r in rows])
        self.assertTrue(any(r["id"].startswith("sonner-") for r in rows))

    def test_mixed_language_does_not_silently_drop_requirement(self):
        rows=self.lookup("ជ្រើសច្រើន clear Select","--limit","3")
        self.assertTrue(rows)
        self.assertTrue(all("translate" in r["match"]["language_warning"] for r in rows))
        explicit=self.lookup("multiple clear Select","--family","Select","--require","multiple","--require","clear")
        self.assertIn("select-33",[r["id"] for r in explicit])
        self.assertNotIn("shared-select",[r["id"] for r in explicit])

if __name__=='__main__':
    unittest.main()
