#!/usr/bin/env python3
"""Narrow actual literal range owner + emitted inset-center recipe diagnostic.
It accepts the supported named DialogContent or direct Radix Dialog.Content.
This is not a DOM/cascade proof; physically measure its actual rect and popup."""
import argparse,re,sys
from pathlib import Path
from check_component_preflight import without_comments,jsx_opening_tags

def evaluate(source,css,shadcn_default=False):
    src=without_comments(source);errors=[];owners=[]
    for tag in ("DialogContent","Dialog.Content"):
        for t in jsx_opening_tags(src,tag):
            m=re.search(r"\bclassName\s*=\s*(['\"])(.*?)\1",t,re.S)
            if m and "premium-range-inset-center" in m[2].split():
                owners.append((tag,t,m[2].split()))
    if len(owners)!=1:return ["exactly one actual literal inset-centered Dialog owner required"]
    tag,t,tokens=owners[0]
    if "premium-range-dialog-owner" not in tokens or "premium-range-short-top" in tokens:errors.append("require range owner and do not combine translate-based short-top centering")
    if shadcn_default and (tag!="DialogContent" or not {"translate-x-0","translate-y-0"}<=set(tokens)):
        errors.append("canonical shadcn default axis utilities require explicit neutral caller classes")
    if tag=="Dialog.Content":
        if not re.search(r"\bimport\s*\{[^{}]*\bDialog\b[^{}]*\}\s*from\s*['\"]radix-ui['\"]",src):errors.append("direct actual maintained Radix Dialog import required")
        if not re.search(r"\bdata-slot\s*=\s*['\"]dialog-content['\"]",t):errors.append("direct actual data-slot=dialog-content required")
    # CSS optimizer may safely emit none or translate(0), but the explicit
    # recipe must not emit a residual half-width translate or omit inset.
    selector=r"\.premium-range-dialog-owner\.premium-range-inset-center\s*\[data-slot\s*=\s*['\"]?dialog-content['\"]?\]"
    rules=re.findall(selector+r"\s*\{([^{}]+)\}",without_comments(css))
    if len(rules)!=1:return errors+["single actual emitted inset-centered owner rule required"]
    values={}
    for item in rules[0].split(";"):
        if ":" in item:
            k,v=item.split(":",1);values[k.strip()]=v.strip()
    if values.get("position")!="fixed" or values.get("left") not in ("0","0px") or values.get("right") not in ("0","0px") or values.get("margin-inline")!="auto" or not values.get("width"):
        errors.append("actual emitted rule lacks fixed symmetric inset, auto inline margin or width")
    if values.get("transform") not in ("none","translate(0)","translate(0px)","translate(0,0)") or values.get("translate","none").replace("!important","").strip() not in ("none","0","0px","0 0","0px 0px"):
        errors.append("actual emitted rule has residual non-neutral transform or translate")
    if shadcn_default and not re.search(r"translate\s*:\s*none\s*!important",rules[0]):errors.append("canonical shadcn default requires independent emitted neutral translate override")
    return errors

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--source",required=True,type=Path);p.add_argument("--compiled",required=True,type=Path,nargs="+");p.add_argument("--shadcn-default",action="store_true",help="canonical default DialogContent with existing axis translation utilities");a=p.parse_args()
    try:
        errors=evaluate(a.source.read_text(),"\n".join(f.read_text() for f in a.compiled),a.shadcn_default)
        if errors:print("\n".join("FAIL: "+e for e in errors));return 1
        print("PASS: explicit literal owner and emitted inset center; actual viewport and portal geometry still mandatory.");return 0
    except (OSError,ValueError) as e:print(e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
