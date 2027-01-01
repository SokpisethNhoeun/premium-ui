import unittest
from check_kpi_glyphs import evaluate
def box(l,t,r,b):return dict(left=l,top=t,right=r,bottom=b)
def f(text,*rects):return dict(text=text,rects=list(rects))
class KPI(unittest.TestCase):
    def card(self,x=0,id="a"):
        return dict(id=id,row="row1",card=box(x,10,x+140,165),label=f("Long label",box(x+10,40,x+110,55),box(x+10,55,x+80,70)),value=f("36",box(x+10,74,x+48,110)),caption=f("Eligible",box(x+10,116,x+90,130)))
    def base(self):return dict(name="fixture",cards=[self.card(),self.card(150,"b")],min_gap=1,peer_tolerance=1,tolerance=.25)
    def test_real_wrap_and_peer_value_alignment(self):self.assertTrue(evaluate(self.base())["pass"])
    def test_label_range_overlap_even_with_card_containment(self):
        c=self.base();c["cards"][0]["label"]["rects"][1]=box(10,55,80,75);self.assertFalse(evaluate(c)["pass"])
    def test_caption_intersects_or_card_escape(self):
        for r in [box(10,109,90,124),box(10,116,144,130)]:
            c=self.base();c["cards"][0]["caption"]["rects"]=[r];self.assertFalse(evaluate(c)["pass"])
    def test_value_peer_misalignment_even_with_separate_text(self):
        c=self.base();c["cards"][1]["value"]["rects"]=[box(160,77,198,112)];self.assertFalse(evaluate(c)["pass"])
    def test_missing_real_range_or_false_peer_row(self):
        for fn in [lambda c:c["cards"][0]["value"].update(rects=[]),lambda c:c["cards"][1].update(card=box(150,25,290,180))]:
            c=self.base();fn(c)
            with self.assertRaises(ValueError):evaluate(c)
    def test_independent_visual_rows_not_forced_to_align(self):
        c=self.base();c["cards"][1]["row"]="row2"
        second=c["cards"][1]
        second["card"]=box(150,210,290,365)
        for field in ("label","value","caption"):
            for q in second[field]["rects"]:q["top"]+=200;q["bottom"]+=200
        self.assertTrue(evaluate(c)["pass"])
    def test_false_peer_split_rejected(self):
        c=self.base();c["cards"][1]["row"]="pretend-row2"
        with self.assertRaises(ValueError):evaluate(c)
if __name__=="__main__":unittest.main()
