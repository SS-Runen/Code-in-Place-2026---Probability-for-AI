"""Reusable lock-compliant Stage 5 diagnostics for selective macro smoothing (`Suite 9A`), in-context `H2/H3/H5` confidence & selection strategy (`Suite 9B`), and coupled-pair macro smoothing reconciliation (`Suite 9C`).

Written on 2026-12-17 (updated 2026-12-18 for Suite 9C coupled-pair smoothing audit) implementing student decisions on orthogonal 1-family macro screening, locked `D1 Option A + H6-Split`, `D2 pair1_10y_curve`, `D3 + D3-Window (W5_2004_tw_us_overlap)`, `D5 Option A`, and `gate1_parameters_v4.json`.
Strictly evaluates authorized open `Q1_18` (`<= 2018-12`, zero `locked_test_company` access, zero `2019-2026` values, zero `24`-family Stage 5 `evaluate-value` verdicts before student `G1-25` prior, zero private identifiers, zero `/home/` leaks).
"""
import argparse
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

from core.calibration_diagnostics import _require_scientific_stack, assert_no_private_identifiers
from core.locks import LockViolationError
from core.paths import build_project_paths, find_repo_root
from core.scoring import (
    Z_50PCT_TWO_SIDED,
    compute_ipw_company_mean_score,
    compute_paired_score_difference_se,
    compute_paired_time_block_se,
    compute_realized_stratum_ipw_weights,
    select_winner_cheapest_within_50pct_bound,
)
from core.stage5_cross_hazard_interaction_diagnostics import (
    PANEL_A_H1_MACRO_COLS,
    PANEL_A_H3_RATIO_COLS,
    PANEL_A_H4_YIELD_COLS_2,
    _precompute_view_cv_context,
    compute_exchange_leakage_probes,
    compute_matrix_collinearity_diagnostics,
    load_precutoff_macro_series_by_economy,
)
from core.stage5_hazard_mitigation_diagnostics import (
    HOME_LEAK_RE,
    _load_authorized_open_views_and_suite5,
    _parse_float_opt,
    inspect_authorized_open_quadrants,
    parse_score_quadrants_arg,
)
from core.stage5_locked_mitigation_and_macro_diagnostics import (
    CONFIRMATORY_GLOBAL_MACRO_COLS,
    CONFIRMATORY_WITHIN_ECO_MACRO_COLS,
    LOCKED_WINDOW,
    MACRO_SMOOTHER_OPTIONS,
    _compute_global_w5_z_pair,
    _load_global_month_series,
    build_canonical_24_family_specs,
)
from core.stage5_mitigation_selection_and_window_diagnostics import (
    DEFAULT_RIDGE_GRID,
    H3_COST_RANK,
    _build_h2_with_extended_h3,
    _build_macro_matrix_from_window_cache,
    _prepare_fixed_and_causal_window_stats,
    _row_month_str,
    _two_pass_mean_sd,
    apply_extended_hazard3_transform,
    fit_and_score_heteroscedastic_scale_diagnostic,
    select_inner_cv_ridge_lambda,
)
from stages.stage3_evaluate import (
    LN10,
    _estimate_fold_student_t_df,
    _month_to_int,
    build_purged_time_block_folds,
)

SUITE9_MACRO_SMOOTHERS = MACRO_SMOOTHER_OPTIONS
SUITE9_RATIO_SMOOTHERS = (
    "yeo_johnson_softsign",
    "robust_softsign",
    "robust_softsign_c3",
    "robust_arctan",
    "robust_arctan_c3",
)
SUITE9_H2_VARIANTS = (
    ("symmetric_censored", 1),
    ("piecewise_centered", 2),
    ("linear_isolated_neg_ey_branch", 3),
    ("unconstrained_quad_on_h2", 4),
)
PANEL_A_MACRO_6 = PANEL_A_H1_MACRO_COLS + PANEL_A_H4_YIELD_COLS_2
PANEL_A_EXT_WITHIN_MACRO_COLS = PANEL_A_MACRO_6 + ("home_credit_spread", "home_m2_12m_pct", "imf_cpi_annual_pct")
PANEL_A_EXT_GLOBAL_MACRO_COLS = ("epu_global_index",)
PANEL_A_EXT_MACRO_10 = PANEL_A_EXT_WITHIN_MACRO_COLS + PANEL_A_EXT_GLOBAL_MACRO_COLS
PANEL_B_RATIO_COLS = (
    "operating_margin",
    "roe",
    "gross_profitability",
    "book_to_market",
    "trailing_12m_div_yield",
    "earnings_yield",
)
EXPLORATORY_WITHIN_ECO_MACRO_COLS = (
    ("us_yield_curve_10y_3m", "long_rates_yield_curve"),
    ("us_10y_cmt_yield", "long_rates_yield_curve"),
    ("us_rdpi_12m_pct", "income_consumption_profits"),
    ("us_corp_profits_12m_pct", "income_consumption_profits"),
    ("oecd_cli_index", "oecd_cli_stage4"),
    ("us_treasury_deficit_outlay_pct", "us_treasury_mts_stage4"),
)
Z_75PCT_ONE_SIDED = 0.6744897501960817
Z_90PCT_ONE_SIDED = 1.2815515655446004
Z_95PCT_ONE_SIDED = 1.6448536269514722
Z_95PCT_TWO_SIDED = 1.959963984540054


def _norm_cdf(z_val):
    """Exact Gaussian CDF Phi(z) giving one-sided superiority confidence P(Delta > 0). Pure function."""
    z = float(z_val)
    if not math.isfinite(z):
        return None
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def _two_sided_p(z_val):
    """Exact two-sided normal p-value 2 * (1 - Phi(|z|)). Pure function."""
    z = float(z_val)
    if not math.isfinite(z):
        return None
    return math.erfc(abs(z) / math.sqrt(2.0))


def compute_paired_comparison_with_confidence(
    company_means_cand,
    company_means_ref,
    fold_scores_cand,
    fold_scores_ref,
    draw_prob_by_company,
):
    """Computes paired IPW difference, max(SE_company, SE_time_block), z-stat, one-sided P(Delta > 0), and 95% CI. Pure function."""
    c_stats = compute_paired_score_difference_se(
        company_means_cand,
        company_means_ref,
        draw_prob_by_company,
        require_identical_sets=True,
    )
    delta = float(c_stats["paired_diff"])
    se_co = float(c_stats["paired_se"])
    se_tb = None
    fold_wins = None
    n_folds = 0
    if fold_scores_cand and fold_scores_ref and len(fold_scores_cand) == len(fold_scores_ref) and len(fold_scores_cand) >= 2:
        tb_stats = compute_paired_time_block_se(fold_scores_cand, fold_scores_ref)
        se_tb = float(tb_stats["paired_se_time_block"])
        fold_wins = sum(1 for a, b in zip(fold_scores_cand, fold_scores_ref) if float(a) > float(b))
        n_folds = len(fold_scores_cand)
    se_eff = max(se_co, se_tb) if se_tb is not None else se_co
    if se_eff > 1e-15:
        z_stat = delta / se_eff
        conf_gt0 = _norm_cdf(z_stat)
        p_two = _two_sided_p(z_stat)
    else:
        z_stat = 0.0
        conf_gt0 = 0.5
        p_two = 1.0
    return {
        "delta_ipw": delta,
        "se_company": se_co,
        "se_time_block": se_tb,
        "se_eff": se_eff,
        "z_stat": z_stat,
        "one_sided_conf_gt0": conf_gt0,
        "two_sided_p": p_two,
        "ci95_low": delta - Z_95PCT_TWO_SIDED * se_eff,
        "ci95_high": delta + Z_95PCT_TWO_SIDED * se_eff,
        "inside_50pct_band": abs(delta) <= Z_50PCT_TWO_SIDED * se_eff,
        "n_common_companies": int(c_stats["n_common_companies"]),
        "tb_fold_wins": fold_wins,
        "tb_n_folds": n_folds,
    }


def compute_fast_pit_coverages_50_90_95(pit_m, is_tw_te, pw_arr, tw_w_arr, np):
    """Vectorized exact empirical central PIT coverages (50%, 90%, 95%) matching `compute_calibration_metrics` L167-174 without repeated KS tests. Pure function."""
    def _cov_dict(arr):
        a_np = np.asarray(arr, dtype=np.float64)
        if int(a_np.size) < 2:
            return None
        u = np.clip(a_np, 1e-12, 1.0 - 1e-12)
        return {
            "50pct": float(np.mean((u >= 0.25) & (u <= 0.75))),
            "90pct": float(np.mean((u >= 0.05) & (u <= 0.95))),
            "95pct": float(np.mean((u >= 0.025) & (u <= 0.975))),
        }

    tw_m = np.asarray(is_tw_te, dtype=np.float64) > 0.5
    pm = np.asarray(pit_m, dtype=np.float64)
    m_all = _cov_dict(pm)
    m_tw = _cov_dict(pm[tw_m]) if int(np.sum(tw_m)) >= 10 else None
    m_us = _cov_dict(pm[~tw_m]) if int(np.sum(~tw_m)) >= 10 else None

    if pw_arr is not None and int(np.asarray(pw_arr).size) >= 2:
        pw = np.asarray(pw_arr, dtype=np.float64)
        tw_w = np.asarray(tw_w_arr, dtype=np.float64) > 0.5
        w_all = _cov_dict(pw)
        w_tw = _cov_dict(pw[tw_w]) if int(np.sum(tw_w)) >= 10 else None
        w_us = _cov_dict(pw[~tw_w]) if int(np.sum(~tw_w)) >= 10 else None
    else:
        w_all, w_tw, w_us = None, None, None

    m50_all = m_all["50pct"] if m_all else None
    m90_all = m_all["90pct"] if m_all else None
    m95_all = m_all["95pct"] if m_all else None
    w95_all = w_all["95pct"] if w_all else None
    m95_tw = m_tw["95pct"] if m_tw else None
    m95_us = m_us["95pct"] if m_us else None
    w95_tw = w_tw["95pct"] if w_tw else None
    w95_us = w_us["95pct"] if w_us else None

    cal_err_95 = 0.5 * (abs(m95_all - 0.95) + abs(w95_all - 0.95)) if (m95_all is not None and w95_all is not None) else None
    tw_us_parts = [abs(x - 0.95) for x in (m95_tw, m95_us, w95_tw, w95_us) if x is not None]
    cal_err_95_tw_us = (math.fsum(tw_us_parts) / len(tw_us_parts)) if tw_us_parts else cal_err_95
    return {
        "m50_all": m50_all,
        "m90_all": m90_all,
        "m95_all": m95_all,
        "w95_all": w95_all,
        "m95_tw": m95_tw,
        "m95_us": m95_us,
        "w95_tw": w95_tw,
        "w95_us": w95_us,
        "cal_err_95": cal_err_95,
        "cal_err_95_tw_us": cal_err_95_tw_us,
    }


def _extract_pos_pit_w_and_tw(pit_w, is_tw_te, pos_te_mask, np):
    """Handles both already-masked `pit_w` (length `sum(pos_te_mask)`) and full-length `pit_w` (`len(pos_te_mask)`). Pure function."""
    mask = np.asarray(pos_te_mask, dtype=bool).ravel()
    n_pos = int(np.sum(mask))
    if n_pos < 1:
        return None, None
    pw_raw = np.asarray(pit_w, dtype=np.float64).ravel()
    tw_raw = np.asarray(is_tw_te, dtype=np.float64).ravel()
    if int(pw_raw.size) == int(mask.size):
        pw_pos = pw_raw[mask]
    elif int(pw_raw.size) == n_pos:
        pw_pos = pw_raw
    else:
        raise ValueError(f"pit_w length {pw_raw.size} matches neither total rows {mask.size} nor positive rows {n_pos}")
    tw_pos = tw_raw[mask] if int(tw_raw.size) == int(mask.size) else tw_raw
    return pw_pos, tw_pos


def compute_ipw_accuracy_and_calibration(
    *,
    eids_te,
    m_te,
    w_te,
    pred_m,
    pred_w_med,
    pred_w_mean,
    pit_m,
    pit_w,
    is_tw_te,
    pos_te_mask,
    dp,
    np,
):
    """Computes IPW company-mean MAE/RMSE in log-return percentage points (pp) and 95% PIT calibration error. Pure function."""
    m_ae = 100.0 * np.abs(m_te - pred_m)
    m_se = (100.0 * (m_te - pred_m)) ** 2
    w_ae = 100.0 * np.abs(w_te - pred_w_med)
    w_se = (100.0 * (w_te - pred_w_mean)) ** 2
    m_ae_co, m_se_co, w_ae_co, w_se_co = {}, {}, {}, {}
    for i, eid in enumerate(eids_te):
        m_ae_co.setdefault(eid, []).append(float(m_ae[i]))
        m_se_co.setdefault(eid, []).append(float(m_se[i]))
        w_ae_co.setdefault(eid, []).append(float(w_ae[i]))
        w_se_co.setdefault(eid, []).append(float(w_se[i]))

    m_mae_ipw = compute_ipw_company_mean_score(m_ae_co, dp)["ipw_company_mean_score"]
    m_rmse_ipw = math.sqrt(max(0.0, compute_ipw_company_mean_score(m_se_co, dp)["ipw_company_mean_score"]))
    w_mae_ipw = compute_ipw_company_mean_score(w_ae_co, dp)["ipw_company_mean_score"]
    w_rmse_ipw = math.sqrt(max(0.0, compute_ipw_company_mean_score(w_se_co, dp)["ipw_company_mean_score"]))

    pw_pos, tw_pos = _extract_pos_pit_w_and_tw(pit_w, is_tw_te, pos_te_mask, np)
    cal_d = compute_fast_pit_coverages_50_90_95(pit_m, is_tw_te, pw_pos, tw_pos, np)
    return {
        "m_mae_pp": float(m_mae_ipw),
        "m_rmse_pp": float(m_rmse_ipw),
        "w_mae_pp": float(w_mae_ipw),
        "w_rmse_pp": float(w_rmse_ipw),
        **cal_d,
        "m_ae_company_means": m_ae_co,
        "w_ae_company_means": w_ae_co,
    }


def precompute_inner_ridge_target_cache(m_tr, w_tr, tr_rows, cv_kind, horizon_months, *, np):
    """Precomputes fold index splits and target vectors once per outer fold for exact `select_inner_cv_ridge_lambda` parity. Pure function."""
    m_arr = np.asarray(m_tr, dtype=np.float64).ravel()
    w_arr = np.asarray(w_tr, dtype=np.float64).ravel()
    n = int(m_arr.size)
    pos_all = w_arr > 0.0
    z_all = np.zeros(n, dtype=np.float64)
    if np.any(pos_all):
        z_all[pos_all] = np.log(w_arr[pos_all])

    def _pack(splits_raw):
        packed = []
        for i_tr, i_va in splits_raw:
            m_itr = m_arr[i_tr]
            mu_m0 = float(np.mean(m_itr))
            w_itr = w_arr[i_tr]
            pos_itr = w_itr > 0.0
            n_pos_tr = int(np.sum(pos_itr))
            p0_hat = ((len(i_tr) - n_pos_tr) + 0.5) / (len(i_tr) + 1.0)
            z_pos = z_all[i_tr][pos_itr]
            mu_z0 = float(np.mean(z_pos)) if z_pos.size else 0.0
            packed.append({
                "i_tr": i_tr,
                "i_va": i_va,
                "n_tr": int(i_tr.size),
                "n_va": int(i_va.size),
                "n_pos_tr": n_pos_tr,
                "pos_itr": pos_itr,
                "m_itr": m_itr,
                "m_iva": m_arr[i_va],
                "mu_m0": mu_m0,
                "m_ctr": m_itr - mu_m0,
                "p0_hat": p0_hat,
                "z_pos": z_pos,
                "mu_z0": mu_z0,
                "z_ctr": (z_pos - mu_z0) if z_pos.size else z_pos,
                "w_iva": w_arr[i_va],
                "pos_va": (w_arr[i_va] > 0.0),
                "z_iva_pos": z_all[i_va][w_arr[i_va] > 0.0],
            })
        return packed

    split_groups = []
    if n >= 15:
        if cv_kind == "cs":
            uniq_eids = sorted({str(r["entity_id"]) for r in tr_rows})
            if len(uniq_eids) >= 6:
                fmap = {eid: idx % 3 for idx, eid in enumerate(uniq_eids)}
                r_fold = np.array([fmap[str(r["entity_id"])] for r in tr_rows], dtype=np.int64)
                raw = [(np.flatnonzero(r_fold != k), np.flatnonzero(r_fold == k)) for k in range(3)]
                split_groups.append(_pack(raw))
        else:
            b_ints = np.array([_month_to_int(_row_month_str(r)) for r in tr_rows], dtype=np.int64)
            s_ints = np.array([_month_to_int(str(r.get("sell_month") or r.get("month") or "")) for r in tr_rows], dtype=np.int64)
            uniq_s = sorted(set(int(s) for s in s_ints))
            n_blk = 3 if len(uniq_s) >= 6 else (2 if len(uniq_s) >= 4 else 1)
            if n_blk >= 2:
                nu = len(uniq_s)
                for nb_try in (n_blk, 2):
                    raw = []
                    for b in range(nb_try):
                        lo_i, hi_i = (b * nu) // nb_try, ((b + 1) * nu) // nb_try
                        if hi_i <= lo_i:
                            continue
                        blk_s = set(uniq_s[lo_i:hi_i])
                        te_m = np.array([int(s) in blk_s for s in s_ints], dtype=bool)
                        if not np.any(te_m):
                            continue
                        te_bmin, te_smax = int(np.min(b_ints[te_m])), int(np.max(s_ints[te_m]))
                        tr_m = (s_ints < te_bmin) | (b_ints > te_smax)
                        raw.append((np.flatnonzero(tr_m), np.flatnonzero(te_m)))
                    split_groups.append(_pack(raw))
    return {"n": n, "split_groups": split_groups}


def select_inner_cv_ridge_lambda_from_cache(X_tr, inner_cache, *, ridge_grid=DEFAULT_RIDGE_GRID, np):
    """Exact bit-for-bit replica of `select_inner_cv_ridge_lambda` reusing precomputed split indices & target vectors. Pure function."""
    grid = tuple(float(lam) for lam in ridge_grid if math.isfinite(float(lam)) and float(lam) >= 0.0) or DEFAULT_RIDGE_GRID
    X_arr = np.asarray(X_tr, dtype=np.float64)
    n = int(inner_cache["n"])
    if X_arr.ndim == 1:
        X_arr = X_arr.reshape(n, 1)
    p = int(X_arr.shape[1])
    if p == 0 or n < 15:
        return grid[0], {"status": "skipped_small_or_empty", "selected_lambda": grid[0]}

    chosen_folds = None
    min_tr_n = max(10, p + 3)
    for grp in inner_cache["split_groups"]:
        cand = [f for f in grp if f["n_tr"] >= min_tr_n and f["n_va"] >= 3 and f["n_pos_tr"] >= 3]
        if len(cand) >= 2:
            chosen_folds = cand
            break
    if not chosen_folds:
        fb = 10.0 if 10.0 in grid else grid[min(2, len(grid) - 1)]
        return fb, {"status": "fallback_insufficient_inner_folds", "selected_lambda": fb}

    prepared = []
    for f in chosen_folds:
        X_itr, X_iva = X_arr[f["i_tr"]], X_arr[f["i_va"]]
        mu_x = X_itr.mean(axis=0)
        sd_x = X_itr.std(axis=0)
        sd_x = np.where(sd_x < 1e-12, 1.0, sd_x)
        Z_itr = (X_itr - mu_x[None, :]) / sd_x[None, :]
        Z_iva = (X_iva - mu_x[None, :]) / sd_x[None, :]
        z_mean_m = Z_itr.mean(axis=0)
        Zm_c = Z_itr - z_mean_m[None, :]
        Z_pos = Z_itr[f["pos_itr"]]
        z_mean_z = Z_pos.mean(axis=0)
        Zz_c = Z_pos - z_mean_z[None, :]
        prepared.append({
            **f,
            "Z_itr": Z_itr,
            "Z_iva": Z_iva,
            "Z_pos": Z_pos,
            "z_mean_m": z_mean_m,
            "gram_m": Zm_c.T @ Zm_c,
            "rhs_m": Zm_c.T @ f["m_ctr"],
            "z_mean_z": z_mean_z,
            "gram_z": Zz_c.T @ Zz_c,
            "rhs_z": Zz_c.T @ f["z_ctr"],
        })

    eye_p = np.eye(p, dtype=np.float64)
    mean_scores = {}
    best_lam, best_ll = grid[0], -float("inf")
    for lam in grid:
        fold_lls = []
        reg_p = lam * eye_p
        ok_l = True
        for fi in prepared:
            try:
                beta_m = np.linalg.solve(fi["gram_m"] + reg_p, fi["rhs_m"])
                b0_m = fi["mu_m0"] - float(np.dot(fi["z_mean_m"], beta_m))
                res_m = fi["m_itr"] - (b0_m + (fi["Z_itr"] @ beta_m))
                var_m = max(float(np.mean(res_m * res_m)), 1e-6)
                beta_z = np.linalg.solve(fi["gram_z"] + reg_p, fi["rhs_z"])
                b0_z = fi["mu_z0"] - float(np.dot(fi["z_mean_z"], beta_z))
                res_z = fi["z_pos"] - (b0_z + (fi["Z_pos"] @ beta_z))
                var_z = max(float(np.mean(res_z * res_z)), 1e-6)
            except np.linalg.LinAlgError:
                ok_l = False
                break
            err_va = fi["m_iva"] - (b0_m + (fi["Z_iva"] @ beta_m))
            ll_m = (-0.5 * math.log(2.0 * math.pi * var_m) - 0.5 * (err_va * err_va) / var_m) / LN10
            pred_z_va = b0_z + (fi["Z_iva"] @ beta_z)
            p0 = fi["p0_hat"]
            ll_w = np.full(pred_z_va.size, math.log10(p0), dtype=np.float64)
            pos_va = fi["pos_va"]
            if np.any(pos_va):
                zo = fi["z_iva_pos"]
                ll_p = -zo - 0.5 * math.log(2.0 * math.pi * var_z) - 0.5 * ((zo - pred_z_va[pos_va]) ** 2) / var_z
                ll_w[pos_va] = math.log10(1.0 - p0) + (ll_p / LN10)
            m_ll = float(np.mean(ll_m + ll_w))
            if not math.isfinite(m_ll):
                ok_l = False
                break
            fold_lls.append(m_ll)
        if ok_l and len(fold_lls) == len(prepared):
            avg_ll = math.fsum(fold_lls) / len(fold_lls)
            mean_scores[lam] = avg_ll
            if avg_ll > best_ll:
                best_ll = avg_ll
                best_lam = lam
    if not math.isfinite(best_ll):
        best_lam = 10.0 if 10.0 in grid else grid[min(2, len(grid) - 1)]
    return best_lam, {"status": "ok", "selected_lambda": best_lam, "best_inner_ll": (best_ll if math.isfinite(best_ll) else None), "n_inner_folds": len(prepared), "scores_by_lambda": {str(k): v for k, v in mean_scores.items()}}


def evaluate_unsupervised_tail_gate(z_tr, *, kurt_threshold=3.0, max_abs_threshold=4.5, np):
    """Decides purely from training-fold predictors `z_tr` (zero target peeking!) whether smoothing is triggered. Pure function."""
    z = np.asarray(z_tr, dtype=np.float64).ravel()
    z = z[np.isfinite(z)]
    if z.size < 4:
        return {"trigger_smooth": False, "excess_kurtosis": 0.0, "skew": 0.0, "max_abs_z": 0.0}
    mu = float(np.mean(z))
    dz = z - mu
    m2 = float(np.mean(dz * dz))
    if m2 <= 1e-18:
        return {"trigger_smooth": False, "excess_kurtosis": 0.0, "skew": 0.0, "max_abs_z": float(np.max(np.abs(z)))}
    m3 = float(np.mean(dz ** 3))
    m4 = float(np.mean(dz ** 4))
    skew = m3 / (m2 ** 1.5)
    ex_kurt = (m4 / (m2 * m2)) - 3.0
    max_abs = float(np.max(np.abs(z)))
    trigger = bool(ex_kurt > float(kurt_threshold) or max_abs > float(max_abs_threshold))
    return {
        "trigger_smooth": trigger,
        "excess_kurtosis": float(ex_kurt),
        "skew": float(skew),
        "max_abs_z": float(max_abs),
    }


def _evaluate_folds_both_scales(ctx, sp_name, mats_tr_te, *, horizon_months, use_inner_cv_ridge=False, fixed_ridge_lambda=1e-4, inner_fold_cache=None, compute_probes=True, np, sp_stats):
    """Evaluates one CV split (`cs` or `tb`) across BOTH `homo` and zero-`is_TW` `het` scales in a single pass. Pure function."""
    sp_prep = ctx["splits"][sp_name]
    if sp_prep["status"] != "ok" or len(mats_tr_te) != len(sp_prep["folds"]):
        return {"status": "unavailable"}

    scale_cov = ctx.get("scale_cov", {}).get(sp_name)
    if scale_cov is None or len(scale_cov) != len(sp_prep["folds"]):
        return {"status": "scale_cov_unavailable"}

    rows = ctx["rows"]
    m_arr, w_arr = ctx["m_arr"], ctx["w_arr"]
    is_tw_arr = ctx["is_tw_arr"]
    eids = ctx["eids"]
    dp = ctx["dp"]
    n_cos = sp_prep["n_companies"]
    cos_sorted = sorted(sp_prep["base_company_means"])

    j_ho, m_ho, w_ho = np.zeros(n_cos), np.zeros(n_cos), np.zeros(n_cos)
    j_he, m_he, w_he = np.zeros(n_cos), np.zeros(n_cos), np.zeros(n_cos)
    bj_he, bm_he, bw_he = np.zeros(n_cos), np.zeros(n_cos), np.zeros(n_cos)
    m_ae_sums, m_se_sums = np.zeros(n_cos), np.zeros(n_cos)
    w_ae_sums, w_se_ho_sums, w_se_he_sums = np.zeros(n_cos), np.zeros(n_cos), np.zeros(n_cos)
    f_j_ho, f_j_he, f_b_he = [], [], []
    tw_all, pw_ho, pw_he, tw_pos_all, pm_ho, pm_he = [], [], [], [], [], []
    col_l, leak_l, lams = [], [], []

    for f_i, f_prep in enumerate(sp_prep["folds"]):
        X_tr, X_te = mats_tr_te[f_i]
        S_tr, S_te = scale_cov[f_i]
        if X_tr is None or X_te is None or S_tr is None or S_te is None or not (np.all(np.isfinite(X_tr)) and np.all(np.isfinite(X_te))):
            return {"status": "nonfinite_or_missing"}
        tr_i, te_i = f_prep["tr_idxs"], f_prep["te_idxs"]
        if use_inner_cv_ridge and X_tr.shape[1] >= 2:
            if inner_fold_cache is not None and f_i in inner_fold_cache:
                lam, _ = select_inner_cv_ridge_lambda_from_cache(X_tr, inner_fold_cache[f_i], np=np)
            else:
                lam, _ = select_inner_cv_ridge_lambda(X_tr, m_arr[tr_i], w_arr[tr_i], [rows[int(k)] for k in tr_i], sp_name, int(horizon_months), np=np)
        else:
            lam = float(fixed_ridge_lambda)
        lams.append(float(lam))

        hs = fit_and_score_heteroscedastic_scale_diagnostic(
            X_tr, S_tr, m_arr[tr_i], w_arr[tr_i],
            X_te, S_te, m_arr[te_i], w_arr[te_i],
            ridge_lambda=float(lam), fixed_m_df=f_prep["fold_df"], np=np, sp_stats=sp_stats,
        )
        base_het = ctx["empty_het"][sp_name][f_i]

        s_idx = f_prep["sp_te_co_idx"]
        j_ho += np.bincount(s_idx, weights=hs["homo_joint_log10"], minlength=n_cos)
        m_ho += np.bincount(s_idx, weights=hs["homo_m_log10"], minlength=n_cos)
        w_ho += np.bincount(s_idx, weights=hs["homo_w_log10"], minlength=n_cos)
        j_he += np.bincount(s_idx, weights=hs["het_joint_log10"], minlength=n_cos)
        m_he += np.bincount(s_idx, weights=hs["het_m_log10"], minlength=n_cos)
        w_he += np.bincount(s_idx, weights=hs["het_w_log10"], minlength=n_cos)
        bj_he += np.bincount(s_idx, weights=base_het["het_joint_log10"], minlength=n_cos)
        bm_he += np.bincount(s_idx, weights=base_het["het_m_log10"], minlength=n_cos)
        bw_he += np.bincount(s_idx, weights=base_het["het_w_log10"], minlength=n_cos)

        dm = 100.0 * (m_arr[te_i] - hs["pred_m"])
        dw_med = 100.0 * np.abs(w_arr[te_i] - hs["pred_w_med"])
        m_ae_sums += np.bincount(s_idx, weights=np.abs(dm), minlength=n_cos)
        m_se_sums += np.bincount(s_idx, weights=dm * dm, minlength=n_cos)
        w_ae_sums += np.bincount(s_idx, weights=dw_med, minlength=n_cos)
        w_se_ho_sums += np.bincount(s_idx, weights=(100.0 * (w_arr[te_i] - hs["pred_w_mean_homo"])) ** 2, minlength=n_cos)
        w_se_he_sums += np.bincount(s_idx, weights=(100.0 * (w_arr[te_i] - hs["pred_w_mean_het"])) ** 2, minlength=n_cos)

        fc, fw, f_idx_te = f_prep["f_co_counts"], f_prep["f_w_norm"], f_prep["f_te_co_idx"]
        f_j_ho.append(float(np.sum(fw * (np.bincount(f_idx_te, weights=hs["homo_joint_log10"], minlength=len(fc)) / fc))))
        f_j_he.append(float(np.sum(fw * (np.bincount(f_idx_te, weights=hs["het_joint_log10"], minlength=len(fc)) / fc))))
        f_b_he.append(float(np.sum(fw * (np.bincount(f_idx_te, weights=base_het["het_joint_log10"], minlength=len(fc)) / fc))))

        tw_all.append(is_tw_arr[te_i])
        pm_ho.append(hs["pit_m_homo"])
        pm_he.append(hs["pit_m_het"])
        if np.any(hs["pos_te_mask"]):
            pw_ho.append(hs["pit_w_homo"])
            pw_he.append(hs["pit_w_het"])
            tw_pos_all.append(is_tw_arr[te_i][hs["pos_te_mask"]])

        if compute_probes:
            if X_tr.shape[1] >= 2:
                col_l.append(compute_matrix_collinearity_diagnostics(X_tr, is_tw_arr[tr_i], np))
            else:
                col_l.append({"cond_pooled": 1.0, "cond_within_tw": 1.0, "cond_within_us": 1.0})
            if X_tr.shape[1] >= 1:
                leak_l.append(compute_exchange_leakage_probes(X_tr, is_tw_arr[tr_i], X_te, is_tw_arr[te_i], np))

    cnt = sp_prep["sp_co_counts"]
    wn = sp_prep["sp_w_norm"]
    co_j_ho = j_ho / cnt
    co_m_ho = m_ho / cnt
    co_w_ho = w_ho / cnt
    co_j_he = j_he / cnt
    co_m_he = m_he / cnt
    co_w_he = w_he / cnt
    co_bj_he = bj_he / cnt
    co_bm_he = bm_he / cnt
    co_bw_he = bw_he / cnt

    m_mae_ipw = float(np.sum(wn * (m_ae_sums / cnt)))
    m_rmse_ipw = math.sqrt(max(0.0, float(np.sum(wn * (m_se_sums / cnt)))))
    w_mae_ipw = float(np.sum(wn * (w_ae_sums / cnt)))
    w_rmse_ho = math.sqrt(max(0.0, float(np.sum(wn * (w_se_ho_sums / cnt)))))
    w_rmse_he = math.sqrt(max(0.0, float(np.sum(wn * (w_se_he_sums / cnt)))))

    base_ho = sp_prep["base_ipw_score"]
    base_he = float(np.sum(wn * co_bj_he))
    base_m_he = float(np.sum(wn * co_bm_he))
    base_w_he = float(np.sum(wn * co_bw_he))

    tw_cat = np.concatenate(tw_all)
    pw_tw_cat = np.concatenate(tw_pos_all) if tw_pos_all else None
    cal_ho = compute_fast_pit_coverages_50_90_95(
        np.concatenate(pm_ho), tw_cat, np.concatenate(pw_ho) if pw_ho else None, pw_tw_cat, np,
    )
    cal_he = compute_fast_pit_coverages_50_90_95(
        np.concatenate(pm_he), tw_cat, np.concatenate(pw_he) if pw_he else None, pw_tw_cat, np,
    )
    acc_cal_ho = {"m_mae_pp": m_mae_ipw, "m_rmse_pp": m_rmse_ipw, "w_mae_pp": w_mae_ipw, "w_rmse_pp": w_rmse_ho, **cal_ho}
    acc_cal_he = {"m_mae_pp": m_mae_ipw, "m_rmse_pp": m_rmse_ipw, "w_mae_pp": w_mae_ipw, "w_rmse_pp": w_rmse_he, **cal_he}

    is_tw_vec = ctx["co_is_tw_arr"][sp_name]
    tw_w = wn * is_tw_vec
    us_w = wn * (1.0 - is_tw_vec)
    tw_w_sum = float(np.sum(tw_w))
    us_w_sum = float(np.sum(us_w))

    def _sub_gain(cand_co, base_co):
        d = cand_co - base_co
        return {
            "all": float(np.sum(wn * d)),
            "tw": float(np.sum(tw_w * d) / tw_w_sum) if tw_w_sum > 0.0 else None,
            "us": float(np.sum(us_w * d) / us_w_sum) if us_w_sum > 0.0 else None,
        }

    return {
        "status": "ok",
        "median_lambda": float(np.median(np.array(lams, dtype=np.float64))),
        "homo_gain_ipw": float(np.sum(wn * co_j_ho) - base_ho),
        "homo_m_gain_ipw": float(np.sum(wn * co_m_ho) - sp_prep["base_m_ipw"]),
        "homo_w_gain_ipw": float(np.sum(wn * co_w_ho) - sp_prep["base_w_ipw"]),
        "het_vs_empty_homo_gain_ipw": float(np.sum(wn * co_j_he) - base_ho),
        "het_feature_gain_ipw": float(np.sum(wn * co_j_he) - base_he),
        "het_feature_m_gain_ipw": float(np.sum(wn * co_m_he) - base_m_he),
        "het_feature_w_gain_ipw": float(np.sum(wn * co_w_he) - base_w_he),
        "subgroup_homo": _sub_gain(co_j_ho, sp_prep["base_co_means_arr"]),
        "subgroup_het_vs_empty_homo": _sub_gain(co_j_he, sp_prep["base_co_means_arr"]),
        "subgroup_het_feature": _sub_gain(co_j_he, co_bj_he),
        "acc_cal_homo": acc_cal_ho,
        "acc_cal_het": acc_cal_he,
        "max_cond_pooled": max((d["cond_pooled"] for d in col_l if d.get("cond_pooled") is not None), default=None),
        "max_cond_within_tw": max((d["cond_within_tw"] for d in col_l if d.get("cond_within_tw") is not None), default=None),
        "max_cond_within_us": max((d["cond_within_us"] for d in col_l if d.get("cond_within_us") is not None), default=None),
        "mean_r2_is_tw_linear": (math.fsum(d["r2_is_tw_linear"] for d in leak_l if d.get("r2_is_tw_linear") is not None) / len(leak_l)) if leak_l else 0.0,
        "mean_r2_is_tw_quadratic": (math.fsum(d["r2_is_tw_quadratic"] for d in leak_l if d.get("r2_is_tw_quadratic") is not None) / len(leak_l)) if leak_l else 0.0,
        "paired_homo": {"company_means": {cid: float(co_j_ho[i]) for i, cid in enumerate(cos_sorted)}, "fold_ipw_scores": f_j_ho},
        "paired_het": {"company_means": {cid: float(co_j_he[i]) for i, cid in enumerate(cos_sorted)}, "fold_ipw_scores": f_j_he},
    }


def _attach_scale_cov_and_empty_het(ctx, *, np, sp_stats):
    """Attaches cached Hazard #5 zero-`is_TW` scale covariates & empty-X `het` baselines to a CV context. Pure function."""
    rows = ctx["rows"]
    parsed = ctx["parsed_cols"]
    m_arr, w_arr = ctx["m_arr"], ctx["w_arr"]
    eids = ctx["eids"]
    ctx["co_is_tw"] = {r["entity_id"]: (r.get("jurisdiction_exchange") == "TW") for r in rows}
    ctx["co_is_tw_arr"] = {}
    ctx["scale_cov"] = {}
    ctx["empty_het"] = {}
    ctx["empty_het_summary"] = {}

    for RC in ("lag1_w_gap", "real_2025_usd_mcap_fx"):
        if RC not in parsed:
            raise RuntimeError(f"Missing scale covariate {RC!r} in context")

    lw_all = parsed["lag1_w_gap"]
    mc_all = parsed["real_2025_usd_mcap_fx"]

    for sp_name in ("cs", "tb"):
        sp_prep = ctx["splits"][sp_name]
        if sp_prep["status"] != "ok":
            continue
        sc_l, emp_l = [], []
        n_cos = sp_prep["n_companies"]
        cos_sorted = sorted(sp_prep["base_company_means"])
        ctx["co_is_tw_arr"][sp_name] = np.array([1.0 if ctx["co_is_tw"][c] else 0.0 for c in cos_sorted], dtype=np.float64)
        j_emp = np.zeros(n_cos, dtype=np.float64)
        e_te_all, m_te_l, w_te_l, tw_l, pos_l, pm_l, pw_l, pm_p_l, pwm_l, wmean_l = [], [], [], [], [], [], [], [], [], []
        ok_s = True
        for f_prep in sp_prep["folds"]:
            tr_i, te_i = f_prep["tr_idxs"], f_prep["te_idxs"]
            tr_rows = [rows[int(k)] for k in tr_i]
            te_rows = [rows[int(k)] for k in te_i]
            lw_tr_a, lw_te_a = lw_all[tr_i], lw_all[te_i]
            lw_ftr, lw_fte = np.isfinite(lw_tr_a), np.isfinite(lw_te_a)
            mc_tr_a, mc_te_a = mc_all[tr_i], mc_all[te_i]
            mc_ftr = np.isfinite(mc_tr_a) & (mc_tr_a > 0.0)
            mc_fte = np.isfinite(mc_te_a) & (mc_te_a > 0.0)
            if int(np.sum(lw_ftr)) < 10 or int(np.sum(mc_ftr)) < 10:
                ok_s = False
                break
            lw_vte = lw_te_a[lw_fte] if int(np.sum(lw_fte)) >= 1 else np.array([float(lw_tr_a[lw_ftr][0])], dtype=np.float64)
            lw_rte = [te_rows[j] for j in np.flatnonzero(lw_fte)] if int(np.sum(lw_fte)) >= 1 else [tr_rows[int(np.flatnonzero(lw_ftr)[0])]]
            lw_res = apply_extended_hazard3_transform(
                "robust_softsign", lw_tr_a[lw_ftr], lw_vte, [tr_rows[j] for j in np.flatnonzero(lw_ftr)], lw_rte, np, sp_stats,
            )
            if lw_res.get("status") != "ok":
                ok_s = False
                break
            s_lw_tr = np.zeros(len(tr_i), dtype=np.float64)
            s_lw_te = np.zeros(len(te_i), dtype=np.float64)
            s_lw_tr[lw_ftr] = lw_res["X_tr"][:, 0]
            if int(np.sum(lw_fte)) >= 1:
                s_lw_te[lw_fte] = lw_res["X_te"][:, 0]

            lm_tr = np.log10(mc_tr_a[mc_ftr])
            mu_mc = float(np.mean(lm_tr))
            sd_mc = max(1e-12, float(np.std(lm_tr)))
            s_mc_tr = np.zeros(len(tr_i), dtype=np.float64)
            s_mc_te = np.zeros(len(te_i), dtype=np.float64)
            s_mc_tr[mc_ftr] = (lm_tr - mu_mc) / sd_mc
            if int(np.sum(mc_fte)) >= 1:
                s_mc_te[mc_fte] = (np.log10(mc_te_a[mc_fte]) - mu_mc) / sd_mc

            S_tr = np.column_stack([s_lw_tr, (~lw_ftr).astype(np.float64), s_mc_tr, (~mc_ftr).astype(np.float64)])
            S_te = np.column_stack([s_lw_te, (~lw_fte).astype(np.float64), s_mc_te, (~mc_fte).astype(np.float64)])
            sc_l.append((S_tr, S_te))

            hs0 = fit_and_score_heteroscedastic_scale_diagnostic(
                np.zeros((len(tr_i), 0), dtype=np.float64), S_tr, m_arr[tr_i], w_arr[tr_i],
                np.zeros((len(te_i), 0), dtype=np.float64), S_te, m_arr[te_i], w_arr[te_i],
                ridge_lambda=1e-4, fixed_m_df=f_prep["fold_df"], np=np, sp_stats=sp_stats,
            )
            emp_l.append(hs0)
            j_emp += np.bincount(f_prep["sp_te_co_idx"], weights=hs0["het_joint_log10"], minlength=n_cos)
            e_te_all.extend(eids[int(k)] for k in te_i)
            m_te_l.append(m_arr[te_i])
            w_te_l.append(w_arr[te_i])
            tw_l.append(ctx["is_tw_arr"][te_i])
            pos_l.append(hs0["pos_te_mask"])
            pm_l.append(hs0["pit_m_het"])
            pw_f = np.full(len(te_i), math.nan, dtype=np.float64)
            if np.any(hs0["pos_te_mask"]):
                pw_f[hs0["pos_te_mask"]] = hs0["pit_w_het"]
            pw_l.append(pw_f)
            pm_p_l.append(hs0["pred_m"])
            pwm_l.append(hs0["pred_w_med"])
            wmean_l.append(hs0["pred_w_mean_het"])
        if ok_s:
            ctx["scale_cov"][sp_name] = sc_l
            ctx["empty_het"][sp_name] = emp_l
            cal0 = compute_ipw_accuracy_and_calibration(
                eids_te=e_te_all, m_te=np.concatenate(m_te_l), w_te=np.concatenate(w_te_l),
                pred_m=np.concatenate(pm_p_l), pred_w_med=np.concatenate(pwm_l), pred_w_mean=np.concatenate(wmean_l),
                pit_m=np.concatenate(pm_l), pit_w=np.concatenate(pw_l), is_tw_te=np.concatenate(tw_l),
                pos_te_mask=np.concatenate(pos_l), dp=ctx["dp"], np=np,
            )
            ctx["empty_het_summary"][sp_name] = {k: v for k, v in cal0.items() if not k.endswith("_company_means")}


def _pool_multiview_company_means(co_dicts_by_view):
    """Computes unweighted across-view mean per company across all common companies in those views. Pure function."""
    valid_views = [d for d in co_dicts_by_view if d]
    if not valid_views:
        return {}
    all_cos = sorted(set().union(*valid_views))
    out = {}
    for c in all_cos:
        vals = [d[c] for d in valid_views if c in d]
        if vals:
            out[c] = math.fsum(vals) / len(vals)
    return out


def _evaluate_suite9a_view_worker(task):
    """Suite 9A worker: evaluates all 25 confirmatory + exploratory macro columns across homo + het, MAE/RMSE, PIT calibration, confidence, & nested no-peeking CV on one view. Pure given payload."""
    np, sp_stats, _, _ = _require_scientific_stack()
    t0 = time.perf_counter()
    vkey = task["vkey"]
    tier = "tier1" if vkey == "tier1" else "tier2"
    horizon_months = 0 if vkey == "tier1" else int(vkey[1:])
    rows_view = task["vrows"]
    em = task["entity_master_rows"]
    fov = task["feasible_pool_overrides"]
    ms_eco = task["macro_series"]
    ms_glob = task["global_series"]
    cut_m = task["cutoff_month"]
    cut_int = _month_to_int(cut_m)

    all_specs = (
        tuple((c, fam, "within_economy", "confirmatory_m_primary") for c, fam in CONFIRMATORY_WITHIN_ECO_MACRO_COLS)
        + tuple((c, fam, "global", "confirmatory_m_primary") for c, fam in CONFIRMATORY_GLOBAL_MACRO_COLS)
        + tuple((c, fam, "within_economy", "exploratory_n_lt_30") for c, fam in EXPLORATORY_WITHIN_ECO_MACRO_COLS)
    )

    cols_out = {}
    ctx_cache = {}
    inner_nested_cache = {}
    df_cache = {}

    def _cached_t_df(arr):
        k = (int(arr.size), round(float(np.sum(arr)), 10), round(float(np.sum(arr * arr)), 10), float(arr[0]), float(arr[-1]))
        if k not in df_cache:
            df_cache[k] = float(_estimate_fold_student_t_df(arr))
        return df_cache[k]

    for col, fam_id, z_scope, d1_part in all_specs:
        c_rows = [r for r in rows_view if _parse_float_opt(r.get(col)) is not None]
        row_sig = tuple((r["entity_id"], _row_month_str(r), str(r.get("sell_month") or "")) for r in c_rows)
        if row_sig not in ctx_cache:
            ctx_c = _precompute_view_cv_context(
                c_rows, em, fov, {}, tier=tier, horizon_months=horizon_months,
                macro_cols=(), raw_cols=("lag1_w_gap", "real_2025_usd_mcap_fx"), np=np,
            )
            if ctx_c["status"] == "ok":
                _attach_scale_cov_and_empty_het(ctx_c, np=np, sp_stats=sp_stats)
            ctx_cache[row_sig] = ctx_c
        ctx = ctx_cache[row_sig]
        if ctx["status"] != "ok":
            cols_out[col] = {"status": ctx["status"], "family": fam_id, "z_scope": z_scope, "d1_partition": d1_part, "n_rows": len(c_rows)}
            continue
        rows = ctx["rows"]
        parsed_v = np.array([float(_parse_float_opt(r.get(col)) if _parse_float_opt(r.get(col)) is not None else math.nan) for r in rows], dtype=np.float64)
        ctx["parsed_cols"][col] = parsed_v

        base_mats = {}
        fold_exclusions = {}
        for sp_name in ("cs", "tb"):
            sp_prep = ctx["splits"][sp_name]
            if sp_prep["status"] != "ok":
                continue
            f_m, f_ex = [], []
            ok_sp = True
            for f_prep in sp_prep["folds"]:
                tr_i, te_i = f_prep["tr_idxs"], f_prep["te_idxs"]
                if sp_name == "cs":
                    ex_min, ex_max, ex_set = None, None, None
                elif tier == "tier1":
                    ex_min, ex_max = None, None
                    ex_set = {int(_month_to_int(_row_month_str(rows[int(i)]))) for i in te_i}
                else:
                    ex_min = int(np.min([_month_to_int(_row_month_str(rows[int(i)])) for i in te_i]))
                    ex_max = int(np.max([_month_to_int(str(rows[int(i)].get("sell_month") or "")) for i in te_i]))
                    ex_set = None
                f_ex.append((ex_min, ex_max, ex_set))

                if z_scope == "within_economy":
                    wp = (
                        _prepare_fixed_and_causal_window_stats(ms_eco, (col,), cutoff_month=cut_m, exclude_min_int=ex_min, exclude_max_int=ex_max)
                        if ex_set is None
                        else _prepare_fixed_and_causal_window_stats(ms_eco, (col,), cutoff_month=cut_m, exclude_month_ints=ex_set)
                    )
                    X_tr, X_te = _build_macro_matrix_from_window_cache(ctx, (col,), wp, LOCKED_WINDOW, tr_i, te_i, np, sp_stats)
                    if X_tr is None:
                        ok_sp = False
                        break
                    f_m.append((X_tr[:, 0], X_te[:, 0]))
                else:
                    tr_z, te_z = _compute_global_w5_z_pair(
                        ms_glob[col], parsed_v[tr_i], parsed_v[te_i],
                        cutoff_int=cut_int, exclude_min_int=ex_min, exclude_max_int=ex_max, exclude_set=ex_set, np=np,
                    )
                    if tr_z is None:
                        ok_sp = False
                        break
                    f_m.append((tr_z, te_z))
            if ok_sp:
                base_mats[sp_name] = f_m
                fold_exclusions[sp_name] = f_ex

        # Unsupervised tail gate on full-view z_w5 (computed strictly per outer training fold, averaged / majority vote reported cleanly)
        tail_stats_by_fold = []
        if "tb" in base_mats:
            for z_tr, _z_te in base_mats["tb"]:
                tail_stats_by_fold.append(evaluate_unsupervised_tail_gate(z_tr, kurt_threshold=3.0, max_abs_threshold=4.5, np=np))
        elif "cs" in base_mats:
            for z_tr, _z_te in base_mats["cs"]:
                tail_stats_by_fold.append(evaluate_unsupervised_tail_gate(z_tr, kurt_threshold=3.0, max_abs_threshold=4.5, np=np))

        transforms_res = {}
        recs_ho = {"cs": [], "tb": []}
        recs_he = {"cs": [], "tb": []}
        for t_name in SUITE9_MACRO_SMOOTHERS:
            sp_evals = {}
            max_z_te = 0.0
            max_lev_te = 0.0
            ok_t_any = False
            for sp_name, fm in base_mats.items():
                sp_prep = ctx["splits"][sp_name]
                t_fm = []
                ok_t = True
                for f_i, (z_tr, z_te) in enumerate(fm):
                    f_prep = sp_prep["folds"][f_i]
                    tr_rows = [rows[int(i)] for i in f_prep["tr_idxs"]]
                    te_rows = [rows[int(i)] for i in f_prep["te_idxs"]]
                    if t_name == "unsmoothed_w5_z":
                        X_tr, X_te = z_tr.reshape(-1, 1), z_te.reshape(-1, 1)
                        max_z_te = max(max_z_te, float(np.max(np.abs(z_te))))
                        ss = float(np.sum(z_te * z_te))
                        if ss > 1e-12:
                            max_lev_te = max(max_lev_te, float(np.max(z_te * z_te) / ss))
                    else:
                        tres = apply_extended_hazard3_transform(t_name, z_tr, z_te, tr_rows, te_rows, np, sp_stats)
                        if tres.get("status") != "ok":
                            ok_t = False
                            break
                        X_tr, X_te = tres["X_tr"], tres["X_te"]
                        max_z_te = max(max_z_te, float(np.max(np.abs(X_te))))
                        max_lev_te = max(max_lev_te, float(tres.get("max_leverage_share_te") or 0.0))
                    t_fm.append((X_tr, X_te))
                if ok_t:
                    ev_s = _evaluate_folds_both_scales(
                        ctx, sp_name, t_fm, horizon_months=horizon_months, use_inner_cv_ridge=False,
                        fixed_ridge_lambda=1e-4, compute_probes=True, np=np, sp_stats=sp_stats,
                    )
                    if ev_s.get("status") == "ok":
                        sp_evals[sp_name] = ev_s
                        ok_t_any = True
                        cost_v = 1 if t_name == "unsmoothed_w5_z" else (H3_COST_RANK[t_name] + 1)
                        recs_ho[sp_name].append({"model_id": t_name, "cost_rank": cost_v, "n_families": 1, "company_means": ev_s["paired_homo"]["company_means"], "fold_ipw_scores": ev_s["paired_homo"]["fold_ipw_scores"]})
                        recs_he[sp_name].append({"model_id": t_name, "cost_rank": cost_v, "n_families": 1, "company_means": ev_s["paired_het"]["company_means"], "fold_ipw_scores": ev_s["paired_het"]["fold_ipw_scores"]})

            if not ok_t_any:
                transforms_res[t_name] = {"status": "failed"}
                continue

            cs_s = sp_evals.get("cs", {})
            tb_s = sp_evals.get("tb", {})
            cs_ok = cs_s.get("status") == "ok"
            tb_ok = tb_s.get("status") == "ok"
            dec_ho = min(cs_s["homo_gain_ipw"], tb_s["homo_gain_ipw"]) if (cs_ok and tb_ok) else (cs_s["homo_gain_ipw"] if cs_ok else None)
            dec_he = min(cs_s["het_feature_gain_ipw"], tb_s["het_feature_gain_ipw"]) if (cs_ok and tb_ok) else (cs_s["het_feature_gain_ipw"] if cs_ok else None)
            # Store compact metrics + paired records (company_means popped cleanly later or stored only for parent 3v aggregation)
            transforms_res[t_name] = {
                "status": "ok",
                "cs_ok": cs_ok,
                "tb_ok": tb_ok,
                "dec_homo": dec_ho,
                "dec_het_feature": dec_he,
                "cs_homo": cs_s.get("homo_gain_ipw"),
                "tb_homo": tb_s.get("homo_gain_ipw"),
                "cs_het_feature": cs_s.get("het_feature_gain_ipw"),
                "tb_het_feature": tb_s.get("het_feature_gain_ipw"),
                "tb_het_vs_empty_homo": tb_s.get("het_vs_empty_homo_gain_ipw"),
                "acc_cal_tb_het": tb_s.get("acc_cal_het"),
                "acc_cal_tb_homo": tb_s.get("acc_cal_homo"),
                "acc_cal_cs_het": cs_s.get("acc_cal_het"),
                "max_abs_x_te": max_z_te,
                "max_leverage_share": max_lev_te,
                "mean_r2_is_tw_linear_cs": cs_s.get("mean_r2_is_tw_linear"),
                "mean_r2_is_tw_quadratic_cs": cs_s.get("mean_r2_is_tw_quadratic"),
                "_paired_tb_he": tb_s.get("paired_het"),
                "_paired_tb_ho": tb_s.get("paired_homo"),
                "_paired_cs_he": cs_s.get("paired_het"),
            }

        # Pair every smoother vs unsmoothed_w5_z cleanly on TB het, TB homo, CS het, plus G1-19 ladders
        un_doc = transforms_res.get("unsmoothed_w5_z", {})
        for t_name in SUITE9_MACRO_SMOOTHERS:
            t_doc = transforms_res.get(t_name, {})
            if t_doc.get("status") != "ok" or t_name == "unsmoothed_w5_z" or un_doc.get("status") != "ok":
                continue
            cmp_doc = {}
            for key_n in ("tb_he", "tb_ho", "cs_he"):
                p_c = t_doc.get(f"_paired_{key_n}")
                p_u = un_doc.get(f"_paired_{key_n}")
                if p_c and p_u:
                    cmp_doc[key_n] = compute_paired_comparison_with_confidence(
                        p_c["company_means"], p_u["company_means"], p_c["fold_ipw_scores"], p_u["fold_ipw_scores"], ctx["dp"],
                    )
            if t_doc.get("acc_cal_tb_het") and un_doc.get("acc_cal_tb_het"):
                ah_t, ah_u = t_doc["acc_cal_tb_het"], un_doc["acc_cal_tb_het"]
                cmp_doc["delta_tb_het_m_mae_pp"] = ah_t["m_mae_pp"] - ah_u["m_mae_pp"]
                cmp_doc["delta_tb_het_w_mae_pp"] = ah_t["w_mae_pp"] - ah_u["w_mae_pp"]
                cmp_doc["delta_tb_het_cal_err_95"] = (
                    (ah_t["cal_err_95"] - ah_u["cal_err_95"]) if (ah_t.get("cal_err_95") is not None and ah_u.get("cal_err_95") is not None) else None
                )
                cmp_doc["delta_tb_het_cal_err_95_tw_us"] = (
                    (ah_t["cal_err_95_tw_us"] - ah_u["cal_err_95_tw_us"]) if (ah_t.get("cal_err_95_tw_us") is not None and ah_u.get("cal_err_95_tw_us") is not None) else None
                )
            t_doc["vs_unsmoothed"] = cmp_doc

        lad_ho, lad_he = {}, {}
        for sp_n in ("cs", "tb"):
            if len(recs_ho[sp_n]) >= 2:
                lad_ho[sp_n] = select_winner_cheapest_within_50pct_bound(recs_ho[sp_n], ctx["dp"], use_time_block_se_floor=True)
            if len(recs_he[sp_n]) >= 2:
                lad_he[sp_n] = select_winner_cheapest_within_50pct_bound(recs_he[sp_n], ctx["dp"], use_time_block_se_floor=True)

        # Evaluate 2 no-peeking outer-CV selective rules per outer TB fold:
        #   (A) Unsupervised tail gate (kurt > 3.0 or max|z| > 4.5 on z_tr, ZERO target peeking)
        #   (B) Strict nested inner-CV G1-19 selector (inside outer tr fold, 3-fold inner purged TB chooses between unsmoothed & robust_softsign; applies winner to outer te fold)
        nested_rules = {}
        if "tb" in base_mats and len(base_mats["tb"]) >= 2 and ctx["splits"]["tb"]["status"] == "ok":
            sp_tb = ctx["splits"]["tb"]
            cos_sorted = sorted(sp_tb["base_company_means"])
            n_cos = sp_tb["n_companies"]
            rule_mats = {"unsup_tail_gate": [], "nested_inner_g119": []}
            rule_choices = {"unsup_tail_gate": [], "nested_inner_g119": []}
            for f_i, f_prep in enumerate(sp_tb["folds"]):
                z_tr, z_te = base_mats["tb"][f_i]
                tr_i = f_prep["tr_idxs"]
                te_i = f_prep["te_idxs"]
                tr_rows = [rows[int(k)] for k in tr_i]
                te_rows = [rows[int(k)] for k in te_i]
                soft_res = apply_extended_hazard3_transform("robust_softsign", z_tr, z_te, tr_rows, te_rows, np, sp_stats)
                soft_ok = soft_res.get("status") == "ok"

                # A: Unsupervised tail gate (zero Y access!)
                tg = tail_stats_by_fold[f_i]
                if tg["trigger_smooth"] and soft_ok:
                    rule_mats["unsup_tail_gate"].append((soft_res["X_tr"], soft_res["X_te"]))
                    rule_choices["unsup_tail_gate"].append("robust_softsign")
                else:
                    rule_mats["unsup_tail_gate"].append((z_tr.reshape(-1, 1), z_te.reshape(-1, 1)))
                    rule_choices["unsup_tail_gate"].append("unsmoothed_w5_z")

                # B: Nested inner-CV G1-19 on tr_rows -> outer te_rows
                pick_soft_nested = False
                if soft_ok and len(tr_rows) >= 30:
                    n_key = (row_sig, f_i)
                    if n_key not in inner_nested_cache:
                        in_folds = build_purged_time_block_folds(tr_rows, tier=tier, horizon_months=horizon_months, n_blocks=3)
                        in_dp = compute_realized_stratum_ipw_weights(
                            sorted({r["entity_id"] for r in tr_rows}), em, side="train_company", feasible_pool_overrides=fov,
                        )["draw_prob_by_company"]
                        in_splits = []
                        for inf in in_folds:
                            itr = np.flatnonzero(inf["train_mask"])
                            iva = np.flatnonzero(inf["test_mask"])
                            if len(itr) < 10 or len(iva) < 2 or int(np.sum(ctx["w_arr"][tr_i[itr]] > 0.0)) < 2:
                                continue
                            df_in = _cached_t_df(ctx["m_arr"][tr_i[itr]])
                            in_splits.append((itr, iva, df_in, [tr_rows[int(k)]["entity_id"] for k in iva], [tr_rows[int(k)] for k in itr], [tr_rows[int(k)] for k in iva]))
                        inner_nested_cache[n_key] = (in_dp, in_splits)
                    in_dp, in_splits = inner_nested_cache[n_key]
                    in_un_co, in_so_co = {}, {}
                    in_un_f, in_so_f = [], []
                    in_m_ae_un, in_m_ae_so = [], []
                    for itr, iva, df_in, va_cos, r_itr, r_iva in in_splits:
                        z_itr, z_iva = z_tr[itr], z_tr[iva]
                        s_in = apply_extended_hazard3_transform("robust_softsign", z_itr, z_iva, r_itr, r_iva, np, sp_stats)
                        if s_in.get("status") != "ok":
                            continue
                        Sc_tr = ctx["scale_cov"]["tb"][f_i][0]
                        S_itr, S_iva = Sc_tr[itr], Sc_tr[iva]
                        hs_un = fit_and_score_heteroscedastic_scale_diagnostic(
                            z_itr.reshape(-1, 1), S_itr, ctx["m_arr"][tr_i[itr]], ctx["w_arr"][tr_i[itr]],
                            z_iva.reshape(-1, 1), S_iva, ctx["m_arr"][tr_i[iva]], ctx["w_arr"][tr_i[iva]],
                            ridge_lambda=1e-4, fixed_m_df=df_in, np=np, sp_stats=sp_stats,
                        )
                        hs_so = fit_and_score_heteroscedastic_scale_diagnostic(
                            s_in["X_tr"], S_itr, ctx["m_arr"][tr_i[itr]], ctx["w_arr"][tr_i[itr]],
                            s_in["X_te"], S_iva, ctx["m_arr"][tr_i[iva]], ctx["w_arr"][tr_i[iva]],
                            ridge_lambda=1e-4, fixed_m_df=df_in, np=np, sp_stats=sp_stats,
                        )
                        c_un_tmp, c_so_tmp = {}, {}
                        for j_idx, eid in enumerate(va_cos):
                            u_v, s_v = float(hs_un["het_joint_log10"][j_idx]), float(hs_so["het_joint_log10"][j_idx])
                            in_un_co.setdefault(eid, []).append(u_v)
                            in_so_co.setdefault(eid, []).append(s_v)
                            c_un_tmp.setdefault(eid, []).append(u_v)
                            c_so_tmp.setdefault(eid, []).append(s_v)
                        in_un_f.append(compute_ipw_company_mean_score(c_un_tmp, in_dp)["ipw_company_mean_score"])
                        in_so_f.append(compute_ipw_company_mean_score(c_so_tmp, in_dp)["ipw_company_mean_score"])
                        in_m_ae_un.append(float(np.mean(np.abs(ctx["m_arr"][tr_i[iva]] - hs_un["pred_m"]))))
                        in_m_ae_so.append(float(np.mean(np.abs(ctx["m_arr"][tr_i[iva]] - hs_so["pred_m"]))))
                    if len(in_un_f) >= 2 and set(in_un_co) == set(in_so_co) and len(in_un_co) >= 2:
                        lad_in = select_winner_cheapest_within_50pct_bound(
                            [
                                {"model_id": "unsmoothed_w5_z", "cost_rank": 1, "n_families": 1, "company_means": {c: math.fsum(v) / len(v) for c, v in in_un_co.items()}, "fold_ipw_scores": in_un_f},
                                {"model_id": "robust_softsign", "cost_rank": 2, "n_families": 1, "company_means": {c: math.fsum(v) / len(v) for c, v in in_so_co.items()}, "fold_ipw_scores": in_so_f},
                            ],
                            in_dp,
                            use_time_block_se_floor=True,
                        )
                        mae_un = math.fsum(in_m_ae_un) / len(in_m_ae_un)
                        mae_so = math.fsum(in_m_ae_so) / len(in_m_ae_so)
                        if lad_in["winner_model_id"] == "robust_softsign" and mae_so <= mae_un + 0.0002:
                            pick_soft_nested = True
                if pick_soft_nested:
                    rule_mats["nested_inner_g119"].append((soft_res["X_tr"], soft_res["X_te"]))
                    rule_choices["nested_inner_g119"].append("robust_softsign")
                else:
                    rule_mats["nested_inner_g119"].append((z_tr.reshape(-1, 1), z_te.reshape(-1, 1)))
                    rule_choices["nested_inner_g119"].append("unsmoothed_w5_z")

            for r_id, r_mats in rule_mats.items():
                ev_r = _evaluate_folds_both_scales(
                    ctx, "tb", r_mats, horizon_months=horizon_months, use_inner_cv_ridge=False,
                    fixed_ridge_lambda=1e-4, compute_probes=False, np=np, sp_stats=sp_stats,
                )
                if ev_r.get("status") == "ok":
                    n_sm = sum(1 for ch in rule_choices[r_id] if ch == "robust_softsign")
                    nested_rules[r_id] = {
                        "tb_het_feature": ev_r["het_feature_gain_ipw"],
                        "tb_homo": ev_r["homo_gain_ipw"],
                        "acc_cal_tb_het": ev_r["acc_cal_het"],
                        "n_folds_smoothed": n_sm,
                        "n_folds_total": len(rule_choices[r_id]),
                        "fold_choices": rule_choices[r_id],
                        "_paired_tb_he": ev_r["paired_het"],
                    }

        cols_out[col] = {
            "status": "ok",
            "family": fam_id,
            "z_scope": z_scope,
            "d1_partition": d1_part,
            "n_rows": ctx["n_rows"],
            "n_companies": ctx["n_companies"],
            "draw_prob_by_company": ctx["dp"],
            "train_tail_mean_excess_kurtosis": (math.fsum(t["excess_kurtosis"] for t in tail_stats_by_fold) / len(tail_stats_by_fold)) if tail_stats_by_fold else None,
            "train_tail_max_abs_z": max((t["max_abs_z"] for t in tail_stats_by_fold), default=None),
            "unsup_tail_folds_triggered": sum(1 for t in tail_stats_by_fold if t["trigger_smooth"]),
            "transforms": transforms_res,
            "g1_19_ladders_homo": lad_ho,
            "g1_19_ladders_het": lad_he,
            "no_peeking_tb_rules": nested_rules,
        }
    return vkey, cols_out, float(time.perf_counter() - t0)


def _run_suite9a_per_macro_extrapolation(h1_rows, h12_rows, em, fov, macro_series, global_series, np, sp_stats):
    """Suite 9A-1b: Evaluates causal regime extrapolation (`2004-2007 <-> 2010-2018`, `h1` & `h12`, `het` + `homo`) per macro column for all 19 confirmatory columns. Pure function."""
    all_19 = (
        tuple((c, fam, "within_economy") for c, fam in CONFIRMATORY_WITHIN_ECO_MACRO_COLS)
        + tuple((c, fam, "global") for c, fam in CONFIRMATORY_GLOBAL_MACRO_COLS)
    )
    transfers = (
        ("fwd_2004_2007_to_2010_2018", "2004-01", "2007-12", "2010-01", "2018-12"),
        ("rev_2010_2018_to_2004_2007", "2010-01", "2018-12", "2004-01", "2007-12"),
    )
    out = {}
    for col, fam_id, z_scope in all_19:
        col_res = {}
        for vk, rows_v in (("h1", h1_rows), ("h12", h12_rows)):
            v_doc = {}
            for t_id, tr_s, tr_e, te_s, te_e in transfers:
                tr_sub = [
                    r for r in rows_v
                    if tr_s <= str(r.get("buy_month") or "") <= tr_e
                    and tr_s <= str(r.get("sell_month") or "") <= tr_e
                    and _parse_float_opt(r.get(col)) is not None
                ]
                te_sub = [
                    r for r in rows_v
                    if te_s <= str(r.get("buy_month") or "") <= te_e
                    and te_s <= str(r.get("sell_month") or "") <= te_e
                    and _parse_float_opt(r.get(col)) is not None
                ]
                if len(tr_sub) < 20 or len(te_sub) < 20 or len({r["entity_id"] for r in te_sub}) < 5:
                    v_doc[t_id] = {"status": "insufficient_rows", "n_tr": len(tr_sub), "n_te": len(te_sub)}
                    continue

                tr_lo_i, tr_hi_i = _month_to_int(tr_s), _month_to_int(tr_e)
                stats_e = {}
                if z_scope == "within_economy":
                    for eco, cmap in macro_series.items():
                        vals = [v for m_i, v in cmap.get(col, ()) if tr_lo_i <= m_i <= tr_hi_i and math.isfinite(v)]
                        st = _two_pass_mean_sd(vals)
                        if st is not None:
                            stats_e[eco] = st
                else:
                    vals = [v for m_i, v in global_series.get(col, ()) if tr_lo_i <= m_i <= tr_hi_i and math.isfinite(v)]
                    st = _two_pass_mean_sd(vals)
                    if st is not None:
                        stats_e["__GLOBAL__"] = st

                def _z_arr(sub_r):
                    arr = np.empty(len(sub_r), dtype=np.float64)
                    for i, rr in enumerate(sub_r):
                        key_e = str(rr.get("home_economy_iso2") or rr.get("jurisdiction_exchange") or "") if z_scope == "within_economy" else "__GLOBAL__"
                        st_e = stats_e.get(key_e)
                        v = _parse_float_opt(rr.get(col))
                        if st_e is None or v is None:
                            return None
                        arr[i] = (v - st_e[0]) / st_e[1]
                    return arr

                z_tr = _z_arr(tr_sub)
                z_te = _z_arr(te_sub)
                if z_tr is None or z_te is None:
                    v_doc[t_id] = {"status": "missing_train_stats"}
                    continue

                lw_tr = np.array([float(_parse_float_opt(r.get("lag1_w_gap")) or math.nan) for r in tr_sub], dtype=np.float64)
                lw_te = np.array([float(_parse_float_opt(r.get("lag1_w_gap")) or math.nan) for r in te_sub], dtype=np.float64)
                mc_tr = np.array([float(_parse_float_opt(r.get("real_2025_usd_mcap_fx")) or math.nan) for r in tr_sub], dtype=np.float64)
                mc_te = np.array([float(_parse_float_opt(r.get("real_2025_usd_mcap_fx")) or math.nan) for r in te_sub], dtype=np.float64)
                lw_ftr, lw_fte = np.isfinite(lw_tr), np.isfinite(lw_te)
                mc_ftr = np.isfinite(mc_tr) & (mc_tr > 0.0)
                mc_fte = np.isfinite(mc_te) & (mc_te > 0.0)
                if int(np.sum(lw_ftr)) < 10 or int(np.sum(mc_ftr)) < 10:
                    v_doc[t_id] = {"status": "insufficient_scale_cov"}
                    continue
                lw_vte = lw_te[lw_fte] if int(np.sum(lw_fte)) >= 1 else np.array([float(lw_tr[lw_ftr][0])], dtype=np.float64)
                lw_rte = [te_sub[j] for j in np.flatnonzero(lw_fte)] if int(np.sum(lw_fte)) >= 1 else [tr_sub[int(np.flatnonzero(lw_ftr)[0])]]
                lw_r = apply_extended_hazard3_transform("robust_softsign", lw_tr[lw_ftr], lw_vte, [tr_sub[j] for j in np.flatnonzero(lw_ftr)], lw_rte, np, sp_stats)
                s_lw_tr = np.zeros(len(tr_sub))
                s_lw_te = np.zeros(len(te_sub))
                s_lw_tr[lw_ftr] = lw_r["X_tr"][:, 0]
                if int(np.sum(lw_fte)) >= 1:
                    s_lw_te[lw_fte] = lw_r["X_te"][:, 0]
                lm = np.log10(mc_tr[mc_ftr])
                mu_mc, sd_mc = float(np.mean(lm)), max(1e-12, float(np.std(lm)))
                s_mc_tr = np.zeros(len(tr_sub))
                s_mc_te = np.zeros(len(te_sub))
                s_mc_tr[mc_ftr] = (lm - mu_mc) / sd_mc
                if int(np.sum(mc_fte)) >= 1:
                    s_mc_te[mc_fte] = (np.log10(mc_te[mc_fte]) - mu_mc) / sd_mc
                S_tr = np.column_stack([s_lw_tr, (~lw_ftr).astype(np.float64), s_mc_tr, (~mc_ftr).astype(np.float64)])
                S_te = np.column_stack([s_lw_te, (~lw_fte).astype(np.float64), s_mc_te, (~mc_fte).astype(np.float64)])

                m_tr = np.array([float(r["m_direction"]) for r in tr_sub], dtype=np.float64)
                w_tr = np.array([float(r["w_gap"]) for r in tr_sub], dtype=np.float64)
                m_te = np.array([float(r["m_direction"]) for r in te_sub], dtype=np.float64)
                w_te = np.array([float(r["w_gap"]) for r in te_sub], dtype=np.float64)
                eids_te = [r["entity_id"] for r in te_sub]
                te_cos = sorted(set(eids_te))
                dp_te = compute_realized_stratum_ipw_weights(te_cos, em, side="train_company", feasible_pool_overrides=fov)["draw_prob_by_company"]
                is_tw_te = np.array([1.0 if r.get("jurisdiction_exchange") == "TW" else 0.0 for r in te_sub], dtype=np.float64)
                df_tr = float(_estimate_fold_student_t_df(m_tr))

                hs_empty = fit_and_score_heteroscedastic_scale_diagnostic(
                    np.zeros((len(tr_sub), 0)), S_tr, m_tr, w_tr, np.zeros((len(te_sub), 0)), S_te, m_te, w_te,
                    ridge_lambda=1e-4, fixed_m_df=df_tr, np=np, sp_stats=sp_stats,
                )
                b_he_co = {}
                for i, eid in enumerate(eids_te):
                    b_he_co.setdefault(eid, []).append(float(hs_empty["het_joint_log10"][i]))
                base_het_ipw = compute_ipw_company_mean_score(b_he_co, dp_te)["ipw_company_mean_score"]

                tr_forms = {}
                for t_name in ("unsmoothed_w5_z", "robust_softsign", "robust_softsign_c3", "robust_arctan", "yeo_johnson_softsign"):
                    if t_name == "unsmoothed_w5_z":
                        X_tr, X_te = z_tr.reshape(-1, 1), z_te.reshape(-1, 1)
                    else:
                        tr_r = apply_extended_hazard3_transform(t_name, z_tr, z_te, tr_sub, te_sub, np, sp_stats)
                        if tr_r.get("status") != "ok":
                            tr_forms[t_name] = {"status": "failed"}
                            continue
                        X_tr, X_te = tr_r["X_tr"], tr_r["X_te"]
                    hs = fit_and_score_heteroscedastic_scale_diagnostic(
                        X_tr, S_tr, m_tr, w_tr, X_te, S_te, m_te, w_te,
                        ridge_lambda=1e-4, fixed_m_df=df_tr, np=np, sp_stats=sp_stats,
                    )
                    he_co = {}
                    for i, eid in enumerate(eids_te):
                        he_co.setdefault(eid, []).append(float(hs["het_joint_log10"][i]))
                    g_he = compute_ipw_company_mean_score(he_co, dp_te)["ipw_company_mean_score"] - base_het_ipw
                    ac_he = compute_ipw_accuracy_and_calibration(
                        eids_te=eids_te, m_te=m_te, w_te=w_te, pred_m=hs["pred_m"], pred_w_med=hs["pred_w_med"],
                        pred_w_mean=hs["pred_w_mean_het"], pit_m=hs["pit_m_het"], pit_w=hs["pit_w_het"],
                        is_tw_te=is_tw_te, pos_te_mask=hs["pos_te_mask"], dp=dp_te, np=np,
                    )
                    tr_forms[t_name] = {
                        "status": "ok",
                        "max_abs_x_te": float(np.max(np.abs(X_te))),
                        "het_feature_gain_ipw": float(g_he),
                        "m_mae_pp": ac_he["m_mae_pp"],
                        "cal_err_95": ac_he["cal_err_95"],
                    }
                v_doc[t_id] = {"status": "ok", "n_tr": len(tr_sub), "n_te": len(te_sub), "transforms": tr_forms}
            col_res[vk] = v_doc
        out[col] = {"family": fam_id, "z_scope": z_scope, **col_res}
    return out


def _aggregate_suite9a_and_classify(res_9a_by_view, extrap_by_col):
    """Aggregates 3-view single-macro results (`het` + `homo`, info gain, accuracy, calibration, confidence, nested CV, extrapolation) and selects empirical selective macro sets. Pure function."""
    v3_keys = ("tier1", "h1", "h12")
    all_25 = (
        tuple((c, fam, "within_economy", "confirmatory_m_primary") for c, fam in CONFIRMATORY_WITHIN_ECO_MACRO_COLS)
        + tuple((c, fam, "global", "confirmatory_m_primary") for c, fam in CONFIRMATORY_GLOBAL_MACRO_COLS)
        + tuple((c, fam, "within_economy", "exploratory_n_lt_30") for c, fam in EXPLORATORY_WITHIN_ECO_MACRO_COLS)
    )

    col_summary = {}
    selective_tri_evidence_cols = []
    unsup_tail_cols = []
    best_smoother_by_col_3v_het = {}

    for col, fam_id, z_scope, d1_part in all_25:
        dp = None
        for vk in v3_keys:
            if res_9a_by_view[vk][col].get("status") == "ok":
                dp = res_9a_by_view[vk][col]["draw_prob_by_company"]
                break

        un_by_v = {vk: res_9a_by_view[vk][col].get("transforms", {}).get("unsmoothed_w5_z", {}) for vk in v3_keys}
        t_aggs = {}
        for t_name in SUITE9_MACRO_SMOOTHERS:
            d3_he, d3_ho, m_mae_l, w_mae_l, cal_l = [], [], [], [], []
            co_tb_he_v, co_tb_un_v, fold_he_v, fold_un_v = [], [], [], []
            g119_wins = 0
            views_pos_out_band = 0
            for vk in v3_keys:
                c_doc = res_9a_by_view[vk][col]
                if c_doc.get("status") != "ok":
                    continue
                td = c_doc["transforms"].get(t_name, {})
                ud = un_by_v[vk]
                if td.get("status") != "ok":
                    continue
                if td.get("dec_het_feature") is not None:
                    d3_he.append(td["dec_het_feature"])
                if td.get("dec_homo") is not None:
                    d3_ho.append(td["dec_homo"])
                ac_t = td.get("acc_cal_tb_het") or td.get("acc_cal_cs_het")
                if ac_t:
                    m_mae_l.append(ac_t["m_mae_pp"])
                    w_mae_l.append(ac_t["w_mae_pp"])
                    if ac_t.get("cal_err_95") is not None:
                        cal_l.append(ac_t["cal_err_95"])
                pt_c = td.get("_paired_tb_he") or td.get("_paired_cs_he")
                pt_u = (ud.get("_paired_tb_he") or ud.get("_paired_cs_he")) if ud.get("status") == "ok" else None
                if pt_c and pt_u and set(pt_c["company_means"]) == set(pt_u["company_means"]):
                    co_tb_he_v.append(pt_c["company_means"])
                    co_tb_un_v.append(pt_u["company_means"])
                    if pt_c.get("fold_ipw_scores") and pt_u.get("fold_ipw_scores"):
                        fold_he_v.append(pt_c["fold_ipw_scores"])
                        fold_un_v.append(pt_u["fold_ipw_scores"])

                lad_tb = c_doc.get("g1_19_ladders_het", {}).get("tb") or c_doc.get("g1_19_ladders_het", {}).get("cs")
                if lad_tb and lad_tb.get("winner_model_id") == t_name:
                    g119_wins += 1
                cmp_tb = td.get("vs_unsmoothed", {}).get("tb_he") or td.get("vs_unsmoothed", {}).get("cs_he")
                if cmp_tb and cmp_tb["delta_ipw"] > 0.0 and not cmp_tb["inside_50pct_band"]:
                    views_pos_out_band += 1

            pooled_vs_un = None
            if t_name != "unsmoothed_w5_z" and co_tb_he_v and dp:
                c_pool_t = _pool_multiview_company_means(co_tb_he_v)
                c_pool_u = _pool_multiview_company_means(co_tb_un_v)
                # Ensure equal company sets on intersection of commonly observed across views
                common_c = sorted(set(c_pool_t) & set(c_pool_u))
                c_pool_t = {c: c_pool_t[c] for c in common_c}
                c_pool_u = {c: c_pool_u[c] for c in common_c}
                if len(fold_he_v) >= 2 and all(len(x) == len(fold_he_v[0]) for x in fold_he_v):
                    k_f = len(fold_he_v[0])
                    f_pool_t = [math.fsum(f[k] for f in fold_he_v) / len(fold_he_v) for k in range(k_f)]
                    f_pool_u = [math.fsum(f[k] for f in fold_un_v) / len(fold_un_v) for k in range(k_f)]
                else:
                    f_pool_t, f_pool_u = None, None
                pooled_vs_un = compute_paired_comparison_with_confidence(c_pool_t, c_pool_u, f_pool_t, f_pool_u, dp)

            t_aggs[t_name] = {
                "n_views": len(d3_he),
                "mean_dec3_het": (math.fsum(d3_he) / len(d3_he)) if d3_he else None,
                "mean_dec3_homo": (math.fsum(d3_ho) / len(d3_ho)) if d3_ho else None,
                "mean_m_mae_pp": (math.fsum(m_mae_l) / len(m_mae_l)) if m_mae_l else None,
                "mean_w_mae_pp": (math.fsum(w_mae_l) / len(w_mae_l)) if w_mae_l else None,
                "mean_cal_err_95": (math.fsum(cal_l) / len(cal_l)) if cal_l else None,
                "g119_het_tb_win_views": g119_wins,
                "pos_outside_50pct_views": views_pos_out_band,
                "pooled_3v_vs_unsmoothed": pooled_vs_un,
            }

        # Aggregate nested CV & unsupervised tail rules across views
        rule_aggs = {}
        for r_id in ("unsup_tail_gate", "nested_inner_g119"):
            rg_l, rm_l, rw_l, rc_l, co_r_v, f_r_v, co_u_v, f_u_v = [], [], [], [], [], [], [], []
            n_sm_tot, n_f_tot = 0, 0
            for vk in v3_keys:
                c_doc = res_9a_by_view[vk][col]
                if c_doc.get("status") != "ok":
                    continue
                rd = c_doc.get("no_peeking_tb_rules", {}).get(r_id)
                ud = c_doc["transforms"].get("unsmoothed_w5_z", {})
                if not rd or ud.get("status") != "ok":
                    continue
                rg_l.append(rd["tb_het_feature"])
                rm_l.append(rd["acc_cal_tb_het"]["m_mae_pp"])
                rw_l.append(rd["acc_cal_tb_het"]["w_mae_pp"])
                if rd["acc_cal_tb_het"].get("cal_err_95") is not None:
                    rc_l.append(rd["acc_cal_tb_het"]["cal_err_95"])
                n_sm_tot += rd["n_folds_smoothed"]
                n_f_tot += rd["n_folds_total"]
                pt_u = ud.get("_paired_tb_he")
                if rd.get("_paired_tb_he") and pt_u:
                    co_r_v.append(rd["_paired_tb_he"]["company_means"])
                    co_u_v.append(pt_u["company_means"])
                    if rd["_paired_tb_he"].get("fold_ipw_scores") and pt_u.get("fold_ipw_scores"):
                        f_r_v.append(rd["_paired_tb_he"]["fold_ipw_scores"])
                        f_u_v.append(pt_u["fold_ipw_scores"])
            paired_r = None
            if co_r_v and dp:
                cr, cu = _pool_multiview_company_means(co_r_v), _pool_multiview_company_means(co_u_v)
                cm = sorted(set(cr) & set(cu))
                fr = [math.fsum(f[k] for f in f_r_v) / len(f_r_v) for k in range(len(f_r_v[0]))] if (len(f_r_v) >= 2 and all(len(x) == len(f_r_v[0]) for x in f_r_v)) else None
                fu = [math.fsum(f[k] for f in f_u_v) / len(f_u_v) for k in range(len(f_u_v[0]))] if fr else None
                paired_r = compute_paired_comparison_with_confidence({c: cr[c] for c in cm}, {c: cu[c] for c in cm}, fr, fu, dp)
            rule_aggs[r_id] = {
                "mean_tb_het_feature": (math.fsum(rg_l) / len(rg_l)) if rg_l else None,
                "mean_m_mae_pp": (math.fsum(rm_l) / len(rm_l)) if rm_l else None,
                "mean_w_mae_pp": (math.fsum(rw_l) / len(rw_l)) if rw_l else None,
                "mean_cal_err_95": (math.fsum(rc_l) / len(rc_l)) if rc_l else None,
                "n_folds_smoothed": n_sm_tot,
                "n_folds_total": n_f_tot,
                "pooled_3v_vs_unsmoothed": paired_r,
            }

        un_3v = t_aggs["unsmoothed_w5_z"]
        un_dec3_he = un_3v["mean_dec3_het"]
        un_m_mae = un_3v["mean_m_mae_pp"]
        un_w_mae = un_3v["mean_w_mae_pp"]
        un_cal = un_3v["mean_cal_err_95"]

        sm_only = [tn for tn in SUITE9_MACRO_SMOOTHERS if tn != "unsmoothed_w5_z" and t_aggs[tn]["mean_dec3_het"] is not None]
        best_sm_name = max(sm_only, key=lambda tn: t_aggs[tn]["mean_dec3_het"]) if sm_only else None
        best_sm = t_aggs[best_sm_name] if best_sm_name else None

        # Unsupervised tail stats across views
        k_vals = [res_9a_by_view[vk][col].get("train_tail_mean_excess_kurtosis") for vk in v3_keys if res_9a_by_view[vk][col].get("status") == "ok"]
        m_vals = [res_9a_by_view[vk][col].get("train_tail_max_abs_z") for vk in v3_keys if res_9a_by_view[vk][col].get("status") == "ok"]
        k_mean = (math.fsum(x for x in k_vals if x is not None) / max(1, sum(1 for x in k_vals if x is not None))) if k_vals else None
        m_max = max((x for x in m_vals if x is not None), default=None)
        unsup_trig = bool((k_mean is not None and k_mean > 3.0) or (m_max is not None and m_max > 4.5))

        # Check triple-evidence rule under robust_softsign AND best_smoother
        def _passes_tri(cand_agg):
            if not cand_agg or cand_agg["mean_dec3_het"] is None or un_dec3_he is None:
                return False
            d_gain = cand_agg["mean_dec3_het"] - un_dec3_he
            d_mmae = (cand_agg["mean_m_mae_pp"] - un_m_mae) if (cand_agg["mean_m_mae_pp"] is not None and un_m_mae is not None) else 0.0
            d_wmae = (cand_agg["mean_w_mae_pp"] - un_w_mae) if (cand_agg["mean_w_mae_pp"] is not None and un_w_mae is not None) else 0.0
            d_cal = (cand_agg["mean_cal_err_95"] - un_cal) if (cand_agg["mean_cal_err_95"] is not None and un_cal is not None) else 0.0
            return (
                d_gain > 0.0
                and cand_agg["pos_outside_50pct_views"] >= 2
                and d_mmae <= 0.02
                and d_wmae <= 0.02
                and d_cal <= 0.005
            )

        soft_agg = t_aggs["robust_softsign"]
        tri_pass_soft = _passes_tri(soft_agg)
        tri_pass_best = _passes_tri(best_sm) if best_sm else False
        tri_pass = tri_pass_soft or tri_pass_best

        # Extrapolation gain summary for 19 confirmatory cols
        ex_doc = extrap_by_col.get(col, {})
        ex_un_l, ex_so_l, ex_un_max_x, ex_so_max_x = [], [], [], []
        for vk_e in ("h1", "h12"):
            for tid in ("fwd_2004_2007_to_2010_2018", "rev_2010_2018_to_2004_2007"):
                td_e = ex_doc.get(vk_e, {}).get(tid, {})
                if td_e.get("status") == "ok":
                    tu = td_e["transforms"].get("unsmoothed_w5_z", {})
                    ts = td_e["transforms"].get("robust_softsign", {})
                    if tu.get("status") == "ok" and ts.get("status") == "ok":
                        ex_un_l.append(tu["het_feature_gain_ipw"])
                        ex_so_l.append(ts["het_feature_gain_ipw"])
                        ex_un_max_x.append(tu["max_abs_x_te"])
                        ex_so_max_x.append(ts["max_abs_x_te"])
        ex_worst_un = min(ex_un_l) if ex_un_l else None
        ex_worst_so = min(ex_so_l) if ex_so_l else None
        ex_protects = bool(ex_worst_un is not None and ex_worst_so is not None and (ex_worst_so - ex_worst_un) > 0.01)

        if d1_part == "confirmatory_m_primary" and tri_pass:
            verdict = "proven_benefit_smooth"
            selective_tri_evidence_cols.append(col)
        elif d1_part == "exploratory_n_lt_30" and tri_pass:
            verdict = "exploratory_proven_smooth"
        elif ex_protects:
            verdict = "extrapolation_risk_only"
        else:
            verdict = "no_empirical_proof_keep_unsmoothed"

        if d1_part == "confirmatory_m_primary" and unsup_trig:
            unsup_tail_cols.append(col)
        best_smoother_by_col_3v_het[col] = best_sm_name

        col_summary[col] = {
            "family": fam_id,
            "z_scope": z_scope,
            "d1_partition": d1_part,
            "train_excess_kurtosis_mean": k_mean,
            "train_max_abs_z": m_max,
            "unsupervised_tail_gate_triggered": unsup_trig,
            "best_smoother_3v_het": best_sm_name,
            "passes_tri_evidence_softsign": tri_pass_soft,
            "passes_tri_evidence_best": tri_pass_best,
            "classification": verdict,
            "extrapolation_summary": {
                "n_transfers": len(ex_un_l),
                "worst_het_gain_unsmoothed": ex_worst_un,
                "worst_het_gain_softsign": ex_worst_so,
                "max_abs_x_te_unsmoothed": max(ex_un_max_x) if ex_un_max_x else None,
                "max_abs_x_te_softsign": max(ex_so_max_x) if ex_so_max_x else None,
            },
            "transforms_3v": t_aggs,
            "no_peeking_rules_3v_tb_het": rule_aggs,
        }

    # Strip temporary heavy per-company arrays from per-view transforms before returning clean JSON
    for vk in v3_keys:
        for col, cdoc in res_9a_by_view[vk].items():
            cdoc.pop("draw_prob_by_company", None)
            for td in cdoc.get("transforms", {}).values():
                td.pop("_paired_tb_he", None)
                td.pop("_paired_tb_ho", None)
                td.pop("_paired_cs_he", None)
            for rd in cdoc.get("no_peeking_tb_rules", {}).values():
                rd.pop("_paired_tb_he", None)

    return {
        "column_3v_summary": col_summary,
        "selected_macro_sets_confirmatory": {
            "macro_selective_tri_evidence": sorted(selective_tri_evidence_cols),
            "macro_rule_unsupervised_tail_gate": sorted(unsup_tail_cols),
            "best_smoother_by_col_3v_het": best_smoother_by_col_3v_het,
        },
    }


def _evaluate_suite9b_panel_view_worker(task):
    """Suite 9B worker: evaluates full in-context interaction grid (`5` macro policies x `H2` variants x `5` H3 smoothers) on `Panel A`, `Panel A_ext`, or `Panel B` for one view across `CS + TB` & `homo + het`. Pure given payload."""
    np, sp_stats, _, _ = _require_scientific_stack()
    t0 = time.perf_counter()
    panel_id = task["panel_id"]
    vkey = task["vkey"]
    tier = "tier1" if vkey == "tier1" else "tier2"
    horizon_months = 0 if vkey == "tier1" else int(vkey[1:])
    rows_view = task["vrows"]
    em = task["entity_master_rows"]
    fov = task["feasible_pool_overrides"]
    ms_eco = task["macro_series"]
    ms_glob = task["global_series"]
    cut_m = task["cutoff_month"]
    cut_int = _month_to_int(cut_m)
    tri_cols = set(task["selective_tri_cols"])
    tail_cols = set(task["unsup_tail_cols"])

    if panel_id == "Panel_A":
        within_m = PANEL_A_MACRO_6
        global_m = ()
        ratio_c = PANEL_A_H3_RATIO_COLS
        h2_variants = SUITE9_H2_VARIANTS
        pa_rows = [
            r for r in rows_view
            if all(_parse_float_opt(r.get(c)) is not None for c in (within_m + ratio_c))
            and (_parse_float_opt(r.get("earnings_yield")) is not None or r.get("jurisdiction_exchange") == "TW")
        ]
    elif panel_id == "Panel_A_ext":
        within_m = PANEL_A_EXT_WITHIN_MACRO_COLS
        global_m = PANEL_A_EXT_GLOBAL_MACRO_COLS
        ratio_c = PANEL_A_H3_RATIO_COLS
        h2_variants = SUITE9_H2_VARIANTS
        pa_rows = [
            r for r in rows_view
            if all(_parse_float_opt(r.get(c)) is not None for c in (within_m + global_m + ratio_c))
            and (_parse_float_opt(r.get("earnings_yield")) is not None or r.get("jurisdiction_exchange") == "TW")
        ]
    else:
        within_m = PANEL_A_MACRO_6
        global_m = ()
        ratio_c = PANEL_B_RATIO_COLS
        h2_variants = (("us_full_continuous", 1),)
        pa_rows = [r for r in rows_view if all(_parse_float_opt(r.get(c)) is not None for c in (within_m + ratio_c))]

    all_m = within_m + global_m
    raw_all = tuple(dict.fromkeys(all_m + ratio_c + ("lag1_w_gap", "real_2025_usd_mcap_fx", "earnings_yield")))
    ctx = _precompute_view_cv_context(
        pa_rows, em, fov, {}, tier=tier, horizon_months=horizon_months, macro_cols=(), raw_cols=raw_all, np=np,
    )
    if ctx["status"] != "ok":
        return panel_id, vkey, {"status": ctx["status"]}, float(time.perf_counter() - t0)
    _attach_scale_cov_and_empty_het(ctx, np=np, sp_stats=sp_stats)

    rows = ctx["rows"]
    parsed = ctx["parsed_cols"]
    is_tw_arr = ctx["is_tw_arr"]
    ey_all = parsed["earnings_yield"]

    macro_policies = (
        ("macro_none", 0, set(), "unsmoothed"),
        ("macro_selective_tri_evidence", 1, tri_cols, "robust_softsign"),
        ("macro_rule_unsupervised_tail_gate", 1, tail_cols, "robust_softsign"),
        ("macro_all_c3_softsign", 1, set(all_m), "robust_softsign_c3"),
        ("macro_all_softsign", 1, set(all_m), "robust_softsign"),
    )

    macro_cache = {}
    ratio_cache = {}
    h2_cache = {}
    inner_ridge_cache = {}
    for sp_name in ("cs", "tb"):
        sp_prep = ctx["splits"][sp_name]
        if sp_prep["status"] != "ok":
            continue
        inner_ridge_cache[sp_name] = {}
        for mp_id, _, _, _ in macro_policies:
            macro_cache[(mp_id, sp_name)] = []
        for h3 in SUITE9_RATIO_SMOOTHERS:
            ratio_cache[(h3, sp_name)] = []
            for h2_id, _ in h2_variants:
                h2_cache[(h2_id, h3, sp_name)] = []

        for f_i, f_prep in enumerate(sp_prep["folds"]):
            tr_i, te_i = f_prep["tr_idxs"], f_prep["te_idxs"]
            tr_rows, te_rows = [rows[int(i)] for i in tr_i], [rows[int(i)] for i in te_i]
            inner_ridge_cache[sp_name][f_i] = precompute_inner_ridge_target_cache(
                ctx["m_arr"][tr_i], ctx["w_arr"][tr_i], tr_rows, sp_name, horizon_months, np=np,
            )
            if sp_name == "cs":
                ex_min, ex_max, ex_set = None, None, None
                wp = _prepare_fixed_and_causal_window_stats(ms_eco, within_m, cutoff_month=cut_m)
            elif tier == "tier1":
                ex_min, ex_max = None, None
                ex_set = {int(_month_to_int(_row_month_str(rows[int(i)]))) for i in te_i}
                wp = _prepare_fixed_and_causal_window_stats(ms_eco, within_m, cutoff_month=cut_m, exclude_month_ints=ex_set)
            else:
                ex_min = int(np.min([_month_to_int(_row_month_str(rows[int(i)])) for i in te_i]))
                ex_max = int(np.max([_month_to_int(str(rows[int(i)].get("sell_month") or "")) for i in te_i]))
                ex_set = None
                wp = _prepare_fixed_and_causal_window_stats(ms_eco, within_m, cutoff_month=cut_m, exclude_min_int=ex_min, exclude_max_int=ex_max)

            xw_tr, xw_te = _build_macro_matrix_from_window_cache(ctx, within_m, wp, LOCKED_WINDOW, tr_i, te_i, np, sp_stats)
            xg_tr_cols, xg_te_cols = [], []
            ok_g = (xw_tr is not None)
            if ok_g:
                for gc in global_m:
                    gz_tr, gz_te = _compute_global_w5_z_pair(
                        ms_glob[gc], parsed[gc][tr_i], parsed[gc][te_i],
                        cutoff_int=cut_int, exclude_min_int=ex_min, exclude_max_int=ex_max, exclude_set=ex_set, np=np,
                    )
                    if gz_tr is None:
                        ok_g = False
                        break
                    xg_tr_cols.append(gz_tr)
                    xg_te_cols.append(gz_te)

            if ok_g:
                base_m_tr = np.column_stack([xw_tr] + xg_tr_cols) if xg_tr_cols else xw_tr
                base_m_te = np.column_stack([xw_te] + xg_te_cols) if xg_te_cols else xw_te
                # Precompute robust_softsign & robust_softsign_c3 per macro col ONCE!
                sm_col_cache = {}
                for j, mc in enumerate(all_m):
                    sm_col_cache[(mc, "robust_softsign")] = apply_extended_hazard3_transform("robust_softsign", base_m_tr[:, j], base_m_te[:, j], tr_rows, te_rows, np, sp_stats)
                    sm_col_cache[(mc, "robust_softsign_c3")] = apply_extended_hazard3_transform("robust_softsign_c3", base_m_tr[:, j], base_m_te[:, j], tr_rows, te_rows, np, sp_stats)
                for mp_id, _, sm_set, sm_fn in macro_policies:
                    if sm_fn == "unsmoothed" or not sm_set:
                        macro_cache[(mp_id, sp_name)].append((base_m_tr.copy(), base_m_te.copy()))
                    else:
                        M_tr, M_te = base_m_tr.copy(), base_m_te.copy()
                        ok_m = True
                        for j, mc in enumerate(all_m):
                            if mc in sm_set:
                                sr = sm_col_cache[(mc, sm_fn)]
                                if sr.get("status") != "ok":
                                    ok_m = False
                                    break
                                M_tr[:, j] = sr["X_tr"][:, 0]
                                M_te[:, j] = sr["X_te"][:, 0]
                        macro_cache[(mp_id, sp_name)].append((M_tr, M_te) if ok_m else (None, None))
            else:
                for mp_id, _, _, _ in macro_policies:
                    macro_cache[(mp_id, sp_name)].append((None, None))

            for h3 in SUITE9_RATIO_SMOOTHERS:
                r_tr_cols, r_te_cols = [], []
                ok_r = True
                max_lev = 0.0
                for rc in ratio_c:
                    tres = apply_extended_hazard3_transform(h3, parsed[rc][tr_i], parsed[rc][te_i], tr_rows, te_rows, np, sp_stats)
                    if tres.get("status") != "ok":
                        ok_r = False
                        break
                    r_tr_cols.append(tres["X_tr"][:, 0])
                    r_te_cols.append(tres["X_te"][:, 0])
                    max_lev = max(max_lev, float(tres.get("max_leverage_share_te") or 0.0))
                ratio_cache[(h3, sp_name)].append((np.column_stack(r_tr_cols), np.column_stack(r_te_cols), max_lev) if ok_r else (None, None, None))

                for h2_id, _ in h2_variants:
                    if h2_id == "us_full_continuous":
                        h2_cache[(h2_id, h3, sp_name)].append({"status": "ok", "X_tr": np.zeros((len(tr_i), 0)), "X_te": np.zeros((len(te_i), 0))})
                    else:
                        base_h2 = "symmetric_censored" if h2_id == "symmetric_censored" else "piecewise_centered"
                        h2_r = _build_h2_with_extended_h3(base_h2, h3, tr_i, te_i, ey_all, is_tw_arr, rows, np, sp_stats)
                        if h2_r.get("status") != "ok":
                            h2_cache[(h2_id, h3, sp_name)].append(h2_r)
                        elif h2_id in ("linear_isolated_neg_ey_branch", "unconstrained_quad_on_h2"):
                            if not ok_r:
                                h2_cache[(h2_id, h3, sp_name)].append({"status": "ratio_failed"})
                                continue
                            H2_tr, H2_te = h2_r["X_tr"], h2_r["X_te"]
                            mu_ep, sd_ep = float(np.mean(H2_tr[:, 0])), max(1e-12, float(np.std(H2_tr[:, 0])))
                            zep_tr, zep_te = (H2_tr[:, 0] - mu_ep) / sd_ep, (H2_te[:, 0] - mu_ep) / sd_ep
                            ex_tr = [zep_tr * zep_tr, zep_tr * r_tr_cols[0]]
                            ex_te = [zep_te * zep_te, zep_te * r_te_cols[0]]
                            if h2_id == "unconstrained_quad_on_h2":
                                mu_ne, sd_ne = float(np.mean(H2_tr[:, 2])), max(1e-12, float(np.std(H2_tr[:, 2])))
                                zne_tr, zne_te = (H2_tr[:, 2] - mu_ne) / sd_ne, (H2_te[:, 2] - mu_ne) / sd_ne
                                ex_tr.append(zne_tr * zne_tr)
                                ex_te.append(zne_te * zne_te)
                            h2_cache[(h2_id, h3, sp_name)].append({"status": "ok", "X_tr": np.column_stack([H2_tr] + ex_tr), "X_te": np.column_stack([H2_te] + ex_te)})
                        else:
                            h2_cache[(h2_id, h3, sp_name)].append(h2_r)

    combos = {}
    for mp_id, mp_cost, _, _ in macro_policies:
        for h2_id, h2_cost in h2_variants:
            for h3 in SUITE9_RATIO_SMOOTHERS:
                cid = f"{mp_id}__{h2_id}__{h3}"
                cost_ho = 1 + mp_cost + h2_cost + H3_COST_RANK[h3]
                sp_res = {}
                max_lev_all = 0.0
                for sp_name in ("cs", "tb"):
                    if ctx["splits"][sp_name]["status"] != "ok":
                        continue
                    f_mats = []
                    ok_sp = True
                    for f_i in range(len(ctx["splits"][sp_name]["folds"])):
                        xm_tr, xm_te = macro_cache[(mp_id, sp_name)][f_i]
                        xr_tr, xr_te, lv_r = ratio_cache[(h3, sp_name)][f_i]
                        h2_r = h2_cache[(h2_id, h3, sp_name)][f_i]
                        if xm_tr is None or xr_tr is None or h2_r.get("status") != "ok":
                            ok_sp = False
                            break
                        max_lev_all = max(max_lev_all, float(lv_r or 0.0))
                        parts_tr = [xm_tr, xr_tr] + ([h2_r["X_tr"]] if h2_r["X_tr"].shape[1] > 0 else [])
                        parts_te = [xm_te, xr_te] + ([h2_r["X_te"]] if h2_r["X_te"].shape[1] > 0 else [])
                        f_mats.append((np.column_stack(parts_tr), np.column_stack(parts_te)))
                    if ok_sp:
                        ev_s = _evaluate_folds_both_scales(
                            ctx, sp_name, f_mats, horizon_months=horizon_months, use_inner_cv_ridge=True,
                            inner_fold_cache=inner_ridge_cache.get(sp_name),
                            compute_probes=(sp_name == "tb" or sp_name == "cs"), np=np, sp_stats=sp_stats,
                        )
                        if ev_s.get("status") == "ok":
                            sp_res[sp_name] = ev_s
                if "tb" not in sp_res and "cs" not in sp_res:
                    combos[cid] = {"status": "failed", "macro_policy": mp_id, "h2_method": h2_id, "h3_transform": h3}
                    continue
                cs_s, tb_s = sp_res.get("cs", {}), sp_res.get("tb", {})
                cs_ok, tb_ok = cs_s.get("status") == "ok", tb_s.get("status") == "ok"
                dec_ho = min(cs_s["homo_gain_ipw"], tb_s["homo_gain_ipw"]) if (cs_ok and tb_ok) else cs_s.get("homo_gain_ipw")
                dec_he_feat = min(cs_s["het_feature_gain_ipw"], tb_s["het_feature_gain_ipw"]) if (cs_ok and tb_ok) else cs_s.get("het_feature_gain_ipw")
                dec_he_v_ho = min(cs_s["het_vs_empty_homo_gain_ipw"], tb_s["het_vs_empty_homo_gain_ipw"]) if (cs_ok and tb_ok) else cs_s.get("het_vs_empty_homo_gain_ipw")
                combos[cid] = {
                    "status": "ok",
                    "macro_policy": mp_id,
                    "h2_method": h2_id,
                    "h3_transform": h3,
                    "cost_homo": cost_ho,
                    "cost_het": cost_ho + 1,
                    "dec_homo": dec_ho,
                    "dec_het_feature": dec_he_feat,
                    "dec_het_vs_empty_homo": dec_he_v_ho,
                    "cs_homo": cs_s.get("homo_gain_ipw"),
                    "tb_homo": tb_s.get("homo_gain_ipw"),
                    "cs_het_feature": cs_s.get("het_feature_gain_ipw"),
                    "tb_het_feature": tb_s.get("het_feature_gain_ipw"),
                    "cs_het_vs_empty_homo": cs_s.get("het_vs_empty_homo_gain_ipw"),
                    "tb_het_vs_empty_homo": tb_s.get("het_vs_empty_homo_gain_ipw"),
                    "subgroup_tb_het_feature": tb_s.get("subgroup_het_feature"),
                    "subgroup_tb_het_vs_empty_homo": tb_s.get("subgroup_het_vs_empty_homo"),
                    "acc_cal_tb_het": tb_s.get("acc_cal_het"),
                    "acc_cal_tb_homo": tb_s.get("acc_cal_homo"),
                    "tb_r2_is_tw_linear": tb_s.get("mean_r2_is_tw_linear"),
                    "tb_r2_is_tw_quadratic": tb_s.get("mean_r2_is_tw_quadratic"),
                    "cs_r2_is_tw_linear": cs_s.get("mean_r2_is_tw_linear"),
                    "cs_r2_is_tw_quadratic": cs_s.get("mean_r2_is_tw_quadratic"),
                    "max_cond_within_tw": max(x for x in (cs_s.get("max_cond_within_tw"), tb_s.get("max_cond_within_tw")) if x is not None) if (cs_s.get("max_cond_within_tw") is not None or tb_s.get("max_cond_within_tw") is not None) else None,
                    "max_cond_within_us": max(x for x in (cs_s.get("max_cond_within_us"), tb_s.get("max_cond_within_us")) if x is not None) if (cs_s.get("max_cond_within_us") is not None or tb_s.get("max_cond_within_us") is not None) else None,
                    "max_ratio_leverage_share": max_lev_all,
                    "_paired_tb_he": tb_s.get("paired_het"),
                    "_paired_tb_ho": tb_s.get("paired_homo"),
                    "_paired_cs_he": cs_s.get("paired_het"),
                    "_paired_cs_ho": cs_s.get("paired_homo"),
                }
    return panel_id, vkey, {"status": "ok", "n_rows": ctx["n_rows"], "n_companies": ctx["n_companies"], "dp": ctx["dp"], "combinations": combos}, float(time.perf_counter() - t0)


def run_4method_selection_audit(records_3v, dp, *, safe_filter=None):
    """Compares M1 plain argmax, M2 G1-19 50% band, M3 safety-gated G1-19, and M4 confidence-thresholded minimax regret across a candidate set. Pure function."""
    if len(records_3v) < 2:
        return {"status": "insufficient_candidates"}

    # 1. M1: Plain unweighted 3-view dec3 argmax (student's original baseline)
    m1_best = max(records_3v, key=lambda r: (r["mean_dec3"], -r["cost_rank"], r["model_id"]))

    # 2. M2: G1-19 cheapest within 50% SE band on pooled 3-view company & time-block records
    recs_g = [{"model_id": r["model_id"], "cost_rank": r["cost_rank"], "n_families": r["n_families"], "company_means": r["company_means"], "fold_ipw_scores": r["fold_ipw_scores"]} for r in records_3v]
    lad_m2 = select_winner_cheapest_within_50pct_bound(recs_g, dp, use_time_block_se_floor=True)
    m2_win = next(r for r in records_3v if r["model_id"] == lad_m2["winner_model_id"])

    # 3. M3: Safety-gated G1-19 (rejects leaking r2l > 0, singular max_cond >= 1e6, or tie-collapsing transforms)
    safe_recs = [r for r in records_3v if safe_filter(r)] if safe_filter else list(records_3v)
    if not safe_recs:
        safe_recs = list(records_3v)
    lad_m3 = select_winner_cheapest_within_50pct_bound(
        [{"model_id": r["model_id"], "cost_rank": r["cost_rank"], "n_families": r["n_families"], "company_means": r["company_means"], "fold_ipw_scores": r["fold_ipw_scores"]} for r in safe_recs],
        dp,
        use_time_block_se_floor=True,
    )
    m3_win = next(r for r in safe_recs if r["model_id"] == lad_m3["winner_model_id"])
    m3_best = next(r for r in safe_recs if r["model_id"] == lad_m3["diagnostic_strictly_highest_model_id"])

    # 4. M4: Confidence-thresholded selector (step up in cost ONLY if higher-cost model clears >= 75% / >= 90% / >= 95% confidence AND beats minimax worst-view regret)
    m4_by_bar = {}
    sorted_safe = sorted(safe_recs, key=lambda r: (r["cost_rank"], -r["mean_dec3"], r["model_id"]))
    for label, z_bar in (("conf_75pct", Z_75PCT_ONE_SIDED), ("conf_90pct", Z_90PCT_ONE_SIDED), ("conf_95pct", Z_95PCT_ONE_SIDED)):
        cur = sorted_safe[0]
        # Allow upgrading greedily along cost tiers when superior candidate clears confidence threshold against cur
        for cand in sorted_safe[1:]:
            if cand["mean_dec3"] <= cur["mean_dec3"]:
                continue
            cmp_c = compute_paired_comparison_with_confidence(
                cand["company_means"], cur["company_means"], cand["fold_ipw_scores"], cur["fold_ipw_scores"], dp,
            )
            cal_ok = True
            if cand.get("mean_cal_err_95") is not None and cur.get("mean_cal_err_95") is not None:
                cal_ok = cand["mean_cal_err_95"] <= cur["mean_cal_err_95"] + 0.01
            if cmp_c["z_stat"] >= z_bar and cal_ok:
                cur = cand
        m4_by_bar[label] = cur

    # Also compute exact worst-view minimax regret across views inside safe_recs
    view_bests = {}
    for vk in ("tier1", "h1", "h12"):
        vals_v = [r["dec_by_view"][vk] for r in safe_recs if vk in r.get("dec_by_view", {}) and r["dec_by_view"][vk] is not None]
        if vals_v:
            view_bests[vk] = max(vals_v)
    for r in safe_recs:
        regs = [view_bests[vk] - r["dec_by_view"][vk] for vk in view_bests if r["dec_by_view"].get(vk) is not None]
        r["max_view_regret"] = max(regs) if regs else 0.0
    m4_minimax = min(safe_recs, key=lambda r: (r["max_view_regret"], r["cost_rank"], -r["mean_dec3"]))

    # Pairwise confidence table vs m1_best and m3_best across all candidates
    pairwise_vs_best = []
    ref_cmp = m1_best
    for r in sorted(records_3v, key=lambda x: x["mean_dec3"], reverse=True):
        cmp_r = compute_paired_comparison_with_confidence(r["company_means"], ref_cmp["company_means"], r["fold_ipw_scores"], ref_cmp["fold_ipw_scores"], dp)
        pairwise_vs_best.append({
            "model_id": r["model_id"],
            "cost_rank": r["cost_rank"],
            "mean_dec3": r["mean_dec3"],
            "dec_by_view": r["dec_by_view"],
            "mean_m_mae_pp": r.get("mean_m_mae_pp"),
            "mean_w_mae_pp": r.get("mean_w_mae_pp"),
            "mean_cal_err_95": r.get("mean_cal_err_95"),
            "tb_r2l": r.get("tb_r2l"),
            "max_cond_within_tw": r.get("max_cond_within_tw"),
            "safe_eligible": r in safe_recs,
            "vs_m1_best": cmp_r,
        })

    # Confidence of m3_best against simpler alternatives in safe_recs
    conf_vs_simpler = []
    for r in sorted_safe:
        if r["model_id"] == m3_best["model_id"]:
            continue
        cmp_s = compute_paired_comparison_with_confidence(m3_best["company_means"], r["company_means"], m3_best["fold_ipw_scores"], r["fold_ipw_scores"], dp)
        conf_vs_simpler.append({"rival_model_id": r["model_id"], "rival_cost_rank": r["cost_rank"], **cmp_s})

    return {
        "status": "ok",
        "M1_plain_argmax_winner": m1_best["model_id"],
        "M2_g1_19_50pct_winner": m2_win["model_id"],
        "M2_g1_19_strictly_highest": lad_m2["diagnostic_strictly_highest_model_id"],
        "M3_safety_gated_g1_19_winner": m3_win["model_id"],
        "M3_safety_gated_strictly_highest": m3_best["model_id"],
        "M4_confidence_gated_winners": {k: v["model_id"] for k, v in m4_by_bar.items()},
        "M4_minimax_regret_safe_winner": m4_minimax["model_id"],
        "m3_best_confidence_vs_rivals": conf_vs_simpler,
        "candidates_ranked": pairwise_vs_best,
    }


def _aggregate_suite9b_confidence(panel_views_doc):
    """Aggregates 3-view `Panel A`, `Panel A_ext`, and `Panel B` results cleanly and evaluates 4-method confidence audits. Pure function."""
    out = {}
    v3_keys = ("tier1", "h1", "h12")
    for panel_id, v_map in panel_views_doc.items():
        if not all(v_map.get(vk, {}).get("status") == "ok" for vk in v3_keys):
            out[panel_id] = {"status": "incomplete_views"}
            continue
        dp = v_map["h1"]["dp"]
        # Intersection of companies across 3 views for pooled company SE
        common_3v_cos = sorted(set(v_map["tier1"]["dp"]) & set(v_map["h1"]["dp"]) & set(v_map["h12"]["dp"]))
        cids = sorted(v_map["h1"]["combinations"].keys())

        records_het = []
        records_homo = []
        summary_rows = []
        for cid in cids:
            docs_v = [v_map[vk]["combinations"].get(cid, {}) for vk in v3_keys]
            if not all(d.get("status") == "ok" for d in docs_v):
                continue
            d_t1, d_h1, d_h12 = docs_v
            dec_by_v_he = {vk: d.get("dec_het_feature") for vk, d in zip(v3_keys, docs_v)}
            dec_by_v_vho = {vk: d.get("dec_het_vs_empty_homo") for vk, d in zip(v3_keys, docs_v)}
            dec_by_v_ho = {vk: d.get("dec_homo") for vk, d in zip(v3_keys, docs_v)}
            if any(x is None for x in dec_by_v_he.values()) or any(x is None for x in dec_by_v_ho.values()):
                continue

            mean_dec3_he = math.fsum(dec_by_v_he.values()) / 3.0
            mean_dec3_vho = math.fsum(dec_by_v_vho.values()) / 3.0
            mean_dec3_ho = math.fsum(dec_by_v_ho.values()) / 3.0

            def _pool_recs(scale_k):
                co_l = [d[f"_paired_tb_{scale_k}"]["company_means"] for d in docs_v]
                f_l = [d[f"_paired_tb_{scale_k}"]["fold_ipw_scores"] for d in docs_v]
                co_pool = {c: math.fsum(co_v[c] for co_v in co_l) / 3.0 for c in common_3v_cos}
                f_pool = [math.fsum(f_l[j][k] for j in range(3)) / 3.0 for k in range(len(f_l[0]))]
                return co_pool, f_pool

            co_he, f_he = _pool_recs("he")
            co_ho, f_ho = _pool_recs("ho")
            het_vs_homo_paired = compute_paired_comparison_with_confidence(co_he, co_ho, f_he, f_ho, dp)

            m_mae_he = math.fsum(d["acc_cal_tb_het"]["m_mae_pp"] for d in docs_v) / 3.0
            w_mae_he = math.fsum(d["acc_cal_tb_het"]["w_mae_pp"] for d in docs_v) / 3.0
            cal_he_l = [d["acc_cal_tb_het"]["cal_err_95"] for d in docs_v if d["acc_cal_tb_het"].get("cal_err_95") is not None]
            cal_he = (math.fsum(cal_he_l) / len(cal_he_l)) if cal_he_l else None

            base_rec = {
                "model_id": cid,
                "macro_policy": d_h1["macro_policy"],
                "h2_method": d_h1["h2_method"],
                "h3_transform": d_h1["h3_transform"],
                "n_families": 9,
                "mean_m_mae_pp": m_mae_he,
                "mean_w_mae_pp": w_mae_he,
                "mean_cal_err_95": cal_he,
                "tb_r2l": max(d.get("tb_r2_is_tw_linear") or 0.0 for d in docs_v),
                "tb_r2q": max(d.get("tb_r2_is_tw_quadratic") or 0.0 for d in docs_v),
                "cs_r2l": max(d.get("cs_r2_is_tw_linear") or 0.0 for d in docs_v),
                "cs_r2q": max(d.get("cs_r2_is_tw_quadratic") or 0.0 for d in docs_v),
                "max_cond_within_tw": max((d.get("max_cond_within_tw") or 0.0) for d in docs_v),
                "max_lev": max(d.get("max_ratio_leverage_share") or 0.0 for d in docs_v),
            }
            rec_he = {**base_rec, "cost_rank": d_h1["cost_het"], "mean_dec3": mean_dec3_he, "dec_by_view": dec_by_v_he, "company_means": co_he, "fold_ipw_scores": f_he}
            rec_ho = {**base_rec, "cost_rank": d_h1["cost_homo"], "mean_dec3": mean_dec3_ho, "dec_by_view": dec_by_v_ho, "company_means": co_ho, "fold_ipw_scores": f_ho}
            records_het.append(rec_he)
            records_homo.append(rec_ho)

            summary_rows.append({
                "combo_id": cid,
                "macro_policy": d_h1["macro_policy"],
                "h2_method": d_h1["h2_method"],
                "h3_transform": d_h1["h3_transform"],
                "cost_het": d_h1["cost_het"],
                "mean_dec3_het_feature": mean_dec3_he,
                "mean_dec3_het_vs_empty_homo": mean_dec3_vho,
                "mean_dec3_homo": mean_dec3_ho,
                "het_vs_homo_3v_paired": het_vs_homo_paired,
                "dec_by_view_het_feature": dec_by_v_he,
                "h1_tb_het_feature": d_h1["tb_het_feature"],
                "h1_tb_het_vs_empty_homo": d_h1["tb_het_vs_empty_homo"],
                "h1_tb_subgroup_het_feature": d_h1["subgroup_tb_het_feature"],
                "h12_tb_het_feature": d_h12["tb_het_feature"],
                "h12_tb_het_vs_empty_homo": d_h12["tb_het_vs_empty_homo"],
                "h12_tb_subgroup_het_feature": d_h12["subgroup_tb_het_feature"],
                "h1_acc_cal_tb_het": d_h1["acc_cal_tb_het"],
                "h12_acc_cal_tb_het": d_h12["acc_cal_tb_het"],
                "tb_r2l_max": base_rec["tb_r2l"],
                "tb_r2q_max": base_rec["tb_r2q"],
                "cs_r2l_max": base_rec["cs_r2l"],
                "cs_r2q_max": base_rec["cs_r2q"],
                "max_cond_within_tw": base_rec["max_cond_within_tw"],
                "max_lev": base_rec["max_lev"],
            })

        def _is_safe(r):
            return (r.get("tb_r2l") or 0.0) <= 0.0 and (r.get("max_cond_within_tw") or 0.0) < 1e6

        overall_het_audit = run_4method_selection_audit(records_het, dp, safe_filter=_is_safe)
        overall_homo_audit = run_4method_selection_audit(records_homo, dp, safe_filter=_is_safe)

        # Conditional D4a-ratio audits sliced cleanly per (macro_policy, h2_method) under het
        h3_by_macro_h2 = {}
        policies_present = sorted({r["macro_policy"] for r in records_het})
        h2s_present = sorted({r["h2_method"] for r in records_het})
        for mp_id in policies_present:
            for h2_id in h2s_present:
                sub = [r for r in records_het if r["macro_policy"] == mp_id and r["h2_method"] == h2_id]
                if len(sub) >= 2:
                    h3_by_macro_h2[f"{mp_id}__{h2_id}"] = run_4method_selection_audit(sub, dp, safe_filter=_is_safe)

        # Conditional D4b H2 audits sliced cleanly per (macro_policy, h3_transform) under het
        h2_by_macro_h3 = {}
        for mp_id in policies_present:
            for h3_id in SUITE9_RATIO_SMOOTHERS:
                sub = [r for r in records_het if r["macro_policy"] == mp_id and r["h3_transform"] == h3_id]
                if len(sub) >= 2:
                    h2_by_macro_h3[f"{mp_id}__{h3_id}"] = run_4method_selection_audit(sub, dp, safe_filter=_is_safe)

        # Conditional Macro policy audits sliced cleanly per (h2_method, h3_transform) under het
        macro_by_h2_h3 = {}
        for h2_id in h2s_present:
            for h3_id in SUITE9_RATIO_SMOOTHERS:
                sub = [r for r in records_het if r["h2_method"] == h2_id and r["h3_transform"] == h3_id]
                if len(sub) >= 2:
                    macro_by_h2_h3[f"{h2_id}__{h3_id}"] = run_4method_selection_audit(sub, dp, safe_filter=_is_safe)

        summary_rows.sort(key=lambda d: d["mean_dec3_het_feature"], reverse=True)
        out[panel_id] = {
            "status": "ok",
            "n_common_3v_companies": len(common_3v_cos),
            "overall_het_4method_audit": overall_het_audit,
            "overall_homo_4method_audit": overall_homo_audit,
            "h3_by_macro_h2_het": h3_by_macro_h2,
            "h2_by_macro_h3_het": h2_by_macro_h3,
            "macro_by_h2_h3_het": macro_by_h2_h3,
            "all_combinations_ranked_by_dec3_het_feature": summary_rows,
        }
    return out


def run_stage5_selective_smoothing_and_h2_confidence_diagnostics(
    *,
    data_dir,
    pipeline_dir,
    score_quadrants_arg="authorized",
    max_workers=5,
):
    """Executes Suite 9A & Suite 9B strictly on ledger-authorized open quadrants under locked Stage 5 settings. Pure given disk state."""
    np, sp_stats, _, _ = _require_scientific_stack()
    data_p = Path(data_dir).resolve()
    pipe_p = Path(pipeline_dir).resolve()
    locks_p = data_p / "processed" / "locks"
    aligned_p = data_p / "processed" / "aligned_base"

    ledger_auth = inspect_authorized_open_quadrants(locks_p / "opening_ledger.tsv")
    score_quadrants = parse_score_quadrants_arg(score_quadrants_arg, ledger_auth["authorized_open"])
    g4_doc = json.loads((pipe_p / "gate1_parameters_v4.json").read_text(encoding="utf-8"))
    s05_ov = g4_doc.get("decisions", {}).get("G1-03_frame_definition", {}).get("s05_feasible_pool_override")
    feasible_pool_overrides = s05_ov if isinstance(s05_ov, dict) else None

    loaded = _load_authorized_open_views_and_suite5(
        entity_master_path=locks_p / "entity_master_v1.tsv",
        tier1_path=aligned_p / "aligned_tier1_train.tsv",
        tier2_path=aligned_p / "aligned_tier2_train.tsv",
        score_quadrants=score_quadrants,
        authorized_open=ledger_auth["authorized_open"],
    )

    within_all = tuple(dict.fromkeys(
        tuple(c for c, _ in CONFIRMATORY_WITHIN_ECO_MACRO_COLS)
        + tuple(c for c, _ in EXPLORATORY_WITHIN_ECO_MACRO_COLS)
        + PANEL_A_EXT_WITHIN_MACRO_COLS
    ))
    global_all = tuple(dict.fromkeys(
        tuple(c for c, _ in CONFIRMATORY_GLOBAL_MACRO_COLS) + PANEL_A_EXT_GLOBAL_MACRO_COLS
    ))
    canonical_24 = build_canonical_24_family_specs()

    scored_out = {}
    for q_id in score_quadrants:
        cut_m = "2018-12" if q_id.endswith("_18") else "2022-12"
        m_series = load_precutoff_macro_series_by_economy(aligned_p / "macro_monthly_panel.tsv", cutoff_month=cut_m, columns=within_all)
        g_series = _load_global_month_series(aligned_p / "macro_monthly_panel.tsv", global_all, cutoff_month=cut_m)

        v3_keys = ("tier1", "h1", "h12")
        workers = max(1, min(int(max_workers), os.cpu_count() or 1))

        # Step A: Run Suite 9A across tier1, h1, h12 in parallel
        tasks_9a = [
            {
                "vkey": vk, "vrows": loaded["stored_views"][q_id][vk],
                "entity_master_rows": loaded["entity_master_rows"], "feasible_pool_overrides": feasible_pool_overrides,
                "macro_series": m_series, "global_series": g_series, "cutoff_month": cut_m,
            }
            for vk in v3_keys
        ]
        res_9a = {}
        if workers > 1:
            mp_ctx = multiprocessing.get_context("fork") if hasattr(os, "fork") else multiprocessing.get_context()
            with concurrent.futures.ProcessPoolExecutor(max_workers=min(workers, len(tasks_9a)), mp_context=mp_ctx) as pool:
                futs = {pool.submit(_evaluate_suite9a_view_worker, t): t["vkey"] for t in tasks_9a}
                for fut in concurrent.futures.as_completed(futs):
                    vk, d, dt = fut.result()
                    res_9a[vk] = d
                    print(f"[{q_id} {vk}] Suite 9A completed in {dt:.1f}s", flush=True)
        else:
            for t in tasks_9a:
                vk, d, _ = _evaluate_suite9a_view_worker(t)
                res_9a[vk] = d

        extrap_9a = _run_suite9a_per_macro_extrapolation(
            loaded["stored_views"][q_id]["h1"], loaded["stored_views"][q_id]["h12"],
            loaded["entity_master_rows"], feasible_pool_overrides, m_series, g_series, np, sp_stats,
        )
        agg_9a = _aggregate_suite9a_and_classify(res_9a, extrap_9a)
        sel_sets = agg_9a["selected_macro_sets_confirmatory"]

        # Step B: Run Suite 9B across Panel A, Panel A_ext, and Panel B x (tier1, h1, h12) in parallel!
        tasks_9b = [
            {
                "panel_id": pid, "vkey": vk, "vrows": loaded["stored_views"][q_id][vk],
                "entity_master_rows": loaded["entity_master_rows"], "feasible_pool_overrides": feasible_pool_overrides,
                "macro_series": m_series, "global_series": g_series, "cutoff_month": cut_m,
                "selective_tri_cols": sel_sets["macro_selective_tri_evidence"],
                "unsup_tail_cols": sel_sets["macro_rule_unsupervised_tail_gate"],
            }
            for pid in ("Panel_A", "Panel_A_ext", "Panel_B")
            for vk in v3_keys
        ]
        res_9b_raw = {"Panel_A": {}, "Panel_A_ext": {}, "Panel_B": {}}
        if workers > 1:
            mp_ctx = multiprocessing.get_context("fork") if hasattr(os, "fork") else multiprocessing.get_context()
            with concurrent.futures.ProcessPoolExecutor(max_workers=workers, mp_context=mp_ctx) as pool:
                futs = {pool.submit(_evaluate_suite9b_panel_view_worker, t): (t["panel_id"], t["vkey"]) for t in tasks_9b}
                for fut in concurrent.futures.as_completed(futs):
                    pid, vk, d, dt = fut.result()
                    res_9b_raw[pid][vk] = d
                    print(f"[{q_id} {pid} {vk}] Suite 9B completed in {dt:.1f}s", flush=True)
        else:
            for t in tasks_9b:
                pid, vk, d, _ = _evaluate_suite9b_panel_view_worker(t)
                res_9b_raw[pid][vk] = d

        agg_9b = _aggregate_suite9b_confidence(res_9b_raw)

        # Strip heavy temporary paired payloads before serialization
        for pid in res_9b_raw:
            for vk in v3_keys:
                vd = res_9b_raw[pid].get(vk, {})
                vd.pop("dp", None)
                for cd in vd.get("combinations", {}).values():
                    cd.pop("_paired_tb_he", None)
                    cd.pop("_paired_tb_ho", None)
                    cd.pop("_paired_cs_he", None)
                    cd.pop("_paired_cs_ho", None)

        scored_out[q_id] = {
            "cutoff_month": cut_m,
            "suite9a_selective_macro_smoothing": {
                "selected_macro_sets_confirmatory": sel_sets,
                "column_3v_summary": agg_9a["column_3v_summary"],
                "by_view": res_9a,
                "per_column_regime_extrapolation": extrap_9a,
            },
            "suite9b_in_context_h2_h3_h5_confidence": {
                "panels_3v_and_4method_audits": agg_9b,
                "panels_by_view": res_9b_raw,
            },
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
            "orthogonal_h36_1family_macro_screening_locked": True,
        },
        "canonical_24_family_specs": [
            {**sp, "columns": list(sp["columns"]), "sensitivity_columns": list(sp["sensitivity_columns"]), "log_columns": list(sp["log_columns"])}
            for sp in canonical_24
        ],
        "scored_authorized_quadrants": scored_out,
    }
    assert_no_private_identifiers(report)
    payload_str = json.dumps(report, indent=2, sort_keys=True)
    if HOME_LEAK_RE.search(payload_str) or "C:\\Users\\" in payload_str:
        raise LockViolationError("Personal home path leaked into Suite 9 diagnostics payload")
    return report


SUITE9C_MULTI_COL_ECONOMY_PAIRS = (
    ("private_household_credit", "confirmatory_m_primary", ("bis_credit_priv_gdp_adj_a", "bis_credit_gap_adj_a"), ()),
    ("home_yield_curve_stage4", "confirmatory_m_primary", ("home_10y_yield", "home_yield_curve"), ()),
    ("uncertainty_epu_gpr_stage4", "confirmatory_m_primary", ("gpr_home_country_index",), ("epu_global_index",)),
    ("credit_spreads_stage4", "confirmatory_m_primary", ("home_credit_spread", "wg_baa_aaa_spread"), ()),
    ("long_rates_yield_curve", "exploratory_n_lt_30", ("us_yield_curve_10y_3m", "us_10y_cmt_yield"), ()),
)


def _evaluate_coupled_pair_family_3v(
    *,
    family_id,
    d1_partition,
    within_cols,
    global_cols,
    views_by_key,
    entity_master_rows,
    feasible_pool_overrides,
    macro_series,
    global_series,
    cutoff_month,
    np,
    sp_stats,
):
    """Evaluates all 4 robust_softsign states (`both_unsmoothed`, `only_<c0>_smoothed`, `only_<c1>_smoothed`, `both_smoothed`) on one 2-column economy family across `tier1`, `h1`, and `h12` under `W5_2004 + het`. Pure function."""
    all_cols = tuple(global_cols) + tuple(within_cols) if family_id == "uncertainty_epu_gpr_stage4" else tuple(within_cols) + tuple(global_cols)
    if len(all_cols) != 2:
        raise ValueError(f"Expected 2-column family pair for {family_id!r}, got {all_cols!r}")
    c0, c1 = all_cols
    configs = (
        ("both_unsmoothed", frozenset()),
        (f"only_{c0}_smoothed", frozenset((c0,))),
        (f"only_{c1}_smoothed", frozenset((c1,))),
        ("both_smoothed", frozenset((c0, c1))),
    )
    v3_keys = ("tier1", "h1", "h12")
    cut_int = _month_to_int(cutoff_month)

    by_cfg = {
        cname: {
            "smoothed_columns": sorted(sm_set),
            "per_view": {},
            "dec_he": [],
            "dec_vho": [],
            "tb_he": [],
            "dec_ho": [],
            "mmae": [],
            "wmae": [],
            "cal95": [],
            "cond_tw": [],
            "cond_us": [],
            "tb_r2l": [],
            "cs_r2l": [],
            "co_tb": [],
            "f_tb": [],
        }
        for cname, sm_set in configs
    }
    view_counts = {}
    dp_by_view = {}

    for vk in v3_keys:
        tier = "tier1" if vk == "tier1" else "tier2"
        horizon_months = 0 if vk == "tier1" else int(vk[1:])
        vrows = [r for r in views_by_key[vk] if all(_parse_float_opt(r.get(c)) is not None for c in all_cols)]
        ctx = _precompute_view_cv_context(
            vrows, entity_master_rows, feasible_pool_overrides, {},
            tier=tier, horizon_months=horizon_months, macro_cols=(),
            raw_cols=all_cols + ("lag1_w_gap", "real_2025_usd_mcap_fx"), np=np,
        )
        if ctx.get("status") != "ok":
            return {"status": ctx.get("status", "failed"), "family_id": family_id, "failed_view": vk}
        _attach_scale_cov_and_empty_het(ctx, np=np, sp_stats=sp_stats)
        rows = ctx["rows"]
        parsed = ctx["parsed_cols"]
        dp_by_view[vk] = ctx["dp"]
        view_counts[vk] = {"n_rows": ctx["n_rows"], "n_companies": ctx["n_companies"]}

        base_mats = {}
        ir_cache = {}
        for sp_name in ("cs", "tb"):
            sp_prep = ctx["splits"][sp_name]
            if sp_prep["status"] != "ok":
                continue
            ir_cache[sp_name] = {}
            base_mats[sp_name] = []
            for f_i, fp in enumerate(sp_prep["folds"]):
                tr_i, te_i = fp["tr_idxs"], fp["te_idxs"]
                tr_r, te_r = [rows[int(i)] for i in tr_i], [rows[int(i)] for i in te_i]
                ir_cache[sp_name][f_i] = precompute_inner_ridge_target_cache(
                    ctx["m_arr"][tr_i], ctx["w_arr"][tr_i], tr_r, sp_name, horizon_months, np=np,
                )
                if sp_name == "cs":
                    ex_min, ex_max, ex_set = None, None, None
                    wp = _prepare_fixed_and_causal_window_stats(macro_series, within_cols, cutoff_month=cutoff_month) if within_cols else {}
                elif tier == "tier1":
                    ex_min, ex_max = None, None
                    ex_set = {int(_month_to_int(_row_month_str(rows[int(i)]))) for i in te_i}
                    wp = _prepare_fixed_and_causal_window_stats(macro_series, within_cols, cutoff_month=cutoff_month, exclude_month_ints=ex_set) if within_cols else {}
                else:
                    ex_min = int(np.min([_month_to_int(_row_month_str(rows[int(i)])) for i in te_i]))
                    ex_max = int(np.max([_month_to_int(str(rows[int(i)].get("sell_month") or "")) for i in te_i]))
                    ex_set = None
                    wp = _prepare_fixed_and_causal_window_stats(macro_series, within_cols, cutoff_month=cutoff_month, exclude_min_int=ex_min, exclude_max_int=ex_max) if within_cols else {}

                col_tr_map, col_te_map = {}, {}
                if within_cols:
                    xw_tr, xw_te = _build_macro_matrix_from_window_cache(ctx, within_cols, wp, LOCKED_WINDOW, tr_i, te_i, np, sp_stats)
                    if xw_tr is None:
                        return {"status": "missing_within_eco_z", "family_id": family_id, "failed_view": vk}
                    for j, wc in enumerate(within_cols):
                        col_tr_map[wc] = xw_tr[:, j]
                        col_te_map[wc] = xw_te[:, j]
                for gc in global_cols:
                    gz_tr, gz_te = _compute_global_w5_z_pair(
                        global_series[gc], parsed[gc][tr_i], parsed[gc][te_i],
                        cutoff_int=cut_int, exclude_min_int=ex_min, exclude_max_int=ex_max, exclude_set=ex_set, np=np,
                    )
                    if gz_tr is None:
                        return {"status": "missing_global_z", "family_id": family_id, "failed_view": vk}
                    col_tr_map[gc] = gz_tr
                    col_te_map[gc] = gz_te

                M_tr = np.column_stack([col_tr_map[c] for c in all_cols])
                M_te = np.column_stack([col_te_map[c] for c in all_cols])
                sm_tr, sm_te = M_tr.copy(), M_te.copy()
                for j in range(len(all_cols)):
                    sr = apply_extended_hazard3_transform("robust_softsign", M_tr[:, j], M_te[:, j], tr_r, te_r, np, sp_stats)
                    if sr.get("status") != "ok":
                        return {"status": f"smooth_{sr.get('status')}", "family_id": family_id, "failed_view": vk}
                    sm_tr[:, j] = sr["X_tr"][:, 0]
                    sm_te[:, j] = sr["X_te"][:, 0]
                base_mats[sp_name].append((M_tr, M_te, sm_tr, sm_te))

        for cname, sm_set in configs:
            sp_res = {}
            for sp_name in ("cs", "tb"):
                if sp_name not in base_mats:
                    continue
                f_mats = []
                for M_tr, M_te, sm_tr, sm_te in base_mats[sp_name]:
                    A_tr, A_te = M_tr.copy(), M_te.copy()
                    for j, col in enumerate(all_cols):
                        if col in sm_set:
                            A_tr[:, j] = sm_tr[:, j]
                            A_te[:, j] = sm_te[:, j]
                    f_mats.append((A_tr, A_te))
                ev = _evaluate_folds_both_scales(
                    ctx, sp_name, f_mats, horizon_months=horizon_months, use_inner_cv_ridge=True,
                    inner_fold_cache=ir_cache[sp_name], compute_probes=True, np=np, sp_stats=sp_stats,
                )
                if ev.get("status") != "ok":
                    return {"status": ev.get("status", "eval_failed"), "family_id": family_id, "failed_view": vk, "config": cname}
                sp_res[sp_name] = ev

            if "tb" not in sp_res or "cs" not in sp_res:
                return {"status": "incomplete_splits", "family_id": family_id, "failed_view": vk, "config": cname}
            cs_s, tb_s = sp_res["cs"], sp_res["tb"]
            b = by_cfg[cname]
            dec_he = min(cs_s["het_feature_gain_ipw"], tb_s["het_feature_gain_ipw"])
            dec_vho = min(cs_s["het_vs_empty_homo_gain_ipw"], tb_s["het_vs_empty_homo_gain_ipw"])
            dec_ho = min(cs_s["homo_gain_ipw"], tb_s["homo_gain_ipw"])
            ac = tb_s["acc_cal_het"]
            b["per_view"][vk] = {
                "dec_het_feature": float(dec_he),
                "dec_het_vs_empty_homo": float(dec_vho),
                "tb_het_feature": float(tb_s["het_feature_gain_ipw"]),
                "cs_het_feature": float(cs_s["het_feature_gain_ipw"]),
                "dec_homo": float(dec_ho),
                "m_mae_pp": float(ac["m_mae_pp"]),
                "w_mae_pp": float(ac["w_mae_pp"]),
                "cal_err_95": (float(ac["cal_err_95"]) if ac.get("cal_err_95") is not None else None),
            }
            b["dec_he"].append(float(dec_he))
            b["dec_vho"].append(float(dec_vho))
            b["tb_he"].append(float(tb_s["het_feature_gain_ipw"]))
            b["dec_ho"].append(float(dec_ho))
            b["mmae"].append(float(ac["m_mae_pp"]))
            b["wmae"].append(float(ac["w_mae_pp"]))
            if ac.get("cal_err_95") is not None:
                b["cal95"].append(float(ac["cal_err_95"]))
            for s_d in (cs_s, tb_s):
                if s_d.get("max_cond_within_tw") is not None:
                    b["cond_tw"].append(float(s_d["max_cond_within_tw"]))
                if s_d.get("max_cond_within_us") is not None:
                    b["cond_us"].append(float(s_d["max_cond_within_us"]))
            b["tb_r2l"].append(float(tb_s.get("mean_r2_is_tw_linear") or 0.0))
            b["cs_r2l"].append(float(cs_s.get("mean_r2_is_tw_linear") or 0.0))
            b["co_tb"].append(tb_s["paired_het"]["company_means"])
            b["f_tb"].append(tb_s["paired_het"]["fold_ipw_scores"])

    dp_ref = dp_by_view.get("h1") or dp_by_view.get("tier1") or dp_by_view.get("h12") or {}
    ref_co_by_v = by_cfg["both_unsmoothed"]["co_tb"]
    common_3v_cos = sorted(set(dp_ref).intersection(*(set(co_v) for co_v in ref_co_by_v)))

    pooled_by_cfg = {}
    for cname, _ in configs:
        b = by_cfg[cname]
        c_pool = {c: math.fsum(co_v[c] for co_v in b["co_tb"]) / len(b["co_tb"]) for c in common_3v_cos}
        f_list = b["f_tb"]
        if len(f_list) >= 2 and all(len(fv) == len(f_list[0]) for fv in f_list) and len(f_list[0]) >= 2:
            f_pool = [math.fsum(fv[k] for fv in f_list) / len(f_list) for k in range(len(f_list[0]))]
        else:
            f_pool = None
        pooled_by_cfg[cname] = (c_pool, f_pool)

    c_ref, f_ref = pooled_by_cfg["both_unsmoothed"]
    configs_out = {}
    for cname, _ in configs:
        b = by_cfg[cname]
        c_cand, f_cand = pooled_by_cfg[cname]
        vs_un = compute_paired_comparison_with_confidence(c_cand, c_ref, f_cand, f_ref, dp_ref)
        configs_out[cname] = {
            "smoothed_columns": b["smoothed_columns"],
            "n_common_3v_companies": len(common_3v_cos),
            "dec3_het_feature": math.fsum(b["dec_he"]) / len(b["dec_he"]),
            "dec3_het_vs_empty_homo": math.fsum(b["dec_vho"]) / len(b["dec_vho"]),
            "tb3_het_feature": math.fsum(b["tb_he"]) / len(b["tb_he"]),
            "dec3_homo": math.fsum(b["dec_ho"]) / len(b["dec_ho"]),
            "mean_m_mae_pp": math.fsum(b["mmae"]) / len(b["mmae"]),
            "mean_w_mae_pp": math.fsum(b["wmae"]) / len(b["wmae"]),
            "mean_cal_err_95": (math.fsum(b["cal95"]) / len(b["cal95"])) if b["cal95"] else None,
            "max_cond_within_tw": max(b["cond_tw"]) if b["cond_tw"] else None,
            "max_cond_within_us": max(b["cond_us"]) if b["cond_us"] else None,
            "tb_r2l_max": max(b["tb_r2l"]) if b["tb_r2l"] else None,
            "cs_r2l_max": max(b["cs_r2l"]) if b["cs_r2l"] else None,
            "per_view": b["per_view"],
            "vs_both_unsmoothed": vs_un,
        }

    return {
        "status": "ok",
        "family_id": family_id,
        "d1_partition": d1_partition,
        "columns": list(all_cols),
        "within_economy_columns": list(within_cols),
        "global_columns": list(global_cols),
        "n_common_3v_companies": len(common_3v_cos),
        "view_counts": view_counts,
        "configs": configs_out,
    }


def run_suite9c_coupled_pair_smoothing_audit(*, data_dir, pipeline_dir, score_quadrants_arg="authorized"):
    """Executes Suite 9C coupled-pair smoothing reconciliation audit across the 5 multi-column economy families strictly on authorized open quadrants. Pure given disk state."""
    np, sp_stats, _, _ = _require_scientific_stack()
    data_p = Path(data_dir).resolve()
    pipe_p = Path(pipeline_dir).resolve()
    locks_p = data_p / "processed" / "locks"
    aligned_p = data_p / "processed" / "aligned_base"

    ledger_auth = inspect_authorized_open_quadrants(locks_p / "opening_ledger.tsv")
    score_quadrants = parse_score_quadrants_arg(score_quadrants_arg, ledger_auth["authorized_open"])
    g4_doc = json.loads((pipe_p / "gate1_parameters_v4.json").read_text(encoding="utf-8"))
    s05_ov = g4_doc.get("decisions", {}).get("G1-03_frame_definition", {}).get("s05_feasible_pool_override")
    feasible_pool_overrides = s05_ov if isinstance(s05_ov, dict) else None

    loaded = _load_authorized_open_views_and_suite5(
        entity_master_path=locks_p / "entity_master_v1.tsv",
        tier1_path=aligned_p / "aligned_tier1_train.tsv",
        tier2_path=aligned_p / "aligned_tier2_train.tsv",
        score_quadrants=score_quadrants,
        authorized_open=ledger_auth["authorized_open"],
    )

    within_all = tuple(dict.fromkeys(c for _, _, wcols, _ in SUITE9C_MULTI_COL_ECONOMY_PAIRS for c in wcols))
    global_all = tuple(dict.fromkeys(c for _, _, _, gcols in SUITE9C_MULTI_COL_ECONOMY_PAIRS for c in gcols))

    scored_out = {}
    for q_id in score_quadrants:
        cut_m = "2018-12" if q_id.endswith("_18") else "2022-12"
        m_series = load_precutoff_macro_series_by_economy(aligned_p / "macro_monthly_panel.tsv", cutoff_month=cut_m, columns=within_all)
        g_series = _load_global_month_series(aligned_p / "macro_monthly_panel.tsv", global_all, cutoff_month=cut_m)
        fam_out = {}
        for fam_id, d1_part, wcols, gcols in SUITE9C_MULTI_COL_ECONOMY_PAIRS:
            fam_out[fam_id] = _evaluate_coupled_pair_family_3v(
                family_id=fam_id,
                d1_partition=d1_part,
                within_cols=wcols,
                global_cols=gcols,
                views_by_key=loaded["stored_views"][q_id],
                entity_master_rows=loaded["entity_master_rows"],
                feasible_pool_overrides=feasible_pool_overrides,
                macro_series=m_series,
                global_series=g_series,
                cutoff_month=cut_m,
                np=np,
                sp_stats=sp_stats,
            )
        scored_out[q_id] = {"cutoff_month": cut_m, "families": fam_out}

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
            "orthogonal_h36_1family_macro_screening_locked": True,
        },
        "scored_authorized_quadrants": scored_out,
    }
    assert_no_private_identifiers(report)
    payload_str = json.dumps(report, indent=2, sort_keys=True)
    if HOME_LEAK_RE.search(payload_str) or "C:\\Users\\" in payload_str:
        raise LockViolationError("Personal home path leaked into Suite 9C coupled-pair diagnostics payload")
    return report


def _print_suite9c_compact_summary(report):
    """Prints a concise aggregate-only Suite 9C summary to stdout (zero prices, tickers, or entity_ids). Pure printer."""
    sb = report["scope_boundaries_enforced"]
    print(
        f"Stage5 Suite 9C Coupled-Pair Audit: scored={sb['scored_open_quadrants']}, "
        f"locked_test_rows_read={sb['locked_test_rows_read']}, post_2018_value_rows_stored={sb['post_2018_value_rows_stored']}"
    )
    for q_id, q_doc in report["scored_authorized_quadrants"].items():
        for fid, fdoc in q_doc["families"].items():
            if fdoc.get("status") != "ok":
                print(f"  [{q_id} {fid}] status={fdoc.get('status')}")
                continue
            print(f"  [{q_id} {fid}] ({', '.join(fdoc['columns'])}, common_3v_cos={fdoc['n_common_3v_companies']}):")
            for cname, cfg in fdoc["configs"].items():
                vs = cfg["vs_both_unsmoothed"]
                p_pct = (vs["one_sided_conf_gt0"] or 0.5) * 100.0
                cal = cfg["mean_cal_err_95"]
                cal_s = f"{cal:.5f}" if cal is not None else "None"
                print(
                    f"    {cname:36s} dec3={cfg['dec3_het_feature']:+.5f} tb3={cfg['tb3_het_feature']:+.5f} "
                    f"d_vs_un={vs['delta_ipw']:+.5f} z={vs['z_stat']:+.2f} P={p_pct:5.1f}% "
                    f"mMAE={cfg['mean_m_mae_pp']:.4f} wMAE={cfg['mean_w_mae_pp']:.4f} cal={cal_s}"
                )


def _print_compact_summary(report):
    """Prints a concise aggregate-only summary to stdout (zero prices, tickers, or entity_ids). Pure printer."""
    sb = report["scope_boundaries_enforced"]
    print(
        f"Stage5 Suite 9A-9B Diagnostics: scored={sb['scored_open_quadrants']}, "
        f"locked_test_rows_read={sb['locked_test_rows_read']}, post_2018_value_rows_stored={sb['post_2018_value_rows_stored']}"
    )
    for q_id, q_doc in report["scored_authorized_quadrants"].items():
        s9a = q_doc["suite9a_selective_macro_smoothing"]["selected_macro_sets_confirmatory"]
        print(f"  [{q_id}] Tri-evidence macro smoothing cols ({len(s9a['macro_selective_tri_evidence'])}): {s9a['macro_selective_tri_evidence']}")
        print(f"  [{q_id}] Unsupervised tail-gate macro cols ({len(s9a['macro_rule_unsupervised_tail_gate'])}): {s9a['macro_rule_unsupervised_tail_gate']}")
        for pid, pdoc in q_doc["suite9b_in_context_h2_h3_h5_confidence"]["panels_3v_and_4method_audits"].items():
            if pdoc.get("status") != "ok":
                continue
            ov = pdoc["overall_het_4method_audit"]
            print(
                f"  [{q_id} {pid}] het 4-method winners: M1={ov['M1_plain_argmax_winner']}, "
                f"M2={ov['M2_g1_19_50pct_winner']}, M3={ov['M3_safety_gated_g1_19_winner']}, "
                f"M3_best={ov['M3_safety_gated_strictly_highest']}, M4_minimax={ov['M4_minimax_regret_safe_winner']}"
            )


def main(argv=None):
    """CLI entrypoint running Suite 9A-9B (or --pair-audit-only Suite 9C) under locked Stage 5 settings and emitting JSON output."""
    parser = argparse.ArgumentParser(description="Run Stage 5 selective macro smoothing & H2/H3/H5 confidence diagnostics (Suites 9A-9C).")
    parser.add_argument("--data-dir", default="", help="Optional Data Downloads/Pipeline data override.")
    parser.add_argument("--pipeline-dir", default="", help="Optional Data pipeline directory override.")
    parser.add_argument("--out", "--output", "--output-json", dest="output_json", default="", help="Output JSON path.")
    parser.add_argument("--score-quadrants", default="authorized", help="Quadrants to score ('authorized' default, or comma-separated authorized quadrant IDs).")
    parser.add_argument("--max-workers", type=int, default=5, help="Bounded worker process count.")
    parser.add_argument("--pair-audit-only", action="store_true", help="Run Suite 9C coupled-pair smoothing reconciliation audit only.")
    args = parser.parse_args(argv)

    repo_root = find_repo_root(Path(__file__).resolve())
    paths = build_project_paths(repo_root)
    data_dir = Path(args.data_dir).resolve() if args.data_dir else paths["pipeline_data_dir"]
    pipeline_dir = Path(args.pipeline_dir).resolve() if args.pipeline_dir else paths["pipeline_dir"]
    if args.pair_audit_only:
        out_path = Path(args.output_json).resolve() if args.output_json else (data_dir / "processed" / "diagnostics" / "stage5_coupled_pair_smoothing_audit.json")
        report = run_suite9c_coupled_pair_smoothing_audit(
            data_dir=data_dir,
            pipeline_dir=pipeline_dir,
            score_quadrants_arg=args.score_quadrants,
        )
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        _print_suite9c_compact_summary(report)
        return 0

    out_path = Path(args.output_json).resolve() if args.output_json else (data_dir / "processed" / "diagnostics" / "stage5_selective_smoothing_and_h2_confidence_diagnostics.json")

    report = run_stage5_selective_smoothing_and_h2_confidence_diagnostics(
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
