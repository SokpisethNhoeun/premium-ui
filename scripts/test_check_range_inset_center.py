import unittest
from check_range_inset_center import evaluate
CSS='.premium-range-dialog-owner.premium-range-inset-center[data-slot=dialog-content]{width:var(--width);left:0;right:0;margin-inline:auto;position:fixed;transform:translate(0)}'
SRC='import {Dialog} from "radix-ui"; <Dialog.Content data-slot="dialog-content" className="premium-range-dialog-owner premium-range-inset-center"> </Dialog.Content>'
class InsetCenterTests(unittest.TestCase):
    def test_actual_optimizer_safe_neutral(self):
        self.assertEqual(evaluate(SRC,CSS),[])
        self.assertEqual(evaluate(SRC,CSS.replace('translate(0)','none;translate:none')),[])
    def test_double_translate_and_conflicting_owner_rejected(self):
        self.assertTrue(evaluate(SRC,CSS.replace('translate(0)','translate(-50%);translate:-50%')))
        self.assertTrue(evaluate(SRC.replace('premium-range-inset-center','premium-range-inset-center premium-range-short-top'),CSS))
    def test_direct_owner_actual_slot_import_required(self):
        self.assertTrue(evaluate(SRC.replace('data-slot="dialog-content"',''),CSS))
        self.assertTrue(evaluate(SRC.replace('radix-ui','custom'),CSS))
    def test_inset_margin_missing_or_ambiguous_owner(self):
        self.assertTrue(evaluate(SRC,CSS.replace('right:0;','')))
        self.assertTrue(evaluate(SRC+SRC,CSS))
    def test_shadcn_literal_owner_supported(self):
        self.assertEqual(evaluate('<DialogContent className="premium-range-dialog-owner premium-range-inset-center"/>',CSS),[])

    def test_shadcn_default_independent_translate_neutral(self):
        x='<DialogContent className="premium-range-dialog-owner premium-range-inset-center translate-x-0 translate-y-0"/>'
        y=CSS.replace('translate(0)','none;translate:none!important')
        self.assertEqual(evaluate(x,y,True),[])
        self.assertTrue(evaluate(x,CSS,True))
        self.assertTrue(evaluate(x.replace('translate-y-0',''),y,True))
