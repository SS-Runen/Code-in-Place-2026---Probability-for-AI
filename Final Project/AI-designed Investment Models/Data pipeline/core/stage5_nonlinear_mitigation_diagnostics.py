"""Reusable lock-compliant Stage 5 Suite 10 exploratory diagnostics probing nonlinear smoothing (`H3`), exchange-identity `is_TW` leakage (`H1`/`H2`), causal regime extrapolation, and `D4b` (`pw` vs `pw_lin_iso`) architecture on open `Q1_18` (`<= 2018-12`).

Evaluates internal open-`Q1_18` exploratory cross-validation and pre-2018 regime splits across linear ridge, quadratic splines (`SplineTransformer + Ridge`), gradient-boosted trees (`HistGradientBoostingRegressor`), and neural networks (`MLPRegressor`), plus linear and nonlinear `is_TW` probes (`LogisticRegression`, `HistGradientBoostingClassifier`, `MLPClassifier`), with zero access to locked test splits (`Q2`/`Q4`) or sealed post-2018 quadrants (`G1-17` `2019-2026`), zero `d02_preregistration_v2.json` locks, zero `evaluate-value` verdicts, zero private identifiers, and zero personal home paths.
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
import warnings
from pathlib import Path

PIPELINE_DIR = Path(__file__).resolve().parents[1]
if str(PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(PIPELINE_DIR))

from core.calibration_diagnostics import _require_scientific_stack, assert_no_private_identifiers
from core.locks import LockViolationError
from core.paths import build_project_paths, find_repo_root
from core.scoring import compute_ipw_company_mean_score, compute_realized_stratum_ipw_weights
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
    LOCKED_WINDOW,
    _compute_global_w5_z_pair,
    _load_global_month_series,
)
from core.stage5_mitigation_selection_and_window_diagnostics import (
    _build_h2_with_extended_h3,
    _build_macro_matrix_from_window_cache,
    _prepare_fixed_and_causal_window_stats,
    _row_month_str,
    apply_extended_hazard3_transform,
    fit_and_score_heteroscedastic_scale_diagnostic,
)
from core.stage5_selective_smoothing_and_h2_confidence_diagnostics import (
    PANEL_A_EXT_GLOBAL_MACRO_COLS,
    PANEL_A_EXT_MACRO_10,
    PANEL_A_EXT_WITHIN_MACRO_COLS,
    PANEL_A_MACRO_6,
    PANEL_B_RATIO_COLS,
    _attach_scale_cov_and_empty_het,
    _pool_multiview_company_means,
    compute_fast_pit_coverages_50_90_95,
    compute_ipw_accuracy_and_calibration,
    compute_paired_comparison_with_confidence,
    precompute_inner_ridge_target_cache,
    run_4method_selection_audit,
    select_inner_cv_ridge_lambda_from_cache,
)
from stages.stage3_evaluate import (
    LN10,
    _estimate_fold_student_t_df,
    _month_to_int,
    _student_t_log10_pdf,
)

SUITE10_SEED = 20261218
SUITE10_RIDGE_GRID = (1.0, 10.0, 100.0, 500.0, 2000.0, 10000.0)
SUITE10_RATIO_SMOOTHERS = (
    "raw_z",
    "robust_softsign",
    "robust_softsign_c3",
    "robust_arctan",
    "yeo_johnson_softsign",
)
OPTION_MA_LOCKED_MACRO_SMOOTH_COLS = frozenset({
    "epu_global_index",
    "home_m2_12m_pct",
    "bis_credit_priv_gdp_adj_a",
    "us_treasury_deficit_outlay_pct",
})
SUITE10_MACRO_POLICIES = (
    ("macro_option_ma", 1, OPTION_MA_LOCKED_MACRO_SMOOTH_COLS, "robust_softsign"),
    ("macro_none", 0, frozenset(), "unsmoothed"),
    ("macro_all_c3_softsign", 1, None, "robust_softsign_c3"),
    ("macro_all_softsign", 1, None, "robust_softsign"),
)
STANDALONE_VAL_SYMMETRIC_RATIOS = ("book_to_market", "trailing_12m_div_yield")
SUITE10_NONLINEAR_MODELS = ("ridge_linear", "spline_ridge", "hgb", "mlp")
SUITE10_H2_NONLINEAR_MODES = ("sc", "pw_lin_iso", "pw_unconstrained")
SUITE10C_SINGLE_WITHIN_MACROS = (
    "imf_gov_revenue_gdp",
    "imf_gov_debt_gdp",
    "imf_current_account_gdp",
    "imf_gov_balance_gdp",
    "gpr_home_country_index",
    "home_10y_yield",
    "home_yield_curve",
    "home_cb_balance_sheet_12m_pct",
    "home_credit_spread",
    "home_m2_12m_pct",
    "imf_cpi_annual_pct",
)
SUITE10C_SINGLE_GLOBAL_MACROS = ("ecb_ciss_monthly", "epu_global_index")


def _require_nonlinear_stack():
    """Lazily imports numpy, scipy, and scikit-learn nonlinear regressors/classifiers cleanly."""
    np, sp_stats, sp_opt, MLPRegressor = _require_scientific_stack()
    try:
        from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
        from sklearn.exceptions import ConvergenceWarning
        from sklearn.linear_model import LogisticRegression
        from sklearn.metrics import brier_score_loss, roc_auc_score
        from sklearn.neural_network import MLPClassifier
        from sklearn.preprocessing import SplineTransformer
    except ImportError as exc:
        raise RuntimeError(
            "stage5_nonlinear_mitigation_diagnostics requires Python 3.14.X with scikit-learn >= 1.5 installed"
        ) from exc
    return {
        "np": np,
        "sp_stats": sp_stats,
        "sp_opt": sp_opt,
        "MLPRegressor": MLPRegressor,
        "HistGradientBoostingRegressor": HistGradientBoostingRegressor,
        "HistGradientBoostingClassifier": HistGradientBoostingClassifier,
        "MLPClassifier": MLPClassifier,
        "LogisticRegression": LogisticRegression,
        "SplineTransformer": SplineTransformer,
        "roc_auc_score": roc_auc_score,
        "brier_score_loss": brier_score_loss,
        "ConvergenceWarning": ConvergenceWarning,
    }


def score_option2a_predictions_both_scales(
    r_m_cal,
    r_z_cal_pos,
    S_cal,
    pos_cal_mask,
    w_tr,
    pred_m_te,
    pred_z_te,
    S_te,
    m_te,
    w_te,
    *,
    fixed_m_df,
    scale_ridge=10.0,
    var_floor=1e-6,
    var_m_homo_override=None,
    var_z_homo_override=None,
    np=None,
    sp_stats=None,
):
    """Scores arbitrary continuous mean/volatility predictions under exact Option 2A Student-t(m) + Hurdle-LogNormal(w) across both `homo` and zero-`is_TW` `het` residual scales. Pure function."""
    if np is None or sp_stats is None:
        np, sp_stats, _, _ = _require_scientific_stack()

    r_m_a = np.asarray(r_m_cal, dtype=np.float64).ravel()
    r_z_a = np.asarray(r_z_cal_pos, dtype=np.float64).ravel()
    S_cal_a = np.asarray(S_cal, dtype=np.float64)
    pos_cal_a = np.asarray(pos_cal_mask, dtype=bool).ravel()
    w_tr_a = np.asarray(w_tr, dtype=np.float64).ravel()
    pred_m_a = np.asarray(pred_m_te, dtype=np.float64).ravel()
    pred_z_a = np.asarray(pred_z_te, dtype=np.float64).ravel()
    S_te_a = np.asarray(S_te, dtype=np.float64)
    m_te_a = np.asarray(m_te, dtype=np.float64).ravel()
    w_te_a = np.asarray(w_te, dtype=np.float64).ravel()

    n_cal = int(r_m_a.size)
    n_te = int(m_te_a.size)
    n_tr = int(w_tr_a.size)
    n_zero = int(n_tr - np.sum(w_tr_a > 0.0))
    p0 = (n_zero + 0.5) / (n_tr + 1.0)
    nu_m = float(fixed_m_df)

    if var_m_homo_override is not None:
        var_m_homo = max(float(var_m_homo_override), float(var_floor))
    else:
        scale_sq = max(float(np.mean(r_m_a * r_m_a)) * max(0.25, (nu_m - 2.0) / nu_m), float(var_floor))
        for _ in range(40):
            tau = (nu_m + 1.0) / (nu_m + (r_m_a * r_m_a) / scale_sq)
            new_sq = max(float(np.mean(tau * (r_m_a * r_m_a)) / max(1e-12, float(np.mean(tau)))), float(var_floor))
            if abs(new_sq - scale_sq) <= 1e-12:
                scale_sq = new_sq
                break
            scale_sq = new_sq
        var_m_homo = scale_sq

    if var_z_homo_override is not None:
        var_z_homo = max(float(var_z_homo_override), float(var_floor))
    else:
        var_z_homo = max(float(np.mean(r_z_a * r_z_a)), float(var_floor)) if r_z_a.size else float(var_floor)

    mu_s = S_cal_a.mean(axis=0)
    sd_s = S_cal_a.std(axis=0)
    sd_s = np.where(sd_s < 1e-12, 1.0, sd_s)
    Zs_cal = (S_cal_a - mu_s[None, :]) / sd_s[None, :]
    Zs_te = (S_te_a - mu_s[None, :]) / sd_s[None, :]
    q_s = int(Zs_cal.shape[1])
    eye_s = float(scale_ridge) * np.eye(q_s, dtype=np.float64)

    log_abs_rm = 0.5 * np.log((r_m_a * r_m_a) + 1e-8)
    mu_lm0 = float(np.mean(log_abs_rm))
    Zs_cal_mean = Zs_cal.mean(axis=0)
    Zs_cal_c = Zs_cal - Zs_cal_mean[None, :]
    beta_sm = np.linalg.solve((Zs_cal_c.T @ Zs_cal_c) + eye_s, Zs_cal_c.T @ (log_abs_rm - mu_lm0))
    raw_log_sm_cal = np.clip(Zs_cal_c @ beta_sm, -1.4, 1.4)
    raw_log_sm_te = np.clip((Zs_te - Zs_cal_mean[None, :]) @ beta_sm, -1.4, 1.4)
    mult_m_cal = np.clip(np.exp(raw_log_sm_cal), 0.25, 4.0)
    mult_m_te = np.clip(np.exp(raw_log_sm_te), 0.25, 4.0)

    norm_r_sq = (r_m_a * r_m_a) / (mult_m_cal * mult_m_cal)
    v_m0 = max(float(var_m_homo), float(var_floor))
    for _ in range(10):
        u_em = (nu_m + 1.0) / (nu_m + (norm_r_sq / v_m0))
        v_m0 = max(float(np.mean(u_em * norm_r_sq)), float(var_floor))
    var_m_te_i = v_m0 * (mult_m_te * mult_m_te)

    Zs_pos = Zs_cal[pos_cal_a]
    if int(np.sum(pos_cal_a)) >= max(4, q_s + 2) and r_z_a.size == int(np.sum(pos_cal_a)):
        log_abs_rz = 0.5 * np.log((r_z_a * r_z_a) + 1e-8)
        mu_lz0 = float(np.mean(log_abs_rz))
        Zs_pos_mean = Zs_pos.mean(axis=0)
        Zs_pos_c = Zs_pos - Zs_pos_mean[None, :]
        beta_sz = np.linalg.solve((Zs_pos_c.T @ Zs_pos_c) + eye_s, Zs_pos_c.T @ (log_abs_rz - mu_lz0))
        raw_log_sz_cal = np.clip(Zs_pos_c @ beta_sz, -1.4, 1.4)
        raw_log_sz_te = np.clip((Zs_te - Zs_pos_mean[None, :]) @ beta_sz, -1.4, 1.4)
        mult_z_cal = np.clip(np.exp(raw_log_sz_cal), 0.25, 4.0)
        mult_z_te = np.clip(np.exp(raw_log_sz_te), 0.25, 4.0)
        v_z0 = max(float(np.mean((r_z_a / mult_z_cal) ** 2)), float(var_floor))
        var_z_te_i = v_z0 * (mult_z_te * mult_z_te)
    else:
        var_z_te_i = np.full(n_te, var_z_homo, dtype=np.float64)

    err_m_te = m_te_a - pred_m_a
    m_log10_homo = _student_t_log10_pdf(err_m_te, nu_m, var_m_homo)
    m_log10_het = _student_t_log10_pdf(err_m_te, nu_m, var_m_te_i)

    pos_te = w_te_a > 0.0
    w_log10_homo = np.full(n_te, math.log10(p0), dtype=np.float64)
    w_log10_het = np.full(n_te, math.log10(p0), dtype=np.float64)
    if np.any(pos_te):
        z_obs = np.log(w_te_a[pos_te])
        ll_pos_ho = -z_obs - 0.5 * math.log(2.0 * math.pi * var_z_homo) - 0.5 * ((z_obs - pred_z_a[pos_te]) ** 2) / var_z_homo
        w_log10_homo[pos_te] = math.log10(1.0 - p0) + (ll_pos_ho / LN10)
        vz_pos = var_z_te_i[pos_te]
        ll_pos_he = -z_obs - 0.5 * np.log(2.0 * math.pi * vz_pos) - 0.5 * ((z_obs - pred_z_a[pos_te]) ** 2) / vz_pos
        w_log10_het[pos_te] = math.log10(1.0 - p0) + (ll_pos_he / LN10)

    pit_m_homo = sp_stats.t.cdf(err_m_te / math.sqrt(var_m_homo), df=nu_m)
    pit_m_het = sp_stats.t.cdf(err_m_te / np.sqrt(var_m_te_i), df=nu_m)
    pit_w_homo = sp_stats.norm.cdf((np.log(w_te_a[pos_te]) - pred_z_a[pos_te]) / math.sqrt(var_z_homo)) if np.any(pos_te) else np.zeros(0, dtype=np.float64)
    pit_w_het = sp_stats.norm.cdf((np.log(w_te_a[pos_te]) - pred_z_a[pos_te]) / np.sqrt(var_z_te_i[pos_te])) if np.any(pos_te) else np.zeros(0, dtype=np.float64)

    pred_w_med = np.exp(np.clip(pred_z_a, -20.0, 20.0))
    pred_w_mean_homo = (1.0 - p0) * np.exp(np.clip(pred_z_a + 0.5 * var_z_homo, -20.0, 20.0))
    pred_w_mean_het = (1.0 - p0) * np.exp(np.clip(pred_z_a + 0.5 * var_z_te_i, -20.0, 20.0))
    return {
        "homo_joint_log10": m_log10_homo + w_log10_homo,
        "homo_m_log10": m_log10_homo,
        "homo_w_log10": w_log10_homo,
        "het_joint_log10": m_log10_het + w_log10_het,
        "het_m_log10": m_log10_het,
        "het_w_log10": w_log10_het,
        "pit_m_homo": pit_m_homo,
        "pit_m_het": pit_m_het,
        "pit_w_homo": pit_w_homo,
        "pit_w_het": pit_w_het,
        "pos_te_mask": pos_te,
        "pred_m": pred_m_a,
        "pred_z_te": pred_z_a,
        "pred_w_med": pred_w_med,
        "pred_w_mean_homo": pred_w_mean_homo,
        "pred_w_mean_het": pred_w_mean_het,
        "p0_hat": p0,
        "var_m_homo": float(var_m_homo),
        "var_z_homo": float(var_z_homo),
        "var_m_het": var_m_te_i,
        "var_z_het": var_z_te_i,
        "nu_m": float(nu_m),
    }


def _build_spline_feature_pair(X_sym_tr, X_sym_te, ne_tr, ne_te, h2_mode, *, sk):
    """Expands continuous symmetric columns via training-fitted quadratic splines while isolating or including `ne`. Pure function."""
    np = sk["np"]
    SplineTransformer = sk["SplineTransformer"]

    X_tr = np.asarray(X_sym_tr, dtype=np.float64)
    X_te = np.asarray(X_sym_te, dtype=np.float64)
    if X_tr.ndim == 1:
        X_tr = X_tr.reshape(-1, 1)
        X_te = X_te.reshape(-1, 1)

    if h2_mode == "pw_unconstrained" and ne_tr is not None:
        X_tr = np.column_stack([X_tr, np.asarray(ne_tr, dtype=np.float64).ravel()])
        X_te = np.column_stack([X_te, np.asarray(ne_te, dtype=np.float64).ravel()])

    cont_cols = []
    bin_cols = []
    for j in range(X_tr.shape[1]):
        sd_j = float(np.std(X_tr[:, j]))
        if sd_j <= 1e-12:
            continue
        if int(np.unique(X_tr[:, j]).size) <= 2:
            bin_cols.append(j)
        else:
            cont_cols.append(j)

    parts_tr = []
    parts_te = []
    if cont_cols:
        st = SplineTransformer(n_knots=4, degree=2, knots="quantile", include_bias=False, extrapolation="linear")
        sp_tr = st.fit_transform(X_tr[:, cont_cols])
        sp_te = st.transform(X_te[:, cont_cols])
        keep = np.std(sp_tr, axis=0) > 1e-12
        if np.any(keep):
            parts_tr.append(sp_tr[:, keep])
            parts_te.append(sp_te[:, keep])
    if bin_cols:
        parts_tr.append(X_tr[:, bin_cols])
        parts_te.append(X_te[:, bin_cols])

    if h2_mode == "pw_lin_iso" and ne_tr is not None:
        # Strictly linear additive skip column for `ne`: no spline basis expansion
        parts_tr.append(np.asarray(ne_tr, dtype=np.float64).reshape(-1, 1))
        parts_te.append(np.asarray(ne_te, dtype=np.float64).reshape(-1, 1))

    if not parts_tr:
        return np.zeros((X_tr.shape[0], 0), dtype=np.float64), np.zeros((X_te.shape[0], 0), dtype=np.float64)
    return np.column_stack(parts_tr), np.column_stack(parts_te)


def _fit_predict_one_nl_regressor(model_kind, X_tr, y_tr, X_te, *, sk):
    """Fits one bounded `hgb` or `mlp` regressor with training-fold z-standardization for `mlp`. Pure function."""
    np = sk["np"]
    if not (np.all(np.isfinite(X_tr)) and np.all(np.isfinite(X_te)) and np.all(np.isfinite(y_tr))):
        return None
    if int(X_tr.shape[0]) < 15 or int(X_tr.shape[1]) == 0:
        return np.full(X_te.shape[0], float(np.mean(y_tr)), dtype=np.float64)

    if model_kind == "hgb":
        reg = sk["HistGradientBoostingRegressor"](
            max_iter=100,
            max_depth=3,
            min_samples_leaf=min(80, max(10, int(X_tr.shape[0] // 25))),
            l2_regularization=10.0,
            learning_rate=0.05,
            early_stopping=False,
            random_state=SUITE10_SEED,
        )
        reg.fit(X_tr, y_tr)
        pred = reg.predict(X_te)
    elif model_kind == "mlp":
        mu_x = np.mean(X_tr, axis=0)
        sd_x = np.std(X_tr, axis=0)
        sd_x = np.where(sd_x < 1e-12, 1.0, sd_x)
        Z_tr = (X_tr - mu_x[None, :]) / sd_x[None, :]
        Z_te = (X_te - mu_x[None, :]) / sd_x[None, :]
        bs = min(512, max(16, int(Z_tr.shape[0] // 4)))
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=sk["ConvergenceWarning"])
            reg = sk["MLPRegressor"](
                hidden_layer_sizes=(32, 16),
                activation="tanh",
                solver="adam",
                alpha=1.0,
                batch_size=bs,
                learning_rate_init=1e-3,
                max_iter=120,
                early_stopping=(int(Z_tr.shape[0]) >= 60),
                validation_fraction=0.15,
                n_iter_no_change=10,
                random_state=SUITE10_SEED,
            )
            reg.fit(Z_tr, y_tr)
            pred = reg.predict(Z_te)
    else:
        raise ValueError(f"Unsupported nonlinear regressor kind {model_kind!r}")

    pred_a = np.asarray(pred, dtype=np.float64).ravel()
    if not np.all(np.isfinite(pred_a)):
        return None
    return pred_a


def _fit_nl_sym_predictions_and_oof(model_kind, X_fit_tr, X_fit_te, m_tr_a, w_tr_a, *, chosen_folds, sk):
    """Fits inner OOF and full outer-train predictions for symmetric (`hgb` / `mlp`) learners once so `sc` and `pw_lin_iso` share bit-identical `f_nl(X_sym)`. Pure function."""
    np = sk["np"]
    n_tr = int(m_tr_a.size)
    pos_tr = w_tr_a > 0.0
    z_tr_all = np.zeros(n_tr, dtype=np.float64)
    if np.any(pos_tr):
        z_tr_all[pos_tr] = np.log(w_tr_a[pos_tr])

    pred_m_oof = np.full(n_tr, math.nan, dtype=np.float64)
    pred_z_oof = np.full(n_tr, math.nan, dtype=np.float64)

    if chosen_folds:
        for fi in chosen_folds:
            i_tr, i_va = fi["i_tr"], fi["i_va"]
            pm_va = _fit_predict_one_nl_regressor(model_kind, X_fit_tr[i_tr], m_tr_a[i_tr], X_fit_tr[i_va], sk=sk)
            pos_itr = i_tr[pos_tr[i_tr]]
            pos_iva = i_va[pos_tr[i_va]]
            if pm_va is None:
                return {"status": "nonfinite_oof_m"}
            pred_m_oof[i_va] = pm_va
            if pos_iva.size >= 1 and pos_itr.size >= 15:
                pz_va = _fit_predict_one_nl_regressor(model_kind, X_fit_tr[pos_itr], z_tr_all[pos_itr], X_fit_tr[pos_iva], sk=sk)
                if pz_va is None:
                    return {"status": "nonfinite_oof_z"}
                pred_z_oof[pos_iva] = pz_va

    pred_m_te_base = _fit_predict_one_nl_regressor(model_kind, X_fit_tr, m_tr_a, X_fit_te, sk=sk)
    pos_tr_idx = np.flatnonzero(pos_tr)
    pred_z_te_base = _fit_predict_one_nl_regressor(model_kind, X_fit_tr[pos_tr_idx], z_tr_all[pos_tr_idx], X_fit_te, sk=sk)
    if pred_m_te_base is None or pred_z_te_base is None:
        return {"status": "nonfinite_te_pred"}

    oof_m_mask = np.isfinite(pred_m_oof)
    oof_z_mask = pos_tr & np.isfinite(pred_z_oof)

    if int(np.sum(oof_m_mask)) < 30 or int(np.sum(oof_z_mask)) < 15:
        pm_in = _fit_predict_one_nl_regressor(model_kind, X_fit_tr, m_tr_a, X_fit_tr, sk=sk)
        pz_in = _fit_predict_one_nl_regressor(model_kind, X_fit_tr[pos_tr_idx], z_tr_all[pos_tr_idx], X_fit_tr[pos_tr_idx], sk=sk)
        if pm_in is None or pz_in is None:
            return {"status": "nonfinite_fallback_cal"}
        cal_m_mask = np.ones(n_tr, dtype=bool)
        cal_z_mask = pos_tr
        pred_m_cal_base = pm_in
        pred_z_cal_base = np.zeros(n_tr, dtype=np.float64)
        pred_z_cal_base[pos_tr_idx] = pz_in
        used_oof = False
    else:
        cal_m_mask = oof_m_mask
        cal_z_mask = oof_z_mask
        pred_m_cal_base = pred_m_oof
        pred_z_cal_base = pred_z_oof
        used_oof = True

    return {
        "status": "ok",
        "pos_tr": pos_tr,
        "z_tr_all": z_tr_all,
        "pred_m_oof": pred_m_oof,
        "pred_z_oof": pred_z_oof,
        "oof_m_mask": oof_m_mask,
        "oof_z_mask": oof_z_mask,
        "cal_m_mask": cal_m_mask,
        "cal_z_mask": cal_z_mask,
        "pred_m_cal_base": pred_m_cal_base,
        "pred_z_cal_base": pred_z_cal_base,
        "pred_m_te_base": pred_m_te_base,
        "pred_z_te_base": pred_z_te_base,
        "used_oof": used_oof,
    }


def fit_predict_nonlinear_option2a_fold(
    model_kind,
    h2_mode,
    X_sym_tr,
    X_sym_te,
    ne_tr,
    ne_te,
    S_tr,
    S_te,
    m_tr,
    w_tr,
    m_te,
    w_te,
    *,
    tr_rows,
    sp_name,
    horizon_months,
    fixed_m_df,
    inner_cache=None,
    poly_extra_tr=None,
    poly_extra_te=None,
    precomputed_sym_nl=None,
    sk=None,
):
    """Fits one Option 2A `(model_kind, h2_mode)` fold enforcing strict `pw_lin_iso` linear-skip invariance (`f_nl(X_sym) + beta_ne * ne`) for `spline_ridge`, `hgb`, and `mlp`. Pure function."""
    if sk is None:
        sk = _require_nonlinear_stack()
    np, sp_stats = sk["np"], sk["sp_stats"]

    X_sym_tr_a = np.asarray(X_sym_tr, dtype=np.float64)
    X_sym_te_a = np.asarray(X_sym_te, dtype=np.float64)
    m_tr_a = np.asarray(m_tr, dtype=np.float64).ravel()
    w_tr_a = np.asarray(w_tr, dtype=np.float64).ravel()
    m_te_a = np.asarray(m_te, dtype=np.float64).ravel()
    w_te_a = np.asarray(w_te, dtype=np.float64).ravel()
    ne_tr_a = np.asarray(ne_tr, dtype=np.float64).ravel() if ne_tr is not None else None
    ne_te_a = np.asarray(ne_te, dtype=np.float64).ravel() if ne_te is not None else None

    if not (np.all(np.isfinite(X_sym_tr_a)) and np.all(np.isfinite(X_sym_te_a))):
        return {"status": "nonfinite_features"}
    if ne_tr_a is not None and not (np.all(np.isfinite(ne_tr_a)) and np.all(np.isfinite(ne_te_a))):
        return {"status": "nonfinite_ne"}

    if inner_cache is None:
        inner_cache = precompute_inner_ridge_target_cache(m_tr_a, w_tr_a, tr_rows, sp_name, int(horizon_months), np=np)

    if model_kind in ("ridge_linear", "spline_ridge"):
        if model_kind == "ridge_linear":
            if h2_mode in ("sc", "us_cont"):
                X_tr, X_te = X_sym_tr_a, X_sym_te_a
            elif h2_mode == "pw" and ne_tr_a is not None:
                X_tr = np.column_stack([X_sym_tr_a, ne_tr_a])
                X_te = np.column_stack([X_sym_te_a, ne_te_a])
            elif h2_mode in ("pw_lin_iso", "pw_unconstrained") and ne_tr_a is not None:
                parts_tr = [X_sym_tr_a, ne_tr_a] + ([np.asarray(poly_extra_tr, dtype=np.float64)] if poly_extra_tr is not None else [])
                parts_te = [X_sym_te_a, ne_te_a] + ([np.asarray(poly_extra_te, dtype=np.float64)] if poly_extra_te is not None else [])
                X_tr = np.column_stack(parts_tr)
                X_te = np.column_stack(parts_te)
            else:
                return {"status": f"invalid_h2_mode_{h2_mode}"}
        else:
            X_tr, X_te = _build_spline_feature_pair(X_sym_tr_a, X_sym_te_a, ne_tr_a, ne_te_a, h2_mode, sk=sk)

        if not (np.all(np.isfinite(X_tr)) and np.all(np.isfinite(X_te))):
            return {"status": "nonfinite_transformed_features"}
        if X_tr.shape[1] >= 2:
            lam, _ = select_inner_cv_ridge_lambda_from_cache(X_tr, inner_cache, ridge_grid=SUITE10_RIDGE_GRID, np=np)
        else:
            lam = 1e-4

        hs = fit_and_score_heteroscedastic_scale_diagnostic(
            X_tr, S_tr, m_tr_a, w_tr_a, X_te, S_te, m_te_a, w_te_a,
            ridge_lambda=float(lam), fixed_m_df=float(fixed_m_df), np=np, sp_stats=sp_stats,
        )
        return {"status": "ok", "hs": hs, "selected_lambda": float(lam), "beta_ne_m": None, "beta_ne_z": None, "sym_nl_cache": None}

    chosen_folds = None
    for grp in inner_cache.get("split_groups", []):
        cand = [f for f in grp if f["n_tr"] >= 20 and f["n_va"] >= 5 and f["n_pos_tr"] >= 10]
        if len(cand) >= 2:
            chosen_folds = cand
            break

    n_tr = int(m_tr_a.size)
    if h2_mode != "pw_unconstrained" and precomputed_sym_nl is not None:
        sym_nl = precomputed_sym_nl
    else:
        if h2_mode == "pw_unconstrained" and ne_tr_a is not None:
            X_fit_tr = np.column_stack([X_sym_tr_a, ne_tr_a])
            X_fit_te = np.column_stack([X_sym_te_a, ne_te_a])
        else:
            X_fit_tr = X_sym_tr_a
            X_fit_te = X_sym_te_a
        sym_nl = _fit_nl_sym_predictions_and_oof(model_kind, X_fit_tr, X_fit_te, m_tr_a, w_tr_a, chosen_folds=chosen_folds, sk=sk)
        if sym_nl.get("status") != "ok":
            return {"status": sym_nl.get("status", "nl_fit_failed")}

    pos_tr = sym_nl["pos_tr"]
    z_tr_all = sym_nl["z_tr_all"]
    pred_m_oof = sym_nl["pred_m_oof"]
    pred_z_oof = sym_nl["pred_z_oof"]
    oof_m_mask = sym_nl["oof_m_mask"]
    oof_z_mask = sym_nl["oof_z_mask"]
    cal_m_mask = sym_nl["cal_m_mask"]
    cal_z_mask = sym_nl["cal_z_mask"]
    pred_m_cal_base = sym_nl["pred_m_cal_base"]
    pred_z_cal_base = sym_nl["pred_z_cal_base"]
    pred_m_te_base = sym_nl["pred_m_te_base"]
    pred_z_te_base = sym_nl["pred_z_te_base"]

    beta_ne_m = None
    beta_ne_z = None
    if h2_mode == "pw_lin_iso" and ne_tr_a is not None:
        res_m_sym_cal = m_tr_a[cal_m_mask] - pred_m_cal_base[cal_m_mask]
        ne_cal_m = ne_tr_a[cal_m_mask]
        beta_ne_m = float((ne_cal_m @ res_m_sym_cal) / ((ne_cal_m @ ne_cal_m) + 10.0))

        cal_z_idx = np.flatnonzero(cal_z_mask)
        res_z_sym_cal = z_tr_all[cal_z_idx] - pred_z_cal_base[cal_z_idx]
        ne_cal_z = ne_tr_a[cal_z_idx]
        beta_ne_z = float((ne_cal_z @ res_z_sym_cal) / ((ne_cal_z @ ne_cal_z) + 10.0))

        if chosen_folds and sym_nl["used_oof"]:
            r_m_cal_full = np.full(n_tr, math.nan, dtype=np.float64)
            r_z_cal_full = np.full(n_tr, math.nan, dtype=np.float64)
            for fi in chosen_folds:
                i_va = fi["i_va"]
                va_m_mask = np.zeros(n_tr, dtype=bool)
                va_m_mask[i_va] = True
                tr_m_oof = oof_m_mask & (~va_m_mask)
                if int(np.sum(tr_m_oof)) >= 10:
                    b_m_k = float((ne_tr_a[tr_m_oof] @ (m_tr_a[tr_m_oof] - pred_m_oof[tr_m_oof])) / ((ne_tr_a[tr_m_oof] @ ne_tr_a[tr_m_oof]) + 10.0))
                else:
                    b_m_k = beta_ne_m
                va_m_idx = i_va[oof_m_mask[i_va]]
                r_m_cal_full[va_m_idx] = (m_tr_a[va_m_idx] - pred_m_oof[va_m_idx]) - b_m_k * ne_tr_a[va_m_idx]

                tr_z_oof = oof_z_mask & (~va_m_mask)
                if int(np.sum(tr_z_oof)) >= 10:
                    b_z_k = float((ne_tr_a[tr_z_oof] @ (z_tr_all[tr_z_oof] - pred_z_oof[tr_z_oof])) / ((ne_tr_a[tr_z_oof] @ ne_tr_a[tr_z_oof]) + 10.0))
                else:
                    b_z_k = beta_ne_z
                va_z_idx = i_va[oof_z_mask[i_va]]
                if va_z_idx.size > 0:
                    r_z_cal_full[va_z_idx] = (z_tr_all[va_z_idx] - pred_z_oof[va_z_idx]) - b_z_k * ne_tr_a[va_z_idx]
            cal_m_idx = np.flatnonzero(np.isfinite(r_m_cal_full))
            r_m_cal = r_m_cal_full[cal_m_idx]
            pos_cal_mask = np.isfinite(r_z_cal_full[cal_m_idx]) & pos_tr[cal_m_idx]
            r_z_cal_pos = r_z_cal_full[cal_m_idx][pos_cal_mask]
            S_cal = S_tr[cal_m_idx]
        else:
            r_m_cal = res_m_sym_cal - beta_ne_m * ne_cal_m
            S_cal = S_tr[cal_m_mask]
            pos_cal_mask = oof_z_mask[cal_m_mask] if sym_nl["used_oof"] else pos_tr
            r_z_cal_pos = (z_tr_all[cal_m_mask][pos_cal_mask] - pred_z_cal_base[cal_m_mask][pos_cal_mask]) - beta_ne_z * ne_tr_a[cal_m_mask][pos_cal_mask]

        pred_m_te = pred_m_te_base + beta_ne_m * ne_te_a
        pred_z_te = pred_z_te_base + beta_ne_z * ne_te_a
    else:
        r_m_cal = m_tr_a[cal_m_mask] - pred_m_cal_base[cal_m_mask]
        S_cal = S_tr[cal_m_mask]
        pos_cal_mask = oof_z_mask[cal_m_mask] if sym_nl["used_oof"] else pos_tr
        r_z_cal_pos = z_tr_all[cal_m_mask][pos_cal_mask] - pred_z_cal_base[cal_m_mask][pos_cal_mask]
        pred_m_te = pred_m_te_base
        pred_z_te = pred_z_te_base

    hs = score_option2a_predictions_both_scales(
        r_m_cal,
        r_z_cal_pos,
        S_cal,
        pos_cal_mask,
        w_tr_a,
        pred_m_te,
        pred_z_te,
        S_te,
        m_te_a,
        w_te_a,
        fixed_m_df=float(fixed_m_df),
        np=np,
        sp_stats=sp_stats,
    )
    return {
        "status": "ok",
        "hs": hs,
        "selected_lambda": None,
        "beta_ne_m": beta_ne_m,
        "beta_ne_z": beta_ne_z,
        "sym_nl_cache": (sym_nl if h2_mode != "pw_unconstrained" else None),
    }


def _evaluate_folds_arbitrary_model(
    ctx,
    sp_name,
    fold_builder_fn,
    model_kind,
    h2_mode,
    *,
    horizon_months,
    inner_fold_cache,
    precomputed_sym_nl_folds=None,
    sk,
):
    """Evaluates one CV split (`cs` or `tb`) across `homo` and zero-`is_TW` `het` for any linear or nonlinear model, returning exact IPW, calibration, paired vectors, and OOF `(pred_m, pred_z)` predictions. Pure function."""
    np = sk["np"]
    sp_prep = ctx["splits"][sp_name]
    if sp_prep["status"] != "ok":
        return {"status": sp_prep["status"]}
    scale_cov = ctx.get("scale_cov", {}).get(sp_name)
    if scale_cov is None or len(scale_cov) != len(sp_prep["folds"]):
        return {"status": "scale_cov_unavailable"}

    rows = ctx["rows"]
    m_arr, w_arr = ctx["m_arr"], ctx["w_arr"]
    is_tw_arr = ctx["is_tw_arr"]
    n_cos = sp_prep["n_companies"]
    cos_sorted = sorted(sp_prep["base_company_means"])

    j_ho, m_ho, w_ho = np.zeros(n_cos), np.zeros(n_cos), np.zeros(n_cos)
    j_he, m_he, w_he = np.zeros(n_cos), np.zeros(n_cos), np.zeros(n_cos)
    bj_he = np.zeros(n_cos)
    m_ae_sums, m_se_sums = np.zeros(n_cos), np.zeros(n_cos)
    w_ae_sums, w_se_ho_sums, w_se_he_sums = np.zeros(n_cos), np.zeros(n_cos), np.zeros(n_cos)
    f_j_ho, f_j_he = [], []
    tw_all, pw_ho, pw_he, tw_pos_all, pm_ho, pm_he = [], [], [], [], [], []
    oof_preds_by_fold = []
    sym_nl_out_folds = []

    for f_i, f_prep in enumerate(sp_prep["folds"]):
        fb = fold_builder_fn(f_i)
        if fb is None or fb.get("status") != "ok":
            return {"status": (fb.get("status") if fb else "fold_build_failed")}
        tr_i, te_i = f_prep["tr_idxs"], f_prep["te_idxs"]
        S_tr, S_te = scale_cov[f_i]
        cached_f = precomputed_sym_nl_folds[f_i] if (precomputed_sym_nl_folds and f_i < len(precomputed_sym_nl_folds)) else None
        res = fit_predict_nonlinear_option2a_fold(
            model_kind,
            h2_mode,
            fb["X_sym_tr"],
            fb["X_sym_te"],
            fb.get("ne_tr"),
            fb.get("ne_te"),
            S_tr,
            S_te,
            m_arr[tr_i],
            w_arr[tr_i],
            m_arr[te_i],
            w_arr[te_i],
            tr_rows=[rows[int(k)] for k in tr_i],
            sp_name=sp_name,
            horizon_months=int(horizon_months),
            fixed_m_df=f_prep["fold_df"],
            inner_cache=inner_fold_cache.get(f_i) if inner_fold_cache else None,
            poly_extra_tr=fb.get("poly_extra_tr"),
            poly_extra_te=fb.get("poly_extra_te"),
            precomputed_sym_nl=cached_f,
            sk=sk,
        )
        if res.get("status") != "ok":
            return {"status": res.get("status", "fit_failed")}
        sym_nl_out_folds.append(res.get("sym_nl_cache"))
        hs = res["hs"]
        base_het = ctx["empty_het"][sp_name][f_i]

        s_idx = f_prep["sp_te_co_idx"]
        j_ho += np.bincount(s_idx, weights=hs["homo_joint_log10"], minlength=n_cos)
        m_ho += np.bincount(s_idx, weights=hs["homo_m_log10"], minlength=n_cos)
        w_ho += np.bincount(s_idx, weights=hs["homo_w_log10"], minlength=n_cos)
        j_he += np.bincount(s_idx, weights=hs["het_joint_log10"], minlength=n_cos)
        m_he += np.bincount(s_idx, weights=hs["het_m_log10"], minlength=n_cos)
        w_he += np.bincount(s_idx, weights=hs["het_w_log10"], minlength=n_cos)
        bj_he += np.bincount(s_idx, weights=base_het["het_joint_log10"], minlength=n_cos)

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

        tw_all.append(is_tw_arr[te_i])
        pm_ho.append(hs["pit_m_homo"])
        pm_he.append(hs["pit_m_het"])
        if np.any(hs["pos_te_mask"]):
            pw_ho.append(hs["pit_w_homo"])
            pw_he.append(hs["pit_w_het"])
            tw_pos_all.append(is_tw_arr[te_i][hs["pos_te_mask"]])

        oof_preds_by_fold.append({
            "te_idxs": te_i,
            "pred_m": hs["pred_m"],
            "pred_z": hs["pred_z_te"],
            "is_tw": is_tw_arr[te_i],
        })

    cnt = sp_prep["sp_co_counts"]
    wn = sp_prep["sp_w_norm"]
    co_j_ho = j_ho / cnt
    co_j_he = j_he / cnt
    co_bj_he = bj_he / cnt
    base_ho = sp_prep["base_ipw_score"]
    base_he = float(np.sum(wn * co_bj_he))

    m_mae_ipw = float(np.sum(wn * (m_ae_sums / cnt)))
    m_rmse_ipw = math.sqrt(max(0.0, float(np.sum(wn * (m_se_sums / cnt)))))
    w_mae_ipw = float(np.sum(wn * (w_ae_sums / cnt)))
    w_rmse_he = math.sqrt(max(0.0, float(np.sum(wn * (w_se_he_sums / cnt)))))

    tw_cat = np.concatenate(tw_all)
    pw_tw_cat = np.concatenate(tw_pos_all) if tw_pos_all else None
    cal_he = compute_fast_pit_coverages_50_90_95(
        np.concatenate(pm_he), tw_cat, np.concatenate(pw_he) if pw_he else None, pw_tw_cat, np,
    )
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
        "homo_gain_ipw": float(np.sum(wn * co_j_ho) - base_ho),
        "het_vs_empty_homo_gain_ipw": float(np.sum(wn * co_j_he) - base_ho),
        "het_feature_gain_ipw": float(np.sum(wn * co_j_he) - base_he),
        "subgroup_het_feature": _sub_gain(co_j_he, co_bj_he),
        "acc_cal_het": acc_cal_he,
        "paired_homo": {"company_means": {cid: float(co_j_ho[i]) for i, cid in enumerate(cos_sorted)}, "fold_ipw_scores": f_j_ho},
        "paired_het": {"company_means": {cid: float(co_j_he[i]) for i, cid in enumerate(cos_sorted)}, "fold_ipw_scores": f_j_he},
        "oof_preds_by_fold": oof_preds_by_fold,
        "sym_nl_folds": sym_nl_out_folds,
    }


def _compute_binary_roc_auc_and_bss(y_true, p_prob, *, sk):
    """Computes ROC-AUC and Brier Skill Score vs prevalence baseline safely for finite predictions. Pure function."""
    np = sk["np"]
    y = np.asarray(y_true, dtype=np.int64).ravel()
    p = np.clip(np.asarray(p_prob, dtype=np.float64).ravel(), 1e-6, 1.0 - 1e-6)
    if y.size < 4 or np.unique(y).size < 2 or not np.all(np.isfinite(p)):
        return None
    p_bar = float(np.mean(y))
    var_y = p_bar * (1.0 - p_bar)
    if var_y <= 1e-12:
        return None
    auc = float(sk["roc_auc_score"](y, p))
    brier = float(sk["brier_score_loss"](y, p))
    bss = 1.0 - (brier / var_y)
    return {"roc_auc": auc, "brier": brier, "brier_skill_score": float(max(-1.0, min(1.0, bss)))}


def _fit_eval_is_tw_probe_split(fold_XY_list, *, sk):
    """Evaluates out-of-fold `is_TW` predictability across `LogisticRegression`, `HistGradientBoostingClassifier`, and `MLPClassifier` on arbitrary outer folds. Pure function."""
    np = sk["np"]
    clfs = ("logreg", "hgb_cls", "mlp_cls")
    per_clf_y = {k: [] for k in clfs}
    per_clf_p = {k: [] for k in clfs}
    per_clf_fold_aucs = {k: [] for k in clfs}
    per_clf_fold_bss = {k: [] for k in clfs}

    for X_tr, y_tr, X_te, y_te in fold_XY_list:
        X_tr_a = np.asarray(X_tr, dtype=np.float64)
        X_te_a = np.asarray(X_te, dtype=np.float64)
        y_tr_a = np.asarray(y_tr, dtype=np.int64).ravel()
        y_te_a = np.asarray(y_te, dtype=np.int64).ravel()
        if X_tr_a.ndim == 1:
            X_tr_a = X_tr_a.reshape(-1, 1)
            X_te_a = X_te_a.reshape(-1, 1)
        if np.unique(y_tr_a).size < 2 or np.unique(y_te_a).size < 2 or not (np.all(np.isfinite(X_tr_a)) and np.all(np.isfinite(X_te_a))):
            continue
        mu_x = np.mean(X_tr_a, axis=0)
        sd_x = np.std(X_tr_a, axis=0)
        sd_x = np.where(sd_x < 1e-12, 1.0, sd_x)
        Z_tr = (X_tr_a - mu_x[None, :]) / sd_x[None, :]
        Z_te = (X_te_a - mu_x[None, :]) / sd_x[None, :]

        # Subsample giant training folds slightly ONLY for ultra-fast probe fitting if >20k rows (never occurs on 15k Q1_18, bounded cleanly)
        bs = min(512, max(16, int(Z_tr.shape[0] // 4)))
        models = {
            "logreg": sk["LogisticRegression"](C=1.0, max_iter=500, random_state=SUITE10_SEED),
            "hgb_cls": sk["HistGradientBoostingClassifier"](
                max_iter=70,
                max_depth=3,
                min_samples_leaf=min(60, max(10, int(Z_tr.shape[0] // 30))),
                l2_regularization=5.0,
                learning_rate=0.06,
                early_stopping=False,
                random_state=SUITE10_SEED,
            ),
            "mlp_cls": sk["MLPClassifier"](
                hidden_layer_sizes=(32, 16),
                activation="tanh",
                solver="adam",
                alpha=1.0,
                batch_size=bs,
                learning_rate_init=1e-3,
                max_iter=90,
                early_stopping=(int(Z_tr.shape[0]) >= 60),
                validation_fraction=0.15,
                n_iter_no_change=8,
                random_state=SUITE10_SEED,
            ),
        }
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=sk["ConvergenceWarning"])
            for cname, mod in models.items():
                Xin_tr = X_tr_a if cname == "hgb_cls" else Z_tr
                Xin_te = X_te_a if cname == "hgb_cls" else Z_te
                mod.fit(Xin_tr, y_tr_a)
                p_te = mod.predict_proba(Xin_te)[:, 1]
                m_f = _compute_binary_roc_auc_and_bss(y_te_a, p_te, sk=sk)
                if m_f is not None:
                    per_clf_y[cname].append(y_te_a)
                    per_clf_p[cname].append(p_te)
                    per_clf_fold_aucs[cname].append(m_f["roc_auc"])
                    per_clf_fold_bss[cname].append(m_f["brier_skill_score"])

    out = {}
    for cname in clfs:
        if not per_clf_y[cname]:
            out[cname] = {"status": "insufficient_class_variation"}
            continue
        pooled = _compute_binary_roc_auc_and_bss(np.concatenate(per_clf_y[cname]), np.concatenate(per_clf_p[cname]), sk=sk)
        out[cname] = {
            "status": "ok",
            "n_folds": len(per_clf_fold_aucs[cname]),
            "pooled_roc_auc": pooled["roc_auc"] if pooled else None,
            "pooled_bss": pooled["brier_skill_score"] if pooled else None,
            "mean_fold_roc_auc": math.fsum(per_clf_fold_aucs[cname]) / len(per_clf_fold_aucs[cname]),
            "mean_fold_bss": math.fsum(per_clf_fold_bss[cname]) / len(per_clf_fold_bss[cname]),
        }
    return out


def _prepare_macro_folds_by_policy(ctx, within_m, global_m, macro_series, global_series, cutoff_month, macro_policies, sk):
    """Builds training-fold W5_2004 z-scored and smoothed macro fold matrices across requested macro policies cleanly. Pure function."""
    np, sp_stats = sk["np"], sk["sp_stats"]
    cut_int = _month_to_int(str(cutoff_month))
    rows = ctx["rows"]
    parsed = ctx["parsed_cols"]
    all_m = tuple(within_m) + tuple(global_m)
    needed_smooths = {mp_fn for _, _, _, mp_fn in macro_policies if mp_fn != "unsmoothed"}

    cache = {(mp_id, sp_name): [] for mp_id, _, _, _ in macro_policies for sp_name in ("cs", "tb")}
    if not all_m:
        for sp_name in ("cs", "tb"):
            sp_prep = ctx["splits"][sp_name]
            if sp_prep["status"] != "ok":
                continue
            for f_prep in sp_prep["folds"]:
                z0 = np.zeros((len(f_prep["tr_idxs"]), 0), dtype=np.float64)
                z1 = np.zeros((len(f_prep["te_idxs"]), 0), dtype=np.float64)
                for mp_id, _, _, _ in macro_policies:
                    cache[(mp_id, sp_name)].append((z0, z1))
        return cache

    for sp_name in ("cs", "tb"):
        sp_prep = ctx["splits"][sp_name]
        if sp_prep["status"] != "ok":
            continue
        for f_prep in sp_prep["folds"]:
            tr_i, te_i = f_prep["tr_idxs"], f_prep["te_idxs"]
            tr_r, te_r = [rows[int(k)] for k in tr_i], [rows[int(k)] for k in te_i]
            if sp_name == "cs":
                ex_min, ex_max, ex_set = None, None, None
                wp = _prepare_fixed_and_causal_window_stats(macro_series, within_m, cutoff_month=cutoff_month) if within_m else {}
            elif ctx["tier"] == "tier1":
                ex_min, ex_max = None, None
                ex_set = {int(_month_to_int(_row_month_str(rows[int(k)]))) for k in te_i}
                wp = _prepare_fixed_and_causal_window_stats(macro_series, within_m, cutoff_month=cutoff_month, exclude_month_ints=ex_set) if within_m else {}
            else:
                ex_min = int(np.min([_month_to_int(_row_month_str(rows[int(k)])) for k in te_i]))
                ex_max = int(np.max([_month_to_int(str(rows[int(k)].get("sell_month") or "")) for k in te_i]))
                ex_set = None
                wp = _prepare_fixed_and_causal_window_stats(macro_series, within_m, cutoff_month=cutoff_month, exclude_min_int=ex_min, exclude_max_int=ex_max) if within_m else {}

            col_tr, col_te = {}, {}
            ok_base = True
            if within_m:
                xw_tr, xw_te = _build_macro_matrix_from_window_cache(ctx, within_m, wp, LOCKED_WINDOW, tr_i, te_i, np, sp_stats)
                if xw_tr is None:
                    ok_base = False
                else:
                    for j, mc in enumerate(within_m):
                        col_tr[mc], col_te[mc] = xw_tr[:, j], xw_te[:, j]
            if ok_base:
                for gc in global_m:
                    gz_tr, gz_te = _compute_global_w5_z_pair(
                        global_series[gc], parsed[gc][tr_i], parsed[gc][te_i],
                        cutoff_int=cut_int, exclude_min_int=ex_min, exclude_max_int=ex_max, exclude_set=ex_set, np=np,
                    )
                    if gz_tr is None:
                        ok_base = False
                        break
                    col_tr[gc], col_te[gc] = gz_tr, gz_te

            if not ok_base:
                for mp_id, _, _, _ in macro_policies:
                    cache[(mp_id, sp_name)].append((None, None))
                continue

            base_tr = np.column_stack([col_tr[c] for c in all_m])
            base_te = np.column_stack([col_te[c] for c in all_m])
            sm_cache = {}
            for sm_fn in needed_smooths:
                for j, mc in enumerate(all_m):
                    sm_cache[(mc, sm_fn)] = apply_extended_hazard3_transform(sm_fn, base_tr[:, j], base_te[:, j], tr_r, te_r, np, sp_stats)

            for mp_id, _, sm_cols, sm_fn in macro_policies:
                if sm_fn == "unsmoothed" or (sm_cols is not None and not any(mc in sm_cols for mc in all_m)):
                    cache[(mp_id, sp_name)].append((base_tr.copy(), base_te.copy()))
                else:
                    M_tr, M_te = base_tr.copy(), base_te.copy()
                    ok_m = True
                    target_set = all_m if sm_cols is None else sm_cols
                    for j, mc in enumerate(all_m):
                        if mc in target_set:
                            sr = sm_cache[(mc, sm_fn)]
                            if sr.get("status") != "ok":
                                ok_m = False
                                break
                            M_tr[:, j] = sr["X_tr"][:, 0]
                            M_te[:, j] = sr["X_te"][:, 0]
                    cache[(mp_id, sp_name)].append((M_tr, M_te) if ok_m else (None, None))
    return cache


def _extract_panel_rows_and_spec(panel_id, rows_view):
    """Filters complete panel rows safely allowing TW `MNAR` `earnings_yield` on multi-market panels. Pure function."""
    if panel_id == "Standalone_Val":
        within_m, global_m = (), ()
        ratio_c = STANDALONE_VAL_SYMMETRIC_RATIOS
    elif panel_id in ("Panel_A", "Panel_A_OptionMA"):
        within_m, global_m = PANEL_A_MACRO_6, ()
        ratio_c = PANEL_A_H3_RATIO_COLS
    elif panel_id in ("Panel_A_ext", "Panel_A_ext_OptionMA"):
        within_m, global_m = PANEL_A_EXT_WITHIN_MACRO_COLS, PANEL_A_EXT_GLOBAL_MACRO_COLS
        ratio_c = PANEL_A_H3_RATIO_COLS
    elif panel_id == "Panel_B":
        within_m, global_m = PANEL_A_MACRO_6, ()
        ratio_c = PANEL_B_RATIO_COLS
    else:
        raise ValueError(f"Unknown panel_id={panel_id!r}")

    req_all = tuple(dict.fromkeys(within_m + global_m + ratio_c))
    if panel_id == "Panel_B":
        rows_out = [
            r for r in rows_view
            if r.get("jurisdiction_exchange") == "US"
            and all(_parse_float_opt(r.get(c)) is not None for c in req_all)
        ]
    else:
        rows_out = [
            r for r in rows_view
            if all(_parse_float_opt(r.get(c)) is not None for c in req_all)
            and (_parse_float_opt(r.get("earnings_yield")) is not None or r.get("jurisdiction_exchange") == "TW")
        ]
    return rows_out, within_m, global_m, ratio_c


def _run_suite10a1_panel_view_worker(task):
    """Suite 10A-1 worker: exact locked `Option M-A` linear `D4b` (`H2`: `sc`, `pw`, `pw_lin_iso`, `pw_quad`) evaluation on one `(panel, view)`. Pure given task."""
    sk = _require_nonlinear_stack()
    np, sp_stats = sk["np"], sk["sp_stats"]
    t0 = time.perf_counter()

    panel_id = task["panel_id"]
    vkey = task["vkey"]
    tier = "tier1" if vkey == "tier1" else "tier2"
    horizon_months = 0 if vkey == "tier1" else int(vkey[1:])
    rows_p, within_m, global_m, ratio_c = _extract_panel_rows_and_spec(panel_id, task["vrows"])
    raw_all = tuple(dict.fromkeys(within_m + global_m + ratio_c + ("lag1_w_gap", "real_2025_usd_mcap_fx", "earnings_yield")))

    ctx = _precompute_view_cv_context(
        rows_p, task["entity_master_rows"], task["feasible_pool_overrides"], {},
        tier=tier, horizon_months=horizon_months, macro_cols=(), raw_cols=raw_all, np=np,
    )
    if ctx.get("status") != "ok":
        return panel_id, vkey, {"status": ctx.get("status", "failed")}, float(time.perf_counter() - t0)
    ctx["tier"] = tier
    _attach_scale_cov_and_empty_het(ctx, np=np, sp_stats=sp_stats)

    rows = ctx["rows"]
    parsed = ctx["parsed_cols"]
    ey_all = parsed["earnings_yield"]
    is_tw_arr = ctx["is_tw_arr"]
    macro_cache = _prepare_macro_folds_by_policy(
        ctx, within_m, global_m, task["macro_series"], task["global_series"], task["cutoff_month"],
        (SUITE10_MACRO_POLICIES[0],), sk,
    )

    inner_ridge_cache = {}
    ratio_mats = {}
    for sp_name in ("cs", "tb"):
        sp_prep = ctx["splits"][sp_name]
        if sp_prep["status"] != "ok":
            continue
        inner_ridge_cache[sp_name] = {}
        ratio_mats[sp_name] = []
        for f_i, fp in enumerate(sp_prep["folds"]):
            tr_i, te_i = fp["tr_idxs"], fp["te_idxs"]
            tr_r, te_r = [rows[int(i)] for i in tr_i], [rows[int(i)] for i in te_i]
            inner_ridge_cache[sp_name][f_i] = precompute_inner_ridge_target_cache(
                ctx["m_arr"][tr_i], ctx["w_arr"][tr_i], tr_r, sp_name, horizon_months, np=np,
            )
            r_tr, r_te = [], []
            ok_r = True
            for rc in ratio_c:
                tr_res = apply_extended_hazard3_transform("robust_softsign", parsed[rc][tr_i], parsed[rc][te_i], tr_r, te_r, np, sp_stats)
                if tr_res.get("status") != "ok":
                    ok_r = False
                    break
                r_tr.append(tr_res["X_tr"][:, 0])
                r_te.append(tr_res["X_te"][:, 0])
            ratio_mats[sp_name].append((np.column_stack(r_tr), np.column_stack(r_te)) if ok_r else (None, None))

    h2_specs = (
        ("symmetric_censored", "sc", 1),
        ("piecewise_centered", "pw", 2),
        ("linear_isolated_neg_ey_branch", "pw_lin_iso", 3),
        ("unconstrained_quad_on_h2", "pw_quad", 4),
    )

    variants_out = {}
    for h2_id, h2_short, h2_cost in h2_specs:
        base_h2 = "symmetric_censored" if h2_short == "sc" else "piecewise_centered"
        sp_res = {}
        col_probes = {}
        for sp_name in ("cs", "tb"):
            if sp_name not in ratio_mats:
                continue
            f_info = []
            for f_i, fp in enumerate(ctx["splits"][sp_name]["folds"]):
                tr_i, te_i = fp["tr_idxs"], fp["te_idxs"]
                xm_tr, xm_te = macro_cache[("macro_option_ma", sp_name)][f_i]
                xr_tr, xr_te = ratio_mats[sp_name][f_i]
                h2_r = _build_h2_with_extended_h3(base_h2, "robust_softsign", tr_i, te_i, ey_all, is_tw_arr, rows, np, sp_stats)
                if xm_tr is None or xr_tr is None or h2_r.get("status") != "ok":
                    f_info = []
                    break
                H2_tr, H2_te = h2_r["X_tr"], h2_r["X_te"]
                if h2_short in ("pw_lin_iso", "pw_quad"):
                    mu_ep, sd_ep = float(np.mean(H2_tr[:, 0])), max(1e-12, float(np.std(H2_tr[:, 0])))
                    zep_tr, zep_te = (H2_tr[:, 0] - mu_ep) / sd_ep, (H2_te[:, 0] - mu_ep) / sd_ep
                    ex_tr = [zep_tr * zep_tr, zep_tr * xr_tr[:, 0]]
                    ex_te = [zep_te * zep_te, zep_te * xr_te[:, 0]]
                    if h2_short == "pw_quad":
                        mu_ne, sd_ne = float(np.mean(H2_tr[:, 2])), max(1e-12, float(np.std(H2_tr[:, 2])))
                        zne_tr, zne_te = (H2_tr[:, 2] - mu_ne) / sd_ne, (H2_te[:, 2] - mu_ne) / sd_ne
                        ex_tr.append(zne_tr * zne_tr)
                        ex_te.append(zne_te * zne_te)
                    px_tr, px_te = np.column_stack(ex_tr), np.column_stack(ex_te)
                else:
                    px_tr, px_te = None, None
                sym_parts_tr = [xm_tr, xr_tr, H2_tr[:, :2]] if xm_tr.shape[1] > 0 else [xr_tr, H2_tr[:, :2]]
                sym_parts_te = [xm_te, xr_te, H2_te[:, :2]] if xm_te.shape[1] > 0 else [xr_te, H2_te[:, :2]]
                f_info.append({
                    "status": "ok",
                    "X_sym_tr": np.column_stack(sym_parts_tr),
                    "X_sym_te": np.column_stack(sym_parts_te),
                    "ne_tr": (H2_tr[:, 2] if h2_short != "sc" else None),
                    "ne_te": (H2_te[:, 2] if h2_short != "sc" else None),
                    "poly_extra_tr": px_tr,
                    "poly_extra_te": px_te,
                })
            if not f_info:
                continue

            mode_arg = "pw" if h2_short == "pw" else ("sc" if h2_short == "sc" else "pw_lin_iso")
            ev = _evaluate_folds_arbitrary_model(
                ctx, sp_name, lambda k: f_info[k], "ridge_linear", mode_arg,
                horizon_months=horizon_months, inner_fold_cache=inner_ridge_cache[sp_name], sk=sk,
            )
            if ev.get("status") != "ok":
                continue

            col_l, leak_l = [], []
            for f_i, fp in enumerate(ctx["splits"][sp_name]["folds"]):
                tr_i, te_i = fp["tr_idxs"], fp["te_idxs"]
                fi = f_info[f_i]
                cols_f_tr = [fi["X_sym_tr"]] + ([fi["ne_tr"].reshape(-1, 1)] if fi["ne_tr"] is not None else []) + ([fi["poly_extra_tr"]] if fi["poly_extra_tr"] is not None else [])
                cols_f_te = [fi["X_sym_te"]] + ([fi["ne_te"].reshape(-1, 1)] if fi["ne_te"] is not None else []) + ([fi["poly_extra_te"]] if fi["poly_extra_te"] is not None else [])
                Xf_tr, Xf_te = np.column_stack(cols_f_tr), np.column_stack(cols_f_te)
                col_l.append(compute_matrix_collinearity_diagnostics(Xf_tr, is_tw_arr[tr_i], np))
                leak_l.append(compute_exchange_leakage_probes(Xf_tr, is_tw_arr[tr_i], Xf_te, is_tw_arr[te_i], np))
            ev["max_cond_within_tw"] = max((d.get("cond_within_tw") or 0.0) for d in col_l)
            ev["mean_r2_is_tw_linear"] = math.fsum(d.get("r2_is_tw_linear") or 0.0 for d in leak_l) / len(leak_l)
            ev["mean_r2_is_tw_quadratic"] = math.fsum(d.get("r2_is_tw_quadratic") or 0.0 for d in leak_l) / len(leak_l)
            sp_res[sp_name] = ev

        if "cs" not in sp_res or "tb" not in sp_res:
            variants_out[h2_id] = {"status": "incomplete"}
            continue
        cs_s, tb_s = sp_res["cs"], sp_res["tb"]
        variants_out[h2_id] = {
            "status": "ok",
            "h2_short": h2_short,
            "cost_het": 3 + h2_cost,
            "dec_het_feature": min(cs_s["het_feature_gain_ipw"], tb_s["het_feature_gain_ipw"]),
            "tb_het_feature": tb_s["het_feature_gain_ipw"],
            "cs_het_feature": cs_s["het_feature_gain_ipw"],
            "dec_homo": min(cs_s["homo_gain_ipw"], tb_s["homo_gain_ipw"]),
            "subgroup_tb_het_feature": tb_s["subgroup_het_feature"],
            "acc_cal_tb_het": tb_s["acc_cal_het"],
            "tb_r2_is_tw_linear": tb_s["mean_r2_is_tw_linear"],
            "cs_r2_is_tw_linear": cs_s["mean_r2_is_tw_linear"],
            "tb_r2_is_tw_quadratic": tb_s["mean_r2_is_tw_quadratic"],
            "cs_r2_is_tw_quadratic": cs_s["mean_r2_is_tw_quadratic"],
            "max_cond_within_tw": max(cs_s["max_cond_within_tw"], tb_s["max_cond_within_tw"]),
            "_paired_tb_he": tb_s["paired_het"],
            "_paired_tb_ho": tb_s["paired_homo"],
        }

    return panel_id, vkey, {"status": "ok", "n_rows": ctx["n_rows"], "n_companies": ctx["n_companies"], "dp": ctx["dp"], "variants": variants_out}, float(time.perf_counter() - t0)


def _aggregate_suite10a1(raw_panel_views):
    """Aggregates 3-view Suite 10A-1 results and computes M1–M4 audits plus exact `pw_lin_iso vs pw` and `pw_lin_iso vs sc` paired contrasts. Pure function."""
    out = {}
    v3 = ("tier1", "h1", "h12")
    for pid, vmap in raw_panel_views.items():
        if not all(vmap.get(vk, {}).get("status") == "ok" for vk in v3):
            out[pid] = {"status": "incomplete_views"}
            continue
        dp = vmap["h1"]["dp"]
        common_3v = sorted(set(vmap["tier1"]["dp"]) & set(vmap["h1"]["dp"]) & set(vmap["h12"]["dp"]))
        h2_keys = sorted(vmap["h1"]["variants"].keys())

        recs_he = []
        table = {}
        pooled_he = {}
        for h2_id in h2_keys:
            dvs = [vmap[vk]["variants"].get(h2_id, {}) for vk in v3]
            if not all(d.get("status") == "ok" for d in dvs):
                continue
            dec_v = {vk: d["dec_het_feature"] for vk, d in zip(v3, dvs)}
            mean_dec3 = math.fsum(dec_v.values()) / 3.0
            mean_tb3 = math.fsum(d["tb_het_feature"] for d in dvs) / 3.0
            mean_ho3 = math.fsum(d["dec_homo"] for d in dvs) / 3.0
            co_l = [d["_paired_tb_he"]["company_means"] for d in dvs]
            f_l = [d["_paired_tb_he"]["fold_ipw_scores"] for d in dvs]
            co_pool = {c: math.fsum(cv[c] for cv in co_l) / 3.0 for c in common_3v}
            f_pool = [math.fsum(f_l[j][k] for j in range(3)) / 3.0 for k in range(len(f_l[0]))]
            pooled_he[h2_id] = (co_pool, f_pool)

            m_mae = math.fsum(d["acc_cal_tb_het"]["m_mae_pp"] for d in dvs) / 3.0
            w_mae = math.fsum(d["acc_cal_tb_het"]["w_mae_pp"] for d in dvs) / 3.0
            cal_l = [d["acc_cal_tb_het"]["cal_err_95"] for d in dvs if d["acc_cal_tb_het"].get("cal_err_95") is not None]
            cal95 = (math.fsum(cal_l) / len(cal_l)) if cal_l else None

            recs_he.append({
                "model_id": h2_id,
                "cost_rank": dvs[0]["cost_het"],
                "n_families": 9,
                "mean_dec3": mean_dec3,
                "dec_by_view": dec_v,
                "mean_m_mae_pp": m_mae,
                "mean_w_mae_pp": w_mae,
                "mean_cal_err_95": cal95,
                "tb_r2l": max(d["tb_r2_is_tw_linear"] for d in dvs),
                "cs_r2l": max(d["cs_r2_is_tw_linear"] for d in dvs),
                "max_cond_within_tw": max(d["max_cond_within_tw"] for d in dvs),
                "company_means": co_pool,
                "fold_ipw_scores": f_pool,
            })
            table[h2_id] = {
                "h2_short": dvs[0]["h2_short"],
                "cost_het": dvs[0]["cost_het"],
                "mean_dec3_het_feature": mean_dec3,
                "mean_tb3_het_feature": mean_tb3,
                "mean_dec3_homo": mean_ho3,
                "dec_by_view_het_feature": dec_v,
                "mean_m_mae_pp": m_mae,
                "mean_w_mae_pp": w_mae,
                "mean_cal_err_95": cal95,
                "h1_subgroup_het": dvs[1]["subgroup_tb_het_feature"],
                "h12_subgroup_het": dvs[2]["subgroup_tb_het_feature"],
                "h1_m95_tw": dvs[1]["acc_cal_tb_het"]["m95_tw"],
                "h1_m95_us": dvs[1]["acc_cal_tb_het"]["m95_us"],
                "h12_m95_tw": dvs[2]["acc_cal_tb_het"]["m95_tw"],
                "h12_m95_us": dvs[2]["acc_cal_tb_het"]["m95_us"],
                "cs_r2l_max": max(d["cs_r2_is_tw_linear"] for d in dvs),
                "tb_r2l_max": max(d["tb_r2_is_tw_linear"] for d in dvs),
                "cs_r2q_max": max(d["cs_r2_is_tw_quadratic"] for d in dvs),
                "tb_r2q_max": max(d["tb_r2_is_tw_quadratic"] for d in dvs),
            }

        # Strict safe filter excludes `unconstrained_quad_on_h2` alongside `tb_r2l > 0`
        audit = run_4method_selection_audit(
            recs_he, dp,
            safe_filter=lambda r: r.get("tb_r2l", 0.0) <= 0.0 and r.get("max_cond_within_tw", 0.0) < 1e6 and r["model_id"] != "unconstrained_quad_on_h2",
        )
        contrasts = {}
        if "linear_isolated_neg_ey_branch" in pooled_he and "piecewise_centered" in pooled_he:
            c1, f1 = pooled_he["linear_isolated_neg_ey_branch"]
            c0, f0 = pooled_he["piecewise_centered"]
            contrasts["pw_lin_iso_minus_pw"] = compute_paired_comparison_with_confidence(c1, c0, f1, f0, dp)
        if "linear_isolated_neg_ey_branch" in pooled_he and "symmetric_censored" in pooled_he:
            c1, f1 = pooled_he["linear_isolated_neg_ey_branch"]
            c0, f0 = pooled_he["symmetric_censored"]
            contrasts["pw_lin_iso_minus_sc"] = compute_paired_comparison_with_confidence(c1, c0, f1, f0, dp)
        if "piecewise_centered" in pooled_he and "symmetric_censored" in pooled_he:
            c1, f1 = pooled_he["piecewise_centered"]
            c0, f0 = pooled_he["symmetric_censored"]
            contrasts["pw_minus_sc"] = compute_paired_comparison_with_confidence(c1, c0, f1, f0, dp)

        out[pid] = {
            "status": "ok",
            "n_common_3v_companies": len(common_3v),
            "variants": table,
            "paired_contrasts": contrasts,
            "four_method_safe_audit": audit,
        }
    return out


def _build_fold_inputs_from_cache(ctx, sp_name, macro_mats_sp, ratio_mats_sp, h2_mats_sp, h2_mode, *, sk):
    """Assembles per-fold `(X_sym, ne, poly_extra)` inputs from cached fold components. Pure function."""
    np = sk["np"]
    out = []
    for f_i in range(len(ctx["splits"][sp_name]["folds"])):
        xm_tr, xm_te = macro_mats_sp[f_i]
        xr_tr, xr_te = ratio_mats_sp[f_i]
        h2_r = h2_mats_sp[f_i]
        if xm_tr is None or xr_tr is None or h2_r.get("status") != "ok":
            return None
        H2_tr, H2_te = h2_r["X_tr"], h2_r["X_te"]
        if h2_mode == "us_cont":
            sym_tr = [xm_tr, xr_tr] if xm_tr.shape[1] > 0 else [xr_tr]
            sym_te = [xm_te, xr_te] if xm_te.shape[1] > 0 else [xr_te]
            out.append({
                "status": "ok",
                "X_sym_tr": np.column_stack(sym_tr),
                "X_sym_te": np.column_stack(sym_te),
                "ne_tr": None,
                "ne_te": None,
                "poly_extra_tr": None,
                "poly_extra_te": None,
            })
            continue

        sym_tr = [xm_tr, xr_tr, H2_tr[:, :2]] if xm_tr.shape[1] > 0 else [xr_tr, H2_tr[:, :2]]
        sym_te = [xm_te, xr_te, H2_te[:, :2]] if xm_te.shape[1] > 0 else [xr_te, H2_te[:, :2]]
        ne_tr = H2_tr[:, 2] if (h2_mode != "sc" and H2_tr.shape[1] >= 3) else None
        ne_te = H2_te[:, 2] if (h2_mode != "sc" and H2_te.shape[1] >= 3) else None
        px_tr, px_te = None, None
        if h2_mode in ("pw_lin_iso", "pw_unconstrained") and ne_tr is not None:
            mu_ep, sd_ep = float(np.mean(H2_tr[:, 0])), max(1e-12, float(np.std(H2_tr[:, 0])))
            zep_tr, zep_te = (H2_tr[:, 0] - mu_ep) / sd_ep, (H2_te[:, 0] - mu_ep) / sd_ep
            px_tr = np.column_stack([zep_tr * zep_tr, zep_tr * xr_tr[:, 0]])
            px_te = np.column_stack([zep_te * zep_te, zep_te * xr_te[:, 0]])
        out.append({
            "status": "ok",
            "X_sym_tr": np.column_stack(sym_tr),
            "X_sym_te": np.column_stack(sym_te),
            "ne_tr": ne_tr,
            "ne_te": ne_te,
            "poly_extra_tr": px_tr,
            "poly_extra_te": px_te,
        })
    return out


def _run_suite10a2_panel_view_worker(task):
    """Suite 10A-2 worker: compares `ridge_linear`, `spline_ridge`, `hgb`, and `mlp` across `sc`, `pw_lin_iso` (`f_nl(X_sym) + beta_ne*ne`), and `pw_unconstrained` (`f_nl(X_sym, ne)`), reusing bit-identical `f_nl(X_sym)` across `sc` and `pw_lin_iso`. Pure given task."""
    sk = _require_nonlinear_stack()
    np, sp_stats = sk["np"], sk["sp_stats"]
    t0 = time.perf_counter()

    panel_id = task["panel_id"]
    vkey = task["vkey"]
    target_models = tuple(task.get("model_kinds") or SUITE10_NONLINEAR_MODELS)
    tag_m = target_models[0] if len(target_models) == 1 else "all"
    tier = "tier1" if vkey == "tier1" else "tier2"
    horizon_months = 0 if vkey == "tier1" else int(vkey[1:])
    rows_p, within_m, global_m, ratio_c = _extract_panel_rows_and_spec(panel_id, task["vrows"])
    raw_all = tuple(dict.fromkeys(within_m + global_m + ratio_c + ("lag1_w_gap", "real_2025_usd_mcap_fx", "earnings_yield")))

    ctx = _precompute_view_cv_context(
        rows_p, task["entity_master_rows"], task["feasible_pool_overrides"], {},
        tier=tier, horizon_months=horizon_months, macro_cols=(), raw_cols=raw_all, np=np,
    )
    if ctx.get("status") != "ok":
        return panel_id, vkey, tag_m, {"status": ctx.get("status", "failed")}, float(time.perf_counter() - t0)
    ctx["tier"] = tier
    _attach_scale_cov_and_empty_het(ctx, np=np, sp_stats=sp_stats)

    rows = ctx["rows"]
    parsed = ctx["parsed_cols"]
    ey_all = parsed["earnings_yield"]
    is_tw_arr = ctx["is_tw_arr"]
    macro_cache = _prepare_macro_folds_by_policy(
        ctx, within_m, global_m, task["macro_series"], task["global_series"], task["cutoff_month"],
        (SUITE10_MACRO_POLICIES[0],), sk,
    )

    inner_cache = {}
    ratio_mats = {}
    h2_mats = {}
    for sp_name in ("cs", "tb"):
        sp_prep = ctx["splits"][sp_name]
        if sp_prep["status"] != "ok":
            continue
        inner_cache[sp_name] = {}
        ratio_mats[sp_name] = []
        h2_mats[sp_name] = []
        for f_i, fp in enumerate(sp_prep["folds"]):
            tr_i, te_i = fp["tr_idxs"], fp["te_idxs"]
            tr_r, te_r = [rows[int(i)] for i in tr_i], [rows[int(i)] for i in te_i]
            inner_cache[sp_name][f_i] = precompute_inner_ridge_target_cache(
                ctx["m_arr"][tr_i], ctx["w_arr"][tr_i], tr_r, sp_name, horizon_months, np=np,
            )
            r_tr, r_te = [], []
            ok_r = True
            for rc in ratio_c:
                tr_res = apply_extended_hazard3_transform("robust_softsign", parsed[rc][tr_i], parsed[rc][te_i], tr_r, te_r, np, sp_stats)
                if tr_res.get("status") != "ok":
                    ok_r = False
                    break
                r_tr.append(tr_res["X_tr"][:, 0])
                r_te.append(tr_res["X_te"][:, 0])
            ratio_mats[sp_name].append((np.column_stack(r_tr), np.column_stack(r_te)) if ok_r else (None, None))
            h2_mats[sp_name].append(_build_h2_with_extended_h3("piecewise_centered", "robust_softsign", tr_i, te_i, ey_all, is_tw_arr, rows, np, sp_stats))

    configs = []
    if "ridge_linear" in target_models:
        configs.append(("ridge_linear", "sc", "sc"))
        configs.append(("ridge_linear", "pw", "pw"))
        configs.append(("ridge_linear", "pw_lin_iso", "pw_lin_iso"))
    for mk in ("spline_ridge", "hgb", "mlp"):
        if mk in target_models:
            # Evaluate `sc` before `pw_lin_iso` so `pw_lin_iso` reuses `sc`'s fitted `f_nl(X_sym)` bit-identically
            for hm in SUITE10_H2_NONLINEAR_MODES:
                configs.append((mk, hm, hm))

    combos = {}
    oof_store_h1 = {}
    sym_nl_shared = {}
    for mk, hm_label, hm_arg in configs:
        cid = f"{mk}__{hm_label}"
        sp_res = {}
        for sp_name in ("cs", "tb"):
            if sp_name not in ratio_mats:
                continue
            f_inputs = _build_fold_inputs_from_cache(
                ctx, sp_name, macro_cache[("macro_option_ma", sp_name)], ratio_mats[sp_name], h2_mats[sp_name], hm_label, sk=sk,
            )
            if not f_inputs:
                continue
            reuse_nl = sym_nl_shared.get((mk, sp_name)) if hm_label == "pw_lin_iso" else None
            ev = _evaluate_folds_arbitrary_model(
                ctx, sp_name, lambda k: f_inputs[k], mk, hm_arg,
                horizon_months=horizon_months, inner_fold_cache=inner_cache[sp_name],
                precomputed_sym_nl_folds=reuse_nl, sk=sk,
            )
            if ev.get("status") == "ok":
                sp_res[sp_name] = ev
                if hm_label == "sc" and mk in ("hgb", "mlp") and ev.get("sym_nl_folds"):
                    sym_nl_shared[(mk, sp_name)] = ev["sym_nl_folds"]
        if "cs" not in sp_res or "tb" not in sp_res:
            combos[cid] = {"status": "incomplete", "model_kind": mk, "h2_mode": hm_label}
            continue
        cs_s, tb_s = sp_res["cs"], sp_res["tb"]
        combos[cid] = {
            "status": "ok",
            "model_kind": mk,
            "h2_mode": hm_label,
            "dec_het_feature": min(cs_s["het_feature_gain_ipw"], tb_s["het_feature_gain_ipw"]),
            "tb_het_feature": tb_s["het_feature_gain_ipw"],
            "cs_het_feature": cs_s["het_feature_gain_ipw"],
            "dec_homo": min(cs_s["homo_gain_ipw"], tb_s["homo_gain_ipw"]),
            "subgroup_tb_het_feature": tb_s["subgroup_het_feature"],
            "acc_cal_tb_het": tb_s["acc_cal_het"],
            "_paired_tb_he": tb_s["paired_het"],
            "_paired_tb_ho": tb_s["paired_homo"],
        }
        if vkey == "h1":
            oof_store_h1[cid] = {"cs": cs_s["oof_preds_by_fold"], "tb": tb_s["oof_preds_by_fold"]}

    output_leakage_h1 = {}
    if vkey == "h1" and oof_store_h1:
        for cid, sp_folds in oof_store_h1.items():
            probe_sp = {}
            for sp_name, fold_list in sp_folds.items():
                fold_xy = []
                n_f = len(fold_list)
                for k_te in range(n_f):
                    te_f = fold_list[k_te]
                    X_te_o = np.column_stack([te_f["pred_m"], te_f["pred_z"]])
                    y_te_o = te_f["is_tw"].astype(np.int64)
                    tr_parts = [fold_list[j] for j in range(n_f) if j != k_te]
                    X_tr_o = np.vstack([np.column_stack([p["pred_m"], p["pred_z"]]) for p in tr_parts])
                    y_tr_o = np.concatenate([p["is_tw"].astype(np.int64) for p in tr_parts])
                    fold_xy.append((X_tr_o, y_tr_o, X_te_o, y_te_o))
                probe_sp[sp_name] = _fit_eval_is_tw_probe_split(fold_xy, sk=sk)
            output_leakage_h1[cid] = probe_sp

    return panel_id, vkey, tag_m, {"status": "ok", "n_rows": ctx["n_rows"], "n_companies": ctx["n_companies"], "dp": ctx["dp"], "combinations": combos, "output_leakage_h1": output_leakage_h1}, float(time.perf_counter() - t0)


def _aggregate_3v_combos(raw_panel_views, contrasts_spec):
    """Aggregates `3`-view combinations (`dec3_het`, `dec3_homo`, `mMAE/wMAE/cal`, `het vs homo`, and paired contrasts) across common 3-view companies. Pure function."""
    out = {}
    v3 = ("tier1", "h1", "h12")
    for pid, vmap in raw_panel_views.items():
        if not all(vmap.get(vk, {}).get("status") == "ok" for vk in v3):
            out[pid] = {"status": "incomplete_views"}
            continue
        dp = vmap["h1"]["dp"]
        common_3v = sorted(set(vmap["tier1"]["dp"]) & set(vmap["h1"]["dp"]) & set(vmap["h12"]["dp"]))
        cids = sorted(vmap["h1"]["combinations"].keys())

        table = {}
        pooled = {}
        for cid in cids:
            dvs = [vmap[vk]["combinations"].get(cid, {}) for vk in v3]
            if not all(d.get("status") == "ok" for d in dvs):
                table[cid] = {"status": "failed_or_incomplete"}
                continue
            dec_v = {vk: d["dec_het_feature"] for vk, d in zip(v3, dvs)}
            co_he = {c: math.fsum(d["_paired_tb_he"]["company_means"][c] for d in dvs) / 3.0 for c in common_3v}
            f_he_l = [d["_paired_tb_he"]["fold_ipw_scores"] for d in dvs]
            f_he = [math.fsum(f_he_l[j][k] for j in range(3)) / 3.0 for k in range(len(f_he_l[0]))]
            co_ho = {c: math.fsum(d["_paired_tb_ho"]["company_means"][c] for d in dvs) / 3.0 for c in common_3v}
            f_ho_l = [d["_paired_tb_ho"]["fold_ipw_scores"] for d in dvs]
            f_ho = [math.fsum(f_ho_l[j][k] for j in range(3)) / 3.0 for k in range(len(f_ho_l[0]))]
            pooled[cid] = (co_he, f_he)
            het_vs_homo = compute_paired_comparison_with_confidence(co_he, co_ho, f_he, f_ho, dp)

            cal_l = [d["acc_cal_tb_het"]["cal_err_95"] for d in dvs if d["acc_cal_tb_het"].get("cal_err_95") is not None]
            table[cid] = {
                "status": "ok",
                **{k: dvs[0][k] for k in dvs[0] if k in ("model_kind", "h2_mode", "h3_transform", "macro_policy")},
                "dec3_het_feature": math.fsum(dec_v.values()) / 3.0,
                "tb3_het_feature": math.fsum(d["tb_het_feature"] for d in dvs) / 3.0,
                "cs3_het_feature": math.fsum(d["cs_het_feature"] for d in dvs) / 3.0,
                "dec3_homo": math.fsum(d["dec_homo"] for d in dvs) / 3.0,
                "dec_by_view_het_feature": dec_v,
                "het_vs_homo_3v": het_vs_homo,
                "mean_m_mae_pp": math.fsum(d["acc_cal_tb_het"]["m_mae_pp"] for d in dvs) / 3.0,
                "mean_w_mae_pp": math.fsum(d["acc_cal_tb_het"]["w_mae_pp"] for d in dvs) / 3.0,
                "mean_cal_err_95": (math.fsum(cal_l) / len(cal_l)) if cal_l else None,
                "h1_m95_tw": dvs[1]["acc_cal_tb_het"]["m95_tw"],
                "h1_m95_us": dvs[1]["acc_cal_tb_het"]["m95_us"],
                "h1_w95_all": dvs[1]["acc_cal_tb_het"]["w95_all"],
                "h12_m95_tw": dvs[2]["acc_cal_tb_het"]["m95_tw"],
                "h12_m95_us": dvs[2]["acc_cal_tb_het"]["m95_us"],
                "h1_subgroup_het": dvs[1]["subgroup_tb_het_feature"],
                "h12_subgroup_het": dvs[2]["subgroup_tb_het_feature"],
            }

        contrasts = {}
        for label, a_id, b_id in contrasts_spec(cids, table):
            if a_id in pooled and b_id in pooled:
                contrasts[label] = compute_paired_comparison_with_confidence(
                    pooled[a_id][0], pooled[b_id][0], pooled[a_id][1], pooled[b_id][1], dp,
                )

        out[pid] = {
            "status": "ok",
            "n_common_3v_companies": len(common_3v),
            "combinations": table,
            "paired_contrasts": contrasts,
            **({"output_leakage_h1": vmap["h1"]["output_leakage_h1"]} if vmap["h1"].get("output_leakage_h1") else {}),
        }
    return out


def _run_suite10b1_panel_view_worker(task):
    """Suite 10B-1 worker: probes requested `H3` ratio smoothers (`raw_z` vs `rob_soft` vs `rob_soft_c3` vs `rob_atan` vs `yj_soft`) across `ridge_linear`, `spline_ridge`, `hgb`, and `mlp`. Pure given task."""
    sk = _require_nonlinear_stack()
    np, sp_stats = sk["np"], sk["sp_stats"]
    t0 = time.perf_counter()

    panel_id = task["panel_id"]
    vkey = task["vkey"]
    target_h3s = tuple(task.get("h3_transforms") or SUITE10_RATIO_SMOOTHERS)
    tag_h3 = target_h3s[0] if len(target_h3s) == 1 else "all"
    tier = "tier1" if vkey == "tier1" else "tier2"
    horizon_months = 0 if vkey == "tier1" else int(vkey[1:])
    rows_p, within_m, global_m, ratio_c = _extract_panel_rows_and_spec(panel_id, task["vrows"])
    raw_all = tuple(dict.fromkeys(within_m + global_m + ratio_c + ("lag1_w_gap", "real_2025_usd_mcap_fx", "earnings_yield")))

    ctx = _precompute_view_cv_context(
        rows_p, task["entity_master_rows"], task["feasible_pool_overrides"], {},
        tier=tier, horizon_months=horizon_months, macro_cols=(), raw_cols=raw_all, np=np,
    )
    if ctx.get("status") != "ok":
        return panel_id, vkey, tag_h3, {"status": ctx.get("status", "failed")}, float(time.perf_counter() - t0)
    ctx["tier"] = tier
    _attach_scale_cov_and_empty_het(ctx, np=np, sp_stats=sp_stats)

    rows = ctx["rows"]
    parsed = ctx["parsed_cols"]
    ey_all = parsed["earnings_yield"]
    is_tw_arr = ctx["is_tw_arr"]
    macro_cache = _prepare_macro_folds_by_policy(
        ctx, within_m, global_m, task["macro_series"], task["global_series"], task["cutoff_month"],
        (SUITE10_MACRO_POLICIES[0],), sk,
    )

    inner_cache = {}
    ratio_cache = {}
    h2_cache = {}
    h2_mode = "us_cont" if panel_id == "Panel_B" else "pw_lin_iso"
    for sp_name in ("cs", "tb"):
        sp_prep = ctx["splits"][sp_name]
        if sp_prep["status"] != "ok":
            continue
        inner_cache[sp_name] = {}
        for h3 in target_h3s:
            ratio_cache[(h3, sp_name)] = []
            h2_cache[(h3, sp_name)] = []
        for f_i, fp in enumerate(sp_prep["folds"]):
            tr_i, te_i = fp["tr_idxs"], fp["te_idxs"]
            tr_r, te_r = [rows[int(i)] for i in tr_i], [rows[int(i)] for i in te_i]
            inner_cache[sp_name][f_i] = precompute_inner_ridge_target_cache(
                ctx["m_arr"][tr_i], ctx["w_arr"][tr_i], tr_r, sp_name, horizon_months, np=np,
            )
            for h3 in target_h3s:
                r_tr, r_te = [], []
                ok_r = True
                for rc in ratio_c:
                    tr_res = apply_extended_hazard3_transform(h3, parsed[rc][tr_i], parsed[rc][te_i], tr_r, te_r, np, sp_stats)
                    if tr_res.get("status") != "ok":
                        ok_r = False
                        break
                    r_tr.append(tr_res["X_tr"][:, 0])
                    r_te.append(tr_res["X_te"][:, 0])
                ratio_cache[(h3, sp_name)].append((np.column_stack(r_tr), np.column_stack(r_te)) if ok_r else (None, None))
                if panel_id == "Panel_B":
                    h2_cache[(h3, sp_name)].append({"status": "ok", "X_tr": np.zeros((len(tr_i), 0)), "X_te": np.zeros((len(te_i), 0))})
                else:
                    h2_cache[(h3, sp_name)].append(_build_h2_with_extended_h3("piecewise_centered", h3, tr_i, te_i, ey_all, is_tw_arr, rows, np, sp_stats))

    combos = {}
    for mk in SUITE10_NONLINEAR_MODELS:
        for h3 in target_h3s:
            cid = f"{mk}__{h3}"
            sp_res = {}
            for sp_name in ("cs", "tb"):
                if sp_name not in inner_cache:
                    continue
                f_inputs = _build_fold_inputs_from_cache(
                    ctx, sp_name, macro_cache[("macro_option_ma", sp_name)],
                    ratio_cache[(h3, sp_name)], h2_cache[(h3, sp_name)], h2_mode, sk=sk,
                )
                if not f_inputs:
                    continue
                ev = _evaluate_folds_arbitrary_model(
                    ctx, sp_name, lambda k: f_inputs[k], mk, h2_mode,
                    horizon_months=horizon_months, inner_fold_cache=inner_cache[sp_name], sk=sk,
                )
                if ev.get("status") == "ok":
                    sp_res[sp_name] = ev
            if "cs" not in sp_res or "tb" not in sp_res:
                combos[cid] = {"status": "incomplete", "model_kind": mk, "h3_transform": h3}
                continue
            cs_s, tb_s = sp_res["cs"], sp_res["tb"]
            combos[cid] = {
                "status": "ok",
                "model_kind": mk,
                "h3_transform": h3,
                "dec_het_feature": min(cs_s["het_feature_gain_ipw"], tb_s["het_feature_gain_ipw"]),
                "tb_het_feature": tb_s["het_feature_gain_ipw"],
                "cs_het_feature": cs_s["het_feature_gain_ipw"],
                "dec_homo": min(cs_s["homo_gain_ipw"], tb_s["homo_gain_ipw"]),
                "subgroup_tb_het_feature": tb_s["subgroup_het_feature"],
                "acc_cal_tb_het": tb_s["acc_cal_het"],
                "_paired_tb_he": tb_s["paired_het"],
                "_paired_tb_ho": tb_s["paired_homo"],
            }

    return panel_id, vkey, tag_h3, {"status": "ok", "n_rows": ctx["n_rows"], "n_companies": ctx["n_companies"], "dp": ctx["dp"], "combinations": combos}, float(time.perf_counter() - t0)


def _run_suite10b2_macro_view_worker(task):
    """Suite 10B-2 worker: probes requested macro policies on `Panel_A_ext` across `ridge_linear`, `spline_ridge`, `hgb`, and `mlp`. Pure given task."""
    sk = _require_nonlinear_stack()
    np, sp_stats = sk["np"], sk["sp_stats"]
    t0 = time.perf_counter()

    panel_id = "Panel_A_ext"
    vkey = task["vkey"]
    target_mps = tuple(task.get("macro_policies") or tuple(x[0] for x in SUITE10_MACRO_POLICIES))
    tag_mp = target_mps[0] if len(target_mps) == 1 else "all"
    selected_policies = tuple(p for p in SUITE10_MACRO_POLICIES if p[0] in target_mps)
    tier = "tier1" if vkey == "tier1" else "tier2"
    horizon_months = 0 if vkey == "tier1" else int(vkey[1:])
    rows_p, within_m, global_m, ratio_c = _extract_panel_rows_and_spec(panel_id, task["vrows"])
    raw_all = tuple(dict.fromkeys(within_m + global_m + ratio_c + ("lag1_w_gap", "real_2025_usd_mcap_fx", "earnings_yield")))

    ctx = _precompute_view_cv_context(
        rows_p, task["entity_master_rows"], task["feasible_pool_overrides"], {},
        tier=tier, horizon_months=horizon_months, macro_cols=(), raw_cols=raw_all, np=np,
    )
    if ctx.get("status") != "ok":
        return panel_id, vkey, tag_mp, {"status": ctx.get("status", "failed")}, float(time.perf_counter() - t0)
    ctx["tier"] = tier
    _attach_scale_cov_and_empty_het(ctx, np=np, sp_stats=sp_stats)

    rows = ctx["rows"]
    parsed = ctx["parsed_cols"]
    ey_all = parsed["earnings_yield"]
    is_tw_arr = ctx["is_tw_arr"]
    macro_cache = _prepare_macro_folds_by_policy(
        ctx, within_m, global_m, task["macro_series"], task["global_series"], task["cutoff_month"],
        selected_policies, sk,
    )

    inner_cache = {}
    ratio_mats = {}
    h2_mats = {}
    for sp_name in ("cs", "tb"):
        sp_prep = ctx["splits"][sp_name]
        if sp_prep["status"] != "ok":
            continue
        inner_cache[sp_name] = {}
        ratio_mats[sp_name] = []
        h2_mats[sp_name] = []
        for f_i, fp in enumerate(sp_prep["folds"]):
            tr_i, te_i = fp["tr_idxs"], fp["te_idxs"]
            tr_r, te_r = [rows[int(i)] for i in tr_i], [rows[int(i)] for i in te_i]
            inner_cache[sp_name][f_i] = precompute_inner_ridge_target_cache(
                ctx["m_arr"][tr_i], ctx["w_arr"][tr_i], tr_r, sp_name, horizon_months, np=np,
            )
            r_tr, r_te = [], []
            ok_r = True
            for rc in ratio_c:
                tr_res = apply_extended_hazard3_transform("robust_softsign", parsed[rc][tr_i], parsed[rc][te_i], tr_r, te_r, np, sp_stats)
                if tr_res.get("status") != "ok":
                    ok_r = False
                    break
                r_tr.append(tr_res["X_tr"][:, 0])
                r_te.append(tr_res["X_te"][:, 0])
            ratio_mats[sp_name].append((np.column_stack(r_tr), np.column_stack(r_te)) if ok_r else (None, None))
            h2_mats[sp_name].append(_build_h2_with_extended_h3("piecewise_centered", "robust_softsign", tr_i, te_i, ey_all, is_tw_arr, rows, np, sp_stats))

    combos = {}
    for mk in SUITE10_NONLINEAR_MODELS:
        for mp_id, _, _, _ in selected_policies:
            cid = f"{mk}__{mp_id}"
            sp_res = {}
            for sp_name in ("cs", "tb"):
                if sp_name not in inner_cache:
                    continue
                f_inputs = _build_fold_inputs_from_cache(
                    ctx, sp_name, macro_cache[(mp_id, sp_name)], ratio_mats[sp_name], h2_mats[sp_name], "pw_lin_iso", sk=sk,
                )
                if not f_inputs:
                    continue
                ev = _evaluate_folds_arbitrary_model(
                    ctx, sp_name, lambda k: f_inputs[k], mk, "pw_lin_iso",
                    horizon_months=horizon_months, inner_fold_cache=inner_cache[sp_name], sk=sk,
                )
                if ev.get("status") == "ok":
                    sp_res[sp_name] = ev
            if "cs" not in sp_res or "tb" not in sp_res:
                combos[cid] = {"status": "incomplete", "model_kind": mk, "macro_policy": mp_id}
                continue
            cs_s, tb_s = sp_res["cs"], sp_res["tb"]
            combos[cid] = {
                "status": "ok",
                "model_kind": mk,
                "macro_policy": mp_id,
                "dec_het_feature": min(cs_s["het_feature_gain_ipw"], tb_s["het_feature_gain_ipw"]),
                "tb_het_feature": tb_s["het_feature_gain_ipw"],
                "cs_het_feature": cs_s["het_feature_gain_ipw"],
                "dec_homo": min(cs_s["homo_gain_ipw"], tb_s["homo_gain_ipw"]),
                "subgroup_tb_het_feature": tb_s["subgroup_het_feature"],
                "acc_cal_tb_het": tb_s["acc_cal_het"],
                "_paired_tb_he": tb_s["paired_het"],
                "_paired_tb_ho": tb_s["paired_homo"],
            }

    return panel_id, vkey, tag_mp, {"status": "ok", "n_rows": ctx["n_rows"], "n_companies": ctx["n_companies"], "dp": ctx["dp"], "combinations": combos}, float(time.perf_counter() - t0)


def _eval_suite10b3_panel_view(panel_id, vk, vrows, em, fov, macro_series, global_series, *, sk=None):
    """Evaluates Suite 10B-3 causal regime extrapolation (`2004-2007 <-> 2010-2018`) for one `(panel_id, vk)` slice across `sc` (both directions) and `pw_lin_iso` (when `neg_ey >= 3`). Pure function."""
    if sk is None:
        sk = _require_nonlinear_stack()
    np, sp_stats = sk["np"], sk["sp_stats"]

    transfers = (
        ("fwd_2004_2007_to_2010_2018", "2004-01", "2007-12", "2010-01", "2018-12"),
        ("rev_2010_2018_to_2004_2007", "2010-01", "2018-12", "2004-01", "2007-12"),
    )
    policies_for_panel = (
        ("macro_option_ma", frozenset(), "unsmoothed"),
        ("macro_all_c3_softsign", None, "robust_softsign_c3"),
        ("macro_all_softsign", None, "robust_softsign"),
    ) if panel_id == "Panel_A" else tuple((mp_id, sm_cols, sm_fn) for mp_id, _, sm_cols, sm_fn in SUITE10_MACRO_POLICIES)

    h_m = 1 if vk == "h1" else 12
    rows_p, within_m, global_m, ratio_c = _extract_panel_rows_and_spec(panel_id, vrows)
    all_m = within_m + global_m
    v_doc = {}

    for t_id, tr_s, tr_e, te_s, te_e in transfers:
        tr_sub = [r for r in rows_p if tr_s <= str(r.get("buy_month") or "") <= tr_e and tr_s <= str(r.get("sell_month") or "") <= tr_e]
        te_sub = [r for r in rows_p if te_s <= str(r.get("buy_month") or "") <= te_e and te_s <= str(r.get("sell_month") or "") <= te_e]
        if len(tr_sub) < 40 or len(te_sub) < 40:
            v_doc[t_id] = {"status": "insufficient_rows"}
            continue

        tr_lo_i, tr_hi_i = _month_to_int(tr_s), _month_to_int(tr_e)
        stats_e = {}
        for col in within_m:
            stats_e[col] = {}
            for eco, cmap in macro_series.items():
                vals = [v for m_i, v in cmap.get(col, ()) if tr_lo_i <= m_i <= tr_hi_i and math.isfinite(v)]
                if len(vals) >= 2:
                    mu = math.fsum(vals) / len(vals)
                    sd = math.sqrt(max(0.0, math.fsum((x - mu) ** 2 for x in vals) / len(vals)))
                    if sd > 1e-12:
                        stats_e[col][eco] = (mu, sd)
        for col in global_m:
            vals = [v for m_i, v in global_series.get(col, ()) if tr_lo_i <= m_i <= tr_hi_i and math.isfinite(v)]
            if len(vals) >= 2:
                mu = math.fsum(vals) / len(vals)
                sd = math.sqrt(max(0.0, math.fsum((x - mu) ** 2 for x in vals) / len(vals)))
                if sd > 1e-12:
                    stats_e[col] = (mu, sd)

        def _macro_mat(sub_r):
            mat = np.empty((len(sub_r), len(all_m)), dtype=np.float64)
            for i, rr in enumerate(sub_r):
                eco = str(rr.get("home_economy_iso2") or rr.get("jurisdiction_exchange") or "")
                for j, col in enumerate(all_m):
                    st = stats_e[col].get(eco) if col in within_m else stats_e.get(col)
                    v = _parse_float_opt(rr.get(col))
                    if st is None or v is None:
                        return None
                    mat[i, j] = (v - st[0]) / st[1]
            return mat

        base_m_tr, base_m_te = _macro_mat(tr_sub), _macro_mat(te_sub)
        if base_m_tr is None or base_m_te is None:
            v_doc[t_id] = {"status": "missing_regime_macro_stats"}
            continue

        m_tr = np.array([float(r["m_direction"]) for r in tr_sub], dtype=np.float64)
        w_tr = np.array([float(r["w_gap"]) for r in tr_sub], dtype=np.float64)
        m_te = np.array([float(r["m_direction"]) for r in te_sub], dtype=np.float64)
        w_te = np.array([float(r["w_gap"]) for r in te_sub], dtype=np.float64)
        eids_te = [r["entity_id"] for r in te_sub]
        te_cos = sorted(set(eids_te))
        dp_te = compute_realized_stratum_ipw_weights(te_cos, em, side="train_company", feasible_pool_overrides=fov)["draw_prob_by_company"]
        is_tw_te = np.array([1.0 if r.get("jurisdiction_exchange") == "TW" else 0.0 for r in te_sub], dtype=np.float64)
        df_tr = float(_estimate_fold_student_t_df(m_tr))
        inner_c = precompute_inner_ridge_target_cache(m_tr, w_tr, tr_sub, "tb", h_m, np=np)

        def _sc_cov(sub_r_tr, sub_r_te):
            lw_tr = np.array([float(_parse_float_opt(r.get("lag1_w_gap")) or math.nan) for r in sub_r_tr], dtype=np.float64)
            lw_te = np.array([float(_parse_float_opt(r.get("lag1_w_gap")) or math.nan) for r in sub_r_te], dtype=np.float64)
            mc_tr = np.array([float(_parse_float_opt(r.get("real_2025_usd_mcap_fx")) or math.nan) for r in sub_r_tr], dtype=np.float64)
            mc_te = np.array([float(_parse_float_opt(r.get("real_2025_usd_mcap_fx")) or math.nan) for r in sub_r_te], dtype=np.float64)
            lw_ftr, lw_fte = np.isfinite(lw_tr), np.isfinite(lw_te)
            mc_ftr = np.isfinite(mc_tr) & (mc_tr > 0.0)
            mc_fte = np.isfinite(mc_te) & (mc_te > 0.0)
            if int(np.sum(lw_ftr)) < 10 or int(np.sum(mc_ftr)) < 10:
                return None, None
            lw_vte = lw_te[lw_fte] if int(np.sum(lw_fte)) >= 1 else np.array([float(lw_tr[lw_ftr][0])], dtype=np.float64)
            lw_rte = [sub_r_te[j] for j in np.flatnonzero(lw_fte)] if int(np.sum(lw_fte)) >= 1 else [sub_r_tr[int(np.flatnonzero(lw_ftr)[0])]]
            lw_r = apply_extended_hazard3_transform("robust_softsign", lw_tr[lw_ftr], lw_vte, [sub_r_tr[j] for j in np.flatnonzero(lw_ftr)], lw_rte, np, sp_stats)
            if lw_r.get("status") != "ok":
                return None, None
            slw_tr, slw_te = np.zeros(len(sub_r_tr)), np.zeros(len(sub_r_te))
            slw_tr[lw_ftr] = lw_r["X_tr"][:, 0]
            if int(np.sum(lw_fte)) >= 1:
                slw_te[lw_fte] = lw_r["X_te"][:, 0]
            lm = np.log10(mc_tr[mc_ftr])
            mu_mc, sd_mc = float(np.mean(lm)), max(1e-12, float(np.std(lm)))
            smc_tr, smc_te = np.zeros(len(sub_r_tr)), np.zeros(len(sub_r_te))
            smc_tr[mc_ftr] = (lm - mu_mc) / sd_mc
            if int(np.sum(mc_fte)) >= 1:
                smc_te[mc_fte] = (np.log10(mc_te[mc_fte]) - mu_mc) / sd_mc
            return np.column_stack([slw_tr, (~lw_ftr).astype(np.float64), smc_tr, (~mc_ftr).astype(np.float64)]), np.column_stack([slw_te, (~lw_fte).astype(np.float64), smc_te, (~mc_fte).astype(np.float64)])

        S_tr, S_te = _sc_cov(tr_sub, te_sub)
        if S_tr is None:
            v_doc[t_id] = {"status": "insufficient_scale_cov"}
            continue
        hs_empty = fit_and_score_heteroscedastic_scale_diagnostic(
            np.zeros((len(tr_sub), 0)), S_tr, m_tr, w_tr, np.zeros((len(te_sub), 0)), S_te, m_te, w_te,
            ridge_lambda=1e-4, fixed_m_df=df_tr, np=np, sp_stats=sp_stats,
        )
        b_he_co = {}
        for i, eid in enumerate(eids_te):
            b_he_co.setdefault(eid, []).append(float(hs_empty["het_joint_log10"][i]))
        base_het_ipw = compute_ipw_company_mean_score(b_he_co, dp_te)["ipw_company_mean_score"]

        comb_rows = tr_sub + te_sub
        tr_idx_c = np.arange(len(tr_sub), dtype=np.int64)
        te_idx_c = np.arange(len(tr_sub), len(comb_rows), dtype=np.int64)
        ey_comb = np.array([float(_parse_float_opt(r.get("earnings_yield")) if _parse_float_opt(r.get("earnings_yield")) is not None else math.nan) for r in comb_rows], dtype=np.float64)
        tw_comb = np.array([1.0 if r.get("jurisdiction_exchange") == "TW" else 0.0 for r in comb_rows], dtype=np.float64)
        n_pos_ey_tr = int(np.sum(np.isfinite(ey_comb[tr_idx_c]) & (ey_comb[tr_idx_c] > 0.0)))
        n_neg_ey_tr = int(np.sum(np.isfinite(ey_comb[tr_idx_c]) & (ey_comb[tr_idx_c] <= 0.0)))

        eval_specs = [(mp_id, sm_cols, sm_fn, "robust_softsign") for mp_id, sm_cols, sm_fn in policies_for_panel]
        if panel_id == "Panel_A":
            eval_specs.append(("macro_option_ma", frozenset(), "unsmoothed", "raw_z"))

        t_results = {}
        pw_lin_iso_statuses = set()
        for mp_id, sm_cols, sm_fn, h3_id in eval_specs:
            r_tr_l, r_te_l = [], []
            ok_ratios = True
            for rc in ratio_c:
                a_tr = np.array([float(_parse_float_opt(r.get(rc))) for r in tr_sub], dtype=np.float64)
                a_te = np.array([float(_parse_float_opt(r.get(rc))) for r in te_sub], dtype=np.float64)
                rr = apply_extended_hazard3_transform(h3_id, a_tr, a_te, tr_sub, te_sub, np, sp_stats)
                if rr.get("status") != "ok":
                    ok_ratios = False
                    break
                r_tr_l.append(rr["X_tr"][:, 0])
                r_te_l.append(rr["X_te"][:, 0])
            if not ok_ratios:
                continue
            xr_tr, xr_te = np.column_stack(r_tr_l), np.column_stack(r_te_l)

            M_tr, M_te = base_m_tr.copy(), base_m_te.copy()
            ok_macros = True
            if sm_fn != "unsmoothed":
                target_s = all_m if sm_cols is None else sm_cols
                for j, mc in enumerate(all_m):
                    if mc in target_s:
                        sr = apply_extended_hazard3_transform(sm_fn, base_m_tr[:, j], base_m_te[:, j], tr_sub, te_sub, np, sp_stats)
                        if sr.get("status") != "ok":
                            ok_macros = False
                            break
                        M_tr[:, j], M_te[:, j] = sr["X_tr"][:, 0], sr["X_te"][:, 0]
            if not ok_macros:
                continue

            h2_sc = _build_h2_with_extended_h3("symmetric_censored", h3_id, tr_idx_c, te_idx_c, ey_comb, tw_comb, comb_rows, np, sp_stats)
            h2_pw = _build_h2_with_extended_h3("piecewise_centered", h3_id, tr_idx_c, te_idx_c, ey_comb, tw_comb, comb_rows, np, sp_stats)
            pw_lin_iso_statuses.add(str(h2_pw.get("status", "unknown")))

            h2_modes_run = []
            if h2_sc.get("status") == "ok":
                h2_modes_run.append(("sc", h2_sc))
            if h2_pw.get("status") == "ok":
                h2_modes_run.append(("pw_lin_iso", h2_pw))

            sym_cache_by_mk = {}
            for hm_label, h2_r in h2_modes_run:
                H2_tr, H2_te = h2_r["X_tr"], h2_r["X_te"]
                X_sym_tr = np.column_stack([M_tr, xr_tr, H2_tr[:, :2]])
                X_sym_te = np.column_stack([M_te, xr_te, H2_te[:, :2]])
                ne_tr = H2_tr[:, 2] if (hm_label == "pw_lin_iso" and H2_tr.shape[1] >= 3) else None
                ne_te = H2_te[:, 2] if (hm_label == "pw_lin_iso" and H2_te.shape[1] >= 3) else None
                if hm_label == "pw_lin_iso":
                    mu_ep, sd_ep = float(np.mean(H2_tr[:, 0])), max(1e-12, float(np.std(H2_tr[:, 0])))
                    zep_tr, zep_te = (H2_tr[:, 0] - mu_ep) / sd_ep, (H2_te[:, 0] - mu_ep) / sd_ep
                    px_tr = np.column_stack([zep_tr * zep_tr, zep_tr * xr_tr[:, 0]])
                    px_te = np.column_stack([zep_te * zep_te, zep_te * xr_te[:, 0]])
                    max_x_te = float(np.max(np.abs(np.column_stack([X_sym_te, ne_te]))))
                else:
                    px_tr, px_te = None, None
                    max_x_te = float(np.max(np.abs(X_sym_te)))

                for mk in SUITE10_NONLINEAR_MODELS:
                    key = f"{mk}__{mp_id}__{h3_id}__{hm_label}"
                    reuse = sym_cache_by_mk.get(mk) if hm_label == "pw_lin_iso" else None
                    res = fit_predict_nonlinear_option2a_fold(
                        mk, hm_label, X_sym_tr, X_sym_te, ne_tr, ne_te, S_tr, S_te, m_tr, w_tr, m_te, w_te,
                        tr_rows=tr_sub, sp_name="tb", horizon_months=h_m, fixed_m_df=df_tr,
                        inner_cache=inner_c, poly_extra_tr=px_tr, poly_extra_te=px_te,
                        precomputed_sym_nl=reuse, sk=sk,
                    )
                    if hm_label == "sc" and res.get("status") == "ok" and res.get("sym_nl_cache") is not None:
                        sym_cache_by_mk[mk] = res["sym_nl_cache"]
                    if res.get("status") != "ok":
                        t_results[key] = {"status": res.get("status"), "max_abs_x_te": max_x_te}
                        continue
                    hs = res["hs"]
                    he_co = {}
                    for i, eid in enumerate(eids_te):
                        he_co.setdefault(eid, []).append(float(hs["het_joint_log10"][i]))
                    g_he = compute_ipw_company_mean_score(he_co, dp_te)["ipw_company_mean_score"] - base_het_ipw
                    ac_he = compute_ipw_accuracy_and_calibration(
                        eids_te=eids_te, m_te=m_te, w_te=w_te, pred_m=hs["pred_m"], pred_w_med=hs["pred_w_med"],
                        pred_w_mean=hs["pred_w_mean_het"], pit_m=hs["pit_m_het"], pit_w=hs["pit_w_het"],
                        is_tw_te=is_tw_te, pos_te_mask=hs["pos_te_mask"], dp=dp_te, np=np,
                    )
                    t_results[key] = {
                        "status": "ok",
                        "h2_mode": hm_label,
                        "max_abs_x_te": max_x_te,
                        "het_feature_gain_ipw": float(g_he),
                        "m_mae_pp": ac_he["m_mae_pp"],
                        "w_mae_pp": ac_he["w_mae_pp"],
                        "cal_err_95": ac_he["cal_err_95"],
                        "m95_tw": ac_he["m95_tw"],
                        "m95_us": ac_he["m95_us"],
                    }
        v_doc[t_id] = {
            "status": "ok",
            "n_tr": len(tr_sub),
            "n_te": len(te_sub),
            "n_pos_ey_tr": n_pos_ey_tr,
            "n_neg_ey_tr": n_neg_ey_tr,
            "pw_lin_iso_statuses": sorted(pw_lin_iso_statuses),
            "results": t_results,
        }
    return v_doc


def _run_suite10b3_panel_view_worker(task):
    """Picklable Suite 10B-3 worker evaluating causal regime extrapolation for one `(panel_id, vk)` slice. Pure given task."""
    t0 = time.perf_counter()
    res = _eval_suite10b3_panel_view(
        task["panel_id"], task["vkey"], task["vrows"],
        task["entity_master_rows"], task["feasible_pool_overrides"],
        task["macro_series"], task["global_series"],
    )
    return task["panel_id"], task["vkey"], res, float(time.perf_counter() - t0)


def run_suite10b3_regime_extrapolation(h1_rows, h12_rows, em, fov, macro_series, global_series, *, max_workers=4, sk=None):
    """Suite 10B-3: Causal regime extrapolation (`2004-2007 <-> 2010-2018`, `h1` & `h12`) across all 4 model families, macro policies, `sc`/`pw_lin_iso`, and `raw_z` ratio check on `Panel_A` & `Panel_A_ext`. Pure function."""
    if sk is None and int(max_workers) > 1:
        tasks = [
            {
                "panel_id": pid, "vkey": vk, "vrows": (h1_rows if vk == "h1" else h12_rows),
                "entity_master_rows": em, "feasible_pool_overrides": fov,
                "macro_series": macro_series, "global_series": global_series,
            }
            for pid in ("Panel_A", "Panel_A_ext") for vk in ("h1", "h12")
        ]
        out = {"Panel_A": {}, "Panel_A_ext": {}}
        for pid, vk, res, _ in _dispatch_pool_tasks(tasks, _run_suite10b3_panel_view_worker, max_workers):
            out[pid][vk] = res
        return out
    out = {}
    for pid in ("Panel_A", "Panel_A_ext"):
        out[pid] = {
            vk: _eval_suite10b3_panel_view(pid, vk, (h1_rows if vk == "h1" else h12_rows), em, fov, macro_series, global_series, sk=sk)
            for vk in ("h1", "h12")
        }
    return out


def _eval_suite10c_h2_view(vk, vrows, em, fov, *, sk=None):
    """Evaluates Suite 10C `H2` encoding `is_TW` leakage on `Standalone_Val` for one horizon view. Pure function."""
    if sk is None:
        sk = _require_nonlinear_stack()
    np, sp_stats = sk["np"], sk["sp_stats"]
    h_m = 1 if vk == "h1" else 12
    rows_sv, _, _, ratio_c = _extract_panel_rows_and_spec("Standalone_Val", vrows)
    ctx = _precompute_view_cv_context(
        rows_sv, em, fov, {}, tier="tier2", horizon_months=h_m, macro_cols=(), raw_cols=ratio_c + ("earnings_yield",), np=np,
    )
    if ctx.get("status") != "ok":
        return {"status": ctx.get("status")}
    rows, parsed, is_tw_arr = ctx["rows"], ctx["parsed_cols"], ctx["is_tw_arr"]
    ey_all = parsed["earnings_yield"]
    enc_splits = {k: {} for k in ("sc_2col", "pw_3col", "pw_quad_with_ratios")}
    for sp_name in ("cs", "tb"):
        sp_prep = ctx["splits"][sp_name]
        if sp_prep["status"] != "ok":
            continue
        for k in enc_splits:
            enc_splits[k][sp_name] = []
        for fp in sp_prep["folds"]:
            tr_i, te_i = fp["tr_idxs"], fp["te_idxs"]
            tr_r, te_r = [rows[int(i)] for i in tr_i], [rows[int(i)] for i in te_i]
            y_tr, y_te = is_tw_arr[tr_i].astype(np.int64), is_tw_arr[te_i].astype(np.int64)
            h2_sc = _build_h2_with_extended_h3("symmetric_censored", "robust_softsign", tr_i, te_i, ey_all, is_tw_arr, rows, np, sp_stats)
            h2_pw = _build_h2_with_extended_h3("piecewise_centered", "robust_softsign", tr_i, te_i, ey_all, is_tw_arr, rows, np, sp_stats)
            bm_tr = apply_extended_hazard3_transform("robust_softsign", parsed["book_to_market"][tr_i], parsed["book_to_market"][te_i], tr_r, te_r, np, sp_stats)
            dv_tr = apply_extended_hazard3_transform("robust_softsign", parsed["trailing_12m_div_yield"][tr_i], parsed["trailing_12m_div_yield"][te_i], tr_r, te_r, np, sp_stats)
            if h2_sc.get("status") != "ok" or h2_pw.get("status") != "ok" or bm_tr.get("status") != "ok" or dv_tr.get("status") != "ok":
                continue
            H_sc_tr, H_sc_te = h2_sc["X_tr"], h2_sc["X_te"]
            H_pw_tr, H_pw_te = h2_pw["X_tr"], h2_pw["X_te"]
            mu_ep, sd_ep = float(np.mean(H_pw_tr[:, 0])), max(1e-12, float(np.std(H_pw_tr[:, 0])))
            zep_tr, zep_te = (H_pw_tr[:, 0] - mu_ep) / sd_ep, (H_pw_te[:, 0] - mu_ep) / sd_ep
            mu_ne, sd_ne = float(np.mean(H_pw_tr[:, 2])), max(1e-12, float(np.std(H_pw_tr[:, 2])))
            zne_tr, zne_te = (H_pw_tr[:, 2] - mu_ne) / sd_ne, (H_pw_te[:, 2] - mu_ne) / sd_ne
            enc_splits["sc_2col"][sp_name].append((H_sc_tr, y_tr, H_sc_te, y_te))
            enc_splits["pw_3col"][sp_name].append((H_pw_tr, y_tr, H_pw_te, y_te))
            X_q_tr = np.column_stack([bm_tr["X_tr"][:, 0], dv_tr["X_tr"][:, 0], H_pw_tr, zep_tr * zep_tr, zep_tr * bm_tr["X_tr"][:, 0], zne_tr * zne_tr])
            X_q_te = np.column_stack([bm_tr["X_te"][:, 0], dv_tr["X_te"][:, 0], H_pw_te, zep_te * zep_te, zep_te * bm_tr["X_te"][:, 0], zne_te * zne_te])
            enc_splits["pw_quad_with_ratios"][sp_name].append((X_q_tr, y_tr, X_q_te, y_te))
    return {k: {sp: (_fit_eval_is_tw_probe_split(fl, sk=sk) if fl else {"status": "unavailable"}) for sp, fl in spm.items()} for k, spm in enc_splits.items()}


def _run_suite10c_h2_worker(task):
    """Picklable Suite 10C H2 worker."""
    t0 = time.perf_counter()
    res = _eval_suite10c_h2_view(task["vkey"], task["vrows"], task["entity_master_rows"], task["feasible_pool_overrides"])
    return "10C_h2", task["vkey"], res, float(time.perf_counter() - t0)


def _eval_suite10c_single_macro(col, z_scope, h1_rows, em, fov, macro_series, global_series, cutoff_month, *, sk=None):
    """Evaluates Suite 10C `1`-family shared macro `is_TW` leakage (`unsmoothed` vs `robust_softsign`). Pure function."""
    if sk is None:
        sk = _require_nonlinear_stack()
    np = sk["np"]
    c_rows = [r for r in h1_rows if _parse_float_opt(r.get(col)) is not None]
    ctx = _precompute_view_cv_context(c_rows, em, fov, {}, tier="tier2", horizon_months=1, macro_cols=(), raw_cols=(col,), np=np)
    if ctx.get("status") != "ok":
        return {"status": ctx.get("status")}
    ctx["tier"] = "tier2"
    is_tw_arr = ctx["is_tw_arr"]
    mc_cache = _prepare_macro_folds_by_policy(
        ctx,
        (col,) if z_scope == "within_economy" else (),
        (col,) if z_scope == "global" else (),
        macro_series,
        global_series,
        cutoff_month,
        (("unsmoothed_w5_z", 0, frozenset(), "unsmoothed"), ("robust_softsign", 1, {col}, "robust_softsign")),
        sk,
    )
    form_res = {}
    for fkey in ("unsmoothed_w5_z", "robust_softsign"):
        fold_xy = {}
        for sp_name in ("cs", "tb"):
            sp_prep = ctx["splits"][sp_name]
            if sp_prep["status"] != "ok":
                continue
            fold_xy[sp_name] = []
            for f_i, fp in enumerate(sp_prep["folds"]):
                xm_tr, xm_te = mc_cache[(fkey, sp_name)][f_i]
                if xm_tr is None:
                    continue
                fold_xy[sp_name].append((xm_tr, is_tw_arr[fp["tr_idxs"]].astype(np.int64), xm_te, is_tw_arr[fp["te_idxs"]].astype(np.int64)))
        form_res[fkey] = {sp: (_fit_eval_is_tw_probe_split(fl, sk=sk) if fl else {"status": "unavailable"}) for sp, fl in fold_xy.items()}
    return {"status": "ok", "n_rows": ctx["n_rows"], "n_companies": ctx["n_companies"], **form_res}


def _run_suite10c_single_macro_worker(task):
    """Picklable Suite 10C single-macro worker."""
    t0 = time.perf_counter()
    res = _eval_suite10c_single_macro(
        task["col"], task["z_scope"], task["vrows"], task["entity_master_rows"], task["feasible_pool_overrides"],
        task["macro_series"], task["global_series"], task["cutoff_month"],
    )
    return "10C_macro", task["col"], res, float(time.perf_counter() - t0)


def _eval_suite10c_stacked_panel(panel_id, h1_rows, em, fov, macro_series, global_series, cutoff_month, *, sk=None):
    """Evaluates Suite 10C stacked macro panel (`Panel_A` / `Panel_A_ext`) `is_TW` leakage across macro policies. Pure function."""
    if sk is None:
        sk = _require_nonlinear_stack()
    np, sp_stats = sk["np"], sk["sp_stats"]
    rows_p, within_m, global_m, ratio_c = _extract_panel_rows_and_spec(panel_id, h1_rows)
    ctx = _precompute_view_cv_context(
        rows_p, em, fov, {}, tier="tier2", horizon_months=1, macro_cols=(),
        raw_cols=within_m + global_m + ratio_c + ("earnings_yield",), np=np,
    )
    if ctx.get("status") != "ok":
        return {"status": ctx.get("status")}
    ctx["tier"] = "tier2"
    rows, parsed, is_tw_arr = ctx["rows"], ctx["parsed_cols"], ctx["is_tw_arr"]
    ey_all = parsed["earnings_yield"]
    policies_p = (SUITE10_MACRO_POLICIES[1], SUITE10_MACRO_POLICIES[2], SUITE10_MACRO_POLICIES[3]) if panel_id == "Panel_A" else SUITE10_MACRO_POLICIES
    mc_cache = _prepare_macro_folds_by_policy(ctx, within_m, global_m, macro_series, global_series, cutoff_month, policies_p, sk)

    sym_block_cache = {}
    for sp_name in ("cs", "tb"):
        sp_prep = ctx["splits"][sp_name]
        if sp_prep["status"] != "ok":
            continue
        sym_block_cache[sp_name] = []
        for fp in sp_prep["folds"]:
            tr_i, te_i = fp["tr_idxs"], fp["te_idxs"]
            tr_r, te_r = [rows[int(i)] for i in tr_i], [rows[int(i)] for i in te_i]
            r_tr = [apply_extended_hazard3_transform("robust_softsign", parsed[rc][tr_i], parsed[rc][te_i], tr_r, te_r, np, sp_stats) for rc in ratio_c]
            h2_pw = _build_h2_with_extended_h3("piecewise_centered", "robust_softsign", tr_i, te_i, ey_all, is_tw_arr, rows, np, sp_stats)
            if h2_pw.get("status") != "ok" or any(d.get("status") != "ok" for d in r_tr):
                sym_block_cache[sp_name].append((None, None))
            else:
                sym_tr = np.column_stack([d["X_tr"][:, 0] for d in r_tr] + [h2_pw["X_tr"]])
                sym_te = np.column_stack([d["X_te"][:, 0] for d in r_tr] + [h2_pw["X_te"]])
                sym_block_cache[sp_name].append((sym_tr, sym_te))

    p_res = {}
    for mp_id, _, _, _ in policies_p:
        macros_only_folds = {}
        full_stack_folds = {}
        for sp_name in ("cs", "tb"):
            sp_prep = ctx["splits"][sp_name]
            if sp_prep["status"] != "ok":
                continue
            macros_only_folds[sp_name] = []
            full_stack_folds[sp_name] = []
            for f_i, fp in enumerate(sp_prep["folds"]):
                xm_tr, xm_te = mc_cache[(mp_id, sp_name)][f_i]
                sr_tr, sr_te = sym_block_cache[sp_name][f_i]
                if xm_tr is None:
                    continue
                y_tr = is_tw_arr[fp["tr_idxs"]].astype(np.int64)
                y_te = is_tw_arr[fp["te_idxs"]].astype(np.int64)
                macros_only_folds[sp_name].append((xm_tr, y_tr, xm_te, y_te))
                if sr_tr is not None:
                    full_stack_folds[sp_name].append((np.column_stack([xm_tr, sr_tr]), y_tr, np.column_stack([xm_te, sr_te]), y_te))
        p_res[mp_id] = {
            "macros_only": {sp: (_fit_eval_is_tw_probe_split(fl, sk=sk) if fl else {"status": "unavailable"}) for sp, fl in macros_only_folds.items()},
            "macros_plus_ratios_h2_pw": {sp: (_fit_eval_is_tw_probe_split(fl, sk=sk) if fl else {"status": "unavailable"}) for sp, fl in full_stack_folds.items()},
        }
    return {"status": "ok", "n_rows": ctx["n_rows"], "n_companies": ctx["n_companies"], "policies": p_res}


def _run_suite10c_stacked_panel_worker(task):
    """Picklable Suite 10C stacked-panel worker."""
    t0 = time.perf_counter()
    res = _eval_suite10c_stacked_panel(
        task["panel_id"], task["vrows"], task["entity_master_rows"], task["feasible_pool_overrides"],
        task["macro_series"], task["global_series"], task["cutoff_month"],
    )
    return "10C_stack", task["panel_id"], res, float(time.perf_counter() - t0)


def run_suite10c_is_tw_probes(h1_rows, h12_rows, em, fov, macro_series, global_series, *, cutoff_month="2018-12", max_workers=10, sk=None):
    """Suite 10C: Linear (`LogReg`) and nonlinear (`HGBClassifier`, `MLPClassifier`) `is_TW` `ROC-AUC` & `BSS` probes across `H2` encodings, single `W5_2004` macros (`unsmoothed` vs `rob_soft`), and stacked macro panels (`CS` & `TB`). Pure function."""
    all_single = tuple((c, "within_economy") for c in SUITE10C_SINGLE_WITHIN_MACROS) + tuple((c, "global") for c in SUITE10C_SINGLE_GLOBAL_MACROS)
    if sk is None and int(max_workers) > 1:
        tasks = []
        for panel_id in ("Panel_A_ext", "Panel_A"):
            tasks.append((_run_suite10c_stacked_panel_worker, {"panel_id": panel_id, "vrows": h1_rows, "entity_master_rows": em, "feasible_pool_overrides": fov, "macro_series": macro_series, "global_series": global_series, "cutoff_month": cutoff_month}))
        for col, z_scope in all_single:
            m_sub = {e: {col: d[col]} for e, d in macro_series.items() if col in d} if z_scope == "within_economy" else {}
            g_sub = {col: global_series[col]} if (z_scope == "global" and col in global_series) else {}
            tasks.append((_run_suite10c_single_macro_worker, {"col": col, "z_scope": z_scope, "vrows": h1_rows, "entity_master_rows": em, "feasible_pool_overrides": fov, "macro_series": m_sub, "global_series": g_sub, "cutoff_month": cutoff_month}))
        for vk in ("h1", "h12"):
            tasks.append((_run_suite10c_h2_worker, {"vkey": vk, "vrows": (h1_rows if vk == "h1" else h12_rows), "entity_master_rows": em, "feasible_pool_overrides": fov}))

        h2_out, sm_out, st_out = {}, {}, {}
        workers = max(1, min(int(max_workers), os.cpu_count() or 1, len(tasks)))
        mp_ctx = multiprocessing.get_context("spawn")
        with concurrent.futures.ProcessPoolExecutor(max_workers=workers, mp_context=mp_ctx) as pool:
            futs = [pool.submit(fn, t) for fn, t in tasks]
            for fut in concurrent.futures.as_completed(futs):
                kind, key, res, _ = fut.result()
                if kind == "10C_h2":
                    h2_out[key] = res
                elif kind == "10C_macro":
                    sm_out[key] = res
                else:
                    st_out[key] = res
        return {"status": "ok", "h2_encodings": h2_out, "single_shared_macros_h1": sm_out, "stacked_macro_panels_h1": st_out}

    if sk is None:
        sk = _require_nonlinear_stack()
    return {
        "status": "ok",
        "h2_encodings": {vk: _eval_suite10c_h2_view(vk, (h1_rows if vk == "h1" else h12_rows), em, fov, sk=sk) for vk in ("h1", "h12")},
        "single_shared_macros_h1": {col: _eval_suite10c_single_macro(col, z_scope, h1_rows, em, fov, macro_series, global_series, cutoff_month, sk=sk) for col, z_scope in all_single},
        "stacked_macro_panels_h1": {pid: _eval_suite10c_stacked_panel(pid, h1_rows, em, fov, macro_series, global_series, cutoff_month, sk=sk) for pid in ("Panel_A", "Panel_A_ext")},
    }


def _dispatch_pool_tasks(tasks, worker_fn, max_workers):
    """Yields completed `(panel, view, ...)` results immediately via `as_completed` across bounded spawn workers. Pure helper."""
    workers = max(1, min(int(max_workers), os.cpu_count() or 1, len(tasks)))
    if workers > 1:
        mp_ctx = multiprocessing.get_context("spawn")
        with concurrent.futures.ProcessPoolExecutor(max_workers=workers, mp_context=mp_ctx) as pool:
            futs = [pool.submit(worker_fn, t) for t in tasks]
            for fut in concurrent.futures.as_completed(futs):
                yield fut.result()
    else:
        for t in tasks:
            yield worker_fn(t)


def _merge_panel_view_slice(raw_map, pid, vk, part):
    """Merges a fine-grained worker payload (`combinations`, optional `output_leakage_h1`) into `raw_map[pid][vk]`. Pure helper."""
    slot = raw_map[pid].setdefault(vk, {"status": "ok", "combinations": {}})
    if part.get("status") != "ok":
        slot["status"] = part.get("status", "failed")
        return
    slot["n_rows"] = part["n_rows"]
    slot["n_companies"] = part["n_companies"]
    slot["dp"] = part["dp"]
    slot["combinations"].update(part.get("combinations", {}))
    if part.get("output_leakage_h1"):
        slot.setdefault("output_leakage_h1", {}).update(part["output_leakage_h1"])


def _unified_worker_dispatch(item):
    """Unified dispatch entrypoint running any tagged Suite 10 worker cleanly inside one shared pool."""
    sub_id, fn, task = item
    return sub_id, fn(task)


def run_stage5_nonlinear_mitigation_diagnostics(
    *,
    data_dir,
    pipeline_dir,
    score_quadrants_arg="authorized",
    max_workers=10,
):
    """Executes Suite 10A-10C exploratory nonlinear diagnostics strictly on ledger-authorized open quadrants (`Q1_18 <= 2018-12`) across one unified wave-free worker pool under locked Stage 5 settings. Pure given disk state."""
    sk = _require_nonlinear_stack()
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

    within_all = tuple(dict.fromkeys(PANEL_A_EXT_WITHIN_MACRO_COLS + SUITE10C_SINGLE_WITHIN_MACROS))
    global_all = tuple(dict.fromkeys(PANEL_A_EXT_GLOBAL_MACRO_COLS + SUITE10C_SINGLE_GLOBAL_MACROS))
    v3_keys = ("tier1", "h1", "h12")

    scored_out = {}
    for q_id in score_quadrants:
        cut_m = "2018-12" if q_id.endswith("_18") else "2022-12"
        m_series = load_precutoff_macro_series_by_economy(aligned_p / "macro_monthly_panel.tsv", cutoff_month=cut_m, columns=within_all)
        g_series = _load_global_month_series(aligned_p / "macro_monthly_panel.tsv", global_all, cutoff_month=cut_m)

        def _base_task(pid, vk, **extra):
            return {
                "panel_id": pid,
                "vkey": vk,
                "vrows": loaded["stored_views"][q_id][vk],
                "entity_master_rows": loaded["entity_master_rows"],
                "feasible_pool_overrides": feasible_pool_overrides,
                "macro_series": m_series,
                "global_series": g_series,
                "cutoff_month": cut_m,
                **extra,
            }

        raw_10a1 = {pid: {} for pid in ("Standalone_Val", "Panel_A_OptionMA", "Panel_A_ext_OptionMA")}
        raw_10a2 = {pid: {} for pid in ("Standalone_Val", "Panel_A_OptionMA")}
        raw_10b1 = {pid: {} for pid in ("Panel_A_OptionMA", "Panel_B")}
        raw_10b2 = {"Panel_A_ext": {}}
        res_10b3 = {"Panel_A": {}, "Panel_A_ext": {}}
        res_10c_h2, res_10c_sm, res_10c_st = {}, {}, {}

        # Schedule heaviest tasks first into ONE unified worker pool so fast tasks backfill cleanly with 0 idle barriers
        unified_jobs = []
        for pid in ("Panel_A_OptionMA", "Standalone_Val"):
            for vk in ("tier1", "h1", "h12"):
                unified_jobs.append(("10A-2", _run_suite10a2_panel_view_worker, _base_task(pid, vk, model_kinds=("mlp",))))
        for vk in ("tier1", "h1", "h12"):
            for h3 in SUITE10_RATIO_SMOOTHERS:
                unified_jobs.append(("10B-1", _run_suite10b1_panel_view_worker, _base_task("Panel_A_OptionMA", vk, h3_transforms=(h3,))))
        for vk in ("tier1", "h1", "h12"):
            for mp_id, _, _, _ in SUITE10_MACRO_POLICIES:
                unified_jobs.append(("10B-2", _run_suite10b2_macro_view_worker, _base_task("Panel_A_ext", vk, macro_policies=(mp_id,))))
        for pid in ("Panel_A_ext", "Panel_A"):
            unified_jobs.append(("10B-3", _run_suite10b3_panel_view_worker, _base_task(pid, "h1")))
            unified_jobs.append(("10B-3", _run_suite10b3_panel_view_worker, _base_task(pid, "h12")))
            unified_jobs.append(("10C", _run_suite10c_stacked_panel_worker, _base_task(pid, "h1")))
        for pid in ("Standalone_Val", "Panel_A_OptionMA"):
            for vk in v3_keys:
                for mk in ("hgb", "spline_ridge", "ridge_linear"):
                    unified_jobs.append(("10A-2", _run_suite10a2_panel_view_worker, _base_task(pid, vk, model_kinds=(mk,))))
        for vk in v3_keys:
            for h3 in SUITE10_RATIO_SMOOTHERS:
                unified_jobs.append(("10B-1", _run_suite10b1_panel_view_worker, _base_task("Panel_B", vk, h3_transforms=(h3,))))
        for col, z_scope in tuple((c, "within_economy") for c in SUITE10C_SINGLE_WITHIN_MACROS) + tuple((c, "global") for c in SUITE10C_SINGLE_GLOBAL_MACROS):
            m_sub = {e: {col: d[col]} for e, d in m_series.items() if col in d} if z_scope == "within_economy" else {}
            g_sub = {col: g_series[col]} if (z_scope == "global" and col in g_series) else {}
            unified_jobs.append(("10C", _run_suite10c_single_macro_worker, {
                "col": col, "z_scope": z_scope, "vrows": loaded["stored_views"][q_id]["h1"],
                "entity_master_rows": loaded["entity_master_rows"], "feasible_pool_overrides": feasible_pool_overrides,
                "macro_series": m_sub, "global_series": g_sub, "cutoff_month": cut_m,
            }))
        for vk in ("h1", "h12"):
            unified_jobs.append(("10C", _run_suite10c_h2_worker, {
                "vkey": vk, "vrows": loaded["stored_views"][q_id][vk],
                "entity_master_rows": loaded["entity_master_rows"], "feasible_pool_overrides": feasible_pool_overrides,
            }))
        for pid in tuple(raw_10a1):
            for vk in v3_keys:
                unified_jobs.append(("10A-1", _run_suite10a1_panel_view_worker, _base_task(pid, vk)))

        t_s0 = time.perf_counter()
        n_done, n_tot = 0, len(unified_jobs)
        for sub_id, payload in _dispatch_pool_tasks(unified_jobs, _unified_worker_dispatch, max_workers):
            n_done += 1
            if sub_id == "10A-1":
                pid, vk, d, dt = payload
                raw_10a1[pid][vk] = d
                label = f"{pid} {vk}"
            elif sub_id == "10A-2":
                pid, vk, tag_m, d, dt = payload
                _merge_panel_view_slice(raw_10a2, pid, vk, d)
                label = f"{pid} {vk} {tag_m}"
            elif sub_id == "10B-1":
                pid, vk, tag_h3, d, dt = payload
                _merge_panel_view_slice(raw_10b1, pid, vk, d)
                label = f"{pid} {vk} {tag_h3}"
            elif sub_id == "10B-2":
                pid, vk, tag_mp, d, dt = payload
                _merge_panel_view_slice(raw_10b2, pid, vk, d)
                label = f"{pid} {vk} {tag_mp}"
            elif sub_id == "10B-3":
                pid, vk, d, dt = payload
                res_10b3[pid][vk] = d
                label = f"{pid} {vk}"
            else:
                kind, key, d, dt = payload
                if kind == "10C_h2":
                    res_10c_h2[key] = d
                elif kind == "10C_macro":
                    res_10c_sm[key] = d
                else:
                    res_10c_st[key] = d
                label = f"{kind} {key}"
            print(f"[{q_id} {n_done}/{n_tot} {sub_id} {label}] {dt:.1f}s (elapsed {time.perf_counter() - t_s0:.1f}s)", flush=True)

        agg_10a1 = _aggregate_suite10a1(raw_10a1)
        agg_10a2 = _aggregate_3v_combos(
            raw_10a2,
            lambda cids, tbl: (
                [(f"{mk}: pw_lin_iso_vs_pw_unconstrained", f"{mk}__pw_lin_iso", f"{mk}__pw_unconstrained") for mk in SUITE10_NONLINEAR_MODELS if f"{mk}__pw_unconstrained" in tbl]
                + [(f"{mk}: pw_lin_iso_vs_sc", f"{mk}__pw_lin_iso", f"{mk}__sc") for mk in SUITE10_NONLINEAR_MODELS]
                + [(f"{mk}: pw_unconstrained_vs_sc", f"{mk}__pw_unconstrained", f"{mk}__sc") for mk in SUITE10_NONLINEAR_MODELS if f"{mk}__pw_unconstrained" in tbl]
                + [(f"{mk}_pw_lin_iso_vs_ridge_lin", f"{mk}__pw_lin_iso", "ridge_linear__pw_lin_iso") for mk in ("spline_ridge", "hgb", "mlp")]
            ),
        )
        agg_10b1 = _aggregate_3v_combos(
            raw_10b1,
            lambda cids, tbl: [
                (f"{mk}: {h3}_vs_robust_softsign", f"{mk}__{h3}", f"{mk}__robust_softsign")
                for mk in SUITE10_NONLINEAR_MODELS
                for h3 in SUITE10_RATIO_SMOOTHERS
                if h3 != "robust_softsign"
            ],
        )
        agg_10b2 = _aggregate_3v_combos(
            raw_10b2,
            lambda cids, tbl: (
                [(f"{mk}: {mp}_vs_option_ma", f"{mk}__{mp}", f"{mk}__macro_option_ma") for mk in SUITE10_NONLINEAR_MODELS for mp, _, _, _ in SUITE10_MACRO_POLICIES if mp != "macro_option_ma"]
                + [(f"{mk}: {mp}_vs_none", f"{mk}__{mp}", f"{mk}__macro_none") for mk in SUITE10_NONLINEAR_MODELS for mp, _, _, _ in SUITE10_MACRO_POLICIES if mp != "macro_none"]
            ),
        )
        res_10c = {
            "status": "ok",
            "h2_encodings": res_10c_h2,
            "single_shared_macros_h1": res_10c_sm,
            "stacked_macro_panels_h1": res_10c_st,
        }

        scored_out[q_id] = {
            "cutoff_month": cut_m,
            "suite10a1_option_ma_linear_h2": agg_10a1,
            "suite10a2_nonlinear_h2": agg_10a2,
            "suite10b1_nonlinear_ratio_smoothers": agg_10b1,
            "suite10b2_nonlinear_macro_policies": agg_10b2,
            "suite10b3_nonlinear_regime_extrapolation": res_10b3,
            "suite10c_is_tw_leakage_probes": res_10c,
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
            "exploratory_internal_q1_18_only": True,
        },
        "scored_authorized_quadrants": scored_out,
    }
    assert_no_private_identifiers(report)
    payload_str = json.dumps(report, indent=2, sort_keys=True)
    if HOME_LEAK_RE.search(payload_str) or "C:\\Users\\" in payload_str:
        raise LockViolationError("Personal home path leaked into Suite 10 diagnostics payload")
    return report


def _print_suite10_compact_summary(report):
    """Prints a concise aggregate-only Suite 10 summary to stdout (zero private identifiers). Pure printer."""
    sb = report["scope_boundaries_enforced"]
    print(
        f"Stage5 Suite 10 Diagnostics: scored={sb['scored_open_quadrants']}, "
        f"locked_test_rows_read={sb['locked_test_rows_read']}, post_2018_value_rows_stored={sb['post_2018_value_rows_stored']}"
    )
    for q_id, q_doc in report["scored_authorized_quadrants"].items():
        for pid, pdoc in q_doc["suite10a1_option_ma_linear_h2"].items():
            if pdoc.get("status") != "ok":
                continue
            c = pdoc["paired_contrasts"].get("pw_lin_iso_minus_pw", {})
            print(
                f"  [{q_id} 10A-1 {pid}] pw_lin_iso-pw: d={c.get('delta_ipw', 0.0):+.5f} z={c.get('z_stat', 0.0):+.2f} "
                f"P={(c.get('one_sided_conf_gt0') or 0.5)*100:.1f}% audit={pdoc['four_method_safe_audit'].get('M1_plain_argmax_winner')}"
            )


def main(argv=None):
    """CLI entrypoint running Suite 10A-10C exploratory nonlinear diagnostics on open Q1_18."""
    parser = argparse.ArgumentParser(description="Run Stage 5 Suite 10 exploratory nonlinear mitigation diagnostics.")
    parser.add_argument("--data-dir", default="", help="Optional Data Downloads/Pipeline data override.")
    parser.add_argument("--pipeline-dir", default="", help="Optional Data pipeline directory override.")
    parser.add_argument("--out", "--output", "--output-json", dest="output_json", default="", help="Output JSON path.")
    parser.add_argument("--score-quadrants", default="authorized", help="Quadrants to score ('authorized' default, or comma-separated authorized quadrant IDs).")
    parser.add_argument("--max-workers", type=int, default=10, help="Bounded worker process count.")
    args = parser.parse_args(argv)

    repo_root = find_repo_root(Path(__file__).resolve())
    paths = build_project_paths(repo_root)
    data_dir = Path(args.data_dir).resolve() if args.data_dir else paths["pipeline_data_dir"]
    pipeline_dir = Path(args.pipeline_dir).resolve() if args.pipeline_dir else paths["pipeline_dir"]
    out_path = Path(args.output_json).resolve() if args.output_json else (data_dir / "processed" / "diagnostics" / "stage5_nonlinear_mitigation_diagnostics.json")

    report = run_stage5_nonlinear_mitigation_diagnostics(
        data_dir=data_dir,
        pipeline_dir=pipeline_dir,
        score_quadrants_arg=args.score_quadrants,
        max_workers=args.max_workers,
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    _print_suite10_compact_summary(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
