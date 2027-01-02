import copy
import json
import unittest
from pathlib import Path
from check_catalog_coverage import verify

class Coverage(unittest.TestCase):
    def setUp(self):
        root=Path(__file__).resolve().parents[1]/"references"
        self.index=json.loads((root/"premium-ui-index.json").read_text())
        self.mapping=json.loads((root/"catalog-capability-map.json").read_text())
    def test_real_catalog(self):
        self.assertEqual(verify(self.index,self.mapping),3107)
    def test_missing_group(self):
        self.mapping["groups"].pop()
        with self.assertRaisesRegex(ValueError,"missing canonical"):verify(self.index,self.mapping)
    def test_duplicate(self):
        self.mapping["groups"].append(copy.deepcopy(self.mapping["groups"][0]))
        with self.assertRaisesRegex(ValueError,"duplicate"):verify(self.index,self.mapping)
    def test_wrong_family(self):
        self.mapping["groups"][0]["source_family"]="invented"
        with self.assertRaisesRegex(ValueError,"source family"):verify(self.index,self.mapping)
    def test_stale(self):
        self.mapping["version"]="0.0.0"
        with self.assertRaisesRegex(ValueError,"stale"):verify(self.index,self.mapping)
    def test_policy(self):
        self.mapping["groups"][0]["policy"]=9999
        with self.assertRaisesRegex(ValueError,"policy"):verify(self.index,self.mapping)
