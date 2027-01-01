import copy,unittest
from check_immediate_receipt_refusal import evaluate
from test_check_committed_overlay_observation import fixture as owner_fixture
def case():
    before={"records":{"r":{"condition":"held","movement":False},"other":{"condition":"ready"}},"events":[{"id":"source","kind":"hold","record":"r"}]}
    accepted=copy.deepcopy(before);accepted["records"]["r"]["movement"]=True;accepted["events"].append({"id":"dep","kind":"movement","record":"r"})
    owner=owner_fixture();owner["kind"]="confirm"
    events=[dict(type=t,ms=i*10,trusted=True,target=target,token="source",same_receipt=True,expanded=True,eligible=True) for i,(target,t) in enumerate((target,t) for target in ("confirm","undo") for t in ("pointerdown","pointerup","click"))]
    return dict(label="test",expected=dict(token="source",record="r",dependent_kind="movement",dependent_fields={"movement":True},refusal_prefix="Restore refused"),errors=[],activations=events,before=before,accepted=accepted,after=copy.deepcopy(accepted),wait_or_retry=False,
                scroll={"trusted_wheel":True,"before_doc":0,"after_doc":0,"before_local":0,"after_local":345},
                ack={"role":"status","visible":True,"before":"Movement confirmed","after":"Restore refused: dependent"},
                confirmation_owner=owner)
class Tests(unittest.TestCase):
    def test_immediate_actual_refusal(self):self.assertTrue(evaluate(case())["pass"])
    def test_overlay_interception_not_a_no_write_pass(self):
        c=case();c["activations"][3]["target"]="overlay";c["ack"]["after"]="Movement confirmed";self.assertFalse(evaluate(c)["pass"])
    def test_retried_same_token_not_immediate(self):
        c=case();c["wait_or_retry"]=True;self.assertFalse(evaluate(c)["checks"]["immediate_no_retry"])
        c=case();[e.update(ms=e["ms"]+200) for e in c["activations"][3:]];self.assertFalse(evaluate(c)["pass"])
    def test_wrong_receipt_or_refusal_with_write_fails(self):
        c=case();c["activations"][-1]["token"]="different";self.assertFalse(evaluate(c)["pass"])
        c=case();c["after"]["records"]["r"]["movement"]=False;self.assertFalse(evaluate(c)["pass"])
    def test_document_scroll_and_missing_dependency_fail(self):
        c=case();c["scroll"]["after_doc"]=120;self.assertFalse(evaluate(c)["pass"])
        c=case();c["accepted"]["events"].pop();self.assertFalse(evaluate(c)["pass"])
