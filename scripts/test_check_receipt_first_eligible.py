import copy,unittest
from check_receipt_first_eligible import evaluate
def box(l,t,r,b):return dict(left=l,top=t,right=r,bottom=b)
def target(name,r):
    l,t,x,y=r["left"],r["top"],r["right"],r["bottom"];w=x-l;h=y-t
    coords={"center":(.5,.5),"left":(.15,.5),"right":(.85,.5),"top":(.5,.15),"bottom":(.5,.85)}
    return {"rect":r,"clip":box(0,0,320,520),"hits":[dict(point=k,x=l+w*a,y=t+h*b,target=name) for k,(a,b) in coords.items()]}
def case():
    flags=dict(expanded=True,declared_visible=True,css_visible=True,pointer_enabled=True,enabled=True)
    f={"time_ms":50,"owner_present":True,"token":"token","flags":flags,"scroll_y":0,
       "paint":{"root":1,"body":1,"content":1,"backing":box(10,380,310,506),"pill":box(90,470,230,510),"action_fill":[True]*4},
       "targets":{"undo":target("undo",box(25,420,295,466)),"editor":target("editor",box(20,170,300,214)),"save":target("save",box(20,240,100,284)),"restore":target("restore",box(112,240,235,284))}}
    frames=[dict(time_ms=0,owner_present=False,token=None,flags={k:False for k in flags},scroll_y=0)]
    for t in range(50,301,50):frames.append(dict(copy.deepcopy(f),time_ms=t))
    return {"label":"real","receipt_token":"token","viewport":box(0,0,320,520),"theme":"light","mode":"reduced","complete":True,"scripted_scroll":False,"errors":[],"frames":frames}
class FirstEligibleTests(unittest.TestCase):
    def test_complete_ready_sequence(self):
        r=evaluate(case());self.assertTrue(r["pass"]);self.assertEqual(r["first_eligible_ms"],50)
    def test_later_pass_cannot_hide_first_root_transparency(self):
        c=case();c["frames"][1]["paint"]["root"]=0;r=evaluate(c);self.assertFalse(r["pass"]);self.assertEqual(r["first_failed_frame"]["time_ms"],50)
    def test_first_body_smaller_than_action_even_when_opaque(self):
        c=case();c["frames"][1]["paint"]["backing"]=box(10,380,310,425);self.assertFalse(evaluate(c)["pass"])
    def test_real_editor_flank_or_fill_miss_is_a_failure(self):
        c=case();c["frames"][2]["targets"]["editor"]["hits"][4]["target"]="other:receipt";self.assertFalse(evaluate(c)["pass"])
        d=case();d["frames"][1]["paint"]["action_fill"][0]=False;self.assertFalse(evaluate(d)["pass"])
    def test_missing_prior_or_changed_token_or_gap_invalid(self):
        a=case();a["frames"]=a["frames"][1:]
        b=case();b["frames"][2]["token"]="new"
        c=case();c["frames"][2]["time_ms"]=151
        for bad in (a,b,c):
            with self.assertRaises(ValueError):evaluate(bad)
    def test_hidden_early_frame_is_not_eligible(self):
        c=case();c["frames"][1]["flags"]["css_visible"]=False;c["frames"][1]["paint"]["root"]=0;r=evaluate(c);self.assertTrue(r["pass"]);self.assertEqual(r["first_eligible_ms"],100)
    def test_disjoint_eligible_frames_do_not_establish_continuity(self):
        c=case();c["frames"][2]["flags"]["expanded"]=False
        r=evaluate(c);self.assertFalse(r["pass"]);self.assertEqual(r["first_gap_ms"],100)
        self.assertEqual(r["first_eligible_ms"],50)
    def test_interruption_at_window_boundary_without_eligible_sample_fails(self):
        c=case();c["frames"][4]["flags"]["expanded"]=False
        self.assertFalse(evaluate(c)["pass"])
    def test_legitimate_later_collapse_after_continuous_window(self):
        c=case();c["frames"][5]["flags"]["expanded"]=False
        self.assertTrue(evaluate(c)["pass"])
    def test_page_error_prevents_acceptance(self):
        c=case();c["errors"]=["browser error"];self.assertFalse(evaluate(c)["pass"])

    def test_source_binding_requires_real_event_token_record_and_native_sequence(self):
        c=case();c["source_binding"]={"before_journal":[{"token":"older","record":"A"}],
           "after_journal":[{"token":"older","record":"A"},{"token":"token","record":"B"}],
           "token_field":"token","record_field":"record","expected_record":"B",
           "native_events":[{"type":t,"trusted":True} for t in ("pointerdown","pointerup","click")]}
        self.assertTrue(evaluate(c,True)["pass"])
        for field,value in (("token","wrong"),("record","wrong")):
            d=copy.deepcopy(c);d["source_binding"]["after_journal"][-1][field]=value
            self.assertFalse(evaluate(d,True)["pass"])
        d=copy.deepcopy(c);d["source_binding"]["after_journal"][0]["record"]="changed"
        self.assertFalse(evaluate(d,True)["pass"])
        d=copy.deepcopy(c);d["source_binding"]["native_events"][1]["trusted"]=False
        self.assertFalse(evaluate(d,True)["pass"])
        with self.assertRaises(KeyError):evaluate(case(),True)
