#!/usr/bin/env python3
"""Validate named guarded route acceptance under actual old Dialog exit.

Consumes browser-recorder observations; it does not control the browser or
prove their provenance. This is for the declared mounted-exit strategy.
Require old Content and Overlay actual closed/retired ownership, new immutable
intent, actual trusted physical Keep/B/Discard, one exact route and H1 focus,
complete nonempty confirmed snapshots, and exact dirty/confirmed values.
"""
import argparse
import itertools
import json
import math
import sys

MATRIX=set(itertools.product((320,360,1280),("light","dark"),("normal","reduced")))
EVENT_TYPES=("pointerdown","pointerup","click")


def number(v):
    if type(v) not in (int,float) or not math.isfinite(v):
        raise ValueError("finite numeric observation required")
    return v


def sequence(events,target):
    if len(events)!=3 or tuple(e["type"] for e in events)!=EVENT_TYPES:
        return False
    first=events[0]
    return (all(e["trusted"] is True and e["target"]==target and
                abs(number(e["x"])-number(first["x"]))<=1.5 and
                abs(number(e["y"])-number(first["y"]))<=1.5 for e in events)
            and all(number(a["time_ms"])<=number(b["time_ms"]) for a,b in zip(events,events[1:])))


def evaluate(c,g):
    width,theme,mode=c["width"],c["theme"],c["mode"]
    if (width,theme,mode) not in MATRIX or c["height"]!=520:
        raise ValueError("unsupported short viewport matrix cell")
    trace=c["trace"]
    keep=trace[:3]; departure=trace[3:]
    physical=(sequence(keep,g["keep_action"]) and sequence(departure,g["next_action"]) and sequence(c["accept_trace"],g["accept_action"]) and number(c["accept_trace"][0]["time_ms"])>=number(departure[-1]["time_ms"]))
    gap=number(departure[0]["time_ms"])-number(keep[-1]["time_ms"]) if len(departure)==3 and len(keep)==3 else -1
    layers=departure[0]["overlay"] if len(departure)==3 else []
    valid_layers=(len(layers)==2 and {x["slot"] for x in layers}=={"dialog-content","dialog-overlay"} and
                  all(type(x["mounted"]) is bool and (x["state"]=="closed" and x["pointer"]=="none" if x["mounted"] else x["pointer"] is None) for x in layers))
    overlap=bool(valid_layers and all(x["mounted"] for x in layers))
    layer_ok=bool(valid_layers and (overlap or mode=="reduced") and departure[0]["body"]=="auto")
    occurrence=(c["new_guard"] is True and isinstance(c["old_id"],str) and bool(c["old_id"]) and
                isinstance(c["new_id"],str) and bool(c["new_id"]) and c["new_id"]!=c["old_id"] and
                c["actual_guard_title"]==g["guard_title"])
    exact_route=(c["actual_destination"]==g["route"] and c["actual_heading"]==g["heading"] and
                 c["settled_focus"] is True and c["owner_retired"] is True and
                 c["actual_focus"]=={"tag":"H1","id":g["focus_id"],"text":g["heading"]})
    authority=(isinstance(c["persisted_baseline"],dict) and bool(c["persisted_baseline"]) and
               c["persisted_baseline"]==c["before"]==c["after_accept"]==c["after"] and
               c["draft"]==g["dirty"] and c["confirmed"]==g["confirmed"])
    passed=bool(physical and 0<=gap<=100 and c["scripted_delay"] is False and layer_ok and occurrence and exact_route and authority)
    return dict(name=c["name"],passed=passed,physical=physical,gap_ms=gap,actual_mounted_overlap=overlap,
                actual_layer_release=layer_ok,distinct_occurrence=occurrence,route_focus=exact_route,unchanged_authority=authority)


def run(data):
    by_name={}
    for g in data["gates"]:
        name=g["name"]
        if not isinstance(name,str) or not name.strip() or name in by_name:
            raise ValueError("distinct named gates required")
        if not all(isinstance(g[k],str) and g[k].strip() for k in
                   ("keep_action","next_action","accept_action","route","heading","focus_id","dirty","confirmed","guard_title")):
            raise ValueError("predeclare intended action, route, title, focus and business values")
        if g["dirty"]==g["confirmed"]:
            raise ValueError("dirty and confirmed must differ")
        by_name[name]=g
    if not by_name:raise ValueError("at least one named gate required")
    seen=set();out=[]
    for c in data["cases"]:
        cell=(c["gate"],c["width"],c["theme"],c["mode"])
        if cell in seen or c["gate"] not in by_name:raise ValueError("duplicate or undeclared guard cell")
        seen.add(cell);out.append(evaluate(c,by_name[c["gate"]]))
    missing={(name,*cell) for name in by_name for cell in MATRIX}-seen
    return {"passed":sum(r["passed"] for r in out),"required":len(by_name)*len(MATRIX),
            "observed":len(out),"missing":[list(c) for c in sorted(missing)],
            "genuine_overlap":sum(r["passed"] and r["actual_mounted_overlap"] for r in out),"results":out}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("observations")
    args=parser.parse_args()
    try:
        with open(args.observations,encoding="utf-8") as f:out=run(json.load(f))
        print(json.dumps(out,indent=2));return 0 if out["passed"]==out["required"] and not out["missing"] else 1
    except (KeyError,ValueError,TypeError,IndexError,OverflowError,OSError) as exc:
        print(f"Invalid observations: {exc}",file=sys.stderr);return 2

if __name__=="__main__":sys.exit(main())
