#!/usr/bin/env python3
"""Check exact actual old Content and Overlay trace for the bundled release
marker recipe, including aliased or composed callers. This is a narrow runtime
binding/pointer-release gate; not proof of focus, new owner or saved authority."""
import argparse,json,sys
from check_geometry import number

OWNERS=("content","overlay")
def evaluate(row):
    label=row["label"];kind=row["kind"];command=row["command"]
    if kind not in ("route","keep","confirm") or not isinstance(command,str) or not command:raise ValueError("exact command and supported release required")
    if row["distinct"] is not True or row["complete"] is not True:raise ValueError("two distinct actual captured nodes and completed trace required")
    if not isinstance(row["errors"],list):raise ValueError("observed browser errors required")
    events=row["events"];frames=row["frames"];mutations=row["mutations"]
    trusted=(len(events)==3 and all(e["type"]==typ and e["trusted"] is True and e["target"]==command for e,typ in zip(events,("pointerdown","pointerup","click"))))
    pre=row["pre"]
    def describe(n):
        if not isinstance(n["connected"],bool) or not isinstance(n["marker"],bool) or not isinstance(n["motionOwner"],bool):raise ValueError("actual node observations required")
        return n
    before=all(describe(pre[o])["connected"] and pre[o]["state"]=="open" and pre[o]["motionOwner"] and not pre[o]["marker"] for o in OWNERS)
    if not isinstance(frames,list) or len(frames)<3 or not isinstance(mutations,list):raise ValueError("native consecutive frames and mutations required")
    times=[number(f["ms"],"frame ms",0) for f in frames]
    if times[0]>100 or any(not 0<b-a<=100 for a,b in zip(times,times[1:])):raise ValueError("activation-anchored frame cadence required")
    # Observe markers on the actual captured nodes even if they are already
    # disconnected; require marker at the first frame or a mutation before it.
    early=[m for m in mutations if number(m["ms"],"mutation ms",0)<=times[0]]+[frames[0]]
    bound={o:any(describe(s[o])["marker"] and s[o]["motionOwner"] for s in early) for o in OWNERS}
    # Normal entrance and ordinary dismissal audited separately. For this explicit
    # accepted release the outgoing layers must not receive a pointer by first frame.
    released={o:(not describe(frames[0][o])["connected"] or (frames[0][o]["state"]=="closed" and frames[0][o]["pointer"]=="none")) for o in OWNERS}
    checks={"actual_trusted_command":trusted,"actual_distinct_open_unmarked_owners":before,"actual_content_binding":bound["content"],"actual_overlay_binding":bound["overlay"],
            "first_content_released":released["content"],"first_overlay_released":released["overlay"],"first_body_unlocked":frames[0]["bodyPointer"]=="auto","no_browser_errors":not row["errors"]}
    return {"label":label,"pass":all(checks.values()),"first_ms":times[0],"checks":checks,"scope":"actual old owner marker and release, not destination focus or later actual action"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("observations");a=p.parse_args()
    try:
        rows=json.load(open(a.observations,encoding="utf-8"))
        if not isinstance(rows,list) or not rows:raise ValueError("nonempty traces required")
        result=[evaluate(row) for row in rows]
        if len({r["label"] for r in result})!=len(result):raise ValueError("duplicate labels")
        print(json.dumps(result,indent=2));return 0 if all(r["pass"] for r in result) else 1
    except (OSError,ValueError,TypeError,KeyError,IndexError) as e:print("INVALID:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
