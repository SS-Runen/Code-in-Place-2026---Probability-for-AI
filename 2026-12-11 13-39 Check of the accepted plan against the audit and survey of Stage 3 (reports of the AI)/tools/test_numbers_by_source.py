"""Tests of numbers_by_source.py. All texts here are made up for the tests (simulated); none comes from a project file.

Run:  python -I -B test_numbers_by_source.py
"""
import importlib.util
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("numbers_by_source", str(HERE / "numbers_by_source.py"))
tool = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tool)

SKIP = list(tool.ALWAYS_SKIPPED)


def tokens(line, skip=SKIP):
    return [entry["token"] for entry in tool.numbers_of_line(line, skip)]


class FindingNumbersTests(unittest.TestCase):
    def test_thousands_commas_and_lists(self):
        self.assertEqual(tokens("needs 1,439 to 28,799 copies; lines 5, 8, 11"), ["1,439", "28,799", "5", "8", "11"])
        self.assertEqual(tokens("ranks 5,8,11"), ["5", "8", "11"])

    def test_decimals_percent_and_endings(self):
        self.assertEqual(tokens("shares 0.0588, 0.0401 and 78.4%; a 10x error; the 95th percentile"), ["0.0588", "0.0401", "78.4%", "10x", "95th"])

    def test_exponent(self):
        entries = tool.numbers_of_line("tolerance 1e-9 holds", SKIP)
        self.assertEqual(entries[0]["token"], "1e-9")
        self.assertEqual(entries[0]["value"], Decimal("1e-9"))

    def test_dates_and_times_are_skipped(self):
        self.assertEqual(tokens("on 2026-12-10 at 13:32:06 the cutoff 2018-12 held 971 months"), ["971"])

    def test_identifiers_are_skipped_with_a_pattern(self):
        self.assertEqual(tokens("under G1-05 and PRE-2 the share is 0.20", SKIP + [r"\b(?:G1|PRE)-\d+\b"]), ["0.20"])

    def test_digits_inside_words_are_not_numbers(self):
        self.assertEqual(tokens("file entity_master_v1 and sha256 and Q4"), [])

    def test_positions_stay_the_same_after_blanking(self):
        line = "on 2026-12-10 the count was 150"
        entry = tool.numbers_of_line(line, SKIP)[0]
        self.assertEqual(line[entry["start"]:entry["end"]], "150")


class ValueTests(unittest.TestCase):
    def test_significant_digits(self):
        self.assertEqual(tool.significant_digits(Decimal("0.20")), 1)
        self.assertEqual(tool.significant_digits(Decimal("12880")), 4)
        self.assertEqual(tool.significant_digits(Decimal("0.0588")), 3)
        self.assertEqual(tool.significant_digits(Decimal("0")), 0)
        self.assertEqual(tool.significant_digits(Decimal("150")), 2)

    def test_value_text(self):
        self.assertEqual(tool.value_text(Decimal("0.20")), "0.2")
        self.assertEqual(tool.value_text(Decimal("12880")), "12880")
        self.assertEqual(tool.value_text(Decimal("1e-9")), "0.000000001")


class LookUpTests(unittest.TestCase):
    REFERENCE = [(Decimal("0.4675"), 4), (Decimal("12880"), 0), (Decimal("0.784"), 3), (Decimal("0.2"), 1)]

    def test_same(self):
        self.assertEqual(tool.look_up(Decimal("12880"), 0, self.REFERENCE), "same")
        self.assertEqual(tool.look_up(Decimal("0.20"), 2, self.REFERENCE), "same")

    def test_scaled_by_100(self):
        self.assertEqual(tool.look_up(Decimal("78.4"), 1, self.REFERENCE), "scaled")

    def test_rounded(self):
        self.assertEqual(tool.look_up(Decimal("0.47"), 2, self.REFERENCE), "rounded")
        self.assertEqual(tool.look_up(Decimal("46.8"), 1, self.REFERENCE), "rounded")

    def test_rounding_is_half_up_and_needs_two_significant_digits(self):
        self.assertEqual(tool.look_up(Decimal("0.46"), 2, self.REFERENCE), "")
        self.assertEqual(tool.look_up(Decimal("0.5"), 1, self.REFERENCE), "")

    def test_absent(self):
        self.assertEqual(tool.look_up(Decimal("0.684"), 3, self.REFERENCE), "")


class TableTests(unittest.TestCase):
    def test_rows_references_and_inventory(self):
        document = "The chance is 0.4675 at n = 150.\nA new figure 68.4% stands here on 2026-12-10.\n"
        references = [("output", [(Decimal("0.4675"), 4)]), ("old_text", [(Decimal("150"), 0)])]
        inventories = [{1: ["chance is 0.4675 at"]}]
        header, rows = tool.build_rows(document, references, inventories, SKIP, 1, 0)
        self.assertEqual(header, ["line", "token", "value", "strength", "context", "output", "old_text", "found_in_any_reference", "in_inventory"])
        by_token = {row[1]: row for row in rows}
        self.assertEqual(by_token["0.4675"][5:9], ["same", "", "yes", "yes"])
        self.assertEqual(by_token["150"][5:9], ["", "same", "yes", "no"])
        self.assertEqual(by_token["68.4%"][3], "strong")
        self.assertEqual(by_token["68.4%"][5:9], ["", "", "no", "no"])
        self.assertEqual(len(rows), 3)

    def test_line_range(self):
        document = "a 111\nb 222\nc 333\n"
        _, rows = tool.build_rows(document, [], [], SKIP, 2, 2)
        self.assertEqual([row[1] for row in rows], ["222"])

    def test_main_writes_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            document = Path(folder) / "d.md"
            reference = Path(folder) / "r.txt"
            output = Path(folder) / "o.tsv"
            document.write_text("value 0.4675 and 999\n", encoding="utf-8")
            reference.write_text("printed 0.4675\n", encoding="utf-8")
            arguments = ["--document", str(document), "--reference", f"ref={reference}", "--output", str(output)]
            self.assertEqual(tool.main(arguments), 0)
            first = output.read_text(encoding="utf-8")
            self.assertIn("0.4675", first)
            self.assertEqual(tool.main(arguments), 2)
            self.assertEqual(output.read_text(encoding="utf-8"), first)
            self.assertEqual(tool.main(arguments + ["--overwrite"]), 0)


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]])
