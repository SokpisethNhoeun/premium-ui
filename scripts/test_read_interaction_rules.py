import unittest
from pathlib import Path
from read_interaction_rules import parse, check_index, select

class ReferenceRoutingTests(unittest.TestCase):
    def test_real_index_has_complete_rule_coverage(self):
        root=Path(__file__).resolve().parents[1]
        rules,groups=parse((root/"references/interaction-quality.md").read_text())
        self.assertGreater(len(rules),35)
        self.assertEqual(check_index(rules,groups),([],[]))
        self.assertIn("Actionable toast placement",select(rules,groups,task="Notification / feedback"))
    def test_missing_and_unknown_rule_detected(self):
        rules,groups=parse("| Task | Rules |\n| --- | --- |\n| A | missing |\n- **One:** text\n")
        self.assertEqual(check_index(rules,groups),(["One"],["missing"]))
    def test_select_exact_rule_and_deduplicate(self):
        rules,groups=parse("| Task | Rules |\n| --- | --- |\n| A | One; Two |\n- **One:** x\n- **Two:** y\n")
        self.assertEqual(select(rules,groups,"A",["One"]),"- **One:** x\n\n- **Two:** y")
        with self.assertRaises(ValueError):select(rules,groups,names=["Other"])
