"""Isolated model workspace implementing the student's literal, unmitigated W6 Cell 46 design (flaws, mistakes, and lapses included) strictly for honest apples-to-apples comparison on open Q1_18 (<= 2018-12, Tier 1 [h = 0] and Tier 2 [h = 1]) with fail-closed locked-test readiness.

Written on 2026-12-20 (Gemini 4 Neon in Google Antigravity) per student request to evaluate how the student's original Cell 46 model performs under its literal design choices, without importing sibling model workspaces (canonical read-only `Data pipeline/` shared modules only). Outputs route strictly to git-ignored `Data Downloads/Pipeline data/processed/model_preprocessed/cell46_literal_as_designed/`.

Literal design lapses faithfully preserved (Decision Log Entry 298, Write-up Text.md L29-L33):
1. Plain pooled training-fold mean/SD z-scoring on raw values (NO W5_2004 within-economy de-confounding, NO robust_softsign ratio smoothing, NO Option M-A macro smoothing, NO input clipping).
2. Unfiltered missingness indicator flags (NO |r(miss, is_TW)| < 0.30 anti-jurisdiction filter).
3. Fixed step-function abnormal gate thresholds (tau_p = 0.20 two-sided Gaussian tail [10% low + 10% high], tau_frac = 0.20 [80% normal]) with ZERO grid search over (tau_p, tau_frac), faithfully reflecting zero gradients of step functions.
4. Gaussian MSE training loss (`loss_mode = "gaussian_mse"`) without an integrated Student-t / Hurdle-LogNormal variance head (scored apples-to-apples afterward on Option 2A IPW log10 likelihood with `homo_no_lag` flagged as the primary scale matching the literal omitted-variance design, alongside `het_mcap_only_no_lag` and `het_locked_d4c_uses_lag1_w_in_scale_only`).
5. Student's exact feature sets: 8 Joint TW+US (including negative control C1 `imf_real_gdp_growth` and 5 annual `imf_*` series) and 14 US-Adapted (adding `us_rdpi_12m_pct`, `operating_margin`, `gross_profitability`, and the exact collinear accounting triple `debt_to_assets`, `net_debt_to_assets`, `cash_to_assets`). `is_TW` remains unconditionally banned as a direct input column.
6. Includes BOTH `literal_tanh_128` (revised W6 Cell 46: 128 tanh -> 2 linear) and `literal_legacy_3layer` (initial Entry 290 design: redundant 128 linear -> 128 tanh -> 2 linear), alongside `literal_gated_linear` and `literal_plain_ridge`.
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
from core.stage5_cross_hazard_interaction_diagnostics import _precompute_view_cv_context
from core.stage5_feature_target_correlation import (
    CATEGORICAL_CODE_COLS,
    H4_SENSITIVITY_ONLY_COLS,
    NON_FEATURE_ALIGNED_COLS,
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
from core.stage5_locked_mitigation_and_macro_diagnostics import _build_scale_cov_matrices
from core.stage5_nonlinear_mitigation_diagnostics import (
    _compute_binary_roc_auc_and_bss,
    _require_nonlinear_stack,
    score_option2a_predictions_both_scales,
)
from core.stage5_selective_smoothing_and_h2_confidence_diagnostics import (
    compute_fast_pit_coverages_50_90_95,
    compute_paired_comparison_with_confidence,
)
from stages.stage3_align import ALIGNED_TIER2_COLUMNS
from stages.stage3_evaluate import _estimate_fold_student_t_df, _month_to_int

MODEL_ID = "cell46_literal_as_designed"
PRIMARY_SCALE_HEAD = "homo_no_lag"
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

DEFAULT_JOINT_TW_US_FEATURES = (
    "imf_real_gdp_growth",
    "home_m2_12m_pct",
    "home_cb_balance_sheet_12m_pct",
    "imf_gov_revenue_gdp",
    "imf_gov_balance_gdp",
    "imf_gov_debt_gdp",
    "imf_current_account_gdp",
    "share_issuance_12m",
)
DEFAULT_US_ADAPTED_FEATURES = DEFAULT_JOINT_TW_US_FEATURES + (
    "us_rdpi_12m_pct",
    "operating_margin",
    "gross_profitability",
    "debt_to_assets",
    "net_debt_to_assets",
    "cash_to_assets",
)

MODEL_COMPLEXITY_RANK = {
    "literal_plain_ridge": 1,
    "literal_gated_linear": 2,
    "literal_tanh_128": 4,
    "literal_legacy_3layer": 5,
}
DEFAULT_TOPOLOGIES = (
    "literal_plain_ridge",
    "literal_gated_linear",
    "literal_tanh_128",
    "literal_legacy_3layer",
)
MODEL_GRADING_COST_RULE = "lexicographic_model_complexity_then_feature_count_excluding_collection_cost"

# Fixed un-tuned thresholds from student's Write-up Text.md L33 (10% lower + 10% upper = 20% tail, 80% normal -> 20% trigger)
LITERAL_FIXED_TAU_P = 0.20
LITERAL_FIXED_TAU_FRAC = 0.20
DEFAULT_L2_GRID = (0.01, 0.1, 1.0)
DEFAULT_PLAIN_RIDGE_L2_GRID = (1.0, 10.0, 100.0, 500.0, 2000.0)
MAX_NN_ROWS_GUARD = 50_000
MAX_NN_FEATURES_GUARD = 128


def compute_model_grading_cost_rank(topology, feature_count):
    """Returns lexicographic (model_complexity -> feature_count) parsimony rank excluding collection cost. Pure function."""
    topo = str(topology).strip()
    if topo not in MODEL_COMPLEXITY_RANK:
        raise ValueError(f"Unknown literal topology {topology!r}")
    f_cnt = int(feature_count)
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


def validate_literal_feature_list(feature_columns, *, pooled_cross_market=True):
    """Validates feature list against unconditional is_TW ban and schema existence while preserving student-selected C1, annual IMF, and accounting triple. Pure function."""
    cols = [str(c).strip() for c in feature_columns if str(c).strip()]
    if not cols:
        raise ValueError("feature_columns must be non-empty")
    if len(set(cols)) != len(cols):
        raise ValueError("duplicate feature column names")
    if len(cols) > MAX_NN_FEATURES_GUARD:
        raise ValueError(f"feature count {len(cols)} exceeds {MAX_NN_FEATURES_GUARD}")
    tier2_set = set(ALIGNED_TIER2_COLUMNS)
    for col in cols:
        if col in FORBIDDEN_PREDICTOR_COLS or col in NON_FEATURE_ALIGNED_COLS:
            raise LockViolationError(f"Refused: forbidden predictor column {col!r}")
        if col in CATEGORICAL_CODE_COLS:
            raise ValueError(f"Refused: categorical column {col!r}")
        if col not in tier2_set:
            raise ValueError(f"Refused: unknown column {col!r}")
        if pooled_cross_market and (col in SINGLE_ECONOMY_MACRO_COLS or col in SINGLE_MARKET_FIRM_COLS):
            raise LockViolationError(f"Refused: single-market column {col!r} in pooled mode")
        if col in PRIOR_PRICE_LAG_COLS:
            raise ValueError(f"Refused: prior-price lag column {col!r} violates Cell 46 no-prior-price premise")
    col_set = set(cols)
    if H4_SENSITIVITY_ONLY_COLS.intersection(col_set) and ("home_10y_yield" in col_set and "home_yield_curve" in col_set):
        raise ValueError("Refused: exact yield-curve collinearity violation")
    return tuple(cols)


def _sigmoid_stable(x, np):
    x_c = np.clip(x, -40.0, 40.0)
    return 1.0 / (1.0 + np.exp(-x_c))


def multipliers_from_alpha(alpha, *, max_multiplier=5.0, np=None):
    """Maps unconstrained alpha to abnormal multipliers m_j in (1.0, max_multiplier). Pure function."""
    if np is None:
        np, _, _, _ = _require_scientific_stack()
    a = np.asarray(alpha, dtype=np.float64).ravel()
    sig = _sigmoid_stable(a, np)
    span = float(max_multiplier) - 1.0
    return 1.0 + span * sig, span * sig * (1.0 - sig)


def compute_literal_gaussian_gate_mask(X_z, obs_mask, *, tau_p=LITERAL_FIXED_TAU_P, tau_frac=LITERAL_FIXED_TAU_FRAC, np=None, sp_stats=None):
    """Computes literal fixed-threshold two-sided Gaussian tail abnormal gate on raw pooled z-scores. Pure function."""
    if np is None or sp_stats is None:
        np, sp_stats, _, _ = _require_scientific_stack()
    X_a = np.asarray(X_z, dtype=np.float64)
    M_a = np.asarray(obs_mask, dtype=bool)
    abs_x = np.abs(np.where(M_a, X_a, 0.0))
    p_tail = np.where(M_a, np.clip(2.0 * sp_stats.norm.sf(abs_x), 0.0, 1.0), 1.0)
    is_abn = M_a & (p_tail < float(tau_p))
    obs_cnt = np.sum(M_a, axis=1)
    abn_cnt = np.sum(is_abn, axis=1)
    abn_prop = np.where(obs_cnt > 0, abn_cnt / np.maximum(obs_cnt, 1), 0.0)
    row_trig = (obs_cnt > 0) & (abn_prop >= float(tau_frac) - 1e-12)
    boost = (row_trig[:, None] & is_abn).astype(np.float64)
    return {
        "p_tail": p_tail,
        "is_abnormal": is_abn,
        "abnormal_proportion": abn_prop,
        "row_triggered": row_trig,
        "active_boost_mask": boost,
        "trigger_rate": float(np.mean(row_trig)) if row_trig.size else 0.0,
        "mean_abnormal_prop": float(np.mean(abn_prop)) if abn_prop.size else 0.0,
    }


def prepare_literal_raw_pooled_fold_matrices(feature_columns, tr_rows, te_rows, *, pooled_cross_market=True, np=None):
    """Applies literal unmitigated pooled training-fold mean/SD z-scoring (NO W5_2004, NO robust_softsign, NO Option M-A, NO input clipping, unfiltered missing flags). Pure function."""
    if np is None:
        np, _, _, _ = _require_scientific_stack()
    cols = validate_literal_feature_list(feature_columns, pooled_cross_market=pooled_cross_market)
    n_tr = len(tr_rows)
    n_te = len(te_rows)
    metric_tr, metric_te = [], []
    obs_tr_l, obs_te_l = [], []
    flag_tr, flag_te = [], []
    metric_names, flag_names = [], []
    means, sds = {}, {}

    for col in cols:
        raw_tr = np.array([v if (v := _parse_float_opt(r.get(col))) is not None else math.nan for r in tr_rows], dtype=np.float64)
        raw_te = np.array([v if (v := _parse_float_opt(r.get(col))) is not None else math.nan for r in te_rows], dtype=np.float64)
        o_tr = np.isfinite(raw_tr)
        o_te = np.isfinite(raw_te)
        z_tr = np.zeros(n_tr, dtype=np.float64)
        z_te = np.zeros(n_te, dtype=np.float64)
        if int(np.sum(o_tr)) >= 2:
            mu = float(np.mean(raw_tr[o_tr]))
            sd = float(np.std(raw_tr[o_tr]))
            if not (math.isfinite(sd) and sd > 1e-12):
                sd = 1.0
            z_tr[o_tr] = (raw_tr[o_tr] - mu) / sd
            if np.any(o_te):
                z_te[o_te] = (raw_te[o_te] - mu) / sd
        else:
            mu, sd = 0.0, 1.0
        means[col] = mu
        sds[col] = sd
        metric_tr.append(z_tr)
        metric_te.append(z_te)
        obs_tr_l.append(o_tr)
        obs_te_l.append(o_te)
        metric_names.append(col)
        # Unfiltered raw missingness flag (NO anti-jurisdiction filter!)
        miss_rate = float(1.0 - np.mean(o_tr))
        if 0.0 < miss_rate < 1.0:
            flag_tr.append((~o_tr).astype(np.float64))
            flag_te.append((~o_te).astype(np.float64))
            flag_names.append(f"miss_{col}")

    return {
        "X_metrics_tr": np.column_stack(metric_tr) if metric_tr else np.zeros((n_tr, 0), dtype=np.float64),
        "X_metrics_te": np.column_stack(metric_te) if metric_te else np.zeros((n_te, 0), dtype=np.float64),
        "obs_mask_tr": np.column_stack(obs_tr_l) if obs_tr_l else np.zeros((n_tr, 0), dtype=bool),
        "obs_mask_te": np.column_stack(obs_te_l) if obs_te_l else np.zeros((n_te, 0), dtype=bool),
        "X_flags_tr": np.column_stack(flag_tr) if flag_tr else np.zeros((n_tr, 0), dtype=np.float64),
        "X_flags_te": np.column_stack(flag_te) if flag_te else np.zeros((n_te, 0), dtype=np.float64),
        "metric_names": tuple(metric_names),
        "flag_names": tuple(flag_names),
        "scaler_means": means,
        "scaler_sds": sds,
    }


def _unpack_literal_params(theta, *, d_metrics, d_flags, hidden1, hidden2, topology):
    d_in = int(d_metrics + d_flags)
    idx = 0
    alpha = theta[idx : idx + d_metrics]; idx += d_metrics
    if topology == "literal_gated_linear":
        W_lin = theta[idx : idx + d_in * 2].reshape(d_in, 2); idx += d_in * 2
        b_lin = theta[idx : idx + 2]; idx += 2
        return alpha, {"W_lin": W_lin, "b_lin": b_lin}, idx
    if topology == "literal_tanh_128":
        W2 = theta[idx : idx + d_in * hidden2].reshape(d_in, hidden2); idx += d_in * hidden2
        b2 = theta[idx : idx + hidden2]; idx += hidden2
        W3 = theta[idx : idx + hidden2 * 2].reshape(hidden2, 2); idx += hidden2 * 2
        b3 = theta[idx : idx + 2]; idx += 2
        return alpha, {"W2": W2, "b2": b2, "W3": W3, "b3": b3}, idx
    if topology == "literal_legacy_3layer":
        W1 = theta[idx : idx + d_in * hidden1].reshape(d_in, hidden1); idx += d_in * hidden1
        b1 = theta[idx : idx + hidden1]; idx += hidden1
        W2 = theta[idx : idx + hidden1 * hidden2].reshape(hidden1, hidden2); idx += hidden1 * hidden2
        b2 = theta[idx : idx + hidden2]; idx += hidden2
        W3 = theta[idx : idx + hidden2 * 2].reshape(hidden2, 2); idx += hidden2 * 2
        b3 = theta[idx : idx + 2]; idx += 2
        return alpha, {"W1": W1, "b1": b1, "W2": W2, "b2": b2, "W3": W3, "b3": b3}, idx
    raise ValueError(f"Unknown literal topology {topology!r}")


def _forward_literal(theta, X_metrics, X_flags, boost, *, hidden1, hidden2, topology, max_multiplier, np):
    n, d_metrics = X_metrics.shape
    d_flags = int(X_flags.shape[1]) if X_flags is not None and X_flags.size else 0
    alpha, wm, _ = _unpack_literal_params(theta, d_metrics=d_metrics, d_flags=d_flags, hidden1=hidden1, hidden2=hidden2, topology=topology)
    mult, dmult_da = multipliers_from_alpha(alpha, max_multiplier=max_multiplier, np=np)
    eff_mult = 1.0 + (mult[None, :] - 1.0) * boost
    X_g = X_metrics * eff_mult
    X_in = np.concatenate([X_g, X_flags], axis=1) if d_flags > 0 else X_g
    if topology == "literal_gated_linear":
        return X_in @ wm["W_lin"] + wm["b_lin"][None, :], {"X_in": X_in, "H1": None, "H2": None, "mult": mult, "dmult_da": dmult_da, "eff_mult": eff_mult}, wm
    if topology == "literal_legacy_3layer":
        H1 = X_in @ wm["W1"] + wm["b1"][None, :]
        H2 = np.tanh(H1 @ wm["W2"] + wm["b2"][None, :])
        return H2 @ wm["W3"] + wm["b3"][None, :], {"X_in": X_in, "H1": H1, "H2": H2, "mult": mult, "dmult_da": dmult_da, "eff_mult": eff_mult}, wm
    H2 = np.tanh(X_in @ wm["W2"] + wm["b2"][None, :])
    return H2 @ wm["W3"] + wm["b3"][None, :], {"X_in": X_in, "H1": None, "H2": H2, "mult": mult, "dmult_da": dmult_da, "eff_mult": eff_mult}, wm


def literal_mse_loss_and_grad(
    theta,
    X_metrics,
    X_flags,
    boost,
    Y_std,
    target_weights,
    *,
    hidden1=128,
    hidden2=128,
    topology="literal_tanh_128",
    l2_weight_decay=0.1,
    l2_mult_penalty=0.01,
    max_multiplier=5.0,
    np=None,
):
    """Exact regularized Gaussian MSE objective and analytical gradient for literal Cell 46 topologies. Pure function."""
    if np is None:
        np, _, _, _ = _require_scientific_stack()
    _, d_metrics = X_metrics.shape
    Y_hat, cache, wm = _forward_literal(theta, X_metrics, X_flags, boost, hidden1=hidden1, hidden2=hidden2, topology=topology, max_multiplier=max_multiplier, np=np)
    err = Y_hat - Y_std
    w_t = np.asarray(target_weights, dtype=np.float64)
    data_loss = 0.5 * float(np.sum(w_t * err * err))
    dY = w_t * err
    reg_loss = float(l2_mult_penalty) * float(np.sum((cache["mult"] - 1.0) ** 2))
    dmult_reg = 2.0 * float(l2_mult_penalty) * (cache["mult"] - 1.0)

    if topology == "literal_gated_linear":
        W_lin = wm["W_lin"]
        reg_loss += 0.5 * float(l2_weight_decay) * float(np.sum(W_lin * W_lin))
        dW_lin = cache["X_in"].T @ dY + float(l2_weight_decay) * W_lin
        db_lin = np.sum(dY, axis=0)
        dX_in = dY @ W_lin.T
        dalpha = (np.sum(dX_in[:, :d_metrics] * boost * X_metrics, axis=0) + dmult_reg) * cache["dmult_da"]
        return float(data_loss + reg_loss), np.concatenate([dalpha.ravel(), dW_lin.ravel(), db_lin.ravel()]).astype(np.float64)

    H2, W3, W2 = cache["H2"], wm["W3"], wm["W2"]
    reg_loss += 0.5 * float(l2_weight_decay) * (float(np.sum(W3 * W3)) + float(np.sum(W2 * W2)))
    dW3 = H2.T @ dY + float(l2_weight_decay) * W3
    db3 = np.sum(dY, axis=0)
    dZ2 = (dY @ W3.T) * (1.0 - H2 * H2)
    if topology == "literal_legacy_3layer":
        W1, H1 = wm["W1"], cache["H1"]
        reg_loss += 0.5 * float(l2_weight_decay) * float(np.sum(W1 * W1))
        dW2 = H1.T @ dZ2 + float(l2_weight_decay) * W2
        db2 = np.sum(dZ2, axis=0)
        dH1 = dZ2 @ W2.T
        dW1 = cache["X_in"].T @ dH1 + float(l2_weight_decay) * W1
        db1 = np.sum(dH1, axis=0)
        dX_in = dH1 @ W1.T
        dalpha = (np.sum(dX_in[:, :d_metrics] * boost * X_metrics, axis=0) + dmult_reg) * cache["dmult_da"]
        return float(data_loss + reg_loss), np.concatenate([dalpha.ravel(), dW1.ravel(), db1.ravel(), dW2.ravel(), db2.ravel(), dW3.ravel(), db3.ravel()]).astype(np.float64)

    dW2 = cache["X_in"].T @ dZ2 + float(l2_weight_decay) * W2
    db2 = np.sum(dZ2, axis=0)
    dX_in = dZ2 @ W2.T
    dalpha = (np.sum(dX_in[:, :d_metrics] * boost * X_metrics, axis=0) + dmult_reg) * cache["dmult_da"]
    return float(data_loss + reg_loss), np.concatenate([dalpha.ravel(), dW2.ravel(), db2.ravel(), dW3.ravel(), db3.ravel()]).astype(np.float64)


def fit_literal_model(
    X_metrics_tr,
    obs_mask_tr,
    m_tr,
    w_tr,
    *,
    X_flags_tr=None,
    topology="literal_tanh_128",
    hidden1=128,
    hidden2=128,
    tau_p=LITERAL_FIXED_TAU_P,
    tau_frac=LITERAL_FIXED_TAU_FRAC,
    l2_weight_decay=0.1,
    l2_mult_penalty=0.01,
    max_multiplier=5.0,
    maxiter=150,
    seed=20261220,
    np=None,
    sp_stats=None,
    sp_opt=None,
):
    """Fits one literal Gaussian-MSE Cell 46 topology with fixed (tau_p=0.20, tau_frac=0.20). Pure function."""
    if np is None or sp_stats is None or sp_opt is None:
        np, sp_stats, sp_opt, _ = _require_scientific_stack()
    X_m = np.asarray(X_metrics_tr, dtype=np.float64)
    M_m = np.asarray(obs_mask_tr, dtype=bool)
    n, d_metrics = X_m.shape
    if n > MAX_NN_ROWS_GUARD:
        raise ValueError(f"Row count {n} exceeds {MAX_NN_ROWS_GUARD}")
    X_f = np.zeros((n, 0), dtype=np.float64) if X_flags_tr is None else np.asarray(X_flags_tr, dtype=np.float64)
    d_flags = int(X_f.shape[1])
    m_a = np.asarray(m_tr, dtype=np.float64).ravel()
    w_a = np.asarray(w_tr, dtype=np.float64).ravel()
    pos_m = np.isfinite(w_a) & (w_a > 0.0)
    if int(np.sum(pos_m)) < 5:
        raise ValueError("Insufficient w > 0 training rows")
    z_a = np.where(pos_m, np.log(np.where(pos_m, w_a, 1.0)), 0.0)

    mu_m = float(np.mean(m_a))
    sd_m = max(float(np.std(m_a)), 1e-6)
    mu_z = float(np.mean(z_a[pos_m]))
    sd_z = max(float(np.std(z_a[pos_m])), 1e-6)
    Y_std = np.column_stack([(m_a - mu_m) / sd_m, np.where(pos_m, (z_a - mu_z) / sd_z, 0.0)])
    target_w = np.column_stack([np.full(n, 1.0 / max(n, 1)), np.where(pos_m, 1.0 / max(int(np.sum(pos_m)), 1), 0.0)])

    gate_tr = compute_literal_gaussian_gate_mask(X_m, M_m, tau_p=tau_p, tau_frac=tau_frac, np=np, sp_stats=sp_stats)
    rng = np.random.default_rng(int(seed))
    d_in = d_metrics + d_flags
    alpha0 = np.full(d_metrics, -2.5, dtype=np.float64)
    if topology == "literal_gated_linear":
        th0 = np.concatenate([alpha0, rng.normal(0.0, math.sqrt(1.0 / max(d_in, 1)) * 0.1, size=d_in * 2), np.zeros(2)])
    elif topology == "literal_tanh_128":
        th0 = np.concatenate([alpha0, rng.normal(0.0, math.sqrt(1.0 / max(d_in, 1)), size=d_in * hidden2), np.zeros(hidden2), rng.normal(0.0, math.sqrt(1.0 / max(hidden2, 1)) * 0.1, size=hidden2 * 2), np.zeros(2)])
    elif topology == "literal_legacy_3layer":
        th0 = np.concatenate([alpha0, rng.normal(0.0, math.sqrt(1.0 / max(d_in, 1)), size=d_in * hidden1), np.zeros(hidden1), rng.normal(0.0, math.sqrt(1.0 / max(hidden1, 1)), size=hidden1 * hidden2), np.zeros(hidden2), rng.normal(0.0, math.sqrt(1.0 / max(hidden2, 1)) * 0.1, size=hidden2 * 2), np.zeros(2)])
    else:
        raise ValueError(f"Unknown literal topology {topology!r}")

    def _obj(th):
        return literal_mse_loss_and_grad(
            th, X_m, X_f, gate_tr["active_boost_mask"], Y_std, target_w,
            hidden1=hidden1, hidden2=hidden2, topology=topology,
            l2_weight_decay=l2_weight_decay, l2_mult_penalty=l2_mult_penalty,
            max_multiplier=max_multiplier, np=np,
        )

    opt = sp_opt.minimize(_obj, th0, method="L-BFGS-B", jac=True, options={"maxiter": int(maxiter), "ftol": 1e-9})
    th_hat = np.asarray(opt.x, dtype=np.float64)
    a_hat, _, _ = _unpack_literal_params(th_hat, d_metrics=d_metrics, d_flags=d_flags, hidden1=hidden1, hidden2=hidden2, topology=topology)
    l_mult, _ = multipliers_from_alpha(a_hat, max_multiplier=max_multiplier, np=np)
    return {
        "theta": th_hat,
        "d_metrics": int(d_metrics),
        "d_flags": int(d_flags),
        "hidden1": int(hidden1),
        "hidden2": int(hidden2),
        "topology": str(topology),
        "tau_p": float(tau_p),
        "tau_frac": float(tau_frac),
        "max_multiplier": float(max_multiplier),
        "l2_weight_decay": float(l2_weight_decay),
        "mu_m": mu_m,
        "sd_m": sd_m,
        "mu_z": mu_z,
        "sd_z": sd_z,
        "learned_multipliers": l_mult,
        "train_gate_trigger_rate": gate_tr["trigger_rate"],
        "n_params": int(th_hat.size),
        "optimizer_success": bool(opt.success),
        "optimizer_nit": int(opt.nit),
    }


def predict_literal_model(model, X_metrics, obs_mask, *, X_flags=None, pred_z_clip=(-20.0, 20.0), np=None, sp_stats=None):
    """Predicts (pred_m, pred_z = pred_ln_w) using fitted literal Cell 46 model. Pure function."""
    if np is None or sp_stats is None:
        np, sp_stats, _, _ = _require_scientific_stack()
    X_m = np.asarray(X_metrics, dtype=np.float64)
    M_m = np.asarray(obs_mask, dtype=bool)
    X_f = np.zeros((X_m.shape[0], 0), dtype=np.float64) if X_flags is None else np.asarray(X_flags, dtype=np.float64)
    gate = compute_literal_gaussian_gate_mask(X_m, M_m, tau_p=model["tau_p"], tau_frac=model["tau_frac"], np=np, sp_stats=sp_stats)
    Y_std, cache, wm = _forward_literal(
        model["theta"], X_m, X_f, gate["active_boost_mask"],
        hidden1=model["hidden1"], hidden2=model["hidden2"],
        topology=model["topology"], max_multiplier=model["max_multiplier"], np=np,
    )
    pm = model["mu_m"] + model["sd_m"] * Y_std[:, 0]
    pz = model["mu_z"] + model["sd_z"] * Y_std[:, 1]
    if pred_z_clip is not None:
        pz = np.clip(pz, float(pred_z_clip[0]), float(pred_z_clip[1]))
    return {"pred_m": pm, "pred_z": pz, "gate": gate, "cache": cache, "w_map": wm}


def compute_literal_input_gradients(model, X_metrics, obs_mask, *, feature_names, X_flags=None, np=None, sp_stats=None):
    """Exact analytical gradients d(pred_m)/dX and d(pred_z)/dX. Pure function."""
    if np is None or sp_stats is None:
        np, sp_stats, _, _ = _require_scientific_stack()
    pred = predict_literal_model(model, X_metrics, obs_mask, X_flags=X_flags, pred_z_clip=None, np=np, sp_stats=sp_stats)
    eff_mult = pred["cache"]["eff_mult"]
    wm = pred["w_map"]
    d_m = model["d_metrics"]
    n_r = eff_mult.shape[0]
    grads = {}
    if model["topology"] == "literal_gated_linear":
        W = wm["W_lin"]
        for k, nm, sc in ((0, "m", model["sd_m"]), (1, "z", model["sd_z"])):
            grads[nm] = np.broadcast_to((sc * W[:, k])[None, :], (n_r, W.shape[0]))[:, :d_m] * eff_mult
    else:
        H2, W3, W2 = pred["cache"]["H2"], wm["W3"], wm["W2"]
        td = 1.0 - H2 * H2
        for k, nm, sc in ((0, "m", model["sd_m"]), (1, "z", model["sd_z"])):
            dZ2 = sc * td * W3[:, k][None, :]
            dX_in = (dZ2 @ W2.T) @ wm["W1"].T if model["topology"] == "literal_legacy_3layer" else (dZ2 @ W2.T)
            grads[nm] = dX_in[:, :d_m] * eff_mult
    summary = []
    for j, fn in enumerate(feature_names):
        summary.append({
            "feature": fn,
            "mean_learned_multiplier": float(model["learned_multipliers"][j]),
            "mean_abs_grad_m": float(np.mean(np.abs(grads["m"][:, j]))),
            "mean_signed_grad_m": float(np.mean(grads["m"][:, j])),
            "mean_abs_grad_ln_w": float(np.mean(np.abs(grads["z"][:, j]))),
            "mean_signed_grad_ln_w": float(np.mean(grads["z"][:, j])),
        })
    summary.sort(key=lambda d: -(d["mean_abs_grad_m"] + d["mean_abs_grad_ln_w"]))
    return summary


def _fit_predict_plain_ridge(X_tr, m_tr, w_tr, X_te, *, l2_lambda=10.0, np=None):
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
            return mu_y, np.zeros(0), mu_x
        Xc = Xm - mu_x[None, :]
        beta = np.linalg.solve(Xc.T @ Xc + float(l2_lambda) * np.eye(p), Xc.T @ (yv - mu_y))
        return mu_y, beta, mu_x

    mu_m, bm, mux_m = _solve(X_a, m_a)
    mu_z, bz, mux_z = _solve(X_a[pos_m], z_a[pos_m])
    return {
        "pred_m_tr": mu_m + (X_a - mux_m[None, :]) @ bm,
        "pred_z_tr": np.clip(mu_z + (X_a - mux_z[None, :]) @ bz, -20.0, 20.0),
        "pred_m_te": mu_m + (X_e - mux_m[None, :]) @ bm,
        "pred_z_te": np.clip(mu_z + (X_e - mux_z[None, :]) @ bz, -20.0, 20.0),
        "mu_m": mu_m, "bm": bm, "mux_m": mux_m,
        "mu_z": mu_z, "bz": bz, "mux_z": mux_z,
        "n_params": int(2 * p + 2),
    }


def _build_inner_cv_splits(tr_rows, w_tr, cv_kind, *, min_train_rows=12, np=None):
    w_arr = np.asarray(w_tr, dtype=np.float64).ravel()
    splits = []
    if cv_kind == "cs":
        uniq = sorted({str(r["entity_id"]) for r in tr_rows})
        if len(uniq) >= 6:
            fmap = {e: i % 3 for i, e in enumerate(uniq)}
            rf = np.array([fmap[str(r["entity_id"])] for r in tr_rows], dtype=np.int64)
            for k in range(3):
                te_m = rf == k
                tr_m = ~te_m
                if int(np.sum(tr_m)) >= min_train_rows and int(np.sum(te_m)) >= 3 and int(np.sum(w_arr[tr_m] > 0.0)) >= 5:
                    splits.append((np.flatnonzero(tr_m), np.flatnonzero(te_m)))
        return splits
    m_k = "buy_month" if tr_rows and tr_rows[0].get("buy_month") else "month"
    s_k = "sell_month" if tr_rows and tr_rows[0].get("sell_month") else "month"
    b_i = np.array([_month_to_int(str(r[m_k])) for r in tr_rows], dtype=np.int64)
    s_i = np.array([_month_to_int(str(r[s_k])) for r in tr_rows], dtype=np.int64)
    uniq_s = sorted(set(int(s) for s in s_i))
    for nb in (3, 2):
        if len(uniq_s) < nb * 2:
            continue
        cand = []
        nu = len(uniq_s)
        for b in range(nb):
            lo, hi = (b * nu) // nb, ((b + 1) * nu) // nb
            blk = set(uniq_s[lo:hi])
            te_m = np.array([int(s) in blk for s in s_i], dtype=bool)
            if not np.any(te_m):
                continue
            tr_m = (s_i < int(np.min(b_i[te_m]))) | (b_i > int(np.max(s_i[te_m])))
            if int(np.sum(tr_m)) >= min_train_rows and int(np.sum(te_m)) >= 3 and int(np.sum(w_arr[tr_m] > 0.0)) >= 5:
                cand.append((np.flatnonzero(tr_m), np.flatnonzero(te_m)))
        if len(cand) >= 2:
            return cand
    return splits


def _build_mcap_and_d4c_scale_matrices(parsed, tr_idxs, te_idxs, tr_rows, te_rows, np, sp_stats):
    n_tr, n_te = int(len(tr_idxs)), int(len(te_idxs))
    mc_tr, mc_te = parsed["real_2025_usd_mcap_fx"][tr_idxs], parsed["real_2025_usd_mcap_fx"][te_idxs]
    f_tr, f_te = np.isfinite(mc_tr) & (mc_tr > 0.0), np.isfinite(mc_te) & (mc_te > 0.0)
    s_tr, s_te = np.zeros(n_tr), np.zeros(n_te)
    if int(np.sum(f_tr)) >= 5:
        lv = np.log10(mc_tr[f_tr])
        mu, sd = float(np.mean(lv)), max(float(np.std(lv)), 1e-12)
        s_tr[f_tr] = (lv - mu) / sd
        if np.any(f_te):
            s_te[f_te] = (np.log10(mc_te[f_te]) - mu) / sd
    S_mcap_tr = np.column_stack([s_tr, (~f_tr).astype(np.float64)])
    S_mcap_te = np.column_stack([s_te, (~f_te).astype(np.float64)])
    S_d4c_tr, S_d4c_te = _build_scale_cov_matrices(parsed, tr_idxs, te_idxs, tr_rows, te_rows, np, sp_stats)
    return S_mcap_tr, S_mcap_te, S_d4c_tr, S_d4c_te


def _score_all_scale_heads(r_m_cal, r_z_cal_pos, pos_cal, w_tr, pm_te, pz_te, m_te, w_te, *, S_mcap_cal, S_mcap_te, S_d4c_cal, S_d4c_te, fixed_m_df, np, sp_stats):
    rm = score_option2a_predictions_both_scales(r_m_cal, r_z_cal_pos, S_mcap_cal, pos_cal, w_tr, pm_te, pz_te, S_mcap_te, m_te, w_te, fixed_m_df=fixed_m_df, np=np, sp_stats=sp_stats)
    out = {
        "pos_te_mask": rm["pos_te_mask"],
        "pred_w_med": rm["pred_w_med"],
        "homo_no_lag": {"joint_log10": rm["homo_joint_log10"], "m_log10": rm["homo_m_log10"], "w_log10": rm["homo_w_log10"], "pit_m": rm["pit_m_homo"], "pit_w": rm["pit_w_homo"], "pred_w_mean": rm["pred_w_mean_homo"]},
        "het_mcap_only_no_lag": {"joint_log10": rm["het_joint_log10"], "m_log10": rm["het_m_log10"], "w_log10": rm["het_w_log10"], "pit_m": rm["pit_m_het"], "pit_w": rm["pit_w_het"], "pred_w_mean": rm["pred_w_mean_het"]},
        "het_locked_d4c_uses_lag1_w_in_scale_only": None,
    }
    if S_d4c_cal is not None and S_d4c_te is not None:
        rd = score_option2a_predictions_both_scales(r_m_cal, r_z_cal_pos, S_d4c_cal, pos_cal, w_tr, pm_te, pz_te, S_d4c_te, m_te, w_te, fixed_m_df=fixed_m_df, np=np, sp_stats=sp_stats)
        out["het_locked_d4c_uses_lag1_w_in_scale_only"] = {"joint_log10": rd["het_joint_log10"], "m_log10": rd["het_m_log10"], "w_log10": rd["het_w_log10"], "pit_m": rd["pit_m_het"], "pit_w": rd["pit_w_het"], "pred_w_mean": rd["pred_w_mean_het"]}
    return out


def audit_is_tw_leakage(X_metrics_oof, pred_pair, is_tw, cs_folds, *, seed=20261220):
    """Fixed-width Suite 10C OOF `is_TW` ROC-AUC & BSS audit (`LogReg` + `HGB`) on inputs and `(pred_m, pred_z)`. Pure function."""
    sk = _require_nonlinear_stack()
    np = sk["np"]
    y_tw = np.asarray(is_tw, dtype=np.int64).ravel()
    n = y_tw.size
    out = {}
    for label, mat in (("preprocessed_inputs", X_metrics_oof), ("nn_predictions_m_z", pred_pair)):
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


def _fit_predict_fold(pre, tr_rows, m_tr, w_tr, *, cv_kind, topology, l2_grid, plain_ridge_l2_grid, inner_maxiter, outer_maxiter, seed, np, sp_stats, sp_opt):
    X_m_tr, X_m_te = pre["X_metrics_tr"], pre["X_metrics_te"]
    X_f_tr, X_f_te = pre["X_flags_tr"], pre["X_flags_te"]
    M_tr, M_te = pre["obs_mask_tr"], pre["obs_mask_te"]
    n_tr = len(m_tr)
    pos_tr = np.isfinite(w_tr) & (w_tr > 0.0)
    z_tr = np.where(pos_tr, np.log(np.where(pos_tr, w_tr, 1.0)), 0.0)
    inner_splits = _build_inner_cv_splits(tr_rows, w_tr, cv_kind, min_train_rows=max(12, X_m_tr.shape[1] + 4), np=np)

    def _inner_mse_val(pm, pz, m_v, w_v):
        pv = np.isfinite(w_v) & (w_v > 0.0)
        zv = np.where(pv, np.log(np.where(pv, w_v, 1.0)), 0.0)
        mse_m = float(np.mean((m_v - pm) ** 2)) / max(float(np.var(m_tr)), 1e-8)
        mse_z = float(np.mean((zv[pv] - pz[pv]) ** 2)) / max(float(np.var(z_tr[pos_tr])), 1e-8) if np.any(pv) else 0.0
        return -(mse_m + mse_z)

    if topology == "literal_plain_ridge":
        Xa_tr = np.concatenate([X_m_tr, X_f_tr], axis=1) if X_f_tr.shape[1] > 0 else X_m_tr
        Xa_te = np.concatenate([X_m_te, X_f_te], axis=1) if X_f_te.shape[1] > 0 else X_m_te
        best_l2, best_sc, best_om, best_oz = float(plain_ridge_l2_grid[0]), -1e18, None, None
        for l2 in plain_ridge_l2_grid:
            om, oz, scs = np.full(n_tr, np.nan), np.full(n_tr, np.nan), []
            for itr, iva in inner_splits:
                r = _fit_predict_plain_ridge(Xa_tr[itr], m_tr[itr], w_tr[itr], Xa_tr[iva], l2_lambda=float(l2), np=np)
                om[iva], oz[iva] = r["pred_m_te"], r["pred_z_te"]
                scs.append(_inner_mse_val(r["pred_m_te"], r["pred_z_te"], m_tr[iva], w_tr[iva]))
            if scs and float(np.mean(scs)) > best_sc:
                best_sc, best_l2, best_om, best_oz = float(np.mean(scs)), float(l2), om, oz
        ro = _fit_predict_plain_ridge(Xa_tr, m_tr, w_tr, Xa_te, l2_lambda=best_l2, np=np)
        cal_m = np.isfinite(best_om) & np.isfinite(best_oz) if best_om is not None else np.zeros(n_tr, dtype=bool)
        if int(np.sum(cal_m & pos_tr)) >= 5:
            ci = np.flatnonzero(cal_m); rmc = m_tr[ci] - best_om[ci]; pc = pos_tr[ci]; rzc = z_tr[ci][pc] - best_oz[ci][pc]
        else:
            ci = np.arange(n_tr, dtype=np.int64); rmc = m_tr - ro["pred_m_tr"]; pc = pos_tr; rzc = z_tr[pos_tr] - ro["pred_z_tr"][pos_tr]
        return {"pred_m_te": ro["pred_m_te"], "pred_z_te": ro["pred_z_te"], "cal_idx": ci, "r_m_cal": rmc, "r_z_cal_pos": rzc, "pos_cal_mask": pc, "best_hparams": {"l2_weight_decay": best_l2, "tau_p": None, "tau_frac": None}, "trigger_rate": 0.0, "n_params": ro["n_params"], "attr": None}

    best_l2, best_sc, best_om, best_oz = float(l2_grid[0]), -1e18, None, None
    for l2 in l2_grid:
        om, oz, scs = np.full(n_tr, np.nan), np.full(n_tr, np.nan), []
        for fk, (itr, iva) in enumerate(inner_splits):
            mi = fit_literal_model(
                X_m_tr[itr], M_tr[itr], m_tr[itr], w_tr[itr], X_flags_tr=X_f_tr[itr],
                topology=topology, l2_weight_decay=float(l2), maxiter=inner_maxiter,
                seed=int(seed) + fk, np=np, sp_stats=sp_stats, sp_opt=sp_opt,
            )
            pi = predict_literal_model(mi, X_m_tr[iva], M_tr[iva], X_flags=X_f_tr[iva], np=np, sp_stats=sp_stats)
            om[iva], oz[iva] = pi["pred_m"], pi["pred_z"]
            scs.append(_inner_mse_val(pi["pred_m"], pi["pred_z"], m_tr[iva], w_tr[iva]))
        if scs and float(np.mean(scs)) > best_sc:
            best_sc, best_l2, best_om, best_oz = float(np.mean(scs)), float(l2), om, oz

    mo = fit_literal_model(
        X_m_tr, M_tr, m_tr, w_tr, X_flags_tr=X_f_tr, topology=topology,
        l2_weight_decay=best_l2, maxiter=outer_maxiter, seed=int(seed), np=np, sp_stats=sp_stats, sp_opt=sp_opt,
    )
    ptr = predict_literal_model(mo, X_m_tr, M_tr, X_flags=X_f_tr, np=np, sp_stats=sp_stats)
    pte = predict_literal_model(mo, X_m_te, M_te, X_flags=X_f_te, np=np, sp_stats=sp_stats)
    attr = compute_literal_input_gradients(mo, X_m_te, M_te, feature_names=pre["metric_names"], X_flags=X_f_te, np=np, sp_stats=sp_stats)
    cal_m = np.isfinite(best_om) & np.isfinite(best_oz) if best_om is not None else np.zeros(n_tr, dtype=bool)
    if int(np.sum(cal_m & pos_tr)) >= 5:
        ci = np.flatnonzero(cal_m); rmc = m_tr[ci] - best_om[ci]; pc = pos_tr[ci]; rzc = z_tr[ci][pc] - best_oz[ci][pc]
    else:
        ci = np.arange(n_tr, dtype=np.int64); rmc = m_tr - ptr["pred_m"]; pc = pos_tr; rzc = z_tr[pos_tr] - ptr["pred_z"][pos_tr]
    return {"pred_m_te": pte["pred_m"], "pred_z_te": pte["pred_z"], "cal_idx": ci, "r_m_cal": rmc, "r_z_cal_pos": rzc, "pos_cal_mask": pc, "best_hparams": {"l2_weight_decay": best_l2, "tau_p": LITERAL_FIXED_TAU_P, "tau_frac": LITERAL_FIXED_TAU_FRAC}, "trigger_rate": float(pte["gate"]["trigger_rate"]), "n_params": mo["n_params"], "attr": attr}


def evaluate_literal_dual_cv_on_view(
    rows,
    entity_master_rows,
    feasible_pool_overrides,
    *,
    feature_columns=DEFAULT_JOINT_TW_US_FEATURES,
    tier="tier2",
    horizon_months=1,
    cutoff_month="2018-12",
    market_subset="ALL",
    topologies=DEFAULT_TOPOLOGIES,
    l2_grid=DEFAULT_L2_GRID,
    plain_ridge_l2_grid=DEFAULT_PLAIN_RIDGE_L2_GRID,
    inner_maxiter=35,
    outer_maxiter=150,
    seed=20261220,
):
    """Evaluates literal unmitigated Cell 46 topologies on dual CS + purged TB CV scored apples-to-apples on Option 2A IPW likelihood. Pure function."""
    np, sp_stats, sp_opt, _ = _require_scientific_stack()
    if (tier == "tier1" and int(horizon_months) != 0) or (tier == "tier2" and int(horizon_months) != 1):
        raise ValueError(f"Scope restricted to Tier 1 (h=0) and Tier 2 (h=1); got tier={tier!r}, h={horizon_months}")
    mkt = str(market_subset or "ALL").strip().upper()
    pooled_eff = mkt == "ALL"
    if mkt != "ALL":
        rows = [r for r in rows if str(r.get("jurisdiction_exchange") or "").strip().upper() == mkt]
    cols = validate_literal_feature_list(feature_columns, pooled_cross_market=pooled_eff)
    ctx = _precompute_view_cv_context(
        rows, entity_master_rows, feasible_pool_overrides, {},
        tier=tier, horizon_months=int(horizon_months), macro_cols=(), raw_cols=cols, np=np,
    )
    if ctx.get("status") != "ok":
        return {"status": ctx.get("status", "insufficient_rows"), "n_rows": len(rows)}

    dp, m_arr, w_arr, is_tw_arr, parsed = ctx["dp"], ctx["m_arr"], ctx["w_arr"], ctx["is_tw_arr"], ctx["parsed_cols"]
    co_is_tw = {}
    for r in rows:
        cid = str(r["entity_id"])
        if cid not in co_is_tw:
            co_is_tw[cid] = 1.0 if str(r.get("jurisdiction_exchange") or "").strip().upper() == "TW" else 0.0

    fold_preps = {}
    for sp_name in ("cs", "tb"):
        sp = ctx["splits"][sp_name]
        if sp.get("status") != "ok":
            fold_preps[sp_name] = None
            continue
        lst = []
        for fp in sp["folds"]:
            tr_i, te_i = fp["tr_idxs"], fp["te_idxs"]
            tr_r, te_r = [rows[int(k)] for k in tr_i], [rows[int(k)] for k in te_i]
            pre = prepare_literal_raw_pooled_fold_matrices(cols, tr_r, te_r, pooled_cross_market=pooled_eff, np=np)
            Sm_tr, Sm_te, Sd_tr, Sd_te = _build_mcap_and_d4c_scale_matrices(parsed, tr_i, te_i, tr_r, te_r, np, sp_stats)
            lst.append({"f_prep": fp, "tr_rows": tr_r, "pre": pre, "Sm_tr": Sm_tr, "Sm_te": Sm_te, "Sd_tr": Sd_tr, "Sd_te": Sd_te})
        fold_preps[sp_name] = lst

    scale_heads = ("homo_no_lag", "het_mcap_only_no_lag", "het_locked_d4c_uses_lag1_w_in_scale_only")
    final_topos = {}
    results_by_topo = {}
    for topo in topologies:
        sp_out = {}
        for sp_name in ("cs", "tb"):
            sp = ctx["splits"][sp_name]
            fps = fold_preps.get(sp_name)
            if sp.get("status") != "ok" or not fps:
                sp_out[sp_name] = {"status": sp.get("status", "unavailable")}
                continue
            n_cos = sp["n_companies"]
            cos_sorted = sorted(sp["base_company_means"])
            cnt, wn = sp["sp_co_counts"], sp["sp_w_norm"]
            acc = {sh: {"ok": True, "j": np.zeros(n_cos), "m": np.zeros(n_cos), "w": np.zeros(n_cos), "fs": [], "pm": [], "pw": [], "tw": [], "twp": [], "wse": np.zeros(n_cos)} for sh in scale_heads}
            m_ae, m_se, w_ae = np.zeros(n_cos), np.zeros(n_cos), np.zeros(n_cos)
            trigs, hps, attrs = [], [], []
            oof_m = np.full(len(rows), np.nan)
            oof_z = np.full(len(rows), np.nan)
            oof_xm = np.full((len(rows), len(cols)), np.nan)

            for fi, fp in enumerate(fps):
                f_p = fp["f_prep"]
                tr_i, te_i = f_p["tr_idxs"], f_p["te_idxs"]
                fr = _fit_predict_fold(
                    fp["pre"], fp["tr_rows"], m_arr[tr_i], w_arr[tr_i], cv_kind=sp_name, topology=topo,
                    l2_grid=l2_grid, plain_ridge_l2_grid=plain_ridge_l2_grid,
                    inner_maxiter=inner_maxiter, outer_maxiter=outer_maxiter,
                    seed=int(seed) + fi * 19, np=np, sp_stats=sp_stats, sp_opt=sp_opt,
                )
                ci = fr["cal_idx"]
                sc = _score_all_scale_heads(
                    fr["r_m_cal"], fr["r_z_cal_pos"], fr["pos_cal_mask"], w_arr[tr_i],
                    fr["pred_m_te"], fr["pred_z_te"], m_arr[te_i], w_arr[te_i],
                    S_mcap_cal=fp["Sm_tr"][ci], S_mcap_te=fp["Sm_te"],
                    S_d4c_cal=fp["Sd_tr"][ci] if fp["Sd_tr"] is not None else None,
                    S_d4c_te=fp["Sd_te"], fixed_m_df=f_p["fold_df"], np=np, sp_stats=sp_stats,
                )
                si = f_p["sp_te_co_idx"]
                fc, fw, fit = f_p["f_co_counts"], f_p["f_w_norm"], f_p["f_te_co_idx"]
                pm_te = sc["pos_te_mask"]
                dm = 100.0 * (m_arr[te_i] - fr["pred_m_te"])
                m_ae += np.bincount(si, weights=np.abs(dm), minlength=n_cos)
                m_se += np.bincount(si, weights=dm * dm, minlength=n_cos)
                w_ae += np.bincount(si, weights=100.0 * np.abs(w_arr[te_i] - sc["pred_w_med"]), minlength=n_cos)
                for sh in scale_heads:
                    sr = sc.get(sh)
                    if sr is None:
                        acc[sh]["ok"] = False
                        continue
                    a = acc[sh]
                    a["j"] += np.bincount(si, weights=sr["joint_log10"], minlength=n_cos)
                    a["m"] += np.bincount(si, weights=sr["m_log10"], minlength=n_cos)
                    a["w"] += np.bincount(si, weights=sr["w_log10"], minlength=n_cos)
                    a["wse"] += np.bincount(si, weights=(100.0 * (w_arr[te_i] - sr["pred_w_mean"])) ** 2, minlength=n_cos)
                    a["fs"].append(float(np.sum(fw * (np.bincount(fit, weights=sr["joint_log10"], minlength=len(fc)) / fc))))
                    a["pm"].append(sr["pit_m"]); a["tw"].append(is_tw_arr[te_i])
                    if np.any(pm_te):
                        a["pw"].append(sr["pit_w"]); a["twp"].append(is_tw_arr[te_i][pm_te])
                trigs.append(fr["trigger_rate"])
                hps.append({"fold_id": f_p["fold_id"], "hparams": fr["best_hparams"], "n_params": fr["n_params"], "n_flags": int(fp["pre"]["X_flags_tr"].shape[1])})
                if fr["attr"] is not None:
                    attrs.append(fr["attr"])
                oof_m[te_i] = fr["pred_m_te"]
                oof_z[te_i] = fr["pred_z_te"]
                oof_xm[te_i] = fp["pre"]["X_metrics_te"]

            sh_sum = {}
            co_tw_v = np.array([co_is_tw.get(cid, 0.0) for cid in cos_sorted])
            tww, usw = wn * co_tw_v, wn * (1.0 - co_tw_v)
            b_arr = np.array([float(sp["base_company_means"][c]) for c in cos_sorted])
            for sh in scale_heads:
                a = acc[sh]
                if not a["ok"]:
                    sh_sum[sh] = None
                    continue
                cj = a["j"] / cnt
                cm_map = {cid: float(cj[idx]) for idx, cid in enumerate(cos_sorted)}
                vs_null = compute_paired_comparison_with_confidence(cm_map, sp["base_company_means"], a["fs"], sp["base_fold_ipw"], dp)
                cal = compute_fast_pit_coverages_50_90_95(np.concatenate(a["pm"]), np.concatenate(a["tw"]), np.concatenate(a["pw"]) if a["pw"] else None, np.concatenate(a["twp"]) if a["twp"] else None, np)
                sub_s = {"tw": float(np.sum(tww * cj) / np.sum(tww)) if np.sum(tww) > 1e-12 else None, "us": float(np.sum(usw * cj) / np.sum(usw)) if np.sum(usw) > 1e-12 else None}
                sub_b = {"tw": float(np.sum(tww * b_arr) / np.sum(tww)) if np.sum(tww) > 1e-12 else None, "us": float(np.sum(usw * b_arr) / np.sum(usw)) if np.sum(usw) > 1e-12 else None}
                sh_sum[sh] = {
                    "ipw_score": float(np.sum(wn * cj)),
                    "ipw_m_score": float(np.sum(wn * (a["m"] / cnt))),
                    "ipw_w_score": float(np.sum(wn * (a["w"] / cnt))),
                    "null_base_ipw_score": float(sp["base_ipw_score"]),
                    "vs_null_baseline": vs_null,
                    "subgroup_ipw_scores": sub_s,
                    "subgroup_delta_vs_null": {k: (sub_s[k] - sub_b[k] if sub_s[k] is not None and sub_b[k] is not None else None) for k in ("tw", "us")},
                    "calibration_pit": cal,
                    "w_rmse_pp": math.sqrt(max(0.0, float(np.sum(wn * (a["wse"] / cnt))))),
                    "entity_universe_sha256": hashlib.sha256(",".join(cos_sorted).encode("utf-8")).hexdigest(),
                    "company_score_vec": [float(x) for x in cj],
                    "draw_prob_vec": [float(dp[cid]) for cid in cos_sorted],
                    "fold_ipw_scores": [float(x) for x in a["fs"]],
                    "_map": cm_map, "_fs": list(a["fs"]),
                }
            attr_agg = None
            if attrs:
                byf = {}
                for fl in attrs:
                    for it in fl:
                        byf.setdefault(it["feature"], []).append(it)
                attr_agg = sorted(
                    [{"feature": fn, "mean_learned_multiplier": float(np.mean([x["mean_learned_multiplier"] for x in its])), "mean_abs_grad_m": float(np.mean([x["mean_abs_grad_m"] for x in its])), "mean_abs_grad_ln_w": float(np.mean([x["mean_abs_grad_ln_w"] for x in its]))} for fn, its in byf.items()],
                    key=lambda d: -(d["mean_abs_grad_m"] + d["mean_abs_grad_ln_w"]),
                )
            s10c = None
            if sp_name == "cs" and np.all(np.isfinite(oof_m)) and np.all(np.isfinite(oof_z)) and int(np.unique(is_tw_arr).size) >= 2:
                s10c = audit_is_tw_leakage(oof_xm, np.column_stack([oof_m, oof_z]), is_tw_arr.astype(np.int64), [(f["tr_idxs"], f["te_idxs"]) for f in sp["folds"]], seed=int(seed))
            hh = None
            if sh_sum.get("het_locked_d4c_uses_lag1_w_in_scale_only") and sh_sum.get("homo_no_lag"):
                hh = compute_paired_comparison_with_confidence(sh_sum["het_locked_d4c_uses_lag1_w_in_scale_only"]["_map"], sh_sum["homo_no_lag"]["_map"], sh_sum["het_locked_d4c_uses_lag1_w_in_scale_only"]["_fs"], sh_sum["homo_no_lag"]["_fs"], dp)
            sp_out[sp_name] = {
                "status": "ok", "n_folds": len(fps), "n_companies": int(n_cos),
                "m_mae_pp": float(np.sum(wn * (m_ae / cnt))), "m_rmse_pp": math.sqrt(max(0.0, float(np.sum(wn * (m_se / cnt))))),
                "w_mae_pp": float(np.sum(wn * (w_ae / cnt))), "mean_gate_trigger_rate": float(np.mean(trigs)) if trigs else 0.0,
                "fold_hparams": hps, "scale_heads": sh_sum, "het_minus_homo": hh,
                "input_gradient_attribution": attr_agg, "suite10c_is_tw_audit": s10c,
            }
        results_by_topo[topo] = sp_out

    for topo in topologies:
        sp_m = results_by_topo[topo]
        dec = {}
        for sh in scale_heads:
            cs_s = sp_m.get("cs", {}).get("scale_heads", {}).get(sh) if sp_m.get("cs", {}).get("status") == "ok" else None
            tb_s = sp_m.get("tb", {}).get("scale_heads", {}).get(sh) if sp_m.get("tb", {}).get("status") == "ok" else None
            if cs_s and tb_s:
                dec[sh] = {
                    "cs_ipw_score": float(cs_s["ipw_score"]), "tb_ipw_score": float(tb_s["ipw_score"]),
                    "min_cs_tb_ipw_score": min(float(cs_s["ipw_score"]), float(tb_s["ipw_score"])),
                    "cs_delta_vs_null": float(cs_s["vs_null_baseline"]["delta_ipw"]), "tb_delta_vs_null": float(tb_s["vs_null_baseline"]["delta_ipw"]),
                    "min_cs_tb_delta_vs_null": min(float(cs_s["vs_null_baseline"]["delta_ipw"]), float(tb_s["vs_null_baseline"]["delta_ipw"])),
                }
            else:
                dec[sh] = None
        clean_sp = {}
        for sp_k, sd in sp_m.items():
            dc = dict(sd)
            if dc.get("status") == "ok":
                dc["scale_heads"] = {sh: ({k: v for k, v in v_d.items() if not k.startswith("_")} if v_d is not None else None) for sh, v_d in dc["scale_heads"].items()}
            clean_sp[sp_k] = dc
        final_topos[topo] = {"splits": clean_sp, "deciding_min_cs_tb": dec}

    return {
        "status": "ok", "model_id": MODEL_ID, "market_subset": mkt, "tier": str(tier),
        "horizon_months": int(horizon_months), "cutoff_month": str(cutoff_month),
        "n_rows": int(len(rows)), "n_companies": int(ctx["n_companies"]),
        "validated_features": list(cols), "primary_scale_head": PRIMARY_SCALE_HEAD,
        "preprocessing_lapses": ["raw_pooled_train_mean_sd_zscore_no_w5_2004", "no_robust_softsign_ratio_or_macro_smoothing", "unfiltered_raw_missingness_flags", "fixed_step_gate_tau_p_0.20_tau_frac_0.20_no_grid", "gaussian_mse_loss_no_variance_head"],
        "topologies": final_topos,
    }


def fit_frozen_literal_model(train_rows, *, feature_columns=DEFAULT_JOINT_TW_US_FEATURES, pooled_cross_market=True, topology="literal_tanh_128", l2_weight_decay=0.1, outer_maxiter=150, inner_maxiter=35, use_oof_residual_calibration=True, seed=20261220):
    """Fits a single frozen literal Cell 46 artifact (scaler + model weights + Student-t df + purged-TB OOF residual scales) for future transfer/locked-test evaluation. Pure function."""
    np, sp_stats, sp_opt, _ = _require_scientific_stack()
    cols = validate_literal_feature_list(feature_columns, pooled_cross_market=pooled_cross_market)
    pre = prepare_literal_raw_pooled_fold_matrices(cols, train_rows, train_rows[:1], pooled_cross_market=pooled_cross_market, np=np)
    m_tr = np.array([float(r["m_direction"]) for r in train_rows], dtype=np.float64)
    w_tr = np.array([float(r["w_gap"]) for r in train_rows], dtype=np.float64)
    pos_m = np.isfinite(w_tr) & (w_tr > 0.0)
    z_tr = np.where(pos_m, np.log(np.where(pos_m, w_tr, 1.0)), 0.0)
    if topology == "literal_plain_ridge":
        Xa = np.concatenate([pre["X_metrics_tr"], pre["X_flags_tr"]], axis=1) if pre["X_flags_tr"].shape[1] > 0 else pre["X_metrics_tr"]
        fit_obj = _fit_predict_plain_ridge(Xa, m_tr, w_tr, Xa[:1], l2_lambda=l2_weight_decay, np=np)
        rm_in = m_tr - fit_obj["pred_m_tr"]
        rz_in = z_tr[pos_m] - fit_obj["pred_z_tr"][pos_m]
    else:
        fit_obj = fit_literal_model(pre["X_metrics_tr"], pre["obs_mask_tr"], m_tr, w_tr, X_flags_tr=pre["X_flags_tr"], topology=topology, l2_weight_decay=l2_weight_decay, maxiter=outer_maxiter, seed=seed, np=np, sp_stats=sp_stats, sp_opt=sp_opt)
        pr = predict_literal_model(fit_obj, pre["X_metrics_tr"], pre["obs_mask_tr"], X_flags=pre["X_flags_tr"], np=np, sp_stats=sp_stats)
        rm_in = m_tr - pr["pred_m"]
        rz_in = z_tr[pos_m] - pr["pred_z"][pos_m]
    df_m = float(_estimate_fold_student_t_df(m_tr - float(np.mean(m_tr))))

    rm, rz, cal_pos_mask, cal_w_tr, cal_m_tr, cal_rows_ref = rm_in, rz_in, pos_m, w_tr, m_tr, list(train_rows)
    cal_mode = "in_sample_fallback_small_n" if use_oof_residual_calibration else "in_sample_disabled"
    if use_oof_residual_calibration and len(train_rows) >= 40:
        in_splits = _build_inner_cv_splits(train_rows, w_tr, "tb", min_train_rows=12, np=np)
        if len(in_splits) >= 2:
            oof_m = np.full(len(train_rows), np.nan, dtype=np.float64)
            oof_z = np.full(len(train_rows), np.nan, dtype=np.float64)
            for fk, (itr, iva) in enumerate(in_splits):
                tr_i_rows = [train_rows[int(k)] for k in itr]
                va_i_rows = [train_rows[int(k)] for k in iva]
                pre_i = prepare_literal_raw_pooled_fold_matrices(cols, tr_i_rows, va_i_rows, pooled_cross_market=pooled_cross_market, np=np)
                if topology == "literal_plain_ridge":
                    Xa_i = np.concatenate([pre_i["X_metrics_tr"], pre_i["X_flags_tr"]], axis=1) if pre_i["X_flags_tr"].shape[1] > 0 else pre_i["X_metrics_tr"]
                    Xa_v = np.concatenate([pre_i["X_metrics_te"], pre_i["X_flags_te"]], axis=1) if pre_i["X_flags_te"].shape[1] > 0 else pre_i["X_metrics_te"]
                    rr_i = _fit_predict_plain_ridge(Xa_i, m_tr[itr], w_tr[itr], Xa_v, l2_lambda=l2_weight_decay, np=np)
                    oof_m[iva], oof_z[iva] = rr_i["pred_m_te"], rr_i["pred_z_te"]
                else:
                    fi = fit_literal_model(pre_i["X_metrics_tr"], pre_i["obs_mask_tr"], m_tr[itr], w_tr[itr], X_flags_tr=pre_i["X_flags_tr"], topology=topology, l2_weight_decay=l2_weight_decay, maxiter=inner_maxiter, seed=int(seed) + fk, np=np, sp_stats=sp_stats, sp_opt=sp_opt)
                    pi = predict_literal_model(fi, pre_i["X_metrics_te"], pre_i["obs_mask_te"], X_flags=pre_i["X_flags_te"], np=np, sp_stats=sp_stats)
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
                cal_mode = "purged_tb_oof"
    return {
        "model_id": MODEL_ID, "topology": str(topology), "feature_columns": list(cols),
        "pooled_cross_market": bool(pooled_cross_market),
        "cutoff_month": str(train_rows[-1].get("month") or train_rows[-1].get("buy_month") or "2018-12")[:7] if train_rows else "2018-12",
        "scaler_means": pre["scaler_means"], "scaler_sds": pre["scaler_sds"],
        "flag_names": list(pre["flag_names"]),
        "train_rows_ref": list(train_rows), "cal_rows_ref": cal_rows_ref,
        "fit_obj": fit_obj, "fixed_m_df": df_m,
        "n_params": int(fit_obj.get("n_params", 0) if isinstance(fit_obj, dict) else 0),
        "l2_weight_decay": float(l2_weight_decay),
        "cal_r_m": rm, "cal_r_z_pos": rz, "cal_pos_mask": cal_pos_mask, "cal_w_tr": cal_w_tr, "cal_m_tr": cal_m_tr,
        "calibration_residual_mode": cal_mode,
        "is_refit_variant": False,
    }


def score_frozen_literal_model_on_rows(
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
):
    """Scores a frozen literal unmitigated Cell 46 model strictly forward on `eval_rows` using frozen raw pooled z-scalers and Stage 6 Option 2A + PAI W1-W6 diagnostics. Pure function."""
    from stages.stage6_locked_test import build_frozen_scale_covariate_matrices, score_frozen_predictions_stage6
    np, sp_stats, _, _ = _require_scientific_stack()
    cols = tuple(frozen_model["feature_columns"])
    tr_rows = frozen_model["train_rows_ref"]
    pre = prepare_literal_raw_pooled_fold_matrices(cols, tr_rows, eval_rows, pooled_cross_market=frozen_model["pooled_cross_market"], np=np)
    topo = frozen_model["topology"]
    if topo == "literal_plain_ridge":
        Xa_te = np.concatenate([pre["X_metrics_te"], pre["X_flags_te"]], axis=1) if pre["X_flags_te"].shape[1] > 0 else pre["X_metrics_te"]
        fo = frozen_model["fit_obj"]
        pm_te = fo["mu_m"] + (Xa_te - fo["mux_m"][None, :]) @ fo["bm"]
        pz_te = np.clip(fo["mu_z"] + (Xa_te - fo["mux_z"][None, :]) @ fo["bz"], -20.0, 20.0)
        n_par = int(fo.get("n_params", Xa_te.shape[1] * 2 + 2))
        l2_v = float(frozen_model.get("l2_weight_decay", 10.0))
        Xa_tr = np.concatenate([pre["X_metrics_tr"], pre["X_flags_tr"]], axis=1) if pre["X_flags_tr"].shape[1] > 0 else pre["X_metrics_tr"]
        if Xa_tr.shape[1] > 0:
            Xc = Xa_tr - np.mean(Xa_tr, axis=0, keepdims=True)
            sv = np.linalg.svd(Xc, compute_uv=False)
            df_eff = 2.0 * (float(np.sum((sv * sv) / (sv * sv + l2_v))) + 1.0)
        else:
            df_eff = 2.0
    else:
        pr = predict_literal_model(frozen_model["fit_obj"], pre["X_metrics_te"], pre["obs_mask_te"], X_flags=pre["X_flags_te"], np=np, sp_stats=sp_stats)
        pm_te, pz_te = pr["pred_m"], pr["pred_z"]
        n_par = int(frozen_model["fit_obj"].get("n_params", 0))
        df_eff = float(n_par)
    S_d4c_cal, S_d4c_te, S_mcap_cal, S_mcap_te = build_frozen_scale_covariate_matrices(frozen_model.get("cal_rows_ref", tr_rows), eval_rows, np, sp_stats)
    c_rank = {"literal_plain_ridge": 1, "literal_gated_linear": 2, "literal_tanh_128": 4, "literal_legacy_3layer": 5}.get(topo, 4)
    refit_flag = bool(frozen_model.get("is_refit_variant", False)) if is_refit_variant is None else bool(is_refit_variant)
    out = score_frozen_predictions_stage6(
        entry_id=f"cell46_lit::{eval_quadrant}::{topo}",
        model_id=MODEL_ID,
        topology=topo,
        complexity_rank=c_rank,
        n_params=n_par,
        df_eff=df_eff,
        feature_names=cols,
        train_cutoff_month=frozen_model.get("cutoff_month", "2018-12"),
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
        X_metrics_te=pre["X_metrics_te"],
        obs_mask_te=pre["obs_mask_te"],
        macro_cols_set=(),
        is_refit_variant=refit_flag,
        include_pai_diagnostics=include_pai_diagnostics,
        tw_test_subset=tw_test_subset,
        seed=seed,
    )
    out["calibration_residual_mode"] = frozen_model.get("calibration_residual_mode", "in_sample")
    return out


def evaluate_frozen_literal_model_on_authorized_quadrant(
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
    """Fail-closed evaluation hook for frozen literal Cell 46 model; refuses ANY quadrant not unlocked in `opening_ledger.tsv` (`authorized_open` + `authorized_locked_test`) and scores forward-only when aligned tables exist."""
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
        raise ValueError(f"Refused: active scope restricted to {sorted(ALLOWED_VIEWS)}, got {view_key!r}")
    if not score_rows or not (isinstance(frozen_model, dict) and "fit_obj" in frozen_model and "train_rows_ref" in frozen_model):
        return {"status": "authorized_ready", "model_id": MODEL_ID, "quadrant": q_k, "view": view_key, "topology": str(frozen_model.get("topology", ""))}
    try:
        eval_rows, em_rows = load_authorized_stage6_quadrant_rows(paths, q_k, view_key, tw_test_subset=tw_test_subset)
    except FileNotFoundError:
        if allow_ready_stub_if_unaligned:
            return {"status": "authorized_ready", "model_id": MODEL_ID, "quadrant": q_k, "view": view_key, "topology": str(frozen_model.get("topology", ""))}
        raise
    return score_frozen_literal_model_on_rows(
        frozen_model, eval_rows, em_rows, eval_quadrant=q_k, view_key=view_key,
        feasible_pool_overrides=feasible_pool_overrides, tw_test_subset=tw_test_subset,
        include_pai_diagnostics=include_pai_diagnostics,
    )


def _variant_worker(task):
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"
    root = find_repo_root(task["repo_root"])
    paths = build_project_paths(root)
    locks_dir = paths["processed_dir"] / "locks"
    aligned_dir = paths["processed_dir"] / "aligned_base"
    ledger = inspect_authorized_open_quadrants(locks_dir / "opening_ledger.tsv")
    if task["quadrant"] not in ledger["authorized_open"]:
        raise LockViolationError(f"Refused sealed quadrant {task['quadrant']!r}")
    g_v5 = paths["pipeline_dir"] / "gate1_parameters_v5.json"
    g_doc = json.loads(g_v5.read_text(encoding="utf-8")) if g_v5.is_file() else {}
    fov = g_doc.get("decisions", {}).get("G1-03_frame_definition", {}).get("s05_feasible_pool_override")
    loaded = _load_authorized_open_views_and_suite5(
        entity_master_path=locks_dir / "entity_master_v1.tsv",
        tier1_path=aligned_dir / "aligned_tier1_train.tsv",
        tier2_path=aligned_dir / "aligned_tier2_train.tsv",
        score_quadrants=[task["quadrant"]],
        authorized_open=ledger["authorized_open"],
    )
    vk = task["view_key"]
    tier, hm = ("tier1", 0) if vk == "tier1" else ("tier2", 1)
    res = evaluate_literal_dual_cv_on_view(
        loaded["stored_views"][task["quadrant"]].get(vk, []),
        loaded["entity_master_rows"],
        fov if isinstance(fov, dict) else None,
        feature_columns=task["features"],
        tier=tier, horizon_months=hm, cutoff_month=QUADRANT_CUTOFF_MONTH[task["quadrant"]],
        market_subset=task["market_subset"], topologies=task["topologies"],
        inner_maxiter=task["inner_maxiter"], outer_maxiter=task["outer_maxiter"], seed=task["seed"],
    )
    return task["variant_name"], vk, res


def run_open_q1_literal_suite(repo_root, *, views=DEFAULT_VIEWS, topologies=DEFAULT_TOPOLOGIES, inner_maxiter=35, outer_maxiter=150, max_workers=4, output_json=None, seed=20261220):
    """Runs literal unmitigated Cell 46 suite (`joint_tw_us_literal` & `us_adapted_literal`) strictly on open Q1_18 (<= 2018-12). Pure I/O wrapper."""
    root = find_repo_root(repo_root)
    paths = build_project_paths(root)
    out_dir = paths["processed_dir"] / "model_preprocessed" / MODEL_ID
    out_dir.mkdir(parents=True, exist_ok=True)
    out_p = Path(output_json) if output_json is not None else (out_dir / "cell46_literal_q1_18.json")
    specs = [
        ("joint_tw_us_literal", DEFAULT_JOINT_TW_US_FEATURES, "ALL"),
        ("us_adapted_literal", DEFAULT_US_ADAPTED_FEATURES, "US"),
    ]
    tasks = [
        {"repo_root": str(root), "variant_name": vn, "features": fc, "market_subset": mk, "quadrant": "Q1_18", "view_key": vk, "topologies": topologies, "inner_maxiter": inner_maxiter, "outer_maxiter": outer_maxiter, "seed": seed}
        for vn, fc, mk in specs for vk in views
    ]
    nw = max(1, min(4, int(max_workers)))
    pairs = []
    if nw <= 1 or len(tasks) <= 1:
        pairs = [_variant_worker(t) for t in tasks]
    else:
        with concurrent.futures.ProcessPoolExecutor(max_workers=nw) as pool:
            pairs = list(pool.map(_variant_worker, tasks))
    variants = {}
    for vn, vk, res in pairs:
        variants.setdefault(vn, {"market_subset": res.get("market_subset"), "validated_features": res.get("validated_features"), "quadrants": {"Q1_18": {}}})
        variants[vn]["quadrants"]["Q1_18"][vk] = res
    report = {
        "schema_version": "cell46_literal_as_designed_v1",
        "model_id": MODEL_ID,
        "generated_at_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "primary_scale_head": PRIMARY_SCALE_HEAD,
        "model_grading_cost_rule": MODEL_GRADING_COST_RULE,
        "collection_cost_excluded_from_model_grading": True,
        "selected_views": list(views),
        "locked_test_rows_read": 0,
        "post_2018_value_rows_read": 0,
        "variants": variants,
    }
    assert_no_private_identifiers(report)
    ser = json.dumps(report, indent=2, sort_keys=True)
    if HOME_LEAK_RE.search(ser):
        raise RuntimeError("Privacy violation: /home/ path detected")
    out_p.write_text(ser + "\n", encoding="utf-8")
    return report


def run_self_test():
    """SIMULATED self-test verifying exact finite-difference MSE gradients for all literal topologies and literal raw pooled z-scoring. Pure function."""
    np, sp_stats, _, _ = _require_scientific_stack()
    rng = np.random.default_rng(20261220)
    n, d_m, d_f, h1, h2 = 16, 4, 2, 5, 4
    X_m = rng.normal(0.0, 1.5, size=(n, d_m))
    M_m = rng.random(size=(n, d_m)) > 0.1
    X_m = np.where(M_m, X_m, 0.0)
    X_f = (rng.random(size=(n, d_f)) > 0.5).astype(np.float64)
    Y_std = rng.normal(0.0, 1.0, size=(n, 2))
    wt = np.full((n, 2), 1.0 / n)
    gate = compute_literal_gaussian_gate_mask(X_m, M_m, np=np, sp_stats=sp_stats)
    errs = {}
    for topo in ("literal_gated_linear", "literal_tanh_128", "literal_legacy_3layer"):
        d_in = d_m + d_f
        n_par = d_m + (d_in * 2 + 2 if topo == "literal_gated_linear" else (d_in * h2 + h2 + h2 * 2 + 2 if topo == "literal_tanh_128" else d_in * h1 + h1 + h1 * h2 + h2 + h2 * 2 + 2))
        th = rng.normal(0.0, 0.25, size=n_par)
        _, ga = literal_mse_loss_and_grad(th, X_m, X_f, gate["active_boost_mask"], Y_std, wt, hidden1=h1, hidden2=h2, topology=topo, np=np)
        gn = np.zeros_like(th)
        eps = 1e-6
        for k in range(n_par):
            tp, tm = th.copy(), th.copy(); tp[k] += eps; tm[k] -= eps
            lp, _ = literal_mse_loss_and_grad(tp, X_m, X_f, gate["active_boost_mask"], Y_std, wt, hidden1=h1, hidden2=h2, topology=topo, np=np)
            lm, _ = literal_mse_loss_and_grad(tm, X_m, X_f, gate["active_boost_mask"], Y_std, wt, hidden1=h1, hidden2=h2, topology=topo, np=np)
            gn[k] = (lp - lm) / (2.0 * eps)
        rel = float(np.max(np.abs(ga - gn) / np.maximum(1.0, np.abs(gn))))
        assert rel < 1e-6, f"Gradient mismatch {topo}: {rel}"
        errs[topo] = rel
    return {"status": "SIMULATED_SELF_TEST_PASSED", "grad_max_rel_err": errs}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Literal unmitigated W6 Cell 46 model workspace.")
    parser.add_argument("--repo-root", default=None)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--run-open-q1", action="store_true")
    parser.add_argument("--views", default=",".join(DEFAULT_VIEWS))
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--inner-maxiter", type=int, default=35)
    parser.add_argument("--outer-maxiter", type=int, default=150)
    parser.add_argument("--output-json", default=None)
    args = parser.parse_args(argv)
    if args.self_test:
        print(json.dumps(run_self_test(), indent=2, sort_keys=True))
        return 0
    root = find_repo_root(args.repo_root)
    paths = build_project_paths(root)
    views = tuple(v.strip() for v in args.views.split(",") if v.strip())
    for vk in views:
        if vk not in ALLOWED_VIEWS:
            raise ValueError(f"Refused: active scope strictly {sorted(ALLOWED_VIEWS)}, got {vk!r}")
    if args.run_open_q1 and not args.dry_run:
        rep = run_open_q1_literal_suite(root, views=views, inner_maxiter=args.inner_maxiter, outer_maxiter=args.outer_maxiter, max_workers=args.max_workers, output_json=args.output_json)
        print(json.dumps({"status": "ok", "model_id": MODEL_ID, "variants": sorted(rep["variants"]), "locked_test_rows_read": 0, "post_2018_value_rows_read": 0}, indent=2))
        return 0
    ledger = inspect_authorized_open_quadrants(paths["processed_dir"] / "locks" / "opening_ledger.tsv")
    print(json.dumps({
        "model_id": MODEL_ID, "mode": "dry_run_ready",
        "authorized_open_quadrants": ledger["authorized_open"],
        "closed_open_quadrants": ledger["closed_open"],
        "sealed_locked_test_quadrants": ledger["sealed_locked_test"],
        "joint_features": list(DEFAULT_JOINT_TW_US_FEATURES),
        "us_adapted_features": list(DEFAULT_US_ADAPTED_FEATURES),
        "topologies": list(DEFAULT_TOPOLOGIES),
        "fixed_tau_p": LITERAL_FIXED_TAU_P, "fixed_tau_frac": LITERAL_FIXED_TAU_FRAC,
        "locked_test_rows_read": 0, "post_2018_value_rows_read": 0,
    }, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
