import copy,unittest
from check_same_record_durable_lane import evaluate
def case():
    return {"label":"actual","page_errors":[],"prior":{"token":"a","record":"A","source_event":"save:a","events":["save:a"],"scroll":[0,0],"hits":[True]*5},
        "later":{"new_token":"b","original_token":"a","record":"A","source_event":"save:b","events":["save:a","save:b"],"scroll":[0,0],
                 "same_original_node":True,"actual_old_center_hit_token":"a","original_hits":[True]*5,"new_hits":[True]*5}}
class DurableLaneTests(unittest.TestCase):
    def test_exact_stable_pair(self):self.assertTrue(evaluate(case())["pass"])
    def test_new_action_at_old_center_is_failure_even_with_all_points(self):
        c=case();c["later"]["actual_old_center_hit_token"]="b";self.assertFalse(evaluate(c)["pass"])
    def test_scope_changes_and_replaced_node_fails(self):
        for k,v in (("record","B"),("same_original_node",False),("scroll",[0,10]),("new_token","a")):
            c=case();c["later"][k]=v;self.assertFalse(evaluate(c)["pass"])
    def test_post_commit_error_or_event_rewrite_fails(self):
        c=case();c["page_errors"]=["SyntaxError"];self.assertFalse(evaluate(c)["pass"])
        c=case();c["later"]["events"]=["changed","save:b"];self.assertFalse(evaluate(c)["pass"])
    def test_bad_axial_sample_invalid(self):
        c=case();c["later"]["new_hits"]=[True]
        with self.assertRaises(ValueError):evaluate(c)
