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
