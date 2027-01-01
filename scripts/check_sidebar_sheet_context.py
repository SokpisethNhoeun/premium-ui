#!/usr/bin/env python3
"""Narrow direct JSX mobile Sheet provider-ancestry diagnostic.

For a specific actual maintained SidebarMenuButton caller whose implementation
uses useSidebar unconditionally, inspect the direct Sheet and its named local
menu helper. React context follows the logical component tree through portals,
not the popup's physical DOM placement. This is a lexical supplemental check;
dynamic composition and separate-component providers need manual source and
actual mobile runtime verification. A Sheet using independent plain links
does not need a SidebarProvider for those links.
"""
import argparse,json,re
from pathlib import Path
from check_component_preflight import source_path,without_comments,jsx_opening_tags

def check(path,marker,helper):
    t=without_comments(Path(path).read_text())
    if not marker or not helper:raise ValueError("declare actual SheetContent marker and helper function")
    providers=list(re.finditer(r"<SidebarProvider(?=[\s>])",t))
    ends=list(re.finditer(r"</SidebarProvider\s*>",t))
    if len(providers)!=1 or len(ends)!=1:
        raise ValueError("require one direct SidebarProvider pair or manually trace actual context")
    tags=jsx_opening_tags(t,"SheetContent")
    tags=[x for x in tags if marker in x]
    if len(tags)!=1:raise ValueError("require exact named actual SheetContent caller")
    start=t.find(tags[0]);end=t.find("</SheetContent",start)
    if end<start:raise ValueError("cannot trace direct SheetContent close")
    body=t[start:end]
    if not re.search(r"\b"+re.escape(helper)+r"\s*\(",body):
        raise ValueError("named menu helper not called by actual mobile Sheet")
    # This deliberately traces direct same-file helper, not dynamic components.
    h=re.search(r"\bfunction\s+"+re.escape(helper)+r"\s*\(",t)
    if not h:raise ValueError("named local helper not found")
    # A later, unrelated function must not supply the apparent consumer.
    # Restrict the scan to a directly declared helper with a block body;
    # ambiguous signatures (e.g. object-shaped return types) need a manual trace.
    signature=re.match(r"function\s+"+re.escape(helper)+r"\s*\([^{}]*?\)\s*(?::[^{}=]+)?\s*\{",t[h.start():])
    if not signature:raise ValueError("cannot trace direct named helper block")
    lo=h.start()+signature.end()-1
    depth=0;quote=None;escaped=False;hi=None
    for i in range(lo,len(t)):
        char=t[i]
        if quote:
            if escaped:escaped=False
            elif char=="\\":escaped=True
            elif char==quote:quote=None
            continue
        if char in "\"'`":quote=char
        elif char=="{":depth+=1
        elif char=="}":
            depth-=1
            if depth==0:hi=i;break
    if hi is None:raise ValueError("cannot delimit direct helper block")
    helper_text=t[lo:hi]
    if not jsx_opening_tags(helper_text,"SidebarMenuButton"):
        raise ValueError("actual named helper has no apparent SidebarMenuButton; inspect other owner")
    in_context=providers[0].start()<start<end<ends[0].start()
    return {"pass":in_context,"actual_sheet_inside_provider":in_context,"scope":"lexical direct JSX source only; verify actual opens, no page errors, navigation and focus"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("project",type=Path);p.add_argument("caller");p.add_argument("--sheet-marker",required=True);p.add_argument("--helper",required=True);a=p.parse_args()
    try:
        r=check(source_path(a.project.resolve(),a.caller),a.sheet_marker,a.helper);print(json.dumps(r,indent=2));return 0 if r["pass"] else 1
    except (OSError,ValueError,TypeError) as e:print("INVALID:",e);return 2
if __name__=="__main__":raise SystemExit(main())
