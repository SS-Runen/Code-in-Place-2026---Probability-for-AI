"""Reusable lock-compliant Stage 5 dual-CV cross-hazard interaction benchmark suite (Hazards #1-#5 with Hazard #6 scope tracking) across authorized open quadrants (Tier 1 + h={1,12,36,60}) with zero locked-test or closed-window leakage.

Written on 2026-12-17 implementing Version 4 anti-leakage rules and Agent_Governance_and_Quality_Gates.md (`G1-17`, `§3.5` Entry `252`, Hazards #1-#6). Evaluates single-hazard dual CV (`Suite 6A`), pairwise interaction deltas (`Suite 6B`), full-stack factorial combinations + domain-split macro hybrids on common cross-market TW+US Panel A (`Suite 6C`), and US SEC deep heavy-tail Panel B exploratory checks (`Suite 6D`) strictly on open quadrants authorized in `opening_ledger.tsv`.
"""
import argparse
import concurrent.futures
import csv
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
    compute_ipw_company_mean_score,
    compute_realized_stratum_ipw_weights,
)
from core.stage5_hazard_mitigation_diagnostics import (
    HOME_LEAK_RE,
    LOCKED_TEST_QUADRANTS,
    MAX_MACRO_ROWS,
    OPEN_QUADRANTS_ALL,
    VIEW_KEYS,
    _load_authorized_open_views_and_suite5,
    _parse_float_opt,
    apply_hazard3_transform,
    inspect_authorized_open_quadrants,
    parse_score_quadrants_arg,
)
from stages.stage3_evaluate import (
    _estimate_fold_student_t_df,
    _month_to_int,
    build_company_split_folds,
    build_purged_time_block_folds,
    fit_hurdle_lognormal_joint,
    score_hurdle_lognormal_joint,
)

INTERACTION_H3_TRANSFORMS = (
    "raw_z",
    "winsor_p01_p99",
    "robust_sigmoid",
    "robust_softsign",
    "robust_arctan",
    "robust_asinh",
    "yeo_johnson_softsign",
    "within_month_rank",
)
INTERACTION_H2_METHODS = (
    "piecewise_centered",
    "symmetric_censored",
    "covariate_imputed",
    "naive_tw_flag_imp0",
)
PANEL_A_H1_MACRO_COLS = (
    "imf_gov_debt_gdp",
    "imf_current_account_gdp",
    "gpr_home_country_index",
    "home_cb_balance_sheet_12m_pct",
)
PANEL_A_HEAVY_MACRO_COLS = (
    "home_cb_balance_sheet_12m_pct",
    "gpr_home_country_index",
)
PANEL_A_H4_YIELD_COLS_2 = ("home_10y_yield", "home_yield_curve")
PANEL_A_H4_YIELD_COLS_3 = ("home_short_rate", "home_10y_yield", "home_yield_curve")
PANEL_A_H3_RATIO_COLS = ("book_to_market", "trailing_12m_div_yield")

SUITE6A_HAZARD3_COLS = (
    ("operating_margin", "company_ratio_us_sec"),
    ("roe", "company_ratio_us_sec"),
    ("gross_profitability", "company_ratio_us_sec"),
    ("trailing_12m_div_yield", "company_ratio_tw_us"),
    ("earnings_yield", "company_ratio_tw_us"),
    ("book_to_market", "company_ratio_tw_us"),
    ("home_cb_balance_sheet_12m_pct", "cross_market_tw_us"),
    ("home_short_rate", "cross_market_tw_us"),
    ("us_fed_assets_12m_pct", "us_only_scope"),
)

PANEL_B_US_SEC_RATIO_COLS = (
    "operating_margin",
    "roe",
    "gross_profitability",
    "book_to_market",
    "trailing_12m_div_yield",
)
PANEL_B_H2_METHODS = ("piecewise_centered", "symmetric_censored", "full_continuous")
DOMAIN_SPLIT_MACRO_SMOOTHER_OPTIONS = (
    "robust_softsign",
    "robust_arctan",
    "robust_asinh",
    "yeo_johnson_softsign",
)
DOMAIN_SPLIT_H2_OPTIONS = ("piecewise_centered", "symmetric_censored", "covariate_imputed")
COV_COLS = (
    "real_2025_usd_mcap_fx",
    "book_to_market",
    "trailing_12m_div_yield",
    "lag1_w_gap",
    "lag1_m_direction",
)


def load_precutoff_macro_series_by_economy(macro_path, *, cutoff_month="2018-12", columns=()):
    """Loads pre-cutoff monthly macro time series per `economy_iso2` cleanly for block-purged CV stats. Pure given file state."""
    cm = str(cutoff_month)
    cols = tuple(columns)
    series_by_eco = {}
    with open(macro_path, encoding="utf-8", newline="") as fh:
        for idx, row in enumerate(csv.DictReader(fh, delimiter="\t"), start=1):
            if idx > MAX_MACRO_ROWS:
                raise RuntimeError(f"macro_monthly_panel exceeded MAX_MACRO_ROWS={MAX_MACRO_ROWS}")
            m_str = str(row.get("month") or "").strip()
            if not m_str or m_str > cm:
                continue
            iso = str(row.get("economy_iso2") or "").strip()
            if not iso:
                continue
            m_int = _month_to_int(m_str)
            eco_map = series_by_eco.setdefault(iso, {c: [] for c in cols})
            for c in cols:
                v = _parse_float_opt(row.get(c))
                if v is not None:
                    eco_map[c].append((m_int, v))
    return series_by_eco


def compute_purged_macro_stats(
    macro_series_by_eco,
    *,
    exclude_min_int=None,
    exclude_max_int=None,
    exclude_month_ints=None,
):
    """Computes per-economy `(mean, sd, n_months)` excluding held-out CV block months so time-block stats never leak. Pure function."""
    ex_set = set(exclude_month_ints) if exclude_month_ints is not None else None
    has_range = exclude_min_int is not None and exclude_max_int is not None
    lo = int(exclude_min_int) if has_range else 0
    hi = int(exclude_max_int) if has_range else -1

    out = {}
    for iso in sorted(macro_series_by_eco):
        eco_out = {}
        for col, pairs in macro_series_by_eco[iso].items():
            s = 0.0
            q = 0.0
            n = 0
            for m_int, val in pairs:
                if has_range and lo <= m_int <= hi:
                    continue
                if ex_set is not None and m_int in ex_set:
                    continue
                s += val
                q += val * val
                n += 1
            if n < 2:
                continue
            mu = s / n
            var = max(0.0, (q / n) - (mu * mu))
            sd = math.sqrt(var)
            if sd > 1e-12:
                eco_out[col] = {"mean": mu, "sd": sd, "n_months": n}
        out[iso] = eco_out
    return out


def _collinearity_for_slice(M, np):
    """Computes `(cond, max_vif, n_active_cols, n_constant_cols)` on active non-constant columns of `M`. Pure function."""
    if M.ndim != 2 or M.shape[0] < 3 or M.shape[1] == 0:
        return {"cond": None, "max_vif": None, "n_active_cols": 0, "n_constant_cols": 0}
    stds = np.std(M, axis=0)
    active = stds > 1e-12
    n_const = int(np.sum(~active))
    M_act = M[:, active]
    p_act = int(M_act.shape[1])
    if p_act == 0:
        return {"cond": None, "max_vif": None, "n_active_cols": 0, "n_constant_cols": n_const}
    if p_act == 1:
        return {"cond": 1.0, "max_vif": 1.0, "n_active_cols": 1, "n_constant_cols": n_const}

    Z = (M_act - np.mean(M_act, axis=0)) / np.std(M_act, axis=0)
    corr = (Z.T @ Z) / float(M_act.shape[0])
    corr = 0.5 * (corr + corr.T)
    eigs = np.linalg.eigvalsh(corr)
    max_eig = float(np.max(eigs))
    min_eig = float(np.min(eigs))
    if max_eig <= 1e-12 or min_eig <= 1e-16:
        cond_val = 1e12
        max_vif = 1e12
    else:
        ratio = max_eig / min_eig
        cond_val = min(1e12, math.sqrt(max(1.0, ratio)))
        if min_eig <= 1e-12 or cond_val >= 1e6:
            max_vif = 1e12
        else:
            inv_c = np.linalg.inv(corr)
            max_vif = min(1e12, float(np.max(np.diag(inv_c))))
    return {
        "cond": float(cond_val),
        "max_vif": float(max_vif),
        "n_active_cols": p_act,
        "n_constant_cols": n_const,
    }


def compute_matrix_collinearity_diagnostics(X_tr, is_tw_tr, np):
    """Evaluates pooled, within-TW, and within-US condition numbers and max VIF to expose within-economy singularities. Pure function."""
    pooled = _collinearity_for_slice(X_tr, np)
    tw_mask = is_tw_tr > 0.5
    us_mask = is_tw_tr < 0.5
    within_tw = _collinearity_for_slice(X_tr[tw_mask], np) if int(np.sum(tw_mask)) >= 5 else None
    within_us = _collinearity_for_slice(X_tr[us_mask], np) if int(np.sum(us_mask)) >= 5 else None
    return {
        "cond_pooled": pooled["cond"],
        "max_vif_pooled": pooled["max_vif"],
        "cond_within_tw": (within_tw["cond"] if within_tw is not None else None),
        "max_vif_within_tw": (within_tw["max_vif"] if within_tw is not None else None),
        "cond_within_us": (within_us["cond"] if within_us is not None else None),
        "max_vif_within_us": (within_us["max_vif"] if within_us is not None else None),
    }


def compute_exchange_leakage_probes(X_tr, is_tw_tr, X_te, is_tw_te, np):
    """Measures linear and degree-2 quadratic predictability of `is_TW` from a feature matrix to catch stealth exchange leakage. Pure function."""
    y_tr = np.asarray(is_tw_tr, dtype=np.float64).ravel()
    y_te = np.asarray(is_tw_te, dtype=np.float64).ravel()
    var_y_te = float(np.var(y_te))
    if X_tr.ndim != 2 or X_tr.shape[1] == 0 or float(np.var(y_tr)) <= 1e-12 or var_y_te <= 1e-12:
        return {
            "status": "single_exchange_panel",
            "max_abs_r_col_is_tw": None,
            "r2_is_tw_linear": None,
            "r2_is_tw_quadratic": None,
        }

    mu_x = np.mean(X_tr, axis=0)
    sd_x = np.std(X_tr, axis=0)
    sd_safe = np.where(sd_x > 1e-12, sd_x, 1.0)
    Z_tr = (X_tr - mu_x) / sd_safe
    Z_te = (X_te - mu_x) / sd_safe

    y_c = y_tr - float(np.mean(y_tr))
    y_norm = math.sqrt(float(np.sum(y_c * y_c)))
    max_abs_r = 0.0
    for j in range(Z_tr.shape[1]):
        if sd_x[j] <= 1e-12:
            continue
        col_c = Z_tr[:, j]
        denom = math.sqrt(float(np.sum(col_c * col_c))) * y_norm
        if denom > 1e-12:
            r_j = abs(float(np.dot(col_c, y_c)) / denom)
            if r_j > max_abs_r:
                max_abs_r = r_j

    def _fit_eval_ridge_r2(F_tr, F_te, lam):
        n_tr_rows, k_f = F_tr.shape
        n_te_rows = F_te.shape[0]
        A_tr = np.column_stack([np.ones(n_tr_rows, dtype=np.float64), F_tr])
        A_te = np.column_stack([np.ones(n_te_rows, dtype=np.float64), F_te])
        reg = np.zeros((k_f + 1, k_f + 1), dtype=np.float64)
        reg[1:, 1:] = lam * np.eye(k_f, dtype=np.float64)
        beta = np.linalg.solve((A_tr.T @ A_tr) + reg, A_tr.T @ y_tr)
        pred_te = A_te @ beta
        mse = float(np.mean((y_te - pred_te) ** 2))
        r2 = 1.0 - (mse / var_y_te)
        return float(max(-1.0, min(1.0, r2)))

    r2_lin = _fit_eval_ridge_r2(Z_tr, Z_te, lam=1e-2)

    p = Z_tr.shape[1]
    if 2 <= p <= 16:
        iu, ju = np.triu_indices(p)
        n_q = int(iu.size)
        n_tr_rows = int(Z_tr.shape[0])
        n_te_rows = int(Z_te.shape[0])
        F2_tr = np.empty((n_tr_rows, p + n_q), dtype=np.float64)
        F2_te = np.empty((n_te_rows, p + n_q), dtype=np.float64)
        F2_tr[:, :p] = Z_tr
        F2_te[:, :p] = Z_te
        np.multiply(Z_tr[:, iu], Z_tr[:, ju], out=F2_tr[:, p:])
        np.multiply(Z_te[:, iu], Z_te[:, ju], out=F2_te[:, p:])
        q_mu = np.mean(F2_tr, axis=0)
        q_sd = np.std(F2_tr, axis=0)
        q_sd = np.where(q_sd > 1e-12, q_sd, 1.0)
        F2_tr -= q_mu
        F2_tr /= q_sd
        F2_te -= q_mu
        F2_te /= q_sd
        r2_quad = _fit_eval_ridge_r2(F2_tr, F2_te, lam=1e-1)
    else:
        r2_quad = r2_lin

    return {
        "status": "ok",
        "max_abs_r_col_is_tw": float(max_abs_r),
        "r2_is_tw_linear": float(r2_lin),
        "r2_is_tw_quadratic": float(r2_quad),
    }


def compute_outlier_preservation_metrics(v_tr, v_te, pre_tr, pre_te, tr_rows, te_rows, np, sp_stats):
    """Measures outlier leverage bounding, distinct extreme tail preservation beyond `[p01, p99]`, and cross-month level retention. Pure function."""
    v_tr_a = np.asarray(v_tr, dtype=np.float64).ravel()
    v_te_a = np.asarray(v_te, dtype=np.float64).ravel()
    p_tr_a = np.asarray(pre_tr, dtype=np.float64).ravel()
    p_te_a = np.asarray(pre_te, dtype=np.float64).ravel()

    mu_p = float(np.mean(p_tr_a))
    sd_p = float(np.std(p_tr_a))
    sd_p = sd_p if sd_p > 1e-12 else 1.0
    z_te = (p_te_a - mu_p) / sd_p
    sum_sq = float(np.sum(z_te * z_te))
    max_lev_share = float(np.max(z_te * z_te) / sum_sq) if (len(z_te) > 0 and sum_sq > 1e-12) else 0.0

    q01 = float(np.quantile(v_tr_a, 0.01))
    q99 = float(np.quantile(v_tr_a, 0.99))
    tail_hi_mask = v_te_a > q99
    tail_lo_mask = v_te_a < q01
    tail_mask = tail_hi_mask | tail_lo_mask
    n_tail_rows = int(np.sum(tail_mask))
    if n_tail_rows >= 2:
        n_raw_tail_uniq = int(np.unique(v_te_a[tail_mask]).size)
        n_pre_tail_uniq = int(np.unique(p_te_a[tail_mask]).size)
        tail_distinct_ratio = (
            float(n_pre_tail_uniq / n_raw_tail_uniq)
            if n_raw_tail_uniq >= 2
            else None
        )
        if tail_distinct_ratio is not None and n_pre_tail_uniq <= 1 and n_raw_tail_uniq >= 2:
            tail_distinct_ratio = 0.0
    else:
        tail_distinct_ratio = None

    by_ym_raw = {}
    by_ym_pre = {}
    for i, rr in enumerate(te_rows):
        ym = str(rr.get("buy_month") or rr.get("month") or "")
        by_ym_raw.setdefault(ym, []).append(float(v_te_a[i]))
        by_ym_pre.setdefault(ym, []).append(float(p_te_a[i]))
    if len(by_ym_raw) >= 5:
        med_raw = np.array([float(np.median(by_ym_raw[ym])) for ym in sorted(by_ym_raw)], dtype=np.float64)
        med_pre = np.array([float(np.median(by_ym_pre[ym])) for ym in sorted(by_ym_pre)], dtype=np.float64)
        if np.std(med_raw) > 1e-12 and np.std(med_pre) > 1e-12:
            rho_tm = float(sp_stats.spearmanr(med_raw, med_pre).statistic)
            cross_time_corr = rho_tm if math.isfinite(rho_tm) else None
        else:
            cross_time_corr = 0.0
    else:
        cross_time_corr = None

    return {
        "max_leverage_share_te": float(max_lev_share),
        "n_test_outside_train_p01_p99": n_tail_rows,
        "tail_distinct_ratio_outside_p01_p99": tail_distinct_ratio,
        "cross_time_median_spearman": cross_time_corr,
    }


def _row_cov_vec_from_parsed(cov_arrays, idx):
    """Extracts `[log10(mcap), asinh(bm), dy, lag1_w, lag1_m]` at `idx` if finite and `mcap > 0`. Pure function."""
    mcap = cov_arrays["real_2025_usd_mcap_fx"][idx]
    bm = cov_arrays["book_to_market"][idx]
    dy = cov_arrays["trailing_12m_div_yield"][idx]
    lw = cov_arrays["lag1_w_gap"][idx]
    lm = cov_arrays["lag1_m_direction"][idx]
    if not (
        math.isfinite(mcap)
        and mcap > 0.0
        and math.isfinite(bm)
        and math.isfinite(dy)
        and math.isfinite(lw)
        and math.isfinite(lm)
    ):
        return None
    return (math.log10(mcap), math.asinh(bm), dy, lw, lm)


def build_h2_earnings_yield_fold_features(
    h2_method,
    h3_transform,
    tr_idxs,
    te_idxs,
    ey_all,
    is_tw_all,
    cov_arrays,
    all_rows,
    np,
    sp_stats,
):
    """Builds strictly fold-local Hazard #2 feature block for `tr_idxs` and `te_idxs` coupled with a named Hazard #3 transform. Pure function."""
    ey_tr = ey_all[tr_idxs]
    ey_te = ey_all[te_idxs]
    tw_tr = is_tw_all[tr_idxs]
    tw_te = is_tw_all[te_idxs]
    tr_rows = [all_rows[int(i)] for i in tr_idxs]
    te_rows = [all_rows[int(i)] for i in te_idxs]

    if h2_method == "full_continuous":
        valid_tr = np.isfinite(ey_tr)
        valid_te = np.isfinite(ey_te)
        if int(np.sum(valid_tr)) < 5 or int(np.sum(valid_te)) < 1:
            return {"status": "insufficient_rows"}
        t_res = apply_hazard3_transform(
            h3_transform,
            ey_tr[valid_tr],
            ey_te[valid_te],
            [tr_rows[j] for j in np.flatnonzero(valid_tr)],
            [te_rows[j] for j in np.flatnonzero(valid_te)],
            np,
            sp_stats,
        )
        if t_res["status"] != "ok":
            return {"status": t_res["status"]}
        X_tr = np.zeros((len(tr_idxs), 1), dtype=np.float64)
        X_te = np.zeros((len(te_idxs), 1), dtype=np.float64)
        X_tr[valid_tr, 0] = t_res["pre_tr"]
        X_te[valid_te, 0] = t_res["pre_te"]
        return {
            "status": "ok",
            "X_tr": X_tr,
            "X_te": X_te,
            "col_names": (f"ey_continuous_{h3_transform}",),
            "r_neg_excess_is_tw_tr": None,
        }

    if h2_method in ("piecewise_centered", "symmetric_censored"):
        pos_tr = np.isfinite(ey_tr) & (ey_tr > 0.0)
        pos_te = np.isfinite(ey_te) & (ey_te > 0.0)
        neg_tr = np.isfinite(ey_tr) & (ey_tr <= 0.0)
        neg_te = np.isfinite(ey_te) & (ey_te <= 0.0)
        if int(np.sum(pos_tr)) < 3:
            return {"status": "insufficient_positive_ey"}

        pos_rows_tr = [tr_rows[j] for j in np.flatnonzero(pos_tr)]
        pos_rows_te = [te_rows[j] for j in np.flatnonzero(pos_te)]
        v_pos_te = ey_te[pos_te] if int(np.sum(pos_te)) >= 1 else np.array([float(ey_tr[pos_tr][0])], dtype=np.float64)
        r_pos_te = pos_rows_te if pos_rows_te else [pos_rows_tr[0]]
        t_pos = apply_hazard3_transform(h3_transform, ey_tr[pos_tr], v_pos_te, pos_rows_tr, r_pos_te, np, sp_stats)
        if t_pos["status"] != "ok":
            return {"status": f"pos_{t_pos['status']}"}

        mu_pos_tr = float(np.mean(t_pos["pre_tr"]))
        ep_tr = np.zeros(len(tr_idxs), dtype=np.float64)
        ep_te = np.zeros(len(te_idxs), dtype=np.float64)
        ep_tr[pos_tr] = t_pos["pre_tr"] - mu_pos_tr
        if int(np.sum(pos_te)) >= 1:
            ep_te[pos_te] = t_pos["pre_te"] - mu_pos_tr

        is_nonpos_tr = (~pos_tr).astype(np.float64)
        is_nonpos_te = (~pos_te).astype(np.float64)

        if h2_method == "symmetric_censored":
            return {
                "status": "ok",
                "X_tr": np.column_stack([ep_tr, is_nonpos_tr]),
                "X_te": np.column_stack([ep_te, is_nonpos_te]),
                "col_names": (f"ey_pos_{h3_transform}", "is_nonpositive_earnings"),
                "r_neg_excess_is_tw_tr": None,
            }

        # piecewise_centered: transform observed negative/zero earnings_yield and center to mean 0 on observed neg rows
        if int(np.sum(neg_tr)) < 3:
            return {"status": "insufficient_negative_ey"}
        neg_rows_tr = [tr_rows[j] for j in np.flatnonzero(neg_tr)]
        neg_rows_te = [te_rows[j] for j in np.flatnonzero(neg_te)]
        v_neg_te = ey_te[neg_te] if int(np.sum(neg_te)) >= 1 else np.array([float(ey_tr[neg_tr][0])], dtype=np.float64)
        r_neg_te = neg_rows_te if neg_rows_te else [neg_rows_tr[0]]
        t_neg = apply_hazard3_transform(h3_transform, ey_tr[neg_tr], v_neg_te, neg_rows_tr, r_neg_te, np, sp_stats)
        if t_neg["status"] != "ok":
            return {"status": f"neg_{t_neg['status']}"}

        mu_neg_tr = float(np.mean(t_neg["pre_tr"]))
        ne_tr = np.zeros(len(tr_idxs), dtype=np.float64)
        ne_te = np.zeros(len(te_idxs), dtype=np.float64)
        ne_tr[neg_tr] = t_neg["pre_tr"] - mu_neg_tr
        if int(np.sum(neg_te)) >= 1:
            ne_te[neg_te] = t_neg["pre_te"] - mu_neg_tr

        r_neg_tw = (
            float(np.corrcoef(ne_tr, tw_tr)[0, 1])
            if float(np.std(ne_tr)) > 1e-12 and float(np.std(tw_tr)) > 1e-12
            else 0.0
        )
        return {
            "status": "ok",
            "X_tr": np.column_stack([ep_tr, is_nonpos_tr, ne_tr]),
            "X_te": np.column_stack([ep_te, is_nonpos_te, ne_te]),
            "col_names": (f"ey_pos_{h3_transform}", "is_nonpositive_earnings", f"neg_ey_excess_{h3_transform}"),
            "r_neg_excess_is_tw_tr": r_neg_tw,
        }

    if h2_method == "covariate_imputed":
        us_neg_vecs = []
        us_neg_y = []
        for idx in tr_idxs:
            g_i = int(idx)
            ey_v = ey_all[g_i]
            if is_tw_all[g_i] < 0.5 and math.isfinite(ey_v) and ey_v <= 0.0:
                cvec = _row_cov_vec_from_parsed(cov_arrays, g_i)
                if cvec is not None:
                    us_neg_vecs.append(cvec)
                    us_neg_y.append(math.asinh(ey_v / 0.05))
        beta_cov = None
        mu_cov = None
        sd_cov = None
        if len(us_neg_vecs) >= 10:
            Xc = np.array(us_neg_vecs, dtype=np.float64)
            yc = np.array(us_neg_y, dtype=np.float64)
            mu_cov = Xc.mean(axis=0)
            sd_cov = np.where(Xc.std(axis=0) > 1e-12, Xc.std(axis=0), 1.0)
            Zc = np.hstack([np.ones((len(Xc), 1), dtype=np.float64), (Xc - mu_cov) / sd_cov])
            beta_cov = np.linalg.lstsq(Zc, yc, rcond=None)[0]

        def _fill_cov(idxs):
            vals = np.empty(len(idxs), dtype=np.float64)
            nonpos = np.zeros(len(idxs), dtype=np.float64)
            for j, g_raw in enumerate(idxs):
                g_i = int(g_raw)
                ey_v = ey_all[g_i]
                if math.isfinite(ey_v):
                    vals[j] = ey_v
                    if ey_v <= 0.0:
                        nonpos[j] = 1.0
                else:
                    nonpos[j] = 1.0
                    pred_ey = 0.0
                    if beta_cov is not None:
                        cvec = _row_cov_vec_from_parsed(cov_arrays, g_i)
                        if cvec is not None:
                            zvec = (np.array(cvec, dtype=np.float64) - mu_cov) / sd_cov
                        else:
                            zvec = np.zeros(len(COV_COLS), dtype=np.float64)
                        pred_as = min(0.0, float(beta_cov[0] + np.dot(beta_cov[1:], zvec)))
                        pred_ey = 0.05 * math.sinh(pred_as)
                    vals[j] = pred_ey
            return vals, nonpos

        f_tr, np_tr = _fill_cov(tr_idxs)
        f_te, np_te = _fill_cov(te_idxs)
        t_cov = apply_hazard3_transform(h3_transform, f_tr, f_te, tr_rows, te_rows, np, sp_stats)
        if t_cov["status"] != "ok":
            return {"status": f"cov_{t_cov['status']}"}
        return {
            "status": "ok",
            "X_tr": np.column_stack([t_cov["pre_tr"], np_tr]),
            "X_te": np.column_stack([t_cov["pre_te"], np_te]),
            "col_names": (f"ey_cov_imp_{h3_transform}", "is_nonpositive_earnings"),
            "r_neg_excess_is_tw_tr": None,
        }

    if h2_method == "naive_tw_flag_imp0":
        f_tr = np.where(np.isfinite(ey_tr), ey_tr, 0.0)
        f_te = np.where(np.isfinite(ey_te), ey_te, 0.0)
        tw_miss_tr = ((~np.isfinite(ey_tr)) & (tw_tr > 0.5)).astype(np.float64)
        tw_miss_te = ((~np.isfinite(ey_te)) & (tw_te > 0.5)).astype(np.float64)
        t_nv = apply_hazard3_transform(h3_transform, f_tr, f_te, tr_rows, te_rows, np, sp_stats)
        if t_nv["status"] != "ok":
            return {"status": f"naive_{t_nv['status']}"}
        return {
            "status": "ok",
            "X_tr": np.column_stack([t_nv["pre_tr"], tw_miss_tr]),
            "X_te": np.column_stack([t_nv["pre_te"], tw_miss_te]),
            "col_names": (f"ey_imp0_{h3_transform}", "is_tw_ey_missing"),
            "r_neg_excess_is_tw_tr": None,
        }

    raise ValueError(f"Unknown Hazard #2 method: {h2_method!r}")


def _precompute_view_cv_context(
    rows,
    entity_master_rows,
    feasible_pool_overrides,
    macro_series_by_eco,
    *,
    tier,
    horizon_months,
    macro_cols,
    raw_cols,
    np,
):
    """Precomputes dual CV folds, fold Student-t baselines, purged macro stats, and numeric row arrays for one `(panel, view)`. Pure function."""
    n = len(rows)
    eids = [r["entity_id"] for r in rows]
    uniq_cos = sorted(set(eids))
    if n < 20 or len(uniq_cos) < 5:
        return {"status": "insufficient_rows", "n_rows": n, "n_companies": len(uniq_cos)}

    m_arr = np.array([float(r["m_direction"]) for r in rows], dtype=np.float64)
    w_arr = np.array([float(r["w_gap"]) for r in rows], dtype=np.float64)
    is_tw_arr = np.array([1.0 if r.get("jurisdiction_exchange") == "TW" else 0.0 for r in rows], dtype=np.float64)
    ecos = [str(r.get("home_economy_iso2") or r.get("jurisdiction_exchange") or "") for r in rows]

    m_key = "month" if tier == "tier1" else "buy_month"
    s_key = "month" if tier == "tier1" else "sell_month"
    buy_ints = np.array([_month_to_int(r[m_key]) for r in rows], dtype=np.int64)
    sell_ints = np.array([_month_to_int(r[s_key]) for r in rows], dtype=np.int64)

    parsed_cols = {}
    for col in tuple(dict.fromkeys(tuple(raw_cols) + tuple(COV_COLS) + ("earnings_yield",))):
        arr = np.empty(n, dtype=np.float64)
        for i, r in enumerate(rows):
            v = _parse_float_opt(r.get(col))
            arr[i] = float(v) if v is not None else math.nan
        parsed_cols[col] = arr

    dp = compute_realized_stratum_ipw_weights(
        uniq_cos,
        entity_master_rows,
        side="train_company",
        feasible_pool_overrides=feasible_pool_overrides,
    )["draw_prob_by_company"]

    cs_raw_folds = build_company_split_folds(rows)
    tb_raw_folds = build_purged_time_block_folds(rows, tier=tier, horizon_months=horizon_months, n_blocks=5)
    full_macro_stats = compute_purged_macro_stats(macro_series_by_eco)

    def _prepare_split(raw_folds, *, is_time_block):
        folds_prepared = []
        base_co_entries = {}
        base_fold_ipw = []
        eco_masks = {e: np.array([x == e for x in ecos], dtype=bool) for e in set(ecos)}
        for f_rec in raw_folds:
            tr_mask = f_rec["train_mask"]
            te_mask = f_rec["test_mask"]
            tr_idxs = np.flatnonzero(tr_mask)
            te_idxs = np.flatnonzero(te_mask)
            if len(tr_idxs) < 10 or len(te_idxs) < 1 or int(np.sum(w_arr[tr_idxs] > 0.0)) < 2:
                continue

            if is_time_block:
                if tier == "tier1":
                    ex_months = {int(sell_ints[i]) for i in te_idxs}
                    f_macro_stats = compute_purged_macro_stats(macro_series_by_eco, exclude_month_ints=ex_months)
                else:
                    lo_i = int(np.min(buy_ints[te_idxs]))
                    hi_i = int(np.max(sell_ints[te_idxs]))
                    f_macro_stats = compute_purged_macro_stats(macro_series_by_eco, exclude_min_int=lo_i, exclude_max_int=hi_i)
            else:
                f_macro_stats = full_macro_stats

            # Ensure all needed panel macro columns have valid stats in this purged fold
            ok_macro = True
            for eco, emask in eco_masks.items():
                eco_m = f_macro_stats.get(eco, {})
                for mc in macro_cols:
                    if mc not in eco_m and (np.any(emask[tr_idxs] & np.isfinite(parsed_cols[mc][tr_idxs])) or np.any(emask[te_idxs] & np.isfinite(parsed_cols[mc][te_idxs]))):
                        ok_macro = False
                        break
                if not ok_macro:
                    break
            if not ok_macro:
                continue

            fold_df = float(_estimate_fold_student_t_df(m_arr[tr_idxs]))
            mod_base = fit_hurdle_lognormal_joint(
                np.zeros((len(tr_idxs), 0), dtype=np.float64),
                m_arr[tr_idxs],
                w_arr[tr_idxs],
                m_distribution="student_t",
                fixed_m_df=fold_df,
            )
            sc_base = score_hurdle_lognormal_joint(
                mod_base,
                np.zeros((len(te_idxs), 0), dtype=np.float64),
                m_arr[te_idxs],
                w_arr[te_idxs],
            )
            f_co = {}
            for loc_i, g_i in enumerate(te_idxs):
                cid = eids[int(g_i)]
                jv = float(sc_base["joint_log10"][loc_i])
                f_co.setdefault(cid, []).append(jv)
                base_co_entries.setdefault(cid, []).append(jv)
            f_cos_sorted = sorted(f_co)
            f_co_map = {c: idx_c for idx_c, c in enumerate(f_cos_sorted)}
            f_te_co_idx = np.array([f_co_map[eids[int(g)]] for g in te_idxs], dtype=np.int64)
            f_co_counts = np.bincount(f_te_co_idx, minlength=len(f_cos_sorted)).astype(np.float64)
            f_inv_dp = np.array([1.0 / dp[c] for c in f_cos_sorted], dtype=np.float64)
            f_w_norm = f_inv_dp / float(np.sum(f_inv_dp))

            base_fold_ipw.append(compute_ipw_company_mean_score(f_co, dp)["ipw_company_mean_score"])
            folds_prepared.append({
                "fold_id": f_rec["fold_id"],
                "tr_idxs": tr_idxs,
                "te_idxs": te_idxs,
                "fold_df": fold_df,
                "macro_stats": f_macro_stats,
                "sb_joint": sc_base["joint_log10"],
                "sb_m": sc_base["m_log10"],
                "sb_w": sc_base["w_log10"],
                "f_te_co_idx": f_te_co_idx,
                "f_co_counts": f_co_counts,
                "f_w_norm": f_w_norm,
            })
        if len(folds_prepared) < 2 or not base_co_entries:
            return {"status": "insufficient_folds", "folds": [], "base_company_means": {}, "base_ipw_score": None, "base_fold_ipw": [], "n_eff_kish": 0.0}
        b_res = compute_ipw_company_mean_score(base_co_entries, dp)
        sp_cos_sorted = sorted(base_co_entries)
        sp_co_map = {c: idx_c for idx_c, c in enumerate(sp_cos_sorted)}
        n_sp_cos = len(sp_cos_sorted)
        sp_co_counts = np.zeros(n_sp_cos, dtype=np.float64)
        base_m_sums = np.zeros(n_sp_cos, dtype=np.float64)
        base_w_sums = np.zeros(n_sp_cos, dtype=np.float64)
        for f_prep in folds_prepared:
            s_idx = np.array([sp_co_map[eids[int(g)]] for g in f_prep["te_idxs"]], dtype=np.int64)
            f_prep["sp_te_co_idx"] = s_idx
            sp_co_counts += np.bincount(s_idx, minlength=n_sp_cos)
            base_m_sums += np.bincount(s_idx, weights=f_prep["sb_m"], minlength=n_sp_cos)
            base_w_sums += np.bincount(s_idx, weights=f_prep["sb_w"], minlength=n_sp_cos)
        sp_inv_dp = np.array([1.0 / dp[c] for c in sp_cos_sorted], dtype=np.float64)
        sp_w_norm = sp_inv_dp / float(np.sum(sp_inv_dp))
        base_co_means_arr = np.array([b_res["company_means"][c] for c in sp_cos_sorted], dtype=np.float64)
        base_m_ipw = float(np.sum(sp_w_norm * (base_m_sums / sp_co_counts)))
        base_w_ipw = float(np.sum(sp_w_norm * (base_w_sums / sp_co_counts)))
        return {
            "status": "ok",
            "folds": folds_prepared,
            "base_company_means": b_res["company_means"],
            "base_co_means_arr": base_co_means_arr,
            "base_ipw_score": b_res["ipw_company_mean_score"],
            "base_equal_score": b_res["equal_company_mean_score"],
            "base_m_ipw": base_m_ipw,
            "base_w_ipw": base_w_ipw,
            "base_fold_ipw": base_fold_ipw,
            "sp_co_counts": sp_co_counts,
            "sp_w_norm": sp_w_norm,
            "n_companies": b_res["n_companies"],
            "n_eff_kish": b_res["n_eff_kish"],
        }

    cs_prep = _prepare_split(cs_raw_folds, is_time_block=False)
    tb_prep = _prepare_split(tb_raw_folds, is_time_block=True)
    if cs_prep["status"] != "ok":
        return {"status": "insufficient_cs_folds", "n_rows": n, "n_companies": len(uniq_cos)}

    return {
        "status": "ok",
        "rows": rows,
        "n_rows": n,
        "n_companies": len(uniq_cos),
        "n_tw_companies": len({r["entity_id"] for r in rows if r.get("jurisdiction_exchange") == "TW"}),
        "n_us_companies": len({r["entity_id"] for r in rows if r.get("jurisdiction_exchange") == "US"}),
        "eids": eids,
        "ecos": ecos,
        "dp": dp,
        "m_arr": m_arr,
        "w_arr": w_arr,
        "is_tw_arr": is_tw_arr,
        "parsed_cols": parsed_cols,
        "splits": {"cs": cs_prep, "tb": tb_prep},
    }


def _compute_split_calibration(pit_m_list, pit_w_list, tw_all_list, tw_w_list, np):
    """Aggregates out-of-fold PIT calibration for `m` and `w > 0` across overall, TW, and US subsets. Pure function."""
    if not pit_m_list:
        return None
    pm = np.concatenate(pit_m_list)
    tw_m = np.concatenate(tw_all_list) > 0.5
    out = {
        "m_overall": compute_calibration_metrics(pm),
        "m_tw": compute_calibration_metrics(pm[tw_m]) if int(np.sum(tw_m)) >= 10 else None,
        "m_us": compute_calibration_metrics(pm[~tw_m]) if int(np.sum(~tw_m)) >= 10 else None,
    }
    if pit_w_list:
        pw = np.concatenate(pit_w_list)
        tw_w = np.concatenate(tw_w_list) > 0.5
        out["w_pos_overall"] = compute_calibration_metrics(pw)
        out["w_pos_tw"] = compute_calibration_metrics(pw[tw_w]) if int(np.sum(tw_w)) >= 10 else None
        out["w_pos_us"] = compute_calibration_metrics(pw[~tw_w]) if int(np.sum(~tw_w)) >= 10 else None
    else:
        out["w_pos_overall"] = None
        out["w_pos_tw"] = None
        out["w_pos_us"] = None
    return out


def _evaluate_candidate_on_cv_context(ctx, feature_mats_by_split, *, compute_calibration=True, compute_probes=True, np, sp_stats):
    """Scores one candidate feature design across dual CV (`CS` + `TB`), collinearity, stealth exchange leakage, and PIT calibration. Pure function."""
    m_arr = ctx["m_arr"]
    w_arr = ctx["w_arr"]
    is_tw_arr = ctx["is_tw_arr"]

    split_summaries = {}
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
        cand_j_sums = np.zeros(n_cos, dtype=np.float64)
        cand_m_sums = np.zeros(n_cos, dtype=np.float64)
        cand_w_sums = np.zeros(n_cos, dtype=np.float64)
        cand_fold_ipw = []
        fold_collin = []
        fold_leak = []
        pit_m_parts = []
        pit_w_parts = []
        tw_m_parts = []
        tw_w_parts = []

        valid_split = True
        for f_idx, f_prep in enumerate(sp_prep["folds"]):
            X_tr, X_te = mats[f_idx]
            if not np.all(np.isfinite(X_tr)) or not np.all(np.isfinite(X_te)):
                valid_split = False
                break
            tr_idxs = f_prep["tr_idxs"]
            te_idxs = f_prep["te_idxs"]
            mod = fit_hurdle_lognormal_joint(
                X_tr,
                m_arr[tr_idxs],
                w_arr[tr_idxs],
                m_distribution="student_t",
                fixed_m_df=f_prep["fold_df"],
            )
            sc = score_hurdle_lognormal_joint(mod, X_te, m_arr[te_idxs], w_arr[te_idxs])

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
        cand_equal = float(np.mean(cand_j_co))
        cand_m_ipw = float(np.sum(w_norm * cand_m_co))
        cand_w_ipw = float(np.sum(w_norm * cand_w_co))

        diffs_co = cand_j_co - sp_prep["base_co_means_arr"]
        d_hat = float(np.sum(w_norm * diffs_co))
        se_company = math.sqrt(max(0.0, (n_cos / (n_cos - 1.0)) * float(np.sum((w_norm ** 2) * ((diffs_co - d_hat) ** 2)))))

        fold_gains = [c - b for c, b in zip(cand_fold_ipw, sp_prep["base_fold_ipw"])]
        fg_mean = math.fsum(fold_gains) / len(fold_gains)
        fg_var = math.fsum((g - fg_mean) ** 2 for g in fold_gains) / max(1, (len(fold_gains) - 1))
        se_block = math.sqrt(max(0.0, fg_var) / len(fold_gains))

        def _max_valid(key):
            vals = [d[key] for d in fold_collin if d.get(key) is not None]
            return max(vals) if vals else None

        def _mean_leak(key):
            vals = [d[key] for d in fold_leak if d.get(key) is not None]
            return (math.fsum(vals) / len(vals)) if vals else None

        if sp_name == "cs":
            max_leak_r = max((d["max_abs_r_col_is_tw"] for d in fold_leak if d.get("max_abs_r_col_is_tw") is not None), default=None)
            leak_doc = {
                "max_abs_r_col_is_tw": max_leak_r,
                "mean_r2_is_tw_linear": _mean_leak("r2_is_tw_linear"),
                "mean_r2_is_tw_quadratic": _mean_leak("r2_is_tw_quadratic"),
            }
        else:
            leak_doc = {
                "status": "evaluated_on_company_split_only",
                "max_abs_r_col_is_tw": None,
                "r2_is_tw_linear": None,
                "r2_is_tw_quadratic": None,
            }

        sp_doc = {
            "status": "ok",
            "n_folds_used": len(sp_prep["folds"]),
            "n_companies": n_cos,
            "n_eff_kish": float(sp_prep["n_eff_kish"]),
            "gain_ipw": float(cand_ipw - sp_prep["base_ipw_score"]),
            "gain_equal_company": float(cand_equal - sp_prep["base_equal_score"]),
            "gain_m_ipw": float(cand_m_ipw - sp_prep["base_m_ipw"]),
            "gain_w_ipw": float(cand_w_ipw - sp_prep["base_w_ipw"]),
            "se_company_ipw": float(se_company),
            "se_fold_block": float(se_block),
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

    cs_ok = split_summaries["cs"].get("status") == "ok"
    tb_ok = split_summaries["tb"].get("status") == "ok"
    if not cs_ok:
        return {"status": split_summaries["cs"].get("status", "failed"), "splits": split_summaries}

    cs_d = split_summaries["cs"]
    if tb_ok:
        tb_d = split_summaries["tb"]
        cv_mode = "dual_cs_and_purged_tb"
        dec_gain = min(cs_d["gain_ipw"], tb_d["gain_ipw"])
        dec_se = max(cs_d["se_company_ipw"], tb_d["se_company_ipw"], tb_d["se_fold_block"])
        tb_gain = tb_d["gain_ipw"]
        cp_vals = [v for v in (cs_d["collinearity"]["max_cond_pooled"], tb_d["collinearity"]["max_cond_pooled"]) if v is not None]
        vp_vals = [v for v in (cs_d["collinearity"]["max_vif_pooled"], tb_d["collinearity"]["max_vif_pooled"]) if v is not None]
        max_cond_pooled = max(cp_vals) if cp_vals else None
        max_vif_pooled = max(vp_vals) if vp_vals else None
        wt_vals = [v for v in (cs_d["collinearity"]["max_cond_within_tw"], tb_d["collinearity"]["max_cond_within_tw"]) if v is not None]
        wu_vals = [v for v in (cs_d["collinearity"]["max_cond_within_us"], tb_d["collinearity"]["max_cond_within_us"]) if v is not None]
        lin_vals = [v for v in (cs_d["exchange_leakage_probe"].get("mean_r2_is_tw_linear"), tb_d["exchange_leakage_probe"].get("mean_r2_is_tw_linear")) if v is not None]
        quad_vals = [v for v in (cs_d["exchange_leakage_probe"].get("mean_r2_is_tw_quadratic"), tb_d["exchange_leakage_probe"].get("mean_r2_is_tw_quadratic")) if v is not None]
        r_vals = [v for v in (cs_d["exchange_leakage_probe"].get("max_abs_r_col_is_tw"), tb_d["exchange_leakage_probe"].get("max_abs_r_col_is_tw")) if v is not None]
    else:
        cv_mode = "company_split_only_tb_purged_empty"
        dec_gain = cs_d["gain_ipw"]
        dec_se = cs_d["se_company_ipw"]
        tb_gain = None
        max_cond_pooled = cs_d["collinearity"]["max_cond_pooled"]
        max_vif_pooled = cs_d["collinearity"]["max_vif_pooled"]
        wt_vals = [cs_d["collinearity"]["max_cond_within_tw"]] if cs_d["collinearity"]["max_cond_within_tw"] is not None else []
        wu_vals = [cs_d["collinearity"]["max_cond_within_us"]] if cs_d["collinearity"]["max_cond_within_us"] is not None else []
        lin_vals = [cs_d["exchange_leakage_probe"]["mean_r2_is_tw_linear"]] if cs_d["exchange_leakage_probe"].get("mean_r2_is_tw_linear") is not None else []
        quad_vals = [cs_d["exchange_leakage_probe"]["mean_r2_is_tw_quadratic"]] if cs_d["exchange_leakage_probe"].get("mean_r2_is_tw_quadratic") is not None else []
        r_vals = [cs_d["exchange_leakage_probe"]["max_abs_r_col_is_tw"]] if cs_d["exchange_leakage_probe"].get("max_abs_r_col_is_tw") is not None else []

    max_within_tw = max(wt_vals) if wt_vals else None
    max_within_us = max(wu_vals) if wu_vals else None
    within_vals = [v for v in (max_within_tw, max_within_us) if v is not None]
    max_within_eco = max(within_vals) if within_vals else None
    cal_src = tb_d.get("calibration") if (tb_ok and tb_d.get("calibration")) else cs_d.get("calibration")

    return {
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
        "max_cond_pooled": max_cond_pooled,
        "max_vif_pooled": max_vif_pooled,
        "max_cond_within_tw": max_within_tw,
        "max_cond_within_us": max_within_us,
        "max_cond_within_eco": max_within_eco,
        "max_abs_r_col_is_tw": (max(r_vals) if r_vals else None),
        "max_r2_is_tw_linear": (max(lin_vals) if lin_vals else None),
        "max_r2_is_tw_quadratic": (max(quad_vals) if quad_vals else None),
        "calibration_summary": cal_src,
        "splits": split_summaries,
    }


def _build_macro_matrix_fold(ctx, cols, macro_stats, tr_idxs, te_idxs, mode, np, sp_stats, *, smooth_cols=(), smooth_transform="robust_softsign"):
    """Constructs macro matrices for one fold under `raw_pooled` or `within_economy_z` (with optional tail smoothing). Pure function."""
    ecos = ctx["ecos"]
    parsed = ctx["parsed_cols"]
    rows = ctx["rows"]
    smooth_set = set(smooth_cols)

    def _fill(idxs):
        M = np.empty((len(idxs), len(cols)), dtype=np.float64)
        for j, col in enumerate(cols):
            arr = parsed[col][idxs]
            if mode == "raw_pooled":
                M[:, j] = arr
            else:
                for i, g_raw in enumerate(idxs):
                    st = macro_stats[ecos[int(g_raw)]][col]
                    M[i, j] = (arr[i] - st["mean"]) / st["sd"]
        return M

    X_tr = _fill(tr_idxs)
    X_te = _fill(te_idxs)
    if smooth_set:
        tr_rows = [rows[int(i)] for i in tr_idxs]
        te_rows = [rows[int(i)] for i in te_idxs]
        for j, col in enumerate(cols):
            if col not in smooth_set:
                continue
            t_res = apply_hazard3_transform(smooth_transform, X_tr[:, j], X_te[:, j], tr_rows, te_rows, np, sp_stats)
            if t_res["status"] != "ok":
                return None, None
            X_tr[:, j] = t_res["X_tr"][:, 0]
            X_te[:, j] = t_res["X_te"][:, 0]
    return X_tr, X_te


def _precompute_panel_caches(ctx, macro_cols, yield_cols_3, ratio_cols, h2_methods, h3_transforms, np, sp_stats):
    """Caches fold-level macro, ratio, and Hazard #2 matrices once per `(panel, view)` for bounded fast factorial scoring. Pure function."""
    rows = ctx["rows"]
    parsed = ctx["parsed_cols"]
    is_tw_arr = ctx["is_tw_arr"]

    cache = {
        "h1_raw": {},
        "h1_within_z": {},
        "h1_smoothed": {},
        "h4_raw": {},
        "h4_within_z": {},
        "ratios": {},
        "h2": {},
    }
    for sp_name in ("cs", "tb"):
        sp_prep = ctx["splits"][sp_name]
        if sp_prep["status"] != "ok":
            continue
        cache["h1_raw"][sp_name] = []
        cache["h1_within_z"][sp_name] = []
        cache["h1_smoothed"][sp_name] = {t: [] for t in DOMAIN_SPLIT_MACRO_SMOOTHER_OPTIONS}
        cache["h4_raw"][sp_name] = []
        cache["h4_within_z"][sp_name] = []
        cache["ratios"][sp_name] = {t: [] for t in INTERACTION_H3_TRANSFORMS}
        cache["h2"][sp_name] = {(m2, t3): [] for m2 in h2_methods for t3 in h3_transforms}

        for f_prep in sp_prep["folds"]:
            tr_idxs = f_prep["tr_idxs"]
            te_idxs = f_prep["te_idxs"]
            m_st = f_prep["macro_stats"]
            tr_rows = [rows[int(i)] for i in tr_idxs]
            te_rows = [rows[int(i)] for i in te_idxs]

            cache["h1_raw"][sp_name].append(_build_macro_matrix_fold(ctx, macro_cols, m_st, tr_idxs, te_idxs, "raw_pooled", np, sp_stats))
            cache["h1_within_z"][sp_name].append(_build_macro_matrix_fold(ctx, macro_cols, m_st, tr_idxs, te_idxs, "within_economy_z", np, sp_stats))
            for sm_t in DOMAIN_SPLIT_MACRO_SMOOTHER_OPTIONS:
                X_tr_sm, X_te_sm = _build_macro_matrix_fold(
                    ctx,
                    macro_cols,
                    m_st,
                    tr_idxs,
                    te_idxs,
                    "within_economy_z",
                    np,
                    sp_stats,
                    smooth_cols=PANEL_A_HEAVY_MACRO_COLS,
                    smooth_transform=sm_t,
                )
                cache["h1_smoothed"][sp_name][sm_t].append((X_tr_sm, X_te_sm))

            cache["h4_raw"][sp_name].append(_build_macro_matrix_fold(ctx, yield_cols_3, m_st, tr_idxs, te_idxs, "raw_pooled", np, sp_stats))
            cache["h4_within_z"][sp_name].append(_build_macro_matrix_fold(ctx, yield_cols_3, m_st, tr_idxs, te_idxs, "within_economy_z", np, sp_stats))

            for t3 in h3_transforms:
                tr_cols = []
                te_cols = []
                ok_t3 = True
                col_metrics = {}
                for rc in ratio_cols:
                    v_tr = parsed[rc][tr_idxs]
                    v_te = parsed[rc][te_idxs]
                    t_res = apply_hazard3_transform(t3, v_tr, v_te, tr_rows, te_rows, np, sp_stats)
                    if t_res["status"] != "ok":
                        ok_t3 = False
                        break
                    tr_cols.append(t_res["X_tr"][:, 0])
                    te_cols.append(t_res["X_te"][:, 0])
                    ol_m = compute_outlier_preservation_metrics(v_tr, v_te, t_res["pre_tr"], t_res["pre_te"], tr_rows, te_rows, np, sp_stats)
                    col_metrics[rc] = {
                        "boundary_ties": t_res["test_exact_boundary_ties"],
                        "spearman_rho": t_res["test_spearman_rho_vs_raw"],
                        **ol_m,
                    }
                if ok_t3:
                    cache["ratios"][sp_name][t3].append((np.column_stack(tr_cols), np.column_stack(te_cols), col_metrics))
                else:
                    cache["ratios"][sp_name][t3].append((None, None, None))

            ey_all = parsed["earnings_yield"]
            for m2 in h2_methods:
                for t3 in h3_transforms:
                    h2_res = build_h2_earnings_yield_fold_features(
                        m2, t3, tr_idxs, te_idxs, ey_all, is_tw_arr, parsed, rows, np, sp_stats
                    )
                    cache["h2"][sp_name][(m2, t3)].append(h2_res)
    return cache


def _extract_ratio_mats_and_diag(cache, ratio_key, ctx):
    """Extracts cached feature matrices and aggregates leverage/tail/monotonicity metrics across CV splits. Pure function."""
    mats_by_split = {}
    ties_tot = 0
    rhos = []
    levs = []
    tail_rats = []
    ct_corrs = []
    for sp_name in ("cs", "tb"):
        if ctx["splits"][sp_name]["status"] != "ok":
            continue
        sp_mats = []
        for X_tr, X_te, col_metrics in cache["ratios"][sp_name][ratio_key]:
            if X_tr is None:
                return None, None
            sp_mats.append((X_tr, X_te))
            for m in col_metrics.values():
                ties_tot += int(m["boundary_ties"])
                if m.get("test_spearman_rho_vs_raw") is not None:
                    rhos.append(m["test_spearman_rho_vs_raw"])
                elif m.get("spearman_rho") is not None:
                    rhos.append(m["spearman_rho"])
                if m.get("max_leverage_share_te") is not None:
                    levs.append(m["max_leverage_share_te"])
                if m.get("tail_distinct_ratio_outside_p01_p99") is not None:
                    tail_rats.append(m["tail_distinct_ratio_outside_p01_p99"])
                if m.get("cross_time_median_spearman") is not None:
                    ct_corrs.append(m["cross_time_median_spearman"])
        mats_by_split[sp_name] = sp_mats

    diag = {
        "total_boundary_ties": ties_tot,
        "min_spearman_rho": (min(rhos) if rhos else None),
        "max_leverage_share": (max(levs) if levs else None),
        "min_tail_distinct_ratio_outside_p01_p99": (min(tail_rats) if tail_rats else None),
        "min_cross_time_median_spearman": (min(ct_corrs) if ct_corrs else None),
    }
    return mats_by_split, diag


def _extract_h2_mats(cache, h2_key, ctx):
    """Extracts cached Hazard #2 fold matrices across CV splits, returning None if any fold failed cleanly. Pure function."""
    mats_by_split = {}
    r_neg_max = 0.0
    has_r = False
    for sp_name in ("cs", "tb"):
        if ctx["splits"][sp_name]["status"] != "ok":
            continue
        sp_mats = []
        for h2_res in cache["h2"][sp_name][h2_key]:
            if h2_res.get("status") != "ok":
                return None, None
            sp_mats.append((h2_res["X_tr"], h2_res["X_te"]))
            rv = h2_res.get("r_neg_excess_is_tw_tr")
            if rv is not None:
                has_r = True
                r_neg_max = max(r_neg_max, abs(rv))
        mats_by_split[sp_name] = sp_mats
    return mats_by_split, (r_neg_max if has_r else None)


def _concat_feature_blocks(ctx, block_specs, np):
    """Horizontally concatenates precomputed split-aligned `(X_tr, X_te)` blocks across active CV splits. Pure function."""
    mats_by_split = {}
    for sp_name in ("cs", "tb"):
        if ctx["splits"][sp_name]["status"] != "ok":
            continue
        n_folds = len(ctx["splits"][sp_name]["folds"])
        sp_list = []
        for f_i in range(n_folds):
            trs = []
            tes = []
            for blk in block_specs:
                pair = blk[sp_name][f_i]
                if pair[0] is None or pair[1] is None:
                    return None
                trs.append(pair[0])
                tes.append(pair[1])
            sp_list.append((np.hstack(trs), np.hstack(tes)))
        mats_by_split[sp_name] = sp_list
    return mats_by_split


def _slice_h4_2col(h4_splits):
    """Slices `(home_10y_yield, home_yield_curve)` from `(home_short_rate, home_10y_yield, home_yield_curve)` splits. Pure function."""
    return {
        sp: [(X_tr[:, 1:], X_te[:, 1:]) for X_tr, X_te in pairs]
        for sp, pairs in h4_splits.items()
    }


def _evaluate_suite6a_view(rows_view, entity_master_rows, feasible_pool_overrides, macro_series_by_eco, *, tier, horizon_months, np, sp_stats):
    """Suite 6A: Dual-CV Hazard #3 single-column evaluation (`9` columns x `8` transforms) and Hazard #4 `2col` vs `3col`. Pure function."""
    h3_out = {}
    for col, scope_tag in SUITE6A_HAZARD3_COLS:
        col_rows = [r for r in rows_view if _parse_float_opt(r.get(col)) is not None]
        ctx = _precompute_view_cv_context(
            col_rows,
            entity_master_rows,
            feasible_pool_overrides,
            macro_series_by_eco,
            tier=tier,
            horizon_months=horizon_months,
            macro_cols=(),
            raw_cols=(col,),
            np=np,
        )
        if ctx["status"] != "ok":
            h3_out[col] = {"status": ctx["status"], "scope_tag": scope_tag, "n_rows": len(col_rows)}
            continue
        parsed = ctx["parsed_cols"][col]
        rows_c = ctx["rows"]
        fold_row_cache = {}
        for sp_name in ("cs", "tb"):
            sp_prep = ctx["splits"][sp_name]
            if sp_prep["status"] != "ok":
                continue
            fold_row_cache[sp_name] = [
                (
                    f_prep["tr_idxs"],
                    f_prep["te_idxs"],
                    [rows_c[int(i)] for i in f_prep["tr_idxs"]],
                    [rows_c[int(i)] for i in f_prep["te_idxs"]],
                )
                for f_prep in sp_prep["folds"]
            ]

        tr_results = {}
        for tname in INTERACTION_H3_TRANSFORMS:
            mats_by_split = {}
            ties_tot = 0
            rhos = []
            levs = []
            tail_rats = []
            ct_corrs = []
            ok_t = True
            for sp_name, cached_folds in fold_row_cache.items():
                sp_mats = []
                for tr_i, te_i, tr_r, te_r in cached_folds:
                    t_res = apply_hazard3_transform(tname, parsed[tr_i], parsed[te_i], tr_r, te_r, np, sp_stats)
                    if t_res["status"] != "ok":
                        ok_t = False
                        break
                    ol_m = compute_outlier_preservation_metrics(parsed[tr_i], parsed[te_i], t_res["pre_tr"], t_res["pre_te"], tr_r, te_r, np, sp_stats)
                    ties_tot += int(t_res["test_exact_boundary_ties"])
                    if t_res["test_spearman_rho_vs_raw"] is not None:
                        rhos.append(t_res["test_spearman_rho_vs_raw"])
                    levs.append(ol_m["max_leverage_share_te"])
                    if ol_m["tail_distinct_ratio_outside_p01_p99"] is not None:
                        tail_rats.append(ol_m["tail_distinct_ratio_outside_p01_p99"])
                    if ol_m["cross_time_median_spearman"] is not None:
                        ct_corrs.append(ol_m["cross_time_median_spearman"])
                    sp_mats.append((t_res["X_tr"], t_res["X_te"]))
                if not ok_t:
                    break
                mats_by_split[sp_name] = sp_mats
            if not ok_t:
                tr_results[tname] = {"status": "transform_nonfinite_or_failed"}
                continue
            ev = _evaluate_candidate_on_cv_context(ctx, mats_by_split, compute_calibration=False, compute_probes=False, np=np, sp_stats=sp_stats)
            tr_results[tname] = {
                **ev,
                "total_boundary_ties": ties_tot,
                "min_spearman_rho": (min(rhos) if rhos else None),
                "max_leverage_share": (max(levs) if levs else None),
                "min_tail_distinct_ratio": (min(tail_rats) if tail_rats else None),
                "min_cross_time_median_spearman": (min(ct_corrs) if ct_corrs else None),
            }
        h3_out[col] = {
            "status": "ok",
            "scope_tag": scope_tag,
            "n_rows": ctx["n_rows"],
            "n_companies": ctx["n_companies"],
            "n_tw_companies": ctx["n_tw_companies"],
            "n_us_companies": ctx["n_us_companies"],
            "transforms": tr_results,
        }

    # Hazard #4 dual-CV yield-curve collinearity (`2col` vs `3col` under raw_pooled, within_economy_z, within_economy_z_plus_softsign)
    h4_cols3 = PANEL_A_H4_YIELD_COLS_3
    h4_rows = [r for r in rows_view if all(_parse_float_opt(r.get(c)) is not None for c in h4_cols3)]
    h4_ctx = _precompute_view_cv_context(
        h4_rows,
        entity_master_rows,
        feasible_pool_overrides,
        macro_series_by_eco,
        tier=tier,
        horizon_months=horizon_months,
        macro_cols=h4_cols3,
        raw_cols=h4_cols3,
        np=np,
    )
    h4_out = {"status": h4_ctx["status"], "n_rows": len(h4_rows)}
    if h4_ctx["status"] == "ok":
        variants = {}
        for mode in ("raw_pooled", "within_economy_z", "within_economy_z_plus_softsign"):
            sm_cols = h4_cols3 if mode == "within_economy_z_plus_softsign" else ()
            base_mode = "raw_pooled" if mode == "raw_pooled" else "within_economy_z"
            mats3 = {}
            mats2 = {}
            for sp_name in ("cs", "tb"):
                sp_prep = h4_ctx["splits"][sp_name]
                if sp_prep["status"] != "ok":
                    continue
                list3 = []
                list2 = []
                for f_prep in sp_prep["folds"]:
                    X3_tr, X3_te = _build_macro_matrix_fold(
                        h4_ctx,
                        h4_cols3,
                        f_prep["macro_stats"],
                        f_prep["tr_idxs"],
                        f_prep["te_idxs"],
                        base_mode,
                        np,
                        sp_stats,
                        smooth_cols=sm_cols,
                        smooth_transform="robust_softsign",
                    )
                    list3.append((X3_tr, X3_te))
                    list2.append((X3_tr[:, 1:], X3_te[:, 1:]))
                mats3[sp_name] = list3
                mats2[sp_name] = list2
            variants[f"{mode}_2col_drop_short"] = _evaluate_candidate_on_cv_context(h4_ctx, mats2, compute_calibration=True, np=np, sp_stats=sp_stats)
            variants[f"{mode}_3col_all"] = _evaluate_candidate_on_cv_context(h4_ctx, mats3, compute_calibration=True, np=np, sp_stats=sp_stats)
        h4_out = {
            "status": "ok",
            "n_rows": h4_ctx["n_rows"],
            "n_companies": h4_ctx["n_companies"],
            "variants": variants,
        }

    return {"hazard3_single_column_dual_cv": h3_out, "hazard4_yield_curve_dual_cv": h4_out}


def _evaluate_panel_a_suites_view(rows_view, entity_master_rows, feasible_pool_overrides, macro_series_by_eco, *, tier, horizon_months, np, sp_stats):
    """Runs Suites 6B (pairwise interaction deltas) and 6C (64 factorial + 12 domain-split hybrids) on common TW+US Panel A. Pure function."""
    req_macro = tuple(dict.fromkeys(PANEL_A_H1_MACRO_COLS + PANEL_A_H4_YIELD_COLS_3))
    req_all = tuple(dict.fromkeys(req_macro + PANEL_A_H3_RATIO_COLS))
    pa_rows = [
        r for r in rows_view
        if all(_parse_float_opt(r.get(c)) is not None for c in req_all)
        and (_parse_float_opt(r.get("earnings_yield")) is not None or r.get("jurisdiction_exchange") == "TW")
    ]
    ctx = _precompute_view_cv_context(
        pa_rows,
        entity_master_rows,
        feasible_pool_overrides,
        macro_series_by_eco,
        tier=tier,
        horizon_months=horizon_months,
        macro_cols=req_macro,
        raw_cols=req_all,
        np=np,
    )
    if ctx["status"] != "ok":
        return {
            "suite6b": {"status": ctx["status"], "n_rows": len(pa_rows)},
            "suite6c": {"status": ctx["status"], "n_rows": len(pa_rows)},
        }

    cache = _precompute_panel_caches(
        ctx,
        PANEL_A_H1_MACRO_COLS,
        PANEL_A_H4_YIELD_COLS_3,
        PANEL_A_H3_RATIO_COLS,
        INTERACTION_H2_METHODS,
        INTERACTION_H3_TRANSFORMS,
        np,
        sp_stats,
    )

    h4_2_wz = _slice_h4_2col(cache["h4_within_z"])
    h4_2_raw = _slice_h4_2col(cache["h4_raw"])

    # Standalone blocks on exact Panel A universe for clean additive interaction deltas
    stand_h1_raw = _evaluate_candidate_on_cv_context(ctx, cache["h1_raw"], compute_calibration=False, np=np, sp_stats=sp_stats)
    stand_h1_wz = _evaluate_candidate_on_cv_context(ctx, cache["h1_within_z"], compute_calibration=True, np=np, sp_stats=sp_stats)
    stand_h1_sm = _evaluate_candidate_on_cv_context(ctx, {sp: [p["robust_softsign"][i] for i in range(len(ctx["splits"][sp]["folds"]))] for sp, p in cache["h1_smoothed"].items()}, compute_calibration=False, np=np, sp_stats=sp_stats)
    stand_h4_2_raw = _evaluate_candidate_on_cv_context(ctx, h4_2_raw, compute_calibration=False, np=np, sp_stats=sp_stats)
    stand_h4_2_wz = _evaluate_candidate_on_cv_context(ctx, h4_2_wz, compute_calibration=False, np=np, sp_stats=sp_stats)
    stand_h4_3_wz = _evaluate_candidate_on_cv_context(ctx, cache["h4_within_z"], compute_calibration=False, np=np, sp_stats=sp_stats)

    stand_h3 = {}
    h3_mats_cache = {}
    h3_diag_cache = {}
    for t3 in INTERACTION_H3_TRANSFORMS:
        m3, d3 = _extract_ratio_mats_and_diag(cache, t3, ctx)
        h3_mats_cache[t3] = m3
        h3_diag_cache[t3] = d3
        if m3 is not None:
            stand_h3[t3] = {**_evaluate_candidate_on_cv_context(ctx, m3, compute_calibration=False, np=np, sp_stats=sp_stats), **d3}
        else:
            stand_h3[t3] = {"status": "failed"}

    stand_h2 = {}
    h2_mats_cache = {}
    h2_rneg_cache = {}
    for m2 in INTERACTION_H2_METHODS:
        for t3 in INTERACTION_H3_TRANSFORMS:
            m2_mats, r_neg = _extract_h2_mats(cache, (m2, t3), ctx)
            h2_mats_cache[(m2, t3)] = m2_mats
            h2_rneg_cache[(m2, t3)] = r_neg
            if m2_mats is not None:
                ev2 = _evaluate_candidate_on_cv_context(ctx, m2_mats, compute_calibration=False, np=np, sp_stats=sp_stats)
                ev2["max_abs_r_neg_ey_excess_is_tw"] = r_neg
                stand_h2[f"{m2}__{t3}"] = ev2
            else:
                stand_h2[f"{m2}__{t3}"] = {"status": "failed"}

    # Pairwise H1 x H4
    h1_sm_soft = {sp: cache["h1_smoothed"][sp]["robust_softsign"] for sp in ("cs", "tb") if ctx["splits"][sp]["status"] == "ok"}
    h1_x_h4 = {}
    for key, b1, b4, s1, s4 in (
        ("h1_raw_plus_h4_2col_raw", cache["h1_raw"], h4_2_raw, stand_h1_raw, stand_h4_2_raw),
        ("h1_wz_plus_h4_2col_wz", cache["h1_within_z"], h4_2_wz, stand_h1_wz, stand_h4_2_wz),
        ("h1_wz_plus_h4_3col_wz", cache["h1_within_z"], cache["h4_within_z"], stand_h1_wz, stand_h4_3_wz),
        ("h1_wz_macro_softsign_plus_h4_2col_wz", h1_sm_soft, h4_2_wz, stand_h1_sm, stand_h4_2_wz),
    ):
        joint_m = _concat_feature_blocks(ctx, (b1, b4), np)
        ev_j = _evaluate_candidate_on_cv_context(ctx, joint_m, compute_calibration=True, np=np, sp_stats=sp_stats)
        ev_j["interaction_delta_deciding"] = float(ev_j["deciding_gain_ipw"] - (s1["deciding_gain_ipw"] + s4["deciding_gain_ipw"]))
        ev_j["interaction_delta_cs"] = float(ev_j["cs_gain_ipw"] - (s1["cs_gain_ipw"] + s4["cs_gain_ipw"]))
        if ev_j.get("tb_gain_ipw") is not None and s1.get("tb_gain_ipw") is not None and s4.get("tb_gain_ipw") is not None:
            ev_j["interaction_delta_tb"] = float(ev_j["tb_gain_ipw"] - (s1["tb_gain_ipw"] + s4["tb_gain_ipw"]))
        h1_x_h4[key] = ev_j

    # Pairwise H2 x H3
    h2_x_h3 = {}
    for m2 in INTERACTION_H2_METHODS:
        for t3 in INTERACTION_H3_TRANSFORMS:
            key = f"{m2}__{t3}"
            m2_mats = h2_mats_cache[(m2, t3)]
            m3_mats = h3_mats_cache[t3]
            if m2_mats is None or m3_mats is None:
                h2_x_h3[key] = {"status": "failed"}
                continue
            joint_m = _concat_feature_blocks(ctx, (m2_mats, m3_mats), np)
            ev_j = _evaluate_candidate_on_cv_context(ctx, joint_m, compute_calibration=False, np=np, sp_stats=sp_stats)
            s2 = stand_h2[key]
            s3 = stand_h3[t3]
            ev_j["interaction_delta_deciding"] = float(ev_j["deciding_gain_ipw"] - (s2["deciding_gain_ipw"] + s3["deciding_gain_ipw"]))
            ev_j["interaction_delta_cs"] = float(ev_j["cs_gain_ipw"] - (s2["cs_gain_ipw"] + s3["cs_gain_ipw"]))
            if ev_j.get("tb_gain_ipw") is not None and s2.get("tb_gain_ipw") is not None and s3.get("tb_gain_ipw") is not None:
                ev_j["interaction_delta_tb"] = float(ev_j["tb_gain_ipw"] - (s2["tb_gain_ipw"] + s3["tb_gain_ipw"]))
            ev_j.update(h3_diag_cache[t3])
            ev_j["max_abs_r_neg_ey_excess_is_tw"] = h2_rneg_cache[(m2, t3)]
            h2_x_h3[key] = ev_j

    # Pairwise H1 x H2 (across smoothers robust_softsign & robust_arctan)
    h1_x_h2 = {}
    for m2 in INTERACTION_H2_METHODS:
        for t3 in ("robust_softsign", "robust_arctan"):
            key = f"{m2}__{t3}"
            m2_mats = h2_mats_cache[(m2, t3)]
            if m2_mats is None:
                h1_x_h2[key] = {"status": "failed"}
                continue
            joint_m = _concat_feature_blocks(ctx, (cache["h1_within_z"], m2_mats), np)
            ev_j = _evaluate_candidate_on_cv_context(ctx, joint_m, compute_calibration=False, np=np, sp_stats=sp_stats)
            s2 = stand_h2[key]
            ev_j["interaction_delta_deciding"] = float(ev_j["deciding_gain_ipw"] - (stand_h1_wz["deciding_gain_ipw"] + s2["deciding_gain_ipw"]))
            ev_j["max_abs_r_neg_ey_excess_is_tw"] = h2_rneg_cache[(m2, t3)]
            h1_x_h2[key] = ev_j

    # Suite 6C: Full-stack 4 (H2) x 8 (H3) x 2 (H4: 2col vs 3col) = 64 combinations + 12 domain-split hybrids
    full_combos = {}
    for m2 in INTERACTION_H2_METHODS:
        for t3 in INTERACTION_H3_TRANSFORMS:
            m2_mats = h2_mats_cache[(m2, t3)]
            m3_mats = h3_mats_cache[t3]
            for h4_opt, h4_blk in (("2col", h4_2_wz), ("3col", cache["h4_within_z"])):
                cid = f"h1_wz__{m2}__{t3}__h4_{h4_opt}"
                if m2_mats is None or m3_mats is None:
                    full_combos[cid] = {"status": "failed", "h2_method": m2, "h3_transform": t3, "h4_option": h4_opt, "macro_handling": "within_economy_z"}
                    continue
                joint_m = _concat_feature_blocks(ctx, (cache["h1_within_z"], h4_blk, m3_mats, m2_mats), np)
                ev_f = _evaluate_candidate_on_cv_context(ctx, joint_m, compute_calibration=True, np=np, sp_stats=sp_stats)
                ev_f.update({
                    "h2_method": m2,
                    "h3_transform": t3,
                    "h4_option": h4_opt,
                    "macro_handling": "within_economy_z",
                    "max_abs_r_neg_ey_excess_is_tw": h2_rneg_cache[(m2, t3)],
                    **h3_diag_cache[t3],
                })
                full_combos[cid] = ev_f

    macro_hybrids = {}
    for m2 in DOMAIN_SPLIT_H2_OPTIONS:
        for macro_sm in DOMAIN_SPLIT_MACRO_SMOOTHER_OPTIONS:
            cid = f"hybrid__h1_wz_{macro_sm}__{m2}__h3_robust_softsign__h4_2col"
            m2_mats = h2_mats_cache[(m2, "robust_softsign")]
            m3_mats = h3_mats_cache["robust_softsign"]
            h1_sm_blk = {sp: cache["h1_smoothed"][sp][macro_sm] for sp in ("cs", "tb") if ctx["splits"][sp]["status"] == "ok"}
            joint_m = _concat_feature_blocks(ctx, (h1_sm_blk, h4_2_wz, m3_mats, m2_mats), np) if (m2_mats and m3_mats) else None
            if joint_m is None:
                macro_hybrids[cid] = {"status": "failed", "h2_method": m2, "h3_transform": "robust_softsign", "h4_option": "2col", "macro_handling": f"within_economy_z_plus_{macro_sm}"}
                continue
            ev_h = _evaluate_candidate_on_cv_context(ctx, joint_m, compute_calibration=True, np=np, sp_stats=sp_stats)
            ev_h.update({
                "h2_method": m2,
                "h3_transform": "robust_softsign",
                "h4_option": "2col",
                "macro_handling": f"within_economy_z_plus_{macro_sm}",
                "max_abs_r_neg_ey_excess_is_tw": h2_rneg_cache[(m2, "robust_softsign")],
                **h3_diag_cache["robust_softsign"],
            })
            macro_hybrids[cid] = ev_h

    meta_view = {
        "n_rows": ctx["n_rows"],
        "n_companies": ctx["n_companies"],
        "n_tw_companies": ctx["n_tw_companies"],
        "n_us_companies": ctx["n_us_companies"],
        "cs_n_eff_kish": ctx["splits"]["cs"]["n_eff_kish"],
        "tb_n_eff_kish": ctx["splits"]["tb"]["n_eff_kish"],
    }
    return {
        "suite6b": {
            "status": "ok",
            **meta_view,
            "standalone": {
                "h1_raw": stand_h1_raw,
                "h1_within_z": stand_h1_wz,
                "h1_within_z_macro_softsign": stand_h1_sm,
                "h4_2col_raw": stand_h4_2_raw,
                "h4_2col_within_z": stand_h4_2_wz,
                "h4_3col_within_z": stand_h4_3_wz,
                "h3_ratios": stand_h3,
                "h2_earnings_yield": stand_h2,
            },
            "h1_x_h4": h1_x_h4,
            "h2_x_h3": h2_x_h3,
            "h1_x_h2": h1_x_h2,
        },
        "suite6c": {
            "status": "ok",
            **meta_view,
            "full_factorial_64": full_combos,
            "domain_split_macro_hybrids_12": macro_hybrids,
        },
    }


def _evaluate_panel_b_view(rows_view, entity_master_rows, feasible_pool_overrides, macro_series_by_eco, *, tier, horizon_months, np, sp_stats):
    """Suite 6D: US deep SEC heavy-tail Panel B (`3 x 8 x 2 = 48` combinations) with explicit small-N `n < 30` Hazard #6 scope qualifier. Pure function."""
    us_macro = ("imf_gov_debt_gdp",)
    yield_cols = PANEL_A_H4_YIELD_COLS_3
    req_macro = tuple(dict.fromkeys(us_macro + yield_cols))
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
        macro_series_by_eco,
        tier=tier,
        horizon_months=horizon_months,
        macro_cols=req_macro,
        raw_cols=req_all,
        np=np,
    )
    if ctx["status"] != "ok":
        return {"status": ctx["status"], "scope_qualifier": "us_subgroup_exploratory_n_lt_30_hazard6", "n_rows": len(pb_rows)}

    cache = _precompute_panel_caches(
        ctx,
        us_macro,
        yield_cols,
        PANEL_B_US_SEC_RATIO_COLS,
        PANEL_B_H2_METHODS,
        INTERACTION_H3_TRANSFORMS,
        np,
        sp_stats,
    )
    h4_2_wz = _slice_h4_2col(cache["h4_within_z"])
    h3_mats_cache = {}
    h3_diag_cache = {}
    for t3 in INTERACTION_H3_TRANSFORMS:
        h3_mats_cache[t3], h3_diag_cache[t3] = _extract_ratio_mats_and_diag(cache, t3, ctx)
    h2_mats_cache = {}
    for m2 in PANEL_B_H2_METHODS:
        for t3 in INTERACTION_H3_TRANSFORMS:
            h2_mats_cache[(m2, t3)], _ = _extract_h2_mats(cache, (m2, t3), ctx)

    combos = {}
    for m2 in PANEL_B_H2_METHODS:
        for t3 in INTERACTION_H3_TRANSFORMS:
            m2_mats = h2_mats_cache[(m2, t3)]
            m3_mats = h3_mats_cache[t3]
            for h4_opt, h4_blk in (("2col", h4_2_wz), ("3col", cache["h4_within_z"])):
                cid = f"us_sec__{m2}__{t3}__h4_{h4_opt}"
                if m2_mats is None or m3_mats is None:
                    combos[cid] = {"status": "failed", "h2_method": m2, "h3_transform": t3, "h4_option": h4_opt}
                    continue
                joint_m = _concat_feature_blocks(ctx, (cache["h1_within_z"], h4_blk, m3_mats, m2_mats), np)
                ev = _evaluate_candidate_on_cv_context(ctx, joint_m, compute_calibration=True, np=np, sp_stats=sp_stats)
                ev.update({"h2_method": m2, "h3_transform": t3, "h4_option": h4_opt, **h3_diag_cache[t3]})
                combos[cid] = ev

    return {
        "status": "ok",
        "scope_qualifier": "us_subgroup_exploratory_n_lt_30_hazard6",
        "n_rows": ctx["n_rows"],
        "n_companies": ctx["n_companies"],
        "cs_n_eff_kish": ctx["splits"]["cs"]["n_eff_kish"],
        "tb_n_eff_kish": ctx["splits"]["tb"]["n_eff_kish"],
        "tb_status": ctx["splits"]["tb"]["status"],
        "combos_48": combos,
    }


def _summarize_suite6c_cross_view(suite6c_by_view):
    """Builds cross-view aggregate rankings over all `5` Panel A views with explicit structural safety gate booleans. Pure function."""
    first_view = next((v for v in VIEW_KEYS if suite6c_by_view[v].get("status") == "ok"), None)
    if first_view is None:
        return []
    combo_ids = list(suite6c_by_view[first_view]["full_factorial_64"].keys()) + list(suite6c_by_view[first_view]["domain_split_macro_hybrids_12"].keys())

    summaries = []
    for cid in combo_ids:
        per_view = {}
        ok_all = True
        dec_gains = []
        cs_gains = []
        tb_gains = []
        max_within_eco = 0.0
        max_vif = 0.0
        max_r2_lin = -1.0
        max_r2_quad = -1.0
        ties_sum = 0
        rhos = []
        levs = []
        tail_rats = []
        ct_corrs = []
        meta_ref = None

        for vkey in VIEW_KEYS:
            vdoc = suite6c_by_view[vkey]
            rec = vdoc["full_factorial_64"].get(cid) or vdoc["domain_split_macro_hybrids_12"].get(cid)
            if rec is None or rec.get("status") != "ok":
                ok_all = False
                break
            if meta_ref is None:
                meta_ref = rec
            per_view[vkey] = rec["deciding_gain_ipw"]
            dec_gains.append(rec["deciding_gain_ipw"])
            cs_gains.append(rec["cs_gain_ipw"])
            if rec.get("tb_gain_ipw") is not None:
                tb_gains.append(rec["tb_gain_ipw"])
            if rec.get("max_cond_within_eco") is not None:
                max_within_eco = max(max_within_eco, rec["max_cond_within_eco"])
            if rec.get("max_vif_pooled") is not None:
                max_vif = max(max_vif, rec["max_vif_pooled"])
            if rec.get("max_r2_is_tw_linear") is not None:
                max_r2_lin = max(max_r2_lin, rec["max_r2_is_tw_linear"])
            if rec.get("max_r2_is_tw_quadratic") is not None:
                max_r2_quad = max(max_r2_quad, rec["max_r2_is_tw_quadratic"])
            ties_sum += int(rec.get("total_boundary_ties") or 0)
            if rec.get("min_spearman_rho") is not None:
                rhos.append(rec["min_spearman_rho"])
            if rec.get("max_leverage_share") is not None:
                levs.append(rec["max_leverage_share"])
            if rec.get("min_tail_distinct_ratio_outside_p01_p99") is not None:
                tail_rats.append(rec["min_tail_distinct_ratio_outside_p01_p99"])
            if rec.get("min_cross_time_median_spearman") is not None:
                ct_corrs.append(rec["min_cross_time_median_spearman"])

        if not ok_all:
            summaries.append({"combo_id": cid, "status": "incomplete_across_views"})
            continue

        h1_cal = suite6c_by_view["h1"]["full_factorial_64"].get(cid) or suite6c_by_view["h1"]["domain_split_macro_hybrids_12"].get(cid)
        cal_h1 = h1_cal.get("calibration_summary") or {}

        gate_no_singularity = max_within_eco < 50.0
        gate_no_boundary_ties = ties_sum == 0
        gate_monotonic = (min(rhos) >= 0.9999) if rhos else False
        gate_cross_time = (min(ct_corrs) >= 0.85) if ct_corrs else False
        gate_low_exchange_leak = (max_r2_lin < 0.05) and (max_r2_quad < 0.15)
        gate_bounded_leverage = (max(levs) < 0.05) if levs else False
        gate_tail_distinct = (min(tail_rats) >= 0.99) if tail_rats else True
        passes_all = (
            gate_no_singularity
            and gate_no_boundary_ties
            and gate_monotonic
            and gate_cross_time
            and gate_low_exchange_leak
            and gate_bounded_leverage
            and gate_tail_distinct
        )

        summaries.append({
            "combo_id": cid,
            "status": "ok",
            "h2_method": meta_ref["h2_method"],
            "h3_transform": meta_ref["h3_transform"],
            "h4_option": meta_ref["h4_option"],
            "macro_handling": meta_ref["macro_handling"],
            "mean_deciding_gain_5views": math.fsum(dec_gains) / len(dec_gains),
            "min_deciding_gain_5views": min(dec_gains),
            "mean_cs_gain_5views": math.fsum(cs_gains) / len(cs_gains),
            "mean_tb_gain_5views": math.fsum(tb_gains) / len(tb_gains),
            "deciding_gain_by_view": per_view,
            "max_cond_within_eco": max_within_eco,
            "max_vif_pooled": max_vif,
            "max_r2_is_tw_linear": max_r2_lin,
            "max_r2_is_tw_quadratic": max_r2_quad,
            "total_boundary_ties": ties_sum,
            "min_spearman_rho": (min(rhos) if rhos else None),
            "min_cross_time_median_spearman": (min(ct_corrs) if ct_corrs else None),
            "max_leverage_share": (max(levs) if levs else None),
            "min_tail_distinct_ratio": (min(tail_rats) if tail_rats else None),
            "h1_m_cov95_tw": ((cal_h1.get("m_tw") or {}).get("cov95")),
            "h1_m_cov95_us": ((cal_h1.get("m_us") or {}).get("cov95")),
            "h1_w_cov95_tw": ((cal_h1.get("w_pos_tw") or {}).get("cov95")),
            "h1_w_cov95_us": ((cal_h1.get("w_pos_us") or {}).get("cov95")),
            "structural_gates": {
                "no_within_economy_singularity": gate_no_singularity,
                "zero_boundary_clipping": gate_no_boundary_ties,
                "monotonic_order_preserved": gate_monotonic,
                "cross_time_level_preserved": gate_cross_time,
                "low_stealth_exchange_leakage": gate_low_exchange_leak,
                "bounded_outlier_leverage": gate_bounded_leverage,
                "extreme_tail_distinct_preserved": gate_tail_distinct,
                "passes_all_structural_gates": passes_all,
            },
        })

    summaries.sort(
        key=lambda d: (
            not (d.get("structural_gates", {}).get("passes_all_structural_gates", False)),
            -(d.get("mean_deciding_gain_5views", -1e9)),
            d.get("combo_id", ""),
        )
    )
    return summaries


def _summarize_suite6d_cross_view(suite6d_by_view):
    """Builds cross-view summary for Panel B (US SEC exploratory) keeping 4 dual-CV views (`tier1,h1,h12,h36`) separate from CS-only `h60`. Pure function."""
    dual_views = ("tier1", "h1", "h12", "h36")
    if suite6d_by_view["h1"].get("status") != "ok":
        return []
    combo_ids = list(suite6d_by_view["h1"]["combos_48"].keys())
    summaries = []
    for cid in combo_ids:
        ok_dual = True
        dual_gains = []
        per_view = {}
        max_w_us = 0.0
        ties_sum = 0
        rhos = []
        levs = []
        tail_rats = []
        ct_corrs = []
        meta_ref = None
        for vkey in dual_views:
            rec = suite6d_by_view[vkey].get("combos_48", {}).get(cid)
            if rec is None or rec.get("status") != "ok":
                ok_dual = False
                break
            meta_ref = meta_ref or rec
            per_view[vkey] = rec["deciding_gain_ipw"]
            dual_gains.append(rec["deciding_gain_ipw"])
            if rec.get("max_cond_within_us") is not None:
                max_w_us = max(max_w_us, rec["max_cond_within_us"])
            ties_sum += int(rec.get("total_boundary_ties") or 0)
            if rec.get("min_spearman_rho") is not None:
                rhos.append(rec["min_spearman_rho"])
            if rec.get("max_leverage_share") is not None:
                levs.append(rec["max_leverage_share"])
            if rec.get("min_tail_distinct_ratio_outside_p01_p99") is not None:
                tail_rats.append(rec["min_tail_distinct_ratio_outside_p01_p99"])
            if rec.get("min_cross_time_median_spearman") is not None:
                ct_corrs.append(rec["min_cross_time_median_spearman"])

        if not ok_dual:
            summaries.append({"combo_id": cid, "status": "incomplete_dual_cv"})
            continue
        rec_h60 = suite6d_by_view["h60"].get("combos_48", {}).get(cid)
        h60_cs = rec_h60.get("cs_gain_ipw") if (rec_h60 and rec_h60.get("status") == "ok") else None

        passes_gates = (
            max_w_us < 50.0
            and ties_sum == 0
            and ((min(rhos) >= 0.9999) if rhos else False)
            and ((min(ct_corrs) >= 0.85) if ct_corrs else False)
            and ((max(levs) < 0.05) if levs else False)
            and ((min(tail_rats) >= 0.99) if tail_rats else True)
        )
        summaries.append({
            "combo_id": cid,
            "status": "ok",
            "scope_qualifier": "us_subgroup_exploratory_n_lt_30_hazard6",
            "h2_method": meta_ref["h2_method"],
            "h3_transform": meta_ref["h3_transform"],
            "h4_option": meta_ref["h4_option"],
            "mean_deciding_gain_dual_cv_4views": math.fsum(dual_gains) / len(dual_gains),
            "min_deciding_gain_dual_cv_4views": min(dual_gains),
            "h60_cs_only_gain_ipw": h60_cs,
            "deciding_gain_dual_cv_by_view": per_view,
            "max_cond_within_us": max_w_us,
            "total_boundary_ties": ties_sum,
            "min_spearman_rho": (min(rhos) if rhos else None),
            "min_cross_time_median_spearman": (min(ct_corrs) if ct_corrs else None),
            "max_leverage_share": (max(levs) if levs else None),
            "min_tail_distinct_ratio": (min(tail_rats) if tail_rats else None),
            "passes_structural_gates": passes_gates,
        })
    summaries.sort(
        key=lambda d: (
            not d.get("passes_structural_gates", False),
            -(d.get("mean_deciding_gain_dual_cv_4views", -1e9)),
            d.get("combo_id", ""),
        )
    )
    return summaries


def _evaluate_single_view_worker(task_payload):
    """Evaluates Suites 6A–6D for a single `(quadrant, view)` inside an isolated worker process. Pure given payload."""
    if str(PIPELINE_DIR) not in sys.path:
        sys.path.insert(0, str(PIPELINE_DIR))
    os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    np, sp_stats, _sp_opt, _mlp = _require_scientific_stack()
    t0 = time.perf_counter()
    vkey = task_payload["vkey"]
    vrows = task_payload["vrows"]
    entity_master_rows = task_payload["entity_master_rows"]
    feasible_pool_overrides = task_payload["feasible_pool_overrides"]
    m_series = task_payload["macro_series"]
    tier_v = "tier1" if vkey == "tier1" else "tier2"
    h_v = 1 if vkey == "tier1" else int(vkey[1:])

    s6a_v = _evaluate_suite6a_view(
        vrows,
        entity_master_rows,
        feasible_pool_overrides,
        m_series,
        tier=tier_v,
        horizon_months=h_v,
        np=np,
        sp_stats=sp_stats,
    )
    pa_v = _evaluate_panel_a_suites_view(
        vrows,
        entity_master_rows,
        feasible_pool_overrides,
        m_series,
        tier=tier_v,
        horizon_months=h_v,
        np=np,
        sp_stats=sp_stats,
    )
    s6d_v = _evaluate_panel_b_view(
        vrows,
        entity_master_rows,
        feasible_pool_overrides,
        m_series,
        tier=tier_v,
        horizon_months=h_v,
        np=np,
        sp_stats=sp_stats,
    )
    return vkey, s6a_v, pa_v["suite6b"], pa_v["suite6c"], s6d_v, float(time.perf_counter() - t0)


def run_stage5_cross_hazard_interaction_diagnostics(
    *,
    data_dir,
    pipeline_dir,
    score_quadrants_arg="authorized",
    max_workers=5,
):
    """Runs dual-CV cross-hazard interaction Suites 6A–6D strictly on ledger-authorized open quadrants. Pure given files on disk."""
    _require_scientific_stack()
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

    macro_cols_needed = tuple(dict.fromkeys(PANEL_A_H1_MACRO_COLS + PANEL_A_H4_YIELD_COLS_3))
    macro_series_by_cutoff = {}
    scored_quadrants_out = {}
    workers = max(1, min(int(max_workers), len(VIEW_KEYS), os.cpu_count() or 1))

    for q_id in score_quadrants:
        cut_m = "2018-12" if q_id.endswith("_18") else "2022-12"
        if cut_m not in macro_series_by_cutoff:
            macro_series_by_cutoff[cut_m] = load_precutoff_macro_series_by_economy(
                aligned_p / "macro_monthly_panel.tsv",
                cutoff_month=cut_m,
                columns=macro_cols_needed,
            )
        m_series = macro_series_by_cutoff[cut_m]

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

        results_by_view = {}
        if workers > 1 and len(tasks) > 1:
            mp_ctx = multiprocessing.get_context("fork") if hasattr(os, "fork") else multiprocessing.get_context()
            with concurrent.futures.ProcessPoolExecutor(max_workers=workers, mp_context=mp_ctx) as pool:
                fut_map = {pool.submit(_evaluate_single_view_worker, t): t["vkey"] for t in tasks}
                for fut in concurrent.futures.as_completed(fut_map):
                    vkey_r, s6a_r, s6b_r, s6c_r, s6d_r, dt = fut.result()
                    results_by_view[vkey_r] = (s6a_r, s6b_r, s6c_r, s6d_r)
                    print(f"[{q_id} {vkey_r}] completed in {dt:.1f}s", flush=True)
        else:
            for t in tasks:
                vkey_r, s6a_r, s6b_r, s6c_r, s6d_r, dt = _evaluate_single_view_worker(t)
                results_by_view[vkey_r] = (s6a_r, s6b_r, s6c_r, s6d_r)
                print(f"[{q_id} {vkey_r}] completed in {dt:.1f}s", flush=True)

        s6a = {vkey: results_by_view[vkey][0] for vkey in VIEW_KEYS}
        s6b = {vkey: results_by_view[vkey][1] for vkey in VIEW_KEYS}
        s6c = {vkey: results_by_view[vkey][2] for vkey in VIEW_KEYS}
        s6d = {vkey: results_by_view[vkey][3] for vkey in VIEW_KEYS}

        scored_quadrants_out[q_id] = {
            "cutoff_month": cut_m,
            "suite6a_single_hazard_dual_cv": s6a,
            "suite6b_pairwise_interactions_panel_a": s6b,
            "suite6c_full_stack_factorial_panel_a": s6c,
            "suite6c_cross_view_summary": _summarize_suite6c_cross_view(s6c),
            "suite6d_us_deep_sec_panel_b": s6d,
            "suite6d_cross_view_summary": _summarize_suite6d_cross_view(s6d),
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
        "scored_authorized_quadrants": scored_quadrants_out,
        "suite5_all_quadrant_value_free_matrix": loaded["suite5_matrix"],
    }
    assert_no_private_identifiers(report)
    payload_str = json.dumps(report, indent=2, sort_keys=True)
    if HOME_LEAK_RE.search(payload_str) or "C:\\Users\\" in payload_str:
        raise LockViolationError("Personal home path leaked into serialized cross-hazard diagnostics payload")
    return report


def _print_compact_summary(report):
    """Prints a concise aggregate-only summary to stdout (zero prices, tickers, or entity_ids). Pure printer."""
    sb = report["scope_boundaries_enforced"]
    print(
        f"Stage5 Cross-Hazard Benchmark: authorized_scored={sb['scored_open_quadrants']}, "
        f"closed_open={sb['closed_open_quadrants']}, locked_test_rows_read={sb['locked_test_rows_read']}, "
        f"post_2018_value_rows_stored={sb['post_2018_value_rows_stored']}"
    )
    for q_id, q_doc in report["scored_authorized_quadrants"].items():
        top5 = [x for x in q_doc["suite6c_cross_view_summary"] if x.get("status") == "ok"][:5]
        print(f"  [{q_id}] Panel A top5 cross-view full-stack combinations:")
        for row in top5:
            g = row["structural_gates"]["passes_all_structural_gates"]
            print(
                f"    {row['combo_id']}: mean_dec={row['mean_deciding_gain_5views']:+.5f}, "
                f"cs={row['mean_cs_gain_5views']:+.5f}, tb={row['mean_tb_gain_5views']:+.5f}, "
                f"max_within_cond={row['max_cond_within_eco']:.2f}, r2_quad={row['max_r2_is_tw_quadratic']:.4f}, "
                f"ties={row['total_boundary_ties']}, gates={g}"
            )


def main(argv=None):
    """CLI entrypoint running Stage 5 dual-CV cross-hazard interaction diagnostics and writing JSON output."""
    parser = argparse.ArgumentParser(description="Run Stage 5 dual-CV cross-hazard interaction diagnostics strictly on ledger-authorized quadrants.")
    parser.add_argument("--data-dir", default="", help="Optional Data Downloads/Pipeline data override.")
    parser.add_argument("--pipeline-dir", default="", help="Optional Data pipeline directory override.")
    parser.add_argument("--output-json", "--output", dest="output_json", default="", help="Output JSON path (defaults to processed/diagnostics/stage5_cross_hazard_interaction_diagnostics.json).")
    parser.add_argument("--score-quadrants", default="authorized", help="Quadrants to score ('authorized' default, or comma-separated authorized quadrant IDs).")
    parser.add_argument("--max-workers", type=int, default=5, help="Bounded worker process count across views (clamped to [1, min(5, cpu_count)]).")
    args = parser.parse_args(argv)

    repo_root = find_repo_root(Path(__file__).resolve())
    paths = build_project_paths(repo_root)
    data_dir = Path(args.data_dir).resolve() if args.data_dir else paths["pipeline_data_dir"]
    pipeline_dir = Path(args.pipeline_dir).resolve() if args.pipeline_dir else paths["pipeline_dir"]
    out_path = Path(args.output_json).resolve() if args.output_json else (data_dir / "processed" / "diagnostics" / "stage5_cross_hazard_interaction_diagnostics.json")

    report = run_stage5_cross_hazard_interaction_diagnostics(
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
