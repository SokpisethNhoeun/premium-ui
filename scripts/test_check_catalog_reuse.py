import copy
import hashlib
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
        self.index = {"source":{"version":"0.1.27"},"items":[{"id":"b1","kind":"block-demo","family":"Register"},{"id":"b2","kind":"block-demo","family":"Register"},{"id":"c1","kind":"component-variant","family":"Select"}]}
        self.binding = {"owner_source":"owner.tsx","consumer_source":"page.tsx","exported_symbol":"Card","imported_symbol":"CatalogCard","import_specifier":"./owner"}
        self.s = {"catalog_id":"b1","source_observation":"Get Code reviewed","behavior_observation":"Works for register","result":"fit"}
        self.row = {"requirement_id":"r1","mode":"full","route":"/orders","catalog_id":"b1","queries":["orders register"],"screened":[self.s],"full_block_screen":{"query":"orders block","catalog_ids":["b1"]},"binding":self.binding,"provenance":{"catalog_id":"b1","source":"https://premiumui.shop/#b1","retained":"exported register anatomy"},"browser_evidence":"browser.json"}
        self.req = {"id":"r1","scope":"block","behavior":"show orders"}
        self.ledger={"catalog_version":"0.1.27","requirements":[self.req],"decisions":[self.row]}
        self.ledger["plan"] = self.make_plan()
        self.row["planned_owner"] = "installed selected block; adapt product data"
        self.row["qa_plan"] = [{"id":"filter", "action":"click filter", "expected":"filtered rows"}]
        self.row["child_inventory"]={"parent_catalog_id":"b1","parent_symbol":"Card","source_review":"Reviewed selected source filter controls",
            "controls":[{"id":"status-filter","family":"Select","behavior":"Filter actual orders by status","variant":"Bounded status selector",
                         "owner":"parent-owned","source_symbol":"Card status selector expression","source_observation":"Existing status selection owner retained","qa_ids":["filter"]}]}
        self.ev={"method":"browser","status":"pass","requirement_id":"r1","catalog_id":"b1","route":"/orders","consumer_source":"page.tsx","locator":"main","viewport":"390x844","observation":"Actual visible register","cases":[{"qa_id":"filter","action":"click filter","expected":"filtered rows","observed":"filtered rows","status":"pass","child_observations":[{"id":"status-filter","locator":"role=combobox","observed":"Status filter changed actual rows","status":"pass"}]}]}
        self.ev["page_errors"] = []
        self.ev["route_mount"] = {"locator":"role=heading; name=Orders","expected_name":"Orders","observed_name":"Orders","visible":True}
        self.evidence()
        self.fidelity_fixture()
    def fidelity_fixture(self):
        # Synthetic pristine files and artifacts exercise record integrity only.
        original=self.root/"pristine.tsx"; original.write_text(self.owner.read_text())
        before=self.root/"original-browser.json"; before.write_text("{}")
        after=self.root/"product-browser.json"; after.write_text("{}")
        digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
        extent=self.row.get("reuse_extent",self.row["mode"])
        self.row["source_fidelity"]={"catalog_id":self.row["catalog_id"],"catalog_version":"0.1.27",
            "acquisition":"Pinned synthetic fixture extraction","original_owner_source":"pristine.tsx",
            "original_files":[{"path":"pristine.tsx","sha256":digest(original)}],
            "product_files":[{"path":"owner.tsx","sha256":digest(self.owner)}],
            "regions":[{"region":"Card JSX","dimension":"structure","disposition":"retained","original_file":"pristine.tsx","product_file":"owner.tsx","original_excerpt":original.read_text(),"product_excerpt":self.owner.read_text(),"child_ids":["status-filter"]},
                       {"region":"Behavior","dimension":"behavior","disposition":"not_applicable","reason":"Static synthetic fixture"},
                       {"region":"Style","dimension":"style","disposition":"not_applicable","reason":"Static synthetic fixture without styling"}],
            "browser_comparison":{"method":"browser","original":{"route":"/preview","viewport":"390x844","theme":"light","state":"initial","observation":"Synthetic original","artifact":"original-browser.json"},
                "product":{"route":"/orders","viewport":"390x844","theme":"light","state":"initial","observation":"Synthetic product","artifact":"product-browser.json"},"differences":"None in synthetic fixture"},
            "reviewer":{"name":"Independent fixture","independent":True,"disposition":extent,"observation":"Synthetic review record"}}
    def tearDown(self): self.tmp.cleanup()
    def evidence(self): (self.root / "browser.json").write_text(json.dumps(self.ev))
    def ok(self): self.assertEqual(verify(self.root,self.index,self.ledger),[])
    def fail(self, phrase): self.assertTrue(any(phrase in e for e in verify(self.root,self.index,self.ledger)))
    def test_full(self): self.ok()
    def test_default_import(self):
        self.owner.write_text("export default function Card() {return null;}")
        self.caller.write_text("import CatalogCard from './owner'; <CatalogCard/>")
        self.binding["exported_symbol"]="default"; self.row["child_inventory"]["parent_symbol"]="default"; self.fidelity_fixture(); self.ok()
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
        self.row["child_inventory"]["parent_catalog_id"]="c1"
        self.ev["catalog_id"]="c1"; self.evidence()
    def test_fragment(self): self.fragment(); self.fidelity_fixture(); self.ok()
    def test_no_fragment_reason(self):
        self.fragment(); self.row.pop("fragment_reason"); self.fail("fragment rather")
    def test_gap_without_proof(self):
        self.fragment(); self.s.pop("behavior_gap"); self.fail("specific behavior gap")
    def test_adapted(self):
        self.row["mode"]="adapted"; self.row["provenance"]["changes"]="real data binding"; self.fidelity_fixture(); self.ok()
    def test_adapted_no_change_trace(self):
        self.row["mode"]="adapted"; self.fail("adaptation")
    def test_fallback(self):
        self.s.update(result="gap",behavior_gap="no scoped editing")
        self.row.update(mode="fallback",catalog_id=None,fallback_reason="missing editing",fallback_owner="local maintained editor")
        self.ev["catalog_id"]=None
        self.row["child_inventory"]={"parent_catalog_id":None,"parent_symbol":"Card","source_review":"Read-only fallback fixture inspected","controls":[],"no_material_children_reason":"This synthetic fallback exercises a single indivisible output owner only."}
        self.evidence(); self.ok()
    def test_fallback_bypasses_fit(self):
        self.row.update(mode="fallback",catalog_id=None,fallback_reason="preferred style",fallback_owner="local")
        self.fail("fitting complete block")
    def test_manual_trace(self):
        self.row.update(mode="manual", reuse_extent="adapted"); self.row["provenance"]["changes"]="wrapper adaptation"
        self.binding["manual_trace"]="trace.json"
        (self.root/"trace.json").write_text(json.dumps({**self.binding,"chain":[{"source":"page.tsx","observation":"Actual consumer wrapper"},{"source":"owner.tsx","observation":"Confirmed selected owner"}]}))
        self.fidelity_fixture()
        self.ok()
    def test_manual_irrelevant_trace(self):
        self.test_manual_trace()
        (self.root/"trace.json").write_text(json.dumps({**self.binding,"chain":[{"source":"owner.tsx","observation":"Unrelated evidence"}]}))
        self.fail("connect recorded consumer to owner")
    def test_manual_missing_trace(self):
        self.row.update(mode="manual", reuse_extent="adapted"); self.row["provenance"]["changes"]="wrapper adaptation"; self.fail("manual_trace")
    def test_missing_requirement_decision(self):
        self.ledger["requirements"].append({"id":"r2","scope":"component","behavior":"button"})
        self.ledger["plan"]["screens"][0]["requirements"].append("r2")
        self.ledger["plan"]["screens"][0]["scan"]["inputs_actions"].append("r2")
        self.fail("missing reuse decision")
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

    def make_plan(self):
        return {"product":"Operations register","original_brief":"Review orders","scope":"Frontend review",
                "data_contract":"local demo rows","design_direction":"monochrome","roles":["operator"],
                "screens":[{"route":"/orders","role":"operator","job":"filter orders","requirements":["r1"],
                            "scan":{"shell_navigation":{"not_applicable":"single route"},
                                    "content_data":["r1"],"inputs_actions":["r1"],"states_recovery":["r1"],
                                    "responsive_accessibility_motion":["r1"],
                                    "domain_integrations":{"not_applicable":"local demo only"}}}],
                "assumptions":[],"gaps_and_tradeoffs":[],"out_of_scope":["real payment"]}
    def plan_data(self):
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

    def no_match_proof(self, family="Register"):
        self.row["queries"]=["orders register","record workflow"]
        return {"searches":[{"query":"orders register","family":family,"method":"index","observed":"No register matching this domain contract in pinned index","catalog_ids":[]},
                            {"query":"record workflow","family":family,"method":"gallery","observed":"Current gallery category contains no matching owner for special workflow","catalog_ids":[]}],
                "conclusion":"No matching whole block after alternate family lookup"}
    def test_release_requires_retained_plan(self):
        self.ledger.pop("plan")
        with self.assertRaisesRegex(ValueError,"pre-implementation plan"):
            verify(self.root,self.index,self.ledger,phase="release")
    def test_plan_covers_all_in_scope_roles(self):
        self.plan_data()
        self.ledger["plan"]["roles"].extend(["manager","admin"])
        with self.assertRaisesRegex(ValueError,"roles without screens"):
            verify(self.root,self.index,self.ledger,phase="plan")
    def test_plan_requires_explicit_screen_capability_scan(self):
        self.plan_data()
        self.ledger["plan"]["screens"][0]["scan"].pop("states_recovery")
        with self.assertRaisesRegex(ValueError,"scan must cover"):
            verify(self.root,self.index,self.ledger,phase="plan")
    def test_release_evidence_covers_all_planned_cases(self):
        self.row["qa_plan"].append({"id":"recovery","action":"simulate failure then keyboard undo","expected":"restore real data"})
        self.fail("misses planned QA cases")
    def test_release_evidence_cannot_substitute_unrelated_case(self):
        self.row["qa_plan"][0].update(action="simulate failure and undo",expected="restore real data")
        self.fail("action/expected mismatch")
    def test_block_manual_cannot_bypass_whole_block_extent(self):
        self.plan_data()
        self.s.update(result="gap",behavior_gap="missing editing")
        self.row.update(mode="manual",reuse_extent="adapted",catalog_id="c1")
        self.row["screened"].append({"catalog_id":"c1","result":"fit","source_observation":"reviewed","behavior_observation":"component fits"})
        self.row["provenance"].update(catalog_id="c1",changes="custom page")
        self.assertTrue(any("selected full-block" in e for e in verify(self.root,self.index,self.ledger,phase="plan")))
    def test_manual_fragment_requires_reason(self):
        self.fragment()
        self.row.update(mode="manual",reuse_extent="fragment")
        self.row.pop("fragment_reason")
        self.fail("fragment rather")
    def test_empty_fallback_requires_structured_search(self):
        self.plan_data()
        self.row.update(mode="fallback",catalog_id=None,screened=[],queries=["foo"],
                        full_block_screen={"query":"foo","catalog_ids":[],"no_match_reason":"no fit"},
                        fallback_reason="not fit",fallback_owner="hand-built")
        self.assertTrue(any("structured no-match evidence" in e for e in verify(self.root,self.index,self.ledger,phase="plan")))
    def test_structured_empty_block_no_match_can_pass(self):
        self.plan_data()
        self.row.update(mode="fallback",catalog_id=None,screened=[],
                        full_block_screen={"query":"orders register","catalog_ids":[],"no_match_reason":"no matching whole screen",
                                           "no_match_evidence":self.no_match_proof()},
                        fallback_reason="unsupported workflow",fallback_owner="local special editor")
        self.row["child_inventory"]={"parent_catalog_id":None,"parent_symbol":"Card","source_review":"Read-only synthetic fallback","controls":[],"no_material_children_reason":"No distinct child owner in this isolated test fixture."}
        self.assertEqual(verify(self.root,self.index,self.ledger,phase="plan"),[])
    def test_full_block_list_cannot_hide_screened_fit(self):
        self.fragment()
        self.s.update(result="fit")
        self.row["full_block_screen"].update(catalog_ids=[], no_match_reason="claimed absent",
                                              no_match_evidence=self.no_match_proof())
        self.fail("omits screened")
    def test_component_fallback_requires_no_match_proof(self):
        self.plan_data(); self.req["scope"]="component"
        self.row.update(mode="fallback",catalog_id=None,screened=[], fallback_reason="missing",fallback_owner="custom")
        self.assertTrue(any("structured no-match evidence" in e for e in verify(self.root,self.index,self.ledger,phase="plan")))
        self.row["no_match_evidence"]=self.no_match_proof("Select")
        self.assertEqual(verify(self.root,self.index,self.ledger,phase="plan"),[])

    def test_block_only_plan_census_missing(self):
        self.plan_data()
        self.row.pop("child_inventory")
        self.assertTrue(any("material child inventory" in e for e in verify(self.root,self.index,self.ledger,phase="plan")))
    def test_child_parent_owned_plan_and_release(self):
        self.ok()
        self.plan_data()
        self.assertEqual(verify(self.root,self.index,self.ledger,phase="plan"),[])
    def test_child_missing_qa_and_browser_observation(self):
        child=self.row["child_inventory"]["controls"][0]
        child["qa_ids"]=["unknown"]
        self.fail("child QA IDs")
        child["qa_ids"]=["filter"]
        self.ev["cases"][0]["child_observations"]=[]
        self.evidence()
        self.fail("misses linked material children")
    def test_child_catalog_parent_id_and_symbol(self):
        self.row["child_inventory"]["parent_catalog_id"]="b2"
        self.fail("parent catalog ID mismatch")
        self.row["child_inventory"]["parent_catalog_id"]="b1"
        self.row["child_inventory"]["parent_symbol"]="Unrelated"
        self.fail("parent symbol mismatch")
    def test_separate_component_child_plan(self):
        self.plan_data()
        child=self.row["child_inventory"]["controls"][0]
        child.update(owner="separate-decision",child_requirement_id="r2",catalog_id="c1",source_symbol="Select")
        self.ledger["requirements"].append({"id":"r2","scope":"component","behavior":"Status selector"})
        screen=self.ledger["plan"]["screens"][0]
        screen["requirements"].append("r2")
        screen["scan"]["inputs_actions"].append("r2")
        self.ledger["decisions"].append({"requirement_id":"r2","route":"/orders","mode":"full","catalog_id":"c1",
            "planned_owner":"Standalone select","qa_plan":[{"id":"select-status","action":"Select status","expected":"Chosen status"}],
            "queries":["select status"],"screened":[{"catalog_id":"c1","source_observation":"Source inspected","behavior_observation":"Selection works","result":"fit"}],
            "provenance":{"catalog_id":"c1","source":"Pinned CLI","retained":"Status selection"}})
        self.assertEqual(verify(self.root,self.index,self.ledger,phase="plan"),[])
        child["catalog_id"]="b2"
        self.assertTrue(any("selected catalog ID mismatch" in e for e in verify(self.root,self.index,self.ledger,phase="plan")))

    def test_release_requires_recorded_page_errors_list(self):
        self.ev.pop("page_errors"); self.evidence()
        self.fail("observed uncaught page_errors")
    def test_release_rejects_uncaught_adapted_hook_error(self):
        self.ev["page_errors"]=["ReferenceError: useStored is not defined"]
        self.evidence()
        self.fail("uncaught page errors")
    def test_release_requires_visible_expected_route_mount(self):
        self.ev.pop("route_mount"); self.evidence(); self.fail("observed route mount")
        self.ev["route_mount"]={"locator":"role=heading; name=Orders","expected_name":"Orders","observed_name":"Orders","visible":False}
        self.evidence(); self.fail("not visibly mounted")
        self.ev["route_mount"]["visible"]=True
        self.ev["route_mount"]["observed_name"]="Not found"
        self.evidence(); self.fail("does not match expected route")
    def test_release_distinguishes_unrelated_tooling_warning(self):
        self.ev["tooling_errors"]=["Observed browser extension devtools warning; no in-page uncaught error"]
        self.evidence()
        self.ok()

    def test_catalog_owner_without_original_source_fidelity(self):
        self.row.pop("source_fidelity")
        self.fail("source fidelity evidence")
    def test_rewritten_catalog_file_fails_retained_excerpt(self):
        self.row["mode"]="adapted"; self.row["provenance"]["changes"]="rewrote layout"
        self.row["source_fidelity"]["reviewer"]["disposition"]="adapted"
        self.owner.write_text("export function Card() { return <aside>Custom sidebar</aside>; }")
        self.row["source_fidelity"]["product_files"][0]["sha256"]=hashlib.sha256(self.owner.read_bytes()).hexdigest()
        self.fail("source excerpts must exist")
    def test_declared_substantial_replacement_requires_fragment(self):
        self.row["mode"]="adapted"; self.row["provenance"]["changes"]="replaced sidebar"
        f=self.row["source_fidelity"]
        f["reviewer"]["disposition"]="adapted"
        f["regions"][0].update(disposition="replaced", reason="Whole custom owner")
        self.fail("requires fragment/gap")
    def test_fidelity_hash_and_same_state_required(self):
        f=self.row["source_fidelity"]
        f["original_files"][0]["sha256"]="0"*64
        self.fail("SHA-256 mismatch")
        f["original_files"][0]["sha256"]=hashlib.sha256((self.root/"pristine.tsx").read_bytes()).hexdigest()
        f["browser_comparison"]["product"]["state"]="different sidebar state"
        self.fail("same viewport/theme/state")
    def test_fidelity_requires_independent_review_and_child_regions(self):
        f=self.row["source_fidelity"]
        f["reviewer"]["independent"]=False
        self.fail("independent source fidelity")
        f["reviewer"]["independent"]=True
        f["regions"][0]["child_ids"]=[]
        self.fail("misses parent-owned child regions")

    def test_scoped_size_only_adaptation_preserves_sidebar_owner(self):
        self.row["mode"]="adapted"
        self.row["provenance"]["changes"]="Scoped sidebar width and row sizing to fit product; original owner retained"
        self.fidelity_fixture()
        f=self.row["source_fidelity"]
        original=self.root/"pristine-sidebar.css"; product=self.root/"sidebar.css"
        original.write_text(".sidebar { width: 240px; padding: 12px; background: var(--panel); }")
        product.write_text(".sidebar { width: 216px; padding: 10px; background: var(--panel); }")
        for manifest,path in (("original_files",original),("product_files",product)):
            f[manifest].append({"path":path.name,"sha256":hashlib.sha256(path.read_bytes()).hexdigest()})
        f["regions"][-1]={"region":"Sidebar width and padding tokens","dimension":"style","disposition":"adapted",
            "original_file":original.name,"product_file":product.name,"original_excerpt":original.read_text(),
            "product_excerpt":product.read_text(),"reason":"Narrow workspace needs scoped width/padding; original background and anatomy preserved"}
        f["browser_comparison"]["differences"]="Same sidebar state; only intended width/padding differ."
        f["reviewer"]["observation"]="Inspected retained owner and scoped width/padding; original visual and behavior preserved."
        self.ok()

    def block_fragment(self):
        self.row.update(mode="fragment",fragment_reason="Whole block misses weekly/agenda editing, retained month calendar only")
        self.s.update(result="fragment-fit",behavior_gap="Whole event calendar lacks requested agenda workflow",
                      fragment_source="Month-grid JSX and day selection event handlers")
        self.row["provenance"].update(changes="Compose retained month grid with separately selected agenda owners")
    def test_selected_partial_block_fragment_can_pass_plan_and_release(self):
        self.block_fragment()
        self.fidelity_fixture()
        self.ok()
        self.plan_data()
        self.assertEqual(verify(self.root,self.index,self.ledger,phase="plan"),[])
    def test_block_fragment_cannot_bypass_complete_fit(self):
        self.block_fragment()
        self.row["screened"].append({"catalog_id":"b2","result":"fit","source_observation":"Full source inspected","behavior_observation":"Supports entire workflow"})
        self.row["full_block_screen"]["catalog_ids"].append("b2")
        self.fail("fitting complete block was bypassed")
    def test_partial_block_cannot_claim_full_or_adapted(self):
        self.block_fragment()
        for extent in ("full","adapted"):
            self.row["mode"]=extent
            self.fail("fragment-fit cannot claim full/adapted")
    def test_partial_block_requires_concrete_gap_and_fragment_source(self):
        self.block_fragment()
        self.s.pop("behavior_gap")
        self.fail("specific behavior gap")
        self.s["behavior_gap"]="Required agenda absent"
        self.s.pop("fragment_source")
        self.fail("specific retained fragment source")
    def test_fallback_still_cannot_bypass_complete_fit_with_partial_candidate(self):
        self.block_fragment()
        self.row.update(mode="fallback",catalog_id=None,fallback_reason="Local custom",fallback_owner="local")
        self.row["screened"].append({"catalog_id":"b2","result":"fit","source_observation":"Inspected alternative","behavior_observation":"Complete workflow fits"})
        self.row["full_block_screen"]["catalog_ids"].append("b2")
        self.fail("fitting complete block was bypassed")

if __name__ == "__main__":
    unittest.main()
