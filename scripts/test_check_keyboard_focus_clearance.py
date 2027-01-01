import unittest
from check_keyboard_focus_clearance import evaluate
def box(l,t,r,b):return {"left":l,"top":t,"right":r,"bottom":b}
class KeyboardFocusTests(unittest.TestCase):
    def base(self):
        return dict(name="far",viewport=box(0,0,320,520),clip=box(10,100,310,350),target=box(100,150,180,194),outline=box(94,144,186,200),obstructions=[dict(name="sticky",rect=box(0,0,320,96))],expected_target="far",focused_target="far",focus_visible=True,outline_style="solid",hits=[dict(point=k,x=x,y=y,target="far") for k,x,y in [("center",140,172),("left",112,172),("right",168,172),("top",140,156.6),("bottom",140,187.4)]],sample_mode="axis15",tab_event=dict(key="Tab",trusted=True,target="region",time_ms=1),activation_event=dict(key="Enter",trusted=True,target="far",time_ms=2),expected_result="Inspect 101",actual_result="Inspect 101",page_before=600,page_after=490,local_before=0,local_after=400,scripted_scroll=False,tolerance=.25)
    def test_natural_vertical_and_horizontal_reveal(self): self.assertTrue(evaluate(self.base())["pass"])
    def test_keyboard_success_does_not_excuse_sticky_occlusion(self):
        c=self.base();c["obstructions"]=[dict(name="sticky",rect=box(0,0,320,180))]
        self.assertFalse(evaluate(c)["pass"])
    def test_outline_only_overlap_or_clip_fails(self):
        c=self.base()
        for bad in [dict(c,obstructions=[dict(name="footer",rect=box(0,196,320,520))]),dict(c,clip=box(10,148,310,350))]:
            self.assertFalse(evaluate(bad)["pass"])
    def test_synthetic_or_wrong_key_target_and_scripted_reveal(self):
        c=self.base()
        for bad in [dict(c,activation_event=dict(c["activation_event"],trusted=False)),dict(c,activation_event=dict(c["activation_event"],target="other")),dict(c,scripted_scroll=True)]:
            self.assertFalse(evaluate(bad)["pass"])
    def test_unobserved_focus_and_identity_fail(self):
        c=self.base()
        for bad in [dict(c,focus_visible=False),dict(c,outline_style="none"),dict(c,focused_target="other"),dict(c,actual_result="wrong")]:
            self.assertFalse(evaluate(bad)["pass"])
    def test_malformed_missing_outline_event_or_hits(self):
        c=self.base()
        for bad in [dict(c,outline=c["target"]),dict(c,tab_event=dict(c["tab_event"],key="Escape")),dict(c,hits=c["hits"][:4])]:
            with self.assertRaises(ValueError):evaluate(bad)
if __name__=="__main__":unittest.main()
