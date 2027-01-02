import tempfile
import unittest
from pathlib import Path
from check_fresh_callers import audit


class Callers(unittest.TestCase):
    def setUp(self):
        self._temp=tempfile.TemporaryDirectory()
        self.addCleanup(self._temp.cleanup)
        self.root=Path(self._temp.name)

    def check(self,source,workspace=False,deviations=(),actionable=False):
        (self.root/"App.tsx").write_text(source)
        return audit(self.root,["App.tsx"],workspace,deviations,actionable)

    def test_native_select_not_hidden_by_peer_library_select(self):
        r=self.check("<Select/><select value={x}><option>Choice</option></select>")
        self.assertFalse(r["pass"]);self.assertEqual(r["findings"][0]["family"],"select")
    def test_native_temporal_and_radio(self):
        r=self.check('<input type="date"/><input type={\'radio\'}/><input type="time"/>')
        self.assertEqual({x["family"] for x in r["findings"]},{"date-picker","radio-group","time-picker"})
    def test_text_and_real_owner(self):
        self.assertTrue(self.check('<Input type="text"/><input type="text"/><Select/>')["pass"])
    def test_comments_not_findings(self):
        self.assertTrue(self.check('/* <select/> */\n<Select/>')["pass"])
    def test_custom_rail_missing_required_owners(self):
        r=self.check('<aside><Button>Navigation</Button></aside>',True)
        self.assertEqual(len(r["findings"]),2);self.assertFalse(r["pass"])
    def test_top_global_sheet(self):
        self.assertTrue(self.check('<SidebarProvider><Sidebar/><Sheet><SheetTrigger asChild><Button aria-label="Menu"/></SheetTrigger><SheetContent side="top"/></Sheet></SidebarProvider>',True)["pass"])
    def test_left_global_sheet(self):
        r=self.check('<SidebarProvider><Sidebar/><Sheet><SheetTrigger asChild><Button aria-label="Menu"/></SheetTrigger><SheetContent side="left"/></Sheet></SidebarProvider>',True)
        self.assertEqual(r["findings"][0]["family"],"mobile-navigation");self.assertFalse(r["pass"])
    def test_non_navigation_sheet_left_allowed(self):
        self.assertTrue(self.check('<SidebarProvider><Sidebar/><Sheet><SheetTrigger>Edit record</SheetTrigger><SheetContent side="left"/></Sheet></SidebarProvider>',True)["pass"])
    def test_scope_deviation_explicit(self):
        d={"source":"App.tsx","family":"select","approved":True,"reason":"User explicitly approved existing native control"}
        self.assertTrue(self.check("<select/>",deviations=[d])["pass"])
        self.assertFalse(self.check("<Select/>",deviations=[d])["pass"])
        d["approved"]=False
        with self.assertRaises(ValueError):self.check("<select/>",deviations=[d])
    def test_actionable_missing_actual_binding_and_token(self):
        r=self.check('<div className="premium-feedback-host"><Toaster/></div> sileo.action({button:{title:"Undo"}})',actionable=True)
        self.assertEqual(len(r["findings"]),3);self.assertFalse(r["pass"])
    def test_bound_caller(self):
        s='import {useReceiptFocusHandoff} from "recipe"; useReceiptFocusHandoff(host,resolve); <div ref={host} className="premium-feedback-host"><Toaster/></div><span data-recovery-token={token}/>'
        self.assertTrue(self.check(s,actionable=True)["pass"])
    def test_import_only_is_not_actual_binding(self):
        s='import {useReceiptFocusHandoff} from "recipe"; <div ref={host} className="premium-feedback-host"><Toaster/></div><span data-recovery-token={token}/>'
        self.assertFalse(self.check(s,actionable=True)["pass"])
    def test_non_actionable_not_invented(self):
        self.assertTrue(self.check('<Toaster/>')["pass"])
    def test_detect_direct_imported_action_even_without_optional_flag(self):
        r=self.check('import {sileo,Toaster} from "sileo"; sileo.action({title:"Changed",button:{title:"Undo"}}); <Toaster/>')
        self.assertTrue(r["actionable_feedback_detected"])
        self.assertFalse(r["pass"])
        self.assertEqual(len(r["findings"]),3)
    def test_detect_named_alias_literal_success_button(self):
        s='import {sileo as notify,Toaster} from "sileo"; notify.success({title:"Saved", description: `Updated ${id}`, button: {title:"Undo",onClick:()=>restore(id)}}); <Toaster/>'
        r=self.check(s);self.assertTrue(r["actionable_feedback_detected"]);self.assertFalse(r["pass"])
    def test_detect_quoted_literal_button_key(self):
        s='import {sileo} from "sileo"; sileo.success({"button":{title:"Undo",onClick:undo}}); <Toaster/>'
        r=self.check(s);self.assertTrue(r["actionable_feedback_detected"]);self.assertFalse(r["pass"])
    def test_detect_namespace_imported_direct_action(self):
        s='import * as notices from "sileo"; notices.sileo.action({button:{title:"Undo"}}); <Toaster/>'
        r=self.check(s);self.assertTrue(r["actionable_feedback_detected"]);self.assertFalse(r["pass"])
    def test_quoted_button_like_value_is_not_actionable(self):
        s='import {sileo} from "sileo"; sileo.success({title:flag?"button":"text"}); <Toaster/>'
        r=self.check(s);self.assertFalse(r["actionable_feedback_detected"]);self.assertTrue(r["pass"])
    def test_do_not_treat_passive_feedback_or_source_example_as_actionable(self):
        s='import {sileo,Toaster} from "sileo"; sileo.success({title:"Saved", description:"button: Undo"}); const example="sileo.action({button:{}})"; <Toaster/>'
        r=self.check(s);self.assertFalse(r["actionable_feedback_detected"]);self.assertTrue(r["pass"])
    def test_direct_imported_action_with_actual_bindings_passes(self):
        s='import {sileo,Toaster} from "sileo"; import {useReceiptFocusHandoff} from "recipe"; useReceiptFocusHandoff(host,resolve); sileo.action({button:{title:"Undo"}}); <div ref={host} className="premium-feedback-host"><Toaster/></div><span data-recovery-token={token}/>'
        r=self.check(s);self.assertTrue(r["actionable_feedback_detected"]);self.assertTrue(r["pass"])
    def test_missing_file_and_escape(self):
        with self.assertRaises(ValueError):audit(self.root,["Missing.tsx"])
        with self.assertRaises(ValueError):audit(self.root,["../outside.tsx"])


if __name__=="__main__":
    unittest.main()
