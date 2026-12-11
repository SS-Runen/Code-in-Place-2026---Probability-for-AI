"""Tests of plan_check_2a_mended.py. All data in these tests is SIMULATED (random numbers from fixed seeds) or made up by hand, and is labelled so where it appears. Nothing is read from disk except, in the one slow test, the file that the environment variable PLAN_CHECK_2A_REFERENCE names; nothing is written to disk.

Written on 2026-12-11 by a helper agent of the AI (helper `program-writer`, model Claude Fable 5.2).

Run (the quick tests take a few seconds; the slow test about 21 seconds more):
  python -I -B test_plan_check_2a_mended.py
  PLAN_CHECK_2A_REFERENCE="<path of the saved output of the corrected original>" python -I -B test_plan_check_2a_mended.py

Every seed is fixed, so every test gives the same result at every run; the tolerances below say how far the fixed-seed value may lie from the theoretical value and why that is wide enough.
"""
import contextlib
import importlib.util
import io
import math
import os
import sys
import unittest

import numpy as np
from scipy import stats

sys.dont_write_bytecode = True  # no __pycache__ folder beside the program, also when this file is run without -B

PROGRAM_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plan_check_2a_mended.py")


def load_program(path):
    """Loads the program by its path (never by a module name on the search path)."""
    spec = importlib.util.spec_from_file_location("plan_check_2a_mended_loaded_by_path", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


program = load_program(PROGRAM_PATH)

# Small sizes of part C for the quick tests (SIMULATED world): 96 months, 40 + 40 companies, 40 placebo series, 50 resamples, 6 bins.
SMALL_PART_C = dict(months=96, companies_train=40, companies_held=40, placebo_series=40, resamples=50, bins=6)
# Small sizes of part D for the quick tests (SIMULATED world): 40 companies, 48 months, 40 placebo copies.
SMALL_PART_D = dict(companies=40, length=48, copies=40)


class FalseDiscoveryLine(unittest.TestCase):
    """The line at which the original stops."""

    def test_numbers_equal_their_closed_forms(self):
        smallest_step, least_findings = program.false_discovery_numbers()
        self.assertEqual(smallest_step, 0.1 / 144)
        self.assertEqual(least_findings, math.ceil((1 / 201) * 144 / 0.1))
        self.assertEqual(least_findings, 8)
        self.assertEqual("%.5f" % smallest_step, "0.00069")

    def test_line_holds_both_numbers_and_the_percent_sign(self):
        line = program.false_discovery_line()
        self.assertEqual(line, "tests at a gate 144 (16 families x 9 strata), false discoveries 10%: smallest step 0.1/144 = 0.00069; least number of simultaneous findings that can pass with 200 placebos: 8")
        self.assertIn("= %.5f;" % (0.1 / 144), line)
        self.assertTrue(line.endswith(": %d" % math.ceil((1 / 201) * 144 / 0.1)))


class ScoreNormal(unittest.TestCase):
    def test_equals_scipy_logpdf_over_ln_10(self):
        # Made-up values, locations and variances (not data of the project).
        values = np.array([-3.2, -0.5, 0.0, 0.7, 4.1, 12.0])
        for location, variance in ((0.0, 1.0), (1.5, 0.25), (-2.0, 9.0), (0.3, 4.0)):
            expected = stats.norm.logpdf(values, loc=location, scale=math.sqrt(variance)) / math.log(10.0)
            # Tolerance 1e-12 relative and absolute: both sides are the same closed form in 8-byte floats, so they can differ only by rounding in the last digits (about 1e-16 relative per operation); 1e-12 is far above that and far below any difference a wrong formula would give.
            np.testing.assert_allclose(program.score_normal(values, location, variance), expected, rtol=1e-12, atol=1e-12)


class PersistentSeries(unittest.TestCase):
    def test_shape(self):
        series = program.persistent_series(np.random.default_rng(11), 7, 30, 0.95)  # SIMULATED
        self.assertEqual(series.shape, (7, 30))

    def test_same_seed_same_array_other_seed_other_array(self):
        first = program.persistent_series(np.random.default_rng(11), 7, 30, 0.95)  # SIMULATED
        again = program.persistent_series(np.random.default_rng(11), 7, 30, 0.95)  # SIMULATED
        other = program.persistent_series(np.random.default_rng(12), 7, 30, 0.95)  # SIMULATED
        self.assertTrue(np.array_equal(first, again))
        self.assertFalse(np.array_equal(first, other))

    def test_lag_1_autocorrelation_of_a_long_series_is_close_to_rho(self):
        rho, length = 0.95, 50_000
        series = program.persistent_series(np.random.default_rng(3), 3, length, rho)  # SIMULATED
        for row in series:
            # Tolerance 0.01: the standard error of the lag-1 autocorrelation of an AR(1) series of length n is about sqrt((1 - rho^2) / n) = sqrt(0.0975 / 50,000) = 0.0014, so 0.01 is about 7 standard errors; a wrong persistence (for example 0.9 or 0.99) lies 0.04 or more away.
            self.assertAlmostEqual(float(np.corrcoef(row[:-1], row[1:])[0, 1]), rho, delta=0.01)
            # Tolerance 0.1 on the variance (theoretical value 1): the sample variance of an AR(1) series of n steps is as precise as that of n x (1 - rho^2) / (1 + rho^2) independent values, here 50,000 x 0.0975 / 1.9025 = 2,562, so its standard error is about sqrt(2 / 2,562) = 0.028; 0.1 is about 3.6 standard errors, and the seed is fixed (in a scratch run of 2026-12-11 the three values of this seed lay within 0.022 of 1).
            self.assertAlmostEqual(float(row.var()), 1.0, delta=0.1)


class PartA(unittest.TestCase):
    def test_shares_lie_strictly_between_0_and_1_and_their_mean_is_near_5_percent(self):
        count, batches, rows = 200, 2, 500
        shares = program.shares_above_estimated_floor(np.random.default_rng(5), count, batches=batches, rows=rows)  # SIMULATED
        self.assertEqual(shares.shape, (batches * rows,))
        self.assertTrue(bool(np.all(shares > 0.0)) and bool(np.all(shares < 1.0)))
        # Tolerance 0.01 around 0.05, for two reasons that add up. (1) A known bias: with 200 placebos the 95th percentile is interpolated between the 190th and the 191st smallest value, whose true exceedance shares have the means 1 - 190/201 = 0.0547 and 1 - 191/201 = 0.0498; the interpolated floor lies close to the 190th, which gives a mean near 0.0545 (the full-size run prints 0.0544), a bias of about 0.0045. (2) Monte Carlo error: one share has a spread of about sqrt(0.0545 x 0.9455 / 202) = 0.016, so the mean of 1,000 shares has a standard error of 0.0005. 0.01 covers the bias plus 11 standard errors. A floor at a wrong percentile (for example the 90th or the 97.5th) would give a mean of 0.10 or 0.03, outside the tolerance.
        self.assertAlmostEqual(float(shares.mean()), 0.05, delta=0.01)

    def test_line_of_part_a(self):
        shares = np.array([0.04, 0.05, 0.06])  # made-up shares, not simulated and not data
        line = program.part_a_line(200, shares)
        self.assertTrue(line.startswith("placebos 200 | share of no-information measures above the estimated floor: mean 0.0500, "))
        self.assertTrue(line.endswith("| smallest possible p value 1/(N+1) = 0.00498"))


class VerdictShares(unittest.TestCase):
    def test_shares_lie_between_0_and_1(self):
        old_share, new_share, shown_share, smallest_worth = program.verdict_shares(np.random.default_rng(2), 30, 0.2, repetitions=2000, placebos=200)  # SIMULATED
        for share in (old_share, new_share, shown_share):
            self.assertTrue(0.0 <= float(share) <= 1.0)
        self.assertEqual(smallest_worth, 2.4865 / math.sqrt(30))

    def test_a_very_large_true_gain(self):
        # SIMULATED. True gain 50 spreads between companies with 30 companies: the estimate lies about 50 x sqrt(30) = 274 standard errors above zero, while the noise floor and the smallest gain worth collecting are below 1, so the three shares are exactly 1, 0 and 0 (no tolerance needed).
        old_share, new_share, shown_share, smallest_worth = program.verdict_shares(np.random.default_rng(2), 30, 50.0, repetitions=2000, placebos=200)
        self.assertEqual(float(shown_share), 1.0)
        self.assertEqual(float(old_share), 0.0)
        self.assertEqual(float(new_share), 0.0)
        self.assertEqual(smallest_worth, 2.4865 / math.sqrt(30))

    def test_smallest_gain_worth_collecting(self):
        for companies in (30, 170, 620):
            self.assertEqual(program.smallest_gain_worth_collecting(companies), 2.4865 / math.sqrt(companies))
            self.assertEqual(program.verdict_shares(np.random.default_rng(1), companies, 0.0, repetitions=10, placebos=20)[3], 2.4865 / math.sqrt(companies))  # SIMULATED


class PartC(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = program.part_c_results(np.random.default_rng(7), **SMALL_PART_C)  # SIMULATED world at a small size

    def test_the_dict_has_every_key_and_only_finite_floats(self):
        self.assertEqual(len(program.PART_C_RESULT_NAMES), 22)
        self.assertEqual(list(self.results), list(program.PART_C_RESULT_NAMES))
        for name, value in self.results.items():
            self.assertIs(type(value), float, name)
            self.assertTrue(math.isfinite(value), name)
        for name in program.PART_C_RESULT_NAMES:
            if "_share_" in name:
                self.assertTrue(0.0 <= self.results[name] <= 1.0, name)

    def test_same_seed_same_dict_other_seed_other_dict(self):
        again = program.part_c_results(np.random.default_rng(7), **SMALL_PART_C)  # SIMULATED
        other = program.part_c_results(np.random.default_rng(8), **SMALL_PART_C)  # SIMULATED
        self.assertEqual(self.results, again)
        self.assertNotEqual(self.results, other)

    def test_percentiles_are_ordered(self):
        for prefix in ("placebo_gains_by_company_straight_line_model", "placebo_gains_by_company_binned_model", "placebo_gains_by_time_blocks_straight_line_model"):
            self.assertLessEqual(self.results[prefix + "_5th_percentile"], self.results[prefix + "_centre_median"])
            self.assertLessEqual(self.results[prefix + "_centre_median"], self.results[prefix + "_noise_floor_95th_percentile"])

    def test_the_common_part_itself_gains_more_than_the_centre_of_the_placebo_gains(self):
        # No tolerance: a strict inequality at a fixed seed. Why it is safe at this small size: in a scratch run of 2026-12-11 over the seeds 0 to 39 at these sizes the gain of the common part was at least 4.7 times the centre of the placebo gains (straight-line model), and the smallest difference was 0.0096 score per entry.
        self.assertGreater(self.results["common_part_itself_gain_by_company_straight_line_model"], self.results["placebo_gains_by_company_straight_line_model_centre_median"])

    def test_the_six_lines_do_not_hold_the_additional_number(self):
        lines = program.part_c_lines(self.results, placebo_series=SMALL_PART_C["placebo_series"], bins=SMALL_PART_C["bins"])
        self.assertEqual(len(lines), 6)
        self.assertTrue(lines[0].startswith("40 placebo series, by company, straight-line model:"))
        self.assertTrue(lines[1].startswith("40 placebo series, by company, 6-bin flexible model:"))
        self.assertIn("centre (median) %+.5f |" % self.results["placebo_gains_by_company_straight_line_model_centre_median"], lines[0])
        # The additional number, formatted as the lines format a gain, stands in no line. First the test makes sure that no printed gain of this seed has the same five decimals by coincidence; otherwise the second check could fail without a fault.
        formatted = "%+.5f" % self.results["common_part_itself_gain_by_company_straight_line_model"]
        printed_gains = [name for name in program.PART_C_RESULT_NAMES[:-1] if "_share_" not in name and "_spread_" not in name]
        self.assertEqual(len(printed_gains), 13)
        self.assertFalse(any("%+.5f" % self.results[name] == formatted for name in printed_gains))
        self.assertFalse(any(formatted in line for line in lines))

    def test_the_generator_is_an_explicit_argument(self):
        # Two generators with the same seed, one used for something else first: the results differ, so the function draws from the generator it is given and from nothing else.
        used = np.random.default_rng(7)
        used.standard_normal(1)
        self.assertNotEqual(self.results, program.part_c_results(used, **SMALL_PART_C))  # SIMULATED


class Bounds(unittest.TestCase):
    def test_a_size_above_the_bound_is_refused_before_anything_is_allocated(self):
        with self.assertRaises(ValueError):
            program.part_c_results(np.random.default_rng(1), placebo_series=program.MAX_ELEMENTS_OF_ONE_ARRAY)
        with self.assertRaises(ValueError):
            program.persistent_series(np.random.default_rng(1), 0, 10, 0.9)


class PartD(unittest.TestCase):
    def test_one_replication_returns_three_numbers_and_the_real_family_lies_above_its_noise_floor(self):
        result = program.one_replication(np.random.default_rng(4), 0.3, **SMALL_PART_D)  # SIMULATED
        self.assertEqual(len(result), 3)
        real, floor, centre = (float(value) for value in result)
        self.assertTrue(all(math.isfinite(value) for value in (real, floor, centre)))
        self.assertLessEqual(centre, floor)
        # No tolerance: a strict inequality at a fixed seed. Why it is safe at this small size: in a scratch run of 2026-12-11 over the seeds 0 to 199 at these sizes with own effect 0.3 the real family lay above its noise floor in 200 of 200 replications, by at least 0.0022 score per entry.
        self.assertGreater(real, floor)

    def test_same_seed_same_numbers(self):
        first = program.one_replication(np.random.default_rng(4), 0.3, **SMALL_PART_D)  # SIMULATED
        again = program.one_replication(np.random.default_rng(4), 0.3, **SMALL_PART_D)  # SIMULATED
        self.assertEqual(tuple(float(value) for value in first), tuple(float(value) for value in again))

    def test_numbers_over_replications(self):
        share, mean_gain, mean_centre, mean_floor = program.part_d_numbers(np.random.default_rng(4), 0.3, replications=5, **SMALL_PART_D)  # SIMULATED
        self.assertTrue(0.0 <= float(share) <= 1.0)
        self.assertLessEqual(float(mean_centre), float(mean_floor))
        line = program.part_d_line(0.3, 5, share, mean_gain, mean_centre, mean_floor)
        self.assertTrue(line.startswith("effect of the company's own part 0.3 | 5 replications | real family above its noise floor in "))


@unittest.skipUnless(os.environ.get("PLAN_CHECK_2A_REFERENCE"), "slow test: runs only when the environment variable PLAN_CHECK_2A_REFERENCE names the saved output of the corrected original")
class WholeRunAgainstTheReference(unittest.TestCase):
    def test_default_output_equals_the_reference_byte_for_byte(self):
        with open(os.environ["PLAN_CHECK_2A_REFERENCE"], "rb") as handle:
            reference = handle.read(1_000_000)  # the reference has 5,208 bytes; the bound keeps a wrong path to a huge file from filling memory
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            exit_code = program.main([])  # SIMULATED, full size, about 21 seconds
        self.assertEqual(exit_code, 0)
        self.assertEqual(err.getvalue(), "")
        self.assertEqual(out.getvalue().encode("utf-8"), reference)


if __name__ == "__main__":
    unittest.main()
