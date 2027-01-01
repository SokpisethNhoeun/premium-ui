#!/usr/bin/env python3
"""Narrow source/compiled-style gate for the bundled direct committed Select recipe.

Predeclare actual application function, direct maintained Select import graph and
its unique trigger. This does not prove branch acceptance, controlled-label
correctness, live CSS, open modality, focus, or first physical click eligibility.
Other maintained compositions require equivalent source and rendered evidence.
"""
import argparse
import json
import re
from pathlib import Path
from check_component_preflight import source_path, without_comments, jsx_opening_tags
from check_committed_overlay_binding import attr

IDENT=r"[A-Za-z_$][\w$]*"

def import_target(root,caller,imp,alias_root=None):
    if imp.startswith(("./","../")):
        return (caller.parent/imp).resolve()
    if imp.startswith("@/") and alias_root is not None:
        alias=source_path(root,alias_root)
        expected=(str(alias.relative_to(root))+"/*").removeprefix("./")
        config=json.loads((root/"tsconfig.json").read_text())
        found=config.get("compilerOptions",{}).get("paths",{}).get("@/*",[])
        if not isinstance(found,list) or [x.removeprefix("./") for x in found]!=[expected]:
            raise ValueError("declared alias is not unique actual tsconfig mapping")
        return (alias/imp[2:]).resolve()
    raise ValueError("unresolved import alias; use explicit equivalent manual trace")

def named_import(text,imp,names):
    matches=re.findall(r"\bimport\s*\{([^}]*)\}\s*from\s*(['\"])"+re.escape(imp)+r"\2",text,re.S)
    return any(set(names)<={x.strip() for x in keys.split(",")} for keys,_ in matches)

def function_slice(text,name):
    # Direct named top-level declaration only. Stop at next top-level function.
    starts=list(re.finditer(r"(?m)^\s*(?:export\s+)?(?:default\s+)?function\s+("+IDENT+r")\s*\(",text))
    selected=[i for i,m in enumerate(starts) if m.group(1)==name]
    if len(selected)!=1:raise ValueError("exact direct named caller function required")
    i=selected[0];return text[starts[i].start():starts[i+1].start() if i+1<len(starts) else len(text)]

def evaluate(root,row):
    required={"caller","function","trigger_testid","owner","owner_import","hook","hook_import"}
    if not isinstance(row,dict) or not required <=set(row) or not set(row)<=required|{"alias_root"}:
        raise ValueError("binding requires actual caller/function/trigger_testid/owner and hook import paths")
    if not all(isinstance(v,str) and v.strip() for v in row.values()):raise ValueError("nonempty string binding fields required")
    caller=source_path(root,row["caller"]);owner=source_path(root,row["owner"]);hook=source_path(root,row["hook"])
    t=without_comments(caller.read_text());o=without_comments(owner.read_text());h=without_comments(hook.read_text()) if hook.is_file() else "";errors=[]
    for key,path,names in [("owner_import",owner,("Select","SelectTrigger","SelectValue","SelectContent")),("hook_import",hook,("useCommittedSelect",))]:
        imp=row[key]
        if import_target(root,caller,imp,row.get("alias_root"))!=path.with_suffix("").resolve():errors.append(key+" does not map to declared actual source")
        if not named_import(t,imp,names):errors.append(key+" lacks direct named imports")
    if not re.search(r"\bexport\s+function\s+useCommittedSelect\s*\(",h) or "\"premium-select-committed\"" not in h:
        errors.append("actual hook is not the expected bundled marker-producing recipe")
    section=function_slice(t,row["function"])
    roots=jsx_opening_tags(section,"Select");triggers=jsx_opening_tags(section,"SelectTrigger");contents=jsx_opening_tags(section,"SelectContent")
    if len(roots)!=1 or len(triggers)!=1 or len(contents)!=1:
        return errors+["require one direct Select root, trigger and Content in the named application function"]
    r,tr,c=roots[0],triggers[0],contents[0]
    if attr(tr,"data-testid")!=row["trigger_testid"]:errors.append("named trigger identity mismatch")
    matches=re.findall(r"\bconst\s+("+IDENT+r")\s*=\s*useCommittedSelect\s*\(\s*\)",section)
    if len(matches)!=1:return errors+["one actual owner-local hook invocation required"]
    name=matches[0]
    open_expr=attr(r,"onOpenChange") or ""
    commit_expr=attr(r,"onValueChange") or ""
    class_expr=attr(c,"className") or ""
    # Support direct member or composed inline handlers with member call; do
    # not claim branch correctness from a lexical match.
    if not attr(r,"value"):errors.append("actual Select lacks controlled value")
    if not re.search(r"\b"+re.escape(name)+r"\.onOpenChange\b",open_expr):errors.append("actual root does not bind same hook open lifecycle")
    if not re.search(r"\b"+re.escape(name)+r"\.markCommitted\s*\(",commit_expr):errors.append("actual root does not invoke same hook in accepted-value handler")
    if not re.search(r"\b"+re.escape(name)+r"\.contentClassName\b",class_expr):errors.append("actual Content lacks same hook marker binding")
    if attr(c,"data-slot") not in (None,"select-content"):errors.append("caller changes actual Content slot")
    # Explicit nonempty child protects against inferred labels briefly absent
    # when presence retires; runtime still must verify exact label/domain.
    vals=jsx_opening_tags(section,"SelectValue")
    if len(vals)!=1 or vals[0].endswith("/>") or not re.search(r"<SelectValue(?=[\s>])[^<>]*>\s*[^<\s].*?</SelectValue\s*>",section,re.S):
        errors.append("explicit controlled SelectValue child required; verify live label")
    tags=jsx_opening_tags(o,"SelectPrimitive.Content")
    if len(tags)!=1 or attr(tags[0],"data-slot")!="select-content" or not re.search(r"\bclassName\b",attr(tags[0],"className") or ""):
        errors.append("actual maintained Content wrapper lacks expected slot or className forwarding")
    return errors

def style_errors(root,layout,entry,adapter,built):
    l=source_path(root,layout);e=source_path(root,entry);a=source_path(root,adapter);errors=[]
    imports=re.findall(r"\bimport\s*(['\"])([^'\"]+\.css)\1",without_comments(l.read_text()))
    if not any(imp.startswith(".") and (l.parent/imp).resolve()==e for _,imp in imports):
        errors.append("declared layout lacks actual local CSS entry import")
    imports=re.findall(r"@import\s*(['\"])([^'\"]+)\1",without_comments(e.read_text()))
    if not any(imp.startswith(".") and (e.parent/imp).resolve()==a for _,imp in imports):
        errors.append("actual CSS entry lacks direct committed-select adapter import")
    def rule(text):
        match=re.search(r"\.premium-select-committed\s*\[data-slot\s*=\s*['\"]?select-content['\"]?\]\s*\[data-state\s*=\s*['\"]?closed['\"]?\]\s*\{([^{}]+)\}",text)
        return bool(match and re.search(r"\banimation\s*:\s*none\s*!important",match[1]) and re.search(r"\btransition\s*:\s*none\s*!important",match[1]))
    if not a.is_file() or not rule(a.read_text()):errors.append("actual local adapter lacks closed-only animation and transition retirement")
    if built and not rule("\n".join(source_path(root,x).read_text() for x in built)):
        errors.append("actual emitted CSS lacks closed-only animation and transition retirement")
    return errors

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("project",type=Path);p.add_argument("bindings",type=Path)
    p.add_argument("--layout",required=True);p.add_argument("--entry",required=True);p.add_argument("--adapter",required=True);p.add_argument("--built-css",action="append",default=[]);args=p.parse_args()
    try:
        root=args.project.resolve();rows=json.loads(args.bindings.read_text())
        if not isinstance(rows,list) or not rows:raise ValueError("nonempty explicit binding list required")
        identities=[(x["caller"],x["function"],x["trigger_testid"]) for x in rows]
        if len(set(identities))!=len(identities):raise ValueError("duplicate owner binding")
        results=[{"binding":r,"errors":evaluate(root,r)} for r in rows]
        style=style_errors(root,args.layout,args.entry,args.adapter,args.built_css)
        print(json.dumps({"bindings":results,"css_errors":style,"scope":"lexical direct caller and style only; actual branch, pointer, focus and semantic QA required"},indent=2))
        return 1 if style or any(x["errors"] for x in results) else 0
    except (ValueError,KeyError,TypeError,OSError) as exc:
        print("INVALID:",exc);return 2
if __name__=="__main__":raise SystemExit(main())
