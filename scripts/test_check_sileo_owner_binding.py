import tempfile,unittest
from pathlib import Path
from check_sileo_owner_binding import check
class SileoOwnerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.p=Path(self.tmp.name)
        self.caller=self.p/"main.tsx"
        self.css=self.p/"built.css"
        self.adapter=self.p/"sileo-0.1.6.css"
        self.source="import { Toaster as Receipt } from 'sileo'; import 'sileo/styles.css'; import './sileo-0.1.6.css'; const Test=()=> <div className=\"premium-feedback-host\"><Receipt/></div>;"
        self.rules=".premium-feedback-host [data-sileo-viewport]{zoom:.82}.premium-feedback-host [data-sileo-body],.premium-feedback-host [data-sileo-pill]{fill:#000}.premium-feedback-host [data-sileo-button]{min-height:56px}.premium-feedback-host [data-sileo-content]{opacity:1}"
        self.adapter.write_text(self.rules)
        self.caller.write_text(self.source)
        self.css.write_text(self.rules)
    def tearDown(self):self.tmp.cleanup()
    def result(self):return check(self.p,"main.tsx",["main.tsx"],["built.css"])
    def test_bound_alias_and_css(self):self.assertTrue(self.result()["pass"])
    def test_actionable_host_ref_and_token_and_hook(self):
        source=self.source.replace("import { Toaster as Receipt }", "import { Toaster as Receipt, sileo }")
        source="import { useReceiptFocusHandoff as handoff } from './use-receipt-focus-handoff';"+source.replace('className="premium-feedback-host"','className="premium-feedback-host" ref={hostRef}')
        source+="const hostRef=useRef(null); handoff(hostRef, token=>find(token));sileo.success({description:<span data-recovery-token={token}>Operation</span>,button:{title:'Undo'}});"
        self.caller.write_text(source)
        self.assertTrue(check(self.p,"main.tsx",["main.tsx"],["built.css"],actionable=True)["pass"])
        for bad in (source.replace("handoff(hostRef,","handoff(other,"),source.replace("data-recovery-token","data-token"),source.replace("ref={hostRef}","")):
            self.caller.write_text(bad)
            self.assertFalse(check(self.p,"main.tsx",["main.tsx"],["built.css"],actionable=True)["pass"])
    def test_actionable_is_explicit(self):
        self.assertTrue(self.result()["pass"])
        self.assertFalse(check(self.p,"main.tsx",["main.tsx"],["built.css"],actionable=True)["pass"])
    def test_reduced_ready_must_be_actual_scoped_media(self):
        reduced='@media(prefers-reduced-motion:reduce){.premium-feedback-host [data-sileo-description]{content-visibility:visible!important}.premium-feedback-host [data-sileo-toast]:not([data-ready=true]) [data-sileo-button]{visibility:hidden!important;pointer-events:none!important}}'
        def result(extra):
            self.css.write_text(self.rules+extra)
            return check(self.p,"main.tsx",["main.tsx"],["built.css"],reduced_ready=True)["pass"]
        self.assertTrue(result(reduced))
        self.assertFalse(result(""))
        self.assertFalse(result(reduced.replace("reduce","no-preference")))
        self.assertFalse(result(reduced.replace("content-visibility:visible","content-visibility:auto")))
        self.assertFalse(result(reduced.replace("pointer-events:none","pointer-events:auto")))
    def test_normal_ready_requires_actual_host_and_compiled_media(self):
        base=self.source.replace('className="premium-feedback-host"','className="premium-feedback-host premium-feedback-paced-action"')+"sileo.action({autopilot:{expand:0}});"
        normal='@media(prefers-reduced-motion:no-preference){.premium-feedback-host.premium-feedback-paced-action [data-sileo-content][data-visible=true]{animation:premium-sileo-paced-content 100ms}.premium-feedback-host.premium-feedback-paced-action [data-sileo-content][data-visible=true] [data-sileo-button]{animation:premium-sileo-action-eligibility 390ms}}'
        def result(src,css):
            self.caller.write_text(src);self.css.write_text(self.rules+css)
            return check(self.p,"main.tsx",["main.tsx"],["built.css"],normal_ready=True)["pass"]
        self.assertTrue(result(base,normal))
        self.assertFalse(result(base.replace(" premium-feedback-paced-action",""),normal))
        self.assertFalse(result(base.replace("expand:0","expand:60"),normal))
        self.assertFalse(result(base,normal.replace("no-preference","reduce")))
        self.assertFalse(result(base,normal.replace("premium-sileo-action-eligibility","other")))
    def test_copy_is_not_import(self):
        self.caller.write_text(self.source.replace("import './sileo-0.1.6.css';",""))
        self.assertFalse(self.result()["pass"])
    def test_not_rendered_inside_host(self):
        self.caller.write_text(self.source.replace("<Receipt/></div>","</div><Receipt/>"))
        self.assertFalse(self.result()["pass"])
    def test_missing_actual_base_import(self):
        self.caller.write_text(self.source.replace("import 'sileo/styles.css';",""))
        self.assertFalse(self.result()["pass"])
    def test_not_emitted(self):
        self.css.write_text(self.rules.replace("zoom:.82","max-width:100%"))
        self.assertFalse(self.result()["pass"])
    def test_unscoped_emitted_rules(self):
        self.css.write_text(self.rules.replace(".premium-feedback-host ",""))
        self.assertFalse(self.result()["pass"])
if __name__=="__main__":unittest.main()
