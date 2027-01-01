#!/usr/bin/env python3
"""Verify observed secondary editor/save/Undo pointer routing under active feedback.

This consumes recorder evidence; it neither controls a browser nor proves the
provenance of supplied observations. Each case is one named editor and Save action, with a prior live receipt
and independent accepted edit plus exact inverse. Explicit same-route cases
require source/destination record identities and record scope. See --help and the interaction-quality rule for collection boundaries.
Use check_recovery_snapshots.py separately for complete record maps/reload/no-op.
"""
import argparse, json, math, sys
from check_geometry import checks

EVENTS = ("pointerdown", "pointerup", "click")

def text(value):
    return isinstance(value,str) and bool(value.strip())

def number(x):
    try:
        valid=not isinstance(x,bool) and isinstance(x,(int,float)) and math.isfinite(x)
    except OverflowError:
        valid=False
    if not valid:raise ValueError("finite numeric observation required")
    return x

def history(values):
    if not isinstance(values,list) or not all(isinstance(v,dict) and set(v)=={"id","kind","target","related"} and all(text(v[k]) for k in ("id","kind","target")) and (v["related"] is None or text(v["related"])) for v in values) or len({v["id"] for v in values})!=len(values):
        raise ValueError("ordered unique actual event objects required: id, kind, target, related")
    return values

def evaluate(case):
    label=case["label"]
    if not text(label) or not text(case["gate"]):raise ValueError("label and predeclared gate required")
    for k in ("source_route","destination_route","actual_route","receipt_token","upstream_event_id"):
        if not text(case[k]):raise ValueError(k+" required")
    route_scope=case.get("route_scope","changed-route")
    if route_scope not in ("same-route","changed-route"):raise ValueError("explicit valid route_scope required")
    if (case["source_route"]==case["destination_route"])!=(route_scope=="same-route"):
        raise ValueError("route_scope contradicts source/destination route identity")
    scoped_records=route_scope=="same-route" or any(k in case for k in ("record_scope","source_record","destination_record"))
    if scoped_records:
        for k in ("source_record","destination_record"):
            if not text(case[k]):raise ValueError(k+" required for explicit record scope")
        scope=case["record_scope"]
        if scope not in ("same-record","distinct-record") or ((case["source_record"]==case["destination_record"])!=(scope=="same-record")):
            raise ValueError("record_scope contradicts source/destination record identity")
    w,h=(number(case["viewport"][k]) for k in ("width","height"))
    if w<=0 or h<=0 or case["theme"] not in ("light","dark") or case["mode"] not in ("normal","reduced"):
        raise ValueError("valid viewport, theme and mode required")
    expected_route=case["destination_route"]; token=case["receipt_token"]
    failures=[]
    if case["actual_route"]!=expected_route:failures.append("wrong committed destination")
    previous=-1
    editing=case["actual_input"]
    if not text(case["expected_saved_value"]):raise ValueError("nonempty intended edited value required")
    for key in ("editor","save","undo"):
        x=case[key]; owner=x["expected_target"]
        if not text(owner):raise ValueError("named physical target required")
        # Optional real user wheel is explicitly separate from an immediate handoff.
        # A programmatic or locator scroll must never be relabeled genuine input.
        if x["scripted_scroll"] is not False or x["auto_wait"] is not False:
            failures.append(key+": scripted scroll or locator wait")
        if x["scroll_mode"] not in ("operation","user_wheel"):raise ValueError("explicit scroll mode required")
        if x["scroll_mode"]=="user_wheel":
            wheel=x["wheel"]
            if wheel["trusted"] is not True or number(wheel["delta_y"])==0 or number(wheel["offset_before"])==number(wheel["offset_after"]):
                failures.append(key+": no genuine scroll with changed offset")
            if not text(wheel["owner"]) or number(wheel["page_before"])!=number(wheel["page_after"]):
                failures.append(key+": intended local scroll not established")
        elif "wheel" in x:
            raise ValueError("operation-produced position must not include a wheel rescue")
        geometry={"name":label+" "+key,"kind":"feedback-clearance","viewport":{"left":0,"top":0,"right":w,"bottom":h},
                  "target":x["target_rect"],"receipt":x["receipt_rect"],"expected_target":owner,
                  "feedback_active":x["painted_active"],"operation_scroll":number(x["scroll_offset"]),
                  "scripted_scroll":x["scripted_scroll"],"hits":x["hits"]}
        result=checks([geometry])[0]
        if not result[1]:failures.append(key+": "+result[2])
        events=x["events"]
        if [e["type"] for e in events]!=list(EVENTS):raise ValueError("actual next pointerdown/up/click required")
        for e in events:
            now=number(e["time_ms"])
            center=next((h for h in x["hits"] if h["point"]=="center"),None)
            if not center or max(abs(number(e["x"])-number(center["x"])),abs(number(e["y"])-number(center["y"])))>1.5:
                failures.append(key+": actual press differs from measured target center")
            if now<previous:raise ValueError("actual event chronology required")
            previous=now
            if e["trusted"] is not True or e["actual_target"]!=owner:
                failures.append(key+": physical sequence hit another owner or was synthetic")
            if e["route"]!=expected_route or e["body_pointer_events"]!="auto":
                failures.append(key+": wrong route or pointer lock")
            if e["same_receipt"] is not True or e["receipt_token"]!=token or e["painted_active"] is not True:
                failures.append(key+": actual prior receipt not active at event")
        if key=="editor":
            if x["focused_target"]!=owner:failures.append("editor did not receive exact focus")
            if editing["trusted"] is not True or editing["actual_target"]!=owner or editing["value"]!=case["expected_saved_value"] or editing["route"]!=expected_route:
                failures.append("trusted intended editor input not established")
            if number(editing["time_ms"])<previous:raise ValueError("actual input must follow editor click")
            previous=number(editing["time_ms"])
    if case["editor"]["expected_target"]==case["save"]["expected_target"] or case["save"]["expected_target"]==case["undo"]["expected_target"]:
        raise ValueError("distinct intended input, Save and Undo identities required")
    # Ordered independently observed event history, not a reconstructed snapshot.
    before=history(case["before_events"]); typed=history(case["after_input_events"])
    saved=history(case["after_save_events"]); undone=history(case["after_undo_events"])
    if not before or case["upstream_event_id"] not in {e["id"] for e in before}:raise ValueError("accepted upstream event must exist")
    if scoped_records:
        source_event=next(e for e in before if e["id"]==case["upstream_event_id"])
        if source_event["target"]!=case["source_record"]:
            failures.append("source receipt event record does not match declared record")
        if case["expected_save_event"]["target"]!=case["destination_record"] or case["expected_undo_event"]["target"]!=case["source_record"]:
            failures.append("expected event record scope contradicts actual declared source and later record")
    for e in (case["expected_save_event"],case["expected_undo_event"]):
        if not isinstance(e,dict) or set(e)!={"kind","target","related"} or not text(e["kind"]) or not text(e["target"]) or (e["related"] is not None and not text(e["related"])):
            raise ValueError("predeclared expected event kind/target/related; do not invent a generated ID")
    if case["expected_undo_event"]["related"]!=token:raise ValueError("expected inverse must bind the prior receipt operation token")
    def append_is(prior,after,expected):
        return len(after)==len(prior)+1 and after[:-1]==prior and {k:after[-1][k] for k in ("kind","target","related")}==expected
    if typed!=before:failures.append("typing caused unexpected accepted write")
    if not append_is(before,saved,case["expected_save_event"]):failures.append("exact independent Save missing or extra write")
    if not append_is(saved,undone,case["expected_undo_event"]):failures.append("exact Undo missing or extra write")
    if case["observed_saved_value"]!=case["expected_saved_value"] or case["observed_after_undo_value"]!=case["expected_saved_value"]:
        failures.append("unrelated accepted edit missing or erased")
    return {"label":label,"pass":not failures,"reason":"; ".join(dict.fromkeys(failures)) if failures else "trusted physical editor, Save, exact receipt Undo and ordered observed history agree"}

def matrix(cases,results,gates,themes=("light","dark")):
    if not gates or not all(text(x) for x in gates) or len(set(gates))!=len(gates):
        raise ValueError("declare every secondary gate by name, without duplicates")
    if not themes or len(set(themes))!=len(themes) or any(x not in ("light","dark") for x in themes):
        raise ValueError("declare valid distinct implemented themes")
    required={(g,w,520,t,m) for g in gates for w in (320,360,1280) for t in themes for m in ("normal","reduced")}
    qualified=set(); seen=set(); duplicates=[]; extras=[]
    for c,r in zip(cases,results):
        if not isinstance(c,dict):continue
        label=c.get("label")
        if isinstance(label,str) and label in seen:duplicates.append(label);continue
        if isinstance(label,str):seen.add(label)
        try:k=(c["gate"],c["viewport"]["width"],c["viewport"]["height"],c["theme"],c["mode"])
        except (KeyError,TypeError):continue
        if k not in required:extras.append(label);continue
        if r.get("pass"):qualified.add(k)
    return {"required":len(required),"qualified":len(qualified),"missing":[list(k) for k in sorted(required-qualified)],"duplicates":duplicates,"extras":extras,"pass":qualified==required and not duplicates}

def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("observations");ap.add_argument("--gate",action="append",required=True,help="Each applicable named same-route or changed-route secondary editor/Save gate")
    ap.add_argument("--themes",default="light,dark",help="Explicit implemented themes only")
    args=ap.parse_args(argv)
    try:
        with open(args.observations,encoding="utf-8") as f:cases=json.load(f)
        if not isinstance(cases,list) or not cases:raise ValueError("nonempty case array required")
        r=[]
        for c in cases:
            try:r.append(evaluate(c))
            except (KeyError,TypeError,ValueError,IndexError) as e:r.append({"label":c.get("label","unknown") if isinstance(c,dict) else "unknown","pass":False,"inconclusive":True,"reason":str(e)})
        m=matrix(cases,r,args.gate,tuple(x.strip() for x in args.themes.split(",") if x.strip()))
        print(json.dumps({"attempts":r,"secondary_matrix":m},indent=2));return 0 if m["pass"] else 1
    except (OSError,TypeError,ValueError) as e:print(e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
