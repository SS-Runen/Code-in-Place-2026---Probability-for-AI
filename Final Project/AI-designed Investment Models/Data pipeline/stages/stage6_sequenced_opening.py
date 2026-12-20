"""Opens the locked test set of Stage 6 one quadrant at a time in a fixed order and scores frozen models on each opened part, refusing every step whose ledger row would open anything but its one quadrant or whose earlier steps are not complete and verified.

Written on 2026-12-20 by Claude Fable 5.2 (helper agent `program-writer` in Claude Code) to a brief of the main conversation. The module contains no model code: everything model-specific comes from an "adapter" object or module (see `REQUIRED_ADAPTER_FUNCTIONS`); when none is passed, the module `stages.stage6_model_adapters` is imported at the moment an action needs it.

What the program guarantees, and where:

1. One ledger row per step, and only a row that opens exactly one quadrant. `core.stage5_hazard_mitigation_diagnostics.inspect_authorized_open_quadrants` searches the event type, the scope cell and the notes of an opening row for quadrant names and for the date texts of `LEDGER_HAZARD_DATE_TEXTS`, so a note that mentions another quadrant opens that quadrant too. Every row is therefore built from a fixed template (`build_candidate_ledger_row`), its text is checked (`check_candidate_ledger_row`), it is appended to a temporary copy of the ledger and the copy is inspected (`simulate_authorized_lists_after_row`); the row is appended to the real ledger only when the simulated lists equal the lists expected after the step, and the real ledger is inspected again afterwards (`append_ledger_row_guarded`). A row that is already present is never appended again.
2. A fixed order. A step runs only when every earlier step has a completion record that verifies (its output files have the recorded SHA-256, and each record holds the SHA-256 of the record before it, starting from the roster lock file), and when the ledger's authorized lists are exactly those expected before the step (or after it, when the step's row is already present and the step resumes).
3. Frozen models. `freeze` fits every roster entry and view on Q1_18 before any opening, stores the models and writes roster lock version 1 with a fingerprint per model and a SHA-256 per code file; `record-freeze` appends the ledger row of the lock. A step is refused while the code files differ from the lock (`amend-freeze` writes the next lock version), and a stored model is used only when its file has the recorded SHA-256 and its recomputed predictions on the training rows equal the stored ones.
4. Nothing that exists is overwritten or deleted. Every file of this module is created with exclusive creation; a result file that exists is kept only when its content is identical to what the run computed.
5. Privacy. Standard output and the tracked summaries hold labels, counts, states, hashes and aggregate scores only; `assert_no_private_identifiers` and a check for home paths run on every tracked summary and on every printed line.

Exit codes of `run_open_and_score_stage6`: 0 done (or already complete, or status printed); 2 refused before anything was changed; 1 stopped after the step's ledger row exists without completing the step (a failed attempt, a detail fetch with events remaining, or a ledger that is not in the expected state after an append). A later run of the same step resumes.
"""
import concurrent.futures
import datetime
import hashlib
import importlib
import importlib.metadata
import json
import math
import multiprocessing
import pickle
import re
import shutil
import subprocess
import sys
import tempfile
import types
from pathlib import Path

from core.calibration_diagnostics import ENTITY_ID_PATTERN, _require_scientific_stack, assert_no_private_identifiers
from core.locks import (
    LockViolationError,
    append_opening_ledger_row,
    assert_not_frozen_overwrite,
)
from core.paths import build_project_paths
from core.run_record import build_run_record_dict, sha256_file, write_run_record
from core.scoring import select_winner_cheapest_within_50pct_bound
from core.stage5_hazard_mitigation_diagnostics import (
    HOME_LEAK_RE,
    LOCKED_TEST_QUADRANTS,
    _load_tsv_bounded,
    inspect_authorized_open_quadrants,
)
from core.stage5_selective_smoothing_and_h2_confidence_diagnostics import compute_paired_comparison_with_confidence
from stages import stage6_locked_test as s6
from stages import stage6_tw_locked_detail_fetch as s6fetch
from stages.stage6_locked_test import COMPANION_SCALE_HEAD, PRIMARY_SCALE_HEAD, STAGE6_QUADRANT_SPECS

# ----------------------------------------------------------------------------------------------------------------------
# The roster, the fit parameters and the plan (copied exactly from the brief; they are frozen into the roster lock).
# ----------------------------------------------------------------------------------------------------------------------

STAGE6_VIEWS_V1 = ("tier1", "h1")
STAGE6_TW_TEST_SUBSETS_V1 = ("tw_test_a", "tw_test_b")   # first is primary

STAGE6_ROSTER_V1 = (
    {"entry_key": "cell46::joint_tw_us_primary::cell46_tanh_128", "workspace": "cell46_abnormal_gated_nn", "variant_or_track": "joint_tw_us_primary", "topology": "cell46_tanh_128", "group": "A_joint_tw_us", "market_subset": "ALL", "origin": "student_design", "input_rule": "student_fixed_measures", "candidates_include_past_price_inputs": False, "complexity_rank": 4},
    {"entry_key": "cell46::us_adapted_primary::cell46_tanh_128", "workspace": "cell46_abnormal_gated_nn", "variant_or_track": "us_adapted_primary", "topology": "cell46_tanh_128", "group": "B_us_only", "market_subset": "US", "origin": "student_design", "input_rule": "student_fixed_measures", "candidates_include_past_price_inputs": False, "complexity_rank": 4},
    {"entry_key": "cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128", "workspace": "cell46_best_practices_nn", "variant_or_track": "pooled_non_price_shared", "topology": "bp_fs_cell46_tanh_128", "group": "A_joint_tw_us", "market_subset": "ALL", "origin": "student_design", "input_rule": "best_practices_non_price_candidates", "candidates_include_past_price_inputs": False, "complexity_rank": 4},
    {"entry_key": "cell46_bp::us_sec_non_price::bp_fs_cell46_tanh_128", "workspace": "cell46_best_practices_nn", "variant_or_track": "us_sec_non_price", "topology": "bp_fs_cell46_tanh_128", "group": "B_us_only", "market_subset": "US", "origin": "student_design", "input_rule": "best_practices_non_price_candidates", "candidates_include_past_price_inputs": False, "complexity_rank": 4},
    {"entry_key": "cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128", "workspace": "cell46_best_practices_nn", "variant_or_track": "pooled_all_causal_shared", "topology": "bp_fs_cell46_tanh_128", "group": "A_joint_tw_us", "market_subset": "ALL", "origin": "student_design", "input_rule": "best_practices_all_causal_candidates", "candidates_include_past_price_inputs": True, "complexity_rank": 4},
    {"entry_key": "cell46_bp::us_sec_all_causal::bp_fs_cell46_tanh_128", "workspace": "cell46_best_practices_nn", "variant_or_track": "us_sec_all_causal", "topology": "bp_fs_cell46_tanh_128", "group": "B_us_only", "market_subset": "US", "origin": "student_design", "input_rule": "best_practices_all_causal_candidates", "candidates_include_past_price_inputs": True, "complexity_rank": 4},
    {"entry_key": "cell46_bp::pooled_non_price_shared::bp_fs_gated_linear", "workspace": "cell46_best_practices_nn", "variant_or_track": "pooled_non_price_shared", "topology": "bp_fs_gated_linear", "group": "A_joint_tw_us", "market_subset": "ALL", "origin": "ai_comparison", "input_rule": "best_practices_non_price_candidates", "candidates_include_past_price_inputs": False, "complexity_rank": 2},
    {"entry_key": "ai_seq::pooled_all_causal_shared::fs_causal_residual_gru", "workspace": "ai_fs_sequence_model", "variant_or_track": "pooled_all_causal_shared", "topology": "fs_causal_residual_gru", "group": "A_joint_tw_us", "market_subset": "ALL", "origin": "ai_comparison", "input_rule": "ai_all_causal_candidates", "candidates_include_past_price_inputs": True, "complexity_rank": 5},
    {"entry_key": "ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge", "workspace": "ai_fs_sequence_model", "variant_or_track": "pooled_all_causal_shared", "topology": "fs_causal_ewma_ridge", "group": "A_joint_tw_us", "market_subset": "ALL", "origin": "ai_comparison", "input_rule": "ai_all_causal_candidates", "candidates_include_past_price_inputs": True, "complexity_rank": 2},
    {"entry_key": "ai_seq::us_sec_all_causal::fs_causal_ewma_ridge", "workspace": "ai_fs_sequence_model", "variant_or_track": "us_sec_all_causal", "topology": "fs_causal_ewma_ridge", "group": "B_us_only", "market_subset": "US", "origin": "ai_comparison", "input_rule": "ai_all_causal_candidates", "candidates_include_past_price_inputs": True, "complexity_rank": 2},
)

STAGE6_FIT_PARAMETERS_V1 = {
    "cell46_abnormal_gated_nn": {"hparam_selection": "inner_cv", "inner_cv_kind": "tb", "inner_maxiter": 35, "outer_maxiter": 200, "seed": 20261219},
    "cell46_best_practices_nn": {"hparam_selection": "inner_cv", "inner_cv_kind": "tb", "inner_maxiter": 35, "outer_maxiter": 150, "seed": 20261220},
    "ai_fs_sequence_model": {"hparam_selection": "inner_cv", "inner_cv_kind": "tb", "inner_maxiter": 60, "outer_maxiter": 150, "seed": 20261219},
}

STAGE6_SEQUENCE_PLAN_V1 = (
    {"step_id": "S1_OPEN_Q2_18", "kind": "open_quadrant_and_score", "quadrant": "Q2_18", "ledger_event_type": "LOCKED_TEST_OPENED_Q2_18", "model_cutoff": "2018-12", "pre_actions": ("fetch_tw_details", "align_locked_test")},
    {"step_id": "S2_OPEN_Q4_18", "kind": "open_quadrant_and_score", "quadrant": "Q4_18", "ledger_event_type": "LOCKED_TEST_OPENED_Q4_18", "model_cutoff": "2018-12", "pre_actions": ()},
    {"step_id": "S3_OPEN_Q3_18", "kind": "open_quadrant_and_score", "quadrant": "Q3_18", "ledger_event_type": "QUADRANT_OPENED_Q3_18", "model_cutoff": "2018-12", "pre_actions": ()},
    {"step_id": "S4_SCORE_2018_MODELS_ON_2023_ONWARD", "kind": "score_slices_of_open_quadrants", "slices": (("Q4_18", "Q4_22"), ("Q3_18", "Q3_22")), "model_cutoff": "2018-12"},
    {"step_id": "S5_OPEN_Q1_22_AND_FIT_2022_VARIANTS", "kind": "open_training_quadrant_and_fit", "quadrant": "Q1_22", "ledger_event_type": "QUADRANT_OPENED_Q1_22", "model_cutoff": "2022-12"},
    {"step_id": "S6_OPEN_Q2_22", "kind": "open_quadrant_and_score", "quadrant": "Q2_22", "ledger_event_type": "LOCKED_TEST_OPENED_Q2_22", "model_cutoff": "2022-12", "pre_actions": ()},
    {"step_id": "S7_OPEN_Q4_22", "kind": "open_quadrant_and_score", "quadrant": "Q4_22", "ledger_event_type": "LOCKED_TEST_OPENED_Q4_22", "model_cutoff": "2022-12", "pre_actions": (), "compare_with_2018_models_slice": ("S4_SCORE_2018_MODELS_ON_2023_ONWARD", "Q4_22")},
    {"step_id": "S8_OPEN_Q3_22", "kind": "open_quadrant_and_score", "quadrant": "Q3_22", "ledger_event_type": "QUADRANT_OPENED_Q3_22", "model_cutoff": "2022-12", "pre_actions": (), "compare_with_2018_models_slice": ("S4_SCORE_2018_MODELS_ON_2023_ONWARD", "Q3_22")},
)

# The ledger state expected before anything starts.
STAGE6_START_AUTHORIZED_OPEN = ("Q1_18",)
STAGE6_START_AUTHORIZED_LOCKED_TEST = ()
# The training quadrant of each model cutoff.
TRAIN_QUADRANT_BY_CUTOFF = {"2018-12": "Q1_18", "2022-12": "Q1_22"}
FREEZE_TRAIN_CUTOFF = "2018-12"
REFIT_TRAIN_CUTOFF = "2022-12"

# ----------------------------------------------------------------------------------------------------------------------
# The rules of the tables, as plain strings (they are written into the roster lock).
# ----------------------------------------------------------------------------------------------------------------------

STAGE6_RULE_TEXTS_V1 = {
    "candidate_set_rule": "Tables are built per evaluation set, company subset, view and group (A_joint_tw_us, B_us_only; entries of different groups are never compared) and per scale head (PRIMARY_SCALE_HEAD first, then COMPANION_SCALE_HEAD). Three candidate sets per table key: all_entries_of_group (the pre-registered winner table), no_past_price_candidates (entries whose candidates_include_past_price_inputs is False; secondary) and with_past_price_candidates (entries whose candidates_include_past_price_inputs is True; secondary). A result whose status is not ok takes part in no table.",
    "universe_rule": "Within a candidate set the results are grouped by entity_universe_sha256. The largest group is compared (ties: the smaller hash text); entries of other groups are listed as mismatched and are not compared; all_candidates_share_one_universe says whether there were none. With one candidate the table says single_candidate.",
    "tie_break_order": "Winner rule G1-19, function select_winner_cheapest_within_50pct_bound of core/scoring.py, with cost_rank = complexity_rank, n_families = feature_count_slot, model_id = the result identifier, fold_ipw_scores = month_block_ipw_scores, and use_time_block_se_floor True exactly when every candidate has at least 2 block scores and all have the same number. Exact-tie precedence as written in that function's docstring: Selecting `best`: highest full-precision IPW Score -> lowest `cost_rank` -> fewest `n_families` -> alphabetical `model_id` (A before Z). Selecting `winner` inside the 50% paired-difference tie band: lowest `cost_rank` -> fewest `n_families` -> highest IPW Score -> alphabetical `model_id`.",
    "null_reference_rule": "The constant-mean null reference is not a candidate. Each entry's own comparisons with it are carried into the table: vs_null_ref_paired (constant mean, scale model of the head itself) and vs_intercept_only_null_paired (constant mean, constant scale).",
    "override_rule": "Every scoring call receives feasible_pool_overrides = the pre-registered Option 3a pool adjustment of the side of the evaluated quadrant (_load_lock_s05_override(pipeline_dir, side), side in train_company, locked_test_company) and option3b_overrides = None. A scoring call without the Option 3a adjustment is refused.",
    "primary_result": "primary result: step S2, quadrant Q4_18, view h1, subset tw_test_a, head PRIMARY_SCALE_HEAD, group A_joint_tw_us",
}

TABLE_CANDIDATE_SETS = (
    ("all_entries_of_group", "pre_registered_winner_table", None),
    ("no_past_price_candidates", "secondary", False),
    ("with_past_price_candidates", "secondary", True),
)
TABLE_SCALE_HEADS = (PRIMARY_SCALE_HEAD, COMPANION_SCALE_HEAD)

# ----------------------------------------------------------------------------------------------------------------------
# Names, bounds and templates.
# ----------------------------------------------------------------------------------------------------------------------

SEGMENT_NAME = "open-and-score-stage6"
STAGE6_ACTIONS = ("status", "freeze", "record-freeze", "step", "amend-freeze")
ADAPTERS_MODULE_NAME = "stages.stage6_model_adapters"
REQUIRED_ADAPTER_FUNCTIONS = (
    "fit_entry_on_training_quadrant",
    "load_training_rows_for_entry",
    "predict_training_rows",
    "filter_rows_to_entry_market",
    "score_entry_on_rows",
    "artifact_dir_for_entry",
    "code_files_to_freeze",
)
REQUIRED_FROZEN_MODEL_KEYS = (
    "train_rows_ref", "cal_rows_ref", "cal_idx", "train_row_keys_sha256", "cutoff_month", "best_hparams", "n_params",
    "fixed_m_df", "calibration_row_coverage", "hparam_selection_mode", "inner_cv_kind",
)
ROW_LIST_MODEL_KEYS = ("train_rows_ref", "cal_rows_ref")
STORED_PRED_M_KEY = "stage6_train_pred_m"
STORED_PRED_Z_KEY = "stage6_train_pred_z"
STORED_INFO_KEY = "stage6_storage"

LOG_FILE_NAME = "Log of analysis and data processing decisions, begun 2026-12-07.md"
SNAPSHOT_DIR_NAME = "Replication snapshots"
SEQUENCE_SUBDIR = "sequenced_opening"
ROSTER_LOCK_SCHEMA = "stage6_roster_lock_schema_v1"
COMPLETION_SCHEMA = "stage6_step_completion_schema_v1"
RESULTS_SCHEMA = "stage6_sequenced_results_full_v1"
SUMMARY_SCHEMA = "stage6_sequenced_summary_v1"

# The ledger cells written by this program. The notes must name no quadrant other than the step's own and none of the date texts below: see point 1 of the module docstring.
STAGE6_LEDGER_ACTOR = "Stage 6 sequenced opening program (Data pipeline/stages/stage6_sequenced_opening.py)"
STEP_LEDGER_NOTES_TEMPLATE = "Sequenced opening step {step_id}: this row opens the one quadrant named in the scope cell and nothing else. Roster lock version {lock_version} with lock file SHA-256 prefix {lock_sha16} was in force. Appended by the program after its simulation of this row on a copy of the ledger gave exactly the expected authorized lists."
LOCK_LEDGER_NOTES_TEMPLATE = "Stage 6 roster lock version {lock_version} recorded: the roster, the fit parameters, the plan of the openings, the code file hashes and the model fingerprints are frozen in the lock file with SHA-256 prefix {lock_sha16}. This row opens nothing."
LEDGER_HAZARD_DATE_TEXTS = ("2018-12", "2019-2022", "2022-12", "2023-2026")
ALL_QUADRANT_NAMES = tuple(STAGE6_QUADRANT_SPECS)
OPENING_EVENT_PREFIXES = ("WINDOW_OPENED_", "QUADRANT_OPENED_", "LOCKED_TEST_OPENED_")

MAX_LEDGER_BYTES = 5_000_000
MAX_LOG_LINES = 100_000
LOG_LINE_HEAD_CHARS = 400
MAX_JSON_BYTES = 512 * 1024 * 1024
MAX_ARTIFACT_BYTES = 512 * 1024 * 1024
MAX_CODE_MANIFEST_FILES = 2_000
MAX_LOCK_VERSIONS = 1_000
MAX_FAILED_ATTEMPTS = 10_000
MAX_WORKERS = 64
TRAIN_PREDICTION_TOLERANCE = 1e-9
SUMMARY_MAX_LIST_ITEMS = 64
SUMMARY_MIN_COMPANIES_PER_MONTH = 5
PICKLE_PROTOCOL = 4

# Per head, the aggregate fields that go into the tracked summary. Every other key of a head (the per-company vectors among them) is left out and named in `head_keys_not_copied`.
SUMMARY_HEAD_AGGREGATE_KEYS = (
    "ipw_score_option3a", "ipw_score_option3b", "ipw_m_score_option3a", "ipw_w_score_option3a",
    "null_ref_ipw_score_option3a", "delta_vs_null_ref", "vs_null_ref_paired",
    "intercept_only_null_ipw_score_option3a", "delta_vs_intercept_only_null", "vs_intercept_only_null_paired",
    "subgroup_ipw_scores", "subgroup_delta_vs_null_ref", "calibration_pit", "w_rmse_pp", "entity_universe_sha256",
    "month_block_ipw_scores",
)
COMPANY_KEYED_KEY_NAMES = frozenset({
    "company_score_vec", "draw_prob_vec_3a", "draw_prob_vec", "company_means", "draw_prob_by_company", "ipw_weight_by_company",
})
ANONYMOUS_COMPANY_KEY_RE = re.compile(r"^u_\d{5,}$")


class LedgerStateUnexpectedError(RuntimeError):
    """Raised when the real ledger, inspected after an append, does not show the expected authorized lists. The program cannot remove a row; it stops."""


class _StepStoppedResumable(RuntimeError):
    """Raised inside a step, after its ledger row exists, when the step stops in a state that a later run resumes without a failed-attempt file (the detail fetch has events remaining)."""

    def __init__(self, state, counts):
        super().__init__(state)
        self.state = state
        self.counts = counts


# ----------------------------------------------------------------------------------------------------------------------
# Small pure helpers.
# ----------------------------------------------------------------------------------------------------------------------

def _clock_text():
    """Reads the clock of this computer and returns it as text with the UTC offset."""
    return datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")


def sha256_bytes(data):
    """Returns the SHA-256 hex digest of a bytes object. Pure function."""
    return hashlib.sha256(data).hexdigest()


def to_json_safe(node, _counter=None):
    """Returns a copy of `node` that `json.dumps(allow_nan=False)` accepts: numpy scalars and arrays become Python numbers and lists, tuples become lists, dictionary keys become text, and a float that is not finite becomes None (counted in `_counter[0]` when a one-item list is passed). Pure function."""
    if isinstance(node, dict):
        return {str(k): to_json_safe(v, _counter) for k, v in node.items()}
    if isinstance(node, (list, tuple)):
        return [to_json_safe(v, _counter) for v in node]
    if isinstance(node, (str, bool)) or node is None:
        return node
    if isinstance(node, int):
        return node
    if isinstance(node, float):
        if math.isfinite(node):
            return node
        if _counter is not None:
            _counter[0] += 1
        return None
    if hasattr(node, "tolist") and callable(node.tolist):
        return to_json_safe(node.tolist(), _counter)
    raise ValueError(f"Value of type {type(node).__name__} cannot be written as JSON")


def json_text(doc):
    """Serialises a JSON-safe document deterministically (sorted keys, indent 1, trailing newline). Pure function."""
    return json.dumps(doc, sort_keys=True, indent=1, allow_nan=False) + "\n"


def file_safe_entry_key(entry_key):
    """Returns the entry key with every run of characters other than letters, digits, `_`, `.` and `-` replaced by one `_`. Pure function."""
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", str(entry_key)).strip("_")


def result_id_for(entry_key, train_cutoff_month):
    """Returns the identifier of a result or stored model: the entry key and the end of the training range. Pure function."""
    return f"{entry_key}::train_to_{train_cutoff_month}"


def scrub_message(text, repo_root=None):
    """Returns `text` on one line with the repository root, home paths, absolute paths, quoted substrings and entity identifiers replaced by placeholders, cut to 400 characters. Heuristic: a symbol that is neither quoted nor part of a path is not recognised. Pure function."""
    out = str(text)
    if repo_root is not None:
        out = out.replace(str(repo_root), "<repo>")
    out = re.sub(r"'[^']*'", "<quoted text removed>", out)
    out = re.sub(r'"[^"]*"', "<quoted text removed>", out)
    out = re.sub(r"(?<![\w.<>])/(?:[^\s/]+/)*[^\s/]*", "<path removed>", out)
    out = ENTITY_ID_PATTERN.sub("<identifier removed>", out)
    out = " ".join(out.split())
    return out[:400]


def format_output_line(label, value):
    """Returns one `label<TAB>value` line; a line in which the privacy check finds an entity identifier or a home path keeps its label and loses its value. Pure function."""
    lab = " ".join(str(label).split())
    val = " ".join(str(value).split())
    line = f"{lab}\t{val}"
    if ENTITY_ID_PATTERN.search(line) or HOME_LEAK_RE.search(line) or "/home/" in line:
        return f"{lab}\t<removed by the privacy check>"
    return line


def _lists_text(names):
    return ",".join(names) if names else "none"


def validate_roster_and_plan(roster=None, plan=None, fit_parameters=None):
    """Checks the three constants for the properties the program relies on (unique entry keys and file names, a fit-parameter set per workspace, known quadrants, unique step ids, known cutoffs) and raises ValueError otherwise. Pure function."""
    roster = STAGE6_ROSTER_V1 if roster is None else roster
    plan = STAGE6_SEQUENCE_PLAN_V1 if plan is None else plan
    fit_parameters = STAGE6_FIT_PARAMETERS_V1 if fit_parameters is None else fit_parameters
    keys = [e["entry_key"] for e in roster]
    if len(set(keys)) != len(keys) or len({file_safe_entry_key(k) for k in keys}) != len(keys):
        raise ValueError("Roster entry keys (or their file-safe forms) are not unique")
    for e in roster:
        if e["workspace"] not in fit_parameters:
            raise ValueError("A roster entry has no fit parameters for its workspace")
        if e["market_subset"] not in ("ALL", "US"):
            raise ValueError("A roster entry has an unknown market subset")
    step_ids = [s["step_id"] for s in plan]
    if len(set(step_ids)) != len(step_ids):
        raise ValueError("Step ids of the plan are not unique")
    for s in plan:
        if s["model_cutoff"] not in TRAIN_QUADRANT_BY_CUTOFF:
            raise ValueError("A step of the plan has an unknown model cutoff")
        for q in ([s["quadrant"]] if "quadrant" in s else []) + [q for pair in s.get("slices", ()) for q in pair]:
            if q not in STAGE6_QUADRANT_SPECS:
                raise ValueError("A step of the plan names an unknown quadrant")
    return True


# ----------------------------------------------------------------------------------------------------------------------
# The ledger: expected lists, the guard on every row.
# ----------------------------------------------------------------------------------------------------------------------

def expected_authorized_lists_around_step(step_id, plan=None):
    """Returns `(before, after)`: the authorized lists expected before and after the step of the plan, each as `{"authorized_open": [...], "authorized_locked_test": [...]}` with sorted names. A step with a `ledger_event_type` adds its one quadrant; every other step changes nothing. Pure function."""
    plan = STAGE6_SEQUENCE_PLAN_V1 if plan is None else plan
    open_set = set(STAGE6_START_AUTHORIZED_OPEN)
    locked_set = set(STAGE6_START_AUTHORIZED_LOCKED_TEST)
    for step in plan:
        before = {"authorized_open": sorted(open_set), "authorized_locked_test": sorted(locked_set)}
        if step.get("ledger_event_type"):
            quadrant = step["quadrant"]
            (locked_set if quadrant in LOCKED_TEST_QUADRANTS else open_set).add(quadrant)
        after = {"authorized_open": sorted(open_set), "authorized_locked_test": sorted(locked_set)}
        if step["step_id"] == step_id:
            return before, after
    raise ValueError("The step id is not in the plan")


def start_authorized_lists():
    """Returns the authorized lists expected before anything starts. Pure function."""
    return {"authorized_open": sorted(STAGE6_START_AUTHORIZED_OPEN), "authorized_locked_test": sorted(STAGE6_START_AUTHORIZED_LOCKED_TEST)}


def authorized_lists_equal(lists_a, lists_b):
    """Compares two pairs of authorized lists as sets. Pure function."""
    return (
        set(lists_a["authorized_open"]) == set(lists_b["authorized_open"])
        and set(lists_a["authorized_locked_test"]) == set(lists_b["authorized_locked_test"])
    )


def read_authorized_lists(ledger_path):
    """Inspects the ledger with the pipeline's own parser and returns both authorized lists with sorted names. Pure given file state."""
    info = inspect_authorized_open_quadrants(ledger_path)
    return {"authorized_open": sorted(info["authorized_open"]), "authorized_locked_test": sorted(info["authorized_locked_test"])}


def count_ledger_rows_with_event_and_scope(ledger_path, event_type, scope):
    """Counts the rows of the ledger whose event type and scope cell equal the given texts. Pure given file state."""
    rows = _load_tsv_bounded(ledger_path, max_rows=5_000)
    return sum(1 for r in rows if str(r.get("event_type") or "").strip() == event_type and str(r.get("cutoff_or_scope") or "").strip() == scope)


def check_ledger_text_names_only_own_quadrant(text, own_quadrant):
    """Refuses a ledger cell text that holds a tab, a line break or a double quote, any quadrant name other than `own_quadrant` (None: no quadrant name at all), or one of the date texts that the ledger parser reads as an opening. Pure function."""
    t = str(text)
    if any(ch in t for ch in ("\t", "\n", "\r", '"')):
        raise LockViolationError("Refused: a ledger cell text holds a tab, a line break or a double quote")
    named = sorted({m.group(0) for m in re.finditer(r"Q[0-9]_[0-9]{2}", t)} | {q for q in ALL_QUADRANT_NAMES if q in t})
    others = [q for q in named if q != own_quadrant]
    if others:
        raise LockViolationError(f"Refused: a ledger cell text names {len(others)} quadrant(s) other than the row's own; such a text would open them too")
    dates = [d for d in LEDGER_HAZARD_DATE_TEXTS if d in t]
    if dates:
        raise LockViolationError(f"Refused: a ledger cell text holds {len(dates)} date text(s) that the ledger parser reads as an opening")
    return True


def check_candidate_ledger_row(cells, own_quadrant):
    """Checks every cell of a candidate row: an opening row must have the scope cell equal to its own quadrant and an event type that ends with it; a row of the roster lock must not be an opening row; no cell may name another quadrant or hold a hazard date text. Raises LockViolationError otherwise. Pure function."""
    event_type = cells["event_type"]
    scope = cells["cutoff_or_scope"]
    is_opening = event_type.startswith(OPENING_EVENT_PREFIXES)
    if own_quadrant is not None:
        if not is_opening or scope != own_quadrant or not re.fullmatch(rf"(?:QUADRANT_OPENED|LOCKED_TEST_OPENED)_{re.escape(own_quadrant)}", event_type):
            raise LockViolationError("Refused: an opening row must have its one quadrant as the scope cell and at the end of its event type")
        expected_prefix = "LOCKED_TEST_OPENED_" if own_quadrant in LOCKED_TEST_QUADRANTS else "QUADRANT_OPENED_"
        if not event_type.startswith(expected_prefix):
            raise LockViolationError("Refused: the event type of the opening row does not fit the side of its quadrant")
    else:
        if is_opening or not re.fullmatch(r"STAGE6_ROSTER_LOCK(?:ED|_AMENDED)_V[0-9]+", event_type) or not re.fullmatch(r"roster_lock_sha256_[0-9a-f]{16}", scope):
            raise LockViolationError("Refused: a row of the roster lock must have a roster-lock event type and a lock hash as its scope cell")
    if not re.fullmatch(r"[0-9]+(?:, [0-9]+)*", cells["authorized_by_log_entry"]):
        raise LockViolationError("Refused: the cell of the authorizing log entries must hold entry numbers only")
    for name in ("actor", "artifact_version", "notes"):
        check_ledger_text_names_only_own_quadrant(cells[name], own_quadrant)
    check_ledger_text_names_only_own_quadrant(event_type, own_quadrant)
    check_ledger_text_names_only_own_quadrant(scope, own_quadrant)
    return True


def build_candidate_ledger_row(*, event_type, scope, authorized_by_log_entries, lock_version, lock_sha256, step_id=None, own_quadrant=None, notes_template=None):
    """Builds the cells of a ledger row (all but the timestamp, which the append function reads from the clock) from the fixed templates, normalises white space as the append function does, and checks them with `check_candidate_ledger_row`. `own_quadrant` is the quadrant an opening row opens, or None for a row of the roster lock. Pure function."""
    if notes_template is None:
        notes_template = STEP_LEDGER_NOTES_TEMPLATE if own_quadrant is not None else LOCK_LEDGER_NOTES_TEMPLATE
    notes = notes_template.format(step_id=step_id or "", lock_version=int(lock_version), lock_sha16=str(lock_sha256)[:16])
    raw = {
        "actor": STAGE6_LEDGER_ACTOR,
        "event_type": event_type,
        "artifact_version": f"stage6_roster_lock_v{int(lock_version)}",
        "cutoff_or_scope": scope,
        "authorized_by_log_entry": authorized_by_log_entries,
        "notes": notes,
    }
    for value in raw.values():
        if "\t" in str(value) or '"' in str(value):
            raise LockViolationError("Refused: a ledger cell text holds a tab or a double quote")
    cells = {k: " ".join(str(v).split()) for k, v in raw.items()}
    check_candidate_ledger_row(cells, own_quadrant)
    return cells


def simulate_authorized_lists_after_row(ledger_path, candidate_cells):
    """Copies the ledger to a temporary file outside the project, appends the candidate row there with the very function that appends to the real ledger (so the line format is the ledger's own), inspects the copy and returns both authorized lists. The real ledger is only read."""
    src = Path(ledger_path)
    if not src.is_file():
        raise LockViolationError("Refused: the opening ledger is missing")
    if src.stat().st_size > MAX_LEDGER_BYTES:
        raise LockViolationError("Refused: the opening ledger is larger than the bound of this program")
    with tempfile.TemporaryDirectory(prefix="stage6_ledger_simulation_") as td:
        copy_path = Path(td) / "opening_ledger.tsv"
        shutil.copyfile(src, copy_path)
        append_opening_ledger_row(copy_path, **candidate_cells)
        return read_authorized_lists(copy_path)


def append_ledger_row_guarded(ledger_path, candidate_cells, expected_after, *, own_quadrant):
    """Appends one row to the real ledger under the guard of point 1 of the module docstring and returns the authorized lists read back from the real ledger.

    Order: the text check; the row must not be present yet; the simulation on a copy must give exactly `expected_after`; only then the append; then the real ledger is inspected and must show `expected_after` and the row exactly once. The first three refusals raise LockViolationError and leave the ledger as it was; the last raises LedgerStateUnexpectedError (the row cannot be removed).
    """
    check_candidate_ledger_row(candidate_cells, own_quadrant)
    event_type, scope = candidate_cells["event_type"], candidate_cells["cutoff_or_scope"]
    if count_ledger_rows_with_event_and_scope(ledger_path, event_type, scope) != 0:
        raise LockViolationError("Refused: a row with this event type and scope is already in the ledger; a row is never appended twice")
    simulated = simulate_authorized_lists_after_row(ledger_path, candidate_cells)
    if not authorized_lists_equal(simulated, expected_after):
        raise LockViolationError(
            "Refused before anything was appended: on a copy of the ledger the candidate row gives authorized_open="
            f"{_lists_text(simulated['authorized_open'])} and authorized_locked_test={_lists_text(simulated['authorized_locked_test'])}, expected "
            f"{_lists_text(expected_after['authorized_open'])} and {_lists_text(expected_after['authorized_locked_test'])}"
        )
    append_opening_ledger_row(ledger_path, **candidate_cells)
    actual = read_authorized_lists(ledger_path)
    n_rows = count_ledger_rows_with_event_and_scope(ledger_path, event_type, scope)
    if not authorized_lists_equal(actual, expected_after) or n_rows != 1:
        raise LedgerStateUnexpectedError(
            "The ledger state is unexpected after the append (the program cannot remove a row): authorized_open="
            f"{_lists_text(actual['authorized_open'])}, authorized_locked_test={_lists_text(actual['authorized_locked_test'])}, rows of this step={n_rows}"
        )
    return actual


# ----------------------------------------------------------------------------------------------------------------------
# Authorizing log entries.
# ----------------------------------------------------------------------------------------------------------------------

def parse_authorizing_log_entries_text(text):
    """Parses a text such as `"320, 321"` into the list of its entry numbers (commas and white space separate; every token must be digits; at least one number). Raises ValueError otherwise. Pure function."""
    tokens = [t for t in re.split(r"[,\s]+", str(text or "").strip()) if t]
    if not tokens:
        raise ValueError("Refused: authorized_by_log_entries names no log entry")
    if not all(re.fullmatch(r"[0-9]{1,9}", t) for t in tokens):
        raise ValueError("Refused: authorized_by_log_entries must hold entry numbers separated by commas")
    numbers = []
    for t in tokens:
        n = int(t)
        if n not in numbers:
            numbers.append(n)
    return numbers


def _iter_log_line_heads(handle, head_chars=LOG_LINE_HEAD_CHARS, max_lines=MAX_LOG_LINES):
    """Yields the first `head_chars` characters of every line of an open text file and reads the rest of a longer line in pieces that it drops, so that no whole line is held in memory. Raises ValueError above `max_lines` lines."""
    n_lines = 0
    while True:
        head = handle.readline(head_chars)
        if head == "":
            return
        n_lines += 1
        if n_lines > max_lines:
            raise ValueError("Refused: the log has more lines than the bound of this program")
        rest = head
        while not rest.endswith("\n"):
            rest = handle.readline(65_536)
            if rest == "":
                break
        yield head


def read_who_and_kind_of_log_entries(log_path, wanted_numbers):
    """Reads the log line by line under a bound and returns `{number: [(who, kind), ...]}` for the wanted entry numbers (an entry line starts `| number | time | who | kind |`). Nothing of the log is printed. Pure given file state."""
    path = Path(log_path)
    if not path.is_file():
        raise ValueError("Refused: the log of decisions is missing")
    wanted = set(int(n) for n in wanted_numbers)
    found = {}
    entry_re = re.compile(r"^\|\s*([0-9]{1,9})\s*\|[^|]*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|")
    with open(path, encoding="utf-8", errors="replace", newline="") as handle:
        for head in _iter_log_line_heads(handle):
            m = entry_re.match(head)
            if m and int(m.group(1)) in wanted:
                found.setdefault(int(m.group(1)), []).append((m.group(2), m.group(3)))
    return found


def validate_authorizing_log_entries(log_path, text):
    """Returns the normalised text (`"320, 321"`) when it names at least one number, every number is exactly one entry of the log, and at least one of them is an entry of `Student` with kind `decided` or `ordered`. Raises ValueError otherwise."""
    numbers = parse_authorizing_log_entries_text(text)
    found = read_who_and_kind_of_log_entries(log_path, numbers)
    missing = [n for n in numbers if n not in found]
    if missing:
        raise ValueError(f"Refused: {len(missing)} of the {len(numbers)} numbers in authorized_by_log_entries are not entries of the log")
    ambiguous = [n for n in numbers if len(found[n]) != 1]
    if ambiguous:
        raise ValueError(f"Refused: {len(ambiguous)} of the numbers in authorized_by_log_entries stand on more than one line of the log")
    if not any(found[n][0][0] == "Student" and found[n][0][1] in ("decided", "ordered") for n in numbers):
        raise ValueError("Refused: none of the entries in authorized_by_log_entries is an entry of the student with kind decided or ordered")
    return ", ".join(str(n) for n in numbers)


# ----------------------------------------------------------------------------------------------------------------------
# Paths and files.
# ----------------------------------------------------------------------------------------------------------------------

def ledger_path_of(paths):
    return paths["processed_dir"] / "locks" / "opening_ledger.tsv"


def log_path_of(paths):
    return paths["project_dir"] / LOG_FILE_NAME


def roster_lock_path(paths, version):
    return paths["processed_dir"] / "locks" / f"stage6_roster_lock_v{int(version)}.json"


def roster_lock_snapshot_path(paths, version):
    return paths["pipeline_dir"] / SNAPSHOT_DIR_NAME / f"stage6_roster_lock_v{int(version)}.json"


def step_dir_of(paths, step_id):
    return paths["processed_dir"] / s6.DEFAULT_STAGE6_OUT_SUBDIR / SEQUENCE_SUBDIR / step_id


def results_full_path(paths, step_id):
    return step_dir_of(paths, step_id) / "results_full.json"


def completion_record_path(paths, step_id):
    return step_dir_of(paths, step_id) / f"stage6_step_completion_{step_id}.json"


def tracked_summary_path(paths, step_id):
    return paths["pipeline_dir"] / SNAPSHOT_DIR_NAME / f"stage6_sequenced_{step_id}_summary.json"


def relative_to_repo(paths, path):
    """Returns the path relative to the repository root in POSIX form; raises ValueError when it lies outside. Pure function."""
    return Path(path).resolve().relative_to(Path(paths["repo_root"]).resolve()).as_posix()


def write_new_file_exclusive(path, data):
    """Creates a new file with exclusive creation and writes `data` (bytes). A file that exists is never overwritten: a frozen name raises through `assert_not_frozen_overwrite`, any other name raises LockViolationError."""
    target = Path(path)
    if target.exists():
        assert_not_frozen_overwrite(target)
        raise LockViolationError(f"Refused: the file {target.name} exists and is never overwritten")
    target.parent.mkdir(parents=True, exist_ok=True)
    with open(target, "xb") as handle:
        handle.write(data)
    return target


def write_new_file_or_keep_identical(path, data):
    """Creates the file as `write_new_file_exclusive` does; when it exists with exactly this content it is kept (`"kept_identical"`), and when it exists with other content the call raises LockViolationError. Returns `"written"` or `"kept_identical"`."""
    target = Path(path)
    if target.is_file():
        if sha256_file(target) == sha256_bytes(data):
            return "kept_identical"
        assert_not_frozen_overwrite(target)
        raise LockViolationError(f"Refused: the file {target.name} exists with other content and is never overwritten")
    write_new_file_exclusive(target, data)
    return "written"


def load_json_bounded(path, max_bytes=MAX_JSON_BYTES):
    """Loads a JSON file that is not larger than `max_bytes`. Pure given file state."""
    p = Path(path)
    if p.stat().st_size > max_bytes:
        raise ValueError(f"The file {p.name} is larger than the bound of this program")
    return json.loads(p.read_text(encoding="utf-8"))


def _next_free_path(directory, stem, suffix, limit=MAX_FAILED_ATTEMPTS):
    """Returns the first of `stem_1suffix`, `stem_2suffix`, ... that does not exist in `directory`."""
    for n in range(1, limit + 1):
        candidate = Path(directory) / f"{stem}_{n}{suffix}"
        if not candidate.exists():
            return candidate, n
    raise RuntimeError("Too many numbered files of one kind")


# ----------------------------------------------------------------------------------------------------------------------
# Adapters.
# ----------------------------------------------------------------------------------------------------------------------

def resolve_adapters(adapters):
    """Returns the adapter object: the one passed in, or the module `stages.stage6_model_adapters` imported now. Raises ValueError that says so when that module is missing, and when a required adapter function is missing."""
    if adapters is None:
        try:
            adapters = importlib.import_module(ADAPTERS_MODULE_NAME)
        except ModuleNotFoundError as exc:
            if exc.name == ADAPTERS_MODULE_NAME:
                raise ValueError(
                    f"Refused: no adapters were passed and the module {ADAPTERS_MODULE_NAME} does not exist yet; this action needs the model adapters"
                ) from exc
            raise
    missing = [name for name in REQUIRED_ADAPTER_FUNCTIONS if not callable(getattr(adapters, name, None))]
    if missing:
        raise ValueError(f"Refused: the adapters lack {len(missing)} required function(s): {', '.join(missing)}")
    return adapters


def _adapters_reference(adapters):
    """Returns what a worker process needs to get the adapters: the name of a module, or the object itself (which must then be picklable)."""
    if isinstance(adapters, types.ModuleType):
        return ("module", adapters.__name__)
    return ("object", adapters)


def _adapters_from_reference(reference):
    kind, value = reference
    return importlib.import_module(value) if kind == "module" else value


def stored_model_path(paths, adapters, entry, view_key, train_cutoff_month):
    """Returns the path of the stored model of an entry and view: `<adapter artifact dir>/<file-safe entry key>__<view>.pkl`."""
    return Path(adapters.artifact_dir_for_entry(paths, entry, train_cutoff_month=train_cutoff_month)) / f"{file_safe_entry_key(entry['entry_key'])}__{view_key}.pkl"


def fingerprint_file_path(artifact_path):
    """Returns the path of the fingerprint file written beside a stored model (same name, ending `.fingerprint.json`)."""
    p = Path(artifact_path)
    return p.with_name(p.name[: -len(".pkl")] + ".fingerprint.json")


def assert_artifact_dirs_differ_by_cutoff(paths, adapters, roster=None):
    """Refuses when the adapter gives the same folder for the stored models of the two training ranges of an entry (variants fitted on another training range live in their own folders)."""
    for entry in (STAGE6_ROSTER_V1 if roster is None else roster):
        d18 = Path(adapters.artifact_dir_for_entry(paths, entry, train_cutoff_month=FREEZE_TRAIN_CUTOFF)).resolve()
        d22 = Path(adapters.artifact_dir_for_entry(paths, entry, train_cutoff_month=REFIT_TRAIN_CUTOFF)).resolve()
        if d18 == d22:
            raise LockViolationError("Refused: the adapters give one folder for the stored models of both training ranges of an entry")
    return True


# ----------------------------------------------------------------------------------------------------------------------
# Code manifest and git state.
# ----------------------------------------------------------------------------------------------------------------------

def list_code_manifest_paths(paths, adapters):
    """Returns the sorted repository-relative paths of the code manifest: every `.py` file under `core`, `stages` and (if it exists) `sources` of the pipeline folder, `run_data_pipeline.py`, `gate1_parameters_v5.json`, `d02_preregistration_v2.json`, and the adapter's `code_files_to_freeze`; test files (`test_*.py`, anything in a folder `tests`) and `__pycache__` are left out. Raises ValueError when a required file is missing or a path of the adapter leaves the repository or enters `Secrets`."""
    pipeline_dir = Path(paths["pipeline_dir"])
    repo_root = Path(paths["repo_root"]).resolve()
    collected = set()

    def _is_test_file(rel_posix):
        parts = rel_posix.split("/")
        return parts[-1].startswith("test_") or "tests" in parts[:-1] or "__pycache__" in parts

    for folder in ("core", "stages", "sources"):
        base = pipeline_dir / folder
        if not base.is_dir():
            if folder == "sources":
                continue
            raise ValueError(f"Refused: the pipeline folder {folder} is missing")
        for n, p in enumerate(base.rglob("*.py"), start=1):
            if n > MAX_CODE_MANIFEST_FILES:
                raise ValueError("Refused: more code files than the bound of this program")
            rel = relative_to_repo(paths, p)
            if p.is_file() and not _is_test_file(rel):
                collected.add(rel)
    for name in ("run_data_pipeline.py", "gate1_parameters_v5.json", "d02_preregistration_v2.json"):
        p = pipeline_dir / name
        if not p.is_file():
            raise ValueError(f"Refused: the file {name} of the code manifest is missing")
        collected.add(relative_to_repo(paths, p))
    for raw in adapters.code_files_to_freeze(paths["repo_root"]):
        rel_path = Path(str(raw))
        if rel_path.is_absolute() or ".." in rel_path.parts or "Secrets" in rel_path.parts:
            raise ValueError("Refused: a code file named by the adapters is not a repository-relative path outside Secrets")
        full = (repo_root / rel_path)
        if not full.is_file():
            raise ValueError("Refused: a code file named by the adapters is missing")
        rel = rel_path.as_posix()
        if not _is_test_file(rel):
            collected.add(rel)
    if len(collected) > MAX_CODE_MANIFEST_FILES:
        raise ValueError("Refused: more code files than the bound of this program")
    return sorted(collected)


def build_code_manifest(paths, adapters):
    """Returns `{repository-relative path: SHA-256}` for the files of `list_code_manifest_paths`. Pure given file state."""
    repo_root = Path(paths["repo_root"]).resolve()
    return {rel: sha256_file(repo_root / rel) for rel in list_code_manifest_paths(paths, adapters)}


def code_manifest_sha256(manifest):
    """Returns one SHA-256 over the sorted `path<TAB>hash` lines of a code manifest. Pure function."""
    return sha256_bytes("".join(f"{rel}\t{manifest[rel]}\n" for rel in sorted(manifest)).encode("utf-8"))


def diff_code_manifests(old_manifest, new_manifest):
    """Returns the sorted paths that were added, removed or whose hash differs between two code manifests. Pure function."""
    return sorted(rel for rel in set(old_manifest) | set(new_manifest) if old_manifest.get(rel) != new_manifest.get(rel))


def parse_git_status_porcelain_z(text):
    """Returns the paths named by the output of `git status --porcelain -z` (the second path of a rename or copy entry, which is the original name, is skipped). Pure function."""
    out = []
    tokens = text.split("\0")
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        i += 1
        if len(tok) < 4:
            continue
        status, path = tok[:2], tok[3:]
        out.append(path)
        if "R" in status or "C" in status:
            i += 1
    return out


def read_git_state_of_paths(repo_root, relative_paths):
    """Default `git_state_fn`: runs the read-only commands `git rev-parse HEAD` and `git status --porcelain --ignored --untracked-files=all -z -- <paths>` and returns `{"git_commit": text or "unknown", "paths_not_tracked_or_modified": [...]}`. A path that git lists (modified, staged, untracked or ignored) is not clean. Raises ValueError when git cannot answer."""
    try:
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(repo_root), capture_output=True, text=True, check=False, timeout=30)
    except (OSError, subprocess.SubprocessError) as exc:
        raise ValueError("Refused: git is not available to check the code files") from exc
    commit = head.stdout.strip() if head.returncode == 0 and head.stdout.strip() else "unknown"
    not_clean = set()
    rel_list = list(relative_paths)
    for start in range(0, len(rel_list), 100):
        chunk = rel_list[start : start + 100]
        try:
            proc = subprocess.run(
                ["git", "status", "--porcelain", "--ignored", "--untracked-files=all", "-z", "--", *chunk],
                cwd=str(repo_root), capture_output=True, text=True, check=False, timeout=120,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise ValueError("Refused: git is not available to check the code files") from exc
        if proc.returncode != 0:
            raise ValueError("Refused: git status could not check the code files")
        not_clean.update(parse_git_status_porcelain_z(proc.stdout))
    return {"git_commit": commit, "paths_not_tracked_or_modified": sorted(not_clean)}


def read_library_versions():
    """Returns the Python version and the installed versions of numpy, scipy, scikit-learn and pandas (`not_installed` when a library is absent)."""
    versions = {}
    for name in ("numpy", "scipy", "scikit-learn", "pandas"):
        try:
            versions[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            versions[name] = "not_installed"
    return {"python_version": sys.version.split()[0], "library_versions": versions}


# ----------------------------------------------------------------------------------------------------------------------
# Fitting, fingerprints and stored models.
# ----------------------------------------------------------------------------------------------------------------------

def canonical_copy_for_storage(node, np, _where="model"):
    """Returns a copy of a frozen-model value built so that its pickle bytes depend on the values only: containers are rebuilt at every position, every text is interned, numpy arrays are copied in C order. Accepts dict, list, tuple, str, bytes, bool, int, float, None, and numpy arrays and scalars of a numeric, boolean or text dtype; anything else (a set, an object array, another class) raises ValueError that names the place. Pure function."""
    if isinstance(node, dict):
        return {canonical_copy_for_storage(k, np, f"{_where} key"): canonical_copy_for_storage(v, np, f"{_where}.{k}") for k, v in node.items()}
    if isinstance(node, list):
        return [canonical_copy_for_storage(v, np, f"{_where}[]") for v in node]
    if isinstance(node, tuple):
        return tuple(canonical_copy_for_storage(v, np, f"{_where}()") for v in node)
    if isinstance(node, str):
        return sys.intern(str(node))
    if isinstance(node, (bool, int, float, bytes)) or node is None:
        return node
    if isinstance(node, np.ndarray):
        if node.dtype.kind not in "biufcUS":
            raise ValueError(f"A stored model value at {_where} is a numpy array of a dtype that this program does not store")
        return np.array(node, copy=True, order="C")
    if isinstance(node, np.generic):
        if node.dtype.kind not in "biufcUS":
            raise ValueError(f"A stored model value at {_where} is a numpy scalar of a dtype that this program does not store")
        return node
    raise ValueError(f"A stored model value at {_where} has the type {type(node).__name__}; only Python builtins and numpy objects are stored")


def sha256_of_float64_array(values, np):
    """Returns the SHA-256 of an array's values as float64 little-endian bytes. Pure function."""
    return sha256_bytes(np.ascontiguousarray(np.asarray(values, dtype="<f8")).tobytes())


def compare_training_predictions(stored_m, stored_z, new_m, new_z, np, *, tolerance=TRAIN_PREDICTION_TOLERANCE):
    """Compares recomputed training-row predictions with the stored ones. Returns `{"mode": "identical_bytes", "max_abs_difference": 0.0}`, or `{"mode": "within_tolerance", ...}` when the largest absolute difference is at most `tolerance`; raises LockViolationError otherwise (also for another length or a value that is not finite). Pure function."""
    pairs = []
    for stored, new in ((stored_m, new_m), (stored_z, new_z)):
        a = np.asarray(stored, dtype="<f8").ravel()
        b = np.asarray(new, dtype="<f8").ravel()
        if a.shape != b.shape:
            raise LockViolationError("Refused: the recomputed training-row predictions of a stored model have another length than the stored ones")
        if not (np.all(np.isfinite(a)) and np.all(np.isfinite(b))):
            raise LockViolationError("Refused: training-row predictions of a stored model are not finite")
        pairs.append((a, b))
    if all(a.tobytes() == b.tobytes() for a, b in pairs):
        return {"mode": "identical_bytes", "max_abs_difference": 0.0}
    max_diff = max(float(np.max(np.abs(a - b))) if a.size else 0.0 for a, b in pairs)
    if max_diff <= float(tolerance):
        return {"mode": "within_tolerance", "max_abs_difference": max_diff}
    raise LockViolationError(f"Refused: the recomputed training-row predictions of a stored model differ from the stored ones by up to {max_diff:.3e}, more than {float(tolerance):.1e}")


def _features_of_model(model):
    for key in ("selected_features", "feature_columns"):
        if key in model:
            return key, [str(x) for x in model[key]]
    raise ValueError("A frozen model holds neither selected_features nor feature_columns")


def build_model_fingerprint(*, entry, view_key, train_quadrant, train_cutoff_month, is_refit_variant, model, pred_m, pred_z, artifact_relative_path, artifact_sha256, manifest_sha256, np):
    """Builds the fingerprint of one stored model from the frozen-model dictionary, its training-row predictions and its artifact. It holds counts, hashes, settings and four aggregate numbers; no row and no identifier. Pure function."""
    features_key, features = _features_of_model(model)
    pm = np.asarray(pred_m, dtype=np.float64).ravel()
    pz = np.asarray(pred_z, dtype=np.float64).ravel()
    return to_json_safe({
        "entry_key": entry["entry_key"],
        "result_id": result_id_for(entry["entry_key"], train_cutoff_month),
        "view": view_key,
        "train_quadrant": train_quadrant,
        "train_cutoff_month": train_cutoff_month,
        "is_refit_variant": bool(is_refit_variant),
        "n_train_rows": int(pm.size),
        "train_row_keys_sha256": str(model["train_row_keys_sha256"]),
        "features_source_key": features_key,
        "features": features,
        "best_hparams": model["best_hparams"],
        "hparam_selection_mode": model["hparam_selection_mode"],
        "inner_cv_kind": model["inner_cv_kind"],
        "n_params": int(model["n_params"]),
        "fixed_m_df": float(model["fixed_m_df"]),
        "calibration_row_coverage": model["calibration_row_coverage"],
        "n_calibration_rows": int(np.asarray(model["cal_idx"]).size),
        "train_pred_m_sha256": sha256_of_float64_array(pm, np),
        "train_pred_z_sha256": sha256_of_float64_array(pz, np),
        "train_pred_m_mean": float(np.mean(pm)),
        "train_pred_m_sd": float(np.std(pm)),
        "train_pred_z_mean": float(np.mean(pz)),
        "train_pred_z_sd": float(np.std(pz)),
        "artifact_relative_path": artifact_relative_path,
        "artifact_sha256": artifact_sha256,
        "code_manifest_sha256_at_fit": manifest_sha256,
    })


def fit_fingerprint_and_store_entry(paths, adapters, entry, *, view_key, train_quadrant, train_cutoff_month, is_refit_variant, fit_parameters, manifest_sha256):
    """Fits one roster entry and view on the training quadrant through the adapter, computes its training-row predictions, stores the model (the dictionary without the two row lists, plus the two prediction arrays, pickled) and a fingerprint file beside it, and returns the fingerprint (never rows).

    When the stored model and its fingerprint file exist already (an earlier attempt was interrupted), nothing is fitted or written: the fingerprint file is returned when the artifact has the SHA-256 it names and it was written under the same code manifest; otherwise the call raises LockViolationError (the files are never overwritten or deleted; the student decides what happens to them).
    """
    np, _, _, _ = _require_scientific_stack()
    artifact_path = stored_model_path(paths, adapters, entry, view_key, train_cutoff_month)
    fp_path = fingerprint_file_path(artifact_path)
    if artifact_path.exists() or fp_path.exists():
        if not (artifact_path.is_file() and fp_path.is_file()):
            raise LockViolationError("Refused: a stored model exists without its fingerprint file (or the reverse) from an interrupted attempt; it is never overwritten")
        fingerprint = load_json_bounded(fp_path)
        expected = {
            "entry_key": entry["entry_key"], "view": view_key, "train_quadrant": train_quadrant, "train_cutoff_month": train_cutoff_month,
            "is_refit_variant": bool(is_refit_variant), "code_manifest_sha256_at_fit": manifest_sha256,
            "artifact_relative_path": relative_to_repo(paths, artifact_path), "artifact_sha256": sha256_file(artifact_path),
        }
        if any(fingerprint.get(k) != v for k, v in expected.items()):
            raise LockViolationError("Refused: a stored model of an earlier attempt does not fit this run (another code manifest, another training range or a changed file); it is never overwritten")
        return fingerprint

    model = adapters.fit_entry_on_training_quadrant(
        paths["repo_root"], entry, view_key=view_key, train_quadrant=train_quadrant, is_refit_variant=bool(is_refit_variant), fit_parameters=dict(fit_parameters),
    )
    missing = [k for k in REQUIRED_FROZEN_MODEL_KEYS if k not in model]
    if missing:
        raise ValueError(f"A frozen model lacks {len(missing)} guaranteed key(s): {', '.join(missing)}")
    if any(str(k).startswith("stage6_") for k in model):
        raise ValueError("A frozen model uses a key that starts with stage6_, which this program reserves")
    if str(model["cutoff_month"]) != train_cutoff_month:
        raise ValueError("A frozen model names another cutoff month than the one it was fitted for")
    n_train = len(model["train_rows_ref"])
    cal_idx = np.asarray(model["cal_idx"]).ravel()
    if cal_idx.size != len(model["cal_rows_ref"]) or (cal_idx.size and (int(cal_idx.min()) < 0 or int(cal_idx.max()) >= n_train)):
        raise ValueError("The calibration positions of a frozen model do not fit its row lists")
    pred = adapters.predict_training_rows(entry, model, view_key=view_key)
    pm = np.asarray(pred["pred_m"], dtype=np.float64).ravel()
    pz = np.asarray(pred["pred_z"], dtype=np.float64).ravel()
    if pm.size != n_train or pz.size != n_train or not (np.all(np.isfinite(pm)) and np.all(np.isfinite(pz))):
        raise ValueError("The training-row predictions of a frozen model have the wrong length or are not finite")

    stored = canonical_copy_for_storage({k: v for k, v in model.items() if k not in ROW_LIST_MODEL_KEYS}, np)
    stored[STORED_PRED_M_KEY] = np.array(pm, dtype="<f8", copy=True, order="C")
    stored[STORED_PRED_Z_KEY] = np.array(pz, dtype="<f8", copy=True, order="C")
    stored[STORED_INFO_KEY] = canonical_copy_for_storage({
        "entry_key": entry["entry_key"], "view": view_key, "train_quadrant": train_quadrant, "train_cutoff_month": train_cutoff_month,
        "is_refit_variant": bool(is_refit_variant), "code_manifest_sha256_at_fit": manifest_sha256,
    }, np)
    data = pickle.dumps(stored, protocol=PICKLE_PROTOCOL)
    if len(data) > MAX_ARTIFACT_BYTES:
        raise ValueError("A stored model is larger than the bound of this program")
    fingerprint = build_model_fingerprint(
        entry=entry, view_key=view_key, train_quadrant=train_quadrant, train_cutoff_month=train_cutoff_month, is_refit_variant=is_refit_variant,
        model=model, pred_m=pm, pred_z=pz, artifact_relative_path=relative_to_repo(paths, artifact_path), artifact_sha256=sha256_bytes(data),
        manifest_sha256=manifest_sha256, np=np,
    )
    write_new_file_exclusive(artifact_path, data)
    write_new_file_exclusive(fp_path, json_text(fingerprint).encode("utf-8"))
    return fingerprint


def _fit_fingerprint_and_store_task(task):
    """Entry point of a worker process: rebuilds the paths and the adapters from the task and returns only the fingerprint."""
    repo_root, adapters_reference, entry, view_key, train_quadrant, train_cutoff_month, is_refit_variant, fit_parameters, manifest_sha256 = task
    return fit_fingerprint_and_store_entry(
        build_project_paths(repo_root), _adapters_from_reference(adapters_reference), entry,
        view_key=view_key, train_quadrant=train_quadrant, train_cutoff_month=train_cutoff_month,
        is_refit_variant=is_refit_variant, fit_parameters=fit_parameters, manifest_sha256=manifest_sha256,
    )


def fit_fingerprint_and_store_all_entries(paths, adapters, *, train_quadrant, train_cutoff_month, is_refit_variant, workers, manifest_sha256):
    """Fits, fingerprints and stores every roster entry and view on one training quadrant and returns the fingerprints in the order roster by views. With `workers == 1` everything runs in the calling process; otherwise in at most `workers` spawned worker processes, each of which returns only a fingerprint. The number of tasks is the roster size times the number of views."""
    if train_quadrant not in read_authorized_lists(ledger_path_of(paths))["authorized_open"]:
        raise LockViolationError("Refused: the training quadrant of the fit is not open in the ledger")
    tasks = [
        (str(paths["repo_root"]), None, dict(entry), view_key, train_quadrant, train_cutoff_month, bool(is_refit_variant), dict(STAGE6_FIT_PARAMETERS_V1[entry["workspace"]]), manifest_sha256)
        for entry in STAGE6_ROSTER_V1 for view_key in STAGE6_VIEWS_V1
    ]
    if int(workers) == 1:
        return [
            fit_fingerprint_and_store_entry(
                paths, adapters, t[2], view_key=t[3], train_quadrant=t[4], train_cutoff_month=t[5], is_refit_variant=t[6], fit_parameters=t[7], manifest_sha256=t[8],
            )
            for t in tasks
        ]
    reference = _adapters_reference(adapters)
    tasks = [(t[0], reference) + t[2:] for t in tasks]
    with concurrent.futures.ProcessPoolExecutor(max_workers=min(int(workers), len(tasks)), mp_context=multiprocessing.get_context("spawn")) as pool:
        return list(pool.map(_fit_fingerprint_and_store_task, tasks))


def verify_stored_model_artifact_hashes(paths, fingerprints):
    """Checks that the stored model file of every fingerprint exists with the recorded SHA-256. Raises LockViolationError with counts otherwise. Reads no row of any quadrant."""
    repo_root = Path(paths["repo_root"]).resolve()
    missing = changed = 0
    for fp in fingerprints:
        p = repo_root / fp["artifact_relative_path"]
        if not p.is_file():
            missing += 1
        elif sha256_file(p) != fp["artifact_sha256"]:
            changed += 1
    if missing or changed:
        raise LockViolationError(f"Refused: of {len(fingerprints)} stored models, {missing} are missing and {changed} have another SHA-256 than recorded")
    return len(fingerprints)


def load_and_verify_stored_model(paths, adapters, entry, view_key, fingerprint, *, train_quadrant):
    """Loads one stored model whose file has the recorded SHA-256, re-attaches the training rows through the adapter (`train_row_keys_sha256` must match; `cal_rows_ref` from `cal_idx`), recomputes the training-row predictions and compares them with the stored arrays (`compare_training_predictions`). Returns `(frozen_model, verification)`; raises LockViolationError at the first mismatch."""
    np, _, _, _ = _require_scientific_stack()
    artifact_path = Path(paths["repo_root"]).resolve() / fingerprint["artifact_relative_path"]
    expected_path = stored_model_path(paths, adapters, entry, view_key, fingerprint["train_cutoff_month"]).resolve()
    if artifact_path.resolve() != expected_path:
        raise LockViolationError("Refused: the recorded path of a stored model is not the path the adapters give for it")
    if not artifact_path.is_file() or artifact_path.stat().st_size > MAX_ARTIFACT_BYTES:
        raise LockViolationError("Refused: a stored model file is missing or larger than the bound of this program")
    if sha256_file(artifact_path) != fingerprint["artifact_sha256"]:
        raise LockViolationError("Refused: a stored model file has another SHA-256 than recorded")
    with open(artifact_path, "rb") as handle:
        stored = pickle.load(handle)
    info = stored.get(STORED_INFO_KEY) or {}
    if info.get("entry_key") != entry["entry_key"] or info.get("view") != view_key or info.get("train_quadrant") != train_quadrant:
        raise LockViolationError("Refused: a stored model file belongs to another entry, view or training quadrant")
    attached = adapters.load_training_rows_for_entry(paths["repo_root"], entry, view_key=view_key, train_quadrant=train_quadrant)
    train_rows = attached["train_rows"]
    if not (str(attached["train_row_keys_sha256"]) == str(stored["train_row_keys_sha256"]) == str(fingerprint["train_row_keys_sha256"])):
        raise LockViolationError("Refused: the training rows on disk are not the rows a stored model was fitted on (other row-key hash)")
    cal_idx = np.asarray(stored["cal_idx"]).ravel()
    if len(train_rows) != int(fingerprint["n_train_rows"]) or (cal_idx.size and int(cal_idx.max()) >= len(train_rows)):
        raise LockViolationError("Refused: the number of training rows on disk does not fit a stored model")
    model = {k: v for k, v in stored.items() if k not in (STORED_PRED_M_KEY, STORED_PRED_Z_KEY, STORED_INFO_KEY)}
    model["train_rows_ref"] = train_rows
    model["cal_rows_ref"] = [train_rows[int(i)] for i in cal_idx]
    pred = adapters.predict_training_rows(entry, model, view_key=view_key)
    comparison = compare_training_predictions(stored[STORED_PRED_M_KEY], stored[STORED_PRED_Z_KEY], pred["pred_m"], pred["pred_z"], np)
    verification = {
        "result_id": fingerprint["result_id"], "view": view_key, "artifact_sha256": fingerprint["artifact_sha256"],
        "n_train_rows": len(train_rows), "train_prediction_check": comparison["mode"], "train_prediction_max_abs_difference": comparison["max_abs_difference"],
    }
    return model, verification


# ----------------------------------------------------------------------------------------------------------------------
# The roster lock.
# ----------------------------------------------------------------------------------------------------------------------

def list_roster_lock_versions(paths):
    """Returns the sorted version numbers of the roster lock files found in the locks folder and in the snapshot folder."""
    versions = set()
    for folder in (paths["processed_dir"] / "locks", paths["pipeline_dir"] / SNAPSHOT_DIR_NAME):
        if not Path(folder).is_dir():
            continue
        for n, p in enumerate(Path(folder).glob("stage6_roster_lock_v*.json"), start=1):
            if n > MAX_LOCK_VERSIONS:
                raise RuntimeError("More roster lock files than the bound of this program")
            m = re.fullmatch(r"stage6_roster_lock_v([0-9]+)\.json", p.name)
            if m:
                versions.add(int(m.group(1)))
    return sorted(versions)


def lock_ledger_event_type(version):
    """Returns the ledger event type that records a roster lock version. Pure function."""
    return "STAGE6_ROSTER_LOCKED_V1" if int(version) == 1 else f"STAGE6_ROSTER_LOCK_AMENDED_V{int(version)}"


def lock_ledger_scope(lock_sha256):
    """Returns the scope cell of a roster lock row: `roster_lock_sha256_` and the first 16 hex digits of the lock file's SHA-256. Pure function."""
    return f"roster_lock_sha256_{str(lock_sha256)[:16]}"


def constants_as_lock_content():
    """Returns the three constants, the views, the subsets and the rule texts in the JSON form in which the lock holds them. Pure function."""
    return to_json_safe({
        "roster": STAGE6_ROSTER_V1,
        "fit_parameters": STAGE6_FIT_PARAMETERS_V1,
        "sequence_plan": STAGE6_SEQUENCE_PLAN_V1,
        "views": STAGE6_VIEWS_V1,
        "tw_test_subsets": STAGE6_TW_TEST_SUBSETS_V1,
        "rule_texts": STAGE6_RULE_TEXTS_V1,
    })


def load_roster_lock_chain(paths):
    """Loads every roster lock version and verifies the chain: versions 1..k without a gap; each file names its own version; version j+1 holds the SHA-256 of the file of version j and the same model fingerprints, roster, fit parameters, plan and rule texts; the snapshot copy of each version is identical to the lock file. Returns `{"highest_version", "docs", "sha256"}`. Raises LockViolationError otherwise, and when no lock exists."""
    versions = list_roster_lock_versions(paths)
    if not versions:
        raise LockViolationError("Refused: no roster lock exists yet (action freeze comes first)")
    if versions != list(range(1, len(versions) + 1)):
        raise LockViolationError("Refused: the roster lock versions on disk have a gap")
    docs, hashes = {}, {}
    for v in versions:
        p = roster_lock_path(paths, v)
        snap = roster_lock_snapshot_path(paths, v)
        if not p.is_file() or not snap.is_file():
            raise LockViolationError(f"Refused: roster lock version {v} is missing in the locks folder or in the snapshot folder")
        hashes[v] = sha256_file(p)
        if sha256_file(snap) != hashes[v]:
            raise LockViolationError(f"Refused: the snapshot copy of roster lock version {v} differs from the lock file")
        docs[v] = load_json_bounded(p)
        if docs[v].get("lock_version") != v or docs[v].get("schema_version") != ROSTER_LOCK_SCHEMA:
            raise LockViolationError(f"Refused: the file of roster lock version {v} names another version or schema")
        if v == 1:
            if docs[v].get("previous_lock_file_sha256") is not None:
                raise LockViolationError("Refused: roster lock version 1 names a previous lock")
        else:
            if docs[v].get("previous_lock_file_sha256") != hashes[v - 1]:
                raise LockViolationError(f"Refused: roster lock version {v} does not hold the SHA-256 of version {v - 1}")
            for key in ("model_fingerprints", "roster", "fit_parameters", "sequence_plan", "views", "tw_test_subsets", "rule_texts"):
                if docs[v].get(key) != docs[v - 1].get(key):
                    raise LockViolationError(f"Refused: roster lock version {v} changes {key} of version {v - 1}")
    return {"highest_version": versions[-1], "docs": docs, "sha256": hashes}


def assert_lock_matches_constants(lock_doc):
    """Refuses when the roster, the fit parameters, the plan, the views, the subsets or the rule texts of this module differ from the lock. Pure function."""
    current = constants_as_lock_content()
    changed = [k for k in current if lock_doc.get(k) != current[k]]
    if changed:
        raise LockViolationError(f"Refused: {len(changed)} of the frozen constants of the program differ from the roster lock: {', '.join(changed)}")
    return True


def count_lock_rows_in_ledger(paths, chain):
    """Returns `{version: number of ledger rows that record it}` for every lock version of the chain."""
    return {
        v: count_ledger_rows_with_event_and_scope(ledger_path_of(paths), lock_ledger_event_type(v), lock_ledger_scope(chain["sha256"][v]))
        for v in chain["docs"]
    }


def load_recorded_lock(paths):
    """Returns the highest roster lock version when the chain verifies, every version is recorded in the ledger by exactly one row, and the lock holds the constants of this module: `{"version", "sha256", "doc", "chain"}`. Raises LockViolationError otherwise."""
    chain = load_roster_lock_chain(paths)
    rows = count_lock_rows_in_ledger(paths, chain)
    not_recorded = [v for v, n in rows.items() if n == 0]
    if not_recorded:
        raise LockViolationError(f"Refused: {len(not_recorded)} roster lock version(s) are not recorded in the ledger yet (action record-freeze)")
    if any(n != 1 for n in rows.values()):
        raise LockViolationError("Refused: a roster lock version is recorded in the ledger more than once")
    k = chain["highest_version"]
    assert_lock_matches_constants(chain["docs"][k])
    return {"version": k, "sha256": chain["sha256"][k], "doc": chain["docs"][k], "chain": chain}


def write_roster_lock_files(paths, version, lock_doc):
    """Checks the lock document for private identifiers and home paths, then creates the lock file and its snapshot copy with exclusive creation. Returns `(bytes written, SHA-256)`."""
    data = serialise_roster_lock(lock_doc)
    write_new_file_exclusive(roster_lock_path(paths, version), data)
    write_new_file_exclusive(roster_lock_snapshot_path(paths, version), data)
    return data, sha256_bytes(data)


def serialise_roster_lock(lock_doc):
    """Returns the bytes of a roster lock file after the privacy checks. Pure function."""
    assert_no_private_identifiers(lock_doc)
    text = json_text(lock_doc)
    if HOME_LEAK_RE.search(text) or "/home/" in text:
        raise RuntimeError("Privacy violation: a home path in the roster lock")
    return text.encode("utf-8")


# ----------------------------------------------------------------------------------------------------------------------
# Completion records and their chain.
# ----------------------------------------------------------------------------------------------------------------------

def verify_step_completion_record(paths, step, *, expected_previous_sha256, lock_chain):
    """Verifies the completion record of one step. Returns `{"state": "missing"}`, or `{"state": "verified", "sha256", "doc"}`, or `{"state": "not_verified", "reason"}`.

    A record verifies when it names the step, when its `previous_record_sha256` equals `expected_previous_sha256` (the SHA-256 of the previous step's record; for the first step of the plan None is passed and the record must hold the SHA-256 of the roster lock version it names), when the lock version it names exists with the SHA-256 it names, and when every listed output file exists with the recorded SHA-256.
    """
    path = completion_record_path(paths, step["step_id"])
    if not path.is_file():
        return {"state": "missing"}
    try:
        doc = load_json_bounded(path)
    except (ValueError, OSError):
        return {"state": "not_verified", "reason": "the record cannot be read as JSON"}
    if doc.get("schema_version") != COMPLETION_SCHEMA or doc.get("step_id") != step["step_id"]:
        return {"state": "not_verified", "reason": "the record names another step or schema"}
    lock_version = doc.get("lock_version")
    if lock_version not in lock_chain["sha256"] or lock_chain["sha256"][lock_version] != doc.get("lock_sha256"):
        return {"state": "not_verified", "reason": "the roster lock version named by the record does not exist with the recorded SHA-256"}
    previous = doc.get("lock_sha256") if expected_previous_sha256 is None else expected_previous_sha256
    if doc.get("previous_record_sha256") != previous:
        return {"state": "not_verified", "reason": "the record does not hold the SHA-256 of the record before it"}
    repo_root = Path(paths["repo_root"]).resolve()
    outputs = doc.get("output_files")
    if not isinstance(outputs, dict) or not outputs:
        return {"state": "not_verified", "reason": "the record lists no output file"}
    for rel, recorded in outputs.items():
        p = repo_root / rel
        if not p.is_file() or sha256_file(p) != recorded:
            return {"state": "not_verified", "reason": "an output file is missing or has another SHA-256 than recorded"}
    return {"state": "verified", "sha256": sha256_file(path), "doc": doc}


def verify_completion_chain(paths, lock_chain, plan=None):
    """Verifies the completion records of the plan in order and returns one entry per step: `{"step_id", "state", "sha256", "doc", "reason"}`. After the first step that is not verified, a later record cannot verify (it has no verified record before it) and is reported as `not_verified` when it exists."""
    plan = STAGE6_SEQUENCE_PLAN_V1 if plan is None else plan
    out = []
    previous_sha = None
    chain_intact = True
    for index, step in enumerate(plan):
        if chain_intact:
            res = verify_step_completion_record(paths, step, expected_previous_sha256=(None if index == 0 else previous_sha), lock_chain=lock_chain)
        else:
            res = {"state": "not_verified", "reason": "an earlier step is not complete"} if completion_record_path(paths, step["step_id"]).is_file() else {"state": "missing"}
        out.append({"step_id": step["step_id"], "state": res["state"], "sha256": res.get("sha256"), "doc": res.get("doc"), "reason": res.get("reason", "")})
        if res["state"] == "verified":
            previous_sha = res["sha256"]
        else:
            chain_intact = False
    return out


def _step_is_already_complete(chain_entries, index):
    """Returns True when the completion record of the step at `index` verifies. Pure function."""
    return chain_entries[index]["state"] == "verified"


# ----------------------------------------------------------------------------------------------------------------------
# Evaluation rows.
# ----------------------------------------------------------------------------------------------------------------------

def row_key_text(row, view_key):
    """Returns the key of an evaluation row: `entity_id|month-or-buy_month|sell_month` (the month for `tier1`, the buy month for `h1`; the sell month is empty when the row has none). Pure function."""
    month = row.get("month") if view_key == "tier1" else row.get("buy_month")
    return f"{row['entity_id']}|{month}|{row.get('sell_month') or ''}"


def sha256_of_sorted_row_keys(rows, view_key):
    """Returns the SHA-256 of the sorted row keys, one per line. The keys themselves are never written anywhere. Pure function."""
    digest = hashlib.sha256()
    for key in sorted(row_key_text(r, view_key) for r in rows):
        digest.update(key.encode("utf-8"))
        digest.update(b"\n")
    return digest.hexdigest()


def sha256_of_rows_content(rows, view_key):
    """Returns one SHA-256 over the full content of the rows in the order of their keys (per row a digest of its sorted cells, so that no second copy of the rows is held). Pure function."""
    per_row = sorted(
        (row_key_text(r, view_key), hashlib.sha256(json.dumps({str(k): ("" if v is None else str(v)) for k, v in r.items()}, sort_keys=True).encode("utf-8")).digest())
        for r in rows
    )
    digest = hashlib.sha256()
    for key, row_digest in per_row:
        digest.update(key.encode("utf-8"))
        digest.update(row_digest)
    return digest.hexdigest()


def rows_of_target_row_set(rows, target_quadrant, view_key):
    """Keeps the rows that belong to the row set of `target_quadrant`: the rows whose role column holds the role value of that quadrant in `STAGE6_QUADRANT_SPECS` (role column for `tier1`, pair-role column for `h1`). Pure function."""
    _, _, role_col, role_val, pair_col, pair_val = STAGE6_QUADRANT_SPECS[target_quadrant]
    col, val = (role_col, role_val) if view_key == "tier1" else (pair_col, pair_val)
    return [r for r in rows if r.get(col) == val]


def remove_context_rows_that_are_evaluation_rows(context_rows, eval_rows):
    """Removes from the context rows every row whose company and month are those of an evaluation row. Pure function."""
    eval_keys = {(str(r["entity_id"]), str(r.get("month") or r.get("buy_month") or "")) for r in eval_rows}
    return [r for r in context_rows if (str(r["entity_id"]), str(r.get("month") or r.get("buy_month") or "")) not in eval_keys]


def evaluation_set_specs_of_step(step):
    """Returns the evaluation sets of a scoring step as `(label, source_quadrant, target_quadrant, side, subsets)`: the step's own quadrant, or for a step of slices each `(source, target)` pair with the label `source_rows_of_target`. The locked-test side has the two company subsets, the training side one (`open_train`). Pure function."""
    if step["kind"] == "open_quadrant_and_score":
        pairs = [(step["quadrant"], step["quadrant"], step["quadrant"])]
    elif step["kind"] == "score_slices_of_open_quadrants":
        pairs = [(f"{source}_rows_of_{target}", source, target) for source, target in step["slices"]]
    else:
        raise ValueError("The step is not a scoring step")
    specs = []
    for label, source, target in pairs:
        side = STAGE6_QUADRANT_SPECS[source][0]
        if STAGE6_QUADRANT_SPECS[target][0] != side:
            raise ValueError("A slice names quadrants of two sides")
        subsets = STAGE6_TW_TEST_SUBSETS_V1 if side == "locked_test_company" else ("open_train",)
        specs.append((label, source, target, side, subsets))
    return specs


def load_evaluation_sets_of_step(paths, step, view_key):
    """Loads, for one view, the evaluation sets of a scoring step through the ledger-gated loaders: the rows of the step's own quadrant (or the rows of an already opened source quadrant that belong to the target row set), and the causal context rows for it. No other quadrant is loaded. Returns a list of dictionaries that hold the rows (for scoring) and their counts and hashes (for the records)."""
    sets = []
    for label, source, target, side, subsets in evaluation_set_specs_of_step(step):
        for subset in subsets:
            loader_subset = subset if side == "locked_test_company" else STAGE6_TW_TEST_SUBSETS_V1[0]
            rows, entity_master_rows = s6.load_authorized_stage6_quadrant_rows(paths, source, view_key, tw_test_subset=loader_subset)
            if source != target:
                rows = rows_of_target_row_set(rows, target, view_key)
            context_rows, used_quadrants = s6.load_authorized_causal_context_rows(paths, target, view_key, tw_test_subset=loader_subset)
            if source != target:
                context_rows = remove_context_rows_that_are_evaluation_rows(context_rows, rows)
            sets.append({
                "eval_label": label, "source_quadrant": source, "target_quadrant": target, "side": side, "tw_test_subset": subset,
                "loader_tw_test_subset": loader_subset, "view": view_key, "rows": rows, "entity_master_rows": entity_master_rows,
                "context_rows": context_rows, "context_quadrants_used": list(used_quadrants),
                "n_rows": len(rows), "n_context_rows": len(context_rows),
                "row_keys_sha256": sha256_of_sorted_row_keys(rows, view_key), "rows_content_sha256": sha256_of_rows_content(rows, view_key),
            })
    return sets


def evaluation_set_record(eval_set):
    """Returns the counts and hashes of an evaluation set without its rows. Pure function."""
    return {k: v for k, v in eval_set.items() if k not in ("rows", "entity_master_rows", "context_rows")}


def load_feasible_pool_override_for_side(paths, side):
    """Returns the pre-registered Option 3a pool adjustment of a side and refuses when there is none (a scoring call without it would silently switch Option 3a off)."""
    override = s6._load_lock_s05_override(paths["pipeline_dir"], side)
    if not isinstance(override, dict) or not override:
        raise LockViolationError("Refused: the Option 3a pool adjustment of the side could not be loaded")
    return override


def _filter_rows_for_entry(adapters, entry, rows):
    """Returns the rows of the entry's market subset, through the adapter."""
    return adapters.filter_rows_to_entry_market(entry, rows)


def score_entry_on_evaluation_set(adapters, entry, model, eval_set, *, train_cutoff_month, feasible_pool_overrides):
    """Scores one entry's stored model on one evaluation set through the adapter and returns the result record (the roster fields, the labels of the evaluation set, the status and the result dictionary of the scoring engine). Refuses a call without the Option 3a pool adjustment."""
    if feasible_pool_overrides is None:
        raise LockViolationError("Refused: a scoring call without the Option 3a pool adjustment (feasible_pool_overrides is None)")
    result_id = result_id_for(entry["entry_key"], train_cutoff_month)
    record = {
        "result_id": result_id, "entry_key": entry["entry_key"], "group": entry["group"], "market_subset": entry["market_subset"],
        "origin": entry["origin"], "input_rule": entry["input_rule"], "candidates_include_past_price_inputs": bool(entry["candidates_include_past_price_inputs"]),
        "complexity_rank": int(entry["complexity_rank"]), "train_cutoff_month": train_cutoff_month,
        "eval_label": eval_set["eval_label"], "source_quadrant": eval_set["source_quadrant"], "target_quadrant": eval_set["target_quadrant"],
        "side": eval_set["side"], "tw_test_subset": eval_set["tw_test_subset"], "view": eval_set["view"],
    }
    rows = _filter_rows_for_entry(adapters, entry, eval_set["rows"])
    context_rows = _filter_rows_for_entry(adapters, entry, eval_set["context_rows"])
    record["n_rows_of_entry_market"] = len(rows)
    record["n_context_rows_of_entry_market"] = len(context_rows)
    if not rows:
        record["status"] = "no_rows_of_entry_market"
        record["result"] = None
        return record
    result = adapters.score_entry_on_rows(
        entry, model, rows, eval_set["entity_master_rows"],
        causal_context_rows=context_rows, eval_label=eval_set["eval_label"], view_key=eval_set["view"],
        feasible_pool_overrides=feasible_pool_overrides, option3b_overrides=None, tw_test_subset=eval_set["loader_tw_test_subset"],
        result_entry_id=result_id, complexity_rank=int(entry["complexity_rank"]), is_refit_variant=(train_cutoff_month == REFIT_TRAIN_CUTOFF),
    )
    if not isinstance(result, dict):
        raise ValueError("The adapters returned a scoring result that is not a dictionary")
    record["status"] = str(result.get("status") or "status_missing")
    record["result"] = to_json_safe(result, _counter=[0])
    return record


def entry_is_scored_on_evaluation_set(entry, eval_set):
    """An entry of market subset US is scored once per view on the locked-test side (subset `tw_test_a` only); every other entry on every evaluation set. Pure function."""
    return not (entry["market_subset"] == "US" and eval_set["side"] == "locked_test_company" and eval_set["tw_test_subset"] != STAGE6_TW_TEST_SUBSETS_V1[0])


# ----------------------------------------------------------------------------------------------------------------------
# Tables (pure functions).
# ----------------------------------------------------------------------------------------------------------------------

def _unique_or_list(values):
    uniq = []
    for v in values:
        if v not in uniq:
            uniq.append(v)
    return uniq[0] if len(uniq) == 1 else uniq


def build_one_winner_table(records, *, scale_head, candidate_set, table_role, past_price_flag, table_key):
    """Builds one table for one evaluation set, subset, view and group, one scale head and one candidate set, by the rules of `STAGE6_RULE_TEXTS_V1`. `records` are the result records of that table key. Pure function."""
    eval_label, subset, view_key, group = table_key
    members = [r for r in records if past_price_flag is None or bool(r["candidates_include_past_price_inputs"]) is past_price_flag]
    ok = [r for r in members if r["status"] == "ok" and scale_head in ((r.get("result") or {}).get("scale_heads") or {})]
    table = {
        "eval_label": eval_label, "tw_test_subset": subset, "view": view_key, "group": group, "scale_head": scale_head,
        "candidate_set": candidate_set, "table_role": table_role,
        "n_entries_in_candidate_set": len(members),
        "entries_not_ok": [{"result_id": r["result_id"], "status": r["status"]} for r in members if r not in ok],
    }
    if not ok:
        table["status"] = "no_candidates"
        return table
    by_sha = {}
    for r in ok:
        by_sha.setdefault(str(r["result"]["entity_universe_sha256"]), []).append(r)
    ordered = sorted(by_sha.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    main_sha, main = ordered[0]
    table["matched_entity_universe_sha256"] = main_sha
    table["n_candidates_compared"] = len(main)
    table["mismatched_universe_entries"] = {sha: [r["result_id"] for r in items] for sha, items in ordered[1:]}
    table["all_candidates_share_one_universe"] = len(ordered) == 1
    table["frame_power_label"] = _unique_or_list([r["result"].get("frame_power_label") for r in main])
    table["n_eff_kish_3a"] = _unique_or_list([r["result"].get("n_eff_kish_3a") for r in main])
    table["n_companies"] = _unique_or_list([r["result"].get("n_companies") for r in main])
    candidates = []
    for r in main:
        head = r["result"]["scale_heads"][scale_head]
        candidates.append({
            "result_id": r["result_id"], "entry_key": r["entry_key"], "origin": r["origin"],
            "candidates_include_past_price_inputs": bool(r["candidates_include_past_price_inputs"]),
            "complexity_rank": int(r["result"]["complexity_rank"]), "feature_count_slot": int(r["result"]["feature_count_slot"]),
            "ipw_score_option3a": head.get("ipw_score_option3a"), "ipw_score_option3b": head.get("ipw_score_option3b"),
            "null_ref_ipw_score_option3a": head.get("null_ref_ipw_score_option3a"), "delta_vs_null_ref": head.get("delta_vs_null_ref"),
            "vs_null_ref_paired": head.get("vs_null_ref_paired"),
            "intercept_only_null_ipw_score_option3a": head.get("intercept_only_null_ipw_score_option3a"),
            "delta_vs_intercept_only_null": head.get("delta_vs_intercept_only_null"),
            "vs_intercept_only_null_paired": head.get("vs_intercept_only_null_paired"),
            "n_month_blocks": len(head.get("month_block_ipw_scores") or []),
            "frame_power_label": r["result"].get("frame_power_label"), "n_eff_kish_3a": r["result"].get("n_eff_kish_3a"),
        })
    table["candidates"] = candidates
    if len(main) == 1:
        table["status"] = "single_candidate"
        table["single_candidate_result_id"] = main[0]["result_id"]
        return table

    heads = [r["result"]["scale_heads"][scale_head] for r in main]
    n_cos = len(heads[0]["company_score_vec"])
    dp_first = [float(p) for p in heads[0]["draw_prob_vec_3a"]]
    consistent = all(
        len(h["company_score_vec"]) == n_cos and len(h["draw_prob_vec_3a"]) == n_cos
        and all(abs(float(a) - b) <= 1e-12 for a, b in zip(h["draw_prob_vec_3a"], dp_first))
        for h in heads
    )
    if not consistent:
        table["status"] = "refused"
        table["refusal_reason"] = "the per-company vectors or draw probabilities of the candidates of one universe differ in length or value"
        return table
    keys = [f"u_{i:05d}" for i in range(n_cos)]
    dp_ref = dict(zip(keys, dp_first))
    means = {r["result_id"]: {k: float(v) for k, v in zip(keys, h["company_score_vec"])} for r, h in zip(main, heads)}
    folds = {r["result_id"]: [float(x) for x in (h.get("month_block_ipw_scores") or [])] for r, h in zip(main, heads)}
    use_floor = all(len(f) >= 2 for f in folds.values()) and len({len(f) for f in folds.values()}) == 1
    candidate_records = [
        {"model_id": r["result_id"], "cost_rank": float(r["result"]["complexity_rank"]), "n_families": int(r["result"]["feature_count_slot"]),
         "company_means": means[r["result_id"]], "fold_ipw_scores": folds[r["result_id"]]}
        for r in main
    ]
    try:
        table["g1_19_result"] = select_winner_cheapest_within_50pct_bound(candidate_records, dp_ref, use_time_block_se_floor=use_floor)
        leader = max(main, key=lambda r: float(r["result"]["scale_heads"][scale_head]["ipw_score_option3a"]))
        table["paired_vs_raw_leader"] = {
            "raw_leader_result_id": leader["result_id"],
            "comparisons_candidate_minus_leader": {
                r["result_id"]: compute_paired_comparison_with_confidence(means[r["result_id"]], means[leader["result_id"]], folds[r["result_id"]], folds[leader["result_id"]], dp_ref)
                for r in main if r["result_id"] != leader["result_id"]
            },
        }
    except ValueError as exc:
        table.pop("g1_19_result", None)
        table["status"] = "refused"
        table["refusal_reason"] = scrub_message(exc)
        return table
    table["use_time_block_se_floor"] = bool(use_floor)
    table["status"] = "ok"
    return table


def build_winner_tables(result_records):
    """Builds every table of a step: per evaluation set, subset, view and group (in the order of first appearance), per scale head (`PRIMARY_SCALE_HEAD` first) and per candidate set. Pure function."""
    table_keys = []
    for r in result_records:
        key = (r["eval_label"], r["tw_test_subset"], r["view"], r["group"])
        if key not in table_keys:
            table_keys.append(key)
    tables = []
    for key in table_keys:
        records = [r for r in result_records if (r["eval_label"], r["tw_test_subset"], r["view"], r["group"]) == key]
        for scale_head in TABLE_SCALE_HEADS:
            for candidate_set, table_role, past_price_flag in TABLE_CANDIDATE_SETS:
                tables.append(build_one_winner_table(records, scale_head=scale_head, candidate_set=candidate_set, table_role=table_role, past_price_flag=past_price_flag, table_key=key))
    return tables


def build_refit_vs_frozen_comparisons(step_records, step_eval_set_records, frozen_results_doc, target_quadrant):
    """Compares each entry's 2022 variant (this step's results on `target_quadrant`) with its 2018 model on the same target row set (the results of the slice step whose label ends with `_rows_of_<target_quadrant>`), per view and subset and for both table heads. A comparison is made only when the row-key hashes of the two evaluation sets are equal and both results are ok; otherwise it is recorded as refused with the reason. Pure function."""
    frozen_sets = {
        (e["view"], e["tw_test_subset"]): e for e in frozen_results_doc.get("evaluation_sets", [])
        if str(e.get("eval_label", "")).endswith(f"_rows_of_{target_quadrant}") and e.get("target_quadrant") == target_quadrant
    }
    frozen_records = {
        (r["entry_key"], r["view"], r["tw_test_subset"]): r for r in frozen_results_doc.get("results", [])
        if r.get("target_quadrant") == target_quadrant and str(r.get("eval_label", "")).endswith(f"_rows_of_{target_quadrant}")
    }
    own_sets = {(e["view"], e["tw_test_subset"]): e for e in step_eval_set_records if e["target_quadrant"] == target_quadrant}
    comparisons = []
    for rec in step_records:
        if rec["target_quadrant"] != target_quadrant:
            continue
        key = (rec["view"], rec["tw_test_subset"])
        base = {"entry_key": rec["entry_key"], "group": rec["group"], "view": rec["view"], "tw_test_subset": rec["tw_test_subset"], "refit_result_id": rec["result_id"], "target_quadrant": target_quadrant}
        frozen = frozen_records.get((rec["entry_key"], rec["view"], rec["tw_test_subset"]))
        own_set, frozen_set = own_sets.get(key), frozen_sets.get(key)
        if frozen is None or own_set is None or frozen_set is None:
            comparisons.append({**base, "status": "refused", "refusal_reason": "no result of the 2018 model on this target row set"})
            continue
        base["frozen_result_id"] = frozen["result_id"]
        base["row_key_hashes_equal"] = own_set["row_keys_sha256"] == frozen_set["row_keys_sha256"]
        base["row_content_hashes_equal"] = own_set.get("rows_content_sha256") == frozen_set.get("rows_content_sha256")
        if not base["row_key_hashes_equal"]:
            comparisons.append({**base, "status": "refused", "refusal_reason": "the row-key hashes of the two evaluation sets differ"})
            continue
        if rec["status"] != "ok" or frozen.get("status") != "ok":
            comparisons.append({**base, "status": "refused", "refusal_reason": "one of the two results is not ok"})
            continue
        try:
            by_head = {head: s6.compare_frozen_vs_refit_on_quadrant(frozen["result"], rec["result"], scale_head=head) for head in TABLE_SCALE_HEADS}
        except (ValueError, KeyError) as exc:
            comparisons.append({**base, "status": "refused", "refusal_reason": scrub_message(f"{type(exc).__name__}: {exc}")})
            continue
        comparisons.append({**base, "status": "ok", "by_scale_head": by_head})
    return comparisons


# ----------------------------------------------------------------------------------------------------------------------
# The tracked summary (pure functions).
# ----------------------------------------------------------------------------------------------------------------------

def strip_company_keyed(node):
    """Returns a copy without anything keyed by company: the keys of `COMPANY_KEYED_KEY_NAMES` and every dictionary whose keys are anonymous company keys (`u_00000`, ...). Pure function."""
    if isinstance(node, dict):
        out = {}
        for k, v in node.items():
            if str(k) in COMPANY_KEYED_KEY_NAMES:
                continue
            if isinstance(v, dict) and v and all(ANONYMOUS_COMPANY_KEY_RE.match(str(kk)) for kk in v):
                continue
            out[k] = strip_company_keyed(v)
        return out
    if isinstance(node, list):
        return [strip_company_keyed(v) for v in node]
    return node


def drop_long_lists(node, max_items=SUMMARY_MAX_LIST_ITEMS, _counter=None):
    """Returns a copy in which every list longer than `max_items` is removed (its key is dropped; a long list inside a list becomes None). `_counter[0]` counts the removals when a one-item list is passed. Pure function."""
    if isinstance(node, dict):
        out = {}
        for k, v in node.items():
            if isinstance(v, list) and len(v) > max_items:
                if _counter is not None:
                    _counter[0] += 1
                continue
            out[k] = drop_long_lists(v, max_items, _counter)
        return out
    if isinstance(node, list):
        out = []
        for v in node:
            if isinstance(v, list) and len(v) > max_items:
                if _counter is not None:
                    _counter[0] += 1
                out.append(None)
            else:
                out.append(drop_long_lists(v, max_items, _counter))
        return out
    return node


def mask_month_series(month_series, min_companies=SUMMARY_MIN_COMPANIES_PER_MONTH):
    """Returns the month series with the values of every month that has fewer than `min_companies` companies replaced by None (the months and the company counts stay). Pure function."""
    if not isinstance(month_series, dict) or "n_companies" not in month_series:
        return None
    counts = list(month_series["n_companies"])
    out = {"months": list(month_series.get("months") or []), "n_companies": counts, "min_companies_for_a_value": int(min_companies)}
    for k, v in month_series.items():
        if k in ("months", "n_companies") or not isinstance(v, list) or len(v) != len(counts):
            continue
        out[k] = [x if int(c) >= int(min_companies) else None for x, c in zip(v, counts)]
    out["n_months_with_values_removed"] = sum(1 for c in counts if int(c) < int(min_companies))
    return out


def _summarize_scale_head(head):
    """Returns the aggregate fields of one scale head, its masked month series, and the names of the keys that were not copied. Pure function."""
    out = {k: strip_company_keyed(head[k]) for k in SUMMARY_HEAD_AGGREGATE_KEYS if k in head}
    if "month_series" in head:
        out["month_series"] = mask_month_series(head["month_series"])
    out["head_keys_not_copied"] = sorted(k for k in head if k not in out)
    return out


def summarize_result_record(record, _counter=None):
    """Returns the tracked form of one result record: the roster fields and labels, the scalar fields of the result, per head the aggregate fields, and the two diagnostics dictionaries without long lists and without anything keyed by company. Pure function."""
    out = {k: v for k, v in record.items() if k != "result"}
    result = record.get("result") or {}
    out["result_scalars"] = {k: v for k, v in result.items() if isinstance(v, (str, bool, int, float)) or v is None}
    out["scale_heads"] = {name: _summarize_scale_head(head) for name, head in (result.get("scale_heads") or {}).items() if isinstance(head, dict)}
    for key in ("pai_secondary_diagnostics", "w5_2004_extrapolation_audit"):
        out[key] = drop_long_lists(strip_company_keyed(result.get(key)), SUMMARY_MAX_LIST_ITEMS, _counter)
    return out


def build_tracked_summary(results_doc):
    """Builds the tracked summary of a step from its full results document: everything but the per-company vectors, anything keyed by company, long lists of the diagnostics, and month values of months with fewer than 5 companies. Pure function."""
    counter = [0]
    summary = {k: v for k, v in results_doc.items() if k not in ("results", "tables", "comparisons_2022_variant_vs_2018_model", "schema_version")}
    summary["schema_version"] = SUMMARY_SCHEMA
    if "results" in results_doc:
        summary["results"] = [summarize_result_record(r, counter) for r in results_doc["results"]]
        summary["tables"] = strip_company_keyed(results_doc.get("tables", []))
        summary["comparisons_2022_variant_vs_2018_model"] = strip_company_keyed(results_doc.get("comparisons_2022_variant_vs_2018_model", []))
        summary["lists_longer_than_64_items_removed_from_diagnostics"] = counter[0]
    return strip_company_keyed(summary)


def _has_forbidden_dict_key(node, forbidden_keys):
    """Returns True when any dictionary nested inside `node` has a key in `forbidden_keys`. Pure function."""
    if isinstance(node, dict):
        for k, v in node.items():
            if str(k) in forbidden_keys or _has_forbidden_dict_key(v, forbidden_keys):
                return True
    elif isinstance(node, list):
        for v in node:
            if _has_forbidden_dict_key(v, forbidden_keys):
                return True
    return False


def serialise_tracked_summary(summary):
    """Returns the bytes of a tracked summary (JSON, sorted keys) after the privacy checks: no private identifier, no home path, no per-company vector dict key (audit strings inside `head_keys_not_copied` remain permitted). Pure function."""
    assert_no_private_identifiers(summary)
    text = json_text(summary)
    if HOME_LEAK_RE.search(text) or "/home/" in text:
        raise RuntimeError("Privacy violation: a home path in a tracked summary")
    if _has_forbidden_dict_key(summary, COMPANY_KEYED_KEY_NAMES):
        raise RuntimeError("Privacy violation: a per-company vector in a tracked summary")
    return text.encode("utf-8")


# ----------------------------------------------------------------------------------------------------------------------
# The state of the sequence (reads only).
# ----------------------------------------------------------------------------------------------------------------------

def describe_sequence_state(paths):
    """Reads the ledger, the roster lock and the completion records and returns the state of the sequence: the authorized lists, the lock versions on disk and the highest recorded one, per step its state (`complete_verified`, `completion_record_not_verified`, `ledger_row_present_results_missing`, `next`, `blocked`), the next step, and for the next step whether its candidate ledger row would open exactly its one quadrant. Writes nothing in the project."""
    ledger_path = ledger_path_of(paths)
    lists = read_authorized_lists(ledger_path)
    state = {"authorized_open": lists["authorized_open"], "authorized_locked_test": lists["authorized_locked_test"]}
    versions = list_roster_lock_versions(paths)
    state["lock_versions_on_disk"] = versions
    chain = None
    state["lock_state"] = "no_lock"
    state["lock_version_recorded"] = None
    if versions:
        try:
            chain = load_roster_lock_chain(paths)
            rows = count_lock_rows_in_ledger(paths, chain)
            recorded = [v for v in sorted(rows) if rows[v] == 1]
            state["lock_version_recorded"] = recorded[-1] if recorded else None
            state["lock_state"] = "recorded" if all(n == 1 for n in rows.values()) else "not_recorded_in_ledger"
        except LockViolationError as exc:
            state["lock_state"] = "lock_chain_not_verified"
            state["lock_problem"] = scrub_message(exc, paths["repo_root"])
    entries = verify_completion_chain(paths, chain) if chain is not None else [
        {"step_id": s["step_id"], "state": ("not_verified" if completion_record_path(paths, s["step_id"]).is_file() else "missing"), "sha256": None, "doc": None, "reason": "no verified roster lock"}
        for s in STAGE6_SEQUENCE_PLAN_V1
    ]
    step_states = []
    all_earlier_complete = True
    next_step = None
    for step, entry in zip(STAGE6_SEQUENCE_PLAN_V1, entries):
        row_present = bool(step.get("ledger_event_type")) and count_ledger_rows_with_event_and_scope(ledger_path, step["ledger_event_type"], step["quadrant"]) >= 1
        if entry["state"] == "verified":
            label = "complete_verified"
        elif entry["state"] == "not_verified":
            label = "completion_record_not_verified"
        elif row_present:
            label = "ledger_row_present_results_missing"
        elif all_earlier_complete:
            label = "next"
        else:
            label = "blocked"
        if entry["state"] != "verified":
            if next_step is None:
                next_step = step
            all_earlier_complete = False
        step_states.append({"step_id": step["step_id"], "state": label})
    state["steps"] = step_states
    state["next_step_id"] = next_step["step_id"] if next_step is not None else None
    state["next_step_row_simulation"] = "not_applicable"
    if next_step is not None and next_step.get("ledger_event_type"):
        if count_ledger_rows_with_event_and_scope(ledger_path, next_step["ledger_event_type"], next_step["quadrant"]) >= 1:
            state["next_step_row_simulation"] = "row_already_present"
        else:
            lock_version = state["lock_version_recorded"] or (versions[-1] if versions else 0)
            lock_sha = chain["sha256"].get(lock_version, "0" * 64) if chain is not None else "0" * 64
            try:
                candidate = build_candidate_ledger_row(
                    event_type=next_step["ledger_event_type"], scope=next_step["quadrant"], authorized_by_log_entries="0",
                    lock_version=lock_version, lock_sha256=lock_sha, step_id=next_step["step_id"], own_quadrant=next_step["quadrant"],
                )
                simulated = simulate_authorized_lists_after_row(ledger_path, candidate)
                _, expected_after = expected_authorized_lists_around_step(next_step["step_id"])
                state["next_step_simulated_authorized_open"] = simulated["authorized_open"]
                state["next_step_simulated_authorized_locked_test"] = simulated["authorized_locked_test"]
                state["next_step_row_simulation"] = "opens_exactly_its_one_quadrant" if authorized_lists_equal(simulated, expected_after) else "would_not_give_the_expected_lists"
            except LockViolationError:
                state["next_step_row_simulation"] = "candidate_row_refused_by_the_text_check"
    return state


def status_lines(state):
    """Formats the state of `describe_sequence_state` as `label<TAB>value` lines. Pure function."""
    lines = [
        format_output_line("authorized_open", _lists_text(state["authorized_open"])),
        format_output_line("authorized_locked_test", _lists_text(state["authorized_locked_test"])),
        format_output_line("lock_versions_on_disk", _lists_text([str(v) for v in state["lock_versions_on_disk"]])),
        format_output_line("lock_state", state["lock_state"]),
        format_output_line("lock_version_recorded_in_ledger", state["lock_version_recorded"] if state["lock_version_recorded"] is not None else "none"),
    ]
    if state.get("lock_problem"):
        lines.append(format_output_line("lock_problem", state["lock_problem"]))
    for s in state["steps"]:
        lines.append(format_output_line(f"step_state_{s['step_id']}", s["state"]))
    lines.append(format_output_line("next_step", state["next_step_id"] or "none"))
    lines.append(format_output_line("next_step_row_simulation", state["next_step_row_simulation"]))
    if "next_step_simulated_authorized_open" in state:
        lines.append(format_output_line("next_step_simulated_authorized_open", _lists_text(state["next_step_simulated_authorized_open"])))
        lines.append(format_output_line("next_step_simulated_authorized_locked_test", _lists_text(state["next_step_simulated_authorized_locked_test"])))
    return lines


# ----------------------------------------------------------------------------------------------------------------------
# Actions: freeze, record-freeze, amend-freeze.
# ----------------------------------------------------------------------------------------------------------------------

def read_workers_from_config(config):
    """Returns `stage6_workers` (default 1) as an integer of at least 1 and at most `MAX_WORKERS`; raises ValueError otherwise. Pure function."""
    raw = config.get("stage6_workers", 1)
    if isinstance(raw, bool) or not isinstance(raw, int) or raw < 1 or raw > MAX_WORKERS:
        raise ValueError(f"Refused: stage6_workers must be an integer from 1 to {MAX_WORKERS}")
    return int(raw)


def _write_action_run_record(paths, config, argv, name, summary, input_paths, output_paths):
    """Writes the run record of an action under a file name that does not exist yet and returns its path."""
    record = build_run_record_dict(
        segment=SEGMENT_NAME, argv=argv, seed_text=str(config.get("seed", "")), repo_root=paths["repo_root"],
        input_paths=input_paths, output_paths=output_paths, summary=summary,
    )
    target = Path(paths["run_records_dir"]) / f"stage6_sequenced_{name}_run_record.json"
    if target.exists():
        target, _ = _next_free_path(paths["run_records_dir"], f"stage6_sequenced_{name}_run_record", ".json")
    return write_run_record(target, record)


def run_freeze(paths, config, argv, adapters, *, git_state_fn=None):
    """Action `freeze`: fits every roster entry and view on Q1_18, stores the models and writes roster lock version 1. Appends no ledger row.

    Refuses unless the ledger is exactly in the start state, no roster lock exists, and every file of the code manifest is tracked and unmodified (through `git_state_fn`). Returns the counts to print.
    """
    validate_roster_and_plan()
    workers = read_workers_from_config(config)
    ledger_path = ledger_path_of(paths)
    if not authorized_lists_equal(read_authorized_lists(ledger_path), start_authorized_lists()):
        raise LockViolationError("Refused: the ledger is not in the start state (only Q1_18 open, no locked-test quadrant open)")
    if list_roster_lock_versions(paths):
        raise LockViolationError("Refused: a roster lock exists already; it is never overwritten")
    raw_entries = " ".join(str(config.get("authorized_by_log_entries") or "").split())
    entries_text = validate_authorizing_log_entries(log_path_of(paths), raw_entries) if raw_entries else ""
    assert_artifact_dirs_differ_by_cutoff(paths, adapters)
    manifest = build_code_manifest(paths, adapters)
    git_state = (git_state_fn or read_git_state_of_paths)(paths["repo_root"], sorted(manifest))
    not_clean = list(git_state.get("paths_not_tracked_or_modified") or [])
    if not_clean or str(git_state.get("git_commit") or "unknown") == "unknown":
        raise LockViolationError(f"Refused: {len(not_clean)} of the {len(manifest)} files of the code manifest are not tracked or are modified (or the git commit is unknown); commit them before the freeze")
    manifest_sha = code_manifest_sha256(manifest)
    fingerprints = fit_fingerprint_and_store_all_entries(
        paths, adapters, train_quadrant=TRAIN_QUADRANT_BY_CUTOFF[FREEZE_TRAIN_CUTOFF], train_cutoff_month=FREEZE_TRAIN_CUTOFF,
        is_refit_variant=False, workers=workers, manifest_sha256=manifest_sha,
    )
    if diff_code_manifests(manifest, build_code_manifest(paths, adapters)):
        raise LockViolationError("Refused: code files changed while the models were fitted; no lock was written")
    lock_doc = {"schema_version": ROSTER_LOCK_SCHEMA, "lock_version": 1, "previous_lock_file_sha256": None, "frozen_at_clock": _clock_text()}
    lock_doc.update(constants_as_lock_content())
    lock_doc.update(read_library_versions())
    lock_doc.update({
        "train_quadrant": TRAIN_QUADRANT_BY_CUTOFF[FREEZE_TRAIN_CUTOFF], "train_cutoff_month": FREEZE_TRAIN_CUTOFF,
        "code_manifest": manifest, "code_manifest_sha256": manifest_sha, "git_commit": str(git_state["git_commit"]),
        "model_fingerprints": fingerprints, "authorized_by_log_entries": entries_text, "amendment": None,
    })
    _, lock_sha = write_roster_lock_files(paths, 1, lock_doc)
    _write_action_run_record(
        paths, config, argv, "freeze_v1", {"action": "freeze", "lock_version": 1, "lock_sha256": lock_sha, "models_fitted_or_reused": len(fingerprints), "ledger_rows_appended": 0},
        (ledger_path,), (roster_lock_path(paths, 1), roster_lock_snapshot_path(paths, 1)),
    )
    return {
        "lock_version": 1, "lock_sha256": lock_sha, "models_stored": len(fingerprints), "code_manifest_files": len(manifest),
        "workers": workers, "ledger_rows_appended": 0, "next_action": "record-freeze",
    }


def run_record_freeze(paths, config, argv):
    """Action `record-freeze`: appends the ledger row of the highest roster lock version (`STAGE6_ROSTER_LOCKED_V1`, or `STAGE6_ROSTER_LOCK_AMENDED_V<k>`), after the simulation showed that the row changes neither authorized list. Needs valid authorizing log entries. A version that is recorded already gets no second row."""
    entries_text = validate_authorizing_log_entries(log_path_of(paths), config.get("authorized_by_log_entries"))
    chain = load_roster_lock_chain(paths)
    version = chain["highest_version"]
    lock_sha = chain["sha256"][version]
    assert_lock_matches_constants(chain["docs"][version])
    ledger_path = ledger_path_of(paths)
    rows = count_lock_rows_in_ledger(paths, chain)
    if any(rows[v] != 1 for v in rows if v != version):
        raise LockViolationError("Refused: an earlier roster lock version is not recorded in the ledger by exactly one row")
    current = read_authorized_lists(ledger_path)
    if rows[version] == 1:
        return {"lock_version": version, "lock_sha256": lock_sha, "ledger_rows_appended": 0, "state": "already_recorded", **{k: _lists_text(v) for k, v in current.items()}}
    if rows[version] > 1:
        raise LockViolationError("Refused: the roster lock version is recorded in the ledger more than once")
    if version == 1 and not authorized_lists_equal(current, start_authorized_lists()):
        raise LockViolationError("Refused: the ledger is not in the start state, so roster lock version 1 cannot be recorded")
    candidate = build_candidate_ledger_row(
        event_type=lock_ledger_event_type(version), scope=lock_ledger_scope(lock_sha), authorized_by_log_entries=entries_text,
        lock_version=version, lock_sha256=lock_sha,
    )
    after = append_ledger_row_guarded(ledger_path, candidate, current, own_quadrant=None)
    _write_action_run_record(
        paths, config, argv, f"record_freeze_v{version}", {"action": "record-freeze", "lock_version": version, "lock_sha256": lock_sha, "ledger_rows_appended": 1},
        (roster_lock_path(paths, version),), (ledger_path,),
    )
    return {"lock_version": version, "lock_sha256": lock_sha, "ledger_rows_appended": 1, "state": "recorded", **{k: _lists_text(v) for k, v in after.items()}}


def _fingerprints_of_cutoff(paths, lock, chain_entries, train_cutoff_month):
    """Returns the model fingerprints of a training range: from the roster lock (2018-12), or from the verified completion record of the fit step (2022-12; None when that step is not complete)."""
    if train_cutoff_month == FREEZE_TRAIN_CUTOFF:
        return list(lock["doc"]["model_fingerprints"])
    for step, entry in zip(STAGE6_SEQUENCE_PLAN_V1, chain_entries):
        if step["kind"] == "open_training_quadrant_and_fit" and step["model_cutoff"] == train_cutoff_month:
            return list(entry["doc"]["model_fingerprints"]) if entry["state"] == "verified" else None
    return None


def run_amend_freeze(paths, config, argv, adapters, *, git_state_fn=None):
    """Action `amend-freeze`, for a code change after the freeze: writes roster lock version k+1 (the previous content, the new code manifest, an `amendment` block with the reason, the changed files and the log entries; all fingerprints unchanged) after re-verifying the SHA-256 of every stored model, and appends the row `STAGE6_ROSTER_LOCK_AMENDED_V<k+1>` under the same simulation rule. Needs valid authorizing log entries and a reason."""
    entries_text = validate_authorizing_log_entries(log_path_of(paths), config.get("authorized_by_log_entries"))
    reason = " ".join(str(config.get("stage6_amend_reason") or "").split())
    if not reason:
        raise ValueError("Refused: amend-freeze needs a reason (stage6_amend_reason)")
    lock = load_recorded_lock(paths)
    version, new_version = lock["version"], lock["version"] + 1
    new_manifest = build_code_manifest(paths, adapters)
    changed = diff_code_manifests(lock["doc"]["code_manifest"], new_manifest)
    if not changed:
        raise ValueError("Refused: no file of the code manifest differs from the roster lock; there is nothing to amend")
    chain_entries = verify_completion_chain(paths, lock["chain"])
    n_models = verify_stored_model_artifact_hashes(paths, lock["doc"]["model_fingerprints"])
    refit_fingerprints = _fingerprints_of_cutoff(paths, lock, chain_entries, REFIT_TRAIN_CUTOFF)
    if refit_fingerprints:
        n_models += verify_stored_model_artifact_hashes(paths, refit_fingerprints)
    git_state = (git_state_fn or read_git_state_of_paths)(paths["repo_root"], sorted(new_manifest))
    ledger_path = ledger_path_of(paths)
    current = read_authorized_lists(ledger_path)
    new_doc = dict(lock["doc"])
    new_doc.update({
        "lock_version": new_version, "previous_lock_file_sha256": lock["sha256"],
        "code_manifest": new_manifest, "code_manifest_sha256": code_manifest_sha256(new_manifest),
        "amendment": {
            "amended_at_clock": _clock_text(), "reason": reason, "authorized_by_log_entries": entries_text,
            "previous_lock_version": version, "changed_files": changed, "n_changed_files": len(changed),
            "git_commit_at_amendment": str(git_state.get("git_commit") or "unknown"),
            "n_manifest_paths_not_tracked_or_modified_at_amendment": len(git_state.get("paths_not_tracked_or_modified") or []),
            "stored_models_with_verified_sha256": n_models,
            **{f"{k}_at_amendment": v for k, v in read_library_versions().items()},
        },
    })
    data = serialise_roster_lock(new_doc)
    new_sha = sha256_bytes(data)
    candidate = build_candidate_ledger_row(
        event_type=lock_ledger_event_type(new_version), scope=lock_ledger_scope(new_sha), authorized_by_log_entries=entries_text,
        lock_version=new_version, lock_sha256=new_sha,
    )
    simulated = simulate_authorized_lists_after_row(ledger_path, candidate)
    if not authorized_lists_equal(simulated, current):
        raise LockViolationError("Refused before anything was written: on a copy of the ledger the row of the amended lock would change the authorized lists")
    write_roster_lock_files(paths, new_version, new_doc)
    after = append_ledger_row_guarded(ledger_path, candidate, current, own_quadrant=None)
    _write_action_run_record(
        paths, config, argv, f"amend_freeze_v{new_version}", {"action": "amend-freeze", "lock_version": new_version, "lock_sha256": new_sha, "n_changed_files": len(changed), "ledger_rows_appended": 1},
        (roster_lock_path(paths, version),), (roster_lock_path(paths, new_version), roster_lock_snapshot_path(paths, new_version), ledger_path),
    )
    return {
        "lock_version": new_version, "lock_sha256": new_sha, "changed_code_files": len(changed), "stored_models_with_verified_sha256": n_models,
        "ledger_rows_appended": 1, **{k: _lists_text(v) for k, v in after.items()},
    }


# ----------------------------------------------------------------------------------------------------------------------
# Action: step.
# ----------------------------------------------------------------------------------------------------------------------

def check_step_preconditions(paths, config, adapters, step_id):
    """Runs the checks of a step that come before anything is changed, in the order of the brief, and returns the context of the step. Reads the log, the lock, the code files, the completion records, the ledger and the stored model files; reads no row of any quadrant. Raises ValueError or LockViolationError at the first failure.

    1. The step is in the plan; valid authorizing log entries when the step is of a kind that appends a row.
    2. The highest roster lock version is recorded in the ledger and holds the constants of this module; the code manifest equals the lock's.
    3. Every earlier step has a completion record that verifies. The ledger's authorized lists equal the state expected before this step, or, when this step's row is present, the state expected after it. When this step's own record verifies, the context says `already_complete`.
    Also here, because it needs no quadrant row: the stored model files of the step's training range have the recorded SHA-256, and the candidate ledger row passes the text check and the simulation.
    """
    validate_roster_and_plan()
    plan_ids = [s["step_id"] for s in STAGE6_SEQUENCE_PLAN_V1]
    if step_id not in plan_ids:
        raise ValueError("Refused: stage6_step is not a step id of the plan")
    index = plan_ids.index(step_id)
    step = STAGE6_SEQUENCE_PLAN_V1[index]
    appends_row = bool(step.get("ledger_event_type"))
    entries_text = validate_authorizing_log_entries(log_path_of(paths), config.get("authorized_by_log_entries")) if appends_row else ""

    lock = load_recorded_lock(paths)
    manifest = build_code_manifest(paths, adapters)
    changed = diff_code_manifests(lock["doc"]["code_manifest"], manifest)
    if changed:
        raise LockViolationError(f"Refused: {len(changed)} file(s) of the code manifest differ from roster lock version {lock['version']}; action amend-freeze is needed before a step")

    chain_entries = verify_completion_chain(paths, lock["chain"])
    incomplete_earlier = [e["step_id"] for e in chain_entries[:index] if e["state"] != "verified"]
    if incomplete_earlier:
        raise LockViolationError(f"Refused: {len(incomplete_earlier)} earlier step(s) have no completion record that verifies; the first is {incomplete_earlier[0]}")
    ledger_path = ledger_path_of(paths)
    current = read_authorized_lists(ledger_path)
    expected_before, expected_after = expected_authorized_lists_around_step(step_id)
    context = {
        "step": step, "index": index, "appends_row": appends_row, "authorized_by_log_entries": entries_text, "lock": lock,
        "code_manifest_sha256": code_manifest_sha256(manifest), "chain_entries": chain_entries, "expected_before": expected_before, "expected_after": expected_after,
        "previous_record_sha256": lock["sha256"] if index == 0 else chain_entries[index - 1]["sha256"],
        "previous_step_id": None if index == 0 else plan_ids[index - 1],
        "already_complete": _step_is_already_complete(chain_entries, index), "row_present": False, "candidate_row": None, "fingerprints": None,
    }
    if context["already_complete"]:
        return context
    if chain_entries[index]["state"] == "not_verified":
        raise LockViolationError("Refused: this step has a completion record that does not verify; it is never overwritten")

    if appends_row:
        n_rows = count_ledger_rows_with_event_and_scope(ledger_path, step["ledger_event_type"], step["quadrant"])
        if n_rows > 1:
            raise LockViolationError("Refused: the ledger holds the row of this step more than once")
        context["row_present"] = n_rows == 1
    expected_now = expected_after if context["row_present"] else expected_before
    if not authorized_lists_equal(current, expected_now):
        raise LockViolationError(
            f"Refused: the ledger is not in the state expected for this step: authorized_open={_lists_text(current['authorized_open'])}, authorized_locked_test={_lists_text(current['authorized_locked_test'])}; "
            f"expected {_lists_text(expected_now['authorized_open'])} and {_lists_text(expected_now['authorized_locked_test'])}"
        )

    if step["kind"] == "open_training_quadrant_and_fit":
        assert_artifact_dirs_differ_by_cutoff(paths, adapters)
    else:
        fingerprints = _fingerprints_of_cutoff(paths, lock, chain_entries, step["model_cutoff"])
        if not fingerprints:
            raise LockViolationError("Refused: no model fingerprints exist for the training range of this step")
        verify_stored_model_artifact_hashes(paths, fingerprints)
        context["fingerprints"] = fingerprints
        for side in {spec[3] for spec in evaluation_set_specs_of_step(step)}:
            load_feasible_pool_override_for_side(paths, side)

    if appends_row and not context["row_present"]:
        candidate = build_candidate_ledger_row(
            event_type=step["ledger_event_type"], scope=step["quadrant"], authorized_by_log_entries=entries_text,
            lock_version=lock["version"], lock_sha256=lock["sha256"], step_id=step_id, own_quadrant=step["quadrant"],
        )
        simulated = simulate_authorized_lists_after_row(ledger_path, candidate)
        if not authorized_lists_equal(simulated, expected_after):
            raise LockViolationError(
                "Refused before anything was appended: on a copy of the ledger the candidate row gives authorized_open="
                f"{_lists_text(simulated['authorized_open'])} and authorized_locked_test={_lists_text(simulated['authorized_locked_test'])}, expected "
                f"{_lists_text(expected_after['authorized_open'])} and {_lists_text(expected_after['authorized_locked_test'])}"
            )
        context["candidate_row"] = candidate
    return context


def _run_pre_actions(paths, config, argv, step, *, fetch_fn, sleep_fn, monotonic_fn, align_fn, progress):
    """Runs the pre-actions of a step (the detail fetch, then the alignment) and returns their counts. Raises `_StepStoppedResumable` when the fetch has events remaining and `allow_tw_detail_fetch_remaining` is not True."""
    fetch_counts = align_counts = None
    for action in step.get("pre_actions", ()):
        if action == "fetch_tw_details":
            progress["stage"] = "5_fetch_tw_details"
            fetch_config = dict(config)
            fetch_config["dry_run"] = False
            fetch_counts = to_json_safe(s6fetch.run_fetch_locked_test_tw_corporate_action_details(paths, fetch_config, argv, fetch_fn=fetch_fn, sleep_fn=sleep_fn, monotonic_fn=monotonic_fn))
            assert_no_private_identifiers(fetch_counts)
            if fetch_counts.get("status") != "complete" and config.get("allow_tw_detail_fetch_remaining") is not True:
                raise _StepStoppedResumable("tw_detail_fetch_incomplete", fetch_counts)
        elif action == "align_locked_test":
            progress["stage"] = "5_align_locked_test"
            align_config = dict(config)
            align_config["dry_run"] = False
            align_counts = to_json_safe((align_fn or s6.align_locked_test_entries)(paths, align_config, argv))
            assert_no_private_identifiers(align_counts)
        else:
            raise ValueError("The step names an unknown pre-action")
    return fetch_counts, align_counts


def _compute_scoring_step(paths, adapters, context, progress):
    """Stages 6 to 9 of a scoring step: verifies every stored model, loads the evaluation rows of the step, scores every entry, builds the tables and (for the two steps that have one) the comparison with the 2018 models. Returns the full results document (without clock times, so that a repeated run gives the same bytes)."""
    step = context["step"]
    cutoff = step["model_cutoff"]
    train_quadrant = TRAIN_QUADRANT_BY_CUTOFF[cutoff]
    fingerprint_by_key = {(fp["entry_key"], fp["view"]): fp for fp in context["fingerprints"]}
    if set(fingerprint_by_key) != {(e["entry_key"], v) for e in STAGE6_ROSTER_V1 for v in STAGE6_VIEWS_V1}:
        raise LockViolationError("Refused: the model fingerprints do not cover exactly the roster and the views")

    progress["stage"] = "6_verify_stored_models"
    for entry in STAGE6_ROSTER_V1:
        for view_key in STAGE6_VIEWS_V1:
            load_and_verify_stored_model(paths, adapters, entry, view_key, fingerprint_by_key[(entry["entry_key"], view_key)], train_quadrant=train_quadrant)

    overrides_by_side = {side: load_feasible_pool_override_for_side(paths, side) for side in sorted({spec[3] for spec in evaluation_set_specs_of_step(step)})}
    eval_set_records, verifications, records = [], [], []
    for view_key in STAGE6_VIEWS_V1:
        progress["stage"] = "7_load_evaluation_rows"
        eval_sets = load_evaluation_sets_of_step(paths, step, view_key)
        eval_set_records.extend(evaluation_set_record(es) for es in eval_sets)
        progress["stage"] = "8_score_entries"
        for entry in STAGE6_ROSTER_V1:
            model, verification = load_and_verify_stored_model(paths, adapters, entry, view_key, fingerprint_by_key[(entry["entry_key"], view_key)], train_quadrant=train_quadrant)
            verifications.append(verification)
            for eval_set in eval_sets:
                if not entry_is_scored_on_evaluation_set(entry, eval_set):
                    continue
                records.append(score_entry_on_evaluation_set(adapters, entry, model, eval_set, train_cutoff_month=cutoff, feasible_pool_overrides=overrides_by_side[eval_set["side"]]))
            del model
        del eval_sets
    records.sort(key=lambda r: ([es["eval_label"] for es in eval_set_records].index(r["eval_label"]), r["tw_test_subset"], STAGE6_VIEWS_V1.index(r["view"])))

    progress["stage"] = "9_tables"
    tables = build_winner_tables(records)
    comparisons = []
    if step.get("compare_with_2018_models_slice"):
        slice_step_id, target = step["compare_with_2018_models_slice"]
        slice_entry = context["chain_entries"][[s["step_id"] for s in STAGE6_SEQUENCE_PLAN_V1].index(slice_step_id)]
        slice_results_path = results_full_path(paths, slice_step_id)
        recorded_sha = slice_entry["doc"]["output_files"].get(relative_to_repo(paths, slice_results_path))
        if recorded_sha is None or sha256_file(slice_results_path) != recorded_sha:
            raise LockViolationError("Refused: the results of the step of the 2018 models do not have the SHA-256 of its completion record")
        comparisons = build_refit_vs_frozen_comparisons(records, eval_set_records, load_json_bounded(slice_results_path), target)
    non_finite = [0]
    doc = to_json_safe({
        "schema_version": RESULTS_SCHEMA, "step_id": step["step_id"], "step_kind": step["kind"], "model_cutoff": cutoff, "train_quadrant": train_quadrant,
        "lock_version": context["lock"]["version"], "lock_sha256": context["lock"]["sha256"], "code_manifest_sha256": context["code_manifest_sha256"],
        "feasible_pool_overrides_by_side": overrides_by_side, "option3b_overrides": None,
        "evaluation_sets": eval_set_records, "model_verifications": verifications, "results": records, "tables": tables,
        "comparisons_2022_variant_vs_2018_model": comparisons,
        "counts": {
            "evaluation_sets": len(eval_set_records), "models_verified": len(verifications),
            "results_ok": sum(1 for r in records if r["status"] == "ok"), "results_not_ok": sum(1 for r in records if r["status"] != "ok"),
            "tables": len(tables), "comparisons_ok": sum(1 for c in comparisons if c["status"] == "ok"), "comparisons_refused": sum(1 for c in comparisons if c["status"] != "ok"),
        },
    }, non_finite)
    doc["counts"]["non_finite_values_written_as_null"] = non_finite[0]
    return doc


def _compute_fit_step(paths, adapters, context, config, progress):
    """Stage 6 of the fit step: fits, fingerprints and stores every entry and view on the step's training quadrant as refit variants, into the adapter's folders of that training range. Returns the full results document."""
    step = context["step"]
    progress["stage"] = "6_fit_refit_variants"
    fingerprints = fit_fingerprint_and_store_all_entries(
        paths, adapters, train_quadrant=step["quadrant"], train_cutoff_month=step["model_cutoff"], is_refit_variant=True,
        workers=read_workers_from_config(config), manifest_sha256=context["code_manifest_sha256"],
    )
    return to_json_safe({
        "schema_version": RESULTS_SCHEMA, "step_id": step["step_id"], "step_kind": step["kind"], "model_cutoff": step["model_cutoff"], "train_quadrant": step["quadrant"],
        "lock_version": context["lock"]["version"], "lock_sha256": context["lock"]["sha256"], "code_manifest_sha256": context["code_manifest_sha256"],
        "model_fingerprints": fingerprints, "counts": {"models_fitted_or_reused": len(fingerprints)},
    })


def _write_failed_attempt(paths, step_id, exc, stage):
    """Creates `attempt_failed_<n>.json` in the step folder (error class, scrubbed message, stage reached, clock time) and returns its path and number."""
    target, n = _next_free_path(step_dir_of(paths, step_id), "attempt_failed", ".json")
    doc = {
        "schema_version": "stage6_step_attempt_failed_v1", "step_id": step_id, "attempt_number": n, "failed_at_clock": _clock_text(),
        "error_class": type(exc).__name__, "message_scrubbed": scrub_message(exc, paths["repo_root"]), "stage_reached": stage,
    }
    write_new_file_exclusive(target, json_text(doc).encode("utf-8"))
    return target, n


def run_step(paths, config, argv, adapters, step_id, *, fetch_fn=None, sleep_fn=None, monotonic_fn=None, align_fn=None):
    """Action `step`: runs one step of the plan and returns `{"exit_code", "lines"}` (the lines are `(label, value)` pairs to print).

    Before the ledger row: `check_step_preconditions` (a failure there raises and changes nothing). Then the row is appended under the guard (kinds with a ledger event type, when it is not present yet). From then on an exception leaves the row in place, writes `attempt_failed_<n>.json`, writes no result file and is reported with exit code 1; a later run of the same step resumes after the row.
    """
    context = check_step_preconditions(paths, config, adapters, step_id)
    step = context["step"]
    ledger_path = ledger_path_of(paths)
    if context["already_complete"]:
        return {"exit_code": 0, "lines": [("step", step_id), ("state", "complete_verified"), ("ledger_rows_appended", 0), ("note", "the step is complete; nothing was done")]}

    row_appended = 0
    if context["candidate_row"] is not None:
        append_ledger_row_guarded(ledger_path, context["candidate_row"], context["expected_after"], own_quadrant=step["quadrant"])
        row_appended = 1

    progress = {"stage": "5_pre_actions"}
    try:
        fetch_counts, align_counts = _run_pre_actions(paths, config, argv, step, fetch_fn=fetch_fn, sleep_fn=sleep_fn, monotonic_fn=monotonic_fn, align_fn=align_fn, progress=progress)
        if step["kind"] == "open_training_quadrant_and_fit":
            results_doc = _compute_fit_step(paths, adapters, context, config, progress)
        else:
            results_doc = _compute_scoring_step(paths, adapters, context, progress)

        progress["stage"] = "10_write_outputs"
        assert_no_private_identifiers(results_doc)
        results_bytes = json_text(results_doc).encode("utf-8")
        summary_bytes = serialise_tracked_summary(build_tracked_summary(results_doc))
        results_path, summary_path, record_path = results_full_path(paths, step_id), tracked_summary_path(paths, step_id), completion_record_path(paths, step_id)
        if record_path.exists():
            assert_not_frozen_overwrite(record_path)
        n_failed_before = sum(1 for _ in step_dir_of(paths, step_id).glob("attempt_failed_*.json")) if step_dir_of(paths, step_id).is_dir() else 0
        write_new_file_or_keep_identical(results_path, results_bytes)
        write_new_file_or_keep_identical(summary_path, summary_bytes)
        lists_now = read_authorized_lists(ledger_path)
        if not authorized_lists_equal(lists_now, context["expected_after"]):
            raise LedgerStateUnexpectedError("The ledger state is unexpected at the end of the step")
        completion = to_json_safe({
            "schema_version": COMPLETION_SCHEMA, "step_id": step_id, "step_kind": step["kind"], "completed_at_clock": _clock_text(),
            "lock_version": context["lock"]["version"], "lock_sha256": context["lock"]["sha256"],
            "previous_record_sha256": context["previous_record_sha256"], "previous_record_kind": "roster_lock" if context["index"] == 0 else "step_completion", "previous_step_id": context["previous_step_id"],
            "ledger_sha256_after_step": sha256_file(ledger_path), "authorized_open": lists_now["authorized_open"], "authorized_locked_test": lists_now["authorized_locked_test"],
            "ledger_event_type": step.get("ledger_event_type"), "ledger_scope": step.get("quadrant") if step.get("ledger_event_type") else None,
            "ledger_row_appended_in_this_run": bool(row_appended), "authorized_by_log_entries": context["authorized_by_log_entries"],
            "counts": {**results_doc.get("counts", {}), "failed_attempts_before": n_failed_before},
            "row_key_hashes": [
                {"eval_label": e["eval_label"], "view": e["view"], "tw_test_subset": e["tw_test_subset"], "n_rows": e["n_rows"], "row_keys_sha256": e["row_keys_sha256"]}
                for e in results_doc.get("evaluation_sets", [])
            ],
            "output_files": {relative_to_repo(paths, results_path): sha256_bytes(results_bytes), relative_to_repo(paths, summary_path): sha256_bytes(summary_bytes)},
            "fetch_counts": fetch_counts, "align_counts": align_counts,
            "model_fingerprints": results_doc.get("model_fingerprints"),
            **read_library_versions(),
        })
        assert_no_private_identifiers(completion)
        write_new_file_exclusive(record_path, json_text(completion).encode("utf-8"))
        progress["stage"] = "10_verify_outputs"
        check = verify_step_completion_record(
            paths, step, expected_previous_sha256=(None if context["index"] == 0 else context["previous_record_sha256"]), lock_chain=context["lock"]["chain"],
        )
        if check["state"] != "verified":
            raise RuntimeError("The completion record of the step does not verify after it was written")
        _write_action_run_record(
            paths, config, argv, step_id, {"action": "step", "step_id": step_id, "state": "complete_verified", "counts": completion["counts"], "ledger_rows_appended": row_appended},
            (ledger_path, roster_lock_path(paths, context["lock"]["version"])), (results_path, summary_path, record_path),
        )
    except _StepStoppedResumable as stop:
        lines = [("step", step_id), ("state", stop.state), ("ledger_rows_appended", row_appended)]
        lines += [(f"fetch_{k}", v) for k, v in sorted(stop.counts.items()) if isinstance(v, (int, float, str, bool))]
        return {"exit_code": 1, "lines": lines}
    except Exception as exc:  # noqa: BLE001 - every failure after the ledger row is recorded as a failed attempt and reported; nothing is hidden.
        attempt_path, n = _write_failed_attempt(paths, step_id, exc, progress["stage"])
        return {"exit_code": 1, "lines": [
            ("step", step_id), ("state", "failed_after_ledger_row"), ("ledger_rows_appended", row_appended),
            ("error_class", type(exc).__name__), ("stage_reached", progress["stage"]), ("failed_attempt_number", n),
            ("failed_attempt_file", relative_to_repo(paths, attempt_path)),
        ]}

    lines = [("step", step_id), ("state", "complete_verified"), ("ledger_rows_appended", row_appended)]
    lines += [("authorized_open", _lists_text(completion["authorized_open"])), ("authorized_locked_test", _lists_text(completion["authorized_locked_test"]))]
    lines += [(f"count_{k}", v) for k, v in sorted(completion["counts"].items())]
    for table in results_doc.get("tables", []):
        if table["table_role"] != "pre_registered_winner_table" or table["status"] not in ("ok", "single_candidate"):
            continue
        label = "table::" + "::".join([table["eval_label"], table["tw_test_subset"], table["view"], table["group"], table["scale_head"]])
        if table["status"] == "ok":
            win = table["g1_19_result"]
            value = f"winner={win['winner_model_id']} winner_ipw_score={win['winner_ipw_score']:.6f} candidates={table['n_candidates_compared']} frame_power={table['frame_power_label']}"
        else:
            value = f"single_candidate={table['single_candidate_result_id']} ipw_score={table['candidates'][0]['ipw_score_option3a']:.6f} frame_power={table['frame_power_label']}"
        lines.append((label, value))
    lines += [("results_full_sha256", completion["output_files"][relative_to_repo(paths, results_path)]), ("summary_sha256", completion["output_files"][relative_to_repo(paths, summary_path)]), ("completion_record_sha256", check["sha256"])]
    return {"exit_code": 0, "lines": lines}


# ----------------------------------------------------------------------------------------------------------------------
# The handler for the command line.
# ----------------------------------------------------------------------------------------------------------------------

def _dry_run_precondition_line(paths, config, adapters, action, git_state_fn):
    """Evaluates, without writing anything, whether the action of a dry run would pass its checks before any change, and returns one `(label, value)` pair."""
    try:
        if action == "step":
            context = check_step_preconditions(paths, config, resolve_adapters(adapters), str(config.get("stage6_step") or ""))
            return ("dry_run_preconditions", "step_already_complete" if context["already_complete"] else ("ok_row_already_present" if context["row_present"] else "ok"))
        if action == "freeze":
            resolved = resolve_adapters(adapters)
            read_workers_from_config(config)
            if not authorized_lists_equal(read_authorized_lists(ledger_path_of(paths)), start_authorized_lists()):
                raise LockViolationError("Refused: the ledger is not in the start state")
            if list_roster_lock_versions(paths):
                raise LockViolationError("Refused: a roster lock exists already")
            manifest = build_code_manifest(paths, resolved)
            git_state = (git_state_fn or read_git_state_of_paths)(paths["repo_root"], sorted(manifest))
            if git_state.get("paths_not_tracked_or_modified") or str(git_state.get("git_commit") or "unknown") == "unknown":
                raise LockViolationError(f"Refused: {len(git_state.get('paths_not_tracked_or_modified') or [])} of the {len(manifest)} files of the code manifest are not tracked or are modified")
            return ("dry_run_preconditions", f"ok would_fit_models={len(STAGE6_ROSTER_V1) * len(STAGE6_VIEWS_V1)} code_manifest_files={len(manifest)}")
        if action == "record-freeze":
            validate_authorizing_log_entries(log_path_of(paths), config.get("authorized_by_log_entries"))
            chain = load_roster_lock_chain(paths)
            return ("dry_run_preconditions", f"ok lock_version={chain['highest_version']}")
        if action == "amend-freeze":
            validate_authorizing_log_entries(log_path_of(paths), config.get("authorized_by_log_entries"))
            lock = load_recorded_lock(paths)
            changed = diff_code_manifests(lock["doc"]["code_manifest"], build_code_manifest(paths, resolve_adapters(adapters)))
            return ("dry_run_preconditions", f"ok changed_code_files={len(changed)}" if changed else "would_refuse: no file of the code manifest differs")
        return ("dry_run_preconditions", "not_applicable")
    except (LockViolationError, ValueError) as exc:
        return ("dry_run_preconditions", "would_refuse: " + scrub_message(exc, paths["repo_root"]))


def run_open_and_score_stage6(paths, config, argv, *, adapters=None, fetch_fn=None, sleep_fn=None, monotonic_fn=None, align_fn=None, git_state_fn=None):
    """Handler of the command-line segment: runs one action of the sequenced opening and returns an exit code (0 done, 2 refused before anything was changed, 1 stopped after a ledger row without completing). Prints only tab-separated `label<TAB>value` lines with counts, states, hashes and aggregate scores.

    Config keys: `dry_run` (bool), `stage6_action` (`status`, `freeze`, `record-freeze`, `step`, `amend-freeze`; default `status`), `stage6_step` (a step id), `authorized_by_log_entries` (text such as `"320, 321"`), `stage6_workers` (integer of at least 1, default 1), `stage6_amend_reason` (text), `allow_tw_detail_fetch_remaining` (bool, default False), `seed` (copied into run records), and the keys that the detail fetch and the alignment read (`max_requests`, `max_runtime_seconds`, `max_bytes`, `min_free_disk_gb`, `overwrite`, `overwrite_mode`). `adapters` is the adapter object or module (default: `stages.stage6_model_adapters`, imported when an action needs it). `fetch_fn`, `sleep_fn` and `monotonic_fn` are passed to the detail fetch; `align_fn` replaces `align_locked_test_entries`; `git_state_fn(repo_root, relative_paths)` replaces `read_git_state_of_paths`.

    With `dry_run` True, and for the action `status`, nothing is written, appended, fitted or sent.
    """
    action = str(config.get("stage6_action") or "status").strip()
    dry_run = bool(config.get("dry_run", False))
    out = [format_output_line("segment", SEGMENT_NAME), format_output_line("action", action), format_output_line("dry_run", "true" if dry_run else "false")]
    exit_code = 0
    try:
        if action not in STAGE6_ACTIONS:
            raise ValueError("Refused: stage6_action must be one of " + ", ".join(STAGE6_ACTIONS))
        if dry_run or action == "status":
            out.extend(status_lines(describe_sequence_state(paths)))
            if action != "status":
                if action == "step":
                    out.append(format_output_line("dry_run_step", str(config.get("stage6_step") or "")))
                out.append(format_output_line(*_dry_run_precondition_line(paths, config, adapters, action, git_state_fn)))
            out.extend(format_output_line(label, 0) for label in ("files_written", "ledger_rows_appended", "models_fitted", "requests_sent"))
        elif action == "freeze":
            out.extend(format_output_line(k, v) for k, v in run_freeze(paths, config, argv, resolve_adapters(adapters), git_state_fn=git_state_fn).items())
        elif action == "record-freeze":
            out.extend(format_output_line(k, v) for k, v in run_record_freeze(paths, config, argv).items())
        elif action == "amend-freeze":
            out.extend(format_output_line(k, v) for k, v in run_amend_freeze(paths, config, argv, resolve_adapters(adapters), git_state_fn=git_state_fn).items())
        else:
            outcome = run_step(paths, config, argv, resolve_adapters(adapters), str(config.get("stage6_step") or ""), fetch_fn=fetch_fn, sleep_fn=sleep_fn, monotonic_fn=monotonic_fn, align_fn=align_fn)
            out.extend(format_output_line(label, value) for label, value in outcome["lines"])
            exit_code = int(outcome["exit_code"])
    except LedgerStateUnexpectedError as exc:
        out.append(format_output_line("stopped", scrub_message(exc, paths["repo_root"])))
        out.append(format_output_line("state", "ledger_state_unexpected"))
        exit_code = 1
    except (LockViolationError, ValueError) as exc:
        out.append(format_output_line("refused", scrub_message(exc, paths["repo_root"])))
        exit_code = 2
    for line in out:
        print(line)
    return exit_code
