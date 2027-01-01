#!/usr/bin/env python3
"""Check named nonmutating route/dialog actions under the same painted receipt.

This checks recorded observations, not a browser or proof of provenance.
Predeclare each applicable action name, kind and intended destination.
Clipped initial targets must be separately revealed by genuine local wheel,
not automation scroll. Full snapshots must remain unchanged.
"""
import argparse
import itertools
import json
import sys
from check_geometry import checks, rect, number

MATRIX=set(itertools.product((320,360,1280),("light","dark"),("normal","reduced")))
EVENTS=("pointerdown","pointerup","click")


def evaluate(c, expected):
    name=c["name"]
    width,theme,mode=c["width"],c["theme"],c["mode"]
    if (width,theme,mode) not in MATRIX:
        raise ValueError("unsupported matrix cell")
    if c["height"]!=520:
        raise ValueError("expected 520px short viewport")
    if c["action"]!=expected["action"] or c["kind"]!=expected["kind"]:
        raise ValueError("action/kind does not match predeclared gate")
    if expected["kind"] not in ("route","dialog") or not expected["destination"]:
        raise ValueError("predeclare route or dialog destination")
    v={"left":0,"top":0,"right":width,"bottom":520}
    geometry=c["geometry"]
    if geometry["expected_target"]!=expected["action"] or geometry["viewport"]!=v:
        raise ValueError("geometry must identify named action and viewport")
    valid=checks([geometry])[0][1]
    # Initial visibility is relative to actual clipping owner, not viewport alone.
    def inside(target,bounds):
        l,t,r,b=rect(target,"target"); a,d,e,f=rect(bounds,"clip")
        return a<=l and d<=t and r<=e and b<=f
    if not inside(c["initial_clip"],v) or not inside(c["final_clip"],v):
        raise ValueError("clipping bounds must be in viewport coordinates")
    number(c["initial_scroll"],"initial scroll",0)
    visible=inside(c["initial_target"],c["initial_clip"])
    final_visible=inside(geometry["target"],c["final_clip"])
    wheel=c["wheel"]
    if visible:
        reveal=(wheel is None and c["initial_target"]==geometry["target"]
                and c["initial_scroll"]==geometry["operation_scroll"])
    else:
        reveal=(isinstance(wheel,dict) and wheel["trusted"] is True and wheel["type"]=="wheel"
                and wheel["owner"]==c["scroll_owner"] and bool(c["scroll_owner"])
                and number(wheel["offset_before"],"before",0)==c["initial_scroll"]
                and number(wheel["offset_after"],"after",0)==geometry["operation_scroll"]
                and wheel["offset_after"]!=wheel["offset_before"]
                and number(wheel["page_before"],"page before",0)==number(wheel["page_after"],"page after",0))
    token=c["receipt_token"]
    events=c["events"]
    center=next(h for h in geometry["hits"] if h["point"]=="center")
    qualified=(isinstance(token,str) and bool(token) and len(events)==3 and
               tuple(e["type"] for e in events)==EVENTS and
               all(e["trusted"] is True and e["target"]==expected["action"]
                   and e["painted_active"] is True and e["same_receipt"] is True
                   and e["receipt_token"]==token
                   and abs(number(e["x"],"x")-center["x"])<=1
                   and abs(number(e["y"],"y")-center["y"])<=1 for e in events) and
               all(number(a["time_ms"],"time")<=number(b["time_ms"],"time")
                   for a,b in zip(events,events[1:])))
    expected_before=c["before"]
    unchanged=(isinstance(expected_before,dict) and bool(expected_before) and expected_before==c["after"])
    outcome=(c["destination_before"]!=expected["destination"] and
             c["destination_after"]==expected["destination"] and
             c["destination_visible"] is True)
    passed=bool(valid and reveal and final_visible and qualified and unchanged and outcome)
    return {"name":name,"passed":passed,"initially_visible":visible,"revealed":bool(reveal),
            "visible_after":final_visible,"geometry":bool(valid),"trusted_same_receipt":bool(qualified),
            "authority_unchanged":unchanged,"destination":outcome}


def run(data):
    gates=data["gates"]
    if not isinstance(gates,list) or not gates:
        raise ValueError("predeclare at least one named gate")
    by_name={}
    for gate in gates:
        name=gate["name"]
        if not isinstance(name,str) or not name.strip() or name in by_name:
            raise ValueError("distinct named gates required")
        if not all(isinstance(gate[k],str) and gate[k].strip() for k in ("action","kind","destination")):
            raise ValueError("invalid gate")
        by_name[name]=gate
    seen=set(); result=[]
    for c in data["cases"]:
        cell=(c["gate"],c["width"],c["theme"],c["mode"])
        if cell in seen or c["gate"] not in by_name:
            raise ValueError("duplicate or undeclared gate/cell")
        seen.add(cell)
        result.append(evaluate(c,by_name[c["gate"]]))
    missing={(name,*cell) for name in by_name for cell in MATRIX}-seen
    return {"passed":sum(r["passed"] for r in result),"observed":len(result),
            "required":len(by_name)*len(MATRIX),"missing":[list(c) for c in sorted(missing)],"results":result}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("observations")
    args=p.parse_args()
    try:
        with open(args.observations) as f: out=run(json.load(f))
        print(json.dumps(out,indent=2))
        return 0 if out["passed"]==out["required"] and not out["missing"] else 1
    except (KeyError,TypeError,ValueError,OSError) as exc:
        print(f"Invalid observations: {exc}",file=sys.stderr)
        return 2


if __name__=="__main__":
    sys.exit(main())
