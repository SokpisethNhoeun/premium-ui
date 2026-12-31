#!/usr/bin/env python3
"""Check actual rendered reduced-motion receipt body/content opacity from the first target.
Input: JSON list of {label, owner, phase: "expand"|"collapse", mode:"reduced",
samples:[{time_ms,target_opacity,body_opacity,content_opacity}]}.
Each trace is one unchanged target and must begin on the owner's first target frame.
Pass is scoped to opacity, not geometry, screen-reader behavior or contrast.
"""
import argparse
import json
import math
import sys


def number(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        raise ValueError("finite measured number required")
    return float(v)


def evaluate(c):
    if not c.get("label") or not c.get("owner") or c.get("mode") != "reduced":
        raise ValueError("label, actual owner and reduced mode required")
    phase = c["phase"]
    if phase not in ("expand", "collapse"):
        raise ValueError("phase must be expand or collapse")
    target = 1 if phase == "expand" else 0
    frames = c["samples"]
    if len(frames) < 6:
        raise ValueError("at least six consecutive measured frames required")
    ts = [number(f["time_ms"]) for f in frames]
    if ts[-1] - ts[0] < 300 or any(not 0 < b-a <= 100 for a,b in zip(ts,ts[1:])):
        raise ValueError("need at least 300ms of consecutive frames; maximum gap 100ms")
    deviations = []
    for f in frames:
        t, body, text = (number(f[k]) for k in ("target_opacity", "body_opacity", "content_opacity"))
        if t != target:
            raise ValueError("target changed; split the actual trace")
        if not (0 <= body <= 1 and 0 <= text <= 1):
            raise ValueError("rendered opacity must be in [0,1]")
        # No geometry grace for an opaque backing behind immediately visible text.
        deviations.append(max(abs(body-target), abs(text-target)))
    err = max(deviations)
    return {"label": c["label"], "pass": err <= .01, "samples": len(frames),
            "max_opacity_error": round(err, 6), "reason": "actual body and content opacity at every target frame"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("observations")
    a = p.parse_args()
    try:
        with open(a.observations, encoding="utf-8") as f:
            cases = json.load(f)
        if not isinstance(cases, list) or not cases:
            raise ValueError("nonempty case list required")
        results = []
        for c in cases:
            try:
                results.append(evaluate(c))
            except (ValueError, KeyError, TypeError) as e:
                results.append({"label": c.get("label", "unknown") if isinstance(c, dict) else "unknown",
                                "pass": False, "reason": str(e)})
        print(json.dumps(results, indent=2))
        return 0 if all(r["pass"] for r in results) else 1
    except (OSError, ValueError) as e:
        print(e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
