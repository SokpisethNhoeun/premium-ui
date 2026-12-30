#!/usr/bin/env python3
"""Check explicit rendered observations, not source markup or an accessibility audit.

JSON list of cases with label, kind, expected and observed objects.
named-role: expected {role,name}; observed {role,name,exposed:true}
count: both {value: nonnegative integer}
target-message: expected {target,operation}; observed {message}
focus: both {name}, observed {exposed:true}
focus-path: both {steps:[{role,name}]}, observed each {exposed,visible} booleans
draft-state: both {target,confirmed,draft,marked_unsaved,retry_visible}; exact values and explicit visible states
action-fields: expected {changes:{field:value}}, observed {before:{field:value},after:{field:value}}; exact field delta, event count separate
Supply evidence from actual browser state; absent evidence is not a pass.
"""
import argparse
import json
import sys

def norm(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("expected nonempty string")
    return " ".join(value.split()).casefold()

def evaluate(case):
    label = norm(case["label"])
    kind = case["kind"]
    expected, observed = case["expected"], case["observed"]
    if kind == "named-role":
        ok = observed.get("exposed") is True and norm(expected["role"]) == norm(observed["role"]) and norm(expected["name"]) == norm(observed["name"])
    elif kind == "count":
        a, b = expected["value"], observed["value"]
        if type(a) is not int or type(b) is not int or min(a, b) < 0:
            raise ValueError("count requires nonnegative integers")
        ok = a == b
    elif kind == "target-message":
        message = norm(observed["message"])
        ok = norm(expected["target"]) in message and norm(expected["operation"]) in message
    elif kind == "draft-state":
        keys = ("target", "confirmed", "draft", "marked_unsaved", "retry_visible")
        for obj in (expected, observed):
            norm(obj["target"])
            if any(not isinstance(obj[key], str) for key in ("confirmed", "draft")):
                raise ValueError("draft-state values must be strings")
            if any(type(obj[key]) is not bool for key in ("marked_unsaved", "retry_visible")):
                raise ValueError("draft-state visibility flags must be booleans")
        ok = all(expected[key] == observed[key] for key in keys)
    elif kind == "action-fields":
        changes, before, after = expected["changes"], observed["before"], observed["after"]
        if not all(isinstance(x, dict) and x for x in (changes, before, after)):
            raise ValueError("action-fields requires nonempty field maps")
        if not set(changes) <= set(before) or set(before) != set(after):
            raise ValueError("action-fields requires matching independent before/after field keys")
        enc = lambda x: json.dumps(x,sort_keys=True,separators=(",",":"))
        expected_after = dict(before, **changes)
        ok = enc(expected_after) == enc(after) and any(enc(before[k]) != enc(v) for k,v in changes.items())
    elif kind == "focus-path":
        want, got = expected["steps"], observed["steps"]
        if not isinstance(want, list) or not want or not isinstance(got, list) or not got:
            raise ValueError("focus-path requires nonempty expected and observed sequences")
        wanted = [(norm(e["role"]), norm(e["name"])) for e in want]
        actual = []
        visible = True
        for e in got:
            if type(e["exposed"]) is not bool or type(e["visible"]) is not bool:
                raise ValueError("focus-path requires explicit observed visibility flags")
            visible = visible and e["exposed"] and e["visible"]
            actual.append((norm(e["role"]), norm(e["name"])))
        ok = visible and wanted == actual
    elif kind == "focus":
        ok = observed.get("exposed") is True and norm(expected["name"]) == norm(observed["name"])
    else:
        raise ValueError(f"unsupported kind: {kind}")
    return case["label"], ok

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", help="JSON file or - for stdin")
    args = p.parse_args()
    try:
        if args.input == "-":
            cases = json.load(sys.stdin)
        else:
            with open(args.input, encoding="utf-8") as f:
                cases = json.load(f)
        if not isinstance(cases, list) or not cases:
            raise ValueError("provide a nonempty case array")
        results = [evaluate(c) for c in cases]
        if len({norm(label) for label, _ in results}) != len(results):
            raise ValueError("duplicate case labels")
    except (ValueError, TypeError, KeyError, AttributeError, OSError) as exc:
        print(f"Invalid or incomplete observation: {exc}", file=sys.stderr)
        return 2
    for label, ok in results:
        print(f"{'PASS' if ok else 'FAIL'} {label}")
    print(f"{sum(ok for _, ok in results)}/{len(results)} supplied observations pass; not comprehensive browser or accessibility coverage.")
    return 0 if all(ok for _, ok in results) else 1

if __name__ == "__main__":
    sys.exit(main())
