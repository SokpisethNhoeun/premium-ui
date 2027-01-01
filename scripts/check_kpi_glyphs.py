#!/usr/bin/env python3
"""Check actual rendered KPI text Range geometry, not computed line-box assumptions.

Cases contain loaded cards grouped by their actual visual row. Measure real
Range.getClientRects() for label/value/caption, actual card box, and
predeclared minimum block gap and peer value-top alignment tolerance. This is
a narrow geometry supplement, not glyph raster contrast or scroll-access QA.
"""
import argparse,json,sys
from check_geometry import number,rect

def evaluate(case):
    keys={"name","cards","min_gap","peer_tolerance"}
    if not isinstance(case,dict) or not keys<=set(case) or not set(case)<=keys|{"tolerance"}:
        raise ValueError("named KPI case with actual cards and thresholds required")
    n=case["name"]
    if not isinstance(n,str) or not n.strip():raise ValueError("nonempty name required")
    tol=number(case.get("tolerance",0),n+".tolerance",0)
    gap=number(case["min_gap"],n+".min_gap",0)
    peer=number(case["peer_tolerance"],n+".peer_tolerance",0)
    if not isinstance(case["cards"],list) or not case["cards"]:raise ValueError("nonempty loaded card observations required")
    ids=set();results=[];groups={}
    for c in case["cards"]:
        if not isinstance(c,dict) or set(c)!={"id","row","card","label","value","caption"}:raise ValueError("actual card id/row/card/label/value/caption required")
        cid,row=c["id"],c["row"]
        if not all(isinstance(x,str) and x.strip() for x in (cid,row)) or cid in ids:raise ValueError("distinct cards and visual row name required")
        ids.add(cid);box=rect(c["card"],n+"."+cid+".card")
        errs=[];fields={}
        for key in ("label","value","caption"):
            f=c[key]
            if not isinstance(f,dict) or set(f)!={"text","rects"} or not isinstance(f["text"],str) or not f["text"].strip() or not isinstance(f["rects"],list) or not f["rects"]:
                raise ValueError(cid+": actual nonempty "+key+" text and Range rects required")
            rs=[rect(z,n+"."+cid+"."+key) for z in f["rects"]]
            if any(max(box[0]-l,box[1]-t,r-box[2],b-box[3],0)>tol for l,t,r,b in rs):errs.append(key+" escapes card")
            fields[key]=(min(z[1] for z in rs),max(z[3] for z in rs))
        gaps=(fields["value"][0]-fields["label"][1],fields["caption"][0]-fields["value"][1])
        if min(gaps)<gap-tol:errs.append("label/value/caption Range separation insufficient")
        groups.setdefault(row,[]).append((cid,box[1],fields["value"][0]))
        results.append({"id":cid,"gaps":gaps,"errors":errs})
    peer_errors=[]
    # Do not split a visible aligned row into arbitrary one-card peer groups.
    actual_rows=[(row,entry[1]) for row,members in groups.items() for entry in members]
    if any(a!=b and abs(at-bt)<=peer+tol for i,(a,at) in enumerate(actual_rows) for b,bt in actual_rows[i+1:]):
        raise ValueError("cards sharing observed visual top must share peer row")
    for row,members in groups.items():
        card_tops=[m[1] for m in members];values=[m[2] for m in members]
        # A caller cannot use same row name to compare cards that were not
        # actually in one visual row; require observed row top agreement.
        if max(card_tops)-min(card_tops)>peer+tol:raise ValueError("declared peer row has differing visual top positions: "+row)
        if max(values)-min(values)>peer+tol:peer_errors.append({"row":row,"value_top_delta":max(values)-min(values)})
    return {"name":n,"pass":not peer_errors and all(not r["errors"] for r in results),"cards":results,"peer_errors":peer_errors}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("input");a=p.parse_args()
    try:
        with open(a.input,encoding="utf-8") as f:cases=json.load(f)
        if not isinstance(cases,list) or not cases:raise ValueError("nonempty cases required")
        if len({c.get("name") for c in cases})!=len(cases):raise ValueError("distinct case names required")
        result=[evaluate(c) for c in cases]
        print(json.dumps({"passed":sum(c["pass"] for c in result),"total":len(result),"cases":result},indent=2))
        return 0 if all(c["pass"] for c in result) else 1
    except (OSError,ValueError,TypeError,KeyError,AttributeError) as e:print("INVALID:",e);return 2
if __name__=="__main__":raise SystemExit(main())
