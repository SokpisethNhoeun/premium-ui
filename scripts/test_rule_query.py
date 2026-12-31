import contextlib
import io
import json
from pathlib import Path
import unittest
from read_interaction_rules import main, parse, rank, print_query, check_index

ROOT = Path(__file__).resolve().parents[1]
RULES, GROUPS = parse((ROOT / "references/interaction-quality.md").read_text())
CASES = json.loads(Path(__file__).with_name("rule_query_cases.json").read_text())

class QueryNavigation(unittest.TestCase):
    def test_independent_judgments(self):
        self.assertEqual(check_index(RULES, GROUPS), ([], []))
        counts={}
        for group, query, expected in CASES:
            matches=rank(RULES, query)
            self.assertLessEqual(len(matches),3)
            self.assertTrue(all(x[0] in RULES for x in matches))
            self.assertTrue(not expected or expected in RULES)
            hit=expected in [x[0] for x in matches] if expected else not matches
            counts.setdefault(group,[]).append(hit)
        self.assertGreaterEqual(sum(counts["development"]),11)
        self.assertGreaterEqual(sum(counts["held-out"]),10)
        self.assertTrue(all(counts["negative"]))
        self.assertGreaterEqual(sum(counts["fresh"]),7)

    def test_heading_and_body_cap(self):
        a={"Pill geometry":"### Pill geometry\n" + "motion " * 500, "Motion":"### Motion\n pill geometry"}
        b={"Pill geometry":"### Pill geometry\n" + "motion "*3, "Motion":"### Motion\n pill geometry"}
        self.assertEqual(rank(a,"motion"),rank(b,"motion"))
        self.assertEqual(rank(a,"motion")[0][0],"Motion")
        self.assertEqual(rank(a,"motion"),rank(a,"motion motion motion"))

    def test_query_not_authoritative_and_no_match(self):
        buf=io.StringIO()
        with contextlib.redirect_stdout(buf):self.assertEqual(main(["--query","snackbar blocks next action"]),0)
        out=buf.getvalue()
        self.assertIn("not authoritative",out)
        self.assertIn("--rule",out)
        self.assertIn("score=",out)
        self.assertIn("matched=",out)
        self.assertIn("aliases=",out)
        buf=io.StringIO()
        with contextlib.redirect_stdout(buf): print_query(RULES,"")
        self.assertIn("No lexical match",buf.getvalue())

    def test_ambiguous_tie(self):
        buf=io.StringIO()
        with contextlib.redirect_stdout(buf): print_query({"Alpha":"### Alpha\nfocus","Beta":"### Beta\nfocus"},"focus")
        self.assertIn("Ambiguous ranking",buf.getvalue())

    def test_whole_token_alias_and_stable_order(self):
        self.assertEqual(rank({"Toast":"### Toast\npill"},"snackbarista"),[])
        self.assertEqual(rank({"Toast":"### Toast\npill"},"snackbar")[0][0],"Toast")
        self.assertEqual(rank({"Beta":"### Beta\nfocus","Alpha":"### Alpha\nfocus"},"focus")[0][0],"Alpha")

    def test_exclusive_flags(self):
        with contextlib.redirect_stderr(io.StringIO()),self.assertRaises(SystemExit):main(["--query","focus","--rule","Focus and fields"])

    def test_additional_root_regression_queries(self):
        root_cases=json.loads(Path(__file__).with_name('rule_query_root_cases.json').read_text())
        self.assertEqual(len(root_cases),39)
        self.assertGreaterEqual(sum(any(x[0] in expected for x in rank(RULES,query)) for query,expected in root_cases),37)

    def test_curated_rule_hints_are_reported_separately(self):
        out=io.StringIO()
        with contextlib.redirect_stdout(out):print_query(RULES,'expanded mobile drawer account footer unreachable wheel')
        self.assertIn('rule-hints=',out.getvalue())
        self.assertIn('Constrain the actual mobile navigation scrollport',out.getvalue())
