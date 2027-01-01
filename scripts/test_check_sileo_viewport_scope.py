import copy,unittest
from check_sileo_viewport_scope import evaluate
def case():
    return {"tag":"SECTION","attributes":'<section data-sileo-viewport="true">',"matchesSection":True,
            "rect":{"width":320,"height":489},"rules":[{"href":"app.css","rules":[["[data-sileo-viewport]","position: fixed; padding: 12px;"],["section","width: min(760px, 100%); height: calc(100% - 37px);"]]}]}
class ScopeTests(unittest.TestCase):
    def test_actual_global_layout_matches(self):
        self.assertFalse(evaluate(case())["pass"])
    def test_scoped_vendor_and_reset_pass(self):
        a=case();a["rules"][0]["rules"][1]=["section","box-sizing:border-box;"]
        self.assertTrue(evaluate(a)["pass"])
    def test_grouped_selector_and_logical_size(self):
        a=case();a["rules"][0]["rules"][1]=["article, section","min-block-size:300px;"]
        self.assertFalse(evaluate(a)["pass"])
    def test_unobserved_actual_owner_rejected(self):
        a=case();a["tag"]="DIV"
        with self.assertRaises(ValueError):evaluate(a)
