import json
import tempfile
import unittest
from pathlib import Path
from check_committed_overlay_binding import evaluate, css_errors

class BindingTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        (self.root/"src").mkdir();self.caller=self.root/"src/caller.tsx";self.owner=self.root/"src/sheet.tsx"
        self.row={"caller":"src/caller.tsx","owner":"src/sheet.tsx","kind":"Sheet","import":"./sheet"}
        self.tokens="premium-overlay-motion-owner premium-committed-release"
        self.owner.write_text('function SheetContent({className,overlayClassName}) { return <><SheetOverlay className={overlayClassName}/><SheetPrimitive.Content className={cn("base",className)}/></> } function SheetOverlay({className}) { return <SheetPrimitive.Overlay className={cn("base",className)}/> }')
        self.caller.write_text('import { SheetContent } from "./sheet"; const layer="'+self.tokens+'"; const v=<SheetContent className={layer} overlayClassName={layer}/>')
    def tearDown(self): self.tmp.cleanup()
    def test_actual_shared_variable(self): self.assertEqual(evaluate(self.root,self.row),[])
    def test_direct_conditional_both(self):
        self.caller.write_text('import {SheetContent} from "./sheet"; const v=<SheetContent data-slot="sidebar" className={cn("premium-overlay-motion-owner",closing && "premium-committed-release")} overlayClassName={cn("premium-overlay-motion-owner",closing && "premium-committed-release")}/>')
        self.assertEqual(evaluate(self.root,self.row),[])
    def test_missing_overlay_caller(self):
        self.caller.write_text('import { SheetContent } from "./sheet"; const v=<SheetContent className="'+self.tokens+'"/>')
        self.assertTrue(any("Overlay caller" in e for e in evaluate(self.root,self.row)))
    def test_unforwarded_overlay_wrapper(self):
        self.owner.write_text(self.owner.read_text().replace('className={overlayClassName}','className="default"'))
        self.assertTrue(any("forward" in e for e in evaluate(self.root,self.row)))
    def test_missing_actual_primitive_class(self):
        self.owner.write_text(self.owner.read_text().replace('className={cn("base",className)}','className="default"'))
        self.assertEqual(sum("primitive" in e for e in evaluate(self.root,self.row)),2)
    def test_selector_only_no_explicit_markers(self):
        self.caller.write_text('import {SheetContent} from "./sheet"; const v=<SheetContent data-slot="sidebar"/>')
        self.assertEqual(sum("caller lacks" in e for e in evaluate(self.root,self.row)),2)
    def test_explicit_alias(self):
        self.row.update({"import":"@/sheet","alias_root":"src"})
        self.caller.write_text(self.caller.read_text().replace("./sheet","@/sheet"))
        (self.root/"tsconfig.json").write_text(json.dumps({"compilerOptions":{"paths":{"@/*":["./src/*"]}}}))
        self.assertEqual(evaluate(self.root,self.row),[])
        (self.root/"tsconfig.json").write_text(json.dumps({"compilerOptions":{"paths":{"@/*":["./other/*"]}}}))
        self.assertTrue(evaluate(self.root,self.row))
    def test_multiple_ambiguous_callers(self):
        self.caller.write_text(self.caller.read_text()+';const other=<SheetContent className={layer} overlayClassName={layer}/>')
        self.assertTrue(any("ambiguous" in e for e in evaluate(self.root,self.row)))
    def test_css_output(self):
        f=self.root/"compiled.css";f.write_text('.premium-committed-release[data-state=closed]{pointer-events:none!important}@media(prefers-reduced-motion:reduce){.premium-overlay-motion-owner{animation:none!important}}')
        self.assertEqual(css_errors(self.root,["compiled.css"]),[])
        f.write_text('.premium-overlay-motion-owner{}');self.assertTrue(css_errors(self.root,["compiled.css"]))
    def guard_fixture(self):
        self.row["kind"]="Dialog"; self.row["purpose"]="guard-keep-exit"; self.row["caller_ref"]="guardElement"
        self.owner.write_text(self.owner.read_text().replace("Sheet","Dialog"))
        self.caller.write_text('import {DialogContent} from "./sheet"; const owner="premium-guard-exit-owner "+motionOwner; const a=<DialogContent ref={accountElement} className="other" />; const b=<DialogContent ref={guardElement} className={owner} overlayClassName={owner}/>')
    def test_guard_named_ref_selects_real_guard(self):
        self.guard_fixture();self.assertEqual(evaluate(self.root,self.row),[])
    def test_guard_missing_overlay_marker(self):
        self.guard_fixture();self.caller.write_text(self.caller.read_text().replace("overlayClassName={owner}",'overlayClassName="other"'))
        self.assertTrue(any("Overlay caller" in e for e in evaluate(self.root,self.row)))
    def test_guard_wrong_ref_rejected(self):
        self.guard_fixture();self.row["caller_ref"]="otherElement";self.assertTrue(evaluate(self.root,self.row))
    def test_ordinary_sheet_direct_owner_marker(self):
        self.row.update(purpose="ordinary-sheet-exit",caller_ref="sheetLayer")
        self.caller.write_text('import {SheetContent} from "./sheet"; const layer=motionOwner+" premium-guard-exit-owner"+(committed?" premium-committed-release":""); const s=<SheetContent ref={sheetLayer} className={layer+" local-sheet"} overlayClassName={layer}/>')
        self.assertEqual(evaluate(self.root,self.row),[])
    def test_ordinary_sheet_missing_marker_on_both(self):
        self.row["purpose"]="ordinary-sheet-exit"
        self.assertEqual(sum("caller lacks" in e for e in evaluate(self.root,self.row)),2)
    def test_ordinary_sheet_missing_overlay_marker(self):
        self.row["purpose"]="ordinary-sheet-exit"
        self.caller.write_text('import {SheetContent} from "./sheet"; const s=<SheetContent className="premium-guard-exit-owner" overlayClassName="premium-overlay-motion-owner"/>')
        self.assertEqual(sum("Overlay caller" in e for e in evaluate(self.root,self.row)),1)
    def test_ordinary_sheet_wrong_kind_raises(self):
        self.guard_fixture();self.row["purpose"]="ordinary-sheet-exit"
        with self.assertRaises(ValueError):evaluate(self.root,self.row)
    def test_ordinary_dialog_composed_named_owner(self):
        self.guard_fixture();self.row.update(purpose="ordinary-dialog-exit",caller_ref="guardElement")
        self.caller.write_text('import {DialogContent} from "./sheet"; const marked=cn("premium-overlay-motion-owner premium-guard-exit-owner",committed&&"premium-committed-release"); const q=<DialogContent ref={guardElement} className={cn("local-dialog",marked)} overlayClassName={marked}/>')
        self.assertEqual(evaluate(self.root,self.row),[])
    def test_ordinary_dialog_missing_marker(self):
        self.guard_fixture();self.row["purpose"]="ordinary-dialog-exit"
        self.caller.write_text(self.caller.read_text().replace("premium-guard-exit-owner","premium-committed-release"))
        self.assertEqual(sum("caller lacks" in e for e in evaluate(self.root,self.row)),2)
    def test_ordinary_dialog_requires_dialog(self):
        self.row["purpose"]="ordinary-dialog-exit"
        with self.assertRaises(ValueError):evaluate(self.root,self.row)
    def test_guard_css_preserves_exit(self):
        f=self.root/"output.css";base='.premium-committed-release[data-state=closed]{pointer-events:none!important}@media(prefers-reduced-motion:reduce){.premium-overlay-motion-owner{animation:none!important}}'
        f.write_text(base+'.premium-guard-exit-owner[data-state=closed]{pointer-events:none!important}')
        self.assertEqual(css_errors(self.root,["output.css"],guard=True),[])
        f.write_text(base+'.premium-guard-exit-owner[data-state=closed]{pointer-events:none!important;animation:none!important}')
        self.assertTrue(any("preserve" in e for e in css_errors(self.root,["output.css"],guard=True)))
        f.write_text(base+'.premium-guard-exit-owner[data-state=closed]{pointer-events:auto}')
        self.assertTrue(css_errors(self.root,["output.css"],guard=True))
if __name__=="__main__":unittest.main()
