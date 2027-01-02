"""Maintainer check for the bundled visual examples. No image libraries or network required."""
import hashlib
import json
import re
import sys
from pathlib import Path


def check(root):
    directory = root / "assets" / "visual-references"
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    index = (root / "references" / "design-review.md").read_text(encoding="utf-8")
    catalog = {item["id"]: item for item in json.loads((root / "references/premium-ui-index.json").read_text(encoding="utf-8"))["items"]}
    errors = []
    declared = set()
    for entry in manifest:
        name = entry["path"]
        path = directory / name
        if name in declared or not path.resolve().is_relative_to(directory.resolve()):
            errors.append(f"Invalid or duplicate image path: {name}")
            continue
        declared.add(name)
        if not path.is_file():
            errors.append(f"Missing image: {name}")
            continue
        data = path.read_bytes()
        if len(data) < 12 or data[:4] != b"RIFF" or data[8:12] != b"WEBP" or int.from_bytes(data[4:8], "little") + 8 != len(data):
            errors.append(f"Invalid WebP container: {name}")
        if len(data) != entry["bytes"] or hashlib.sha256(data).hexdigest() != entry["sha256"]:
            errors.append(f"Unexpected content: {name}")
        item = catalog.get(entry.get("catalog_id"))
        if not item or not item.get("preview", "").startswith("#") or entry.get("preview_url") != "https://premiumui.shop/" + item["preview"]:
            errors.append(f"Invalid first-party catalog ID or preview: {name}")
        if not name.startswith("premium-ui/"):
            errors.append(f"Non-first-party reference path: {name}")
        if not entry.get("origin"):
            errors.append(f"Missing origin: {name}")
    files = {p.relative_to(directory).as_posix() for p in directory.rglob("*.webp")}
    if any(p.is_file() and p.name != "manifest.json" and p.suffix != ".webp" for p in directory.rglob("*")):
        errors.append("Unexpected non-reference file in visual library")
    links = set(re.findall(r"\]\(\.\./assets/visual-references/([^()]+\.webp)\)", index))
    if files != declared:
        errors.append(f"Manifest mismatch: {sorted(files ^ declared)}")
    if links != declared:
        errors.append(f"Visual index mismatch: {sorted(links ^ declared)}")
    return errors


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) == 2 else Path(__file__).resolve().parents[1]
    problems = check(root)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        sys.exit(1)
    print("Visual reference manifest and index verified (container/hash/path, not visual quality).")
