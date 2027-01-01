#!/usr/bin/env python3
"""Check a routine unchanged Save at its actual operation-produced scroll position.

Records: label, expected_status, expected_action, before/reload/after complete
authority, initial_status/initial_generation, actual role/text/generation,
status rect + effective clip + viewport + actual glyph rects with hit booleans,
actual local offset/page, observed trusted pointerdown/up/click with target
name and offsets, and errors. Capture real DOM Range rectangles for every line
of the status text and its point hit; mere DOM presence or isVisible is not
enough. This narrow pointer observation gate does not establish keyboard
navigation, announcements by assistive technology, or complete application QA.
"""
import argparse,json,math,sys

def rect(x):
    r=tuple(x[k] for k in ("left","top","right","bottom"))
    if not all(type(v) in (int,float) and math.isfinite(v) for v in r) or r[2]<=r[0] or r[3]<=r[1]:
        raise ValueError("positive finite observed rectangle required")
    return r

def contained(x,b,tolerance=.5):
    l,t,r,d=rect(x);bl,bt,br,bd=rect(b)
    return l>=bl-tolerance and t>=bt-tolerance and r<=br+tolerance and d<=bd+tolerance

def exact(a,b): return json.dumps(a,sort_keys=True,separators=(",",":"),allow_nan=False)==json.dumps(b,sort_keys=True,separators=(",",":"),allow_nan=False)

def evaluate(c):
    label=c["label"]; name=c["expected_action"]; expected=c["expected_status"]
    if not all(isinstance(x,str) and x.strip() for x in (label,name,expected)):raise ValueError("predeclared labels required")
    x=c["actual"]; events=c["events"]; glyphs=x["glyphs"]
    if not isinstance(events,list) or not isinstance(glyphs,list) or not glyphs:
        raise ValueError("observed actions and actual nonempty text glyph rectangles required")
    for v in [x["offset"],x["page"]]+[e[k] for e in events for k in ("offset","page")]:
        if type(v) not in (int,float) or not math.isfinite(v):raise ValueError("finite observed scroll offsets required")
    if not isinstance(c["before"],dict) or not c["before"]:raise ValueError("nonempty actual confirmed authority required")
    checks={
        "actual_named_pointer_activation": [e["type"] for e in events]==["pointerdown","pointerup","click"] and all(e["trusted"] is True and e["name"]==name for e in events),
        "unchanged_complete_authority":exact(c["before"],c["reload"]) and exact(c["reload"],c["after"]),
        "fresh_accessible_status":x["role"] in ("status","alert") and x["text"]==expected and c["initial_status"]!=expected and x["generation"]!=c["initial_generation"] and bool(x["generation"]),
        "entire_status_within_actual_clip_and_viewport": contained(x["rect"],x["clip"]) and contained(x["rect"],x["viewport"]),
        "actual_text_glyphs_visible_and_hit": all(contained(g,x["rect"]) and contained(g,x["clip"]) and contained(g,x["viewport"]) and g["hit"] is True for g in glyphs),
        "natural_operation_produced_scroll":bool(events) and all(e["offset"]==x["offset"] and e["page"]==x["page"] for e in events),
        "no_uncaught_error":c["errors"]==[],
    }
    return {"label":label,"pass":all(checks.values()),"checks":checks}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("observations");a=p.parse_args()
    try:
        with open(a.observations,encoding="utf8") as f: xs=json.load(f)
        if not isinstance(xs,list) or not xs:raise ValueError("nonempty list required")
        r=[evaluate(c) for c in xs]
        if len({x["label"] for x in r})!=len(r):raise ValueError("duplicate labels")
        print(json.dumps(r,indent=2));return 0 if all(x["pass"] for x in r) else 1
    except (ValueError,TypeError,KeyError,IndexError,OSError) as e:
        print("INVALID OR INCOMPLETE:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
