import unittest
from copy import deepcopy
from check_noop_feedback_visibility import evaluate

def rect(l,t,r,b):return dict(left=l,top=t,right=r,bottom=b)
def sample():
    store={"rows":[{"id":"A","note":"confirmed"}],"events":["saved"]}
    return {"label":"case","expected_action":"Save","expected_status":"No changes","before":deepcopy(store),"reload":deepcopy(store),"after":deepcopy(store),"initial_status":"Ready","initial_generation":"0","events":[{"type":t,"trusted":True,"name":"Save","offset":100,"page":0} for t in ("pointerdown","pointerup","click")],"actual":{"text":"No changes","role":"status","generation":"1","rect":rect(20,280,200,310),"clip":rect(0,0,320,372),"viewport":rect(0,0,320,520),"glyphs":[dict(rect(20,282,150,308),hit=True)],"offset":100,"page":0},"errors":[]}

class StatusTests(unittest.TestCase):
    def test_actual_pass(self):self.assertTrue(evaluate(sample())["pass"])
    def test_inside_viewport_but_outside_local_clip(self):
        x=sample();x["actual"]["rect"]=rect(20,391,200,413);x["actual"]["glyphs"]=[dict(rect(20,392,150,411),hit=False)];self.assertFalse(evaluate(x)["pass"])
    def test_second_text_line_clipped(self):
        x=sample();x["actual"]["glyphs"].append(dict(rect(20,295,150,400),hit=False));self.assertFalse(evaluate(x)["pass"])
    def test_overlay_covers_visible_text(self):
        x=sample();x["actual"]["glyphs"][0]["hit"]=False;self.assertFalse(evaluate(x)["pass"])
    def test_same_status_generation(self):
        x=sample();x["actual"]["generation"]="0";self.assertFalse(evaluate(x)["pass"])
    def test_missing_aria_status(self):
        x=sample();x["actual"]["role"]="div";self.assertFalse(evaluate(x)["pass"])
    def test_scrolled_after_activation(self):
        x=sample();x["actual"]["offset"]=110;self.assertFalse(evaluate(x)["pass"])
    def test_synthetic_or_wrong_target(self):
        for k,v in (("trusted",False),("name","Undo")):
            x=sample();x["events"][2][k]=v;self.assertFalse(evaluate(x)["pass"])
    def test_actual_authority_modified(self):
        x=sample();x["after"]["events"].append("another");self.assertFalse(evaluate(x)["pass"])
    def test_page_error(self):
        x=sample();x["errors"]=["unexpected"];self.assertFalse(evaluate(x)["pass"])
    def test_empty_glyphs_rejected(self):
        x=sample();x["actual"]["glyphs"]=[]
        with self.assertRaises(ValueError):evaluate(x)
if __name__=="__main__":unittest.main()
