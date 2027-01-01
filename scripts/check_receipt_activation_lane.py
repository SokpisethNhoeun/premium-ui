#!/usr/bin/env python3
"""Verify recorded pre-activation / painted receipt separation for a reserved lane.
This consumes observed browser evidence, not a browser or a hover fix. Test the
actual full receipt wrapper (hover region), not SVG pixels alone. Record actual
source activation before the receipt exists, settled wrapper and painted extent,
and actual named follow-up actions. Reserved mode requires stable actual clip
and local-only motion, not a recomputed per-frame layout. Direct mode isolates
the origin/continuation without claiming the whole scrollport is separated.
Use the existing secondary/durability checkers for business state and tokens.
"""
import argparse,json,sys,math
from check_geometry import rect

EVENTS=("pointerdown","pointerup","click")
def num(x):
    if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x):raise ValueError("finite numeric observation required")
    return x
def outside(x,y,b):
    l,t,r,d=rect(b,"receipt");return not(l<=x<=r and t<=y<=d)
def inside(a,b):
    l,t,r,d=rect(a,"inner");bl,bt,br,bd=rect(b,"outer");return bl<=l and bt<=t and r<=br and d<=bd
def evaluate(case,exact_token=False):
    mode=case["mode"]
    if mode not in ("reserved","direct"):raise ValueError("mode must be reserved or direct")
    label=case["label"]; origin=case["origin"]; sequence=case["continuation"]
    names=case["expected_followups"]
    if not isinstance(names,list) or not names or not all(isinstance(n,str) and n for n in names):raise ValueError("predeclared named followup actions required")
    if not isinstance(origin,list) or len(origin)!=3 or not isinstance(sequence,list) or len(sequence)!=3*len(names):raise ValueError("complete trusted down/up/click sequences required")
    initial=case["pre_activation_clip"];settled=case["settled_clip"];wrapper=case["receipt_wrapper"];paint=case["receipt_paint"]
    if not inside(initial,case["viewport"]) or not inside(settled,case["viewport"]):raise ValueError("clip must be in viewport")
    orig_target=case["origin_target_rect"]
    l,t,r,b=rect(orig_target,"origin target")
    cx,cy=(l+r)/2,(t+b)/2
    ox,oy=num(origin[0]["x"]),num(origin[0]["y"])
    first=all(e["trusted"] is True and e["target"]==case["origin_name"] and e["type"]==typ and abs(num(e["x"])-cx)<=1.5 and abs(num(e["y"])-cy)<=1.5 for e,typ in zip(origin,EVENTS))
    named=[];positions=[]
    for i,name in enumerate(names):
        group=sequence[i*3:(i+1)*3]
        named.append(all(e["type"]==typ and e["target"]==name and e["trusted"] is True and e["same_receipt"] is True and e["expanded"] is True and num(e["opacity"])>=.98 for e,typ in zip(group,EVENTS)))
        positions.append(all(abs(num(e["x"])-num(group[0]["x"]))<=1.5 and abs(num(e["y"])-num(group[0]["y"]))<=1.5 for e in group))
    stable=(rect(initial,"initial")==rect(settled,"settled") and all(rect(e["clip"],"clip")==rect(initial,"initial") for e in origin+sequence))
    separated=rect(settled,"settled")[3]<=min(rect(wrapper,"wrapper")[1],rect(paint,"paint")[1])
    checks={
        "actual_trusted_pre_receipt_activation":first and inside(orig_target,initial),
        "origin_outside_settled_wrapper_and_paint":outside(ox,oy,wrapper) and outside(ox,oy,paint),
        "settled_fully_painted":num(case["settled_opacity"])>=.98,
        "actual_named_same_painted_receipt_continuation":all(named) and all(positions),
        "no_document_scroll":all(num(e["document_scroll"])==num(origin[0]["document_scroll"]) for e in origin+sequence),
    }
    if exact_token:
        # The boolean node-identity trace alone cannot distinguish a rebound
        # callback. Require precreation token absence and immutable live token
        # throughout each observed native continuation event.
        if any("token" not in e for e in origin+sequence):raise ValueError("actual token observations required")
        token=sequence[0]["token"]
        checks["actual_precreation_and_immutable_continuation_token"]=(all(e["token"] is None for e in origin)
            and isinstance(token,str) and bool(token) and all(e["token"]==token for e in sequence))
    if mode=="reserved":
        checks["stable_actual_reserved_clip"]=stable
        checks["whole_scrollport_before_wrapper_and_paint"]=separated
    return {"label":label,"mode":mode,"pass":all(checks.values()),"checks":checks}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("observations");p.add_argument("--exact-token",action="store_true",help="require actual token observations at every native pointer event");a=p.parse_args()
    try:
        xs=json.load(open(a.observations,encoding="utf-8"))
        if not isinstance(xs,list) or not xs:raise ValueError("nonempty observation list required")
        rows=[evaluate(x,exact_token=a.exact_token) for x in xs]
        if len({r["label"] for r in rows})!=len(rows):raise ValueError("duplicate labels")
        print(json.dumps(rows,indent=2));return 0 if all(r["pass"] for r in rows) else 1
    except (OSError,ValueError,TypeError,KeyError) as e:
        print("INVALID OR INCOMPLETE:",e,file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
