import copy,unittest
from check_sheet_departure_frames import evaluate
def case():
    hit={"ok":[True]*5,"nodes":[["TEXTAREA","note"]]*5}
    f={"ms":12,"heading":"Intake","focused":["H1","module-heading"],"bodyPE":"auto","sheet":None,"overlay":None,"edit":hit,"save":hit,"restore":hit}
    return {"label":"test","destination_heading":"Intake","heading_id":"module-heading","trusted_route_choice":True,"no_later_intent":True,"errors":[],"frames":[dict(copy.deepcopy(f),ms=t) for t in (12,30,47,63)]}
class DepartureTests(unittest.TestCase):
    def test_first_pointer_and_exact_heading(self):
        self.assertTrue(evaluate(case())["pass"])
    def test_later_focus_is_not_first_focus(self):
        c=case();c["frames"][0]["focused"]=["BODY",""];r=evaluate(c);self.assertFalse(r["pass"]);self.assertTrue(r["first_pointer_clear"]);self.assertFalse(r["first_heading_exact"]);self.assertEqual(r["first_heading_ms"],30);self.assertTrue(r["untouched_heading_settled"])
    def test_pointer_none_and_intercept_unqualified_despite_heading(self):
        c=case();c["frames"][0]["bodyPE"]="none";c["frames"][0]["edit"]["ok"][0]=False;r=evaluate(c);self.assertFalse(r["first_pointer_clear"]);self.assertEqual(r["first_clear_ms"],30)
    def test_old_opener_after_acquisition_fails_settled(self):
        c=case();c["frames"][-1]["focused"]=["BUTTON","mobile-open"];self.assertFalse(evaluate(c)["untouched_heading_settled"])
    def test_missing_anchor_and_sparse_capture_fail_closed(self):
        c=case();c["trusted_route_choice"]=False
        with self.assertRaises(ValueError):evaluate(c)
        c=case();c["frames"][1]["ms"]=180
        with self.assertRaises(ValueError):evaluate(c)
