import copy,itertools,unittest
from check_direct_dependent_refusal import evaluate,matrix
def sample(w=320,t="light",m="normal"):
    def geometry(name,y):
        return {"rect":{"left":20,"top":y,"right":120,"bottom":y+40},"hits":[{"point":n,"x":20+100*u,"y":y+40*v,"target":name} for n,u,v in [("center",.5,.5),("left",.15,.5),("right",.85,.5),("top",.5,.15),("bottom",.5,.85)]]}
    b={"records":{"A":{"units":0}},"events":[{"kind":"save","id":"A","token":"T"}]}
    a=copy.deepcopy(b);a["records"]["A"]["units"]=1;a["events"].append({"kind":"use","id":"A","token":"U"})
    native=[{"type":typ,"trusted":True,"target":name,"token":"T","ms":ms+i,"x":70,"y":y+20} for name,ms,y in [("Log",10,240),("Undo",35,410)] for i,typ in enumerate(("pointerdown","pointerup","click"))]
    return {"label":f"{w}-{t}-{m}","viewport":{"width":w,"height":520},"theme":t,"mode":m,"expected":{"token":"T","record":"A","command":"Log","undo":"Undo","source_kind":"save","dependent_kind":"use","kind_key":"kind","record_key":"id","refusal_prefix":"Cannot","change":{"kind":"record-field","field":"units","before":0,"after":1}},"native":native,"command":geometry("Log",240),"undo":geometry("Undo",410),"wheel":{"trusted":True,"inside_local":True,"delta":140,"before_local":0,"after_local":130,"before_doc":0,"after_doc":0},"accepted_at":20,"before":b,"accepted":a,"after":copy.deepcopy(a),"same_receipt":True,"wait_or_retry":False,"status":{"text":"Cannot undo","visible_hit":True,"rect":{"left":20,"top":80,"right":210,"bottom":102}},"errors":[]}
class DirectRefusal(unittest.TestCase):
    def test_matrix(self):
        a=[sample(*x) for x in itertools.product((320,360,1280),("light","dark"),("normal","reduced"))]
        self.assertTrue(matrix(a)["pass"]);self.assertFalse(matrix(a[:-1])["pass"])
    def test_center_only_miss_fails(self):
        x=sample();x["command"]["hits"][-1]["target"]="receipt";self.assertFalse(evaluate(x)["pass"])
    def test_no_page_scroll_and_actual_wheel(self):
        x=sample();x["wheel"]["after_doc"]=30;self.assertFalse(evaluate(x)["pass"])
        x=sample();x["wheel"]["inside_local"]=False;self.assertFalse(evaluate(x)["pass"])
    def test_accept_response_bound_and_no_write(self):
        x=sample();x["native"][3]["ms"]=160;x["native"][4]["ms"]=161;x["native"][5]["ms"]=162;self.assertFalse(evaluate(x)["pass"])
        x=sample();x["after"]["records"]["A"]["units"]=2;self.assertFalse(evaluate(x)["pass"])
    def test_source_token_and_accepted_field(self):
        x=sample();x["native"][3]["token"]="other";self.assertFalse(evaluate(x)["pass"])
        x=sample();x["expected"]["change"]["after"]=2;self.assertFalse(evaluate(x)["pass"])
    def test_actual_token_flag_link(self):
        x=sample();x["before"]["tokens"]={"T":{"dependent":False}};x["accepted"]["tokens"]={"T":{"dependent":True}};x["accepted"]["events"][-1]["token"]="T";x["after"]=copy.deepcopy(x["accepted"]);x["expected"]["change"]={"kind":"token-flag","field":"dependent","before":False,"after":True};self.assertTrue(evaluate(x)["pass"])
