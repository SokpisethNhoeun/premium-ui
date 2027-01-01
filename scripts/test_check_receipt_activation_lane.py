import copy,unittest
from check_receipt_activation_lane import evaluate
def box(l,t,r,b):return {"left":l,"top":t,"right":r,"bottom":b}
def fixture():
    clip=box(0,48,320,335)
    def events(name,x,y,same):
        return [dict(type=typ,target=name,trusted=True,x=x,y=y,same_receipt=same,expanded=same,opacity=1 if same else 0,clip=copy.deepcopy(clip),document_scroll=0) for typ in ("pointerdown","pointerup","click")]
    return dict(label="case",mode="reserved",viewport=box(0,0,320,520),pre_activation_clip=clip,settled_clip=copy.deepcopy(clip),receipt_wrapper=box(8,350,312,510),receipt_paint=box(9,355,311,505),settled_opacity=1,origin_name="Allocate",origin_target_rect=box(20,230,180,270),origin=events("Allocate",100,250,False),expected_followups=["note","Save","Undo"],continuation=events("note",50,280,True)+events("Save",70,310,True)+events("Undo",150,470,True))
class Tests(unittest.TestCase):
    def test_reserved(self):self.assertTrue(evaluate(fixture())["pass"])
    def test_wrapper_halo_even_if_svg_below(self):
        x=fixture();x["receipt_wrapper"]=box(8,245,312,510)
        self.assertFalse(evaluate(x)["checks"]["origin_outside_settled_wrapper_and_paint"])
    def test_shrinking_clip_during_expansion(self):
        x=fixture();x["pre_activation_clip"]=box(0,48,320,520)
        self.assertFalse(evaluate(x)["checks"]["stable_actual_reserved_clip"])
    def test_mounted_but_collapsed_fails(self):
        x=fixture();x["continuation"][-1]["expanded"]=False;x["continuation"][-1]["opacity"]=0
        self.assertFalse(evaluate(x)["checks"]["actual_named_same_painted_receipt_continuation"])
    def test_direct_tall_not_claimed_reserved(self):
        x=fixture();x["mode"]="direct";x["settled_clip"]=box(0,48,320,520)
        r=evaluate(x);self.assertTrue(r["pass"]);self.assertNotIn("stable_actual_reserved_clip",r["checks"])
    def token_fixture(self):
        x=fixture()
        for e in x["origin"]:e["token"]=None
        for e in x["continuation"]:e["token"]="original"
        return x
    def test_exact_token_requires_raw_evidence(self):
        with self.assertRaises(ValueError):evaluate(fixture(),exact_token=True)
        self.assertTrue(evaluate(self.token_fixture(),exact_token=True)["pass"])
    def test_rebound_or_preexisting_receipt_rejected(self):
        x=self.token_fixture();x["continuation"][-1]["token"]="different"
        self.assertFalse(evaluate(x,exact_token=True)["pass"])
        y=self.token_fixture();y["origin"][-1]["token"]="already present"
        self.assertFalse(evaluate(y,exact_token=True)["pass"])
    def test_incomplete_and_untrusted(self):
        x=fixture();x["continuation"].pop()
        with self.assertRaises(ValueError):evaluate(x)
        x=fixture();x["origin"][0]["trusted"]=False
        self.assertFalse(evaluate(x)["pass"])
if __name__=="__main__":unittest.main()
