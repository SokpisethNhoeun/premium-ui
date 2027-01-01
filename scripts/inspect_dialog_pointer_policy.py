#!/usr/bin/env python3
"""Report the actually installed Radix Dialog modal pointer-lock policy.

Narrow read-only diagnostic for inspected ESM dist shape. Pass the package
directory resolved by the actual app's Dialog import graph, not a registry
version or another app's dependency. No package code is executed or edited.
A known open-bound policy is not proof of first-frame interactivity, focus,
nested modality or real owner release. Unknown means inspect source manually.
"""
import argparse,json,re,sys
from pathlib import Path
def inspect_source(source):
    a=source.find("var DialogContentModal")
    b=source.find("var DialogContentNonModal",a) if a>=0 else -1
    if a<0 or b<=a:return "unknown"
    body=source[a:b]
    p=re.findall(r"\bdisableOutsidePointerEvents\s*:\s*([^,}\n]+)",body)
    if len(p)!=1:return "unknown"
    value=p[0].strip()
    if value=="true":return "retained-until-modal-content-unmount"
    if value=="context.open":return "bound-to-open-state"
    return "unknown"
def inspect(package):
    p=Path(package);meta=json.loads((p/"package.json").read_text(encoding="utf-8"))
    if meta.get("name")!="@radix-ui/react-dialog" or not isinstance(meta.get("version"),str):raise ValueError("actual @radix-ui/react-dialog package required")
    s=(p/"dist/index.mjs").read_text(encoding="utf-8")
    return {"package":meta["name"],"version":meta["version"],"policy":inspect_source(s),"scope":"lexical installed modal implementation; actual browser ownership still required"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("package_dirs",nargs="+");p.add_argument("--require-open-bound",action="store_true");a=p.parse_args()
    try:
        rows=[inspect(d) for d in a.package_dirs];print(json.dumps(rows,indent=2))
        if any(r["policy"]=="unknown" for r in rows):return 2
        return 1 if a.require_open_bound and any(r["policy"]!="bound-to-open-state" for r in rows) else 0
    except (OSError,ValueError,TypeError) as e:print("INVALID:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
