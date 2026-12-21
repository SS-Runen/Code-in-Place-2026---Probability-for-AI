"""Scores the Stage 6 locked-test results in comparable terms and quantifies small-sample confidence in the student's guesses, student-selected measures and model (reads tracked aggregate result files and two dictionary tables of the tracked Stage 5 report; writes one JSON summary, one Markdown report of the AI and two figures).

Written on 2026-12-20 and 2026-12-21 by Claude Fable 5.2 (main conversation in Claude Code) and continued from 2026-12-21 by Claude Opus 5.5 (main conversation in Claude Code, forked from Fable's conversation after Fable's usage credits ran out; see the project's log from entry 329 on), at the student's orders of 2026-12-20 ("Find out how to score the models with metrics that are as comparable as possible given the results. Honestly state when model measures of performance or accuracy cannot be compared." and "score or at least check how correct my guesses and model for how to predict monthly highest and lowest prices was, then to quantify the confidence I may have in the final results"). The student also ordered: assume the model scoring and implementation were correct until evidence shows otherwise. So this program re-scores nothing and opens no price, no company identifier and no model file. It reads only aggregate files that are tracked in git under `Data pipeline/Replication snapshots/`: the seven scored Stage 6 step summaries (S1 to S4, S6 to S8), the S5 summary (the models refitted to 2022-12), the roster lock (the models frozen at 2018-12), the open Q1_18 cross-validation comparison, the Stage 5 summary that holds the pre-test thresholds, and the tracked copy of the opening ledger. From the tracked Stage 5 report in `Data analysis/` it copies, unchanged, the rows of two dictionary tables (the input features; the roster entries), so that its own report can be read alone; it takes no number from that report.

What the program adds to the saved results (every choice below is the AI's unless a line says it was fixed before the test):

1. Model and input inventory. One line per frozen model (entry, view, training cutoff) with its input features, parameter count, chosen hyperparameters and the spread of its predictions on its own training rows. A model whose predictions have a standard deviation below `CONSTANT_PREDICTION_SD_TOL` for both outputs on its training rows is flagged as a constant predictor: such a model does not use its inputs, so its test score says nothing about those inputs.

2. Comparable scores. The course's score is the mean log10 probability density, first per company, then weighted over companies by inverse draw probability. Raw scores of different evaluation sets are not comparable (the rows differ, and so does the score of a reference that uses no measure). The comparable quantity is the paired difference to a reference on identical rows: `gain = score(model) - score(reference)`, in log10 units per company-month; `10**gain` is the factor on the geometric-mean probability density. Two references exist: `null_ref` (constant centre, same spread model as the candidate: under the primary head that spread uses last month's price range and the company's size) and the intercept-only null (constant centre and constant spread: no price information anywhere).

3. Small-sample inference (the saved results use the normal distribution on `max(SE_company, SE_time_block)`). Here each standard error gets Student-t reference with its own degrees of freedom, and the less certain of the two is reported. Company SE: df = effective number of terms in the weighted variance estimate minus 1, where the effective number is `min(Kish n_eff, two-class Satterthwaite)`; the two-class Satterthwaite number `(sum a_i^2)^2 / sum a_i^4` takes every Taiwan company at one common weight and every US company at another, the US share of the weight being solved from the saved pooled, Taiwan and US scores. Time-block SE: it is the standard error of the mean of B block-level differences (B = 5), so df = B - 1 = 4. Reported per comparison: the 95% interval (the wider of the two), the one-sided confidence that the true gain is above zero and above the pre-test smallest gain worth collecting (the value closer to 50% of the two), and the smallest true gain that a one-sided 5% test would have detected with 80% probability (noncentral t; the larger of the two). For a cell with both markets the exact Satterthwaite number `tr(Q)^2 / tr(Q^2)` of the variance estimator under two weight classes with one common variance (`exact_df_of_weighted_variance`) is reported beside the degrees of freedom used, as a cross-check only. In such a cell the saved company standard error is first multiplied by `1 / sqrt(expected_ratio_of_saved_company_variance)`: the saved formula `n / (n - 1) * sum a_i^2 (d_i - d_bar)^2` has an expected value below the true variance of the weighted mean when a few companies carry much of the weight (the report lists the ratio of every cell). `coverage_of_weighted_mean_interval` computes, without simulation, how often a nominal 95% interval holds the true gain for independent normal differences, for the saved method and for this module's; the report prints both. The formulas of this item and of items 5 and 6 were derived a second time, from the problem statements alone, by the helper `blind-checker` (Claude Fable 5.2, effort max, 2026-12-20), which did not see this program; the unit tests hold the values it reported as reference numbers.

4. Verdicts and multiplicity. "Gain shown" needs a one-sided 95% lower bound above zero and survival of Benjamini-Hochberg at 5% inside the stated family of comparisons (Benjamini-Yekutieli is reported beside it; exact `fractions.Fraction` comparisons); a lower bound above zero that does not survive is "Exploratory signal (unadjusted)". "No gain worth collecting" needs a one-sided 95% upper bound below the pre-test smallest gain worth collecting. Everything else is "Cannot tell". A Kish effective company count below 30 carries the label "not established for the frame".

5. The course's two-story comparison (the method of the student's own notebook, cells 27 to 34, in general form): story "no gain" puts the test gain at Normal(0, SE_test^2); story "gain as in training" puts it at Normal(gain_training, SE_training^2 + SE_test^2); the gap of the two log10 densities at the observed test gain says which story the test favours, and the smallest gap any test result could have given says how much the test could have favoured "no gain" at all.

6. Months below the reference, and the student's failure months. For a model and its reference, the program counts the months in which the model's company-weighted score of the month is below the reference's, with a Wilson interval on a sample size reduced for serial dependence of the monthly indicator. A month for which the saved files hold no monthly value (fewer scored companies than the opening program's floor for publishing one) cannot be counted; every row reports how many such months there were. The student's definition of a failure month (the student's words of 2026-12-21, constant `STUDENT_DEFINITION_OF_A_FAILURE_MONTH`) speaks of every selected measure in a month, and the saved files hold monthly results per model, not per measure. So the count is an upper bound: a month in which the model that was given the selected measures together scored above its reference is taken as a month in which the measures were useful (luck included), and the failure months are among the other months. For the models with the student's fixed measures, the guess of 10% or less is called confirmed on a set only when the upper end of the 95% interval of the share of months below the reference is at most 10% (`failure_month_guess_status`); a share of at most 10% whose interval reaches above 10% holds for the counted months only; a share above 10% leaves the guess undecided, neither confirmed nor refuted. Until 2026-12-21 this program called a month below the reference a "failure month"; that reading was the AI's proposal, and the student's definition replaced it.

7. The saved winner tables. For every evaluation set: the entry that the rule fixed before the test selected, and the saved paired differences between the candidates of one table (for example the entries that use no past prices, compared with each other), with the inference of item 3.

Bounds: every input is one JSON or TSV file of at most `MAX_INPUT_BYTES` bytes, read once; no array grows with anything but the number of saved results (a few hundred) and months (at most a few hundred). Functions that compute are pure; the clock, the disk and matplotlib are touched only in `main`, `default_paths`, `read_bounded`, `load_inputs`, `write_text_guarded` and `write_figures`.

Run: `python -I -B "Data pipeline/stages/stage6_guess_scoring_and_confidence.py"` from the project folder or anywhere (paths are found from this file). `--check` recomputes and compares with the saved JSON without writing. An existing output with other content is replaced only with `--overwrite`.

Change of 2026-12-21 by helper `general-purpose` (Claude Opus 5.5, effort xhigh), standing in for `program-writer`, at the order of the main conversation (Claude Opus 5.5), 2026-12-21: the two sentences on the size of the primary result (section 0 of the report, "It holds N companies (... Taiwan + ... US), R company-months and M months.", and the offered paragraph for "The test", "It holds N companies (... Taiwan, ... US), R company-months and M months; ...") named as M only the counted months (`n_months`, the months with a published monthly value), while N and R are those of the evaluation cell, which also holds the rows of the months without a published monthly value. Both sentences now take M from the new function `_months_of_the_cell_text`: M = `n_months` + `n_months_without_a_published_value`, "1 month" in the singular; when at least one month has no published value, M is followed by "(C with a published monthly value)", C = `n_months`, and the range phrase before it says that its two months are "the first and the last month with a published monthly value". When no month lacks a published value, the two sentences are as before, except that a single month is now written "1 month" (before: "1 months")."""
import argparse
import datetime
import hashlib
import io
import json
import math
import os
import re
import sys
from fractions import Fraction
from pathlib import Path

PRIMARY_HEAD = "het_locked_d4c_uses_lag1_w_in_scale_only"
COMPANION_HEAD = "homo_no_lag"
HEADS = (PRIMARY_HEAD, COMPANION_HEAD)
HEAD_PLAIN = {
    PRIMARY_HEAD: "primary spread model (spread uses last month's price range and company size)",
    COMPANION_HEAD: "constant spread (the spread uses no price information)",
}
STEP_SUMMARY_FILES = (
    ("S1_OPEN_Q2_18", "stage6_sequenced_S1_OPEN_Q2_18_summary.json"),
    ("S2_OPEN_Q4_18", "stage6_sequenced_S2_OPEN_Q4_18_summary.json"),
    ("S3_OPEN_Q3_18", "stage6_sequenced_S3_OPEN_Q3_18_summary.json"),
    ("S4_SCORE_2018_MODELS_ON_2023_ONWARD", "stage6_sequenced_S4_SCORE_2018_MODELS_ON_2023_ONWARD_summary.json"),
    ("S6_OPEN_Q2_22", "stage6_sequenced_S6_OPEN_Q2_22_summary.json"),
    ("S7_OPEN_Q4_22", "stage6_sequenced_S7_OPEN_Q4_22_summary.json"),
    ("S8_OPEN_Q3_22", "stage6_sequenced_S8_OPEN_Q3_22_summary.json"),
)
BASE_STEPS = ("S1_OPEN_Q2_18", "S2_OPEN_Q4_18", "S3_OPEN_Q3_18", "S6_OPEN_Q2_22", "S7_OPEN_Q4_22", "S8_OPEN_Q3_22")
SLICE_STEP = "S4_SCORE_2018_MODELS_ON_2023_ONWARD"
S5_FILE = "stage6_sequenced_S5_OPEN_Q1_22_AND_FIT_2022_VARIANTS_summary.json"
LOCK_FILE = "stage6_roster_lock_v1.json"
Q1_18_FILE = "stage5_q1_18_model_comparison_summary.json"
STAGE5_FILE = "stage5_evaluate_value_summary.json"
LEDGER_FILE = "opening_ledger.tsv"
STAGE5_REPORT_NAME = "Stage5_Q1_18_Feature_Assessment_and_Stage6_Test_Roster.md"
STAGE5_FEATURE_DICTIONARY_HEADING = "### 2.0 Plain-English Feature Dictionary"
STAGE5_MODEL_DICTIONARY_HEADING = "### 3.0 Plain-English Model & Workspace Dictionary"
PRIMARY_SUBSETS = ("tw_test_a", "open_train")
FIXED8 = "cell46::joint_tw_us_primary::cell46_tanh_128"
FIXED14 = "cell46::us_adapted_primary::cell46_tanh_128"
STUDENT_FIXED_ENTRIES = (FIXED8, FIXED14)
ENTRY_PLAIN = {
    FIXED8: "Student's network, student's 8 fixed measures (Taiwan + US)",
    FIXED14: "Student's network, student's 14 fixed measures (US only)",
    "cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128": "Student's network, auto-selected non-price measures (Taiwan + US)",
    "cell46_bp::us_sec_non_price::bp_fs_cell46_tanh_128": "Student's network, auto-selected non-price measures (US only)",
    "cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128": "Student's network, auto-selected inputs incl. past prices (Taiwan + US)",
    "cell46_bp::us_sec_all_causal::bp_fs_cell46_tanh_128": "Student's network, auto-selected inputs incl. past prices (US only)",
    "cell46_bp::pooled_non_price_shared::bp_fs_gated_linear": "AI gated linear model, auto-selected non-price measures (Taiwan + US)",
    "ai_seq::pooled_all_causal_shared::fs_causal_residual_gru": "AI recurrent model (GRU), inputs incl. past prices (Taiwan + US)",
    "ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge": "AI smoothed linear model (EWMA ridge), inputs incl. past prices (Taiwan + US)",
    "ai_seq::us_sec_all_causal::fs_causal_ewma_ridge": "AI smoothed linear model (EWMA ridge), inputs incl. past prices (US only)",
}
ENTRY_SHORT = {
    FIXED8: "Student's network + 8 fixed measures",
    FIXED14: "Student's network + 14 fixed measures (US)",
    "cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128": "Student's network + auto-selected non-price measures",
    "cell46_bp::us_sec_non_price::bp_fs_cell46_tanh_128": "Student's network + auto-selected non-price (US)",
    "cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128": "Student's network + auto-selected inputs incl. past prices",
    "cell46_bp::us_sec_all_causal::bp_fs_cell46_tanh_128": "Student's network + auto-selected incl. past prices (US)",
    "cell46_bp::pooled_non_price_shared::bp_fs_gated_linear": "AI gated linear + auto-selected non-price measures",
    "ai_seq::pooled_all_causal_shared::fs_causal_residual_gru": "AI recurrent model (GRU) incl. past prices",
    "ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge": "AI smoothed linear model incl. past prices",
    "ai_seq::us_sec_all_causal::fs_causal_ewma_ridge": "AI smoothed linear model incl. past prices (US)",
}
ENTRY_FIGURE_LABEL = {
    FIXED8: "Student's network,\n8 fixed measures",
    FIXED14: "Student's network,\n14 fixed measures (US)",
    "cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128": "Student's network,\nselector's non-price measures",
    "cell46_bp::us_sec_non_price::bp_fs_cell46_tanh_128": "Student's network,\nselector's non-price measures (US)",
    "cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128": "Student's network,\nselector's inputs incl. past prices",
    "cell46_bp::us_sec_all_causal::bp_fs_cell46_tanh_128": "Student's network,\nselector's inputs incl. past prices (US)",
    "cell46_bp::pooled_non_price_shared::bp_fs_gated_linear": "AI gated linear model,\nselector's non-price measures",
    "ai_seq::pooled_all_causal_shared::fs_causal_residual_gru": "AI recurrent model (GRU),\nincl. past prices",
    "ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge": "AI smoothed linear model,\nincl. past prices",
    "ai_seq::us_sec_all_causal::fs_causal_ewma_ridge": "AI smoothed linear model,\nincl. past prices (US)",
}
FEATURE_PLAIN = {
    "imf_real_gdp_growth": "real (inflation-adjusted) GDP growth of the home economy, % per year (annual, IMF)",
    "home_m2_12m_pct": "12-month growth of the home economy's broad money supply M2, %",
    "home_cb_balance_sheet_12m_pct": "12-month growth of the home central bank's balance sheet, %",
    "imf_gov_revenue_gdp": "general government revenue, % of GDP (annual, IMF)",
    "imf_gov_balance_gdp": "general government surplus (+) or deficit (-), % of GDP (annual, IMF)",
    "imf_gov_debt_gdp": "general government gross debt, % of GDP (annual, IMF)",
    "imf_current_account_gdp": "current-account balance, % of GDP (annual, IMF)",
    "share_issuance_12m": "12-month log change of the company's shares outstanding (issuance +, buybacks -)",
    "us_rdpi_12m_pct": "12-month growth of US real disposable personal income, %",
    "operating_margin": "operating income / revenue, trailing 12 months",
    "gross_profitability": "gross profit / total assets, trailing 12 months",
    "debt_to_assets": "total debt / total assets",
    "net_debt_to_assets": "(total debt - cash) / total assets",
    "cash_to_assets": "cash and equivalents / total assets",
    "lag1_w_gap": "the company's own price range of the previous month, ln(high/low) (a past-price input)",
    "lag1_m_direction": "the company's own `m` of the previous month: where its price range lay relative to the close before (a past-price input)",
    "wg_svar": "US stock-market variance of daily returns in the month (computed from market prices)",
    "wg_baa_aaa_spread": "Baa minus Aaa corporate bond yield spread, percentage points",
    "epu_global_index": "global economic policy uncertainty index (news based)",
    "ecb_ciss_monthly": "ECB composite indicator of systemic financial stress, 0 to 1",
    "home_10y_yield": "10-year government bond yield of the home economy, %",
    "earnings_yield": "trailing 12-month earnings / price (contains the price)",
    "trailing_12m_div_yield": "trailing 12-month dividends / price (contains the price)",
    "book_to_market": "book equity / market value (contains the price)",
    "real_2025_usd_dollar_volume": "the month's traded value (dollar volume) in constant 2025 US dollars (contains the price)",
    "roa": "net income / total assets",
    "roe": "net income / equity",
    "asset_growth_12m": "12-month growth of total assets",
    "debt_ex_op_lease_to_assets_ex_rou": "debt without operating leases / assets without lease assets",
}
SET_KIND_PLAIN = {
    "Q2": "new companies, same years as the training data",
    "Q4": "new companies, later years",
    "Q3": "training companies, later years",
}
MAX_INPUT_BYTES = 64 * 1024 * 1024
CONSTANT_PREDICTION_SD_TOL = 1e-6
ARITHMETIC_TOL = 1e-9
N_EFF_MIN_FOR_FRAME = 30.0
GUESSED_MAX_FAILURE_SHARE = 0.10
# The student's own words (message to the AI of 2026-12-21). They replace the reading that the AI had proposed on 2026-12-20 (a month in which a model scores below its reference).
STUDENT_DEFINITION_OF_A_FAILURE_MONTH = "A failure month is a month where none of the metrics I selected was a useful or highly correlated predictor of the monthly share price highest and lowest value."
GUESS_STATUS_CONFIRMED = "Confirmed by the upper bound"
GUESS_STATUS_IN_SAMPLE = "Holds for the counted months; not established beyond them"
GUESS_STATUS_UNDECIDED = "Not decided by the saved results"
GUESS_STATUS_CONSTANT = "Not a test of the measures (constant predictor)"
ALPHA_ONE_SIDED = 0.05
POWER_FOR_DETECTABLE_GAIN = 0.80
FDR_LEVEL = Fraction(1, 20)
SCHEMA_VERSION = "stage6_guess_scoring_and_confidence_v2"
OUT_JSON_NAME = "stage6_guess_scoring_and_confidence_summary.json"
OUT_REPORT_NAME = "Stage6_Guess_Scoring_and_Confidence_Report_by_Claude.md"
FIGURE_1_NAME = "figure_1_gain_over_reference_on_new_companies_after_2018.png"
FIGURE_2_NAME = "figure_2_monthly_gain_of_the_8_fixed_measures.png"


class InputTooLargeError(RuntimeError):
    """An input file is larger than `MAX_INPUT_BYTES`; the program refuses to load it."""


class OutputExistsError(RuntimeError):
    """An output file exists with other content and `--overwrite` was not given."""


# ----------------------------------------------------------------------------------------------------------------------
# Pure statistics
# ----------------------------------------------------------------------------------------------------------------------

def _stats():
    """Imports scipy.stats and scipy.optimize lazily so that importing this module stays cheap. Returns (stats, optimize)."""
    from scipy import optimize, stats
    return stats, optimize


def us_weight_share_from_subgroup_scores(pooled_score, tw_score, us_score, min_gap=1e-6):
    """Solves the share u of the total company weight that lies on US companies from `pooled = u * us + (1 - u) * tw`. Returns None when the Taiwan and US scores are closer than `min_gap` (the equation cannot be solved then) or when any input is missing. The result is not clipped to the range 0 to 1: saved scores that are not consistent with a weighted mean give a share below 0 or above 1, and `cell_context` builds no two-class picture from such a share. Pure."""
    if pooled_score is None or tw_score is None or us_score is None:
        return None
    gap = float(us_score) - float(tw_score)
    if abs(gap) < min_gap:
        return None
    return (float(pooled_score) - float(tw_score)) / gap


def satterthwaite_terms_two_class(n_tw, n_us, share_us):
    """Effective number of terms `(sum a_i^2)^2 / sum a_i^4` of the weighted variance estimate `sum a_i^2 (d_i - d_bar)^2` when every one of `n_tw` Taiwan companies has normalized weight `(1 - share_us) / n_tw` and every one of `n_us` US companies has `share_us / n_us`. With equal weights over n companies it returns n. Pure."""
    n_tw = int(n_tw)
    n_us = int(n_us)
    if n_tw <= 0 and n_us <= 0:
        raise ValueError("no companies")
    sum_a2 = 0.0
    sum_a4 = 0.0
    if n_us > 0:
        a = float(share_us) / n_us if n_tw > 0 else 1.0 / n_us
        sum_a2 += n_us * a ** 2
        sum_a4 += n_us * a ** 4
    if n_tw > 0:
        a = (1.0 - float(share_us)) / n_tw if n_us > 0 else 1.0 / n_tw
        sum_a2 += n_tw * a ** 2
        sum_a4 += n_tw * a ** 4
    return (sum_a2 ** 2) / sum_a4


def kish_two_class(n_tw, n_us, share_us):
    """Kish effective company count `1 / sum a_i^2` under the same two-class weights as `satterthwaite_terms_two_class`. Used only to show how far the two-class picture is from the saved Kish count. Raises ValueError when there is no company, as `satterthwaite_terms_two_class` does. Pure."""
    n_tw = int(n_tw)
    n_us = int(n_us)
    sum_a2 = 0.0
    if n_us > 0:
        a = float(share_us) / n_us if n_tw > 0 else 1.0 / n_us
        sum_a2 += n_us * a ** 2
    if n_tw > 0:
        a = (1.0 - float(share_us)) / n_tw if n_us > 0 else 1.0 / n_tw
        sum_a2 += n_tw * a ** 2
    if sum_a2 == 0.0:
        raise ValueError("no companies")
    return 1.0 / sum_a2


def company_degrees_of_freedom(n_tw, n_us, n_eff_kish, share_us):
    """Degrees of freedom for the Student-t reference of the company standard error: `min(Kish n_eff, two-class Satterthwaite terms) - 1` when both markets are present and the US weight share is known and inside (0, 1); otherwise `Kish n_eff - 1`. Never below 1. Returns (df, basis text). Pure."""
    n_eff_kish = float(n_eff_kish)
    if int(n_tw) > 0 and int(n_us) > 0 and share_us is not None and 0.0 < float(share_us) < 1.0:
        terms = min(n_eff_kish, satterthwaite_terms_two_class(n_tw, n_us, share_us))
        basis = "min(Kish n_eff, two-class Satterthwaite terms) - 1"
    else:
        terms = n_eff_kish
        basis = "Kish n_eff - 1"
    return max(1.0, terms - 1.0), basis


def exact_df_of_weighted_variance(classes):
    """Exact Satterthwaite degrees of freedom `2 E[V]^2 / Var[V]` of the variance estimator `V = c * sum a_i^2 (d_i - d_bar)^2` with `d_bar = sum a_i d_i`, for independent normal `d_i` that share one variance, when the weights fall into classes: `classes` is a list of (number of observations, weight of each observation) and the weights must sum to 1. `V = c e'Qe` with `Q = B'DB`, `B = I - 1a'`, `D = diag(a_i^2)`, so the number is `tr(Q)^2 / tr(Q^2)` with `tr(Q) = sum_i a_i^2 (1 - 2 a_i + s2)`, `tr(Q^2) = sum_ij a_i^2 a_j^2 (delta_ij - a_i - a_j + s2)^2` and `s2 = sum_i a_i^2`; both traces are summed class by class, so the cost does not grow with the number of observations. With n equal weights it returns n - 1; with one observation it returns 0. It is reported beside `company_degrees_of_freedom` as a cross-check and is not used for the intervals. Pure."""
    cls = [(int(n), float(a)) for n, a in classes if int(n) > 0]
    if not cls:
        raise ValueError("no observations")
    if abs(sum(n * a for n, a in cls) - 1.0) > 1e-9:
        raise ValueError("the weights must sum to 1")
    s2 = sum(n * a * a for n, a in cls)
    tr_q = sum(n * a * a * (1.0 - 2.0 * a + s2) for n, a in cls)
    tr_q2 = 0.0
    for k, (n_k, a_k) in enumerate(cls):
        tr_q2 += n_k * a_k ** 4 * (1.0 - 2.0 * a_k + s2) ** 2
        tr_q2 += n_k * (n_k - 1) * a_k ** 4 * (s2 - 2.0 * a_k) ** 2
        for l, (n_l, a_l) in enumerate(cls):
            if l != k:
                tr_q2 += n_k * n_l * a_k ** 2 * a_l ** 2 * (s2 - a_k - a_l) ** 2
    if not (tr_q2 > 0.0):
        return 0.0
    return (tr_q ** 2) / tr_q2


def expected_ratio_of_saved_company_variance(classes):
    """Expected value of the saved squared company standard error `V = n / (n - 1) * sum a_i^2 (d_i - d_bar)^2` (the formula of `compute_paired_score_difference_se` in `core/scoring.py`) divided by the true variance of the weighted mean `d_bar = sum a_i d_i`, for independent `d_i` that share one variance. `classes` is a list of (number of observations, weight of each observation); the weights must sum to 1. The value is `n / (n - 1) * (1 + p2 - 2 * p3 / p2)` with `p_k = sum a_i^k`. It is 1 for equal weights and below 1 when a few observations carry much of the weight: such an observation pulls the weighted mean towards its own value, so its squared residual comes out too small. Pure."""
    cls = [(int(n), float(a)) for n, a in classes if int(n) > 0]
    n = sum(c for c, _ in cls)
    if n < 2:
        raise ValueError("need at least 2 observations")
    if abs(sum(c * a for c, a in cls) - 1.0) > 1e-9:
        raise ValueError("the weights must sum to 1")
    p2 = sum(c * a ** 2 for c, a in cls)
    p3 = sum(c * a ** 3 for c, a in cls)
    return n / (n - 1.0) * (1.0 + p2 - 2.0 * p3 / p2)


def coverage_of_weighted_mean_interval(classes, multiplier):
    """Probability that the interval `d_bar +/- multiplier * sqrt(V)` holds the true mean, where `d_bar = sum a_i d_i` and `V = n / (n - 1) * sum a_i^2 (d_i - d_bar)^2` is the saved squared company standard error, for independent normal `d_i` that share one mean and one variance. `classes` is a list of (number of observations, weight of each observation); the weights must sum to 1. Computed, not simulated: the interval misses exactly when the quadratic form `d'Bd` with `B = aa' - multiplier^2 * n / (n - 1) * (I - a1') diag(a_i^2) (I - 1a')` is positive, and the probability of that is one integral (Imhof's inversion of the characteristic function of a weighted sum of chi-square variables). The eigenvalues of B are `-multiplier^2 * n / (n - 1) * a_k^2` with multiplicity `n_k - 1` for every class k, plus the eigenvalues of B on the span of the class indicators (a matrix with one row per class), so the cost does not grow with the number of observations. With equal weights the result is `2 * T(multiplier; n - 1) - 1`, T being the Student-t distribution function. Raises ArithmeticError when the integral does not converge to 1e-6. Pure."""
    import numpy as np
    from scipy import integrate
    cls = [(int(n), float(a)) for n, a in classes if int(n) > 0]
    n = sum(c for c, _ in cls)
    if n < 2:
        raise ValueError("need at least 2 observations")
    if abs(sum(c * a for c, a in cls) - 1.0) > 1e-9:
        raise ValueError("the weights must sum to 1")
    if not (float(multiplier) > 0.0):
        raise ValueError("the multiplier must be positive")
    kappa = float(multiplier) ** 2 * n / (n - 1.0)
    k = len(cls)
    s = [a * math.sqrt(c) for c, a in cls]
    on_span = np.zeros((k, k))
    for i in range(k):
        for j in range(k):
            m_ij = 0.0
            for h, (c_h, a_h) in enumerate(cls):
                left = (1.0 / math.sqrt(cls[i][0]) if h == i else 0.0) - s[i]
                right = (1.0 / math.sqrt(cls[j][0]) if h == j else 0.0) - s[j]
                m_ij += c_h * a_h * a_h * left * right
            on_span[i, j] = s[i] * s[j] - kappa * m_ij
    eigen = [(float(x), 1.0) for x in np.linalg.eigvalsh(on_span)] + [(-kappa * a * a, float(c - 1)) for c, a in cls if c > 1]
    scale = max(abs(x) for x, _ in eigen)
    lam = np.array([x / scale for x, _ in eigen])
    mult = np.array([m for _, m in eigen])
    slope_at_zero = 0.5 * float(np.sum(mult * lam))

    def integrand(u):
        if u < 1e-12:
            return slope_at_zero
        theta = 0.5 * float(np.sum(mult * np.arctan(lam * u)))
        log_rho = 0.25 * float(np.sum(mult * np.log1p((lam * u) ** 2)))
        return math.sin(theta) * math.exp(-log_rho) / u

    value, abs_error = integrate.quad(integrand, 0.0, math.inf, limit=800, epsabs=1e-13, epsrel=1e-11)
    if not (abs_error < 1e-6):
        raise ArithmeticError("the coverage integral did not converge (error estimate %r)" % abs_error)
    return 0.5 - value / math.pi


def minimal_detectable_gain(se, df, alpha=ALPHA_ONE_SIDED, power=POWER_FOR_DETECTABLE_GAIN):
    """Smallest true gain that a one-sided level-`alpha` Student-t test with `df` degrees of freedom and standard error `se` detects with probability `power` (noncentral t). Returns None when `se` is not positive. Pure."""
    if se is None or not (se > 0) or not (df > 0):
        return None
    stats, optimize = _stats()
    t_crit = float(stats.t.ppf(1.0 - alpha, df))

    def gap(nc):
        return float(stats.nct.sf(t_crit, df, nc)) - power

    nc = optimize.brentq(gap, 0.0, 60.0, xtol=1e-10)
    return float(nc) * float(se)


def _closest_to_half(values):
    """Returns the value closest to 0.5 among the non-missing values, or None. Pure."""
    present = [v for v in values if v is not None]
    if not present:
        return None
    return min(present, key=lambda v: abs(v - 0.5))


def small_sample_inference(delta, se_company, df_company, se_time_block, n_time_blocks, delta_min, company_se_factor=1.0):
    """Student-t inference for one paired gain `delta` that has a company standard error (reference t with `df_company`) and a time-block standard error (reference t with `n_time_blocks - 1`). The saved company standard error is multiplied by `company_se_factor` before it is used: 1 leaves it as saved; `cell_context` supplies the factor that removes its expected downward bias under unequal company weights. The less certain of the two standard errors is reported for every quantity: confidences closest to 50%, the larger two-sided p, the wider interval, the larger smallest detectable gain. A standard error that is missing or not positive is left out; with none usable, every result is None. Pure.

    Returned keys: `delta`, `factor_on_density` (10**delta), `se_company_as_saved`, `company_se_factor`, `se_company_used`, `se_time_block`, `df_company`, `df_time_block`, `t_company`, `t_time_block`, `conf_gain_above_zero` (one-sided), `conf_gain_above_delta_min`, `p_two_sided`, `p_one_sided_gain` (1 - conf_gain_above_zero), `ci95_low`, `ci95_high`, `lower_one_sided_95`, `upper_one_sided_95`, `binding_for_ci95` ("company" or "time_block"), `smallest_detectable_gain_80pct`, `normal_conf_gain_above_zero_as_saved_method` (normal reference on the larger of the two standard errors as saved, the method of the saved results, for comparison)."""
    stats, _ = _stats()
    out = {"delta": float(delta), "factor_on_density": 10.0 ** float(delta), "se_company_as_saved": None, "company_se_factor": float(company_se_factor), "se_company_used": None, "se_time_block": None, "df_company": None, "df_time_block": None, "t_company": None, "t_time_block": None, "conf_gain_above_zero": None, "conf_gain_above_delta_min": None, "p_two_sided": None, "p_one_sided_gain": None, "ci95_low": None, "ci95_high": None, "lower_one_sided_95": None, "upper_one_sided_95": None, "binding_for_ci95": None, "smallest_detectable_gain_80pct": None, "normal_conf_gain_above_zero_as_saved_method": None, "delta_min": None if delta_min is None else float(delta_min)}
    methods = []
    as_saved = []
    if se_company is not None and se_company > 0 and df_company is not None and df_company > 0:
        used = float(se_company) * float(company_se_factor)
        methods.append(("company", used, float(df_company)))
        as_saved.append(float(se_company))
        out["se_company_as_saved"] = float(se_company)
        out["se_company_used"] = used
        out["df_company"] = float(df_company)
        out["t_company"] = float(delta) / used
    if se_time_block is not None and se_time_block > 0 and n_time_blocks is not None and int(n_time_blocks) >= 2:
        methods.append(("time_block", float(se_time_block), float(int(n_time_blocks) - 1)))
        as_saved.append(float(se_time_block))
        out["se_time_block"] = float(se_time_block)
        out["df_time_block"] = float(int(n_time_blocks) - 1)
        out["t_time_block"] = float(delta) / float(se_time_block)
    if not methods:
        return out
    conf0 = [float(stats.t.cdf(float(delta) / se, df)) for _, se, df in methods]
    out["conf_gain_above_zero"] = _closest_to_half(conf0)
    out["p_one_sided_gain"] = 1.0 - out["conf_gain_above_zero"]
    if delta_min is not None:
        confd = [float(stats.t.cdf((float(delta) - float(delta_min)) / se, df)) for _, se, df in methods]
        out["conf_gain_above_delta_min"] = _closest_to_half(confd)
    out["p_two_sided"] = max(float(2.0 * stats.t.sf(abs(float(delta)) / se, df)) for _, se, df in methods)
    half95 = [(float(stats.t.ppf(0.975, df)) * se, name) for name, se, df in methods]
    half90 = [float(stats.t.ppf(1.0 - ALPHA_ONE_SIDED, df)) * se for _, se, df in methods]
    widest, binding = max(half95)
    out["ci95_low"] = float(delta) - widest
    out["ci95_high"] = float(delta) + widest
    out["binding_for_ci95"] = binding
    out["lower_one_sided_95"] = float(delta) - max(half90)
    out["upper_one_sided_95"] = float(delta) + max(half90)
    mdes = [minimal_detectable_gain(se, df) for _, se, df in methods]
    out["smallest_detectable_gain_80pct"] = max(m for m in mdes if m is not None)
    out["normal_conf_gain_above_zero_as_saved_method"] = float(stats.norm.cdf(float(delta) / max(as_saved)))
    return out


def base_verdict(inference, delta_min):
    """First step of the verdict, before multiplicity: "gain_candidate" (one-sided 95% lower bound above zero), "no_gain_worth_collecting" (one-sided 95% upper bound below `delta_min`), else "cannot_tell"; None when the bounds are missing. Also returns whether the upper bound is below zero (the model is worse than its reference at one-sided 95%, unadjusted). Pure."""
    low = inference.get("lower_one_sided_95")
    high = inference.get("upper_one_sided_95")
    if low is None or high is None:
        return None, False
    if low > 0.0:
        return "gain_candidate", False
    if delta_min is not None and high < float(delta_min):
        return "no_gain_worth_collecting", bool(high < 0.0)
    return "cannot_tell", False


def benjamini_hochberg_yekutieli(p_values, level=FDR_LEVEL):
    """Step-up false-discovery control over the list `p_values` at `level`: Benjamini-Hochberg (threshold `rank / m * level`) and Benjamini-Yekutieli (the same threshold divided by `1 + 1/2 + ... + 1/m`, valid under any dependence). Every comparison is exact: each float p-value is converted to its exact `Fraction`. Returns (reject_bh list, reject_by list, info dict). Pure."""
    m = len(p_values)
    if m == 0:
        return [], [], {"m": 0, "bh_largest_rank": 0, "by_largest_rank": 0, "bh_threshold_of_rank_1": None, "by_threshold_of_rank_1": None, "smallest_p": None}
    level = Fraction(level)
    harmonic = sum(Fraction(1, k) for k in range(1, m + 1))
    order = sorted(range(m), key=lambda i: (p_values[i], i))
    bh_rank = 0
    by_rank = 0
    for rank, idx in enumerate(order, start=1):
        p = Fraction(float(p_values[idx]))
        if p <= Fraction(rank, m) * level:
            bh_rank = rank
        if p <= Fraction(rank, m) * level / harmonic:
            by_rank = rank
    reject_bh = [False] * m
    reject_by = [False] * m
    for rank, idx in enumerate(order, start=1):
        reject_bh[idx] = rank <= bh_rank
        reject_by[idx] = rank <= by_rank
    info = {"m": m, "bh_largest_rank": bh_rank, "by_largest_rank": by_rank, "bh_threshold_of_rank_1": float(Fraction(1, m) * level), "by_threshold_of_rank_1": float(Fraction(1, m) * level / harmonic), "smallest_p": float(p_values[order[0]])}
    return reject_bh, reject_by, info


def two_story_gap(gain_test, se_test, gain_training, se_training):
    """The course's two-story comparison in general form. Story "no gain": test gain ~ Normal(0, se_test^2). Story "gain as in training": test gain ~ Normal(gain_training, se_training^2 + se_test^2). Returns the two scores (log10 density at the observed test gain), their gap (story "gain as in training" minus story "no gain"; +1 means ten times as likely under "gain as in training"), the smallest gap any test gain could have produced (reached at `gain_at_smallest_gap`), the probability of "gain as in training" when both stories start equally likely, and the probability under "no gain" of a gap at least as large as the observed one. With `se_training == 0` the gap is unbounded below and those two derived values are None. `likelihood_ratio` is `10**gap`, or None when that is beyond the largest float (a gap above about +308); the probability of "gain as in training" is then 1, and it is 0 for a gap below about -308. Pure."""
    stats, _ = _stats()
    se_test = float(se_test)
    se_training = float(se_training)
    if not (se_test > 0):
        raise ValueError("se_test must be positive")
    var_no = se_test ** 2
    var_eff = se_test ** 2 + se_training ** 2
    ln10 = math.log(10.0)

    def log10_normal(x, mean, var):
        return (-0.5 * math.log(2.0 * math.pi * var) - (x - mean) ** 2 / (2.0 * var)) / ln10

    score_no = log10_normal(float(gain_test), 0.0, var_no)
    score_eff = log10_normal(float(gain_test), float(gain_training), var_eff)
    gap = score_eff - score_no

    def pow10(x):
        try:
            return 10.0 ** x
        except OverflowError:
            return math.inf

    ratio = pow10(gap)
    out = {"score_no_gain": score_no, "score_gain_as_in_training": score_eff, "gap": gap, "likelihood_ratio": ratio if math.isfinite(ratio) else None, "prob_gain_as_in_training_if_equally_likely_before": 1.0 / (1.0 + pow10(-gap)), "smallest_possible_gap": None, "gain_at_smallest_gap": None, "prob_gap_at_least_observed_if_no_gain": None}
    if se_training > 0:
        d_star = -float(gain_training) * var_no / (var_eff - var_no)
        gap_min = 0.5 * math.log10(var_no / var_eff) - float(gain_training) ** 2 / (2.0 * se_training ** 2 * ln10)
        curvature = (1.0 / var_no - 1.0 / var_eff) / (2.0 * ln10)
        h = math.sqrt(max(0.0, (gap - gap_min) / curvature))
        out["smallest_possible_gap"] = gap_min
        out["gain_at_smallest_gap"] = d_star
        out["prob_gap_at_least_observed_if_no_gain"] = float(stats.norm.cdf((d_star - h) / se_test) + stats.norm.sf((d_star + h) / se_test))
    return out


def wilson_interval(share, n_eff, z=1.959963984540054):
    """Wilson score interval for a share estimated from `n_eff` (possibly fractional) independent observations. Returns (low, high). Pure."""
    if not (n_eff > 0):
        return None, None
    denom = 1.0 + z * z / n_eff
    centre = (share + z * z / (2.0 * n_eff)) / denom
    half = z * math.sqrt(share * (1.0 - share) / n_eff + z * z / (4.0 * n_eff * n_eff)) / denom
    return max(0.0, centre - half), min(1.0, centre + half)


def months_below_reference_share(model_month_scores, reference_month_scores, guessed_max_share=GUESSED_MAX_FAILURE_SHARE):
    """Share of months in which the model's monthly score is below the reference's. Months where either value is missing are left out, and the months that remain are taken as one consecutive series for the autocorrelation. The Wilson 95% interval uses `n_eff = n * (1 - r1) / (1 + r1)`, not below 2, when the lag-1 autocorrelation `r1` of the monthly below-reference indicator is positive (else n). `prob_at_least_this_many_if_true_share_were_the_guessed_share` is the binomial probability of at least `floor(share * floor(n_eff))` months below the reference in `floor(n_eff)` months when every month is below it with probability `guessed_max_share` (the floor is taken after adding 1e-9, so that a product such as `(k / n) * n` that floating-point arithmetic leaves just below the whole number k still gives k). Pure."""
    stats, _ = _stats()
    diffs = [float(a) - float(b) for a, b in zip(model_month_scores, reference_month_scores) if a is not None and b is not None]
    n = len(diffs)
    if n == 0:
        return {"n_months": 0, "n_months_below_reference": 0, "share_below_reference": None, "lag1_autocorrelation": None, "n_eff_months": None, "wilson95_low": None, "wilson95_high": None, "prob_at_least_this_many_if_true_share_were_the_guessed_share": None, "mean_monthly_gain": None, "median_monthly_gain": None, "guessed_max_share": guessed_max_share}
    ind = [1.0 if d < 0.0 else 0.0 for d in diffs]
    k = int(sum(ind))
    share = k / n
    r1 = None
    if n >= 3:
        mean = share
        var = sum((x - mean) ** 2 for x in ind)
        if var > 0:
            r1 = sum((ind[i] - mean) * (ind[i + 1] - mean) for i in range(n - 1)) / var
    n_eff = float(n)
    if r1 is not None and r1 > 0:
        n_eff = max(2.0, n * (1.0 - r1) / (1.0 + r1))
    low, high = wilson_interval(share, n_eff)
    n_int = max(1, int(math.floor(n_eff)))
    k_int = int(math.floor(share * n_int + 1e-9))
    tail = float(stats.binom.sf(k_int - 1, n_int, guessed_max_share))
    ordered = sorted(diffs)
    median = ordered[n // 2] if n % 2 == 1 else 0.5 * (ordered[n // 2 - 1] + ordered[n // 2])
    return {"n_months": n, "n_months_below_reference": k, "share_below_reference": share, "lag1_autocorrelation": r1, "n_eff_months": n_eff, "wilson95_low": low, "wilson95_high": high, "prob_at_least_this_many_if_true_share_were_the_guessed_share": tail, "mean_monthly_gain": sum(diffs) / n, "median_monthly_gain": median, "guessed_max_share": guessed_max_share}


def failure_month_guess_status(share_below_reference, wilson95_high, constant_predictor, guessed_max_share=GUESSED_MAX_FAILURE_SHARE):
    """What the months below the reference say about the student's guess that failure months (in the student's definition, `STUDENT_DEFINITION_OF_A_FAILURE_MONTH`) make up `guessed_max_share` of the months or less, for a model that was given the student's fixed measures. The failure months are among the months in which that model scored below its reference, so the share of months below the reference is an upper bound on the share of failure months. Returns `GUESS_STATUS_CONSTANT` for a model that predicts a constant (it does not use the measures, so nothing is tested); `GUESS_STATUS_CONFIRMED` when even the upper end of the 95% interval of the share (`wilson95_high`) is at most `guessed_max_share`; `GUESS_STATUS_IN_SAMPLE` when the share itself is at most `guessed_max_share` and its interval reaches above; `GUESS_STATUS_UNDECIDED` in every other case, also when the share is missing: a share above `guessed_max_share` neither confirms nor refutes the guess, because the saved files do not say in how many of those months a single measure was useful or highly correlated. Pure."""
    if constant_predictor:
        return GUESS_STATUS_CONSTANT
    if share_below_reference is None or float(share_below_reference) > float(guessed_max_share):
        return GUESS_STATUS_UNDECIDED
    if wilson95_high is not None and float(wilson95_high) <= float(guessed_max_share):
        return GUESS_STATUS_CONFIRMED
    return GUESS_STATUS_IN_SAMPLE


# ----------------------------------------------------------------------------------------------------------------------
# Pure extraction from the loaded summaries
# ----------------------------------------------------------------------------------------------------------------------

def _as_list(obj):
    """Returns the values of a dict or the list itself. Pure."""
    if isinstance(obj, dict):
        return list(obj.values())
    return list(obj or [])


def set_kind_of(eval_label):
    """Maps an evaluation label such as "Q4_18" or "Q4_18_rows_of_Q4_22" to its quadrant kind "Q2", "Q3" or "Q4". Pure."""
    return str(eval_label)[:2]


def extract_inventory(lock, s5_summary):
    """One row per frozen model of the roster lock (2018-12) and of the S5 summary (2022-12): entry, view, cutoff, features, parameter count, training rows, chosen hyperparameters, spread of the predictions on the training rows and the constant-predictor flag. Pure."""
    rows = []
    for source in (lock, s5_summary):
        for fp in _as_list(source.get("model_fingerprints")):
            sd_m = fp.get("train_pred_m_sd")
            sd_z = fp.get("train_pred_z_sd")
            constant = bool(sd_m is not None and sd_z is not None and float(sd_m) < CONSTANT_PREDICTION_SD_TOL and float(sd_z) < CONSTANT_PREDICTION_SD_TOL)
            rows.append({"entry_key": fp.get("entry_key"), "view": fp.get("view"), "train_cutoff_month": fp.get("train_cutoff_month"), "result_id": fp.get("result_id"), "features": list(fp.get("features") or []), "n_features": len(fp.get("features") or []), "n_params": fp.get("n_params"), "n_train_rows": fp.get("n_train_rows"), "student_t_df_for_m": fp.get("fixed_m_df"), "best_hparams": fp.get("best_hparams"), "inner_cv_kind": fp.get("inner_cv_kind"), "train_pred_m_sd": sd_m, "train_pred_z_sd": sd_z, "predictions_constant_on_training_rows": constant, "is_refit_variant": fp.get("is_refit_variant")})
    rows.sort(key=lambda r: (str(r["entry_key"]), str(r["view"]), str(r["train_cutoff_month"])))
    return rows


def feature_changes_between_cutoffs(inventory):
    """For every (entry, view) with a 2018-12 and a 2022-12 model: the features dropped and added by the refit. Pure."""
    by_key = {}
    for row in inventory:
        by_key.setdefault((row["entry_key"], row["view"]), {})[row["train_cutoff_month"]] = row
    out = []
    for (entry, view), cut in sorted(by_key.items()):
        if "2018-12" in cut and "2022-12" in cut:
            old = cut["2018-12"]["features"]
            new = cut["2022-12"]["features"]
            out.append({"entry_key": entry, "view": view, "n_features_2018": len(old), "n_features_2022": len(new), "dropped": [f for f in old if f not in new], "added": [f for f in new if f not in old], "constant_2018": cut["2018-12"]["predictions_constant_on_training_rows"], "constant_2022": cut["2022-12"]["predictions_constant_on_training_rows"]})
    return out


def extract_result_records(step_id, summary):
    """Flattens one scored step summary into one record per (result, scale head in `HEADS`). No value is changed. Pure."""
    records = []
    for res in summary.get("results") or []:
        rs = res.get("result_scalars") or {}
        pai = res.get("pai_secondary_diagnostics") or {}
        w2w4 = pai.get("w2_w4_decomposed_and_directional") or {}
        direction = w2w4.get("directional_m_gt_0") or {}
        w1 = pai.get("w1_conditional_independence") or {}
        for head in HEADS:
            h = (res.get("scale_heads") or {}).get(head)
            if not h:
                continue
            records.append({
                "step_id": step_id, "model_cutoff": summary.get("model_cutoff"), "eval_label": res.get("eval_label"), "set_kind": set_kind_of(res.get("eval_label")), "view": res.get("view"), "tw_test_subset": res.get("tw_test_subset"), "group": res.get("group"), "side": res.get("side"),
                "entry_key": res.get("entry_key"), "result_id": res.get("result_id"), "origin": res.get("origin"), "input_rule": res.get("input_rule"), "candidates_include_past_price_inputs": res.get("candidates_include_past_price_inputs"), "complexity_rank": res.get("complexity_rank"), "train_cutoff_month": res.get("train_cutoff_month"), "status": res.get("status"),
                "n_companies": rs.get("n_companies"), "n_tw": rs.get("n_tw_companies"), "n_us": rs.get("n_us_companies"), "n_rows": rs.get("n_rows"), "n_eff_kish": rs.get("n_eff_kish_3a"), "n_params": rs.get("n_params"), "feature_count": rs.get("feature_count_slot"), "m_mae_pp": rs.get("m_mae_pp"), "m_rmse_pp": rs.get("m_rmse_pp"), "w_mae_pp": rs.get("w_mae_pp"),
                "head": head, "ipw_score": h.get("ipw_score_option3a"), "ipw_m": h.get("ipw_m_score_option3a"), "ipw_w": h.get("ipw_w_score_option3a"), "null_ref": h.get("null_ref_ipw_score_option3a"), "intercept_null": h.get("intercept_only_null_ipw_score_option3a"),
                "delta_vs_null_ref_head": h.get("delta_vs_null_ref"), "vs_null_ref": h.get("vs_null_ref_paired"), "vs_intercept": h.get("vs_intercept_only_null_paired"),
                "subgroup_scores": h.get("subgroup_ipw_scores"), "subgroup_delta_vs_null_ref": h.get("subgroup_delta_vs_null_ref"), "coverage": h.get("calibration_pit"), "w_rmse_pp": h.get("w_rmse_pp"), "universe": h.get("entity_universe_sha256") or rs.get("entity_universe_sha256"), "month_series": h.get("month_series"),
                "delta_m_part_vs_null_primary_head": w2w4.get("delta_ipw_m_vs_null_het"), "delta_w_part_vs_null_primary_head": w2w4.get("delta_ipw_w_vs_null_het"), "direction_auc": direction.get("roc_auc"), "direction_brier_skill": direction.get("brier_skill_score"),
                "extrapolation": res.get("w5_2004_extrapolation_audit"),
                "w1_abs_rm_vs_rz_pearson": (w1.get("abs_r_m_vs_r_z") or {}).get("pearson_r"), "w1_rm_vs_rz_pearson": (w1.get("r_m_vs_r_z") or {}).get("pearson_r"), "w1_n_rows_with_positive_w": w1.get("n_pos"),
            })
    return records


def cell_key(rec):
    """The evaluation cell of a record: step, evaluation label, view, Taiwan subset, group, head. Scores are directly comparable only inside one cell. Pure."""
    return (rec["step_id"], rec["eval_label"], rec["view"], rec["tw_test_subset"], rec["group"], rec["head"])


def cell_context(records):
    """Per evaluation cell: company counts, Kish count, the US weight share solved from the saved subgroup scores of every entry (median and spread across entries), the two-class Kish count for comparison, the company degrees of freedom with the exact two-class cross-check (None for a cell with one market, whose weights inside the market are not saved), the number of distinct company universes and the scores of both references.

    For a cell with both markets it also holds, under two weight classes (one weight per Taiwan company, one per US company): `company_se_expected_variance_ratio`, the expected ratio of the saved squared company standard error to the true variance (`expected_ratio_of_saved_company_variance`), and `company_se_correction_factor` = 1 / sqrt(that ratio), by which this module multiplies the saved company standard error. For every other cell (one market, or a US weight share that cannot be solved) the factor is 1: the weights of single companies are not saved, and in the cells with one market the Kish count is close to the company count. `coverage_of_nominal_95pct_interval` gives, for independent normal company differences with one variance, the probability that a nominal 95% interval holds the true gain for three methods: the saved one (normal reference on the saved standard error), Student-t with `df_company` on the saved standard error, and this module's (Student-t with `df_company` on the corrected standard error); a cell without the two weight classes is computed with equal weights; a value is None when its integral did not converge. Pure."""
    stats, _ = _stats()
    z95 = float(stats.norm.ppf(0.975))
    coverage_cache = {}

    def coverage_of(classes, multiplier):
        key = (tuple(classes), round(float(multiplier), 12))
        if key not in coverage_cache:
            try:
                coverage_cache[key] = coverage_of_weighted_mean_interval(classes, multiplier)
            except ArithmeticError:
                coverage_cache[key] = None
        return coverage_cache[key]

    grouped = {}
    for rec in records:
        grouped.setdefault(cell_key(rec), []).append(rec)
    out = {}
    for key, recs in grouped.items():
        first = recs[0]
        shares = []
        for rec in recs:
            sg = rec.get("subgroup_scores") or {}
            u = us_weight_share_from_subgroup_scores(rec.get("ipw_score"), sg.get("tw"), sg.get("us"))
            if u is not None:
                shares.append(u)
        shares.sort()
        share = None
        spread = None
        if shares:
            mid = len(shares) // 2
            share = shares[mid] if len(shares) % 2 == 1 else 0.5 * (shares[mid - 1] + shares[mid])
            spread = shares[-1] - shares[0]
        n_tw = int(first.get("n_tw") or 0)
        n_us = int(first.get("n_us") or 0)
        if n_tw == 0 and n_us > 0:
            share = 1.0
        df, basis = company_degrees_of_freedom(n_tw, n_us, first["n_eff_kish"], share)
        kish2 = kish_two_class(n_tw, n_us, share) if (share is not None and (n_tw + n_us) > 0 and 0.0 <= share <= 1.0) else None
        two_classes = [(n_tw, (1.0 - share) / n_tw), (n_us, share / n_us)] if (n_tw > 0 and n_us > 0 and share is not None and 0.0 < share < 1.0) else None
        df_exact = exact_df_of_weighted_variance(two_classes) if two_classes else None
        ratio = expected_ratio_of_saved_company_variance(two_classes) if two_classes else None
        factor = 1.0 / math.sqrt(ratio) if ratio else 1.0
        check_classes = two_classes if two_classes else ([(n_tw + n_us, 1.0 / (n_tw + n_us))] if (n_tw + n_us) >= 2 else None)
        coverage = None
        if check_classes:
            t95 = float(stats.t.ppf(0.975, df))
            coverage = {"weights_assumed": "two classes: one weight per Taiwan company and one per US company" if two_classes else "equal weights over the companies of the cell (the weights of single companies are not saved)", "saved_method_normal_reference_on_the_saved_se": coverage_of(check_classes, z95), "student_t_with_df_company_on_the_saved_se": coverage_of(check_classes, t95), "this_module_student_t_with_df_company_on_the_corrected_se": coverage_of(check_classes, t95 * factor)}
        out[key] = {"step_id": key[0], "eval_label": key[1], "view": key[2], "tw_test_subset": key[3], "group": key[4], "head": key[5], "set_kind": first["set_kind"], "model_cutoff": first["model_cutoff"], "n_companies": first["n_companies"], "n_tw": n_tw, "n_us": n_us, "n_rows": first["n_rows"], "n_eff_kish": first["n_eff_kish"], "frame_label": "established" if float(first["n_eff_kish"]) >= N_EFF_MIN_FOR_FRAME else "not established for the frame", "us_weight_share": share, "us_weight_share_spread_across_entries": spread, "n_entries_used_for_share": len(shares), "kish_two_class": kish2, "df_company": df, "df_company_basis": basis, "df_company_exact_if_two_equal_variance_weight_classes": df_exact, "company_se_expected_variance_ratio": ratio, "company_se_correction_factor": factor, "coverage_of_nominal_95pct_interval": coverage, "n_distinct_universes": len({r["universe"] for r in recs}), "null_ref_spread_across_entries": (max(r["null_ref"] for r in recs) - min(r["null_ref"] for r in recs)) if all(r.get("null_ref") is not None for r in recs) else None, "intercept_only_null_spread_across_entries": (max(r["intercept_null"] for r in recs) - min(r["intercept_null"] for r in recs)) if all(r.get("intercept_null") is not None for r in recs) else None, "null_ref_score": first.get("null_ref"), "intercept_only_null_score": first.get("intercept_null"), "n_entries": len(recs)}
    return out


def time_block_interval_calibration(records):
    """For every number of time blocks found in the saved paired comparisons: the probability that a nominal 95% interval `gain +/- z * SE_time_block` with the normal reference (the method of the saved results) holds the true gain when the block differences are independent and normal, which is `2 * T(z; blocks - 1) - 1` with T the Student-t distribution function and z the 97.5% point of the normal distribution. The Student-t interval that this module uses holds it with probability 0.95 under the same assumption. Pure."""
    stats, _ = _stats()
    z95 = float(stats.norm.ppf(0.975))
    blocks = sorted({int(p["tb_n_folds"]) for rec in records for p in ((rec.get("vs_null_ref") or {}), (rec.get("vs_intercept") or {})) if p.get("tb_n_folds") and int(p["tb_n_folds"]) >= 2})
    return [{"n_time_blocks": b, "coverage_of_nominal_95pct_interval_saved_method_normal_reference": 2.0 * float(stats.t.cdf(z95, b - 1)) - 1.0, "coverage_of_nominal_95pct_interval_student_t_of_this_module": 0.95} for b in blocks]


def extract_thresholds(stage5_summary):
    """The pre-test smallest gain worth collecting per view and head, as written by Stage 5 before the test: `controls_summary.<view>.delta_min_het` (primary head) and `.delta_min_homo` (companion head). Pure."""
    controls = stage5_summary.get("controls_summary") or {}
    out = {}
    for view in ("h1", "tier1"):
        c = controls.get(view) or {}
        out[view] = {PRIMARY_HEAD: c.get("delta_min_het"), COMPANION_HEAD: c.get("delta_min_homo")}
    return out


def attach_inference(records, cells, thresholds):
    """Adds to every record the small-sample inference of its two paired gains (`vs_null_ref` and `vs_intercept`). Returns new records; the inputs are not changed. Pure."""
    out = []
    for rec in records:
        ctx = cells[cell_key(rec)]
        delta_min = (thresholds.get(rec["view"]) or {}).get(rec["head"])
        new = dict(rec)
        for name in ("vs_null_ref", "vs_intercept"):
            paired = rec.get(name) or {}
            if paired.get("delta_ipw") is None:
                new["inference_" + name] = None
                continue
            new["inference_" + name] = small_sample_inference(paired.get("delta_ipw"), paired.get("se_company"), ctx["df_company"], paired.get("se_time_block"), paired.get("tb_n_folds"), delta_min, company_se_factor=ctx["company_se_correction_factor"])
            new["inference_" + name]["tb_fold_wins"] = paired.get("tb_fold_wins")
            new["inference_" + name]["tb_n_folds"] = paired.get("tb_n_folds")
            new["inference_" + name]["saved_two_sided_p_normal"] = paired.get("two_sided_p")
            new["inference_" + name]["saved_one_sided_conf_gt0_normal"] = paired.get("one_sided_conf_gt0")
        out.append(new)
    return out


def consistency_checks(records, cells, summaries_by_step, ledger_rows, lock):
    """Consistency checks on the saved result files (arithmetic and bookkeeping). They can show an inconsistency; they cannot show that the scoring was right. A check that found nothing to check does not pass. The check on the opening ledger asks that the lock and the eight openings stand in the wanted order in the file and, where every time stamp has the form "YYYY-MM-DD HH:MM:SS +ZZZZ", that the stamps follow the same order. Returns a dict of counts and maxima. Pure."""
    checks = {}
    worst = 0.0
    n = 0
    for rec in records:
        p = rec.get("vs_null_ref") or {}
        if rec.get("ipw_score") is None or rec.get("null_ref") is None or p.get("delta_ipw") is None:
            continue
        n += 1
        worst = max(worst, abs(rec["ipw_score"] - rec["null_ref"] - p["delta_ipw"]))
    checks["score_minus_null_ref_equals_paired_gain"] = {"n_checked": n, "max_abs_difference": worst, "passes": n > 0 and worst < ARITHMETIC_TOL}
    worst = 0.0
    n = 0
    for rec in records:
        p = rec.get("vs_intercept") or {}
        if rec.get("ipw_score") is None or rec.get("intercept_null") is None or p.get("delta_ipw") is None:
            continue
        n += 1
        worst = max(worst, abs(rec["ipw_score"] - rec["intercept_null"] - p["delta_ipw"]))
    checks["score_minus_intercept_only_reference_equals_paired_gain"] = {"n_checked": n, "max_abs_difference": worst, "passes": n > 0 and worst < ARITHMETIC_TOL}
    worst = 0.0
    n = 0
    for rec in records:
        if rec.get("ipw_m") is None or rec.get("ipw_w") is None or rec.get("ipw_score") is None:
            continue
        n += 1
        worst = max(worst, abs(rec["ipw_m"] + rec["ipw_w"] - rec["ipw_score"]))
    checks["m_part_plus_w_part_equals_score"] = {"n_checked": n, "max_abs_difference": worst, "passes": n > 0 and worst < ARITHMETIC_TOL}
    worst_se = 0.0
    worst_z = 0.0
    n = 0
    for rec in records:
        for name in ("vs_null_ref", "vs_intercept"):
            p = rec.get(name) or {}
            if p.get("se_eff") is None or p.get("se_company") is None or p.get("se_time_block") is None:
                continue
            n += 1
            worst_se = max(worst_se, abs(p["se_eff"] - max(p["se_company"], p["se_time_block"])))
            if p.get("z_stat") is not None and p["se_eff"] > 0:
                worst_z = max(worst_z, abs(p["z_stat"] - p["delta_ipw"] / p["se_eff"]))
    checks["se_eff_is_max_of_the_two_and_z_is_gain_over_se_eff"] = {"n_checked": n, "max_abs_difference_se": worst_se, "max_abs_difference_z": worst_z, "passes": n > 0 and worst_se < ARITHMETIC_TOL and worst_z < 1e-6}
    worst = 0.0
    n = 0
    for rec in records:
        if rec["head"] != COMPANION_HEAD or rec.get("null_ref") is None or rec.get("intercept_null") is None:
            continue
        n += 1
        worst = max(worst, abs(rec["null_ref"] - rec["intercept_null"]))
    checks["companion_head_two_references_are_the_same"] = {"n_checked": n, "max_abs_difference": worst, "passes": n > 0 and worst < ARITHMETIC_TOL}
    multi = [k for k, c in cells.items() if c["n_distinct_universes"] != 1]
    checks["one_company_universe_per_cell"] = {"n_cells": len(cells), "n_cells_with_more_than_one_universe": len(multi), "passes": len(cells) > 0 and len(multi) == 0}
    null_spreads = [c["null_ref_spread_across_entries"] for c in cells.values() if c.get("null_ref_spread_across_entries") is not None]
    checks["reference_score_same_for_every_entry_of_a_cell"] = {"n_cells_checked": len(null_spreads), "max_spread": max(null_spreads) if null_spreads else None, "passes": bool(null_spreads) and max(null_spreads) < ARITHMETIC_TOL}
    intercept_spreads = [c["intercept_only_null_spread_across_entries"] for c in cells.values() if c.get("intercept_only_null_spread_across_entries") is not None]
    checks["intercept_only_reference_score_same_for_every_entry_of_a_cell"] = {"n_cells_checked": len(intercept_spreads), "max_spread": max(intercept_spreads) if intercept_spreads else None, "passes": bool(intercept_spreads) and max(intercept_spreads) < ARITHMETIC_TOL}
    spreads = [c["us_weight_share_spread_across_entries"] for c in cells.values() if c["us_weight_share_spread_across_entries"] is not None and c["n_tw"] > 0 and c["n_us"] > 0]
    checks["us_weight_share_same_for_every_entry_of_a_cell"] = {"n_cells_checked": len(spreads), "max_spread": max(spreads) if spreads else None, "passes": bool(spreads) and max(spreads) < 1e-6}
    pairs = (("S4_SCORE_2018_MODELS_ON_2023_ONWARD", "Q4_18_rows_of_Q4_22", "S7_OPEN_Q4_22", "Q4_22"), ("S4_SCORE_2018_MODELS_ON_2023_ONWARD", "Q3_18_rows_of_Q3_22", "S8_OPEN_Q3_22", "Q3_22"))
    n = 0
    equal = 0
    for step_a, label_a, step_b, label_b in pairs:
        sets_a = {(e.get("view"), e.get("tw_test_subset")): e.get("row_keys_sha256") for e in _as_list((summaries_by_step.get(step_a) or {}).get("evaluation_sets")) if e.get("eval_label") == label_a}
        sets_b = {(e.get("view"), e.get("tw_test_subset")): e.get("row_keys_sha256") for e in _as_list((summaries_by_step.get(step_b) or {}).get("evaluation_sets")) if e.get("eval_label") == label_b}
        for key in sorted(set(sets_a) & set(sets_b), key=str):
            n += 1
            if sets_a[key] is not None and sets_a[key] == sets_b[key]:
                equal += 1
    checks["rows_of_the_2018_model_slices_equal_rows_of_the_2022_variant_sets"] = {"n_pairs_checked": n, "n_pairs_with_equal_row_key_hash": equal, "passes": n > 0 and equal == n}
    events = [r.get("event_type") for r in ledger_rows]
    wanted = ["STAGE6_ROSTER_LOCKED_V1", "LOCKED_TEST_OPENED_Q2_18", "LOCKED_TEST_OPENED_Q4_18", "QUADRANT_OPENED_Q3_18", "QUADRANT_OPENED_Q1_22", "LOCKED_TEST_OPENED_Q2_22", "LOCKED_TEST_OPENED_Q4_22", "QUADRANT_OPENED_Q3_22"]
    positions = [events.index(w) if w in events else None for w in wanted]
    in_order = all(p is not None for p in positions) and positions == sorted(positions)
    times = {r.get("event_type"): r.get("timestamp") for r in ledger_rows if r.get("event_type") in wanted}
    instants = []
    for event in wanted:
        stamp = str(times.get(event))
        try:
            instants.append(datetime.datetime.strptime(stamp, "%Y-%m-%d %H:%M:%S %z") if re.fullmatch(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} [+-]\d{4}", stamp) else None)
        except ValueError:
            instants.append(None)
    stamps_in_order = "not compared (a stamp is missing or not of the form YYYY-MM-DD HH:MM:SS +ZZZZ)" if any(i is None for i in instants) else all(earlier <= later for earlier, later in zip(instants, instants[1:]))
    checks["ledger_roster_lock_precedes_every_opening_and_openings_are_in_order"] = {"events_found": sum(p is not None for p in positions), "events_wanted": len(wanted), "time_stamps_in_the_same_order": stamps_in_order, "passes": bool(in_order) and stamps_in_order is not False, "times": times}
    checks["interpreter_of_the_live_run_as_recorded_in_the_roster_lock"] = {"python_version": lock.get("python_version"), "library_versions": lock.get("library_versions"), "project_rule_requires": "Python 3.14.X (log entry 184, governance 4.1)", "passes": str(lock.get("python_version") or "").startswith("3.14")}
    return checks


def extract_training_side(q1_summary):
    """From the open Q1_18 cross-validation comparison: per (entry, view) the gain over the intercept-only reference with its standard error for both validation splits ("cs" = by company, "tb" = by time block) and both heads, the binding split of the pre-test criterion, and the share of held-out rows (company-months) in which the model's own abnormal-value gate fired, averaged over the folds (`mean_gate_trigger_rate`). Pure."""
    out = {}
    for group in _as_list(q1_summary.get("groups")):
        for view, block in (group or {}).items():
            if not isinstance(block, dict):
                continue
            for row in block.get("leaderboard_sorted_by_min_cs_tb_d4c_het") or []:
                entry = row.get("entry_id")
                item = {"n_companies": row.get("n_companies"), "n_rows": row.get("n_rows"), "splits": {}, "binding_split": {}}
                for split, sp in (row.get("splits") or {}).items():
                    heads = {}
                    for head in HEADS:
                        h = (sp.get("scale_heads") or {}).get(head) or {}
                        heads[head] = {"gain_vs_intercept_only_null": h.get("delta_vs_null"), "se": h.get("se_vs_null"), "score": h.get("ipw_score"), "intercept_only_null_score": h.get("null_base_ipw_score")}
                    item["splits"][split] = {"heads": heads, "mean_gate_trigger_rate": sp.get("mean_gate_trigger_rate")}
                for head in HEADS:
                    item["binding_split"][head] = ((row.get("deciding_min_cs_tb") or {}).get(head) or {}).get("binding_split_vs_null")
                out[(entry, view)] = item
    return out


def build_student_measure_evidence(records, inventory):
    """The family of comparisons that test the student's fixed measures: both fixed-measure entries, both views, the six base evaluation sets (primary Taiwan subset), and two questions each (primary head against `null_ref`; companion head against the intercept-only reference). Adds the constant-predictor flag, the base verdict, Benjamini-Hochberg and Benjamini-Yekutieli over the whole family (one-sided p for a gain) and the final verdict label. A company count of one market that a saved result does not hold is read as 0, as `cell_context` reads it. Pure."""
    constant = {(r["entry_key"], r["view"], r["train_cutoff_month"]): r["predictions_constant_on_training_rows"] for r in inventory}
    rows = []
    for rec in records:
        if rec["entry_key"] not in STUDENT_FIXED_ENTRIES or rec["step_id"] not in BASE_STEPS or rec["tw_test_subset"] not in PRIMARY_SUBSETS:
            continue
        if rec["head"] == PRIMARY_HEAD:
            name, question = "vs_null_ref", "adds to a reference whose spread already uses last month's price range and company size"
        else:
            name, question = "vs_intercept", "beats a constant when no price information is used anywhere"
        inf = rec.get("inference_" + name)
        if not inf or inf.get("conf_gain_above_zero") is None:
            continue
        verdict0, loss = base_verdict(inf, inf.get("delta_min"))
        rows.append({"entry_key": rec["entry_key"], "train_cutoff_month": rec["train_cutoff_month"], "view": rec["view"], "step_id": rec["step_id"], "eval_label": rec["eval_label"], "set_kind": rec["set_kind"], "group": rec["group"], "head": rec["head"], "comparison": name, "question": question, "n_companies": rec["n_companies"], "n_tw": int(rec.get("n_tw") or 0), "n_us": int(rec.get("n_us") or 0), "n_rows": rec["n_rows"], "n_eff_kish": rec["n_eff_kish"], "frame_label": "established" if float(rec["n_eff_kish"]) >= N_EFF_MIN_FOR_FRAME else "not established for the frame", "constant_predictor": bool(constant.get((rec["entry_key"], rec["view"], rec["train_cutoff_month"]), False)), "inference": inf, "base_verdict": verdict0, "upper_bound_below_zero_unadjusted": loss})
    rows.sort(key=lambda r: (r["entry_key"], r["train_cutoff_month"], r["view"], r["step_id"], r["head"]))
    reject_bh, reject_by, info = benjamini_hochberg_yekutieli([r["inference"]["p_one_sided_gain"] for r in rows])
    for row, bh, by in zip(rows, reject_bh, reject_by):
        row["survives_bh_5pct"] = bool(bh)
        row["survives_by_5pct"] = bool(by)
        if row["constant_predictor"]:
            row["verdict"] = "Not a test of the measures (constant predictor)"
        elif row["base_verdict"] == "gain_candidate":
            row["verdict"] = "Gain shown" if bh else "Exploratory signal (unadjusted)"
        elif row["base_verdict"] == "no_gain_worth_collecting":
            row["verdict"] = "No gain worth collecting" + (" (worse than the reference, unadjusted)" if row["upper_bound_below_zero_unadjusted"] else "")
        else:
            row["verdict"] = "Cannot tell"
    counts = {}
    for row in rows:
        counts[row["verdict"]] = counts.get(row["verdict"], 0) + 1
    return {"rows": rows, "multiplicity": info, "verdict_counts": counts, "n_rows": len(rows)}


def build_two_story_rows(records, training_side, inventory):
    """The two-story comparison for the 2018-12 fixed-measure models on the three base sets of the first cutoff, for both heads, always for the gain over the intercept-only reference (the one quantity saved with a standard error on both the training side and the test side). Training split per set: Q2 uses the split by company, Q3 the split by time block, Q4 the binding split of the pre-test criterion. A row whose frozen model is a constant predictor carries the flag `constant_predictor`. Pure."""
    constant = {(r["entry_key"], r["view"], r["train_cutoff_month"]): r["predictions_constant_on_training_rows"] for r in inventory}
    rows = []
    for rec in records:
        if rec["entry_key"] not in STUDENT_FIXED_ENTRIES or rec["step_id"] not in ("S1_OPEN_Q2_18", "S2_OPEN_Q4_18", "S3_OPEN_Q3_18") or rec["tw_test_subset"] not in PRIMARY_SUBSETS:
            continue
        train = training_side.get((rec["entry_key"], rec["view"]))
        paired = rec.get("vs_intercept") or {}
        if not train or paired.get("delta_ipw") is None or not paired.get("se_eff"):
            continue
        if rec["set_kind"] == "Q2":
            split = "cs"
        elif rec["set_kind"] == "Q3":
            split = "tb"
        else:
            split = (train.get("binding_split") or {}).get(rec["head"]) or "tb"
        th = (((train.get("splits") or {}).get(split) or {}).get("heads") or {}).get(rec["head"]) or {}
        if th.get("gain_vs_intercept_only_null") is None or th.get("se") is None:
            continue
        story = two_story_gap(paired["delta_ipw"], paired["se_eff"], th["gain_vs_intercept_only_null"], th["se"])
        rows.append({"entry_key": rec["entry_key"], "view": rec["view"], "eval_label": rec["eval_label"], "set_kind": rec["set_kind"], "head": rec["head"], "training_split": split, "constant_predictor": bool(constant.get((rec["entry_key"], rec["view"], rec["train_cutoff_month"]), False)), "gain_training": th["gain_vs_intercept_only_null"], "se_training": th["se"], "gain_test": paired["delta_ipw"], "se_test": paired["se_eff"], **story})
    rows.sort(key=lambda r: (r["entry_key"], r["view"], r["head"], r["eval_label"]))
    return rows


def longest_run_above_reference(months, model_month_scores, reference_month_scores):
    """The longest unbroken run of months in which the model's monthly score is above the reference's: {"first_month", "last_month", "n_months"}, or None when no month is above. The months are taken in the order given; a month where either value is missing, and a month at or below the reference, end a run. Of two runs of the same length the earlier one is returned. Pure."""
    best = None
    start = None
    length = 0
    for i, (a, b) in enumerate(zip(model_month_scores, reference_month_scores)):
        if a is not None and b is not None and float(a) > float(b):
            if length == 0:
                start = i
            length += 1
            if best is None or length > best[1]:
                best = (start, length)
        else:
            length = 0
    if best is None:
        return None
    return {"first_month": months[best[0]], "last_month": months[best[0] + best[1] - 1], "n_months": best[1]}


def build_months_below_reference_rows(records, inventory, entries=None):
    """Shares of months below the reference for the given entries (default: every entry) on the base evaluation sets and the primary Taiwan subset, per head: primary head against `null_ref` month by month, companion head against the intercept-only reference month by month. The saved monthly series hold no value for a month with fewer than `min_companies_for_a_value` scored companies (a privacy rule of the opening program); such a month cannot be counted, and each row says how many there were (`n_months_without_a_published_value`). The first and last month and the fewest and most companies in a month are those of the counted months. `longest_run_of_months_above_the_reference` comes from `longest_run_above_reference`, and `guess_of_at_most_10pct_failure_months` (what the row says about the student's guess, in the student's definition of a failure month) from `failure_month_guess_status`; it is None for an entry that was not given the student's fixed measures, because the guess is about the measures that the student selected. Pure."""
    constant = {(r["entry_key"], r["view"], r["train_cutoff_month"]): r["predictions_constant_on_training_rows"] for r in inventory}
    rows = []
    for rec in records:
        if rec["step_id"] not in BASE_STEPS or rec["tw_test_subset"] not in PRIMARY_SUBSETS:
            continue
        if entries is not None and rec["entry_key"] not in entries:
            continue
        ms = rec.get("month_series") or {}
        model = ms.get("ipw_score")
        ref = ms.get("null_ref_ipw_score") if rec["head"] == PRIMARY_HEAD else ms.get("intercept_only_null_ipw_score")
        if not model or not ref:
            continue
        stat = months_below_reference_share(model, ref)
        months = ms.get("months") or [None] * len(model)
        company_counts = ms.get("n_companies") or [None] * len(model)
        counted = [(mo, c) for mo, c, a, b in zip(months, company_counts, model, ref) if a is not None and b is not None]
        per_month = [int(c) for _, c in counted if c is not None]
        rows.append({"entry_key": rec["entry_key"], "train_cutoff_month": rec["train_cutoff_month"], "view": rec["view"], "step_id": rec["step_id"], "eval_label": rec["eval_label"], "set_kind": rec["set_kind"], "group": rec["group"], "head": rec["head"], "reference": "null_ref" if rec["head"] == PRIMARY_HEAD else "intercept_only_null", "constant_predictor": bool(constant.get((rec["entry_key"], rec["view"], rec["train_cutoff_month"]), False)), "first_month": counted[0][0] if counted else None, "last_month": counted[-1][0] if counted else None, "fewest_companies_in_a_month": min(per_month) if per_month else None, "most_companies_in_a_month": max(per_month) if per_month else None, "n_months_without_a_published_value": sum(1 for a, b in zip(model, ref) if a is None or b is None), "min_companies_for_a_published_monthly_value": ms.get("min_companies_for_a_value"), "longest_run_of_months_above_the_reference": longest_run_above_reference(months, model, ref), "guess_of_at_most_10pct_failure_months": failure_month_guess_status(stat["share_below_reference"], stat["wilson95_high"], bool(constant.get((rec["entry_key"], rec["view"], rec["train_cutoff_month"]), False))) if rec["entry_key"] in STUDENT_FIXED_ENTRIES else None, **stat})
    rows.sort(key=lambda r: (r["entry_key"], r["train_cutoff_month"], r["view"], r["step_id"], r["head"]))
    return rows


def build_variant_rows(summaries_by_step, records, cells, inventory, thresholds):
    """Paired difference "model refitted to 2022-12 minus the frozen 2018-12 model" on identical rows (saved by steps S7 and S8), with the small-sample inference of this program and the constant-predictor flags of both models. Pure."""
    constant = {(r["entry_key"], r["view"], r["train_cutoff_month"]): r["predictions_constant_on_training_rows"] for r in inventory}
    by_result = {}
    for rec in records:
        by_result[(rec["step_id"], rec["result_id"], rec["view"], rec["head"], rec["universe"])] = rec
    rows = []
    for step_id in ("S7_OPEN_Q4_22", "S8_OPEN_Q3_22"):
        for cmp_item in (summaries_by_step.get(step_id) or {}).get("comparisons_2022_variant_vs_2018_model") or []:
            for head, item in (cmp_item.get("by_scale_head") or {}).items():
                if head not in HEADS:
                    continue
                paired = item.get("refit_minus_frozen") or {}
                rec = by_result.get((step_id, item.get("refit_entry_id"), item.get("view"), head, item.get("entity_universe_sha256")))
                if rec is None or paired.get("delta_ipw") is None or rec["tw_test_subset"] not in PRIMARY_SUBSETS:
                    continue
                ctx = cells[cell_key(rec)]
                inf = small_sample_inference(paired["delta_ipw"], paired.get("se_company"), ctx["df_company"], paired.get("se_time_block"), paired.get("tb_n_folds"), (thresholds.get(rec["view"]) or {}).get(head), company_se_factor=ctx["company_se_correction_factor"])
                entry = rec["entry_key"]
                rows.append({"entry_key": entry, "view": rec["view"], "step_id": step_id, "eval_label": rec["eval_label"], "eval_quadrant_of_the_comparison": item.get("eval_quadrant"), "group": rec["group"], "head": head, "n_companies": paired.get("n_common_companies"), "n_eff_kish": rec["n_eff_kish"], "constant_2018_model": bool(constant.get((entry, rec["view"], "2018-12"), False)), "constant_2022_variant": bool(constant.get((entry, rec["view"], "2022-12"), False)), "tb_fold_wins": paired.get("tb_fold_wins"), "tb_n_folds": paired.get("tb_n_folds"), "inference": inf})
    rows.sort(key=lambda r: (r["step_id"], r["group"], r["view"], r["head"], r["entry_key"]))
    return rows


def build_leaderboards(records, inventory):
    """Per evaluation cell of the base and slice steps (primary Taiwan subset): every entry with its score, its gains over both references with the small-sample inference, the two parts of the gain, the share of the best entry's gain, the point errors and the interval coverage. The share of the best gain is None when the best gain is not positive. Pure."""
    constant = {(r["entry_key"], r["view"], r["train_cutoff_month"]): r["predictions_constant_on_training_rows"] for r in inventory}
    grouped = {}
    for rec in records:
        if rec["tw_test_subset"] not in PRIMARY_SUBSETS:
            continue
        grouped.setdefault(cell_key(rec), []).append(rec)
    out = []
    for key in sorted(grouped, key=str):
        recs = sorted(grouped[key], key=lambda r: -float(r["ipw_score"]))
        name = "vs_null_ref" if key[5] == PRIMARY_HEAD else "vs_intercept"
        gains = [((r.get(name) or {}).get("delta_ipw")) for r in recs]
        best_gain = max((g for g in gains if g is not None), default=None)
        entries = []
        for rank, rec in enumerate(recs, start=1):
            inf = rec.get("inference_" + name) or {}
            gain = (rec.get(name) or {}).get("delta_ipw")
            cov = rec.get("coverage") or {}
            entries.append({"rank_by_score": rank, "entry_key": rec["entry_key"], "result_id": rec["result_id"], "train_cutoff_month": rec["train_cutoff_month"], "constant_predictor": bool(constant.get((rec["entry_key"], rec["view"], rec["train_cutoff_month"]), False)), "residual_dependence_pearson_of_abs_standardized_m_error_and_standardized_ln_w_error": rec.get("w1_abs_rm_vs_rz_pearson"), "residual_dependence_n_rows": rec.get("w1_n_rows_with_positive_w"), "input_rule": rec["input_rule"], "candidates_include_past_price_inputs": rec["candidates_include_past_price_inputs"], "n_params": rec["n_params"], "feature_count": rec["feature_count"], "ipw_score": rec["ipw_score"], "gain_over_reference": gain, "share_of_best_gain_in_cell": (gain / best_gain) if (gain is not None and best_gain is not None and best_gain > 0) else None, "inference": inf, "gain_m_part_primary_head": rec.get("delta_m_part_vs_null_primary_head"), "gain_w_part_primary_head": rec.get("delta_w_part_vs_null_primary_head"), "subgroup_gain_vs_null_ref": rec.get("subgroup_delta_vs_null_ref"), "m_mae_pp": rec.get("m_mae_pp"), "w_mae_pp": rec.get("w_mae_pp"), "coverage_m95": cov.get("m95_all"), "coverage_w95": cov.get("w95_all"), "coverage_m95_us": cov.get("m95_us"), "coverage_w95_us": cov.get("w95_us"), "coverage_m95_tw": cov.get("m95_tw"), "coverage_w95_tw": cov.get("w95_tw"), "direction_auc": rec.get("direction_auc")})
        out.append({"step_id": key[0], "eval_label": key[1], "view": key[2], "tw_test_subset": key[3], "group": key[4], "head": key[5], "reference": "null_ref" if key[5] == PRIMARY_HEAD else "intercept_only_null", "entries": entries})
    return out


def build_extrapolation_rows(records):
    """For the two fixed-measure entries on the base sets after each cutoff (primary Taiwan subset, primary head, so that each result is taken once): per input feature the share of evaluation rows whose standardized value lies more than 3 baseline standard deviations from the baseline mean, and the 99th percentile of the absolute standardized value. Under the student's assumption of a normal distribution around a stable baseline that share would be about 0.27%. Pure."""
    rows = []
    for rec in records:
        if rec["entry_key"] not in STUDENT_FIXED_ENTRIES or rec["head"] != PRIMARY_HEAD or rec["step_id"] not in BASE_STEPS or rec["tw_test_subset"] not in PRIMARY_SUBSETS:
            continue
        for feature, a in sorted((rec.get("extrapolation") or {}).items()):
            if not isinstance(a, dict) or a.get("frac_abs_z_gt_3") is None:
                continue
            rows.append({"entry_key": rec["entry_key"], "train_cutoff_month": rec["train_cutoff_month"], "view": rec["view"], "eval_label": rec["eval_label"], "feature": feature, "share_of_rows_beyond_3_sd": a.get("frac_abs_z_gt_3"), "p99_abs_z": a.get("p99_abs_z"), "n_obs": a.get("n_obs")})
    return rows


def build_pretest_family_scorecard(q1_summary):
    """The student's pre-test Yes/No prior over 24 measure families (gate G1-25) against the Stage 5 verdicts. These verdicts were computed on the open training quadrant Q1_18 only; the locked test never scored single families. A "Yes" counts as right when the family's verdict is positive, a "No" when it is not; "strict" counts only "Gain shown" as positive, "lenient" also "Exploratory signal (unadjusted)". Pure."""
    card = ((q1_summary.get("stage5_24family_summary") or {}).get("g1_25_pretest_prior_scorecard")) or {}
    rows = card.get("rows") or []
    out = {"total_families": card.get("total_families"), "student_yes_count": card.get("student_yes_count"), "student_no_count": card.get("student_no_count"), "aligned_count_primary_head_either_view_as_saved": card.get("aligned_count_het_any_view"), "aligned_count_companion_head_either_view_as_saved": card.get("aligned_count_homo_any_view"), "by_view_and_head": {}}
    for view in ("h1", "tier1"):
        for tag, head in (("het", PRIMARY_HEAD), ("homo", COMPANION_HEAD)):
            field = "%s_verdict_%s_bh" % (view, tag)
            strict = 0
            lenient = 0
            yes_right_strict = 0
            no_right_strict = 0
            n = 0
            for row in rows:
                prior = row.get("student_prior_g1_25")
                verdict = row.get(field)
                if prior not in ("Yes", "No") or verdict is None:
                    continue
                n += 1
                pos_strict = verdict == "Gain shown"
                pos_lenient = pos_strict or str(verdict).startswith("Exploratory signal")
                if (prior == "Yes") == pos_strict:
                    strict += 1
                    if prior == "Yes":
                        yes_right_strict += 1
                    else:
                        no_right_strict += 1
                if (prior == "Yes") == pos_lenient:
                    lenient += 1
            out["by_view_and_head"]["%s|%s" % (view, head)] = {"n_families_with_a_verdict": n, "right_strict": strict, "right_lenient": lenient, "yes_right_strict": yes_right_strict, "no_right_strict": no_right_strict}
    return out


def attach_roster_fields(inventory, records):
    """Adds to every inventory row the roster fields that the scored results carry for the same entry: group, origin (who designed it), input rule, whether its candidate inputs include past prices, and the locked ordinal complexity rank. An entry without a scored result gets None in these fields. Returns new rows; the inputs are not changed. Pure."""
    names = ("group", "origin", "input_rule", "candidates_include_past_price_inputs", "complexity_rank")
    by_entry = {}
    for rec in records:
        by_entry.setdefault(rec["entry_key"], {name: rec.get(name) for name in names})
    empty = {name: None for name in names}
    return [dict(row, **by_entry.get(row["entry_key"], empty)) for row in inventory]


def entry_key_of_result_id(result_id):
    """Removes the training-cutoff suffix "::train_to_YYYY-MM" from a result identifier, which leaves the roster entry key. Pure."""
    return str(result_id).rsplit("::train_to_", 1)[0]


def parse_markdown_table_rows(text, heading_startswith):
    """Returns (header cells, body rows) of the first Markdown pipe table that follows the first line starting with `heading_startswith`, reading no further than the next heading line. The table ends at the first line after its header that is not a table line, so a table that has only a header takes no rows from a later table. A body row is a list of stripped cell texts. Returns ([], []) when the heading or a table is not found. A cell that itself holds a pipe character splits into two cells; callers drop rows whose cell count differs from the header's. Pure."""
    lines = text.splitlines()
    start = None
    for i, line in enumerate(lines):
        if line.startswith(heading_startswith):
            start = i
            break
    if start is None:
        return [], []
    header, rows, seen_separator = [], [], False
    for line in lines[start + 1:]:
        s = line.strip()
        if s.startswith("#"):
            break
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if not header:
                header = cells
            elif not seen_separator and all(c and set(c) <= set("-: ") for c in cells):
                seen_separator = True
            else:
                rows.append(cells)
        elif header:
            break
    return header, rows


def build_dictionaries(stage5_report_text, inventory):
    """Copies, for the input features and the entries of the frozen roster, the matching rows of two tables of the Stage 5 report: the feature dictionary (its section 2.0: meaning, unit, public source, frequency, coverage, transform) and the model dictionary (its section 3.0: author, architecture, input information set, complexity rank). A feature row is matched by a code name in backticks in its first cell, a model row by the entry identifier in backticks in its second cell. Nothing is retyped: a feature or entry without a row is listed by name so that the report can say that its row was not copied. With no report text every list of copied rows is empty. Pure."""
    features_needed = sorted({f for row in inventory for f in row["features"]})
    entries_needed = sorted({row["entry_key"] for row in inventory})
    out = {"source_file": STAGE5_REPORT_NAME, "source_was_read": stage5_report_text is not None, "feature_header": [], "feature_rows": {}, "features_without_a_row": features_needed, "model_header": [], "model_rows": {}, "entries_without_a_row": entries_needed, "n_rows_dropped_for_their_cell_count": 0}
    if stage5_report_text is None:
        return out
    dropped = 0
    header_f, rows_f = parse_markdown_table_rows(stage5_report_text, STAGE5_FEATURE_DICTIONARY_HEADING)
    feature_rows = {}
    for cells in rows_f:
        if len(cells) != len(header_f):
            dropped += 1
            continue
        for code in re.findall(r"`([A-Za-z0-9_]+)`", cells[0]):
            if code in features_needed and code not in feature_rows:
                feature_rows[code] = dict(zip(header_f, cells))
    header_m, rows_m = parse_markdown_table_rows(stage5_report_text, STAGE5_MODEL_DICTIONARY_HEADING)
    model_rows = {}
    for cells in rows_m:
        if len(cells) != len(header_m):
            dropped += 1
            continue
        for ident in re.findall(r"`([^`]+)`", cells[1] if len(cells) > 1 else ""):
            if ident in entries_needed and ident not in model_rows:
                model_rows[ident] = dict(zip(header_m, cells))
    out.update({"feature_header": header_f, "feature_rows": feature_rows, "features_without_a_row": [f for f in features_needed if f not in feature_rows], "model_header": header_m, "model_rows": model_rows, "entries_without_a_row": [e for e in entries_needed if e not in model_rows], "n_rows_dropped_for_their_cell_count": dropped})
    return out


def train_cutoff_of_result_id(result_id):
    """Returns the training cutoff "YYYY-MM" from the suffix "::train_to_YYYY-MM" of a result identifier, or None when the identifier has no such suffix. Pure."""
    parts = str(result_id).rsplit("::train_to_", 1)
    return parts[1] if len(parts) == 2 else None


def build_winner_tables(summaries_by_step, cells, inventory):
    """For every saved winner table of the base steps on the primary Taiwan subset and for both spread models: the entry selected by the rule fixed before the test (candidates inside +/-0.6745 paired standard errors of the highest score are tied; a tie goes to the lower complexity rank, then to fewer measure families), the highest-scoring entry, and for every other candidate the saved paired difference "candidate minus highest-scoring entry" on identical rows with this module's small-sample inference. Each named entry carries the constant-predictor flag of its frozen model and whether its candidate inputs include past prices. `cells` is the dict of `cell_context`. Pure."""
    constant = {(r["entry_key"], r["view"], r["train_cutoff_month"]): r["predictions_constant_on_training_rows"] for r in inventory}
    past_price = {r["entry_key"]: r.get("candidates_include_past_price_inputs") for r in inventory}

    def is_constant(result_id, view):
        if not result_id:
            return None
        return bool(constant.get((entry_key_of_result_id(result_id), view, train_cutoff_of_result_id(result_id)), False))

    out = []
    for step_id in BASE_STEPS:
        for table in (summaries_by_step.get(step_id) or {}).get("tables") or []:
            head = table.get("scale_head")
            if head not in HEADS or table.get("tw_test_subset") not in PRIMARY_SUBSETS:
                continue
            ctx = cells.get((step_id, table.get("eval_label"), table.get("view"), table.get("tw_test_subset"), table.get("group"), head))
            if ctx is None:
                continue
            g = table.get("g1_19_result") or {}
            versus = table.get("paired_vs_raw_leader") or {}
            leader = versus.get("raw_leader_result_id") or g.get("diagnostic_strictly_highest_model_id")
            comparisons = []
            for result_id, paired in sorted((versus.get("comparisons_candidate_minus_leader") or {}).items()):
                if not isinstance(paired, dict) or paired.get("delta_ipw") is None:
                    continue
                comparisons.append({"candidate_result_id": result_id, "candidate_entry_key": entry_key_of_result_id(result_id), "candidate_is_constant_predictor": is_constant(result_id, table.get("view")), "tb_fold_wins": paired.get("tb_fold_wins"), "tb_n_folds": paired.get("tb_n_folds"), "inside_50pct_tie_band_as_saved": paired.get("inside_50pct_band"), "inference": small_sample_inference(paired["delta_ipw"], paired.get("se_company"), ctx["df_company"], paired.get("se_time_block"), paired.get("tb_n_folds"), None, company_se_factor=ctx["company_se_correction_factor"])})
            winner = g.get("winner_model_id")
            winner_key = entry_key_of_result_id(winner) if winner else None
            out.append({"step_id": step_id, "eval_label": table.get("eval_label"), "set_kind": set_kind_of(table.get("eval_label")), "view": table.get("view"), "tw_test_subset": table.get("tw_test_subset"), "group": table.get("group"), "head": head, "table_role": table.get("table_role"), "candidate_set": table.get("candidate_set"), "n_candidates_compared": table.get("n_candidates_compared"), "frame_label": table.get("frame_power_label"), "all_candidates_share_one_universe": table.get("all_candidates_share_one_universe"), "winner_result_id": winner, "winner_entry_key": winner_key, "winner_is_constant_predictor": is_constant(winner, table.get("view")), "winner_uses_past_price_inputs": past_price.get(winner_key), "winner_selection_rule": g.get("winner_selection_rule"), "winner_differs_from_highest_scoring": g.get("winner_differs_from_strictly_highest"), "highest_scoring_result_id": leader, "highest_scoring_entry_key": entry_key_of_result_id(leader) if leader else None, "highest_scoring_is_constant_predictor": is_constant(leader, table.get("view")), "candidate_minus_highest_scoring": comparisons})
    out.sort(key=lambda t: (str(t["step_id"]), str(t["group"]), str(t["view"]), str(t["head"]), str(t["candidate_set"])))
    return out


def parse_ledger(text):
    """Parses the tab-separated opening ledger into dicts keyed by its header. Pure."""
    lines = [ln for ln in text.splitlines() if ln.strip()]
    if not lines:
        return []
    header = lines[0].split("\t")
    return [dict(zip(header, ln.split("\t"))) for ln in lines[1:]]


def pick(records, **wanted):
    """Returns the records whose fields equal all the given values. Pure."""
    return [r for r in records if all(r.get(k) == v for k, v in wanted.items())]


def build_summary(loaded):
    """Builds the whole result from the loaded input objects (`loaded` maps a file name to (object, sha256, bytes); the Stage 5 report, kept as text under `STAGE5_REPORT_NAME`, is optional). Pure: no clock, no disk."""
    lock = loaded[LOCK_FILE][0]
    s5 = loaded[S5_FILE][0]
    q1 = loaded[Q1_18_FILE][0]
    stage5 = loaded[STAGE5_FILE][0]
    ledger_rows = parse_ledger(loaded[LEDGER_FILE][0])
    stage5_report_text = loaded[STAGE5_REPORT_NAME][0] if STAGE5_REPORT_NAME in loaded else None
    summaries_by_step = {step: loaded[name][0] for step, name in STEP_SUMMARY_FILES}
    thresholds = extract_thresholds(stage5)
    raw = []
    for step, _ in STEP_SUMMARY_FILES:
        raw.extend(extract_result_records(step, summaries_by_step[step]))
    inventory = attach_roster_fields(extract_inventory(lock, s5), raw)
    cells = cell_context(raw)
    records = attach_inference(raw, cells, thresholds)
    training_side = extract_training_side(q1)
    evidence = build_student_measure_evidence(records, inventory)
    slices = []
    for rec in records:
        if rec["entry_key"] in STUDENT_FIXED_ENTRIES and rec["step_id"] == SLICE_STEP and rec["tw_test_subset"] in PRIMARY_SUBSETS:
            name = "vs_null_ref" if rec["head"] == PRIMARY_HEAD else "vs_intercept"
            inf = rec.get("inference_" + name)
            if inf and inf.get("conf_gain_above_zero") is not None:
                slices.append({"entry_key": rec["entry_key"], "view": rec["view"], "eval_label": rec["eval_label"], "set_kind": rec["set_kind"], "group": rec["group"], "head": rec["head"], "comparison": name, "n_companies": rec["n_companies"], "n_eff_kish": rec["n_eff_kish"], "inference": inf})
    slices.sort(key=lambda r: (r["entry_key"], r["view"], r["eval_label"], r["head"]))
    figure_series = {}
    for head in HEADS:
        recs = pick(records, step_id="S2_OPEN_Q4_18", eval_label="Q4_18", view="h1", tw_test_subset="tw_test_a", entry_key=FIXED8, head=head)
        if recs:
            ms = recs[0].get("month_series") or {}
            ref = ms.get("null_ref_ipw_score") if head == PRIMARY_HEAD else ms.get("intercept_only_null_ipw_score")
            months = ms.get("months") or []
            model = ms.get("ipw_score") or []
            figure_series[head] = {"months": [m for m, a, b in zip(months, model, ref or []) if a is not None and b is not None], "monthly_gain": [float(a) - float(b) for a, b in zip(model, ref or []) if a is not None and b is not None]}
    cells_out = [cells[k] for k in sorted(cells, key=str)]
    training_out = [{"entry_key": k[0], "view": k[1], **v} for k, v in sorted(training_side.items(), key=str) if k[0] in STUDENT_FIXED_ENTRIES]
    return {
        "schema_version": SCHEMA_VERSION,
        "authored_by": "Program written by Claude Fable 5.2 (main conversation in Claude Code) at the student's orders of 2026-12-20 and 2026-12-21; continued and run by Claude Opus 5.5 (main conversation in Claude Code) from 2026-12-21",
        "what_this_is": "Comparable scores of the Stage 6 locked-test results and small-sample confidence in what they show about the student's guesses, measures and model. Computed from tracked aggregate summaries only; nothing was re-scored.",
        "inputs": {name: {"sha256": loaded[name][1], "bytes": loaded[name][2]} for name in sorted(loaded)},
        "parameters": {"primary_head": PRIMARY_HEAD, "companion_head": COMPANION_HEAD, "constant_prediction_sd_tol": CONSTANT_PREDICTION_SD_TOL, "n_eff_min_for_frame": N_EFF_MIN_FOR_FRAME, "alpha_one_sided": ALPHA_ONE_SIDED, "power_for_detectable_gain": POWER_FOR_DETECTABLE_GAIN, "fdr_level": float(FDR_LEVEL), "guessed_max_failure_share": GUESSED_MAX_FAILURE_SHARE, "failure_month_definition_of_the_student": STUDENT_DEFINITION_OF_A_FAILURE_MONTH, "smallest_gain_worth_collecting_by_view_and_head_fixed_before_the_test": thresholds, "base_steps": list(BASE_STEPS), "slice_step": SLICE_STEP, "primary_subsets": list(PRIMARY_SUBSETS)},
        "roster_lock": {"frozen_at_clock": lock.get("frozen_at_clock"), "train_cutoff_month": lock.get("train_cutoff_month"), "n_files_in_the_code_manifest": len(lock.get("code_manifest") or {}), "n_model_fingerprints": len(lock.get("model_fingerprints") or []), "n_roster_entries": len(lock.get("roster") or []), "python_version": lock.get("python_version")},
        "inventory": inventory,
        "dictionaries_copied_from_the_stage5_report": build_dictionaries(stage5_report_text, inventory),
        "feature_changes_between_cutoffs": feature_changes_between_cutoffs(inventory),
        "cells": cells_out,
        "calibration_of_the_time_block_interval": time_block_interval_calibration(raw),
        "leaderboards": build_leaderboards(records, inventory),
        "winner_tables": build_winner_tables(summaries_by_step, cells, inventory),
        "student_measure_evidence": evidence,
        "student_measure_evidence_on_2023_onward_slices_of_the_2018_models": slices,
        "two_story_comparison": build_two_story_rows(records, training_side, inventory),
        "months_below_reference": build_months_below_reference_rows(records, inventory),
        "variant_2022_minus_2018_on_identical_rows": build_variant_rows(summaries_by_step, records, cells, inventory, thresholds),
        "training_side_cross_validation_of_the_fixed_measure_models": training_out,
        "inputs_far_outside_their_baseline": build_extrapolation_rows(records),
        "pretest_family_prior_scorecard_training_data_only": build_pretest_family_scorecard(q1),
        "consistency_checks": consistency_checks(raw, cells, summaries_by_step, ledger_rows, lock),
        "figure_series_fixed8_primary_slot": figure_series,
        "counts": {"n_result_head_records": len(records), "n_cells": len(cells), "n_inventory_rows": len(inventory)},
    }


# ----------------------------------------------------------------------------------------------------------------------
# Report rendering (pure: summary dict in, Markdown text out)
# ----------------------------------------------------------------------------------------------------------------------

def f_gain(x, digits=4):
    """Signed fixed-decimal text of a gain, or "n/a". Pure."""
    return "n/a" if x is None else ("%+." + str(digits) + "f") % x


def f_num(x, digits=4):
    """Fixed-decimal text of a number, or "n/a". Pure."""
    return "n/a" if x is None else ("%." + str(digits) + "f") % x


def f_pct(x, digits=1):
    """Percent text of a share between 0 and 1, or "n/a". A share strictly between 0 and 1 that would be printed as 0 or as 100 percent is written as "<0.1%" or ">99.9%" (with `digits` decimals), so that a printed 0.0% or 100.0% always stands for exactly 0 or exactly 1. Pure."""
    if x is None:
        return "n/a"
    shown = ("%." + str(digits) + "f") % (100.0 * x)
    if 0.0 < x < 1.0 and float(shown) <= 0.0:
        return ("<%." + str(digits) + "f%%") % (10.0 ** -digits)
    if 0.0 < x < 1.0 and float(shown) >= 100.0:
        return (">%." + str(digits) + "f%%") % (100.0 - 10.0 ** -digits)
    return shown + "%"


def f_factor(x):
    """Text of the density factor 10**gain, or "n/a". Pure."""
    return "n/a" if x is None else "x%.3f" % (10.0 ** x)


def md_table(headers, rows):
    """Renders a Markdown table. Pure."""
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(":-" for _ in headers) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(str(c) for c in row) + " |")
    return "\n".join(lines)


def _set_text(eval_label, set_kind):
    """Plain description of an evaluation set. Pure."""
    return "%s (%s)" % (eval_label, SET_KIND_PLAIN.get(set_kind, set_kind))


def _find_board(summary, **wanted):
    """Returns the first leaderboard whose fields equal the given values, or None. Pure."""
    for board in summary["leaderboards"]:
        if all(board.get(k) == v for k, v in wanted.items()):
            return board
    return None


PRIMARY_SLOT = {"step_id": "S2_OPEN_Q4_18", "view": "h1", "tw_test_subset": "tw_test_a", "group": "A_joint_tw_us"}
NETWORK_WITH_PAST_PRICES = "cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128"


def _ci(inf):
    """Text "low to high" of the 95% interval of an inference dict. Pure."""
    return "%s to %s" % (f_gain((inf or {}).get("ci95_low")), f_gain((inf or {}).get("ci95_high")))


def _first(rows, **wanted):
    """Returns the first dict of `rows` whose fields equal all the given values, or None. Pure."""
    for row in rows or []:
        if all(row.get(k) == v for k, v in wanted.items()):
            return row
    return None


def _measures_label(entry_key):
    """Short name of an entry in tables about the fixed measures. Pure."""
    if entry_key == FIXED8:
        return "8 fixed"
    if entry_key == FIXED14:
        return "14 fixed (US)"
    return ENTRY_SHORT.get(entry_key, entry_key)


def _question(head):
    """Short text of the question that a spread model's comparison answers for the fixed measures. Pure."""
    return "adds to last month's range?" if head == PRIMARY_HEAD else "beats a constant, no prices?"


def _group_text(group):
    """Plain name of a group code ("A_joint_tw_us" or "B_us_only"); "n/a" for a missing code. Pure."""
    if group is None:
        return "n/a"
    return "Taiwan + US" if str(group).startswith("A") else "US only"


def _head_text(head):
    """Plain short name of a spread model. Pure."""
    return "primary" if head == PRIMARY_HEAD else "constant spread"


def _lower_conf(inf):
    """One-sided confidence that the true difference is below zero, from an inference dict. Pure."""
    c = (inf or {}).get("conf_gain_above_zero")
    return None if c is None else 1.0 - c


def _range_text(values, fmt=str):
    """Text of the range of a list of values: "n/a" when empty, one text when `fmt` writes the smallest and the largest value alike (equal values, or values that differ only in digits that `fmt` does not print), else "smallest to largest"; `fmt` turns a value into text. Pure."""
    present = [v for v in values if v is not None]
    if not present:
        return "n/a"
    low, high = fmt(min(present)), fmt(max(present))
    return low if low == high else "%s to %s" % (low, high)


def _family_text(n_rows):
    """Text that says how the family of comparisons of the fixed measures is made up, with its size; the product is written as the size only when `n_rows` equals it. Pure."""
    full = 2 * 2 * len(BASE_STEPS) * 2
    if n_rows == full:
        return "2 sets of measures x 2 views x %d evaluation sets x 2 questions = %d comparisons" % (len(BASE_STEPS), full)
    return "%d comparisons; the complete family of 2 sets of measures x 2 views x %d evaluation sets x 2 questions would hold %d" % (n_rows, len(BASE_STEPS), full)


def _below_range_text(rows):
    """Text of the range, over the given rows of `months_below_reference`, of the months below the reference: "10 to 14 of 94 months" when every row counts the same number of months, else the range of the shares; "n/a" without rows. Pure."""
    if not rows:
        return "n/a"
    counted = {r["n_months"] for r in rows}
    if len(counted) == 1:
        return "%s of %d months" % (_range_text([r["n_months_below_reference"] for r in rows]), counted.pop())
    return "%s of the months" % _range_text([r["share_below_reference"] for r in rows], f_pct)


def close_to_nominal(coverage, nominal=0.95, tolerance=0.02):
    """True when a coverage lies within `tolerance` of `nominal`, both ends included. The distance is rounded to 9 decimals before the comparison, so that two coverages at the same printed distance on either side of `nominal` are decided alike (in binary floating point abs(0.93 - 0.95) comes out below 0.02 and abs(0.97 - 0.95) above it). False for None. Pure."""
    return coverage is not None and round(abs(float(coverage) - nominal), 9) <= tolerance


def _cells_of_new_companies(summary):
    """The evaluation cells of new companies (sets Q2 and Q4) of the base steps, primary Taiwan subset, primary spread model. Returns (those cells, those of them whose Kish effective company count is below the pre-test bar, the bar). Pure."""
    bar = float(summary["parameters"]["n_eff_min_for_frame"])
    cells = [c for c in summary["cells"] if c["set_kind"] in ("Q2", "Q4") and c["tw_test_subset"] == "tw_test_a" and c["head"] == PRIMARY_HEAD and c["step_id"] in BASE_STEPS]
    return cells, [c for c in cells if float(c["n_eff_kish"]) < bar], bar


def _time_blocks(summary):
    """The numbers of time blocks that the saved paired comparisons rest on, ascending, read from the summary's rows on the time-block interval; an empty list when the summary names none. Pure."""
    return sorted({int(c["n_time_blocks"]) for c in (summary.get("calibration_of_the_time_block_interval") or []) if c.get("n_time_blocks") is not None})


def _counted_years_text(summary, train_cutoff_month):
    """Text of the calendar years of the counted months of the later-years sets (Q3, Q4) whose models were trained up to `train_cutoff_month`, read from the rows of `months_below_reference`: "2019 to 2026", or the one year when first and last agree; None when no such row has counted months. Pure."""
    rows = [r for r in summary["months_below_reference"] if r["train_cutoff_month"] == train_cutoff_month and r["set_kind"] in ("Q3", "Q4") and r.get("first_month") and r.get("last_month")]
    if not rows:
        return None
    first, last = min(str(r["first_month"]) for r in rows)[:4], max(str(r["last_month"]) for r in rows)[:4]
    return first if first == last else "%s to %s" % (first, last)


def _years_note(summary, train_cutoff_month):
    """`_counted_years_text` as a note in parentheses with a leading space, " (years 2023 to 2026)"; empty text when there is none. Pure."""
    years = _counted_years_text(summary, train_cutoff_month)
    return (" (years %s)" % years) if years else ""


def _primary_slot_months(summary, head):
    """First and last counted month over the rows of `months_below_reference` of the primary slot under one spread model, as (first, last); None when no such row has counted months. Pure."""
    rows = [r for r in summary["months_below_reference"] if r["step_id"] == PRIMARY_SLOT["step_id"] and r["view"] == PRIMARY_SLOT["view"] and r["group"] == PRIMARY_SLOT["group"] and r["head"] == head and r.get("first_month") and r.get("last_month")]
    if not rows:
        return None
    return min(str(r["first_month"]) for r in rows), max(str(r["last_month"]) for r in rows)


def _us_rows_at_most(cell, months_row):
    """Upper bound of the number of rows of US companies in an evaluation cell: a company holds at most one row per month, so the bound is (number of US companies) x (number of months of the set), the months being the counted months plus the months without a published value of `months_row`; never above the cell's number of rows. Returns (bound, number of months); (None, None) when a number is missing. Pure."""
    if not cell or not months_row or cell.get("n_us") is None or not cell.get("n_rows"):
        return None, None
    months = int(months_row.get("n_months") or 0) + int(months_row.get("n_months_without_a_published_value") or 0)
    if months <= 0:
        return None, None
    return min(int(cell["n_rows"]), int(cell["n_us"]) * months), months


def _months_of_the_cell_text(months_row):
    """Text of the number of months of an evaluation cell, for the two sentences on the size of the primary result (section 0 of the report and the offered paragraph for "The test"), and the note that those sentences put after the first and last month of their range phrase. The cell's companies and company-months include the rows of the months without a published monthly value (as `_us_rows_at_most` assumes), so the number of months is T = `n_months` (the counted months, those with a published monthly value) + `n_months_without_a_published_value` of `months_row`, while the first and last month of the row are those of the counted months only. Returns (count text, range note): with at least one month without a published value, ("12 months (11 with a published monthly value)", " (the first and the last month with a published monthly value)"); otherwise ("11 months", ""), the text that the two sentences held before this function. "1 month" in the singular, every other count in the plural. A missing or None count of months without a value counts as 0; a missing `n_months` raises, as the two sentences did before. Pure."""
    counted = int(months_row["n_months"])
    without = int(months_row.get("n_months_without_a_published_value") or 0)
    total = counted + without
    text = "%d %s" % (total, "month" if total == 1 else "months")
    if without > 0:
        return "%s (%d with a published monthly value)" % (text, counted), " (the first and the last month with a published monthly value)"
    return text, ""


def _mostly_taiwan_rows(cell, us_rows):
    """True when the bound `us_rows` shows that fewer than half of the cell's rows can be rows of US companies and the cell holds Taiwan companies. Pure."""
    return us_rows is not None and bool(cell) and (cell.get("n_tw") or 0) > 0 and 2 * us_rows < int(cell["n_rows"])


def _confidence_word(coverage):
    """What the coverage of a 95% interval points to: "overconfidence" when it lies below 95% and is not close to it (`close_to_nominal`), "underconfidence" when it lies above and is not close, None when it is close or missing. Pure."""
    if coverage is None or close_to_nominal(coverage):
        return None
    return "overconfidence" if coverage < 0.95 else "underconfidence"


def _confidence_clause(coverage_m, coverage_w, m_name, w_name):
    """Clause on what two coverages of 95% intervals point to, such as "overconfidence about `w`"; None when both are close to 95% or missing. Pure."""
    words = [(word, name) for word, name in ((_confidence_word(coverage_m), m_name), (_confidence_word(coverage_w), w_name)) if word]
    if not words:
        return None
    if len(words) == 2 and words[0][0] == words[1][0]:
        return "%s about %s and %s" % (words[0][0], words[0][1], words[1][1])
    return " and ".join("%s about %s" % pair for pair in words)


def _render_short_answers(summary):
    """Section 0 of the report: the short answers, every number taken from the summary. Returns Markdown lines. Pure."""
    L = ["## 0. Short answers", "", "Each number is repeated with its table in the section named in brackets. A \"gain\" is a difference of two scores on identical rows, in log10 units per company-month; a \"confidence\" is one-sided and comes from the small-sample method of section 4.", ""]
    ev = summary["student_measure_evidence"]
    board = {head: _find_board(summary, head=head, **PRIMARY_SLOT) for head in HEADS}
    cell = _first(summary["cells"], head=PRIMARY_HEAD, **PRIMARY_SLOT)
    f8 = {head: _first((board[head] or {}).get("entries"), entry_key=FIXED8) for head in HEADS}
    fail = {head: _first(summary["months_below_reference"], entry_key=FIXED8, step_id=PRIMARY_SLOT["step_id"], view="h1", head=head) for head in HEADS}
    net = None
    if cell and f8[PRIMARY_HEAD] and f8[COMPANION_HEAD] and fail[PRIMARY_HEAD] and fail[COMPANION_HEAD]:
        fm = fail[PRIMARY_HEAD]
        months_text, range_note = _months_of_the_cell_text(fm)
        L.append("**The primary result** (the comparison fixed before the test): companies of the locked test side, which no model was fitted on; %s; models frozen on data up to %s; Taiwan and US pooled. It holds %d companies (%d Taiwan + %d US), %d company-months and %s. Its Kish effective company count is %s, %s (the frame is the population of listed companies that the sample was drawn from). [4]" % (("predictions made in %s to %s%s, each for the following month" % (fm["first_month"], fm["last_month"], range_note)) if fm.get("first_month") and fm.get("last_month") else "each prediction made for the following month", cell["model_cutoff"], cell["n_companies"], cell["n_tw"], cell["n_us"], cell["n_rows"], months_text, f_num(cell["n_eff_kish"], 2), ("below the pre-test bar of %d, so every statement about it carries the label \"not established for the frame\"" if float(cell["n_eff_kish"]) < float(summary["parameters"]["n_eff_min_for_frame"]) else "which reaches the pre-test bar of %d for statements about the frame") % int(summary["parameters"]["n_eff_min_for_frame"])))
        L.append("")
        a, b = f8[PRIMARY_HEAD], f8[COMPANION_HEAD]
        ia, ib = a["inference"], b["inference"]
        prim = [r for r in ev["rows"] if r["entry_key"] == FIXED8 and r["step_id"] == PRIMARY_SLOT["step_id"] and r["view"] == PRIMARY_SLOT["view"] and r["group"] == PRIMARY_SLOT["group"]]
        verdicts = sorted({r["verdict"] for r in prim})
        if "Gain shown" in verdicts:
            lead = "The test shows a gain on the primary result in at least one of its two comparisons"
        elif any(v.startswith("Exploratory") for v in verdicts):
            lead = "The test gives only a signal that does not survive the control for multiple comparisons"
        else:
            lead = "The test does not show it"
        small = ""
        if None not in (ia.get("upper_one_sided_95"), ib.get("upper_one_sided_95"), ia.get("delta_min"), ib.get("delta_min")) and ia["upper_one_sided_95"] > ia["delta_min"] and ib["upper_one_sided_95"] > ib["delta_min"]:
            small = " Both upper bounds lie above the smallest gain worth collecting that was fixed before the test (%s and %s), so the test does not exclude a gain worth collecting either." % (f_gain(ia["delta_min"]), f_gain(ib["delta_min"]))
        L.append("1. **Guess: the chosen real-economy and business measures are good predictors of the monthly highest and lowest price.** %s (verdicts of the two comparisons on the primary result: %s). The student's network with the 8 fixed measures scored %s relative to a reference that knows last month's price range and the company's size (density factor %s; 95%% interval %s; confidence that the true gain is above zero %s; %s of %s time blocks won), and %s relative to a constant that uses no price information (density factor %s; 95%% interval %s; confidence %s; %s of %s time blocks won). The smallest true gain that the test would have found with 80%% probability is %s (first comparison) and %s (second); the one-sided 95%% upper bounds of the true gain are %s and %s.%s [5.1]" % (lead, "; ".join(verdicts) or "none", f_gain(a["gain_over_reference"]), f_factor(a["gain_over_reference"]), _ci(ia), f_pct(ia.get("conf_gain_above_zero")), ia.get("tb_fold_wins"), ia.get("tb_n_folds"), f_gain(b["gain_over_reference"]), f_factor(b["gain_over_reference"]), _ci(ib), f_pct(ib.get("conf_gain_above_zero")), ib.get("tb_fold_wins"), ib.get("tb_n_folds"), f_gain(ia.get("smallest_detectable_gain_80pct")), f_gain(ib.get("smallest_detectable_gain_80pct")), f_gain(ia.get("upper_one_sided_95")), f_gain(ib.get("upper_one_sided_95")), small))
    kinds = {}
    for r in ev["rows"]:
        if r["verdict"].startswith("Exploratory"):
            kinds[r["set_kind"]] = kinds.get(r["set_kind"], 0) + 1
    mult = ev["multiplicity"]
    n_bh = mult.get("bh_largest_rank") or 0
    survive = "None survives the control for multiple comparisons" if n_bh == 0 else ("1 survives the control for multiple comparisons" if n_bh == 1 else "%d survive the control for multiple comparisons" % n_bh)
    L.append("2. **All comparisons that test the fixed measures** (%s): %s. The unadjusted signals lie on these kinds of evaluation set: %s. %s (Benjamini-Hochberg at 5%%): the smallest one-sided p is %s and the Benjamini-Hochberg bar for the smallest p is %s. [5.1]" % (_family_text(ev["n_rows"]), "; ".join("%s: %d" % (k, v) for k, v in sorted(ev["verdict_counts"].items())), ("; ".join("%s (%s): %d" % (k, SET_KIND_PLAIN.get(k, k), v) for k, v in sorted(kinds.items())) or "none"), survive, f_num(mult.get("smallest_p"), 4), f_num(mult.get("bh_threshold_of_rank_1"), 5)))
    if board[PRIMARY_HEAD]:
        top = board[PRIMARY_HEAD]["entries"][0]
        net = _first(board[PRIMARY_HEAD]["entries"], entry_key=NETWORK_WITH_PAST_PRICES)
        if top and net:
            shown = bool(top.get("candidates_include_past_price_inputs")) and top["inference"].get("ci95_low") is not None and top["inference"]["ci95_low"] > 0.0
            title3 = "Past prices did show a gain on the same rows." if shown else "The highest-scoring entry on the same rows, and the student's network with inputs that a selector chose."
            w_part, m_part = net.get("gain_w_part_primary_head"), net.get("gain_m_part_primary_head")
            parts = ("its gain comes from the width of the range (`w`: %s) and not from where the range lies (`m`: %s)" if (w_part is not None and m_part is not None and w_part > 0.0 >= m_part) else "the two parts of its gain are: width of the range (`w`) %s, place of the range (`m`) %s") % (f_gain(w_part), f_gain(m_part))
            inv_net = _first(summary["inventory"], entry_key=NETWORK_WITH_PAST_PRICES, view="h1", train_cutoff_month=(cell or {}).get("model_cutoff"))
            chosen = " (the chosen inputs include last month's price range)" if "lag1_w_gap" in ((inv_net or {}).get("features") or []) else ""
            L.append("3. **%s** %s: %s (95%% interval %s; confidence %s). The student's own network, fed inputs that a selector chose from candidates that include past prices%s: %s (95%% interval %s; confidence %s); %s. These confidences are not adjusted for the number of entries compared. [4, 6.2]" % (title3, ENTRY_SHORT.get(top["entry_key"], top["entry_key"]), f_gain(top["gain_over_reference"]), _ci(top["inference"]), f_pct(top["inference"].get("conf_gain_above_zero")), chosen, f_gain(net["gain_over_reference"]), _ci(net["inference"]), f_pct(net["inference"].get("conf_gain_above_zero")), parts))
    wt = _first(summary["winner_tables"], head=PRIMARY_HEAD, candidate_set="no_past_price_candidates", **PRIMARY_SLOT)
    if wt and wt.get("highest_scoring_entry_key") == FIXED8:
        parts = []
        for cmp_row in wt["candidate_minus_highest_scoring"]:
            inf = cmp_row["inference"]
            parts.append("%s: %s (95%% interval %s; confidence that it scores lower %s)" % (ENTRY_SHORT.get(cmp_row["candidate_entry_key"], cmp_row["candidate_entry_key"]), f_gain(inf["delta"]), _ci(inf), f_pct(_lower_conf(inf))))
        L.append("4. **Among the entries that use no past prices, the student's 8 fixed measures scored highest on the primary result.** Paired differences to it on identical rows: %s. [6.2]" % "; ".join(parts))
    if fail[PRIMARY_HEAD] and fail[COMPANION_HEAD] and board[PRIMARY_HEAD]:
        fa, fb = fail[PRIMARY_HEAD], fail[COMPANION_HEAD]
        past = {e["entry_key"] for e in board[PRIMARY_HEAD]["entries"] if e["candidates_include_past_price_inputs"]}
        sa, sb = fa.get("guess_of_at_most_10pct_failure_months"), fb.get("guess_of_at_most_10pct_failure_months")
        status = sa if sa == sb else "%s against the reference that knows last month's range; %s against the constant" % (sa, sb)
        past_rows = {head: [r for r in summary["months_below_reference"] if r["step_id"] == PRIMARY_SLOT["step_id"] and r["view"] == PRIMARY_SLOT["view"] and r["group"] == PRIMARY_SLOT["group"] and r["head"] == head and r["entry_key"] in past and r["share_below_reference"] is not None] for head in HEADS}
        past_text = (" On the same rows the %d entries that use past prices scored below those references in %s and in %s." % (len(past), _below_range_text(past_rows[PRIMARY_HEAD]), _below_range_text(past_rows[COMPANION_HEAD]))) if past_rows[PRIMARY_HEAD] and past_rows[COMPANION_HEAD] else ""
        fixed_rows = [r for r in summary["months_below_reference"] if r["entry_key"] in STUDENT_FIXED_ENTRIES and not r["constant_predictor"] and r["share_below_reference"] is not None]
        by_status = {}
        for r in fixed_rows:
            by_status[r["guess_of_at_most_10pct_failure_months"]] = by_status.get(r["guess_of_at_most_10pct_failure_months"], 0) + 1
        L.append("5. **Guess: failure months are outliers, 10%% of months or fewer.** %s. The student defines a failure month as a month in which none of the selected measures was a useful or highly correlated predictor of the month's highest and lowest price (the student's words are quoted in section 5.2). The saved files hold a monthly score for each model and none for a single measure, so they give an upper bound only: the failure months are among the months in which the network with the 8 fixed measures scored below its reference. Those were %d of %d months (%s; 95%% interval %s to %s) against the reference that knows last month's range, and %d of %d (%s; %s to %s) against the constant.%s Over the %d slots in which a fixed-measure model is not a constant predictor: %s. [5.2]" % (status, fa["n_months_below_reference"], fa["n_months"], f_pct(fa["share_below_reference"]), f_pct(fa["wilson95_low"]), f_pct(fa["wilson95_high"]), fb["n_months_below_reference"], fb["n_months"], f_pct(fb["share_below_reference"]), f_pct(fb["wilson95_low"]), f_pct(fb["wilson95_high"]), past_text, len(fixed_rows), "; ".join("%s: %d" % (k, v) for k, v in sorted(by_status.items())) or "none"))
    card = summary["pretest_family_prior_scorecard_training_data_only"]
    v = (card.get("by_view_and_head") or {}).get("h1|%s" % PRIMARY_HEAD)
    if v and v["n_families_with_a_verdict"]:
        L.append("6. **Guess: the Yes/No prior over %s measure families.** It can be checked on training data only (the locked test scored no single family). One month ahead, primary spread model, strict reading: right for %d of %d families; %d of the %s \"Yes\" reached \"Gain shown\" and %d of the %s \"No\" stayed without one. [5.3]" % (card.get("total_families"), v["right_strict"], v["n_families_with_a_verdict"], v["yes_right_strict"], card.get("student_yes_count"), v["no_right_strict"], card.get("student_no_count")))
    far = sorted([r for r in summary["inputs_far_outside_their_baseline"] if r["entry_key"] == FIXED8 and r["view"] == "h1" and r["eval_label"] == (cell or {}).get("eval_label") and r["share_of_rows_beyond_3_sd"] is not None], key=lambda r: -r["share_of_rows_beyond_3_sd"])[:3]
    gate = [((t.get("splits") or {}).get(s) or {}).get("mean_gate_trigger_rate") for t in summary["training_side_cross_validation_of_the_fixed_measure_models"] if t["entry_key"] == FIXED8 and t["view"] == "h1" for s in ("cs", "tb")]
    gate = [g for g in gate if g is not None]
    const = [r for r in summary["inventory"] if r["predictions_constant_on_training_rows"]]
    a = f8[PRIMARY_HEAD]
    if far and a:
        ratio = far[0]["share_of_rows_beyond_3_sd"] / 0.0027
        us_rows, _ = _us_rows_at_most(cell, fail[PRIMARY_HEAD])
        parts7 = ["The model takes each measure as normally distributed around a stable baseline. Share of the company-months of the primary result in which a measure lies more than 3 baseline standard deviations from its baseline mean (counted without weights among the company-months that have a value of the measure): %s. Independent draws from a normal distribution around the baseline would give about 0.27%%; the largest share is %s times that. These measures have one value per home economy and month, which all companies of that economy share, so the company-months are not independent observations%s; the shares show how far a series moved from its baseline in the months of the test and are not a significance test (section 6.1)." % ("; ".join("`%s` %s" % (r["feature"], f_pct(r["share_of_rows_beyond_3_sd"])) for r in far), ("about %d" % int(round(ratio))) if ratio >= 10.0 else f_num(ratio, 1), ", and most of them belong to companies listed in Taiwan" if _mostly_taiwan_rows(cell, us_rows) else "")]
        if gate:
            parts7.append("In cross-validation on the training data the abnormal-value gate fired in %s of the held-out company-months (%d measures, one month ahead; the gate's two thresholds were chosen by the fit)%s" % (_range_text(gate, f_pct), len(FIXED8_FEATURES), ", so the fitted model treated \"abnormal\" as a frequent state and not as an exception." if min(gate) >= 0.5 else "."))
        if net and net["inference"].get("ci95_low") is not None and net["inference"]["ci95_low"] > 0.0:
            parts7.append("The network itself can learn: with other inputs it showed a gain (point 3).")
        if a.get("coverage_m95") is not None and a.get("coverage_w95") is not None:
            close = close_to_nominal(a["coverage_m95"]) and close_to_nominal(a["coverage_w95"])
            us_part = ""
            if a.get("coverage_m95_us") is not None and a.get("coverage_w95_us") is not None:
                us_clause = _confidence_clause(a["coverage_m95_us"], a["coverage_w95_us"], "`m`", "`w`")
                us_part = " For the US companies alone%s: %s and %s%s." % ((", which carry %s of the weight in the score" % f_pct(cell["us_weight_share"])) if cell and cell.get("us_weight_share") is not None else "", f_pct(a["coverage_m95_us"]), f_pct(a["coverage_w95_us"]), (", which points to %s for them" % us_clause) if us_clause else "")
            parts7.append("Its stated uncertainty on the primary result, counted over company-months without weights: %s of the observed `m` and %s of the observed `w` fell inside its 95%% intervals, %s.%s" % (f_pct(a["coverage_m95"]), f_pct(a["coverage_w95"]), "which is close to calibrated" if close else "which points to %s" % _confidence_clause(a["coverage_m95"], a["coverage_w95"], "`m`", "`w`"), us_part))
        parts7.append("%d of the %d frozen models predict a constant%s" % (len(const), len(summary["inventory"]), ": there the training procedure itself chose not to use the inputs." if const else "."))
        L.append("7. **The model.** %s [6, 2.2]" % " ".join("(%s) %s" % ("abcdefgh"[i], part) for i, part in enumerate(parts7)))
    checks = summary["consistency_checks"]
    failed = [name.replace("_", " ") for name, chk in checks.items() if not chk.get("passes")]
    gaps = [abs(r["inference"]["normal_conf_gain_above_zero_as_saved_method"] - r["inference"]["conf_gain_above_zero"]) for r in ev["rows"] if r["inference"].get("normal_conf_gain_above_zero_as_saved_method") is not None]
    pooled_cells = [c for c in summary["cells"] if c.get("company_se_expected_variance_ratio") is not None and c.get("coverage_of_nominal_95pct_interval") and c["tw_test_subset"] in PRIMARY_SUBSETS]
    saved_cov = [c["coverage_of_nominal_95pct_interval"]["saved_method_normal_reference_on_the_saved_se"] for c in pooled_cells]
    here_cov = [c["coverage_of_nominal_95pct_interval"]["this_module_student_t_with_df_company_on_the_corrected_se"] for c in pooled_cells]
    cal = summary.get("calibration_of_the_time_block_interval") or []
    too_sure = ""
    if pooled_cells and cal and all(v is not None and v < 0.95 for v in saved_cov):
        too_sure = " The saved 95%% intervals are too narrow for so few effective companies and time blocks: for independent, normally distributed differences they would hold the true gain with probability %s in the Taiwan + US cells where the company standard error is the larger one, and with %s where the time-block standard error is; the intervals of this report hold it with %s and with 95%% under the same assumptions. [9.1]" % (_range_text(saved_cov, f_pct), _range_text([c["coverage_of_nominal_95pct_interval_saved_method_normal_reference"] for c in cal], f_pct), _range_text(here_cov, f_pct))
    L.append("8. **Evidence on the saved scoring and the training regime.** %d of %d consistency checks on the saved result files pass%s. They can expose an inconsistency; they cannot prove the scoring program right. The saved confidences use the normal distribution and no control for multiple comparisons; over the %d comparisons of point 2 they differ from the small-sample confidences of this report by at most %s percentage points. [9]%s" % (len(checks) - len(failed), len(checks), ("; not passing: " + "; ".join(failed)) if failed else "", len(gaps), f_num(100.0 * max(gaps), 1) if gaps else "n/a", too_sure))
    L.append("")
    return L


def _render_definitions(summary):
    """Section 1 of the report: targets, views, score, gain, references, thresholds. Returns Markdown lines. Pure."""
    th = summary["parameters"]["smallest_gain_worth_collecting_by_view_and_head_fixed_before_the_test"]
    L = ["## 1. What is predicted, and what the score means", ""]
    L.append("- **Entry**: one company and one month. **Targets**: `m = 0.5 * ln(H * L / A^2)` (where the month's price range lies relative to the previous month's last price `A`; `H` and `L` are the month's highest and lowest price) and `w = ln(H / L)` (how wide the range is). Both are natural-log ratios without a currency. `ln(H / A) = m + w / 2` and `ln(L / A) = m - w / 2`, so a statement about `m` and `w` is a statement about the month's highest and lowest price. Point errors are given in log points x 100 (\"pp\": 1 pp = 0.01 natural-log units, close to 1% of the price).")
    L.append("- **Views**: `tier1` explains a month from measures of the same month (gap 0); `h1` predicts a month from what was available one month before (gap 1). In the `h1` view a row carries the month in which the prediction is made (`buy_month` in the pipeline) and the predicted month is the next one; in the `tier1` view it carries the predicted month.")
    L.append("- **Evaluation sets**: companies were split at random, inside strata, into a training side and a locked test side; months are cut at 2018-12 and, for the second round, at 2022-12. `Q1` = training companies up to the cutoff (all fitting and all design choices), `Q2` = test-side companies up to the cutoff, `Q3` = training companies after the cutoff, `Q4` = test-side companies after the cutoff; the suffix `_18` or `_22` names the cutoff.")
    L.append("- **Score** (the course's score): the mean log10 probability density that a model gave to the observed `(m, w)`, first averaged per company, then averaged over companies with weights 1 / (probability that the company was drawn). Higher is better. The density is a Student-t distribution for `m` times a hurdle log-normal distribution for `w` (a probability for `w = 0` and a log-normal distribution for `w > 0`).")
    L.append("- **Gain**: score of a model minus score of a reference **on the same rows**, in log10 units per company-month. `10^gain` is the factor on the geometric-mean probability density: +0.05 is x1.122, +0.10 is x1.259, -0.05 is x0.891, -0.10 is x0.794.")
    L.append("- **Spread models (\"heads\")**: every entry's predicted centre is scored under two models of the spread. `%s` (primary, fixed before the test): the spread of both targets depends on the company's price range of the previous month and on the company's size. `%s` (companion): one constant spread; the spread then uses no price information." % (PRIMARY_HEAD, COMPANION_HEAD))
    L.append("- **Two references, two questions.** `null_ref`: constant centre, same spread model as the candidate. Under the primary spread model a gain over `null_ref` asks: *do the measures add anything once last month's range and the company's size are known?* The intercept-only reference has a constant centre and a constant spread; under the constant-spread model a gain over it asks: *do the measures beat a constant when the model and the reference use no price information?*")
    L.append("- **Smallest gain worth collecting** (fixed by Stage 5 before the test): %s (`h1`, primary), %s (`h1`, constant spread), %s (`tier1`, primary), %s (`tier1`, constant spread), all in log10 units per company-month." % (f_num(th["h1"][PRIMARY_HEAD], 5), f_num(th["h1"][COMPANION_HEAD], 5), f_num(th["tier1"][PRIMARY_HEAD], 5), f_num(th["tier1"][COMPANION_HEAD], 5)))
    L.append("- **Kish effective company count**: `(sum of weights)^2 / sum of squared weights`; the number of equally weighted companies that would give the same precision. Below %d a result is labelled \"not established for the frame\"." % int(summary["parameters"]["n_eff_min_for_frame"]))
    L.append("")
    return L


def _render_models(summary):
    """Section 2 of the report: roster, frozen models, feature dictionary, refit changes. Returns Markdown lines. Pure."""
    inv = summary["inventory"]
    dic = summary["dictionaries_copied_from_the_stage5_report"]
    fixed8_features = next((r["features"] for r in inv if r["entry_key"] == FIXED8), [])
    fixed14_features = next((r["features"] for r in inv if r["entry_key"] == FIXED14), [])
    roster = {}
    for r in inv:
        roster.setdefault(r["entry_key"], r)
    origins = {}
    for r in roster.values():
        origins[str(r.get("origin"))] = origins.get(str(r.get("origin")), 0) + 1
    L = ["## 2. The models and what was fed into them", ""]
    L.append("%d roster entries were frozen on data up to 2018-12 and, in separate folders, fitted again on data up to 2022-12; each has one model per view, so %d frozen models in all. Entries by recorded origin: %s." % (len(roster), len(inv), "; ".join("`%s`: %d" % (k, v) for k, v in sorted(origins.items()))))
    L.append("")
    L.append("### 2.1 Roster (model dictionary)")
    L.append("")
    L.append(md_table(["Entry (code identifier)", "Plain description", "Group", "Recorded origin", "Input rule", "Past prices among candidate inputs", "Complexity rank (locked, ordinal)"], [["`%s`" % k, ENTRY_PLAIN.get(k, "(no description in this module)"), _group_text(r.get("group")), "`%s`" % r.get("origin"), "`%s`" % r.get("input_rule"), "yes" if r.get("candidates_include_past_price_inputs") else "no", r.get("complexity_rank")] for k, r in sorted(roster.items())]))
    L.append("")
    L.append("Words in the entry names: \"student's network\" = the student's design, a gate for abnormal values followed by 128 hidden units with the hyperbolic-tangent activation (`tanh`) and 2 outputs; GRU = gated recurrent unit, a small recurrent network that reads the last months in order; EWMA = exponentially weighted moving average, a smoothed history of an input; ridge = linear regression with a penalty on large coefficients; \"selector\" = a program that chose the inputs on training data only. The complexity rank is an ordinal label fixed before the test (lower = simpler); it is not the parameter count, which stands in 2.2.")
    L.append("")
    if dic["model_rows"]:
        L.append("Rows copied by program, unchanged, from the model dictionary of `Data analysis/%s` (its section 3.0; the parameter counts in its last column come from the cross-validation on the training data and can differ from the frozen models' counts in 2.2):" % dic["source_file"])
        L.append("")
        L.append(md_table(dic["model_header"], [[dic["model_rows"][k].get(h, "") for h in dic["model_header"]] for k in sorted(dic["model_rows"])]))
        L.append("")
    if dic["entries_without_a_row"]:
        L.append("No row was copied for: %s." % ", ".join("`%s`" % k for k in dic["entries_without_a_row"]))
        L.append("")
    L.append("### 2.2 The frozen models")
    L.append("")
    L.append("\"Spread of predictions\" is the standard deviation of the model's two outputs over its own training rows, as recorded when the model was frozen. **A model whose two spreads are below %g predicts the same pair of numbers for every row: it does not use its inputs.**" % summary["parameters"]["constant_prediction_sd_tol"])
    L.append("")
    rows = []
    for r in inv:
        rows.append(["`%s`" % r["entry_key"], r["view"], r["train_cutoff_month"], r["n_features"], ", ".join("`%s`" % f for f in r["features"]), r["n_params"], r["n_train_rows"], "%.2e / %.2e" % (r["train_pred_m_sd"], r["train_pred_z_sd"]) if (r["train_pred_m_sd"] is not None and r["train_pred_z_sd"] is not None) else "n/a", "**constant**" if r["predictions_constant_on_training_rows"] else "varies", "`%s`" % json.dumps(r["best_hparams"], sort_keys=True)])
    L.append(md_table(["Entry (code identifier)", "View", "Trained to", "Inputs", "Input features", "Parameters", "Training rows", "Spread of predictions (m / ln w)", "Uses its inputs?", "Chosen hyperparameters"], rows))
    L.append("")
    const = [r for r in inv if r["predictions_constant_on_training_rows"]]
    L.append("**%d of the %d frozen models are constant predictors:** %s. Their test scores compare one constant with another and say nothing about the listed inputs." % (len(const), len(inv), "; ".join("`%s` (%s, trained to %s)" % (r["entry_key"], r["view"], r["train_cutoff_month"]) for r in const) if const else "none"))
    L.append("")
    network = [r for r in inv if str(r["entry_key"]).endswith("cell46_tanh_128") and (r.get("best_hparams") or {}).get("l2_weight_decay") is not None]
    if const and network:
        largest = max(r["best_hparams"]["l2_weight_decay"] for r in network)
        with_largest = [r for r in network if r["best_hparams"]["l2_weight_decay"] == largest]
        n_both = sum(1 for r in with_largest if r["predictions_constant_on_training_rows"])
        L.append("How they came about, as far as the saved files show: the search over hyperparameters on the training data chose the weight penalty `l2_weight_decay` = %s for %d of the %d frozen models of the student's network, the largest value chosen for that network, and %d of those %d are constant predictors (of the %d constant predictors, %d are models of the student's network).%s" % (f_num(largest, 2), len(with_largest), len(network), n_both, len(with_largest), len(const), sum(1 for r in const if str(r["entry_key"]).endswith("cell46_tanh_128")), (" So for %s the inner validation on the training data preferred shrinking the network to a constant over using the inputs." % ("these models" if n_both == len(with_largest) else "the %d of them that predict a constant" % n_both)) if n_both else ""))
        L.append("")
    L.append("### 2.3 Feature dictionary")
    L.append("")
    needed = sorted({f for r in inv for f in r["features"]}, key=lambda f: (0 if f in fixed8_features else (1 if f in fixed14_features else 2), f))
    L.append(md_table(["Feature (code identifier)", "Among the student's 8 fixed measures (Taiwan + US)", "Among the student's 14 fixed measures (US)", "Short meaning (this module)"], [["`%s`" % f, "yes" if f in fixed8_features else "no", "yes" if f in fixed14_features else "no", FEATURE_PLAIN.get(f, "(no description in this module)")] for f in needed]))
    L.append("")
    if dic["feature_rows"]:
        L.append("Rows copied by program, unchanged, from the feature dictionary of `Data analysis/%s` (its section 2.0: unit, public source, update frequency, market coverage and the transform applied before modelling). \"Within-eco `W5_2004` z-score\" means: the value minus the mean, divided by the standard deviation, both taken over 2004-01 up to the training cutoff inside the company's home economy." % dic["source_file"])
        L.append("")
        copied = []
        for f in needed:
            row = dic["feature_rows"].get(f)
            cells = [row.get(h, "") for h in dic["feature_header"]] if row else None
            if cells is not None and cells not in copied:
                copied.append(cells)
        L.append(md_table(dic["feature_header"], copied))
        L.append("")
    if dic["features_without_a_row"]:
        L.append("The Stage 5 dictionary holds no row for: %s. For these only the short meaning above is given; source, frequency and transform were not copied and are not asserted here." % ", ".join("`%s`" % f for f in dic["features_without_a_row"]))
        L.append("")
    if dic["feature_rows"] or dic["model_rows"]:
        L.append("Abbreviations inside the copied rows (glosses of the AI): PIT = point in time (the value as it was filed at the time); MLE = maximum likelihood estimation; `Option 2A` = the probability density of section 1; `W5_2004` = the baseline window from 2004-01 up to the training cutoff; `robust_softsign(x)` = `u / (1 + |u|)` with `u = (x - training median) / (1.349 x training interquartile range)`, which bounds extreme values; ECDF = empirical cumulative distribution function; `is_TW` = an indicator of the Taiwan market, which no model may use; `Suite 10C` = a Stage 5 check that predictions do not reveal the market; BP = best practices; TB = cross-validation by time blocks; `h = 1` or `h1` = one month ahead; `TW` = Taiwan; AV = Alpha Vantage; TWSE = Taiwan Stock Exchange; CBC = Taiwan's central bank; SEC EDGAR = the filing system of the US Securities and Exchange Commission; BEA = US Bureau of Economic Analysis; FRED = the data service of the Federal Reserve Bank of St. Louis; IMF WEO = the International Monetary Fund's World Economic Outlook; PCPS = the IMF's Primary Commodity Price System; ECB = European Central Bank; MNAR = missing not at random; ASC 842 = the US accounting standard for leases.")
        L.append("")
    L.append("### 2.4 Fitting again on data up to 2022-12")
    L.append("")
    L.append("Features dropped and added by the entries that select their own features (the fixed-measure entries keep theirs by the student's ruling):")
    L.append("")
    rows = []
    for c in summary["feature_changes_between_cutoffs"]:
        if c["entry_key"] in STUDENT_FIXED_ENTRIES:
            continue
        rows.append(["`%s`" % c["entry_key"], c["view"], "%d -> %d" % (c["n_features_2018"], c["n_features_2022"]), ", ".join("`%s`" % f for f in c["dropped"]) or "none", ", ".join("`%s`" % f for f in c["added"]) or "none"])
    L.append(md_table(["Entry", "View", "Inputs 2018 -> 2022", "Dropped", "Added"], rows))
    L.append("")
    return L


def _render_comparability(summary):
    """Section 3 of the report: which numbers can be compared with which. Returns Markdown lines. Pure."""
    cell_q2 = _first(summary["cells"], step_id="S1_OPEN_Q2_18", view="h1", tw_test_subset="tw_test_a", group="A_joint_tw_us", head=PRIMARY_HEAD)
    cell_q4 = _first(summary["cells"], head=PRIMARY_HEAD, **PRIMARY_SLOT)
    L = ["## 3. Which numbers can be compared with which", ""]
    new_cells, below_new, _ = _cells_of_new_companies(summary)
    hashes_equal = bool((summary["consistency_checks"].get("rows_of_the_2018_model_slices_equal_rows_of_the_2022_variant_sets") or {}).get("passes"))
    L.append("An **evaluation cell** is one opening step, one evaluation set, one view, one Taiwan subset, one group and one spread model; inside a cell every entry is scored on the same rows of the same companies (checked: section 9).")
    L.append("")
    rows = [
        ["Two entries inside one cell", "**Yes**: raw scores, gains and paired differences", "Same rows, same companies, same weights."],
        ["An entry whose inputs include past prices against an entry with non-price inputs, inside one cell", "**Yes as scores; they answer different questions**", "The scores are of the same outcomes. The entries differ in the information they may use, so a difference between them shows what past prices add; it is not a contest between model designs."],
        ["The same entry in two evaluation sets (raw score)", "**No**", "The rows differ. The reference that uses no measure scores %s on Q2_18 and %s on Q4_18 (`h1`, Taiwan + US, primary spread model): a raw score mostly shows how calm the months of the set were." % (f_num(cell_q2["null_ref_score"] if cell_q2 else None), f_num(cell_q4["null_ref_score"] if cell_q4 else None))],
        ["The same entry in two evaluation sets (gain over the reference of each set)", "**Partly**: same unit, different question", "A gain is measured against the same kind of reference on each set's own rows. It still depends on the set: Q2 holds new companies in the training years, Q4 new companies in later years, Q3 training companies in later years."],
        ["Taiwan + US group against US-only group", "**No**", "Different companies and weights. The US part of a pooled model's score is a slice of a model trained on both markets, not a US-only model; that both hold the same number of US companies does not make the rows identical (not verified)."],
        ["Model frozen at 2018-12 against the model fitted again to 2022-12", "**Only on identical rows**", "Steps S7 and S8 %s both on the same rows after 2022-12%s; %s. Scores of the 2018 model on its rows after 2018-12%s are not comparable with scores of the 2022 model on the rows after 2022-12." % ("score" if hashes_equal else "are meant to score", _years_note(summary, "2022-12"), "row-key hashes equal: section 9" if hashes_equal else "the check of the row-key hashes in section 9 does not pass, so it is not confirmed that the rows are the same", _years_note(summary, "2018-12"))],
        ["`tier1` against `h1`", "**No**", "Different information (same month against one month earlier) and different rows. A difference between them is a difference between explaining and predicting, not between models."],
        ["Primary spread model against constant spread, same entry and rows", "**Numerically yes, as a test of the measures no**", "Both are log10 densities of the same outcomes. Their difference measures what last month's range and the company's size add to the spread, which every entry and the reference get alike."],
        ["Score against point errors, interval coverage or direction skill", "**No**", "They measure different properties (whole distribution, centre only, interval width, sign only) and cannot be converted into each other. Point errors of the references were not saved, so point-error skill over a reference cannot be stated."],
        ["Cross-validation on the training data against the locked test", "**Loosely**: sign and size of the gain only", "Cross-validation fits a model per fold on training companies; the test scores one frozen model on other rows. Design choices were made on the training data, so its gains lean optimistic."],
        ["Cells with a Kish effective company count below %d" % int(summary["parameters"]["n_eff_min_for_frame"]), "**Comparable, but \"not established for the frame\"**", "Too few effective companies to generalize to all listed companies; %s." % (("this holds for every cell of new companies in this test" if len(below_new) == len(new_cells) else "this holds for %d of the %d cells of new companies in this test" % (len(below_new), len(new_cells))) if below_new else "no cell of new companies in this test lies below that count")],
    ]
    L.append(md_table(["Comparison", "Comparable?", "Why"], rows))
    L.append("")
    L.append("**The most comparable metric the saved results allow** is therefore the paired gain over a reference on identical rows, with its interval; across cells it can be read beside the gain of the best entry of the same cell.")
    L.append("")
    return L


def _render_scores(summary):
    """Section 4 of the report: the primary result, the entry selected by the pre-test rule on each set, and all cells. Returns Markdown lines. Pure."""
    L = ["## 4. Scores in comparable terms", ""]
    blocks = _time_blocks(summary)
    blocks_between = ("%s blocks of months" % " or ".join(str(b) for b in blocks)) if blocks else "blocks of months"
    blocks_df = ("%s blocks, so %s" % (" or ".join(str(b) for b in blocks), " or ".join(str(b - 1) for b in blocks))) if blocks else "the number of blocks minus 1"
    L.append("How the uncertainty is computed (the AI's method; the saved results use the normal distribution on the larger of two standard errors). Two standard errors are saved with every paired difference: one from the spread between companies, one from the spread between " + blocks_between + ". Here each gets a Student-t reference with its own degrees of freedom (company standard error: the effective number of weighted terms minus 1; time-block standard error: " + blocks_df + "), and the less certain of the two is reported. In a cell that pools Taiwan and US companies the saved company standard error is first multiplied by a factor slightly above 1, because its formula is expected to come out too small when a few companies carry much of the weight; the factor is 1 in a US-only cell (section 9.1 gives the factor of every cell and how well the resulting intervals hold their stated 95%). \"Confidence gain > 0\" is the one-sided confidence that the true gain is above zero; \"smallest detectable gain\" is the true gain that a one-sided 5% test would have found with 80% probability.")
    L.append("")
    for head in HEADS:
        board = _find_board(summary, head=head, **PRIMARY_SLOT)
        cell = _first(summary["cells"], head=head, **PRIMARY_SLOT)
        if not board or not cell:
            continue
        months_span = _primary_slot_months(summary, head)
        L.append("**The primary result: new companies, %s, models frozen at %s, Taiwan + US. Spread model: %s. Reference: `%s`, score %s.** Companies: %d (%d Taiwan + %d US); company-months: %d; Kish effective company count: %s (\"%s\"); the US companies carry %s of the weight; degrees of freedom used for the company standard error: %s (exact value if every company of a market had the same weight and the same variance: %s); factor on the saved company standard error: %s." % (("predictions made from %s to %s, each for the following month" % months_span) if months_span else "each prediction made for the following month", cell["model_cutoff"], HEAD_PLAIN[head], board["reference"], f_num(cell["null_ref_score"] if head == PRIMARY_HEAD else cell["intercept_only_null_score"]), cell["n_companies"], cell["n_tw"], cell["n_us"], cell["n_rows"], f_num(cell["n_eff_kish"], 2), cell["frame_label"], f_pct(cell["us_weight_share"]), f_num(cell["df_company"], 1), f_num(cell.get("df_company_exact_if_two_equal_variance_weight_classes"), 1), f_num(cell.get("company_se_correction_factor"), 3)))
        L.append("")
        rows = []
        for e in board["entries"]:
            inf = e["inference"]
            sub = e.get("subgroup_gain_vs_null_ref") or {}
            rows.append([ENTRY_SHORT.get(e["entry_key"], e["entry_key"]), "yes" if e["candidates_include_past_price_inputs"] else "no", e["n_params"], f_num(e["ipw_score"]), f_gain(e["gain_over_reference"]), f_factor(e["gain_over_reference"]), _ci(inf), f_pct(inf.get("conf_gain_above_zero")), "%s of %s" % (inf.get("tb_fold_wins"), inf.get("tb_n_folds")), f_gain(inf.get("smallest_detectable_gain_80pct")), (f_gain(e["gain_m_part_primary_head"]) + " / " + f_gain(e["gain_w_part_primary_head"])) if head == PRIMARY_HEAD else "n/a", (f_gain(sub.get("tw")) + " / " + f_gain(sub.get("us"))) if head == PRIMARY_HEAD else "n/a"])
        L.append(md_table(["Entry", "Past prices among inputs", "Parameters", "Score", "Gain over the reference", "Density factor", "95% interval of the gain", "Confidence gain > 0", "Time blocks won", "Smallest detectable gain", "Gain from m / from w", "Gain in Taiwan / in US"], rows))
        L.append("")
    L.append("Reading aid: \"Gain from m / from w\" splits the gain into the part from where the range lies (`m`) and the part from how wide it is (`w`); \"Gain in Taiwan / in US\" are the gains inside each market's companies (saved without standard errors, so no confidence can be attached to them).")
    L.append("")
    L.append("### 4.1 Which entry the pre-test rule selected on each evaluation set")
    L.append("")
    L.append("The rule fixed before the test: among the entries of a group, those within 0.6745 paired standard errors of the highest score are tied; a tie goes to the lower complexity rank, then to fewer measure families. Primary spread model; the pre-registered primary result is the first row.")
    L.append("")
    tables = [t for t in summary["winner_tables"] if t["table_role"] == "pre_registered_winner_table" and t["head"] == PRIMARY_HEAD]
    tables.sort(key=lambda t: (0 if all(t.get(k) == v for k, v in PRIMARY_SLOT.items()) else 1, str(t["step_id"]), str(t["group"]), str(t["view"])))
    rows = []
    for t in tables:
        rows.append([_set_text(t["eval_label"], t["set_kind"]), t["view"], _group_text(t["group"]), t["n_candidates_compared"], ENTRY_SHORT.get(t["winner_entry_key"], t["winner_entry_key"]), ENTRY_SHORT.get(t["highest_scoring_entry_key"], t["highest_scoring_entry_key"]), "yes" if t["winner_differs_from_highest_scoring"] else "no", t["frame_label"], "the selected entry is a constant predictor" if t.get("winner_is_constant_predictor") else ""])
    L.append(md_table(["Evaluation set", "View", "Group", "Entries compared", "Entry selected by the rule", "Highest-scoring entry", "Rule chose a cheaper tied entry", "Frame label as saved", "Note"], rows))
    L.append("")
    n_fixed = sum(1 for t in tables if t["winner_entry_key"] in STUDENT_FIXED_ENTRIES)
    n_past = sum(1 for t in tables if t.get("winner_uses_past_price_inputs"))
    L.append("Of these %d tables the rule selected an entry with the student's fixed measures in %d and an entry whose candidate inputs include past prices in %d." % (len(tables), n_fixed, n_past))
    L.append("")
    L.append("### 4.2 All cells: the highest-scoring entry and the student's fixed-measure entry")
    L.append("")
    rows = []
    for board in summary["leaderboards"]:
        if board["head"] != PRIMARY_HEAD:
            continue
        fixed = next((e for e in board["entries"] if e["entry_key"] in STUDENT_FIXED_ENTRIES), None)
        best = board["entries"][0]
        cell = _first(summary["cells"], step_id=board["step_id"], eval_label=board["eval_label"], view=board["view"], tw_test_subset=board["tw_test_subset"], group=board["group"], head=board["head"])
        if not fixed or not cell:
            continue
        rows.append([_set_text(board["eval_label"], cell["set_kind"]), cell["model_cutoff"], board["view"], _group_text(board["group"]), "%d (%d + %d)" % (cell["n_companies"], cell["n_tw"], cell["n_us"]), f_num(cell["n_eff_kish"], 1), f_num(cell["null_ref_score"]), ENTRY_SHORT.get(best["entry_key"], best["entry_key"]), f_gain(best["gain_over_reference"]), f_gain(fixed["gain_over_reference"]) + (" (constant predictor)" if fixed.get("constant_predictor") else ""), _ci(fixed["inference"]), f_pct(fixed["inference"].get("conf_gain_above_zero"))])
    L.append(md_table(["Evaluation set", "Models trained to", "View", "Group", "Companies (Taiwan + US)", "Kish n_eff", "Score of `null_ref`", "Highest-scoring entry", "Its gain", "Gain of the student's fixed-measure entry", "95% interval", "Confidence gain > 0"], rows))
    L.append("")
    L.append("(Primary spread model; reference `null_ref`. Each row is one cell; rows must not be compared by raw score: section 3. The sets named `..._rows_of_...` are the rows after 2022-12%s of a set of the first cutoff, scored with the models frozen at 2018-12.)" % _years_note(summary, "2022-12"))
    L.append("")
    return L


def _render_guesses(summary):
    """Section 5 of the report: the student's three guesses, scored. Returns Markdown lines. Pure."""
    ev = summary["student_measure_evidence"]
    L = ["## 5. The student's guesses, scored", ""]
    L.append("### 5.1 Guess: real economic measures and business profitability measures are good predictors of the monthly highest and lowest price")
    L.append("")
    L.append("The family of comparisons that test this guess (the AI's definition, made after the results were known, hence the control for multiple comparisons): %s. Verdicts: %s. Multiplicity: smallest one-sided p for a gain %s; Benjamini-Hochberg at 5%% needs the smallest p at or below %s and Benjamini-Yekutieli at or below %s; comparisons surviving: %d (Benjamini-Hochberg), %d (Benjamini-Yekutieli)." % (_family_text(ev["n_rows"]), "; ".join("%s: %d" % (k, v) for k, v in sorted(ev["verdict_counts"].items())), f_num(ev["multiplicity"].get("smallest_p"), 5), f_num(ev["multiplicity"].get("bh_threshold_of_rank_1"), 5), f_num(ev["multiplicity"].get("by_threshold_of_rank_1"), 6), ev["multiplicity"].get("bh_largest_rank"), ev["multiplicity"].get("by_largest_rank")))
    L.append("")
    L.append("Verdict rules: \"Gain shown\" = one-sided 95% lower bound above zero and survival of Benjamini-Hochberg at 5% in this family; \"Exploratory signal (unadjusted)\" = lower bound above zero without that survival; \"No gain worth collecting\" = one-sided 95% upper bound below the smallest gain worth collecting; \"Cannot tell\" = neither; \"Not a test of the measures\" = the model is a constant predictor.")
    L.append("")
    rows = []
    for r in ev["rows"]:
        inf = r["inference"]
        rows.append([_measures_label(r["entry_key"]), r["train_cutoff_month"], r["view"], _set_text(r["eval_label"], r["set_kind"]), _question(r["head"]), "%d (%d + %d)" % (r["n_companies"], r["n_tw"], r["n_us"]), f_num(r["n_eff_kish"], 1), f_gain(inf["delta"]), f_factor(inf["delta"]), _ci(inf), f_gain(inf.get("upper_one_sided_95")), f_pct(inf["conf_gain_above_zero"]), f_pct(inf["conf_gain_above_delta_min"]), f_gain(inf["smallest_detectable_gain_80pct"]), "%s of %s" % (inf.get("tb_fold_wins"), inf.get("tb_n_folds")), r["verdict"] + ("" if r["frame_label"] == "established" else "; not established for the frame")])
    L.append(md_table(["Measures", "Trained to", "View", "Evaluation set", "Question", "Companies (Taiwan + US)", "Kish n_eff", "Gain", "Density factor", "95% interval", "One-sided 95% upper bound", "Confidence gain > 0", "Confidence gain > smallest worth collecting", "Smallest detectable gain", "Time blocks won", "Verdict"], rows))
    L.append("")
    L.append("The 2018-12 models on the rows after 2022-12%s alone (slices of the sets above, so no new evidence; shown because the student asked how the models trained before COVID do in the latest years):" % _years_note(summary, "2022-12"))
    L.append("")
    rows = []
    for r in summary["student_measure_evidence_on_2023_onward_slices_of_the_2018_models"]:
        inf = r["inference"]
        rows.append([_measures_label(r["entry_key"]), r["view"], _set_text(r["eval_label"], r["set_kind"]), _question(r["head"]), f_gain(inf["delta"]), _ci(inf), f_pct(inf["conf_gain_above_zero"])])
    L.append(md_table(["Measures", "View", "Rows", "Question", "Gain", "95% interval", "Confidence gain > 0"], rows))
    L.append("")
    L.append("### 5.2 Guess: failure months are outliers, 10% of months or fewer")
    L.append("")
    fm_all = summary["months_below_reference"]
    floors = sorted({r["min_companies_for_a_published_monthly_value"] for r in fm_all if r.get("min_companies_for_a_published_monthly_value") is not None})
    left_out_later = [r.get("n_months_without_a_published_value") or 0 for r in fm_all if r["set_kind"] in ("Q3", "Q4")]
    left_out_training_years = [r.get("n_months_without_a_published_value") or 0 for r in fm_all if r["set_kind"] == "Q2"]
    definition = summary["parameters"].get("failure_month_definition_of_the_student")
    L.append("The student's definition of a failure month (the student's words of 2026-12-21): \"%s\" The saved result files hold a monthly score for each model and none for a single measure, so failure months in this definition cannot be counted from them. They give an upper bound. A month in which the model that was given the student's measures together scored above its reference is taken as a month in which the measures were useful (a month above the reference by luck is counted in the same way, which favours the guess); the failure months are therefore among the months in which that model scored below its reference. In a month below the reference a single measure can still have been useful or highly correlated; the saved files do not show whether it was. The last column of the second table says what a row can say about the guess: \"%s\" when the upper end of the 95%% interval of the share of months below the reference is at most 10%%; \"%s\" when the share is at most 10%% and its interval reaches above; \"%s\" when the share is above 10%%, which neither confirms nor refutes the guess. This rule is the AI's. Until 2026-12-21 this report called a month below the reference a \"failure month\"; that reading was the AI's proposal, and the student's definition replaced it." % (definition, GUESS_STATUS_CONFIRMED, GUESS_STATUS_IN_SAMPLE, GUESS_STATUS_UNDECIDED))
    L.append("")
    L.append("How the months are counted: the company weights are renormalised inside each month. The saved files hold a monthly value only for a month with at least %s scored companies, so a month with fewer cannot be counted: that leaves out %s months per row on the sets of later years (Q3, Q4) and %s months per row on the sets of new companies in the training years (Q2); the second table gives the number for each row, with the fewest and the most companies in a counted month. The 95%% interval of the share is a Wilson interval on a number of months reduced for serial dependence (\"effective months\")." % (_range_text(floors), _range_text(left_out_later), _range_text(left_out_training_years)))
    L.append("")
    rows = []
    for r in summary["months_below_reference"]:
        if not (r["step_id"] == PRIMARY_SLOT["step_id"] and r["view"] == "h1" and r["group"] == PRIMARY_SLOT["group"]):
            continue
        rows.append([ENTRY_SHORT.get(r["entry_key"], r["entry_key"]), "`null_ref` (knows last month's range)" if r["head"] == PRIMARY_HEAD else "intercept-only (no prices)", r["n_months"], r["n_months_below_reference"], f_pct(r["share_below_reference"]), "%s to %s" % (f_pct(r["wilson95_low"]), f_pct(r["wilson95_high"]))])
    months_span = _primary_slot_months(summary, PRIMARY_HEAD)
    L.append("Entries on the primary result: %d (%snew companies, Taiwan + US):" % (len({r["entry_key"] for r in summary["months_below_reference"] if r["step_id"] == PRIMARY_SLOT["step_id"] and r["view"] == "h1" and r["group"] == PRIMARY_SLOT["group"]}), ("predictions made from %s to %s, each for the following month; " % months_span) if months_span else ""))
    L.append("")
    L.append(md_table(["Entry", "Reference", "Months counted", "Months below the reference", "Share", "95% interval of the share"], rows))
    L.append("")
    L.append("The fixed-measure entries on every evaluation set:")
    L.append("")
    rows = []
    for r in summary["months_below_reference"]:
        if r["entry_key"] not in STUDENT_FIXED_ENTRIES:
            continue
        rows.append([_measures_label(r["entry_key"]), r["train_cutoff_month"], r["view"], _set_text(r["eval_label"], r["set_kind"]), "`null_ref` (knows last month's range)" if r["head"] == PRIMARY_HEAD else "intercept-only (no prices)", "%s to %s" % (r["first_month"], r["last_month"]), "%s to %s" % (r.get("fewest_companies_in_a_month"), r.get("most_companies_in_a_month")), r.get("n_months_without_a_published_value"), r["n_months"], r["n_months_below_reference"], f_pct(r["share_below_reference"]), "%s to %s" % (f_pct(r["wilson95_low"]), f_pct(r["wilson95_high"])), f_num(r["n_eff_months"], 1), r.get("guess_of_at_most_10pct_failure_months") or "n/a"])
    L.append(md_table(["Measures", "Trained to", "View", "Evaluation set", "Reference", "Counted months, first to last (in the `h1` view: the month the prediction is made in)", "Companies in a counted month (fewest to most)", "Months left out (no published value)", "Months counted", "Months below the reference (upper bound on the failure months)", "Share", "95% interval of the share", "Effective months", "What the row says about the guess of at most 10% failure months"], rows))
    L.append("")
    by_status = {}
    for r in summary["months_below_reference"]:
        if r["entry_key"] in STUDENT_FIXED_ENTRIES:
            by_status[r.get("guess_of_at_most_10pct_failure_months")] = by_status.get(r.get("guess_of_at_most_10pct_failure_months"), 0) + 1
    L.append("Over the %d rows of this table: %s." % (len(rows), "; ".join("%s: %d" % (k, v) for k, v in sorted(by_status.items(), key=lambda kv: str(kv[0]))) or "no row"))
    L.append("")
    inv8 = _first(summary["inventory"], entry_key=FIXED8, view="h1")
    economy = ""
    if inv8 and frozenset(inv8.get("features") or []) == FIXED8_FEATURES:
        economy = "%d of the %d measures of the pooled set have one value per economy and month, so inside one month they differ between economies and not between the companies of one economy; for those measures a correlation across the companies of one economy in one month does not exist. " % (len(FIXED8_FEATURES - FIXED8_COMPANY_LEVEL_FEATURES), len(FIXED8_FEATURES))
    L.append("What would decide the guess: a result for each single measure in each month, for example the monthly score of a model that is given one measure alone, or the correlation of a measure with `m` and `w` across the companies of a month, each compared with what measures without information reach by chance (among %d or %d measures, one can look useful or correlated in a month by chance alone). The saved files hold no such result. %sWhether such an analysis is run on the opened test rows, how \"useful\" and \"highly correlated\" are measured, and which thresholds apply are the student's decisions." % (len(FIXED8_FEATURES), len(FIXED8_FEATURES | FIXED14_EXTRA_FEATURES), economy))
    L.append("")
    L.append("A related number from the training data only (cross-validation on Q1_18, before the test); it is not a second test of the guess. The student's model treats a company-month as abnormal when the share of its measures that lie in the tails reaches a threshold; the tail probability and that share are both chosen by the fit. The share of held-out company-months in which this gate fired, averaged over the folds:")
    L.append("")
    rows = []
    for t in summary["training_side_cross_validation_of_the_fixed_measure_models"]:
        for split in ("cs", "tb"):
            sp = (t.get("splits") or {}).get(split) or {}
            rows.append([_measures_label(t["entry_key"]), t["view"], "by company" if split == "cs" else "by time block", f_pct(sp.get("mean_gate_trigger_rate"))])
    L.append(md_table(["Measures", "View", "Validation split", "Share of held-out company-months with the gate fired"], rows))
    L.append("")
    gate_all = [((t.get("splits") or {}).get(split) or {}).get("mean_gate_trigger_rate") for t in summary["training_side_cross_validation_of_the_fixed_measure_models"] for split in ("cs", "tb")]
    gate_all = [g for g in gate_all if g is not None]
    L.append(("So the fitted models did not treat abnormal measure values as rare. " if gate_all and min(gate_all) >= 0.5 else "") + "Because the thresholds were tuned for the score and not to find outliers, this says how the fit used the gate; it does not say how often the measures failed, and it counts no failure month.")
    L.append("")
    card = summary["pretest_family_prior_scorecard_training_data_only"]
    L.append("### 5.3 Guess: the Yes/No prior over %smeasure families (training data only)" % (("%s " % card.get("total_families")) if card.get("total_families") is not None else ""))
    L.append("")
    L.append("The student marked %s of %s families \"Yes\" (will show a gain) and %s \"No\" before the screening. The family verdicts exist only for the open training quadrant Q1_18; **the locked test scored no single family**, so this guess cannot be checked on test data. \"Right (strict)\" counts a \"Yes\" as right only when the family reached \"Gain shown\" after multiplicity control; \"right (lenient)\" also accepts an unadjusted exploratory signal." % (card.get("student_yes_count"), card.get("total_families"), card.get("student_no_count")))
    L.append("")
    rows = []
    for key, v in sorted((card.get("by_view_and_head") or {}).items()):
        view, head = key.split("|")
        n = v["n_families_with_a_verdict"]
        rows.append([view, _head_text(head), n, "%d (%s)" % (v["right_strict"], f_pct(v["right_strict"] / n if n else None)), "%d of the %s \"Yes\"; %d of the %s \"No\"" % (v["yes_right_strict"], card.get("student_yes_count"), v["no_right_strict"], card.get("student_no_count")), "%d (%s)" % (v["right_lenient"], f_pct(v["right_lenient"] / n if n else None))])
    L.append(md_table(["View", "Spread model", "Families with a verdict", "Right (strict)", "Of which", "Right (lenient)"], rows))
    L.append("")
    return L


def _render_model_checks(summary):
    """Section 6 of the report: the student's model, checked. Returns Markdown lines. Pure."""
    board = _find_board(summary, head=PRIMARY_HEAD, **PRIMARY_SLOT)
    L = ["## 6. The student's model, checked", ""]
    L.append("### 6.1 Assumption: each measure is normally distributed around a stable baseline")
    L.append("")
    cell = _first(summary["cells"], head=PRIMARY_HEAD, **PRIMARY_SLOT)
    us_rows, months = _us_rows_at_most(cell, _first(summary["months_below_reference"], entry_key=FIXED8, step_id=PRIMARY_SLOT["step_id"], view="h1", head=PRIMARY_HEAD))
    L.append("The saved audit covers the economy-level measures, which were standardized with their own mean and standard deviation of the baseline window (2004-01 up to the training cutoff, inside each home economy). The table gives the share of the rows (company-months) of an evaluation set whose standardized value lies more than 3 baseline standard deviations from the baseline mean, counted without weights among the rows that have a value of the measure (their number is in the last column); one month ahead, primary Taiwan subset; only measures with more than 1% are listed. Independent draws from a normal distribution with exactly that mean and standard deviation would give about 0.27%.")
    L.append("")
    L.append("How to read a share (the AI's reading): each of these measures has one value per home economy and month (the annual measures of the IMF one per home economy and year), which all companies of that economy share, so the rows are not independent observations. A share says in how large a part of the company-months a series lay outside its baseline range, and a large share can rest on few distinct values. The audit shows how far a series moved from its baseline after the baseline window; it is not a significance test. The student assumes the normal distribution for periods of economic and business stability, and the model's gate is meant for the values outside it; the audit does not say which months were stable." + ((" The rows of the %d fixed measures mix the companies listed in Taiwan and in the US, and most of them belong to companies listed in Taiwan: on the primary result at most %d of the %d rows can belong to the %d US-listed companies (one row per company and month, %d months). The rows of the %d fixed measures belong to US-listed companies only." % (len(FIXED8_FEATURES), us_rows, cell["n_rows"], cell["n_us"], months, len(FIXED8_FEATURES | FIXED14_EXTRA_FEATURES))) if _mostly_taiwan_rows(cell, us_rows) else ""))
    L.append("")
    rows = []
    for r in summary["inputs_far_outside_their_baseline"]:
        if r["view"] != "h1" or r["share_of_rows_beyond_3_sd"] is None or r["share_of_rows_beyond_3_sd"] <= 0.01:
            continue
        rows.append([_measures_label(r["entry_key"]), r["train_cutoff_month"], r["eval_label"], "`%s`" % r["feature"], f_pct(r["share_of_rows_beyond_3_sd"]), f_num(r["p99_abs_z"], 2), r["n_obs"]])
    L.append(md_table(["Measures", "Baseline up to", "Evaluation set", "Measure", "Share of rows beyond 3 baseline SD", "99th percentile of the absolute standardized value", "Rows (with a value of the measure)"], rows))
    L.append("")
    L.append("### 6.2 The two-layer network with other inputs, and the student's measures against measures chosen by a selector")
    L.append("")
    if board:
        by_entry = {e["entry_key"]: e for e in board["entries"]}
        a = by_entry.get(FIXED8)
        b = by_entry.get(NETWORK_WITH_PAST_PRICES)
        c = by_entry.get("cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128")
        if a and b and c:
            w_part, m_part = b.get("gain_w_part_primary_head"), b.get("gain_m_part_primary_head")
            parts = ("The gain of that last entry lies in the width of the range (`w`: %s) and not in where the range lies (`m`: %s)." if (w_part is not None and m_part is not None and w_part > 0.0 >= m_part) else "The two parts of that last entry's gain are: width of the range (`w`) %s, place of the range (`m`) %s.") % (f_gain(w_part), f_gain(m_part))
            L.append("On the primary result the same two-layer network scores %s with the student's 8 fixed measures (gain %s), %s with automatically selected non-price measures (gain %s) and %s when the selector may also pick past-price inputs (gain %s; confidence gain > 0: %s). %s These three share one cell, so the scores are directly comparable." % (f_num(a["ipw_score"]), f_gain(a["gain_over_reference"]), f_num(c["ipw_score"]), f_gain(c["gain_over_reference"]), f_num(b["ipw_score"]), f_gain(b["gain_over_reference"]), f_pct(b["inference"].get("conf_gain_above_zero")), parts))
            L.append("")
    L.append("Entries that use no past prices, compared with each other on identical rows (saved secondary tables, primary spread model, sets after the cutoffs; a negative difference means the candidate scores lower than the highest-scoring entry of the table; the companion spread model is in the JSON summary):")
    L.append("")
    rows = []
    for t in summary["winner_tables"]:
        if t["candidate_set"] != "no_past_price_candidates" or t["set_kind"] == "Q2" or t["head"] != PRIMARY_HEAD:
            continue
        for cmp_row in t["candidate_minus_highest_scoring"]:
            inf = cmp_row["inference"]
            note = []
            if t.get("highest_scoring_is_constant_predictor"):
                note.append("the highest-scoring entry is a constant predictor")
            if cmp_row.get("candidate_is_constant_predictor"):
                note.append("the candidate is a constant predictor")
            rows.append([_set_text(t["eval_label"], t["set_kind"]), t["view"], _group_text(t["group"]), ENTRY_SHORT.get(t["highest_scoring_entry_key"], t["highest_scoring_entry_key"]), ENTRY_SHORT.get(cmp_row["candidate_entry_key"], cmp_row["candidate_entry_key"]), f_gain(inf["delta"]), _ci(inf), f_pct(_lower_conf(inf)), "%s of %s" % (cmp_row.get("tb_fold_wins"), cmp_row.get("tb_n_folds")), "; ".join(note)])
    L.append(md_table(["Evaluation set", "View", "Group", "Highest-scoring entry without past prices", "Candidate", "Candidate minus highest", "95% interval", "Confidence candidate is lower", "Time blocks won by the candidate", "Note"], rows))
    L.append("")
    tabs = [t for t in summary["winner_tables"] if t["candidate_set"] == "no_past_price_candidates" and t["set_kind"] != "Q2" and t["head"] == PRIMARY_HEAD]
    n_fixed_top = sum(1 for t in tabs if t["highest_scoring_entry_key"] in STUDENT_FIXED_ENTRIES)
    n_fixed_top_not_constant = sum(1 for t in tabs if t["highest_scoring_entry_key"] in STUDENT_FIXED_ENTRIES and not t.get("highest_scoring_is_constant_predictor"))
    L.append("In %d of these %d tables an entry with the student's fixed measures is the highest-scoring entry without past prices; in %d of them that entry is not a constant predictor." % (n_fixed_top, len(tabs), n_fixed_top_not_constant))
    L.append("")
    L.append("### 6.3 Are the stated probabilities calibrated?")
    L.append("")
    cell_63 = _first(summary["cells"], head=PRIMARY_HEAD, **PRIMARY_SLOT)
    L.append("Calibration, point errors and direction skill on the primary result, under the primary spread model. \"Inside 95%% interval\": the share of company-months, counted without weights, in which the observed value lay inside the central 95%% interval of the model's own predictive distribution (for `w` among the company-months with a positive `w`); calibrated is 95%%, lower means overconfident, higher underconfident.%s Mean absolute errors: the absolute difference between the observed value and the predicted centre (for `w` the predicted median), in log points x 100, averaged inside each company and then over the companies with the weights of the score. Direction skill: the area under the ROC curve of the model's probability that `m` is above zero, over company-months without weights." % ((" The columns by market are given because the US companies carry %s of the weight in the score, while a count without weights is dominated by the more numerous Taiwan companies (%d of %d)." % (f_pct(cell_63["us_weight_share"]), cell_63["n_tw"], cell_63["n_companies"])) if cell_63 and cell_63.get("us_weight_share") is not None and (cell_63.get("n_tw") or 0) > (cell_63.get("n_us") or 0) else ""))
    L.append("")
    if board:
        rows = []
        for e in board["entries"]:
            rows.append([ENTRY_SHORT.get(e["entry_key"], e["entry_key"]), f_pct(e["coverage_m95"]), f_pct(e["coverage_w95"]), f_pct(e["coverage_m95_tw"]) + " / " + f_pct(e["coverage_m95_us"]), f_pct(e["coverage_w95_tw"]) + " / " + f_pct(e["coverage_w95_us"]), f_num(e["m_mae_pp"], 2), f_num(e["w_mae_pp"], 2), f_num(e["direction_auc"], 3)])
        L.append(md_table(["Entry", "m inside 95% interval", "w inside 95% interval", "m: Taiwan / US", "w: Taiwan / US", "Mean absolute error of m (pp)", "Mean absolute error of w (pp)", "Direction skill (AUC; 0.5 = none)"], rows))
        L.append("")
    L.append("### 6.4 Fitting again on data up to 2022-12")
    L.append("")
    L.append("Paired difference \"model fitted to 2022-12 minus model frozen at 2018-12\" on identical rows after 2022-12%s, one month ahead, primary Taiwan subset:" % _years_note(summary, "2022-12"))
    L.append("")
    rows = []
    for r in summary["variant_2022_minus_2018_on_identical_rows"]:
        if r["view"] != "h1":
            continue
        inf = r["inference"]
        note = []
        if r["constant_2022_variant"]:
            note.append("the 2022 model is a constant predictor")
        if r["constant_2018_model"]:
            note.append("the 2018 model is a constant predictor")
        rows.append([ENTRY_SHORT.get(r["entry_key"], r["entry_key"]), r["eval_label"], _head_text(r["head"]), f_gain(inf["delta"]), _ci(inf), f_pct(inf["conf_gain_above_zero"]), "%s of %s" % (r["tb_fold_wins"], r["tb_n_folds"]), "; ".join(note)])
    L.append(md_table(["Entry", "Evaluation set", "Spread model", "2022 model minus 2018 model", "95% interval", "Confidence the 2022 model is better", "Time blocks won", "Note"], rows))
    L.append("")
    return L


def _render_two_story(summary):
    """Section 7 of the report: the course's two-story comparison. Returns Markdown lines. Pure."""
    L = ["## 7. The course's two-story comparison for the fixed measures", ""]
    L.append("Story \"no gain\": the true gain over the intercept-only reference is 0. Story \"gain as in training\": the true gain is what cross-validation on the training data showed. Gap = score of \"gain as in training\" minus score of \"no gain\" at the observed test gain, in log10 units (+1: ten times as likely under \"gain as in training\"). \"Smallest possible gap\" is the most the test could have favoured \"no gain\" whatever it had found: when it is close to 0, the test could not tell the stories apart. The training split is the one that matches the test set: by company for new companies in the training years, by time block for later years.")
    L.append("")
    intro = {COMPANION_HEAD: "**Constant spread: these rows isolate the measures** (the model and the reference use no price information).", PRIMARY_HEAD: "**Primary spread model, for completeness: not a test of the measures alone.** Here the gain over the intercept-only reference mixes what the measures add with what last month's price range adds to the spread, in training and on the test set alike; a large gap in this table says that the whole package repeated its training gain, not that the measures did."}
    for head in (COMPANION_HEAD, PRIMARY_HEAD):
        L.append(intro[head])
        L.append("")
        rows = []
        for r in summary["two_story_comparison"]:
            if r["head"] != head:
                continue
            rows.append([_measures_label(r["entry_key"]), r["view"], r["eval_label"], "by company" if r["training_split"] == "cs" else "by time block", "%s (SE %s)" % (f_gain(r["gain_training"]), f_num(r["se_training"])), "%s (SE %s)" % (f_gain(r["gain_test"]), f_num(r["se_test"])), f_gain(r["gap"], 3), f_num(r["likelihood_ratio"], 2), f_pct(r["prob_gain_as_in_training_if_equally_likely_before"]), f_gain(r["smallest_possible_gap"], 3), "the frozen model is a constant predictor: not a test of the measures" if r.get("constant_predictor") else ""])
        L.append(md_table(["Measures", "View", "Test set", "Training split", "Gain in training", "Gain on the test set", "Gap", "Likelihood ratio (10^gap)", "Probability of \"gain as in training\" if both start equal", "Smallest possible gap", "Note"], rows))
        L.append("")
    L.append("Caution for both tables: cross-validation fits a fresh model per fold, while the test scores one frozen model, so a gain in training is a gain of the fitting procedure and not of the frozen model. The standard errors are taken as normal here, as in the course's method; with so few effective companies the gaps are rough.")
    L.append("")
    return L


def _render_limits(summary):
    """Section 8 of the report: what limits the confidence beyond sampling error. Returns Markdown lines. Pure."""
    L = ["## 8. What limits the confidence beyond sampling error", ""]
    lim = []
    new_cells, below, bar = _cells_of_new_companies(summary)
    blocks = _time_blocks(summary)
    blocks_text = " or ".join(str(b) for b in blocks)
    if new_cells:
        tail = "every result on new companies is \"not established for the frame\"" if len(below) == len(new_cells) else "%d of these cells lie below it, and their results are \"not established for the frame\"" % len(below)
        lim.append("**Effective number of companies.** In the %d cells of new companies (primary Taiwan subset) the Kish effective company count %s; the bar fixed before the test is %d: %s." % (len(new_cells), ("runs from %s" if f_num(min(c["n_eff_kish"] for c in new_cells), 1) != f_num(max(c["n_eff_kish"] for c in new_cells), 1) else "is %s") % _range_text([c["n_eff_kish"] for c in new_cells], lambda v: f_num(v, 1)), int(bar), tail))
    pooled = [c for c in new_cells if str(c["group"]).startswith("A") and c["us_weight_share"] is not None]
    if pooled:
        heavier = all(c["n_us"] > 0 and c["n_tw"] > 0 and c["us_weight_share"] / c["n_us"] > (1.0 - c["us_weight_share"]) / c["n_tw"] for c in pooled)
        numbers = "In the Taiwan + US cells of new companies the US companies (%s of them, beside %s Taiwan companies) carry %s of the weight%s." % (_range_text([c["n_us"] for c in pooled]), _range_text([c["n_tw"] for c in pooled]), _range_text([c["us_weight_share"] for c in pooled], f_pct), ", because each of them stands for more undrawn companies than a Taiwan company does (a company's weight is one over its probability of being drawn)" if heavier else "")
        if min(c["us_weight_share"] for c in pooled) > 0.5:
            lim.append("**The pooled result is mostly a US result.** %s%s" % (numbers, " A pooled gain is therefore decided mostly by the US companies, although they are the smaller part of the companies of these cells." if all(c["n_us"] < c["n_tw"] for c in pooled) else ""))
        else:
            lim.append("**Weight of the US companies in the pooled result.** %s" % numbers)
    years = [y for y in (_counted_years_text(summary, "2018-12"), _counted_years_text(summary, "2022-12")) if y]
    lim.append("**One stretch of history.** The later-years sets cover one sequence of months%s, cut into %s; shocks common to all companies of a month are only partly covered by %s." % ((" (%s)" % " or ".join(years)) if years else "", ("%s time blocks" % blocks_text) if blocks else "time blocks", ("%s blocks" % blocks_text) if blocks else "these blocks"))
    lim.append("**The reference under the primary spread model already knows last month's price range.** A gain over `null_ref` is a gain on top of that knowledge; the constant-spread rows answer the question without any price information.")
    lim.append("**New companies in the training years (Q2) share their months with the training data.** A measure that has one value per economy and month can then act as a label of the month; a gain on Q2 is weaker evidence for prediction than a gain on later years.")
    board = _find_board(summary, head=PRIMARY_HEAD, **PRIMARY_SLOT)
    f8 = _first((board or {}).get("entries"), entry_key=FIXED8)
    if f8 and f8.get("residual_dependence_pearson_of_abs_standardized_m_error_and_standardized_ln_w_error") is not None:
        lim.append("**The joint density treats `m` and `w` as independent given the inputs.** On the primary result the saved diagnostic of the network with the 8 fixed measures gives a Pearson correlation of %s between the size of the standardized error in `m` and the standardized error in ln `w` (%s rows with a positive `w`, unweighted; each error is divided by the spread that the primary spread model states for it); under independence it would be near zero. Every entry and both references are scored under the same assumption; how much it moves a paired gain was not measured." % (f_num(f8["residual_dependence_pearson_of_abs_standardized_m_error_and_standardized_ln_w_error"], 2), f8.get("residual_dependence_n_rows")))
    else:
        lim.append("**The joint density treats `m` and `w` as independent given the inputs.** Every entry and both references are scored under the same assumption; how much it moves a paired gain was not measured.")
    lim.append("**The confidences assume that the paired differences of companies are independent and roughly normal.** Under exactly that assumption, with one weight per company of a market and one variance, the intervals of this report hold the true gain with the probabilities of section 9.1, close to the stated 95%. Real company differences have heavier tails and unequal variances, and companies share shocks of the whole market, which the time-block standard error covers with " + ((("only %s blocks" if max(blocks) <= 10 else "%s blocks") % blocks_text) if blocks else "its blocks") + "; how far that moves the true probabilities was not measured.")
    lim.append("**This analysis was designed after the results were known.** Its family of comparisons, its Student-t references and its rule for what the months below the reference say about the failure-month guess are the AI's choices of 2026-12-20 and 2026-12-21; the definition of a failure month is the student's (2026-12-21); the pre-registered primary result is the winner table of step S2 alone.")
    for item in lim:
        L.append("- " + item)
    L.append("")
    return L


def _render_checks(summary):
    """Section 9 of the report: consistency checks on the saved result files. Returns Markdown lines. Pure."""
    L = ["## 9. Consistency checks on the saved result files", ""]
    L.append("At the student's order the saved scoring is taken as correct unless evidence shows otherwise. These checks can expose an inconsistency in the saved files. They cannot show that the scoring program was right, and they score nothing again.")
    L.append("")
    rows = []
    for name, c in summary["consistency_checks"].items():
        detail = "; ".join("%s: %s" % (k, ("%.3g" % v) if isinstance(v, float) else v) for k, v in c.items() if k not in ("passes", "times", "library_versions"))
        rows.append([name.replace("_", " "), "passes" if c.get("passes") else "**does not pass**", detail])
    L.append(md_table(["Check", "Result", "Detail"], rows))
    L.append("")
    interp = summary["consistency_checks"]["interpreter_of_the_live_run_as_recorded_in_the_roster_lock"]
    libs = ", ".join("%s %s" % (k, v) for k, v in sorted((interp.get("library_versions") or {}).items())) or "library versions not recorded"
    others_failing = [name for name, c in summary["consistency_checks"].items() if not c.get("passes") and name != "interpreter_of_the_live_run_as_recorded_in_the_roster_lock"]
    if interp.get("passes"):
        L.append("The roster lock records that the live run used Python %s with %s. That meets the project's rule, which asks for Python 3.14.X." % (interp.get("python_version"), libs))
    elif interp.get("python_version"):
        L.append("The roster lock records that the live run used Python %s with %s. The project's rule asks for Python 3.14.X. %s whether the scores reproduce under Python 3.14 was not tested." % (interp.get("python_version"), libs, "The other checks of this section pass, and none of them could show a difference that the interpreter caused;" if not others_failing else "Whether the interpreter changed a number cannot be said from the saved files;"))
    else:
        L.append("The roster lock records no Python version for the live run (%s). The project's rule asks for Python 3.14.X; whether the run met it cannot be said from the saved files." % libs)
    L.append("")
    both_constant = [abs(c["inference"]["delta"]) for t in summary["winner_tables"] if t.get("highest_scoring_is_constant_predictor") for c in t["candidate_minus_highest_scoring"] if c.get("candidate_is_constant_predictor")]
    if both_constant:
        L.append("Constant predictors on the evaluation rows: the lock records the spread of the predictions on the training rows only. Indirect evidence from the saved results: where two constant predictors were scored on identical rows (%d saved comparisons), their scores differ by at most %.1e log10 units per company-month, as expected when both predict a constant there too. The model files were not opened." % (len(both_constant), max(both_constant)))
        L.append("")
    L.append("Not verified by this program: the scoring code itself, the fitting of the models, and the alignment of prices and measures.")
    L.append("")
    L.append("### 9.1 How well the uncertainty statements hold their stated 95%")
    L.append("")
    L.append("The saved results state a 95% interval as the gain plus or minus 1.96 times the larger of the two standard errors (normal reference). Two properties of that method were worked out. Both numbers below are computed for differences that are independent and normally distributed with one variance (differences of companies, or of time blocks); they are calculations, not simulations, and real data need not follow those assumptions.")
    L.append("")
    L.append("**1. The saved company standard error is expected to be too small where a few companies carry much of the weight.** Its square is `n / (n - 1) x sum of (weight share)^2 x (company difference - weighted mean)^2`. A company with a large weight share pulls the weighted mean towards its own value, so its squared distance from that mean comes out too small. With one weight per Taiwan company and one per US company (the US share of the weight is solved from the saved scores), the expected ratio of the saved squared standard error to the true variance is the column \"Expected ratio\"; this report multiplies the saved company standard error by 1 / sqrt(ratio), the column \"Factor applied\". The last three columns give the probability that a nominal 95% interval built from the company standard error holds the true gain.")
    L.append("")
    shapes = {}
    for c in summary["cells"]:
        cov = c.get("coverage_of_nominal_95pct_interval")
        if not cov or c["tw_test_subset"] not in PRIMARY_SUBSETS:
            continue
        key = (c["n_tw"], c["n_us"], None if c.get("us_weight_share") is None else round(c["us_weight_share"], 9), round(c["df_company"], 9))
        shapes.setdefault(key, {"cell": c, "labels": []})
        if c["eval_label"] not in shapes[key]["labels"]:
            shapes[key]["labels"].append(c["eval_label"])
    pooled_shapes = [v for k, v in sorted(shapes.items(), key=lambda kv: (-kv[0][0], kv[0][1])) if v["cell"].get("company_se_expected_variance_ratio") is not None]
    single_shapes = [v for k, v in sorted(shapes.items(), key=lambda kv: kv[0][1]) if v["cell"].get("company_se_expected_variance_ratio") is None]
    rows = []
    for v in pooled_shapes:
        c = v["cell"]
        cov = c["coverage_of_nominal_95pct_interval"]
        rows.append([", ".join(v["labels"]), "%d + %d" % (c["n_tw"], c["n_us"]), f_pct(c["us_weight_share"]), f_num(c["company_se_expected_variance_ratio"], 3), f_num(c["company_se_correction_factor"], 3), f_num(c["df_company"], 1), f_pct(cov["saved_method_normal_reference_on_the_saved_se"]), f_pct(cov["student_t_with_df_company_on_the_saved_se"]), f_pct(cov["this_module_student_t_with_df_company_on_the_corrected_se"])])
    if rows:
        L.append(md_table(["Evaluation sets with these companies (Taiwan + US cells)", "Companies (Taiwan + US)", "US share of the weight", "Expected ratio", "Factor applied", "Degrees of freedom used", "Saved method (normal reference, saved standard error)", "Student-t, saved standard error", "This report (Student-t, corrected standard error)"], rows))
        L.append("")
    if single_shapes:
        saved_cov = [v["cell"]["coverage_of_nominal_95pct_interval"]["saved_method_normal_reference_on_the_saved_se"] for v in single_shapes]
        here_cov = [v["cell"]["coverage_of_nominal_95pct_interval"]["this_module_student_t_with_df_company_on_the_corrected_se"] for v in single_shapes]
        L.append("In the other cells (%s; %s companies) the weights of the single companies are not saved, so no factor is applied; with equal weights the saved method's interval holds the true gain with probability %s and this report's with %s." % (", ".join(sorted({_group_text(v["cell"]["group"]) for v in single_shapes})), _range_text([v["cell"]["n_companies"] for v in single_shapes]), _range_text(saved_cov, f_pct), _range_text(here_cov, f_pct)))
        L.append("")
    cal = summary.get("calibration_of_the_time_block_interval") or []
    ev_rows = summary["student_measure_evidence"]["rows"]
    tb_larger = sum(1 for r in ev_rows if r["inference"].get("se_time_block") is not None and r["inference"].get("se_company_as_saved") is not None and r["inference"]["se_time_block"] > r["inference"]["se_company_as_saved"])
    if cal:
        L.append("**2. Few time blocks.** Where the time-block standard error is the larger of the two, the saved interval rests on %s. A normal-reference 95%% interval then holds the true gain with probability %s when the block differences are independent and normal; the Student-t interval used in this report holds it with 95%%. Of the %d comparisons of section 5.1 the time-block standard error is the larger of the two saved standard errors in %d." % ("; ".join("%d blocks" % c["n_time_blocks"] for c in cal), "; ".join(f_pct(c["coverage_of_nominal_95pct_interval_saved_method_normal_reference"]) for c in cal), len(ev_rows), tb_larger))
        L.append("")
    L.append("Where a probability in this subsection is below 95%, the saved interval is too narrow and the saved confidence too sure; this is evidence about the stated uncertainty, not about the scores. The formulas behind this subsection, the degrees of freedom, the smallest detectable gain, the two-story comparison and the interval of the share of months below the reference were derived a second time from the problem statements alone by a separate AI helper that did not see this program (`blind-checker`, Claude Fable 5.2 at effort max, 2026-12-20); the values it reported are held as reference numbers in this program's unit tests and are compared there with this program's functions wherever it has a function for the same quantity. For the effective number of months the helper also derived an exact small-sample form, for which this program has no function: it uses the large-sample form `n (1 - r) / (1 + r)`, only for a positive autocorrelation `r`, where that form is the smaller of the two and so gives the wider interval.")
    L.append("")
    return L


GRU_ENTRY = "ai_seq::pooled_all_causal_shared::fs_causal_residual_gru"
FIXED8_FEATURES = frozenset({"imf_real_gdp_growth", "home_m2_12m_pct", "home_cb_balance_sheet_12m_pct", "imf_gov_revenue_gdp", "imf_gov_balance_gdp", "imf_gov_debt_gdp", "imf_current_account_gdp", "share_issuance_12m"})
FIXED8_COMPANY_LEVEL_FEATURES = frozenset({"share_issuance_12m"})
FIXED8_PHRASE = "7 of the economy: real GDP growth; the growth of the money supply and of the central bank's balance sheet; and 4 ratios to GDP: government revenue, government balance, government debt and the current-account balance; 1 of the company: the growth of its number of shares"
FIXED14_EXTRA_FEATURES = frozenset({"us_rdpi_12m_pct", "operating_margin", "gross_profitability", "debt_to_assets", "net_debt_to_assets", "cash_to_assets"})
FIXED14_EXTRA_PHRASE = "operating margin, gross profitability, and debt, net debt and cash relative to assets"
PAST_PRICE_SELECTION_FEATURES = frozenset({"lag1_w_gap", "wg_svar", "epu_global_index"})
PAST_PRICE_SELECTION_PHRASE = "the company's own price range of the previous month, the variance of daily returns of the US stock market, and a global index of economic policy uncertainty"
WRITEUP_PLACES = (("the_test", "one paragraph to add at the end of the section \"The test\""), ("results", "the section \"Results\""), ("how_sure", "the section \"How sure are you?\""))


def _thousands(n):
    """Text of a whole number with commas between groups of three digits. Pure."""
    return "{:,}".format(int(n))


def _times(x):
    """Text of the density factor 10**gain with three decimals, for running text ("0.903"). Pure."""
    return "%.3f" % (10.0 ** x)


def build_writeup_text(summary):
    """The text that the AI offers for three places of the student's write-up (`Write-up Text.md`): one paragraph to add to "The test", and the sections "Results" and "How sure are you?". Returns {"the_test": [...], "results": [...], "how_sure": [...]}, each a list of Markdown paragraphs. Every number is formatted from the summary, and a sentence is written only when the numbers it needs are there and say what the sentence says (for example the caption's statement that an interval excludes zero); with the primary result missing from the summary, all three lists are empty. The text speaks in the first person because it stands in the student's own document; which of it stays and what the results mean are the student's decisions; a "failure month" has the student's definition (`STUDENT_DEFINITION_OF_A_FAILURE_MONTH`), and the months below the reference are presented as an upper bound on the failure months. "Setting 1" and "setting 2" are the two spread models (primary head against `null_ref`; companion head against the intercept-only reference). Pure."""
    out = {"the_test": [], "results": [], "how_sure": []}
    cell = _first(summary["cells"], head=PRIMARY_HEAD, **PRIMARY_SLOT)
    cell2 = _first(summary["cells"], head=COMPANION_HEAD, **PRIMARY_SLOT)
    board = {head: _find_board(summary, head=head, **PRIMARY_SLOT) for head in HEADS}
    f8 = {head: _first((board[head] or {}).get("entries"), entry_key=FIXED8) for head in HEADS}
    fail = {head: _first(summary["months_below_reference"], entry_key=FIXED8, step_id=PRIMARY_SLOT["step_id"], view="h1", head=head) for head in HEADS}
    if not (cell and cell2 and all(f8.values()) and all(fail.values())):
        return out
    a, b = f8[PRIMARY_HEAD], f8[COMPANION_HEAD]
    ia, ib = a["inference"], b["inference"]
    fa, fb = fail[PRIMARY_HEAD], fail[COMPANION_HEAD]
    n_min = int(summary["parameters"]["n_eff_min_for_frame"])
    about_n = int(round(cell["n_eff_kish"]))

    # --- "The test": size of the locked test set and when it was opened ---
    times = ((summary["consistency_checks"].get("ledger_roster_lock_precedes_every_opening_and_openings_are_in_order") or {}).get("times")) or {}
    lock_time = times.get("STAGE6_ROSTER_LOCKED_V1")
    openings = sorted(v for k, v in times.items() if k != "STAGE6_ROSTER_LOCKED_V1")
    primary_open = times.get("LOCKED_TEST_OPENED_Q4_18")
    rl = summary.get("roster_lock") or {}
    sentences = ["The locked test set is the group of companies that the stratified random split had put on the test side, so that no model would be fitted on them."]
    stamps = [t for t in [lock_time, primary_open] + openings if t]
    if lock_time and primary_open and openings and all(len(t.split(" ")) == 3 for t in stamps) and len({t.split(" ")[0] for t in stamps}) == 1 and len({t.split(" ")[2] for t in stamps}) == 1 and all(re.fullmatch(r"\d{2}:\d{2}:\d{2}", t.split(" ")[1]) for t in stamps):
        day, _, zone = lock_time.split(" ")
        clock = lambda t: t.split(" ")[1]
        n_models, n_files = rl.get("n_model_fingerprints") or 0, rl.get("n_files_in_the_code_manifest") or 0
        frozen = []
        if n_models:
            frozen.append(("The %d models trained on data up to %s" % (n_models, rl["train_cutoff_month"])) if rl.get("train_cutoff_month") else "The %d models of the roster" % n_models)
        if n_files:
            frozen.append("the pipeline's %d program and parameter files" % n_files)
        subject = " and ".join(frozen) if frozen else "The roster"
        sentences.append("%s %s frozen on %s by recording their hashes in a lock file (the opening ledger records the lock at %s, time zone %s)." % (subject[0].upper() + subject[1:], "were" if frozen else "was", day, clock(lock_time), zone))
        if clock(lock_time) < clock(openings[0]):
            sentences.append("The locked data were opened after that,%s between %s and %s of the same day; the set of the primary result was opened at %s." % (" step by step," if clock(openings[0]) < clock(openings[-1]) else "", clock(openings[0]), clock(openings[-1]), clock(primary_open)))
        else:
            sentences.append("By the stamps of the opening ledger the locked data were opened between %s and %s of the same day, which is not after the lock; the set of the primary result was opened at %s." % (clock(openings[0]), clock(openings[-1]), clock(primary_open)))
    months_text, range_note = _months_of_the_cell_text(fa)
    sentences.append("The comparison fixed before the test as the primary result is: companies of the test side; %s; models frozen on data up to %s; companies listed in Taiwan and in the US together. It holds %s companies (%d Taiwan, %d US), %s company-months and %s; a company of the test side is counted when it has at least one scored company-month in these months." % (("predictions made from %s to %s%s, each for the following month" % (fa["first_month"], fa["last_month"], range_note)) if fa.get("first_month") and fa.get("last_month") else "each prediction made for the following month", cell["model_cutoff"], _thousands(cell["n_companies"]), cell["n_tw"], cell["n_us"], _thousands(cell["n_rows"]), months_text))
    if cell.get("us_weight_share") is not None and 0.0 < cell["us_weight_share"] < 1.0:
        sentences.append("Each company is weighted by one over its probability of being drawn; the %d US companies carry %s of the weight, and the sample counts for about %d equally weighted companies (Kish effective number %s)." % (cell["n_us"], f_pct(cell["us_weight_share"]), about_n, f_num(cell["n_eff_kish"], 2)))
    if cell["frame_label"] != "established":
        sentences.append("The Kish effective number of companies (%s) is below the minimum of %d that was fixed before the test for statements about the whole population of listed companies that the sample was drawn from, so every result below describes this sample and carries the label \"%s\"." % (f_num(cell["n_eff_kish"], 2), n_min, cell["frame_label"]))
    out["the_test"].append(" ".join(sentences))

    # --- "Results" ---
    out["results"].append("The AI (Claude Fable 5.2 and Claude Opus 5.5 in Claude Code) wrote and ran a program that computed the numbers of this section and of the next one and drew the two figures, all from the result files that the scoring run saved; the AI also drafted the text of both sections and of the last paragraph of \"The test\". That program did not repeat the scoring. A score is the mean log10 probability density that a model gave to the observed pair $(m, w)$ of a company-month, averaged first inside each company and then over the companies with their weights; higher is better. A gain is a model's score minus a reference's score on the same rows: a gain of +0.05 means that the model's probability density per company-month is %.2f times the reference's, as a weighted geometric mean over the company-months." % (10.0 ** 0.05))
    inv8 = _first(summary["inventory"], entry_key=FIXED8, view="h1", train_cutoff_month=cell["model_cutoff"])
    phrase8 = " (%s)" % FIXED8_PHRASE if inv8 and frozenset(inv8.get("features") or []) == FIXED8_FEATURES else ""
    no_prices = "neither prediction uses any price information, and the spread of the predicted distribution is one constant" if a.get("candidates_include_past_price_inputs") is False else "the spread of the predicted distribution is one constant, for my network and for the reference alike"
    sentences = ["On the primary result I compare my network with a reference that uses none of my measures and predicts the same centre for every company-month, in two settings. Setting 1, the primary one: for my network and for the reference alike, the spread of the predicted distribution may depend on the company's price range of the previous month and on the company's size. My network with my 8 fixed measures%s scored %s and the reference %s: a difference of %s (as a geometric mean, %s times the reference's probability density; 95%% interval %s)." % (phrase8, f_num(a["ipw_score"]), f_num(cell["null_ref_score"]), f_gain(a["gain_over_reference"]), _times(a["gain_over_reference"]), _ci(ia)), "Setting 2: %s. My network scored %s and the reference, which is then one constant prediction, %s: a difference of %s (as a geometric mean, %s times the reference's probability density; 95%% interval %s)." % (no_prices, f_num(b["ipw_score"]), f_num(cell2["intercept_only_null_score"]), f_gain(b["gain_over_reference"]), _times(b["gain_over_reference"]), _ci(ib))]
    gru = _first(board[PRIMARY_HEAD]["entries"], entry_key=GRU_ENTRY)
    net = _first(board[PRIMARY_HEAD]["entries"], entry_key=NETWORK_WITH_PAST_PRICES)
    inv_net = _first(summary["inventory"], entry_key=NETWORK_WITH_PAST_PRICES, view="h1", train_cutoff_month=cell["model_cutoff"])
    net_features = frozenset((inv_net or {}).get("features") or [])
    if gru and net and "lag1_w_gap" in net_features and gru.get("gain_over_reference") is not None and net.get("gain_over_reference") is not None:
        chosen = " (%s)" % PAST_PRICE_SELECTION_PHRASE if net_features == PAST_PRICE_SELECTION_FEATURES else ", the company's price range of the previous month among them,"
        w_part, m_part = net.get("gain_w_part_primary_head"), net.get("gain_m_part_primary_head")
        parts = ("the gain of the latter came from the width of the range ($w$: %s) and not from where the range lies ($m$: %s)" if (w_part is not None and m_part is not None and w_part > 0.0 >= m_part) else "the two parts of the latter's difference are: width of the range ($w$) %s, place of the range ($m$) %s") % (f_gain(w_part), f_gain(m_part))
        sentences.append("%s the AI's recurrent model %s (95%% interval %s), and my own network with the %d inputs that a selection program chose%s %s (95%% interval %s); %s." % ("Models that were allowed past prices as inputs gained in setting 1 on the same rows:" if gru["gain_over_reference"] > 0.0 and net["gain_over_reference"] > 0.0 else "Models that were allowed past prices as inputs, in setting 1 on the same rows:", f_gain(gru["gain_over_reference"]), _ci(gru["inference"]), len(net_features), chosen, f_gain(net["gain_over_reference"]), _ci(net["inference"]), parts))
    wt_all = _first(summary["winner_tables"], head=COMPANION_HEAD, candidate_set="all_entries_of_group", **PRIMARY_SLOT)
    vs_gru = _first((wt_all or {}).get("candidate_minus_highest_scoring"), candidate_entry_key=FIXED8) if wt_all and wt_all.get("highest_scoring_entry_key") == GRU_ENTRY else None
    wt_all1 = _first(summary["winner_tables"], head=PRIMARY_HEAD, candidate_set="all_entries_of_group", **PRIMARY_SLOT)
    vs_gru1 = _first((wt_all1 or {}).get("candidate_minus_highest_scoring"), candidate_entry_key=FIXED8) if wt_all1 and wt_all1.get("highest_scoring_entry_key") == GRU_ENTRY else None
    pair_texts = ["%s in %s (95%% interval %s)" % (f_gain(p["inference"]["delta"]), name, _ci(p["inference"])) for name, p in (("setting 1", vs_gru1), ("setting 2", vs_gru)) if p]
    if pair_texts:
        sentences.append("On identical rows my network with my 8 measures scored, relative to the AI's recurrent model, %s." % " and ".join(pair_texts))
    wt_np = _first(summary["winner_tables"], head=PRIMARY_HEAD, candidate_set="no_past_price_candidates", **PRIMARY_SLOT)
    if wt_np and wt_np.get("highest_scoring_entry_key") == FIXED8 and wt_np.get("candidate_minus_highest_scoring"):
        others = wt_np["candidate_minus_highest_scoring"]
        sentences.append("Of the %d models that saw no past prices, mine with my 8 measures scored highest in setting 1; the %s whose measures a selection program had chosen scored %s relative to it." % (len(others) + 1, "one" if len(others) == 1 else "%d others" % len(others), " and ".join(f_gain(c["inference"]["delta"]) for c in others)))
    sentences.append("Month by month, my network scored below the reference in %d of %d months (%s) in setting 1 and in %d of %d (%s) in setting 2." % (fa["n_months_below_reference"], fa["n_months"], f_pct(fa["share_below_reference"]), fb["n_months_below_reference"], fb["n_months"], f_pct(fb["share_below_reference"])))
    out["results"].append(" ".join(sentences))
    out["results"].append("![Figure 1: gain of each model over a reference on the primary result, with 95%% intervals](Writeup_figures/%s)" % FIGURE_1_NAME)
    past = [e for e in board[PRIMARY_HEAD]["entries"] if e["candidates_include_past_price_inputs"]]
    past2 = [e for e in board[COMPANION_HEAD]["entries"] if e["candidates_include_past_price_inputs"]]
    caption = "**Figure 1.** Gain over the reference on the primary result (left: setting 1; right: setting 2). Each marker is a model's score minus the reference's score on the same rows, in log10 probability density per company-month; the bar is its 95% interval. What to see:"
    if past and past2 and all((e["inference"].get("ci95_low") or -1.0) > 0.0 for e in past + past2):
        caption += " the %d models that may use past prices (triangles) lie to the right of zero, and their intervals do not reach it;" % len(past)
    crosses = [inf.get("ci95_low") is not None and inf["ci95_low"] < 0.0 < inf["ci95_high"] for inf in (ia, ib)]
    caption += " my network with my 8 fixed measures (circle) lies at %s in setting 1 and at %s in setting 2%s." % (f_gain(a["gain_over_reference"], 3), f_gain(b["gain_over_reference"], 3), ", and both of its intervals include zero" if all(crosses) else "")
    out["results"].append(caption)
    out["results"].append("![Figure 2: monthly gain of the network with the 8 fixed measures over each reference](Writeup_figures/%s)" % FIGURE_2_NAME)
    caption = "**Figure 2.** My network with my 8 fixed measures, month by month: its score minus the reference's in each month in which a prediction was made (top: setting 1; bottom: setting 2). A bar below zero is a month in which it scored below the reference. What to see: the bars are below zero in %d of %d months in setting 1 and in %d of %d in setting 2." % (fa["n_months_below_reference"], fa["n_months"], fb["n_months_below_reference"], fb["n_months"])
    ra, rb = fa.get("longest_run_of_months_above_the_reference"), fb.get("longest_run_of_months_above_the_reference")
    if ra and rb:
        caption += " The longest unbroken run of months above the reference is %s to %s (%d months) in setting 1 and %s to %s (%d months) in setting 2." % (ra["first_month"], ra["last_month"], ra["n_months"], rb["first_month"], rb["last_month"], rb["n_months"])
    out["results"].append(caption)

    # --- "How sure are you?" ---
    ev = summary["student_measure_evidence"]
    sentences = []
    if vs_gru:
        conf2 = _lower_conf(vs_gru["inference"])
        lead = "What I am most sure of: in this test the AI's recurrent model, which was allowed past prices, predicted the next month's highest and lowest price better than my network with the 8 measures I chose." if conf2 is not None and conf2 >= 0.95 else "How my network with the 8 measures I chose compares with the AI's recurrent model, which was allowed past prices."
        s = "%s On identical rows my network scored %s relative to it in setting 2 (95%% interval %s; one-sided confidence that the true difference is below zero: %s)" % (lead, f_gain(vs_gru["inference"]["delta"]), _ci(vs_gru["inference"]), f_pct(conf2))
        if vs_gru1:
            s += " and %s in setting 1 (95%% interval %s; the same kind of confidence: %s)" % (f_gain(vs_gru1["inference"]["delta"]), _ci(vs_gru1["inference"]), f_pct(_lower_conf(vs_gru1["inference"])))
        sentences.append(s + ". These confidences are not adjusted for the number of models compared.")
    counts = ev["verdict_counts"]
    known = {"Gain shown", "Cannot tell", "Exploratory signal (unadjusted)", "No gain worth collecting", "Not a test of the measures (constant predictor)"}
    primary_verdicts = {r["verdict"] for r in ev["rows"] if r["entry_key"] == FIXED8 and r["step_id"] == PRIMARY_SLOT["step_id"] and r["view"] == PRIMARY_SLOT["view"] and r["group"] == PRIMARY_SLOT["group"]}
    sentences.append("My first guess was that the measures I chose would be good predictors of a month's highest and lowest price. %s the one-sided confidence that the true gain of my 8 measures is above zero is %s in setting 1 and %s in setting 2." % ("On the primary result the locked test supports it in at least one setting:" if "Gain shown" in primary_verdicts else "The locked test does not confirm it:", f_pct(ia.get("conf_gain_above_zero")), f_pct(ib.get("conf_gain_above_zero"))))
    if set(counts) <= known:
        sentences.append("Of the %d comparisons that test my fixed measures%s, %d show a gain after the control for multiple comparisons; %d cannot tell, %d show a signal only before that control, %d show no gain worth collecting, and in %d the fitted model predicted a constant, so nothing was tested." % (ev["n_rows"], (" (2 sets of measures; predictions for the same month and for the following month; %d evaluation sets; 2 settings)" % len(BASE_STEPS)) if ev["n_rows"] == 2 * 2 * len(BASE_STEPS) * 2 else "", counts.get("Gain shown", 0), counts.get("Cannot tell", 0), counts.get("Exploratory signal (unadjusted)", 0), counts.get("No gain worth collecting", 0), counts.get("Not a test of the measures (constant predictor)", 0)))
    if None not in (ia.get("upper_one_sided_95"), ib.get("upper_one_sided_95"), ia.get("delta_min"), ib.get("delta_min")) and ia["upper_one_sided_95"] > ia["delta_min"] and ib["upper_one_sided_95"] > ib["delta_min"]:
        sentences.append("The test cannot rule out a small gain either: with 95%% confidence the true gain is below %s (setting 1) and %s (setting 2), and both bounds lie above the smallest gain worth collecting that was fixed before the test (%s and %s). The sample counts for only about %d companies: a true gain would have had to be %s (setting 1) or %s (setting 2) for the test to find it with 80%% probability." % (f_gain(ia["upper_one_sided_95"]), f_gain(ib["upper_one_sided_95"]), f_gain(ia["delta_min"]), f_gain(ib["delta_min"]), about_n, f_gain(ia.get("smallest_detectable_gain_80pct")), f_gain(ib.get("smallest_detectable_gain_80pct"))))
    inv14 = _first(summary["inventory"], entry_key=FIXED14, view="h1", train_cutoff_month=cell["model_cutoff"])
    rows14 = [r for r in ev["rows"] if r["entry_key"] == FIXED14 and not r["constant_predictor"]]
    if inv14 and inv14.get("predictions_constant_on_training_rows") and rows14 and frozenset(inv14.get("features") or []) - FIXED8_FEATURES == FIXED14_EXTRA_FEATURES:
        sentences.append("US real disposable income and my measures of business profitability and debt (%s) entered only the US variant with %d measures. Its model for the following month trained on data up to %s predicted a constant, and each of its other tests rests on %s US companies. So the test says little about that part of my guess." % (FIXED14_EXTRA_PHRASE, inv14["n_features"], cell["model_cutoff"], _range_text([r["n_companies"] for r in rows14])))
    out["how_sure"].append(" ".join(sentences))
    sa, sb = fa.get("guess_of_at_most_10pct_failure_months"), fb.get("guess_of_at_most_10pct_failure_months")
    guessed = f_pct(summary["parameters"]["guessed_max_failure_share"], 0)
    definition = summary["parameters"].get("failure_month_definition_of_the_student") or ""
    sentences = ["My second guess was that failure months are outliers, %s of the months or fewer. %s The saved results cannot count such months, because they hold a score per month for each model and none for a single measure. They give an upper bound: I count a month in which my network with my 8 measures together scored above its reference as a month in which the measures were useful (also when it did so by luck, which favours my guess), so the failure months are among the other months. Those were %d of %d months (%s; 95%% interval %s to %s) in setting 1 and %d of %d (%s; 95%% interval %s to %s) in setting 2." % (guessed, definition, fa["n_months_below_reference"], fa["n_months"], f_pct(fa["share_below_reference"]), f_pct(fa["wilson95_low"]), f_pct(fa["wilson95_high"]), fb["n_months_below_reference"], fb["n_months"], f_pct(fb["share_below_reference"]), f_pct(fb["wilson95_low"]), f_pct(fb["wilson95_high"]))]
    shares = (fa.get("share_below_reference"), fb.get("share_below_reference"))
    if None in shares:
        sentences.append("Where no month could be counted, the saved results give no upper bound and say nothing about this guess (in setting 1: \"%s\"; in setting 2: \"%s\")." % (sa, sb))
    elif sa == sb == GUESS_STATUS_UNDECIDED and min(shares) > summary["parameters"]["guessed_max_failure_share"]:
        sentences.append("Both shares are above %s, and each is only an upper bound on the share of failure months, so the test neither confirms nor refutes this guess: in a month in which the network scored below its reference, a single measure can still have been useful or highly correlated, and the saved results do not show whether it was." % guessed)
    elif sa == sb == GUESS_STATUS_CONFIRMED:
        sentences.append("In both settings the share of months below the reference, which is an upper bound on the share of failure months, lies at or below %s together with the upper end of its 95%% interval, so the test confirms this guess." % guessed)
    else:
        sentences.append("What the upper bound says about this guess: in setting 1, \"%s\"; in setting 2, \"%s\"." % (sa, sb))
    past_keys = {e["entry_key"] for e in board[PRIMARY_HEAD]["entries"] if e["candidates_include_past_price_inputs"]}
    past_rows = {head: [r for r in summary["months_below_reference"] if r["step_id"] == PRIMARY_SLOT["step_id"] and r["view"] == PRIMARY_SLOT["view"] and r["group"] == PRIMARY_SLOT["group"] and r["head"] == head and r["entry_key"] in past_keys and r["share_below_reference"] is not None] for head in HEADS}
    if past_rows[PRIMARY_HEAD] and past_rows[COMPANION_HEAD]:
        sentences.append("For comparison, the %d models that were allowed past prices scored below the same references in %s (setting 1) and in %s (setting 2)." % (len(past_keys), _below_range_text(past_rows[PRIMARY_HEAD]), _below_range_text(past_rows[COMPANION_HEAD])))
    card = summary["pretest_family_prior_scorecard_training_data_only"]
    v = (card.get("by_view_and_head") or {}).get("h1|%s" % PRIMARY_HEAD)
    if v and v["n_families_with_a_verdict"]:
        sentences.append("Of my %s yes-or-no guesses about families of measures, which could be checked on training data only, %d were right for the following month in setting 1, counting a \"yes\" as right when the family showed a gain after the control for multiple comparisons: %d of my %s \"yes\" and %d of my %s \"no\"." % (card.get("total_families"), v["right_strict"], v["yes_right_strict"], card.get("student_yes_count"), v["no_right_strict"], card.get("student_no_count")))
    out["how_sure"].append(" ".join(sentences))
    audit_rows = [r for r in summary["inputs_far_outside_their_baseline"] if r["entry_key"] == FIXED8 and r["view"] == "h1" and r["eval_label"] == cell["eval_label"]]
    audited = [r for r in audit_rows if r["share_of_rows_beyond_3_sd"] is not None]
    far = sorted([r for r in audited if r["share_of_rows_beyond_3_sd"] >= 0.027], key=lambda r: -r["share_of_rows_beyond_3_sd"])
    us_rows, _ = _us_rows_at_most(cell, fa)
    gate = [((t.get("splits") or {}).get(s) or {}).get("mean_gate_trigger_rate") for t in summary["training_side_cross_validation_of_the_fixed_measure_models"] if t["entry_key"] == FIXED8 and t["view"] == "h1" for s in ("cs", "tb")]
    gate = [g for g in gate if g is not None]
    sentences = ["What the test says about my model."]
    if audited:
        lead = "My model takes each measure as normally distributed, in stable periods, around its mean in a baseline period (2004-01 to %s). Among the company-months of the primary result that have a value of the measure, counted without weights," % cell["model_cutoff"]
        expected = "Independent draws from a normal distribution around the baseline would give 0.27%."
        if far:
            named = [(FEATURE_PLAIN.get(r["feature"], r["feature"]).split(",")[0], f_pct(r["share_of_rows_beyond_3_sd"])) for r in far]
            listed = ("%s lay more than 3 baseline standard deviations from its baseline mean in %s" % named[0]) + "".join(", %s in %s" % pair for pair in named[1:-1]) + ((" and %s in %s" % named[-1]) if len(named) > 1 else "")
            others = [r["share_of_rows_beyond_3_sd"] for r in audited if r["share_of_rows_beyond_3_sd"] < 0.027]
            rest = ""
            if others and len(audited) == len(audit_rows):
                rest = ("; for my other economy-level measure that share was %s" % f_pct(others[0])) if len(others) == 1 else ("; for my other %d economy-level measures that share was at most %s" % (len(others), f_pct(max(others))))
            sentences.append("%s %s%s. %s" % (lead, listed, rest, expected))
        else:
            sentences.append("%s none of my %d economy-level measures lay more than 3 baseline standard deviations from its baseline mean in more than %s. %s" % (lead, len(audited), f_pct(max(r["share_of_rows_beyond_3_sd"] for r in audited)), expected))
        sentences.append("These measures have one value per home economy and month, which all companies of that economy share, so the company-months are not independent observations%s." % (("; at most %s of the %s company-months belong to the %d US-listed companies, so the shares mostly describe the economy-level series of the companies listed in Taiwan" % (_thousands(us_rows), _thousands(cell["n_rows"]), cell["n_us"])) if _mostly_taiwan_rows(cell, us_rows) else ""))
    if gate:
        sentences.append("In cross-validation on the training data, the part of my model that marks a company-month as abnormal did so for %s of the held-out company-months, with the two thresholds that the fit chose.%s" % (_range_text(gate, f_pct), " In the fitted model, \"abnormal\" was therefore the usual state and not an exception." if min(gate) >= 0.5 else ""))
    if a.get("coverage_m95") is not None and a.get("coverage_w95") is not None:
        sentences.append("The network's own statement of uncertainty: counted over the company-months of the primary result without weights, %s of the observed $m$ and %s of the observed $w$ fell inside its 95%% intervals, %s." % (f_pct(a["coverage_m95"]), f_pct(a["coverage_w95"]), "which is close to calibrated" if close_to_nominal(a["coverage_m95"]) and close_to_nominal(a["coverage_w95"]) else "which points to %s" % _confidence_clause(a["coverage_m95"], a["coverage_w95"], "$m$", "$w$")))
        if a.get("coverage_m95_us") is not None and a.get("coverage_w95_us") is not None and (cell.get("n_us") or 0) > 0:
            us_clause = _confidence_clause(a["coverage_m95_us"], a["coverage_w95_us"], "$m$", "$w$")
            sentences.append("For the %d US companies alone%s, %s of the observed $m$ and %s of the observed $w$ did%s." % (cell["n_us"], (", which carry %s of the weight in the score" % f_pct(cell["us_weight_share"])) if cell.get("us_weight_share") is not None else "", f_pct(a["coverage_m95_us"]), f_pct(a["coverage_w95_us"]), (", which points to %s for them" % us_clause) if us_clause else ""))
    if net and (net["inference"].get("ci95_low") or -1.0) > 0.0:
        sentences.append("The network itself can learn: with past prices among its inputs it scored above the reference, and its 95%% interval lies above zero (%s; not adjusted for the number of models compared)." % _ci(net["inference"]))
    out["how_sure"].append(" ".join(sentences))
    checks = summary["consistency_checks"]
    failed = [name for name, chk in checks.items() if not chk.get("passes")]
    if failed == ["interpreter_of_the_live_run_as_recorded_in_the_roster_lock"] and rl.get("python_version"):
        note = " (the one that does not: the run used Python %s, and the project's rule asks for Python 3.14)" % rl.get("python_version")
    elif failed:
        note = " (not passing: %s)" % "; ".join(name.replace("_", " ") for name in failed)
    else:
        note = ""
    sentences = ["How far I trust the numbers: the scoring run was taken as correct and was not repeated. %d of %d consistency checks on the saved result files pass%s." % (len(checks) - len(failed), len(checks), note)]
    cov = cell.get("coverage_of_nominal_95pct_interval") or {}
    cal = summary.get("calibration_of_the_time_block_interval") or []
    if cov.get("saved_method_normal_reference_on_the_saved_se") is not None and len(cal) == 1 and cov["saved_method_normal_reference_on_the_saved_se"] < 0.95 and cal[0]["coverage_of_nominal_95pct_interval_saved_method_normal_reference"] < 0.95:
        sentences.append("The 95%% intervals that the run saved were too narrow for so few companies and so few blocks of months: if the differences between companies are independent and normally distributed, such an interval holds the true gain in %s of cases where the spread between companies decides, and in %s where the spread between the %d blocks of months decides. The intervals in this write-up are widened so that they hold it in about 95%% under the same assumption; real differences between companies are not exactly independent or normal." % (f_pct(cov["saved_method_normal_reference_on_the_saved_se"]), f_pct(cal[0]["coverage_of_nominal_95pct_interval_saved_method_normal_reference"]), cal[0]["n_time_blocks"]))
    dmin = ib.get("delta_min")
    if dmin is not None and ev["rows"]:
        sentences.append("What would change my mind: a locked test with at least %d effective companies, above all with more US companies, in which the 95%% interval of the gain of my measures lies above zero after the control for multiple comparisons would make me believe that they predict; one in which that gain is, with 95%% confidence, below the smallest gain worth collecting that was fixed before the test (%s in setting 2) would make me drop them.%s" % (n_min, f_gain(dmin), " On the primary result this test shows neither." if primary_verdicts == {"Cannot tell"} else ""))
    if GUESS_STATUS_UNDECIDED in (sa, sb):
        sentences.append("My second guess can be decided only by a result for each single measure in each month, which the saved results do not hold.")
    out["how_sure"].append(" ".join(sentences))
    return out


def _render_writeup(summary):
    """Section 12 of the report: the text offered for the student's write-up, from `build_writeup_text`. Returns Markdown lines. Pure."""
    text = build_writeup_text(summary)
    L = ["## 12. Text offered for the student's write-up", "", "The paragraphs below are written by this program for three places of `Write-up Text.md`, with every number taken from the summary. They are in the first person because they are meant to stand in the student's document; the student decides which of them stay and what the results mean; \"failure month\" has the student's definition (section 5.2). The image paths are relative to the folder of `Write-up Text.md`. `--compare-with-writeup` reports which of these paragraphs stand unchanged in a file.", ""]
    for key, place in WRITEUP_PLACES:
        L.append("### 12.%d For %s" % ([k for k, _ in WRITEUP_PLACES].index(key) + 1, place))
        L.append("")
        for paragraph in text[key]:
            L.append(paragraph)
            L.append("")
    return L


def paragraphs_missing_from(writeup_text, offered):
    """Which offered paragraphs do not stand, character for character, in the text of a write-up: a list of (place key, 1-based paragraph number). `offered` is the result of `build_writeup_text`. Pure."""
    return [(key, i + 1) for key, _ in WRITEUP_PLACES for i, paragraph in enumerate(offered.get(key) or []) if paragraph not in writeup_text]


def render_report(summary):
    """Renders the AI's report as Markdown from the summary dict. Every number in it is formatted from the summary; the prose around the numbers is fixed text of the AI. Pure."""
    L = []
    L.append("# Scoring of the student's guesses and model on the locked test, and the confidence the results support")
    L.append("")
    L.append("**This is a report of the AI (Claude Fable 5.2 and, from 2026-12-21, Claude Opus 5.5, both in Claude Code), written by the program `Data pipeline/stages/stage6_guess_scoring_and_confidence.py` at the student's orders of 2026-12-20 and 2026-12-21. It is not the student's write-up.** Every number below is computed by that program from aggregate result files tracked in git (`Data pipeline/Replication snapshots/`); the program scores nothing again and opens no price, no company identifier and no model file. At the student's order the saved scoring is taken as correct unless evidence shows otherwise; section 9 lists the checks that were run and what they can and cannot show. What the results mean for the research question is the student's decision; where this report draws a reading, it says so.")
    L.append("")
    for part in (_render_short_answers, _render_definitions, _render_models, _render_comparability, _render_scores, _render_guesses, _render_model_checks, _render_two_story, _render_limits, _render_checks):
        L.extend(part(summary))
    L.append("## 10. Figures")
    L.append("")
    L.append("![Figure 1](../Writeup_figures/%s)" % FIGURE_1_NAME)
    L.append("")
    L.append("Figure 1. The primary result. Each marker is one entry's gain over a reference that uses no measure, on the same company-months; the bar is its 95% interval (small-sample method of section 4). Left: the reference knows last month's price range and the company's size. Right: the reference is a constant. An interval that crosses the zero line leaves open whether the true gain is above or below zero.")
    L.append("")
    L.append("![Figure 2](../Writeup_figures/%s)" % FIGURE_2_NAME)
    L.append("")
    L.append("Figure 2. The primary result month by month for the student's network with the 8 fixed measures: its company-weighted score of the month minus the reference's. A bar below zero is a month in which the network scored below the reference; the student's failure months are among those months (section 5.2).")
    L.append("")
    L.append("## 11. Inputs")
    L.append("")
    L.append("All files are in `Data pipeline/Replication snapshots/`, except the Stage 5 report, which is in `Data analysis/`.")
    L.append("")
    L.append(md_table(["Input file", "SHA-256", "Bytes"], [["`%s`" % name, "`%s`" % v["sha256"], v["bytes"]] for name, v in sorted(summary["inputs"].items())]))
    L.append("")
    L.extend(_render_writeup(summary))
    return "\n".join(L)


# ----------------------------------------------------------------------------------------------------------------------
# Disk, clock and figures
# ----------------------------------------------------------------------------------------------------------------------

def read_bounded(path, max_bytes=MAX_INPUT_BYTES):
    """Reads one file of at most `max_bytes` bytes. Returns (bytes, sha256 hex, size). Raises `InputTooLargeError` for a larger file."""
    size = os.path.getsize(path)
    if size > max_bytes:
        raise InputTooLargeError("%s has %d bytes; the cap is %d" % (path, size, max_bytes))
    with open(path, "rb") as handle:
        data = handle.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise InputTooLargeError("%s grew beyond the cap of %d bytes while it was read" % (path, max_bytes))
    return data, hashlib.sha256(data).hexdigest(), len(data)


def load_inputs(snapshots_dir, stage5_report_path=None, max_bytes=MAX_INPUT_BYTES):
    """Loads every input file. Returns a dict name -> (object, sha256, bytes). The JSON files and the ledger come from `snapshots_dir`; the ledger is kept as text. When `stage5_report_path` names an existing file, its text is loaded under `STAGE5_REPORT_NAME` (only two dictionary tables are copied from it); without it the report of this program says that no dictionary row was copied."""
    loaded = {}
    names = [name for _, name in STEP_SUMMARY_FILES] + [S5_FILE, LOCK_FILE, Q1_18_FILE, STAGE5_FILE]
    for name in names:
        data, digest, size = read_bounded(os.path.join(snapshots_dir, name), max_bytes)
        loaded[name] = (json.loads(data.decode("utf-8")), digest, size)
    data, digest, size = read_bounded(os.path.join(snapshots_dir, LEDGER_FILE), max_bytes)
    loaded[LEDGER_FILE] = (data.decode("utf-8"), digest, size)
    if stage5_report_path is not None and os.path.isfile(stage5_report_path):
        data, digest, size = read_bounded(stage5_report_path, max_bytes)
        loaded[STAGE5_REPORT_NAME] = (data.decode("utf-8"), digest, size)
    return loaded


def canonical_json(obj):
    """Deterministic JSON text (sorted keys, two-space indent, trailing newline). Pure."""
    return json.dumps(obj, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n"


def parse_saved_summary(data):
    """Parses the bytes of a saved JSON summary. Returns (the object without its key "generated_at_utc", the value of that key); (None, None) when the bytes are not UTF-8 text, not JSON, or JSON that is not an object: such a file holds content other than this program's summary. Pure."""
    try:
        saved = json.loads(data.decode("utf-8"))
    except ValueError:
        return None, None
    if not isinstance(saved, dict):
        return None, None
    saved = dict(saved)
    saved_time = saved.pop("generated_at_utc", None)
    return saved, saved_time


def same_bytes_on_disk(path, data):
    """True when the file at `path` holds exactly the bytes `data`. The file is read only when its size equals `len(data)`, so never more than `len(data)` bytes are read."""
    path = Path(path)
    return path.stat().st_size == len(data) and path.read_bytes() == data


def write_bytes_guarded(path, data, overwrite):
    """Writes the bytes `data` to `path`. An existing file with the same content is left alone; one with other content is replaced only when `overwrite` is true, else `OutputExistsError` is raised. Returns "unchanged", "written" or "replaced"."""
    path = Path(path)
    if path.exists():
        if same_bytes_on_disk(path, data):
            return "unchanged"
        if not overwrite:
            raise OutputExistsError("%s exists with other content; pass --overwrite to replace it" % path)
        path.write_bytes(data)
        return "replaced"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return "written"


def write_text_guarded(path, text, overwrite):
    """Writes `text` to `path` as UTF-8 under the rule of `write_bytes_guarded`. Returns "unchanged", "written" or "replaced"."""
    return write_bytes_guarded(path, text.encode("utf-8"), overwrite)


def outputs_that_would_be_refused(planned, overwrite):
    """Which planned outputs a guarded write would refuse: `planned` is a list of (path, content), content being text (compared as UTF-8) or bytes. Returns the paths that exist with other content when `overwrite` is false, and an empty list when it is true. Reads files; writes nothing."""
    if overwrite:
        return []
    refused = []
    for path, content in planned:
        path = Path(path)
        data = content.encode("utf-8") if isinstance(content, str) else content
        if path.exists() and not same_bytes_on_disk(path, data):
            refused.append(path)
    return refused


def render_figures(summary):
    """Renders the two figures in memory as PNG, sized for a text column 7.6 inches wide, and returns [(file name, PNG bytes), ...]; nothing is written. Colours are three slots of the chart palette in use (blue, orange, aqua) on a white surface; identity is also carried by marker shape and by the row labels."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    blue, orange, aqua, ink, ink2, grid = "#257de0", "#f47230", "#00b894", "#191919", "#666666", "#dddddd"
    kinds = (("fixed", blue, "o", "student's fixed measures"), ("no_price", orange, "s", "no price inputs, chosen by a selector"), ("past_price", aqua, "^", "past prices allowed, chosen by a selector"))
    style = {name: (colour, marker) for name, colour, marker, _ in kinds}
    rendered = []

    def kind_of(entry):
        if entry["entry_key"] in STUDENT_FIXED_ENTRIES:
            return "fixed"
        return "past_price" if entry["candidates_include_past_price_inputs"] else "no_price"

    def to_png(fig):
        buffer = io.BytesIO()
        fig.savefig(buffer, format="png", dpi=200, facecolor="white", metadata={"Software": None})
        plt.close(fig)
        return buffer.getvalue()

    cell = _first(summary["cells"], head=PRIMARY_HEAD, **PRIMARY_SLOT) or {}
    months_row = _first(summary["months_below_reference"], entry_key=FIXED8, step_id=PRIMARY_SLOT["step_id"], view="h1", head=PRIMARY_HEAD) or {}

    fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.9), sharey=True)
    panel_titles = {PRIMARY_HEAD: "Reference knows last month's price range\nand the company's size", COMPANION_HEAD: "Reference: a constant\n(uses no price information)"}
    order = None
    for ax, head in zip(axes, HEADS):
        board = _find_board(summary, head=head, **PRIMARY_SLOT)
        entries = [e for e in (board["entries"] if board else []) if e.get("gain_over_reference") is not None and (e.get("inference") or {}).get("ci95_low") is not None]
        if order is None:
            order = [e["entry_key"] for e in sorted(entries, key=lambda e: e["gain_over_reference"])]
        pos = {k: i for i, k in enumerate(order)}
        for e in entries:
            if e["entry_key"] not in pos:
                continue
            colour, marker = style[kind_of(e)]
            y = pos[e["entry_key"]]
            inf = e["inference"]
            ax.plot([inf["ci95_low"], inf["ci95_high"]], [y, y], color=colour, linewidth=2, solid_capstyle="round", zorder=2)
            ax.plot([e["gain_over_reference"]], [y], marker=marker, color=colour, markersize=8, markeredgecolor="white", markeredgewidth=1.2, linestyle="none", zorder=3)
            ax.text(0.995, y, "%+.3f" % e["gain_over_reference"], transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=8, color=ink)
        low, high = ax.get_xlim()
        ax.set_xlim(low, high + 0.24 * (high - low))
        ax.axvline(0.0, color=ink2, linewidth=1, zorder=1)
        ax.set_title(panel_titles[head], fontsize=9, color=ink)
        ax.grid(axis="x", color=grid, linewidth=0.6)
        ax.set_axisbelow(True)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.tick_params(axis="both", colors=ink2, labelsize=8)
        ax.tick_params(axis="y", length=0)
    axes[0].set_yticks(range(len(order or [])))
    axes[0].set_yticklabels([ENTRY_FIGURE_LABEL.get(k, k) for k in (order or [])], fontsize=8, color=ink)
    axes[0].set_ylim(-0.6, len(order or []) - 0.4)
    handles = [Line2D([0], [0], marker=marker, color=colour, linestyle="none", markersize=8, markeredgecolor="white", markeredgewidth=1.2, label=label) for _, colour, marker, label in kinds]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=8, handletextpad=0.3, columnspacing=1.4)
    fig.supxlabel("Gain over the reference, in log10 probability density per company-month\n(marker and number: the gain; bar: its 95% interval)", fontsize=8.5, color=ink, y=0.085)
    if cell.get("n_companies") is not None and months_row.get("first_month"):
        fig.suptitle("New companies (%d), predictions made %s to %s for the following month,\nmodels frozen on data up to %s: gain over a reference that uses no measure" % (cell["n_companies"], months_row["first_month"], months_row["last_month"], cell.get("model_cutoff")), fontsize=9, color=ink, y=0.985)
    fig.subplots_adjust(left=0.285, right=0.99, top=0.775, bottom=0.265, wspace=0.07)
    rendered.append((FIGURE_1_NAME, to_png(fig)))

    fig, axes = plt.subplots(2, 1, figsize=(7.6, 5.2), sharex=True)
    stats_by_head = {r["head"]: r for r in summary["months_below_reference"] if r["entry_key"] == FIXED8 and r["step_id"] == PRIMARY_SLOT["step_id"] and r["view"] == "h1"}
    ref_text = {PRIMARY_HEAD: "Reference knows last month's price range and the company's size", COMPANION_HEAD: "Reference: a constant (uses no price information)"}
    months = []
    for ax, head in zip(axes, HEADS):
        series = (summary.get("figure_series_fixed8_primary_slot") or {}).get(head) or {"months": [], "monthly_gain": []}
        months = series["months"] or months
        xs = list(range(len(series["months"])))
        ax.bar(xs, series["monthly_gain"], width=0.8, color=blue, linewidth=0, zorder=2)
        ax.axhline(0.0, color=ink2, linewidth=0.8, zorder=3)
        st = stats_by_head.get(head) or {}
        title = ref_text[head]
        if st.get("share_below_reference") is not None:
            title += ":\nbelow the reference in %d of %d months (%.0f%%)" % (st["n_months_below_reference"], st["n_months"], 100.0 * st["share_below_reference"])
        ax.set_title(title, fontsize=9, color=ink, loc="left")
        ax.set_ylabel("Monthly gain\n(log10 density)", fontsize=8, color=ink)
        ax.grid(axis="y", color=grid, linewidth=0.6)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.tick_params(axis="both", colors=ink2, labelsize=8)
        ticks = [i for i, m in enumerate(series["months"]) if str(m).endswith("-01")]
        ax.set_xticks(ticks)
        ax.set_xticklabels([str(series["months"][i])[:4] for i in ticks])
    axes[1].set_xlabel("Month the prediction is made in (the predicted month is the next one); a tick marks January", fontsize=8.5, color=ink)
    fig.suptitle("Student's network with the 8 fixed measures, new companies, one month ahead:\nits score minus the reference's, month by month\n(a bar below zero: the network scored below the reference in that month)", fontsize=9, color=ink, y=0.985)
    fig.subplots_adjust(left=0.105, right=0.99, top=0.775, bottom=0.095, hspace=0.50)
    rendered.append((FIGURE_2_NAME, to_png(fig)))
    return rendered


def write_figures(summary, figures_dir, overwrite):
    """Writes the two figures of `render_figures` as PNG files into `figures_dir` under the rule of `write_bytes_guarded`: an existing file with the same bytes is left alone, one with other bytes is replaced only when `overwrite` is true (else `OutputExistsError`). Returns a list of (state, path) with state "unchanged", "written" or "replaced"."""
    return [(write_bytes_guarded(Path(figures_dir) / name, data, overwrite), str(Path(figures_dir) / name)) for name, data in render_figures(summary)]


def default_paths():
    """Finds the default input and output locations from this file's own location."""
    stages_dir = Path(__file__).resolve().parent
    pipeline_dir = stages_dir.parent
    project_dir = pipeline_dir.parent
    return {"snapshots_dir": pipeline_dir / "Replication snapshots", "stage5_report": project_dir / "Data analysis" / STAGE5_REPORT_NAME, "out_json": pipeline_dir / "Replication snapshots" / OUT_JSON_NAME, "out_report": project_dir / "Data analysis" / OUT_REPORT_NAME, "figures_dir": project_dir / "Writeup_figures"}


def main(argv=None):
    """Command line: compute the summary from the tracked inputs; write the JSON, the report and the figures, or with `--check` only compare the recomputed summary with the saved JSON. Every output is prepared in memory first; when any of them exists with other content and `--overwrite` is not given, nothing is written and the exit code is 2. Prints counts and file names only. Returns the process exit code."""
    paths = default_paths()
    parser = argparse.ArgumentParser(description="Scores the Stage 6 locked-test results in comparable terms and quantifies small-sample confidence (reads tracked aggregate result files and two dictionary tables of the tracked Stage 5 report).")
    parser.add_argument("--snapshots-dir", default=str(paths["snapshots_dir"]))
    parser.add_argument("--stage5-report", default=str(paths["stage5_report"]), help="the Stage 5 report whose feature and model dictionary rows are copied; a missing file is allowed")
    parser.add_argument("--out-json", default=str(paths["out_json"]))
    parser.add_argument("--out-report", default=str(paths["out_report"]))
    parser.add_argument("--figures-dir", default=str(paths["figures_dir"]))
    parser.add_argument("--no-figures", action="store_true", help="do not write the two PNG figures")
    parser.add_argument("--overwrite", action="store_true", help="replace an existing output that has other content")
    parser.add_argument("--check", action="store_true", help="recompute and compare with the saved JSON; write nothing")
    parser.add_argument("--compare-with-writeup", default=None, metavar="FILE", help="write nothing; report how many of the paragraphs offered for the write-up (section 12 of the report) stand unchanged in FILE, and which do not")
    args = parser.parse_args(argv)
    loaded = load_inputs(args.snapshots_dir, args.stage5_report)
    summary = build_summary(loaded)
    if args.compare_with_writeup is not None:
        offered = build_writeup_text(summary)
        missing = paragraphs_missing_from(read_bounded(args.compare_with_writeup)[0].decode("utf-8"), offered)
        total = sum(len(offered[key]) for key, _ in WRITEUP_PLACES)
        print("WRITEUP_PARAGRAPHS offered=%d standing_unchanged=%d not_standing=%s" % (total, total - len(missing), ",".join("%s:%d" % m for m in missing) or "none"))
        return 0
    if args.check:
        if not os.path.exists(args.out_json):
            print("CHECK no_saved_summary")
            return 1
        saved, _ = parse_saved_summary(read_bounded(args.out_json)[0])
        same = saved is not None and canonical_json(saved) == canonical_json(json.loads(canonical_json(summary)))
        print("CHECK recomputed_equals_saved %s" % same)
        return 0 if same else 1
    report = render_report(summary)
    to_write = dict(summary)
    to_write["generated_at_utc"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    json_path = Path(args.out_json)
    if json_path.exists():
        saved, saved_time = parse_saved_summary(read_bounded(json_path)[0])
        if saved is not None and saved_time is not None and canonical_json(saved) == canonical_json(json.loads(canonical_json(summary))):
            to_write["generated_at_utc"] = saved_time
    figures = [] if args.no_figures else render_figures(summary)
    planned = [(json_path, canonical_json(to_write)), (Path(args.out_report), report + "\n")] + [(Path(args.figures_dir) / name, data) for name, data in figures]
    refused = outputs_that_would_be_refused(planned, args.overwrite)
    if refused:
        print("REFUSED nothing_written outputs_existing_with_other_content=%d %s" % (len(refused), ",".join(p.name for p in refused)))
        return 2
    print("WROTE_JSON %s %s" % (write_text_guarded(json_path, canonical_json(to_write), args.overwrite), json_path.name))
    print("WROTE_REPORT %s %s" % (write_text_guarded(args.out_report, report + "\n", args.overwrite), Path(args.out_report).name))
    for name, data in figures:
        print("WROTE_FIGURE %s %s" % (write_bytes_guarded(Path(args.figures_dir) / name, data, args.overwrite), name))
    c = summary["counts"]
    print("COUNTS result_head_records=%d cells=%d inventory_rows=%d evidence_rows=%d winner_tables=%d" % (c["n_result_head_records"], c["n_cells"], c["n_inventory_rows"], summary["student_measure_evidence"]["n_rows"], len(summary["winner_tables"])))
    dic = summary["dictionaries_copied_from_the_stage5_report"]
    print("DICTIONARY_ROWS source_was_read=%s features_copied=%d features_without_a_row=%d entries_copied=%d entries_without_a_row=%d rows_dropped=%d" % (dic["source_was_read"], len(dic["feature_rows"]), len(dic["features_without_a_row"]), len(dic["model_rows"]), len(dic["entries_without_a_row"]), dic["n_rows_dropped_for_their_cell_count"]))
    failed = [name for name, chk in summary["consistency_checks"].items() if not chk.get("passes")]
    print("CONSISTENCY_CHECKS total=%d not_passing=%d %s" % (len(summary["consistency_checks"]), len(failed), ",".join(failed)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
