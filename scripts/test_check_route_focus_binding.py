import tempfile,unittest,json
from pathlib import Path
from check_route_focus_binding import evaluate
class BindingTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);(self.root/"src").mkdir()
        self.src=self.root/"src/main.tsx";self.hook=self.root/"src/use-route-focus-handoff.ts";self.hook.write_text("export function useRouteFocusHandoff(){}")
        self.row={"source":"src/main.tsx","hook_source":"src/use-route-focus-handoff.ts","hook_import":"./use-route-focus-handoff","binding":"routeFocus","content_ref":"guardContent","heading_ref":"heading"}
        self.src.write_text('import {useRouteFocusHandoff} from "./use-route-focus-handoff"; const routeFocus=useRouteFocusHandoff(()=>route,foreground); function leave(){routeFocus.begin({destination:target,owners:[{key:owner,element:guardContent.current}]});} function layout(){routeFocus.commit(id,target,heading.current)} const x=<DialogContent ref={guardContent} onCloseAutoFocus={e=>{e.preventDefault();routeFocus.release(id,owner)}}/>;')
    def tearDown(self):self.tmp.cleanup()
    def test_exact(self):self.assertEqual(evaluate(self.root,self.row),[])
    def test_new_barrier_dependency_must_ship_with_hook(self):
        self.hook.write_text('import {createRouteReleaseBarrier} from "./route-release-barrier"; export function useRouteFocusHandoff(){}')
        self.assertTrue(any("sibling dependency" in x for x in evaluate(self.root,self.row)))
        (self.root/"src/route-release-barrier.ts").write_text("export function createRouteReleaseBarrier(){}")
        self.assertEqual(evaluate(self.root,self.row),[])
    def test_copy_without_invocation(self):
        self.src.write_text(self.src.read_text().replace("routeFocus=useRouteFocusHandoff","routeFocus=other"))
        self.assertTrue(any("invoked" in e for e in evaluate(self.root,self.row)))
    def test_wrong_owner(self):
        self.src.write_text(self.src.read_text().replace("element:guardContent.current","element:other.current"))
        self.assertTrue(any("begin missing" in e for e in evaluate(self.root,self.row)))
    def test_wrong_heading(self):
        self.src.write_text(self.src.read_text().replace("heading.current","input.current"))
        self.assertTrue(any("commit missing" in e for e in evaluate(self.root,self.row)))
    def test_wrong_callback_owner_or_missing_default_prevention(self):
        self.src.write_text(self.src.read_text().replace("e.preventDefault();",""))
        self.assertTrue(any("close callback" in e for e in evaluate(self.root,self.row)))
        self.src.write_text(self.src.read_text().replace("ref={guardContent}","ref={other}"))
        self.assertTrue(any("unique" in e for e in evaluate(self.root,self.row)))
    def test_alias_manual(self):
        self.row["hook_import"]="@/use-route-focus-handoff";self.assertTrue(evaluate(self.root,self.row))
    def test_explicit_tsconfig_alias(self):
        self.row.update(hook_import="@/use-route-focus-handoff",alias_root="src")
        self.src.write_text(self.src.read_text().replace("./use-route-focus-handoff","@/use-route-focus-handoff"))
        (self.root/"tsconfig.json").write_text(json.dumps({"compilerOptions":{"paths":{"@/*":["./src/*"]}}}))
        self.assertEqual(evaluate(self.root,self.row),[])
        (self.root/"tsconfig.json").write_text(json.dumps({"compilerOptions":{"paths":{"@/*":["./other/*"]}}}))
        self.assertTrue(evaluate(self.root,self.row))
if __name__=="__main__":unittest.main()
