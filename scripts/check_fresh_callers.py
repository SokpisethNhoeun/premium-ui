#!/usr/bin/env python3
"""Independent lexical caller audit for fresh compatible React/Next workspaces.
Supply actual application-owned JSX/TSX callers, not maintained UI source or
generated/vendor code. Detect literal native choice/temporal controls overlooked
by an owner plan, and optionally require apparent SidebarProvider/Sidebar use
and literal top global Sheet caller when identifiable. For declared actionable
Sileo receipts additionally check apparent focus-handoff binding, marker and host. Dynamic composition and
ambiguous JSX still require owner-plan review and actual browser QA.
Approved scoped deviations: JSON list of {source,family,reason,approved:true};
only user-confirmed exceptions may be recorded. This cannot infer approval.
"""
import argparse
import json
import re
from pathlib import Path
from check_component_preflight import source_path, without_comments, jsx_opening_tags

NATIVE = {"radio":"radio-group", "checkbox":"checkbox", "date":"date-picker",
          "datetime-local":"date-picker", "time":"time-picker",
          "month":"date-picker", "week":"date-picker"}
GLOBAL_NAME = re.compile(r"\baria-label\s*=\s*(['\"])(?:Menu|Open navigation|Open workspace navigation|Desk navigation|Service navigation|Open mobile navigation)\1",re.I)


def deviation_keys(rows):
    if not isinstance(rows,list):
        raise ValueError("approved deviations must be a list")
    keys=set()
    for r in rows:
        if not isinstance(r,dict) or set(r)!={"source","family","reason","approved"} or r["approved"] is not True or not all(isinstance(r[k],str) and r[k].strip() for k in ("source","family","reason")):
            raise ValueError("each deviation needs exact source, family, confirmed approval and scoped reason")
        key=(r["source"],r["family"])
        if key in keys:raise ValueError("duplicate scoped deviation")
        keys.add(key)
    return keys



def direct_sileo_action(text):
    """Narrow detection of named direct Sileo imports/calls.
    Quoted source examples are ignored. Indirect configs and wrappers still
    need explicit --actionable-feedback and actual owner inspection.
    """
    names=set()
    for group in re.findall(r"\bimport\s*\{([^{}]*)\}\s*from\s*['\"]sileo['\"]",text):
        for name in group.split(","):
            alias=re.fullmatch(r"\s*sileo(?:\s+as\s+([\w$]+))?\s*",name)
            if alias:names.add(alias.group(1) or "sileo")
    for match in re.finditer(r"\bimport\s+\*\s+as\s+([\w$]+)\s+from\s*['\"]sileo['\"]", text):
        names.add(match[1] + ".sileo")
    if not names:return False
    # Ignore literals and templates while retaining source punctuation. A
    # directly quoted property name is still a static button key.
    masked=list(text)
    i=0
    while i<len(text):
        q=text[i]
        if q not in ("'",'"',chr(96)):
            i+=1;continue
        start=i
        masked[i]=" ";i+=1
        while i<len(text):
            ch=text[i];masked[i]=" ";i+=1
            if ch=="\\" and i<len(text):
                masked[i]=" ";i+=1
            elif ch==q:break
        if (q in ("'", '"') and text[start+1:i-1]=="button"
                and text[:start].rstrip().endswith(("{", ","))
                and re.match(r"\s*:",text[i:])):
            masked[start+1:i-1]=list("button")
    code="".join(masked)
    for name in names:
        for m in re.finditer(r"(?<![\w$.])"+re.escape(name)+r"\s*\.\s*(action|success|error|warning|info|show)\s*\(",code):
            if m.group(1)=="action":return True
            rest=code[m.end():].lstrip()
            if not rest.startswith("{"):continue
            depth=0
            for i,ch in enumerate(rest):
                if ch in "{[(":depth+=1
                elif ch in "}])":
                    depth-=1
                    if depth==0:break
                elif depth==1 and ch=="b" and re.match(r"button\s*:",rest[i:]) and (i==0 or not (rest[i-1].isalnum() or rest[i-1] in "_$")):
                    return True
    return False

def audit(root, callers, workspace=False, deviations=(), actionable_feedback=False):
    root=Path(root).resolve()
    if not isinstance(callers,list) or not callers or len(set(callers))!=len(callers):
        raise ValueError("list distinct actual application caller paths")
    approved=deviation_keys(list(deviations))
    used=set()
    results=[]
    joined=[]
    def finding(source,family,detail):
        waived=(source,family) in approved
        if waived:used.add((source,family))
        results.append({"source":source,"family":family,"pass":waived,"reason":detail+("; scoped approved deviation" if waived else "")})
    for rel in callers:
        p=source_path(root,rel)
        if not p.is_file() or p.suffix.lower() not in {".tsx",".jsx",".js",".ts"}:
            raise ValueError(f"{rel}: actual JSX caller file required")
        if any(part in {"node_modules","dist",".next","vendor"} for part in Path(rel).parts):
            raise ValueError("audit application callers, not vendor or generated sources")
        text=without_comments(p.read_text())
        joined.append(text)
        for tag in jsx_opening_tags(text,"select"):
            finding(rel,"select","literal native <select> in fresh application caller; prefer maintained general owner")
        for tag in jsx_opening_tags(text,"input"):
            m=re.search(r"""\btype\s*=\s*(?:\{\s*)?(['"])([^'"]+)\1""",tag)
            if m and m[2].lower() in NATIVE:
                t=m[2].lower()
                finding(rel,NATIVE[t],f"literal native input type={t} in fresh application caller")
        if workspace:
            for block in re.findall(r"<Sheet(?=[\s>]).*?</Sheet\s*>",text,re.S):
                trigger=re.search(r"<SheetTrigger(?=[\s/>]).*?</SheetTrigger\s*>",block,re.S)
                if trigger and GLOBAL_NAME.search(trigger[0]):
                    content=jsx_opening_tags(block,"SheetContent")
                    if len(content)!=1:
                        finding(rel,"mobile-navigation","apparent global Sheet requires one reviewed actual content owner")
                    elif not re.search(r"""\bside\s*=\s*(?:\{\s*)?(['"])top\1""",content[0]):
                        finding(rel,"mobile-navigation","apparent global navigation SheetContent is not explicitly top anchored")
    if workspace:
        source=";".join(callers)
        for name in ("SidebarProvider","Sidebar"):
            if not any(jsx_opening_tags(text,name) for text in joined):
                # Approval must apply to the explicit caller-set identity, not a generic waiver.
                finding(source,"workspace-sidebar",f"no apparent <{name}> caller across supplied workspace files")
    detected_actionable=any(direct_sileo_action(t) for t in joined)
    if actionable_feedback or detected_actionable:
        source=";".join(callers)
        if not any(jsx_opening_tags(t,"Toaster") for t in joined):
            finding(source,"receipt-focus","no apparent actual Toaster caller")
        if not any(re.search(r"\bimport\s*\{[^}]*\buseReceiptFocusHandoff\b[^}]*\}\s*from",t,re.S) and re.search(r"\buseReceiptFocusHandoff\s*\(",t) for t in joined):
            finding(source,"receipt-focus","actionable receipt lacks apparent imported and invoked useReceiptFocusHandoff starter; verify equivalent scoped implementation if approved")
        if not any(re.search(r"\bdata-recovery-token\s*=",t) for t in joined):
            finding(source,"receipt-focus","no apparent immutable recovery token marker on actual caller")
        if not any(re.search(r"\bref\s*=",tag) and "premium-feedback-host" in tag for t in joined for tag in jsx_opening_tags(t,"div")):
            finding(source,"receipt-focus","no apparent ref-bound premium-feedback-host div; verify actual alternative host")
    for source,family in approved-used:
        results.append({"source":source,"family":family,"pass":False,"reason":"unused or mismatched deviation; remove or review scope"})
    return {"scope":"lexical actual caller audit only; runtime and owner inventory separate","callers":callers,
            "actionable_feedback_detected":detected_actionable,"findings":results,"pass":all(x["pass"] for x in results)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("project",type=Path)
    p.add_argument("--caller",action="append",required=True)
    p.add_argument("--workspace-shell",action="store_true")
    p.add_argument("--actionable-feedback",action="store_true",help="Explicitly declare indirect actionable Sileo feedback; literal direct imported action calls are also detected. Require passive focus owner, token and ref-bound host")
    p.add_argument("--approved-deviations",type=Path)
    a=p.parse_args()
    try:
        d=json.loads(a.approved_deviations.read_text()) if a.approved_deviations else []
        r=audit(a.project,a.caller,a.workspace_shell,d,a.actionable_feedback)
        print(json.dumps(r,indent=2))
        return 0 if r["pass"] else 1
    except (ValueError,TypeError,OSError) as e:
        print(f"Invalid audit: {e}")
        return 2


if __name__=="__main__":
    raise SystemExit(main())
