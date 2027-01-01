#!/usr/bin/env python3
"""Qualify one real dependent confirmation followed immediately by the original
actionable receipt's physical Undo refusal. A no-write snapshot or a retry
after an old overlay disappears is insufficient. Use actual raw event capture,
complete authority snapshots and the separate committed-owner trace."""
import argparse,json,sys
from check_geometry import number
from check_recovery_snapshots import exact
from check_committed_overlay_observation import evaluate as overlay_gate

EVENTS=("pointerdown","pointerup","click")
def evaluate(c):
    label=c["label"];target=c["expected"];token=target["token"];record=target["record"]
    if not all(isinstance(x,str) and x.strip() for x in (label,token,record,target["dependent_kind"],target["refusal_prefix"])):raise ValueError("named exact operation and expected refusal required")
    if not isinstance(c["errors"],list):raise ValueError("observed page errors required")
    seq=c["activations"]
    if not isinstance(seq,list) or len(seq)!=6:raise ValueError("complete native confirmation and Undo event triples required")
    time=[number(e["ms"],"native timestamp",0) for e in seq]
    if any(b<a for a,b in zip(time,time[1:])):raise ValueError("native event order required")
    def path(events,name,undo=False):
        return all(e["type"]==t and e["trusted"] is True and e["target"]==name and e["token"]==token and e["same_receipt"] is True and e["expanded"] is True and (not undo or e["eligible"] is True) for e,t in zip(events,EVENTS))
    before,accepted,after=(c[k] for k in ("before","accepted","after"))
    for a in (before,accepted,after):
        if not isinstance(a["records"],dict) or not a["records"] or not isinstance(a["events"],list):raise ValueError("complete actual authority records and ordered journal required")
    original=[e for e in before["events"] if e["id"]==token and e["record"]==record]
    new=accepted["events"][-1] if accepted["events"] else {}
    dependency=(len(original)==1 and len(accepted["events"])==len(before["events"])+1 and exact(accepted["events"][:-1],before["events"]) and new.get("kind")==target["dependent_kind"] and new.get("record")==record and bool(new.get("id")) and new["id"] not in {e["id"] for e in before["events"]})
    fields=target["dependent_fields"]
    if not isinstance(fields,dict) or not fields or record not in before["records"] or record not in accepted["records"]:raise ValueError("actual dependent change fields required")
    dependency=dependency and any(not exact(before["records"][record].get(k),v) for k,v in fields.items()) and all(exact(accepted["records"][record].get(k),v) for k,v in fields.items())
    scroll=c["scroll"];ack=c["ack"]
    owner=c["confirmation_owner"];owner_result=overlay_gate(owner)
    checks={"native_accepted_confirm":path(seq[:3],"confirm"),"native_same_receipt_refusal":path(seq[3:],"undo",True),
            "immediate_no_retry":0<=time[3]-time[2]<=120 and c["wait_or_retry"] is False,
            "actual_accepted_dependency":dependency,"whole_authority_refused_no_write":exact(accepted,after),
            "fresh_visible_refusal":ack["role"] in ("status","alert") and ack["visible"] is True and ack["after"].startswith(target["refusal_prefix"]) and ack["before"]!=ack["after"],
            "genuine_local_scroll_only":scroll["trusted_wheel"] is True and scroll["before_doc"]==scroll["after_doc"] and scroll["before_local"]!=scroll["after_local"],
            "actual_confirm_owner_release":owner["kind"]=="confirm" and owner_result["pass"],"no_page_errors":not c["errors"]}
    return {"label":label,"pass":all(checks.values()),"confirm_to_undo_ms":time[3]-time[2],"checks":checks,
            "scope":"actual immediate same-receipt dependent refusal, not delayed retry or arbitrary backend security"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("observations");a=p.parse_args()
    try:
        rows=json.load(open(a.observations,encoding="utf-8"))
        if not isinstance(rows,list) or not rows:raise ValueError("nonempty cases required")
        out=[evaluate(row) for row in rows]
        if len({r["label"] for r in out})!=len(out):raise ValueError("duplicate labels")
        print(json.dumps(out,indent=2));return 0 if all(r["pass"] for r in out) else 1
    except (OSError,ValueError,TypeError,KeyError,IndexError,AttributeError) as e:print("INVALID:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
