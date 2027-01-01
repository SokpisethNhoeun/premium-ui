import copy,itertools,unittest
from check_explicit_guard_retirement import evaluate,matrix

def fixture(width=320,theme="light",motion="no-preference",branch="same"):
    plan={"keep":"Keep","leave":"Leave","mobile_opener":"Menu","destination":"B" if branch=="same" else "C","initial_destination":"B","same_target":branch=="same","guard_title":"Discard?","editor_id":"note","confirmed":"existing","dirty":"draft"}
    events=[{"key":key,"name":name,"trusted":True,"x":10,"y":10,"t":time+i} for name,time in (([("Menu",0)] if width<768 else [])+[("B",4),("Keep",10)])+([("Menu",40)] if width<768 else [])+[(plan["destination"],50),("Leave",80)] for i,key in enumerate(("pointerdown","pointerup","click"))]
    selection={"id":"note","start":1,"end":3,"direction":"forward"}
    baseline={"record":{"note":"existing"},"journal":[{"id":"seed"}]}
    def release(id,mode,t):return {"id":id,"mode":mode,"captured":True,"contentDetached":True,"overlayDetached":True,"body":"auto","t":t}
    row={"width":width,"theme":theme,"motion":motion,"type":branch,"pointer":events,"oldActual":{"open":True,"id":1,"text":"Discard?"},"newActual":{"open":True,"id":2,"text":"Discard?"},"oldRetired":True,"newRetired":True,"releaseTrace":[release(1,"keep",14),release(2,"route",84)],"selection":selection,"keep":copy.deepcopy(selection),"leave":{"tag":"H1","text":plan["destination"]},"leaveSettled":{"tag":"H1","text":plan["destination"]},"bodySettled":"auto","guardEvents":[{"id":1,"state":"keep","t":20},{"id":2,"state":"route","active":plan["destination"],"t":90}],"baseline":baseline,"afterKeep":copy.deepcopy(baseline),"afterLeave":copy.deepcopy(baseline),"afterSettled":copy.deepcopy(baseline),"confirmedValue":"existing","dirty":"draft","afterLeaveValue":"existing","afterSettledValue":"existing","errors":[]}
    return row,plan
class ExplicitRetirement(unittest.TestCase):
    def test_explicit_retirement_complete_matrix(self):
        pairs=[fixture(*x) for x in itertools.product((320,360,1280),("light","dark"),("no-preference","reduce"),("same","alternate"))]
        self.assertTrue(matrix([r for r,p in pairs],{r["type"]:p for r,p in pairs})["pass"])
        self.assertFalse(matrix([r for r,p in pairs][:-1],{r["type"]:p for r,p in pairs})["pass"])
    def test_not_actual_dual_retirement(self):
        r,p=fixture();r["releaseTrace"][0]["overlayDetached"]=False;self.assertFalse(evaluate(r,p)["pass"])
    def test_same_reused_guard_and_wrong_focus(self):
        r,p=fixture();r["newActual"]["id"]=1;self.assertFalse(evaluate(r,p)["pass"])
        r,p=fixture();r["leave"]["tag"]="BODY";self.assertFalse(evaluate(r,p)["pass"])
    def test_missing_exact_selection_or_callback(self):
        r,p=fixture();r["keep"]["direction"]="backward";self.assertFalse(evaluate(r,p)["pass"])
        r,p=fixture();r["guardEvents"][1]["active"]="note";self.assertFalse(evaluate(r,p)["pass"])
    def test_no_write_and_discarded_draft_are_distinct(self):
        r,p=fixture();r["afterLeave"]["record"]["note"]="new";self.assertFalse(evaluate(r,p)["pass"])
        r,p=fixture();r["afterLeaveValue"]="draft";self.assertFalse(evaluate(r,p)["pass"])
    def test_trusted_immediate_next_intent(self):
        r,p=fixture();r["pointer"][9]["trusted"]=False;self.assertFalse(evaluate(r,p)["pass"])
        r,p=fixture();r["pointer"][9]["t"]=200;self.assertFalse(evaluate(r,p)["pass"])

    def test_actual_stale_old_callback_after_new_choice_not_editor_fallback(self):
        r,p=fixture();r["guardEvents"][0]={"id":1,"state":"stale","active":"Keep","t":60}
        self.assertTrue(evaluate(r,p)["pass"])
        self.assertTrue(evaluate(r,p)["actual_stale_old_callback"])
        r["guardEvents"][0]["active"]="note";self.assertFalse(evaluate(r,p)["pass"])
        r["guardEvents"][0]["active"]="Keep";r["guardEvents"][0]["t"]=20
        self.assertFalse(evaluate(r,p)["pass"])

    def test_wrong_first_departure_or_scope_rejected(self):
        r,p=fixture();r["pointer"][3]["name"]="Wrong";self.assertFalse(evaluate(r,p)["pass"])
        r,p=fixture();p["same_target"]=False
        with self.assertRaises(ValueError):evaluate(r,p)
