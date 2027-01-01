#!/usr/bin/env python3
"""Supplemental direct 0.1.6 Toaster/owner stylesheet binding diagnostic.

Supply the real named JSX caller, actual application style entry and actual
browser CSS outputs. Only the bundled literal host and local CSS import graph
are supported; custom equivalent compositions need manual runtime trace.
"""
import argparse,json,re
from pathlib import Path
from check_component_preflight import source_path,without_comments,apparent_imports,jsx_opening_tags

def check(root, caller, entries, outputs, actionable=False, reduced_ready=False, normal_ready=False):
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
    if actionable:
        host_ref=None
        if len(host_tags)==1:
            ref=re.search(r"\bref\s*=\s*\{\s*([A-Za-z_$][\w$]*)\s*\}",host_tags[0])
            if ref:host_ref=ref.group(1)
        if not host_ref:
            errors.append("Actionable receipt actual host ref missing")
        bindings=[]
        for names in re.findall(r"""\bimport\s*\{([^{}]*)\}\s*from\s*['"][^'"]*use-receipt-focus-handoff(?:\.tsx?)?['"]""",t):
            for name in names.split(","):
                match=re.fullmatch(r"\s*useReceiptFocusHandoff(?:\s+as\s+([\w$]+))?\s*",name)
                if match:bindings.append(match.group(1) or "useReceiptFocusHandoff")
        if not host_ref or not any(re.search(r"\b"+re.escape(alias)+r"\s*\(\s*"+re.escape(host_ref)+r"\s*,",t) for alias in bindings):
            errors.append("Actual imported receipt focus helper not called with the actual host ref")
        if not re.search(r"<[A-Za-z_$][^<>]*?\bdata-recovery-token\s*=\s*\{[^{}]+\}",t):
            errors.append("Actual JSX immutable data-recovery-token marker missing")
        if not re.search(r"\bsileo\s*\.\s*(?:action|success|error|warning|info|show)\s*\(",t):
            errors.append("Direct actual sileo call not recognized; trace approved alternate caller")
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
    if reduced_ready:
        # This flag is for the current literal bundled 0.1.6 reduced recipe.
        # Scope to actual reduced-media blocks; do not mistake base opacity or
        # an unbound copied file for a reduced readiness declaration.
        reduced_blocks=[]
        for start in re.finditer(r"@media\s*\(\s*prefers-reduced-motion\s*:\s*reduce\s*\)\s*\{", css):
            depth=1
            for i in range(start.end(), len(css)):
                if css[i]=="{": depth+=1
                elif css[i]=="}": depth-=1
                if depth==0:
                    reduced_blocks.append(css[start.end():i]); break
        rules=re.findall(r"([^{}]+)\{([^{}]+)\}", "\n".join(reduced_blocks))
        def scoped_rule(selector, values):
            return any(re.search(selector, sel) and all(re.search(value, dec) for value in values) for sel,dec in rules)
        desc=r"\.premium-feedback-host\s+\[data-sileo-description\]"
        gate=r"\.premium-feedback-host\s+\[data-sileo-toast\]:not\(\[data-ready\s*=\s*['\"]?true['\"]?\]\)\s+\[data-sileo-button\]"
        if not scoped_rule(desc,[r"\bcontent-visibility\s*:\s*visible\b"]):
            errors.append("Actual reduced emitted CSS lacks scoped inner description measurement rule")
        if not scoped_rule(gate,[r"\bvisibility\s*:\s*hidden\b",r"\bpointer-events\s*:\s*none\b"]):
            errors.append("Actual reduced emitted CSS lacks scoped pre-ready action visibility/pointer gate")
    if normal_ready:
        # The bundled normal pacing recipe is an opt-in literal host. Do not
        # confuse a copied CSS file or an ordinary Toaster with actual binding.
        if len(host_tags)!=1 or not re.search(r"\bclassName\s*=\s*['\"][^'\"]*\bpremium-feedback-paced-action\b",host_tags[0]):
            errors.append("Actual Toaster host lacks literal normal-paced marker")
        if not re.search(r"\bautopilot\s*:\s*\{[^{}]*\bexpand\s*:\s*0\b",t):
            errors.append("Actual caller lacks apparent explicit zero-delay expansion for bundled pacing; manually trace equivalent")
        blocks=[]
        for start in re.finditer(r"@media\s*\(\s*prefers-reduced-motion\s*:\s*no-preference\s*\)\s*\{", css):
            depth=1
            for i in range(start.end(),len(css)):
                if css[i]=="{":depth+=1
                elif css[i]=="}":depth-=1
                if depth==0:blocks.append(css[start.end():i]);break
        rules=re.findall(r"([^{}]+)\{([^{}]+)\}","\n".join(blocks))
        bound=r"\.premium-feedback-host\.premium-feedback-paced-action\s+\[data-sileo-content\]\[data-visible\s*=\s*['\"]?true['\"]?\]"
        if not any(re.search(bound,sel) and re.search(r"\banimation\s*:[^;]*premium-sileo-paced-content",dec) for sel,dec in rules):
            errors.append("Actual normal-media compiled content pacing animation missing")
        if not any(re.search(bound+r"\s+\[data-sileo-button\]",sel) and re.search(r"\banimation\s*:[^;]*premium-sileo-action-eligibility",dec) for sel,dec in rules):
            errors.append("Actual normal-media compiled action eligibility animation missing")
    return {"pass":not errors,"errors":errors,"scope":"literal direct JSX and source/compiled CSS hints; actual paint, focus, token and pointer runtime checks separate"}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("project");p.add_argument("caller");p.add_argument("--entry",action="append",required=True);p.add_argument("--built-css",action="append",required=True);p.add_argument("--actionable",action="store_true",help="Also require literal actual host ref, imported recovery focus hook and immutable JSX token marker for actionable receipts");p.add_argument("--reduced-ready",action="store_true",help="Check actual emitted current literal reduced receipt inner measurement and pre-ready action gate; verify physical backing separately");p.add_argument("--normal-ready",action="store_true",help="Check literal bundled normal-paced host/zero-delay caller and actual emitted normal animations; manually trace equivalents");a=p.parse_args()
    try:r=check(a.project,a.caller,a.entry,a.built_css,actionable=a.actionable,reduced_ready=a.reduced_ready,normal_ready=a.normal_ready);print(json.dumps(r,indent=2));return 0 if r["pass"] else 1
    except (ValueError,OSError,TypeError) as e:print("INVALID:",e);return 2
if __name__=="__main__":raise SystemExit(main())
