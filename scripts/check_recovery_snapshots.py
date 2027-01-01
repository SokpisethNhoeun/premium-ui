#!/usr/bin/env python3
"""Compare independent confirmed-record snapshots for a scoped reversible operation.

Supply a JSON list of cases, each with:
 label, target (record ID), initial_changes (field->new value),
 later_target (record ID), later_changes (field->new value),
 before, accepted, later_accepted, recovered, reloaded, each containing
 records (ID->complete declared business field map) and event_count.
 Optionally events_per_step (operation/later/recovery, positive integers; defaults 1).
 For an editable recovery surface, --require-noop requires a real unchanged
 resubmission after reload, with no_op_replayed snapshot and ordered events
 (unique string identities) on all six snapshots. Default full scope requires
 at least two independent records. --require-noop-outcome additionally checks
 trusted unchanged submission, actual visible accessible no-change acknowledgement
 newly shown after activation, submitted fields equal reloaded authority, and
 no captured page errors. Storage equality alone is insufficient. --allow-single-record permits an explicitly
 declared record_scope:'single' only for a limited one-record fixture, not the
 full unrelated-record gate.
 The later accepted fields must be disjoint from the initial operation on the
 same record (or another record); dependent/stale rejections are a separate gate.
 Capture pre/post values independently from the fixture authority, not inferred
 from receipts or reconstructed from expected values. Record all relevant
 business fields and unrelated records; separate revision/audit metadata from
 business values deliberately. This does not prove raw pointer hits, temporal
 route departure, actual Undo ownership, or production transactions.
"""
import argparse
import json
import sys

def exact(a,b):
    return json.dumps(a,sort_keys=True,separators=(",",":"),allow_nan=False)==json.dumps(b,sort_keys=True,separators=(",",":"),allow_nan=False)

def snapshot(value, single=False):
    rs=value["records"]; n=value["event_count"]
    if not isinstance(rs,dict) or len(rs)<(1 if single else 2) or (single and len(rs)!=1) or any(not isinstance(k,str) or not k or not isinstance(v,dict) or not v for k,v in rs.items()):
        raise ValueError("need exact single-record map" if single else "need full record maps of target and at least one unrelated record")
    if type(n) is not int or n<0:
        raise ValueError("event_count must be nonnegative integer")
    return rs,n

def patch(records,target,fields):
    if target not in records or not isinstance(fields,dict) or not fields or not set(fields)<=set(records[target]):
        raise ValueError("declared change needs existing record and nonempty subset of existing fields")
    if all(exact(records[target][k],v) for k,v in fields.items()):
        raise ValueError("declared change must actually change at least one field")
    out={k:dict(v) for k,v in records.items()};out[target].update(fields)
    return out

def evaluate_noop_observation(observation, reloaded_records):
    """Check reported actual no-op evidence; not a substitute for capturing real browser events."""
    if not isinstance(observation,dict):
        raise ValueError("actual no-op outcome observation required")
    action=observation["activation"]
    record_id=observation["record_id"]; fields=observation["fields"]
    ack=observation["acknowledgement"]; errors=observation["page_errors"]
    if not isinstance(action,dict) or not isinstance(ack,dict) or not isinstance(errors,list):
        raise ValueError("actual activation, acknowledgement and captured error list required")
    if not isinstance(fields,dict) or not fields or not isinstance(record_id,str) or record_id not in reloaded_records:
        raise ValueError("actual submitted fields and current record identity required")
    after, before, expected=ack["after"],ack["before"],ack["expected"]
    if not all(isinstance(x,str) for x in (after,before,expected)) or not expected.strip():
        raise ValueError("declare expected no-change acknowledgement, capture before and after text")
    actual=reloaded_records[record_id]
    return {
        "unchanged_actual_activation":action.get("trusted") is True and action.get("kind") in ("pointer","keyboard") and isinstance(action.get("target"),str) and bool(action["target"].strip()),
        "submitted_values_match_reloaded_authority":set(fields)<=set(actual) and all(exact(v,actual[k]) for k,v in fields.items()),
        "fresh_visible_accessible_noop_acknowledgement":ack.get("visible") is True and ack.get("role") in ("status","alert") and after==expected and before!=after,
        "no_uncaught_application_error":errors==[],
    }

def evaluate(case, allow_single_record=False, require_noop=False, require_noop_outcome=False, require_clean_workflow=False):
    require_noop=require_noop or require_noop_outcome
    label=case["label"]
    if not isinstance(label,str) or not label.strip():raise ValueError("case label required")
    scope=case.get("record_scope","full")
    if scope not in ("full","single") or (scope=="single" and not allow_single_record):
        raise ValueError("explicit single-record scope needs --allow-single-record; cannot satisfy full unrelated-record gate")
    single=scope=="single"
    target,later_target=case["target"],case["later_target"]
    if not all(isinstance(k,str) and k for k in (target,later_target)):raise ValueError("target IDs required")
    a,l=case["initial_changes"],case["later_changes"]
    if not all(isinstance(x,dict) and x for x in (a,l)):raise ValueError("declared change maps required")
    if target==later_target and set(a)&set(l):raise ValueError("later accepted edit must be unrelated; conflicting undo is a separate rejection test")
    delta=case.get("events_per_step",{"operation":1,"later":1,"recovery":1})
    if not isinstance(delta,dict) or set(delta)!={"operation","later","recovery"} or any(type(v) is not int or v<1 for v in delta.values()):raise ValueError("positive event delta per accepted operation required")
    b,be=snapshot(case["before"],single); accepted,ae=snapshot(case["accepted"],single); later,le=snapshot(case["later_accepted"],single); recovered,re=snapshot(case["recovered"],single); reloaded,rle=snapshot(case["reloaded"],single)
    expected_accepted=patch(b,target,a)
    expected_later=patch(expected_accepted,later_target,l)
    inverse={k:b[target][k] for k in a}
    expected_recovered=patch(expected_later,target,inverse)
    steps={
      "initial_acceptance":exact(accepted,expected_accepted) and ae==be+delta["operation"],
      "independent_later_acceptance":exact(later,expected_later) and le==ae+delta["later"],
      "exact_inverse_preserves_later":exact(recovered,expected_recovered) and re==le+delta["recovery"],
      "reload_persistence":exact(reloaded,recovered) and rle==re,
    }
    keys=["before","accepted","later_accepted","recovered","reloaded"]
    if require_noop and "no_op_replayed" not in case:
        raise ValueError("actual unchanged resubmission snapshot required")
    if "no_op_replayed" in case:
        replayed,ne=snapshot(case["no_op_replayed"],single)
        steps["unchanged_resubmit_no_write"]=exact(replayed,reloaded) and ne==rle
        keys.append("no_op_replayed")
    if require_noop or any("events" in case[k] for k in keys):
        histories=[]
        for k in keys:
            es=case[k].get("events")
            if not isinstance(es,list) or len(es)!=case[k]["event_count"] or not all(isinstance(v,str) and v for v in es) or len(set(es))!=len(es):
                raise ValueError("complete ordered unique event identities required for every snapshot")
            histories.append(es)
        increments=[delta["operation"],delta["later"],delta["recovery"],0]+([0] if len(keys)==6 else [])
        steps["append_only_event_identity"]=all(len(y)==len(x)+inc and y[:len(x)]==x for x,y,inc in zip(histories,histories[1:],increments))
    if require_clean_workflow or "workflow_page_errors" in case:
        errors=case.get("workflow_page_errors")
        if not isinstance(errors,list) or not all(isinstance(e,str) for e in errors):
            raise ValueError("explicit actual whole-workflow page error list required")
        steps["no_uncaught_error_across_workflow"]=not errors
    if require_noop_outcome:
        steps.update(evaluate_noop_observation(case.get("no_op_observation"),reloaded))
    return {"label":label,"record_scope":scope,"pass":all(steps.values()),"steps":steps}

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("input");ap.add_argument("--require-noop",action="store_true");ap.add_argument("--require-noop-outcome",action="store_true");ap.add_argument("--allow-single-record",action="store_true");ap.add_argument("--require-clean-workflow",action="store_true",help="Require captured page errors from before the first action through final replay, not just the no-op.");args=ap.parse_args()
    try:
        with open(args.input,encoding="utf-8") as f:cases=json.load(f)
        if not isinstance(cases,list) or not cases:raise ValueError("nonempty case array required")
        rows=[evaluate(c,args.allow_single_record,args.require_noop,args.require_noop_outcome,args.require_clean_workflow) for c in cases]
        if len({x["label"] for x in rows})!=len(rows):raise ValueError("duplicate labels")
        print(json.dumps(rows,indent=2));return 0 if all(x["pass"] for x in rows) else 1
    except (ValueError,KeyError,TypeError,OSError) as e:
        print("INVALID OR INCOMPLETE:",e,file=sys.stderr);return 2

if __name__=="__main__":sys.exit(main())
