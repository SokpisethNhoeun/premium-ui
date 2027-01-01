#!/usr/bin/env python3
"""Check observed event-time recovery identity, including an explicit durable alternative.

Each case declares the intended operation token, exact rendered action name,
surface (transient or durable), input (pointer or keyboard), and source record.
Record the source acceptance token and actual activated node token/name/surface
in trusted event callbacks, not by querying a different receipt. Record ordered
authority event identities before/after and the actual appended inverse's
related token and record, decoded from the application's committed journal.
This narrow observation gate is not a browser, geometry or complete business
state checker. Use the appropriate pointer/keyboard and snapshot gates too.
"""
import argparse
import json
import sys

def text(x):
    return isinstance(x,str) and bool(x.strip())

def ids(x):
    if not isinstance(x,list) or not all(text(v) for v in x) or len(set(x))!=len(x):
        raise ValueError("ordered unique authority event IDs required")
    return x

def evaluate(case):
    label=case["label"]; target=case["expected"]; source=case["source_acceptance"]
    if not text(label) or not all(text(target[k]) for k in ("token","name","record")):
        raise ValueError("named intended recovery identity required")
    if target["surface"] not in ("transient","durable") or target["input"] not in ("pointer","keyboard"):
        raise ValueError("explicit transient/durable surface and pointer/keyboard input required")
    before=ids(case["before_events"]); after=ids(case["after_events"])
    inverse=case["appended_inverse"]
    events=case["activation_events"]
    if not isinstance(events,list) or not events or not all(isinstance(e,dict) for e in events):
        raise ValueError("actual event-time observations required")
    def same(e):
        return (e.get("trusted") is True and e.get("connected") is True and e.get("disabled") is False
                and e.get("token")==target["token"] and e.get("name")==target["name"]
                and e.get("surface")==target["surface"])
    # Only actual activation events qualify; genuine Tab keyup before and Enter keyup after
    # are not activations. Multiple keydowns/clicks or pointer sequences are rejected.
    if target["input"]=="pointer":
        sequence=[e for e in events if e.get("type") in ("pointerdown","pointerup","click")]
        path=([e.get("type") for e in sequence]==["pointerdown","pointerup","click"] and not any(e.get("type")=="keydown" and e.get("key") in ("Enter"," ") for e in events))
    else:
        sequence=[e for e in events if e.get("type")=="click" or
                  (e.get("type")=="keydown" and e.get("key") in ("Enter"," "))]
        path=([e.get("type") for e in sequence]==["keydown","click"] and
              sequence[0].get("focused") is True and not any(e.get("type") in ("pointerdown","pointerup") for e in events))
    checks={
        "source_operation_accepted":source.get("token")==target["token"] and source.get("record")==target["record"] and source.get("event_id") in before,
        "actual_activation_sequence":path,
        "same_semantic_recovery_at_actual_activation":bool(sequence) and all(same(e) for e in sequence),
        "exact_new_inverse_event":len(after)==len(before)+1 and after[:-1]==before and
            inverse.get("id")==after[-1] and inverse.get("related")==target["token"] and
            inverse.get("record")==target["record"] and inverse.get("kind")=="inverse",
    }
    return {"label":label,"pass":all(checks.values()),"checks":checks}

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("observations"); a=p.parse_args()
    try:
        with open(a.observations,encoding="utf-8") as f: xs=json.load(f)
        if not isinstance(xs,list) or not xs: raise ValueError("nonempty list required")
        rows=[evaluate(x) for x in xs]
        if len({x["label"] for x in rows})!=len(rows): raise ValueError("duplicate labels")
        print(json.dumps(rows,indent=2));return 0 if all(x["pass"] for x in rows) else 1
    except (ValueError,TypeError,KeyError,IndexError,OSError) as e:
        print("INVALID OR INCOMPLETE:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
