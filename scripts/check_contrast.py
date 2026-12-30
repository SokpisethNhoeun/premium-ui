#!/usr/bin/env python3
"""Check explicitly supplied opaque sRGB text/background pairs against WCAG AA.

Input: JSON array of {"label":"...", "foreground":"#606060", "background":"#fff",
"font_size_px":14, "bold":false}. This is a numeric pair checker, not a browser
scanner or conformance audit. Supply actual effective rendered colors; gradients,
transparency, images and unidentified/inactive content require separate review.
"""
import argparse
import json
import math
import re
import sys

def rgb(color):
    if not isinstance(color, str):
        raise ValueError("color must be an opaque sRGB hex or rgb() string")
    v = color.strip()
    if re.fullmatch(r"#[\da-fA-F]{3}", v):
        v = "#" + "".join(x * 2 for x in v[1:])
    if re.fullmatch(r"#[\da-fA-F]{6}", v):
        return tuple(int(v[i:i+2], 16) for i in (1, 3, 5))
    m = re.fullmatch(r"rgb\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)", v)
    if m:
        values = tuple(int(x) for x in m.groups())
        if all(0 <= x <= 255 for x in values):
            return values
    raise ValueError(f"unsupported/nonopaque color: {color!r}")

def luminance(color):
    def linear(value):
        v = value / 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return sum(w * linear(v) for w, v in zip((0.2126, 0.7152, 0.0722), rgb(color)))

def evaluate(pair):
    size = pair["font_size_px"]
    bold = pair.get("bold", False)
    if isinstance(size, bool) or not isinstance(size, (float, int)) or not math.isfinite(size) or size <= 0:
        raise ValueError("font_size_px must be finite and positive")
    if not isinstance(bold, bool):
        raise ValueError("bold must be true or false")
    a, b = sorted((luminance(pair["foreground"]), luminance(pair["background"])))
    contrast = (b + 0.05) / (a + 0.05)
    minimum = 3 if size >= 24 or (bold and size >= 14 * 4 / 3) else 4.5
    return {"label": pair.get("label", "unnamed"), "ratio": contrast,
            "minimum": minimum, "pass": contrast >= minimum}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="JSON file, or - for stdin")
    args = parser.parse_args()
    try:
        if args.input == "-":
            pairs = json.load(sys.stdin)
        else:
            with open(args.input, encoding="utf-8") as f:
                pairs = json.load(f)
        if not isinstance(pairs, list) or not pairs:
            raise ValueError("provide a non-empty JSON array")
        results = [evaluate(p) for p in pairs]
    except (ValueError, TypeError, KeyError, OSError, AttributeError) as e:
        print(f"Cannot evaluate: {e}", file=sys.stderr)
        return 2
    for r in results:
        print(f"{'PASS' if r['pass'] else 'FAIL'} {r['label']}: {r['ratio']:.4f}:1 (minimum {r['minimum']}:1)")
    print(f"{sum(r['pass'] for r in results)}/{len(results)} supplied opaque pairs pass; not a WCAG conformance audit.")
    return 0 if all(r["pass"] for r in results) else 1

if __name__ == "__main__":
    sys.exit(main())
