#!/usr/bin/env python3
"""Evaluate measured frames for a single stable-target visual transition.

Input JSON list: {label, owner, property, mode, expected_final, samples:
[{time_ms, value}], tolerance?:0.5, measurement_grace_ms?:32,
observation_min_ms?:650, expectation?:"transition"|"position-transition"|"stable",
expected_initial?:number, target_state?:string}. Optional strict state evidence
requires each sample to record the same target_state. Optional per-frame
expected_target values must agree with the declared final target. A stable normal property
needs a predeclared equal initial/final target; it does not demonstrate motion. Values must be actual rendered geometry/opacity, not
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
    expectation = case.get("expectation", "transition")
    if expectation not in ("transition", "position-transition", "stable"):
        raise ValueError("expectation must be transition, position-transition or stable")
    if expectation in ("stable", "position-transition") and "expected_initial" not in case:
        raise ValueError("stable/position property requires predeclared expected_initial")
    initial = number(case["expected_initial"]) if "expected_initial" in case else None
    tolerance = number(case.get("tolerance", 0.5))
    grace = number(case.get("measurement_grace_ms", 32))
    minimum = number(case.get("observation_min_ms", 650))
    if not 0 < tolerance <= 1 or not 0 <= grace <= 50 or minimum < 300:
        raise ValueError("invalid tolerance, measurement grace, or observation window")
    if expectation == "position-transition" and abs(initial-expected) <= 3*tolerance:
        raise ValueError("position transition needs measurable initial/final travel")
    samples = case["samples"]
    if not isinstance(samples, list) or len(samples) < 6:
        raise ValueError("at least six actual frame samples required")
    if "target_state" in case:
        target = case["target_state"]
        if not isinstance(target, str) or not target.strip():
            raise ValueError("target_state must be a nonempty string")
        if any(s.get("target_state") != target for s in samples):
            raise ValueError("sample target_state missing or changed; split capture")
    elif any("target_state" in s for s in samples):
        raise ValueError("declare target_state for state-labelled samples")
    if any("expected_target" in s for s in samples):
        if any("expected_target" not in s or abs(number(s["expected_target"])-expected)>tolerance for s in samples):
            raise ValueError("per-frame expected_target missing or changed; split capture")
    if expectation == "stable" and abs(initial-expected) > tolerance:
        raise ValueError("stable property must have equal declared initial and final targets")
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
    if mode == "reduced" or expectation == "stable":
        # One early layout measurement may change the target geometry; it is
        # not permission to sample after a running animation has finished.
        deviations = [abs(v-expected) for v in stable]
        # Stable normal geometry must not jump during interaction; reduced
        # mode retains the explicit initial measurement grace.
        if mode == "normal":
            deviations = [abs(v-expected) for v in values]
        passed = final and max(deviations) <= tolerance
        claim = "stable geometry, not motion" if mode == "normal" else "reduced post-grace"
        reason = f"{claim} max deviation {max(deviations):.3f}; expected {expected:g}"
    else:
        levels = []
        for v in values:
            if all(abs(v-p) > tolerance for p in levels):
                levels.append(v)
        settled_tail = [v for t,v in zip(times,values) if times[-1]-t <= 120]
        settled = len(settled_tail) >= 2 and all(abs(v-expected) <= tolerance for v in settled_tail)
        passed = final and settled and len(levels) >= 3
        reason = f"{len(levels)} distinct measured levels; settled tail {settled}; expected {expected:g}"
        if expectation == "position-transition":
            low, high = sorted((initial, expected))
            interior = [v for v in levels if low+tolerance < v < high-tolerance]
            travel = high-low
            largest = max(abs(b-a) for a,b in zip(values,values[1:]))/travel
            starts_at_initial = abs(values[0]-initial) <= tolerance
            # Distinct real intermediate positions, not a late capture or one offscreen jump.
            passed = passed and starts_at_initial and len(interior) >= 2 and largest <= 0.65
            reason += f"; start captured {starts_at_initial}; {len(interior)} intermediate levels; max step fraction {largest:.3f}"
    return {"label":case["label"],"pass":passed,"reason":reason,"samples":len(samples),"expectation":expectation,"demonstrates_motion":mode=="normal" and expectation in ("transition","position-transition") and passed}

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
