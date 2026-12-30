import unittest
from check_semantic_observations import evaluate

class Observations(unittest.TestCase):
    def check(self, kind, expected, observed):
        return evaluate(dict(label="case",kind=kind,expected=expected,observed=observed))[1]
    def test_image_named(self):
        self.assertTrue(self.check("named-role",{"role":"img","name":"Blue hills"},{"role":"img","name":"Blue  hills","exposed":True}))
    def test_image_hidden(self):
        self.assertFalse(self.check("named-role",{"role":"img","name":"Blue hills"},{"role":"img","name":"Blue hills","exposed":False}))
    def test_switch_wrong_name(self):
        self.assertFalse(self.check("named-role",{"role":"switch","name":"Compact spacing"},{"role":"switch","name":"toggle","exposed":True}))
    def test_count(self):
        self.assertFalse(self.check("count",{"value":0},{"value":2}))
        self.assertTrue(self.check("count",{"value":2},{"value":2}))
        with self.assertRaises(ValueError):
            self.check("count",{"value":1},{"value":True})
    def test_target(self):
        self.assertTrue(self.check("target-message",{"target":"North Gallery","operation":"Retry"},{"message":"Retry North Gallery"}))
        self.assertFalse(self.check("target-message",{"target":"North Gallery","operation":"Retry"},{"message":"Retry same change"}))
    def test_focus(self):
        self.assertFalse(self.check("focus",{"name":"Retry"},{"name":"BODY","exposed":False}))
    def test_missing(self):
        with self.assertRaises(KeyError):
            self.check("named-role",{"role":"img","name":"Art"},{"role":"img","exposed":True})

    def test_draft_state_scoped_retry(self):
        state = dict(target="A", confirmed="accepted A", draft="new draft", marked_unsaved=True, retry_visible=False)
        self.assertTrue(self.check("draft-state", state, dict(state)))
        for key, value in (("target", "B"), ("confirmed", "old"), ("draft", "accepted A"), ("marked_unsaved", False), ("retry_visible", True)):
            self.assertFalse(self.check("draft-state", state, dict(state, **{key:value})))
    def test_draft_state_blank_and_exact(self):
        state = dict(target="A", confirmed="zero", draft="", marked_unsaved=True, retry_visible=True)
        self.assertTrue(self.check("draft-state", state, dict(state)))
        self.assertFalse(self.check("draft-state", state, dict(state, draft=" ")))
    def test_draft_state_missing_or_invalid_flags(self):
        state = dict(target="A", confirmed="a", draft="b", marked_unsaved=True, retry_visible=False)
        with self.assertRaises(ValueError):
            self.check("draft-state", state, dict(state, marked_unsaved=1))
        missing = dict(state)
        del missing["retry_visible"]
        with self.assertRaises(KeyError):
            self.check("draft-state", state, missing)

    def test_focus_path_order(self):
        want={"steps":[{"role":"button","name":"Menu"},{"role":"link","name":"Overview"}]}
        got={"steps":[dict(step,exposed=True,visible=True) for step in want["steps"]]}
        self.assertTrue(self.check("focus-path",want,got))
        self.assertFalse(self.check("focus-path",want,{"steps":list(reversed(got["steps"]))}))
        self.assertFalse(self.check("focus-path",want,{"steps":got["steps"][:1]}))
    def test_focus_path_offscreen_or_body(self):
        want={"steps":[{"role":"button","name":"Retry"}]}
        self.assertFalse(self.check("focus-path",want,{"steps":[{"role":"document","name":"BODY","exposed":False,"visible":False}]}))
        self.assertFalse(self.check("focus-path",want,{"steps":[{"role":"button","name":"Retry","exposed":True,"visible":False}]}))
        with self.assertRaises(KeyError):
            self.check("focus-path",want,{"steps":[{"role":"button","name":"Retry","exposed":True}]})

    def test_action_fields_status_only(self):
        before={"title":"Original","reviewed":False,"version":1}
        expect={"changes":{"reviewed":True,"version":2}}
        after=dict(before,reviewed=True,version=2)
        self.assertTrue(self.check("action-fields",expect,{"before":before,"after":after}))
        self.assertFalse(self.check("action-fields",expect,{"before":before,"after":dict(after,title="Unsaved draft")}))
        self.assertFalse(self.check("action-fields",expect,{"before":before,"after":before}))
    def test_action_fields_independent_snapshot_and_exact_types(self):
        before={"value":0,"status":"open"}
        expect={"changes":{"status":"closed"}}
        self.assertFalse(self.check("action-fields",expect,{"before":before,"after":{"value":False,"status":"closed"}}))
        with self.assertRaises(ValueError):
            self.check("action-fields",expect,{"before":before,"after":{"status":"closed"}})

    def test_semantic_noop_record_and_events(self):
        record={"title":"Original","reviewed":True,"revision":2}
        expected={"event_delta":0}
        actual={"before":record,"after":dict(record),"events_before":4,"events_after":4}
        self.assertTrue(self.check("no-op",expected,actual))
        self.assertFalse(self.check("no-op",expected,dict(actual,events_after=5)))
        self.assertFalse(self.check("no-op",expected,dict(actual,after=dict(record,reviewed=False))))
        self.assertFalse(self.check("no-op",expected,dict(actual,after=dict(record,revision=3))))
    def test_semantic_noop_requires_actual_observations(self):
        with self.assertRaises(KeyError):
            self.check("no-op",{"event_delta":0},{"before":{"x":1},"after":{"x":1},"events_before":0})
        with self.assertRaises(ValueError):
            self.check("no-op",{"event_delta":0},{"before":{"x":1},"after":{"x":1},"events_before":False,"events_after":0})
