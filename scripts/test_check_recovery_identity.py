import unittest
from copy import deepcopy
from check_recovery_identity import evaluate

def example(input="pointer",surface="durable"):
    expected={"token":"operation-A","name":"Restore A","record":"record-A","input":input,"surface":surface}
    types=["pointerdown","pointerup","click"] if input=="pointer" else ["keydown","click"]
    events=[{"type":t,"trusted":True,"connected":True,"disabled":False,"token":"operation-A","name":"Restore A","surface":surface,"focused":True,"key":"Enter" if t=="keydown" else None} for t in types]
    return {"label":"case","expected":expected,"source_acceptance":{"token":"operation-A","record":"record-A","event_id":"operation-A"},
            "activation_events":events,"before_events":["operation-A","operation-B"],
            "after_events":["operation-A","operation-B","inverse-3"],"appended_inverse":{"id":"inverse-3","related":"operation-A","record":"record-A","kind":"inverse"}}

class IdentityTests(unittest.TestCase):
    def test_pointer_exact_durable(self):self.assertTrue(evaluate(example())["pass"])
    def test_keyboard_exact_transient(self):
        x=example("keyboard","transient")
        x["activation_events"].append(dict(x["activation_events"][0],type="keyup",disabled=True))
        self.assertTrue(evaluate(x)["pass"])
    def test_same_node_new_token_name_rejected(self):
        x=example()
        for e in x["activation_events"]:e.update(token="operation-B",name="Restore B",same_node=True)
        self.assertFalse(evaluate(x)["pass"])
    def test_exact_label_wrong_token_rejected(self):
        x=example();x["activation_events"][-1]["token"]="operation-B";self.assertFalse(evaluate(x)["pass"])
    def test_exact_token_wrong_visible_name_rejected(self):
        x=example();x["activation_events"][0]["name"]="Restore B";self.assertFalse(evaluate(x)["pass"])
    def test_missing_token_rejected(self):
        x=example();x["activation_events"][0].pop("token");self.assertFalse(evaluate(x)["pass"])
    def test_wrong_inverse_even_with_good_activation_rejected(self):
        x=example();x["appended_inverse"]["related"]="operation-B";self.assertFalse(evaluate(x)["pass"])
    def test_bad_earlier_authority_or_extra_event_rejected(self):
        x=example();x["after_events"].insert(1,"extra");self.assertFalse(evaluate(x)["pass"])
    def test_synthetic_or_unfocused_keyboard_rejected(self):
        for field in ("trusted","focused"):
            x=example("keyboard");x["activation_events"][0][field]=False;self.assertFalse(evaluate(x)["pass"])
    def test_not_same_surface_or_disabled_rejected(self):
        for field,value in (("surface","transient"),("disabled",True)):
            x=example();x["activation_events"][1][field]=value;self.assertFalse(evaluate(x)["pass"])
    def test_no_source_authority_rejected(self):
        x=example();x["source_acceptance"]["event_id"]="missing";self.assertFalse(evaluate(x)["pass"])
    def test_mixed_input_rejected(self):
        x=example("keyboard");x["activation_events"].insert(1,dict(x["activation_events"][0],type="pointerdown"));self.assertFalse(evaluate(x)["pass"])
    def test_multiple_clicks_rejected(self):
        x=example();x["activation_events"].append(deepcopy(x["activation_events"][-1]));self.assertFalse(evaluate(x)["pass"])

if __name__=="__main__":unittest.main()
