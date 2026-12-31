#!/usr/bin/env python3
"""Check explicit rendered observations, not source markup or an accessibility audit.

JSON list of cases with label, kind, expected and observed objects.
named-role: expected {role,name}; observed {role,name,exposed:true}
count: both {value: nonnegative integer}
workspace-main: expected {path,heading_name}; observed {path,dom_main_count,exposed_main_count,visible_h1_count,heading_name,heading_in_main,nested_main}; path is pathname or pathname+actual hash for a hash-routed workspace; settled single-document workspace must expose exactly one main and one visible named H1, not an arbitrary expected count
target-message: expected {target,operation}; observed {message}
confirmation-intent: expected {target,operation,consequence}; observed {title,body,action,visible}; actual topmost confirmation identifies the target, specific operation and consequence
focus: both {name}, observed {exposed:true}
focus-path: both {steps:[{role,name}]}, observed each {exposed,visible} booleans
draft-state: both {target,confirmed,draft,marked_unsaved,retry_visible}; exact values and explicit visible states
action-fields: expected {changes:{field:value}}, observed {before:{field:value},after:{field:value}}; exact field delta, event count separate
no-op: expected {event_delta:0}, observed {before,after,events_before,events_after}; confirmed fields unchanged and zero business events
review-invalidation: expected {target,field,old_value,new_value,affected:[names],retained:[names]}; observed {before:{target,confirmed,checks},after:{target,confirmed,checks,clearance_enabled}}; check changed field, stale evidence and rendered eligibility
scope-identity: expected {scope,role,name[,draft]}; observed {selected_scope,heading_scope,record_scope,role,name,exposed,visible[,draft]}; required visible scope control and consistent confirmed context
motion-feedback: expected {property,duration_min_ms,duration_max_ms,normal_final_state,rapid_final_state}; observed {property,duration_ms,normal_transition_observed,normal_final_state,rapid_final_state,reduced_final_state,reduced_spatial_motion,reduced_feedback}; actual visual transition, latest intent, reduced-mode outcome
overlay-hit: expected {actions:[names]}, observed {hits:[{action,hit_action,visible,enabled}]}; actual center-point hit must resolve to the intended enabled action (including descendants), not an underlying layer.
clean-scope-editor: expected {scope,record_id,confirmed:{field:value}}; observed {selected_scope,confirmed_scope,record_id,confirmed,draft,dirty,event_delta}; actual clean scope switch to independently known target values, no mutation.
clean-editor-reopen: expected {record_id,confirmed_fields}; observed {record_id,ready,authority_before,authority_after,visible_fields,event_count_before,event_count_after}; same clean record reopened after actual loaded authority, exact visible values and no business mutation. A dirty-draft conflict is a separate gate.
durable-undo-path: expected {target}; observed {cancelled_target,context_changed,toast_expired,available_target,visible,enabled,restored_target,consumed,unrelated_unchanged}; restore the exact newly cancelled target after actual navigation+toast expiry.
dependent-eligibility: expected {target,before_status,after_status}; observed {target,before_status,after_status,before_selectable,after_selectable,created_target,conflict_rejected}; explicit state transition must propagate to actual option and mutation guard.
Supply evidence from actual browser state; absent evidence is not a pass.
"""
import argparse
import json
import math
import sys

def norm(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("expected nonempty string")
    return " ".join(value.split()).casefold()

def evaluate(case):
    label = norm(case["label"])
    kind = case["kind"]
    expected, observed = case["expected"], case["observed"]
    if kind == "named-role":
        want_role, want_name = norm(expected["role"]), norm(expected["name"])
        actual_role = norm(observed["role"])
        actual_name = observed["name"]
        if actual_name is not None and not isinstance(actual_name,str):
            raise ValueError("named-role observation name must be a string or explicit null")
        # An actually exposed but unnamed element is negative evidence, not a malformed record.
        ok = (observed.get("exposed") is True and want_role==actual_role and
              isinstance(actual_name,str) and bool(actual_name.strip()) and want_name==norm(actual_name))
    elif kind == "workspace-main":
        expected_path, actual_path = expected["path"], observed["path"]
        if not all(isinstance(p,str) and p.startswith("/") for p in (expected_path,actual_path)):
            raise ValueError("workspace-main requires actual and expected route path (including hash where applicable)")
        want = norm(expected["heading_name"])
        counts = [observed[k] for k in ("dom_main_count","exposed_main_count","visible_h1_count")]
        if any(type(n) is not int or n < 0 for n in counts):
            raise ValueError("workspace-main requires nonnegative integer counts")
        if any(type(observed[k]) is not bool for k in ("heading_in_main","nested_main")):
            raise ValueError("workspace-main requires explicit actual containment flags")
        actual = observed["heading_name"]
        if actual is not None and not isinstance(actual,str):
            raise ValueError("heading_name must be an actual string or null")
        ok = (expected_path == actual_path and counts == [1,1,1] and
              isinstance(actual,str) and bool(actual.strip()) and norm(actual)==want and
              observed["heading_in_main"] and not observed["nested_main"])
    elif kind == "count":
        a, b = expected["value"], observed["value"]
        if type(a) is not int or type(b) is not int or min(a, b) < 0:
            raise ValueError("count requires nonnegative integers")
        ok = a == b
    elif kind == "target-message":
        message = norm(observed["message"])
        ok = norm(expected["target"]) in message and norm(expected["operation"]) in message
    elif kind == "confirmation-intent":
        target, operation, consequence = (norm(expected[k]) for k in ("target", "operation", "consequence"))
        title, body, action = (norm(observed[k]) for k in ("title", "body", "action"))
        if type(observed["visible"]) is not bool:
            raise ValueError("confirmation-intent requires explicit visible evidence")
        # The operation must be recognizable in the title or confirming action,
        # not merely inferred from the preceding click or generic body copy.
        ok = (observed["visible"] and target in f"{title} {body}"
              and (operation in title or operation in action)
              and consequence in body)
    elif kind == "draft-state":
        keys = ("target", "confirmed", "draft", "marked_unsaved", "retry_visible")
        for obj in (expected, observed):
            norm(obj["target"])
            if any(not isinstance(obj[key], str) for key in ("confirmed", "draft")):
                raise ValueError("draft-state values must be strings")
            if any(type(obj[key]) is not bool for key in ("marked_unsaved", "retry_visible")):
                raise ValueError("draft-state visibility flags must be booleans")
        ok = all(expected[key] == observed[key] for key in keys)
    elif kind == "action-fields":
        changes, before, after = expected["changes"], observed["before"], observed["after"]
        if not all(isinstance(x, dict) and x for x in (changes, before, after)):
            raise ValueError("action-fields requires nonempty field maps")
        if not set(changes) <= set(before) or set(before) != set(after):
            raise ValueError("action-fields requires matching independent before/after field keys")
        enc = lambda x: json.dumps(x,sort_keys=True,separators=(",",":"))
        expected_after = dict(before, **changes)
        ok = enc(expected_after) == enc(after) and any(enc(before[k]) != enc(v) for k,v in changes.items())
    elif kind == "no-op":
        delta = expected["event_delta"]
        before, after = observed["before"], observed["after"]
        eb, ea = observed["events_before"], observed["events_after"]
        if type(delta) is not int or delta != 0 or any(type(n) is not int or n < 0 for n in (eb, ea)):
            raise ValueError("no-op requires zero expected business event delta and actual nonnegative integer event counts")
        if not isinstance(before, dict) or not before or not isinstance(after, dict) or not after:
            raise ValueError("no-op requires independent nonempty confirmed record snapshots")
        enc = lambda x: json.dumps(x,sort_keys=True,separators=(",",":"))
        ok = enc(before) == enc(after) and ea == eb
    elif kind == "review-invalidation":
        target, field = expected["target"], expected["field"]
        norm(target)
        norm(field)
        affected, retained = expected["affected"], expected["retained"]
        if not isinstance(affected, list) or not affected or not isinstance(retained, list):
            raise ValueError("review-invalidation requires declared affected and retained criteria")
        names = affected + retained
        if len({norm(n) for n in names}) != len(names):
            raise ValueError("review-invalidation requires distinct criteria")
        before, after = observed["before"], observed["after"]
        enc = lambda x: json.dumps(x,sort_keys=True,separators=(",",":"))
        if enc(expected["old_value"]) == enc(expected["new_value"]):
            raise ValueError("review-invalidation requires a genuinely changed field")
        for obj in (before, after):
            norm(obj["target"])
            if not isinstance(obj["confirmed"], dict) or field not in obj["confirmed"]:
                raise ValueError("review-invalidation requires exact confirmed field observations")
            flags = obj["checks"]
            if not isinstance(flags, dict) or set(flags) != set(names) or any(type(v) is not bool for v in flags.values()):
                raise ValueError("review-invalidation requires explicit boolean evidence for all declared criteria")
        if type(after["clearance_enabled"]) is not bool:
            raise ValueError("review-invalidation requires actual clearance eligibility")
        ok = (before["target"] == after["target"] == target
              and enc(before["confirmed"][field]) == enc(expected["old_value"])
              and enc(after["confirmed"][field]) == enc(expected["new_value"])
              and all(before["checks"][n] and not after["checks"][n] for n in affected)
              and all(before["checks"][n] == after["checks"][n] for n in retained)
              and not after["clearance_enabled"])
    elif kind == "scope-identity":
        scope, role, name = (norm(expected[k]) for k in ("scope", "role", "name"))
        if any(type(observed[k]) is not bool for k in ("exposed", "visible")):
            raise ValueError("scope-identity requires actual exposure and visibility")
        # A hidden or absent control must be a failure, not rejected as malformed
        # simply because its observable selected name and role do not exist.
        selected_fields=("selected_scope","role","name")
        for k in selected_fields:
            if observed[k] is not None:
                norm(observed[k])
        header, record = (norm(observed[k]) for k in ("heading_scope", "record_scope"))
        draft_ok = True
        if "draft" in expected:
            if not isinstance(expected["draft"],str) or not isinstance(observed["draft"],str):
                raise ValueError("scope-identity draft must be the exact observed string")
            draft_ok = expected["draft"] == observed["draft"]
        ok = (observed["exposed"] and observed["visible"] and
              all(observed[k] is not None for k in selected_fields) and
              norm(observed["selected_scope"]) == header == record == scope and
              norm(observed["role"]) == role and norm(observed["name"]) == name and draft_ok)
    elif kind == "motion-feedback":
        def ms(v):
            if isinstance(v,bool) or not isinstance(v,(int,float)):
                raise ValueError("motion-feedback duration must be finite nonnegative milliseconds")
            try:
                finite = math.isfinite(v)
            except OverflowError:
                finite = False
            if not finite or v < 0:
                raise ValueError("motion-feedback duration must be finite nonnegative milliseconds")
            return v
        lo,hi,actual = (ms(expected["duration_min_ms"]),ms(expected["duration_max_ms"]),ms(observed["duration_ms"]))
        if not 0 < lo <= hi:
            raise ValueError("motion-feedback must declare a positive normal motion interval")
        flags=("normal_transition_observed","reduced_spatial_motion","reduced_feedback")
        if any(type(observed[k]) is not bool for k in flags):
            raise ValueError("motion-feedback requires explicit observed booleans")
        prop = norm(expected["property"])
        rendered_prop = observed["property"]
        if rendered_prop is not None:
            norm(rendered_prop)
        want,rapid = norm(expected["normal_final_state"]), norm(expected["rapid_final_state"])
        got,gotrapid,gotreduced = (norm(observed[k]) for k in ("normal_final_state","rapid_final_state","reduced_final_state"))
        ok = (observed["normal_transition_observed"] and rendered_prop is not None and norm(rendered_prop)==prop
              and lo <= actual <= hi and got==want and gotrapid==rapid and gotreduced==want
              and not observed["reduced_spatial_motion"] and observed["reduced_feedback"])
    elif kind == "clean-editor-reopen":
        target = expected["record_id"]; norm(target); norm(observed["record_id"])
        fields = expected["confirmed_fields"]
        before,after,visible=(observed[k] for k in ("authority_before","authority_after","visible_fields"))
        if any(not isinstance(v,dict) or not v for v in (fields,before,after,visible)):
            raise ValueError("clean-editor-reopen requires nonempty independently observed field maps")
        if set(fields)!=set(visible) or not set(fields)<=set(before) or set(before)!=set(after):
            raise ValueError("clean-editor-reopen requires matching declared visible field keys and complete authority keys")
        eb,ea=observed["event_count_before"],observed["event_count_after"]
        if any(type(n) is not int or n<0 for n in (eb,ea)) or type(observed["ready"]) is not bool:
            raise ValueError("clean-editor-reopen requires actual ready flag and nonnegative event counts")
        enc=lambda x:json.dumps(x,sort_keys=True,separators=(",",":"))
        ok=(target==observed["record_id"] and observed["ready"]
            and enc({k:before[k] for k in fields})==enc(fields)
            and enc(visible)==enc(fields) and enc(before)==enc(after) and eb==ea)
    elif kind == "clean-scope-editor":
        scope, record = norm(expected["scope"]), norm(expected["record_id"])
        fields, confirmed, draft = expected["confirmed"], observed["confirmed"], observed["draft"]
        if not all(isinstance(v,dict) and v for v in (fields,confirmed,draft)) or not set(fields)==set(confirmed)==set(draft):
            raise ValueError("clean-scope-editor requires matching nonempty known and actual field maps")
        delta = observed["event_delta"]
        if type(observed["dirty"]) is not bool or type(delta) is not int or delta < 0:
            raise ValueError("clean-scope-editor requires actual dirty state and event delta")
        enc = lambda x: json.dumps(x,sort_keys=True,separators=(",",":"))
        ok = (scope==norm(observed["selected_scope"])==norm(observed["confirmed_scope"])
              and record==norm(observed["record_id"]) and enc(fields)==enc(confirmed)==enc(draft)
              and not observed["dirty"] and delta==0)
    elif kind == "overlay-hit":
        wanted, hits = expected["actions"], observed["hits"]
        if not isinstance(wanted,list) or not wanted or not isinstance(hits,list):
            raise ValueError("overlay-hit requires declared action names and actual observations")
        names = [norm(x) for x in wanted]
        if len(set(names)) != len(names):
            raise ValueError("overlay-hit requires unique declared actions")
        actual = {}
        for item in hits:
            action = norm(item["action"])
            if action in actual or any(type(item[k]) is not bool for k in ("visible","enabled")):
                raise ValueError("overlay-hit requires unique actual actions and explicit visibility/enabled flags")
            hit = item["hit_action"]
            actual[action] = item["visible"] and item["enabled"] and hit is not None and norm(hit) == action
        ok = set(names) == set(actual) and all(actual.values())
    elif kind == "durable-undo-path":
        target = norm(expected["target"])
        flags = ("context_changed", "toast_expired", "visible", "enabled", "consumed", "unrelated_unchanged")
        if any(type(observed[k]) is not bool for k in flags):
            raise ValueError("durable-undo-path requires explicit boolean evidence")
        ids = [observed[k] for k in ("cancelled_target", "available_target", "restored_target")]
        if any(x is not None and not isinstance(x, str) for x in ids):
            raise ValueError("recovery target requires an explicit string or null")
        ok = (all(observed[k] for k in flags) and
              all(isinstance(x, str) and bool(x.strip()) and norm(x)==target for x in ids))
    elif kind == "dependent-eligibility":
        target = norm(expected["target"])
        flags = ("before_selectable", "after_selectable", "conflict_rejected")
        if any(type(observed[k]) is not bool for k in flags):
            raise ValueError("dependent-eligibility requires explicit boolean evidence")
        created = observed["created_target"]
        if created is not None and not isinstance(created, str):
            raise ValueError("created target must be a string or explicit null")
        ok = (norm(observed["target"])==target and
              norm(observed["before_status"])==norm(expected["before_status"]) and
              norm(observed["after_status"])==norm(expected["after_status"]) and
              not observed["before_selectable"] and observed["after_selectable"] and observed["conflict_rejected"] and
              isinstance(created,str) and bool(created.strip()) and norm(created)==target)
    elif kind == "focus-path":
        want, got = expected["steps"], observed["steps"]
        if not isinstance(want, list) or not want or not isinstance(got, list) or not got:
            raise ValueError("focus-path requires nonempty expected and observed sequences")
        wanted = [(norm(e["role"]), norm(e["name"])) for e in want]
        actual = []
        visible = True
        for e in got:
            if type(e["exposed"]) is not bool or type(e["visible"]) is not bool:
                raise ValueError("focus-path requires explicit observed visibility flags")
            visible = visible and e["exposed"] and e["visible"]
            actual.append((norm(e["role"]), norm(e["name"])))
        ok = visible and wanted == actual
    elif kind == "focus":
        ok = observed.get("exposed") is True and norm(expected["name"]) == norm(observed["name"])
    else:
        raise ValueError(f"unsupported kind: {kind}")
    return case["label"], ok

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", help="JSON file or - for stdin")
    args = p.parse_args()
    try:
        if args.input == "-":
            cases = json.load(sys.stdin)
        else:
            with open(args.input, encoding="utf-8") as f:
                cases = json.load(f)
        if not isinstance(cases, list) or not cases:
            raise ValueError("provide a nonempty case array")
        results = [evaluate(c) for c in cases]
        if len({norm(label) for label, _ in results}) != len(results):
            raise ValueError("duplicate case labels")
    except (ValueError, TypeError, KeyError, AttributeError, OSError) as exc:
        print(f"Invalid or incomplete observation: {exc}", file=sys.stderr)
        return 2
    for label, ok in results:
        print(f"{'PASS' if ok else 'FAIL'} {label}")
    print(f"{sum(ok for _, ok in results)}/{len(results)} supplied observations pass; not comprehensive browser or accessibility coverage.")
    return 0 if all(ok for _, ok in results) else 1

if __name__ == "__main__":
    sys.exit(main())
