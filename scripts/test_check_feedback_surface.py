import copy
import unittest
from check_feedback_surface import evaluate, run, MATRIX


def fixture():
    gate=dict(name="details",action="Edit dates",kind="dialog",destination="Stay dates")
    bounds=dict(left=0,top=0,right=320,bottom=520)
    target=dict(left=20,top=100,right=120,bottom=144)
    center=(70,122)
    geom=dict(name="case",kind="feedback-clearance",viewport=bounds,target=target,
              receipt=dict(left=10,top=350,right=310,bottom=510),
              expected_target="Edit dates",feedback_active=True,operation_scroll=0,
              scripted_scroll=False,
              hits=[dict(point=p,x=20+100*x,y=100+44*y,target="Edit dates")
                    for p,x,y in [("center",.5,.5),("left",.15,.5),("right",.85,.5),("top",.5,.15),("bottom",.5,.85)]])
    case=dict(name="case",gate="details",width=320,height=520,theme="light",mode="normal",
              action="Edit dates",kind="dialog",geometry=geom,initial_target=target,initial_clip=bounds,
              final_clip=bounds,initial_scroll=0,scroll_owner="workspace",wheel=None,receipt_token="old",
              before={"events":["stage"],"record":{"status":"staged"}},after={"events":["stage"],"record":{"status":"staged"}},
              events=[dict(type=e,trusted=True,target="Edit dates",painted_active=True,same_receipt=True,
                           receipt_token="old",x=center[0],y=center[1],time_ms=i)
                      for i,e in enumerate(("pointerdown","pointerup","click"))],
              destination_before="",destination_after="Stay dates",destination_visible=True)
    return gate,case


class SurfaceTest(unittest.TestCase):
    def test_actual_route_or_dialog_and_unchanged(self):
        g,c=fixture(); self.assertTrue(evaluate(c,g)["passed"])
    def test_receipt_intercepts(self):
        g,c=fixture(); c["geometry"]["hits"][0]["target"]="Undo"
        self.assertFalse(evaluate(c,g)["passed"])
    def test_wrong_trusted_target_and_side_effect(self):
        g,c=fixture(); c["events"][0]["target"]="Undo"; c["after"]["events"].append("restore")
        self.assertFalse(evaluate(c,g)["passed"])
    def test_stale_receipt(self):
        g,c=fixture(); c["events"][1]["receipt_token"]="new"
        self.assertFalse(evaluate(c,g)["passed"])
    def test_no_destination(self):
        g,c=fixture(); c["destination_after"]=""
        self.assertFalse(evaluate(c,g)["passed"])
    def test_clipped_requires_real_reveal(self):
        g,c=fixture(); c["initial_target"]=dict(left=20,top=480,right=120,bottom=524)
        self.assertFalse(evaluate(c,g)["passed"])
        c["geometry"]["operation_scroll"]=380
        c["wheel"]=dict(type="wheel",trusted=True,owner="workspace",offset_before=0,offset_after=380,page_before=0,page_after=0)
        self.assertTrue(evaluate(c,g)["passed"])
        c["wheel"]["trusted"]=False
        self.assertFalse(evaluate(c,g)["passed"])
    def test_visible_disallows_reposition(self):
        g,c=fixture(); c["geometry"]["operation_scroll"]=1
        self.assertFalse(evaluate(c,g)["passed"])
    def test_requires_full_matrix_no_duplicates(self):
        g,c=fixture(); data={"gates":[g],"cases":[c]}
        self.assertEqual(len(run(data)["missing"]),11)
        data["cases"].append(copy.deepcopy(c))
        with self.assertRaises(ValueError):run(data)
    def test_post_clip_not_visible(self):
        g,c=fixture();c["final_clip"]=dict(left=0,top=0,right=320,bottom=125)
        self.assertFalse(evaluate(c,g)["passed"])

if __name__=="__main__":unittest.main()
