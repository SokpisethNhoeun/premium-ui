#!/usr/bin/env python3
"""Narrow lexical binding check for the bundled actual range-dialog owner.
Dynamic class/portal factories require a manual owner trace. This check never
certifies real DOM ancestry, placement, clipping, scroll or pointer behavior.
"""
import argparse
import re
from pathlib import Path

MARKERS = ("premium-range-dialog-owner", "premium-range-dialog-body", "premium-range-portal-host")


def source_errors(source, expected_ref=None, expected_setter=None):
    errors = []
    # Select only explicit literal className declarations on the named JSX tags.
    def tag_for(tag, marker):
        pattern = rf"<{tag}\b[^<>]*?\bclassName\s*=\s*[\"']([^\"']*)[\"']"
        return next((m for m in re.finditer(pattern, source) if marker in m[1].split()), None)
    dialog = tag_for("DialogContent", MARKERS[0])
    body = tag_for("div", MARKERS[1])
    portal = tag_for("div", MARKERS[2])
    if not dialog: errors.append("actual DialogContent literal owner missing")
    if not body: errors.append("actual local form-body literal marker missing")
    if not portal: errors.append("actual portal-host literal marker missing")
    if dialog and body and portal:
        # This is ordering/association evidence, not a full JSX nesting parser.
        close = source.find("</DialogContent>", dialog.start())
        if not dialog.start() < body.start() < portal.start() < close:
            errors.append("body and portal not ordered inside same literal DialogContent")
        between = source[body.end():portal.start()]
        if not re.search(r"</div>\s*$", between):
            errors.append("portal must follow a closed form-body sibling (manual trace if composed)")
        portal_tag = source[portal.start():source.find(">", portal.end())+1]
        ref = re.search(r"\bref\s*=\s*\{\s*(\w+)\s*\}", portal_tag)
        if not ref:
            errors.append("actual portal-host ref missing")
        else:
            state = re.search(r"\[\s*(\w+)\s*,\s*"+re.escape(ref[1])+r"\s*\]\s*=\s*useState", source)
            pop = re.search(r"<DateRangePicker\.Popover\b[^>]*?\bUNSTABLE_portalContainer\s*=\s*\{\s*(\w+)(?:\s*\?\?\s*undefined)?\s*\}", source)
            if not state or not pop or state[1] != pop[1]:
                errors.append("actual Popover portal prop not bound to same literal host state")
            elif (expected_ref is not None and state[1] != expected_ref) or (expected_setter is not None and ref[1] != expected_setter):
                errors.append("actual sibling portal does not match the named modal ref/setter")
        if not all(re.search(pattern, between) for pattern in (
            r"<DateField\.Group\b", r"""<DateField\.Input\b[^>]*\bslot\s*=\s*["']start["']""",
            r"""<DateField\.Input\b[^>]*\bslot\s*=\s*["']end["']""", r"<DateRangePicker\.Trigger\b"
        )):
            errors.append("actual compound DateField.Group/start/end/trigger anchor missing")
    return errors


def check(source, entry, emitted):
    errors = source_errors(source)
    if not re.search(r"\b(?:import\s*|@import\s*)[\"'][^\"']*range-dialog-owner\.css[\"']", entry):
        errors.append("actual source entry does not import range-dialog-owner.css")
    if any(m not in emitted for m in MARKERS) or ".range-calendar__header" not in emitted:
        errors.append("actual emitted CSS lacks owner/body/host/header marker selectors")
    return errors


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", required=True, type=Path)
    p.add_argument("--entry", required=True, type=Path)
    p.add_argument("--compiled", required=True, type=Path, nargs="+")
    args = p.parse_args()
    errors = check(args.source.read_text(), args.entry.read_text(),
                   "\n".join(f.read_text() for f in args.compiled))
    if errors:
        for error in errors: print("FAIL:", error)
        print("Manual source trace required for unsupported composed patterns; physical QA always required.")
        return 1
    print("PASS: literal actual range portal layout association and emitted markers; not rendered geometry proof.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
