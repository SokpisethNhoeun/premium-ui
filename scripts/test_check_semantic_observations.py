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
    def test_workspace_main(self):
        expected={"path":"/register","heading_name":"Register"}
        actual=dict(expected,dom_main_count=1,exposed_main_count=1,visible_h1_count=1,heading_in_main=True,nested_main=False)
        self.assertTrue(self.check("workspace-main",expected,actual))
        for patch in ({"dom_main_count":2},{"exposed_main_count":0},{"visible_h1_count":2},{"path":"/different"},{"heading_name":"Other"},{"heading_name":None},{"heading_in_main":False},{"nested_main":True}):
            self.assertFalse(self.check("workspace-main",expected,dict(actual,**patch)))
    def test_workspace_main_hash_route_identity(self):
        expected={"path":"/#/register","heading_name":"Register"}
        actual=dict(expected,dom_main_count=1,exposed_main_count=1,visible_h1_count=1,heading_in_main=True,nested_main=False)
        self.assertTrue(self.check("workspace-main",expected,actual))
        self.assertFalse(self.check("workspace-main",expected,dict(actual,path="/")))
    def test_workspace_main_rejects_missing_or_wrong_types(self):
        expected={"path":"/register","heading_name":"Register"}
        actual=dict(expected,dom_main_count=1,exposed_main_count=1,visible_h1_count=1,heading_in_main=True,nested_main=False)
        for patch in ({"dom_main_count":True},{"nested_main":0}):
            with self.assertRaises(ValueError):self.check("workspace-main",expected,dict(actual,**patch))
        actual.pop("heading_in_main")
        with self.assertRaises(KeyError):self.check("workspace-main",expected,actual)
    def test_clean_editor_reopen(self):
        expected={"record_id":"date-window","confirmed_fields":{"name":"New","range":{"start":"2027-01-30","end":"2027-02-05"}}}
        authority=dict(expected["confirmed_fields"],other="stable")
        actual=dict(record_id="date-window",ready=True,authority_before=authority,authority_after=dict(authority),visible_fields=dict(expected["confirmed_fields"]),event_count_before=1,event_count_after=1)
        self.assertTrue(self.check("clean-editor-reopen",expected,actual))
        for patch in ({"record_id":"OTHER"},{"record_id":"DATE-WINDOW"},{"ready":False},{"visible_fields":dict(expected["confirmed_fields"],name="Old seed")},{"authority_after":dict(authority,other="overwritten")},{"event_count_after":2}):
            self.assertFalse(self.check("clean-editor-reopen",expected,dict(actual,**patch)))
    def test_clean_editor_reopen_incomplete(self):
        e={"record_id":"A","confirmed_fields":{"name":"New"}}
        a=dict(record_id="A",ready=True,authority_before={"name":"New"},authority_after={"name":"New"},visible_fields={"name":"New"},event_count_before=1,event_count_after=1)
        for patch in ({"ready":1},{"event_count_before":True},{"visible_fields":{"wrong":"New"}},{"authority_after":{"other":"New"}}):
            with self.assertRaises(ValueError):self.check("clean-editor-reopen",e,dict(a,**patch))
    def test_target(self):
        self.assertTrue(self.check("target-message",{"target":"North Gallery","operation":"Retry"},{"message":"Retry North Gallery"}))
        self.assertFalse(self.check("target-message",{"target":"North Gallery","operation":"Retry"},{"message":"Retry same change"}))
    def test_confirmation_intent_rejects_generic_change(self):
        expected=dict(target="FX-101", operation="Record decision", consequence="mark as scheduled")
        actual=dict(title="Confirm change · FX-101", body="Apply this change to the selected fixture in the local session?", action="Confirm change", visible=True)
        self.assertFalse(self.check("confirmation-intent",expected,actual))
        good=dict(title="Record decision · FX-101",body="This will mark as scheduled in the local session.",action="Record decision",visible=True)
        self.assertTrue(self.check("confirmation-intent",expected,good))
        for wrong in (dict(good,title="Record decision · FX-102"),dict(good,body="Apply this change?"),dict(good,visible=False)):
            self.assertFalse(self.check("confirmation-intent",expected,wrong))
    def test_confirmation_intent_requires_explicit_observation(self):
        expected=dict(target="A",operation="Approve",consequence="record approval")
        with self.assertRaises(KeyError):
            self.check("confirmation-intent",expected,dict(title="Approve A",body="Record approval",action="Approve"))
        with self.assertRaises(ValueError):
            self.check("confirmation-intent",expected,dict(title="Approve A",body="Record approval",action="Approve",visible=1))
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


    def test_review_invalidation_requires_affected_evidence_and_blocked_clearance(self):
        expected=dict(target="North/PR-1048",field="amount",old_value=4850,new_value=5500,
                      affected=["Budget"],retained=["Purpose"])
        before=dict(target="North/PR-1048",confirmed={"amount":4850},checks={"Budget":True,"Purpose":True})
        after=dict(target="North/PR-1048",confirmed={"amount":5500},checks={"Budget":False,"Purpose":True},clearance_enabled=False)
        self.assertTrue(self.check("review-invalidation",expected,{"before":before,"after":after}))
        for wrong in (dict(after,checks={"Budget":True,"Purpose":True}),
                      dict(after,clearance_enabled=True),dict(after,checks={"Budget":False,"Purpose":False}),
                      dict(after,target="South/PR-1048"),dict(after,confirmed={"amount":4850})):
            self.assertFalse(self.check("review-invalidation",expected,{"before":before,"after":wrong}))
    def test_review_invalidation_rejects_partial_or_ambiguous_observation(self):
        want=dict(target="A",field="x",old_value=1,new_value=2,affected=["Evidence"],retained=[])
        before=dict(target="A",confirmed={"x":1},checks={"Evidence":True})
        after=dict(target="A",confirmed={"x":2},checks={"Evidence":False},clearance_enabled=False)
        with self.assertRaises(ValueError):
            self.check("review-invalidation",dict(want,retained=[" Evidence "]),{"before":before,"after":after})
        with self.assertRaises(ValueError):
            self.check("review-invalidation",want,{"before":before,"after":dict(after,checks={})})
        with self.assertRaises(ValueError):
            self.check("review-invalidation",want,{"before":before,"after":dict(after,clearance_enabled=0)})

    def test_scope_identity_rejects_hidden_mismatched_or_lost_draft(self):
        expected=dict(scope="Northstar Guides", role="combobox", name="Collection", draft="North draft")
        actual=dict(selected_scope="Northstar Guides",heading_scope="Northstar Guides",record_scope="Northstar Guides",
                    role="combobox",name="Collection",exposed=True,visible=True,draft="North draft")
        self.assertTrue(self.check("scope-identity",expected,actual))
        for wrong in (dict(actual,visible=False),dict(actual,exposed=False,role=None,name=None,selected_scope=None),
                      dict(actual,selected_scope="Studio Handbook"),dict(actual,record_scope="Studio Handbook"),
                      dict(actual,draft=""),dict(actual,name="Choose")):
            self.assertFalse(self.check("scope-identity",expected,wrong))
    def test_scope_identity_requires_explicit_observations(self):
        with self.assertRaises(KeyError):
            self.check("scope-identity",dict(scope="A",role="combobox",name="Collection"),dict(exposed=False))

    def test_motion_feedback_requires_actual_transition_and_equivalent_reduced_state(self):
        want=dict(property="opacity",duration_min_ms=120,duration_max_ms=240,
                  normal_final_state="open",rapid_final_state="closed")
        got=dict(property="opacity",duration_ms=180,normal_transition_observed=True,normal_final_state="open",
                 rapid_final_state="closed",reduced_final_state="open",reduced_spatial_motion=False,reduced_feedback=True)
        self.assertTrue(self.check("motion-feedback",want,got))
        for wrong in (dict(got,normal_transition_observed=False),dict(got,property=None,duration_ms=0),
                      dict(got,duration_ms=800),dict(got,rapid_final_state="open"),dict(got,reduced_spatial_motion=True),
                      dict(got,reduced_feedback=False),dict(got,reduced_final_state="closed")):
            self.assertFalse(self.check("motion-feedback",want,wrong))
    def test_motion_feedback_requires_measured_duration(self):
        want=dict(property="opacity",duration_min_ms=100,duration_max_ms=240,normal_final_state="open",rapid_final_state="closed")
        got=dict(property="opacity",duration_ms=True,normal_transition_observed=True,normal_final_state="open",
                 rapid_final_state="closed",reduced_final_state="open",reduced_spatial_motion=False,reduced_feedback=True)
        with self.assertRaises(ValueError):
            self.check("motion-feedback",want,got)

    def test_overlay_hit_both_actions(self):
        expected={"actions":["Keep editing","Discard changes"]}
        observed={"hits":[{"action":n,"hit_action":n,"visible":True,"enabled":True} for n in expected["actions"]]}
        self.assertTrue(self.check("overlay-hit",expected,observed))
        observed["hits"][0]["hit_action"]="Review checklist"
        self.assertFalse(self.check("overlay-hit",expected,observed))

    def test_overlay_hit_missing_hidden_and_disabled(self):
        expected={"actions":["Keep editing","Discard changes"]}
        for field,value in (("visible",False),("enabled",False),("hit_action",None)):
            observed={"hits":[{"action":n,"hit_action":n,"visible":True,"enabled":True} for n in expected["actions"]]}
            observed["hits"][0][field]=value
            self.assertFalse(self.check("overlay-hit",expected,observed))
        self.assertFalse(self.check("overlay-hit",expected,{"hits":[]}))

    def test_overlay_hit_invalid_duplicate(self):
        hit={"action":"Keep editing","hit_action":"Keep editing","visible":True,"enabled":True}
        with self.assertRaises(ValueError):
            self.check("overlay-hit",{"actions":["Keep editing"]},{"hits":[hit,hit]})

    def test_clean_scope_editor_matches_actual_fields(self):
        expected={"scope":"South","record_id":"SR-104","confirmed":{"title":"South title"}}
        observed={"selected_scope":"South","confirmed_scope":"South","record_id":"SR-104","confirmed":{"title":"South title"},"draft":{"title":"South title"},"dirty":False,"event_delta":0}
        self.assertTrue(self.check("clean-scope-editor",expected,observed))
        for field,value in (("draft",{"title":"North title"}),("selected_scope","North"),("confirmed_scope","North"),("dirty",True),("event_delta",1),("record_id","Other")):
            self.assertFalse(self.check("clean-scope-editor",expected,dict(observed,**{field:value})))

    def test_clean_scope_editor_rejects_incomplete_or_bool_count(self):
        expected={"scope":"South","record_id":"SR-104","confirmed":{"title":"South title"}}
        observed={"selected_scope":"South","confirmed_scope":"South","record_id":"SR-104","confirmed":{"title":"South title"},"draft":{"title":"South title"},"dirty":False,"event_delta":False}
        with self.assertRaises(ValueError):
            self.check("clean-scope-editor",expected,observed)
        with self.assertRaises(ValueError):
            self.check("clean-scope-editor",expected,dict(observed,event_delta=0,draft={}))

    def test_named_role_explicit_missing_accessible_name(self):
        expected={"role":"dialog","name":"Discard unsaved changes?"}
        for value in (None,""," "):
            self.assertFalse(self.check("named-role",expected,{"role":"dialog","name":value,"exposed":True}))
        self.assertTrue(self.check("named-role",expected,{"role":"dialog","name":"Discard unsaved changes?","exposed":True}))
        with self.assertRaises(ValueError):
            self.check("named-role",expected,{"role":"dialog","name":9,"exposed":True})

    def test_durable_undo_path_requires_exact_target_after_route_and_expiry(self):
        expected={"target":"R-new"}
        observed={"cancelled_target":"R-new","context_changed":True,"toast_expired":True,"available_target":"R-new","visible":True,"enabled":True,"restored_target":"R-new","consumed":True,"unrelated_unchanged":True}
        self.assertTrue(self.check("durable-undo-path",expected,observed))
        for field,value in (("available_target",None),("restored_target","R-old"),("context_changed",False),("toast_expired",False),("consumed",False),("unrelated_unchanged",False)):
            self.assertFalse(self.check("durable-undo-path",expected,dict(observed,**{field:value})))
        with self.assertRaises(ValueError):
            self.check("durable-undo-path",expected,dict(observed,visible=1))

    def test_dependent_eligibility_requires_actual_picker_and_guard(self):
        expected={"target":"T-103","before_status":"Repair","after_status":"Ready"}
        observed={"target":"T-103","before_status":"Repair","after_status":"Ready","before_selectable":False,"after_selectable":True,"created_target":"T-103","conflict_rejected":True}
        self.assertTrue(self.check("dependent-eligibility",expected,observed))
        for field,value in (("after_selectable",False),("created_target",None),("created_target","T-101"),("conflict_rejected",False),("before_selectable",True)):
            self.assertFalse(self.check("dependent-eligibility",expected,dict(observed,**{field:value})))
        with self.assertRaises(ValueError):
            self.check("dependent-eligibility",expected,dict(observed,after_selectable="yes"))
