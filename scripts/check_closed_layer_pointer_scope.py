#!/usr/bin/env python3
"""Narrow source/emitted CSS check for data-state=closed pointer retirement.

A closed Select trigger is still interactive. For literal CSS branches that
disable pointer-events with an actual [data-state=closed], require the terminal
target itself to identify a declared outgoing Content/Overlay owner. This is
not a CSS engine or a proof of real owner lifetime. Complex selectors require
explicit source review; use --owner-class / --slot for a reviewed literal
application-owned target, and always test closed trigger and actual modal
lifecycle separately.
"""
import argparse,json,re,sys
from pathlib import Path
STATE=re.compile(r"""(?<!\\)\[\s*data-state\s*=\s*(?:"closed"|'closed'|closed)\s*\]""")
SLOT=re.compile(r"""(?<!\\)\[\s*data-slot\s*=\s*(?:"([\w-]+)"|'([\w-]+)'|([\w-]+))\s*\]""")
POINTER=re.compile(r"(?:^|;)\s*pointer-events\s*:\s*none\s*(?:!\s*important\s*)?(?:;|$)",re.I)
DEFAULT_SLOTS={"sheet-content","sheet-overlay","dialog-content","dialog-overlay","select-content"}
DEFAULT_CLASSES={"premium-committed-release","premium-guard-exit-owner","premium-select-committed"}
COMMENT=re.compile(r"/\*.*?\*/",re.S)
BLOCK=re.compile(r"([^{}]+)\{([^{}]*)\}")
def normalize(selector):
    selector=STATE.sub("[data-state=closed]",selector)
    return SLOT.sub(lambda m:"[data-slot="+next(x for x in m.groups() if x)+"]",selector)
def examine(css,owners=DEFAULT_CLASSES,slots=DEFAULT_SLOTS):
    findings=[]
    for m in BLOCK.finditer(COMMENT.sub("",css)):
        if not POINTER.search(m.group(2)) or not STATE.search(m.group(1)):continue
        # Comma lists in CSS functions cannot be safely addressed by this narrow literal gate.
        sel=m.group(1).strip()
        if re.search(r":(?:is|where|not|has)\(",sel):
            findings.append({"selector":sel,"reason":"complex closed-state pointer-disable branch requires exact manual target trace"});continue
        for branch in sel.split(","):
            branch=branch.strip()
            if not STATE.search(branch):continue
            n=normalize(branch)
            terminal=re.split(r"\s+|[>+~]",n)[-1]
            actual_slots={next(y for y in x.groups() if y) for x in SLOT.finditer(terminal)}
            actual_classes={x for x in owners if re.search(r"(?<![\\\w-])\."+re.escape(x)+r"(?![\w-])",terminal)}
            if actual_slots&slots or actual_classes:
                # An ancestor being closed does not itself authorize disabling a separate trigger.
                if "[data-state=closed]" in terminal and not any(v.endswith("-trigger") for v in actual_slots):continue
            findings.append({"selector":branch,"reason":"pointer-disabled closed target lacks its own reviewed Content/Overlay marker; closed triggers must remain activatable"})
    return findings
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("css",nargs="+");p.add_argument("--owner-class",action="append",default=[]);p.add_argument("--slot",action="append",default=[]);a=p.parse_args()
    try:
        if not all(re.fullmatch(r"[\w-]+",s) for s in a.owner_class+a.slot):raise ValueError("literal class or slot expected")
        rows=[]
        for path in a.css:
            f=examine(Path(path).read_text(encoding="utf-8"),DEFAULT_CLASSES|set(a.owner_class),DEFAULT_SLOTS|set(a.slot))
            rows.append({"file":path,"pass":not f,"findings":f})
        print(json.dumps(rows,indent=2));return 0 if all(r["pass"] for r in rows) else 1
    except (OSError,ValueError) as e:print("INVALID:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
