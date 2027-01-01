import copy, itertools, unittest
from check_secondary_feedback import evaluate, matrix

def build(w=320,theme="light",mode="normal"):
    def action(name,y,time,focus=False):
        r={"left":10,"top":y,"right":110,"bottom":y+44}
        hits=[{"point":p,"x":10+100*x,"y":y+44*z,"target":name} for p,x,z in [("center",.5,.5),("left",.15,.5),("right",.85,.5),("top",.5,.15),("bottom",.5,.85)]]
        return {"expected_target":name,"target_rect":r,"receipt_rect":{"left":10,"top":370,"right":300,"bottom":510},
                "painted_active":True,"scroll_offset":0,"scroll_mode":"operation","scripted_scroll":False,"auto_wait":False,"hits":hits,
                "events":[{"type":p,"time_ms":time+i,"trusted":True,"actual_target":name,"x":60,"y":y+22,"route":"/receiving","body_pointer_events":"auto","same_receipt":True,"receipt_token":"T1","painted_active":True} for i,p in enumerate(("pointerdown","pointerup","click"))],
                **({"focused_target":name} if focus else {})}
    stage={"id":"T1","kind":"stage","target":"A","related":None};note={"id":"2","kind":"note","target":"B","related":None};undo={"id":"3","kind":"restore","target":"A","related":"T1"}
    return {"label":f"{w}-{theme}-{mode}","gate":"Receiving note","viewport":{"width":w,"height":520},"theme":theme,"mode":mode,
            "source_route":"/reservations","destination_route":"/receiving","actual_route":"/receiving","receipt_token":"T1","upstream_event_id":"T1",
            "editor":action("Note",150,10,True),"save":action("Save",220,30),"undo":action("Undo",410,50),
            "actual_input":{"trusted":True,"actual_target":"Note","time_ms":20,"route":"/receiving","value":"later note"},
            "before_events":[stage],"after_input_events":[stage],"after_save_events":[stage,note],
            "after_undo_events":[stage,note,undo],"expected_save_event":{"kind":"note","target":"B","related":None},"expected_undo_event":{"kind":"restore","target":"A","related":"T1"},
            "expected_saved_value":"later note","observed_saved_value":"later note","observed_after_undo_value":"later note"}

class SecondaryFeedback(unittest.TestCase):
    def test_complete_matrix(self):
        c=[build(*x) for x in itertools.product((320,360,1280),("light","dark"),("normal","reduced"))]
        r=[evaluate(x) for x in c]; self.assertTrue(all(x["pass"] for x in r));self.assertTrue(matrix(c,r,["Receiving note"])["pass"])
        self.assertFalse(matrix(c[:11],r[:11],["Receiving note"])["pass"])
        self.assertFalse(matrix(c+[c[0]],r+[r[0]],["Receiving note"])["pass"])
        self.assertFalse(matrix(c,r,["Receiving note","Other editor"])["pass"])
    def test_click_undo_instead_of_save_rejected(self):
        x=build();x["save"]["events"][0]["actual_target"]="Undo";x["after_save_events"]=[x["before_events"][0],x["after_undo_events"][-1]]
        self.assertFalse(evaluate(x)["pass"])
    def test_all_three_trusted_hits_required(self):
        x=build();x["save"]["events"][1]["trusted"]=False;self.assertFalse(evaluate(x)["pass"])
    def test_wrong_coordinate_rejected(self):
        x=build();x["save"]["events"][0]["y"]+=12;self.assertFalse(evaluate(x)["pass"])
    def test_flank_and_active_receipt_required(self):
        x=build();x["save"]["hits"][4]["target"]="Undo";self.assertFalse(evaluate(x)["pass"])
        x=build();x["save"]["events"][0]["painted_active"]=False;self.assertFalse(evaluate(x)["pass"])
        x=build();x["save"]["events"][0]["same_receipt"]=False;self.assertFalse(evaluate(x)["pass"])
    def test_real_input_focus_and_history(self):
        x=build();x["editor"]["focused_target"]="Navigation";self.assertFalse(evaluate(x)["pass"])
        x=build();x["actual_input"]["trusted"]=False;self.assertFalse(evaluate(x)["pass"])
        x=build();x["after_input_events"].append({"id":"wrong","kind":"note","target":"A","related":None});self.assertFalse(evaluate(x)["pass"])
        x=build();x["observed_after_undo_value"]="old note";self.assertFalse(evaluate(x)["pass"])
    def test_wheel_qualified_not_scripted(self):
        x=build();s=x["editor"];s["scroll_mode"]="user_wheel";s["wheel"]={"trusted":True,"delta_y":150,"offset_before":0,"offset_after":150,"page_before":0,"page_after":0,"owner":"workspace scrollport"};self.assertTrue(evaluate(x)["pass"])
        s["wheel"]["trusted"]=False;self.assertFalse(evaluate(x)["pass"])
        s["wheel"]["trusted"]=True;s["scripted_scroll"]=True;self.assertFalse(evaluate(x)["pass"])
    def test_structure_rejects_missing_or_nonchronological(self):
        x=build();x["undo"]["events"].pop()
        with self.assertRaises(ValueError):evaluate(x)
        x=build();x["actual_input"]["time_ms"]=0
        with self.assertRaises(ValueError):evaluate(x)
    def test_wrong_route_and_token(self):
        x=build();x["save"]["events"][0]["receipt_token"]="another"
        self.assertFalse(evaluate(x)["pass"])
        x=build();x["actual_route"]="/different";self.assertFalse(evaluate(x)["pass"])


class ExplicitRecordScope(unittest.TestCase):
    @staticmethod
    def same():
        x=build();x.update(route_scope="same-route",source_route=x["destination_route"],record_scope="same-record",source_record="A",destination_record="A")
        x["after_save_events"][-1]["target"]="A"
        x["after_undo_events"][1]["target"]="A"
        x["expected_save_event"]["target"]="A"
        return x
    def test_same_route_same_record_requires_explicit_scope_and_physical_save(self):
        x=self.same();self.assertTrue(evaluate(x)["pass"])
        x["save"]["hits"][2]["target"]="Undo";self.assertFalse(evaluate(x)["pass"])
        del x["route_scope"]
        with self.assertRaises(ValueError):evaluate(x)
    def test_same_route_distinct_record_is_not_same_record_proof(self):
        x=build();x.update(route_scope="same-route",source_route=x["destination_route"],record_scope="distinct-record",source_record="A",destination_record="B")
        self.assertTrue(evaluate(x)["pass"])
        x["record_scope"]="same-record"
        with self.assertRaises(ValueError):evaluate(x)
    def test_mismatched_record_events_rejected(self):
        x=self.same();x["source_record"]="X";x["destination_record"]="X"
        self.assertFalse(evaluate(x)["pass"])
        x=self.same();x["expected_undo_event"]["target"]="B"
        self.assertFalse(evaluate(x)["pass"])
    def test_explicit_same_route_missing_record_identity_rejected(self):
        x=self.same();del x["destination_record"]
        with self.assertRaises(KeyError):evaluate(x)
    def test_explicit_changed_route_remains_compatible(self):
        x=build();x.update(route_scope="changed-route",record_scope="distinct-record",source_record="A",destination_record="B")
        self.assertTrue(evaluate(x)["pass"])
        x["source_route"]=x["destination_route"]
        with self.assertRaises(ValueError):evaluate(x)
