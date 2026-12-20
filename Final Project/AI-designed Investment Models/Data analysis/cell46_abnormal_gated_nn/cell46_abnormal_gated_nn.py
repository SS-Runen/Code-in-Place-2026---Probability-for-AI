"""Model-specific lock-compliant implementation of the W6 Cell 46 Abnormal-Value Gated Neural Network (128 tanh -> 2 linear predicting (m_hat, z_hat = ln w)) and comparable baselines (`plain_ridge`, `gated_linear`) isolated under `Data analysis/cell46_abnormal_gated_nn/` with outputs under git-ignored `processed/model_preprocessed/cell46_abnormal_gated_nn/`.

Written on 2026-12-19 (Gemini 4 Neon in Google Antigravity) implementing the candidate model proposed in W6 Alignment. Beyond PAI.ipynb Cells 46-49 ("Mapping of Economic and Business Metrics to Prices and Price Changes", updated 2026-12-19 to 128 tanh -> 2 linear predicting (m_hat, z_hat = ln w) strictly for the active project-wide horizon scope h = 0 [Tier 1] and h = 1 [Tier 2] across all quadrants and cutoffs [2018-12, 2022-12], with h = 12, 36, 60 retired project-wide per W6 Cell 37 & Entry 305, and no prior (m, w) inputs in the neural network location predictors) under all locked Stage 5 governance rules (Entries 252-273, 294-305: W5_2004_tw_us_overlap within-economy z-scoring, Option M-A selective macro smoothing, NL-H3 robust_softsign on financial ratios, NL-H2 pw_lin_iso additive linear-skip on earnings_yield, D2 pair1_10y_curve guard, unconditional ban on is_TW and model_stratum_id predictors, Option 2A Student-t(m) + Hurdle-LogNormal(w) scoring with locked D4c het as primary scale head alongside homo_no_lag and het_mcap_only_no_lag diagnostics, strict opening_ledger.tsv fail-closed seal enforcement, G1-19 50%-SE tie-band ordered lexicographically (model_complexity -> feature_count) excluding data collection cost, dual frozen CS + purged TB evaluation with min(CS, TB) sanity check, apples-to-apples Joint TW+US vs. US-Adapted scoring, comparable normality/C1/objective ablations, Suite 10C OOF is_TW ROC-AUC/BSS audit, and exact analytical input-gradient attribution per W6 Cell 57).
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
from core.scoring import compute_ipw_company_mean_score, select_winner_cheapest_within_50pct_bound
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
    _is_multi_period_change_col,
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
    _row_month_str,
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
from stages.stage3_align import ALIGNED_TIER2_COLUMNS, MACRO_PANEL_COLUMNS
from stages.stage3_evaluate import _estimate_fold_student_t_df, _month_to_int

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

MODEL_ID = "cell46_abnormal_gated_nn"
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
    "plain_ridge": 1,
    "gated_linear": 2,
    "cell46_tanh_128": 3,
    "collapsed_parsimony": 3,
    "cell46_legacy_3layer": 4,
    "cell46_literal": 4,
}
MODEL_GRADING_COST_RULE = "lexicographic_model_complexity_then_feature_count_excluding_collection_cost"
NEGATIVE_CONTROL_C1_COL = "imf_real_gdp_growth"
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
DEFAULT_US_ADAPTED_EXTRA_FEATURES = (
    "us_rdpi_12m_pct",
    "operating_margin",
    "gross_profitability",
    "debt_to_assets",
    "net_debt_to_assets",
    "cash_to_assets",
)
DEFAULT_US_ADAPTED_FEATURES = DEFAULT_JOINT_TW_US_FEATURES + DEFAULT_US_ADAPTED_EXTRA_FEATURES
ANNUAL_COUNTRY_IMF_FINGERPRINT_COLS = frozenset({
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
})

# The ONE table of comparable variants: `run_comparable_variant_suite` (cross-validation) and `load_cell46_training_inputs_of_authorized_quadrant` (frozen fit) both read it through `resolve_comparable_variant_specs`.
# Each tuple: (variant_name, feature set, market_subset, which views the suite runs, loss_mode, gate_input_mode, tail_mode, name of the suite switch that includes the variant or None for always).
# Feature sets: "joint", "us_adapted", and the same without the negative-control column NEGATIVE_CONTROL_C1_COL ("joint_without_c1", "us_adapted_without_c1").
COMPARABLE_VARIANT_SPECS = (
    ("joint_tw_us_primary", "joint", "ALL", "views", "option2a_mle", "pre_softsign_z", "gaussian", None),
    ("us_adapted_primary", "us_adapted", "US", "views", "option2a_mle", "pre_softsign_z", "gaussian", None),
    ("us_only_shared_features_control", "joint", "US", "ablation_views", "option2a_mle", "pre_softsign_z", "gaussian", None),
    ("joint_tw_us_without_c1", "joint_without_c1", "ALL", "ablation_views", "option2a_mle", "pre_softsign_z", "gaussian", "include_c1_ablation"),
    ("us_adapted_without_c1", "us_adapted_without_c1", "US", "ablation_views", "option2a_mle", "pre_softsign_z", "gaussian", "include_c1_ablation"),
    ("joint_tw_us_gaussian_mse_ablation", "joint", "ALL", "ablation_views", "gaussian_mse", "pre_softsign_z", "gaussian", "include_loss_ablation"),
    ("joint_tw_us_post_softsign_gaussian_ablation", "joint", "ALL", "ablation_views", "option2a_mle", "locked_post_softsign", "gaussian", "include_normality_ablation"),
    ("joint_tw_us_empirical_rank_ablation", "joint", "ALL", "ablation_views", "option2a_mle", "pre_softsign_z", "empirical_rank", "include_normality_ablation"),
)
# Quadrants whose rows a frozen fit may train on (pre-cutoff rows of training companies); every other quadrant is refused before any file is opened.
FROZEN_FIT_TRAINING_QUADRANTS = ("Q1_18", "Q1_22")
VIEW_KEY_TO_TIER_AND_HORIZON = {"tier1": ("tier1", 0), "h1": ("tier2", 1)}

DEFAULT_ABNORMAL_TAIL_P_GRID = (0.05, 0.20, 0.30)
DEFAULT_ABNORMAL_PROP_GRID = (0.15, 0.20, 0.30, 0.50)
DEFAULT_L2_WEIGHT_DECAY_GRID = (1e-2, 1e-1, 1.0)
DEFAULT_PLAIN_RIDGE_L2_GRID = (1.0, 10.0, 100.0, 500.0, 2000.0)
IQR_TO_NORMAL_SIGMA = 1.3489795003920134
LOG_SCALE_L2_PRIOR = 1e-4
MAX_NN_ROWS_GUARD = 50_000
MAX_NN_FEATURES_GUARD = 128


def compute_model_grading_cost_rank(topology, feature_count):
    """Returns student-locked G1-19 model-grading parsimony key ordered lexicographically (model_complexity -> feature_count), explicitly excluding data collection cost. Pure function."""
    topo = str(topology).strip()
    if topo not in MODEL_COMPLEXITY_RANK:
        raise ValueError(f"Unknown topology {topology!r} for model grading complexity rank")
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


def detect_feature_governance_and_collinearity_notes(feature_columns, *, pooled_cross_market=True):
    """Returns non-blocking audit notes flagging negative control C1, accounting collinearity (`net_debt_to_assets = debt_to_assets - cash_to_assets`), and Suite 10C annual IMF fingerprinting risk. Pure function."""
    col_set = set(feature_columns)
    notes = []
    if NEGATIVE_CONTROL_C1_COL in col_set:
        notes.append({
            "code": "NEGATIVE_CONTROL_C1_INCLUDED",
            "column": NEGATIVE_CONTROL_C1_COL,
            "detail": "imf_real_gdp_growth is registered built-in negative control C1 (output_labour); evaluate with matched no-C1 ablation and min(CS, TB) sanity check.",
        })
    if {"debt_to_assets", "cash_to_assets", "net_debt_to_assets"}.issubset(col_set):
        notes.append({
            "code": "ACCOUNTING_IDENTITY_COLLINEARITY",
            "columns": ["debt_to_assets", "cash_to_assets", "net_debt_to_assets"],
            "detail": "Exact raw accounting identity net_debt_to_assets = debt_to_assets - cash_to_assets (stage3_align.py L2354, L2428); handled smoothly by L2 regularization and robust_softsign, noted transparently for attribution.",
        })
    annual_imf = sorted(ANNUAL_COUNTRY_IMF_FINGERPRINT_COLS.intersection(col_set))
    if pooled_cross_market and annual_imf:
        notes.append({
            "code": "SUITE10C_ANNUAL_IMF_FINGERPRINT_RISK",
            "columns": annual_imf,
            "detail": "Pooled nonlinear models receiving annual country-specific IMF series carry documented Suite 10C is_TW fingerprinting risk (student-accepted specifically for this Cell 46 model); mandatory OOF is_TW ROC-AUC/BSS audit attached.",
        })
    return notes


def validate_candidate_feature_list(
    feature_columns,
    *,
    pooled_cross_market=True,
    enforce_no_prior_prices=True,
    enforce_no_price_containing=False,
    enforce_no_multi_period_changes=False,
):
    """Validates candidate input columns against locked Stage 5 anti-jurisdiction, D2 collinearity, and Cell 46 no-lag/causality guards. Pure function."""
    cols = [str(c).strip() for c in feature_columns if str(c).strip()]
    if not cols:
        raise ValueError("Refused: feature_columns must be non-empty")
    if len(set(cols)) != len(cols):
        raise ValueError("Refused: duplicate column names in feature_columns")
    if len(cols) > MAX_NN_FEATURES_GUARD:
        raise ValueError(f"Refused: feature count {len(cols)} exceeds bounded limit {MAX_NN_FEATURES_GUARD}")

    tier2_set = set(ALIGNED_TIER2_COLUMNS)
    for col in cols:
        if col in FORBIDDEN_PREDICTOR_COLS or col in NON_FEATURE_ALIGNED_COLS:
            raise LockViolationError(
                f"Refused: column {col!r} is forbidden as a predictive model input under Governance §3.5 / anti-leakage rules"
            )
        if col in CATEGORICAL_CODE_COLS:
            raise ValueError(f"Refused: categorical code column {col!r} is not a continuous normal metric")
        if col not in tier2_set:
            raise ValueError(f"Refused: unknown column {col!r} absent from canonical ALIGNED_TIER2_COLUMNS")
        if pooled_cross_market and (col in SINGLE_ECONOMY_MACRO_COLS or col in SINGLE_MARKET_FIRM_COLS):
            raise LockViolationError(
                f"Refused: single-market column {col!r} leaks jurisdiction via missingness/support in pooled cross-market mode (set pooled_cross_market=False only for single-market sub-models)"
            )
        if enforce_no_prior_prices and col in PRIOR_PRICE_LAG_COLS:
            raise ValueError(
                f"Refused: prior-price column {col!r} violates Cell 46 enforce_no_prior_prices=True"
            )
        if enforce_no_price_containing and col in PRICE_CONTAINING_COLS:
            raise ValueError(
                f"Refused: price-containing column {col!r} violates enforce_no_price_containing=True"
            )
        if enforce_no_multi_period_changes and _is_multi_period_change_col(col):
            raise ValueError(
                f"Refused: multi-period change column {col!r} violates enforce_no_multi_period_changes=True"
            )

    col_set = set(cols)
    if H4_SENSITIVITY_ONLY_COLS.intersection(col_set) and (
        "home_10y_yield" in col_set and "home_yield_curve" in col_set
    ):
        raise ValueError(
            "Refused: H4/D2 exact collinearity violation — do not stack home_short_rate with (home_10y_yield, home_yield_curve)"
        )
    return tuple(cols)


def compute_two_sided_tail_probabilities(X_metrics, obs_mask, *, tail_mode="gaussian", train_sorted_cols=None, np=None, sp_stats=None):
    """Computes two-sided abnormality tail probabilities `p_{i,j} in [0, 1]` under Gaussian normality (`2*Phi(-|x|)`) or training empirical ECDF. Pure function."""
    if np is None or sp_stats is None:
        np, sp_stats, _, _ = _require_scientific_stack()
    X_a = np.asarray(X_metrics, dtype=np.float64)
    M_a = np.asarray(obs_mask, dtype=bool)
    if X_a.ndim != 2 or M_a.shape != X_a.shape:
        raise ValueError("X_metrics and obs_mask must be matching 2D arrays")

    n, d = X_a.shape
    p_tail = np.ones((n, d), dtype=np.float64)
    if tail_mode == "gaussian":
        abs_x = np.abs(np.where(M_a, X_a, 0.0))
        p_all = 2.0 * sp_stats.norm.sf(abs_x)
        p_tail = np.where(M_a, np.clip(p_all, 0.0, 1.0), 1.0)
    elif tail_mode == "empirical_rank":
        if train_sorted_cols is None or len(train_sorted_cols) != d:
            raise ValueError("empirical_rank tail_mode requires train_sorted_cols matching feature width")
        for j in range(d):
            ref = np.asarray(train_sorted_cols[j], dtype=np.float64)
            if ref.size < 2:
                continue
            col_mask = M_a[:, j]
            if not np.any(col_mask):
                continue
            xv = X_a[col_mask, j]
            left = np.searchsorted(ref, xv, side="left")
            right = np.searchsorted(ref, xv, side="right")
            cdf = (0.5 * (left + right)) / float(ref.size)
            two_sided = 2.0 * np.minimum(cdf, 1.0 - cdf)
            p_tail[col_mask, j] = np.clip(two_sided, 0.0, 1.0)
    else:
        raise ValueError(f"Unknown tail_mode {tail_mode!r}; expected 'gaussian' or 'empirical_rank'")
    return p_tail


def compute_abnormal_gate_mask(
    X_metrics,
    obs_mask,
    *,
    tau_p=0.10,
    tau_frac=0.30,
    tail_mode="gaussian",
    train_sorted_cols=None,
    np=None,
    sp_stats=None,
):
    """Evaluates the exact Cell 46 abnormal-value proportion trigger and per-cell abnormal indicator mask on observed non-missing metrics. Pure function."""
    if not (0.0 < float(tau_p) < 1.0):
        raise ValueError(f"tau_p must lie in (0, 1), got {tau_p}")
    if not (0.0 < float(tau_frac) <= 1.0):
        raise ValueError(f"tau_frac must lie in (0, 1], got {tau_frac}")
    if np is None or sp_stats is None:
        np, sp_stats, _, _ = _require_scientific_stack()

    M_a = np.asarray(obs_mask, dtype=bool)
    p_tail = compute_two_sided_tail_probabilities(
        X_metrics,
        M_a,
        tail_mode=tail_mode,
        train_sorted_cols=train_sorted_cols,
        np=np,
        sp_stats=sp_stats,
    )
    is_abn = M_a & (p_tail < float(tau_p))
    obs_count = np.sum(M_a, axis=1)
    abn_count = np.sum(is_abn, axis=1)
    abn_prop = np.where(obs_count > 0, abn_count / np.maximum(obs_count, 1), 0.0)
    row_triggered = (obs_count > 0) & (abn_prop >= float(tau_frac) - 1e-12)
    active_boost_mask = (row_triggered[:, None] & is_abn).astype(np.float64)
    return {
        "p_tail": p_tail,
        "is_abnormal": is_abn,
        "abnormal_proportion": abn_prop,
        "row_triggered": row_triggered,
        "active_boost_mask": active_boost_mask,
        "trigger_rate": float(np.mean(row_triggered)) if row_triggered.size else 0.0,
        "mean_abnormal_prop": float(np.mean(abn_prop)) if abn_prop.size else 0.0,
    }


def _sigmoid_stable(x, np):
    """Numerically stable logistic sigmoid. Pure function."""
    x_c = np.clip(x, -40.0, 40.0)
    return 1.0 / (1.0 + np.exp(-x_c))


def multipliers_from_alpha(alpha, *, max_multiplier=5.0, np=None):
    """Maps unconstrained `alpha` vector smoothly to abnormal multipliers `m_j in (1.0, max_multiplier)`. Pure function."""
    if np is None:
        np, _, _, _ = _require_scientific_stack()
    a = np.asarray(alpha, dtype=np.float64).ravel()
    sig = _sigmoid_stable(a, np)
    span = float(max_multiplier) - 1.0
    mult = 1.0 + span * sig
    dmult_dalpha = span * sig * (1.0 - sig)
    return mult, dmult_dalpha


def _unpack_nn_params(theta, *, d_metrics, d_flags, hidden1, hidden2, topology, include_log_scales=False):
    """Unpacks flat parameter vector `theta` into `(alpha, weights_dict, next_idx)` for `cell46_tanh_128` (`d -> H tanh -> 2`), `gated_linear` (`d -> 2`), or legacy `cell46_legacy_3layer` (`d -> h1 lin -> h2 tanh -> 2`). Pure function."""
    d_in = int(d_metrics + d_flags)
    idx = 0
    alpha = theta[idx : idx + d_metrics]
    idx += d_metrics
    if topology in ("cell46_tanh_128", "collapsed_parsimony"):
        W2 = theta[idx : idx + d_in * hidden2].reshape(d_in, hidden2)
        idx += d_in * hidden2
        b2 = theta[idx : idx + hidden2]
        idx += hidden2
        W3 = theta[idx : idx + hidden2 * 2].reshape(hidden2, 2)
        idx += hidden2 * 2
        b3 = theta[idx : idx + 2]
        idx += 2
        w_map = {"W2": W2, "b2": b2, "W3": W3, "b3": b3}
    elif topology == "gated_linear":
        W_lin = theta[idx : idx + d_in * 2].reshape(d_in, 2)
        idx += d_in * 2
        b_lin = theta[idx : idx + 2]
        idx += 2
        w_map = {"W_lin": W_lin, "b_lin": b_lin}
    elif topology in ("cell46_legacy_3layer", "cell46_literal"):
        W1 = theta[idx : idx + d_in * hidden1].reshape(d_in, hidden1)
        idx += d_in * hidden1
        b1 = theta[idx : idx + hidden1]
        idx += hidden1
        W2 = theta[idx : idx + hidden1 * hidden2].reshape(hidden1, hidden2)
        idx += hidden1 * hidden2
        b2 = theta[idx : idx + hidden2]
        idx += hidden2
        W3 = theta[idx : idx + hidden2 * 2].reshape(hidden2, 2)
        idx += hidden2 * 2
        b3 = theta[idx : idx + 2]
        idx += 2
        w_map = {"W1": W1, "b1": b1, "W2": W2, "b2": b2, "W3": W3, "b3": b3}
    else:
        raise ValueError(
            f"Unknown topology {topology!r}; expected 'cell46_tanh_128', 'gated_linear', or 'cell46_legacy_3layer'"
        )
    if include_log_scales:
        w_map["log_s_m"] = float(theta[idx])
        w_map["log_s_z"] = float(theta[idx + 1])
        idx += 2
    return alpha, w_map, idx


def _forward_nn_core(
    theta,
    X_metrics,
    X_flags,
    active_boost_mask,
    *,
    hidden1,
    hidden2,
    topology,
    max_multiplier,
    include_log_scales=False,
    np,
):
    """Pure vectorized forward pass of the Abnormal-Value Gated Neural Network / Gated Linear model returning standardized `(m_hat, z_hat)` and forward cache."""
    n, d_metrics = X_metrics.shape
    d_flags = int(X_flags.shape[1]) if X_flags is not None and X_flags.size else 0
    alpha, w_map, _ = _unpack_nn_params(
        theta,
        d_metrics=d_metrics,
        d_flags=d_flags,
        hidden1=hidden1,
        hidden2=hidden2,
        topology=topology,
        include_log_scales=include_log_scales,
    )
    mult, dmult_dalpha = multipliers_from_alpha(alpha, max_multiplier=max_multiplier, np=np)
    eff_mult = 1.0 + (mult[None, :] - 1.0) * active_boost_mask
    X_gated = X_metrics * eff_mult
    if d_flags > 0:
        X_in = np.concatenate([X_gated, X_flags], axis=1)
    else:
        X_in = X_gated

    if topology == "gated_linear":
        Y_hat = X_in @ w_map["W_lin"] + w_map["b_lin"][None, :]
        cache = {"X_in": X_in, "H1": None, "H2": None, "mult": mult, "dmult_dalpha": dmult_dalpha, "eff_mult": eff_mult}
    elif topology in ("cell46_legacy_3layer", "cell46_literal"):
        H1 = X_in @ w_map["W1"] + w_map["b1"][None, :]
        Z2 = H1 @ w_map["W2"] + w_map["b2"][None, :]
        H2 = np.tanh(Z2)
        Y_hat = H2 @ w_map["W3"] + w_map["b3"][None, :]
        cache = {"X_in": X_in, "H1": H1, "H2": H2, "mult": mult, "dmult_dalpha": dmult_dalpha, "eff_mult": eff_mult}
    else:
        Z2 = X_in @ w_map["W2"] + w_map["b2"][None, :]
        H2 = np.tanh(Z2)
        Y_hat = H2 @ w_map["W3"] + w_map["b3"][None, :]
        cache = {"X_in": X_in, "H1": None, "H2": H2, "mult": mult, "dmult_dalpha": dmult_dalpha, "eff_mult": eff_mult}
    return Y_hat, cache, w_map


def nn_loss_and_grad(
    theta,
    X_metrics,
    X_flags,
    active_boost_mask,
    Y_std,
    target_weights,
    *,
    hidden1=128,
    hidden2=128,
    topology="cell46_tanh_128",
    loss_mode="gaussian_mse",
    fixed_m_df=5.0,
    l2_weight_decay=1e-1,
    l2_mult_penalty=1e-2,
    max_multiplier=5.0,
    np=None,
):
    """Computes exact regularized objective and analytical gradient vector w.r.t. `(alpha, W, b[, log_s_m, log_s_z])` under `gaussian_mse` (Gaussian MLE = MSE) or `option2a_mle` (exact Student-t(m) + LogNormal(z) negative log-likelihood = MLE gradient ascent). Pure function."""
    if np is None:
        np, _, _, _ = _require_scientific_stack()
    if loss_mode not in ("gaussian_mse", "option2a_mle"):
        raise ValueError(f"Unknown loss_mode {loss_mode!r}; expected 'gaussian_mse' or 'option2a_mle'")
    use_mle = loss_mode == "option2a_mle"
    n, d_metrics = X_metrics.shape

    Y_hat, cache, w_map = _forward_nn_core(
        theta,
        X_metrics,
        X_flags,
        active_boost_mask,
        hidden1=hidden1,
        hidden2=hidden2,
        topology=topology,
        max_multiplier=max_multiplier,
        include_log_scales=use_mle,
        np=np,
    )
    err = Y_hat - Y_std
    w_t = np.asarray(target_weights, dtype=np.float64)
    scale_grad_tail = None
    if use_mle:
        nu = float(fixed_m_df)
        if not (math.isfinite(nu) and nu > 2.0):
            raise ValueError(f"fixed_m_df must be > 2.0 for Student-t MLE, got {fixed_m_df}")
        ls_m = float(w_map["log_s_m"])
        ls_z = float(w_map["log_s_z"])
        sm2 = math.exp(2.0 * ls_m)
        sz2 = math.exp(2.0 * ls_z)
        rm = err[:, 0]
        rz = err[:, 1]
        wm = w_t[:, 0]
        wz = w_t[:, 1]
        rm2 = rm * rm
        rz2 = rz * rz
        denom_m = nu * sm2 + rm2
        nll_m = float(np.sum(wm * (ls_m + 0.5 * (nu + 1.0) * np.log(1.0 + rm2 / (nu * sm2)))))
        nll_z = float(np.sum(wz * (ls_z + 0.5 * rz2 / sz2)))
        prior_ls = float(LOG_SCALE_L2_PRIOR) * (ls_m * ls_m + ls_z * ls_z)
        data_loss = nll_m + nll_z + prior_ls
        dY = np.column_stack([
            wm * ((nu + 1.0) * rm / denom_m),
            wz * (rz / sz2),
        ])
        d_ls_m = float(np.sum(wm * (1.0 - ((nu + 1.0) * rm2) / denom_m))) + 2.0 * float(LOG_SCALE_L2_PRIOR) * ls_m
        d_ls_z = float(np.sum(wz * (1.0 - rz2 / sz2))) + 2.0 * float(LOG_SCALE_L2_PRIOR) * ls_z
        scale_grad_tail = np.array([d_ls_m, d_ls_z], dtype=np.float64)
    else:
        data_loss = 0.5 * float(np.sum(w_t * err * err))
        dY = w_t * err

    reg_loss = float(l2_mult_penalty) * float(np.sum((cache["mult"] - 1.0) ** 2))

    if topology == "gated_linear":
        W_lin = w_map["W_lin"]
        reg_loss += 0.5 * float(l2_weight_decay) * float(np.sum(W_lin * W_lin))
        dW_lin = cache["X_in"].T @ dY + float(l2_weight_decay) * W_lin
        db_lin = np.sum(dY, axis=0)
        dX_in = dY @ W_lin.T
        dX_gated = dX_in[:, :d_metrics]
        dmult_data = np.sum(dX_gated * active_boost_mask * X_metrics, axis=0)
        dmult_reg = 2.0 * float(l2_mult_penalty) * (cache["mult"] - 1.0)
        dalpha = (dmult_data + dmult_reg) * cache["dmult_dalpha"]
        parts = [dalpha.ravel(), dW_lin.ravel(), db_lin.ravel()]
        if scale_grad_tail is not None:
            parts.append(scale_grad_tail)
        return float(data_loss + reg_loss), np.concatenate(parts).astype(np.float64)

    H2 = cache["H2"]
    W3 = w_map["W3"]
    W2 = w_map["W2"]
    reg_loss += 0.5 * float(l2_weight_decay) * (float(np.sum(W3 * W3)) + float(np.sum(W2 * W2)))

    dW3 = H2.T @ dY + float(l2_weight_decay) * W3
    db3 = np.sum(dY, axis=0)
    dH2 = dY @ W3.T
    dZ2 = dH2 * (1.0 - H2 * H2)

    if topology in ("cell46_legacy_3layer", "cell46_literal"):
        W1 = w_map["W1"]
        H1 = cache["H1"]
        reg_loss += 0.5 * float(l2_weight_decay) * float(np.sum(W1 * W1))
        dW2 = H1.T @ dZ2 + float(l2_weight_decay) * W2
        db2 = np.sum(dZ2, axis=0)
        dH1 = dZ2 @ W2.T
        dW1 = cache["X_in"].T @ dH1 + float(l2_weight_decay) * W1
        db1 = np.sum(dH1, axis=0)
        dX_in = dH1 @ W1.T
    else:
        dW2 = cache["X_in"].T @ dZ2 + float(l2_weight_decay) * W2
        db2 = np.sum(dZ2, axis=0)
        dX_in = dZ2 @ W2.T

    dX_gated = dX_in[:, :d_metrics]
    dmult_data = np.sum(dX_gated * active_boost_mask * X_metrics, axis=0)
    dmult_reg = 2.0 * float(l2_mult_penalty) * (cache["mult"] - 1.0)
    dalpha = (dmult_data + dmult_reg) * cache["dmult_dalpha"]

    if topology in ("cell46_legacy_3layer", "cell46_literal"):
        parts = [
            dalpha.ravel(),
            dW1.ravel(),
            db1.ravel(),
            dW2.ravel(),
            db2.ravel(),
            dW3.ravel(),
            db3.ravel(),
        ]
    else:
        parts = [
            dalpha.ravel(),
            dW2.ravel(),
            db2.ravel(),
            dW3.ravel(),
            db3.ravel(),
        ]
    if scale_grad_tail is not None:
        parts.append(scale_grad_tail)
    return float(data_loss + reg_loss), np.concatenate(parts).astype(np.float64)


def fit_abnormal_gated_nn(
    X_metrics_tr,
    obs_mask_tr,
    m_tr,
    w_tr,
    *,
    X_tail_tr=None,
    X_flags_tr=None,
    ne_skip_tr=None,
    sample_weights_tr=None,
    tau_p=0.20,
    tau_frac=0.30,
    tail_mode="gaussian",
    topology="cell46_tanh_128",
    loss_mode="gaussian_mse",
    fixed_m_df=5.0,
    hidden1=128,
    hidden2=128,
    l2_weight_decay=1e-1,
    l2_mult_penalty=1e-2,
    ne_skip_ridge=10.0,
    max_multiplier=5.0,
    maxiter=200,
    seed=20261219,
    np=None,
    sp_stats=None,
    sp_opt=None,
):
    """Fits the Cell 46 Abnormal-Value Gated Neural Network + optional NL-H2 linear-skip via deterministic L-BFGS-B under `option2a_mle` or `gaussian_mse`. Pure function."""
    if np is None or sp_stats is None or sp_opt is None:
        np, sp_stats, sp_opt, _ = _require_scientific_stack()
    if loss_mode not in ("gaussian_mse", "option2a_mle"):
        raise ValueError(f"Unknown loss_mode {loss_mode!r}; expected 'gaussian_mse' or 'option2a_mle'")
    use_mle = loss_mode == "option2a_mle"

    X_m = np.asarray(X_metrics_tr, dtype=np.float64)
    M_m = np.asarray(obs_mask_tr, dtype=bool)
    X_tail = X_m if X_tail_tr is None else np.asarray(X_tail_tr, dtype=np.float64)
    if X_tail.shape != X_m.shape:
        raise ValueError(f"X_tail_tr shape {X_tail.shape} must match X_metrics_tr shape {X_m.shape}")
    m_a = np.asarray(m_tr, dtype=np.float64).ravel()
    w_a = np.asarray(w_tr, dtype=np.float64).ravel()
    n, d_metrics = X_m.shape
    if n > MAX_NN_ROWS_GUARD:
        raise ValueError(f"Row count {n} exceeds MAX_NN_ROWS_GUARD={MAX_NN_ROWS_GUARD}")
    if d_metrics > MAX_NN_FEATURES_GUARD:
        raise ValueError(f"Metric count {d_metrics} exceeds MAX_NN_FEATURES_GUARD={MAX_NN_FEATURES_GUARD}")
    if X_flags_tr is None:
        X_f = np.zeros((n, 0), dtype=np.float64)
    else:
        X_f = np.asarray(X_flags_tr, dtype=np.float64)
    d_flags = int(X_f.shape[1])

    pos_mask = np.isfinite(w_a) & (w_a > 0.0)
    if int(np.sum(pos_mask)) < 5:
        raise ValueError("Insufficient positive-width w > 0 training rows to fit Hurdle-LogNormal z = ln(w) head")
    z_a = np.where(pos_mask, np.log(np.where(pos_mask, w_a, 1.0)), 0.0)

    sw = (
        np.ones(n, dtype=np.float64)
        if sample_weights_tr is None
        else np.asarray(sample_weights_tr, dtype=np.float64).ravel()
    )
    sw = np.where(np.isfinite(sw) & (sw > 0.0), sw, 0.0)
    sw_m_sum = max(float(np.sum(sw)), 1e-12)
    sw_z_sum = max(float(np.sum(sw[pos_mask])), 1e-12)

    mu_m = float(np.sum(sw * m_a) / sw_m_sum)
    sd_m = max(math.sqrt(max(float(np.sum(sw * (m_a - mu_m) ** 2) / sw_m_sum), 1e-12)), 1e-6)
    mu_z = float(np.sum(sw[pos_mask] * z_a[pos_mask]) / sw_z_sum)
    sd_z = max(math.sqrt(max(float(np.sum(sw[pos_mask] * (z_a[pos_mask] - mu_z) ** 2) / sw_z_sum), 1e-12)), 1e-6)

    Y_std = np.column_stack([
        (m_a - mu_m) / sd_m,
        np.where(pos_mask, (z_a - mu_z) / sd_z, 0.0),
    ])
    target_weights = np.column_stack([
        sw / sw_m_sum,
        np.where(pos_mask, sw / sw_z_sum, 0.0),
    ])

    train_sorted_cols = None
    if tail_mode == "empirical_rank":
        train_sorted_cols = [np.sort(X_tail[M_m[:, j], j]) for j in range(d_metrics)]

    gate_tr = compute_abnormal_gate_mask(
        X_tail,
        M_m,
        tau_p=tau_p,
        tau_frac=tau_frac,
        tail_mode=tail_mode,
        train_sorted_cols=train_sorted_cols,
        np=np,
        sp_stats=sp_stats,
    )

    rng = np.random.default_rng(int(seed))
    d_in = d_metrics + d_flags
    alpha0 = np.full(d_metrics, -2.5, dtype=np.float64)
    if topology == "gated_linear":
        W_lin0 = rng.normal(0.0, math.sqrt(1.0 / max(d_in, 1)) * 0.1, size=(d_in, 2))
        b_lin0 = np.zeros(2, dtype=np.float64)
        theta_nn0 = np.concatenate([alpha0, W_lin0.ravel(), b_lin0])
    elif topology in ("cell46_tanh_128", "collapsed_parsimony"):
        W2_0 = rng.normal(0.0, math.sqrt(1.0 / max(d_in, 1)), size=(d_in, hidden2))
        b2_0 = np.zeros(hidden2, dtype=np.float64)
        W3_0 = rng.normal(0.0, math.sqrt(1.0 / max(hidden2, 1)) * 0.1, size=(hidden2, 2))
        b3_0 = np.zeros(2, dtype=np.float64)
        theta_nn0 = np.concatenate([alpha0, W2_0.ravel(), b2_0, W3_0.ravel(), b3_0])
    elif topology in ("cell46_legacy_3layer", "cell46_literal"):
        W1_0 = rng.normal(0.0, math.sqrt(1.0 / max(d_in, 1)), size=(d_in, hidden1))
        b1_0 = np.zeros(hidden1, dtype=np.float64)
        W2_0 = rng.normal(0.0, math.sqrt(1.0 / max(hidden1, 1)), size=(hidden1, hidden2))
        b2_0 = np.zeros(hidden2, dtype=np.float64)
        W3_0 = rng.normal(0.0, math.sqrt(1.0 / max(hidden2, 1)) * 0.1, size=(hidden2, 2))
        b3_0 = np.zeros(2, dtype=np.float64)
        theta_nn0 = np.concatenate([alpha0, W1_0.ravel(), b1_0, W2_0.ravel(), b2_0, W3_0.ravel(), b3_0])
    else:
        raise ValueError(f"Unknown topology {topology!r}")

    n_nn_params = int(theta_nn0.size)
    if use_mle:
        theta0 = np.concatenate([theta_nn0, np.zeros(2, dtype=np.float64)])
        bounds = [(None, None)] * n_nn_params + [(-5.0, 5.0), (-5.0, 5.0)]
    else:
        theta0 = theta_nn0
        bounds = None

    def _obj(th):
        return nn_loss_and_grad(
            th,
            X_m,
            X_f,
            gate_tr["active_boost_mask"],
            Y_std,
            target_weights,
            hidden1=hidden1,
            hidden2=hidden2,
            topology=topology,
            loss_mode=loss_mode,
            fixed_m_df=fixed_m_df,
            l2_weight_decay=l2_weight_decay,
            l2_mult_penalty=l2_mult_penalty,
            max_multiplier=max_multiplier,
            np=np,
        )

    opt_res = sp_opt.minimize(
        _obj,
        theta0,
        method="L-BFGS-B",
        jac=True,
        bounds=bounds,
        options={"maxiter": int(maxiter), "ftol": 1e-9},
    )
    theta_hat = np.asarray(opt_res.x, dtype=np.float64)

    Y_std_tr, _, w_map_hat = _forward_nn_core(
        theta_hat,
        X_m,
        X_f,
        gate_tr["active_boost_mask"],
        hidden1=hidden1,
        hidden2=hidden2,
        topology=topology,
        max_multiplier=max_multiplier,
        include_log_scales=use_mle,
        np=np,
    )
    pred_m_tr = mu_m + sd_m * Y_std_tr[:, 0]
    pred_z_tr = mu_z + sd_z * Y_std_tr[:, 1]

    # Locked NL-H2 additive linear-skip on US-only negative earnings_yield branch `ne`
    beta_ne_m = 0.0
    beta_ne_z = 0.0
    if ne_skip_tr is not None:
        ne_a = np.asarray(ne_skip_tr, dtype=np.float64).ravel()
        ne_a = np.where(np.isfinite(ne_a), ne_a, 0.0)
        denom_m = float(np.sum(ne_a * ne_a)) + float(ne_skip_ridge)
        if denom_m > 1e-12:
            beta_ne_m = float(np.sum(ne_a * (m_a - pred_m_tr)) / denom_m)
        ne_pos = ne_a[pos_mask]
        denom_z = float(np.sum(ne_pos * ne_pos)) + float(ne_skip_ridge)
        if denom_z > 1e-12:
            beta_ne_z = float(np.sum(ne_pos * (z_a[pos_mask] - pred_z_tr[pos_mask])) / denom_z)

    alpha_hat, _, _ = _unpack_nn_params(
        theta_hat,
        d_metrics=d_metrics,
        d_flags=d_flags,
        hidden1=hidden1,
        hidden2=hidden2,
        topology=topology,
        include_log_scales=use_mle,
    )
    learned_mult, _ = multipliers_from_alpha(alpha_hat, max_multiplier=max_multiplier, np=np)

    return {
        "theta": theta_hat,
        "d_metrics": int(d_metrics),
        "d_flags": int(d_flags),
        "hidden1": int(hidden1),
        "hidden2": int(hidden2),
        "topology": str(topology),
        "loss_mode": str(loss_mode),
        "fixed_m_df": float(fixed_m_df),
        "tau_p": float(tau_p),
        "tau_frac": float(tau_frac),
        "tail_mode": str(tail_mode),
        "uses_separate_tail_matrix": bool(X_tail_tr is not None),
        "max_multiplier": float(max_multiplier),
        "l2_weight_decay": float(l2_weight_decay),
        "l2_mult_penalty": float(l2_mult_penalty),
        "mu_m": mu_m,
        "sd_m": sd_m,
        "mu_z": mu_z,
        "sd_z": sd_z,
        "mle_sigma_m": float(sd_m * math.exp(w_map_hat["log_s_m"])) if use_mle else None,
        "mle_sigma_z": float(sd_z * math.exp(w_map_hat["log_s_z"])) if use_mle else None,
        "beta_ne_m": beta_ne_m,
        "beta_ne_z": beta_ne_z,
        "train_sorted_cols": train_sorted_cols,
        "learned_multipliers": learned_mult,
        "train_gate_trigger_rate": gate_tr["trigger_rate"],
        "n_nn_params": int(n_nn_params),
        "n_params": int(theta_hat.size),
        "optimizer_success": bool(opt_res.success),
        "optimizer_nit": int(opt_res.nit),
        "optimizer_loss": float(opt_res.fun),
    }


def predict_abnormal_gated_nn(
    model,
    X_metrics,
    obs_mask,
    *,
    X_tail=None,
    X_flags=None,
    ne_skip=None,
    pred_z_clip=(-20.0, 20.0),
    np=None,
    sp_stats=None,
):
    """Generates `(pred_m, pred_z = pred_ln_w)` predictions and abnormal-gate activation diagnostics. Pure function."""
    if np is None or sp_stats is None:
        np, sp_stats, _, _ = _require_scientific_stack()
    X_m = np.asarray(X_metrics, dtype=np.float64)
    M_m = np.asarray(obs_mask, dtype=bool)
    X_t = X_m if X_tail is None else np.asarray(X_tail, dtype=np.float64)
    n = X_m.shape[0]
    X_f = np.zeros((n, 0), dtype=np.float64) if X_flags is None else np.asarray(X_flags, dtype=np.float64)
    use_mle = model.get("loss_mode") == "option2a_mle"

    gate = compute_abnormal_gate_mask(
        X_t,
        M_m,
        tau_p=model["tau_p"],
        tau_frac=model["tau_frac"],
        tail_mode=model["tail_mode"],
        train_sorted_cols=model["train_sorted_cols"],
        np=np,
        sp_stats=sp_stats,
    )
    Y_std, cache, w_map = _forward_nn_core(
        model["theta"],
        X_m,
        X_f,
        gate["active_boost_mask"],
        hidden1=model["hidden1"],
        hidden2=model["hidden2"],
        topology=model["topology"],
        max_multiplier=model["max_multiplier"],
        include_log_scales=use_mle,
        np=np,
    )
    pred_m = model["mu_m"] + model["sd_m"] * Y_std[:, 0]
    pred_z = model["mu_z"] + model["sd_z"] * Y_std[:, 1]
    if ne_skip is not None:
        ne_a = np.where(np.isfinite(ne_skip), np.asarray(ne_skip, dtype=np.float64).ravel(), 0.0)
        pred_m = pred_m + model["beta_ne_m"] * ne_a
        pred_z = pred_z + model["beta_ne_z"] * ne_a
    if pred_z_clip is not None:
        pred_z = np.clip(pred_z, float(pred_z_clip[0]), float(pred_z_clip[1]))
    return {
        "pred_m": pred_m,
        "pred_z": pred_z,
        "gate": gate,
        "cache": cache,
        "w_map": w_map,
    }


def compute_input_gradient_attribution(
    model,
    X_metrics,
    obs_mask,
    *,
    feature_names=None,
    X_tail=None,
    X_flags=None,
    np=None,
    sp_stats=None,
):
    """Computes exact analytical gradients `d(m_hat)/d(X_{i,j})` and `d(z_hat)/d(X_{i,j})` per W6 Cell 57 interpretability guidance. Pure function."""
    if np is None or sp_stats is None:
        np, sp_stats, _, _ = _require_scientific_stack()
    pred = predict_abnormal_gated_nn(
        model,
        X_metrics,
        obs_mask,
        X_tail=X_tail,
        X_flags=X_flags,
        pred_z_clip=None,
        np=np,
        sp_stats=sp_stats,
    )
    eff_mult = pred["cache"]["eff_mult"]
    w_map = pred["w_map"]
    d_metrics = model["d_metrics"]
    n_rows = eff_mult.shape[0]
    grads = {}
    if model["topology"] == "gated_linear":
        W_lin = w_map["W_lin"]
        for k, out_name, scale_k in ((0, "m_direction", model["sd_m"]), (1, "ln_w_gap", model["sd_z"])):
            dX_in = np.broadcast_to((scale_k * W_lin[:, k])[None, :], (n_rows, W_lin.shape[0]))
            grads[out_name] = dX_in[:, :d_metrics] * eff_mult
    else:
        H2 = pred["cache"]["H2"]
        W3 = w_map["W3"]
        W2 = w_map["W2"]
        tanh_deriv = 1.0 - H2 * H2
        for k, out_name, scale_k in ((0, "m_direction", model["sd_m"]), (1, "ln_w_gap", model["sd_z"])):
            dZ2 = scale_k * tanh_deriv * W3[:, k][None, :]
            if model["topology"] in ("cell46_legacy_3layer", "cell46_literal"):
                dX_in = (dZ2 @ W2.T) @ w_map["W1"].T
            else:
                dX_in = dZ2 @ W2.T
            grads[out_name] = dX_in[:, :d_metrics] * eff_mult

    trig = pred["gate"]["row_triggered"]
    names = list(feature_names) if feature_names is not None else [f"f{j}" for j in range(d_metrics)]
    summary = []
    for j, name in enumerate(names):
        gm = grads["m_direction"][:, j]
        gz = grads["ln_w_gap"][:, j]
        summary.append({
            "feature": name,
            "learned_abnormal_multiplier": float(model["learned_multipliers"][j]),
            "mean_abs_grad_m": float(np.mean(np.abs(gm))),
            "mean_signed_grad_m": float(np.mean(gm)),
            "mean_abs_grad_ln_w": float(np.mean(np.abs(gz))),
            "mean_signed_grad_ln_w": float(np.mean(gz)),
            "mean_abs_grad_m_when_triggered": float(np.mean(np.abs(gm[trig]))) if np.any(trig) else None,
            "mean_abs_grad_m_when_normal": float(np.mean(np.abs(gm[~trig]))) if np.any(~trig) else None,
        })
    return {
        "grad_m": grads["m_direction"],
        "grad_ln_w": grads["ln_w_gap"],
        "gate_trigger_rate": pred["gate"]["trigger_rate"],
        "feature_summary": summary,
    }


def score_candidate_fold_all_scale_heads(
    r_m_cal,
    r_z_cal_pos,
    pos_cal_mask,
    w_tr,
    pred_m_te,
    pred_z_te,
    m_te,
    w_te,
    *,
    S_mcap_cal,
    S_mcap_te,
    S_d4c_cal=None,
    S_d4c_te=None,
    fixed_m_df,
    np=None,
    sp_stats=None,
):
    """Scores candidate `(pred_m, pred_z)` predictions under exact Option 2A Student-t(m) + Hurdle-LogNormal(w) across pure no-lag `homo`, no-lag `het_mcap_only`, and optional locked `D4c het`. Pure function."""
    if np is None or sp_stats is None:
        np, sp_stats, _, _ = _require_scientific_stack()
    res_mcap = score_option2a_predictions_both_scales(
        r_m_cal,
        r_z_cal_pos,
        S_mcap_cal,
        pos_cal_mask,
        w_tr,
        pred_m_te,
        pred_z_te,
        S_mcap_te,
        m_te,
        w_te,
        fixed_m_df=fixed_m_df,
        np=np,
        sp_stats=sp_stats,
    )
    out = {
        "pos_te_mask": res_mcap["pos_te_mask"],
        "pred_w_med": res_mcap["pred_w_med"],
        "homo_no_lag": {
            "joint_log10": res_mcap["homo_joint_log10"],
            "m_log10": res_mcap["homo_m_log10"],
            "w_log10": res_mcap["homo_w_log10"],
            "pit_m": res_mcap["pit_m_homo"],
            "pit_w": res_mcap["pit_w_homo"],
            "pred_w_mean": res_mcap["pred_w_mean_homo"],
            "p0_hat": res_mcap["p0_hat"],
        },
        "het_mcap_only_no_lag": {
            "joint_log10": res_mcap["het_joint_log10"],
            "m_log10": res_mcap["het_m_log10"],
            "w_log10": res_mcap["het_w_log10"],
            "pit_m": res_mcap["pit_m_het"],
            "pit_w": res_mcap["pit_w_het"],
            "pred_w_mean": res_mcap["pred_w_mean_het"],
            "p0_hat": res_mcap["p0_hat"],
        },
        "het_locked_d4c_uses_lag1_w_in_scale_only": None,
    }
    if S_d4c_cal is not None and S_d4c_te is not None:
        res_d4c = score_option2a_predictions_both_scales(
            r_m_cal,
            r_z_cal_pos,
            S_d4c_cal,
            pos_cal_mask,
            w_tr,
            pred_m_te,
            pred_z_te,
            S_d4c_te,
            m_te,
            w_te,
            fixed_m_df=fixed_m_df,
            np=np,
            sp_stats=sp_stats,
        )
        out["het_locked_d4c_uses_lag1_w_in_scale_only"] = {
            "joint_log10": res_d4c["het_joint_log10"],
            "m_log10": res_d4c["het_m_log10"],
            "w_log10": res_d4c["het_w_log10"],
            "pit_m": res_d4c["pit_m_het"],
            "pit_w": res_d4c["pit_w_het"],
            "pred_w_mean": res_d4c["pred_w_mean_het"],
            "p0_hat": res_d4c["p0_hat"],
        }
    return out


def audit_candidate_is_tw_leakage(X_input, pred_pair, is_tw, cs_folds, *, seed=20261219):
    """Runs mandatory Suite 10C out-of-fold `is_TW` ROC-AUC & BSS audit (`LogReg` + `HGB`) on both candidate inputs and `(pred_m, pred_z)` outputs. Pure function."""
    sk = _require_nonlinear_stack()
    np = sk["np"]
    y_tw = np.asarray(is_tw, dtype=np.int64).ravel()
    n = y_tw.size
    out = {}
    for target_name, mat in (("preprocessed_inputs", X_input), ("nn_predictions_m_z", pred_pair)):
        X_a = np.asarray(mat, dtype=np.float64)
        if X_a.ndim == 1:
            X_a = X_a[:, None]
        oof_lr = np.full(n, np.nan, dtype=np.float64)
        oof_hgb = np.full(n, np.nan, dtype=np.float64)
        for tr_idx, te_idx in cs_folds:
            if np.unique(y_tw[tr_idx]).size < 2:
                continue
            Xtr = X_a[tr_idx]
            Xte = X_a[te_idx]
            mu = np.mean(Xtr, axis=0)
            sd = np.std(Xtr, axis=0)
            sd = np.where(sd < 1e-12, 1.0, sd)
            Ztr = (Xtr - mu[None, :]) / sd[None, :]
            Zte = (Xte - mu[None, :]) / sd[None, :]
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                lr = sk["LogisticRegression"](C=1.0, max_iter=300, random_state=int(seed))
                lr.fit(Ztr, y_tw[tr_idx])
                oof_lr[te_idx] = lr.predict_proba(Zte)[:, 1]
                hgb = sk["HistGradientBoostingClassifier"](
                    max_depth=4,
                    max_iter=80,
                    min_samples_leaf=20,
                    random_state=int(seed),
                )
                hgb.fit(Ztr, y_tw[tr_idx])
                oof_hgb[te_idx] = hgb.predict_proba(Zte)[:, 1]
        fin_lr = np.isfinite(oof_lr)
        fin_hgb = np.isfinite(oof_hgb)
        out[target_name] = {
            "logreg": _compute_binary_roc_auc_and_bss(y_tw[fin_lr], oof_lr[fin_lr], sk=sk) if np.any(fin_lr) else None,
            "hgb": _compute_binary_roc_auc_and_bss(y_tw[fin_hgb], oof_hgb[fin_hgb], sk=sk) if np.any(fin_hgb) else None,
        }
    return out


def _robust_pre_softsign_z(raw_tr, raw_te, obs_tr, obs_te, np):
    """Computes strictly fold-internal robust Gaussian-equivalent z-score `u = (x - median) / (IQR / 1.34898)` prior to `robust_softsign` compression. Pure function."""
    n_tr = int(raw_tr.shape[0])
    n_te = int(raw_te.shape[0])
    z_tr = np.zeros(n_tr, dtype=np.float64)
    z_te = np.zeros(n_te, dtype=np.float64)
    if int(np.sum(obs_tr)) < 2:
        return z_tr, z_te
    vals = raw_tr[obs_tr]
    med = float(np.median(vals))
    q25, q75 = np.percentile(vals, [25.0, 75.0])
    iqr = float(q75 - q25)
    scale = iqr / float(IQR_TO_NORMAL_SIGMA)
    if not (math.isfinite(scale) and scale > 1e-12):
        scale = float(np.std(vals))
    if not (math.isfinite(scale) and scale > 1e-12):
        scale = 1.0
    z_tr[obs_tr] = (vals - med) / scale
    if np.any(obs_te):
        z_te[obs_te] = (raw_te[obs_te] - med) / scale
    return z_tr, z_te


def prepare_locked_fold_feature_matrices(
    feature_columns,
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
    enforce_no_prior_prices=True,
    enforce_no_price_containing=False,
    enforce_no_multi_period_changes=False,
    include_safe_missing_flags=True,
    max_miss_is_tw_abs_r=0.30,
    np=None,
    sp_stats=None,
):
    """Applies locked Stage 5 preprocessing strictly fold-internally (H1 W5_2004 z-score, H2 NL-H2 linear-skip split, H3 robust_softsign + Option M-A, H4 guard, Cell 52 missing flags with anti-jurisdiction filter) and returns both locked NN features (`X_metrics_*`) and pre-softsign Gaussian z-scores (`X_tail_z_*`) for abnormal-tail detection. Pure function."""
    if np is None or sp_stats is None:
        np, sp_stats, _, _ = _require_scientific_stack()
    cols = validate_candidate_feature_list(
        feature_columns,
        pooled_cross_market=pooled_cross_market,
        enforce_no_prior_prices=enforce_no_prior_prices,
        enforce_no_price_containing=enforce_no_price_containing,
        enforce_no_multi_period_changes=enforce_no_multi_period_changes,
    )
    n_tr = len(tr_rows)
    n_te = len(te_rows)
    all_rows = list(tr_rows) + list(te_rows)
    tr_idxs = np.arange(0, n_tr, dtype=np.int64)
    te_idxs = np.arange(n_tr, n_tr + n_te, dtype=np.int64)
    is_tw_all = np.array(
        [1.0 if str(r.get("jurisdiction_exchange") or "") == "TW" else 0.0 for r in all_rows],
        dtype=np.float64,
    )
    is_tw_tr = is_tw_all[:n_tr]
    macro_set = set(MACRO_PANEL_COLUMNS) - NON_FEATURE_ALIGNED_COLS
    cutoff_int = _month_to_int(cutoff_month)
    ex_set = set(exclude_month_ints) if exclude_month_ints is not None else None

    metric_cols_tr = []
    metric_cols_te = []
    tail_z_cols_tr = []
    tail_z_cols_te = []
    obs_cols_tr = []
    obs_cols_te = []
    metric_names = []
    flag_cols_tr = []
    flag_cols_te = []
    flag_names = []
    skipped_leaky_flags = []
    ne_skip_tr = None
    ne_skip_te = None

    def _safe_miss_flag_allowed(obs_tr_bool):
        if not include_safe_missing_flags:
            return False
        miss_rate_tr = float(1.0 - np.mean(obs_tr_bool))
        if miss_rate_tr <= 0.0 or miss_rate_tr >= 1.0:
            return False
        if not pooled_cross_market or float(np.std(is_tw_tr)) < 1e-12:
            return True
        miss_f = (~obs_tr_bool).astype(np.float64)
        sd_m = float(np.std(miss_f))
        if sd_m < 1e-12:
            return False
        r_tw = float(np.corrcoef(miss_f, is_tw_tr)[0, 1])
        return abs(r_tw) < float(max_miss_is_tw_abs_r)

    for col in cols:
        raw_tr = np.array(
            [v if (v := _parse_float_opt(r.get(col))) is not None else math.nan for r in tr_rows],
            dtype=np.float64,
        )
        raw_te = np.array(
            [v if (v := _parse_float_opt(r.get(col))) is not None else math.nan for r in te_rows],
            dtype=np.float64,
        )
        if col == "earnings_yield":
            ey_all = np.concatenate([raw_tr, raw_te])
            h2 = _build_h2_with_extended_h3(
                "piecewise_centered",
                "robust_softsign",
                tr_idxs,
                te_idxs,
                ey_all,
                is_tw_all,
                all_rows,
                np,
                sp_stats,
            )
            if h2.get("status") == "insufficient_negative_ey":
                h2 = _build_h2_with_extended_h3(
                    "symmetric_censored",
                    "robust_softsign",
                    tr_idxs,
                    te_idxs,
                    ey_all,
                    is_tw_all,
                    all_rows,
                    np,
                    sp_stats,
                )
            if h2.get("status") != "ok":
                raise RuntimeError(f"NL-H2 encoding failed for earnings_yield: {h2.get('status')}")
            ep_tr = h2["X_tr"][:, 0].astype(np.float64)
            ep_te = h2["X_te"][:, 0].astype(np.float64)
            obs_ep_tr = np.isfinite(raw_tr) & (raw_tr > 0.0)
            obs_ep_te = np.isfinite(raw_te) & (raw_te > 0.0)
            if int(np.sum(obs_ep_tr)) >= 2:
                mu = float(np.mean(ep_tr[obs_ep_tr]))
                sd = float(np.std(ep_tr[obs_ep_tr]))
                sd = sd if sd > 1e-12 else 1.0
                ep_tr_std = np.where(obs_ep_tr, (ep_tr - mu) / sd, 0.0)
                ep_te_std = np.where(obs_ep_te, (ep_te - mu) / sd, 0.0)
            else:
                ep_tr_std = np.zeros(n_tr, dtype=np.float64)
                ep_te_std = np.zeros(n_te, dtype=np.float64)
            ep_tz_tr, ep_tz_te = _robust_pre_softsign_z(raw_tr, raw_te, obs_ep_tr, obs_ep_te, np)
            metric_cols_tr.append(ep_tr_std)
            metric_cols_te.append(ep_te_std)
            tail_z_cols_tr.append(ep_tz_tr)
            tail_z_cols_te.append(ep_tz_te)
            obs_cols_tr.append(obs_ep_tr)
            obs_cols_te.append(obs_ep_te)
            metric_names.append("earnings_yield__h2_ep")
            flag_cols_tr.append(h2["X_tr"][:, 1].astype(np.float64))
            flag_cols_te.append(h2["X_te"][:, 1].astype(np.float64))
            flag_names.append("earnings_yield__h2_np")
            if h2["X_tr"].shape[1] >= 3:
                ne_skip_tr = h2["X_tr"][:, 2].astype(np.float64)
                ne_skip_te = h2["X_te"][:, 2].astype(np.float64)
            else:
                ne_skip_tr = np.zeros(n_tr, dtype=np.float64)
                ne_skip_te = np.zeros(n_te, dtype=np.float64)
            continue

        if col in LOG10_POSITIVE_SCALE_COLS:
            obs_tr = np.isfinite(raw_tr) & (raw_tr > 0.0)
            obs_te = np.isfinite(raw_te) & (raw_te > 0.0)
            tr_std = np.zeros(n_tr, dtype=np.float64)
            te_std = np.zeros(n_te, dtype=np.float64)
            if int(np.sum(obs_tr)) >= 2:
                lv_tr = np.log10(raw_tr[obs_tr])
                mu = float(np.mean(lv_tr))
                sd = float(np.std(lv_tr))
                sd = sd if sd > 1e-12 else 1.0
                tr_std[obs_tr] = (lv_tr - mu) / sd
                if np.any(obs_te):
                    te_std[obs_te] = (np.log10(raw_te[obs_te]) - mu) / sd
            tz_tr, tz_te = tr_std.copy(), te_std.copy()
        elif col in macro_set:
            if col in GLOBAL_MACRO_COLS:
                pairs = global_series_by_col.get(col, [])
                z_tr, z_te = _compute_global_w5_z_pair(
                    pairs,
                    raw_tr,
                    raw_te,
                    cutoff_int=cutoff_int,
                    exclude_min_int=exclude_min_int,
                    exclude_max_int=exclude_max_int,
                    exclude_set=ex_set,
                    np=np,
                )
                if z_tr is None or z_te is None:
                    z_tr = np.full(n_tr, np.nan, dtype=np.float64)
                    z_te = np.full(n_te, np.nan, dtype=np.float64)
            else:
                w5_by_eco = win_prep.get("fixed_by_rule", {}).get(LOCKED_WINDOW, {})
                z_tr = np.full(n_tr, np.nan, dtype=np.float64)
                z_te = np.full(n_te, np.nan, dtype=np.float64)
                for i, r in enumerate(tr_rows):
                    if math.isfinite(raw_tr[i]):
                        eco = str(r.get("home_economy_iso2") or r.get("jurisdiction_exchange") or "").strip()
                        sp = w5_by_eco.get(eco, {}).get(col)
                        if sp is not None:
                            mu_w5, sd_w5 = float(sp[0]), float(sp[1])
                            z_tr[i] = (raw_tr[i] - mu_w5) / (sd_w5 if sd_w5 > 1e-12 else 1.0)
                for i, r in enumerate(te_rows):
                    if math.isfinite(raw_te[i]):
                        eco = str(r.get("home_economy_iso2") or r.get("jurisdiction_exchange") or "").strip()
                        sp = w5_by_eco.get(eco, {}).get(col)
                        if sp is not None:
                            mu_w5, sd_w5 = float(sp[0]), float(sp[1])
                            z_te[i] = (raw_te[i] - mu_w5) / (sd_w5 if sd_w5 > 1e-12 else 1.0)
            obs_tr = np.isfinite(z_tr)
            obs_te = np.isfinite(z_te)
            tz_tr = np.where(obs_tr, z_tr, 0.0)
            tz_te = np.where(obs_te, z_te, 0.0)
            tr_std = np.zeros(n_tr, dtype=np.float64)
            te_std = np.zeros(n_te, dtype=np.float64)
            if col in OPTION_MA_LOCKED_MACRO_SMOOTH_COLS and int(np.sum(obs_tr)) >= 5:
                tr_f_rows = [tr_rows[i] for i in range(n_tr) if obs_tr[i]]
                te_f_rows = [te_rows[i] for i in range(n_te) if obs_te[i]]
                res = apply_extended_hazard3_transform(
                    "robust_softsign",
                    z_tr[obs_tr],
                    z_te[obs_te] if np.any(obs_te) else z_tr[obs_tr][:1],
                    tr_f_rows,
                    te_f_rows if te_f_rows else tr_f_rows[:1],
                    np,
                    sp_stats,
                )
                if res.get("status") == "ok":
                    tr_std[obs_tr] = np.asarray(res["X_tr"], dtype=np.float64).ravel()
                    if np.any(obs_te):
                        te_std[obs_te] = np.asarray(res["X_te"], dtype=np.float64).ravel()
            else:
                tr_std[obs_tr] = z_tr[obs_tr]
                te_std[obs_te] = z_te[obs_te]
        else:
            obs_tr = np.isfinite(raw_tr)
            obs_te = np.isfinite(raw_te)
            tz_tr, tz_te = _robust_pre_softsign_z(raw_tr, raw_te, obs_tr, obs_te, np)
            tr_std = np.zeros(n_tr, dtype=np.float64)
            te_std = np.zeros(n_te, dtype=np.float64)
            if int(np.sum(obs_tr)) >= 5:
                tr_f_rows = [tr_rows[i] for i in range(n_tr) if obs_tr[i]]
                te_f_rows = [te_rows[i] for i in range(n_te) if obs_te[i]]
                res = apply_extended_hazard3_transform(
                    "robust_softsign",
                    raw_tr[obs_tr],
                    raw_te[obs_te] if np.any(obs_te) else raw_tr[obs_tr][:1],
                    tr_f_rows,
                    te_f_rows if te_f_rows else tr_f_rows[:1],
                    np,
                    sp_stats,
                )
                if res.get("status") == "ok":
                    tr_std[obs_tr] = np.asarray(res["X_tr"], dtype=np.float64).ravel()
                    if np.any(obs_te):
                        te_std[obs_te] = np.asarray(res["X_te"], dtype=np.float64).ravel()

        metric_cols_tr.append(tr_std)
        metric_cols_te.append(te_std)
        tail_z_cols_tr.append(tz_tr)
        tail_z_cols_te.append(tz_te)
        obs_cols_tr.append(obs_tr)
        obs_cols_te.append(obs_te)
        metric_names.append(col)
        if _safe_miss_flag_allowed(obs_tr):
            flag_cols_tr.append((~obs_tr).astype(np.float64))
            flag_cols_te.append((~obs_te).astype(np.float64))
            flag_names.append(f"miss_{col}")
        elif include_safe_missing_flags and 0.0 < float(1.0 - np.mean(obs_tr)) < 1.0:
            skipped_leaky_flags.append(f"miss_{col}")

    return {
        "X_metrics_tr": np.column_stack(metric_cols_tr) if metric_cols_tr else np.zeros((n_tr, 0), dtype=np.float64),
        "X_metrics_te": np.column_stack(metric_cols_te) if metric_cols_te else np.zeros((n_te, 0), dtype=np.float64),
        "X_tail_z_tr": np.column_stack(tail_z_cols_tr) if tail_z_cols_tr else np.zeros((n_tr, 0), dtype=np.float64),
        "X_tail_z_te": np.column_stack(tail_z_cols_te) if tail_z_cols_te else np.zeros((n_te, 0), dtype=np.float64),
        "obs_mask_tr": np.column_stack(obs_cols_tr) if obs_cols_tr else np.zeros((n_tr, 0), dtype=bool),
        "obs_mask_te": np.column_stack(obs_cols_te) if obs_cols_te else np.zeros((n_te, 0), dtype=bool),
        "X_flags_tr": np.column_stack(flag_cols_tr) if flag_cols_tr else np.zeros((n_tr, 0), dtype=np.float64),
        "X_flags_te": np.column_stack(flag_cols_te) if flag_cols_te else np.zeros((n_te, 0), dtype=np.float64),
        "ne_skip_tr": ne_skip_tr,
        "ne_skip_te": ne_skip_te,
        "metric_names": tuple(metric_names),
        "flag_names": tuple(flag_names),
        "skipped_leaky_missing_flags": tuple(skipped_leaky_flags),
    }


def _build_mcap_and_d4c_scale_matrices(parsed, tr_idxs, te_idxs, tr_rows, te_rows, np, sp_stats):
    """Builds zero-`is_TW` `S_mcap` (strictly no prior price) and optional locked `S_d4c` (`lag1_w_gap` + `mcap` in scale head only). Pure function."""
    n_tr = int(len(tr_idxs))
    n_te = int(len(te_idxs))
    mc_tr_a = parsed["real_2025_usd_mcap_fx"][tr_idxs]
    mc_te_a = parsed["real_2025_usd_mcap_fx"][te_idxs]
    mc_ftr = np.isfinite(mc_tr_a) & (mc_tr_a > 0.0)
    mc_fte = np.isfinite(mc_te_a) & (mc_te_a > 0.0)
    s_mc_tr = np.zeros(n_tr, dtype=np.float64)
    s_mc_te = np.zeros(n_te, dtype=np.float64)
    if int(np.sum(mc_ftr)) >= 5:
        lm_tr = np.log10(mc_tr_a[mc_ftr])
        mu_mc = float(np.mean(lm_tr))
        sd_mc = float(np.std(lm_tr))
        sd_mc = sd_mc if sd_mc > 1e-12 else 1.0
        s_mc_tr[mc_ftr] = (lm_tr - mu_mc) / sd_mc
        if np.any(mc_fte):
            s_mc_te[mc_fte] = (np.log10(mc_te_a[mc_fte]) - mu_mc) / sd_mc
    S_mcap_tr = np.column_stack([s_mc_tr, (~mc_ftr).astype(np.float64)])
    S_mcap_te = np.column_stack([s_mc_te, (~mc_fte).astype(np.float64)])
    S_d4c_tr, S_d4c_te = _build_scale_cov_matrices(parsed, tr_idxs, te_idxs, tr_rows, te_rows, np, sp_stats)
    return S_mcap_tr, S_mcap_te, S_d4c_tr, S_d4c_te


def _build_inner_cv_splits(tr_rows, w_tr, cv_kind, *, min_train_rows=12, np=None):
    """Builds deterministic 3-fold (or 2-fold fallback) inner splits inside `tr_rows` (`cs`: disjoint entities; `tb`: horizon-purged time blocks). Pure function."""
    if np is None:
        np, _, _, _ = _require_scientific_stack()
    w_arr = np.asarray(w_tr, dtype=np.float64).ravel()
    splits = []
    if cv_kind == "cs":
        uniq_eids = sorted({str(r["entity_id"]) for r in tr_rows})
        if len(uniq_eids) >= 6:
            fmap = {eid: idx % 3 for idx, eid in enumerate(uniq_eids)}
            r_fold = np.array([fmap[str(r["entity_id"])] for r in tr_rows], dtype=np.int64)
            for k in range(3):
                te_m = r_fold == k
                tr_m = ~te_m
                if int(np.sum(tr_m)) >= min_train_rows and int(np.sum(te_m)) >= 3 and int(np.sum(w_arr[tr_m] > 0.0)) >= 5:
                    splits.append((np.flatnonzero(tr_m), np.flatnonzero(te_m)))
        return splits

    b_ints = np.array([_month_to_int(_row_month_str(r)) for r in tr_rows], dtype=np.int64)
    s_ints = np.array([_month_to_int(str(r.get("sell_month") or r.get("month") or "")) for r in tr_rows], dtype=np.int64)
    uniq_s = sorted(set(int(s) for s in s_ints))
    for nb_try in (3, 2):
        if len(uniq_s) < nb_try * 2:
            continue
        cand = []
        nu = len(uniq_s)
        for b in range(nb_try):
            lo_i = (b * nu) // nb_try
            hi_i = ((b + 1) * nu) // nb_try
            if hi_i <= lo_i:
                continue
            blk_s = set(uniq_s[lo_i:hi_i])
            te_m = np.array([int(s) in blk_s for s in s_ints], dtype=bool)
            if not np.any(te_m):
                continue
            te_bmin = int(np.min(b_ints[te_m]))
            te_smax = int(np.max(s_ints[te_m]))
            tr_m = (s_ints < te_bmin) | (b_ints > te_smax)
            if int(np.sum(tr_m)) >= min_train_rows and int(np.sum(te_m)) >= 3 and int(np.sum(w_arr[tr_m] > 0.0)) >= 5:
                cand.append((np.flatnonzero(tr_m), np.flatnonzero(te_m)))
        if len(cand) >= 2:
            return cand
    return splits


def _inner_oof_option2a_homo_score(r_m_cal, r_z_cal_pos, pos_cal_mask, w_tr, pred_m_val, pred_z_val, m_val, w_val, *, fixed_m_df, np, sp_stats):
    """Computes exact mean Option 2A homoscedastic log10 likelihood on an inner validation fold. Pure function."""
    n_c = int(r_m_cal.shape[0])
    n_v = int(m_val.shape[0])
    S_zero_c = np.zeros((n_c, 1), dtype=np.float64)
    S_zero_v = np.zeros((n_v, 1), dtype=np.float64)
    hs = score_option2a_predictions_both_scales(
        r_m_cal,
        r_z_cal_pos,
        S_zero_c,
        pos_cal_mask,
        w_tr,
        pred_m_val,
        pred_z_val,
        S_zero_v,
        m_val,
        w_val,
        fixed_m_df=fixed_m_df,
        np=np,
        sp_stats=sp_stats,
    )
    arr = hs["homo_joint_log10"]
    return float(np.mean(arr)) if arr.size else -1e9


def _fit_predict_plain_ridge_core(X_tr, m_tr, w_tr, X_te, *, ne_skip_tr=None, ne_skip_te=None, l2_lambda=10.0, ne_skip_ridge=10.0, np=None):
    """Closed-form un-gated ridge baseline on `(m, z = ln w)` plus locked NL-H2 linear-skip. Pure function."""
    if np is None:
        np, _, _, _ = _require_scientific_stack()
    X_a = np.asarray(X_tr, dtype=np.float64)
    X_e = np.asarray(X_te, dtype=np.float64)
    m_a = np.asarray(m_tr, dtype=np.float64).ravel()
    w_a = np.asarray(w_tr, dtype=np.float64).ravel()
    n, p = X_a.shape
    pos_m = np.isfinite(w_a) & (w_a > 0.0)
    z_a = np.where(pos_m, np.log(np.where(pos_m, w_a, 1.0)), 0.0)

    def _solve_one(Xm, yv):
        mu_x = np.mean(Xm, axis=0)
        mu_y = float(np.mean(yv))
        Xc = Xm - mu_x[None, :]
        yc = yv - mu_y
        if p == 0:
            return mu_y, np.zeros(0, dtype=np.float64), mu_x
        gram = Xc.T @ Xc + float(l2_lambda) * np.eye(p, dtype=np.float64)
        rhs = Xc.T @ yc
        beta = np.linalg.solve(gram, rhs)
        return mu_y, beta, mu_x

    mu_m, beta_m, mux_m = _solve_one(X_a, m_a)
    mu_z, beta_z, mux_z = _solve_one(X_a[pos_m], z_a[pos_m])
    pred_m_tr = mu_m + (X_a - mux_m[None, :]) @ beta_m
    pred_z_tr = mu_z + (X_a - mux_z[None, :]) @ beta_z
    pred_m_te = mu_m + (X_e - mux_m[None, :]) @ beta_m
    pred_z_te = mu_z + (X_e - mux_z[None, :]) @ beta_z

    beta_ne_m = 0.0
    beta_ne_z = 0.0
    if ne_skip_tr is not None:
        ne_tr = np.where(np.isfinite(ne_skip_tr), np.asarray(ne_skip_tr, dtype=np.float64).ravel(), 0.0)
        ne_te = np.where(np.isfinite(ne_skip_te), np.asarray(ne_skip_te, dtype=np.float64).ravel(), 0.0) if ne_skip_te is not None else np.zeros(X_e.shape[0], dtype=np.float64)
        dm = float(np.sum(ne_tr * ne_tr)) + float(ne_skip_ridge)
        if dm > 1e-12:
            beta_ne_m = float(np.sum(ne_tr * (m_a - pred_m_tr)) / dm)
        ne_pos = ne_tr[pos_m]
        dz = float(np.sum(ne_pos * ne_pos)) + float(ne_skip_ridge)
        if dz > 1e-12:
            beta_ne_z = float(np.sum(ne_pos * (z_a[pos_m] - pred_z_tr[pos_m])) / dz)
        pred_m_tr = pred_m_tr + beta_ne_m * ne_tr
        pred_z_tr = pred_z_tr + beta_ne_z * ne_tr
        pred_m_te = pred_m_te + beta_ne_m * ne_te
        pred_z_te = pred_z_te + beta_ne_z * ne_te

    return {
        "pred_m_tr": pred_m_tr,
        "pred_z_tr": np.clip(pred_z_tr, -20.0, 20.0),
        "pred_m_te": pred_m_te,
        "pred_z_te": np.clip(pred_z_te, -20.0, 20.0),
        "beta_m": beta_m,
        "beta_z": beta_z,
        "beta_ne_m": beta_ne_m,
        "beta_ne_z": beta_ne_z,
        "n_params": int(2 * p + 2),
    }


def fit_predict_candidate_fold_with_inner_cv(
    pre_fold,
    tr_rows,
    m_tr,
    w_tr,
    *,
    cv_kind,
    fixed_m_df,
    topology="cell46_tanh_128",
    loss_mode="option2a_mle",
    gate_input_mode="pre_softsign_z",
    tail_mode="gaussian",
    tau_p_grid=DEFAULT_ABNORMAL_TAIL_P_GRID,
    tau_frac_grid=DEFAULT_ABNORMAL_PROP_GRID,
    l2_grid=DEFAULT_L2_WEIGHT_DECAY_GRID,
    plain_ridge_l2_grid=DEFAULT_PLAIN_RIDGE_L2_GRID,
    hidden2=128,
    inner_maxiter=80,
    outer_maxiter=200,
    seed=20261219,
    np=None,
    sp_stats=None,
    sp_opt=None,
):
    """Selects hyperparameters strictly inside one outer training fold via 3-fold inner CV (scoring exact Option 2A log10 density), returns unbiased inner-OOF calibration residuals `(r_m_cal, r_z_cal_pos)`, and refits once on the full outer training fold. Pure function."""
    if np is None or sp_stats is None or sp_opt is None:
        np, sp_stats, sp_opt, _ = _require_scientific_stack()
    if gate_input_mode not in ("pre_softsign_z", "locked_post_softsign"):
        raise ValueError(f"Unknown gate_input_mode {gate_input_mode!r}; expected 'pre_softsign_z' or 'locked_post_softsign'")

    X_m_tr = pre_fold["X_metrics_tr"]
    X_m_te = pre_fold["X_metrics_te"]
    X_f_tr = pre_fold["X_flags_tr"]
    X_f_te = pre_fold["X_flags_te"]
    M_tr = pre_fold["obs_mask_tr"]
    M_te = pre_fold["obs_mask_te"]
    ne_tr = pre_fold["ne_skip_tr"]
    ne_te = pre_fold["ne_skip_te"]
    X_tail_tr = pre_fold["X_tail_z_tr"] if gate_input_mode == "pre_softsign_z" else X_m_tr
    X_tail_te = pre_fold["X_tail_z_te"] if gate_input_mode == "pre_softsign_z" else X_m_te

    m_a = np.asarray(m_tr, dtype=np.float64).ravel()
    w_a = np.asarray(w_tr, dtype=np.float64).ravel()
    pos_tr = np.isfinite(w_a) & (w_a > 0.0)
    z_a = np.where(pos_tr, np.log(np.where(pos_tr, w_a, 1.0)), 0.0)
    n_tr = int(m_a.size)

    inner_splits = _build_inner_cv_splits(tr_rows, w_a, cv_kind, min_train_rows=max(12, X_m_tr.shape[1] + 4), np=np)

    if topology == "plain_ridge":
        X_all_tr = np.concatenate([X_m_tr, X_f_tr], axis=1) if X_f_tr.shape[1] > 0 else X_m_tr
        X_all_te = np.concatenate([X_m_te, X_f_te], axis=1) if X_f_te.shape[1] > 0 else X_m_te
        best_l2 = float(plain_ridge_l2_grid[0])
        best_score = -1e18
        best_oof_m = None
        best_oof_z = None
        if inner_splits:
            for l2 in plain_ridge_l2_grid:
                oof_m = np.full(n_tr, np.nan, dtype=np.float64)
                oof_z = np.full(n_tr, np.nan, dtype=np.float64)
                sc_list = []
                for itr, iva in inner_splits:
                    r_in = _fit_predict_plain_ridge_core(
                        X_all_tr[itr],
                        m_a[itr],
                        w_a[itr],
                        X_all_tr[iva],
                        ne_skip_tr=ne_tr[itr] if ne_tr is not None else None,
                        ne_skip_te=ne_tr[iva] if ne_tr is not None else None,
                        l2_lambda=float(l2),
                        np=np,
                    )
                    oof_m[iva] = r_in["pred_m_te"]
                    oof_z[iva] = r_in["pred_z_te"]
                    pos_itr = pos_tr[itr]
                    sc_list.append(
                        _inner_oof_option2a_homo_score(
                            m_a[itr] - r_in["pred_m_tr"],
                            z_a[itr][pos_itr] - r_in["pred_z_tr"][pos_itr],
                            pos_itr,
                            w_a[itr],
                            r_in["pred_m_te"],
                            r_in["pred_z_te"],
                            m_a[iva],
                            w_a[iva],
                            fixed_m_df=fixed_m_df,
                            np=np,
                            sp_stats=sp_stats,
                        )
                    )
                mean_sc = float(np.mean(sc_list))
                if mean_sc > best_score:
                    best_score = mean_sc
                    best_l2 = float(l2)
                    best_oof_m = oof_m
                    best_oof_z = oof_z

        r_out = _fit_predict_plain_ridge_core(
            X_all_tr,
            m_a,
            w_a,
            X_all_te,
            ne_skip_tr=ne_tr,
            ne_skip_te=ne_te,
            l2_lambda=best_l2,
            np=np,
        )
        cal_mask = np.isfinite(best_oof_m) & np.isfinite(best_oof_z) if best_oof_m is not None else np.zeros(n_tr, dtype=bool)
        if int(np.sum(cal_mask & pos_tr)) >= 5:
            cal_idx = np.flatnonzero(cal_mask)
            r_m_cal = m_a[cal_idx] - best_oof_m[cal_idx]
            pos_cal = pos_tr[cal_idx]
            r_z_cal_pos = z_a[cal_idx][pos_cal] - best_oof_z[cal_idx][pos_cal]
            used_oof_cal = True
        else:
            cal_idx = np.arange(n_tr, dtype=np.int64)
            r_m_cal = m_a - r_out["pred_m_tr"]
            pos_cal = pos_tr
            r_z_cal_pos = z_a[pos_tr] - r_out["pred_z_tr"][pos_tr]
            used_oof_cal = False
        return {
            "model": {"topology": "plain_ridge", "l2_lambda": best_l2, "n_params": r_out["n_params"], "beta_m": r_out["beta_m"], "beta_z": r_out["beta_z"]},
            "pred_m_te": r_out["pred_m_te"],
            "pred_z_te": r_out["pred_z_te"],
            "cal_idx": cal_idx,
            "r_m_cal": r_m_cal,
            "r_z_cal_pos": r_z_cal_pos,
            "pos_cal_mask": pos_cal,
            "used_oof_cal": used_oof_cal,
            "best_hparams": {"l2_weight_decay": best_l2},
            "inner_cv_best_score": float(best_score) if best_score > -1e17 else None,
            "outer_gate_trigger_rate": 0.0,
            "attr": None,
            "n_inner_splits": int(len(inner_splits)),
        }

    # Abnormal-value gated neural network / gated linear inner-CV over (tau_p, tau_frac, l2_weight_decay)
    best_cfg = (float(tau_p_grid[0]), float(tau_frac_grid[0]), float(l2_grid[0]))
    best_score = -1e18
    best_oof_m = None
    best_oof_z = None
    total_cart = len(tau_p_grid) * len(tau_frac_grid) * len(l2_grid)
    use_factored = bool(topology in ("cell46_tanh_128", "collapsed_parsimony", "cell46_legacy_3layer", "cell46_literal") and total_cart > 12 and len(l2_grid) >= 2)
    inner_cv_search_mode = "factored_gate_then_l2" if use_factored else "full_cartesian_grid"

    def _eval_inner_cfg(tp_v, tf_v, l2_v):
        oof_m = np.full(n_tr, np.nan, dtype=np.float64)
        oof_z = np.full(n_tr, np.nan, dtype=np.float64)
        sc_list = []
        for fold_k, (itr, iva) in enumerate(inner_splits):
            mod_in = fit_abnormal_gated_nn(
                X_m_tr[itr],
                M_tr[itr],
                m_a[itr],
                w_a[itr],
                X_tail_tr=X_tail_tr[itr],
                X_flags_tr=X_f_tr[itr],
                ne_skip_tr=ne_tr[itr] if ne_tr is not None else None,
                tau_p=float(tp_v),
                tau_frac=float(tf_v),
                tail_mode=tail_mode,
                topology=topology,
                loss_mode=loss_mode,
                fixed_m_df=fixed_m_df,
                hidden2=hidden2,
                l2_weight_decay=float(l2_v),
                maxiter=inner_maxiter,
                seed=int(seed) + fold_k,
                np=np,
                sp_stats=sp_stats,
                sp_opt=sp_opt,
            )
            p_itr = predict_abnormal_gated_nn(
                mod_in, X_m_tr[itr], M_tr[itr], X_tail=X_tail_tr[itr], X_flags=X_f_tr[itr],
                ne_skip=ne_tr[itr] if ne_tr is not None else None, np=np, sp_stats=sp_stats,
            )
            p_iva = predict_abnormal_gated_nn(
                mod_in, X_m_tr[iva], M_tr[iva], X_tail=X_tail_tr[iva], X_flags=X_f_tr[iva],
                ne_skip=ne_tr[iva] if ne_tr is not None else None, np=np, sp_stats=sp_stats,
            )
            oof_m[iva] = p_iva["pred_m"]
            oof_z[iva] = p_iva["pred_z"]
            pos_itr = pos_tr[itr]
            sc_list.append(
                _inner_oof_option2a_homo_score(
                    m_a[itr] - p_itr["pred_m"],
                    z_a[itr][pos_itr] - p_itr["pred_z"][pos_itr],
                    pos_itr,
                    w_a[itr],
                    p_iva["pred_m"],
                    p_iva["pred_z"],
                    m_a[iva],
                    w_a[iva],
                    fixed_m_df=fixed_m_df,
                    np=np,
                    sp_stats=sp_stats,
                )
            )
        return float(np.mean(sc_list)), oof_m, oof_z

    if inner_splits:
        if use_factored:
            l2_mid = float(l2_grid[len(l2_grid) // 2])
            for tp in tau_p_grid:
                for tf in tau_frac_grid:
                    mean_sc, oof_m, oof_z = _eval_inner_cfg(tp, tf, l2_mid)
                    if mean_sc > best_score:
                        best_score = mean_sc
                        best_cfg = (float(tp), float(tf), l2_mid)
                        best_oof_m = oof_m
                        best_oof_z = oof_z
            tp_s1, tf_s1, _ = best_cfg
            for l2 in l2_grid:
                if float(l2) == l2_mid:
                    continue
                mean_sc, oof_m, oof_z = _eval_inner_cfg(tp_s1, tf_s1, l2)
                if mean_sc > best_score:
                    best_score = mean_sc
                    best_cfg = (tp_s1, tf_s1, float(l2))
                    best_oof_m = oof_m
                    best_oof_z = oof_z
        else:
            for tp in tau_p_grid:
                for tf in tau_frac_grid:
                    for l2 in l2_grid:
                        mean_sc, oof_m, oof_z = _eval_inner_cfg(tp, tf, l2)
                        if mean_sc > best_score:
                            best_score = mean_sc
                            best_cfg = (float(tp), float(tf), float(l2))
                            best_oof_m = oof_m
                            best_oof_z = oof_z

    tp_star, tf_star, l2_star = best_cfg
    mod_out = fit_abnormal_gated_nn(
        X_m_tr,
        M_tr,
        m_a,
        w_a,
        X_tail_tr=X_tail_tr,
        X_flags_tr=X_f_tr,
        ne_skip_tr=ne_tr,
        tau_p=tp_star,
        tau_frac=tf_star,
        tail_mode=tail_mode,
        topology=topology,
        loss_mode=loss_mode,
        fixed_m_df=fixed_m_df,
        hidden2=hidden2,
        l2_weight_decay=l2_star,
        maxiter=outer_maxiter,
        seed=int(seed),
        np=np,
        sp_stats=sp_stats,
        sp_opt=sp_opt,
    )
    pred_tr = predict_abnormal_gated_nn(
        mod_out, X_m_tr, M_tr, X_tail=X_tail_tr, X_flags=X_f_tr, ne_skip=ne_tr, np=np, sp_stats=sp_stats
    )
    pred_te = predict_abnormal_gated_nn(
        mod_out, X_m_te, M_te, X_tail=X_tail_te, X_flags=X_f_te, ne_skip=ne_te, np=np, sp_stats=sp_stats
    )
    attr = compute_input_gradient_attribution(
        mod_out,
        X_m_te,
        M_te,
        feature_names=pre_fold["metric_names"],
        X_tail=X_tail_te,
        X_flags=X_f_te,
        np=np,
        sp_stats=sp_stats,
    )
    cal_mask = np.isfinite(best_oof_m) & np.isfinite(best_oof_z) if best_oof_m is not None else np.zeros(n_tr, dtype=bool)
    if int(np.sum(cal_mask & pos_tr)) >= 5:
        cal_idx = np.flatnonzero(cal_mask)
        r_m_cal = m_a[cal_idx] - best_oof_m[cal_idx]
        pos_cal = pos_tr[cal_idx]
        r_z_cal_pos = z_a[cal_idx][pos_cal] - best_oof_z[cal_idx][pos_cal]
        used_oof_cal = True
    else:
        cal_idx = np.arange(n_tr, dtype=np.int64)
        r_m_cal = m_a - pred_tr["pred_m"]
        pos_cal = pos_tr
        r_z_cal_pos = z_a[pos_tr] - pred_tr["pred_z"][pos_tr]
        used_oof_cal = False

    return {
        "model": mod_out,
        "pred_m_te": pred_te["pred_m"],
        "pred_z_te": pred_te["pred_z"],
        "cal_idx": cal_idx,
        "r_m_cal": r_m_cal,
        "r_z_cal_pos": r_z_cal_pos,
        "pos_cal_mask": pos_cal,
        "used_oof_cal": used_oof_cal,
        "best_hparams": {"tau_p": tp_star, "tau_frac": tf_star, "l2_weight_decay": l2_star, "inner_cv_search_mode": inner_cv_search_mode},
        "inner_cv_best_score": float(best_score) if best_score > -1e17 else None,
        "outer_gate_trigger_rate": float(pred_te["gate"]["trigger_rate"]),
        "attr": attr,
        "n_inner_splits": int(len(inner_splits)),
    }


def evaluate_candidate_dual_cv_on_view(
    rows,
    entity_master_rows,
    feasible_pool_overrides,
    macro_series_by_eco,
    global_series_by_col,
    feature_columns,
    *,
    tier="tier2",
    horizon_months=1,
    cutoff_month="2018-12",
    market_subset="ALL",
    topologies=("plain_ridge", "gated_linear", "cell46_tanh_128"),
    loss_mode="option2a_mle",
    gate_input_mode="pre_softsign_z",
    tail_mode="gaussian",
    pooled_cross_market=None,
    enforce_no_prior_prices=True,
    enforce_no_price_containing=False,
    enforce_no_multi_period_changes=False,
    tau_p_grid=DEFAULT_ABNORMAL_TAIL_P_GRID,
    tau_frac_grid=DEFAULT_ABNORMAL_PROP_GRID,
    l2_grid=DEFAULT_L2_WEIGHT_DECAY_GRID,
    plain_ridge_l2_grid=DEFAULT_PLAIN_RIDGE_L2_GRID,
    hidden2=128,
    inner_maxiter=80,
    outer_maxiter=200,
    run_suite10c_audit=True,
    seed=20261219,
):
    """Evaluates candidate topologies for ONE horizon strictly on BOTH frozen stratified `CS` and 5-fold horizon-purged `TB` across `market_subset` (`ALL`, `US`, or `TW`), computing Option 2A IPW Score (overall + apples-to-apples TW/US subgroups) across `homo_no_lag` / `het_mcap_only_no_lag` / `het_locked_d4c`, `min(CS, TB)` deciding sanity check, paired `Delta` vs. null and `plain_ridge`, `PIT-cdf 50%/90%/95%` calibration, `Suite 10C` OOF `is_TW` `ROC-AUC/BSS`, and W6 Cell 57 input-gradient attributions. Pure function."""
    np, sp_stats, sp_opt, _ = _require_scientific_stack()
    if (str(tier) == "tier1" and int(horizon_months) != 0) or (str(tier) == "tier2" and int(horizon_months) != 1) or str(tier) not in ("tier1", "tier2"):
        raise ValueError(
            f"Refused: active project-wide scope (W6 Cell 37, Entry 305) restricts Cell 46 to h = 0 (tier1) and h = 1 (tier2); got tier={tier!r}, horizon_months={horizon_months} (h in {{12, 36, 60}} retired project-wide)"
        )
    mkt = str(market_subset or "ALL").strip().upper()
    if mkt not in ("ALL", "US", "TW"):
        raise ValueError(f"Unknown market_subset {market_subset!r}; expected 'ALL', 'US', or 'TW'")
    pooled_eff = (mkt == "ALL") if pooled_cross_market is None else bool(pooled_cross_market)
    if mkt != "ALL":
        rows = [r for r in rows if str(r.get("jurisdiction_exchange") or "").strip().upper() == mkt]
    cols = validate_candidate_feature_list(
        feature_columns,
        pooled_cross_market=pooled_eff,
        enforce_no_prior_prices=enforce_no_prior_prices,
        enforce_no_price_containing=enforce_no_price_containing,
        enforce_no_multi_period_changes=enforce_no_multi_period_changes,
    )
    audit_notes = detect_feature_governance_and_collinearity_notes(cols, pooled_cross_market=pooled_eff)
    macro_set = set(MACRO_PANEL_COLUMNS) - NON_FEATURE_ALIGNED_COLS
    within_macro_cols = tuple(c for c in cols if c in macro_set and c not in GLOBAL_MACRO_COLS)
    has_macro_inputs = any(c in macro_set for c in cols)

    ctx = _precompute_view_cv_context(
        rows,
        entity_master_rows,
        feasible_pool_overrides,
        macro_series_by_eco,
        tier=tier,
        horizon_months=int(horizon_months),
        macro_cols=(),
        raw_cols=cols,
        np=np,
    )
    if ctx.get("status") != "ok":
        return {"status": ctx.get("status", "insufficient_rows"), "market_subset": mkt, "n_rows": len(rows)}

    co_is_tw_map = {}
    for r in rows:
        cid = str(r["entity_id"])
        if cid not in co_is_tw_map:
            co_is_tw_map[cid] = 1.0 if str(r.get("jurisdiction_exchange") or "").strip().upper() == "TW" else 0.0

    dp = ctx["dp"]
    m_arr = ctx["m_arr"]
    w_arr = ctx["w_arr"]
    is_tw_arr = ctx["is_tw_arr"]
    m_key = "month" if tier == "tier1" else "buy_month"
    s_key = "month" if tier == "tier1" else "sell_month"
    buy_ints = np.array([_month_to_int(str(r[m_key])) for r in rows], dtype=np.int64)
    sell_ints = np.array([_month_to_int(str(r[s_key])) for r in rows], dtype=np.int64)
    parsed = ctx["parsed_cols"]
    win_prep_full = _prepare_fixed_and_causal_window_stats(macro_series_by_eco, within_macro_cols, cutoff_month=cutoff_month)

    # Precompute strictly fold-internal locked preprocessing & scale matrices once per (split, outer fold)
    prep_by_split = {}
    for sp_name in ("cs", "tb"):
        sp_prep = ctx["splits"][sp_name]
        if sp_prep.get("status") != "ok":
            prep_by_split[sp_name] = None
            continue
        fold_preps = []
        for f_prep in sp_prep["folds"]:
            tr_i = f_prep["tr_idxs"]
            te_i = f_prep["te_idxs"]
            tr_r = [rows[int(k)] for k in tr_i]
            te_r = [rows[int(k)] for k in te_i]
            if sp_name == "tb":
                if tier == "tier1":
                    ex_months = {int(sell_ints[int(k)]) for k in te_i}
                    ex_lo, ex_hi = None, None
                else:
                    ex_months = None
                    ex_lo = int(np.min(buy_ints[te_i]))
                    ex_hi = int(np.max(sell_ints[te_i]))
                wp = _prepare_fixed_and_causal_window_stats(
                    macro_series_by_eco,
                    within_macro_cols,
                    cutoff_month=cutoff_month,
                    exclude_min_int=ex_lo,
                    exclude_max_int=ex_hi,
                    exclude_month_ints=ex_months,
                )
            else:
                ex_months, ex_lo, ex_hi = None, None, None
                wp = win_prep_full
            pre_f = prepare_locked_fold_feature_matrices(
                cols,
                tr_r,
                te_r,
                win_prep=wp,
                global_series_by_col=global_series_by_col,
                cutoff_month=cutoff_month,
                exclude_min_int=ex_lo,
                exclude_max_int=ex_hi,
                exclude_month_ints=ex_months,
                pooled_cross_market=pooled_eff,
                enforce_no_prior_prices=enforce_no_prior_prices,
                enforce_no_price_containing=enforce_no_price_containing,
                enforce_no_multi_period_changes=enforce_no_multi_period_changes,
                np=np,
                sp_stats=sp_stats,
            )
            S_mcap_tr, S_mcap_te, S_d4c_tr, S_d4c_te = _build_mcap_and_d4c_scale_matrices(
                parsed, tr_i, te_i, tr_r, te_r, np, sp_stats
            )
            fold_preps.append({
                "f_prep": f_prep,
                "tr_rows": tr_r,
                "pre": pre_f,
                "S_mcap_tr": S_mcap_tr,
                "S_mcap_te": S_mcap_te,
                "S_d4c_tr": S_d4c_tr,
                "S_d4c_te": S_d4c_te,
            })
        prep_by_split[sp_name] = fold_preps

    scale_heads = ("homo_no_lag", "het_mcap_only_no_lag", "het_locked_d4c_uses_lag1_w_in_scale_only")
    eval_topos = tuple(dict.fromkeys(("plain_ridge",) + tuple(topologies)))
    results_by_topo = {}

    for topo in eval_topos:
        topo_splits = {}
        for sp_name in ("cs", "tb"):
            sp_prep = ctx["splits"][sp_name]
            fold_preps = prep_by_split.get(sp_name)
            if sp_prep.get("status") != "ok" or not fold_preps:
                topo_splits[sp_name] = {"status": sp_prep.get("status", "unavailable")}
                continue
            n_cos = sp_prep["n_companies"]
            cos_sorted = sorted(sp_prep["base_company_means"])
            cnt = sp_prep["sp_co_counts"]
            wn = sp_prep["sp_w_norm"]

            head_acc = {}
            for sh in scale_heads:
                head_acc[sh] = {
                    "ok": True,
                    "j_sum": np.zeros(n_cos),
                    "m_sum": np.zeros(n_cos),
                    "w_sum": np.zeros(n_cos),
                    "f_scores": [],
                    "pit_m": [],
                    "pit_w": [],
                    "tw_all": [],
                    "tw_pos": [],
                    "w_se_sum": np.zeros(n_cos),
                }
            m_ae_sum = np.zeros(n_cos)
            m_se_sum = np.zeros(n_cos)
            w_ae_sum = np.zeros(n_cos)
            fold_hparams = []
            fold_trigger_rates = []
            fold_attrs = []
            oof_m_full = np.full(len(rows), np.nan, dtype=np.float64)
            oof_z_full = np.full(len(rows), np.nan, dtype=np.float64)
            oof_x_metrics = np.full((len(rows), len(cols)), np.nan, dtype=np.float64)

            for f_i, fp in enumerate(fold_preps):
                f_prep = fp["f_prep"]
                tr_i = f_prep["tr_idxs"]
                te_i = f_prep["te_idxs"]
                fit_res = fit_predict_candidate_fold_with_inner_cv(
                    fp["pre"],
                    fp["tr_rows"],
                    m_arr[tr_i],
                    w_arr[tr_i],
                    cv_kind=sp_name,
                    fixed_m_df=f_prep["fold_df"],
                    topology=topo,
                    loss_mode=loss_mode,
                    gate_input_mode=gate_input_mode,
                    tail_mode=tail_mode,
                    tau_p_grid=tau_p_grid,
                    tau_frac_grid=tau_frac_grid,
                    l2_grid=l2_grid,
                    plain_ridge_l2_grid=plain_ridge_l2_grid,
                    hidden2=hidden2,
                    inner_maxiter=inner_maxiter,
                    outer_maxiter=outer_maxiter,
                    seed=int(seed) + f_i * 17,
                    np=np,
                    sp_stats=sp_stats,
                    sp_opt=sp_opt,
                )
                cal_idx = fit_res["cal_idx"]
                scored = score_candidate_fold_all_scale_heads(
                    fit_res["r_m_cal"],
                    fit_res["r_z_cal_pos"],
                    fit_res["pos_cal_mask"],
                    w_arr[tr_i],
                    fit_res["pred_m_te"],
                    fit_res["pred_z_te"],
                    m_arr[te_i],
                    w_arr[te_i],
                    S_mcap_cal=fp["S_mcap_tr"][cal_idx],
                    S_mcap_te=fp["S_mcap_te"],
                    S_d4c_cal=fp["S_d4c_tr"][cal_idx] if fp["S_d4c_tr"] is not None else None,
                    S_d4c_te=fp["S_d4c_te"],
                    fixed_m_df=f_prep["fold_df"],
                    np=np,
                    sp_stats=sp_stats,
                )
                s_idx = f_prep["sp_te_co_idx"]
                fc, fw, f_idx_te = f_prep["f_co_counts"], f_prep["f_w_norm"], f_prep["f_te_co_idx"]
                pos_te_m = scored["pos_te_mask"]
                dm = 100.0 * (m_arr[te_i] - fit_res["pred_m_te"])
                dw = 100.0 * np.abs(w_arr[te_i] - scored["pred_w_med"])
                m_ae_sum += np.bincount(s_idx, weights=np.abs(dm), minlength=n_cos)
                m_se_sum += np.bincount(s_idx, weights=dm * dm, minlength=n_cos)
                w_ae_sum += np.bincount(s_idx, weights=dw, minlength=n_cos)

                for sh in scale_heads:
                    sh_res = scored.get(sh)
                    if sh_res is None:
                        head_acc[sh]["ok"] = False
                        continue
                    ha = head_acc[sh]
                    ha["j_sum"] += np.bincount(s_idx, weights=sh_res["joint_log10"], minlength=n_cos)
                    ha["m_sum"] += np.bincount(s_idx, weights=sh_res["m_log10"], minlength=n_cos)
                    ha["w_sum"] += np.bincount(s_idx, weights=sh_res["w_log10"], minlength=n_cos)
                    ha["w_se_sum"] += np.bincount(s_idx, weights=(100.0 * (w_arr[te_i] - sh_res["pred_w_mean"])) ** 2, minlength=n_cos)
                    ha["f_scores"].append(
                        float(np.sum(fw * (np.bincount(f_idx_te, weights=sh_res["joint_log10"], minlength=len(fc)) / fc)))
                    )
                    ha["pit_m"].append(sh_res["pit_m"])
                    ha["tw_all"].append(is_tw_arr[te_i])
                    if np.any(pos_te_m):
                        ha["pit_w"].append(sh_res["pit_w"])
                        ha["tw_pos"].append(is_tw_arr[te_i][pos_te_m])

                fold_hparams.append({
                    "fold_id": f_prep["fold_id"],
                    "hparams": fit_res["best_hparams"],
                    "used_oof_cal": fit_res["used_oof_cal"],
                    "gate_trigger_rate": fit_res["outer_gate_trigger_rate"],
                    "n_params": fit_res["model"]["n_params"],
                })
                fold_trigger_rates.append(fit_res["outer_gate_trigger_rate"])
                if fit_res["attr"] is not None:
                    fold_attrs.append(fit_res["attr"]["feature_summary"])
                oof_m_full[te_i] = fit_res["pred_m_te"]
                oof_z_full[te_i] = fit_res["pred_z_te"]
                if sp_name == "cs" and run_suite10c_audit:
                    xm_te = fp["pre"]["X_metrics_te"]
                    if xm_te.shape[1] == oof_x_metrics.shape[1]:
                        oof_x_metrics[te_i] = xm_te

            scale_summaries = {}
            co_is_tw_vec = np.array([co_is_tw_map.get(cid, 0.0) for cid in cos_sorted], dtype=np.float64)
            tw_w = wn * co_is_tw_vec
            us_w = wn * (1.0 - co_is_tw_vec)
            tw_w_sum = float(np.sum(tw_w))
            us_w_sum = float(np.sum(us_w))
            base_co_arr = np.array([float(sp_prep["base_company_means"][cid]) for cid in cos_sorted], dtype=np.float64)

            for sh in scale_heads:
                ha = head_acc[sh]
                if not ha["ok"]:
                    scale_summaries[sh] = None
                    continue
                co_j = ha["j_sum"] / cnt
                co_m = ha["m_sum"] / cnt
                co_w = ha["w_sum"] / cnt
                co_map = {cid: float(co_j[idx_c]) for idx_c, cid in enumerate(cos_sorted)}
                ipw_score = float(np.sum(wn * co_j))
                vs_null = compute_paired_comparison_with_confidence(
                    co_map,
                    sp_prep["base_company_means"],
                    ha["f_scores"],
                    sp_prep["base_fold_ipw"],
                    dp,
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
                    "ipw_m_score": float(np.sum(wn * co_m)),
                    "ipw_w_score": float(np.sum(wn * co_w)),
                    "null_base_ipw_score": float(sp_prep["base_ipw_score"]),
                    "vs_null_baseline": vs_null,
                    "subgroup_ipw_scores": sub_scores,
                    "subgroup_null_base_ipw_scores": sub_base,
                    "subgroup_delta_vs_null": sub_delta_vs_null,
                    "calibration_pit": cal_d,
                    "w_rmse_pp": math.sqrt(max(0.0, float(np.sum(wn * (ha["w_se_sum"] / cnt))))),
                    "entity_universe_sha256": hashlib.sha256(",".join(cos_sorted).encode("utf-8")).hexdigest(),
                    "company_score_vec": [float(x) for x in co_j],
                    "draw_prob_vec": [float(dp[cid]) for cid in cos_sorted],
                    "fold_ipw_scores": [float(x) for x in ha["f_scores"]],
                    "_paired_company_means": co_map,
                    "_paired_fold_scores": list(ha["f_scores"]),
                }

            # Aggregate W6 Cell 57 input-gradient attributions across folds
            attr_agg = None
            if fold_attrs:
                by_feat = {}
                for f_sum in fold_attrs:
                    for item in f_sum:
                        by_feat.setdefault(item["feature"], []).append(item)
                attr_agg = []
                for fname, items in by_feat.items():
                    attr_agg.append({
                        "feature": fname,
                        "mean_learned_multiplier": float(np.mean([it["learned_abnormal_multiplier"] for it in items])),
                        "mean_abs_grad_m": float(np.mean([it["mean_abs_grad_m"] for it in items])),
                        "mean_signed_grad_m": float(np.mean([it["mean_signed_grad_m"] for it in items])),
                        "mean_abs_grad_ln_w": float(np.mean([it["mean_abs_grad_ln_w"] for it in items])),
                        "mean_signed_grad_ln_w": float(np.mean([it["mean_signed_grad_ln_w"] for it in items])),
                    })
                attr_agg.sort(key=lambda d: -(d["mean_abs_grad_m"] + d["mean_abs_grad_ln_w"]))

            suite10c = None
            if sp_name == "cs" and run_suite10c_audit and np.all(np.isfinite(oof_m_full)) and np.all(np.isfinite(oof_z_full)):
                cs_pairs = [(f["tr_idxs"], f["te_idxs"]) for f in sp_prep["folds"]]
                if np.all(np.isfinite(oof_x_metrics)) and int(np.unique(is_tw_arr).size) >= 2:
                    suite10c = audit_candidate_is_tw_leakage(
                        oof_x_metrics,
                        np.column_stack([oof_m_full, oof_z_full]),
                        is_tw_arr.astype(np.int64),
                        cs_pairs,
                        seed=int(seed),
                    )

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

            topo_splits[sp_name] = {
                "status": "ok",
                "n_folds": len(fold_preps),
                "n_companies": int(n_cos),
                "m_mae_pp": float(np.sum(wn * (m_ae_sum / cnt))),
                "m_rmse_pp": math.sqrt(max(0.0, float(np.sum(wn * (m_se_sum / cnt))))),
                "w_mae_pp": float(np.sum(wn * (w_ae_sum / cnt))),
                "mean_gate_trigger_rate": float(np.mean(fold_trigger_rates)) if fold_trigger_rates else 0.0,
                "fold_hparams": fold_hparams,
                "scale_heads": scale_summaries,
                "het_minus_homo": het_vs_homo,
                "input_gradient_attribution": attr_agg,
                "suite10c_is_tw_audit": suite10c,
            }
        results_by_topo[topo] = topo_splits

    # Compute G1-19 50%-SE tie-band winner per (split, scale_head) using student-locked lexicographic (model_complexity -> feature_count), excluding data collection cost
    g1_19_winners = {}
    for sp_k in ("cs", "tb"):
        g1_19_winners[sp_k] = {}
        for sh in scale_heads:
            cand_recs = []
            for topo in eval_topos:
                sp_d = results_by_topo[topo].get(sp_k, {})
                sh_d = sp_d.get("scale_heads", {}).get(sh) if sp_d.get("status") == "ok" else None
                if sh_d is None or "_paired_company_means" not in sh_d:
                    continue
                c_info = compute_model_grading_cost_rank(topo, len(cols))
                cand_recs.append({
                    "model_id": topo,
                    "cost_rank": c_info["cost_rank"],
                    "n_families": c_info["n_families_slot"],
                    "company_means": sh_d["_paired_company_means"],
                    "fold_ipw_scores": sh_d["_paired_fold_scores"],
                })
            if len(cand_recs) >= 2:
                use_tb_floor = bool(
                    sp_k == "tb"
                    and has_macro_inputs
                    and all(len(r["fold_ipw_scores"]) >= 2 for r in cand_recs)
                )
                g1_19_winners[sp_k][sh] = select_winner_cheapest_within_50pct_bound(
                    cand_recs,
                    dp,
                    use_time_block_se_floor=use_tb_floor,
                )
            else:
                g1_19_winners[sp_k][sh] = None

    # Compute paired comparisons vs plain_ridge AND deciding min(CS, TB) sanity check
    ridge_res = results_by_topo["plain_ridge"]
    final_topos = {}
    for topo in eval_topos:
        sp_map = results_by_topo[topo]
        dec_min_cs_tb = {}
        for sh in scale_heads:
            cs_sh = sp_map.get("cs", {}).get("scale_heads", {}).get(sh) if sp_map.get("cs", {}).get("status") == "ok" else None
            tb_sh = sp_map.get("tb", {}).get("scale_heads", {}).get(sh) if sp_map.get("tb", {}).get("status") == "ok" else None
            # Attach paired Delta vs plain_ridge on each split
            if topo != "plain_ridge":
                for sp_k, sh_d in (("cs", cs_sh), ("tb", tb_sh)):
                    ref_sh = ridge_res.get(sp_k, {}).get("scale_heads", {}).get(sh) if ridge_res.get(sp_k, {}).get("status") == "ok" else None
                    if sh_d is not None and ref_sh is not None:
                        sh_d["vs_plain_ridge"] = compute_paired_comparison_with_confidence(
                            sh_d["_paired_company_means"],
                            ref_sh["_paired_company_means"],
                            sh_d["_paired_fold_scores"],
                            ref_sh["_paired_fold_scores"],
                            dp,
                        )
            if cs_sh is not None and tb_sh is not None:
                cs_g = float(cs_sh["vs_null_baseline"]["delta_ipw"])
                tb_g = float(tb_sh["vs_null_baseline"]["delta_ipw"])
                dec_entry = {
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
                if topo != "plain_ridge" and "vs_plain_ridge" in cs_sh and "vs_plain_ridge" in tb_sh:
                    cs_vr = float(cs_sh["vs_plain_ridge"]["delta_ipw"])
                    tb_vr = float(tb_sh["vs_plain_ridge"]["delta_ipw"])
                    dec_entry["cs_delta_vs_plain_ridge"] = cs_vr
                    dec_entry["tb_delta_vs_plain_ridge"] = tb_vr
                    dec_entry["min_cs_tb_delta_vs_plain_ridge"] = min(cs_vr, tb_vr)
                dec_min_cs_tb[sh] = dec_entry
            else:
                dec_min_cs_tb[sh] = None

        # Strip internal company-ID paired maps so zero private company IDs leak into serialized reports
        clean_splits = {}
        for sp_k in ("cs", "tb"):
            sp_d = dict(sp_map[sp_k])
            if sp_d.get("status") == "ok":
                clean_sh = {}
                for sh, sh_d in sp_d["scale_heads"].items():
                    if sh_d is None:
                        clean_sh[sh] = None
                    else:
                        clean_sh[sh] = {k: v for k, v in sh_d.items() if not k.startswith("_")}
                sp_d["scale_heads"] = clean_sh
            clean_splits[sp_k] = sp_d

        final_topos[topo] = {
            "splits": clean_splits,
            "deciding_min_cs_tb": dec_min_cs_tb,
        }

    return {
        "status": "ok",
        "model_id": MODEL_ID,
        "market_subset": mkt,
        "pooled_cross_market": bool(pooled_eff),
        "tier": str(tier),
        "horizon_months": int(horizon_months),
        "cutoff_month": str(cutoff_month),
        "n_rows": int(len(rows)),
        "n_companies": int(ctx["n_companies"]),
        "validated_features": list(cols),
        "audit_notes": audit_notes,
        "has_macro_inputs": bool(has_macro_inputs),
        "primary_scale_head": PRIMARY_SCALE_HEAD,
        "model_grading_cost_rule": MODEL_GRADING_COST_RULE,
        "collection_cost_excluded_from_model_grading": True,
        "loss_mode": str(loss_mode),
        "gate_input_mode": str(gate_input_mode),
        "tail_mode": str(tail_mode),
        "inner_cv_grid": {
            "tau_p_grid": list(tau_p_grid),
            "tau_frac_grid": list(tau_frac_grid),
            "l2_grid": list(l2_grid),
            "plain_ridge_l2_grid": list(plain_ridge_l2_grid),
        },
        "g1_19_winner_by_split_and_scale": g1_19_winners,
        "topologies": final_topos,
    }


def evaluate_candidate_across_horizons(
    repo_root,
    feature_columns,
    *,
    views=DEFAULT_VIEWS,
    score_quadrants_arg="authorized",
    market_subset="ALL",
    topologies=("plain_ridge", "gated_linear", "cell46_tanh_128"),
    loss_mode="option2a_mle",
    gate_input_mode="pre_softsign_z",
    tail_mode="gaussian",
    pooled_cross_market=None,
    enforce_no_prior_prices=True,
    enforce_no_price_containing=False,
    enforce_no_multi_period_changes=False,
    tau_p_grid=DEFAULT_ABNORMAL_TAIL_P_GRID,
    tau_frac_grid=DEFAULT_ABNORMAL_PROP_GRID,
    l2_grid=DEFAULT_L2_WEIGHT_DECAY_GRID,
    plain_ridge_l2_grid=DEFAULT_PLAIN_RIDGE_L2_GRID,
    hidden2=128,
    inner_maxiter=80,
    outer_maxiter=200,
    run_suite10c_audit=True,
    output_json=None,
    seed=20261219,
):
    """Runs ONE separately fitted candidate model per requested authorized horizon (`tier1` [h=0] and/or `h1` [h=1] only) across ledger-authorized pre-cutoff quadrants (all cutoffs architected; post-cutoff `Q3_*` requires frozen `Q1_*` transfer evaluation rather than CV retraining; zero locked-test or sealed-window reads). Pure I/O wrapper."""
    root = find_repo_root(repo_root)
    paths = build_project_paths(root)
    for vk in views:
        if vk not in ALLOWED_VIEWS:
            raise ValueError(
                f"Refused: active project-wide scope (W6 Cell 37, Entry 305) covers strictly {sorted(ALLOWED_VIEWS)} (h=0 and h=1); got {vk!r} (h in {{12, 36, 60}} retired project-wide)"
            )
    mkt = str(market_subset or "ALL").strip().upper()
    pooled_eff = (mkt == "ALL") if pooled_cross_market is None else bool(pooled_cross_market)
    cols = validate_candidate_feature_list(
        feature_columns,
        pooled_cross_market=pooled_eff,
        enforce_no_prior_prices=enforce_no_prior_prices,
        enforce_no_price_containing=enforce_no_price_containing,
        enforce_no_multi_period_changes=enforce_no_multi_period_changes,
    )
    audit_notes = detect_feature_governance_and_collinearity_notes(cols, pooled_cross_market=pooled_eff)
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

    view_meta = {
        "tier1": ("tier1", 0),
        "h1": ("tier2", 1),
    }
    quadrant_results = {}
    for q_key in selected_q:
        cutoff = QUADRANT_CUTOFF_MONTH[q_key]
        macro_series = load_precutoff_macro_series_by_economy(macro_path, cutoff_month=cutoff, columns=within_macro_cols) if within_macro_cols else {}
        global_series = _load_global_month_series(macro_path, global_macro_cols, cutoff_month=cutoff) if global_macro_cols else {}
        views_q = loaded["stored_views"].get(q_key, {})
        h_res = {}
        for vk in views:
            tier, hm = view_meta[vk]
            vrows = views_q.get(vk, [])
            h_res[vk] = evaluate_candidate_dual_cv_on_view(
                vrows,
                em_rows,
                fov,
                macro_series,
                global_series,
                cols,
                tier=tier,
                horizon_months=hm,
                cutoff_month=cutoff,
                market_subset=mkt,
                topologies=topologies,
                loss_mode=loss_mode,
                gate_input_mode=gate_input_mode,
                tail_mode=tail_mode,
                pooled_cross_market=pooled_eff,
                enforce_no_prior_prices=enforce_no_prior_prices,
                enforce_no_price_containing=enforce_no_price_containing,
                enforce_no_multi_period_changes=enforce_no_multi_period_changes,
                tau_p_grid=tau_p_grid,
                tau_frac_grid=tau_frac_grid,
                l2_grid=l2_grid,
                plain_ridge_l2_grid=plain_ridge_l2_grid,
                hidden2=hidden2,
                inner_maxiter=inner_maxiter,
                outer_maxiter=outer_maxiter,
                run_suite10c_audit=run_suite10c_audit,
                seed=seed,
            )
        quadrant_results[q_key] = h_res

    report = {
        "schema_version": "cell46_abnormal_gated_nn_dual_cv_v2",
        "model_id": MODEL_ID,
        "market_subset": mkt,
        "pooled_cross_market": bool(pooled_eff),
        "generated_at_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "supported_quadrants_architected": list(SUPPORTED_QUADRANTS),
        "authorized_open_quadrants": ledger["authorized_open"],
        "closed_open_quadrants": ledger["closed_open"],
        "sealed_locked_test_quadrants": ledger["sealed_locked_test"],
        "selected_quadrants": selected_q,
        "selected_views": list(views),
        "excluded_horizons_by_student_order": ["h12", "h36", "h60"],
        "validated_features": list(cols),
        "audit_notes": audit_notes,
        "locked_test_rows_read": 0,
        "post_2018_value_rows_read": 0 if selected_q == ["Q1_18"] else None,
        "quadrants": quadrant_results,
        "horizons": quadrant_results[selected_q[0]] if len(selected_q) == 1 else None,
    }
    assert_no_private_identifiers(report)
    serialized = json.dumps(report, indent=2, sort_keys=True)
    if HOME_LEAK_RE.search(serialized):
        raise RuntimeError("Privacy violation: detected personal /home/ path in dual-CV report")
    if output_json is not None:
        out_p = Path(output_json)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(serialized + "\n", encoding="utf-8")
    return report


def resolve_comparable_variant_specs(
    *,
    joint_features=DEFAULT_JOINT_TW_US_FEATURES,
    us_adapted_features=DEFAULT_US_ADAPTED_FEATURES,
    views=DEFAULT_VIEWS,
    ablation_views=("h1",),
    include_c1_ablation=True,
    include_normality_ablation=True,
    include_loss_ablation=True,
):
    """Turns `COMPARABLE_VARIANT_SPECS` into the list of `(variant_name, feature columns, market_subset, views, loss_mode, gate_input_mode, tail_mode)` for the given feature lists, views and switches, in the order of the table. A variant whose switch is off is left out; a variant "without C1" is left out when removing `NEGATIVE_CONTROL_C1_COL` leaves no column or removes none. Pure function."""
    j_cols = tuple(joint_features)
    u_cols = tuple(us_adapted_features)
    feature_sets = {
        "joint": j_cols,
        "us_adapted": u_cols,
        "joint_without_c1": tuple(c for c in j_cols if c != NEGATIVE_CONTROL_C1_COL),
        "us_adapted_without_c1": tuple(c for c in u_cols if c != NEGATIVE_CONTROL_C1_COL),
    }
    full_set_of = {"joint_without_c1": "joint", "us_adapted_without_c1": "us_adapted"}
    switches = {"include_c1_ablation": bool(include_c1_ablation), "include_normality_ablation": bool(include_normality_ablation), "include_loss_ablation": bool(include_loss_ablation)}
    view_sets = {"views": views, "ablation_views": ablation_views}
    out = []
    for v_name, f_key, v_mkt, v_views_key, v_loss, v_gate_in, v_tail, v_switch in COMPARABLE_VARIANT_SPECS:
        if v_switch is not None and not switches[v_switch]:
            continue
        v_cols = feature_sets[f_key]
        if f_key in full_set_of and not (v_cols and len(v_cols) < len(feature_sets[full_set_of[f_key]])):
            continue
        out.append((v_name, v_cols, v_mkt, view_sets[v_views_key], v_loss, v_gate_in, v_tail))
    return out


def _cell46_variant_worker(task):
    """Worker evaluating one Cell 46 variant with single-threaded BLAS pinned cleanly."""
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"
    v_name = task["v_name"]
    res = evaluate_candidate_across_horizons(
        task["repo_root"],
        task["v_cols"],
        views=task["v_views"],
        market_subset=task["v_mkt"],
        topologies=task["topologies"],
        loss_mode=task["v_loss"],
        gate_input_mode=task["v_gate_in"],
        tail_mode=task["v_tail"],
        tau_p_grid=task["tau_p_grid"],
        tau_frac_grid=task["tau_frac_grid"],
        l2_grid=task["l2_grid"],
        plain_ridge_l2_grid=task["plain_ridge_l2_grid"],
        hidden2=task["hidden2"],
        inner_maxiter=task["inner_maxiter"],
        outer_maxiter=task["outer_maxiter"],
        seed=task["seed"],
    )
    return v_name, res


def run_comparable_variant_suite(
    repo_root,
    *,
    joint_features=DEFAULT_JOINT_TW_US_FEATURES,
    us_adapted_features=DEFAULT_US_ADAPTED_FEATURES,
    views=DEFAULT_VIEWS,
    ablation_views=("h1",),
    topologies=("plain_ridge", "gated_linear", "cell46_tanh_128"),
    include_c1_ablation=True,
    include_normality_ablation=True,
    include_loss_ablation=True,
    tau_p_grid=DEFAULT_ABNORMAL_TAIL_P_GRID,
    tau_frac_grid=DEFAULT_ABNORMAL_PROP_GRID,
    l2_grid=DEFAULT_L2_WEIGHT_DECAY_GRID,
    plain_ridge_l2_grid=DEFAULT_PLAIN_RIDGE_L2_GRID,
    hidden2=128,
    inner_maxiter=80,
    outer_maxiter=200,
    max_workers=1,
    output_json=None,
    seed=20261219,
):
    """Runs comparable Joint (TW+US), US-Adapted, no-C1, objective (`option2a_mle` vs `gaussian_mse`), and `h=1` normality (`pre_softsign_z` vs `locked_post_softsign` vs `empirical_rank`) model variants strictly on authorized open `Q1_18`, writing outputs under git-ignored `processed/model_preprocessed/cell46_abnormal_gated_nn/`. Pure I/O wrapper."""
    root = find_repo_root(repo_root)
    paths = build_project_paths(root)
    model_out_dir = paths["processed_dir"] / "model_preprocessed" / MODEL_ID
    model_out_dir.mkdir(parents=True, exist_ok=True)
    out_path = Path(output_json) if output_json is not None else (model_out_dir / "cell46_comparable_variants_q1_18.json")

    j_cols = tuple(joint_features)
    u_cols = tuple(us_adapted_features)

    variants_spec = resolve_comparable_variant_specs(
        joint_features=j_cols, us_adapted_features=u_cols, views=views, ablation_views=ablation_views,
        include_c1_ablation=include_c1_ablation, include_normality_ablation=include_normality_ablation, include_loss_ablation=include_loss_ablation,
    )

    n_workers = max(1, min(8, int(max_workers)))
    tasks = []
    for v_name, v_cols, v_mkt, v_views, v_loss, v_gate_in, v_tail in variants_spec:
        for vk in v_views:
            tasks.append({
                "repo_root": str(root),
                "v_name": v_name,
                "v_cols": v_cols,
                "v_mkt": v_mkt,
                "v_views": (vk,),
                "v_loss": v_loss,
                "v_gate_in": v_gate_in,
                "v_tail": v_tail,
                "topologies": topologies,
                "tau_p_grid": tau_p_grid,
                "tau_frac_grid": tau_frac_grid,
                "l2_grid": l2_grid,
                "plain_ridge_l2_grid": plain_ridge_l2_grid,
                "hidden2": hidden2,
                "inner_maxiter": inner_maxiter,
                "outer_maxiter": outer_maxiter,
                "seed": seed,
            })
    raw_pairs = []
    if n_workers <= 1 or len(tasks) <= 1:
        for t in tasks:
            raw_pairs.append(_cell46_variant_worker(t))
    else:
        with concurrent.futures.ProcessPoolExecutor(max_workers=n_workers) as pool:
            for pair in pool.map(_cell46_variant_worker, tasks):
                raw_pairs.append(pair)
    variant_results = {}
    for vn, vr in raw_pairs:
        if vn not in variant_results:
            variant_results[vn] = vr
        else:
            existing = variant_results[vn]
            for qk, qd in vr.get("quadrants", {}).items():
                existing.setdefault("quadrants", {}).setdefault(qk, {}).update(qd)
            existing["selected_views"] = list(dict.fromkeys(list(existing.get("selected_views", [])) + list(vr.get("selected_views", []))))
            sel_q = existing.get("selected_quadrants", [])
            if len(sel_q) == 1:
                existing["horizons"] = existing["quadrants"][sel_q[0]]

    suite_report = {
        "schema_version": "cell46_comparable_variant_suite_v1",
        "model_id": MODEL_ID,
        "primary_scale_head": PRIMARY_SCALE_HEAD,
        "model_grading_cost_rule": MODEL_GRADING_COST_RULE,
        "collection_cost_excluded_from_model_grading": True,
        "generated_at_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "locked_test_rows_read": 0,
        "post_2018_value_rows_read": 0,
        "joint_features": list(j_cols),
        "us_adapted_features": list(u_cols),
        "variants": variant_results,
    }
    assert_no_private_identifiers(suite_report)
    serialized = json.dumps(suite_report, indent=2, sort_keys=True)
    if HOME_LEAK_RE.search(serialized):
        raise RuntimeError("Privacy violation: detected personal /home/ path in comparable variant suite report")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(serialized + "\n", encoding="utf-8")
    return suite_report


def run_self_test():
    """Runs deterministic SIMULATED unit checks verifying exact finite-difference gradients (`gaussian_mse` + `option2a_mle`), gating logic, Option 2A scoring, NL-H2 linear-skip, Suite 10C audit, and governance refusals. Pure function."""
    np, sp_stats, sp_opt, _ = _require_scientific_stack()
    rng = np.random.default_rng(20261219)

    # 1. Exact central finite-difference gradient check for ALL topologies x BOTH loss modes
    n_g, d_m, d_f = 24, 5, 2
    X_m = rng.normal(0.0, 1.5, size=(n_g, d_m))
    M_m = rng.random(size=(n_g, d_m)) > 0.15
    X_m = np.where(M_m, X_m, 0.0)
    X_f = (rng.random(size=(n_g, d_f)) > 0.5).astype(np.float64)
    Y_std = rng.normal(0.0, 1.0, size=(n_g, 2))
    wt = np.full((n_g, 2), 1.0 / n_g, dtype=np.float64)
    wt[:2, 1] = 0.0  # Simulate 2 w=0 hurdle rows
    gate = compute_abnormal_gate_mask(X_m, M_m, tau_p=0.25, tau_frac=0.20, tail_mode="gaussian", np=np, sp_stats=sp_stats)
    assert gate["trigger_rate"] > 0.0, "SIMULATED fixture must trigger abnormal gate on some rows"

    grad_errs = {}
    grad_errs_mle = {}
    for loss_m, target_dict in (("gaussian_mse", grad_errs), ("option2a_mle", grad_errs_mle)):
        extra_s = 2 if loss_m == "option2a_mle" else 0
        for topo in ("cell46_tanh_128", "gated_linear", "cell46_legacy_3layer"):
            h1, h2 = 6, 5
            d_in = d_m + d_f
            if topo == "gated_linear":
                n_par = d_m + d_in * 2 + 2 + extra_s
            elif topo == "cell46_tanh_128":
                n_par = d_m + d_in * h2 + h2 + h2 * 2 + 2 + extra_s
            else:
                n_par = d_m + d_in * h1 + h1 + h1 * h2 + h2 + h2 * 2 + 2 + extra_s
            th = rng.normal(0.0, 0.3, size=n_par)
            loss0, g_ana = nn_loss_and_grad(
                th,
                X_m,
                X_f,
                gate["active_boost_mask"],
                Y_std,
                wt,
                hidden1=h1,
                hidden2=h2,
                topology=topo,
                loss_mode=loss_m,
                fixed_m_df=4.5,
                l2_weight_decay=0.05,
                l2_mult_penalty=0.02,
                max_multiplier=5.0,
                np=np,
            )
            eps = 1e-6
            g_num = np.zeros_like(th)
            for k in range(n_par):
                tp = th.copy()
                tm = th.copy()
                tp[k] += eps
                tm[k] -= eps
                lp, _ = nn_loss_and_grad(
                    tp, X_m, X_f, gate["active_boost_mask"], Y_std, wt,
                    hidden1=h1, hidden2=h2, topology=topo, loss_mode=loss_m, fixed_m_df=4.5,
                    l2_weight_decay=0.05, l2_mult_penalty=0.02, max_multiplier=5.0, np=np,
                )
                lm, _ = nn_loss_and_grad(
                    tm, X_m, X_f, gate["active_boost_mask"], Y_std, wt,
                    hidden1=h1, hidden2=h2, topology=topo, loss_mode=loss_m, fixed_m_df=4.5,
                    l2_weight_decay=0.05, l2_mult_penalty=0.02, max_multiplier=5.0, np=np,
                )
                g_num[k] = (lp - lm) / (2.0 * eps)
            max_rel = float(np.max(np.abs(g_ana - g_num) / np.maximum(1.0, np.abs(g_num))))
            assert max_rel < 1e-6, f"Gradient mismatch on ({loss_m}, {topo}): max_rel={max_rel}"
            target_dict[topo] = max_rel

    # 2. SIMULATED planted nonlinear abnormal-shock recovery + Option 2A MLE fit + scoring + input-gradient check
    n_tr, n_te, d_sim = 240, 120, 4
    X_tr = rng.normal(0.0, 1.0, size=(n_tr, d_sim))
    X_te = rng.normal(0.0, 1.0, size=(n_te, d_sim))
    M_tr = np.ones((n_tr, d_sim), dtype=bool)
    M_te = np.ones((n_te, d_sim), dtype=bool)
    def _sim_targets(X_mat):
        g_sim = compute_abnormal_gate_mask(X_mat, np.ones_like(X_mat, dtype=bool), tau_p=0.20, tau_frac=0.25, np=np, sp_stats=sp_stats)
        x_eff = X_mat * (1.0 + 1.5 * g_sim["active_boost_mask"])
        m_y = 0.04 * np.tanh(0.8 * x_eff[:, 0] - 0.6 * x_eff[:, 1]) + rng.normal(0.0, 0.03, size=X_mat.shape[0])
        z_y = -1.8 + 0.35 * np.tanh(0.7 * x_eff[:, 2] + 0.5 * x_eff[:, 0]) + rng.normal(0.0, 0.25, size=X_mat.shape[0])
        w_y = np.exp(z_y)
        w_y[0] = 0.0  # test hurdle zero-width row
        return m_y, w_y

    m_tr, w_tr = _sim_targets(X_tr)
    m_te, w_te = _sim_targets(X_te)
    model = fit_abnormal_gated_nn(
        X_tr,
        M_tr,
        m_tr,
        w_tr,
        tau_p=0.20,
        tau_frac=0.25,
        topology="cell46_tanh_128",
        loss_mode="gaussian_mse",
        hidden2=128,
        l2_weight_decay=0.5,
        l2_mult_penalty=0.01,
        maxiter=60,
        seed=20261219,
        np=np,
        sp_stats=sp_stats,
        sp_opt=sp_opt,
    )
    mle_model = fit_abnormal_gated_nn(
        X_tr,
        M_tr,
        m_tr,
        w_tr,
        tau_p=0.20,
        tau_frac=0.25,
        topology="cell46_tanh_128",
        loss_mode="option2a_mle",
        fixed_m_df=4.5,
        hidden2=128,
        l2_weight_decay=0.5,
        l2_mult_penalty=0.01,
        maxiter=60,
        seed=20261219,
        np=np,
        sp_stats=sp_stats,
        sp_opt=sp_opt,
    )
    pred_tr = predict_abnormal_gated_nn(model, X_tr, M_tr, np=np, sp_stats=sp_stats)
    pred_te = predict_abnormal_gated_nn(model, X_te, M_te, np=np, sp_stats=sp_stats)
    pred_mle_te = predict_abnormal_gated_nn(mle_model, X_te, M_te, np=np, sp_stats=sp_stats)
    assert model["n_params"] == 4 + 4 * 128 + 128 + 128 * 2 + 2
    assert mle_model["n_params"] == model["n_params"] + 2
    assert mle_model["mle_sigma_m"] > 0.0 and mle_model["mle_sigma_z"] > 0.0
    assert np.all(np.isfinite(pred_te["pred_m"])) and np.all(np.isfinite(pred_te["pred_z"]))
    assert np.all(np.isfinite(pred_mle_te["pred_m"])) and np.all(np.isfinite(pred_mle_te["pred_z"]))

    lin_model = fit_abnormal_gated_nn(
        X_tr,
        M_tr,
        m_tr,
        w_tr,
        tau_p=0.20,
        tau_frac=0.25,
        topology="gated_linear",
        loss_mode="gaussian_mse",
        l2_weight_decay=0.5,
        l2_mult_penalty=0.01,
        maxiter=60,
        seed=20261219,
        np=np,
        sp_stats=sp_stats,
        sp_opt=sp_opt,
    )
    lin_attr = compute_input_gradient_attribution(lin_model, X_te, M_te, feature_names=["s0", "s1", "s2", "s3"], np=np, sp_stats=sp_stats)
    assert lin_attr["grad_m"].shape == (n_te, d_sim) and np.all(np.isfinite(lin_attr["grad_m"]))
    pos_tr = w_tr > 0.0
    scored = score_candidate_fold_all_scale_heads(
        m_tr - pred_tr["pred_m"],
        np.log(w_tr[pos_tr]) - pred_tr["pred_z"][pos_tr],
        pos_tr,
        w_tr,
        pred_te["pred_m"],
        pred_te["pred_z"],
        m_te,
        w_te,
        S_mcap_cal=rng.normal(0.0, 1.0, size=(n_tr, 2)),
        S_mcap_te=rng.normal(0.0, 1.0, size=(n_te, 2)),
        S_d4c_cal=rng.normal(0.0, 1.0, size=(n_tr, 4)),
        S_d4c_te=rng.normal(0.0, 1.0, size=(n_te, 4)),
        fixed_m_df=5.0,
        np=np,
        sp_stats=sp_stats,
    )
    assert math.isfinite(float(np.mean(scored["homo_no_lag"]["joint_log10"])))
    assert math.isfinite(float(np.mean(scored["het_mcap_only_no_lag"]["joint_log10"])))
    assert math.isfinite(float(np.mean(scored["het_locked_d4c_uses_lag1_w_in_scale_only"]["joint_log10"])))

    attr = compute_input_gradient_attribution(model, X_te, M_te, feature_names=["s0", "s1", "s2", "s3"], np=np, sp_stats=sp_stats)
    assert attr["grad_m"].shape == (n_te, d_sim) and np.all(np.isfinite(attr["grad_m"]))

    # 3. Governance refusal checks
    for bad_cols, kwargs in (
        (["is_TW", "book_to_market"], {}),
        (["model_stratum_id_2018_hist", "book_to_market"], {}),
        (["us_10y_cmt_yield", "book_to_market"], {"pooled_cross_market": True}),
        (["lag1_w_gap", "book_to_market"], {"enforce_no_prior_prices": True}),
        (["home_short_rate", "home_10y_yield", "home_yield_curve"], {}),
    ):
        try:
            validate_candidate_feature_list(bad_cols, **kwargs)
            raise AssertionError(f"Expected validation refusal for {bad_cols}")
        except (LockViolationError, ValueError):
            pass

    return {
        "status": "SIMULATED_SELF_TEST_PASSED",
        "grad_max_rel_err": grad_errs,
        "grad_max_rel_err_option2a_mle": grad_errs_mle,
        "cell46_tanh_128_n_params_d4": model["n_params"],
        "cell46_tanh_128_mle_n_params_d4": mle_model["n_params"],
        "gated_linear_n_params_d4": lin_model["n_params"],
        "sim_test_homo_mean_score": float(np.mean(scored["homo_no_lag"]["joint_log10"])),
        "sim_test_het_mcap_mean_score": float(np.mean(scored["het_mcap_only_no_lag"]["joint_log10"])),
        "sim_test_gate_trigger_rate": pred_te["gate"]["trigger_rate"],
    }


def _refuse_training_rows_after_cutoff(train_rows, cutoff_month):
    """Raises LockViolationError when a training row's month, buy month or sell month lies after `cutoff_month` (months compare as `YYYY-MM` text). Pure function."""
    cm = str(cutoff_month)
    for idx, r in enumerate(train_rows):
        last_m = max(str(r.get("sell_month") or ""), str(r.get("month") or ""), str(r.get("buy_month") or ""))
        if last_m > cm:
            raise LockViolationError(f"Refused: training row at position {idx} has month {last_m} after cutoff_month {cm}")


def fit_frozen_cell46_model(
    train_rows,
    macro_series_by_eco,
    global_series_by_col,
    *,
    feature_columns=DEFAULT_JOINT_TW_US_FEATURES,
    cutoff_month="2018-12",
    pooled_cross_market=True,
    topology="cell46_tanh_128",
    loss_mode="option2a_mle",
    gate_input_mode="pre_softsign_z",
    tail_mode="gaussian",
    tau_p=0.20,
    tau_frac=0.30,
    l2_weight_decay=0.1,
    hidden2=128,
    outer_maxiter=200,
    inner_maxiter=35,
    use_oof_residual_calibration=True,
    seed=20261219,
    hparam_selection="fixed",
    inner_cv_kind="tb",
    is_refit_variant=False,
    tau_p_grid=DEFAULT_ABNORMAL_TAIL_P_GRID,
    tau_frac_grid=DEFAULT_ABNORMAL_PROP_GRID,
    l2_grid=DEFAULT_L2_WEIGHT_DECAY_GRID,
    plain_ridge_l2_grid=DEFAULT_PLAIN_RIDGE_L2_GRID,
):
    """Fits a single frozen Cell 46 model artifact (locked W5_2004 stats, transforms, model weights, Student-t df, purged-TB OOF calibration residuals) for future transfer/locked-test evaluation. Pure function.

    `hparam_selection="fixed"`: the hyperparameters are the arguments `tau_p`, `tau_frac`, `l2_weight_decay` (for `plain_ridge` the ridge lambda is `l2_weight_decay`); no search runs; the Student-t degrees of freedom are estimated on centred `m`; the calibration residuals come from a purged time-block out-of-fold loop at those fixed values.
    `hparam_selection="inner_cv"`: the fit follows the procedure of the cross-validation driver `evaluate_candidate_dual_cv_on_view` for outer fold index 0, with all `train_rows` as the training fold: degrees of freedom on raw `m`, then `fit_predict_candidate_fold_with_inner_cv` (the function the driver calls) with inner splits of kind `inner_cv_kind` (`"tb"` purged time blocks, `"cs"` company-disjoint), the grids `tau_p_grid`, `tau_frac_grid`, `l2_grid`, `plain_ridge_l2_grid`, inner fits at `inner_maxiter` with seeds `seed + k`, one refit at `outer_maxiter` with seed `seed`. The calibration residuals are the inner out-of-fold residuals of the winning configuration. `tau_p`, `tau_frac` and `l2_weight_decay` are not used in this mode. Every training row must lie at or before `cutoff_month` (any month of the form YYYY-MM); a later row is refused.
    """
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
        _refuse_training_rows_after_cutoff(train_rows, cutoff_month)
    cols = validate_candidate_feature_list(feature_columns, pooled_cross_market=pooled_cross_market)
    macro_set = set(MACRO_PANEL_COLUMNS) - NON_FEATURE_ALIGNED_COLS
    within_macro_cols = tuple(c for c in cols if c in macro_set and c not in GLOBAL_MACRO_COLS)
    win_prep = _prepare_fixed_and_causal_window_stats(macro_series_by_eco, within_macro_cols, cutoff_month=cutoff_month)
    pre = prepare_locked_fold_feature_matrices(
        cols, train_rows, train_rows[:1], win_prep=win_prep, global_series_by_col=global_series_by_col,
        cutoff_month=cutoff_month, pooled_cross_market=pooled_cross_market, np=np, sp_stats=sp_stats,
    )
    m_tr = np.array([float(r["m_direction"]) for r in train_rows], dtype=np.float64)
    w_tr = np.array([float(r["w_gap"]) for r in train_rows], dtype=np.float64)
    pos_m = np.isfinite(w_tr) & (w_tr > 0.0)
    z_tr = np.where(pos_m, np.log(np.where(pos_m, w_tr, 1.0)), 0.0)
    n_all = len(train_rows)

    if hparam_selection == "inner_cv":
        df_m = float(_estimate_fold_student_t_df(m_tr))
        fold_fit = fit_predict_candidate_fold_with_inner_cv(
            pre, list(train_rows), m_tr, w_tr,
            cv_kind=inner_cv_kind, fixed_m_df=df_m, topology=topology, loss_mode=loss_mode,
            gate_input_mode=gate_input_mode, tail_mode=tail_mode,
            tau_p_grid=tau_p_grid, tau_frac_grid=tau_frac_grid, l2_grid=l2_grid, plain_ridge_l2_grid=plain_ridge_l2_grid,
            hidden2=hidden2, inner_maxiter=inner_maxiter, outer_maxiter=outer_maxiter, seed=int(seed),
            np=np, sp_stats=sp_stats, sp_opt=sp_opt,
        )
        fit_obj = fold_fit["model"]
        cal_idx = np.asarray(fold_fit["cal_idx"], dtype=np.int64)
        return {
            "model_id": MODEL_ID, "topology": str(topology), "feature_columns": list(cols),
            "cutoff_month": str(cutoff_month), "pooled_cross_market": bool(pooled_cross_market),
            "loss_mode": str(loss_mode), "gate_input_mode": str(gate_input_mode), "tail_mode": str(tail_mode),
            "win_prep": {"fixed_by_rule": win_prep["fixed_by_rule"]}, "global_series_by_col": global_series_by_col,
            "within_macro_cols": list(within_macro_cols),
            "train_rows_ref": list(train_rows), "cal_rows_ref": [train_rows[int(k)] for k in cal_idx],
            "fit_obj": fit_obj, "fixed_m_df": df_m,
            "n_params": int(fit_obj.get("n_params", 0) if isinstance(fit_obj, dict) else 0),
            "df_eff": float(fit_obj.get("df_eff", fit_obj.get("n_params", 0)) if isinstance(fit_obj, dict) else 0.0),
            "cal_r_m": fold_fit["r_m_cal"], "cal_r_z_pos": fold_fit["r_z_cal_pos"], "cal_pos_mask": fold_fit["pos_cal_mask"], "cal_w_tr": w_tr[cal_idx], "cal_m_tr": m_tr[cal_idx],
            "calibration_residual_mode": f"inner_{inner_cv_kind}_oof_of_winning_configuration" if fold_fit["used_oof_cal"] else "in_sample_of_refit_fallback_fewer_than_5_positive_inner_oof_rows",
            "is_refit_variant": bool(is_refit_variant),
            "best_hparams": dict(fold_fit["best_hparams"]),
            "hparam_selection_mode": "inner_cv_same_function_as_cv_driver", "inner_cv_kind": str(inner_cv_kind),
            "n_inner_splits": int(fold_fit["n_inner_splits"]), "inner_cv_best_score": fold_fit["inner_cv_best_score"],
            "cal_idx": cal_idx,
            "calibration_row_coverage": float(cal_idx.size) / float(max(n_all, 1)),
        }

    df_m = float(_estimate_fold_student_t_df(m_tr - float(np.mean(m_tr))))
    X_tail_tr = pre["X_tail_z_tr"] if gate_input_mode == "pre_softsign_z" else pre["X_metrics_tr"]
    if topology == "plain_ridge":
        Xa = np.concatenate([pre["X_metrics_tr"], pre["X_flags_tr"]], axis=1) if pre["X_flags_tr"].shape[1] > 0 else pre["X_metrics_tr"]
        fit_obj = _fit_predict_plain_ridge_core(Xa, m_tr, w_tr, Xa[:1], ne_skip_tr=pre["ne_skip_tr"], ne_skip_te=pre["ne_skip_tr"][:1] if pre["ne_skip_tr"] is not None else None, l2_lambda=l2_weight_decay, np=np)
        rm_in = m_tr - fit_obj["pred_m_tr"]
        rz_in = z_tr[pos_m] - fit_obj["pred_z_tr"][pos_m]
    else:
        fit_obj = fit_abnormal_gated_nn(
            pre["X_metrics_tr"], pre["obs_mask_tr"], m_tr, w_tr,
            X_tail_tr=X_tail_tr, X_flags_tr=pre["X_flags_tr"], ne_skip_tr=pre["ne_skip_tr"],
            tau_p=tau_p, tau_frac=tau_frac, tail_mode=tail_mode, topology=topology, loss_mode=loss_mode,
            fixed_m_df=df_m, hidden2=hidden2, l2_weight_decay=l2_weight_decay, maxiter=outer_maxiter,
            seed=seed, np=np, sp_stats=sp_stats, sp_opt=sp_opt,
        )
        pr = predict_abnormal_gated_nn(fit_obj, pre["X_metrics_tr"], pre["obs_mask_tr"], X_tail=X_tail_tr, X_flags=pre["X_flags_tr"], ne_skip=pre["ne_skip_tr"], np=np, sp_stats=sp_stats)
        rm_in = m_tr - pr["pred_m"]
        rz_in = z_tr[pos_m] - pr["pred_z"][pos_m]

    rm, rz, cal_pos_mask, cal_w_tr, cal_m_tr, cal_rows_ref = rm_in, rz_in, pos_m, w_tr, m_tr, list(train_rows)
    cal_idx = np.arange(n_all, dtype=np.int64)
    n_fixed_splits = 0
    cal_mode = "in_sample_fallback_small_n" if use_oof_residual_calibration else "in_sample_disabled"
    if use_oof_residual_calibration and len(train_rows) >= 40:
        in_splits = _build_inner_cv_splits(train_rows, w_tr, "tb", min_train_rows=12, np=np)
        n_fixed_splits = int(len(in_splits))
        if len(in_splits) >= 2:
            oof_m = np.full(len(train_rows), np.nan, dtype=np.float64)
            oof_z = np.full(len(train_rows), np.nan, dtype=np.float64)
            for fk, (itr, iva) in enumerate(in_splits):
                tr_i_rows = [train_rows[int(k)] for k in itr]
                va_i_rows = [train_rows[int(k)] for k in iva]
                pre_i = prepare_locked_fold_feature_matrices(
                    cols, tr_i_rows, va_i_rows, win_prep=win_prep, global_series_by_col=global_series_by_col,
                    cutoff_month=cutoff_month, pooled_cross_market=pooled_cross_market, np=np, sp_stats=sp_stats,
                )
                if topology == "plain_ridge":
                    Xa_i = np.concatenate([pre_i["X_metrics_tr"], pre_i["X_flags_tr"]], axis=1) if pre_i["X_flags_tr"].shape[1] > 0 else pre_i["X_metrics_tr"]
                    Xa_v = np.concatenate([pre_i["X_metrics_te"], pre_i["X_flags_te"]], axis=1) if pre_i["X_flags_te"].shape[1] > 0 else pre_i["X_metrics_te"]
                    rr_i = _fit_predict_plain_ridge_core(Xa_i, m_tr[itr], w_tr[itr], Xa_v, ne_skip_tr=pre_i["ne_skip_tr"], ne_skip_te=pre_i["ne_skip_te"], l2_lambda=l2_weight_decay, np=np)
                    oof_m[iva], oof_z[iva] = rr_i["pred_m_te"], rr_i["pred_z_te"]
                else:
                    Xt_i = pre_i["X_tail_z_tr"] if gate_input_mode == "pre_softsign_z" else pre_i["X_metrics_tr"]
                    Xt_v = pre_i["X_tail_z_te"] if gate_input_mode == "pre_softsign_z" else pre_i["X_metrics_te"]
                    fi = fit_abnormal_gated_nn(
                        pre_i["X_metrics_tr"], pre_i["obs_mask_tr"], m_tr[itr], w_tr[itr],
                        X_tail_tr=Xt_i, X_flags_tr=pre_i["X_flags_tr"], ne_skip_tr=pre_i["ne_skip_tr"],
                        tau_p=tau_p, tau_frac=tau_frac, tail_mode=tail_mode, topology=topology, loss_mode=loss_mode,
                        fixed_m_df=df_m, hidden2=hidden2, l2_weight_decay=l2_weight_decay, maxiter=inner_maxiter,
                        seed=int(seed) + fk, np=np, sp_stats=sp_stats, sp_opt=sp_opt,
                    )
                    pi = predict_abnormal_gated_nn(fi, pre_i["X_metrics_te"], pre_i["obs_mask_te"], X_tail=Xt_v, X_flags=pre_i["X_flags_te"], ne_skip=pre_i["ne_skip_te"], np=np, sp_stats=sp_stats)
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
        "model_id": MODEL_ID, "topology": str(topology), "feature_columns": list(cols),
        "cutoff_month": str(cutoff_month), "pooled_cross_market": bool(pooled_cross_market),
        "loss_mode": str(loss_mode), "gate_input_mode": str(gate_input_mode), "tail_mode": str(tail_mode),
        "win_prep": {"fixed_by_rule": win_prep["fixed_by_rule"]}, "global_series_by_col": global_series_by_col,
        "within_macro_cols": list(within_macro_cols),
        "train_rows_ref": list(train_rows), "cal_rows_ref": cal_rows_ref,
        "fit_obj": fit_obj, "fixed_m_df": df_m,
        "n_params": int(fit_obj.get("n_params", 0) if isinstance(fit_obj, dict) else 0),
        "df_eff": float(fit_obj.get("df_eff", fit_obj.get("n_params", 0)) if isinstance(fit_obj, dict) else 0.0),
        "cal_r_m": rm, "cal_r_z_pos": rz, "cal_pos_mask": cal_pos_mask, "cal_w_tr": cal_w_tr, "cal_m_tr": cal_m_tr,
        "calibration_residual_mode": cal_mode,
        "is_refit_variant": bool(is_refit_variant),
        "best_hparams": {"tau_p": float(tau_p), "tau_frac": float(tau_frac), "l2_weight_decay": float(l2_weight_decay)},
        "hparam_selection_mode": "fixed_arguments", "inner_cv_kind": "tb",
        "n_inner_splits": n_fixed_splits, "inner_cv_best_score": None,
        "cal_idx": cal_idx,
        "calibration_row_coverage": float(cal_idx.size) / float(max(n_all, 1)),
    }


def predict_frozen_cell46_model_on_rows(frozen_model, eval_rows):
    """Predicts `(pred_m, pred_z = pred ln w)` for `eval_rows` (one value per row, in row order) from a frozen Cell 46 model, using only the frozen training-cutoff scalers and fitted weights. The ONE prediction path: `score_frozen_cell46_model_on_rows` calls it. `gate_trigger_mask` is a boolean array, one value per evaluation row, True where the abnormal gate fired for the row (the `row_triggered` mask of `compute_abnormal_gate_mask`, whose mean the cross-validation driver reports as the gate trigger rate); it is None for `plain_ridge`, which has no gate. Also returns what the scorer needs next (`n_params`, `df_eff`, `feature_names`, `X_metrics_te`, `obs_mask_te`). Pure function."""
    np, sp_stats, _, _ = _require_scientific_stack()
    cols = tuple(frozen_model["feature_columns"])
    tr_rows = frozen_model["train_rows_ref"]
    pre = prepare_locked_fold_feature_matrices(
        cols, tr_rows, eval_rows,
        win_prep=frozen_model["win_prep"],
        global_series_by_col=frozen_model["global_series_by_col"],
        cutoff_month=frozen_model["cutoff_month"],
        pooled_cross_market=frozen_model["pooled_cross_market"],
        np=np, sp_stats=sp_stats,
    )
    topo = frozen_model["topology"]
    if topo == "plain_ridge":
        Xa_tr = np.concatenate([pre["X_metrics_tr"], pre["X_flags_tr"]], axis=1) if pre["X_flags_tr"].shape[1] > 0 else pre["X_metrics_tr"]
        Xa_te = np.concatenate([pre["X_metrics_te"], pre["X_flags_te"]], axis=1) if pre["X_flags_te"].shape[1] > 0 else pre["X_metrics_te"]
        m_tr = np.array([float(r["m_direction"]) for r in tr_rows], dtype=np.float64)
        w_tr = np.array([float(r["w_gap"]) for r in tr_rows], dtype=np.float64)
        l2_v = float(frozen_model.get("best_hparams", {}).get("l2_weight_decay", 10.0))
        rr = _fit_predict_plain_ridge_core(Xa_tr, m_tr, w_tr, Xa_te, ne_skip_tr=pre["ne_skip_tr"], ne_skip_te=pre["ne_skip_te"], l2_lambda=l2_v, np=np)
        pm_te, pz_te = rr["pred_m_te"], rr["pred_z_te"]
        n_par = int(rr["n_params"])
        # Exact ridge effective degrees of freedom (both outputs + intercepts)
        p_a = Xa_tr.shape[1]
        if p_a > 0:
            Xc = Xa_tr - np.mean(Xa_tr, axis=0, keepdims=True)
            svals = np.linalg.svd(Xc, compute_uv=False)
            df_one = float(np.sum((svals * svals) / (svals * svals + l2_v)))
            df_eff = 2.0 * (df_one + 1.0)
        else:
            df_eff = 2.0
        gate_mask = None
    else:
        X_tail_te = pre["X_tail_z_te"] if frozen_model.get("gate_input_mode", "pre_softsign_z") == "pre_softsign_z" else pre["X_metrics_te"]
        pr = predict_abnormal_gated_nn(
            frozen_model["fit_obj"], pre["X_metrics_te"], pre["obs_mask_te"],
            X_tail=X_tail_te, X_flags=pre["X_flags_te"], ne_skip=pre["ne_skip_te"],
            np=np, sp_stats=sp_stats,
        )
        pm_te, pz_te = pr["pred_m"], pr["pred_z"]
        n_par = int(frozen_model["fit_obj"].get("n_params", 0))
        df_eff = float(n_par)
        gate_mask = np.asarray(pr["gate"]["row_triggered"], dtype=bool)
    return {"pred_m": pm_te, "pred_z": pz_te, "gate_trigger_mask": gate_mask, "n_params": n_par, "df_eff": df_eff, "feature_names": cols, "X_metrics_te": pre["X_metrics_te"], "X_extrap_z_te": pre["X_tail_z_te"], "obs_mask_te": pre["obs_mask_te"]}


def score_frozen_cell46_model_on_rows(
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
    """Scores a frozen Cell 46 model strictly forward on `eval_rows` using frozen training-cutoff W5_2004 scalers and Stage 6 canonical Option 2A + PAI W1-W6 diagnostics. `entry_id=None` keeps the entry id `cell46::<eval_quadrant>::<topology>` and `complexity_rank=None` keeps the rank of `MODEL_COMPLEXITY_RANK`; a given value is passed to `score_frozen_predictions_stage6` instead. Pure function."""
    from stages.stage6_locked_test import build_frozen_scale_covariate_matrices, score_frozen_predictions_stage6
    np, sp_stats, _, _ = _require_scientific_stack()
    tr_rows = frozen_model["train_rows_ref"]
    pred = predict_frozen_cell46_model_on_rows(frozen_model, eval_rows)
    pm_te, pz_te, n_par, df_eff, cols = pred["pred_m"], pred["pred_z"], pred["n_params"], pred["df_eff"], pred["feature_names"]
    topo = frozen_model["topology"]
    S_d4c_cal, S_d4c_te, S_mcap_cal, S_mcap_te = build_frozen_scale_covariate_matrices(frozen_model.get("cal_rows_ref", tr_rows), eval_rows, np, sp_stats)
    macro_set = set(MACRO_PANEL_COLUMNS) - NON_FEATURE_ALIGNED_COLS
    refit_flag = bool(frozen_model.get("is_refit_variant", False)) if is_refit_variant is None else bool(is_refit_variant)
    c_rank = int(MODEL_COMPLEXITY_RANK.get(topo, 4))
    if topo == "cell46_tanh_128":
        c_rank = 4
    if complexity_rank is not None:
        c_rank = int(complexity_rank)
    out = score_frozen_predictions_stage6(
        entry_id=f"cell46::{eval_quadrant}::{topo}" if entry_id is None else str(entry_id),
        model_id=MODEL_ID,
        topology=topo,
        complexity_rank=c_rank,
        n_params=n_par,
        df_eff=df_eff,
        feature_names=cols,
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
        X_metrics_te=pred["X_extrap_z_te"],
        obs_mask_te=pred["obs_mask_te"],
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


def load_cell46_training_inputs_of_authorized_quadrant(repo_root, *, variant_name, view_key, train_quadrant="Q1_18"):
    """Loads what a frozen fit of one comparable variant needs and fits nothing. In this order: (1) refuses, before any file is opened, a `train_quadrant` other than `Q1_18` / `Q1_22` (LockViolationError for another quadrant of the design, ValueError for an unknown name), a `view_key` other than `tier1` / `h1`, and a `variant_name` that `resolve_comparable_variant_specs()` (the table `COMPARABLE_VARIANT_SPECS` with the default feature lists and every switch on) does not hold; (2) reads `opening_ledger.tsv` and raises LockViolationError, before any data table is opened, unless the ledger lists `train_quadrant` as an authorized open quadrant; (3) loads the training rows of the view, the entity master and the macro series with the calls and arguments of the cross-validation driver `evaluate_candidate_across_horizons`, with the cutoff month of `QUADRANT_CUTOFF_MONTH`; (4) keeps the rows of the variant's market as the driver does. `view_key` `tier1` is tier 1 at horizon 0 and `h1` is tier 2 at horizon 1. `fit_keyword_arguments` holds the keyword arguments of `fit_frozen_cell46_model` that the variant determines. Reads files; changes nothing; prints nothing."""
    q_k = str(train_quadrant).strip()
    if q_k not in FROZEN_FIT_TRAINING_QUADRANTS:
        if q_k in SUPPORTED_QUADRANTS:
            raise LockViolationError(f"Refused: a frozen fit trains only on {list(FROZEN_FIT_TRAINING_QUADRANTS)}; {q_k!r} is not a training quadrant")
        raise ValueError(f"Unknown train_quadrant {q_k!r}; expected one of {list(FROZEN_FIT_TRAINING_QUADRANTS)}")
    if view_key not in VIEW_KEY_TO_TIER_AND_HORIZON:
        raise ValueError(f"Refused: active scope strictly {sorted(VIEW_KEY_TO_TIER_AND_HORIZON)}, got {view_key!r}")
    resolved = resolve_comparable_variant_specs()
    spec = next((v for v in resolved if v[0] == variant_name), None)
    if spec is None:
        raise ValueError(f"Unknown variant_name {variant_name!r}; expected one of {[v[0] for v in resolved]}")
    _, v_cols, v_mkt, _v_views, v_loss, v_gate_in, v_tail = spec
    mkt = str(v_mkt or "ALL").strip().upper()
    pooled_eff = (mkt == "ALL")
    cols = validate_candidate_feature_list(v_cols, pooled_cross_market=pooled_eff, enforce_no_prior_prices=True, enforce_no_price_containing=False, enforce_no_multi_period_changes=False)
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
    return {
        "train_rows": list(rows), "entity_master_rows": loaded["entity_master_rows"],
        "macro_series_by_eco": macro_series, "global_series_by_col": global_series,
        "cutoff_month": cutoff, "tier": VIEW_KEY_TO_TIER_AND_HORIZON[view_key][0], "view_key": str(view_key),
        "train_quadrant": q_k, "variant_or_track": str(variant_name), "market_subset": mkt,
        "fit_keyword_arguments": {"feature_columns": tuple(cols), "pooled_cross_market": bool(pooled_eff), "loss_mode": str(v_loss), "gate_input_mode": str(v_gate_in), "tail_mode": str(v_tail)},
    }


def fit_frozen_cell46_on_authorized_training_quadrant(
    repo_root,
    *,
    variant_name,
    topology="cell46_tanh_128",
    view_key,
    train_quadrant="Q1_18",
    hparam_selection="inner_cv",
    inner_cv_kind="tb",
    inner_maxiter=35,
    outer_maxiter=200,
    is_refit_variant=False,
    seed=20261219,
    tau_p_grid=DEFAULT_ABNORMAL_TAIL_P_GRID,
    tau_frac_grid=DEFAULT_ABNORMAL_PROP_GRID,
    l2_grid=DEFAULT_L2_WEIGHT_DECAY_GRID,
    plain_ridge_l2_grid=DEFAULT_PLAIN_RIDGE_L2_GRID,
    hidden2=128,
):
    """Fits one frozen Cell 46 model on the training rows of an authorized training quadrant: `load_cell46_training_inputs_of_authorized_quadrant` (all refusals and the loading), then `fit_frozen_cell46_model` with the quadrant's cutoff month. Refuses (ValueError) fewer than 20 training rows or fewer than 5 training companies, the minimum below which the cross-validation driver evaluates nothing. Returns the dictionary of the frozen fit plus `train_quadrant`, `view_key`, `variant_or_track`, `market_subset`, `n_train_rows`, `n_train_companies`, `n_tw_train_companies`, `n_us_train_companies`, `train_row_keys_sha256`. Reads files; changes nothing; prints nothing."""
    loaded = load_cell46_training_inputs_of_authorized_quadrant(repo_root, variant_name=variant_name, view_key=view_key, train_quadrant=train_quadrant)
    train_rows = loaded["train_rows"]
    counts = _count_training_companies(train_rows)
    if len(train_rows) < 20 or counts["n_train_companies"] < 5:
        raise ValueError(f"Refused: {len(train_rows)} training rows of {counts['n_train_companies']} companies; the minimum is 20 rows of 5 companies")
    frozen = fit_frozen_cell46_model(
        train_rows, loaded["macro_series_by_eco"], loaded["global_series_by_col"],
        cutoff_month=loaded["cutoff_month"], **loaded["fit_keyword_arguments"],
        topology=topology, hparam_selection=hparam_selection, inner_cv_kind=inner_cv_kind,
        inner_maxiter=inner_maxiter, outer_maxiter=outer_maxiter, is_refit_variant=is_refit_variant, seed=seed,
        tau_p_grid=tau_p_grid, tau_frac_grid=tau_frac_grid, l2_grid=l2_grid, plain_ridge_l2_grid=plain_ridge_l2_grid, hidden2=hidden2,
    )
    out = dict(frozen)
    out.update({
        "train_quadrant": loaded["train_quadrant"], "view_key": loaded["view_key"], "variant_or_track": loaded["variant_or_track"],
        "market_subset": loaded["market_subset"], "n_train_rows": int(len(train_rows)),
        "train_row_keys_sha256": _sha256_of_training_row_keys(train_rows),
    })
    out.update(counts)
    return out


def evaluate_frozen_cell46_model_on_authorized_quadrant(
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
    """Fail-closed evaluation gate for a frozen Cell 46 model; refuses ANY quadrant not unlocked in `opening_ledger.tsv` (`authorized_open` + `authorized_locked_test`) and scores forward-only when aligned tables exist."""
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
    return score_frozen_cell46_model_on_rows(
        frozen_model, eval_rows, em_rows, eval_quadrant=q_k, view_key=view_key,
        feasible_pool_overrides=feasible_pool_overrides, tw_test_subset=tw_test_subset,
        include_pai_diagnostics=include_pai_diagnostics,
    )


def _suite10c_joint_worker(task):
    """Worker running CS-only Suite 10C OOF `is_TW` ROC-AUC/BSS audit for `joint_tw_us_primary` on one view with single-threaded BLAS."""
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"
    vk = task["view_key"]
    res = evaluate_candidate_across_horizons(
        task["repo_root"],
        DEFAULT_JOINT_TW_US_FEATURES,
        views=(vk,),
        market_subset="ALL",
        topologies=("plain_ridge", "gated_linear", "cell46_tanh_128"),
        loss_mode="option2a_mle",
        gate_input_mode="pre_softsign_z",
        tail_mode="gaussian",
        inner_maxiter=int(task["inner_maxiter"]),
        outer_maxiter=int(task["outer_maxiter"]),
        run_suite10c_audit=True,
        seed=int(task["seed"]),
    )
    hv = res["quadrants"]["Q1_18"][vk]
    out_v = {}
    for topo, td in hv["topologies"].items():
        cs_s = td["splits"]["cs"]
        out_v[topo] = {
            "cs_suite10c_is_tw_audit": cs_s.get("suite10c_is_tw_audit"),
            "cs_ipw_het": (cs_s.get("scale_heads", {}).get(PRIMARY_SCALE_HEAD) or {}).get("ipw_score"),
            "cs_ipw_homo": (cs_s.get("scale_heads", {}).get("homo_no_lag") or {}).get("ipw_score"),
        }
    return vk, out_v


def run_targeted_suite10c_joint_audit(repo_root, *, views=DEFAULT_VIEWS, inner_maxiter=35, outer_maxiter=200, max_workers=2, output_json=None, seed=20261219):
    """Runs targeted fixed-width Suite 10C OOF `is_TW` audit for `joint_tw_us_primary` across open Q1_18 `tier1` & `h1` without re-running the full 44-minute 8-variant suite. Pure I/O wrapper."""
    root = find_repo_root(repo_root)
    paths = build_project_paths(root)
    out_dir = paths["processed_dir"] / "model_preprocessed" / MODEL_ID
    out_dir.mkdir(parents=True, exist_ok=True)
    out_p = Path(output_json) if output_json is not None else (out_dir / "cell46_suite10c_is_tw_audit_q1_18.json")
    tasks = [{"repo_root": str(root), "view_key": vk, "inner_maxiter": inner_maxiter, "outer_maxiter": outer_maxiter, "seed": seed} for vk in views]
    nw = max(1, min(2, int(max_workers)))
    if nw <= 1 or len(tasks) <= 1:
        pairs = [_suite10c_joint_worker(t) for t in tasks]
    else:
        with concurrent.futures.ProcessPoolExecutor(max_workers=nw) as pool:
            pairs = list(pool.map(_suite10c_joint_worker, tasks))
    rep = {
        "schema_version": "cell46_suite10c_targeted_audit_v1",
        "model_id": MODEL_ID,
        "variant_name": "joint_tw_us_primary",
        "generated_at_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "locked_test_rows_read": 0,
        "post_2018_value_rows_read": 0,
        "audit_input_note": "Fixed-width X_metrics (8 columns, excluding fold-varying safe missingness flags) and OOF (pred_m, pred_z).",
        "views": {vk: vd for vk, vd in pairs},
    }
    assert_no_private_identifiers(rep)
    ser = json.dumps(rep, indent=2, sort_keys=True)
    if HOME_LEAK_RE.search(ser):
        raise RuntimeError("Privacy violation: /home/ path detected")
    out_p.write_text(ser + "\n", encoding="utf-8")
    return rep


def main(argv=None):
    """CLI entry point supporting --self-test (SIMULATED), --dry-run (lock/feature validation), --run-open-q1, and --run-variant-suite strictly on authorized Q1_18 inside isolated model_preprocessed/cell46_abnormal_gated_nn/."""
    parser = argparse.ArgumentParser(description="Isolated Cell 46 Abnormal-Value Gated Neural Network model workspace evaluator.")
    parser.add_argument("--repo-root", default=None)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--run-open-q1", action="store_true")
    parser.add_argument("--run-variant-suite", action="store_true")
    parser.add_argument("--audit-suite10c-joint", action="store_true")
    parser.add_argument("--market-subset", default="ALL", choices=["ALL", "US", "TW"])
    parser.add_argument("--features", default=",".join(DEFAULT_JOINT_TW_US_FEATURES))
    parser.add_argument("--us-features", default=",".join(DEFAULT_US_ADAPTED_FEATURES))
    parser.add_argument("--views", default=",".join(DEFAULT_VIEWS))
    parser.add_argument("--topologies", default="plain_ridge,gated_linear,cell46_tanh_128")
    parser.add_argument("--loss-mode", default="option2a_mle", choices=["option2a_mle", "gaussian_mse"])
    parser.add_argument("--gate-input-mode", default="pre_softsign_z", choices=["pre_softsign_z", "locked_post_softsign"])
    parser.add_argument("--tail-mode", default="gaussian", choices=["gaussian", "empirical_rank"])
    parser.add_argument("--output-json", default=None)
    parser.add_argument("--score-quadrants", default="authorized")
    parser.add_argument("--max-workers", type=int, default=1)
    parser.add_argument("--inner-maxiter", type=int, default=80)
    parser.add_argument("--outer-maxiter", type=int, default=200)
    args = parser.parse_args(argv)

    if args.self_test:
        res = run_self_test()
        print(json.dumps(res, indent=2, sort_keys=True))
        return 0

    root = find_repo_root(args.repo_root)
    paths = build_project_paths(root)
    joint_cols = validate_candidate_feature_list([c.strip() for c in args.features.split(",") if c.strip()], pooled_cross_market=True)
    us_cols = validate_candidate_feature_list([c.strip() for c in args.us_features.split(",") if c.strip()], pooled_cross_market=False)
    views = tuple(v.strip() for v in args.views.split(",") if v.strip())
    for vk in views:
        if vk not in ALLOWED_VIEWS:
            raise ValueError(
                f"Refused: Cell 46 initial-guess model covers strictly {sorted(ALLOWED_VIEWS)} (h=0 and h=1); got {vk!r}"
            )
    topos = tuple(t.strip() for t in args.topologies.split(",") if t.strip())
    model_out_rel = f"Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/processed/model_preprocessed/{MODEL_ID}"

    if args.audit_suite10c_joint and not args.dry_run:
        rep = run_targeted_suite10c_joint_audit(
            root,
            views=views,
            inner_maxiter=int(args.inner_maxiter),
            outer_maxiter=int(args.outer_maxiter),
            max_workers=max(1, min(2, int(args.max_workers))),
            output_json=args.output_json,
        )
        print(json.dumps(rep, indent=2, sort_keys=True))
        return 0

    if args.run_variant_suite and not args.dry_run:
        rep = run_comparable_variant_suite(
            root,
            joint_features=joint_cols,
            us_adapted_features=us_cols,
            views=views,
            topologies=topos,
            max_workers=max(1, min(8, int(args.max_workers))),
            inner_maxiter=int(args.inner_maxiter),
            outer_maxiter=int(args.outer_maxiter),
            output_json=args.output_json,
        )
        print(json.dumps(rep, indent=2, sort_keys=True))
        return 0

    if args.run_open_q1 and not args.dry_run:
        use_cols = us_cols if args.market_subset == "US" else joint_cols
        out_j = args.output_json or str(paths["processed_dir"] / "model_preprocessed" / MODEL_ID / f"cell46_{args.market_subset.lower()}_q1_18.json")
        rep = evaluate_candidate_across_horizons(
            root,
            use_cols,
            views=views,
            score_quadrants_arg=args.score_quadrants,
            market_subset=args.market_subset,
            topologies=topos,
            loss_mode=args.loss_mode,
            gate_input_mode=args.gate_input_mode,
            tail_mode=args.tail_mode,
            output_json=out_j,
        )
        print(json.dumps(rep, indent=2, sort_keys=True))
        return 0

    ledger = inspect_authorized_open_quadrants(paths["processed_dir"] / "locks" / "opening_ledger.tsv")
    selected_q = parse_score_quadrants_arg(args.score_quadrants, ledger["authorized_open"])
    dj, du = len(joint_cols), len(us_cols)
    summary = {
        "schema_version": "cell46_abnormal_gated_nn_workspace_v2",
        "model_id": MODEL_ID,
        "mode": "dry_run_isolated_model_workspace_ready",
        "model_code_dir_rel": f"Final Project/AI-designed Investment Models/Data analysis/{MODEL_ID}",
        "model_preprocessed_dir_rel": model_out_rel,
        "supported_quadrants_architected": list(SUPPORTED_QUADRANTS),
        "authorized_open_quadrants": ledger["authorized_open"],
        "closed_open_quadrants": ledger["closed_open"],
        "sealed_locked_test_quadrants": ledger["sealed_locked_test"],
        "selected_quadrants": selected_q,
        "selected_views": list(views),
        "excluded_horizons_by_student_order": ["h12", "h36", "h60"],
        "selected_topologies": list(topos),
        "primary_scale_head": PRIMARY_SCALE_HEAD,
        "model_grading_cost_rule": MODEL_GRADING_COST_RULE,
        "collection_cost_excluded_from_model_grading": True,
        "loss_mode": args.loss_mode,
        "gate_input_mode": args.gate_input_mode,
        "tail_mode": args.tail_mode,
        "inner_cv_grid": {
            "tau_p_grid": list(DEFAULT_ABNORMAL_TAIL_P_GRID),
            "tau_frac_grid": list(DEFAULT_ABNORMAL_PROP_GRID),
            "l2_grid": list(DEFAULT_L2_WEIGHT_DECAY_GRID),
        },
        "joint_tw_us_features": list(joint_cols),
        "joint_audit_notes": detect_feature_governance_and_collinearity_notes(joint_cols, pooled_cross_market=True),
        "joint_cell46_tanh_128_params_no_flags": dj + dj * 128 + 128 + 128 * 2 + 2,
        "us_adapted_features": list(us_cols),
        "us_adapted_audit_notes": detect_feature_governance_and_collinearity_notes(us_cols, pooled_cross_market=False),
        "us_adapted_cell46_tanh_128_params_no_flags": du + du * 128 + 128 + 128 * 2 + 2,
        "locked_test_rows_read": 0,
        "post_2018_value_rows_read": 0,
        "trained_on_real_data": False,
    }
    assert_no_private_identifiers(summary)
    serialized = json.dumps(summary, indent=2, sort_keys=True)
    if HOME_LEAK_RE.search(serialized):
        raise RuntimeError("Privacy violation: detected personal /home/ path in candidate summary")
    print(serialized)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
