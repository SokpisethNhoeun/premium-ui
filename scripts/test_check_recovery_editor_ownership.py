import unittest
from copy import deepcopy
from check_recovery_editor_ownership import evaluate
def fixture(dirty=False):
    before={"records":{"A":{"note":"source after","lane":"B"},"B":{"note":"destination saved","lane":"D"}},"events":[{"id":"A1","kind":"hold","target":"A","related":""},{"id":"B1","kind":"edit","target":"B","related":""}]}
    after=deepcopy(before);after["records"]["A"]={"note":"source before","lane":"A"};after["events"].append({"id":"I1","kind":"inverse","target":"A","related":"A1"})
    values={"note":"unsaved destination" if dirty else "destination saved","lane":"D"}
    def clicks(name,token=None):return [{"type":t,"name":name,"trusted":True,"token":token} for t in ("pointerdown","pointerup","click")]
    c={"label":"case","editor_record":"B","source":{"record":"A","token":"A1","action":"Undo A","expected_restored":{"note":"source before","lane":"A"}},"editable_fields":["note","lane"],"mode":"dirty" if dirty else "clean","before":before,"after":after,"editor_before":{"record":"B","fields":deepcopy(values)},"editor_after":{"record":"B","fields":deepcopy(values)},"undo_events":clicks("Undo A","A1"),"errors":[]}
    if not dirty:c["subsequent_noop"]={"after":deepcopy(after),"events":clicks("Save"),"expected_action":"Save","expected_status":"No changes","initial_status":"Restored A","actual_status":"No changes"}
    return c
class OwnershipTests(unittest.TestCase):
    def test_clean(self):self.assertTrue(evaluate(fixture())["pass"])
    def test_dirty_other_editor(self):self.assertTrue(evaluate(fixture(True))["pass"])
    def test_correct_authority_but_wrong_live_draft(self):
        x=fixture();x["editor_after"]["fields"]={"note":"source before","lane":""};self.assertFalse(evaluate(x)["pass"])
    def test_wrong_rendered_record(self):
        x=fixture();x["editor_after"]["record"]="A";self.assertFalse(evaluate(x)["pass"])
    def test_dirty_overwrite_or_auto_save(self):
        x=fixture(True);x["editor_after"]["fields"]["note"]="destination saved";self.assertFalse(evaluate(x)["pass"])
        x=fixture(True);x["after"]["records"]["B"]["note"]="unsaved destination";self.assertFalse(evaluate(x)["pass"])
    def test_clean_noop_accepts_wrong_write(self):
        x=fixture();x["subsequent_noop"]["after"]["records"]["B"]["lane"]="A";self.assertFalse(evaluate(x)["pass"])
    def test_forged_clean_precondition(self):
        x=fixture();x["editor_before"]["fields"]["note"]="unsaved";self.assertFalse(evaluate(x)["pass"])
    def test_wrong_recovery_click(self):
        x=fixture();x["undo_events"][-1]["token"]="B1";self.assertFalse(evaluate(x)["pass"])
    def test_wrong_inverse_relation(self):
        x=fixture();x["after"]["events"][-1]["related"]="B1";self.assertFalse(evaluate(x)["pass"])
    def test_missing_field_observation(self):
        x=fixture();x["editor_after"]["fields"].pop("lane")
        with self.assertRaises(ValueError):evaluate(x)
    def test_old_status_not_fresh(self):
        x=fixture();x["subsequent_noop"]["initial_status"]="No changes";self.assertFalse(evaluate(x)["pass"])
    def test_same_record_not_this_gate(self):
        x=fixture();x["editor_record"]="A"
        with self.assertRaises(ValueError):evaluate(x)
if __name__=="__main__":unittest.main()
