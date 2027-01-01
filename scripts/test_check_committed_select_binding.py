import tempfile,unittest
from pathlib import Path
from check_committed_select_binding import evaluate,style_errors

class BindingTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.row=dict(caller="caller.tsx",function="Scope",trigger_testid="scope",owner="select.tsx",owner_import="./select",hook="hook.ts",hook_import="./hook")
        self.caller=self.root/"caller.tsx";self.owner=self.root/"select.tsx";self.hook=self.root/"hook.ts"
        self.source='''import { Select, SelectTrigger, SelectValue, SelectContent } from "./select";
import { useCommittedSelect } from "./hook";
function Scope(){
 const scopeExit=useCommittedSelect();
 return <Select value={scope} onOpenChange={scopeExit.onOpenChange} onValueChange={value=>{scopeExit.markCommitted();setScope(value)}}>
  <SelectTrigger data-testid="scope"><SelectValue>{label(scope)}</SelectValue></SelectTrigger>
  <SelectContent className={"popover "+scopeExit.contentClassName}><SelectItem/></SelectContent>
 </Select>
}
function Other(){return <Select/>}
'''
        self.caller.write_text(self.source)
        self.owner.write_text('function SelectContent({className,...props}){return <SelectPrimitive.Content data-slot="select-content" className={cn("base",className)} {...props}/>}');self.hook.write_text('export function useCommittedSelect(){return {contentClassName:"premium-select-committed"}}')
        self.rule='.premium-select-committed[data-slot="select-content"][data-state="closed"]{animation:none!important;transition:none!important}'
        (self.root/"layout.tsx").write_text('import "./globals.css";')
        (self.root/"globals.css").write_text('@import "./adapter.css";')
        (self.root/"adapter.css").write_text(self.rule)
        (self.root/"built.css").write_text(self.rule)
    def tearDown(self):self.tmp.cleanup()
    def errors(self,source):
        self.caller.write_text(source);return evaluate(self.root,self.row)
    def style(self):return style_errors(self.root,"layout.tsx","globals.css","adapter.css",["built.css"])
    def test_positive_literal_binding_and_css(self):
        self.assertEqual(evaluate(self.root,self.row),[]);self.assertEqual(self.style(),[])
    def test_missing_owner_local_hook_even_if_other_function_has_it(self):
        s=self.source.replace("const scopeExit=useCommittedSelect();","").replace("function Other(){","function Other(){const scopeExit=useCommittedSelect();")
        self.assertTrue(any("owner-local" in e for e in self.errors(s)))
    def test_wrong_hook_open_or_commit_or_marker(self):
        for term in ("onOpenChange","markCommitted","contentClassName"):
            with self.subTest(term=term):
                self.assertTrue(self.errors(self.source.replace("scopeExit."+term,"other."+term)))
    def test_missing_controlled_value(self):
        self.assertTrue(any("controlled" in e for e in self.errors(self.source.replace("value={scope} ",""))))
    def test_empty_inferred_label(self):
        self.assertTrue(any("SelectValue" in e for e in self.errors(self.source.replace("<SelectValue>{label(scope)}</SelectValue>","<SelectValue/>"))))
    def test_wrong_trigger_or_slot(self):
        self.assertTrue(self.errors(self.source.replace('data-testid="scope"','data-testid="other"')))
        self.assertTrue(any("slot" in e for e in self.errors(self.source.replace("<SelectContent className",'<SelectContent data-slot="custom" className'))))
    def test_wrapper_disconnected_marker(self):
        self.owner.write_text(self.owner.read_text().replace('className={cn("base",className)}','className="base"'))
        self.assertTrue(any("forwarding" in e for e in evaluate(self.root,self.row)))
    def test_missing_actual_local_style_or_wrong_compiled_scope(self):
        (self.root/"globals.css").write_text("");self.assertTrue(any("adapter import" in e for e in self.style()))
        (self.root/"globals.css").write_text('@import "./adapter.css";')
        (self.root/"built.css").write_text(self.rule.replace('[data-state="closed"]',''))
        self.assertTrue(any("emitted" in e for e in self.style()))
    def test_missing_layout_entry_import(self):
        (self.root/"layout.tsx").write_text('import "./other.css";');self.assertTrue(any("layout" in e for e in self.style()))
    def test_wrong_owner_mapping(self):
        self.row["owner_import"]="./different"
        self.assertTrue(any("does not map" in e for e in evaluate(self.root,self.row)))
    def all_close(self):
        self.row.pop("hook");self.row.pop("hook_import")
        self.row.update(purpose="all-close",reason="Actual same value and Escape exit lock",trigger_attribute="id")
        self.caller.write_text(self.source.replace('data-testid="scope"','id="scope"').replace('className={"popover "+scopeExit.contentClassName}','className="popover premium-select-release-on-close"'))
        alt=self.rule.replace("premium-select-committed","premium-select-release-on-close")
        (self.root/"adapter.css").write_text(alt);(self.root/"built.css").write_text(alt)
    def test_all_close_actual_literal_and_style(self):
        self.all_close();self.assertEqual(evaluate(self.root,self.row),[])
        self.assertEqual(style_errors(self.root,"layout.tsx","globals.css","adapter.css",["built.css"],["all-close"]),[])
    def test_all_close_marker_missing_or_wrong_layer(self):
        self.all_close();s=self.caller.read_text()
        self.assertTrue(self.errors(s.replace("premium-select-release-on-close","premium-select-committed")))
        self.assertTrue(any("trigger" in e for e in self.errors(s.replace('id="scope"','id="scope" className="premium-select-release-on-close"'))))
    def test_all_close_needs_explicit_reason(self):
        self.all_close();self.row.pop("reason")
        with self.assertRaises(ValueError):evaluate(self.root,self.row)
    def test_both_purposes_check_actual_emitted_rules(self):
        self.all_close()
        self.assertTrue(style_errors(self.root,"layout.tsx","globals.css","adapter.css",["built.css"],["committed-value","all-close"]))
    def test_safe_minified_selector_group_either_order(self):
        c='.premium-select-committed[data-slot=select-content][data-state=closed]'
        a=c.replace("premium-select-committed","premium-select-release-on-close")
        for selectors in (c+","+a,a+", "+c):
            merged=selectors+'{transition:none!important;animation:none!important}'
            (self.root/"adapter.css").write_text(merged);(self.root/"built.css").write_text(merged)
            self.assertEqual(style_errors(self.root,"layout.tsx","globals.css","adapter.css",["built.css"],["committed-value","all-close"]),[])
    def test_safe_minified_shared_committed_release_group(self):
        c='.premium-select-committed[data-slot=select-content][data-state=closed]'
        a=c.replace("premium-select-committed","premium-select-release-on-close")
        overlay='.premium-committed-release[data-state=closed]'
        merged=overlay+','+c+','+a+'{transition:none!important;animation:none!important}'
        (self.root/"adapter.css").write_text(merged);(self.root/"built.css").write_text(merged)
        self.assertEqual(style_errors(self.root,"layout.tsx","globals.css","adapter.css",["built.css"],["committed-value","all-close"]),[])
        (self.root/"built.css").write_text(merged.replace(overlay,'.premium-committed-release[data-state=open]'))
        self.assertTrue(any("emitted" in e for e in self.style()))
    def test_group_with_open_or_global_scope_rejected(self):
        for prefix in ("[data-state=closed]",".premium-select-committed[data-slot=select-trigger][data-state=closed]"):
            (self.root/"built.css").write_text(prefix+","+self.rule)
            self.assertTrue(any("emitted" in e for e in self.style()))
    def test_nested_indented_helper_does_not_truncate_actual_function(self):
        self.all_close();s=self.caller.read_text().replace(' const scopeExit=',' function localHelper(){return null}\n const scopeExit=')
        self.assertEqual(self.errors(s),[])
    def test_all_close_static_label_and_value_required(self):
        self.all_close();s=self.caller.read_text()
        self.assertTrue(any("SelectValue" in e for e in self.errors(s.replace("<SelectValue>{label(scope)}</SelectValue>","<SelectValue/>"))))
        self.assertTrue(any("controlled" in e for e in self.errors(s.replace("value={scope} ",""))))
if __name__=="__main__":unittest.main()
