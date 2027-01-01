import copy
import unittest
from check_guard_route_release import evaluate, run, MATRIX


def fixture():
    gate=dict(name="same",keep_action="keep",next_action="next",accept_action="leave",
              route="/next",heading="Next area",focus_id="main-heading",
              dirty="Unsaved",confirmed="Confirmed",guard_title="Leave for Next area?")
    def seq(target,start):
        return [dict(type=kind,trusted=True,target=target,x=50,y=50,time_ms=start+i)
                for i,kind in enumerate(("pointerdown","pointerup","click"))]
    keep=seq("keep",0);departure=seq("next",20)
    departure[0].update(body="auto",overlay=[dict(slot="dialog-content",mounted=True,state="closed",pointer="none"),
                                            dict(slot="dialog-overlay",mounted=True,state="closed",pointer="none")])
    authority={"records":{"A":{"note":"Confirmed"}},"events":["save-A"]}
    case=dict(name="test",gate="same",width=320,height=520,theme="light",mode="normal",
              trace=keep+departure,accept_trace=seq("leave",240),scripted_delay=False,
              new_guard=True,old_id="1",new_id="2",actual_guard_title="Leave for Next area?",
              actual_destination="/next",actual_heading="Next area",settled_focus=True,
              owner_retired=True,actual_focus={"tag":"H1","id":"main-heading","text":"Next area"},
              persisted_baseline=authority,before=copy.deepcopy(authority),after_accept=copy.deepcopy(authority),
              after=copy.deepcopy(authority),dirty="Unsaved",confirmed="Confirmed",draft="Unsaved")
    return gate,case


class TestGuardRoute(unittest.TestCase):
    def test_exact_observed_overlap(self):
        g,c=fixture();r=evaluate(c,g)
        self.assertTrue(r["passed"]);self.assertTrue(r["actual_mounted_overlap"])
    def test_old_content_only_not_overlap(self):
        g,c=fixture();c["trace"][3]["overlay"][1].update(mounted=False,pointer=None)
        self.assertFalse(evaluate(c,g)["passed"])
        c["mode"]="reduced";r=evaluate(c,g)
        self.assertTrue(r["passed"]);self.assertFalse(r["actual_mounted_overlap"])
    def test_layer_slot_wrong_or_active(self):
        g,c=fixture();c["trace"][3]["overlay"][1]["slot"]="dialog-content"
        self.assertFalse(evaluate(c,g)["passed"])
        g,c=fixture();c["trace"][3]["overlay"][1]["pointer"]="auto"
        self.assertFalse(evaluate(c,g)["passed"])
    def test_stale_or_absent_occurrence(self):
        g,c=fixture();c["new_id"]=c["old_id"]
        self.assertFalse(evaluate(c,g)["passed"])
        c["new_id"]="2";c["new_guard"]=False
        self.assertFalse(evaluate(c,g)["passed"])
    def test_correct_route_wrong_focus(self):
        g,c=fixture();c["actual_focus"]["tag"]="BODY"
        self.assertFalse(evaluate(c,g)["passed"])
        g,c=fixture();c["actual_destination"]="/different"
        self.assertFalse(evaluate(c,g)["passed"])
    def test_persisted_nonempty_snapshot_and_no_write(self):
        g,c=fixture()
        for k in ("persisted_baseline","before","after_accept","after"):c[k]=None
        self.assertFalse(evaluate(c,g)["passed"])
        g,c=fixture();c["after_accept"]["events"].append("unintended-save")
        self.assertFalse(evaluate(c,g)["passed"])
    def test_actual_trusted_and_no_artificial_wait(self):
        g,c=fixture();c["trace"][3]["target"]="old-overlay"
        self.assertFalse(evaluate(c,g)["passed"])
        g,c=fixture();c["scripted_delay"]=True
        self.assertFalse(evaluate(c,g)["passed"])
    def test_required_distinct_matrix(self):
        g,c=fixture();result=run({"gates":[g],"cases":[c]})
        self.assertEqual(len(result["missing"]),11)
        with self.assertRaises(ValueError):run({"gates":[g],"cases":[c,copy.deepcopy(c)]})

if __name__=="__main__":unittest.main()
