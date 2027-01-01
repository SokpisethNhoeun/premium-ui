#!/usr/bin/env python3
"""Verify local-wheel direct dependent command and original Undo refusal.
No modal owner is invented for an inline command. Actual confirmed authority,
five-point hit traces, same receipt and response-to-Undo timing are required."""
import argparse,json,sys
from check_geometry import number,checks
from check_recovery_snapshots import exact

def evaluate(c):
    t=c["expected"];token=t["token"];label=c["label"];record=t["record"]
    if not token or not label:raise ValueError("named original token and case required")
    w,h=c["viewport"]["width"],c["viewport"]["height"]
    seq=c["native"]
    if len(seq)!=6:raise ValueError("two actual native event triples required")
    timestamps=[number(e["ms"],"event ms",0) for e in seq]
    if any(b<a for a,b in zip(timestamps,timestamps[1:])):raise ValueError("native event chronology required")
    names=(t["command"],t["undo"]);geometries=(c["command"],c["undo"])
    physical=True
    for j,(name,g) in enumerate(zip(names,geometries)):
        physical=physical and checks([{"name":label+" "+name,"kind":"feedback-clearance","viewport":{"left":0,"top":0,"right":w,"bottom":h},"target":g["rect"],"receipt":c["undo"]["rect"],"expected_target":name,"feedback_active":c["same_receipt"] is True,"operation_scroll":c["wheel"]["after_local"],"scripted_scroll":False,"hits":g["hits"]}])[0][1]
        pt=next(hit for hit in g["hits"] if hit["point"]=="center")
        for e,k in zip(seq[j*3:j*3+3],("pointerdown","pointerup","click")):
            physical=physical and e["type"]==k and e["trusted"] is True and e["target"]==name and e["token"]==token and max(abs(number(e["x"],"x")-pt["x"]),abs(number(e["y"],"y")-pt["y"]))<=1.5
    wheel=c["wheel"];wheel_ok=wheel["trusted"] is True and wheel["inside_local"] is True and number(wheel["delta"],"wheel delta")!=0 and wheel["before_local"]!=wheel["after_local"] and wheel["before_doc"]==wheel["after_doc"]
    accepted_at=number(c["accepted_at"],"observed accepted response ms",0)
    latency=timestamps[3]-accepted_at
    before,accepted,after=c["before"],c["accepted"],c["after"]
    events,accepted_events=before["events"],accepted["events"]
    original=[e for e in events if e[t["kind_key"]]==t["source_kind"] and e[t["record_key"]]==record and e["token"]==token]
    added=accepted_events[-1] if accepted_events else {}
    dependency=len(original)==1 and len(accepted_events)==len(events)+1 and exact(accepted_events[:-1],events) and added.get(t["kind_key"])==t["dependent_kind"] and added.get(t["record_key"])==record
    change=t["change"];field=change["field"]
    def changed(a):
        if change["kind"]=="token-flag":return a["tokens"][token][field]
        if change["kind"]=="record-field":
            records=a["records"]
            row=records[str(record)] if isinstance(records,dict) else next(r for r in records if r["id"]==record)
            return row[field]
        raise ValueError("unsupported actual dependent change evidence")
    dependency=dependency and exact(changed(before),change["before"]) and exact(changed(accepted),change["after"]) and not exact(change["before"],change["after"])
    if change["kind"]=="token-flag":dependency=dependency and added.get("token")==token
    ack=c["status"];rect=ack["rect"]
    visible=ack["visible_hit"] is True and ack["text"].startswith(t["refusal_prefix"]) and 0<=rect["left"]<rect["right"]<=w and 0<=rect["top"]<rect["bottom"]<=h
    results={"actual_local_wheel_no_document_scroll":wheel_ok,"actual_full_command_and_undo_geometry_native_triples":physical,"original_same_live_receipt":c["same_receipt"] is True,"immediate_after_actual_accept":timestamps[2]<=accepted_at and 0<=latency<=120 and c["wait_or_retry"] is False,"actual_dependent_write":dependency,"full_refusal_no_write":exact(accepted,after),"visible_complete_refusal":visible,"no_errors":not c["errors"]}
    return {"label":label,"pass":all(results.values()),"checks":results,"accepted_to_undo_ms":latency}

def matrix(rows):
    needed={(w,t,m) for w in (320,360,1280) for t in ("light","dark") for m in ("normal","reduced")};seen=set();out=[]
    for row in rows:
        cell=(row["viewport"]["width"],row["theme"],row["mode"])
        if cell not in needed or cell in seen:raise ValueError("duplicate or unexpected profile")
        seen.add(cell)
        try:out.append(evaluate(row))
        except (KeyError,TypeError,ValueError,IndexError,StopIteration) as e:out.append({"label":row.get("label"),"pass":False,"reason":str(e)})
    return {"required":len(needed),"verified":sum(r["pass"] for r in out),"missing":[list(x) for x in sorted(needed-seen)],"pass":seen==needed and all(r["pass"] for r in out),"results":out}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("observations");a=p.parse_args()
    try:
        x=matrix(json.load(open(a.observations,encoding="utf8")));print(json.dumps(x,indent=2));return 0 if x["pass"] else 1
    except (OSError,KeyError,TypeError,ValueError) as e:print("INVALID:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
