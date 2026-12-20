"""AI-designed isolated Stage 5 candidate model workspace (`Data analysis/ai_fs_sequence_model/`) implementing fold-internal anti-jurisdiction causal feature selection paired with a compact gap-aware Causal Residual GRU (`fs_causal_residual_gru`) and Causal Masked Self-Attention Transformer (`fs_causal_residual_transformer`), benchmarked against `fs_linear_ridge` and `fs_causal_ewma_ridge` for Tier 1 (h = 0) and Tier 2 (h = 1) across all quadrants and cutoffs (`2018-12`, `2022-12`) under strict `opening_ledger.tsv` seal enforcement.

Written on 2026-12-19 (Gemini 4 Neon in Google Antigravity) per student request for an AI-designed ideal candidate model targeting the active project-wide horizon scope Tier 1 (h = 0) and Tier 2 (h = 1) (with h = 12, 36, 60 retired project-wide per W6 Cell 37 & Entry 305) and testing the student's hypothesis combining feature selection with recurrent/transformer sequence architectures. Strictly complies with ALL locked Stage 5 & Governance §3.5 rules without exceptions: zero `is_TW` or `model_stratum_id` inputs, exclusion of annual country-specific IMF fingerprinting columns in pooled cross-market mode, fold-internal Suite 10C `HGB` `is_TW` AUC purity filter + forward-stepwise/drop-one inner-CV feature selection, locked `W5_2004_tw_us_overlap` within-economy macro z-scoring (purged on `TB`), `Option M-A` selective macro smoothing, `NL-H3` `robust_softsign` on financial ratios, `NL-H2` `pw_lin_iso` additive linear-skip on `earnings_yield`, `D2` `pair1_10y_curve` collinearity guard, exact analytical BPTT/attention gradients for `Option 2A` Student-t(m) + Hurdle-LogNormal(w) MLE optimization via deterministic `L-BFGS-B`, locked `D4c het` primary residual-scale scoring alongside `homo_no_lag`, dual frozen `CS` + purged `TB` CV with `min(CS, TB)` deciding sanity check, `G1-19` 50%-SE tie-band ordered lexicographically `(model_complexity -> feature_count)` excluding data collection cost, mandatory post-selection `Suite 10C` OOF `is_TW` `ROC-AUC/BSS` audit, and exact analytical input-lag gradient attribution per W6 Cell 57. Outputs route strictly to git-ignored `processed/model_preprocessed/ai_fs_sequence_model/`.
"""
import argparse
import concurrent.futures
import datetime
import hashlib
import json
import math
import os
import sys
import warnings
from pathlib import Path

PIPELINE_DIR = Path(__file__).resolve().parents[2] / "Data pipeline"
if str(PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(PIPELINE_DIR))

from core.calibration_diagnostics import _require_scientific_stack, assert_no_private_identifiers
from core.locks import LockViolationError
from core.paths import build_project_paths, find_repo_root
from core.scoring import select_winner_cheapest_within_50pct_bound
from core.stage5_cross_hazard_interaction_diagnostics import (
    _precompute_view_cv_context,
    load_precutoff_macro_series_by_economy,
)
from core.stage5_feature_target_correlation import (
    CATEGORICAL_CODE_COLS,
    GLOBAL_MACRO_COLS,
    H4_SENSITIVITY_ONLY_COLS,
    LOG10_POSITIVE_SCALE_COLS,
    NON_FEATURE_ALIGNED_COLS,
    PRICE_CONTAINING_COLS,
    PRIOR_PRICE_LAG_COLS,
    SINGLE_ECONOMY_MACRO_COLS,
)
from core.stage5_hazard_mitigation_diagnostics import (
    HOME_LEAK_RE,
    _load_authorized_open_views_and_suite5,
    _parse_float_opt,
    inspect_authorized_open_quadrants,
    parse_score_quadrants_arg,
)
from core.stage5_locked_mitigation_and_macro_diagnostics import (
    LOCKED_WINDOW,
    _build_scale_cov_matrices,
    _compute_global_w5_z_pair,
    _load_global_month_series,
)
from core.stage5_mitigation_selection_and_window_diagnostics import (
    _build_h2_with_extended_h3,
    _prepare_fixed_and_causal_window_stats,
    apply_extended_hazard3_transform,
)
from core.stage5_nonlinear_mitigation_diagnostics import (
    OPTION_MA_LOCKED_MACRO_SMOOTH_COLS,
    _build_spline_feature_pair,
    _compute_binary_roc_auc_and_bss,
    _fit_nl_sym_predictions_and_oof,
    _require_nonlinear_stack,
    score_option2a_predictions_both_scales,
)
from core.stage5_selective_smoothing_and_h2_confidence_diagnostics import (
    compute_fast_pit_coverages_50_90_95,
    compute_paired_comparison_with_confidence,
)
from stages.stage3_align import ALIGNED_TIER1_COLUMNS, ALIGNED_TIER2_COLUMNS, MACRO_PANEL_COLUMNS
from stages.stage3_evaluate import _month_to_int

MODEL_ID = "ai_fs_sequence_model"
PRIMARY_SCALE_HEAD = "het_locked_d4c_uses_lag1_w_in_scale_only"
DEFAULT_VIEWS = ("tier1", "h1")
ALLOWED_VIEWS = frozenset({"tier1", "h1"})
SUPPORTED_QUADRANTS = ("Q1_18", "Q3_18", "Q1_22", "Q3_22", "Q2_18", "Q4_18", "Q2_22", "Q4_22")
QUADRANT_CUTOFF_MONTH = {
    "Q1_18": "2018-12",
    "Q3_18": "2018-12",
    "Q2_18": "2018-12",
    "Q4_18": "2018-12",
    "Q1_22": "2022-12",
    "Q3_22": "2022-12",
    "Q2_22": "2022-12",
    "Q4_22": "2022-12",
}

MODEL_COMPLEXITY_RANK = {
    "fs_linear_ridge": 1,
    "fs_causal_ewma_ridge": 2,
    "fs_spline_ridge": 3,
    "fs_hgb": 4,
    "fs_causal_residual_gru": 5,
    "fs_causal_residual_transformer": 6,
}
DEFAULT_ALL_TOPOLOGIES = (
    "fs_linear_ridge",
    "fs_causal_ewma_ridge",
    "fs_spline_ridge",
    "fs_hgb",
    "fs_causal_residual_gru",
    "fs_causal_residual_transformer",
)
MODEL_GRADING_COST_RULE = "lexicographic_model_complexity_then_feature_count_excluding_collection_cost"

FORBIDDEN_PREDICTOR_COLS = frozenset({
    "is_TW",
    "is_tw",
    "jurisdiction_exchange",
    "home_economy_iso2",
    "sampling_stratum_id",
    "model_stratum_id_2018_hist",
    "model_stratum_id_2022_hist",
    "entity_id",
    "side",
    "train_cv_fold",
    "y_high",
    "y_low",
    "m_direction",
    "w_gap",
})

SINGLE_MARKET_FIRM_COLS = frozenset({
    "twse_div_yield_pct",
    "operating_margin",
    "roa",
    "roe",
    "gross_profitability",
    "ebitda_margin",
    "capex_to_assets",
    "debt_to_assets",
    "debt_ex_op_lease_to_assets_ex_rou",
    "net_debt_to_assets",
    "interest_coverage",
    "current_ratio",
    "cash_to_assets",
    "fcf_to_assets",
    "accruals_to_assets",
    "asset_turnover",
    "rd_to_assets",
    "asset_growth_12m",
    "revenue_growth_12m",
    "fcf_yield",
    "buyback_yield",
    "total_shareholder_yield",
    "real_2025_usd_public_float",
    "expected_volatility",
    "trailing_12m_8k_count",
})

# Suite 10C documented high-leakage country-specific annual/credit series banned from pooled nonlinear sequence inputs
SUITE10C_HIGH_FINGERPRINT_MACRO_COLS = frozenset({
    "imf_real_gdp_growth",
    "imf_gov_revenue_gdp",
    "imf_gov_balance_gdp",
    "imf_gov_debt_gdp",
    "imf_current_account_gdp",
    "imf_cpi_annual_pct",
    "imf_unemp_rate",
    "imf_gdp_per_capita_usd",
    "imf_gdp_per_capita_ppp",
    "imf_gdp_per_capita_yoy_pct",
    "home_credit_spread",
})

# Primary AI candidate pool: strictly shared TW+US firm/entry + Suite 10C zero-leakage global macros + higher-freq macros gated by fold-internal AUC check
DEFAULT_ALL_CAUSAL_SHARED_POOL = (
    "lag1_w_gap",
    "lag1_m_direction",
    "real_2025_usd_mcap_fx",
    "real_2025_usd_dollar_volume",
    "book_to_market",
    "earnings_yield",
    "trailing_12m_div_yield",
    "share_issuance_12m",
    "ecb_ciss_monthly",
    "epu_global_index",
    "gpr_global_index",
    "wg_svar",
    "wg_baa_aaa_spread",
    "shiller_cape",
    "imf_pcps_energy_12m_pct",
    "home_m2_12m_pct",
    "home_yield_curve",
)

# Companion strict zero-price / zero-lag shared pool for direct apples-to-apples comparison against Cell 46
DEFAULT_NON_PRICE_SHARED_POOL = (
    "share_issuance_12m",
    "ecb_ciss_monthly",
    "epu_global_index",
    "gpr_global_index",
    "wg_baa_aaa_spread",
    "imf_pcps_energy_12m_pct",
    "home_m2_12m_pct",
    "home_yield_curve",
    "home_10y_yield",
    "home_cb_balance_sheet_12m_pct",
)

# US-only SEC EDGAR sibling pools (allows US-only fundamental & US macro columns without cross-market jurisdiction leakage)
DEFAULT_US_SEC_ALL_CAUSAL_POOL = (
    "lag1_w_gap",
    "lag1_m_direction",
    "real_2025_usd_mcap_fx",
    "real_2025_usd_dollar_volume",
    "book_to_market",
    "earnings_yield",
    "trailing_12m_div_yield",
    "share_issuance_12m",
    "operating_margin",
    "roa",
    "roe",
    "gross_profitability",
    "capex_to_assets",
    "debt_ex_op_lease_to_assets_ex_rou",
    "cash_to_assets",
    "asset_growth_12m",
    "revenue_growth_12m",
    "ecb_ciss_monthly",
    "epu_global_index",
    "wg_baa_aaa_spread",
    "us_rdpi_12m_pct",
    "us_yield_curve_10y_3m",
)

DEFAULT_US_SEC_NON_PRICE_POOL = (
    "share_issuance_12m",
    "operating_margin",
    "roa",
    "roe",
    "gross_profitability",
    "capex_to_assets",
    "debt_ex_op_lease_to_assets_ex_rou",
    "cash_to_assets",
    "asset_growth_12m",
    "revenue_growth_12m",
    "ecb_ciss_monthly",
    "epu_global_index",
    "wg_baa_aaa_spread",
    "us_rdpi_12m_pct",
    "us_yield_curve_10y_3m",
)

# The ONE table of track specifications: `run_all_tracks_suite` (cross-validation), the pool choices of `main`, and `load_sequence_training_inputs_of_authorized_quadrant` (frozen fit) all read it.
# Each tuple: (track_name, candidate pool, market_subset, pooled_cross_market, enforce_no_prior_prices, enforce_no_price_containing).
TRACK_SPECS = (
    ("pooled_all_causal_shared", DEFAULT_ALL_CAUSAL_SHARED_POOL, "ALL", True, False, False),
    ("pooled_non_price_shared", DEFAULT_NON_PRICE_SHARED_POOL, "ALL", True, True, True),
    ("us_sec_all_causal", DEFAULT_US_SEC_ALL_CAUSAL_POOL, "US", False, False, False),
    ("us_sec_non_price", DEFAULT_US_SEC_NON_PRICE_POOL, "US", False, True, True),
)
# Quadrants whose rows a frozen fit may train on (pre-cutoff rows of training companies); every other quadrant is refused before any file is opened.
FROZEN_FIT_TRAINING_QUADRANTS = ("Q1_18", "Q1_22")
VIEW_KEY_TO_TIER_AND_HORIZON = {"tier1": ("tier1", 0), "h1": ("tier2", 1)}
FROZEN_FIT_TOPOLOGIES = ("fs_linear_ridge", "fs_causal_ewma_ridge", "fs_causal_residual_gru", "fs_causal_residual_transformer")

DEFAULT_SEQ_LEN = 6
DEFAULT_GAP_DECAY = 0.5
DEFAULT_HIDDEN_DIM = 8
DEFAULT_MAX_SELECTED_FEATURES = 8
DEFAULT_MAX_SINGLE_COL_IS_TW_AUC = 0.70
DEFAULT_MIN_STEP_GAIN = 0.0005
DEFAULT_RIDGE_L2_GRID = (1.0, 10.0, 100.0, 500.0, 2000.0)
DEFAULT_SEQ_L2_GRID = (1e-2, 1e-1, 1.0)
LOG_SCALE_L2_PRIOR = 1e-4
MAX_SEQ_ROWS_GUARD = 60_000
MAX_SEQ_LEN_GUARD = 24
MAX_POOL_FEATURES_GUARD = 64


def compute_model_grading_cost_rank(topology, feature_count):
    """Returns student-locked G1-19 model-grading parsimony key ordered lexicographically (model_complexity -> feature_count), explicitly excluding data collection cost. Pure function."""
    topo = str(topology).strip()
    if topo not in MODEL_COMPLEXITY_RANK:
        raise ValueError(f"Unknown topology {topology!r}; expected one of {sorted(MODEL_COMPLEXITY_RANK)}")
    f_cnt = int(feature_count)
    if f_cnt < 1:
        raise ValueError(f"feature_count must be >= 1, got {feature_count}")
    c_rank = int(MODEL_COMPLEXITY_RANK[topo])
    return {
        "topology": topo,
        "model_complexity_rank": c_rank,
        "feature_count": f_cnt,
        "cost_rank": float(c_rank),
        "n_families_slot": f_cnt,
        "lexicographic_key": [c_rank, f_cnt],
        "collection_cost_included": False,
        "rule": MODEL_GRADING_COST_RULE,
    }


def validate_ai_candidate_pool(
    feature_columns,
    *,
    pooled_cross_market=True,
    allow_suite10c_annual_imf=False,
    enforce_no_prior_prices=False,
    enforce_no_price_containing=False,
):
    """Validates candidate pool columns strictly against Governance §3.5 anti-jurisdiction, D2 collinearity, and Suite 10C purity rules. Pure function."""
    cols = [str(c).strip() for c in feature_columns if str(c).strip()]
    if not cols:
        raise ValueError("Refused: candidate feature pool must be non-empty")
    if len(set(cols)) != len(cols):
        raise ValueError("Refused: duplicate columns in candidate feature pool")
    if len(cols) > MAX_POOL_FEATURES_GUARD:
        raise ValueError(f"Refused: candidate pool size {len(cols)} exceeds MAX_POOL_FEATURES_GUARD={MAX_POOL_FEATURES_GUARD}")

    common_schema = set(ALIGNED_TIER1_COLUMNS) & set(ALIGNED_TIER2_COLUMNS)
    for col in cols:
        if col in FORBIDDEN_PREDICTOR_COLS or col in NON_FEATURE_ALIGNED_COLS:
            raise LockViolationError(
                f"Refused: column {col!r} is forbidden as a model predictor under Governance §3.5 / anti-leakage locks"
            )
        if col in CATEGORICAL_CODE_COLS:
            raise ValueError(f"Refused: categorical column {col!r} is excluded from continuous sequence inputs")
        if col not in common_schema:
            raise ValueError(f"Refused: column {col!r} is not present in both canonical Tier 1 and Tier 2 schemas")
        if pooled_cross_market and (col in SINGLE_ECONOMY_MACRO_COLS or col in SINGLE_MARKET_FIRM_COLS):
            raise LockViolationError(
                f"Refused: single-market column {col!r} leaks jurisdiction in pooled cross-market mode"
            )
        if pooled_cross_market and (not allow_suite10c_annual_imf) and col in SUITE10C_HIGH_FINGERPRINT_MACRO_COLS:
            raise LockViolationError(
                f"Refused: Suite 10C high-fingerprint column {col!r} (CS HGB is_TW AUC 0.924-0.973) is banned in strict §3.5 pooled nonlinear sequence models"
            )
        if enforce_no_prior_prices and col in PRIOR_PRICE_LAG_COLS:
            raise ValueError(f"Refused: prior-price lag column {col!r} violates enforce_no_prior_prices=True")
        if enforce_no_price_containing and col in PRICE_CONTAINING_COLS:
            raise ValueError(f"Refused: price-containing column {col!r} violates enforce_no_price_containing=True")

    col_set = set(cols)
    if H4_SENSITIVITY_ONLY_COLS.intersection(col_set) and (
        "home_10y_yield" in col_set and "home_yield_curve" in col_set
    ):
        raise ValueError(
            "Refused: H4/D2 exact collinearity violation — never stack home_short_rate with (home_10y_yield, home_yield_curve)"
        )
    return tuple(cols)


def _sigmoid_stable(x, np):
    """Numerically stable logistic sigmoid. Pure function."""
    return 1.0 / (1.0 + np.exp(-np.clip(x, -40.0, 40.0)))


def build_causal_company_sequences(
    X_rows,
    entity_ids,
    month_ints,
    *,
    seq_len=DEFAULT_SEQ_LEN,
    gap_decay=DEFAULT_GAP_DECAY,
    history_X=None,
    history_entity_ids=None,
    history_month_ints=None,
    history_max_allowed_month_int=None,
    np=None,
):
    """Constructs strictly causal, per-company lookback sequences `(N, L, D)` with explicit padding masks and calendar-gap decay factors without ever leaking future months or crossing entities. Pure function.

    When `history_*` is None, each row `i` attends ONLY to rows of the same `entity_id` in `X_rows` with `month_int <= month_ints[i]` (chronologically sorted; current row `i` always occupies step `L - 1`).
    When `history_*` is provided (e.g., for test rows in `TB` or cross-cutoff `Q3` using prior strictly causal history), each target row `i` may also look back at strictly earlier causal rows of the same `entity_id` from `history_*` satisfying `m_hist < month_ints[i]` (and `<= history_max_allowed_month_int` if given).
    """
    if np is None:
        np, _, _, _ = _require_scientific_stack()
    L = int(seq_len)
    if L < 1 or L > MAX_SEQ_LEN_GUARD:
        raise ValueError(f"seq_len must be in [1, {MAX_SEQ_LEN_GUARD}], got {seq_len}")
    g_dec = float(gap_decay)
    if not (0.0 <= g_dec <= 1.0):
        raise ValueError(f"gap_decay must lie in [0, 1], got {gap_decay}")

    X_a = np.asarray(X_rows, dtype=np.float64)
    if X_a.ndim != 2:
        raise ValueError(f"X_rows must be 2D, got shape {X_a.shape}")
    n, d = X_a.shape
    if n > MAX_SEQ_ROWS_GUARD:
        raise ValueError(f"Row count {n} exceeds MAX_SEQ_ROWS_GUARD={MAX_SEQ_ROWS_GUARD}")
    eids = [str(e) for e in entity_ids]
    m_ints = [int(m) for m in month_ints]
    if len(eids) != n or len(m_ints) != n:
        raise ValueError("entity_ids and month_ints length must match X_rows")

    # Build per-entity chronologically sorted causal lookup pools
    hist_by_eid = {}
    if history_X is not None and history_entity_ids is not None and history_month_ints is not None:
        H_a = np.asarray(history_X, dtype=np.float64)
        if H_a.ndim != 2 or H_a.shape[1] != d:
            raise ValueError(f"history_X feature width {H_a.shape} must match X_rows width {d}")
        for h_i, (he, hm) in enumerate(zip(history_entity_ids, history_month_ints)):
            hm_i = int(hm)
            if history_max_allowed_month_int is not None and hm_i > int(history_max_allowed_month_int):
                continue
            hist_by_eid.setdefault(str(he), {})[hm_i] = H_a[h_i]

    # Map rows by entity and month (within target block, strictly causal <= month_i)
    own_by_eid = {}
    for idx in range(n):
        own_by_eid.setdefault(eids[idx], []).append((m_ints[idx], idx))
    for eid in own_by_eid:
        own_by_eid[eid].sort(key=lambda t: (t[0], t[1]))

    X_seq = np.zeros((n, L, d), dtype=np.float64)
    M_seq = np.zeros((n, L), dtype=np.float64)
    G_seq = np.zeros((n, L), dtype=np.float64)

    for eid, pairs in own_by_eid.items():
        # Merge strictly earlier external history months + current block months into ordered timeline
        ext_map = hist_by_eid.get(eid, {})
        ext_items = sorted((m, vec) for m, vec in ext_map.items())
        timeline_months = []
        timeline_vecs = []
        ext_ptr = 0
        for cur_m, cur_idx in pairs:
            while ext_ptr < len(ext_items) and ext_items[ext_ptr][0] < cur_m:
                if not timeline_months or ext_items[ext_ptr][0] > timeline_months[-1]:
                    timeline_months.append(ext_items[ext_ptr][0])
                    timeline_vecs.append(ext_items[ext_ptr][1])
                ext_ptr += 1
            # Append current observation (strictly causal: current row sits at right edge L - 1)
            win_months = []
            win_vecs = []
            # Collect up to L - 1 strictly earlier causal entries from timeline
            for k_back in range(len(timeline_months) - 1, -1, -1):
                if timeline_months[k_back] < cur_m:
                    win_months.append(timeline_months[k_back])
                    win_vecs.append(timeline_vecs[k_back])
                    if len(win_months) >= L - 1:
                        break
            win_months.reverse()
            win_vecs.reverse()
            win_months.append(cur_m)
            win_vecs.append(X_a[cur_idx])

            k_len = len(win_months)
            offset = L - k_len
            for pos in range(k_len):
                slot = offset + pos
                X_seq[cur_idx, slot, :] = win_vecs[pos]
                M_seq[cur_idx, slot] = 1.0
                if pos > 0:
                    dt = max(1, win_months[pos] - win_months[pos - 1])
                    G_seq[cur_idx, slot] = g_dec ** (dt - 1)
                else:
                    G_seq[cur_idx, slot] = 0.0

            if not timeline_months or cur_m > timeline_months[-1]:
                timeline_months.append(cur_m)
                timeline_vecs.append(X_a[cur_idx])
            elif cur_m == timeline_months[-1]:
                timeline_vecs[-1] = X_a[cur_idx]

    return {
        "X_seq": X_seq,
        "M_seq": M_seq,
        "G_seq": G_seq,
        "seq_len": L,
        "gap_decay": g_dec,
    }


def compute_causal_ewma_features(seq_bundle, *, alphas=(0.50, 0.15), np=None):
    """Computes strictly causal gap-aware multi-scale Exponentially Weighted Moving Average summaries `[X_t, EWMA_fast, EWMA_slow]` from `seq_bundle`. Pure function."""
    if np is None:
        np, _, _, _ = _require_scientific_stack()
    X_seq = seq_bundle["X_seq"]
    M_seq = seq_bundle["M_seq"]
    G_seq = seq_bundle["G_seq"]
    n, L, d = X_seq.shape
    parts = [X_seq[:, -1, :]]
    for alpha in alphas:
        a = float(alpha)
        state = np.zeros((n, d), dtype=np.float64)
        has_prev = np.zeros((n, 1), dtype=np.float64)
        for k in range(L):
            mk = M_seq[:, k : k + 1]
            gk = G_seq[:, k : k + 1]
            eff_retain = (1.0 - a) * gk
            decayed = state * eff_retain
            updated = np.where(has_prev > 0.5, a * X_seq[:, k, :] + (1.0 - a) * decayed, X_seq[:, k, :])
            state = mk * updated + (1.0 - mk) * state
            has_prev = np.maximum(has_prev, mk)
        parts.append(state)
    return np.concatenate(parts, axis=1)


def _unpack_gru_params(theta, *, d_in, hidden_dim, include_log_scales=True):
    """Unpacks flat parameter vector for `fs_causal_residual_gru` (`W_lin, b_lin, W_u, U_u, b_u, W_r, U_r, b_r, W_c, U_c, b_c, W_out[, log_s_m, log_s_z]`). Pure function."""
    idx = 0
    W_lin = theta[idx : idx + d_in * 2].reshape(d_in, 2); idx += d_in * 2
    b_lin = theta[idx : idx + 2]; idx += 2
    W_u = theta[idx : idx + d_in * hidden_dim].reshape(d_in, hidden_dim); idx += d_in * hidden_dim
    U_u = theta[idx : idx + hidden_dim * hidden_dim].reshape(hidden_dim, hidden_dim); idx += hidden_dim * hidden_dim
    b_u = theta[idx : idx + hidden_dim]; idx += hidden_dim
    W_r = theta[idx : idx + d_in * hidden_dim].reshape(d_in, hidden_dim); idx += d_in * hidden_dim
    U_r = theta[idx : idx + hidden_dim * hidden_dim].reshape(hidden_dim, hidden_dim); idx += hidden_dim * hidden_dim
    b_r = theta[idx : idx + hidden_dim]; idx += hidden_dim
    W_c = theta[idx : idx + d_in * hidden_dim].reshape(d_in, hidden_dim); idx += d_in * hidden_dim
    U_c = theta[idx : idx + hidden_dim * hidden_dim].reshape(hidden_dim, hidden_dim); idx += hidden_dim * hidden_dim
    b_c = theta[idx : idx + hidden_dim]; idx += hidden_dim
    W_out = theta[idx : idx + hidden_dim * 2].reshape(hidden_dim, 2); idx += hidden_dim * 2
    p = {
        "W_lin": W_lin, "b_lin": b_lin,
        "W_u": W_u, "U_u": U_u, "b_u": b_u,
        "W_r": W_r, "U_r": U_r, "b_r": b_r,
        "W_c": W_c, "U_c": U_c, "b_c": b_c,
        "W_out": W_out,
    }
    if include_log_scales:
        p["log_s_m"] = float(theta[idx])
        p["log_s_z"] = float(theta[idx + 1])
        idx += 2
    return p, idx


def _unpack_transformer_params(theta, *, d_in, d_model, seq_len, include_log_scales=True):
    """Unpacks flat parameter vector for `fs_causal_residual_transformer` (linear skip + causal single-head scaled dot-product self-attention with learnable lag bias). Pure function."""
    idx = 0
    W_lin = theta[idx : idx + d_in * 2].reshape(d_in, 2); idx += d_in * 2
    b_lin = theta[idx : idx + 2]; idx += 2
    W_emb = theta[idx : idx + d_in * d_model].reshape(d_in, d_model); idx += d_in * d_model
    b_emb = theta[idx : idx + d_model]; idx += d_model
    W_Q = theta[idx : idx + d_model * d_model].reshape(d_model, d_model); idx += d_model * d_model
    W_K = theta[idx : idx + d_model * d_model].reshape(d_model, d_model); idx += d_model * d_model
    W_V = theta[idx : idx + d_model * d_model].reshape(d_model, d_model); idx += d_model * d_model
    lag_bias = theta[idx : idx + seq_len]; idx += seq_len
    W_O = theta[idx : idx + d_model * d_model].reshape(d_model, d_model); idx += d_model * d_model
    b_O = theta[idx : idx + d_model]; idx += d_model
    W_out = theta[idx : idx + d_model * 2].reshape(d_model, 2); idx += d_model * 2
    p = {
        "W_lin": W_lin, "b_lin": b_lin,
        "W_emb": W_emb, "b_emb": b_emb,
        "W_Q": W_Q, "W_K": W_K, "W_V": W_V,
        "lag_bias": lag_bias,
        "W_O": W_O, "b_O": b_O, "W_out": W_out,
    }
    if include_log_scales:
        p["log_s_m"] = float(theta[idx])
        p["log_s_z"] = float(theta[idx + 1])
        idx += 2
    return p, idx


def _compute_option2a_loss_and_dY(Y_hat, Y_std, target_weights, *, log_s_m, log_s_z, fixed_m_df, loss_mode, np):
    """Computes exact data loss and `dL/dY_hat` (+ `dL/d(log_s_m, log_s_z)` for `option2a_mle`). Pure function."""
    err = Y_hat - Y_std
    w_t = np.asarray(target_weights, dtype=np.float64)
    if loss_mode == "option2a_mle":
        nu = float(fixed_m_df)
        sm2 = math.exp(2.0 * float(log_s_m))
        sz2 = math.exp(2.0 * float(log_s_z))
        rm = err[:, 0]
        rz = err[:, 1]
        wm = w_t[:, 0]
        wz = w_t[:, 1]
        rm2 = rm * rm
        rz2 = rz * rz
        denom_m = nu * sm2 + rm2
        nll_m = float(np.sum(wm * (log_s_m + 0.5 * (nu + 1.0) * np.log(1.0 + rm2 / (nu * sm2)))))
        nll_z = float(np.sum(wz * (log_s_z + 0.5 * rz2 / sz2)))
        prior_ls = float(LOG_SCALE_L2_PRIOR) * (log_s_m * log_s_m + log_s_z * log_s_z)
        dY = np.column_stack([wm * ((nu + 1.0) * rm / denom_m), wz * (rz / sz2)])
        d_ls_m = float(np.sum(wm * (1.0 - ((nu + 1.0) * rm2) / denom_m))) + 2.0 * float(LOG_SCALE_L2_PRIOR) * log_s_m
        d_ls_z = float(np.sum(wz * (1.0 - rz2 / sz2))) + 2.0 * float(LOG_SCALE_L2_PRIOR) * log_s_z
        return nll_m + nll_z + prior_ls, dY, np.array([d_ls_m, d_ls_z], dtype=np.float64)
    if loss_mode == "gaussian_mse":
        return 0.5 * float(np.sum(w_t * err * err)), w_t * err, None
    raise ValueError(f"Unknown loss_mode {loss_mode!r}")


def gru_forward_and_cache(theta, X_seq, M_seq, G_seq, *, hidden_dim, include_log_scales=True, np):
    """Vectorized forward pass of gap-aware Causal Residual GRU (`Y_hat = X_t @ W_lin + b_lin + h_{L-1} @ W_out`). Pure function."""
    n, L, d_in = X_seq.shape
    p, _ = _unpack_gru_params(theta, d_in=d_in, hidden_dim=hidden_dim, include_log_scales=include_log_scales)
    h = np.zeros((n, hidden_dim), dtype=np.float64)
    steps = []
    for k in range(L):
        xk = X_seq[:, k, :]
        mk = M_seq[:, k : k + 1]
        gk = G_seq[:, k : k + 1]
        h_prev = h
        h_tilde = h_prev * gk
        u_k = _sigmoid_stable(xk @ p["W_u"] + h_tilde @ p["U_u"] + p["b_u"][None, :], np)
        r_k = _sigmoid_stable(xk @ p["W_r"] + h_tilde @ p["U_r"] + p["b_r"][None, :], np)
        rh = r_k * h_tilde
        c_k = np.tanh(xk @ p["W_c"] + rh @ p["U_c"] + p["b_c"][None, :])
        h_cand = (1.0 - u_k) * h_tilde + u_k * c_k
        h = mk * h_cand + (1.0 - mk) * h_prev
        steps.append({"xk": xk, "mk": mk, "gk": gk, "h_tilde": h_tilde, "u": u_k, "r": r_k, "rh": rh, "c": c_k})
    Y_hat = X_seq[:, -1, :] @ p["W_lin"] + p["b_lin"][None, :] + h @ p["W_out"]
    return Y_hat, {"h_final": h, "steps": steps}, p


def gru_loss_and_grad(
    theta,
    X_seq,
    M_seq,
    G_seq,
    Y_std,
    target_weights,
    *,
    hidden_dim=DEFAULT_HIDDEN_DIM,
    loss_mode="option2a_mle",
    fixed_m_df=5.0,
    l2_weight_decay=1e-1,
    l2_lin_decay=1e-2,
    np=None,
):
    """Exact regularized Option 2A MLE / MSE objective and analytical BPTT gradient for `fs_causal_residual_gru`. Pure function."""
    if np is None:
        np, _, _, _ = _require_scientific_stack()
    use_mle = loss_mode == "option2a_mle"
    n, L, d_in = X_seq.shape
    Y_hat, cache, p = gru_forward_and_cache(
        theta, X_seq, M_seq, G_seq, hidden_dim=hidden_dim, include_log_scales=use_mle, np=np
    )
    data_loss, dY, scale_tail = _compute_option2a_loss_and_dY(
        Y_hat,
        Y_std,
        target_weights,
        log_s_m=p.get("log_s_m", 0.0),
        log_s_z=p.get("log_s_z", 0.0),
        fixed_m_df=fixed_m_df,
        loss_mode=loss_mode,
        np=np,
    )
    seq_weight_keys = ("W_u", "U_u", "W_r", "U_r", "W_c", "U_c", "W_out")
    reg_loss = 0.5 * float(l2_lin_decay) * float(np.sum(p["W_lin"] ** 2)) + 0.5 * float(l2_weight_decay) * sum(
        float(np.sum(p[k] ** 2)) for k in seq_weight_keys
    )

    dW_lin = X_seq[:, -1, :].T @ dY + float(l2_lin_decay) * p["W_lin"]
    db_lin = np.sum(dY, axis=0)
    dW_out = cache["h_final"].T @ dY + float(l2_weight_decay) * p["W_out"]
    dh = dY @ p["W_out"].T

    dW_u = np.zeros_like(p["W_u"]); dU_u = np.zeros_like(p["U_u"]); db_u = np.zeros_like(p["b_u"])
    dW_r = np.zeros_like(p["W_r"]); dU_r = np.zeros_like(p["U_r"]); db_r = np.zeros_like(p["b_r"])
    dW_c = np.zeros_like(p["W_c"]); dU_c = np.zeros_like(p["U_c"]); db_c = np.zeros_like(p["b_c"])

    for k in range(L - 1, -1, -1):
        st = cache["steps"][k]
        dh_act = dh * st["mk"]
        dh_pass = dh * (1.0 - st["mk"])
        dc = dh_act * st["u"]
        dpre_c = dc * (1.0 - st["c"] * st["c"])
        du = dh_act * (st["c"] - st["h_tilde"])
        dpre_u = du * st["u"] * (1.0 - st["u"])
        drh = dpre_c @ p["U_c"].T
        dr = drh * st["h_tilde"]
        dpre_r = dr * st["r"] * (1.0 - st["r"])

        dW_c += st["xk"].T @ dpre_c
        dU_c += st["rh"].T @ dpre_c
        db_c += np.sum(dpre_c, axis=0)
        dW_r += st["xk"].T @ dpre_r
        dU_r += st["h_tilde"].T @ dpre_r
        db_r += np.sum(dpre_r, axis=0)
        dW_u += st["xk"].T @ dpre_u
        dU_u += st["h_tilde"].T @ dpre_u
        db_u += np.sum(dpre_u, axis=0)

        dh_tilde = dh_act * (1.0 - st["u"]) + dpre_u @ p["U_u"].T + dpre_r @ p["U_r"].T + drh * st["r"]
        dh = dh_pass + dh_tilde * st["gk"]

    dW_u += float(l2_weight_decay) * p["W_u"]; dU_u += float(l2_weight_decay) * p["U_u"]
    dW_r += float(l2_weight_decay) * p["W_r"]; dU_r += float(l2_weight_decay) * p["U_r"]
    dW_c += float(l2_weight_decay) * p["W_c"]; dU_c += float(l2_weight_decay) * p["U_c"]

    parts = [
        dW_lin.ravel(), db_lin.ravel(),
        dW_u.ravel(), dU_u.ravel(), db_u.ravel(),
        dW_r.ravel(), dU_r.ravel(), db_r.ravel(),
        dW_c.ravel(), dU_c.ravel(), db_c.ravel(),
        dW_out.ravel(),
    ]
    if scale_tail is not None:
        parts.append(scale_tail)
    return float(data_loss + reg_loss), np.concatenate(parts).astype(np.float64)


def transformer_forward_and_cache(theta, X_seq, M_seq, *, d_model, include_log_scales=True, np):
    """Vectorized forward pass of compact Causal Masked Single-Head Self-Attention Residual Transformer. Pure function."""
    n, L, d_in = X_seq.shape
    p, _ = _unpack_transformer_params(theta, d_in=d_in, d_model=d_model, seq_len=L, include_log_scales=include_log_scales)
    inv_sqrt_d = 1.0 / math.sqrt(float(d_model))

    E = np.tanh(X_seq @ p["W_emb"] + p["b_emb"][None, None, :])  # (N, L, d)
    q = E[:, -1, :] @ p["W_Q"]                                   # (N, d)
    K = E @ p["W_K"]                                             # (N, L, d)
    V = E @ p["W_V"]                                             # (N, L, d)
    logits = np.einsum("nd,nld->nl", q, K) * inv_sqrt_d + p["lag_bias"][None, :]
    valid_m = M_seq > 0.5
    logits_masked = np.where(valid_m, logits, -1e9)
    l_max = np.max(logits_masked, axis=1, keepdims=True)
    exp_l = np.where(valid_m, np.exp(np.clip(logits_masked - l_max, -60.0, 0.0)), 0.0)
    attn = exp_l / np.maximum(np.sum(exp_l, axis=1, keepdims=True), 1e-12)  # (N, L)
    ctx = np.einsum("nl,nld->nd", attn, V)                                   # (N, d)
    z_att = np.tanh(ctx @ p["W_O"] + p["b_O"][None, :])                      # (N, d)
    Y_hat = X_seq[:, -1, :] @ p["W_lin"] + p["b_lin"][None, :] + z_att @ p["W_out"]
    return Y_hat, {"E": E, "q": q, "K": K, "V": V, "attn": attn, "ctx": ctx, "z_att": z_att, "inv_sqrt_d": inv_sqrt_d}, p


def transformer_loss_and_grad(
    theta,
    X_seq,
    M_seq,
    Y_std,
    target_weights,
    *,
    d_model=DEFAULT_HIDDEN_DIM,
    loss_mode="option2a_mle",
    fixed_m_df=5.0,
    l2_weight_decay=1e-1,
    l2_lin_decay=1e-2,
    np=None,
):
    """Exact regularized Option 2A MLE / MSE objective and analytical gradient for `fs_causal_residual_transformer`. Pure function."""
    if np is None:
        np, _, _, _ = _require_scientific_stack()
    use_mle = loss_mode == "option2a_mle"
    n, L, d_in = X_seq.shape
    Y_hat, cache, p = transformer_forward_and_cache(
        theta, X_seq, M_seq, d_model=d_model, include_log_scales=use_mle, np=np
    )
    data_loss, dY, scale_tail = _compute_option2a_loss_and_dY(
        Y_hat,
        Y_std,
        target_weights,
        log_s_m=p.get("log_s_m", 0.0),
        log_s_z=p.get("log_s_z", 0.0),
        fixed_m_df=fixed_m_df,
        loss_mode=loss_mode,
        np=np,
    )
    att_weight_keys = ("W_emb", "W_Q", "W_K", "W_V", "W_O", "W_out")
    reg_loss = 0.5 * float(l2_lin_decay) * float(np.sum(p["W_lin"] ** 2)) + 0.5 * float(l2_weight_decay) * (
        sum(float(np.sum(p[k] ** 2)) for k in att_weight_keys) + float(np.sum(p["lag_bias"] ** 2))
    )

    dW_lin = X_seq[:, -1, :].T @ dY + float(l2_lin_decay) * p["W_lin"]
    db_lin = np.sum(dY, axis=0)
    dW_out = cache["z_att"].T @ dY + float(l2_weight_decay) * p["W_out"]
    dz_att = dY @ p["W_out"].T
    dpre_O = dz_att * (1.0 - cache["z_att"] * cache["z_att"])
    dW_O = cache["ctx"].T @ dpre_O + float(l2_weight_decay) * p["W_O"]
    db_O = np.sum(dpre_O, axis=0)
    dctx = dpre_O @ p["W_O"].T

    dattn = np.einsum("nd,nld->nl", dctx, cache["V"])
    dV = cache["attn"][:, :, None] * dctx[:, None, :]
    dot_da = np.sum(cache["attn"] * dattn, axis=1, keepdims=True)
    dlogits = cache["attn"] * (dattn - dot_da)
    dlag_bias = np.sum(dlogits, axis=0) + float(l2_weight_decay) * p["lag_bias"]

    scale = cache["inv_sqrt_d"]
    dq = np.einsum("nl,nld->nd", dlogits, cache["K"]) * scale
    dK = (dlogits[:, :, None] * cache["q"][:, None, :]) * scale

    E = cache["E"]
    dW_Q = E[:, -1, :].T @ dq + float(l2_weight_decay) * p["W_Q"]
    dW_K = np.einsum("nla,nlb->ab", E, dK) + float(l2_weight_decay) * p["W_K"]
    dW_V = np.einsum("nla,nlb->ab", E, dV) + float(l2_weight_decay) * p["W_V"]
    dE = dK @ p["W_K"].T + dV @ p["W_V"].T
    dE[:, -1, :] += dq @ p["W_Q"].T

    dpre_E = dE * (1.0 - E * E)
    dW_emb = np.einsum("nla,nlb->ab", X_seq, dpre_E) + float(l2_weight_decay) * p["W_emb"]
    db_emb = np.sum(dpre_E, axis=(0, 1))

    parts = [
        dW_lin.ravel(), db_lin.ravel(),
        dW_emb.ravel(), db_emb.ravel(),
        dW_Q.ravel(), dW_K.ravel(), dW_V.ravel(),
        dlag_bias.ravel(),
        dW_O.ravel(), db_O.ravel(),
        dW_out.ravel(),
    ]
    if scale_tail is not None:
        parts.append(scale_tail)
    return float(data_loss + reg_loss), np.concatenate(parts).astype(np.float64)


def fit_sequence_residual_model(
    seq_tr,
    m_tr,
    w_tr,
    *,
    topology="fs_causal_residual_gru",
    ne_skip_tr=None,
    loss_mode="option2a_mle",
    fixed_m_df=5.0,
    hidden_dim=DEFAULT_HIDDEN_DIM,
    l2_weight_decay=1e-1,
    l2_lin_decay=1e-2,
    ne_skip_ridge=10.0,
    maxiter=150,
    seed=20261219,
    np=None,
    sp_opt=None,
):
    """Fits `fs_causal_residual_gru` or `fs_causal_residual_transformer` + locked NL-H2 linear-skip via deterministic L-BFGS-B on exact Option 2A MLE NLL. Pure function."""
    if np is None or sp_opt is None:
        np, _, sp_opt, _ = _require_scientific_stack()
    if topology not in ("fs_causal_residual_gru", "fs_causal_residual_transformer"):
        raise ValueError(f"Unsupported sequence topology {topology!r}")
    use_mle = loss_mode == "option2a_mle"

    X_seq = seq_tr["X_seq"]
    M_seq = seq_tr["M_seq"]
    G_seq = seq_tr["G_seq"]
    n, L, d_in = X_seq.shape
    m_a = np.asarray(m_tr, dtype=np.float64).ravel()
    w_a = np.asarray(w_tr, dtype=np.float64).ravel()
    pos_mask = np.isfinite(w_a) & (w_a > 0.0)
    if int(np.sum(pos_mask)) < 5:
        raise ValueError("Insufficient w > 0 rows to fit Hurdle-LogNormal z = ln(w) head")
    z_a = np.where(pos_mask, np.log(np.where(pos_mask, w_a, 1.0)), 0.0)

    mu_m = float(np.mean(m_a))
    sd_m = max(float(np.std(m_a)), 1e-6)
    mu_z = float(np.mean(z_a[pos_mask]))
    sd_z = max(float(np.std(z_a[pos_mask])), 1e-6)

    Y_std = np.column_stack([(m_a - mu_m) / sd_m, np.where(pos_mask, (z_a - mu_z) / sd_z, 0.0)])
    target_weights = np.column_stack([
        np.full(n, 1.0 / max(n, 1), dtype=np.float64),
        np.where(pos_mask, 1.0 / max(int(np.sum(pos_mask)), 1), 0.0),
    ])

    rng = np.random.default_rng(int(seed))
    H = int(hidden_dim)
    s_in = math.sqrt(1.0 / max(d_in, 1)) * 0.25
    s_h = math.sqrt(1.0 / max(H, 1)) * 0.25
    if topology == "fs_causal_residual_gru":
        init_parts = [
            np.zeros(d_in * 2, dtype=np.float64),
            np.zeros(2, dtype=np.float64),
            rng.normal(0.0, s_in, size=d_in * H), rng.normal(0.0, s_h, size=H * H), np.full(H, -1.0, dtype=np.float64),
            rng.normal(0.0, s_in, size=d_in * H), rng.normal(0.0, s_h, size=H * H), np.zeros(H, dtype=np.float64),
            rng.normal(0.0, s_in, size=d_in * H), rng.normal(0.0, s_h, size=H * H), np.zeros(H, dtype=np.float64),
            rng.normal(0.0, 0.05, size=H * 2),
        ]
    else:
        init_parts = [
            np.zeros(d_in * 2, dtype=np.float64),
            np.zeros(2, dtype=np.float64),
            rng.normal(0.0, s_in, size=d_in * H), np.zeros(H, dtype=np.float64),
            rng.normal(0.0, s_h, size=H * H), rng.normal(0.0, s_h, size=H * H), rng.normal(0.0, s_h, size=H * H),
            np.linspace(-0.2, 0.2, L, dtype=np.float64),
            rng.normal(0.0, s_h, size=H * H), np.zeros(H, dtype=np.float64),
            rng.normal(0.0, 0.05, size=H * 2),
        ]
    theta_nn0 = np.concatenate(init_parts).astype(np.float64)
    n_nn_params = int(theta_nn0.size)
    if use_mle:
        theta0 = np.concatenate([theta_nn0, np.zeros(2, dtype=np.float64)])
        bounds = [(None, None)] * n_nn_params + [(-5.0, 5.0), (-5.0, 5.0)]
    else:
        theta0 = theta_nn0
        bounds = None

    def _obj(th):
        if topology == "fs_causal_residual_gru":
            return gru_loss_and_grad(
                th, X_seq, M_seq, G_seq, Y_std, target_weights,
                hidden_dim=H, loss_mode=loss_mode, fixed_m_df=fixed_m_df,
                l2_weight_decay=l2_weight_decay, l2_lin_decay=l2_lin_decay, np=np,
            )
        return transformer_loss_and_grad(
            th, X_seq, M_seq, Y_std, target_weights,
            d_model=H, loss_mode=loss_mode, fixed_m_df=fixed_m_df,
            l2_weight_decay=l2_weight_decay, l2_lin_decay=l2_lin_decay, np=np,
        )

    opt_res = sp_opt.minimize(_obj, theta0, method="L-BFGS-B", jac=True, bounds=bounds, options={"maxiter": int(maxiter), "ftol": 1e-9})
    theta_hat = np.asarray(opt_res.x, dtype=np.float64)

    if topology == "fs_causal_residual_gru":
        Y_std_tr, _, p_hat = gru_forward_and_cache(theta_hat, X_seq, M_seq, G_seq, hidden_dim=H, include_log_scales=use_mle, np=np)
    else:
        Y_std_tr, _, p_hat = transformer_forward_and_cache(theta_hat, X_seq, M_seq, d_model=H, include_log_scales=use_mle, np=np)

    pred_m_tr = mu_m + sd_m * Y_std_tr[:, 0]
    pred_z_tr = mu_z + sd_z * Y_std_tr[:, 1]

    # Locked NL-H2 additive linear-skip for US-only negative earnings_yield branch `ne`
    beta_ne_m = 0.0
    beta_ne_z = 0.0
    if ne_skip_tr is not None:
        ne_a = np.where(np.isfinite(ne_skip_tr), np.asarray(ne_skip_tr, dtype=np.float64).ravel(), 0.0)
        dm = float(np.sum(ne_a * ne_a)) + float(ne_skip_ridge)
        if dm > 1e-12:
            beta_ne_m = float(np.sum(ne_a * (m_a - pred_m_tr)) / dm)
        ne_p = ne_a[pos_mask]
        dz = float(np.sum(ne_p * ne_p)) + float(ne_skip_ridge)
        if dz > 1e-12:
            beta_ne_z = float(np.sum(ne_p * (z_a[pos_mask] - pred_z_tr[pos_mask])) / dz)

    return {
        "topology": str(topology),
        "theta": theta_hat,
        "d_in": int(d_in),
        "seq_len": int(L),
        "hidden_dim": H,
        "loss_mode": str(loss_mode),
        "fixed_m_df": float(fixed_m_df),
        "l2_weight_decay": float(l2_weight_decay),
        "mu_m": mu_m,
        "sd_m": sd_m,
        "mu_z": mu_z,
        "sd_z": sd_z,
        "beta_ne_m": beta_ne_m,
        "beta_ne_z": beta_ne_z,
        "mle_sigma_m": float(sd_m * math.exp(p_hat["log_s_m"])) if use_mle else None,
        "mle_sigma_z": float(sd_z * math.exp(p_hat["log_s_z"])) if use_mle else None,
        "n_params": int(theta_hat.size),
        "optimizer_success": bool(opt_res.success),
        "optimizer_nit": int(opt_res.nit),
    }


def predict_sequence_residual_model(model, seq_bundle, *, ne_skip=None, pred_z_clip=(-20.0, 20.0), np=None):
    """Generates `(pred_m, pred_z = pred_ln_w)` predictions from a fitted Causal Residual GRU or Transformer. Pure function."""
    if np is None:
        np, _, _, _ = _require_scientific_stack()
    use_mle = model.get("loss_mode") == "option2a_mle"
    if model["topology"] == "fs_causal_residual_gru":
        Y_std, cache, p = gru_forward_and_cache(
            model["theta"], seq_bundle["X_seq"], seq_bundle["M_seq"], seq_bundle["G_seq"],
            hidden_dim=model["hidden_dim"], include_log_scales=use_mle, np=np,
        )
    else:
        Y_std, cache, p = transformer_forward_and_cache(
            model["theta"], seq_bundle["X_seq"], seq_bundle["M_seq"],
            d_model=model["hidden_dim"], include_log_scales=use_mle, np=np,
        )
    pred_m = model["mu_m"] + model["sd_m"] * Y_std[:, 0]
    pred_z = model["mu_z"] + model["sd_z"] * Y_std[:, 1]
    if ne_skip is not None:
        ne_a = np.where(np.isfinite(ne_skip), np.asarray(ne_skip, dtype=np.float64).ravel(), 0.0)
        pred_m = pred_m + model["beta_ne_m"] * ne_a
        pred_z = pred_z + model["beta_ne_z"] * ne_a
    if pred_z_clip is not None:
        pred_z = np.clip(pred_z, float(pred_z_clip[0]), float(pred_z_clip[1]))
    return {"pred_m": pred_m, "pred_z": pred_z, "cache": cache, "params": p}


def compute_sequence_input_gradient_attribution(model, seq_bundle, *, feature_names=None, np=None):
    """Computes exact analytical input-lag gradients `d(m_hat)/d(X_seq)` and `d(z_hat)/d(X_seq)` per W6 Cell 57 interpretability guidance. Pure function."""
    if np is None:
        np, _, _, _ = _require_scientific_stack()
    pred = predict_sequence_residual_model(model, seq_bundle, pred_z_clip=None, np=np)
    cache = pred["cache"]
    p = pred["params"]
    X_seq = seq_bundle["X_seq"]
    n, L, d_in = X_seq.shape
    grads = {}
    for k_out, out_name, scale_k in ((0, "m_direction", model["sd_m"]), (1, "ln_w_gap", model["sd_z"])):
        dY = np.zeros((n, 2), dtype=np.float64)
        dY[:, k_out] = scale_k
        dX = np.zeros((n, L, d_in), dtype=np.float64)
        dX[:, -1, :] += dY @ p["W_lin"].T
        if model["topology"] == "fs_causal_residual_gru":
            dh = dY @ p["W_out"].T
            for step in range(L - 1, -1, -1):
                st = cache["steps"][step]
                dh_act = dh * st["mk"]
                dh_pass = dh * (1.0 - st["mk"])
                dpre_c = (dh_act * st["u"]) * (1.0 - st["c"] * st["c"])
                dpre_u = (dh_act * (st["c"] - st["h_tilde"])) * st["u"] * (1.0 - st["u"])
                drh = dpre_c @ p["U_c"].T
                dpre_r = (drh * st["h_tilde"]) * st["r"] * (1.0 - st["r"])
                dX[:, step, :] += dpre_u @ p["W_u"].T + dpre_r @ p["W_r"].T + dpre_c @ p["W_c"].T
                dh_tilde = dh_act * (1.0 - st["u"]) + dpre_u @ p["U_u"].T + dpre_r @ p["U_r"].T + drh * st["r"]
                dh = dh_pass + dh_tilde * st["gk"]
        else:
            dz_att = dY @ p["W_out"].T
            dpre_O = dz_att * (1.0 - cache["z_att"] * cache["z_att"])
            dctx = dpre_O @ p["W_O"].T
            dattn = np.einsum("nd,nld->nl", dctx, cache["V"])
            dV = cache["attn"][:, :, None] * dctx[:, None, :]
            dlogits = cache["attn"] * (dattn - np.sum(cache["attn"] * dattn, axis=1, keepdims=True))
            dq = np.einsum("nl,nld->nd", dlogits, cache["K"]) * cache["inv_sqrt_d"]
            dK = (dlogits[:, :, None] * cache["q"][:, None, :]) * cache["inv_sqrt_d"]
            dE = dK @ p["W_K"].T + dV @ p["W_V"].T
            dE[:, -1, :] += dq @ p["W_Q"].T
            dpre_E = dE * (1.0 - cache["E"] * cache["E"])
            dX += dpre_E @ p["W_emb"].T
        grads[out_name] = dX

    names = list(feature_names) if feature_names is not None else [f"f{j}" for j in range(d_in)]
    feat_summary = []
    for j, name in enumerate(names):
        gm = grads["m_direction"][:, :, j]
        gz = grads["ln_w_gap"][:, :, j]
        feat_summary.append({
            "feature": name,
            "mean_abs_grad_m_current_step": float(np.mean(np.abs(gm[:, -1]))),
            "mean_abs_grad_m_past_lags": float(np.mean(np.abs(gm[:, :-1]))) if L > 1 else 0.0,
            "mean_abs_grad_ln_w_current_step": float(np.mean(np.abs(gz[:, -1]))),
            "mean_abs_grad_ln_w_past_lags": float(np.mean(np.abs(gz[:, :-1]))) if L > 1 else 0.0,
        })
    feat_summary.sort(
        key=lambda r: -(
            r["mean_abs_grad_m_current_step"]
            + r["mean_abs_grad_m_past_lags"]
            + r["mean_abs_grad_ln_w_current_step"]
            + r["mean_abs_grad_ln_w_past_lags"]
        )
    )
    return {"grad_m_seq": grads["m_direction"], "grad_ln_w_seq": grads["ln_w_gap"], "feature_summary": feat_summary}


def _fit_predict_ridge_core(X_tr, m_tr, w_tr, X_te, *, ne_skip_tr=None, ne_skip_te=None, l2_lambda=10.0, ne_skip_ridge=10.0, np=None):
    """Closed-form regularized ridge on `(m, z = ln w)` plus locked NL-H2 additive linear-skip. Pure function."""
    if np is None:
        np, _, _, _ = _require_scientific_stack()
    X_a = np.asarray(X_tr, dtype=np.float64)
    X_e = np.asarray(X_te, dtype=np.float64)
    m_a = np.asarray(m_tr, dtype=np.float64).ravel()
    w_a = np.asarray(w_tr, dtype=np.float64).ravel()
    p = X_a.shape[1]
    pos_m = np.isfinite(w_a) & (w_a > 0.0)
    z_a = np.where(pos_m, np.log(np.where(pos_m, w_a, 1.0)), 0.0)

    def _solve(Xm, yv):
        mu_x = np.mean(Xm, axis=0)
        mu_y = float(np.mean(yv))
        if p == 0:
            return mu_y, np.zeros(0, dtype=np.float64), mu_x
        Xc = Xm - mu_x[None, :]
        beta = np.linalg.solve(Xc.T @ Xc + float(l2_lambda) * np.eye(p, dtype=np.float64), Xc.T @ (yv - mu_y))
        return mu_y, beta, mu_x

    mu_m, bm, mux_m = _solve(X_a, m_a)
    mu_z, bz, mux_z = _solve(X_a[pos_m], z_a[pos_m])
    pm_tr = mu_m + (X_a - mux_m[None, :]) @ bm
    pz_tr = mu_z + (X_a - mux_z[None, :]) @ bz
    pm_te = mu_m + (X_e - mux_m[None, :]) @ bm
    pz_te = mu_z + (X_e - mux_z[None, :]) @ bz

    if ne_skip_tr is not None:
        ne_tr = np.where(np.isfinite(ne_skip_tr), np.asarray(ne_skip_tr, dtype=np.float64).ravel(), 0.0)
        ne_te = np.where(np.isfinite(ne_skip_te), np.asarray(ne_skip_te, dtype=np.float64).ravel(), 0.0) if ne_skip_te is not None else np.zeros(X_e.shape[0], dtype=np.float64)
        dm = float(np.sum(ne_tr * ne_tr)) + float(ne_skip_ridge)
        bnm = float(np.sum(ne_tr * (m_a - pm_tr)) / dm) if dm > 1e-12 else 0.0
        ne_p = ne_tr[pos_m]
        dz = float(np.sum(ne_p * ne_p)) + float(ne_skip_ridge)
        bnz = float(np.sum(ne_p * (z_a[pos_m] - pz_tr[pos_m])) / dz) if dz > 1e-12 else 0.0
        pm_tr = pm_tr + bnm * ne_tr; pz_tr = pz_tr + bnz * ne_tr
        pm_te = pm_te + bnm * ne_te; pz_te = pz_te + bnz * ne_te

    return {
        "pred_m_tr": pm_tr,
        "pred_z_tr": np.clip(pz_tr, -20.0, 20.0),
        "pred_m_te": pm_te,
        "pred_z_te": np.clip(pz_te, -20.0, 20.0),
        "n_params": int(2 * p + 2),
    }


def prepare_locked_pool_matrices(
    pool_columns,
    tr_rows,
    te_rows,
    *,
    win_prep,
    global_series_by_col,
    cutoff_month="2018-12",
    exclude_min_int=None,
    exclude_max_int=None,
    exclude_month_ints=None,
    pooled_cross_market=True,
    allow_suite10c_annual_imf=False,
    enforce_no_prior_prices=False,
    enforce_no_price_containing=False,
    max_miss_is_tw_abs_r=0.30,
    np=None,
    sp_stats=None,
):
    """Applies ALL locked Stage 5 preprocessing strictly fold-internally (H1 W5_2004 z-score, H2 NL-H2 linear-skip, H3 robust_softsign + Option M-A, anti-jurisdiction missing-flag filter) grouped by candidate feature name for clean fold-internal feature selection. Pure function."""
    if np is None or sp_stats is None:
        np, sp_stats, _, _ = _require_scientific_stack()
    cols = validate_ai_candidate_pool(
        pool_columns,
        pooled_cross_market=pooled_cross_market,
        allow_suite10c_annual_imf=allow_suite10c_annual_imf,
        enforce_no_prior_prices=enforce_no_prior_prices,
        enforce_no_price_containing=enforce_no_price_containing,
    )
    n_tr, n_te = len(tr_rows), len(te_rows)
    all_rows = list(tr_rows) + list(te_rows)
    tr_idxs = np.arange(0, n_tr, dtype=np.int64)
    te_idxs = np.arange(n_tr, n_tr + n_te, dtype=np.int64)
    is_tw_all = np.array([1.0 if str(r.get("jurisdiction_exchange") or "") == "TW" else 0.0 for r in all_rows], dtype=np.float64)
    is_tw_tr = is_tw_all[:n_tr]
    macro_set = set(MACRO_PANEL_COLUMNS) - NON_FEATURE_ALIGNED_COLS
    cutoff_int = _month_to_int(cutoff_month)
    ex_set = set(exclude_month_ints) if exclude_month_ints is not None else None

    def _safe_miss(obs_tr_bool):
        mr = float(1.0 - np.mean(obs_tr_bool))
        if mr <= 0.0 or mr >= 1.0:
            return False
        if not pooled_cross_market or float(np.std(is_tw_tr)) < 1e-12:
            return True
        mf = (~obs_tr_bool).astype(np.float64)
        if float(np.std(mf)) < 1e-12:
            return False
        return abs(float(np.corrcoef(mf, is_tw_tr)[0, 1])) < float(max_miss_is_tw_abs_r)

    blocks = {}
    for col in cols:
        raw_tr = np.array([v if (v := _parse_float_opt(r.get(col))) is not None else math.nan for r in tr_rows], dtype=np.float64)
        raw_te = np.array([v if (v := _parse_float_opt(r.get(col))) is not None else math.nan for r in te_rows], dtype=np.float64)
        if col == "earnings_yield":
            ey_all = np.concatenate([raw_tr, raw_te])
            h2 = _build_h2_with_extended_h3("piecewise_centered", "robust_softsign", tr_idxs, te_idxs, ey_all, is_tw_all, all_rows, np, sp_stats)
            if h2.get("status") == "insufficient_negative_ey":
                h2 = _build_h2_with_extended_h3("symmetric_censored", "robust_softsign", tr_idxs, te_idxs, ey_all, is_tw_all, all_rows, np, sp_stats)
            if h2.get("status") != "ok":
                continue
            ep_tr = h2["X_tr"][:, 0].astype(np.float64)
            ep_te = h2["X_te"][:, 0].astype(np.float64)
            obs_ep_tr = np.isfinite(raw_tr) & (raw_tr > 0.0)
            obs_ep_te = np.isfinite(raw_te) & (raw_te > 0.0)
            if int(np.sum(obs_ep_tr)) >= 2:
                mu = float(np.mean(ep_tr[obs_ep_tr]))
                sd = max(float(np.std(ep_tr[obs_ep_tr])), 1e-12)
                ep_tr_s = np.where(obs_ep_tr, (ep_tr - mu) / sd, 0.0)
                ep_te_s = np.where(obs_ep_te, (ep_te - mu) / sd, 0.0)
            else:
                ep_tr_s = np.zeros(n_tr, dtype=np.float64)
                ep_te_s = np.zeros(n_te, dtype=np.float64)
            X_tr_b = np.column_stack([ep_tr_s, h2["X_tr"][:, 1].astype(np.float64)])
            X_te_b = np.column_stack([ep_te_s, h2["X_te"][:, 1].astype(np.float64)])
            ne_tr = h2["X_tr"][:, 2].astype(np.float64) if h2["X_tr"].shape[1] >= 3 else np.zeros(n_tr, dtype=np.float64)
            ne_te = h2["X_te"][:, 2].astype(np.float64) if h2["X_te"].shape[1] >= 3 else np.zeros(n_te, dtype=np.float64)
            blocks[col] = {
                "X_tr": X_tr_b,
                "X_te": X_te_b,
                "subnames": ("earnings_yield__h2_ep", "earnings_yield__h2_np"),
                "ne_skip_tr": ne_tr,
                "ne_skip_te": ne_te,
            }
            continue

        if col in LOG10_POSITIVE_SCALE_COLS:
            obs_tr = np.isfinite(raw_tr) & (raw_tr > 0.0)
            obs_te = np.isfinite(raw_te) & (raw_te > 0.0)
            tr_s = np.zeros(n_tr, dtype=np.float64)
            te_s = np.zeros(n_te, dtype=np.float64)
            if int(np.sum(obs_tr)) >= 2:
                lv = np.log10(raw_tr[obs_tr])
                mu, sd = float(np.mean(lv)), max(float(np.std(lv)), 1e-12)
                tr_s[obs_tr] = (lv - mu) / sd
                if np.any(obs_te):
                    te_s[obs_te] = (np.log10(raw_te[obs_te]) - mu) / sd
        elif col in macro_set:
            if col in GLOBAL_MACRO_COLS:
                z_tr, z_te = _compute_global_w5_z_pair(
                    global_series_by_col.get(col, []), raw_tr, raw_te,
                    cutoff_int=cutoff_int, exclude_min_int=exclude_min_int,
                    exclude_max_int=exclude_max_int, exclude_set=ex_set, np=np,
                )
                if z_tr is None or z_te is None:
                    continue
            else:
                w5_by_eco = win_prep.get("fixed_by_rule", {}).get(LOCKED_WINDOW, {})
                z_tr = np.full(n_tr, np.nan, dtype=np.float64)
                z_te = np.full(n_te, np.nan, dtype=np.float64)
                for i, r in enumerate(tr_rows):
                    if math.isfinite(raw_tr[i]):
                        eco = str(r.get("home_economy_iso2") or r.get("jurisdiction_exchange") or "").strip()
                        sp = w5_by_eco.get(eco, {}).get(col)
                        if sp is not None:
                            z_tr[i] = (raw_tr[i] - float(sp[0])) / (float(sp[1]) if float(sp[1]) > 1e-12 else 1.0)
                for i, r in enumerate(te_rows):
                    if math.isfinite(raw_te[i]):
                        eco = str(r.get("home_economy_iso2") or r.get("jurisdiction_exchange") or "").strip()
                        sp = w5_by_eco.get(eco, {}).get(col)
                        if sp is not None:
                            z_te[i] = (raw_te[i] - float(sp[0])) / (float(sp[1]) if float(sp[1]) > 1e-12 else 1.0)
            obs_tr, obs_te = np.isfinite(z_tr), np.isfinite(z_te)
            if int(np.sum(obs_tr)) < 5:
                continue
            tr_s = np.zeros(n_tr, dtype=np.float64)
            te_s = np.zeros(n_te, dtype=np.float64)
            if col in OPTION_MA_LOCKED_MACRO_SMOOTH_COLS:
                tr_fr = [tr_rows[i] for i in range(n_tr) if obs_tr[i]]
                te_fr = [te_rows[i] for i in range(n_te) if obs_te[i]]
                res = apply_extended_hazard3_transform(
                    "robust_softsign", z_tr[obs_tr], z_te[obs_te] if np.any(obs_te) else z_tr[obs_tr][:1],
                    tr_fr, te_fr if te_fr else tr_fr[:1], np, sp_stats,
                )
                if res.get("status") != "ok":
                    continue
                tr_s[obs_tr] = np.asarray(res["X_tr"], dtype=np.float64).ravel()
                if np.any(obs_te):
                    te_s[obs_te] = np.asarray(res["X_te"], dtype=np.float64).ravel()
            else:
                tr_s[obs_tr] = z_tr[obs_tr]
                te_s[obs_te] = z_te[obs_te]
        else:
            obs_tr, obs_te = np.isfinite(raw_tr), np.isfinite(raw_te)
            if int(np.sum(obs_tr)) < 5:
                continue
            tr_fr = [tr_rows[i] for i in range(n_tr) if obs_tr[i]]
            te_fr = [te_rows[i] for i in range(n_te) if obs_te[i]]
            res = apply_extended_hazard3_transform(
                "robust_softsign", raw_tr[obs_tr], raw_te[obs_te] if np.any(obs_te) else raw_tr[obs_tr][:1],
                tr_fr, te_fr if te_fr else tr_fr[:1], np, sp_stats,
            )
            if res.get("status") != "ok":
                continue
            tr_s = np.zeros(n_tr, dtype=np.float64)
            te_s = np.zeros(n_te, dtype=np.float64)
            tr_s[obs_tr] = np.asarray(res["X_tr"], dtype=np.float64).ravel()
            if np.any(obs_te):
                te_s[obs_te] = np.asarray(res["X_te"], dtype=np.float64).ravel()

        if _safe_miss(obs_tr):
            blocks[col] = {
                "X_tr": np.column_stack([tr_s, (~obs_tr).astype(np.float64)]),
                "X_te": np.column_stack([te_s, (~obs_te).astype(np.float64)]),
                "subnames": (col, f"miss_{col}"),
                "ne_skip_tr": None,
                "ne_skip_te": None,
            }
        else:
            blocks[col] = {
                "X_tr": tr_s.reshape(-1, 1),
                "X_te": te_s.reshape(-1, 1),
                "subnames": (col,),
                "ne_skip_tr": None,
                "ne_skip_te": None,
            }
    return blocks


def _build_inner_cv_splits(tr_rows, w_tr, cv_kind, *, min_train_rows=12, np=None):
    """Deterministic 3-fold (or 2-fold fallback) inner splits inside `tr_rows` (`cs`: entity-disjoint; `tb`: horizon-purged time blocks). Pure function."""
    if np is None:
        np, _, _, _ = _require_scientific_stack()
    w_a = np.asarray(w_tr, dtype=np.float64).ravel()
    splits = []
    if cv_kind == "cs":
        uniq_eids = sorted({str(r["entity_id"]) for r in tr_rows})
        if len(uniq_eids) >= 6:
            fmap = {eid: idx % 3 for idx, eid in enumerate(uniq_eids)}
            rf = np.array([fmap[str(r["entity_id"])] for r in tr_rows], dtype=np.int64)
            for k in range(3):
                te_m = rf == k
                tr_m = ~te_m
                if int(np.sum(tr_m)) >= min_train_rows and int(np.sum(te_m)) >= 3 and int(np.sum(w_a[tr_m] > 0.0)) >= 5:
                    splits.append((np.flatnonzero(tr_m), np.flatnonzero(te_m)))
        return splits
    m_key = "buy_month" if "buy_month" in tr_rows[0] and tr_rows[0].get("buy_month") else "month"
    s_key = "sell_month" if "sell_month" in tr_rows[0] and tr_rows[0].get("sell_month") else "month"
    b_ints = np.array([_month_to_int(str(r[m_key])) for r in tr_rows], dtype=np.int64)
    s_ints = np.array([_month_to_int(str(r[s_key])) for r in tr_rows], dtype=np.int64)
    uniq_s = sorted(set(int(s) for s in s_ints))
    for nb in (3, 2):
        if len(uniq_s) < nb * 2:
            continue
        cand = []
        nu = len(uniq_s)
        for b in range(nb):
            lo, hi = (b * nu) // nb, ((b + 1) * nu) // nb
            blk = set(uniq_s[lo:hi])
            te_m = np.array([int(s) in blk for s in s_ints], dtype=bool)
            if not np.any(te_m):
                continue
            te_bmin, te_smax = int(np.min(b_ints[te_m])), int(np.max(s_ints[te_m]))
            tr_m = (s_ints < te_bmin) | (b_ints > te_smax)
            if int(np.sum(tr_m)) >= min_train_rows and int(np.sum(te_m)) >= 3 and int(np.sum(w_a[tr_m] > 0.0)) >= 5:
                cand.append((np.flatnonzero(tr_m), np.flatnonzero(te_m)))
        if len(cand) >= 2:
            return cand
    return splits


def _inner_option2a_score(r_m_cal, r_z_cal_pos, pos_cal, w_tr, pm_va, pz_va, m_va, w_va, *, S_d4c_cal, S_d4c_va, fixed_m_df, use_het=True, np, sp_stats):
    """Evaluates mean Option 2A log10 density on an inner validation fold (using D4c het when available). Pure function."""
    if use_het and S_d4c_cal is not None and S_d4c_va is not None:
        sc = score_option2a_predictions_both_scales(
            r_m_cal, r_z_cal_pos, S_d4c_cal, pos_cal, w_tr, pm_va, pz_va, S_d4c_va, m_va, w_va,
            fixed_m_df=fixed_m_df, np=np, sp_stats=sp_stats,
        )
        arr = sc["het_joint_log10"]
    else:
        n_c, n_v = int(r_m_cal.shape[0]), int(m_va.shape[0])
        sc = score_option2a_predictions_both_scales(
            r_m_cal, r_z_cal_pos, np.zeros((n_c, 1)), pos_cal, w_tr, pm_va, pz_va, np.zeros((n_v, 1)), m_va, w_va,
            fixed_m_df=fixed_m_df, np=np, sp_stats=sp_stats,
        )
        arr = sc["homo_joint_log10"]
    return float(np.mean(arr)) if arr.size else -1e9


def select_causal_features_inside_fold(
    pool_blocks,
    tr_rows,
    m_tr,
    w_tr,
    is_tw_tr,
    inner_splits,
    *,
    S_d4c_tr,
    fixed_m_df,
    pooled_cross_market=True,
    max_selected_features=DEFAULT_MAX_SELECTED_FEATURES,
    max_single_col_is_tw_auc=DEFAULT_MAX_SINGLE_COL_IS_TW_AUC,
    min_step_gain=DEFAULT_MIN_STEP_GAIN,
    ridge_lambda=100.0,
    seed=20261219,
):
    """Two-stage strictly fold-internal feature selection: (A) Suite 10C anti-jurisdiction HGB `is_TW` AUC purity filter; (B) forward-stepwise + drop-one inner-CV Option 2A likelihood selection. Pure function."""
    sk = _require_nonlinear_stack()
    np = sk["np"]
    _, sp_stats, _, _ = _require_scientific_stack()

    m_a = np.asarray(m_tr, dtype=np.float64).ravel()
    w_a = np.asarray(w_tr, dtype=np.float64).ravel()
    pos_tr = np.isfinite(w_a) & (w_a > 0.0)
    z_a = np.where(pos_tr, np.log(np.where(pos_tr, w_a, 1.0)), 0.0)
    y_tw = np.asarray(is_tw_tr, dtype=np.int64).ravel()

    # Stage A: Anti-jurisdiction Suite 10C purity check inside training fold (entity-disjoint inner CS splits)
    eligible = []
    rejected_leaky = []
    cs_inner = _build_inner_cv_splits(tr_rows, w_a, "cs", min_train_rows=10, np=np) if (pooled_cross_market and np.unique(y_tw).size >= 2) else []
    for col in sorted(pool_blocks):
        if cs_inner:
            X_col = pool_blocks[col]["X_tr"]
            oof_p = np.full(y_tw.size, np.nan, dtype=np.float64)
            for itr, iva in cs_inner:
                if np.unique(y_tw[itr]).size < 2:
                    continue
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    clf = sk["HistGradientBoostingClassifier"](max_depth=3, max_iter=40, min_samples_leaf=15, random_state=int(seed))
                    clf.fit(X_col[itr], y_tw[itr])
                    oof_p[iva] = clf.predict_proba(X_col[iva])[:, 1]
            fin = np.isfinite(oof_p)
            auc_val = float(_compute_binary_roc_auc_and_bss(y_tw[fin], oof_p[fin], sk=sk)["roc_auc"]) if np.any(fin) else 0.5
            if auc_val > float(max_single_col_is_tw_auc):
                rejected_leaky.append({"column": col, "inner_hgb_is_tw_auc": auc_val})
                continue
        eligible.append(col)

    if not eligible:
        eligible = sorted(pool_blocks)[:1]

    def _eval_subset(sel_cols):
        if not inner_splits:
            return -1e9
        if sel_cols:
            X_mat = np.concatenate([pool_blocks[c]["X_tr"] for c in sel_cols], axis=1)
        else:
            X_mat = np.zeros((m_a.size, 0), dtype=np.float64)
        ne_vec = None
        for c in sel_cols:
            if pool_blocks[c]["ne_skip_tr"] is not None:
                ne_vec = pool_blocks[c]["ne_skip_tr"]
                break
        scores = []
        for itr, iva in inner_splits:
            fit_r = _fit_predict_ridge_core(
                X_mat[itr], m_a[itr], w_a[itr], X_mat[iva],
                ne_skip_tr=ne_vec[itr] if ne_vec is not None else None,
                ne_skip_te=ne_vec[iva] if ne_vec is not None else None,
                l2_lambda=float(ridge_lambda), np=np,
            )
            p_itr = pos_tr[itr]
            scores.append(
                _inner_option2a_score(
                    m_a[itr] - fit_r["pred_m_tr"], z_a[itr][p_itr] - fit_r["pred_z_tr"][p_itr],
                    p_itr, w_a[itr], fit_r["pred_m_te"], fit_r["pred_z_te"], m_a[iva], w_a[iva],
                    S_d4c_cal=S_d4c_tr[itr] if S_d4c_tr is not None else None,
                    S_d4c_va=S_d4c_tr[iva] if S_d4c_tr is not None else None,
                    fixed_m_df=fixed_m_df, use_het=True, np=np, sp_stats=sp_stats,
                )
            )
        return float(np.mean(scores))

    # Stage B: Greedy forward addition + drop-one parsimony pruning
    selected = []
    cur_score = _eval_subset([])
    remaining = list(eligible)
    while remaining and len(selected) < int(max_selected_features):
        best_c = None
        best_sc = cur_score
        for c in remaining:
            sc = _eval_subset(selected + [c])
            if sc > best_sc + (float(min_step_gain) if selected else -1e9):
                best_sc = sc
                best_c = c
        if best_c is None:
            break
        selected.append(best_c)
        remaining.remove(best_c)
        cur_score = best_sc

    # Drop-one pruning check
    pruned = True
    while pruned and len(selected) > 1:
        pruned = False
        for c in list(selected):
            trial = [x for x in selected if x != c]
            sc_trial = _eval_subset(trial)
            if sc_trial >= cur_score - 1e-6:
                selected = trial
                cur_score = sc_trial
                pruned = True
                break

    if not selected:
        selected = [eligible[0]]

    X_tr_sel = np.concatenate([pool_blocks[c]["X_tr"] for c in selected], axis=1)
    X_te_sel = np.concatenate([pool_blocks[c]["X_te"] for c in selected], axis=1)
    subnames = tuple(sn for c in selected for sn in pool_blocks[c]["subnames"])
    ne_tr = None
    ne_te = None
    for c in selected:
        if pool_blocks[c]["ne_skip_tr"] is not None:
            ne_tr = pool_blocks[c]["ne_skip_tr"]
            ne_te = pool_blocks[c]["ne_skip_te"]
            break

    return {
        "selected_features": tuple(selected),
        "subnames": subnames,
        "rejected_leaky_features": rejected_leaky,
        "inner_selected_score": float(cur_score),
        "X_tr": X_tr_sel,
        "X_te": X_te_sel,
        "ne_skip_tr": ne_tr,
        "ne_skip_te": ne_te,
    }


def audit_is_tw_leakage_oof(X_input, pred_pair, is_tw, cs_folds, *, seed=20261219):
    """Runs mandatory Suite 10C out-of-fold `is_TW` ROC-AUC & BSS audit (`LogReg` + `HGB`) on selected inputs and model outputs. Pure function."""
    sk = _require_nonlinear_stack()
    np = sk["np"]
    y_tw = np.asarray(is_tw, dtype=np.int64).ravel()
    n = y_tw.size
    out = {}
    for label, mat in (("selected_inputs", X_input), ("model_predictions_m_z", pred_pair)):
        X_a = np.asarray(mat, dtype=np.float64)
        if X_a.ndim == 1:
            X_a = X_a[:, None]
        oof_lr = np.full(n, np.nan, dtype=np.float64)
        oof_hgb = np.full(n, np.nan, dtype=np.float64)
        for tr_i, te_i in cs_folds:
            if np.unique(y_tw[tr_i]).size < 2:
                continue
            Xtr, Xte = X_a[tr_i], X_a[te_i]
            mu = np.mean(Xtr, axis=0)
            sd = np.where(np.std(Xtr, axis=0) < 1e-12, 1.0, np.std(Xtr, axis=0))
            Ztr, Zte = (Xtr - mu[None, :]) / sd[None, :], (Xte - mu[None, :]) / sd[None, :]
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                lr = sk["LogisticRegression"](C=1.0, max_iter=300, random_state=int(seed))
                lr.fit(Ztr, y_tw[tr_i])
                oof_lr[te_i] = lr.predict_proba(Zte)[:, 1]
                hgb = sk["HistGradientBoostingClassifier"](max_depth=4, max_iter=80, min_samples_leaf=20, random_state=int(seed))
                hgb.fit(Ztr, y_tw[tr_i])
                oof_hgb[te_i] = hgb.predict_proba(Zte)[:, 1]
        fl, fh = np.isfinite(oof_lr), np.isfinite(oof_hgb)
        out[label] = {
            "logreg": _compute_binary_roc_auc_and_bss(y_tw[fl], oof_lr[fl], sk=sk) if np.any(fl) else None,
            "hgb": _compute_binary_roc_auc_and_bss(y_tw[fh], oof_hgb[fh], sk=sk) if np.any(fh) else None,
        }
    return out


def fit_predict_sequence_fold_with_inner_cv(sel, m_tr, w_tr, inner_splits, S_d4c_tr, *, topology, cv_kind, fixed_m_df, tr_eids, tr_months, seq_tr, seq_te, ewma_tr, ewma_te, seq_len=DEFAULT_SEQ_LEN, gap_decay=DEFAULT_GAP_DECAY, hidden_dim=DEFAULT_HIDDEN_DIM, ridge_l2_grid=DEFAULT_RIDGE_L2_GRID, seq_l2_grid=DEFAULT_SEQ_L2_GRID, inner_maxiter=60, outer_maxiter=150, inner_seed=20261219, outer_seed=20261219, compute_attribution=True, np=None, sp_stats=None, sp_opt=None):
    """The ONE per-fold fitting procedure of this workspace, called by the cross-validation driver `evaluate_ai_sequence_ladder_on_view` for every outer fold and by `fit_frozen_sequence_model(hparam_selection="inner_cv")` for all training rows as one fold. Chooses the L2 penalty by inner cross-validation over `inner_splits` (picking metric: mean Option 2A D4c-het log10 density on the inner validation rows; a later grid value replaces the best only when strictly better; the ridge-family topologies walk `ridge_l2_grid`, the sequence topologies walk `seq_l2_grid`, `fs_hgb` has no grid), refits once on all rows of the fold with the winning value at `outer_maxiter`, predicts the fold's test rows, and returns the inner out-of-fold calibration residuals of the winning configuration (falling back to in-sample residuals of the refit when fewer than 5 rows with w > 0 have an inner out-of-fold prediction). `cv_kind` is the kind of the inner splits: with `"tb"` the inner validation sequences of the sequence topologies may look back at inner-training rows of earlier months, with `"cs"` they may not. `sel` is the dictionary returned by `select_causal_features_inside_fold` (or an equal-shaped one); `tr_eids` and `tr_months` are the company identifiers and buy-month integers of the fold's training rows; `seq_tr`, `seq_te` are their causal sequences and `ewma_tr`, `ewma_te` the causal EWMA features. Seeds: inner fit k uses `inner_seed + k`, the refit uses `outer_seed` (the driver passes `seed` and `seed + 19 * outer fold index`). Pure function."""
    if np is None or sp_stats is None or sp_opt is None:
        np, sp_stats, sp_opt, _ = _require_scientific_stack()
    topo = topology
    n_tr = int(len(m_tr))
    n_te = int(sel["X_te"].shape[0])
    pos_tr = np.isfinite(w_tr) & (w_tr > 0.0)
    z_tr = np.where(pos_tr, np.log(np.where(pos_tr, w_tr, 1.0)), 0.0)
    ne_tr, ne_te = sel["ne_skip_tr"], sel["ne_skip_te"]
    mod_out = None
    best_sc = None

    if topo in ("fs_linear_ridge", "fs_causal_ewma_ridge", "fs_spline_ridge"):
        if topo == "fs_spline_ridge":
            sk_nl = _require_nonlinear_stack()
            X_tr_use, X_te_use = _build_spline_feature_pair(sel["X_tr"], sel["X_te"], None, None, "sc", sk=sk_nl)
        else:
            X_tr_use = sel["X_tr"] if topo == "fs_linear_ridge" else ewma_tr
            X_te_use = sel["X_te"] if topo == "fs_linear_ridge" else ewma_te
        best_l2 = float(ridge_l2_grid[0])
        best_sc = -1e18
        best_oof_m = np.full(n_tr, np.nan, dtype=np.float64)
        best_oof_z = np.full(n_tr, np.nan, dtype=np.float64)
        for l2 in ridge_l2_grid:
            om = np.full(n_tr, np.nan, dtype=np.float64)
            oz = np.full(n_tr, np.nan, dtype=np.float64)
            sc_l = []
            for itr, iva in inner_splits:
                r_in = _fit_predict_ridge_core(
                    X_tr_use[itr], m_tr[itr], w_tr[itr], X_tr_use[iva],
                    ne_skip_tr=ne_tr[itr] if ne_tr is not None else None,
                    ne_skip_te=ne_tr[iva] if ne_tr is not None else None,
                    l2_lambda=float(l2), np=np,
                )
                om[iva], oz[iva] = r_in["pred_m_te"], r_in["pred_z_te"]
                p_itr = pos_tr[itr]
                sc_l.append(
                    _inner_option2a_score(
                        m_tr[itr] - r_in["pred_m_tr"], z_tr[itr][p_itr] - r_in["pred_z_tr"][p_itr],
                        p_itr, w_tr[itr], r_in["pred_m_te"], r_in["pred_z_te"], m_tr[iva], w_tr[iva],
                        S_d4c_cal=S_d4c_tr[itr], S_d4c_va=S_d4c_tr[iva],
                        fixed_m_df=fixed_m_df, use_het=True, np=np, sp_stats=sp_stats,
                    )
                )
            msc = float(np.mean(sc_l)) if sc_l else -1e9
            if msc > best_sc:
                best_sc, best_l2, best_oof_m, best_oof_z = msc, float(l2), om, oz
        r_out = _fit_predict_ridge_core(
            X_tr_use, m_tr, w_tr, X_te_use, ne_skip_tr=ne_tr, ne_skip_te=ne_te, l2_lambda=best_l2, np=np
        )
        pm_te, pz_te = r_out["pred_m_te"], r_out["pred_z_te"]
        pm_tr_in, pz_tr_in = r_out["pred_m_tr"], r_out["pred_z_tr"]
        n_params = r_out["n_params"]
        attr_fold = None
    elif topo == "fs_hgb":
        sk_nl = _require_nonlinear_stack()
        ch_folds = [{"i_tr": itr, "i_va": iva} for itr, iva in inner_splits]
        hgb_res = _fit_nl_sym_predictions_and_oof(
            "hgb", sel["X_tr"], sel["X_te"], m_tr, w_tr, chosen_folds=ch_folds, sk=sk_nl
        )
        if hgb_res.get("status") != "ok":
            pm_te = np.full(n_te, float(np.mean(m_tr)), dtype=np.float64)
            pz_te = np.full(n_te, float(np.mean(z_tr[pos_tr])), dtype=np.float64)
            pm_tr_in = np.full(n_tr, float(np.mean(m_tr)), dtype=np.float64)
            pz_tr_in = np.full(n_tr, float(np.mean(z_tr[pos_tr])), dtype=np.float64)
            best_oof_m = np.full(n_tr, np.nan, dtype=np.float64)
            best_oof_z = np.full(n_tr, np.nan, dtype=np.float64)
        else:
            pm_tr_in = np.asarray(hgb_res["pred_m_cal_base"], dtype=np.float64).copy()
            pz_tr_in = np.asarray(hgb_res["pred_z_cal_base"], dtype=np.float64).copy()
            pm_te = np.asarray(hgb_res["pred_m_te_base"], dtype=np.float64).copy()
            pz_te = np.asarray(hgb_res["pred_z_te_base"], dtype=np.float64).copy()
            if ne_tr is not None:
                ne_a = np.where(np.isfinite(ne_tr), np.asarray(ne_tr, dtype=np.float64).ravel(), 0.0)
                ne_e = np.where(np.isfinite(ne_te), np.asarray(ne_te, dtype=np.float64).ravel(), 0.0) if ne_te is not None else np.zeros(n_te, dtype=np.float64)
                cm_b = np.asarray(hgb_res["cal_m_mask"], dtype=bool) & np.isfinite(pm_tr_in)
                cz_b = np.asarray(hgb_res["cal_z_mask"], dtype=bool) & pos_tr & np.isfinite(pz_tr_in)
                dm = float(np.sum(ne_a[cm_b] * ne_a[cm_b])) + 10.0
                bnm = float(np.sum(ne_a[cm_b] * (m_tr[cm_b] - pm_tr_in[cm_b])) / dm) if dm > 1e-12 else 0.0
                dz = float(np.sum(ne_a[cz_b] * ne_a[cz_b])) + 10.0
                bnz = float(np.sum(ne_a[cz_b] * (z_tr[cz_b] - pz_tr_in[cz_b])) / dz) if dz > 1e-12 else 0.0
                pm_tr_in = pm_tr_in + bnm * ne_a
                pz_tr_in = pz_tr_in + bnz * ne_a
                pm_te = pm_te + bnm * ne_e
                pz_te = pz_te + bnz * ne_e
            pz_te = np.clip(pz_te, -20.0, 20.0)
            pz_tr_in = np.clip(pz_tr_in, -20.0, 20.0)
            if hgb_res.get("used_oof"):
                best_oof_m = np.where(np.asarray(hgb_res["cal_m_mask"], dtype=bool), pm_tr_in, np.nan)
                best_oof_z = np.where(
                    (~pos_tr) | np.asarray(hgb_res["cal_z_mask"], dtype=bool), pz_tr_in, np.nan
                )
            else:
                best_oof_m = np.full(n_tr, np.nan, dtype=np.float64)
                best_oof_z = np.full(n_tr, np.nan, dtype=np.float64)
        best_l2 = 0.0
        n_params = int(sel["X_tr"].shape[1])
        attr_fold = None
    else:
        best_l2 = float(seq_l2_grid[0])
        best_sc = -1e18
        best_oof_m = np.full(n_tr, np.nan, dtype=np.float64)
        best_oof_z = np.full(n_tr, np.nan, dtype=np.float64)
        for l2 in seq_l2_grid:
            om = np.full(n_tr, np.nan, dtype=np.float64)
            oz = np.full(n_tr, np.nan, dtype=np.float64)
            sc_l = []
            for fk, (itr, iva) in enumerate(inner_splits):
                s_itr = build_causal_company_sequences(
                    sel["X_tr"][itr], [tr_eids[int(j)] for j in itr], [tr_months[int(j)] for j in itr],
                    seq_len=seq_len, gap_decay=gap_decay, np=np,
                )
                s_iva = build_causal_company_sequences(
                    sel["X_tr"][iva], [tr_eids[int(j)] for j in iva], [tr_months[int(j)] for j in iva],
                    seq_len=seq_len, gap_decay=gap_decay,
                    history_X=sel["X_tr"][itr] if cv_kind == "tb" else None,
                    history_entity_ids=[tr_eids[int(j)] for j in itr] if cv_kind == "tb" else None,
                    history_month_ints=[tr_months[int(j)] for j in itr] if cv_kind == "tb" else None,
                    history_max_allowed_month_int=(min(tr_months[int(j)] for j in iva) - 1) if cv_kind == "tb" else None,
                    np=np,
                )
                mod_in = fit_sequence_residual_model(
                    s_itr, m_tr[itr], w_tr[itr], topology=topo,
                    ne_skip_tr=ne_tr[itr] if ne_tr is not None else None,
                    loss_mode="option2a_mle", fixed_m_df=fixed_m_df,
                    hidden_dim=hidden_dim, l2_weight_decay=float(l2),
                    maxiter=inner_maxiter, seed=int(inner_seed) + fk, np=np, sp_opt=sp_opt,
                )
                p_in_tr = predict_sequence_residual_model(mod_in, s_itr, ne_skip=ne_tr[itr] if ne_tr is not None else None, np=np)
                p_in_va = predict_sequence_residual_model(mod_in, s_iva, ne_skip=ne_tr[iva] if ne_tr is not None else None, np=np)
                om[iva], oz[iva] = p_in_va["pred_m"], p_in_va["pred_z"]
                p_itr = pos_tr[itr]
                sc_l.append(
                    _inner_option2a_score(
                        m_tr[itr] - p_in_tr["pred_m"], z_tr[itr][p_itr] - p_in_tr["pred_z"][p_itr],
                        p_itr, w_tr[itr], p_in_va["pred_m"], p_in_va["pred_z"], m_tr[iva], w_tr[iva],
                        S_d4c_cal=S_d4c_tr[itr], S_d4c_va=S_d4c_tr[iva],
                        fixed_m_df=fixed_m_df, use_het=True, np=np, sp_stats=sp_stats,
                    )
                )
            msc = float(np.mean(sc_l)) if sc_l else -1e9
            if msc > best_sc:
                best_sc, best_l2, best_oof_m, best_oof_z = msc, float(l2), om, oz
        mod_out = fit_sequence_residual_model(
            seq_tr, m_tr, w_tr, topology=topo, ne_skip_tr=ne_tr,
            loss_mode="option2a_mle", fixed_m_df=fixed_m_df,
            hidden_dim=hidden_dim, l2_weight_decay=best_l2,
            maxiter=outer_maxiter, seed=int(outer_seed), np=np, sp_opt=sp_opt,
        )
        p_tr_o = predict_sequence_residual_model(mod_out, seq_tr, ne_skip=ne_tr, np=np)
        p_te_o = predict_sequence_residual_model(mod_out, seq_te, ne_skip=ne_te, np=np)
        pm_tr_in, pz_tr_in = p_tr_o["pred_m"], p_tr_o["pred_z"]
        pm_te, pz_te = p_te_o["pred_m"], p_te_o["pred_z"]
        n_params = mod_out["n_params"]
        attr_fold = compute_sequence_input_gradient_attribution(mod_out, seq_te, feature_names=sel["subnames"], np=np)["feature_summary"] if compute_attribution else None

    cal_m = np.isfinite(best_oof_m) & np.isfinite(best_oof_z)
    if int(np.sum(cal_m & pos_tr)) >= 5:
        cal_idx = np.flatnonzero(cal_m)
        r_m_cal = m_tr[cal_idx] - best_oof_m[cal_idx]
        pos_cal = pos_tr[cal_idx]
        r_z_cal_pos = z_tr[cal_idx][pos_cal] - best_oof_z[cal_idx][pos_cal]
        used_oof_cal = True
    else:
        cal_idx = np.arange(n_tr, dtype=np.int64)
        r_m_cal = m_tr - pm_tr_in
        pos_cal = pos_tr
        r_z_cal_pos = z_tr[pos_tr] - pz_tr_in[pos_tr]
        used_oof_cal = False

    return {
        "model": mod_out, "pred_m_te": pm_te, "pred_z_te": pz_te,
        "cal_idx": cal_idx, "r_m_cal": r_m_cal, "r_z_cal_pos": r_z_cal_pos, "pos_cal_mask": pos_cal, "used_oof_cal": used_oof_cal,
        "best_l2": best_l2, "best_hparams": {"l2_weight_decay": float(best_l2)},
        "inner_cv_best_score": float(best_sc) if (best_sc is not None and len(inner_splits) > 0 and best_sc > -1e8) else None,
        "n_inner_splits": int(len(inner_splits)), "attr": attr_fold, "n_params": n_params,
    }


def evaluate_ai_sequence_ladder_on_view(
    rows,
    entity_master_rows,
    feasible_pool_overrides,
    macro_series_by_eco,
    global_series_by_col,
    pool_columns=DEFAULT_ALL_CAUSAL_SHARED_POOL,
    *,
    tier="tier2",
    horizon_months=1,
    cutoff_month="2018-12",
    market_subset="ALL",
    topologies=DEFAULT_ALL_TOPOLOGIES,
    seq_len=DEFAULT_SEQ_LEN,
    gap_decay=DEFAULT_GAP_DECAY,
    hidden_dim=DEFAULT_HIDDEN_DIM,
    max_selected_features=DEFAULT_MAX_SELECTED_FEATURES,
    max_single_col_is_tw_auc=DEFAULT_MAX_SINGLE_COL_IS_TW_AUC,
    min_step_gain=DEFAULT_MIN_STEP_GAIN,
    ridge_l2_grid=DEFAULT_RIDGE_L2_GRID,
    seq_l2_grid=DEFAULT_SEQ_L2_GRID,
    inner_maxiter=60,
    outer_maxiter=150,
    pooled_cross_market=None,
    enforce_no_prior_prices=False,
    enforce_no_price_containing=False,
    seed=20261219,
):
    """Evaluates the fold-internal feature-selection + sequence architecture ladder (`fs_linear_ridge`, `fs_causal_ewma_ridge`, `fs_causal_residual_gru`, `fs_causal_residual_transformer`) strictly on dual frozen `CS` and purged `TB` CV under locked `D4c het` primary scoring and `G1-19` lexicographic `(model_complexity -> feature_count)` winner selection. Pure function."""
    np, sp_stats, sp_opt, _ = _require_scientific_stack()
    if (tier == "tier1" and int(horizon_months) != 0) or (tier == "tier2" and int(horizon_months) != 1):
        raise ValueError(f"Scope restricted to Tier 1 (h=0) and Tier 2 (h=1); got tier={tier!r}, h={horizon_months}")

    mkt = str(market_subset or "ALL").strip().upper()
    pooled_eff = (mkt == "ALL") if pooled_cross_market is None else bool(pooled_cross_market)
    if mkt != "ALL":
        rows = [r for r in rows if str(r.get("jurisdiction_exchange") or "").strip().upper() == mkt]

    cols = validate_ai_candidate_pool(
        pool_columns,
        pooled_cross_market=pooled_eff,
        allow_suite10c_annual_imf=False,
        enforce_no_prior_prices=enforce_no_prior_prices,
        enforce_no_price_containing=enforce_no_price_containing,
    )
    macro_set = set(MACRO_PANEL_COLUMNS) - NON_FEATURE_ALIGNED_COLS
    within_macro_cols = tuple(c for c in cols if c in macro_set and c not in GLOBAL_MACRO_COLS)

    ctx = _precompute_view_cv_context(
        rows, entity_master_rows, feasible_pool_overrides, macro_series_by_eco,
        tier=tier, horizon_months=int(horizon_months), macro_cols=(), raw_cols=cols, np=np,
    )
    if ctx.get("status") != "ok":
        return {"status": ctx.get("status", "insufficient_rows"), "n_rows": len(rows)}

    dp = ctx["dp"]
    m_arr, w_arr, is_tw_arr = ctx["m_arr"], ctx["w_arr"], ctx["is_tw_arr"]
    parsed = ctx["parsed_cols"]
    m_key = "month" if tier == "tier1" else "buy_month"
    s_key = "month" if tier == "tier1" else "sell_month"
    buy_ints = np.array([_month_to_int(str(r[m_key])) for r in rows], dtype=np.int64)
    sell_ints = np.array([_month_to_int(str(r[s_key])) for r in rows], dtype=np.int64)
    eids_all = [str(r["entity_id"]) for r in rows]
    win_prep_full = _prepare_fixed_and_causal_window_stats(macro_series_by_eco, within_macro_cols, cutoff_month=cutoff_month)

    # Precompute fold-internal locked preprocessing, 2-stage feature selection, and strictly causal per-company sequences ONCE per outer fold
    fold_bundles = {}
    for sp_name in ("cs", "tb"):
        sp_prep = ctx["splits"][sp_name]
        if sp_prep.get("status") != "ok":
            fold_bundles[sp_name] = None
            continue
        fb_list = []
        for f_i, f_prep in enumerate(sp_prep["folds"]):
            tr_i, te_i = f_prep["tr_idxs"], f_prep["te_idxs"]
            tr_r = [rows[int(k)] for k in tr_i]
            te_r = [rows[int(k)] for k in te_i]
            if sp_name == "tb":
                if tier == "tier1":
                    ex_months = {int(sell_ints[int(k)]) for k in te_i}
                    ex_lo, ex_hi = None, None
                else:
                    ex_months = None
                    ex_lo, ex_hi = int(np.min(buy_ints[te_i])), int(np.max(sell_ints[te_i]))
                wp = _prepare_fixed_and_causal_window_stats(
                    macro_series_by_eco, within_macro_cols, cutoff_month=cutoff_month,
                    exclude_min_int=ex_lo, exclude_max_int=ex_hi, exclude_month_ints=ex_months,
                )
            else:
                ex_months, ex_lo, ex_hi = None, None, None
                wp = win_prep_full

            S_d4c_tr, S_d4c_te = _build_scale_cov_matrices(parsed, tr_i, te_i, tr_r, te_r, np, sp_stats)
            pool_blocks = prepare_locked_pool_matrices(
                cols, tr_r, te_r, win_prep=wp, global_series_by_col=global_series_by_col,
                cutoff_month=cutoff_month, exclude_min_int=ex_lo, exclude_max_int=ex_hi,
                exclude_month_ints=ex_months, pooled_cross_market=pooled_eff,
                allow_suite10c_annual_imf=False, enforce_no_prior_prices=enforce_no_prior_prices,
                enforce_no_price_containing=enforce_no_price_containing, np=np, sp_stats=sp_stats,
            )
            inner_splits = _build_inner_cv_splits(tr_r, w_arr[tr_i], sp_name, min_train_rows=12, np=np)
            sel = select_causal_features_inside_fold(
                pool_blocks, tr_r, m_arr[tr_i], w_arr[tr_i], is_tw_arr[tr_i], inner_splits,
                S_d4c_tr=S_d4c_tr, fixed_m_df=f_prep["fold_df"],
                pooled_cross_market=pooled_eff, max_selected_features=max_selected_features,
                max_single_col_is_tw_auc=max_single_col_is_tw_auc, min_step_gain=min_step_gain,
                seed=int(seed) + f_i * 13,
            )

            # Build strictly causal sequences for training fold (never seeing te_i) and test fold
            tr_eids = [eids_all[int(k)] for k in tr_i]
            te_eids = [eids_all[int(k)] for k in te_i]
            tr_months = [int(buy_ints[int(k)]) for k in tr_i]
            te_months = [int(buy_ints[int(k)]) for k in te_i]
            seq_tr = build_causal_company_sequences(
                sel["X_tr"], tr_eids, tr_months, seq_len=seq_len, gap_decay=gap_decay, np=np
            )
            if sp_name == "tb":
                # Test time-block rows may strictly look back at earlier training rows (< te_min_buy) but never future months
                seq_te = build_causal_company_sequences(
                    sel["X_te"], te_eids, te_months, seq_len=seq_len, gap_decay=gap_decay,
                    history_X=sel["X_tr"], history_entity_ids=tr_eids, history_month_ints=tr_months,
                    history_max_allowed_month_int=int(np.min(te_months)) - 1, np=np,
                )
            else:
                seq_te = build_causal_company_sequences(
                    sel["X_te"], te_eids, te_months, seq_len=seq_len, gap_decay=gap_decay, np=np
                )

            fb_list.append({
                "f_prep": f_prep,
                "tr_rows": tr_r,
                "tr_eids": tr_eids,
                "tr_months": tr_months,
                "S_d4c_tr": S_d4c_tr,
                "S_d4c_te": S_d4c_te,
                "sel": sel,
                "inner_splits": inner_splits,
                "seq_tr": seq_tr,
                "seq_te": seq_te,
                "ewma_tr": compute_causal_ewma_features(seq_tr, np=np),
                "ewma_te": compute_causal_ewma_features(seq_te, np=np),
            })
        fold_bundles[sp_name] = fb_list

    scale_heads = (PRIMARY_SCALE_HEAD, "homo_no_lag")
    eval_topos = tuple(dict.fromkeys(("fs_linear_ridge",) + tuple(topologies)))
    results_by_topo = {}

    for topo in eval_topos:
        topo_splits = {}
        for sp_name in ("cs", "tb"):
            sp_prep = ctx["splits"][sp_name]
            fb_list = fold_bundles.get(sp_name)
            if sp_prep.get("status") != "ok" or not fb_list:
                topo_splits[sp_name] = {"status": sp_prep.get("status", "unavailable")}
                continue
            n_cos = sp_prep["n_companies"]
            cos_sorted = sorted(sp_prep["base_company_means"])
            co_is_tw_map = {}
            for _r in rows:
                _cid = str(_r["entity_id"])
                if _cid not in co_is_tw_map:
                    co_is_tw_map[_cid] = 1.0 if str(_r.get("jurisdiction_exchange") or "").strip().upper() == "TW" else 0.0
            cnt, wn = sp_prep["sp_co_counts"], sp_prep["sp_w_norm"]

            head_acc = {
                sh: {"j_sum": np.zeros(n_cos), "m_sum": np.zeros(n_cos), "w_sum": np.zeros(n_cos), "f_scores": [], "pit_m": [], "pit_w": [], "tw_all": [], "tw_pos": [], "w_se_sum": np.zeros(n_cos)}
                for sh in scale_heads
            }
            m_ae_sum = np.zeros(n_cos); m_se_sum = np.zeros(n_cos); w_ae_sum = np.zeros(n_cos)
            fold_meta = []
            fold_attrs = []
            oof_m_full = np.full(len(rows), np.nan, dtype=np.float64)
            oof_z_full = np.full(len(rows), np.nan, dtype=np.float64)
            selected_counts = []

            for f_i, fb in enumerate(fb_list):
                f_prep = fb["f_prep"]
                tr_i, te_i = f_prep["tr_idxs"], f_prep["te_idxs"]
                m_tr, w_tr = m_arr[tr_i], w_arr[tr_i]
                sel = fb["sel"]
                inner_splits = fb["inner_splits"]
                selected_counts.append(len(sel["selected_features"]))

                fold_fit = fit_predict_sequence_fold_with_inner_cv(
                    sel, m_tr, w_tr, inner_splits, fb["S_d4c_tr"], topology=topo, cv_kind=sp_name, fixed_m_df=f_prep["fold_df"],
                    tr_eids=fb["tr_eids"], tr_months=fb["tr_months"], seq_tr=fb["seq_tr"], seq_te=fb["seq_te"], ewma_tr=fb["ewma_tr"], ewma_te=fb["ewma_te"],
                    seq_len=seq_len, gap_decay=gap_decay, hidden_dim=hidden_dim, ridge_l2_grid=ridge_l2_grid, seq_l2_grid=seq_l2_grid,
                    inner_maxiter=inner_maxiter, outer_maxiter=outer_maxiter, inner_seed=int(seed), outer_seed=int(seed) + f_i * 19,
                    np=np, sp_stats=sp_stats, sp_opt=sp_opt,
                )
                pm_te, pz_te = fold_fit["pred_m_te"], fold_fit["pred_z_te"]
                cal_idx, r_m_cal, pos_cal, r_z_cal_pos, used_oof_cal = fold_fit["cal_idx"], fold_fit["r_m_cal"], fold_fit["pos_cal_mask"], fold_fit["r_z_cal_pos"], fold_fit["used_oof_cal"]
                best_l2, n_params, attr_fold = fold_fit["best_l2"], fold_fit["n_params"], fold_fit["attr"]

                scored = score_option2a_predictions_both_scales(
                    r_m_cal, r_z_cal_pos, fb["S_d4c_tr"][cal_idx], pos_cal, w_tr,
                    pm_te, pz_te, fb["S_d4c_te"], m_arr[te_i], w_arr[te_i],
                    fixed_m_df=f_prep["fold_df"], np=np, sp_stats=sp_stats,
                )
                s_idx = f_prep["sp_te_co_idx"]
                fc, fw, f_idx_te = f_prep["f_co_counts"], f_prep["f_w_norm"], f_prep["f_te_co_idx"]
                pos_te_m = scored["pos_te_mask"]
                dm = 100.0 * (m_arr[te_i] - pm_te)
                dw = 100.0 * np.abs(w_arr[te_i] - scored["pred_w_med"])
                m_ae_sum += np.bincount(s_idx, weights=np.abs(dm), minlength=n_cos)
                m_se_sum += np.bincount(s_idx, weights=dm * dm, minlength=n_cos)
                w_ae_sum += np.bincount(s_idx, weights=dw, minlength=n_cos)

                for sh, pfx in ((PRIMARY_SCALE_HEAD, "het"), ("homo_no_lag", "homo")):
                    ha = head_acc[sh]
                    jl = scored[f"{pfx}_joint_log10"]
                    ha["j_sum"] += np.bincount(s_idx, weights=jl, minlength=n_cos)
                    ha["m_sum"] += np.bincount(s_idx, weights=scored[f"{pfx}_m_log10"], minlength=n_cos)
                    ha["w_sum"] += np.bincount(s_idx, weights=scored[f"{pfx}_w_log10"], minlength=n_cos)
                    ha["w_se_sum"] += np.bincount(s_idx, weights=(100.0 * (w_arr[te_i] - scored[f"pred_w_mean_{pfx}"])) ** 2, minlength=n_cos)
                    ha["f_scores"].append(float(np.sum(fw * (np.bincount(f_idx_te, weights=jl, minlength=len(fc)) / fc))))
                    ha["pit_m"].append(scored[f"pit_m_{pfx}"])
                    ha["tw_all"].append(is_tw_arr[te_i])
                    if np.any(pos_te_m):
                        ha["pit_w"].append(scored[f"pit_w_{pfx}"])
                        ha["tw_pos"].append(is_tw_arr[te_i][pos_te_m])

                fold_meta.append({
                    "fold_id": f_prep["fold_id"],
                    "l2_weight_decay": best_l2,
                    "selected_features": list(sel["selected_features"]),
                    "rejected_leaky_features": sel["rejected_leaky_features"],
                    "used_oof_cal": used_oof_cal,
                    "n_params": int(n_params),
                })
                if attr_fold is not None:
                    fold_attrs.append(attr_fold)
                oof_m_full[te_i] = pm_te
                oof_z_full[te_i] = pz_te

            scale_summaries = {}
            co_is_tw_vec = np.array([co_is_tw_map.get(cid, 0.0) for cid in cos_sorted], dtype=np.float64)
            tw_w = wn * co_is_tw_vec
            us_w = wn * (1.0 - co_is_tw_vec)
            tw_w_sum = float(np.sum(tw_w))
            us_w_sum = float(np.sum(us_w))
            base_co_arr = np.array([float(sp_prep["base_company_means"][cid]) for cid in cos_sorted], dtype=np.float64)
            ent_sha = hashlib.sha256(",".join(cos_sorted).encode("utf-8")).hexdigest()
            dp_vec = [float(dp[cid]) for cid in cos_sorted]

            for sh in scale_heads:
                ha = head_acc[sh]
                co_j = ha["j_sum"] / cnt
                co_map = {cid: float(co_j[i]) for i, cid in enumerate(cos_sorted)}
                ipw_score = float(np.sum(wn * co_j))
                vs_null = compute_paired_comparison_with_confidence(
                    co_map, sp_prep["base_company_means"], ha["f_scores"], sp_prep["base_fold_ipw"], dp
                )
                sub_scores = {
                    "tw": float(np.sum(tw_w * co_j) / tw_w_sum) if tw_w_sum > 1e-12 else None,
                    "us": float(np.sum(us_w * co_j) / us_w_sum) if us_w_sum > 1e-12 else None,
                }
                sub_base = {
                    "tw": float(np.sum(tw_w * base_co_arr) / tw_w_sum) if tw_w_sum > 1e-12 else None,
                    "us": float(np.sum(us_w * base_co_arr) / us_w_sum) if us_w_sum > 1e-12 else None,
                }
                sub_delta_vs_null = {
                    "tw": (sub_scores["tw"] - sub_base["tw"]) if (sub_scores["tw"] is not None and sub_base["tw"] is not None) else None,
                    "us": (sub_scores["us"] - sub_base["us"]) if (sub_scores["us"] is not None and sub_base["us"] is not None) else None,
                }
                tw_cat = np.concatenate(ha["tw_all"])
                pw_cat = np.concatenate(ha["pit_w"]) if ha["pit_w"] else None
                pw_tw_cat = np.concatenate(ha["tw_pos"]) if ha["tw_pos"] else None
                cal_d = compute_fast_pit_coverages_50_90_95(np.concatenate(ha["pit_m"]), tw_cat, pw_cat, pw_tw_cat, np)
                scale_summaries[sh] = {
                    "ipw_score": ipw_score,
                    "ipw_m_score": float(np.sum(wn * (ha["m_sum"] / cnt))),
                    "ipw_w_score": float(np.sum(wn * (ha["w_sum"] / cnt))),
                    "null_base_ipw_score": float(sp_prep["base_ipw_score"]),
                    "vs_null_baseline": vs_null,
                    "subgroup_ipw_scores": sub_scores,
                    "subgroup_null_base_ipw_scores": sub_base,
                    "subgroup_delta_vs_null": sub_delta_vs_null,
                    "calibration_pit": cal_d,
                    "w_rmse_pp": math.sqrt(max(0.0, float(np.sum(wn * (ha["w_se_sum"] / cnt))))),
                    "entity_universe_sha256": ent_sha,
                    "company_score_vec": [float(x) for x in co_j],
                    "draw_prob_vec": dp_vec,
                    "fold_ipw_scores": [float(x) for x in ha["f_scores"]],
                    "_paired_company_means": co_map,
                    "_paired_fold_scores": list(ha["f_scores"]),
                }

            het_vs_homo = None
            he_s = scale_summaries.get(PRIMARY_SCALE_HEAD)
            ho_s = scale_summaries.get("homo_no_lag")
            if he_s is not None and ho_s is not None:
                het_vs_homo = compute_paired_comparison_with_confidence(
                    he_s["_paired_company_means"],
                    ho_s["_paired_company_means"],
                    he_s["_paired_fold_scores"],
                    ho_s["_paired_fold_scores"],
                    dp,
                )

            suite10c = None
            if sp_name == "cs" and np.all(np.isfinite(oof_m_full)) and int(np.unique(is_tw_arr).size) >= 2:
                cs_pairs = [(f["tr_idxs"], f["te_idxs"]) for f in sp_prep["folds"]]
                suite10c = audit_is_tw_leakage_oof(
                    np.column_stack([oof_m_full, oof_z_full]),
                    np.column_stack([oof_m_full, oof_z_full]),
                    is_tw_arr.astype(np.int64),
                    cs_pairs,
                    seed=int(seed),
                )["model_predictions_m_z"]

            topo_splits[sp_name] = {
                "status": "ok",
                "n_folds": len(fb_list),
                "n_companies": int(n_cos),
                "mean_selected_feature_count": float(np.mean(selected_counts)) if selected_counts else 0.0,
                "max_selected_feature_count": int(max(selected_counts)) if selected_counts else 0,
                "m_mae_pp": float(np.sum(wn * (m_ae_sum / cnt))),
                "m_rmse_pp": math.sqrt(max(0.0, float(np.sum(wn * (m_se_sum / cnt))))),
                "w_mae_pp": float(np.sum(wn * (w_ae_sum / cnt))),
                "fold_details": fold_meta,
                "scale_heads": scale_summaries,
                "het_minus_homo": het_vs_homo,
                "input_lag_gradient_attribution": fold_attrs[0] if fold_attrs else None,
                "suite10c_prediction_is_tw_audit": suite10c,
            }
        results_by_topo[topo] = topo_splits

    # G1-19 50%-SE tie-band winner per (split, scale_head) ordered lexicographically (model_complexity -> max_selected_feature_count), excluding data collection cost
    g1_19_winners = {}
    for sp_k in ("cs", "tb"):
        g1_19_winners[sp_k] = {}
        for sh in scale_heads:
            recs = []
            for topo in eval_topos:
                sp_d = results_by_topo[topo].get(sp_k, {})
                sh_d = sp_d.get("scale_heads", {}).get(sh) if sp_d.get("status") == "ok" else None
                if sh_d is None or "_paired_company_means" not in sh_d:
                    continue
                c_info = compute_model_grading_cost_rank(topo, max(1, sp_d.get("max_selected_feature_count", 1)))
                recs.append({
                    "model_id": topo,
                    "cost_rank": c_info["cost_rank"],
                    "n_families": c_info["n_families_slot"],
                    "company_means": sh_d["_paired_company_means"],
                    "fold_ipw_scores": sh_d["_paired_fold_scores"],
                })
            if len(recs) >= 2:
                use_tb_floor = bool(sp_k == "tb" and all(len(r["fold_ipw_scores"]) >= 2 for r in recs))
                g1_19_winners[sp_k][sh] = select_winner_cheapest_within_50pct_bound(recs, dp, use_time_block_se_floor=use_tb_floor)
            else:
                g1_19_winners[sp_k][sh] = None

    # Build min(CS, TB) deciding sanity check and strip internal company-ID maps
    ridge_ref = results_by_topo["fs_linear_ridge"]
    final_topos = {}
    for topo in eval_topos:
        sp_map = results_by_topo[topo]
        dec_min = {}
        for sh in scale_heads:
            cs_sh = sp_map.get("cs", {}).get("scale_heads", {}).get(sh) if sp_map.get("cs", {}).get("status") == "ok" else None
            tb_sh = sp_map.get("tb", {}).get("scale_heads", {}).get(sh) if sp_map.get("tb", {}).get("status") == "ok" else None
            if topo != "fs_linear_ridge":
                for sp_k, sh_d in (("cs", cs_sh), ("tb", tb_sh)):
                    ref_sh = ridge_ref.get(sp_k, {}).get("scale_heads", {}).get(sh) if ridge_ref.get(sp_k, {}).get("status") == "ok" else None
                    if sh_d is not None and ref_sh is not None:
                        sh_d["vs_fs_linear_ridge"] = compute_paired_comparison_with_confidence(
                            sh_d["_paired_company_means"], ref_sh["_paired_company_means"],
                            sh_d["_paired_fold_scores"], ref_sh["_paired_fold_scores"], dp,
                        )
            if cs_sh is not None and tb_sh is not None:
                cs_g = float(cs_sh["vs_null_baseline"]["delta_ipw"])
                tb_g = float(tb_sh["vs_null_baseline"]["delta_ipw"])
                dec_min[sh] = {
                    "cs_delta_vs_null": cs_g,
                    "tb_delta_vs_null": tb_g,
                    "min_cs_tb_delta_vs_null": min(cs_g, tb_g),
                    "binding_split_vs_null": "tb" if tb_g <= cs_g else "cs",
                    "cs_ipw_score": float(cs_sh["ipw_score"]),
                    "tb_ipw_score": float(tb_sh["ipw_score"]),
                    "min_cs_tb_ipw_score": min(float(cs_sh["ipw_score"]), float(tb_sh["ipw_score"])),
                    "us_subgroup_cs_ipw_score": cs_sh["subgroup_ipw_scores"]["us"],
                    "us_subgroup_tb_ipw_score": tb_sh["subgroup_ipw_scores"]["us"],
                    "us_subgroup_min_cs_tb_ipw_score": (
                        min(float(cs_sh["subgroup_ipw_scores"]["us"]), float(tb_sh["subgroup_ipw_scores"]["us"]))
                        if (cs_sh["subgroup_ipw_scores"]["us"] is not None and tb_sh["subgroup_ipw_scores"]["us"] is not None)
                        else None
                    ),
                    "us_subgroup_min_cs_tb_delta_vs_null": (
                        min(float(cs_sh["subgroup_delta_vs_null"]["us"]), float(tb_sh["subgroup_delta_vs_null"]["us"]))
                        if (cs_sh["subgroup_delta_vs_null"]["us"] is not None and tb_sh["subgroup_delta_vs_null"]["us"] is not None)
                        else None
                    ),
                }
            else:
                dec_min[sh] = None
        clean_splits = {}
        for sp_k in ("cs", "tb"):
            sp_d = dict(sp_map[sp_k])
            if sp_d.get("status") == "ok":
                sp_d["scale_heads"] = {sh: {k: v for k, v in sh_d.items() if not k.startswith("_")} for sh, sh_d in sp_d["scale_heads"].items()}
            clean_splits[sp_k] = sp_d
        final_topos[topo] = {"splits": clean_splits, "deciding_min_cs_tb": dec_min}

    return {
        "status": "ok",
        "model_id": MODEL_ID,
        "tier": str(tier),
        "horizon_months": int(horizon_months),
        "cutoff_month": str(cutoff_month),
        "market_subset": mkt,
        "n_rows": int(len(rows)),
        "n_companies": int(ctx["n_companies"]),
        "candidate_pool": list(cols),
        "primary_scale_head": PRIMARY_SCALE_HEAD,
        "model_grading_cost_rule": MODEL_GRADING_COST_RULE,
        "collection_cost_excluded_from_model_grading": True,
        "seq_len": int(seq_len),
        "gap_decay": float(gap_decay),
        "hidden_dim": int(hidden_dim),
        "g1_19_winner_by_split_and_scale": g1_19_winners,
        "topologies": final_topos,
    }


def _select_empirical_tabular_nl_winner(quadrant_results, scale_heads=(PRIMARY_SCALE_HEAD, "homo_no_lag")):
    """Empirically compares tabular nonlinear baselines `fs_spline_ridge` vs `fs_hgb` across all evaluated (quadrant, view) pairs using mean min(CS, TB) Delta_vs_null under each scale head. Pure function."""
    winners = {}
    for sh in scale_heads:
        scores = {"fs_spline_ridge": [], "fs_hgb": []}
        for q_key in sorted(quadrant_results):
            for v_key, v_res in sorted(quadrant_results[q_key].items()):
                if not isinstance(v_res, dict) or v_res.get("status") != "ok":
                    continue
                topos = v_res.get("topologies", {})
                for cand in ("fs_spline_ridge", "fs_hgb"):
                    dec = topos.get(cand, {}).get("deciding_min_cs_tb", {}).get(sh)
                    if dec is not None and dec.get("min_cs_tb_delta_vs_null") is not None:
                        scores[cand].append(float(dec["min_cs_tb_delta_vs_null"]))
        means = {k: (sum(vs) / len(vs) if vs else None) for k, vs in scores.items()}
        avail = [(v, -MODEL_COMPLEXITY_RANK[k], k) for k, v in means.items() if v is not None]
        if avail:
            avail.sort(reverse=True)
            winners[sh] = {
                "winner_model_id": avail[0][2],
                "mean_min_cs_tb_delta_vs_null": float(avail[0][0]),
                "candidates_mean_min_cs_tb_delta_vs_null": means,
                "n_views_evaluated": {k: len(vs) for k, vs in scores.items()},
            }
        else:
            winners[sh] = None
    return winners


def evaluate_ai_model_across_authorized_quadrants(
    repo_root,
    *,
    pool_columns=DEFAULT_ALL_CAUSAL_SHARED_POOL,
    views=DEFAULT_VIEWS,
    score_quadrants_arg="authorized",
    market_subset="ALL",
    pooled_cross_market=None,
    enforce_no_prior_prices=False,
    enforce_no_price_containing=False,
    topologies=DEFAULT_ALL_TOPOLOGIES,
    seq_len=DEFAULT_SEQ_LEN,
    gap_decay=DEFAULT_GAP_DECAY,
    hidden_dim=DEFAULT_HIDDEN_DIM,
    max_selected_features=DEFAULT_MAX_SELECTED_FEATURES,
    inner_maxiter=60,
    outer_maxiter=150,
    output_json=None,
    seed=20261219,
):
    """Evaluates the AI feature-selected sequence model across all LEDGER-AUTHORIZED quadrants and cutoffs strictly for Tier 1 (h = 0) and Tier 2 (h = 1), refusing any sealed quadrant or out-of-scope horizon. Pure I/O wrapper."""
    root = find_repo_root(repo_root)
    paths = build_project_paths(root)
    for vk in views:
        if vk not in ALLOWED_VIEWS:
            raise ValueError(f"Refused: active project-wide scope (W6 Cell 37, Entry 305) restricts ai_fs_sequence_model strictly to {sorted(ALLOWED_VIEWS)}, got {vk!r} (h in {{12, 36, 60}} retired project-wide)")

    mkt = str(market_subset or "ALL").strip().upper()
    pooled_eff = (mkt == "ALL") if pooled_cross_market is None else bool(pooled_cross_market)
    cols = validate_ai_candidate_pool(
        pool_columns,
        pooled_cross_market=pooled_eff,
        allow_suite10c_annual_imf=False,
        enforce_no_prior_prices=enforce_no_prior_prices,
        enforce_no_price_containing=enforce_no_price_containing,
    )
    locks_dir = paths["processed_dir"] / "locks"
    aligned_dir = paths["processed_dir"] / "aligned_base"
    ledger = inspect_authorized_open_quadrants(locks_dir / "opening_ledger.tsv")
    selected_q = parse_score_quadrants_arg(score_quadrants_arg, ledger["authorized_open"])
    for q_key in selected_q:
        if q_key in ("Q3_18", "Q3_22"):
            raise LockViolationError(
                f"Refused: post-cutoff quadrant {q_key!r} must be scored strictly with frozen models fitted on pre-cutoff Q1_* per G1-16, never retrained via internal CV inside Q3"
            )

    g_v5 = paths["pipeline_dir"] / "gate1_parameters_v5.json"
    g_path = g_v5 if g_v5.is_file() else (paths["pipeline_dir"] / "gate1_parameters_v4.json")
    g_doc = json.loads(g_path.read_text(encoding="utf-8")) if g_path.is_file() else {}
    s05_ov = g_doc.get("decisions", {}).get("G1-03_frame_definition", {}).get("s05_feasible_pool_override")
    fov = s05_ov if isinstance(s05_ov, dict) else None

    loaded = _load_authorized_open_views_and_suite5(
        entity_master_path=locks_dir / "entity_master_v1.tsv",
        tier1_path=aligned_dir / "aligned_tier1_train.tsv",
        tier2_path=aligned_dir / "aligned_tier2_train.tsv",
        score_quadrants=selected_q,
        authorized_open=ledger["authorized_open"],
    )
    em_rows = loaded["entity_master_rows"]
    macro_path = aligned_dir / "macro_monthly_panel.tsv"
    macro_set = set(MACRO_PANEL_COLUMNS) - NON_FEATURE_ALIGNED_COLS
    within_macro_cols = tuple(c for c in cols if c in macro_set and c not in GLOBAL_MACRO_COLS)
    global_macro_cols = tuple(c for c in cols if c in GLOBAL_MACRO_COLS)

    quadrant_results = {}
    view_meta = {"tier1": ("tier1", 0), "h1": ("tier2", 1)}
    for q_key in selected_q:
        cutoff = QUADRANT_CUTOFF_MONTH[q_key]
        macro_series = load_precutoff_macro_series_by_economy(macro_path, cutoff_month=cutoff, columns=within_macro_cols) if within_macro_cols else {}
        global_series = _load_global_month_series(macro_path, global_macro_cols, cutoff_month=cutoff) if global_macro_cols else {}
        q_views = loaded["stored_views"].get(q_key, {})
        q_out = {}
        for vk in views:
            tier, hm = view_meta[vk]
            q_out[vk] = evaluate_ai_sequence_ladder_on_view(
                q_views.get(vk, []), em_rows, fov, macro_series, global_series, cols,
                tier=tier, horizon_months=hm, cutoff_month=cutoff, market_subset=mkt,
                pooled_cross_market=pooled_eff,
                enforce_no_prior_prices=enforce_no_prior_prices,
                enforce_no_price_containing=enforce_no_price_containing,
                topologies=topologies, seq_len=seq_len, gap_decay=gap_decay, hidden_dim=hidden_dim,
                max_selected_features=max_selected_features,
                inner_maxiter=inner_maxiter, outer_maxiter=outer_maxiter, seed=seed,
            )
        quadrant_results[q_key] = q_out

    report = {
        "schema_version": "ai_fs_sequence_model_v2",
        "model_id": MODEL_ID,
        "market_subset": mkt,
        "pooled_cross_market": bool(pooled_eff),
        "generated_at_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "authorized_open_quadrants": ledger["authorized_open"],
        "closed_open_quadrants": ledger["closed_open"],
        "sealed_locked_test_quadrants": ledger["sealed_locked_test"],
        "selected_quadrants": selected_q,
        "selected_views": list(views),
        "primary_scale_head": PRIMARY_SCALE_HEAD,
        "model_grading_cost_rule": MODEL_GRADING_COST_RULE,
        "collection_cost_excluded_from_model_grading": True,
        "empirical_tabular_nonlinear_winner": _select_empirical_tabular_nl_winner(quadrant_results),
        "locked_test_rows_read": 0,
        "post_2018_value_rows_read": 0 if selected_q == ["Q1_18"] else None,
        "quadrants": quadrant_results,
    }
    assert_no_private_identifiers(report)
    serialized = json.dumps(report, indent=2, sort_keys=True)
    if HOME_LEAK_RE.search(serialized):
        raise RuntimeError("Privacy violation: detected personal /home/ path in AI model report")
    if output_json is not None:
        out_p = Path(output_json)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(serialized + "\n", encoding="utf-8")
    return report


def _ai_track_worker(task):
    """Worker evaluating one AI feature-selection sequence track with single-threaded BLAS pinned cleanly."""
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"
    t_name = task["track_name"]
    res = evaluate_ai_model_across_authorized_quadrants(
        task["repo_root"],
        pool_columns=task["pool_columns"],
        views=task["views"],
        score_quadrants_arg=task["score_quadrants_arg"],
        market_subset=task["market_subset"],
        pooled_cross_market=task["pooled_cross_market"],
        enforce_no_prior_prices=task["enforce_no_prior_prices"],
        enforce_no_price_containing=task["enforce_no_price_containing"],
        topologies=task["topologies"],
        seq_len=task["seq_len"],
        gap_decay=task["gap_decay"],
        hidden_dim=task["hidden_dim"],
        max_selected_features=task["max_selected_features"],
        inner_maxiter=task["inner_maxiter"],
        outer_maxiter=task["outer_maxiter"],
        output_json=None,
        seed=task["seed"],
    )
    return t_name, res


def run_all_tracks_suite(
    repo_root,
    *,
    views=DEFAULT_VIEWS,
    score_quadrants_arg="authorized",
    topologies=DEFAULT_ALL_TOPOLOGIES,
    seq_len=DEFAULT_SEQ_LEN,
    gap_decay=DEFAULT_GAP_DECAY,
    hidden_dim=DEFAULT_HIDDEN_DIM,
    max_selected_features=DEFAULT_MAX_SELECTED_FEATURES,
    inner_maxiter=60,
    outer_maxiter=150,
    max_workers=1,
    output_json=None,
    seed=20261219,
):
    """Runs pooled shared (`all_causal_shared` + `non_price_shared`) AND US-only SEC EDGAR sibling tracks (`us_sec_all_causal` + `us_sec_non_price`) across authorized open `Q1_18` (`tier1` & `h1`). Pure I/O wrapper."""
    root = find_repo_root(repo_root)
    paths = build_project_paths(root)
    out_p = Path(output_json) if output_json is not None else (
        paths["processed_dir"] / "model_preprocessed" / MODEL_ID / "ai_fs_sequence_all_tracks_q1_18.json"
    )
    track_specs = list(TRACK_SPECS)
    tasks = [
        {
            "repo_root": str(root),
            "track_name": t_name,
            "pool_columns": t_cols,
            "views": views,
            "score_quadrants_arg": score_quadrants_arg,
            "market_subset": t_mkt,
            "pooled_cross_market": t_pooled,
            "enforce_no_prior_prices": t_npp,
            "enforce_no_price_containing": t_npc,
            "topologies": topologies,
            "seq_len": seq_len,
            "gap_decay": gap_decay,
            "hidden_dim": hidden_dim,
            "max_selected_features": max_selected_features,
            "inner_maxiter": inner_maxiter,
            "outer_maxiter": outer_maxiter,
            "seed": seed,
        }
        for t_name, t_cols, t_mkt, t_pooled, t_npp, t_npc in track_specs
    ]
    n_workers = max(1, min(4, int(max_workers)))
    tracks_out = {}
    if n_workers <= 1 or len(tasks) <= 1:
        for t in tasks:
            tn, tr = _ai_track_worker(t)
            tracks_out[tn] = tr
    else:
        with concurrent.futures.ProcessPoolExecutor(max_workers=n_workers) as pool:
            for tn, tr in pool.map(_ai_track_worker, tasks):
                tracks_out[tn] = tr

    suite = {
        "schema_version": "ai_fs_sequence_all_tracks_suite_v1",
        "model_id": MODEL_ID,
        "generated_at_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "primary_scale_head": PRIMARY_SCALE_HEAD,
        "model_grading_cost_rule": MODEL_GRADING_COST_RULE,
        "collection_cost_excluded_from_model_grading": True,
        "selected_views": list(views),
        "locked_test_rows_read": 0,
        "post_2018_value_rows_read": 0 if all(t.get("post_2018_value_rows_read") == 0 for t in tracks_out.values()) else None,
        "tracks": tracks_out,
    }
    assert_no_private_identifiers(suite)
    serialized = json.dumps(suite, indent=2, sort_keys=True)
    if HOME_LEAK_RE.search(serialized):
        raise RuntimeError("Privacy violation: detected personal /home/ path in AI all-tracks report")
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(serialized + "\n", encoding="utf-8")
    return suite


def build_training_scale_covariates_as_cv_driver(train_rows, *, np=None, sp_stats=None):
    """Returns the D4c scale covariates `[softsign(lag1_w_gap), miss_lw, log10(mcap), miss_mc]` of `train_rows` by the SAME helper and the same parsing that the cross-validation driver uses for the training rows of one outer fold (`_build_scale_cov_matrices` on `lag1_w_gap` and `real_2025_usd_mcap_fx`), or None when that helper returns None (fewer than 10 rows with a finite `lag1_w_gap` or with a positive market capitalisation). Pure function."""
    if np is None or sp_stats is None:
        np, sp_stats, _, _ = _require_scientific_stack()
    n = len(train_rows)
    parsed = {}
    for col in ("lag1_w_gap", "real_2025_usd_mcap_fx"):
        arr = np.empty(n, dtype=np.float64)
        for i, r in enumerate(train_rows):
            v = _parse_float_opt(r.get(col))
            arr[i] = float(v) if v is not None else math.nan
        parsed[col] = arr
    S_tr, _ = _build_scale_cov_matrices(parsed, np.arange(n, dtype=np.int64), np.arange(0, min(n, 1), dtype=np.int64), train_rows, train_rows[:1], np, sp_stats)
    return S_tr


def _refuse_training_rows_after_cutoff(train_rows, cutoff_month):
    """Raises LockViolationError when a training row's month, buy month or sell month lies after `cutoff_month` (months compare as `YYYY-MM` text). Pure function."""
    cm = str(cutoff_month)
    for idx, r in enumerate(train_rows):
        last_m = max(str(r.get("sell_month") or ""), str(r.get("month") or ""), str(r.get("buy_month") or ""))
        if last_m > cm:
            raise LockViolationError(f"Refused: training row at position {idx} has month {last_m} after cutoff_month {cm}")


def fit_frozen_sequence_model(
    train_rows,
    macro_series_by_eco,
    global_series_by_col,
    *,
    pool_columns=DEFAULT_ALL_CAUSAL_SHARED_POOL,
    selected_features=None,
    cutoff_month="2018-12",
    tier="tier2",
    pooled_cross_market=True,
    enforce_no_prior_prices=False,
    enforce_no_price_containing=False,
    topology="fs_causal_residual_gru",
    seq_len=DEFAULT_SEQ_LEN,
    gap_decay=DEFAULT_GAP_DECAY,
    hidden_dim=DEFAULT_HIDDEN_DIM,
    l2_weight_decay=0.1,
    ridge_l2_lambda=10.0,
    max_selected_features=DEFAULT_MAX_SELECTED_FEATURES,
    max_single_col_is_tw_auc=DEFAULT_MAX_SINGLE_COL_IS_TW_AUC,
    min_step_gain=DEFAULT_MIN_STEP_GAIN,
    outer_maxiter=150,
    inner_maxiter=35,
    use_oof_residual_calibration=True,
    seed=20261219,
    hparam_selection="fixed",
    inner_cv_kind="tb",
    is_refit_variant=False,
    ridge_l2_grid=DEFAULT_RIDGE_L2_GRID,
    seq_l2_grid=DEFAULT_SEQ_L2_GRID,
):
    """Fits one frozen AI feature-selected causal sequence model (`fs_linear_ridge`, `fs_causal_ewma_ridge`, `fs_causal_residual_gru`, `fs_causal_residual_transformer`) with either automated Stage A+B selection (`selected_features=None`) or fixed features (`G1-16` Option 2 refits) and purged-TB OOF residual calibration. Pure function.

    `hparam_selection="fixed"`: the L2 penalty is the argument `ridge_l2_lambda` (ridge-family topologies) or `l2_weight_decay` (sequence topologies); no search runs; the Student-t degrees of freedom are estimated on centred `m`; the calibration residuals come from a purged time-block out-of-fold loop at that fixed value.
    `hparam_selection="inner_cv"`: the fit follows the procedure of the cross-validation driver `evaluate_ai_sequence_ladder_on_view` for outer fold index 0, with all `train_rows` as the training fold: degrees of freedom on raw `m`, scale covariates by `_build_scale_cov_matrices`, inner splits of kind `inner_cv_kind` (`"tb"` purged time blocks, `"cs"` company-disjoint), feature selection with seed `seed` (unless `selected_features` is given), then `fit_predict_sequence_fold_with_inner_cv` (the function the driver calls) with the grids `ridge_l2_grid` and `seq_l2_grid`, inner fits at `inner_maxiter` with seeds `seed + k`, one refit at `outer_maxiter` with seed `seed`. The calibration residuals are the inner out-of-fold residuals of the winning configuration. `l2_weight_decay` and `ridge_l2_lambda` are not used in this mode. Every training row must lie at or before `cutoff_month` (any month of the form YYYY-MM); a later row is refused.
    """
    from stages.stage3_evaluate import _estimate_fold_student_t_df
    from stages.stage6_locked_test import build_frozen_scale_covariate_matrices
    np, sp_stats, sp_opt, _ = _require_scientific_stack()
    if hparam_selection not in ("fixed", "inner_cv"):
        raise ValueError(f"Unknown hparam_selection {hparam_selection!r}; expected 'fixed' or 'inner_cv'")
    if inner_cv_kind not in ("tb", "cs"):
        raise ValueError(f"Unknown inner_cv_kind {inner_cv_kind!r}; expected 'tb' or 'cs'")
    if hparam_selection == "fixed" and inner_cv_kind != "tb":
        raise ValueError("Refused: hparam_selection='fixed' builds its calibration splits as purged time blocks only; inner_cv_kind must be 'tb'")
    if hparam_selection == "inner_cv":
        if not use_oof_residual_calibration:
            raise ValueError("Refused: hparam_selection='inner_cv' always uses the inner out-of-fold residuals of the winning configuration; use_oof_residual_calibration=False contradicts it")
        if topology not in FROZEN_FIT_TOPOLOGIES:
            raise ValueError(f"Unsupported frozen sequence topology: {topology!r}")
        _refuse_training_rows_after_cutoff(train_rows, cutoff_month)
    use_cols = selected_features if selected_features is not None else pool_columns
    cols = validate_ai_candidate_pool(
        use_cols, pooled_cross_market=pooled_cross_market, allow_suite10c_annual_imf=False,
        enforce_no_prior_prices=enforce_no_prior_prices, enforce_no_price_containing=enforce_no_price_containing,
    )
    macro_set = set(MACRO_PANEL_COLUMNS) - NON_FEATURE_ALIGNED_COLS
    wm_cols = tuple(c for c in cols if c in macro_set and c not in GLOBAL_MACRO_COLS)
    wp = _prepare_fixed_and_causal_window_stats(macro_series_by_eco, wm_cols, cutoff_month=cutoff_month)
    pool_blocks = prepare_locked_pool_matrices(
        cols, train_rows, train_rows[:1], win_prep=wp, global_series_by_col=global_series_by_col,
        cutoff_month=cutoff_month, pooled_cross_market=pooled_cross_market,
        allow_suite10c_annual_imf=False, enforce_no_prior_prices=enforce_no_prior_prices,
        enforce_no_price_containing=enforce_no_price_containing, np=np, sp_stats=sp_stats,
    )
    m_tr = np.array([float(r["m_direction"]) for r in train_rows], dtype=np.float64)
    w_tr = np.array([float(r["w_gap"]) for r in train_rows], dtype=np.float64)
    pos_m = np.isfinite(w_tr) & (w_tr > 0.0)
    z_tr = np.where(pos_m, np.log(np.where(pos_m, w_tr, 1.0)), 0.0)
    n_all = len(train_rows)

    if hparam_selection == "inner_cv":
        df_m = float(_estimate_fold_student_t_df(m_tr))
        Sd_tr = build_training_scale_covariates_as_cv_driver(train_rows, np=np, sp_stats=sp_stats)
        if Sd_tr is None:
            raise ValueError("Refused: the D4c scale covariates of the training rows could not be built (fewer than 10 rows with a finite lag1_w_gap or with a positive real_2025_usd_mcap_fx); the cross-validation driver cannot fit such a fold either")
        in_sp = _build_inner_cv_splits(train_rows, w_tr, inner_cv_kind, min_train_rows=12, np=np)
        if selected_features is None:
            is_tw_tr = np.array([1.0 if r.get("jurisdiction_exchange") == "TW" else 0.0 for r in train_rows], dtype=np.float64)
            sel_obj = select_causal_features_inside_fold(
                pool_blocks, train_rows, m_tr, w_tr, is_tw_tr, in_sp, S_d4c_tr=Sd_tr, fixed_m_df=df_m,
                pooled_cross_market=pooled_cross_market, max_selected_features=max_selected_features,
                max_single_col_is_tw_auc=max_single_col_is_tw_auc, min_step_gain=min_step_gain, seed=int(seed),
            )
        else:
            given = [c for c in cols if c in pool_blocks]
            sel_obj = {
                "selected_features": tuple(given),
                "subnames": tuple(sn for c in given for sn in pool_blocks[c]["subnames"]),
                "rejected_leaky_features": [],
                "X_tr": np.concatenate([pool_blocks[c]["X_tr"] for c in given], axis=1) if given else np.zeros((n_all, 0), dtype=np.float64),
                "X_te": np.concatenate([pool_blocks[c]["X_te"] for c in given], axis=1) if given else np.zeros((len(train_rows[:1]), 0), dtype=np.float64),
                "ne_skip_tr": next((pool_blocks[c]["ne_skip_tr"] for c in given if pool_blocks[c]["ne_skip_tr"] is not None), None),
                "ne_skip_te": next((pool_blocks[c]["ne_skip_te"] for c in given if pool_blocks[c]["ne_skip_tr"] is not None), None),
            }
        sel = list(sel_obj["selected_features"])
        m_key = "month" if tier == "tier1" else "buy_month"
        tr_eids = [str(r["entity_id"]) for r in train_rows]
        tr_months = [_month_to_int(str(r.get(m_key) or r["month"])) for r in train_rows]
        seq_tr = build_causal_company_sequences(sel_obj["X_tr"], tr_eids, tr_months, seq_len=seq_len, gap_decay=gap_decay, np=np)
        seq_stub = build_causal_company_sequences(sel_obj["X_te"], tr_eids[:1], tr_months[:1], seq_len=seq_len, gap_decay=gap_decay, np=np)
        fold_fit = fit_predict_sequence_fold_with_inner_cv(
            sel_obj, m_tr, w_tr, in_sp, Sd_tr, topology=topology, cv_kind=inner_cv_kind, fixed_m_df=df_m,
            tr_eids=tr_eids, tr_months=tr_months, seq_tr=seq_tr, seq_te=seq_stub,
            ewma_tr=compute_causal_ewma_features(seq_tr, np=np), ewma_te=compute_causal_ewma_features(seq_stub, np=np),
            seq_len=seq_len, gap_decay=gap_decay, hidden_dim=hidden_dim, ridge_l2_grid=ridge_l2_grid, seq_l2_grid=seq_l2_grid,
            inner_maxiter=inner_maxiter, outer_maxiter=outer_maxiter, inner_seed=int(seed), outer_seed=int(seed),
            compute_attribution=False, np=np, sp_stats=sp_stats, sp_opt=sp_opt,
        )
        best_hp = dict(fold_fit["best_hparams"])
        n_par = int(fold_fit["n_params"])
        if topology == "fs_linear_ridge":
            fit_obj = {"kind": "ridge", "l2_lambda": float(fold_fit["best_l2"]), "n_params": n_par}
        elif topology == "fs_causal_ewma_ridge":
            fit_obj = {"kind": "ewma_ridge", "l2_lambda": float(fold_fit["best_l2"]), "n_params": n_par}
        else:
            fit_obj = fold_fit["model"]
        cal_idx = np.asarray(fold_fit["cal_idx"], dtype=np.int64)
        return {
            "model_id": MODEL_ID, "topology": str(topology), "selected_features": sel,
            "cutoff_month": str(cutoff_month), "tier": str(tier),
            "pooled_cross_market": bool(pooled_cross_market),
            "enforce_no_prior_prices": bool(enforce_no_prior_prices),
            "enforce_no_price_containing": bool(enforce_no_price_containing),
            "seq_len": int(seq_len), "gap_decay": float(gap_decay), "hidden_dim": int(hidden_dim),
            "win_prep": {"fixed_by_rule": wp["fixed_by_rule"]}, "global_series_by_col": global_series_by_col,
            "train_rows_ref": list(train_rows), "cal_rows_ref": [train_rows[int(k)] for k in cal_idx], "fit_obj": fit_obj, "fixed_m_df": df_m,
            "n_params": n_par, "cal_r_m": fold_fit["r_m_cal"], "cal_r_z_pos": fold_fit["r_z_cal_pos"], "cal_pos_mask": fold_fit["pos_cal_mask"], "cal_w_tr": w_tr[cal_idx], "cal_m_tr": m_tr[cal_idx],
            "calibration_residual_mode": f"inner_{inner_cv_kind}_oof_of_winning_configuration" if fold_fit["used_oof_cal"] else "in_sample_of_refit_fallback_fewer_than_5_positive_inner_oof_rows",
            "is_refit_variant": bool(is_refit_variant),
            "hparam_selection_mode": "inner_cv_same_function_as_cv_driver", "inner_cv_kind": str(inner_cv_kind),
            "n_inner_splits": int(fold_fit["n_inner_splits"]), "inner_cv_best_score": fold_fit["inner_cv_best_score"],
            "best_hparams": best_hp, "cal_idx": cal_idx,
            "calibration_row_coverage": float(cal_idx.size) / float(max(n_all, 1)),
            "rejected_leaky_features": list(sel_obj["rejected_leaky_features"]),
        }

    df_m = float(_estimate_fold_student_t_df(m_tr - float(np.mean(m_tr))))
    in_sp = None
    if selected_features is None:
        is_tw_tr = np.array([1.0 if str(r.get("jurisdiction_exchange") or "") == "TW" else 0.0 for r in train_rows], dtype=np.float64)
        Sd_tr, _, _, _ = build_frozen_scale_covariate_matrices(train_rows, train_rows[:1], np, sp_stats)
        in_sp = _build_inner_cv_splits(train_rows, w_tr, "tb", min_train_rows=12, np=np)
        sel_obj = select_causal_features_inside_fold(
            pool_blocks, train_rows, m_tr, w_tr, is_tw_tr, in_sp, S_d4c_tr=Sd_tr, fixed_m_df=df_m,
            pooled_cross_market=pooled_cross_market, max_selected_features=max_selected_features,
            max_single_col_is_tw_auc=max_single_col_is_tw_auc, min_step_gain=min_step_gain, seed=int(seed),
        )
        sel = list(sel_obj["selected_features"])
        X_tr_mat = sel_obj["X_tr"]
        ne_tr = sel_obj["ne_skip_tr"]
    else:
        sel = [c for c in cols if c in pool_blocks]
        parts = [pool_blocks[c]["X_tr"] for c in sel]
        X_tr_mat = np.concatenate(parts, axis=1) if parts else np.zeros((len(train_rows), 0), dtype=np.float64)
        ne_tr = next((pool_blocks[c]["ne_skip_tr"] for c in sel if pool_blocks[c]["ne_skip_tr"] is not None), None)

    m_key = "month" if tier == "tier1" else "buy_month"
    tr_eids = [str(r["entity_id"]) for r in train_rows]
    tr_months = [_month_to_int(str(r.get(m_key) or r["month"])) for r in train_rows]
    seq_tr = build_causal_company_sequences(X_tr_mat, tr_eids, tr_months, seq_len=seq_len, gap_decay=gap_decay, np=np)

    fit_obj = None
    if topology == "fs_linear_ridge":
        rr = _fit_predict_ridge_core(X_tr_mat, m_tr, w_tr, X_tr_mat[:1], ne_skip_tr=ne_tr, ne_skip_te=ne_tr[:1] if ne_tr is not None else None, l2_lambda=ridge_l2_lambda, np=np)
        rm_in, rz_in = m_tr - rr["pred_m_tr"], z_tr[pos_m] - rr["pred_z_tr"][pos_m]
        n_par = int(rr["n_params"])
        fit_obj = {"kind": "ridge", "l2_lambda": float(ridge_l2_lambda), "n_params": n_par}
    elif topology == "fs_causal_ewma_ridge":
        ew_tr = compute_causal_ewma_features(seq_tr, alphas=(0.50, 0.15), np=np)
        rr = _fit_predict_ridge_core(ew_tr, m_tr, w_tr, ew_tr[:1], ne_skip_tr=ne_tr, ne_skip_te=ne_tr[:1] if ne_tr is not None else None, l2_lambda=ridge_l2_lambda, np=np)
        rm_in, rz_in = m_tr - rr["pred_m_tr"], z_tr[pos_m] - rr["pred_z_tr"][pos_m]
        n_par = int(rr["n_params"])
        fit_obj = {"kind": "ewma_ridge", "l2_lambda": float(ridge_l2_lambda), "n_params": n_par}
    elif topology in ("fs_causal_residual_gru", "fs_causal_residual_transformer"):
        fit_obj = fit_sequence_residual_model(
            seq_tr, m_tr, w_tr, ne_skip_tr=ne_tr, topology=topology, hidden_dim=hidden_dim,
            loss_mode="option2a_mle", fixed_m_df=df_m, l2_weight_decay=l2_weight_decay,
            maxiter=outer_maxiter, seed=seed, np=np, sp_opt=sp_opt,
        )
        pr = predict_sequence_residual_model(fit_obj, seq_tr, ne_skip=ne_tr, np=np)
        rm_in, rz_in = m_tr - pr["pred_m"], z_tr[pos_m] - pr["pred_z"][pos_m]
        n_par = int(fit_obj.get("n_params", 0))
    else:
        raise ValueError(f"Unsupported frozen sequence topology: {topology!r}")

    rm, rz, cal_pos_mask, cal_w_tr, cal_m_tr, cal_rows_ref = rm_in, rz_in, pos_m, w_tr, m_tr, list(train_rows)
    cal_idx = np.arange(n_all, dtype=np.int64)
    cal_mode = "in_sample_fallback_small_n" if use_oof_residual_calibration else "in_sample_disabled"
    if use_oof_residual_calibration and len(train_rows) >= 40:
        if in_sp is None:
            in_sp = _build_inner_cv_splits(train_rows, w_tr, "tb", min_train_rows=12, np=np)
        if len(in_sp) >= 2:
            oof_m = np.full(len(train_rows), np.nan, dtype=np.float64)
            oof_z = np.full(len(train_rows), np.nan, dtype=np.float64)
            for fk, (itr, iva) in enumerate(in_sp):
                itr_eids = [tr_eids[int(k)] for k in itr]
                iva_eids = [tr_eids[int(k)] for k in iva]
                itr_months = [tr_months[int(k)] for k in itr]
                iva_months = [tr_months[int(k)] for k in iva]
                ne_i = ne_tr[itr] if ne_tr is not None else None
                ne_v = ne_tr[iva] if ne_tr is not None else None
                if topology == "fs_linear_ridge":
                    rr_i = _fit_predict_ridge_core(X_tr_mat[itr], m_tr[itr], w_tr[itr], X_tr_mat[iva], ne_skip_tr=ne_i, ne_skip_te=ne_v, l2_lambda=ridge_l2_lambda, np=np)
                    oof_m[iva], oof_z[iva] = rr_i["pred_m_te"], rr_i["pred_z_te"]
                else:
                    seq_i = build_causal_company_sequences(X_tr_mat[itr], itr_eids, itr_months, seq_len=seq_len, gap_decay=gap_decay, np=np)
                    seq_v = build_causal_company_sequences(
                        X_tr_mat[iva], iva_eids, iva_months, seq_len=seq_len, gap_decay=gap_decay,
                        history_X=X_tr_mat[itr], history_entity_ids=itr_eids, history_month_ints=itr_months,
                        history_max_allowed_month_int=min(iva_months) - 1, np=np,
                    )
                    if topology == "fs_causal_ewma_ridge":
                        ew_i = compute_causal_ewma_features(seq_i, alphas=(0.50, 0.15), np=np)
                        ew_v = compute_causal_ewma_features(seq_v, alphas=(0.50, 0.15), np=np)
                        rr_i = _fit_predict_ridge_core(ew_i, m_tr[itr], w_tr[itr], ew_v, ne_skip_tr=ne_i, ne_skip_te=ne_v, l2_lambda=ridge_l2_lambda, np=np)
                        oof_m[iva], oof_z[iva] = rr_i["pred_m_te"], rr_i["pred_z_te"]
                    else:
                        fi = fit_sequence_residual_model(
                            seq_i, m_tr[itr], w_tr[itr], ne_skip_tr=ne_i, topology=topology, hidden_dim=hidden_dim,
                            loss_mode="option2a_mle", fixed_m_df=df_m, l2_weight_decay=l2_weight_decay,
                            maxiter=inner_maxiter, seed=int(seed) + fk, np=np, sp_opt=sp_opt,
                        )
                        pi = predict_sequence_residual_model(fi, seq_v, ne_skip=ne_v, np=np)
                        oof_m[iva], oof_z[iva] = pi["pred_m"], pi["pred_z"]
            cal_mask = np.isfinite(oof_m) & np.isfinite(oof_z)
            if int(np.sum(cal_mask & pos_m)) >= 5:
                ci = np.flatnonzero(cal_mask)
                rm = m_tr[ci] - oof_m[ci]
                cal_pos_mask = pos_m[ci]
                rz = z_tr[ci][cal_pos_mask] - oof_z[ci][cal_pos_mask]
                cal_w_tr = w_tr[ci]
                cal_m_tr = m_tr[ci]
                cal_rows_ref = [train_rows[int(k)] for k in ci]
                cal_idx = np.asarray(ci, dtype=np.int64)
                cal_mode = "purged_tb_oof"

    return {
        "model_id": MODEL_ID, "topology": str(topology), "selected_features": sel,
        "cutoff_month": str(cutoff_month), "tier": str(tier),
        "pooled_cross_market": bool(pooled_cross_market),
        "enforce_no_prior_prices": bool(enforce_no_prior_prices),
        "enforce_no_price_containing": bool(enforce_no_price_containing),
        "seq_len": int(seq_len), "gap_decay": float(gap_decay), "hidden_dim": int(hidden_dim),
        "win_prep": {"fixed_by_rule": wp["fixed_by_rule"]}, "global_series_by_col": global_series_by_col,
        "train_rows_ref": list(train_rows), "cal_rows_ref": cal_rows_ref, "fit_obj": fit_obj, "fixed_m_df": df_m,
        "n_params": n_par, "cal_r_m": rm, "cal_r_z_pos": rz, "cal_pos_mask": cal_pos_mask, "cal_w_tr": cal_w_tr, "cal_m_tr": cal_m_tr,
        "calibration_residual_mode": cal_mode,
        "is_refit_variant": bool(is_refit_variant),
        "hparam_selection_mode": "fixed_arguments", "inner_cv_kind": "tb",
        "n_inner_splits": int(len(in_sp)) if in_sp is not None else 0, "inner_cv_best_score": None,
        "best_hparams": {"l2_weight_decay": float(ridge_l2_lambda) if topology in ("fs_linear_ridge", "fs_causal_ewma_ridge") else float(l2_weight_decay)},
        "cal_idx": cal_idx,
        "calibration_row_coverage": float(cal_idx.size) / float(max(n_all, 1)),
    }


def predict_frozen_sequence_model_on_rows(frozen_model, eval_rows, *, causal_context_rows=None, view_key="h1"):
    """Predicts `(pred_m, pred_z = pred ln w)` for `eval_rows` (one value per row, in row order) from a frozen AI sequence model, optionally prepending strictly earlier same-side `causal_context_rows` solely as causal history (context rows get no prediction). The ONE prediction path: `score_frozen_sequence_model_on_rows` calls it. `gate_trigger_mask` is None: this model family has no abnormal gate. Also returns what the scorer needs next (`n_params`, `df_eff`, `feature_names`, `X_metrics_te`, `obs_mask_te`). Pure function."""
    np, sp_stats, _, _ = _require_scientific_stack()
    sel = list(frozen_model["selected_features"])
    tr_rows = frozen_model["train_rows_ref"]
    ctx_rows = list(causal_context_rows or ())
    n_ctx = len(ctx_rows)
    n_eval = len(eval_rows)
    seq_input_rows = ctx_rows + list(eval_rows)

    pool_blocks = prepare_locked_pool_matrices(
        sel, tr_rows, seq_input_rows, win_prep=frozen_model["win_prep"], global_series_by_col=frozen_model["global_series_by_col"],
        cutoff_month=frozen_model["cutoff_month"], pooled_cross_market=frozen_model["pooled_cross_market"],
        allow_suite10c_annual_imf=False, enforce_no_prior_prices=frozen_model.get("enforce_no_prior_prices", False),
        enforce_no_price_containing=frozen_model.get("enforce_no_price_containing", False),
        np=np, sp_stats=sp_stats,
    )
    sel_ok = [c for c in sel if c in pool_blocks]
    X_tr_mat = np.concatenate([pool_blocks[c]["X_tr"] for c in sel_ok], axis=1) if sel_ok else np.zeros((len(tr_rows), 0), dtype=np.float64)
    X_all_te = np.concatenate([pool_blocks[c]["X_te"] for c in sel_ok], axis=1) if sel_ok else np.zeros((len(seq_input_rows), 0), dtype=np.float64)
    ne_tr = next((pool_blocks[c]["ne_skip_tr"] for c in sel_ok if pool_blocks[c]["ne_skip_tr"] is not None), None)
    ne_all_te = next((pool_blocks[c]["ne_skip_te"] for c in sel_ok if pool_blocks[c]["ne_skip_te"] is not None), None)
    ne_eval = ne_all_te[n_ctx:] if ne_all_te is not None else None

    m_key = "month" if view_key == "tier1" else "buy_month"
    tr_eids = [str(r["entity_id"]) for r in tr_rows]
    tr_months = [_month_to_int(str(r.get(m_key) or r["month"])) for r in tr_rows]
    te_eids = [str(r["entity_id"]) for r in seq_input_rows]
    te_months = [_month_to_int(str(r.get(m_key) or r["month"])) for r in seq_input_rows]
    seq_tr = build_causal_company_sequences(X_tr_mat, tr_eids, tr_months, seq_len=frozen_model["seq_len"], gap_decay=frozen_model["gap_decay"], np=np)
    seq_all_te = build_causal_company_sequences(X_all_te, te_eids, te_months, seq_len=frozen_model["seq_len"], gap_decay=frozen_model["gap_decay"], np=np)
    # Slice strictly eval rows (discarding any warmup context rows prior to scoring!)
    seq_eval = {
        "X_seq": seq_all_te["X_seq"][n_ctx:],
        "M_seq": seq_all_te["M_seq"][n_ctx:],
        "G_seq": seq_all_te["G_seq"][n_ctx:],
        "seq_len": frozen_model["seq_len"],
        "gap_decay": frozen_model["gap_decay"],
    }

    topo = frozen_model["topology"]
    m_tr = np.array([float(r["m_direction"]) for r in tr_rows], dtype=np.float64)
    w_tr = np.array([float(r["w_gap"]) for r in tr_rows], dtype=np.float64)
    if topo == "fs_linear_ridge":
        l2_v = float(frozen_model["fit_obj"].get("l2_lambda", 10.0))
        rr = _fit_predict_ridge_core(X_tr_mat, m_tr, w_tr, X_all_te[n_ctx:], ne_skip_tr=ne_tr, ne_skip_te=ne_eval, l2_lambda=l2_v, np=np)
        pm_te, pz_te = rr["pred_m_te"], rr["pred_z_te"]
        n_par = int(rr["n_params"])
        if X_tr_mat.shape[1] > 0:
            Xc = X_tr_mat - np.mean(X_tr_mat, axis=0, keepdims=True)
            sv = np.linalg.svd(Xc, compute_uv=False)
            df_eff = 2.0 * (float(np.sum((sv * sv) / (sv * sv + l2_v))) + 1.0)
        else:
            df_eff = 2.0
    elif topo == "fs_causal_ewma_ridge":
        l2_v = float(frozen_model["fit_obj"].get("l2_lambda", 10.0))
        ew_tr = compute_causal_ewma_features(seq_tr, alphas=(0.50, 0.15), np=np)
        ew_ev = compute_causal_ewma_features(seq_eval, alphas=(0.50, 0.15), np=np)
        rr = _fit_predict_ridge_core(ew_tr, m_tr, w_tr, ew_ev, ne_skip_tr=ne_tr, ne_skip_te=ne_eval, l2_lambda=l2_v, np=np)
        pm_te, pz_te = rr["pred_m_te"], rr["pred_z_te"]
        n_par = int(rr["n_params"])
        if ew_tr.shape[1] > 0:
            Xc = ew_tr - np.mean(ew_tr, axis=0, keepdims=True)
            sv = np.linalg.svd(Xc, compute_uv=False)
            df_eff = 2.0 * (float(np.sum((sv * sv) / (sv * sv + l2_v))) + 1.0)
        else:
            df_eff = 2.0
    else:
        pr = predict_sequence_residual_model(frozen_model["fit_obj"], seq_eval, ne_skip=ne_eval, np=np)
        pm_te, pz_te = pr["pred_m"], pr["pred_z"]
        n_par = int(frozen_model["fit_obj"].get("n_params", 0))
        df_eff = float(n_par)

    # Extract primary first column of each selected feature block; for Option M-A smoothed macros, compute raw pre-softsign W5_2004 z-scores so extrapolation audit sees |z| > 3
    X_ev_first = np.column_stack([pool_blocks[c]["X_te"][n_ctx:, 0] for c in sel_ok]) if sel_ok else np.zeros((n_eval, 0), dtype=np.float64)
    M_ev_first = np.isfinite(X_ev_first)
    X_extrap_te = X_ev_first.copy()
    M_extrap_te = M_ev_first.copy()
    if sel_ok and n_eval > 0:
        macro_set = set(MACRO_PANEL_COLUMNS) - NON_FEATURE_ALIGNED_COLS
        cutoff_int = _month_to_int(frozen_model["cutoff_month"])
        w5_by_eco = frozen_model["win_prep"].get("fixed_by_rule", {}).get(LOCKED_WINDOW, {})
        for j, c in enumerate(sel_ok):
            if c not in macro_set or c not in OPTION_MA_LOCKED_MACRO_SMOOTH_COLS:
                continue
            raw_tr_c = np.array([v if (v := _parse_float_opt(r.get(c))) is not None else math.nan for r in tr_rows], dtype=np.float64)
            raw_ev_c = np.array([v if (v := _parse_float_opt(r.get(c))) is not None else math.nan for r in eval_rows], dtype=np.float64)
            if c in GLOBAL_MACRO_COLS:
                _, z_ev_c = _compute_global_w5_z_pair(
                    frozen_model["global_series_by_col"].get(c, []), raw_tr_c, raw_ev_c,
                    cutoff_int=cutoff_int, exclude_min_int=None, exclude_max_int=None, exclude_set=None, np=np,
                )
            else:
                z_ev_c = np.full(n_eval, math.nan, dtype=np.float64)
                for i, r in enumerate(eval_rows):
                    if math.isfinite(raw_ev_c[i]):
                        eco = str(r.get("home_economy_iso2") or r.get("jurisdiction_exchange") or "").strip()
                        sp = w5_by_eco.get(eco, {}).get(c)
                        if sp is not None:
                            z_ev_c[i] = (raw_ev_c[i] - float(sp[0])) / (float(sp[1]) if float(sp[1]) > 1e-12 else 1.0)
            if z_ev_c is not None:
                obs_z = np.isfinite(z_ev_c)
                X_extrap_te[:, j] = np.where(obs_z, z_ev_c, 0.0)
                M_extrap_te[:, j] = obs_z
    return {"pred_m": pm_te, "pred_z": pz_te, "gate_trigger_mask": None, "n_params": n_par, "df_eff": df_eff, "feature_names": sel_ok, "X_metrics_te": X_ev_first, "obs_mask_te": M_ev_first, "X_extrap_z_te": X_extrap_te, "obs_extrap_te": M_extrap_te}


def score_frozen_sequence_model_on_rows(
    frozen_model,
    eval_rows,
    entity_master_rows,
    *,
    causal_context_rows=None,
    eval_quadrant="Q4_18",
    view_key="h1",
    feasible_pool_overrides=None,
    option3b_overrides=None,
    tw_test_subset="tw_test_a",
    is_refit_variant=None,
    include_pai_diagnostics=True,
    seed=20261219,
    entry_id=None,
    complexity_rank=None,
):
    """Scores a frozen AI sequence model strictly forward on `eval_rows` (optionally prepending strictly earlier same-side `causal_context_rows` solely for L-month causal history, never scoring context rows). `entry_id=None` keeps the entry id `ai_seq::<eval_quadrant>::<topology>` and `complexity_rank=None` keeps the rank of `MODEL_COMPLEXITY_RANK`; a given value is passed to `score_frozen_predictions_stage6` instead. Pure function."""
    from stages.stage6_locked_test import build_frozen_scale_covariate_matrices, score_frozen_predictions_stage6
    np, sp_stats, _, _ = _require_scientific_stack()
    tr_rows = frozen_model["train_rows_ref"]
    pred = predict_frozen_sequence_model_on_rows(frozen_model, eval_rows, causal_context_rows=causal_context_rows, view_key=view_key)
    pm_te, pz_te, n_par, df_eff, sel_ok, X_extrap_te, M_extrap_te = pred["pred_m"], pred["pred_z"], pred["n_params"], pred["df_eff"], pred["feature_names"], pred["X_extrap_z_te"], pred["obs_extrap_te"]
    topo = frozen_model["topology"]

    S_d4c_cal, S_d4c_te, S_mcap_cal, S_mcap_te = build_frozen_scale_covariate_matrices(frozen_model.get("cal_rows_ref", tr_rows), eval_rows, np, sp_stats)
    macro_set = set(MACRO_PANEL_COLUMNS) - NON_FEATURE_ALIGNED_COLS
    refit_flag = bool(frozen_model.get("is_refit_variant", False)) if is_refit_variant is None else bool(is_refit_variant)
    out = score_frozen_predictions_stage6(
        entry_id=f"ai_seq::{eval_quadrant}::{topo}" if entry_id is None else str(entry_id),
        model_id=MODEL_ID,
        topology=topo,
        complexity_rank=int(MODEL_COMPLEXITY_RANK.get(topo, 5)) if complexity_rank is None else int(complexity_rank),
        n_params=n_par,
        df_eff=df_eff,
        feature_names=sel_ok,
        train_cutoff_month=frozen_model["cutoff_month"],
        eval_quadrant=eval_quadrant,
        view_key=view_key,
        eval_rows=eval_rows,
        entity_master_rows=entity_master_rows,
        pred_m=pm_te,
        pred_z=pz_te,
        cal_r_m=frozen_model["cal_r_m"],
        cal_r_z_pos=frozen_model["cal_r_z_pos"],
        cal_pos_mask=frozen_model["cal_pos_mask"],
        cal_w_tr=frozen_model["cal_w_tr"],
        cal_m_tr=frozen_model["cal_m_tr"],
        fixed_m_df=frozen_model["fixed_m_df"],
        S_d4c_cal=S_d4c_cal, S_d4c_te=S_d4c_te,
        S_mcap_cal=S_mcap_cal, S_mcap_te=S_mcap_te,
        feasible_pool_overrides=feasible_pool_overrides,
        option3b_overrides=option3b_overrides,
        X_metrics_te=X_extrap_te,
        obs_mask_te=M_extrap_te,
        macro_cols_set=macro_set,
        is_refit_variant=refit_flag,
        include_pai_diagnostics=include_pai_diagnostics,
        tw_test_subset=tw_test_subset,
        seed=seed,
    )
    out["calibration_residual_mode"] = frozen_model.get("calibration_residual_mode", "in_sample")
    return out


def _sha256_of_training_row_keys(train_rows):
    """Returns the SHA-256 (hex) of the UTF-8 text that joins, in row order, one line per training row of the form `entity_id|month|sell_month` (the third part is empty when a row has no `sell_month`). Only the hash leaves this function; the keys are neither printed nor returned. Pure function."""
    h = hashlib.sha256()
    first = True
    for r in train_rows:
        line = f"{r.get('entity_id') or ''}|{r.get('month') or ''}|{r.get('sell_month') or ''}"
        h.update((line if first else "\n" + line).encode("utf-8"))
        first = False
    return h.hexdigest()


def _count_training_companies(train_rows):
    """Returns the numbers of distinct `entity_id` values among `train_rows`: all, those of rows with `jurisdiction_exchange` TW, those of rows with US. Pure function."""
    all_ids, tw_ids, us_ids = set(), set(), set()
    for r in train_rows:
        eid = r.get("entity_id")
        all_ids.add(eid)
        mk = str(r.get("jurisdiction_exchange") or "").strip().upper()
        if mk == "TW":
            tw_ids.add(eid)
        elif mk == "US":
            us_ids.add(eid)
    return {"n_train_companies": len(all_ids), "n_tw_train_companies": len(tw_ids), "n_us_train_companies": len(us_ids)}


def load_sequence_training_inputs_of_authorized_quadrant(repo_root, *, track_name, view_key, train_quadrant="Q1_18"):
    """Loads what a frozen fit of one track needs and fits nothing. In this order: (1) refuses, before any file is opened, a `train_quadrant` other than `Q1_18` / `Q1_22` (LockViolationError for another quadrant of the design, ValueError for an unknown name), a `view_key` other than `tier1` / `h1`, and a `track_name` that is not in `TRACK_SPECS`; (2) reads `opening_ledger.tsv` and raises LockViolationError, before any data table is opened, unless the ledger lists `train_quadrant` as an authorized open quadrant; (3) loads the training rows of the view, the entity master and the macro series with the calls and arguments of the cross-validation driver `evaluate_ai_model_across_authorized_quadrants`, with the cutoff month of `QUADRANT_CUTOFF_MONTH`; (4) keeps the rows of the track's market as the driver does. `view_key` `tier1` is tier 1 at horizon 0 and `h1` is tier 2 at horizon 1. `fit_keyword_arguments` holds the keyword arguments of `fit_frozen_sequence_model` that the track and the view determine. Reads files; changes nothing; prints nothing."""
    q_k = str(train_quadrant).strip()
    if q_k not in FROZEN_FIT_TRAINING_QUADRANTS:
        if q_k in SUPPORTED_QUADRANTS:
            raise LockViolationError(f"Refused: a frozen fit trains only on {list(FROZEN_FIT_TRAINING_QUADRANTS)}; {q_k!r} is not a training quadrant")
        raise ValueError(f"Unknown train_quadrant {q_k!r}; expected one of {list(FROZEN_FIT_TRAINING_QUADRANTS)}")
    if view_key not in VIEW_KEY_TO_TIER_AND_HORIZON:
        raise ValueError(f"Refused: active scope strictly {sorted(VIEW_KEY_TO_TIER_AND_HORIZON)}, got {view_key!r}")
    spec = next((t for t in TRACK_SPECS if t[0] == track_name), None)
    if spec is None:
        raise ValueError(f"Unknown track_name {track_name!r}; expected one of {[t[0] for t in TRACK_SPECS]}")
    _, pool_cols, market, pooled, npp, npc = spec
    mkt = str(market or "ALL").strip().upper()
    cols = validate_ai_candidate_pool(pool_cols, pooled_cross_market=bool(pooled), allow_suite10c_annual_imf=False, enforce_no_prior_prices=npp, enforce_no_price_containing=npc)
    root = find_repo_root(repo_root)
    paths = build_project_paths(root)
    locks_dir = paths["processed_dir"] / "locks"
    aligned_dir = paths["processed_dir"] / "aligned_base"
    ledger = inspect_authorized_open_quadrants(locks_dir / "opening_ledger.tsv")
    if q_k not in ledger["authorized_open"]:
        raise LockViolationError(f"Refused: training quadrant {q_k!r} is not authorized in the opening ledger (authorized_open={ledger['authorized_open']})")
    selected_q = parse_score_quadrants_arg(q_k, ledger["authorized_open"])
    loaded = _load_authorized_open_views_and_suite5(
        entity_master_path=locks_dir / "entity_master_v1.tsv",
        tier1_path=aligned_dir / "aligned_tier1_train.tsv",
        tier2_path=aligned_dir / "aligned_tier2_train.tsv",
        score_quadrants=selected_q,
        authorized_open=ledger["authorized_open"],
    )
    macro_path = aligned_dir / "macro_monthly_panel.tsv"
    macro_set = set(MACRO_PANEL_COLUMNS) - NON_FEATURE_ALIGNED_COLS
    within_macro_cols = tuple(c for c in cols if c in macro_set and c not in GLOBAL_MACRO_COLS)
    global_macro_cols = tuple(c for c in cols if c in GLOBAL_MACRO_COLS)
    cutoff = QUADRANT_CUTOFF_MONTH[q_k]
    macro_series = load_precutoff_macro_series_by_economy(macro_path, cutoff_month=cutoff, columns=within_macro_cols) if within_macro_cols else {}
    global_series = _load_global_month_series(macro_path, global_macro_cols, cutoff_month=cutoff) if global_macro_cols else {}
    rows = loaded["stored_views"].get(q_k, {}).get(view_key, [])
    if mkt != "ALL":
        rows = [r for r in rows if str(r.get("jurisdiction_exchange") or "").strip().upper() == mkt]
    tier = VIEW_KEY_TO_TIER_AND_HORIZON[view_key][0]
    return {
        "train_rows": list(rows), "entity_master_rows": loaded["entity_master_rows"],
        "macro_series_by_eco": macro_series, "global_series_by_col": global_series,
        "cutoff_month": cutoff, "tier": tier, "view_key": str(view_key),
        "train_quadrant": q_k, "variant_or_track": str(track_name), "market_subset": mkt,
        "fit_keyword_arguments": {"pool_columns": tuple(cols), "tier": tier, "pooled_cross_market": bool(pooled), "enforce_no_prior_prices": bool(npp), "enforce_no_price_containing": bool(npc)},
    }


def fit_frozen_sequence_on_authorized_training_quadrant(
    repo_root,
    *,
    track_name,
    topology="fs_causal_residual_gru",
    view_key,
    train_quadrant="Q1_18",
    hparam_selection="inner_cv",
    inner_cv_kind="tb",
    inner_maxiter=60,
    outer_maxiter=150,
    is_refit_variant=False,
    seed=20261219,
    ridge_l2_grid=DEFAULT_RIDGE_L2_GRID,
    seq_l2_grid=DEFAULT_SEQ_L2_GRID,
    seq_len=DEFAULT_SEQ_LEN,
    gap_decay=DEFAULT_GAP_DECAY,
    hidden_dim=DEFAULT_HIDDEN_DIM,
    max_selected_features=DEFAULT_MAX_SELECTED_FEATURES,
    max_single_col_is_tw_auc=DEFAULT_MAX_SINGLE_COL_IS_TW_AUC,
    min_step_gain=DEFAULT_MIN_STEP_GAIN,
):
    """Fits one frozen AI sequence model on the training rows of an authorized training quadrant: `load_sequence_training_inputs_of_authorized_quadrant` (all refusals and the loading), then `fit_frozen_sequence_model` with the quadrant's cutoff month. Refuses (ValueError) fewer than 20 training rows or fewer than 5 training companies, the minimum below which the cross-validation driver evaluates nothing. Returns the dictionary of the frozen fit plus `train_quadrant`, `view_key`, `variant_or_track`, `market_subset`, `n_train_rows`, `n_train_companies`, `n_tw_train_companies`, `n_us_train_companies`, `train_row_keys_sha256`. Reads files; changes nothing; prints nothing."""
    loaded = load_sequence_training_inputs_of_authorized_quadrant(repo_root, track_name=track_name, view_key=view_key, train_quadrant=train_quadrant)
    train_rows = loaded["train_rows"]
    counts = _count_training_companies(train_rows)
    if len(train_rows) < 20 or counts["n_train_companies"] < 5:
        raise ValueError(f"Refused: {len(train_rows)} training rows of {counts['n_train_companies']} companies; the minimum is 20 rows of 5 companies")
    frozen = fit_frozen_sequence_model(
        train_rows, loaded["macro_series_by_eco"], loaded["global_series_by_col"],
        cutoff_month=loaded["cutoff_month"], **loaded["fit_keyword_arguments"],
        topology=topology, hparam_selection=hparam_selection, inner_cv_kind=inner_cv_kind,
        inner_maxiter=inner_maxiter, outer_maxiter=outer_maxiter, is_refit_variant=is_refit_variant, seed=seed,
        ridge_l2_grid=ridge_l2_grid, seq_l2_grid=seq_l2_grid, seq_len=seq_len, gap_decay=gap_decay, hidden_dim=hidden_dim,
        max_selected_features=max_selected_features, max_single_col_is_tw_auc=max_single_col_is_tw_auc, min_step_gain=min_step_gain,
    )
    out = dict(frozen)
    out.update({
        "train_quadrant": loaded["train_quadrant"], "view_key": loaded["view_key"], "variant_or_track": loaded["variant_or_track"],
        "market_subset": loaded["market_subset"], "n_train_rows": int(len(train_rows)),
        "train_row_keys_sha256": _sha256_of_training_row_keys(train_rows),
    })
    out.update(counts)
    return out


def evaluate_frozen_sequence_model_on_authorized_quadrant(
    repo_root,
    frozen_model,
    quadrant_key,
    view_key="h1",
    *,
    score_rows=True,
    allow_ready_stub_if_unaligned=True,
    use_authorized_causal_warmup=True,
    feasible_pool_overrides=None,
    tw_test_subset="tw_test_a",
    include_pai_diagnostics=True,
):
    """Fail-closed evaluation gate for a frozen AI sequence model; refuses ANY quadrant not unlocked in `opening_ledger.tsv` (`authorized_open` + `authorized_locked_test`) and scores forward-only using strictly ledger-authorized same-side warmup context."""
    from stages.stage6_locked_test import load_authorized_causal_context_rows, load_authorized_stage6_quadrant_rows
    root = find_repo_root(repo_root)
    paths = build_project_paths(root)
    ledger = inspect_authorized_open_quadrants(paths["processed_dir"] / "locks" / "opening_ledger.tsv")
    q_k = str(quadrant_key).strip()
    allowed = set(ledger["authorized_open"]) | set(ledger["authorized_locked_test"])
    if q_k not in allowed:
        raise LockViolationError(
            f"Refused: quadrant {q_k!r} is sealed (authorized_open={ledger['authorized_open']}, "
            f"authorized_locked_test={ledger['authorized_locked_test']})"
        )
    if view_key not in ALLOWED_VIEWS:
        raise ValueError(f"Refused: active scope strictly {sorted(ALLOWED_VIEWS)}, got {view_key!r}")
    if not score_rows or not (isinstance(frozen_model, dict) and "fit_obj" in frozen_model and "train_rows_ref" in frozen_model):
        return {"status": "authorized_ready", "model_id": MODEL_ID, "quadrant": q_k, "view": view_key, "topology": str(frozen_model.get("topology", "fs_causal_residual_gru"))}
    try:
        eval_rows, em_rows = load_authorized_stage6_quadrant_rows(paths, q_k, view_key, tw_test_subset=tw_test_subset)
    except FileNotFoundError:
        if allow_ready_stub_if_unaligned:
            return {"status": "authorized_ready", "model_id": MODEL_ID, "quadrant": q_k, "view": view_key, "topology": str(frozen_model.get("topology", "fs_causal_residual_gru"))}
        raise
    ctx_rows, ctx_quads = load_authorized_causal_context_rows(paths, q_k, view_key, tw_test_subset=tw_test_subset) if use_authorized_causal_warmup else ([], [])
    out = score_frozen_sequence_model_on_rows(
        frozen_model, eval_rows, em_rows, causal_context_rows=ctx_rows,
        eval_quadrant=q_k, view_key=view_key, feasible_pool_overrides=feasible_pool_overrides,
        tw_test_subset=tw_test_subset, include_pai_diagnostics=include_pai_diagnostics,
    )
    out["causal_warmup_quadrants_used"] = ctx_quads
    return out


def run_self_test():
    """Runs deterministic SIMULATED unit checks verifying exact BPTT/attention analytical gradients (< 1e-6 vs central finite differences), causal gap-aware sequencing, Option 2A MLE fit/predict, and strict §3.5 governance refusals. Pure function."""
    np, _, sp_opt, _ = _require_scientific_stack()
    rng = np.random.default_rng(20261219)

    # 1. Exact central finite-difference gradient check for BOTH GRU and Transformer under option2a_mle & gaussian_mse
    n_g, L_g, d_g, H_g = 18, 4, 3, 4
    X_seq = rng.normal(0.0, 1.0, size=(n_g, L_g, d_g))
    M_seq = np.ones((n_g, L_g), dtype=np.float64)
    M_seq[:4, :2] = 0.0
    X_seq[:4, :2, :] = 0.0
    G_seq = np.where(M_seq > 0.5, 0.5, 0.0)
    G_seq[:, 0] = 0.0
    G_seq[:4, 2] = 0.0
    Y_std = rng.normal(0.0, 1.0, size=(n_g, 2))
    wt = np.full((n_g, 2), 1.0 / n_g, dtype=np.float64)
    wt[:2, 1] = 0.0

    grad_errs = {}
    for topo in ("fs_causal_residual_gru", "fs_causal_residual_transformer"):
        for lm in ("option2a_mle", "gaussian_mse"):
            extra = 2 if lm == "option2a_mle" else 0
            if topo == "fs_causal_residual_gru":
                n_par = d_g * 2 + 2 + 3 * (d_g * H_g + H_g * H_g + H_g) + H_g * 2 + extra
            else:
                n_par = d_g * 2 + 2 + d_g * H_g + H_g + 4 * H_g * H_g + L_g + H_g + H_g * 2 + extra
            th = rng.normal(0.0, 0.25, size=n_par)

            def _eval(v):
                if topo == "fs_causal_residual_gru":
                    return gru_loss_and_grad(v, X_seq, M_seq, G_seq, Y_std, wt, hidden_dim=H_g, loss_mode=lm, fixed_m_df=4.5, l2_weight_decay=0.05, l2_lin_decay=0.02, np=np)
                return transformer_loss_and_grad(v, X_seq, M_seq, Y_std, wt, d_model=H_g, loss_mode=lm, fixed_m_df=4.5, l2_weight_decay=0.05, l2_lin_decay=0.02, np=np)

            _, g_ana = _eval(th)
            eps = 1e-6
            g_num = np.zeros_like(th)
            for k in range(n_par):
                tp, tm = th.copy(), th.copy()
                tp[k] += eps; tm[k] -= eps
                lp, _ = _eval(tp); lm_v, _ = _eval(tm)
                g_num[k] = (lp - lm_v) / (2.0 * eps)
            max_rel = float(np.max(np.abs(g_ana - g_num) / np.maximum(1.0, np.abs(g_num))))
            assert max_rel < 1e-6, f"Gradient mismatch ({topo}, {lm}): max_rel={max_rel}"
            grad_errs[f"{topo}__{lm}"] = max_rel

    # 2. SIMULATED fit + predict + input-lag gradient attribution for both GRU and Transformer
    seq_bundle = {"X_seq": X_seq, "M_seq": M_seq, "G_seq": G_seq, "seq_len": L_g, "gap_decay": 0.5}
    m_sim = rng.normal(0.0, 0.05, size=n_g)
    w_sim = np.exp(rng.normal(-1.8, 0.25, size=n_g))
    w_sim[0] = 0.0
    for topo in ("fs_causal_residual_gru", "fs_causal_residual_transformer"):
        mod = fit_sequence_residual_model(seq_bundle, m_sim, w_sim, topology=topo, hidden_dim=H_g, maxiter=25, np=np, sp_opt=sp_opt)
        pr = predict_sequence_residual_model(mod, seq_bundle, np=np)
        at = compute_sequence_input_gradient_attribution(mod, seq_bundle, feature_names=["s0", "s1", "s2"], np=np)
        assert np.all(np.isfinite(pr["pred_m"])) and np.all(np.isfinite(pr["pred_z"]))
        assert at["grad_m_seq"].shape == (n_g, L_g, d_g)

    # 3. Governance §3.5 & Suite 10C strict refusals
    for bad in (["is_TW", "ecb_ciss_monthly"], ["imf_gov_debt_gdp", "ecb_ciss_monthly"], ["home_credit_spread"], ["us_rdpi_12m_pct"]):
        try:
            validate_ai_candidate_pool(bad, pooled_cross_market=True, allow_suite10c_annual_imf=False)
            raise AssertionError(f"Expected refusal for {bad}")
        except LockViolationError:
            pass

    return {"status": "SIMULATED_SELF_TEST_PASSED", "grad_max_rel_err": grad_errs}


def main(argv=None):
    """CLI entry point supporting --self-test (SIMULATED), --dry-run (all-quadrant contract check), and --run-authorized (Tier 1 & h=1 on ledger-authorized quadrants only)."""
    parser = argparse.ArgumentParser(description="AI-designed feature-selected causal sequence model workspace (Tier 1 & h=1).")
    parser.add_argument("--repo-root", default=None)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--run-authorized", action="store_true")
    parser.add_argument("--pool", default="all_causal_shared", choices=["all_causal_shared", "non_price_shared", "us_sec_all_causal", "us_sec_non_price", "all_tracks"])
    parser.add_argument("--views", default=",".join(DEFAULT_VIEWS))
    parser.add_argument("--score-quadrants", default="authorized")
    parser.add_argument("--output-json", default=None)
    parser.add_argument("--max-workers", type=int, default=1)
    parser.add_argument("--inner-maxiter", type=int, default=60)
    parser.add_argument("--outer-maxiter", type=int, default=150)
    args = parser.parse_args(argv)

    if args.self_test:
        print(json.dumps(run_self_test(), indent=2, sort_keys=True))
        return 0

    root = find_repo_root(args.repo_root)
    paths = build_project_paths(root)
    views = tuple(v.strip() for v in args.views.split(",") if v.strip())
    for vk in views:
        if vk not in ALLOWED_VIEWS:
            raise ValueError(f"Refused: active project-wide scope (W6 Cell 37, Entry 305) restricts ai_fs_sequence_model strictly to {sorted(ALLOWED_VIEWS)}, got {vk!r} (h in {{12, 36, 60}} retired project-wide)")

    if args.pool == "all_tracks":
        if args.run_authorized and not args.dry_run:
            rep = run_all_tracks_suite(
                root,
                views=views,
                score_quadrants_arg=args.score_quadrants,
                inner_maxiter=int(args.inner_maxiter),
                outer_maxiter=int(args.outer_maxiter),
                max_workers=max(1, min(4, int(args.max_workers))),
                output_json=args.output_json,
            )
            print(json.dumps(rep, indent=2, sort_keys=True))
            return 0
        validated_by_track = {t_name: validate_ai_candidate_pool(t_cols, pooled_cross_market=t_pooled, allow_suite10c_annual_imf=False, enforce_no_prior_prices=t_npp, enforce_no_price_containing=t_npc) for t_name, t_cols, _t_mkt, t_pooled, t_npp, t_npc in TRACK_SPECS}
        cols = validated_by_track["pooled_all_causal_shared"]
    else:
        # The command-line pool name is the track name without the prefix `pooled_`.
        pool_map = {t_name.removeprefix("pooled_"): (t_cols, t_mkt, t_pooled, t_npp, t_npc) for t_name, t_cols, t_mkt, t_pooled, t_npp, t_npc in TRACK_SPECS}
        p_cols, p_mkt, p_pooled, p_npp, p_npc = pool_map[args.pool]
        cols = validate_ai_candidate_pool(
            p_cols, pooled_cross_market=p_pooled, allow_suite10c_annual_imf=False,
            enforce_no_prior_prices=p_npp, enforce_no_price_containing=p_npc,
        )
        if args.run_authorized and not args.dry_run:
            rep = evaluate_ai_model_across_authorized_quadrants(
                root, pool_columns=cols, views=views, score_quadrants_arg=args.score_quadrants,
                market_subset=p_mkt, pooled_cross_market=p_pooled,
                enforce_no_prior_prices=p_npp, enforce_no_price_containing=p_npc,
                inner_maxiter=int(args.inner_maxiter), outer_maxiter=int(args.outer_maxiter),
                output_json=args.output_json,
            )
            print(json.dumps(rep, indent=2, sort_keys=True))
            return 0

    ledger = inspect_authorized_open_quadrants(paths["processed_dir"] / "locks" / "opening_ledger.tsv")
    selected_q = parse_score_quadrants_arg(args.score_quadrants, ledger["authorized_open"])
    summary = {
        "schema_version": "ai_fs_sequence_model_workspace_v1",
        "model_id": MODEL_ID,
        "mode": "dry_run_isolated_ai_sequence_workspace_ready",
        "model_code_dir_rel": f"Final Project/AI-designed Investment Models/Data analysis/{MODEL_ID}",
        "model_preprocessed_dir_rel": f"Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/processed/model_preprocessed/{MODEL_ID}",
        "supported_quadrants_architected": list(SUPPORTED_QUADRANTS),
        "authorized_open_quadrants": ledger["authorized_open"],
        "closed_open_quadrants": ledger["closed_open"],
        "sealed_locked_test_quadrants": ledger["sealed_locked_test"],
        "selected_quadrants": selected_q,
        "selected_views": list(views),
        "excluded_horizons_by_student_order": ["h12", "h36", "h60"],
        "primary_flagship_architecture": "fs_causal_residual_gru",
        "comparable_architecture_ladder": list(MODEL_COMPLEXITY_RANK.keys()),
        "primary_scale_head": PRIMARY_SCALE_HEAD,
        "model_grading_cost_rule": MODEL_GRADING_COST_RULE,
        "collection_cost_excluded_from_model_grading": True,
        "pool_name": args.pool,
        "validated_candidate_pool": list(cols),
        "seq_len": DEFAULT_SEQ_LEN,
        "gap_decay": DEFAULT_GAP_DECAY,
        "hidden_dim": DEFAULT_HIDDEN_DIM,
        "max_selected_features": DEFAULT_MAX_SELECTED_FEATURES,
        "max_single_col_is_tw_auc": DEFAULT_MAX_SINGLE_COL_IS_TW_AUC,
        "locked_test_rows_read": 0,
        "post_2018_value_rows_read": 0,
        "trained_on_real_data": False,
    }
    assert_no_private_identifiers(summary)
    serialized = json.dumps(summary, indent=2, sort_keys=True)
    if HOME_LEAK_RE.search(serialized):
        raise RuntimeError("Privacy violation: detected personal /home/ path in AI model summary")
    print(serialized)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
