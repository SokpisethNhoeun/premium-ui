import copy,unittest
from check_committed_overlay_observation import evaluate
def fixture():
    node={"connected":True,"state":"open","marker":False,"motionOwner":True,"pointer":"auto","animation":"in"}
    closed={"connected":False,"state":"closed","marker":True,"motionOwner":True,"pointer":None,"animation":None}
    f={"ms":15,"content":closed,"overlay":copy.deepcopy(closed),"bodyPointer":"auto"}
    return {"label":"case","kind":"route","command":"link","distinct":True,"pre":{"content":node,"overlay":copy.deepcopy(node)},
            "events":[{"type":t,"trusted":True,"target":"link"} for t in ("pointerdown","pointerup","click")],
            "frames":[dict(copy.deepcopy(f),ms=t) for t in (15,32,49)],"mutations":[],"complete":True,"errors":[]}
class Tests(unittest.TestCase):
    def test_explicit_dual_marker(self):self.assertTrue(evaluate(fixture())["pass"])
    def test_accepted_confirmation_same_actual_dual_marker_contract(self):
        c=fixture();c["kind"]="confirm";self.assertTrue(evaluate(c)["pass"])
        c["frames"][0]["overlay"].update(connected=True,pointer="auto")
        self.assertFalse(evaluate(c)["pass"])
    def test_unbound_wrapper_prop_is_not_actual_overlay(self):
        c=fixture();c["frames"][0]["overlay"]["marker"]=False
        self.assertFalse(evaluate(c)["checks"]["actual_overlay_binding"])
    def test_marked_but_connected_intercept_fails(self):
        c=fixture();c["frames"][0]["overlay"].update(connected=True,pointer="auto")
        self.assertFalse(evaluate(c)["checks"]["first_overlay_released"])
    def test_body_lock_remains_failure_when_both_disconnect(self):
        c=fixture();c["frames"][0]["bodyPointer"]="none"
        self.assertFalse(evaluate(c)["pass"])
    def test_late_marker_cannot_rescue_first_gate(self):
        c=fixture();c["frames"][0]["overlay"]["marker"]=False
        c["mutations"]=[dict(copy.deepcopy(c["frames"][1]),ms=20)]
        self.assertFalse(evaluate(c)["pass"])
    def test_incomplete_untrusted_and_sparse_rejected(self):
        c=fixture();c["events"][1]["trusted"]=False;self.assertFalse(evaluate(c)["pass"])
        c=fixture();c["distinct"]=False
        with self.assertRaises(ValueError):evaluate(c)
        c=fixture();c["frames"][1]["ms"]=140
        with self.assertRaises(ValueError):evaluate(c)
