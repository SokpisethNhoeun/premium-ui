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
    def test_bool(self):
        x=case("reduced",[112]*39);x["samples"][1]["value"]=True
        with self.assertRaisesRegex(ValueError,"finite"):evaluate(x)

if __name__=="__main__":
    unittest.main()
