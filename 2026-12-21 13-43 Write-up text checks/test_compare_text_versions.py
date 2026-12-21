"""Tests of compare_text_versions.py on short made-up lines (simulated text, not project data); the tests of the replace command write only inside a temporary folder that they delete. Run: python -I -B test_compare_text_versions.py (the file puts its own folder on the import path, which -I leaves out)."""

import collections
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import compare_text_versions as ctv  # noqa: E402


class LineRanges(unittest.TestCase):
    def test_ranges_and_single_numbers(self):
        self.assertEqual(ctv.parse_line_ranges("1-3,5"), {1, 2, 3, 5})

    def test_empty_spec(self):
        self.assertEqual(ctv.parse_line_ranges(""), set())

    def test_bad_range_raises(self):
        with self.assertRaises(ValueError):
            ctv.parse_line_ranges("5-2")


class InsertionsOnly(unittest.TestCase):
    def test_parenthesis_after_a_word_with_a_comma_is_an_insertion(self):
        self.assertEqual(ctv.non_insertion_changes("the gate, which", "the gate (the part that marks values), which"), [])

    def test_changed_word_is_reported(self):
        changes = ctv.non_insertion_changes("would could be", "could be")
        self.assertEqual(changes, [("delete", ["would"], [])])

    def test_replaced_word_is_reported(self):
        changes = ctv.non_insertion_changes("the thershold at", "the threshold at")
        self.assertEqual(changes, [("replace", ["thershold"], ["threshold"])])

    def test_removed_comma_is_reported(self):
        self.assertEqual(ctv.non_insertion_changes("a, b", "a b"), [("delete", [","], [])])


class Numbers(unittest.TestCase):
    def test_numbers_with_signs_and_separators(self):
        self.assertEqual(ctv.number_tokens("+0.0132 and -0.0442 of 20,078"), collections.Counter({"+0.0132": 1, "-0.0442": 1, "20,078": 1}))

    def test_changed_sign_is_a_difference(self):
        self.assertEqual(ctv.number_differences("gain +0.05", "gain -0.05"), (["+0.05"], ["-0.05"]))

    def test_moved_number_is_no_difference(self):
        self.assertEqual(ctv.number_differences("73 of 94", "of 94, 73"), ([], []))


class MathAndQuotes(unittest.TestCase):
    def test_math_spans_pair_from_the_left(self):
        self.assertEqual(ctv.math_spans("$m$ and $w = 0$"), ["m", "w = 0"])

    def test_curly_quotes_counted(self):
        self.assertEqual(ctv.curly_quote_count("\u201cword\u201d and \"word\""), 2)

    def test_parse_refusal_reported(self):
        def parse(text):
            if "\\frac{" in text and text.count("{") != text.count("}"):
                raise ValueError("unbalanced")
        self.assertEqual(ctv.mathtext_problems(["\\frac{1}{2", "m"], parse), [("\\frac{1}{2", "ValueError: unbalanced")])


class CompareVersions(unittest.TestCase):
    def test_findings_by_line(self):
        old = ["keep this, here", "a $m$ line 5", "same"]
        new = ["keep this (note), here", "a $m line 6", "other"]
        findings = ctv.compare_versions(old, new, {1}, {3}, {2})
        self.assertEqual(findings["changed_lines"], [(1,), (2,), (3,)])
        self.assertEqual(findings["insert_only_failures"], [])
        self.assertEqual(findings["identical_failures"], [(3,)])
        self.assertEqual(findings["numbers_kept_failures"], [(2, ["5"], ["6"])])
        self.assertEqual(findings["odd_dollar_counts"], [(2, 1)])

    def test_missing_line_in_a_range(self):
        findings = ctv.compare_versions(["a", "b"], ["a"], set(), {2}, set())
        self.assertEqual(findings["missing_lines"], [(2,)])


class LineChanges(unittest.TestCase):
    def test_insertion_text_keeps_its_spacing(self):
        changes = ctv.line_changes("the gate, which", "the gate (the part that marks values), which", 2)
        self.assertEqual(changes, [("insert", "", "(the part that marks values)", "the gate")])

    def test_replacement_shows_old_and_new(self):
        changes = ctv.line_changes("a baseline mean here", "a period mean here", 1)
        self.assertEqual(changes, [("replace", "baseline", "period", "a")])


class Concordance(unittest.TestCase):
    def test_uses_in_text_order_with_forms(self):
        lines = ["the baseline period", "set to its baselines; a Baseline"]
        uses = ctv.concordance(lines, ["baseline"], set(), 1)
        self.assertEqual([(use[1], use[2]) for use in uses], [(1, 5), (2, 12), (2, 25)])
        self.assertEqual(uses[1][3], "its BASELINES; a")

    def test_word_boundary(self):
        self.assertEqual(ctv.concordance(["aggregate gate"], ["gate"], set(), 0), [("gate", 1, 11, "GATE")])


class Replacements(unittest.TestCase):
    def test_pairs_apply_in_order(self):
        self.assertEqual(ctv.apply_replacements("a b c", [("b", "x"), ("x c", "y")]), ("a y", []))

    def test_missing_and_repeated_old_texts_are_reported_and_skipped(self):
        text, problems = ctv.apply_replacements("a a b", [("a", "z"), ("q", "r"), ("b", "c")])
        self.assertEqual(text, "a a c")
        self.assertEqual(problems, [(1, 2, "a"), (2, 0, "q")])

    def test_command_writes_a_new_file_and_refuses_an_existing_one(self):
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            source = os.path.join(folder, "old.md")
            pairs = os.path.join(folder, "pairs.json")
            target = os.path.join(folder, "new.md")
            with open(source, "w", encoding="utf-8", newline="") as handle:
                handle.write("one two\r\nthree\n")
            with open(pairs, "w", encoding="utf-8") as handle:
                json.dump([{"old": "two", "new": "2"}], handle)
            with open(os.devnull, "w") as quiet:
                saved = sys.stdout, sys.stderr
                sys.stdout = sys.stderr = quiet
                try:
                    first = ctv.main(["replace", source, target, "--pairs", pairs])
                    second = ctv.main(["replace", source, target, "--pairs", pairs])
                finally:
                    sys.stdout, sys.stderr = saved
            self.assertEqual((first, second), (0, 2))
            with open(target, encoding="utf-8", newline="") as handle:
                self.assertEqual(handle.read(), "one 2\r\nthree\n")

    def test_command_writes_nothing_when_a_pair_fails(self):
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            source = os.path.join(folder, "old.md")
            pairs = os.path.join(folder, "pairs.json")
            target = os.path.join(folder, "new.md")
            with open(source, "w", encoding="utf-8") as handle:
                handle.write("one two\n")
            with open(pairs, "w", encoding="utf-8") as handle:
                json.dump([{"old": "two", "new": "2"}, {"old": "four", "new": "4"}], handle)
            with open(os.devnull, "w") as quiet:
                saved = sys.stdout
                sys.stdout = quiet
                try:
                    status = ctv.main(["replace", source, target, "--pairs", pairs])
                finally:
                    sys.stdout = saved
            self.assertEqual(status, 1)
            self.assertFalse(os.path.exists(target))


if __name__ == "__main__":
    unittest.main()
