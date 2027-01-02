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

    def scrollbar_case(self):
        before=dict(client_axis=178,scroll_axis=178,client_cross=278,available_cross=278,landmark=box(12,80,92,104))
        return dict(name="overlay vertical",kind="scrollbar-stability",axis="y",before=before,
                    overflowing=dict(before,scroll_axis=560),after=dict(before),
                    offset_before=0,offset_after=110,affordance_visible=True,tolerance=1)

    def test_scrollbar_stability_rejects_classic_and_reserved_gutters(self):
        base=self.scrollbar_case()
        classic=dict(base,name="classic",overflowing=dict(base["overflowing"],client_cross=263))
        stable=dict(base,name="reserved classic",**{k:dict(base[k],client_cross=263) for k in ("before","overflowing","after")})
        self.assertEqual(self.cases(base,classic,stable),[True,False,False])

    def test_scrollbar_stability_rejects_layout_shift_or_hidden_no_scroll(self):
        base=self.scrollbar_case()
        self.assertEqual(self.cases(base,dict(base,name="horizontal",axis="x"),dict(base,name="moved",overflowing=dict(base["overflowing"],landmark=box(14,80,94,104))),
                                    dict(base,name="not scrolled",offset_after=0),dict(base,name="no track",affordance_visible=False),
                                    dict(base,name="not overflowing",overflowing=base["before"])),[True,True,False,False,False,False])

    def test_scrollbar_stability_rejects_invalid_measurements(self):
        base=self.scrollbar_case()
        for bad in [dict(base,axis="auto"),dict(base,affordance_visible="yes"),dict(base,tolerance=10),
                    dict(base,overflowing=dict(base["overflowing"],client_cross=300)),
                    dict(base,overflowing=dict(base["overflowing"],landmark=box(0,0,0,0)))]:
            with self.assertRaises(ValueError):checks([bad])

    def test_component_escape_despite_document_pass(self):
        self.assertEqual(self.cases(dict(name="page",kind="width",client=305,scroll=305),
                                    dict(name="row icon",kind="containment",outer=box(31,20,274,100),inner=box(259,45,279,65))), [True, False])

    def test_positioned_popup_width_is_not_viewport_containment(self):
        viewport=box(0,0,320,520)
        self.assertEqual(self.cases(
            dict(name="actual positioned popup escaped",kind="containment",outer=viewport,inner=box(31,126,325,424)),
            dict(name="actual calibrated popup",kind="containment",outer=viewport,inner=box(31,126,305,424))
        ),[False,True])

    def clip_case(self, mode="axis15"):
        b=box(100,20,144,64);dx=6.6 if mode=="axis15" else 5;dy=dx
        points=[("center",122,42),("left",100+dx,42),("right",144-dx,42),("top",122,20+dy),("bottom",122,64-dy)]
        return dict(name="full",kind="interactive-clip",viewport=box(0,0,320,520),clip=box(10,10,300,200),target=b,expected_target="date",sample_mode=mode,hits=[dict(point=k,x=x,y=y,target="date") for k,x,y in points],tolerance=.5)
    def test_interactive_clip_rejects_partial_even_all_five_hits(self):
        c=self.clip_case()
        self.assertEqual(self.cases(c,dict(c,name="partially clipped",clip=box(10,22,300,62))),[True,False])
    def test_inset5_and_actual_hit_identity(self):
        c=self.clip_case("inset5");wrong=[dict(x,target="other") if x["point"]=="center" else x for x in c["hits"]]
        self.assertEqual(self.cases(c,dict(c,name="wrong",hits=wrong)),[True,False])
    def test_interactive_clip_requires_current_rect_and_distinct_axis_points(self):
        c=self.clip_case()
        for h in [c["hits"][:4],[c["hits"][0]]*5,[dict(x,x=x["x"]+10) for x in c["hits"]]]:
            with self.assertRaises(ValueError):checks([dict(c,hits=h)])
    def test_interactive_clip_requires_actual_viewport_clip(self):
        c=self.clip_case()
        with self.assertRaises(ValueError):checks([dict(c,clip=box(0,0,330,520))])
    def test_interactive_clip_accepts_fractional_render_rounding_not_two_pixels(self):
        c=self.clip_case();self.assertEqual(self.cases(dict(c,name="rounding",clip=box(10,20.4,300,200)),dict(c,name="actual clip",clip=box(10,22,300,200))),[True,False])
    def compound_case(self):
        return dict(name="compound",kind="compound-control",control=box(19,215,115,259),clip=box(0,49,320,520),value=box(26,226,91,244),indicator=box(94,229,109,244),expected_label="North Fork",actual_label="North Fork",client=94,scroll=94,direction="ltr",minimum_gap=1,tolerance=.25)
    def test_compound_checks_real_value_and_indicator(self):
        c=self.compound_case()
        self.assertEqual(self.cases(c,dict(c,name="icon escaped",indicator=box(96,229,116.75,244)),dict(c,name="wrong text",actual_label="North"),dict(c,name="overflow",scroll=97),dict(c,name="overlap",indicator=box(90,229,105,244))),[True,False,False,False,False])
    def test_compound_clipped_parent_despite_fitting_children(self):
        c=self.compound_case()
        self.assertEqual(self.cases(dict(c,clip=box(0,216,320,520))),[False])
    def test_compound_rtl_trailing_side(self):
        c=self.compound_case()
        rtl=dict(c,direction="rtl",value=box(43,226,108,244),indicator=box(25,229,40,244))
        self.assertEqual(self.cases(rtl,dict(rtl,name="wrong direction",direction="ltr")),[True,False])
    def test_compound_rejects_missing_and_hidden_glyph(self):
        c=self.compound_case()
        for bad in [dict(c,indicator=box(0,0,0,0)),dict(c,actual_label=""),dict(c,direction="auto"),dict(c,minimum_gap=-1)]:
            with self.assertRaises(ValueError):checks([bad])

    def multiline_case(self):
        return dict(name="loaded multiline",kind="multiline-compound-action",control=box(20,100,175,188),
                    value_ranges=[box(29,107,145,125),box(29,124,120,143),box(29,142,141,161),box(29,159,130,177)],
                    indicator=box(154,138,168,152),action_before=box(182,144,286,188),
                    action_after=box(182,144,286,188),expected_label="Long warehouse receiving location",
                    actual_label="Long warehouse receiving location",direction="ltr",minimum_gap=2,tolerance=.25)
    def test_multiline_detects_vertical_label_escape_even_when_action_still_hit(self):
        c=self.multiline_case(); bad=c["value_ranges"][:-1]+[box(29,170,130,189)]
        self.assertEqual(self.cases(c,dict(c,name="clipped text",value_ranges=bad)),[True,False])
    def test_multiline_detects_action_shift_and_indicator_gap_separately(self):
        c=self.multiline_case()
        self.assertEqual(self.cases(c,dict(c,name="action moved",action_after=box(182,147.69,286,191.69)),
                                    dict(c,name="overlapping trailing slot",indicator=box(144,138,158,152))),[True,False,False])
    def test_multiline_rejects_empty_hidden_or_missing_actual_ranges(self):
        c=self.multiline_case()
        for raw in ([],None,[box(0,0,0,0)]):
            with self.assertRaises(ValueError): checks([dict(c,value_ranges=raw)])
    def test_multiline_compares_full_label_and_all_fragments_rtl(self):
        c=self.multiline_case()
        rtl=dict(c,direction="rtl",indicator=box(26,138,40,152),
                 value_ranges=[box(49,107,164,125),box(47,124,162,143)])
        self.assertEqual(self.cases(rtl,dict(rtl,name="wrong value",actual_label="Long warehouse"),
                                    dict(rtl,name="one fragment overlaps",value_ranges=[box(39,107,164,125),box(47,124,162,143)])),[True,False,False])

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
