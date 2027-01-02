import json
import shutil
import tempfile
import unittest
from pathlib import Path

from check_visual_references import check


class VisualReferenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        source = Path(__file__).resolve().parents[1]
        shutil.copytree(source / "assets" / "visual-references", self.root / "assets" / "visual-references")
        (self.root / "references").mkdir()
        shutil.copyfile(source / "references" / "design-review.md", self.root / "references" / "design-review.md")
        shutil.copyfile(source / "references/premium-ui-index.json", self.root / "references/premium-ui-index.json")
        self.directory = self.root / "assets" / "visual-references"

    def test_real_bundle(self):
        self.assertEqual(check(self.root), [])

    def test_missing_file(self):
        (self.directory / "premium-ui/dashboard-sidebar-01.webp").unlink()
        self.assertTrue(any("Missing image" in e for e in check(self.root)))

    def test_changed_file(self):
        p = self.directory / "premium-ui/dashboard-sidebar-01.webp"
        p.write_bytes(p.read_bytes() + b"x")
        self.assertTrue(any("Unexpected content" in e for e in check(self.root)))

    def test_missing_index_link(self):
        p = self.root / "references" / "design-review.md"
        p.write_text(p.read_text().replace("premium-ui/dashboard-sidebar-01.webp", "missing.webp"))
        self.assertTrue(any("Visual index mismatch" in e for e in check(self.root)))

    def test_duplicate_manifest_entry(self):
        p = self.directory / "manifest.json"
        entries = json.loads(p.read_text())
        p.write_text(json.dumps(entries + [entries[0]]))
        self.assertTrue(any("duplicate image path" in e for e in check(self.root)))


    def test_untrusted_preview(self):
        p = self.directory / "manifest.json"
        entries = json.loads(p.read_text())
        entries[0]["preview_url"] = "https://example.com/"
        p.write_text(json.dumps(entries))
        self.assertTrue(any("Invalid first-party catalog ID or preview" in e for e in check(self.root)))

    def test_mismatched_catalog_id(self):
        p = self.directory / "manifest.json"
        entries = json.loads(p.read_text())
        entries[0]["catalog_id"] = "not-a-catalog-item"
        p.write_text(json.dumps(entries))
        self.assertTrue(any("Invalid first-party catalog ID or preview" in e for e in check(self.root)))
