import unittest,copy
from check_owner_handoff import evaluate

def case():
    return {'label':'owner → hold','kind':'select_to_mutation','viewport':{'width':320,'height':520},'mode':'normal','theme':'light','phase':'immediate','trigger_time_ms':100,'events':[{'type':k,'time_ms':t,'target':'Hold','intended_hit':True,'body_pointer_events':'auto'} for k,t in zip(('pointerdown','pointerup','click'),(106,109,109))],'auto_wait':False,'scripted_delay':False,'scripted_scroll':False,'pre_event':{'actual_owner':'Mira','expected_owner':'Mira','overlay_closed':True,'active_feedback':False},'after':{'expected_outcome':'Held','actual_outcome':'Held'},'before_count':0,'after_count':1,'expected_token':'operation-1','actual_token':'operation-1'}
class HandoffTests(unittest.TestCase):
    def test_select(self): self.assertTrue(evaluate(case())['pass'])
    def test_pointer_lock(self):
        c=case();c['events'][0].update(intended_hit=False,target='HTML',body_pointer_events='none');self.assertFalse(evaluate(c)['pass'])
    def test_stale_authority(self):
        c=case();c['after_count']=0;c['actual_token']='';self.assertFalse(evaluate(c)['pass'])
    def test_wait_is_not_proof(self):
        c=case();c['auto_wait']=True
        with self.assertRaises(ValueError):evaluate(c)
    def test_slow_handoff_inconclusive(self):
        c=case();c['trigger_time_ms']=0
        with self.assertRaises(ValueError):evaluate(c)
    def test_no_fake_click(self):
        c=case();c['events'].pop()
        with self.assertRaises(ValueError):evaluate(c)
    def test_route_guard(self):
        c=case();c.update(kind='feedback_to_route',phase='expanded',expected_url='/detail',actual_url='/detail',expected_guard='next',actual_guard='next',before_count=1,after_count=1);c['pre_event']['active_feedback']=True;self.assertTrue(evaluate(c)['pass']);c['actual_guard']='';self.assertFalse(evaluate(c)['pass'])
    def test_route_accidental_undo(self):
        c=case();c.update(kind='feedback_to_route',phase='expanded',expected_url='/detail',actual_url='/detail',expected_guard='next',actual_guard='next',before_count=1,after_count=2,actual_token='');c['pre_event']['active_feedback']=True;self.assertFalse(evaluate(c)['pass'])
    def test_no_toast_in_expanded_case(self):
        c=case();c.update(kind='feedback_to_route',phase='expanded')
        with self.assertRaises(ValueError):evaluate(c)
if __name__=='__main__':unittest.main()


class MatrixCoverageTests(unittest.TestCase):
    def complete(self):
        from itertools import product
        out=[]
        for w,t,m,(k,p) in product((320,360,1280),("light","dark"),("normal","reduced"),(("select_to_mutation","immediate"),("feedback_to_route","immediate"),("feedback_to_route","expanded"))):
            c=case();c.update(label=f"{w}/{t}/{m}/{k}/{p}",viewport={"width":w,"height":520},theme=t,mode=m,kind=k,phase=p)
            if k=="feedback_to_route":
                c.update(before_count=1,after_count=1,expected_url="/detail",actual_url="/detail",expected_guard="next",actual_guard="next")
                c["pre_event"]["active_feedback"]=p=="expanded"
            out.append(c)
        return out
    def verify(self,cases):
        from check_owner_handoff import workspace_matrix
        return workspace_matrix(cases,[evaluate(c) for c in cases])
    def test_full_matrix(self):self.assertTrue(self.verify(self.complete())["pass"])
    def test_missing_expanded(self):
        r=self.verify(self.complete()[:-1]);self.assertFalse(r['pass']);self.assertEqual(r['qualified'],35)
    def test_duplicate_attempt_not_coverage(self):
        x=self.complete();self.assertFalse(self.verify(x+[x[0]])['pass'])
    def test_valid_replay_qualifies_without_erasing_failure(self):
        x=self.complete();bad=copy.deepcopy(x[0]);bad['label']+=' initial';bad['events'][0]['intended_hit']=False
        r=self.verify([bad]+x);self.assertTrue(r['pass']);self.assertEqual(r['qualified'],36)


class DestinationCoverageTests(unittest.TestCase):
    def make(self, w=320,t='light',m='normal'):
        c=case();c.update(label=f'{w}/{t}/{m}',kind='feedback_to_destination_mutation',phase='expanded',viewport={'width':w,'height':520},theme=t,mode=m,destination_gate='Quality/Approve',source_url='/intake',expected_url='/quality',actual_url='/quality',same_receipt=True,before_events=['stage:x'],after_events=['stage:x','approval:x'],expected_event='approval:x',before_count=1,after_count=2,expected_token='x',actual_token='x');c['pre_event']['active_feedback']=True
        for e in c['events']:e['trusted']=True
        return c
    def test_valid_and_wrong_inverse(self):
        c=self.make();self.assertTrue(evaluate(c)['pass']);c['after_events']=['stage:x','undo:x'];self.assertFalse(evaluate(c)['pass'])
    def test_route_receipt_and_rescue(self):
        c=self.make();c['same_receipt']=False;self.assertFalse(evaluate(c)['pass']);c=self.make();c['actual_url']='/intake';self.assertFalse(evaluate(c)['pass']);c=self.make();c['scripted_scroll']=True
        with self.assertRaises(ValueError):evaluate(c)
        c=self.make();c['events'][0]['trusted']=False
        with self.assertRaises(ValueError):evaluate(c)
    def test_matrix_distinct_per_destination(self):
        from itertools import product
        from check_owner_handoff import destination_matrix
        cases=[self.make(w,t,m) for w,t,m in product((320,360,1280),('light','dark'),('normal','reduced'))];rs=[evaluate(c) for c in cases];self.assertTrue(destination_matrix(cases,rs,expected_gates=['Quality/Approve'])['pass']);self.assertEqual(destination_matrix(cases[:-1],rs[:-1],expected_gates=['Quality/Approve'])['qualified'],11)
        self.assertFalse(destination_matrix(cases,rs,expected_gates=['Quality/Approve','Pickup/Confirm'])['pass'])
        extra=self.make();extra['destination_gate']='Pickup/Confirm';extra['label']='extra';self.assertFalse(destination_matrix(cases+[extra],rs+[evaluate(extra)],expected_gates=['Quality/Approve','Pickup/Confirm'])['pass'])
