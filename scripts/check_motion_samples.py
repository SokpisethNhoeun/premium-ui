#!/usr/bin/env python3
"""Evaluate measured frames for a single stable-target visual transition.

Input JSON list: {label, owner, property, mode, expected_final, samples:
[{time_ms, value}], tolerance?:0.5, measurement_grace_ms?:32,
observation_min_ms?:650}. Values must be actual rendered geometry/opacity, not
CSS transition declarations or vendor animation attributes. Start at the first
frame of the explicit target state and do not concatenate different targets.
This is a scoped evidence check, not a browser recorder or accessibility audit.
"""
import argparse
import json
import math
import sys

def number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("finite numeric sample required")
    return float(value)

def evaluate(case):
    for key in ("label", "owner", "property"):
        if not isinstance(case[key], str) or not case[key].strip():
            raise ValueError(f"{key} must identify actual measurement")
    mode = case["mode"]
    if mode not in ("normal", "reduced"):
        raise ValueError("mode must be normal or reduced")
    expected = number(case["expected_final"])
    tolerance = number(case.get("tolerance", 0.5))
    grace = number(case.get("measurement_grace_ms", 32))
    minimum = number(case.get("observation_min_ms", 650))
    if not 0 < tolerance <= 1 or not 0 <= grace <= 50 or minimum < 300:
        raise ValueError("invalid tolerance, measurement grace, or observation window")
    samples = case["samples"]
    if not isinstance(samples, list) or len(samples) < 6:
        raise ValueError("at least six actual frame samples required")
    times = [number(s["time_ms"]) for s in samples]
    values = [number(s["value"]) for s in samples]
    if any(b <= a for a, b in zip(times, times[1:])):
        raise ValueError("timestamps must increase strictly")
    if times[-1] - times[0] < minimum:
        raise ValueError("observation window too short")
    # Avoid a false pass when the capture is too sparse to see a spring.
    if max(b-a for a,b in zip(times, times[1:])) > 100:
        raise ValueError("frame sample gap exceeds 100ms")
    stable = [v for t,v in zip(times,values) if t-times[0] >= grace]
    if len(stable) < 5:
        raise ValueError("insufficient samples after measurement grace")
    final = abs(values[-1]-expected) <= tolerance
    if mode == "reduced":
        # One early layout measurement may change the target geometry; it is
        # not permission to sample after a running animation has finished.
        deviations = [abs(v-expected) for v in stable]
        passed = final and max(deviations) <= tolerance
        reason = f"post-grace max deviation {max(deviations):.3f}; expected {expected:g}"
    else:
        levels = []
        for v in values:
            if all(abs(v-p) > tolerance for p in levels):
                levels.append(v)
        passed = final and len(levels) >= 3
        reason = f"{len(levels)} distinct measured levels; expected {expected:g}"
    return {"label":case["label"],"pass":passed,"reason":reason,"samples":len(samples)}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("observations")
    args=parser.parse_args()
    try:
        with open(args.observations,encoding="utf-8") as f:
            cases=json.load(f)
        if not isinstance(cases,list) or not cases:
            raise ValueError("nonempty list of cases required")
        results=[]
        for case in cases:
            try: results.append(evaluate(case))
            except (KeyError, TypeError, ValueError) as exc:
                results.append({"label":case.get("label","unknown") if isinstance(case,dict) else "unknown","pass":False,"reason":str(exc)})
        print(json.dumps(results,indent=2))
        return 0 if all(r["pass"] for r in results) else 1
    except (OSError,ValueError) as exc:
        print(str(exc),file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
