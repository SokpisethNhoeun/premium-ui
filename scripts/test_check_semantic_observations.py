import unittest
from check_semantic_observations import evaluate

class Observations(unittest.TestCase):
    def check(self, kind, expected, observed):
        return evaluate(dict(label="case",kind=kind,expected=expected,observed=observed))[1]
    def test_image_named(self):
        self.assertTrue(self.check("named-role",{"role":"img","name":"Blue hills"},{"role":"img","name":"Blue  hills","exposed":True}))
    def test_image_hidden(self):
        self.assertFalse(self.check("named-role",{"role":"img","name":"Blue hills"},{"role":"img","name":"Blue hills","exposed":False}))
    def test_switch_wrong_name(self):
        self.assertFalse(self.check("named-role",{"role":"switch","name":"Compact spacing"},{"role":"switch","name":"toggle","exposed":True}))
    def test_count(self):
        self.assertFalse(self.check("count",{"value":0},{"value":2}))
        self.assertTrue(self.check("count",{"value":2},{"value":2}))
        with self.assertRaises(ValueError):
            self.check("count",{"value":1},{"value":True})
    def test_target(self):
        self.assertTrue(self.check("target-message",{"target":"North Gallery","operation":"Retry"},{"message":"Retry North Gallery"}))
        self.assertFalse(self.check("target-message",{"target":"North Gallery","operation":"Retry"},{"message":"Retry same change"}))
    def test_focus(self):
        self.assertFalse(self.check("focus",{"name":"Retry"},{"name":"BODY","exposed":False}))
    def test_missing(self):
        with self.assertRaises(KeyError):
            self.check("named-role",{"role":"img","name":"Art"},{"role":"img","exposed":True})
