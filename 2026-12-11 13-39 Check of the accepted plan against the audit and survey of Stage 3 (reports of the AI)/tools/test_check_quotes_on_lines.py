"""Tests of check_quotes_on_lines.py. All texts here are made up for the tests (simulated); none comes from a project file.

Run:  python -I -B test_check_quotes_on_lines.py
"""
import importlib.util
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("check_quotes_on_lines", str(HERE / "check_quotes_on_lines.py"))
tool = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tool)

DOCUMENT = "First line with **bold** words.\nSecond line holds `code`  and   spaces.\nThird line.\n"
LINES = ["First line with **bold** words.", "Second line holds `code`  and   spaces.", "Third line."]


class LocatePieceTests(unittest.TestCase):
    def test_exact_piece_on_cited_line(self):
        self.assertEqual(tool.locate_piece("with **bold** words", LINES, 1), ("exact", 1))

    def test_piece_found_only_after_normalisation(self):
        self.assertEqual(tool.locate_piece("holds code and spaces", LINES, 2), ("normalised", 2))

    def test_piece_on_another_line(self):
        self.assertEqual(tool.locate_piece("Third line", LINES, 1), ("other_line", 3))

    def test_piece_nowhere(self):
        self.assertEqual(tool.locate_piece("no such words", LINES, 1), ("nowhere", 0))

    def test_line_number_outside_document(self):
        self.assertEqual(tool.locate_piece("First", LINES, 4), ("bad_line", 0))
        self.assertEqual(tool.locate_piece("First", LINES, 0), ("bad_line", 0))

    def test_empty_piece_is_not_found(self):
        self.assertEqual(tool.locate_piece("", LINES, 1), ("nowhere", 0))


class CheckTableTests(unittest.TestCase):
    def test_counts_add_up_and_failures_are_listed(self):
        rows = [
            {"id": "a", "line": "1", "quote": "First line"},
            {"id": "b", "line": "2", "quote": "holds code and"},
            {"id": "c", "line": "1", "quote": "Third line"},
            {"id": "d", "line": "x", "quote": "First line"},
        ]
        counts, failing = tool.check_table(DOCUMENT, rows, "id", "line", "quote")
        self.assertEqual(counts, {"exact": 1, "normalised": 1, "other_line": 1, "nowhere": 0, "bad_line": 1})
        self.assertEqual(sum(counts.values()), len(rows))
        self.assertEqual([item[0] for item in failing], ["c", "d"])

    def test_normalise(self):
        self.assertEqual(tool.normalise("  A **B**\t`c`  D "), "a b c d")


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]])
