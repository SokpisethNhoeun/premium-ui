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

    def test_feedback_clearance_actual_feedback_and_real_sampled_identity(self):
        base = dict(name="active", kind="feedback-clearance", viewport=box(0,0,320,520),
                    target=box(20,100,120,144), receipt=box(12,340,308,515),
                    expected_target="next", feedback_active=True, operation_scroll=0, scripted_scroll=False,
                    hits=[dict(point=k,x=x,y=y,target="next") for k,x,y in
                          [("center",70,122),("left",35,122),("right",105,122),("top",70,106.6),("bottom",70,137.4)]])
        blocked = [dict(h,target="Undo") if h["point"]=="center" else h for h in base["hits"]]
        self.assertEqual(self.cases(base, dict(base,name="Undo intercepted",hits=blocked),
                                    dict(base,name="expired",feedback_active=False),
                                    dict(base,name="scroll rescue",scripted_scroll=True),
                                    dict(base,name="clipped",viewport=box(0,0,100,520))),
                         [True,False,False,False,False])
        with self.assertRaises(ValueError):
            checks([dict(base,hits=base["hits"][:4])])
        with self.assertRaises(ValueError):
            checks([dict(base,hits=[dict(h,x=70) for h in base["hits"]])])
        with self.assertRaises(ValueError):
            checks([dict(base,hits=[base["hits"][0]]*5)])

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
    def test_scroll_boundary_requires_page_reflow_and_real_inner_action(self):
        base = dict(name="candidate", kind="scroll-boundary", page_client=320, page_scroll=320,
                    container_client=270, container_scroll=690, page_offset_before=0, page_offset_after=0,
                    inner_offset_before=0, inner_offset_after=420, expected_target="Open AC-001",
                    focused_target="Open AC-001", expected_result="Opened AC-001", observed_result="Opened AC-001")
        self.assertEqual(self.cases(base, dict(base, name="escaped", page_scroll=654),
                                    dict(base, name="clipped", container_scroll=270, inner_offset_after=0),
                                    dict(base, name="page shifted", page_offset_after=10),
                                    dict(base, name="wrong focus", focused_target="BODY"),
                                    dict(base, name="wrong result", observed_result="Opened AC-002")),
                         [True, False, False, False, False, False])

    def test_scroll_boundary_rejects_missing_or_fabricated_shape(self):
        with self.assertRaises(ValueError):
            checks([dict(name="partial", kind="scroll-boundary", page_client=320, page_scroll=320)])

    def test_capsule_peers_catches_slot_geometry(self):
        direct=dict(name="cancel",composed=False,rect=box(0,0,100,44),radii=[999]*4)
        composed=dict(name="dialog trigger",composed=True,rect=box(0,0,120,44),radii=[999]*4)
        def c(name,p):
            return dict(name=name,kind="capsule-peers",peers=p,minimum=44,tolerance=.5)
        self.assertEqual(self.cases(c("match",[direct,composed]),
                                    c("old slot",[direct,dict(composed,rect=box(0,0,120,36),radii=[6]*4)]),
                                    c("not a capsule",[direct,dict(composed,radii=[12]*4)]),
                                    c("unequal corners",[direct,dict(composed,radii=[999,22,999,999])]),
                                    c("height mismatch",[direct,dict(composed,rect=box(0,0,120,46))])),
                         [True,False,False,False,False])
        with self.assertRaises(ValueError):
            checks([c("direct only",[direct,dict(composed,composed=False)])])
        with self.assertRaises(ValueError):
            checks([c("missing corner",[direct,dict(composed,radii=[999]*3)])])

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

    def test_overlay_stability_distinguishes_push_from_top_overlay(self):
        base = dict(name="top overlay",kind="overlay-stability",viewport=box(0,0,320,700),
                    overlay=box(8,56,312,500),background_before=box(10,100,310,400),
                    background_open=box(10,100,310,400),background_after=box(10,100,310,400),
                    anchor_max_top=64,scroll_before=120,scroll_after=120,tolerance=1)
        self.assertEqual(self.cases(base,
                    dict(base,name="push",background_open=box(10,460,310,760)),
                    dict(base,name="wrong position",overlay=box(8,180,312,600)),
                    dict(base,name="offscreen",overlay=box(8,56,330,500)),
                    dict(base,name="lost scroll",scroll_after=0)),[True,False,False,False,False])
    def test_overlay_stability_requires_complete_positive_rects(self):
        with self.assertRaises(ValueError):
            checks([dict(name="incomplete",kind="overlay-stability",viewport=box(0,0,320,700))])

    def test_overlay_scroll_requires_open_geometry_not_just_restored_close(self):
        base = dict(name="stable",kind="overlay-scroll",scroll_before=612,
                    scroll_open=612,scroll_after=612,layout_before=305,
                    layout_open=305,layout_after=305,tolerance=1)
        self.assertEqual(self.cases(base,
            dict(base,name="temporary drift",scroll_open=593),
            dict(base,name="temporary width",layout_open=320),
            dict(base,name="final drift",scroll_after=590),
            dict(base,name="rounding",scroll_open=611)), [True,False,False,False,True])
    def test_overlay_scroll_rejects_unscrolled_and_missing_open_measurement(self):
        base = dict(name="stable",kind="overlay-scroll",scroll_before=612,
                    scroll_open=612,scroll_after=612,layout_before=305,
                    layout_open=305,layout_after=305)
        for case in (dict(base,scroll_before=0),dict(base,layout_open=0),
                     {k:v for k,v in base.items() if k!="scroll_open"}):
            with self.assertRaises(ValueError):
                checks([case])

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
