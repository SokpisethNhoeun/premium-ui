#!/usr/bin/env python3
"""Source-distributed shadcn/Radix committed-release preflight.

Check the explicitly chosen actual direct SheetContent or DialogContent caller
and owner wrapper, and optional emitted browser CSS. This narrow lexical check
does not establish actual DOM class ownership, conditional timing, animation,
focus, pointer release or semantic correctness. Dynamic or aliased patterns
require an explicit manual equivalent trace and real browser QA.
"""
import argparse
import json
import re
from pathlib import Path
from check_component_preflight import source_path, without_comments, jsx_opening_tags

TOKENS = ("premium-overlay-motion-owner", "premium-committed-release")

def attr(tag, key):
    match=re.search(r"(?<![\w-])"+re.escape(key)+r"\s*=\s*",tag)
    if not match:return None
    pos=match.end()
    if pos>=len(tag):return None
    start=tag[pos]
    if start in ('"',"'"):
        m=re.match(re.escape(start)+r"([^"+re.escape(start)+r"]*)"+re.escape(start),tag[pos:])
        return m[1] if m else None
    if start!="{":return None
    depth=0;quote=None;escape=False
    for i in range(pos,len(tag)):
        c=tag[i]
        if quote:
            if escape:escape=False
            elif c=="\\":escape=True
            elif c==quote:quote=None
        elif c in ('"',"'","`"):quote=c
        elif c=="{":depth+=1
        elif c=="}":
            depth-=1
            if depth==0:return tag[pos+1:i]
    return None

def has_all(expr, source, tokens=TOKENS):
    if expr is None:return False
    # Narrow supported expression: named shared lane, optionally followed by
    # a single literal local class suffix (not arbitrary dynamic expressions).
    shared=re.fullmatch(r"""([A-Za-z_$][\w$]*)(?:\s*\+\s*(['"])([^'"]*)\2)?""",expr.strip())
    composed=re.fullmatch(r"""cn\(\s*(['"])([^'"]*)\1\s*,\s*([A-Za-z_$][\w$]*)\s*\)""",expr.strip())
    if shared or composed:
        key=shared.group(1) if shared else composed.group(3)
        matches=re.findall(r"\b(?:const|let)\s+"+re.escape(key)+r"\s*=([^;\n]+)",source)
        if len(matches)!=1:return False
        expr=matches[0]+" "+((shared.group(3) or "") if shared else composed.group(2))
    return all(re.search(r"(?<![\w-])"+re.escape(x)+r"(?![\w-])",expr) for x in tokens)

def evaluate(root, item):
    if not isinstance(item,dict) or not {"caller","owner","kind","import"}<=set(item) or not set(item)<={"caller","owner","kind","import","alias_root","purpose","caller_ref"}:
        raise ValueError("binding requires caller, owner, kind, import")
    purpose=item.get("purpose","committed-release")
    if purpose not in ("committed-release","guard-keep-exit","ordinary-sheet-exit","ordinary-dialog-exit"):raise ValueError("unsupported binding purpose")
    kind=item["kind"]
    if purpose=="guard-keep-exit" and kind!="Dialog":raise ValueError("guard-keep-exit requires Dialog")
    if purpose=="ordinary-dialog-exit" and kind!="Dialog":raise ValueError("ordinary-dialog-exit requires Dialog")
    if purpose=="ordinary-sheet-exit" and kind!="Sheet":raise ValueError("ordinary-sheet-exit requires Sheet")
    if kind not in ("Sheet","Dialog"):raise ValueError("kind must be Sheet or Dialog")
    caller=source_path(root,item["caller"]);owner=source_path(root,item["owner"]);imp=item["import"]
    if not isinstance(imp,str):raise ValueError("owner import must be a string")
    if imp.startswith(("./","../")):
        mapped=(caller.parent/imp).resolve()
    elif imp.startswith("@/") and "alias_root" in item:
        alias=source_path(root,item["alias_root"])
        config=json.loads((root/"tsconfig.json").read_text())
        expected=(str(alias.relative_to(root))+"/*").removeprefix("./")
        found=config.get("compilerOptions",{}).get("paths",{}).get("@/*",[])
        if not isinstance(found,list) or [x.removeprefix("./") for x in found]!=[expected]:
            return ["declared alias root is not the actual unique tsconfig @/* mapping"]
        mapped=(alias/imp[2:]).resolve()
    else:
        return ["unsupported alias; explicitly trace actual binding manually"]
    if mapped!=owner.with_suffix("").resolve():
        return ["named owner import does not map to selected wrapper"]
    if not caller.is_file() or not owner.is_file():return ["actual caller or owner source absent"]
    t=without_comments(caller.read_text());o=without_comments(owner.read_text());tag=kind+"Content";overlay=kind+"Overlay"
    errors=[]
    imports=re.findall(r"\bimport\s*\{([^}]*)\}\s*from\s*(['\"])"+re.escape(imp)+r"\2",t,re.S)
    if not any(tag in [x.strip() for x in names.split(",")] for names,_ in imports):errors.append("direct unaliased owner import not established")
    callers=jsx_opening_tags(t,tag)
    if "caller_ref" in item:
        ref=item["caller_ref"]
        if not isinstance(ref,str) or not re.fullmatch(r"[A-Za-z_$][\w$]*",ref):raise ValueError("caller_ref must be an exact static JSX ref")
        callers=[tag for tag in callers if attr(tag,"ref")==ref]
    if len(callers)!=1:return errors+["require exactly one direct caller per binding; manually trace ambiguous invocations"]
    c=callers[0]
    tokens=("premium-guard-exit-owner",) if purpose in ("guard-keep-exit","ordinary-sheet-exit","ordinary-dialog-exit") else TOKENS
    if not has_all(attr(c,"className"),t,tokens):errors.append("actual Content caller lacks required "+purpose+" class tokens")
    if not has_all(attr(c,"overlayClassName"),t,tokens):errors.append("actual Overlay caller lacks required "+purpose+" class tokens")
    # The owned wrapper must forward className to each separate maintained primitive.
    forwarded=jsx_opening_tags(o,overlay)
    if len(forwarded)!=1 or attr(forwarded[0],"className")!="overlayClassName":
        errors.append("actual Content wrapper does not forward overlayClassName to separate Overlay")
    for p in ("Content","Overlay"):
        found=jsx_opening_tags(o,kind+"Primitive."+p)
        if len(found)!=1 or not re.search(r"\bclassName\b",attr(found[0],"className") or ""):
            errors.append("actual "+p+" primitive cannot be traced to forwarded className")
    return errors

def css_errors(root,paths,guard=False):
    text="\n".join(source_path(root,p).read_text() for p in paths)
    errs=[]
    # Accept CSS optimizer quoting/spacing variation; require actual emitted selector.
    if not re.search(r"\.premium-committed-release\s*\[data-state\s*=\s*['\"]?closed['\"]?\]",text):errs.append("emitted CSS missing scoped committed closed class")
    if not re.search(r"prefers-reduced-motion\s*:\s*reduce",text) or ".premium-overlay-motion-owner" not in text:errs.append("emitted CSS missing reduced-motion owner selector")
    if guard:
        rules=re.findall(r"\.premium-guard-exit-owner\s*\[data-state\s*=\s*['\"]?closed['\"]?\]\s*\{([^{}]+)\}",text)
        if len(rules)!=1 or not re.search(r"pointer-events\s*:\s*none\s*!important",rules[0] if rules else ""):
            errs.append("emitted CSS missing single closed guard pointer-none rule")
        elif re.search(r"(?:animation(?:-[\w-]+)?|transition(?:-[\w-]+)?)\s*:",rules[0]):
            errs.append("guard pointer-only rule must preserve normal exit animation and transition")
    return errs

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("project",type=Path);ap.add_argument("bindings",type=Path);ap.add_argument("--built-css",action="append",default=[]);args=ap.parse_args()
    try:
        root=args.project.resolve();rows=json.loads(args.bindings.read_text())
        if not isinstance(rows,list) or not rows:raise ValueError("nonempty binding list required")
        results=[{"binding":r,"errors":evaluate(root,r)} for r in rows]
        style=css_errors(root,args.built_css,guard=any(r.get("purpose") in ("guard-keep-exit","ordinary-sheet-exit","ordinary-dialog-exit") for r in rows)) if args.built_css else []
        print(json.dumps({"bindings":results,"css_errors":style,"scope":"lexical/static only; verify actual owner instances and real browser events"},indent=2))
        return 1 if style or any(r["errors"] for r in results) else 0
    except (ValueError,TypeError,OSError) as e:
        print("INVALID:",e);return 2
if __name__=="__main__":raise SystemExit(main())
