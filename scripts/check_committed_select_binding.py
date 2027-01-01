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
    starts=list(re.finditer(r"(?m)^([ \t]*)(?:export\s+)?(?:default\s+)?function\s+("+IDENT+r")\s*\(",text))
    selected=[i for i,m in enumerate(starts) if m.group(2)==name]
    if len(selected)!=1:raise ValueError("exact direct named caller function required")
    i=selected[0];level=len(starts[i].group(1).expandtabs(4))
    if any(len(m.group(1).expandtabs(4))<level for m in starts[:i]):raise ValueError("named caller appears nested; manually trace actual owner")
    next_same=next((m for m in starts[i+1:] if len(m.group(1).expandtabs(4))<=level),None)
    return text[starts[i].start():next_same.start() if next_same else len(text)]

def evaluate(root,row):
    common={"caller","function","trigger_testid","owner","owner_import"}
    if not isinstance(row,dict):raise ValueError("binding must be an object")
    purpose=row.get("purpose","committed-value")
    if purpose not in ("committed-value","all-close"):raise ValueError("unsupported Select binding purpose")
    required=common|({"hook","hook_import"} if purpose=="committed-value" else {"reason"})
    if not required<=set(row) or not set(row)<=required|{"alias_root","purpose","trigger_attribute"}:
        raise ValueError("declared actual caller/trigger/owner and purpose-specific hook or reason required")
    if not all(isinstance(v,str) and v.strip() for v in row.values()):raise ValueError("nonempty string binding fields required")
    trigger_attribute=row.get("trigger_attribute","data-testid")
    if trigger_attribute not in ("data-testid","data-test","id"):raise ValueError("unsupported trigger identity attribute")
    caller=source_path(root,row["caller"]);owner=source_path(root,row["owner"])
    t=without_comments(caller.read_text());o=without_comments(owner.read_text());errors=[]
    specs=[("owner_import",owner,("Select","SelectTrigger","SelectValue","SelectContent"))]
    if purpose=="committed-value":
        hook=source_path(root,row["hook"]);h=without_comments(hook.read_text()) if hook.is_file() else ""
        specs.append(("hook_import",hook,("useCommittedSelect",)))
        if not re.search(r"\bexport\s+function\s+useCommittedSelect\s*\(",h) or '"premium-select-committed"' not in h:
            errors.append("actual hook is not the expected bundled marker-producing recipe")
    for key,path,names in specs:
        imp=row[key]
        if import_target(root,caller,imp,row.get("alias_root"))!=path.with_suffix("").resolve():errors.append(key+" does not map to declared actual source")
        if not named_import(t,imp,names):errors.append(key+" lacks direct named imports")
    section=function_slice(t,row["function"])
    roots=jsx_opening_tags(section,"Select");triggers=jsx_opening_tags(section,"SelectTrigger");contents=jsx_opening_tags(section,"SelectContent")
    if len(roots)!=1 or len(triggers)!=1 or len(contents)!=1:
        return errors+["require one direct Select root, trigger and Content in the named application function"]
    r,tr,c=roots[0],triggers[0],contents[0]
    if attr(tr,trigger_attribute)!=row["trigger_testid"]:errors.append("named trigger identity mismatch")
    open_expr=attr(r,"onOpenChange") or ""
    commit_expr=attr(r,"onValueChange") or ""
    class_expr=attr(c,"className") or ""
    if not attr(r,"value"):errors.append("actual Select lacks controlled value")
    if not commit_expr:errors.append("actual Select lacks local value change handler")
    if purpose=="committed-value":
        matches=re.findall(r"\bconst\s+("+IDENT+r")\s*=\s*useCommittedSelect\s*\(\s*\)",section)
        if len(matches)!=1:return errors+["one actual owner-local hook invocation required"]
        name=matches[0]
        if not re.search(r"\b"+re.escape(name)+r"\.onOpenChange\b",open_expr):errors.append("actual root does not bind same hook open lifecycle")
        if not re.search(r"\b"+re.escape(name)+r"\.markCommitted\s*\(",commit_expr):errors.append("actual root does not invoke same hook in accepted-value handler")
        if not re.search(r"\b"+re.escape(name)+r"\.contentClassName\b",class_expr):errors.append("actual Content lacks same hook marker binding")
    else:
        # Current alternative intentionally supports a literal class token on
        # the exact marked Content, not speculative dynamically computed sets.
        if not re.fullmatch(r"[\w -]*",class_expr) or "premium-select-release-on-close" not in class_expr.split():
            errors.append("actual Content lacks literal owner-specific all-close marker")
        if "premium-select-release-on-close" in (attr(tr,"className") or ""):
            errors.append("all-close marker must not bind the trigger")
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

def style_errors(root,layout,entry,adapter,built,purposes=("committed-value",)):
    l=source_path(root,layout);e=source_path(root,entry);a=source_path(root,adapter);errors=[]
    imports=re.findall(r"\bimport\s*(['\"])([^'\"]+\.css)\1",without_comments(l.read_text()))
    if not any(imp.startswith(".") and (l.parent/imp).resolve()==e for _,imp in imports):
        errors.append("declared layout lacks actual local CSS entry import")
    imports=re.findall(r"@import\s*(['\"])([^'\"]+)\1",without_comments(e.read_text()))
    if not any(imp.startswith(".") and (e.parent/imp).resolve()==a for _,imp in imports):
        errors.append("actual CSS entry lacks direct committed-select adapter import")
    def rule(text,marker):
        # Production minifiers may merge the known owner-specific closed
        # rules into one selector group. Accept exact members only; do not
        # accept a group that also resets an open trigger or global closed rule.
        suffix=r"\s*\[data-slot\s*=\s*['\"]?select-content['\"]?\]\s*\[data-state\s*=\s*['\"]?closed['\"]?\]"
        known=("premium-select-committed","premium-select-release-on-close")
        # The shared dual-layer committed-release recipe may have the same
        # retirement declarations, merged by the production optimizer.
        additional=r"\.premium-committed-release\s*\[data-state\s*=\s*['\"]?closed['\"]?\]"
        for selector,body in re.findall(r"([^{}]+)\{([^{}]+)\}",without_comments(text)):
            members=[x.strip() for x in selector.strip().split(",")]
            identity=[]
            for member in members:
                exact=[k for k in known if re.fullmatch(r"\."+re.escape(k)+suffix,member)]
                if re.fullmatch(additional,member):exact.append("premium-committed-release")
                if len(exact)!=1:break
                identity.append(exact[0])
            if len(identity)!=len(members) or marker not in identity:continue
            if re.search(r"\banimation\s*:\s*none\s*!\s*important",body) and re.search(r"\btransition\s*:\s*none\s*!\s*important",body):return True
        return False
    for purpose in set(purposes):
        marker="premium-select-release-on-close" if purpose=="all-close" else "premium-select-committed"
        if not a.is_file() or not rule(a.read_text(),marker):errors.append("actual local adapter lacks closed-only animation and transition retirement for "+marker)
        if built and not rule("\n".join(source_path(root,x).read_text() for x in built),marker):
            errors.append("actual emitted CSS lacks closed-only animation and transition retirement for "+marker)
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
        style=style_errors(root,args.layout,args.entry,args.adapter,args.built_css,[r.get("purpose","committed-value") for r in rows])
        print(json.dumps({"bindings":results,"css_errors":style,"scope":"lexical direct caller and style only; actual branch, pointer, focus and semantic QA required"},indent=2))
        return 1 if style or any(x["errors"] for x in results) else 0
    except (ValueError,KeyError,TypeError,OSError) as exc:
        print("INVALID:",exc);return 2
if __name__=="__main__":raise SystemExit(main())
