#!/usr/bin/env python3
"""Require both same-record disjoint-field and distinct-record inverses for
each recorded profile. Wrap the existing full confirmed-record/no-op snapshot
gate; a successful independent-record inverse cannot hide same-record loss."""
import argparse,json,sys
from check_recovery_snapshots import evaluate as evaluate_snapshot

def evaluate(cases, require_matrix=False):
    if not isinstance(cases,list) or not cases:raise ValueError("nonempty actual snapshot cases required")
    grouped={}
    for c in cases:
        name=c["profile"];scope=c["later_scope"];target=c["target"];later=c["later_target"]
        if not isinstance(name,str) or not name.strip() or scope not in ("same-record","distinct-record"):
            raise ValueError("explicit matrix profile and later-record scope required")
        if (target==later)!=(scope=="same-record"):raise ValueError("later scope contradicts exact record identity")
        g=grouped.setdefault(name,{})
        if scope in g:raise ValueError("duplicate profile/scope")
        # Full projection, separate actual unchanged submission and complete
        # ordered authority history; never permit single-record proof here.
        g[scope]=evaluate_snapshot(c,require_noop=True)
    if require_matrix:
        expected={f"{w}-{theme}-{motion}" for w in (320,360,1280) for theme in ("light","dark") for motion in ("normal","reduced")}
        if set(grouped)!=expected:raise ValueError("full 12 distinct viewport/theme/motion profiles required")
    rows=[]
    for name,g in sorted(grouped.items()):
        scopes={k:bool(g.get(k,{}).get("pass")) for k in ("same-record","distinct-record")}
        rows.append({"profile":name,"pass":all(scopes.values()),"scopes":scopes,"details":g})
    return rows

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("observations");p.add_argument("--workspace-matrix",action="store_true");a=p.parse_args()
    try:
        rows=evaluate(json.load(open(a.observations,encoding="utf-8")),a.workspace_matrix)
        print(json.dumps(rows,indent=2));return 0 if all(r["pass"] for r in rows) else 1
    except (OSError,ValueError,TypeError,KeyError,IndexError) as e:print("INVALID OR INCOMPLETE:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
