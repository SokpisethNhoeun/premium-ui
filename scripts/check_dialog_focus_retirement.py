#!/usr/bin/env python3
"""Verify actual untouched destination focus through old guard autofocus.
Separate from first neutral destination-frame evidence. Reject a later old
fallback even when initial heading focus succeeded."""
import argparse,json,sys
from check_geometry import number

def evaluate(row):
    label=row["label"];destination=row["destination"];title=row["headingText"]
    if not all(isinstance(x,str) and x.strip() for x in (label,destination,title)):raise ValueError("exact case, destination and heading name required")
    if row["complete"] is not True or row["openGuard"] is not True:raise ValueError("complete captured actual open guard required")
    if not isinstance(row["errors"],list):raise ValueError("explicit observed page errors required")
    events=row["events"]
    if not isinstance(events,list) or len(events)<5:raise ValueError("native pointer and focus/unmount trace required")
    first=events[:3]
    trusted=all(e["type"]==t and e["trusted"] is True and e["commandTarget"] is True for e,t in zip(first,("pointerdown","pointerup","click")))
    if first[0]["ms"] is not None or first[1]["ms"] is not None or first[2]["ms"] is None:raise ValueError("trusted click must anchor the capture")
    times=[number(e["ms"],"relative event ms",0) for e in events[2:]]
    if any(b<a for a,b in zip(times,times[1:])):raise ValueError("event order cannot go backward")
    if events[-1]["type"]!="end" or times[-1]<250:raise ValueError("complete >=250ms untouched observation required")
    def destination_exact(e):return e["route"]==destination and e["headingText"]==title
    acquired=next((i for i,e in enumerate(events[3:],3) if e["type"]=="focusin" and e["targetHeading"] is True and e["activeHeading"] is True and destination_exact(e)),None)
    old=[(i,e) for i,e in enumerate(events[3:],3) if e["type"]=="old-autofocus"]
    exact_unmount=len(old)==1 and old[0][1]["oldConnected"] is False
    # Once exact destination heading owns focus, ordinary focusout or focusin
    # elsewhere in the untouched observation is actual churn, not a pass.
    losses=[] if acquired is None else [e for e in events[acquired+1:] if
        (e["type"]=="focusout" and e["targetHeading"] is True) or
        (e["type"]=="focusin" and (e["activeHeading"] is not True or not destination_exact(e)))]
    untouched=not any(e["type"] in ("pointerdown","pointerup","click") for e in events[3:])
    final=events[-1]
    checks={"trusted_exact_leave":trusted,"actual_old_autofocus_observed":exact_unmount,
            "exact_destination_heading_acquired":acquired is not None,"untouched":untouched,
            "no_later_focus_loss":acquired is not None and not losses,
            "final_heading_and_body_release":destination_exact(final) and final["activeHeading"] is True and final["bodyPointer"]=="auto",
            "no_browser_errors":not row["errors"]}
    return {"label":label,"pass":all(checks.values()),"checks":checks,
            "heading_before_old_autofocus":bool(acquired is not None and exact_unmount and acquired<old[0][0]),
            "heading_acquired_ms":events[acquired]["ms"] if acquired is not None else None,
            "actual_old_autofocus_ms":old[0][1]["ms"] if exact_unmount else None,
            "first_loss":losses[0] if losses else None,"scope":"actual untouched focus lifecycle, not immediate render geometry or early intentional input"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("observations");a=p.parse_args()
    try:
        rows=json.load(open(a.observations,encoding="utf-8"))
        if not isinstance(rows,list) or not rows:raise ValueError("nonempty traces required")
        result=[evaluate(row) for row in rows]
        if len({r["label"] for r in result})!=len(result):raise ValueError("duplicate labels")
        print(json.dumps(result,indent=2));return 0 if all(x["pass"] for x in result) else 1
    except (OSError,ValueError,TypeError,KeyError,IndexError) as e:print("INVALID:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
