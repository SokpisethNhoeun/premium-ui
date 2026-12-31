import json
import tempfile
import unittest
from pathlib import Path
from check_component_preflight import checks

class PreflightTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "package.json").write_text(json.dumps({"dependencies": {"@radix-ui/react-select": "2.5.3"}}))
        self.meta = self.root / "node_modules/@radix-ui/react-select/package.json"
        self.meta.parent.mkdir(parents=True)
        self.meta.write_text(json.dumps({"version": "2.5.3"}))
        self.source = self.root / "components/ui/select.tsx"
        self.source.parent.mkdir(parents=True)
        self.source.write_text("// fixture")
        self.row = {"capability": "Select", "owner": "shadcn", "packages": {"@radix-ui/react-select": "2.5.3"}, "sources": ["components/ui/select.tsx"]}
    def tearDown(self):
        self.tmp.cleanup()
    def test_compatible_selected_sources(self):
        self.assertTrue(checks(self.root, [self.row])[0][1])
    def test_missing_installed_package(self):
        self.meta.unlink()
        self.assertFalse(checks(self.root, [self.row])[0][1])
    def test_missing_direct_dependency(self):
        (self.root / "package.json").write_text("{}")
        self.assertFalse(checks(self.root, [self.row])[0][1])
    def test_incompatible_installed_major(self):
        self.meta.write_text(json.dumps({"version": "1.0.0"}))
        self.assertFalse(checks(self.root, [self.row])[0][1])
    def test_missing_component_source(self):
        self.source.unlink()
        self.assertFalse(checks(self.root, [self.row])[0][1])
    def test_native_substitution_not_approved(self):
        self.assertFalse(checks(self.root, [{"capability": "Select", "owner": "native", "required_owner": "shadcn"}])[0][1])
    def test_approved_native_is_not_fake_package(self):
        self.assertTrue(checks(self.root, [{"capability": "Select", "owner": "native", "required_owner": "shadcn", "deviation_approved": True}])[0][1])
    def test_reject_outside_source(self):
        with self.assertRaises(ValueError):
            checks(self.root, [{**self.row, "sources": ["../outside.tsx"]}])
    def test_reject_version_wildcard(self):
        with self.assertRaises(ValueError):
            checks(self.root, [{**self.row, "packages": {"@radix-ui/react-select": "*"}}])

    def test_reject_ambiguous_approval_string(self):
        with self.assertRaises(ValueError):
            checks(self.root, [{**self.row, "deviation_approved": "yes"}])
    def test_reject_malformed_sources(self):
        with self.assertRaises(ValueError):
            checks(self.root, [{**self.row, "sources": "components/ui/select.tsx"}])
