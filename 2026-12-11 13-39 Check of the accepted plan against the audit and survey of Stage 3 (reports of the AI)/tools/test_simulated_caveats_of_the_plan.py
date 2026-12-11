"""Tests of simulated_caveats_of_the_plan.py. All data in these tests is SIMULATED, or made up by hand where a test says so. Written by the AI (Claude Fable 5.2) on 2026-12-11; the tests of the subcommand worlds-of-part-c (from the constant MENDED_CHECK_PROGRAM downwards) were added on the same day by a helper agent of the AI (helper `program-writer`, model Claude Fable 5.2). Run with `python -I -B test_simulated_caveats_of_the_plan.py`; the tests of worlds-of-part-c need the file `../mended plan_check_2a/plan_check_2a_mended.py`."""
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


# The tests below were added on 2026-12-11 by a helper agent of the AI (helper `program-writer`, model Claude Fable 5.2) with the subcommand worlds-of-part-c. They load the mended copy of plan_check_2a by its path, relative to the folder of this file. All their data is SIMULATED or made up by hand, and labelled so.
MENDED_CHECK_PROGRAM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mended plan_check_2a", "plan_check_2a_mended.py")


class RatiosAndSummariesOnMadeUpNumbers(unittest.TestCase):
    """Made-up numbers (typed by hand, not simulated and not data of the project), so that every expected value can be computed by hand."""

    def made_up_world(self, scale):
        numbers = {name: 0.0 for _, numerator, denominator in tool.RATIOS_OF_PART_C for name in (numerator, denominator)}
        numbers["placebo_gains_by_company_straight_line_model_centre_median"] = 1.0 * scale
        numbers["placebo_gains_by_company_straight_line_model_noise_floor_95th_percentile"] = 2.0 * scale
        numbers["placebo_gains_by_company_binned_model_centre_median"] = 3.0 * scale
        numbers["placebo_gains_by_company_binned_model_noise_floor_95th_percentile"] = 4.0 * scale
        numbers["placebo_gains_by_company_straight_line_model_spread_across_placebo_series"] = 6.0
        numbers["first_placebo_series_spread_of_its_gain_from_resampling_companies"] = 0.5 * scale
        numbers[tool.COMMON_GAIN_OF_PART_C] = 8.0
        return numbers

    def test_the_five_ratios_of_one_world(self):
        given = self.made_up_world(1.0)
        quantities = tool.quantities_of_one_world(given)
        self.assertEqual(given, self.made_up_world(1.0))  # the given dict is not changed
        self.assertEqual([quantities[name] for name, _, _ in tool.RATIOS_OF_PART_C], [1.0 / 8.0, 2.0 / 8.0, 3.0 / 8.0, 4.0 / 8.0, 6.0 / 0.5])
        self.assertEqual(len(quantities), len(given) + 5)

    def test_a_zero_denominator_gives_nan_and_no_error(self):
        given = self.made_up_world(1.0)
        given[tool.COMMON_GAIN_OF_PART_C] = 0.0
        quantities = tool.quantities_of_one_world(given)
        self.assertTrue(np.isnan(quantities[tool.RATIOS_OF_PART_C[0][0]]))
        self.assertEqual(quantities[tool.RATIOS_OF_PART_C[4][0]], 12.0)

    def test_summary_rows_and_reference_rows(self):
        # Five made-up worlds in which the straight-line centre is 1, 2, 3, 4, 5: minimum 1, maximum 5, and by linear interpolation the 5th, 25th, 50th, 75th and 95th percentiles are 1.2, 2, 3, 4 and 4.8.
        worlds = [tool.quantities_of_one_world(self.made_up_world(float(scale))) for scale in (3, 1, 5, 2, 4)]
        rows = {row[0]: row for row in tool.summary_rows_of_worlds(worlds)}
        self.assertEqual(len(rows), len(worlds[0]))
        row = rows["placebo_gains_by_company_straight_line_model_centre_median"]
        self.assertEqual(row[1], 5)
        # Tolerance 1e-12: the expected values are exact in decimal; the interpolation in 8-byte floats can differ from them only by rounding (about 1e-16).
        np.testing.assert_allclose(row[2:], [1.0, 1.2, 2.0, 3.0, 4.0, 4.8, 5.0], rtol=0, atol=1e-12)
        name = "placebo_gains_by_company_straight_line_model_centre_median"
        references = [(name, 0.5), (name, 1.0), (name, 3.5), (name, 5.0), (name, 9.0)]
        self.assertEqual([row[2] for row in tool.reference_rows_of_worlds(worlds, references)], [0.0, 0.2, 0.6, 1.0, 1.0])
        with self.assertRaises(ValueError):
            tool.reference_rows_of_worlds(worlds, [("no_such_quantity", 1.0)])

    def test_parse_references(self):
        names = ("first_quantity", "second_quantity")  # made-up names
        self.assertEqual(tool.parse_references(["first_quantity=0.00264", "second_quantity=-1e-3", "first_quantity=2"], names), [("first_quantity", 0.00264), ("second_quantity", -0.001), ("first_quantity", 2.0)])
        for bad in ("third_quantity=1", "first_quantity", "first_quantity=abc", "first_quantity=nan", "first_quantity=inf"):
            with self.assertRaises(ValueError, msg=bad):
                tool.parse_references([bad], names)
        with self.assertRaises(ValueError) as caught:
            tool.parse_references(["third_quantity=1"], names)
        self.assertIn("first_quantity\tsecond_quantity", str(caught.exception))


class WorldsOfPartC(unittest.TestCase):
    """SIMULATED worlds at a small size: 3 worlds, 20 placebo series each, all other sizes of part C at the defaults of the check program."""

    @classmethod
    def setUpClass(cls):
        cls.program = tool.load_check_program(MENDED_CHECK_PROGRAM)
        cls.worlds = tool.simulate_worlds_of_part_c(cls.program.part_c_results, 3, 20, 5)
        cls.rows = tool.summary_rows_of_worlds(cls.worlds)

    def test_the_check_program_is_loaded_by_path_and_leaves_no_module_name_behind(self):
        self.assertTrue(callable(self.program.part_c_results))
        self.assertNotIn("plan_check_2a_mended", sys.modules)
        self.assertNotIn("check_program_loaded_by_path", sys.modules)
        with self.assertRaises(ValueError):
            tool.load_check_program(os.path.join(os.path.dirname(MENDED_CHECK_PROGRAM), "no such program.py"))

    def test_every_quantity_has_a_row(self):
        names = tool.quantity_names_of_part_c(self.program.PART_C_RESULT_NAMES)
        self.assertEqual(len(names), len(self.program.PART_C_RESULT_NAMES) + 5)
        self.assertEqual(tuple(row[0] for row in self.rows), names)
        self.assertTrue(all(row[1] == 3 for row in self.rows))
        with self.assertRaises(ValueError):
            tool.quantity_names_of_part_c(self.program.PART_C_RESULT_NAMES[:-1])

    def test_same_seed_same_rows(self):
        again = tool.simulate_worlds_of_part_c(self.program.part_c_results, 3, 20, 5)
        self.assertEqual(self.worlds, again)
        self.assertEqual(self.rows, tool.summary_rows_of_worlds(again))

    def test_two_worlds_give_different_numbers_and_another_seed_gives_other_worlds(self):
        self.assertNotEqual(self.worlds[0], self.worlds[1])
        self.assertNotEqual(self.worlds[1], self.worlds[2])
        name = "placebo_gains_by_company_straight_line_model_centre_median"
        self.assertEqual(len({world[name] for world in self.worlds}), 3)
        self.assertNotEqual(self.worlds[:2], tool.simulate_worlds_of_part_c(self.program.part_c_results, 2, 20, 6))

    def test_a_world_does_not_depend_on_the_number_of_worlds(self):
        self.assertEqual(self.worlds[:2], tool.simulate_worlds_of_part_c(self.program.part_c_results, 2, 20, 5))

    def test_in_every_row_the_percentiles_are_ordered(self):
        for row in self.rows:
            numbers = row[2:]
            self.assertEqual(len(numbers), 7)
            self.assertTrue(all(earlier <= later for earlier, later in zip(numbers, numbers[1:])), row[0])

    def test_a_reference_below_the_minimum_gives_share_0_and_one_above_the_maximum_gives_share_1(self):
        for name, _, minimum, *_, maximum in self.rows:
            below, above = tool.reference_rows_of_worlds(self.worlds, [(name, minimum - 1.0), (name, maximum + 1.0)])
            self.assertEqual((below[2], above[2]), (0.0, 1.0), name)
            self.assertEqual((below[3], above[3]), (3, 3), name)

    def test_main_prints_labels_rows_and_references(self):
        out = io.StringIO()
        name = "placebo_gains_by_company_straight_line_model_centre_median"
        with contextlib.redirect_stdout(out):
            code = tool.main(["worlds-of-part-c", "--check-program", MENDED_CHECK_PROGRAM, "--worlds", "3", "--placebo-series", "20", "--seed", "5", "--reference", name + "=-1", "--reference", name + "=1"])
        self.assertEqual(code, 0)
        lines = out.getvalue().splitlines()
        self.assertTrue(lines[0].startswith("SIMULATED\tworlds-of-part-c\tworlds 3\tplacebo series per world 20\tseed 5\t"))
        self.assertEqual(len(lines), 1 + 1 + len(self.rows) + 1 + 2)
        self.assertTrue(all(len(line.split("\t")) == 9 for line in lines[1:2 + len(self.rows)]))
        printed = lines[2].split("\t")
        self.assertEqual(printed[0], name)
        self.assertEqual(printed[1], "3")
        # Tolerance 5.1e-9: the printed numbers have eight decimals, so a printed value lies within half a unit of the eighth decimal of the computed one.
        self.assertTrue(all(len(piece.split(".")[1]) == 8 for piece in printed[2:]))
        np.testing.assert_allclose([float(piece) for piece in printed[2:]], self.rows[0][2:], rtol=0, atol=5.1e-9)
        self.assertEqual(lines[-2].split("\t"), [name, "-1", "0.0000", "3"])
        self.assertEqual(lines[-1].split("\t"), [name, "1", "1.0000", "3"])

    def test_an_unknown_reference_name_is_refused_with_the_valid_names(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = tool.main(["worlds-of-part-c", "--check-program", MENDED_CHECK_PROGRAM, "--worlds", "3", "--placebo-series", "20", "--reference", "no_such_quantity=1"])
        self.assertEqual(code, 2)
        lines = out.getvalue().splitlines()
        self.assertEqual(len(lines), 1)  # refused before any world is drawn: no SIMULATED line, no rows
        pieces = lines[0].split("\t")
        self.assertEqual(pieces[:3], ["refused", "unknown reference name: no_such_quantity", "valid names:"])
        self.assertEqual(tuple(pieces[3:]), tool.quantity_names_of_part_c(self.program.PART_C_RESULT_NAMES))

    def test_other_refusals(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(tool.main(["worlds-of-part-c", "--check-program", MENDED_CHECK_PROGRAM, "--worlds", "0"]), 2)
            self.assertEqual(tool.main(["worlds-of-part-c", "--check-program", MENDED_CHECK_PROGRAM, "--placebo-series", "1"]), 2)
            self.assertEqual(tool.main(["worlds-of-part-c", "--check-program", os.path.join(os.path.dirname(MENDED_CHECK_PROGRAM), "no such program.py"), "--worlds", "2"]), 2)
            self.assertEqual(tool.main(["worlds-of-part-c", "--check-program", MENDED_CHECK_PROGRAM, "--worlds", "2", "--reference", "without an equals sign"]), 2)
        self.assertEqual(out.getvalue().count("refused"), 4)
        self.assertNotIn("SIMULATED", out.getvalue())


if __name__ == "__main__":
    unittest.main()
