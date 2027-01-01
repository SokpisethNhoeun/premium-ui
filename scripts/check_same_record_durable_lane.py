#!/usr/bin/env python3
"""Validate actual same-view durable-token ownership after an independent later write.
This scope is a stationary pair of named physical actions, not a requirement that
all historical Restore actions stay onscreen after a deliberate scroll/navigation.
Supply observed before/after event identities, actual token/record IDs, real
axial hit booleans on three measured controls, exact original node identity and
actual old-center hit token. Capture page errors across the whole action chain.
"""
import argparse,json,math,sys

def nonempty(x):return isinstance(x,str) and bool(x.strip())
def ids(x):
    if not isinstance(x,list) or not all(nonempty(v) for v in x) or len(set(x))!=len(x):
        raise ValueError("ordered unique actual authority event identities required")
    return x
def five(x):
    if not isinstance(x,list) or len(x)!=5 or not all(type(v) is bool for v in x):
        raise ValueError("actual five axial hits required")
    return all(x)
def offsets(x):
    if not isinstance(x,list) or len(x)!=2 or not all(type(v) in (int,float) and math.isfinite(v) for v in x):
        raise ValueError("actual page and local scroll offsets required")
    return x

def evaluate(c):
    label=c["label"]; prior=c["prior"]; later=c["later"]
    token=prior["token"]; fresh=later["new_token"]; record=prior["record"]
    if not all(nonempty(v) for v in (label,token,fresh,record,prior["source_event"],later["source_event"])):
        raise ValueError("actual named original/current token, record and source event IDs required")
    before=ids(prior["events"]);after=ids(later["events"])
    if not isinstance(c["page_errors"],list) or not all(isinstance(v,str) for v in c["page_errors"]):
        raise ValueError("explicit whole-workflow page error list required")
    if type(later["same_original_node"]) is not bool:raise ValueError("actual original DOM identity comparison required")
    checks={
        "same_record_distinct_accepted_events":record==later["record"] and token!=fresh and bool(before) and before[-1]==prior["source_event"] and len(after)==len(before)+1 and after[:-1]==before and after[-1]==later["source_event"],
        "original_exact_owner_at_old_center":later["same_original_node"] and later["original_token"]==token and later["actual_old_center_hit_token"]==token,
        "stationary_actual_scroll_context":offsets(prior["scroll"])==offsets(later["scroll"]),
        "all_original_and_new_axial_hits":all([five(prior["hits"]),five(later["original_hits"]),five(later["new_hits"])]),
        "whole_workflow_no_page_errors":not c["page_errors"],
    }
    return {"label":label,"pass":all(checks.values()),"checks":checks}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("observations");a=p.parse_args()
    try:
        cases=json.load(open(a.observations,encoding="utf-8"))
        if not isinstance(cases,list) or not cases:raise ValueError("nonempty actual case array required")
        rows=[evaluate(c) for c in cases]
        if len({r["label"] for r in rows})!=len(rows):raise ValueError("duplicate case labels")
        print(json.dumps(rows,indent=2));return 0 if all(r["pass"] for r in rows) else 1
    except (KeyError,ValueError,TypeError,OSError) as e:print("INVALID OR INCOMPLETE:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
