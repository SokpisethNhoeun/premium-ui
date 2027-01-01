#!/usr/bin/env python3
"""Lexical preflight for the compatible useRouteFocusHandoff guard caller.
Require actual direct import, invocation, named begin owner, exact current
heading commit and generation release in the actual old Content callback.
This is not proof of runtime order or focus correctness; dynamic or alternative
owners need explicit equivalent source and physical accepted-route evidence.
"""
import argparse,json,re
from pathlib import Path
from check_component_preflight import source_path,without_comments,jsx_opening_tags
from check_committed_overlay_binding import attr

def identifier(s):return isinstance(s,str) and bool(re.fullmatch(r"[A-Za-z_$][\w$]*",s))

def calls(text,name):
    # Balanced, quote-aware direct call extraction; not a JS parser.
    out=[]
    for m in re.finditer(r"(?<![\w$.])"+re.escape(name)+r"\s*\(",text):
        start=m.end();depth=1;quote=None;escaped=False
        for i in range(start,len(text)):
            c=text[i]
            if quote:
                if escaped:escaped=False
                elif c=="\\":escaped=True
                elif c==quote:quote=None
            elif c in ("'","\x22","`"):quote=c
            elif c=="(":depth+=1
            elif c==")":
                depth-=1
                if depth==0:out.append(text[start:i]);break
    return out

def evaluate(root,row):
    if not isinstance(row,dict) or not {"source","hook_source","hook_import","binding","content_ref","heading_ref"}<=set(row) or not set(row)<={"source","hook_source","hook_import","binding","content_ref","heading_ref","alias_root"}:raise ValueError("binding requires source, hook_source, hook_import, binding, content_ref, heading_ref")
    src=source_path(root,row["source"]);hook=source_path(root,row["hook_source"]);imp=row["hook_import"]
    b,c,h=(row[k] for k in ("binding","content_ref","heading_ref"))
    if not all(identifier(x) for x in (b,c,h)):raise ValueError("binding and refs must be static identifiers")
    if not isinstance(imp,str):raise ValueError("hook_import must be a string")
    if imp.startswith(("./","../")):
        mapped=(src.parent/imp).resolve()
    elif imp.startswith("@/") and "alias_root" in row:
        alias=source_path(root,row["alias_root"])
        config=json.loads((root/"tsconfig.json").read_text())
        expected=(str(alias.relative_to(root))+"/*").removeprefix("./")
        found=config.get("compilerOptions",{}).get("paths",{}).get("@/*",[])
        if not isinstance(found,list) or [x.removeprefix("./") for x in found]!=[expected]:return ["declared alias root is not the actual unique tsconfig mapping"]
        mapped=(alias/imp[2:]).resolve()
    else:return ["alternate alias requires manual actual source mapping"]
    if mapped!=hook.with_suffix("").resolve():return ["import does not map to named hook file"]
    if not src.is_file() or not hook.is_file():return ["actual caller or hook source absent"]
    t=without_comments(src.read_text());errors=[]
    hook_text=without_comments(hook.read_text())
    if re.search(r"from\s*(['\"])\./route-release-barrier\1",hook_text):
        barrier=hook.parent/"route-release-barrier.ts"
        if not barrier.is_file() or not re.search(r"export\s+function\s+createRouteReleaseBarrier\s*\(",without_comments(barrier.read_text())):
            errors.append("named route-release-barrier sibling dependency missing or unbound")
    im=re.findall(r"\bimport\s*\{([^}]*)\}\s*from\s*(['\"])"+re.escape(imp)+r"\2",t,re.S)
    if not any("useRouteFocusHandoff" in [x.strip() for x in names.split(",")] for names,_ in im):
        errors.append("actual named useRouteFocusHandoff import missing")
    if not re.search(r"\b(?:const|let)\s+"+re.escape(b)+r"\s*=\s*useRouteFocusHandoff\s*\(",t):
        errors.append("actual persistent hook binding not invoked")
    begin=calls(t,b+".begin")
    if not any(re.search(r"\bowners\s*:",x) and re.search(r"\belement\s*:\s*"+re.escape(c)+r"\.current\b",x) and re.search(r"\bdestination\s*:",x) for x in begin):
        errors.append("begin missing actual named departing Content owner ref and destination")
    if not any(re.search(r"(?<![\w$])"+re.escape(h)+r"\.current\b",x) for x in calls(t,b+".commit")):
        errors.append("commit missing exact current heading ref")
    content=[tag for tag in jsx_opening_tags(t,"DialogContent") if attr(tag,"ref")==c]
    if len(content)!=1:errors.append("expected a unique actual DialogContent named ref")
    else:
        handler=attr(content[0],"onCloseAutoFocus") or ""
        if not calls(handler,b+".release") or not re.search(r"\.preventDefault\s*\(",handler):
            errors.append("actual Content close callback lacks generation release and prevented stale default focus")
    return errors

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("project",type=Path);p.add_argument("bindings",type=Path);a=p.parse_args()
    try:
        root=a.project.resolve();rows=json.loads(a.bindings.read_text())
        if not isinstance(rows,list) or not rows:raise ValueError("nonempty named bindings required")
        results=[{"binding":r,"errors":evaluate(root,r)} for r in rows]
        print(json.dumps({"bindings":results,"scope":"lexical only; actual accepted H1 and foreground-input evidence required"},indent=2));return 1 if any(r["errors"] for r in results) else 0
    except (OSError,ValueError,TypeError) as e:
        print("INVALID:",e);return 2
if __name__=="__main__":raise SystemExit(main())
