"""Tests of simulated_caveats_of_the_plan.py. All data in these tests is SIMULATED. Written by the AI (Claude Fable 5.2) on 2026-12-11."""
import contextlib
import io
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import simulated_caveats_of_the_plan as tool


class Streams(unittest.TestCase):
    def test_same_key_same_numbers_other_key_other_numbers(self):
        first = tool.stream(7, 1, 2).standard_normal(5)
        self.assertTrue(np.array_equal(first, tool.stream(7, 1, 2).standard_normal(5)))
        self.assertFalse(np.array_equal(first, tool.stream(7, 1, 3).standard_normal(5)))


class PersistentSeries(unittest.TestCase):
    def test_shape_variance_and_persistence(self):
        series = tool.persistent_series(tool.stream(1, 0), 4, 50_000, 0.9)
        self.assertEqual(series.shape, (4, 50_000))
        for row in series:
            self.assertAlmostEqual(float(row.var()), 1.0, delta=0.08)
            self.assertAlmostEqual(float(np.corrcoef(row[:-1], row[1:])[0, 1]), 0.9, delta=0.02)


class ScoreNormal(unittest.TestCase):
    def test_value_at_the_mean_of_a_standard_normal(self):
        self.assertAlmostEqual(float(tool.score_normal(np.array([0.0]), 0.0, 1.0)[0]), -0.5 * np.log10(2.0 * np.pi), places=12)


class Gains(unittest.TestCase):
    def setUp(self):
        rng = tool.stream(3, 0)
        self.common = tool.persistent_series(rng, 1, 120, 0.9)[0]
        self.train = self.common[None, :] + 0.5 * rng.standard_normal((40, 120))
        self.held = self.common[None, :] + 0.5 * rng.standard_normal((40, 120))

    def test_a_design_without_columns_gives_no_gain(self):
        empty = np.empty((120, 0))
        self.assertAlmostEqual(tool.gain_by_company(self.train, self.held, empty), 0.0, places=12)

    def test_the_common_part_gives_a_gain_under_both_validations(self):
        design = self.common[:, None]
        self.assertGreater(tool.gain_by_company(self.train, self.held, design), 0.05)
        self.assertGreater(tool.gain_by_time_blocks(self.train, self.held, design), 0.05)


class MedianInterval(unittest.TestCase):
    def test_interval_holds_the_median(self):
        median, low, high = tool.median_interval(range(101))
        self.assertEqual(median, 50.0)
        self.assertTrue(low < 50.0 < high)
        self.assertEqual((low, high), (40.0, 61.0))


class Simulations(unittest.TestCase):
    def test_noise_series_is_reproducible_and_grows_with_k(self):
        first = tool.simulate_noise_series([1, 10], 40, 96, 30, 30, 0.95, 2.0, 5)
        again = tool.simulate_noise_series([1, 10], 40, 96, 30, 30, 0.95, 2.0, 5)
        self.assertEqual(first, again)
        self.assertGreater(first[1][2], first[0][2])

    def test_new_months_moves_further_than_fixed_months(self):
        rows = tool.simulate_new_months([0.0], 150, 48, 20, 0.9, 0.8, 1.5, 5)
        effect, ratio_new, ratio_fixed, _ = rows[0]
        self.assertEqual(effect, 0.0)
        self.assertGreater(ratio_new, 2.0 * ratio_fixed)
        self.assertTrue(0.6 < ratio_fixed < 1.6)


class MainRefusals(unittest.TestCase):
    def test_out_of_bounds(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(tool.main(["noise-series", "--draws", "0"]), 2)
            self.assertEqual(tool.main(["new-months", "--replications", "1"]), 2)
        self.assertEqual(out.getvalue().count("refused"), 2)


if __name__ == "__main__":
    unittest.main()
