import copy,unittest
from check_recovery_snapshots import evaluate

def fixture():
    def snap(owner,status,note,event):
        return dict(records={"A":dict(owner=owner,status=status,note=note),"B":dict(owner="Ari",status="Open",note="unchanged")},event_count=event)
    return dict(label="case",target="A",initial_changes=dict(owner="Ravi",status="Held"),later_target="A",later_changes=dict(note="new note"),before=snap("Mina","Ready","old note",1),accepted=snap("Ravi","Held","old note",2),later_accepted=snap("Ravi","Held","new note",3),recovered=snap("Mina","Ready","new note",4),reloaded=snap("Mina","Ready","new note",4))
class Tests(unittest.TestCase):
    def test_exact(self):self.assertTrue(evaluate(fixture())["pass"])
    def test_snapshot_rollback(self):
        x=fixture();x["recovered"]["records"]["A"]["note"]="old note"
        self.assertFalse(evaluate(x)["steps"]["exact_inverse_preserves_later"])
    def test_partial_inverse(self):
        x=fixture();x["recovered"]["records"]["A"]["owner"]="Ravi"
        self.assertFalse(evaluate(x)["steps"]["exact_inverse_preserves_later"])
    def test_unrelated_record_loss(self):
        x=fixture();x["recovered"]["records"]["B"]["note"]="wrong"
        self.assertFalse(evaluate(x)["pass"])
    def test_event_missing(self):
        x=fixture();x["recovered"]["event_count"]=3
        self.assertFalse(evaluate(x)["steps"]["exact_inverse_preserves_later"])
    def test_reload(self):
        x=fixture();x["reloaded"]["records"]["A"]["note"]="old note"
        self.assertFalse(evaluate(x)["steps"]["reload_persistence"])
    def test_later_not_accepted(self):
        x=fixture();x["later_accepted"]["records"]["A"]["note"]="old note"
        self.assertFalse(evaluate(x)["steps"]["independent_later_acceptance"])
    def test_later_conflict_not_valid_for_gate(self):
        x=fixture();x["later_changes"]={"owner":"Else"}
        with self.assertRaisesRegex(ValueError,"unrelated"):evaluate(x)
    def test_missing_unrelated(self):
        x=fixture();del x["before"]["records"]["B"]
        with self.assertRaisesRegex(ValueError,"unrelated"):evaluate(x)
    def test_event_boolean(self):
        x=fixture();x["before"]["event_count"]=True
        with self.assertRaisesRegex(ValueError,"event_count"):evaluate(x)
    def test_different_target_real_later_edit(self):
        x=fixture();x["later_target"]="B";x["later_changes"]={"note":"new unrelated"}
        for k in ["later_accepted","recovered","reloaded"]:
            x[k]["records"]["A"]["note"]="old note";x[k]["records"]["B"]["note"]="new unrelated"
        self.assertTrue(evaluate(x)["pass"])
    def test_no_actual_change_declared(self):
        x=fixture();x["initial_changes"]={"owner":"Mina"}
        with self.assertRaisesRegex(ValueError,"actually change"):evaluate(x)
if __name__=="__main__":unittest.main()
