#!/usr/bin/env python3
"""Actual desktop route inventory + local wheel/keyboard reach and footer.
Consumes recorded DOM hit points and native events. Optional initial fit at the
specified height is stricter than usable, genuinely scrollable navigation."""
import argparse,json,sys,math
POINTS={"center":(.5,.5),"left":(.15,.5),"right":(.85,.5),"top":(.5,.15),"bottom":(.5,.85)}
def valid_geom(g,name):
    l,t,r,b=g["rect"];cl,ct,cr,cb=g["clip"]
    if not all(type(x) in (int,float) and math.isfinite(x) for x in (l,t,r,b,cl,ct,cr,cb)):return False
    if not (cl-.5<=l<r<=cr+.5 and ct-.5<=t<b<=cb+.5 and g["whole"] is True):return False
    seen=set()
    for x in g["hits"]:
        k=x["point"]
        if k not in POINTS or k in seen or not x["hit"] or x["actual"]!=name:return False
        seen.add(k);u,v=POINTS[k]
        if max(abs(x["x"]-(l+(r-l)*u)),abs(x["y"]-(t+(b-t)*v)))>.75:return False
    return seen==set(POINTS)
def native_pointer(events,g,name):
    if len(events)!=3:return False
    center=next(x for x in g["hits"] if x["point"]=="center")
    return all(e["type"]==k and e["trusted"] is True and e.get("target")==name and max(abs(e["x"]-center["x"]),abs(e["y"]-center["y"]))<=1.5 for e,k in zip(events,("pointerdown","pointerup","click")))
def keyboard(events,key):
    return any(e.get("type")=="keydown" and e.get("key")==key and e.get("trusted") is True for e in events)
def evaluate(row,plan):
    routes=plan["routes"];names=set(routes);footer=plan["footer"];h=row["height"]
    initial={i["name"]:i for i in row["initial"]}
    initial_fit=set(initial)==names and len(row["initial"])==len(names) and all(valid_geom(g,"/"+n) for n,g in initial.items())
    pointer={x["name"]:x for x in row["pointer"]}
    def pointer_ok(n,x):
        w=x.get("wheel");wheel_ok=w is None or (w["before"]["local"]!=w["after"]["local"] and w["before"]["page"]==w["after"]["page"] and any(e["type"]=="wheel" and e["trusted"] is True and e["owner"]=="sidebar-content" and e["delta"]!=0 for e in w["events"]))
        return wheel_ok and valid_geom(x["g"],"/"+n) and native_pointer(x["events"],x["g"],"/"+n) and x["actual"]==routes[n] and x["active"]=="true"
    pointer_pass=set(pointer)==names and len(row["pointer"])==len(names) and all(pointer_ok(n,x) for n,x in pointer.items())
    kb=row["keyboard"];keyboard_pass=[x["name"] for x in kb]==list(routes) and all(x["g"]["focus"] is True and valid_geom(x["g"],"/"+x["name"]) and keyboard(x["events"],"Tab") and x["scroll"]["page"]==0 for x in kb) and keyboard(row["keyboardEnter"],"Enter") and row["keyboardSettings"]==routes[plan["keyboard_destination"]]
    f=row["footer"];footer_pass=valid_geom(f["g"],footer) and any(e["type"]=="pointerdown" and e["trusted"] is True and e["target"]==footer for e in f["events"]) and row["accountVisible"] and row["accountReturn"] and row["footerKeyboard"]["focus"] is True and valid_geom(row["footerKeyboard"],footer) and keyboard(row["footerEnter"],"Enter") and row["keyboardAccountOpen"] and row["keyboardAccountReturn"]
    checks={"initial_fit_when_required":h not in plan.get("initial_fit_heights",[]) or initial_fit,"all_exact_route_pointer_actions":pointer_pass,"natural_tab_and_enter":keyboard_pass,"account_footer_physical_keyboard_and_return":footer_pass,"no_document_scroll_or_errors":row["finalScroll"]["page"]==0 and not row["errors"] and not row.get("error")}
    return {"pass":all(checks.values()),"checks":checks,"initial_fit":initial_fit}
def matrix(rows,plan):
    expected={(w,h,dark,m) for w in plan["widths"] for h in plan["heights"] for dark in (False,True) for m in ("no-preference","reduce")};seen=set();out=[]
    for x in rows:
        k=(x["width"],x["height"],x["dark"],x["motion"])
        if k in seen or k not in expected:raise ValueError("duplicate or unexpected profile")
        seen.add(k)
        try:r=evaluate(x,plan)
        except (KeyError,TypeError,ValueError,IndexError) as e:r={"pass":False,"reason":str(e)}
        out.append({"profile":list(k),**r})
    return {"required":len(expected),"verified":sum(x["pass"] for x in out),"missing":[list(x) for x in sorted(expected-seen)],"results":out,"pass":seen==expected and all(x["pass"] for x in out)}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("observations");p.add_argument("plan");a=p.parse_args()
    try:
        r=matrix(json.load(open(a.observations,encoding="utf8")),json.load(open(a.plan,encoding="utf8")));print(json.dumps(r,indent=2));return 0 if r["pass"] else 1
    except (OSError,KeyError,ValueError,TypeError) as e:print("INVALID:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
