import json
import math
import tempfile
import unittest
from pathlib import Path
from check_geometry import checks, main


def box(l,t,r,b):
    return {"left":l,"top":t,"right":r,"bottom":b}


class GeometryTests(unittest.TestCase):
    def cases(self, *values):
        return [passed for _, passed, _ in checks(list(values))]

    def test_document_overflow_and_contained_width(self):
        self.assertEqual(self.cases(dict(name="escaped grid",kind="width",client=345,scroll=503),
                                    dict(name="contained grid",kind="width",client=345,scroll=345)), [False, True])

    def test_component_escape_despite_document_pass(self):
        self.assertEqual(self.cases(dict(name="page",kind="width",client=305,scroll=305),
                                    dict(name="row icon",kind="containment",outer=box(31,20,274,100),inner=box(259,45,279,65))), [True, False])

    def test_alignment_tolerates_fractional_rounding_not_wrap(self):
        self.assertEqual(self.cases(dict(name="small delta",kind="alignment",positions=[100,100.25,100.4],tolerance=.5),
                                    dict(name="wrapped title",kind="alignment",positions=[228,242,228],tolerance=1)), [True,False])

    def test_target_threshold_is_exact_not_rounded(self):
        self.assertEqual(self.cases(dict(name="at limit",kind="target",rect=box(0,0,24,24),minimum=24),
                                    dict(name="near miss",kind="target",rect=box(0,0,23.99,24),minimum=24),
                                    dict(name="comfortable width",kind="target",rect=box(0,0,38,44),minimum=44)), [True,False,False])

    def test_touching_edges_not_overlap(self):
        self.assertEqual(self.cases(dict(name="touch",kind="overlap",a=box(0,0,24,24),b=box(24,0,48,24)),
                                    dict(name="overlap",kind="overlap",a=box(0,0,24,24),b=box(22,0,46,24))), [True,False])

    def test_gap_for_independent_actions_and_joined_exception(self):
        self.assertEqual(self.cases(dict(name="touching",kind="gap",end=44,next_start=44,minimum=8),
                                    dict(name="explicit row gap",kind="gap",end=44,next_start=52,minimum=8),
                                    dict(name="intentional joined",kind="gap",end=44,next_start=44,minimum=0),
                                    dict(name="overlap",kind="gap",end=44,next_start=42,minimum=0)),[False,True,True,False])
    def test_gap_missing_or_invalid_measurement(self):
        with self.assertRaises(ValueError):
            checks([dict(name="bad",kind="gap",end=44,next_start=48,minimum=-1)])

    def test_negative_position_and_containment(self):
        self.assertEqual(self.cases(dict(name="negative viewport coordinates",kind="containment",outer=box(-30,-20,100,80),inner=box(-10,-5,90,70))), [True])

    def test_invalid_inputs_fail_closed(self):
        for invalid in ([], [{"name":"x","kind":"width","client":True,"scroll":5}],
                        [{"name":"x","kind":"width","client":0,"scroll":0}],
                        [{"name":"x","kind":"width","client":10**1000,"scroll":1}],
                        [{"name":"x","kind":[],"client":1,"scroll":1}],
                        [{"name":"x","kind":"alignment","positions":[1,math.inf],"tolerance":0}],
                        [{"name":"x","kind":"target","rect":box(0,0,0,0),"minimum":24}],
                        [{"name":"x","kind":"width","client":5,"scroll":5,"unexpected":1}]):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                checks(invalid)

    def test_duplicate_names_invalid(self):
        c=dict(name="same",kind="width",client=1,scroll=1)
        with self.assertRaises(ValueError):
            checks([c,c])

    def test_cli_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"case.json"
            p.write_text(json.dumps([dict(name="pass",kind="width",client=320,scroll=320)]))
            self.assertEqual(main([str(p)]),0)
            p.write_text(json.dumps([dict(name="fail",kind="width",client=320,scroll=330)]))
            self.assertEqual(main([str(p)]),1)
            p.write_text("[]")
            self.assertEqual(main([str(p)]),2)


if __name__ == "__main__":
    unittest.main()
