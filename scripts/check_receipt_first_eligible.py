#!/usr/bin/env python3
"""Verify recorded earliest actual eligible receipt and concurrent foreground geometry.
Use the bundled read-only frame recorder or an equivalent raw sequence. This
does not control a browser, execute a click, decide an operation's authority, or
prove provenance. Capture starts before the actual mutation, with no deliberate
intervening interaction. Raw frame cadence and operation identity are mandatory.
"""
import argparse, json, sys
from check_geometry import checks, rect, number

ROLES=("undo","editor","save","restore")
FLAGS=("expanded","declared_visible","css_visible","pointer_enabled","enabled")

def area(value):
    if value is None:return False
    if not isinstance(value,dict) or set(value)!={"left","top","right","bottom"}:raise ValueError("actual rectangle required")
    l,t,r,b=(number(value[k],k) for k in ("left","top","right","bottom"))
    if r<l or b<t:raise ValueError("inverted rectangle")
    return r>l and b>t

def within(inner,outer,tol=.35):
    if not area(inner) or not area(outer):return False
    l,t,r,b=rect(inner,"target")
    a,c,d,e=rect(outer,"bounds")
    return a-tol<=l and c-tol<=t and r<=d+tol and b<=e+tol

def evaluate(case):
    label=case["label"]; token=case["receipt_token"]; viewport=case["viewport"]; frames=case["frames"]
    if not isinstance(label,str) or not label or not isinstance(token,str) or not token:
        raise ValueError("nonempty case label and actual accepted token required")
    if not isinstance(case.get("errors"),list):raise ValueError("explicit observed browser error list required")
    if case["errors"]:return {"label":label,"pass":False,"reason":"browser page errors observed"}
    bounds=rect(viewport,"viewport")
    if bounds[0:2]!=(0.0,0.0) or case["theme"] not in ("light","dark") or case["mode"] not in ("normal","reduced"):
        raise ValueError("actual viewport, theme, and motion required")
    if case["complete"] is not True or case["scripted_scroll"] is not False:
        raise ValueError("complete raw preactivation capture without scripted scroll required")
    if not isinstance(frames,list) or len(frames)<6 or frames[0]["owner_present"] is not False or frames[0]["token"] is not None:
        raise ValueError("capture must start before receipt exists")
    times=[number(f["time_ms"],"time",0) for f in frames]
    if times[0]!=0 or any(not 0<b-a<=100 for a,b in zip(times,times[1:])):
        raise ValueError("capture must begin at zero with consecutive <=100ms frame gaps")
    first=None; qualified=[]; failures=[]; first_gap=None
    for i,f in enumerate(frames):
        if not isinstance(f["owner_present"],bool) or set(f["flags"])!=set(FLAGS) or not all(isinstance(v,bool) for v in f["flags"].values()):
            raise ValueError("raw observed booleans required")
        elapsed=times[i]
        if f["owner_present"] and f["token"]!=token:
            raise ValueError("actual live receipt token changed or is absent")
        if not f["owner_present"] and f["token"] is not None:
            raise ValueError("absent receipt cannot carry a token")
        if not f["owner_present"] or not all(f["flags"].values()):
            # A later reopening of the same receipt is not continuous initial
            # availability. Do not bridge an ineligible frame with elapsed time.
            if first is not None and qualified[-1]-first<150 and first_gap is None:first_gap=elapsed
            continue
        if first is None:first=elapsed
        paint=f["paint"]; target=f["targets"]
        if set(target)!=set(ROLES):raise ValueError("all four real targets sampled in the same eligible frame")
        reasons=[]
        for name in ("root","body","content"):
            value=number(paint[name],name,0)
            if value>1:raise ValueError("actual opacity is bounded by 1")
            if value<.95:reasons.append(name+" not painted")
        if not all(within(paint[k],viewport) for k in ("backing","pill")):reasons.append("backing or pill outside viewport")
        if not target["undo"] or not within(target["undo"]["rect"],paint["backing"]):reasons.append("Undo outside actual backing")
        fill=paint["action_fill"]
        if fill is None:reasons.append("actual SVG fill not measurable")
        elif not isinstance(fill,list) or len(fill)!=4 or not all(isinstance(v,bool) for v in fill):
            raise ValueError("four actual SVG fill samples required for this version-scoped receipt")
        elif not all(fill):reasons.append("Undo not inside actual painted fill")
        for role in ROLES:
            g=target[role]
            if not g or not area(g["rect"]):reasons.append(role+": missing or collapsed actual target");continue
            result=checks([dict(name=label+" "+role,kind="interactive-clip",viewport=viewport,clip=g["clip"],
                               target=g["rect"],expected_target=role,hits=g["hits"],sample_mode="axis15",tolerance=.5)])[0]
            if not result[1]:reasons.append(role+": "+result[2])
        if number(f["scroll_y"],"document scroll",0)!=number(frames[0]["scroll_y"],"initial document scroll",0):reasons.append("document scrolled during stationary sample")
        qualified.append(elapsed)
        if reasons:failures.append({"time_ms":elapsed,"reasons":reasons})
    if first is None:return {"label":label,"pass":False,"first_eligible_ms":None,"reason":"no eligible action observed"}
    if first_gap is not None:return {"label":label,"pass":False,"first_eligible_ms":first,"reason":"initial eligibility interrupted before 150ms","first_gap_ms":first_gap}
    if qualified[-1]-first<150:return {"label":label,"pass":False,"first_eligible_ms":first,"reason":"insufficient subsequent eligible observation (150ms required)"}
    return {"label":label,"pass":not failures,"first_eligible_ms":first,"eligible_frames":len(qualified),
            "failed_frames":len(failures),"first_failed_frame":failures[0] if failures else None,
            "scope":"actual recorded first and subsequent eligibility/geometry only; physical writes and focus verified separately"}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("observations");a=p.parse_args()
    try:
        cases=json.load(open(a.observations,encoding="utf-8"))
        if not isinstance(cases,list) or not cases:raise ValueError("nonempty raw case array required")
        rows=[evaluate(c) for c in cases]
        if len({r["label"] for r in rows})!=len(rows):raise ValueError("duplicate labels")
        print(json.dumps(rows,indent=2));return 0 if all(r["pass"] for r in rows) else 1
    except (OSError,ValueError,KeyError,TypeError,IndexError) as e:
        print("INVALID OR INCOMPLETE:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
