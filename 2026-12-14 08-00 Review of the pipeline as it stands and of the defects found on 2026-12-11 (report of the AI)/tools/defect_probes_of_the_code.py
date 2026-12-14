"""Six probes of the code of ONE version of the data pipeline, for the defects that the report of 2026-12-11 named in the pipeline's programs.

Written by a helper agent (`program-writer`, Claude Fable 5.2) on 2026-12-14 from brief 1 of the review folder this file stands in.

Use
  python -I -B defect_probes_of_the_code.py PROBE --pipeline-dir DIR [options]
  PROBE is one of: winner-company-sets, winner-reference-agreement, winner-determinism, bh-exact, run-record, lock-count, all.

One run looks at one pipeline folder (the folder that holds `core/` and `stages/`). To compare two versions, run the program once on each and compare the two outputs. The program imports `core.scoring`, `core.run_record` and `stages.stage3_lock_and_fetch` from `--pipeline-dir` (it puts that folder first on `sys.path` and switches the writing of bytecode off, so no `__pycache__` folder appears there). It runs no command of the pipeline. It writes nothing outside temporary directories that it creates and removes itself.

Output
  Every line of standard output has four tab-separated cells: `probe`, `case`, `quantity`, `value`. A line whose numbers come from made-up inputs has the word SIMULATED in its case cell. When a function that a probe needs does not exist in that version, the line `<probe> function_present <name> no` is printed and the probe goes on with the parts that do not need it (`yes` when it exists). When a probe fails as a whole, the line `<probe> probe_failed error_type <type>` is printed and the next probe runs; the place of the failure goes to standard error. The lines that begin with `run` say which folder, seed, options and Python the output belongs to. Standard error also gets one line per probe with the seconds it took.

All made-up inputs are drawn from `random.Random` seeded from `--seed` (default 20261214) and the name of the probe part, so one part does not change when another part's options change. Nothing in the probes' own logic depends on the order of a set or on hash randomisation: every set is sorted before it is walked through.

The probes

1 winner-company-sets: `core.scoring.select_winner_cheapest_within_50pct_bound(candidate_records, draw_prob_by_company)` on candidates that were scored on different sets of companies.
  (a) Two fixed SIMULATED cases, copied from `built_in_company_set_cases` of the main conversation's program of 2026-12-11 (`side_calculations_of_the_report.py`): whether an exception was raised, its type and message, the winner, the model with the strictly highest score.
  (b) `--random-cases` (default 2000, at most 20000) SIMULATED cases with 2 or 3 candidates and exactly two different company sets among them, of four kinds in turn: `proper_subset` (one set inside the other), `partial_overlap_at_least_2_shared` (at least 2 shared companies, and each set has a company of its own), `exactly_1_shared`, `no_shared`. Each set has 3 to 12 companies; with 3 candidates the third is scored on one of the two sets; means uniform in [-3, 0); draw probability 0.1 for every company. Per kind: cases, refused (an exception was raised), accepted (a result was returned), and the refusals by type of exception.
  (c) 500 SIMULATED cases (2 or 3 candidates, 3 to 40 companies, draw probabilities from 0.02, 0.05, 0.1, 0.2, 0.5) in which all candidates have the same set of companies but each dictionary lists them in its own order: how many were accepted, and in how many the result (winner, strictly highest, every `ipw_score` as `float.hex()`) is the same as for the same case with every dictionary in sorted order.

2 winner-reference-agreement: the same function against `reference_winner`, an independent statement of the rule in exact arithmetic (`fractions.Fraction`), written from the specification in the brief and not from the pipeline's code:
  all candidates have the same n >= 2 companies; w_i = 1 / p_i, W = sum of w_i, Score(c) = sum of w_i * s_ci / W; `best` = the highest Score, among exactly equal Scores the lowest cost_rank, then the fewest n_families, then the model_id that sorts first; for every other candidate d_i = s_ci - s_best,i, d = sum of w_i * d_i / W, V = (n / (n - 1)) * sum of (w_i / W)^2 * (d_i - d)^2, and the candidate is inside the band when d^2 <= z^2 * V with z = Fraction(0.6744897501960817); `best` is inside; `winner` = among those inside the lowest cost_rank, then the fewest n_families, then the highest Score, then the model_id that sorts first.
  `--random-cases` (default 3000) SIMULATED cases: 2 to 5 candidates, 2 to 40 companies, draw probabilities from 0.02, 0.05, 0.1, 0.2, 0.5, cost_rank and n_families from 1, 2, 3, model_id distinct texts of three small letters in random order, every dictionary of a case in the same company order. Cases with an even number have means that are multiples of 1/64 in [-3, 0], the others arbitrary floats in [-3, 0). In the cases whose number leaves 0 or 1 when divided by 5 (40%) the means of one candidate are copied to another one, and in every second block of ten cases these two also get the same cost_rank (half of the 40%).
  The reference is run twice, and the counts are printed for both: once reading each draw probability as the exact value of its double (what the brief specifies: `Fraction(0.1)` is not 1/10), once reading it as the decimal fraction it was drawn as (1/50, 1/20, 1/10, 1/5, 1/2; then 1 / p_i is exactly the weight that the pipeline's `1.0 / float(p)` gives). The two differ only when two different candidates have Scores that are equal under one reading and not under the other.
  Printed per reading: cases; cases in which the pipeline's function raised (these are counted in no other line); cases with an exact tie of the highest Score by the reference; cases in which `diagnostic_strictly_highest_model_id` differs from `best`, in which `winner_model_id` differs from `winner`, in which the set of candidates inside the band differs; the same three among the cases with an exact tie of the highest Score, among the cases with means on the grid of 1/64 and among the cases with arbitrary float means. For the first 5 differing cases: both answers and the candidates as (cost_rank, n_families, model_id).

3 winner-determinism: does the function's result depend on the interpreter process (a fresh interpreter has its own hash seed, so a Python `set` of texts is walked through in another order)?
  (a) One SIMULATED input (300 companies `c000` to `c299`, draw probabilities from the five values, 3 candidates with arbitrary float means in [-3, 0)) is given to `--processes` (default 20, at most 64) fresh interpreters (`sys.executable -I -B`, this file in its mode `worker-winner`). Per process: each candidate's `ipw_score` as `float.hex()`, winner, strictly highest. Then: processes, distinct outputs, and the largest difference between two processes' scores of the same candidate in units of the last place (the number of doubles between the two values).
  (b) A search for an input on which processes disagree: `--flip-tries` (default 200, at most 2000) SIMULATED inputs, each given to `--flip-processes` (default 8) fresh interpreters (each interpreter gets all inputs, so the number of interpreter starts is `--flip-processes`). Each input has two candidates A and B with the same cost_rank and n_families, draw probability 0.1 for every company, and B's means are A's means on other companies (the same multiset), so the exact Scores are equal. Company names differ from input to input. The first half of the inputs has means uniform in [-3, 0) on 8 to 60 companies; the second half has means in pairs +x, -x with x = u * 2^e, u uniform in [1, 2), e a whole number from -40 to 80 (4 to 30 pairs): numbers of such different sizes are far outside the range [-3, 0] used elsewhere, and are there because the built-in `sum` of this Python adds floats with a correction term that makes the order of the terms matter only for such inputs (the line `python_builtin_sum_of_1e16_1_-1e16` shows whether this Python's `sum` has that correction: 1.0 with it, 0.0 without). Per half: inputs tried, inputs on which any process raised, inputs on which two processes disagreed about an `ipw_score`, about `diagnostic_strictly_highest_model_id`, about `winner_model_id`; for the first input with a disagreement about the strictly highest model, its number (counted from 0 over all inputs of the search, so the second half begins at half of `--flip-tries`) and the answers process by process.
  `--hash-seeds random` (default; children run with `-I -B` and the hash seed the operating system gives them, so a repeated run can give other counts) or `--hash-seeds fixed` (children run with `-P -s -B` and an environment that holds nothing but `PYTHONHASHSEED` = 1, 2, 3, ...; this is `-I` without ignoring that one variable, and makes the run repeatable).

4 bh-exact: `core.scoring.evaluate_bh_fdr_exact(exceedance_counts_by_test, n_placebo_copies, fdr_level_text="0.10", dependence_mode="bh")`; a placebo p-value is (b + 1) / (N + 1).
  (b) Independent of the pipeline: for every m of `--tests` (default 144,800,1440,2880,16,9,14,37) and D = 10 * m, the ranks k = 1 ... m for which the Python expression `k / D <= k * 0.10 / m` is False although both sides are the same number exactly; per m and in total, and whether rank 1 is among them.
  (c) Exact ties through the function: for m and k a family of m tests with N = 10 * m - 1 copies in which k tests have b = k - 1 and the others b = N; the k-th smallest p-value then equals the threshold of rank k exactly and the step must reject exactly k tests. Every rank k for m up to 500; for larger m every rank that came out False in (b) and every 20th rank. Printed: pairs (m, k) tested, pairs in which `n_rejected` differs from k, pairs in which the call raised.
  (d) `reference_step_up`, an independent exact reference written from the definition (sort the p-values; the largest k with p_(k) <= k * q / (m * c), c = 1 for `bh` and c = 1 + 1/2 + ... + 1/m for `by`; reject the k smallest), against the function on `--random-cases` (default 2000) SIMULATED families of each of two kinds, in both modes: `b_uniform` (m from 1 to 60, N from 1 to 400, every b uniform in 0 ... N; this is the kind the brief specifies) and `some_b_small` (the same, but each test has with probability 0.3 a b uniform in 0 ... floor(N / 50), so that more families have rejections; an addition of the helper). Printed per kind and mode: families, families in which the reference rejects at least one test, families in which the set of rejected tests differs, families in which the call raised.
  (e) `statsmodels.stats.multitest.multipletests` (`fdr_bh`, `fdr_by`, alpha 0.10, p-values as doubles) on the same families, without the families in which a p-value equals the threshold of its rank exactly (decided in exact arithmetic): families compared, families in which statsmodels' rejected set differs from the function's, and from the reference's.
  (f) Text search in every `.py` file under `--pipeline-dir`: lines outside the function `evaluate_bh_fdr_exact` that hold `fdr`, `benjamini` or `bh_` (any case) together with a comparison operator (<=, >=, ==, !=, <, >; `->`, `<<` and `>>` do not count). File, line number and the line cut to 160 characters, at most 500 lines, and the count.

5 run-record: `core.run_record.build_run_record_dict`, `write_run_record` and, where present, `current_git_working_tree_dirty`, in small git repositories that the probe creates in a temporary directory (tracked files `unrelated.txt` and `pipeline/module_a.py`, one commit with a fixed date; the probe's own git commands run with `-c user.name=probe -c user.email=probe@example.invalid` and without the user's and the system's git configuration).
  (a) Fields of a record built in the clean repository: `schema_version`, and for `git_commit`, `git_working_tree_dirty`, `python_isolated`, `python_dont_write_bytecode` whether the key is present and its value.
  (b) Four states, each built from the clean state: clean; `unrelated.txt` changed; `pipeline/module_a.py` changed; a new untracked file `pipeline/module_b.py`. Per state: the record's `git_working_tree_dirty` (or `key_absent`), whether the record's `git_commit` equals the HEAD of the temporary repository, and what `current_git_working_tree_dirty` returns.
  (c) Two calls of `write_run_record` to the same path with different content: files in the record's folder and below it afterwards, and whether the content of the first call can still be found in any of them.

6 lock-count: `stages.stage3_lock_and_fetch.count_locked_test_files_on_disk(tw_fms_dir, av_us_dir, entity_master_rows)`.
  (a) Whether the function is present, and the number of lines of the module's source that hold the literal text `"locked_test_companies_touched": 0`.
  (b) SIMULATED: an entity master of 4 rows (per jurisdiction TW and US one training-side company and one test-side company whose `primary_symbol` is P and whose `all_symbols` is `P,Q`) and temporary folders with empty files named `<symbol>_<year>.json` (TW) and `<symbol>_monthly_adj.json` (US). Seven cases: files of the training-side companies only; and that plus one more file: of P (TW), of P (US), of Q only (TW), of Q only (US), of a symbol in no row (TW), of a symbol in no row (US). The four counts the function returns, per case.
  (c) With `--tw-dir`, `--us-dir` and `--entity-master`: the four counts for the real folders and, counted by this program, the distinct symbols on disk per jurisdiction (and for the United States per file name ending, `_monthly_adj.json` and `_splits.json`) that belong to training-side rows only, to test-side rows only (side other than `train_company`), to rows of both sides, to no row; once matching `primary_symbol` only and once matching every symbol of `all_symbols` (split at commas) as well. Only file NAMES are read; no file in those folders is opened. Counts only: no symbol and no identifier is printed, and an error message of this part is never printed (only its type).

Bounds on memory: at most 20000 random cases per part, generated and dropped one at a time; at most 60 tests per random family and 5000 per tie family; at most 2000 inputs of at most 300 companies for the worker processes; source files of at most 5,000,000 bytes and at most 5000 of them; an entity master of at most 200,000,000 bytes and 500,000 rows; at most 1,000,000 file names per folder.

The functions under "pure functions" take values and return values. Importing the pipeline, reading files, starting processes, temporary directories, the clock and printing happen in the functions under "input and output" and in `main`.
"""

import argparse
import ast
import csv
import hashlib
import importlib
import inspect
import json
import os
import random
import re
import struct
import subprocess
import sys
import tempfile
import time
import traceback
from collections import Counter
from fractions import Fraction

PROBES = ("winner-company-sets", "winner-reference-agreement", "winner-determinism", "bh-exact", "run-record", "lock-count")
WORKER_MODE = "worker-winner"
WINNER_FUNCTION = "select_winner_cheapest_within_50pct_bound"
BH_FUNCTION = "evaluate_bh_fdr_exact"
LOCK_COUNT_FUNCTION = "count_locked_test_files_on_disk"
DEFAULT_SEED = 20261214
MAX_RANDOM_CASES = 20_000
DEFAULT_RANDOM_CASES = {"winner-company-sets": 2000, "winner-reference-agreement": 3000, "bh-exact": 2000}
SAME_SET_CASES = 500
DEFAULT_PROCESSES = 20
MAX_PROCESSES = 64
DEFAULT_FLIP_TRIES = 200
MAX_FLIP_TRIES = 2000
DEFAULT_FLIP_PROCESSES = 8
DEFAULT_TESTS = "144,800,1440,2880,16,9,14,37"
MAX_TESTS_VALUE = 5000
MAX_TESTS_ITEMS = 20
FULL_RANKS_UP_TO = 500
EVERY_NTH_RANK = 20
MAX_SOURCE_BYTES = 5_000_000
MAX_SOURCE_FILES = 5000
MAX_SEARCH_LINES_PRINTED = 500
SEARCH_LINE_CUT = 160
MAX_ENTITY_MASTER_BYTES = 200_000_000
MAX_ENTITY_MASTER_ROWS = 500_000
MAX_FILE_NAMES = 1_000_000
MAX_RECORD_FILES = 1000
MAX_RECORD_FILE_BYTES = 1_000_000
WORKER_TIMEOUT_SECONDS = 300
GIT_TIMEOUT_SECONDS = 30
Z_REFERENCE = Fraction(0.6744897501960817)
DRAW_PROBABILITY_CHOICES = ((0.02, Fraction(1, 50)), (0.05, Fraction(1, 20)), (0.1, Fraction(1, 10)), (0.2, Fraction(1, 5)), (0.5, Fraction(1, 2)))
UNEQUAL_SET_KINDS = ("proper_subset", "partial_overlap_at_least_2_shared", "exactly_1_shared", "no_shared")
TRAINING_SIDE = "train_company"
HARD_CODED_ZERO_TEXT = '"locked_test_companies_touched": 0'
LOCK_COUNT_KEYS = ("tw_companies_on_disk", "us_companies_on_disk", "locked_test_companies_touched", "unknown_symbols_on_disk")
RECORD_KEYS_TO_REPORT = ("git_commit", "git_working_tree_dirty", "python_isolated", "python_dont_write_bytecode")

# SIMULATED numbers, copied from `built_in_company_set_cases` of `side_calculations_of_the_report.py` (main conversation, 2026-12-11).
BUILT_IN_COMPANY_SET_CASES = (
    {"label": "one shared company (c); B has three easy companies of its own", "draw_probability": 0.1, "candidates": (
        {"model_id": "A_dear", "cost_rank": 2, "company_means": {"a": -1.0, "b": -1.1, "c": -0.9}},
        {"model_id": "B_cheap", "cost_rank": 1, "company_means": {"c": -3.0, "d": -0.2, "e": -0.3, "f": -0.1}})},
    {"label": "two shared companies (c, d), on which B is worse; B has four easy companies of its own", "draw_probability": 0.1, "candidates": (
        {"model_id": "A_dear", "cost_rank": 2, "company_means": {"a": -1.0, "b": -1.1, "c": -0.9, "d": -1.0}},
        {"model_id": "B_cheap", "cost_rank": 1, "company_means": {"c": -1.5, "d": -1.7, "e": -0.1, "f": -0.1, "g": -0.1, "h": -0.1}})},
)


# ====================================================================
# pure functions
# ====================================================================

# ---------- output lines ----------

def clean_cell(value):
    """A value as the text of one cell: tabs, carriage returns and line feeds become spaces, so that a line always has four cells."""
    return str(value).replace("\t", " ").replace("\r", " ").replace("\n", " ")


def format_output_line(probe, case, quantity, value):
    """One output line (without line end): the four cells joined by tabs."""
    return "\t".join(clean_cell(cell) for cell in (probe, case, quantity, value))


def parse_output_line(line):
    """The four cells (probe, case, quantity, value) of one output line as a tuple. The line may end with a line feed. Raises ValueError when the line does not have exactly four tab-separated cells."""
    cells = line.rstrip("\n").rstrip("\r").split("\t")
    if len(cells) != 4:
        raise ValueError("an output line has 4 tab-separated cells, this one has %d" % len(cells))
    return tuple(cells)


def yes_no(flag):
    return "yes" if flag else "no"


def seeded_generator(seed, part_name):
    """A `random.Random` whose stream depends on the seed and on the name of the probe part only."""
    return random.Random("%d|%s" % (seed, part_name))


def parse_tests_list(text):
    """The whole numbers of a comma-separated text, each from 1 to MAX_TESTS_VALUE, at most MAX_TESTS_ITEMS of them. Raises ValueError otherwise."""
    values = [int(part) for part in text.split(",") if part.strip() != ""]
    if not values or len(values) > MAX_TESTS_ITEMS or any(value < 1 or value > MAX_TESTS_VALUE for value in values):
        raise ValueError("--tests needs 1 to %d whole numbers from 1 to %d" % (MAX_TESTS_ITEMS, MAX_TESTS_VALUE))
    return values


# ---------- calling the winner function ----------

def call_winner_function(select_winner, candidates, draw_probability):
    """Calls the pipeline's winner function and returns a plain dictionary: `raised`, `error_type`, `error_message`, `winner`, `strictly_highest`, `scores_hex` (model_id -> ipw_score as float.hex()), `inside` (sorted model_ids inside the band). Only an `Exception` counts as raised."""
    try:
        result = select_winner(candidates, draw_probability)
    except Exception as error:
        return {"raised": True, "error_type": type(error).__name__, "error_message": str(error), "winner": "", "strictly_highest": "", "scores_hex": {}, "inside": []}
    ladder = result.get("ladder_table", [])
    return {
        "raised": False, "error_type": "", "error_message": "",
        "winner": str(result["winner_model_id"]),
        "strictly_highest": str(result["diagnostic_strictly_highest_model_id"]),
        "scores_hex": {str(row["model_id"]): float(row["ipw_score"]).hex() for row in ladder},
        "inside": sorted(str(row["model_id"]) for row in ladder if row["inside_50pct_tie_band"]),
    }


def result_signature(call_result):
    """What two calls must share to count as the same result: raised, type of error, winner, strictly highest, every score in hex."""
    return (call_result["raised"], call_result["error_type"], call_result["winner"], call_result["strictly_highest"], tuple(sorted(call_result["scores_hex"].items())))


# ---------- probe 1: generators ----------

def classify_company_sets(company_sets):
    """The relation between the different company sets of a case: `all_the_same`, one of UNEQUAL_SET_KINDS when there are exactly two different sets, `more_than_two_different_sets` otherwise."""
    distinct = sorted({frozenset(one_set) for one_set in company_sets}, key=lambda one_set: (len(one_set), sorted(one_set)))
    if len(distinct) == 1:
        return "all_the_same"
    if len(distinct) > 2:
        return "more_than_two_different_sets"
    first, second = distinct
    shared = first & second
    if first < second or second < first:
        return "proper_subset"
    if len(shared) >= 2:
        return "partial_overlap_at_least_2_shared"
    if len(shared) == 1:
        return "exactly_1_shared"
    return "no_shared"


def two_company_sets_of_kind(generator, kind):
    """Two lists of company names (3 to 12 names each) that stand in the relation `kind` (one of UNEQUAL_SET_KINDS)."""
    if kind == "proper_subset":
        large = generator.randint(4, 12)
        shared = generator.randint(3, large - 1)
        own_first, own_second = large - shared, 0
    elif kind == "partial_overlap_at_least_2_shared":
        shared = generator.randint(2, 11)
        own_first, own_second = generator.randint(1, 12 - shared), generator.randint(1, 12 - shared)
    elif kind == "exactly_1_shared":
        shared, own_first, own_second = 1, generator.randint(2, 11), generator.randint(2, 11)
    elif kind == "no_shared":
        shared, own_first, own_second = 0, generator.randint(3, 12), generator.randint(3, 12)
    else:
        raise ValueError("unknown kind %r" % kind)
    names = ["k%02d" % index for index in range(shared + own_first + own_second)]
    generator.shuffle(names)
    return names[:shared + own_first], names[:shared] + names[shared + own_first:]


def random_unequal_sets_case(generator, kind):
    """SIMULATED. One case with 2 or 3 candidates whose company sets are of the relation `kind`. Returns {`kind`, `candidates`, `draw_probability`}; a candidate has `model_id`, `cost_rank`, `n_families`, `company_means` (means uniform in [-3, 0), companies in random order)."""
    first, second = two_company_sets_of_kind(generator, kind)
    assigned = [first, second]
    if generator.randint(2, 3) == 3:
        assigned.append(generator.choice((first, second)))
    generator.shuffle(assigned)
    candidates = []
    for index, companies in enumerate(assigned, start=1):
        order = list(companies)
        generator.shuffle(order)
        candidates.append({"model_id": "m%d" % index, "cost_rank": generator.randint(1, 3), "n_families": generator.randint(1, 3), "company_means": {name: generator.uniform(-3.0, 0.0) for name in order}})
    return {"kind": kind, "candidates": candidates, "draw_probability": {name: 0.1 for name in sorted(set(first) | set(second))}}


def with_sorted_dictionaries(candidates):
    """The same candidates with every `company_means` dictionary in sorted order of the company names."""
    return [dict(candidate, company_means={name: candidate["company_means"][name] for name in sorted(candidate["company_means"])}) for candidate in candidates]


def random_same_set_case(generator):
    """SIMULATED. One case in which 2 or 3 candidates have the same 3 to 40 companies but each dictionary lists them in its own order, and at least two of the orders differ. Returns {`candidates`, `draw_probability`}."""
    companies = ["c%03d" % index for index in range(generator.randint(3, 40))]
    draw_probability = {name: generator.choice(DRAW_PROBABILITY_CHOICES)[0] for name in companies}
    candidates = []
    first_order = None
    for index in range(1, generator.randint(2, 3) + 1):
        order = list(companies)
        generator.shuffle(order)
        if index == 1:
            first_order = list(order)
        elif index == 2:
            for _ in range(100):
                if order != first_order:
                    break
                generator.shuffle(order)
            if order == first_order:
                order.reverse()
        candidates.append({"model_id": "m%d" % index, "cost_rank": generator.randint(1, 3), "n_families": generator.randint(1, 3), "company_means": {name: generator.uniform(-3.0, 0.0) for name in order}})
    return {"candidates": candidates, "draw_probability": draw_probability}


# ---------- probe 2: the reference and its cases ----------

def reference_winner(candidate_records, draw_prob_by_company, z=Z_REFERENCE):
    """The winner rule in exact arithmetic, as the module docstring states it under probe 2. Numbers are converted with `Fraction(value)`, which is exact for a float.

    Returns {`best`, `winner`, `inside` (sorted model_ids inside the band), `scores` (model_id -> Fraction), `at_highest_score` (sorted model_ids whose Score equals the highest exactly)}. Raises ValueError when there is no candidate, when the candidates do not all have the same companies, or when there are fewer than 2 companies.
    """
    if not candidate_records:
        raise ValueError("no candidate")
    companies = sorted(candidate_records[0]["company_means"])
    if any(sorted(record["company_means"]) != companies for record in candidate_records):
        raise ValueError("the candidates do not all have the same companies")
    count = len(companies)
    if count < 2:
        raise ValueError("fewer than 2 companies")
    weights = [1 / Fraction(draw_prob_by_company[name]) for name in companies]
    weight_sum = sum(weights)
    rows = []
    for record in candidate_records:
        means = [Fraction(record["company_means"][name]) for name in companies]
        rows.append({"model_id": str(record["model_id"]), "cost_rank": Fraction(record["cost_rank"]), "n_families": int(record["n_families"]), "means": means, "score": sum(weight * mean for weight, mean in zip(weights, means)) / weight_sum})
    best = min(rows, key=lambda row: (-row["score"], row["cost_rank"], row["n_families"], row["model_id"]))
    inside = []
    for row in rows:
        if row is best:
            inside.append(row)
            continue
        differences = [mean - best_mean for mean, best_mean in zip(row["means"], best["means"])]
        mean_difference = sum(weight * difference for weight, difference in zip(weights, differences)) / weight_sum
        variance = Fraction(count, count - 1) * sum((weight / weight_sum) ** 2 * (difference - mean_difference) ** 2 for weight, difference in zip(weights, differences))
        if mean_difference ** 2 <= z ** 2 * variance:
            inside.append(row)
    winner = min(inside, key=lambda row: (row["cost_rank"], row["n_families"], -row["score"], row["model_id"]))
    return {
        "best": best["model_id"],
        "winner": winner["model_id"],
        "inside": sorted(row["model_id"] for row in inside),
        "scores": {row["model_id"]: row["score"] for row in rows},
        "at_highest_score": sorted(row["model_id"] for row in rows if row["score"] == best["score"]),
    }


def random_agreement_case(generator, index):
    """SIMULATED. Case number `index` of probe 2 (see the module docstring). Returns {`candidates`, `draw_probability` (floats), `draw_probability_as_decimal_fractions`, `means_kind` (`grid_of_1_64` or `arbitrary_floats`), `means_copied` (bool), `costs_made_equal` (bool)}."""
    companies = ["c%02d" % number for number in range(generator.randint(2, 40))]
    drawn = [generator.choice(DRAW_PROBABILITY_CHOICES) for _ in companies]
    on_grid = index % 2 == 0
    number_of_candidates = generator.randint(2, 5)
    model_ids = []
    while len(model_ids) < number_of_candidates:
        text = "".join(generator.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(3))
        if text not in model_ids:
            model_ids.append(text)
    candidates = []
    for model_id in model_ids:
        means = {name: (generator.randint(-192, 0) / 64.0 if on_grid else generator.uniform(-3.0, 0.0)) for name in companies}
        candidates.append({"model_id": model_id, "cost_rank": generator.choice((1, 2, 3)), "n_families": generator.choice((1, 2, 3)), "company_means": means})
    means_copied = index % 5 < 2
    costs_made_equal = means_copied and (index // 10) % 2 == 0
    if means_copied:
        source, target = generator.sample(range(len(candidates)), 2)
        candidates[target]["company_means"] = dict(candidates[source]["company_means"])
        if costs_made_equal:
            candidates[target]["cost_rank"] = candidates[source]["cost_rank"]
    return {
        "candidates": candidates,
        "draw_probability": {name: pair[0] for name, pair in zip(companies, drawn)},
        "draw_probability_as_decimal_fractions": {name: pair[1] for name, pair in zip(companies, drawn)},
        "means_kind": "grid_of_1_64" if on_grid else "arbitrary_floats",
        "means_copied": means_copied,
        "costs_made_equal": costs_made_equal,
    }


def differences_from_reference(call_result, reference_result):
    """Which of the three answers of the pipeline's function differ from the reference: a dictionary of booleans `strictly_highest`, `winner`, `inside`."""
    return {
        "strictly_highest": call_result["strictly_highest"] != reference_result["best"],
        "winner": call_result["winner"] != reference_result["winner"],
        "inside": list(call_result["inside"]) != list(reference_result["inside"]),
    }


def candidates_as_text(candidates):
    """The candidates of a case as `(cost_rank,n_families,model_id)` joined by `;`, in the order of the case."""
    return ";".join("(%s,%s,%s)" % (candidate["cost_rank"], candidate["n_families"], candidate["model_id"]) for candidate in candidates)


# ---------- probe 3: inputs and the comparison between processes ----------

def float_ordinal(value):
    """A whole number that grows by 1 from one double to the next larger one, so that the difference of two ordinals is the distance in units of the last place. -0.0 and 0.0 both give 0."""
    bits = struct.unpack("<q", struct.pack("<d", float(value)))[0]
    return bits if bits >= 0 else -(bits & 0x7FFFFFFFFFFFFFFF)


def determinism_input(generator):
    """SIMULATED. The one input of probe 3 (a): 300 companies, 3 candidates with arbitrary float means in [-3, 0)."""
    companies = ["c%03d" % index for index in range(300)]
    draw_probability = {name: generator.choice(DRAW_PROBABILITY_CHOICES)[0] for name in companies}
    candidates = [{"model_id": "model_%d" % index, "cost_rank": index, "n_families": 1, "company_means": {name: generator.uniform(-3.0, 0.0) for name in companies}} for index in (1, 2, 3)]
    return {"case": "determinism_input", "candidates": candidates, "draw_probability": draw_probability}


def flip_search_input(generator, index, kind):
    """SIMULATED. Input number `index` of probe 3 (b): candidates A and B whose means are the same multiset on other companies, equal draw probabilities, equal cost_rank and n_families. `kind` is `means_uniform_in_minus_3_to_0` or `means_in_cancelling_pairs_of_sizes_2^-40_to_2^80`."""
    if kind == "means_uniform_in_minus_3_to_0":
        values = [generator.uniform(-3.0, 0.0) for _ in range(generator.randint(8, 60))]
    elif kind == "means_in_cancelling_pairs_of_sizes_2^-40_to_2^80":
        values = []
        for _ in range(generator.randint(4, 30)):
            size = generator.uniform(1.0, 2.0) * 2.0 ** generator.randint(-40, 80)
            values.extend((size, -size))
    else:
        raise ValueError("unknown kind %r" % kind)
    companies = ["i%04d_c%03d" % (index, number) for number in range(len(values))]
    first_order = list(values)
    generator.shuffle(first_order)
    second_order = list(first_order)
    for _ in range(100):
        generator.shuffle(second_order)
        if second_order != first_order:
            break
    candidates = [
        {"model_id": "A", "cost_rank": 1, "n_families": 1, "company_means": dict(zip(companies, first_order))},
        {"model_id": "B", "cost_rank": 1, "n_families": 1, "company_means": dict(zip(companies, second_order))},
    ]
    return {"case": "%s|%04d" % (kind, index), "candidates": candidates, "draw_probability": {name: 0.1 for name in companies}}


def summary_across_processes(results_of_one_input):
    """What the results of ONE input in several processes show. `results_of_one_input` is a list (one item per process) of the dictionaries of `call_winner_function`.

    Returns {`processes`, `distinct_outputs`, `any_raised`, `distinct_strictly_highest`, `distinct_winner`, `largest_score_difference_in_units_of_the_last_place` (None when a process raised or the processes do not name the same models)}.
    """
    signatures = sorted({result_signature(result) for result in results_of_one_input})
    any_raised = any(result["raised"] for result in results_of_one_input)
    model_sets = sorted({tuple(sorted(result["scores_hex"])) for result in results_of_one_input})
    largest = None
    if not any_raised and len(model_sets) == 1:
        largest = 0
        for model_id in model_sets[0]:
            ordinals = [float_ordinal(float.fromhex(result["scores_hex"][model_id])) for result in results_of_one_input]
            largest = max(largest, max(ordinals) - min(ordinals))
    return {
        "processes": len(results_of_one_input),
        "distinct_outputs": len(signatures),
        "any_raised": any_raised,
        "distinct_strictly_highest": len({result["strictly_highest"] for result in results_of_one_input}),
        "distinct_winner": len({result["winner"] for result in results_of_one_input}),
        "largest_score_difference_in_units_of_the_last_place": largest,
    }


# ---------- probe 4: Benjamini-Hochberg ----------

def ranks_where_double_precision_misjudges_the_tie(tests):
    """The ranks k = 1 ... tests for which the Python expression `k / D <= k * 0.10 / tests` with D = 10 * tests is False. Both sides are the number k / (10 * tests) exactly, so the comparison should be True for every k."""
    denominator = 10 * tests
    return [rank for rank in range(1, tests + 1) if not (rank / denominator <= rank * 0.10 / tests)]


def ranks_to_test(tests, misjudged_ranks):
    """The ranks of probe 4 (c): every rank when tests <= FULL_RANKS_UP_TO, else the misjudged ranks and every EVERY_NTH_RANK-th rank; sorted, each once."""
    if tests <= FULL_RANKS_UP_TO:
        return list(range(1, tests + 1))
    return sorted(set(misjudged_ranks) | set(range(EVERY_NTH_RANK, tests + 1, EVERY_NTH_RANK)))


def exact_tie_family(tests, rank):
    """The family of probe 4 (c): returns (exceedance counts by test id, number of copies). `tests` tests with N = 10 * tests - 1 copies; the `rank` tests with the LAST ids have b = rank - 1, the others b = N."""
    copies = 10 * tests - 1
    return {"t%05d" % index: (rank - 1 if index >= tests - rank else copies) for index in range(tests)}, copies


def harmonic_number(tests):
    """1 + 1/2 + ... + 1/tests as an exact fraction."""
    return sum(Fraction(1, index) for index in range(1, tests + 1))


def reference_step_up(exceedance_counts_by_test, copies, level, mode):
    """The step-up procedure of Benjamini and Hochberg (`bh`) or Benjamini and Yekutieli (`by`) in exact arithmetic, from the definition.

    p_i = (b_i + 1) / (copies + 1). Sort the p-values; k = the largest rank with p_(k) <= k * level / (m * c), c = 1 for `bh` and the harmonic number of m for `by`; the tests with the k smallest p-values are rejected (that set is unambiguous: p_(k+1) is above the threshold of rank k + 1 and so above p_(k)). `level` is a Fraction.
    Returns {`rejected` (frozenset of test ids), `largest_passing_rank`, `a_p_value_equals_the_threshold_of_its_rank` (bool; with equal p-values every rank that one of them holds is looked at)}.
    """
    if mode not in ("bh", "by"):
        raise ValueError("mode must be bh or by")
    tests = len(exceedance_counts_by_test)
    if tests < 1:
        raise ValueError("no test")
    divisor = Fraction(1) if mode == "bh" else harmonic_number(tests)
    p_values = {test_id: Fraction(int(count) + 1, copies + 1) for test_id, count in exceedance_counts_by_test.items()}
    ordered = sorted(p_values.values())
    largest_passing_rank = 0
    a_tie = False
    for rank, p_value in enumerate(ordered, start=1):
        threshold = Fraction(rank, tests) * level / divisor
        if p_value <= threshold:
            largest_passing_rank = rank
        if p_value == threshold:
            a_tie = True
    cut = ordered[largest_passing_rank - 1] if largest_passing_rank else None
    rejected = frozenset(test_id for test_id, p_value in p_values.items() if cut is not None and p_value <= cut)
    return {"rejected": rejected, "largest_passing_rank": largest_passing_rank, "a_p_value_equals_the_threshold_of_its_rank": a_tie}


def random_family(generator, kind):
    """SIMULATED. One family of probe 4 (d): returns (exceedance counts by test id, number of copies). `kind` is `b_uniform` or `some_b_small`."""
    tests = generator.randint(1, 60)
    copies = generator.randint(1, 400)
    counts = {}
    for index in range(tests):
        if kind == "some_b_small" and generator.random() < 0.3:
            counts["t%02d" % index] = generator.randint(0, copies // 50)
        elif kind in ("b_uniform", "some_b_small"):
            counts["t%02d" % index] = generator.randint(0, copies)
        else:
            raise ValueError("unknown kind %r" % kind)
    return counts, copies


def comparison_operator_lines_about_fdr(source_text):
    """The lines of a Python source that hold `fdr`, `benjamini` or `bh_` (any case) together with a comparison operator and that lie outside every function named BH_FUNCTION. Returns a list of (line number, line). When the source cannot be parsed, no line is taken as lying inside the function."""
    excluded = set()
    try:
        tree = ast.parse(source_text)
    except (SyntaxError, ValueError):
        tree = None
    if tree is not None:
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == BH_FUNCTION:
                excluded.update(range(node.lineno, (node.end_lineno or node.lineno) + 1))
    word = re.compile(r"fdr|benjamini|bh_", re.IGNORECASE)
    operator = re.compile(r"<=|>=|==|!=|(?<![<\-])<(?![<])|(?<![>\-])>(?![>])")
    return [(number, line) for number, line in enumerate(source_text.split("\n"), start=1) if number not in excluded and word.search(line) and operator.search(line)]


# ---------- probe 6: symbols and sides ----------

def tw_symbol_of_file_name(name):
    """The symbol of a file name of the form `<symbol>_<year>.json` (year: four digits), or None."""
    match = re.fullmatch(r"(.+)_(\d{4})\.json", name)
    return match.group(1) if match else None


def us_symbol_of_file_name(name, ending):
    """The symbol of a file name of the form `<symbol><ending>`, or None."""
    return name[:-len(ending)] if name.endswith(ending) and len(name) > len(ending) else None


def symbols_by_side(entity_rows, jurisdiction, with_all_symbols):
    """Two sets of symbols of the rows of one jurisdiction: those of training-side rows and those of test-side rows (side other than TRAINING_SIDE). A row's symbols are its `primary_symbol` and, when `with_all_symbols`, every part of `all_symbols` split at commas; texts are stripped of spaces at both ends, empty ones dropped."""
    training, test = set(), set()
    for row in entity_rows:
        if row.get("jurisdiction_exchange") != jurisdiction:
            continue
        symbols = [str(row.get("primary_symbol", "")).strip()]
        if with_all_symbols:
            symbols.extend(part.strip() for part in str(row.get("all_symbols", "")).split(","))
        target = training if str(row.get("side", "")).strip() == TRAINING_SIDE else test
        target.update(symbol for symbol in symbols if symbol)
    return training, test


def counts_by_side_of_symbols(symbols_on_disk, training_symbols, test_symbols):
    """How many of the symbols on disk belong to training-side rows only, to test-side rows only, to rows of both sides, to no row."""
    counts = {"training_side_rows_only": 0, "test_side_rows_only": 0, "rows_of_both_sides": 0, "no_row": 0}
    for symbol in sorted(symbols_on_disk):
        in_training, in_test = symbol in training_symbols, symbol in test_symbols
        counts["rows_of_both_sides" if in_training and in_test else "training_side_rows_only" if in_training else "test_side_rows_only" if in_test else "no_row"] += 1
    return counts


def simulated_entity_master():
    """SIMULATED. The entity master of probe 6 (b): 4 rows."""
    return [
        {"entity_id": "SIM_TW_TRAIN", "jurisdiction_exchange": "TW", "primary_symbol": "1101", "all_symbols": "1101", "symbol_count": "1", "side": TRAINING_SIDE},
        {"entity_id": "SIM_TW_TEST", "jurisdiction_exchange": "TW", "primary_symbol": "2202", "all_symbols": "2202,3303", "symbol_count": "2", "side": "locked_test_company"},
        {"entity_id": "SIM_US_TRAIN", "jurisdiction_exchange": "US", "primary_symbol": "TRN", "all_symbols": "TRN", "symbol_count": "1", "side": TRAINING_SIDE},
        {"entity_id": "SIM_US_TEST", "jurisdiction_exchange": "US", "primary_symbol": "PPP", "all_symbols": "PPP,QQQ", "symbol_count": "2", "side": "locked_test_company"},
    ]


def simulated_lock_count_cases():
    """SIMULATED. The seven cases of probe 6 (b): (label, file names in the TW folder, file names in the US folder)."""
    tw_base = ["1101_2020.json", "1101_2021.json"]
    us_base = ["TRN_monthly_adj.json", "TRN_splits.json"]
    return [
        ("files of the training-side companies only", tw_base, us_base),
        ("plus a TW file of the test-side primary_symbol P", tw_base + ["2202_2020.json"], us_base),
        ("plus a US file of the test-side primary_symbol P", tw_base, us_base + ["PPP_monthly_adj.json"]),
        ("plus a TW file of the test-side company's second symbol Q only", tw_base + ["3303_2020.json"], us_base),
        ("plus a US file of the test-side company's second symbol Q only", tw_base, us_base + ["QQQ_monthly_adj.json"]),
        ("plus a TW file of a symbol that is in no row", tw_base + ["9909_2020.json"], us_base),
        ("plus a US file of a symbol that is in no row", tw_base, us_base + ["ZZZ_monthly_adj.json"]),
    ]


# ====================================================================
# input and output
# ====================================================================

def load_module(module_name):
    """Imports a module of the pipeline (the pipeline folder must be first on `sys.path`). Returns (module, "") or (None, type of the error)."""
    try:
        return importlib.import_module(module_name), ""
    except Exception as error:
        return None, type(error).__name__


def function_or_none(module, name):
    candidate = getattr(module, name, None) if module is not None else None
    return candidate if callable(candidate) else None


def presence_lines(module_name, module, import_error, function_name):
    """The lines that say whether a module could be imported and whether a function is present."""
    if module is None:
        yield ("module_import", module_name, "failed: %s" % import_error)
    yield ("function_present", function_name, yes_no(function_or_none(module, function_name) is not None))


def read_text_bounded(path, max_bytes):
    """The text of a file of at most `max_bytes` bytes (UTF-8, invalid bytes replaced). Raises ValueError for a larger file."""
    if os.path.getsize(path) > max_bytes:
        raise ValueError("file larger than %d bytes" % max_bytes)
    with open(path, "rb") as handle:
        return handle.read(max_bytes).decode("utf-8", errors="replace")


def sha256_of_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(65_536)
            if not chunk:
                return digest.hexdigest()
            digest.update(chunk)


# ---------- probe 1 ----------

def probe_winner_company_sets(scoring, import_error, seed, random_cases):
    yield from presence_lines("core.scoring", scoring, import_error, WINNER_FUNCTION)
    select_winner = function_or_none(scoring, WINNER_FUNCTION)
    if select_winner is None:
        return
    for case in BUILT_IN_COMPANY_SET_CASES:
        label = "SIMULATED built-in case: %s" % case["label"]
        candidates = [dict(candidate, company_means=dict(candidate["company_means"])) for candidate in case["candidates"]]
        union = sorted(set().union(*(candidate["company_means"] for candidate in candidates)))
        outcome = call_winner_function(select_winner, candidates, {name: case["draw_probability"] for name in union})
        yield (label, "raised", yes_no(outcome["raised"]))
        yield (label, "error_type", outcome["error_type"])
        yield (label, "error_message", outcome["error_message"][:300])
        yield (label, "winner_model_id", outcome["winner"])
        yield (label, "strictly_highest_model_id", outcome["strictly_highest"])

    generator = seeded_generator(seed, "winner-company-sets (b)")
    counts = Counter()
    error_types = Counter()
    for index in range(random_cases):
        kind = UNEQUAL_SET_KINDS[index % len(UNEQUAL_SET_KINDS)]
        case = random_unequal_sets_case(generator, kind)
        outcome = call_winner_function(select_winner, case["candidates"], case["draw_probability"])
        counts[(kind, "cases")] += 1
        counts[(kind, "refused" if outcome["raised"] else "accepted")] += 1
        if outcome["raised"]:
            error_types[(kind, outcome["error_type"])] += 1
    yield ("SIMULATED random cases with company sets that are not all the same", "cases", random_cases)
    for kind in UNEQUAL_SET_KINDS:
        label = "SIMULATED random cases of kind %s" % kind
        yield (label, "cases", counts[(kind, "cases")])
        yield (label, "refused_an_exception_was_raised", counts[(kind, "refused")])
        yield (label, "accepted_a_result_was_returned", counts[(kind, "accepted")])
        for (kind_of_count, error_type), number in sorted(error_types.items()):
            if kind_of_count == kind:
                yield (label, "refused_with_%s" % error_type, number)

    generator = seeded_generator(seed, "winner-company-sets (c)")
    accepted = same_as_sorted = sorted_accepted = 0
    for _ in range(SAME_SET_CASES):
        case = random_same_set_case(generator)
        shuffled_outcome = call_winner_function(select_winner, case["candidates"], case["draw_probability"])
        sorted_outcome = call_winner_function(select_winner, with_sorted_dictionaries(case["candidates"]), case["draw_probability"])
        accepted += not shuffled_outcome["raised"]
        sorted_accepted += not sorted_outcome["raised"]
        same_as_sorted += (not shuffled_outcome["raised"]) and (not sorted_outcome["raised"]) and result_signature(shuffled_outcome) == result_signature(sorted_outcome)
    label = "SIMULATED random cases with the same company set in different dictionary orders"
    yield (label, "cases", SAME_SET_CASES)
    yield (label, "accepted_a_result_was_returned", accepted)
    yield (label, "accepted_when_every_dictionary_is_in_sorted_order", sorted_accepted)
    yield (label, "result_identical_to_the_result_with_sorted_dictionaries", same_as_sorted)


# ---------- probe 2 ----------

def probe_winner_reference_agreement(scoring, import_error, seed, random_cases):
    yield from presence_lines("core.scoring", scoring, import_error, WINNER_FUNCTION)
    select_winner = function_or_none(scoring, WINNER_FUNCTION)
    if select_winner is None:
        return
    readings = (
        ("as_exact_value_of_the_double", "SIMULATED random cases; reference reads each draw probability as the exact value of its double"),
        ("as_decimal_fraction", "SIMULATED random cases; reference reads each draw probability as the decimal fraction it was drawn as"),
    )
    subsets = ("all", "exact_tie_of_highest_score", "means_on_grid_of_1_64", "means_arbitrary_floats")
    answers = ("strictly_highest", "winner", "inside")
    counts = Counter()
    examples = {reading: [] for reading, _ in readings}
    generator = seeded_generator(seed, "winner-reference-agreement")
    for index in range(random_cases):
        case = random_agreement_case(generator, index)
        outcome = call_winner_function(select_winner, case["candidates"], case["draw_probability"])
        for reading, _ in readings:
            probabilities = case["draw_probability"] if reading == "as_exact_value_of_the_double" else case["draw_probability_as_decimal_fractions"]
            reference = reference_winner(case["candidates"], probabilities)
            tie = len(reference["at_highest_score"]) >= 2
            counts[(reading, "cases")] += 1
            counts[(reading, "ties")] += tie
            if outcome["raised"]:
                counts[(reading, "raised")] += 1
                continue
            in_subsets = ["all", "means_on_grid_of_1_64" if case["means_kind"] == "grid_of_1_64" else "means_arbitrary_floats"] + (["exact_tie_of_highest_score"] if tie else [])
            differs = differences_from_reference(outcome, reference)
            for subset in in_subsets:
                counts[(reading, subset, "compared")] += 1
                for answer in answers:
                    counts[(reading, subset, answer)] += differs[answer]
            if any(differs.values()) and len(examples[reading]) < 5:
                examples[reading].append((index, case, outcome, reference, tie))
    wording = {"strictly_highest": "cases_in_which_diagnostic_strictly_highest_model_id_differs_from_the_reference_best", "winner": "cases_in_which_winner_model_id_differs_from_the_reference_winner", "inside": "cases_in_which_the_set_inside_the_band_differs_from_the_reference"}
    subset_wording = {"all": "", "exact_tie_of_highest_score": "_among_cases_with_an_exact_tie_of_the_highest_score", "means_on_grid_of_1_64": "_among_cases_with_means_on_the_grid_of_1_64", "means_arbitrary_floats": "_among_cases_with_arbitrary_float_means"}
    for reading, label in readings:
        yield (label, "cases", counts[(reading, "cases")])
        yield (label, "cases_in_which_the_pipeline_function_raised", counts[(reading, "raised")])
        yield (label, "cases_with_an_exact_tie_of_the_highest_score_by_the_reference", counts[(reading, "ties")])
        for subset in subsets:
            if subset != "all":
                yield (label, "cases_compared" + subset_wording[subset], counts[(reading, subset, "compared")])
            for answer in answers:
                yield (label, wording[answer] + subset_wording[subset], counts[(reading, subset, answer)])
        for index, case, outcome, reference, tie in examples[reading]:
            example_label = "SIMULATED differing case %d; reference reads each draw probability %s" % (index, reading)
            yield (example_label, "candidates_as_cost_rank_n_families_model_id", candidates_as_text(case["candidates"]))
            yield (example_label, "means_kind", case["means_kind"])
            yield (example_label, "reference_candidates_at_the_highest_score", ",".join(reference["at_highest_score"]))
            yield (example_label, "reference_best", reference["best"])
            yield (example_label, "pipeline_diagnostic_strictly_highest_model_id", outcome["strictly_highest"])
            yield (example_label, "reference_winner", reference["winner"])
            yield (example_label, "pipeline_winner_model_id", outcome["winner"])
            yield (example_label, "reference_inside_the_band", ",".join(reference["inside"]))
            yield (example_label, "pipeline_inside_the_band", ",".join(outcome["inside"]))


# ---------- probe 3 ----------

def run_worker_winner(pipeline_dir, in_stream, out_stream):
    """The mode `worker-winner`: reads one JSON object per line ({`case`, `candidates`, `draw_probability`}) from `in_stream`, calls the pipeline's winner function on each and writes one JSON object per line to `out_stream`. One line is held at a time."""
    sys.path.insert(0, pipeline_dir)
    scoring, import_error = load_module("core.scoring")
    select_winner = function_or_none(scoring, WINNER_FUNCTION)
    for line in in_stream:
        if not line.strip():
            continue
        case = json.loads(line)
        if select_winner is None:
            outcome = {"raised": True, "error_type": "function_absent", "error_message": import_error, "winner": "", "strictly_highest": "", "scores_hex": {}, "inside": []}
        else:
            outcome = call_winner_function(select_winner, case["candidates"], case["draw_probability"])
        outcome["case"] = case["case"]
        outcome["error_message"] = outcome["error_message"][:300]
        out_stream.write(json.dumps(outcome, sort_keys=True) + "\n")
    return 0


def results_from_fresh_interpreters(cases, pipeline_dir, processes, hash_seeds):
    """Gives the same `cases` (a list of at most MAX_FLIP_TRIES inputs) to `processes` fresh interpreters, one after the other, and returns (list per process of the list of result dictionaries in the order of the cases, list per process of the hash seed as text). The cases go through a temporary file that is the child's standard input; a child's output is at most a few hundred bytes per case."""
    all_results = []
    seeds = []
    with tempfile.TemporaryDirectory(prefix="defect_probes_worker_") as folder:
        cases_path = os.path.join(folder, "cases.jsonl")
        with open(cases_path, "w", encoding="utf-8") as handle:
            for case in cases:
                handle.write(json.dumps(case) + "\n")
        for number in range(1, processes + 1):
            if hash_seeds == "fixed":
                command = [sys.executable, "-P", "-s", "-B", os.path.abspath(__file__), WORKER_MODE, "--pipeline-dir", pipeline_dir]
                environment = {"PYTHONHASHSEED": str(number)}
                seeds.append(str(number))
            else:
                command = [sys.executable, "-I", "-B", os.path.abspath(__file__), WORKER_MODE, "--pipeline-dir", pipeline_dir]
                environment = None
                seeds.append("random")
            with open(cases_path, "rb") as cases_handle:
                completed = subprocess.run(command, stdin=cases_handle, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=environment, cwd=folder, timeout=WORKER_TIMEOUT_SECONDS)
            if completed.returncode != 0:
                raise RuntimeError("a worker process ended with exit code %d: %s" % (completed.returncode, completed.stderr.decode("utf-8", errors="replace")[-500:]))
            results = [json.loads(line) for line in completed.stdout.decode("utf-8").split("\n") if line.strip()]
            if [result["case"] for result in results] != [case["case"] for case in cases]:
                raise RuntimeError("a worker process did not answer every case in order")
            all_results.append(results)
    return all_results, seeds


def probe_winner_determinism(scoring, import_error, pipeline_dir, seed, processes, flip_tries, flip_processes, hash_seeds):
    yield from presence_lines("core.scoring", scoring, import_error, WINNER_FUNCTION)
    yield ("interpreter", "python_version", sys.version.split()[0])
    yield ("interpreter", "python_builtin_sum_of_1e16_1_-1e16", repr(sum([1e16, 1.0, -1e16])))
    yield ("interpreter", "hash_seeds_of_the_child_processes", hash_seeds)
    if function_or_none(scoring, WINNER_FUNCTION) is None:
        return

    the_input = determinism_input(seeded_generator(seed, "winner-determinism (a)"))
    per_process, seeds = results_from_fresh_interpreters([the_input], pipeline_dir, processes, hash_seeds)
    one_input_results = [results[0] for results in per_process]
    for number, (result, hash_seed) in enumerate(zip(one_input_results, seeds), start=1):
        label = "SIMULATED one input of 300 companies and 3 candidates; process %02d (hash seed %s)" % (number, hash_seed)
        if result["raised"]:
            yield (label, "raised", result["error_type"])
            continue
        for model_id in sorted(result["scores_hex"]):
            yield (label, "ipw_score_hex_of_%s" % model_id, result["scores_hex"][model_id])
        yield (label, "winner_model_id", result["winner"])
        yield (label, "strictly_highest_model_id", result["strictly_highest"])
    summary = summary_across_processes(one_input_results)
    label = "SIMULATED one input of 300 companies and 3 candidates; all processes"
    yield (label, "processes", summary["processes"])
    yield (label, "distinct_outputs", summary["distinct_outputs"])
    largest = summary["largest_score_difference_in_units_of_the_last_place"]
    yield (label, "largest_difference_between_two_processes_scores_in_units_of_the_last_place", "not_computed" if largest is None else largest)

    kinds = ("means_uniform_in_minus_3_to_0", "means_in_cancelling_pairs_of_sizes_2^-40_to_2^80")
    first_half = (flip_tries + 1) // 2
    generator = seeded_generator(seed, "winner-determinism (b)")
    cases = [flip_search_input(generator, index, kinds[0] if index < first_half else kinds[1]) for index in range(flip_tries)]
    per_process, seeds = results_from_fresh_interpreters(cases, pipeline_dir, flip_processes, hash_seeds)
    yield ("SIMULATED flip search; all inputs", "inputs_tried", flip_tries)
    yield ("SIMULATED flip search; all inputs", "processes_per_input", flip_processes)
    counts = Counter()
    first_flip = {}
    for position, case in enumerate(cases):
        kind = kinds[0] if position < first_half else kinds[1]
        results = [process_results[position] for process_results in per_process]
        summary = summary_across_processes(results)
        counts[(kind, "inputs")] += 1
        counts[(kind, "raised")] += summary["any_raised"]
        counts[(kind, "score")] += bool(summary["largest_score_difference_in_units_of_the_last_place"])
        counts[(kind, "strictly_highest")] += summary["distinct_strictly_highest"] > 1
        counts[(kind, "winner")] += summary["distinct_winner"] > 1
        if summary["distinct_strictly_highest"] > 1 and kind not in first_flip:
            first_flip[kind] = (position, results)
    for kind in kinds:
        label = "SIMULATED flip search; %s" % kind
        yield (label, "inputs_tried", counts[(kind, "inputs")])
        yield (label, "inputs_on_which_a_process_raised", counts[(kind, "raised")])
        yield (label, "inputs_on_which_two_processes_disagreed_about_an_ipw_score", counts[(kind, "score")])
        yield (label, "inputs_on_which_two_processes_disagreed_about_diagnostic_strictly_highest_model_id", counts[(kind, "strictly_highest")])
        yield (label, "inputs_on_which_two_processes_disagreed_about_winner_model_id", counts[(kind, "winner")])
        if kind in first_flip:
            position, results = first_flip[kind]
            yield (label, "number_of_the_first_input_with_a_disagreement_about_the_strictly_highest_model_counted_from_0_over_all_inputs", position)
            yield (label, "its_strictly_highest_model_process_by_process", ",".join(result["strictly_highest"] for result in results))
            yield (label, "its_winner_process_by_process", ",".join(result["winner"] for result in results))
            yield (label, "hash_seeds_process_by_process", ",".join(seeds))


# ---------- probe 4 ----------

def call_bh_function(evaluate, counts, copies, mode):
    """Calls the pipeline's exact step. Returns (raised, frozenset of rejected test ids, n_rejected or None)."""
    try:
        result = evaluate(counts, copies, fdr_level_text="0.10", dependence_mode=mode)
    except Exception:
        return True, frozenset(), None
    return False, frozenset(str(test_id) for test_id in result["rejected_test_ids"]), result["n_rejected"]


def python_files_under(folder):
    """The `.py` files under a folder, sorted, as paths relative to it; folders named `__pycache__` are skipped. At most MAX_SOURCE_FILES."""
    found = []
    for directory, subdirectories, names in os.walk(folder):
        subdirectories[:] = sorted(name for name in subdirectories if name != "__pycache__")
        for name in sorted(names):
            if name.endswith(".py"):
                found.append(os.path.relpath(os.path.join(directory, name), folder))
                if len(found) > MAX_SOURCE_FILES:
                    raise ValueError("more than %d .py files" % MAX_SOURCE_FILES)
    return sorted(found)


def probe_bh_exact(scoring, import_error, pipeline_dir, seed, random_cases, tests_list):
    yield from presence_lines("core.scoring", scoring, import_error, BH_FUNCTION)
    evaluate = function_or_none(scoring, BH_FUNCTION)

    misjudged = {}
    for tests in tests_list:
        misjudged[tests] = ranks_where_double_precision_misjudges_the_tie(tests)
        label = "double precision, independent of the pipeline; m = %d, D = %d" % (tests, 10 * tests)
        yield (label, "ranks", tests)
        yield (label, "ranks_for_which_k_over_D_le_k_times_0.10_over_m_is_False", len(misjudged[tests]))
        yield (label, "rank_1_is_among_them", yes_no(1 in misjudged[tests]))
    label = "double precision, independent of the pipeline; all m of --tests"
    yield (label, "ranks", sum(tests_list))
    yield (label, "ranks_for_which_k_over_D_le_k_times_0.10_over_m_is_False", sum(len(ranks) for ranks in misjudged.values()))
    yield (label, "rank_1_is_ever_among_them", yes_no(any(1 in ranks for ranks in misjudged.values())))

    if evaluate is None:
        for part in ("exact ties through the function", "function against the exact reference", "statsmodels against the function"):
            yield (part, "not_run", "function_absent")
    else:
        totals = Counter()
        for tests in tests_list:
            chosen = ranks_to_test(tests, misjudged[tests])
            wrong = raised = wrong_among_misjudged = 0
            misjudged_set = set(misjudged[tests])
            for rank in chosen:
                counts, copies = exact_tie_family(tests, rank)
                did_raise, _, n_rejected = call_bh_function(evaluate, counts, copies, "bh")
                raised += did_raise
                if not did_raise and n_rejected != rank:
                    wrong += 1
                    wrong_among_misjudged += rank in misjudged_set
            label = "exact ties through the function; m = %d, N = %d" % (tests, 10 * tests - 1)
            yield (label, "pairs_m_k_tested", len(chosen))
            yield (label, "of_them_ranks_that_double_precision_misjudges", len(misjudged_set & set(chosen)))
            yield (label, "pairs_in_which_n_rejected_differs_from_k", wrong)
            yield (label, "pairs_in_which_the_call_raised", raised)
            totals.update({"tested": len(chosen), "misjudged": len(misjudged_set & set(chosen)), "wrong": wrong, "raised": raised})
        label = "exact ties through the function; all m of --tests"
        yield (label, "pairs_m_k_tested", totals["tested"])
        yield (label, "of_them_ranks_that_double_precision_misjudges", totals["misjudged"])
        yield (label, "pairs_in_which_n_rejected_differs_from_k", totals["wrong"])
        yield (label, "pairs_in_which_the_call_raised", totals["raised"])

    try:
        from statsmodels.stats.multitest import multipletests
        statsmodels_error = ""
    except Exception as error:
        multipletests = None
        statsmodels_error = type(error).__name__
    yield ("statsmodels", "statsmodels_available", yes_no(multipletests is not None) + (": %s" % statsmodels_error if statsmodels_error else ""))

    level = Fraction("0.10")
    counts_of = Counter()
    for kind in ("b_uniform", "some_b_small"):
        generator = seeded_generator(seed, "bh-exact (d) %s" % kind)
        for _ in range(random_cases):
            counts, copies = random_family(generator, kind)
            test_ids = sorted(counts)
            for mode in ("bh", "by"):
                reference = reference_step_up(counts, copies, level, mode)
                key = (kind, mode)
                counts_of[key + ("families",)] += 1
                counts_of[key + ("reference_rejects",)] += bool(reference["rejected"])
                counts_of[key + ("tie",)] += reference["a_p_value_equals_the_threshold_of_its_rank"]
                function_rejected = None
                if evaluate is not None:
                    did_raise, function_rejected, _ = call_bh_function(evaluate, counts, copies, mode)
                    counts_of[key + ("raised",)] += did_raise
                    if did_raise:
                        function_rejected = None
                    else:
                        counts_of[key + ("differs",)] += function_rejected != reference["rejected"]
                if multipletests is not None and not reference["a_p_value_equals_the_threshold_of_its_rank"]:
                    flags = multipletests([float(Fraction(counts[test_id] + 1, copies + 1)) for test_id in test_ids], alpha=0.10, method="fdr_bh" if mode == "bh" else "fdr_by")[0]
                    statsmodels_rejected = frozenset(test_id for test_id, flag in zip(test_ids, flags) if flag)
                    counts_of[key + ("statsmodels_compared",)] += 1
                    counts_of[key + ("statsmodels_differs_from_reference",)] += statsmodels_rejected != reference["rejected"]
                    if function_rejected is not None:
                        counts_of[key + ("statsmodels_compared_with_function",)] += 1
                        counts_of[key + ("statsmodels_differs_from_function",)] += statsmodels_rejected != function_rejected
    for kind in ("b_uniform", "some_b_small"):
        for mode in ("bh", "by"):
            key = (kind, mode)
            label = "SIMULATED random families of kind %s, mode %s" % (kind, mode)
            yield (label, "families", counts_of[key + ("families",)])
            yield (label, "families_in_which_the_reference_rejects_at_least_one_test", counts_of[key + ("reference_rejects",)])
            yield (label, "families_in_which_a_p_value_equals_the_threshold_of_its_rank_exactly", counts_of[key + ("tie",)])
            if evaluate is not None:
                yield (label, "families_in_which_the_call_of_the_function_raised", counts_of[key + ("raised",)])
                yield (label, "families_in_which_the_functions_rejected_set_differs_from_the_references", counts_of[key + ("differs",)])
            if multipletests is not None:
                yield (label, "families_compared_with_statsmodels_no_exact_tie", counts_of[key + ("statsmodels_compared",)])
                yield (label, "families_in_which_statsmodels_rejected_set_differs_from_the_references", counts_of[key + ("statsmodels_differs_from_reference",)])
                if evaluate is not None:
                    yield (label, "families_of_them_in_which_the_function_returned_a_result", counts_of[key + ("statsmodels_compared_with_function",)])
                    yield (label, "families_in_which_statsmodels_rejected_set_differs_from_the_functions", counts_of[key + ("statsmodels_differs_from_function",)])

    found = 0
    files = python_files_under(pipeline_dir)
    for relative in files:
        for number, line in comparison_operator_lines_about_fdr(read_text_bounded(os.path.join(pipeline_dir, relative), MAX_SOURCE_BYTES)):
            found += 1
            if found <= MAX_SEARCH_LINES_PRINTED:
                yield ("text search outside %s; %s:%d" % (BH_FUNCTION, relative, number), "line_cut_to_%d_characters" % SEARCH_LINE_CUT, line.strip()[:SEARCH_LINE_CUT])
    yield ("text search outside %s; all .py files" % BH_FUNCTION, "files_searched", len(files))
    yield ("text search outside %s; all .py files" % BH_FUNCTION, "lines_with_fdr_benjamini_or_bh__and_a_comparison_operator", found)


# ---------- probe 5 ----------

def git_environment():
    """The environment of the probe's own git commands: the process's environment without any `GIT_...` variable, with the user's and the system's git configuration switched off and fixed dates, so that the commit of the temporary repository has the same hash in every run."""
    environment = {name: value for name, value in os.environ.items() if not name.startswith("GIT_")}
    environment.update({"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_AUTHOR_DATE": "2026-01-01T00:00:00+0000", "GIT_COMMITTER_DATE": "2026-01-01T00:00:00+0000", "GIT_TERMINAL_PROMPT": "0"})
    return environment


def run_git(arguments, repository):
    """Runs one git command of the probe inside the temporary repository and returns its standard output. Raises RuntimeError when git fails."""
    completed = subprocess.run(["git", "-c", "user.name=probe", "-c", "user.email=probe@example.invalid", "-c", "commit.gpgsign=false", "-c", "init.defaultBranch=main", "-c", "core.hooksPath=" + os.devnull, *arguments], cwd=repository, env=git_environment(), capture_output=True, text=True, timeout=GIT_TIMEOUT_SECONDS)
    if completed.returncode != 0:
        raise RuntimeError("git %s failed: %s" % (arguments[0], completed.stderr.strip()[:300]))
    return completed.stdout


def inside_a_git_work_tree(folder):
    """Whether `folder` or one of its parents holds an entry named `.git`."""
    current = os.path.realpath(folder)
    while True:
        if os.path.lexists(os.path.join(current, ".git")):
            return True
        parent = os.path.dirname(current)
        if parent == current:
            return False
        current = parent


def make_temporary_repository(folder, state):
    """Creates in `folder` (which must not exist) a git repository with one commit of `unrelated.txt` and `pipeline/module_a.py`, then brings it into `state`: `clean`, `unrelated_file_changed`, `pipeline_file_changed` or `untracked_pipeline_file_added`."""
    os.makedirs(os.path.join(folder, "pipeline"))
    with open(os.path.join(folder, "unrelated.txt"), "w", encoding="utf-8") as handle:
        handle.write("a file that is no program\n")
    with open(os.path.join(folder, "pipeline", "module_a.py"), "w", encoding="utf-8") as handle:
        handle.write("VALUE = 1\n")
    run_git(["init", "--quiet"], folder)
    run_git(["add", "unrelated.txt", "pipeline/module_a.py"], folder)
    run_git(["commit", "--quiet", "-m", "one commit of the probe"], folder)
    if state == "unrelated_file_changed":
        with open(os.path.join(folder, "unrelated.txt"), "a", encoding="utf-8") as handle:
            handle.write("changed after the commit\n")
    elif state == "pipeline_file_changed":
        with open(os.path.join(folder, "pipeline", "module_a.py"), "w", encoding="utf-8") as handle:
            handle.write("VALUE = 2\n")
    elif state == "untracked_pipeline_file_added":
        with open(os.path.join(folder, "pipeline", "module_b.py"), "w", encoding="utf-8") as handle:
            handle.write("NEW = 1\n")
    elif state != "clean":
        raise ValueError("unknown state %r" % state)


def build_record(build_run_record_dict, repository):
    """Calls the pipeline's `build_run_record_dict` with the arguments of the brief, leaving out any that this version's signature does not have."""
    wanted = {"segment": "probe-run-record", "argv": ["defect_probes_of_the_code.py", "run-record"], "seed_text": "0", "repo_root": repository, "input_paths": (), "output_paths": (), "parameters_file": None, "summary": {"made_by": "probe"}}
    parameters = inspect.signature(build_run_record_dict).parameters
    takes_any = any(parameter.kind is inspect.Parameter.VAR_KEYWORD for parameter in parameters.values())
    return build_run_record_dict(**{name: value for name, value in wanted.items() if takes_any or name in parameters})


def probe_run_record(run_record, import_error):
    yield from presence_lines("core.run_record", run_record, import_error, "build_run_record_dict")
    yield ("function_present", "write_run_record", yes_no(function_or_none(run_record, "write_run_record") is not None))
    yield ("function_present", "current_git_working_tree_dirty", yes_no(function_or_none(run_record, "current_git_working_tree_dirty") is not None))
    build = function_or_none(run_record, "build_run_record_dict")
    write = function_or_none(run_record, "write_run_record")
    dirty = function_or_none(run_record, "current_git_working_tree_dirty")
    git_variables = sorted(name for name in os.environ if name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR"))
    if git_variables:
        yield ("temporary repository", "not_run", "the environment holds %s" % ",".join(git_variables))
        return
    with tempfile.TemporaryDirectory(prefix="defect_probes_run_record_") as folder:
        if inside_a_git_work_tree(folder):
            yield ("temporary repository", "not_run", "the temporary directory lies inside a git work tree")
            return
        if build is not None:
            yield ("build_run_record_dict", "signature", str(inspect.signature(build)))
            states = ("clean", "unrelated_file_changed", "pipeline_file_changed", "untracked_pipeline_file_added")
            for state in states:
                repository = os.path.join(folder, "repository_" + state)
                make_temporary_repository(repository, state)
                head = run_git(["rev-parse", "HEAD"], repository).strip()
                record = build_record(build, repository)
                if state == "clean":
                    label = "record built in the clean temporary repository"
                    yield (label, "schema_version", record.get("schema_version", "key_absent"))
                    for key in RECORD_KEYS_TO_REPORT:
                        yield (label, "key_present_%s" % key, yes_no(key in record))
                        yield (label, "value_of_%s" % key, repr(record[key]) if key in record else "key_absent")
                    yield (label, "head_of_the_temporary_repository", head)
                label = "temporary repository in the state %s" % state
                yield (label, "record_git_working_tree_dirty", repr(record["git_working_tree_dirty"]) if "git_working_tree_dirty" in record else "key_absent")
                yield (label, "record_git_commit_equals_head_of_the_temporary_repository", yes_no(record.get("git_commit") == head) if "git_commit" in record else "key_absent")
                yield (label, "current_git_working_tree_dirty_returns", repr(dirty(repository)) if dirty is not None else "function_absent")
        if write is not None:
            records_folder = os.path.join(folder, "records")
            record_path = os.path.join(records_folder, "probe_run_record.json")
            first_marker, second_marker = "FIRST_CALL_CONTENT_7f3a", "SECOND_CALL_CONTENT_91c2"
            write(record_path, {"schema_version": "probe", "marker": first_marker, "summary": {"call": 1}})
            write(record_path, {"schema_version": "probe", "marker": second_marker, "summary": {"call": 2}})
            files = []
            for directory, subdirectories, names in os.walk(records_folder):
                subdirectories.sort()
                files.extend(os.path.join(directory, name) for name in sorted(names))
                if len(files) > MAX_RECORD_FILES:
                    raise ValueError("more than %d files in the record's folder" % MAX_RECORD_FILES)
            holds_first = sum(first_marker in read_text_bounded(path, MAX_RECORD_FILE_BYTES) for path in files)
            holds_second = sum(second_marker in read_text_bounded(path, MAX_RECORD_FILE_BYTES) for path in files)
            label = "two calls of write_run_record to the same path with different content"
            yield (label, "files_in_the_records_folder_and_below", len(files))
            yield (label, "files_that_hold_the_content_of_the_first_call", holds_first)
            yield (label, "files_that_hold_the_content_of_the_second_call", holds_second)
            yield (label, "content_of_the_first_call_can_still_be_found", yes_no(holds_first > 0))
            yield (label, "the_file_at_the_path_holds_the_content_of_the_second_call", yes_no(second_marker in read_text_bounded(record_path, MAX_RECORD_FILE_BYTES)))


# ---------- probe 6 ----------

def read_entity_master(path):
    """The rows of an entity master (TSV with a header) as a list of dictionaries; at most MAX_ENTITY_MASTER_BYTES bytes and MAX_ENTITY_MASTER_ROWS rows."""
    if os.path.getsize(path) > MAX_ENTITY_MASTER_BYTES:
        raise ValueError("entity master larger than %d bytes" % MAX_ENTITY_MASTER_BYTES)
    rows = []
    with open(path, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            rows.append(row)
            if len(rows) > MAX_ENTITY_MASTER_ROWS:
                raise ValueError("entity master has more than %d rows" % MAX_ENTITY_MASTER_ROWS)
    return rows


def file_names_in(folder):
    """The names of the entries of a folder (names only; nothing is opened). At most MAX_FILE_NAMES."""
    names = []
    with os.scandir(folder) as entries:
        for entry in entries:
            names.append(entry.name)
            if len(names) > MAX_FILE_NAMES:
                raise ValueError("more than %d names in a folder" % MAX_FILE_NAMES)
    return sorted(names)


def lock_count_lines(label, count_function, tw_dir, us_dir, entity_rows):
    """The four counts that the pipeline's function returns, as output lines."""
    result = count_function(tw_dir, us_dir, entity_rows)
    for key in LOCK_COUNT_KEYS:
        yield (label, "function_returns_%s" % key, result.get(key, "key_absent"))
    for key in sorted(set(result) - set(LOCK_COUNT_KEYS)):
        yield (label, "function_returns_also_the_key", key)


def probe_lock_count(stage3, import_error, pipeline_dir, tw_dir, us_dir, entity_master):
    yield from presence_lines("stages.stage3_lock_and_fetch", stage3, import_error, LOCK_COUNT_FUNCTION)
    count_function = function_or_none(stage3, LOCK_COUNT_FUNCTION)
    source_path = os.path.join(pipeline_dir, "stages", "stage3_lock_and_fetch.py")
    if os.path.isfile(source_path):
        source = read_text_bounded(source_path, MAX_SOURCE_BYTES)
        yield ("source of stages/stage3_lock_and_fetch.py", "lines_that_hold_the_text_%s" % HARD_CODED_ZERO_TEXT, sum(HARD_CODED_ZERO_TEXT in line for line in source.split("\n")))
    else:
        yield ("source of stages/stage3_lock_and_fetch.py", "not_run", "file_absent")

    if count_function is None:
        yield ("SIMULATED entity master of 4 rows and empty files", "not_run", "function_absent")
    else:
        with tempfile.TemporaryDirectory(prefix="defect_probes_lock_count_") as folder:
            for number, (case_label, tw_names, us_names) in enumerate(simulated_lock_count_cases(), start=1):
                case_tw, case_us = os.path.join(folder, "case_%d" % number, "tw"), os.path.join(folder, "case_%d" % number, "us")
                for case_folder, names in ((case_tw, tw_names), (case_us, us_names)):
                    os.makedirs(case_folder)
                    for name in names:
                        open(os.path.join(case_folder, name), "x").close()
                yield from lock_count_lines("SIMULATED entity master of 4 rows and empty files; %s" % case_label, count_function, case_tw, case_us, simulated_entity_master())

    label = "real folders, file names only"
    if not (tw_dir and us_dir and entity_master):
        yield (label, "not_run", "--tw-dir, --us-dir and --entity-master were not all given")
        return
    entity_rows = read_entity_master(entity_master)
    yield (label, "rows_of_the_entity_master", len(entity_rows))
    if count_function is None:
        yield (label, "function_returns", "function_absent")
    else:
        yield from lock_count_lines(label, count_function, tw_dir, us_dir, entity_rows)
    tw_names, us_names = file_names_in(tw_dir), file_names_in(us_dir)
    groups = (
        ("TW", "names of the form <symbol>_<year>.json", tw_names, tw_symbol_of_file_name),
        ("US", "names of the form <symbol>_monthly_adj.json", us_names, lambda name: us_symbol_of_file_name(name, "_monthly_adj.json")),
        ("US", "names of the form <symbol>_splits.json", us_names, lambda name: us_symbol_of_file_name(name, "_splits.json")),
    )
    yield (label + "; TW folder", "entries", len(tw_names))
    yield (label + "; TW folder", "entries_not_of_the_form_<symbol>_<year>.json", sum(tw_symbol_of_file_name(name) is None for name in tw_names))
    yield (label + "; US folder", "entries", len(us_names))
    yield (label + "; US folder", "entries_of_neither_form_<symbol>_monthly_adj.json_nor_<symbol>_splits.json", sum(us_symbol_of_file_name(name, "_monthly_adj.json") is None and us_symbol_of_file_name(name, "_splits.json") is None for name in us_names))
    for jurisdiction, form, names, symbol_of in groups:
        symbols = {symbol for symbol in (symbol_of(name) for name in names) if symbol is not None}
        group_label = "%s; %s, %s" % (label, jurisdiction, form)
        yield (group_label, "distinct_symbols_on_disk", len(symbols))
        for with_all_symbols, matching in ((False, "matching_primary_symbol_only"), (True, "matching_primary_symbol_and_all_symbols")):
            training, test = symbols_by_side(entity_rows, jurisdiction, with_all_symbols)
            for name, number in counts_by_side_of_symbols(symbols, training, test).items():
                yield (group_label, "distinct_symbols_that_belong_to_%s_%s" % (name, matching), number)


# ---------- main ----------

def build_parser():
    parser = argparse.ArgumentParser(description="Probes of the code of one version of the data pipeline. Output lines: probe, case, quantity, value (tab-separated).")
    parser.add_argument("probe", choices=PROBES + ("all", WORKER_MODE), help="the probe to run, or all (%s is the mode of the child processes of winner-determinism)" % WORKER_MODE)
    parser.add_argument("--pipeline-dir", required=True, help="the pipeline folder to look at (it holds core/ and stages/)")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED, help="seed of all made-up inputs (default %d)" % DEFAULT_SEED)
    parser.add_argument("--random-cases", type=int, default=None, help="random cases of winner-company-sets (default 2000), winner-reference-agreement (default 3000) and bh-exact (default 2000 families per kind); at most %d" % MAX_RANDOM_CASES)
    parser.add_argument("--processes", type=int, default=DEFAULT_PROCESSES, help="fresh interpreters of winner-determinism (a) (default %d, at most %d)" % (DEFAULT_PROCESSES, MAX_PROCESSES))
    parser.add_argument("--flip-tries", type=int, default=DEFAULT_FLIP_TRIES, help="inputs of the flip search of winner-determinism (b) (default %d, at most %d)" % (DEFAULT_FLIP_TRIES, MAX_FLIP_TRIES))
    parser.add_argument("--flip-processes", type=int, default=DEFAULT_FLIP_PROCESSES, help="fresh interpreters per input of the flip search (default %d, at most %d)" % (DEFAULT_FLIP_PROCESSES, MAX_PROCESSES))
    parser.add_argument("--hash-seeds", choices=("random", "fixed"), default="random", help="hash seeds of the child processes of winner-determinism: random (children run with -I -B) or fixed (PYTHONHASHSEED = 1, 2, 3, ...)")
    parser.add_argument("--tests", default=DEFAULT_TESTS, help="numbers of tests m of bh-exact (default %s)" % DEFAULT_TESTS)
    parser.add_argument("--tw-dir", default=None, help="lock-count (c): folder of the Taiwan price files (names only are read)")
    parser.add_argument("--us-dir", default=None, help="lock-count (c): folder of the United States price files (names only are read)")
    parser.add_argument("--entity-master", default=None, help="lock-count (c): the entity master table")
    return parser


def main(argv=None):
    parser = build_parser()
    arguments = parser.parse_args(argv)
    sys.dont_write_bytecode = True
    pipeline_dir = os.path.abspath(arguments.pipeline_dir)
    if arguments.probe == WORKER_MODE:
        return run_worker_winner(pipeline_dir, sys.stdin, sys.stdout)
    if not os.path.isdir(pipeline_dir):
        parser.error("--pipeline-dir is not a folder: %s" % pipeline_dir)
    if arguments.random_cases is not None and not (1 <= arguments.random_cases <= MAX_RANDOM_CASES):
        parser.error("--random-cases must be 1 to %d" % MAX_RANDOM_CASES)
    if not (1 <= arguments.processes <= MAX_PROCESSES) or not (2 <= arguments.flip_processes <= MAX_PROCESSES):
        parser.error("--processes must be 1 to %d and --flip-processes 2 to %d" % (MAX_PROCESSES, MAX_PROCESSES))
    if not (2 <= arguments.flip_tries <= MAX_FLIP_TRIES):
        parser.error("--flip-tries must be 2 to %d" % MAX_FLIP_TRIES)
    try:
        tests_list = parse_tests_list(arguments.tests)
    except ValueError as error:
        parser.error(str(error))

    def cases_of(probe):
        return arguments.random_cases if arguments.random_cases is not None else DEFAULT_RANDOM_CASES[probe]

    out = sys.stdout
    chosen = PROBES if arguments.probe == "all" else (arguments.probe,)
    sys.path.insert(0, pipeline_dir)
    modules = {}

    def module(name):
        if name not in modules:
            modules[name] = load_module(name)
        return modules[name]

    out.write(format_output_line("run", "program", "pipeline_dir", pipeline_dir) + "\n")
    out.write(format_output_line("run", "program", "probes", ",".join(chosen)) + "\n")
    out.write(format_output_line("run", "program", "seed", arguments.seed) + "\n")
    out.write(format_output_line("run", "program", "random_cases_of_winner-company-sets_winner-reference-agreement_bh-exact", ",".join(str(cases_of(probe)) for probe in ("winner-company-sets", "winner-reference-agreement", "bh-exact"))) + "\n")
    out.write(format_output_line("run", "program", "processes_flip_tries_flip_processes_hash_seeds", "%d,%d,%d,%s" % (arguments.processes, arguments.flip_tries, arguments.flip_processes, arguments.hash_seeds)) + "\n")
    out.write(format_output_line("run", "program", "tests", ",".join(str(tests) for tests in tests_list)) + "\n")
    out.write(format_output_line("run", "program", "lock_count_real_folders_given", yes_no(bool(arguments.tw_dir and arguments.us_dir and arguments.entity_master))) + "\n")
    out.write(format_output_line("run", "program", "python_version", sys.version.split()[0]) + "\n")
    out.write(format_output_line("run", "program", "python_flags_isolated_and_dont_write_bytecode", "%d,%d" % (sys.flags.isolated, sys.flags.dont_write_bytecode)) + "\n")
    for relative in ("core/scoring.py", "core/run_record.py", "stages/stage3_lock_and_fetch.py"):
        path = os.path.join(pipeline_dir, *relative.split("/"))
        out.write(format_output_line("run", relative, "sha256", sha256_of_file(path) if os.path.isfile(path) else "file_absent") + "\n")

    for probe in chosen:
        started = time.monotonic()
        if probe == "winner-company-sets":
            lines = probe_winner_company_sets(*module("core.scoring"), arguments.seed, cases_of(probe))
        elif probe == "winner-reference-agreement":
            lines = probe_winner_reference_agreement(*module("core.scoring"), arguments.seed, cases_of(probe))
        elif probe == "winner-determinism":
            lines = probe_winner_determinism(*module("core.scoring"), pipeline_dir, arguments.seed, arguments.processes, arguments.flip_tries, arguments.flip_processes, arguments.hash_seeds)
        elif probe == "bh-exact":
            lines = probe_bh_exact(*module("core.scoring"), pipeline_dir, arguments.seed, cases_of(probe), tests_list)
        elif probe == "run-record":
            lines = probe_run_record(*module("core.run_record"))
        else:
            lines = probe_lock_count(*module("stages.stage3_lock_and_fetch"), pipeline_dir, arguments.tw_dir, arguments.us_dir, arguments.entity_master)
        try:
            for case, quantity, value in lines:
                out.write(format_output_line(probe, case, quantity, value) + "\n")
        except Exception as error:
            out.write(format_output_line(probe, "probe_failed", "error_type", type(error).__name__) + "\n")
            for frame in traceback.extract_tb(error.__traceback__):
                print("probe_failed_at\t%s\t%s:%d\t%s" % (probe, os.path.basename(frame.filename), frame.lineno, frame.name), file=sys.stderr)
            if probe != "lock-count":
                print("probe_failed_message\t%s\t%s" % (probe, clean_cell(error)[:500]), file=sys.stderr)
        out.flush()
        print("seconds\t%s\t%.1f" % (probe, time.monotonic() - started), file=sys.stderr, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
