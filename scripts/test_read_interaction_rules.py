import unittest
from pathlib import Path
from read_interaction_rules import parse, check_index, select

class ReferenceRoutingTests(unittest.TestCase):
    def test_real_index_has_complete_rule_coverage(self):
        root=Path(__file__).resolve().parents[1]
        rules,groups=parse((root/"references/interaction-quality.md").read_text())
        self.assertGreaterEqual(len(rules),71)
        self.assertEqual(check_index(rules,groups),([],[]))
        self.assertIn("Actionable toast placement",select(rules,groups,task="Notification / feedback"))
    def test_missing_and_unknown_rule_detected(self):
        rules,groups=parse("| Task | Rules |\n| --- | --- |\n| A | missing |\n- **One:** text\n")
        self.assertEqual(check_index(rules,groups),(["One"],["missing"]))
    def test_select_exact_rule_and_deduplicate(self):
        rules,groups=parse("| Task | Rules |\n| --- | --- |\n| A | One; Two |\n- **One:** x\n- **Two:** y\n")
        self.assertEqual(select(rules,groups,"A",["One"]),"- **One:** x\n\n- **Two:** y")
        with self.assertRaises(ValueError):select(rules,groups,names=["Other"])

    def test_complete_heading_content_and_nested_bullets(self):
        text="| Task | Rules |\n| --- | --- |\n| A | One; Lifecycle |\n- **One:** base\n\n### Lifecycle\n\nFirst paragraph.\n- **Inner:** stays within the section\n\nSecond paragraph.\n"
        rules,groups=parse(text)
        self.assertEqual(check_index(rules,groups),([],[]))
        self.assertIn("Second paragraph.",select(rules,groups,names=["Lifecycle"]))
        self.assertIn("Inner",rules["Lifecycle"])
        self.assertNotIn("Inner",rules)
    def test_unindexed_appended_heading_detected(self):
        rules,groups=parse("| Task | Rules |\n| --- | --- |\n| A | One |\n- **One:** x\n### Newly discovered\nComplete paragraph.\n")
        self.assertEqual(check_index(rules,groups),(["Newly discovered"],[]))
    def test_new_owner_recipe_retrievable_by_group(self):
        root=Path(__file__).resolve().parents[1]
        rules,groups=parse((root/"references/interaction-quality.md").read_text())
        out=select(rules,groups,task="Physical owner transfer / recovery")
        self.assertIn(".premium-select-committed[data-slot=select-content][data-state=closed]",out)
        self.assertIn("dismissableLayer.pointerDownOutside",out)
    def test_duplicate_heading_rejected(self):
        with self.assertRaisesRegex(ValueError,"Duplicate rule"):
            parse("### One\nText.\n### One\nOther.\n")
