"""Measures, month by month, how much the student's guessed measures contributed to the locked-test score of each frozen network that uses only those measures, by scoring the same frozen model on the same rows with the measures as they were and again with the measures set to the model's baseline or shifted in time, and adds a finite-difference sensitivity of each company-month's score to each measure (writes one JSON summary of aggregates, one Markdown report of the AI and one figure).

Written on 2026-12-21 by helper `general-purpose` (Claude Opus 5.5, effort xhigh), standing in for `program-writer`, at the order of the main conversation (Claude Opus 5.5), 2026-12-21; method chosen by the main conversation (the AI's method, not the student's). The student's question behind it: in how many months did the guessed measures have noticeable predictive value for the monthly highest and lowest price. The student's definition (constant `STUDENT_DEFINITION_OF_A_FAILURE_MONTH`): "A failure month is a month where none of the metrics I selected was a useful or highly correlated predictor of the monthly share price highest and lowest value."

The two models (roster entries of `stage6_sequenced_opening.STAGE6_ROSTER_V1`, workspace `cell46_abnormal_gated_nn`, frozen on training quadrant Q1_18 up to 2018-12, view `h1`): `fixed_8` = `cell46::joint_tw_us_primary::cell46_tanh_128` (Taiwan + US companies; inputs: the 8 measures of `feature_columns` of the stored model and their missing-value flags, nothing else), and `fixed_14` = `cell46::us_adapted_primary::cell46_tanh_128` (US-listed companies only; the 8 plus 6 more). The slot is the one of step S2_OPEN_Q4_18: quadrant Q4_18 (locked-test companies, months after 2018-12), view `h1` (the measures of a month predict the price range of the next month), company subset `tw_test_a`.

What the program does, in order (all choices are the AI's; the student has ruled on none of them):

1. Reproduction gate. Through the functions Stage 6 used: `stage6_sequenced_opening.load_recorded_lock` (roster lock chain, ledger rows, constants), `verify_stored_model_artifact_hashes` and `load_and_verify_stored_model` (stored model file SHA-256; training rows re-attached through `stage6_model_adapters.load_training_rows_for_entry`; recomputed training predictions equal to the stored ones), rows only through the ledger-gated loader `stage6_locked_test.load_authorized_stage6_quadrant_rows(paths, "Q4_18", "h1", tw_test_subset="tw_test_a")` filtered by `stage6_model_adapters.filter_rows_to_entry_market`, the pool adjustment of `stage6_sequenced_opening.load_feasible_pool_override_for_side(paths, "locked_test_company")`, and the scoring call `stage6_model_adapters.score_entry_on_rows` with the arguments of `stage6_sequenced_opening.score_entry_on_evaluation_set` (eval label Q4_18, option3b None, result id `<entry>::train_to_2018-12`, the entry's complexity rank, not a refit). The Cell 46 adapter does not pass causal context rows to the workspace, so none are loaded. Per head (`het_locked_d4c_uses_lag1_w_in_scale_only` = setting 1, `homo_no_lag` = setting 2) the overall score, both reference scores and every month of `month_series` (masked as the tracked summary masks it: `stage6_sequenced_opening.mask_month_series`, values of months with fewer than `SUMMARY_MIN_COMPANIES_PER_MONTH` = 5 companies removed) are compared with the saved S2 summary at absolute tolerance `REPRODUCTION_TOLERANCE` = 1e-9 (the saved summary holds full-precision JSON floats, not rounded values), and `n_rows`, `n_companies` and `entity_universe_sha256` exactly. Then the program's own prediction path (below) must give, with no intervention, exactly the bytes of `predict_frozen_cell46_model_on_rows`; its per-row densities aggregated by its own monthly aggregation must give the Stage 6 month series and overall score; and its call of the scoring engine `stage6_locked_test.score_frozen_predictions_stage6` must give the Stage 6 overall scores. The first difference stops the program: exit code 3, one line `REFUSED reproduction_mismatch first_difference=<label>`, nothing written. The code manifest of the roster lock is compared with the files on disk and the changed files are listed in the JSON (new files such as this program change it; the gate above is what decides).

2. Per company-month log10 predictive density of the observed (m, w), per head, from `core.stage5_nonlinear_mitigation_diagnostics.score_option2a_predictions_both_scales` called with exactly the arguments `score_frozen_predictions_stage6` gives it (`het_joint_log10` for setting 1, `homo_joint_log10` for setting 2; the scale covariates of `stage6_locked_test.build_frozen_scale_covariate_matrices` on the calibration rows of the frozen model). Company weights: Option 3a, `core.scoring.compute_realized_stratum_ipw_weights(..., side, weight_basis="train", feasible_pool_overrides=<pool adjustment>)`, w = 1 / (1 / ipw weight) as in the engine. Monthly aggregation as `month_series` is formed (`stage6_locked_test._build_month_series_index` and `_month_series_ipw_scores`): rows grouped by (calendar month of `buy_month`, company), mean of the rows of a pair, weighted mean over the companies of the month with their Option 3a weights renormalised inside the month. A month with fewer than 5 companies gets no value and is not counted (the floor of the tracked summaries).

3. Interventions on the fixed measures only; the weights, the gate thresholds, the spread head, every other column and every row stay as they are. The model standardises each measure in `prepare_locked_fold_feature_matrices` of the workspace: an economy-level measure becomes the within-economy z-score z = (x - mean_W5(economy)) / sd_W5(economy) (the frozen W5_2004 window statistics of `win_prep`); `home_m2_12m_pct` and every company-level measure then pass through `robust_softsign` followed by a z-score on the training rows; the network input is that last value (`X_metrics`), the abnormal-value gate input is the value before the softsign (`X_tail_z`: z, or for a company-level measure the robust z (x - median_train) / (IQR_train / 1.3489795003920134)), and a missing value is the network input 0 with a missing flag 1 (where the model has a flag).
   a. `all_at_baseline`: every fixed measure observed in every row at the centre of the model's standardisation: network input exactly 0, gate input exactly 0, observed, missing flag 0. For the 6 economy-level measures other than `home_m2_12m_pct` the two centres are one raw value (the economy's W5 mean); for `home_m2_12m_pct` and the company-level measures they are two different raw values (network input 0 is the training mean of the transformed values, gate input 0 the W5 mean or the training median), so the baseline is a point of the model's standardised inputs; the JSON gives, per measure, the gate input at which the network input of the training rows crosses 0 (linear interpolation) and whether its magnitude lies below the gate's threshold, in which case the gate state is the same under both readings. A missing value is replaced too: missingness carries information through the flags and the gate, and the baseline removes it. For `fixed_8`, whose only inputs are the measures and their flags, `all_at_baseline` makes every prediction the same.
   b. `one_at_baseline:<measure>`: that measure at baseline as in a, the others as they were (8 runs for `fixed_8`, 14 for `fixed_14`).
   c. `placebo_shift:<k>`, k in `PLACEBO_SHIFTS_MONTHS` = (12, 24, 36, 48, 60, 72, 84): every fixed measure replaced by its value k calendar months earlier, circularly over the evaluation months. Economy-level measures (those of the macro panel: the 7 economy measures and `us_rdpi_12m_pct`): a table month -> value per home economy (`home_economy_iso2`, falling back to `jurisdiction_exchange`, the key the model uses) is built from the evaluation rows, and the program refuses (exit 3, label `economy_values_disagree:<measure>:<count>`) when two rows of one economy and month hold different values (a missing value and a number count as different); the circle is the calendar span from the first to the last evaluation month, so the source of month t is the month (t - k) taken modulo the length of the span; a source economy-month without an evaluation row gives a missing value (counted in the JSON). Company-level measures (`share_issuance_12m` and the 6 company measures of `fixed_14`): the rows of each company are sorted by month (then sell month) and the value at position p is replaced by the value at position (p - k) modulo the company's number of rows, so a company with gaps is shifted by position, not by calendar; a company whose number of rows divides k keeps its values (counted in the JSON).

4. Per month t and head, for each intervention, with d_i = log10 density(real) - log10 density(intervention) of company i (mean over the rows of the pair) and w_i its Option 3a weight: Delta_t = sum w_i d_i / sum w_i; SE_t = sqrt(n / (n - 1) * sum w_i^2 (d_i - Delta_t)^2) / sum w_i with n the companies of the month; df = Kish effective number (sum w)^2 / sum w^2 minus 1; one-sided p for Delta_t > 0 from Student-t (`scipy.stats.t.sf(Delta_t / SE_t, df)`; no p when n < 2, SE_t = 0 or df <= 0). Counts per head: months with Delta_t > 0; months with p < 0.05; months passing Benjamini-Hochberg at 5% over the counted months (exact `fractions.Fraction` comparisons); months in which the real measures beat all 7 placebo shifts (Delta_t > 0 for every shift); months in which at least one `one_at_baseline` Delta_t^(j) has p < 0.05, unadjusted and with Benjamini-Hochberg over months x measures. Reading "useful" in the student's definition as this gain, the failure months are the counted months in which no single measure has such a p (the complement). Totals over all months with the overall weighting (company means over all rows, Option 3a weights): Delta, SE, df and p by the same formulas, checked against the difference of the overall scores that the engine gives for the real and the intervened predictions (absolute tolerance 1e-9). "Highly correlated", per month: the Spearman correlation (unweighted, two-sided p of `scipy.stats.spearmanr`) of each company-level measure with m and with w across the companies of the month (pair means); an economy-level measure is "not defined within a month: one value per home economy", reported with the number of distinct values in the month.

5. Sensitivity complement (not an attribution): central finite difference (f(x + h s) - f(x - h s)) / (2 h) of each company-month's log10 density with respect to each fixed measure, in standardised units of the gate input (s = the economy's W5 standard deviation for an economy-level measure, the training robust scale IQR / 1.3489795003920134 for a company-level measure, so z moves by h), at h in `FD_STEPS` = (0.01, 0.1), through the whole model path (rows with an unobserved value are left out). Per month, measure, h and head: the weighted mean signed and the weighted mean absolute derivative, the measure with the largest weighted mean absolute derivative; per month, measure and h: the share of company-months whose gate state differs between x + h s and x - h s (the gate is a step function; its gradient is 0 almost everywhere).

6. `fixed_14` the same, on its own rows (US-listed companies of the slot), with its own reproduction gate, reported separately. A model whose predictions on the evaluation rows have a standard deviation below `CONSTANT_PREDICTION_SD_TOL` for both outputs is flagged as a constant predictor; its counts are not a test of the measures.

7. Labels: every unadjusted result is "Exploratory signal (unadjusted)"; a slot whose Kish effective number of companies is below 30 carries "not established for the frame"; the label "Gain shown" is never used.

Outputs (privacy: aggregates only; never an `entity_id`, ticker, symbol, price or row-level value, no home path; `core.calibration_diagnostics.assert_no_private_identifiers`, a scan for home paths, for forbidden key names and for lists longer than `MAX_SUMMARY_LIST_ITEMS` run before anything is written): the JSON `Data pipeline/Replication snapshots/stage6_measure_attribution_by_month_summary.json`, the Markdown report `Data analysis/Stage6_Measure_Attribution_by_Month_Report_by_Claude.md` (an AI report, not the student's write-up; it ends with a paragraph offered for the write-up) and the figure `Writeup_figures/figure_3_monthly_gain_of_the_guessed_measures_over_their_baseline.png` (unless `--no-figures`).

Command line (from the project folder; Python 3.14 with `-I -B`): `PAI_REQUIRE_SCIENTIFIC_STACK=1 python -I -B "Data pipeline/stages/stage6_measure_attribution_by_month.py"`; `--overwrite` replaces existing outputs (without it the program refuses before computing anything when any output exists); `--no-figures`; `--check` recomputes and compares with the existing outputs, writing nothing; `--compare-with-writeup FILE` reads only the saved JSON and prints whether the offered paragraph occurs verbatim in FILE (labels only, writes nothing); `--entries fixed_8,fixed_14`; path flags `--repo-root`, `--s2-summary`, `--out-json`, `--out-report`, `--figures-dir`. Exit codes: 0 done; 1 `--check` found a difference, or an input is missing; 2 outputs exist and `--overwrite` was not given; 3 reproduction gate, a refusal of the data checks, or a refusal of the pipeline's lock and model checks (`LockViolationError`); 4 the scientific stack (numpy, scipy) is missing (fail-closed, as `PAI_REQUIRE_SCIENTIFIC_STACK=1` requires); 5 an internal consistency check failed.

Bounds: at most `MAX_EVAL_ROWS` evaluation rows; interventions run one after another and keep only per-pair and per-month arrays; the summary JSON read by `--compare-with-writeup` is at most `MAX_INPUT_BYTES`. Functions that compute are pure; the disk, the clock, `sys.path` and matplotlib are touched only in `ensure_import_paths`, `default_backend`, the loaders `load_*_as_stage6`, `read_bounded`, `render_figure` and `main`.
"""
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

STAGES_DIR = Path(__file__).resolve().parent
PIPELINE_DIR = STAGES_DIR.parent
PROJECT_DIR = PIPELINE_DIR.parent
DATA_ANALYSIS_DIR = PROJECT_DIR / "Data analysis"
WORKSPACE = "cell46_abnormal_gated_nn"

PRIMARY_HEAD = "het_locked_d4c_uses_lag1_w_in_scale_only"
COMPANION_HEAD = "homo_no_lag"
HEADS = (PRIMARY_HEAD, COMPANION_HEAD)
HEAD_ROW_DENSITY_KEY = {PRIMARY_HEAD: "het_joint_log10", COMPANION_HEAD: "homo_joint_log10"}
HEAD_SETTING = {PRIMARY_HEAD: "setting 1", COMPANION_HEAD: "setting 2"}
HEAD_PLAIN = {
    PRIMARY_HEAD: "the primary spread model, whose spread also uses last month's price range and the company's size (price-derived inputs)",
    COMPANION_HEAD: "a constant spread, which uses no price information",
}
FIXED8 = "cell46::joint_tw_us_primary::cell46_tanh_128"
FIXED14 = "cell46::us_adapted_primary::cell46_tanh_128"
ENTRY_ROLES = (("fixed_8", FIXED8), ("fixed_14", FIXED14))
ENTRY_PLAIN = {
    "fixed_8": "the student's network with the %d fixed measures (Taiwan and US listings)",
    "fixed_14": "the student's network with the %d fixed measures (US listings only)",
}
STEP_ID = "S2_OPEN_Q4_18"
QUADRANT = "Q4_18"
VIEW = "h1"
SUBSET = "tw_test_a"
SIDE = "locked_test_company"
TRAIN_CUTOFF = "2018-12"
TRAIN_QUADRANT = "Q1_18"
PLACEBO_SHIFTS_MONTHS = (12, 24, 36, 48, 60, 72, 84)
FD_STEPS = (0.01, 0.1)
ALPHA_ONE_SIDED = 0.05
ALPHA_SPEARMAN_TWO_SIDED = 0.05
FDR_LEVEL = Fraction(1, 20)
REPRODUCTION_TOLERANCE = 1e-9
CONSISTENCY_TOLERANCE = 1e-9
N_EFF_MIN_FOR_FRAME = 30.0
CONSTANT_PREDICTION_SD_TOL = 1e-6
ENGINE_SEED = 20261220
MAX_EVAL_ROWS = 120_000
MAX_INPUT_BYTES = 64 * 1024 * 1024
MAX_SUMMARY_LIST_ITEMS = 400
SUPPORTED_TOPOLOGIES = ("cell46_tanh_128",)
LABEL_UNADJUSTED = "Exploratory signal (unadjusted)"
LABEL_FRAME = "not established for the frame"
LABEL_FRAME_OK = "established"
FORBIDDEN_LABEL = "Gain shown"
STUDENT_DEFINITION_OF_A_FAILURE_MONTH = "A failure month is a month where none of the metrics I selected was a useful or highly correlated predictor of the monthly share price highest and lowest value."
READING_OF_USEFUL = "A measure is read as useful in a month when setting that measure alone to the model's baseline lowers the month's weighted mean log10 density with a one-sided p below 0.05 (unadjusted; a second count applies Benjamini-Hochberg at 5% over months x measures). A failure month is then a counted month in which no single measure is useful in that sense. This reading is the AI's; 'highly correlated' is reported separately (Spearman per month) and does not enter the count."
SCHEMA_VERSION = "stage6_measure_attribution_by_month_v1"
OUT_JSON_NAME = "stage6_measure_attribution_by_month_summary.json"
OUT_REPORT_NAME = "Stage6_Measure_Attribution_by_Month_Report_by_Claude.md"
FIGURE_NAME = "figure_3_monthly_gain_of_the_guessed_measures_over_their_baseline.png"
S2_SUMMARY_NAME = "stage6_sequenced_S2_OPEN_Q4_18_summary.json"
WRITEUP_SECTION_HEADING = "## Text offered for the write-up (draft of the AI, for the student to accept, change or drop)"
WRITTEN_BY = "helper `general-purpose` (Claude Opus 5.5, effort xhigh), standing in for `program-writer`, at the order of the main conversation (Claude Opus 5.5), 2026-12-21; method chosen by the main conversation (the AI's method, not the student's)"
FORBIDDEN_OUTPUT_KEYS = frozenset({"entity_id", "entity_ids", "ticker", "symbol", "primary_symbol", "all_symbols", "issuer_name", "price", "y_high", "y_low", "m_direction", "w_gap", "company_score_vec", "draw_prob_vec_3a"})
HOME_PATH_RE = re.compile(r"(?:file://|(?<![A-Za-z0-9_:/.-]))/home/[A-Za-z0-9_.-]+")
ENTITY_LIKE_RE = re.compile(r"\bE_(?:US|TW)_\d+\b")


class RefusedError(RuntimeError):
    """A refusal of the program; `label` is the text printed after `REFUSED`, `exit_code` the process exit code."""

    exit_code = 3

    def __init__(self, label):
        super().__init__(label)
        self.label = str(label)


class ReproductionMismatchError(RefusedError):
    """The reproduction gate found a difference; `label` names the first one."""

    exit_code = 3


class EconomyDisagreementError(RefusedError):
    """Two evaluation rows of one home economy and month hold different values of an economy-level measure."""

    exit_code = 3


class ScientificStackMissingError(RefusedError):
    """numpy or scipy cannot be imported (fail-closed)."""

    exit_code = 4


class ConsistencyError(RefusedError):
    """An internal consistency check of the computed results failed."""

    exit_code = 5


class OutputExistsError(RefusedError):
    """An output exists and `--overwrite` was not given."""

    exit_code = 2


# ----------------------------------------------------------------------------------------------------------------------
# Environment (the only functions that touch sys.path or import the scientific stack).
# ----------------------------------------------------------------------------------------------------------------------

def require_scientific_stack():
    """Imports numpy and scipy.stats and returns them. Raises `ScientificStackMissingError` when either is missing: the program never runs without them and never skips silently (`PAI_REQUIRE_SCIENTIFIC_STACK=1` semantics, applied whatever the environment says)."""
    try:
        import numpy as np
        from scipy import stats as sp_stats
    except ImportError as exc:
        raise ScientificStackMissingError("scientific_stack_missing numpy_or_scipy_cannot_be_imported") from exc
    return np, sp_stats


def ensure_import_paths():
    """Puts the pipeline folder, `Data analysis` and the workspace folder on `sys.path` (with `python -I` the script's folder is not on it). Side effect on `sys.path` only."""
    for d in (PIPELINE_DIR, DATA_ANALYSIS_DIR, DATA_ANALYSIS_DIR / WORKSPACE):
        s = str(d)
        if d.is_dir() and s not in sys.path:
            sys.path.insert(0, s)


def default_backend():
    """Imports the pipeline modules this program uses and returns them with the four Stage 6 loaders in one dictionary (the backend). Tests replace the loaders (`load_model`, `load_rows`, `load_override`, `score_stage6`) by doubles and keep the rest."""
    np, sp_stats = require_scientific_stack()
    ensure_import_paths()
    from core.calibration_diagnostics import assert_no_private_identifiers
    from core.paths import build_project_paths, find_repo_root
    from core.scoring import compute_realized_stratum_ipw_weights
    from core.stage5_feature_target_correlation import GLOBAL_MACRO_COLS, LOG10_POSITIVE_SCALE_COLS, NON_FEATURE_ALIGNED_COLS
    from core.stage5_hazard_mitigation_diagnostics import _parse_float_opt
    from core.stage5_locked_mitigation_and_macro_diagnostics import LOCKED_WINDOW
    from core.stage5_nonlinear_mitigation_diagnostics import score_option2a_predictions_both_scales
    from stages import stage6_locked_test as s6
    from stages import stage6_model_adapters as adapters
    from stages import stage6_sequenced_opening as seq
    from stages.stage3_align import MACRO_PANEL_COLUMNS
    ws = adapters._load_workspace_module(WORKSPACE)
    return {
        "np": np, "sp_stats": sp_stats, "ws": ws, "s6": s6, "seq": seq, "adapters": adapters,
        "option2a": score_option2a_predictions_both_scales, "ipw_weights": compute_realized_stratum_ipw_weights,
        "parse_float": _parse_float_opt, "locked_window": LOCKED_WINDOW,
        "macro_cols": frozenset(MACRO_PANEL_COLUMNS) - frozenset(NON_FEATURE_ALIGNED_COLS),
        "global_macro_cols": frozenset(GLOBAL_MACRO_COLS), "log10_cols": frozenset(LOG10_POSITIVE_SCALE_COLS),
        "assert_private": assert_no_private_identifiers,
        "mask_month_series": seq.mask_month_series, "min_companies": int(seq.SUMMARY_MIN_COMPANIES_PER_MONTH),
        "roster": tuple(seq.STAGE6_ROSTER_V1), "result_id_for": seq.result_id_for,
        "row_keys_sha256": seq.sha256_of_sorted_row_keys, "rows_content_sha256": seq.sha256_of_rows_content,
        "build_paths": build_project_paths, "find_repo_root": find_repo_root,
        "load_model": load_model_as_stage6, "load_rows": load_rows_as_stage6,
        "load_override": load_override_as_stage6, "score_stage6": score_as_stage6,
    }


# ----------------------------------------------------------------------------------------------------------------------
# The four Stage 6 loaders (the code path of step S2; tests replace them).
# ----------------------------------------------------------------------------------------------------------------------

def load_model_as_stage6(paths, b, entry):
    """Loads the frozen model of `entry` (view h1, trained to 2018-12) and verifies it as step S2 did: recorded roster lock (`load_recorded_lock`), stored-file SHA-256 (`verify_stored_model_artifact_hashes`), training rows re-attached and training predictions recomputed (`load_and_verify_stored_model`). Also lists the files of the code manifest that differ from the lock. Reads files; writes nothing."""
    seq, adapters = b["seq"], b["adapters"]
    lock = seq.load_recorded_lock(paths)
    fps = [fp for fp in lock["doc"]["model_fingerprints"] if fp["entry_key"] == entry["entry_key"] and fp["view"] == VIEW and fp["train_cutoff_month"] == TRAIN_CUTOFF]
    if len(fps) != 1:
        raise ReproductionMismatchError(f"fingerprint_count_{len(fps)}_for_{entry['entry_key']}")
    fp = fps[0]
    seq.verify_stored_model_artifact_hashes(paths, [fp])
    model, verification = seq.load_and_verify_stored_model(paths, adapters, entry, VIEW, fp, train_quadrant=TRAIN_QUADRANT)
    changed = seq.diff_code_manifests(lock["doc"]["code_manifest"], seq.build_code_manifest(paths, adapters))
    return {
        "model": model, "verification": verification, "artifact_sha256": fp["artifact_sha256"],
        "roster_lock_sha256": lock["sha256"], "roster_lock_version": lock["version"],
        "code_manifest_files_changed_since_lock": list(changed),
    }


def load_rows_as_stage6(paths, b, entry):
    """Loads the evaluation rows of the slot through the ledger-gated loader of Stage 6 and keeps the entry's market. Returns (rows, entity master rows)."""
    rows, em = b["s6"].load_authorized_stage6_quadrant_rows(paths, QUADRANT, VIEW, tw_test_subset=SUBSET)
    return b["adapters"].filter_rows_to_entry_market(entry, rows), em


def load_override_as_stage6(paths, b):
    """Returns the pre-registered Option 3a pool adjustment of the locked-test side, as step S2 loaded it."""
    return b["seq"].load_feasible_pool_override_for_side(paths, SIDE)


def score_as_stage6(b, entry, model, rows, entity_master_rows, override):
    """Scores the stored model on the rows through the adapter with the arguments of `score_entry_on_evaluation_set` in step S2 (the Cell 46 adapter forwards no causal context rows, so an empty list is passed). Returns the result dictionary of the scoring engine."""
    return b["adapters"].score_entry_on_rows(
        entry, model, rows, entity_master_rows,
        causal_context_rows=[], eval_label=QUADRANT, view_key=VIEW, feasible_pool_overrides=override, option3b_overrides=None,
        tw_test_subset=SUBSET, result_entry_id=b["result_id_for"](entry["entry_key"], TRAIN_CUTOFF),
        complexity_rank=int(entry["complexity_rank"]), is_refit_variant=False,
    )


# ----------------------------------------------------------------------------------------------------------------------
# Small pure helpers.
# ----------------------------------------------------------------------------------------------------------------------

def json_safe(node):
    """Returns a copy that `json.dumps(allow_nan=False)` accepts: numpy values become Python values, tuples lists, a float that is not finite None. Pure."""
    if isinstance(node, dict):
        return {str(k): json_safe(v) for k, v in node.items()}
    if isinstance(node, (list, tuple)):
        return [json_safe(v) for v in node]
    if isinstance(node, bool) or node is None or isinstance(node, str):
        return node
    if isinstance(node, int):
        return int(node)
    if isinstance(node, float):
        return node if math.isfinite(node) else None
    if hasattr(node, "tolist") and callable(node.tolist):
        return json_safe(node.tolist())
    if hasattr(node, "item") and callable(node.item):
        return json_safe(node.item())
    raise ValueError(f"Value of type {type(node).__name__} cannot be written as JSON")


def canonical_json(obj):
    """Deterministic JSON text (sorted keys, indent 1, trailing newline). Pure."""
    return json.dumps(obj, sort_keys=True, indent=1, ensure_ascii=False, allow_nan=False) + "\n"


def month_to_int(text):
    """'YYYY-MM' -> 12 * year + month - 1. Pure."""
    y, m = str(text).split("-")[:2]
    return int(y) * 12 + int(m) - 1


def int_to_month(value):
    """Inverse of `month_to_int`. Pure."""
    return "%04d-%02d" % (int(value) // 12, int(value) % 12 + 1)


def calendar_span(months):
    """All calendar months from the first to the last of `months`, in order. Pure."""
    ints = [month_to_int(m) for m in months]
    return [int_to_month(i) for i in range(min(ints), max(ints) + 1)]


def month_of_row(row, view_key=VIEW):
    """The month key of the scoring engine: `month` for `tier1`, `buy_month` for `h1`. Pure."""
    return str(row["month"] if view_key == "tier1" else row["buy_month"])


def economy_of_row(row):
    """The home-economy key the model uses for within-economy z-scores: `home_economy_iso2`, else `jurisdiction_exchange`. Pure."""
    return str(row.get("home_economy_iso2") or row.get("jurisdiction_exchange") or "").strip()


def sanitize_label(text, max_chars=240):
    """A refusal label safe to print: entity-like identifiers and home paths replaced, whitespace replaced by '_', at most `max_chars` characters. Pure."""
    s = ENTITY_LIKE_RE.sub("<entity>", str(text))
    s = re.sub(r"/home/[^\s'\"]*", "<path>", s)
    s = re.sub(r"\s+", "_", s.strip())
    return s[: int(max_chars)]


def frame_label(kish_n):
    """'not established for the frame' below 30 effective companies, else 'established'. Pure."""
    return LABEL_FRAME if (kish_n is None or float(kish_n) < N_EFF_MIN_FOR_FRAME) else LABEL_FRAME_OK


def classify_measures(model, b):
    """Returns {measure: 'economy_level' | 'company_level'} for the model's `feature_columns`: a column of the macro panel is economy-level (one value per home economy and month), any other column company-level. Refuses global macro columns, the log10-scaled columns and `earnings_yield` (other transforms this program does not reproduce) and a mismatch with the model's `within_macro_cols`. Pure."""
    out = {}
    for col in model["feature_columns"]:
        if col in b["global_macro_cols"] or col in b["log10_cols"] or col == "earnings_yield":
            raise RefusedError(f"unsupported_measure_transform:{col}")
        out[col] = "economy_level" if col in b["macro_cols"] else "company_level"
    within = model.get("within_macro_cols")
    if within is not None and sorted(within) != sorted(c for c, k in out.items() if k == "economy_level"):
        raise RefusedError("within_macro_cols_differ_from_classification")
    return out


# ----------------------------------------------------------------------------------------------------------------------
# Row-level interventions (pure: new row dictionaries, input rows untouched, order kept).
# ----------------------------------------------------------------------------------------------------------------------

def build_economy_month_tables(rows, measures, parse_float, view_key=VIEW):
    """Returns {measure: {economy: {month: value or None}}} from the evaluation rows. Raises `EconomyDisagreementError` with the first measure (in the given order) and its number of disagreeing rows when two rows of one economy and month hold different parsed values (a missing value and a number count as different). Pure."""
    tables = {m: {} for m in measures}
    disagree = {m: 0 for m in measures}
    for r in rows:
        eco = economy_of_row(r)
        mo = month_of_row(r, view_key)
        for m in measures:
            v = parse_float(r.get(m))
            cell = tables[m].setdefault(eco, {})
            if mo in cell:
                if cell[mo] != v:
                    disagree[m] += 1
            else:
                cell[mo] = v
    for m in measures:
        if disagree[m]:
            raise EconomyDisagreementError(f"economy_values_disagree:{m}:{disagree[m]}")
    return tables


def company_position_sources(rows, k, view_key=VIEW):
    """For each row, the index of the row whose company-level values it takes under a shift by `k` positions: the rows of each company sorted by (month, sell month, index), position p takes position (p - k) mod n. Returns (list of source indices, number of companies whose n divides k, number of companies). Pure."""
    by_company = {}
    for i, r in enumerate(rows):
        by_company.setdefault(str(r["entity_id"]), []).append(i)
    src = [None] * len(rows)
    unshifted = 0
    for idxs in by_company.values():
        idxs.sort(key=lambda i: (month_of_row(rows[i], view_key), str(rows[i].get("sell_month") or ""), i))
        n = len(idxs)
        if k % n == 0:
            unshifted += 1
        for p, i in enumerate(idxs):
            src[i] = idxs[(p - k) % n]
    return src, unshifted, len(by_company)


def placebo_shift_rows(rows, measure_kind, k, parse_float, view_key=VIEW):
    """Returns (new rows, diagnostics) with every fixed measure replaced by its value `k` months earlier, circularly: economy-level measures by calendar month from the per-economy tables (the circle is the calendar span of the evaluation months; a source economy-month without a row gives a missing value, written as ''; values are written as `repr(float)`, which parses back to the same float), company-level measures by position in the company's own sorted rows (the source row's text is copied). Pure."""
    econ = [m for m, kind in measure_kind.items() if kind == "economy_level"]
    comp = [m for m, kind in measure_kind.items() if kind == "company_level"]
    tables = build_economy_month_tables(rows, econ, parse_float, view_key) if econ else {}
    span = calendar_span([month_of_row(r, view_key) for r in rows])
    pos = {m: i for i, m in enumerate(span)}
    n_span = len(span)
    src, unshifted, n_companies = company_position_sources(rows, k, view_key) if comp else ([None] * len(rows), 0, len({str(r["entity_id"]) for r in rows}))
    out = []
    missing_before = missing_after = 0
    for i, r in enumerate(rows):
        nr = dict(r)
        source_month = span[(pos[month_of_row(r, view_key)] - int(k)) % n_span]
        eco = economy_of_row(r)
        for m in econ:
            v = tables[m].get(eco, {}).get(source_month)
            missing_before += parse_float(r.get(m)) is None
            missing_after += v is None
            nr[m] = "" if v is None else repr(float(v))
        for m in comp:
            nr[m] = rows[src[i]].get(m)
        out.append(nr)
    diag = {
        "k_months": int(k), "calendar_span_months": n_span,
        "economy_level_cells_missing_before": int(missing_before), "economy_level_cells_missing_after": int(missing_after),
        "companies_with_unshifted_company_level_values": int(unshifted) if comp else None, "companies": int(n_companies),
    }
    return out, diag


def robust_gate_scale(values, np, iqr_to_sigma):
    """The scale of the workspace's `_robust_pre_softsign_z` for one training column: IQR / `iqr_to_sigma` (numpy percentiles 25 and 75 of the finite values), else the standard deviation, else 1.0; None when fewer than 2 values are finite (the gate input is then 0 for every row). Pure."""
    a = np.asarray(values, dtype=np.float64)
    vals = a[np.isfinite(a)]
    if vals.size < 2:
        return None
    q25, q75 = np.percentile(vals, [25.0, 75.0])
    scale = float(q75 - q25) / float(iqr_to_sigma)
    if not (math.isfinite(scale) and scale > 1e-12):
        scale = float(np.std(vals))
    if not (math.isfinite(scale) and scale > 1e-12):
        scale = 1.0
    return scale


def perturbation_scales(model, rows, measure, kind, b):
    """Per evaluation row, the raw-unit size of one standardised unit of the gate input of `measure` (None where the row's value would not be standardised): economy-level, the W5 standard deviation of the row's economy (1.0 when it is below 1e-12, as the model does; None without W5 statistics); company-level, `robust_gate_scale` of the training values. Pure."""
    np = b["np"]
    if kind == "economy_level":
        w5 = (model["win_prep"].get("fixed_by_rule") or {}).get(b["locked_window"], {})
        out = []
        for r in rows:
            sp = w5.get(economy_of_row(r), {}).get(measure)
            if sp is None:
                out.append(None)
            else:
                sd = float(sp[1])
                out.append(sd if sd > 1e-12 else 1.0)
        return out
    raw_tr = [v if (v := b["parse_float"](r.get(measure))) is not None else math.nan for r in model["train_rows_ref"]]
    s = robust_gate_scale(raw_tr, np, b["ws"].IQR_TO_NORMAL_SIGMA)
    return [s] * len(rows)


def perturbed_rows(rows, measure, scales, delta, parse_float):
    """Returns rows in which `measure` is moved by `delta` standardised units (raw + delta * scale, written as `repr`); rows with a missing value or no scale are passed on unchanged (the same dictionary, never mutated). Pure."""
    out = []
    for r, s in zip(rows, scales):
        v = parse_float(r.get(measure))
        if v is None or s is None:
            out.append(r)
        else:
            nr = dict(r)
            nr[measure] = repr(float(v) + float(delta) * float(s))
            out.append(nr)
    return out


# ----------------------------------------------------------------------------------------------------------------------
# The model path (the workspace's own functions).
# ----------------------------------------------------------------------------------------------------------------------

def matrices_at_baseline(pre, measures, np):
    """Returns a copy of the evaluation matrices of `prepare_locked_fold_feature_matrices` in which every measure of `measures` is at the centre of the model's standardisation: network input (`X_metrics_te`) exactly 0, gate input (`X_tail_z_te`) exactly 0, observed (`obs_mask_te` True), missing flag `miss_<measure>` (if the model has one) 0. Refuses a measure that is not a metric of the model. Pure."""
    names = list(pre["metric_names"])
    flags = list(pre["flag_names"])
    X = np.array(pre["X_metrics_te"], dtype=np.float64, copy=True)
    T = np.array(pre["X_tail_z_te"], dtype=np.float64, copy=True)
    O = np.array(pre["obs_mask_te"], dtype=bool, copy=True)
    F = np.array(pre["X_flags_te"], dtype=np.float64, copy=True)
    for m in measures:
        if m not in names:
            raise RefusedError(f"measure_not_a_metric_of_the_model:{m}")
        j = names.index(m)
        X[:, j] = 0.0
        T[:, j] = 0.0
        O[:, j] = True
        if f"miss_{m}" in flags:
            F[:, flags.index(f"miss_{m}")] = 0.0
    out = dict(pre)
    out.update({"X_metrics_te": X, "X_tail_z_te": T, "obs_mask_te": O, "X_flags_te": F})
    return out


def predict_rows(model, rows, b, *, baseline_measures=(), keep_training=False):
    """Predicts (pred_m, pred_z) for `rows` with the frozen model through the workspace's own functions: `prepare_locked_fold_feature_matrices` with the arguments of `predict_frozen_cell46_model_on_rows`, then (optionally) `matrices_at_baseline`, then `predict_abnormal_gated_nn` with the gate input of the model's `gate_input_mode`. Returns pred_m, pred_z, the gate state per row, the network input matrix (`network_input`), the evaluation matrices and (with `keep_training`) the training matrices. Pure."""
    np, sp_stats, ws = b["np"], b["sp_stats"], b["ws"]
    if model.get("topology") not in SUPPORTED_TOPOLOGIES:
        raise RefusedError(f"unsupported_topology:{model.get('topology')}")
    pre = ws.prepare_locked_fold_feature_matrices(
        tuple(model["feature_columns"]), model["train_rows_ref"], rows,
        win_prep=model["win_prep"], global_series_by_col=model["global_series_by_col"], cutoff_month=model["cutoff_month"],
        pooled_cross_market=model["pooled_cross_market"], np=np, sp_stats=sp_stats,
    )
    if baseline_measures:
        pre = matrices_at_baseline(pre, baseline_measures, np)
    x_tail = pre["X_tail_z_te"] if model.get("gate_input_mode", "pre_softsign_z") == "pre_softsign_z" else pre["X_metrics_te"]
    pr = ws.predict_abnormal_gated_nn(
        model["fit_obj"], pre["X_metrics_te"], pre["obs_mask_te"],
        X_tail=x_tail, X_flags=pre["X_flags_te"], ne_skip=pre["ne_skip_te"], np=np, sp_stats=sp_stats,
    )
    out = {
        "pred_m": np.asarray(pr["pred_m"], dtype=np.float64), "pred_z": np.asarray(pr["pred_z"], dtype=np.float64),
        "gate": np.asarray(pr["gate"]["row_triggered"], dtype=bool), "network_input": pr["cache"]["X_in"],
        "metric_names": tuple(pre["metric_names"]), "flag_names": tuple(pre["flag_names"]),
        "X_metrics_te": pre["X_metrics_te"], "X_tail_z_te": pre["X_tail_z_te"], "obs_mask_te": pre["obs_mask_te"],
    }
    if keep_training:
        out.update({"X_metrics_tr": pre["X_metrics_tr"], "X_tail_z_tr": pre["X_tail_z_tr"], "obs_mask_tr": pre["obs_mask_tr"]})
    return out


def scale_context(model, rows, b):
    """The inputs of the densities that no intervention changes: the scale covariate matrices of `build_frozen_scale_covariate_matrices` on the model's calibration rows and the evaluation rows, and the observed m and w of the rows. Pure."""
    np = b["np"]
    s_d4c_cal, s_d4c_te, s_mcap_cal, s_mcap_te = b["s6"].build_frozen_scale_covariate_matrices(model.get("cal_rows_ref", model["train_rows_ref"]), rows, np, b["sp_stats"])
    return {
        "S_d4c_cal": s_d4c_cal, "S_d4c_te": s_d4c_te, "S_mcap_cal": s_mcap_cal, "S_mcap_te": s_mcap_te,
        "m_te": np.array([float(r["m_direction"]) for r in rows], dtype=np.float64),
        "w_te": np.array([float(r["w_gap"]) for r in rows], dtype=np.float64),
    }


def row_densities(model, ctx, pred_m, pred_z, b):
    """Per-row joint log10 density of the observed (m, w) per head, from `score_option2a_predictions_both_scales` with the arguments `score_frozen_predictions_stage6` passes for its model scores. Refuses non-finite predictions as the engine does. Pure."""
    np = b["np"]
    pm = np.asarray(pred_m, dtype=np.float64).ravel()
    pz = np.asarray(pred_z, dtype=np.float64).ravel()
    if not (np.all(np.isfinite(pm)) and np.all(np.isfinite(pz))):
        raise ConsistencyError("non_finite_predictions")
    sc = b["option2a"](
        model["cal_r_m"], model["cal_r_z_pos"], ctx["S_d4c_cal"], np.asarray(model["cal_pos_mask"], dtype=bool).ravel(),
        np.asarray(model["cal_w_tr"], dtype=np.float64).ravel(), pm, pz, ctx["S_d4c_te"], ctx["m_te"], ctx["w_te"],
        fixed_m_df=float(model["fixed_m_df"]), np=np, sp_stats=b["sp_stats"],
    )
    return {head: np.asarray(sc[HEAD_ROW_DENSITY_KEY[head]], dtype=np.float64) for head in HEADS}


def engine_scores(model, rows, em, override, pred, ctx, b, entry):
    """Overall scores of the Stage 6 engine `score_frozen_predictions_stage6` for given predictions, with the arguments `score_frozen_cell46_model_on_rows` passes (no PAI diagnostics; they do not enter the scale heads). Returns {head: {"ipw_score_option3a", "month_series_ipw_score"}} and the engine's Kish number. Pure."""
    ws = b["ws"]
    n_par = int(model["fit_obj"].get("n_params", 0))
    res = b["s6"].score_frozen_predictions_stage6(
        entry_id=b["result_id_for"](entry["entry_key"], TRAIN_CUTOFF), model_id=ws.MODEL_ID, topology=model["topology"],
        complexity_rank=int(entry["complexity_rank"]), n_params=n_par, df_eff=float(n_par), feature_names=tuple(model["feature_columns"]),
        train_cutoff_month=model["cutoff_month"], eval_quadrant=QUADRANT, view_key=VIEW, eval_rows=rows, entity_master_rows=em,
        pred_m=pred["pred_m"], pred_z=pred["pred_z"], cal_r_m=model["cal_r_m"], cal_r_z_pos=model["cal_r_z_pos"],
        cal_pos_mask=model["cal_pos_mask"], cal_w_tr=model["cal_w_tr"], cal_m_tr=model["cal_m_tr"], fixed_m_df=model["fixed_m_df"],
        S_d4c_cal=ctx["S_d4c_cal"], S_d4c_te=ctx["S_d4c_te"], S_mcap_cal=ctx["S_mcap_cal"], S_mcap_te=ctx["S_mcap_te"],
        feasible_pool_overrides=override, option3b_overrides=None, X_metrics_te=pred["X_tail_z_te"], obs_mask_te=pred["obs_mask_te"],
        macro_cols_set=set(b["macro_cols"]), is_refit_variant=False, include_pai_diagnostics=False, tw_test_subset=SUBSET, seed=ENGINE_SEED,
    )
    if res.get("status") != "ok":
        raise ConsistencyError(f"engine_status_{res.get('status')}")
    return {
        "heads": {h: {"ipw_score_option3a": float(res["scale_heads"][h]["ipw_score_option3a"]), "month_series_ipw_score": list(res["scale_heads"][h]["month_series"]["ipw_score"])} for h in HEADS},
        "n_eff_kish_3a": float(res["n_eff_kish_3a"]),
    }


# ----------------------------------------------------------------------------------------------------------------------
# Weights and the monthly aggregation (the construction of `month_series`).
# ----------------------------------------------------------------------------------------------------------------------

def company_weights(rows, em, override, b):
    """Option 3a company weights as the engine computes them: (sorted company ids, numpy array w = 1 / (1 / ipw weight), side). Refuses mixed or unknown sides. Pure."""
    np = b["np"]
    cos_sorted = sorted({str(r["entity_id"]) for r in rows})
    em_by_id = {str(r["entity_id"]): r for r in em}
    sides = {em_by_id[c]["side"] for c in cos_sorted if c in em_by_id}
    if len(sides) != 1:
        raise RefusedError("mixed_or_unknown_entity_sides")
    side = next(iter(sides))
    ipw = b["ipw_weights"](cos_sorted, em, side=side, weight_basis="train", feasible_pool_overrides=override)
    dp = {c: 1.0 / float(ipw["ipw_weight_by_company"][c]) for c in cos_sorted}
    return cos_sorted, np.array([1.0 / dp[c] for c in cos_sorted], dtype=np.float64), side


def build_pair_index(rows, cos_sorted, w_vec, np, view_key=VIEW):
    """The (month, company) pairs of the rows, built as `_build_month_series_index` builds them: sorted calendar months, pairs sorted by (month, company), per pair its month, company, Option 3a weight and row count; per month its weight sum, company count and slice of pairs; per row its pair and company. Memory linear in the rows. Pure."""
    co_to_idx = {c: i for i, c in enumerate(cos_sorted)}
    n_cos = len(cos_sorted)
    months = [month_of_row(r, view_key) for r in rows]
    u_months = sorted(set(months))
    m_to_idx = {m: i for i, m in enumerate(u_months)}
    row_co_idx = np.array([co_to_idx[str(r["entity_id"])] for r in rows], dtype=np.int64)
    row_month_idx = np.array([m_to_idx[m] for m in months], dtype=np.int64)
    u_pair, row_pair_idx = np.unique(row_month_idx * int(n_cos) + row_co_idx, return_inverse=True)
    row_pair_idx = np.asarray(row_pair_idx, dtype=np.int64).ravel()
    pair_month_idx = u_pair // int(n_cos)
    pair_co_idx = u_pair % int(n_cos)
    pair_weight = np.asarray(w_vec, dtype=np.float64)[pair_co_idx]
    n_m = len(u_months)
    bounds = np.searchsorted(pair_month_idx, np.arange(n_m + 1))
    return {
        "months": u_months, "row_pair_idx": row_pair_idx, "row_co_idx": row_co_idx,
        "pair_row_counts": np.bincount(row_pair_idx, minlength=int(u_pair.size)).astype(np.float64),
        "pair_month_idx": pair_month_idx, "pair_co_idx": pair_co_idx, "pair_weight": pair_weight,
        "month_weight_sums": np.bincount(pair_month_idx, weights=pair_weight, minlength=n_m),
        "month_company_counts": np.bincount(pair_month_idx, minlength=n_m).astype(np.int64),
        "month_slices": [(int(bounds[t]), int(bounds[t + 1])) for t in range(n_m)],
        "company_row_counts": np.bincount(row_co_idx, minlength=n_cos).astype(np.float64),
        "company_weights": np.asarray(w_vec, dtype=np.float64), "n_companies": n_cos,
    }


def pair_means(index, row_values, np):
    """Mean of the rows of each (month, company) pair. Pure."""
    return np.bincount(index["row_pair_idx"], weights=np.asarray(row_values, dtype=np.float64), minlength=int(index["pair_row_counts"].size)) / index["pair_row_counts"]


def pair_means_of_finite(index, row_values, np):
    """Mean of the finite row values of each pair; NaN for a pair without one. Pure."""
    v = np.asarray(row_values, dtype=np.float64)
    fin = np.isfinite(v)
    n = int(index["pair_row_counts"].size)
    sums = np.bincount(index["row_pair_idx"], weights=np.where(fin, v, 0.0), minlength=n)
    cnt = np.bincount(index["row_pair_idx"], weights=fin.astype(np.float64), minlength=n)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(cnt > 0, sums / np.where(cnt > 0, cnt, 1.0), np.nan)


def month_weighted_means(index, row_values, np):
    """Per month, the Option 3a weighted mean over its companies of the pair means (weights renormalised inside the month): the value `_month_series_ipw_scores` computes. Pure."""
    pm = pair_means(index, row_values, np)
    month_sum = np.bincount(index["pair_month_idx"], weights=index["pair_weight"] * pm, minlength=len(index["months"]))
    return [float(x) for x in (month_sum / index["month_weight_sums"])]


def overall_weighted_mean(index, row_values, np):
    """The engine's overall score of a per-row vector: company means over all rows, weighted by the normalised Option 3a weights. Pure."""
    cm = np.bincount(index["row_co_idx"], weights=np.asarray(row_values, dtype=np.float64), minlength=index["n_companies"]) / index["company_row_counts"]
    w = index["company_weights"]
    wn = w / max(1e-15, float(np.sum(w)))
    return float(np.sum(wn * cm))


# ----------------------------------------------------------------------------------------------------------------------
# Statistics (pure).
# ----------------------------------------------------------------------------------------------------------------------

def weighted_paired_test(d, w, sp_stats):
    """Weighted mean of the paired differences `d` with weights `w` and its one-sided test of a mean above 0: delta = sum w d / sum w; se = sqrt(n / (n - 1) * sum w^2 (d - delta)^2) / sum w; Kish n = (sum w)^2 / sum w^2; df = Kish n - 1; p = P(T_df > delta / se). se is None for n < 2; p is None when se is None or 0 or df <= 0. Pure."""
    d = [float(x) for x in d]
    w = [float(x) for x in w]
    n = len(d)
    out = {"n": n, "delta": None, "se": None, "kish_n": None, "df": None, "p_one_sided": None}
    if n == 0:
        return out
    sw = math.fsum(w)
    delta = math.fsum(wi * di for wi, di in zip(w, d)) / sw
    kish = sw * sw / math.fsum(wi * wi for wi in w)
    out.update({"delta": delta, "kish_n": kish, "df": kish - 1.0})
    if n >= 2:
        ss = math.fsum((wi * wi) * (di - delta) ** 2 for wi, di in zip(w, d))
        se = math.sqrt(n / (n - 1.0) * ss) / sw
        out["se"] = se
        if se > 0.0 and out["df"] > 0.0:
            out["p_one_sided"] = float(sp_stats.t.sf(delta / se, out["df"]))
    return out


def interval95(delta, se, df, sp_stats):
    """Two-sided 95% Student-t interval delta +/- t(0.975, df) * se; (None, None) when it is not defined. Pure."""
    if delta is None or se is None or df is None or not df > 0.0:
        return None, None
    q = float(sp_stats.t.ppf(0.975, df))
    return delta - q * se, delta + q * se


def benjamini_hochberg_exact(p_values, level=FDR_LEVEL):
    """Benjamini-Hochberg step-up at `level` with exact `Fraction` comparisons over the p-values that are not None (the family); returns one bool per input (None -> False). The k-th smallest p (ties in input order) is compared with k * level / m. Pure."""
    fam = [(Fraction(float(p)), i) for i, p in enumerate(p_values) if p is not None]
    m = len(fam)
    out = [False] * len(p_values)
    if m == 0:
        return out
    fam.sort()
    k_max = 0
    for rank, (p, _) in enumerate(fam, start=1):
        if p <= Fraction(rank, m) * Fraction(level):
            k_max = rank
    for rank, (_, i) in enumerate(fam, start=1):
        if rank <= k_max:
            out[i] = True
    return out


def monthly_tests(index, d_pair, min_companies, sp_stats):
    """Per month of the index: `weighted_paired_test` on the pair differences of the month with the pair weights, when the month has at least `min_companies` companies (else every value None). Returns columnar lists. Pure."""
    cols = {"n_companies": [], "delta": [], "se": [], "kish_n": [], "df": [], "p_one_sided": []}
    for t, (a, z) in enumerate(index["month_slices"]):
        n = z - a
        cols["n_companies"].append(int(n))
        if n < int(min_companies):
            for k in ("delta", "se", "kish_n", "df", "p_one_sided"):
                cols[k].append(None)
            continue
        res = weighted_paired_test(d_pair[a:z].tolist(), index["pair_weight"][a:z].tolist(), sp_stats)
        for k in ("delta", "se", "kish_n", "df", "p_one_sided"):
            cols[k].append(res[k])
    return cols


def overall_test(index, d_row, np, sp_stats):
    """The totals over all months with the overall weighting: company means of the row differences over all rows, `weighted_paired_test` with the Option 3a company weights. Pure."""
    cm = np.bincount(index["row_co_idx"], weights=np.asarray(d_row, dtype=np.float64), minlength=index["n_companies"]) / index["company_row_counts"]
    return weighted_paired_test(cm.tolist(), index["company_weights"].tolist(), sp_stats)


def count_true(flags):
    """Number of True values. Pure."""
    return int(sum(1 for f in flags if f is True))


def intervention_summary(cols, *, with_interval, sp_stats):
    """Adds per-month flags (delta > 0, p < 0.05, BH at 5% over the counted months) and counts to the columnar monthly tests of one intervention; with `with_interval` also the 95% interval per month. Pure."""
    counted = [d is not None for d in cols["delta"]]
    positive = [(d is not None and d > 0.0) for d in cols["delta"]]
    p_below = [(p is not None and p < ALPHA_ONE_SIDED) for p in cols["p_one_sided"]]
    bh = benjamini_hochberg_exact([p if c else None for p, c in zip(cols["p_one_sided"], counted)])
    out = dict(cols)
    out.update({"delta_positive": positive, "p_below_0_05": p_below, "bh_5pct_over_months": bh})
    if with_interval:
        lows, highs = [], []
        for d, s, f in zip(cols["delta"], cols["se"], cols["df"]):
            lo, hi = interval95(d, s, f, sp_stats)
            lows.append(lo)
            highs.append(hi)
        out.update({"ci95_low": lows, "ci95_high": highs})
    out["counts"] = {
        "counted_months": int(sum(counted)), "months_delta_positive": count_true(positive),
        "months_p_below_0_05": count_true(p_below), "months_bh_5pct": count_true(bh),
        "counted_months_without_p": int(sum(1 for p, c in zip(cols["p_one_sided"], counted) if c and p is None)),
    }
    return out


# ----------------------------------------------------------------------------------------------------------------------
# Reproduction gate (pure comparisons).
# ----------------------------------------------------------------------------------------------------------------------

def find_saved_record(saved_s2, entry_key):
    """The one result record of the saved S2 summary for the entry and the slot (view h1, subset tw_test_a, eval label Q4_18, models trained to 2018-12, status ok). Raises `ReproductionMismatchError` otherwise. Pure."""
    recs = [r for r in (saved_s2.get("results") or []) if r.get("entry_key") == entry_key and r.get("view") == VIEW and r.get("tw_test_subset") == SUBSET and r.get("eval_label") == QUADRANT and r.get("train_cutoff_month") == TRAIN_CUTOFF]
    if len(recs) != 1 or recs[0].get("status") != "ok":
        raise ReproductionMismatchError(f"saved_record_count_{len(recs)}_or_status_not_ok")
    return recs[0]


def _float_difference(a, b, tol):
    """None when both are None or both are finite numbers within `tol`; otherwise the absolute difference (inf for a None against a number). Pure."""
    if a is None and b is None:
        return None
    if a is None or b is None:
        return math.inf
    diff = abs(float(a) - float(b))
    return None if diff <= tol else diff


def reproduction_differences(result, saved_record, mask_month_series, tol=REPRODUCTION_TOLERANCE, label_prefix=""):
    """Compares the scoring result of this run with the saved S2 record: per head the overall score and both reference scores, the masked month series (months, company counts, floor, number of masked months, and the three value lists month by month), and the result scalars n_rows, n_companies, entity_universe_sha256 exactly. Returns the list of (label, absolute difference or None) of every difference, in that order; empty when they agree. Pure."""
    diffs = []
    scal = saved_record.get("result_scalars") or {}
    for key in ("n_rows", "n_companies", "entity_universe_sha256"):
        if result.get(key) != scal.get(key):
            diffs.append((f"{label_prefix}result_scalars.{key}", None))
    for head in HEADS:
        new = (result.get("scale_heads") or {}).get(head) or {}
        old = (saved_record.get("scale_heads") or {}).get(head) or {}
        for key in ("ipw_score_option3a", "null_ref_ipw_score_option3a", "intercept_only_null_ipw_score_option3a"):
            d = _float_difference(new.get(key), old.get(key), tol)
            if d is not None:
                diffs.append((f"{label_prefix}{head}.{key}", d))
        ms_new = mask_month_series(new.get("month_series"))
        ms_old = old.get("month_series")
        if not isinstance(ms_new, dict) or not isinstance(ms_old, dict):
            diffs.append((f"{label_prefix}{head}.month_series_missing", None))
            continue
        for key in ("months", "n_companies", "min_companies_for_a_value", "n_months_with_values_removed"):
            if ms_new.get(key) != ms_old.get(key):
                diffs.append((f"{label_prefix}{head}.month_series.{key}", None))
        months = list(ms_old.get("months") or [])
        for key in ("ipw_score", "null_ref_ipw_score", "intercept_only_null_ipw_score"):
            a, c = list(ms_new.get(key) or []), list(ms_old.get(key) or [])
            if len(a) != len(c):
                diffs.append((f"{label_prefix}{head}.month_series.{key}.length", None))
                continue
            for t, (x, y) in enumerate(zip(a, c)):
                d = _float_difference(x, y, tol)
                if d is not None:
                    diffs.append((f"{label_prefix}{head}.month_series.{key}[{months[t] if t < len(months) else t}]", d))
    return diffs


# ----------------------------------------------------------------------------------------------------------------------
# Diagnostics (pure).
# ----------------------------------------------------------------------------------------------------------------------

def gate_input_at_network_zero(x_metrics_tr, x_tail_tr, obs_tr, np):
    """For one measure, the gate input at which the network input of the training rows crosses 0, by linear interpolation along the observed training rows sorted by gate input. Returns (value or None, status): 'same_value' when network and gate inputs are equal on every observed row, 'interpolated', 'not_monotone', 'outside_training_range' or 'too_few_rows'. Pure."""
    x = np.asarray(x_metrics_tr, dtype=np.float64)[np.asarray(obs_tr, dtype=bool)]
    t = np.asarray(x_tail_tr, dtype=np.float64)[np.asarray(obs_tr, dtype=bool)]
    if x.size < 2:
        return None, "too_few_rows"
    if np.array_equal(x, t):
        return 0.0, "same_value"
    order = np.lexsort((x, t))
    xs, ts = x[order], t[order]
    if np.any(np.diff(xs) < 0.0):
        return None, "not_monotone"
    if not (xs[0] <= 0.0 <= xs[-1]):
        return None, "outside_training_range"
    return float(np.interp(0.0, xs, ts)), "interpolated"


def spearman_by_month(index, rows, measure_kind, parse_float, min_companies, np, sp_stats):
    """Per month, for each company-level measure the unweighted Spearman correlation (two-sided p) of the pair means of the measure with the pair means of m and of w over the companies with a value (None when fewer than 3 or a constant); for each economy-level measure the number of distinct values in the month. Months with fewer than `min_companies` companies get None. Pure."""
    m_pair = pair_means(index, [float(r["m_direction"]) for r in rows], np)
    w_pair = pair_means(index, [float(r["w_gap"]) for r in rows], np)
    out = {}
    for measure, kind in measure_kind.items():
        x_pair = pair_means_of_finite(index, [v if (v := parse_float(r.get(measure))) is not None else math.nan for r in rows], np)
        if kind == "economy_level":
            distinct = []
            for (a, z) in index["month_slices"]:
                if z - a < int(min_companies):
                    distinct.append(None)
                    continue
                vals = x_pair[a:z]
                distinct.append(int(len({float(v) for v in vals[np.isfinite(vals)]})))
            out[measure] = {"kind": kind, "note": "not defined within a month: one value per home economy", "distinct_values_in_month": distinct}
            continue
        cols = {"n_companies_with_value": [], "rho_m": [], "p_m": [], "rho_w": [], "p_w": []}
        for (a, z) in index["month_slices"]:
            if z - a < int(min_companies):
                for k in cols:
                    cols[k].append(None)
                continue
            xs = x_pair[a:z]
            fin = np.isfinite(xs)
            cols["n_companies_with_value"].append(int(np.sum(fin)))
            for tgt, rk, pk in ((m_pair[a:z], "rho_m", "p_m"), (w_pair[a:z], "rho_w", "p_w")):
                xv, yv = xs[fin], tgt[fin]
                if xv.size < 3 or float(np.ptp(xv)) == 0.0 or float(np.ptp(yv)) == 0.0:
                    cols[rk].append(None)
                    cols[pk].append(None)
                    continue
                res = sp_stats.spearmanr(xv, yv)
                rho, p = float(res.statistic), float(res.pvalue)
                cols[rk].append(rho if math.isfinite(rho) else None)
                cols[pk].append(p if math.isfinite(p) else None)
        cols["kind"] = kind
        cols["counts"] = {
            "months_p_m_below_0_05": int(sum(1 for p in cols["p_m"] if p is not None and p < ALPHA_SPEARMAN_TWO_SIDED)),
            "months_p_w_below_0_05": int(sum(1 for p in cols["p_w"] if p is not None and p < ALPHA_SPEARMAN_TWO_SIDED)),
            "months_either_p_below_0_05": int(sum(1 for pm, pw in zip(cols["p_m"], cols["p_w"]) if (pm is not None and pm < ALPHA_SPEARMAN_TWO_SIDED) or (pw is not None and pw < ALPHA_SPEARMAN_TWO_SIDED))),
            "months_with_a_correlation": int(sum(1 for p in cols["p_m"] if p is not None)),
            "label": LABEL_UNADJUSTED,
        }
        out[measure] = cols
    return out


def finite_difference_rows(model, rows, ctx, measure, kind, step, obs_real, b):
    """Central finite differences of one measure at one step, per evaluation row, through the whole model path: the measure moved by +step and -step standardised units of its gate input (`perturbation_scales`, `perturbed_rows`), predictions by `predict_rows`, densities by `row_densities`. Returns per head the derivative of the log10 density (`density`), the derivatives of pred_m and pred_z, the gate states at the two points and the rows that count (`obs`: the measure observed by the model and a scale defined); a row that does not count carries NaN. Pure."""
    np = b["np"]
    scales = perturbation_scales(model, rows, measure, kind, b)
    obs = np.asarray(obs_real, dtype=bool) & np.array([s is not None for s in scales], dtype=bool)
    p_plus = predict_rows(model, perturbed_rows(rows, measure, scales, +float(step), b["parse_float"]), b)
    p_minus = predict_rows(model, perturbed_rows(rows, measure, scales, -float(step), b["parse_float"]), b)
    d_plus = row_densities(model, ctx, p_plus["pred_m"], p_plus["pred_z"], b)
    d_minus = row_densities(model, ctx, p_minus["pred_m"], p_minus["pred_z"], b)
    two_h = 2.0 * float(step)
    return {
        "density": {head: np.where(obs, (d_plus[head] - d_minus[head]) / two_h, np.nan) for head in HEADS},
        "pred_m": np.where(obs, (p_plus["pred_m"] - p_minus["pred_m"]) / two_h, np.nan),
        "pred_z": np.where(obs, (p_plus["pred_z"] - p_minus["pred_z"]) / two_h, np.nan),
        "gate_plus": p_plus["gate"], "gate_minus": p_minus["gate"], "obs": obs,
    }


def sensitivity_for_measure(index, fd, min_companies, np):
    """The finite-difference summaries of one measure and step from `finite_difference_rows`: per head the per-month weighted mean signed and mean absolute derivative over the companies with a counted row (pair means of the counted rows), and per month the share of company-months (pairs with a counted row) in which the gate state of at least one counted row differs between the two perturbed inputs. Pure."""
    obs = np.asarray(fd["obs"], dtype=bool)
    gate_plus, gate_minus = fd["gate_plus"], fd["gate_minus"]
    out = {"heads": {}}
    for head in HEADS:
        deriv = np.where(obs, np.asarray(fd["density"][head], dtype=np.float64), np.nan)
        dp = pair_means_of_finite(index, deriv, np)
        ap = pair_means_of_finite(index, np.abs(deriv), np)
        signed, absolute, n_with = [], [], []
        for (a, z) in index["month_slices"]:
            if z - a < int(min_companies):
                signed.append(None)
                absolute.append(None)
                n_with.append(None)
                continue
            fin = np.isfinite(dp[a:z])
            w = index["pair_weight"][a:z][fin]
            n_with.append(int(np.sum(fin)))
            if not np.any(fin):
                signed.append(None)
                absolute.append(None)
                continue
            sw = float(np.sum(w))
            signed.append(float(np.sum(w * dp[a:z][fin]) / sw))
            absolute.append(float(np.sum(w * ap[a:z][fin]) / sw))
        out["heads"][head] = {"weighted_mean_signed_derivative": signed, "weighted_mean_absolute_derivative": absolute, "companies_with_value": n_with}
    switch_row = (np.asarray(gate_plus, dtype=bool) != np.asarray(gate_minus, dtype=bool)) & obs
    n_pairs = int(index["pair_row_counts"].size)
    pair_switch = np.bincount(index["row_pair_idx"], weights=switch_row.astype(np.float64), minlength=n_pairs) > 0
    pair_obs = np.bincount(index["row_pair_idx"], weights=obs.astype(np.float64), minlength=n_pairs) > 0
    shares = []
    for (a, z) in index["month_slices"]:
        n_obs = int(np.sum(pair_obs[a:z]))
        if z - a < int(min_companies) or n_obs == 0:
            shares.append(None)
            continue
        shares.append(float(np.sum(pair_switch[a:z] & pair_obs[a:z])) / float(n_obs))
    out["gate_switch_share"] = shares
    out["gate_switch_company_months_total"] = int(np.sum(pair_switch & pair_obs))
    out["company_months_with_value_total"] = int(np.sum(pair_obs))
    return out


def constant_predictor_flag(pred_m, pred_z, np, tol=CONSTANT_PREDICTION_SD_TOL):
    """The standard deviations (ddof 0) of the two predictions over the evaluation rows and whether both lie below `tol` (a constant predictor: the measures cannot change its score in any material way). Pure."""
    sd_m, sd_z = float(np.std(np.asarray(pred_m, dtype=np.float64))), float(np.std(np.asarray(pred_z, dtype=np.float64)))
    return {"pred_m_sd_on_evaluation_rows": sd_m, "pred_z_sd_on_evaluation_rows": sd_z, "tolerance": float(tol), "is_constant_predictor": bool(sd_m < float(tol) and sd_z < float(tol))}


def largest_measure_by_month(per_measure, head, n_months):
    """Per month, the measure with the largest weighted mean absolute derivative under `head` (None when no measure has a value), and per measure the number of months it was the largest. Pure."""
    names = list(per_measure)
    largest = []
    for t in range(n_months):
        best, best_v = None, None
        for m in names:
            v = per_measure[m]["heads"][head]["weighted_mean_absolute_derivative"][t]
            if v is not None and (best_v is None or v > best_v):
                best, best_v = m, v
        largest.append(best)
    return largest, {m: int(sum(1 for x in largest if x == m)) for m in names}


# ----------------------------------------------------------------------------------------------------------------------
# The analysis of one entry.
# ----------------------------------------------------------------------------------------------------------------------

def roster_entry(b, entry_key):
    """The roster dictionary of `entry_key` from `STAGE6_ROSTER_V1`. Pure."""
    for e in b["roster"]:
        if e["entry_key"] == entry_key:
            return dict(e)
    raise RefusedError(f"entry_not_in_roster:{entry_key}")


def analyze_entry(paths, b, role, entry_key, saved_s2, *, progress=None):
    """Runs the reproduction gate, the interventions, the correlations and the sensitivity for one entry and returns its section of the summary (aggregates only). Raises `ReproductionMismatchError` at the first difference of the gate, `ConsistencyError` when a consistency check fails."""
    np, sp_stats = b["np"], b["sp_stats"]
    min_c = int(b["min_companies"])

    def note(text):
        if progress is not None:
            progress(f"{role} {text}")

    entry = roster_entry(b, entry_key)
    loaded = b["load_model"](paths, b, entry)
    model = loaded["model"]
    rows, em = b["load_rows"](paths, b, entry)
    if not rows:
        raise RefusedError(f"no_evaluation_rows:{role}")
    if len(rows) > MAX_EVAL_ROWS:
        raise RefusedError(f"more_than_{MAX_EVAL_ROWS}_evaluation_rows:{role}")
    override = b["load_override"](paths, b)
    measures = tuple(model["feature_columns"])
    kinds = classify_measures(model, b)

    # 1. Reproduction gate: the Stage 6 path against the saved S2 values.
    note("reproduction")
    result = b["score_stage6"](b, entry, model, rows, em, override)
    if not isinstance(result, dict) or result.get("status") != "ok":
        raise ReproductionMismatchError(f"{role}:stage6_result_status_not_ok")
    saved = find_saved_record(saved_s2, entry_key)
    diffs = reproduction_differences(result, saved, b["mask_month_series"], REPRODUCTION_TOLERANCE, label_prefix=f"{role}:")
    if diffs:
        raise ReproductionMismatchError(diffs[0][0])
    # The program's own path against the Stage 6 path.
    real = predict_rows(model, rows, b, keep_training=True)
    ref = b["ws"].predict_frozen_cell46_model_on_rows(model, rows)
    for key in ("pred_m", "pred_z"):
        if np.asarray(ref[key], dtype=np.float64).tobytes() != real[key].tobytes():
            raise ReproductionMismatchError(f"{role}:own_prediction_path.{key}")
    if ref.get("gate_trigger_mask") is not None and not np.array_equal(np.asarray(ref["gate_trigger_mask"], dtype=bool), real["gate"]):
        raise ReproductionMismatchError(f"{role}:own_prediction_path.gate")
    ctx = scale_context(model, rows, b)
    dens_real = row_densities(model, ctx, real["pred_m"], real["pred_z"], b)
    cos_sorted, w_vec, side = company_weights(rows, em, override, b)
    index = build_pair_index(rows, cos_sorted, w_vec, np)
    engine_real = engine_scores(model, rows, em, override, real, ctx, b, entry)
    own_check = {}
    for head in HEADS:
        st = result["scale_heads"][head]
        mine = month_weighted_means(index, dens_real[head], np)
        if list(st["month_series"]["months"]) != index["months"] or len(mine) != len(st["month_series"]["ipw_score"]):
            raise ReproductionMismatchError(f"{role}:own_aggregation.{head}.months")
        worst = 0.0
        for t, (x, y) in enumerate(zip(mine, st["month_series"]["ipw_score"])):
            d = _float_difference(x, y, REPRODUCTION_TOLERANCE)
            if d is not None:
                raise ReproductionMismatchError(f"{role}:own_aggregation.{head}.month_series.ipw_score[{index['months'][t]}]")
            worst = max(worst, abs(float(x) - float(y)))
        overall = overall_weighted_mean(index, dens_real[head], np)
        if _float_difference(overall, st["ipw_score_option3a"], REPRODUCTION_TOLERANCE) is not None:
            raise ReproductionMismatchError(f"{role}:own_aggregation.{head}.ipw_score_option3a")
        if _float_difference(engine_real["heads"][head]["ipw_score_option3a"], st["ipw_score_option3a"], REPRODUCTION_TOLERANCE) is not None:
            raise ReproductionMismatchError(f"{role}:own_engine_call.{head}.ipw_score_option3a")
        own_check[head] = {
            "max_abs_difference_month_series": worst,
            "abs_difference_overall_own_aggregation": abs(overall - float(st["ipw_score_option3a"])),
            "abs_difference_overall_own_engine_call": abs(engine_real["heads"][head]["ipw_score_option3a"] - float(st["ipw_score_option3a"])),
        }
    kish_slot = float(sum(w_vec) ** 2 / sum(float(x) * float(x) for x in w_vec))
    if abs(kish_slot - float(result["n_eff_kish_3a"])) > CONSISTENCY_TOLERANCE * max(1.0, kish_slot):
        raise ConsistencyError(f"{role}:kish_differs_from_engine")
    reproduction = {
        "passed": True, "tolerance_absolute": REPRODUCTION_TOLERANCE,
        "compared": "per head (setting 1 and setting 2): overall score, null_ref and intercept-only null scores, the masked month series (months, company counts, floor, masked months, three value lists); n_rows, n_companies, entity_universe_sha256 exactly; own prediction path bytes equal to predict_frozen_cell46_model_on_rows; own monthly aggregation and own engine call equal to the Stage 6 result",
        "saved_values_rounded": False,
        "model_verification": json_safe(loaded["verification"]),
        "own_path_differences": own_check,
        "code_manifest_files_changed_since_lock": list(loaded.get("code_manifest_files_changed_since_lock") or []),
    }

    # Interventions.
    def run_and_summarize(name, pred, *, with_interval=False):
        dens = row_densities(model, ctx, pred["pred_m"], pred["pred_z"], b)
        eng = engine_scores(model, rows, em, override, pred, ctx, b, entry)
        by_head = {}
        for head in HEADS:
            d_row = dens_real[head] - dens[head]
            cols = monthly_tests(index, pair_means(index, d_row, np), min_c, sp_stats)
            summ = intervention_summary(cols, with_interval=with_interval, sp_stats=sp_stats)
            total = overall_test(index, d_row, np, sp_stats)
            engine_diff = engine_real["heads"][head]["ipw_score_option3a"] - eng["heads"][head]["ipw_score_option3a"]
            if abs(total["delta"] - engine_diff) > CONSISTENCY_TOLERANCE:
                raise ConsistencyError(f"{role}:{name}:{head}:total_differs_from_engine_score_difference")
            total["engine_score_difference"] = engine_diff
            total["abs_difference_to_engine"] = abs(total["delta"] - engine_diff)
            summ["total_over_all_months"] = total
            by_head[head] = summ
        return by_head

    interventions = {}
    note("all_at_baseline")
    base_pred = predict_rows(model, rows, b, baseline_measures=measures)
    interventions["all_at_baseline"] = run_and_summarize("all_at_baseline", base_pred, with_interval=True)
    for m in measures:
        note(f"one_at_baseline:{m}")
        interventions[f"one_at_baseline:{m}"] = run_and_summarize(f"one_at_baseline:{m}", predict_rows(model, rows, b, baseline_measures=(m,)))
    placebo_diag = {}
    for k in PLACEBO_SHIFTS_MONTHS:
        note(f"placebo_shift:{k}")
        shifted, diag = placebo_shift_rows(rows, kinds, k, b["parse_float"])
        placebo_diag[str(k)] = diag
        interventions[f"placebo_shift:{k}"] = run_and_summarize(f"placebo_shift:{k}", predict_rows(model, shifted, b))
        del shifted

    # Counts per head.
    n_months = len(index["months"])
    heads_out = {}
    for head in HEADS:
        ab = interventions["all_at_baseline"][head]
        counted = [d is not None for d in ab["delta"]]
        beats_all, all_defined = [], []
        for t in range(n_months):
            vals = [interventions[f"placebo_shift:{k}"][head]["delta"][t] for k in PLACEBO_SHIFTS_MONTHS]
            defined = all(v is not None for v in vals)
            all_defined.append(defined)
            beats_all.append(defined and all(v > 0.0 for v in vals))
        one_p = {m: interventions[f"one_at_baseline:{m}"][head]["p_one_sided"] for m in measures}
        any_unadj = [any((one_p[m][t] is not None and one_p[m][t] < ALPHA_ONE_SIDED) for m in measures) for t in range(n_months)]
        flat = [(t, m) for t in range(n_months) for m in measures]
        bh_flat = benjamini_hochberg_exact([one_p[m][t] if counted[t] else None for t, m in flat])
        any_bh = [False] * n_months
        per_measure_bh = {m: 0 for m in measures}
        for (t, m), ok in zip(flat, bh_flat):
            if ok:
                any_bh[t] = True
                per_measure_bh[m] += 1
        n_counted = int(sum(counted))
        heads_out[head] = {
            "setting": HEAD_SETTING[head],
            "any_single_measure_p_below_0_05": any_unadj,
            "any_single_measure_bh_5pct_over_months_x_measures": any_bh,
            "real_beats_all_placebo_shifts": beats_all,
            "counts": {
                "counted_months": n_counted,
                "all_at_baseline": dict(ab["counts"]),
                "placebo": {
                    "months_real_beats_all_7_shifts": int(sum(1 for t in range(n_months) if counted[t] and beats_all[t])),
                    "counted_months_with_all_7_shifts_defined": int(sum(1 for t in range(n_months) if counted[t] and all_defined[t])),
                    "expected_months_if_real_and_shifts_were_exchangeable": (n_counted / 8.0),
                    "per_shift_months_delta_positive": {str(k): interventions[f"placebo_shift:{k}"][head]["counts"]["months_delta_positive"] for k in PLACEBO_SHIFTS_MONTHS},
                },
                "one_at_baseline": {
                    "months_with_a_measure_p_below_0_05": int(sum(1 for t in range(n_months) if counted[t] and any_unadj[t])),
                    "failure_months_unadjusted": int(sum(1 for t in range(n_months) if counted[t] and not any_unadj[t])),
                    "months_with_a_measure_bh_5pct_over_months_x_measures": int(sum(1 for t in range(n_months) if counted[t] and any_bh[t])),
                    "failure_months_bh": int(sum(1 for t in range(n_months) if counted[t] and not any_bh[t])),
                    "counted_months_in_which_no_measure_has_a_p": int(sum(1 for t in range(n_months) if counted[t] and all(one_p[m][t] is None for m in measures))),
                    "bh_family_size_month_measure_pairs": int(sum(1 for t, m in flat if counted[t] and one_p[m][t] is not None)),
                    "per_measure": {m: {
                        "months_delta_positive": interventions[f"one_at_baseline:{m}"][head]["counts"]["months_delta_positive"],
                        "months_p_below_0_05": interventions[f"one_at_baseline:{m}"][head]["counts"]["months_p_below_0_05"],
                        "months_passing_bh_over_months_x_measures": per_measure_bh[m],
                        "total_delta_over_all_months": interventions[f"one_at_baseline:{m}"][head]["total_over_all_months"]["delta"],
                    } for m in measures},
                },
                "label": LABEL_UNADJUSTED,
            },
        }

    # Baseline diagnostics.
    tau_p = float(model["fit_obj"].get("tau_p")) if model["fit_obj"].get("tau_p") is not None else None
    gaussian_gate = model["fit_obj"].get("tail_mode") == "gaussian" and tau_p is not None
    threshold = float(sp_stats.norm.isf(tau_p / 2.0)) if gaussian_gate else None
    names = list(real["metric_names"])
    base_diag = {}
    for m in measures:
        j = names.index(m)
        value, status = gate_input_at_network_zero(real["X_metrics_tr"][:, j], real["X_tail_z_tr"][:, j], real["obs_mask_tr"][:, j], np)
        base_diag[m] = {
            "kind": kinds[m],
            "evaluation_rows_with_value_unobserved_by_the_model": int(np.sum(~np.asarray(real["obs_mask_te"][:, j], dtype=bool))),
            "model_has_missing_flag": f"miss_{m}" in real["flag_names"],
            "gate_input_where_training_network_input_crosses_0": value, "status": status,
            "gate_threshold_abs_gate_input": threshold,
            "same_gate_state_under_both_readings": (None if (value is None or threshold is None) else bool(abs(value) < threshold)),
        }

    # Constant predictor flag.
    constant = constant_predictor_flag(real["pred_m"], real["pred_z"], np)

    # Spearman.
    note("spearman")
    spearman = spearman_by_month(index, rows, kinds, b["parse_float"], min_c, np, sp_stats)

    # Sensitivity.
    sens = {}
    for h in FD_STEPS:
        per_measure = {}
        for m in measures:
            note(f"finite_difference:{m}:{h}")
            fd = finite_difference_rows(model, rows, ctx, m, kinds[m], h, real["obs_mask_te"][:, names.index(m)], b)
            per_measure[m] = sensitivity_for_measure(index, fd, min_c, np)
            del fd
        largest = {}
        for head in HEADS:
            lm, counts = largest_measure_by_month(per_measure, head, n_months)
            largest[head] = {"measure_with_largest_mean_absolute_derivative": lm, "months_largest_per_measure": counts}
        sens[repr(float(h))] = {"step_standardised_units": float(h), "per_measure": per_measure, "largest": largest}

    # The per-intervention monthly columns (one value per calendar month: company counts, Delta_t, SE_t, Kish n, df, p and flags) and the totals; nothing per company.
    interventions_out = interventions
    return json_safe({
        "role": role, "entry_key": entry_key, "plain": ENTRY_PLAIN[role] % len(measures),
        "slot": {"step_id": STEP_ID, "quadrant": QUADRANT, "view": VIEW, "tw_test_subset": SUBSET, "side": side, "train_cutoff_month": TRAIN_CUTOFF},
        "measures": list(measures), "measure_kind": kinds,
        "n_rows": len(rows), "n_companies": len(cos_sorted), "months": list(index["months"]),
        "n_companies_by_month": [int(x) for x in index["month_company_counts"]],
        "min_companies_for_a_value": min_c,
        "n_eff_kish_3a": kish_slot, "frame_label": frame_label(kish_slot), "unadjusted_label": LABEL_UNADJUSTED,
        "inputs_sha256": {
            "model_artifact_sha256": loaded.get("artifact_sha256"), "roster_lock_sha256": loaded.get("roster_lock_sha256"),
            "evaluation_row_keys_sha256": b["row_keys_sha256"](rows, VIEW), "evaluation_rows_content_sha256": b["rows_content_sha256"](rows, VIEW),
        },
        "pool_adjustment_option3a": {"strata": int(len(override or {})), "sha256_of_canonical_json": hashlib.sha256(canonical_json(json_safe(override or {})).encode("utf-8")).hexdigest()},
        "reproduction": reproduction,
        "constant_predictor": constant,
        "baseline_diagnostics": base_diag,
        "placebo_diagnostics": placebo_diag,
        "heads": heads_out,
        "interventions": interventions_out,
        "spearman_by_month": spearman,
        "sensitivity": sens,
    })


# ----------------------------------------------------------------------------------------------------------------------
# The summary, privacy, the paragraph for the write-up, the report and the figure.
# ----------------------------------------------------------------------------------------------------------------------

def run_analysis(paths, b, saved_s2, saved_s2_sha256, roles, *, progress=None):
    """Analyses the entries named in `roles` (subset of 'fixed_8', 'fixed_14', in that order) and returns the summary dictionary (JSON-safe, aggregates only). Raises at the first refusal; nothing is written here."""
    entries = {}
    for role, key in ENTRY_ROLES:
        if role in roles:
            entries[role] = analyze_entry(paths, b, role, key, saved_s2, progress=progress)
    summary = {
        "schema_version": SCHEMA_VERSION,
        "written_by": WRITTEN_BY,
        "method_author": "the main conversation (Claude Opus 5.5); the AI's method, not the student's",
        "student_definition_of_a_failure_month": STUDENT_DEFINITION_OF_A_FAILURE_MONTH,
        "reading_of_useful": READING_OF_USEFUL,
        "labels": {"unadjusted": LABEL_UNADJUSTED, "frame": LABEL_FRAME},
        "constants": {
            "placebo_shifts_months": list(PLACEBO_SHIFTS_MONTHS), "finite_difference_steps_standardised_units": list(FD_STEPS),
            "alpha_one_sided": ALPHA_ONE_SIDED, "bh_fdr_level": "1/20", "reproduction_tolerance_absolute": REPRODUCTION_TOLERANCE,
            "consistency_tolerance_absolute": CONSISTENCY_TOLERANCE, "n_eff_min_for_frame": N_EFF_MIN_FOR_FRAME,
            "constant_prediction_sd_tolerance": CONSTANT_PREDICTION_SD_TOL,
        },
        "heads": {h: {"setting": HEAD_SETTING[h], "plain": HEAD_PLAIN[h]} for h in HEADS},
        "inputs_sha256": {"saved_s2_summary_sha256": saved_s2_sha256},
        "entries": entries,
    }
    summary = json.loads(canonical_json(json_safe(summary)))
    summary["writeup_paragraph"] = build_writeup_paragraph(summary)
    return summary


def privacy_problems(obj, assert_private=None):
    """Returns the list of privacy problems of an output (a summary dictionary or a text): forbidden key names, entity-like identifiers, home paths, lists longer than `MAX_SUMMARY_LIST_ITEMS`, the label 'Gain shown'; `assert_private` (the pipeline's checker) is run on dictionaries too. Pure."""
    problems = []

    def walk(node, path):
        if isinstance(node, dict):
            for k, v in node.items():
                if str(k) in FORBIDDEN_OUTPUT_KEYS:
                    problems.append(f"forbidden_key:{path}.{k}")
                walk(v, f"{path}.{k}")
        elif isinstance(node, list):
            if len(node) > MAX_SUMMARY_LIST_ITEMS:
                problems.append(f"long_list:{path}")
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]")
        elif isinstance(node, str):
            if ENTITY_LIKE_RE.search(node):
                problems.append(f"entity_like_text:{path}")
            if HOME_PATH_RE.search(node) or "/home/" in node:
                problems.append(f"home_path:{path}")
            if FORBIDDEN_LABEL in node:
                problems.append(f"forbidden_label:{path}")

    if isinstance(obj, (dict, list)):
        walk(obj, "root")
        if assert_private is not None:
            try:
                assert_private(obj)
            except Exception as exc:  # the pipeline's checker raises LockViolationError
                problems.append(f"pipeline_privacy_check:{type(exc).__name__}")
    else:
        walk(str(obj), "text")
    return problems


def _counts_of(summary, role, head):
    """The counts block of one entry and head, or None. Pure."""
    return (((summary.get("entries") or {}).get(role) or {}).get("heads") or {}).get(head, {}).get("counts")


def build_writeup_paragraph(summary):
    """One paragraph for the write-up, generated from the computed counts of the primary slot (`fixed_8`): for setting 2 and setting 1 the counted months, the months in which the measures as they were scored better than at their baseline, those with one-sided p < 0.05, those passing Benjamini-Hochberg at 5%, and the failure months under the reading of `READING_OF_USEFUL`; then (added on 2026-12-21 by the main conversation, Claude Opus 5.5 at effort max) the total over all counted months with its one-sided p-value for both settings, the caveat that a month can count as a gain by chance alignment with that month's market move, and the months in which the measures as they were beat all 7 placebo shifts against the number expected under exchangeability; ends with the sentence on scope. Returns '' when the summary holds no `fixed_8` section. Pure."""
    e = (summary.get("entries") or {}).get("fixed_8")
    if not e:
        return ""
    months = e.get("months") or []
    parts = []
    for head in (COMPANION_HEAD, PRIMARY_HEAD):
        c = _counts_of(summary, "fixed_8", head)
        ab = c["all_at_baseline"]
        ob = c["one_at_baseline"]
        parts.append((head, c["counted_months"], ab["months_delta_positive"], ab["months_p_below_0_05"], ab["months_bh_5pct"], ob["failure_months_unadjusted"]))
    (_, n2, pos2, p2, bh2, f2), (_, n1, pos1, p1, bh1, f1) = parts
    totals = [e["interventions"]["all_at_baseline"][head]["total_over_all_months"] for head in (COMPANION_HEAD, PRIMARY_HEAD)]
    placebo = [_counts_of(summary, "fixed_8", head)["placebo"] for head in (COMPANION_HEAD, PRIMARY_HEAD)]
    expected = placebo[0]["expected_months_if_real_and_shifts_were_exchangeable"]
    across = (
        "Over all counted months together, the difference between the measures as they were and the baseline was %+.5f (setting 2) and %+.5f (setting 1) log10 density per company-month, with one-sided p-values for a gain of %.2f and %.2f. "
        "A month counts as a gain when the measures raised the score across that month's companies, which can also happen by chance when the measures shift most predictions in the direction in which that month's prices happened to move; "
        "the measures as they were beat all %d versions of themselves shifted by %d to %d months in %d (setting 2) and %d (setting 1) of the counted months, against %.1f expected if the alignment with the months did not matter. "
    ) % (totals[0]["delta"], totals[1]["delta"], totals[0]["p_one_sided"], totals[1]["p_one_sided"], len(PLACEBO_SHIFTS_MONTHS), min(PLACEBO_SHIFTS_MONTHS), max(PLACEBO_SHIFTS_MONTHS), placebo[0]["months_real_beats_all_7_shifts"], placebo[1]["months_real_beats_all_7_shifts"], expected)
    kish = e.get("n_eff_kish_3a")
    frame = e.get("frame_label")
    n_meas = len(e.get("measures") or [])
    floor = e.get("min_companies_for_a_value")
    first, last = (months[0], months[-1]) if months else ("?", "?")
    scope = (
        "These counts hold for this frozen model only and are exploratory (the method was chosen after the test results were known), "
        + ("not established for the frame, because the effective number of companies (Kish) of the slot is %.1f, below 30." % kish if frame == LABEL_FRAME else "with an effective number of companies (Kish) of %.1f." % kish)
    )
    return (
        "In an exploratory re-scoring by the AI, the student's network with the %d fixed measures (frozen on data up to %s) was scored on the locked-test companies of test subset A (Taiwan and US listings), "
        "for predictions made in the months from %s to %s, once with the measures as they were and once with all %d measures set to the model's baseline (the centre of the model's own standardisation); the frozen model and the rows were the same otherwise. "
        "With a constant spread (setting 2, which uses no price information), %d calendar months had at least %d scored companies and were counted. "
        "In %d of these %d months, the measures as they were gave a higher company-weighted mean log10 probability density than the baseline; "
        "this gain had a one-sided p-value below 0.05 in %d of the %d months and passed the Benjamini-Hochberg correction at 5%% over the counted months in %d of the %d months. "
        "In %d of the %d months, no single measure set alone to its baseline lowered that density with a one-sided p-value below 0.05 (failure months, reading 'useful' as this gain). "
        "With the primary spread model (setting 1, whose spread also uses last month's price range and the company's size), the four counts were %d, %d, %d and %d of %d counted months. %s%s"
    ) % (n_meas, TRAIN_CUTOFF, first, last, n_meas, n2, floor, pos2, n2, p2, n2, bh2, n2, f2, n2, pos1, p1, bh1, f1, n1, across, scope)


def paragraph_occurs_verbatim(paragraph, text):
    """True when the paragraph (non-empty) occurs character for character in `text`. Pure."""
    return bool(paragraph) and paragraph in str(text)


def _f(x, digits=4):
    """Fixed-point text of a number, 'n/a' for None. Pure."""
    return "n/a" if x is None else ("%." + str(int(digits)) + "f") % float(x)


def _md_table(headers, rows):
    """A Markdown table. Pure."""
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join([" :- "] * len(headers)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(out)


def render_report(summary):
    """The Markdown report of the AI, generated from the summary (every number comes from it). Pure."""
    L = []
    L.append("**This report was written by an AI (Claude Opus 5.5, helper `general-purpose` standing in for `program-writer`) through the program `Data pipeline/stages/stage6_measure_attribution_by_month.py`; every number in it is generated from the program's JSON summary. It is not the student's write-up. The method is the AI's (chosen by the main conversation, Claude Opus 5.5); the student has not ruled on it.**")
    L.append("")
    L.append("# Stage 6: month-by-month contribution of the student's guessed measures to the locked-test score")
    L.append("")
    L.append("## 1. Question and reading")
    L.append("")
    L.append("The student's question: in how many months did the guessed measures have noticeable predictive value for the monthly highest and lowest share price. The student's definition, quoted: \"%s\"" % summary["student_definition_of_a_failure_month"])
    L.append("")
    L.append("Reading used here (the AI's): %s" % summary["reading_of_useful"])
    L.append("")
    L.append("## 2. Terms and units")
    L.append("")
    L.append("- `m` (direction) and `w` (width, ln(high/low)) describe a month's highest and lowest price relative to the previous close; both are dimensionless natural-log quantities. The model predicts their centre; the spread comes from a scale model (the head).")
    L.append("- Score of a company-month: the log10 of the probability density the model gave to the observed (m, w) (Student-t for m, hurdle log-normal for w). Higher is better. A difference of D in log10 density means the density was 10^D times as high.")
    L.append("- Setting 1 = head `%s`: %s. Setting 2 = head `%s`: %s. Setting 2 isolates the measures more cleanly; setting 1's spread uses price-derived inputs." % (PRIMARY_HEAD, HEAD_PLAIN[PRIMARY_HEAD], COMPANION_HEAD, HEAD_PLAIN[COMPANION_HEAD]))
    L.append("- Delta_t of an intervention: in calendar month t, the company-weighted mean (Option 3a sampling weights, renormalised in the month) of [log10 density with the measures as they were] minus [log10 density with the intervention], in log10 density per company-month. Delta_t > 0 means the measures as they were scored better.")
    L.append("- SE_t, df and p: weighted standard error sqrt(n/(n-1) sum w_i^2 (d_i - Delta_t)^2) / sum w_i over the n companies of the month; df = Kish effective number of companies minus 1; p = one-sided Student-t probability of a Delta_t this large if the true mean were 0. BH = Benjamini-Hochberg false-discovery control at 5%, computed with exact fractions.")
    floor = [int(e["min_companies_for_a_value"]) for e in summary["entries"].values()]
    L.append("- Counted month: a calendar month (the month in which the prediction is made; the predicted month is the next one) with at least %s scored companies, the floor below which the tracked Stage 6 summaries publish no monthly value." % (floor[0] if floor else "n/a"))
    L.append("")
    L.append("## 3. Method (the AI's)")
    L.append("")
    L.append("1. The frozen model of each entry is loaded and verified exactly as Stage 6 step S2 did, the rows are loaded only through the ledger-gated loader, and the Stage 6 scores are recomputed and compared with the saved S2 summary (overall score, both references, every month). The program's own prediction path, aggregation and engine call must agree with the Stage 6 path before anything else is computed.")
    L.append("2. Interventions on the fixed measures only (same frozen weights, gate thresholds, spread head and rows): `all_at_baseline` (every measure observed at the centre of the model's standardisation: network input 0, gate input 0, missing flag 0); `one_at_baseline:<measure>` (one measure so, the others as they were); `placebo_shift:<k>` (every measure replaced by its value k = 12, 24, ..., 84 months earlier, circularly: economy-level measures by calendar month from one table per home economy, company-level measures by position in the company's own months).")
    L.append("3. Per month and head: Delta_t, SE_t, df, one-sided p, BH over months; placebo comparison; one-at-a-time tests for the failure-month count; Spearman correlations of company-level measures with m and w; finite-difference sensitivity (not an attribution) and the share of company-months whose abnormal-value gate switches.")
    L.append("")
    for role in ("fixed_8", "fixed_14"):
        e = summary["entries"].get(role)
        if not e:
            continue
        L.extend(_render_entry(summary, role, e))
    L.extend(_render_limits(summary))
    L.append("")
    L.append(WRITEUP_SECTION_HEADING)
    L.append("")
    L.append(summary.get("writeup_paragraph") or "(No paragraph: the summary holds no section for the 8 fixed measures.)")
    return "\n".join(L)


def _render_entry(summary, role, e):
    """The report section of one entry. Pure."""
    L = []
    title = "4" if role == "fixed_8" else "5"
    L.append("## %s. %s (`%s`)" % (title, e["plain"][0].upper() + e["plain"][1:], e["entry_key"]))
    L.append("")
    months = e["months"]
    L.append("Set: quadrant %s (locked-test companies, months after %s), view %s (measures of a month predict the next month's range), company subset %s; %d rows (company-months) of %d companies, prediction months %s to %s (%d calendar months). Kish effective number of companies: %s; frame label: \"%s\"." % (
        e["slot"]["quadrant"], e["slot"]["train_cutoff_month"], e["slot"]["view"], e["slot"]["tw_test_subset"], e["n_rows"], e["n_companies"], months[0] if months else "?", months[-1] if months else "?", len(months), _f(e["n_eff_kish_3a"], 2), e["frame_label"]))
    L.append("")
    rep = e["reproduction"]
    L.append("Reproduction gate: passed (absolute tolerance %s; saved values not rounded). Largest own-path differences per head: %s. Code files changed since the roster lock: %d." % (
        rep["tolerance_absolute"], "; ".join("%s %s" % (HEAD_SETTING[h], _f(rep["own_path_differences"][h]["max_abs_difference_month_series"], 12)) for h in HEADS), len(rep["code_manifest_files_changed_since_lock"])))
    L.append("")
    cp = e["constant_predictor"]
    if cp["is_constant_predictor"]:
        L.append("**Constant predictor:** the predictions on the evaluation rows have standard deviations %s (m) and %s (ln w), below %s: the model does not use its inputs, so the counts below are not a test of the measures." % (_f(cp["pred_m_sd_on_evaluation_rows"], 12), _f(cp["pred_z_sd_on_evaluation_rows"], 12), cp["tolerance"]))
        L.append("")
    rows = []
    for head in HEADS:
        c = e["heads"][head]["counts"]
        ab, pl, ob = c["all_at_baseline"], c["placebo"], c["one_at_baseline"]
        tot = e["interventions"]["all_at_baseline"][head]["total_over_all_months"]
        rows.append([HEAD_SETTING[head], c["counted_months"], ab["months_delta_positive"], ab["months_p_below_0_05"], ab["months_bh_5pct"], pl["months_real_beats_all_7_shifts"], _f(pl["expected_months_if_real_and_shifts_were_exchangeable"], 1), ob["months_with_a_measure_p_below_0_05"], ob["failure_months_unadjusted"], ob["months_with_a_measure_bh_5pct_over_months_x_measures"], ob["failure_months_bh"], "%s (SE %s, p %s)" % (_f(tot["delta"], 5), _f(tot["se"], 5), _f(tot["p_one_sided"], 4))])
    L.append("Counts in calendar months of the set above (label: \"%s\"; frame: \"%s\"):" % (LABEL_UNADJUSTED, e["frame_label"]))
    L.append("")
    L.append(_md_table(["head", "counted months", "all at baseline: Delta_t > 0", "p < 0.05", "BH 5%", "real beats all 7 placebo shifts", "expected if exchangeable", "a single measure p < 0.05", "failure months (unadjusted)", "a single measure BH 5% (months x measures)", "failure months (BH)", "total over all months, log10 density per company-month"], rows))
    L.append("")
    L.append("Counted months in which no single measure had a p-value (standard error 0 or df <= 0), which count as failure months under the reading above: %s." % "; ".join("%s %d" % (HEAD_SETTING[h], e["heads"][h]["counts"]["one_at_baseline"]["counted_months_in_which_no_measure_has_a_p"]) for h in HEADS))
    L.append("")
    L.append("Per measure, one at a time at baseline (months of the counted set; total in log10 density per company-month):")
    L.append("")
    prow = []
    for m in e["measures"]:
        cells = [m, e["measure_kind"][m]]
        for head in HEADS:
            pm = e["heads"][head]["counts"]["one_at_baseline"]["per_measure"][m]
            cells.append("%d / %d / %d; total %s" % (pm["months_delta_positive"], pm["months_p_below_0_05"], pm["months_passing_bh_over_months_x_measures"], _f(pm["total_delta_over_all_months"], 5)))
        prow.append(cells)
    L.append(_md_table(["measure", "kind", "setting 1: Delta_t > 0 / p < 0.05 / BH", "setting 2: Delta_t > 0 / p < 0.05 / BH"], prow))
    L.append("")
    srows = []
    for m, sp in e["spearman_by_month"].items():
        if sp.get("kind") == "economy_level":
            vals = [v for v in sp["distinct_values_in_month"] if v is not None]
            srows.append([m, "not defined within a month: one value per home economy", "distinct values per month: %s to %s" % (min(vals) if vals else "n/a", max(vals) if vals else "n/a")])
        else:
            c = sp["counts"]
            srows.append([m, "%d months with a correlation" % c["months_with_a_correlation"], "two-sided p < 0.05 with m: %d months; with w: %d months; either: %d months (%s)" % (c["months_p_m_below_0_05"], c["months_p_w_below_0_05"], c["months_either_p_below_0_05"], c["label"])])
    L.append("\"Highly correlated\": Spearman correlation per month across the month's companies (unweighted):")
    L.append("")
    L.append(_md_table(["measure", "within-month correlation", "months"], srows))
    L.append("")
    L.append("Sensitivity (finite differences, not an attribution; derivative of log10 density per standardised unit of the gate input; months in which the measure had the largest weighted mean absolute derivative; gate switches as company-months with a switch / company-months with a value):")
    L.append("")
    trows = []
    for key, sv in e["sensitivity"].items():
        for m in e["measures"]:
            pm = sv["per_measure"][m]
            trows.append([sv["step_standardised_units"], m, sv["largest"][PRIMARY_HEAD]["months_largest_per_measure"][m], sv["largest"][COMPANION_HEAD]["months_largest_per_measure"][m], "%d / %d" % (pm["gate_switch_company_months_total"], pm["company_months_with_value_total"])])
    L.append(_md_table(["h", "measure", "setting 1: months largest", "setting 2: months largest", "gate switches"], trows))
    L.append("")
    bd = e["baseline_diagnostics"]
    brows = [[m, d["kind"], d["evaluation_rows_with_value_unobserved_by_the_model"], d["model_has_missing_flag"], _f(d["gate_input_where_training_network_input_crosses_0"], 4), d["status"], d["same_gate_state_under_both_readings"]] for m, d in bd.items()]
    L.append("Baseline diagnostics (rows of the set; gate input at which the training network input crosses 0, and whether its magnitude lies below the gate's threshold %s):" % _f(next(iter(bd.values()))["gate_threshold_abs_gate_input"] if bd else None, 3))
    L.append("")
    L.append(_md_table(["measure", "kind", "rows unobserved", "missing flag", "gate input at network 0", "status", "same gate state"], brows))
    L.append("")
    return L


def _render_limits(summary):
    """The limits section. Pure."""
    L = ["## 6. Limits", ""]
    L.append("- The counts hold for these frozen models only: they measure the measures' contribution given this network, its weights and its gate, not the measures' value as predictors in general.")
    L.append("- Economy-level measures are one value per economy and month, shared by all companies of that economy; within a month they cannot separate companies, and their monthly gain is carried by the network's response to the economy's level.")
    L.append("- The baseline lies outside the distribution of the test period (a measure is never at its centre in every row), and the placebo shifts misalign the measures with the months; both interventions move the inputs to places the model may treat differently from the real data for reasons other than the measures' information.")
    L.append("- Setting 1's spread uses price-derived inputs (last month's price range and the company's size); setting 2 (constant spread) isolates the measures more cleanly.")
    L.append("- Post hoc and exploratory: the method was chosen after the test results were known; months are serially dependent, so the per-month p-values and the Benjamini-Hochberg counts are not confirmatory.")
    L.append("- Conditional on the months that happened (added on 2026-12-21 by the main conversation, Claude Opus 5.5 at effort max): the standard error of a month is taken over that month's companies with the month's market outcome held fixed, and the standard error of the total over all months is taken over the companies' means across the months of the test period. A month counts as a gain when the measures raised the score across that month's companies; this also happens without any information in the measures, when a measure shifts most companies' predictions in one direction and that month's prices happened to move the same way. The per-month counts (and the failure months, which rest on them) therefore do not show that the measures carry information. Whether the gains are more than such chance alignment can only be asked across months: by the total over all months and by the comparison with the placebo shifts, whose expected count holds if the real alignment and the shifts were exchangeable, while the dependence of the months makes its spread larger than a binomial one.")
    for role, e in summary["entries"].items():
        if e["frame_label"] == LABEL_FRAME:
            L.append("- %s: the Kish effective number of companies of the slot is %s, below 30: \"%s\"." % (e["plain"][0].upper() + e["plain"][1:], _f(e["n_eff_kish_3a"], 2), LABEL_FRAME))
        if e["constant_predictor"]["is_constant_predictor"]:
            L.append("- %s is a constant predictor on the evaluation rows: its counts are not a test of the measures." % (e["plain"][0].upper() + e["plain"][1:]))
    L.append("- The baseline also replaces missing values (missingness carries information through the missing flags and the gate); for `home_m2_12m_pct` and the company-level measures the baseline is a point of the model's standardised inputs, not one raw value (see the baseline diagnostics).")
    L.append("- The finite-difference sensitivity is local and does not attribute the score; the gate is a step function and its gradient is 0 almost everywhere, so the gate-switch share is reported instead.")
    return L


def render_figure(summary):
    """Renders the figure (Delta_t of `all_at_baseline` per month for `fixed_8`, one panel per head, with 95% intervals) in memory as PNG bytes; returns None when the summary holds no `fixed_8` section."""
    e = (summary.get("entries") or {}).get("fixed_8")
    if not e:
        return None
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    blue, ink, ink2, grid = "#257de0", "#191919", "#666666", "#dddddd"
    months = e["months"]
    fig, axes = plt.subplots(2, 1, figsize=(7.6, 5.4), sharex=True, sharey=True)
    titles = {
        COMPANION_HEAD: "Setting 2: constant spread (no price information)",
        PRIMARY_HEAD: "Setting 1: spread uses last month's price range and company size",
    }
    for ax, head in zip(axes, (COMPANION_HEAD, PRIMARY_HEAD)):
        ab = e["interventions"]["all_at_baseline"][head]
        c = e["heads"][head]["counts"]
        xs, ys, lo, hi = [], [], [], []
        for t, d in enumerate(ab["delta"]):
            if d is None:
                continue
            xs.append(t)
            ys.append(d)
            lo.append(ab["ci95_low"][t] if ab["ci95_low"][t] is not None else d)
            hi.append(ab["ci95_high"][t] if ab["ci95_high"][t] is not None else d)
        ax.vlines(xs, lo, hi, color=blue, linewidth=1.2, alpha=0.55, zorder=2)
        ax.plot(xs, ys, linestyle="none", marker="o", markersize=3.5, color=blue, zorder=3)
        ax.axhline(0.0, color=ink2, linewidth=0.8, zorder=1)
        ax.set_title("%s\nabove 0 in %d of %d counted months; one-sided p < 0.05 in %d; BH 5%% in %d" % (titles[head], c["all_at_baseline"]["months_delta_positive"], c["counted_months"], c["all_at_baseline"]["months_p_below_0_05"], c["all_at_baseline"]["months_bh_5pct"]), fontsize=8.5, color=ink, loc="left")
        ax.set_ylabel("Delta_t\n(log10 density)", fontsize=8, color=ink)
        ax.grid(axis="y", color=grid, linewidth=0.6)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.tick_params(axis="both", colors=ink2, labelsize=8)
        ticks = [i for i, m in enumerate(months) if str(m).endswith("-01")]
        ax.set_xticks(ticks)
        ax.set_xticklabels([str(months[i])[:4] for i in ticks])
    axes[1].set_xlabel("Month the prediction is made in (the predicted month is the next one); a tick marks January", fontsize=8, color=ink)
    n_meas = len(e.get("measures") or [])
    fig.suptitle("Student's network with the %d fixed measures, locked-test companies (test subset A), one month ahead:\nscore with the measures as they were minus score with all %d at the model's baseline (point: Delta_t; bar: 95%% interval)\n%s; %s" % (n_meas, n_meas, LABEL_UNADJUSTED, e["frame_label"]), fontsize=8.5, color=ink, y=0.995)
    fig.subplots_adjust(left=0.12, right=0.99, top=0.80, bottom=0.10, hspace=0.55)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=200, facecolor="white", metadata={"Software": None})
    plt.close(fig)
    return buf.getvalue()


# ----------------------------------------------------------------------------------------------------------------------
# Files and the command line.
# ----------------------------------------------------------------------------------------------------------------------

def read_bounded(path, max_bytes=MAX_INPUT_BYTES):
    """Reads one file of at most `max_bytes` bytes; returns (bytes, sha256 hex). Raises RefusedError for a larger file."""
    size = os.path.getsize(path)
    if size > max_bytes:
        raise RefusedError(f"input_larger_than_{max_bytes}_bytes")
    with open(path, "rb") as handle:
        data = handle.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise RefusedError(f"input_larger_than_{max_bytes}_bytes")
    return data, hashlib.sha256(data).hexdigest()


def parse_saved_summary(data):
    """The saved JSON summary without its key `generated_at_utc`; None when the bytes are not a JSON object. Pure."""
    try:
        obj = json.loads(data.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return None
    if not isinstance(obj, dict):
        return None
    obj = dict(obj)
    obj.pop("generated_at_utc", None)
    return obj


def default_paths():
    """Default input and output locations, found from this file's own location."""
    return {
        "s2_summary": PIPELINE_DIR / "Replication snapshots" / S2_SUMMARY_NAME,
        "out_json": PIPELINE_DIR / "Replication snapshots" / OUT_JSON_NAME,
        "out_report": DATA_ANALYSIS_DIR / OUT_REPORT_NAME,
        "figures_dir": PROJECT_DIR / "Writeup_figures",
    }


def main(argv=None, backend=None, progress=None):
    """Command line. Prints labels and counts only. Returns the exit code (see the module docstring). `backend` and `progress` are for tests (a backend whose loaders are replaced; a function receiving progress labels)."""
    dp = default_paths()
    parser = argparse.ArgumentParser(description="Month-by-month contribution of the student's fixed measures to the Stage 6 locked-test score of the frozen Cell 46 networks (aggregates only).")
    parser.add_argument("--repo-root", default=None, help="repository root (default: found with git from this file)")
    parser.add_argument("--s2-summary", default=str(dp["s2_summary"]))
    parser.add_argument("--out-json", default=str(dp["out_json"]))
    parser.add_argument("--out-report", default=str(dp["out_report"]))
    parser.add_argument("--figures-dir", default=str(dp["figures_dir"]))
    parser.add_argument("--entries", default="fixed_8,fixed_14", help="comma-separated subset of fixed_8,fixed_14")
    parser.add_argument("--no-figures", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--check", action="store_true", help="recompute and compare with the existing outputs; write nothing")
    parser.add_argument("--compare-with-writeup", default=None, metavar="FILE", help="read the saved JSON only and print whether the offered paragraph occurs verbatim in FILE; write nothing")
    args = parser.parse_args(argv)

    out_json, out_report = Path(args.out_json), Path(args.out_report)
    fig_path = Path(args.figures_dir) / FIGURE_NAME

    if args.compare_with_writeup is not None:
        if not out_json.is_file() or not Path(args.compare_with_writeup).is_file():
            print("WRITEUP_PARAGRAPH input_missing summary_exists=%s file_exists=%s" % (out_json.is_file(), Path(args.compare_with_writeup).is_file()))
            return 1
        saved = parse_saved_summary(read_bounded(out_json)[0])
        if saved is None:
            print("WRITEUP_PARAGRAPH saved_summary_not_readable")
            return 1
        paragraph = build_writeup_paragraph(saved)
        text = read_bounded(args.compare_with_writeup)[0].decode("utf-8", errors="replace")
        print("WRITEUP_PARAGRAPH occurs_verbatim=%s paragraph_characters=%d" % (paragraph_occurs_verbatim(paragraph, text), len(paragraph)))
        return 0

    roles = [r.strip() for r in str(args.entries).split(",") if r.strip()]
    if not roles or any(r not in dict(ENTRY_ROLES) for r in roles):
        print("REFUSED unknown_entries")
        return 1
    outputs = [out_json, out_report] + ([] if args.no_figures else [fig_path])
    if not args.check and not args.overwrite:
        existing = [p for p in outputs if p.exists()]
        if existing:
            print("REFUSED outputs_exist_without_overwrite count=%d %s" % (len(existing), ",".join(p.name for p in existing)))
            return OutputExistsError.exit_code
    if not Path(args.s2_summary).is_file():
        print("REFUSED saved_s2_summary_missing")
        return 1
    try:
        b = backend if backend is not None else default_backend()
        require_scientific_stack()
        repo_root = Path(args.repo_root) if args.repo_root else b["find_repo_root"](Path(__file__).resolve())
        paths = b["build_paths"](repo_root)
        s2_bytes, s2_sha = read_bounded(args.s2_summary)
        saved_s2 = json.loads(s2_bytes.decode("utf-8"))
        summary = run_analysis(paths, b, saved_s2, s2_sha, roles, progress=progress)
    except ReproductionMismatchError as exc:
        print("REFUSED reproduction_mismatch first_difference=%s" % sanitize_label(exc.label))
        return exc.exit_code
    except RefusedError as exc:
        print("REFUSED %s" % sanitize_label(exc.label))
        return exc.exit_code
    except PermissionError as exc:  # LockViolationError of the pipeline (roster lock, ledger, stored model, rows)
        print("REFUSED lock_or_verification %s %s" % (type(exc).__name__, sanitize_label(str(exc))))
        return ReproductionMismatchError.exit_code
    problems = privacy_problems(summary, b["assert_private"])
    report = render_report(summary) + "\n"
    problems += privacy_problems(report)
    if problems:
        print("REFUSED privacy_check problems=%d first=%s" % (len(problems), problems[0].split(":")[0]))
        return ConsistencyError.exit_code
    figure = None if args.no_figures else render_figure(summary)

    if args.check:
        same_json = out_json.is_file() and parse_saved_summary(read_bounded(out_json)[0]) == json.loads(canonical_json(summary))
        same_report = out_report.is_file() and read_bounded(out_report)[0] == report.encode("utf-8")
        same_fig = True if args.no_figures else (fig_path.is_file() and figure is not None and read_bounded(fig_path)[0] == figure)
        print("CHECK json_equal=%s report_equal=%s figure_equal=%s" % (same_json, same_report, "not_checked" if args.no_figures else same_fig))
        return 0 if (same_json and same_report and same_fig) else 1

    to_write = dict(summary)
    to_write["generated_at_utc"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(canonical_json(to_write), encoding="utf-8")
    print("WROTE_JSON %s" % out_json.name)
    out_report.parent.mkdir(parents=True, exist_ok=True)
    out_report.write_text(report, encoding="utf-8")
    print("WROTE_REPORT %s" % out_report.name)
    if figure is not None:
        fig_path.parent.mkdir(parents=True, exist_ok=True)
        fig_path.write_bytes(figure)
        print("WROTE_FIGURE %s" % fig_path.name)
    for role, e in summary["entries"].items():
        for head in HEADS:
            c = e["heads"][head]["counts"]
            print("COUNTS %s %s counted_months=%d all_at_baseline_delta_positive=%d p_below_0_05=%d bh_5pct=%d real_beats_all_shifts=%d failure_months_unadjusted=%d failure_months_bh=%d frame=%s constant_predictor=%s" % (
                role, HEAD_SETTING[head].replace(" ", "_"), c["counted_months"], c["all_at_baseline"]["months_delta_positive"], c["all_at_baseline"]["months_p_below_0_05"], c["all_at_baseline"]["months_bh_5pct"],
                c["placebo"]["months_real_beats_all_7_shifts"], c["one_at_baseline"]["failure_months_unadjusted"], c["one_at_baseline"]["failure_months_bh"], e["frame_label"].replace(" ", "_"), e["constant_predictor"]["is_constant_predictor"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
