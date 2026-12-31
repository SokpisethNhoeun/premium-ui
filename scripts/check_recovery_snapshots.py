#!/usr/bin/env python3
"""Compare independent confirmed-record snapshots for a scoped reversible operation.

Supply a JSON list of cases, each with:
 label, target (record ID), initial_changes (field->new value),
 later_target (record ID), later_changes (field->new value),
 before, accepted, later_accepted, recovered, reloaded, each containing
 records (ID->complete declared business field map) and event_count.
 Optionally events_per_step (operation/later/recovery, positive integers; defaults 1).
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

def snapshot(value):
    rs=value["records"]; n=value["event_count"]
    if not isinstance(rs,dict) or len(rs)<2 or any(not isinstance(k,str) or not k or not isinstance(v,dict) or not v for k,v in rs.items()):
        raise ValueError("need full record maps of target and at least one unrelated record")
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

def evaluate(case):
    label=case["label"]
    if not isinstance(label,str) or not label.strip():raise ValueError("case label required")
    target,later_target=case["target"],case["later_target"]
    if not all(isinstance(k,str) and k for k in (target,later_target)):raise ValueError("target IDs required")
    a,l=case["initial_changes"],case["later_changes"]
    if not all(isinstance(x,dict) and x for x in (a,l)):raise ValueError("declared change maps required")
    if target==later_target and set(a)&set(l):raise ValueError("later accepted edit must be unrelated; conflicting undo is a separate rejection test")
    delta=case.get("events_per_step",{"operation":1,"later":1,"recovery":1})
    if not isinstance(delta,dict) or set(delta)!={"operation","later","recovery"} or any(type(v) is not int or v<1 for v in delta.values()):raise ValueError("positive event delta per accepted operation required")
    b,be=snapshot(case["before"]); accepted,ae=snapshot(case["accepted"]); later,le=snapshot(case["later_accepted"]); recovered,re=snapshot(case["recovered"]); reloaded,rle=snapshot(case["reloaded"])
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
    return {"label":label,"pass":all(steps.values()),"steps":steps}

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("input");args=ap.parse_args()
    try:
        with open(args.input,encoding="utf-8") as f:cases=json.load(f)
        if not isinstance(cases,list) or not cases:raise ValueError("nonempty case array required")
        rows=[evaluate(c) for c in cases]
        if len({x["label"] for x in rows})!=len(rows):raise ValueError("duplicate labels")
        print(json.dumps(rows,indent=2));return 0 if all(x["pass"] for x in rows) else 1
    except (ValueError,KeyError,TypeError,OSError) as e:
        print("INVALID OR INCOMPLETE:",e,file=sys.stderr);return 2

if __name__=="__main__":sys.exit(main())
