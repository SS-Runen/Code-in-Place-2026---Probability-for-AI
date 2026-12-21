"""SIMULATED unit tests of `stages/stage6_guess_scoring_and_confidence.py` (comparable scores of the Stage 6 results and small-sample confidence): its pure statistics functions against independent oracles (brute force, explicit numpy matrices, scipy and statsmodels functions, hand calculations), its small helpers and disk functions, and its summary, report, figures and command line end to end on made-up input files with planted defects (zero network, zero real result files).

Written on 2026-12-20 by Claude Fable 5.2 (helper agent `program-writer` in Claude Code). Adapted and extended on 2026-12-21 by helper `program-writer` (Claude Fable 5.2, effort high) to the program's version of that day: the student's definition of a failure month and the status of the guess, the two added consistency checks, the correction factor of the company standard error, the writers and the refusal of `main` before any write, and the texts of the report that depend on numbers. The tests for the corrections that the program received later on 2026-12-21 (sha256 of the program beginning `b697dbb1`; class `CorrectionsOfTheProgramTests`) were added on 2026-12-21 by helper `program-writer` (Claude Fable 5.2, effort high). Every number, month, entry result and file content in the tests is SIMULATED and is written by the test itself into temporary directories (`tempfile.TemporaryDirectory()`); no real result file of the project is read. The roster entry names and the feature code names in the fixture are the names that the program under test itself lists in its constants (`ENTRY_PLAIN`, `FEATURE_PLAIN`); they name models and public measures, not companies. No company, no ticker-like symbol and no company identifier is made up anywhere: where the program reads a "universe" hash or a row-key hash, the fixture holds a plain string that begins with "SIMULATED_".

No test calls `main()`, `load_inputs()` or `write_figures()` with the program's default paths: every call passes temporary paths. The clock that `main` reads is replaced by a fixed SIMULATED time where a test depends on it.

Hand count on the SIMULATED fixture (`build_sim_inputs`), used by the end-to-end tests:
- Roster: 6 entries = 3 in group `A_joint_tw_us` (the program's `FIXED8`, one entry with past-price inputs, one without) + 3 in group `B_us_only` (the program's `FIXED14`, one entry without past-price inputs, one with). 2 views, 2 cutoffs: 6 x 2 x 2 = 24 frozen models, of which 2 are planted constant predictors (`FIXED14` and the US entry without past prices, view `tier1`, cutoff 2018-12).
- Scored results: 8 evaluation labels (7 steps; step S4 holds 2 labels) x 6 entries x 2 views = 96, plus 3 results on the non-primary Taiwan subset `tw_test_b` (step S2, view `h1`, group A) = 99 results; x 2 spread models = 198 records. Evaluation cells: (8 labels x 2 views x 2 groups + 1) x 2 spread models = 66, of which 64 are on a primary Taiwan subset.
- Family of comparisons that test the fixed measures: 2 fixed-measure entries x 2 views x 6 base steps x 2 spread models = 48. Planted verdicts in it: 6 "Not a test of the measures (constant predictor)" (one of them with a planted large gain), 1 "Gain shown", 1 "Exploratory signal (unadjusted)", 1 "No gain worth collecting (worse than the reference, unadjusted)", 1 "No gain worth collecting", 38 "Cannot tell".
- Month series: 12 SIMULATED months per record; every series names 5 as the fewest companies for a published monthly value.

Reference values that the program did not produce: the constants `BLIND_...` hold the values of a blind second derivation (helper `blind-checker`, Claude Fable 5.2 at effort max, 2026-12-20), made from the problem statements alone with made-up inputs. Each is used where the program has a function for the same quantity; the tests that use them say which function that is.

Words: since 2026-12-21 a "failure month" has the student's definition, and a month in which a model scored below its reference is a "month below the reference". The oracle `oracle_failure_stats` and one test of 2026-12-20 (`test_months_below_reference_share_tail_counts_every_observed_failure_when_no_month_is_discounted`) keep the older word in their names; what they count is months below the reference.

Two tests of 2026-12-20 that were failing against the program of that day pass against the program of 2026-12-21 (`test_months_below_reference_share_tail_counts_every_observed_failure_when_no_month_is_discounted` and `test_parse_markdown_table_rows_header_only_table_takes_no_rows_from_a_later_table`).

Tests that failed against the program version with the sha256 beginning `ec9846e4`, the version of 2026-12-21 that this file was first adapted to, and that pass since the program's correction of 2026-12-21 (sha256 beginning `b697dbb1`): 14 tests, namely the 13 tests of the class `TextsThatDoNotFollowTheirNumbersTests` (in the earlier version a text of the report or of the offered write-up paragraphs stated something that the planted SIMULATED numbers did not carry, or held a number as fixed words) and `CommandLineTests.test_existing_json_that_is_not_json_is_refused_or_replaced_like_any_other_content` (in the earlier version `main` raised on an existing output JSON that is not the program's JSON). Each of their docstrings gives the input, what is expected, and, marked as describing the earlier version, what was obtained then and why. Every other test that this file held at that time passed against the earlier version too.

Two tests fail against the corrected program (sha256 beginning `b697dbb1`) and are left in so that the main conversation decides what to do, both in the class `CorrectionsOfTheProgramTests`: `test_section_8_writes_a_range_once_when_both_of_its_ends_print_alike` (section 8 writes "70.0% to 70.0%" for shares that differ only beyond the printed digits) and `test_ledger_stamp_of_another_form_is_not_compared_also_when_the_date_library_can_read_it` (the ledger check compares a stamp that is not of the stated form when Python's date parsing accepts it). Each of the two docstrings gives the input, the expected and the obtained result and the cause. Every other test of this file passes against the corrected program.

Adapted and extended on 2026-12-21 by helper `general-purpose` (Claude Opus 5.5, effort xhigh), standing in for `program-writer`, to the program after its part 6 of that day and six later edits of the main conversation (sha256 beginning `240c1ee0`). Nine tests that pinned the earlier wording now pin the new wording of the same rules: `test_gate_sentences_follow_the_trigger_rates`, `test_sentences_on_the_baseline_follow_the_share_of_rows_far_outside_it`, `test_calibration_sentences_follow_the_coverage_of_the_95_percent_intervals`, `test_section_8_counts_the_cells_of_new_companies_below_the_bar`, `test_numbers_in_the_offered_paragraphs_equal_the_fixture_values_formatted_by_the_test` and `test_large_counts_are_written_with_thousands_separators` (class `TextsThatDependOnNumbersTests`), and `test_section_3_rows_on_the_frame_and_on_the_two_cutoffs_follow_the_summary`, `test_lock_sentences_of_the_test_paragraph_follow_the_record_of_the_lock_and_the_stamps` and `test_model_paragraph_close_to_calibrated_and_the_clause_on_the_us_companies` (class `CorrectionsOfTheProgramTests`). The class `CorrectionsOfPartSixAndOfTheNamesOfTheModelsTests` (14 tests) was added. The two tests named in the paragraph above pass against this version. One new test fails against this version and is left in so that the main conversation decides what to do: `test_months_named_beside_the_company_months_can_hold_them` (section 0 and the offered paragraph for "The test" name only the counted months, while the company-months they name include those of the months without a published monthly value); its docstring gives the input, the expected and the obtained result and the cause. Every other test of this file passes against this version.

Adapted and extended again on 2026-12-21 by helper `general-purpose` (Claude Opus 5.5, effort xhigh), standing in for `program-writer`, at the order of the main conversation (Claude Opus 5.5), to the program's correction of that day of the number of months in the two sentences on the size of the primary result (new function `_months_of_the_cell_text`; the program before it has the sha256 beginning `240c1ee0`). `test_months_named_beside_the_company_months_can_hold_them` passes since. Four tests that pinned the earlier count or wording now pin the new ones for the same rules: `test_numbers_in_the_offered_paragraphs_equal_the_fixture_values_formatted_by_the_test` and `test_large_counts_are_written_with_thousands_separators` (class `TextsThatDependOnNumbersTests`), and `test_section_0_primary_result_paragraph_follows_the_kish_count_the_cutoff_and_the_months` and `test_lock_sentences_of_the_test_paragraph_follow_the_record_of_the_lock_and_the_stamps` (class `CorrectionsOfTheProgramTests`). The class `MonthCountOfThePrimaryResultTests` was added; one of its tests holds a verbatim copy of the two old sentence expressions of the program of sha256 `240c1ee0` as the reference for the cases without a month without a published value.
"""
import contextlib
import copy
import datetime
import decimal
import functools
import hashlib
import io
import json
import math
import re
import struct
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path
from unittest import mock

import matplotlib
import matplotlib.figure
import matplotlib.text
import numpy as np
import scipy
import scipy.integrate
import scipy.optimize
import scipy.stats as st
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.proportion import proportion_confint
from statsmodels.tsa.stattools import acf

PIPELINE_DIR = Path(__file__).resolve().parents[1]
if str(PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(PIPELINE_DIR))

from stages import stage6_guess_scoring_and_confidence as mod

PRIMARY = mod.PRIMARY_HEAD
COMPANION = mod.COMPANION_HEAD
FIXED8 = mod.FIXED8
FIXED14 = mod.FIXED14
SIM_GROUP_A = "A_joint_tw_us"
SIM_GROUP_B = "B_us_only"
PAST_PRICE_A = mod.NETWORK_WITH_PAST_PRICES
NON_PRICE_A = "cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128"
NON_PRICE_B = "cell46_bp::us_sec_non_price::bp_fs_cell46_tanh_128"
PAST_PRICE_B = "ai_seq::us_sec_all_causal::fs_causal_ewma_ridge"
VIEWS = ("h1", "tier1")
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

# The SIMULATED roster. `gain_shift` is added to the default SIMULATED gain over `null_ref` of every result of the entry.
SIM_ROSTER = (
    {"entry_key": FIXED8, "group": SIM_GROUP_A, "origin": "SIMULATED_student_design", "input_rule": "SIMULATED_fixed_measures", "past": False, "rank": 3, "n_params": 1301, "gain_shift": 0.0, "features": {"2018-12": ["imf_real_gdp_growth", "home_m2_12m_pct", "share_issuance_12m"], "2022-12": ["imf_real_gdp_growth", "home_m2_12m_pct", "share_issuance_12m"]}},
    {"entry_key": PAST_PRICE_A, "group": SIM_GROUP_A, "origin": "SIMULATED_ai_selector", "input_rule": "SIMULATED_all_causal", "past": True, "rank": 4, "n_params": 1502, "gain_shift": 0.10, "features": {"2018-12": ["lag1_w_gap", "epu_global_index"], "2022-12": ["lag1_w_gap", "wg_svar"]}},
    {"entry_key": NON_PRICE_A, "group": SIM_GROUP_A, "origin": "SIMULATED_ai_selector", "input_rule": "SIMULATED_non_price", "past": False, "rank": 2, "n_params": 1403, "gain_shift": -0.02, "features": {"2018-12": ["epu_global_index", "roa"], "2022-12": ["roa", "asset_growth_12m"]}},
    {"entry_key": FIXED14, "group": SIM_GROUP_B, "origin": "SIMULATED_student_design", "input_rule": "SIMULATED_fixed_measures", "past": False, "rank": 3, "n_params": 2104, "gain_shift": 0.0, "features": {"2018-12": ["imf_real_gdp_growth", "operating_margin", "debt_to_assets", "cash_to_assets"], "2022-12": ["imf_real_gdp_growth", "operating_margin", "debt_to_assets", "cash_to_assets"]}},
    {"entry_key": NON_PRICE_B, "group": SIM_GROUP_B, "origin": "SIMULATED_ai_selector", "input_rule": "SIMULATED_non_price", "past": False, "rank": 2, "n_params": 1405, "gain_shift": -0.015, "features": {"2018-12": ["roe", "simulated_feature_without_description"], "2022-12": ["roe", "simulated_feature_without_description"]}},
    {"entry_key": PAST_PRICE_B, "group": SIM_GROUP_B, "origin": "SIMULATED_ai_sequence", "input_rule": "SIMULATED_all_causal", "past": True, "rank": 1, "n_params": 96, "gain_shift": 0.05, "features": {"2018-12": ["lag1_w_gap", "lag1_m_direction"], "2022-12": ["lag1_w_gap"]}},
)
SIM_ENTRY_INDEX = {row["entry_key"]: i for i, row in enumerate(SIM_ROSTER)}
SIM_STEPS = (
    ("S1_OPEN_Q2_18", "2018-12", ("Q2_18",)),
    ("S2_OPEN_Q4_18", "2018-12", ("Q4_18",)),
    ("S3_OPEN_Q3_18", "2018-12", ("Q3_18",)),
    (mod.SLICE_STEP, "2018-12", ("Q4_18_rows_of_Q4_22", "Q3_18_rows_of_Q3_22")),
    ("S6_OPEN_Q2_22", "2022-12", ("Q2_22",)),
    ("S7_OPEN_Q4_22", "2022-12", ("Q4_22",)),
    ("S8_OPEN_Q3_22", "2022-12", ("Q3_22",)),
)
SIM_LABEL_YEAR = {"Q2_18": 2016, "Q4_18": 2019, "Q3_18": 2019, "Q4_18_rows_of_Q4_22": 2023, "Q3_18_rows_of_Q3_22": 2023, "Q2_22": 2020, "Q4_22": 2023, "Q3_22": 2023}
SIM_THRESHOLDS = {"h1": {"delta_min_het": 0.003, "delta_min_homo": 0.004}, "tier1": {"delta_min_het": 0.02, "delta_min_homo": 0.025}}
SIM_DEFAULT_SE_COMPANY = 0.02
SIM_DEFAULT_SE_TIME_BLOCK = 0.015
# Planted SIMULATED gains over `null_ref`, keyed by (step, entry, view, spread model); they apply on the primary Taiwan subset only. The standard errors go to the comparison of the evidence family (`vs_null_ref` under the primary spread model, `vs_intercept` under the companion). The comments give the verdict that each plant is built to produce.
SIM_PLANT = {
    ("S3_OPEN_Q3_18", FIXED8, "h1", PRIMARY): {"gain": 0.20, "se_company": 0.004, "se_time_block": 0.005, "wins": 5},  # t = 40 on 4 degrees of freedom: "Gain shown"; the cell has a Kish count of 45: "established"
    ("S2_OPEN_Q4_18", FIXED8, "tier1", PRIMARY): {"gain": 0.06, "se_company": 0.02, "se_time_block": 0.02, "wins": 4},  # t = 3 on 4 degrees of freedom: one-sided p about 0.020, lower bound 0.06 - 2.132 * 0.02 = 0.0174 > 0: "Exploratory signal (unadjusted)"
    ("S1_OPEN_Q2_18", FIXED8, "h1", COMPANION): {"gain": -0.10, "se_company": 0.02, "se_time_block": 0.02, "wins": 0},  # upper bound -0.10 + 0.0426 < 0: "No gain worth collecting (worse than the reference, unadjusted)"
    ("S1_OPEN_Q2_18", FIXED8, "tier1", COMPANION): {"gain": -0.03, "se_company": 0.02, "se_time_block": 0.02, "wins": 1},  # upper bound -0.03 + 0.0426 = 0.0126, between 0 and the threshold 0.025: "No gain worth collecting"
    ("S2_OPEN_Q4_18", FIXED14, "tier1", PRIMARY): {"gain": 0.30, "se_company": 0.004, "se_time_block": 0.005, "wins": 5},  # a large gain of a planted constant predictor: "Not a test of the measures (constant predictor)"
    ("S6_OPEN_Q2_22", FIXED14, "h1", COMPANION): {"gain": -0.002, "se_company": 0.02, "se_time_block": 0.015, "wins": 2},  # with the next line: a cell whose best gain is not positive
    ("S6_OPEN_Q2_22", PAST_PRICE_B, "h1", COMPANION): {"gain": -0.04, "se_company": 0.02, "se_time_block": 0.015, "wins": 1},
}
# Planted SIMULATED month series, keyed like `SIM_PLANT`: the monthly difference "model minus reference", the months whose model value or reference value is missing, and the number of companies per month.
SIM_MONTH_PLANT = {
    ("S2_OPEN_Q4_18", FIXED8, "h1", PRIMARY): {"diffs": [-0.02, -0.01, -0.03, -0.01, 0.02, 0.01, 0.03, 0.01, -0.02, 0.02, 0.01, 0.04], "missing_model": (11,), "missing_reference": (), "n_companies": [41, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 43]},  # 11 months counted, failure months at positions 0, 1, 2, 3 and 8: 5
    ("S2_OPEN_Q4_18", FIXED8, "h1", COMPANION): {"diffs": [-0.01, 0.01] * 6, "missing_model": (), "missing_reference": (), "n_companies": [41, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 43]},  # 12 months, 6 failure months, alternating
    ("S2_OPEN_Q4_18", PAST_PRICE_A, "h1", PRIMARY): {"diffs": [-0.02, 0.03, 0.04, 0.02, 0.05, -0.01, 0.03, 0.02, 0.04, 0.03, 0.02, 0.05], "missing_model": (5,), "missing_reference": (0,), "n_companies": [46] * 12},  # 10 months counted, 0 failure months (both negative differences fall on missing months)
}
SIM_CONSTANT_MODELS = {(FIXED14, "tier1", "2018-12"): (1e-9, 2e-8), (NON_PRICE_B, "tier1", "2018-12"): (0.0, 5e-7)}
SIM_NEAR_CONSTANT_MODELS = {(FIXED14, "h1", "2018-12"): (1e-9, 0.01), (FIXED8, "h1", "2022-12"): (mod.CONSTANT_PREDICTION_SD_TOL, 1e-9), (PAST_PRICE_B, "h1", "2022-12"): (None, None)}
SIM_LEDGER_EVENTS = ("SIMULATED_SETUP_EVENT", "STAGE6_ROSTER_LOCKED_V1", "LOCKED_TEST_OPENED_Q2_18", "LOCKED_TEST_OPENED_Q4_18", "QUADRANT_OPENED_Q3_18", "SIMULATED_OTHER_EVENT", "QUADRANT_OPENED_Q1_22", "LOCKED_TEST_OPENED_Q2_22", "LOCKED_TEST_OPENED_Q4_22", "QUADRANT_OPENED_Q3_22")
SIM_SCORECARD_ROWS = (
    # (prior, h1 primary, h1 companion, tier1 primary, tier1 companion); the hand count stands in `test_pretest_family_scorecard_hand_count`.
    ("Yes", "Gain shown", "Gain shown", "Gain shown", "Cannot tell"),
    ("Yes", "Exploratory signal (unadjusted)", "Gain shown", "Cannot tell", "Cannot tell"),
    ("Yes", "Cannot tell", "Cannot tell", "Gain shown", "Gain shown"),
    ("Yes", None, "Gain shown", "Gain shown", "Gain shown"),
    ("No", "Cannot tell", "Cannot tell", "Cannot tell", "Gain shown"),
    ("No", "Gain shown", "No gain worth collecting", "Cannot tell", "Cannot tell"),
    ("No", "Exploratory signal (unadjusted)", "Cannot tell", "Cannot tell", "Cannot tell"),
    ("Unsure", "Gain shown", "Gain shown", "Gain shown", "Gain shown"),
)
EXPECTED_CHECK_NAMES = (
    "score_minus_null_ref_equals_paired_gain",
    "score_minus_intercept_only_reference_equals_paired_gain",
    "m_part_plus_w_part_equals_score",
    "se_eff_is_max_of_the_two_and_z_is_gain_over_se_eff",
    "companion_head_two_references_are_the_same",
    "one_company_universe_per_cell",
    "reference_score_same_for_every_entry_of_a_cell",
    "intercept_only_reference_score_same_for_every_entry_of_a_cell",
    "us_weight_share_same_for_every_entry_of_a_cell",
    "rows_of_the_2018_model_slices_equal_rows_of_the_2022_variant_sets",
    "ledger_roster_lock_precedes_every_opening_and_openings_are_in_order",
    "interpreter_of_the_live_run_as_recorded_in_the_roster_lock",
)
INTERPRETER_CHECK = "interpreter_of_the_live_run_as_recorded_in_the_roster_lock"
# Texts that the tests hold as literals, so that a change of the program's constants shows up here: the student's sentence of 2026-12-21 as the brief of the main conversation gave it, the four texts of the status of the guess, the schema version and the primary slot.
STUDENT_DEFINITION_TEXT = "A failure month is a month where none of the metrics I selected was a useful or highly correlated predictor of the monthly share price highest and lowest value."
STATUS_CONFIRMED = "Confirmed by the upper bound"
STATUS_IN_SAMPLE = "Holds for the counted months; not established beyond them"
STATUS_UNDECIDED = "Not decided by the saved results"
STATUS_CONSTANT = "Not a test of the measures (constant predictor)"
EXPECTED_SCHEMA_VERSION = "stage6_guess_scoring_and_confidence_v2"
SIM_PRIMARY_SLOT = {"step_id": "S2_OPEN_Q4_18", "view": "h1", "tw_test_subset": "tw_test_a", "group": "A_joint_tw_us"}
SIM_MIN_COMPANIES_FOR_A_VALUE = 5
# Reference values of the blind second derivation (see the module docstring). Two weight classes: the n1 values of class 1 share the weight 1 - u equally, the n2 values of class 2 share u equally; p_k = sum of a_i^k. Per case: name, n1, n2, u, E[V] / Var(d_bar) with V = n / (n - 1) * sum a_i^2 (d_i - d_bar)^2, the Satterthwaite degrees of freedom of V, K = 1 / p2, S = p2^2 / p4, and the coverage of the nominal 95% interval d_bar +/- c * sqrt(V) for c = 1.959964, c = t(0.975; those degrees of freedom) and c = t(0.975; min(K, S) - 1).
BLIND_WEIGHT_CASES = (
    ("A", 200, 12, 0.70, 0.930243606998, 11.4595943711, 24.222850222, 12.2658578078, 0.918269, 0.945355, 0.945781),
    ("B", 150, 30, 0.50, 0.986592178771, 42.4782892945, 100.0, 42.8571428571, 0.943365, 0.950067, 0.950164),
    ("C", 0, 14, 1.00, 1.0, 13.0, 14.0, 14.0, 0.928207, 0.950000, 0.950000),
    ("D", 220, 16, 0.80, 0.944628743972, 15.235611554, 24.8868778281, 16.1457608629, 0.925024, 0.944928, 0.945039),
)
BLIND_NORMAL_MULTIPLIER = 1.959964
# Smallest detectable effect of a one-sided 5% t test, in standard errors, for a rejection probability of 0.80 (noncentral t): (degrees of freedom, value).
BLIND_SMALLEST_DETECTABLE_EFFECT = ((4, 3.039751), (11.5, 2.646892), (14.2, 2.614093), (30, 2.544536), (1000000, 2.486477))
# Two stories for one observed number D: story A is Normal(0, s^2), story B is Normal(g, s^2 + t^2), G(D) = log10 f_B(D) - log10 f_A(D). Per tuple: s, g, t, x, G(x), the smallest G, the D at which G is smallest, P(G(D) >= G(x)) under story A, and 1 / (1 + 10^(-G(x))).
BLIND_TWO_STORY_CASES = (
    (0.020, 0.030, 0.025, 0.005, -0.3231670887, -0.517023964, -0.0192, 0.4162970973, 0.3221039319),
    (0.010, 0.002, 0.015, 0.012, -0.0100641892, -0.2598020759, -0.0008888888889, 0.1992056248, 0.4942068462),
    (0.015, 0.050, 0.020, 0.060, 3.217763547, -1.579019006, -0.028125, 3.167124184e-05, 0.9993946961),
    (0.050, -0.020, 0.010, 0.030, -0.1391390869, -0.8771056335, 0.5, 0.7257468822, 0.4205832423),
)
# A share from a 0/1 series of n values with correlation r^|i-j| between values i and j. Per tuple: n, number of ones, r, the exact effective number n^2 (1-r)^2 / (n (1-r^2) - 2 r (1-r^n)) with the two ends of the Wilson 95% interval on it, and the large-n effective number n (1-r) / (1+r) with the two ends of the Wilson 95% interval on it.
BLIND_SERIAL_SHARE_CASES = (
    (90, 60, 0.30, 48.819188, 0.526609, 0.782409, 48.461538, 0.526085, 0.782766),
    (50, 6, 0.10, 41.075051, 0.052062, 0.252936, 40.909091, 0.051977, 0.253262),
)
EXPECTED_TOP_HEADINGS = [
    "## 0. Short answers",
    "## 1. What is predicted, and what the score means",
    "## 2. The models and what was fed into them",
    "## 3. Which numbers can be compared with which",
    "## 4. Scores in comparable terms",
    "## 5. The student's guesses, scored",
    "## 6. The student's model, checked",
    "## 7. The course's two-story comparison for the fixed measures",
    "## 8. What limits the confidence beyond sampling error",
    "## 9. Consistency checks on the saved result files",
    "## 10. Figures",
    "## 11. Inputs",
    "## 12. Text offered for the student's write-up",
]
EXPECTED_SUBSECTION_PREFIXES = ["### 2.1 ", "### 2.2 ", "### 2.3 ", "### 2.4 ", "### 4.1 ", "### 4.2 ", "### 5.1 ", "### 5.2 ", "### 5.3 ", "### 6.1 ", "### 6.2 ", "### 6.3 ", "### 6.4 ", "### 9.1 ", "### 12.1", "### 12.2", "### 12.3"]


# ----------------------------------------------------------------------------------------------------------------------
# The SIMULATED fixture
# ----------------------------------------------------------------------------------------------------------------------

def sim_subset_of(label):
    """Primary Taiwan subset of a SIMULATED evaluation label: training companies (`Q3`) are on `open_train`, test-side companies on `tw_test_a`. Pure."""
    return "open_train" if label.startswith("Q3") else "tw_test_a"


def sim_universe(group, step_id, label, view, subset):
    """The plain SIMULATED string that stands in for the company-universe hash of one evaluation cell. Pure."""
    return "SIMULATED_UNIVERSE_%s_%s_%s_%s_%s" % ("A" if group == SIM_GROUP_A else "B", step_id, label, view, subset)


def sim_cell_numbers(step_index, label_index, label, view, subset, group):
    """SIMULATED company counts, Kish count, US weight share and reference scores of one evaluation cell. The Kish counts never exceed the Kish count of two equal-weight classes with the same US share (11.9 for 40 + 6 at share 0.7; 75 for 120 + 30 at share 0.6; 71.4 for 60 + 20 at share 0.4). Under the companion spread model the two references are the same number, as the program's check expects. Pure."""
    later_years_training_companies = label.startswith("Q3")
    if subset == "tw_test_b":
        n_tw, n_us, kish, share = 60, 20, 29.99, 0.4
    elif group == SIM_GROUP_A:
        n_tw, n_us, kish, share = (120, 30, 45.0, 0.6) if later_years_training_companies else (40, 6, 11.5, 0.7)
    else:
        n_tw, n_us, kish, share = (0, 30, 30.0, None) if later_years_training_companies else (0, 6, 5.2, None)
    base = round(0.40 + 0.013 * step_index + 0.007 * label_index + (0.021 if view == "tier1" else 0.0) + (0.05 if group == SIM_GROUP_B else 0.0) + (0.011 if subset == "tw_test_b" else 0.0), 6)
    refs = {PRIMARY: {"null_ref": round(base + 0.06, 6), "intercept": base}, COMPANION: {"null_ref": round(base - 0.03, 6), "intercept": round(base - 0.03, 6)}}
    return {"n_tw": n_tw, "n_us": n_us, "n_companies": n_tw + n_us, "kish": kish, "share": share, "refs": refs}


def sim_paired(delta, se_company, se_time_block, wins, folds=5):
    """One SIMULATED saved paired difference in the form of the step summaries: the effective standard error is the larger of the two, `z_stat` is the difference over it, and the two saved confidences use the normal distribution (written with `math.erfc`, so the fixture needs no scipy). Pure."""
    se_eff = max(se_company, se_time_block)
    z = delta / se_eff
    return {"delta_ipw": delta, "se_company": se_company, "se_time_block": se_time_block, "se_eff": se_eff, "z_stat": z, "two_sided_p": math.erfc(abs(z) / math.sqrt(2.0)), "one_sided_conf_gt0": 0.5 * math.erfc(-z / math.sqrt(2.0)), "tb_fold_wins": wins, "tb_n_folds": folds}


def sim_gain(step_id, step_index, label_index, view, head, entry_index, subset, plant):
    """SIMULATED gain over `null_ref` of one result under one spread model: a planted value on the primary subset, else a small default between -0.005 and +0.005 plus the entry's shift. The US entry without past prices follows `FIXED14` at a distance of 2e-10 in the `tier1` view, so that the two planted constant predictors score almost alike on identical rows. Pure."""
    entry = SIM_ROSTER[entry_index]
    planted = plant.get((step_id, entry["entry_key"], view, head)) if subset != "tw_test_b" else None
    if planted is not None:
        return planted["gain"]
    if entry["entry_key"] == NON_PRICE_B and view == "tier1":
        return sim_gain(step_id, step_index, label_index, view, head, SIM_ENTRY_INDEX[FIXED14], subset, plant) - 2e-10
    default = -0.005 + 0.001 * ((3 * entry_index + 5 * step_index + 7 * VIEWS.index(view) + 2 * mod.HEADS.index(head) + 4 * label_index) % 11)
    return round(default + entry["gain_shift"], 6)


def sim_month_series(step_id, step_index, label, view, head, entry_index, subset, refs, n_companies):
    """SIMULATED month series of one record: 12 months, the reference's monthly score, the model's monthly score (reference plus a difference that is never zero) and the companies per month. A planted series replaces the default on the primary subset. Pure."""
    year = SIM_LABEL_YEAR[label]
    months = ["%d-%02d" % (year, m) for m in range(1, 13)]
    planted = SIM_MONTH_PLANT.get((step_id, SIM_ROSTER[entry_index]["entry_key"], view, head)) if subset != "tw_test_b" else None
    null_ref = [round(refs["null_ref"] + 0.004 * (((i * 5) % 7) - 3), 6) for i in range(12)]
    intercept = [round(v - (refs["null_ref"] - refs["intercept"]), 6) for v in null_ref]
    reference = null_ref if head == PRIMARY else intercept
    diffs = planted["diffs"] if planted else [0.01 * (((i * 3 + entry_index + step_index) % 5) - 1.5) for i in range(12)]
    model = [reference[i] + diffs[i] for i in range(12)]
    counts = list(planted["n_companies"]) if planted else [n_companies] * 12
    if planted:
        for i in planted["missing_model"]:
            model[i] = None
        for i in planted["missing_reference"]:
            if head == PRIMARY:
                null_ref[i] = None
            else:
                intercept[i] = None
    return {"months": months, "ipw_score": model, "null_ref_ipw_score": null_ref, "intercept_only_null_ipw_score": intercept, "n_companies": counts, "min_companies_for_a_value": SIM_MIN_COMPANIES_FOR_A_VALUE}


def sim_result(step_id, step_index, model_cutoff, label, label_index, view, subset, entry_index, plant):
    """One SIMULATED scored result in the structure that `extract_result_records` reads. Internally consistent: score minus `null_ref` equals the paired gain, the `m` part plus the `w` part equals the score, the effective standard error is the larger of the two, and the pooled score is the US-share mixture of the two subgroup scores. Pure."""
    entry = SIM_ROSTER[entry_index]
    cell = sim_cell_numbers(step_index, label_index, label, view, subset, entry["group"])
    universe = sim_universe(entry["group"], step_id, label, view, subset)
    n_rows = cell["n_companies"] * 12
    heads = {}
    for head in mod.HEADS:
        refs = cell["refs"][head]
        planted = plant.get((step_id, entry["entry_key"], view, head)) if subset != "tw_test_b" else None
        gain = sim_gain(step_id, step_index, label_index, view, head, entry_index, subset, plant)
        score = refs["null_ref"] + gain
        se_company = planted["se_company"] if planted else SIM_DEFAULT_SE_COMPANY
        se_time_block = planted["se_time_block"] if planted else SIM_DEFAULT_SE_TIME_BLOCK
        wins = planted["wins"] if planted else 2
        vs_null = sim_paired(score - refs["null_ref"], se_company, se_time_block, wins)
        vs_intercept = sim_paired(score - refs["intercept"], se_company, se_time_block, wins) if head == COMPANION else sim_paired(score - refs["intercept"], SIM_DEFAULT_SE_COMPANY, SIM_DEFAULT_SE_TIME_BLOCK, 3)
        w_part = round(0.6 * score, 6)
        if cell["share"] is None:
            subgroup = {"tw": None, "us": score}
            subgroup_gain = {"tw": None, "us": gain}
        else:
            spread = 0.03 + 0.01 * entry_index
            subgroup = {"tw": score - spread * cell["share"] / (1.0 - cell["share"]), "us": score + spread}
            subgroup_gain = {"tw": round(gain - 0.01, 6), "us": round(gain + 0.004, 6)}
        heads[head] = {
            "ipw_score_option3a": score, "ipw_m_score_option3a": score - w_part, "ipw_w_score_option3a": w_part, "null_ref_ipw_score_option3a": refs["null_ref"], "intercept_only_null_ipw_score_option3a": refs["intercept"],
            "delta_vs_null_ref": score - refs["null_ref"], "vs_null_ref_paired": vs_null, "vs_intercept_only_null_paired": vs_intercept,
            "subgroup_ipw_scores": subgroup, "subgroup_delta_vs_null_ref": subgroup_gain,
            "calibration_pit": {"m95_all": 0.94 - 0.002 * entry_index, "w95_all": 0.93, "m95_us": 0.92, "w95_us": 0.91, "m95_tw": 0.95, "w95_tw": 0.94},
            "w_rmse_pp": 9.5, "month_series": sim_month_series(step_id, step_index, label, view, head, entry_index, subset, refs, cell["n_companies"]),
        }
        if head == PRIMARY:
            heads[head]["entity_universe_sha256"] = universe
    primary_gain = heads[PRIMARY]["delta_vs_null_ref"]
    audit = {"simulated_note": "SIMULATED audit; this text entry is not a feature"}
    if entry["entry_key"] in mod.STUDENT_FIXED_ENTRIES:
        for k, feature in enumerate(entry["features"][model_cutoff]):
            audit[feature] = {"frac_abs_z_gt_3": (0.45, 0.004, None, 0.02)[k % 4], "p99_abs_z": 5.1 - k, "n_obs": n_rows}
    return {
        "simulated_note": "SIMULATED result, written by the unit test", "eval_label": label, "view": view, "tw_test_subset": subset, "group": entry["group"], "side": "SIMULATED_side", "entry_key": entry["entry_key"], "result_id": entry["entry_key"] + "::train_to_" + model_cutoff,
        "origin": entry["origin"], "input_rule": entry["input_rule"], "candidates_include_past_price_inputs": entry["past"], "complexity_rank": entry["rank"], "train_cutoff_month": model_cutoff, "status": "SIMULATED_scored",
        "result_scalars": {"n_companies": cell["n_companies"], "n_tw_companies": cell["n_tw"], "n_us_companies": cell["n_us"], "n_rows": n_rows, "n_eff_kish_3a": cell["kish"], "n_params": entry["n_params"], "feature_count_slot": len(entry["features"][model_cutoff]), "m_mae_pp": 5.0 + 0.1 * entry_index, "m_rmse_pp": 7.0 + 0.1 * entry_index, "w_mae_pp": 6.0 + 0.1 * entry_index, "entity_universe_sha256": universe},
        "pai_secondary_diagnostics": {"w2_w4_decomposed_and_directional": {"delta_ipw_m_vs_null_het": -0.007, "delta_ipw_w_vs_null_het": primary_gain + 0.007, "directional_m_gt_0": {"roc_auc": 0.53, "brier_skill_score": 0.001}}, "w1_conditional_independence": {"abs_r_m_vs_r_z": {"pearson_r": 0.21}, "r_m_vs_r_z": {"pearson_r": -0.03}, "n_pos": n_rows - 5}},
        "scale_heads": heads,
        "w5_2004_extrapolation_audit": audit,
    }


def sim_tables(step_id, results):
    """SIMULATED saved winner tables of one base step, computed from the SIMULATED results: per cell and spread model one table over all candidates and one over the candidates without past-price inputs. The highest score leads; candidates within 0.6745 x 0.012 of it are tied; the tie goes to the lower complexity rank. Each table also holds one comparison without a difference, which the program must skip. Pure."""
    cells = {}
    for res in results:
        cells.setdefault((res["eval_label"], res["view"], res["tw_test_subset"], res["group"]), []).append(res)
    tables = []
    for (label, view, subset, group), members in sorted(cells.items()):
        for head in mod.HEADS:
            for candidate_set, role in (("all_candidates", "pre_registered_winner_table"), ("no_past_price_candidates", "secondary_no_past_price_table")):
                candidates = [r for r in members if candidate_set == "all_candidates" or not r["candidates_include_past_price_inputs"]]
                scores = {r["result_id"]: r["scale_heads"][head]["ipw_score_option3a"] for r in candidates}
                ranks = {r["result_id"]: r["complexity_rank"] for r in candidates}
                leader = max(scores, key=lambda rid: scores[rid])
                comparisons = {"SIMULATED_entry_without_a_difference": {"delta_ipw": None}}
                tied = [leader]
                for rid in sorted(scores):
                    if rid == leader:
                        continue
                    paired = sim_paired(scores[rid] - scores[leader], 0.01, 0.012, 1)
                    paired["inside_50pct_band"] = abs(paired["delta_ipw"]) <= 0.6745 * 0.012
                    if paired["inside_50pct_band"]:
                        tied.append(rid)
                    comparisons[rid] = paired
                winner = min(tied, key=lambda rid: (ranks[rid], rid))
                kish = members[0]["result_scalars"]["n_eff_kish_3a"]
                tables.append({"scale_head": head, "tw_test_subset": subset, "eval_label": label, "view": view, "group": group, "table_role": role, "candidate_set": candidate_set, "n_candidates_compared": len(candidates), "frame_power_label": "established" if kish >= 30 else "not established for the frame", "all_candidates_share_one_universe": True,
                               "g1_19_result": {"winner_model_id": winner, "diagnostic_strictly_highest_model_id": leader, "winner_selection_rule": "SIMULATED rule text", "winner_differs_from_strictly_highest": winner != leader},
                               "paired_vs_raw_leader": {"raw_leader_result_id": leader, "comparisons_candidate_minus_leader": comparisons}})
    if step_id == "S1_OPEN_Q2_18":
        decoy = copy.deepcopy(tables[0])
        decoy["scale_head"] = "SIMULATED_head_not_in_HEADS"
        tables.append(decoy)
    return tables


def sim_variant_delta(entry_index, head):
    """SIMULATED saved difference "2022 variant minus 2018 model" of one entry under one spread model; never zero. Pure."""
    return round(0.004 * (entry_index - 2) + 0.001 * mod.HEADS.index(head) + 0.0005, 6)


def sim_variant_comparisons(step_id, label):
    """SIMULATED saved comparisons "2022 variant minus 2018 model" of step S7 or S8: one item per entry and view with both spread models and one head that is not in `HEADS`, plus two items that the program must skip (an unknown result, a missing difference). Pure."""
    items = []
    for entry_index, entry in enumerate(SIM_ROSTER):
        for view in VIEWS:
            subset = sim_subset_of(label)
            universe = sim_universe(entry["group"], step_id, label, view, subset)
            by_head = {}
            for head in mod.HEADS + ("SIMULATED_head_not_in_HEADS",):
                paired = sim_paired(sim_variant_delta(entry_index, head) if head in mod.HEADS else 0.5, 0.012, 0.01, 3)
                paired["n_common_companies"] = 46
                by_head[head] = {"refit_minus_frozen": paired, "refit_entry_id": entry["entry_key"] + "::train_to_2022-12", "view": view, "entity_universe_sha256": universe, "eval_quadrant": label}
            items.append({"simulated_note": "SIMULATED", "by_scale_head": by_head})
    items.append({"by_scale_head": {PRIMARY: {"refit_minus_frozen": sim_paired(0.5, 0.01, 0.01, 5), "refit_entry_id": "SIMULATED_unknown_result", "view": "h1", "entity_universe_sha256": "SIMULATED_UNIVERSE_unknown", "eval_quadrant": label}}})
    items.append({"by_scale_head": {PRIMARY: {"refit_minus_frozen": {"delta_ipw": None}, "refit_entry_id": FIXED8 + "::train_to_2022-12", "view": "h1", "entity_universe_sha256": sim_universe(SIM_GROUP_A, step_id, label, "h1", sim_subset_of(label)), "eval_quadrant": label}}})
    return items


def sim_fingerprints(cutoff):
    """SIMULATED model fingerprints of one training cutoff: one per entry and view, with the planted spreads of the predictions. Pure."""
    rows = []
    for entry in SIM_ROSTER:
        for view in VIEWS:
            key = (entry["entry_key"], view, cutoff)
            sd_m, sd_z = SIM_CONSTANT_MODELS.get(key, SIM_NEAR_CONSTANT_MODELS.get(key, (0.012, 0.2)))
            network = entry["entry_key"].endswith("cell46_tanh_128")
            rows.append({"entry_key": entry["entry_key"], "view": view, "train_cutoff_month": cutoff, "result_id": entry["entry_key"] + "::train_to_" + cutoff, "features": list(entry["features"][cutoff]), "n_params": entry["n_params"], "n_train_rows": 12000 if cutoff == "2018-12" else 15000, "fixed_m_df": 4.5,
                         "best_hparams": {"l2_weight_decay": 10.0 if key in SIM_CONSTANT_MODELS else 0.1, "gate_tail_probability": 0.05} if network else {"ridge_alpha": 1.0}, "inner_cv_kind": "tb", "train_pred_m_sd": sd_m, "train_pred_z_sd": sd_z, "is_refit_variant": cutoff == "2022-12"})
    return rows


def sim_q1_training_row(entry_index, view):
    """SIMULATED cross-validation row of one entry and view in the structure that `extract_training_side` reads. Pure."""
    entry = SIM_ROSTER[entry_index]
    v = VIEWS.index(view)
    splits = {}
    for split, shift, se, rate in (("cs", 0.0, 0.012, 0.35), ("tb", -0.008, 0.015, 0.42)):
        heads = {}
        for h, head in enumerate(mod.HEADS):
            gain = round(0.03 + 0.004 * entry_index + 0.002 * v + 0.01 * h + shift, 6)
            heads[head] = {"delta_vs_null": gain, "se_vs_null": se, "ipw_score": round(0.4 + gain, 6), "null_base_ipw_score": 0.4}
        splits[split] = {"scale_heads": heads, "mean_gate_trigger_rate": round(rate + 0.01 * entry_index, 6)}
    if entry["entry_key"] == FIXED8 and view == "h1":
        deciding = {PRIMARY: {"binding_split_vs_null": "cs"}, COMPANION: {"binding_split_vs_null": "tb"}}
    elif entry["entry_key"] == FIXED8:
        deciding = {}
    else:
        deciding = {PRIMARY: {"binding_split_vs_null": "cs"}, COMPANION: {"binding_split_vs_null": "cs"}}
    return {"entry_id": entry["entry_key"], "n_companies": 150, "n_rows": 18000, "splits": splits, "deciding_min_cs_tb": deciding}


def sim_expected_training_split(entry_key, view, head, set_kind):
    """The training split that the program's docstring assigns to a two-story row, read off the SIMULATED `deciding_min_cs_tb` entries of `sim_q1_training_row`. Pure."""
    if set_kind == "Q2":
        return "cs"
    if set_kind == "Q3":
        return "tb"
    if entry_key == FIXED8:
        return ("cs" if head == PRIMARY else "tb") if view == "h1" else "tb"
    return "cs"


def sim_stage5_report_text():
    """SIMULATED Stage 5 report text with the two dictionary headings. The feature table holds 4 rows of 4 cells (one names two codes, one names a code outside the roster) and 1 row whose cell holds a pipe (5 cells: dropped); a paragraph ends it, and the table after the paragraph must not be read. The model table holds 3 rows of 3 cells (one for an entry outside the roster) and 1 row of 2 cells (dropped). Pure."""
    return "\n".join([
        "# SIMULATED Stage 5 report (made up by the unit test; no real text)",
        "",
        "A SIMULATED line that mentions %s in its middle and is not the heading." % mod.STAGE5_FEATURE_DICTIONARY_HEADING,
        "",
        mod.STAGE5_FEATURE_DICTIONARY_HEADING + " (SIMULATED)",
        "",
        "SIMULATED paragraph between the heading and the table.",
        "",
        "| Feature code | Meaning (SIMULATED) | Unit | Source (SIMULATED) |",
        "| :- | :- | :- | :- |",
        "| `imf_real_gdp_growth` | SIMULATED meaning one | % | SIMULATED source |",
        "| `home_m2_12m_pct`, `share_issuance_12m` | SIMULATED meaning shared by two codes | % | SIMULATED source |",
        "| `epu_global_index` | SIMULATED meaning with a | pipe inside | index | SIMULATED source |",
        "| `feature_not_in_the_roster` | SIMULATED | none | SIMULATED |",
        "",
        "SIMULATED paragraph after the table.",
        "",
        "| Feature code | Meaning (SIMULATED) | Unit | Source (SIMULATED) |",
        "| :- | :- | :- | :- |",
        "| `operating_margin` | SIMULATED row of a later table that must not be read | ratio | SIMULATED |",
        "",
        mod.STAGE5_MODEL_DICTIONARY_HEADING + " (SIMULATED)",
        "",
        "| Author (SIMULATED) | Entry | Architecture (SIMULATED) |",
        "| :- | :- | :- |",
        "| SIMULATED student | `%s` | SIMULATED architecture text one |" % FIXED8,
        "| SIMULATED AI | `%s` | SIMULATED architecture text two |" % PAST_PRICE_B,
        "| SIMULATED | `entry_not_in_the_roster` | SIMULATED |",
        "| SIMULATED row with two cells | `%s` |" % FIXED14,
        "",
        "### 4.0 SIMULATED later section",
        "",
    ]) + "\n"


def sim_ledger_text(events=SIM_LEDGER_EVENTS):
    """SIMULATED opening ledger as tab-separated text with one row per event name. Pure."""
    lines = ["row\ttimestamp\tevent_type\tnote"]
    for i, event in enumerate(events, start=1):
        lines.append("%d\tSIMULATED-TIME-%02d\t%s\tSIMULATED" % (i, i, event))
    return "\n".join(lines) + "\n"


def build_sim_inputs(plant=None):
    """Builds every SIMULATED input object that `load_inputs` reads: `{"json": {file name: object}, "ledger_text": text, "stage5_report_text": text}`. `plant` replaces `SIM_PLANT`. Nothing is written to disk here. Pure."""
    plant = SIM_PLANT if plant is None else plant
    files = {}
    names = dict(mod.STEP_SUMMARY_FILES)
    for step_index, (step_id, model_cutoff, labels) in enumerate(SIM_STEPS):
        results = []
        evaluation_sets = []
        for label_index, label in enumerate(labels):
            subset = sim_subset_of(label)
            for view in VIEWS:
                kind = "Q4" if label.endswith("Q4_22") else ("Q3" if label.endswith("Q3_22") else label)
                evaluation_sets.append({"eval_label": label, "view": view, "tw_test_subset": subset, "row_keys_sha256": "SIMULATED_ROW_KEYS_%s_%s_%s" % (kind, view, subset)})
                for entry_index in range(len(SIM_ROSTER)):
                    results.append(sim_result(step_id, step_index, model_cutoff, label, label_index, view, subset, entry_index, plant))
        if step_id == "S2_OPEN_Q4_18":
            for entry_index, entry in enumerate(SIM_ROSTER):
                if entry["group"] == SIM_GROUP_A:
                    results.append(sim_result(step_id, step_index, model_cutoff, "Q4_18", 0, "h1", "tw_test_b", entry_index, plant))
        summary = {"simulated_note": "SIMULATED step summary, written by the unit test", "step_id": step_id, "model_cutoff": model_cutoff, "results": results, "evaluation_sets": {str(i): e for i, e in enumerate(evaluation_sets)} if step_id == mod.SLICE_STEP else evaluation_sets}
        if step_id in mod.BASE_STEPS:
            summary["tables"] = sim_tables(step_id, results)
        if step_id in ("S7_OPEN_Q4_22", "S8_OPEN_Q3_22"):
            summary["comparisons_2022_variant_vs_2018_model"] = sim_variant_comparisons(step_id, labels[0])
        files[names[step_id]] = summary
    files[mod.S5_FILE] = {"simulated_note": "SIMULATED S5 summary", "model_cutoff": "2022-12", "model_fingerprints": sim_fingerprints("2022-12")}
    files[mod.LOCK_FILE] = {"simulated_note": "SIMULATED roster lock", "python_version": "3.14.10", "library_versions": {"numpy": "SIMULATED-1", "scipy": "SIMULATED-2"}, "model_fingerprints": {"%s|%s" % (fp["result_id"], fp["view"]): fp for fp in sim_fingerprints("2018-12")}}
    groups = {}
    for group in (SIM_GROUP_A, SIM_GROUP_B):
        groups[group] = {"simulated_note": "SIMULATED text entry that is not a view"}
        for view in VIEWS:
            groups[group][view] = {"leaderboard_sorted_by_min_cs_tb_d4c_het": [sim_q1_training_row(i, view) for i, e in enumerate(SIM_ROSTER) if e["group"] == group]}
    card_rows = [{"family": "SIMULATED_family_%d" % (i + 1), "student_prior_g1_25": prior, "h1_verdict_het_bh": a, "h1_verdict_homo_bh": b, "tier1_verdict_het_bh": c, "tier1_verdict_homo_bh": d} for i, (prior, a, b, c, d) in enumerate(SIM_SCORECARD_ROWS)]
    files[mod.Q1_18_FILE] = {"simulated_note": "SIMULATED Q1_18 comparison", "groups": groups, "stage5_24family_summary": {"g1_25_pretest_prior_scorecard": {"rows": card_rows, "total_families": 8, "student_yes_count": 4, "student_no_count": 3, "aligned_count_het_any_view": 5, "aligned_count_homo_any_view": 6}}}
    files[mod.STAGE5_FILE] = {"simulated_note": "SIMULATED Stage 5 summary", "controls_summary": copy.deepcopy(SIM_THRESHOLDS)}
    return {"json": files, "ledger_text": sim_ledger_text(), "stage5_report_text": sim_stage5_report_text()}


def write_sim_inputs(folder, sim):
    """Writes the SIMULATED inputs into new sub-folders of the temporary `folder`. Returns (snapshots directory, path of the SIMULATED Stage 5 report) as text."""
    snapshots = Path(folder) / "SIMULATED snapshots"
    snapshots.mkdir(parents=True, exist_ok=False)
    for name, obj in sim["json"].items():
        (snapshots / name).write_text(json.dumps(obj, sort_keys=True, indent=1, allow_nan=False) + "\n", encoding="utf-8")
    (snapshots / mod.LEDGER_FILE).write_text(sim["ledger_text"], encoding="utf-8")
    report = Path(folder) / "SIMULATED data analysis" / mod.STAGE5_REPORT_NAME
    report.parent.mkdir(parents=True, exist_ok=False)
    report.write_text(sim["stage5_report_text"], encoding="utf-8")
    return str(snapshots), str(report)


def summary_of(sim, with_stage5_report=True):
    """Writes the SIMULATED inputs into a temporary directory, loads them with `load_inputs` and returns (loaded, summary)."""
    with tempfile.TemporaryDirectory() as tmp:
        snapshots, report = write_sim_inputs(tmp, sim)
        loaded = mod.load_inputs(snapshots, report if with_stage5_report else None)
    return loaded, mod.build_summary(loaded)


@functools.cache
def baseline():
    """The consistent SIMULATED fixture, its loaded form and its summary, computed once per test run. Returns (sim, loaded, summary); the tests read them and never change them."""
    sim = build_sim_inputs()
    loaded, summary = summary_of(sim)
    return sim, loaded, summary


def sim_result_in(sim, step_id, eval_label, entry_key, view, subset=None):
    """Returns the SIMULATED result dict (inside `sim`, so a test can change it) of one step, label, entry, view and Taiwan subset."""
    subset = sim_subset_of(eval_label) if subset is None else subset
    for res in sim["json"][dict(mod.STEP_SUMMARY_FILES)[step_id]]["results"]:
        if (res["eval_label"], res["entry_key"], res["view"], res["tw_test_subset"]) == (eval_label, entry_key, view, subset):
            return res
    raise KeyError((step_id, eval_label, entry_key, view, subset))


def failing_checks_of(sim):
    """Returns (set of the names of the consistency checks that do not pass, the dict of all checks) for SIMULATED inputs, through `load_inputs` and `build_summary`."""
    _, summary = summary_of(sim)
    checks = summary["consistency_checks"]
    return {name for name, chk in checks.items() if not chk["passes"]}, checks


def evidence_row(summary, step_id, entry_key, view, head):
    """Returns the one row of the fixed-measure evidence family for a step, entry, view and spread model."""
    rows = [r for r in summary["student_measure_evidence"]["rows"] if (r["step_id"], r["entry_key"], r["view"], r["head"]) == (step_id, entry_key, view, head)]
    if len(rows) != 1:
        raise AssertionError("expected one evidence row, found %d" % len(rows))
    return rows[0]


def cell_of(summary, step_id, eval_label, view, subset, group, head):
    """Returns the one evaluation cell of the summary with the given key."""
    cells = [c for c in summary["cells"] if (c["step_id"], c["eval_label"], c["view"], c["tw_test_subset"], c["group"], c["head"]) == (step_id, eval_label, view, subset, group, head)]
    if len(cells) != 1:
        raise AssertionError("expected one cell, found %d" % len(cells))
    return cells[0]


# ----------------------------------------------------------------------------------------------------------------------
# Independent oracles
# ----------------------------------------------------------------------------------------------------------------------

def two_class_weights(n_tw, n_us, share_us):
    """The explicit list of normalized company weights of two equal-weight classes. With one market absent the other carries all the weight. Pure."""
    if n_tw > 0 and n_us > 0:
        return [(1.0 - share_us) / n_tw] * n_tw + [share_us / n_us] * n_us
    n = n_tw + n_us
    return [1.0 / n] * n


def brute_satterthwaite(weights):
    """(sum a^2)^2 / sum a^4 over an explicit list of weights. Pure."""
    return sum(a ** 2 for a in weights) ** 2 / sum(a ** 4 for a in weights)


def brute_kish(weights):
    """1 / sum a^2 over an explicit list of normalized weights. Pure."""
    return 1.0 / sum(a ** 2 for a in weights)


def matrix_df(classes):
    """tr(Q)^2 / tr(Q Q) with the explicit matrices a = vector of weights, B = I - 1 a', D = diag(a^2), Q = B' D B. Pure."""
    a = np.concatenate([np.full(int(n), float(w)) for n, w in classes])
    n = a.size
    b = np.eye(n) - np.outer(np.ones(n), a)
    q = b.T @ np.diag(a ** 2) @ b
    return float(np.trace(q) ** 2 / np.trace(q @ q))


def oracle_less_certain(delta, methods, delta_min):
    """The "less certain of the two" results for a list of (name, standard error, degrees of freedom), from scipy calls made one method at a time: `t.interval` for the 95% interval, `t.isf` for the one-sided bounds, `t.cdf` for the confidences. Pure."""
    conf0 = [float(st.t.cdf(delta / se, df)) for _, se, df in methods]
    confd = [float(st.t.cdf((delta - delta_min) / se, df)) for _, se, df in methods] if delta_min is not None else []
    intervals = [(st.t.interval(0.95, df, loc=delta, scale=se), name) for name, se, df in methods]
    widest = max(intervals, key=lambda item: item[0][1] - item[0][0])
    half90 = max(float(st.t.isf(0.05, df)) * se for _, se, df in methods)
    return {
        "conf_gain_above_zero": min(conf0, key=lambda c: abs(c - 0.5)),
        "conf_gain_above_delta_min": min(confd, key=lambda c: abs(c - 0.5)) if confd else None,
        "p_two_sided": max(float(2.0 * st.t.sf(abs(delta) / se, df)) for _, se, df in methods),
        "ci95_low": float(widest[0][0]), "ci95_high": float(widest[0][1]), "binding_for_ci95": widest[1],
        "lower_one_sided_95": delta - half90, "upper_one_sided_95": delta + half90,
        "normal_conf": float(st.norm.cdf(delta / max(se for _, se, _ in methods))),
    }


def oracle_failure_stats(model, reference, guess):
    """Independent computation of the failure-month statistics from two month series: counts with numpy, the lag-1 autocorrelation as sum of products of neighbouring deviations over the sum of squared deviations, the tail probability as an explicit sum of binomial terms with the exact `floor` of the docstring (`fractions.Fraction`). Pure."""
    diffs = [a - b for a, b in zip(model, reference) if a is not None and b is not None]
    n = len(diffs)
    x = np.array([1.0 if d < 0 else 0.0 for d in diffs])
    k = int(x.sum())
    r1 = None
    if n >= 3:
        c = x - x.mean()
        if float(np.sum(c * c)) > 0:
            r1 = float(np.sum(c[:-1] * c[1:]) / np.sum(c * c))
    n_eff = float(n)
    if r1 is not None and r1 > 0:
        n_eff = max(2.0, n * (1.0 - r1) / (1.0 + r1))
    n_int = max(1, int(math.floor(n_eff)))
    k_int = (Fraction(k, n) * n_int).__floor__()
    tail = sum(math.comb(n_int, j) * guess ** j * (1.0 - guess) ** (n_int - j) for j in range(k_int, n_int + 1))
    return {"n": n, "k": k, "share": k / n, "r1": r1, "n_eff": n_eff, "n_int": n_int, "k_int": k_int, "tail": tail, "mean": float(np.mean(diffs)), "median": float(np.median(diffs))}


def two_weight_classes(n1, n2, u):
    """The list of (number of observations, weight of each) for two classes of which the first shares the weight 1 - u equally and the second shares u equally; a class without observations is left out. Pure."""
    return [(n, w) for n, w in ((n1, (1.0 - u) / n1 if n1 else 0.0), (n2, u / n2 if n2 else 0.0)) if n > 0]


def matrix_expected_ratio(classes):
    """E[V] / Var(d_bar) for V = n / (n - 1) * sum a_i^2 (d_i - d_bar)^2 and d_bar = sum a_i d_i with independent d_i of one variance, from explicit numpy matrices: V = n / (n - 1) * d'Qd with Q = B'DB, B = I - 1a', D = diag(a^2); B1 = 0, so E[d'Qd] = variance * tr(Q), and Var(d_bar) = variance * sum a_i^2. Pure."""
    a = np.concatenate([np.full(int(n), float(w)) for n, w in classes if int(n) > 0])
    n = a.size
    b = np.eye(n) - np.outer(np.ones(n), a)
    q = b.T @ np.diag(a ** 2) @ b
    return float(n / (n - 1.0) * np.trace(q) / np.sum(a ** 2))


@functools.cache
def oracle_company_se_factor(n_tw, n_us, share_us):
    """1 / sqrt(expected ratio) from the explicit matrices of `matrix_expected_ratio` for two weight classes; 1 when a market is absent. Computed once per shape. Pure."""
    if not (n_tw > 0 and n_us > 0):
        return 1.0
    return 1.0 / math.sqrt(matrix_expected_ratio(two_weight_classes(n_tw, n_us, share_us)))


def simulated_weighted_mean_draws(classes, multipliers, n_draws, seed, chunk=20000):
    """SIMULATED draws with a fixed seed, in chunks of at most `chunk` rows so that memory stays bounded: independent standard-normal d_i (true mean 0), d_bar = sum a_i d_i, V = n / (n - 1) * sum a_i^2 (d_i - d_bar)^2. Returns (list with the share of draws in which |d_bar| <= multiplier * sqrt(V), one per multiplier; mean of V; mean of d_bar^2; number of draws)."""
    a = np.concatenate([np.full(int(n), float(w)) for n, w in classes if int(n) > 0])
    n = a.size
    rng = np.random.default_rng(seed)
    inside = [0] * len(multipliers)
    sum_v = 0.0
    sum_mean_squared = 0.0
    done = 0
    while done < n_draws:
        rows = min(chunk, n_draws - done)
        d = rng.standard_normal((rows, n))
        d_bar = d @ a
        v = n / (n - 1.0) * ((d - d_bar[:, None]) ** 2 @ (a ** 2))
        for i, multiplier in enumerate(multipliers):
            inside[i] += int(np.sum(np.abs(d_bar) <= multiplier * np.sqrt(v)))
        sum_v += float(np.sum(v))
        sum_mean_squared += float(np.sum(d_bar ** 2))
        done += rows
    return [count / n_draws for count in inside], sum_v / n_draws, sum_mean_squared / n_draws, n_draws


def oracle_guess_status(share, upper_end, constant_predictor, guessed=0.10):
    """What the months below the reference say about the guess of at most `guessed` failure months, written from the rule in the program's docstrings (module docstring, item 6): a constant predictor tests nothing; confirmed only when the upper end of the 95% interval of the share is at most the guessed share; a share at most the guessed share whose interval reaches above holds for the counted months only; a share above it, or no share, leaves the guess undecided. The tests call it only with an upper end that is present. Pure."""
    if constant_predictor:
        return STATUS_CONSTANT
    if share is None or share > guessed:
        return STATUS_UNDECIDED
    return STATUS_CONFIRMED if upper_end <= guessed else STATUS_IN_SAMPLE


def oracle_longest_run_above(months, model, reference):
    """Brute force over every window of consecutive months: the longest window in which every month has both values and the model's is above the reference's; of two windows of the same length the earlier one. Returns {"first_month", "last_month", "n_months"} or None. Pure."""
    above = [a is not None and b is not None and a > b for a, b in zip(model, reference)]
    best = None
    for start in range(len(above)):
        for end in range(start, len(above)):
            if all(above[start:end + 1]) and (best is None or end - start + 1 > best[1]):
                best = (start, end - start + 1)
    if best is None:
        return None
    return {"first_month": months[best[0]], "last_month": months[best[0] + best[1] - 1], "n_months": best[1]}


def statsmodels_wilson(share, n_eff):
    """Wilson 95% interval of a share on a possibly fractional effective number, from `statsmodels.stats.proportion.proportion_confint` called with the count `share * n_eff`; clipped to [0, 1] as the program's docstring states its bounds. Pure."""
    low, high = proportion_confint(share * n_eff, n_eff, alpha=0.05, method="wilson")
    return max(0.0, float(low)), min(1.0, float(high))


FAILURE_MONTH_WORD = re.compile(r"failure[ -]months?", re.IGNORECASE)
# The only kinds of clause in which the words "failure month" may stand since 2026-12-21: the student's definition, the student's guess, and the statements that the months below the reference bound the failure months from above. A clause is the text between sentence ends, semicolons, table bars and line ends.
ALLOWED_FAILURE_MONTH_CLAUSES = tuple(re.compile(p) for p in (
    re.escape(STUDENT_DEFINITION_TEXT[:-1]),
    r"defines a failure month as a month in which none of the selected measures",
    r"definition of a failure month",
    r"\"failure month\" has the student's definition",
    r"Guess: failure months are outliers",
    r"guess was that failure months are outliers",
    r"guess of at most 10% failure months",
    r"failure-month guess",
    r"failure months are (therefore )?among (the|those)\b",
    r"upper bound on the (share of )?failure months",
    r"failure months in this definition cannot be counted",
    r"counts no failure month",
    r"Until 2026-12-21 this report called a month below the reference a \"failure month\"",
))
FAILED_IN_SO_MANY_MONTHS = re.compile(r"\bfail(?:s|ed)? in\b", re.IGNORECASE)


def clauses_that_misuse_failure_month(text):
    """Returns the clauses of `text` in which the words "failure month" still stand after every passage of an allowed kind (`ALLOWED_FAILURE_MONTH_CLAUSES`) is taken out of the clause, and the clauses that say that something "failed in" so many months (the wording of the program before 2026-12-21 for months below the reference). So a clause that holds an allowed passage and goes on to use the words in another way is returned too. An empty list means: no clause calls a month below the reference a failure month. Pure."""
    found = []
    for clause in re.split(r"(?<=[.;?!])[\"*)\]]*\s+|\||\n", text):
        rest = clause
        for allowed in ALLOWED_FAILURE_MONTH_CLAUSES:
            rest = allowed.sub(" ", rest)
        if FAILURE_MONTH_WORD.search(rest) or FAILED_IN_SO_MANY_MONTHS.search(clause):
            found.append(clause.strip())
    return found


def planted_summary():
    """A deep copy of the summary of the consistent SIMULATED fixture, for a test to plant one condition in; the fixture's own summary is never changed."""
    return copy.deepcopy(baseline()[2])


def lines_text(lines):
    """Joins the Markdown lines that a render function returned. Pure."""
    return "\n".join(lines)


def writeup_text_of(summary):
    """All paragraphs that `build_writeup_text` offers for a summary, joined by blank lines in the order of the three places. Returns (text, dict of the three lists)."""
    offered = mod.build_writeup_text(summary)
    return "\n\n".join(p for key in ("the_test", "results", "how_sure") for p in offered[key]), offered


def primary_board_of(summary, head):
    """The leaderboard of the primary slot under one spread model (inside `summary`, so a test can change it)."""
    boards = [b for b in summary["leaderboards"] if b["head"] == head and all(b[k] == v for k, v in SIM_PRIMARY_SLOT.items())]
    if len(boards) != 1:
        raise AssertionError("expected one primary board, found %d" % len(boards))
    return boards[0]


def board_entry_of(summary, head, entry_key):
    """The entry of one roster entry on the leaderboard of the primary slot (inside `summary`)."""
    entries = [e for e in primary_board_of(summary, head)["entries"] if e["entry_key"] == entry_key]
    if len(entries) != 1:
        raise AssertionError("expected one board entry, found %d" % len(entries))
    return entries[0]


def primary_cell_of(summary, head):
    """The evaluation cell of the primary slot under one spread model (inside `summary`)."""
    return cell_of(summary, SIM_PRIMARY_SLOT["step_id"], "Q4_18", SIM_PRIMARY_SLOT["view"], SIM_PRIMARY_SLOT["tw_test_subset"], SIM_PRIMARY_SLOT["group"], head)


def months_row_of(summary, head, entry_key=FIXED8, step_id="S2_OPEN_Q4_18", view="h1"):
    """The row of `months_below_reference` of one entry, step, view and spread model (inside `summary`)."""
    rows = [r for r in summary["months_below_reference"] if (r["step_id"], r["entry_key"], r["view"], r["head"]) == (step_id, entry_key, view, head)]
    if len(rows) != 1:
        raise AssertionError("expected one row of months below the reference, found %d" % len(rows))
    return rows[0]


def primary_evidence_rows_of(summary):
    """The two rows of the evidence family of the 8-fixed-measures entry on the primary slot, keyed by spread model (inside `summary`)."""
    return {head: evidence_row(summary, SIM_PRIMARY_SLOT["step_id"], FIXED8, SIM_PRIMARY_SLOT["view"], head) for head in mod.HEADS}


def plant_months_below(row, n_months, n_below):
    """Plants SIMULATED counts into one row of `months_below_reference`, consistently: the share, the Wilson 95% interval on `n_months` (statsmodels) and the status of the guess from `oracle_guess_status`. Returns the planted status."""
    share = n_below / n_months
    low, high = statsmodels_wilson(share, float(n_months))
    status = oracle_guess_status(share, high, row["constant_predictor"])
    row.update({"n_months": n_months, "n_months_below_reference": n_below, "share_below_reference": share, "n_eff_months": float(n_months), "wilson95_low": low, "wilson95_high": high, "guess_of_at_most_10pct_failure_months": status})
    return status


def plant_recurrent_model(summary, gain=0.12, low=0.05, high=0.19):
    """Plants a SIMULATED entry with the program's key of the AI's recurrent model on top of both leaderboards of the primary slot (a copy of the entry with past prices with another key, gain and interval), and makes the saved winner tables over all candidates of the primary slot name it as the highest-scoring entry under the candidate-set name that `build_writeup_text` looks for. Returns nothing; `summary` is changed in place."""
    for head in mod.HEADS:
        board = primary_board_of(summary, head)
        entry = copy.deepcopy(board_entry_of(summary, head, PAST_PRICE_A))
        entry["entry_key"] = mod.GRU_ENTRY
        entry["gain_over_reference"] = gain
        entry["ipw_score"] = max(e["ipw_score"] for e in board["entries"]) + 0.01
        entry["inference"].update({"delta": gain, "ci95_low": low, "ci95_high": high})
        board["entries"].insert(0, entry)
        for table in summary["winner_tables"]:
            if table["head"] == head and table["candidate_set"] == "all_candidates" and all(table[k] == v for k, v in SIM_PRIMARY_SLOT.items()):
                table["candidate_set"] = "all_entries_of_group"
                table["highest_scoring_entry_key"] = mod.GRU_ENTRY


def walk_keys(obj):
    """Yields every dict key at any depth of a JSON-like object. Pure."""
    if isinstance(obj, dict):
        for key, value in obj.items():
            yield key
            yield from walk_keys(value)
    elif isinstance(obj, (list, tuple)):
        for value in obj:
            yield from walk_keys(value)


class SimClockModule:
    """SIMULATED stand-in for the `datetime` module as `main` uses it: `datetime.datetime.now(tz)` returns one fixed made-up time (2 January of the given year, 03:04:05 UTC)."""

    def __init__(self, year):
        fixed = datetime.datetime(year, 1, 2, 3, 4, 5, tzinfo=datetime.timezone.utc)

        class FixedDatetime(datetime.datetime):
            @classmethod
            def now(cls, tz=None):
                return fixed

        self.datetime = FixedDatetime
        self.timezone = datetime.timezone


def run_main(argv, clock_year=None):
    """Calls `mod.main(argv)` with captured standard output and, when `clock_year` is given, with the SIMULATED clock. Returns (exit code, captured text)."""
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        if clock_year is None:
            code = mod.main(argv)
        else:
            with mock.patch.object(mod, "datetime", SimClockModule(clock_year)):
                code = mod.main(argv)
    return code, buffer.getvalue()


def main_arguments(tmp, snapshots, stage5_report):
    """The five path arguments of `main`, all inside the temporary directory `tmp`. Returns (argument list, dict of the output paths). Pure."""
    out = {"json": Path(tmp) / "SIMULATED out" / mod.OUT_JSON_NAME, "report": Path(tmp) / "SIMULATED out" / mod.OUT_REPORT_NAME, "figures": Path(tmp) / "SIMULATED figures"}
    return ["--snapshots-dir", snapshots, "--stage5-report", stage5_report, "--out-json", str(out["json"]), "--out-report", str(out["report"]), "--figures-dir", str(out["figures"])], out


# ----------------------------------------------------------------------------------------------------------------------
# A. The pure statistics functions
# ----------------------------------------------------------------------------------------------------------------------

class PureStatisticsTests(unittest.TestCase):
    """SIMULATED inputs only; each oracle is named in the test that uses it."""

    def test_us_weight_share_solves_the_mixture_equation(self):
        """SIMULATED scores. Hand calculation: pooled 0.75, Taiwan 0.4, US 0.9: u = (0.75 - 0.4) / (0.9 - 0.4) = 0.35 / 0.5 = 0.7."""
        self.assertAlmostEqual(mod.us_weight_share_from_subgroup_scores(0.75, 0.4, 0.9), 0.7, delta=1e-12)
        for u in (0.0, 0.25, 0.9, 1.0):
            tw, us = -0.3, 0.8
            self.assertAlmostEqual(mod.us_weight_share_from_subgroup_scores(u * us + (1.0 - u) * tw, tw, us), u, delta=1e-12)
        # A pooled score outside the two subgroup scores gives a share outside [0, 1]; the function does not clip it: (1.0 - 0.4) / 0.5 = 1.2.
        self.assertAlmostEqual(mod.us_weight_share_from_subgroup_scores(1.0, 0.4, 0.9), 1.2, delta=1e-12)

    def test_us_weight_share_returns_none_for_missing_or_too_close_scores(self):
        """SIMULATED scores. A missing input or two subgroup scores closer than `min_gap` give None; a gap of exactly `min_gap` is solved."""
        self.assertIsNone(mod.us_weight_share_from_subgroup_scores(None, 0.4, 0.9))
        self.assertIsNone(mod.us_weight_share_from_subgroup_scores(0.75, None, 0.9))
        self.assertIsNone(mod.us_weight_share_from_subgroup_scores(0.75, 0.4, None))
        self.assertIsNone(mod.us_weight_share_from_subgroup_scores(0.5, 0.5, 0.5 + 5e-7))
        self.assertIsNone(mod.us_weight_share_from_subgroup_scores(0.5, 0.5, 0.5))
        self.assertIsNotNone(mod.us_weight_share_from_subgroup_scores(0.5, 0.5, 0.5 + 5e-7, min_gap=1e-8))
        self.assertIsNone(mod.us_weight_share_from_subgroup_scores(0.6, 0.5, 0.74, min_gap=0.25))
        # 0.75 - 0.5 is exactly 0.25 in binary: not closer than `min_gap`, so (0.625 - 0.5) / 0.25 = 0.5.
        self.assertEqual(mod.us_weight_share_from_subgroup_scores(0.625, 0.5, 0.75, min_gap=0.25), 0.5)

    def test_satterthwaite_terms_two_class_equals_brute_force_over_explicit_weights(self):
        """SIMULATED counts and shares. Oracle: (sum a^2)^2 / sum a^4 over the explicit list of weights."""
        for n_tw, n_us, share in ((7, 3, 0.6), (40, 6, 0.7), (1, 1, 0.9), (5, 9, 0.2), (120, 30, 0.6)):
            self.assertAlmostEqual(mod.satterthwaite_terms_two_class(n_tw, n_us, share), brute_satterthwaite(two_class_weights(n_tw, n_us, share)), delta=1e-9, msg=str((n_tw, n_us, share)))

    def test_satterthwaite_terms_two_class_equal_weights_absent_market_and_no_companies(self):
        """SIMULATED counts. With all weights equal (US share = n_us / n) the number is n; with one market absent it is the count of the other, whatever share is passed; with no companies it raises ValueError."""
        for n_tw, n_us in ((7, 3), (40, 6), (1, 1)):
            self.assertAlmostEqual(mod.satterthwaite_terms_two_class(n_tw, n_us, n_us / (n_tw + n_us)), n_tw + n_us, delta=1e-9)
        self.assertAlmostEqual(mod.satterthwaite_terms_two_class(0, 6, 0.3), 6.0, delta=1e-12)
        self.assertAlmostEqual(mod.satterthwaite_terms_two_class(0, 6, None), 6.0, delta=1e-12)
        self.assertAlmostEqual(mod.satterthwaite_terms_two_class(8, 0, 0.3), 8.0, delta=1e-12)
        self.assertAlmostEqual(mod.satterthwaite_terms_two_class(8, 0, None), 8.0, delta=1e-12)
        with self.assertRaises(ValueError):
            mod.satterthwaite_terms_two_class(0, 0, 0.5)

    def test_kish_two_class_equals_brute_force_over_explicit_weights(self):
        """SIMULATED counts and shares. Oracle: 1 / sum a^2 over the explicit list of weights; with equal weights it is n."""
        for n_tw, n_us, share in ((7, 3, 0.6), (40, 6, 0.7), (1, 1, 0.9), (5, 9, 0.2), (60, 20, 0.4)):
            self.assertAlmostEqual(mod.kish_two_class(n_tw, n_us, share), brute_kish(two_class_weights(n_tw, n_us, share)), delta=1e-9, msg=str((n_tw, n_us, share)))
        self.assertAlmostEqual(mod.kish_two_class(7, 3, 0.3), 10.0, delta=1e-9)
        self.assertAlmostEqual(mod.kish_two_class(0, 6, 0.3), 6.0, delta=1e-12)
        self.assertAlmostEqual(mod.kish_two_class(8, 0, None), 8.0, delta=1e-12)
        # Hand calculation for 60 + 20 at US share 0.4: a_us = 0.02, a_tw = 0.01; sum a^2 = 20 * 0.0004 + 60 * 0.0001 = 0.014; 1 / 0.014 = 71.43.
        self.assertAlmostEqual(mod.kish_two_class(60, 20, 0.4), 1.0 / 0.014, delta=1e-9)

    def test_kish_two_class_without_a_company_raises_value_error(self):
        """Without a company (both counts zero, or not positive) `kish_two_class` raises ValueError with the text "no companies", as `satterthwaite_terms_two_class` does; before 2026-12-21 it divided by zero."""
        for n_tw, n_us, share in ((0, 0, 0.5), (0, 0, None), (-1, 0, 0.5), (0, -3, 0.2)):
            with self.assertRaises(ValueError) as caught:
                mod.kish_two_class(n_tw, n_us, share)
            self.assertEqual(str(caught.exception), "no companies", str((n_tw, n_us, share)))
            with self.assertRaises(ValueError):
                mod.satterthwaite_terms_two_class(n_tw, n_us, share)

    def test_blind_check_values_of_the_two_class_weight_numbers(self):
        """SIMULATED weight classes of the blind second derivation (`BLIND_WEIGHT_CASES`; the program did not produce these values). Mapped by the docstrings: E[V] / Var(d_bar) is `expected_ratio_of_saved_company_variance`; the Satterthwaite degrees of freedom of V are `exact_df_of_weighted_variance`; K = 1 / p2 is `kish_two_class` and S = p2^2 / p4 is `satterthwaite_terms_two_class`, with class 2 (weight share u) in the place of the US companies. The tolerances are one unit of the last digit that the blind check reported."""
        for name, n1, n2, u, ratio, nu, kish, terms, _, _, _ in BLIND_WEIGHT_CASES:
            classes = two_weight_classes(n1, n2, u)
            self.assertAlmostEqual(mod.expected_ratio_of_saved_company_variance(classes), ratio, delta=1e-12, msg=name)
            self.assertAlmostEqual(mod.exact_df_of_weighted_variance(classes), nu, delta=1e-9, msg=name)
            self.assertAlmostEqual(mod.kish_two_class(n1, n2, u), kish, delta=1e-9, msg=name)
            self.assertAlmostEqual(mod.satterthwaite_terms_two_class(n1, n2, u), terms, delta=1e-9, msg=name)
            # The order of the classes does not matter for the two functions that take a list of classes.
            self.assertAlmostEqual(mod.expected_ratio_of_saved_company_variance(list(reversed(classes))), ratio, delta=1e-12, msg=name)
            self.assertAlmostEqual(mod.exact_df_of_weighted_variance(list(reversed(classes))), nu, delta=1e-9, msg=name)

    def test_expected_ratio_of_saved_company_variance_equals_the_explicit_matrices(self):
        """SIMULATED weights. Oracle: `matrix_expected_ratio` (explicit numpy matrices: n / (n - 1) * tr(B'DB) / sum a^2). Equal weights give 1; a class without observations is ignored; a few heavy observations give a ratio below 1. Fewer than 2 observations and weights that do not sum to 1 raise ValueError."""
        cases = (
            [(7, 0.4 / 7), (3, 0.6 / 3)],
            [(4, 0.05), (3, 0.1), (2, 0.25)],  # 0.2 + 0.3 + 0.5 = 1
            [(40, 0.3 / 40), (6, 0.7 / 6)],
            [(1, 0.5), (1, 0.3), (1, 0.2)],
            [(1, 0.9), (9, 0.1 / 9)],
            [(120, 0.4 / 120), (30, 0.6 / 30)],
        )
        for classes in cases:
            got = mod.expected_ratio_of_saved_company_variance(classes)
            self.assertAlmostEqual(got, matrix_expected_ratio(classes), delta=1e-10, msg=str(classes))
            self.assertLess(got, 1.0, str(classes))
        for n in (2, 5, 40):
            self.assertAlmostEqual(mod.expected_ratio_of_saved_company_variance([(n, 1.0 / n)]), 1.0, delta=1e-12)
            self.assertAlmostEqual(matrix_expected_ratio([(n, 1.0 / n)]), 1.0, delta=1e-12)
        self.assertAlmostEqual(mod.expected_ratio_of_saved_company_variance([(0, 0.3), (5, 0.2)]), 1.0, delta=1e-12)
        # Hand calculation for two observations with weights 0.9 and 0.1: p2 = 0.82, p3 = 0.73; 2 / 1 * (1 + 0.82 - 2 * 0.73 / 0.82) = 2 * (1.82 - 1.7804878) = 0.0790244.
        self.assertAlmostEqual(mod.expected_ratio_of_saved_company_variance([(1, 0.9), (1, 0.1)]), 2.0 * (1.82 - 1.46 / 0.82), delta=1e-12)
        self.assertAlmostEqual(2.0 * (1.82 - 1.46 / 0.82), 0.0790244, delta=5e-8)
        for bad in ([(1, 1.0)], [], [(0, 0.5)], [(7, 0.1), (3, 0.2)], [(2, 0.6)]):
            with self.assertRaises(ValueError):
                mod.expected_ratio_of_saved_company_variance(bad)

    def test_expected_ratio_and_coverage_against_a_seeded_simulation(self):
        """SIMULATED normal draws with fixed seeds, 300,000 per case in chunks of 20,000 rows. For three shapes of weights (among them 40 + 6 companies at a US weight share of 0.7, the shape of the fixture's primary slot): the mean of V over the mean of d_bar^2 estimates the expected ratio, and the share of draws with |d_bar| <= c * sqrt(V) estimates the coverage for the normal multiplier, for a Student-t multiplier and for that Student-t multiplier divided by the square root of the expected ratio. Tolerances: 5 binomial standard errors for a coverage (below 0.004) and a fixed 0.02 for the ratio; the matrix oracle puts the ratio of the first shape below 0.9, so a function that returned 1 there would be off by more than 0.1."""
        shapes = (([(40, 0.3 / 40), (6, 0.7 / 6)], 20261221), ([(3, 0.2), (2, 0.2)], 20261222), ([(5, 0.02), (4, 0.1), (1, 0.5)], 20261223))
        n_draws = 300000
        self.assertLess(matrix_expected_ratio(shapes[0][0]), 0.9)
        for classes, seed in shapes:
            self.assertAlmostEqual(sum(n * w for n, w in classes), 1.0, delta=1e-12)
            ratio = matrix_expected_ratio(classes)
            t_multiplier = float(st.t.ppf(0.975, 5.3))
            multipliers = [float(st.norm.ppf(0.975)), t_multiplier, t_multiplier / math.sqrt(ratio)]
            shares, mean_v, mean_square, n = simulated_weighted_mean_draws(classes, multipliers, n_draws, seed)
            self.assertEqual(n, n_draws)
            self.assertAlmostEqual(mod.expected_ratio_of_saved_company_variance(classes), mean_v / mean_square, delta=0.02, msg=str(classes))
            for multiplier, share in zip(multipliers, shares):
                got = mod.coverage_of_weighted_mean_interval(classes, multiplier)
                tolerance = 5.0 * math.sqrt(got * (1.0 - got) / n_draws)
                self.assertLess(tolerance, 0.004)
                self.assertAlmostEqual(got, share, delta=tolerance, msg="%s multiplier %.4f" % (classes, multiplier))

    def test_coverage_of_weighted_mean_interval_blind_check_values(self):
        """SIMULATED weight classes of the blind second derivation (`BLIND_WEIGHT_CASES`). `coverage_of_weighted_mean_interval(classes, c)` is the coverage of d_bar +/- c * sqrt(V) for equal standard deviations of the two classes: c = 1.959964 (normal), c = t(0.975; the blind check's Satterthwaite degrees of freedom) and c = t(0.975; min(K, S) - 1) with the blind check's K and S. The Student-t points come from `scipy.stats.t.ppf`; the tolerance is one unit of the sixth decimal, the last that the blind check reported."""
        for name, n1, n2, u, _, nu, kish, terms, cover_normal, cover_t_nu, cover_t_min in BLIND_WEIGHT_CASES:
            classes = two_weight_classes(n1, n2, u)
            self.assertAlmostEqual(mod.coverage_of_weighted_mean_interval(classes, BLIND_NORMAL_MULTIPLIER), cover_normal, delta=1e-6, msg=name)
            self.assertAlmostEqual(mod.coverage_of_weighted_mean_interval(classes, float(st.t.ppf(0.975, nu))), cover_t_nu, delta=1e-6, msg=name)
            self.assertAlmostEqual(mod.coverage_of_weighted_mean_interval(classes, float(st.t.ppf(0.975, min(kish, terms) - 1.0))), cover_t_min, delta=1e-6, msg=name)

    def test_coverage_of_weighted_mean_interval_equal_weights_and_errors(self):
        """SIMULATED weights. With n equal weights the coverage is 2 * T(c; n - 1) - 1 (docstring; oracle `scipy.stats.t.cdf`), whether the weights come as one class or as two classes of the same weight; a class without observations is ignored; a wider multiplier covers more. Fewer than 2 observations, weights that do not sum to 1 and a multiplier that is not positive raise ValueError. Planted defect: with `scipy.integrate.quad` replaced by a stand-in that reports an error estimate of 1, the function raises ArithmeticError and returns no number."""
        for n in (2, 5, 14, 30):
            for c in (1.0, 1.959964, 2.776):
                want = 2.0 * float(st.t.cdf(c, n - 1)) - 1.0
                self.assertAlmostEqual(mod.coverage_of_weighted_mean_interval([(n, 1.0 / n)], c), want, delta=1e-9, msg=str((n, c)))
        self.assertAlmostEqual(mod.coverage_of_weighted_mean_interval([(3, 0.2), (2, 0.2)], 2.0), 2.0 * float(st.t.cdf(2.0, 4)) - 1.0, delta=1e-9)
        self.assertAlmostEqual(mod.coverage_of_weighted_mean_interval([(0, 0.9), (5, 0.2)], 2.0), 2.0 * float(st.t.cdf(2.0, 4)) - 1.0, delta=1e-9)
        classes = [(7, 0.4 / 7), (3, 0.6 / 3)]
        covers = [mod.coverage_of_weighted_mean_interval(classes, c) for c in (0.5, 1.0, 2.0, 4.0)]
        self.assertEqual(covers, sorted(covers))
        self.assertTrue(0.0 < covers[0] < covers[-1] < 1.0)
        self.assertAlmostEqual(mod.coverage_of_weighted_mean_interval(list(reversed(classes)), 2.0), covers[2], delta=1e-10)
        for bad_classes, multiplier in (([(1, 1.0)], 2.0), ([], 2.0), ([(7, 0.1), (3, 0.2)], 2.0), (classes, 0.0), (classes, -1.0)):
            with self.assertRaises(ValueError):
                mod.coverage_of_weighted_mean_interval(bad_classes, multiplier)
        with mock.patch.object(scipy.integrate, "quad", lambda *args, **kwargs: (0.123, 1.0)):
            with self.assertRaises(ArithmeticError):
                mod.coverage_of_weighted_mean_interval(classes, 2.0)

    def test_minimal_detectable_gain_blind_check_values(self):
        """Reference values of the blind second derivation (`BLIND_SMALLEST_DETECTABLE_EFFECT`): the smallest detectable effect of a one-sided 5% t test at a rejection probability of 0.80, in standard errors, is `minimal_detectable_gain(1.0, df)`; with another standard error it is that many standard errors. Tolerance: one unit of the sixth decimal."""
        for df, value in BLIND_SMALLEST_DETECTABLE_EFFECT:
            self.assertAlmostEqual(mod.minimal_detectable_gain(1.0, df), value, delta=1e-6, msg=str(df))
            self.assertAlmostEqual(mod.minimal_detectable_gain(0.02, df) / 0.02, value, delta=1e-6, msg=str(df))

    def test_company_degrees_of_freedom_rule(self):
        """SIMULATED counts. Every assertion about WHICH number becomes the company degrees of freedom stands in this one method (the rule is under review and may change): `min(Kish n_eff, two-class Satterthwaite terms) - 1` with both markets and a US share inside (0, 1), else `Kish n_eff - 1`; never below 1; the basis text; and the same rule in every cell of the SIMULATED end-to-end summary."""
        both = "min(Kish n_eff, two-class Satterthwaite terms) - 1"
        kish_only = "Kish n_eff - 1"
        terms = brute_satterthwaite(two_class_weights(40, 6, 0.7))
        self.assertTrue(6.0 < terms < 7.0, terms)
        # The Kish count binds: min(5.0, about 6.33) - 1 = 4.0.
        df, basis = mod.company_degrees_of_freedom(40, 6, 5.0, 0.7)
        self.assertAlmostEqual(df, 4.0, delta=1e-12)
        self.assertEqual(basis, both)
        # The two-class Satterthwaite number binds.
        df, basis = mod.company_degrees_of_freedom(40, 6, 12.5, 0.7)
        self.assertAlmostEqual(df, terms - 1.0, delta=1e-9)
        self.assertEqual(basis, both)
        # Other branch: share unknown, share at an edge of (0, 1), or one market absent.
        for n_tw, n_us, share in ((40, 6, None), (40, 6, 0.0), (40, 6, 1.0), (40, 6, 1.2), (0, 6, 1.0), (0, 6, 0.5), (8, 0, 0.5), (8, 0, None)):
            df, basis = mod.company_degrees_of_freedom(n_tw, n_us, 12.5, share)
            self.assertAlmostEqual(df, 11.5, delta=1e-12, msg=str((n_tw, n_us, share)))
            self.assertEqual(basis, kish_only, str((n_tw, n_us, share)))
        # Never below 1, in both branches.
        self.assertEqual(mod.company_degrees_of_freedom(0, 6, 1.4, 1.0)[0], 1.0)
        self.assertEqual(mod.company_degrees_of_freedom(0, 6, 0.5, None)[0], 1.0)
        self.assertEqual(mod.company_degrees_of_freedom(40, 6, 1.5, 0.7)[0], 1.0)
        self.assertEqual(mod.company_degrees_of_freedom(1, 1, 50.0, 0.999)[0], 1.0)
        # The same rule in the cells of the SIMULATED summary.
        _, _, summary = baseline()
        n_both = 0
        for cell in summary["cells"]:
            if cell["n_tw"] > 0 and cell["n_us"] > 0:
                n_both += 1
                expected = max(1.0, min(cell["n_eff_kish"], brute_satterthwaite(two_class_weights(cell["n_tw"], cell["n_us"], cell["us_weight_share"]))) - 1.0)
                self.assertEqual(cell["df_company_basis"], both)
            else:
                expected = max(1.0, cell["n_eff_kish"] - 1.0)
                self.assertEqual(cell["df_company_basis"], kish_only)
            self.assertAlmostEqual(cell["df_company"], expected, delta=1e-6, msg=str(cell["step_id"]))
        self.assertEqual(n_both, 34)

    def test_exact_df_of_weighted_variance_equal_weights_single_observation_and_errors(self):
        """SIMULATED weights. n equal weights give n - 1; one observation gives 0; weights that do not sum to 1 and an empty list raise ValueError; a class without observations is ignored."""
        for n in (2, 5, 40):
            self.assertAlmostEqual(mod.exact_df_of_weighted_variance([(n, 1.0 / n)]), n - 1.0, delta=1e-8)
        self.assertAlmostEqual(mod.exact_df_of_weighted_variance([(3, 0.2), (2, 0.2)]), 4.0, delta=1e-9)
        self.assertAlmostEqual(mod.exact_df_of_weighted_variance([(0, 0.3), (5, 0.2)]), 4.0, delta=1e-9)
        self.assertEqual(mod.exact_df_of_weighted_variance([(1, 1.0)]), 0.0)
        with self.assertRaises(ValueError):
            mod.exact_df_of_weighted_variance([(7, 0.1), (3, 0.2)])
        with self.assertRaises(ValueError):
            mod.exact_df_of_weighted_variance([])
        with self.assertRaises(ValueError):
            mod.exact_df_of_weighted_variance([(0, 0.5)])

    def test_exact_df_of_weighted_variance_equals_the_explicit_matrix_traces(self):
        """SIMULATED weights. Oracle: the explicit numpy matrices a, B = I - 1 a', D = diag(a^2), Q = B' D B and tr(Q)^2 / tr(Q Q)."""
        cases = (
            [(7, 0.4 / 7), (3, 0.6 / 3)],
            [(3, 0.6 / 3), (7, 0.4 / 7)],
            [(4, 0.05), (3, 0.1), (2, 0.25)],  # 0.2 + 0.3 + 0.5 = 1
            [(40, 0.3 / 40), (6, 0.7 / 6)],
            [(1, 0.5), (1, 0.3), (1, 0.2)],
            [(1, 0.9), (9, 0.1 / 9)],
        )
        for classes in cases:
            self.assertAlmostEqual(mod.exact_df_of_weighted_variance(classes), matrix_df(classes), delta=1e-9, msg=str(classes))

    def test_minimal_detectable_gain_has_power_080_under_the_noncentral_t(self):
        """SIMULATED standard errors. Oracle: the power of a one-sided 5% Student-t test at the returned gain, `nct.sf(t.ppf(0.95, df), df, gain / se)`, is 0.80; also for a non-integer df and for other `alpha` and `power`."""
        for df in (4, 14.2, 30):
            for se in (0.02, 0.5):
                gain = mod.minimal_detectable_gain(se, df)
                self.assertAlmostEqual(float(st.nct.sf(float(st.t.ppf(0.95, df)), df, gain / se)), 0.80, delta=1e-6, msg=str((df, se)))
        gain = mod.minimal_detectable_gain(0.1, 9, alpha=0.025, power=0.9)
        self.assertAlmostEqual(float(st.nct.sf(float(st.t.ppf(0.975, 9)), 9, gain / 0.1)), 0.90, delta=1e-6)

    def test_minimal_detectable_gain_scales_with_se_and_approaches_the_normal_value(self):
        """SIMULATED standard errors. The gain is proportional to `se`; for a very large df it approaches (z_0.95 + z_0.80) * se = (1.644854 + 0.841621) * se = 2.486475 * se; with fewer degrees of freedom it is larger."""
        for df in (4, 14.2, 30):
            self.assertAlmostEqual(mod.minimal_detectable_gain(0.06, df) / mod.minimal_detectable_gain(0.02, df), 3.0, delta=1e-7)
        normal_value = (float(st.norm.ppf(0.95)) + float(st.norm.ppf(0.80))) * 0.02
        self.assertAlmostEqual(normal_value, 2.486475 * 0.02, delta=1e-7)
        self.assertAlmostEqual(mod.minimal_detectable_gain(0.02, 1.0e6), normal_value, delta=1e-5 * normal_value)
        self.assertGreater(mod.minimal_detectable_gain(0.02, 4), mod.minimal_detectable_gain(0.02, 30))
        self.assertGreater(mod.minimal_detectable_gain(0.02, 30), normal_value)

    def test_minimal_detectable_gain_returns_none_for_a_non_positive_se(self):
        """A standard error that is zero, negative or missing gives None."""
        for se in (0.0, -0.02, None):
            self.assertIsNone(mod.minimal_detectable_gain(se, 10))

    def test_small_sample_inference_with_only_the_company_standard_error(self):
        """SIMULATED gain 0.05 with company standard error 0.02 on 10 degrees of freedom; the time-block standard error is missing. Oracles: scipy `t.cdf`, `t.sf`, `t.interval`, `t.isf`, `norm.cdf`, and the noncentral-t power at the returned smallest detectable gain."""
        out = mod.small_sample_inference(0.05, 0.02, 10, None, 5, 0.01)
        self.assertEqual(out["delta"], 0.05)
        self.assertAlmostEqual(out["factor_on_density"], 10.0 ** 0.05, delta=1e-12)
        self.assertEqual(out["delta_min"], 0.01)
        self.assertEqual(out["df_company"], 10.0)
        self.assertAlmostEqual(out["t_company"], 2.5, delta=1e-12)
        self.assertIsNone(out["df_time_block"])
        self.assertIsNone(out["t_time_block"])
        self.assertEqual(out["binding_for_ci95"], "company")
        self.assertAlmostEqual(out["conf_gain_above_zero"], float(st.t.cdf(2.5, 10)), delta=1e-12)
        self.assertAlmostEqual(out["p_one_sided_gain"], float(st.t.sf(2.5, 10)), delta=1e-12)
        self.assertAlmostEqual(out["conf_gain_above_delta_min"], float(st.t.cdf(2.0, 10)), delta=1e-12)
        self.assertAlmostEqual(out["p_two_sided"], float(2.0 * st.t.sf(2.5, 10)), delta=1e-12)
        low, high = st.t.interval(0.95, 10, loc=0.05, scale=0.02)
        self.assertAlmostEqual(out["ci95_low"], float(low), delta=1e-12)
        self.assertAlmostEqual(out["ci95_high"], float(high), delta=1e-12)
        self.assertAlmostEqual(out["lower_one_sided_95"], 0.05 - float(st.t.isf(0.05, 10)) * 0.02, delta=1e-12)
        self.assertAlmostEqual(out["upper_one_sided_95"], 0.05 + float(st.t.isf(0.05, 10)) * 0.02, delta=1e-12)
        self.assertAlmostEqual(out["normal_conf_gain_above_zero_as_saved_method"], float(st.norm.cdf(2.5)), delta=1e-12)
        self.assertAlmostEqual(float(st.nct.sf(float(st.t.ppf(0.95, 10)), 10, out["smallest_detectable_gain_80pct"] / 0.02)), 0.80, delta=1e-6)
        # Coverage reading of the bounds: the upper end of the 95% interval is the 97.5% point, the one-sided upper bound the 95% point.
        self.assertAlmostEqual(float(st.t.cdf((out["ci95_high"] - 0.05) / 0.02, 10)), 0.975, delta=1e-10)
        self.assertAlmostEqual(float(st.t.cdf((out["upper_one_sided_95"] - 0.05) / 0.02, 10)), 0.95, delta=1e-10)

    def test_small_sample_inference_with_only_the_time_block_standard_error(self):
        """SIMULATED gain 0.03 with time-block standard error 0.012 from 5 blocks, so 4 degrees of freedom; the company standard error is missing or zero."""
        for se_company in (None, 0.0):
            out = mod.small_sample_inference(0.03, se_company, 10, 0.012, 5, None)
            self.assertIsNone(out["df_company"])
            self.assertIsNone(out["t_company"])
            self.assertEqual(out["df_time_block"], 4.0)
            self.assertAlmostEqual(out["t_time_block"], 2.5, delta=1e-12)
            self.assertEqual(out["binding_for_ci95"], "time_block")
            self.assertAlmostEqual(out["conf_gain_above_zero"], float(st.t.cdf(2.5, 4)), delta=1e-12)
            self.assertIsNone(out["conf_gain_above_delta_min"])
            self.assertIsNone(out["delta_min"])
            low, high = st.t.interval(0.95, 4, loc=0.03, scale=0.012)
            self.assertAlmostEqual(out["ci95_low"], float(low), delta=1e-12)
            self.assertAlmostEqual(out["ci95_high"], float(high), delta=1e-12)
            self.assertAlmostEqual(out["upper_one_sided_95"], 0.03 + float(st.t.isf(0.05, 4)) * 0.012, delta=1e-12)
            self.assertAlmostEqual(out["normal_conf_gain_above_zero_as_saved_method"], float(st.norm.cdf(2.5)), delta=1e-12)
            self.assertAlmostEqual(float(st.nct.sf(float(st.t.ppf(0.95, 4)), 4, out["smallest_detectable_gain_80pct"] / 0.012)), 0.80, delta=1e-6)
        # 8 blocks give 7 degrees of freedom.
        self.assertEqual(mod.small_sample_inference(0.03, None, None, 0.012, 8, None)["df_time_block"], 7.0)

    def test_small_sample_inference_reports_the_less_certain_of_the_two_for_every_quantity(self):
        """SIMULATED cases with both standard errors. Case 1: the company standard error binds for the interval (2.228 * 0.03 = 0.0668 against 2.776 * 0.01 = 0.0278). Case 2: the time-block standard error binds although it is the smaller one (2.776 * 0.018 = 0.0500 against 2.042 * 0.02 = 0.0408). Case 3 is mixed: the company binds for the interval (3.182 * 0.02 = 0.0636 against 2.776 * 0.021 = 0.0583) while the time blocks give the confidence closer to 50%. Case 4: a negative gain. Oracle: scipy calls made one method at a time, then the wider interval, the confidence closest to 50%, the larger p and the larger smallest detectable gain."""
        cases = (
            (0.03, 0.03, 10, 0.01, 5, 0.005, "company"),
            (0.03, 0.02, 30, 0.018, 5, 0.005, "time_block"),
            (0.01, 0.02, 3, 0.021, 5, 0.002, "company"),
            (-0.03, 0.03, 10, 0.01, 5, 0.005, "company"),
        )
        for delta, se_c, df_c, se_tb, blocks, delta_min, binding in cases:
            out = mod.small_sample_inference(delta, se_c, df_c, se_tb, blocks, delta_min)
            methods = [("company", se_c, float(df_c)), ("time_block", se_tb, float(blocks - 1))]
            want = oracle_less_certain(delta, methods, delta_min)
            label = str((delta, se_c, df_c, se_tb, blocks))
            self.assertEqual(out["binding_for_ci95"], binding, label)
            self.assertEqual(want["binding_for_ci95"], binding, label)
            for key in ("conf_gain_above_zero", "conf_gain_above_delta_min", "p_two_sided", "ci95_low", "ci95_high", "lower_one_sided_95", "upper_one_sided_95"):
                self.assertAlmostEqual(out[key], want[key], delta=1e-12, msg=label + " " + key)
            self.assertAlmostEqual(out["p_one_sided_gain"], 1.0 - want["conf_gain_above_zero"], delta=1e-12, msg=label)
            self.assertAlmostEqual(out["normal_conf_gain_above_zero_as_saved_method"], want["normal_conf"], delta=1e-12, msg=label)
            self.assertAlmostEqual(out["factor_on_density"], 10.0 ** delta, delta=1e-12, msg=label)
            self.assertAlmostEqual(out["t_company"], delta / se_c, delta=1e-12)
            self.assertAlmostEqual(out["t_time_block"], delta / se_tb, delta=1e-12)
            # The smallest detectable gain is the larger of the two: the test of the other method has at least 80% power there, the binding one exactly 80%.
            powers = [float(st.nct.sf(float(st.t.ppf(0.95, df)), df, out["smallest_detectable_gain_80pct"] / se)) for _, se, df in methods]
            self.assertAlmostEqual(min(powers), 0.80, delta=1e-6, msg=label)
            # The reported interval is at least as wide as each single-method interval.
            for _, se, df in methods:
                low, high = st.t.interval(0.95, df, loc=delta, scale=se)
                self.assertLessEqual(out["ci95_low"], float(low) + 1e-12, label)
                self.assertGreaterEqual(out["ci95_high"], float(high) - 1e-12, label)
        # Case 3 is mixed: the confidence comes from the time blocks although the interval comes from the company standard error.
        mixed = mod.small_sample_inference(0.01, 0.02, 3, 0.021, 5, 0.002)
        self.assertAlmostEqual(mixed["conf_gain_above_zero"], float(st.t.cdf(0.01 / 0.021, 4)), delta=1e-12)
        self.assertLess(abs(float(st.t.cdf(0.01 / 0.021, 4)) - 0.5), abs(float(st.t.cdf(0.01 / 0.02, 3)) - 0.5))
        # Case 4: with a negative gain the confidence closest to 50% is the larger one.
        negative = mod.small_sample_inference(-0.03, 0.03, 10, 0.01, 5, 0.005)
        self.assertAlmostEqual(negative["conf_gain_above_zero"], max(float(st.t.cdf(-1.0, 10)), float(st.t.cdf(-3.0, 4))), delta=1e-12)

    def test_small_sample_inference_without_a_usable_standard_error(self):
        """SIMULATED gain. With no usable standard error (missing, zero, negative, fewer than 2 time blocks, missing degrees of freedom) every derived value is None; the gain, its density factor, the threshold and the factor on the company standard error that the caller passed (1 when none is passed; the key exists since the program's version of 2026-12-21) are still returned."""
        for se_c, df_c, se_tb, blocks in ((None, None, None, None), (0.0, 10, 0.0, 5), (-0.02, 10, -0.01, 5), (0.02, None, 0.01, 1), (0.02, 0, None, 5)):
            out = mod.small_sample_inference(0.04, se_c, df_c, se_tb, blocks, 0.003)
            self.assertEqual(out["delta"], 0.04)
            self.assertAlmostEqual(out["factor_on_density"], 10.0 ** 0.04, delta=1e-12)
            self.assertEqual(out["delta_min"], 0.003)
            self.assertEqual(out["company_se_factor"], 1.0)
            for key, value in out.items():
                if key not in ("delta", "factor_on_density", "delta_min", "company_se_factor"):
                    self.assertIsNone(value, "%s for %s" % (key, (se_c, df_c, se_tb, blocks)))
        self.assertEqual(mod.small_sample_inference(0.04, None, None, None, None, 0.003, company_se_factor=1.07)["company_se_factor"], 1.07)

    def test_small_sample_inference_multiplies_the_saved_company_standard_error_by_the_factor(self):
        """SIMULATED gain 0.03 with a saved company standard error of 0.02 on 10 degrees of freedom, a time-block standard error of 0.004 from 5 blocks and a factor of 1.25 on the company standard error. The company standard error used is 0.02 * 1.25 = 0.025, and every Student-t quantity equals the "less certain of the two" oracle built with 0.025; the saved value and the factor are returned beside it; the time-block standard error is not multiplied; the normal-reference confidence "as saved" uses the larger of the two standard errors as saved (0.02), not the multiplied one. Without the factor the result is that of a factor of 1."""
        out = mod.small_sample_inference(0.03, 0.02, 10, 0.004, 5, 0.005, company_se_factor=1.25)
        self.assertEqual(out["se_company_as_saved"], 0.02)
        self.assertEqual(out["company_se_factor"], 1.25)
        self.assertAlmostEqual(out["se_company_used"], 0.025, delta=1e-15)
        self.assertEqual(out["se_time_block"], 0.004)
        self.assertAlmostEqual(out["t_company"], 0.03 / 0.025, delta=1e-12)
        self.assertAlmostEqual(out["t_time_block"], 7.5, delta=1e-12)
        want = oracle_less_certain(0.03, [("company", 0.025, 10.0), ("time_block", 0.004, 4.0)], 0.005)
        for key in ("conf_gain_above_zero", "conf_gain_above_delta_min", "p_two_sided", "ci95_low", "ci95_high", "lower_one_sided_95", "upper_one_sided_95"):
            self.assertAlmostEqual(out[key], want[key], delta=1e-12, msg=key)
        self.assertEqual(out["binding_for_ci95"], "company")
        self.assertAlmostEqual(out["normal_conf_gain_above_zero_as_saved_method"], float(st.norm.cdf(0.03 / 0.02)), delta=1e-12)
        # The smallest detectable gain is the larger of the two; here the company's: 80% power at standard error 0.025 with 10 degrees of freedom.
        self.assertAlmostEqual(float(st.nct.sf(float(st.t.ppf(0.95, 10)), 10, out["smallest_detectable_gain_80pct"] / 0.025)), 0.80, delta=1e-6)
        plain = mod.small_sample_inference(0.03, 0.02, 10, 0.004, 5, 0.005)
        self.assertEqual(plain, mod.small_sample_inference(0.03, 0.02, 10, 0.004, 5, 0.005, company_se_factor=1.0))
        self.assertEqual((plain["se_company_used"], plain["company_se_factor"]), (0.02, 1.0))
        self.assertLess(plain["ci95_high"], out["ci95_high"])

    def test_base_verdict(self):
        """SIMULATED bounds. "gain_candidate" needs a lower bound above zero; "no_gain_worth_collecting" an upper bound below the threshold, flagged when the upper bound is also below zero; else "cannot_tell"; (None, False) without bounds."""
        self.assertEqual(mod.base_verdict({"lower_one_sided_95": 0.01, "upper_one_sided_95": 0.2}, 0.003), ("gain_candidate", False))
        self.assertEqual(mod.base_verdict({"lower_one_sided_95": -0.05, "upper_one_sided_95": 0.002}, 0.003), ("no_gain_worth_collecting", False))
        self.assertEqual(mod.base_verdict({"lower_one_sided_95": -0.05, "upper_one_sided_95": -0.001}, 0.003), ("no_gain_worth_collecting", True))
        self.assertEqual(mod.base_verdict({"lower_one_sided_95": -0.05, "upper_one_sided_95": 0.01}, 0.003), ("cannot_tell", False))
        # The bounds are strict: a lower bound of exactly zero is not a gain candidate; an upper bound equal to the threshold is not below it.
        self.assertEqual(mod.base_verdict({"lower_one_sided_95": 0.0, "upper_one_sided_95": 0.2}, 0.003), ("cannot_tell", False))
        self.assertEqual(mod.base_verdict({"lower_one_sided_95": -0.05, "upper_one_sided_95": 0.003}, 0.003), ("cannot_tell", False))
        # Without a threshold "no gain worth collecting" cannot be reached.
        self.assertEqual(mod.base_verdict({"lower_one_sided_95": -0.5, "upper_one_sided_95": -0.1}, None), ("cannot_tell", False))
        # A lower bound above zero comes first, also when the upper bound is below a large threshold.
        self.assertEqual(mod.base_verdict({"lower_one_sided_95": 0.01, "upper_one_sided_95": 0.02}, 0.5), ("gain_candidate", False))
        for inference in ({}, {"lower_one_sided_95": None, "upper_one_sided_95": None}, {"lower_one_sided_95": 0.1, "upper_one_sided_95": None}, {"lower_one_sided_95": None, "upper_one_sided_95": 0.1}):
            self.assertEqual(mod.base_verdict(inference, 0.003), (None, False))

    def test_benjamini_hochberg_yekutieli_hand_worked_example(self):
        """10 SIMULATED p-values at level 1/20, given unsorted. Hand calculation, sorted p against the thresholds:
        Benjamini-Hochberg thresholds rank / 10 * 0.05 = 0.005, 0.010, 0.015, 0.020, 0.025, 0.030, 0.035, 0.040, 0.045, 0.050.
          rank 1: 0.001 <= 0.005 yes; rank 2: 0.003 <= 0.010 yes; rank 3: 0.0051 <= 0.015 yes; rank 4: 0.0205 <= 0.020 NO; rank 5: 0.0249 <= 0.025 yes; rank 6: 0.041 <= 0.030 no; ranks 7 to 10 (0.2, 0.5, 0.7, 0.9): no.
          The largest passing rank is 5, so ranks 1 to 5 are rejected, rank 4 too (step-up).
        Benjamini-Yekutieli divides by 1 + 1/2 + ... + 1/10 = 7381/2520 = 2.928968: thresholds 0.001707, 0.003414, 0.005121, 0.006828, 0.008535, ...
          rank 1: 0.001 yes; rank 2: 0.003 <= 0.003414 yes; rank 3: 0.0051 <= 0.005121 yes; rank 4: 0.0205 no; rank 5: 0.0249 no; the rest no. Largest passing rank 3.
        Second oracle: `statsmodels.stats.multitest.multipletests` with `fdr_bh` and `fdr_by`."""
        p = [0.7, 0.0205, 0.001, 0.9, 0.0249, 0.041, 0.003, 0.2, 0.0051, 0.5]
        reject_bh, reject_by, info = mod.benjamini_hochberg_yekutieli(p, Fraction(1, 20))
        self.assertEqual(reject_bh, [False, True, True, False, True, False, True, False, True, False])
        self.assertEqual(reject_by, [False, False, True, False, False, False, True, False, True, False])
        self.assertEqual(info["m"], 10)
        self.assertEqual(info["bh_largest_rank"], 5)
        self.assertEqual(info["by_largest_rank"], 3)
        self.assertAlmostEqual(info["bh_threshold_of_rank_1"], 0.005, delta=1e-15)
        self.assertAlmostEqual(info["by_threshold_of_rank_1"], 0.005 * 2520.0 / 7381.0, delta=1e-15)
        self.assertEqual(info["smallest_p"], 0.001)
        self.assertEqual(reject_bh, [bool(v) for v in multipletests(p, alpha=0.05, method="fdr_bh")[0]])
        self.assertEqual(reject_by, [bool(v) for v in multipletests(p, alpha=0.05, method="fdr_by")[0]])
        # The default level is the module's 1/20.
        self.assertEqual(mod.benjamini_hochberg_yekutieli(p)[:2], (reject_bh, reject_by))

    def test_benjamini_hochberg_step_up_and_input_order(self):
        """SIMULATED p-values. Step-up: for [0.03, 0.04, 0.045] at level 1/20 the thresholds are 0.0167, 0.0333, 0.05; only the third passes its own threshold, so all three are rejected. The results come back in the order of the input."""
        reject_bh, reject_by, info = mod.benjamini_hochberg_yekutieli([0.03, 0.04, 0.045], Fraction(1, 20))
        self.assertEqual(reject_bh, [True, True, True])
        self.assertEqual(info["bh_largest_rank"], 3)
        # Benjamini-Yekutieli: thresholds divided by 1 + 1/2 + 1/3 = 11/6: 0.00909, 0.01818, 0.02727: none passes.
        self.assertEqual(reject_by, [False, False, False])
        self.assertEqual(info["by_largest_rank"], 0)
        for order in ([0.045, 0.03, 0.04], [0.04, 0.045, 0.03]):
            self.assertEqual(mod.benjamini_hochberg_yekutieli(order, Fraction(1, 20))[0], [True, True, True])
        # [0.9, 0.001, 0.5]: thresholds 0.0167, 0.0333, 0.05; only rank 1 (0.001, second in the input) passes.
        reject_bh, reject_by, info = mod.benjamini_hochberg_yekutieli([0.9, 0.001, 0.5], Fraction(1, 20))
        self.assertEqual(reject_bh, [False, True, False])
        self.assertEqual(reject_by, [False, True, False])
        self.assertEqual(info["smallest_p"], 0.001)
        # Equal p-values are both rejected or both kept: [0.02, 0.02] against the thresholds 0.025 and 0.05.
        self.assertEqual(mod.benjamini_hochberg_yekutieli([0.02, 0.02], Fraction(1, 20))[0], [True, True])
        self.assertEqual(mod.benjamini_hochberg_yekutieli([0.06, 0.06], Fraction(1, 20))[0], [False, False])

    def test_benjamini_hochberg_compares_exactly(self):
        """The float 0.05 is slightly larger than the fraction 1/20, so [0.05] at level 1/20 is not rejected; 0.25 is exact in binary, so [0.25] at level 1/4 is rejected."""
        self.assertGreater(Fraction(0.05), Fraction(1, 20))
        self.assertEqual(mod.benjamini_hochberg_yekutieli([0.05], Fraction(1, 20))[:2], ([False], [False]))
        self.assertEqual(Fraction(0.25), Fraction(1, 4))
        self.assertEqual(mod.benjamini_hochberg_yekutieli([0.25], Fraction(1, 4))[:2], ([True], [True]))
        # Two values at level 1/2. Benjamini-Hochberg thresholds: rank 1: 1/2 * 1/2 = 1/4; rank 2: 1/2. Benjamini-Yekutieli divides by 1 + 1/2 = 3/2: rank 1: 1/6; rank 2: 1/3.
        # [0.5, float 1/3]: sorted 1/3 (rank 1: above 1/4), 0.5 (rank 2: equal to 1/2, passes): both rejected by step-up. Benjamini-Yekutieli: 1/3 is above 1/6 and 0.5 is above 1/3: none.
        reject_bh, reject_by, _ = mod.benjamini_hochberg_yekutieli([0.5, 1.0 / 3.0], Fraction(1, 2))
        self.assertEqual(reject_bh, [True, True])
        self.assertEqual(reject_by, [False, False])
        # The float nearest to 1/3 lies just below the fraction 1/3, so as the rank-2 value it passes the Benjamini-Yekutieli threshold 1/3; the next float above it lies just above the fraction and does not pass.
        just_below = 1.0 / 3.0
        just_above = math.nextafter(just_below, 1.0)
        self.assertLess(Fraction(just_below), Fraction(1, 3))
        self.assertGreater(Fraction(just_above), Fraction(1, 3))
        self.assertEqual(mod.benjamini_hochberg_yekutieli([just_below, just_below], Fraction(1, 2))[1], [True, True])
        reject_bh, reject_by, _ = mod.benjamini_hochberg_yekutieli([just_above, just_above], Fraction(1, 2))
        self.assertEqual(reject_bh, [True, True])
        self.assertEqual(reject_by, [False, False])

    def test_benjamini_hochberg_empty_list(self):
        """An empty list gives two empty lists and an `info` dict with m = 0, both largest ranks 0, no thresholds and the key `smallest_p` with the value None (the key is there since the program's version of 2026-12-21, so that a reader of `info["smallest_p"]` meets no KeyError); the `info` of an empty list has the same keys as the `info` of a list with values."""
        reject_bh, reject_by, info = mod.benjamini_hochberg_yekutieli([])
        self.assertEqual(reject_bh, [])
        self.assertEqual(reject_by, [])
        self.assertEqual(info, {"m": 0, "bh_largest_rank": 0, "by_largest_rank": 0, "bh_threshold_of_rank_1": None, "by_threshold_of_rank_1": None, "smallest_p": None})
        self.assertIn("smallest_p", info)
        self.assertEqual(sorted(info), sorted(mod.benjamini_hochberg_yekutieli([0.2, 0.01])[2]))
        self.assertEqual(mod.benjamini_hochberg_yekutieli([], Fraction(1, 4)), ([], [], info))

    def test_two_story_gap_scores_gap_and_probability(self):
        """SIMULATED gains and standard errors. Oracle: `scipy.stats.norm.logpdf(...) / ln(10)` for the two scores, their difference for the gap, 10**gap for the likelihood ratio, and the posterior probability from the two densities with equal prior weights."""
        ln10 = math.log(10.0)
        for gain_test, se_test, gain_training, se_training in ((0.02, 0.03, 0.08, 0.02), (-0.01, 0.02, 0.05, 0.04), (0.09, 0.025, 0.08, 0.01), (0.0, 0.05, -0.03, 0.02)):
            out = mod.two_story_gap(gain_test, se_test, gain_training, se_training)
            score_no = float(st.norm.logpdf(gain_test, 0.0, se_test)) / ln10
            score_eff = float(st.norm.logpdf(gain_test, gain_training, math.hypot(se_test, se_training))) / ln10
            label = str((gain_test, se_test, gain_training, se_training))
            self.assertAlmostEqual(out["score_no_gain"], score_no, delta=1e-10, msg=label)
            self.assertAlmostEqual(out["score_gain_as_in_training"], score_eff, delta=1e-10, msg=label)
            self.assertAlmostEqual(out["gap"], score_eff - score_no, delta=1e-10, msg=label)
            self.assertAlmostEqual(out["likelihood_ratio"], 10.0 ** (score_eff - score_no), delta=1e-9 * 10.0 ** (score_eff - score_no), msg=label)
            density_no = float(st.norm.pdf(gain_test, 0.0, se_test))
            density_eff = float(st.norm.pdf(gain_test, gain_training, math.hypot(se_test, se_training)))
            self.assertAlmostEqual(out["prob_gain_as_in_training_if_equally_likely_before"], density_eff / (density_eff + density_no), delta=1e-10, msg=label)
            self.assertAlmostEqual(out["prob_gain_as_in_training_if_equally_likely_before"], 1.0 / (1.0 + 10.0 ** (-out["gap"])), delta=1e-12, msg=label)

    def test_two_story_gap_smallest_possible_gap_and_tail_probability(self):
        """SIMULATED gains and standard errors. Oracles: the minimum of the gap over a fine grid of test gains (step 5e-6); the two test gains at which the gap equals the observed gap, found by root finding on each side of the grid minimum (one of them is the observed gain itself); and the numerical integral of the Normal(0, se_test^2) density outside those two points, also as a sum over a second grid of the region where the gap is at least the observed one."""
        ln10 = math.log(10.0)
        for gain_test, se_test, gain_training, se_training in ((0.02, 0.03, 0.08, 0.02), (-0.01, 0.02, 0.05, 0.04), (-0.2, 0.03, 0.08, 0.02), (0.01, 0.05, -0.03, 0.02)):
            out = mod.two_story_gap(gain_test, se_test, gain_training, se_training)
            label = str((gain_test, se_test, gain_training, se_training))

            def gap_at(d):
                return (st.norm.logpdf(d, gain_training, math.hypot(se_test, se_training)) - st.norm.logpdf(d, 0.0, se_test)) / ln10

            grid = np.linspace(out["gain_at_smallest_gap"] - 0.5, out["gain_at_smallest_gap"] + 0.5, 200001)
            gaps = gap_at(grid)
            i_min = int(np.argmin(gaps))
            self.assertAlmostEqual(out["smallest_possible_gap"], float(gaps[i_min]), delta=1e-7, msg=label)
            self.assertAlmostEqual(out["gain_at_smallest_gap"], float(grid[i_min]), delta=6e-6, msg=label)
            self.assertLessEqual(out["smallest_possible_gap"], out["gap"] + 1e-12, label)
            # Hand formula for the location: the gap is smallest at -gain_training * se_test^2 / se_training^2.
            self.assertAlmostEqual(out["gain_at_smallest_gap"], -gain_training * se_test ** 2 / se_training ** 2, delta=1e-12, msg=label)
            # The two edges of the region "gap at least as large as observed", by root finding.
            low_edge = scipy.optimize.brentq(lambda d: float(gap_at(d)) - out["gap"], float(grid[i_min]) - 5.0, float(grid[i_min]), xtol=1e-14)
            high_edge = scipy.optimize.brentq(lambda d: float(gap_at(d)) - out["gap"], float(grid[i_min]), float(grid[i_min]) + 5.0, xtol=1e-14)
            self.assertAlmostEqual(min(abs(low_edge - gain_test), abs(high_edge - gain_test)), 0.0, delta=1e-8, msg=label)
            self.assertAlmostEqual(0.5 * (low_edge + high_edge), out["gain_at_smallest_gap"], delta=1e-8, msg=label)
            # The edges recomputed from the returned values: gain_at_smallest_gap +- |observed gain - gain_at_smallest_gap|; the gap there equals the observed gap.
            h = abs(gain_test - out["gain_at_smallest_gap"])
            self.assertAlmostEqual(float(gap_at(out["gain_at_smallest_gap"] - h)), out["gap"], delta=1e-9, msg=label)
            self.assertAlmostEqual(float(gap_at(out["gain_at_smallest_gap"] + h)), out["gap"], delta=1e-9, msg=label)
            # Numerical integration of the "no gain" density outside the two edges.
            left = scipy.integrate.quad(lambda d: float(st.norm.pdf(d, 0.0, se_test)), -np.inf, low_edge)[0]
            right = scipy.integrate.quad(lambda d: float(st.norm.pdf(d, 0.0, se_test)), high_edge, np.inf)[0]
            self.assertAlmostEqual(out["prob_gap_at_least_observed_if_no_gain"], left + right, delta=1e-7, msg=label)
            # The same probability as a sum over a grid from -12 to +12 standard errors, taking the region from the gap itself (grid step 6e-5 standard errors, so the tolerance is 1e-4).
            wide = np.linspace(-12.0 * se_test, 12.0 * se_test, 400001)
            step = float(wide[1] - wide[0])
            inside = gap_at(wide) >= out["gap"]
            self.assertAlmostEqual(out["prob_gap_at_least_observed_if_no_gain"], float(np.sum(st.norm.pdf(wide[inside], 0.0, se_test)) * step), delta=1e-4, msg=label)

    def test_two_story_gap_without_a_training_standard_error_and_with_a_bad_test_standard_error(self):
        """SIMULATED gains. With `se_training == 0` the three derived values are None and the gap is still the difference of the two log10 densities; `se_test <= 0` raises ValueError."""
        out = mod.two_story_gap(0.02, 0.03, 0.08, 0.0)
        self.assertIsNone(out["smallest_possible_gap"])
        self.assertIsNone(out["gain_at_smallest_gap"])
        self.assertIsNone(out["prob_gap_at_least_observed_if_no_gain"])
        want = (float(st.norm.logpdf(0.02, 0.08, 0.03)) - float(st.norm.logpdf(0.02, 0.0, 0.03))) / math.log(10.0)
        self.assertAlmostEqual(out["gap"], want, delta=1e-10)
        self.assertAlmostEqual(out["likelihood_ratio"], 10.0 ** want, delta=1e-10)
        for se_test in (0.0, -0.01):
            with self.assertRaises(ValueError):
                mod.two_story_gap(0.02, se_test, 0.08, 0.02)

    def test_two_story_gap_blind_check_values(self):
        """Reference values of the blind second derivation (`BLIND_TWO_STORY_CASES`), mapped by the docstring of `two_story_gap`: story A is "no gain" (s = `se_test`), story B is "gain as in training" (g = `gain_training`, t = `se_training`), the observed number x is `gain_test`. G(x) is `gap`, the smallest G is `smallest_possible_gap`, the D at which it is reached is `gain_at_smallest_gap`, P(G(D) >= G(x)) under story A is `prob_gap_at_least_observed_if_no_gain`, and 1 / (1 + 10^(-G(x))) is `prob_gain_as_in_training_if_equally_likely_before`. Tolerances: 1e-9 on the gaps and the last probability (the blind check reported 9 or 10 decimals) and a relative 1e-9 on the tail probability (10 significant digits)."""
        for s, g, t, x, gap, smallest, d_min, tail, posterior in BLIND_TWO_STORY_CASES:
            out = mod.two_story_gap(x, s, g, t)
            label = str((s, g, t, x))
            self.assertAlmostEqual(out["gap"], gap, delta=1e-9, msg=label)
            self.assertAlmostEqual(out["smallest_possible_gap"], smallest, delta=1e-9, msg=label)
            self.assertAlmostEqual(out["gain_at_smallest_gap"], d_min, delta=1e-12, msg=label)
            self.assertAlmostEqual(out["prob_gap_at_least_observed_if_no_gain"], tail, delta=1e-9 * tail, msg=label)
            self.assertAlmostEqual(out["prob_gain_as_in_training_if_equally_likely_before"], posterior, delta=1e-9, msg=label)
            self.assertAlmostEqual(out["likelihood_ratio"], 10.0 ** gap, delta=1e-8 * 10.0 ** gap, msg=label)

    def test_two_story_gap_at_extreme_gaps_raises_nothing_and_gives_the_documented_values(self):
        """SIMULATED gains far from each other in standard errors (before 2026-12-21 the program raised OverflowError here). Oracle for the gap: the difference of two `scipy.stats.norm.logpdf` values over ln 10. A gap far above +308 (10**gap is beyond the largest float): `likelihood_ratio` is None and the probability of "gain as in training" is 1. A gap far below -308: the probability is 0 and the likelihood ratio is the float 0.0. With `se_training == 0` the gap is linear in the test gain, gap = (2 x g - g^2) / (2 s^2 ln 10), so the test gain that gives a wanted gap can be solved by hand: at a gap of +308.2 the ratio is still a float (10**308.2 = 1.58e308), at +308.4 it is None; the probability is 1 at both."""
        ln10 = math.log(10.0)

        def oracle_gap(x, s, g, t):
            return (float(st.norm.logpdf(x, g, math.hypot(s, t))) - float(st.norm.logpdf(x, 0.0, s))) / ln10

        for x, s, g, t in ((5.0, 0.01, 5.0, 0.01), (5.0, 0.01, 5.0, 0.0), (40.0, 0.5, 40.0, 0.5)):
            out = mod.two_story_gap(x, s, g, t)
            self.assertGreater(oracle_gap(x, s, g, t), 320.0)
            self.assertAlmostEqual(out["gap"], oracle_gap(x, s, g, t), delta=1e-9 * abs(out["gap"]), msg=str((x, s, g, t)))
            self.assertIsNone(out["likelihood_ratio"], str((x, s, g, t)))
            self.assertEqual(out["prob_gain_as_in_training_if_equally_likely_before"], 1.0, str((x, s, g, t)))
        for x, s, g, t in ((0.0, 0.01, 5.0, 0.01), (-5.0, 0.01, 5.0, 0.0), (0.0, 0.5, 60.0, 0.5)):
            out = mod.two_story_gap(x, s, g, t)
            self.assertLess(oracle_gap(x, s, g, t), -340.0)
            self.assertAlmostEqual(out["gap"], oracle_gap(x, s, g, t), delta=1e-9 * abs(out["gap"]), msg=str((x, s, g, t)))
            self.assertEqual(out["likelihood_ratio"], 0.0, str((x, s, g, t)))
            self.assertEqual(out["prob_gain_as_in_training_if_equally_likely_before"], 0.0, str((x, s, g, t)))
        # With a training standard error the three derived values stay finite at an extreme gap, and the tail probability stays a probability.
        out = mod.two_story_gap(5.0, 0.01, 5.0, 0.01)
        self.assertTrue(math.isfinite(out["smallest_possible_gap"]) and math.isfinite(out["gain_at_smallest_gap"]))
        self.assertLessEqual(out["smallest_possible_gap"], out["gap"])
        self.assertTrue(0.0 <= out["prob_gap_at_least_observed_if_no_gain"] <= 1.0)
        self.assertAlmostEqual(out["gain_at_smallest_gap"], -5.0 * 0.01 ** 2 / 0.01 ** 2, delta=1e-9)
        # The edge of the float range, with se_training = 0, s = 0.1 and g = 1: x = (gap * 2 s^2 ln 10 + g^2) / (2 g).
        s, g = 0.1, 1.0
        for wanted_gap, ratio_is_a_float in ((308.2, True), (308.4, False), (300.0, True), (400.0, False)):
            x = (wanted_gap * 2.0 * s ** 2 * ln10 + g ** 2) / (2.0 * g)
            out = mod.two_story_gap(x, s, g, 0.0)
            self.assertAlmostEqual(out["gap"], wanted_gap, delta=1e-9, msg=str(wanted_gap))
            self.assertAlmostEqual(out["gap"], oracle_gap(x, s, g, 0.0), delta=1e-9, msg=str(wanted_gap))
            self.assertEqual(out["prob_gain_as_in_training_if_equally_likely_before"], 1.0, str(wanted_gap))
            if ratio_is_a_float:
                self.assertAlmostEqual(math.log10(out["likelihood_ratio"]), wanted_gap, delta=1e-9, msg=str(wanted_gap))
            else:
                self.assertIsNone(out["likelihood_ratio"], str(wanted_gap))

    def test_wilson_interval_against_statsmodels(self):
        """SIMULATED counts. Oracle: `statsmodels.stats.proportion.proportion_confint(count, nobs, alpha=0.05, method="wilson")`."""
        for count, nobs in ((0, 10), (3, 12), (5, 11), (12, 12), (45, 93), (1, 2)):
            low, high = mod.wilson_interval(count / nobs, nobs)
            want_low, want_high = proportion_confint(count, nobs, alpha=0.05, method="wilson")
            self.assertAlmostEqual(low, max(0.0, float(want_low)), delta=1e-12, msg=str((count, nobs)))
            self.assertAlmostEqual(high, min(1.0, float(want_high)), delta=1e-12, msg=str((count, nobs)))

    def test_wilson_interval_fractional_n_eff_bounds_and_missing_sample(self):
        """SIMULATED shares. A fractional `n_eff` works: both bounds solve the Wilson equation |share - p| = z * sqrt(p (1 - p) / n_eff). The bounds stay inside [0, 1]. `n_eff <= 0` gives (None, None)."""
        z = float(st.norm.ppf(0.975))
        for share, n_eff in ((0.4, 7.5), (0.25, 2.0), (0.9, 5.2), (0.5, 33.3)):
            low, high = mod.wilson_interval(share, n_eff)
            self.assertLess(low, share)
            self.assertGreater(high, share)
            for p in (low, high):
                self.assertAlmostEqual(abs(share - p), z * math.sqrt(p * (1.0 - p) / n_eff), delta=1e-9, msg=str((share, n_eff)))
        for share in (0.0, 0.3, 1.0):
            for n_eff in (0.3, 1.0, 2.0, 50.0):
                low, high = mod.wilson_interval(share, n_eff)
                self.assertGreaterEqual(low, 0.0)
                self.assertLessEqual(high, 1.0)
                self.assertLessEqual(low, high)
        self.assertEqual(mod.wilson_interval(0.3, 0), (None, None))
        self.assertEqual(mod.wilson_interval(0.3, -3.0), (None, None))

    def test_months_below_reference_share_counts_and_missing_months(self):
        """SIMULATED month series. A month counts as a failure month when the model's value is below the reference's; months with a None on either side are left out. Hand count: 8 months, months 3 (model missing) and 6 (reference missing) left out, 6 months counted; differences -0.1, +0.2, -0.3, +0.1, +0.4, -0.2: 3 failure months, share 0.5, mean 0.1 / 6, median (-0.1 + 0.1) / 2 = 0."""
        model = [0.4, 0.7, 0.2, None, 0.6, 0.9, 0.5, 0.3]
        reference = [0.5, 0.5, 0.5, 0.5, 0.5, 0.5, None, 0.5]
        out = mod.months_below_reference_share(model, reference, 0.1)
        self.assertEqual(out["n_months"], 6)
        self.assertEqual(out["n_months_below_reference"], 3)
        self.assertEqual(out["share_below_reference"], 0.5)
        self.assertEqual(out["guessed_max_share"], 0.1)
        self.assertAlmostEqual(out["mean_monthly_gain"], 0.1 / 6.0, delta=1e-12)
        self.assertAlmostEqual(out["median_monthly_gain"], 0.0, delta=1e-12)
        # An odd number of months: the median is the middle difference. Differences -0.1, +0.2, -0.3: median -0.1.
        odd = mod.months_below_reference_share([0.4, 0.7, 0.2], [0.5, 0.5, 0.5], 0.1)
        self.assertAlmostEqual(odd["median_monthly_gain"], -0.1, delta=1e-12)
        self.assertAlmostEqual(odd["mean_monthly_gain"], -0.2 / 3.0, delta=1e-12)
        # A month in which both values are equal is not a failure month ("below" is strict).
        tie = mod.months_below_reference_share([0.5, 0.5, 0.4], [0.5, 0.5, 0.5], 0.1)
        self.assertEqual(tie["n_months_below_reference"], 1)
        # The default guess is the module's 10%.
        self.assertEqual(mod.months_below_reference_share([0.4, 0.7], [0.5, 0.5])["guessed_max_share"], mod.GUESSED_MAX_FAILURE_SHARE)

    def test_months_below_reference_share_autocorrelation_effective_months_interval_and_tail(self):
        """SIMULATED failure patterns (1 = failure month). Oracle: `oracle_failure_stats` (numpy for the lag-1 autocorrelation, cross-checked with `statsmodels.tsa.stattools.acf`; an explicit sum of binomial terms and `scipy.stats.binom.sf` for the tail probability; statsmodels' Wilson interval where the effective number of months is an integer). Hand calculation for the first pattern [1,1,1,1,0,0,0,0,1,0,0]: n = 11, k = 5, mean 5/11; sum of products of neighbouring deviations = 0.9752, sum of squared deviations = 2.7273, r1 = 0.3576; n_eff = 11 * 0.6424 / 1.3576 = 5.205; floor 5; floor(5/11 * 5) = 2; P(at least 2 of 5 at 10%) = 1 - 0.59049 - 0.32805 = 0.08146."""
        patterns = (
            [1, 1, 1, 1, 0, 0, 0, 0, 1, 0, 0],
            [1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0],
            [0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
            [1, 0, 0, 1, 0, 0, 0, 1, 0, 0],
        )
        for pattern in patterns:
            model = [-0.01 if flag else 0.02 for flag in pattern]
            reference = [0.0] * len(pattern)
            out = mod.months_below_reference_share(model, reference, 0.1)
            want = oracle_failure_stats(model, reference, 0.1)
            label = str(pattern)
            self.assertEqual(out["n_months"], want["n"], label)
            self.assertEqual(out["n_months_below_reference"], want["k"], label)
            self.assertAlmostEqual(out["lag1_autocorrelation"], want["r1"], delta=1e-12, msg=label)
            self.assertAlmostEqual(out["lag1_autocorrelation"], float(acf(np.array(pattern, dtype=float), nlags=1, fft=False)[1]), delta=1e-10, msg=label)
            self.assertAlmostEqual(out["n_eff_months"], want["n_eff"], delta=1e-9, msg=label)
            if want["r1"] > 0:
                self.assertAlmostEqual(out["n_eff_months"], max(2.0, want["n"] * (1.0 - want["r1"]) / (1.0 + want["r1"])), delta=1e-9, msg=label)
                self.assertLess(out["n_eff_months"], want["n"], label)
            else:
                self.assertEqual(out["n_eff_months"], float(want["n"]), label)
            low, high = mod.wilson_interval(want["share"], want["n_eff"])
            self.assertAlmostEqual(out["wilson95_low"], low, delta=1e-12, msg=label)
            self.assertAlmostEqual(out["wilson95_high"], high, delta=1e-12, msg=label)
            self.assertAlmostEqual(out["prob_at_least_this_many_if_true_share_were_the_guessed_share"], want["tail"], delta=1e-12, msg=label)
            self.assertAlmostEqual(out["prob_at_least_this_many_if_true_share_were_the_guessed_share"], float(st.binom.sf(want["k_int"] - 1, want["n_int"], 0.1)), delta=1e-12, msg=label)
        first = mod.months_below_reference_share([-0.01 if flag else 0.02 for flag in patterns[0]], [0.0] * 11, 0.1)
        self.assertAlmostEqual(first["lag1_autocorrelation"], 0.3576, delta=5e-5)
        self.assertAlmostEqual(first["n_eff_months"], 5.205, delta=5e-4)
        self.assertAlmostEqual(first["prob_at_least_this_many_if_true_share_were_the_guessed_share"], 0.08146, delta=1e-12)
        # The last pattern has a negative autocorrelation: no reduction, and the Wilson interval is the one of 3 failures in 10 months.
        last = mod.months_below_reference_share([-0.01 if flag else 0.02 for flag in patterns[3]], [0.0] * 10, 0.1)
        self.assertLess(last["lag1_autocorrelation"], 0.0)
        want_low, want_high = proportion_confint(3, 10, alpha=0.05, method="wilson")
        self.assertAlmostEqual(last["wilson95_low"], float(want_low), delta=1e-12)
        self.assertAlmostEqual(last["wilson95_high"], float(want_high), delta=1e-12)
        # 3 failures in 10 months at a guessed share of 10%: P(at least 3) = 1 - (0.9^10 + 10 * 0.1 * 0.9^9 + 45 * 0.01 * 0.9^8) = 1 - 0.9298092 = 0.0701908.
        self.assertAlmostEqual(last["prob_at_least_this_many_if_true_share_were_the_guessed_share"], 0.0701908264, delta=1e-9)

    def test_months_below_reference_share_alternating_constant_short_and_strongly_clustered_series(self):
        """SIMULATED failure patterns. An alternating series has a negative lag-1 autocorrelation and keeps n_eff = n. A constant indicator and a series of fewer than 3 months have no autocorrelation and keep n_eff = n. A strongly clustered series is reduced, but never below 2 effective months: for [1]*6 + [0]*6 the autocorrelation is (10 * 0.25 - 0.25) / 3 = 0.75 and 12 * 0.25 / 1.75 = 1.71, so n_eff = 2."""
        alternating = mod.months_below_reference_share([-0.01, 0.01] * 6, [0.0] * 12, 0.1)
        self.assertLess(alternating["lag1_autocorrelation"], -0.9)
        self.assertEqual(alternating["n_eff_months"], 12.0)
        self.assertEqual(alternating["n_months_below_reference"], 6)
        want_low, want_high = proportion_confint(6, 12, alpha=0.05, method="wilson")
        self.assertAlmostEqual(alternating["wilson95_low"], float(want_low), delta=1e-12)
        self.assertAlmostEqual(alternating["wilson95_high"], float(want_high), delta=1e-12)
        self.assertAlmostEqual(alternating["prob_at_least_this_many_if_true_share_were_the_guessed_share"], float(st.binom.sf(5, 12, 0.1)), delta=1e-15)
        for model in ([-0.01] * 8, [0.01] * 8):
            constant = mod.months_below_reference_share(model, [0.0] * 8, 0.1)
            self.assertIsNone(constant["lag1_autocorrelation"])
            self.assertEqual(constant["n_eff_months"], 8.0)
        # No failure month in 8: the tail probability "at least 0" is 1. Eight of 8: 0.1^8.
        self.assertEqual(mod.months_below_reference_share([0.01] * 8, [0.0] * 8, 0.1)["prob_at_least_this_many_if_true_share_were_the_guessed_share"], 1.0)
        self.assertAlmostEqual(mod.months_below_reference_share([-0.01] * 8, [0.0] * 8, 0.1)["prob_at_least_this_many_if_true_share_were_the_guessed_share"], 1e-8, delta=1e-20)
        short = mod.months_below_reference_share([-0.01, 0.01], [0.0, 0.0], 0.1)
        self.assertIsNone(short["lag1_autocorrelation"])
        self.assertEqual(short["n_eff_months"], 2.0)
        clustered = mod.months_below_reference_share([-0.01] * 6 + [0.01] * 6, [0.0] * 12, 0.1)
        self.assertAlmostEqual(clustered["lag1_autocorrelation"], 0.75, delta=1e-12)
        self.assertEqual(clustered["n_eff_months"], 2.0)
        low, high = mod.wilson_interval(0.5, 2.0)
        self.assertAlmostEqual(clustered["wilson95_low"], low, delta=1e-12)
        self.assertAlmostEqual(clustered["wilson95_high"], high, delta=1e-12)
        # floor(n_eff) = 2 months, floor(0.5 * 2) = 1 failure: P(at least 1 of 2 at 10%) = 1 - 0.81 = 0.19.
        self.assertAlmostEqual(clustered["prob_at_least_this_many_if_true_share_were_the_guessed_share"], 0.19, delta=1e-12)

    def test_months_below_reference_share_tail_counts_every_observed_failure_when_no_month_is_discounted(self):
        """SIMULATED failure pattern "1 1 0" seven times and a final 1: 22 months, 15 failure months, a negative lag-1 autocorrelation, so n_eff = 22 and the docstring's count is floor(share * floor(n_eff)) = floor(15/22 * 22) = 15: the probability of at least 15 failure months in 22 at a guessed share of 10%. Oracle: an explicit sum of binomial terms and `scipy.stats.binom.sf(14, 22, 0.1)`.

        When this file was written (2026-12-20) the program failed this test: it computes `share * n_int` in floating point, where 15 / 22 * 22 is 14.999999999999998, takes the floor 14 and returns the probability of at least 14 failure months. Of the pairs (failure months k, months n) with n up to 200, 755 have this property, the first of them (15, 22), (13, 23), (15, 26)."""
        pattern = [1, 1, 0] * 7 + [1]
        model = [-0.01 if flag else 0.02 for flag in pattern]
        out = mod.months_below_reference_share(model, [0.0] * 22, 0.1)
        self.assertEqual(out["n_months"], 22)
        self.assertEqual(out["n_months_below_reference"], 15)
        self.assertLess(out["lag1_autocorrelation"], 0.0)
        self.assertEqual(out["n_eff_months"], 22.0)
        want = sum(math.comb(22, j) * 0.1 ** j * 0.9 ** (22 - j) for j in range(15, 23))
        self.assertAlmostEqual(want, float(st.binom.sf(14, 22, 0.1)), delta=1e-22)
        at_least_14 = float(st.binom.sf(13, 22, 0.1))
        self.assertAlmostEqual(out["prob_at_least_this_many_if_true_share_were_the_guessed_share"], want, delta=1e-6 * want, msg="expected P(at least 15 of 22) = %.6e; P(at least 14 of 22) would be %.6e" % (want, at_least_14))

    def test_months_below_reference_share_empty_input(self):
        """No month with both values: the counts are 0 and every statistic is None."""
        for model, reference in (([], []), ([None, 0.1], [0.2, None])):
            out = mod.months_below_reference_share(model, reference, 0.1)
            self.assertEqual(out["n_months"], 0)
            self.assertEqual(out["n_months_below_reference"], 0)
            self.assertEqual(out["guessed_max_share"], 0.1)
            for key in ("share_below_reference", "lag1_autocorrelation", "n_eff_months", "wilson95_low", "wilson95_high", "prob_at_least_this_many_if_true_share_were_the_guessed_share", "mean_monthly_gain", "median_monthly_gain"):
                self.assertIsNone(out[key], key)
            # The result names months below the reference; no key of it holds the word "failure" (the keys of the program's version of 2026-12-20 did).
            self.assertEqual([key for key in out if "fail" in key], [])
            self.assertEqual(sorted(out), sorted(mod.months_below_reference_share([0.4, 0.7, 0.2], [0.5, 0.5, 0.5], 0.1)))

    def test_months_below_reference_share_interval_equals_statsmodels_wilson_on_the_effective_months(self):
        """SIMULATED patterns of months below the reference (1 = below), among them clustered ones whose effective number of months is fractional. Independent route for every number: the lag-1 autocorrelation from `statsmodels.tsa.stattools.acf`, the effective number of months n (1 - r1) / (1 + r1) (not below 2; n when r1 is not positive) written out here, and the Wilson 95% interval from `statsmodels.stats.proportion.proportion_confint` called with the count share * n_eff on n_eff observations. A stronger clustering of the same count gives fewer effective months and a wider interval."""
        patterns = (
            [1, 1, 1, 1, 0, 0, 0, 0, 1, 0, 0],
            [0] * 20 + [1] * 4 + [0] * 16,
            [1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
            [0, 1, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0],
            [1, 0] * 9,
            [0] * 59 + [1],
        )
        fractional = 0
        for pattern in patterns:
            n = len(pattern)
            share = sum(pattern) / n
            r1 = float(acf(np.array(pattern, dtype=float), nlags=1, fft=False)[1])
            n_eff = max(2.0, n * (1.0 - r1) / (1.0 + r1)) if r1 > 0 else float(n)
            want_low, want_high = statsmodels_wilson(share, n_eff)
            out = mod.months_below_reference_share([-0.01 if flag else 0.02 for flag in pattern], [0.0] * n, 0.1)
            label = str(pattern)
            self.assertEqual((out["n_months"], out["n_months_below_reference"]), (n, sum(pattern)), label)
            self.assertAlmostEqual(out["share_below_reference"], share, delta=1e-15, msg=label)
            self.assertAlmostEqual(out["lag1_autocorrelation"], r1, delta=1e-10, msg=label)
            self.assertAlmostEqual(out["n_eff_months"], n_eff, delta=1e-8, msg=label)
            self.assertAlmostEqual(out["wilson95_low"], want_low, delta=1e-9, msg=label)
            self.assertAlmostEqual(out["wilson95_high"], want_high, delta=1e-9, msg=label)
            self.assertTrue(0.0 <= out["wilson95_low"] <= share <= out["wilson95_high"] <= 1.0, label)
            fractional += int(abs(n_eff - round(n_eff)) > 1e-6)
        self.assertGreaterEqual(fractional, 3)
        # 4 months below the reference of 40: in one block of 4 (clustered) and spread evenly (a negative autocorrelation, so all 40 months count). Hand calculation for the block: mean 0.1; sum of squared deviations 4 * 0.81 + 36 * 0.01 = 3.6; neighbouring products 3 * 0.81 + 2 * (-0.09) + 34 * 0.01 = 2.59; r1 = 2.59 / 3.6 = 0.71944; n_eff = 40 * 0.28056 / 1.71944 = 6.5267.
        block = mod.months_below_reference_share([-0.01 if 20 <= i < 24 else 0.02 for i in range(40)], [0.0] * 40, 0.1)
        spread = mod.months_below_reference_share([-0.01 if i % 10 == 4 else 0.02 for i in range(40)], [0.0] * 40, 0.1)
        self.assertAlmostEqual(block["lag1_autocorrelation"], 2.59 / 3.6, delta=1e-12)
        self.assertAlmostEqual(block["n_eff_months"], 40.0 * (1.0 - 2.59 / 3.6) / (1.0 + 2.59 / 3.6), delta=1e-9)
        self.assertAlmostEqual(block["n_eff_months"], 6.5267, delta=5e-5)
        self.assertEqual(spread["n_eff_months"], 40.0)
        self.assertEqual(block["share_below_reference"], spread["share_below_reference"])
        self.assertGreater(block["wilson95_high"], spread["wilson95_high"])
        self.assertLess(block["wilson95_low"], spread["wilson95_low"])

    def test_blind_check_values_of_a_share_from_a_serially_correlated_series(self):
        """Reference values of the blind second derivation (`BLIND_SERIAL_SHARE_CASES`). What maps onto the program: `wilson_interval(share, effective number)` gives the blind check's interval ends for both effective numbers (tolerance: one unit of the sixth decimal), and the large-n form n (1 - r) / (1 + r) is the form of `months_below_reference_share` (its docstring). What does not map: the program has no function for the exact form n^2 (1-r)^2 / (n (1-r^2) - 2 r (1-r^n)), and `months_below_reference_share` estimates r from the series itself, so the blind check's r = 0.30 and r = 0.10 cannot be passed to it; no 0/1 series of the blind check's lengths and counts has exactly these lag-1 autocorrelations (searched below over every possible number of neighbouring pairs of ones). The two forms are computed here by the test's own arithmetic."""
        for n, ones, r, exact_n_eff, exact_low, exact_high, large_n_eff, large_low, large_high in BLIND_SERIAL_SHARE_CASES:
            share = ones / n
            exact = n * n * (1.0 - r) ** 2 / (n * (1.0 - r * r) - 2.0 * r * (1.0 - r ** n))
            large = n * (1.0 - r) / (1.0 + r)
            self.assertAlmostEqual(exact, exact_n_eff, delta=1e-6)
            self.assertAlmostEqual(large, large_n_eff, delta=1e-6)
            for got, want in zip(mod.wilson_interval(share, exact_n_eff) + mod.wilson_interval(share, large_n_eff), (exact_low, exact_high, large_low, large_high)):
                self.assertAlmostEqual(got, want, delta=1e-6, msg=str((n, ones, r)))
            self.assertAlmostEqual(statsmodels_wilson(share, large_n_eff)[0], large_low, delta=1e-6)
            self.assertAlmostEqual(statsmodels_wilson(share, large_n_eff)[1], large_high, delta=1e-6)
            # The lag-1 autocorrelation of a 0/1 series with `ones` ones depends only on the number of neighbouring pairs of ones (j) and on how many of the two end values are ones (e): sum of neighbouring products of deviations = j - share * (2 * ones - e) + (n - 1) * share^2, over ones * (1 - share). None of the possible values equals the blind check's r exactly.
            closest = min(abs((j - share * (2 * ones - e) + (n - 1) * share ** 2) / (ones * (1.0 - share)) - r) for j in range(0, ones) for e in (0, 1, 2))
            self.assertGreater(closest, 1e-6)

    def test_failure_month_guess_status_gives_each_of_the_four_statuses(self):
        """SIMULATED shares. One case per status, with the literal texts: a constant predictor gives "Not a test of the measures (constant predictor)" whatever the numbers; a share above the guessed 10% and a missing share give "Not decided by the saved results"; a share of at most 10% whose 95% upper end is also at most 10% gives "Confirmed by the upper bound"; a share of at most 10% whose interval reaches above 10% gives "Holds for the counted months; not established beyond them". The four constants of the program are these four texts, all different."""
        self.assertEqual((mod.GUESS_STATUS_CONFIRMED, mod.GUESS_STATUS_IN_SAMPLE, mod.GUESS_STATUS_UNDECIDED, mod.GUESS_STATUS_CONSTANT), (STATUS_CONFIRMED, STATUS_IN_SAMPLE, STATUS_UNDECIDED, STATUS_CONSTANT))
        self.assertEqual(len({STATUS_CONFIRMED, STATUS_IN_SAMPLE, STATUS_UNDECIDED, STATUS_CONSTANT}), 4)
        self.assertEqual(mod.GUESSED_MAX_FAILURE_SHARE, 0.10)
        self.assertEqual(mod.STUDENT_DEFINITION_OF_A_FAILURE_MONTH, STUDENT_DEFINITION_TEXT)
        self.assertEqual(mod.failure_month_guess_status(0.02, 0.06, False), STATUS_CONFIRMED)
        self.assertEqual(mod.failure_month_guess_status(0.05, 0.21, False), STATUS_IN_SAMPLE)
        self.assertEqual(mod.failure_month_guess_status(0.45, 0.72, False), STATUS_UNDECIDED)
        self.assertEqual(mod.failure_month_guess_status(None, None, False), STATUS_UNDECIDED)
        self.assertEqual(mod.failure_month_guess_status(None, 0.05, False), STATUS_UNDECIDED)
        for share, upper in ((0.02, 0.06), (0.05, 0.21), (0.45, 0.72), (None, None), (0.0, 0.0), (1.0, 1.0), (0.10, 0.10)):
            self.assertEqual(mod.failure_month_guess_status(share, upper, True), STATUS_CONSTANT, str((share, upper)))
        # A share above the guessed share is never "confirmed" and never "holds for the counted months", whatever upper end is passed with it.
        for upper in (None, 0.0, 0.05, 0.10, 0.5, 1.0):
            self.assertEqual(mod.failure_month_guess_status(0.11, upper, False), STATUS_UNDECIDED, str(upper))

    def test_failure_month_guess_status_boundaries_and_another_guessed_share(self):
        """SIMULATED shares at the boundaries. "At most" includes the guessed share itself: a share exactly at it is not "not decided", and an upper end exactly at it is "confirmed"; an upper end the smallest float above it is "holds for the counted months". A missing upper end with a share of at most the guessed share is "holds for the counted months" (nothing confirms it). With another guessed share (0.25, 0.5) the same rule holds at that share. On a grid of shares and upper ends the function equals `oracle_guess_status`, which is written from the rule in the docstrings."""
        self.assertEqual(mod.failure_month_guess_status(0.10, 0.10, False), STATUS_CONFIRMED)
        self.assertEqual(mod.failure_month_guess_status(0.10, math.nextafter(0.10, 1.0), False), STATUS_IN_SAMPLE)
        self.assertEqual(mod.failure_month_guess_status(0.10, 0.31, False), STATUS_IN_SAMPLE)
        self.assertEqual(mod.failure_month_guess_status(math.nextafter(0.10, 1.0), 0.31, False), STATUS_UNDECIDED)
        self.assertEqual(mod.failure_month_guess_status(0.0, 0.10, False), STATUS_CONFIRMED)
        self.assertEqual(mod.failure_month_guess_status(0.0, 0.0, False), STATUS_CONFIRMED)
        self.assertEqual(mod.failure_month_guess_status(0.05, None, False), STATUS_IN_SAMPLE)
        self.assertEqual(mod.failure_month_guess_status(0.10, None, False), STATUS_IN_SAMPLE)
        self.assertEqual(mod.failure_month_guess_status(0.2, 0.24, False, guessed_max_share=0.25), STATUS_CONFIRMED)
        self.assertEqual(mod.failure_month_guess_status(0.2, 0.25, False, guessed_max_share=0.25), STATUS_CONFIRMED)
        self.assertEqual(mod.failure_month_guess_status(0.2, 0.26, False, guessed_max_share=0.25), STATUS_IN_SAMPLE)
        self.assertEqual(mod.failure_month_guess_status(0.25, 0.4, False, guessed_max_share=0.25), STATUS_IN_SAMPLE)
        self.assertEqual(mod.failure_month_guess_status(0.26, 0.4, False, guessed_max_share=0.25), STATUS_UNDECIDED)
        self.assertEqual(mod.failure_month_guess_status(0.2, 0.24, False), STATUS_UNDECIDED)
        self.assertEqual(mod.failure_month_guess_status(0.45, 0.49, False, guessed_max_share=0.5), STATUS_CONFIRMED)
        self.assertEqual(mod.failure_month_guess_status(0.45, 0.49, True, guessed_max_share=0.5), STATUS_CONSTANT)
        grid = (0.0, 0.03, 0.1, 0.100001, 0.25, 0.3, 0.5, 1.0)
        n_compared = 0
        for guessed in (0.10, 0.25, 0.5):
            for share in grid:
                for upper in grid:
                    if upper < share:
                        continue
                    for constant in (False, True):
                        self.assertEqual(mod.failure_month_guess_status(share, upper, constant, guessed), oracle_guess_status(share, upper, constant, guessed), str((share, upper, constant, guessed)))
                        n_compared += 1
        self.assertEqual(n_compared, 3 * 36 * 2)

    def test_failure_month_guess_status_from_counts_of_months(self):
        """SIMULATED counts of months, through `months_below_reference_share`: 60 months of which none is below the reference: the Wilson upper end (statsmodels: 0.0602) is below 10%, "confirmed"; 12 months, none below: the upper end (0.2425) is above 10%, "holds for the counted months"; 60 months, 3 below, spread out: share 5%, upper end 13.7%, "holds for the counted months"; 11 months, 5 below: "not decided". The statsmodels values are asserted first, so the expectation does not rest on the program."""
        cases = (
            ([0] * 60, STATUS_CONFIRMED),
            ([0] * 12, STATUS_IN_SAMPLE),
            ([1 if i in (7, 27, 47) else 0 for i in range(60)], STATUS_IN_SAMPLE),
            ([1, 1, 1, 1, 0, 0, 0, 0, 1, 0, 0], STATUS_UNDECIDED),
            ([0] * 199, STATUS_CONFIRMED),
        )
        for pattern, want in cases:
            n = len(pattern)
            share = sum(pattern) / n
            # Every pattern except the fourth has no positive lag-1 autocorrelation, so the effective number is n.
            upper = float(proportion_confint(sum(pattern), n, alpha=0.05, method="wilson")[1])
            if want == STATUS_CONFIRMED:
                self.assertLessEqual(upper, 0.10)
            elif want == STATUS_IN_SAMPLE:
                self.assertLessEqual(share, 0.10)
                self.assertGreater(upper, 0.10)
            else:
                self.assertGreater(share, 0.10)
            out = mod.months_below_reference_share([-0.01 if flag else 0.02 for flag in pattern], [0.0] * n)
            self.assertEqual(mod.failure_month_guess_status(out["share_below_reference"], out["wilson95_high"], False), want, str(pattern))
            self.assertEqual(mod.failure_month_guess_status(out["share_below_reference"], out["wilson95_high"], True), STATUS_CONSTANT, str(pattern))
        self.assertAlmostEqual(float(proportion_confint(0, 60, alpha=0.05, method="wilson")[1]), 0.0602, delta=5e-5)
        self.assertAlmostEqual(float(proportion_confint(0, 12, alpha=0.05, method="wilson")[1]), 0.2425, delta=5e-5)

    def test_longest_run_above_reference_equals_brute_force(self):
        """SIMULATED month series. Hand cases first: a run is ended by a month at the reference (a tie), by a month below it and by a month where either value is missing; of two runs of the same length the earlier is returned; no month above gives None. Then 300 SIMULATED series from a fixed seed (lengths 0 to 14, values on a coarse grid so that ties occur, some values missing) against `oracle_longest_run_above` (brute force over every window)."""
        months = ["SIMULATED-%02d" % i for i in range(1, 9)]
        reference = [0.5] * 8
        self.assertEqual(mod.longest_run_above_reference(months, [0.6, 0.7, 0.5, 0.6, 0.6, 0.6, 0.4, 0.9], reference), {"first_month": "SIMULATED-04", "last_month": "SIMULATED-06", "n_months": 3})
        self.assertEqual(mod.longest_run_above_reference(months, [0.6, 0.7, None, 0.6, 0.6, 0.4, 0.9, 0.9], reference), {"first_month": "SIMULATED-01", "last_month": "SIMULATED-02", "n_months": 2})
        self.assertEqual(mod.longest_run_above_reference(months, [0.6] * 8, [0.5, 0.5, 0.5, None, 0.5, 0.5, 0.5, 0.5]), {"first_month": "SIMULATED-05", "last_month": "SIMULATED-08", "n_months": 4})
        self.assertEqual(mod.longest_run_above_reference(months, [0.6] * 8, reference), {"first_month": "SIMULATED-01", "last_month": "SIMULATED-08", "n_months": 8})
        self.assertEqual(mod.longest_run_above_reference(months, [0.4, 0.5, 0.4, 0.5, 0.6, 0.5, 0.4, 0.5], reference), {"first_month": "SIMULATED-05", "last_month": "SIMULATED-05", "n_months": 1})
        self.assertIsNone(mod.longest_run_above_reference(months, [0.5] * 8, reference))
        self.assertIsNone(mod.longest_run_above_reference(months, [0.4, None] * 4, reference))
        self.assertIsNone(mod.longest_run_above_reference([], [], []))
        rng = np.random.default_rng(20261224)
        lengths_seen = set()
        for _ in range(300):
            n = int(rng.integers(0, 15))
            names = ["SIMULATED-%02d" % i for i in range(n)]
            model = [None if rng.random() < 0.12 else float(rng.integers(0, 4)) / 10.0 for _ in range(n)]
            ref = [None if rng.random() < 0.08 else float(rng.integers(0, 3)) / 10.0 for _ in range(n)]
            want = oracle_longest_run_above(names, model, ref)
            self.assertEqual(mod.longest_run_above_reference(names, model, ref), want, str((model, ref)))
            lengths_seen.add(want["n_months"] if want else 0)
        self.assertGreaterEqual(len(lengths_seen), 5)

    def test_time_block_interval_calibration_matches_scipy_and_the_blind_check(self):
        """SIMULATED records that hold only the two saved paired comparisons with their numbers of time blocks. For every distinct number of blocks of at least 2, in ascending order, the coverage of the saved normal-reference interval is 2 * T(z; blocks - 1) - 1 (oracle: `scipy.stats.t.cdf` at `scipy.stats.norm.ppf(0.975)`), and the Student-t interval covers with 0.95. Missing comparisons, a missing number of blocks, zero and one block are left out. With 14 blocks the value is the blind second derivation's coverage of the normal interval for 14 equal weights (0.928207, case C of `BLIND_WEIGHT_CASES`), and equals `coverage_of_weighted_mean_interval` for 14 equal weights. No record gives an empty list."""
        records = [
            {"vs_null_ref": {"tb_n_folds": 5}, "vs_intercept": {"tb_n_folds": 5}},
            {"vs_null_ref": {"tb_n_folds": 14}, "vs_intercept": None},
            {"vs_null_ref": {"tb_n_folds": 3}, "vs_intercept": {"tb_n_folds": 2}},
            {"vs_null_ref": {"tb_n_folds": 1}, "vs_intercept": {"tb_n_folds": 0}},
            {"vs_null_ref": {"tb_n_folds": None}, "vs_intercept": {}},
            {"vs_null_ref": None},
            {},
            {"vs_null_ref": {"delta_ipw": 0.1}, "vs_intercept": {"tb_n_folds": 5.0}},
        ]
        rows = mod.time_block_interval_calibration(records)
        self.assertEqual([r["n_time_blocks"] for r in rows], [2, 3, 5, 14])
        z = float(st.norm.ppf(0.975))
        for row in rows:
            self.assertEqual(sorted(row), ["coverage_of_nominal_95pct_interval_saved_method_normal_reference", "coverage_of_nominal_95pct_interval_student_t_of_this_module", "n_time_blocks"])
            self.assertAlmostEqual(row["coverage_of_nominal_95pct_interval_saved_method_normal_reference"], 2.0 * float(st.t.cdf(z, row["n_time_blocks"] - 1)) - 1.0, delta=1e-12)
            self.assertEqual(row["coverage_of_nominal_95pct_interval_student_t_of_this_module"], 0.95)
            self.assertLess(row["coverage_of_nominal_95pct_interval_saved_method_normal_reference"], 0.95)
        by_blocks = {r["n_time_blocks"]: r["coverage_of_nominal_95pct_interval_saved_method_normal_reference"] for r in rows}
        # Hand value for 2 blocks: one degree of freedom is the Cauchy distribution, 2 * (1/2 + atan(1.959964) / pi) - 1 = 2 * atan(1.959964) / pi = 2 * 1.09901 / 3.14159 = 0.69965.
        self.assertAlmostEqual(by_blocks[2], 2.0 * math.atan(z) / math.pi, delta=1e-12)
        self.assertAlmostEqual(by_blocks[2], 0.69965, delta=5e-6)
        self.assertAlmostEqual(by_blocks[14], BLIND_WEIGHT_CASES[2][8], delta=1e-6)
        self.assertAlmostEqual(by_blocks[14], mod.coverage_of_weighted_mean_interval([(14, 1.0 / 14)], z), delta=1e-9)
        self.assertEqual(sorted(by_blocks.values()), [by_blocks[b] for b in (2, 3, 5, 14)])
        self.assertEqual(mod.time_block_interval_calibration([]), [])
        self.assertEqual(mod.time_block_interval_calibration([{"vs_null_ref": {"tb_n_folds": 1}}, {}]), [])


# ----------------------------------------------------------------------------------------------------------------------
# B. Small pure helpers and the disk functions
# ----------------------------------------------------------------------------------------------------------------------

class SmallHelperAndDiskTests(unittest.TestCase):
    """SIMULATED texts and files only; files are written inside `tempfile.TemporaryDirectory()`."""

    def test_set_kind_and_result_identifier_helpers(self):
        """The quadrant kind is the first two characters of the label; the entry key is the result identifier without its "::train_to_YYYY-MM" suffix; the cutoff is that suffix, or None."""
        self.assertEqual(mod.set_kind_of("Q4_18"), "Q4")
        self.assertEqual(mod.set_kind_of("Q4_18_rows_of_Q4_22"), "Q4")
        self.assertEqual(mod.set_kind_of("Q3_22"), "Q3")
        self.assertEqual(mod.set_kind_of("Q2_18"), "Q2")
        self.assertEqual(mod.entry_key_of_result_id(FIXED8 + "::train_to_2018-12"), FIXED8)
        self.assertEqual(mod.entry_key_of_result_id(FIXED8), FIXED8)
        self.assertEqual(mod.entry_key_of_result_id("SIMULATED::train_to_x::name::train_to_2022-12"), "SIMULATED::train_to_x::name")
        self.assertEqual(mod.train_cutoff_of_result_id(FIXED8 + "::train_to_2018-12"), "2018-12")
        self.assertEqual(mod.train_cutoff_of_result_id(FIXED14 + "::train_to_2022-12"), "2022-12")
        self.assertIsNone(mod.train_cutoff_of_result_id(FIXED8))

    def test_parse_markdown_table_rows_heading_table_end_and_cell_counts(self):
        """SIMULATED Markdown. The heading is the first line that STARTS with the given text (a line that only contains it does not count). The table is the first pipe table after it: header cells and body cells are stripped, the separator line is not a row, the table ends at the first line that is not a table line, and a later table is not read. A row with another number of cells is returned as it is (a pipe inside a cell splits it)."""
        text = "\n".join([
            "SIMULATED line that mentions ### H one in the middle",
            "| not | this |",
            "| :- | :- |",
            "| x | y |",
            "### H one (SIMULATED)",
            "",
            "SIMULATED paragraph before the table.",
            "",
            "|  A  | B |",
            "| :- | -: |",
            "| a1 |  b1  |",
            "| a2 | b2 | extra |",
            "| a3 |",
            "| --- | --- |",
            "SIMULATED paragraph after the table.",
            "| C | D |",
            "| :- | :- |",
            "| c1 | d1 |",
            "### H one again (SIMULATED)",
            "| E |",
            "| - |",
            "| e1 |",
        ])
        header, rows = mod.parse_markdown_table_rows(text, "### H one")
        self.assertEqual(header, ["A", "B"])
        self.assertEqual(rows, [["a1", "b1"], ["a2", "b2", "extra"], ["a3"], ["---", "---"]])
        # The second heading that starts with the same text is found only by a longer start text.
        self.assertEqual(mod.parse_markdown_table_rows(text, "### H one again"), (["E"], [["e1"]]))

    def test_parse_markdown_table_rows_stops_at_the_next_heading_and_reports_missing_parts(self):
        """SIMULATED Markdown. Reading goes no further than the next heading line: a table after it is not taken. A missing heading and a heading without a table both give ([], [])."""
        text = "\n".join(["### H one", "", "SIMULATED paragraph, no table here.", "", "## H two", "| C | D |", "| :- | :- |", "| c1 | d1 |"])
        self.assertEqual(mod.parse_markdown_table_rows(text, "### H one"), ([], []))
        self.assertEqual(mod.parse_markdown_table_rows(text, "### H missing"), ([], []))
        self.assertEqual(mod.parse_markdown_table_rows("", "### H one"), ([], []))
        self.assertEqual(mod.parse_markdown_table_rows(text, "## H two"), (["C", "D"], [["c1", "d1"]]))
        # A heading in the middle of a table ends it.
        cut = "\n".join(["### H one", "| A | B |", "| :- | :- |", "| a1 | b1 |", "#### H deeper", "| a2 | b2 |"])
        self.assertEqual(mod.parse_markdown_table_rows(cut, "### H one"), (["A", "B"], [["a1", "b1"]]))

    def test_parse_markdown_table_rows_header_only_table_takes_no_rows_from_a_later_table(self):
        """SIMULATED Markdown. The docstring promises the rows "of the first Markdown pipe table that follows" the heading. Here the first table has a header and a separator line and no body row, a paragraph follows, and then a second table: the first table has no rows, so the result must be (["A", "B"], []).

        The program of 2026-12-20 failed this test: it returned (["A", "B"], [["C", "D"], [":-", ":-"], ["c1", "d1"]]), the header, separator and row of the second table as body rows of the first, because a line that is not a table line ended the table only after a body row had been read. The program of 2026-12-21 ends a table at the first line after its header that is not a table line (its docstring says so), and passes. Further cases of the same rule: a blank line alone between the two tables; a header line without a separator line; and a later table that is still found under its own heading."""
        text = "\n".join(["### H one", "", "| A | B |", "| :- | :- |", "", "SIMULATED paragraph.", "", "| C | D |", "| :- | :- |", "| c1 | d1 |", "", "### H two"])
        self.assertEqual(mod.parse_markdown_table_rows(text, "### H one"), (["A", "B"], []))
        blank_only = "\n".join(["### H one", "| A | B |", "| :- | :- |", "", "| C | D |", "| :- | :- |", "| c1 | d1 |"])
        self.assertEqual(mod.parse_markdown_table_rows(blank_only, "### H one"), (["A", "B"], []))
        no_separator = "\n".join(["### H one", "| A | B |", "SIMULATED paragraph.", "| C | D |", "| :- | :- |", "| c1 | d1 |"])
        self.assertEqual(mod.parse_markdown_table_rows(no_separator, "### H one"), (["A", "B"], []))
        later = "\n".join(["### H one", "", "| A | B |", "| :- | :- |", "", "SIMULATED paragraph.", "", "### H two", "SIMULATED paragraph.", "| C | D |", "| :- | :- |", "| c1 | d1 |", "", "SIMULATED end.", "| E | F |"])
        self.assertEqual(mod.parse_markdown_table_rows(later, "### H one"), (["A", "B"], []))
        self.assertEqual(mod.parse_markdown_table_rows(later, "### H two"), (["C", "D"], [["c1", "d1"]]))
        # Text before the table does not end the search for it: the table is the first one after the heading.
        self.assertEqual(mod.parse_markdown_table_rows("\n".join(["### H one", "SIMULATED paragraph.", "", "SIMULATED paragraph.", "| A |", "| - |", "| a1 |", "| a2 |", "", "| a3 |"]), "### H one"), (["A"], [["a1"], ["a2"]]))

    def test_parse_ledger(self):
        """SIMULATED tab-separated ledger text: one dict per data line, keyed by the header; blank lines are skipped; an empty text gives an empty list."""
        text = "row\ttimestamp\tevent_type\n\n1\tSIMULATED-TIME-01\tSIMULATED_EVENT_A\n2\tSIMULATED-TIME-02\tSIMULATED_EVENT_B\n   \n"
        self.assertEqual(mod.parse_ledger(text), [{"row": "1", "timestamp": "SIMULATED-TIME-01", "event_type": "SIMULATED_EVENT_A"}, {"row": "2", "timestamp": "SIMULATED-TIME-02", "event_type": "SIMULATED_EVENT_B"}])
        self.assertEqual(mod.parse_ledger(""), [])
        self.assertEqual(mod.parse_ledger("row\ttimestamp\tevent_type\n"), [])
        rows = mod.parse_ledger(sim_ledger_text())
        self.assertEqual([r["event_type"] for r in rows], list(SIM_LEDGER_EVENTS))
        self.assertEqual(rows[1]["timestamp"], "SIMULATED-TIME-02")

    def test_pick_and_md_table(self):
        """SIMULATED records. `pick` keeps the records whose fields equal all the given values; `md_table` renders a header line, an alignment line and one line per row."""
        records = [{"a": 1, "b": "x"}, {"a": 1, "b": "y"}, {"a": 2, "b": "x"}, {"b": "x"}]
        self.assertEqual(mod.pick(records, a=1), [{"a": 1, "b": "x"}, {"a": 1, "b": "y"}])
        self.assertEqual(mod.pick(records, a=1, b="x"), [{"a": 1, "b": "x"}])
        self.assertEqual(mod.pick(records, a=3), [])
        self.assertEqual(mod.pick(records), records)
        self.assertEqual(mod.pick(records, a=None), [{"b": "x"}])
        self.assertEqual(mod.md_table(["H1", "H2"], [["a", 1], ["b", 2.5]]), "| H1 | H2 |\n| :- | :- |\n| a | 1 |\n| b | 2.5 |")
        self.assertEqual(mod.md_table(["H1"], []), "| H1 |\n| :- |")

    def test_number_formatters(self):
        """The four formatters and their text for a missing value. The density factors are the ones that the report's own definition text states: +0.05 is x1.122, +0.10 is x1.259, -0.05 is x0.891, -0.10 is x0.794."""
        self.assertEqual(mod.f_gain(0.5), "+0.5000")
        self.assertEqual(mod.f_gain(-0.25, 2), "-0.25")
        self.assertEqual(mod.f_gain(0.0), "+0.0000")
        self.assertEqual(mod.f_gain(None), "n/a")
        self.assertEqual(mod.f_num(1.5), "1.5000")
        self.assertEqual(mod.f_num(-0.125, 3), "-0.125")
        self.assertEqual(mod.f_num(2, 0), "2")
        self.assertEqual(mod.f_num(None), "n/a")
        self.assertEqual(mod.f_pct(0.125), "12.5%")
        self.assertEqual(mod.f_pct(0.5, 0), "50%")
        self.assertEqual(mod.f_pct(1.0), "100.0%")
        self.assertEqual(mod.f_pct(None), "n/a")
        self.assertEqual(mod.f_factor(0.0), "x1.000")
        self.assertEqual(mod.f_factor(1.0), "x10.000")
        self.assertEqual(mod.f_factor(0.05), "x1.122")
        self.assertEqual(mod.f_factor(0.10), "x1.259")
        self.assertEqual(mod.f_factor(-0.05), "x0.891")
        self.assertEqual(mod.f_factor(-0.10), "x0.794")
        self.assertEqual(mod.f_factor(None), "n/a")

    def test_canonical_json(self):
        """Sorted keys, two-space indent, one trailing newline, non-ASCII text kept as it is, and NaN or infinity refused."""
        text = mod.canonical_json({"b": 1, "a": {"d": [1, 2.5, None], "c": "SIMULATED é"}})
        self.assertEqual(text, '{\n  "a": {\n    "c": "SIMULATED é",\n    "d": [\n      1,\n      2.5,\n      null\n    ]\n  },\n  "b": 1\n}\n')
        self.assertEqual(json.loads(text), {"a": {"c": "SIMULATED é", "d": [1, 2.5, None]}, "b": 1})
        self.assertEqual(mod.canonical_json({"x": 1, "y": 2}), mod.canonical_json({"y": 2, "x": 1}))
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                mod.canonical_json({"value": bad})

    def test_write_text_guarded(self):
        """SIMULATED text in a temporary directory: "written" for a new file (parent folders are made), "unchanged" for the same content, `OutputExistsError` for other content without `overwrite` (the file is left as it was), "replaced" with it."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "SIMULATED sub" / "deeper" / "SIMULATED.txt"
            self.assertEqual(mod.write_text_guarded(path, "SIMULATED text é\n", False), "written")
            self.assertEqual(path.read_text(encoding="utf-8"), "SIMULATED text é\n")
            self.assertEqual(mod.write_text_guarded(str(path), "SIMULATED text é\n", False), "unchanged")
            self.assertEqual(mod.write_text_guarded(path, "SIMULATED text é\n", True), "unchanged")
            with self.assertRaises(mod.OutputExistsError):
                mod.write_text_guarded(path, "SIMULATED other text\n", False)
            self.assertEqual(path.read_text(encoding="utf-8"), "SIMULATED text é\n")
            self.assertEqual(mod.write_text_guarded(path, "SIMULATED other text\n", True), "replaced")
            self.assertEqual(path.read_text(encoding="utf-8"), "SIMULATED other text\n")

    def test_same_bytes_on_disk(self):
        """SIMULATED bytes in a temporary directory: True for exactly the same bytes, False for other bytes of the same length, for a prefix, for a longer content and for an empty content against a file that is not empty; an empty file equals empty bytes. The file is read only when its size equals the length of the content (docstring): `Path.read_bytes` is counted through a wrapper, and it is not called for a content of another length."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "SIMULATED.bin"
            payload = b"SIMULATED bytes \x00\x01\xff\n" * 5
            path.write_bytes(payload)
            self.assertIs(mod.same_bytes_on_disk(path, payload), True)
            self.assertIs(mod.same_bytes_on_disk(str(path), payload), True)
            self.assertIs(mod.same_bytes_on_disk(path, payload[:-1] + b"X"), False)
            self.assertIs(mod.same_bytes_on_disk(path, payload[:-1]), False)
            self.assertIs(mod.same_bytes_on_disk(path, payload + b"X"), False)
            self.assertIs(mod.same_bytes_on_disk(path, b""), False)
            empty = Path(tmp) / "SIMULATED_empty.bin"
            empty.write_bytes(b"")
            self.assertIs(mod.same_bytes_on_disk(empty, b""), True)
            self.assertIs(mod.same_bytes_on_disk(empty, b"S"), False)
            calls = []
            real_read_bytes = Path.read_bytes

            def counting_read_bytes(self_path):
                calls.append(str(self_path))
                return real_read_bytes(self_path)

            with mock.patch.object(Path, "read_bytes", counting_read_bytes):
                self.assertIs(mod.same_bytes_on_disk(path, payload + b"SIMULATED longer"), False)
                self.assertIs(mod.same_bytes_on_disk(path, b"S"), False)
                self.assertEqual(calls, [])
                self.assertIs(mod.same_bytes_on_disk(path, payload), True)
                self.assertIs(mod.same_bytes_on_disk(path, payload[:-1] + b"X"), False)
                self.assertEqual(calls, [str(path), str(path)])
            self.assertEqual(path.read_bytes(), payload)

    def test_write_bytes_guarded_states_and_a_refused_write_changes_nothing(self):
        """SIMULATED bytes in a temporary directory. "written" for a new file (missing parent folders are made); "unchanged" for the same bytes, with and without `overwrite`, and the file is not written again (its modification time in nanoseconds stays); other bytes without `overwrite` raise `OutputExistsError` whose text names `--overwrite`, and the file holds the same bytes as before, also when the other bytes have the same length; with `overwrite` the state is "replaced" and the file holds the new bytes. No other file appears in the folder."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "SIMULATED sub" / "deeper" / "SIMULATED.bin"
            first = b"\x89SIMULATED first bytes\x00\xff\r\n"
            self.assertEqual(mod.write_bytes_guarded(path, first, False), "written")
            self.assertEqual(path.read_bytes(), first)
            stamp = path.stat().st_mtime_ns
            self.assertEqual(mod.write_bytes_guarded(path, first, False), "unchanged")
            self.assertEqual(mod.write_bytes_guarded(str(path), first, True), "unchanged")
            self.assertEqual(path.stat().st_mtime_ns, stamp)
            for other in (b"SIMULATED other bytes", first[:-1] + b"X", b"", first + b"X"):
                with self.assertRaises(mod.OutputExistsError) as caught:
                    mod.write_bytes_guarded(path, other, False)
                self.assertIn("--overwrite", str(caught.exception))
                self.assertEqual(path.read_bytes(), first, str(other))
                self.assertEqual(path.stat().st_mtime_ns, stamp, str(other))
            self.assertEqual(mod.write_bytes_guarded(path, b"SIMULATED other bytes", True), "replaced")
            self.assertEqual(path.read_bytes(), b"SIMULATED other bytes")
            self.assertEqual(mod.write_bytes_guarded(path, b"", True), "replaced")
            self.assertEqual(path.read_bytes(), b"")
            self.assertEqual(mod.write_bytes_guarded(path, b"", False), "unchanged")
            self.assertEqual(sorted(str(p.relative_to(tmp)) for p in Path(tmp).rglob("*") if p.is_file()), [str(Path("SIMULATED sub") / "deeper" / "SIMULATED.bin")])
            # A new file directly with `overwrite` is "written", not "replaced".
            self.assertEqual(mod.write_bytes_guarded(Path(tmp) / "SIMULATED_second.bin", first, True), "written")

    def test_write_text_guarded_writes_utf8_bytes_without_newline_translation(self):
        """SIMULATED text in a temporary directory. `write_text_guarded` writes the UTF-8 bytes of the text as they are (no byte-order mark, no translation of line ends), compares by bytes (a file that differs only in a line end is other content), and a refused write leaves the bytes on disk unchanged."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "SIMULATED.txt"
            text = "SIMULATED text é ü\nsecond line\r\nthird line\n"
            self.assertEqual(mod.write_text_guarded(path, text, False), "written")
            self.assertEqual(path.read_bytes(), text.encode("utf-8"))
            self.assertEqual(mod.write_text_guarded(path, text, False), "unchanged")
            with self.assertRaises(mod.OutputExistsError):
                mod.write_text_guarded(path, text.replace("\r\n", "\n"), False)
            with self.assertRaises(mod.OutputExistsError):
                mod.write_text_guarded(path, text + " ", False)
            self.assertEqual(path.read_bytes(), text.encode("utf-8"))
            self.assertEqual(mod.write_text_guarded(path, text + " ", True), "replaced")
            self.assertEqual(path.read_bytes(), (text + " ").encode("utf-8"))

    def test_outputs_that_would_be_refused(self):
        """SIMULATED planned outputs in a temporary directory: one that does not exist, one that exists with the same text, one that exists with the same bytes, one that exists with other text, one that exists with other bytes. Without `overwrite` exactly the two with other content are returned, as paths, in the order of the plan; text is compared as UTF-8. With `overwrite` the list is empty. An empty plan gives an empty list. The function writes nothing: every file holds the same bytes afterwards and the missing one is still missing. Planted defect, as a check of this test: when the text on disk is changed by one character, the path of that output joins the list."""
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            content = {"SIMULATED_same.txt": "SIMULATED é same\n", "SIMULATED_same.bin": b"\x89SIMULATED same\x00", "SIMULATED_other.txt": "SIMULATED planned text\n", "SIMULATED_other.bin": b"SIMULATED planned bytes"}
            on_disk = {"SIMULATED_same.txt": content["SIMULATED_same.txt"].encode("utf-8"), "SIMULATED_same.bin": content["SIMULATED_same.bin"], "SIMULATED_other.txt": "SIMULATED text on disk\n".encode("utf-8"), "SIMULATED_other.bin": b"SIMULATED bytes on disk"}
            for name, data in on_disk.items():
                (folder / name).write_bytes(data)
            planned = [(folder / "SIMULATED_missing.txt", "SIMULATED new\n"), (folder / "SIMULATED_same.txt", content["SIMULATED_same.txt"]), (str(folder / "SIMULATED_other.bin"), content["SIMULATED_other.bin"]), (folder / "SIMULATED_same.bin", content["SIMULATED_same.bin"]), (folder / "SIMULATED_other.txt", content["SIMULATED_other.txt"])]
            refused = mod.outputs_that_would_be_refused(planned, False)
            self.assertEqual(refused, [folder / "SIMULATED_other.bin", folder / "SIMULATED_other.txt"])
            self.assertTrue(all(isinstance(p, Path) for p in refused))
            self.assertEqual(mod.outputs_that_would_be_refused(planned, True), [])
            self.assertEqual(mod.outputs_that_would_be_refused([], False), [])
            self.assertEqual(mod.outputs_that_would_be_refused(planned[:2], False), [])
            self.assertEqual({p.name: p.read_bytes() for p in folder.iterdir()}, on_disk)
            (folder / "SIMULATED_same.txt").write_bytes(content["SIMULATED_same.txt"].replace("é", "e").encode("utf-8"))
            self.assertEqual(mod.outputs_that_would_be_refused(planned, False), [folder / "SIMULATED_same.txt", folder / "SIMULATED_other.bin", folder / "SIMULATED_other.txt"])
            # What the list says is what a guarded write does: each refused path raises, each other path does not.
            for path, data in planned:
                if Path(path) in mod.outputs_that_would_be_refused(planned, False):
                    with self.assertRaises(mod.OutputExistsError):
                        (mod.write_text_guarded if isinstance(data, str) else mod.write_bytes_guarded)(path, data, False)
                else:
                    self.assertIn((mod.write_text_guarded if isinstance(data, str) else mod.write_bytes_guarded)(path, data, False), ("written", "unchanged"))

    def test_family_text_writes_the_product_only_for_the_complete_family(self):
        """`_family_text(n)` describes the family of comparisons of the fixed measures. The complete family holds 2 sets of measures x 2 views x 6 base evaluation sets x 2 questions = 48 comparisons (the number of base steps is counted here from the program's tuple and asserted to be 6). Only for 48 is the product written as equal to the number of comparisons; for every other number the text gives that number and says what the complete family would hold, and no "= n comparisons"."""
        self.assertEqual(len(mod.BASE_STEPS), 6)
        self.assertEqual(mod._family_text(48), "2 sets of measures x 2 views x 6 evaluation sets x 2 questions = 48 comparisons")
        for n in (0, 1, 24, 44, 47, 49, 96):
            text = mod._family_text(n)
            self.assertEqual(text, "%d comparisons; the complete family of 2 sets of measures x 2 views x 6 evaluation sets x 2 questions would hold 48" % n)
            self.assertTrue(text.startswith("%d comparisons" % n))
            self.assertNotIn("= %d comparisons" % n, text)
            self.assertNotIn("= 48 comparisons", text)

    def test_below_range_text(self):
        """SIMULATED rows of months below the reference. Without rows: "n/a". When every row counts the same number of months: the range of the counts "of N months" (one number when all counts are equal). When the rows count different numbers of months, counts cannot be compared, so the text is the range of the shares "of the months" (one share when all are equal)."""
        def row(n_months, n_below):
            return {"n_months": n_months, "n_months_below_reference": n_below, "share_below_reference": n_below / n_months}

        self.assertEqual(mod._below_range_text([]), "n/a")
        self.assertEqual(mod._below_range_text(None), "n/a")
        self.assertEqual(mod._below_range_text([row(94, 14), row(94, 10), row(94, 12)]), "10 to 14 of 94 months")
        self.assertEqual(mod._below_range_text([row(11, 5)]), "5 of 11 months")
        self.assertEqual(mod._below_range_text([row(10, 0), row(10, 0)]), "0 of 10 months")
        self.assertEqual(mod._below_range_text([row(12, 6), row(11, 5)]), "45.5% to 50.0% of the months")
        self.assertEqual(mod._below_range_text([row(10, 5), row(12, 6)]), "50.0% of the months")
        self.assertEqual(mod._below_range_text([row(8, 1), row(10, 0), row(16, 4)]), "0.0% to 25.0% of the months")

    def test_read_bounded(self):
        """SIMULATED bytes in a temporary directory: the bytes, their SHA-256 (oracle: `hashlib`) and the size come back; a file of exactly the cap is read; one byte more raises `InputTooLargeError`."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "SIMULATED.bin"
            payload = b"SIMULATED bytes \x00\x01\xff" * 7
            path.write_bytes(payload)
            data, digest, size = mod.read_bounded(str(path))
            self.assertIsInstance(data, bytes)
            self.assertEqual(data, payload)
            self.assertEqual(digest, hashlib.sha256(payload).hexdigest())
            self.assertEqual(size, len(payload))
            self.assertEqual(mod.read_bounded(path, max_bytes=len(payload))[2], len(payload))
            with self.assertRaises(mod.InputTooLargeError):
                mod.read_bounded(path, max_bytes=len(payload) - 1)
            empty = Path(tmp) / "SIMULATED_empty.bin"
            empty.write_bytes(b"")
            self.assertEqual(mod.read_bounded(empty), (b"", hashlib.sha256(b"").hexdigest(), 0))


# ----------------------------------------------------------------------------------------------------------------------
# C. End to end on SIMULATED inputs
# ----------------------------------------------------------------------------------------------------------------------

class EndToEndOnSimulatedInputsTests(unittest.TestCase):
    """`build_summary(load_inputs(...))` and `render_report` on the consistent SIMULATED fixture (see the hand count in the module docstring)."""

    def test_summary_counts_inputs_and_parameters(self):
        """The counts of the hand count in the module docstring; one input entry per file with the SHA-256 and size of the SIMULATED file as written; the thresholds as the SIMULATED Stage 5 summary holds them."""
        sim, loaded, summary = baseline()
        self.assertEqual(summary["schema_version"], mod.SCHEMA_VERSION)
        self.assertEqual(summary["counts"], {"n_result_head_records": 198, "n_cells": 66, "n_inventory_rows": 24})
        self.assertEqual(len(summary["cells"]), 66)
        self.assertEqual(len(summary["leaderboards"]), 64)
        self.assertEqual(len(summary["inventory"]), 24)
        expected_names = sorted([name for _, name in mod.STEP_SUMMARY_FILES] + [mod.S5_FILE, mod.LOCK_FILE, mod.Q1_18_FILE, mod.STAGE5_FILE, mod.LEDGER_FILE, mod.STAGE5_REPORT_NAME])
        self.assertEqual(sorted(summary["inputs"]), expected_names)
        self.assertEqual(len(expected_names), 13)
        for name, obj in sim["json"].items():
            data = (json.dumps(obj, sort_keys=True, indent=1, allow_nan=False) + "\n").encode("utf-8")
            self.assertEqual(summary["inputs"][name], {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}, name)
        ledger = sim["ledger_text"].encode("utf-8")
        self.assertEqual(summary["inputs"][mod.LEDGER_FILE], {"sha256": hashlib.sha256(ledger).hexdigest(), "bytes": len(ledger)})
        thresholds = summary["parameters"]["smallest_gain_worth_collecting_by_view_and_head_fixed_before_the_test"]
        self.assertEqual(thresholds, {"h1": {PRIMARY: 0.003, COMPANION: 0.004}, "tier1": {PRIMARY: 0.02, COMPANION: 0.025}})
        self.assertEqual(summary["parameters"]["fdr_level"], 0.05)
        self.assertEqual(summary["parameters"]["n_eff_min_for_frame"], 30.0)
        # The schema version of the program of 2026-12-21, the student's definition of a failure month (the sentence as the main conversation's brief gave it) and the guessed share, as literals.
        self.assertEqual(summary["schema_version"], EXPECTED_SCHEMA_VERSION)
        self.assertEqual(summary["parameters"]["failure_month_definition_of_the_student"], STUDENT_DEFINITION_TEXT)
        self.assertEqual(summary["parameters"]["guessed_max_failure_share"], 0.10)
        # No key of the summary holds the word "fail" except the three that name the student's definition and guess.
        self.assertEqual(sorted({str(key) for key in walk_keys(summary) if "fail" in str(key).lower()}), ["failure_month_definition_of_the_student", "guess_of_at_most_10pct_failure_months", "guessed_max_failure_share"])
        self.assertIn("months_below_reference", summary)

    def test_consistent_fixture_passes_every_consistency_check(self):
        """Every one of the 12 consistency checks passes on the consistent SIMULATED fixture, and each check looked at the number of items of the hand count: 198 records (scores, against `null_ref` and against the intercept-only reference), 396 paired differences (2 per record), 99 records under the companion spread model, 66 cells (for the spread of each of the two reference scores), 34 cells with both markets ((8 labels x 2 views + 1) x 2 spread models in group A), 4 pairs of row-key hashes (2 later-years labels x 2 views), 8 ledger events."""
        _, _, summary = baseline()
        checks = summary["consistency_checks"]
        self.assertEqual(len(EXPECTED_CHECK_NAMES), 12)
        self.assertEqual(len(checks), 12)
        self.assertEqual(sorted(checks), sorted(EXPECTED_CHECK_NAMES))
        self.assertEqual(checks["score_minus_intercept_only_reference_equals_paired_gain"]["n_checked"], 198)
        self.assertLess(checks["score_minus_intercept_only_reference_equals_paired_gain"]["max_abs_difference"], 1e-12)
        self.assertEqual(checks["intercept_only_reference_score_same_for_every_entry_of_a_cell"]["n_cells_checked"], 66)
        self.assertLess(checks["intercept_only_reference_score_same_for_every_entry_of_a_cell"]["max_spread"], 1e-12)
        for name, chk in checks.items():
            self.assertIs(chk["passes"], True, name)
        self.assertEqual(checks["score_minus_null_ref_equals_paired_gain"]["n_checked"], 198)
        self.assertEqual(checks["m_part_plus_w_part_equals_score"]["n_checked"], 198)
        self.assertEqual(checks["se_eff_is_max_of_the_two_and_z_is_gain_over_se_eff"]["n_checked"], 396)
        self.assertEqual(checks["companion_head_two_references_are_the_same"]["n_checked"], 99)
        self.assertEqual(checks["one_company_universe_per_cell"]["n_cells"], 66)
        self.assertEqual(checks["reference_score_same_for_every_entry_of_a_cell"]["n_cells_checked"], 66)
        self.assertEqual(checks["us_weight_share_same_for_every_entry_of_a_cell"]["n_cells_checked"], 34)
        self.assertEqual(checks["rows_of_the_2018_model_slices_equal_rows_of_the_2022_variant_sets"], {"n_pairs_checked": 4, "n_pairs_with_equal_row_key_hash": 4, "passes": True})
        ledger_check = checks["ledger_roster_lock_precedes_every_opening_and_openings_are_in_order"]
        self.assertEqual((ledger_check["events_found"], ledger_check["events_wanted"]), (8, 8))
        self.assertEqual(ledger_check["times"]["STAGE6_ROSTER_LOCKED_V1"], "SIMULATED-TIME-02")
        self.assertEqual(checks["interpreter_of_the_live_run_as_recorded_in_the_roster_lock"]["python_version"], "3.14.10")

    def test_cells_recover_the_us_weight_share_and_the_two_class_numbers(self):
        """Per cell: the US weight share solved from the saved scores equals the share that the SIMULATED fixture mixed the subgroup scores with (1 for a US-only cell), with no spread across the entries; the two-class Kish count equals the brute force over explicit weights; the exact cross-check number equals the explicit matrix traces (None for a cell with one market)."""
        _, _, summary = baseline()
        for cell in summary["cells"]:
            label = "%s %s %s %s" % (cell["step_id"], cell["view"], cell["group"], cell["tw_test_subset"])
            if cell["group"] == SIM_GROUP_A:
                share = 0.4 if cell["tw_test_subset"] == "tw_test_b" else (0.6 if cell["set_kind"] == "Q3" else 0.7)
                self.assertAlmostEqual(cell["us_weight_share"], share, delta=1e-9, msg=label)
                self.assertLess(cell["us_weight_share_spread_across_entries"], 1e-9, label)
                self.assertEqual(cell["n_entries_used_for_share"], 3, label)
                self.assertAlmostEqual(cell["kish_two_class"], brute_kish(two_class_weights(cell["n_tw"], cell["n_us"], share)), delta=1e-6, msg=label)
                self.assertAlmostEqual(cell["df_company_exact_if_two_equal_variance_weight_classes"], matrix_df([(cell["n_tw"], (1.0 - share) / cell["n_tw"]), (cell["n_us"], share / cell["n_us"])]), delta=1e-6, msg=label)
            else:
                self.assertEqual(cell["us_weight_share"], 1.0, label)
                self.assertEqual(cell["n_tw"], 0, label)
                self.assertAlmostEqual(cell["kish_two_class"], float(cell["n_us"]), delta=1e-9, msg=label)
                self.assertIsNone(cell["df_company_exact_if_two_equal_variance_weight_classes"], label)
            self.assertEqual(cell["n_distinct_universes"], 1, label)
            self.assertEqual(cell["n_entries"], 3, label)
            self.assertLess(cell["null_ref_spread_across_entries"], 1e-12, label)
            self.assertLess(cell["intercept_only_null_spread_across_entries"], 1e-12, label)

    def test_cells_hold_the_expected_variance_ratio_the_factor_and_the_coverage_of_the_three_methods(self):
        """Per cell of the SIMULATED fixture. A cell with both markets holds the expected ratio of the saved squared company standard error to the true variance (oracle: `matrix_expected_ratio`, explicit numpy matrices, for the fixture's company counts and US weight share) and the factor 1 / sqrt(ratio), which is above 1; a US-only cell holds no ratio and the factor 1 exactly. The three coverages of a nominal 95% interval: for a US-only cell (equal weights) the oracle is 2 * T(c; n - 1) - 1 from scipy with c = the normal 97.5% point and c = the Student-t 97.5% point with the cell's company degrees of freedom (the factor is 1, so the second and the third are the same number); for the three shapes of cells with both markets the oracle is a SIMULATED seeded simulation of 200,000 draws per shape in chunks (tolerance: 5 binomial standard errors, below 0.004). The company degrees of freedom are read from the cell; which number that is, is asserted in `test_company_degrees_of_freedom_rule` only."""
        _, _, summary = baseline()
        z = float(st.norm.ppf(0.975))
        shapes = {}
        for cell in summary["cells"]:
            label = "%s %s %s %s" % (cell["step_id"], cell["view"], cell["group"], cell["tw_test_subset"])
            cover = cell["coverage_of_nominal_95pct_interval"]
            self.assertEqual(sorted(cover), ["saved_method_normal_reference_on_the_saved_se", "student_t_with_df_company_on_the_saved_se", "this_module_student_t_with_df_company_on_the_corrected_se", "weights_assumed"], label)
            t95 = float(st.t.ppf(0.975, cell["df_company"]))
            if cell["group"] == SIM_GROUP_A:
                share = 0.4 if cell["tw_test_subset"] == "tw_test_b" else (0.6 if cell["set_kind"] == "Q3" else 0.7)
                classes = two_weight_classes(cell["n_tw"], cell["n_us"], share)
                ratio = matrix_expected_ratio(classes)
                self.assertAlmostEqual(cell["company_se_expected_variance_ratio"], ratio, delta=1e-8, msg=label)
                self.assertAlmostEqual(cell["company_se_correction_factor"], 1.0 / math.sqrt(ratio), delta=1e-8, msg=label)
                self.assertGreater(cell["company_se_correction_factor"], 1.0, label)
                self.assertTrue(cover["weights_assumed"].startswith("two classes"), label)
                shapes.setdefault((cell["n_tw"], cell["n_us"], share, round(cell["df_company"], 9)), []).append(cover)
            else:
                self.assertIsNone(cell["company_se_expected_variance_ratio"], label)
                self.assertEqual(cell["company_se_correction_factor"], 1.0, label)
                self.assertTrue(cover["weights_assumed"].startswith("equal weights"), label)
                n = cell["n_companies"]
                self.assertAlmostEqual(cover["saved_method_normal_reference_on_the_saved_se"], 2.0 * float(st.t.cdf(z, n - 1)) - 1.0, delta=1e-9, msg=label)
                self.assertAlmostEqual(cover["student_t_with_df_company_on_the_saved_se"], 2.0 * float(st.t.cdf(t95, n - 1)) - 1.0, delta=1e-9, msg=label)
                self.assertEqual(cover["this_module_student_t_with_df_company_on_the_corrected_se"], cover["student_t_with_df_company_on_the_saved_se"], label)
        self.assertEqual(sorted(key[:3] for key in shapes), [(40, 6, 0.7), (60, 20, 0.4), (120, 30, 0.6)])
        for seed, ((n_tw, n_us, share, df_company), covers) in enumerate(sorted(shapes.items()), start=20261230):
            for cover in covers[1:]:
                for key in cover:
                    if key == "weights_assumed":
                        self.assertEqual(cover[key], covers[0][key])
                    else:
                        self.assertAlmostEqual(cover[key], covers[0][key], delta=1e-12)
            classes = two_weight_classes(n_tw, n_us, share)
            t95 = float(st.t.ppf(0.975, df_company))
            factor = 1.0 / math.sqrt(matrix_expected_ratio(classes))
            simulated, _, _, n_draws = simulated_weighted_mean_draws(classes, [z, t95, t95 * factor], 200000, seed)
            for key, share_inside in zip(("saved_method_normal_reference_on_the_saved_se", "student_t_with_df_company_on_the_saved_se", "this_module_student_t_with_df_company_on_the_corrected_se"), simulated):
                tolerance = 5.0 * math.sqrt(share_inside * (1.0 - share_inside) / n_draws)
                self.assertLess(tolerance, 0.004)
                self.assertAlmostEqual(covers[0][key], share_inside, delta=tolerance, msg="%s %s" % ((n_tw, n_us, share), key))
        # In the shape of the primary slot (40 Taiwan + 6 US companies, US weight share 0.7) the three methods differ by more than the tolerance of the simulation, so the simulation tells them apart: the saved method covers least, this module's most.
        primary = primary_cell_of(summary, PRIMARY)["coverage_of_nominal_95pct_interval"]
        self.assertLess(primary["saved_method_normal_reference_on_the_saved_se"] + 0.01, primary["student_t_with_df_company_on_the_saved_se"])
        self.assertLess(primary["student_t_with_df_company_on_the_saved_se"] + 0.005, primary["this_module_student_t_with_df_company_on_the_corrected_se"])

    def test_calibration_of_the_time_block_interval_in_the_summary(self):
        """Every saved paired comparison of the SIMULATED fixture rests on 5 time blocks, so the summary holds one row: 5 blocks, coverage of the saved normal-reference interval 2 * T(1.959964; 4) - 1 (scipy; 0.878), and 0.95 for the Student-t interval."""
        _, _, summary = baseline()
        rows = summary["calibration_of_the_time_block_interval"]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["n_time_blocks"], 5)
        self.assertAlmostEqual(rows[0]["coverage_of_nominal_95pct_interval_saved_method_normal_reference"], 2.0 * float(st.t.cdf(float(st.norm.ppf(0.975)), 4)) - 1.0, delta=1e-12)
        self.assertAlmostEqual(rows[0]["coverage_of_nominal_95pct_interval_saved_method_normal_reference"], 0.878, delta=5e-4)
        self.assertEqual(rows[0]["coverage_of_nominal_95pct_interval_student_t_of_this_module"], 0.95)

    def test_frame_label_follows_the_kish_count(self):
        """A cell with a Kish effective company count below 30 carries "not established for the frame"; one at or above 30 carries "established". The SIMULATED fixture holds cells at 5.2, 11.5 and 29.99 (below) and at exactly 30.0 and at 45.0 (at or above); the rows of the evidence family carry the label of their cell."""
        _, _, summary = baseline()
        seen = set()
        for cell in summary["cells"]:
            seen.add(cell["n_eff_kish"])
            self.assertEqual(cell["frame_label"], "established" if cell["n_eff_kish"] >= 30 else "not established for the frame", str(cell["n_eff_kish"]))
        self.assertEqual(seen, {5.2, 11.5, 29.99, 30.0, 45.0})
        self.assertEqual(cell_of(summary, "S2_OPEN_Q4_18", "Q4_18", "h1", "tw_test_b", SIM_GROUP_A, PRIMARY)["frame_label"], "not established for the frame")
        self.assertEqual(cell_of(summary, "S3_OPEN_Q3_18", "Q3_18", "h1", "open_train", SIM_GROUP_B, PRIMARY)["frame_label"], "established")
        self.assertEqual(cell_of(summary, "S3_OPEN_Q3_18", "Q3_18", "h1", "open_train", SIM_GROUP_A, COMPANION)["frame_label"], "established")
        self.assertEqual(cell_of(summary, "S2_OPEN_Q4_18", "Q4_18", "h1", "tw_test_a", SIM_GROUP_A, PRIMARY)["frame_label"], "not established for the frame")
        labels = {}
        for row in summary["student_measure_evidence"]["rows"]:
            self.assertEqual(row["frame_label"], "established" if row["n_eff_kish"] >= 30 else "not established for the frame")
            labels[row["frame_label"]] = labels.get(row["frame_label"], 0) + 1
        # Of the 48 comparisons, the 16 on the two later-years sets of training companies (2 entries x 2 views x 2 steps x 2 spread models) are established.
        self.assertEqual(labels, {"established": 16, "not established for the frame": 32})

    def test_constant_predictor_is_flagged_and_its_comparisons_are_not_a_test_of_the_measures(self):
        """The two SIMULATED models whose two training-prediction standard deviations are below `CONSTANT_PREDICTION_SD_TOL` are flagged in the inventory, and no other: not the model with only one spread below the tolerance, not the one with a spread exactly at the tolerance, not the one without recorded spreads. Every comparison of the flagged fixed-measure model in the evidence family carries "Not a test of the measures (constant predictor)", also the one with a planted large gain that passes Benjamini-Hochberg; the model of the same entry and view fitted to 2022-12 is not flagged."""
        _, _, summary = baseline()
        flagged = {(r["entry_key"], r["view"], r["train_cutoff_month"]) for r in summary["inventory"] if r["predictions_constant_on_training_rows"]}
        self.assertEqual(flagged, set(SIM_CONSTANT_MODELS))
        for key in SIM_NEAR_CONSTANT_MODELS:
            self.assertNotIn(key, flagged)
        verdict = "Not a test of the measures (constant predictor)"
        rows = summary["student_measure_evidence"]["rows"]
        constant_rows = [r for r in rows if r["verdict"] == verdict]
        self.assertEqual(len(constant_rows), 6)
        for row in rows:
            is_constant = (row["entry_key"], row["view"], row["train_cutoff_month"]) in SIM_CONSTANT_MODELS
            self.assertEqual(row["constant_predictor"], is_constant)
            self.assertEqual(row["verdict"] == verdict, is_constant)
        self.assertEqual({(r["entry_key"], r["view"], r["train_cutoff_month"]) for r in constant_rows}, {(FIXED14, "tier1", "2018-12")})
        self.assertEqual(sorted({r["step_id"] for r in constant_rows}), ["S1_OPEN_Q2_18", "S2_OPEN_Q4_18", "S3_OPEN_Q3_18"])
        planted = evidence_row(summary, "S2_OPEN_Q4_18", FIXED14, "tier1", PRIMARY)
        self.assertEqual(planted["verdict"], verdict)
        self.assertEqual(planted["base_verdict"], "gain_candidate")
        self.assertTrue(planted["survives_bh_5pct"])
        for step_id in ("S6_OPEN_Q2_22", "S7_OPEN_Q4_22", "S8_OPEN_Q3_22"):
            self.assertFalse(evidence_row(summary, step_id, FIXED14, "tier1", PRIMARY)["constant_predictor"])

    def test_verdicts_of_the_planted_comparisons(self):
        """The planted SIMULATED comparisons carry the verdicts they were built for (see `SIM_PLANT`). "Gain shown" appears only where the one-sided 95% lower bound is above zero AND the comparison survives Benjamini-Hochberg inside the family of 48; the planted comparison with a lower bound above zero and a one-sided p of about 0.020 (rank 3 of 48, bar 3/48 * 0.05 = 0.0031) is "Exploratory signal (unadjusted)" and "not established for the frame"."""
        _, _, summary = baseline()
        evidence = summary["student_measure_evidence"]
        self.assertEqual(evidence["n_rows"], 48)
        self.assertEqual(len(evidence["rows"]), 48)
        shown = evidence_row(summary, "S3_OPEN_Q3_18", FIXED8, "h1", PRIMARY)
        self.assertEqual(shown["verdict"], "Gain shown")
        self.assertGreater(shown["inference"]["lower_one_sided_95"], 0.0)
        self.assertTrue(shown["survives_bh_5pct"])
        self.assertTrue(shown["survives_by_5pct"])
        self.assertEqual(shown["frame_label"], "established")
        self.assertEqual(shown["comparison"], "vs_null_ref")
        exploratory = evidence_row(summary, "S2_OPEN_Q4_18", FIXED8, "tier1", PRIMARY)
        self.assertEqual(exploratory["verdict"], "Exploratory signal (unadjusted)")
        self.assertGreater(exploratory["inference"]["lower_one_sided_95"], 0.0)
        self.assertFalse(exploratory["survives_bh_5pct"])
        self.assertEqual(exploratory["frame_label"], "not established for the frame")
        self.assertAlmostEqual(exploratory["inference"]["p_one_sided_gain"], float(st.t.sf(3.0, 4)), delta=1e-9)
        worse = evidence_row(summary, "S1_OPEN_Q2_18", FIXED8, "h1", COMPANION)
        self.assertEqual(worse["verdict"], "No gain worth collecting (worse than the reference, unadjusted)")
        self.assertEqual(worse["comparison"], "vs_intercept")
        self.assertLess(worse["inference"]["upper_one_sided_95"], 0.0)
        no_gain = evidence_row(summary, "S1_OPEN_Q2_18", FIXED8, "tier1", COMPANION)
        self.assertEqual(no_gain["verdict"], "No gain worth collecting")
        self.assertGreater(no_gain["inference"]["upper_one_sided_95"], 0.0)
        self.assertLess(no_gain["inference"]["upper_one_sided_95"], 0.025)
        self.assertEqual(no_gain["inference"]["delta_min"], 0.025)
        self.assertEqual(evidence["verdict_counts"], {"Not a test of the measures (constant predictor)": 6, "Gain shown": 1, "Exploratory signal (unadjusted)": 1, "No gain worth collecting (worse than the reference, unadjusted)": 1, "No gain worth collecting": 1, "Cannot tell": 38})
        # Two comparisons pass Benjamini-Hochberg and Benjamini-Yekutieli: the "Gain shown" one and the planted large gain of the constant predictor.
        self.assertEqual(evidence["multiplicity"]["m"], 48)
        self.assertEqual(evidence["multiplicity"]["bh_largest_rank"], 2)
        self.assertEqual(evidence["multiplicity"]["by_largest_rank"], 2)
        self.assertAlmostEqual(evidence["multiplicity"]["bh_threshold_of_rank_1"], 0.05 / 48.0, delta=1e-15)

    def test_gain_shown_only_with_a_positive_lower_bound_and_survival_of_benjamini_hochberg(self):
        """Over all 48 SIMULATED comparisons. Oracle for the survival flags: `statsmodels.stats.multitest.multipletests` (`fdr_bh`, `fdr_by`) on the one-sided p-values of the family. Then, for a model that is not a constant predictor: "Gain shown" if and only if the lower bound is above zero and the comparison survives Benjamini-Hochberg; "Exploratory signal (unadjusted)" if and only if the lower bound is above zero and it does not survive; and the other verdicts follow the bounds and the threshold."""
        _, _, summary = baseline()
        rows = summary["student_measure_evidence"]["rows"]
        p = [r["inference"]["p_one_sided_gain"] for r in rows]
        bh = [bool(v) for v in multipletests(p, alpha=0.05, method="fdr_bh")[0]]
        by = [bool(v) for v in multipletests(p, alpha=0.05, method="fdr_by")[0]]
        self.assertEqual([r["survives_bh_5pct"] for r in rows], bh)
        self.assertEqual([r["survives_by_5pct"] for r in rows], by)
        for row, survives in zip(rows, bh):
            if row["constant_predictor"]:
                continue
            low = row["inference"]["lower_one_sided_95"]
            high = row["inference"]["upper_one_sided_95"]
            delta_min = SIM_THRESHOLDS[row["view"]]["delta_min_het" if row["head"] == PRIMARY else "delta_min_homo"]
            self.assertEqual(row["inference"]["delta_min"], delta_min)
            if low > 0 and survives:
                want = "Gain shown"
            elif low > 0:
                want = "Exploratory signal (unadjusted)"
            elif high < delta_min:
                want = "No gain worth collecting" + (" (worse than the reference, unadjusted)" if high < 0 else "")
            else:
                want = "Cannot tell"
            self.assertEqual(row["verdict"], want, "%s %s %s %s" % (row["step_id"], row["entry_key"], row["view"], row["head"]))
            self.assertEqual(row["verdict"] == "Gain shown", low > 0 and survives)

    def test_step_up_inside_the_family_decides_between_gain_shown_and_exploratory(self):
        """Two SIMULATED variants of the fixture in which N comparisons of the 8-fixed-measures entry all get a gain of 0.06 with both standard errors 0.02 (t = 3; the time blocks with 4 degrees of freedom give the larger one-sided p, 0.019971) and every other comparison keeps a small default gain. With N = 19 the largest bar reached is 19/48 * 0.05 = 0.019792 < 0.019971: none survives and all 19 are "Exploratory signal (unadjusted)". With N = 20 the bar is 20/48 * 0.05 = 0.020833 >= 0.019971: all 20 survive by the step-up rule and are "Gain shown"."""
        slots = [(step_id, view, head) for step_id in mod.BASE_STEPS for view in VIEWS for head in mod.HEADS]
        self.assertAlmostEqual(float(st.t.sf(3.0, 4)), 0.019971, delta=5e-7)
        for n_planted, want_shown, want_exploratory in ((19, 0, 19), (20, 20, 0)):
            plant = {(step_id, FIXED8, view, head): {"gain": 0.06, "se_company": 0.02, "se_time_block": 0.02, "wins": 4} for step_id, view, head in slots[:n_planted]}
            _, summary = summary_of(build_sim_inputs(plant))
            evidence = summary["student_measure_evidence"]
            counts = evidence["verdict_counts"]
            self.assertEqual(counts.get("Gain shown", 0), want_shown, str(n_planted))
            self.assertEqual(counts.get("Exploratory signal (unadjusted)", 0), want_exploratory, str(n_planted))
            self.assertEqual(evidence["multiplicity"]["bh_largest_rank"], want_shown, str(n_planted))
            for step_id, view, head in slots[:n_planted]:
                row = evidence_row(summary, step_id, FIXED8, view, head)
                self.assertGreater(row["inference"]["lower_one_sided_95"], 0.0)
                self.assertAlmostEqual(row["inference"]["p_one_sided_gain"], float(st.t.sf(3.0, 4)), delta=1e-9)
                self.assertEqual(row["verdict"], "Gain shown" if want_shown else "Exploratory signal (unadjusted)")
                self.assertEqual(row["survives_bh_5pct"], bool(want_shown))

    def test_inference_of_the_evidence_rows_matches_scipy(self):
        """For all 48 SIMULATED comparisons: the gain, the two standard errors and the number of time blocks are the ones the fixture saved for that comparison, and the reported quantities equal the "less certain of the two" oracle built from scipy calls (the company degrees of freedom are read from the summary's cell; which number that is, is asserted in `test_company_degrees_of_freedom_rule` only). Since the program's version of 2026-12-21 the saved company standard error is multiplied by 1 / sqrt(expected ratio) in a cell with both markets before the Student-t reference is applied; the oracle takes that factor from explicit numpy matrices for the fixture's company counts and US weight share (`oracle_company_se_factor`), and 1 for a US-only cell. The time-block standard error is not multiplied. The normal-reference confidence equals the confidence that the SIMULATED saved result holds (it uses the standard errors as saved)."""
        sim, _, summary = baseline()
        for row in summary["student_measure_evidence"]["rows"]:
            res = sim_result_in(sim, row["step_id"], row["eval_label"], row["entry_key"], row["view"])
            paired = res["scale_heads"][row["head"]]["vs_null_ref_paired" if row["head"] == PRIMARY else "vs_intercept_only_null_paired"]
            cell = cell_of(summary, row["step_id"], row["eval_label"], row["view"], res["tw_test_subset"], row["group"], row["head"])
            inf = row["inference"]
            label = "%s %s %s %s" % (row["step_id"], row["entry_key"], row["view"], row["head"])
            self.assertEqual(row["comparison"], "vs_null_ref" if row["head"] == PRIMARY else "vs_intercept", label)
            self.assertEqual(inf["delta"], paired["delta_ipw"], label)
            self.assertEqual(inf["df_company"], cell["df_company"], label)
            self.assertEqual(inf["df_time_block"], 4.0, label)
            delta_min = SIM_THRESHOLDS[row["view"]]["delta_min_het" if row["head"] == PRIMARY else "delta_min_homo"]
            scalars = res["result_scalars"]
            factor = oracle_company_se_factor(scalars["n_tw_companies"], scalars["n_us_companies"], (0.6 if row["set_kind"] == "Q3" else 0.7) if row["group"] == SIM_GROUP_A else None)
            self.assertEqual(factor > 1.0, row["group"] == SIM_GROUP_A, label)
            self.assertEqual(inf["se_company_as_saved"], paired["se_company"], label)
            self.assertAlmostEqual(inf["company_se_factor"], factor, delta=1e-8, msg=label)
            self.assertAlmostEqual(inf["se_company_used"], paired["se_company"] * factor, delta=1e-9, msg=label)
            self.assertEqual(inf["se_time_block"], paired["se_time_block"], label)
            want = oracle_less_certain(paired["delta_ipw"], [("company", paired["se_company"] * factor, cell["df_company"]), ("time_block", paired["se_time_block"], 4.0)], delta_min)
            for key in ("conf_gain_above_zero", "conf_gain_above_delta_min", "p_two_sided", "ci95_low", "ci95_high", "lower_one_sided_95", "upper_one_sided_95"):
                self.assertAlmostEqual(inf[key], want[key], delta=1e-8, msg=label + " " + key)
            self.assertEqual(inf["binding_for_ci95"], want["binding_for_ci95"], label)
            self.assertAlmostEqual(inf["normal_conf_gain_above_zero_as_saved_method"], paired["one_sided_conf_gt0"], delta=1e-12, msg=label)
            self.assertEqual(inf["saved_one_sided_conf_gt0_normal"], paired["one_sided_conf_gt0"], label)
            self.assertEqual(inf["saved_two_sided_p_normal"], paired["two_sided_p"], label)
            self.assertEqual((inf["tb_fold_wins"], inf["tb_n_folds"]), (paired["tb_fold_wins"], 5), label)
            self.assertEqual((row["n_companies"], row["n_tw"], row["n_us"], row["n_eff_kish"]), (cell["n_companies"], cell["n_tw"], cell["n_us"], cell["n_eff_kish"]), label)
        # The non-primary Taiwan subset is not part of the family: no row holds its 80 companies.
        self.assertNotIn(80, {r["n_companies"] for r in summary["student_measure_evidence"]["rows"]})

    def test_slices_of_the_2018_models_on_2023_onward_rows(self):
        """The slice step gives 2 fixed-measure entries x 2 labels x 2 views x 2 spread models = 16 rows, each with the gain that the SIMULATED fixture saved for its comparison."""
        sim, _, summary = baseline()
        rows = summary["student_measure_evidence_on_2023_onward_slices_of_the_2018_models"]
        self.assertEqual(len(rows), 16)
        self.assertEqual({r["eval_label"] for r in rows}, {"Q4_18_rows_of_Q4_22", "Q3_18_rows_of_Q3_22"})
        self.assertEqual({r["entry_key"] for r in rows}, {FIXED8, FIXED14})
        for row in rows:
            res = sim_result_in(sim, mod.SLICE_STEP, row["eval_label"], row["entry_key"], row["view"])
            paired = res["scale_heads"][row["head"]]["vs_null_ref_paired" if row["head"] == PRIMARY else "vs_intercept_only_null_paired"]
            self.assertEqual(row["inference"]["delta"], paired["delta_ipw"])
            self.assertEqual(row["set_kind"], row["eval_label"][:2])

    def test_months_below_reference_of_every_record_match_an_independent_count(self):
        """All 144 SIMULATED rows of months below the reference (6 base steps x 6 entries x 2 views x 2 spread models) against `oracle_failure_stats` on the fixture's own month series (primary spread model: against `null_ref`; companion: against the intercept-only reference): the counts, the share, the effective months, the Wilson 95% interval (statsmodels on the effective months), the first and the last COUNTED month, the fewest and the most companies in a counted month, the number of months without a published value, the fixture's 5 as the fewest companies for a published value, and the longest run of months above the reference (brute force). The status of the guess of at most 10% failure months is computed here by `oracle_guess_status` from the test's own share and interval for the two entries with the student's fixed measures, and is None for the four other entries; on this fixture it is "not decided" in 42 rows and "not a test of the measures" in the 6 rows of the planted constant predictor (3 base steps of the 2018 cutoff x 2 spread models). Hand count for the planted series of the 8-fixed-measures entry on the primary slot: primary spread model 5 months below the reference of 11 counted (the twelfth month has no model value, so the counted months end with 2019-11), 41 to 46 companies a month; companion spread model 6 of 12, alternating, so no reduction of the months; the planted series of the entry with past prices loses 2 months (one without a model value, one without a reference value) and has 0 months below the reference of 10."""
        sim, _, summary = baseline()
        rows = summary["months_below_reference"]
        self.assertEqual(len(rows), 144)
        for row in rows:
            res = sim_result_in(sim, row["step_id"], row["eval_label"], row["entry_key"], row["view"])
            series = res["scale_heads"][row["head"]]["month_series"]
            reference = series["null_ref_ipw_score"] if row["head"] == PRIMARY else series["intercept_only_null_ipw_score"]
            want = oracle_failure_stats(series["ipw_score"], reference, 0.10)
            label = "%s %s %s %s" % (row["step_id"], row["entry_key"], row["view"], row["head"])
            self.assertEqual(row["reference"], "null_ref" if row["head"] == PRIMARY else "intercept_only_null", label)
            self.assertEqual((row["n_months"], row["n_months_below_reference"]), (want["n"], want["k"]), label)
            self.assertAlmostEqual(row["share_below_reference"], want["share"], delta=1e-12, msg=label)
            self.assertAlmostEqual(row["n_eff_months"], want["n_eff"], delta=1e-9, msg=label)
            self.assertAlmostEqual(row["mean_monthly_gain"], want["mean"], delta=1e-12, msg=label)
            self.assertAlmostEqual(row["median_monthly_gain"], want["median"], delta=1e-12, msg=label)
            counted = [i for i, (a, b) in enumerate(zip(series["ipw_score"], reference)) if a is not None and b is not None]
            self.assertEqual((row["first_month"], row["last_month"]), (series["months"][counted[0]], series["months"][counted[-1]]), label)
            self.assertEqual((row["fewest_companies_in_a_month"], row["most_companies_in_a_month"]), (min(series["n_companies"][i] for i in counted), max(series["n_companies"][i] for i in counted)), label)
            self.assertEqual(row["n_months_without_a_published_value"], 12 - len(counted), label)
            self.assertEqual(row["min_companies_for_a_published_monthly_value"], SIM_MIN_COMPANIES_FOR_A_VALUE, label)
            self.assertEqual(row["longest_run_of_months_above_the_reference"], oracle_longest_run_above(series["months"], series["ipw_score"], reference), label)
            is_constant = (row["entry_key"], row["view"], row["train_cutoff_month"]) in SIM_CONSTANT_MODELS
            self.assertEqual(row["constant_predictor"], is_constant, label)
            want_low, want_high = statsmodels_wilson(want["share"], want["n_eff"])
            self.assertAlmostEqual(row["wilson95_low"], want_low, delta=1e-9, msg=label)
            self.assertAlmostEqual(row["wilson95_high"], want_high, delta=1e-9, msg=label)
            if row["entry_key"] in (FIXED8, FIXED14):
                self.assertEqual(row["guess_of_at_most_10pct_failure_months"], oracle_guess_status(want["share"], want_high, is_constant), label)
            else:
                self.assertIsNone(row["guess_of_at_most_10pct_failure_months"], label)
            self.assertEqual([key for key in row if "fail" in key], ["guess_of_at_most_10pct_failure_months"], label)
        self.assertEqual(mod.STUDENT_FIXED_ENTRIES, (FIXED8, FIXED14))
        statuses = {}
        for row in rows:
            statuses[row["guess_of_at_most_10pct_failure_months"]] = statuses.get(row["guess_of_at_most_10pct_failure_months"], 0) + 1
        self.assertEqual(statuses, {None: 96, STATUS_UNDECIDED: 42, STATUS_CONSTANT: 6})
        primary = [r for r in rows if (r["step_id"], r["entry_key"], r["view"], r["head"]) == ("S2_OPEN_Q4_18", FIXED8, "h1", PRIMARY)][0]
        self.assertEqual((primary["n_months"], primary["n_months_below_reference"]), (11, 5))
        self.assertEqual(primary["share_below_reference"], 5 / 11)
        self.assertEqual((primary["first_month"], primary["last_month"]), ("2019-01", "2019-11"))
        self.assertEqual(primary["n_months_without_a_published_value"], 1)
        self.assertEqual((primary["fewest_companies_in_a_month"], primary["most_companies_in_a_month"]), (41, 46))
        self.assertEqual(primary["longest_run_of_months_above_the_reference"], {"first_month": "2019-05", "last_month": "2019-08", "n_months": 4})
        self.assertEqual(primary["guess_of_at_most_10pct_failure_months"], STATUS_UNDECIDED)
        self.assertAlmostEqual(primary["lag1_autocorrelation"], 0.3576, delta=5e-5)
        self.assertAlmostEqual(primary["prob_at_least_this_many_if_true_share_were_the_guessed_share"], 0.08146, delta=1e-9)
        companion = [r for r in rows if (r["step_id"], r["entry_key"], r["view"], r["head"]) == ("S2_OPEN_Q4_18", FIXED8, "h1", COMPANION)][0]
        self.assertEqual((companion["n_months"], companion["n_months_below_reference"], companion["n_eff_months"]), (12, 6, 12.0))
        past = [r for r in rows if (r["step_id"], r["entry_key"], r["view"], r["head"]) == ("S2_OPEN_Q4_18", PAST_PRICE_A, "h1", PRIMARY)][0]
        self.assertEqual((past["n_months"], past["n_months_below_reference"]), (10, 0))
        self.assertEqual(past["n_months_without_a_published_value"], 2)
        # No month below the reference in 10 would be "holds for the counted months" for an entry with the student's measures; this entry was not given them, so its row says nothing about the guess.
        self.assertIsNone(past["guess_of_at_most_10pct_failure_months"])
        self.assertEqual(oracle_guess_status(0.0, statsmodels_wilson(0.0, 10.0)[1], False), STATUS_IN_SAMPLE)
        # The series for the second figure: the months with both values and the planted monthly differences.
        figure = summary["figure_series_fixed8_primary_slot"]
        self.assertEqual(figure[PRIMARY]["months"], ["2019-%02d" % m for m in range(1, 12)])
        for got, want in zip(figure[PRIMARY]["monthly_gain"], SIM_MONTH_PLANT[("S2_OPEN_Q4_18", FIXED8, "h1", PRIMARY)]["diffs"][:11]):
            self.assertAlmostEqual(got, want, delta=1e-12)
        self.assertEqual(len(figure[COMPANION]["months"]), 12)
        for got, want in zip(figure[COMPANION]["monthly_gain"], [-0.01, 0.01] * 6):
            self.assertAlmostEqual(got, want, delta=1e-12)

    def test_status_of_the_guess_for_planted_month_series_through_the_whole_summary(self):
        """SIMULATED month series planted into a fresh copy of the fixture's input files, through `load_inputs` and `build_summary`. Planted for the 8-fixed-measures entry on the later-years training companies (step S3, view `h1`): against `null_ref` 60 months of which none is below the reference; against the intercept-only reference 60 months of which 3, spread out, are below. For the 14-fixed-measures entry in the same step: 12 months, none below. For the planted constant predictor (14 fixed measures, view `tier1`, step S2): 60 months, none below. For the entry with past prices in step S3: 60 months, none below. For the 8-fixed-measures entry in step S7: 20 months of which 2 neighbouring ones are below (a share of exactly 10%). Expected, with the Wilson upper ends from statsmodels asserted first: "confirmed" (upper end 6.0%), "holds for the counted months" (share 5%, upper end 13.7%), "holds for the counted months" (upper end 24.2%), "not a test of the measures", None, and "holds for the counted months" (share 10%). Each row's count and share equal the test's own count. The rows that were not planted keep the status of the consistent fixture."""
        sim = build_sim_inputs()

        def plant_series(step_id, label, entry_key, view, head, below_flags):
            series = sim_result_in(sim, step_id, label, entry_key, view)["scale_heads"][head]["month_series"]
            n = len(below_flags)
            series["months"] = ["%d-%02d" % (2019 + i // 12, i % 12 + 1) for i in range(n)]
            reference = [0.4 + 0.001 * (i % 7) for i in range(n)]
            series["null_ref_ipw_score"] = list(reference)
            series["intercept_only_null_ipw_score"] = list(reference)
            series["ipw_score"] = [reference[i] + (-0.01 if below_flags[i] else 0.02) for i in range(n)]
            series["n_companies"] = [30] * n

        spread_out = [1 if i in (7, 27, 47) else 0 for i in range(60)]
        neighbours = [1 if i in (9, 10) else 0 for i in range(20)]
        plant_series("S3_OPEN_Q3_18", "Q3_18", FIXED8, "h1", PRIMARY, [0] * 60)
        plant_series("S3_OPEN_Q3_18", "Q3_18", FIXED8, "h1", COMPANION, spread_out)
        plant_series("S3_OPEN_Q3_18", "Q3_18", FIXED14, "h1", PRIMARY, [0] * 12)
        plant_series("S2_OPEN_Q4_18", "Q4_18", FIXED14, "tier1", PRIMARY, [0] * 60)
        plant_series("S3_OPEN_Q3_18", "Q3_18", PAST_PRICE_A, "h1", PRIMARY, [0] * 60)
        plant_series("S7_OPEN_Q4_22", "Q4_22", FIXED8, "h1", PRIMARY, neighbours)
        self.assertLess(float(proportion_confint(0, 60, alpha=0.05, method="wilson")[1]), 0.10)
        self.assertGreater(float(proportion_confint(3, 60, alpha=0.05, method="wilson")[1]), 0.10)
        self.assertGreater(float(proportion_confint(0, 12, alpha=0.05, method="wilson")[1]), 0.10)
        _, summary = summary_of(sim)
        _, _, consistent = baseline()
        expected = {
            ("S3_OPEN_Q3_18", FIXED8, "h1", PRIMARY): (60, 0, STATUS_CONFIRMED),
            ("S3_OPEN_Q3_18", FIXED8, "h1", COMPANION): (60, 3, STATUS_IN_SAMPLE),
            ("S3_OPEN_Q3_18", FIXED14, "h1", PRIMARY): (12, 0, STATUS_IN_SAMPLE),
            ("S2_OPEN_Q4_18", FIXED14, "tier1", PRIMARY): (60, 0, STATUS_CONSTANT),
            ("S3_OPEN_Q3_18", PAST_PRICE_A, "h1", PRIMARY): (60, 0, None),
            ("S7_OPEN_Q4_22", FIXED8, "h1", PRIMARY): (20, 2, STATUS_IN_SAMPLE),
        }
        rows = summary["months_below_reference"]
        self.assertEqual(len(rows), 144)
        seen = set()
        for row, before in zip(rows, consistent["months_below_reference"]):
            key = (row["step_id"], row["entry_key"], row["view"], row["head"])
            self.assertEqual(key, (before["step_id"], before["entry_key"], before["view"], before["head"]))
            if key in expected:
                n_months, n_below, status = expected[key]
                seen.add(key)
                self.assertEqual((row["n_months"], row["n_months_below_reference"]), (n_months, n_below), str(key))
                self.assertEqual(row["share_below_reference"], n_below / n_months, str(key))
                self.assertEqual(row["guess_of_at_most_10pct_failure_months"], status, str(key))
                self.assertEqual(row["n_months_without_a_published_value"], 0, str(key))
            else:
                self.assertEqual(row, before, str(key))
        self.assertEqual(seen, set(expected))
        confirmed = months_row_of(summary, PRIMARY, step_id="S3_OPEN_Q3_18")
        self.assertAlmostEqual(confirmed["wilson95_high"], float(proportion_confint(0, 60, alpha=0.05, method="wilson")[1]), delta=1e-9)
        self.assertEqual(confirmed["longest_run_of_months_above_the_reference"], {"first_month": "2019-01", "last_month": "2023-12", "n_months": 60})
        # The share of exactly 10% with two neighbouring months: the lag-1 autocorrelation is positive, the effective months are fewer than 20, and the interval reaches above 10%.
        boundary = months_row_of(summary, PRIMARY, step_id="S7_OPEN_Q4_22")
        self.assertEqual(boundary["share_below_reference"], 0.10)
        self.assertGreater(boundary["lag1_autocorrelation"], 0.0)
        self.assertLess(boundary["n_eff_months"], 20.0)
        self.assertGreater(boundary["wilson95_high"], 0.10)
        # Section 5.2 of the report counts the statuses of the 48 rows of the two fixed-measure entries, in the alphabetical order of the status texts: 1 confirmed, 3 that hold for the counted months, 6 of the constant predictor, 38 not decided.
        text = lines_text(mod._render_guesses(summary))
        self.assertIn("Over the 48 rows of this table: %s: 1; %s: 3; %s: 6; %s: 38." % (STATUS_CONFIRMED, STATUS_IN_SAMPLE, STATUS_CONSTANT, STATUS_UNDECIDED), text)

    def test_build_months_below_reference_rows_directly_with_hand_made_records(self):
        """`build_months_below_reference_rows` called directly with hand-made SIMULATED records and inventory rows. Kept: records of a base step on a primary Taiwan subset that hold a month series with both lists; left out: a record of the slice step, a record on the non-primary Taiwan subset, a record without a month series, a record whose reference list is missing, and, when `entries` is given, every entry outside it. The primary spread model is compared with `null_ref` and the companion with the intercept-only reference. The status is computed for the entries of `STUDENT_FIXED_ENTRIES` (here: none of 60 months below: "confirmed"; a constant predictor: "not a test of the measures") and is None for another entry with the same series. Months without the list of months or of company counts give None for the first and last month and for the fewest and most companies. The input records are not changed."""
        n = 60
        reference = [0.5] * n
        above = [0.6] * n

        def record(entry_key, head, step_id="S2_OPEN_Q4_18", subset="tw_test_a", view="h1", series="default", cutoff="2018-12"):
            if series == "default":
                series = {"months": ["SIMULATED-%02d" % i for i in range(n)], "ipw_score": list(above), "null_ref_ipw_score": list(reference), "intercept_only_null_ipw_score": [0.7] * n, "n_companies": [20 + (i % 3) for i in range(n)], "min_companies_for_a_value": 7}
            return {"step_id": step_id, "tw_test_subset": subset, "entry_key": entry_key, "train_cutoff_month": cutoff, "view": view, "eval_label": "Q4_18", "set_kind": "Q4", "group": SIM_GROUP_A, "head": head, "month_series": series}

        other_entry = "SIMULATED::entry_that_is_not_in_the_roster"
        records = [
            record(FIXED8, PRIMARY),
            record(FIXED8, COMPANION),
            record(FIXED14, PRIMARY, view="tier1"),
            record(other_entry, PRIMARY),
            record(FIXED8, PRIMARY, step_id=mod.SLICE_STEP),
            record(FIXED8, PRIMARY, subset="tw_test_b"),
            record(FIXED8, PRIMARY, step_id="S1_OPEN_Q2_18", series=None),
            record(FIXED8, PRIMARY, step_id="S3_OPEN_Q3_18", series={"months": [], "ipw_score": [0.6, 0.6], "null_ref_ipw_score": None, "intercept_only_null_ipw_score": [0.5, 0.5]}),
            record(FIXED8, PRIMARY, step_id="S6_OPEN_Q2_22", subset="open_train", cutoff="2022-12", series={"ipw_score": [0.6, 0.4, None, 0.6], "null_ref_ipw_score": [0.5, 0.5, 0.5, None], "intercept_only_null_ipw_score": [0.5] * 4}),
        ]
        inventory = [{"entry_key": FIXED8, "view": "h1", "train_cutoff_month": "2018-12", "predictions_constant_on_training_rows": False}, {"entry_key": FIXED14, "view": "tier1", "train_cutoff_month": "2018-12", "predictions_constant_on_training_rows": True}]
        before = copy.deepcopy(records)
        rows = mod.build_months_below_reference_rows(records, inventory)
        self.assertEqual(records, before)
        by_key = {(r["entry_key"], r["step_id"], r["head"]): r for r in rows}
        self.assertEqual(sorted(by_key), sorted([(FIXED8, "S2_OPEN_Q4_18", PRIMARY), (FIXED8, "S2_OPEN_Q4_18", COMPANION), (FIXED14, "S2_OPEN_Q4_18", PRIMARY), (other_entry, "S2_OPEN_Q4_18", PRIMARY), (FIXED8, "S6_OPEN_Q2_22", PRIMARY)]))
        self.assertEqual(len(rows), 5)
        first = by_key[(FIXED8, "S2_OPEN_Q4_18", PRIMARY)]
        self.assertEqual((first["reference"], first["n_months"], first["n_months_below_reference"], first["share_below_reference"]), ("null_ref", 60, 0, 0.0))
        self.assertEqual(first["guess_of_at_most_10pct_failure_months"], STATUS_CONFIRMED)
        self.assertEqual((first["first_month"], first["last_month"], first["fewest_companies_in_a_month"], first["most_companies_in_a_month"]), ("SIMULATED-00", "SIMULATED-59", 20, 22))
        self.assertEqual(first["min_companies_for_a_published_monthly_value"], 7)
        self.assertEqual(first["n_months_without_a_published_value"], 0)
        self.assertIs(first["constant_predictor"], False)
        # Against the intercept-only reference of 0.7 the same model series of 0.6 is below in all 60 months.
        companion = by_key[(FIXED8, "S2_OPEN_Q4_18", COMPANION)]
        self.assertEqual((companion["reference"], companion["n_months_below_reference"], companion["share_below_reference"]), ("intercept_only_null", 60, 1.0))
        self.assertEqual(companion["guess_of_at_most_10pct_failure_months"], STATUS_UNDECIDED)
        self.assertIsNone(companion["longest_run_of_months_above_the_reference"])
        constant = by_key[(FIXED14, "S2_OPEN_Q4_18", PRIMARY)]
        self.assertIs(constant["constant_predictor"], True)
        self.assertEqual(constant["n_months_below_reference"], 0)
        self.assertEqual(constant["guess_of_at_most_10pct_failure_months"], STATUS_CONSTANT)
        other = by_key[(other_entry, "S2_OPEN_Q4_18", PRIMARY)]
        self.assertEqual((other["n_months"], other["n_months_below_reference"]), (60, 0))
        self.assertIsNone(other["guess_of_at_most_10pct_failure_months"])
        # The 2022 model of the same entry and view is not in the inventory list given here: not a constant predictor. 4 months, of which 2 have both values (one above, one below the reference): share 50%, "not decided"; no list of months and no company counts.
        short = by_key[(FIXED8, "S6_OPEN_Q2_22", PRIMARY)]
        self.assertEqual((short["n_months"], short["n_months_below_reference"], short["share_below_reference"], short["n_months_without_a_published_value"]), (2, 1, 0.5, 2))
        self.assertEqual((short["first_month"], short["last_month"], short["fewest_companies_in_a_month"], short["most_companies_in_a_month"], short["min_companies_for_a_published_monthly_value"]), (None, None, None, None, None))
        self.assertEqual(short["guess_of_at_most_10pct_failure_months"], STATUS_UNDECIDED)
        self.assertIs(short["constant_predictor"], False)
        only_fixed = mod.build_months_below_reference_rows(records, inventory, entries=mod.STUDENT_FIXED_ENTRIES)
        self.assertEqual([r for r in rows if r["entry_key"] != other_entry], only_fixed)
        self.assertEqual(mod.build_months_below_reference_rows(records, inventory, entries=(other_entry,)), [other])
        self.assertEqual(mod.build_months_below_reference_rows([], inventory), [])

    def test_two_story_rows_use_the_matching_training_split_and_match_scipy(self):
        """24 SIMULATED two-story rows (2 fixed-measure entries x 2 views x 3 sets of the first cutoff x 2 spread models). The training split is by company for Q2, by time block for Q3 and the binding split for Q4 (time block when none is recorded), as `sim_expected_training_split` reads it off the fixture. The gap equals the difference of two `scipy.stats.norm.logpdf` values over ln 10, with the test gain and its effective standard error over the intercept-only reference and the training gain and standard error of that split."""
        sim, _, summary = baseline()
        rows = summary["two_story_comparison"]
        self.assertEqual(len(rows), 24)
        ln10 = math.log(10.0)
        steps = {"Q2_18": "S1_OPEN_Q2_18", "Q4_18": "S2_OPEN_Q4_18", "Q3_18": "S3_OPEN_Q3_18"}
        for row in rows:
            label = "%s %s %s %s" % (row["eval_label"], row["entry_key"], row["view"], row["head"])
            split = sim_expected_training_split(row["entry_key"], row["view"], row["head"], row["set_kind"])
            self.assertEqual(row["training_split"], split, label)
            training = sim_q1_training_row(SIM_ENTRY_INDEX[row["entry_key"]], row["view"])["splits"][split]["scale_heads"][row["head"]]
            paired = sim_result_in(sim, steps[row["eval_label"]], row["eval_label"], row["entry_key"], row["view"])["scale_heads"][row["head"]]["vs_intercept_only_null_paired"]
            self.assertEqual((row["gain_training"], row["se_training"]), (training["delta_vs_null"], training["se_vs_null"]), label)
            self.assertEqual((row["gain_test"], row["se_test"]), (paired["delta_ipw"], paired["se_eff"]), label)
            want = (float(st.norm.logpdf(paired["delta_ipw"], training["delta_vs_null"], math.hypot(paired["se_eff"], training["se_vs_null"]))) - float(st.norm.logpdf(paired["delta_ipw"], 0.0, paired["se_eff"]))) / ln10
            self.assertAlmostEqual(row["gap"], want, delta=1e-8, msg=label)
            self.assertLessEqual(row["smallest_possible_gap"], row["gap"] + 1e-12, label)
            self.assertEqual(row["constant_predictor"], (row["entry_key"], row["view"], "2018-12") in SIM_CONSTANT_MODELS, label)
        self.assertEqual(sum(1 for r in rows if r["constant_predictor"]), 6)
        self.assertEqual({r["training_split"] for r in rows if r["set_kind"] == "Q4" and r["entry_key"] == FIXED8 and r["view"] == "h1"}, {"cs", "tb"})

    def test_training_side_rows_of_the_fixed_measure_entries(self):
        """The training-side table holds the 2 fixed-measure entries x 2 views = 4 rows with the SIMULATED gains, standard errors and gate rates of both validation splits."""
        _, _, summary = baseline()
        rows = summary["training_side_cross_validation_of_the_fixed_measure_models"]
        self.assertEqual(sorted((r["entry_key"], r["view"]) for r in rows), sorted((e, v) for e in (FIXED8, FIXED14) for v in VIEWS))
        for row in rows:
            want = sim_q1_training_row(SIM_ENTRY_INDEX[row["entry_key"]], row["view"])
            for split in ("cs", "tb"):
                self.assertEqual(row["splits"][split]["mean_gate_trigger_rate"], want["splits"][split]["mean_gate_trigger_rate"])
                for head in mod.HEADS:
                    self.assertEqual(row["splits"][split]["heads"][head]["gain_vs_intercept_only_null"], want["splits"][split]["scale_heads"][head]["delta_vs_null"])
                    self.assertEqual(row["splits"][split]["heads"][head]["se"], want["splits"][split]["scale_heads"][head]["se_vs_null"])
        fixed8_h1 = [r for r in rows if r["entry_key"] == FIXED8 and r["view"] == "h1"][0]
        self.assertEqual(fixed8_h1["binding_split"], {PRIMARY: "cs", COMPANION: "tb"})
        fixed8_tier1 = [r for r in rows if r["entry_key"] == FIXED8 and r["view"] == "tier1"][0]
        self.assertEqual(fixed8_tier1["binding_split"], {PRIMARY: None, COMPANION: None})

    def test_variant_rows_2022_minus_2018(self):
        """48 SIMULATED rows "2022 variant minus 2018 model" (2 steps x 6 entries x 2 views x 2 spread models); the head that is not in `HEADS`, the unknown result and the missing difference are skipped. Each row carries the saved difference and the constant-predictor flags of both models."""
        _, _, summary = baseline()
        rows = summary["variant_2022_minus_2018_on_identical_rows"]
        self.assertEqual(len(rows), 48)
        self.assertEqual({r["step_id"] for r in rows}, {"S7_OPEN_Q4_22", "S8_OPEN_Q3_22"})
        for row in rows:
            self.assertAlmostEqual(row["inference"]["delta"], sim_variant_delta(SIM_ENTRY_INDEX[row["entry_key"]], row["head"]), delta=1e-15)
            self.assertEqual(row["eval_quadrant_of_the_comparison"], row["eval_label"])
            self.assertEqual(row["n_companies"], 46)
            self.assertEqual((row["tb_fold_wins"], row["tb_n_folds"]), (3, 5))
            self.assertEqual(row["constant_2018_model"], (row["entry_key"], row["view"], "2018-12") in SIM_CONSTANT_MODELS)
            self.assertFalse(row["constant_2022_variant"])
            low, high = st.t.interval(0.95, 4, loc=row["inference"]["delta"], scale=0.01)
            self.assertLessEqual(row["inference"]["ci95_low"], float(low) + 1e-12)
            self.assertGreaterEqual(row["inference"]["ci95_high"], float(high) - 1e-12)
        self.assertEqual(sum(1 for r in rows if r["constant_2018_model"]), 8)

    def test_leaderboards_rank_by_score_and_give_the_share_of_the_best_gain(self):
        """64 SIMULATED leaderboards (the cells on a primary Taiwan subset), 3 entries each, ranked by score. On the primary slot the entry with past-price inputs leads with a gain near +0.10, then the 8 fixed measures, then the entry without past prices; the share of the best gain is the gain over the best gain of the cell, and None in the planted cell whose best gain is not positive."""
        sim, _, summary = baseline()
        boards = summary["leaderboards"]
        self.assertEqual(len(boards), 64)
        self.assertNotIn("tw_test_b", {b["tw_test_subset"] for b in boards})
        for board in boards:
            scores = [e["ipw_score"] for e in board["entries"]]
            self.assertEqual(scores, sorted(scores, reverse=True))
            self.assertEqual([e["rank_by_score"] for e in board["entries"]], [1, 2, 3])
            self.assertEqual(board["reference"], "null_ref" if board["head"] == PRIMARY else "intercept_only_null")
            best = max(e["gain_over_reference"] for e in board["entries"])
            for entry in board["entries"]:
                res = sim_result_in(sim, board["step_id"], board["eval_label"], entry["entry_key"], board["view"])
                head = res["scale_heads"][board["head"]]
                self.assertEqual(entry["ipw_score"], head["ipw_score_option3a"])
                self.assertEqual(entry["gain_over_reference"], head["vs_null_ref_paired" if board["head"] == PRIMARY else "vs_intercept_only_null_paired"]["delta_ipw"])
                if best > 0:
                    self.assertAlmostEqual(entry["share_of_best_gain_in_cell"], entry["gain_over_reference"] / best, delta=1e-12)
                else:
                    self.assertIsNone(entry["share_of_best_gain_in_cell"])
        primary = [b for b in boards if (b["step_id"], b["view"], b["tw_test_subset"], b["group"], b["head"]) == ("S2_OPEN_Q4_18", "h1", "tw_test_a", SIM_GROUP_A, PRIMARY)][0]
        self.assertEqual([e["entry_key"] for e in primary["entries"]], [PAST_PRICE_A, FIXED8, NON_PRICE_A])
        self.assertEqual([e["candidates_include_past_price_inputs"] for e in primary["entries"]], [True, False, False])
        self.assertEqual(primary["entries"][0]["share_of_best_gain_in_cell"], 1.0)
        planted = [b for b in boards if (b["step_id"], b["view"], b["group"], b["head"]) == ("S6_OPEN_Q2_22", "h1", SIM_GROUP_B, COMPANION)][0]
        self.assertLess(max(e["gain_over_reference"] for e in planted["entries"]), 0.0)
        self.assertEqual([e["share_of_best_gain_in_cell"] for e in planted["entries"]], [None, None, None])
        self.assertEqual(planted["entries"][0]["entry_key"], FIXED14)

    def test_winner_tables(self):
        """96 SIMULATED winner tables (6 base steps x 2 views x 2 groups x 2 spread models x 2 candidate sets); the tables on the non-primary Taiwan subset and the table with a head outside `HEADS` are skipped. Each holds the saved winner and leader with their entry keys, one paired comparison per other candidate (the comparison without a difference is skipped), and the constant-predictor flags of the frozen models at the table's cutoff."""
        sim, _, summary = baseline()
        tables = summary["winner_tables"]
        self.assertEqual(len(tables), 96)
        self.assertEqual({t["tw_test_subset"] for t in tables}, {"tw_test_a", "open_train"})
        self.assertEqual({t["head"] for t in tables}, set(mod.HEADS))
        saved = {}
        for step_id in mod.BASE_STEPS:
            for table in sim["json"][dict(mod.STEP_SUMMARY_FILES)[step_id]]["tables"]:
                saved[(step_id, table["view"], table["tw_test_subset"], table["group"], table["scale_head"], table["candidate_set"])] = table
        for t in tables:
            source = saved[(t["step_id"], t["view"], t["tw_test_subset"], t["group"], t["head"], t["candidate_set"])]
            cutoff = "2018-12" if t["step_id"] in ("S1_OPEN_Q2_18", "S2_OPEN_Q4_18", "S3_OPEN_Q3_18") else "2022-12"
            self.assertEqual(t["winner_result_id"], source["g1_19_result"]["winner_model_id"])
            self.assertEqual(t["winner_entry_key"] + "::train_to_" + cutoff, t["winner_result_id"])
            self.assertEqual(t["highest_scoring_result_id"], source["paired_vs_raw_leader"]["raw_leader_result_id"])
            self.assertEqual(t["highest_scoring_entry_key"] + "::train_to_" + cutoff, t["highest_scoring_result_id"])
            self.assertEqual(t["winner_is_constant_predictor"], (t["winner_entry_key"], t["view"], cutoff) in SIM_CONSTANT_MODELS)
            self.assertEqual(t["highest_scoring_is_constant_predictor"], (t["highest_scoring_entry_key"], t["view"], cutoff) in SIM_CONSTANT_MODELS)
            self.assertEqual(t["winner_uses_past_price_inputs"], SIM_ROSTER[SIM_ENTRY_INDEX[t["winner_entry_key"]]]["past"])
            self.assertEqual(t["n_candidates_compared"], 3 if t["candidate_set"] == "all_candidates" else 2)
            self.assertEqual(len(t["candidate_minus_highest_scoring"]), t["n_candidates_compared"] - 1)
            self.assertEqual(t["set_kind"], t["eval_label"][:2])
            for cmp_row in t["candidate_minus_highest_scoring"]:
                paired = source["paired_vs_raw_leader"]["comparisons_candidate_minus_leader"][cmp_row["candidate_result_id"]]
                self.assertEqual(cmp_row["inference"]["delta"], paired["delta_ipw"])
                self.assertLessEqual(cmp_row["inference"]["delta"], 0.0)
                self.assertEqual(cmp_row["candidate_entry_key"] + "::train_to_" + cutoff, cmp_row["candidate_result_id"])
                self.assertEqual(cmp_row["candidate_is_constant_predictor"], (cmp_row["candidate_entry_key"], t["view"], cutoff) in SIM_CONSTANT_MODELS)
                self.assertEqual(cmp_row["inside_50pct_tie_band_as_saved"], paired["inside_50pct_band"])
                self.assertIsNone(cmp_row["inference"]["conf_gain_above_delta_min"])
        primary = [t for t in tables if (t["step_id"], t["view"], t["group"], t["head"], t["candidate_set"]) == ("S2_OPEN_Q4_18", "h1", SIM_GROUP_A, PRIMARY, "no_past_price_candidates")][0]
        self.assertEqual(primary["highest_scoring_entry_key"], FIXED8)
        self.assertEqual([c["candidate_entry_key"] for c in primary["candidate_minus_highest_scoring"]], [NON_PRICE_A])
        # The two planted constant predictors on identical rows differ by the planted 2e-10. Hand count of the comparisons in which the highest-scoring entry and the candidate are both constant predictors (US-only group, view `tier1`, the 3 base steps of the 2018-12 cutoff): the tables without past-price candidates, 3 steps x 2 spread models = 6; and the one table over all candidates in which the planted gain of 0.30 puts the constant predictor on top (step S2, primary spread model) = 1; 7 in all.
        both_constant = [c["inference"]["delta"] for t in tables if t["highest_scoring_is_constant_predictor"] for c in t["candidate_minus_highest_scoring"] if c["candidate_is_constant_predictor"]]
        self.assertEqual(len(both_constant), 7)
        for delta in both_constant:
            self.assertAlmostEqual(delta, -2e-10, delta=1e-12)

    def test_pretest_family_scorecard_hand_count(self):
        """SIMULATED scorecard of 8 families (`SIM_SCORECARD_ROWS`): 4 "Yes", 3 "No", 1 "Unsure" (never counted). Hand count, strict = only "Gain shown" is positive, lenient = "Exploratory signal" too:
        h1 primary: family 4 has no verdict, so 6 families; right strict: families 1 (Yes, shown), 5 and 7 (No, not shown) = 3, of which 1 "Yes" and 2 "No"; right lenient: families 1, 2 (Yes, exploratory) and 5 = 3 (family 7 is "No" with an exploratory signal).
        h1 companion: 7 families; wrong only family 3 (Yes, cannot tell): 6 right, 3 "Yes" and 3 "No"; lenient 6.
        tier1 primary: 7 families; wrong only family 2: 6 right, 3 "Yes" and 3 "No"; lenient 6.
        tier1 companion: 7 families; right: 3, 4 (Yes, shown), 6, 7 (No, not shown) = 4, 2 "Yes" and 2 "No"; lenient 4."""
        _, _, summary = baseline()
        card = summary["pretest_family_prior_scorecard_training_data_only"]
        self.assertEqual((card["total_families"], card["student_yes_count"], card["student_no_count"]), (8, 4, 3))
        self.assertEqual((card["aligned_count_primary_head_either_view_as_saved"], card["aligned_count_companion_head_either_view_as_saved"]), (5, 6))
        self.assertEqual(card["by_view_and_head"], {
            "h1|" + PRIMARY: {"n_families_with_a_verdict": 6, "right_strict": 3, "right_lenient": 3, "yes_right_strict": 1, "no_right_strict": 2},
            "h1|" + COMPANION: {"n_families_with_a_verdict": 7, "right_strict": 6, "right_lenient": 6, "yes_right_strict": 3, "no_right_strict": 3},
            "tier1|" + PRIMARY: {"n_families_with_a_verdict": 7, "right_strict": 6, "right_lenient": 6, "yes_right_strict": 3, "no_right_strict": 3},
            "tier1|" + COMPANION: {"n_families_with_a_verdict": 7, "right_strict": 4, "right_lenient": 4, "yes_right_strict": 2, "no_right_strict": 2},
        })

    def test_inventory_roster_fields_and_feature_changes(self):
        """24 SIMULATED inventory rows (6 entries x 2 views x 2 cutoffs), each with the features and hyperparameters of its fingerprint and with the roster fields of the entry's scored results. Feature changes between the cutoffs: 12 rows (6 entries x 2 views); the entry without past prices of group A drops `epu_global_index` and adds `asset_growth_12m`; the fixed-measure entries change nothing."""
        _, _, summary = baseline()
        inventory = summary["inventory"]
        self.assertEqual(len(inventory), 24)
        self.assertEqual({(r["entry_key"], r["view"], r["train_cutoff_month"]) for r in inventory}, {(e["entry_key"], v, c) for e in SIM_ROSTER for v in VIEWS for c in ("2018-12", "2022-12")})
        for row in inventory:
            entry = SIM_ROSTER[SIM_ENTRY_INDEX[row["entry_key"]]]
            self.assertEqual(row["features"], entry["features"][row["train_cutoff_month"]])
            self.assertEqual(row["n_features"], len(row["features"]))
            self.assertEqual((row["group"], row["origin"], row["input_rule"], row["candidates_include_past_price_inputs"], row["complexity_rank"]), (entry["group"], entry["origin"], entry["input_rule"], entry["past"], entry["rank"]))
            self.assertEqual(row["n_params"], entry["n_params"])
            self.assertEqual(row["is_refit_variant"], row["train_cutoff_month"] == "2022-12")
            self.assertEqual(row["student_t_df_for_m"], 4.5)
        changes = summary["feature_changes_between_cutoffs"]
        self.assertEqual(len(changes), 12)
        by_key = {(c["entry_key"], c["view"]): c for c in changes}
        self.assertEqual((by_key[(NON_PRICE_A, "h1")]["dropped"], by_key[(NON_PRICE_A, "h1")]["added"]), (["epu_global_index"], ["asset_growth_12m"]))
        self.assertEqual((by_key[(PAST_PRICE_A, "tier1")]["dropped"], by_key[(PAST_PRICE_A, "tier1")]["added"]), (["epu_global_index"], ["wg_svar"]))
        self.assertEqual((by_key[(PAST_PRICE_B, "h1")]["dropped"], by_key[(PAST_PRICE_B, "h1")]["added"], by_key[(PAST_PRICE_B, "h1")]["n_features_2018"], by_key[(PAST_PRICE_B, "h1")]["n_features_2022"]), (["lag1_m_direction"], [], 2, 1))
        for entry_key in (FIXED8, FIXED14):
            for view in VIEWS:
                self.assertEqual((by_key[(entry_key, view)]["dropped"], by_key[(entry_key, view)]["added"]), ([], []))
        self.assertTrue(by_key[(FIXED14, "tier1")]["constant_2018"])
        self.assertFalse(by_key[(FIXED14, "tier1")]["constant_2022"])
        self.assertFalse(by_key[(FIXED14, "h1")]["constant_2018"])

    def test_dictionaries_copied_from_the_simulated_stage5_report(self):
        """From the SIMULATED Stage 5 report: 3 feature codes get a row (two of them share one row); the row with a pipe inside a cell (5 cells) and the model row with 2 cells are dropped (2 rows); the feature of the later table (`operating_margin`) and the names outside the roster get no row; 2 of the 6 entries get a model row."""
        _, _, summary = baseline()
        dic = summary["dictionaries_copied_from_the_stage5_report"]
        self.assertTrue(dic["source_was_read"])
        self.assertEqual(dic["source_file"], mod.STAGE5_REPORT_NAME)
        self.assertEqual(dic["feature_header"], ["Feature code", "Meaning (SIMULATED)", "Unit", "Source (SIMULATED)"])
        self.assertEqual(sorted(dic["feature_rows"]), ["home_m2_12m_pct", "imf_real_gdp_growth", "share_issuance_12m"])
        self.assertEqual(dic["feature_rows"]["imf_real_gdp_growth"], {"Feature code": "`imf_real_gdp_growth`", "Meaning (SIMULATED)": "SIMULATED meaning one", "Unit": "%", "Source (SIMULATED)": "SIMULATED source"})
        self.assertEqual(dic["feature_rows"]["home_m2_12m_pct"], dic["feature_rows"]["share_issuance_12m"])
        all_features = sorted({f for e in SIM_ROSTER for feats in e["features"].values() for f in feats})
        self.assertEqual(len(all_features), 14)
        self.assertEqual(dic["features_without_a_row"], [f for f in all_features if f not in ("home_m2_12m_pct", "imf_real_gdp_growth", "share_issuance_12m")])
        self.assertIn("operating_margin", dic["features_without_a_row"])
        self.assertIn("epu_global_index", dic["features_without_a_row"])
        self.assertEqual(dic["model_header"], ["Author (SIMULATED)", "Entry", "Architecture (SIMULATED)"])
        self.assertEqual(sorted(dic["model_rows"]), sorted([FIXED8, PAST_PRICE_B]))
        self.assertEqual(dic["model_rows"][FIXED8]["Architecture (SIMULATED)"], "SIMULATED architecture text one")
        self.assertEqual(dic["entries_without_a_row"], sorted(e["entry_key"] for e in SIM_ROSTER if e["entry_key"] not in (FIXED8, PAST_PRICE_B)))
        self.assertEqual(dic["n_rows_dropped_for_their_cell_count"], 2)

    def test_inputs_far_outside_their_baseline(self):
        """SIMULATED extrapolation audit: per result of a fixed-measure entry one audit entry per feature, of which the third has no share and the text note is not a dict. Rows: the 8-fixed-measures entry has 3 features, 2 with a share; the other entry 4 features, 3 with a share; each on 2 views x 6 base steps: 2 * 12 + 3 * 12 = 60 rows, taken once (primary spread model)."""
        _, _, summary = baseline()
        rows = summary["inputs_far_outside_their_baseline"]
        self.assertEqual(len(rows), 60)
        self.assertEqual(sum(1 for r in rows if r["entry_key"] == FIXED8), 24)
        self.assertEqual({r["feature"] for r in rows if r["entry_key"] == FIXED8}, {"imf_real_gdp_growth", "home_m2_12m_pct"})
        self.assertEqual({r["feature"] for r in rows if r["entry_key"] == FIXED14}, {"imf_real_gdp_growth", "operating_margin", "cash_to_assets"})
        for row in rows:
            self.assertIn(row["share_of_rows_beyond_3_sd"], (0.45, 0.004, 0.02))
            self.assertEqual(row["share_of_rows_beyond_3_sd"] == 0.45, row["feature"] == "imf_real_gdp_growth")

    def test_summary_without_the_stage5_report(self):
        """Without a Stage 5 report (`stage5_report_path=None`, or a path that does not exist) `build_summary` still runs, `source_was_read` is False, no row is copied and every feature and entry is listed as without a row; everything else of the summary is the same as with the report, apart from the list of inputs."""
        sim, _, with_report = baseline()
        with tempfile.TemporaryDirectory() as tmp:
            snapshots, _ = write_sim_inputs(tmp, sim)
            loaded_none = mod.load_inputs(snapshots, None)
            loaded_missing = mod.load_inputs(snapshots, str(Path(tmp) / "SIMULATED no such folder" / "SIMULATED_missing.md"))
        self.assertNotIn(mod.STAGE5_REPORT_NAME, loaded_none)
        self.assertEqual(sorted(loaded_none), sorted(loaded_missing))
        summary = mod.build_summary(loaded_none)
        self.assertEqual(summary, mod.build_summary(loaded_missing))
        dic = summary["dictionaries_copied_from_the_stage5_report"]
        self.assertIs(dic["source_was_read"], False)
        self.assertEqual((dic["feature_rows"], dic["model_rows"], dic["feature_header"], dic["model_header"]), ({}, {}, [], []))
        self.assertEqual(len(dic["features_without_a_row"]), 14)
        self.assertEqual(len(dic["entries_without_a_row"]), 6)
        self.assertEqual(len(summary["inputs"]), 12)
        for key in summary:
            if key not in ("inputs", "dictionaries_copied_from_the_stage5_report"):
                self.assertEqual(summary[key], with_report[key], key)
        text = mod.render_report(summary)
        self.assertIn("No row was copied for:", text)
        self.assertNotIn("Rows copied by program", text)

    def test_load_inputs_refuses_a_file_above_the_cap(self):
        """`load_inputs` raises `InputTooLargeError` when a SIMULATED file is larger than the `max_bytes` that the test passes; with a cap above the largest SIMULATED file it loads all 13 inputs (12 JSON or TSV files and the report), the ledger and the report as text."""
        sim, _, _ = baseline()
        with tempfile.TemporaryDirectory() as tmp:
            snapshots, report = write_sim_inputs(tmp, sim)
            with self.assertRaises(mod.InputTooLargeError):
                mod.load_inputs(snapshots, report, max_bytes=10)
            sizes = [p.stat().st_size for p in Path(snapshots).iterdir()] + [Path(report).stat().st_size]
            with self.assertRaises(mod.InputTooLargeError):
                mod.load_inputs(snapshots, report, max_bytes=max(sizes) - 1)
            loaded = mod.load_inputs(snapshots, report, max_bytes=max(sizes))
            # Only the Stage 5 report is above a cap that the snapshot files meet: it is refused too.
            (Path(report)).write_text(sim["stage5_report_text"] + "SIMULATED padding " * (max(sizes) // 10), encoding="utf-8")
            with self.assertRaises(mod.InputTooLargeError):
                mod.load_inputs(snapshots, report, max_bytes=max(sizes))
        self.assertEqual(len(loaded), 13)
        self.assertEqual(loaded[mod.LEDGER_FILE][0], sim["ledger_text"])
        self.assertEqual(loaded[mod.STAGE5_REPORT_NAME][0], sim["stage5_report_text"])
        self.assertEqual(loaded[mod.LOCK_FILE][0], sim["json"][mod.LOCK_FILE])
        self.assertLess(max(sizes), 2000000)

    def test_render_report_headings_and_planted_content(self):
        """`render_report` on the SIMULATED summary: the title line, the 13 top-level section headings in order (sections 0 to 12), the 17 numbered sub-section headings, the frame label "not established for the frame", the planted verdicts in the evidence table, the planted months below the reference, the planted constant predictors, every roster entry and every input file with its SHA-256, and the sentence on the 12 consistency checks."""
        _, _, summary = baseline()
        text = mod.render_report(summary)
        lines = text.split("\n")
        self.assertEqual(lines[0], "# Scoring of the student's guesses and model on the locked test, and the confidence the results support")
        self.assertEqual([line for line in lines if line.startswith("## ")], EXPECTED_TOP_HEADINGS)
        self.assertEqual([line[:8] for line in lines if line.startswith("### ")], EXPECTED_SUBSECTION_PREFIXES)
        self.assertEqual(len([line for line in lines if line.startswith("# ")]), 1)
        self.assertIn("not established for the frame", text)
        self.assertIn("Exploratory signal (unadjusted); not established for the frame |", text)
        self.assertIn("| Gain shown |", text)
        self.assertIn("Not a test of the measures (constant predictor)", text)
        self.assertIn("No gain worth collecting (worse than the reference, unadjusted)", text)
        self.assertEqual(len(EXPECTED_TOP_HEADINGS), 13)
        self.assertEqual(len(EXPECTED_SUBSECTION_PREFIXES), 17)
        self.assertIn("Those were 5 of 11 months (45.5%; 95% interval 14.9% to 79.9%) against the reference that knows last month's range, and 6 of 12 (50.0%; 25.4% to 74.6%) against the constant.", text)
        self.assertNotIn("failed in 5 of 11 months", text)
        self.assertIn("The saved files hold a monthly value only for a month with at least %d scored companies" % SIM_MIN_COMPANIES_FOR_A_VALUE, text)
        self.assertIn("**2 of the 24 frozen models are constant predictors:**", text)
        self.assertIn("48 comparisons", text)
        for entry in SIM_ROSTER:
            self.assertIn("`%s`" % entry["entry_key"], text)
        for name, item in summary["inputs"].items():
            self.assertIn("| `%s` | `%s` | %d |" % (name, item["sha256"], item["bytes"]), text)
        self.assertIn("(no description in this module)", text)
        self.assertIn("SIMULATED architecture text one", text)
        self.assertIn(mod.FIGURE_1_NAME, text)
        self.assertIn(mod.FIGURE_2_NAME, text)
        self.assertIn("Python 3.14.10", text)
        self.assertIn("12 of 12 consistency checks on the saved result files pass.", text)
        self.assertNotIn("**does not pass**", text)
        self.assertEqual(text.count("| passes |"), 12)

    def test_render_report_is_pure(self):
        """`render_report` leaves the summary unchanged and gives the same text for the same summary."""
        _, _, summary = baseline()
        before = copy.deepcopy(summary)
        first = mod.render_report(summary)
        self.assertEqual(summary, before)
        self.assertEqual(mod.render_report(copy.deepcopy(summary)), first)

    def test_no_identifier_keys_and_no_home_path_in_the_outputs(self):
        """Privacy: no key at any depth of the output JSON is named `entity_id`, `symbol` or `ticker` (in any letter case), and neither the canonical JSON text nor the report holds a `/home/` path."""
        _, _, summary = baseline()
        text = mod.canonical_json(summary)
        keys = {str(key).lower() for key in walk_keys(json.loads(text))}
        self.assertGreater(len(keys), 100)
        for forbidden in ("entity_id", "symbol", "ticker"):
            self.assertNotIn(forbidden, keys)
        self.assertNotIn("/home/", text)
        self.assertNotIn("/home/", mod.render_report(summary))

    def test_build_summary_is_pure(self):
        """`build_summary` does not change its input (deep copy before, comparison after) and gives equal results for two calls on equal inputs; the result also survives a round trip through the canonical JSON text."""
        _, loaded, summary = baseline()
        mine = copy.deepcopy(loaded)
        before = copy.deepcopy(mine)
        first = mod.build_summary(mine)
        self.assertEqual(mine, before)
        second = mod.build_summary(mine)
        self.assertEqual(first, second)
        self.assertEqual(first, summary)
        self.assertEqual(mod.canonical_json(first), mod.canonical_json(second))
        self.assertEqual(mod.canonical_json(json.loads(mod.canonical_json(first))), mod.canonical_json(first))


class PlantedDefectTests(unittest.TestCase):
    """Mutation gates: one planted defect per test in a fresh copy of the SIMULATED inputs, through `load_inputs` and `build_summary`. Each test names the exact set of consistency checks that must stop passing; every other check must keep passing."""

    def assert_failing(self, sim, expected):
        failing, checks = failing_checks_of(sim)
        self.assertEqual(failing, set(expected))
        return checks

    def test_one_saved_score_changed_by_001_in_a_us_only_cell(self):
        """Planted: one saved score + 0.01 (US-only group, primary spread model). The three checks that hold the score stop passing (score minus `null_ref` = paired gain; score minus the intercept-only reference = paired gain, a check of the program's version of 2026-12-21; `m` part + `w` part = score), each with a largest difference of 0.01; no other check does."""
        sim = build_sim_inputs()
        sim_result_in(sim, "S2_OPEN_Q4_18", "Q4_18", PAST_PRICE_B, "h1")["scale_heads"][PRIMARY]["ipw_score_option3a"] += 0.01
        checks = self.assert_failing(sim, {"score_minus_null_ref_equals_paired_gain", "score_minus_intercept_only_reference_equals_paired_gain", "m_part_plus_w_part_equals_score"})
        self.assertAlmostEqual(checks["score_minus_null_ref_equals_paired_gain"]["max_abs_difference"], 0.01, delta=1e-12)
        self.assertAlmostEqual(checks["score_minus_intercept_only_reference_equals_paired_gain"]["max_abs_difference"], 0.01, delta=1e-12)
        self.assertEqual(checks["score_minus_intercept_only_reference_equals_paired_gain"]["n_checked"], 198)
        self.assertAlmostEqual(checks["m_part_plus_w_part_equals_score"]["max_abs_difference"], 0.01, delta=1e-12)

    def test_one_saved_score_changed_by_001_in_a_pooled_cell(self):
        """Planted: one saved pooled score + 0.01 (Taiwan + US group, companion spread model). Besides the three checks that hold the score, the US weight share solved from this entry's scores now differs from the other entries' (by 0.01 / (US score - Taiwan score) = 0.01 / 0.1 = 0.1), so that check stops passing too; no other check does."""
        sim = build_sim_inputs()
        sim_result_in(sim, "S2_OPEN_Q4_18", "Q4_18", FIXED8, "h1")["scale_heads"][COMPANION]["ipw_score_option3a"] += 0.01
        checks = self.assert_failing(sim, {"score_minus_null_ref_equals_paired_gain", "score_minus_intercept_only_reference_equals_paired_gain", "m_part_plus_w_part_equals_score", "us_weight_share_same_for_every_entry_of_a_cell"})
        self.assertAlmostEqual(checks["us_weight_share_same_for_every_entry_of_a_cell"]["max_spread"], 0.1, delta=1e-9)

    def test_m_part_changed_by_001(self):
        """Planted: the saved `m` part of one score + 0.01. Only the check `m` part + `w` part = score stops passing."""
        sim = build_sim_inputs()
        sim_result_in(sim, "S7_OPEN_Q4_22", "Q4_22", NON_PRICE_A, "tier1")["scale_heads"][PRIMARY]["ipw_m_score_option3a"] += 0.01
        self.assert_failing(sim, {"m_part_plus_w_part_equals_score"})

    def test_paired_gain_changed_by_001(self):
        """Planted: one saved paired gain over `null_ref` + 0.01. The score check stops passing, and so does the check that `z_stat` is the gain over the effective standard error (0.01 / 0.02 = 0.5 off); no other check does."""
        sim = build_sim_inputs()
        sim_result_in(sim, "S1_OPEN_Q2_18", "Q2_18", FIXED14, "h1")["scale_heads"][PRIMARY]["vs_null_ref_paired"]["delta_ipw"] += 0.01
        checks = self.assert_failing(sim, {"score_minus_null_ref_equals_paired_gain", "se_eff_is_max_of_the_two_and_z_is_gain_over_se_eff"})
        self.assertAlmostEqual(checks["se_eff_is_max_of_the_two_and_z_is_gain_over_se_eff"]["max_abs_difference_z"], 0.5, delta=1e-9)
        self.assertLess(checks["se_eff_is_max_of_the_two_and_z_is_gain_over_se_eff"]["max_abs_difference_se"], 1e-12)

    def test_effective_standard_error_changed_by_001(self):
        """Planted: one saved effective standard error + 0.01, so it is no longer the larger of the two. Only that check stops passing, with a largest difference of 0.01."""
        sim = build_sim_inputs()
        sim_result_in(sim, "S8_OPEN_Q3_22", "Q3_22", PAST_PRICE_A, "h1")["scale_heads"][COMPANION]["vs_intercept_only_null_paired"]["se_eff"] += 0.01
        checks = self.assert_failing(sim, {"se_eff_is_max_of_the_two_and_z_is_gain_over_se_eff"})
        self.assertAlmostEqual(checks["se_eff_is_max_of_the_two_and_z_is_gain_over_se_eff"]["max_abs_difference_se"], 0.01, delta=1e-12)

    def test_two_entries_of_one_cell_with_different_reference_scores(self):
        """Planted: in one US-only cell one entry's `null_ref` + 0.01, with its score and `m` part moved by the same 0.01 and its saved paired gain over the intercept-only reference moved with the score (the `z_stat` of that comparison recomputed), so that the entry stays consistent with itself. Only the check that every entry of a cell has the same reference score stops passing, with a spread of 0.01. Second case, the plant of this test as it stood on 2026-12-20 (the paired gain over the intercept-only reference left as it was): the check "score minus the intercept-only reference = paired gain" of the program's version of 2026-12-21 stops passing too."""
        sim = build_sim_inputs()
        head = sim_result_in(sim, "S6_OPEN_Q2_22", "Q2_22", NON_PRICE_B, "h1")["scale_heads"][PRIMARY]
        for key in ("null_ref_ipw_score_option3a", "ipw_score_option3a", "ipw_m_score_option3a"):
            head[key] += 0.01
        head["vs_intercept_only_null_paired"]["delta_ipw"] += 0.01
        head["vs_intercept_only_null_paired"]["z_stat"] = head["vs_intercept_only_null_paired"]["delta_ipw"] / head["vs_intercept_only_null_paired"]["se_eff"]
        checks = self.assert_failing(sim, {"reference_score_same_for_every_entry_of_a_cell"})
        self.assertAlmostEqual(checks["reference_score_same_for_every_entry_of_a_cell"]["max_spread"], 0.01, delta=1e-12)
        sim = build_sim_inputs()
        head = sim_result_in(sim, "S6_OPEN_Q2_22", "Q2_22", NON_PRICE_B, "h1")["scale_heads"][PRIMARY]
        for key in ("null_ref_ipw_score_option3a", "ipw_score_option3a", "ipw_m_score_option3a"):
            head[key] += 0.01
        checks = self.assert_failing(sim, {"reference_score_same_for_every_entry_of_a_cell", "score_minus_intercept_only_reference_equals_paired_gain"})
        self.assertAlmostEqual(checks["score_minus_intercept_only_reference_equals_paired_gain"]["max_abs_difference"], 0.01, delta=1e-12)

    def test_only_the_reference_score_of_one_entry_changed(self):
        """Planted: only one entry's `null_ref` + 0.01. The check on the reference scores of a cell stops passing, and the score check too (score minus `null_ref` no longer equals the paired gain); no other check does."""
        sim = build_sim_inputs()
        sim_result_in(sim, "S3_OPEN_Q3_18", "Q3_18", FIXED14, "tier1")["scale_heads"][PRIMARY]["null_ref_ipw_score_option3a"] += 0.01
        self.assert_failing(sim, {"reference_score_same_for_every_entry_of_a_cell", "score_minus_null_ref_equals_paired_gain"})

    def test_companion_head_references_differ(self):
        """Planted: under the companion spread model one saved intercept-only reference score + 0.01, so the two references are no longer the same number. That check stops passing, and with it the two checks on the intercept-only reference of the program's version of 2026-12-21: the score minus that reference no longer equals the saved paired gain (0.01 off), and the entries of the cell no longer share one intercept-only reference score (spread 0.01). No other check stops passing."""
        sim = build_sim_inputs()
        sim_result_in(sim, "S2_OPEN_Q4_18", "Q4_18", NON_PRICE_A, "tier1")["scale_heads"][COMPANION]["intercept_only_null_ipw_score_option3a"] += 0.01
        checks = self.assert_failing(sim, {"companion_head_two_references_are_the_same", "score_minus_intercept_only_reference_equals_paired_gain", "intercept_only_reference_score_same_for_every_entry_of_a_cell"})
        self.assertAlmostEqual(checks["companion_head_two_references_are_the_same"]["max_abs_difference"], 0.01, delta=1e-12)
        self.assertAlmostEqual(checks["score_minus_intercept_only_reference_equals_paired_gain"]["max_abs_difference"], 0.01, delta=1e-12)
        self.assertAlmostEqual(checks["intercept_only_reference_score_same_for_every_entry_of_a_cell"]["max_spread"], 0.01, delta=1e-12)

    def test_paired_gain_over_the_intercept_only_reference_changed_by_001(self):
        """Planted for the check "score minus the intercept-only reference = paired gain": one saved paired gain over the intercept-only reference + 0.01 (primary spread model), with the `z_stat` of that comparison recomputed so that no other check is touched. Only that check stops passing, with a largest difference of 0.01 over 198 records. Second case, without the recomputed `z_stat`: the check that `z_stat` is the gain over the effective standard error stops passing too (0.01 / 0.02 = 0.5 off)."""
        name = "score_minus_intercept_only_reference_equals_paired_gain"
        sim = build_sim_inputs()
        paired = sim_result_in(sim, "S3_OPEN_Q3_18", "Q3_18", NON_PRICE_A, "h1")["scale_heads"][PRIMARY]["vs_intercept_only_null_paired"]
        paired["delta_ipw"] += 0.01
        paired["z_stat"] = paired["delta_ipw"] / paired["se_eff"]
        checks = self.assert_failing(sim, {name})
        self.assertAlmostEqual(checks[name]["max_abs_difference"], 0.01, delta=1e-12)
        self.assertEqual(checks[name]["n_checked"], 198)
        sim = build_sim_inputs()
        sim_result_in(sim, "S3_OPEN_Q3_18", "Q3_18", NON_PRICE_A, "h1")["scale_heads"][PRIMARY]["vs_intercept_only_null_paired"]["delta_ipw"] += 0.01
        checks = self.assert_failing(sim, {name, "se_eff_is_max_of_the_two_and_z_is_gain_over_se_eff"})
        self.assertAlmostEqual(checks["se_eff_is_max_of_the_two_and_z_is_gain_over_se_eff"]["max_abs_difference_z"], 0.5, delta=1e-9)
        # A difference just below the tolerance of 1e-9 passes; one just above does not.
        for shift, want in ((5e-10, set()), (2e-9, {name})):
            sim = build_sim_inputs()
            paired = sim_result_in(sim, "S3_OPEN_Q3_18", "Q3_18", NON_PRICE_A, "h1")["scale_heads"][PRIMARY]["vs_intercept_only_null_paired"]
            paired["delta_ipw"] += shift
            paired["z_stat"] = paired["delta_ipw"] / paired["se_eff"]
            self.assert_failing(sim, want)

    def test_two_entries_of_one_cell_with_different_intercept_only_reference_scores(self):
        """Planted for the check "the intercept-only reference score is the same for every entry of a cell": under the primary spread model (where the check of the companion spread model on the two references does not look) one entry's intercept-only reference score + 0.01, with its saved paired gain over that reference moved by -0.01 and the `z_stat` recomputed, so that the entry stays consistent with itself. Only that check stops passing, with a spread of 0.01 over 66 cells. Second case: the reference alone + 0.01: the check "score minus the intercept-only reference = paired gain" stops passing too."""
        name = "intercept_only_reference_score_same_for_every_entry_of_a_cell"
        sim = build_sim_inputs()
        head = sim_result_in(sim, "S7_OPEN_Q4_22", "Q4_22", FIXED14, "tier1")["scale_heads"][PRIMARY]
        head["intercept_only_null_ipw_score_option3a"] += 0.01
        head["vs_intercept_only_null_paired"]["delta_ipw"] -= 0.01
        head["vs_intercept_only_null_paired"]["z_stat"] = head["vs_intercept_only_null_paired"]["delta_ipw"] / head["vs_intercept_only_null_paired"]["se_eff"]
        checks = self.assert_failing(sim, {name})
        self.assertAlmostEqual(checks[name]["max_spread"], 0.01, delta=1e-12)
        self.assertEqual(checks[name]["n_cells_checked"], 66)
        _, summary = summary_of(sim)
        spreads = sorted(c["intercept_only_null_spread_across_entries"] for c in summary["cells"])
        self.assertLess(spreads[-2], 1e-12)
        self.assertAlmostEqual(spreads[-1], 0.01, delta=1e-12)
        sim = build_sim_inputs()
        sim_result_in(sim, "S7_OPEN_Q4_22", "Q4_22", FIXED14, "tier1")["scale_heads"][PRIMARY]["intercept_only_null_ipw_score_option3a"] += 0.01
        self.assert_failing(sim, {name, "score_minus_intercept_only_reference_equals_paired_gain"})

    def test_the_two_checks_on_the_intercept_only_reference_do_not_pass_when_nothing_could_be_checked(self):
        """`consistency_checks` called directly with hand-made SIMULATED records. With one record that holds a score, an intercept-only reference and a paired gain that fit (0.50 - 0.40 = 0.10), and one cell whose entries share the reference (spread 0), both checks of the program's version of 2026-12-21 pass with 1 item checked. With no record that holds all three numbers (the reference missing, the paired gain missing, no record at all) the check "score minus the intercept-only reference = paired gain" has 0 items checked and does not pass; with no cell that holds a spread, the check on the spread does not pass either. A paired gain that is 0.01 off does not pass."""
        lock = {"python_version": "3.14.10"}

        def record(intercept=0.40, delta=0.10):
            return {"ipw_score": 0.50, "intercept_null": intercept, "vs_intercept": None if delta is None else {"delta_ipw": delta}, "head": PRIMARY}

        def cell(spread):
            return {"n_distinct_universes": 1, "null_ref_spread_across_entries": 0.0, "intercept_only_null_spread_across_entries": spread, "us_weight_share_spread_across_entries": None, "n_tw": 0, "n_us": 5}

        first, second = "score_minus_intercept_only_reference_equals_paired_gain", "intercept_only_reference_score_same_for_every_entry_of_a_cell"
        checks = mod.consistency_checks([record()], {"SIMULATED cell": cell(0.0)}, {}, [], lock)
        self.assertEqual(sorted(checks), sorted(EXPECTED_CHECK_NAMES))
        self.assertEqual((checks[first]["n_checked"], checks[first]["passes"]), (1, True))
        self.assertLess(checks[first]["max_abs_difference"], 1e-12)
        self.assertEqual(checks[second], {"n_cells_checked": 1, "max_spread": 0.0, "passes": True})
        for records in ([], [record(intercept=None)], [record(delta=None)], [{"ipw_score": None, "intercept_null": 0.4, "vs_intercept": {"delta_ipw": 0.1}, "head": PRIMARY}]):
            checks = mod.consistency_checks(records, {"SIMULATED cell": cell(None)}, {}, [], lock)
            self.assertEqual((checks[first]["n_checked"], checks[first]["passes"]), (0, False), str(records))
            self.assertEqual(checks[second], {"n_cells_checked": 0, "max_spread": None, "passes": False}, str(records))
        checks = mod.consistency_checks([record(delta=0.11)], {"SIMULATED cell": cell(0.01)}, {}, [], lock)
        self.assertIs(checks[first]["passes"], False)
        self.assertAlmostEqual(checks[first]["max_abs_difference"], 0.01, delta=1e-12)
        self.assertEqual(checks[second], {"n_cells_checked": 1, "max_spread": 0.01, "passes": False})
        # One cell with a spread and one without: only the cell with a spread is counted.
        checks = mod.consistency_checks([record()], {"SIMULATED cell 1": cell(0.0), "SIMULATED cell 2": cell(None)}, {}, [], lock)
        self.assertEqual(checks[second], {"n_cells_checked": 1, "max_spread": 0.0, "passes": True})

    def test_missing_company_count_of_one_market_is_read_as_zero(self):
        """Planted: the saved results of one US-only cell (step S2, view `h1`, three entries) hold no count of Taiwan companies (the key is absent in one result and None in the two others). The program's docstrings say that a count that a saved result does not hold is read as 0, in the cells and in the rows of the evidence family alike (before 2026-12-21 the evidence rows carried None). Expected: the summary is built, every consistency check passes, and the cells, the evidence family and the leaderboards are equal to those of the consistent fixture, in which the same count is the number 0."""
        sim = build_sim_inputs()
        for i, entry_key in enumerate((FIXED14, NON_PRICE_B, PAST_PRICE_B)):
            scalars = sim_result_in(sim, "S2_OPEN_Q4_18", "Q4_18", entry_key, "h1")["result_scalars"]
            self.assertEqual(scalars["n_tw_companies"], 0)
            if i == 0:
                del scalars["n_tw_companies"]
            else:
                scalars["n_tw_companies"] = None
        _, summary = summary_of(sim)
        _, _, consistent = baseline()
        self.assertEqual({name for name, chk in summary["consistency_checks"].items() if not chk["passes"]}, set())
        row = evidence_row(summary, "S2_OPEN_Q4_18", FIXED14, "h1", PRIMARY)
        self.assertEqual((row["n_tw"], row["n_us"], row["n_companies"]), (0, 6, 6))
        self.assertIs(type(row["n_tw"]), int)
        cell = cell_of(summary, "S2_OPEN_Q4_18", "Q4_18", "h1", "tw_test_a", SIM_GROUP_B, PRIMARY)
        self.assertEqual((cell["n_tw"], cell["n_us"], cell["us_weight_share"]), (0, 6, 1.0))
        for key in ("cells", "student_measure_evidence", "leaderboards", "months_below_reference"):
            self.assertEqual(summary[key], consistent[key], key)
        self.assertIn("| 6 (0 + 6) |", mod.render_report(summary))

    def test_residual_dependence_key_of_the_leaderboards_and_its_sentence(self):
        """Every entry of every SIMULATED leaderboard holds the saved correlation between the size of the standardized error in `m` and the standardized error in ln `w` under the key that says so, `residual_dependence_pearson_of_abs_standardized_m_error_and_standardized_ln_w_error` (0.21 in the fixture), with the number of rows it rests on (the fixture's rows of the result minus 5); no other key of an entry holds "residual_dependence" or the unexplained "w1". Section 8 of the report states the correlation and the rows for the 8-fixed-measures entry on the primary result (0.21; 552 - 5 = 547 rows); with the value missing it states the assumption without a number."""
        sim, _, summary = baseline()
        key = "residual_dependence_pearson_of_abs_standardized_m_error_and_standardized_ln_w_error"
        n_entries = 0
        for board in summary["leaderboards"]:
            for entry in board["entries"]:
                n_entries += 1
                res = sim_result_in(sim, board["step_id"], board["eval_label"], entry["entry_key"], board["view"])
                self.assertEqual(entry[key], 0.21)
                self.assertEqual(entry["residual_dependence_n_rows"], res["result_scalars"]["n_rows"] - 5)
                self.assertEqual(sorted(k for k in entry if "residual" in k or "w1" in k), ["residual_dependence_n_rows", key])
        self.assertEqual(n_entries, 192)
        text = lines_text(mod._render_limits(summary))
        self.assertIn("gives a Pearson correlation of 0.21 between the size of the standardized error in `m` and the standardized error in ln `w` (547 rows with a positive `w`, unweighted;", text)
        planted = planted_summary()
        board_entry_of(planted, PRIMARY, FIXED8)[key] = None
        text = lines_text(mod._render_limits(planted))
        self.assertNotIn("Pearson correlation", text)
        self.assertIn("- **The joint density treats `m` and `w` as independent given the inputs.** Every entry and both references are scored under the same assumption; how much it moves a paired gain was not measured.", text)
        planted = planted_summary()
        board_entry_of(planted, PRIMARY, FIXED8)[key] = -0.034
        board_entry_of(planted, PRIMARY, FIXED8)["residual_dependence_n_rows"] = 1234
        self.assertIn("gives a Pearson correlation of -0.03 between the size of the standardized error in `m` and the standardized error in ln `w` (1234 rows with a positive `w`, unweighted;", lines_text(mod._render_limits(planted)))

    def test_two_company_universes_in_one_cell(self):
        """Planted: one entry of one cell carries another SIMULATED universe string (both spread models). Only the check "one company universe per cell" stops passing, with 2 cells affected (one per spread model)."""
        sim = build_sim_inputs()
        res = sim_result_in(sim, "S1_OPEN_Q2_18", "Q2_18", NON_PRICE_A, "h1")
        res["result_scalars"]["entity_universe_sha256"] = "SIMULATED_UNIVERSE_OTHER"
        res["scale_heads"][PRIMARY]["entity_universe_sha256"] = "SIMULATED_UNIVERSE_OTHER"
        checks = self.assert_failing(sim, {"one_company_universe_per_cell"})
        self.assertEqual(checks["one_company_universe_per_cell"]["n_cells_with_more_than_one_universe"], 2)

    def test_row_key_hash_of_a_slice_differs_from_the_variant_set(self):
        """Planted: one SIMULATED row-key string of the 2022 variant set differs from the one of the 2018-model slice. Only that check stops passing: 3 of 4 pairs equal. Two missing hashes are not "equal" either, and with no pair to compare the check does not pass."""
        sim = build_sim_inputs()
        sim["json"][dict(mod.STEP_SUMMARY_FILES)["S7_OPEN_Q4_22"]]["evaluation_sets"][0]["row_keys_sha256"] = "SIMULATED_ROW_KEYS_OTHER"
        name = "rows_of_the_2018_model_slices_equal_rows_of_the_2022_variant_sets"
        checks = self.assert_failing(sim, {name})
        self.assertEqual((checks[name]["n_pairs_checked"], checks[name]["n_pairs_with_equal_row_key_hash"]), (4, 3))
        sim = build_sim_inputs()
        sim["json"][dict(mod.STEP_SUMMARY_FILES)["S8_OPEN_Q3_22"]]["evaluation_sets"][1]["row_keys_sha256"] = None
        for item in sim["json"][dict(mod.STEP_SUMMARY_FILES)[mod.SLICE_STEP]]["evaluation_sets"].values():
            if item["eval_label"] == "Q3_18_rows_of_Q3_22" and item["view"] == "tier1":
                item["row_keys_sha256"] = None
        checks = self.assert_failing(sim, {name})
        self.assertEqual((checks[name]["n_pairs_checked"], checks[name]["n_pairs_with_equal_row_key_hash"]), (4, 3))
        sim = build_sim_inputs()
        sim["json"][dict(mod.STEP_SUMMARY_FILES)["S7_OPEN_Q4_22"]]["evaluation_sets"] = []
        sim["json"][dict(mod.STEP_SUMMARY_FILES)["S8_OPEN_Q3_22"]]["evaluation_sets"] = []
        checks = self.assert_failing(sim, {name})
        self.assertEqual(checks[name]["n_pairs_checked"], 0)

    def test_ledger_openings_out_of_order(self):
        """Planted: two openings swapped in the SIMULATED ledger (Q4_18 before Q2_18). Only the ledger check stops passing; all 8 events are still found."""
        sim = build_sim_inputs()
        events = list(SIM_LEDGER_EVENTS)
        i, j = events.index("LOCKED_TEST_OPENED_Q2_18"), events.index("LOCKED_TEST_OPENED_Q4_18")
        events[i], events[j] = events[j], events[i]
        sim["ledger_text"] = sim_ledger_text(events)
        name = "ledger_roster_lock_precedes_every_opening_and_openings_are_in_order"
        checks = self.assert_failing(sim, {name})
        self.assertEqual(checks[name]["events_found"], 8)

    def test_ledger_roster_lock_after_an_opening_or_an_event_missing(self):
        """Planted: the roster lock moved behind the first opening; then one opening removed from the SIMULATED ledger (7 of 8 events found). Each time only the ledger check stops passing."""
        name = "ledger_roster_lock_precedes_every_opening_and_openings_are_in_order"
        sim = build_sim_inputs()
        events = [e for e in SIM_LEDGER_EVENTS if e != "STAGE6_ROSTER_LOCKED_V1"]
        events.insert(events.index("LOCKED_TEST_OPENED_Q2_18") + 1, "STAGE6_ROSTER_LOCKED_V1")
        sim["ledger_text"] = sim_ledger_text(events)
        self.assert_failing(sim, {name})
        sim = build_sim_inputs()
        sim["ledger_text"] = sim_ledger_text([e for e in SIM_LEDGER_EVENTS if e != "QUADRANT_OPENED_Q1_22"])
        checks = self.assert_failing(sim, {name})
        self.assertEqual((checks[name]["events_found"], checks[name]["events_wanted"]), (7, 8))

    def test_interpreter_version_recorded_in_the_roster_lock(self):
        """The check on the interpreter passes for a recorded Python 3.14.x (the consistent fixture records 3.14.10) and stops passing, alone, for a recorded 3.12.3 and for a lock without a recorded version."""
        name = "interpreter_of_the_live_run_as_recorded_in_the_roster_lock"
        sim = build_sim_inputs()
        sim["json"][mod.LOCK_FILE]["python_version"] = "3.12.3"
        checks = self.assert_failing(sim, {name})
        self.assertEqual(checks[name]["python_version"], "3.12.3")
        sim = build_sim_inputs()
        del sim["json"][mod.LOCK_FILE]["python_version"]
        checks = self.assert_failing(sim, {name})
        self.assertIsNone(checks[name]["python_version"])
        sim = build_sim_inputs()
        sim["json"][mod.LOCK_FILE]["python_version"] = "3.14.0"
        self.assert_failing(sim, set())


class CommandLineTests(unittest.TestCase):
    """`main(argv)` with temporary paths only (all five path arguments are always passed) and captured standard output."""

    def test_first_run_second_run_and_check(self):
        """First run (`--no-figures`, SIMULATED clock of 2001): exit code 0, the JSON and the report are written, no figures folder. Second identical run (SIMULATED clock of 2002): exit code 0, both files byte-identical, the saved `generated_at_utc` of 2001 kept. `--check`: exit code 0 and nothing written. After one number of a SIMULATED input file is changed (a number that stands in the JSON and in a table of the report): `--check` gives exit code 1 and still writes nothing; a plain run without `--overwrite` returns exit code 2, prints the one line that names both outputs as existing with other content, and leaves both files as they were (the program of 2026-12-20 raised `OutputExistsError` here); with `--overwrite` both are replaced and the JSON is stamped by the clock of that run."""
        sim, _, summary = baseline()
        with tempfile.TemporaryDirectory() as tmp:
            snapshots, stage5_report = write_sim_inputs(tmp, sim)
            argv, out = main_arguments(tmp, snapshots, stage5_report)
            code, printed = run_main(argv + ["--no-figures"], clock_year=2001)
            self.assertEqual(code, 0)
            self.assertIn("WROTE_JSON written %s" % mod.OUT_JSON_NAME, printed)
            self.assertIn("WROTE_REPORT written %s" % mod.OUT_REPORT_NAME, printed)
            self.assertNotIn("WROTE_FIGURE", printed)
            self.assertIn("COUNTS result_head_records=198 cells=66 inventory_rows=24 evidence_rows=48 winner_tables=96", printed)
            self.assertIn("DICTIONARY_ROWS source_was_read=True features_copied=3 features_without_a_row=11 entries_copied=2 entries_without_a_row=4 rows_dropped=2", printed)
            self.assertIn("CONSISTENCY_CHECKS total=12 not_passing=0", printed)
            self.assertNotIn(tmp, printed)
            self.assertNotIn("/home/", printed)
            self.assertFalse(out["figures"].exists())
            json_bytes = out["json"].read_bytes()
            report_bytes = out["report"].read_bytes()
            saved = json.loads(json_bytes.decode("utf-8"))
            self.assertEqual(saved["generated_at_utc"], "2001-01-02T03:04:05Z")
            self.assertEqual(json_bytes.decode("utf-8"), mod.canonical_json(saved))
            del saved["generated_at_utc"]
            self.assertEqual(saved, json.loads(mod.canonical_json(summary)))
            self.assertEqual(report_bytes.decode("utf-8"), mod.render_report(summary) + "\n")
            self.assertNotIn("/home/", json_bytes.decode("utf-8"))
            self.assertNotIn("/home/", report_bytes.decode("utf-8"))

            code, printed = run_main(argv + ["--no-figures"], clock_year=2002)
            self.assertEqual(code, 0)
            self.assertIn("WROTE_JSON unchanged %s" % mod.OUT_JSON_NAME, printed)
            self.assertIn("WROTE_REPORT unchanged %s" % mod.OUT_REPORT_NAME, printed)
            self.assertEqual(out["json"].read_bytes(), json_bytes)
            self.assertEqual(out["report"].read_bytes(), report_bytes)
            self.assertEqual(json.loads(out["json"].read_text(encoding="utf-8"))["generated_at_utc"], "2001-01-02T03:04:05Z")

            listing = sorted(str(p) for p in Path(tmp).rglob("*"))
            code, printed = run_main(argv + ["--check"], clock_year=2003)
            self.assertEqual(code, 0)
            self.assertEqual(printed, "CHECK recomputed_equals_saved True\n")
            self.assertEqual(sorted(str(p) for p in Path(tmp).rglob("*")), listing)
            self.assertEqual(out["json"].read_bytes(), json_bytes)

            changed = copy.deepcopy(sim)
            sim_result_in(changed, "S6_OPEN_Q2_22", "Q2_22", PAST_PRICE_B, "tier1")["result_scalars"]["m_mae_pp"] += 0.25
            name = dict(mod.STEP_SUMMARY_FILES)["S6_OPEN_Q2_22"]
            (Path(snapshots) / name).write_text(json.dumps(changed["json"][name], sort_keys=True, indent=1, allow_nan=False) + "\n", encoding="utf-8")
            code, printed = run_main(argv + ["--check"], clock_year=2003)
            self.assertEqual(code, 1)
            self.assertEqual(printed, "CHECK recomputed_equals_saved False\n")
            self.assertEqual(sorted(str(p) for p in Path(tmp).rglob("*")), listing)
            self.assertEqual(out["json"].read_bytes(), json_bytes)
            code, printed = run_main(argv + ["--no-figures"], clock_year=2004)
            self.assertEqual(code, 2)
            self.assertEqual(printed, "REFUSED nothing_written outputs_existing_with_other_content=2 %s,%s\n" % (mod.OUT_JSON_NAME, mod.OUT_REPORT_NAME))
            self.assertEqual(sorted(str(p) for p in Path(tmp).rglob("*")), listing)
            self.assertEqual(out["json"].read_bytes(), json_bytes)
            self.assertEqual(out["report"].read_bytes(), report_bytes)
            code, printed = run_main(argv + ["--no-figures", "--overwrite"], clock_year=2004)
            self.assertEqual(code, 0)
            self.assertIn("WROTE_JSON replaced %s" % mod.OUT_JSON_NAME, printed)
            self.assertIn("WROTE_REPORT replaced %s" % mod.OUT_REPORT_NAME, printed)
            self.assertEqual(json.loads(out["json"].read_text(encoding="utf-8"))["generated_at_utc"], "2004-01-02T03:04:05Z")
            self.assertEqual(run_main(argv + ["--check"])[0], 0)

    def test_check_without_a_saved_json(self):
        """`--check` without a saved JSON gives exit code 1, says so, and writes nothing."""
        sim, _, _ = baseline()
        with tempfile.TemporaryDirectory() as tmp:
            snapshots, stage5_report = write_sim_inputs(tmp, sim)
            argv, out = main_arguments(tmp, snapshots, stage5_report)
            listing = sorted(str(p) for p in Path(tmp).rglob("*"))
            code, printed = run_main(argv + ["--check"])
            self.assertEqual(code, 1)
            self.assertEqual(printed, "CHECK no_saved_summary\n")
            self.assertEqual(sorted(str(p) for p in Path(tmp).rglob("*")), listing)
            self.assertFalse(out["json"].exists())
            self.assertFalse(out["report"].exists())
            self.assertFalse(out["figures"].exists())

    def test_existing_report_with_other_content(self):
        """An existing report with other content and no `--overwrite`: `main` returns exit code 2, prints one line that says that nothing was written and names the report as the 1 output that exists with other content, and leaves the report with its other content and the JSON with its bytes (the program of 2026-12-20 let an `OutputExistsError` leave `main` here). With `--overwrite` the report is replaced and the exit code is 0."""
        sim, _, summary = baseline()
        with tempfile.TemporaryDirectory() as tmp:
            snapshots, stage5_report = write_sim_inputs(tmp, sim)
            argv, out = main_arguments(tmp, snapshots, stage5_report)
            self.assertEqual(run_main(argv + ["--no-figures"], clock_year=2001)[0], 0)
            json_bytes = out["json"].read_bytes()
            out["report"].write_text("SIMULATED other content of the report\n", encoding="utf-8")
            code, printed = run_main(argv + ["--no-figures"], clock_year=2002)
            self.assertEqual(code, 2)
            self.assertEqual(printed, "REFUSED nothing_written outputs_existing_with_other_content=1 %s\n" % mod.OUT_REPORT_NAME)
            self.assertEqual(out["report"].read_text(encoding="utf-8"), "SIMULATED other content of the report\n")
            self.assertEqual(out["json"].read_bytes(), json_bytes)
            code, printed = run_main(argv + ["--no-figures", "--overwrite"], clock_year=2002)
            self.assertEqual(code, 0)
            self.assertIn("WROTE_JSON unchanged %s" % mod.OUT_JSON_NAME, printed)
            self.assertIn("WROTE_REPORT replaced %s" % mod.OUT_REPORT_NAME, printed)
            self.assertEqual(out["report"].read_text(encoding="utf-8"), mod.render_report(summary) + "\n")
            self.assertEqual(out["json"].read_bytes(), json_bytes)

    def test_figures_are_written_once_and_then_unchanged(self):
        """`main` with a temporary figures folder writes the two PNG files (both start with the PNG signature bytes) and reports "written"; a second run reports "unchanged" for both and leaves their bytes as they were; `write_figures` called directly on the same summary reports "unchanged" too, and "replaced" (with `overwrite`) or `OutputExistsError` (without) for a file with other bytes."""
        sim, _, summary = baseline()
        with tempfile.TemporaryDirectory() as tmp:
            snapshots, stage5_report = write_sim_inputs(tmp, sim)
            argv, out = main_arguments(tmp, snapshots, stage5_report)
            code, printed = run_main(argv, clock_year=2001)
            self.assertEqual(code, 0)
            paths = [out["figures"] / mod.FIGURE_1_NAME, out["figures"] / mod.FIGURE_2_NAME]
            for path in paths:
                self.assertIn("WROTE_FIGURE written %s" % path.name, printed)
                self.assertTrue(path.is_file())
                self.assertEqual(path.read_bytes()[:8], PNG_SIGNATURE)
                self.assertGreater(path.stat().st_size, 5000)
            self.assertEqual(sorted(p.name for p in out["figures"].iterdir()), sorted(p.name for p in paths))
            first_bytes = [path.read_bytes() for path in paths]
            code, printed = run_main(argv, clock_year=2002)
            self.assertEqual(code, 0)
            for path in paths:
                self.assertIn("WROTE_FIGURE unchanged %s" % path.name, printed)
            self.assertEqual([path.read_bytes() for path in paths], first_bytes)
            self.assertEqual(mod.write_figures(summary, str(out["figures"]), False), [("unchanged", str(paths[0])), ("unchanged", str(paths[1]))])
            paths[0].write_bytes(b"SIMULATED other bytes")
            with self.assertRaises(mod.OutputExistsError):
                mod.write_figures(summary, str(out["figures"]), False)
            self.assertEqual(paths[0].read_bytes(), b"SIMULATED other bytes")
            self.assertEqual(mod.write_figures(summary, str(out["figures"]), True), [("replaced", str(paths[0])), ("unchanged", str(paths[1]))])
            self.assertEqual(paths[0].read_bytes(), first_bytes[0])

    def test_run_without_a_stage5_report_file(self):
        """`main` with a `--stage5-report` path that does not exist (the program allows a missing file): exit code 0, the printed line says that the source was not read, and the saved JSON holds no entry for the report among its inputs."""
        sim, _, _ = baseline()
        with tempfile.TemporaryDirectory() as tmp:
            snapshots, _ = write_sim_inputs(tmp, sim)
            argv, out = main_arguments(tmp, snapshots, str(Path(tmp) / "SIMULATED_missing_report.md"))
            code, printed = run_main(argv + ["--no-figures"], clock_year=2001)
            self.assertEqual(code, 0)
            self.assertIn("DICTIONARY_ROWS source_was_read=False features_copied=0 features_without_a_row=14 entries_copied=0 entries_without_a_row=6 rows_dropped=0", printed)
            saved = json.loads(out["json"].read_text(encoding="utf-8"))
            self.assertNotIn(mod.STAGE5_REPORT_NAME, saved["inputs"])
            self.assertEqual(len(saved["inputs"]), 12)
            self.assertIs(saved["dictionaries_copied_from_the_stage5_report"]["source_was_read"], False)


    def test_one_output_with_other_content_refuses_the_whole_run_and_changes_no_file(self):
        """All four outputs are written by a first run with a temporary figures folder (exit code 0). Then, one at a time, ONE output is replaced by other content (the JSON by other valid JSON, figure 1 and figure 2 by other bytes) and `main` is run without `--overwrite`: exit code 2; the only printed line is `REFUSED nothing_written outputs_existing_with_other_content=1 <file name>`; every one of the four files holds the same bytes as before the run (the replaced one its other content), and no file was added. With two outputs replaced at once (the report and figure 2) the line counts 2 and names both in the order JSON, report, figure 1, figure 2. With `--overwrite` the same run returns 0, replaces exactly those two, and all four files hold the bytes of the first run again."""
        sim, _, _ = baseline()
        with tempfile.TemporaryDirectory() as tmp:
            snapshots, stage5_report = write_sim_inputs(tmp, sim)
            argv, out = main_arguments(tmp, snapshots, stage5_report)
            code, printed = run_main(argv, clock_year=2001)
            self.assertEqual(code, 0)
            self.assertEqual(printed.count("WROTE_"), 4)
            paths = {"json": out["json"], "report": out["report"], "figure 1": out["figures"] / mod.FIGURE_1_NAME, "figure 2": out["figures"] / mod.FIGURE_2_NAME}
            first_run = {key: path.read_bytes() for key, path in paths.items()}
            listing = sorted(str(p) for p in Path(tmp).rglob("*"))
            other = {"json": b'{"simulated_note": "SIMULATED other content of the JSON"}\n', "report": "SIMULATED other content of the report\n".encode("utf-8"), "figure 1": b"SIMULATED other bytes of figure 1", "figure 2": PNG_SIGNATURE + b"SIMULATED other bytes of figure 2"}
            for key in ("json", "figure 1", "figure 2"):
                paths[key].write_bytes(other[key])
                before = {k: p.read_bytes() for k, p in paths.items()}
                self.assertEqual(before, {**first_run, key: other[key]})
                code, printed = run_main(argv, clock_year=2002)
                self.assertEqual(code, 2, key)
                self.assertEqual(printed, "REFUSED nothing_written outputs_existing_with_other_content=1 %s\n" % paths[key].name, key)
                self.assertEqual({k: p.read_bytes() for k, p in paths.items()}, before, key)
                self.assertEqual(sorted(str(p) for p in Path(tmp).rglob("*")), listing, key)
                paths[key].write_bytes(first_run[key])
            for key in ("report", "figure 2"):
                paths[key].write_bytes(other[key])
            before = {k: p.read_bytes() for k, p in paths.items()}
            code, printed = run_main(argv, clock_year=2003)
            self.assertEqual(code, 2)
            self.assertEqual(printed, "REFUSED nothing_written outputs_existing_with_other_content=2 %s,%s\n" % (mod.OUT_REPORT_NAME, mod.FIGURE_2_NAME))
            self.assertNotIn(tmp, printed)
            self.assertEqual({k: p.read_bytes() for k, p in paths.items()}, before)
            self.assertEqual(sorted(str(p) for p in Path(tmp).rglob("*")), listing)
            code, printed = run_main(argv + ["--overwrite"], clock_year=2004)
            self.assertEqual(code, 0)
            self.assertNotIn("REFUSED", printed)
            self.assertIn("WROTE_JSON unchanged %s" % mod.OUT_JSON_NAME, printed)
            self.assertIn("WROTE_REPORT replaced %s" % mod.OUT_REPORT_NAME, printed)
            self.assertIn("WROTE_FIGURE unchanged %s" % mod.FIGURE_1_NAME, printed)
            self.assertIn("WROTE_FIGURE replaced %s" % mod.FIGURE_2_NAME, printed)
            self.assertEqual({k: p.read_bytes() for k, p in paths.items()}, first_run)
            self.assertEqual(sorted(str(p) for p in Path(tmp).rglob("*")), listing)

    def test_refusal_comes_before_the_first_write_in_a_fresh_output_folder(self):
        """A fresh temporary output folder in which only figure 2 exists, with other bytes; the JSON, the report and figure 1 do not exist. `main` without `--overwrite` must refuse before it writes anything: exit code 2, the one `REFUSED nothing_written` line that names figure 2, and afterwards still no JSON, no report, no figure 1 and not even the folder of the JSON. Planted defect, as a check that this test can tell: with `outputs_that_would_be_refused` replaced by a stand-in that refuses nothing, `main` writes the JSON, the report and figure 1 and only then meets the `OutputExistsError` of the guarded write of figure 2; that is the behaviour this test would catch. With `--overwrite` on a second fresh folder the run returns 0, writes the three missing outputs and replaces figure 2."""
        sim, _, _ = baseline()
        with tempfile.TemporaryDirectory() as tmp:
            snapshots, stage5_report = write_sim_inputs(tmp, sim)
            argv, out = main_arguments(tmp, snapshots, stage5_report)
            figure_1, figure_2 = out["figures"] / mod.FIGURE_1_NAME, out["figures"] / mod.FIGURE_2_NAME
            out["figures"].mkdir(parents=True)
            figure_2.write_bytes(b"SIMULATED other bytes of figure 2")
            listing = sorted(str(p) for p in Path(tmp).rglob("*"))
            code, printed = run_main(argv, clock_year=2001)
            self.assertEqual(code, 2)
            self.assertEqual(printed, "REFUSED nothing_written outputs_existing_with_other_content=1 %s\n" % mod.FIGURE_2_NAME)
            self.assertEqual(sorted(str(p) for p in Path(tmp).rglob("*")), listing)
            self.assertFalse(out["json"].exists())
            self.assertFalse(out["json"].parent.exists())
            self.assertFalse(out["report"].exists())
            self.assertFalse(figure_1.exists())
            self.assertEqual(figure_2.read_bytes(), b"SIMULATED other bytes of figure 2")
            with mock.patch.object(mod, "outputs_that_would_be_refused", lambda planned, overwrite: []):
                with self.assertRaises(mod.OutputExistsError):
                    run_main(argv, clock_year=2001)
            self.assertTrue(out["json"].exists() and out["report"].exists() and figure_1.exists())
            self.assertEqual(figure_2.read_bytes(), b"SIMULATED other bytes of figure 2")
        with tempfile.TemporaryDirectory() as tmp:
            snapshots, stage5_report = write_sim_inputs(tmp, sim)
            argv, out = main_arguments(tmp, snapshots, stage5_report)
            figure_1, figure_2 = out["figures"] / mod.FIGURE_1_NAME, out["figures"] / mod.FIGURE_2_NAME
            out["figures"].mkdir(parents=True)
            figure_2.write_bytes(b"SIMULATED other bytes of figure 2")
            code, printed = run_main(argv + ["--overwrite"], clock_year=2001)
            self.assertEqual(code, 0)
            self.assertIn("WROTE_JSON written %s" % mod.OUT_JSON_NAME, printed)
            self.assertIn("WROTE_REPORT written %s" % mod.OUT_REPORT_NAME, printed)
            self.assertIn("WROTE_FIGURE written %s" % mod.FIGURE_1_NAME, printed)
            self.assertIn("WROTE_FIGURE replaced %s" % mod.FIGURE_2_NAME, printed)
            self.assertEqual(figure_2.read_bytes()[:8], PNG_SIGNATURE)
            self.assertEqual(figure_1.read_bytes()[:8], PNG_SIGNATURE)

    def test_no_figures_plans_no_figure_and_leaves_the_figures_folder_alone(self):
        """With `--no-figures` no figure is among the planned outputs: a file with other bytes under the name of figure 2 in the given figures folder does not refuse the run (exit code 0, the JSON and the report are written, no `WROTE_FIGURE` line), that file keeps its bytes, figure 1 is not written, and the run does not render a figure at all (`render_figures` is replaced by a stand-in that fails the test when called)."""
        sim, _, _ = baseline()
        with tempfile.TemporaryDirectory() as tmp:
            snapshots, stage5_report = write_sim_inputs(tmp, sim)
            argv, out = main_arguments(tmp, snapshots, stage5_report)
            out["figures"].mkdir(parents=True)
            (out["figures"] / mod.FIGURE_2_NAME).write_bytes(b"SIMULATED other bytes of figure 2")

            def must_not_render(summary):
                raise AssertionError("render_figures was called although --no-figures was given")

            with mock.patch.object(mod, "render_figures", must_not_render):
                code, printed = run_main(argv + ["--no-figures"], clock_year=2001)
            self.assertEqual(code, 0)
            self.assertIn("WROTE_JSON written %s" % mod.OUT_JSON_NAME, printed)
            self.assertIn("WROTE_REPORT written %s" % mod.OUT_REPORT_NAME, printed)
            self.assertNotIn("WROTE_FIGURE", printed)
            self.assertNotIn("REFUSED", printed)
            self.assertEqual(sorted(p.name for p in out["figures"].iterdir()), [mod.FIGURE_2_NAME])
            self.assertEqual((out["figures"] / mod.FIGURE_2_NAME).read_bytes(), b"SIMULATED other bytes of figure 2")

    def test_compare_with_writeup_reports_which_offered_paragraphs_stand_unchanged(self):
        """`--compare-with-writeup FILE` on SIMULATED write-up files in the temporary directory. The fixture's summary offers 11 paragraphs (1 for "The test", 6 for "Results", 4 for "How sure are you?"; counted in `test_offered_paragraphs_of_the_fixture`). A file that holds all 11 between other SIMULATED text: `offered=11 standing_unchanged=11 not_standing=none`. The same file with one character of the second "Results" paragraph changed: `standing_unchanged=10 not_standing=results:2`. A file with the first paragraph of "The test" and the third of "How sure are you?" removed: `standing_unchanged=9 not_standing=the_test:1,how_sure:3`. A file with none of them: all 11 named. Each run returns 0, prints that one line and writes nothing: no JSON, no report, no figures folder, and the write-up file keeps its bytes."""
        sim, _, summary = baseline()
        offered = mod.build_writeup_text(summary)
        ordered = [(key, i + 1, paragraph) for key in ("the_test", "results", "how_sure") for i, paragraph in enumerate(offered[key])]
        self.assertEqual(len(ordered), 11)

        def writeup(skip=(), change=()):
            parts = ["# SIMULATED write-up (made up by the unit test)", "", "SIMULATED paragraph of the student before the offered text."]
            for key, number, paragraph in ordered:
                if (key, number) in skip:
                    continue
                parts.extend(["", paragraph.replace("score", "scoer", 1) if (key, number) in change else paragraph])
            return "\n".join(parts + ["", "SIMULATED closing paragraph.", ""])

        self.assertIn("score", offered["results"][1])
        cases = (
            (writeup(), "WRITEUP_PARAGRAPHS offered=11 standing_unchanged=11 not_standing=none\n"),
            (writeup(change={("results", 2)}), "WRITEUP_PARAGRAPHS offered=11 standing_unchanged=10 not_standing=results:2\n"),
            (writeup(skip={("the_test", 1), ("how_sure", 3)}), "WRITEUP_PARAGRAPHS offered=11 standing_unchanged=9 not_standing=the_test:1,how_sure:3\n"),
            ("SIMULATED write-up without any offered paragraph.\n", "WRITEUP_PARAGRAPHS offered=11 standing_unchanged=0 not_standing=the_test:1,results:1,results:2,results:3,results:4,results:5,results:6,how_sure:1,how_sure:2,how_sure:3,how_sure:4\n"),
        )
        with tempfile.TemporaryDirectory() as tmp:
            snapshots, stage5_report = write_sim_inputs(tmp, sim)
            argv, out = main_arguments(tmp, snapshots, stage5_report)
            file = Path(tmp) / "SIMULATED Write-up Text.md"
            for text, expected_line in cases:
                file.write_text(text, encoding="utf-8")
                listing = sorted(str(p) for p in Path(tmp).rglob("*"))
                code, printed = run_main(argv + ["--compare-with-writeup", str(file)])
                self.assertEqual(code, 0)
                self.assertEqual(printed, expected_line)
                self.assertEqual(sorted(str(p) for p in Path(tmp).rglob("*")), listing)
                self.assertEqual(file.read_text(encoding="utf-8"), text)
            self.assertFalse(out["json"].exists())
            self.assertFalse(out["report"].exists())
            self.assertFalse(out["figures"].exists())

    def test_saved_json_and_writeup_file_are_read_through_read_bounded(self):
        """The files that `main` reads besides its inputs go through `read_bounded`, the reader with the size cap: the saved JSON in a second plain run and in `--check`, and the file of `--compare-with-writeup`. `read_bounded` is wrapped so that the paths it is called with are recorded and its results are passed on unchanged: in each of the three runs it is called exactly once with the path of that file, and 14 times in all (the 13 input files, which are the 12 files of the snapshots folder and the made-up Stage 5 report, and that file). `Path.read_text` is wrapped as well and is not called at all in these runs. What this test does not look at: the comparison of a planned output with the bytes on disk (`same_bytes_on_disk`, tested in `test_same_bytes_on_disk`)."""
        sim, _, _ = baseline()
        with tempfile.TemporaryDirectory() as tmp:
            snapshots, stage5_report = write_sim_inputs(tmp, sim)
            argv, out = main_arguments(tmp, snapshots, stage5_report)
            self.assertEqual(run_main(argv + ["--no-figures"], clock_year=2001)[0], 0)
            writeup = Path(tmp) / "SIMULATED Write-up Text.md"
            writeup.write_text("SIMULATED write-up text\n", encoding="utf-8")
            bounded, direct_text = [], []
            real_read_bounded, real_read_text = mod.read_bounded, Path.read_text

            def recording_read_bounded(path, *args, **kwargs):
                bounded.append(str(path))
                return real_read_bounded(path, *args, **kwargs)

            def recording_read_text(self_path, *args, **kwargs):
                direct_text.append(str(self_path))
                return real_read_text(self_path, *args, **kwargs)

            for extra, must_read in ((["--no-figures"], out["json"]), (["--check"], out["json"]), (["--compare-with-writeup", str(writeup)], writeup)):
                del bounded[:], direct_text[:]
                with mock.patch.object(mod, "read_bounded", recording_read_bounded), mock.patch.object(Path, "read_text", recording_read_text):
                    code, _ = run_main(argv + extra, clock_year=2002)
                self.assertEqual(code, 0, str(extra))
                self.assertEqual(bounded.count(str(must_read)), 1, str(extra))
                self.assertEqual(direct_text, [], str(extra))
                # The 13 input files of the run (12 files of the snapshots folder and the made-up Stage 5 report) and the one file named above.
                self.assertEqual(len(bounded), 14, str(extra))

    def test_existing_json_that_is_not_json_is_refused_or_replaced_like_any_other_content(self):
        """Failed against the program version with the sha256 beginning ec9846e4 and passes since the program's correction of 2026-12-21 (sha256 beginning b697dbb1); it showed a defect of `main` in the earlier version.

        Input: SIMULATED input files and, at the path of `--out-json`, an existing file that is not the program's JSON: (a) the text "SIMULATED text that is not JSON", (b) the valid JSON list ["SIMULATED list"]. The report does not exist; `--no-figures` is given.

        Expected, from the docstring of `main` ("when any of them exists with other content and `--overwrite` is not given, nothing is written and the exit code is 2") and from the help text of `--overwrite` ("replace an existing output that has other content") and of `--check` ("recompute and compare with the saved JSON; write nothing"): a plain run returns 2 with the `REFUSED nothing_written` line that names the JSON; `--check` returns 1 and prints `CHECK recomputed_equals_saved False`; a run with `--overwrite` returns 0 and replaces the file.

        Obtained on 2026-12-21 with the earlier version of the program (sha256 beginning ec9846e4; the corrected version of the same day, sha256 beginning b697dbb1, gives what is expected): in all three modes `main` raises, `json.JSONDecodeError` for (a) and `TypeError` ("pop expected at most 1 argument, got 2") for (b), so a file of other content at that path can be neither refused with the documented exit code nor replaced with `--overwrite`. Cause in that earlier version: `main` parses the existing file with `json.loads(read_bounded(...))` and calls `saved.pop("generated_at_utc", None)` on the result without a guard, in the `--check` branch and before the refusal is computed (the two places that begin `saved = json.loads(read_bounded(`). Nothing is written in any of the cases, which this test asserts too."""
        sim, _, _ = baseline()
        outcomes = {}
        for label, content in (("text that is not JSON", "SIMULATED text that is not JSON\n"), ("JSON list", '["SIMULATED list"]\n')):
            for mode, extra in (("plain", []), ("check", ["--check"]), ("overwrite", ["--overwrite"])):
                with tempfile.TemporaryDirectory() as tmp:
                    snapshots, stage5_report = write_sim_inputs(tmp, sim)
                    argv, out = main_arguments(tmp, snapshots, stage5_report)
                    out["json"].parent.mkdir(parents=True)
                    out["json"].write_text(content, encoding="utf-8")
                    try:
                        code, printed = run_main(argv + ["--no-figures"] + extra, clock_year=2001)
                        outcome = (code, printed.split("\n")[0])
                    except Exception as error:
                        outcome = ("raised", type(error).__name__)
                    if mode != "overwrite" or outcome[0] == "raised":
                        self.assertEqual(out["json"].read_text(encoding="utf-8"), content, "%s, %s" % (label, mode))
                        self.assertFalse(out["report"].exists(), "%s, %s" % (label, mode))
                    outcomes[(label, mode)] = outcome
        refused = "REFUSED nothing_written outputs_existing_with_other_content=1 %s" % mod.OUT_JSON_NAME
        expected = {}
        for label in ("text that is not JSON", "JSON list"):
            expected[(label, "plain")] = (2, refused)
            expected[(label, "check")] = (1, "CHECK recomputed_equals_saved False")
            expected[(label, "overwrite")] = (0, "WROTE_JSON replaced %s" % mod.OUT_JSON_NAME)
        self.assertEqual(outcomes, expected)

    def test_render_figures_returns_two_png_images_and_writes_nothing(self):
        """`render_figures` on the SIMULATED summary, called inside an empty temporary working directory. It returns two pairs (file name, bytes) under the two figure names, in that order; each image starts with the 8 bytes of the PNG signature and is 1520 pixels wide (the docstring's 7.6 inches at the 200 dots per inch of the program), 780 and 1040 pixels high; the bytes hold no "Software" text chunk. Nothing is written: every `savefig` call got an in-memory buffer as its target (the calls are recorded through a wrapper), `Path.write_bytes` and `Path.write_text` were not called, and the working directory is still empty. The summary is not changed, and a second call gives the same bytes (which is what lets a second run of `main` report "unchanged"). The texts of the two figures, collected from the figure objects at the moment they are saved: no text holds the word "failure"; the two panels of figure 2 say "below the reference in 5 of 11 months (45%)" and "below the reference in 6 of 12 months (50%)", the fixture's hand count; the title of figure 1 names the 46 companies and the counted months 2019-01 to 2019-11."""
        _, _, summary = baseline()
        before = copy.deepcopy(summary)
        targets, texts, written = [], [], []
        real_savefig = matplotlib.figure.Figure.savefig

        def recording_savefig(figure, target, *args, **kwargs):
            targets.append(target)
            texts.append([item.get_text() for item in figure.findobj(matplotlib.text.Text)])
            return real_savefig(figure, target, *args, **kwargs)

        def recording_write(self_path, *args, **kwargs):
            written.append(str(self_path))

        with tempfile.TemporaryDirectory() as tmp:
            with contextlib.chdir(tmp), mock.patch.object(matplotlib.figure.Figure, "savefig", recording_savefig), mock.patch.object(Path, "write_bytes", recording_write), mock.patch.object(Path, "write_text", recording_write):
                rendered = mod.render_figures(summary)
            self.assertEqual(list(Path(tmp).iterdir()), [])
        self.assertEqual(written, [])
        self.assertEqual(len(targets), 2)
        self.assertTrue(all(isinstance(target, io.BytesIO) for target in targets))
        self.assertEqual(summary, before)
        self.assertIsInstance(rendered, list)
        self.assertEqual([name for name, _ in rendered], [mod.FIGURE_1_NAME, mod.FIGURE_2_NAME])
        self.assertEqual([name for name, _ in rendered], ["figure_1_gain_over_reference_on_new_companies_after_2018.png", "figure_2_monthly_gain_of_the_8_fixed_measures.png"])
        for (name, data), height in zip(rendered, (780, 1040)):
            self.assertIsInstance(data, bytes, name)
            self.assertEqual(data[:8], PNG_SIGNATURE, name)
            self.assertEqual(data[12:16], b"IHDR", name)
            self.assertEqual(struct.unpack(">II", data[16:24]), (1520, height), name)
            self.assertNotIn(b"Software", data, name)
            self.assertGreater(len(data), 5000, name)
        self.assertEqual(mod.render_figures(copy.deepcopy(summary)), rendered)
        all_texts = [text for figure_texts in texts for text in figure_texts]
        self.assertGreater(len(all_texts), 20)
        self.assertEqual([text for text in all_texts if "fail" in text.lower()], [])
        self.assertEqual(len([text for text in texts[1] if "below the reference in 5 of 11 months (45%)" in text]), 1)
        self.assertEqual(len([text for text in texts[1] if "below the reference in 6 of 12 months (50%)" in text]), 1)
        self.assertEqual(len([text for text in texts[0] if "New companies (46), predictions made 2019-01 to 2019-11 for the following month" in text]), 1)

    def test_write_figures_into_a_new_folder(self):
        """`write_figures` on the SIMULATED summary with a folder that does not exist yet inside the temporary directory: it makes the folder, returns [("written", path of figure 1), ("written", path of figure 2)] with the paths as text, and each file holds exactly the bytes that `render_figures` returns for the same summary. The states "unchanged" and "replaced" and the refusal are tested in `test_figures_are_written_once_and_then_unchanged`."""
        _, _, summary = baseline()
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "SIMULATED new" / "figures"
            result = mod.write_figures(summary, folder, False)
            self.assertEqual(result, [("written", str(folder / mod.FIGURE_1_NAME)), ("written", str(folder / mod.FIGURE_2_NAME))])
            self.assertEqual(sorted(p.name for p in folder.iterdir()), sorted([mod.FIGURE_1_NAME, mod.FIGURE_2_NAME]))
            self.assertEqual([(name, (folder / name).read_bytes()) for name in (mod.FIGURE_1_NAME, mod.FIGURE_2_NAME)], mod.render_figures(summary))


# ----------------------------------------------------------------------------------------------------------------------
# F. Texts of the report and of the offered write-up paragraphs that depend on numbers
# ----------------------------------------------------------------------------------------------------------------------

class TextsThatDependOnNumbersTests(unittest.TestCase):
    """The pure render functions on deep copies of the summary of the SIMULATED fixture, each with one planted condition: a sentence that states a condition must be present exactly when the numbers carry it. Every planted number is SIMULATED. No test changes the fixture's own summary (`planted_summary` hands out a deep copy; `test_planting_leaves_the_summary_of_the_fixture_unchanged` checks it)."""

    def test_planting_leaves_the_summary_of_the_fixture_unchanged(self):
        """The helpers that plant a condition work on a deep copy: after planting into a copy with each of them, the summary of the fixture equals a deep copy taken before, and the render functions leave their input unchanged."""
        _, _, summary = baseline()
        before = copy.deepcopy(summary)
        planted = planted_summary()
        plant_months_below(months_row_of(planted, PRIMARY), 60, 0)
        plant_recurrent_model(planted)
        board_entry_of(planted, PRIMARY, FIXED8)["coverage_m95"] = 0.5
        primary_cell_of(planted, PRIMARY)["n_eff_kish"] = 99.0
        primary_evidence_rows_of(planted)[PRIMARY]["verdict"] = "Gain shown"
        self.assertEqual(summary, before)
        self.assertNotEqual(planted, before)
        frozen = copy.deepcopy(planted)
        for render in (mod._render_short_answers, mod._render_guesses, mod._render_limits, mod._render_checks, mod._render_writeup, mod.build_writeup_text, mod.render_report):
            render(planted)
            self.assertEqual(planted, frozen, render.__name__)

    def test_answer_1_and_the_first_guess_follow_the_verdicts_of_the_primary_result(self):
        """SIMULATED verdicts planted into the two comparisons of the 8-fixed-measures entry on the primary slot. Answer 1 of section 0 says that the test shows a gain exactly when one of the two verdicts is "Gain shown"; that there is only a signal that does not survive the control for multiple comparisons exactly when none is "Gain shown" and one is the exploratory signal; and "The test does not show it" in every other case; it lists the two verdicts. The first paragraph of "How sure are you?" says that the locked test supports the guess in at least one setting exactly when one verdict is "Gain shown", and that it does not confirm it otherwise. The closing sentence "On the primary result this test shows neither." stands exactly when both verdicts are "Cannot tell"."""
        shown = "The test shows a gain on the primary result in at least one of its two comparisons"
        signal = "The test gives only a signal that does not survive the control for multiple comparisons"
        nothing = "The test does not show it"
        supports = "On the primary result the locked test supports it in at least one setting:"
        not_confirmed = "The locked test does not confirm it:"
        neither = "On the primary result this test shows neither."
        exploratory = "Exploratory signal (unadjusted)"
        cases = (
            (("Cannot tell", "Cannot tell"), nothing, not_confirmed, True),
            (("Gain shown", "Cannot tell"), shown, supports, False),
            (("Cannot tell", "Gain shown"), shown, supports, False),
            (("Gain shown", exploratory), shown, supports, False),
            ((exploratory, "Cannot tell"), signal, not_confirmed, False),
            (("No gain worth collecting", exploratory), signal, not_confirmed, False),
            (("No gain worth collecting", "Cannot tell"), nothing, not_confirmed, False),
            (("No gain worth collecting", "No gain worth collecting"), nothing, not_confirmed, False),
        )
        for verdicts, lead, first_guess, shows_neither in cases:
            summary = planted_summary()
            rows = primary_evidence_rows_of(summary)
            rows[PRIMARY]["verdict"], rows[COMPANION]["verdict"] = verdicts
            answers = lines_text(mod._render_short_answers(summary))
            for candidate in (shown, signal, nothing):
                self.assertEqual(candidate in answers, candidate == lead, "%s: %s" % (verdicts, candidate))
            self.assertIn("%s (verdicts of the two comparisons on the primary result: %s)." % (lead, "; ".join(sorted(set(verdicts)))), answers)
            text, _ = writeup_text_of(summary)
            for candidate in (supports, not_confirmed):
                self.assertEqual(candidate in text, candidate == first_guess, "%s: %s" % (verdicts, candidate))
            self.assertEqual(neither in text, shows_neither, str(verdicts))

    def test_a_gain_shown_on_the_primary_slot_through_the_whole_summary(self):
        """The same condition built from SIMULATED input files instead of a planted verdict: a planted gain of 0.20 of the 8-fixed-measures entry on the primary slot under the primary spread model with small standard errors (t = 40 on the time blocks) gives the verdict "Gain shown" there through `build_summary`. Answer 1 then says that the test shows a gain, the first-guess paragraph that the locked test supports the guess in at least one setting, and the caption of figure 1 no longer says that both intervals of that network include zero (the first lies above zero); section 12 of the report holds the same paragraphs as `build_writeup_text`."""
        plant = dict(SIM_PLANT)
        plant[("S2_OPEN_Q4_18", FIXED8, "h1", PRIMARY)] = {"gain": 0.20, "se_company": 0.004, "se_time_block": 0.005, "wins": 5}
        _, summary = summary_of(build_sim_inputs(plant))
        rows = primary_evidence_rows_of(summary)
        self.assertEqual((rows[PRIMARY]["verdict"], rows[COMPANION]["verdict"]), ("Gain shown", "Cannot tell"))
        self.assertGreater(board_entry_of(summary, PRIMARY, FIXED8)["inference"]["ci95_low"], 0.0)
        answers = lines_text(mod._render_short_answers(summary))
        self.assertIn("The test shows a gain on the primary result in at least one of its two comparisons (verdicts of the two comparisons on the primary result: Cannot tell; Gain shown).", answers)
        self.assertNotIn("The test does not show it", answers)
        text, offered = writeup_text_of(summary)
        self.assertIn("On the primary result the locked test supports it in at least one setting:", text)
        self.assertNotIn("The locked test does not confirm it:", text)
        self.assertNotIn("and both of its intervals include zero", text)
        self.assertIn("my network with my 8 fixed measures (circle) lies at +0.200 in setting 1", text)
        report = mod.render_report(summary)
        for key in ("the_test", "results", "how_sure"):
            for paragraph in offered[key]:
                self.assertIn("\n" + paragraph + "\n", report)

    def test_answer_2_says_how_many_comparisons_survive_benjamini_hochberg(self):
        """SIMULATED numbers of comparisons that survive Benjamini-Hochberg, planted into the multiplicity record: 0 gives "None survives the control for multiple comparisons", 1 gives "1 survives ...", 2 (the fixture's own number) and 17 give "2 survive ..." and "17 survive ...". Exactly one such statement stands in answer 2, and section 5.1 gives the same number as "comparisons surviving: N (Benjamini-Hochberg)"."""
        for n_surviving, statement in ((0, "None survives"), (1, "1 survives"), (2, "2 survive"), (17, "17 survive")):
            summary = planted_summary()
            if n_surviving == 2:
                self.assertEqual(summary["student_measure_evidence"]["multiplicity"]["bh_largest_rank"], 2)
            summary["student_measure_evidence"]["multiplicity"]["bh_largest_rank"] = n_surviving
            answers = lines_text(mod._render_short_answers(summary))
            self.assertEqual(re.findall(r"(\S+ survives?) the control for multiple comparisons \(Benjamini-Hochberg at 5%\)", answers), [statement], str(n_surviving))
            self.assertIn("comparisons surviving: %d (Benjamini-Hochberg), 2 (Benjamini-Yekutieli)." % n_surviving, lines_text(mod._render_guesses(summary)))

    def test_family_of_another_size_is_not_described_as_the_complete_product(self):
        """The fixture's family holds 2 x 2 x 6 x 2 = 48 comparisons, and answer 2 and section 5.1 write the product as "= 48 comparisons". With 4 rows taken out of a copy (44 comparisons) both texts give 44 and say what the complete family would hold, and no text writes the product as equal to the number of comparisons. The sentence of "How sure are you?" that counts the comparisons by verdict is written only when every verdict of the family is one of the five that it counts: the fixture holds a sixth ("No gain worth collecting (worse than the reference, unadjusted)", 1 comparison), so the sentence is absent there, and its five counts would add up to 47 of 48. With that comparison counted under "No gain worth collecting" the sentence stands, with the description of the product for 48 comparisons and without it for 44; in both cases the five counts in it add up to the number of comparisons."""
        product = "2 sets of measures x 2 views x 6 evaluation sets x 2 questions = 48 comparisons"
        other = "44 comparisons; the complete family of 2 sets of measures x 2 views x 6 evaluation sets x 2 questions would hold 48"
        summary = planted_summary()
        for text in (lines_text(mod._render_short_answers(summary)), lines_text(mod._render_guesses(summary))):
            self.assertIn(product, text)
            self.assertNotIn("would hold 48", text)
        self.assertNotIn("comparisons that test my fixed measures", writeup_text_of(summary)[0])
        worse = "No gain worth collecting (worse than the reference, unadjusted)"
        counts = summary["student_measure_evidence"]["verdict_counts"]
        self.assertEqual(sum(v for k, v in counts.items() if k != worse), 47)
        counts["No gain worth collecting"] += counts.pop(worse)
        text, _ = writeup_text_of(summary)
        self.assertIn("Of the 48 comparisons that test my fixed measures (2 sets of measures; predictions for the same month and for the following month; 6 evaluation sets; 2 settings), 1 show a gain after the control for multiple comparisons; 38 cannot tell, 1 show a signal only before that control, 2 show no gain worth collecting, and in 6 the fitted model predicted a constant, so nothing was tested.", text)
        self.assertEqual(1 + 38 + 1 + 2 + 6, 48)
        evidence = summary["student_measure_evidence"]
        removed = [row for row in evidence["rows"] if row["verdict"] == "Cannot tell"][:4]
        evidence["rows"] = [row for row in evidence["rows"] if not any(row is gone for gone in removed)]
        evidence["n_rows"] = 44
        counts["Cannot tell"] -= 4
        for text in (lines_text(mod._render_short_answers(summary)), lines_text(mod._render_guesses(summary))):
            self.assertIn(other, text)
            self.assertNotIn("= 48 comparisons", text)
            self.assertNotIn("= 44 comparisons", text)
        text, _ = writeup_text_of(summary)
        self.assertIn("Of the 44 comparisons that test my fixed measures, 1 show a gain after the control for multiple comparisons; 34 cannot tell, 1 show a signal only before that control, 2 show no gain worth collecting, and in 6 the fitted model predicted a constant, so nothing was tested.", text)
        self.assertNotIn("6 evaluation sets; 2 settings)", text)

    def test_sentences_on_past_prices_follow_the_interval_of_the_highest_scoring_entry(self):
        """On the fixture the highest-scoring entry of the primary slot is the student's network with selected inputs that include past prices, with a 95% interval of +0.0491 to +0.1569. Answer 3 is then headed "Past prices did show a gain on the same rows."; answer 7 and the model paragraph of the write-up say that the network itself can learn; the caption of figure 1 says that the models that may use past prices lie to the right of zero and that their intervals do not reach it. With a SIMULATED lower end of -0.01, and with one of exactly 0, none of the four statements stands and answer 3 carries its neutral heading. When the highest-scoring entry is not one with past prices, answer 3 carries the neutral heading although the interval lies above zero. When only the interval under the companion spread model reaches zero, the caption drops its statement (it speaks of both panels) and the three statements about the primary spread model stay."""
        title_shown = "3. **Past prices did show a gain on the same rows.**"
        title_neutral = "3. **The highest-scoring entry on the same rows, and the student's network with inputs that a selector chose.**"
        learn_answer = "The network itself can learn: with other inputs it showed a gain (point 3)."
        learn_writeup = "The network itself can learn: with past prices among its inputs it scored above the reference, and its 95% interval lies above zero"
        caption = "models that may use past prices (triangles) lie to the right of zero, and their intervals do not reach it;"

        def texts(summary):
            return lines_text(mod._render_short_answers(summary)), writeup_text_of(summary)[0]

        summary = planted_summary()
        self.assertEqual(primary_board_of(summary, PRIMARY)["entries"][0]["entry_key"], PAST_PRICE_A)
        answers, writeup = texts(summary)
        self.assertIn(title_shown, answers)
        self.assertNotIn(title_neutral, answers)
        self.assertIn(learn_answer, answers)
        self.assertIn(learn_writeup + " (+0.0491 to +0.1569; not adjusted for the number of models compared).", writeup)
        self.assertIn("the 1 " + caption, writeup)
        for low in (-0.01, 0.0):
            summary = planted_summary()
            board_entry_of(summary, PRIMARY, PAST_PRICE_A)["inference"]["ci95_low"] = low
            answers, writeup = texts(summary)
            self.assertNotIn(title_shown, answers, str(low))
            self.assertIn(title_neutral, answers, str(low))
            self.assertNotIn(learn_answer, answers, str(low))
            self.assertNotIn("The network itself can learn", writeup, str(low))
            self.assertNotIn(caption, writeup, str(low))
        summary = planted_summary()
        board_entry_of(summary, PRIMARY, PAST_PRICE_A)["candidates_include_past_price_inputs"] = False
        answers, writeup = texts(summary)
        self.assertNotIn(title_shown, answers)
        self.assertIn(title_neutral, answers)
        self.assertNotIn(caption, writeup)
        summary = planted_summary()
        board_entry_of(summary, COMPANION, PAST_PRICE_A)["inference"]["ci95_low"] = -0.002
        answers, writeup = texts(summary)
        self.assertIn(title_shown, answers)
        self.assertIn(learn_answer, answers)
        self.assertIn(learn_writeup, writeup)
        self.assertNotIn(caption, writeup)

    def test_caption_of_figure_1_says_that_both_intervals_include_zero_only_when_they_do(self):
        """The caption of figure 1 in the offered text ends ", and both of its intervals include zero" on the fixture, where the two 95% intervals of the network with the 8 fixed measures are -0.0539 to +0.0539 and -0.0519 to +0.0559. With a SIMULATED interval that lies above zero under the primary spread model, with one that lies below zero under the companion spread model, and with a missing lower end, the clause is absent; the two gains stay in the caption with three decimals."""
        clause = ", and both of its intervals include zero"
        text, _ = writeup_text_of(planted_summary())
        self.assertIn("my network with my 8 fixed measures (circle) lies at +0.000 in setting 1 and at +0.002 in setting 2, and both of its intervals include zero.", text)
        for head, low, high in ((PRIMARY, 0.001, 0.05), (COMPANION, -0.05, -0.001), (PRIMARY, None, 0.05), (COMPANION, 0.0, 0.05)):
            summary = planted_summary()
            inference = board_entry_of(summary, head, FIXED8)["inference"]
            inference["ci95_low"], inference["ci95_high"] = low, high
            text, _ = writeup_text_of(summary)
            self.assertNotIn(clause, text, str((head, low, high)))
            self.assertIn("my network with my 8 fixed measures (circle) lies at +0.000 in setting 1 and at +0.002 in setting 2.", text, str((head, low, high)))

    def test_two_parts_of_the_gain_are_called_a_gain_from_the_width_only_when_the_numbers_say_so(self):
        """SIMULATED parts of the gain of the student's network with past-price inputs (`w` = from the width of the range, `m` = from where the range lies), planted on the primary slot. Answer 3 and, with a SIMULATED entry of the AI's recurrent model planted beside it, the "Results" paragraph of the write-up say that the gain comes from the width and not from where the range lies exactly when the `w` part is above zero and the `m` part is not; in every other case (the `m` part above zero, the `w` part zero or below, a part missing) they give the two parts without that reading. The numbers in the sentence are the planted ones with four decimals."""
        width_answer = "its gain comes from the width of the range (`w`: %s) and not from where the range lies (`m`: %s)"
        parts_answer = "the two parts of its gain are: width of the range (`w`) %s, place of the range (`m`) %s"
        width_writeup = "the gain of the latter came from the width of the range ($w$: %s) and not from where the range lies ($m$: %s)"
        parts_writeup = "the two parts of the latter's difference are: width of the range ($w$) %s, place of the range ($m$) %s"

        def signed(value):
            return "n/a" if value is None else "%+.4f" % value

        cases = ((0.11, -0.007, True), (0.05, 0.0, True), (0.0001, -0.2, True), (-0.02, 0.03, False), (0.05, 0.03, False), (0.0, -0.01, False), (-0.01, -0.02, False), (None, -0.01, False), (0.05, None, False))
        for w_part, m_part, from_width_only in cases:
            summary = planted_summary()
            plant_recurrent_model(summary)
            entry = board_entry_of(summary, PRIMARY, PAST_PRICE_A)
            entry["gain_w_part_primary_head"], entry["gain_m_part_primary_head"] = w_part, m_part
            answers = lines_text(mod._render_short_answers(summary))
            text, _ = writeup_text_of(summary)
            numbers = (signed(w_part), signed(m_part))
            label = str((w_part, m_part))
            self.assertEqual(width_answer % numbers in answers, from_width_only, label)
            self.assertEqual(parts_answer % numbers in answers, not from_width_only, label)
            self.assertEqual("its gain comes from the width of the range" in answers, from_width_only, label)
            self.assertEqual(width_writeup % numbers in text, from_width_only, label)
            self.assertEqual(parts_writeup % numbers in text, not from_width_only, label)
            self.assertEqual("came from the width of the range" in text, from_width_only, label)
        # Without the SIMULATED recurrent model the write-up holds no sentence on the two parts at all (the fixture's roster has no such entry).
        self.assertNotIn("width of the range", writeup_text_of(planted_summary())[0])

    def test_sentences_on_the_recurrent_model_follow_the_planted_numbers(self):
        """A SIMULATED entry under the program's key of the AI's recurrent model, planted as the highest-scoring entry of the primary slot (gain +0.1200, 95% interval +0.0500 to +0.1900). "Results" then says that the models that were allowed past prices "gained in setting 1" exactly when both that model's gain and the gain of the student's network with past-price inputs are above zero; with a SIMULATED gain of -0.0100 the sentence only lists the two numbers. "How sure are you?" opens with "What I am most sure of: ... predicted ... better than my network" exactly when the one-sided confidence that the paired difference in setting 2 is below zero is at least 95% (planted: 99%, and exactly 95%); with 80% it opens with a neutral sentence. The planted numbers stand in the sentences."""
        gained = "Models that were allowed past prices as inputs gained in setting 1 on the same rows: the AI's recurrent model %s (95%% interval +0.0500 to +0.1900)"
        listed = "Models that were allowed past prices as inputs, in setting 1 on the same rows: the AI's recurrent model %s (95%% interval +0.0500 to +0.1900)"
        most_sure = "What I am most sure of: in this test the AI's recurrent model, which was allowed past prices, predicted the next month's highest and lowest price better than my network with the 8 measures I chose."
        neutral = "How my network with the 8 measures I chose compares with the AI's recurrent model, which was allowed past prices."
        for gain, both_gained in ((0.12, True), (-0.01, False), (0.0, False)):
            summary = planted_summary()
            plant_recurrent_model(summary, gain=gain)
            text, _ = writeup_text_of(summary)
            self.assertEqual(gained % ("%+.4f" % gain) in text, both_gained, str(gain))
            self.assertEqual(listed % ("%+.4f" % gain) in text, not both_gained, str(gain))
        summary = planted_summary()
        plant_recurrent_model(summary)
        board_entry_of(summary, PRIMARY, PAST_PRICE_A)["gain_over_reference"] = -0.004
        text, _ = writeup_text_of(summary)
        self.assertNotIn("gained in setting 1", text)
        self.assertIn(listed % "+0.1200", text)
        for confidence_above_zero, sure in ((0.01, True), (0.05, True), (0.2, False), (0.5, False)):
            summary = planted_summary()
            plant_recurrent_model(summary)
            for table in summary["winner_tables"]:
                if table["head"] == COMPANION and table["candidate_set"] == "all_entries_of_group":
                    for row in table["candidate_minus_highest_scoring"]:
                        if row["candidate_entry_key"] == FIXED8:
                            row["inference"]["conf_gain_above_zero"] = confidence_above_zero
            text, _ = writeup_text_of(summary)
            self.assertEqual(most_sure in text, sure, str(confidence_above_zero))
            self.assertEqual(neutral in text, not sure, str(confidence_above_zero))
            self.assertIn("one-sided confidence that the true difference is below zero: %.1f%%)" % (100.0 * (1.0 - confidence_above_zero)), text)
        text, _ = writeup_text_of(planted_summary())
        self.assertNotIn("recurrent model", text)

    def test_status_of_the_second_guess_in_answer_5_section_5_2_and_the_write_up(self):
        """SIMULATED counts of months planted into the two rows of the 8-fixed-measures entry on the primary slot (setting 1: against the reference that knows last month's range; setting 2: against the constant), each with its share, its Wilson 95% interval from statsmodels and the status that `oracle_guess_status` gives. Both "not decided" (the fixture: 5 of 11 and 6 of 12): answer 5 opens with that status, and the second-guess paragraph says that both shares are above 10% and that the test neither confirms nor refutes the guess. Both "confirmed" (0 of 60 and 0 of 60): answer 5 opens with "Confirmed by the upper bound." and the paragraph says that the test confirms the guess. Mixed, and both "holds for the counted months" (0 of 12): answer 5 names the status of each reference when they differ, and the paragraph quotes the two statuses without drawing either conclusion. The sentence that the second guess can be decided only by a result for each single measure stands exactly when one of the two statuses is "not decided". Section 5.2 shows each row's status in its last column and counts the statuses of its 48 rows."""
        undecided_sentence = "Both shares are above 10%, and each is only an upper bound on the share of failure months, so the test neither confirms nor refutes this guess"
        confirmed_sentence = "In both settings the share of months below the reference, which is an upper bound on the share of failure months, lies at or below 10% together with the upper end of its 95% interval, so the test confirms this guess."
        quoted = "What the upper bound says about this guess: in setting 1, \"%s\"; in setting 2, \"%s\"."
        only_by = "My second guess can be decided only by a result for each single measure in each month, which the saved results do not hold."
        answer_opening = "5. **Guess: failure months are outliers, 10%% of months or fewer.** %s. The student defines a failure month"
        cases = ((None, None), ((60, 0), (60, 0)), ((60, 0), None), (None, (60, 0)), ((12, 0), (12, 0)), ((12, 0), (60, 0)), ((60, 3), None))
        seen = set()
        for plant_1, plant_2 in cases:
            summary = planted_summary()
            status_1 = plant_months_below(months_row_of(summary, PRIMARY), *plant_1) if plant_1 else STATUS_UNDECIDED
            status_2 = plant_months_below(months_row_of(summary, COMPANION), *plant_2) if plant_2 else STATUS_UNDECIDED
            self.assertEqual((months_row_of(summary, PRIMARY)["guess_of_at_most_10pct_failure_months"], months_row_of(summary, COMPANION)["guess_of_at_most_10pct_failure_months"]), (status_1, status_2))
            seen.add((status_1, status_2))
            label = str((plant_1, plant_2))
            answers = lines_text(mod._render_short_answers(summary))
            status_text = status_1 if status_1 == status_2 else "%s against the reference that knows last month's range; %s against the constant" % (status_1, status_2)
            self.assertIn(answer_opening % status_text, answers, label)
            text, offered = writeup_text_of(summary)
            both_undecided = status_1 == status_2 == STATUS_UNDECIDED
            both_confirmed = status_1 == status_2 == STATUS_CONFIRMED
            self.assertEqual(undecided_sentence in text, both_undecided, label)
            self.assertEqual("neither confirms nor refutes this guess" in text, both_undecided, label)
            self.assertEqual(confirmed_sentence in text, both_confirmed, label)
            self.assertEqual("so the test confirms this guess" in text, both_confirmed, label)
            self.assertEqual(quoted % (status_1, status_2) in text, not (both_undecided or both_confirmed), label)
            self.assertEqual("What the upper bound says about this guess" in text, not (both_undecided or both_confirmed), label)
            self.assertEqual(only_by in text, STATUS_UNDECIDED in (status_1, status_2), label)
            self.assertEqual(only_by in offered["how_sure"][3], STATUS_UNDECIDED in (status_1, status_2), label)
            guesses = lines_text(mod._render_guesses(summary))
            table_rows = [line for line in guesses.split("\n") if line.startswith("| 8 fixed | 2018-12 | h1 | Q4_18 (new companies, later years) | `null_ref` (knows last month's range) |") or line.startswith("| 8 fixed | 2018-12 | h1 | Q4_18 (new companies, later years) | intercept-only (no prices) |")]
            self.assertEqual(len(table_rows), 2, label)
            self.assertTrue(table_rows[0].endswith("| %s |" % status_1), label)
            self.assertTrue(table_rows[1].endswith("| %s |" % status_2), label)
            # The fixture's 48 rows: 6 of constant predictors and 42 "not decided", the two planted rows among the 42.
            counts = {STATUS_CONSTANT: 6, STATUS_UNDECIDED: 42}
            for status in (status_1, status_2):
                if status != STATUS_UNDECIDED:
                    counts[status] = counts.get(status, 0) + 1
                    counts[STATUS_UNDECIDED] -= 1
            self.assertIn("Over the 48 rows of this table: %s." % "; ".join("%s: %d" % (k, v) for k, v in sorted(counts.items())), guesses, label)
        self.assertEqual(seen, {(STATUS_UNDECIDED, STATUS_UNDECIDED), (STATUS_CONFIRMED, STATUS_CONFIRMED), (STATUS_CONFIRMED, STATUS_UNDECIDED), (STATUS_UNDECIDED, STATUS_CONFIRMED), (STATUS_IN_SAMPLE, STATUS_IN_SAMPLE), (STATUS_IN_SAMPLE, STATUS_CONFIRMED), (STATUS_IN_SAMPLE, STATUS_UNDECIDED)})
        # The numbers of the planted rows stand in answer 5 and in the paragraph: 0 of 60 months, 0.0%, and the Wilson interval 0.0% to 6.0% (statsmodels).
        summary = planted_summary()
        plant_months_below(months_row_of(summary, PRIMARY), 60, 0)
        plant_months_below(months_row_of(summary, COMPANION), 60, 0)
        upper = "%.1f%%" % (100.0 * float(proportion_confint(0, 60, alpha=0.05, method="wilson")[1]))
        self.assertEqual(upper, "6.0%")
        self.assertIn("Those were 0 of 60 months (0.0%; 95% interval 0.0% to 6.0%) against the reference that knows last month's range, and 0 of 60 (0.0%; 0.0% to 6.0%) against the constant.", lines_text(mod._render_short_answers(summary)))
        self.assertIn("Those were 0 of 60 months (0.0%; 95% interval 0.0% to 6.0%) in setting 1 and 0 of 60 (0.0%; 95% interval 0.0% to 6.0%) in setting 2.", writeup_text_of(summary)[0])

    def test_gate_sentences_follow_the_trigger_rates(self):
        """SIMULATED shares of held-out company-months in which the abnormal-value gate fired in cross-validation. Answer 7 and the model paragraph of the write-up look at the 8-fixed-measures model one month ahead (two validation splits): answer 7 says that the fitted model treated "abnormal" as a frequent state, and the write-up that in the fitted model "abnormal" was the usual state and not an exception, exactly when the smaller of the two shares is at least 50% (planted: 50.0% and 62.0%; 80.0% and 90.0%), and not on the fixture (35.0% and 42.0%) or with 49.9% and 90.0%; the range of the two shares stands in both sentences, and the write-up's sentence says in every case that the fit chose the gate's two thresholds (wording of the program's part 6 of 2026-12-21). Section 5.2 looks at every fixed-measure model and view: "So the fitted models did not treat abnormal measure values as rare." stands exactly when every one of those shares is at least 50%; one SIMULATED share of 49% in another model removes it there and leaves the two other sentences."""
        frequent = ", so the fitted model treated \"abnormal\" as a frequent state and not as an exception."
        usual = " In the fitted model, \"abnormal\" was therefore the usual state and not an exception."
        not_rare = "So the fitted models did not treat abnormal measure values as rare. "

        def planted(rates_of_fixed8_h1, rate_of_all_others=None, one_other=None):
            summary = planted_summary()
            for row in summary["training_side_cross_validation_of_the_fixed_measure_models"]:
                for i, split in enumerate(("cs", "tb")):
                    if (row["entry_key"], row["view"]) == (FIXED8, "h1"):
                        if rates_of_fixed8_h1 is not None:
                            row["splits"][split]["mean_gate_trigger_rate"] = rates_of_fixed8_h1[i]
                    elif rate_of_all_others is not None:
                        row["splits"][split]["mean_gate_trigger_rate"] = rate_of_all_others
            if one_other is not None:
                others = [row for row in summary["training_side_cross_validation_of_the_fixed_measure_models"] if (row["entry_key"], row["view"]) == (FIXED14, "tier1")]
                self.assertEqual(len(others), 1)
                others[0]["splits"]["tb"]["mean_gate_trigger_rate"] = one_other
            return summary

        cases = (
            (planted(None), "35.0% to 42.0%", False, False),
            (planted((0.5, 0.62)), "50.0% to 62.0%", True, False),
            (planted((0.499, 0.9), rate_of_all_others=0.7), "49.9% to 90.0%", False, False),
            (planted((0.8, 0.9), rate_of_all_others=0.5), "80.0% to 90.0%", True, True),
            (planted((0.8, 0.9), rate_of_all_others=0.7, one_other=0.49), "80.0% to 90.0%", True, False),
            (planted((0.6, 0.6), rate_of_all_others=0.6), "60.0%", True, True),
        )
        for summary, shares, frequent_state, all_frequent in cases:
            answers = lines_text(mod._render_short_answers(summary))
            self.assertIn("the abnormal-value gate fired in %s of the held-out company-months" % shares, answers)
            self.assertEqual(frequent in answers, frequent_state, shares)
            text, _ = writeup_text_of(summary)
            self.assertIn("did so for %s of the held-out company-months, with the two thresholds that the fit chose." % shares, text)
            self.assertEqual(usual in text, frequent_state, shares)
            self.assertEqual("not an exception" in text, frequent_state, shares)
            self.assertEqual(not_rare in lines_text(mod._render_guesses(summary)), all_frequent, shares)

    def test_sentences_on_the_baseline_follow_the_share_of_rows_far_outside_it(self):
        """SIMULATED shares of the rows of the primary result that lie more than 3 baseline standard deviations from the baseline mean, for the two measures of the 8-fixed-measures entry that the fixture audits. A normal distribution expects 0.27%; 10 times that is 2.7%. Since the program's part 6 of 2026-12-21 answer 7 lists the shares, largest first, and draws no conclusion that the assumption "does not hold" (the measures have one value per home economy and month, so the company-months are not independent observations, and the answer says so); it states the largest share as a multiple of 0.27%: "about N times" with N rounded to a whole number when the multiple is at least 10 (45% / 0.27% = 167; 2.7% / 0.27% = 10; 3% / 0.27% = 11; 20% / 0.27% = 74), else with one decimal (2.69% / 0.27% = 9.96, written "10.0"; 2% / 0.27% = 7.4). On the fixture's counts (40 Taiwan and 6 US companies, 552 company-months in 12 months) it adds that most of the company-months belong to companies listed in Taiwan. The model paragraph of the write-up names, largest first, the measures with a share of at least 2.7% (10 times 0.27%) and gives the share of the one other audited measure; with no such measure it says that none of the 2 audited measures lay that far in more than the largest share. Neither the old reading "did not describe the later years" nor "A check of the baseline" stands in the paragraph. The variants with three audited measures and with a measure missing from the audit are tested in `CorrectionsOfPartSixAndOfTheNamesOfTheModelsTests`."""
        gdp = "real (inflation-adjusted) GDP growth of the home economy"
        m2 = "12-month growth of the home economy's broad money supply M2"
        lead = "My model takes each measure as normally distributed, in stable periods, around its mean in a baseline period (2004-01 to 2018-12). Among the company-months of the primary result that have a value of the measure, counted without weights, "
        expected = " Independent draws from a normal distribution around the baseline would give 0.27%."
        lay = " lay more than 3 baseline standard deviations from its baseline mean in "
        cases = (
            ((0.45, 0.004), "`imf_real_gdp_growth` 45.0%; `home_m2_12m_pct` 0.4%", "about 167", gdp + lay + "45.0%; for my other economy-level measure that share was 0.4%."),
            ((0.027, 0.004), "`imf_real_gdp_growth` 2.7%; `home_m2_12m_pct` 0.4%", "about 10", gdp + lay + "2.7%; for my other economy-level measure that share was 0.4%."),
            ((0.0269, 0.004), "`imf_real_gdp_growth` 2.7%; `home_m2_12m_pct` 0.4%", "10.0", "none of my 2 economy-level measures lay more than 3 baseline standard deviations from its baseline mean in more than 2.7%."),
            ((0.02, 0.004), "`imf_real_gdp_growth` 2.0%; `home_m2_12m_pct` 0.4%", "7.4", "none of my 2 economy-level measures lay more than 3 baseline standard deviations from its baseline mean in more than 2.0%."),
            ((0.45, 0.03), "`imf_real_gdp_growth` 45.0%; `home_m2_12m_pct` 3.0%", "about 167", gdp + lay + "45.0% and " + m2 + " in 3.0%."),
            ((0.004, 0.2), "`home_m2_12m_pct` 20.0%; `imf_real_gdp_growth` 0.4%", "about 74", m2 + lay + "20.0%; for my other economy-level measure that share was 0.4%."),
            ((0.03, 0.027), "`imf_real_gdp_growth` 3.0%; `home_m2_12m_pct` 2.7%", "about 11", gdp + lay + "3.0% and " + m2 + " in 2.7%."),
            ((0.03, 0.0269), "`imf_real_gdp_growth` 3.0%; `home_m2_12m_pct` 2.7%", "about 11", gdp + lay + "3.0%; for my other economy-level measure that share was 2.7%."),
        )
        self.assertEqual((round(0.45 / 0.0027), round(0.2 / 0.0027), round(0.03 / 0.0027), "%.1f" % (0.0269 / 0.0027), "%.1f" % (0.02 / 0.0027)), (167, 74, 11, "10.0", "7.4"))
        self.assertGreaterEqual(0.027 / 0.0027, 10.0)
        self.assertLess(0.0269 / 0.0027, 10.0)
        for (share_gdp, share_m2), listed, multiple, body in cases:
            summary = planted_summary()
            n_planted = 0
            for row in summary["inputs_far_outside_their_baseline"]:
                if (row["entry_key"], row["view"], row["eval_label"]) == (FIXED8, "h1", "Q4_18"):
                    row["share_of_rows_beyond_3_sd"] = share_gdp if row["feature"] == "imf_real_gdp_growth" else share_m2
                    n_planted += 1
            self.assertEqual(n_planted, 2)
            label = str((share_gdp, share_m2))
            answers = lines_text(mod._render_short_answers(summary))
            self.assertIn("(counted without weights among the company-months that have a value of the measure): %s. Independent draws from a normal distribution around the baseline would give about 0.27%%; the largest share is %s times that. These measures have one value per home economy and month, which all companies of that economy share, so the company-months are not independent observations, and most of them belong to companies listed in Taiwan; the shares show how far a series moved from its baseline in the months of the test and are not a significance test (section 6.1)." % (listed, multiple), answers, label)
            self.assertNotIn("does not hold", answers, label)
            text, _ = writeup_text_of(summary)
            self.assertIn(lead + body + expected, text, label)
            for old in ("did not describe the later years", "A check of the baseline", "a normal distribution around the baseline expects"):
                self.assertNotIn(old, text, label)

    def test_calibration_sentences_follow_the_coverage_of_the_95_percent_intervals(self):
        """SIMULATED shares of the observed `m` and `w` inside the 95% intervals of the network with the 8 fixed measures on the primary result. Since the program's part 6 of 2026-12-21 answer 7 and the write-up say that the two shares are counted over company-months without weights and end the sentence with "which is close to calibrated" exactly when both shares lie within 2 percentage points of 95% (planted inside: 94.0% and 93.5%; 96.9% and 95.0%; 93.1% and 96.9%), and otherwise with "which points to" a clause that names the direction of each share that is not close: overconfidence below 95%, underconfidence above it (planted outside: 92.9% and 95.0%, overconfidence about `m`; 95.0% and 97.1%, underconfidence about `w`; 80.0% and 99.0%, overconfidence about `m` and underconfidence about `w`). A sentence of its own on the US companies alone gives their US share of the weight (70.0% in the fixture), their two shares, and the same kind of clause for them when one of their shares is not close to 95% (the fixture's 92.0% for `m`, with planted shares for `w`: 91.0% and 92.9%, overconfidence about both; 93.0% and 96.0%, about `m` only; 98.0%, overconfidence about `m` and underconfidence about `w`; 95.0% for `m` with 94.0% for `w`, no clause); with no US share for `w` that sentence is absent. The values exactly 2 points away (93.0% and 97.0%) are the subject of a test of the class `TextsThatDoNotFollowTheirNumbersTests`."""
        close_end = "fell inside its 95% intervals, which is close to calibrated."
        for m95, w95, clause in ((0.94, 0.935, None), (0.969, 0.95, None), (0.931, 0.969, None), (0.929, 0.95, "overconfidence about {m}"), (0.95, 0.971, "underconfidence about {w}"), (0.80, 0.99, "overconfidence about {m} and underconfidence about {w}")):
            summary = planted_summary()
            entry = board_entry_of(summary, PRIMARY, FIXED8)
            entry["coverage_m95"], entry["coverage_w95"] = m95, w95
            answers = lines_text(mod._render_short_answers(summary))
            label = str((m95, w95))
            self.assertIn("Its stated uncertainty on the primary result, counted over company-months without weights: %.1f%% of the observed `m` and %.1f%% of the observed `w` fell inside its 95%% intervals, " % (100 * m95, 100 * w95), answers, label)
            self.assertEqual(close_end in answers, clause is None, label)
            text, _ = writeup_text_of(summary)
            self.assertIn("The network's own statement of uncertainty: counted over the company-months of the primary result without weights, %.1f%% of the observed $m$ and %.1f%% of the observed $w$ fell inside its 95%% intervals, " % (100 * m95, 100 * w95), text, label)
            self.assertEqual(close_end in text, clause is None, label)
            self.assertEqual("calibrated" in text, clause is None, label)
            if clause is not None:
                self.assertIn("fell inside its 95%% intervals, which points to %s." % clause.format(m="`m`", w="`w`"), answers, label)
                self.assertIn("fell inside its 95%% intervals, which points to %s." % clause.format(m="$m$", w="$w$"), text, label)
        for m95_us, w95_us, clause in ((0.92, 0.91, "overconfidence about {m} and {w}"), (0.92, 0.929, "overconfidence about {m} and {w}"), (0.92, 0.93, "overconfidence about {m}"), (0.92, 0.96, "overconfidence about {m}"), (0.92, 0.98, "overconfidence about {m} and underconfidence about {w}"), (0.95, 0.94, None), (0.92, None, "no sentence")):
            summary = planted_summary()
            entry = board_entry_of(summary, PRIMARY, FIXED8)
            entry["coverage_m95_us"], entry["coverage_w95_us"] = m95_us, w95_us
            label = str((m95_us, w95_us))
            text, _ = writeup_text_of(summary)
            answers = lines_text(mod._render_short_answers(summary))
            if clause == "no sentence":
                self.assertNotIn("US companies alone", text, label)
                self.assertNotIn("US companies alone", answers, label)
                continue
            tail = (", which points to %s for them" % clause) if clause else ""
            self.assertIn("For the 6 US companies alone, which carry 70.0%% of the weight in the score, %.1f%% of the observed $m$ and %.1f%% of the observed $w$ did%s." % (100 * m95_us, 100 * w95_us, tail.format(m="$m$", w="$w$")), text, label)
            self.assertIn(" For the US companies alone, which carry 70.0%% of the weight in the score: %.1f%% and %.1f%%%s." % (100 * m95_us, 100 * w95_us, tail.format(m="`m`", w="`w`")), answers, label)

    def test_section_8_counts_the_cells_of_new_companies_below_the_bar(self):
        """Section 8 of the report on the Kish effective company counts of the 16 SIMULATED cells of new companies under the primary spread model (2 views x 4 base steps of new companies x 2 groups; fixture: 5.2 to 11.5, all below the bar of 30). It says that every result on new companies is "not established for the frame" exactly when every one of those cells is below the bar. With a SIMULATED count of 45 in one cell, and with one of exactly 30 (not below), it says that 15 of these cells lie below the bar; with every cell at 31.5 it says 0. The range of the counts in the sentence is the range planted, written "runs from X to Y" when its two ends print differently with one decimal and "is X" when they print alike (since the program's part 6 of 2026-12-21): every cell at 31.5 gives "is 31.5"; cells at 31.46 and 31.54, which differ but both print as 31.5, give "is 31.5"; cells at 31.44 and 31.46 give "runs from 31.4 to 31.5"."""
        every = "the bar fixed before the test is 30: every result on new companies is \"not established for the frame\"."
        some = "the bar fixed before the test is 30: %d of these cells lie below it, and their results are \"not established for the frame\"."

        def is_new(cell):
            return cell["set_kind"] in ("Q2", "Q4") and cell["tw_test_subset"] == "tw_test_a" and cell["head"] == PRIMARY and cell["step_id"] in mod.BASE_STEPS

        summary = planted_summary()
        self.assertEqual(len([c for c in summary["cells"] if is_new(c)]), 16)
        text = lines_text(mod._render_limits(summary))
        self.assertIn("In the 16 cells of new companies (primary Taiwan subset) the Kish effective company count runs from 5.2 to 11.5; " + every, text)
        self.assertNotIn("of these cells lie below it", text)
        for planted_count, upper_text in ((45.0, "45.0"), (30.0, "30.0")):
            summary = planted_summary()
            primary_cell_of(summary, PRIMARY)["n_eff_kish"] = planted_count
            text = lines_text(mod._render_limits(summary))
            self.assertIn("the Kish effective company count runs from 5.2 to %s; " % upper_text + some % 15, text)
            self.assertNotIn("every result on new companies", text)
        summary = planted_summary()
        for cell in summary["cells"]:
            if is_new(cell):
                cell["n_eff_kish"] = 31.5
        text = lines_text(mod._render_limits(summary))
        self.assertIn("the Kish effective company count is 31.5; " + some % 0, text)
        self.assertNotIn("every result on new companies", text)
        self.assertNotIn("runs from", text)
        for counts, range_text in (((31.46, 31.54), "is 31.5"), ((31.44, 31.46), "runs from 31.4 to 31.5")):
            summary = planted_summary()
            for i, cell in enumerate([c for c in summary["cells"] if is_new(c)]):
                cell["n_eff_kish"] = counts[i % 2]
            text = lines_text(mod._render_limits(summary))
            self.assertIn("In the 16 cells of new companies (primary Taiwan subset) the Kish effective company count %s; " % range_text + some % 0, text, str(counts))
            self.assertIsNone(re.search(r"runs from (\S+) to \1;", text), str(counts))
        summary = planted_summary()
        for cell in summary["cells"]:
            if is_new(cell):
                cell["n_eff_kish"] = 29.999
        self.assertIn(every, lines_text(mod._render_limits(summary)))

    def test_sentence_on_the_frame_in_the_write_up_follows_the_label_of_the_primary_cell(self):
        """The paragraph offered for "The test" says that the Kish effective number is below the minimum of 30 and that every result carries the label "not established for the frame" on the fixture (Kish 11.50). With a SIMULATED cell that counts 45.00 and carries the label "established" the sentence is absent, and the sentence on the weights gives "about 45 equally weighted companies (Kish effective number 45.00)". With a US weight share of 1 (a cell without Taiwan weight) the sentence on the weights is absent."""
        below = "The Kish effective number of companies (11.50) is below the minimum of 30 that was fixed before the test for statements about the whole population of listed companies that the sample was drawn from, so every result below describes this sample and carries the label \"not established for the frame\"."
        _, offered = writeup_text_of(planted_summary())
        self.assertTrue(offered["the_test"][0].endswith(below))
        self.assertIn("the 6 US companies carry 70.0% of the weight, and the sample counts for about 12 equally weighted companies (Kish effective number 11.50).", offered["the_test"][0])
        summary = planted_summary()
        cell = primary_cell_of(summary, PRIMARY)
        cell["n_eff_kish"], cell["frame_label"] = 45.0, "established"
        _, offered = writeup_text_of(summary)
        self.assertNotIn("is below the minimum", offered["the_test"][0])
        self.assertNotIn("not established for the frame", offered["the_test"][0])
        self.assertIn("the sample counts for about 45 equally weighted companies (Kish effective number 45.00).", offered["the_test"][0])
        for share in (1.0, 0.0, None):
            summary = planted_summary()
            primary_cell_of(summary, PRIMARY)["us_weight_share"] = share
            self.assertNotIn("carry", writeup_text_of(summary)[1]["the_test"][0], str(share))

    def test_sentences_on_the_consistency_checks_name_the_checks_that_do_not_pass(self):
        """SIMULATED results of the consistency checks planted into copies of the summary. All 12 pass: the last paragraph of the write-up and answer 8 say "12 of 12 consistency checks on the saved result files pass" with nothing added, and the table of section 9 marks none. Only the check on the interpreter fails, with a recorded Python 3.12.3: the write-up explains it as "the one that does not: the run used Python 3.12.3, and the project's rule asks for Python 3.14". Only that check fails and no version is recorded: it is named like any other check. Another check fails (alone, or together with the interpreter check): the write-up and answer 8 name every check that does not pass, and the special explanation of the interpreter is not used. The table of section 9 marks exactly the planted checks with "does not pass"."""
        m_plus_w = "m_part_plus_w_part_equals_score"
        ledger = "ledger_roster_lock_precedes_every_opening_and_openings_are_in_order"
        cases = (
            ((), "3.14.10", "12 of 12 consistency checks on the saved result files pass.", "12 of 12 consistency checks on the saved result files pass."),
            ((INTERPRETER_CHECK,), "3.12.3", "11 of 12 consistency checks on the saved result files pass (the one that does not: the run used Python 3.12.3, and the project's rule asks for Python 3.14).", "11 of 12 consistency checks on the saved result files pass; not passing: interpreter of the live run as recorded in the roster lock."),
            ((INTERPRETER_CHECK,), None, "11 of 12 consistency checks on the saved result files pass (not passing: interpreter of the live run as recorded in the roster lock).", "11 of 12 consistency checks on the saved result files pass; not passing: interpreter of the live run as recorded in the roster lock."),
            ((m_plus_w,), "3.14.10", "11 of 12 consistency checks on the saved result files pass (not passing: m part plus w part equals score).", "11 of 12 consistency checks on the saved result files pass; not passing: m part plus w part equals score."),
            ((m_plus_w, INTERPRETER_CHECK), "3.12.3", "10 of 12 consistency checks on the saved result files pass (not passing: m part plus w part equals score; interpreter of the live run as recorded in the roster lock).", "10 of 12 consistency checks on the saved result files pass; not passing: m part plus w part equals score; interpreter of the live run as recorded in the roster lock."),
            ((m_plus_w, ledger), "3.14.10", "10 of 12 consistency checks on the saved result files pass (not passing: m part plus w part equals score; ledger roster lock precedes every opening and openings are in order).", "10 of 12 consistency checks on the saved result files pass; not passing: m part plus w part equals score; ledger roster lock precedes every opening and openings are in order."),
        )
        for failing, python_version, in_writeup, in_answer in cases:
            summary = planted_summary()
            for name in failing:
                summary["consistency_checks"][name]["passes"] = False
            summary["consistency_checks"][INTERPRETER_CHECK]["python_version"] = python_version
            summary["roster_lock"]["python_version"] = python_version
            label = str((failing, python_version))
            text, offered = writeup_text_of(summary)
            self.assertIn("How far I trust the numbers: the scoring run was taken as correct and was not repeated. " + in_writeup + " ", offered["how_sure"][3] + " ", label)
            self.assertEqual("the one that does not" in text, failing == (INTERPRETER_CHECK,) and python_version is not None, label)
            self.assertEqual("not passing" in text, in_writeup.endswith(").") and "the one that does not" not in in_writeup, label)
            answers = lines_text(mod._render_short_answers(summary))
            self.assertIn("8. **Evidence on the saved scoring and the training regime.** " + in_answer + " They can expose an inconsistency;", answers, label)
            checks_text = lines_text(mod._render_checks(summary))
            marked = [line.split(" | ")[0].lstrip("| ") for line in checks_text.split("\n") if "| **does not pass** |" in line]
            self.assertEqual(marked, [name.replace("_", " ") for name in EXPECTED_CHECK_NAMES if name in failing], label)
            self.assertEqual(checks_text.count("| passes |"), 12 - len(failing), label)

    def test_primary_result_missing_gives_three_empty_lists_and_a_report_without_its_sentences(self):
        """`build_writeup_text` returns three empty lists as soon as one of the six things that its paragraphs rest on is missing from the summary: the cell of the primary slot under the primary spread model, that cell under the companion spread model, the entry of the 8 fixed measures on either leaderboard of the slot, or its row of months below the reference under either spread model. Each is removed from a copy in turn. `render_report` still renders every section; section 12 then holds its three headings and no paragraph, and `paragraphs_missing_from` has nothing to report. Without the primary cell, section 0 holds neither the paragraph "The primary result" nor answer 1; without the rows of months it holds no answer 5."""
        def matches_slot(item):
            return all(item.get(k) == v for k, v in SIM_PRIMARY_SLOT.items())

        def without_cell(summary, head):
            summary["cells"] = [c for c in summary["cells"] if not (matches_slot(c) and c["head"] == head)]

        def without_entry(summary, head):
            board = primary_board_of(summary, head)
            board["entries"] = [e for e in board["entries"] if e["entry_key"] != FIXED8]

        def without_months(summary, head):
            summary["months_below_reference"] = [r for r in summary["months_below_reference"] if not ((r["entry_key"], r["step_id"], r["view"], r["head"]) == (FIXED8, "S2_OPEN_Q4_18", "h1", head))]

        baseline_text, baseline_offered = writeup_text_of(planted_summary())
        self.assertEqual([len(baseline_offered[key]) for key in ("the_test", "results", "how_sure")], [1, 6, 4])
        n_cases = 0
        for remove in (without_cell, without_entry, without_months):
            for head in (PRIMARY, COMPANION):
                summary = planted_summary()
                remove(summary, head)
                label = "%s %s" % (remove.__name__, head)
                self.assertEqual(mod.build_writeup_text(summary), {"the_test": [], "results": [], "how_sure": []}, label)
                self.assertEqual(mod.paragraphs_missing_from("SIMULATED text", mod.build_writeup_text(summary)), [], label)
                report = mod.render_report(summary)
                self.assertEqual([line for line in report.split("\n") if line.startswith("## ")], EXPECTED_TOP_HEADINGS, label)
                tail = report[report.index("## 12. Text offered for the student's write-up"):].split("\n")
                self.assertEqual([line for line in tail[3:] if line and not line.startswith("### 12.")], [], label)
                self.assertEqual(len([line for line in tail if line.startswith("### 12.")]), 3, label)
                answers = lines_text(mod._render_short_answers(summary))
                if remove is without_cell and head == PRIMARY:
                    self.assertNotIn("**The primary result**", answers)
                    self.assertNotIn("1. **Guess: the chosen real-economy", answers)
                if remove is without_months:
                    self.assertNotIn("5. **Guess: failure months", answers)
                n_cases += 1
        self.assertEqual(n_cases, 6)
        # Nothing of the primary slot at all: still three empty lists and a report with every section.
        summary = planted_summary()
        summary["cells"] = [c for c in summary["cells"] if not matches_slot(c)]
        summary["leaderboards"] = [b for b in summary["leaderboards"] if not matches_slot(b)]
        summary["months_below_reference"] = [r for r in summary["months_below_reference"] if not (r["step_id"] == "S2_OPEN_Q4_18" and r["view"] == "h1" and r["group"] == SIM_GROUP_A)]
        self.assertEqual(mod.build_writeup_text(summary), {"the_test": [], "results": [], "how_sure": []})
        self.assertEqual([line for line in mod.render_report(summary).split("\n") if line.startswith("## ")], EXPECTED_TOP_HEADINGS)

    def test_the_students_definition_stands_word_for_word_where_the_texts_speak_of_failure_months(self):
        """The student's sentence (held in this file as a literal) stands word for word, once each, in the second-guess paragraph of the offered write-up text and, between quotation marks, in section 5.2 of the report; the report as a whole holds it twice (section 5.2 and section 12). The texts take it from the summary's parameter: with a SIMULATED other sentence planted there, that sentence stands in both places and the student's does not. The second-guess paragraph says, right after the definition, that the saved results cannot count such months and give an upper bound; section 5.2 says that failure months in this definition cannot be counted and that the months below the reference give an upper bound."""
        _, _, summary = baseline()
        text, offered = writeup_text_of(summary)
        second_guess = offered["how_sure"][1]
        self.assertEqual(text.count(STUDENT_DEFINITION_TEXT), 1)
        self.assertIn("My second guess was that failure months are outliers, 10% of the months or fewer. " + STUDENT_DEFINITION_TEXT + " The saved results cannot count such months, because they hold a score per month for each model and none for a single measure. They give an upper bound:", second_guess)
        guesses = lines_text(mod._render_guesses(summary))
        self.assertEqual(guesses.count(STUDENT_DEFINITION_TEXT), 1)
        self.assertIn("The student's definition of a failure month (the student's words of 2026-12-21): \"" + STUDENT_DEFINITION_TEXT + "\" The saved result files hold a monthly score for each model and none for a single measure, so failure months in this definition cannot be counted from them. They give an upper bound.", guesses)
        self.assertEqual(mod.render_report(summary).count(STUDENT_DEFINITION_TEXT), 2)
        planted = planted_summary()
        planted["parameters"]["failure_month_definition_of_the_student"] = "SIMULATED other definition sentence."
        self.assertIn("or fewer. SIMULATED other definition sentence. The saved results cannot count such months", writeup_text_of(planted)[1]["how_sure"][1])
        self.assertIn("\"SIMULATED other definition sentence.\" The saved result files", lines_text(mod._render_guesses(planted)))
        self.assertNotIn(STUDENT_DEFINITION_TEXT, mod.render_report(planted))

    def test_no_rendered_text_calls_a_month_below_the_reference_a_failure_month(self):
        """Every clause of the rendered texts that holds the words "failure month" (also "failure months", "failure-month") is one of the allowed kinds: the student's definition, the student's guess, a statement that the months below the reference bound the failure months from above (or that they cannot be counted), or the sentence on the earlier wording of the report (`ALLOWED_FAILURE_MONTH_CLAUSES`). No clause says that something "failed in" so many months. Checked on the whole report and on the offered write-up paragraphs, for the summary of the fixture and for four copies with planted statuses of the second guess (both confirmed, mixed, both holding for the counted months, one with a SIMULATED recurrent model), so that every variant of the status sentences is read. The report of the fixture holds the words in at least 15 clauses, so the check is not empty. Planted defects, as a check of the checker: each of five sentences in the wording of the program of 2026-12-20 is found when it is added to the report, and so is an allowed clause that goes on to count months."""
        summaries = [baseline()[2]]
        for plant_1, plant_2, with_recurrent_model in (((60, 0), (60, 0), False), ((60, 0), None, False), ((12, 0), (12, 0), False), (None, (60, 3), True)):
            summary = planted_summary()
            if plant_1:
                plant_months_below(months_row_of(summary, PRIMARY), *plant_1)
            if plant_2:
                plant_months_below(months_row_of(summary, COMPANION), *plant_2)
            if with_recurrent_model:
                plant_recurrent_model(summary)
            summaries.append(summary)
        for i, summary in enumerate(summaries):
            report = mod.render_report(summary)
            self.assertEqual(clauses_that_misuse_failure_month(report), [], "summary %d" % i)
            self.assertEqual(clauses_that_misuse_failure_month(writeup_text_of(summary)[0]), [], "summary %d" % i)
            self.assertGreaterEqual(len(FAILURE_MONTH_WORD.findall(report)), 15, "summary %d" % i)
        report = mod.render_report(summaries[0])
        earlier_wording = (
            "The 8 fixed measures failed in 5 of 11 months against the reference that knows last month's range.",
            "| Entry | Reference | Months | Failure months | Share |",
            "A bar below zero is a failure month in the reading of section 5.2.",
            "Here a failure month is a month in which the model's score is below its reference.",
            "Probability of so many failure months if the true share were 10%: 8.1%.",
            "The network had 5 failure months of 11.",
            "The guess of at most 10% failure months is refuted: the failure months were 5 of 11.",
        )
        for sentence in earlier_wording:
            found = clauses_that_misuse_failure_month(report + "\n\n" + sentence + "\n")
            self.assertEqual(len(found), 1, sentence)
            self.assertIn(found[0], sentence, sentence)
        self.assertEqual(len(clauses_that_misuse_failure_month("\n".join(earlier_wording))), len(earlier_wording))
        # The allowed kinds of clause, each on its own, are not reported.
        allowed = (
            STUDENT_DEFINITION_TEXT,
            "5. **Guess: failure months are outliers, 10% of months or fewer.** Not decided by the saved results.",
            "They give an upper bound only: the failure months are among the months in which the network scored below its reference.",
            "| Months below the reference (upper bound on the failure months) | Share |",
            "It does not say how often the measures failed, and it counts no failure month.",
        )
        for sentence in allowed:
            self.assertEqual(clauses_that_misuse_failure_month(sentence), [], sentence)

    def test_lock_time_sentence_is_written_only_for_stamps_of_one_day_and_one_time_zone(self):
        """The paragraph for "The test" holds a sentence on when the models were frozen and when the locked data were opened. The fixture's ledger carries SIMULATED stamps that are not of the form "day clock zone", and the sentence is absent. With SIMULATED stamps of that form, all of one day and one time zone, the lock first: the sentence stands with the day, the clock time of the lock, the zone, the first and the last opening and the opening of the primary set, formatted here from the planted stamps, and with the SIMULATED train cutoff and file counts planted into the record of the lock. With one opening on another day, with one stamp of another time zone, and with a stamp of two parts, the sentence is absent (it says "of the same day" and names one zone)."""
        day, zone = "2031-05-06", "SIMZONE"
        events = ("STAGE6_ROSTER_LOCKED_V1", "LOCKED_TEST_OPENED_Q2_18", "LOCKED_TEST_OPENED_Q4_18", "QUADRANT_OPENED_Q3_18", "QUADRANT_OPENED_Q1_22", "LOCKED_TEST_OPENED_Q2_22", "LOCKED_TEST_OPENED_Q4_22", "QUADRANT_OPENED_Q3_22")
        clocks = ("08:00:00", "09:00:00", "09:30:00", "10:00:00", "10:10:00", "10:20:00", "10:30:00", "11:00:00")

        def planted(change=None):
            summary = planted_summary()
            times = summary["consistency_checks"]["ledger_roster_lock_precedes_every_opening_and_openings_are_in_order"]["times"]
            self.assertEqual(sorted(times), sorted(events))
            for event, clock in zip(events, clocks):
                times[event] = "%s %s %s" % (day, clock, zone)
            if change:
                times[change[0]] = change[1]
            summary["roster_lock"].update({"train_cutoff_month": "2018-12", "n_files_in_the_code_manifest": 37, "n_model_fingerprints": 12})
            return summary

        self.assertNotIn("were frozen on", writeup_text_of(planted_summary())[0])
        sentence = "The 12 models trained on data up to 2018-12 and the pipeline's 37 program and parameter files were frozen on 2031-05-06 by recording their hashes in a lock file (the opening ledger records the lock at 08:00:00, time zone SIMZONE). The locked data were opened after that, step by step, between 09:00:00 and 11:00:00 of the same day; the set of the primary result was opened at 09:30:00."
        self.assertIn(sentence, writeup_text_of(planted())[1]["the_test"][0])
        for change in (("QUADRANT_OPENED_Q3_22", "2031-05-07 11:00:00 SIMZONE"), ("LOCKED_TEST_OPENED_Q2_22", "2031-05-06 10:20:00 OTHERZONE"), ("QUADRANT_OPENED_Q1_22", "2031-05-06T10:10:00 SIMZONE-WITHOUT-A-SPACE"[:19] + " SIMZONE"), ("STAGE6_ROSTER_LOCKED_V1", "2031-05-06 08:00:00")):
            text = writeup_text_of(planted(change))[1]["the_test"][0]
            self.assertNotIn("were frozen on", text, str(change))
            self.assertNotIn("of the same day", text, str(change))

    def test_offered_paragraphs_of_the_fixture(self):
        """What `build_writeup_text` offers for the summary of the fixture: three lists under the keys of `WRITEUP_PLACES`, with 1, 6 and 4 paragraphs (11 in all); each paragraph is one line of text without a line break; the two image lines name the two figure files under `Writeup_figures/`; section 12 of the report holds every paragraph on a line of its own under the three headings 12.1 to 12.3; the function is pure (same result for a deep copy, input unchanged)."""
        _, _, summary = baseline()
        before = copy.deepcopy(summary)
        offered = mod.build_writeup_text(summary)
        self.assertEqual(summary, before)
        self.assertEqual(offered, mod.build_writeup_text(copy.deepcopy(summary)))
        self.assertEqual([key for key, _ in mod.WRITEUP_PLACES], ["the_test", "results", "how_sure"])
        self.assertEqual(sorted(offered), ["how_sure", "results", "the_test"])
        self.assertEqual([len(offered[key]) for key in ("the_test", "results", "how_sure")], [1, 6, 4])
        for key in offered:
            for paragraph in offered[key]:
                self.assertIsInstance(paragraph, str)
                self.assertNotIn("\n", paragraph)
                self.assertNotIn("SIMULATED", paragraph)
                self.assertNotIn("n/a", paragraph)
                self.assertNotIn("None", paragraph)
        self.assertEqual(offered["results"][2], "![Figure 1: gain of each model over a reference on the primary result, with 95% intervals](Writeup_figures/figure_1_gain_over_reference_on_new_companies_after_2018.png)")
        self.assertEqual(offered["results"][4], "![Figure 2: monthly gain of the network with the 8 fixed measures over each reference](Writeup_figures/figure_2_monthly_gain_of_the_8_fixed_measures.png)")
        lines = mod._render_writeup(summary)
        self.assertEqual(lines[0], "## 12. Text offered for the student's write-up")
        headings = [i for i, line in enumerate(lines) if line.startswith("### 12.")]
        self.assertEqual([lines[i][:8] for i in headings], ["### 12.1", "### 12.2", "### 12.3"])
        body = [line for line in lines[headings[0]:] if line and not line.startswith("### 12.")]
        self.assertEqual(body, offered["the_test"] + offered["results"] + offered["how_sure"])
        report_lines = mod.render_report(summary).split("\n")
        self.assertEqual(report_lines[-len(lines):], lines)

    def test_paragraphs_missing_from(self):
        """`paragraphs_missing_from` on SIMULATED write-up texts: nothing is missing from a text that holds every offered paragraph, in any order and between other text; a paragraph that differs by one character, or that is cut by a line break, is reported as (place key, number counted from 1), in the order of the three places and then of the paragraphs; an empty text misses all 11; a place whose list is missing from `offered` is passed over; hand-made SIMULATED paragraphs give the same."""
        _, _, summary = baseline()
        offered = mod.build_writeup_text(summary)
        everything = [paragraph for key in ("the_test", "results", "how_sure") for paragraph in offered[key]]
        self.assertEqual(mod.paragraphs_missing_from("SIMULATED start\n\n" + "\n\n".join(everything) + "\n\nSIMULATED end\n", offered), [])
        self.assertEqual(mod.paragraphs_missing_from("\n".join(reversed(everything)), offered), [])
        changed = list(everything)
        changed[2] = changed[2].replace("0.4730", "0.4731", 1)
        self.assertNotEqual(changed[2], everything[2])
        self.assertEqual(mod.paragraphs_missing_from("\n\n".join(changed), offered), [("results", 2)])
        cut = list(everything)
        cut[7] = cut[7][:40] + "\n" + cut[7][40:]
        cut[0] = cut[0][:-1]
        self.assertEqual(mod.paragraphs_missing_from("\n\n".join(cut), offered), [("the_test", 1), ("how_sure", 1)])
        self.assertEqual(mod.paragraphs_missing_from("", offered), [("the_test", 1)] + [("results", i) for i in range(1, 7)] + [("how_sure", i) for i in range(1, 5)])
        hand_made = {"the_test": ["SIMULATED paragraph A."], "how_sure": ["SIMULATED paragraph B.", "SIMULATED paragraph C."]}
        self.assertEqual(mod.paragraphs_missing_from("SIMULATED paragraph C. SIMULATED paragraph A.", hand_made), [("how_sure", 1)])
        self.assertEqual(mod.paragraphs_missing_from("simulated paragraph a.", hand_made), [("the_test", 1), ("how_sure", 1), ("how_sure", 2)])
        self.assertEqual(mod.paragraphs_missing_from("SIMULATED text", {}), [])

    def test_numbers_in_the_offered_paragraphs_equal_the_fixture_values_formatted_by_the_test(self):
        """The numbers of the offered paragraphs for the summary of the fixture, each formatted here from the fixture's own constants or from an oracle and searched in the paragraph that must hold it. From the fixture: 46 companies (40 Taiwan, 6 US), 46 x 12 = 552 company-months, a US weight share of 70.0%, a Kish number of 11.50 (about 12 companies), the bar of 30, the scores 0.473 + 0 = 0.4730 against the reference 0.4730 (gain +0.0000, 10^0 = 1.000 times) and 0.383 + 0.002 = 0.3850 against the constant 0.3830 (gain +0.0020, 10^0.002 = 1.005 times), and the smallest gains worth collecting +0.0030 and +0.0040. From the test's own count of the planted month series: 5 of 11 months (45.5%) and 6 of 12 (50.0%), counted months 2019-01 to 2019-11, the longest runs above the reference (4 months from 2019-05 to 2019-08; 1 month), and for the entry with past prices 0 of 10 and 5 of 12. From oracles: the Wilson 95% intervals of the two shares (statsmodels on the effective months, with the lag-1 autocorrelation from `statsmodels.tsa.stattools.acf`), the 95% intervals, one-sided confidences and one-sided upper bounds of the two gains (scipy, "less certain of the two", with the saved company standard error multiplied by the factor from explicit matrices; the company degrees of freedom are read from the summary's cell), the smallest detectable gains (the noncentral-t condition is checked for the number that stands in the text), and the two coverages of the saved method (where the spread between companies decides: a seeded simulation of 200,000 SIMULATED draws, compared within 0.4 percentage points; where the 5 blocks of months decide: 2 T(1.96; 4) - 1 from scipy, compared as printed with one decimal). Since the program's part 6 of 2026-12-21 the paragraph for "The test" adds that a company of the test side is counted when it has at least one scored company-month in the counted months, and the model paragraph gives the two SIMULATED audit shares of `sim_result` (45.0% and 0.4%), the bound of 6 x 12 = 72 of the 552 company-months for the 6 US companies, the gate rates (35.0% and 42.0%) and the coverages with the US share of the weight (70.0%). Adapted on 2026-12-21 by helper `general-purpose` (Claude Opus 5.5, effort xhigh), standing in for `program-writer`, to the program's correction of the number of months (function `_months_of_the_cell_text`): the paragraph for "The test" now names the fixture's 11 counted months plus its 1 month without a published monthly value, "12 months (11 with a published monthly value)", and says that 2019-01 and 2019-11 are "the first and the last month with a published monthly value"."""
        sim, _, summary = baseline()
        text, offered = writeup_text_of(summary)
        the_test, results, how_sure = offered["the_test"][0], offered["results"], offered["how_sure"]
        # Counts and weights of the primary cell, from the fixture's constants.
        cell_numbers = sim_cell_numbers(1, 0, "Q4_18", "h1", "tw_test_a", SIM_GROUP_A)
        self.assertEqual((cell_numbers["n_tw"], cell_numbers["n_us"], cell_numbers["kish"], cell_numbers["share"]), (40, 6, 11.5, 0.7))
        self.assertIn("It holds %s companies (%d Taiwan, %d US), %s company-months and %d months (%d with a published monthly value); a company of the test side is counted when it has at least one scored company-month in these months." % ("{:,}".format(46), 40, 6, "{:,}".format(46 * 12), 11 + 1, 11), the_test)
        self.assertIn("predictions made from 2019-01 to 2019-11 (the first and the last month with a published monthly value), each for the following month; models frozen on data up to 2018-12;", the_test)
        self.assertIn("the %d US companies carry %.1f%% of the weight, and the sample counts for about %d equally weighted companies (Kish effective number %.2f)." % (6, 70.0, round(11.5), 11.5), the_test)
        self.assertIn("The Kish effective number of companies (%.2f) is below the minimum of %d" % (11.5, 30), the_test)
        # The two scores, the two references and the two gains.
        refs = cell_numbers["refs"]
        gain_1 = sim_gain("S2_OPEN_Q4_18", 1, 0, "h1", PRIMARY, 0, "tw_test_a", SIM_PLANT)
        gain_2_over_null_ref = sim_gain("S2_OPEN_Q4_18", 1, 0, "h1", COMPANION, 0, "tw_test_a", SIM_PLANT)
        score_1 = refs[PRIMARY]["null_ref"] + gain_1
        score_2 = refs[COMPANION]["null_ref"] + gain_2_over_null_ref
        gain_2 = score_2 - refs[COMPANION]["intercept"]
        self.assertEqual(("%.4f" % score_1, "%.4f" % refs[PRIMARY]["null_ref"], "%+.4f" % gain_1, "%.3f" % 10.0 ** gain_1), ("0.4730", "0.4730", "+0.0000", "1.000"))
        self.assertEqual(("%.4f" % score_2, "%.4f" % refs[COMPANION]["intercept"], "%+.4f" % gain_2, "%.3f" % 10.0 ** gain_2), ("0.3850", "0.3830", "+0.0020", "1.005"))
        # The 95% intervals of the two gains from the scipy oracle.
        factor = oracle_company_se_factor(40, 6, 0.7)
        df_company = primary_cell_of(summary, PRIMARY)["df_company"]
        self.assertEqual(df_company, primary_cell_of(summary, COMPANION)["df_company"])
        inference = {}
        for head, gain, delta_min in ((PRIMARY, gain_1, 0.003), (COMPANION, gain_2, 0.004)):
            inference[head] = oracle_less_certain(gain, [("company", SIM_DEFAULT_SE_COMPANY * factor, df_company), ("time_block", SIM_DEFAULT_SE_TIME_BLOCK, 4.0)], delta_min)
        interval = {head: "%+.4f to %+.4f" % (inference[head]["ci95_low"], inference[head]["ci95_high"]) for head in mod.HEADS}
        self.assertIn("My network with my 8 fixed measures scored %.4f and the reference %.4f: a difference of %+.4f (as a geometric mean, %.3f times the reference's probability density; 95%% interval %s)." % (score_1, refs[PRIMARY]["null_ref"], gain_1, 10.0 ** gain_1, interval[PRIMARY]), results[1])
        self.assertIn("My network scored %.4f and the reference, which is then one constant prediction, %.4f: a difference of %+.4f (as a geometric mean, %.3f times the reference's probability density; 95%% interval %s)." % (score_2, refs[COMPANION]["intercept"], gain_2, 10.0 ** gain_2, interval[COMPANION]), results[1])
        self.assertIn("a gain of +0.05 means that the model's probability density per company-month is %.2f times the reference's" % 10.0 ** 0.05, results[0])
        self.assertIn("lies at %+.3f in setting 1 and at %+.3f in setting 2, and both of its intervals include zero." % (gain_1, gain_2), results[3])
        self.assertTrue(all(inference[head]["ci95_low"] < 0.0 < inference[head]["ci95_high"] for head in mod.HEADS))
        # Months below the reference: the test's own count of the planted series, and the Wilson intervals from statsmodels.
        counts = {}
        for head in mod.HEADS:
            planted = SIM_MONTH_PLANT[("S2_OPEN_Q4_18", FIXED8, "h1", head)]
            flags = [1.0 if d < 0 else 0.0 for i, d in enumerate(planted["diffs"]) if i not in planted["missing_model"] and i not in planted["missing_reference"]]
            r1 = float(acf(np.array(flags), nlags=1, fft=False)[1])
            n_eff = max(2.0, len(flags) * (1.0 - r1) / (1.0 + r1)) if r1 > 0 else float(len(flags))
            low, high = statsmodels_wilson(sum(flags) / len(flags), n_eff)
            counts[head] = (int(sum(flags)), len(flags), "%.1f%%" % (100.0 * sum(flags) / len(flags)), "%.1f%%" % (100.0 * low), "%.1f%%" % (100.0 * high))
        self.assertEqual((counts[PRIMARY][:3], counts[COMPANION][:3]), ((5, 11, "45.5%"), (6, 12, "50.0%")))
        self.assertIn("Month by month, my network scored below the reference in %d of %d months (%s) in setting 1 and in %d of %d (%s) in setting 2." % (counts[PRIMARY][:3] + counts[COMPANION][:3]), results[1])
        self.assertIn("the bars are below zero in 5 of 11 months in setting 1 and in 6 of 12 in setting 2. The longest unbroken run of months above the reference is 2019-05 to 2019-08 (4 months) in setting 1 and 2019-02 to 2019-02 (1 months) in setting 2.", results[5])
        self.assertIn("Those were %d of %d months (%s; 95%% interval %s to %s) in setting 1 and %d of %d (%s; 95%% interval %s to %s) in setting 2." % (counts[PRIMARY] + counts[COMPANION]), how_sure[1])
        self.assertIn("My second guess was that failure months are outliers, 10% of the months or fewer.", how_sure[1])
        self.assertIn("For comparison, the 1 models that were allowed past prices scored below the same references in 0 of 10 months (setting 1) and in 5 of 12 months (setting 2).", how_sure[1])
        self.assertIn("Of my 8 yes-or-no guesses about families of measures, which could be checked on training data only, 3 were right for the following month in setting 1, counting a \"yes\" as right when the family showed a gain after the control for multiple comparisons: 1 of my 4 \"yes\" and 2 of my 3 \"no\".", how_sure[1])
        # Confidences, upper bounds and smallest detectable gains of the first-guess paragraph.
        self.assertIn("the one-sided confidence that the true gain of my 8 measures is above zero is %.1f%% in setting 1 and %.1f%% in setting 2." % (100.0 * inference[PRIMARY]["conf_gain_above_zero"], 100.0 * inference[COMPANION]["conf_gain_above_zero"]), how_sure[0])
        self.assertIn("with 95%% confidence the true gain is below %+.4f (setting 1) and %+.4f (setting 2), and both bounds lie above the smallest gain worth collecting that was fixed before the test (%+.4f and %+.4f)." % (inference[PRIMARY]["upper_one_sided_95"], inference[COMPANION]["upper_one_sided_95"], 0.003, 0.004), how_sure[0])
        detectable = re.search(r"The sample counts for only about 12 companies: a true gain would have had to be (\+0\.\d{4}) \(setting 1\) or (\+0\.\d{4}) \(setting 2\) for the test to find it with 80% probability\.", how_sure[0])
        self.assertIsNotNone(detectable)
        # The number in the text is the larger of the two smallest detectable gains (company; time blocks); each has a rejection probability of 80% under the noncentral t at its own standard error and degrees of freedom.
        powers = [float(st.nct.sf(float(st.t.ppf(0.95, df)), df, float(detectable.group(1)) / se)) for se, df in ((SIM_DEFAULT_SE_COMPANY * factor, df_company), (SIM_DEFAULT_SE_TIME_BLOCK, 4.0))]
        self.assertAlmostEqual(min(powers), 0.80, delta=2e-3)
        self.assertGreaterEqual(max(powers), 0.80 - 2e-3)
        self.assertEqual(detectable.group(1), detectable.group(2))
        # The model paragraph (wording of the program's part 6 of 2026-12-21) and the last paragraph. From the fixture: the SIMULATED audit shares of `sim_result` (0.45 for the first measure, 0.004 for the second), the bound on the company-months of the US companies (6 US companies x 12 SIMULATED months, of which 11 counted and 1 without a published value: 72 of 46 x 12 = 552), the training cut-off 2018-12, the gate rates of `sim_q1_training_row` for the first roster entry (0.35 and 0.42), and the coverages of `sim_result` for the first roster entry (m 0.94, w 0.93; US companies: m 0.92, w 0.91) with the US share of the weight 0.7.
        self.assertIn("around its mean in a baseline period (2004-01 to %s). Among the company-months of the primary result that have a value of the measure, counted without weights, real (inflation-adjusted) GDP growth of the home economy lay more than 3 baseline standard deviations from its baseline mean in %.1f%%; for my other economy-level measure that share was %.1f%%. Independent draws from a normal distribution around the baseline would give 0.27%%." % ("2018-12", 100 * 0.45, 100 * 0.004), how_sure[2])
        self.assertIn("so the company-months are not independent observations; at most %d of the %d company-months belong to the %d US-listed companies, so the shares mostly describe the economy-level series of the companies listed in Taiwan." % (6 * (11 + 1), 46 * 12, 6), how_sure[2])
        self.assertIn("did so for %.1f%% to %.1f%% of the held-out company-months, with the two thresholds that the fit chose." % (100 * 0.35, 100 * 0.42), how_sure[2])
        self.assertIn("counted over the company-months of the primary result without weights, %.1f%% of the observed $m$ and %.1f%% of the observed $w$ fell inside its 95%% intervals, which is close to calibrated. For the 6 US companies alone, which carry %.1f%% of the weight in the score, %.1f%% of the observed $m$ and %.1f%% of the observed $w$ did, which points to overconfidence about $m$ and $w$ for them." % (100 * 0.94, 100 * 0.93, 100 * 0.7, 100 * 0.92, 100 * 0.91), how_sure[2])
        self.assertIn("12 of 12 consistency checks on the saved result files pass.", how_sure[3])
        time_block_coverage = 2.0 * float(st.t.cdf(float(st.norm.ppf(0.975)), 4)) - 1.0
        company_coverage, _, _, _ = simulated_weighted_mean_draws(two_weight_classes(40, 6, 0.7), [float(st.norm.ppf(0.975))], 200000, 20261231)
        stated = re.search(r"such an interval holds the true gain in (\d+\.\d)% of cases where the spread between companies decides, and in (\d+\.\d)% where the spread between the 5 blocks of months decides\.", how_sure[3])
        self.assertIsNotNone(stated)
        self.assertEqual(stated.group(2), "%.1f" % (100.0 * time_block_coverage))
        self.assertAlmostEqual(float(stated.group(1)) / 100.0, company_coverage[0], delta=0.004)
        self.assertIn("a locked test with at least 30 effective companies", how_sure[3])
        self.assertIn("below the smallest gain worth collecting that was fixed before the test (+0.0040 in setting 2) would make me drop them.", how_sure[3])

    def test_large_counts_are_written_with_thousands_separators(self):
        """SIMULATED large counts planted into the primary cell: 1,234 companies (1,000 Taiwan and 234 US) and 123,456 company-months stand in the paragraph for "The test" with commas between groups of three digits (formatted here with Python's own "{:,}"), and the fixture's 552 company-months without one. The sentence that the program's part 6 of 2026-12-21 added to the model paragraph writes its two counts the same way: at most 234 x 12 = 2,808 of the 123,456 company-months belong to the 234 US-listed companies (12 SIMULATED months: 11 counted and 1 without a published value), and 72 of the fixture's 552. Adapted on 2026-12-21 by helper `general-purpose` (Claude Opus 5.5, effort xhigh), standing in for `program-writer`, to the program's correction of the number of months (function `_months_of_the_cell_text`): the paragraph for "The test" now names the fixture's 12 months, "12 months (11 with a published monthly value)", after the two counts that are formatted with commas."""
        summary = planted_summary()
        cell = primary_cell_of(summary, PRIMARY)
        cell.update({"n_companies": 1234, "n_tw": 1000, "n_us": 234, "n_rows": 123456})
        offered = writeup_text_of(summary)[1]
        text = offered["the_test"][0]
        counted = "; a company of the test side is counted when it has at least one scored company-month in these months."
        months = " and 12 months (11 with a published monthly value)"
        self.assertIn("It holds %s companies (1000 Taiwan, 234 US), %s company-months%s%s" % ("{:,}".format(1234), "{:,}".format(123456), months, counted), text)
        self.assertIn("It holds 1,234 companies (1000 Taiwan, 234 US), 123,456 company-months" + months + counted, text)
        self.assertIn("It holds 46 companies (40 Taiwan, 6 US), 552 company-months" + months + counted, writeup_text_of(planted_summary())[1]["the_test"][0])
        self.assertIn("at most %s of the %s company-months belong to the 234 US-listed companies" % ("{:,}".format(234 * 12), "{:,}".format(123456)), offered["how_sure"][2])
        self.assertIn("at most 2,808 of the 123,456 company-months belong to the 234 US-listed companies", offered["how_sure"][2])
        self.assertIn("at most 72 of the 552 company-months belong to the 6 US-listed companies", writeup_text_of(planted_summary())[1]["how_sure"][2])


class TextsThatDoNotFollowTheirNumbersTests(unittest.TestCase):
    """Thirteen tests that failed against the program version with the sha256 beginning ec9846e4 (the version of 2026-12-21 that this file was first adapted to) and pass since the program's correction of 2026-12-21 (sha256 beginning b697dbb1). The name of the class records what they found in the earlier version: each showed one place where a text of the program stated something that the numbers of the summary did not carry in the SIMULATED case tried, or where a number stood in the text as fixed words although `render_report` and `build_writeup_text` say in their docstrings that every number is formatted from the summary. Each docstring gives the input and what is expected and why; the passage that begins "Obtained on 2026-12-21 with the earlier version" is history: it says what the earlier version gave and where its cause was. The corrected texts are tested further, in both directions, in the class `CorrectionsOfTheProgramTests`."""

    def test_section_6_2_says_the_gain_lies_in_the_width_only_when_the_two_parts_say_so(self):
        """Input: the summary of the fixture with SIMULATED parts of the gain of the network with past-price inputs on the primary slot: `w` part -0.0200, `m` part +0.0300 (the gain lies in where the range lies, not in its width).

        Expected: section 6.2 does not say that the gain "lies in the width of the range ... and not in where the range lies"; answer 3 of section 0, which reads the same two numbers, drops that reading in this case (`test_two_parts_of_the_gain_are_called_a_gain_from_the_width_only_when_the_numbers_say_so`).

        Obtained on 2026-12-21 with the earlier version of the program (sha256 beginning ec9846e4; the corrected version of the same day, sha256 beginning b697dbb1, gives what is expected): "The gain of that last entry lies in the width of the range (`w`: -0.0200) and not in where the range lies (`m`: +0.0300)." Cause in that earlier version: `_render_model_checks` writes the sentence for every pair of numbers (the line that begins `L.append("On the primary result the same two-layer network scores`)."""
        summary = planted_summary()
        entry = board_entry_of(summary, PRIMARY, PAST_PRICE_A)
        entry["gain_w_part_primary_head"], entry["gain_m_part_primary_head"] = -0.02, 0.03
        self.assertNotIn("its gain comes from the width of the range", lines_text(mod._render_short_answers(summary)))
        text = lines_text(mod._render_model_checks(summary))
        self.assertIn("-0.0200", text)
        self.assertNotIn("lies in the width of the range (`w`: -0.0200) and not in where the range lies (`m`: +0.0300)", text)

    def test_section_8_calls_the_pooled_result_mostly_a_us_result_only_when_the_weights_say_so(self):
        """Input: the summary of the fixture with SIMULATED numbers in every Taiwan + US cell: 40 Taiwan and 60 US companies, and a US share of the weight of 5.0%.

        Expected: section 8 does not head the item "The pooled result is mostly a US result", does not say that a pooled gain is "decided by a handful of US companies", and does not say that "most companies in the data are Taiwanese" (60 of 100 are US companies, and they carry 5.0% of the weight).

        Obtained on 2026-12-21 with the earlier version of the program (sha256 beginning ec9846e4; the corrected version of the same day, sha256 beginning b697dbb1, gives what is expected): all three statements, around the planted numbers "(60 to 60 of them) carry 5.0% to 5.0% of the weight". Cause in that earlier version: `_render_limits` writes the item whenever a Taiwan + US cell of new companies has a US weight share, whatever the share and the counts are (the line that begins `lim.append("**The pooled result is mostly a US result.**`)."""
        summary = planted_summary()
        for cell in summary["cells"]:
            if cell["group"] == SIM_GROUP_A:
                cell.update({"us_weight_share": 0.05, "n_us": 60, "n_tw": 40, "n_companies": 100})
        text = lines_text(mod._render_limits(summary))
        self.assertIn("5.0%", text)
        found = [phrase for phrase in ("The pooled result is mostly a US result", "decided by a handful of US companies", "most companies in the data are Taiwanese") if phrase in text]
        self.assertEqual(found, [])

    def test_section_9_does_not_question_the_interpreter_when_the_lock_records_python_3_14(self):
        """Input: the summary of the fixture, whose SIMULATED roster lock records Python 3.14.10; the check on the interpreter passes.

        Expected: section 9 states the recorded version and that it meets the project's rule (Python 3.14.X). It does not say "because of this" about a rule that is met, and it does not say that "whether the scores reproduce under Python 3.14 was not tested" about scores that were produced under Python 3.14.

        Obtained on 2026-12-21 with the earlier version of the program (sha256 beginning ec9846e4; the corrected version of the same day, sha256 beginning b697dbb1, gives what is expected): "The roster lock records that the live run used Python 3.14.10 with numpy SIMULATED-1, scipy SIMULATED-2. The project's rule asks for Python 3.14.X. Nothing in the saved files shows a wrong number because of this; whether the scores reproduce under Python 3.14 was not tested." Cause in that earlier version: `_render_checks` writes the same two sentences whether the check passes or not (the line that begins `L.append("The roster lock records that the live run used Python`)."""
        _, _, summary = baseline()
        self.assertIs(summary["consistency_checks"][INTERPRETER_CHECK]["passes"], True)
        text = lines_text(mod._render_checks(summary))
        self.assertIn("the live run used Python 3.14.10", text)
        found = [phrase for phrase in ("because of this", "whether the scores reproduce under Python 3.14 was not tested") if phrase in text]
        self.assertEqual(found, [])

    def test_section_5_2_gives_the_number_of_entries_and_the_years_of_the_primary_result_from_the_summary(self):
        """Input: the summary of the fixture: 3 entries on the primary result, whose counted months run from 2019-01 to 2019-11.

        Expected (docstring of `render_report`: "Every number in it is formatted from the summary"): the line above the first table of section 5.2 and the bold line of section 4 give the number of entries and the months of the summary; they do not say "All six entries" for a table of 3 entries, nor "predictions made in 2019 to 2026" for months of 2019 only.

        Obtained on 2026-12-21 with the earlier version of the program (sha256 beginning ec9846e4; the corrected version of the same day, sha256 beginning b697dbb1, gives what is expected): "All six entries on the primary result (predictions made in 2019 to 2026 for the following month, new companies, Taiwan + US):" above a table of 6 rows (3 entries x 2 references), and "**The primary result: new companies, predictions made in 2019 to 2026 for the following month" in section 4. Cause in that earlier version: both are fixed words in `_render_guesses` and `_render_scores`."""
        _, _, summary = baseline()
        self.assertEqual(len(primary_board_of(summary, PRIMARY)["entries"]), 3)
        self.assertEqual((months_row_of(summary, PRIMARY)["first_month"], months_row_of(summary, PRIMARY)["last_month"]), ("2019-01", "2019-11"))
        text = mod.render_report(summary)
        found = [phrase for phrase in ("All six entries", "predictions made in 2019 to 2026") if phrase in text]
        self.assertEqual(found, [])

    def test_heading_5_3_gives_the_number_of_measure_families_from_the_summary(self):
        """Input: the summary of the fixture, whose SIMULATED scorecard of the pre-test prior holds 8 measure families.

        Expected: the heading of section 5.3 gives the number of families of the summary, as answer 6 of section 0 does ("the Yes/No prior over 8 measure families"); it does not say 24.

        Obtained on 2026-12-21 with the earlier version of the program (sha256 beginning ec9846e4; the corrected version of the same day, sha256 beginning b697dbb1, gives what is expected): "### 5.3 Guess: the Yes/No prior over 24 measure families (training data only)", two lines above "The student marked 4 of 8 families". Cause in that earlier version: fixed words in `_render_guesses`."""
        _, _, summary = baseline()
        self.assertEqual(summary["pretest_family_prior_scorecard_training_data_only"]["total_families"], 8)
        self.assertIn("6. **Guess: the Yes/No prior over 8 measure families.**", lines_text(mod._render_short_answers(summary)))
        text = lines_text(mod._render_guesses(summary))
        self.assertIn("The student marked 4 of 8 families", text)
        self.assertNotIn("over 24 measure families", text)

    def test_number_of_time_blocks_in_the_prose_follows_the_saved_comparisons(self):
        """Input: SIMULATED input files in which every saved paired comparison rests on 7 time blocks (the fixture with the number of blocks changed from 5 to 7 everywhere), through `build_summary`. The summary then holds 7 blocks: its calibration row and the degrees of freedom of the time-block standard error (6) say so.

        Expected: the prose of the report speaks of 7 blocks where it gives the number, as the sentence of section 9.1 does ("the saved interval rests on 7 blocks"); it does not speak of 5.

        Obtained on 2026-12-21 with the earlier version of the program (sha256 beginning ec9846e4; the corrected version of the same day, sha256 beginning b697dbb1, gives what is expected): section 4 "one from the spread between 5 blocks of months" and "time-block standard error: 5 blocks, so 4", and section 8 "cut into 5 time blocks", "only partly covered by 5 blocks" and "which the time-block standard error covers with only 5 blocks", beside "rests on 7 blocks" in section 9.1. Cause in that earlier version: the number 5 is fixed text in `_render_scores` and `_render_limits`."""
        sim = build_sim_inputs()

        def set_blocks(obj):
            if isinstance(obj, dict):
                if "tb_n_folds" in obj:
                    obj["tb_n_folds"] = 7
                for value in obj.values():
                    set_blocks(value)
            elif isinstance(obj, list):
                for value in obj:
                    set_blocks(value)

        set_blocks(sim["json"])
        _, summary = summary_of(sim)
        self.assertEqual([row["n_time_blocks"] for row in summary["calibration_of_the_time_block_interval"]], [7])
        self.assertEqual({row["inference"]["df_time_block"] for row in summary["student_measure_evidence"]["rows"]}, {6.0})
        text = mod.render_report(summary)
        self.assertIn("the saved interval rests on 7 blocks", text)
        found = [phrase for phrase in ("between 5 blocks of months", "5 blocks, so 4", "cut into 5 time blocks", "only partly covered by 5 blocks", "with only 5 blocks") if phrase in text]
        self.assertEqual(found, [])

    def test_section_2_2_says_the_validation_preferred_a_constant_only_when_models_with_the_largest_penalty_are_constant(self):
        """Input: the summary of the fixture with the flag of the constant predictor planted so that 1 of the 24 frozen models is a constant predictor, and that one is not a model of the student's network (a SIMULATED entry of the AI); 2 of the 20 frozen models of the student's network carry the largest weight penalty, and 0 of those 2 are constant predictors.

        Expected: section 2.2 gives these counts and does not go on to say "So for these models the inner validation on the training data preferred shrinking the network to a constant over using the inputs": no model of the network with the largest penalty predicts a constant.

        Obtained on 2026-12-21 with the earlier version of the program (sha256 beginning ec9846e4; the corrected version of the same day, sha256 beginning b697dbb1, gives what is expected): "... chose the weight penalty `l2_weight_decay` = 10.00 for 2 of the 20 frozen models of the student's network, the largest value chosen for that network, and 0 of those 2 are constant predictors (of the 1 constant predictors, 0 are models of the student's network). So for these models the inner validation on the training data preferred shrinking the network to a constant over using the inputs." Cause in that earlier version: `_render_models` appends the conclusion to the counts whenever any model is a constant predictor (the line that begins `L.append("How they came about, as far as the saved files show`)."""
        summary = planted_summary()
        for row in summary["inventory"]:
            row["predictions_constant_on_training_rows"] = (row["entry_key"], row["view"], row["train_cutoff_month"]) == (PAST_PRICE_B, "h1", "2018-12")
        text = lines_text(mod._render_models(summary))
        self.assertIn("**1 of the 24 frozen models are constant predictors:**", text)
        self.assertIn("and 0 of those 2 are constant predictors (of the 1 constant predictors, 0 are models of the student's network).", text)
        self.assertNotIn("preferred shrinking the network to a constant", text)

    def test_section_0_says_the_kish_count_is_below_the_bar_only_when_it_is(self):
        """Input: the summary of the fixture with a SIMULATED Kish effective company count of 45.00 and the label "established" in the cell of the primary slot; the bar is 30.

        Expected: the paragraph "The primary result" of section 0 does not say that 45.00 is "below the pre-test bar of 30" and does not attach the label "not established for the frame"; the paragraph offered for "The test" of the write-up drops its sentence on the bar in the same case (`test_sentence_on_the_frame_in_the_write_up_follows_the_label_of_the_primary_cell`).

        Obtained on 2026-12-21 with the earlier version of the program (sha256 beginning ec9846e4; the corrected version of the same day, sha256 beginning b697dbb1, gives what is expected): "Its Kish effective company count is 45.00, below the pre-test bar of 30, so every statement about it carries the label "not established for the frame"". Cause in that earlier version: fixed words in `_render_short_answers` (the line that begins `L.append("**The primary result** (the comparison fixed before the test)`)."""
        summary = planted_summary()
        for head in mod.HEADS:
            cell = primary_cell_of(summary, head)
            cell["n_eff_kish"], cell["frame_label"] = 45.0, "established"
        text = lines_text(mod._render_short_answers(summary))
        self.assertIn("Its Kish effective company count is 45.00", text)
        self.assertNotIn("45.00, below the pre-test bar of 30", text)

    def test_section_3_says_every_cell_of_new_companies_is_below_the_bar_only_when_it_is(self):
        """Input: the summary of the fixture with a SIMULATED Kish effective company count of 45.0 in every cell of new companies; the bar is 30. Section 8 of the same report then says that 0 of these cells lie below the bar (`test_section_8_counts_the_cells_of_new_companies_below_the_bar`).

        Expected: the last row of the table of section 3 does not say of the cells below the bar that "this holds for every cell of new companies in this test".

        Obtained on 2026-12-21 with the earlier version of the program (sha256 beginning ec9846e4; the corrected version of the same day, sha256 beginning b697dbb1, gives what is expected): "Too few effective companies to generalize to all listed companies; this holds for every cell of new companies in this test." Cause in that earlier version: fixed words in the table of `_render_comparability`."""
        summary = planted_summary()
        for cell in summary["cells"]:
            if cell["set_kind"] in ("Q2", "Q4"):
                cell["n_eff_kish"], cell["frame_label"] = 45.0, "established"
        self.assertIn("0 of these cells lie below it", lines_text(mod._render_limits(summary)))
        self.assertNotIn("this holds for every cell of new companies in this test", lines_text(mod._render_comparability(summary)))

    def test_second_guess_paragraph_says_both_shares_are_above_10_percent_only_when_there_are_shares(self):
        """Input: the summary of the fixture with the two rows of months below the reference of the primary slot planted as rows without any counted month (0 months, no share, no interval), as `months_below_reference_share` returns them when no month has both values; the status of such a row is "not decided" (`failure_month_guess_status` for a missing share).

        Expected: the second-guess paragraph does not say "Both shares are above 10%": there is no share.

        Obtained on 2026-12-21 with the earlier version of the program (sha256 beginning ec9846e4; the corrected version of the same day, sha256 beginning b697dbb1, gives what is expected): "Those were 0 of 0 months (n/a; 95% interval n/a to n/a) in setting 1 and 0 of 0 (n/a; 95% interval n/a to n/a) in setting 2. Both shares are above 10%, and each is only an upper bound on the share of failure months, so the test neither confirms nor refutes this guess". Cause in that earlier version: `build_writeup_text` writes the sentence whenever both statuses are "not decided" (the branch `if sa == sb == GUESS_STATUS_UNDECIDED`), and that status also stands for a missing share."""
        summary = planted_summary()
        for head in mod.HEADS:
            self.assertEqual(mod.failure_month_guess_status(None, None, False), STATUS_UNDECIDED)
            months_row_of(summary, head).update({"n_months": 0, "n_months_below_reference": 0, "share_below_reference": None, "n_eff_months": None, "wilson95_low": None, "wilson95_high": None, "first_month": None, "last_month": None, "longest_run_of_months_above_the_reference": None, "guess_of_at_most_10pct_failure_months": STATUS_UNDECIDED})
        text = writeup_text_of(summary)[1]["how_sure"][1]
        self.assertIn("0 of 0", text)
        self.assertNotIn("Both shares are above 10%", text)

    def test_lock_sentence_says_opened_after_that_only_when_the_stamps_say_so(self):
        """Input: the summary of the fixture with SIMULATED stamps of one day and one time zone in the record of the ledger check, in which the roster lock carries the clock time 12:00:00 and the eight openings carry 09:00:00 to 11:00:00 (the lock is later than every opening).

        Expected: the paragraph for "The test" does not say that the locked data "were opened after that".

        Obtained on 2026-12-21 with the earlier version of the program (sha256 beginning ec9846e4; the corrected version of the same day, sha256 beginning b697dbb1, gives what is expected): "(the opening ledger records the lock at 12:00:00, time zone SIMZONE). The locked data were opened after that, step by step, between 09:00:00 and 11:00:00 of the same day". Cause in that earlier version: `build_writeup_text` writes the sentence when the stamps have the form "day clock zone" with one day and one zone; it does not compare the clock time of the lock with those of the openings (the condition that begins `if lock_time and primary_open and openings and all(len(t.split(" ")) == 3`)."""
        summary = planted_summary()
        times = summary["consistency_checks"]["ledger_roster_lock_precedes_every_opening_and_openings_are_in_order"]["times"]
        clocks = {"STAGE6_ROSTER_LOCKED_V1": "12:00:00", "LOCKED_TEST_OPENED_Q2_18": "09:00:00", "LOCKED_TEST_OPENED_Q4_18": "09:30:00", "QUADRANT_OPENED_Q3_18": "10:00:00", "QUADRANT_OPENED_Q1_22": "10:10:00", "LOCKED_TEST_OPENED_Q2_22": "10:20:00", "LOCKED_TEST_OPENED_Q4_22": "10:30:00", "QUADRANT_OPENED_Q3_22": "11:00:00"}
        self.assertEqual(sorted(times), sorted(clocks))
        for event, clock in clocks.items():
            times[event] = "2031-05-06 %s SIMZONE" % clock
        summary["roster_lock"].update({"train_cutoff_month": "2018-12", "n_files_in_the_code_manifest": 37})
        text = writeup_text_of(summary)[1]["the_test"][0]
        self.assertNotIn("The locked data were opened after that, step by step, between 09:00:00 and 11:00:00", text)

    def test_lock_sentence_gives_no_missing_cutoff_and_no_count_of_zero_files(self):
        """Input: the summary of the fixture with SIMULATED stamps of one day and one time zone (lock at 08:00:00, openings 09:00:00 to 11:00:00); the SIMULATED roster lock of the fixture records no training cutoff and no list of program files, so the summary holds None and 0 for them.

        Expected (docstring of `build_writeup_text`: "a sentence is written only when the numbers it needs are there"): no sentence that gives a training cutoff of "None" or counts "0 program and parameter files".

        Obtained on 2026-12-21 with the earlier version of the program (sha256 beginning ec9846e4; the corrected version of the same day, sha256 beginning b697dbb1, gives what is expected): "The 12 models trained on data up to None and the pipeline's 0 program and parameter files were frozen on 2031-05-06 by recording their hashes in a lock file". Cause in that earlier version: the same condition of `build_writeup_text` looks at the stamps only; the three numbers of the record of the lock are written as they come (`rl.get("n_model_fingerprints") or 0`, `rl.get("train_cutoff_month")`, `rl.get("n_files_in_the_code_manifest") or 0`)."""
        summary = planted_summary()
        times = summary["consistency_checks"]["ledger_roster_lock_precedes_every_opening_and_openings_are_in_order"]["times"]
        for i, event in enumerate(sorted(times, key=lambda name: (name != "STAGE6_ROSTER_LOCKED_V1", name))):
            times[event] = "2031-05-06 %02d:00:00 SIMZONE" % (8 + i)
        self.assertEqual((summary["roster_lock"]["train_cutoff_month"], summary["roster_lock"]["n_files_in_the_code_manifest"]), (None, 0))
        text = writeup_text_of(summary)[1]["the_test"][0]
        found = [phrase for phrase in ("trained on data up to None", "the pipeline's 0 program and parameter files") if phrase in text]
        self.assertEqual(found, [])

    def test_close_to_calibrated_is_decided_alike_two_points_below_and_two_points_above_95_percent(self):
        """Input: the summary of the fixture with a SIMULATED coverage of the 95% intervals of the network with the 8 fixed measures of exactly 93.0% for `m` (95.0% for `w`), and of exactly 97.0% for `m` (95.0% for `w`): both are 2.0 percentage points away from 95%.

        Expected: answer 7 of section 0 and the model paragraph of the write-up decide "close to calibrated" alike for the two cases, whichever way the boundary is meant.

        Obtained on 2026-12-21 with the earlier version of the program (sha256 beginning ec9846e4; the corrected version of the same day, sha256 beginning b697dbb1, gives what is expected): with 93.0% both texts say "close to calibrated"; with 97.0% neither does. Cause in that earlier version: the condition `abs(a["coverage_m95"] - 0.95) <= 0.02` in `_render_short_answers` and `build_writeup_text` compares binary floating-point numbers: abs(0.93 - 0.95) is 0.019999999999999907 and abs(0.97 - 0.95) is 0.020000000000000018. The saved coverages are shares of counted rows, so a value that prints as 97.0% need not be exactly 0.97; the case is the boundary only."""
        outcomes = {}
        for m95 in (0.93, 0.97):
            summary = planted_summary()
            entry = board_entry_of(summary, PRIMARY, FIXED8)
            entry["coverage_m95"], entry["coverage_w95"] = m95, 0.95
            outcomes[m95] = ("close to calibrated" in lines_text(mod._render_short_answers(summary)), "close to calibrated" in writeup_text_of(summary)[0])
        self.assertEqual(outcomes[0.93], outcomes[0.97])



# ----------------------------------------------------------------------------------------------------------------------
# G. The corrections of the program of 2026-12-21 (program sha256 beginning b697dbb1)
# ----------------------------------------------------------------------------------------------------------------------

LEDGER_CHECK = "ledger_roster_lock_precedes_every_opening_and_openings_are_in_order"
# The roster lock and the eight openings in the order that the ledger check wants (the lock first).
LEDGER_EVENTS_WANTED = ("STAGE6_ROSTER_LOCKED_V1", "LOCKED_TEST_OPENED_Q2_18", "LOCKED_TEST_OPENED_Q4_18", "QUADRANT_OPENED_Q3_18", "QUADRANT_OPENED_Q1_22", "LOCKED_TEST_OPENED_Q2_22", "LOCKED_TEST_OPENED_Q4_22", "QUADRANT_OPENED_Q3_22")
FIVE_OLDER_CHECKS = ("score_minus_null_ref_equals_paired_gain", "m_part_plus_w_part_equals_score", "se_eff_is_max_of_the_two_and_z_is_gain_over_se_eff", "companion_head_two_references_are_the_same", "one_company_universe_per_cell")


def sim_stamp(utc_minute, zone_minutes):
    """SIMULATED ledger stamp "YYYY-MM-DD HH:MM:SS +ZZZZ" of the instant that lies `utc_minute` minutes after 2031-05-06 00:00 UTC, written in the time zone that is `zone_minutes` ahead of UTC. Plain arithmetic on minutes and no date library: two stamps made here are in the order of their `utc_minute`, whatever their zones. Pure."""
    local = utc_minute + zone_minutes
    day, minute_of_day = 6 + local // 1440, local % 1440
    return "2031-05-%02d %02d:%02d:00 %s%02d%02d" % (day, minute_of_day // 60, minute_of_day % 60, "+" if zone_minutes >= 0 else "-", abs(zone_minutes) // 60, abs(zone_minutes) % 60)


def sim_ledger_rows(stamps, events=LEDGER_EVENTS_WANTED):
    """SIMULATED rows of the opening ledger as `parse_ledger` returns them, in the order of `events`; `stamps` gives each event's time stamp by event name (a missing name leaves the row without a stamp). Pure."""
    rows = []
    for i, event in enumerate(events, start=1):
        row = {"row": str(i), "event_type": event, "note": "SIMULATED"}
        if event in stamps:
            row["timestamp"] = stamps[event]
        rows.append(row)
    return rows


def line_starting(lines, start):
    """The one line among the Markdown lines of a render function that begins with `start`; an AssertionError when there is none or more than one. Pure."""
    found = [line for line in lines if line.startswith(start)]
    if len(found) != 1:
        raise AssertionError("expected one line that begins %r, found %d" % (start, len(found)))
    return found[0]


def plant_counted_months(summary, train_cutoff_month, first_month, last_month):
    """Plants SIMULATED first and last counted months into every row of `months_below_reference` of the later-years sets (Q3, Q4) whose model was trained up to `train_cutoff_month`; None for both stands for a row without counted months. Returns the number of rows changed."""
    n = 0
    for row in summary["months_below_reference"]:
        if row["train_cutoff_month"] == train_cutoff_month and row["set_kind"] in ("Q3", "Q4"):
            row["first_month"], row["last_month"] = first_month, last_month
            n += 1
    return n


def plant_time_blocks(summary, numbers):
    """Replaces the rows `calibration_of_the_time_block_interval` of a summary by one SIMULATED row per number of time blocks (copies of the fixture's row with another number of blocks), in the order given."""
    template = summary["calibration_of_the_time_block_interval"][0]
    summary["calibration_of_the_time_block_interval"] = [dict(template, n_time_blocks=n) for n in numbers]


def plant_lock_record(summary, lock_clock, opening_clocks, n_models=12, cutoff="2018-12", n_files=37, day="2031-05-06", zone="+0800"):
    """Plants SIMULATED stamps "day clock zone" of the roster lock and of the seven openings (in the wanted order of events) into the record of the ledger check, and SIMULATED numbers into the record of the roster lock. `summary` is changed in place."""
    times = summary["consistency_checks"][LEDGER_CHECK]["times"]
    if sorted(times) != sorted(LEDGER_EVENTS_WANTED) or len(opening_clocks) != 7:
        raise AssertionError("the fixture's record of the ledger check or the planted clocks are not as expected")
    for event, clock in zip(LEDGER_EVENTS_WANTED, (lock_clock,) + tuple(opening_clocks)):
        times[event] = "%s %s %s" % (day, clock, zone)
    summary["roster_lock"].update({"train_cutoff_month": cutoff, "n_files_in_the_code_manifest": n_files, "n_model_fingerprints": n_models})


class CorrectionsOfTheProgramTests(unittest.TestCase):
    """Tests added on 2026-12-21 for the behaviour of the program after its correction of that day (sha256 beginning b697dbb1): five small pure functions, the consistency checks that found nothing to check, the order of the ledger's time stamps, a cell without paired gains, an existing output JSON without its time of writing, and the texts of the report and of the offered write-up paragraphs that were made to follow their numbers. Every input is SIMULATED; planted numbers go into deep copies of the fixture's summary. Where the program before the correction (sha256 beginning ec9846e4) behaved otherwise, the docstring names a planted case that it did not meet; the functions of the first five tests did not exist in it. Two tests of this class fail against the corrected program and are left in: `test_section_8_writes_a_range_once_when_both_of_its_ends_print_alike` and `test_ledger_stamp_of_another_form_is_not_compared_also_when_the_date_library_can_read_it`. Both pass against the program after its part 6 of 2026-12-21 (sha256 beginning 240c1ee0); three tests of this class were then adapted to the wording of part 6 (named in the module docstring)."""

    # ---- a to e: the new pure functions -------------------------------------------------------------------------------

    def test_close_to_nominal_both_ends_included_and_alike_on_both_sides(self):
        """`close_to_nominal`: within the tolerance of the nominal value, both ends included, decided alike on both sides. The brief's four values: 0.93 and 0.97 are close to 0.95 at tolerance 0.02, 0.9299 and 0.9701 are not; None is not. Independent oracle for a grid of 2,001 SIMULATED coverages from 0.9000 to 1.1000 in steps of 0.0001 and three pairs of nominal value and tolerance: exact decimal arithmetic on the printed digits (`decimal.Decimal` of the text), which has no binary rounding. Planted case that the program before the correction did not meet: its comparison `abs(0.97 - 0.95) <= 0.02` is False in binary floating point (asserted here on the plain numbers), while the function says True."""
        self.assertIs(mod.close_to_nominal(0.93), True)
        self.assertIs(mod.close_to_nominal(0.97), True)
        self.assertIs(mod.close_to_nominal(0.9299), False)
        self.assertIs(mod.close_to_nominal(0.9701), False)
        self.assertIs(mod.close_to_nominal(0.95), True)
        self.assertIs(mod.close_to_nominal(None), False)
        self.assertIs(mod.close_to_nominal(None, nominal=0.5, tolerance=1.0), False)
        self.assertFalse(abs(0.97 - 0.95) <= 0.02)
        self.assertTrue(abs(0.93 - 0.95) <= 0.02)
        n_checked = 0
        for nominal, tolerance in (("0.95", "0.02"), ("0.9", "0.05"), ("1", "0.0125")):
            for step in range(2001):
                text = "%.4f" % (0.9 + step / 10000.0)
                expected = abs(decimal.Decimal(text) - decimal.Decimal(nominal)) <= decimal.Decimal(tolerance)
                self.assertIs(mod.close_to_nominal(float(text), nominal=float(nominal), tolerance=float(tolerance)), expected, "%s %s %s" % (text, nominal, tolerance))
                n_checked += 1
        self.assertEqual(n_checked, 6003)
        # A tolerance of zero keeps the nominal value alone; an integer coverage is accepted as a number.
        self.assertIs(mod.close_to_nominal(0.9, nominal=0.9, tolerance=0.0), True)
        self.assertIs(mod.close_to_nominal(0.9001, nominal=0.9, tolerance=0.0), False)
        self.assertIs(mod.close_to_nominal(1), False)
        self.assertIs(mod.close_to_nominal(1, nominal=0.99, tolerance=0.01), True)

    def test_parse_saved_summary(self):
        """`parse_saved_summary` on SIMULATED bytes. A JSON object with the key "generated_at_utc": the object without that key, and the key's value. An object without the key, or with the value null: the object, and None. A key of that name deeper inside the object stays where it is. Bytes that are not UTF-8, text that is not JSON, empty bytes, and JSON that is not an object (a list, a number, a text, null, true): (None, None), with no exception. Planted case that the program before the correction did not meet: it had no such function, and `main` raised on the same bytes (`CommandLineTests.test_existing_json_that_is_not_json_is_refused_or_replaced_like_any_other_content`)."""
        content = {"simulated_note": "SIMULATED summary", "numbers": [1, 2.5, None], "inner": {"generated_at_utc": "SIMULATED inner value"}}
        with_time = dict(content, generated_at_utc="2031-05-06T07:08:09Z")
        for text in (json.dumps(with_time), json.dumps(with_time, indent=3, sort_keys=True) + "\n"):
            self.assertEqual(mod.parse_saved_summary(text.encode("utf-8")), (content, "2031-05-06T07:08:09Z"))
        self.assertEqual(mod.parse_saved_summary(json.dumps(content).encode("utf-8")), (content, None))
        self.assertEqual(mod.parse_saved_summary(json.dumps(dict(content, generated_at_utc=None)).encode("utf-8")), (content, None))
        self.assertEqual(mod.parse_saved_summary(b"{}"), ({}, None))
        self.assertEqual(mod.parse_saved_summary('{"generated_at_utc": "SIMULATED time", "text": "SIMULATED \u00e4\u4e2d"}'.encode("utf-8")), ({"text": "SIMULATED \u00e4\u4e2d"}, "SIMULATED time"))
        not_a_summary = (b"\xff\xfe\x00SIMULATED", "SIMULATED \u00e4".encode("latin-1"), b"SIMULATED text that is not JSON\n", b"", b"   ", b'{"simulated_note": "SIMULATED cut off', b'["SIMULATED list"]', b"[]", b"12.5", b'"SIMULATED text"', b"null", b"true")
        for data in not_a_summary:
            self.assertEqual(mod.parse_saved_summary(data), (None, None), repr(data))

    def test_cells_of_new_companies(self):
        """`_cells_of_new_companies` on a hand-made SIMULATED summary of 9 cells, of which 4 are cells of new companies by the docstring's four conditions (set Q2 or Q4; a base step; Taiwan subset `tw_test_a`; primary spread model) and 5 each miss exactly one condition (set Q3; the slice step; subset `tw_test_b`; subset `open_train`; the companion spread model). Their Kish counts are 29.999, 30.0, 45.0 and 5.2 against a bar of 30: the function returns the 4 cells in the order of the summary, the 2 of them below the bar (30.0 itself is not below), and the bar as a number. With another bar (10) only the cell at 5.2 is below; with no cell both lists are empty. On the fixture: 16 cells (2 views x 4 base steps that open new companies x 2 groups, from the fixture's constants), all 16 below the bar of 30."""
        def cell(name, kish, set_kind="Q4", step_id="S2_OPEN_Q4_18", subset="tw_test_a", head=PRIMARY):
            return {"simulated_name": name, "n_eff_kish": kish, "set_kind": set_kind, "step_id": step_id, "tw_test_subset": subset, "head": head}

        new = [cell("new 1", 29.999), cell("new 2", 30.0, set_kind="Q2", step_id="S1_OPEN_Q2_18"), cell("new 3", 45.0, step_id="S7_OPEN_Q4_22"), cell("new 4", 5.2, set_kind="Q2", step_id="S6_OPEN_Q2_22")]
        others = [cell("training companies", 1.0, set_kind="Q3", step_id="S3_OPEN_Q3_18"), cell("slice step", 1.0, step_id=mod.SLICE_STEP), cell("other Taiwan subset", 1.0, subset="tw_test_b"), cell("training subset", 1.0, subset="open_train"), cell("companion spread model", 1.0, head=COMPANION)]
        mixed = [others[0], new[0], others[1], new[1], others[2], new[2], others[3], new[3], others[4]]
        summary = {"parameters": {"n_eff_min_for_frame": 30.0}, "cells": mixed}
        before = copy.deepcopy(summary)
        cells, below, bar = mod._cells_of_new_companies(summary)
        self.assertEqual([c["simulated_name"] for c in cells], ["new 1", "new 2", "new 3", "new 4"])
        self.assertEqual([c["simulated_name"] for c in below], ["new 1", "new 4"])
        self.assertEqual((bar, type(bar)), (30.0, float))
        self.assertEqual(summary, before)
        cells, below, bar = mod._cells_of_new_companies({"parameters": {"n_eff_min_for_frame": 10}, "cells": mixed})
        self.assertEqual(([c["simulated_name"] for c in cells], [c["simulated_name"] for c in below], bar), (["new 1", "new 2", "new 3", "new 4"], ["new 4"], 10.0))
        self.assertEqual(mod._cells_of_new_companies({"parameters": {"n_eff_min_for_frame": 30.0}, "cells": others}), ([], [], 30.0))
        _, _, fixture = baseline()
        cells, below, bar = mod._cells_of_new_companies(fixture)
        steps_with_new_companies = [step_id for step_id, _, labels in SIM_STEPS if step_id in mod.BASE_STEPS and labels[0][:2] in ("Q2", "Q4")]
        self.assertEqual(len(steps_with_new_companies), 4)
        self.assertEqual((len(cells), len(below), bar), (len(VIEWS) * 4 * 2, 16, 30.0))
        self.assertEqual({c["step_id"] for c in cells}, set(steps_with_new_companies))

    def test_time_blocks(self):
        """`_time_blocks`: the distinct numbers of time blocks of the summary's rows `calibration_of_the_time_block_interval`, ascending, as whole numbers; rows without a number are passed over; an empty list when the summary has no such rows, an empty list of rows, or None in their place. Through `build_summary`: the fixture (every SIMULATED comparison rests on 5 blocks) gives [5]; SIMULATED inputs in which the comparisons of step S3 rest on 12 blocks and all others on 5 give [5, 12]."""
        self.assertEqual(mod._time_blocks({"calibration_of_the_time_block_interval": [{"n_time_blocks": 7}, {"n_time_blocks": 5}, {"n_time_blocks": 7}, {"n_time_blocks": None}, {"simulated_note": "SIMULATED row without a number"}, {"n_time_blocks": 12.0}]}), [5, 7, 12])
        self.assertEqual(mod._time_blocks({"calibration_of_the_time_block_interval": [{"n_time_blocks": 2}]}), [2])
        self.assertEqual(mod._time_blocks({"calibration_of_the_time_block_interval": []}), [])
        self.assertEqual(mod._time_blocks({"calibration_of_the_time_block_interval": None}), [])
        self.assertEqual(mod._time_blocks({}), [])
        self.assertEqual(mod._time_blocks(baseline()[2]), [5])
        self.assertEqual(mod._time_blocks(self.summary_with_12_blocks_in_step_s3()), [5, 12])

    @staticmethod
    @functools.cache
    def summary_with_12_blocks_in_step_s3():
        """The summary of SIMULATED inputs that equal the fixture except that every saved paired comparison of step S3 names 12 time blocks (all other steps keep 5). Computed once per test run; the tests read it and never change it."""
        sim = build_sim_inputs()

        def set_blocks(obj):
            if isinstance(obj, dict):
                if "tb_n_folds" in obj:
                    obj["tb_n_folds"] = 12
                for value in obj.values():
                    set_blocks(value)
            elif isinstance(obj, list):
                for value in obj:
                    set_blocks(value)

        set_blocks(sim["json"][dict(mod.STEP_SUMMARY_FILES)["S3_OPEN_Q3_18"]])
        return summary_of(sim)[1]

    def test_counted_years_text_years_note_and_primary_slot_months(self):
        """The three functions that read years and months from the rows of `months_below_reference`, on hand-made SIMULATED rows. `_counted_years_text(summary, cutoff)`: the first and the last calendar year over the rows of the later-years sets (Q3, Q4) whose model was trained up to the cutoff, as "2023 to 2026", or the one year when both agree; rows of set Q2, rows of the other cutoff and rows without counted months do not count; None when no row is left. `_years_note`: the same in parentheses with a leading space, " (years 2023 to 2026)", and empty text for None. `_primary_slot_months(summary, head)`: (earliest first month, latest last month) over the rows of the primary slot (step S2, view h1, Taiwan + US group) under the given spread model, whatever the entry; rows of another step, view, group or spread model and rows without counted months do not count; None when no row is left. On the fixture, from its constants (the later-years sets of the 2018-12 models are SIMULATED months of 2019, those of the 2022-12 models of 2023; an entry without a planted month series is counted in all 12 months): "2019", "2023" and ("2019-01", "2019-12")."""
        def row(cutoff, set_kind, first, last, step_id="S2_OPEN_Q4_18", view="h1", group=SIM_GROUP_A, head=PRIMARY, entry="SIMULATED::entry"):
            return {"train_cutoff_month": cutoff, "set_kind": set_kind, "first_month": first, "last_month": last, "step_id": step_id, "view": view, "group": group, "head": head, "entry_key": entry}

        rows = [
            row("2022-12", "Q4", "2023-04", "2025-11", step_id="S7_OPEN_Q4_22"),
            row("2022-12", "Q3", "2023-01", "2026-11", step_id="S8_OPEN_Q3_22"),
            row("2022-12", "Q2", "2020-01", "2029-12", step_id="S6_OPEN_Q2_22"),
            row("2022-12", "Q4", None, None, step_id="S7_OPEN_Q4_22"),
            row("2018-12", "Q4", "2019-03", "2019-11"),
            row("2018-12", "Q4", "2019-02", "2019-12", entry="SIMULATED::other entry"),
            row("2018-12", "Q4", "2019-01", "2019-06", head=COMPANION),
            row("2018-12", "Q4", "2019-05", "2019-07", view="tier1"),
            row("2018-12", "Q4", "2019-05", "2019-08", group=SIM_GROUP_B),
            row("2018-12", "Q4", None, None),
            row("2018-12", "Q2", "2016-01", "2016-12", step_id="S1_OPEN_Q2_18"),
        ]
        summary = {"months_below_reference": rows}
        before = copy.deepcopy(summary)
        self.assertEqual(mod._counted_years_text(summary, "2022-12"), "2023 to 2026")
        self.assertEqual(mod._counted_years_text(summary, "2018-12"), "2019")
        self.assertIsNone(mod._counted_years_text(summary, "2031-12"))
        self.assertEqual(mod._years_note(summary, "2022-12"), " (years 2023 to 2026)")
        self.assertEqual(mod._years_note(summary, "2018-12"), " (years 2019)")
        self.assertEqual(mod._years_note(summary, "2031-12"), "")
        self.assertEqual(mod._primary_slot_months(summary, PRIMARY), ("2019-02", "2019-12"))
        self.assertEqual(mod._primary_slot_months(summary, COMPANION), ("2019-01", "2019-06"))
        self.assertEqual(summary, before)
        without_months = {"months_below_reference": [row("2018-12", "Q4", None, None), row("2018-12", "Q4", "2019-01", None), row("2018-12", "Q2", "2016-01", "2016-12", step_id="S1_OPEN_Q2_18")]}
        self.assertIsNone(mod._counted_years_text(without_months, "2018-12"))
        self.assertEqual(mod._years_note(without_months, "2018-12"), "")
        self.assertIsNone(mod._primary_slot_months(without_months, PRIMARY))
        self.assertIsNone(mod._primary_slot_months({"months_below_reference": []}, PRIMARY))
        self.assertIsNone(mod._counted_years_text({"months_below_reference": []}, "2018-12"))
        _, _, fixture = baseline()
        self.assertEqual((SIM_LABEL_YEAR["Q4_18"], SIM_LABEL_YEAR["Q3_18"], SIM_LABEL_YEAR["Q4_22"], SIM_LABEL_YEAR["Q3_22"]), (2019, 2019, 2023, 2023))
        self.assertEqual(mod._counted_years_text(fixture, "2018-12"), "2019")
        self.assertEqual(mod._counted_years_text(fixture, "2022-12"), "2023")
        self.assertEqual(mod._years_note(fixture, "2022-12"), " (years 2023)")
        for head in mod.HEADS:
            self.assertEqual(mod._primary_slot_months(fixture, head), ("2019-01", "2019-12"))

    # ---- f, g: the consistency checks ---------------------------------------------------------------------------------

    def test_each_of_the_five_older_checks_does_not_pass_when_it_found_nothing_to_check(self):
        """`consistency_checks` called directly with hand-made SIMULATED records. One record and one cell on which each of the five older checks finds something to check and passes (score 0.50 = reference 0.40 + paired gain 0.10 = `m` part 0.20 + `w` part 0.30; effective standard error 0.02 = the larger of 0.02 and 0.015; z = 0.10 / 0.02 = 5; companion spread model with both references at 0.40; one company universe). Then what one check needs is taken away, one check at a time: that check counts 0 items and does not pass, and the four others still pass. With no record and no cell at all, none of the five passes. Planted case that the program before the correction did not meet: with nothing to check, each of the five passed there (seen in a scratch run of 2026-12-21 on the earlier version)."""
        lock = {"python_version": "3.14.10"}

        def paired():
            return {"delta_ipw": 0.10, "se_eff": 0.02, "se_company": 0.02, "se_time_block": 0.015, "z_stat": 5.0}

        def record(**changes):
            rec = {"ipw_score": 0.50, "null_ref": 0.40, "intercept_null": 0.40, "ipw_m": 0.20, "ipw_w": 0.30, "head": COMPANION, "vs_null_ref": paired(), "vs_intercept": paired()}
            rec.update(changes)
            return rec

        cell = {"n_distinct_universes": 1, "null_ref_spread_across_entries": 0.0, "intercept_only_null_spread_across_entries": 0.0, "us_weight_share_spread_across_entries": None, "n_tw": 0, "n_us": 5}

        def passing_of_the_five(records, cells):
            checks = mod.consistency_checks(records, cells, {}, [], lock)
            self.assertEqual(sorted(checks), sorted(EXPECTED_CHECK_NAMES))
            return {name for name in FIVE_OLDER_CHECKS if checks[name]["passes"]}, checks

        passing, checks = passing_of_the_five([record()], {"SIMULATED cell": cell})
        self.assertEqual(passing, set(FIVE_OLDER_CHECKS))
        self.assertEqual([checks[name].get("n_checked", checks[name].get("n_cells")) for name in FIVE_OLDER_CHECKS], [1, 1, 2, 1, 1])
        without_standard_errors = dict(paired(), se_eff=None)
        cases = (
            ("score_minus_null_ref_equals_paired_gain", [record(vs_null_ref=None)], {"SIMULATED cell": cell}),
            ("m_part_plus_w_part_equals_score", [record(ipw_m=None)], {"SIMULATED cell": cell}),
            ("se_eff_is_max_of_the_two_and_z_is_gain_over_se_eff", [record(vs_null_ref=dict(without_standard_errors), vs_intercept=dict(without_standard_errors))], {"SIMULATED cell": cell}),
            ("companion_head_two_references_are_the_same", [record(head=PRIMARY)], {"SIMULATED cell": cell}),
            ("one_company_universe_per_cell", [record()], {}),
        )
        for name, records, cells in cases:
            passing, checks = passing_of_the_five(records, cells)
            self.assertEqual(passing, set(FIVE_OLDER_CHECKS) - {name}, name)
            self.assertEqual(checks[name].get("n_checked", checks[name].get("n_cells")), 0, name)
            self.assertIs(checks[name]["passes"], False, name)
        passing, checks = passing_of_the_five([], {})
        self.assertEqual(passing, set())
        self.assertEqual({name for name, check in checks.items() if check["passes"]}, {INTERPRETER_CHECK})
        # Control: a record that is 0.01 off still fails with something checked (the checks did not become "pass whenever checked").
        passing, checks = passing_of_the_five([record(ipw_m=0.21)], {"SIMULATED cell": cell})
        self.assertEqual(passing, set(FIVE_OLDER_CHECKS) - {"m_part_plus_w_part_equals_score"})
        self.assertEqual(checks["m_part_plus_w_part_equals_score"]["n_checked"], 1)

    def test_ledger_check_compares_the_instants_of_the_time_stamps(self):
        """The ledger check's key `time_stamps_in_the_same_order`, with SIMULATED stamps made by `sim_stamp` from minutes after a made-up midnight in UTC, so that the order of the instants is known by construction and not from a date library. (1) All eight stamps of the form "YYYY-MM-DD HH:MM:SS +ZZZZ", instants rising, one zone: True, and the check passes. (2) Two equal instants, written in two zones so that the later row shows the earlier clock time: True (the instants do not decrease). (3) Clock times that rise through the file while the instants fall, because the lock is written in UTC and the first opening in UTC+8: False, and the check does not pass although the eight events stand in the wanted order in the file. (4) One instant in the middle earlier than the one before, one zone: False, does not pass. (5) A stamp missing, or a stamp of another form (the fixture's "SIMULATED-TIME-02", a "T" between day and clock, no zone, no seconds): a text that begins "not compared", and the check passes exactly when the positions in the file are in order (both ways are tried). (6) Stamps in the wanted order but two rows swapped in the file: True for the stamps, and the check does not pass. Through `build_summary` and SIMULATED ledger files: rising stamps pass with True; a lock stamped 30 minutes after the first opening makes the ledger check the only one that does not pass. The program before the correction had no such key: its record of this check held the events found, the events wanted, `passes` and the times (seen in a scratch run of 2026-12-21 on the earlier version)."""
        zone = 480

        def check(stamps_by_event, events=LEDGER_EVENTS_WANTED):
            result = mod.consistency_checks([], {}, {}, sim_ledger_rows(stamps_by_event, events), {})[LEDGER_CHECK]
            self.assertEqual((result["events_found"], result["events_wanted"]), (8, 8))
            return result["time_stamps_in_the_same_order"], result["passes"]

        rising = [480, 540, 570, 600, 610, 620, 630, 660]
        stamps = {event: sim_stamp(minute, zone) for event, minute in zip(LEDGER_EVENTS_WANTED, rising)}
        self.assertEqual(stamps["STAGE6_ROSTER_LOCKED_V1"], "2031-05-06 16:00:00 +0800")
        self.assertEqual(check(stamps), (True, True))
        # (2) equal instants in two zones: 540 minutes after midnight UTC is 17:00 in UTC+8 and 09:00 in UTC.
        equal = dict(stamps)
        equal["LOCKED_TEST_OPENED_Q4_18"] = sim_stamp(540, 0)
        self.assertEqual((equal["LOCKED_TEST_OPENED_Q2_18"], equal["LOCKED_TEST_OPENED_Q4_18"]), ("2031-05-06 17:00:00 +0800", "2031-05-06 09:00:00 +0000"))
        self.assertEqual(check(equal), (True, True))
        # A later instant with an earlier clock time and an earlier day in the file: still in order.
        later_instant = dict(stamps)
        later_instant["QUADRANT_OPENED_Q3_22"] = sim_stamp(700, -720)
        self.assertEqual(later_instant["QUADRANT_OPENED_Q3_22"], "2031-05-05 23:40:00 -1200")
        self.assertEqual(check(later_instant), (True, True))
        # (3) clock times rise, instants fall.
        falling = dict(stamps)
        falling["STAGE6_ROSTER_LOCKED_V1"] = sim_stamp(480, 0)
        falling["LOCKED_TEST_OPENED_Q2_18"] = sim_stamp(60, zone)
        self.assertEqual((falling["STAGE6_ROSTER_LOCKED_V1"], falling["LOCKED_TEST_OPENED_Q2_18"]), ("2031-05-06 08:00:00 +0000", "2031-05-06 09:00:00 +0800"))
        for event in LEDGER_EVENTS_WANTED[2:]:
            falling[event] = sim_stamp(rising[LEDGER_EVENTS_WANTED.index(event)] - 400, zone)
        clocks = [falling[event].split(" ")[1] for event in LEDGER_EVENTS_WANTED]
        self.assertEqual(clocks, sorted(clocks))
        self.assertEqual(check(falling), (False, False))
        # (4) one instant in the middle earlier than the one before; and the last one earlier than the lock.
        for position, minute in ((4, 590), (7, 100), (1, 479)):
            minutes = list(rising)
            minutes[position] = minute
            self.assertEqual(check({event: sim_stamp(m, zone) for event, m in zip(LEDGER_EVENTS_WANTED, minutes)}), (False, False), str(position))
        # (5) a stamp missing or of another form.
        swapped = list(LEDGER_EVENTS_WANTED)
        swapped[1], swapped[2] = swapped[2], swapped[1]
        other_forms = ("SIMULATED-TIME-02", "2031-05-06T16:00:00+0800", "2031-05-06 16:00:00", "2031-05-06 16:00 +0800", "", "06.05.2031 16:00:00 +0800")
        for form in other_forms + (None,):
            planted = dict(stamps)
            if form is None:
                del planted["QUADRANT_OPENED_Q1_22"]
            else:
                planted["QUADRANT_OPENED_Q1_22"] = form
            for events, positions_in_order in ((LEDGER_EVENTS_WANTED, True), (tuple(swapped), False)):
                text, passes = check(planted, events)
                self.assertIsInstance(text, str, repr(form))
                self.assertTrue(text.startswith("not compared"), repr(form))
                self.assertIs(passes, positions_in_order, repr(form))
        # (6) stamps in the wanted order, rows swapped in the file.
        self.assertEqual(check(stamps, tuple(swapped)), (True, False))

        # Through `build_summary` with SIMULATED ledger files.
        def ledger_text(stamps_by_event):
            lines = ["row\ttimestamp\tevent_type\tnote"]
            for i, event in enumerate(SIM_LEDGER_EVENTS, start=1):
                lines.append("%d\t%s\t%s\tSIMULATED" % (i, stamps_by_event.get(event, sim_stamp(400 + i, zone)), event))
            return "\n".join(lines) + "\n"

        sim = build_sim_inputs()
        sim["ledger_text"] = ledger_text(stamps)
        failing, checks = failing_checks_of(sim)
        self.assertEqual(failing, set())
        self.assertIs(checks[LEDGER_CHECK]["time_stamps_in_the_same_order"], True)
        self.assertEqual(checks[LEDGER_CHECK]["times"], stamps)
        sim = build_sim_inputs()
        sim["ledger_text"] = ledger_text(dict(stamps, STAGE6_ROSTER_LOCKED_V1=sim_stamp(570, zone)))
        failing, checks = failing_checks_of(sim)
        self.assertEqual(failing, {LEDGER_CHECK})
        self.assertIs(checks[LEDGER_CHECK]["time_stamps_in_the_same_order"], False)
        self.assertEqual(checks[LEDGER_CHECK]["events_found"], 8)
        # The fixture's own stamps are not of the form, so they are not compared, and its ledger check passes on the positions.
        _, _, fixture = baseline()
        self.assertTrue(str(fixture["consistency_checks"][LEDGER_CHECK]["time_stamps_in_the_same_order"]).startswith("not compared"))
        self.assertIs(fixture["consistency_checks"][LEDGER_CHECK]["passes"], True)

    def test_ledger_stamp_of_another_form_is_not_compared_also_when_the_date_library_can_read_it(self):
        """The ledger check with seven SIMULATED stamps of the form "YYYY-MM-DD HH:MM:SS +ZZZZ" and one stamp, that of the last opening, of another form that Python's date parsing still accepts: (a) "2031-5-6 8:0:0 +0800" (single digits where the form has two), (b) "2031-05-06 23:00:00 +08:00" (a colon inside the zone), (c) "2031-05-06 23:00:00 Z" (a letter for the zone).

        Expected, from the docstring of `consistency_checks` ("where every time stamp has the form "YYYY-MM-DD HH:MM:SS +ZZZZ", that the stamps follow the same order") and from the text that the check itself writes ("not compared (a stamp is missing or not of the form YYYY-MM-DD HH:MM:SS +ZZZZ)"): each of the three is a stamp of another form, so `time_stamps_in_the_same_order` is a text that begins "not compared", and `passes` follows the positions in the file, which are in order: True.

        Obtained on 2026-12-21 with the corrected program (sha256 beginning b697dbb1): the three stamps are read and compared: (a) gives False and the check does not pass (the stamp is read as 08:00, before the earlier openings); (b) and (c) give True. Cause: the form is tested only by `datetime.datetime.strptime(..., "%Y-%m-%d %H:%M:%S %z")`, which also accepts one-digit fields, "+HH:MM" and "Z". The instants of such stamps are compared correctly; what differs from the stated rule is that a stamp of another form is compared at all, while the paragraph for the write-up asks for exactly HH:MM:SS (`build_writeup_text`).

Since the program's part 6 of 2026-12-21 (sha256 beginning 240c1ee0) the form is checked with a regular expression before the date is read, and this test passes."""
        zone = 480
        stamps = {event: sim_stamp(480 + 10 * i, zone) for i, event in enumerate(LEDGER_EVENTS_WANTED)}
        self.assertEqual(stamps["LOCKED_TEST_OPENED_Q4_22"], "2031-05-06 17:00:00 +0800")
        obtained = {}
        for form in ("2031-5-6 8:0:0 +0800", "2031-05-06 23:00:00 +08:00", "2031-05-06 23:00:00 Z"):
            self.assertIsNone(re.fullmatch(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} [+-]\d{4}", form))
            result = mod.consistency_checks([], {}, {}, sim_ledger_rows(dict(stamps, QUADRANT_OPENED_Q3_22=form)), {})[LEDGER_CHECK]
            obtained[form] = (str(result["time_stamps_in_the_same_order"])[:12], result["passes"])
        for stamp in stamps.values():
            self.assertIsNotNone(re.fullmatch(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} [+-]\d{4}", stamp))
        self.assertEqual(obtained, {form: ("not compared", True) for form in obtained})

    # ---- h: build_leaderboards ----------------------------------------------------------------------------------------

    def test_build_leaderboards_with_a_cell_without_any_paired_gain(self):
        """`build_leaderboards` on hand-made SIMULATED records of five cells. Cell 1: no record has a paired gain against the cell's reference (the comparison missing, None, or without a gain): nothing is raised, the three entries are ranked by score, and gain and `share_of_best_gain_in_cell` are None for each. Cell 2: gains 0.10, 0.05 and none: shares 0.10 / 0.10 = 1 and 0.05 / 0.10 = 0.5, None for the entry without a gain. Cell 3: best gain below zero: every share None (the docstring: None when the best gain is not positive). Cell 4, constant spread: the gains against the intercept-only reference count (0.20 and 0.05: shares 1 and 0.25), not the planted larger gains against `null_ref`. A record on the non-primary Taiwan subset gives no board. Through `build_summary`: SIMULATED inputs in which the three results of one cell (step S3, view h1, US-only group, primary spread model) hold no paired comparison against `null_ref` give a summary and a report, with gain and share None for that cell's three entries, while the same cell under the constant spread keeps its gains. Planted case for the correction: cell 1. In the program before the correction the best gain was taken with `max(...)` over the gains that are not None, without a default, which raises ValueError when there is none; that was read in its code and was not run by this helper."""
        def record(label, entry, score, null_gain="missing", intercept_gain="missing", head=PRIMARY, subset="tw_test_a"):
            rec = {"step_id": "S2_OPEN_Q4_18", "eval_label": label, "view": "h1", "tw_test_subset": subset, "group": SIM_GROUP_A, "head": head, "entry_key": entry, "result_id": entry + "::SIMULATED result", "train_cutoff_month": "2018-12", "input_rule": "SIMULATED_rule", "candidates_include_past_price_inputs": False, "n_params": 10, "feature_count": 3, "ipw_score": score}
            if null_gain != "missing":
                rec["vs_null_ref"] = null_gain
            if intercept_gain != "missing":
                rec["vs_intercept"] = intercept_gain
            return rec

        records = [
            record("SIMULATED_cell_1", "SIMULATED::entry_a", 0.40),
            record("SIMULATED_cell_1", "SIMULATED::entry_b", 0.60, null_gain=None),
            record("SIMULATED_cell_1", "SIMULATED::entry_c", 0.50, null_gain={"delta_ipw": None}, intercept_gain={"delta_ipw": 0.3}),
            record("SIMULATED_cell_2", "SIMULATED::entry_a", 0.55, null_gain={"delta_ipw": 0.05}),
            record("SIMULATED_cell_2", "SIMULATED::entry_b", 0.60, null_gain={"delta_ipw": 0.10}),
            record("SIMULATED_cell_2", "SIMULATED::entry_c", 0.50),
            record("SIMULATED_cell_3", "SIMULATED::entry_a", 0.39, null_gain={"delta_ipw": -0.01}),
            record("SIMULATED_cell_3", "SIMULATED::entry_b", 0.38, null_gain={"delta_ipw": -0.02}),
            record("SIMULATED_cell_4", "SIMULATED::entry_a", 0.45, null_gain={"delta_ipw": 0.9}, intercept_gain={"delta_ipw": 0.05}, head=COMPANION),
            record("SIMULATED_cell_4", "SIMULATED::entry_b", 0.60, null_gain={"delta_ipw": 0.7}, intercept_gain={"delta_ipw": 0.20}, head=COMPANION),
            record("SIMULATED_cell_5", "SIMULATED::entry_a", 0.45, null_gain={"delta_ipw": 0.1}, subset="tw_test_b"),
        ]
        before = copy.deepcopy(records)
        boards = {(board["eval_label"], board["head"]): board for board in mod.build_leaderboards(records, [])}
        self.assertEqual(records, before)
        self.assertEqual(sorted(boards), [("SIMULATED_cell_1", PRIMARY), ("SIMULATED_cell_2", PRIMARY), ("SIMULATED_cell_3", PRIMARY), ("SIMULATED_cell_4", COMPANION)])

        def rows(label, head=PRIMARY):
            return [(e["rank_by_score"], e["entry_key"][-1], e["gain_over_reference"], e["share_of_best_gain_in_cell"]) for e in boards[(label, head)]["entries"]]

        self.assertEqual(rows("SIMULATED_cell_1"), [(1, "b", None, None), (2, "c", None, None), (3, "a", None, None)])
        self.assertEqual(rows("SIMULATED_cell_2"), [(1, "b", 0.10, 1.0), (2, "a", 0.05, 0.5), (3, "c", None, None)])
        self.assertEqual(rows("SIMULATED_cell_3"), [(1, "a", -0.01, None), (2, "b", -0.02, None)])
        self.assertEqual(rows("SIMULATED_cell_4", COMPANION), [(1, "b", 0.20, 1.0), (2, "a", 0.05, 0.25)])
        self.assertEqual((boards[("SIMULATED_cell_1", PRIMARY)]["reference"], boards[("SIMULATED_cell_4", COMPANION)]["reference"]), ("null_ref", "intercept_only_null"))
        # Through `build_summary`.
        sim = build_sim_inputs()
        n_changed = 0
        for result in sim["json"][dict(mod.STEP_SUMMARY_FILES)["S3_OPEN_Q3_18"]]["results"]:
            if result["view"] == "h1" and result["group"] == SIM_GROUP_B:
                result["scale_heads"][PRIMARY]["vs_null_ref_paired"] = None
                n_changed += 1
        self.assertEqual(n_changed, 3)
        _, summary = summary_of(sim)
        found = {board["head"]: board for board in summary["leaderboards"] if (board["step_id"], board["view"], board["group"]) == ("S3_OPEN_Q3_18", "h1", SIM_GROUP_B)}
        self.assertEqual(sorted(found), sorted(mod.HEADS))
        self.assertEqual([(e["gain_over_reference"], e["share_of_best_gain_in_cell"]) for e in found[PRIMARY]["entries"]], [(None, None)] * 3)
        self.assertTrue(all(e["gain_over_reference"] is not None for e in found[COMPANION]["entries"]))
        self.assertEqual([line for line in mod.render_report(summary).split("\n") if line.startswith("## ")], EXPECTED_TOP_HEADINGS)

    # ---- i: main ------------------------------------------------------------------------------------------------------

    def test_existing_json_without_its_time_of_writing_is_other_content(self):
        """`main` with SIMULATED inputs and `--no-figures` in a temporary directory. A first run writes the JSON with the key "generated_at_utc" (the SIMULATED clock's time) and the report. The JSON is then replaced by a file that holds the same summary without that key (written here with `json.dumps` from the parsed file). The file the program writes always holds the key, so this is other content: a plain run returns 2, prints the one line `REFUSED nothing_written outputs_existing_with_other_content=1 <JSON name>` and changes no byte of either file; `--check` returns 0 and prints `CHECK recomputed_equals_saved True` (the comparison leaves the time out) and writes nothing; `--overwrite` returns 0, replaces the JSON, and the new file holds the key with the time of that run and otherwise the same summary. The same three runs for a file in which the key holds null. Control: with the file as the program wrote it, a later plain run changes nothing and keeps the earlier time. The program before the correction took the time to write from the saved file whenever the saved summary equalled the recomputed one, also when the file held no time; that was read in its code and was not run on this case by this helper."""
        sim, _, _ = baseline()
        with tempfile.TemporaryDirectory() as tmp:
            snapshots, stage5_report = write_sim_inputs(tmp, sim)
            argv, out = main_arguments(tmp, snapshots, stage5_report)
            argv = argv + ["--no-figures"]
            self.assertEqual(run_main(argv, clock_year=2001)[0], 0)
            written = json.loads(out["json"].read_text(encoding="utf-8"))
            self.assertEqual(written["generated_at_utc"], "2001-01-02T03:04:05Z")
            without_time = {key: value for key, value in written.items() if key != "generated_at_utc"}
            self.assertEqual(len(without_time), len(written) - 1)
            report_bytes = out["report"].read_bytes()
            listing = sorted(str(p) for p in Path(tmp).rglob("*"))
            for year, planted in ((2002, without_time), (2012, dict(without_time, generated_at_utc=None))):
                other = (json.dumps(planted, sort_keys=True) + "\n").encode("utf-8")
                out["json"].write_bytes(other)
                code, printed = run_main(argv, clock_year=year)
                self.assertEqual((code, printed), (2, "REFUSED nothing_written outputs_existing_with_other_content=1 %s\n" % mod.OUT_JSON_NAME))
                self.assertEqual((out["json"].read_bytes(), out["report"].read_bytes()), (other, report_bytes))
                code, printed = run_main(argv + ["--check"], clock_year=year + 1)
                self.assertEqual((code, printed), (0, "CHECK recomputed_equals_saved True\n"))
                self.assertEqual((out["json"].read_bytes(), out["report"].read_bytes()), (other, report_bytes))
                self.assertEqual(sorted(str(p) for p in Path(tmp).rglob("*")), listing)
                code, printed = run_main(argv + ["--overwrite"], clock_year=year + 2)
                self.assertEqual(code, 0)
                self.assertIn("WROTE_JSON replaced %s" % mod.OUT_JSON_NAME, printed)
                self.assertIn("WROTE_REPORT unchanged %s" % mod.OUT_REPORT_NAME, printed)
                replaced = json.loads(out["json"].read_text(encoding="utf-8"))
                self.assertEqual(replaced["generated_at_utc"], "%d-01-02T03:04:05Z" % (year + 2))
                self.assertEqual({key: value for key, value in replaced.items() if key != "generated_at_utc"}, without_time)
                self.assertEqual(out["report"].read_bytes(), report_bytes)
                kept = out["json"].read_bytes()
                code, printed = run_main(argv, clock_year=year + 3)
                self.assertEqual(code, 0)
                self.assertIn("WROTE_JSON unchanged %s" % mod.OUT_JSON_NAME, printed)
                self.assertEqual(out["json"].read_bytes(), kept)
            self.assertEqual(sorted(str(p) for p in Path(tmp).rglob("*")), listing)

    # ---- j to s: texts of the report ----------------------------------------------------------------------------------

    def test_section_0_primary_result_paragraph_follows_the_kish_count_the_cutoff_and_the_months(self):
        """The paragraph "The primary result" of section 0 with SIMULATED numbers planted into the cell of the primary slot and into the row of counted months of the network with the 8 fixed measures. Kish count against the bar of the summary: below it (11.50, the fixture; 29.99) the paragraph says "below the pre-test bar of 30" and attaches the label "not established for the frame"; at or above it (30.00, 45.00, 300.00) it says that the count reaches the bar and does not attach the label. With a SIMULATED bar of 10 in the summary's parameters the fixture's 11.50 reaches "the pre-test bar of 10". The training cutoff is the cell's (planted: 2031-07). The months are the row's (the fixture: 2019-01 to 2019-11, 11 months; planted: 2031-02 to 2031-09, 8 months); for a row without counted months the paragraph names no months, says "each prediction made for the following month", and holds no "None". Planted cases that the program before the correction did not meet: 45.00 was called "below the pre-test bar of 30". Adapted on 2026-12-21 by helper `general-purpose` (Claude Opus 5.5, effort xhigh), standing in for `program-writer`, to the program's correction of the number of months (function `_months_of_the_cell_text`): the fixture's row has 11 counted months and 1 month without a published monthly value, so the paragraph names "12 months (11 with a published monthly value)" and calls 2019-01 and 2019-11 "the first and the last month with a published monthly value"; with the planted 8 counted months it names "9 months (8 with a published monthly value)", and with 0 counted months "1 month (0 with a published monthly value)"; the planted 8 months with the months without a value set to 0 keep the earlier wording, "8 months." and no note after the range."""
        start = "**The primary result** (the comparison fixed before the test)"
        below = "Its Kish effective company count is %s, below the pre-test bar of 30, so every statement about it carries the label \"not established for the frame\""
        reaches = "Its Kish effective company count is %s, which reaches the pre-test bar of 30 for statements about the frame"
        for kish, is_below in ((11.5, True), (29.99, True), (30.0, False), (45.0, False), (300.0, False)):
            summary = planted_summary()
            primary_cell_of(summary, PRIMARY)["n_eff_kish"] = kish
            paragraph = line_starting(mod._render_short_answers(summary), start)
            number = "%.2f" % kish
            self.assertEqual(below % number in paragraph, is_below, number)
            self.assertEqual(reaches % number in paragraph, not is_below, number)
            self.assertEqual("not established for the frame" in paragraph, is_below, number)
            self.assertEqual("below the pre-test bar" in paragraph, is_below, number)
        summary = planted_summary()
        summary["parameters"]["n_eff_min_for_frame"] = 10.0
        paragraph = line_starting(mod._render_short_answers(summary), start)
        self.assertIn("Its Kish effective company count is 11.50, which reaches the pre-test bar of 10 for statements about the frame", paragraph)
        self.assertNotIn("not established for the frame", paragraph)
        # The training cutoff comes from the cell.
        paragraph = line_starting(mod._render_short_answers(planted_summary()), start)
        self.assertIn("predictions made in 2019-01 to 2019-11 (the first and the last month with a published monthly value), each for the following month; models frozen on data up to 2018-12; Taiwan and US pooled.", paragraph)
        self.assertIn("It holds 46 companies (40 Taiwan + 6 US), 552 company-months and 12 months (11 with a published monthly value).", paragraph)
        summary = planted_summary()
        primary_cell_of(summary, PRIMARY)["model_cutoff"] = "2031-07"
        paragraph = line_starting(mod._render_short_answers(summary), start)
        self.assertIn("models frozen on data up to 2031-07; Taiwan and US pooled.", paragraph)
        self.assertNotIn("2018-12", paragraph)
        # The months come from the row of counted months.
        summary = planted_summary()
        months_row_of(summary, PRIMARY).update({"first_month": "2031-02", "last_month": "2031-09", "n_months": 8})
        paragraph = line_starting(mod._render_short_answers(summary), start)
        self.assertIn("predictions made in 2031-02 to 2031-09 (the first and the last month with a published monthly value), each for the following month;", paragraph)
        self.assertIn("552 company-months and 9 months (8 with a published monthly value).", paragraph)
        self.assertNotIn("2019", paragraph)
        months_row_of(summary, PRIMARY)["n_months_without_a_published_value"] = 0
        paragraph = line_starting(mod._render_short_answers(summary), start)
        self.assertIn("predictions made in 2031-02 to 2031-09, each for the following month;", paragraph)
        self.assertIn("552 company-months and 8 months.", paragraph)
        self.assertNotIn("published monthly value", paragraph)
        summary = planted_summary()
        months_row_of(summary, PRIMARY).update({"first_month": None, "last_month": None, "n_months": 0, "n_months_below_reference": 0, "share_below_reference": None, "wilson95_low": None, "wilson95_high": None})
        paragraph = line_starting(mod._render_short_answers(summary), start)
        self.assertIn("which no model was fitted on; each prediction made for the following month; models frozen on data up to 2018-12;", paragraph)
        self.assertIn("552 company-months and 1 month (0 with a published monthly value).", paragraph)
        self.assertNotIn("None", paragraph)
        self.assertNotIn("predictions made in", paragraph)
        self.assertNotIn("2019", paragraph)

    def test_section_2_2_sentence_on_shrinking_follows_the_models_with_the_largest_penalty(self):
        """Section 2.2 with SIMULATED flags of the constant predictor and SIMULATED weight penalties planted into the inventory. The fixture: 20 frozen models of the student's network (5 of the 6 roster entries x 2 views x 2 cutoffs), 2 of them with the largest penalty (10.00), both constant predictors: the conclusion is drawn for "these models". One of the two no longer constant: for "the 1 of them that predict a constant". A third model given the largest penalty and not constant (2 of 3 constant): for "the 2 of them that predict a constant". Neither of the two constant, with a constant predictor elsewhere in the roster: the counts are given and no conclusion on shrinking is written. Planted case that the program before the correction did not meet: with 0 of the 2 models constant it still wrote "So for these models ..." (seen on 2026-12-21); for the cases with 1 of 2 and 2 of 3 the same was read in its code and not run."""
        conclusion = " So for %s the inner validation on the training data preferred shrinking the network to a constant over using the inputs."
        largest = {(FIXED14, "tier1", "2018-12"), (NON_PRICE_B, "tier1", "2018-12")}

        def text_with(constant, also_largest=()):
            summary = planted_summary()
            self.assertEqual(len([r for r in summary["inventory"] if r["entry_key"].endswith("cell46_tanh_128")]), 5 * len(VIEWS) * 2)
            for row in summary["inventory"]:
                key = (row["entry_key"], row["view"], row["train_cutoff_month"])
                row["predictions_constant_on_training_rows"] = key in constant
                if key in also_largest:
                    row["best_hparams"]["l2_weight_decay"] = 10.0
            return lines_text(mod._render_models(summary))

        cases = (
            (largest, (), "for 2 of the 20 frozen models of the student's network, the largest value chosen for that network, and 2 of those 2 are constant predictors (of the 2 constant predictors, 2 are models of the student's network).", "these models"),
            ({(FIXED14, "tier1", "2018-12")}, (), "for 2 of the 20 frozen models of the student's network, the largest value chosen for that network, and 1 of those 2 are constant predictors (of the 1 constant predictors, 1 are models of the student's network).", "the 1 of them that predict a constant"),
            (largest, ((FIXED8, "h1", "2018-12"),), "for 3 of the 20 frozen models of the student's network, the largest value chosen for that network, and 2 of those 3 are constant predictors (of the 2 constant predictors, 2 are models of the student's network).", "the 2 of them that predict a constant"),
            (largest | {(FIXED8, "h1", "2022-12")}, (), "for 2 of the 20 frozen models of the student's network, the largest value chosen for that network, and 2 of those 2 are constant predictors (of the 3 constant predictors, 3 are models of the student's network).", "these models"),
            ({(PAST_PRICE_B, "h1", "2018-12")}, (), "for 2 of the 20 frozen models of the student's network, the largest value chosen for that network, and 0 of those 2 are constant predictors (of the 1 constant predictors, 0 are models of the student's network).", None),
            ({(FIXED8, "h1", "2018-12")}, (), "for 2 of the 20 frozen models of the student's network, the largest value chosen for that network, and 0 of those 2 are constant predictors (of the 1 constant predictors, 1 are models of the student's network).", None),
        )
        for constant, also_largest, counts, subject in cases:
            text = text_with(constant, also_largest)
            label = str((sorted(constant), also_largest))
            self.assertIn("chose the weight penalty `l2_weight_decay` = 10.00 " + counts, text, label)
            self.assertEqual("preferred shrinking the network to a constant" in text, subject is not None, label)
            if subject is not None:
                self.assertIn(counts + conclusion % subject, text, label)
            self.assertEqual("So for these models" in text, subject == "these models", label)

    def test_section_3_rows_on_the_frame_and_on_the_two_cutoffs_follow_the_summary(self):
        """Section 3 with planted SIMULATED numbers. Last row of the table, from the Kish counts of the 16 cells of new companies against the bar of 30: all 16 below (the fixture) gives "every cell"; 3 cells at 45.0, and 1 cell at exactly 30.0, give "13 of the 16 cells" and "15 of the 16 cells"; all 16 at 45.0 give "no cell of new companies in this test lies below that count"; cells that are not cells of new companies (training companies, companion spread model) at 45.0 change nothing. Row on the two cutoffs: the years of the rows after 2022-12 and after 2018-12 are those of the summary's counted months (the fixture: 2023 and 2019; planted: 2023 to 2026 and 2019 to 2022), and no year is written for a cutoff without counted months; it says "Steps S7 and S8 score both on the same rows" and "row-key hashes equal: section 9" when the check of the row-key hashes passes, and, since the program's part 6 and the main conversation's later edit of 2026-12-21, "Steps S7 and S8 are meant to score both on the same rows" and "the check of the row-key hashes in section 9 does not pass, so it is not confirmed that the rows are the same" when it does not (planted in the summary, and through `build_summary` with one SIMULATED row-key string changed). Planted case that the program before the correction did not meet: "every cell" with no cell below the bar."""
        def new_cells_of(summary):
            return [c for c in summary["cells"] if c["set_kind"] in ("Q2", "Q4") and c["tw_test_subset"] == "tw_test_a" and c["head"] == PRIMARY and c["step_id"] in mod.BASE_STEPS]

        sentence = "Too few effective companies to generalize to all listed companies; %s."
        every = "this holds for every cell of new companies in this test"
        none_below = "no cell of new companies in this test lies below that count"
        for n_raised, kish, expected in ((0, 45.0, every), (3, 45.0, "this holds for 13 of the 16 cells of new companies in this test"), (1, 30.0, "this holds for 15 of the 16 cells of new companies in this test"), (15, 31.0, "this holds for 1 of the 16 cells of new companies in this test"), (16, 45.0, none_below), (16, 30.0, none_below)):
            summary = planted_summary()
            cells = new_cells_of(summary)
            self.assertEqual(len(cells), 16)
            for cell in cells[:n_raised]:
                cell["n_eff_kish"] = kish
            text = lines_text(mod._render_comparability(summary))
            self.assertIn(sentence % expected, text, str((n_raised, kish)))
            self.assertEqual(every in text, expected == every, str((n_raised, kish)))
            self.assertEqual(none_below in text, expected == none_below, str((n_raised, kish)))
        summary = planted_summary()
        for cell in summary["cells"]:
            if cell["set_kind"] == "Q3" or cell["head"] == COMPANION:
                cell["n_eff_kish"] = 45.0
        self.assertIn(sentence % every, lines_text(mod._render_comparability(summary)))
        # The row on the two cutoffs.
        row = "Steps S7 and S8 %s both on the same rows after 2022-12%s; %s. Scores of the 2018 model on its rows after 2018-12%s are not comparable with scores of the 2022 model on the rows after 2022-12."
        equal, not_passing = "row-key hashes equal: section 9", "the check of the row-key hashes in section 9 does not pass, so it is not confirmed that the rows are the same"
        text = lines_text(mod._render_comparability(planted_summary()))
        self.assertIn(row % ("score", " (years 2023)", equal, " (years 2019)"), text)
        summary = planted_summary()
        self.assertEqual(plant_counted_months(summary, "2022-12", "2023-01", "2026-11"), 48)
        self.assertEqual(plant_counted_months(summary, "2018-12", "2019-01", "2022-12"), 48)
        self.assertIn(row % ("score", " (years 2023 to 2026)", equal, " (years 2019 to 2022)"), lines_text(mod._render_comparability(summary)))
        summary = planted_summary()
        plant_counted_months(summary, "2022-12", None, None)
        self.assertIn(row % ("score", "", equal, " (years 2019)"), lines_text(mod._render_comparability(summary)))
        plant_counted_months(summary, "2018-12", None, None)
        text = lines_text(mod._render_comparability(summary))
        self.assertIn(row % ("score", "", equal, ""), text)
        self.assertNotIn("(years", text)
        summary = planted_summary()
        summary["consistency_checks"]["rows_of_the_2018_model_slices_equal_rows_of_the_2022_variant_sets"]["passes"] = False
        text = lines_text(mod._render_comparability(summary))
        self.assertIn(row % ("are meant to score", " (years 2023)", not_passing, " (years 2019)"), text)
        self.assertNotIn("row-key hashes equal", text)
        self.assertNotIn("Steps S7 and S8 score both", text)
        sim = build_sim_inputs()
        sim["json"][dict(mod.STEP_SUMMARY_FILES)["S7_OPEN_Q4_22"]]["evaluation_sets"][0]["row_keys_sha256"] = "SIMULATED_ROW_KEYS_OTHER"
        _, summary = summary_of(sim)
        text = lines_text(mod._render_comparability(summary))
        self.assertIn(row % ("are meant to score", " (years 2023)", not_passing, " (years 2019)"), text)
        self.assertNotIn("row-key hashes equal", text)
        self.assertNotIn("Steps S7 and S8 score both", text)

    def test_section_4_time_blocks_and_the_line_of_the_primary_result_follow_the_summary(self):
        """Section 4 with planted SIMULATED numbers. The paragraph on the method names the numbers of time blocks of the summary and the degrees of freedom derived from them, one less than each (hand calculation: 5 gives 4, 7 gives 6, 12 gives 11, 3 gives 2): one number of blocks; two; three; and none, where the paragraph names no number at all. No other number of blocks stands in the section's prose. Through `build_summary` with SIMULATED inputs in which step S3 rests on 12 blocks and the other steps on 5: "5 or 12 blocks of months" and "5 or 12 blocks, so 4 or 11". The bold line of the primary result under each spread model gives the first and the last counted month of the primary slot under that spread model and the training cutoff of that cell (the fixture: 2019-01 to 2019-12 and 2018-12; planted for the primary spread model only: 2031-02 to 2031-09 and 2030-12, while the line of the constant spread keeps the fixture's); without counted months it names no months and holds no "None". Planted cases that the program before the correction did not meet: it wrote "5 blocks, so 4" and "2019 to 2026" whatever the summary held."""
        between = "one from the spread between companies, one from the spread between %s."
        degrees = "(company standard error: the effective number of weighted terms minus 1; time-block standard error: %s), and the less certain of the two is reported."
        cases = (
            ([5], "5 blocks of months", "5 blocks, so 4"),
            ([7], "7 blocks of months", "7 blocks, so 6"),
            ([5, 7], "5 or 7 blocks of months", "5 or 7 blocks, so 4 or 6"),
            ([12, 3, 5], "3 or 5 or 12 blocks of months", "3 or 5 or 12 blocks, so 2 or 4 or 11"),
            ([], "blocks of months", "the number of blocks minus 1"),
        )
        for numbers, blocks_text, degrees_text in cases:
            summary = planted_summary()
            plant_time_blocks(summary, numbers)
            paragraph = line_starting(mod._render_scores(summary), "How the uncertainty is computed")
            self.assertIn(between % blocks_text, paragraph, str(numbers))
            self.assertIn(degrees % degrees_text, paragraph, str(numbers))
            named = {int(n) for group in re.findall(r"((?:\d+ or )*\d+) blocks", paragraph) for n in group.split(" or ")}
            self.assertEqual(sorted(named), sorted(numbers), str(numbers))
        summary = self.summary_with_12_blocks_in_step_s3()
        paragraph = line_starting(mod._render_scores(summary), "How the uncertainty is computed")
        self.assertIn(between % "5 or 12 blocks of months", paragraph)
        self.assertIn(degrees % "5 or 12 blocks, so 4 or 11", paragraph)
        # The bold line of the primary result, one per spread model.
        start = "**The primary result: new companies, "
        lines = [line for line in mod._render_scores(planted_summary()) if line.startswith(start)]
        self.assertEqual(len(lines), 2)
        for line in lines:
            self.assertTrue(line.startswith(start + "predictions made from 2019-01 to 2019-12, each for the following month, models frozen at 2018-12, Taiwan + US. Spread model: "))
        summary = planted_summary()
        n_planted = 0
        for row in summary["months_below_reference"]:
            if (row["step_id"], row["view"], row["group"], row["head"]) == ("S2_OPEN_Q4_18", "h1", SIM_GROUP_A, PRIMARY):
                row["first_month"], row["last_month"] = ("2031-02", "2031-08") if row["entry_key"] == FIXED8 else ("2031-03", "2031-09")
                n_planted += 1
        self.assertEqual(n_planted, 3)
        primary_cell_of(summary, PRIMARY)["model_cutoff"] = "2030-12"
        lines = [line for line in mod._render_scores(summary) if line.startswith(start)]
        self.assertEqual(len(lines), 2)
        self.assertTrue(lines[0].startswith(start + "predictions made from 2031-02 to 2031-09, each for the following month, models frozen at 2030-12, Taiwan + US. Spread model: primary spread model"))
        self.assertTrue(lines[1].startswith(start + "predictions made from 2019-01 to 2019-12, each for the following month, models frozen at 2018-12, Taiwan + US. Spread model: constant spread"))
        summary = planted_summary()
        for row in summary["months_below_reference"]:
            if (row["step_id"], row["view"], row["group"]) == ("S2_OPEN_Q4_18", "h1", SIM_GROUP_A):
                row["first_month"], row["last_month"] = None, None
        lines = [line for line in mod._render_scores(summary) if line.startswith(start)]
        self.assertEqual(len(lines), 2)
        for line in lines:
            self.assertTrue(line.startswith(start + "each prediction made for the following month, models frozen at 2018-12, Taiwan + US. Spread model: "))
            self.assertNotIn("None", line)
            self.assertNotIn("predictions made from", line)

    def test_years_of_the_rows_after_2022_12_in_sections_4_2_5_1_and_6_4_follow_the_summary(self):
        """Three sentences that speak of "the rows after 2022-12": the note under the table of all cells (section 4.2), the line above the table of the 2018-12 models on those rows (section 5.1), and the line above the table of the models fitted again (section 6.4). Each gives the years of the summary's counted months of the later-years sets of the 2022-12 models in parentheses: "(years 2023)" on the fixture, whose SIMULATED months of those sets all lie in 2023; "(years 2023 to 2026)" with SIMULATED months planted from 2023-01 to 2026-11; "(years 2031)" with SIMULATED months of 2031; and no parentheses and no year when no such row has counted months. Planted months of the 2018-12 models change none of the three. Planted case that the program before the correction did not meet: no sentence of the fixture's report may name the years "2023 to 2026" or "2019 to 2026", which stood there as fixed words; the whole report is searched."""
        sentences = (
            (mod._render_scores, "The sets named `..._rows_of_...` are the rows after 2022-12%s of a set of the first cutoff, scored with the models frozen at 2018-12.)"),
            (mod._render_guesses, "The 2018-12 models on the rows after 2022-12%s alone (slices of the sets above, so no new evidence;"),
            (mod._render_model_checks, "on identical rows after 2022-12%s, one month ahead, primary Taiwan subset:"),
        )
        cases = ((None, " (years 2023)"), (("2023-01", "2026-11"), " (years 2023 to 2026)"), (("2031-02", "2031-10"), " (years 2031)"), ((None, None), ""))
        for planted, note in cases:
            summary = planted_summary()
            if planted is not None:
                self.assertEqual(plant_counted_months(summary, "2022-12", *planted), 48)
            self.assertEqual(plant_counted_months(summary, "2018-12", "2019-01", "2021-12"), 48)
            for render, sentence in sentences:
                text = lines_text(render(summary))
                self.assertEqual(text.count(sentence % note), 1, "%s %r" % (render.__name__, note))
        report = mod.render_report(baseline()[2])
        for fixed_words in ("2023 to 2026", "2019 to 2026", "2019 or 2023 to 2026"):
            self.assertNotIn(fixed_words, report)
        self.assertEqual(sorted(set(re.findall(r"\(years [^)]*\)", report))), ["(years 2019)", "(years 2023)"])

    def test_section_5_2_number_of_entries_months_and_sizes_of_the_fixed_sets(self):
        """Section 5.2 with planted SIMULATED rows. The line above the first table gives the number of entries that have rows of counted months on the primary slot (the fixture: 3; with the rows of one entry removed: 2; with rows of a SIMULATED fourth entry added: 4) and the first and last counted month of the slot under the primary spread model (the fixture: 2019-01 to 2019-12; planted: 2031-02 to 2031-09); without counted months it names no months and holds no "None". The table under it has two rows per entry. The sentence on what would decide the guess gives the sizes of the two fixed sets of measures from the program's constants: 8 and 14 as the constants stand (asserted on the constants: 8 features, and 14 together with the 6 added for the US variant), and, with the two constants replaced by SIMULATED sets of 9 and of 4 further names for the duration of a call, "among 9 or 13 measures"; with 3 further names of which 1 is also in the first set, "among 9 or 11 measures". Planted cases that the program before the correction did not meet: "All six entries" above a table of 3 entries, and "among 8 or 14 measures" as fixed words."""
        def slot_rows(summary):
            return [r for r in summary["months_below_reference"] if (r["step_id"], r["view"], r["group"]) == ("S2_OPEN_Q4_18", "h1", SIM_GROUP_A)]

        def line_and_table_rows(summary):
            lines = mod._render_guesses(summary)
            line = line_starting(lines, "Entries on the primary result: ")
            table = lines[lines.index(line) + 2]
            self.assertTrue(table.startswith("| Entry | Reference | Months counted | Months below the reference | Share | 95% interval of the share |"))
            return line, len(table.split("\n")) - 2

        self.assertEqual(sorted({r["entry_key"] for r in slot_rows(baseline()[2])}), sorted([FIXED8, PAST_PRICE_A, NON_PRICE_A]))
        self.assertEqual(line_and_table_rows(planted_summary()), ("Entries on the primary result: 3 (predictions made from 2019-01 to 2019-12, each for the following month; new companies, Taiwan + US):", 6))
        summary = planted_summary()
        summary["months_below_reference"] = [r for r in summary["months_below_reference"] if (r["step_id"], r["view"], r["group"], r["entry_key"]) != ("S2_OPEN_Q4_18", "h1", SIM_GROUP_A, NON_PRICE_A)]
        self.assertEqual(line_and_table_rows(summary), ("Entries on the primary result: 2 (predictions made from 2019-01 to 2019-12, each for the following month; new companies, Taiwan + US):", 4))
        summary = planted_summary()
        for row in [r for r in slot_rows(summary) if r["entry_key"] == NON_PRICE_A]:
            summary["months_below_reference"].append(dict(copy.deepcopy(row), entry_key="SIMULATED::fourth_entry"))
        self.assertEqual(line_and_table_rows(summary), ("Entries on the primary result: 4 (predictions made from 2019-01 to 2019-12, each for the following month; new companies, Taiwan + US):", 8))
        summary = planted_summary()
        for row in slot_rows(summary):
            if row["head"] == PRIMARY:
                row["first_month"], row["last_month"] = "2031-02", "2031-09"
        self.assertEqual(line_and_table_rows(summary)[0], "Entries on the primary result: 3 (predictions made from 2031-02 to 2031-09, each for the following month; new companies, Taiwan + US):")
        summary = planted_summary()
        for row in slot_rows(summary):
            row["first_month"], row["last_month"] = None, None
        self.assertEqual(line_and_table_rows(summary)[0], "Entries on the primary result: 3 (new companies, Taiwan + US):")
        report = mod.render_report(baseline()[2])
        self.assertNotIn("All six entries", report)
        self.assertNotIn("six entries", report)
        # The sizes of the two fixed sets of measures.
        among = "reach by chance (among %d or %d measures, one can look useful or correlated in a month by chance alone)."
        self.assertEqual((len(mod.FIXED8_FEATURES), len(mod.FIXED14_EXTRA_FEATURES), len(mod.FIXED8_FEATURES | mod.FIXED14_EXTRA_FEATURES)), (8, 6, 14))
        _, _, fixture = baseline()
        self.assertIn(among % (8, 14), lines_text(mod._render_guesses(fixture)))
        first = frozenset("SIMULATED_measure_%d" % i for i in range(9))
        for extra, sizes in ((frozenset("SIMULATED_further_measure_%d" % i for i in range(4)), (9, 13)), (frozenset(["SIMULATED_measure_0", "SIMULATED_further_measure_1", "SIMULATED_further_measure_2"]), (9, 11))):
            with mock.patch.object(mod, "FIXED8_FEATURES", first), mock.patch.object(mod, "FIXED14_EXTRA_FEATURES", extra):
                text = lines_text(mod._render_guesses(fixture))
            self.assertIn(among % sizes, text)
            self.assertNotIn("among 8 or 14 measures", text)
        self.assertIn(among % (8, 14), lines_text(mod._render_guesses(fixture)))

    def test_heading_5_3_gives_the_number_of_families_of_the_summary_or_none(self):
        """The heading of section 5.3 with a SIMULATED number of measure families planted into the scorecard of the summary: 8 (the fixture), 24, 11 and 1 stand in the heading as planted; with no number in the summary (None, or the key missing) the heading names no number: "### 5.3 Guess: the Yes/No prior over measure families (training data only)". Exactly one line of the section begins "### 5.3". Planted case that the program before the correction did not meet: it wrote 24 whatever the summary held."""
        for total in (8, 24, 11, 1, None, "missing"):
            summary = planted_summary()
            card = summary["pretest_family_prior_scorecard_training_data_only"]
            if total == "missing":
                del card["total_families"]
            else:
                card["total_families"] = total
            heading = line_starting(mod._render_guesses(summary), "### 5.3")
            if total in (None, "missing"):
                self.assertEqual(heading, "### 5.3 Guess: the Yes/No prior over measure families (training data only)")
                self.assertIsNone(re.search(r"\d", heading[len("### 5.3"):]))
            else:
                self.assertEqual(heading, "### 5.3 Guess: the Yes/No prior over %d measure families (training data only)" % total)

    def test_section_6_2_sentence_on_the_two_parts_of_the_gain_both_ways(self):
        """Section 6.2 with SIMULATED parts of the gain of the network with past-price inputs on the primary slot (`w`: from the width of the range; `m`: from where the range lies). The section says that the gain "lies in the width of the range ... and not in where the range lies" exactly when the `w` part is above zero and the `m` part is not (planted: +0.1100 and -0.0070, the fixture; +0.0500 and exactly 0; +0.0001 and -0.2000); in every other case (the `m` part above zero; the `w` part zero or below; a part missing) it gives the two parts without that reading. The planted numbers stand in the sentence with four decimals. Planted case that the program before the correction did not meet: `w` -0.0200 and `m` +0.0300 were called a gain that lies in the width."""
        width = "The gain of that last entry lies in the width of the range (`w`: %s) and not in where the range lies (`m`: %s)."
        parts = "The two parts of that last entry's gain are: width of the range (`w`) %s, place of the range (`m`) %s."

        def signed(value):
            return "n/a" if value is None else "%+.4f" % value

        cases = ((0.11, -0.007, True), (0.05, 0.0, True), (0.0001, -0.2, True), (-0.02, 0.03, False), (0.05, 0.03, False), (0.0, -0.01, False), (-0.01, -0.02, False), (None, -0.01, False), (0.05, None, False))
        for w_part, m_part, from_width_only in cases:
            summary = planted_summary()
            entry = board_entry_of(summary, PRIMARY, PAST_PRICE_A)
            entry["gain_w_part_primary_head"], entry["gain_m_part_primary_head"] = w_part, m_part
            text = lines_text(mod._render_model_checks(summary))
            numbers = (signed(w_part), signed(m_part))
            label = str((w_part, m_part))
            self.assertEqual(width % numbers in text, from_width_only, label)
            self.assertEqual(parts % numbers in text, not from_width_only, label)
            self.assertEqual("lies in the width of the range" in text, from_width_only, label)
            self.assertEqual("The two parts of that last entry's gain are" in text, not from_width_only, label)

    def test_section_8_paragraph_on_the_us_companies_follows_weights_and_counts(self):
        """The item of section 8 on the US companies with SIMULATED numbers planted into the 8 Taiwan + US cells of new companies (and, for "every cell", other numbers in one of them). Each case states by hand what the planted numbers carry. Heading "The pooled result is mostly a US result" only when the US share of the weight is above 50% in every such cell (70% everywhere: yes; 70% with one cell at exactly 50%: no; 70% with one cell at 50.1%: yes; 5% and 40% everywhere: no), otherwise "Weight of the US companies in the pooled result". The sentence that the US companies decide a pooled gain although they are the smaller part of the companies: only under that heading and only when the US companies are fewer than the Taiwan companies in every such cell (6 against 40: yes; 60 against 40: no; one cell with 40 against 40: no). The clause that each US company stands for more undrawn companies: only when a US company's weight exceeds a Taiwan company's in every such cell, that is share / US companies > (1 - share) / Taiwan companies (0.7 / 6 > 0.3 / 40: yes; 0.7 / 60 > 0.3 / 40: yes; 0.55 / 60 < 0.45 / 40: no; 0.05 / 60 < 0.95 / 40: no; 0.4 / 6 > 0.6 / 40: yes; one cell with 0.7 / 100 < 0.3 / 40: no). Equal ends of a range are written once ("6 of them", "70.0% of the weight"), unequal ends as a range ("6 to 40 of them", "50.0% to 70.0%"). Planted case that the program before the correction did not meet: with 60 US and 40 Taiwan companies and a US share of 5% it wrote "mostly a US result" and "most companies in the data are Taiwanese"."""
        mostly, weight = "- **The pooled result is mostly a US result.** ", "- **Weight of the US companies in the pooled result.** "
        numbers = "In the Taiwan + US cells of new companies the US companies (%s of them, beside %s Taiwan companies) carry %s of the weight%s."
        undrawn = ", because each of them stands for more undrawn companies than a Taiwan company does (a company's weight is one over its probability of being drawn)"
        decided = " A pooled gain is therefore decided mostly by the US companies, although they are the smaller part of the companies of these cells."
        cases = (
            # every cell: (US share, US companies, Taiwan companies); one cell or None; heading mostly; sentence "decided"; clause "undrawn"; the three texts
            ((0.7, 6, 40), None, True, True, True, ("6", "40", "70.0%")),
            ((0.7, 6, 40), (0.5, 6, 40), False, False, True, ("6", "40", "50.0% to 70.0%")),
            ((0.7, 6, 40), (0.501, 6, 40), True, True, True, ("6", "40", "50.1% to 70.0%")),
            ((0.7, 60, 40), None, True, False, True, ("60", "40", "70.0%")),
            ((0.55, 60, 40), None, True, False, False, ("60", "40", "55.0%")),
            ((0.7, 6, 40), (0.7, 40, 40), True, False, True, ("6 to 40", "40", "70.0%")),
            ((0.7, 6, 40), (0.7, 100, 40), True, False, False, ("6 to 100", "40", "70.0%")),
            ((0.7, 6, 40), (0.7, 6, 90), True, True, True, ("6", "40 to 90", "70.0%")),
            ((0.05, 60, 40), None, False, False, False, ("60", "40", "5.0%")),
            ((0.4, 6, 40), None, False, False, True, ("6", "40", "40.0%")),
        )
        for every_cell, one_cell, is_mostly, is_decided, is_undrawn, (us_text, tw_text, share_text) in cases:
            summary = planted_summary()
            pooled = [c for c in summary["cells"] if c["group"] == SIM_GROUP_A and c["set_kind"] in ("Q2", "Q4") and c["tw_test_subset"] == "tw_test_a" and c["head"] == PRIMARY and c["step_id"] in mod.BASE_STEPS]
            self.assertEqual(len(pooled), 8)
            for i, cell in enumerate(pooled):
                share, n_us, n_tw = one_cell if (one_cell is not None and i == 3) else every_cell
                cell.update({"us_weight_share": share, "n_us": n_us, "n_tw": n_tw, "n_companies": n_us + n_tw})
            lines = mod._render_limits(summary)
            label = str((every_cell, one_cell))
            item = line_starting(lines, mostly if is_mostly else weight)
            self.assertEqual(len([line for line in lines if line.startswith(mostly) or line.startswith(weight)]), 1, label)
            expected = (mostly if is_mostly else weight) + numbers % (us_text, tw_text, share_text, undrawn if is_undrawn else "") + (decided if is_decided else "")
            self.assertEqual(item, expected, label)
            text = lines_text(lines)
            self.assertEqual("mostly a US result" in text, is_mostly, label)
            self.assertEqual("decided mostly by the US companies" in text, is_decided, label)
            self.assertEqual("undrawn" in text, is_undrawn, label)
            self.assertNotIn("most companies in the data are Taiwanese", text, label)
        # No pooled cell of new companies with a US share: no such item at all.
        summary = planted_summary()
        for cell in summary["cells"]:
            if cell["group"] == SIM_GROUP_A:
                cell["us_weight_share"] = None
        text = lines_text(mod._render_limits(summary))
        self.assertNotIn("mostly a US result", text)
        self.assertNotIn("Weight of the US companies", text)

    def test_section_8_writes_a_range_once_when_both_of_its_ends_print_alike(self):
        """Section 8 on the summary of the fixture as `build_summary` computes it. The fixture gives every Taiwan + US cell a SIMULATED US share of the weight of 0.7; the program recovers the share of each cell from three saved scores, so the 8 recovered shares differ from each other in the 16th digit (between 0.6999999999999996 and 0.7, asserted here) and every one of them prints as "70.0%".

        Expected (the brief of 2026-12-21 for the corrected text: "equal ends of a range are written once"): "carry 70.0% of the weight".

        Obtained on 2026-12-21 with the corrected program (sha256 beginning b697dbb1): "carry 70.0% to 70.0% of the weight". Cause: `_range_text` writes one value only when the smallest and the largest value are equal as numbers; it compares the numbers and not the texts that `fmt` makes of them, so two ends that print alike are both written. The same holds wherever `_range_text` is called with a format of few digits. With shares that are exactly equal the range is written once (`test_section_8_paragraph_on_the_us_companies_follows_weights_and_counts`).

Since the program's part 6 of 2026-12-21 (sha256 beginning 240c1ee0) `_range_text` compares the texts of the two ends, and this test passes."""
        _, _, summary = baseline()
        shares = [c["us_weight_share"] for c in mod._cells_of_new_companies(summary)[0] if c["group"] == SIM_GROUP_A]
        self.assertEqual(len(shares), 8)
        self.assertGreater(max(shares) - min(shares), 0.0)
        self.assertLess(max(shares) - min(shares), 1e-12)
        self.assertEqual({"%.1f%%" % (100.0 * share) for share in shares}, {"70.0%"})
        text = lines_text(mod._render_limits(summary))
        self.assertIn("the US companies (6 of them, beside 40 Taiwan companies) carry 70.0% ", text)
        self.assertNotIn("70.0% to 70.0%", text)
        self.assertIn("carry 70.0% of the weight", text)

    def test_section_8_years_and_numbers_of_time_blocks_follow_the_summary(self):
        """Two items of section 8 with planted SIMULATED numbers. "One stretch of history" names, in parentheses, the years of the counted months of the later-years sets of the 2018-12 models and of the 2022-12 models, joined by "or" (the fixture: "2019 or 2023"; planted: "2019 to 2022 or 2023 to 2026"; only one of the two when the other has no counted months; no parentheses when neither has), and the numbers of time blocks of the summary ("5", "5 or 12"; no number when the summary names none). The item on the assumptions of the confidences says that the time-block standard error covers shared shocks with "only N blocks" when the largest number of blocks is at most 10 (5; 10; 3 or 10) and with "N blocks", without "only", above that (11; 5 or 12); with no number it says "its blocks". Through `build_summary` with step S3 on 12 blocks: "5 or 12". Planted cases that the program before the correction did not meet: "(2019 or 2023 to 2026)" and "5 time blocks" were fixed words."""
        stretch = "- **One stretch of history.** The later-years sets cover one sequence of months%s, cut into %s; shocks common to all companies of a month are only partly covered by %s."
        covers = "which the time-block standard error covers with %s; how far that moves the true probabilities was not measured."
        year_cases = (
            (None, None, " (2019 or 2023)"),
            (("2019-01", "2022-12"), ("2023-01", "2026-11"), " (2019 to 2022 or 2023 to 2026)"),
            ((None, None), ("2023-01", "2026-11"), " (2023 to 2026)"),
            (("2019-01", "2022-12"), (None, None), " (2019 to 2022)"),
            ((None, None), (None, None), ""),
        )
        for first_cutoff, second_cutoff, years in year_cases:
            summary = planted_summary()
            if first_cutoff is not None:
                plant_counted_months(summary, "2018-12", *first_cutoff)
            if second_cutoff is not None:
                plant_counted_months(summary, "2022-12", *second_cutoff)
            self.assertEqual(line_starting(mod._render_limits(summary), "- **One stretch of history.**"), stretch % (years, "5 time blocks", "5 blocks"), str((first_cutoff, second_cutoff)))
        block_cases = (
            ([5], "5 time blocks", "5 blocks", "only 5 blocks"),
            ([10], "10 time blocks", "10 blocks", "only 10 blocks"),
            ([3, 10], "3 or 10 time blocks", "3 or 10 blocks", "only 3 or 10 blocks"),
            ([11], "11 time blocks", "11 blocks", "11 blocks"),
            ([5, 12], "5 or 12 time blocks", "5 or 12 blocks", "5 or 12 blocks"),
            ([], "time blocks", "these blocks", "its blocks"),
        )
        for numbers, cut_into, covered_by, covers_with in block_cases:
            summary = planted_summary()
            plant_time_blocks(summary, numbers)
            lines = mod._render_limits(summary)
            self.assertEqual(line_starting(lines, "- **One stretch of history.**"), stretch % (" (2019 or 2023)", cut_into, covered_by), str(numbers))
            item = line_starting(lines, "- **The confidences assume that the paired differences of companies are independent and roughly normal.**")
            self.assertIn(covers % covers_with, item, str(numbers))
            self.assertEqual("covers with only" in item, bool(numbers) and max(numbers) <= 10, str(numbers))
        lines = mod._render_limits(self.summary_with_12_blocks_in_step_s3())
        self.assertEqual(line_starting(lines, "- **One stretch of history.**"), stretch % (" (2019 or 2023)", "5 or 12 time blocks", "5 or 12 blocks"))
        self.assertIn(covers % "5 or 12 blocks", lines_text(lines))

    def test_section_9_sentences_on_the_interpreter_in_four_cases(self):
        """The sentences under the table of section 9, with the result of the check on the interpreter and the recorded Python version planted into copies of the summary. (1) The check passes (Python 3.14.10): the recorded version, and "That meets the project's rule"; nothing about a number that might be wrong and nothing about reproducing. (2) It does not pass (3.12.3) and every other check passes: the rule, "The other checks of this section pass, and none of them could show a difference that the interpreter caused", and that reproduction under Python 3.14 was not tested. (3) It does not pass and another check does not pass either: "Whether the interpreter changed a number cannot be said from the saved files", and that reproduction was not tested; the sentence that the other checks pass is absent. (4) No Python version recorded: "The roster lock records no Python version for the live run", and that it cannot be said whether the run met the rule. The recorded library versions stand in each; with none recorded: "library versions not recorded". Cases (2) and (4) also through `build_summary` with the SIMULATED lock file changed. Planted case that the program before the correction did not meet: case (1), where it wrote "Nothing in the saved files shows a wrong number because of this; whether the scores reproduce under Python 3.14 was not tested." for a run that met the rule."""
        libraries = "numpy SIMULATED-1, scipy SIMULATED-2"
        meets = "The roster lock records that the live run used Python 3.14.10 with %s. That meets the project's rule, which asks for Python 3.14.X."
        others_pass = "The roster lock records that the live run used Python 3.12.3 with %s. The project's rule asks for Python 3.14.X. The other checks of this section pass, and none of them could show a difference that the interpreter caused; whether the scores reproduce under Python 3.14 was not tested."
        another_fails = "The roster lock records that the live run used Python 3.12.3 with %s. The project's rule asks for Python 3.14.X. Whether the interpreter changed a number cannot be said from the saved files; whether the scores reproduce under Python 3.14 was not tested."
        no_version = "The roster lock records no Python version for the live run (%s). The project's rule asks for Python 3.14.X; whether the run met it cannot be said from the saved files."

        def sentence_of(summary):
            lines = mod._render_checks(summary)
            found = [line for line in lines if line.startswith("The roster lock records")]
            self.assertEqual(len(found), 1)
            return found[0]

        def planted(version, passes, also_failing=(), with_libraries=True):
            summary = planted_summary()
            check = summary["consistency_checks"][INTERPRETER_CHECK]
            check["python_version"], check["passes"] = version, passes
            if not with_libraries:
                check["library_versions"] = None
            for name in also_failing:
                summary["consistency_checks"][name]["passes"] = False
            return summary

        self.assertEqual(sentence_of(planted("3.14.10", True)), meets % libraries)
        self.assertEqual(sentence_of(planted("3.14.10", True, also_failing=("m_part_plus_w_part_equals_score",))), meets % libraries)
        self.assertEqual(sentence_of(planted("3.12.3", False)), others_pass % libraries)
        self.assertEqual(sentence_of(planted("3.12.3", False, also_failing=("m_part_plus_w_part_equals_score",))), another_fails % libraries)
        self.assertEqual(sentence_of(planted("3.12.3", False, also_failing=(LEDGER_CHECK, "one_company_universe_per_cell"))), another_fails % libraries)
        self.assertEqual(sentence_of(planted(None, False)), no_version % libraries)
        self.assertEqual(sentence_of(planted(None, False, also_failing=("m_part_plus_w_part_equals_score",))), no_version % libraries)
        self.assertEqual(sentence_of(planted("3.14.10", True, with_libraries=False)), meets % "library versions not recorded")
        self.assertEqual(sentence_of(planted(None, False, with_libraries=False)), no_version % "library versions not recorded")
        for summary in (planted("3.14.10", True), planted(None, False)):
            sentence = sentence_of(summary)
            self.assertNotIn("because of this", sentence)
            self.assertNotIn("was not tested", sentence)
            self.assertNotIn("None", sentence)
        # Through `build_summary`.
        sim = build_sim_inputs()
        sim["json"][mod.LOCK_FILE]["python_version"] = "3.12.3"
        self.assertEqual(sentence_of(summary_of(sim)[1]), others_pass % libraries)
        sim = build_sim_inputs()
        del sim["json"][mod.LOCK_FILE]["python_version"]
        del sim["json"][mod.LOCK_FILE]["library_versions"]
        self.assertEqual(sentence_of(summary_of(sim)[1]), no_version % "library versions not recorded")

    # ---- t to v: texts offered for the write-up -----------------------------------------------------------------------

    def test_lock_sentences_of_the_test_paragraph_follow_the_record_of_the_lock_and_the_stamps(self):
        """The paragraph offered for "The test" with SIMULATED stamps of one day and one time zone planted into the record of the ledger check and SIMULATED numbers into the record of the roster lock. The sentence on the lock names only the numbers that are there: 12 models with the training cutoff 2018-12 and 37 program files; 12 models without a cutoff ("The 12 models of the roster"), with and without program files; program files only; none of them ("The roster was frozen"); it never holds "None" or a count of 0. The next sentence says "opened after that" only when the lock's clock time is earlier than the first opening's (08:00:00 against 09:00:00), and "step by step" only when the first opening is earlier than the last (09:00:00 to 11:00:00: yes; all seven openings at 09:00:00: no). When the lock's clock time is not earlier than the first opening's (the same clock time; later than the first and earlier than the last; later than all) the sentence begins "By the stamps of the opening ledger" and says that the openings are "not after the lock". When a clock time is not of the form HH:MM:SS (the lock's "8:00:00"; one opening's "09:30") neither sentence is written. The clock time of the opening of the primary set is the planted one. For a row without counted months the paragraph names no months of the primary result and holds no "None"; it gives "0 months" and, since the program's part 6 of 2026-12-21, the clause on when a company of the test side is counted. Planted cases that the program before the correction did not meet: "trained on data up to None", "0 program and parameter files", and "opened after that" with a lock stamped after the openings. Adapted on 2026-12-21 by helper `general-purpose` (Claude Opus 5.5, effort xhigh), standing in for `program-writer`, to the program's correction of the number of months (function `_months_of_the_cell_text`): the fixture's row has 1 month without a published monthly value, so the range phrase calls 2019-01 and 2019-11 "the first and the last month with a published monthly value", and the row without counted months gives "1 month (0 with a published monthly value)" instead of "0 months"."""
        openings = ("09:00:00", "09:30:00", "10:00:00", "10:10:00", "10:20:00", "10:30:00", "11:00:00")
        frozen = " frozen on 2031-05-06 by recording their hashes in a lock file (the opening ledger records the lock at 08:00:00, time zone +0800)."
        after = "The locked data were opened after that,%s between %s and %s of the same day; the set of the primary result was opened at %s."
        by_stamps = "By the stamps of the opening ledger the locked data were opened between %s and %s of the same day, which is not after the lock; the set of the primary result was opened at %s."

        def paragraph(lock_clock="08:00:00", opening_clocks=openings, **numbers):
            summary = planted_summary()
            plant_lock_record(summary, lock_clock, opening_clocks, **numbers)
            return mod.build_writeup_text(summary)["the_test"][0]

        subjects = (
            (dict(n_models=12, cutoff="2018-12", n_files=37), "The 12 models trained on data up to 2018-12 and the pipeline's 37 program and parameter files were"),
            (dict(n_models=12, cutoff="2018-12", n_files=0), "The 12 models trained on data up to 2018-12 were"),
            (dict(n_models=12, cutoff=None, n_files=0), "The 12 models of the roster were"),
            (dict(n_models=24, cutoff=None, n_files=37), "The 24 models of the roster and the pipeline's 37 program and parameter files were"),
            (dict(n_models=0, cutoff="2018-12", n_files=37), "The pipeline's 37 program and parameter files were"),
            (dict(n_models=0, cutoff=None, n_files=0), "The roster was"),
        )
        for numbers, subject in subjects:
            text = paragraph(**numbers)
            label = str(numbers)
            self.assertIn("so that no model would be fitted on them. " + subject + frozen + " " + after % (" step by step,", "09:00:00", "11:00:00", "09:30:00") + " The comparison fixed before the test", text, label)
            self.assertNotIn("None", text, label)
            self.assertIsNone(re.search(r"\b0 (models|program)", text), label)
            self.assertEqual(text.count(" frozen on 2031-05-06 "), 1, label)
        # "opened after that" and "step by step".
        same_clock = ("09:00:00",) * 7
        text = paragraph(opening_clocks=same_clock)
        self.assertIn(after % ("", "09:00:00", "09:00:00", "09:00:00"), text)
        self.assertNotIn("step by step", text)
        two_clocks = ("09:00:00",) * 6 + ("09:00:01",)
        self.assertIn(after % (" step by step,", "09:00:00", "09:00:01", "09:00:00"), paragraph(opening_clocks=two_clocks))
        for lock_clock in ("09:00:00", "09:15:00", "11:00:00", "12:00:00", "23:59:59"):
            text = paragraph(lock_clock=lock_clock)
            self.assertIn("(the opening ledger records the lock at %s, time zone +0800). " % lock_clock + by_stamps % ("09:00:00", "11:00:00", "09:30:00"), text, lock_clock)
            self.assertNotIn("opened after that", text, lock_clock)
            self.assertNotIn("step by step", text, lock_clock)
        text = paragraph(lock_clock="08:59:59")
        self.assertIn(after % (" step by step,", "09:00:00", "11:00:00", "09:30:00"), text)
        self.assertNotIn("By the stamps of the opening ledger", text)
        # A clock time of another form: no sentence on the lock and none on the openings.
        for lock_clock, opening_clocks in (("8:00:00", openings), ("08:00:00", ("09:00:00", "09:30") + openings[2:]), ("08:00", openings), ("08:00:00", openings[:6] + ("11.00.00",))):
            text = paragraph(lock_clock=lock_clock, opening_clocks=opening_clocks)
            label = str((lock_clock, opening_clocks))
            self.assertNotIn(" frozen on 2031-05-06 ", text, label)
            self.assertNotIn("the opening ledger records the lock", text, label)
            self.assertNotIn("opened after that", text, label)
            self.assertNotIn("By the stamps of the opening ledger", text, label)
            self.assertIn("so that no model would be fitted on them. The comparison fixed before the test as the primary result is:", text, label)
        # The months of the primary result.
        self.assertIn("The comparison fixed before the test as the primary result is: companies of the test side; predictions made from 2019-01 to 2019-11 (the first and the last month with a published monthly value), each for the following month; models frozen on data up to 2018-12;", paragraph())
        summary = planted_summary()
        months_row_of(summary, PRIMARY).update({"first_month": None, "last_month": None, "n_months": 0, "n_months_below_reference": 0, "share_below_reference": None, "wilson95_low": None, "wilson95_high": None})
        text = mod.build_writeup_text(summary)["the_test"][0]
        self.assertIn("The comparison fixed before the test as the primary result is: companies of the test side; each prediction made for the following month; models frozen on data up to 2018-12;", text)
        self.assertIn("552 company-months and 1 month (0 with a published monthly value); a company of the test side is counted when it has at least one scored company-month in these months.", text)
        self.assertNotIn("None", text)
        self.assertNotIn("predictions made from", text)

    def test_second_guess_paragraph_when_a_share_is_missing(self):
        """The second-guess paragraph of the offered text with SIMULATED rows of months planted for the two settings. When the share of months below the reference is missing in setting 1, in setting 2, or in both (a row without any counted month), the paragraph says that where no month could be counted the saved results give no upper bound and say nothing about the guess, and quotes the status of each setting; it does not say "Both shares are above", it draws neither the conclusion "neither confirms nor refutes" nor "confirms", and it does not write "What the upper bound says". With both shares present and above 10% (the fixture: 5 of 11 and 6 of 12) it says "Both shares are above 10%" and nothing about uncounted months. "Both shares are above 10%" needs both shares above 10%: with the status "not decided" planted on both rows beside SIMULATED shares of 5% and 50%, and beside two shares of exactly 10%, the sentence is absent. Planted case that the program before the correction did not meet: "0 of 0 months ... Both shares are above 10%"."""
        nothing_counted = "Where no month could be counted, the saved results give no upper bound and say nothing about this guess (in setting 1: \"%s\"; in setting 2: \"%s\")."
        both_above = "Both shares are above 10%, and each is only an upper bound on the share of failure months, so the test neither confirms nor refutes this guess"
        empty = {"n_months": 0, "n_months_below_reference": 0, "share_below_reference": None, "n_eff_months": None, "wilson95_low": None, "wilson95_high": None, "first_month": None, "last_month": None, "longest_run_of_months_above_the_reference": None, "guess_of_at_most_10pct_failure_months": STATUS_UNDECIDED}
        self.assertEqual(oracle_guess_status(None, None, False), STATUS_UNDECIDED)
        for missing_1, missing_2, plant_2 in ((True, False, None), (False, True, None), (True, True, None), (True, False, (60, 0)), (True, False, (12, 0))):
            summary = planted_summary()
            status_1 = status_2 = STATUS_UNDECIDED
            if missing_1:
                months_row_of(summary, PRIMARY).update(empty)
            if missing_2:
                months_row_of(summary, COMPANION).update(empty)
            if plant_2 is not None:
                status_2 = plant_months_below(months_row_of(summary, COMPANION), *plant_2)
            text = mod.build_writeup_text(summary)["how_sure"][1]
            label = str((missing_1, missing_2, plant_2))
            self.assertIn(nothing_counted % (status_1, status_2), text, label)
            self.assertIn("0 of 0", text, label)
            for absent in ("Both shares are above", "neither confirms nor refutes", "so the test confirms this guess", "What the upper bound says about this guess"):
                self.assertNotIn(absent, text, label)
        text = mod.build_writeup_text(planted_summary())["how_sure"][1]
        self.assertIn(both_above, text)
        self.assertNotIn("no month could be counted", text)
        for shares in ((0.05, 0.5), (0.5, 0.05), (0.10, 0.10)):
            summary = planted_summary()
            for head, share in zip(mod.HEADS, shares):
                months_row_of(summary, head).update({"n_months": 20, "n_months_below_reference": int(round(20 * share)), "share_below_reference": share, "guess_of_at_most_10pct_failure_months": STATUS_UNDECIDED})
            text = mod.build_writeup_text(summary)["how_sure"][1]
            self.assertNotIn("Both shares are above", text, str(shares))
            self.assertNotIn("no month could be counted", text, str(shares))
        summary = planted_summary()
        for head, share in zip(mod.HEADS, (0.15, 0.5)):
            months_row_of(summary, head).update({"n_months": 20, "n_months_below_reference": int(round(20 * share)), "share_below_reference": share, "guess_of_at_most_10pct_failure_months": STATUS_UNDECIDED})
        self.assertIn(both_above, mod.build_writeup_text(summary)["how_sure"][1])

    def test_model_paragraph_close_to_calibrated_and_the_clause_on_the_us_companies(self):
        """The model paragraph of the offered text and answer 7 of section 0, with SIMULATED shares of the observed `m` and `w` inside the 95% intervals of the network with the 8 fixed measures. "Close to calibrated" is written exactly when both shares lie within 2 percentage points of 95%, both ends included and alike on both sides: 93.0% with 97.0% and 97.0% with 93.0% are close; 92.99% with 95%, 95% with 97.01%, 93% with 92.99% and 97.01% with 97% are not, and for these the sentence says instead which way the share that is not close points: overconfidence below 95%, underconfidence above (wording of the program's part 6 of 2026-12-21). Since part 6 the US companies alone have a sentence of their own after the sentence on calibration, written whenever both of their shares are given, whatever the shares of all companies are; it gives their share of the weight (70.0% in the fixture) and their two shares, and it names a direction for them exactly when one of their shares is not close to 95%: with 95.0% for `m`, a share for `w` of 92.99%, 50% or 0% points to overconfidence about `w`, one of 97.01% or 100% to underconfidence about `w`; 93.0%, 94.0%, 95.0% and 97.0% name no direction; with no share for `w` the sentence is absent. The expectations are stated by hand from the rule. Planted case that the program before the correction did not meet: 97.0% was not "close" while 93.0% was."""
        close_end = "fell inside its 95% intervals, which is close to calibrated."
        us_sentence = "For the 6 US companies alone, which carry 70.0%% of the weight in the score, 95.0%% of the observed $m$ and %s of the observed $w$ did%s."
        for m95, w95, clause in ((0.93, 0.97, None), (0.97, 0.93, None), (0.97, 0.97, None), (0.95, 0.95, None), (0.9299, 0.95, "overconfidence about {m}"), (0.95, 0.9701, "underconfidence about {w}"), (0.93, 0.9299, "overconfidence about {w}"), (0.9701, 0.97, "underconfidence about {m}")):
            summary = planted_summary()
            entry = board_entry_of(summary, PRIMARY, FIXED8)
            entry["coverage_m95"], entry["coverage_w95"], entry["coverage_m95_us"], entry["coverage_w95_us"] = m95, w95, 0.95, 0.5
            label = str((m95, w95))
            text = writeup_text_of(summary)[0]
            close = clause is None
            self.assertEqual(close_end in text, close, label)
            self.assertEqual("calibrated" in text, close, label)
            if not close:
                self.assertIn("fell inside its 95%% intervals, which points to %s." % clause.format(m="$m$", w="$w$"), text, label)
            self.assertIn(us_sentence % ("50.0%", ", which points to overconfidence about $w$ for them"), text, label)
            answers = lines_text(mod._render_short_answers(summary))
            self.assertEqual(close_end in answers, close, label)
            self.assertEqual("fell inside its 95% intervals, which points to " in answers, not close, label)
            if not close:
                self.assertIn("fell inside its 95%% intervals, which points to %s." % clause.format(m="`m`", w="`w`"), answers, label)
        for w95_us, written, word in ((0.9299, "93.0%", "overconfidence"), (0.5, "50.0%", "overconfidence"), (0.0, "0.0%", "overconfidence"), (0.93, "93.0%", None), (0.94, "94.0%", None), (0.95, "95.0%", None), (0.97, "97.0%", None), (0.9701, "97.0%", "underconfidence"), (1.0, "100.0%", "underconfidence"), (None, None, None)):
            summary = planted_summary()
            entry = board_entry_of(summary, PRIMARY, FIXED8)
            entry["coverage_m95"], entry["coverage_w95"], entry["coverage_m95_us"], entry["coverage_w95_us"] = 0.95, 0.95, 0.95, w95_us
            text = writeup_text_of(summary)[0]
            label = str(w95_us)
            self.assertIn("The network's own statement of uncertainty: counted over the company-months of the primary result without weights, 95.0% of the observed $m$ and 95.0% of the observed $w$ " + close_end, text, label)
            self.assertEqual("overconfidence" in text, word == "overconfidence", label)
            self.assertEqual("underconfidence" in text, word == "underconfidence", label)
            if written is None:
                self.assertNotIn("US companies alone", text, label)
            else:
                self.assertIn(us_sentence % (written, (", which points to %s about $w$ for them" % word) if word else ""), text, label)


# ----------------------------------------------------------------------------------------------------------------------
# H. The program's part 6 of 2026-12-21 and the later edits of the main conversation (sha256 beginning 240c1ee0)
# ----------------------------------------------------------------------------------------------------------------------

AUDIT_GDP, AUDIT_M2, AUDIT_CB = "imf_real_gdp_growth", "home_m2_12m_pct", "home_cb_balance_sheet_12m_pct"
# The plain names of the three measures, as the write-up writes them (the text before the first comma of the program's `FEATURE_PLAIN`), written out here by hand.
PLAIN_GDP = "real (inflation-adjusted) GDP growth of the home economy"
PLAIN_M2 = "12-month growth of the home economy's broad money supply M2"
PLAIN_CB = "12-month growth of the home central bank's balance sheet"
FAR_FROM_BASELINE = " lay more than 3 baseline standard deviations from its baseline mean in "
STAMP_FORM = r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} [+-]\d{4}"
AUTHORED_BY_TEXT = "Program written by Claude Fable 5.2 (main conversation in Claude Code) at the student's orders of 2026-12-20 and 2026-12-21; continued and run by Claude Opus 5.5 (main conversation in Claude Code) from 2026-12-21"
REPORT_HEADER_START = "**This is a report of the AI (Claude Fable 5.2 and, from 2026-12-21, Claude Opus 5.5, both in Claude Code), written by the program `Data pipeline/stages/stage6_guess_scoring_and_confidence.py` at the student's orders of 2026-12-20 and 2026-12-21. It is not the student's write-up.**"


def plant_audit_shares(summary, shares, label="Q4_18"):
    """Sets SIMULATED shares of the rows beyond 3 baseline standard deviations in the audit rows of the 8-fixed-measures entry, view h1, evaluation set `label`; `shares` maps a feature to a share or None. A feature of `shares` without such a row gets one: a copy of the row of `imf_real_gdp_growth` under the feature's name. `summary` is changed in place. Returns the number of audit rows of that entry, view and set afterwards."""
    rows = summary["inputs_far_outside_their_baseline"]
    mine = [r for r in rows if (r["entry_key"], r["view"], r["eval_label"]) == (FIXED8, "h1", label)]
    template = [r for r in mine if r["feature"] == AUDIT_GDP][0]
    for feature, share in shares.items():
        found = [r for r in mine if r["feature"] == feature]
        if not found:
            found = [dict(template, feature=feature)]
            rows.append(found[0])
            mine.append(found[0])
        for row in found:
            row["share_of_rows_beyond_3_sd"] = share
    return len(mine)


def model_paragraph_of(summary):
    """The one paragraph of "How sure are you?" in the offered write-up text that begins "What the test says about my model."; an AssertionError when there is none or more than one."""
    found = [p for p in mod.build_writeup_text(summary)["how_sure"] if p.startswith("What the test says about my model.")]
    if len(found) != 1:
        raise AssertionError("expected one model paragraph, found %d" % len(found))
    return found[0]


def answer_7_of(summary):
    """Answer 7 of section 0 of the report (the line that begins "7. **The model.**")."""
    return line_starting(mod._render_short_answers(summary), "7. **The model.**")


def remove_primary_months_rows(summary):
    """Removes from `months_below_reference` the rows of the 8-fixed-measures entry on the primary slot (step S2, view h1) under the primary spread model. Returns the number of rows removed."""
    keep = [r for r in summary["months_below_reference"] if not (r["entry_key"] == FIXED8 and r["step_id"] == "S2_OPEN_Q4_18" and r["view"] == "h1" and r["head"] == PRIMARY)]
    removed = len(summary["months_below_reference"]) - len(keep)
    summary["months_below_reference"] = keep
    return removed


def exact_n_eff_of_a_serial_share(n, r):
    """Effective number of values of a share of a 0/1 series of `n` values whose correlation between values i and j is r^|i-j|: n^2 (1-r)^2 / (n (1-r^2) - 2 r (1-r^n)), the exact small-sample form of the blind second derivation (comment above `BLIND_SERIAL_SHARE_CASES`). Pure."""
    return n * n * (1.0 - r) ** 2 / (n * (1.0 - r * r) - 2.0 * r * (1.0 - r ** n))


class CorrectionsOfPartSixAndOfTheNamesOfTheModelsTests(unittest.TestCase):
    """Tests added on 2026-12-21 by helper `general-purpose` (Claude Opus 5.5, effort xhigh), standing in for `program-writer`, for the program after its part 6 of that day (blocks A to M) and the six later edits of the main conversation (sha256 beginning 240c1ee0): `f_pct` at the ends of the scale, `_range_text` on ends that print alike, the four small functions that part 6 added (`_us_rows_at_most`, `_mostly_taiwan_rows`, `_confidence_word`, `_confidence_clause`), the ledger check that compares a stamp only in its stated form, the row of section 3 on steps S7 and S8, the sentences on the baseline in the write-up and in answer 7, the sentence of section 6.1 on the rows of companies listed in Taiwan, the lead-in of section 6.3, the claims of section 9.1 on the effective number of months, the caption of figure 1, and the names of the two models that wrote and ran the program. Every input is SIMULATED; planted numbers go into deep copies of the fixture's summary. The last test of the class, `test_months_named_beside_the_company_months_can_hold_them`, fails against the program and is left in: it names a defect of a sentence that the program wrote before part 6 and that part 6 extended. On 2026-12-21 each of the other 13 tests of the class, and each of the nine tests adapted to part 6, failed against at least one of 38 copies of the program with one planted defect each (copies made and run in a temporary folder outside the project; the program itself was not changed). On 2026-12-21 the program's defect named by that last test was corrected (function `_months_of_the_cell_text`, by helper `general-purpose`, Claude Opus 5.5, effort xhigh, standing in for `program-writer`), and the test passes since."""

    # ---- small functions -----------------------------------------------------------------------------------------------

    def test_f_pct_prints_0_and_100_percent_only_for_exactly_0_and_1(self):
        """`f_pct` (block A of part 6). Hand values: exactly 0 gives "0.0%", exactly 1 gives "100.0%"; 0.0004 (0.04%, printed with one decimal as 0.0) gives "<0.1%"; 0.9996 (99.96%, printed as 100.0) gives ">99.9%"; 0.0006 gives "0.1%", 0.9994 "99.9%", 0.123 "12.3%"; the smallest positive float and the largest float below 1 give "<0.1%" and ">99.9%"; None gives "n/a". With 0 decimals: 0.004 gives "<1%", 0.996 ">99%", 0 and 1 "0%" and "100%". With 2 decimals: 0.00004 gives "<0.01%", 0.99996 ">99.99%". Property on a SIMULATED grid of 100,001 shares k / 100,000 (k = 0 to 100,000): a share strictly between 0 and 1 is never printed as "0.0%" or "100.0%"; "<0.1%" stands only for a share below 0.05 percentage points (plus 1e-9), ">99.9%" only for one above 99.95 points (minus 1e-9), and every other printed value lies within 0.05 percentage points (plus 1e-9) of the share; a share below 0.0499% and one above 99.9501% get "<0.1%" and ">99.9%"."""
        for x, text in ((0.0, "0.0%"), (1.0, "100.0%"), (0.0004, "<0.1%"), (0.9996, ">99.9%"), (0.0006, "0.1%"), (0.9994, "99.9%"), (0.123, "12.3%"), (None, "n/a"), (math.nextafter(0.0, 1.0), "<0.1%"), (math.nextafter(1.0, 0.0), ">99.9%")):
            self.assertEqual(mod.f_pct(x), text, repr(x))
        for x, digits, text in ((0.004, 0, "<1%"), (0.996, 0, ">99%"), (0.5, 0, "50%"), (0.0, 0, "0%"), (1.0, 0, "100%"), (0.00004, 2, "<0.01%"), (0.99996, 2, ">99.99%"), (0.0, 2, "0.00%"), (1.0, 2, "100.00%"), (0.1234, 2, "12.34%")):
            self.assertEqual(mod.f_pct(x, digits), text, repr((x, digits)))
        n_checked = 0
        for k in range(100001):
            x = k / 100000.0
            text = mod.f_pct(x)
            n_checked += 1
            if k in (0, 100000):
                self.assertEqual(text, "0.0%" if k == 0 else "100.0%")
                continue
            self.assertNotIn(text, ("0.0%", "100.0%"), x)
            if text == "<0.1%":
                self.assertLess(100.0 * x, 0.05 + 1e-9, x)
            elif text == ">99.9%":
                self.assertGreater(100.0 * x, 99.95 - 1e-9, x)
            else:
                self.assertLessEqual(abs(float(text[:-1]) - 100.0 * x), 0.05 + 1e-9, x)
            if x < 0.000499:
                self.assertEqual(text, "<0.1%", x)
            if x > 0.999501:
                self.assertEqual(text, ">99.9%", x)
        self.assertEqual(n_checked, 100001)

    def test_range_text_writes_one_text_when_both_ends_print_alike(self):
        """`_range_text` (block K of part 6): the smallest and the largest value are found as numbers and compared as the texts that the format makes of them. Hand values with one decimal: 31.46 and 31.54 (different numbers, both printed 31.5) give "31.5", in either order and with a None among them; 31.44 and 31.46 give "31.4 to 31.5". The same with `f_pct`: 0.3146 and 0.3154 give "31.5%"; 0.3144 and 0.3146 give "31.4% to 31.5%"; 0.0003 and 0.0004 give "<0.1%"; 0 and 0.0004 give "0.0% to <0.1%". With the default format `str`: 3 and 3 give "3"; 5, 3, None, 4 give "3 to 5"; 9 and 10 give "9 to 10" (the ends are found as numbers: as texts "10" would sort before "9"). Without a value: "n/a". On the fixture: the US shares of the weight of the 8 cells of new companies with Taiwan and US companies differ in the 16th digit and give "70.0%"."""
        one = lambda v: mod.f_num(v, 1)
        self.assertEqual(mod._range_text([], one), "n/a")
        self.assertEqual(mod._range_text([None, None], one), "n/a")
        self.assertEqual(mod._range_text([31.46, None, 31.54], one), "31.5")
        self.assertEqual(mod._range_text([31.54, 31.46], one), "31.5")
        self.assertEqual(mod._range_text([31.46, 31.44], one), "31.4 to 31.5")
        self.assertEqual(mod._range_text([0.3146, 0.3154], mod.f_pct), "31.5%")
        self.assertEqual(mod._range_text([0.3144, 0.3146], mod.f_pct), "31.4% to 31.5%")
        self.assertEqual(mod._range_text([0.0003, 0.0004], mod.f_pct), "<0.1%")
        self.assertEqual(mod._range_text([0.0004, 0.0], mod.f_pct), "0.0% to <0.1%")
        self.assertEqual(mod._range_text([3, 3]), "3")
        self.assertEqual(mod._range_text([5, 3, None, 4]), "3 to 5")
        self.assertEqual(mod._range_text([10, 9]), "9 to 10")
        _, _, summary = baseline()
        shares = [c["us_weight_share"] for c in mod._cells_of_new_companies(summary)[0] if c["group"] == SIM_GROUP_A]
        self.assertEqual(len(shares), 8)
        self.assertGreater(max(shares) - min(shares), 0.0)
        self.assertEqual(mod._range_text(shares, mod.f_pct), "70.0%")

    def test_us_rows_at_most_is_the_largest_number_of_rows_that_the_us_companies_can_hold(self):
        """`_us_rows_at_most(cell, months_row)` (part 6): a company holds at most one row per month, so the rows of the US companies are at most (US companies) x (months), the months being the counted months plus the months without a published value, and never more than the cell's rows. Hand values: 6 US companies, 552 rows, 11 + 1 months: (72, 12); without the key of the months without a value, or with None there: (66, 11); no counted month and 3 without a value: (18, 3); 0 US companies: (0, 12); 50 US companies and 100 rows: (100, 12). (None, None) when the cell or the months row is missing or empty, the number of US companies is missing, the number of rows is 0 or missing, or there is no month. Oracle by construction on SIMULATED panels (one row per company and month): the panel that puts the US companies' rows first attains the bound, and 200 random panels of the same size (seeded) never exceed it. On the fixture: (72, 12) for the primary result. The function does not change its inputs."""
        def months(counted, without="missing"):
            row = {"n_months": counted}
            if without != "missing":
                row["n_months_without_a_published_value"] = without
            return row

        cell = {"n_us": 6, "n_tw": 40, "n_rows": 552}
        before = copy.deepcopy(cell)
        row = months(11, 1)
        self.assertEqual(mod._us_rows_at_most(cell, row), (72, 12))
        self.assertEqual((cell, row), (before, months(11, 1)))
        self.assertEqual(mod._us_rows_at_most(cell, months(11)), (66, 11))
        self.assertEqual(mod._us_rows_at_most(cell, months(11, None)), (66, 11))
        self.assertEqual(mod._us_rows_at_most(cell, months(None, 3)), (18, 3))
        self.assertEqual(mod._us_rows_at_most(dict(cell, n_us=0), months(11, 1)), (0, 12))
        self.assertEqual(mod._us_rows_at_most(dict(cell, n_us=50, n_rows=100), months(11, 1)), (100, 12))
        for bad_cell, bad_row in ((None, months(11, 1)), ({}, months(11, 1)), ({"n_tw": 40, "n_rows": 552}, months(11, 1)), (cell, None), (cell, {}), (dict(cell, n_us=None), months(11, 1)), (dict(cell, n_rows=0), months(11, 1)), (dict(cell, n_rows=None), months(11, 1)), (cell, months(0, 0)), (cell, months(None, None)), (cell, months(0))):
            self.assertEqual(mod._us_rows_at_most(bad_cell, bad_row), (None, None), repr((bad_cell, bad_row)))
        rng = np.random.default_rng(20261221)
        for n_tw, n_us, counted, without, size in ((3, 2, 4, 1, 12), (3, 2, 4, 1, 25), (1, 4, 3, 0, 10), (5, 1, 2, 2, 7), (2, 3, 1, 1, 6)):
            pairs = [(market, company, month) for market, count in (("US", n_us), ("TW", n_tw)) for company in range(count) for month in range(counted + without)]
            self.assertLessEqual(size, len(pairs))
            bound, n_months = mod._us_rows_at_most({"n_us": n_us, "n_tw": n_tw, "n_rows": size}, months(counted, without))
            self.assertEqual(n_months, counted + without)
            self.assertEqual(sum(1 for p in pairs[:size] if p[0] == "US"), bound)
            for _ in range(200):
                chosen = rng.choice(len(pairs), size=size, replace=False)
                self.assertLessEqual(sum(1 for i in chosen if pairs[int(i)][0] == "US"), bound)
        _, _, summary = baseline()
        self.assertEqual(mod._us_rows_at_most(primary_cell_of(summary, PRIMARY), months_row_of(summary, PRIMARY)), (72, 12))

    def test_mostly_taiwan_rows_needs_fewer_than_half_of_the_rows_for_us_companies(self):
        """`_mostly_taiwan_rows(cell, us_rows)` (part 6): True exactly when the bound on the rows of US companies is below half of the cell's rows and the cell holds Taiwan companies. With 40 Taiwan companies and 552 rows: bounds 0, 72 and 275 give True; 276 (exactly half), 277 and 552 give False; None gives False. With 7 rows and 1 Taiwan company: 3 gives True, 4 False (oracle: the fraction bound / rows below 1/2, from `fractions.Fraction`). No Taiwan company (0 or None), an empty cell and no cell give False."""
        cell = {"n_tw": 40, "n_us": 6, "n_rows": 552}
        for us_rows in (0, 72, 275, 276, 277, 552):
            self.assertIs(mod._mostly_taiwan_rows(cell, us_rows), Fraction(us_rows, 552) < Fraction(1, 2), us_rows)
        self.assertEqual([mod._mostly_taiwan_rows(cell, u) for u in (0, 72, 275, 276, 277, 552)], [True, True, True, False, False, False])
        self.assertIs(mod._mostly_taiwan_rows(cell, None), False)
        self.assertIs(mod._mostly_taiwan_rows({"n_tw": 1, "n_rows": 7}, 3), True)
        self.assertIs(mod._mostly_taiwan_rows({"n_tw": 1, "n_rows": 7}, 4), False)
        for other in (dict(cell, n_tw=0), dict(cell, n_tw=None), {"n_us": 6, "n_rows": 552}, {}, None):
            self.assertIs(mod._mostly_taiwan_rows(other, 72), False, repr(other))

    def test_confidence_word_and_confidence_clause(self):
        """`_confidence_word` and `_confidence_clause` (part 6). A coverage of a 95% interval within 2 percentage points of 95%, both ends included (`close_to_nominal`), or missing gives no word; a coverage below that range gives "overconfidence", one above it "underconfidence". Hand values: 0.95, 0.93, 0.97 and None give None; 0.9299 and 0 give "overconfidence"; 0.9701 and 1 give "underconfidence". Oracle for a SIMULATED grid of 1,001 coverages from 0.9000 to 1.0000 in steps of 0.0001: exact decimal arithmetic on the printed digits (`decimal.Decimal`). The clause on two coverages: None when neither has a word; "overconfidence about `m` and `w`" when both have the same word; "overconfidence about `m` and underconfidence about `w`" (and the other way round) when the words differ; one part when only one coverage has a word; the names are those passed (`m`/`w` in backticks, or $m$/$w$)."""
        for coverage, word in ((0.95, None), (0.93, None), (0.97, None), (None, None), (0.9299, "overconfidence"), (0.0, "overconfidence"), (0.9701, "underconfidence"), (1.0, "underconfidence")):
            self.assertEqual(mod._confidence_word(coverage), word, repr(coverage))
        n_checked = 0
        for step in range(1001):
            text = "%.4f" % (0.9 + step / 10000.0)
            d = decimal.Decimal(text)
            expected = None if abs(d - decimal.Decimal("0.95")) <= decimal.Decimal("0.02") else ("overconfidence" if d < decimal.Decimal("0.95") else "underconfidence")
            self.assertEqual(mod._confidence_word(float(text)), expected, text)
            n_checked += 1
        self.assertEqual(n_checked, 1001)
        m, w = "`m`", "`w`"
        for cm, cw, clause in ((0.95, 0.95, None), (None, None, None), (0.93, 0.97, None), (0.9, 0.9, "overconfidence about `m` and `w`"), (0.99, 0.99, "underconfidence about `m` and `w`"), (0.9, 0.99, "overconfidence about `m` and underconfidence about `w`"), (0.99, 0.9, "underconfidence about `m` and overconfidence about `w`"), (0.9, 0.95, "overconfidence about `m`"), (0.95, 0.9, "overconfidence about `w`"), (None, 0.99, "underconfidence about `w`"), (0.99, None, "underconfidence about `m`")):
            self.assertEqual(mod._confidence_clause(cm, cw, m, w), clause, repr((cm, cw)))
        self.assertEqual(mod._confidence_clause(0.9, 0.99, "$m$", "$w$"), "overconfidence about $m$ and underconfidence about $w$")

    # ---- consistency check and report sections ---------------------------------------------------------------------

    def test_ledger_stamp_is_compared_only_in_its_stated_form(self):
        """The ledger check (block L of part 6) compares the instants of the stamps only when every stamp has exactly the form "YYYY-MM-DD HH:MM:SS +ZZZZ" and is a valid date and time. SIMULATED stamps of the roster lock and the seven openings at 16:00 to 17:10 of one day in UTC+8 (`sim_stamp`): in order, True, and the check passes. The last opening replaced by a stamp of exactly that form: 08:00 of the same day in UTC+8, before the lock: compared, False, and the check does not pass; 10:00 in UTC, which is 18:00 in UTC+8: compared, True. The last opening replaced by a stamp that Python's date parsing reads (asserted here) and that is not of the form (asserted with the regular expression), each read as an instant before the lock: one-digit fields, "+08:00", "Z", "+080000": "not compared", and the check passes on the positions in the file. Stamps of the form that are no valid date or time (30 February, hour 24, month 13): "not compared", and the check passes on the positions."""
        zone = 480
        stamps = {event: sim_stamp(480 + 10 * i, zone) for i, event in enumerate(LEDGER_EVENTS_WANTED)}
        self.assertEqual((stamps["STAGE6_ROSTER_LOCKED_V1"], stamps["QUADRANT_OPENED_Q3_22"]), ("2031-05-06 16:00:00 +0800", "2031-05-06 17:10:00 +0800"))

        def check(last_stamp=None):
            planted = dict(stamps) if last_stamp is None else dict(stamps, QUADRANT_OPENED_Q3_22=last_stamp)
            result = mod.consistency_checks([], {}, {}, sim_ledger_rows(planted), {})[LEDGER_CHECK]
            return result["time_stamps_in_the_same_order"], result["passes"]

        self.assertEqual(check(), (True, True))
        self.assertEqual(check("2031-05-06 08:00:00 +0800"), (False, False))
        self.assertEqual(check("2031-05-06 10:00:00 +0000"), (True, True))
        for form in ("2031-5-6 8:0:0 +0800", "2031-05-06 08:00:00 +08:00", "2031-05-06 00:00:00 Z", "2031-05-06 08:00:00 +080000", "2031-05-06 8:00:00 +0800"):
            read = datetime.datetime.strptime(form, "%Y-%m-%d %H:%M:%S %z")
            self.assertLess(read, datetime.datetime.strptime(stamps["STAGE6_ROSTER_LOCKED_V1"], "%Y-%m-%d %H:%M:%S %z"), form)
            self.assertIsNone(re.fullmatch(STAMP_FORM, form), form)
            text, passes = check(form)
            self.assertTrue(str(text).startswith("not compared"), form)
            self.assertIs(passes, True, form)
        for form in ("2031-02-30 10:00:00 +0800", "2031-05-06 24:00:00 +0800", "2031-13-06 10:00:00 +0800"):
            self.assertIsNotNone(re.fullmatch(STAMP_FORM, form), form)
            with self.assertRaises(ValueError):
                datetime.datetime.strptime(form, "%Y-%m-%d %H:%M:%S %z")
            text, passes = check(form)
            self.assertTrue(str(text).startswith("not compared"), form)
            self.assertIs(passes, True, form)

    def test_section_3_row_on_steps_s7_and_s8_in_both_branches_of_the_hash_check(self):
        """The row of section 3 on steps S7 and S8 (block M of part 6 and the later edit 2c of the main conversation). When the check of the row-key hashes passes (the fixture): "Steps S7 and S8 score both on the same rows after 2022-12 (years 2023); row-key hashes equal: section 9." When it does not pass (planted `passes` False or None, the key `passes` removed, or the record of the check removed): "Steps S7 and S8 are meant to score both on the same rows after 2022-12 (years 2023); the check of the row-key hashes in section 9 does not pass, so it is not confirmed that the rows are the same." In each case the words of the other branch are absent."""
        row = "Steps S7 and S8 %s both on the same rows after 2022-12 (years 2023); %s. Scores of the 2018 model on its rows after 2018-12 (years 2019) are not comparable with scores of the 2022 model on the rows after 2022-12."
        key = "rows_of_the_2018_model_slices_equal_rows_of_the_2022_variant_sets"
        equal = ("score", "row-key hashes equal: section 9")
        not_equal = ("are meant to score", "the check of the row-key hashes in section 9 does not pass, so it is not confirmed that the rows are the same")
        for plant, expected in ((True, equal), (False, not_equal), (None, not_equal), ("no key passes", not_equal), ("no record", not_equal)):
            summary = planted_summary()
            if plant == "no record":
                del summary["consistency_checks"][key]
            elif plant == "no key passes":
                del summary["consistency_checks"][key]["passes"]
            else:
                summary["consistency_checks"][key]["passes"] = plant
            text = lines_text(mod._render_comparability(summary))
            other = not_equal if expected == equal else equal
            self.assertIn(row % expected, text, repr(plant))
            self.assertNotIn("Steps S7 and S8 %s both" % other[0], text, repr(plant))
            self.assertNotIn(other[1], text, repr(plant))

    def test_writeup_sentences_on_the_baseline_in_their_variants(self):
        """The model paragraph of the offered write-up text (block H2 of part 6) with SIMULATED shares planted into the audit rows of the 8-fixed-measures entry, view h1, on the evaluation set of the primary result. Measures with a share of at least 2.7% (10 times the 0.27% of independent normal draws) are named, largest first; a sentence on the others follows only when every audit row has a share. Variants: (1) two audited, both far (45% and 3%): "... in 45.0% and [M2] in 3.0%."; (2) three, all far (45%, 10%, 3%): "... in 45.0%, [central bank] in 10.0% and [M2] in 3.0%."; (3) one far and two others (0.4% and 2%): "; for my other 2 economy-level measures that share was at most 2.0%."; (4) a third measure in the audit without a share: no sentence on the other measures; (5) none far (2%, 0.4%, 1%): "none of my 3 economy-level measures lay more than 3 baseline standard deviations from its baseline mean in more than 2.0%."; (6) no share at all: neither the sentence on the baseline nor the one on dependent observations. The Taiwan clause stands on the fixture's counts and is absent with 6 Taiwan and 40 US companies. A planted cutoff 2031-07 of the primary cell stands in the baseline period. Answer 7 of section 0 lists the three planted shares of variant (2) largest first."""
        lead = "My model takes each measure as normally distributed, in stable periods, around its mean in a baseline period (2004-01 to 2018-12). Among the company-months of the primary result that have a value of the measure, counted without weights, "
        expected = " Independent draws from a normal distribution around the baseline would give 0.27%."
        taiwan = " These measures have one value per home economy and month, which all companies of that economy share, so the company-months are not independent observations; at most 72 of the 552 company-months belong to the 6 US-listed companies, so the shares mostly describe the economy-level series of the companies listed in Taiwan."
        cases = (
            ({AUDIT_GDP: 0.45, AUDIT_M2: 0.03}, 2, PLAIN_GDP + FAR_FROM_BASELINE + "45.0% and " + PLAIN_M2 + " in 3.0%."),
            ({AUDIT_GDP: 0.45, AUDIT_M2: 0.03, AUDIT_CB: 0.10}, 3, PLAIN_GDP + FAR_FROM_BASELINE + "45.0%, " + PLAIN_CB + " in 10.0% and " + PLAIN_M2 + " in 3.0%."),
            ({AUDIT_GDP: 0.45, AUDIT_M2: 0.004, AUDIT_CB: 0.02}, 3, PLAIN_GDP + FAR_FROM_BASELINE + "45.0%; for my other 2 economy-level measures that share was at most 2.0%."),
            ({AUDIT_GDP: 0.45, AUDIT_M2: 0.004, AUDIT_CB: None}, 3, PLAIN_GDP + FAR_FROM_BASELINE + "45.0%."),
            ({AUDIT_GDP: 0.02, AUDIT_M2: 0.004, AUDIT_CB: 0.01}, 3, "none of my 3 economy-level measures lay more than 3 baseline standard deviations from its baseline mean in more than 2.0%."),
        )
        for shares, n_rows, body in cases:
            summary = planted_summary()
            self.assertEqual(plant_audit_shares(summary, shares), n_rows)
            paragraph = model_paragraph_of(summary)
            self.assertIn("What the test says about my model. " + lead + body + expected + taiwan, paragraph, str(shares))
            self.assertEqual("for my other" in paragraph, "for my other" in body, str(shares))
        summary = planted_summary()
        plant_audit_shares(summary, {AUDIT_GDP: 0.45, AUDIT_M2: 0.03, AUDIT_CB: 0.10})
        self.assertIn("`imf_real_gdp_growth` 45.0%; `home_cb_balance_sheet_12m_pct` 10.0%; `home_m2_12m_pct` 3.0%. Independent draws", answer_7_of(summary))
        summary = planted_summary()
        plant_audit_shares(summary, {AUDIT_GDP: None, AUDIT_M2: None})
        paragraph = model_paragraph_of(summary)
        self.assertTrue(paragraph.startswith("What the test says about my model. In cross-validation on the training data,"), paragraph[:200])
        for absent in ("baseline", "not independent observations", "0.27%"):
            self.assertNotIn(absent, paragraph)
        summary = planted_summary()
        primary_cell_of(summary, PRIMARY).update({"n_tw": 6, "n_us": 40})
        paragraph = model_paragraph_of(summary)
        self.assertIn(expected + " These measures have one value per home economy and month, which all companies of that economy share, so the company-months are not independent observations. ", paragraph)
        self.assertNotIn("mostly describe", paragraph)
        summary = planted_summary()
        primary_cell_of(summary, PRIMARY)["model_cutoff"] = "2031-07"
        self.assertIn("around its mean in a baseline period (2004-01 to 2031-07). Among", model_paragraph_of(summary))

    def test_audit_rows_follow_the_label_of_the_primary_cell_and_the_number_of_fixed_measures(self):
        """Answer 7 of section 0 (blocks C1 and C3 of part 6) and the model paragraph of the write-up take the audit rows of the evaluation set named in the primary cell, not of the fixed label "Q4_18": with the primary cell's label and the fixture's two audit rows planted as "SIMULATED_Q4_LABEL" (shares 30% and 0.4%) and a decoy audit row left under "Q4_18" at 99%, both texts give 30.0% and 0.4% and neither gives 99.0%. Answer 7 names the number of fixed measures of the gate from the program's set of the 8 fixed measures: "(8 measures, one month ahead;" on the fixture, "(9 measures, one month ahead;" with a SIMULATED ninth name patched into that set. Its clause that most company-months belong to companies listed in Taiwan stands on the fixture's counts (40 Taiwan and 6 US companies) and not with 6 Taiwan and 40 US companies."""
        summary = planted_summary()
        primary_cell_of(summary, PRIMARY)["eval_label"] = "SIMULATED_Q4_LABEL"
        audit = summary["inputs_far_outside_their_baseline"]
        mine = [r for r in audit if (r["entry_key"], r["view"], r["eval_label"]) == (FIXED8, "h1", "Q4_18")]
        self.assertEqual(sorted(r["feature"] for r in mine), sorted([AUDIT_GDP, AUDIT_M2]))
        decoy = dict([r for r in mine if r["feature"] == AUDIT_GDP][0], share_of_rows_beyond_3_sd=0.99)
        for r in mine:
            r["eval_label"] = "SIMULATED_Q4_LABEL"
            r["share_of_rows_beyond_3_sd"] = 0.30 if r["feature"] == AUDIT_GDP else 0.004
        audit.append(decoy)
        answer = answer_7_of(summary)
        self.assertIn("(counted without weights among the company-months that have a value of the measure): `imf_real_gdp_growth` 30.0%; `home_m2_12m_pct` 0.4%. ", answer)
        self.assertNotIn("99.0%", answer)
        paragraph = model_paragraph_of(summary)
        self.assertIn(PLAIN_GDP + FAR_FROM_BASELINE + "30.0%; for my other economy-level measure that share was 0.4%.", paragraph)
        self.assertNotIn("99.0%", paragraph)
        gate = "In cross-validation on the training data the abnormal-value gate fired in 35.0%% to 42.0%% of the held-out company-months (%d measures, one month ahead; the gate's two thresholds were chosen by the fit)."
        self.assertIn(gate % 8, answer_7_of(planted_summary()))
        with mock.patch.object(mod, "FIXED8_FEATURES", frozenset(mod.FIXED8_FEATURES | {"SIMULATED_ninth_measure"})):
            self.assertIn(gate % 9, answer_7_of(planted_summary()))
        clause = "so the company-months are not independent observations, and most of them belong to companies listed in Taiwan; the shares show"
        self.assertIn(clause, answer_7_of(planted_summary()))
        summary = planted_summary()
        primary_cell_of(summary, PRIMARY).update({"n_tw": 6, "n_us": 40})
        answer = answer_7_of(summary)
        self.assertIn("so the company-months are not independent observations; the shares show", answer)
        self.assertNotIn("listed in Taiwan", answer)

    def test_section_6_1_sentence_on_the_rows_of_companies_listed_in_taiwan(self):
        """Section 6.1 (block D of part 6). The paragraph "How to read a share" ends with the sentence on the rows of the companies listed in Taiwan exactly when the bound on the rows of US companies (US companies x months, months = 11 counted + 1 without a published value) is below half of the primary cell's rows and the cell holds Taiwan companies. Fixture (6 US, 40 Taiwan, 552 rows): "at most 72 of the 552 rows can belong to the 6 US-listed companies (one row per company and month, 12 months)", with 8 and 14 fixed measures. Absent: 40 US and 6 Taiwan companies (480 of 552); 23 and 23 (276, exactly half); no Taiwan company; 144 rows (72 is exactly half); the months row of the primary result removed. Present: 145 rows ("at most 72 of the 145 rows"); 22 US and 24 Taiwan companies ("at most 264 of the 552 rows ... 22 US-listed companies"). With a SIMULATED ninth name patched into the set of the 8 fixed measures and 4 of the 6 extra US measures: "9 fixed measures" and "13 fixed measures" (9 + 4). The lead-in says that the last column holds the number of rows with a value of the measure; the table's header ends with "Rows (with a value of the measure)", and a SIMULATED count of 4321 planted into an audit row stands in that row's last cell; the table has one row per audit row of view h1 with a share above 1%."""
        reading = "How to read a share (the AI's reading):"
        stable = "the audit does not say which months were stable."
        sentence = " The rows of the %d fixed measures mix the companies listed in Taiwan and in the US, and most of them belong to companies listed in Taiwan: on the primary result at most %d of the %d rows can belong to the %d US-listed companies (one row per company and month, 12 months). The rows of the %d fixed measures belong to US-listed companies only."

        def reading_of(summary):
            return line_starting(mod._render_model_checks(summary), reading)

        self.assertTrue(reading_of(planted_summary()).endswith(stable + sentence % (8, 72, 552, 6, 14)))
        for change in ({"n_us": 40, "n_tw": 6}, {"n_us": 23, "n_tw": 23}, {"n_tw": 0}, {"n_rows": 144}, "no months row"):
            summary = planted_summary()
            if change == "no months row":
                self.assertEqual(remove_primary_months_rows(summary), 1)
            else:
                primary_cell_of(summary, PRIMARY).update(change)
            self.assertTrue(reading_of(summary).endswith(stable), repr(change))
            self.assertNotIn("US-listed", reading_of(summary), repr(change))
        for change, numbers in (({"n_rows": 145}, (8, 72, 145, 6, 14)), ({"n_us": 22, "n_tw": 24}, (8, 264, 552, 22, 14))):
            summary = planted_summary()
            primary_cell_of(summary, PRIMARY).update(change)
            self.assertTrue(reading_of(summary).endswith(stable + sentence % numbers), repr(change))
        with mock.patch.object(mod, "FIXED8_FEATURES", frozenset(mod.FIXED8_FEATURES | {"SIMULATED_ninth_measure"})), mock.patch.object(mod, "FIXED14_EXTRA_FEATURES", frozenset(sorted(mod.FIXED14_EXTRA_FEATURES)[:4])):
            self.assertTrue(reading_of(planted_summary()).endswith(stable + sentence % (9, 72, 552, 6, 13)))
        summary = planted_summary()
        self.assertIn("counted without weights among the rows that have a value of the measure (their number is in the last column); one month ahead", lines_text(mod._render_model_checks(summary)))
        target = [r for r in summary["inputs_far_outside_their_baseline"] if (r["entry_key"], r["view"], r["eval_label"], r["feature"]) == (FIXED8, "h1", "Q4_18", AUDIT_GDP)]
        self.assertEqual(len(target), 1)
        target[0]["n_obs"] = 4321
        # A table is one element of the list of Markdown lines; it is split into its lines here.
        lines = "\n".join(mod._render_model_checks(summary)).split("\n")
        header = line_starting(lines, "| Measures | Baseline up to |")
        self.assertTrue(header.endswith("| Rows (with a value of the measure) |"))
        self.assertIn("| 8 fixed | 2018-12 | Q4_18 | `imf_real_gdp_growth` | 45.0% | 5.10 | 4321 |", lines)
        start = lines.index(header)
        table = []
        for line in lines[start + 2:]:
            if not line.startswith("|"):
                break
            table.append(line)
        self.assertEqual(len(table), sum(1 for r in summary["inputs_far_outside_their_baseline"] if r["view"] == "h1" and r["share_of_rows_beyond_3_sd"] is not None and r["share_of_rows_beyond_3_sd"] > 0.01))

    def test_section_6_3_lead_in_names_the_weight_of_the_us_companies_when_taiwan_companies_outnumber_them(self):
        """The lead-in of section 6.3 (block E of part 6): the sentence on why the columns by market are given stands exactly when the primary cell has a US share of the weight and more Taiwan than US companies. Fixture (US share 0.6999999999999998, 40 Taiwan of 46 companies): "... the US companies carry 70.0% of the weight in the score, while a count without weights is dominated by the more numerous Taiwan companies (40 of 46)." A planted share of 0.123 gives "12.3%". Absent: 6 Taiwan and 40 US companies; 23 and 23; no US share. The text holds no doubled percent sign ("95%%")."""
        start = "Calibration, point errors and direction skill on the primary result"

        def lead_in(summary):
            return line_starting(mod._render_model_checks(summary), start)

        markets = " The columns by market are given because the US companies carry %s of the weight in the score, while a count without weights is dominated by the more numerous Taiwan companies (%d of %d)."
        text = lead_in(planted_summary())
        self.assertIn("calibrated is 95%, lower means overconfident, higher underconfident." + markets % ("70.0%", 40, 46) + " Mean absolute errors:", text)
        self.assertNotIn("%%", text)
        summary = planted_summary()
        primary_cell_of(summary, PRIMARY)["us_weight_share"] = 0.123
        self.assertIn(markets % ("12.3%", 40, 46), lead_in(summary))
        for change in ({"n_tw": 6, "n_us": 40}, {"n_tw": 23, "n_us": 23}, {"us_weight_share": None}):
            summary = planted_summary()
            primary_cell_of(summary, PRIMARY).update(change)
            text = lead_in(summary)
            self.assertIn("calibrated is 95%, lower means overconfident, higher underconfident. Mean absolute errors:", text, repr(change))
            self.assertNotIn("columns by market", text, repr(change))

    def test_section_9_1_claims_on_the_effective_number_of_months_and_the_caption_of_figure_1(self):
        """Section 9.1 (block F of part 6) says that the program uses the large-sample form n (1 - r) / (1 + r) for the effective number of months, only for a positive autocorrelation r, and that this form is the smaller of the two forms of the blind derivation and so gives the wider interval. Checked: (1) `months_below_reference_share` on SIMULATED 0/1 series of months below the reference (model -1 or +1 against a reference of 0): the lag-1 autocorrelation equals that of statsmodels' `acf` (not adjusted, no FFT), and the effective number equals max(2, n (1 - r) / (1 + r)) for a positive r and n for a negative one; for each positive r it is below the exact form n^2 (1-r)^2 / (n (1-r^2) - 2 r (1-r^n)), and the program's Wilson interval on it is at least as wide as on the exact form. (2) The two cases of the blind derivation (`BLIND_SERIAL_SHARE_CASES`): the large-sample number is below the exact one and its interval is wider; both forms reproduce the blind numbers to 6 decimals. (3) A SIMULATED grid of 7 lengths (3 to 300) x 8 autocorrelations (0.01 to 0.99): the large-sample form is never above the exact form. (4) The sentence stands in section 9.1. The caption of figure 1 (block G) says that an interval that crosses the zero line leaves open whether the true gain is above or below zero, and no longer that it "shows no gain"."""
        series_list = (([1, 1, 1, 0, 0, 0] * 4, True), ([1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0], True), ([1, 0] * 6, False), ([0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1], True))
        for series, positive in series_list:
            n = len(series)
            result = mod.months_below_reference_share([-1.0 if b else 1.0 for b in series], [0.0] * n)
            r = float(acf(np.array(series, dtype=float), nlags=1, fft=False, adjusted=False)[1])
            self.assertEqual(r > 0.0, positive, series)
            self.assertAlmostEqual(result["lag1_autocorrelation"], r, places=12)
            if r > 0.0:
                large = n * (1.0 - r) / (1.0 + r)
                self.assertGreater(large, 2.0)
                self.assertAlmostEqual(result["n_eff_months"], large, places=9)
                exact = exact_n_eff_of_a_serial_share(n, r)
                self.assertLess(result["n_eff_months"], exact)
                low_large, high_large = mod.wilson_interval(result["share_below_reference"], result["n_eff_months"])
                low_exact, high_exact = mod.wilson_interval(result["share_below_reference"], exact)
                self.assertGreaterEqual(high_large - low_large, high_exact - low_exact)
            else:
                self.assertEqual(result["n_eff_months"], float(n))
        for n, ones, r, exact_n_eff, exact_low, exact_high, large_n_eff, large_low, large_high in BLIND_SERIAL_SHARE_CASES:
            self.assertLess(large_n_eff, exact_n_eff)
            self.assertGreater(large_high - large_low, exact_high - exact_low)
            self.assertAlmostEqual(n * (1.0 - r) / (1.0 + r), large_n_eff, places=6)
            self.assertAlmostEqual(exact_n_eff_of_a_serial_share(n, r), exact_n_eff, places=6)
        n_checked = 0
        for n in (3, 5, 12, 24, 60, 120, 300):
            for r in (0.01, 0.05, 0.1, 0.3, 0.5, 0.7, 0.9, 0.99):
                self.assertLessEqual(n * (1.0 - r) / (1.0 + r), exact_n_eff_of_a_serial_share(n, r) * (1.0 + 1e-12), (n, r))
                n_checked += 1
        self.assertEqual(n_checked, 56)
        _, _, summary = baseline()
        text = lines_text(mod._render_checks(summary))
        self.assertIn("(`blind-checker`, Claude Fable 5.2 at effort max, 2026-12-20); the values it reported are held as reference numbers in this program's unit tests and are compared there with this program's functions wherever it has a function for the same quantity. For the effective number of months the helper also derived an exact small-sample form, for which this program has no function: it uses the large-sample form `n (1 - r) / (1 + r)`, only for a positive autocorrelation `r`, where that form is the smaller of the two and so gives the wider interval.", text)
        report = mod.render_report(summary)
        self.assertIn("Right: the reference is a constant. An interval that crosses the zero line leaves open whether the true gain is above or below zero.", report)
        self.assertNotIn("shows no gain", report)

    def test_report_json_and_writeup_name_both_models(self):
        """Since the main conversation's edits of 2026-12-21 (2a, 2b, 2e and 2f) the JSON summary's `authored_by`, the header of the report, the first paragraph of "Results" in the offered write-up text and line 3 of the program's docstring name Claude Fable 5.2 and Claude Opus 5.5; each is compared here with the exact text. Through `main` (SIMULATED inputs, SIMULATED clock, no figures, temporary folder): the written JSON holds the same `authored_by`, and the written report the same header line. In the written report, in the written JSON, in the offered write-up text and in the program's docstring, every sentence that names Claude Fable 5.2 also names Claude Opus 5.5 or names the helper `blind-checker` (whose blind derivation Claude Fable 5.2 made), so that no sentence says that Claude Fable 5.2 alone wrote or ran the program; each of the four texts holds at least one sentence that names both models. The first paragraph of "Results" says "That program did not repeat the scoring."."""
        _, _, summary = baseline()
        self.assertEqual(summary["authored_by"], AUTHORED_BY_TEXT)
        report = mod.render_report(summary)
        self.assertEqual(report.split("\n")[2][:len(REPORT_HEADER_START)], REPORT_HEADER_START)
        offered = mod.build_writeup_text(summary)
        self.assertTrue(offered["results"][0].startswith("The AI (Claude Fable 5.2 and Claude Opus 5.5 in Claude Code) wrote and ran a program that computed the numbers of this section and of the next one and drew the two figures, all from the result files that the scoring run saved;"), offered["results"][0][:200])
        self.assertIn(" That program did not repeat the scoring. ", offered["results"][0])
        self.assertTrue(mod.__doc__.split("\n")[2].startswith("Written on 2026-12-20 and 2026-12-21 by Claude Fable 5.2 (main conversation in Claude Code) and continued from 2026-12-21 by Claude Opus 5.5 (main conversation in Claude Code"))
        sim = build_sim_inputs()
        with tempfile.TemporaryDirectory() as tmp:
            snapshots, stage5_report = write_sim_inputs(tmp, sim)
            argv, out = main_arguments(tmp, snapshots, stage5_report)
            code, _ = run_main(argv + ["--no-figures"], clock_year=2001)
            self.assertEqual(code, 0)
            saved_text = out["json"].read_text(encoding="utf-8")
            written_report = out["report"].read_text(encoding="utf-8")
        saved = json.loads(saved_text)
        self.assertEqual(saved["authored_by"], AUTHORED_BY_TEXT)
        self.assertEqual(written_report.split("\n")[2], report.split("\n")[2])
        texts = {"written report": written_report, "written JSON": saved_text, "write-up": "\n".join(p for key in ("the_test", "results", "how_sure") for p in offered[key]), "docstring": mod.__doc__}
        for name, text in texts.items():
            sentences = [s for s in re.split(r"(?<=[.!?])\s+|\n", text) if "Claude Fable 5.2" in s]
            self.assertTrue(any("Claude Opus 5.5" in s for s in sentences), name)
            for s in sentences:
                self.assertTrue("Claude Opus 5.5" in s or "blind-checker" in s, (name, s[:300]))

    # ---- a defect of the program, left failing -----------------------------------------------------------------------

    def test_months_named_beside_the_company_months_can_hold_them(self):
        """The sentence on the size of the primary result in section 0 ("It holds N companies (... Taiwan + ... US), R company-months and M months.") and in the offered paragraph for "The test" ("It holds N companies (... Taiwan, ... US), R company-months and M months; a company of the test side is counted when it has at least one scored company-month in these months.", the clause added by part 6). By the program's own premise (`_us_rows_at_most`: "a company holds at most one row per month") N companies hold at most N x M company-months in M months, so R <= N x M must hold for the months named.

        Control (SIMULATED): no month without a published value, 46 companies, 11 months, 506 = 46 x 11 company-months: both sentences name 46, 506 and 11, and 506 <= 506.

        Case (SIMULATED): the fixture's months row of the primary result has 11 counted months and 1 month without a published monthly value (a month with fewer scored companies than the privacy rule needs for a value); 3 companies were scored in that month, so the cell holds 46 x 11 + 3 = 509 company-months.

        Expected: the months named beside the 509 company-months can hold them (at least 12 months for 46 companies), and "these months" hold every scored company-month that the company count rests on.

        Obtained on 2026-12-21 with the program of sha256 beginning 240c1ee0: both sentences say "509 company-months and 11 months" (509 > 46 x 11 = 506), and the write-up says that a company is counted when it has a scored company-month in these 11 months, while its count of company-months includes the month without a published value. Section 6.1 of the same report counts 12 months for the same result ("one row per company and month, 12 months"). Cause: the number of months is `n_months` of the months row, the counted months only, while the companies and company-months are those of the cell, which include the months without a published value (as `_us_rows_at_most` assumes). The sentence of section 0 existed before part 6; part 6 added the clause "in these months" to the write-up's. Whether the run on the real data has a month without a published value on the primary result could not be checked by this helper (the brief forbids opening the real result files); where it has none, the two sentences are right.

Checked on 2026-12-21 in a temporary copy of the program with a planted correction (the months without a published value added to the number of months in both sentences): this test passes there, and three earlier tests that pin the present count of months then fail (`test_large_counts_are_written_with_thousands_separators`, `test_numbers_in_the_offered_paragraphs_equal_the_fixture_values_formatted_by_the_test`, `test_lock_sentences_of_the_test_paragraph_follow_the_record_of_the_lock_and_the_stamps`); a correction of the program needs them adapted too.

Fixed on 2026-12-21 by helper `general-purpose` (Claude Opus 5.5, effort xhigh), standing in for `program-writer`, at the order of the main conversation (Claude Opus 5.5): both sentences now take the number of months from the new function `_months_of_the_cell_text` of the program, the counted months plus the months without a published monthly value ("12 months (11 with a published monthly value)" in the case above, so 509 <= 46 x 12 = 552), and this test passes; the class `MonthCountOfThePrimaryResultTests` tests the corrected sentences further."""
        def stated(summary):
            text = mod.build_writeup_text(summary)["the_test"][0]
            found = [re.search(r"It holds ([\d,]+) companies \(\d+ Taiwan, \d+ US\), ([\d,]+) company-months and (\d+) months", text), re.search(r"It holds (\d+) companies \(\d+ Taiwan \+ \d+ US\), (\d+) company-months and (\d+) months", lines_text(mod._render_short_answers(summary)))]
            self.assertNotIn(None, found)
            return [tuple(int(g.replace(",", "")) for g in m.groups()) for m in found]

        summary = planted_summary()
        months_row_of(summary, PRIMARY)["n_months_without_a_published_value"] = 0
        primary_cell_of(summary, PRIMARY)["n_rows"] = 46 * 11
        for companies, rows, months in stated(summary):
            self.assertEqual((companies, rows, months), (46, 506, 11))
            self.assertLessEqual(rows, companies * months)
        summary = planted_summary()
        self.assertEqual((months_row_of(summary, PRIMARY)["n_months"], months_row_of(summary, PRIMARY)["n_months_without_a_published_value"]), (11, 1))
        primary_cell_of(summary, PRIMARY)["n_rows"] = 46 * 11 + 3
        for companies, rows, months in stated(summary):
            self.assertLessEqual(rows, companies * months, "%d company-months of %d companies cannot lie in %d months" % (rows, companies, months))


SECTION_0_START = "**The primary result** (the comparison fixed before the test)"
RANGE_NOTE = " (the first and the last month with a published monthly value)"


def old_sentences_of_the_program_240c1ee0(summary):
    """The two sentences on the size of the primary result as the program of sha256 beginning `240c1ee0` (the version before the correction of the number of months of 2026-12-21) wrote them: (the whole paragraph "The primary result" of section 0, the sentence "The comparison fixed before the test as the primary result is: ..." of the offered paragraph for "The test"). The two format expressions are verbatim copies of that program's lines 1382 and 2028 (copied on 2026-12-21 from a copy of that program whose sha256 was checked; `git show HEAD:` of that day held an older version, sha256 beginning `b697dbb1`, so the copy was taken from the working tree before the change); the cell and the months row are found as that program found them, with the functions `_first`, `f_num` and `_thousands`, which the correction did not change. Serves as the reference for the cases without a month without a published value, where the two sentences must stay as they were. Pure."""
    f_num, _thousands = mod.f_num, mod._thousands
    cell = mod._first(summary["cells"], head=mod.PRIMARY_HEAD, **mod.PRIMARY_SLOT)
    fm = fa = mod._first(summary["months_below_reference"], entry_key=mod.FIXED8, step_id=mod.PRIMARY_SLOT["step_id"], view="h1", head=mod.PRIMARY_HEAD)
    section_0 = "**The primary result** (the comparison fixed before the test): companies of the locked test side, which no model was fitted on; %s; models frozen on data up to %s; Taiwan and US pooled. It holds %d companies (%d Taiwan + %d US), %d company-months and %d months. Its Kish effective company count is %s, %s (the frame is the population of listed companies that the sample was drawn from). [4]" % (("predictions made in %s to %s, each for the following month" % (fm["first_month"], fm["last_month"])) if fm.get("first_month") and fm.get("last_month") else "each prediction made for the following month", cell["model_cutoff"], cell["n_companies"], cell["n_tw"], cell["n_us"], cell["n_rows"], fm["n_months"], f_num(cell["n_eff_kish"], 2), ("below the pre-test bar of %d, so every statement about it carries the label \"not established for the frame\"" if float(cell["n_eff_kish"]) < float(summary["parameters"]["n_eff_min_for_frame"]) else "which reaches the pre-test bar of %d for statements about the frame") % int(summary["parameters"]["n_eff_min_for_frame"]))
    the_test = "The comparison fixed before the test as the primary result is: companies of the test side; %s; models frozen on data up to %s; companies listed in Taiwan and in the US together. It holds %s companies (%d Taiwan, %d US), %s company-months and %d months; a company of the test side is counted when it has at least one scored company-month in these months." % (("predictions made from %s to %s, each for the following month" % (fa["first_month"], fa["last_month"])) if fa.get("first_month") and fa.get("last_month") else "each prediction made for the following month", cell["model_cutoff"], _thousands(cell["n_companies"]), cell["n_tw"], cell["n_us"], _thousands(cell["n_rows"]), fa["n_months"])
    return section_0, the_test


def new_sentences_of(summary):
    """The paragraph "The primary result" of section 0 and the whole offered paragraph for "The test", as the program under test writes them for `summary`. Returns (section 0 paragraph, paragraph for "The test")."""
    return line_starting(mod._render_short_answers(summary), SECTION_0_START), mod.build_writeup_text(summary)["the_test"][0]


def plant_months_of_the_primary_result(summary, n_months, without, first_month, last_month):
    """Plants SIMULATED counted months (`n_months`, first and last month) and SIMULATED months without a published value into the row of months below the reference of the network with the 8 fixed measures on the primary result, primary spread model; `without` "missing" removes the key. With no counted month the row's count and share of months below the reference and its Wilson interval are set as a row without counted months has them (0, None, None, None). Returns the row (inside `summary`)."""
    row = months_row_of(summary, PRIMARY)
    row.update({"n_months": n_months, "first_month": first_month, "last_month": last_month})
    if n_months == 0:
        row.update({"n_months_below_reference": 0, "share_below_reference": None, "wilson95_low": None, "wilson95_high": None})
    if without == "missing":
        row.pop("n_months_without_a_published_value", None)
    else:
        row["n_months_without_a_published_value"] = without
    return row


class MonthCountOfThePrimaryResultTests(unittest.TestCase):
    """Tests added on 2026-12-21 by helper `general-purpose` (Claude Opus 5.5, effort xhigh), standing in for `program-writer`, at the order of the main conversation (Claude Opus 5.5), for the program's correction of that day of the number of months in the two sentences on the size of the primary result: section 0 ("It holds N companies (... Taiwan + ... US), R company-months and M months.") and the offered paragraph for "The test" ("It holds N companies (... Taiwan, ... US), R company-months and M months; a company of the test side is counted when ..."). Rule of the correction: M is T = `n_months` + `n_months_without_a_published_value` of the months row (a missing or None count without a value counts as 0), "1 month" in the singular and the plural otherwise; when at least one month has no published value, M is followed by "(C with a published monthly value)", C = `n_months`, and the range phrase "predictions made in/from A to B" by " (the first and the last month with a published monthly value)"; otherwise both sentences are those of the program of sha256 beginning `240c1ee0`, except that a single month is written "1 month" where that program wrote "1 months". Every input is SIMULATED; planted numbers go into deep copies of the fixture's summary."""

    def test_months_of_the_cell_text_hand_values(self):
        """`_months_of_the_cell_text(months_row)` on hand values (counted months, months without a published value) -> (count text, range note): (11, 1) -> ("12 months (11 with a published monthly value)", note); (11, 0), (11, None) and (11, key missing) -> ("11 months", ""); (1, 0) -> ("1 month", ""); (0, 1) -> ("1 month (0 with a published monthly value)", note); (1, 1) -> ("2 months (1 with a published monthly value)", note); (0, 0) -> ("0 months", ""); (0, 2) -> ("2 months (0 with a published monthly value)", note); (2, missing) -> ("2 months", ""); (8, 3) -> ("11 months (8 with a published monthly value)", note); (1000, 234) -> ("1234 months (1000 with a published monthly value)", note), the note being " (the first and the last month with a published monthly value)". A row without `n_months` raises KeyError, as the two sentences of the program before the correction did. The function does not change its input. On the fixture's row of the primary result (11 counted, 1 without a value) the number of months equals the one of the program's own `_us_rows_at_most` (12)."""
        def row(counted, without="missing"):
            r = {"n_months": counted}
            if without != "missing":
                r["n_months_without_a_published_value"] = without
            return r

        cases = (
            (row(11, 1), ("12 months (11 with a published monthly value)", RANGE_NOTE)),
            (row(11, 0), ("11 months", "")),
            (row(11, None), ("11 months", "")),
            (row(11), ("11 months", "")),
            (row(1, 0), ("1 month", "")),
            (row(0, 1), ("1 month (0 with a published monthly value)", RANGE_NOTE)),
            (row(1, 1), ("2 months (1 with a published monthly value)", RANGE_NOTE)),
            (row(0, 0), ("0 months", "")),
            (row(0, 2), ("2 months (0 with a published monthly value)", RANGE_NOTE)),
            (row(2), ("2 months", "")),
            (row(8, 3), ("11 months (8 with a published monthly value)", RANGE_NOTE)),
            (row(1000, 234), ("1234 months (1000 with a published monthly value)", RANGE_NOTE)),
        )
        for months_row, expected in cases:
            before = copy.deepcopy(months_row)
            self.assertEqual(mod._months_of_the_cell_text(months_row), expected, repr(months_row))
            self.assertEqual(months_row, before)
        with self.assertRaises(KeyError):
            mod._months_of_the_cell_text({"n_months_without_a_published_value": 1})
        summary = planted_summary()
        fixture_row = months_row_of(summary, PRIMARY)
        self.assertEqual((fixture_row["n_months"], fixture_row["n_months_without_a_published_value"]), (11, 1))
        self.assertEqual(mod._months_of_the_cell_text(fixture_row)[0], "%d months (11 with a published monthly value)" % mod._us_rows_at_most(primary_cell_of(summary, PRIMARY), fixture_row)[1])

    def test_both_sentences_with_months_without_a_published_value(self):
        """Both sentences when the months row of the primary result has months without a published value. The fixture (11 counted months 2019-01 to 2019-11, 1 month without a value, 46 companies, 552 company-months): section 0 holds "predictions made in 2019-01 to 2019-11 (the first and the last month with a published monthly value), each for the following month; models frozen on data up to 2018-12; Taiwan and US pooled. It holds 46 companies (40 Taiwan + 6 US), 552 company-months and 12 months (11 with a published monthly value). Its Kish", the paragraph for "The test" holds "predictions made from 2019-01 to 2019-11 (the first and the last month with a published monthly value), each for the following month; models frozen on data up to 2018-12; companies listed in Taiwan and in the US together. It holds 46 companies (40 Taiwan, 6 US), 552 company-months and 12 months (11 with a published monthly value); a company of the test side is counted when it has at least one scored company-month in these months." Planted, each with the cell's company-months set to 46 x (counted months) + 3 x (months without a value), as if every company were scored in each counted month and 3 companies (fewer than the floor of 5) in each month without a value: 11 counted months 2019-01 to 2019-11 and 1 without -> 509 company-months and "12 months (11 with a published monthly value)"; 8 counted months 2031-02 to 2031-09 and 3 without -> 377 company-months, "11 months (8 with a published monthly value)" and the range 2031-02 to 2031-09 with the note; 1 counted month 2019-06 to 2019-06 and 1 without -> 49 company-months and "2 months (1 with a published monthly value)". In every planted case the note after the range and the parenthesis after the count are the same text in both sentences, each stands once in each sentence, and R <= N x M holds for the months named, while R > N x (counted months), so that the counted months alone could not hold them."""
        fixture_texts = new_sentences_of(planted_summary())
        self.assertIn("predictions made in 2019-01 to 2019-11 (the first and the last month with a published monthly value), each for the following month; models frozen on data up to 2018-12; Taiwan and US pooled. It holds 46 companies (40 Taiwan + 6 US), 552 company-months and 12 months (11 with a published monthly value). Its Kish", fixture_texts[0])
        self.assertIn("The comparison fixed before the test as the primary result is: companies of the test side; predictions made from 2019-01 to 2019-11 (the first and the last month with a published monthly value), each for the following month; models frozen on data up to 2018-12; companies listed in Taiwan and in the US together. It holds 46 companies (40 Taiwan, 6 US), 552 company-months and 12 months (11 with a published monthly value); a company of the test side is counted when it has at least one scored company-month in these months.", fixture_texts[1])
        for counted, without, first, last in ((11, 1, "2019-01", "2019-11"), (8, 3, "2031-02", "2031-09"), (1, 1, "2019-06", "2019-06")):
            summary = planted_summary()
            plant_months_of_the_primary_result(summary, counted, without, first, last)
            # SIMULATED: every company scored in each counted month, and 3 companies (fewer than the floor of 5 for a published value) in each month without a value.
            company_months = 46 * counted + 3 * without
            primary_cell_of(summary, PRIMARY)["n_rows"] = company_months
            section_0, the_test = new_sentences_of(summary)
            label = str((counted, without))
            count = "%d months (%d with a published monthly value)" % (counted + without, counted)
            self.assertIn("; predictions made in %s to %s%s, each for the following month; models frozen on data up to 2018-12; Taiwan and US pooled." % (first, last, RANGE_NOTE), section_0, label)
            self.assertIn("It holds 46 companies (40 Taiwan + 6 US), %d company-months and %s. Its Kish" % (company_months, count), section_0, label)
            self.assertIn("companies of the test side; predictions made from %s to %s%s, each for the following month; models frozen on data up to 2018-12;" % (first, last, RANGE_NOTE), the_test, label)
            self.assertIn("It holds 46 companies (40 Taiwan, 6 US), %d company-months and %s; a company of the test side is counted when it has at least one scored company-month in these months." % (company_months, count), the_test, label)
            for text in (section_0, the_test):
                self.assertEqual(text.count(RANGE_NOTE), 1, label)
                self.assertEqual(text.count("(%d with a published monthly value)" % counted), 1, label)
                self.assertEqual(text.count("published monthly value"), 2, label)
                self.assertNotIn(" 1 months", text, label)
            found = [re.search(r"\d to \d{4}-\d\d( \([^)]*\))?, each for the following month.*?It holds (\d+) companies.*?(\d+) company-months and (\d+) months? (\([^)]*\))", text) for text in (section_0, the_test)]
            self.assertNotIn(None, found, label)
            self.assertEqual(found[0].groups(), found[1].groups(), label)
            self.assertEqual(found[0].group(1), RANGE_NOTE, label)
            companies, rows, months = (int(found[0].group(i)) for i in (2, 3, 4))
            self.assertEqual((companies, rows, months), (46, company_months, counted + without), label)
            # The months named can hold the company-months named; the counted months alone could not.
            self.assertLessEqual(rows, companies * months, label)
            self.assertGreater(rows, companies * counted, label)

    def test_one_month_is_written_in_the_singular(self):
        """A total of one month is written "1 month" in both sentences, never "1 months". SIMULATED cases: (a) 1 counted month (2019-07 to 2019-07) and no month without a value, the cell planted to 46 companies and 46 company-months: section 0 holds "predictions made in 2019-07 to 2019-07, each for the following month;" and "46 company-months and 1 month.", the paragraph for "The test" "predictions made from 2019-07 to 2019-07, each for the following month;" and "46 company-months and 1 month; a company of the test side is counted"; no note after the range; (b) no counted month and 1 month without a value, the cell planted to 3 companies (2 Taiwan, 1 US) and 3 company-months: both sentences say "each prediction made for the following month" (no range, no note) and "3 company-months and 1 month (0 with a published monthly value)". Two months (2 counted, none without) give "2 months"."""
        summary = planted_summary()
        plant_months_of_the_primary_result(summary, 1, 0, "2019-07", "2019-07")
        primary_cell_of(summary, PRIMARY)["n_rows"] = 46
        section_0, the_test = new_sentences_of(summary)
        self.assertIn("; predictions made in 2019-07 to 2019-07, each for the following month; models frozen on data up to 2018-12;", section_0)
        self.assertIn("It holds 46 companies (40 Taiwan + 6 US), 46 company-months and 1 month. Its Kish", section_0)
        self.assertIn("; predictions made from 2019-07 to 2019-07, each for the following month; models frozen on data up to 2018-12;", the_test)
        self.assertIn("It holds 46 companies (40 Taiwan, 6 US), 46 company-months and 1 month; a company of the test side is counted when it has at least one scored company-month in these months.", the_test)
        for text in (section_0, the_test):
            self.assertNotIn("1 months", text)
            self.assertNotIn("published monthly value", text)
        summary = planted_summary()
        plant_months_of_the_primary_result(summary, 0, 1, None, None)
        primary_cell_of(summary, PRIMARY).update({"n_companies": 3, "n_tw": 2, "n_us": 1, "n_rows": 3})
        section_0, the_test = new_sentences_of(summary)
        self.assertIn("which no model was fitted on; each prediction made for the following month; models frozen on data up to 2018-12; Taiwan and US pooled. It holds 3 companies (2 Taiwan + 1 US), 3 company-months and 1 month (0 with a published monthly value). Its Kish", section_0)
        self.assertIn("companies of the test side; each prediction made for the following month; models frozen on data up to 2018-12; companies listed in Taiwan and in the US together. It holds 3 companies (2 Taiwan, 1 US), 3 company-months and 1 month (0 with a published monthly value); a company of the test side is counted when it has at least one scored company-month in these months.", the_test)
        for text in (section_0, the_test):
            self.assertNotIn("1 months", text)
            self.assertNotIn("predictions made", text)
            self.assertNotIn(RANGE_NOTE, text)
            self.assertNotIn("None", text)
        summary = planted_summary()
        plant_months_of_the_primary_result(summary, 2, 0, "2019-07", "2019-08")
        section_0, the_test = new_sentences_of(summary)
        self.assertIn("552 company-months and 2 months. Its Kish", section_0)
        self.assertIn("552 company-months and 2 months; a company of the test side", the_test)

    def test_without_a_month_without_a_published_value_both_sentences_are_those_of_the_program_240c1ee0(self):
        """With the count of months without a published value 0, None or its key missing, both sentences are byte for byte those of the program of sha256 beginning `240c1ee0` (reference: `old_sentences_of_the_program_240c1ee0`, a verbatim copy of its two format expressions) for SIMULATED months rows: the fixture's (11 counted months, 2019-01 to 2019-11), none counted (no range), 2 (2019-03 to 2019-04), 8 (2031-02 to 2031-09), 12 (2019-01 to 2019-12) and 1000 (1940-01 to 2023-04). The section 0 paragraph equals the reference's whole paragraph, and the paragraph for "The test" holds the reference's whole sentence. The one exception is a single counted month (2019-05 to 2019-05): the reference wrote "1 months", the corrected program writes "1 month", and that is the only difference. For each months row the two paragraphs are the same for 0, None and the missing key, and neither holds the words "published monthly value"."""
        rows = ((11, "2019-01", "2019-11"), (0, None, None), (2, "2019-03", "2019-04"), (8, "2031-02", "2031-09"), (12, "2019-01", "2019-12"), (1000, "1940-01", "2023-04"), (1, "2019-05", "2019-05"))
        n_compared = 0
        for counted, first, last in rows:
            outputs = []
            for without in (0, None, "missing"):
                summary = planted_summary()
                row = plant_months_of_the_primary_result(summary, counted, without, first, last)
                self.assertEqual("n_months_without_a_published_value" in row, without != "missing")
                old_section_0, old_the_test = old_sentences_of_the_program_240c1ee0(summary)
                section_0, the_test = new_sentences_of(summary)
                label = str((counted, without))
                if counted == 1:
                    self.assertIn(" and 1 months. ", old_section_0, label)
                    self.assertIn(" and 1 months; ", old_the_test, label)
                    old_section_0 = old_section_0.replace(" and 1 months. ", " and 1 month. ")
                    old_the_test = old_the_test.replace(" and 1 months; ", " and 1 month; ")
                    self.assertNotIn("1 months", section_0 + the_test, label)
                self.assertEqual(section_0, old_section_0, label)
                self.assertIn(old_the_test, the_test, label)
                self.assertEqual(the_test.count("It holds "), 1, label)
                self.assertNotIn("published monthly value", section_0 + the_test, label)
                outputs.append((section_0, the_test))
                n_compared += 1
            self.assertEqual(len(set(outputs)), 1, str(counted))
        self.assertEqual(n_compared, 3 * len(rows))

    def test_one_helper_gives_the_month_count_of_both_sentences(self):
        """Both sentences take the count text and the note after the range from the one function `_months_of_the_cell_text`, called with the months row of the primary result (network with the 8 fixed measures, primary spread model): with the function replaced by a SIMULATED stand-in that returns ("SIMULATED_COUNT", " SIMULATED_NOTE"), section 0 holds "2019-01 to 2019-11 SIMULATED_NOTE, each for the following month" and "552 company-months and SIMULATED_COUNT. Its Kish", the paragraph for "The test" the same range and "552 company-months and SIMULATED_COUNT; a company of the test side", and every call receives that months row."""
        summary = planted_summary()
        row = months_row_of(summary, PRIMARY)
        stand_in = mock.Mock(return_value=("SIMULATED_COUNT", " SIMULATED_NOTE"))
        with mock.patch.object(mod, "_months_of_the_cell_text", stand_in):
            section_0, the_test = new_sentences_of(summary)
        self.assertIn("predictions made in 2019-01 to 2019-11 SIMULATED_NOTE, each for the following month;", section_0)
        self.assertIn("552 company-months and SIMULATED_COUNT. Its Kish", section_0)
        self.assertIn("predictions made from 2019-01 to 2019-11 SIMULATED_NOTE, each for the following month;", the_test)
        self.assertIn("552 company-months and SIMULATED_COUNT; a company of the test side", the_test)
        self.assertGreaterEqual(stand_in.call_count, 2)
        for call in stand_in.call_args_list:
            self.assertIs(call.args[0], row)


if __name__ == "__main__":
    unittest.main()
