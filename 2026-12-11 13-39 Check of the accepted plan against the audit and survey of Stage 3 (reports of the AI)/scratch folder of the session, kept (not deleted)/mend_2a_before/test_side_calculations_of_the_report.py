"""Tests of side_calculations_of_the_report.py (written by the AI, Claude Fable 5.2). All inputs are made up; none is project data."""

import math
import os
import sys
import unittest
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import side_calculations_of_the_report as side


def band_rule_stub(candidates, draw_probability):
    """A plain statement of the rule for two candidates on identical companies: the cheaper one wins when its mean difference to the other is above -0.67448975 standard errors."""
    by_id = {candidate["model_id"]: candidate["company_means"] for candidate in candidates}
    companies = sorted(by_id["dear"])
    differences = [by_id["cheap"][company] - by_id["dear"][company] for company in companies]
    mean = sum(differences) / len(differences)
    variance = sum((value - mean) ** 2 for value in differences) / (len(differences) - 1)
    standard_error = math.sqrt(variance / len(differences))
    return {"winner_model_id": "cheap" if mean >= -0.67448975 * standard_error else "dear"}


class Periods(unittest.TestCase):
    def test_months(self):
        self.assertEqual(side.months_in_window("1946-01", "2026-11"), 971)
        self.assertEqual(side.months_in_window("2019-01", "2026-11"), 95)

    def test_periods_of_the_test_window_of_the_earlier_cutoff(self):
        self.assertEqual(side.periods_of_window("2019-01", "2026-11", 12), (95, 83, 7))
        self.assertEqual(side.periods_of_window("2019-01", "2026-11", 60), (95, 35, 1))

    def test_no_buy_month_gives_no_period(self):
        self.assertEqual(side.periods_of_window("2023-01", "2026-11", 60), (47, 0, 0))


class Power(unittest.TestCase):
    def test_normal_formula(self):
        self.assertAlmostEqual(side.detectable_gain_normal(30, 0.05, 0.80), 0.4540, places=4)

    def test_exact_t_is_larger_and_close(self):
        exact = side.detectable_gain_exact_t(30, 0.05, 0.80)
        self.assertAlmostEqual(exact, 0.465, places=3)
        self.assertGreater(exact, side.detectable_gain_normal(30, 0.05, 0.80))


class BenjaminiHochberg(unittest.TestCase):
    def test_harmonic_number(self):
        self.assertEqual(side.harmonic_number(4), Fraction(25, 12))

    def test_bound_is_capped_at_one(self):
        self.assertEqual(side.bh_bound_under_arbitrary_dependence(0.9, 10), 1.0)
        self.assertAlmostEqual(side.bh_bound_under_arbitrary_dependence(0.10, 144), 0.555, places=3)

    def test_float_ties(self):
        counts = [len(side.ranks_where_double_precision_breaks_the_tie("0.10", tests)) for tests in (144, 800, 1440, 2880, 16, 9, 14, 37)]
        self.assertEqual(sum(counts), 80)
        self.assertIn(43, side.ranks_where_double_precision_breaks_the_tie("0.10", 144))

    def test_not_applicable_when_the_number_of_values_is_not_whole(self):
        self.assertIsNone(side.ranks_where_double_precision_breaks_the_tie("0.3", 10))


class WinnerRule(unittest.TestCase):
    def test_closed_form(self):
        self.assertAlmostEqual(side.closed_form_share_cheaper_wins(0.0), 0.75, places=6)
        self.assertAlmostEqual(side.closed_form_share_cheaper_wins(3.0), 0.0100, places=4)

    def test_simulation_is_reproducible_and_near_the_closed_form(self):
        first = side.share_cheaper_wins(band_rule_stub, 1.0, 100, 2000, 7)
        second = side.share_cheaper_wins(band_rule_stub, 1.0, 100, 2000, 7)
        self.assertEqual(first, second)
        self.assertLess(abs(first - side.closed_form_share_cheaper_wins(1.0)), 0.04)

    def test_simulation_counts_only_the_cheaper_model(self):
        self.assertEqual(side.share_cheaper_wins(lambda candidates, probability: {"winner_model_id": "dear"}, 0.0, 10, 20, 1), 0.0)
        self.assertEqual(side.share_cheaper_wins(lambda candidates, probability: {"winner_model_id": "cheap"}, 0.0, 10, 20, 1), 1.0)

    def test_a_raising_rule_is_reported_not_raised(self):
        def raising(candidates, probability):
            raise ValueError("made-up refusal")
        lines = side.describe_company_set_case(raising, side.built_in_company_set_cases()[0])
        self.assertTrue(any("raised ValueError: made-up refusal" in line for line in lines))
        self.assertTrue(any("shared by all: 1" in line for line in lines))

    def test_shared_company_means_of_the_second_built_in_case(self):
        lines = side.describe_company_set_case(lambda candidates, probability: {"winner_model_id": "B_cheap", "diagnostic_strictly_highest_model_id": "B_cheap", "ladder_table": []}, side.built_in_company_set_cases()[1])
        self.assertTrue(any("A_dear -0.9500 | B_cheap -1.6000" in line for line in lines))


class SplitTable(unittest.TestCase):
    def test_counts_and_summary(self):
        rows = [{"s": "x", "side": "train"}] * 8 + [{"s": "x", "side": "test"}] * 2 + [{"s": "y", "side": "train"}] * 5 + [{"s": "y", "side": "test"}] * 1
        counts = side.training_share_by_stratum(rows, "s", "side", "train")
        self.assertEqual(counts, {"x": (10, 8), "y": (6, 5)})
        summary = side.summary_of_training_shares(counts, "0.2")
        self.assertEqual(summary["strata"], 2)
        self.assertEqual(summary["smallest"][1], "x")
        self.assertEqual(summary["strata_where_test_share_times_size_is_whole"], 1)
        self.assertAlmostEqual(summary["largest_relative_difference_of_the_two_weights_percent"], 100.0 * ((5 / 6) / 0.8 - 1.0), places=9)


class Claims(unittest.TestCase):
    def test_way_of_checking(self):
        self.assertEqual(side.way_of_checking("Program test (same as for line 409)"), "program test")
        self.assertTrue(side.way_of_checking("guess").startswith("other: "))

    def test_counts(self):
        rows = [
            {"class": "rule", "how_to_check": "program test", "repeats_id": ""},
            {"class": "rule", "how_to_check": "program test: fixture", "repeats_id": " "},
            {"class": "closed-form", "how_to_check": "arithmetic", "repeats_id": ""},
            {"class": "closed-form", "how_to_check": "arithmetic", "repeats_id": "A-003"},
        ]
        counts = side.counts_of_claims(rows)
        self.assertEqual((counts["rows"], counts["repeating_rows"], counts["distinct_claims"]), (4, 1, 3))
        self.assertEqual(counts["by_class"]["rule"], 2)
        self.assertEqual(counts["by_class_and_way"][("closed-form", "arithmetic")], 1)

    def test_claims_per_section(self):
        lines = ["intro", "## One", "text", "## Two", "text", "text"]
        headings = side.headings_of_document(lines, "## ")
        self.assertEqual(headings, [(2, "One"), (4, "Two")])
        self.assertEqual(side.section_of_line(headings, 1), "before the first heading")
        self.assertEqual(side.section_of_line(headings, 3), "One")
        self.assertEqual(side.section_of_line(headings, 6), "Two")
        rows = [
            {"line": "3", "class": "rule", "repeats_id": ""},
            {"line": "5-6", "class": "rule", "repeats_id": ""},
            {"line": "6", "class": "closed-form", "repeats_id": ""},
            {"line": "6", "class": "closed-form", "repeats_id": "X"},
        ]
        per_section = side.distinct_claims_per_section(rows, headings)
        self.assertEqual(per_section["One"]["rule"], 1)
        self.assertEqual(per_section["Two"]["rule"], 1)
        self.assertEqual(per_section["Two"]["closed-form"], 1)


if __name__ == "__main__":
    unittest.main()
