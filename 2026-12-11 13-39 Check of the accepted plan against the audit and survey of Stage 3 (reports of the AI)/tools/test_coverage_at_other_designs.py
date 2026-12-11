"""Tests of coverage_at_other_designs.py. The parsing tests need no project file; the last test runs a small SIMULATED case through the plan's check program when the environment variable PLAN_CHECK_4 names it, and is skipped otherwise. Written by the AI (Claude Fable 5.2) on 2026-12-11."""
import contextlib
import io
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coverage_at_other_designs as tool


class ParseDesign(unittest.TestCase):
    def test_plain_and_repeated_values(self):
        self.assertEqual(tool.parse_design("a=0.01,0.02,0.03"), ("a", [0.01, 0.02, 0.03]))
        self.assertEqual(tool.parse_design("b=0.0141x4,0.02"), ("b", [0.0141] * 4 + [0.02]))

    def test_refuses_bad_designs(self):
        for text in ("no_equals_sign", "a=0.01,0.02", "=0.01,0.02,0.03", "a=0.01,-0.02,0.03", "a=0.01x61"):
            with self.assertRaises(ValueError):
                tool.parse_design(text)


class MainRefusals(unittest.TestCase):
    def test_draws_out_of_bounds_and_bad_design(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(tool.main(["--check-program", "unused", "--design", "a=0.01,0.02,0.03", "--draws", "0"]), 2)
            self.assertEqual(tool.main(["--check-program", "unused", "--design", "a=0.01"]), 2)
        self.assertEqual(out.getvalue().count("refused"), 2)


@unittest.skipUnless(os.environ.get("PLAN_CHECK_4"), "PLAN_CHECK_4 is not set")
class SmallSimulatedRun(unittest.TestCase):
    def test_table_form_and_bounds(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = tool.main(["--check-program", os.environ["PLAN_CHECK_4"], "--design", "small=0.02x4", "--taus", "0.01,0.1", "--draws", "400", "--seed", "1"])
        lines = out.getvalue().strip().split("\n")
        self.assertEqual(code, 0)
        self.assertTrue(lines[0].startswith("SIMULATED"))
        self.assertEqual(len(lines), 2 + 2 + 1)
        for line in lines[2:4]:
            fields = line.split("\t")
            self.assertEqual(len(fields), 8)
            self.assertTrue(all(0.0 <= float(value) <= 1.0 for value in fields[3:6]))


if __name__ == "__main__":
    unittest.main()
