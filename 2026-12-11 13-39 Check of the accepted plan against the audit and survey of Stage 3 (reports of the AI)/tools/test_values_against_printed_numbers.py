"""Tests of values_against_printed_numbers.py on made-up lines. Written by the AI (Claude Fable 5.2) on 2026-12-11."""
import contextlib
import io
import os
import sys
import tempfile
import unittest
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import values_against_printed_numbers as tool


class ParseValue(unittest.TestCase):
    def test_numbers_and_formulas(self):
        self.assertEqual(tool.parse_value("0.4540"), (Decimal("0.4540"), 4))
        self.assertEqual(tool.parse_value(" 1,439 "), (Decimal("1439"), 0))
        self.assertEqual(tool.parse_value("-0.25"), (Decimal("0.25"), 2))
        self.assertIsNone(tool.parse_value("q/m = 0.10/m"))
        self.assertIsNone(tool.parse_value(""))


class PrintedNumbers(unittest.TestCase):
    def test_separators_percent_and_words(self):
        self.assertEqual(tool.printed_numbers("copies 1,439 and 0.737 spreads"), [(Decimal("1439"), 0), (Decimal("0.737"), 3)])
        self.assertEqual(tool.printed_numbers("share 68.4%"), [(Decimal("68.4"), 1), (Decimal("0.684"), 3)])
        self.assertEqual(tool.printed_numbers("file_v2 and G1-05"), [(Decimal("05"), 0)])

    def test_a_number_inside_a_word_or_after_a_point_is_not_read(self):
        self.assertEqual(tool.printed_numbers("abc123 x.5"), [])


class EqualAfterRounding(unittest.TestCase):
    def test_compared_at_the_smaller_number_of_decimals(self):
        self.assertEqual(tool.equal_after_rounding(Decimal("0.4540"), 4, Decimal("0.454"), 3), 3)
        self.assertEqual(tool.equal_after_rounding(Decimal("0.454"), 3, Decimal("0.45397"), 5), 3)
        self.assertIsNone(tool.equal_after_rounding(Decimal("0.454"), 3, Decimal("0.455"), 3))

    def test_both_rounding_modes_are_accepted(self):
        self.assertEqual(tool.equal_after_rounding(Decimal("0.125"), 3, Decimal("0.13"), 2), 2)
        self.assertEqual(tool.equal_after_rounding(Decimal("0.125"), 3, Decimal("0.12"), 2), 2)


class BestMatch(unittest.TestCase):
    def test_strongest_match_count_and_lines(self):
        lines = ["n = 30 gives 0.45", "exact 0.4540 and again 0.4540", "nothing here", "0.4540 once more"]
        self.assertEqual(tool.best_match(Decimal("0.4540"), 4, lines), (4, 3, [2, 4]))
        self.assertEqual(tool.best_match(Decimal("0.99"), 2, lines), (None, 0, []))


class MainRun(unittest.TestCase):
    def test_table_and_summary(self):
        with tempfile.TemporaryDirectory() as folder:
            values = os.path.join(folder, "values.tsv")
            text = os.path.join(folder, "text.txt")
            with open(values, "w", encoding="utf-8") as handle:
                handle.write("problem\tquantity\tvalue\tnote\nP1\ta\t0.737\t\nP1\tb\tq/m\t\nP1\tc\t12.2\t\nP1\td\t0.999\t\n")
            with open(text, "w", encoding="utf-8") as handle:
                handle.write("first 0.737 spreads\nabout 12 companies\n")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = tool.main(["--values", values, "--text", f"saved={text}"])
            lines = out.getvalue().strip().split("\n")
            self.assertEqual(code, 0)
            self.assertEqual(lines[1].split("\t")[3:], ["3 full", "1", "1"])
            self.assertEqual(lines[2].split("\t")[3], "not_a_number")
            self.assertEqual(lines[3].split("\t")[3:], ["0", "1", "2"])
            self.assertEqual(lines[4].split("\t")[3:], ["none", "0", ""])
            self.assertEqual(lines[5], "summary\trows 4\tnot_a_number 1\tsaved_full 1\tsaved_weaker 1\tsaved_none 1")


if __name__ == "__main__":
    unittest.main()
