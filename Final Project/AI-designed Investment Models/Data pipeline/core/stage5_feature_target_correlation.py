"""Reusable lock-compliant Stage 5 input-feature-to-target correlation, normality, confounding, and causality-metadata ranker on ledger-authorized open training data (zero locked-test access, zero closed-window values, zero private identifiers).

Written on 2026-12-19 (Gemini 4 Neon in Google Antigravity) to support Stage 5 D7 feature screening and W6 Alignment. Beyond PAI.ipynb Cell 46 correlation-based feature inspection. Enforces opening_ledger.tsv authorization (Q1_18 <= 2018-12 only while G1-17 and Q2/Q4 remain sealed), Option 3a realized IPW weighting, H1/H2/H3/H4 locked Stage 5 preprocessing side-by-side with raw Stage 4 exit features, within-exchange and partial is_TW-deconfounded correlations, purged time-block fold sign stability, Cell 46 normality/tail exceedance audits (p01/p50/p99 only; never raw min/max), and per-feature causality / price-containing metadata.
"""
import argparse
import csv
import datetime
import json
import math
import sys
from pathlib import Path

PIPELINE_DIR = Path(__file__).resolve().parents[1]
if str(PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(PIPELINE_DIR))

from core.calibration_diagnostics import _require_scientific_stack, assert_no_private_identifiers
from core.locks import LockViolationError
from core.paths import build_project_paths, find_repo_root
from core.scoring import compute_realized_stratum_ipw_weights
from core.stage5_cross_hazard_interaction_diagnostics import (
    load_precutoff_macro_series_by_economy,
)
from core.stage5_hazard_mitigation_diagnostics import (
    HOME_LEAK_RE,
    VIEW_KEYS,
    _load_authorized_open_views_and_suite5,
    _parse_float_opt,
    inspect_authorized_open_quadrants,
    parse_score_quadrants_arg,
)
from core.stage5_locked_mitigation_and_macro_diagnostics import (
    LOCKED_WINDOW,
    _compute_global_w5_z_pair,
    _load_global_month_series,
    build_canonical_24_family_specs,
)
from core.stage5_mitigation_selection_and_window_diagnostics import (
    _build_h2_with_extended_h3,
    _prepare_fixed_and_causal_window_stats,
    apply_extended_hazard3_transform,
)
from core.stage5_nonlinear_mitigation_diagnostics import OPTION_MA_LOCKED_MACRO_SMOOTH_COLS
from stages.stage3_align import ALIGNED_TIER1_COLUMNS, ALIGNED_TIER2_COLUMNS, MACRO_PANEL_COLUMNS
from stages.stage3_evaluate import (
    CONTROL_FAMILY_SPECS,
    _month_to_int,
    build_company_split_folds,
    build_purged_time_block_folds,
)

NON_FEATURE_ALIGNED_COLS = frozenset({
    "entity_id",
    "jurisdiction_exchange",
    "home_economy_iso2",
    "side",
    "train_cv_fold",
    "sampling_stratum_id",
    "model_stratum_id_2018_hist",
    "model_stratum_id_2022_hist",
    "month",
    "buy_month",
    "horizon_months",
    "sell_month",
    "cutoff_2018_role",
    "cutoff_2022_role",
    "cutoff_2018_pair_role",
    "cutoff_2022_pair_role",
    "target_status",
    "y_high",
    "y_low",
    "m_direction",
    "w_gap",
    "twse_price_limit_regime",
    "twse_price_limit_regime_buy",
    "twse_oct2008_down_limit_3_5pct",
    "twse_oct2008_down_limit_3_5pct_sell",
    "asc842_active",
    "asc842_active_at_buy",
    "macro_input_period_end",
    "macro_status_flag",
    "macro_missing_reason",
    "deflation_tier",
    "deflation_method_flag",
    "fund_input_period_end",
    "fund_filed_date",
    "fund_status_flag",
    "fund_missing_reason",
    "mcap_incalculable_reason",
    "fund_incalculable_reason",
    "anchor_basis_used",
    "input_period_end",
    "status_flag",
    "input_masked_reason",
    "tier1_cutoff_2018_masked",
    "tier1_cutoff_2022_masked",
    "target_period_end",
    "closed_until_precovid_selection",
    "asc842_adopted_fy",
    "asc842_active_in_month",
    "macro_tier1_masked_2018",
    "macro_tier1_masked_2022",
    "fund_input_period_start",
    "fund_form",
    "fund_tier1_masked_2018",
    "fund_tier1_masked_2022",
    "mcap_deflation_tier",
    "mcap_deflation_method_flag",
})

GLOBAL_MACRO_COLS = frozenset({
    "ecb_ciss_monthly",
    "imf_pcps_all_12m_pct",
    "imf_pcps_energy_12m_pct",
    "imf_pcps_metals_12m_pct",
    "epu_us_index",
    "epu_global_index",
    "gpr_global_index",
    "wg_baa_aaa_spread",
    "wg_svar",
    "wg_ntis",
    "shiller_cape",
    "shiller_excess_cape_yield",
    "kf_us_mom",
})

SINGLE_ECONOMY_MACRO_COLS = frozenset({
    "us_fedfunds_rate",
    "us_10y_cmt_yield",
    "us_yield_curve_10y_3m",
    "ea_10y_yield",
    "us_pce_12m_pct",
    "us_rdpi_12m_pct",
    "us_corp_profits_12m_pct",
    "us_unemp_rate",
    "us_ip_12m_pct",
    "us_m2_12m_pct",
    "us_2y_cmt_yield",
    "us_yield_curve_10y_2y",
    "us_cp_3m_nonfin_spread",
    "us_cp_3m_fin_spread",
    "us_prime_tbill_spread",
    "us_caputl_pct",
    "us_sloos_ci_tightening",
    "us_chgdel_all_loans_pct",
    "us_fed_dsr_pct",
    "us_g19_cons_cred_yoy",
    "us_h8_bank_credit_12m_pct",
    "us_h8_ci_loans_12m_pct",
    "us_tips_10y_real_yield",
    "us_breakeven_10y_infl",
    "us_payrolls_12m_pct",
    "us_core_cpi_12m_pct",
    "treasury_avg_ir_notes",
    "tw_m2_12m_pct",
    "tw_interbank_call_rate",
    "tw_10y_gov_yield",
    "tw_yield_curve_10y_short",
    "tw_cp_interbank_spread",
    "tw_corp5y_gov5y_spread",
    "us_fed_assets_12m_pct",
    "tw_reserve_money_12m_pct",
    "tw_fx_deposits_12m_pct",
    "us_treasury_deficit_outlay_pct",
})

PRICE_CONTAINING_COLS = frozenset({
    "lag1_w_gap",
    "lag1_m_direction",
    "trailing_12m_div_yield",
    "twse_div_yield_pct",
    "real_2025_usd_mcap_fx",
    "raw_unadj_mcap_local",
    "real_2025_usd_dollar_volume",
    "real_2025_usd_public_float",
    "monthly_turnover_pct",
    "book_to_market",
    "earnings_yield",
    "fcf_yield",
    "buyback_yield",
    "total_shareholder_yield",
    "expected_volatility",
    "shiller_cape",
    "shiller_excess_cape_yield",
    "kf_home_mkt_rf",
    "kf_home_smb",
    "kf_home_hml",
    "kf_home_rmw",
    "kf_home_cma",
    "kf_us_mom",
    "wg_svar",
    "wg_ntis",
})

PRIOR_PRICE_LAG_COLS = frozenset({
    "lag1_w_gap",
    "lag1_m_direction",
})

LOG10_POSITIVE_SCALE_COLS = frozenset({
    "real_2025_usd_mcap_fx",
    "raw_unadj_mcap_local",
    "real_2025_usd_dollar_volume",
    "real_2025_usd_public_float",
})

CATEGORICAL_CODE_COLS = frozenset({
    "sic_code",
})

H4_SENSITIVITY_ONLY_COLS = frozenset({
    "home_short_rate",
})

MULTI_PERIOD_CHANGE_EXACT = frozenset({
    "imf_real_gdp_growth",
    "imf_cpi_annual_pct",
    "share_issuance_12m",
    "asset_growth_12m",
    "revenue_growth_12m",
    "trailing_12m_div_yield",
    "trailing_12m_8k_count",
})


def _is_multi_period_change_col(col):
    """Returns True if `col` measures a multi-period growth/change/trailing rate rather than a single-period level. Pure function."""
    if col in MULTI_PERIOD_CHANGE_EXACT:
        return True
    return col.endswith(("_12m_pct", "_yoy_pct", "_yoy", "_growth_12m"))


def classify_aligned_candidate_features(*, tier="tier2"):
    """Classifies every canonical Stage 4 exit candidate input column with family links, locked Stage 5 preprocessing rules, and Cell 46 causality/no-lag metadata. Pure function."""
    if tier == "tier2":
        all_cols = ALIGNED_TIER2_COLUMNS
    elif tier == "tier1":
        all_cols = ALIGNED_TIER1_COLUMNS
    else:
        raise ValueError(f"Unsupported tier {tier!r}; expected 'tier1' or 'tier2'")

    macro_set = set(MACRO_PANEL_COLUMNS) - NON_FEATURE_ALIGNED_COLS
    specs24 = build_canonical_24_family_specs()
    reg_map = {}
    partition_map = {}
    for sp in specs24:
        fid = sp["family_id"]
        part = sp["d1_partition"]
        for c in sp["columns"]:
            reg_map.setdefault(c, []).append(fid)
            partition_map.setdefault(c, []).append(part)
        for c in sp["sensitivity_columns"]:
            reg_map.setdefault(c, []).append(f"{fid}:sensitivity")
            partition_map.setdefault(c, []).append("sensitivity_only")
    for ctrl_id, sp in CONTROL_FAMILY_SPECS.items():
        for c in sp["columns"]:
            reg_map.setdefault(c, []).append(f"{ctrl_id}:control")
            partition_map.setdefault(c, []).append(str(sp.get("role", "control")))

    catalog = []
    for col in all_cols:
        if col in NON_FEATURE_ALIGNED_COLS:
            continue
        is_macro = col in macro_set
        if col in CATEGORICAL_CODE_COLS:
            level = "company_categorical_code"
            rule = "categorical_code_exclude_from_linear_corr"
        elif col in PRIOR_PRICE_LAG_COLS:
            level = "entry_lagged_price"
            rule = "robust_softsign_if_lag_allowed_else_exclude_cell46_no_lag"
        elif col in LOG10_POSITIVE_SCALE_COLS:
            level = "company_valuation_or_market"
            rule = "z_log10_positive_scale"
        elif col == "earnings_yield":
            level = "company_valuation_or_market"
            rule = "nl_h2_piecewise_centered_linear_skip_plus_robust_softsign"
        elif is_macro:
            if col in GLOBAL_MACRO_COLS:
                level = "macro_global"
                if col in OPTION_MA_LOCKED_MACRO_SMOOTH_COLS:
                    rule = "w5_2004_global_z_plus_robust_softsign_option_ma"
                else:
                    rule = "w5_2004_global_z_unsmoothed"
            elif col in SINGLE_ECONOMY_MACRO_COLS:
                level = "macro_single_economy"
                if col in OPTION_MA_LOCKED_MACRO_SMOOTH_COLS:
                    rule = "w5_2004_within_eco_z_plus_robust_softsign_option_ma"
                else:
                    rule = "w5_2004_within_eco_z_unsmoothed"
            else:
                level = "macro_within_economy"
                if col in H4_SENSITIVITY_ONLY_COLS:
                    rule = "h4_d2_sensitivity_only_exclude_from_primary_curve_pair"
                elif col in OPTION_MA_LOCKED_MACRO_SMOOTH_COLS:
                    rule = "w5_2004_within_eco_z_plus_robust_softsign_option_ma"
                else:
                    rule = "w5_2004_within_eco_z_unsmoothed"
        else:
            level = "company_valuation_or_market" if col in PRICE_CONTAINING_COLS else "company_fundamental"
            rule = "robust_softsign_d4a_ratio_nl_h3"

        contains_price = col in PRICE_CONTAINING_COLS
        uses_prior_price = col in PRIOR_PRICE_LAG_COLS
        is_change = _is_multi_period_change_col(col)
        is_cat = col in CATEGORICAL_CODE_COLS
        fams = reg_map.get(col, ["unregistered_stage4_extra"])
        parts = partition_map.get(col, ["unregistered_stage4_extra"])

        catalog.append({
            "column": col,
            "is_macro": bool(is_macro),
            "feature_level": level,
            "registered_families": tuple(fams),
            "stage5_partitions": tuple(parts),
            "locked_preprocessing_rule": rule,
            "option_ma_smoothed": col in OPTION_MA_LOCKED_MACRO_SMOOTH_COLS,
            "contains_stock_price": bool(contains_price),
            "uses_prior_price": bool(uses_prior_price),
            "is_multi_period_change": bool(is_change),
            "is_categorical_code": bool(is_cat),
            "cell46_strict_non_price_no_lag_level": bool(
                (not is_cat) and (not contains_price) and (not uses_prior_price) and (not is_change)
            ),
            "cell46_no_prior_price_clean": bool((not is_cat) and (not uses_prior_price)),
        })
    return tuple(catalog)


def _safe_weighted_pearson(x, y, w, np):
    """Computes finite weighted Pearson correlation (returns None on zero variance or < 3 obs). Pure function."""
    x_a = np.asarray(x, dtype=np.float64).ravel()
    y_a = np.asarray(y, dtype=np.float64).ravel()
    w_a = np.asarray(w, dtype=np.float64).ravel()
    mask = np.isfinite(x_a) & np.isfinite(y_a) & np.isfinite(w_a) & (w_a > 0.0)
    if int(np.sum(mask)) < 3:
        return None
    xv = x_a[mask]
    yv = y_a[mask]
    wv = w_a[mask]
    sw = float(np.sum(wv))
    if sw <= 0.0:
        return None
    mx = float(np.sum(wv * xv) / sw)
    my = float(np.sum(wv * yv) / sw)
    dx = xv - mx
    dy = yv - my
    vx = float(np.sum(wv * dx * dx) / sw)
    vy = float(np.sum(wv * dy * dy) / sw)
    if vx <= 1e-24 or vy <= 1e-24:
        return None
    cov = float(np.sum(wv * dx * dy) / sw)
    r = cov / math.sqrt(vx * vy)
    if not math.isfinite(r):
        return None
    return float(max(-1.0, min(1.0, r)))


def _safe_spearman(x, y, np, sp_stats):
    """Computes tie-averaged Spearman rank correlation using scipy.stats.rankdata(method='average'). Pure function."""
    x_a = np.asarray(x, dtype=np.float64).ravel()
    y_a = np.asarray(y, dtype=np.float64).ravel()
    mask = np.isfinite(x_a) & np.isfinite(y_a)
    if int(np.sum(mask)) < 3:
        return None
    rx = sp_stats.rankdata(x_a[mask], method="average")
    ry = sp_stats.rankdata(y_a[mask], method="average")
    return _safe_weighted_pearson(rx, ry, np.ones(rx.size, dtype=np.float64), np)


def _safe_partial_corr_binary_ctrl(x, y, g, np, *, rank_transform=False, sp_stats=None):
    """Computes partial correlation between `x` and `y` residualizing out binary group indicator `g` (`is_TW`). Pure function."""
    x_a = np.asarray(x, dtype=np.float64).ravel()
    y_a = np.asarray(y, dtype=np.float64).ravel()
    g_a = np.asarray(g, dtype=np.float64).ravel()
    mask = np.isfinite(x_a) & np.isfinite(y_a) & np.isfinite(g_a)
    if int(np.sum(mask)) < 4:
        return None
    xv = x_a[mask]
    yv = y_a[mask]
    gv = g_a[mask]
    if rank_transform:
        xv = sp_stats.rankdata(xv, method="average")
        yv = sp_stats.rankdata(yv, method="average")
    if float(np.std(gv)) < 1e-12:
        return _safe_weighted_pearson(xv, yv, np.ones(xv.size, dtype=np.float64), np)
    m0 = gv < 0.5
    m1 = ~m0
    rx = np.empty_like(xv)
    ry = np.empty_like(yv)
    rx[m0] = xv[m0] - float(np.mean(xv[m0]))
    rx[m1] = xv[m1] - float(np.mean(xv[m1]))
    ry[m0] = yv[m0] - float(np.mean(yv[m0]))
    ry[m1] = yv[m1] - float(np.mean(yv[m1]))
    return _safe_weighted_pearson(rx, ry, np.ones(rx.size, dtype=np.float64), np)


def compute_normality_and_tail_diagnostics(values, np):
    """Computes privacy-safe (p01/p50/p99 only; never min/max) normality and Gaussian tail-exceedance diagnostics for Cell 46's normality assumption. Pure function."""
    v = np.asarray(values, dtype=np.float64).ravel()
    v = v[np.isfinite(v)]
    n = int(v.size)
    if n < 5:
        return {
            "n_finite": n,
            "p01": None,
            "p50": None,
            "p99": None,
            "skewness": None,
            "excess_kurtosis": None,
            "abs_z_gt_1_96_rate": None,
            "abs_z_gt_2_576_rate": None,
            "normality_verdict": "insufficient_obs",
        }
    mu = float(np.mean(v))
    sd = float(np.std(v))
    p01, p50, p99 = [float(q) for q in np.quantile(v, [0.01, 0.50, 0.99])]
    if sd <= 1e-15:
        return {
            "n_finite": n,
            "p01": p01,
            "p50": p50,
            "p99": p99,
            "skewness": 0.0,
            "excess_kurtosis": -3.0,
            "abs_z_gt_1_96_rate": 0.0,
            "abs_z_gt_2_576_rate": 0.0,
            "normality_verdict": "constant",
        }
    z = (v - mu) / sd
    skew = float(np.mean(z ** 3))
    ex_kurt = float(np.mean(z ** 4) - 3.0)
    tail_05 = float(np.mean(np.abs(z) > 1.959963984540054))
    tail_01 = float(np.mean(np.abs(z) > 2.5758293035489004))
    if abs(skew) <= 1.0 and abs(ex_kurt) <= 2.0 and 0.025 <= tail_05 <= 0.085:
        verdict = "approx_normal"
    elif abs(skew) <= 2.5 and ex_kurt <= 10.0:
        verdict = "moderate_non_normal"
    else:
        verdict = "heavy_tail_non_normal"
    return {
        "n_finite": n,
        "p01": p01,
        "p50": p50,
        "p99": p99,
        "skewness": skew,
        "excess_kurtosis": ex_kurt,
        "abs_z_gt_1_96_rate": tail_05,
        "abs_z_gt_2_576_rate": tail_01,
        "normality_verdict": verdict,
    }


def compute_feature_target_correlation_profile(
    x_vals,
    target_vals,
    *,
    ipw_weights,
    is_tw,
    company_ids,
    tb_fold_ids,
    cs_fold_ids,
    np=None,
    sp_stats=None,
):
    """Computes unweighted/IPW Pearson, Spearman, within-TW/within-US, partial is_TW-deconfounded correlation, and 5-fold TB/CS stability for one feature vs one target. Pure function."""
    if np is None or sp_stats is None:
        np, sp_stats, _, _ = _require_scientific_stack()

    x_a = np.asarray(x_vals, dtype=np.float64).ravel()
    y_a = np.asarray(target_vals, dtype=np.float64).ravel()
    w_a = np.asarray(ipw_weights, dtype=np.float64).ravel()
    tw_a = np.asarray(is_tw, dtype=np.float64).ravel()
    tb_a = np.asarray(tb_fold_ids, dtype=np.int64).ravel()
    cs_a = np.asarray(cs_fold_ids, dtype=np.int64).ravel()
    cids = list(company_ids)

    n_total = int(y_a.size)
    valid_y = np.isfinite(y_a) & np.isfinite(w_a) & (w_a > 0.0)
    mask = valid_y & np.isfinite(x_a)
    n_obs = int(np.sum(mask))
    n_valid_y = int(np.sum(valid_y))
    missing_rate = float(1.0 - (n_obs / max(1, n_valid_y)))

    miss_ind = (~np.isfinite(x_a[valid_y])).astype(np.float64)
    tw_valid_y = tw_a[valid_y]
    r_miss_tw = _safe_weighted_pearson(miss_ind, tw_valid_y, np.ones(miss_ind.size, dtype=np.float64), np)

    if n_obs < 10:
        return {
            "n_obs": n_obs,
            "n_companies": len({cids[i] for i in range(n_total) if mask[i]}),
            "n_obs_tw": int(np.sum(mask & (tw_a > 0.5))),
            "n_obs_us": int(np.sum(mask & (tw_a <= 0.5))),
            "n_cos_tw": len({cids[i] for i in range(n_total) if mask[i] and tw_a[i] > 0.5}),
            "n_cos_us": len({cids[i] for i in range(n_total) if mask[i] and tw_a[i] <= 0.5}),
            "missing_rate": missing_rate,
            "r_unweighted": None,
            "r_ipw": None,
            "spearman_rho": None,
            "r_within_tw": None,
            "r_within_us": None,
            "spearman_within_tw": None,
            "spearman_within_us": None,
            "partial_r_ctrl_is_tw": None,
            "partial_spearman_ctrl_is_tw": None,
            "r_with_is_tw": None,
            "r_missing_with_is_tw": r_miss_tw,
            "tb_fold_r_mean": None,
            "tb_fold_r_sd": None,
            "tb_fold_sign_agree": 0,
            "tb_fold_valid_count": 0,
            "cs_fold_r_mean": None,
            "cs_fold_r_sd": None,
            "confounding_warning": bool(r_miss_tw is not None and abs(r_miss_tw) >= 0.30),
        }

    xv = x_a[mask]
    yv = y_a[mask]
    wv = w_a[mask]
    twv = tw_a[mask]
    tbv = tb_a[mask]
    csv_f = cs_a[mask]
    ones = np.ones(n_obs, dtype=np.float64)

    r_unw = _safe_weighted_pearson(xv, yv, ones, np)
    r_ipw = _safe_weighted_pearson(xv, yv, wv, np)
    rho = _safe_spearman(xv, yv, np, sp_stats)
    r_tw_ind = _safe_weighted_pearson(xv, twv, ones, np)

    m_tw = twv > 0.5
    m_us = ~m_tw
    r_within_tw = _safe_weighted_pearson(xv[m_tw], yv[m_tw], np.ones(int(np.sum(m_tw)), dtype=np.float64), np) if int(np.sum(m_tw)) >= 10 else None
    r_within_us = _safe_weighted_pearson(xv[m_us], yv[m_us], np.ones(int(np.sum(m_us)), dtype=np.float64), np) if int(np.sum(m_us)) >= 10 else None
    rho_within_tw = _safe_spearman(xv[m_tw], yv[m_tw], np, sp_stats) if int(np.sum(m_tw)) >= 10 else None
    rho_within_us = _safe_spearman(xv[m_us], yv[m_us], np, sp_stats) if int(np.sum(m_us)) >= 10 else None
    partial_r = _safe_partial_corr_binary_ctrl(xv, yv, twv, np, rank_transform=False)
    partial_rho = _safe_partial_corr_binary_ctrl(xv, yv, twv, np, rank_transform=True, sp_stats=sp_stats)

    tb_rs = []
    for fk in sorted({int(v) for v in tbv}):
        fm = tbv == fk
        if int(np.sum(fm)) >= 10:
            rf = _safe_weighted_pearson(xv[fm], yv[fm], wv[fm], np)
            if rf is not None:
                tb_rs.append(rf)
    cs_rs = []
    for fk in sorted({int(v) for v in csv_f}):
        fm = csv_f == fk
        if int(np.sum(fm)) >= 10:
            rf = _safe_weighted_pearson(xv[fm], yv[fm], wv[fm], np)
            if rf is not None:
                cs_rs.append(rf)

    ref_sign = 0 if (partial_r is None or abs(partial_r) < 1e-12) else (1 if partial_r > 0.0 else -1)
    tb_agree = sum(1 for rf in tb_rs if ref_sign != 0 and ((rf > 0.0) == (ref_sign > 0)))
    tb_mean = float(np.mean(tb_rs)) if tb_rs else None
    tb_sd = float(np.std(tb_rs, ddof=1)) if len(tb_rs) >= 2 else (0.0 if len(tb_rs) == 1 else None)
    cs_mean = float(np.mean(cs_rs)) if cs_rs else None
    cs_sd = float(np.std(cs_rs, ddof=1)) if len(cs_rs) >= 2 else (0.0 if len(cs_rs) == 1 else None)

    n_cos_all = len({cids[i] for i in range(n_total) if mask[i]})
    n_cos_tw = len({cids[i] for i in range(n_total) if mask[i] and tw_a[i] > 0.5})
    n_cos_us = len({cids[i] for i in range(n_total) if mask[i] and tw_a[i] <= 0.5})

    conf_warn = bool(
        (r_tw_ind is not None and abs(r_tw_ind) >= 0.30)
        or (r_miss_tw is not None and abs(r_miss_tw) >= 0.30)
        or (
            r_unw is not None
            and partial_r is not None
            and abs(r_unw - partial_r) >= 0.03
        )
    )

    return {
        "n_obs": n_obs,
        "n_companies": n_cos_all,
        "n_obs_tw": int(np.sum(m_tw)),
        "n_obs_us": int(np.sum(m_us)),
        "n_cos_tw": n_cos_tw,
        "n_cos_us": n_cos_us,
        "missing_rate": missing_rate,
        "r_unweighted": r_unw,
        "r_ipw": r_ipw,
        "spearman_rho": rho,
        "r_within_tw": r_within_tw,
        "r_within_us": r_within_us,
        "spearman_within_tw": rho_within_tw,
        "spearman_within_us": rho_within_us,
        "partial_r_ctrl_is_tw": partial_r,
        "partial_spearman_ctrl_is_tw": partial_rho,
        "r_with_is_tw": r_tw_ind,
        "r_missing_with_is_tw": r_miss_tw,
        "tb_fold_r_mean": tb_mean,
        "tb_fold_r_sd": tb_sd,
        "tb_fold_sign_agree": int(tb_agree),
        "tb_fold_valid_count": int(len(tb_rs)),
        "cs_fold_r_mean": cs_mean,
        "cs_fold_r_sd": cs_sd,
        "confounding_warning": conf_warn,
    }


def _transform_feature_locked_stage5_in_open_view(
    meta,
    rows,
    raw_arr,
    *,
    win_prep,
    global_series_by_col,
    cutoff_int,
    is_tw_arr,
    np,
    sp_stats,
):
    """Applies the exact student-locked Stage 5 preprocessing transform (`W5_2004`, `robust_softsign`, `Option M-A`, `log10`, or `H2` `ep/np/ne`) strictly within the authorized pre-cutoff open view. Pure function."""
    col = meta["column"]
    n = int(raw_arr.size)
    if meta["is_categorical_code"]:
        return {"primary": np.full(n, np.nan, dtype=np.float64), "extra_branches": {}}

    if col == "earnings_yield":
        all_idxs = np.arange(n, dtype=np.int64)
        h2 = _build_h2_with_extended_h3(
            "piecewise_centered",
            "robust_softsign",
            all_idxs,
            all_idxs,
            raw_arr,
            is_tw_arr,
            rows,
            np,
            sp_stats,
        )
        if h2.get("status") != "ok":
            return {"primary": np.full(n, np.nan, dtype=np.float64), "extra_branches": {}}
        X_tr = h2["X_tr"]
        return {
            "primary": X_tr[:, 0].astype(np.float64),
            "extra_branches": {
                "earnings_yield__h2_ep": X_tr[:, 0].astype(np.float64),
                "earnings_yield__h2_np": X_tr[:, 1].astype(np.float64),
                "earnings_yield__h2_ne": X_tr[:, 2].astype(np.float64),
            },
        }

    if col in LOG10_POSITIVE_SCALE_COLS:
        out = np.full(n, np.nan, dtype=np.float64)
        pos = np.isfinite(raw_arr) & (raw_arr > 0.0)
        if int(np.sum(pos)) >= 5:
            lv = np.log10(raw_arr[pos])
            sd = float(np.std(lv))
            out[pos] = (lv - float(np.mean(lv))) / (sd if sd > 1e-12 else 1.0)
        return {"primary": out, "extra_branches": {}}

    if meta["is_macro"]:
        out = np.full(n, np.nan, dtype=np.float64)
        if col in GLOBAL_MACRO_COLS:
            pairs = global_series_by_col.get(col, [])
            z_tr, _ = _compute_global_w5_z_pair(
                pairs,
                raw_arr,
                raw_arr,
                cutoff_int=cutoff_int,
                np=np,
            )
            out = z_tr.astype(np.float64) if z_tr is not None else np.full(n, np.nan, dtype=np.float64)
        else:
            w5_by_eco = win_prep.get("fixed_by_rule", {}).get(LOCKED_WINDOW, {})
            for i, row in enumerate(rows):
                val = raw_arr[i]
                if not math.isfinite(val):
                    continue
                eco = str(row.get("home_economy_iso2") or row.get("jurisdiction_exchange") or "").strip()
                stats_triple = w5_by_eco.get(eco, {}).get(col)
                if stats_triple is not None:
                    mu, sd = float(stats_triple[0]), float(stats_triple[1])
                    out[i] = (val - mu) / (sd if sd > 1e-12 else 1.0)
        if col in OPTION_MA_LOCKED_MACRO_SMOOTH_COLS:
            fin = np.isfinite(out)
            if int(np.sum(fin)) >= 5:
                res = apply_extended_hazard3_transform(
                    "robust_softsign",
                    out[fin],
                    out[fin],
                    [rows[i] for i in range(n) if fin[i]],
                    [rows[i] for i in range(n) if fin[i]],
                    np,
                    sp_stats,
                )
                if res.get("status") == "ok":
                    sm = np.full(n, np.nan, dtype=np.float64)
                    sm[fin] = np.asarray(res["X_tr"], dtype=np.float64).ravel()
                    out = sm
        return {"primary": out, "extra_branches": {}}

    out = np.full(n, np.nan, dtype=np.float64)
    fin = np.isfinite(raw_arr)
    if int(np.sum(fin)) >= 5:
        fin_rows = [rows[i] for i in range(n) if fin[i]]
        res = apply_extended_hazard3_transform(
            "robust_softsign",
            raw_arr[fin],
            raw_arr[fin],
            fin_rows,
            fin_rows,
            np,
            sp_stats,
        )
        if res.get("status") == "ok":
            out[fin] = np.asarray(res["X_tr"], dtype=np.float64).ravel()
    return {"primary": out, "extra_branches": {}}


def _extract_tb_and_cs_fold_ids(rows, view_key, np):
    """Maps each row index to its 0-based purged TB test-fold ID and CS test-fold ID using canonical stage3_evaluate builders. Pure function."""
    n_rows = len(rows)
    tb_ids = np.full(n_rows, -1, dtype=np.int64)
    cs_ids = np.full(n_rows, -1, dtype=np.int64)
    tier = "tier1" if view_key == "tier1" else "tier2"
    horizon_m = 0 if view_key == "tier1" else int(view_key[1:])
    for fk, fold in enumerate(build_purged_time_block_folds(rows, tier=tier, horizon_months=horizon_m, n_blocks=5)):
        tb_ids[fold["test_mask"]] = fk
    for fk, fold in enumerate(build_company_split_folds(rows)):
        cs_ids[fold["test_mask"]] = fk
    return tb_ids, cs_ids


def run_feature_target_correlation_audit(
    repo_root,
    *,
    score_quadrants_arg="authorized",
    views=("tier1", "h1", "h12", "h36", "h60"),
    dry_run=False,
    output_json=None,
    output_tsv=None,
):
    """Runs the lock-compliant Stage 5 input-feature-to-target correlation, normality, and confounding audit strictly on ledger-authorized open training views. Bounded memory, zero locked-test or closed-window access."""
    root = Path(repo_root).resolve()
    paths = build_project_paths(root)
    locks_dir = paths["processed_dir"] / "locks"
    aligned_dir = paths["processed_dir"] / "aligned_base"
    ledger_info = inspect_authorized_open_quadrants(locks_dir / "opening_ledger.tsv")
    selected_quadrants = parse_score_quadrants_arg(score_quadrants_arg, ledger_info["authorized_open"])
    if selected_quadrants != ["Q1_18"]:
        raise LockViolationError(
            f"Refused: Stage 5 correlation audit currently permits only ledger-authorized Q1_18; got {selected_quadrants}"
        )

    selected_views = tuple(v for v in views if v in VIEW_KEYS)
    if not selected_views:
        raise ValueError(f"No valid views requested; choose from {VIEW_KEYS}")

    tier2_catalog = classify_aligned_candidate_features(tier="tier2")
    tier1_catalog = classify_aligned_candidate_features(tier="tier1")

    if dry_run:
        summary = {
            "schema_version": "stage5_feature_target_correlation_v1",
            "mode": "dry_run_metadata_only",
            "authorized_open_quadrants": ledger_info["authorized_open"],
            "closed_open_quadrants": ledger_info["closed_open"],
            "sealed_locked_test_quadrants": ledger_info["sealed_locked_test"],
            "selected_quadrants": selected_quadrants,
            "selected_views": list(selected_views),
            "locked_test_rows_read": 0,
            "post_2018_value_rows_read": 0,
            "target_values_read": 0,
            "tier2_candidate_feature_count": len(tier2_catalog),
            "tier1_candidate_feature_count": len(tier1_catalog),
            "counts_by_feature_level_tier2": {},
            "cell46_strict_non_price_no_lag_level_count_tier2": sum(
                1 for m in tier2_catalog if m["cell46_strict_non_price_no_lag_level"]
            ),
            "cell46_no_prior_price_clean_count_tier2": sum(
                1 for m in tier2_catalog if m["cell46_no_prior_price_clean"]
            ),
            "price_containing_count_tier2": sum(1 for m in tier2_catalog if m["contains_stock_price"]),
            "feature_metadata_tier2": [
                {
                    **{k: (list(v) if isinstance(v, tuple) else v) for k, v in m.items()},
                }
                for m in tier2_catalog
            ],
        }
        for m in tier2_catalog:
            lvl = m["feature_level"]
            summary["counts_by_feature_level_tier2"][lvl] = summary["counts_by_feature_level_tier2"].get(lvl, 0) + 1
        assert_no_private_identifiers(summary)
        return summary

    np, sp_stats, _, _ = _require_scientific_stack()
    v4_path = paths["pipeline_dir"] / "gate1_parameters_v4.json"
    v3_path = paths["pipeline_dir"] / "gate1_parameters_v3.json"
    g_doc = json.loads((v4_path if v4_path.is_file() else v3_path).read_text(encoding="utf-8"))
    s05_ov = g_doc.get("decisions", {}).get("G1-03_frame_definition", {}).get("s05_feasible_pool_override")
    feasible_pool_overrides = s05_ov if isinstance(s05_ov, dict) else None

    loaded = _load_authorized_open_views_and_suite5(
        entity_master_path=locks_dir / "entity_master_v1.tsv",
        tier1_path=aligned_dir / "aligned_tier1_train.tsv",
        tier2_path=aligned_dir / "aligned_tier2_train.tsv",
        score_quadrants=selected_quadrants,
        authorized_open=ledger_info["authorized_open"],
    )
    views_data = loaded["stored_views"]["Q1_18"]
    entity_master_rows = loaded["entity_master_rows"]
    macro_path = aligned_dir / "macro_monthly_panel.tsv"
    within_macro_cols = tuple(
        m["column"] for m in tier2_catalog if m["is_macro"] and m["column"] not in GLOBAL_MACRO_COLS
    )
    global_macro_cols = tuple(
        m["column"] for m in tier2_catalog if m["is_macro"] and m["column"] in GLOBAL_MACRO_COLS
    )
    macro_series_by_eco = load_precutoff_macro_series_by_economy(
        macro_path,
        cutoff_month="2018-12",
        columns=within_macro_cols,
    )
    win_prep = _prepare_fixed_and_causal_window_stats(
        macro_series_by_eco,
        within_macro_cols,
        cutoff_month="2018-12",
    )
    global_series_by_col = _load_global_month_series(macro_path, global_macro_cols, cutoff_month="2018-12")
    cutoff_int = _month_to_int("2018-12")

    results_by_view = {}
    tsv_rows = []
    for vk in selected_views:
        rows = views_data[vk]
        n_rows = len(rows)
        tb_ids, cs_ids = _extract_tb_and_cs_fold_ids(rows, vk, np)
        company_ids = [str(r["entity_id"]) for r in rows]
        ipw_info = compute_realized_stratum_ipw_weights(
            sorted(set(company_ids)),
            entity_master_rows,
            feasible_pool_overrides=feasible_pool_overrides,
        )
        ipw_map = ipw_info["ipw_weight_by_company"]
        ipw_weights = np.array([float(ipw_map[cid]) for cid in company_ids], dtype=np.float64)
        is_tw_arr = np.array(
            [1.0 if str(r.get("jurisdiction_exchange") or "") == "TW" else 0.0 for r in rows],
            dtype=np.float64,
        )
        m_arr = np.array([float(r["m_direction"]) for r in rows], dtype=np.float64)
        w_arr = np.array([float(r["w_gap"]) for r in rows], dtype=np.float64)
        ln_w_arr = np.where(w_arr > 0.0, np.log(np.where(w_arr > 0.0, w_arr, 1.0)), np.nan)

        catalog = tier1_catalog if vk == "tier1" else tier2_catalog
        view_features = []
        for meta in catalog:
            col = meta["column"]
            if meta["is_categorical_code"]:
                continue
            raw_arr = np.array(
                [
                    val if (val := _parse_float_opt(r.get(col))) is not None else math.nan
                    for r in rows
                ],
                dtype=np.float64,
            )
            pre_bundle = _transform_feature_locked_stage5_in_open_view(
                meta,
                rows,
                raw_arr,
                win_prep=win_prep,
                global_series_by_col=global_series_by_col,
                cutoff_int=cutoff_int,
                is_tw_arr=is_tw_arr,
                np=np,
                sp_stats=sp_stats,
            )

            eval_items = [(col, "raw", raw_arr), (col, "stage5_locked", pre_bundle["primary"])]
            for b_name, b_arr in pre_bundle["extra_branches"].items():
                eval_items.append((b_name, "stage5_locked_branch", b_arr))

            rec = {
                "column": col,
                "feature_level": meta["feature_level"],
                "registered_families": list(meta["registered_families"]),
                "stage5_partitions": list(meta["stage5_partitions"]),
                "locked_preprocessing_rule": meta["locked_preprocessing_rule"],
                "contains_stock_price": meta["contains_stock_price"],
                "uses_prior_price": meta["uses_prior_price"],
                "is_multi_period_change": meta["is_multi_period_change"],
                "cell46_strict_non_price_no_lag_level": meta["cell46_strict_non_price_no_lag_level"],
                "forms": {},
            }
            for item_name, form_key, vec in eval_items:
                norm_diag = compute_normality_and_tail_diagnostics(vec, np)
                targets_out = {}
                for t_name, t_vec in (("m_direction", m_arr), ("w_gap", w_arr), ("ln_w_gap_pos", ln_w_arr)):
                    prof = compute_feature_target_correlation_profile(
                        vec,
                        t_vec,
                        ipw_weights=ipw_weights,
                        is_tw=is_tw_arr,
                        company_ids=company_ids,
                        tb_fold_ids=tb_ids,
                        cs_fold_ids=cs_ids,
                        np=np,
                        sp_stats=sp_stats,
                    )
                    targets_out[t_name] = prof
                    tsv_rows.append({
                        "view": vk,
                        "feature": item_name,
                        "form": form_key,
                        "target": t_name,
                        "feature_level": meta["feature_level"],
                        "registered_families": ",".join(meta["registered_families"]),
                        "contains_stock_price": int(meta["contains_stock_price"]),
                        "uses_prior_price": int(meta["uses_prior_price"]),
                        "is_multi_period_change": int(meta["is_multi_period_change"]),
                        "n_obs": prof["n_obs"],
                        "n_companies": prof["n_companies"],
                        "n_cos_tw": prof["n_cos_tw"],
                        "n_cos_us": prof["n_cos_us"],
                        "missing_rate": f"{prof['missing_rate']:.6f}",
                        "r_unweighted": "" if prof["r_unweighted"] is None else f"{prof['r_unweighted']:.6f}",
                        "r_ipw": "" if prof["r_ipw"] is None else f"{prof['r_ipw']:.6f}",
                        "spearman_rho": "" if prof["spearman_rho"] is None else f"{prof['spearman_rho']:.6f}",
                        "partial_r_ctrl_is_tw": "" if prof["partial_r_ctrl_is_tw"] is None else f"{prof['partial_r_ctrl_is_tw']:.6f}",
                        "partial_spearman_ctrl_is_tw": "" if prof["partial_spearman_ctrl_is_tw"] is None else f"{prof['partial_spearman_ctrl_is_tw']:.6f}",
                        "r_within_tw": "" if prof["r_within_tw"] is None else f"{prof['r_within_tw']:.6f}",
                        "r_within_us": "" if prof["r_within_us"] is None else f"{prof['r_within_us']:.6f}",
                        "r_with_is_tw": "" if prof["r_with_is_tw"] is None else f"{prof['r_with_is_tw']:.6f}",
                        "r_missing_with_is_tw": "" if prof["r_missing_with_is_tw"] is None else f"{prof['r_missing_with_is_tw']:.6f}",
                        "tb_fold_sign_agree": f"{prof['tb_fold_sign_agree']}/{prof['tb_fold_valid_count']}",
                        "normality_verdict": norm_diag["normality_verdict"],
                        "excess_kurtosis": "" if norm_diag["excess_kurtosis"] is None else f"{norm_diag['excess_kurtosis']:.4f}",
                        "abs_z_gt_1_96_rate": "" if norm_diag["abs_z_gt_1_96_rate"] is None else f"{norm_diag['abs_z_gt_1_96_rate']:.6f}",
                        "confounding_warning": int(prof["confounding_warning"]),
                    })
                rec["forms"][f"{form_key}:{item_name}" if form_key == "stage5_locked_branch" else form_key] = {
                    "normality": norm_diag,
                    "targets": targets_out,
                }
            view_features.append(rec)

        def _rank_key(rec_item, form_key, target_key):
            prof = rec_item["forms"].get(form_key, {}).get("targets", {}).get(target_key, {})
            val = prof.get("partial_spearman_ctrl_is_tw")
            return abs(val) if val is not None and math.isfinite(val) else -1.0

        rankings = {}
        for t_key in ("m_direction", "w_gap", "ln_w_gap_pos"):
            top_locked = sorted(
                view_features,
                key=lambda r_it: _rank_key(r_it, "stage5_locked", t_key),
                reverse=True,
            )[:25]
            rankings[t_key] = [
                {
                    "column": r_it["column"],
                    "feature_level": r_it["feature_level"],
                    "contains_stock_price": r_it["contains_stock_price"],
                    "uses_prior_price": r_it["uses_prior_price"],
                    "partial_spearman_ctrl_is_tw": r_it["forms"]["stage5_locked"]["targets"][t_key]["partial_spearman_ctrl_is_tw"],
                    "partial_r_ctrl_is_tw": r_it["forms"]["stage5_locked"]["targets"][t_key]["partial_r_ctrl_is_tw"],
                    "r_ipw": r_it["forms"]["stage5_locked"]["targets"][t_key]["r_ipw"],
                    "tb_fold_sign_agree": r_it["forms"]["stage5_locked"]["targets"][t_key]["tb_fold_sign_agree"],
                    "confounding_warning": r_it["forms"]["stage5_locked"]["targets"][t_key]["confounding_warning"],
                }
                for r_it in top_locked
            ]

        results_by_view[vk] = {
            "n_rows": n_rows,
            "n_companies": len(set(company_ids)),
            "n_features_scored": len(view_features),
            "top25_by_abs_partial_spearman_stage5_locked": rankings,
            "features": view_features,
        }

    report = {
        "schema_version": "stage5_feature_target_correlation_v1",
        "generated_at_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mode": "open_q1_18_correlation_audit",
        "authorized_open_quadrants": ledger_info["authorized_open"],
        "closed_open_quadrants": ledger_info["closed_open"],
        "sealed_locked_test_quadrants": ledger_info["sealed_locked_test"],
        "selected_quadrants": selected_quadrants,
        "selected_views": list(selected_views),
        "locked_test_rows_read": 0,
        "post_2018_value_rows_read": 0,
        "views": results_by_view,
    }
    assert_no_private_identifiers(report)
    serialized = json.dumps(report, indent=2, sort_keys=True)
    if HOME_LEAK_RE.search(serialized):
        raise RuntimeError("Privacy violation: detected personal /home/ path in correlation report JSON")

    diag_dir = paths["processed_dir"] / "diagnostics"
    diag_dir.mkdir(parents=True, exist_ok=True)
    out_j = Path(output_json) if output_json else diag_dir / "stage5_feature_target_correlation_q1_18.json"
    out_t = Path(output_tsv) if output_tsv else diag_dir / "stage5_feature_target_correlation_q1_18.tsv"
    out_j.write_text(serialized + "\n", encoding="utf-8")
    if tsv_rows:
        fieldnames = list(tsv_rows[0].keys())
        with open(out_t, "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=fieldnames, delimiter="\t")
            w.writeheader()
            w.writerows(tsv_rows)
    return report


def run_self_test():
    """Runs deterministic SIMULATED verification checks for correlation math, H1 confounding detection, normality diagnostics, and lock refusal. Pure function."""
    np, sp_stats, _, _ = _require_scientific_stack()
    rng = np.random.default_rng(20261219)
    n = 600
    is_tw = np.array([1.0 if i < 360 else 0.0 for i in range(n)], dtype=np.float64)
    cids = [f"SIM_CO_{i % 30:02d}" for i in range(n)]
    tb_ids = np.array([(i * 5) // n for i in range(n)], dtype=np.int64)
    cs_ids = np.array([(i % 30) % 5 for i in range(n)], dtype=np.int64)
    ipw = np.where(is_tw > 0.5, 8.0, 90.0)

    # SIMULATED true signal + SIMULATED pure H1 exchange-confounded decoy
    x_true = rng.normal(0.0, 1.0, size=n)
    w_sim = 0.22 - 0.06 * is_tw + 0.03 * x_true + rng.normal(0.0, 0.03, size=n)
    x_decoy = np.where(is_tw > 0.5, rng.normal(16.0, 0.5, size=n), rng.normal(32.0, 1.0, size=n))

    prof_true = compute_feature_target_correlation_profile(
        x_true,
        w_sim,
        ipw_weights=ipw,
        is_tw=is_tw,
        company_ids=cids,
        tb_fold_ids=tb_ids,
        cs_fold_ids=cs_ids,
        np=np,
        sp_stats=sp_stats,
    )
    prof_decoy = compute_feature_target_correlation_profile(
        x_decoy,
        w_sim,
        ipw_weights=ipw,
        is_tw=is_tw,
        company_ids=cids,
        tb_fold_ids=tb_ids,
        cs_fold_ids=cs_ids,
        np=np,
        sp_stats=sp_stats,
    )
    assert prof_true["partial_r_ctrl_is_tw"] > 0.50, f"Expected strong true signal, got {prof_true}"
    assert prof_true["tb_fold_sign_agree"] == 5, f"Expected 5/5 TB sign stability, got {prof_true}"
    assert prof_decoy["r_unweighted"] > 0.40, f"Expected strong spurious raw decoy r, got {prof_decoy}"
    assert abs(prof_decoy["partial_r_ctrl_is_tw"]) < 0.12, f"Expected near-zero partial r on decoy, got {prof_decoy}"
    assert prof_decoy["confounding_warning"] is True, "Expected confounding_warning on H1 decoy"

    heavy = np.concatenate([rng.normal(0.0, 1.0, size=580), rng.normal(0.0, 50.0, size=20)])
    norm_gauss = compute_normality_and_tail_diagnostics(x_true, np)
    norm_heavy = compute_normality_and_tail_diagnostics(heavy, np)
    assert norm_gauss["normality_verdict"] == "approx_normal", norm_gauss
    assert norm_heavy["normality_verdict"] == "heavy_tail_non_normal", norm_heavy

    cat_t2 = classify_aligned_candidate_features(tier="tier2")
    cat_t1 = classify_aligned_candidate_features(tier="tier1")
    assert len(cat_t2) == 118, f"Expected 118 Tier 2 candidate features, got {len(cat_t2)}"
    assert len(cat_t1) == 119, f"Expected 119 Tier 1 candidate features, got {len(cat_t1)}"

    try:
        parse_score_quadrants_arg("all", ["Q1_18"])
        raise AssertionError("Expected LockViolationError for --score-quadrants all")
    except LockViolationError:
        pass
    return {
        "status": "SIMULATED_SELF_TEST_PASSED",
        "true_partial_r": prof_true["partial_r_ctrl_is_tw"],
        "decoy_raw_r": prof_decoy["r_unweighted"],
        "decoy_partial_r": prof_decoy["partial_r_ctrl_is_tw"],
        "tier2_feature_count": len(cat_t2),
        "tier1_feature_count": len(cat_t1),
    }


def main(argv=None):
    """CLI entry point supporting --self-test (SIMULATED), --dry-run (metadata/lock check), and open-Q1_18 correlation runs."""
    parser = argparse.ArgumentParser(description="Stage 5 lock-compliant input-feature-to-target correlation ranker.")
    parser.add_argument("--repo-root", default=None)
    parser.add_argument("--score-quadrants", default="authorized")
    parser.add_argument("--views", default="tier1,h1,h12,h36,h60")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--output-json", default=None)
    parser.add_argument("--output-tsv", default=None)
    args = parser.parse_args(argv)

    if args.self_test:
        res = run_self_test()
        print(json.dumps(res, indent=2, sort_keys=True))
        return 0

    root = find_repo_root(args.repo_root)
    views = tuple(v.strip() for v in args.views.split(",") if v.strip())
    res = run_feature_target_correlation_audit(
        root,
        score_quadrants_arg=args.score_quadrants,
        views=views,
        dry_run=args.dry_run,
        output_json=args.output_json,
        output_tsv=args.output_tsv,
    )
    if args.dry_run:
        print(json.dumps({k: v for k, v in res.items() if k != "feature_metadata_tier2"}, indent=2, sort_keys=True))
    else:
        compact = {
            "mode": res["mode"],
            "selected_quadrants": res["selected_quadrants"],
            "selected_views": res["selected_views"],
            "locked_test_rows_read": res["locked_test_rows_read"],
            "post_2018_value_rows_read": res["post_2018_value_rows_read"],
            "view_feature_counts": {k: v["n_features_scored"] for k, v in res["views"].items()},
        }
        print(json.dumps(compact, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
