"""Reusable lock-compliant Stage 5 empirical mitigation-selection and pre-cutoff baseline-window diagnostic suite (Suites 7A-7C: G1-19 paired tie-band outlier smoother comparison, 10 pre-cutoff macro baseline windows, inner-CV ridge full-stack optimization, and no-is_TW Hazard #5 scale check strictly on open Q1_18)."""
import argparse
from bisect import bisect_left, bisect_right
import concurrent.futures
import datetime
import json
import math
import multiprocessing
import os
import sys
import time
from pathlib import Path

PIPELINE_DIR = Path(__file__).resolve().parents[1]
if str(PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(PIPELINE_DIR))

from core.calibration_diagnostics import (
    _require_scientific_stack,
    assert_no_private_identifiers,
    compute_calibration_metrics,
)
from core.locks import LockViolationError
from core.paths import build_project_paths, find_repo_root
from core.scoring import (
    Z_50PCT_TWO_SIDED,
    compute_paired_score_difference_se,
    compute_paired_time_block_se,
    select_winner_cheapest_within_50pct_bound,
)
from core.stage5_cross_hazard_interaction_diagnostics import (
    COV_COLS,
    PANEL_A_H1_MACRO_COLS,
    PANEL_A_H3_RATIO_COLS,
    PANEL_A_H4_YIELD_COLS_2,
    PANEL_A_H4_YIELD_COLS_3,
    PANEL_A_HEAVY_MACRO_COLS,
    PANEL_B_US_SEC_RATIO_COLS,
    SUITE6A_HAZARD3_COLS,
    _compute_split_calibration,
    _precompute_view_cv_context,
    build_h2_earnings_yield_fold_features,
    compute_exchange_leakage_probes,
    compute_matrix_collinearity_diagnostics,
    compute_outlier_preservation_metrics,
    load_precutoff_macro_series_by_economy,
)
from core.stage5_hazard_mitigation_diagnostics import (
    HOME_LEAK_RE,
    VIEW_KEYS,
    _load_authorized_open_views_and_suite5,
    _parse_float_opt,
    _robust_center_scale,
    _z_std_pair,
    apply_hazard3_transform,
    inspect_authorized_open_quadrants,
    parse_score_quadrants_arg,
)
from stages.stage3_evaluate import (
    LN10,
    _month_to_int,
    _student_t_log10_pdf,
    fit_hurdle_lognormal_joint,
    score_hurdle_lognormal_joint,
)

ORIGINAL_H3_TRANSFORMS = frozenset({
    "raw_z",
    "winsor_p01_p99",
    "robust_sigmoid",
    "robust_softsign",
    "robust_arctan",
    "robust_asinh",
    "yeo_johnson_softsign",
    "within_month_rank",
})

EXTENDED_H3_TRANSFORMS = (
    "raw_z",
    "winsor_p01_p99",
    "robust_sigmoid",
    "robust_softsign",
    "robust_softsign_c3",
    "robust_arctan",
    "robust_arctan_c3",
    "robust_tanh_c3",
    "robust_asinh",
    "signed_log1p",
    "yeo_johnson_softsign",
    "within_month_rank",
    "train_ecdf_probit",
)

H3_COST_RANK = {
    "raw_z": 1,
    "winsor_p01_p99": 1,
    "robust_sigmoid": 1,
    "robust_softsign": 1,
    "robust_softsign_c3": 1,
    "robust_arctan": 1,
    "robust_arctan_c3": 1,
    "robust_tanh_c3": 1,
    "robust_asinh": 1,
    "signed_log1p": 1,
    "yeo_johnson_softsign": 2,
    "within_month_rank": 2,
    "train_ecdf_probit": 3,
}

FIXED_WINDOW_STARTS = {
    "W0_full_pre_cutoff": "1946-01",
    "W1_50y_1969": "1969-01",
    "W2_1980_weo_era": "1980-01",
    "W3_1995_cbc_yield_era": "1995-01",
    "W4_1999_equity_start": "1999-01",
    "W5_2004_tw_us_overlap": "2004-01",
}

ALL_BASELINE_WINDOW_RULES = (
    "W0_full_pre_cutoff",
    "W1_50y_1969",
    "W2_1980_weo_era",
    "W3_1995_cbc_yield_era",
    "W4_1999_equity_start",
    "W5_2004_tw_us_overlap",
    "W6_per_col_matched_tw_us_start",
    "W7_rolling_10y_causal",
    "W8_rolling_15y_causal",
    "W9_expanding_causal",
)

WINDOW_COST_RANK = {
    "W0_full_pre_cutoff": 1,
    "W1_50y_1969": 1,
    "W2_1980_weo_era": 1,
    "W3_1995_cbc_yield_era": 1,
    "W4_1999_equity_start": 1,
    "W5_2004_tw_us_overlap": 1,
    "W6_per_col_matched_tw_us_start": 2,
    "W7_rolling_10y_causal": 2,
    "W8_rolling_15y_causal": 2,
    "W9_expanding_causal": 2,
}

DEFAULT_RIDGE_GRID = (0.01, 1.0, 10.0, 100.0, 500.0, 2000.0)

SUITE7B_H1_COLS = (
    "imf_gov_revenue_gdp",
    "imf_gov_debt_gdp",
    "imf_gov_balance_gdp",
    "imf_current_account_gdp",
    "imf_gdp_per_capita_usd",
    "gpr_home_country_index",
    "home_10y_yield",
)

SUITE7B_SINGLE_FAMILY_COLS = (
    ("imf_gov_debt_gdp", "gov_debt_gdp"),
    ("imf_current_account_gdp", "housing_trade_money_fx"),
    ("gpr_home_country_index", "uncertainty_epu_gpr_stage4"),
    ("home_10y_yield", "home_yield_curve_level"),
    ("home_cb_balance_sheet_12m_pct", "cb_liquidity_tw_us"),
)

SUITE7C_H1_WINDOWS = (
    "W0_full_pre_cutoff",
    "W1_50y_1969",
    "W6_per_col_matched_tw_us_start",
    "W5_2004_tw_us_overlap",
    "W8_rolling_15y_causal",
)

SUITE7C_H2_METHODS = ("symmetric_censored", "piecewise_centered")

SUITE7C_H3_TRANSFORMS = (
    "robust_softsign",
    "robust_softsign_c3",
    "robust_arctan",
    "yeo_johnson_softsign",
    "train_ecdf_probit",
    "winsor_p01_p99",
)

PANEL_B_RIDGE_H2_METHODS = ("full_continuous", "symmetric_censored")

PANEL_B_RIDGE_H3_TRANSFORMS = (
    "robust_softsign",
    "robust_softsign_c3",
    "robust_arctan",
    "yeo_johnson_softsign",
    "train_ecdf_probit",
    "winsor_p01_p99",
    "within_month_rank",
)


def _rank_distinct_stats(v_te_a, pre_te, sp_stats, np):
    """Computes test rank correlation and distinctness ratio vs raw test values. Pure function."""
    n_uniq_raw = int(np.unique(v_te_a).size)
    n_uniq_pre = int(np.unique(pre_te).size)
    distinct_ratio = float(n_uniq_pre / max(1, n_uniq_raw))
    if n_uniq_raw <= 1 or n_uniq_pre <= 1:
        rho = None
    else:
        res_rho = sp_stats.spearmanr(v_te_a, pre_te)
        rho_val = float(res_rho.statistic)
        rho = rho_val if math.isfinite(rho_val) else None
    return rho, distinct_ratio


def apply_extended_hazard3_transform(transform_name, v_tr, v_te, tr_rows, te_rows, np, sp_stats):
    """Applies any of the 13 Hazard #3 outlier transforms strictly fitted on `v_tr` and computes full test metrics. Pure function."""
    v_tr_a = np.asarray(v_tr, dtype=np.float64).ravel()
    v_te_a = np.asarray(v_te, dtype=np.float64).ravel()

    if transform_name in ORIGINAL_H3_TRANSFORMS:
        base_res = apply_hazard3_transform(transform_name, v_tr_a, v_te_a, tr_rows, te_rows, np, sp_stats)
        if base_res.get("status") != "ok":
            return base_res
        ol = compute_outlier_preservation_metrics(
            v_tr_a,
            v_te_a,
            base_res["pre_tr"],
            base_res["pre_te"],
            tr_rows,
            te_rows,
            np,
            sp_stats,
        )
        return {**base_res, **ol}

    med, rscale = _robust_center_scale(v_tr_a, np)
    zrob_tr = (v_tr_a - med) / rscale
    zrob_te = (v_te_a - med) / rscale
    meta = {"robust_median": med, "robust_scale": rscale}
    boundary_ties_te = 0

    if transform_name == "robust_softsign_c3":
        u_tr = zrob_tr / 3.0
        u_te = zrob_te / 3.0
        pre_tr = u_tr / (1.0 + np.abs(u_tr))
        pre_te = u_te / (1.0 + np.abs(u_te))
        boundary_ties_te = int(np.sum((pre_te <= -1.0) | (pre_te >= 1.0)))
        X_tr, X_te = _z_std_pair(pre_tr, pre_te, np)
    elif transform_name == "robust_arctan_c3":
        inv_half_pi = 2.0 / math.pi
        pre_tr = inv_half_pi * np.arctan(zrob_tr / 3.0)
        pre_te = inv_half_pi * np.arctan(zrob_te / 3.0)
        boundary_ties_te = int(np.sum((pre_te <= -1.0) | (pre_te >= 1.0)))
        X_tr, X_te = _z_std_pair(pre_tr, pre_te, np)
    elif transform_name == "robust_tanh_c3":
        pre_tr = np.tanh(zrob_tr / 3.0)
        pre_te = np.tanh(zrob_te / 3.0)
        boundary_ties_te = int(np.sum((pre_te <= -1.0) | (pre_te >= 1.0)))
        X_tr, X_te = _z_std_pair(pre_tr, pre_te, np)
    elif transform_name == "signed_log1p":
        pre_tr = np.sign(zrob_tr) * np.log1p(np.abs(zrob_tr))
        pre_te = np.sign(zrob_te) * np.log1p(np.abs(zrob_te))
        X_tr, X_te = _z_std_pair(pre_tr, pre_te, np)
    elif transform_name == "train_ecdf_probit":
        n_tr = int(v_tr_a.size)
        if n_tr < 2:
            return {"status": "insufficient_rows"}
        uniq_x, counts = np.unique(v_tr_a, return_counts=True)
        if uniq_x.size < 2:
            pre_tr = np.zeros_like(v_tr_a, dtype=np.float64)
            pre_te = np.zeros_like(v_te_a, dtype=np.float64)
        else:
            cum = np.cumsum(counts)
            prev_cum = cum - counts
            u_uniq = np.clip(
                (prev_cum + 0.5 * counts) / float(n_tr),
                1.0 / (2.0 * float(n_tr)),
                1.0 - 1.0 / (2.0 * float(n_tr)),
            )
            z_uniq = sp_stats.norm.ppf(u_uniq)
            x_lo = float(uniq_x[0])
            x_hi = float(uniq_x[-1])
            z_lo = float(z_uniq[0])
            z_hi = float(z_uniq[-1])

            def _map_ecdf(arr):
                mapped = np.interp(arr, uniq_x, z_uniq)
                lo_m = arr < x_lo
                hi_m = arr > x_hi
                if np.any(lo_m):
                    mapped[lo_m] = z_lo - np.log1p((x_lo - arr[lo_m]) / rscale)
                if np.any(hi_m):
                    mapped[hi_m] = z_hi + np.log1p((arr[hi_m] - x_hi) / rscale)
                return mapped

            pre_tr = _map_ecdf(v_tr_a)
            pre_te = _map_ecdf(v_te_a)
        meta["n_unique_train"] = int(uniq_x.size)
        X_tr, X_te = _z_std_pair(pre_tr, pre_te, np)
    else:
        raise ValueError(f"Unknown extended Hazard #3 transform: {transform_name!r}")

    if not np.all(np.isfinite(X_tr)) or not np.all(np.isfinite(X_te)):
        return {"status": "nonfinite_transformed"}

    rho, distinct_ratio = _rank_distinct_stats(v_te_a, pre_te, sp_stats, np)
    ol = compute_outlier_preservation_metrics(v_tr_a, v_te_a, pre_tr, pre_te, tr_rows, te_rows, np, sp_stats)
    return {
        "status": "ok",
        "pre_tr": pre_tr,
        "pre_te": pre_te,
        "X_tr": X_tr,
        "X_te": X_te,
        "test_spearman_rho_vs_raw": rho,
        "test_exact_boundary_ties": boundary_ties_te,
        "test_distinct_ratio": distinct_ratio,
        "meta": meta,
        **ol,
    }


def _filter_sorted_series(pairs, *, cutoff_int, exclude_min_int=None, exclude_max_int=None, exclude_set=None):
    """Filters and sorts `(month_int, value)` pairs `<= cutoff_int` excluding any purged TB months. Pure function."""
    has_range = exclude_min_int is not None and exclude_max_int is not None
    lo_ex = int(exclude_min_int) if has_range else 0
    hi_ex = int(exclude_max_int) if has_range else -1
    kept = []
    for m_int, val in pairs:
        if m_int > cutoff_int:
            continue
        if has_range and lo_ex <= m_int <= hi_ex:
            continue
        if exclude_set is not None and m_int in exclude_set:
            continue
        if math.isfinite(val):
            kept.append((int(m_int), float(val)))
    kept.sort(key=lambda p: p[0])
    return kept


def _two_pass_mean_sd(vals):
    """Computes exact two-pass `(mean, population_sd)` returning `None` if `< 2` values or `sd <= 1e-12`. Pure function."""
    n = len(vals)
    if n < 2:
        return None
    mu = math.fsum(vals) / n
    var = math.fsum((x - mu) ** 2 for x in vals) / n
    sd = math.sqrt(max(0.0, var))
    if not (math.isfinite(mu) and math.isfinite(sd)) or sd <= 1e-12:
        return None
    return mu, sd


def _row_month_str(row):
    """Extracts canonical buy/reference `YYYY-MM` month string from Tier-1 or Tier-2 row. Pure function."""
    return str(row.get("buy_month") or row.get("month") or "").strip()


def _row_eco_code(row):
    """Extracts home economy ISO2 code with exchange fallback. Pure function."""
    return str(row.get("home_economy_iso2") or row.get("jurisdiction_exchange") or "").strip()


def compute_windowed_macro_transform(
    macro_series_by_eco,
    window_rule,
    cols,
    tr_rows,
    te_rows,
    *,
    exclude_min_int=None,
    exclude_max_int=None,
    exclude_month_ints=None,
    cutoff_month="2018-12",
    np=None,
    min_causal_obs=12,
):
    """Computes within-economy macro z-scores under fixed or causal pre-cutoff window rules without test leakage. Pure function."""
    if window_rule not in ALL_BASELINE_WINDOW_RULES:
        raise ValueError(f"Unsupported baseline window_rule: {window_rule!r}")
    if np is None:
        np, _, _, _ = _require_scientific_stack()
    cutoff_int = _month_to_int(str(cutoff_month))
    ex_set = set(exclude_month_ints) if exclude_month_ints is not None else None
    col_tuple = tuple(cols)

    # Filter series once per economy/column (causal windows NEVER see purge-independent post-month data anyway; fixed windows purge TB blocks)
    filtered = {}
    for eco in sorted(macro_series_by_eco):
        eco_map = macro_series_by_eco[eco]
        filtered[eco] = {}
        for col in col_tuple:
            pairs = eco_map.get(col, ())
            s_pairs = _filter_sorted_series(
                pairs,
                cutoff_int=cutoff_int,
                exclude_min_int=exclude_min_int,
                exclude_max_int=exclude_max_int,
                exclude_set=ex_set,
            )
            filtered[eco][col] = ([p[0] for p in s_pairs], [p[1] for p in s_pairs])

    # Fixed windows: compute per-(eco, col) stationary `(mean, sd)`
    fixed_stats = {}
    matched_starts = {}
    if window_rule in FIXED_WINDOW_STARTS or window_rule == "W6_per_col_matched_tw_us_start":
        for col in col_tuple:
            if window_rule in FIXED_WINDOW_STARTS:
                start_int = _month_to_int(FIXED_WINDOW_STARTS[window_rule])
            else:
                tw_m = filtered.get("TW", {}).get(col, ([], []))[0]
                us_m = filtered.get("US", {}).get(col, ([], []))[0]
                if tw_m and us_m:
                    start_int = max(tw_m[0], us_m[0])
                elif tw_m:
                    start_int = tw_m[0]
                elif us_m:
                    start_int = us_m[0]
                else:
                    start_int = _month_to_int("1946-01")
            matched_starts[col] = start_int
            for eco, eco_cols in filtered.items():
                ms, vs = eco_cols[col]
                idx0 = bisect_left(ms, start_int)
                st = _two_pass_mean_sd(vs[idx0:])
                if st is not None:
                    fixed_stats.setdefault(eco, {})[col] = (st[0], st[1], len(vs) - idx0)

    # Causal rolling/expanding cache keyed by (eco, col, m_int)
    causal_cache = {}

    def _causal_stats(eco, col, m_int):
        ckey = (eco, col, m_int)
        if ckey in causal_cache:
            return causal_cache[ckey]
        ms, vs = filtered.get(eco, {}).get(col, ([], []))
        hi = bisect_right(ms, m_int)
        if window_rule == "W9_expanding_causal":
            if hi < min_causal_obs:
                causal_cache[ckey] = None
                return None
            st = _two_pass_mean_sd(vs[:hi])
            res = (st[0], st[1], hi) if st is not None else None
            causal_cache[ckey] = res
            return res

        lookback = 119 if window_rule == "W7_rolling_10y_causal" else 179
        lo = bisect_left(ms, m_int - lookback, 0, hi)
        if (hi - lo) < 24:
            lo = 0
        if (hi - lo) < min_causal_obs:
            causal_cache[ckey] = None
            return None
        st = _two_pass_mean_sd(vs[lo:hi])
        res = (st[0], st[1], hi - lo) if st is not None else None
        causal_cache[ckey] = res
        return res

    def _fill_rows(rows_sub):
        n_sub = len(rows_sub)
        p_sub = len(col_tuple)
        Z = np.full((n_sub, p_sub), math.nan, dtype=np.float64)
        valid = np.ones(n_sub, dtype=bool)
        if p_sub == 0:
            return Z, valid
        for i, row in enumerate(rows_sub):
            eco = _row_eco_code(row)
            m_int = _month_to_int(_row_month_str(row))
            row_ok = True
            for j, col in enumerate(col_tuple):
                val = _parse_float_opt(row.get(col))
                if val is None:
                    row_ok = False
                    continue
                if window_rule in FIXED_WINDOW_STARTS or window_rule == "W6_per_col_matched_tw_us_start":
                    st = fixed_stats.get(eco, {}).get(col)
                else:
                    st = _causal_stats(eco, col, m_int)
                if st is None:
                    row_ok = False
                    continue
                Z[i, j] = (val - st[0]) / st[1]
            if not row_ok:
                valid[i] = False
        return Z, valid

    Z_tr, valid_tr = _fill_rows(tr_rows)
    Z_te, valid_te = _fill_rows(te_rows)
    meta = {
        "window_rule": window_rule,
        "matched_starts": {c: int(v) for c, v in matched_starts.items()},
        "n_tr_valid": int(np.sum(valid_tr)),
        "n_te_valid": int(np.sum(valid_te)),
    }
    return Z_tr, Z_te, valid_tr, valid_te, meta


def _prepare_fixed_and_causal_window_stats(macro_series_by_eco, cols, *, cutoff_month="2018-12", exclude_min_int=None, exclude_max_int=None, exclude_month_ints=None):
    """Precomputes fast lookup structures across ALL 10 window rules for one purged CV split. Pure function."""
    cutoff_int = _month_to_int(str(cutoff_month))
    ex_set = set(exclude_month_ints) if exclude_month_ints is not None else None
    filtered = {}
    for eco in sorted(macro_series_by_eco):
        eco_map = macro_series_by_eco[eco]
        filtered[eco] = {}
        for col in cols:
            s_pairs = _filter_sorted_series(
                eco_map.get(col, ()),
                cutoff_int=cutoff_int,
                exclude_min_int=exclude_min_int,
                exclude_max_int=exclude_max_int,
                exclude_set=ex_set,
            )
            filtered[eco][col] = ([p[0] for p in s_pairs], [p[1] for p in s_pairs])

    fixed_by_rule = {}
    for rule in tuple(FIXED_WINDOW_STARTS) + ("W6_per_col_matched_tw_us_start",):
        f_map = {}
        for col in cols:
            if rule in FIXED_WINDOW_STARTS:
                start_int = _month_to_int(FIXED_WINDOW_STARTS[rule])
            else:
                tw_m = filtered.get("TW", {}).get(col, ([], []))[0]
                us_m = filtered.get("US", {}).get(col, ([], []))[0]
                if tw_m and us_m:
                    start_int = max(tw_m[0], us_m[0])
                elif tw_m:
                    start_int = tw_m[0]
                elif us_m:
                    start_int = us_m[0]
                else:
                    start_int = _month_to_int("1946-01")
            for eco, eco_cols in filtered.items():
                ms, vs = eco_cols[col]
                idx0 = bisect_left(ms, start_int)
                st = _two_pass_mean_sd(vs[idx0:])
                if st is not None:
                    f_map.setdefault(eco, {})[col] = (st[0], st[1], len(vs) - idx0)
        fixed_by_rule[rule] = f_map

    causal_cache = {}

    def get_causal(rule, eco, col, m_int, min_obs=12):
        ckey = (rule, eco, col, m_int)
        if ckey in causal_cache:
            return causal_cache[ckey]
        ms, vs = filtered.get(eco, {}).get(col, ([], []))
        hi = bisect_right(ms, m_int)
        if rule == "W9_expanding_causal":
            if hi < min_obs:
                causal_cache[ckey] = None
                return None
            st = _two_pass_mean_sd(vs[:hi])
            res = (st[0], st[1], hi) if st is not None else None
            causal_cache[ckey] = res
            return res
        lookback = 119 if rule == "W7_rolling_10y_causal" else 179
        lo = bisect_left(ms, m_int - lookback, 0, hi)
        if (hi - lo) < 24:
            lo = 0
        if (hi - lo) < min_obs:
            causal_cache[ckey] = None
            return None
        st = _two_pass_mean_sd(vs[lo:hi])
        res = (st[0], st[1], hi - lo) if st is not None else None
        causal_cache[ckey] = res
        return res

    return {"fixed_by_rule": fixed_by_rule, "get_causal": get_causal}


def _build_macro_matrix_from_window_cache(ctx, cols, win_prep, rule, tr_idxs, te_idxs, np, sp_stats, *, smooth_cols=(), smooth_transform="robust_softsign"):
    """Builds `(X_tr, X_te)` for `rule` using cached per-split fixed/causal stats. Pure function."""
    ecos = ctx["ecos"]
    parsed = ctx["parsed_cols"]
    rows = ctx["rows"]
    smooth_set = set(smooth_cols)
    f_stats = win_prep["fixed_by_rule"].get(rule)
    get_causal = win_prep["get_causal"]

    def _fill(idxs):
        M = np.empty((len(idxs), len(cols)), dtype=np.float64)
        for j, col in enumerate(cols):
            arr = parsed[col][idxs]
            for i, g_raw in enumerate(idxs):
                g_i = int(g_raw)
                v = float(arr[i])
                if not math.isfinite(v):
                    M[i, j] = math.nan
                    continue
                eco = ecos[g_i]
                if f_stats is not None:
                    st = f_stats.get(eco, {}).get(col)
                else:
                    m_int = _month_to_int(_row_month_str(rows[g_i]))
                    st = get_causal(rule, eco, col, m_int)
                if st is None:
                    M[i, j] = math.nan
                else:
                    M[i, j] = (v - st[0]) / st[1]
        return M

    X_tr = _fill(tr_idxs)
    X_te = _fill(te_idxs)
    if not np.all(np.isfinite(X_tr)) or not np.all(np.isfinite(X_te)):
        return None, None
    if smooth_set:
        tr_rows = [rows[int(i)] for i in tr_idxs]
        te_rows = [rows[int(i)] for i in te_idxs]
        for j, col in enumerate(cols):
            if col not in smooth_set:
                continue
            t_res = apply_extended_hazard3_transform(smooth_transform, X_tr[:, j], X_te[:, j], tr_rows, te_rows, np, sp_stats)
            if t_res.get("status") != "ok":
                return None, None
            X_tr[:, j] = t_res["X_tr"][:, 0]
            X_te[:, j] = t_res["X_te"][:, 0]
    return X_tr, X_te


def select_inner_cv_ridge_lambda(
    X_tr,
    m_tr,
    w_tr,
    tr_rows,
    cv_kind,
    horizon_months,
    ridge_grid=DEFAULT_RIDGE_GRID,
    np=None,
):
    """Selects optimal `ridge_lambda` on `ridge_grid` strictly within training rows via fast closed-form 3-fold inner CV. Pure function."""
    if np is None:
        np, _, _, _ = _require_scientific_stack()
    grid = tuple(float(lam) for lam in ridge_grid if math.isfinite(float(lam)) and float(lam) >= 0.0)
    if not grid:
        grid = DEFAULT_RIDGE_GRID
    X_arr = np.asarray(X_tr, dtype=np.float64)
    m_arr = np.asarray(m_tr, dtype=np.float64).ravel()
    w_arr = np.asarray(w_tr, dtype=np.float64).ravel()
    n = int(m_arr.size)
    if X_arr.ndim == 1:
        X_arr = X_arr.reshape(n, 1)
    p = int(X_arr.shape[1])
    if p == 0 or n < 15:
        return grid[0], {"status": "skipped_small_or_empty", "selected_lambda": grid[0]}

    # Build deterministic 3-fold (or 2-fold fallback) inner splits inside tr_rows
    inner_splits = []
    if cv_kind == "cs":
        uniq_eids = sorted({str(r["entity_id"]) for r in tr_rows})
        if len(uniq_eids) >= 6:
            fmap = {eid: idx % 3 for idx, eid in enumerate(uniq_eids)}
            r_fold = np.array([fmap[str(r["entity_id"])] for r in tr_rows], dtype=np.int64)
            for k in range(3):
                te_m = r_fold == k
                tr_m = ~te_m
                if int(np.sum(tr_m)) >= max(10, p + 3) and int(np.sum(te_m)) >= 3 and int(np.sum(w_arr[tr_m] > 0.0)) >= 3:
                    inner_splits.append((np.flatnonzero(tr_m), np.flatnonzero(te_m)))
    else:
        b_ints = np.array([_month_to_int(_row_month_str(r)) for r in tr_rows], dtype=np.int64)
        s_ints = np.array([_month_to_int(str(r.get("sell_month") or r.get("month") or "")) for r in tr_rows], dtype=np.int64)
        uniq_s = sorted(set(int(s) for s in s_ints))
        n_blk = 3 if len(uniq_s) >= 6 else (2 if len(uniq_s) >= 4 else 1)
        if n_blk >= 2:
            for nb_try in (n_blk, 2):
                cand_splits = []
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
                    if int(np.sum(tr_m)) >= max(10, p + 3) and int(np.sum(te_m)) >= 3 and int(np.sum(w_arr[tr_m] > 0.0)) >= 3:
                        cand_splits.append((np.flatnonzero(tr_m), np.flatnonzero(te_m)))
                if len(cand_splits) >= 2:
                    inner_splits = cand_splits
                    break

    if len(inner_splits) < 2:
        fallback = 10.0 if 10.0 in grid else grid[min(2, len(grid) - 1)]
        return fallback, {"status": "fallback_insufficient_inner_folds", "selected_lambda": fallback}

    # Precompute centered Gram matrices & projections per inner fold for O(1) lambda sweeps
    prepared_inner = []
    pos_all = w_arr > 0.0
    z_all = np.zeros(n, dtype=np.float64)
    if np.any(pos_all):
        z_all[pos_all] = np.log(w_arr[pos_all])

    for i_tr, i_va in inner_splits:
        X_itr = X_arr[i_tr]
        X_iva = X_arr[i_va]
        mu_x = X_itr.mean(axis=0)
        sd_x = X_itr.std(axis=0)
        sd_x = np.where(sd_x < 1e-12, 1.0, sd_x)
        Z_itr = (X_itr - mu_x[None, :]) / sd_x[None, :]
        Z_iva = (X_iva - mu_x[None, :]) / sd_x[None, :]

        m_itr = m_arr[i_tr]
        m_iva = m_arr[i_va]
        mu_m0 = float(np.mean(m_itr))
        m_ctr = m_itr - mu_m0
        z_mean_m = Z_itr.mean(axis=0)
        Zm_c = Z_itr - z_mean_m[None, :]
        gram_m = Zm_c.T @ Zm_c
        rhs_m = Zm_c.T @ m_ctr

        w_itr = w_arr[i_tr]
        pos_itr = w_itr > 0.0
        n_pos_tr = int(np.sum(pos_itr))
        p0_hat = ((len(i_tr) - n_pos_tr) + 0.5) / (len(i_tr) + 1.0)
        Z_pos = Z_itr[pos_itr]
        z_pos = z_all[i_tr][pos_itr]
        mu_z0 = float(np.mean(z_pos))
        z_ctr = z_pos - mu_z0
        z_mean_z = Z_pos.mean(axis=0)
        Zz_c = Z_pos - z_mean_z[None, :]
        gram_z = Zz_c.T @ Zz_c
        rhs_z = Zz_c.T @ z_ctr

        prepared_inner.append({
            "Z_itr": Z_itr,
            "Z_iva": Z_iva,
            "Z_pos": Z_pos,
            "m_itr": m_itr,
            "m_iva": m_iva,
            "mu_m0": mu_m0,
            "z_mean_m": z_mean_m,
            "gram_m": gram_m,
            "rhs_m": rhs_m,
            "p0_hat": p0_hat,
            "z_pos": z_pos,
            "mu_z0": mu_z0,
            "z_mean_z": z_mean_z,
            "gram_z": gram_z,
            "rhs_z": rhs_z,
            "w_iva": w_arr[i_va],
            "z_iva": z_all[i_va],
        })

    eye_p = np.eye(p, dtype=np.float64)
    mean_scores_by_lam = {}
    best_lam = grid[0]
    best_ll = -float("inf")
    var_floor = 1e-6

    for lam in grid:
        fold_lls = []
        reg_p = lam * eye_p
        ok_lam = True
        for f_in in prepared_inner:
            try:
                beta_m = np.linalg.solve(f_in["gram_m"] + reg_p, f_in["rhs_m"])
                b0_m = f_in["mu_m0"] - float(np.dot(f_in["z_mean_m"], beta_m))
                res_m_tr = f_in["m_itr"] - (b0_m + (f_in["Z_itr"] @ beta_m))
                var_m = max(float(np.mean(res_m_tr * res_m_tr)), var_floor)

                beta_z = np.linalg.solve(f_in["gram_z"] + reg_p, f_in["rhs_z"])
                b0_z = f_in["mu_z0"] - float(np.dot(f_in["z_mean_z"], beta_z))
                res_z_tr = f_in["z_pos"] - (b0_z + (f_in["Z_pos"] @ beta_z))
                var_z = max(float(np.mean(res_z_tr * res_z_tr)), var_floor)
            except np.linalg.LinAlgError:
                ok_lam = False
                break

            pred_m_va = b0_m + (f_in["Z_iva"] @ beta_m)
            err_m_va = f_in["m_iva"] - pred_m_va
            ll_m = (-0.5 * math.log(2.0 * math.pi * var_m) - 0.5 * (err_m_va * err_m_va) / var_m) / LN10

            pred_z_va = b0_z + (f_in["Z_iva"] @ beta_z)
            p0 = f_in["p0_hat"]
            ll_w = np.full(pred_z_va.size, math.log10(p0), dtype=np.float64)
            pos_va = f_in["w_iva"] > 0.0
            if np.any(pos_va):
                z_obs = f_in["z_iva"][pos_va]
                ll_pos = -z_obs - 0.5 * math.log(2.0 * math.pi * var_z) - 0.5 * ((z_obs - pred_z_va[pos_va]) ** 2) / var_z
                ll_w[pos_va] = math.log10(1.0 - p0) + (ll_pos / LN10)

            mean_fold_ll = float(np.mean(ll_m + ll_w))
            if not math.isfinite(mean_fold_ll):
                ok_lam = False
                break
            fold_lls.append(mean_fold_ll)

        if ok_lam and len(fold_lls) == len(prepared_inner):
            avg_ll = math.fsum(fold_lls) / len(fold_lls)
            mean_scores_by_lam[lam] = avg_ll
            if avg_ll > best_ll:
                best_ll = avg_ll
                best_lam = lam

    if not math.isfinite(best_ll):
        best_lam = 10.0 if 10.0 in grid else grid[min(2, len(grid) - 1)]

    return best_lam, {
        "status": "ok",
        "selected_lambda": best_lam,
        "best_inner_ll": (best_ll if math.isfinite(best_ll) else None),
        "n_inner_folds": len(prepared_inner),
        "scores_by_lambda": {str(k): v for k, v in mean_scores_by_lam.items()},
    }


def fit_and_score_heteroscedastic_scale_diagnostic(
    X_tr,
    S_tr,
    m_tr,
    w_tr,
    X_te,
    S_te,
    m_te,
    w_te,
    *,
    ridge_lambda=10.0,
    fixed_m_df=None,
    scale_ridge=10.0,
    np=None,
    sp_stats=None,
):
    """Evaluates continuous-covariate Hazard #5 scale modeling (zero `is_TW`) on top of Option 2A mean fits. Pure function."""
    if np is None or sp_stats is None:
        np, sp_stats, _, _ = _require_scientific_stack()
    X_tr_a = np.asarray(X_tr, dtype=np.float64)
    X_te_a = np.asarray(X_te, dtype=np.float64)
    S_tr_a = np.asarray(S_tr, dtype=np.float64)
    S_te_a = np.asarray(S_te, dtype=np.float64)
    m_tr_a = np.asarray(m_tr, dtype=np.float64).ravel()
    w_tr_a = np.asarray(w_tr, dtype=np.float64).ravel()
    m_te_a = np.asarray(m_te, dtype=np.float64).ravel()
    w_te_a = np.asarray(w_te, dtype=np.float64).ravel()

    mod_homo = fit_hurdle_lognormal_joint(
        X_tr_a,
        m_tr_a,
        w_tr_a,
        ridge_lambda=float(ridge_lambda),
        m_distribution="student_t",
        fixed_m_df=fixed_m_df,
    )
    sc_homo = score_hurdle_lognormal_joint(mod_homo, X_te_a, m_te_a, w_te_a)

    # Fit training residuals on homoscedastic mean equations
    sc_tr = score_hurdle_lognormal_joint(mod_homo, X_tr_a, m_tr_a, w_tr_a)
    r_m_tr = m_tr_a - sc_tr["pred_m"]

    n_tr = int(m_tr_a.size)
    n_te = int(m_te_a.size)
    p_mod = int(mod_homo["n_features"])
    if p_mod > 0:
        Z_tr_x = (X_tr_a - mod_homo["mu_x"][None, :]) / mod_homo["sd_x"][None, :]
        pred_z_tr = mod_homo["beta_z"][0] + (Z_tr_x @ mod_homo["beta_z"][1:])
        Z_te_x = (X_te_a - mod_homo["mu_x"][None, :]) / mod_homo["sd_x"][None, :]
        pred_z_te = mod_homo["beta_z"][0] + (Z_te_x @ mod_homo["beta_z"][1:])
    else:
        pred_z_tr = np.full(n_tr, float(mod_homo["beta_z"][0]), dtype=np.float64)
        pred_z_te = np.full(n_te, float(mod_homo["beta_z"][0]), dtype=np.float64)

    # Standardize continuous scale covariates strictly on training rows
    mu_s = S_tr_a.mean(axis=0)
    sd_s = S_tr_a.std(axis=0)
    sd_s = np.where(sd_s < 1e-12, 1.0, sd_s)
    Zs_tr = (S_tr_a - mu_s[None, :]) / sd_s[None, :]
    Zs_te = (S_te_a - mu_s[None, :]) / sd_s[None, :]
    q_s = int(Zs_tr.shape[1])

    # Ridge fit log(sigma_m) ~ Zs_tr
    log_abs_rm = 0.5 * np.log((r_m_tr * r_m_tr) + 1e-8)
    mu_lm0 = float(np.mean(log_abs_rm))
    Zs_tr_c = Zs_tr - Zs_tr.mean(axis=0)[None, :]
    eye_s = float(scale_ridge) * np.eye(q_s, dtype=np.float64)
    beta_sm = np.linalg.solve((Zs_tr_c.T @ Zs_tr_c) + eye_s, Zs_tr_c.T @ (log_abs_rm - mu_lm0))
    raw_log_sm_tr = np.clip((Zs_tr - Zs_tr.mean(axis=0)[None, :]) @ beta_sm, -1.4, 1.4)
    raw_log_sm_te = np.clip((Zs_te - Zs_tr.mean(axis=0)[None, :]) @ beta_sm, -1.4, 1.4)
    mult_m_tr = np.clip(np.exp(raw_log_sm_tr), 0.25, 4.0)
    mult_m_te = np.clip(np.exp(raw_log_sm_te), 0.25, 4.0)

    # Match conditional Student-t scale variance via weighted EM updates
    nu_m = float(mod_homo["m_df"])
    norm_r_sq = (r_m_tr * r_m_tr) / (mult_m_tr * mult_m_tr)
    v_m0 = max(float(mod_homo["var_m"]), 1e-6)
    for _ in range(10):
        u_em = (nu_m + 1.0) / (nu_m + (norm_r_sq / v_m0))
        v_m0 = max(float(np.mean(u_em * norm_r_sq)), 1e-6)
    var_m_te_i = v_m0 * (mult_m_te * mult_m_te)

    # Ridge fit log(sigma_z) ~ Zs_tr on positive w > 0 rows
    pos_tr = w_tr_a > 0.0
    pos_te = w_te_a > 0.0
    r_z_tr = np.log(w_tr_a[pos_tr]) - pred_z_tr[pos_tr]
    log_abs_rz = 0.5 * np.log((r_z_tr * r_z_tr) + 1e-8)
    mu_lz0 = float(np.mean(log_abs_rz))
    Zs_pos = Zs_tr[pos_tr]
    Zs_pos_mean = Zs_pos.mean(axis=0)
    Zs_pos_c = Zs_pos - Zs_pos_mean[None, :]
    beta_sz = np.linalg.solve((Zs_pos_c.T @ Zs_pos_c) + eye_s, Zs_pos_c.T @ (log_abs_rz - mu_lz0))
    raw_log_sz_tr = np.clip((Zs_pos - Zs_pos_mean[None, :]) @ beta_sz, -1.4, 1.4)
    raw_log_sz_te = np.clip((Zs_te - Zs_pos_mean[None, :]) @ beta_sz, -1.4, 1.4)
    mult_z_tr = np.clip(np.exp(raw_log_sz_tr), 0.25, 4.0)
    mult_z_te = np.clip(np.exp(raw_log_sz_te), 0.25, 4.0)
    v_z0 = max(float(np.mean((r_z_tr / mult_z_tr) ** 2)), 1e-6)
    var_z_te_i = v_z0 * (mult_z_te * mult_z_te)

    err_m_te = m_te_a - sc_homo["pred_m"]
    m_log10_het = _student_t_log10_pdf(err_m_te, nu_m, var_m_te_i)

    p0 = float(mod_homo["p0_hat"])
    w_log10_het = np.full(n_te, math.log10(p0), dtype=np.float64)
    if np.any(pos_te):
        z_obs = np.log(w_te_a[pos_te])
        vz_pos = var_z_te_i[pos_te]
        ll_pos = -z_obs - 0.5 * np.log(2.0 * math.pi * vz_pos) - 0.5 * ((z_obs - pred_z_te[pos_te]) ** 2) / vz_pos
        w_log10_het[pos_te] = math.log10(1.0 - p0) + (ll_pos / LN10)

    pit_m_homo = sp_stats.t.cdf(err_m_te / math.sqrt(float(mod_homo["var_m"])), df=nu_m)
    pit_m_het = sp_stats.t.cdf(err_m_te / np.sqrt(var_m_te_i), df=nu_m)
    pit_w_homo = sp_stats.norm.cdf((np.log(w_te_a[pos_te]) - pred_z_te[pos_te]) / math.sqrt(float(mod_homo["var_z"]))) if np.any(pos_te) else np.zeros(0)
    pit_w_het = sp_stats.norm.cdf((np.log(w_te_a[pos_te]) - pred_z_te[pos_te]) / np.sqrt(var_z_te_i[pos_te])) if np.any(pos_te) else np.zeros(0)

    return {
        "homo_joint_log10": sc_homo["joint_log10"],
        "homo_m_log10": sc_homo["m_log10"],
        "homo_w_log10": sc_homo["w_log10"],
        "het_joint_log10": m_log10_het + w_log10_het,
        "het_m_log10": m_log10_het,
        "het_w_log10": w_log10_het,
        "pit_m_homo": pit_m_homo,
        "pit_m_het": pit_m_het,
        "pit_w_homo": pit_w_homo,
        "pit_w_het": pit_w_het,
        "pos_te_mask": pos_te,
        "pred_m": sc_homo["pred_m"],
        "pred_z_te": pred_z_te,
        "pred_w_med": np.exp(pred_z_te),
        "pred_w_mean_homo": (1.0 - p0) * np.exp(pred_z_te + 0.5 * float(mod_homo["var_z"])),
        "pred_w_mean_het": (1.0 - p0) * np.exp(pred_z_te + 0.5 * var_z_te_i),
        "p0_hat": p0,
    }


def _evaluate_candidate_dual_cv(
    ctx,
    feature_mats_by_split,
    *,
    horizon_months,
    use_inner_cv_ridge=False,
    fixed_ridge_lambda=1e-4,
    ridge_grid=DEFAULT_RIDGE_GRID,
    compute_calibration=False,
    compute_probes=True,
    np,
    sp_stats,
):
    """Evaluates one candidate under dual CV (`CS` + purged `TB`), returning aggregate metrics PLUS temporary company dicts for G1-19 pairing. Pure function."""
    m_arr = ctx["m_arr"]
    w_arr = ctx["w_arr"]
    is_tw_arr = ctx["is_tw_arr"]
    rows = ctx["rows"]
    h_i = int(horizon_months)

    split_summaries = {}
    paired_inputs = {}
    for sp_name in ("cs", "tb"):
        sp_prep = ctx["splits"][sp_name]
        if sp_prep["status"] != "ok":
            split_summaries[sp_name] = {"status": sp_prep["status"]}
            continue
        mats = feature_mats_by_split.get(sp_name, [])
        if len(mats) != len(sp_prep["folds"]):
            split_summaries[sp_name] = {"status": "feature_fold_mismatch"}
            continue

        n_cos = sp_prep["n_companies"]
        cos_sorted = sorted(sp_prep["base_company_means"])
        cand_j_sums = np.zeros(n_cos, dtype=np.float64)
        cand_m_sums = np.zeros(n_cos, dtype=np.float64)
        cand_w_sums = np.zeros(n_cos, dtype=np.float64)
        cand_fold_ipw = []
        fold_lambdas = []
        fold_collin = []
        fold_leak = []
        pit_m_parts = []
        pit_w_parts = []
        tw_m_parts = []
        tw_w_parts = []

        valid_split = True
        for f_idx, f_prep in enumerate(sp_prep["folds"]):
            X_tr, X_te = mats[f_idx]
            if X_tr is None or X_te is None or not np.all(np.isfinite(X_tr)) or not np.all(np.isfinite(X_te)):
                valid_split = False
                break
            tr_idxs = f_prep["tr_idxs"]
            te_idxs = f_prep["te_idxs"]
            if use_inner_cv_ridge:
                tr_sub_rows = [rows[int(i)] for i in tr_idxs]
                lam, _ = select_inner_cv_ridge_lambda(
                    X_tr,
                    m_arr[tr_idxs],
                    w_arr[tr_idxs],
                    tr_sub_rows,
                    sp_name,
                    h_i,
                    ridge_grid=ridge_grid,
                    np=np,
                )
            else:
                lam = float(fixed_ridge_lambda)
            fold_lambdas.append(float(lam))

            mod = fit_hurdle_lognormal_joint(
                X_tr,
                m_arr[tr_idxs],
                w_arr[tr_idxs],
                ridge_lambda=float(lam),
                m_distribution="student_t",
                fixed_m_df=f_prep["fold_df"],
            )
            sc = score_hurdle_lognormal_joint(mod, X_te, m_arr[te_idxs], w_arr[te_idxs])
            if not np.all(np.isfinite(sc["joint_log10"])):
                valid_split = False
                break

            s_idx = f_prep["sp_te_co_idx"]
            cand_j_sums += np.bincount(s_idx, weights=sc["joint_log10"], minlength=n_cos)
            cand_m_sums += np.bincount(s_idx, weights=sc["m_log10"], minlength=n_cos)
            cand_w_sums += np.bincount(s_idx, weights=sc["w_log10"], minlength=n_cos)

            f_means = np.bincount(f_prep["f_te_co_idx"], weights=sc["joint_log10"], minlength=len(f_prep["f_co_counts"])) / f_prep["f_co_counts"]
            cand_fold_ipw.append(float(np.sum(f_prep["f_w_norm"] * f_means)))

            if compute_probes:
                fold_collin.append(compute_matrix_collinearity_diagnostics(X_tr, is_tw_arr[tr_idxs], np))
                if sp_name == "cs":
                    fold_leak.append(compute_exchange_leakage_probes(X_tr, is_tw_arr[tr_idxs], X_te, is_tw_arr[te_idxs], np))

            if compute_calibration:
                pit_m_parts.append(sp_stats.t.cdf((m_arr[te_idxs] - sc["pred_m"]) / math.sqrt(float(mod["var_m"])), df=float(mod["m_df"])))
                tw_m_parts.append(is_tw_arr[te_idxs])
                w_te = w_arr[te_idxs]
                pos_w = w_te > 0.0
                if int(np.sum(pos_w)) >= 1:
                    if int(mod["n_features"]) > 0:
                        Z_te = (X_te - mod["mu_x"][None, :]) / mod["sd_x"][None, :]
                        A_te = np.column_stack([np.ones(len(te_idxs), dtype=np.float64), Z_te])
                    else:
                        A_te = np.ones((len(te_idxs), 1), dtype=np.float64)
                    pred_z = A_te @ mod["beta_z"]
                    pit_w_parts.append(sp_stats.norm.cdf((np.log(w_te[pos_w]) - pred_z[pos_w]) / math.sqrt(float(mod["var_z"]))))
                    tw_w_parts.append(is_tw_arr[te_idxs][pos_w])

        if not valid_split or n_cos < 2:
            split_summaries[sp_name] = {"status": "nonfinite_or_empty_features"}
            continue

        sp_counts = sp_prep["sp_co_counts"]
        w_norm = sp_prep["sp_w_norm"]
        cand_j_co = cand_j_sums / sp_counts
        cand_m_co = cand_m_sums / sp_counts
        cand_w_co = cand_w_sums / sp_counts

        cand_ipw = float(np.sum(w_norm * cand_j_co))
        cand_m_ipw = float(np.sum(w_norm * cand_m_co))
        cand_w_ipw = float(np.sum(w_norm * cand_w_co))

        diffs_co = cand_j_co - sp_prep["base_co_means_arr"]
        d_hat = float(np.sum(w_norm * diffs_co))
        se_company = math.sqrt(max(0.0, (n_cos / (n_cos - 1.0)) * float(np.sum((w_norm ** 2) * ((diffs_co - d_hat) ** 2)))))
        fold_gains = [c - b for c, b in zip(cand_fold_ipw, sp_prep["base_fold_ipw"])]
        fg_mean = math.fsum(fold_gains) / len(fold_gains)
        fg_var = math.fsum((g - fg_mean) ** 2 for g in fold_gains) / max(1, (len(fold_gains) - 1))
        se_block = math.sqrt(max(0.0, fg_var) / len(fold_gains))

        paired_inputs[sp_name] = {
            "company_means": {cid: float(cand_j_co[idx_c]) for idx_c, cid in enumerate(cos_sorted)},
            "fold_ipw_scores": [float(x) for x in cand_fold_ipw],
        }

        def _max_valid(key):
            vals = [d[key] for d in fold_collin if d.get(key) is not None]
            return max(vals) if vals else None

        def _mean_leak(key):
            vals = [d[key] for d in fold_leak if d.get(key) is not None]
            return (math.fsum(vals) / len(vals)) if vals else None

        leak_doc = (
            {
                "max_abs_r_col_is_tw": max((d["max_abs_r_col_is_tw"] for d in fold_leak if d.get("max_abs_r_col_is_tw") is not None), default=None),
                "mean_r2_is_tw_linear": _mean_leak("r2_is_tw_linear"),
                "mean_r2_is_tw_quadratic": _mean_leak("r2_is_tw_quadratic"),
            }
            if sp_name == "cs"
            else {"status": "evaluated_on_company_split_only", "mean_r2_is_tw_linear": None, "mean_r2_is_tw_quadratic": None}
        )
        sp_doc = {
            "status": "ok",
            "n_folds_used": len(sp_prep["folds"]),
            "n_companies": n_cos,
            "n_eff_kish": float(sp_prep["n_eff_kish"]),
            "gain_ipw": float(cand_ipw - sp_prep["base_ipw_score"]),
            "gain_m_ipw": float(cand_m_ipw - sp_prep["base_m_ipw"]),
            "gain_w_ipw": float(cand_w_ipw - sp_prep["base_w_ipw"]),
            "se_company_ipw": float(se_company),
            "se_fold_block": float(se_block),
            "median_lambda": float(np.median(np.array(fold_lambdas, dtype=np.float64))),
            "fold_lambdas": fold_lambdas,
            "collinearity": {
                "max_cond_pooled": _max_valid("cond_pooled"),
                "max_vif_pooled": _max_valid("max_vif_pooled"),
                "max_cond_within_tw": _max_valid("cond_within_tw"),
                "max_cond_within_us": _max_valid("cond_within_us"),
            },
            "exchange_leakage_probe": leak_doc,
        }
        if compute_calibration:
            cal = _compute_split_calibration(pit_m_parts, pit_w_parts, tw_m_parts, tw_w_parts, np)
            sp_doc["calibration"] = {
                k: (
                    {
                        "verdict": v["calibration_verdict"],
                        "cov90": v["coverages"].get("90pct", {}).get("empirical"),
                        "cov95": v["coverages"].get("95pct", {}).get("empirical"),
                    }
                    if v is not None and v.get("coverages")
                    else None
                )
                for k, v in cal.items()
            }
        split_summaries[sp_name] = sp_doc

    cs_ok = split_summaries.get("cs", {}).get("status") == "ok"
    tb_ok = split_summaries.get("tb", {}).get("status") == "ok"
    if not cs_ok:
        return {"status": split_summaries.get("cs", {}).get("status", "failed"), "splits": split_summaries}, {}

    cs_d = split_summaries["cs"]
    if tb_ok:
        tb_d = split_summaries["tb"]
        cv_mode = "dual_cs_and_purged_tb"
        dec_gain = min(cs_d["gain_ipw"], tb_d["gain_ipw"])
        dec_se = max(cs_d["se_company_ipw"], tb_d["se_company_ipw"], tb_d["se_fold_block"])
        tb_gain = tb_d["gain_ipw"]
        max_cond_within_tw = max((v for v in (cs_d["collinearity"]["max_cond_within_tw"], tb_d["collinearity"]["max_cond_within_tw"]) if v is not None), default=None)
        max_cond_within_us = max((v for v in (cs_d["collinearity"]["max_cond_within_us"], tb_d["collinearity"]["max_cond_within_us"]) if v is not None), default=None)
        max_vif_pooled = max((v for v in (cs_d["collinearity"]["max_vif_pooled"], tb_d["collinearity"]["max_vif_pooled"]) if v is not None), default=None)
        cal_src = tb_d.get("calibration")
    else:
        cv_mode = "company_split_only_tb_purged_empty"
        dec_gain = cs_d["gain_ipw"]
        dec_se = cs_d["se_company_ipw"]
        tb_gain = None
        max_cond_within_tw = cs_d["collinearity"]["max_cond_within_tw"]
        max_cond_within_us = cs_d["collinearity"]["max_cond_within_us"]
        max_vif_pooled = cs_d["collinearity"]["max_vif_pooled"]
        cal_src = cs_d.get("calibration")

    within_vals = [v for v in (max_cond_within_tw, max_cond_within_us) if v is not None]
    out_doc = {
        "status": "ok",
        "cv_mode": cv_mode,
        "deciding_gain_ipw": float(dec_gain),
        "deciding_se": float(dec_se),
        "cs_gain_ipw": float(cs_d["gain_ipw"]),
        "tb_gain_ipw": (float(tb_gain) if tb_gain is not None else None),
        "cs_m_gain_ipw": float(cs_d["gain_m_ipw"]),
        "cs_w_gain_ipw": float(cs_d["gain_w_ipw"]),
        "tb_m_gain_ipw": (float(split_summaries["tb"]["gain_m_ipw"]) if tb_ok else None),
        "tb_w_gain_ipw": (float(split_summaries["tb"]["gain_w_ipw"]) if tb_ok else None),
        "cs_median_lambda": float(cs_d["median_lambda"]),
        "tb_median_lambda": (float(split_summaries["tb"]["median_lambda"]) if tb_ok else None),
        "tb_fold_lambdas": (list(split_summaries["tb"]["fold_lambdas"]) if tb_ok else []),
        "max_vif_pooled": max_vif_pooled,
        "max_cond_within_tw": max_cond_within_tw,
        "max_cond_within_us": max_cond_within_us,
        "max_cond_within_eco": (max(within_vals) if within_vals else None),
        "max_r2_is_tw_linear": cs_d["exchange_leakage_probe"].get("mean_r2_is_tw_linear"),
        "max_r2_is_tw_quadratic": cs_d["exchange_leakage_probe"].get("mean_r2_is_tw_quadratic"),
        "calibration_summary": cal_src,
    }
    return out_doc, paired_inputs


def _run_g1_19_paired_ladder(candidate_records_by_split, dp):
    """Runs `select_winner_cheapest_within_50pct_bound` cleanly on CS and TB splits, never retaining private IDs. Pure function."""
    out = {}
    for sp_name in ("cs", "tb"):
        recs = candidate_records_by_split.get(sp_name, [])
        if not recs:
            out[sp_name] = {"status": "empty"}
            continue
        ref_cos = set(recs[0]["company_means"])
        aligned_recs = [r for r in recs if set(r["company_means"]) == ref_cos]
        if len(aligned_recs) < 2:
            out[sp_name] = {"status": "single_or_mismatched", "n_candidates": len(aligned_recs)}
            continue
        sel = select_winner_cheapest_within_50pct_bound(
            aligned_recs,
            dp,
            z_bound=Z_50PCT_TWO_SIDED,
            use_time_block_se_floor=(sp_name == "tb"),
        )
        out[sp_name] = sel
    return out


def _evaluate_suite7a_view(rows_view, entity_master_rows, feasible_pool_overrides, *, tier, horizon_months, np, sp_stats):
    """Suite 7A: 13 Hazard #3 transforms across 9 core columns with exact G1-19 50% tie-band paired comparisons. Pure function."""
    cols_out = {}
    for col, domain in SUITE6A_HAZARD3_COLS:
        col_rows = [r for r in rows_view if _parse_float_opt(r.get(col)) is not None]
        ctx = _precompute_view_cv_context(
            col_rows,
            entity_master_rows,
            feasible_pool_overrides,
            {},
            tier=tier,
            horizon_months=horizon_months,
            macro_cols=(),
            raw_cols=(col,),
            np=np,
        )
        if ctx["status"] != "ok":
            cols_out[col] = {"status": ctx["status"], "domain": domain, "n_rows": len(col_rows)}
            continue

        parsed_v = ctx["parsed_cols"][col]
        all_rows = ctx["rows"]
        t_out = {}
        recs_by_split = {"cs": [], "tb": []}

        for t_name in EXTENDED_H3_TRANSFORMS:
            mats_by_split = {}
            diags_by_split = {}
            for sp_name in ("cs", "tb"):
                sp_prep = ctx["splits"][sp_name]
                if sp_prep["status"] != "ok":
                    continue
                f_mats = []
                ties_tot = 0
                rhos = []
                max_lev = 0.0
                tails = []
                ctimes = []
                ok_sp = True
                for f_prep in sp_prep["folds"]:
                    tr_idxs = f_prep["tr_idxs"]
                    te_idxs = f_prep["te_idxs"]
                    tr_rows = [all_rows[int(i)] for i in tr_idxs]
                    te_rows = [all_rows[int(i)] for i in te_idxs]
                    tres = apply_extended_hazard3_transform(t_name, parsed_v[tr_idxs], parsed_v[te_idxs], tr_rows, te_rows, np, sp_stats)
                    if tres.get("status") != "ok":
                        ok_sp = False
                        break
                    f_mats.append((tres["X_tr"], tres["X_te"]))
                    ties_tot += int(tres.get("test_exact_boundary_ties") or 0)
                    if tres.get("test_spearman_rho_vs_raw") is not None:
                        rhos.append(float(tres["test_spearman_rho_vs_raw"]))
                    max_lev = max(max_lev, float(tres.get("max_leverage_share_te") or 0.0))
                    if tres.get("tail_distinct_ratio_outside_p01_p99") is not None:
                        tails.append(float(tres["tail_distinct_ratio_outside_p01_p99"]))
                    if tres.get("cross_time_median_spearman") is not None:
                        ctimes.append(float(tres["cross_time_median_spearman"]))
                if ok_sp:
                    mats_by_split[sp_name] = f_mats
                    diags_by_split[sp_name] = {
                        "ties": ties_tot,
                        "min_rho": min(rhos) if rhos else None,
                        "max_lev": max_lev,
                        "min_tail": min(tails) if tails else None,
                        "min_ct": min(ctimes) if ctimes else None,
                    }
            ev, p_in = _evaluate_candidate_dual_cv(
                ctx,
                mats_by_split,
                horizon_months=horizon_months,
                use_inner_cv_ridge=False,
                fixed_ridge_lambda=1e-4,
                compute_calibration=False,
                compute_probes=False,
                np=np,
                sp_stats=sp_stats,
            )
            if ev.get("status") == "ok":
                d_vals = [diags_by_split[s] for s in diags_by_split if s in ("cs", "tb")]
                rhos_all = [d["min_rho"] for d in d_vals if d["min_rho"] is not None]
                tails_all = [d["min_tail"] for d in d_vals if d["min_tail"] is not None]
                ct_all = [d["min_ct"] for d in d_vals if d["min_ct"] is not None]
                t_out[t_name] = {
                    **ev,
                    "cost_rank": H3_COST_RANK[t_name],
                    "total_boundary_ties": sum(d["ties"] for d in d_vals),
                    "min_spearman_rho": (min(rhos_all) if rhos_all else None),
                    "max_leverage_share": max(d["max_lev"] for d in d_vals),
                    "min_tail_distinct_ratio": (min(tails_all) if tails_all else None),
                    "min_cross_time_median_spearman": (min(ct_all) if ct_all else None),
                }
                for sp_n in ("cs", "tb"):
                    if sp_n in p_in:
                        recs_by_split[sp_n].append({
                            "model_id": t_name,
                            "cost_rank": H3_COST_RANK[t_name],
                            "n_families": 1,
                            "company_means": p_in[sp_n]["company_means"],
                            "fold_ipw_scores": p_in[sp_n]["fold_ipw_scores"],
                        })
            else:
                t_out[t_name] = {"status": ev.get("status", "failed")}

        ladder = _run_g1_19_paired_ladder(recs_by_split, ctx["dp"])
        cols_out[col] = {
            "status": "ok",
            "domain": domain,
            "n_rows": ctx["n_rows"],
            "n_companies": ctx["n_companies"],
            "transforms": t_out,
            "g1_19_paired_ladder": ladder,
        }
    return cols_out


def _evaluate_suite7b_view(rows_view, entity_master_rows, feasible_pool_overrides, macro_series_by_eco, *, tier, horizon_months, np, sp_stats):
    """Suite 7B: Compare 10 pre-cutoff baseline windows `W0..W9` on structural balance, single macro families, and joint 6-macro stack. Pure function."""
    cut_m = "2018-12"
    # 1. Pre-cutoff single-macro and joint Panel A H1+H4 comparison
    req_macro = tuple(dict.fromkeys(PANEL_A_H1_MACRO_COLS + PANEL_A_H4_YIELD_COLS_2 + SUITE7B_H1_COLS))
    pa_rows = [
        r for r in rows_view
        if all(_parse_float_opt(r.get(c)) is not None for c in PANEL_A_H1_MACRO_COLS + PANEL_A_H4_YIELD_COLS_2 + PANEL_A_H3_RATIO_COLS)
        and (_parse_float_opt(r.get("earnings_yield")) is not None or r.get("jurisdiction_exchange") == "TW")
    ]
    ctx_pa = _precompute_view_cv_context(
        pa_rows,
        entity_master_rows,
        feasible_pool_overrides,
        {},
        tier=tier,
        horizon_months=horizon_months,
        macro_cols=(),
        raw_cols=req_macro,
        np=np,
    )
    pa_win_results = {}
    if ctx_pa["status"] == "ok":
        macro6_cols = PANEL_A_H1_MACRO_COLS + PANEL_A_H4_YIELD_COLS_2
        win_caches = {}
        for sp_name in ("cs", "tb"):
            sp_prep = ctx_pa["splits"][sp_name]
            if sp_prep["status"] != "ok":
                continue
            sp_list = []
            for f_prep in sp_prep["folds"]:
                if sp_name == "cs":
                    wp = _prepare_fixed_and_causal_window_stats(macro_series_by_eco, macro6_cols, cutoff_month=cut_m)
                elif tier == "tier1":
                    ex_m = {int(_month_to_int(_row_month_str(ctx_pa["rows"][int(i)]))) for i in f_prep["te_idxs"]}
                    wp = _prepare_fixed_and_causal_window_stats(macro_series_by_eco, macro6_cols, cutoff_month=cut_m, exclude_month_ints=ex_m)
                else:
                    b_lo = int(np.min([_month_to_int(_row_month_str(ctx_pa["rows"][int(i)])) for i in f_prep["te_idxs"]]))
                    s_hi = int(np.max([_month_to_int(str(ctx_pa["rows"][int(i)].get("sell_month") or "")) for i in f_prep["te_idxs"]]))
                    wp = _prepare_fixed_and_causal_window_stats(macro_series_by_eco, macro6_cols, cutoff_month=cut_m, exclude_min_int=b_lo, exclude_max_int=s_hi)
                sp_list.append((f_prep["tr_idxs"], f_prep["te_idxs"], wp))
            win_caches[sp_name] = sp_list

        recs_joint_ridge = {"cs": [], "tb": []}
        for w_rule in ALL_BASELINE_WINDOW_RULES:
            mats_6 = {}
            for sp_name, sp_list in win_caches.items():
                f_m = []
                ok_w = True
                for tr_i, te_i, wp in sp_list:
                    X_tr, X_te = _build_macro_matrix_from_window_cache(ctx_pa, macro6_cols, wp, w_rule, tr_i, te_i, np, sp_stats)
                    if X_tr is None:
                        ok_w = False
                        break
                    f_m.append((X_tr, X_te))
                if ok_w:
                    mats_6[sp_name] = f_m
            ev_fixed, _ = _evaluate_candidate_dual_cv(
                ctx_pa,
                mats_6,
                horizon_months=horizon_months,
                use_inner_cv_ridge=False,
                fixed_ridge_lambda=1e-4,
                compute_calibration=False,
                compute_probes=True,
                np=np,
                sp_stats=sp_stats,
            )
            ev_ridge, p_in_r = _evaluate_candidate_dual_cv(
                ctx_pa,
                mats_6,
                horizon_months=horizon_months,
                use_inner_cv_ridge=True,
                compute_calibration=False,
                compute_probes=True,
                np=np,
                sp_stats=sp_stats,
            )
            pa_win_results[w_rule] = {
                "joint_6macro_lam_1e4": ev_fixed,
                "joint_6macro_inner_cv_ridge": ev_ridge,
            }
            if ev_ridge.get("status") == "ok":
                for sp_n in ("cs", "tb"):
                    if sp_n in p_in_r:
                        recs_joint_ridge[sp_n].append({
                            "model_id": w_rule,
                            "cost_rank": WINDOW_COST_RANK[w_rule],
                            "n_families": 6,
                            "company_means": p_in_r[sp_n]["company_means"],
                            "fold_ipw_scores": p_in_r[sp_n]["fold_ipw_scores"],
                        })
        pa_win_results["_g1_19_joint_6macro_ridge_ladder"] = _run_g1_19_paired_ladder(recs_joint_ridge, ctx_pa["dp"])

    # 2. Single-column macro evaluation (W0..W9 over common causal-valid rows + fixed W0..W6 over all non-null rows)
    single_macro_out = {}
    for col, fam_label in SUITE7B_SINGLE_FAMILY_COLS:
        col_rows_all = [r for r in rows_view if _parse_float_opt(r.get(col)) is not None]
        if len(col_rows_all) < 30:
            single_macro_out[col] = {"status": "insufficient_rows"}
            continue
        # Find common causal-valid mask across W0..W9 so causal comparisons share identical companies
        _, _, _, vmask_w9, _ = compute_windowed_macro_transform(
            macro_series_by_eco,
            "W9_expanding_causal",
            (col,),
            [],
            col_rows_all,
            cutoff_month=cut_m,
            np=np,
        )
        col_rows_common = [r for i, r in enumerate(col_rows_all) if bool(vmask_w9[i])]
        ctx_c = _precompute_view_cv_context(
            col_rows_common,
            entity_master_rows,
            feasible_pool_overrides,
            {},
            tier=tier,
            horizon_months=horizon_months,
            macro_cols=(),
            raw_cols=(col,),
            np=np,
        )
        if ctx_c["status"] != "ok":
            single_macro_out[col] = {"status": ctx_c["status"], "family": fam_label}
            continue
        win_c_res = {}
        recs_col = {"cs": [], "tb": []}
        win_split_cache = {}
        for sp_name in ("cs", "tb"):
            sp_prep = ctx_c["splits"][sp_name]
            if sp_prep["status"] != "ok":
                continue
            lst = []
            for f_prep in sp_prep["folds"]:
                if sp_name == "cs":
                    wp = _prepare_fixed_and_causal_window_stats(macro_series_by_eco, (col,), cutoff_month=cut_m)
                elif tier == "tier1":
                    ex_m = {int(_month_to_int(_row_month_str(ctx_c["rows"][int(i)]))) for i in f_prep["te_idxs"]}
                    wp = _prepare_fixed_and_causal_window_stats(macro_series_by_eco, (col,), cutoff_month=cut_m, exclude_month_ints=ex_m)
                else:
                    b_lo = int(np.min([_month_to_int(_row_month_str(ctx_c["rows"][int(i)])) for i in f_prep["te_idxs"]]))
                    s_hi = int(np.max([_month_to_int(str(ctx_c["rows"][int(i)].get("sell_month") or "")) for i in f_prep["te_idxs"]]))
                    wp = _prepare_fixed_and_causal_window_stats(macro_series_by_eco, (col,), cutoff_month=cut_m, exclude_min_int=b_lo, exclude_max_int=s_hi)
                lst.append((f_prep["tr_idxs"], f_prep["te_idxs"], wp))
            win_split_cache[sp_name] = lst

        for w_rule in ALL_BASELINE_WINDOW_RULES:
            mats = {}
            for sp_name, sp_list in win_split_cache.items():
                fm = []
                ok_w = True
                for tr_i, te_i, wp in sp_list:
                    X_tr, X_te = _build_macro_matrix_from_window_cache(ctx_c, (col,), wp, w_rule, tr_i, te_i, np, sp_stats)
                    if X_tr is None:
                        ok_w = False
                        break
                    fm.append((X_tr, X_te))
                if ok_w:
                    mats[sp_name] = fm
            ev, p_in = _evaluate_candidate_dual_cv(
                ctx_c,
                mats,
                horizon_months=horizon_months,
                use_inner_cv_ridge=False,
                fixed_ridge_lambda=1e-4,
                compute_calibration=False,
                compute_probes=True,
                np=np,
                sp_stats=sp_stats,
            )
            win_c_res[w_rule] = ev
            if ev.get("status") == "ok":
                for sp_n in ("cs", "tb"):
                    if sp_n in p_in:
                        recs_col[sp_n].append({
                            "model_id": w_rule,
                            "cost_rank": WINDOW_COST_RANK[w_rule],
                            "n_families": 1,
                            "company_means": p_in[sp_n]["company_means"],
                            "fold_ipw_scores": p_in[sp_n]["fold_ipw_scores"],
                        })
        single_macro_out[col] = {
            "status": "ok",
            "family": fam_label,
            "n_rows_full": len(col_rows_all),
            "n_rows_common_causal": ctx_c["n_rows"],
            "n_companies_common": ctx_c["n_companies"],
            "windows": win_c_res,
            "g1_19_paired_ladder": _run_g1_19_paired_ladder(recs_col, ctx_c["dp"]),
        }

    return {
        "panel_a_6macro_windows": pa_win_results,
        "single_macro_family_windows": single_macro_out,
    }


def _evaluate_suite7c_view(rows_view, entity_master_rows, feasible_pool_overrides, macro_series_by_eco, *, tier, horizon_months, np, sp_stats):
    """Suite 7C: Regularized Panel A (`79` bundles), Panel B (`28` US SEC bundles), and no-is_TW Hazard #5 scale diagnostic (`h1`/`h12`). Pure function."""
    cut_m = "2018-12"
    req_macro_all = tuple(dict.fromkeys(PANEL_A_H1_MACRO_COLS + PANEL_A_H4_YIELD_COLS_3))
    req_all = tuple(dict.fromkeys(req_macro_all + PANEL_A_H3_RATIO_COLS))
    pa_rows = [
        r for r in rows_view
        if all(_parse_float_opt(r.get(c)) is not None for c in req_all)
        and (_parse_float_opt(r.get("earnings_yield")) is not None or r.get("jurisdiction_exchange") == "TW")
    ]
    ctx = _precompute_view_cv_context(
        pa_rows,
        entity_master_rows,
        feasible_pool_overrides,
        {},
        tier=tier,
        horizon_months=horizon_months,
        macro_cols=(),
        raw_cols=req_all,
        np=np,
    )
    panel_a_out = {"status": ctx.get("status", "insufficient")}
    h5_scale_out = {}

    if ctx["status"] == "ok":
        rows = ctx["rows"]
        parsed = ctx["parsed_cols"]
        is_tw_arr = ctx["is_tw_arr"]
        ey_all = parsed["earnings_yield"]

        # Cache per-(split, fold) window matrices, H3 ratio matrices, H2 blocks, and scale covariates
        macro_cache = {}  # (w_rule, sp_name) -> list[(H1_tr, H1_te, H4_3_tr, H4_3_te)]
        macro_sm_cache = {}  # (w_rule, sp_name) -> list[(H1_sm_tr, H1_sm_te)]
        ratio_cache = {}  # (h3, sp_name) -> list[(R_tr, R_te, diag)]
        h2_cache = {}  # (h2, h3, sp_name) -> list[dict]
        scale_cov_cache = {}  # sp_name -> list[(S_tr, S_te)]

        h3_union = tuple(dict.fromkeys(SUITE7C_H3_TRANSFORMS + ("raw_z",)))
        for sp_name in ("cs", "tb"):
            sp_prep = ctx["splits"][sp_name]
            if sp_prep["status"] != "ok":
                continue
            scale_cov_cache[sp_name] = []
            for h3 in h3_union:
                ratio_cache[(h3, sp_name)] = []
            for h2 in SUITE7C_H2_METHODS:
                for h3 in h3_union:
                    h2_cache[(h2, h3, sp_name)] = []
            for wr in SUITE7C_H1_WINDOWS:
                macro_cache[(wr, sp_name)] = []
                macro_sm_cache[(wr, sp_name)] = []

            for f_prep in sp_prep["folds"]:
                tr_idxs = f_prep["tr_idxs"]
                te_idxs = f_prep["te_idxs"]
                tr_rows = [rows[int(i)] for i in tr_idxs]
                te_rows = [rows[int(i)] for i in te_idxs]
                if sp_name == "cs":
                    wp = _prepare_fixed_and_causal_window_stats(macro_series_by_eco, req_macro_all, cutoff_month=cut_m)
                elif tier == "tier1":
                    ex_m = {int(_month_to_int(_row_month_str(rows[int(i)]))) for i in te_idxs}
                    wp = _prepare_fixed_and_causal_window_stats(macro_series_by_eco, req_macro_all, cutoff_month=cut_m, exclude_month_ints=ex_m)
                else:
                    b_lo = int(np.min([_month_to_int(_row_month_str(rows[int(i)])) for i in te_idxs]))
                    s_hi = int(np.max([_month_to_int(str(rows[int(i)].get("sell_month") or "")) for i in te_idxs]))
                    wp = _prepare_fixed_and_causal_window_stats(macro_series_by_eco, req_macro_all, cutoff_month=cut_m, exclude_min_int=b_lo, exclude_max_int=s_hi)

                for wr in SUITE7C_H1_WINDOWS:
                    h1_tr, h1_te = _build_macro_matrix_from_window_cache(ctx, PANEL_A_H1_MACRO_COLS, wp, wr, tr_idxs, te_idxs, np, sp_stats)
                    h4_tr, h4_te = _build_macro_matrix_from_window_cache(ctx, PANEL_A_H4_YIELD_COLS_3, wp, wr, tr_idxs, te_idxs, np, sp_stats)
                    macro_cache[(wr, sp_name)].append((h1_tr, h1_te, h4_tr, h4_te))
                    h1_sm_tr, h1_sm_te = _build_macro_matrix_from_window_cache(
                        ctx, PANEL_A_H1_MACRO_COLS, wp, wr, tr_idxs, te_idxs, np, sp_stats,
                        smooth_cols=PANEL_A_HEAVY_MACRO_COLS, smooth_transform="robust_softsign",
                    )
                    macro_sm_cache[(wr, sp_name)].append((h1_sm_tr, h1_sm_te))

                for h3 in h3_union:
                    tr_cols = []
                    te_cols = []
                    ok_r = True
                    c_diag = {}
                    for rc in PANEL_A_H3_RATIO_COLS:
                        tr_res = apply_extended_hazard3_transform(h3, parsed[rc][tr_idxs], parsed[rc][te_idxs], tr_rows, te_rows, np, sp_stats)
                        if tr_res.get("status") != "ok":
                            ok_r = False
                            break
                        tr_cols.append(tr_res["X_tr"][:, 0])
                        te_cols.append(tr_res["X_te"][:, 0])
                        c_diag[rc] = {
                            "ties": tr_res.get("test_exact_boundary_ties") or 0,
                            "rho": tr_res.get("test_spearman_rho_vs_raw"),
                            "max_lev": tr_res.get("max_leverage_share_te") or 0.0,
                            "tail": tr_res.get("tail_distinct_ratio_outside_p01_p99"),
                            "ct": tr_res.get("cross_time_median_spearman"),
                        }
                    if ok_r:
                        ratio_cache[(h3, sp_name)].append((np.column_stack(tr_cols), np.column_stack(te_cols), c_diag))
                    else:
                        ratio_cache[(h3, sp_name)].append((None, None, None))

                    for h2 in SUITE7C_H2_METHODS:
                        if h3 in ORIGINAL_H3_TRANSFORMS:
                            h2_r = build_h2_earnings_yield_fold_features(h2, h3, tr_idxs, te_idxs, ey_all, is_tw_arr, parsed, rows, np, sp_stats)
                        else:
                            # Use custom extended H3 helper cleanly for H2 continuous blocks
                            h2_r = _build_h2_with_extended_h3(h2, h3, tr_idxs, te_idxs, ey_all, is_tw_arr, rows, np, sp_stats)
                        h2_cache[(h2, h3, sp_name)].append(h2_r)

                # Continuous scale covariates S = [softsign(lag1_w_gap), miss_lw, log10(mcap), miss_mc] (ZERO is_TW!)
                if tier == "tier2" and int(horizon_months) in (1, 12) and sp_name == "tb":
                    lw_tr_a = parsed["lag1_w_gap"][tr_idxs]
                    lw_te_a = parsed["lag1_w_gap"][te_idxs]
                    lw_ftr = np.isfinite(lw_tr_a)
                    lw_fte = np.isfinite(lw_te_a)
                    mc_tr_a = parsed["real_2025_usd_mcap_fx"][tr_idxs]
                    mc_te_a = parsed["real_2025_usd_mcap_fx"][te_idxs]
                    mc_ftr = np.isfinite(mc_tr_a) & (mc_tr_a > 0.0)
                    mc_fte = np.isfinite(mc_te_a) & (mc_te_a > 0.0)
                    if int(np.sum(lw_ftr)) >= 10 and int(np.sum(mc_ftr)) >= 10:
                        lw_vte = lw_te_a[lw_fte] if int(np.sum(lw_fte)) >= 1 else np.array([float(lw_tr_a[lw_ftr][0])], dtype=np.float64)
                        lw_rte = [te_rows[j] for j in np.flatnonzero(lw_fte)] if int(np.sum(lw_fte)) >= 1 else [tr_rows[int(np.flatnonzero(lw_ftr)[0])]]
                        lw_res = apply_extended_hazard3_transform(
                            "robust_softsign",
                            lw_tr_a[lw_ftr],
                            lw_vte,
                            [tr_rows[j] for j in np.flatnonzero(lw_ftr)],
                            lw_rte,
                            np,
                            sp_stats,
                        )
                        s_lw_tr = np.zeros(len(tr_idxs), dtype=np.float64)
                        s_lw_te = np.zeros(len(te_idxs), dtype=np.float64)
                        if lw_res.get("status") == "ok":
                            s_lw_tr[lw_ftr] = lw_res["X_tr"][:, 0]
                            if int(np.sum(lw_fte)) >= 1:
                                s_lw_te[lw_fte] = lw_res["X_te"][:, 0]
                        lm_tr = np.log10(mc_tr_a[mc_ftr])
                        mu_mc = float(np.mean(lm_tr))
                        sd_mc = float(np.std(lm_tr))
                        sd_mc = sd_mc if sd_mc > 1e-12 else 1.0
                        s_mc_tr = np.zeros(len(tr_idxs), dtype=np.float64)
                        s_mc_te = np.zeros(len(te_idxs), dtype=np.float64)
                        s_mc_tr[mc_ftr] = (lm_tr - mu_mc) / sd_mc
                        if int(np.sum(mc_fte)) >= 1:
                            s_mc_te[mc_fte] = (np.log10(mc_te_a[mc_fte]) - mu_mc) / sd_mc
                        S_tr = np.column_stack([s_lw_tr, (~lw_ftr).astype(np.float64), s_mc_tr, (~mc_ftr).astype(np.float64)])
                        S_te = np.column_stack([s_lw_te, (~lw_fte).astype(np.float64), s_mc_te, (~mc_fte).astype(np.float64)])
                        scale_cov_cache[sp_name].append((S_tr, S_te))

        # Assemble 79 Panel A specs
        specs = []
        # 60 primary regularized 2col factorial combinations
        for wr in SUITE7C_H1_WINDOWS:
            for h2 in SUITE7C_H2_METHODS:
                for h3 in SUITE7C_H3_TRANSFORMS:
                    cid = f"{wr}__{h2}__{h3}__h4_2col__inner_ridge"
                    cost = WINDOW_COST_RANK[wr] + (1 if h2 == "symmetric_censored" else 2) + H3_COST_RANK[h3]
                    specs.append({"id": cid, "wr": wr, "h2": h2, "h3": h3, "h4": "2col", "sm": False, "ridge": True, "cost": cost})
        # 8 regularized 3col comparisons on key frontier subsets
        for wr in ("W0_full_pre_cutoff", "W1_50y_1969", "W6_per_col_matched_tw_us_start", "W8_rolling_15y_causal"):
            for h2 in ("symmetric_censored", "piecewise_centered"):
                cid = f"{wr}__{h2}__robust_softsign__h4_3col__inner_ridge"
                cost = WINDOW_COST_RANK[wr] + (1 if h2 == "symmetric_censored" else 2) + 2
                specs.append({"id": cid, "wr": wr, "h2": h2, "h3": "robust_softsign", "h4": "3col", "sm": False, "ridge": True, "cost": cost})
        # 1 raw_z reference under inner ridge
        specs.append({"id": "W0_full_pre_cutoff__symmetric_censored__raw_z__h4_2col__inner_ridge", "wr": "W0_full_pre_cutoff", "h2": "symmetric_censored", "h3": "raw_z", "h4": "2col", "sm": False, "ridge": True, "cost": 3})
        # 6 domain-split macro-smoothed combos
        for wr in ("W0_full_pre_cutoff", "W6_per_col_matched_tw_us_start", "W8_rolling_15y_causal"):
            for h3 in ("robust_softsign", "yeo_johnson_softsign"):
                cid = f"domain_split_{wr}__symmetric_censored__{h3}__h4_2col__inner_ridge"
                cost = WINDOW_COST_RANK[wr] + 1 + H3_COST_RANK[h3] + 1
                specs.append({"id": cid, "wr": wr, "h2": "symmetric_censored", "h3": h3, "h4": "2col", "sm": True, "ridge": True, "cost": cost})
        # 4 lambda=1e-4 unregularized baselines for direct before/after delta proof
        for wr in ("W0_full_pre_cutoff", "W6_per_col_matched_tw_us_start"):
            for h2 in ("symmetric_censored", "piecewise_centered"):
                cid = f"{wr}__{h2}__robust_softsign__h4_2col__lam1e4"
                cost = WINDOW_COST_RANK[wr] + (1 if h2 == "symmetric_censored" else 2) + 1
                specs.append({"id": cid, "wr": wr, "h2": h2, "h3": "robust_softsign", "h4": "2col", "sm": False, "ridge": False, "cost": cost})

        combos_doc = {}
        recs_all = {"cs": [], "tb": []}
        built_mats_for_h5 = {}
        h5_targets = {
            "W0_full_pre_cutoff__symmetric_censored__robust_softsign__h4_2col__inner_ridge",
            "W0_full_pre_cutoff__symmetric_censored__robust_softsign_c3__h4_2col__inner_ridge",
            "W0_full_pre_cutoff__symmetric_censored__yeo_johnson_softsign__h4_2col__inner_ridge",
            "W0_full_pre_cutoff__symmetric_censored__train_ecdf_probit__h4_2col__inner_ridge",
            "W0_full_pre_cutoff__piecewise_centered__robust_softsign__h4_2col__inner_ridge",
            "W6_per_col_matched_tw_us_start__symmetric_censored__robust_softsign__h4_2col__inner_ridge",
            "W6_per_col_matched_tw_us_start__piecewise_centered__robust_softsign__h4_2col__inner_ridge",
            "W8_rolling_15y_causal__symmetric_censored__robust_softsign__h4_2col__inner_ridge",
        }

        for sp in specs:
            cid = sp["id"]
            mats_sp = {}
            r_ties = 0
            r_lev = 0.0
            r_rhos = []
            r_tails = []
            r_cts = []
            for sp_name in ("cs", "tb"):
                if ctx["splits"][sp_name]["status"] != "ok":
                    continue
                m_src = macro_sm_cache[(sp["wr"], sp_name)] if sp["sm"] else macro_cache[(sp["wr"], sp_name)]
                m_base = macro_cache[(sp["wr"], sp_name)]
                r_list = ratio_cache[(sp["h3"], sp_name)]
                h2_list = h2_cache[(sp["h2"], sp["h3"], sp_name)]
                f_mats = []
                ok_sp = True
                for f_i in range(len(m_base)):
                    h1_tr, h1_te = (m_src[f_i][0], m_src[f_i][1]) if sp["sm"] else (m_base[f_i][0], m_base[f_i][1])
                    h4_3_tr, h4_3_te = m_base[f_i][2], m_base[f_i][3]
                    r_tr, r_te, c_diag = r_list[f_i]
                    h2_r = h2_list[f_i]
                    if h1_tr is None or h4_3_tr is None or r_tr is None or h2_r.get("status") != "ok":
                        ok_sp = False
                        break
                    h4_tr = h4_3_tr[:, 1:3] if sp["h4"] == "2col" else h4_3_tr
                    h4_te = h4_3_te[:, 1:3] if sp["h4"] == "2col" else h4_3_te
                    X_tr = np.column_stack([h1_tr, h4_tr, r_tr, h2_r["X_tr"]])
                    X_te = np.column_stack([h1_te, h4_te, r_te, h2_r["X_te"]])
                    f_mats.append((X_tr, X_te))
                    if c_diag:
                        for cd in c_diag.values():
                            r_ties += int(cd["ties"])
                            r_lev = max(r_lev, float(cd["max_lev"]))
                            if cd["rho"] is not None:
                                r_rhos.append(float(cd["rho"]))
                            if cd["tail"] is not None:
                                r_tails.append(float(cd["tail"]))
                            if cd["ct"] is not None:
                                r_cts.append(float(cd["ct"]))
                if ok_sp:
                    mats_sp[sp_name] = f_mats

            ev, p_in = _evaluate_candidate_dual_cv(
                ctx,
                mats_sp,
                horizon_months=horizon_months,
                use_inner_cv_ridge=sp["ridge"],
                fixed_ridge_lambda=1e-4,
                compute_calibration=True,
                compute_probes=True,
                np=np,
                sp_stats=sp_stats,
            )
            if ev.get("status") == "ok":
                combos_doc[cid] = {
                    **ev,
                    "window_rule": sp["wr"],
                    "h2_method": sp["h2"],
                    "h3_transform": sp["h3"],
                    "h4_option": sp["h4"],
                    "domain_split_macro_smoothed": sp["sm"],
                    "inner_cv_ridge": sp["ridge"],
                    "cost_rank": sp["cost"],
                    "total_boundary_ties": r_ties,
                    "max_leverage_share": r_lev,
                    "min_spearman_rho": (min(r_rhos) if r_rhos else None),
                    "min_tail_distinct_ratio": (min(r_tails) if r_tails else None),
                    "min_cross_time_median_spearman": (min(r_cts) if r_cts else None),
                }
                for sp_n in ("cs", "tb"):
                    if sp_n in p_in:
                        recs_all[sp_n].append({
                            "model_id": cid,
                            "cost_rank": sp["cost"],
                            "n_families": 9,
                            "company_means": p_in[sp_n]["company_means"],
                            "fold_ipw_scores": p_in[sp_n]["fold_ipw_scores"],
                        })
                if cid in h5_targets:
                    built_mats_for_h5[cid] = (mats_sp, ev.get("tb_median_lambda") or ev.get("cs_median_lambda") or 10.0, sp["cost"])
            else:
                combos_doc[cid] = {"status": ev.get("status", "failed"), "window_rule": sp["wr"], "h2_method": sp["h2"], "h3_transform": sp["h3"], "h4_option": sp["h4"]}

        panel_a_out = {
            "status": "ok",
            "n_rows": ctx["n_rows"],
            "n_companies": ctx["n_companies"],
            "n_tw_companies": ctx["n_tw_companies"],
            "n_us_companies": ctx["n_us_companies"],
            "combinations": combos_doc,
            "g1_19_paired_ladder": _run_g1_19_paired_ladder(recs_all, ctx["dp"]),
        }

        # Hazard #5 continuous-covariate heteroscedastic scale diagnostic on h1 & h12
        if tier == "tier2" and int(horizon_months) in (1, 12) and "tb" in scale_cov_cache and ctx["splits"]["tb"]["status"] == "ok" and len(scale_cov_cache["tb"]) == len(ctx["splits"]["tb"]["folds"]):
            sp_prep_tb = ctx["splits"]["tb"]
            recs_homo = []
            recs_het = []
            m_arr = ctx["m_arr"]
            w_arr = ctx["w_arr"]
            for cid, (mats_sp, med_lam, cost_v) in built_mats_for_h5.items():
                mats_tb = mats_sp.get("tb")
                if not mats_tb or len(mats_tb) != len(sp_prep_tb["folds"]):
                    continue
                n_cos = sp_prep_tb["n_companies"]
                cos_sorted = sorted(sp_prep_tb["base_company_means"])
                sums_homo = np.zeros(n_cos, dtype=np.float64)
                sums_het = np.zeros(n_cos, dtype=np.float64)
                f_homo = []
                f_het = []
                pm_ho, pm_he, pw_ho, pw_he, tm_all, tw_pos = [], [], [], [], [], []
                for f_idx, f_prep in enumerate(sp_prep_tb["folds"]):
                    X_tr, X_te = mats_tb[f_idx]
                    S_tr, S_te = scale_cov_cache["tb"][f_idx]
                    tr_i, te_i = f_prep["tr_idxs"], f_prep["te_idxs"]
                    lam_use = combos_doc[cid]["tb_fold_lambdas"][f_idx] if f_idx < len(combos_doc[cid].get("tb_fold_lambdas", ())) else float(med_lam)
                    hs = fit_and_score_heteroscedastic_scale_diagnostic(
                        X_tr, S_tr, m_arr[tr_i], w_arr[tr_i],
                        X_te, S_te, m_arr[te_i], w_arr[te_i],
                        ridge_lambda=float(lam_use), fixed_m_df=f_prep["fold_df"], np=np, sp_stats=sp_stats,
                    )
                    s_idx = f_prep["sp_te_co_idx"]
                    sums_homo += np.bincount(s_idx, weights=hs["homo_joint_log10"], minlength=n_cos)
                    sums_het += np.bincount(s_idx, weights=hs["het_joint_log10"], minlength=n_cos)
                    fc = f_prep["f_co_counts"]
                    fw = f_prep["f_w_norm"]
                    f_homo.append(float(np.sum(fw * (np.bincount(f_prep["f_te_co_idx"], weights=hs["homo_joint_log10"], minlength=len(fc)) / fc))))
                    f_het.append(float(np.sum(fw * (np.bincount(f_prep["f_te_co_idx"], weights=hs["het_joint_log10"], minlength=len(fc)) / fc))))
                    pm_ho.append(hs["pit_m_homo"])
                    pm_he.append(hs["pit_m_het"])
                    tm_all.append(is_tw_arr[te_i])
                    if np.any(hs["pos_te_mask"]):
                        pw_ho.append(hs["pit_w_homo"])
                        pw_he.append(hs["pit_w_het"])
                        tw_pos.append(is_tw_arr[te_i][hs["pos_te_mask"]])

                sp_cnt = sp_prep_tb["sp_co_counts"]
                wn = sp_prep_tb["sp_w_norm"]
                co_ho = sums_homo / sp_cnt
                co_he = sums_het / sp_cnt
                g_ho = float(np.sum(wn * co_ho)) - sp_prep_tb["base_ipw_score"]
                g_he = float(np.sum(wn * co_he)) - sp_prep_tb["base_ipw_score"]
                c_ho = _compute_split_calibration(pm_ho, pw_ho, tm_all, tw_pos, np)
                c_he = _compute_split_calibration(pm_he, pw_he, tm_all, tw_pos, np)
                h5_scale_out[cid] = {
                    "homo_tb_gain": g_ho,
                    "het_tb_gain": g_he,
                    "het_minus_homo_delta": g_he - g_ho,
                    "homo_m95_tw": (c_ho["m_tw"]["coverages"]["95pct"]["empirical"] if c_ho and c_ho.get("m_tw") else None),
                    "homo_m95_us": (c_ho["m_us"]["coverages"]["95pct"]["empirical"] if c_ho and c_ho.get("m_us") else None),
                    "het_m95_tw": (c_he["m_tw"]["coverages"]["95pct"]["empirical"] if c_he and c_he.get("m_tw") else None),
                    "het_m95_us": (c_he["m_us"]["coverages"]["95pct"]["empirical"] if c_he and c_he.get("m_us") else None),
                    "homo_w95_tw": (c_ho["w_pos_tw"]["coverages"]["95pct"]["empirical"] if c_ho and c_ho.get("w_pos_tw") else None),
                    "homo_w95_us": (c_ho["w_pos_us"]["coverages"]["95pct"]["empirical"] if c_ho and c_ho.get("w_pos_us") else None),
                    "het_w95_tw": (c_he["w_pos_tw"]["coverages"]["95pct"]["empirical"] if c_he and c_he.get("w_pos_tw") else None),
                    "het_w95_us": (c_he["w_pos_us"]["coverages"]["95pct"]["empirical"] if c_he and c_he.get("w_pos_us") else None),
                }
                recs_homo.append({"model_id": cid, "cost_rank": cost_v, "n_families": 9, "company_means": {c: float(co_ho[k]) for k, c in enumerate(cos_sorted)}, "fold_ipw_scores": f_homo})
                recs_het.append({"model_id": cid, "cost_rank": cost_v, "n_families": 9, "company_means": {c: float(co_he[k]) for k, c in enumerate(cos_sorted)}, "fold_ipw_scores": f_het})
            if len(recs_homo) >= 2 and len(recs_het) >= 2:
                h5_scale_out["_ladder_homo_vs_het"] = {
                    "homo_winner": select_winner_cheapest_within_50pct_bound(recs_homo, ctx["dp"], use_time_block_se_floor=True)["winner_model_id"],
                    "het_winner": select_winner_cheapest_within_50pct_bound(recs_het, ctx["dp"], use_time_block_se_floor=True)["winner_model_id"],
                }

    # Panel B US Deep SEC Exploratory (`28` regularized bundles)
    panel_b_out = _evaluate_panel_b_ridge_view(rows_view, entity_master_rows, feasible_pool_overrides, macro_series_by_eco, tier=tier, horizon_months=horizon_months, np=np, sp_stats=sp_stats)
    return {
        "panel_a_regularized": panel_a_out,
        "panel_b_us_sec_regularized": panel_b_out,
        "hazard5_continuous_scale_tb": h5_scale_out,
    }


def _build_h2_with_extended_h3(h2_method, h3_transform, tr_idxs, te_idxs, ey_all, is_tw_arr, all_rows, np, sp_stats):
    """Helper extending Hazard #2 `piecewise_centered`/`symmetric_censored`/`full_continuous` to all 13 transforms cleanly. Pure function."""
    ey_tr = ey_all[tr_idxs]
    ey_te = ey_all[te_idxs]
    tr_rows = [all_rows[int(i)] for i in tr_idxs]
    te_rows = [all_rows[int(i)] for i in te_idxs]
    if h2_method == "full_continuous":
        v_tr = np.isfinite(ey_tr)
        v_te = np.isfinite(ey_te)
        if int(np.sum(v_tr)) < 5 or int(np.sum(v_te)) < 1:
            return {"status": "insufficient_rows"}
        tres = apply_extended_hazard3_transform(h3_transform, ey_tr[v_tr], ey_te[v_te], [tr_rows[j] for j in np.flatnonzero(v_tr)], [te_rows[j] for j in np.flatnonzero(v_te)], np, sp_stats)
        if tres.get("status") != "ok":
            return {"status": tres.get("status", "failed")}
        X_tr = np.zeros((len(tr_idxs), 1), dtype=np.float64)
        X_te = np.zeros((len(te_idxs), 1), dtype=np.float64)
        X_tr[v_tr, 0] = tres["pre_tr"]
        X_te[v_te, 0] = tres["pre_te"]
        return {"status": "ok", "X_tr": X_tr, "X_te": X_te}

    pos_tr = np.isfinite(ey_tr) & (ey_tr > 0.0)
    pos_te = np.isfinite(ey_te) & (ey_te > 0.0)
    neg_tr = np.isfinite(ey_tr) & (ey_tr <= 0.0)
    neg_te = np.isfinite(ey_te) & (ey_te <= 0.0)
    if int(np.sum(pos_tr)) < 3:
        return {"status": "insufficient_positive_ey"}
    pos_r_tr = [tr_rows[j] for j in np.flatnonzero(pos_tr)]
    pos_r_te = [te_rows[j] for j in np.flatnonzero(pos_te)]
    v_pte = ey_te[pos_te] if int(np.sum(pos_te)) >= 1 else np.array([float(ey_tr[pos_tr][0])], dtype=np.float64)
    r_pte = pos_r_te if pos_r_te else [pos_r_tr[0]]
    t_pos = apply_extended_hazard3_transform(h3_transform, ey_tr[pos_tr], v_pte, pos_r_tr, r_pte, np, sp_stats)
    if t_pos.get("status") != "ok":
        return {"status": f"pos_{t_pos.get('status')}"}
    mu_p = float(np.mean(t_pos["pre_tr"]))
    ep_tr = np.zeros(len(tr_idxs), dtype=np.float64)
    ep_te = np.zeros(len(te_idxs), dtype=np.float64)
    ep_tr[pos_tr] = t_pos["pre_tr"] - mu_p
    if int(np.sum(pos_te)) >= 1:
        ep_te[pos_te] = t_pos["pre_te"] - mu_p
    np_tr = (~pos_tr).astype(np.float64)
    np_te = (~pos_te).astype(np.float64)
    if h2_method == "symmetric_censored":
        return {"status": "ok", "X_tr": np.column_stack([ep_tr, np_tr]), "X_te": np.column_stack([ep_te, np_te])}

    if int(np.sum(neg_tr)) < 3:
        return {"status": "insufficient_negative_ey"}
    neg_r_tr = [tr_rows[j] for j in np.flatnonzero(neg_tr)]
    neg_r_te = [te_rows[j] for j in np.flatnonzero(neg_te)]
    v_nte = ey_te[neg_te] if int(np.sum(neg_te)) >= 1 else np.array([float(ey_tr[neg_tr][0])], dtype=np.float64)
    r_nte = neg_r_te if neg_r_te else [neg_r_tr[0]]
    t_neg = apply_extended_hazard3_transform(h3_transform, ey_tr[neg_tr], v_nte, neg_r_tr, r_nte, np, sp_stats)
    if t_neg.get("status") != "ok":
        return {"status": f"neg_{t_neg.get('status')}"}
    mu_n = float(np.mean(t_neg["pre_tr"]))
    ne_tr = np.zeros(len(tr_idxs), dtype=np.float64)
    ne_te = np.zeros(len(te_idxs), dtype=np.float64)
    ne_tr[neg_tr] = t_neg["pre_tr"] - mu_n
    if int(np.sum(neg_te)) >= 1:
        ne_te[neg_te] = t_neg["pre_te"] - mu_n
    return {"status": "ok", "X_tr": np.column_stack([ep_tr, np_tr, ne_tr]), "X_te": np.column_stack([ep_te, np_te, ne_te])}


def _evaluate_panel_b_ridge_view(rows_view, entity_master_rows, feasible_pool_overrides, macro_series_by_eco, *, tier, horizon_months, np, sp_stats):
    """Evaluates US deep SEC exploratory Panel B (`2 x 7 x 2 = 28` combinations) with inner-CV ridge regularization. Pure function."""
    us_macro = ("imf_gov_debt_gdp",)
    req_macro = tuple(dict.fromkeys(us_macro + PANEL_A_H4_YIELD_COLS_3))
    req_all = tuple(dict.fromkeys(req_macro + PANEL_B_US_SEC_RATIO_COLS + ("earnings_yield",)))
    pb_rows = [
        r for r in rows_view
        if r.get("jurisdiction_exchange") == "US"
        and all(_parse_float_opt(r.get(c)) is not None for c in req_all)
    ]
    ctx = _precompute_view_cv_context(
        pb_rows,
        entity_master_rows,
        feasible_pool_overrides,
        {},
        tier=tier,
        horizon_months=horizon_months,
        macro_cols=(),
        raw_cols=req_all,
        np=np,
    )
    if ctx["status"] != "ok":
        return {"status": ctx["status"], "scope_qualifier": "us_subgroup_exploratory_n_lt_30_hazard6", "n_rows": len(pb_rows)}

    rows = ctx["rows"]
    parsed = ctx["parsed_cols"]
    ey_all = parsed["earnings_yield"]
    is_tw_arr = ctx["is_tw_arr"]

    pb_combos = {}
    recs_pb = {"cs": [], "tb": []}
    for h2 in PANEL_B_RIDGE_H2_METHODS:
        for h3 in PANEL_B_RIDGE_H3_TRANSFORMS:
            for h4 in ("2col", "3col"):
                cid = f"us_sec_{h2}__{h3}__h4_{h4}__inner_ridge"
                y_cols = PANEL_A_H4_YIELD_COLS_2 if h4 == "2col" else PANEL_A_H4_YIELD_COLS_3
                cols_m = us_macro + y_cols
                mats_sp = {}
                for sp_name in ("cs", "tb"):
                    sp_prep = ctx["splits"][sp_name]
                    if sp_prep["status"] != "ok":
                        continue
                    f_mats = []
                    ok_sp = True
                    for f_prep in sp_prep["folds"]:
                        tr_i, te_i = f_prep["tr_idxs"], f_prep["te_idxs"]
                        tr_rows = [rows[int(i)] for i in tr_i]
                        te_rows = [rows[int(i)] for i in te_i]
                        if sp_name == "cs":
                            wp = _prepare_fixed_and_causal_window_stats(macro_series_by_eco, cols_m, cutoff_month="2018-12")
                        elif tier == "tier1":
                            ex_m = {int(_month_to_int(_row_month_str(rows[int(i)]))) for i in te_i}
                            wp = _prepare_fixed_and_causal_window_stats(macro_series_by_eco, cols_m, cutoff_month="2018-12", exclude_month_ints=ex_m)
                        else:
                            b_lo = int(np.min([_month_to_int(_row_month_str(rows[int(i)])) for i in te_i]))
                            s_hi = int(np.max([_month_to_int(str(rows[int(i)].get("sell_month") or "")) for i in te_i]))
                            wp = _prepare_fixed_and_causal_window_stats(macro_series_by_eco, cols_m, cutoff_month="2018-12", exclude_min_int=b_lo, exclude_max_int=s_hi)
                        xm_tr, xm_te = _build_macro_matrix_from_window_cache(ctx, cols_m, wp, "W0_full_pre_cutoff", tr_i, te_i, np, sp_stats)
                        if xm_tr is None:
                            ok_sp = False
                            break
                        r_trs = []
                        r_tes = []
                        for rc in PANEL_B_US_SEC_RATIO_COLS:
                            tr_res = apply_extended_hazard3_transform(h3, parsed[rc][tr_i], parsed[rc][te_i], tr_rows, te_rows, np, sp_stats)
                            if tr_res.get("status") != "ok":
                                ok_sp = False
                                break
                            r_trs.append(tr_res["X_tr"][:, 0])
                            r_tes.append(tr_res["X_te"][:, 0])
                        if not ok_sp:
                            break
                        h2_r = _build_h2_with_extended_h3(h2, h3, tr_i, te_i, ey_all, is_tw_arr, rows, np, sp_stats)
                        if h2_r.get("status") != "ok":
                            ok_sp = False
                            break
                        f_mats.append((np.column_stack([xm_tr] + r_trs + [h2_r["X_tr"]]), np.column_stack([xm_te] + r_tes + [h2_r["X_te"]])))
                    if ok_sp:
                        mats_sp[sp_name] = f_mats
                ev, p_in = _evaluate_candidate_dual_cv(
                    ctx, mats_sp, horizon_months=horizon_months, use_inner_cv_ridge=True,
                    compute_calibration=False, compute_probes=False, np=np, sp_stats=sp_stats,
                )
                pb_combos[cid] = ev
                cost = (1 if h2 == "full_continuous" else 2) + H3_COST_RANK[h3] + (1 if h4 == "2col" else 2)
                if ev.get("status") == "ok":
                    for sp_n in ("cs", "tb"):
                        if sp_n in p_in:
                            recs_pb[sp_n].append({
                                "model_id": cid,
                                "cost_rank": cost,
                                "n_families": 7,
                                "company_means": p_in[sp_n]["company_means"],
                                "fold_ipw_scores": p_in[sp_n]["fold_ipw_scores"],
                            })

    return {
        "status": "ok",
        "scope_qualifier": "us_subgroup_exploratory_n_lt_30_hazard6",
        "n_rows": ctx["n_rows"],
        "n_companies": ctx["n_companies"],
        "combinations": pb_combos,
        "g1_19_paired_ladder": _run_g1_19_paired_ladder(recs_pb, ctx["dp"]),
    }


def _evaluate_view_worker(task):
    """Worker computing Suites 7A, 7B, and 7C for one authorized open view in parallel. Pure given inputs."""
    np, sp_stats, _, _ = _require_scientific_stack()
    t0 = time.perf_counter()
    vkey = task["vkey"]
    tier_v = "tier1" if vkey == "tier1" else "tier2"
    h_v = 0 if vkey == "tier1" else int(vkey[1:])
    vrows = task["vrows"]
    em = task["entity_master_rows"]
    fov = task["feasible_pool_overrides"]
    ms = task["macro_series"]

    s7a = _evaluate_suite7a_view(vrows, em, fov, tier=tier_v, horizon_months=h_v, np=np, sp_stats=sp_stats)
    s7b = _evaluate_suite7b_view(vrows, em, fov, ms, tier=tier_v, horizon_months=h_v, np=np, sp_stats=sp_stats)
    s7c = _evaluate_suite7c_view(vrows, em, fov, ms, tier=tier_v, horizon_months=h_v, np=np, sp_stats=sp_stats)
    return vkey, s7a, s7b, s7c, float(time.perf_counter() - t0)


def _compute_suite7b_structural_window_audit(macro_series_by_eco, pa_h1_rows, *, cutoff_month="2018-12", np, sp_stats):
    """Evaluates pre-cutoff structural balance (`22`-economy coverage, TW-vs-US overlap z-shifts, and CS `is_TW` leakage) for `W0..W9`. Pure function."""
    all_ecos = sorted(macro_series_by_eco)
    audit = {}
    h4_2_cols = PANEL_A_H4_YIELD_COLS_2
    h1_4_cols = PANEL_A_H1_MACRO_COLS
    h1_6_cols = h1_4_cols + h4_2_cols
    inspect_cols = tuple(dict.fromkeys(SUITE7B_H1_COLS + PANEL_A_H4_YIELD_COLS_2 + ("home_cb_balance_sheet_12m_pct",)))
    is_tw_pa = np.array([1.0 if r.get("jurisdiction_exchange") == "TW" else 0.0 for r in pa_h1_rows], dtype=np.float64)

    for w_rule in ALL_BASELINE_WINDOW_RULES:
        wp = _prepare_fixed_and_causal_window_stats(macro_series_by_eco, inspect_cols, cutoff_month=cutoff_month)
        # 1. Economy coverage (>= 60 months pre-cutoff for fixed; at end of 2018-12 for causal)
        eco_cov = {}
        c_end = _month_to_int(cutoff_month)
        for col in inspect_cols:
            cnt = 0
            for eco in all_ecos:
                st = (
                    wp["fixed_by_rule"][w_rule].get(eco, {}).get(col)
                    if w_rule in wp["fixed_by_rule"]
                    else wp["get_causal"](w_rule, eco, col, c_end)
                )
                if st is not None and st[2] >= 60:
                    cnt += 1
            eco_cov[col] = cnt

        # 2. Evaluate TW vs US overlap z-shift & stealth is_TW leakage on Panel A h1 (2004-2018)
        Z_all, _, valid_all, _, _ = compute_windowed_macro_transform(
            macro_series_by_eco,
            w_rule,
            h1_6_cols,
            pa_h1_rows,
            [],
            cutoff_month=cutoff_month,
            np=np,
        )
        tw_m = (is_tw_pa > 0.5) & valid_all
        us_m = (is_tw_pa < 0.5) & valid_all
        col_shifts = {}
        for j, col in enumerate(h1_6_cols):
            zt = Z_all[tw_m, j]
            zu = Z_all[us_m, j]
            if zt.size >= 5 and zu.size >= 5:
                col_shifts[col] = {
                    "abs_mean_diff_tw_us": abs(float(np.mean(zt)) - float(np.mean(zu))),
                    "abs_sd_diff_tw_us": abs(float(np.std(zt)) - float(np.std(zu))),
                }
        idx_h4 = [h1_6_cols.index(c) for c in h4_2_cols]
        idx_h1 = [h1_6_cols.index(c) for c in h1_4_cols]
        # Split halves deterministically on Panel A rows for leakage probe (CS folds 1-3 vs 4-5)
        f_tr = np.array([str(r.get("train_cv_fold")) in ("1", "2", "3") for r in pa_h1_rows], dtype=bool) & valid_all
        f_te = np.array([str(r.get("train_cv_fold")) in ("4", "5") for r in pa_h1_rows], dtype=bool) & valid_all
        lk_h4 = compute_exchange_leakage_probes(Z_all[f_tr][:, idx_h4], is_tw_pa[f_tr], Z_all[f_te][:, idx_h4], is_tw_pa[f_te], np)
        lk_h1 = compute_exchange_leakage_probes(Z_all[f_tr][:, idx_h1], is_tw_pa[f_tr], Z_all[f_te][:, idx_h1], is_tw_pa[f_te], np)
        lk_all6 = compute_exchange_leakage_probes(Z_all[f_tr], is_tw_pa[f_tr], Z_all[f_te], is_tw_pa[f_te], np)

        audit[w_rule] = {
            "economies_ge_60m_by_col": eco_cov,
            "panel_a_h1_valid_share": float(np.mean(valid_all)) if len(valid_all) > 0 else 0.0,
            "panel_a_h1_tw_us_z_shifts": col_shifts,
            "leakage_h4_2col": lk_h4,
            "leakage_h1_4macro": lk_h1,
            "leakage_h1_plus_h4_6macro": lk_all6,
        }
    return audit


def _summarize_suite7a_cross_view(s7a_by_view):
    """Aggregates Suite 7A across columns and views, tallying argmax wins vs G1-19 50% tie-band membership and wins. Pure function."""
    by_col = {}
    overall_t = {t: {"n_cells": 0, "argmax_wins_tb": 0, "g1_19_wins_tb": 0, "in_tb_50pct_band": 0, "max_ties": 0, "dec3": [], "dec5": []} for t in EXTENDED_H3_TRANSFORMS}
    for col, domain in SUITE6A_HAZARD3_COLS:
        per_t = {}
        for t in EXTENDED_H3_TRANSFORMS:
            v_docs = {}
            for vk in VIEW_KEYS:
                d = s7a_by_view[vk].get(col, {})
                tr = d.get("transforms", {}).get(t, {}) if d.get("status") == "ok" else {}
                if tr.get("status") == "ok":
                    v_docs[vk] = tr
            v3 = [v_docs[k]["deciding_gain_ipw"] for k in ("tier1", "h1", "h12") if k in v_docs]
            v5 = [v_docs[k]["deciding_gain_ipw"] for k in VIEW_KEYS if k in v_docs]
            cs5 = [v_docs[k]["cs_gain_ipw"] for k in VIEW_KEYS if k in v_docs]
            tb5 = [v_docs[k]["tb_gain_ipw"] for k in VIEW_KEYS if k in v_docs and v_docs[k]["tb_gain_ipw"] is not None]
            per_t[t] = {
                "n_views": len(v_docs),
                "mean_dec_3view": (math.fsum(v3) / len(v3)) if len(v3) == 3 else None,
                "mean_dec_all": (math.fsum(v5) / len(v5)) if v5 else None,
                "mean_cs_all": (math.fsum(cs5) / len(cs5)) if cs5 else None,
                "mean_tb_all": (math.fsum(tb5) / len(tb5)) if tb5 else None,
                "total_boundary_ties": sum(v["total_boundary_ties"] for v in v_docs.values()),
                "max_leverage_share": max((v["max_leverage_share"] for v in v_docs.values()), default=None),
                "min_tail_distinct": min((v["min_tail_distinct_ratio"] for v in v_docs.values() if v.get("min_tail_distinct_ratio") is not None), default=None),
                "min_cross_time_rho": min((v["min_cross_time_median_spearman"] for v in v_docs.values() if v.get("min_cross_time_median_spearman") is not None), default=None),
            }
        # Tally G1-19 TB ladder frequencies across populated views
        for vk in VIEW_KEYS:
            d = s7a_by_view[vk].get(col, {})
            if d.get("status") != "ok":
                continue
            tb_lad = d.get("g1_19_paired_ladder", {}).get("tb", {})
            if "winner_model_id" not in tb_lad:
                continue
            w_id = tb_lad["winner_model_id"]
            b_id = tb_lad["diagnostic_strictly_highest_model_id"]
            for row in tb_lad.get("ladder_table", []):
                tn = row["model_id"]
                overall_t[tn]["n_cells"] += 1
                if tn == b_id:
                    overall_t[tn]["argmax_wins_tb"] += 1
                if tn == w_id:
                    overall_t[tn]["g1_19_wins_tb"] += 1
                if row.get("inside_50pct_tie_band"):
                    overall_t[tn]["in_tb_50pct_band"] += 1
            for tn, td in d.get("transforms", {}).items():
                if td.get("status") == "ok":
                    overall_t[tn]["max_ties"] = max(overall_t[tn]["max_ties"], int(td.get("total_boundary_ties") or 0))
        for t in EXTENDED_H3_TRANSFORMS:
            if per_t[t]["mean_dec_3view"] is not None:
                overall_t[t]["dec3"].append(per_t[t]["mean_dec_3view"])
            if per_t[t]["mean_dec_all"] is not None:
                overall_t[t]["dec5"].append(per_t[t]["mean_dec_all"])
        by_col[col] = {"domain": domain, "transforms": per_t}

    aggregate = {}
    for t, st in overall_t.items():
        n_c = max(1, st["n_cells"])
        aggregate[t] = {
            "cost_rank": H3_COST_RANK[t],
            "n_cells_tb": st["n_cells"],
            "argmax_wins_tb": st["argmax_wins_tb"],
            "g1_19_wins_tb": st["g1_19_wins_tb"],
            "in_tb_50pct_band_count": st["in_tb_50pct_band"],
            "in_tb_50pct_band_rate": float(st["in_tb_50pct_band"] / n_c),
            "max_boundary_ties_single_cell": st["max_ties"],
            "mean_dec_3view_across_cols": (math.fsum(st["dec3"]) / len(st["dec3"])) if st["dec3"] else None,
        }
    return {"by_column": by_col, "aggregate_summary": aggregate}


def _summarize_suite7c_cross_view(s7c_by_view):
    """Aggregates regularized Panel A (79 combos) across 3-view (`tier1,h1,h12`) and 5-view horizons cleanly. Pure function."""
    first_pa = s7c_by_view["tier1"]["panel_a_regularized"]
    cids = sorted(first_pa.get("combinations", {}).keys()) if first_pa.get("status") == "ok" else []
    summary = []
    for cid in cids:
        v_docs = {}
        for vk in VIEW_KEYS:
            pa = s7c_by_view[vk]["panel_a_regularized"]
            if pa.get("status") == "ok" and cid in pa["combinations"]:
                cd = pa["combinations"][cid]
                if cd.get("status") == "ok":
                    v_docs[vk] = cd
        if not v_docs:
            continue
        d3 = [v_docs[k]["deciding_gain_ipw"] for k in ("tier1", "h1", "h12") if k in v_docs]
        d5 = [v_docs[k]["deciding_gain_ipw"] for k in VIEW_KEYS if k in v_docs]
        tb5 = [v_docs[k]["tb_gain_ipw"] for k in VIEW_KEYS if k in v_docs and v_docs[k]["tb_gain_ipw"] is not None]
        cs5 = [v_docs[k]["cs_gain_ipw"] for k in VIEW_KEYS if k in v_docs]
        first_vk = next(iter(v_docs))
        summary.append({
            "combo_id": cid,
            "cost_rank": v_docs[first_vk]["cost_rank"],
            "n_views_ok": len(v_docs),
            "mean_deciding_3view": (math.fsum(d3) / 3.0) if len(d3) == 3 else None,
            "mean_deciding_5view": (math.fsum(d5) / 5.0) if len(d5) == 5 else None,
            "mean_cs_5view": (math.fsum(cs5) / 5.0) if len(cs5) == 5 else None,
            "mean_tb_5view": (math.fsum(tb5) / 5.0) if len(tb5) == 5 else None,
            "deciding_by_view": {k: v["deciding_gain_ipw"] for k, v in v_docs.items()},
            "cs_by_view": {k: v["cs_gain_ipw"] for k, v in v_docs.items()},
            "tb_by_view": {k: v["tb_gain_ipw"] for k, v in v_docs.items()},
            "tb_lambda_by_view": {k: v["tb_median_lambda"] for k, v in v_docs.items()},
            "max_cond_within_eco_all5": max((v["max_cond_within_eco"] for v in v_docs.values() if v.get("max_cond_within_eco") is not None), default=None),
            "max_r2_is_tw_linear": max((v["max_r2_is_tw_linear"] for v in v_docs.values() if v.get("max_r2_is_tw_linear") is not None), default=None),
            "max_r2_is_tw_quadratic": max((v["max_r2_is_tw_quadratic"] for v in v_docs.values() if v.get("max_r2_is_tw_quadratic") is not None), default=None),
            "total_boundary_ties": sum(int(v.get("total_boundary_ties") or 0) for v in v_docs.values()),
            "min_tail_distinct": min((v["min_tail_distinct_ratio"] for v in v_docs.values() if v.get("min_tail_distinct_ratio") is not None), default=None),
        })
    summary.sort(key=lambda r: (r["mean_deciding_5view"] if r["mean_deciding_5view"] is not None else -999.0), reverse=True)
    return summary


def run_stage5_mitigation_selection_and_window_diagnostics(
    *,
    data_dir,
    pipeline_dir,
    score_quadrants_arg="authorized",
    max_workers=5,
):
    """Runs Stage 5 empirical smoother tie-band selection, 10-window baseline audit, and regularized cross-hazard Suites 7A–7C on authorized open quadrants. Pure given disk state."""
    np, sp_stats, _, _ = _require_scientific_stack()
    data_p = Path(data_dir).resolve()
    pipe_p = Path(pipeline_dir).resolve()
    locks_p = data_p / "processed" / "locks"
    aligned_p = data_p / "processed" / "aligned_base"

    ledger_auth = inspect_authorized_open_quadrants(locks_p / "opening_ledger.tsv")
    score_quadrants = parse_score_quadrants_arg(score_quadrants_arg, ledger_auth["authorized_open"])

    g3_doc = json.loads((pipe_p / "gate1_parameters_v3.json").read_text(encoding="utf-8"))
    s05_ov = g3_doc.get("decisions", {}).get("G1-03_frame_definition", {}).get("s05_feasible_pool_override")
    feasible_pool_overrides = s05_ov if isinstance(s05_ov, dict) else None

    loaded = _load_authorized_open_views_and_suite5(
        entity_master_path=locks_p / "entity_master_v1.tsv",
        tier1_path=aligned_p / "aligned_tier1_train.tsv",
        tier2_path=aligned_p / "aligned_tier2_train.tsv",
        score_quadrants=score_quadrants,
        authorized_open=ledger_auth["authorized_open"],
    )

    macro_cols_all = tuple(dict.fromkeys(PANEL_A_H1_MACRO_COLS + PANEL_A_H4_YIELD_COLS_3 + SUITE7B_H1_COLS))
    scored_out = {}
    workers = max(1, min(int(max_workers), len(VIEW_KEYS), os.cpu_count() or 1))

    for q_id in score_quadrants:
        cut_m = "2018-12" if q_id.endswith("_18") else "2022-12"
        m_series = load_precutoff_macro_series_by_economy(
            aligned_p / "macro_monthly_panel.tsv",
            cutoff_month=cut_m,
            columns=macro_cols_all,
        )
        # Structural Suite 7B audit on Panel A h1 rows
        h1_rows = loaded["stored_views"][q_id]["h1"]
        pa_h1 = [
            r for r in h1_rows
            if all(_parse_float_opt(r.get(c)) is not None for c in PANEL_A_H1_MACRO_COLS + PANEL_A_H4_YIELD_COLS_2 + PANEL_A_H3_RATIO_COLS)
            and (_parse_float_opt(r.get("earnings_yield")) is not None or r.get("jurisdiction_exchange") == "TW")
        ]
        s7b_struct = _compute_suite7b_structural_window_audit(m_series, pa_h1, cutoff_month=cut_m, np=np, sp_stats=sp_stats)

        tasks = [
            {
                "vkey": vkey,
                "vrows": loaded["stored_views"][q_id][vkey],
                "entity_master_rows": loaded["entity_master_rows"],
                "feasible_pool_overrides": feasible_pool_overrides,
                "macro_series": m_series,
            }
            for vkey in VIEW_KEYS
        ]
        res_by_v = {}
        if workers > 1 and len(tasks) > 1:
            mp_ctx = multiprocessing.get_context("fork") if hasattr(os, "fork") else multiprocessing.get_context()
            with concurrent.futures.ProcessPoolExecutor(max_workers=workers, mp_context=mp_ctx) as pool:
                fut_map = {pool.submit(_evaluate_view_worker, t): t["vkey"] for t in tasks}
                for fut in concurrent.futures.as_completed(fut_map):
                    vk, r7a, r7b, r7c, dt = fut.result()
                    res_by_v[vk] = (r7a, r7b, r7c)
                    print(f"[{q_id} {vk}] Suites 7A-7C completed in {dt:.1f}s", flush=True)
        else:
            for t in tasks:
                vk, r7a, r7b, r7c, dt = _evaluate_view_worker(t)
                res_by_v[vk] = (r7a, r7b, r7c)
                print(f"[{q_id} {vk}] Suites 7A-7C completed in {dt:.1f}s", flush=True)

        s7a_views = {vk: res_by_v[vk][0] for vk in VIEW_KEYS}
        s7b_views = {vk: res_by_v[vk][1] for vk in VIEW_KEYS}
        s7c_views = {vk: res_by_v[vk][2] for vk in VIEW_KEYS}

        scored_out[q_id] = {
            "cutoff_month": cut_m,
            "suite7a_by_view": s7a_views,
            "suite7a_cross_view_summary": _summarize_suite7a_cross_view(s7a_views),
            "suite7b_structural_window_audit": s7b_struct,
            "suite7b_predictive_by_view": s7b_views,
            "suite7c_by_view": s7c_views,
            "suite7c_panel_a_cross_view_summary": _summarize_suite7c_cross_view(s7c_views),
        }

    report = {
        "generated_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "scope_boundaries_enforced": {
            "authorized_open_quadrants": ledger_auth["authorized_open"],
            "closed_open_quadrants": ledger_auth["closed_open"],
            "sealed_locked_test_quadrants": ledger_auth["sealed_locked_test"],
            "scored_open_quadrants": score_quadrants,
            "locked_test_rows_read": loaded["guard_counts"]["locked_test_rows_read"],
            "post_2018_value_rows_stored": loaded["guard_counts"]["post_2018_value_rows_stored"],
            "d02_v2_preregistration_created": False,
            "stage5_evaluate_value_executed": False,
            "predictive_model_designed": False,
            "hazard1_baseline_start_window": "deferred_undecided_pending_student",
        },
        "scored_authorized_quadrants": scored_out,
        "suite5_all_quadrant_value_free_matrix": loaded["suite5_matrix"],
    }
    assert_no_private_identifiers(report)
    payload_str = json.dumps(report, indent=2, sort_keys=True)
    if HOME_LEAK_RE.search(payload_str) or "C:\\Users\\" in payload_str:
        raise LockViolationError("Personal home path leaked into serialized Stage 5 selection diagnostics payload")
    return report


def _print_compact_summary(report):
    """Prints a concise aggregate-only summary to stdout (zero prices, tickers, or entity_ids). Pure printer."""
    sb = report["scope_boundaries_enforced"]
    print(
        f"Stage5 Mitigation Selection & Window Diagnostics: authorized_scored={sb['scored_open_quadrants']}, "
        f"closed_open={sb['closed_open_quadrants']}, locked_test_rows_read={sb['locked_test_rows_read']}, "
        f"post_2018_value_rows_stored={sb['post_2018_value_rows_stored']}"
    )
    for q_id, q_doc in report["scored_authorized_quadrants"].items():
        top5 = q_doc["suite7c_panel_a_cross_view_summary"][:5]
        print(f"  [{q_id}] Suite 7C top5 Panel A regularized combinations:")
        for row in top5:
            d5 = row["mean_deciding_5view"]
            d3 = row["mean_deciding_3view"]
            cs5 = row["mean_cs_5view"]
            tb5 = row["mean_tb_5view"]
            d5_s = f"{d5:+.5f}" if isinstance(d5, (int, float)) else "None"
            d3_s = f"{d3:+.5f}" if isinstance(d3, (int, float)) else "None"
            cs5_s = f"{cs5:+.5f}" if isinstance(cs5, (int, float)) else "None"
            tb5_s = f"{tb5:+.5f}" if isinstance(tb5, (int, float)) else "None"
            print(
                f"    {row['combo_id']}: dec5={d5_s}, dec3={d3_s}, "
                f"cs5={cs5_s}, tb5={tb5_s}, ties={row['total_boundary_ties']}"
            )


def main(argv=None):
    """CLI entrypoint running Suites 7A–7C on authorized open quadrants and writing JSON results."""
    parser = argparse.ArgumentParser(description="Run Stage 5 empirical smoother tie-band selection, baseline-window audit, and regularized cross-hazard diagnostics.")
    parser.add_argument("--data-dir", default="", help="Optional Data Downloads/Pipeline data override.")
    parser.add_argument("--pipeline-dir", default="", help="Optional Data pipeline directory override.")
    parser.add_argument("--out", "--output", "--output-json", dest="output_json", default="", help="Output JSON path (defaults to processed/diagnostics/stage5_mitigation_selection_and_window_diagnostics.json).")
    parser.add_argument("--score-quadrants", default="authorized", help="Quadrants to score ('authorized' default, or comma-separated authorized quadrant IDs).")
    parser.add_argument("--max-workers", type=int, default=5, help="Bounded worker process count across views.")
    args = parser.parse_args(argv)

    repo_root = find_repo_root(Path(__file__).resolve())
    paths = build_project_paths(repo_root)
    data_dir = Path(args.data_dir).resolve() if args.data_dir else paths["pipeline_data_dir"]
    pipeline_dir = Path(args.pipeline_dir).resolve() if args.pipeline_dir else paths["pipeline_dir"]
    out_path = Path(args.output_json).resolve() if args.output_json else (data_dir / "processed" / "diagnostics" / "stage5_mitigation_selection_and_window_diagnostics.json")

    report = run_stage5_mitigation_selection_and_window_diagnostics(
        data_dir=data_dir,
        pipeline_dir=pipeline_dir,
        score_quadrants_arg=args.score_quadrants,
        max_workers=args.max_workers,
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    _print_compact_summary(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
