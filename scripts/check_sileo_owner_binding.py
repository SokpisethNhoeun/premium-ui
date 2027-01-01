#!/usr/bin/env python3
"""Supplemental direct 0.1.6 Toaster/owner stylesheet binding diagnostic.

Supply the real named JSX caller, actual application style entry and actual
browser CSS outputs. Only the bundled literal host and local CSS import graph
are supported; custom equivalent compositions need manual runtime trace.
"""
import argparse,json,re
from pathlib import Path
from check_component_preflight import source_path,without_comments,apparent_imports,jsx_opening_tags

def check(root, caller, entries, outputs):
    root=Path(root).resolve()
    t=without_comments(source_path(root,caller).read_text())
    aliases=[]
    for names in re.findall(r"\bimport\s*\{([^{}]*)\}\s*from\s*['\"]sileo['\"]",t):
        for name in names.split(","):
            m=re.fullmatch(r"\s*Toaster(?:\s+as\s+([\w$]+))?\s*",name)
            if m:aliases.append(m.group(1) or "Toaster")
    tags=[tag for alias in aliases for tag in jsx_opening_tags(t,alias)]
    host_tags=[tag for tag in jsx_opening_tags(t,"div") if re.search(r'\bclassName\s*=\s*["\'][^"\']*\bpremium-feedback-host\b[^"\']*["\']',tag)]
    errors=[]
    if len(tags)!=1 or len(host_tags)!=1:
        errors.append("Need one actual named imported Toaster and literal div.premium-feedback-host; trace other compositions manually")
    else:
        h=t.find(host_tags[0])+len(host_tags[0]);a=t.find(tags[0])
        end=t.find("</div>",h)
        if not (h<=a<end):
            errors.append("Actual Toaster is not directly inside the declared host")
    seen=set();base=False;adapter=False
    def visit(p):
        nonlocal base,adapter
        if p in seen:return
        seen.add(p)
        if not p.is_file():raise ValueError(f"Missing declared stylesheet entry: {p.name}")
        s=without_comments(p.read_text())
        imports=(set(re.findall(r'@import\s+(?:url\(\s*)?["\']([^"\']+)["\']',s)) if p.suffix==".css" else apparent_imports(s))
        if "sileo/styles.css" in imports:base=True
        for imp in imports:
            if not imp.startswith(".") or not imp.endswith(".css"):continue
            q=(p.parent/imp).resolve()
            if not q.is_relative_to(root):raise ValueError("CSS import escapes project")
            if q.name=="sileo-0.1.6.css" and q.is_file():adapter=True
            visit(q)
    if not entries or not outputs:raise ValueError("Declare real style entries and actual browser CSS outputs")
    for e in entries:visit(source_path(root,e))
    if not base:errors.append("Actual entry graph lacks sileo/styles.css")
    if not adapter:errors.append("Actual entry graph lacks imported local sileo-0.1.6.css")
    built=[]
    for e in outputs:
        p=source_path(root,e)
        if p.suffix!=".css":raise ValueError("Declare actual browser CSS outputs")
        built.append(without_comments(p.read_text()))
    css="\n".join(built)
    for role,prop in (("viewport","zoom"),("body","fill"),("pill","fill"),("button","min-height"),("content","opacity")):
        if not re.search(r"\.premium-feedback-host\s+\[data-sileo-"+role+r"\][^{}]*\{[^{}]*\b"+prop+r"\s*:",css):
            # Minifiers merge shared matching selectors in either order.
            if not any(re.search(r"\.premium-feedback-host\s+\[data-sileo-"+role+r"\]",selector) and re.search(r"\b"+prop+r"\s*:",declarations) for selector,declarations in re.findall(r"([^{}]+)\{([^{}]+)\}",css)):
                errors.append(f"Built CSS lacks apparent scoped {role}/{prop} rule")
    return {"pass":not errors,"errors":errors,"scope":"literal direct JSX and source/compiled CSS hints; actual paint, focus, token and pointer runtime checks separate"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("project");p.add_argument("caller");p.add_argument("--entry",action="append",required=True);p.add_argument("--built-css",action="append",required=True);a=p.parse_args()
    try:r=check(a.project,a.caller,a.entry,a.built_css);print(json.dumps(r,indent=2));return 0 if r["pass"] else 1
    except (ValueError,OSError,TypeError) as e:print("INVALID:",e);return 2
if __name__=="__main__":raise SystemExit(main())
