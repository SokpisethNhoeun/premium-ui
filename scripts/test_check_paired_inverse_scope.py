import copy,unittest
from check_paired_inverse_scope import evaluate
def fixture(scope):
    target="a";later=target if scope=="same-record" else "b"
    b={"a":{"stage":"Queued","note":"initial"},"b":{"stage":"Ready","note":"other"}}
    accepted=copy.deepcopy(b);accepted["a"]["stage"]="Assigned"
    new=copy.deepcopy(accepted);new[later]["note"]="later"
    recovered=copy.deepcopy(new);recovered["a"]["stage"]="Queued"
    def snap(r,n):return {"records":r,"event_count":n,"events":[str(i) for i in range(n)]}
    return dict(label=scope,profile="320-light-normal",later_scope=scope,target=target,later_target=later,initial_changes={"stage":"Assigned"},later_changes={"note":"later"},before=snap(b,0),accepted=snap(accepted,1),later_accepted=snap(new,2),recovered=snap(recovered,3),reloaded=snap(recovered,3),no_op_replayed=snap(recovered,3))
class Tests(unittest.TestCase):
    def test_both_scopes(self):self.assertTrue(evaluate([fixture("same-record"),fixture("distinct-record")])[0]["pass"])
    def test_distinct_record_only_cannot_qualify(self):self.assertFalse(evaluate([fixture("distinct-record")])[0]["pass"])
    def test_same_record_note_erased_despite_distinct_pass(self):
        a=fixture("same-record");a["recovered"]["records"]["a"]["note"]="initial"
        r=evaluate([a,fixture("distinct-record")])[0];self.assertFalse(r["pass"]);self.assertTrue(r["scopes"]["distinct-record"])
    def test_wrong_scope_duplicate_or_sparse_matrix_rejected(self):
        a=fixture("same-record");a["later_scope"]="distinct-record"
        with self.assertRaises(ValueError):evaluate([a])
        with self.assertRaises(ValueError):evaluate([fixture("same-record"),fixture("same-record")])
        with self.assertRaises(ValueError):evaluate([fixture("same-record"),fixture("distinct-record")],True)
