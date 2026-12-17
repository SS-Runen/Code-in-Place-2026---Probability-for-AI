"""Stage 3 / Stage 5 (`evaluate-value`) execution: gated open-training value testing using Option 2A Student-t(m) (or v1 Gaussian(m)) + Hurdle-LogNormal(w) joint log10 likelihood Score, dual Company-Split & Time-Block CV, two-step placebo floors (BH primary + BY diagnostic), built-in controls, realized partial-batch IPW pooling, adaptive Grid-Bayes unsampled ranges, and Section 7.5 cheapest-within-50%-bound set selection (zero locked test access, zero individual prices printed).

Written on 2026-12-14 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Sections 0.2, 0.3, 3.4, 4, 7.2, 7.3, 7.4, 7.5, 13.2, 18, and 20, including all student-locked decisions (G1-10..G1-24, gate1_parameters_v2.json Option 2A Student-t(m) + independent Hurdle-LogNormal(w), D-01 master_seed=20261211, D-03 BH at 10% primary + BY at 10% diagnostic, D-04 50% winner tie band z=0.6745, D-05 Option A Hurdle-LogNormal on w>=0 with natural log ln, realized partial-batch IPW weights, and mandatory D-02 m_primary pre-registration guard).
"""
import csv
import datetime
from fractions import Fraction
import importlib.util
import json
import math
from pathlib import Path

from core.indexes import append_dataset_index_row
from core.locks import (
    LockViolationError,
    merge_frozen_gate1_with_addon_config,
    validate_open_training_request,
)
from core.retention import decide_batch_overwrite_action
from core.run_record import build_run_record_dict, sha256_file, write_run_record
from core.scoring import (
    Z_50PCT_TWO_SIDED,
    compute_ipw_company_mean_score,
    compute_log_return_mae_rmse_pct,
    compute_paired_score_difference_se,
    compute_realized_stratum_ipw_weights,
    evaluate_bh_fdr_exact,
    exact_placebo_p_le,
    select_winner_cheapest_within_50pct_bound,
)
from core.streams import derive_stream_seed_int
from core.units import format_safe_aggregate_summary
from stages.stage3_align import TIER1_MASK_FIRM_COLS, TIER1_MASK_MACRO_COLS, apply_tier1_cutoff_mask
from stages.stage3_lock_and_fetch import _check_gate1_config_present

LN10 = math.log(10.0)
Z_90PCT_TWO_SIDED = 1.6448536269514722  # Phi^{-1}(0.95) for 90% range [5th, 95th]
DEFAULT_RIDGE_LAMBDA = 1e-4
DEFAULT_VAR_FLOOR = 1e-8
MIN_STUDENT_T_DF = 2.05
MAX_STUDENT_T_DF = 200.0
DEFAULT_STUDENT_T_EM_ITERS = 50
DEFAULT_STUDENT_T_EM_TOL = 1e-13
DEFAULT_N1_PLACEBO = 200
DEFAULT_K_MAX = 10
DEFAULT_MIN_N_TOTAL_PLACEBO = 2_200
MAX_CHUNK_BYTES = 32_000_000  # Explicit 32 MB volatile memory ceiling per vectorized placebo chunk
MAX_SECTION75_CANDIDATE_SETS = 200

# Declarative registry of the 12 testable Stage 2-3 candidate measure families on disk
# (ordered cleanly by level and Stage 2 Research Register order; `credit_spreads` has 0 raw series in Stage 2).
CANDIDATE_FAMILY_SPECS = (
    {
        "family_id": "policy_short_rates",
        "level": "economy",
        "columns": ("cbpol_rate",),
        "log_columns": (),
        "cost_rank": 1,
        "scope_note": "BIS monthly central bank policy rate (US/CA/XM; TW absent in BIS WS_CBPOL)",
    },
    {
        "family_id": "long_rates_yield_curve",
        "level": "economy",
        "columns": ("us_yield_curve_10y_3m", "us_10y_cmt_yield"),
        "log_columns": (),
        "cost_rank": 1,
        "scope_note": "Fed H.15 10Y-3M slope & 10Y CMT yield via DBnomics (US home economy)",
    },
    {
        "family_id": "inflation",
        "level": "economy",
        "columns": ("imf_cpi_annual_pct",),
        "log_columns": (),
        "cost_rank": 1,
        "scope_note": "Harmonized IMF WEO CPI inflation covering both Taiwan and US home economies",
    },
    {
        "family_id": "private_household_credit",
        "level": "economy",
        "columns": ("bis_credit_priv_gdp_adj_a", "bis_credit_gap_adj_a"),
        "log_columns": (),
        "cost_rank": 2,
        "scope_note": "BIS break-adjusted (TC_ADJUST=A) private credit-to-GDP & credit gap (US/CA/XM)",
    },
    {
        "family_id": "gov_debt_gdp",
        "level": "economy",
        "columns": ("imf_gov_debt_gdp",),
        "log_columns": (),
        "cost_rank": 1,
        "scope_note": "Harmonized IMF WEO general government gross debt-to-GDP covering Taiwan and US",
    },
    {
        "family_id": "income_consumption_profits",
        "level": "economy",
        "columns": ("us_rdpi_12m_pct", "us_corp_profits_12m_pct"),
        "log_columns": (),
        "cost_rank": 2,
        "scope_note": "BEA real disposable personal income 12m% & corporate profits 12m% (US)",
    },
    {
        "family_id": "housing_trade_money_fx",
        "level": "economy",
        "columns": ("bis_real_eer_broad", "imf_current_account_gdp"),
        "log_columns": (),
        "cost_rank": 1,
        "scope_note": "BIS broad real effective exchange rate & IMF current account/GDP covering Taiwan and US",
    },
    {
        "family_id": "size_valuation",
        "level": "company",
        "columns": ("real_2025_usd_mcap_fx", "book_to_market"),
        "log_columns": ("real_2025_usd_mcap_fx",),
        "cost_rank": 3,
        "scope_note": "Split-invariant ln(2025 USD market cap) & book-to-market (SEC XBRL US subset)",
    },
    {
        "family_id": "profitability",
        "level": "company",
        "columns": ("operating_margin", "roa"),
        "log_columns": (),
        "cost_rank": 3,
        "scope_note": "Whole-entity operating margin & ROA (SEC XBRL US subset)",
    },
    {
        "family_id": "investment",
        "level": "company",
        "columns": ("capex_to_assets",),
        "log_columns": (),
        "cost_rank": 3,
        "scope_note": "Whole-entity CapEx / total assets (SEC XBRL US subset)",
    },
    {
        "family_id": "debt_leverage",
        "level": "company",
        "columns": ("debt_ex_op_lease_to_assets_ex_rou",),
        "log_columns": (),
        "cost_rank": 3,
        "scope_note": "ASC 842 lease-stripped debt / assets_ex_rou (SEC XBRL US subset)",
    },
    {
        "family_id": "shares_payouts",
        "level": "company",
        "columns": ("trailing_12m_div_yield",),
        "log_columns": (),
        "cost_rank": 2,
        "scope_note": "Split-invariant trailing 12-month cash dividend yield covering both Taiwan and US",
    },
)

CONTROL_FAMILY_SPECS = {
    "positive_control_past_range": {
        "family_id": "positive_control_past_range",
        "level": "entry",
        "role": "positive_control",
        "columns": ("lag1_w_gap",),
        "log_columns": (),
        "cost_rank": 0,
        "scope_note": "Prior month log high-low range width w_{t-1}; MUST pass on Tier 1 and Tier 2 h=1",
    },
    "output_labour": {
        "family_id": "output_labour",
        "level": "economy",
        "role": "negative_control",
        "columns": ("imf_real_gdp_growth",),
        "log_columns": (),
        "cost_rank": 1,
        "scope_note": "Negative control warning sign ONLY (never a placebo): IMF real GDP growth covering Taiwan and US",
    },
    "output_labour_us_monthly": {
        "family_id": "output_labour_us_monthly",
        "level": "economy",
        "role": "negative_control",
        "columns": ("us_unemp_rate", "us_ip_12m_pct"),
        "log_columns": (),
        "cost_rank": 1,
        "scope_note": "Negative control warning sign ONLY (US monthly): BLS unemployment & Fed G.17 IP 12m%",
    },
}

UNCOLLECTED_STAGE2_FAMILIES = ("credit_spreads",)
CANDIDATE_SPEC_BY_ID = {spec["family_id"]: spec for spec in CANDIDATE_FAMILY_SPECS}


def _require_numpy_scipy():
    """Imports numpy and scipy.stats on demand so pure-stdlib CLI utility segments remain importable without external packages."""
    try:
        import numpy as np
        from scipy import stats as sp_stats
    except ImportError as exc:
        raise RuntimeError(
            "evaluate-value requires Python 3.14.X with numpy and scipy installed"
        ) from exc
    return np, sp_stats


def _parse_float_opt(val):
    """Parses a finite float or returns None. Pure function."""
    if val is None:
        return None
    s = str(val).strip()
    if not s or s.lower() in ("nan", "none", "null"):
        return None
    try:
        fv = float(s)
    except ValueError:
        return None
    return fv if math.isfinite(fv) else None


def _month_to_int(ym):
    """Converts YYYY-MM to monotonic integer month index. Pure function."""
    return int(ym[:4]) * 12 + (int(ym[5:7]) - 1)


def count_back_to_back_periods(months_iterable, horizon_months):
    """Counts maximum non-overlapping back-to-back holding periods of length `h` inside observed calendar months (G1-24). Pure function."""
    h = int(horizon_months)
    if h < 1:
        raise ValueError(f"horizon_months must be >= 1, got {h}")
    uniq = sorted({_month_to_int(m) for m in months_iterable if m})
    if not uniq:
        return 0
    count = 0
    next_allowed = uniq[0]
    for m_int in uniq:
        if m_int >= next_allowed:
            count += 1
            next_allowed = m_int + h
    return count


def _estimate_fold_student_t_df(m_tr, *, df_min=MIN_STUDENT_T_DF, df_max=MAX_STUDENT_T_DF):
    """Estimates marginal baseline Student-t degrees of freedom strictly on training-fold targets clamped to [2.05, 200.0]. Pure function."""
    np, sp_stats = _require_numpy_scipy()
    arr = np.asarray(m_tr, dtype=np.float64)
    df_raw, _, _ = sp_stats.t.fit(arr)
    if not math.isfinite(float(df_raw)):
        return float(df_min)
    return min(float(df_max), max(float(df_min), float(df_raw)))


def _fit_student_t_em_fixed_df(
    A_tr,
    m_tr,
    df,
    *,
    reg=None,
    var_floor=DEFAULT_VAR_FLOOR,
    max_iter=DEFAULT_STUDENT_T_EM_ITERS,
    tol=DEFAULT_STUDENT_T_EM_TOL,
):
    """Vectorized PX-EM solver for weighted Student-t linear regression at fixed `df`, supporting both 2D `(n, k)` single matrices and 3D `(B, n, k)` placebo batches identically. Pure function."""
    np, sp_stats = _require_numpy_scipy()
    batched = (A_tr.ndim == 3)
    nu = float(df)
    if reg is None:
        k = A_tr.shape[-1]
        reg = np.zeros((k, k), dtype=np.float64)

    if not batched:
        gram_init = (A_tr.T @ A_tr) + reg
        beta = np.linalg.solve(gram_init, A_tr.T @ m_tr)
        res = m_tr - (A_tr @ beta)
        scale_sq = max(float(np.mean(res * res)) * max(0.25, (nu - 2.0) / nu), float(var_floor))
        for _ in range(int(max_iter)):
            tau = (nu + 1.0) / (nu + (res * res) / scale_sq)
            gram_w = (A_tr.T * tau[None, :]) @ A_tr + reg
            beta_new = np.linalg.solve(gram_w, A_tr.T @ (tau * m_tr))
            res_new = m_tr - (A_tr @ beta_new)
            scale_sq_new = max(float(np.mean(tau * (res_new * res_new)) / max(1e-12, float(np.mean(tau)))), float(var_floor))
            d_b = float(np.max(np.abs(beta_new - beta)))
            d_s = abs(scale_sq_new - scale_sq)
            beta, res, scale_sq = beta_new, res_new, scale_sq_new
            if d_b <= tol and d_s <= tol:
                break
        return beta, scale_sq

    G_init = np.einsum("bni,bnj->bij", A_tr, A_tr) + reg[None, :, :]
    rhs_init = np.einsum("bni,n->bi", A_tr, m_tr)
    beta = np.linalg.solve(G_init, rhs_init[..., None])[..., 0]
    res = m_tr[None, :] - np.einsum("bni,bi->bn", A_tr, beta)
    scale_sq = np.maximum(np.mean(res * res, axis=1) * max(0.25, (nu - 2.0) / nu), float(var_floor))
    for _ in range(int(max_iter)):
        tau = (nu + 1.0) / (nu + (res * res) / scale_sq[:, None])
        G_w = np.einsum("bni,bn,bnj->bij", A_tr, tau, A_tr) + reg[None, :, :]
        rhs_w = np.einsum("bni,bn->bi", A_tr, tau * m_tr[None, :])
        beta_new = np.linalg.solve(G_w, rhs_w[..., None])[..., 0]
        res_new = m_tr[None, :] - np.einsum("bni,bi->bn", A_tr, beta_new)
        scale_sq_new = np.maximum(np.mean(tau * (res_new * res_new), axis=1) / np.maximum(1e-12, np.mean(tau, axis=1)), float(var_floor))
        d_b = float(np.max(np.abs(beta_new - beta)))
        d_s = float(np.max(np.abs(scale_sq_new - scale_sq)))
        beta, res, scale_sq = beta_new, res_new, scale_sq_new
        if d_b <= tol and d_s <= tol:
            break
    return beta, scale_sq


def _student_t_log10_pdf(residuals, df, scale_sq):
    """Exact log10 PDF of Student-t(df, loc=0, scale=sqrt(scale_sq)) on arrays or batched arrays. Pure function."""
    np, sp_stats = _require_numpy_scipy()
    nu = float(df)
    c_const = math.lgamma(0.5 * (nu + 1.0)) - math.lgamma(0.5 * nu) - 0.5 * math.log(nu * math.pi)
    log_nat = c_const - 0.5 * np.log(scale_sq) - 0.5 * (nu + 1.0) * np.log1p((residuals * residuals) / (nu * scale_sq))
    return log_nat / LN10


def fit_hurdle_lognormal_joint(
    X_tr,
    m_tr,
    w_tr,
    *,
    ridge_lambda=DEFAULT_RIDGE_LAMBDA,
    var_floor=DEFAULT_VAR_FLOOR,
    m_distribution="normal",
    fixed_m_df=None,
):
    """Fits the student-locked D-05 Option A joint screening model: Normal(m | X) or Option 2A Student-t(m | X) + independent Hurdle-LogNormal(w | X) on natural log (ln) targets.

    - `m_distribution='normal'` (v1): m | X ~ Normal(beta_m0 + z(X)^T beta_m, sigma_m^2)
    - `m_distribution='student_t'` (Option 2A, v2): m | X ~ Student-t(df=fixed_m_df or training MLE clamped to [2.05, 200.0], loc=beta_m0 + z(X)^T beta_m, scale^2) solved via EM
    - P(w = 0) = p0_hat = (n_zero + 0.5) / (n + 1.0)  [Jeffreys-smoothed Beta(0.5, 0.5) MLE guaranteeing finite log10 likelihood]
    - ln(w) | (w > 0, X) ~ Normal(beta_z0 + z(X)^T beta_z, sigma_z^2)  [active-stock volatility completely insulated from w=0 skew]
    Intercepts are unpenalized; standardized covariates receive small ridge penalty `ridge_lambda` for numerical stability.
    Pure function.
    """
    if m_distribution not in ("normal", "student_t"):
        raise ValueError(f"Unsupported m_distribution={m_distribution!r}; expected 'normal' or 'student_t'")
    np, sp_stats = _require_numpy_scipy()
    m_arr = np.asarray(m_tr, dtype=np.float64)
    w_arr = np.asarray(w_tr, dtype=np.float64)
    n = int(m_arr.shape[0])
    if n < 2:
        raise ValueError(f"Need at least 2 training rows, got {n}")
    if np.any(w_arr < -1e-12):
        raise ValueError("w_tr contains negative gap values")

    X_arr = np.asarray(X_tr, dtype=np.float64)
    if X_arr.ndim == 1:
        X_arr = X_arr.reshape(n, 1)
    p = int(X_arr.shape[1])

    if p > 0:
        mu_x = X_arr.mean(axis=0)
        sd_x = X_arr.std(axis=0)
        sd_x = np.where(sd_x < 1e-12, 1.0, sd_x)
        Z_tr = (X_arr - mu_x[None, :]) / sd_x[None, :]
        A_tr = np.column_stack([np.ones(n, dtype=np.float64), Z_tr])
    else:
        mu_x = np.zeros(0, dtype=np.float64)
        sd_x = np.ones(0, dtype=np.float64)
        A_tr = np.ones((n, 1), dtype=np.float64)

    reg = np.zeros((p + 1, p + 1), dtype=np.float64)
    if p > 0 and ridge_lambda > 0.0:
        reg[1:, 1:] = float(ridge_lambda) * np.eye(p, dtype=np.float64)

    # Fit m | X under Normal (v1) or Option 2A Student-t (v2)
    m_df = None
    if m_distribution == "student_t":
        m_df = float(fixed_m_df) if fixed_m_df is not None else _estimate_fold_student_t_df(m_arr)
        beta_m, var_m = _fit_student_t_em_fixed_df(A_tr, m_arr, m_df, reg=reg, var_floor=var_floor)
    else:
        gram_m = (A_tr.T @ A_tr) + reg
        beta_m = np.linalg.solve(gram_m, A_tr.T @ m_arr)
        res_m = m_arr - (A_tr @ beta_m)
        var_m = max(float(np.mean(res_m * res_m)), float(var_floor))

    # Fit hurdle probability P(w == 0) with Jeffreys smoothing (n0 + 0.5) / (n + 1)
    pos_mask = w_arr > 0.0
    n_pos = int(np.sum(pos_mask))
    n_zero = n - n_pos
    p0_hat = (n_zero + 0.5) / (n + 1.0)
    if n_pos < 2:
        raise ValueError(f"Need at least 2 positive w_tr > 0 rows to fit Hurdle-LogNormal active density, got {n_pos}")

    # Fit ln(w) | (w > 0, X) strictly on active positive rows (0.00000 shift from w=0 skew!)
    A_pos = A_tr[pos_mask]
    z_pos = np.log(w_arr[pos_mask])
    gram_z = (A_pos.T @ A_pos) + reg
    beta_z = np.linalg.solve(gram_z, A_pos.T @ z_pos)
    res_z = z_pos - (A_pos @ beta_z)
    var_z = max(float(np.mean(res_z * res_z)), float(var_floor))

    return {
        "m_distribution": m_distribution,
        "m_df": m_df,
        "n_train": n,
        "n_train_zero_w": n_zero,
        "n_train_pos_w": n_pos,
        "n_features": p,
        "mu_x": mu_x,
        "sd_x": sd_x,
        "beta_m": beta_m,
        "var_m": var_m,
        "p0_hat": p0_hat,
        "beta_z": beta_z,
        "var_z": var_z,
    }


def score_hurdle_lognormal_joint(model, X_te, m_te, w_te):
    """Evaluates per-entry joint, marginal m, and marginal w log10 likelihood Scores and point predictions under a fitted Normal/Student-t(m) + Hurdle-LogNormal(w) model.

    Strictly supported on w >= 0: zero density leaks to w < 0, and w == 0 receives exact finite log10(p0_hat). Pure function.
    """
    np, sp_stats = _require_numpy_scipy()
    m_arr = np.asarray(m_te, dtype=np.float64)
    w_arr = np.asarray(w_te, dtype=np.float64)
    n = int(m_arr.shape[0])
    p = int(model["n_features"])
    if p > 0:
        X_arr = np.asarray(X_te, dtype=np.float64)
        if X_arr.ndim == 1:
            X_arr = X_arr.reshape(n, 1)
        Z_te = (X_arr - model["mu_x"][None, :]) / model["sd_x"][None, :]
        A_te = np.column_stack([np.ones(n, dtype=np.float64), Z_te])
    else:
        A_te = np.ones((n, 1), dtype=np.float64)

    pred_m = A_te @ model["beta_m"]
    var_m = float(model["var_m"])
    if model.get("m_distribution", "normal") == "student_t":
        m_log10 = _student_t_log10_pdf(m_arr - pred_m, float(model["m_df"]), var_m)
    else:
        ll_m_nat = -0.5 * math.log(2.0 * math.pi * var_m) - 0.5 * ((m_arr - pred_m) ** 2) / var_m
        m_log10 = ll_m_nat / LN10

    p0 = float(model["p0_hat"])
    pred_z = A_te @ model["beta_z"]
    var_z = float(model["var_z"])
    w_log10 = np.full(n, math.log10(p0), dtype=np.float64)
    pos_mask = w_arr > 0.0
    if np.any(pos_mask):
        z_obs = np.log(w_arr[pos_mask])
        ll_pos_nat = -z_obs - 0.5 * math.log(2.0 * math.pi * var_z) - 0.5 * ((z_obs - pred_z[pos_mask]) ** 2) / var_z
        w_log10[pos_mask] = math.log10(1.0 - p0) + (ll_pos_nat / LN10)

    # Conditional expectation of w under Hurdle-LogNormal: (1 - p0) * exp(mu_z + 0.5 * var_z)
    pred_w_mean = (1.0 - p0) * np.exp(np.clip(pred_z + 0.5 * var_z, -20.0, 20.0))
    pred_w_median = np.exp(np.clip(pred_z, -20.0, 20.0))
    return {
        "joint_log10": m_log10 + w_log10,
        "m_log10": m_log10,
        "w_log10": w_log10,
        "pred_m": pred_m,
        "pred_w_mean": pred_w_mean,
        "pred_w_median": pred_w_median,
    }


def build_company_split_folds(rows):
    """Builds 5-fold company-split CV train/test index masks strictly from frozen `train_cv_fold` assignments. Pure function."""
    np, sp_stats = _require_numpy_scipy()
    folds_arr = np.array([int(r["train_cv_fold"]) for r in rows], dtype=np.int64)
    uniq_folds = sorted(set(int(f) for f in folds_arr))
    out = []
    for fid in uniq_folds:
        te_mask = folds_arr == fid
        tr_mask = ~te_mask
        if int(np.sum(tr_mask)) >= 2 and int(np.sum(te_mask)) >= 1:
            out.append({"fold_id": f"company_fold_{fid}", "train_mask": tr_mask, "test_mask": te_mask})
    return out


def build_purged_time_block_folds(rows, *, tier="tier1", horizon_months=1, n_blocks=5):
    """Builds chronological non-overlapping purged time-block CV folds strictly inside open training months (G1-20).

    For Tier 2 horizon h >= 1, purges any training pair whose [buy_month, sell_month] interval overlaps the held-out block's [min_buy, max_sell] window so multi-month horizons have zero overlap leakage across block boundaries. Pure function.
    """
    np, sp_stats = _require_numpy_scipy()
    m_key = "month" if tier == "tier1" else "buy_month"
    s_key = "month" if tier == "tier1" else "sell_month"
    buy_ints = np.array([_month_to_int(r[m_key]) for r in rows], dtype=np.int64)
    sell_ints = np.array([_month_to_int(r[s_key]) for r in rows], dtype=np.int64)
    uniq_months = sorted(set(int(x) for x in sell_ints))
    if len(uniq_months) < n_blocks:
        n_blocks = max(2, len(uniq_months))
    if len(uniq_months) < 2:
        return []

    out = []
    n_u = len(uniq_months)
    for b in range(n_blocks):
        lo_idx = (b * n_u) // n_blocks
        hi_idx = ((b + 1) * n_u) // n_blocks
        if hi_idx <= lo_idx:
            continue
        block_sell_months = set(uniq_months[lo_idx:hi_idx])
        te_mask = np.array([int(s) in block_sell_months for s in sell_ints], dtype=bool)
        if not np.any(te_mask):
            continue
        te_min_buy = int(np.min(buy_ints[te_mask]))
        te_max_sell = int(np.max(sell_ints[te_mask]))
        # Strictly purge any training interval [buy, sell] intersecting [te_min_buy, te_max_sell] (including Tier-2 h=1 boundary endpoints)
        if tier == "tier1":
            tr_mask = ~te_mask
        else:
            tr_mask = (sell_ints < te_min_buy) | (buy_ints > te_max_sell)
        if int(np.sum(tr_mask)) >= 5 and int(np.sum(te_mask)) >= 1:
            out.append({"fold_id": f"time_block_{b}", "train_mask": tr_mask, "test_mask": te_mask})
    return out


def evaluate_cv_model_pair(
    X_cand,
    m_arr,
    w_arr,
    entity_ids,
    folds,
    draw_prob_by_company,
    *,
    ridge_lambda=DEFAULT_RIDGE_LAMBDA,
    m_distribution="normal",
):
    """Evaluates out-of-fold Baseline (intercept-only) vs. Candidate (`X_cand`) on identical entries and companies across `folds`.

    Returns IPW per-company mean Scores, marginal m/w Scores, paired gain, company-clustered IPW paired SE, across-fold/block SE, fold IPW scores, fold Student-t dfs (if enabled), Kish n_eff, and plain MAE/RMSE in log-return percentage points (G1-19). Pure function.
    """
    np, sp_stats = _require_numpy_scipy()
    n = len(entity_ids)
    X_empty = np.zeros((n, 0), dtype=np.float64)
    X_c = np.asarray(X_cand, dtype=np.float64)
    if X_c.ndim == 1:
        X_c = X_c.reshape(n, 1)

    base_joint_by_co = {}
    cand_joint_by_co = {}
    base_m_by_co = {}
    cand_m_by_co = {}
    base_w_by_co = {}
    cand_w_by_co = {}
    pred_m_all = []
    act_m_all = []
    pred_w_all = []
    act_w_all = []
    fold_gains = []
    base_fold_ipw_scores = []
    cand_fold_ipw_scores = []
    fold_m_dfs = []

    for fold in folds:
        tr = fold["train_mask"]
        te = fold["test_mask"]
        if int(np.sum(tr)) < 3 or int(np.sum(te)) < 1:
            continue
        if int(np.sum(w_arr[tr] > 0.0)) < 2:
            continue
        fold_df = _estimate_fold_student_t_df(m_arr[tr]) if m_distribution == "student_t" else None
        fold_m_dfs.append(fold_df)
        mod_base = fit_hurdle_lognormal_joint(
            X_empty[tr], m_arr[tr], w_arr[tr], ridge_lambda=ridge_lambda, m_distribution=m_distribution, fixed_m_df=fold_df
        )
        mod_cand = fit_hurdle_lognormal_joint(
            X_c[tr], m_arr[tr], w_arr[tr], ridge_lambda=ridge_lambda, m_distribution=m_distribution, fixed_m_df=fold_df
        )
        sc_base = score_hurdle_lognormal_joint(mod_base, X_empty[te], m_arr[te], w_arr[te])
        sc_cand = score_hurdle_lognormal_joint(mod_cand, X_c[te], m_arr[te], w_arr[te])

        te_idxs = np.flatnonzero(te)
        fold_base_co = {}
        fold_cand_co = {}
        for local_i, global_i in enumerate(te_idxs):
            cid = entity_ids[int(global_i)]
            bj = float(sc_base["joint_log10"][local_i])
            cj = float(sc_cand["joint_log10"][local_i])
            base_joint_by_co.setdefault(cid, []).append(bj)
            cand_joint_by_co.setdefault(cid, []).append(cj)
            base_m_by_co.setdefault(cid, []).append(float(sc_base["m_log10"][local_i]))
            cand_m_by_co.setdefault(cid, []).append(float(sc_cand["m_log10"][local_i]))
            base_w_by_co.setdefault(cid, []).append(float(sc_base["w_log10"][local_i]))
            cand_w_by_co.setdefault(cid, []).append(float(sc_cand["w_log10"][local_i]))
            fold_base_co.setdefault(cid, []).append(bj)
            fold_cand_co.setdefault(cid, []).append(cj)
            pred_m_all.append(float(sc_cand["pred_m"][local_i]))
            act_m_all.append(float(m_arr[global_i]))
            pred_w_all.append(float(sc_cand["pred_w_mean"][local_i]))
            act_w_all.append(float(w_arr[global_i]))

        if fold_base_co and fold_cand_co:
            fb_ipw = compute_ipw_company_mean_score(fold_base_co, draw_prob_by_company)["ipw_company_mean_score"]
            fc_ipw = compute_ipw_company_mean_score(fold_cand_co, draw_prob_by_company)["ipw_company_mean_score"]
            base_fold_ipw_scores.append(fb_ipw)
            cand_fold_ipw_scores.append(fc_ipw)
            fold_gains.append(fc_ipw - fb_ipw)

    if not cand_joint_by_co:
        raise ValueError("No out-of-fold predictions produced across CV folds")

    base_res = compute_ipw_company_mean_score(base_joint_by_co, draw_prob_by_company)
    cand_res = compute_ipw_company_mean_score(cand_joint_by_co, draw_prob_by_company)
    base_m_res = compute_ipw_company_mean_score(base_m_by_co, draw_prob_by_company)
    cand_m_res = compute_ipw_company_mean_score(cand_m_by_co, draw_prob_by_company)
    base_w_res = compute_ipw_company_mean_score(base_w_by_co, draw_prob_by_company)
    cand_w_res = compute_ipw_company_mean_score(cand_w_by_co, draw_prob_by_company)

    if cand_res["n_companies"] >= 2:
        pair = compute_paired_score_difference_se(
            cand_res["company_means"], base_res["company_means"], draw_prob_by_company, require_identical_sets=True
        )
        se_company = pair["paired_se"]
    else:
        se_company = math.nan

    if len(fold_gains) >= 2:
        fg_mean = math.fsum(fold_gains) / len(fold_gains)
        fg_var = math.fsum((g - fg_mean) ** 2 for g in fold_gains) / (len(fold_gains) - 1)
        se_fold_block = math.sqrt(max(0.0, fg_var) / len(fold_gains))
    else:
        se_fold_block = math.nan

    mae_rmse_m = compute_log_return_mae_rmse_pct(pred_m_all, act_m_all)
    mae_rmse_w = compute_log_return_mae_rmse_pct(pred_w_all, act_w_all)

    return {
        "m_distribution": m_distribution,
        "fold_m_dfs": fold_m_dfs,
        "base_ipw_score": base_res["ipw_company_mean_score"],
        "cand_ipw_score": cand_res["ipw_company_mean_score"],
        "gain_ipw": cand_res["ipw_company_mean_score"] - base_res["ipw_company_mean_score"],
        "gain_equal_company": cand_res["equal_company_mean_score"] - base_res["equal_company_mean_score"],
        "gain_m_ipw": cand_m_res["ipw_company_mean_score"] - base_m_res["ipw_company_mean_score"],
        "gain_w_ipw": cand_w_res["ipw_company_mean_score"] - base_w_res["ipw_company_mean_score"],
        "se_company_ipw": se_company,
        "se_fold_block": se_fold_block,
        "base_fold_ipw_scores": base_fold_ipw_scores,
        "cand_fold_ipw_scores": cand_fold_ipw_scores,
        "n_companies": cand_res["n_companies"],
        "n_entries_scored": len(act_m_all),
        "n_eff_kish": cand_res["n_eff_kish"],
        "cand_company_means": cand_res["company_means"],
        "base_company_means": base_res["company_means"],
        "cand_m_mae_pct_pts": mae_rmse_m["mae_log_return_pct_pts"],
        "cand_m_rmse_pct_pts": mae_rmse_m["rmse_log_return_pct_pts"],
        "cand_w_mae_pct_pts": mae_rmse_w["mae_log_return_pct_pts"],
        "cand_w_rmse_pct_pts": mae_rmse_w["rmse_log_return_pct_pts"],
        "fold_gains": fold_gains,
    }


def evaluate_cv_gain_batched_placebos(
    X_batch,
    m_arr,
    w_arr,
    company_idx,
    n_companies,
    comp_weights_norm,
    folds,
    base_ipw_score,
    *,
    ridge_lambda=DEFAULT_RIDGE_LAMBDA,
    var_floor=DEFAULT_VAR_FLOOR,
    m_distribution="normal",
    fixed_m_dfs_by_fold=None,
):
    """Vectorized bounded-memory Normal/Student-t(m) + Hurdle-LogNormal(w) CV evaluator scoring `B` placebo copies simultaneously against `base_ipw_score`.

    Mathematically identical to calling `evaluate_cv_model_pair` on each copy (verified to < 1e-11 in unit tests), while running ~50x-100x faster via batched BLAS matrix operations. Pure function.
    """
    if m_distribution not in ("normal", "student_t"):
        raise ValueError(f"Unsupported m_distribution={m_distribution!r}")
    np, sp_stats = _require_numpy_scipy()
    B, N, p = X_batch.shape
    comp_sum = np.zeros((B, n_companies), dtype=np.float64)
    comp_cnt = np.zeros(n_companies, dtype=np.float64)

    reg = np.zeros((p + 1, p + 1), dtype=np.float64)
    if p > 0 and ridge_lambda > 0.0:
        reg[1:, 1:] = float(ridge_lambda) * np.eye(p, dtype=np.float64)

    ones_tr_cache = {}
    active_fold_i = 0
    for fold in folds:
        tr = fold["train_mask"]
        te = fold["test_mask"]
        n_tr = int(np.sum(tr))
        n_te = int(np.sum(te))
        if n_tr < 3 or n_te < 1:
            continue
        w_tr = w_arr[tr]
        pos_tr = w_tr > 0.0
        n_pos_tr = int(np.sum(pos_tr))
        if n_pos_tr < 2:
            continue
        n_zero_tr = n_tr - n_pos_tr
        p0_hat = (n_zero_tr + 0.5) / (n_tr + 1.0)
        log10_p0 = math.log10(p0_hat)
        log10_1mp0 = math.log10(1.0 - p0_hat)

        m_tr = m_arr[tr]
        m_te = m_arr[te]
        w_te = w_arr[te]
        pos_te = w_te > 0.0
        z_tr_pos = np.log(w_tr[pos_tr])

        X_tr = X_batch[:, tr, :]
        mu = X_tr.mean(axis=1, keepdims=True)
        sd = X_tr.std(axis=1, keepdims=True)
        sd = np.where(sd < 1e-12, 1.0, sd)
        Z_tr = (X_tr - mu) / sd
        Z_te = (X_batch[:, te, :] - mu) / sd

        if n_tr not in ones_tr_cache:
            ones_tr_cache[n_tr] = np.ones((B, n_tr, 1), dtype=np.float64)
        A_tr = np.concatenate([ones_tr_cache[n_tr], Z_tr], axis=2)
        A_te = np.concatenate([np.ones((B, n_te, 1), dtype=np.float64), Z_te], axis=2)

        # Batched regression for m | X (Normal OLS or Option 2A fixed-df Student-t EM)
        if m_distribution == "student_t":
            df_fold = (
                float(fixed_m_dfs_by_fold[active_fold_i])
                if fixed_m_dfs_by_fold is not None and active_fold_i < len(fixed_m_dfs_by_fold) and fixed_m_dfs_by_fold[active_fold_i] is not None
                else _estimate_fold_student_t_df(m_tr)
            )
            beta_m, var_m = _fit_student_t_em_fixed_df(A_tr, m_tr, df_fold, reg=reg, var_floor=var_floor)
            pred_m_te = np.einsum("bni,bi->bn", A_te, beta_m)
            ll_m_te = _student_t_log10_pdf(m_te[None, :] - pred_m_te, df_fold, var_m[:, None])
        else:
            G_m = np.einsum("bni,bnj->bij", A_tr, A_tr) + reg[None, :, :]
            rhs_m = np.einsum("bni,n->bi", A_tr, m_tr)
            beta_m = np.linalg.solve(G_m, rhs_m[..., None])[..., 0]
            pred_m_tr = np.einsum("bni,bi->bn", A_tr, beta_m)
            var_m = np.maximum(np.mean((m_tr[None, :] - pred_m_tr) ** 2, axis=1), float(var_floor))
            pred_m_te = np.einsum("bni,bi->bn", A_te, beta_m)
            ll_m_te = (-0.5 * np.log(2.0 * math.pi * var_m[:, None]) - 0.5 * ((m_te[None, :] - pred_m_te) ** 2) / var_m[:, None]) / LN10
        active_fold_i += 1

        # Batched ridge OLS for ln(w) on active w > 0 rows
        A_tr_pos = A_tr[:, pos_tr, :]
        G_z = np.einsum("bni,bnj->bij", A_tr_pos, A_tr_pos) + reg[None, :, :]
        rhs_z = np.einsum("bni,n->bi", A_tr_pos, z_tr_pos)
        beta_z = np.linalg.solve(G_z, rhs_z[..., None])[..., 0]
        pred_z_tr = np.einsum("bni,bi->bn", A_tr_pos, beta_z)
        var_z = np.maximum(np.mean((z_tr_pos[None, :] - pred_z_tr) ** 2, axis=1), float(var_floor))

        ll_w_te = np.full((B, n_te), log10_p0, dtype=np.float64)
        if np.any(pos_te):
            z_te_pos = np.log(w_te[pos_te])
            A_te_pos = A_te[:, pos_te, :]
            pred_z_te = np.einsum("bni,bi->bn", A_te_pos, beta_z)
            ll_pos = (
                -z_te_pos[None, :]
                - 0.5 * np.log(2.0 * math.pi * var_z[:, None])
                - 0.5 * ((z_te_pos[None, :] - pred_z_te) ** 2) / var_z[:, None]
            ) / LN10
            ll_w_te[:, pos_te] = log10_1mp0 + ll_pos

        ll_joint_te = ll_m_te + ll_w_te
        te_co_idx = company_idx[te]
        # Aggregate per-company score sums deterministically via np.add.at
        for b_i in range(B):
            np.add.at(comp_sum[b_i], te_co_idx, ll_joint_te[b_i])
        np.add.at(comp_cnt, te_co_idx, 1.0)

    valid_co = comp_cnt > 0.0
    comp_means = np.zeros((B, n_companies), dtype=np.float64)
    comp_means[:, valid_co] = comp_sum[:, valid_co] / comp_cnt[None, valid_co]
    w_eff = comp_weights_norm * valid_co
    w_eff = w_eff / np.sum(w_eff)
    ipw_scores = comp_means @ w_eff
    return ipw_scores - float(base_ipw_score)


def extract_family_dataset(rows, columns, *, log_columns=(), level="company", form_mode="primary", tier="tier1"):
    """Extracts complete-case observed feature matrix `X` and row indices for one measure family (zero canonical imputation).

    `form_mode`:
      - 'primary': natural comparable form (log-transformed for `log_columns` such as 2025 USD market cap).
      - 'alternate': within-month cross-sectional rank in (0, 1) for company/entry families; 12-month change per economy for economy families.
    Also returns a binary missingness indicator across ALL rows for the Plan Section 7.2 missingness-flag-only diagnostic.
    Pure function.
    """
    np, sp_stats = _require_numpy_scipy()
    m_key = "month" if tier == "tier1" else "buy_month"
    n_all = len(rows)
    p = len(columns)
    raw_vals = []
    keep_idx = []
    miss_indicator = np.zeros((n_all, 1), dtype=np.float64)
    log_set = set(log_columns)

    for idx, row in enumerate(rows):
        vec = []
        ok = True
        for col in columns:
            fv = _parse_float_opt(row.get(col))
            if fv is None:
                ok = False
                break
            if col in log_set:
                if fv <= 0.0:
                    ok = False
                    break
                fv = math.log(fv)
            vec.append(fv)
        if ok:
            keep_idx.append(idx)
            raw_vals.append(vec)
        else:
            miss_indicator[idx, 0] = 1.0

    if not keep_idx:
        return [], np.zeros((0, p), dtype=np.float64), miss_indicator

    X = np.asarray(raw_vals, dtype=np.float64)
    if form_mode == "primary":
        return keep_idx, X, miss_indicator

    if form_mode == "alternate":
        if level in ("company", "entry"):
            # Within-month rank percentile in (0, 1)
            by_month = {}
            for local_i, global_i in enumerate(keep_idx):
                by_month.setdefault(rows[global_i][m_key], []).append(local_i)
            X_alt = np.empty_like(X)
            for m_str, idxs in by_month.items():
                k = len(idxs)
                for j in range(p):
                    col_vals = [float(X[li, j]) for li in idxs]
                    ranks = sp_stats.rankdata(col_vals, method="average")
                    for pos_r, li in enumerate(idxs):
                        X_alt[li, j] = (float(ranks[pos_r]) - 0.5) / k
            return keep_idx, X_alt, miss_indicator
        else:
            # Economy-level 12-month change per home economy
            eco_month_val = {}
            for local_i, global_i in enumerate(keep_idx):
                eco = rows[global_i].get("home_economy_iso2", "US")
                ym = rows[global_i][m_key]
                eco_month_val[(eco, _month_to_int(ym))] = X[local_i]
            alt_keep = []
            alt_vals = []
            for local_i, global_i in enumerate(keep_idx):
                eco = rows[global_i].get("home_economy_iso2", "US")
                m_int = _month_to_int(rows[global_i][m_key])
                prev = eco_month_val.get((eco, m_int - 12))
                if prev is not None:
                    alt_keep.append(global_i)
                    alt_vals.append(X[local_i] - prev)
            if not alt_keep:
                return [], np.zeros((0, p), dtype=np.float64), miss_indicator
            return alt_keep, np.asarray(alt_vals, dtype=np.float64), miss_indicator

    raise ValueError(f"Unsupported form_mode: {form_mode!r}")


def build_company_monthly_mean_matrix(rows, keep_idx, X_raw, *, tier="tier1"):
    """Computes the cross-sectional monthly mean of a company-level family over open training rows (Plan Section 7.2 counter-audit safeguard) so the common-to-all market component can be tested separately as an economy-level series. Pure function."""
    np, sp_stats = _require_numpy_scipy()
    m_key = "month" if tier == "tier1" else "buy_month"
    by_month = {}
    for local_i, global_i in enumerate(keep_idx):
        by_month.setdefault(rows[global_i][m_key], []).append(local_i)
    X_mean = np.empty_like(X_raw)
    for ym, idxs in by_month.items():
        mvec = X_raw[idxs].mean(axis=0)
        X_mean[idxs] = mvec[None, :]
    return X_mean


def fit_economy_ar1_params(X, eco_ids, month_keys):
    """Estimates per-economy lag-1 autocorrelation rho_j in [-0.99, 0.99] and innovation covariance Sigma_eps for stationary multivariate AR(1) placebo generation. Pure function."""
    np, sp_stats = _require_numpy_scipy()
    p = int(X.shape[1])
    eco_series = {}
    for idx in range(len(eco_ids)):
        eco = eco_ids[idx]
        m_int = _month_to_int(month_keys[idx])
        eco_series.setdefault(eco, {})[m_int] = X[idx]

    params_by_eco = {}
    for eco in sorted(eco_series):
        m_map = eco_series[eco]
        months_sorted = sorted(m_map)
        T = len(months_sorted)
        mat = np.array([m_map[m] for m in months_sorted], dtype=np.float64)
        mu = mat.mean(axis=0)
        centered = mat - mu[None, :]
        sd = centered.std(axis=0)
        sd_safe = np.where(sd < 1e-12, 1.0, sd)
        Z = centered / sd_safe[None, :]

        # Consecutive-month lag-1 pairs
        pairs_prev = []
        pairs_curr = []
        for t in range(1, T):
            if months_sorted[t] == months_sorted[t - 1] + 1:
                pairs_prev.append(Z[t - 1])
                pairs_curr.append(Z[t])

        rho = np.zeros(p, dtype=np.float64)
        if len(pairs_prev) >= 3:
            Zp = np.asarray(pairs_prev, dtype=np.float64)
            Zc = np.asarray(pairs_curr, dtype=np.float64)
            for j in range(p):
                denom = float(np.dot(Zp[:, j], Zp[:, j]))
                if denom > 1e-12:
                    r_j = float(np.dot(Zp[:, j], Zc[:, j]) / denom)
                    rho[j] = max(-0.99, min(0.99, r_j))
            eps = Zc - Zp * rho[None, :]
            cov_eps = (eps.T @ eps) / max(1, len(pairs_prev))
        else:
            cov_eps = np.eye(p, dtype=np.float64)

        # Symmetrize & enforce positive definiteness via eigendecomposition
        cov_eps = 0.5 * (cov_eps + cov_eps.T)
        eigvals, eigvecs = np.linalg.eigh(cov_eps)
        eigvals = np.maximum(eigvals, 1e-8)
        chol_eps = eigvecs @ np.diag(np.sqrt(eigvals))

        # Initial stationary covariance approximation
        cov0 = (Z.T @ Z) / max(1, T) if T >= 2 else np.eye(p, dtype=np.float64)
        cov0 = 0.5 * (cov0 + cov0.T)
        ev0, evec0 = np.linalg.eigh(cov0)
        ev0 = np.maximum(ev0, 1e-8)
        chol0 = evec0 @ np.diag(np.sqrt(ev0))

        params_by_eco[eco] = {
            "months_sorted": months_sorted,
            "month_to_pos": {m: i for i, m in enumerate(months_sorted)},
            "mu": mu,
            "sd": sd_safe,
            "rho": rho,
            "chol_eps": chol_eps,
            "chol0": chol0,
            "Z_real": Z,
        }
    return params_by_eco


def generate_economy_ar1_placebo_chunk(ar1_params, eco_ids, month_keys, rng, n_copies):
    """Generates `n_copies` SIMULATED persistence- and covariance-matched multivariate AR(1) economy-level placebo copies matching exact observed (economy, month) positions. Pure given rng state."""
    np, sp_stats = _require_numpy_scipy()
    N = len(eco_ids)
    first_eco = next(iter(ar1_params.values()))
    p = int(first_eco["mu"].shape[0])
    out = np.empty((n_copies, N, p), dtype=np.float64)

    # Precompute row lookup indices per economy
    row_positions_by_eco = {}
    for row_i in range(N):
        eco = eco_ids[row_i]
        m_int = _month_to_int(month_keys[row_i])
        pos = ar1_params[eco]["month_to_pos"][m_int]
        row_positions_by_eco.setdefault(eco, ([], []))
        row_positions_by_eco[eco][0].append(row_i)
        row_positions_by_eco[eco][1].append(pos)

    max_rho_diff = 0.0
    corrs_real = []

    for eco in sorted(ar1_params):
        ep = ar1_params[eco]
        months_sorted = ep["months_sorted"]
        T = len(months_sorted)
        rho = ep["rho"]
        chol_eps = ep["chol_eps"]
        chol0 = ep["chol0"]

        sim_Z = np.empty((n_copies, T, p), dtype=np.float64)
        sim_Z[:, 0, :] = rng.standard_normal((n_copies, p)) @ chol0.T
        innov_all = rng.standard_normal((n_copies, max(1, T - 1), p))
        for t in range(1, T):
            gap = months_sorted[t] - months_sorted[t - 1]
            if gap == 1:
                step_innov = innov_all[:, t - 1, :] @ chol_eps.T
                sim_Z[:, t, :] = sim_Z[:, t - 1, :] * rho[None, :] + step_innov
            else:
                decay = rho ** gap
                scale_innov = np.sqrt(np.maximum(1e-8, 1.0 - decay ** 2))
                sim_Z[:, t, :] = sim_Z[:, t - 1, :] * decay[None, :] + (innov_all[:, t - 1, :] @ chol0.T) * scale_innov[None, :]

        # Diagnostics on first chunk (persistence match & correlation with real series)
        if T >= 10:
            Z_real = ep["Z_real"]
            for j in range(p):
                # Empirical mean lag-1 autocorr across copies
                num = np.sum(sim_Z[:, :-1, j] * sim_Z[:, 1:, j], axis=1)
                den = np.maximum(1e-12, np.sum(sim_Z[:, :-1, j] ** 2, axis=1))
                mean_sim_rho = float(np.mean(num / den))
                max_rho_diff = max(max_rho_diff, abs(mean_sim_rho - float(rho[j])))
                r_std = float(np.std(Z_real[:, j]))
                if r_std > 1e-12:
                    s_std = np.maximum(1e-12, np.std(sim_Z[:, :, j], axis=1))
                    c_vec = np.mean((sim_Z[:, :, j] - np.mean(sim_Z[:, :, j], axis=1, keepdims=True)) * (Z_real[:, j] - np.mean(Z_real[:, j]))[None, :], axis=1) / (s_std * r_std)
                    corrs_real.append(float(np.mean(c_vec)))

        sim_X = sim_Z * ep["sd"][None, None, :] + ep["mu"][None, None, :]
        if eco in row_positions_by_eco:
            r_idxs, t_idxs = row_positions_by_eco[eco]
            out[:, np.asarray(r_idxs, dtype=np.int64), :] = sim_X[:, np.asarray(t_idxs, dtype=np.int64), :]

    diag = {
        "max_abs_rho_diff": max_rho_diff,
        "mean_corr_with_real": (math.fsum(corrs_real) / len(corrs_real)) if corrs_real else 0.0,
    }
    return out, diag


def generate_company_reassignment_placebo_chunk(X, entity_ids, strata_ids, month_keys, rng, n_copies):
    """Generates `n_copies` company-reassignment placebo copies by permuting complete company trajectories across companies (within stratum where stratum has >= 5 companies, else across pool).

    Uses a compact O(n_companies * n_months) integer gather table so each placebo copy is constructed via vectorized numpy indexing (bounded memory, preserving each company's internal temporal autocorrelation while breaking company-specific links to returns; Plan Section 0.3). Pure given rng state.
    """
    np, sp_stats = _require_numpy_scipy()
    N, p = X.shape
    uniq_cos = sorted(set(entity_ids))
    uniq_mos = sorted(set(month_keys))
    co_to_id = {c: i for i, c in enumerate(uniq_cos)}
    mo_to_id = {m: i for i, m in enumerate(uniq_mos)}
    n_cos = len(uniq_cos)
    n_mos = len(uniq_mos)

    row_co = np.array([co_to_id[c] for c in entity_ids], dtype=np.int64)
    row_mo = np.array([mo_to_id[m] for m in month_keys], dtype=np.int64)

    # Compact lookup[co_id, mo_id] -> row index in X (-1 if company lacks that month)
    lookup = np.full((n_cos, n_mos), -1, dtype=np.int64)
    co_row_lists = [[] for _ in range(n_cos)]
    co_stratum = {}
    for i in range(N):
        ci = int(row_co[i])
        mi = int(row_mo[i])
        lookup[ci, mi] = i
        co_row_lists[ci].append((mi, i))
        co_stratum[ci] = strata_ids[i]

    co_ordered_rows = []
    row_pos_in_co = np.zeros(N, dtype=np.int64)
    for ci in range(n_cos):
        co_row_lists[ci].sort(key=lambda t: t[0])
        ordered = [idx for _, idx in co_row_lists[ci]]
        co_ordered_rows.append(np.array(ordered, dtype=np.int64))
        for pos, idx in enumerate(ordered):
            row_pos_in_co[idx] = pos

    # Build permutation groups (within stratum if >= 5 companies, else pooled)
    by_stratum = {}
    for ci in range(n_cos):
        by_stratum.setdefault(co_stratum[ci], []).append(ci)
    groups = []
    small_pool = []
    for sid in sorted(by_stratum):
        cids = by_stratum[sid]
        if len(cids) >= 5:
            groups.append(np.array(cids, dtype=np.int64))
        else:
            small_pool.extend(cids)
    if len(small_pool) >= 2:
        groups.append(np.array(small_pool, dtype=np.int64))
    elif len(small_pool) == 1:
        if groups:
            groups[-1] = np.concatenate([groups[-1], np.array(small_pool, dtype=np.int64)])
        else:
            groups.append(np.array(small_pool, dtype=np.int64))

    out = np.empty((n_copies, N, p), dtype=np.float64)
    for b in range(n_copies):
        perm_co = np.arange(n_cos, dtype=np.int64)
        for grp in groups:
            k = int(grp.shape[0])
            if k <= 1:
                continue
            shuffled = rng.permutation(grp)
            if np.all(shuffled == grp):
                shuffled = np.roll(shuffled, 1)
            perm_co[grp] = shuffled

        donor_co = perm_co[row_co]
        src_idx = lookup[donor_co, row_mo]
        miss_rows = np.flatnonzero(src_idx < 0)
        if miss_rows.size > 0:
            for r_i in miss_rows:
                d_arr = co_ordered_rows[int(donor_co[r_i])]
                src_idx[r_i] = d_arr[int(row_pos_in_co[r_i]) % int(d_arr.shape[0])]
        out[b] = X[src_idx]
    return out


def run_two_step_placebo_test(
    X,
    m_arr,
    w_arr,
    entity_ids,
    strata_ids,
    eco_ids,
    month_keys,
    folds,
    draw_prob_by_company,
    real_gain_ipw,
    base_ipw_score,
    *,
    level="company",
    master_seed="20261211",
    stream_name="placebo_default",
    n1=DEFAULT_N1_PLACEBO,
    k_max=DEFAULT_K_MAX,
    n_total=DEFAULT_MIN_N_TOTAL_PLACEBO,
    ridge_lambda=DEFAULT_RIDGE_LAMBDA,
    m_distribution="normal",
    fixed_m_dfs_by_fold=None,
):
    """Runs the exact Plan Section 0.3 & G1-22 two-step placebo schedule with bounded memory chunks and independent named RNG stream.

    Step 1: Generate `n1` (default 200) placebo copies and count exceedances `X1 = sum(placebo_gain >= real_gain)`.
    Step 2: If `X1 <= k_max` (default 10) and `n_total > n1`, expand with `n_total - n1` additional independent copies.
    Returns exact `(exceedances_b, n_copies_used, placebo_centre, noise_floor_95, placebo_sd, exact_p_float, ar1_diagnostics)`.
    Pure function.
    """
    np, sp_stats = _require_numpy_scipy()
    N, p = X.shape
    uniq_cos = sorted(set(entity_ids))
    co_to_idx = {c: i for i, c in enumerate(uniq_cos)}
    company_idx = np.array([co_to_idx[c] for c in entity_ids], dtype=np.int64)
    n_companies = len(uniq_cos)
    raw_w = np.array([1.0 / float(draw_prob_by_company[c]) for c in uniq_cos], dtype=np.float64)
    comp_weights_norm = raw_w / np.sum(raw_w)

    seed_int = derive_stream_seed_int(str(master_seed), str(stream_name))
    rng = np.random.default_rng(seed_int)

    # Bounded chunk size enforcing <= MAX_CHUNK_BYTES (32 MB) per vectorized batch
    bytes_per_copy = max(1, N * (p + 3) * 8)
    chunk_cap = max(1, min(200, int(MAX_CHUNK_BYTES // bytes_per_copy)))

    ar1_params = fit_economy_ar1_params(X, eco_ids, month_keys) if level == "economy" else None
    ar1_diag_agg = {"max_abs_rho_diff": None, "mean_corr_with_real": None}

    def _run_copies(count):
        gains_parts = []
        done = 0
        while done < count:
            b = min(chunk_cap, count - done)
            if level == "economy":
                X_chunk, diag = generate_economy_ar1_placebo_chunk(ar1_params, eco_ids, month_keys, rng, b)
                if ar1_diag_agg["max_abs_rho_diff"] is None:
                    ar1_diag_agg["max_abs_rho_diff"] = diag["max_abs_rho_diff"]
                    ar1_diag_agg["mean_corr_with_real"] = diag["mean_corr_with_real"]
            else:
                X_chunk = generate_company_reassignment_placebo_chunk(X, entity_ids, strata_ids, month_keys, rng, b)
            g_chunk = evaluate_cv_gain_batched_placebos(
                X_chunk,
                m_arr,
                w_arr,
                company_idx,
                n_companies,
                comp_weights_norm,
                folds,
                base_ipw_score,
                ridge_lambda=ridge_lambda,
                m_distribution=m_distribution,
                fixed_m_dfs_by_fold=fixed_m_dfs_by_fold,
            )
            gains_parts.append(g_chunk)
            done += b
        return np.concatenate(gains_parts) if gains_parts else np.zeros(0, dtype=np.float64)

    g1 = _run_copies(int(n1))
    x1 = int(np.sum(g1 >= float(real_gain_ipw)))
    expanded = False
    if x1 <= int(k_max) and int(n_total) > int(n1):
        g2 = _run_copies(int(n_total) - int(n1))
        g_all = np.concatenate([g1, g2])
        expanded = True
    else:
        g_all = g1

    n_used = int(g_all.shape[0])
    b_total = int(np.sum(g_all >= float(real_gain_ipw)))
    centre = float(np.median(g_all))
    floor_95 = float(np.percentile(g_all, 95.0))
    p_sd = float(np.std(g_all, ddof=1)) if n_used >= 2 else 0.0

    return {
        "n_copies_step1": int(n1),
        "exceedances_step1": x1,
        "expanded_to_step2": expanded,
        "n_copies_used": n_used,
        "exceedances_b": b_total,
        "exact_p_float": (b_total + 1.0) / (n_used + 1.0),
        "placebo_centre": centre,
        "noise_floor_95": floor_95,
        "placebo_sd": p_sd,
        "ar1_diagnostics": ar1_diag_agg,
    }


def assign_four_state_verdict(estimated_gain, placebo_centre, noise_floor_95, se_effective, delta_min, passes_fdr):
    """Implements the exact Version 4 Section 0.3 mutually-exclusive four-state verdict table. Pure function.

    - `gain_detected = (estimated_gain > noise_floor_95) and bool(passes_fdr)`
    - `upper_90_bound = estimated_gain + Z_90PCT_TWO_SIDED * se_effective`
    - `below_min = (upper_90_bound < placebo_centre + delta_min)` (if delta_min is not None else False)
    """
    gain_detected = (float(estimated_gain) > float(noise_floor_95)) and bool(passes_fdr)
    upper_90 = float(estimated_gain) + Z_90PCT_TWO_SIDED * float(se_effective)
    lower_90 = float(estimated_gain) - Z_90PCT_TWO_SIDED * float(se_effective)
    below_min = False if delta_min is None else (upper_90 < float(placebo_centre) + float(delta_min))

    if gain_detected and not below_min:
        verdict = "Gain shown"
    elif gain_detected and below_min:
        verdict = "Gain shown, below collection threshold"
    elif (not gain_detected) and below_min:
        verdict = "No gain worth collecting"
    else:
        verdict = "Cannot tell"

    return {
        "verdict": verdict,
        "gain_detected": gain_detected,
        "below_min": below_min,
        "excess_gain": float(estimated_gain) - float(placebo_centre),
        "lower_90_bound": lower_90,
        "upper_90_bound": upper_90,
        "lower_50_bound": float(estimated_gain) - Z_50PCT_TWO_SIDED * float(se_effective),
        "upper_50_bound": float(estimated_gain) + Z_50PCT_TWO_SIDED * float(se_effective),
    }


def classify_family_across_strata(vc_verdict, frame_verdict, stratum_results):
    """Classifies a measure family into Version 4 Section 7.4 classes (`General`, `Local`, `Mixed`, `Set aside`, `Unknown`). Pure function."""
    sec_shown = ("Gain shown", "Exploratory signal (unadjusted)")
    shown_signs = []
    any_shown = False
    all_set_aside = True
    for sr in stratum_results:
        v = sr["verdict"]
        if v in sec_shown:
            any_shown = True
            shown_signs.append(1 if sr["excess_gain"] >= 0.0 else -1)
            all_set_aside = False
        elif v == "Cannot tell":
            all_set_aside = False
    if frame_verdict == "Gain shown":
        any_shown = True
        all_set_aside = False
    elif frame_verdict == "Cannot tell":
        all_set_aside = False

    if len(set(shown_signs)) >= 2:
        return "Mixed"
    if vc_verdict in sec_shown and frame_verdict == "Gain shown":
        return "General"
    if vc_verdict in sec_shown and frame_verdict != "Gain shown":
        return "Local"
    if any_shown:
        return "Local"
    if all_set_aside and frame_verdict in ("No gain worth collecting", "Gain shown, below collection threshold"):
        return "Set aside"
    return "Unknown"


def _fit_grid_bayes_posterior(y, s, *, scale_mult=5.0, grid_points=200):
    """Fits 1D trapezoid HalfNormal Grid-Bayes hierarchical normal posterior for theta_new and tau. Pure function."""
    np, sp_stats = _require_numpy_scipy()
    H = int(y.shape[0])
    s2 = s * s
    w0 = 1.0 / s2
    sum_w0 = float(np.sum(w0))
    m0 = float(np.sum(w0 * y) / sum_w0)
    q_stat = float(np.sum(w0 * ((y - m0) ** 2)))
    c_const = sum_w0 - float(np.sum(w0 * w0)) / sum_w0
    tau_hat_dl = math.sqrt(max(0.0, (q_stat - (H - 1.0)) / max(1e-12, c_const)))
    s_med = float(np.median(s))
    prior_scale = float(scale_mult) * max(s_med, tau_hat_dl)

    tau_grid = np.linspace(0.0, 5.0 * prior_scale, int(grid_points))
    trap_w = np.ones(int(grid_points), dtype=np.float64)
    trap_w[0] = 0.5
    trap_w[-1] = 0.5
    log_prior = sp_stats.halfnorm.logpdf(tau_grid, scale=prior_scale) + np.log(trap_w)

    var_gh = (tau_grid[:, None] ** 2) + s2[None, :]
    w_gh = 1.0 / var_gh
    sum_w = np.sum(w_gh, axis=1)
    m_hat_g = np.sum(w_gh * y[None, :], axis=1) / sum_w
    var_mu_g = 1.0 / sum_w
    rss_g = np.sum(w_gh * ((y[None, :] - m_hat_g[:, None]) ** 2), axis=1)
    log_det_g = -0.5 * (np.sum(np.log(var_gh), axis=1) + np.log(sum_w))
    log_post = log_prior + log_det_g - 0.5 * rss_g
    log_post -= float(np.max(log_post))
    post_w = np.exp(log_post)
    post_w /= float(np.sum(post_w))
    return {
        "tau_hat_dl": tau_hat_dl,
        "prior_scale": prior_scale,
        "tau_grid": tau_grid,
        "m_hat_g": m_hat_g,
        "var_mu_g": var_mu_g,
        "post_w": post_w,
        "post_mean_mu": float(np.sum(post_w * m_hat_g)),
        "post_mean_tau": float(np.sum(post_w * tau_grid)),
    }


def _grid_mixture_cdf_and_quantiles(m_hat_g, total_sd_g, post_w, *, probs=(0.05, 0.25, 0.50, 0.75, 0.95), x_eval=None):
    """Evaluates Gaussian mixture CDF at `x_eval` and bisects predictive quantiles `probs`. Pure function."""
    np, sp_stats = _require_numpy_scipy()
    post_mean = float(np.sum(post_w * m_hat_g))

    def _cdf(x_val):
        return float(np.sum(post_w * sp_stats.norm.cdf((x_val - m_hat_g) / total_sd_g)))

    span = max(0.05, 8.0 * float(np.max(total_sd_g)))
    qs = {}
    for q_target in probs:
        lo = post_mean - span
        hi = post_mean + span
        while _cdf(lo) > q_target:
            lo -= span
        while _cdf(hi) < q_target:
            hi += span
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if _cdf(mid) < q_target:
                lo = mid
            else:
                hi = mid
        qs[float(q_target)] = 0.5 * (lo + hi)
    eval_cdf = _cdf(float(x_eval)) if x_eval is not None else None
    return eval_cdf, qs, _cdf


def compute_adaptive_grid_bayes_pooling(stratum_records, *, delta_min=0.0043, scale_mult=5.0, grid_points=200):
    """Performs deterministic 1D trapezoid Grid-Bayes hierarchical pooling on placebo-subtracted stratum excess gains (Version 4 Section 7.3 & locked G1-23 Option 2).

    Each item in `stratum_records` carries `{"stratum_id", "theta_hat", "se"}`.
    Uses adaptive HalfNormal prior scale = `scale_mult * max(median(s_h), tau_hat_DL)` and computes:
      - DerSimonian-Laird `tau_hat_dl`
      - Pooled posterior mean `mu_hat` and posterior predictive quantiles `[q05, q25, q50, q75, q95]` for an unsampled stratum
      - Posterior probability `prob_worth_collecting = P(theta_new > delta_min)`
      - Empirical-Bayes shrunk estimate per sampled stratum
      - Leave-one-stratum-out transfer checks (when H >= 3) via exact quadrature predictive convolution `tau^2 + var_mu + s_hold^2`
    Pure function.
    """
    np, _ = _require_numpy_scipy()
    H = len(stratum_records)
    if H < 2:
        return {
            "status": "insufficient_strata_for_pooling",
            "n_strata": H,
            "note": "Need >= 2 strata with valid excess-gain SEs for hierarchical pooling (need >= 3 for leave-one-out transfer).",
        }
    y = np.array([float(r["theta_hat"]) for r in stratum_records], dtype=np.float64)
    s = np.array([max(1e-8, float(r["se"])) for r in stratum_records], dtype=np.float64)
    s2 = s * s
    post = _fit_grid_bayes_posterior(y, s, scale_mult=scale_mult, grid_points=grid_points)
    tau_hat_dl = post["tau_hat_dl"]
    prior_scale = post["prior_scale"]
    tau_grid = post["tau_grid"]
    m_hat_g = post["m_hat_g"]
    var_mu_g = post["var_mu_g"]
    post_w = post["post_w"]
    post_mean_mu = post["post_mean_mu"]
    post_mean_tau = post["post_mean_tau"]

    pred_sd_g = np.sqrt((tau_grid ** 2) + var_mu_g)
    _, qs, cdf_fn = _grid_mixture_cdf_and_quantiles(m_hat_g, pred_sd_g, post_w)
    q05, q25, q50, q75, q95 = qs[0.05], qs[0.25], qs[0.50], qs[0.75], qs[0.95]
    prob_worth = (1.0 - cdf_fn(float(delta_min))) if delta_min is not None else None

    # Shrunk posterior mean per sampled stratum integrated over tau posterior
    shrunk_per_stratum = []
    for h_i, rec in enumerate(stratum_records):
        shrink_factor_g = (tau_grid ** 2) / ((tau_grid ** 2) + s2[h_i])
        shrunk_g = shrink_factor_g * y[h_i] + (1.0 - shrink_factor_g) * m_hat_g
        shrunk_per_stratum.append({
            "stratum_id": rec["stratum_id"],
            "raw_theta_hat": float(y[h_i]),
            "se": float(s[h_i]),
            "pooled_theta_hat": float(np.sum(post_w * shrunk_g)),
        })

    # Leave-one-stratum-out transfer test (Plan Section 7.3 item 4) via exact predictive quadrature variance (tau_g^2 + var_mu_g + se_hold^2)
    loo_checks = []
    if H >= 3:
        for hold_i in range(H):
            sub_recs = [r for idx_r, r in enumerate(stratum_records) if idx_r != hold_i]
            sub_y = np.array([float(r["theta_hat"]) for r in sub_recs], dtype=np.float64)
            sub_s = np.array([max(1e-8, float(r["se"])) for r in sub_recs], dtype=np.float64)
            sub_post = _fit_grid_bayes_posterior(sub_y, sub_s, scale_mult=scale_mult, grid_points=100)
            held = stratum_records[hold_i]
            s_hold = max(1e-8, float(held["se"]))
            y_hold = float(held["theta_hat"])
            latent_sd_g = np.sqrt((sub_post["tau_grid"] ** 2) + sub_post["var_mu_g"])
            _, lat_qs, _ = _grid_mixture_cdf_and_quantiles(sub_post["m_hat_g"], latent_sd_g, sub_post["post_w"], probs=(0.05, 0.50, 0.95))
            obs_sd_g = np.sqrt((sub_post["tau_grid"] ** 2) + sub_post["var_mu_g"] + (s_hold ** 2))
            loo_obs_cdf, obs_qs, _ = _grid_mixture_cdf_and_quantiles(
                sub_post["m_hat_g"], obs_sd_g, sub_post["post_w"], probs=(0.05, 0.95), x_eval=y_hold
            )
            held_var = float(
                np.sum(
                    sub_post["post_w"]
                    * (
                        (sub_post["tau_grid"] ** 2)
                        + sub_post["var_mu_g"]
                        + (s_hold ** 2)
                        + ((sub_post["m_hat_g"] - sub_post["post_mean_mu"]) ** 2)
                    )
                )
            )
            held_sd = math.sqrt(max(0.0, held_var))
            in_90 = (obs_qs[0.05] <= y_hold <= obs_qs[0.95]) and (0.05 <= loo_obs_cdf <= 0.95)
            loo_checks.append({
                "held_out_stratum": held["stratum_id"],
                "observed_theta_hat": y_hold,
                "observed_se": float(held["se"]),
                "loo_pred_q50": lat_qs[0.50],
                "loo_pred_q05": lat_qs[0.05],
                "loo_pred_q95": lat_qs[0.95],
                "loo_obs_pred_q05": obs_qs[0.05],
                "loo_obs_pred_q95": obs_qs[0.95],
                "loo_obs_cdf": loo_obs_cdf,
                "inside_predictive_90_with_obs_se": bool(in_90),
                "approx_total_sd": held_sd,
            })

    return {
        "status": "ok",
        "n_strata": H,
        "tau_hat_dl": tau_hat_dl,
        "adaptive_prior_scale": prior_scale,
        "post_mean_mu": post_mean_mu,
        "post_mean_tau": post_mean_tau,
        "unsampled_q05": q05,
        "unsampled_q25": q25,
        "unsampled_q50": q50,
        "unsampled_q75": q75,
        "unsampled_q95": q95,
        "prob_worth_collecting_unsampled": prob_worth,
        "shrunk_per_stratum": shrunk_per_stratum,
        "leave_one_out_transfer": loo_checks,
    }


def verify_g1_23_coverage_on_ses(
    s_vec,
    *,
    tau_grid=(0.001, 0.005, 0.010, 0.030, 0.060, 0.100, 0.200),
    draws=40_000,
    bar=0.88,
    scale_mult=5.0,
    grid_points=80,
    master_seed="20261211",
    stream_name="g1_23_real_se_coverage",
    chunk_size=1_000,
):
    """SIMULATED G1-23 Option 2 adaptive HalfNormal 90%-interval coverage verifier evaluated on actual Gate-2 stratum SEs (Plan Section 18 item 4 & G1-23 strict bar).

    Passes iff observed coverage >= `bar` strictly (no Monte Carlo downward slack) across every tau in `tau_grid`; `SE_MC = sqrt(bar * (1 - bar) / draws)` and `bar - 3 * SE_MC` are retained as diagnostics only. Bounded memory (`chunk_size * grid_points * H`). Pure function.
    """
    np, sp_stats = _require_numpy_scipy()
    s_arr = np.asarray(s_vec, dtype=np.float64)
    H = int(s_arr.shape[0])
    if H < 3 or np.any(s_arr <= 0.0):
        return {
            "status": "skipped_fewer_than_3_strata",
            "n_strata": H,
            "passes_bar": None,
            "note": "Need >= 3 strata with positive SEs to run G1-23 coverage simulation.",
        }
    s2 = s_arr * s_arr
    s_med = float(np.median(s_arr))
    w0 = 1.0 / s2
    sum_w0 = float(np.sum(w0))
    c_const = sum_w0 - float(np.sum(w0 * w0)) / sum_w0
    u_grid = np.linspace(0.0, 5.0, int(grid_points))
    trap_w = np.ones(int(grid_points), dtype=np.float64)
    trap_w[0] = 0.5
    trap_w[-1] = 0.5
    log_prior_u = sp_stats.halfnorm.logpdf(u_grid, scale=1.0) + np.log(trap_w)

    se_mc = math.sqrt(float(bar) * (1.0 - float(bar)) / int(draws))
    pass_floor = float(bar)
    pass_floor_mc_diag = float(bar) - 3.0 * se_mc
    seed_int = derive_stream_seed_int(str(master_seed), str(stream_name))
    rng = np.random.default_rng(seed_int)

    # Cap chunk_size strictly so 3D tensor (batch, grid_points, H) <= 32 MB
    eff_chunk = max(1, min(int(chunk_size), int(MAX_CHUNK_BYTES // max(1, int(grid_points) * H * 8))))
    cov_by_tau = {}
    min_cov = 1.0
    for tau_true in tau_grid:
        covered = 0
        done = 0
        while done < int(draws):
            batch = min(eff_chunk, int(draws) - done)
            true_h = rng.normal(0.02, float(tau_true), (batch, H))
            y = true_h + rng.normal(0.0, 1.0, (batch, H)) * s_arr[None, :]
            new_s = rng.normal(0.02, float(tau_true), batch)
            m0 = np.sum(y * w0[None, :], axis=1) / sum_w0
            q_stat = np.sum(w0[None, :] * ((y - m0[:, None]) ** 2), axis=1)
            tau_hat_dl = np.sqrt(np.maximum(0.0, (q_stat - (H - 1.0)) / max(1e-12, c_const)))
            scales = float(scale_mult) * np.maximum(s_med, tau_hat_dl)
            tau_bg = scales[:, None] * u_grid[None, :]
            var_bgh = (tau_bg[:, :, None] ** 2) + s2[None, None, :]
            w_bgh = 1.0 / var_bgh
            sum_w_bg = np.sum(w_bgh, axis=2)
            m_hat_bg = np.sum(w_bgh * y[:, None, :], axis=2) / sum_w_bg
            rss_bg = np.sum(w_bgh * ((y[:, None, :] - m_hat_bg[:, :, None]) ** 2), axis=2)
            log_det_bg = -0.5 * (np.sum(np.log(var_bgh), axis=2) + np.log(sum_w_bg))
            log_post = log_prior_u[None, :] + log_det_bg - 0.5 * rss_bg
            log_post -= np.max(log_post, axis=1, keepdims=True)
            post_w = np.exp(log_post)
            post_w /= np.sum(post_w, axis=1, keepdims=True)
            pred_sd_bg = np.sqrt((tau_bg ** 2) + 1.0 / sum_w_bg)
            z_bg = (new_s[:, None] - m_hat_bg) / pred_sd_bg
            cdf_val = np.sum(post_w * sp_stats.norm.cdf(z_bg), axis=1)
            covered += int(np.sum((cdf_val >= 0.05) & (cdf_val <= 0.95)))
            done += batch
        c_rate = covered / float(draws)
        cov_by_tau[str(tau_true)] = c_rate
        min_cov = min(min_cov, c_rate)

    return {
        "status": "SIMULATED_COVERAGE_CHECK",
        "n_strata": H,
        "draws": int(draws),
        "target_bar": float(bar),
        "se_mc": se_mc,
        "pass_floor": pass_floor,
        "pass_floor_diagnostic_with_mc_slack": pass_floor_mc_diag,
        "min_observed_coverage": min_cov,
        "passes_bar": min_cov >= float(bar),
        "coverage_by_tau": cov_by_tau,
    }


def _load_rows_equal_to_best_module(repo_root):
    """Loads the repository's actual `Data Downloads/Delegation tools/rows_equal_to_best.py` module for Section 7.5 cross-verification."""
    tool_path = (
        Path(repo_root)
        / "Final Project"
        / "AI-designed Investment Models"
        / "Data Downloads"
        / "Delegation tools"
        / "rows_equal_to_best.py"
    )
    if not tool_path.is_file():
        return None
    spec = importlib.util.spec_from_file_location("rows_equal_to_best_live", str(tool_path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def cross_verify_with_rows_equal_to_best(selection_result, *, comparison_name="gate2_section75", repo_root=None):
    """Formats `select_winner_cheapest_within_50pct_bound` output into Plan Section 7.5 fixed 12-decimal rows and cross-verifies against `rows_equal_to_best.py methods --around difference --level 0.5`.

    Enforces exact Version 4 Section 7.5 line 523 invariants:
      - Only the single deduplicated exact-tie winner `set_best` sits at `0.000000000000` / `0.000000000000`.
      - Every non-exact-tie row uses fixed 12-decimal formatting (`:.12f`, never scientific notation) and satisfies `float(formatted_d_i) < 0.0`.
    Pure given `rows_equal_to_best.py` on disk.
    """
    best_id = selection_result["diagnostic_strictly_highest_model_id"]
    best_score = float(selection_result["diagnostic_strictly_highest_ipw_score"])
    method_rows = []
    exact_ties_logged = []

    # Sort best row first, then remaining rows deterministically
    ordered = sorted(
        selection_result["ladder_table"],
        key=lambda r: (0 if r["model_id"] == best_id else 1, -r["ipw_score"], r["cost_rank"], r["n_families"], r["model_id"]),
    )
    for row in ordered:
        mid = row["model_id"]
        d_val = float(row["paired_diff_vs_best"])
        se_val = float(row["paired_se"])
        if mid == best_id:
            method_rows.append({
                "comparison": comparison_name,
                "method": mid,
                "score": "0.000000000000",
                "spread_of_score": "0.000000000000",
                "cost_per_task": f"{float(row['cost_rank']):.6f}",
                "cost_unit": "collection_cost_rank",
            })
            continue
        if abs(d_val) == 0.0 and float(row["ipw_score"]) == best_score:
            exact_ties_logged.append(mid)
            continue
        d_fmt = f"{d_val:.12f}"
        se_fmt = f"{se_val:.12f}"
        if "e" in d_fmt.lower() or "e" in se_fmt.lower():
            raise ValueError(f"Scientific notation forbidden in Section 7.5 table: {d_fmt}, {se_fmt}")
        # If ultra-tiny negative difference rounds to -0.000000000000, clamp to -1e-12 so float(d_fmt) < 0 invariant holds
        if float(d_fmt) >= 0.0:
            d_fmt = "-0.000000000001"
        method_rows.append({
            "comparison": comparison_name,
            "method": mid,
            "score": d_fmt,
            "spread_of_score": se_fmt,
            "cost_per_task": f"{float(row['cost_rank']):.6f}",
            "cost_unit": "collection_cost_rank",
        })

    out = {
        "method_rows_12dec": method_rows,
        "exact_ties_omitted_from_tool_tsv": exact_ties_logged,
        "tool_verified": False,
        "tool_winner": None,
        "matches_core_scoring": None,
    }
    if repo_root is not None:
        rtb = _load_rows_equal_to_best_module(repo_root)
        if rtb is not None and method_rows:
            comps = rtb.comparisons_of_method_rows(method_rows, "tasks")
            _, entries = comps[0]
            res = rtb.result_of_entries(entries, 0.5, "difference")
            tool_winner = res["cheapest"]["row"][0] if res.get("cheapest") else None
            out["tool_verified"] = True
            out["tool_winner"] = tool_winner
            out["tool_equal_rows"] = [e["row"][0] for e in res.get("judged", []) if e.get("equal")]
            out["matches_core_scoring"] = (tool_winner == selection_result["winner_model_id"])
    return out


def run_section75_candidate_ladder(
    rows,
    eligible_family_ids,
    family_spec_map,
    folds,
    draw_prob_by_company,
    *,
    tier="tier1",
    ridge_lambda=DEFAULT_RIDGE_LAMBDA,
    max_sets=MAX_SECTION75_CANDIDATE_SETS,
    repo_root=None,
    comparison_name="gate2_section75",
    entity_master_rows=None,
    min_common_companies=15,
    use_time_block_se_floor=None,
    m_distribution="normal",
    feasible_pool_overrides=None,
):
    """Executes the Version 4 Section 7.5 deterministic greedy forward + drop-one candidate-set ladder (<= 200 sets) on strictly identical observed entries & companies.

    Returns both the `cheapest_within_50pct_bound_ladder` winner (G1-19 winner rule) and `strictly_highest_ipw_score` diagnostic, plus fixed 12-decimal cross-verification against `rows_equal_to_best.py`. Pure function.
    """
    np, sp_stats = _require_numpy_scipy()
    elig = sorted(eligible_family_ids)
    if not elig:
        return {"status": "no_eligible_families", "n_sets_evaluated": 0}

    # Restrict strictly to common complete-case rows across ALL eligible families in this scope (zero imputation, identical company set!)
    all_cols = []
    all_log_cols = set()
    col_slices = {}
    cursor = 0
    for fid in elig:
        spec = family_spec_map[fid]
        cols = tuple(spec["columns"])
        col_slices[fid] = (cursor, cursor + len(cols))
        all_cols.extend(cols)
        all_log_cols.update(spec.get("log_columns", ()))
        cursor += len(cols)

    keep_idx, X_full, _ = extract_family_dataset(
        rows, all_cols, log_columns=all_log_cols, level="company", form_mode="primary", tier=tier
    )
    if len(keep_idx) < 10:
        return {"status": "insufficient_common_rows", "n_common_rows": len(keep_idx), "n_sets_evaluated": 0}

    sub_rows = [rows[i] for i in keep_idx]
    m_arr = np.array([float(r["m_direction"]) for r in sub_rows], dtype=np.float64)
    w_arr = np.array([float(r["w_gap"]) for r in sub_rows], dtype=np.float64)
    ent_ids = [r["entity_id"] for r in sub_rows]
    n_common_co = len(set(ent_ids))
    if n_common_co < int(min_common_companies):
        return {
            "status": "insufficient_common_companies_below_floor",
            "n_common_rows": len(sub_rows),
            "n_common_companies": n_common_co,
            "min_common_companies": int(min_common_companies),
            "n_sets_evaluated": 0,
        }
    if entity_master_rows is not None:
        eff_dp = compute_realized_stratum_ipw_weights(
            sorted(set(ent_ids)),
            entity_master_rows,
            side="train_company",
            weight_basis="train",
            feasible_pool_overrides=feasible_pool_overrides,
        )["draw_prob_by_company"]
    else:
        eff_dp = draw_prob_by_company
    # Rebuild folds cleanly on sub_rows matching the exact validation kind
    if folds and folds[0]["fold_id"].startswith("time_block"):
        sub_folds = build_purged_time_block_folds(
            sub_rows,
            tier=tier,
            horizon_months=int(sub_rows[0].get("horizon_months", 1)) if tier == "tier2" else 1,
        )
    else:
        sub_folds = build_company_split_folds(sub_rows)

    if not sub_folds or n_common_co < 2:
        return {"status": "insufficient_companies_or_folds", "n_common_rows": len(keep_idx), "n_sets_evaluated": 0}

    evaluated = {}

    def _eval_subset(fset_tuple):
        key = tuple(sorted(fset_tuple))
        if key in evaluated:
            return evaluated[key]
        if len(evaluated) >= int(max_sets):
            return None
        if not key:
            X_sub = np.zeros((len(sub_rows), 0), dtype=np.float64)
            cost_rank = 0.0
            model_id = "BASELINE_ONLY"
        else:
            parts = [X_full[:, col_slices[f][0]:col_slices[f][1]] for f in key]
            X_sub = np.hstack(parts)
            cost_rank = math.fsum(float(family_spec_map[f]["cost_rank"]) for f in key)
            model_id = "+".join(key)
        ev = evaluate_cv_model_pair(
            X_sub, m_arr, w_arr, ent_ids, sub_folds, eff_dp, ridge_lambda=ridge_lambda, m_distribution=m_distribution
        )
        rec = {
            "model_id": model_id,
            "families": list(key),
            "cost_rank": cost_rank,
            "n_families": len(key),
            "ipw_score": ev["cand_ipw_score"],
            "company_means": ev["cand_company_means"],
            "fold_ipw_scores": ev["cand_fold_ipw_scores"],
            "n_companies": ev["n_companies"],
            "n_entries_scored": ev["n_entries_scored"],
            "m_mae_pct_pts": ev["cand_m_mae_pct_pts"],
            "m_rmse_pct_pts": ev["cand_m_rmse_pct_pts"],
        }
        evaluated[key] = rec
        return rec

    # Step 0: Evaluate baseline and every singleton
    _eval_subset(())
    current = ()
    best_curr = evaluated[()]
    remaining = list(elig)

    # Greedy forward addition
    while remaining and len(evaluated) < int(max_sets):
        cand_best = None
        for fid in list(remaining):
            r = _eval_subset(current + (fid,))
            if r is None:
                break
            if cand_best is None or r["ipw_score"] > cand_best[1]["ipw_score"]:
                cand_best = (fid, r)
        if cand_best is None:
            break
        add_fid, add_rec = cand_best
        current = tuple(sorted(current + (add_fid,)))
        remaining.remove(add_fid)
        if add_rec["ipw_score"] > best_curr["ipw_score"]:
            best_curr = add_rec
        else:
            # Allow evaluating full greedy path up to min(len(elig), 8) then stop
            if len(current) >= min(len(elig), 8):
                break

    # Drop-one pruning around the highest-scoring evaluated set
    peak_key = max(evaluated, key=lambda k: evaluated[k]["ipw_score"])
    if len(peak_key) >= 2:
        for drop_i in range(len(peak_key)):
            pruned = tuple(f for idx_f, f in enumerate(peak_key) if idx_f != drop_i)
            _eval_subset(pruned)

    candidate_records = [evaluated[k] for k in sorted(evaluated)]
    eff_se_floor = (
        any(family_spec_map[f]["level"] == "economy" for f in elig)
        if use_time_block_se_floor is None
        else bool(use_time_block_se_floor)
    )
    sel = select_winner_cheapest_within_50pct_bound(
        candidate_records, eff_dp, z_bound=Z_50PCT_TWO_SIDED, use_time_block_se_floor=eff_se_floor
    )
    rtb_check = cross_verify_with_rows_equal_to_best(sel, comparison_name=comparison_name, repo_root=repo_root)

    return {
        "status": "ok",
        "n_common_rows": len(sub_rows),
        "n_common_companies": sel["n_common_companies"],
        "n_sets_evaluated": len(candidate_records),
        "selection": sel,
        "rows_equal_to_best_verification": rtb_check,
    }


def evaluate_family_battery(
    rows,
    entity_master_rows,
    *,
    tier="tier1",
    horizon_months=1,
    cutoff_month="2018-12",
    primary_family_ids=None,
    master_seed="20261211",
    n1_placebo=DEFAULT_N1_PLACEBO,
    k_max=DEFAULT_K_MAX,
    n_total_override=None,
    delta_min_pct_of_pos_control=0.10,
    delta_min_fallback=0.0043,
    delta_min_floor=0.0,
    min_back_to_back_periods=3,
    fdr_level_text="0.10",
    by_fdr_level_text=None,
    run_section75=True,
    repo_root=None,
    m_distribution="normal",
    n_eff_min=30,
    min_common_companies=15,
    feasible_pool_overrides=None,
):
    """Runs the complete Stage 3 / Stage 5 value-evaluation battery on pre-validated open training rows.

    Executes in strict approved Version 4 order:
      1. Positive control (`positive_control_past_range`: `lag1_w_gap`) — halts if Tier 1 or Tier 2 h=1 fails!
         Computes dynamic `delta_min = 0.10 * positive_control_excess_gain` (G1-24).
      2. Realized partial-batch IPW weights (`train` primary + `frame` check) via `core/scoring.py`.
      3. Negative control (`output_labour`) — warning sign only.
      4. Every pre-registered primary candidate family across BOTH Company-Split CV and Time-Block CV (`G1-20` Opt 3),
         primary + alternate comparable forms (flagging form dependence), decade stability (`2000s` vs `2010s`),
         missingness-flag-only gain, and common-to-all monthly mean for company-level families (Plan Section 7.2).
      5. Exact two-step placebo tests (`k_max = 10`, `N_total >= max(2200, 10 * m_primary - 1)`) + exact rational
         **BH at 10% (PRIMARY)** and **BY at 10% (DIAGNOSTIC)** (`D-03`) + four-state disjoint verdicts.
      6. Per-stratum verdicts + Section 7.4 family classes + Adaptive Grid-Bayes hierarchical pooling (`G1-23`).
      7. Section 7.5 greedy forward + drop-one set selection (`<= 200` sets) verified against `rows_equal_to_best.py`.
    Pure function (aside from reading `rows_equal_to_best.py` if `repo_root` is provided).
    """
    np, sp_stats = _require_numpy_scipy()
    if not rows:
        raise ValueError("No open training rows supplied to evaluate_family_battery")

    # Enforce gated loader contract directly on every input row!
    validate_open_training_request(
        rows,
        feature_columns=(),
        cutoff_month=cutoff_month,
        tier=tier,
        tier1_cutoff_policy="mask_inputs",
        allow_locked_test=False,
        allow_closed_post_cutoff=False,
    )

    m_key = "month" if tier == "tier1" else "buy_month"
    obs_entity_ids = sorted({r["entity_id"] for r in rows})
    ipw_train = compute_realized_stratum_ipw_weights(
        obs_entity_ids, entity_master_rows, side="train_company", weight_basis="train", feasible_pool_overrides=feasible_pool_overrides
    )
    ipw_frame = compute_realized_stratum_ipw_weights(
        obs_entity_ids, entity_master_rows, side="train_company", weight_basis="frame", feasible_pool_overrides=feasible_pool_overrides
    )
    draw_prob_map = ipw_train["draw_prob_by_company"]

    b2b_periods = count_back_to_back_periods([r[m_key] for r in rows], 1 if tier == "tier1" else horizon_months)
    formal_verdict_allowed = b2b_periods >= int(min_back_to_back_periods)

    fam_ids = list(primary_family_ids) if primary_family_ids is not None else [s["family_id"] for s in CANDIDATE_FAMILY_SPECS]
    m_primary = len(fam_ids)
    q_bh_frac = Fraction(str(fdr_level_text))
    by_fdr_eff = str(by_fdr_level_text) if by_fdr_level_text is not None else str(fdr_level_text)
    fdr_copy_mult = max(1, math.ceil(Fraction(1) / q_bh_frac))
    n_total_placebo = int(n_total_override) if n_total_override is not None else max(DEFAULT_MIN_N_TOTAL_PLACEBO, fdr_copy_mult * m_primary - 1)

    def _evaluate_one_spec(spec, form_mode="primary", use_monthly_mean=False, subset_rows=None, stream_suffix=""):
        src_rows = rows if subset_rows is None else subset_rows
        keep_idx, X_mat, miss_ind = extract_family_dataset(
            src_rows,
            spec["columns"],
            log_columns=spec.get("log_columns", ()),
            level=spec["level"],
            form_mode=form_mode,
            tier=tier,
        )
        if len(keep_idx) < 12:
            return {"status": "insufficient_observed_rows", "n_rows": len(keep_idx), "n_companies": 0}
        sub = [src_rows[i] for i in keep_idx]
        if use_monthly_mean:
            X_mat = build_company_monthly_mean_matrix(src_rows, keep_idx, X_mat, tier=tier)
        eff_level = "economy" if use_monthly_mean else spec["level"]
        m_v = np.array([float(r["m_direction"]) for r in sub], dtype=np.float64)
        w_v = np.array([float(r["w_gap"]) for r in sub], dtype=np.float64)
        e_ids = [r["entity_id"] for r in sub]
        s_ids = [r["sampling_stratum_id"] for r in sub]
        eco_ids = [r.get("home_economy_iso2", "US") for r in sub]
        m_strs = [r[m_key] for r in sub]

        if len(set(e_ids)) < 3:
            return {"status": "insufficient_companies", "n_rows": len(sub), "n_companies": len(set(e_ids))}

        # Compute realized IPW weights strictly over observed companies of this family
        sub_ipw = compute_realized_stratum_ipw_weights(
            sorted(set(e_ids)),
            entity_master_rows,
            side="train_company",
            weight_basis="train",
            feasible_pool_overrides=feasible_pool_overrides,
        )
        sub_dp = sub_ipw["draw_prob_by_company"]

        co_folds = build_company_split_folds(sub)
        tb_folds = build_purged_time_block_folds(sub, tier=tier, horizon_months=(1 if tier == "tier1" else horizon_months))

        co_res = evaluate_cv_model_pair(X_mat, m_v, w_v, e_ids, co_folds, sub_dp, m_distribution=m_distribution) if co_folds else None
        tb_res = evaluate_cv_model_pair(X_mat, m_v, w_v, e_ids, tb_folds, sub_dp, m_distribution=m_distribution) if tb_folds else None

        # Decide primary validation mode per G1-20 Option 3(a):
        # Economy-level -> Time-Block decides in BOTH Tier 1 and Tier 2;
        # Company/entry-level -> Company-Split in Tier 1, Time-Block in Tier 2 (falling back cleanly if folds absent).
        if eff_level == "economy" or tier == "tier2":
            deciding_mode = "time_block" if tb_res is not None else "company_split"
        else:
            deciding_mode = "company_split" if co_res is not None else "time_block"

        dec_res = tb_res if deciding_mode == "time_block" else co_res
        dec_folds = tb_folds if deciding_mode == "time_block" else co_folds

        # Two-step placebo test on the deciding validation mode
        stream_id = f"eval|{cutoff_month}|{tier}|h{horizon_months}|{spec['family_id']}|{form_mode}|{deciding_mode}|{stream_suffix}"
        pl = run_two_step_placebo_test(
            X_mat,
            m_v,
            w_v,
            e_ids,
            s_ids,
            eco_ids,
            m_strs,
            dec_folds,
            sub_dp,
            dec_res["gain_ipw"],
            dec_res["base_ipw_score"],
            level=eff_level,
            master_seed=master_seed,
            stream_name=stream_id,
            n1=n1_placebo,
            k_max=k_max,
            n_total=n_total_placebo,
            m_distribution=m_distribution,
            fixed_m_dfs_by_fold=dec_res.get("fold_m_dfs"),
        )

        # Widest-of-three-spreads SE rule (Plan Section 0.3 line 152 & 180)
        spreads = [pl["placebo_sd"]]
        if dec_res["se_company_ipw"] is not None and math.isfinite(dec_res["se_company_ipw"]):
            spreads.append(dec_res["se_company_ipw"])
        if eff_level == "economy" or int(horizon_months) >= 12:
            if tb_res is not None and tb_res["se_fold_block"] is not None and math.isfinite(tb_res["se_fold_block"]):
                spreads.append(tb_res["se_fold_block"])
        se_eff = max(spreads) if spreads else 1e-6

        # Decade temporal stability diagnostic (2000s, 2010s_pre_covid, and 2019_2022 when cutoff >= 2022-12, Plan Sec 7.2)
        decade_specs = [("2000s", "2000-01", "2009-12"), ("2010s_pre_covid", "2010-01", "2018-12")]
        if str(cutoff_month) >= "2022-12":
            decade_specs.append(("2019_2022", "2019-01", "2022-12"))
        use_purged_folds = (eff_level == "economy") or (deciding_mode == "time_block")
        eff_h = 1 if tier == "tier1" else horizon_months
        decade_gains = {}
        if form_mode == "primary" and subset_rows is None and not use_monthly_mean:
            for dec_lbl, lo_m, hi_m in decade_specs:
                d_idxs = [i for i, ms in enumerate(m_strs) if lo_m <= ms <= hi_m]
                if len(d_idxs) >= 20 and len({e_ids[i] for i in d_idxs}) >= 3:
                    d_sub = [sub[i] for i in d_idxs]
                    d_folds = build_purged_time_block_folds(d_sub, tier=tier, horizon_months=eff_h) if use_purged_folds else build_company_split_folds(d_sub)
                    if not d_folds and not use_purged_folds:
                        d_folds = []
                    elif not d_folds and eff_level != "economy":
                        d_folds = build_company_split_folds(d_sub)
                    if d_folds:
                        d_dp = compute_realized_stratum_ipw_weights(
                            sorted({e_ids[i] for i in d_idxs}),
                            entity_master_rows,
                            side="train_company",
                            feasible_pool_overrides=feasible_pool_overrides,
                        )["draw_prob_by_company"]
                        try:
                            d_ev = evaluate_cv_model_pair(
                                X_mat[d_idxs], m_v[d_idxs], w_v[d_idxs], [e_ids[i] for i in d_idxs], d_folds, d_dp, m_distribution=m_distribution
                            )
                            decade_gains[dec_lbl] = {"gain_ipw": d_ev["gain_ipw"], "n_rows": len(d_idxs), "n_companies": d_ev["n_companies"]}
                        except ValueError:
                            pass

        # Missingness-flag-only diagnostic across all rows (Plan Sec 7.2 line 487)
        miss_diag_gain = None
        if form_mode == "primary" and subset_rows is None and not use_monthly_mean:
            n_miss = int(np.sum(miss_ind > 0.5))
            if 5 <= n_miss <= (len(src_rows) - 5):
                all_m = np.array([float(r["m_direction"]) for r in src_rows], dtype=np.float64)
                all_w = np.array([float(r["w_gap"]) for r in src_rows], dtype=np.float64)
                all_e = [r["entity_id"] for r in src_rows]
                all_folds = build_purged_time_block_folds(src_rows, tier=tier, horizon_months=eff_h) if use_purged_folds else build_company_split_folds(src_rows)
                if not all_folds and eff_level != "economy":
                    all_folds = build_company_split_folds(src_rows)
                if all_folds:
                    try:
                        m_ev = evaluate_cv_model_pair(miss_ind, all_m, all_w, all_e, all_folds, draw_prob_map, m_distribution=m_distribution)
                        miss_diag_gain = m_ev["gain_ipw"]
                    except ValueError:
                        pass

        return {
            "status": "ok",
            "family_id": spec["family_id"],
            "level": eff_level,
            "form_mode": form_mode,
            "deciding_validation_mode": deciding_mode,
            "n_rows": len(sub),
            "n_companies": dec_res["n_companies"],
            "n_eff_kish": dec_res["n_eff_kish"],
            "covered_strata": sub_ipw["covered_strata"],
            "scope_statement": sub_ipw["scope_statement"],
            "gain_deciding_ipw": dec_res["gain_ipw"],
            "gain_deciding_equal_co": dec_res["gain_equal_company"],
            "gain_m_ipw": dec_res["gain_m_ipw"],
            "gain_w_ipw": dec_res["gain_w_ipw"],
            "company_split_gain_ipw": co_res["gain_ipw"] if co_res else None,
            "time_block_gain_ipw": tb_res["gain_ipw"] if tb_res else None,
            "se_company_ipw": dec_res["se_company_ipw"],
            "se_time_block": tb_res["se_fold_block"] if tb_res else None,
            "se_placebo": pl["placebo_sd"],
            "se_effective": se_eff,
            "placebo": pl,
            "excess_gain": dec_res["gain_ipw"] - pl["placebo_centre"],
            "m_mae_pct_pts": dec_res["cand_m_mae_pct_pts"],
            "m_rmse_pct_pts": dec_res["cand_m_rmse_pct_pts"],
            "w_mae_pct_pts": dec_res["cand_w_mae_pct_pts"],
            "w_rmse_pct_pts": dec_res["cand_w_rmse_pct_pts"],
            "decade_stability": decade_gains,
            "missingness_flag_only_gain": miss_diag_gain,
        }

    # 1. MANDATORY POSITIVE CONTROL CHECK (Plan Section 7.2 line 485)
    pos_spec = CONTROL_FAMILY_SPECS["positive_control_past_range"]
    pos_res = _evaluate_one_spec(pos_spec, form_mode="primary", stream_suffix="pos_ctrl")
    pos_mandatory = (tier == "tier1") or (int(horizon_months) == 1)
    pos_passed = (
        pos_res.get("status") == "ok"
        and pos_res["gain_deciding_ipw"] > pos_res["placebo"]["noise_floor_95"]
        and pos_res["excess_gain"] > 0.0
    )
    if pos_mandatory and not pos_passed:
        return {
            "status": "HALTED_POSITIVE_CONTROL_FAILED",
            "tier": tier,
            "horizon_months": int(horizon_months),
            "cutoff_month": cutoff_month,
            "positive_control": pos_res,
            "reason": "Positive control (lag1_w_gap) failed to clear its 95th-percentile placebo noise floor on Tier 1 or Tier 2 h=1 (Plan Section 7.2 mandatory halt).",
        }

    # Compute dynamic G1-24 delta_min = max(delta_min_floor, pct * positive control excess gain)
    d_floor = float(delta_min_floor)
    pct_int = int(round(delta_min_pct_of_pos_control * 100))
    if pos_res.get("status") == "ok" and pos_res["excess_gain"] > 0.0:
        pct_val = float(delta_min_pct_of_pos_control) * float(pos_res["excess_gain"])
        delta_min = max(d_floor, pct_val)
        delta_min_source = (
            f"max_of_{d_floor:.4g}_and_{pct_int}pct_of_positive_control_excess_gain"
            if d_floor > 0.0
            else f"{pct_int}pct_of_positive_control_excess_gain"
        )
    else:
        delta_min = max(d_floor, float(delta_min_fallback))
        delta_min_source = (
            f"max_of_{d_floor:.4g}_and_fallback_reference_{float(delta_min_fallback):.4g}"
            if d_floor > 0.0
            else "fallback_reference_0.0043"
        )

    # 2. NEGATIVE CONTROLS (warning sign ONLY, never a placebo)
    neg_results = {}
    for neg_id in ("output_labour", "output_labour_us_monthly"):
        neg_results[neg_id] = _evaluate_one_spec(CONTROL_FAMILY_SPECS[neg_id], form_mode="primary", stream_suffix="neg_ctrl")

    # 3. PRIMARY CANDIDATE FAMILIES (primary + alternate form + company monthly mean)
    primary_results = {}
    alt_results = {}
    monthly_mean_results = {}
    exceedances_primary = {}
    n_copies_primary = {}

    for fid in fam_ids:
        spec = CANDIDATE_SPEC_BY_ID[fid]
        res_p = _evaluate_one_spec(spec, form_mode="primary", stream_suffix="primary")
        primary_results[fid] = res_p
        if res_p.get("status") == "ok":
            exceedances_primary[fid] = res_p["placebo"]["exceedances_b"]
            n_copies_primary[fid] = res_p["placebo"]["n_copies_used"]
        # Alternate comparable form (Plan Sec 7.2 line 487)
        alt_results[fid] = _evaluate_one_spec(spec, form_mode="alternate", stream_suffix="alternate")
        # Company-level common-to-all monthly mean tested as economy-level series (Plan Sec 7.2 line 484)
        if spec["level"] == "company":
            monthly_mean_results[fid] = _evaluate_one_spec(spec, form_mode="primary", use_monthly_mean=True, stream_suffix="co_monthly_mean")

    # 4. EXACT RATIONAL BH (PRIMARY) & BY (DIAGNOSTIC) AT LOCKED FDR (LOCKED D-03 / D6!)
    if exceedances_primary:
        bh_primary = evaluate_bh_fdr_exact(
            exceedances_primary, n_copies_primary, fdr_level_text=fdr_level_text, dependence_mode="bh"
        )
        by_diagnostic = evaluate_bh_fdr_exact(
            exceedances_primary, n_copies_primary, fdr_level_text=by_fdr_eff, dependence_mode="by"
        )
        bh_rej_set = set(bh_primary["rejected_test_ids"])
        by_rej_set = set(by_diagnostic["rejected_test_ids"])
    else:
        bh_primary = None
        by_diagnostic = None
        bh_rej_set = set()
        by_rej_set = set()

    # Negative-control warning check
    neg_warnings = []
    for neg_id, nres in neg_results.items():
        if nres.get("status") == "ok" and nres["gain_deciding_ipw"] > nres["placebo"]["noise_floor_95"]:
            neg_warnings.append(f"NEGATIVE_CONTROL_WARNING:{neg_id}_exceeded_95pct_noise_floor")

    # Assign four-state verdicts (BH primary + BY diagnostic) & check form dependence
    verdict_table = {}
    for fid in fam_ids:
        res_p = primary_results[fid]
        if res_p.get("status") != "ok":
            verdict_table[fid] = {"status": res_p.get("status"), "verdict_bh_primary": "not_evaluated", "verdict_by_diagnostic": "not_evaluated"}
            continue
        v_bh = assign_four_state_verdict(
            res_p["gain_deciding_ipw"],
            res_p["placebo"]["placebo_centre"],
            res_p["placebo"]["noise_floor_95"],
            res_p["se_effective"],
            delta_min,
            passes_fdr=(fid in bh_rej_set),
        )
        v_by = assign_four_state_verdict(
            res_p["gain_deciding_ipw"],
            res_p["placebo"]["placebo_centre"],
            res_p["placebo"]["noise_floor_95"],
            res_p["se_effective"],
            delta_min,
            passes_fdr=(fid in by_rej_set),
        )
        # Check alternate form agreement
        alt_r = alt_results.get(fid, {})
        form_dependent = False
        alt_verdict_label = "not_evaluated"
        if alt_r.get("status") == "ok":
            alt_passes_p = exact_placebo_p_le(
                alt_r["placebo"]["exceedances_b"],
                alt_r["placebo"]["n_copies_used"],
                1,
                fdr_copy_mult * max(1, len(exceedances_primary)),
            )
            v_alt = assign_four_state_verdict(
                alt_r["gain_deciding_ipw"],
                alt_r["placebo"]["placebo_centre"],
                alt_r["placebo"]["noise_floor_95"],
                alt_r["se_effective"],
                delta_min,
                passes_fdr=alt_passes_p,
            )
            alt_raw_verdict = v_alt["verdict"]
            form_dependent = (alt_raw_verdict != v_bh["verdict"])
            alt_verdict_label = "Exploratory signal (unadjusted)" if alt_raw_verdict == "Gain shown" else alt_raw_verdict

        # Per-stratum verdicts & hierarchical pooling (for strata with >= 5 companies; >= 30 flagged as meets_n_min)
        spec = CANDIDATE_SPEC_BY_ID[fid]
        by_stratum_rows = {}
        for r in rows:
            by_stratum_rows.setdefault(r["sampling_stratum_id"], []).append(r)

        stratum_verdicts = []
        pool_inputs_all = []
        pool_inputs_ge30 = []
        vc_verdict = "not_evaluated"
        for sid in sorted(by_stratum_rows):
            s_rows = by_stratum_rows[sid]
            n_co_s = len({r["entity_id"] for r in s_rows})
            if n_co_s < 5:
                continue
            s_eval = _evaluate_one_spec(spec, form_mode="primary", subset_rows=s_rows, stream_suffix=f"stratum_{sid[:8]}")
            if s_eval.get("status") != "ok":
                continue
            s_clears_floor = s_eval["gain_deciding_ipw"] > s_eval["placebo"]["noise_floor_95"]
            s_clears_p = exact_placebo_p_le(
                s_eval["placebo"]["exceedances_b"],
                s_eval["placebo"]["n_copies_used"],
                1,
                20,
            )
            sv = assign_four_state_verdict(
                s_eval["gain_deciding_ipw"],
                s_eval["placebo"]["placebo_centre"],
                s_eval["placebo"]["noise_floor_95"],
                s_eval["se_effective"],
                delta_min,
                passes_fdr=(s_clears_floor and s_clears_p),
            )
            s_label = "Exploratory signal (unadjusted)" if sv["verdict"] == "Gain shown" else sv["verdict"]
            s_rec = {
                "stratum_id": sid,
                "n_companies": s_eval["n_companies"],
                "meets_n_min_30": s_eval["n_companies"] >= 30,
                "excess_gain": sv["excess_gain"],
                "se_effective": s_eval["se_effective"],
                "verdict": s_label,
                "exploratory_unadjusted_signal": (sv["verdict"] == "Gain shown"),
            }
            stratum_verdicts.append(s_rec)
            pool_inputs_all.append({"stratum_id": sid, "theta_hat": sv["excess_gain"], "se": s_eval["se_effective"]})
            if s_eval["n_companies"] >= 30:
                pool_inputs_ge30.append({"stratum_id": sid, "theta_hat": sv["excess_gain"], "se": s_eval["se_effective"]})
            if sid == "S00_very_complete":
                vc_verdict = s_label

        pooling_ge30 = compute_adaptive_grid_bayes_pooling(pool_inputs_ge30, delta_min=delta_min) if len(pool_inputs_ge30) >= 2 else {"status": "fewer_than_2_strata_ge30", "n_strata": len(pool_inputs_ge30)}
        pooling_all_obs = compute_adaptive_grid_bayes_pooling(pool_inputs_all, delta_min=delta_min) if len(pool_inputs_all) >= 2 else {"status": "fewer_than_2_strata_obs", "n_strata": len(pool_inputs_all)}
        fam_class = classify_family_across_strata(vc_verdict, v_bh["verdict"], stratum_verdicts)

        verdict_table[fid] = {
            "status": "ok",
            "n_eff_kish": res_p["n_eff_kish"],
            "n_eff_min": int(n_eff_min),
            "meets_n_eff_min": res_p["n_eff_kish"] >= float(n_eff_min),
            "frame_establishment_status": "established_for_frame" if res_p["n_eff_kish"] >= float(n_eff_min) else "not established for the frame",
            "formal_verdict_allowed": formal_verdict_allowed,
            "descriptive_tag": "" if formal_verdict_allowed else f"descriptive_only_below_{min_back_to_back_periods}_back_to_back_periods",
            "verdict_bh_primary": v_bh["verdict"] if formal_verdict_allowed else f"DESCRIPTIVE_ONLY ({v_bh['verdict']})",
            "verdict_by_diagnostic": v_by["verdict"] if formal_verdict_allowed else f"DESCRIPTIVE_ONLY ({v_by['verdict']})",
            "bh_by_disagree": v_bh["verdict"] != v_by["verdict"],
            "vc_verdict": vc_verdict,
            "family_class_section74": fam_class,
            "form_dependent": form_dependent,
            "alternate_form_verdict": alt_verdict_label,
            "excess_gain": v_bh["excess_gain"],
            "lower_90_bound": v_bh["lower_90_bound"],
            "upper_90_bound": v_bh["upper_90_bound"],
            "se_effective": res_p["se_effective"],
            "stratum_verdicts": stratum_verdicts,
            "pooling_strata_ge30": pooling_ge30,
            "pooling_all_observed_strata_sensitivity": pooling_all_obs,
        }

    # 5. SECTION 7.5 CANDIDATE-SET SELECTION (greedy forward + drop-one <= 200 sets)
    section75_results = {}
    if run_section75:
        tb_all = build_purged_time_block_folds(rows, tier=tier, horizon_months=(1 if tier == "tier1" else horizon_months))
        co_all = build_company_split_folds(rows)
        # Global cross-market scope (families present across TW + US)
        global_fams = [f for f in fam_ids if primary_results.get(f, {}).get("n_companies", 0) >= 50]
        if global_fams:
            has_econ = any(CANDIDATE_SPEC_BY_ID[f]["level"] == "economy" for f in global_fams)
            use_folds = tb_all if (has_econ or tier == "tier2") else co_all
            section75_results["global_tw_us_scope"] = run_section75_candidate_ladder(
                rows,
                global_fams,
                CANDIDATE_SPEC_BY_ID,
                use_folds,
                draw_prob_map,
                tier=tier,
                repo_root=repo_root,
                comparison_name=f"{tier}_h{horizon_months}_global",
                entity_master_rows=entity_master_rows,
                min_common_companies=min_common_companies,
                m_distribution=m_distribution,
                feasible_pool_overrides=feasible_pool_overrides,
            )
        # US / SEC-covered scope (all testable families with >= 10 companies)
        us_fams = [f for f in fam_ids if primary_results.get(f, {}).get("n_companies", 0) >= 10]
        if us_fams:
            has_econ = any(CANDIDATE_SPEC_BY_ID[f]["level"] == "economy" for f in us_fams)
            use_folds = tb_all if (has_econ or tier == "tier2") else co_all
            section75_results["us_sec_covered_scope"] = run_section75_candidate_ladder(
                rows,
                us_fams,
                CANDIDATE_SPEC_BY_ID,
                use_folds,
                draw_prob_map,
                tier=tier,
                repo_root=repo_root,
                comparison_name=f"{tier}_h{horizon_months}_us_sec",
                entity_master_rows=entity_master_rows,
                min_common_companies=min_common_companies,
                m_distribution=m_distribution,
                feasible_pool_overrides=feasible_pool_overrides,
            )

    model_story_label = (
        "Option 2A Student-t(m) + independent Hurdle-LogNormal(w) [G1-10 + D-05 Option A, natural log ln]"
        if m_distribution == "student_t"
        else "Gaussian(m) + Hurdle-LogNormal(w) [D-05 Option A, natural log ln]"
    )
    bh_pct_lbl = int(round(float(Fraction(str(fdr_level_text)) * 100)))
    by_pct_lbl = int(round(float(Fraction(by_fdr_eff) * 100)))
    return {
        "status": "ok",
        "tier": tier,
        "horizon_months": int(horizon_months),
        "cutoff_month": cutoff_month,
        "m_distribution": m_distribution,
        "model_story": model_story_label,
        "primary_fdr_rule": f"BH_{bh_pct_lbl}pct_exact_Fraction [D-03 primary]; BY_{by_pct_lbl}pct_exact_Fraction [D-03 diagnostic]",
        "winner_selection_rule": "cheapest_within_50pct_bound_ladder (z=0.67448975) [D-04 / G1-19]",
        "m_primary": m_primary,
        "primary_family_ids": fam_ids,
        "uncollected_stage2_families": list(UNCOLLECTED_STAGE2_FAMILIES),
        "n_total_placebo_target": n_total_placebo,
        "k_max": int(k_max),
        "back_to_back_periods": b2b_periods,
        "formal_verdict_allowed": formal_verdict_allowed,
        "delta_min": delta_min,
        "delta_min_source": delta_min_source,
        "delta_min_reference_0043": float(delta_min_fallback),
        "s05_feasible_pool_override_active": bool(feasible_pool_overrides),
        "feasible_pool_overrides": feasible_pool_overrides,
        "ipw_train_scope": {k: v for k, v in ipw_train.items() if k not in ("draw_prob_by_company", "ipw_weight_by_company")},
        "ipw_frame_scope_check": {k: v for k, v in ipw_frame.items() if k not in ("draw_prob_by_company", "ipw_weight_by_company")},
        "positive_control": pos_res,
        "positive_control_passed": pos_passed,
        "negative_controls": neg_results,
        "negative_control_warnings": neg_warnings,
        "bh_primary_summary": bh_primary,
        "by_diagnostic_summary": by_diagnostic,
        "primary_family_details": primary_results,
        "alternate_form_details": alt_results,
        "company_monthly_mean_details": monthly_mean_results,
        "verdict_table": verdict_table,
        "section75_selection": section75_results,
    }


def _load_open_q1_rows_from_aligned_tsv(tsv_path, *, tier="tier1", cutoff_month="2018-12", horizon_months=1):
    """Streams an aligned_base TSV strictly keeping open training rows for `(tier, cutoff_month, horizon_months)`, raising ValueError on unknown tier/cutoff, masking Tier 1 post-cutoff inputs per G1-13 while preserving remaining unmasked `input_period_end` for lock validation, and reporting exact G1-12 delisting shares. Pure given file."""
    if tier not in ("tier1", "tier2"):
        raise ValueError(f"Unsupported tier: {tier!r}; must be 'tier1' or 'tier2'")
    cm = str(cutoff_month)
    if cm not in ("2018-12", "2022-12"):
        raise ValueError(f"Unsupported cutoff_month: {cutoff_month!r}; must be '2018-12' or '2022-12'")
    is_t1 = (tier == "tier1")
    role_col = "cutoff_2018_role" if (is_t1 and cm == "2018-12") else (
        "cutoff_2022_role" if is_t1 else (
            "cutoff_2018_pair_role" if cm == "2018-12" else "cutoff_2022_pair_role"
        )
    )
    ok_role = "in_cutoff_train_months" if is_t1 else "in_cutoff_train_pair"
    macro_mask_col = "macro_tier1_masked_2018" if cm == "2018-12" else "macro_tier1_masked_2022"
    fund_mask_col = "fund_tier1_masked_2018" if cm == "2018-12" else "fund_tier1_masked_2022"

    rows = []
    status_counts = {}
    with open(tsv_path, encoding="utf-8", newline="") as fh:
        for raw in csv.DictReader(fh, delimiter="\t"):
            if raw.get("side") != "train_company":
                raise LockViolationError(f"Non-train row {raw.get('entity_id')} found in {tsv_path.name}")
            if raw.get(role_col) != ok_role:
                continue
            if not is_t1 and int(raw.get("horizon_months", "0")) != int(horizon_months):
                continue
            tstat = raw.get("target_status", "")
            status_counts[tstat] = status_counts.get(tstat, 0) + 1
            if tstat != "observed_full_month":
                continue
            row = dict(raw)
            # Adapt row keys to core/locks.py validate_open_training_request contract
            if not is_t1:
                row["month"] = row["buy_month"]
                m_end = row.get("macro_input_period_end", "")
                f_end = row.get("fund_input_period_end", "")
                row["input_period_end"] = max([x for x in (m_end, f_end) if x], default="")
            else:
                row = apply_tier1_cutoff_mask(row, cm)
                m_masked = (row.get(macro_mask_col) == "period_ends_after_cutoff")
                f_masked = (row.get(fund_mask_col) == "period_ends_after_cutoff")
                row["macro_status_flag"] = "period_ends_after_cutoff" if m_masked else "unmasked"
                row["fund_status_flag"] = "period_ends_after_cutoff" if f_masked else "unmasked"
                unmasked_m_end = "" if m_masked else row.get("macro_input_period_end", "")
                unmasked_f_end = "" if f_masked else row.get("fund_input_period_end", "")
                row["input_period_end"] = max([x for x in (unmasked_m_end, unmasked_f_end) if x], default="")
                row["status_flag"] = "period_ends_after_cutoff" if not row["input_period_end"] else "partial_unmasked_active"
            rows.append(row)

    total_in_scope = sum(status_counts.values())
    delisted_n = status_counts.get("target_delisted_during_hold", 0)
    meta = {
        "total_in_cutoff_rows": total_in_scope,
        "observed_full_month_rows": len(rows),
        "target_status_counts": status_counts,
        "delisted_during_hold_count": delisted_n,
        "delisted_during_hold_share": (delisted_n / total_in_scope) if total_in_scope > 0 else 0.0,
    }
    return rows, meta


def run_evaluate_value(paths, config, argv, confirm_fn=None):
    """Stage 3 / Stage 5 `evaluate-value` CLI handler: enforces frozen Gate 1 config, D-02 `m_primary` pre-registration lock, retain-by-default, gated open-training access, and zero individual price printing."""
    eff_config = dict(config)
    g4_ref_sha = str(config.get("gate1_parameters_v4_sha256") or "").strip()
    g3_ref_sha = str(config.get("gate1_parameters_v3_sha256") or "").strip()
    g2_ref_sha = str(config.get("gate1_parameters_v2_sha256") or "").strip()
    g1_ref_sha = str(config.get("gate1_parameters_v1_sha256") or "").strip()
    cfg_file_raw = str(config.get("_config_file") or "").strip()
    direct_lock_file = (
        cfg_file_raw
        and Path(cfg_file_raw).is_file()
        and Path(cfg_file_raw).name in (
            "gate1_parameters_v1.json",
            "gate1_parameters_v2.json",
            "gate1_parameters_v3.json",
            "gate1_parameters_v4.json",
        )
    )
    if direct_lock_file:
        base_g1_path = Path(cfg_file_raw)
        expected_g1_sha = ""
    elif g4_ref_sha:
        base_g1_path = paths["pipeline_dir"] / "gate1_parameters_v4.json"
        expected_g1_sha = g4_ref_sha
    elif g3_ref_sha:
        base_g1_path = paths["pipeline_dir"] / "gate1_parameters_v3.json"
        expected_g1_sha = g3_ref_sha
    elif g2_ref_sha:
        base_g1_path = paths["pipeline_dir"] / "gate1_parameters_v2.json"
        expected_g1_sha = g2_ref_sha
    elif g1_ref_sha:
        base_g1_path = paths["pipeline_dir"] / "gate1_parameters_v1.json"
        expected_g1_sha = g1_ref_sha
    else:
        if (paths["pipeline_dir"] / "gate1_parameters_v4.json").is_file():
            base_g1_path = paths["pipeline_dir"] / "gate1_parameters_v4.json"
        elif (paths["pipeline_dir"] / "gate1_parameters_v3.json").is_file():
            base_g1_path = paths["pipeline_dir"] / "gate1_parameters_v3.json"
        elif (paths["pipeline_dir"] / "gate1_parameters_v2.json").is_file():
            base_g1_path = paths["pipeline_dir"] / "gate1_parameters_v2.json"
        else:
            base_g1_path = paths["pipeline_dir"] / "gate1_parameters_v1.json"
        expected_g1_sha = ""

    if expected_g1_sha:
        if not base_g1_path.is_file():
            print(f"refused\tMissing referenced frozen lock file: {base_g1_path.name}")
            return 2
        actual_sha = sha256_file(base_g1_path)
        if actual_sha != expected_g1_sha:
            print(f"refused\t{base_g1_path.name} SHA-256 mismatch: expected {expected_g1_sha}, got {actual_sha}")
            return 2
        g1_doc = json.loads(base_g1_path.read_text(encoding="utf-8"))
        try:
            eff_config = merge_frozen_gate1_with_addon_config(g1_doc, config)
        except LockViolationError as exc:
            print(f"refused\t{exc}")
            return 2
    elif config.get("decisions") or config.get("frozen"):
        if not base_g1_path.is_file():
            print(f"refused\tMissing canonical frozen Gate 1 lock file: {base_g1_path.name}")
            return 2
        g1_doc = json.loads(base_g1_path.read_text(encoding="utf-8"))
        try:
            eff_config = merge_frozen_gate1_with_addon_config(g1_doc, config)
        except LockViolationError as exc:
            print(f"refused\t{exc}")
            return 2
    err = _check_gate1_config_present(eff_config)
    config = eff_config
    stage_tag = str(config.get("stage") or "stage3").strip().lower()
    if stage_tag not in ("stage3", "stage5"):
        stage_tag = "stage3"

    # Extract explicit D-02 pre-registered test specification (required before real-data scoring!)
    pre_reg = config.get("d02_preregistration") or config.get("decisions", {}).get("D-02_preregistration")
    if config.get("dry_run", False):
        print("segment\tevaluate-value\tmode\tdry-run")
        print(f"stage\t{stage_tag}")
        print(f"config_status\t{'valid_frozen_gate1' if not err else err}")
        print(f"d02_preregistration_present\t{'yes' if pre_reg else 'no_must_lock_D02_m_primary_before_real_run'}")
        print(f"available_candidate_families\t{','.join(s['family_id'] for s in CANDIDATE_FAMILY_SPECS)}")
        print(f"uncollected_stage2_families\t{','.join(UNCOLLECTED_STAGE2_FAMILIES)}")
        print(f"planned_output\tprocessed/{stage_tag}_eval/evaluate_value_report.json")
        print("requests_sent\t0")
        return 0

    if err:
        print(f"refused\tevaluate-value cannot run: {err}")
        return 2

    if not pre_reg or not isinstance(pre_reg, dict) or not pre_reg.get("primary_tests"):
        print(
            "refused\tevaluate-value requires locked Decision D-02 pre-registration (`d02_preregistration.primary_tests`) "
            "before scoring real open training data so BH/BY denominators and placebo copy counts N_total >= max(2200, 10*m_primary - 1) are fixed with zero peeking."
        )
        return 2

    # Ensure scientific stack is available (Python 3.14.X + numpy + scipy)
    try:
        _require_numpy_scipy()
    except RuntimeError as exc:
        print(f"refused\t{exc}")
        return 2

    entity_master_path = paths["processed_dir"] / "locks" / "entity_master_v1.tsv"
    aligned_dir = paths["processed_dir"] / "aligned_base"
    tier1_path = aligned_dir / "aligned_tier1_train.tsv"
    tier2_path = aligned_dir / "aligned_tier2_train.tsv"
    for req_p in (entity_master_path, tier1_path, tier2_path):
        if not req_p.is_file():
            print(f"refused\tMissing prerequisite file: {req_p.name}")
            return 2

    out_dir = paths["processed_dir"] / f"{stage_tag}_eval"
    report_path = out_dir / "evaluate_value_report.json"
    verdict_tsv_path = out_dir / "evaluate_value_verdicts.tsv"
    out_targets = [report_path, verdict_tsv_path]

    actions = decide_batch_overwrite_action(
        out_targets,
        overwrite=bool(config.get("overwrite", False)),
        overwrite_mode=str(config.get("overwrite_mode", "confirm")),
        confirm_fn=confirm_fn,
        repo_root=paths["repo_root"],
    )
    if all(actions[p] == "retain" for p in out_targets):
        print(format_safe_aggregate_summary({
            "segment": "evaluate-value",
            "stage": stage_tag,
            "status": "retained_existing",
            "outputs_retained": len(out_targets),
            "requests_sent": 0,
        }))
        return 0

    with open(entity_master_path, encoding="utf-8", newline="") as fh:
        entity_master_rows = list(csv.DictReader(fh, delimiter="\t"))

    cutoff_month = str(pre_reg.get("cutoff_month", "2018-12"))
    if cutoff_month != "2018-12":
        # G1-17 guard: 2019-2022 remains strictly closed until pre-COVID selection finishes and opening_ledger authorizes it!
        ledger_path = paths["processed_dir"] / "locks" / "opening_ledger.tsv"
        ledger_text = ledger_path.read_text(encoding="utf-8") if ledger_path.is_file() else ""
        if "OPEN_2019_2022" not in ledger_text:
            print(f"refused\tCutoff {cutoff_month} requires explicit OPEN_2019_2022 authorization in opening_ledger.tsv (G1-17).")
            return 2

    decisions_map = config.get("decisions", {})
    master_seed = str(decisions_map.get("G1-05_locked_split", {}).get("master_seed") or config.get("seed", "20261211"))
    g1_03 = decisions_map.get("G1-03_frame_definition", {})
    g1_10 = decisions_map.get("G1-10_baseline_model_and_modularity", {})
    g1_22 = decisions_map.get("G1-22_placebo_protocol", {})
    g1_23 = decisions_map.get("G1-23_unsampled_stratum_prior", {})
    g1_24 = decisions_map.get("G1-24_thresholds_and_tolerances", {})
    m_dist = str(g1_10.get("m_distribution", "normal")).strip() or "normal"
    s05_override_raw = g1_03.get("s05_feasible_pool_override")
    feasible_pool_overrides = s05_override_raw if isinstance(s05_override_raw, dict) else None
    g1_23_bar = float(g1_23.get("coverage_bar", 0.88))
    g1_23_draws = int(g1_23.get("draws", 40_000))
    n_eff_min = int(g1_24.get("n_eff_min", 30))
    min_common_cos = int(g1_24.get("section75_min_common_companies", 15))
    k_max = int(g1_22.get("k_max", DEFAULT_K_MAX))
    min_b2b = int(g1_24.get("min_back_to_back_periods", 3))
    fdr_text = f"{float(g1_24.get('bh_fdr', 0.10)):.2f}"
    by_fdr_text = f"{float(g1_24.get('by_fdr_diagnostic', g1_24.get('bh_fdr', 0.10))):.2f}"
    delta_min_pct = float(g1_24.get("delta_min_pct_of_pos_control", 0.10))
    delta_min_fallback_val = float(g1_24.get("delta_min_fallback", 0.0043))
    delta_min_floor_val = float(g1_24.get("delta_min_floor", 0.0))
    fdr_copy_mult = max(1, math.ceil(Fraction(1) / Fraction(fdr_text)))

    # Group pre-registered tests by (tier, horizon)
    cells_requested = pre_reg["primary_tests"]
    m_primary_total = sum(len(cell["families"]) for cell in cells_requested)
    n_total_target = max(DEFAULT_MIN_N_TOTAL_PLACEBO, fdr_copy_mult * m_primary_total - 1)

    cell_reports = {}
    verdict_rows_tsv = []
    halted_cells = []

    for cell in cells_requested:
        c_tier = str(cell["tier"])
        c_h = int(cell.get("horizon_months", 1))
        c_fams = [str(f) for f in cell["families"]]
        unknown_fams = [f for f in c_fams if f not in CANDIDATE_SPEC_BY_ID]
        if unknown_fams:
            print(f"refused\tUnknown family ID(s) in D-02 pre-registration: {', '.join(unknown_fams)}")
            return 2

        src_tsv = tier1_path if c_tier == "tier1" else tier2_path
        open_rows, load_meta = _load_open_q1_rows_from_aligned_tsv(
            src_tsv, tier=c_tier, cutoff_month=cutoff_month, horizon_months=c_h
        )
        cell_key = f"{c_tier}_h{c_h}"
        res = evaluate_family_battery(
            open_rows,
            entity_master_rows,
            tier=c_tier,
            horizon_months=c_h,
            cutoff_month=cutoff_month,
            primary_family_ids=c_fams,
            master_seed=master_seed,
            n1_placebo=DEFAULT_N1_PLACEBO,
            k_max=k_max,
            n_total_override=n_total_target,
            delta_min_pct_of_pos_control=delta_min_pct,
            delta_min_fallback=delta_min_fallback_val,
            delta_min_floor=delta_min_floor_val,
            min_back_to_back_periods=min_b2b,
            fdr_level_text=fdr_text,
            by_fdr_level_text=by_fdr_text,
            run_section75=True,
            repo_root=paths["repo_root"],
            m_distribution=m_dist,
            n_eff_min=n_eff_min,
            min_common_companies=min_common_cos,
            feasible_pool_overrides=feasible_pool_overrides,
        )
        res["load_meta"] = load_meta
        cell_reports[cell_key] = res

        if res.get("status") == "HALTED_POSITIVE_CONTROL_FAILED":
            halted_cells.append(cell_key)
            continue

    # Unified BH (primary) and BY (diagnostic) across ALL pre-registered primary tests across all cells (locked D-03 & D-02)
    unified_exceed = {}
    unified_ncopies = {}
    for cell_key, res in cell_reports.items():
        if res.get("status") != "ok":
            continue
        for fid, det in res.get("primary_family_details", {}).items():
            if det.get("status") == "ok":
                tid = f"{cell_key}|{fid}"
                unified_exceed[tid] = det["placebo"]["exceedances_b"]
                unified_ncopies[tid] = det["placebo"]["n_copies_used"]

    unified_bh = (
        evaluate_bh_fdr_exact(unified_exceed, unified_ncopies, fdr_level_text=fdr_text, dependence_mode="bh")
        if unified_exceed
        else None
    )
    unified_by = (
        evaluate_bh_fdr_exact(unified_exceed, unified_ncopies, fdr_level_text=by_fdr_text, dependence_mode="by")
        if unified_exceed
        else None
    )
    uni_bh_rej = set(unified_bh["rejected_test_ids"]) if unified_bh else set()
    uni_by_rej = set(unified_by["rejected_test_ids"]) if unified_by else set()

    # Apply unified multi-cell BH/BY verdicts cleanly back into every primary cell report and TSV
    verdict_rows_tsv = []
    for cell in cells_requested:
        c_tier = str(cell["tier"])
        c_h = int(cell.get("horizon_months", 1))
        c_fams = [str(f) for f in cell["families"]]
        cell_key = f"{c_tier}_h{c_h}"
        res = cell_reports[cell_key]
        if res.get("status") != "ok":
            continue
        delta_min = res["delta_min"]
        formal_ok = res["formal_verdict_allowed"]
        for fid in c_fams:
            det = res["primary_family_details"].get(fid, {})
            vt = res["verdict_table"].get(fid, {})
            if det.get("status") == "ok":
                tid = f"{cell_key}|{fid}"
                v_bh = assign_four_state_verdict(
                    det["gain_deciding_ipw"],
                    det["placebo"]["placebo_centre"],
                    det["placebo"]["noise_floor_95"],
                    det["se_effective"],
                    delta_min,
                    passes_fdr=(tid in uni_bh_rej),
                )
                v_by = assign_four_state_verdict(
                    det["gain_deciding_ipw"],
                    det["placebo"]["placebo_centre"],
                    det["placebo"]["noise_floor_95"],
                    det["se_effective"],
                    delta_min,
                    passes_fdr=(tid in uni_by_rej),
                )
                vt["verdict_bh_primary"] = v_bh["verdict"] if formal_ok else f"DESCRIPTIVE_ONLY ({v_bh['verdict']})"
                vt["verdict_by_diagnostic"] = v_by["verdict"] if formal_ok else f"DESCRIPTIVE_ONLY ({v_by['verdict']})"
                vt["bh_by_disagree"] = v_bh["verdict"] != v_by["verdict"]
                vt["family_class_section74"] = classify_family_across_strata(
                    vt.get("vc_verdict", "not_evaluated"),
                    v_bh["verdict"],
                    vt.get("stratum_verdicts", []),
                )
                alt_r = res.get("alternate_form_details", {}).get(fid, {})
                if alt_r.get("status") == "ok":
                    alt_passes_p = exact_placebo_p_le(
                        alt_r["placebo"]["exceedances_b"],
                        alt_r["placebo"]["n_copies_used"],
                        1,
                        fdr_copy_mult * max(1, len(unified_exceed)),
                    )
                    v_alt = assign_four_state_verdict(
                        alt_r["gain_deciding_ipw"],
                        alt_r["placebo"]["placebo_centre"],
                        alt_r["placebo"]["noise_floor_95"],
                        alt_r["se_effective"],
                        delta_min,
                        passes_fdr=alt_passes_p,
                    )
                    alt_raw_verdict = v_alt["verdict"]
                    vt["form_dependent"] = (alt_raw_verdict != v_bh["verdict"])
                    vt["alternate_form_verdict"] = (
                        "Exploratory signal (unadjusted)" if alt_raw_verdict == "Gain shown" else alt_raw_verdict
                    )
            verdict_rows_tsv.append({
                "cell_key": cell_key,
                "cutoff_month": cutoff_month,
                "tier": c_tier,
                "horizon_months": str(c_h),
                "family_id": fid,
                "level": det.get("level", ""),
                "n_companies": str(det.get("n_companies", 0)),
                "n_rows": str(det.get("n_rows", 0)),
                "deciding_validation_mode": det.get("deciding_validation_mode", ""),
                "gain_deciding_ipw": f"{det['gain_deciding_ipw']:.6f}" if "gain_deciding_ipw" in det else "",
                "placebo_centre": f"{det['placebo']['placebo_centre']:.6f}" if "placebo" in det else "",
                "noise_floor_95": f"{det['placebo']['noise_floor_95']:.6f}" if "placebo" in det else "",
                "excess_gain": f"{vt['excess_gain']:.6f}" if "excess_gain" in vt else "",
                "se_effective": f"{vt['se_effective']:.6f}" if "se_effective" in vt else "",
                "exact_p_float": f"{det['placebo']['exact_p_float']:.6f}" if "placebo" in det else "",
                "n_copies_used": str(det["placebo"]["n_copies_used"]) if "placebo" in det else "",
                "verdict_bh_primary": vt.get("verdict_bh_primary", ""),
                "verdict_by_diagnostic": vt.get("verdict_by_diagnostic", ""),
                "bh_by_disagree": str(vt.get("bh_by_disagree", "")),
                "family_class_section74": vt.get("family_class_section74", ""),
                "form_dependent": str(vt.get("form_dependent", "")),
                "formal_verdict_allowed": str(vt.get("formal_verdict_allowed", "")),
                "n_eff_kish": f"{det['n_eff_kish']:.3f}" if "n_eff_kish" in det else "",
                "frame_establishment_status": vt.get("frame_establishment_status", ""),
            })

    # Optional real-SE G1-23 coverage verification on measured primary-cell stratum SEs
    real_se_checks = {}
    if not halted_cells and pre_reg.get("run_g1_23_real_se_check", True):
        for ckey, crep in cell_reports.items():
            # Collect median SE per stratum across evaluated families
            stratum_se_lists = {}
            for fid, vt in crep.get("verdict_table", {}).items():
                for sr in vt.get("stratum_verdicts", []):
                    if sr.get("se_effective") and math.isfinite(sr["se_effective"]) and sr["se_effective"] > 0:
                        stratum_se_lists.setdefault(sr["stratum_id"], []).append(float(sr["se_effective"]))
            if len(stratum_se_lists) >= 3:
                s_vec = []
                for _, v in sorted(stratum_se_lists.items()):
                    sv = sorted(v)
                    mid = len(sv) // 2
                    s_vec.append(sv[mid] if (len(sv) % 2 == 1) else 0.5 * (sv[mid - 1] + sv[mid]))
                real_se_checks[ckey] = verify_g1_23_coverage_on_ses(
                    s_vec, draws=g1_23_draws, bar=g1_23_bar, master_seed=master_seed, stream_name=f"g1_23_real_se|{ckey}"
                )

    full_report = {
        "schema_version": "1.0",
        "segment": "evaluate-value",
        "stage": stage_tag,
        "cutoff_month": cutoff_month,
        "master_seed": master_seed,
        "m_distribution": m_dist,
        "m_primary_total": m_primary_total,
        "n_total_placebo_target": n_total_target,
        "unified_bh_primary": unified_bh,
        "unified_by_diagnostic": unified_by,
        "halted_cells": halted_cells,
        "cells": cell_reports,
        "g1_23_real_se_coverage_checks": real_se_checks,
    }

    out_dir.mkdir(parents=True, exist_ok=True)
    if actions.get(report_path) in ("write", "overwrite"):
        report_path.write_text(json.dumps(full_report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    verdict_cols = [
        "cell_key", "cutoff_month", "tier", "horizon_months", "family_id", "level",
        "n_companies", "n_rows", "deciding_validation_mode", "gain_deciding_ipw",
        "placebo_centre", "noise_floor_95", "excess_gain", "se_effective",
        "exact_p_float", "n_copies_used", "verdict_bh_primary", "verdict_by_diagnostic",
        "bh_by_disagree", "family_class_section74", "form_dependent", "formal_verdict_allowed",
        "n_eff_kish", "frame_establishment_status",
    ]
    if actions.get(verdict_tsv_path) in ("write", "overwrite"):
        with open(verdict_tsv_path, "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=verdict_cols, delimiter="\t", lineterminator="\n")
            w.writeheader()
            for vr in verdict_rows_tsv:
                w.writerow(vr)

        today = datetime.datetime.now().astimezone().strftime("%Y-%m-%d")
        try:
            rel_verdict_path = str(verdict_tsv_path.relative_to(paths["repo_root"]))
        except ValueError:
            rel_verdict_path = verdict_tsv_path.relative_to(paths["processed_dir"]).as_posix()
        append_dataset_index_row(
            paths["dataset_index"],
            {
                "dataset_id": f"{stage_tag}_evaluate_value_verdicts",
                "stage": f"{stage_tag} (evaluate-value)",
                "relative_path": rel_verdict_path,
                "row_count": str(len(verdict_rows_tsv)),
                "sha256": sha256_file(verdict_tsv_path),
                "fetch_date": today,
                "keeping_class": "keep",
                "notes": (
                    f"Open training-side ({cutoff_month}) evaluate-value verdicts "
                    f"(BH {int(round(float(Fraction(fdr_text) * 100)))}% primary + "
                    f"BY {int(round(float(Fraction(by_fdr_text) * 100)))}% diagnostic, "
                    f"{m_dist}(m)+Hurdle-LogNormal(w), zero locked test)"
                ),
            },
        )

    summary_safe = {
        "segment": "evaluate-value",
        "stage": stage_tag,
        "status": "HALTED_POSITIVE_CONTROL_FAILED" if halted_cells else "ok",
        "cutoff_month": cutoff_month,
        "m_distribution": m_dist,
        "m_primary_total": m_primary_total,
        "n_total_placebo_target": n_total_target,
        "cells_evaluated": len(cell_reports),
        "verdict_rows_written": len(verdict_rows_tsv),
        "halted_cells_count": len(halted_cells),
        "requests_sent": 0,
    }
    rec = build_run_record_dict(
        segment="evaluate-value",
        argv=argv,
        seed_text=master_seed,
        repo_root=paths["repo_root"],
        input_paths=(entity_master_path, tier1_path, tier2_path),
        output_paths=(report_path, verdict_tsv_path),
        parameters_file=base_g1_path if base_g1_path.is_file() else None,
        summary=summary_safe,
    )
    write_run_record(paths["run_records_dir"] / f"{stage_tag}_evaluate-value_run_record.json", rec)
    print(format_safe_aggregate_summary(summary_safe))
    return 2 if halted_cells else 0
