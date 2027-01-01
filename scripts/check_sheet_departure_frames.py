#!/usr/bin/env python3
"""Qualify an activation-anchored actual route frame trace from a maintained Sheet.
The recorder must arm on a genuine route-choice click and sample consecutive
frames before any subsequent deliberate interaction. Names follow the actual
owner trace, not a screenshot. This reports first pointer clearance and exact
heading focus separately; later heading acquisition never upgrades first-frame
focus. Native input, record authority and receipt identity need their own tests.
"""
import argparse,json,sys
from check_geometry import number
ROLES=("edit","save","restore")
def evaluate(case):
    label=case["label"];expected=case["destination_heading"];heading_id=case["heading_id"];frames=case["frames"]
    if not all(isinstance(x,str) and x.strip() for x in (label,expected,heading_id)):
        raise ValueError("named case, destination heading, and actual heading id required")
    if case["trusted_route_choice"] is not True or case["no_later_intent"] is not True:
        raise ValueError("activation-anchored untouched native route trace required")
    if not isinstance(case["errors"],list):raise ValueError("observed page errors required")
    if case["errors"]:return {"label":label,"pass":False,"reason":"page errors"}
    if not isinstance(frames,list) or len(frames)<3:raise ValueError("consecutive route frame trace required")
    times=[number(f["ms"],"frame time",0) for f in frames]
    if times[0]>100 or any(not 0<b-a<=100 for a,b in zip(times,times[1:])):
        raise ValueError("activation-anchored cadence required, first and gaps <=100ms")
    arrival=next((i for i,f in enumerate(frames) if f["heading"]==expected),None)
    if arrival is None:return {"label":label,"pass":False,"reason":"destination not rendered"}
    first=frames[arrival]
    def focus(f):
        a=f["focused"]
        if not isinstance(a,list) or len(a)<2:raise ValueError("actual focused tag and id required")
        return a[0]=="H1" and a[1]==heading_id
    def pointer(f):
        if f["bodyPE"]!="auto":return False
        for name in ROLES:
            g=f.get(name)
            if not g:return False
            hits=g["ok"];nodes=g["nodes"]
            if not isinstance(hits,list) or len(hits)!=5 or not all(isinstance(v,bool) for v in hits) or not isinstance(nodes,list) or len(nodes)!=5:
                raise ValueError("all five raw actual hit results and owner identities required")
            if not all(hits):return False
        return True
    first_heading=focus(first);first_pointer=pointer(first)
    acquired=next((i for i in range(arrival,len(frames)) if focus(frames[i])),None)
    first_clear=next((i for i in range(arrival,len(frames)) if pointer(frames[i])),None)
    settled=acquired is not None and all(focus(f) and f["heading"]==expected for f in frames[acquired:])
    full=first_heading and first_pointer and settled
    return {"label":label,"pass":full,"first_destination_ms":times[arrival],"first_pointer_clear":first_pointer,
        "first_heading_exact":first_heading,"first_heading_ms":times[acquired] if acquired is not None else None,
        "first_clear_ms":times[first_clear] if first_clear is not None else None,
        "untouched_heading_settled":settled,"first_body_pointer_events":first["bodyPE"],
        "first_closed_content":first.get("sheet"),"first_closed_overlay":first.get("overlay"),
        "scope":"exact first observed destination frame, not a later event or a claim of physical write/receipt identity"}
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("observations");args=parser.parse_args()
    try:
        cases=json.load(open(args.observations,encoding="utf-8"))
        if not isinstance(cases,list) or not cases:raise ValueError("nonempty cases required")
        out=[evaluate(c) for c in cases]
        if len({r["label"] for r in out})!=len(out):raise ValueError("duplicate labels")
        print(json.dumps(out,indent=2));return 0 if all(r["pass"] for r in out) else 1
    except (OSError,ValueError,KeyError,TypeError,IndexError) as e:print("INVALID:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
