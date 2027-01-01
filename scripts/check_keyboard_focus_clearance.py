#!/usr/bin/env python3
"""Check selected actual external CSS-outline focus and activation evidence.

This is a geometry and semantic checker, not a browser recorder, a screenshot
contrast audit, or proof of all keyboard paths. Use actual computed outer
outline width/offset for this simple case, not guessed ring pixels. For inset
or custom ring designs separately measure their visible painted geometry.
"""
import argparse,json,sys
from check_geometry import checks,number,rect


def evaluate(c):
    needed={"name","viewport","clip","target","outline","obstructions","expected_target",
            "focused_target","focus_visible","outline_style","hits","sample_mode",
            "tab_event","activation_event","expected_result","actual_result",
            "page_before","page_after","local_before","local_after","scripted_scroll"}
    if not isinstance(c,dict) or not needed<=set(c) or not set(c)<=needed|{"tolerance"}:
        raise ValueError("complete explicit keyboard focus observations required")
    name=c["name"]
    if not isinstance(name,str) or not name.strip():raise ValueError("named case required")
    for key in ("expected_target","focused_target","outline_style","expected_result","actual_result"):
        if not isinstance(c[key],str) or not c[key].strip():raise ValueError("nonempty observed "+key+" required")
    for key in ("focus_visible","scripted_scroll"):
        if not isinstance(c[key],bool):raise ValueError("actual boolean "+key+" required")
    tol=number(c.get("tolerance",0),name+".tolerance",0)
    geo={k:c[k] for k in ("name","viewport","clip","target","expected_target","hits","sample_mode")}
    geo.update(kind="interactive-clip",tolerance=tol)
    _,target_pass,details=checks([geo])[0]
    outline=rect(c["outline"],name+".outline")
    target=rect(c["target"],name+".target")
    clip=rect(c["clip"],name+".clip")
    def escape(inner,outer):
        return max(0,outer[0]-inner[0],outer[1]-inner[1],inner[2]-outer[2],inner[3]-outer[3])
    if any(out>=inside for out,inside in zip(outline[:2],target[:2])) or any(out<=inside for out,inside in zip(outline[2:],target[2:])):
        raise ValueError("external outline bounding box must extend around the target")
    if not isinstance(c["obstructions"],list):raise ValueError("list actual relevant painted author-created obstructions (empty if none)")
    intersects=[]
    for i,o in enumerate(c["obstructions"]):
        if not isinstance(o,dict) or set(o)!={"name","rect"} or not isinstance(o["name"],str) or not o["name"].strip():
            raise ValueError("named actual obstruction rectangle required")
        l,t,r,b=rect(o["rect"],name+".obstruction"+str(i))
        if min(r,outline[2])-max(l,outline[0])>tol and min(b,outline[3])-max(t,outline[1])>tol:intersects.append(o["name"])
    tb,act=c["tab_event"],c["activation_event"]
    for e,k in [(tb,"tab"),(act,"activation")]:
        if not isinstance(e,dict) or set(e)!={"key","trusted","target","time_ms"} or not isinstance(e["trusted"],bool) or not isinstance(e["target"],str) or not e["target"].strip():
            raise ValueError("actual named trusted key event required: "+k)
        number(e["time_ms"],name+"."+k+".time_ms")
    if tb["key"]!="Tab" or act["key"] not in ("Enter"," "):raise ValueError("actual Tab and Enter/Space required")
    if tb["time_ms"]>act["time_ms"]:raise ValueError("event order invalid")
    for k in ("page_before","page_after","local_before","local_after"):number(c[k],name+"."+k)
    # Natural focus may intentionally reveal a covered target in the actual
    # page/inner scroll owner. Do not force unchanged offsets in that case.
    errs=[]
    if not target_pass:errs.append(details)
    if escape(outline,clip)>tol:errs.append("external outline clipped")
    if intersects:errs.append("outline/target intersects "+", ".join(intersects))
    if not c["focus_visible"] or c["outline_style"] in ("none","hidden"):errs.append("focus indicator not established")
    if c["focused_target"]!=c["expected_target"]:errs.append("wrong focused action")
    if not tb["trusted"] or not act["trusted"] or act["target"]!=c["expected_target"]:errs.append("missing trusted exact-key action")
    if c["scripted_scroll"]:errs.append("scripted scroll rescue")
    if c["actual_result"]!=c["expected_result"]:errs.append("wrong activation result")
    return {"name":name,"pass":not errs,"errors":errs,"page_scroll":[c["page_before"],c["page_after"]],"local_scroll":[c["local_before"],c["local_after"]]}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("input");a=p.parse_args()
    try:
        with open(a.input,encoding="utf-8") as f:cases=json.load(f)
        if not isinstance(cases,list) or not cases:raise ValueError("nonempty case array required")
        names=[c.get("name") for c in cases]
        if len(set(names))!=len(names):raise ValueError("distinct case names required")
        result=[evaluate(c) for c in cases]
        print(json.dumps({"passed":sum(x["pass"] for x in result),"total":len(result),"cases":result},indent=2))
        return 0 if all(x["pass"] for x in result) else 1
    except (OSError,ValueError,KeyError,TypeError) as e:print("INVALID:",e);return 2
if __name__=="__main__":raise SystemExit(main())
