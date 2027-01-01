#!/usr/bin/env python3
"""Diagnostic for product section layout leaking onto the actual Sileo SECTION viewport.

Supply CSSOM matches and actual rendered owner rectangle (not computed from
source-only assumptions). This narrow diagnostic is not a position or paint gate;
other selectors, blocked CSSOM, inherited values and geometry still need review.
"""
import argparse,json,re,sys
from pathlib import Path

LAYOUT=re.compile(r"(?:^|;)\s*(?:(?:min-|max-)?(?:width|height|inline-size|block-size)|margin(?:-[\w-]+)?|padding(?:-[\w-]+)?|position|inset(?:-[\w-]+)?|top|bottom|left|right)\s*:",re.I)
def evaluate(case):
    if case["tag"]!="SECTION" or case["matchesSection"] is not True or "data-sileo-viewport" not in case["attributes"]:
        raise ValueError("actual Sileo SECTION owner required")
    r=case["rect"]
    if not all(isinstance(r[k],(int,float)) and r[k]>0 for k in ("height","width")):
        raise ValueError("actual nonempty rendered owner required")
    groups=case["rules"]
    if not isinstance(groups,list) or not groups:
        raise ValueError("actual matched CSSOM groups required")
    matches=[]
    for g in groups:
        for selector,declarations in g["rules"]:
            # Exact unqualified section branch only; other selectors require
            # manual owner review. Avoid rejecting benign universal box-sizing.
            if "section" in [s.strip().lower() for s in selector.split(",")] and LAYOUT.search(declarations):
                matches.append({"selector":selector,"declarations":declarations,"stylesheet":g.get("href")})
    return {"pass":not matches,"owner_height":r["height"],"owner_width":r["width"],"global_section_layout_matches":matches,
            "scope":"actual unqualified section layout selector only; verify real painted receipt and physical targets separately"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("observations",nargs="+");a=p.parse_args()
    try:
        rows=[dict(file=Path(f).name,**evaluate(json.load(open(f,encoding="utf-8")))) for f in a.observations]
        print(json.dumps(rows,indent=2));return 0 if all(r["pass"] for r in rows) else 1
    except (ValueError,KeyError,TypeError,OSError,IndexError) as e:
        print("INVALID OR INCOMPLETE:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
