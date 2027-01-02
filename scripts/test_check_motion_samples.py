import copy
import unittest
from check_motion_samples import evaluate

def case(mode, values):
    return {"label":"toast shape","owner":"actual SVG body","property":"height CSS px","mode":mode,"expected_final":112,"samples":[{"time_ms":i*20,"value":v} for i,v in enumerate(values)]}

class MotionTests(unittest.TestCase):
    def test_normal_real_levels(self):
        self.assertTrue(evaluate(case("normal",[10,42,78,104]+[112]*35))["pass"])
    def test_normal_no_transition(self):
        self.assertFalse(evaluate(case("normal",[112]*39))["pass"])
    def test_reduced_initial_measurement(self):
        self.assertTrue(evaluate(case("reduced",[50,112]+[112]*37))["pass"])
    def test_reduced_active_spring(self):
        self.assertFalse(evaluate(case("reduced",[50,70,89,105,113]+[112]*34))["pass"])
    def test_wrong_final(self):
        self.assertFalse(evaluate(case("normal",[10,42,78]+[109]*36))["pass"])
    def test_too_short(self):
        with self.assertRaisesRegex(ValueError,"window"):
            evaluate(case("reduced",[112]*7))
    def test_nan_value(self):
        x=case("normal",[112]*39);x["samples"][5]["value"]=float("nan")
        with self.assertRaisesRegex(ValueError,"finite"): evaluate(x)
    def test_sparse_gap(self):
        x=case("normal",[10,42,78]+[112]*36);x["samples"][10]["time_ms"]+=150
        with self.assertRaisesRegex(ValueError,"increase|gap"):evaluate(x)
    def test_wrong_mode(self):
        with self.assertRaisesRegex(ValueError,"mode"):evaluate(case("fake",[112]*39))
    def test_stable_normal_is_not_motion(self):
        x=case("normal",[112]*39);x.update(expectation="stable",expected_initial=112)
        r=evaluate(x)
        self.assertTrue(r["pass"]);self.assertFalse(r["demonstrates_motion"])
    def test_stable_cannot_hide_changed_target(self):
        x=case("normal",[112]*39);x.update(expectation="stable",expected_initial=80)
        with self.assertRaisesRegex(ValueError,"equal"):evaluate(x)
    def test_stable_requires_initial(self):
        x=case("normal",[112]*39);x["expectation"]="stable"
        with self.assertRaisesRegex(ValueError,"expected_initial"):evaluate(x)
    def test_stable_jump_fails(self):
        x=case("normal",[112,109]+[112]*37);x.update(expectation="stable",expected_initial=112)
        self.assertFalse(evaluate(x)["pass"])
    def test_state_flip_invalid(self):
        x=case("reduced",[112]*39);x["target_state"]="expanded"
        for s in x["samples"]:s["target_state"]="expanded"
        x["samples"][12]["target_state"]="collapsed"
        with self.assertRaisesRegex(ValueError,"changed"):evaluate(x)
    def test_state_missing_invalid(self):
        x=case("normal",[10,42,78]+[112]*36);x["target_state"]="expanded"
        with self.assertRaisesRegex(ValueError,"missing"):evaluate(x)
    def test_state_consistent(self):
        x=case("normal",[10,42,78]+[112]*36);x["target_state"]="expanded"
        for s in x["samples"]:s["target_state"]="expanded"
        self.assertTrue(evaluate(x)["demonstrates_motion"])
    def test_target_geometry_flip_invalid(self):
        x=case("normal",[10,42,78]+[112]*36)
        for s in x["samples"]:s["expected_target"]=112
        x["samples"][1]["expected_target"]=90
        with self.assertRaisesRegex(ValueError,"expected_target"):evaluate(x)
    def test_last_frame_only_not_settled(self):
        x=case("normal",[10,42,78]+[109]*35+[112])
        self.assertFalse(evaluate(x)["pass"])
    def test_bool(self):
        x=case("reduced",[112]*39);x["samples"][1]["value"]=True
        with self.assertRaisesRegex(ValueError,"finite"):evaluate(x)

    def test_position_transition_real_intermediate_frames(self):
        x=case("normal",[10,30,58,82,102]+[112]*34)
        x.update(expectation="position-transition",expected_initial=10)
        self.assertTrue(evaluate(x)["demonstrates_motion"])
    def test_position_transition_jump_fails(self):
        x=case("normal",[10,11,12,112]+[112]*35)
        x.update(expectation="position-transition",expected_initial=10)
        self.assertFalse(evaluate(x)["pass"])
    def test_position_transition_late_start_fails(self):
        x=case("normal",[50,70,90,112]+[112]*35)
        x.update(expectation="position-transition",expected_initial=10)
        self.assertFalse(evaluate(x)["pass"])
    def test_position_transition_reduced(self):
        x=case("reduced",[10,112]+[112]*37)
        x.update(expectation="position-transition",expected_initial=10)
        self.assertTrue(evaluate(x)["pass"])
        self.assertFalse(evaluate(x)["demonstrates_motion"])
    def test_position_transition_requires_initial(self):
        x=case("normal",[10,40,80]+[112]*36)
        x["expectation"]="position-transition"
        with self.assertRaisesRegex(ValueError,"expected_initial"):evaluate(x)

if __name__=="__main__":
    unittest.main()
