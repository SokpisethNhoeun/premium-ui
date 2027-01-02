#!/usr/bin/env python3
"""Check exhaustive capability-map partition of the pinned index (metadata, not runtime behavior)."""
import json
from pathlib import Path

def verify(index, mapping):
    items = {i["id"]: i for i in index["items"]}
    if len(items) != len(index["items"]):
        raise ValueError("duplicate canonical IDs")
    if mapping["version"] != index["source"]["version"] or mapping["archive_sha256"] != index["source"]["sha256"]:
        raise ValueError("stale capability map")
    found = set()
    policies = mapping["policies"]
    for g in mapping["groups"]:
        ids = g["install_ids"]
        if not ids or len(ids) != g["count"] or len(ids) != len(set(ids)):
            raise ValueError("invalid group count/duplicate ID")
        if not g["audit_group"] or type(g["policy"]) is not int or not 0 <= g["policy"] < len(policies):
            raise ValueError("invalid group policy")
        policy = policies[g["policy"]]
        if not policy["choose_when"] or not policy["acceptance"]:
            raise ValueError("missing decision/acceptance guidance")
        for id in ids:
            if id in found or id not in items:
                raise ValueError("duplicate or unknown ID "+id)
            item = items[id]
            if item["kind"] != g["kind"] or (item.get("family") or "(no source family)") != g["source_family"]:
                raise ValueError("incorrect source family or kind: "+id)
            found.add(id)
    if found != set(items):
        raise ValueError("missing canonical IDs")
    return len(found)

if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    n = verify(json.loads((root/"references/premium-ui-index.json").read_text()),json.loads((root/"references/catalog-capability-map.json").read_text()))
    print(f"PASS: {n} exact canonical IDs mapped once; this does not prove individual preview behavior.")
