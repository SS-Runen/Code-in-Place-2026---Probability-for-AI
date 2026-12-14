#!/usr/bin/env python3
"""Tests of probes_of_the_evaluation_outputs.py. Every input here is SIMULATED: small made-up reports, tables and parameter files written into a temporary folder; no file of the project is read.

Run as a script (not with `-m unittest`, which fails to import under `-I`):
    python -I -B test_probes_of_the_evaluation_outputs.py
"""

import contextlib
import importlib.util
import io
import json
import math
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

PROGRAM_PATH = Path(__file__).resolve().parent / "probes_of_the_evaluation_outputs.py"
_spec = importlib.util.spec_from_file_location("probes_of_the_evaluation_outputs", PROGRAM_PATH)
probes = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(probes)


def simulated_family(gain, centre, floor, spread, exceedances, copies, companies, n_eff, strata):
    """A SIMULATED family block with the fields the program reads."""
    return {
        "level": "economy", "n_companies": companies, "n_rows": companies * 10, "covered_strata": strata, "n_eff_kish": n_eff,
        "deciding_validation_mode": "time_block", "gain_deciding_ipw": gain, "excess_gain": gain - centre, "se_effective": spread,
        "placebo": {"placebo_centre": centre, "noise_floor_95": floor, "exceedances_b": exceedances, "n_copies_used": copies, "exact_p_float": (exceedances + 1) / (copies + 1)},
        "company_split_gain_ipw": gain, "time_block_gain_ipw": gain,
    }


def simulated_report():
    """A SIMULATED evaluation report with one cell, three primary families, one alternate form, a ladder and a coverage check."""
    families = {
        "family_a": simulated_family(0.020, 0.001, 0.008, 0.004, 0, 200, 40, 35.0, ["S1|x", "S2|y"]),
        "family_b": simulated_family(-0.003, -0.001, 0.006, 0.010, 2, 200, 12, 12.0, ["S1|x"]),
        "family_c": simulated_family(0.001, 0.000, 0.007, 0.020, 49, 200, 40, 29.5, ["S1|x", "S2|y"]),
    }
    verdict_table = {
        "family_a": {"upper_90_bound": 0.0266, "verdict_bh_primary": "Gain shown", "verdict_by_diagnostic": "Gain shown", "alternate_form_verdict": "Gain shown", "stratum_verdicts": [{"stratum_id": "S1|x", "n_companies": 30, "meets_n_min_30": True, "verdict": "Gain shown", "excess_gain": 0.02}, {"stratum_id": "S2|y", "n_companies": 10, "meets_n_min_30": False, "verdict": "Cannot tell", "excess_gain": 0.01}]},
        "family_b": {"upper_90_bound": 0.0135, "verdict_bh_primary": "Cannot tell", "verdict_by_diagnostic": "Cannot tell", "alternate_form_verdict": "Cannot tell", "stratum_verdicts": [{"stratum_id": "S1|x", "n_companies": 12, "meets_n_min_30": False, "verdict": "Cannot tell", "excess_gain": -0.002}]},
        "family_c": {"upper_90_bound": 0.0339, "verdict_bh_primary": "Cannot tell", "verdict_by_diagnostic": "Cannot tell", "alternate_form_verdict": "Cannot tell", "stratum_verdicts": []},
    }
    cell = {
        "tier": "tier2", "horizon_months": 1, "cutoff_month": "2018-12", "status": "ok", "m_primary": 3, "n_total_placebo_target": 2200,
        "delta_min": 0.002, "delta_min_source": "10pct_of_positive_control", "positive_control_passed": True, "formal_verdict_allowed": True, "back_to_back_periods": 100,
        "load_meta": {"observed_full_month_rows": 400, "total_in_cutoff_rows": 410, "delisted_during_hold_count": 2},
        "ipw_train_scope": {"covered_strata": ["S1|x", "S2|y"], "missing_strata": ["S3|z"], "total_side_entities": 1000, "weight_basis": "train", "stratum_details": {"S1|x": {"n_observed": 30, "n_side_pool": 300}, "S2|y": {"n_observed": 10, "n_side_pool": 500}}},
        "positive_control": dict(simulated_family(0.030, 0.010, 0.012, 0.050, 0, 2200, 40, 31.0, ["S1|x", "S2|y"])),
        "negative_controls": {"control_one": simulated_family(-0.001, 0.000, 0.004, 0.003, 120, 200, 40, 29.0, ["S1|x"])},
        "primary_family_details": families,
        "alternate_form_details": {"family_a": simulated_family(0.015, 0.001, 0.008, 0.004, 0, 2200, 40, 35.0, ["S1|x"]), "family_b": simulated_family(0.004, 0.001, 0.008, 0.004, 30, 200, 12, 12.0, ["S1|x"])},
        "verdict_table": verdict_table,
        "bh_primary_summary": {"fdr_level_text": "0.10", "n_rejected": 2},
        "by_diagnostic_summary": {"fdr_level_text": "0.10", "n_rejected": 2},
        "section75_selection": {"scope_one": {"status": "ok", "n_common_companies": 38, "n_common_rows": 380, "n_sets_evaluated": 4, "selection": {"winner_model_id": "family_a", "winner_ipw_score": 0.77, "diagnostic_strictly_highest_model_id": "family_a", "ladder_table": [{"model_id": "BASELINE_ONLY", "ipw_score": 0.75, "paired_diff_vs_best": -0.02, "paired_se": 0.005}, {"model_id": "family_a", "ipw_score": 0.77, "paired_diff_vs_best": 0.0, "paired_se": 0.0}]}}},
    }
    bar, draws = 0.88, 40000
    return {
        "segment": "evaluate-value", "stage": "stage3", "cutoff_month": "2018-12", "m_primary_total": 3, "n_total_placebo_target": 2200, "halted_cells": [],
        "cells": {"tier2_h1": cell},
        "g1_23_real_se_coverage_checks": {"tier2_h1": {"status": "SIMULATED_COVERAGE_CHECK", "draws": draws, "n_strata": 2, "target_bar": bar, "pass_floor": bar - 3.0 * math.sqrt(bar * (1 - bar) / draws), "min_observed_coverage": 0.90, "passes_bar": True}},
        "note": "Partial-frame estimate (SIMULATED)",
    }


class TestPureFunctions(unittest.TestCase):
    def test_flatten_leaves_and_find_values_of_key(self):
        nested = {"a": {"b": 1, "c": {"d": [1, 2]}}, "e": "x"}
        self.assertEqual(probes.flatten_leaves(nested), {"/a/b": 1, "/a/c/d": [1, 2], "/e": "x"})
        self.assertEqual(probes.find_values_of_key({"p": {"n_eff_min": 30}, "q": [{"n_eff_min": 7}]}, "n_eff_min"), [30, 7])
        self.assertEqual(probes.find_values_of_key({"p": 1}, "absent"), [])

    def test_count_string_leaves_containing(self):
        self.assertEqual(probes.count_string_leaves_containing({"k": "Not Established for the frame", "l": ["x", {"not established": 1}]}, "not established"), 2)

    def test_compare_decision_blocks(self):
        frozen = {"G-1": {"a": 1, "b": {"c": 2, "d": 3}}, "G-2": {"x": 1}}
        config = {"G-1": {"a": 1, "b": {"c": 5}, "e": 9}, "G-2": {"x": 1}, "G-9": {"new": True}}
        rows = {row["block"]: row for row in probes.compare_decision_blocks(frozen, config)}
        self.assertEqual(rows["G-1"]["missing_in_config"], ["/b/d"])
        self.assertEqual(rows["G-1"]["only_in_config"], ["/e"])
        self.assertEqual(rows["G-1"]["changed"], ["/b/c"])
        self.assertFalse(rows["G-1"]["equal"])
        self.assertTrue(rows["G-2"]["equal"])
        self.assertFalse(rows["G-9"]["in_frozen"])

    def test_kish_effective_number(self):
        self.assertAlmostEqual(probes.kish_effective_number([2.0] * 7), 7.0)
        self.assertAlmostEqual(probes.kish_effective_number([1.0, 1.0, 1.0, 1.0, 100.0]), (104.0 ** 2) / (4 + 10000.0))
        self.assertEqual(probes.kish_effective_number([]), 0.0)

    def test_stratum_weight_rows(self):
        rows, total, observed, kish = probes.stratum_weight_rows({"S1|x": {"n_observed": 30, "n_side_pool": 300}, "S2|y": {"n_observed": 10, "n_side_pool": 500}})
        self.assertEqual(total, 800)
        self.assertEqual(observed, 40)
        self.assertAlmostEqual(rows[0][3], 10.0)
        self.assertAlmostEqual(rows[1][3], 50.0)
        self.assertAlmostEqual(rows[1][4], 62.5)
        self.assertAlmostEqual(kish, (800.0 ** 2) / (30 * 100.0 + 10 * 2500.0))

    def test_p_value_fraction(self):
        self.assertEqual(probes.p_value_fraction(0, 2200), Fraction(1, 2201))
        self.assertEqual(probes.p_value_fraction(23, 200), Fraction(8, 67))

    def test_step_up_rejections_by_hand(self):
        # m = 3, level 1/10: thresholds 1/30, 2/30, 3/30. p = 1/201, 3/201, 50/201: the first two pass, the third does not.
        p_values = [Fraction(1, 201), Fraction(3, 201), Fraction(50, 201)]
        self.assertEqual(probes.step_up_rejections(p_values, Fraction(1, 10), False), 2)
        # with the divisor 1 + 1/2 + 1/3 = 11/6 the thresholds are 2/110, 4/110, 6/110: still the first two.
        self.assertEqual(probes.step_up_rejections(p_values, Fraction(1, 10), True), 2)
        # step-up property: a larger rank that passes carries the smaller ones with it. p = 6/100, 6/100 with m = 2: 6/100 <= 2 * (1/10) / 2 = 1/10, so both are rejected.
        self.assertEqual(probes.step_up_rejections([Fraction(6, 100), Fraction(6, 100)], Fraction(1, 10), False), 2)
        # exactly on the threshold counts as passing: p = 1/20 with m = 2 at rank 1 (threshold 1/20).
        self.assertEqual(probes.step_up_rejections([Fraction(1, 20), Fraction(1, 2)], Fraction(1, 10), False), 1)
        self.assertEqual(probes.step_up_rejections([], Fraction(1, 10), False), 0)
        self.assertEqual(probes.step_up_rejections([Fraction(1, 2)] * 12, Fraction(1, 10), True), 0)

    def test_multiple_of_standard_error_below_bar(self):
        bar, draws = 0.88, 40000
        floor = bar - 3.0 * math.sqrt(bar * (1 - bar) / draws)
        self.assertAlmostEqual(probes.multiple_of_standard_error_below_bar(bar, floor, draws), 3.0)

    def test_short_stratum(self):
        self.assertEqual(probes.short_stratum("S02_rest|exchange_group=TW"), "S02_rest")

    def test_text_equals_value_at_its_own_decimals(self):
        self.assertTrue(probes.text_equals_value_at_its_own_decimals("0.003579", 0.0035791585727275033))
        self.assertTrue(probes.text_equals_value_at_its_own_decimals("-16.167060", -16.16706049))
        self.assertFalse(probes.text_equals_value_at_its_own_decimals("0.003580", 0.0035791585727275033))
        self.assertTrue(probes.text_equals_value_at_its_own_decimals("12", 12.4))
        self.assertFalse(probes.text_equals_value_at_its_own_decimals("12", 12.6))


class TestLinesOnSimulatedReport(unittest.TestCase):
    def setUp(self):
        self.report = simulated_report()
        self.lines = probes.lines_for_cell("tier2_h1", self.report["cells"]["tier2_h1"], {"n_eff_min": 30, "n_min": 30})
        self.by_label = {}
        for fields in self.lines:
            self.by_label.setdefault(fields[0], []).append(fields)

    def value_after(self, fields, name):
        return fields[fields.index(name) + 1]

    def test_counts_of_families(self):
        families = self.by_label["families"][0]
        self.assertEqual(self.value_after(families, "count"), 3)
        self.assertEqual(self.value_after(families, "with_n_eff_kish_below_it"), 2)  # 12.0 and 29.5
        self.assertEqual(self.value_after(families, "with_fewer_companies_than_it"), 1)  # 12 companies
        gains = self.by_label["families_gains"][0]
        self.assertEqual(self.value_after(gains, "gain_negative"), 1)
        self.assertEqual(self.value_after(gains, "excess_gain_negative"), 1)
        self.assertEqual(self.value_after(gains, "gain_above_own_noise_floor"), 1)
        self.assertEqual(self.value_after(gains, "largest_delta_min_over_se"), "0.5000")  # 0.002 / 0.004

    def test_step_up_line(self):
        line = self.by_label["step_up_recomputed"][0]
        # p = 1/201, 3/201, 50/201 as in the hand example: 2 rejected under both rules.
        self.assertEqual(self.value_after(line, "benjamini_hochberg_rejected"), 2)
        self.assertEqual(self.value_after(line, "benjamini_yekutieli_rejected"), 2)
        self.assertEqual(self.value_after(line, "report_says"), 2)
        self.assertEqual(self.value_after(line, "smallest_p"), "1/201")

    def test_weights_scope_and_controls(self):
        scope = self.by_label["scope"][0]
        self.assertEqual(self.value_after(scope, "observed_companies"), 40)
        self.assertEqual(self.value_after(scope, "side_pool_of_covered_strata"), 800)
        weights = self.by_label["weight"]
        self.assertEqual([w[2] for w in weights], ["S1", "S2"])
        self.assertEqual(weights[1][6], "62.50")
        positive = self.by_label["positive_control"][0]
        self.assertEqual(self.value_after(positive, "ten_percent_of_gain"), "0.003000")
        self.assertEqual(self.value_after(positive, "ten_percent_of_excess_gain"), "0.002000")

    def test_alternate_forms_and_stratum_verdicts(self):
        alternates = self.by_label["alternate_forms"][0]
        self.assertEqual(self.value_after(alternates, "bar_level_over_m_primary"), "1/30")
        self.assertEqual(self.value_after(alternates, "labelled_gain_shown"), 1)
        self.assertEqual(self.value_after(alternates, "of_these_with_p_above_the_bar"), 0)
        strata = self.by_label["stratum_verdicts"][0]
        self.assertEqual(self.value_after(strata, "count"), 3)
        self.assertEqual(self.value_after(strata, "Gain shown"), 1)
        self.assertEqual(len(self.by_label["stratum_gain_shown"]), 1)

    def test_ladder_lines(self):
        ladder = self.by_label["ladder"][0]
        self.assertEqual(self.value_after(ladder, "winner"), "family_a")
        self.assertEqual(self.value_after(ladder, "baseline_minus_highest"), "-0.02000")
        winner = self.by_label["ladder_winner_in_its_primary_test"][0]
        self.assertEqual(self.value_after(winner, "gain"), "+0.02000")

    def test_coverage_lines(self):
        line = probes.lines_for_coverage_checks(self.report)[0]
        self.assertEqual(self.value_after(line, "standard_errors_below_the_bar"), "3.000")
        self.assertIs(self.value_after(line, "at_least_bar"), True)

    def test_verdict_table_lines(self):
        cell = self.report["cells"]["tier2_h1"]
        rows = [{"cell_key": "tier2_h1", "family_id": name, "verdict_bh_primary": cell["verdict_table"][name]["verdict_bh_primary"], "gain_deciding_ipw": repr(detail["gain_deciding_ipw"]), "excess_gain": repr(detail["excess_gain"]), "se_effective": repr(detail["se_effective"])} for name, detail in cell["primary_family_details"].items()]
        lines = probes.lines_for_verdict_table(rows, self.report["cells"])
        self.assertEqual(lines[0], ["verdict_table", "rows", 3])
        self.assertEqual(lines[2], ["verdict_table_rows_differing_from_the_report", 0])
        rows[0]["excess_gain"] = "9.0"
        self.assertEqual(probes.lines_for_verdict_table(rows, self.report["cells"])[2], ["verdict_table_rows_differing_from_the_report", 1])


class TestMainOnSimulatedFiles(unittest.TestCase):
    def test_main_reads_four_files_and_changes_none(self):
        report = simulated_report()
        cell = report["cells"]["tier2_h1"]
        frozen = {"frozen": True, "decisions": {"G1-24_thresholds": {"n_min": 30, "n_eff_min": 30, "tolerance": 0.01}, "G1-05": {"seed": "1"}}}
        with tempfile.TemporaryDirectory(prefix="SIMULATED_evaluation_outputs_") as folder:
            folder = Path(folder)
            (folder / "report.json").write_text(json.dumps(report), encoding="utf-8")
            (folder / "gate1.json").write_text(json.dumps(frozen), encoding="utf-8")
            frozen_hash = probes.sha256_and_size_of_file(folder / "gate1.json")[0]
            config = {"gate1_parameters_v1_sha256": frozen_hash, "decisions": {"G1-24_thresholds": {"n_min": 30, "n_eff_min": 30}, "G1-05": {"seed": "1"}}, "d02_preregistration": {"primary_tests": [{"tier": "tier2", "horizon_months": 1, "families": ["family_c", "family_a", "family_b"]}]}}
            (folder / "config.json").write_text(json.dumps(config), encoding="utf-8")
            header = ["cell_key", "family_id", "verdict_bh_primary", "gain_deciding_ipw", "excess_gain", "se_effective"]
            table = ["\t".join(header)] + ["\t".join(["tier2_h1", name, cell["verdict_table"][name]["verdict_bh_primary"], repr(detail["gain_deciding_ipw"]), repr(detail["excess_gain"]), repr(detail["se_effective"])]) for name, detail in cell["primary_family_details"].items()]
            (folder / "verdicts.tsv").write_text("\n".join(table) + "\n", encoding="utf-8")
            (folder / "program.py").write_text("x = 1  # n_eff_kish is computed here\ny = 2\n", encoding="utf-8")
            hashes_before = {path.name: probes.sha256_and_size_of_file(path) for path in sorted(folder.iterdir())}
            captured = io.StringIO()
            with contextlib.redirect_stdout(captured):
                code = probes.main(["--report", str(folder / "report.json"), "--verdicts", str(folder / "verdicts.tsv"), "--gate1", str(folder / "gate1.json"), "--config", str(folder / "config.json"), "--program", str(folder / "program.py")])
            hashes_after = {path.name: probes.sha256_and_size_of_file(path) for path in sorted(folder.iterdir())}
        self.assertEqual(code, 0)
        self.assertEqual(hashes_before, hashes_after)
        text = captured.getvalue()
        self.assertIn("inputs_unchanged_during_the_run\tyes", text)
        self.assertIn("frozen_file_hash\tconfig_names\t" + frozen_hash[:16] + "\tfile_has\t" + frozen_hash[:16] + "\tequal\tTrue", text)
        self.assertIn("decision_leaf\tG1-24_thresholds\tmissing_in_config\t/tolerance", text)
        self.assertIn("families_scored_equal_the_pre_registered_list\ttier2_h1\tTrue", text)
        self.assertIn("strings_in_the_report_containing\tnot established\t0\tpartial-frame\t1", text)
        self.assertIn("lines_of_the_program_containing\tn_eff_kish\t1\tn_eff_min\t0\tnot established\t0", text)
        self.assertIn("pre_registered_cell\ttier\ttier2\thorizon_months\t1\tfamilies\t3", text)


if __name__ == "__main__":
    unittest.main(verbosity=1)
