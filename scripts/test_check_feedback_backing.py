import unittest
from check_feedback_backing import evaluate


def fixture(phase="expand"):
    t = 1 if phase == "expand" else 0
    return {"label":"actual receipt", "owner":"installed Sileo motion.rect", "phase":phase,
            "mode":"reduced", "samples":[{"time_ms":i*20, "target_opacity":t,
                    "body_opacity":t, "content_opacity":t} for i in range(20)]}


class BackingTests(unittest.TestCase):
    def test_expanded_and_collapsed(self):
        self.assertTrue(evaluate(fixture())["pass"])
        self.assertTrue(evaluate(fixture("collapse"))["pass"])
    def test_first_frame_transparency(self):
        c=fixture(); c["samples"][0]["body_opacity"]=.0696
        self.assertFalse(evaluate(c)["pass"])
    def test_late_transparency(self):
        c=fixture(); c["samples"][10]["body_opacity"]=.8
        self.assertFalse(evaluate(c)["pass"])
    def test_collapse_stale_body(self):
        c=fixture("collapse"); c["samples"][0]["body_opacity"]=1
        self.assertFalse(evaluate(c)["pass"])
    def test_missing_body_measurement(self):
        c=fixture(); del c["samples"][0]["body_opacity"]
        with self.assertRaises(KeyError): evaluate(c)
    def test_target_change(self):
        c=fixture(); c["samples"][0]["target_opacity"]=0
        with self.assertRaisesRegex(ValueError,"target changed"): evaluate(c)
    def test_sparse_capture(self):
        c=fixture(); c["samples"][-1]["time_ms"]=500
        with self.assertRaisesRegex(ValueError,"maximum gap"): evaluate(c)
    def test_nonfinite_and_boolean(self):
        for v in [float("nan"), True]:
            c=fixture(); c["samples"][0]["body_opacity"]=v
            with self.assertRaisesRegex(ValueError,"finite"): evaluate(c)


if __name__ == "__main__":
    unittest.main()
