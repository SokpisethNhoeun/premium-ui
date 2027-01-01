#!/usr/bin/env python3
"""Check an accepted direct recovery of a DIFFERENT record against the live editor.

This complements exact recovery identity/snapshot checks: a correct persisted
source inverse may still reset the present destination's controlled inputs.
Capture the rendered current record id and actual editable field values before
and after actual original recovery, complete authoritative records/journal,
the actual source operation's before record, and actual pointer activation.
For a clean other editor the next real unchanged Save must produce a fresh
no-change response with complete authority unchanged. For an intentionally dirty
other editor, retain the draft without any implicit Save. This does not define
same-record dirty reconciliation or prove actual browser recorder provenance.
"""
import argparse,json,sys

def exact(a,b):return json.dumps(a,sort_keys=True,separators=(",",":"),allow_nan=False)==json.dumps(b,sort_keys=True,separators=(",",":"),allow_nan=False)
def text(x):return isinstance(x,str) and bool(x.strip())
def pointer(events,name,token=None):
    return (isinstance(events,list) and [e.get("type") for e in events]==["pointerdown","pointerup","click"]
            and all(e.get("trusted") is True and e.get("name")==name and (token is None or e.get("token")==token) for e in events))
def snapshot(s):
    rs=s["records"]; es=s["events"]
    if not isinstance(rs,dict) or len(rs)<2 or not all(text(k) and isinstance(v,dict) and v for k,v in rs.items()):raise ValueError("complete distinct records required")
    if not isinstance(es,list) or not all(isinstance(e,dict) and text(e.get("id")) for e in es) or len({e["id"] for e in es})!=len(es):raise ValueError("ordered unique full journal events required")
    return rs,es
def evaluate(c):
    label=c["label"]; owner=c["editor_record"]; source=c["source"]; fields=c["editable_fields"]; mode=c["mode"]
    if not all(text(x) for x in (label,owner,source["record"],source["token"],source["action"])) or owner==source["record"]:raise ValueError("distinct predeclared source and editor record IDs required")
    if mode not in ("clean","dirty") or not isinstance(fields,list) or not fields or not all(text(x) for x in fields) or len(set(fields))!=len(fields):raise ValueError("explicit clean/dirty mode and unique editable projections required")
    before,events=snapshot(c["before"]);after,later=snapshot(c["after"])
    if owner not in before or source["record"] not in before or not set(fields)<=set(before[owner]):raise ValueError("source and current editor authorities must exist")
    ed1=c["editor_before"];ed2=c["editor_after"]
    def editable(e): return e["fields"]
    if not all(isinstance(editable(e),dict) and set(editable(e))==set(fields) for e in (ed1,ed2)):raise ValueError("capture actual editable values in both renders")
    expected={k:before[owner][k] for k in fields}
    expected_records=dict(before);expected_records[source["record"]]=source["expected_restored"]
    checks={
        "actual_original_recovery_pointer":pointer(c["undo_events"],source["action"],source["token"]),
        "distinct_current_editor_identity":ed1["record"]==ed2["record"]==owner,
        "declared_clean_or_dirty_precondition":exact(editable(ed1),expected)==(mode=="clean"),
        "unrelated_live_editor_preserved":exact(editable(ed2),editable(ed1)),
        "complete_expected_source_inverse_and_other_authority":exact(after,expected_records),
        "single_linked_appended_inverse":len(later)==len(events)+1 and exact(later[:-1],events) and later[-1].get("related")==source["token"] and later[-1].get("target")==source["record"] and later[-1].get("kind")=="inverse" and source["token"] in {e["id"] for e in events},
        "no_uncaught_error":c["errors"]==[],
    }
    if mode=="clean":
        n=c["subsequent_noop"]; rs,es=snapshot(n["after"])
        checks["actual_clean_noop_after_recovery"]=pointer(n["events"],n["expected_action"]) and text(n["expected_status"]) and n["actual_status"]==n["expected_status"] and n["initial_status"]!=n["actual_status"] and exact(rs,after) and exact(es,later)
    else:
        if "subsequent_noop" in c:raise ValueError("do not resubmit a deliberately dirty other editor as no-op")
    return {"label":label,"mode":mode,"pass":all(checks.values()),"checks":checks}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("observations");a=p.parse_args()
    try:
        with open(a.observations,encoding="utf-8") as f:xs=json.load(f)
        if not isinstance(xs,list) or not xs:raise ValueError("nonempty list required")
        r=[evaluate(c) for c in xs]
        if len({v["label"] for v in r})!=len(r):raise ValueError("duplicate labels")
        print(json.dumps(r,indent=2));return 0 if all(x["pass"] for x in r) else 1
    except (KeyError,TypeError,ValueError,IndexError,OSError) as e:print("INVALID:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
