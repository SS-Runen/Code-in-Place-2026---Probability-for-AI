"""Tests of `defect_probes_of_the_code.py` (written by a helper agent, `program-writer`, Claude Fable 5.2, on 2026-12-14).

Run: python -I -B test_defect_probes_of_the_code.py

Every input is made up (SIMULATED) and written by the tests themselves; the tests need neither the project's data nor a copy of the real pipeline. The "fake pipeline folders" are tiny folders in a temporary directory that hold stand-ins for the pipeline's modules, written here: one that follows the rules, one with known faults, one that lacks the functions.
"""

import importlib.util
import math
import os
import random
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
PROGRAM_PATH = os.path.join(HERE, "defect_probes_of_the_code.py")

sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("defect_probes_of_the_code", PROGRAM_PATH)
probes = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(probes)


# ---------- SIMULATED stand-ins for the pipeline's modules ----------

FAKE_SCORING = '''
"""SIMULATED stand-in for core/scoring.py, written by the tests."""
from fractions import Fraction
Z = Fraction(0.6744897501960817)
WRONG_TIE_ORDER = {wrong_tie_order!r}
ACCEPT_UNEQUAL_SETS = {accept_unequal_sets!r}
FLOAT_BH = {float_bh!r}


def select_winner_cheapest_within_50pct_bound(candidate_records, draw_prob_by_company):
    names = sorted(candidate_records[0]["company_means"])
    if ACCEPT_UNEQUAL_SETS:
        names = sorted(set.intersection(*(set(record["company_means"]) for record in candidate_records)))
        if len(names) < 2:
            raise KeyError("fewer than 2 shared companies")
    else:
        for record in candidate_records:
            if sorted(record["company_means"]) != names:
                raise ValueError("different company sets")
    weights = [1 / Fraction(draw_prob_by_company[name]) for name in names]
    total = sum(weights)
    rows = []
    for record in candidate_records:
        means = [Fraction(record["company_means"][name]) for name in names]
        rows.append((str(record["model_id"]), Fraction(record["cost_rank"]), int(record.get("n_families", 0)), means, sum(w * m for w, m in zip(weights, means)) / total))
    if WRONG_TIE_ORDER:
        best = max(rows, key=lambda row: (row[4], -row[1], row[0]))
    else:
        best = min(rows, key=lambda row: (-row[4], row[1], row[2], row[0]))
    inside = []
    count = len(names)
    for row in rows:
        if row is best:
            inside.append(row)
            continue
        differences = [a - b for a, b in zip(row[3], best[3])]
        d = sum(w * x for w, x in zip(weights, differences)) / total
        v = Fraction(count, count - 1) * sum((w / total) ** 2 * (x - d) ** 2 for w, x in zip(weights, differences))
        if d * d <= Z * Z * v:
            inside.append(row)
    if WRONG_TIE_ORDER:
        winner = min(inside, key=lambda row: (row[1], -row[4], row[0]))
    else:
        winner = min(inside, key=lambda row: (row[1], row[2], -row[4], row[0]))
    return {{"winner_model_id": winner[0], "diagnostic_strictly_highest_model_id": best[0], "ladder_table": [{{"model_id": row[0], "ipw_score": float(row[4]), "inside_50pct_tie_band": any(row is other for other in inside)}} for row in rows]}}


def evaluate_bh_fdr_exact(exceedance_counts_by_test, n_placebo_copies, *, fdr_level_text="0.10", dependence_mode="bh"):
    tests = len(exceedance_counts_by_test)
    divisor = Fraction(1) if dependence_mode == "bh" else sum(Fraction(1, index) for index in range(1, tests + 1))
    items = sorted((int(count) + 1, str(test_id)) for test_id, count in exceedance_counts_by_test.items())
    passing = 0
    for rank, (numerator, test_id) in enumerate(items, start=1):
        if FLOAT_BH:
            at_or_below = numerator / (n_placebo_copies + 1) <= rank * float(fdr_level_text) / tests / float(divisor)
        else:
            at_or_below = Fraction(numerator, n_placebo_copies + 1) <= Fraction(rank, tests) * Fraction(fdr_level_text) / divisor
        if at_or_below:
            passing = rank
    return {{"n_rejected": passing, "rejected_test_ids": [test_id for _, test_id in items[:passing]]}}
'''

FAKE_SCORING_THAT_FOLLOWS_SET_ORDER = '''
"""SIMULATED stand-in for core/scoring.py whose answer depends on the order in which a set of texts is walked through."""


def select_winner_cheapest_within_50pct_bound(candidate_records, draw_prob_by_company):
    first = next(iter({str(record["model_id"]) for record in candidate_records}))
    return {"winner_model_id": first, "diagnostic_strictly_highest_model_id": first, "ladder_table": [{"model_id": str(record["model_id"]), "ipw_score": -1.0, "inside_50pct_tie_band": True} for record in candidate_records]}
'''

FAKE_RUN_RECORD_THAT_OVERWRITES = '''
"""SIMULATED stand-in for core/run_record.py: no dirty flag, no Python flags, a second write replaces the first."""
import json
import os
import subprocess


def build_run_record_dict(*, segment, argv, seed_text, repo_root, input_paths=(), output_paths=(), parameters_file=None, summary=None):
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(repo_root), capture_output=True, text=True).stdout.strip()
    return {"schema_version": "fake_v1", "git_commit": head, "segment": segment}


def write_run_record(record_path, record_dict):
    os.makedirs(os.path.dirname(record_path), exist_ok=True)
    with open(record_path, "w", encoding="utf-8") as handle:
        json.dump(record_dict, handle)
'''

FAKE_RUN_RECORD_THAT_KEEPS = '''
"""SIMULATED stand-in for core/run_record.py: a dirty flag that also sees untracked files, and every write kept."""
import json
import os
import subprocess
import sys


def current_git_working_tree_dirty(repo_root):
    return bool(subprocess.run(["git", "status", "--porcelain"], cwd=str(repo_root), capture_output=True, text=True).stdout.strip())


def build_run_record_dict(*, segment, argv, seed_text, repo_root):
    return {"schema_version": "fake_v2", "git_commit": "not a commit", "git_working_tree_dirty": current_git_working_tree_dirty(repo_root), "python_isolated": bool(sys.flags.isolated), "python_dont_write_bytecode": bool(sys.flags.dont_write_bytecode)}


def write_run_record(record_path, record_dict):
    os.makedirs(os.path.dirname(record_path), exist_ok=True)
    number = len(os.listdir(os.path.dirname(record_path)))
    for path in (record_path, record_path + ".kept_%d" % number):
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(record_dict, handle)
'''

FAKE_STAGE3 = '''
"""SIMULATED stand-in for stages/stage3_lock_and_fetch.py."""
import os

OLD_SUMMARY = {{"locked_test_companies_touched": 0}}


def count_locked_test_files_on_disk(tw_fms_dir, av_us_dir, entity_master_rows):
    use_all_symbols = {use_all_symbols!r}
    side = {{}}
    for row in entity_master_rows:
        symbols = [row["primary_symbol"]] + (row["all_symbols"].split(",") if use_all_symbols else [])
        for symbol in symbols:
            side[(row["jurisdiction_exchange"], symbol.strip())] = row["side"]
    tw = sorted({{name.split("_")[0] for name in os.listdir(tw_fms_dir) if name.endswith(".json")}})
    us = sorted({{name[:-len("_monthly_adj.json")] for name in os.listdir(av_us_dir) if name.endswith("_monthly_adj.json")}})
    touched = unknown = 0
    for jurisdiction, symbols in (("TW", tw), ("US", us)):
        for symbol in symbols:
            found = side.get((jurisdiction, symbol))
            if found is None:
                unknown += 1
            elif found != "train_company":
                touched += 1
    return {{"tw_companies_on_disk": len(tw), "us_companies_on_disk": len(us), "locked_test_companies_touched": touched, "unknown_symbols_on_disk": unknown}}
'''


def write_file(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def make_fake_pipeline(folder, scoring=None, run_record=None, stage3=None):
    """Writes a SIMULATED pipeline folder with the given module texts (None: the module is absent)."""
    write_file(os.path.join(folder, "core", "__init__.py"), "")
    if scoring is not None:
        write_file(os.path.join(folder, "core", "scoring.py"), scoring)
    if run_record is not None:
        write_file(os.path.join(folder, "core", "run_record.py"), run_record)
    if stage3 is not None:
        write_file(os.path.join(folder, "stages", "__init__.py"), "")
        write_file(os.path.join(folder, "stages", "stage3_lock_and_fetch.py"), stage3)
    return folder


def run_program(arguments):
    """Runs the program as its own process. Returns (exit code, list of parsed output lines, standard error)."""
    completed = subprocess.run([sys.executable, "-I", "-B", PROGRAM_PATH, *arguments], capture_output=True, text=True, timeout=600)
    lines = [probes.parse_output_line(line) for line in completed.stdout.split("\n") if line != ""]
    return completed.returncode, lines, completed.stderr


def values(lines, probe, case_part, quantity):
    """The values of the lines of `probe` whose case holds `case_part` and whose quantity is `quantity`."""
    return [value for line_probe, case, line_quantity, value in lines if line_probe == probe and case_part in case and line_quantity == quantity]


def one_value(lines, probe, case_part, quantity):
    found = values(lines, probe, case_part, quantity)
    assert len(found) == 1, "expected one line for %r / %r / %r, found %d" % (probe, case_part, quantity, len(found))
    return found[0]


def folders_named_pycache(folder):
    return [directory for directory, _, _ in os.walk(folder) if os.path.basename(directory) == "__pycache__"]


def candidate(model_id, cost_rank, n_families, means):
    return {"model_id": model_id, "cost_rank": cost_rank, "n_families": n_families, "company_means": dict(means)}


# ---------- the reference of probe 2 against hand-computed cases ----------

class ReferenceWinnerTests(unittest.TestCase):
    EQUAL = {"x": 0.5, "y": 0.5}

    def test_scores_with_unequal_weights(self):
        # p = 1/2 and 1/4 give weights 2 and 4, W = 6. A: (2 * -1 + 4 * -2) / 6 = -5/3. B: (2 * -3 + 4 * 0) / 6 = -1.
        result = probes.reference_winner([candidate("A", 1, 1, {"x": -1.0, "y": -2.0}), candidate("B", 1, 1, {"x": -3.0, "y": 0.0})], {"x": 0.5, "y": 0.25})
        self.assertEqual(result["scores"], {"A": Fraction(-5, 3), "B": Fraction(-1)})
        self.assertEqual(result["best"], "B")
        self.assertEqual(result["at_highest_score"], ["B"])

    def test_candidate_outside_the_band(self):
        # d_i = (-1, -1): d = -1, V = 0, so d^2 = 1 > 0 and B is outside although it is cheaper.
        result = probes.reference_winner([candidate("A", 2, 1, {"x": -1.0, "y": -1.0}), candidate("B", 1, 1, {"x": -2.0, "y": -2.0})], self.EQUAL)
        self.assertEqual((result["best"], result["winner"], result["inside"]), ("A", "A", ["A"]))

    def test_band_boundary_with_two_companies(self):
        # With two equally weighted companies and differences (a, b): d = (a + b) / 2, V = (a - b)^2 / 4, so inside exactly when |a + b| <= z * |a - b|, z = 0.67448975...
        # (a, b) = (-1, 0.2): 0.8 <= 0.8094 inside. (a, b) = (-1, 0.19): 0.81 > 0.8026 outside.
        best = candidate("best", 2, 1, {"x": 0.0, "y": -1.0})
        inside = probes.reference_winner([best, candidate("cheap", 1, 1, {"x": -1.0, "y": -0.8})], self.EQUAL)
        self.assertEqual((inside["best"], inside["inside"], inside["winner"]), ("best", ["best", "cheap"], "cheap"))
        outside = probes.reference_winner([best, candidate("cheap", 1, 1, {"x": -1.0, "y": -0.81})], self.EQUAL)
        self.assertEqual((outside["best"], outside["inside"], outside["winner"]), ("best", ["best"], "best"))

    def test_variance_formula_with_three_companies_and_unequal_weights(self):
        # Weights 2, 2, 4 (p = 1/2, 1/2, 1/4), W = 8. best = P with means 0. Q has d_i = (-1, 0, 0): d = -2/8 = -1/4.
        # V = (3/2) * [(1/4)^2 (-3/4)^2 + (1/4)^2 (1/4)^2 + (1/2)^2 (1/4)^2] = (3/2) * (9/256 + 1/256 + 4/256) = 21/256. d^2 = 1/16 = 16/256.
        # z^2 * V = 0.45493... * 21/256 = 0.03732 < 0.0625, so Q is outside. With d_i = (-1, 1, 0): d = 0, inside.
        probabilities = {"x": 0.5, "y": 0.5, "w": 0.25}
        zero = {"x": 0.0, "y": 0.0, "w": 0.0}
        outside = probes.reference_winner([candidate("P", 3, 1, zero), candidate("Q", 1, 1, {"x": -1.0, "y": 0.0, "w": 0.0})], probabilities)
        self.assertEqual((outside["best"], outside["inside"]), ("P", ["P"]))
        self.assertEqual(outside["scores"]["Q"], Fraction(-1, 4))
        self.assertGreater(Fraction(1, 16), probes.Z_REFERENCE ** 2 * Fraction(21, 256))
        inside = probes.reference_winner([candidate("P", 3, 1, zero), candidate("Q", 1, 1, {"x": -1.0, "y": 1.0, "w": 0.0})], probabilities)
        self.assertEqual((inside["at_highest_score"], inside["inside"]), (["P", "Q"], ["P", "Q"]))
        self.assertEqual((inside["best"], inside["winner"]), ("Q", "Q"))

    def test_exact_tie_decided_by_cost(self):
        means = {"x": -1.0, "y": -2.0}
        result = probes.reference_winner([candidate("A", 2, 1, means), candidate("B", 1, 3, means)], self.EQUAL)
        self.assertEqual((result["best"], result["winner"], result["at_highest_score"]), ("B", "B", ["A", "B"]))

    def test_exact_tie_decided_by_families(self):
        means = {"x": -1.0, "y": -2.0}
        result = probes.reference_winner([candidate("A", 2, 3, means), candidate("B", 2, 1, means)], self.EQUAL)
        self.assertEqual((result["best"], result["winner"]), ("B", "B"))

    def test_exact_tie_decided_by_name(self):
        means = {"x": -1.0, "y": -2.0}
        result = probes.reference_winner([candidate("zeta", 2, 2, means), candidate("alpha", 2, 2, means), candidate("mid", 2, 2, means)], self.EQUAL)
        self.assertEqual((result["best"], result["winner"], result["inside"]), ("alpha", "alpha", ["alpha", "mid", "zeta"]))

    def test_winner_order_cost_then_families_then_score_then_name(self):
        best = candidate("best", 3, 1, {"x": 0.0, "y": -1.0})
        near = {"x": -1.0, "y": -0.5}      # differences (-1, 0.5): |a + b| = 0.5 <= z * 1.5, inside
        nearer = {"x": -0.9, "y": -0.5}    # differences (-0.9, 0.5): inside, higher score than `near`
        cost_first = probes.reference_winner([best, candidate("few_families", 2, 1, nearer), candidate("cheap", 1, 3, near)], self.EQUAL)
        self.assertEqual(cost_first["winner"], "cheap")
        families_second = probes.reference_winner([best, candidate("higher_score", 1, 2, nearer), candidate("fewer_families", 1, 1, near)], self.EQUAL)
        self.assertEqual(families_second["winner"], "fewer_families")
        score_third = probes.reference_winner([best, candidate("a_lower", 1, 1, near), candidate("b_higher", 1, 1, nearer)], self.EQUAL)
        self.assertEqual(score_third["winner"], "b_higher")
        name_last = probes.reference_winner([best, candidate("second", 1, 1, near), candidate("first", 1, 1, near)], self.EQUAL)
        self.assertEqual(name_last["winner"], "first")

    def test_refusals(self):
        with self.assertRaises(ValueError):
            probes.reference_winner([candidate("A", 1, 1, {"x": -1.0, "y": -1.0}), candidate("B", 1, 1, {"x": -1.0, "z": -1.0})], {"x": 0.5, "y": 0.5, "z": 0.5})
        with self.assertRaises(ValueError):
            probes.reference_winner([candidate("A", 1, 1, {"x": -1.0}), candidate("B", 1, 1, {"x": -1.0})], {"x": 0.5})
        with self.assertRaises(ValueError):
            probes.reference_winner([], {})

    def test_the_two_readings_of_a_draw_probability_can_differ(self):
        # Weights 10 and 50 as decimal fractions: 10 * (-5/64) = 50 * (-1/64), an exact tie. As doubles 0.1 and 0.02 are not 1/10 and 1/50, and the tie is gone.
        records = [candidate("A", 1, 1, {"x": -5 / 64, "y": 0.0}), candidate("B", 1, 1, {"x": 0.0, "y": -1 / 64})]
        self.assertEqual(probes.reference_winner(records, {"x": Fraction(1, 10), "y": Fraction(1, 50)})["at_highest_score"], ["A", "B"])
        self.assertEqual(len(probes.reference_winner(records, {"x": 0.1, "y": 0.02})["at_highest_score"]), 1)


# ---------- the reference of probe 4 against hand-computed families ----------

class ReferenceStepUpTests(unittest.TestCase):
    LEVEL = Fraction(1, 10)

    def test_single_test_at_and_above_the_threshold(self):
        at = probes.reference_step_up({"t": 0}, 9, self.LEVEL, "bh")          # p = 1/10, threshold 1/10
        self.assertEqual((at["rejected"], at["largest_passing_rank"], at["a_p_value_equals_the_threshold_of_its_rank"]), (frozenset({"t"}), 1, True))
        above = probes.reference_step_up({"t": 1}, 9, self.LEVEL, "bh")       # p = 2/10
        self.assertEqual((above["rejected"], above["largest_passing_rank"], above["a_p_value_equals_the_threshold_of_its_rank"]), (frozenset(), 0, False))

    def test_four_tests_two_rejected(self):
        # N = 39: p = 1/40, 2/40, 31/40, 40/40; thresholds k/40. Ranks 1 and 2 pass (both exactly at the threshold), ranks 3 and 4 do not.
        result = probes.reference_step_up({"a": 0, "b": 1, "c": 30, "d": 39}, 39, self.LEVEL, "bh")
        self.assertEqual((result["rejected"], result["largest_passing_rank"], result["a_p_value_equals_the_threshold_of_its_rank"]), (frozenset({"a", "b"}), 2, True))

    def test_step_up_rejects_below_a_later_passing_rank(self):
        # N = 29: p = 2/30, 2/30, 3/30; thresholds 1/30, 2/30, 3/30. Rank 1 fails, ranks 2 and 3 pass: all three are rejected.
        result = probes.reference_step_up({"a": 1, "b": 1, "c": 2}, 29, self.LEVEL, "bh")
        self.assertEqual((result["rejected"], result["largest_passing_rank"]), (frozenset({"a", "b", "c"}), 3))

    def test_no_exact_tie_flag_when_strictly_below(self):
        # N = 99: p = 1/100, 50/100; thresholds 5/100, 10/100. Rank 1 passes strictly.
        result = probes.reference_step_up({"a": 0, "b": 49}, 99, self.LEVEL, "bh")
        self.assertEqual((result["rejected"], result["a_p_value_equals_the_threshold_of_its_rank"]), (frozenset({"a"}), False))

    def test_by_uses_the_harmonic_number(self):
        # m = 2: c = 3/2; thresholds k * (1/10) / (2 * 3/2) = k/30. N = 29: p = 1/30 (at the threshold of rank 1) and 6/30.
        by = probes.reference_step_up({"a": 0, "b": 5}, 29, self.LEVEL, "by")
        self.assertEqual((by["rejected"], by["a_p_value_equals_the_threshold_of_its_rank"]), (frozenset({"a"}), True))
        # N = 99: p = 4/100 is above the threshold 1/30 of rank 1 (by) and below the threshold 1/20 of rank 1 (bh); the other p = 50/100 is above every threshold.
        self.assertEqual(probes.reference_step_up({"a": 3, "b": 49}, 99, self.LEVEL, "by")["rejected"], frozenset())
        bh = probes.reference_step_up({"a": 3, "b": 49}, 99, self.LEVEL, "bh")
        self.assertEqual((bh["rejected"], bh["a_p_value_equals_the_threshold_of_its_rank"]), (frozenset({"a"}), False))
        self.assertEqual(probes.harmonic_number(4), Fraction(25, 12))

    def test_equal_p_values_are_rejected_together(self):
        # N = 29: p = 1/30, 1/30, 30/30; thresholds 1/30, 2/30, 3/30: ranks 1 and 2 pass.
        result = probes.reference_step_up({"a": 0, "b": 0, "c": 29}, 29, self.LEVEL, "bh")
        self.assertEqual(result["rejected"], frozenset({"a", "b"}))

    def test_exact_tie_family_must_reject_exactly_k(self):
        for tests, rank in ((1, 1), (9, 1), (9, 4), (9, 9), (16, 7), (37, 36)):
            counts, copies = probes.exact_tie_family(tests, rank)
            self.assertEqual((len(counts), copies), (tests, 10 * tests - 1))
            self.assertEqual(sorted(counts.values()), [rank - 1] * rank + [copies] * (tests - rank))
            result = probes.reference_step_up(counts, copies, self.LEVEL, "bh")
            self.assertEqual((len(result["rejected"]), result["a_p_value_equals_the_threshold_of_its_rank"]), (rank, True))

    def test_double_precision_ranks(self):
        self.assertEqual(probes.ranks_where_double_precision_misjudges_the_tie(16), [])
        for tests in (144, 800):
            ranks = probes.ranks_where_double_precision_misjudges_the_tie(tests)
            self.assertEqual(ranks, [rank for rank in range(1, tests + 1) if rank / (10 * tests) > rank * 0.10 / tests])
            self.assertTrue(all(Fraction(rank, 10 * tests) == Fraction(rank, tests) * Fraction(1, 10) for rank in ranks))
            self.assertGreater(len(ranks), 0)
        self.assertEqual(probes.ranks_to_test(37, [5]), list(range(1, 38)))
        chosen = probes.ranks_to_test(800, [3, 799])
        self.assertEqual(chosen, sorted(set([3, 799] + list(range(20, 801, 20)))))
        self.assertEqual(len(chosen), 42)


# ---------- generators of random cases ----------

class GeneratorTests(unittest.TestCase):
    def test_unequal_sets_cases_are_of_the_kind_asked_for(self):
        generator = probes.seeded_generator(7, "test")
        numbers_of_candidates = set()
        sizes = set()
        for index in range(800):
            kind = probes.UNEQUAL_SET_KINDS[index % 4]
            case = probes.random_unequal_sets_case(generator, kind)
            sets = [set(one["company_means"]) for one in case["candidates"]]
            self.assertEqual(probes.classify_company_sets(sets), kind)
            self.assertEqual(case["kind"], kind)
            numbers_of_candidates.add(len(sets))
            for one in case["candidates"]:
                sizes.add(len(one["company_means"]))
                self.assertTrue(all(-3.0 <= mean <= 0.0 for mean in one["company_means"].values()))
            self.assertEqual(set(case["draw_probability"]), set().union(*sets))
            self.assertEqual(set(case["draw_probability"].values()), {0.1})
            self.assertEqual(len({one["model_id"] for one in case["candidates"]}), len(case["candidates"]))
        self.assertEqual(numbers_of_candidates, {2, 3})
        self.assertEqual((min(sizes), max(sizes)), (3, 12))

    def test_classify_company_sets(self):
        self.assertEqual(probes.classify_company_sets([{"a", "b"}, {"b", "a"}]), "all_the_same")
        self.assertEqual(probes.classify_company_sets([{"a", "b", "c"}, {"a", "b"}]), "proper_subset")
        self.assertEqual(probes.classify_company_sets([{"a", "b", "c"}, {"a", "b", "d"}, {"a", "b", "c"}]), "partial_overlap_at_least_2_shared")
        self.assertEqual(probes.classify_company_sets([{"a", "b", "c"}, {"a", "e", "d"}]), "exactly_1_shared")
        self.assertEqual(probes.classify_company_sets([{"a", "b"}, {"c", "d"}]), "no_shared")
        self.assertEqual(probes.classify_company_sets([{"a"}, {"b"}, {"c"}]), "more_than_two_different_sets")

    def test_same_seed_gives_the_same_cases_and_another_seed_other_cases(self):
        def cases(seed):
            generator = probes.seeded_generator(seed, "part")
            return [probes.random_unequal_sets_case(generator, probes.UNEQUAL_SET_KINDS[index % 4]) for index in range(20)] + [probes.random_same_set_case(generator) for _ in range(10)] + [probes.random_agreement_case(generator, index) for index in range(20)] + [probes.random_family(generator, "b_uniform") for _ in range(10)] + [probes.flip_search_input(generator, index, "means_uniform_in_minus_3_to_0") for index in range(5)]
        self.assertEqual(cases(11), cases(11))
        self.assertNotEqual(cases(11), cases(12))
        first, second = probes.seeded_generator(5, "one part"), probes.seeded_generator(5, "another part")
        self.assertNotEqual(first.random(), second.random())

    def test_same_set_cases_have_one_set_in_different_orders(self):
        generator = probes.seeded_generator(3, "test")
        for _ in range(300):
            case = probes.random_same_set_case(generator)
            orders = [list(one["company_means"]) for one in case["candidates"]]
            self.assertEqual(len({frozenset(order) for order in orders}), 1)
            self.assertNotEqual(orders[0], orders[1])
            self.assertTrue(3 <= len(orders[0]) <= 40)
            in_sorted_order = probes.with_sorted_dictionaries(case["candidates"])
            for original, sorted_one in zip(case["candidates"], in_sorted_order):
                self.assertEqual(list(sorted_one["company_means"]), sorted(original["company_means"]))
                self.assertEqual(sorted_one["company_means"], original["company_means"])
                self.assertEqual(sorted_one["model_id"], original["model_id"])

    def test_agreement_cases_follow_the_stated_shares_and_ranges(self):
        generator = probes.seeded_generator(9, "test")
        total = 1000
        copied = equal_costs = on_grid = ties_of_the_highest = 0
        numbers_of_candidates, numbers_of_companies, probabilities, costs, families = set(), set(), set(), set(), set()
        for index in range(total):
            case = probes.random_agreement_case(generator, index)
            records = case["candidates"]
            numbers_of_candidates.add(len(records))
            numbers_of_companies.add(len(case["draw_probability"]))
            probabilities.update(case["draw_probability"].values())
            self.assertEqual(len({record["model_id"] for record in records}), len(records))
            self.assertEqual(len({tuple(record["company_means"]) for record in records}), 1, "every dictionary of a case has the same company order")
            for record in records:
                costs.add(record["cost_rank"])
                families.add(record["n_families"])
                for mean in record["company_means"].values():
                    self.assertTrue(-3.0 <= mean <= 0.0)
                    if case["means_kind"] == "grid_of_1_64":
                        self.assertEqual(mean * 64, int(mean * 64))
            for name, probability in case["draw_probability"].items():
                self.assertEqual(float(case["draw_probability_as_decimal_fractions"][name]), probability)
            on_grid += case["means_kind"] == "grid_of_1_64"
            copied += case["means_copied"]
            equal_costs += case["costs_made_equal"]
            pairs_with_the_same_means = [(first, second) for position, first in enumerate(records) for second in records[position + 1:] if first["company_means"] == second["company_means"]]
            if case["means_copied"]:
                self.assertTrue(pairs_with_the_same_means)
                reference = probes.reference_winner(records, case["draw_probability"])
                first, second = pairs_with_the_same_means[0]
                self.assertEqual(reference["scores"][first["model_id"]], reference["scores"][second["model_id"]])
                ties_of_the_highest += len(reference["at_highest_score"]) >= 2
            if case["costs_made_equal"]:
                self.assertTrue(any(first["cost_rank"] == second["cost_rank"] for first, second in pairs_with_the_same_means))
        self.assertEqual((on_grid, copied, equal_costs), (500, 400, 200))
        self.assertEqual(numbers_of_candidates, {2, 3, 4, 5})
        self.assertEqual((min(numbers_of_companies), max(numbers_of_companies)), (2, 40))
        self.assertEqual(probabilities, {0.02, 0.05, 0.1, 0.2, 0.5})
        self.assertEqual((costs, families), ({1, 2, 3}, {1, 2, 3}))
        self.assertGreater(ties_of_the_highest, 50)

    def test_flip_search_inputs_are_exact_ties_of_permuted_means(self):
        generator = probes.seeded_generator(4, "test")
        largest_size_among_cancelling_pairs = 0.0
        for index in range(60):
            kind = "means_uniform_in_minus_3_to_0" if index < 30 else "means_in_cancelling_pairs_of_sizes_2^-40_to_2^80"
            case = probes.flip_search_input(generator, index, kind)
            first, second = case["candidates"]
            self.assertEqual(sorted(first["company_means"].values()), sorted(second["company_means"].values()))
            self.assertEqual(list(first["company_means"]), list(second["company_means"]))
            self.assertNotEqual(list(first["company_means"].values()), list(second["company_means"].values()))
            self.assertEqual((first["cost_rank"], first["n_families"]), (second["cost_rank"], second["n_families"]))
            self.assertEqual(set(case["draw_probability"].values()), {0.1})
            self.assertTrue(all(name.startswith("i%04d_" % index) for name in case["draw_probability"]))
            reference = probes.reference_winner(case["candidates"], case["draw_probability"])
            self.assertEqual(reference["at_highest_score"], ["A", "B"])
            if index >= 30:
                self.assertEqual(reference["scores"]["A"], 0)
                self.assertEqual(sum(Fraction(mean) for mean in first["company_means"].values()), 0)
                largest_size_among_cancelling_pairs = max(largest_size_among_cancelling_pairs, max(abs(mean) for mean in first["company_means"].values()))
        self.assertGreater(largest_size_among_cancelling_pairs, 2.0 ** 60)

    def test_determinism_input(self):
        case = probes.determinism_input(probes.seeded_generator(1, "test"))
        self.assertEqual(len(case["candidates"]), 3)
        self.assertEqual(list(case["draw_probability"]), ["c%03d" % index for index in range(300)])
        self.assertTrue(all(list(one["company_means"]) == list(case["draw_probability"]) for one in case["candidates"]))

    def test_random_families(self):
        generator = probes.seeded_generator(2, "test")
        sizes, copies_seen = set(), set()
        small_share = {"b_uniform": 0, "some_b_small": 0}
        for kind in ("b_uniform", "some_b_small"):
            for _ in range(600):
                counts, copies = probes.random_family(generator, kind)
                sizes.add(len(counts))
                copies_seen.add(copies)
                self.assertTrue(all(0 <= count <= copies for count in counts.values()))
                small_share[kind] += sum(count <= copies // 50 for count in counts.values()) / len(counts)
        self.assertEqual((min(sizes), max(sizes)), (1, 60))
        self.assertTrue(min(copies_seen) >= 1 and max(copies_seen) <= 400)
        self.assertGreater(small_share["some_b_small"], 3 * small_share["b_uniform"])
        with self.assertRaises(ValueError):
            probes.random_family(generator, "no such kind")


# ---------- output lines and small pure functions ----------

class OutputLineTests(unittest.TestCase):
    def test_format_and_parse_round_trip(self):
        line = probes.format_output_line("bh-exact", "SIMULATED case 1", "families", 12)
        self.assertEqual(line, "bh-exact\tSIMULATED case 1\tfamilies\t12")
        self.assertEqual(probes.parse_output_line(line + "\n"), ("bh-exact", "SIMULATED case 1", "families", "12"))
        self.assertEqual(probes.parse_output_line("p\tc\tq\t"), ("p", "c", "q", ""))

    def test_tabs_and_line_ends_inside_cells_become_spaces(self):
        line = probes.format_output_line("p", "a\tb", "q\nr", "v\r\nw")
        self.assertEqual(probes.parse_output_line(line), ("p", "a b", "q r", "v  w"))

    def test_parse_refuses_other_numbers_of_cells(self):
        for bad in ("", "a\tb\tc", "a\tb\tc\td\te"):
            with self.assertRaises(ValueError):
                probes.parse_output_line(bad)

    def test_parse_tests_list(self):
        self.assertEqual(probes.parse_tests_list("144, 9,16"), [144, 9, 16])
        for bad in ("", "0", "5001", "a", ",".join(["3"] * 21)):
            with self.assertRaises(ValueError):
                probes.parse_tests_list(bad)

    def test_float_ordinal_counts_doubles(self):
        self.assertEqual(probes.float_ordinal(math.nextafter(1.0, 2.0)) - probes.float_ordinal(1.0), 1)
        self.assertEqual(probes.float_ordinal(-1.0) - probes.float_ordinal(math.nextafter(-1.0, -2.0)), 1)
        self.assertEqual(probes.float_ordinal(5e-324) - probes.float_ordinal(-5e-324), 2)
        self.assertEqual((probes.float_ordinal(0.0), probes.float_ordinal(-0.0)), (0, 0))
        generator = random.Random(1)
        numbers = sorted(generator.uniform(-3, 3) for _ in range(200))
        self.assertEqual([probes.float_ordinal(number) for number in numbers], sorted(probes.float_ordinal(number) for number in numbers))

    def test_summary_across_processes(self):
        def result(winner, highest, score, raised=False):
            return {"raised": raised, "error_type": "E" if raised else "", "error_message": "", "winner": winner, "strictly_highest": highest, "scores_hex": {} if raised else {"A": float(score).hex(), "B": (-2.0).hex()}, "inside": []}
        same = probes.summary_across_processes([result("A", "A", -1.0)] * 3)
        self.assertEqual((same["processes"], same["distinct_outputs"], same["distinct_winner"], same["largest_score_difference_in_units_of_the_last_place"]), (3, 1, 1, 0))
        differing = probes.summary_across_processes([result("A", "A", -1.0), result("A", "B", math.nextafter(math.nextafter(-1.0, 0.0), 0.0)), result("A", "A", -1.0)])
        self.assertEqual((differing["distinct_outputs"], differing["distinct_strictly_highest"], differing["distinct_winner"], differing["largest_score_difference_in_units_of_the_last_place"]), (2, 2, 1, 2))
        with_error = probes.summary_across_processes([result("A", "A", -1.0), result("", "", 0.0, raised=True)])
        self.assertEqual((with_error["any_raised"], with_error["largest_score_difference_in_units_of_the_last_place"]), (True, None))

    def test_call_winner_function(self):
        def raising(candidates, probabilities):
            raise KeyError("no such company")
        outcome = probes.call_winner_function(raising, [], {})
        self.assertEqual((outcome["raised"], outcome["error_type"], outcome["winner"]), (True, "KeyError", ""))

        def answering(candidates, probabilities):
            return {"winner_model_id": "B", "diagnostic_strictly_highest_model_id": "A", "ladder_table": [{"model_id": "A", "ipw_score": -0.5, "inside_50pct_tie_band": True}, {"model_id": "B", "ipw_score": -0.75, "inside_50pct_tie_band": False}]}
        outcome = probes.call_winner_function(answering, [], {})
        self.assertEqual((outcome["raised"], outcome["winner"], outcome["strictly_highest"], outcome["inside"], outcome["scores_hex"]), (False, "B", "A", ["A"], {"A": (-0.5).hex(), "B": (-0.75).hex()}))
        reference = {"best": "A", "winner": "A", "inside": ["A", "B"]}
        self.assertEqual(probes.differences_from_reference(outcome, reference), {"strictly_highest": False, "winner": True, "inside": True})
        self.assertEqual(probes.candidates_as_text([candidate("x", 1, 2, {}), candidate("y", 3, 1, {})]), "(1,2,x);(3,1,y)")

    def test_text_search_lines(self):
        source = "\n".join([
            "def evaluate_bh_fdr_exact(counts, copies):",                        # 1 inside the function
            "    return p_value <= fdr_level  # inside",                           # 2 inside the function
            "",                                                                    # 3
            "def other(p_value, fdr_level, rank, m) -> bool:  # fdr",              # 4 only an arrow: no comparison
            "    \"\"\"Benjamini-Hochberg: reject when p <= rank * q / m.\"\"\"",  # 5 counted
            "    bh_rank = 3",                                                     # 6 no comparison operator
            "    shifted = bh_rank << 2",                                          # 7 a shift, no comparison
            "    return p_value <= rank * fdr_level / m",                          # 8 counted
            "x = 1 if a < b else 2",                                               # 9 no word
            "passes = [p for p in ps if p > FDR]",                                 # 10 counted
        ])
        self.assertEqual([number for number, _ in probes.comparison_operator_lines_about_fdr(source)], [5, 8, 10])
        self.assertEqual([number for number, _ in probes.comparison_operator_lines_about_fdr("def broken(:\n    fdr <= 1\n")], [2])

    def test_symbols_and_sides(self):
        self.assertEqual(probes.tw_symbol_of_file_name("2330_2020.json"), "2330")
        self.assertEqual(probes.tw_symbol_of_file_name("AB_C_1999.json"), "AB_C")
        for name in ("2330.json", "2330_20.json", "2330_2020.txt", "_2020.json"):
            self.assertIsNone(probes.tw_symbol_of_file_name(name))
        self.assertEqual(probes.us_symbol_of_file_name("A_B_monthly_adj.json", "_monthly_adj.json"), "A_B")
        self.assertIsNone(probes.us_symbol_of_file_name("ABC_splits.json", "_monthly_adj.json"))
        self.assertIsNone(probes.us_symbol_of_file_name("_monthly_adj.json", "_monthly_adj.json"))
        rows = probes.simulated_entity_master() + [{"entity_id": "SIM_US_TRAIN_2", "jurisdiction_exchange": "US", "primary_symbol": " NEW ", "all_symbols": "NEW, QQQ ,", "side": "train_company"}]
        self.assertEqual(len(probes.simulated_entity_master()), 4)
        self.assertEqual(probes.symbols_by_side(rows, "US", False), ({"TRN", "NEW"}, {"PPP"}))
        self.assertEqual(probes.symbols_by_side(rows, "US", True), ({"TRN", "NEW", "QQQ"}, {"PPP", "QQQ"}))
        self.assertEqual(probes.symbols_by_side(rows, "TW", True), ({"1101"}, {"2202", "3303"}))
        training, test = probes.symbols_by_side(rows, "US", True)
        self.assertEqual(probes.counts_by_side_of_symbols({"TRN", "PPP", "QQQ", "ZZZ", "NEW"}, training, test), {"training_side_rows_only": 2, "test_side_rows_only": 1, "rows_of_both_sides": 1, "no_row": 1})
        self.assertEqual(len(probes.simulated_lock_count_cases()), 7)


# ---------- the whole program on SIMULATED pipeline folders ----------

class ProgramOnFakePipelinesTests(unittest.TestCase):
    SMALL = ["--random-cases", "60", "--processes", "3", "--flip-tries", "6", "--flip-processes", "8", "--tests", "144,9", "--hash-seeds", "fixed"]

    def setUp(self):
        self._temporary = tempfile.TemporaryDirectory(prefix="test_defect_probes_")
        self.folder = self._temporary.name

    def tearDown(self):
        self._temporary.cleanup()

    def test_missing_functions_and_modules_are_reported_and_the_run_goes_on(self):
        pipeline = make_fake_pipeline(os.path.join(self.folder, "empty"), scoring='"""SIMULATED: a module without the functions."""\n')
        code, lines, stderr = run_program(["all", "--pipeline-dir", pipeline, *self.SMALL])
        self.assertEqual(code, 0, stderr)
        for probe in ("winner-company-sets", "winner-reference-agreement", "winner-determinism"):
            self.assertEqual(one_value(lines, probe, "function_present", "select_winner_cheapest_within_50pct_bound"), "no")
        self.assertEqual(one_value(lines, "bh-exact", "function_present", "evaluate_bh_fdr_exact"), "no")
        self.assertEqual(values(lines, "bh-exact", "exact ties through the function", "not_run"), ["function_absent"])
        self.assertTrue(one_value(lines, "run-record", "module_import", "core.run_record").startswith("failed: "))
        self.assertEqual(one_value(lines, "run-record", "function_present", "build_run_record_dict"), "no")
        self.assertTrue(one_value(lines, "lock-count", "module_import", "stages.stage3_lock_and_fetch").startswith("failed: "))
        self.assertEqual(one_value(lines, "lock-count", "function_present", "count_locked_test_files_on_disk"), "no")
        self.assertEqual(one_value(lines, "lock-count", "source of stages", "not_run"), "file_absent")
        self.assertEqual([line for line in lines if line[1] == "probe_failed"], [])
        # the parts that need no function of the pipeline still ran
        self.assertEqual(one_value(lines, "bh-exact", "m = 9, D = 90", "ranks"), "9")
        self.assertEqual(one_value(lines, "bh-exact", "kind b_uniform, mode bh", "families"), "60")
        self.assertEqual(one_value(lines, "bh-exact", "kind b_uniform, mode bh", "families_in_which_statsmodels_rejected_set_differs_from_the_references"), "0")
        self.assertEqual({line[0] for line in lines}, {"run"} | set(probes.PROBES))
        self.assertEqual(folders_named_pycache(pipeline), [])
        self.assertEqual(one_value(lines, "run", "core/run_record.py", "sha256"), "file_absent")

    def test_a_pipeline_that_follows_the_rules(self):
        pipeline = make_fake_pipeline(os.path.join(self.folder, "good"), scoring=FAKE_SCORING.format(wrong_tie_order=False, accept_unequal_sets=False, float_bh=False), run_record=FAKE_RUN_RECORD_THAT_KEEPS, stage3=FAKE_STAGE3.format(use_all_symbols=True))
        code, lines, stderr = run_program(["all", "--pipeline-dir", pipeline, *self.SMALL])
        self.assertEqual(code, 0, stderr)
        self.assertEqual([line for line in lines if line[1] == "probe_failed"], [], stderr)
        # probe 1
        self.assertEqual(values(lines, "winner-company-sets", "SIMULATED built-in case", "raised"), ["yes", "yes"])
        self.assertEqual(values(lines, "winner-company-sets", "SIMULATED built-in case", "error_type"), ["ValueError", "ValueError"])
        for kind in probes.UNEQUAL_SET_KINDS:
            self.assertEqual(one_value(lines, "winner-company-sets", "of kind %s" % kind, "cases"), "15")
            self.assertEqual(one_value(lines, "winner-company-sets", "of kind %s" % kind, "refused_an_exception_was_raised"), "15")
            self.assertEqual(one_value(lines, "winner-company-sets", "of kind %s" % kind, "refused_with_ValueError"), "15")
        self.assertEqual(one_value(lines, "winner-company-sets", "different dictionary orders", "accepted_a_result_was_returned"), "500")
        self.assertEqual(one_value(lines, "winner-company-sets", "different dictionary orders", "result_identical_to_the_result_with_sorted_dictionaries"), "500")
        # probe 2: this stand-in is the rule in exact arithmetic with draw probabilities read as doubles, so it agrees with that reading everywhere
        reading = "exact value of its double"
        self.assertEqual(one_value(lines, "winner-reference-agreement", reading, "cases"), "60")
        self.assertEqual(one_value(lines, "winner-reference-agreement", reading, "cases_in_which_the_pipeline_function_raised"), "0")
        self.assertGreater(int(one_value(lines, "winner-reference-agreement", reading, "cases_with_an_exact_tie_of_the_highest_score_by_the_reference")), 5)
        for quantity in ("cases_in_which_diagnostic_strictly_highest_model_id_differs_from_the_reference_best", "cases_in_which_winner_model_id_differs_from_the_reference_winner", "cases_in_which_the_set_inside_the_band_differs_from_the_reference"):
            self.assertEqual(one_value(lines, "winner-reference-agreement", reading, quantity), "0")
        self.assertEqual([line for line in lines if "differing case" in line[1] and "as_exact_value_of_the_double" in line[1]], [])
        # probe 3: exact arithmetic over sorted names cannot depend on the process
        self.assertEqual(one_value(lines, "winner-determinism", "all processes", "processes"), "3")
        self.assertEqual(one_value(lines, "winner-determinism", "all processes", "distinct_outputs"), "1")
        self.assertEqual(one_value(lines, "winner-determinism", "all processes", "largest_difference_between_two_processes_scores_in_units_of_the_last_place"), "0")
        self.assertEqual(len(values(lines, "winner-determinism", "; process 0", "winner_model_id")), 3)
        self.assertEqual(one_value(lines, "winner-determinism", "flip search; all inputs", "inputs_tried"), "6")
        for kind in ("means_uniform_in_minus_3_to_0", "means_in_cancelling_pairs"):
            self.assertEqual(one_value(lines, "winner-determinism", kind, "inputs_tried"), "3")
            self.assertEqual(one_value(lines, "winner-determinism", kind, "inputs_on_which_two_processes_disagreed_about_diagnostic_strictly_highest_model_id"), "0")
            self.assertEqual(one_value(lines, "winner-determinism", kind, "inputs_on_which_two_processes_disagreed_about_winner_model_id"), "0")
        # probe 4
        self.assertEqual(one_value(lines, "bh-exact", "function_present", "evaluate_bh_fdr_exact"), "yes")
        misjudged = len(probes.ranks_where_double_precision_misjudges_the_tie(144))
        self.assertEqual(one_value(lines, "bh-exact", "independent of the pipeline; m = 144", "ranks_for_which_k_over_D_le_k_times_0.10_over_m_is_False"), str(misjudged))
        self.assertEqual(one_value(lines, "bh-exact", "exact ties through the function; m = 144", "pairs_m_k_tested"), "144")
        self.assertEqual(one_value(lines, "bh-exact", "exact ties through the function; all m", "pairs_m_k_tested"), "153")
        self.assertEqual(one_value(lines, "bh-exact", "exact ties through the function; all m", "pairs_in_which_n_rejected_differs_from_k"), "0")
        for kind in ("b_uniform", "some_b_small"):
            for mode in ("bh", "by"):
                label = "kind %s, mode %s" % (kind, mode)
                self.assertEqual(one_value(lines, "bh-exact", label, "families_in_which_the_functions_rejected_set_differs_from_the_references"), "0")
                self.assertEqual(one_value(lines, "bh-exact", label, "families_in_which_statsmodels_rejected_set_differs_from_the_functions"), "0")
                self.assertEqual(one_value(lines, "bh-exact", label, "families_in_which_statsmodels_rejected_set_differs_from_the_references"), "0")
        self.assertGreater(int(one_value(lines, "bh-exact", "kind some_b_small, mode bh", "families_in_which_the_reference_rejects_at_least_one_test")), 10)
        self.assertEqual(one_value(lines, "bh-exact", "text search", "lines_with_fdr_benjamini_or_bh__and_a_comparison_operator"), "0")
        self.assertEqual(one_value(lines, "bh-exact", "text search", "files_searched"), "5")
        # probe 5
        self.assertEqual(one_value(lines, "run-record", "clean temporary repository", "schema_version"), "fake_v2")
        self.assertEqual(one_value(lines, "run-record", "clean temporary repository", "key_present_python_isolated"), "yes")
        self.assertEqual(one_value(lines, "run-record", "clean temporary repository", "value_of_python_isolated"), "True")
        self.assertEqual(len(one_value(lines, "run-record", "clean temporary repository", "head_of_the_temporary_repository")), 40)
        self.assertEqual([one_value(lines, "run-record", "in the state %s" % state, "record_git_working_tree_dirty") for state in ("clean", "unrelated_file_changed", "pipeline_file_changed", "untracked_pipeline_file_added")], ["False", "True", "True", "True"])
        self.assertEqual(one_value(lines, "run-record", "in the state clean", "record_git_commit_equals_head_of_the_temporary_repository"), "no")
        self.assertEqual(one_value(lines, "run-record", "two calls", "files_in_the_records_folder_and_below"), "3")
        self.assertEqual(one_value(lines, "run-record", "two calls", "content_of_the_first_call_can_still_be_found"), "yes")
        # probe 6: this stand-in looks at all_symbols too
        self.assertEqual(one_value(lines, "lock-count", "source of stages", 'lines_that_hold_the_text_"locked_test_companies_touched": 0'), "1")
        touched = values(lines, "lock-count", "SIMULATED entity master", "function_returns_locked_test_companies_touched")
        unknown = values(lines, "lock-count", "SIMULATED entity master", "function_returns_unknown_symbols_on_disk")
        self.assertEqual((touched, unknown), (["0", "1", "1", "1", "1", "0", "0"], ["0", "0", "0", "0", "0", "1", "1"]))
        self.assertEqual(values(lines, "lock-count", "SIMULATED entity master", "function_returns_tw_companies_on_disk"), ["1", "2", "1", "2", "1", "2", "1"])
        self.assertEqual(one_value(lines, "lock-count", "real folders", "not_run"), "--tw-dir, --us-dir and --entity-master were not all given")
        self.assertEqual(folders_named_pycache(pipeline), [])

    def test_a_pipeline_with_known_faults(self):
        pipeline = make_fake_pipeline(os.path.join(self.folder, "faulty"), scoring=FAKE_SCORING.format(wrong_tie_order=True, accept_unequal_sets=True, float_bh=True), run_record=FAKE_RUN_RECORD_THAT_OVERWRITES, stage3=FAKE_STAGE3.format(use_all_symbols=False))
        code, lines, stderr = run_program(["all", "--pipeline-dir", pipeline, *self.SMALL])
        self.assertEqual(code, 0, stderr)
        self.assertEqual([line for line in lines if line[1] == "probe_failed"], [], stderr)
        # probe 1: unequal sets are accepted when at least 2 companies are shared
        self.assertEqual(values(lines, "winner-company-sets", "SIMULATED built-in case", "raised"), ["yes", "no"])
        self.assertEqual(values(lines, "winner-company-sets", "SIMULATED built-in case", "error_type"), ["KeyError", ""])
        self.assertEqual(one_value(lines, "winner-company-sets", "of kind proper_subset", "accepted_a_result_was_returned"), "15")
        self.assertEqual(one_value(lines, "winner-company-sets", "of kind partial_overlap_at_least_2_shared", "accepted_a_result_was_returned"), "15")
        self.assertEqual(one_value(lines, "winner-company-sets", "of kind exactly_1_shared", "refused_with_KeyError"), "15")
        self.assertEqual(one_value(lines, "winner-company-sets", "of kind no_shared", "refused_an_exception_was_raised"), "15")
        # probe 2: the wrong order at ties shows as differences, and the band itself is still right
        reading = "exact value of its double"
        ties = int(one_value(lines, "winner-reference-agreement", reading, "cases_with_an_exact_tie_of_the_highest_score_by_the_reference"))
        differing_best = int(one_value(lines, "winner-reference-agreement", reading, "cases_in_which_diagnostic_strictly_highest_model_id_differs_from_the_reference_best"))
        differing_best_among_ties = int(one_value(lines, "winner-reference-agreement", reading, "cases_in_which_diagnostic_strictly_highest_model_id_differs_from_the_reference_best_among_cases_with_an_exact_tie_of_the_highest_score"))
        self.assertGreater(differing_best, 0)
        self.assertEqual(differing_best, differing_best_among_ties)
        self.assertLessEqual(differing_best_among_ties, ties)
        self.assertGreater(int(one_value(lines, "winner-reference-agreement", reading, "cases_in_which_winner_model_id_differs_from_the_reference_winner")), 0)
        self.assertEqual(one_value(lines, "winner-reference-agreement", reading, "cases_in_which_the_set_inside_the_band_differs_from_the_reference"), "0")
        examples = sorted({line[1] for line in lines if "differing case" in line[1] and "as_exact_value_of_the_double" in line[1]})
        self.assertTrue(1 <= len(examples) <= 5)
        self.assertEqual(len(values(lines, "winner-reference-agreement", examples[0], "candidates_as_cost_rank_n_families_model_id")), 1)
        # probe 4: the comparison in double precision fails at exactly the misjudged ranks
        misjudged = len(probes.ranks_where_double_precision_misjudges_the_tie(144))
        self.assertGreater(misjudged, 0)
        self.assertEqual(one_value(lines, "bh-exact", "exact ties through the function; m = 144", "pairs_in_which_n_rejected_differs_from_k"), str(misjudged))
        self.assertEqual(one_value(lines, "bh-exact", "exact ties through the function; m = 9", "pairs_in_which_n_rejected_differs_from_k"), "0")
        # probe 5
        self.assertEqual(one_value(lines, "run-record", "function_present", "current_git_working_tree_dirty"), "no")
        self.assertEqual(one_value(lines, "run-record", "clean temporary repository", "key_present_git_working_tree_dirty"), "no")
        self.assertEqual(one_value(lines, "run-record", "clean temporary repository", "value_of_python_isolated"), "key_absent")
        self.assertEqual(one_value(lines, "run-record", "in the state pipeline_file_changed", "record_git_working_tree_dirty"), "key_absent")
        self.assertEqual(one_value(lines, "run-record", "in the state pipeline_file_changed", "record_git_commit_equals_head_of_the_temporary_repository"), "yes")
        self.assertEqual(one_value(lines, "run-record", "in the state pipeline_file_changed", "current_git_working_tree_dirty_returns"), "function_absent")
        self.assertEqual(one_value(lines, "run-record", "two calls", "files_in_the_records_folder_and_below"), "1")
        self.assertEqual(one_value(lines, "run-record", "two calls", "content_of_the_first_call_can_still_be_found"), "no")
        self.assertEqual(one_value(lines, "run-record", "two calls", "the_file_at_the_path_holds_the_content_of_the_second_call"), "yes")
        # probe 6: this stand-in looks at primary_symbol only, so a file of the second symbol Q counts as unknown
        touched = values(lines, "lock-count", "SIMULATED entity master", "function_returns_locked_test_companies_touched")
        unknown = values(lines, "lock-count", "SIMULATED entity master", "function_returns_unknown_symbols_on_disk")
        self.assertEqual((touched, unknown), (["0", "1", "1", "0", "0", "0", "0"], ["0", "0", "0", "1", "1", "1", "1"]))

    def test_a_winner_function_that_follows_set_order_is_caught_and_fixed_hash_seeds_repeat(self):
        pipeline = make_fake_pipeline(os.path.join(self.folder, "set_order"), scoring=FAKE_SCORING_THAT_FOLLOWS_SET_ORDER)
        arguments = ["winner-determinism", "--pipeline-dir", pipeline, "--processes", "12", "--flip-tries", "4", "--flip-processes", "12", "--hash-seeds", "fixed"]
        code, lines, stderr = run_program(arguments)
        self.assertEqual(code, 0, stderr)
        self.assertEqual(one_value(lines, "winner-determinism", "interpreter", "hash_seeds_of_the_child_processes"), "fixed")
        self.assertGreater(int(one_value(lines, "winner-determinism", "all processes", "distinct_outputs")), 1)
        self.assertEqual(one_value(lines, "winner-determinism", "all processes", "largest_difference_between_two_processes_scores_in_units_of_the_last_place"), "0")
        for kind in ("means_uniform_in_minus_3_to_0", "means_in_cancelling_pairs"):
            self.assertEqual(one_value(lines, "winner-determinism", kind, "inputs_on_which_two_processes_disagreed_about_winner_model_id"), "2")
            self.assertEqual(one_value(lines, "winner-determinism", kind, "inputs_on_which_two_processes_disagreed_about_an_ipw_score"), "0")
            self.assertEqual(one_value(lines, "winner-determinism", kind, "hash_seeds_process_by_process"), ",".join(str(number) for number in range(1, 13)))
            answers = one_value(lines, "winner-determinism", kind, "its_strictly_highest_model_process_by_process").split(",")
            self.assertEqual((len(answers), set(answers)), (12, {"A", "B"}))
        code_again, lines_again, stderr_again = run_program(arguments)
        self.assertEqual(lines, lines_again)
        code_random, lines_random, stderr_random = run_program(arguments[:-2])
        self.assertEqual(code_random, 0, stderr_random)
        self.assertEqual(one_value(lines_random, "winner-determinism", "interpreter", "hash_seeds_of_the_child_processes"), "random")
        self.assertEqual(one_value(lines_random, "winner-determinism", "all processes", "processes"), "12")

    def test_lock_count_on_made_up_folders_given_as_the_real_ones(self):
        pipeline = make_fake_pipeline(os.path.join(self.folder, "locks"), stage3=FAKE_STAGE3.format(use_all_symbols=False))
        tw_dir, us_dir = os.path.join(self.folder, "tw"), os.path.join(self.folder, "us")
        for name in ("1101_2020.json", "1101_2021.json", "2202_2020.json", "3303_2019.json", "9909_2020.json", "notes.txt"):
            write_file(os.path.join(tw_dir, name), "")
        for name in ("TRN_monthly_adj.json", "TRN_splits.json", "QQQ_monthly_adj.json", "PPP_splits.json", "readme"):
            write_file(os.path.join(us_dir, name), "")
        entity_master = os.path.join(self.folder, "entity_master.tsv")
        rows = probes.simulated_entity_master()
        columns = ["entity_id", "jurisdiction_exchange", "primary_symbol", "all_symbols", "symbol_count", "side"]
        write_file(entity_master, "\n".join(["\t".join(columns)] + ["\t".join(row[column] for column in columns) for row in rows]) + "\n")
        code, lines, stderr = run_program(["lock-count", "--pipeline-dir", pipeline, "--tw-dir", tw_dir, "--us-dir", us_dir, "--entity-master", entity_master])
        self.assertEqual(code, 0, stderr)
        self.assertEqual([line for line in lines if line[1] == "probe_failed"], [], stderr)
        real = "real folders, file names only"
        self.assertEqual(one_value(lines, "lock-count", real, "rows_of_the_entity_master"), "4")
        self.assertEqual([one_value(lines, "lock-count", real, "function_returns_%s" % key) for key in probes.LOCK_COUNT_KEYS], ["4", "2", "1", "3"])
        self.assertEqual(one_value(lines, "lock-count", "TW folder", "entries"), "6")
        self.assertEqual(one_value(lines, "lock-count", "TW folder", "entries_not_of_the_form_<symbol>_<year>.json"), "1")
        self.assertEqual(one_value(lines, "lock-count", "US folder", "entries_of_neither_form_<symbol>_monthly_adj.json_nor_<symbol>_splits.json"), "1")
        tw = "TW, names of the form <symbol>_<year>.json"
        self.assertEqual(one_value(lines, "lock-count", tw, "distinct_symbols_on_disk"), "4")
        self.assertEqual([one_value(lines, "lock-count", tw, "distinct_symbols_that_belong_to_%s_matching_primary_symbol_only" % name) for name in ("training_side_rows_only", "test_side_rows_only", "rows_of_both_sides", "no_row")], ["1", "1", "0", "2"])
        self.assertEqual([one_value(lines, "lock-count", tw, "distinct_symbols_that_belong_to_%s_matching_primary_symbol_and_all_symbols" % name) for name in ("training_side_rows_only", "test_side_rows_only", "rows_of_both_sides", "no_row")], ["1", "2", "0", "1"])
        us_monthly = "US, names of the form <symbol>_monthly_adj.json"
        self.assertEqual([one_value(lines, "lock-count", us_monthly, "distinct_symbols_that_belong_to_%s_matching_primary_symbol_and_all_symbols" % name) for name in ("training_side_rows_only", "test_side_rows_only", "rows_of_both_sides", "no_row")], ["1", "1", "0", "0"])
        us_splits = "US, names of the form <symbol>_splits.json"
        self.assertEqual([one_value(lines, "lock-count", us_splits, "distinct_symbols_that_belong_to_%s_matching_primary_symbol_only" % name) for name in ("training_side_rows_only", "test_side_rows_only", "rows_of_both_sides", "no_row")], ["1", "1", "0", "0"])
        output_text = "\n".join("\t".join(line) for line in lines if line[0] == "lock-count")
        for symbol in ("2202", "3303", "PPP", "QQQ", "SIM_TW_TEST", "SIM_US_TEST"):
            self.assertNotIn(symbol, output_text, "no symbol and no identifier of a test-side company may be printed")

    def test_a_failing_probe_is_reported_without_its_message_and_the_next_probe_runs(self):
        failing_stage3 = "def count_locked_test_files_on_disk(tw_fms_dir, av_us_dir, entity_master_rows):\n    raise RuntimeError('SECRETSYMBOL')\n"
        pipeline = make_fake_pipeline(os.path.join(self.folder, "failing"), scoring=FAKE_SCORING.format(wrong_tie_order=False, accept_unequal_sets=False, float_bh=False), stage3=failing_stage3)
        code, lines, stderr = run_program(["all", "--pipeline-dir", pipeline, "--random-cases", "8", "--processes", "1", "--flip-tries", "2", "--flip-processes", "2", "--tests", "9"])
        self.assertEqual(code, 0, stderr)
        self.assertEqual([line for line in lines if line[1] == "probe_failed"], [("lock-count", "probe_failed", "error_type", "RuntimeError")])
        self.assertNotIn("SECRETSYMBOL", stderr)
        self.assertIn("probe_failed_at\tlock-count", stderr)
        self.assertEqual(len([line for line in stderr.split("\n") if line.startswith("seconds\t")]), 6)

    def test_wrong_arguments_end_with_exit_code_2(self):
        pipeline = make_fake_pipeline(os.path.join(self.folder, "arguments"), scoring="")
        for bad in (["--random-cases", "20001"], ["--processes", "65"], ["--flip-tries", "2001"], ["--tests", "0"], ["--hash-seeds", "other"]):
            code, lines, stderr = run_program(["bh-exact", "--pipeline-dir", pipeline, *bad])
            self.assertEqual(code, 2, bad)
        code, lines, stderr = run_program(["bh-exact", "--pipeline-dir", os.path.join(self.folder, "no such folder")])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main(verbosity=1)
