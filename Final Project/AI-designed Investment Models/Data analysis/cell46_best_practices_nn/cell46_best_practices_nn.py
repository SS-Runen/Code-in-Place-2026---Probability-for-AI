"""Isolated best-practices upgrade of the student's W6 Cell 46 Abnormal-Value Gated Neural Network (`Data analysis/cell46_best_practices_nn/`) combining ALL locked Stage 5 pre-processing rules, fold-internal anti-jurisdiction feature selection, non-parametric ECDF (`empirical_rank`) tail gating, exact Option 2A Student-t + Hurdle-LogNormal MLE optimization, and a compact residual-skip topology (`bp_fs_cell46_tanh_16`) alongside `bp_fs_cell46_tanh_128`, `bp_fs_gated_linear`, and `bp_fs_plain_ridge`.

Written on 2026-12-20 (Gemini 4 Neon in Google Antigravity) per student request to evaluate how the student's Cell 46 design performs when appropriate data pre-processing, feature selection, and best practices are applied across Tier 1 (h = 0) and Tier 2 (h = 1) strictly on open Q1_18 (<= 2018-12), isolated and locked-test-ready for future Stage 6 evaluation. Imports ONLY canonical read-only `Data pipeline/` shared modules (zero cross-model coupling); outputs route strictly to git-ignored `Data Downloads/Pipeline data/processed/model_preprocessed/cell46_best_practices_nn/`.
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
    _compute_binary_roc_auc_and_bss,
    _require_nonlinear_stack,
    score_option2a_predictions_both_scales,
)
from core.stage5_selective_smoothing_and_h2_confidence_diagnostics import (
    compute_fast_pit_coverages_50_90_95,
    compute_paired_comparison_with_confidence,
)
from stages.stage3_align import ALIGNED_TIER1_COLUMNS, ALIGNED_TIER2_COLUMNS, MACRO_PANEL_COLUMNS
from stages.stage3_evaluate import _estimate_fold_student_t_df, _month_to_int

MODEL_ID = "cell46_best_practices_nn"
PRIMARY_SCALE_HEAD = "het_locked_d4c_uses_lag1_w_in_scale_only"
DEFAULT_VIEWS = ("tier1", "h1")
ALLOWED_VIEWS = frozenset({"tier1", "h1"})
SUPPORTED_QUADRANTS = ("Q1_18", "Q3_18", "Q1_22", "Q3_22", "Q2_18", "Q4_18", "Q2_22", "Q4_22")
QUADRANT_CUTOFF_MONTH = {
    "Q1_18": "2018-12", "Q3_18": "2018-12", "Q2_18": "2018-12", "Q4_18": "2018-12",
    "Q1_22": "2022-12", "Q3_22": "2022-12", "Q2_22": "2022-12", "Q4_22": "2022-12",
}

MODEL_COMPLEXITY_RANK = {
    "bp_fs_plain_ridge": 1,
    "bp_fs_gated_linear": 2,
    "bp_fs_cell46_tanh_16": 3,
    "bp_fs_cell46_tanh_128": 4,
}
DEFAULT_TOPOLOGIES = (
    "bp_fs_plain_ridge",
    "bp_fs_gated_linear",
    "bp_fs_cell46_tanh_16",
    "bp_fs_cell46_tanh_128",
)
MODEL_GRADING_COST_RULE = "lexicographic_model_complexity_then_feature_count_excluding_collection_cost"

FORBIDDEN_PREDICTOR_COLS = frozenset({
    "is_TW", "is_tw", "jurisdiction_exchange", "home_economy_iso2",
    "sampling_stratum_id", "model_stratum_id_2018_hist", "model_stratum_id_2022_hist",
    "entity_id", "side", "train_cv_fold", "y_high", "y_low", "m_direction", "w_gap",
})
SINGLE_MARKET_FIRM_COLS = frozenset({
    "twse_div_yield_pct", "operating_margin", "roa", "roe", "gross_profitability",
    "ebitda_margin", "capex_to_assets", "debt_to_assets", "debt_ex_op_lease_to_assets_ex_rou",
    "net_debt_to_assets", "interest_coverage", "current_ratio", "cash_to_assets",
    "fcf_to_assets", "accruals_to_assets", "asset_turnover", "rd_to_assets",
    "asset_growth_12m", "revenue_growth_12m", "fcf_yield", "buyback_yield",
    "total_shareholder_yield", "real_2025_usd_public_float", "expected_volatility",
    "trailing_12m_8k_count",
})
SUITE10C_HIGH_FINGERPRINT_MACRO_COLS = frozenset({
    "imf_real_gdp_growth", "imf_gov_revenue_gdp", "imf_gov_balance_gdp",
    "imf_gov_debt_gdp", "imf_current_account_gdp", "imf_cpi_annual_pct",
    "imf_unemp_rate", "imf_gdp_per_capita_usd", "imf_gdp_per_capita_ppp",
    "imf_gdp_per_capita_yoy_pct", "home_credit_spread",
})

# Exact same 4 clean candidate pools as `ai_fs_sequence_model` for 100% apples-to-apples comparison
DEFAULT_ALL_CAUSAL_SHARED_POOL = (
    "lag1_w_gap", "lag1_m_direction", "real_2025_usd_mcap_fx", "real_2025_usd_dollar_volume",
    "book_to_market", "earnings_yield", "trailing_12m_div_yield", "share_issuance_12m",
    "ecb_ciss_monthly", "epu_global_index", "gpr_global_index", "wg_svar",
    "wg_baa_aaa_spread", "shiller_cape", "imf_pcps_energy_12m_pct", "home_m2_12m_pct",
    "home_yield_curve",
)
DEFAULT_NON_PRICE_SHARED_POOL = (
    "share_issuance_12m", "ecb_ciss_monthly", "epu_global_index", "gpr_global_index",
    "wg_baa_aaa_spread", "imf_pcps_energy_12m_pct", "home_m2_12m_pct", "home_yield_curve",
    "home_10y_yield", "home_cb_balance_sheet_12m_pct",
)
DEFAULT_US_SEC_ALL_CAUSAL_POOL = (
    "lag1_w_gap", "lag1_m_direction", "real_2025_usd_mcap_fx", "real_2025_usd_dollar_volume",
    "book_to_market", "earnings_yield", "trailing_12m_div_yield", "share_issuance_12m",
    "operating_margin", "roa", "roe", "gross_profitability", "capex_to_assets",
    "debt_ex_op_lease_to_assets_ex_rou", "cash_to_assets", "asset_growth_12m", "revenue_growth_12m",
    "ecb_ciss_monthly", "epu_global_index", "wg_baa_aaa_spread", "us_rdpi_12m_pct",
    "us_yield_curve_10y_3m",
)
DEFAULT_US_SEC_NON_PRICE_POOL = (
    "share_issuance_12m", "operating_margin", "roa", "roe", "gross_profitability",
    "capex_to_assets", "debt_ex_op_lease_to_assets_ex_rou", "cash_to_assets",
    "asset_growth_12m", "revenue_growth_12m", "ecb_ciss_monthly", "epu_global_index",
    "wg_baa_aaa_spread", "us_rdpi_12m_pct", "us_yield_curve_10y_3m",
)

# The ONE table of track specifications: `run_all_tracks_suite` (cross-validation) and `load_best_practices_training_inputs_of_authorized_quadrant` (frozen fit) both read it.
# Each tuple: (track_name, candidate pool, market_subset, pooled_cross_market, enforce_no_prior_prices, enforce_no_price_containing).
TRACK_SPECS = (
    ("pooled_non_price_shared", DEFAULT_NON_PRICE_SHARED_POOL, "ALL", True, True, True),
    ("pooled_all_causal_shared", DEFAULT_ALL_CAUSAL_SHARED_POOL, "ALL", True, False, False),
    ("us_sec_non_price", DEFAULT_US_SEC_NON_PRICE_POOL, "US", False, True, True),
    ("us_sec_all_causal", DEFAULT_US_SEC_ALL_CAUSAL_POOL, "US", False, False, False),
)
# Quadrants whose rows a frozen fit may train on (pre-cutoff rows of training companies); every other quadrant is refused before any file is opened.
FROZEN_FIT_TRAINING_QUADRANTS = ("Q1_18", "Q1_22")
VIEW_KEY_TO_TIER_AND_HORIZON = {"tier1": ("tier1", 0), "h1": ("tier2", 1)}

DEFAULT_TAU_P_GRID = (0.10, 0.20, 0.30)
DEFAULT_TAU_FRAC_GRID = (0.15, 0.30, 0.50)
DEFAULT_L2_GRID = (1e-2, 1e-1, 1.0)
DEFAULT_RIDGE_L2_GRID = (1.0, 10.0, 100.0, 500.0, 2000.0)
DEFAULT_MAX_SELECTED_FEATURES = 8
DEFAULT_MAX_SINGLE_COL_IS_TW_AUC = 0.70
DEFAULT_MIN_STEP_GAIN = 0.0005
IQR_TO_NORMAL_SIGMA = 1.3489795003920134
LOG_SCALE_L2_PRIOR = 1e-4
MAX_NN_ROWS_GUARD = 60_000
MAX_POOL_FEATURES_GUARD = 64


def compute_model_grading_cost_rank(topology, feature_count):
    """Returns lexicographic (model_complexity -> feature_count) parsimony rank excluding collection cost. Pure function."""
    topo = str(topology).strip()
    if topo not in MODEL_COMPLEXITY_RANK:
        raise ValueError(f"Unknown topology {topology!r}")
    c_rank = int(MODEL_COMPLEXITY_RANK[topo])
    f_cnt = max(1, int(feature_count))
    return {"topology": topo, "model_complexity_rank": c_rank, "feature_count": f_cnt, "cost_rank": float(c_rank), "n_families_slot": f_cnt, "lexicographic_key": [c_rank, f_cnt], "collection_cost_included": False, "rule": MODEL_GRADING_COST_RULE}


def validate_bp_candidate_pool(feature_columns, *, pooled_cross_market=True, enforce_no_prior_prices=False, enforce_no_price_containing=False):
    """Validates candidate pool strictly against Governance §3.5, Suite 10C purity, D2 yield curve, and US accounting-identity bans. Pure function."""
    cols = [str(c).strip() for c in feature_columns if str(c).strip()]
    if not cols or len(set(cols)) != len(cols) or len(cols) > MAX_POOL_FEATURES_GUARD:
        raise ValueError("Invalid candidate pool size or duplicates")
    common_schema = set(ALIGNED_TIER1_COLUMNS) & set(ALIGNED_TIER2_COLUMNS)
    for col in cols:
        if col in FORBIDDEN_PREDICTOR_COLS or col in NON_FEATURE_ALIGNED_COLS:
            raise LockViolationError(f"Refused: forbidden predictor {col!r}")
        if col in CATEGORICAL_CODE_COLS or col not in common_schema:
            raise ValueError(f"Refused: invalid/non-common column {col!r}")
        if pooled_cross_market and (col in SINGLE_ECONOMY_MACRO_COLS or col in SINGLE_MARKET_FIRM_COLS):
            raise LockViolationError(f"Refused: single-market column {col!r} in pooled mode")
        if pooled_cross_market and col in SUITE10C_HIGH_FINGERPRINT_MACRO_COLS:
            raise LockViolationError(f"Refused: Suite 10C high-fingerprint column {col!r} banned in best-practices pooled mode")
        if enforce_no_prior_prices and col in PRIOR_PRICE_LAG_COLS:
            raise ValueError(f"Refused: prior-price lag {col!r}")
        if enforce_no_price_containing and col in PRICE_CONTAINING_COLS:
            raise ValueError(f"Refused: price-containing column {col!r}")
    cset = set(cols)
    if H4_SENSITIVITY_ONLY_COLS.intersection(cset) and {"home_10y_yield", "home_yield_curve"}.issubset(cset):
        raise ValueError("Refused: D2 yield-curve collinearity violation")
    if {"debt_to_assets", "cash_to_assets", "net_debt_to_assets"}.issubset(cset):
        raise ValueError("Refused: exact US accounting-identity collinearity triple (net_debt = debt - cash)")
    return tuple(cols)


def _sigmoid_stable(x, np):
    xc = np.clip(x, -40.0, 40.0)
    return 1.0 / (1.0 + np.exp(-xc))


def multipliers_from_alpha(alpha, *, max_multiplier=5.0, np=None):
    if np is None:
        np, _, _, _ = _require_scientific_stack()
    a = np.asarray(alpha, dtype=np.float64).ravel()
    sig = _sigmoid_stable(a, np)
    span = float(max_multiplier) - 1.0
    return 1.0 + span * sig, span * sig * (1.0 - sig)


def compute_empirical_rank_gate_mask(X_tail, obs_mask, *, tau_p=0.20, tau_frac=0.30, train_sorted_cols, np=None):
    """Computes non-parametric two-sided ECDF tail probabilities strictly from training-fold reference quantiles (`empirical_rank`). Pure function."""
    if np is None:
        np, _, _, _ = _require_scientific_stack()
    X_a = np.asarray(X_tail, dtype=np.float64)
    M_a = np.asarray(obs_mask, dtype=bool)
    n, d = X_a.shape
    p_tail = np.ones((n, d), dtype=np.float64)
    for j in range(d):
        ref = np.asarray(train_sorted_cols[j], dtype=np.float64)
        if ref.size < 2:
            continue
        cm = M_a[:, j]
        if not np.any(cm):
            continue
        xv = X_a[cm, j]
        left = np.searchsorted(ref, xv, side="left")
        right = np.searchsorted(ref, xv, side="right")
        cdf = (0.5 * (left + right)) / float(ref.size)
        p_tail[cm, j] = np.clip(2.0 * np.minimum(cdf, 1.0 - cdf), 0.0, 1.0)
    is_abn = M_a & (p_tail < float(tau_p))
    obs_cnt = np.sum(M_a, axis=1)
    abn_cnt = np.sum(is_abn, axis=1)
    abn_prop = np.where(obs_cnt > 0, abn_cnt / np.maximum(obs_cnt, 1), 0.0)
    trig = (obs_cnt > 0) & (abn_prop >= float(tau_frac) - 1e-12)
    return {
        "p_tail": p_tail, "is_abnormal": is_abn, "abnormal_proportion": abn_prop,
        "row_triggered": trig, "active_boost_mask": (trig[:, None] & is_abn).astype(np.float64),
        "trigger_rate": float(np.mean(trig)) if trig.size else 0.0,
    }


def _unpack_bp_params(theta, *, d_metrics, d_flags, hidden_dim, topology):
    d_in = int(d_metrics + d_flags)
    idx = 0
    alpha = theta[idx : idx + d_metrics]; idx += d_metrics
    if topology == "bp_fs_gated_linear":
        W_lin = theta[idx : idx + d_in * 2].reshape(d_in, 2); idx += d_in * 2
        b_lin = theta[idx : idx + 2]; idx += 2
        wm = {"W_lin": W_lin, "b_lin": b_lin}
    elif topology == "bp_fs_cell46_tanh_16":
        W_lin = theta[idx : idx + d_in * 2].reshape(d_in, 2); idx += d_in * 2
        b_lin = theta[idx : idx + 2]; idx += 2
        W_h = theta[idx : idx + d_in * hidden_dim].reshape(d_in, hidden_dim); idx += d_in * hidden_dim
        b_h = theta[idx : idx + hidden_dim]; idx += hidden_dim
        W_out = theta[idx : idx + hidden_dim * 2].reshape(hidden_dim, 2); idx += hidden_dim * 2
        wm = {"W_lin": W_lin, "b_lin": b_lin, "W_h": W_h, "b_h": b_h, "W_out": W_out}
    elif topology == "bp_fs_cell46_tanh_128":
        W_h = theta[idx : idx + d_in * hidden_dim].reshape(d_in, hidden_dim); idx += d_in * hidden_dim
        b_h = theta[idx : idx + hidden_dim]; idx += hidden_dim
        W_out = theta[idx : idx + hidden_dim * 2].reshape(hidden_dim, 2); idx += hidden_dim * 2
        b_out = theta[idx : idx + 2]; idx += 2
        wm = {"W_h": W_h, "b_h": b_h, "W_out": W_out, "b_out": b_out}
    else:
        raise ValueError(f"Unknown best-practices topology {topology!r}")
    wm["log_s_m"] = float(theta[idx])
    wm["log_s_z"] = float(theta[idx + 1])
    idx += 2
    return alpha, wm, idx


def _forward_bp(theta, X_metrics, X_flags, boost, *, hidden_dim, topology, max_multiplier, np):
    _, d_metrics = X_metrics.shape
    d_flags = int(X_flags.shape[1]) if X_flags is not None and X_flags.size else 0
    alpha, wm, _ = _unpack_bp_params(theta, d_metrics=d_metrics, d_flags=d_flags, hidden_dim=hidden_dim, topology=topology)
    mult, dmult_da = multipliers_from_alpha(alpha, max_multiplier=max_multiplier, np=np)
    eff_mult = 1.0 + (mult[None, :] - 1.0) * boost
    X_g = X_metrics * eff_mult
    X_in = np.concatenate([X_g, X_flags], axis=1) if d_flags > 0 else X_g
    if topology == "bp_fs_gated_linear":
        return X_in @ wm["W_lin"] + wm["b_lin"][None, :], {"X_in": X_in, "H": None, "mult": mult, "dmult_da": dmult_da, "eff_mult": eff_mult}, wm
    H = np.tanh(X_in @ wm["W_h"] + wm["b_h"][None, :])
    if topology == "bp_fs_cell46_tanh_16":
        Y_hat = X_in @ wm["W_lin"] + wm["b_lin"][None, :] + H @ wm["W_out"]
    else:
        Y_hat = H @ wm["W_out"] + wm["b_out"][None, :]
    return Y_hat, {"X_in": X_in, "H": H, "mult": mult, "dmult_da": dmult_da, "eff_mult": eff_mult}, wm


def bp_mle_loss_and_grad(theta, X_metrics, X_flags, boost, Y_std, target_weights, *, hidden_dim=16, topology="bp_fs_cell46_tanh_16", fixed_m_df=5.0, l2_weight_decay=0.1, l2_lin_decay=0.01, l2_mult_penalty=0.01, max_multiplier=5.0, np=None):
    """Exact regularized Option 2A Student-t(m) + LogNormal(z=ln w) NLL and analytical gradient for all best-practices gated NN topologies. Pure function."""
    if np is None:
        np, _, _, _ = _require_scientific_stack()
    _, d_metrics = X_metrics.shape
    Y_hat, cache, wm = _forward_bp(theta, X_metrics, X_flags, boost, hidden_dim=hidden_dim, topology=topology, max_multiplier=max_multiplier, np=np)
    err = Y_hat - Y_std
    w_t = np.asarray(target_weights, dtype=np.float64)
    nu = float(fixed_m_df)
    ls_m, ls_z = float(wm["log_s_m"]), float(wm["log_s_z"])
    sm2, sz2 = math.exp(2.0 * ls_m), math.exp(2.0 * ls_z)
    rm, rz = err[:, 0], err[:, 1]
    wm_v, wz_v = w_t[:, 0], w_t[:, 1]
    rm2, rz2 = rm * rm, rz * rz
    den = nu * sm2 + rm2
    data_loss = float(np.sum(wm_v * (ls_m + 0.5 * (nu + 1.0) * np.log(1.0 + rm2 / (nu * sm2))))) + float(np.sum(wz_v * (ls_z + 0.5 * rz2 / sz2))) + float(LOG_SCALE_L2_PRIOR) * (ls_m * ls_m + ls_z * ls_z)
    dY = np.column_stack([wm_v * ((nu + 1.0) * rm / den), wz_v * (rz / sz2)])
    d_ls = np.array([
        float(np.sum(wm_v * (1.0 - ((nu + 1.0) * rm2) / den))) + 2.0 * float(LOG_SCALE_L2_PRIOR) * ls_m,
        float(np.sum(wz_v * (1.0 - rz2 / sz2))) + 2.0 * float(LOG_SCALE_L2_PRIOR) * ls_z,
    ], dtype=np.float64)
    reg_loss = float(l2_mult_penalty) * float(np.sum((cache["mult"] - 1.0) ** 2))
    dmult_reg = 2.0 * float(l2_mult_penalty) * (cache["mult"] - 1.0)

    if topology == "bp_fs_gated_linear":
        W_lin = wm["W_lin"]
        reg_loss += 0.5 * float(l2_weight_decay) * float(np.sum(W_lin * W_lin))
        dW_lin = cache["X_in"].T @ dY + float(l2_weight_decay) * W_lin
        db_lin = np.sum(dY, axis=0)
        dX_in = dY @ W_lin.T
        dalpha = (np.sum(dX_in[:, :d_metrics] * boost * X_metrics, axis=0) + dmult_reg) * cache["dmult_da"]
        return float(data_loss + reg_loss), np.concatenate([dalpha.ravel(), dW_lin.ravel(), db_lin.ravel(), d_ls]).astype(np.float64)

    H, W_h, W_out = cache["H"], wm["W_h"], wm["W_out"]
    reg_loss += 0.5 * float(l2_weight_decay) * (float(np.sum(W_h * W_h)) + float(np.sum(W_out * W_out)))
    dW_out = H.T @ dY + float(l2_weight_decay) * W_out
    dZ = (dY @ W_out.T) * (1.0 - H * H)
    dW_h = cache["X_in"].T @ dZ + float(l2_weight_decay) * W_h
    db_h = np.sum(dZ, axis=0)
    dX_in = dZ @ W_h.T
    if topology == "bp_fs_cell46_tanh_16":
        W_lin = wm["W_lin"]
        reg_loss += 0.5 * float(l2_lin_decay) * float(np.sum(W_lin * W_lin))
        dW_lin = cache["X_in"].T @ dY + float(l2_lin_decay) * W_lin
        db_lin = np.sum(dY, axis=0)
        dX_in = dX_in + dY @ W_lin.T
        dalpha = (np.sum(dX_in[:, :d_metrics] * boost * X_metrics, axis=0) + dmult_reg) * cache["dmult_da"]
        return float(data_loss + reg_loss), np.concatenate([dalpha.ravel(), dW_lin.ravel(), db_lin.ravel(), dW_h.ravel(), db_h.ravel(), dW_out.ravel(), d_ls]).astype(np.float64)
    db_out = np.sum(dY, axis=0)
    dalpha = (np.sum(dX_in[:, :d_metrics] * boost * X_metrics, axis=0) + dmult_reg) * cache["dmult_da"]
    return float(data_loss + reg_loss), np.concatenate([dalpha.ravel(), dW_h.ravel(), db_h.ravel(), dW_out.ravel(), db_out.ravel(), d_ls]).astype(np.float64)


def fit_bp_gated_model(X_metrics_tr, obs_mask_tr, m_tr, w_tr, *, X_tail_tr, X_flags_tr=None, ne_skip_tr=None, topology="bp_fs_cell46_tanh_16", tau_p=0.20, tau_frac=0.30, fixed_m_df=5.0, l2_weight_decay=0.1, l2_lin_decay=0.01, l2_mult_penalty=0.01, ne_skip_ridge=10.0, max_multiplier=5.0, maxiter=150, hidden_dim_override=None, seed=20261220, np=None, sp_opt=None):
    """Fits one best-practices abnormal-gated model via L-BFGS-B on exact Option 2A MLE with non-parametric ECDF (`empirical_rank`) tails and NL-H2 linear-skip. Pure function."""
    if np is None or sp_opt is None:
        np, _, sp_opt, _ = _require_scientific_stack()
    X_m = np.asarray(X_metrics_tr, dtype=np.float64)
    M_m = np.asarray(obs_mask_tr, dtype=bool)
    X_t = np.asarray(X_tail_tr, dtype=np.float64)
    n, d_metrics = X_m.shape
    X_f = np.zeros((n, 0), dtype=np.float64) if X_flags_tr is None else np.asarray(X_flags_tr, dtype=np.float64)
    d_flags = int(X_f.shape[1])
    m_a = np.asarray(m_tr, dtype=np.float64).ravel()
    w_a = np.asarray(w_tr, dtype=np.float64).ravel()
    pos_m = np.isfinite(w_a) & (w_a > 0.0)
    z_a = np.where(pos_m, np.log(np.where(pos_m, w_a, 1.0)), 0.0)
    mu_m, sd_m = float(np.mean(m_a)), max(float(np.std(m_a)), 1e-6)
    mu_z, sd_z = float(np.mean(z_a[pos_m])), max(float(np.std(z_a[pos_m])), 1e-6)
    Y_std = np.column_stack([(m_a - mu_m) / sd_m, np.where(pos_m, (z_a - mu_z) / sd_z, 0.0)])
    target_w = np.column_stack([np.full(n, 1.0 / max(n, 1)), np.where(pos_m, 1.0 / max(int(np.sum(pos_m)), 1), 0.0)])

    sorted_cols = [np.sort(X_t[M_m[:, j], j]) for j in range(d_metrics)]
    gate_tr = compute_empirical_rank_gate_mask(X_t, M_m, tau_p=tau_p, tau_frac=tau_frac, train_sorted_cols=sorted_cols, np=np)

    hidden_dim = int(hidden_dim_override) if hidden_dim_override is not None else (16 if topology == "bp_fs_cell46_tanh_16" else (128 if topology == "bp_fs_cell46_tanh_128" else 0))
    rng = np.random.default_rng(int(seed))
    d_in = d_metrics + d_flags
    alpha0 = np.full(d_metrics, -2.5, dtype=np.float64)
    if topology == "bp_fs_gated_linear":
        th_nn = np.concatenate([alpha0, rng.normal(0.0, math.sqrt(1.0 / max(d_in, 1)) * 0.1, size=d_in * 2), np.zeros(2)])
    elif topology == "bp_fs_cell46_tanh_16":
        th_nn = np.concatenate([alpha0, np.zeros(d_in * 2), np.zeros(2), rng.normal(0.0, math.sqrt(1.0 / max(d_in, 1)) * 0.4, size=d_in * hidden_dim), np.zeros(hidden_dim), rng.normal(0.0, 0.05, size=hidden_dim * 2)])
    else:
        th_nn = np.concatenate([alpha0, rng.normal(0.0, math.sqrt(1.0 / max(d_in, 1)), size=d_in * hidden_dim), np.zeros(hidden_dim), rng.normal(0.0, math.sqrt(1.0 / max(hidden_dim, 1)) * 0.1, size=hidden_dim * 2), np.zeros(2)])
    n_nn = int(th_nn.size)
    th0 = np.concatenate([th_nn, np.zeros(2)])
    bounds = [(None, None)] * n_nn + [(-5.0, 5.0), (-5.0, 5.0)]

    def _obj(th):
        return bp_mle_loss_and_grad(
            th, X_m, X_f, gate_tr["active_boost_mask"], Y_std, target_w,
            hidden_dim=hidden_dim, topology=topology, fixed_m_df=fixed_m_df,
            l2_weight_decay=l2_weight_decay, l2_lin_decay=l2_lin_decay,
            l2_mult_penalty=l2_mult_penalty, max_multiplier=max_multiplier, np=np,
        )

    opt = sp_opt.minimize(_obj, th0, method="L-BFGS-B", jac=True, bounds=bounds, options={"maxiter": int(maxiter), "ftol": 1e-9})
    th_hat = np.asarray(opt.x, dtype=np.float64)
    Y_tr_s, _, _ = _forward_bp(th_hat, X_m, X_f, gate_tr["active_boost_mask"], hidden_dim=hidden_dim, topology=topology, max_multiplier=max_multiplier, np=np)
    pm_tr = mu_m + sd_m * Y_tr_s[:, 0]
    pz_tr = mu_z + sd_z * Y_tr_s[:, 1]
    bnm, bnz = 0.0, 0.0
    if ne_skip_tr is not None:
        ne_a = np.where(np.isfinite(ne_skip_tr), np.asarray(ne_skip_tr, dtype=np.float64).ravel(), 0.0)
        dm = float(np.sum(ne_a * ne_a)) + float(ne_skip_ridge)
        if dm > 1e-12:
            bnm = float(np.sum(ne_a * (m_a - pm_tr)) / dm)
        nep = ne_a[pos_m]
        dz = float(np.sum(nep * nep)) + float(ne_skip_ridge)
        if dz > 1e-12:
            bnz = float(np.sum(nep * (z_a[pos_m] - pz_tr[pos_m])) / dz)
    a_hat, _, _ = _unpack_bp_params(th_hat, d_metrics=d_metrics, d_flags=d_flags, hidden_dim=hidden_dim, topology=topology)
    l_mult, _ = multipliers_from_alpha(a_hat, max_multiplier=max_multiplier, np=np)
    return {
        "theta": th_hat, "d_metrics": int(d_metrics), "d_flags": int(d_flags),
        "hidden_dim": int(hidden_dim), "topology": str(topology), "tau_p": float(tau_p), "tau_frac": float(tau_frac),
        "max_multiplier": float(max_multiplier), "l2_weight_decay": float(l2_weight_decay),
        "mu_m": mu_m, "sd_m": sd_m, "mu_z": mu_z, "sd_z": sd_z,
        "beta_ne_m": bnm, "beta_ne_z": bnz, "train_sorted_cols": sorted_cols,
        "learned_multipliers": l_mult, "n_params": int(th_hat.size), "optimizer_success": bool(opt.success),
    }


def predict_bp_gated_model(model, X_metrics, obs_mask, *, X_tail, X_flags=None, ne_skip=None, pred_z_clip=(-20.0, 20.0), np=None):
    if np is None:
        np, _, _, _ = _require_scientific_stack()
    X_m = np.asarray(X_metrics, dtype=np.float64)
    M_m = np.asarray(obs_mask, dtype=bool)
    X_f = np.zeros((X_m.shape[0], 0), dtype=np.float64) if X_flags is None else np.asarray(X_flags, dtype=np.float64)
    gate = compute_empirical_rank_gate_mask(X_tail, M_m, tau_p=model["tau_p"], tau_frac=model["tau_frac"], train_sorted_cols=model["train_sorted_cols"], np=np)
    Ys, cache, wm = _forward_bp(model["theta"], X_m, X_f, gate["active_boost_mask"], hidden_dim=model["hidden_dim"], topology=model["topology"], max_multiplier=model["max_multiplier"], np=np)
    pm = model["mu_m"] + model["sd_m"] * Ys[:, 0]
    pz = model["mu_z"] + model["sd_z"] * Ys[:, 1]
    if ne_skip is not None:
        nea = np.where(np.isfinite(ne_skip), np.asarray(ne_skip, dtype=np.float64).ravel(), 0.0)
        pm = pm + model["beta_ne_m"] * nea
        pz = pz + model["beta_ne_z"] * nea
    if pred_z_clip is not None:
        pz = np.clip(pz, float(pred_z_clip[0]), float(pred_z_clip[1]))
    return {"pred_m": pm, "pred_z": pz, "gate": gate, "cache": cache, "w_map": wm}


def compute_bp_input_gradients(model, X_metrics, obs_mask, *, X_tail, feature_names, X_flags=None, np=None):
    if np is None:
        np, _, _, _ = _require_scientific_stack()
    pr = predict_bp_gated_model(model, X_metrics, obs_mask, X_tail=X_tail, X_flags=X_flags, pred_z_clip=None, np=np)
    em, wm, d_m = pr["cache"]["eff_mult"], pr["w_map"], model["d_metrics"]
    nr = em.shape[0]
    grads = {}
    if model["topology"] == "bp_fs_gated_linear":
        W = wm["W_lin"]
        for k, nm, sc in ((0, "m", model["sd_m"]), (1, "z", model["sd_z"])):
            grads[nm] = np.broadcast_to((sc * W[:, k])[None, :], (nr, W.shape[0]))[:, :d_m] * em
    else:
        H, W_h, W_out = pr["cache"]["H"], wm["W_h"], wm["W_out"]
        td = 1.0 - H * H
        for k, nm, sc in ((0, "m", model["sd_m"]), (1, "z", model["sd_z"])):
            dX_in = (sc * td * W_out[:, k][None, :]) @ W_h.T
            if model["topology"] == "bp_fs_cell46_tanh_16":
                dX_in = dX_in + np.broadcast_to((sc * wm["W_lin"][:, k])[None, :], (nr, wm["W_lin"].shape[0]))
            grads[nm] = dX_in[:, :d_m] * em
    out = sorted([{"feature": fn, "mean_learned_multiplier": float(model["learned_multipliers"][j]), "mean_abs_grad_m": float(np.mean(np.abs(grads["m"][:, j]))), "mean_abs_grad_ln_w": float(np.mean(np.abs(grads["z"][:, j])))} for j, fn in enumerate(feature_names)], key=lambda d: -(d["mean_abs_grad_m"] + d["mean_abs_grad_ln_w"]))
    return out


def _robust_pre_z(raw_tr, raw_te, obs_tr, obs_te, np):
    zt, ze = np.zeros(raw_tr.shape[0]), np.zeros(raw_te.shape[0])
    if int(np.sum(obs_tr)) < 2:
        return zt, ze
    vals = raw_tr[obs_tr]
    med = float(np.median(vals))
    q25, q75 = np.percentile(vals, [25.0, 75.0])
    sc = float(q75 - q25) / float(IQR_TO_NORMAL_SIGMA)
    if not (math.isfinite(sc) and sc > 1e-12):
        sc = float(np.std(vals))
    if not (math.isfinite(sc) and sc > 1e-12):
        sc = 1.0
    zt[obs_tr] = (vals - med) / sc
    if np.any(obs_te):
        ze[obs_te] = (raw_te[obs_te] - med) / sc
    return zt, ze


def _fit_predict_ridge_core(X_tr, m_tr, w_tr, X_te, *, ne_skip_tr=None, ne_skip_te=None, l2_lambda=10.0, ne_skip_ridge=10.0, np=None):
    X_a, X_e = np.asarray(X_tr, dtype=np.float64), np.asarray(X_te, dtype=np.float64)
    m_a, w_a = np.asarray(m_tr, dtype=np.float64).ravel(), np.asarray(w_tr, dtype=np.float64).ravel()
    p = X_a.shape[1]
    pos_m = np.isfinite(w_a) & (w_a > 0.0)
    z_a = np.where(pos_m, np.log(np.where(pos_m, w_a, 1.0)), 0.0)

    def _s(Xm, yv):
        mx, my = np.mean(Xm, axis=0), float(np.mean(yv))
        if p == 0:
            return my, np.zeros(0), mx
        Xc = Xm - mx[None, :]
        return my, np.linalg.solve(Xc.T @ Xc + float(l2_lambda) * np.eye(p), Xc.T @ (yv - my)), mx

    mm, bm, mxm = _s(X_a, m_a)
    mz, bz, mxz = _s(X_a[pos_m], z_a[pos_m])
    pmt, pzt = mm + (X_a - mxm[None, :]) @ bm, mz + (X_a - mxz[None, :]) @ bz
    pme, pze = mm + (X_e - mxm[None, :]) @ bm, mz + (X_e - mxz[None, :]) @ bz
    if ne_skip_tr is not None:
        ntr = np.where(np.isfinite(ne_skip_tr), np.asarray(ne_skip_tr, dtype=np.float64).ravel(), 0.0)
        nte = np.where(np.isfinite(ne_skip_te), np.asarray(ne_skip_te, dtype=np.float64).ravel(), 0.0) if ne_skip_te is not None else np.zeros(X_e.shape[0])
        dm = float(np.sum(ntr * ntr)) + float(ne_skip_ridge)
        bnm = float(np.sum(ntr * (m_a - pmt)) / dm) if dm > 1e-12 else 0.0
        npv = ntr[pos_m]
        dz = float(np.sum(npv * npv)) + float(ne_skip_ridge)
        bnz = float(np.sum(npv * (z_a[pos_m] - pzt[pos_m])) / dz) if dz > 1e-12 else 0.0
        pmt += bnm * ntr; pzt += bnz * ntr; pme += bnm * nte; pze += bnz * nte
    return {"pred_m_tr": pmt, "pred_z_tr": np.clip(pzt, -20.0, 20.0), "pred_m_te": pme, "pred_z_te": np.clip(pze, -20.0, 20.0), "n_params": int(2 * p + 2)}


def prepare_locked_pool_blocks_with_tail_z(pool_columns, tr_rows, te_rows, *, win_prep, global_series_by_col, cutoff_month="2018-12", exclude_min_int=None, exclude_max_int=None, exclude_month_ints=None, pooled_cross_market=True, enforce_no_prior_prices=False, enforce_no_price_containing=False, max_miss_is_tw_abs_r=0.30, np=None, sp_stats=None):
    """Applies ALL locked Stage 5 transforms fold-internally per feature block, returning both locked values and pre-softsign tail z-scores for non-parametric ECDF gating. Pure function."""
    if np is None or sp_stats is None:
        np, sp_stats, _, _ = _require_scientific_stack()
    cols = validate_bp_candidate_pool(pool_columns, pooled_cross_market=pooled_cross_market, enforce_no_prior_prices=enforce_no_prior_prices, enforce_no_price_containing=enforce_no_price_containing)
    n_tr, n_te = len(tr_rows), len(te_rows)
    all_rows = list(tr_rows) + list(te_rows)
    tr_i, te_i = np.arange(0, n_tr, dtype=np.int64), np.arange(n_tr, n_tr + n_te, dtype=np.int64)
    is_tw_all = np.array([1.0 if str(r.get("jurisdiction_exchange") or "") == "TW" else 0.0 for r in all_rows], dtype=np.float64)
    is_tw_tr = is_tw_all[:n_tr]
    macro_set = set(MACRO_PANEL_COLUMNS) - NON_FEATURE_ALIGNED_COLS
    c_int = _month_to_int(cutoff_month)
    ex_set = set(exclude_month_ints) if exclude_month_ints is not None else None

    def _safe_miss(o_tr):
        mr = float(1.0 - np.mean(o_tr))
        if mr <= 0.0 or mr >= 1.0:
            return False
        if not pooled_cross_market or float(np.std(is_tw_tr)) < 1e-12:
            return True
        mf = (~o_tr).astype(np.float64)
        return float(np.std(mf)) >= 1e-12 and abs(float(np.corrcoef(mf, is_tw_tr)[0, 1])) < float(max_miss_is_tw_abs_r)

    blocks = {}
    for col in cols:
        raw_tr = np.array([v if (v := _parse_float_opt(r.get(col))) is not None else math.nan for r in tr_rows], dtype=np.float64)
        raw_te = np.array([v if (v := _parse_float_opt(r.get(col))) is not None else math.nan for r in te_rows], dtype=np.float64)
        if col == "earnings_yield":
            ey_all = np.concatenate([raw_tr, raw_te])
            h2 = _build_h2_with_extended_h3("piecewise_centered", "robust_softsign", tr_i, te_i, ey_all, is_tw_all, all_rows, np, sp_stats)
            if h2.get("status") == "insufficient_negative_ey":
                h2 = _build_h2_with_extended_h3("symmetric_censored", "robust_softsign", tr_i, te_i, ey_all, is_tw_all, all_rows, np, sp_stats)
            if h2.get("status") != "ok":
                continue
            ep_tr, ep_te = h2["X_tr"][:, 0].astype(np.float64), h2["X_te"][:, 0].astype(np.float64)
            o_tr, o_te = np.isfinite(raw_tr) & (raw_tr > 0.0), np.isfinite(raw_te) & (raw_te > 0.0)
            if int(np.sum(o_tr)) >= 2:
                mu, sd = float(np.mean(ep_tr[o_tr])), max(float(np.std(ep_tr[o_tr])), 1e-12)
                etr, ete = np.where(o_tr, (ep_tr - mu) / sd, 0.0), np.where(o_te, (ep_te - mu) / sd, 0.0)
            else:
                etr, ete = np.zeros(n_tr), np.zeros(n_te)
            tzt, tze = _robust_pre_z(raw_tr, raw_te, o_tr, o_te, np)
            blocks[col] = {
                "m_tr": etr, "m_te": ete, "tz_tr": tzt, "tz_te": tze, "obs_tr": o_tr, "obs_te": o_te,
                "f_tr": h2["X_tr"][:, 1:2].astype(np.float64), "f_te": h2["X_te"][:, 1:2].astype(np.float64),
                "X_tr": np.column_stack([etr, h2["X_tr"][:, 1].astype(np.float64)]),
                "X_te": np.column_stack([ete, h2["X_te"][:, 1].astype(np.float64)]),
                "ne_skip_tr": h2["X_tr"][:, 2].astype(np.float64) if h2["X_tr"].shape[1] >= 3 else np.zeros(n_tr),
                "ne_skip_te": h2["X_te"][:, 2].astype(np.float64) if h2["X_te"].shape[1] >= 3 else np.zeros(n_te),
            }
            continue
        if col in LOG10_POSITIVE_SCALE_COLS:
            o_tr, o_te = np.isfinite(raw_tr) & (raw_tr > 0.0), np.isfinite(raw_te) & (raw_te > 0.0)
            trs, tes = np.zeros(n_tr), np.zeros(n_te)
            if int(np.sum(o_tr)) >= 2:
                lv = np.log10(raw_tr[o_tr]); mu, sd = float(np.mean(lv)), max(float(np.std(lv)), 1e-12)
                trs[o_tr] = (lv - mu) / sd
                if np.any(o_te):
                    tes[o_te] = (np.log10(raw_te[o_te]) - mu) / sd
            tzt, tze = trs.copy(), tes.copy()
        elif col in macro_set:
            if col in GLOBAL_MACRO_COLS:
                zt, ze = _compute_global_w5_z_pair(global_series_by_col.get(col, []), raw_tr, raw_te, cutoff_int=c_int, exclude_min_int=exclude_min_int, exclude_max_int=exclude_max_int, exclude_set=ex_set, np=np)
                if zt is None or ze is None:
                    continue
            else:
                w5 = win_prep.get("fixed_by_rule", {}).get(LOCKED_WINDOW, {})
                zt, ze = np.full(n_tr, math.nan), np.full(n_te, math.nan)
                for i, r in enumerate(tr_rows):
                    if math.isfinite(raw_tr[i]):
                        sp = w5.get(str(r.get("home_economy_iso2") or r.get("jurisdiction_exchange") or "").strip(), {}).get(col)
                        if sp is not None:
                            zt[i] = (raw_tr[i] - float(sp[0])) / (float(sp[1]) if float(sp[1]) > 1e-12 else 1.0)
                for i, r in enumerate(te_rows):
                    if math.isfinite(raw_te[i]):
                        sp = w5.get(str(r.get("home_economy_iso2") or r.get("jurisdiction_exchange") or "").strip(), {}).get(col)
                        if sp is not None:
                            ze[i] = (raw_te[i] - float(sp[0])) / (float(sp[1]) if float(sp[1]) > 1e-12 else 1.0)
            o_tr, o_te = np.isfinite(zt), np.isfinite(ze)
            if int(np.sum(o_tr)) < 5:
                continue
            tzt, tze = np.where(o_tr, zt, 0.0), np.where(o_te, ze, 0.0)
            trs, tes = np.zeros(n_tr), np.zeros(n_te)
            if col in OPTION_MA_LOCKED_MACRO_SMOOTH_COLS:
                tfr = [tr_rows[i] for i in range(n_tr) if o_tr[i]]
                tfe = [te_rows[i] for i in range(n_te) if o_te[i]]
                res = apply_extended_hazard3_transform("robust_softsign", zt[o_tr], ze[o_te] if np.any(o_te) else zt[o_tr][:1], tfr, tfe if tfe else tfr[:1], np, sp_stats)
                if res.get("status") != "ok":
                    continue
                trs[o_tr] = np.asarray(res["X_tr"], dtype=np.float64).ravel()
                if np.any(o_te):
                    tes[o_te] = np.asarray(res["X_te"], dtype=np.float64).ravel()
            else:
                trs[o_tr] = zt[o_tr]; tes[o_te] = ze[o_te]
        else:
            o_tr, o_te = np.isfinite(raw_tr), np.isfinite(raw_te)
            if int(np.sum(o_tr)) < 5:
                continue
            tzt, tze = _robust_pre_z(raw_tr, raw_te, o_tr, o_te, np)
            tfr = [tr_rows[i] for i in range(n_tr) if o_tr[i]]
            tfe = [te_rows[i] for i in range(n_te) if o_te[i]]
            res = apply_extended_hazard3_transform("robust_softsign", raw_tr[o_tr], raw_te[o_te] if np.any(o_te) else raw_tr[o_tr][:1], tfr, tfe if tfe else tfr[:1], np, sp_stats)
            if res.get("status") != "ok":
                continue
            trs, tes = np.zeros(n_tr), np.zeros(n_te)
            trs[o_tr] = np.asarray(res["X_tr"], dtype=np.float64).ravel()
            if np.any(o_te):
                tes[o_te] = np.asarray(res["X_te"], dtype=np.float64).ravel()
        sm = _safe_miss(o_tr)
        f_tr = (~o_tr).astype(np.float64).reshape(-1, 1) if sm else np.zeros((n_tr, 0))
        f_te = (~o_te).astype(np.float64).reshape(-1, 1) if sm else np.zeros((n_te, 0))
        blocks[col] = {
            "m_tr": trs, "m_te": tes, "tz_tr": tzt, "tz_te": tze, "obs_tr": o_tr, "obs_te": o_te,
            "f_tr": f_tr, "f_te": f_te,
            "X_tr": np.column_stack([trs, f_tr]) if sm else trs.reshape(-1, 1),
            "X_te": np.column_stack([tes, f_te]) if sm else tes.reshape(-1, 1),
            "ne_skip_tr": None, "ne_skip_te": None,
        }
    return blocks


def _build_inner_cv_splits(tr_rows, w_tr, cv_kind, *, min_train_rows=12, np=None):
    w_a = np.asarray(w_tr, dtype=np.float64).ravel()
    splits = []
    if cv_kind == "cs":
        uniq = sorted({str(r["entity_id"]) for r in tr_rows})
        if len(uniq) >= 6:
            fm = {e: i % 3 for i, e in enumerate(uniq)}
            rf = np.array([fm[str(r["entity_id"])] for r in tr_rows], dtype=np.int64)
            for k in range(3):
                tm = rf == k; trm = ~tm
                if int(np.sum(trm)) >= min_train_rows and int(np.sum(tm)) >= 3 and int(np.sum(w_a[trm] > 0.0)) >= 5:
                    splits.append((np.flatnonzero(trm), np.flatnonzero(tm)))
        return splits
    mk = "buy_month" if tr_rows and tr_rows[0].get("buy_month") else "month"
    sk = "sell_month" if tr_rows and tr_rows[0].get("sell_month") else "month"
    bi = np.array([_month_to_int(str(r[mk])) for r in tr_rows], dtype=np.int64)
    si = np.array([_month_to_int(str(r[sk])) for r in tr_rows], dtype=np.int64)
    us = sorted(set(int(s) for s in si))
    for nb in (3, 2):
        if len(us) < nb * 2:
            continue
        cand = []
        nu = len(us)
        for b in range(nb):
            blk = set(us[(b * nu) // nb : ((b + 1) * nu) // nb])
            tm = np.array([int(s) in blk for s in si], dtype=bool)
            if not np.any(tm):
                continue
            trm = (si < int(np.min(bi[tm]))) | (bi > int(np.max(si[tm])))
            if int(np.sum(trm)) >= min_train_rows and int(np.sum(tm)) >= 3 and int(np.sum(w_a[trm] > 0.0)) >= 5:
                cand.append((np.flatnonzero(trm), np.flatnonzero(tm)))
        if len(cand) >= 2:
            return cand
    return splits


def _inner_option2a_score(rmc, rzc, pc, w_tr, pmv, pzv, mv, wv, *, Sd_cal, Sd_va, fixed_m_df, use_het=True, np, sp_stats):
    if use_het and Sd_cal is not None and Sd_va is not None:
        sc = score_option2a_predictions_both_scales(rmc, rzc, Sd_cal, pc, w_tr, pmv, pzv, Sd_va, mv, wv, fixed_m_df=fixed_m_df, np=np, sp_stats=sp_stats)
        arr = sc["het_joint_log10"]
    else:
        sc = score_option2a_predictions_both_scales(rmc, rzc, np.zeros((rmc.shape[0], 1)), pc, w_tr, pmv, pzv, np.zeros((mv.shape[0], 1)), mv, wv, fixed_m_df=fixed_m_df, np=np, sp_stats=sp_stats)
        arr = sc["homo_joint_log10"]
    return float(np.mean(arr)) if arr.size else -1e9


def select_features_inside_fold(pool_blocks, tr_rows, m_tr, w_tr, is_tw_tr, inner_splits, *, Sd_tr, fixed_m_df, pooled_cross_market=True, max_selected_features=DEFAULT_MAX_SELECTED_FEATURES, max_single_col_is_tw_auc=DEFAULT_MAX_SINGLE_COL_IS_TW_AUC, min_step_gain=DEFAULT_MIN_STEP_GAIN, ridge_lambda=100.0, seed=20261220):
    """Identical 2-stage fold-internal Suite 10C AUC filter + forward/drop-one Option 2A D4c het feature selection as `ai_fs_sequence_model`. Pure function."""
    sk = _require_nonlinear_stack()
    np = sk["np"]
    _, sp_stats, _, _ = _require_scientific_stack()
    m_a, w_a = np.asarray(m_tr, dtype=np.float64).ravel(), np.asarray(w_tr, dtype=np.float64).ravel()
    pos_tr = np.isfinite(w_a) & (w_a > 0.0)
    z_a = np.where(pos_tr, np.log(np.where(pos_tr, w_a, 1.0)), 0.0)
    y_tw = np.asarray(is_tw_tr, dtype=np.int64).ravel()

    eligible, rejected = [], []
    cs_in = _build_inner_cv_splits(tr_rows, w_a, "cs", min_train_rows=10, np=np) if (pooled_cross_market and np.unique(y_tw).size >= 2) else []
    for col in sorted(pool_blocks):
        if cs_in:
            Xc = pool_blocks[col]["X_tr"]
            oof_p = np.full(y_tw.size, np.nan)
            for itr, iva in cs_in:
                if np.unique(y_tw[itr]).size < 2:
                    continue
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    clf = sk["HistGradientBoostingClassifier"](max_depth=3, max_iter=40, min_samples_leaf=15, random_state=int(seed))
                    clf.fit(Xc[itr], y_tw[itr])
                    oof_p[iva] = clf.predict_proba(Xc[iva])[:, 1]
            fin = np.isfinite(oof_p)
            auc_v = float(_compute_binary_roc_auc_and_bss(y_tw[fin], oof_p[fin], sk=sk)["roc_auc"]) if np.any(fin) else 0.5
            if auc_v > float(max_single_col_is_tw_auc):
                rejected.append({"column": col, "inner_hgb_is_tw_auc": auc_v})
                continue
        eligible.append(col)
    if not eligible:
        eligible = sorted(pool_blocks)[:1]

    def _ev(sel_c):
        if not inner_splits:
            return -1e9
        Xm = np.concatenate([pool_blocks[c]["X_tr"] for c in sel_c], axis=1) if sel_c else np.zeros((m_a.size, 0))
        nev = next((pool_blocks[c]["ne_skip_tr"] for c in sel_c if pool_blocks[c]["ne_skip_tr"] is not None), None)
        scs = []
        for itr, iva in inner_splits:
            r = _fit_predict_ridge_core(Xm[itr], m_a[itr], w_a[itr], Xm[iva], ne_skip_tr=nev[itr] if nev is not None else None, ne_skip_te=nev[iva] if nev is not None else None, l2_lambda=ridge_lambda, np=np)
            pi = pos_tr[itr]
            scs.append(_inner_option2a_score(m_a[itr] - r["pred_m_tr"], z_a[itr][pi] - r["pred_z_tr"][pi], pi, w_a[itr], r["pred_m_te"], r["pred_z_te"], m_a[iva], w_a[iva], Sd_cal=Sd_tr[itr], Sd_va=Sd_tr[iva], fixed_m_df=fixed_m_df, use_het=True, np=np, sp_stats=sp_stats))
        return float(np.mean(scs))

    selected, cur, rem = [], _ev([]), list(eligible)
    while rem and len(selected) < int(max_selected_features):
        bc, bs = None, cur
        for c in rem:
            sc = _ev(selected + [c])
            if sc > bs + (float(min_step_gain) if selected else -1e9):
                bs, bc = sc, c
        if bc is None:
            break
        selected.append(bc); rem.remove(bc); cur = bs
    pruned = True
    while pruned and len(selected) > 1:
        pruned = False
        for c in list(selected):
            tr_l = [x for x in selected if x != c]
            sc_t = _ev(tr_l)
            if sc_t >= cur - 1e-6:
                selected, cur, pruned = tr_l, sc_t, True
                break
    if not selected:
        selected = [eligible[0]]

    Xm_tr = np.column_stack([pool_blocks[c]["m_tr"] for c in selected])
    Xm_te = np.column_stack([pool_blocks[c]["m_te"] for c in selected])
    Xt_tr = np.column_stack([pool_blocks[c]["tz_tr"] for c in selected])
    Xt_te = np.column_stack([pool_blocks[c]["tz_te"] for c in selected])
    Om_tr = np.column_stack([pool_blocks[c]["obs_tr"] for c in selected])
    Om_te = np.column_stack([pool_blocks[c]["obs_te"] for c in selected])
    f_tr_l = [pool_blocks[c]["f_tr"] for c in selected if pool_blocks[c]["f_tr"].shape[1] > 0]
    f_te_l = [pool_blocks[c]["f_te"] for c in selected if pool_blocks[c]["f_te"].shape[1] > 0]
    Xf_tr = np.concatenate(f_tr_l, axis=1) if f_tr_l else np.zeros((m_a.size, 0))
    Xf_te = np.concatenate(f_te_l, axis=1) if f_te_l else np.zeros((Xm_te.shape[0], 0))
    ne_tr = next((pool_blocks[c]["ne_skip_tr"] for c in selected if pool_blocks[c]["ne_skip_tr"] is not None), None)
    ne_te = next((pool_blocks[c]["ne_skip_te"] for c in selected if pool_blocks[c]["ne_skip_te"] is not None), None)
    return {
        "selected_features": tuple(selected), "rejected_leaky_features": rejected,
        "X_metrics_tr": Xm_tr, "X_metrics_te": Xm_te, "X_tail_tr": Xt_tr, "X_tail_te": Xt_te,
        "obs_mask_tr": Om_tr, "obs_mask_te": Om_te, "X_flags_tr": Xf_tr, "X_flags_te": Xf_te,
        "X_all_tr": np.concatenate([Xm_tr, Xf_tr], axis=1) if Xf_tr.shape[1] > 0 else Xm_tr,
        "X_all_te": np.concatenate([Xm_te, Xf_te], axis=1) if Xf_te.shape[1] > 0 else Xm_te,
        "ne_skip_tr": ne_tr, "ne_skip_te": ne_te,
    }


def _audit_predictions_is_tw(pred_pair, is_tw, cs_folds, *, seed=20261220):
    sk = _require_nonlinear_stack()
    np = sk["np"]
    y_tw = np.asarray(is_tw, dtype=np.int64).ravel()
    X_a = np.asarray(pred_pair, dtype=np.float64)
    oof_lr, oof_hgb = np.full(y_tw.size, np.nan), np.full(y_tw.size, np.nan)
    for tri, tei in cs_folds:
        if np.unique(y_tw[tri]).size < 2:
            continue
        mu = np.mean(X_a[tri], axis=0)
        sd = np.where(np.std(X_a[tri], axis=0) < 1e-12, 1.0, np.std(X_a[tri], axis=0))
        Ztr, Zte = (X_a[tri] - mu[None, :]) / sd[None, :], (X_a[tei] - mu[None, :]) / sd[None, :]
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            lr = sk["LogisticRegression"](C=1.0, max_iter=300, random_state=int(seed)); lr.fit(Ztr, y_tw[tri])
            oof_lr[tei] = lr.predict_proba(Zte)[:, 1]
            hgb = sk["HistGradientBoostingClassifier"](max_depth=4, max_iter=80, min_samples_leaf=20, random_state=int(seed)); hgb.fit(Ztr, y_tw[tri])
            oof_hgb[tei] = hgb.predict_proba(Zte)[:, 1]
    fl, fh = np.isfinite(oof_lr), np.isfinite(oof_hgb)
    return {
        "model_predictions_m_z": {
            "logreg": _compute_binary_roc_auc_and_bss(y_tw[fl], oof_lr[fl], sk=sk) if np.any(fl) else None,
            "hgb": _compute_binary_roc_auc_and_bss(y_tw[fh], oof_hgb[fh], sk=sk) if np.any(fh) else None,
        }
    }


def fit_predict_bp_fold_with_inner_cv(sel, m_tr, w_tr, inner_splits, Sd_tr, *, topology, fixed_m_df, tau_p_grid=DEFAULT_TAU_P_GRID, tau_frac_grid=DEFAULT_TAU_FRAC_GRID, l2_grid=DEFAULT_L2_GRID, ridge_l2_grid=DEFAULT_RIDGE_L2_GRID, inner_maxiter=35, outer_maxiter=150, inner_seed=20261220, outer_seed=20261220, compute_attribution=True, np=None, sp_stats=None, sp_opt=None):
    """The ONE per-fold fitting procedure of this workspace, called by the cross-validation driver `evaluate_bp_ladder_on_view` for every outer fold and by `fit_frozen_best_practices_model(hparam_selection="inner_cv")` for all training rows as one fold. Chooses the hyperparameters by inner cross-validation over `inner_splits` (picking metric: mean Option 2A D4c-het log10 density on the inner validation rows; a later grid value replaces the best only when strictly better), refits once on all rows of the fold with the winning values at `outer_maxiter`, predicts the fold's test rows, and returns the inner out-of-fold calibration residuals of the winning configuration (falling back to in-sample residuals of the refit when fewer than 5 rows with w > 0 have an inner out-of-fold prediction). Search order: `bp_fs_plain_ridge` walks `ridge_l2_grid`; the gated topologies walk `tau_p_grid` x `tau_frac_grid` at the middle value of `l2_grid`, then the other `l2_grid` values at the winning gate. Seeds: inner fit k uses `inner_seed + k`, the refit uses `outer_seed` (the driver passes `seed` and `seed + 17 * outer fold index`). `sel` is the dictionary returned by `select_features_inside_fold` (or an equal-shaped one). Pure function."""
    if np is None or sp_stats is None or sp_opt is None:
        np, sp_stats, sp_opt, _ = _require_scientific_stack()
    topo = topology
    in_sp = inner_splits
    n_tr = int(len(m_tr))
    pos_tr = np.isfinite(w_tr) & (w_tr > 0.0)
    z_tr = np.where(pos_tr, np.log(np.where(pos_tr, w_tr, 1.0)), 0.0)
    ne_tr, ne_te = sel["ne_skip_tr"], sel["ne_skip_te"]

    if topo == "bp_fs_plain_ridge":
        best_l2, best_sc, best_om, best_oz = float(ridge_l2_grid[0]), -1e18, np.full(n_tr, np.nan), np.full(n_tr, np.nan)
        for l2 in ridge_l2_grid:
            om, oz, scs = np.full(n_tr, np.nan), np.full(n_tr, np.nan), []
            for itr, iva in in_sp:
                ri = _fit_predict_ridge_core(sel["X_all_tr"][itr], m_tr[itr], w_tr[itr], sel["X_all_tr"][iva], ne_skip_tr=ne_tr[itr] if ne_tr is not None else None, ne_skip_te=ne_tr[iva] if ne_tr is not None else None, l2_lambda=float(l2), np=np)
                om[iva], oz[iva] = ri["pred_m_te"], ri["pred_z_te"]
                pi = pos_tr[itr]
                scs.append(_inner_option2a_score(m_tr[itr] - ri["pred_m_tr"], z_tr[itr][pi] - ri["pred_z_tr"][pi], pi, w_tr[itr], ri["pred_m_te"], ri["pred_z_te"], m_tr[iva], w_tr[iva], Sd_cal=Sd_tr[itr], Sd_va=Sd_tr[iva], fixed_m_df=fixed_m_df, use_het=True, np=np, sp_stats=sp_stats))
            if scs and float(np.mean(scs)) > best_sc:
                best_sc, best_l2, best_om, best_oz = float(np.mean(scs)), float(l2), om, oz
        ro = _fit_predict_ridge_core(sel["X_all_tr"], m_tr, w_tr, sel["X_all_te"], ne_skip_tr=ne_tr, ne_skip_te=ne_te, l2_lambda=best_l2, np=np)
        pm_te, pz_te, pm_tr_in, pz_tr_in = ro["pred_m_te"], ro["pred_z_te"], ro["pred_m_tr"], ro["pred_z_tr"]
        tr_rate, hp_d, attr_f, n_par = 0.0, {"l2_weight_decay": best_l2}, None, ro["n_params"]
        mo = None
    else:
        def _ev_cfg(tp_v, tf_v, l2_v):
            om, oz, scs = np.full(n_tr, np.nan), np.full(n_tr, np.nan), []
            for fk, (itr, iva) in enumerate(in_sp):
                mi = fit_bp_gated_model(sel["X_metrics_tr"][itr], sel["obs_mask_tr"][itr], m_tr[itr], w_tr[itr], X_tail_tr=sel["X_tail_tr"][itr], X_flags_tr=sel["X_flags_tr"][itr], ne_skip_tr=ne_tr[itr] if ne_tr is not None else None, topology=topo, tau_p=float(tp_v), tau_frac=float(tf_v), fixed_m_df=fixed_m_df, l2_weight_decay=float(l2_v), maxiter=inner_maxiter, seed=int(inner_seed) + fk, np=np, sp_opt=sp_opt)
                pit = predict_bp_gated_model(mi, sel["X_metrics_tr"][itr], sel["obs_mask_tr"][itr], X_tail=sel["X_tail_tr"][itr], X_flags=sel["X_flags_tr"][itr], ne_skip=ne_tr[itr] if ne_tr is not None else None, np=np)
                piv = predict_bp_gated_model(mi, sel["X_metrics_tr"][iva], sel["obs_mask_tr"][iva], X_tail=sel["X_tail_tr"][iva], X_flags=sel["X_flags_tr"][iva], ne_skip=ne_tr[iva] if ne_tr is not None else None, np=np)
                om[iva], oz[iva] = piv["pred_m"], piv["pred_z"]
                pi = pos_tr[itr]
                scs.append(_inner_option2a_score(m_tr[itr] - pit["pred_m"], z_tr[itr][pi] - pit["pred_z"][pi], pi, w_tr[itr], piv["pred_m"], piv["pred_z"], m_tr[iva], w_tr[iva], Sd_cal=Sd_tr[itr], Sd_va=Sd_tr[iva], fixed_m_df=fixed_m_df, use_het=True, np=np, sp_stats=sp_stats))
            return (float(np.mean(scs)) if scs else -1e9), om, oz

        l2_mid = float(l2_grid[len(l2_grid) // 2])
        best_cfg, best_sc, best_om, best_oz = (float(tau_p_grid[0]), float(tau_frac_grid[0]), l2_mid), -1e18, np.full(n_tr, np.nan), np.full(n_tr, np.nan)
        for tp in tau_p_grid:
            for tf in tau_frac_grid:
                sc_v, om, oz = _ev_cfg(tp, tf, l2_mid)
                if sc_v > best_sc:
                    best_sc, best_cfg, best_om, best_oz = sc_v, (float(tp), float(tf), l2_mid), om, oz
        tp_s, tf_s, _ = best_cfg
        for l2 in l2_grid:
            if float(l2) == l2_mid:
                continue
            sc_v, om, oz = _ev_cfg(tp_s, tf_s, l2)
            if sc_v > best_sc:
                best_sc, best_cfg, best_om, best_oz = sc_v, (tp_s, tf_s, float(l2)), om, oz
        tp_f, tf_f, l2_f = best_cfg
        mo = fit_bp_gated_model(sel["X_metrics_tr"], sel["obs_mask_tr"], m_tr, w_tr, X_tail_tr=sel["X_tail_tr"], X_flags_tr=sel["X_flags_tr"], ne_skip_tr=ne_tr, topology=topo, tau_p=tp_f, tau_frac=tf_f, fixed_m_df=fixed_m_df, l2_weight_decay=l2_f, maxiter=outer_maxiter, seed=int(outer_seed), np=np, sp_opt=sp_opt)
        ptr = predict_bp_gated_model(mo, sel["X_metrics_tr"], sel["obs_mask_tr"], X_tail=sel["X_tail_tr"], X_flags=sel["X_flags_tr"], ne_skip=ne_tr, np=np)
        pte = predict_bp_gated_model(mo, sel["X_metrics_te"], sel["obs_mask_te"], X_tail=sel["X_tail_te"], X_flags=sel["X_flags_te"], ne_skip=ne_te, np=np)
        pm_te, pz_te, pm_tr_in, pz_tr_in = pte["pred_m"], pte["pred_z"], ptr["pred_m"], ptr["pred_z"]
        tr_rate, hp_d, n_par = float(pte["gate"]["trigger_rate"]), {"tau_p": tp_f, "tau_frac": tf_f, "l2_weight_decay": l2_f, "inner_cv_search_mode": "factored_gate_then_l2"}, mo["n_params"]
        attr_f = compute_bp_input_gradients(mo, sel["X_metrics_te"], sel["obs_mask_te"], X_tail=sel["X_tail_te"], feature_names=sel["selected_features"], X_flags=sel["X_flags_te"], np=np) if compute_attribution else None

    cm = np.isfinite(best_om) & np.isfinite(best_oz)
    if int(np.sum(cm & pos_tr)) >= 5:
        ci = np.flatnonzero(cm); rmc = m_tr[ci] - best_om[ci]; pc = pos_tr[ci]; rzc = z_tr[ci][pc] - best_oz[ci][pc]
        used_oof_cal = True
    else:
        ci = np.arange(n_tr, dtype=np.int64); rmc = m_tr - pm_tr_in; pc = pos_tr; rzc = z_tr[pos_tr] - pz_tr_in[pos_tr]
        used_oof_cal = False
    return {
        "model": mo, "pred_m_te": pm_te, "pred_z_te": pz_te,
        "cal_idx": ci, "r_m_cal": rmc, "r_z_cal_pos": rzc, "pos_cal_mask": pc, "used_oof_cal": used_oof_cal,
        "best_hparams": hp_d, "inner_cv_best_score": float(best_sc) if (in_sp and best_sc > -1e17) else None,
        "n_inner_splits": int(len(in_sp)), "gate_trigger_rate": tr_rate, "attr": attr_f, "n_params": n_par,
    }


def evaluate_bp_ladder_on_view(rows, entity_master_rows, feasible_pool_overrides, macro_series_by_eco, global_series_by_col, pool_columns=DEFAULT_NON_PRICE_SHARED_POOL, *, tier="tier2", horizon_months=1, cutoff_month="2018-12", market_subset="ALL", topologies=DEFAULT_TOPOLOGIES, tau_p_grid=DEFAULT_TAU_P_GRID, tau_frac_grid=DEFAULT_TAU_FRAC_GRID, l2_grid=DEFAULT_L2_GRID, ridge_l2_grid=DEFAULT_RIDGE_L2_GRID, max_selected_features=DEFAULT_MAX_SELECTED_FEATURES, inner_maxiter=35, outer_maxiter=150, pooled_cross_market=None, enforce_no_prior_prices=False, enforce_no_price_containing=False, seed=20261220):
    """Evaluates best-practices Cell 46 ladder on dual CS + purged TB CV under locked Stage 5 preprocessing, ECDF tail gating, Option 2A MLE, and D4c het primary scoring. Pure function."""
    np, sp_stats, sp_opt, _ = _require_scientific_stack()
    if (tier == "tier1" and int(horizon_months) != 0) or (tier == "tier2" and int(horizon_months) != 1):
        raise ValueError(f"Scope restricted to tier1 (h=0) and h1 (h=1); got tier={tier!r}, h={horizon_months}")
    mkt = str(market_subset or "ALL").strip().upper()
    pooled_eff = (mkt == "ALL") if pooled_cross_market is None else bool(pooled_cross_market)
    if mkt != "ALL":
        rows = [r for r in rows if str(r.get("jurisdiction_exchange") or "").strip().upper() == mkt]
    cols = validate_bp_candidate_pool(pool_columns, pooled_cross_market=pooled_eff, enforce_no_prior_prices=enforce_no_prior_prices, enforce_no_price_containing=enforce_no_price_containing)
    macro_set = set(MACRO_PANEL_COLUMNS) - NON_FEATURE_ALIGNED_COLS
    within_macro_cols = tuple(c for c in cols if c in macro_set and c not in GLOBAL_MACRO_COLS)

    ctx = _precompute_view_cv_context(rows, entity_master_rows, feasible_pool_overrides, macro_series_by_eco, tier=tier, horizon_months=int(horizon_months), macro_cols=(), raw_cols=cols, np=np)
    if ctx.get("status") != "ok":
        return {"status": ctx.get("status", "insufficient_rows"), "n_rows": len(rows)}
    dp, m_arr, w_arr, is_tw_arr, parsed = ctx["dp"], ctx["m_arr"], ctx["w_arr"], ctx["is_tw_arr"], ctx["parsed_cols"]
    mk = "month" if tier == "tier1" else "buy_month"
    sk_c = "month" if tier == "tier1" else "sell_month"
    buy_i = np.array([_month_to_int(str(r[mk])) for r in rows], dtype=np.int64)
    sell_i = np.array([_month_to_int(str(r[sk_c])) for r in rows], dtype=np.int64)
    wp_full = _prepare_fixed_and_causal_window_stats(macro_series_by_eco, within_macro_cols, cutoff_month=cutoff_month)

    fold_bundles = {}
    for sp_name in ("cs", "tb"):
        sp = ctx["splits"][sp_name]
        if sp.get("status") != "ok":
            fold_bundles[sp_name] = None
            continue
        fbl = []
        for fi, fp in enumerate(sp["folds"]):
            tri, tei = fp["tr_idxs"], fp["te_idxs"]
            trr, ter = [rows[int(k)] for k in tri], [rows[int(k)] for k in tei]
            if sp_name == "tb":
                ex_m = {int(sell_i[int(k)]) for k in tei} if tier == "tier1" else None
                ex_lo, ex_hi = (None, None) if tier == "tier1" else (int(np.min(buy_i[tei])), int(np.max(sell_i[tei])))
                wp = _prepare_fixed_and_causal_window_stats(macro_series_by_eco, within_macro_cols, cutoff_month=cutoff_month, exclude_min_int=ex_lo, exclude_max_int=ex_hi, exclude_month_ints=ex_m)
            else:
                ex_m, ex_lo, ex_hi, wp = None, None, None, wp_full
            Sd_tr, Sd_te = _build_scale_cov_matrices(parsed, tri, tei, trr, ter, np, sp_stats)
            blocks = prepare_locked_pool_blocks_with_tail_z(cols, trr, ter, win_prep=wp, global_series_by_col=global_series_by_col, cutoff_month=cutoff_month, exclude_min_int=ex_lo, exclude_max_int=ex_hi, exclude_month_ints=ex_m, pooled_cross_market=pooled_eff, enforce_no_prior_prices=enforce_no_prior_prices, enforce_no_price_containing=enforce_no_price_containing, np=np, sp_stats=sp_stats)
            in_sp = _build_inner_cv_splits(trr, w_arr[tri], sp_name, min_train_rows=12, np=np)
            sel = select_features_inside_fold(blocks, trr, m_arr[tri], w_arr[tri], is_tw_arr[tri], in_sp, Sd_tr=Sd_tr, fixed_m_df=fp["fold_df"], pooled_cross_market=pooled_eff, max_selected_features=max_selected_features, seed=int(seed) + fi * 13)
            fbl.append({"f_prep": fp, "Sd_tr": Sd_tr, "Sd_te": Sd_te, "sel": sel, "inner_splits": in_sp})
        fold_bundles[sp_name] = fbl

    scale_heads = (PRIMARY_SCALE_HEAD, "homo_no_lag")
    eval_topos = tuple(dict.fromkeys(("bp_fs_plain_ridge",) + tuple(topologies)))
    results_by_topo = {}
    co_is_tw = {}
    for r in rows:
        cid = str(r["entity_id"])
        if cid not in co_is_tw:
            co_is_tw[cid] = 1.0 if str(r.get("jurisdiction_exchange") or "").strip().upper() == "TW" else 0.0

    for topo in eval_topos:
        sp_out = {}
        for sp_name in ("cs", "tb"):
            sp = ctx["splits"][sp_name]
            fbl = fold_bundles.get(sp_name)
            if sp.get("status") != "ok" or not fbl:
                sp_out[sp_name] = {"status": sp.get("status", "unavailable")}
                continue
            n_cos = sp["n_companies"]; cos_sorted = sorted(sp["base_company_means"])
            cnt, wn = sp["sp_co_counts"], sp["sp_w_norm"]
            acc = {sh: {"j": np.zeros(n_cos), "m": np.zeros(n_cos), "w": np.zeros(n_cos), "fs": [], "pm": [], "pw": [], "tw": [], "twp": [], "wse": np.zeros(n_cos)} for sh in scale_heads}
            m_ae, m_se, w_ae = np.zeros(n_cos), np.zeros(n_cos), np.zeros(n_cos)
            trigs, f_meta, attrs = [], [], []
            sel_counts, rej_all = [], {}
            oof_m, oof_z = np.full(len(rows), np.nan), np.full(len(rows), np.nan)

            for fi, fb in enumerate(fbl):
                fp = fb["f_prep"]; tri, tei = fp["tr_idxs"], fp["te_idxs"]
                m_tr, w_tr = m_arr[tri], w_arr[tri]
                sel = fb["sel"]; in_sp = fb["inner_splits"]
                sel_counts.append(len(sel["selected_features"]))
                for rj in sel["rejected_leaky_features"]:
                    rej_all.setdefault(rj["column"], []).append(rj["inner_hgb_is_tw_auc"])
                fold_fit = fit_predict_bp_fold_with_inner_cv(sel, m_tr, w_tr, in_sp, fb["Sd_tr"], topology=topo, fixed_m_df=fp["fold_df"], tau_p_grid=tau_p_grid, tau_frac_grid=tau_frac_grid, l2_grid=l2_grid, ridge_l2_grid=ridge_l2_grid, inner_maxiter=inner_maxiter, outer_maxiter=outer_maxiter, inner_seed=int(seed), outer_seed=int(seed) + fi * 17, np=np, sp_stats=sp_stats, sp_opt=sp_opt)
                pm_te, pz_te = fold_fit["pred_m_te"], fold_fit["pred_z_te"]
                tr_rate, hp_d, attr_f, n_par = fold_fit["gate_trigger_rate"], fold_fit["best_hparams"], fold_fit["attr"], fold_fit["n_params"]
                ci, rmc, pc, rzc = fold_fit["cal_idx"], fold_fit["r_m_cal"], fold_fit["pos_cal_mask"], fold_fit["r_z_cal_pos"]
                sc_res = score_option2a_predictions_both_scales(rmc, rzc, fb["Sd_tr"][ci], pc, w_tr, pm_te, pz_te, fb["Sd_te"], m_arr[tei], w_arr[tei], fixed_m_df=fp["fold_df"], np=np, sp_stats=sp_stats)
                si = fp["sp_te_co_idx"]; fc, fw, fit = fp["f_co_counts"], fp["f_w_norm"], fp["f_te_co_idx"]; pm_te_m = sc_res["pos_te_mask"]
                dm = 100.0 * (m_arr[tei] - pm_te)
                m_ae += np.bincount(si, weights=np.abs(dm), minlength=n_cos)
                m_se += np.bincount(si, weights=dm * dm, minlength=n_cos)
                w_ae += np.bincount(si, weights=100.0 * np.abs(w_arr[tei] - sc_res["pred_w_med"]), minlength=n_cos)
                for sh, pref in ((PRIMARY_SCALE_HEAD, "het"), ("homo_no_lag", "homo")):
                    a = acc[sh]
                    a["j"] += np.bincount(si, weights=sc_res[f"{pref}_joint_log10"], minlength=n_cos)
                    a["m"] += np.bincount(si, weights=sc_res[f"{pref}_m_log10"], minlength=n_cos)
                    a["w"] += np.bincount(si, weights=sc_res[f"{pref}_w_log10"], minlength=n_cos)
                    a["wse"] += np.bincount(si, weights=(100.0 * (w_arr[tei] - sc_res[f"pred_w_mean_{pref}"])) ** 2, minlength=n_cos)
                    a["fs"].append(float(np.sum(fw * (np.bincount(fit, weights=sc_res[f"{pref}_joint_log10"], minlength=len(fc)) / fc))))
                    a["pm"].append(sc_res[f"pit_m_{pref}"]); a["tw"].append(is_tw_arr[tei])
                    if np.any(pm_te_m):
                        a["pw"].append(sc_res[f"pit_w_{pref}"]); a["twp"].append(is_tw_arr[tei][pm_te_m])
                trigs.append(tr_rate)
                f_meta.append({"fold_id": fp["fold_id"], "selected_features": list(sel["selected_features"]), "hparams": hp_d, "n_params": n_par})
                if attr_f is not None:
                    attrs.append(attr_f)
                oof_m[tei], oof_z[tei] = pm_te, pz_te

            sh_sum = {}
            co_tw_v = np.array([co_is_tw.get(c, 0.0) for c in cos_sorted])
            tww, usw = wn * co_tw_v, wn * (1.0 - co_tw_v)
            b_arr = np.array([float(sp["base_company_means"][c]) for c in cos_sorted])
            for sh in scale_heads:
                a = acc[sh]; cj = a["j"] / cnt
                cm_map = {cid: float(cj[idx]) for idx, cid in enumerate(cos_sorted)}
                vs_n = compute_paired_comparison_with_confidence(cm_map, sp["base_company_means"], a["fs"], sp["base_fold_ipw"], dp)
                cal = compute_fast_pit_coverages_50_90_95(np.concatenate(a["pm"]), np.concatenate(a["tw"]), np.concatenate(a["pw"]) if a["pw"] else None, np.concatenate(a["twp"]) if a["twp"] else None, np)
                ss = {"tw": float(np.sum(tww * cj) / np.sum(tww)) if np.sum(tww) > 1e-12 else None, "us": float(np.sum(usw * cj) / np.sum(usw)) if np.sum(usw) > 1e-12 else None}
                sb = {"tw": float(np.sum(tww * b_arr) / np.sum(tww)) if np.sum(tww) > 1e-12 else None, "us": float(np.sum(usw * b_arr) / np.sum(usw)) if np.sum(usw) > 1e-12 else None}
                sh_sum[sh] = {
                    "ipw_score": float(np.sum(wn * cj)), "ipw_m_score": float(np.sum(wn * (a["m"] / cnt))), "ipw_w_score": float(np.sum(wn * (a["w"] / cnt))),
                    "null_base_ipw_score": float(sp["base_ipw_score"]), "vs_null_baseline": vs_n,
                    "subgroup_ipw_scores": ss, "subgroup_delta_vs_null": {k: (ss[k] - sb[k] if ss[k] is not None and sb[k] is not None else None) for k in ("tw", "us")},
                    "calibration_pit": cal, "w_rmse_pp": math.sqrt(max(0.0, float(np.sum(wn * (a["wse"] / cnt))))),
                    "entity_universe_sha256": hashlib.sha256(",".join(cos_sorted).encode("utf-8")).hexdigest(),
                    "company_score_vec": [float(x) for x in cj], "draw_prob_vec": [float(dp[c]) for c in cos_sorted], "fold_ipw_scores": [float(x) for x in a["fs"]],
                    "_map": cm_map, "_fs": list(a["fs"]),
                }
            hh = compute_paired_comparison_with_confidence(sh_sum[PRIMARY_SCALE_HEAD]["_map"], sh_sum["homo_no_lag"]["_map"], sh_sum[PRIMARY_SCALE_HEAD]["_fs"], sh_sum["homo_no_lag"]["_fs"], dp)
            s10c = _audit_predictions_is_tw(np.column_stack([oof_m, oof_z]), is_tw_arr.astype(np.int64), [(f["tr_idxs"], f["te_idxs"]) for f in sp["folds"]], seed=int(seed)) if (sp_name == "cs" and pooled_eff and np.all(np.isfinite(oof_m)) and np.all(np.isfinite(oof_z)) and int(np.unique(is_tw_arr).size) >= 2) else None
            attr_agg = None
            if attrs:
                byf = {}
                for fl in attrs:
                    for it in fl:
                        byf.setdefault(it["feature"], []).append(it)
                attr_agg = sorted([{"feature": fn, "mean_learned_multiplier": float(np.mean([x["mean_learned_multiplier"] for x in its])), "mean_abs_grad_m": float(np.mean([x["mean_abs_grad_m"] for x in its])), "mean_abs_grad_ln_w": float(np.mean([x["mean_abs_grad_ln_w"] for x in its]))} for fn, its in byf.items()], key=lambda d: -(d["mean_abs_grad_m"] + d["mean_abs_grad_ln_w"]))
            sp_out[sp_name] = {
                "status": "ok", "n_folds": len(fbl), "n_companies": int(n_cos),
                "m_mae_pp": float(np.sum(wn * (m_ae / cnt))), "m_rmse_pp": math.sqrt(max(0.0, float(np.sum(wn * (m_se / cnt))))),
                "w_mae_pp": float(np.sum(wn * (w_ae / cnt))), "mean_gate_trigger_rate": float(np.mean(trigs)) if trigs else 0.0,
                "mean_selected_feature_count": float(np.mean(sel_counts)) if sel_counts else 0.0,
                "max_selected_feature_count": int(max(sel_counts)) if sel_counts else 0,
                "rejected_leaky_features_summary": {k: float(np.mean(v)) for k, v in sorted(rej_all.items())},
                "fold_meta": f_meta, "scale_heads": sh_sum, "het_minus_homo": hh,
                "input_gradient_attribution": attr_agg, "suite10c_prediction_is_tw_audit": s10c,
            }
        results_by_topo[topo] = sp_out

    g1_19 = {}
    for sp_k in ("cs", "tb"):
        g1_19[sp_k] = {}
        for sh in scale_heads:
            cands = []
            for t in eval_topos:
                sd = results_by_topo[t].get(sp_k, {})
                if sd.get("status") != "ok":
                    continue
                ci = compute_model_grading_cost_rank(t, sd["max_selected_feature_count"])
                cands.append({"model_id": t, "cost_rank": ci["cost_rank"], "n_families": ci["n_families_slot"], "company_means": sd["scale_heads"][sh]["_map"], "fold_ipw_scores": sd["scale_heads"][sh]["_fs"]})
            g1_19[sp_k][sh] = select_winner_cheapest_within_50pct_bound(cands, dp, use_time_block_se_floor=(sp_k == "tb")) if len(cands) >= 2 else None

    final_topos = {}
    for t in eval_topos:
        sm = results_by_topo[t]
        dec = {}
        for sh in scale_heads:
            cs_s = sm.get("cs", {}).get("scale_heads", {}).get(sh) if sm.get("cs", {}).get("status") == "ok" else None
            tb_s = sm.get("tb", {}).get("scale_heads", {}).get(sh) if sm.get("tb", {}).get("status") == "ok" else None
            dec[sh] = {"cs_ipw_score": float(cs_s["ipw_score"]), "tb_ipw_score": float(tb_s["ipw_score"]), "min_cs_tb_ipw_score": min(float(cs_s["ipw_score"]), float(tb_s["ipw_score"])), "cs_delta_vs_null": float(cs_s["vs_null_baseline"]["delta_ipw"]), "tb_delta_vs_null": float(tb_s["vs_null_baseline"]["delta_ipw"]), "min_cs_tb_delta_vs_null": min(float(cs_s["vs_null_baseline"]["delta_ipw"]), float(tb_s["vs_null_baseline"]["delta_ipw"]))} if (cs_s and tb_s) else None
        csp = {}
        for sk_k, sd in sm.items():
            dc = dict(sd)
            if dc.get("status") == "ok":
                dc["scale_heads"] = {sh: {k: v for k, v in vd.items() if not k.startswith("_")} for sh, vd in dc["scale_heads"].items()}
            csp[sk_k] = dc
        final_topos[t] = {"splits": csp, "deciding_min_cs_tb": dec}

    return {
        "status": "ok", "model_id": MODEL_ID, "market_subset": mkt, "pooled_cross_market": bool(pooled_eff),
        "tier": str(tier), "horizon_months": int(horizon_months), "cutoff_month": str(cutoff_month),
        "n_rows": int(len(rows)), "n_companies": int(ctx["n_companies"]), "candidate_pool": list(cols),
        "primary_scale_head": PRIMARY_SCALE_HEAD, "tail_mode": "empirical_rank", "loss_mode": "option2a_mle",
        "g1_19_winner_by_split_and_scale": g1_19, "topologies": final_topos,
    }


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


def _assemble_selected_block_matrices(pool_blocks, selected, n_tr, n_te, np):
    """Stacks the preprocessed blocks of the features `selected` (in that order) into the matrices that `select_features_inside_fold` returns for its own selection; used when the features are given and no selection runs. Pure function."""
    Xm_tr = np.column_stack([pool_blocks[c]["m_tr"] for c in selected])
    Xm_te = np.column_stack([pool_blocks[c]["m_te"] for c in selected])
    Xt_tr = np.column_stack([pool_blocks[c]["tz_tr"] for c in selected])
    Xt_te = np.column_stack([pool_blocks[c]["tz_te"] for c in selected])
    Om_tr = np.column_stack([pool_blocks[c]["obs_tr"] for c in selected])
    Om_te = np.column_stack([pool_blocks[c]["obs_te"] for c in selected])
    f_tr_l = [pool_blocks[c]["f_tr"] for c in selected if pool_blocks[c]["f_tr"].shape[1] > 0]
    f_te_l = [pool_blocks[c]["f_te"] for c in selected if pool_blocks[c]["f_te"].shape[1] > 0]
    Xf_tr = np.concatenate(f_tr_l, axis=1) if f_tr_l else np.zeros((n_tr, 0))
    Xf_te = np.concatenate(f_te_l, axis=1) if f_te_l else np.zeros((n_te, 0))
    ne_tr = next((pool_blocks[c]["ne_skip_tr"] for c in selected if pool_blocks[c]["ne_skip_tr"] is not None), None)
    ne_te = next((pool_blocks[c]["ne_skip_te"] for c in selected if pool_blocks[c]["ne_skip_te"] is not None), None)
    return {
        "selected_features": tuple(selected), "rejected_leaky_features": [],
        "X_metrics_tr": Xm_tr, "X_metrics_te": Xm_te, "X_tail_tr": Xt_tr, "X_tail_te": Xt_te,
        "obs_mask_tr": Om_tr, "obs_mask_te": Om_te, "X_flags_tr": Xf_tr, "X_flags_te": Xf_te,
        "X_all_tr": np.concatenate([Xm_tr, Xf_tr], axis=1) if Xf_tr.shape[1] > 0 else Xm_tr,
        "X_all_te": np.concatenate([Xm_te, Xf_te], axis=1) if Xf_te.shape[1] > 0 else Xm_te,
        "ne_skip_tr": ne_tr, "ne_skip_te": ne_te,
    }


def _refuse_training_rows_after_cutoff(train_rows, cutoff_month):
    """Raises LockViolationError when a training row's month, buy month or sell month lies after `cutoff_month` (months compare as `YYYY-MM` text). Pure function."""
    cm = str(cutoff_month)
    for idx, r in enumerate(train_rows):
        last_m = max(str(r.get("sell_month") or ""), str(r.get("month") or ""), str(r.get("buy_month") or ""))
        if last_m > cm:
            raise LockViolationError(f"Refused: training row at position {idx} has month {last_m} after cutoff_month {cm}")


def fit_frozen_best_practices_model(
    train_rows,
    macro_series_by_eco,
    global_series_by_col,
    *,
    selected_features=None,
    pool_columns=None,
    cutoff_month="2018-12",
    pooled_cross_market=True,
    enforce_no_prior_prices=False,
    enforce_no_price_containing=False,
    topology="bp_fs_gated_linear",
    tau_p=0.20,
    tau_frac=0.30,
    l2_weight_decay=0.1,
    outer_maxiter=150,
    inner_maxiter=35,
    use_oof_residual_calibration=True,
    max_selected_features=DEFAULT_MAX_SELECTED_FEATURES,
    seed=20261220,
    hparam_selection="fixed",
    inner_cv_kind="tb",
    is_refit_variant=False,
    tau_p_grid=DEFAULT_TAU_P_GRID,
    tau_frac_grid=DEFAULT_TAU_FRAC_GRID,
    l2_grid=DEFAULT_L2_GRID,
    ridge_l2_grid=DEFAULT_RIDGE_L2_GRID,
):
    """Fits a single frozen best-practices Cell 46 artifact on all `train_rows` (either fixed `selected_features` for G1-16 refits or fold-internal Stage A+B selection from `pool_columns`) with frozen ECDF tail references and calibration residuals. Pure function.

    `hparam_selection="fixed"`: the hyperparameters are the arguments `tau_p`, `tau_frac`, `l2_weight_decay` (for `bp_fs_plain_ridge` the ridge lambda is `l2_weight_decay`); no search runs; the Student-t degrees of freedom are estimated on centred `m`; the calibration residuals come from a purged time-block out-of-fold loop at those fixed values.
    `hparam_selection="inner_cv"`: the fit follows the procedure of the cross-validation driver `evaluate_bp_ladder_on_view` for outer fold index 0, with all `train_rows` as the training fold: degrees of freedom on raw `m`, scale covariates by `_build_scale_cov_matrices`, inner splits of kind `inner_cv_kind` (`"tb"` purged time blocks, `"cs"` company-disjoint), feature selection with seed `seed` (unless `selected_features` is given), then `fit_predict_bp_fold_with_inner_cv` (the function the driver calls) with the grids `tau_p_grid`, `tau_frac_grid`, `l2_grid`, `ridge_l2_grid`, inner fits at `inner_maxiter` with seeds `seed + k`, one refit at `outer_maxiter` with seed `seed`. The calibration residuals are the inner out-of-fold residuals of the winning configuration. `tau_p`, `tau_frac` and `l2_weight_decay` are not used in this mode. Every training row must lie at or before `cutoff_month` (any month of the form YYYY-MM); a later row is refused.
    """
    np, sp_stats, sp_opt, _ = _require_scientific_stack()
    if hparam_selection not in ("fixed", "inner_cv"):
        raise ValueError(f"Unknown hparam_selection {hparam_selection!r}; expected 'fixed' or 'inner_cv'")
    if inner_cv_kind not in ("tb", "cs"):
        raise ValueError(f"Unknown inner_cv_kind {inner_cv_kind!r}; expected 'tb' or 'cs'")
    if hparam_selection == "fixed" and inner_cv_kind != "tb":
        raise ValueError("Refused: hparam_selection='fixed' builds its calibration splits as purged time blocks only; inner_cv_kind must be 'tb'")
    if hparam_selection == "inner_cv" and not use_oof_residual_calibration:
        raise ValueError("Refused: hparam_selection='inner_cv' always uses the inner out-of-fold residuals of the winning configuration; use_oof_residual_calibration=False contradicts it")
    use_cols = selected_features if selected_features is not None else (pool_columns if pool_columns is not None else DEFAULT_NON_PRICE_SHARED_POOL)
    cols = validate_bp_candidate_pool(use_cols, pooled_cross_market=pooled_cross_market, enforce_no_prior_prices=enforce_no_prior_prices, enforce_no_price_containing=enforce_no_price_containing)
    if hparam_selection == "inner_cv":
        if topology not in MODEL_COMPLEXITY_RANK:
            raise ValueError(f"Unknown best-practices topology {topology!r}")
        _refuse_training_rows_after_cutoff(train_rows, cutoff_month)
    macro_set = set(MACRO_PANEL_COLUMNS) - NON_FEATURE_ALIGNED_COLS
    wm_cols = tuple(c for c in cols if c in macro_set and c not in GLOBAL_MACRO_COLS)
    wp = _prepare_fixed_and_causal_window_stats(macro_series_by_eco, wm_cols, cutoff_month=cutoff_month)
    blocks = prepare_locked_pool_blocks_with_tail_z(cols, train_rows, train_rows[:1], win_prep=wp, global_series_by_col=global_series_by_col, cutoff_month=cutoff_month, pooled_cross_market=pooled_cross_market, enforce_no_prior_prices=enforce_no_prior_prices, enforce_no_price_containing=enforce_no_price_containing, np=np, sp_stats=sp_stats)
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
            sel_obj = select_features_inside_fold(blocks, train_rows, m_tr, w_tr, is_tw_tr, in_sp, Sd_tr=Sd_tr, fixed_m_df=df_m, pooled_cross_market=pooled_cross_market, max_selected_features=max_selected_features, seed=int(seed))
        else:
            sel_obj = _assemble_selected_block_matrices(blocks, [c for c in cols if c in blocks], n_all, len(train_rows[:1]), np)
        sel = list(sel_obj["selected_features"])
        fold_fit = fit_predict_bp_fold_with_inner_cv(sel_obj, m_tr, w_tr, in_sp, Sd_tr, topology=topology, fixed_m_df=df_m, tau_p_grid=tau_p_grid, tau_frac_grid=tau_frac_grid, l2_grid=l2_grid, ridge_l2_grid=ridge_l2_grid, inner_maxiter=inner_maxiter, outer_maxiter=outer_maxiter, inner_seed=int(seed), outer_seed=int(seed), compute_attribution=False, np=np, sp_stats=sp_stats, sp_opt=sp_opt)
        best_hp = dict(fold_fit["best_hparams"])
        n_par = int(fold_fit["n_params"])
        fit_obj = fold_fit["model"] if topology != "bp_fs_plain_ridge" else {"kind": "ridge", "l2_lambda": float(best_hp["l2_weight_decay"]), "n_params": n_par}
        cal_idx = np.asarray(fold_fit["cal_idx"], dtype=np.int64)
        rm, rz, cal_pos_mask = fold_fit["r_m_cal"], fold_fit["r_z_cal_pos"], fold_fit["pos_cal_mask"]
        cal_w_tr, cal_m_tr = w_tr[cal_idx], m_tr[cal_idx]
        cal_rows_ref = [train_rows[int(k)] for k in cal_idx]
        cal_mode = f"inner_{inner_cv_kind}_oof_of_winning_configuration" if fold_fit["used_oof_cal"] else "in_sample_of_refit_fallback_fewer_than_5_positive_inner_oof_rows"
        return {
            "model_id": MODEL_ID, "topology": str(topology), "selected_features": sel,
            "cutoff_month": str(cutoff_month), "pooled_cross_market": bool(pooled_cross_market),
            "enforce_no_prior_prices": bool(enforce_no_prior_prices), "enforce_no_price_containing": bool(enforce_no_price_containing),
            "win_prep": {"fixed_by_rule": wp["fixed_by_rule"]}, "global_series_by_col": global_series_by_col,
            "train_rows_ref": list(train_rows), "cal_rows_ref": cal_rows_ref, "fit_obj": fit_obj, "fixed_m_df": df_m,
            "l2_weight_decay": float(best_hp["l2_weight_decay"]), "n_params": n_par,
            "cal_r_m": rm, "cal_r_z_pos": rz, "cal_pos_mask": cal_pos_mask, "cal_w_tr": cal_w_tr, "cal_m_tr": cal_m_tr,
            "calibration_residual_mode": cal_mode,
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
        from stages.stage6_locked_test import build_frozen_scale_covariate_matrices
        Sd_tr, _, _, _ = build_frozen_scale_covariate_matrices(train_rows, train_rows[:1], np, sp_stats)
        in_sp = _build_inner_cv_splits(train_rows, w_tr, "tb", min_train_rows=12, np=np)
        sel_obj = select_features_inside_fold(blocks, train_rows, m_tr, w_tr, is_tw_tr, in_sp, Sd_tr=Sd_tr, fixed_m_df=df_m, pooled_cross_market=pooled_cross_market, max_selected_features=max_selected_features, seed=int(seed))
        sel = list(sel_obj["selected_features"])
        Xm, Xt, Om, Xf, ne_tr = sel_obj["X_metrics_tr"], sel_obj["X_tail_tr"], sel_obj["obs_mask_tr"], sel_obj["X_flags_tr"], sel_obj["ne_skip_tr"]
    else:
        sel = [c for c in cols if c in blocks]
        Xm = np.column_stack([blocks[c]["m_tr"] for c in sel])
        Xt = np.column_stack([blocks[c]["tz_tr"] for c in sel])
        Om = np.column_stack([blocks[c]["obs_tr"] for c in sel])
        fl = [blocks[c]["f_tr"] for c in sel if blocks[c]["f_tr"].shape[1] > 0]
        Xf = np.concatenate(fl, axis=1) if fl else np.zeros((len(train_rows), 0))
        ne_tr = next((blocks[c]["ne_skip_tr"] for c in sel if blocks[c]["ne_skip_tr"] is not None), None)
    if topology == "bp_fs_plain_ridge":
        Xa = np.concatenate([Xm, Xf], axis=1) if Xf.shape[1] > 0 else Xm
        fit_obj = _fit_predict_ridge_core(Xa, m_tr, w_tr, Xa[:1], ne_skip_tr=ne_tr, ne_skip_te=ne_tr[:1] if ne_tr is not None else None, l2_lambda=l2_weight_decay, np=np)
        rm_in, rz_in = m_tr - fit_obj["pred_m_tr"], z_tr[pos_m] - fit_obj["pred_z_tr"][pos_m]
        n_par = int(fit_obj.get("n_params", 2 * Xa.shape[1] + 2))
    else:
        fit_obj = fit_bp_gated_model(Xm, Om, m_tr, w_tr, X_tail_tr=Xt, X_flags_tr=Xf, ne_skip_tr=ne_tr, topology=topology, tau_p=tau_p, tau_frac=tau_frac, fixed_m_df=df_m, l2_weight_decay=l2_weight_decay, maxiter=outer_maxiter, seed=seed, np=np, sp_opt=sp_opt)
        pr = predict_bp_gated_model(fit_obj, Xm, Om, X_tail=Xt, X_flags=Xf, ne_skip=ne_tr, np=np)
        rm_in, rz_in = m_tr - pr["pred_m"], z_tr[pos_m] - pr["pred_z"][pos_m]
        n_par = int(fit_obj.get("n_params", 0))

    rm, rz, cal_pos_mask, cal_w_tr, cal_m_tr, cal_rows_ref = rm_in, rz_in, pos_m, w_tr, m_tr, list(train_rows)
    cal_idx = np.arange(n_all, dtype=np.int64)
    cal_mode = "in_sample_fallback_small_n" if use_oof_residual_calibration else "in_sample_disabled"
    if use_oof_residual_calibration and len(train_rows) >= 40:
        if in_sp is None:
            in_sp = _build_inner_cv_splits(train_rows, w_tr, "tb", min_train_rows=12, np=np)
        if len(in_sp) >= 2:
            oof_m = np.full(len(train_rows), np.nan, dtype=np.float64)
            oof_z = np.full(len(train_rows), np.nan, dtype=np.float64)
            Xa_all = (np.concatenate([Xm, Xf], axis=1) if Xf.shape[1] > 0 else Xm) if topology == "bp_fs_plain_ridge" else None
            for fk, (itr, iva) in enumerate(in_sp):
                if topology == "bp_fs_plain_ridge":
                    rr_i = _fit_predict_ridge_core(Xa_all[itr], m_tr[itr], w_tr[itr], Xa_all[iva], ne_skip_tr=ne_tr[itr] if ne_tr is not None else None, ne_skip_te=ne_tr[iva] if ne_tr is not None else None, l2_lambda=l2_weight_decay, np=np)
                    oof_m[iva], oof_z[iva] = rr_i["pred_m_te"], rr_i["pred_z_te"]
                else:
                    fi = fit_bp_gated_model(Xm[itr], Om[itr], m_tr[itr], w_tr[itr], X_tail_tr=Xt[itr], X_flags_tr=Xf[itr], ne_skip_tr=ne_tr[itr] if ne_tr is not None else None, topology=topology, tau_p=tau_p, tau_frac=tau_frac, fixed_m_df=df_m, l2_weight_decay=l2_weight_decay, maxiter=inner_maxiter, seed=int(seed) + fk, np=np, sp_opt=sp_opt)
                    pi = predict_bp_gated_model(fi, Xm[iva], Om[iva], X_tail=Xt[iva], X_flags=Xf[iva], ne_skip=ne_tr[iva] if ne_tr is not None else None, np=np)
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
    best_hp = {"l2_weight_decay": float(l2_weight_decay)} if topology == "bp_fs_plain_ridge" else {"tau_p": float(tau_p), "tau_frac": float(tau_frac), "l2_weight_decay": float(l2_weight_decay)}
    return {
        "model_id": MODEL_ID, "topology": str(topology), "selected_features": sel,
        "cutoff_month": str(cutoff_month), "pooled_cross_market": bool(pooled_cross_market),
        "enforce_no_prior_prices": bool(enforce_no_prior_prices), "enforce_no_price_containing": bool(enforce_no_price_containing),
        "win_prep": {"fixed_by_rule": wp["fixed_by_rule"]}, "global_series_by_col": global_series_by_col,
        "train_rows_ref": list(train_rows), "cal_rows_ref": cal_rows_ref, "fit_obj": fit_obj, "fixed_m_df": df_m,
        "l2_weight_decay": float(l2_weight_decay), "n_params": n_par,
        "cal_r_m": rm, "cal_r_z_pos": rz, "cal_pos_mask": cal_pos_mask, "cal_w_tr": cal_w_tr, "cal_m_tr": cal_m_tr,
        "calibration_residual_mode": cal_mode,
        "is_refit_variant": bool(is_refit_variant),
        "hparam_selection_mode": "fixed_arguments", "inner_cv_kind": "tb",
        "n_inner_splits": int(len(in_sp)) if in_sp is not None else 0, "inner_cv_best_score": None,
        "best_hparams": best_hp, "cal_idx": cal_idx,
        "calibration_row_coverage": float(cal_idx.size) / float(max(n_all, 1)),
    }


def predict_frozen_best_practices_model_on_rows(frozen_model, eval_rows):
    """Predicts `(pred_m, pred_z = pred ln w)` for `eval_rows` (one value per row, in row order) from a frozen best-practices Cell 46 model, using only the frozen training-cutoff scalers, ECDF tail references and fitted weights. The ONE prediction path: `score_frozen_best_practices_model_on_rows` calls it. `gate_trigger_mask` is a boolean array, one value per evaluation row, True where the abnormal gate fired for the row (the `row_triggered` mask of `compute_empirical_rank_gate_mask`, whose mean the cross-validation driver reports as the gate trigger rate); it is None for `bp_fs_plain_ridge`, which has no gate. Also returns what the scorer needs next (`n_params`, `df_eff`, `feature_names`, `X_metrics_te`, `obs_mask_te`). Pure function."""
    np, sp_stats, _, _ = _require_scientific_stack()
    sel = list(frozen_model["selected_features"])
    tr_rows = frozen_model["train_rows_ref"]
    blocks = prepare_locked_pool_blocks_with_tail_z(
        sel, tr_rows, eval_rows, win_prep=frozen_model["win_prep"], global_series_by_col=frozen_model["global_series_by_col"],
        cutoff_month=frozen_model["cutoff_month"], pooled_cross_market=frozen_model["pooled_cross_market"],
        enforce_no_prior_prices=frozen_model.get("enforce_no_prior_prices", False),
        enforce_no_price_containing=frozen_model.get("enforce_no_price_containing", False),
        np=np, sp_stats=sp_stats,
    )
    sel_ok = [c for c in sel if c in blocks]
    Xm_tr = np.column_stack([blocks[c]["m_tr"] for c in sel_ok])
    Xm_te = np.column_stack([blocks[c]["m_te"] for c in sel_ok])
    Xt_te = np.column_stack([blocks[c]["tz_te"] for c in sel_ok])
    Om_te = np.column_stack([blocks[c]["obs_te"] for c in sel_ok])
    fl_tr = [blocks[c]["f_tr"] for c in sel_ok if blocks[c]["f_tr"].shape[1] > 0]
    fl_te = [blocks[c]["f_te"] for c in sel_ok if blocks[c]["f_te"].shape[1] > 0]
    Xf_tr = np.concatenate(fl_tr, axis=1) if fl_tr else np.zeros((len(tr_rows), 0))
    Xf_te = np.concatenate(fl_te, axis=1) if fl_te else np.zeros((len(eval_rows), 0))
    ne_tr = next((blocks[c]["ne_skip_tr"] for c in sel_ok if blocks[c]["ne_skip_tr"] is not None), None)
    ne_te = next((blocks[c]["ne_skip_te"] for c in sel_ok if blocks[c]["ne_skip_te"] is not None), None)
    topo = frozen_model["topology"]
    if topo == "bp_fs_plain_ridge":
        Xa_tr = np.concatenate([Xm_tr, Xf_tr], axis=1) if Xf_tr.shape[1] > 0 else Xm_tr
        Xa_te = np.concatenate([Xm_te, Xf_te], axis=1) if Xf_te.shape[1] > 0 else Xm_te
        m_tr = np.array([float(r["m_direction"]) for r in tr_rows], dtype=np.float64)
        w_tr = np.array([float(r["w_gap"]) for r in tr_rows], dtype=np.float64)
        l2_v = float(frozen_model.get("l2_weight_decay", 10.0))
        rr = _fit_predict_ridge_core(Xa_tr, m_tr, w_tr, Xa_te, ne_skip_tr=ne_tr, ne_skip_te=ne_te, l2_lambda=l2_v, np=np)
        pm_te, pz_te = rr["pred_m_te"], rr["pred_z_te"]
        n_par = int(rr["n_params"])
        if Xa_tr.shape[1] > 0:
            Xc = Xa_tr - np.mean(Xa_tr, axis=0, keepdims=True)
            sv = np.linalg.svd(Xc, compute_uv=False)
            df_eff = 2.0 * (float(np.sum((sv * sv) / (sv * sv + l2_v))) + 1.0)
        else:
            df_eff = 2.0
        gate_mask = None
    else:
        pr = predict_bp_gated_model(frozen_model["fit_obj"], Xm_te, Om_te, X_tail=Xt_te, X_flags=Xf_te, ne_skip=ne_te, np=np)
        pm_te, pz_te = pr["pred_m"], pr["pred_z"]
        n_par = int(frozen_model["fit_obj"].get("n_params", 0))
        df_eff = float(n_par)
        gate_mask = np.asarray(pr["gate"]["row_triggered"], dtype=bool)
    return {"pred_m": pm_te, "pred_z": pz_te, "gate_trigger_mask": gate_mask, "n_params": n_par, "df_eff": df_eff, "feature_names": sel_ok, "X_metrics_te": Xm_te, "X_extrap_z_te": Xt_te, "obs_mask_te": Om_te}


def score_frozen_best_practices_model_on_rows(
    frozen_model,
    eval_rows,
    entity_master_rows,
    *,
    eval_quadrant="Q4_18",
    view_key="h1",
    feasible_pool_overrides=None,
    option3b_overrides=None,
    tw_test_subset="tw_test_a",
    is_refit_variant=None,
    include_pai_diagnostics=True,
    seed=20261220,
    entry_id=None,
    complexity_rank=None,
):
    """Scores a frozen best-practices Cell 46 model strictly forward on `eval_rows` using frozen training-cutoff W5_2004 scalers and ECDF tail references. `entry_id=None` keeps the entry id `cell46_bp::<eval_quadrant>::<topology>` and `complexity_rank=None` keeps the rank of `MODEL_COMPLEXITY_RANK`; a given value is passed to `score_frozen_predictions_stage6` instead. Pure function."""
    from stages.stage6_locked_test import build_frozen_scale_covariate_matrices, score_frozen_predictions_stage6
    np, sp_stats, _, _ = _require_scientific_stack()
    tr_rows = frozen_model["train_rows_ref"]
    pred = predict_frozen_best_practices_model_on_rows(frozen_model, eval_rows)
    pm_te, pz_te, n_par, df_eff, sel_ok, X_extrap_te, Om_te = pred["pred_m"], pred["pred_z"], pred["n_params"], pred["df_eff"], pred["feature_names"], pred["X_extrap_z_te"], pred["obs_mask_te"]
    topo = frozen_model["topology"]
    S_d4c_cal, S_d4c_te, S_mcap_cal, S_mcap_te = build_frozen_scale_covariate_matrices(frozen_model.get("cal_rows_ref", tr_rows), eval_rows, np, sp_stats)
    macro_set = set(MACRO_PANEL_COLUMNS) - NON_FEATURE_ALIGNED_COLS
    refit_flag = bool(frozen_model.get("is_refit_variant", False)) if is_refit_variant is None else bool(is_refit_variant)
    out = score_frozen_predictions_stage6(
        entry_id=f"cell46_bp::{eval_quadrant}::{topo}" if entry_id is None else str(entry_id),
        model_id=MODEL_ID,
        topology=topo,
        complexity_rank=int(MODEL_COMPLEXITY_RANK.get(topo, 2)) if complexity_rank is None else int(complexity_rank),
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
        obs_mask_te=Om_te,
        macro_cols_set=macro_set,
        is_refit_variant=refit_flag,
        include_pai_diagnostics=include_pai_diagnostics,
        tw_test_subset=tw_test_subset,
        seed=seed,
    )
    out["calibration_residual_mode"] = frozen_model.get("calibration_residual_mode", "in_sample")
    return out


def evaluate_frozen_best_practices_model_on_authorized_quadrant(
    repo_root,
    frozen_model,
    quadrant_key,
    view_key="h1",
    *,
    score_rows=True,
    allow_ready_stub_if_unaligned=True,
    feasible_pool_overrides=None,
    tw_test_subset="tw_test_a",
    include_pai_diagnostics=True,
):
    """Fail-closed evaluation gate refusing ANY quadrant not unlocked in `opening_ledger.tsv` (`authorized_open` + `authorized_locked_test`) and scoring forward-only when aligned tables exist."""
    from stages.stage6_locked_test import load_authorized_stage6_quadrant_rows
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
        return {"status": "authorized_ready", "model_id": MODEL_ID, "quadrant": q_k, "view": view_key, "topology": str(frozen_model.get("topology", ""))}
    try:
        eval_rows, em_rows = load_authorized_stage6_quadrant_rows(paths, q_k, view_key, tw_test_subset=tw_test_subset)
    except FileNotFoundError:
        if allow_ready_stub_if_unaligned:
            return {"status": "authorized_ready", "model_id": MODEL_ID, "quadrant": q_k, "view": view_key, "topology": str(frozen_model.get("topology", ""))}
        raise
    return score_frozen_best_practices_model_on_rows(
        frozen_model, eval_rows, em_rows, eval_quadrant=q_k, view_key=view_key,
        feasible_pool_overrides=feasible_pool_overrides, tw_test_subset=tw_test_subset,
        include_pai_diagnostics=include_pai_diagnostics,
    )


def _load_authorized_open_view_tables(repo_root, quadrant, view_key, pool_columns):
    """Reads `opening_ledger.tsv`, refuses (LockViolationError, before any data table is opened) a quadrant that the ledger does not list as an authorized open quadrant, then loads the rows of `(quadrant, view_key)`, the entity master, and the macro series of the columns of `pool_columns` up to the quadrant's cutoff month. The ONE loading path: the cross-validation worker `_bp_worker` and `load_best_practices_training_inputs_of_authorized_quadrant` both call it. Reads files; changes nothing."""
    root = find_repo_root(repo_root)
    paths = build_project_paths(root)
    locks_dir, aligned_dir = paths["processed_dir"] / "locks", paths["processed_dir"] / "aligned_base"
    ledger = inspect_authorized_open_quadrants(locks_dir / "opening_ledger.tsv")
    if quadrant not in ledger["authorized_open"]:
        raise LockViolationError(f"Refused sealed quadrant {quadrant!r}")
    g_v5 = paths["pipeline_dir"] / "gate1_parameters_v5.json"
    g_doc = json.loads(g_v5.read_text(encoding="utf-8")) if g_v5.is_file() else {}
    fov = g_doc.get("decisions", {}).get("G1-03_frame_definition", {}).get("s05_feasible_pool_override")
    loaded = _load_authorized_open_views_and_suite5(entity_master_path=locks_dir / "entity_master_v1.tsv", tier1_path=aligned_dir / "aligned_tier1_train.tsv", tier2_path=aligned_dir / "aligned_tier2_train.tsv", score_quadrants=[quadrant], authorized_open=ledger["authorized_open"])
    cols = pool_columns
    macro_set = set(MACRO_PANEL_COLUMNS) - NON_FEATURE_ALIGNED_COLS
    wm_cols = tuple(c for c in cols if c in macro_set and c not in GLOBAL_MACRO_COLS)
    gm_cols = tuple(c for c in cols if c in GLOBAL_MACRO_COLS)
    cutoff = QUADRANT_CUTOFF_MONTH[quadrant]
    m_ser = load_precutoff_macro_series_by_economy(aligned_dir / "macro_monthly_panel.tsv", cutoff_month=cutoff, columns=wm_cols) if wm_cols else {}
    g_ser = _load_global_month_series(aligned_dir / "macro_monthly_panel.tsv", gm_cols, cutoff_month=cutoff) if gm_cols else {}
    return {
        "rows": loaded["stored_views"][quadrant].get(view_key, []), "entity_master_rows": loaded["entity_master_rows"],
        "feasible_pool_overrides": fov if isinstance(fov, dict) else None,
        "macro_series_by_eco": m_ser, "global_series_by_col": g_ser, "cutoff_month": cutoff,
    }


def _bp_worker(task):
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"
    cols = task["pool_columns"]
    vk = task["view_key"]; tier, hm = VIEW_KEY_TO_TIER_AND_HORIZON["tier1"] if vk == "tier1" else VIEW_KEY_TO_TIER_AND_HORIZON["h1"]
    tb = _load_authorized_open_view_tables(task["repo_root"], task["quadrant"], vk, cols)
    res = evaluate_bp_ladder_on_view(
        tb["rows"], tb["entity_master_rows"],
        tb["feasible_pool_overrides"], tb["macro_series_by_eco"], tb["global_series_by_col"], cols,
        tier=tier, horizon_months=hm, cutoff_month=tb["cutoff_month"], market_subset=task["market_subset"],
        pooled_cross_market=task["pooled"], enforce_no_prior_prices=task["npp"], enforce_no_price_containing=task["npc"],
        topologies=task["topologies"], inner_maxiter=task["inner_maxiter"], outer_maxiter=task["outer_maxiter"], seed=task["seed"],
    )
    return task["track_name"], vk, res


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


def load_best_practices_training_inputs_of_authorized_quadrant(repo_root, *, track_name, view_key, train_quadrant="Q1_18"):
    """Loads what a frozen fit of one track needs and fits nothing. In this order: (1) refuses, before any file is opened, a `train_quadrant` other than `Q1_18` / `Q1_22` (LockViolationError for another quadrant of the design, ValueError for an unknown name), a `view_key` other than `tier1` / `h1`, and a `track_name` that is not in `TRACK_SPECS`; (2) reads `opening_ledger.tsv` and raises LockViolationError, before any data table is opened, unless the ledger lists `train_quadrant` as an authorized open quadrant; (3) loads the training rows of the view, the entity master and the macro series by the loading path of the cross-validation worker, with the cutoff month of `QUADRANT_CUTOFF_MONTH`; (4) keeps the rows of the track's market as the driver does. `view_key` `tier1` is tier 1 at horizon 0 and `h1` is tier 2 at horizon 1. `fit_keyword_arguments` holds the keyword arguments of `fit_frozen_best_practices_model` that the track determines. Reads files; changes nothing; prints nothing."""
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
    tb = _load_authorized_open_view_tables(repo_root, q_k, view_key, pool_cols)
    mkt = str(market or "ALL").strip().upper()
    rows = tb["rows"]
    if mkt != "ALL":
        rows = [r for r in rows if str(r.get("jurisdiction_exchange") or "").strip().upper() == mkt]
    return {
        "train_rows": list(rows), "entity_master_rows": tb["entity_master_rows"],
        "macro_series_by_eco": tb["macro_series_by_eco"], "global_series_by_col": tb["global_series_by_col"],
        "cutoff_month": tb["cutoff_month"], "tier": VIEW_KEY_TO_TIER_AND_HORIZON[view_key][0], "view_key": str(view_key),
        "train_quadrant": q_k, "variant_or_track": str(track_name), "market_subset": mkt,
        "fit_keyword_arguments": {"pool_columns": tuple(pool_cols), "pooled_cross_market": bool(pooled), "enforce_no_prior_prices": bool(npp), "enforce_no_price_containing": bool(npc)},
    }


def fit_frozen_best_practices_on_authorized_training_quadrant(
    repo_root,
    *,
    track_name,
    topology="bp_fs_cell46_tanh_128",
    view_key,
    train_quadrant="Q1_18",
    hparam_selection="inner_cv",
    inner_cv_kind="tb",
    inner_maxiter=35,
    outer_maxiter=150,
    is_refit_variant=False,
    seed=20261220,
    tau_p_grid=DEFAULT_TAU_P_GRID,
    tau_frac_grid=DEFAULT_TAU_FRAC_GRID,
    l2_grid=DEFAULT_L2_GRID,
    ridge_l2_grid=DEFAULT_RIDGE_L2_GRID,
    max_selected_features=DEFAULT_MAX_SELECTED_FEATURES,
):
    """Fits one frozen best-practices Cell 46 model on the training rows of an authorized training quadrant: `load_best_practices_training_inputs_of_authorized_quadrant` (all refusals and the loading), then `fit_frozen_best_practices_model` with the quadrant's cutoff month. Refuses (ValueError) fewer than 20 training rows or fewer than 5 training companies, the minimum below which the cross-validation driver evaluates nothing. Returns the dictionary of the frozen fit plus `train_quadrant`, `view_key`, `variant_or_track`, `market_subset`, `n_train_rows`, `n_train_companies`, `n_tw_train_companies`, `n_us_train_companies`, `train_row_keys_sha256`. Reads files; changes nothing; prints nothing."""
    loaded = load_best_practices_training_inputs_of_authorized_quadrant(repo_root, track_name=track_name, view_key=view_key, train_quadrant=train_quadrant)
    train_rows = loaded["train_rows"]
    counts = _count_training_companies(train_rows)
    if len(train_rows) < 20 or counts["n_train_companies"] < 5:
        raise ValueError(f"Refused: {len(train_rows)} training rows of {counts['n_train_companies']} companies; the minimum is 20 rows of 5 companies")
    frozen = fit_frozen_best_practices_model(
        train_rows, loaded["macro_series_by_eco"], loaded["global_series_by_col"],
        cutoff_month=loaded["cutoff_month"], **loaded["fit_keyword_arguments"],
        topology=topology, hparam_selection=hparam_selection, inner_cv_kind=inner_cv_kind,
        inner_maxiter=inner_maxiter, outer_maxiter=outer_maxiter, is_refit_variant=is_refit_variant, seed=seed,
        tau_p_grid=tau_p_grid, tau_frac_grid=tau_frac_grid, l2_grid=l2_grid, ridge_l2_grid=ridge_l2_grid, max_selected_features=max_selected_features,
    )
    out = dict(frozen)
    out.update({
        "train_quadrant": loaded["train_quadrant"], "view_key": loaded["view_key"], "variant_or_track": loaded["variant_or_track"],
        "market_subset": loaded["market_subset"], "n_train_rows": int(len(train_rows)),
        "train_row_keys_sha256": _sha256_of_training_row_keys(train_rows),
    })
    out.update(counts)
    return out


def run_all_tracks_suite(repo_root, *, views=DEFAULT_VIEWS, topologies=DEFAULT_TOPOLOGIES, inner_maxiter=35, outer_maxiter=150, max_workers=8, output_json=None, seed=20261220):
    root = find_repo_root(repo_root)
    paths = build_project_paths(root)
    out_dir = paths["processed_dir"] / "model_preprocessed" / MODEL_ID
    out_dir.mkdir(parents=True, exist_ok=True)
    out_p = Path(output_json) if output_json is not None else (out_dir / "cell46_best_practices_all_tracks_q1_18.json")
    specs = list(TRACK_SPECS)
    tasks = [{"repo_root": str(root), "track_name": tn, "pool_columns": tc, "market_subset": mk, "pooled": po, "npp": npp, "npc": npc, "quadrant": "Q1_18", "view_key": vk, "topologies": topologies, "inner_maxiter": inner_maxiter, "outer_maxiter": outer_maxiter, "seed": seed} for tn, tc, mk, po, npp, npc in specs for vk in views]
    nw = max(1, min(8, int(max_workers)))
    if nw <= 1 or len(tasks) <= 1:
        pairs = [_bp_worker(t) for t in tasks]
    else:
        with concurrent.futures.ProcessPoolExecutor(max_workers=nw) as pool:
            pairs = list(pool.map(_bp_worker, tasks))
    tracks = {}
    for tn, vk, res in pairs:
        tracks.setdefault(tn, {"market_subset": res.get("market_subset"), "pooled_cross_market": res.get("pooled_cross_market"), "candidate_pool": res.get("candidate_pool"), "quadrants": {"Q1_18": {}}})
        tracks[tn]["quadrants"]["Q1_18"][vk] = res
    suite = {
        "schema_version": "cell46_best_practices_all_tracks_v1",
        "model_id": MODEL_ID,
        "generated_at_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "primary_scale_head": PRIMARY_SCALE_HEAD,
        "model_grading_cost_rule": MODEL_GRADING_COST_RULE,
        "collection_cost_excluded_from_model_grading": True,
        "selected_views": list(views),
        "locked_test_rows_read": 0, "post_2018_value_rows_read": 0,
        "tracks": tracks,
    }
    assert_no_private_identifiers(suite)
    ser = json.dumps(suite, indent=2, sort_keys=True)
    if HOME_LEAK_RE.search(ser):
        raise RuntimeError("Privacy violation: /home/ path detected")
    out_p.write_text(ser + "\n", encoding="utf-8")
    return suite


def run_self_test():
    """SIMULATED gradient check across all best-practices Option 2A MLE topologies plus §3.5 refusal checks. Pure function."""
    np, _, _, _ = _require_scientific_stack()
    rng = np.random.default_rng(20261220)
    n, dm, df, hd = 18, 4, 2, 5
    Xm = rng.normal(0.0, 1.2, size=(n, dm)); Mm = rng.random(size=(n, dm)) > 0.1; Xm = np.where(Mm, Xm, 0.0)
    Xf = (rng.random(size=(n, df)) > 0.5).astype(np.float64)
    sc = [np.sort(Xm[Mm[:, j], j]) for j in range(dm)]
    g = compute_empirical_rank_gate_mask(Xm, Mm, tau_p=0.25, tau_frac=0.20, train_sorted_cols=sc, np=np)
    Ys = rng.normal(0.0, 1.0, size=(n, 2)); wt = np.full((n, 2), 1.0 / n); wt[:2, 1] = 0.0
    errs = {}
    for topo in ("bp_fs_gated_linear", "bp_fs_cell46_tanh_16", "bp_fs_cell46_tanh_128"):
        di = dm + df
        np_c = dm + (di * 2 + 2 if topo == "bp_fs_gated_linear" else (di * 2 + 2 + di * hd + hd + hd * 2 if topo == "bp_fs_cell46_tanh_16" else di * hd + hd + hd * 2 + 2)) + 2
        th = rng.normal(0.0, 0.25, size=np_c)
        _, ga = bp_mle_loss_and_grad(th, Xm, Xf, g["active_boost_mask"], Ys, wt, hidden_dim=hd, topology=topo, fixed_m_df=4.5, np=np)
        gn = np.zeros_like(th); eps = 1e-6
        for k in range(np_c):
            tp, tm = th.copy(), th.copy(); tp[k] += eps; tm[k] -= eps
            lp, _ = bp_mle_loss_and_grad(tp, Xm, Xf, g["active_boost_mask"], Ys, wt, hidden_dim=hd, topology=topo, fixed_m_df=4.5, np=np)
            lm, _ = bp_mle_loss_and_grad(tm, Xm, Xf, g["active_boost_mask"], Ys, wt, hidden_dim=hd, topology=topo, fixed_m_df=4.5, np=np)
            gn[k] = (lp - lm) / (2.0 * eps)
        rel = float(np.max(np.abs(ga - gn) / np.maximum(1.0, np.abs(gn))))
        assert rel < 1e-6, f"Gradient mismatch {topo}: {rel}"
        errs[topo] = rel
    return {"status": "SIMULATED_SELF_TEST_PASSED", "grad_max_rel_err": errs}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Best-practices feature-selected Cell 46 model workspace.")
    parser.add_argument("--repo-root", default=None)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--run-all-tracks", action="store_true")
    parser.add_argument("--views", default=",".join(DEFAULT_VIEWS))
    parser.add_argument("--max-workers", type=int, default=8)
    parser.add_argument("--inner-maxiter", type=int, default=35)
    parser.add_argument("--outer-maxiter", type=int, default=150)
    parser.add_argument("--output-json", default=None)
    args = parser.parse_args(argv)
    if args.self_test:
        print(json.dumps(run_self_test(), indent=2, sort_keys=True))
        return 0
    root = find_repo_root(args.repo_root); paths = build_project_paths(root)
    views = tuple(v.strip() for v in args.views.split(",") if v.strip())
    for vk in views:
        if vk not in ALLOWED_VIEWS:
            raise ValueError(f"Refused: active scope strictly {sorted(ALLOWED_VIEWS)}, got {vk!r}")
    if args.run_all_tracks and not args.dry_run:
        rep = run_all_tracks_suite(root, views=views, inner_maxiter=args.inner_maxiter, outer_maxiter=args.outer_maxiter, max_workers=args.max_workers, output_json=args.output_json)
        print(json.dumps({"status": "ok", "model_id": MODEL_ID, "tracks": sorted(rep["tracks"]), "locked_test_rows_read": 0, "post_2018_value_rows_read": 0}, indent=2))
        return 0
    ledger = inspect_authorized_open_quadrants(paths["processed_dir"] / "locks" / "opening_ledger.tsv")
    print(json.dumps({
        "model_id": MODEL_ID, "mode": "dry_run_ready",
        "authorized_open_quadrants": ledger["authorized_open"],
        "closed_open_quadrants": ledger["closed_open"],
        "sealed_locked_test_quadrants": ledger["sealed_locked_test"],
        "tracks": [t[0] for t in TRACK_SPECS],
        "topologies": list(DEFAULT_TOPOLOGIES),
        "locked_test_rows_read": 0, "post_2018_value_rows_read": 0,
    }, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
