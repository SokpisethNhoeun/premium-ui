import copy,unittest
from check_recovery_snapshots import evaluate, evaluate_noop_observation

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
    def test_noop_required(self):
        with self.assertRaisesRegex(ValueError,"unchanged resubmission"): evaluate(fixture(),require_noop=True)
    def test_noop_and_ordered_history(self):
        x=fixture()
        x["no_op_replayed"]=copy.deepcopy(x["reloaded"])
        for k in ["before","accepted","later_accepted","recovered","reloaded","no_op_replayed"]:
            x[k]["events"]=["event:"+str(i) for i in range(x[k]["event_count"])]
        self.assertTrue(evaluate(x,require_noop=True)["pass"])
        x["no_op_replayed"]["event_count"]+=1;x["no_op_replayed"]["events"].append("spurious")
        self.assertFalse(evaluate(x,require_noop=True)["steps"]["unchanged_resubmit_no_write"])
    def test_same_count_changed_history_fails(self):
        x=fixture()
        for k in ["before","accepted","later_accepted","recovered","reloaded"]:
            x[k]["events"]=["event:"+str(i) for i in range(x[k]["event_count"])]
        x["reloaded"]["events"][0]="replaced"
        self.assertFalse(evaluate(x)["steps"]["append_only_event_identity"])
    def test_single_explicit_scope_not_full(self):
        x=fixture(); x["record_scope"]="single"
        for k in ["before","accepted","later_accepted","recovered","reloaded"]:
            del x[k]["records"]["B"]
        with self.assertRaisesRegex(ValueError,"single-record"): evaluate(x)
        self.assertEqual(evaluate(x,allow_single_record=True)["record_scope"],"single")
        self.assertTrue(evaluate(x,allow_single_record=True)["pass"])
    def test_no_fake_single_scope(self):
        x=fixture();x["record_scope"]="single"
        with self.assertRaisesRegex(ValueError,"single-record map"): evaluate(x,allow_single_record=True)
    def test_history_missing_required(self):
        x=fixture();x["no_op_replayed"]=copy.deepcopy(x["reloaded"])
        with self.assertRaisesRegex(ValueError,"ordered unique"):evaluate(x,require_noop=True)
    def outcome_fixture(self):
        x=fixture()
        x["no_op_replayed"]=copy.deepcopy(x["reloaded"])
        for k in ["before","accepted","later_accepted","recovered","reloaded","no_op_replayed"]:
            x[k]["events"]=["event:"+str(i) for i in range(x[k]["event_count"])]
        x["no_op_observation"]={"activation":{"trusted":True,"kind":"pointer","target":"Save note"},"record_id":"A","fields":{"note":"new note"},"acknowledgement":{"visible":True,"role":"status","before":"","after":"No changes to save.","expected":"No changes to save."},"page_errors":[]}
        return x
    def test_actual_noop_outcome(self):
        self.assertTrue(evaluate(self.outcome_fixture(),require_noop_outcome=True)["pass"])
    def test_missing_actual_noop_outcome(self):
        x=self.outcome_fixture();del x["no_op_observation"]
        with self.assertRaisesRegex(ValueError,"outcome observation"):evaluate(x,require_noop_outcome=True)
    def test_storage_equal_but_application_error(self):
        x=self.outcome_fixture();x["no_op_observation"]["page_errors"]=["Complete record projections required"]
        self.assertTrue(evaluate(x,require_noop=True)["pass"])
        r=evaluate(x,require_noop_outcome=True)
        self.assertFalse(r["pass"]);self.assertFalse(r["steps"]["no_uncaught_application_error"])
    def test_stale_acknowledgement(self):
        x=self.outcome_fixture();x["no_op_observation"]["acknowledgement"]["before"]="No changes to save."
        self.assertFalse(evaluate(x,require_noop_outcome=True)["steps"]["fresh_visible_accessible_noop_acknowledgement"])
    def test_wrong_actual_field_value(self):
        x=self.outcome_fixture();x["no_op_observation"]["fields"]["note"]="old note"
        self.assertFalse(evaluate(x,require_noop_outcome=True)["steps"]["submitted_values_match_reloaded_authority"])
    def test_untrusted_or_hidden(self):
        x=self.outcome_fixture();x["no_op_observation"]["activation"]["trusted"]=False;x["no_op_observation"]["acknowledgement"]["visible"]=False
        r=evaluate(x,require_noop_outcome=True)
        self.assertFalse(r["steps"]["unchanged_actual_activation"]);self.assertFalse(r["steps"]["fresh_visible_accessible_noop_acknowledgement"])
    def test_clean_workflow_rejects_error_after_confirmed_write_even_if_authority_correct(self):
        c=fixture()
        with self.assertRaises(ValueError):evaluate(c,require_clean_workflow=True)
        c["workflow_page_errors"]=[]
        self.assertTrue(evaluate(c,require_clean_workflow=True)["pass"])
        c["workflow_page_errors"]=["SyntaxError: invalid selector after Save"]
        r=evaluate(c,require_clean_workflow=True)
        self.assertTrue(r["steps"]["independent_later_acceptance"])
        self.assertFalse(r["pass"])

if __name__=="__main__":unittest.main()
