import copy
import json
import tempfile
import unittest
from pathlib import Path
from check_catalog_reuse import verify


class ReuseGate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.owner = self.root / "owner.tsx"
        self.caller = self.root / "page.tsx"
        self.owner.write_text("export function Card() { return <div/>; }")
        self.caller.write_text("import { Card as CatalogCard } from './owner'; export const Page=()=> <CatalogCard/>")
        self.index = {"source":{"version":"0.1.27"},"items":[{"id":"b1","kind":"block-demo"},{"id":"b2","kind":"block-demo"},{"id":"c1","kind":"component-variant"}]}
        self.binding = {"owner_source":"owner.tsx","consumer_source":"page.tsx","exported_symbol":"Card","imported_symbol":"CatalogCard","import_specifier":"./owner"}
        self.s = {"catalog_id":"b1","source_observation":"Get Code reviewed","behavior_observation":"Works for register","result":"fit"}
        self.row = {"requirement_id":"r1","mode":"full","route":"/orders","catalog_id":"b1","queries":["orders register"],"screened":[self.s],"full_block_screen":{"query":"orders block","catalog_ids":["b1"]},"binding":self.binding,"provenance":{"catalog_id":"b1","source":"https://premiumui.shop/#b1","retained":"exported register anatomy"},"browser_evidence":"browser.json"}
        self.req = {"id":"r1","scope":"block","behavior":"show orders"}
        self.ledger={"catalog_version":"0.1.27","requirements":[self.req],"decisions":[self.row]}
        self.ev={"method":"browser","status":"pass","requirement_id":"r1","catalog_id":"b1","route":"/orders","consumer_source":"page.tsx","locator":"main","viewport":"390x844","observation":"Actual visible register","cases":[{"action":"click filter","observed":"filtered rows","status":"pass"}]}
        self.evidence()
    def tearDown(self): self.tmp.cleanup()
    def evidence(self): (self.root / "browser.json").write_text(json.dumps(self.ev))
    def ok(self): self.assertEqual(verify(self.root,self.index,self.ledger),[])
    def fail(self, phrase): self.assertTrue(any(phrase in e for e in verify(self.root,self.index,self.ledger)))
    def test_full(self): self.ok()
    def test_default_import(self):
        self.owner.write_text("export default function Card() {return null;}")
        self.caller.write_text("import CatalogCard from './owner'; <CatalogCard/>")
        self.binding["exported_symbol"]="default"; self.ok()
    def test_unused_install(self):
        self.caller.write_text("import { Card as CatalogCard } from './owner'; <Other/>")
        self.fail("JSX invocation")
    def test_visual_clone(self):
        self.caller.write_text("function CatalogCard(){return <div/>} <CatalogCard/>")
        self.fail("imported symbol")
    def test_wrong_owner(self):
        self.caller.write_text("import { Card as CatalogCard } from './other'; <CatalogCard/>")
        self.fail("imported symbol")
    def test_type_only_import(self):
        self.caller.write_text("import type { Card as CatalogCard } from './owner'; <CatalogCard/>")
        self.fail("imported symbol")
    def test_comment_import(self):
        self.caller.write_text("// import { Card as CatalogCard } from './owner';\n<CatalogCard/>")
        self.fail("imported symbol")
    def test_comment_jsx(self):
        self.caller.write_text("import { Card as CatalogCard } from './owner';\n// <CatalogCard/>")
        self.fail("JSX invocation")
    def test_missing_export(self):
        self.owner.write_text("function Card(){return null}")
        self.fail("runtime export")
    def test_no_browser_evidence(self):
        (self.root/"browser.json").unlink()
        self.fail("does not exist")
    def test_source_only(self):
        self.ev["method"]="source"; self.evidence(); self.fail("browser pass")
    def test_wrong_rendered_consumer(self):
        self.ev["consumer_source"]="another.tsx"; self.evidence(); self.fail("consumer mismatch")
    def test_wrong_rendered_id(self):
        self.ev["catalog_id"]="c1"; self.evidence(); self.fail("catalog ID mismatch")
    def test_missing_case(self):
        self.ev["cases"]=[]; self.evidence(); self.fail("browser case required")
    def test_unpassed_case(self):
        self.ev["cases"][0]["status"]="fail"; self.evidence(); self.fail("recorded pass")
    def test_missing_full_block_screen(self):
        self.row.pop("full_block_screen"); self.fail("full block screening")
    def test_incomplete_catalog_id(self):
        self.row["catalog_id"]="unknown"; self.fail("screened and fit")
    def test_wrong_full_block(self):
        self.s["catalog_id"]="c1"; self.row["catalog_id"]="c1"; self.row["full_block_screen"]["catalog_ids"]=["c1"]; self.fail("block candidates")
    def test_fragment_bypasses_fit(self):
        self.row["mode"]="fragment"; self.fail("fitting complete block")
    def fragment(self):
        self.s.update(result="gap",behavior_gap="missing required editing")
        self.row.update(mode="fragment",catalog_id="c1",fragment_reason="No full block supports required editing")
        self.row["screened"].append({"catalog_id":"c1","result":"fit","source_observation":"checked source","behavior_observation":"supports edit component"})
        self.row["provenance"].update(catalog_id="c1",changes="composed in register")
        self.ev["catalog_id"]="c1"; self.evidence()
    def test_fragment(self): self.fragment(); self.ok()
    def test_no_fragment_reason(self):
        self.fragment(); self.row.pop("fragment_reason"); self.fail("fragment rather")
    def test_gap_without_proof(self):
        self.fragment(); self.s.pop("behavior_gap"); self.fail("specific behavior gap")
    def test_adapted(self):
        self.row["mode"]="adapted"; self.row["provenance"]["changes"]="real data binding"; self.ok()
    def test_adapted_no_change_trace(self):
        self.row["mode"]="adapted"; self.fail("adaptation")
    def test_fallback(self):
        self.s.update(result="gap",behavior_gap="no scoped editing")
        self.row.update(mode="fallback",catalog_id=None,fallback_reason="missing editing",fallback_owner="local maintained editor")
        self.ev["catalog_id"]=None; self.evidence(); self.ok()
    def test_fallback_bypasses_fit(self):
        self.row.update(mode="fallback",catalog_id=None,fallback_reason="preferred style",fallback_owner="local")
        self.fail("fitting complete block")
    def test_manual_trace(self):
        self.row["mode"]="manual"; self.row["provenance"]["changes"]="wrapper adaptation"
        self.binding["manual_trace"]="trace.json"
        (self.root/"trace.json").write_text(json.dumps({**self.binding,"chain":[{"source":"page.tsx","observation":"Actual consumer wrapper"},{"source":"owner.tsx","observation":"Confirmed selected owner"}]}))
        self.ok()
    def test_manual_irrelevant_trace(self):
        self.test_manual_trace()
        (self.root/"trace.json").write_text(json.dumps({**self.binding,"chain":[{"source":"owner.tsx","observation":"Unrelated evidence"}]}))
        self.fail("connect recorded consumer to owner")
    def test_manual_missing_trace(self):
        self.row["mode"]="manual"; self.row["provenance"]["changes"]="wrapper adaptation"; self.fail("manual_trace")
    def test_missing_requirement_decision(self):
        self.ledger["requirements"].append({"id":"r2","scope":"component","behavior":"button"}); self.fail("missing reuse decision")
    def test_duplicate_decision(self):
        self.ledger["decisions"].append(copy.deepcopy(self.row)); self.fail("duplicate decision")
    def test_traversal(self):
        self.binding["owner_source"]="../outside.tsx"; self.fail("inside the project")
    def test_version_mismatch(self):
        self.ledger["catalog_version"]="other"; self.assertRaisesRegex(ValueError,"version",verify,self.root,self.index,self.ledger)


    def test_ai_element_not_full_workspace(self):
        self.index["items"].append({"id":"ai-leaf","kind":"ai-demo"})
        self.s["catalog_id"]="ai-leaf"
        self.row["catalog_id"]="ai-leaf"
        self.row["full_block_screen"]["catalog_ids"]=["ai-leaf"]
        self.fail("block candidates")

    def plan_data(self):
        self.ledger["plan"]={"product":"Operations register","original_brief":"Review orders","scope":"Frontend review","data_contract":"local demo rows","design_direction":"monochrome","roles":["operator"],"screens":[{"route":"/orders","role":"operator","job":"filter orders","requirements":["r1"]}],"assumptions":[],"gaps_and_tradeoffs":[],"out_of_scope":["real payment"]}
        self.row["planned_owner"]="installed selected block; adapt product data"
        self.row["qa_plan"]=[{"action":"filter order status","expected":"only matching order rows"}]
        self.row.pop("binding")
        self.row.pop("browser_evidence")
    def test_plan_before_source_exists(self):
        self.plan_data()
        self.owner.unlink(); self.caller.unlink()
        self.assertEqual(verify(self.root,self.index,self.ledger,phase="plan"),[])
    def test_plan_requires_inventory_mapping(self):
        self.plan_data()
        self.ledger["requirements"].append({"id":"r2","scope":"component","behavior":"select status"})
        with self.assertRaisesRegex(ValueError,"misses requirements"):verify(self.root,self.index,self.ledger,phase="plan")
    def test_plan_requires_observable_qa(self):
        self.plan_data();self.row["qa_plan"]=[]
        self.assertTrue(any("planned QA cases" in e for e in verify(self.root,self.index,self.ledger,phase="plan")))
    def test_plan_rejects_route_mismatch(self):
        self.plan_data();self.row["route"]="/different"
        self.assertTrue(any("decision route" in e for e in verify(self.root,self.index,self.ledger,phase="plan")))
    def test_plan_not_release(self):
        self.plan_data()
        self.assertTrue(verify(self.root,self.index,self.ledger,phase="release"))

if __name__ == "__main__":
    unittest.main()
