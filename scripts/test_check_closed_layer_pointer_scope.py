import unittest
from check_closed_layer_pointer_scope import examine,DEFAULT_CLASSES,DEFAULT_SLOTS
class ClosedScopeTests(unittest.TestCase):
    def bad(self,s):self.assertTrue(examine(s))
    def good(self,s):self.assertFalse(examine(s))
    def test_global(self):self.bad('[data-state=closed]{pointer-events:none!important}')
    def test_broad_ancestor(self):self.bad('main [data-state = "closed"] { pointer-events: none; }')
    def test_trigger(self):self.bad('[data-slot=select-trigger][data-state=closed]{pointer-events:none}')
    def test_explicit_owner(self):self.good('.premium-committed-release[data-state="closed"]{pointer-events:none!important}')
    def test_exact_slot(self):self.good('[data-slot="sheet-content"][data-state=closed],[data-slot="sheet-overlay"][data-state=closed]{pointer-events:none}')
    def test_mixed_list_one_bad(self):self.bad('[data-slot=dialog-content][data-state=closed],button[data-state=closed]{pointer-events:none}')
    def test_parent_class_not_target(self):self.bad('.premium-committed-release [data-state=closed]{pointer-events:none}')
    def test_unrelated_pointer_decl(self):self.good('[data-state=closed]{animation:none}.icon{pointer-events:none}')
    def test_reviewed_custom(self):self.assertFalse(examine('.my-modal[data-state=closed]{pointer-events:none}',DEFAULT_CLASSES|{"my-modal"},DEFAULT_SLOTS))
    def test_complex_needs_manual(self):self.bad(':is([data-slot=sheet-content],button)[data-state=closed]{pointer-events:none}')
    def test_media(self):self.bad('@media(max-width:600px){[data-state=closed]{pointer-events:none!important}}')
    def test_escaped_utility_not_actual_attribute(self):self.good(r'.data-\[state\=closed\]\:pointer-events-none{pointer-events:none}')
if __name__=="__main__":unittest.main()
