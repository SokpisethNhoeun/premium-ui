#!/usr/bin/env python3
"""Validate observed explicit Keep retirement and subsequent exact Leave.
For an accepted Keep that deliberately retires both actual owners; not the
mounted normal-exit strategy. Consumes real recorder evidence, not browser
automation. Plans predeclare actions, exact heading and draft values."""
import argparse,itertools,json,math,sys

def finite(x):
    if type(x) not in (int,float) or not math.isfinite(x):raise ValueError("finite event time required")
    return x

def triple(events,name):
    if len(events)!=3 or [e["key"] for e in events]!=["pointerdown","pointerup","click"]:return False
    first=events[0]
    return all(e.get("name")==name and e["trusted"] is True and
        max(abs(finite(e["x"])-finite(first["x"])),abs(finite(e["y"])-finite(first["y"])))<=1.5
        for e in events) and all(finite(a["t"])<=finite(b["t"]) for a,b in zip(events,events[1:]))

def evaluate(row,plan):
    events=row["pointer"]; keep=plan["keep"]; leave=plan["leave"];dest=plan["destination"]
    indices=[i for i,e in enumerate(events) if e.get("name")==keep and e["key"]=="pointerdown"]
    if len(indices)!=1:return {"pass":False,"reason":"one actual Keep press required"}
    i=indices[0];before=events[:i];after=events[i:]
    # The exact next deliberate intent can be a mobile menu opener followed by
    # its actual linked choice; no unrelated pointer or artificial wait.
    names=[keep]+([plan["mobile_opener"]] if row["width"]<768 else [])+[dest,leave]
    initial=plan["initial_destination"]
    initial_names=([plan["mobile_opener"]] if row["width"]<768 else [])+[initial]
    initial_pointer=before[-3*len(initial_names):]
    initial_native=len(initial_pointer)==3*len(initial_names) and all(triple(initial_pointer[k*3:k*3+3],name) for k,name in enumerate(initial_names))
    if type(plan["same_target"]) is not bool or ((initial==dest)!=plan["same_target"]):raise ValueError("same/alternate intention contradicts named original and next destinations")
    native=(initial_native and len(after)==3*len(names) and all(triple(after[k*3:k*3+3],name) for k,name in enumerate(names)))
    first_gap=finite(after[3]["t"])-finite(after[2]["t"]) if len(after)>=4 else -1
    old,new=row["oldActual"],row["newActual"]
    occurrences=old["open"] is True and new["open"] is True and old["id"]!=new["id"] and plan["guard_title"] in old["text"] and plan["guard_title"] in new["text"]
    releases=row["releaseTrace"]
    def released(r,mode):return r["mode"]==mode and r["captured"] is True and r["contentDetached"] is True and r["overlayDetached"] is True and r["body"]=="auto"
    release=(len(releases)==2 and released(releases[0],"keep") and released(releases[1],"route") and
        releases[0]["id"]!=releases[1]["id"] and row["oldRetired"] is True and row["newRetired"] is True)
    if release and native:
        release=finite(after[2]["t"])<=finite(releases[0]["t"])<=finite(after[3]["t"]) and finite(after[-1]["t"])<=finite(releases[1]["t"])
    prior,kept=row["selection"],row["keep"]
    selection=all(prior[k]==kept[k] for k in ("id","start","end","direction")) and prior["id"]==plan["editor_id"] and prior["start"]<prior["end"]
    same_focus=lambda x:x["tag"]=="H1" and x["text"]==dest
    heading=same_focus(row["leave"]) and same_focus(row["leaveSettled"]) and row["bodySettled"]=="auto"
    callbacks=row["guardEvents"]
    # An obsolete Keep callback may genuinely arrive after the new choice.
    # In that case the old occurrence must classify stale, not restore editor
    # focus. At this observed stage the current guard or new heading owns focus.
    old_callbacks=[c for c in callbacks if release and c["id"]==releases[0]["id"]]
    stale_old=False
    if len(old_callbacks)==1 and native:
        c=old_callbacks[0]
        stale_old=(c["state"]=="stale" and finite(c["t"])>=finite(after[-4]["t"]) and c.get("active") in (keep,leave,dest))
    callback=release and len(callbacks)==2 and len(old_callbacks)==1 and ((old_callbacks[0]["state"]=="keep" and finite(old_callbacks[0]["t"])>=finite(releases[0]["t"])) or stale_old) and any(c["id"]==releases[1]["id"] and c["state"]=="route" and c["active"]==dest and finite(c["t"])>=finite(releases[1]["t"]) for c in callbacks)
    baseline=row["baseline"]
    authority=bool(isinstance(baseline,dict) and baseline and all(row[k]==baseline for k in ("afterKeep","afterLeave","afterSettled")) and row["confirmedValue"]==plan["confirmed"] and row["dirty"]==plan["dirty"] and plan["confirmed"]!=plan["dirty"] and row["afterLeaveValue"]==plan["confirmed"] and row["afterSettledValue"]==plan["confirmed"])
    checks={"trusted_contiguous_intent":native,"rapid_next":0<=first_gap<=100,"distinct_actual_guard":occurrences,
        "both_actual_dual_releases":release,"exact_kept_selection":selection,"immediate_and_settled_heading":heading,
        "actual_accepted_callbacks":callback,"unchanged_authority_and_discarded_draft":authority,"no_errors":not row["errors"] and not row.get("error")}
    return {"pass":all(checks.values()),"checks":checks,"gap_ms":first_gap,"actual_stale_old_callback":stale_old}

def matrix(rows,plans):
    if not isinstance(plans,dict) or len(plans)<2 or {p["same_target"] for p in plans.values()}!={True,False}:raise ValueError("predeclare distinct same-target and alternate-target intent plans")
    expected=set(itertools.product(plans,(320,360,1280),("light","dark"),("no-preference","reduce")));seen=set();details=[]
    for r in rows:
        cell=(r["type"],r["width"],r["theme"],r["motion"])
        if cell in seen or cell not in expected:raise ValueError("duplicate or undeclared profile")
        seen.add(cell)
        try:verdict=evaluate(r,plans[r["type"]])
        except (KeyError,IndexError,TypeError,ValueError) as e:verdict={"pass":False,"reason":str(e)}
        details.append({"profile":list(cell),**verdict})
    return {"required":len(expected),"verified":sum(r["pass"] for r in details),"missing":[list(x) for x in sorted(expected-seen)],"results":details,"pass":seen==expected and all(r["pass"] for r in details)}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("observations");p.add_argument("plans");a=p.parse_args()
    try:
        data=json.load(open(a.observations,encoding="utf8"));rows=data["results"] if isinstance(data,dict) else data
        report=matrix(rows,json.load(open(a.plans,encoding="utf8")));print(json.dumps(report,indent=2));return 0 if report["pass"] else 1
    except (OSError,KeyError,TypeError,ValueError) as e:print("INVALID:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
