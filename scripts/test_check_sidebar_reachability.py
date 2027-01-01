import unittest
from check_sidebar_reachability import valid_geom,native_pointer,keyboard
def fixture(name="/settings"):
    g={"rect":[0,100,100,140],"clip":[0,50,100,150],"whole":True,"hits":[{"point":p,"x":100*u,"y":100+40*v,"hit":True,"actual":name} for p,u,v in [("center",.5,.5),("left",.15,.5),("right",.85,.5),("top",.5,.15),("bottom",.5,.85)]]}
    e=[dict(type=k,trusted=True,target=name,x=50,y=120) for k in ("pointerdown","pointerup","click")]
    return g,e
class Reach(unittest.TestCase):
    def test_exact_geometry_and_native(self):
        g,e=fixture();self.assertTrue(valid_geom(g,"/settings"));self.assertTrue(native_pointer(e,g,"/settings"))
    def test_footer_interception_center_or_flank(self):
        g,e=fixture();g["hits"][4]["actual"]="Account";self.assertFalse(valid_geom(g,"/settings"))
    def test_partial_clip_rejected_despite_true_hit(self):
        g,e=fixture();g["clip"][-1]=115;self.assertFalse(valid_geom(g,"/settings"))
    def test_wrong_event_target_or_synthetic(self):
        g,e=fixture();e[0]["target"]="Account";self.assertFalse(native_pointer(e,g,"/settings"))
        g,e=fixture();e[1]["trusted"]=False;self.assertFalse(native_pointer(e,g,"/settings"))
    def test_natural_key_required(self):
        self.assertTrue(keyboard([dict(type="keydown",key="Enter",trusted=True)],"Enter"))
        self.assertFalse(keyboard([dict(type="keydown",key="Enter",trusted=False)],"Enter"))
