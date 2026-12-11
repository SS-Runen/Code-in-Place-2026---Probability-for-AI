"""Tests of side_calculations_of_the_report.py (written by the AI, Claude Fable 5.2). All inputs are made up; none is project data."""

import math
import os
import random
import sys
import tempfile
import unittest
from decimal import Decimal
from fractions import Fraction
from statistics import NormalDist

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


class PairedNumbers(unittest.TestCase):
    """Every line here is made up; none comes from a project file or from a saved output."""

    def test_numbers_of_a_line(self):
        line = "companies   30 | rule says 'no gain' in 0.0625 | noise floor (95th percentile) +0.01638 | 12-bin model | 2,000 series | h12 | centre −0.0016"
        self.assertEqual([printed for printed, _ in side.numbers_of_line(line)], ["30", "0.0625", "+0.01638", "12", "2,000", "−0.0016"])
        self.assertEqual([value for _, value in side.numbers_of_line(line)], [Decimal("30"), Decimal("0.0625"), Decimal("0.01638"), Decimal("12"), Decimal("2000"), Decimal("-0.0016")])

    def test_a_list_without_spaces_and_a_version_number(self):
        self.assertEqual([printed for printed, _ in side.numbers_of_line("deltas 0,0.5,1,2,3")], ["0", "0.5", "1", "2", "3"])
        self.assertEqual(side.numbers_of_line("version 1.2.3"), [])
        self.assertEqual(side.numbers_of_line("the 2.5th and the 97.5th percentile of 2,000th"), [])
        self.assertEqual([printed for printed, _ in side.numbers_of_line("0.1/144 = 0.00069 at 10%: from 1946-01 on")], ["0.1", "144", "0.00069", "10", "1946", "01"])

    def test_skeleton(self):
        self.assertEqual(side.skeleton_of_line("share 0.944 of 2,000 cases"), "share # of # cases")
        self.assertEqual(side.skeleton_of_line("share 0.965 of 2,000 cases"), side.skeleton_of_line("share 0.944 of 2,000 cases"))

    def test_ranges(self):
        self.assertEqual(side.ranges_from_text("5-7,11"), [(5, 7), (11, 11)])
        for wrong in ("0-3", "7-5", "5-7,7-9"):
            with self.assertRaises(ValueError):
                side.ranges_from_text(wrong)

    def test_rows_with_shares(self):
        first = [(5, "companies 30 | share 0.0600 | gain +0.0210")]
        second = [(8, "companies 30 | share 0.0625 | gain +0.0187")]
        rows = side.paired_number_rows(first, second, share_positions=(2,), first_trials=20000, second_trials=20000)
        self.assertEqual([(row["first_line"], row["second_line"], row["position"]) for row in rows], [(5, 8, 1), (5, 8, 2), (5, 8, 3)])
        self.assertEqual(rows[0]["difference"], Decimal("0"))
        self.assertEqual(rows[1]["difference"], Decimal("0.0025"))
        self.assertEqual(rows[2]["difference"], Decimal("-0.0023"))
        # By hand: 0.06 * 0.94 / 20000 + 0.0625 * 0.9375 / 20000 = 5.7496875e-06; its square root is 0.00239785; 0.0025 / 0.00239785 = 1.0426.
        self.assertAlmostEqual(rows[1]["standard_error"], 0.00239785, places=7)
        self.assertAlmostEqual(rows[1]["difference_in_standard_errors"], 1.0426, places=3)
        self.assertIsNone(rows[0]["standard_error"])
        self.assertAlmostEqual(rows[2]["ratio"], 0.0187 / 0.0210, places=12)
        self.assertTrue(all(row["same_words"] for row in rows))

    def test_shares_that_are_both_zero_and_a_number_that_is_no_share(self):
        rows = side.paired_number_rows([(1, "share 0.0000")], [(1, "share 0.0000")], share_positions=(1,), first_trials=300, second_trials=300)
        self.assertEqual(rows[0]["standard_error"], 0.0)
        self.assertIsNone(rows[0]["difference_in_standard_errors"])
        with self.assertRaises(ValueError):
            side.paired_number_rows([(1, "companies 30")], [(1, "companies 30")], share_positions=(1,), first_trials=300, second_trials=300)

    def test_lines_with_different_counts_and_different_words(self):
        rows = side.paired_number_rows([(1, "a 1 b 2"), (2, "gain 0.5")], [(4, "a 1"), (5, "loss 0.25")])
        self.assertEqual((rows[0]["position"], rows[0]["first"], rows[0]["second"]), (0, "2 numbers", "1 numbers"))
        self.assertEqual((rows[1]["position"], rows[1]["same_words"], rows[1]["difference"], rows[1]["ratio"]), (1, False, Decimal("-0.25"), 0.5))
        with self.assertRaises(ValueError):
            side.paired_number_rows([(1, "a 1")], [])

    def test_reading_chosen_lines_stops_early_and_refuses_what_is_missing_or_too_long(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "made up output.txt")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("one 1\ntwo 2\nthree 3\nfour 4\n")
            self.assertEqual(side.read_chosen_lines(path, [(2, 3)], 100), [(2, "two 2"), (3, "three 3")])
            self.assertEqual(side.read_chosen_lines(path, [(1, 1), (4, 4)], 100), [(1, "one 1"), (4, "four 4")])
            self.assertEqual(side.read_chosen_lines(path, [(1, 1)], 5), [(1, "one 1")])
            with self.assertRaises(SystemExit):
                side.read_chosen_lines(path, [(4, 5)], 100)
            with self.assertRaises(SystemExit):
                side.read_chosen_lines(path, [(1, 1)], 3)


class FloorPrecisionBrackets(unittest.TestCase):
    def test_rank_weight_and_means_for_200_copies(self):
        # By hand: position 199 x 0.95 = 189.05 counted from 0, so the floor lies between the sorted values of rank 190 and 191 with weight 1/20 on rank 191; the means of the two Beta distributions are 10/201 and 11/201.
        brackets = side.floor_exceedance_brackets(200, "0.95", 0.025, 0.975)
        self.assertEqual(brackets["rank_below"], 190)
        self.assertEqual(brackets["weight_on_rank_above"], Fraction(1, 20))
        self.assertAlmostEqual(brackets["mean_low"], 10 / 201, places=15)
        self.assertAlmostEqual(brackets["mean_high"], 11 / 201, places=15)
        self.assertAlmostEqual(brackets["mean_first_order"], 0.95 * 11 / 201 + 0.05 * 10 / 201, places=15)
        for low, high in (brackets["lower_percentile"], brackets["upper_percentile"]):
            self.assertLess(low, high)
        self.assertLess(brackets["lower_percentile"][1], brackets["mean_low"])
        self.assertGreater(brackets["upper_percentile"][0], brackets["mean_high"])

    def test_a_whole_position_gives_one_distribution(self):
        # 201 copies: position 200 x 0.95 = 190 exactly, so the floor is the sorted value of rank 191 itself; the share above it is Beta(11, 191) with mean 11/202.
        brackets = side.floor_exceedance_brackets(201, "0.95", 0.025, 0.975)
        self.assertEqual(brackets["rank_below"], 191)
        self.assertEqual(brackets["weight_on_rank_above"], 0)
        self.assertEqual(brackets["mean_low"], brackets["mean_high"])
        self.assertAlmostEqual(brackets["mean_high"], 11 / 202, places=15)
        self.assertEqual(brackets["lower_percentile"][0], brackets["lower_percentile"][1])

    def test_one_copy_is_its_own_floor(self):
        # One copy: position 0 x 0.95 = 0, so the floor is the one value itself; the share above it is Beta(1, 1), the uniform distribution on 0 to 1: mean 1/2, percentiles at 0.025 and 0.975 equal to 0.025 and 0.975.
        brackets = side.floor_exceedance_brackets(1, "0.95", 0.025, 0.975)
        self.assertEqual((brackets["rank_below"], brackets["weight_on_rank_above"]), (1, 0))
        self.assertEqual(brackets["mean_high"], 0.5)
        self.assertAlmostEqual(brackets["lower_percentile"][1], 0.025, places=12)
        self.assertAlmostEqual(brackets["upper_percentile"][1], 0.975, places=12)

    def test_a_quantile_without_a_sorted_value_is_refused(self):
        for copies, quantile_text in ((0, "0.95"), (3, "1.5"), (3, "-0.1")):
            with self.assertRaises(ValueError):
                side.floor_exceedance_brackets(copies, quantile_text, 0.025, 0.975)
        with self.assertRaises(ValueError):
            side.floor_exceedance_brackets(200, "0.95", 0.025, 0.975, simulated_floors=1)

    def test_standard_errors_of_a_simulated_estimate(self):
        # 201 copies: the share above the floor is Beta(11, 191) exactly (see the test above), so the standard error of a mean of n simulated shares is sqrt(11 x 191 / (202^2 x 203)) / sqrt(n).
        brackets = side.floor_exceedance_brackets(201, "0.95", 0.025, 0.975, simulated_floors=10000)
        self.assertAlmostEqual(brackets["simulation_standard_error_of_the_mean"], math.sqrt(11 * 191 / (202 ** 2 * 203)) / 100, places=12)
        # Uniform case (1 copy, Beta(1, 1), density 1 everywhere): the standard error of a sample percentile at q is sqrt(q (1 - q) / n).
        uniform = side.floor_exceedance_brackets(1, "0.95", 0.025, 0.975, simulated_floors=10000)
        self.assertAlmostEqual(uniform["simulation_standard_error_of_the_lower_percentile"], math.sqrt(0.025 * 0.975 / 10000), places=12)
        self.assertAlmostEqual(uniform["simulation_standard_error_of_the_upper_percentile"], math.sqrt(0.025 * 0.975 / 10000), places=12)
        self.assertNotIn("simulation_standard_error_of_the_mean", side.floor_exceedance_brackets(1, "0.95", 0.025, 0.975))

    def test_least_distance_outside(self):
        self.assertEqual(side.least_distance_outside("0.0544", 0.04975, 0.05473), 0.0)
        # 0.0549 stands for a value of at least 0.05485; the bracket ends at 0.05473, so the least distance is 0.00012.
        self.assertAlmostEqual(side.least_distance_outside("0.0549", 0.04975, 0.05473), 0.00012, places=12)
        self.assertAlmostEqual(side.least_distance_outside("0.0495", 0.04975, 0.05473), 0.0002, places=12)

    def test_rows_set_printed_values_beside_the_brackets(self):
        rows = side.floor_precision_rows([(200, "0.0544", "0.0279", "0.0897"), (201, None, None, None)], "0.95", 0.025, 0.975, simulated_floors=20000)
        self.assertEqual(len(rows), 6)
        self.assertEqual([row["quantity"] for row in rows[:3]], ["mean", "percentile at 0.025", "percentile at 0.975"])
        self.assertEqual(rows[0]["distance_outside"], 0.0)
        self.assertGreater(rows[1]["distance_outside"], 0.0)
        for row in rows[:3]:
            self.assertTrue(row["low"] <= row["normal"] <= row["high"])
            self.assertAlmostEqual(row["distance_from_normal"], side.least_distance_outside(row["printed"], row["normal"], row["normal"]), places=15)
            self.assertAlmostEqual(row["distance_from_normal_in_standard_errors"], row["distance_from_normal"] / row["standard_error"], places=12)
        for row in rows[3:]:
            # 201 copies: the floor is one sorted value, so the bracket has no width and the value for normal gains is the Beta value itself.
            self.assertAlmostEqual(row["normal"], row["high"], places=9)
            self.assertIsNone(row["printed"])
            self.assertIsNone(row["distance_outside"])
            self.assertIsNone(row["distance_from_normal"])
            self.assertIsNone(row["distance_from_normal_in_standard_errors"])
            self.assertIsNotNone(row["standard_error"])
        without = side.floor_precision_rows([(200, "0.0544", "0.0279", "0.0897")], "0.95", 0.025, 0.975)
        self.assertTrue(all(row["standard_error"] is None and row["distance_from_normal_in_standard_errors"] is None for row in without))


class FloorPrecisionForNormalGains(unittest.TestCase):
    def test_the_integral_with_weight_0_equals_the_closed_form(self):
        # With weight 0 the floor is the sorted value of rank k itself, and the share above it is Beta(N - k + 1, k) in closed form. The integral conditions on the value of rank k + 1 instead, so this compares two different routes to the same number. Tolerance 1e-9: the integration is asked for an absolute error of 1e-13, and scipy's Beta distribution function is good to about 1e-14.
        from scipy import stats
        for copies, rank in ((200, 190), (2200, 2090), (20, 19)):
            closed_form = stats.beta(copies - rank + 1, rank)
            for share in (0.02, 0.05, 0.09, 0.3):
                self.assertAlmostEqual(side.probability_share_above_floor_at_most(copies, rank, 0.0, share), float(closed_form.cdf(share)), delta=1e-9)

    def test_a_weight_near_1_approaches_the_closed_form_of_the_next_rank(self):
        # With weight near 1 the floor is nearly the sorted value of rank k + 1, whose share above is Beta(N - k, k + 1). Tolerance 1e-4: the weight 0.999999 leaves one millionth of the gap between the two sorted values, which moves the probability by far less than that.
        from scipy import stats
        closed_form = stats.beta(200 - 190, 191)
        for share in (0.03, 0.05, 0.09):
            self.assertAlmostEqual(side.probability_share_above_floor_at_most(200, 190, 0.999999, share), float(closed_form.cdf(share)), delta=1e-4)

    def test_the_probability_rises_with_the_weight_and_with_the_share(self):
        # More weight on the higher sorted value raises the floor, so the share above it is smaller and 'share at most s' is more probable.
        values = [side.probability_share_above_floor_at_most(200, 190, weight, 0.05) for weight in (0.0, 0.05, 0.5, 0.95)]
        self.assertEqual(values, sorted(values))
        self.assertLess(values[0], values[-1])
        along = [side.probability_share_above_floor_at_most(200, 190, 0.05, share) for share in (0.0, 0.02, 0.05, 0.09, 0.3, 1.0)]
        self.assertEqual(along, sorted(along))
        self.assertEqual((along[0], along[-1]), (0.0, 1.0))

    def test_the_largest_value_as_floor_and_refused_arguments(self):
        from scipy import stats
        self.assertAlmostEqual(side.probability_share_above_floor_at_most(20, 20, 0.0, 0.1), float(stats.beta(1, 20).cdf(0.1)), places=14)
        for copies, rank, weight in ((20, 20, 0.5), (20, 0, 0.0), (20, 21, 0.0), (20, 19, 1.0), (20, 19, -0.1)):
            with self.assertRaises(ValueError):
                side.probability_share_above_floor_at_most(copies, rank, weight, 0.1)

    def test_values_for_normal_gains_lie_inside_the_brackets(self):
        for copies in (20, 200):
            brackets = side.floor_exceedance_brackets(copies, "0.95", 0.025, 0.975)
            normal = side.floor_exceedance_for_normal_gains(copies, "0.95", 0.025, 0.975)
            self.assertTrue(brackets["mean_low"] < normal["mean"] < brackets["mean_high"])
            for name in ("lower_percentile", "upper_percentile"):
                self.assertTrue(brackets[name][0] < normal[name] < brackets[name][1])
                # The percentile is a root: the probability at it equals the nominal probability. Tolerance 1e-9, far above the root finder's 1e-13 and the integration's 1e-13.
            self.assertAlmostEqual(side.probability_share_above_floor_at_most(copies, brackets["rank_below"], float(brackets["weight_on_rank_above"]), normal["lower_percentile"]), 0.025, delta=1e-9)
            self.assertAlmostEqual(side.probability_share_above_floor_at_most(copies, brackets["rank_below"], float(brackets["weight_on_rank_above"]), normal["upper_percentile"]), 0.975, delta=1e-9)

    def test_against_a_simulation_with_normal_draws(self):
        # SIMULATED standard normal draws (seed 20261211), not data. 6,000 samples of 20 draws; the floor is 0.95 x the 19th + 0.05 x the 20th sorted value, as numpy's 0.95 quantile of 20 values.
        generator = random.Random(20261211)
        standard_normal = NormalDist()
        shares = []
        for _ in range(6000):
            values = sorted(generator.gauss(0.0, 1.0) for _ in range(20))
            shares.append(1.0 - standard_normal.cdf(0.95 * values[18] + 0.05 * values[19]))
        normal = side.floor_exceedance_for_normal_gains(20, "0.95", 0.025, 0.975)
        # Mean: the share has a standard deviation of about 0.06 (Beta(2, 19): 0.0626), so the mean of 6,000 samples has a standard error of about 0.0008; the tolerance 0.004 is 5 standard errors.
        self.assertAlmostEqual(sum(shares) / 6000, normal["mean"], delta=0.004)
        # Distribution function at three shares: a simulated proportion of 6,000 samples has a standard error of at most sqrt(0.25 / 6000) = 0.0065; the tolerance 0.03 is 4.6 standard errors.
        for share in (0.04, 0.08, 0.15):
            self.assertAlmostEqual(sum(1 for value in shares if value <= share) / 6000, side.probability_share_above_floor_at_most(20, 19, 0.05, share), delta=0.03)

    def test_the_law_of_a_sorted_value_and_the_interpolated_floor_against_a_simulation(self):
        # SIMULATED uniform draws (seed 20261211), not data. 4,000 samples of 20 draws; quantile 0.95: position 19 x 0.95 = 18.05, so rank 19 with weight 0.05 on rank 20.
        generator = random.Random(20261211)
        above_rank_19, above_floor = [], []
        for _ in range(4000):
            values = sorted(generator.random() for _ in range(20))
            above_rank_19.append(1.0 - values[18])
            above_floor.append(1.0 - (0.95 * values[18] + 0.05 * values[19]))
        brackets = side.floor_exceedance_brackets(20, "0.95", 0.025, 0.975)
        self.assertEqual((brackets["rank_below"], brackets["weight_on_rank_above"]), (19, Fraction(1, 20)))
        # The share above the value of rank 19 of 20 is Beta(2, 19): mean 2/21 = 0.0952, standard deviation sqrt(2 x 19 / (21^2 x 22)) = 0.0626, so the mean of 4,000 samples has the standard error 0.00099; the tolerance 0.005 is 5 standard errors.
        self.assertAlmostEqual(sum(above_rank_19) / 4000, brackets["mean_high"], delta=0.005)
        # For uniform draws the share above the interpolated floor is linear in the two sorted values, so its mean is exactly the first-order value 0.95 x 2/21 + 0.05 x 1/21 = 0.0929; same tolerance.
        mean_above_floor = sum(above_floor) / 4000
        self.assertAlmostEqual(mean_above_floor, brackets["mean_first_order"], delta=0.005)
        self.assertTrue(brackets["mean_low"] < mean_above_floor < brackets["mean_high"])
        # The 97.5th percentile of the simulated shares lies between the two ends of the bracket, widened by 0.01 for the error of a percentile taken from 4,000 samples (about 0.004 here: sqrt(0.025 x 0.975 / 4000) = 0.0025 divided by a density near 0.6).
        upper = sorted(above_floor)[int(0.975 * 4000)]
        self.assertTrue(brackets["upper_percentile"][0] - 0.01 <= upper <= brackets["upper_percentile"][1] + 0.01)

    def test_printed_value_inside(self):
        self.assertTrue(side.printed_value_inside("0.0544", 0.04975, 0.05473))
        self.assertTrue(side.printed_value_inside("0.0547", 0.04975, 0.05473))
        self.assertFalse(side.printed_value_inside("0.0549", 0.04975, 0.05473))
        self.assertFalse(side.printed_value_inside("0.0495", 0.04975, 0.05473))
        self.assertTrue(side.printed_value_inside("0.0498", 0.04975, 0.05473))


if __name__ == "__main__":
    unittest.main()
