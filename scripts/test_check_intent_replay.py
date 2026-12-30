import unittest, copy
from check_intent_replay import evaluate

class IntentChecks(unittest.TestCase):
    def data(self):
        accepted={'status':200,'affected_records':{'scope/A':{'title':'updated'},'scope/B':{'title':'unchanged'}},'event_count':1}
        result={'status_codes_allowed_for_mismatch':[409,422],'accepted':accepted,'identical':copy.deepcopy(accepted),
                'before':{'affected_records':{'scope/A':{'title':'original'},'scope/B':{'title':'unchanged'}},'event_count':0},
                'initial_target':'scope/A','expected_initial_fields':{'title':'updated'},'expected_event_delta':1}
        for k in ('changed_payload','changed_target'):
            result[k]=copy.deepcopy(accepted);result[k]['status']=409
        return result
    def test_expected_results(self):
        self.assertTrue(all(p for _,p in evaluate(self.data())))
    def test_wrong_success_not_safe(self):
        d=self.data();d['changed_payload']['status']=200;d['changed_target']['status']=200
        self.assertEqual(evaluate(d),[('identical',True),('changed_payload',False),('changed_target',False)])
    def test_extra_event_even_on_rejection(self):
        d=self.data();d['changed_payload']['event_count']=2
        self.assertFalse(dict(evaluate(d))['changed_payload'])
    def test_changed_other_target_even_on_rejection(self):
        d=self.data();d['changed_target']['affected_records']['scope/B']['title']='wrong'
        self.assertFalse(dict(evaluate(d))['changed_target'])
    def test_missing_negative_observation(self):
        d=self.data();del d['changed_target']
        with self.assertRaises(KeyError): evaluate(d)
    def test_initial_wrong_target_or_event(self):
        for changes in ({'expected_initial_fields':{'title':'other'}},{'expected_event_delta':2}):
            d=self.data();d.update(changes)
            self.assertEqual(evaluate(d),[('original acceptance',False)])
        d=self.data();d['before']['affected_records']['scope/B']['title']='different'
        self.assertEqual(evaluate(d),[('original acceptance',False)])
    def test_json_type_mismatch(self):
        d=self.data();d['accepted']['affected_records']['scope/B']['flag']=1
        d['before']['affected_records']['scope/B']['flag']=True
        self.assertEqual(evaluate(d),[('original acceptance',False)])
    def test_missing_baseline(self):
        d=self.data();del d['before']
        with self.assertRaises(KeyError): evaluate(d)
    def test_invalid_target_count_and_bool(self):
        d=self.data();d['identical']['affected_records'].pop('scope/B')
        with self.assertRaises(ValueError): evaluate(d)
        d=self.data();d['identical']['event_count']=True
        with self.assertRaises(ValueError): evaluate(d)
