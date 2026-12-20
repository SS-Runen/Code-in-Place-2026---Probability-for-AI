"""Stage 5 (`evaluate-value --stage stage5`) execution engine implementing frozen `gate1_parameters_v5.json` and `d02_preregistration_v2.json` (`Option V2-A`: pooled `Tier 1 h = 0` + `Tier 2 h = 1` across `16` confirmatory families = `m_primary = 32`, `N_total = 2,600`, plus `8` exploratory families and `3` built-in controls `C1/C2/C3`).

Written on 2026-12-20 (Gemini 4 Neon in Google Antigravity) strictly implementing all student-locked Stage 5 rules (`Entries 252-273, 299, 303, 305, 307`):
- `D1 Option A + H6-Split`: `16` confirmatory (`n >= 30`) + `8` exploratory (`n < 30`) + `3` controls (`C1`, `C2`, `C3`).
- `D2 Option A pair1_10y_curve`: `(home_10y_yield, home_yield_curve)` (`home_short_rate` sensitivity-only).
- `D3 + D3-Window`: `W5_2004_tw_us_overlap` (`2004-01..cutoff`, purged on `TB`) within-economy z-scoring; ZERO `is_TW` or `model_stratum_id_*` predictor inputs.
- `D4a-ratio`: `robust_softsign` on financial ratios (`log10` + fold z-score on `real_2025_usd_mcap_fx`).
- `D4a-macro`: `Option M-A` selective `robust_softsign` strictly on `epu_global_index`, `home_m2_12m_pct`, `bis_credit_priv_gdp_adj_a`, and `us_treasury_deficit_outlay_pct`; coupled yield curves and all other macros remain unsmoothed `W5_2004` z-scores.
- `D4b Option H2-H`: `1`-family linear screening uses `pw` (`[ep, np, ne]` with `robust_softsign`) on `tw_us_valuation_stage4`.
- `D4c`: Dual-scale `Option 2A` `Student-t(m) + Hurdle-LogNormal(w)` scoring reporting BOTH locked **`D4c het` (primary)** AND **`homo` (companion)** side-by-side with exact paired `het - homo` confidence (`Delta_ipw, SE_eff, z, P(Delta > 0)`).
- Unified exact `fractions.Fraction` `5%` `BH` (primary) and `5%` `BY` (diagnostic) across `m_primary = 32` (`N_total = 2,600`), bounded-RAM (`<= 32 MB`) vectorized two-step placebo tests, `G1-23` real-SE `40,000`-draw Grid-Bayes check, and honest Gate `G1-25` pre-test prior (`14 Yes / 10 No`) scorecard. Zero locked-test (`Q2`/`Q4`) or post-`2018-12` (`G1-17`) value reads; zero individual prices, tickers, or `entity_id`s emitted.
"""
import concurrent.futures
import csv
import datetime
from fractions import Fraction
import json
import math
import multiprocessing
import os
from pathlib import Path

from core.calibration_diagnostics import _require_scientific_stack, assert_no_private_identifiers
from core.indexes import append_dataset_index_row
from core.locks import (
    LockViolationError,
    merge_frozen_gate1_with_addon_config,
    validate_open_training_request,
)
from core.retention import decide_batch_overwrite_action
from core.run_record import build_run_record_dict, sha256_file, write_run_record
from core.scoring import (
    compute_ipw_company_mean_score,
    compute_log_return_mae_rmse_pct,
    compute_realized_stratum_ipw_weights,
    evaluate_bh_fdr_exact,
)
from core.stage5_cross_hazard_interaction_diagnostics import load_precutoff_macro_series_by_economy
from core.stage5_feature_target_correlation import (
    GLOBAL_MACRO_COLS,
    LOG10_POSITIVE_SCALE_COLS,
    SINGLE_ECONOMY_MACRO_COLS,
)
from core.stage5_hazard_mitigation_diagnostics import HOME_LEAK_RE, _parse_float_opt
from core.stage5_locked_mitigation_and_macro_diagnostics import (
    LOCKED_WINDOW,
    _build_scale_cov_matrices,
    _compute_global_w5_z_pair,
    _load_global_month_series,
    build_canonical_24_family_specs,
)
from core.stage5_mitigation_selection_and_window_diagnostics import (
    _build_h2_with_extended_h3,
    _prepare_fixed_and_causal_window_stats,
    _row_month_str,
    _row_eco_code,
    apply_extended_hazard3_transform,
)
from core.stage5_nonlinear_mitigation_diagnostics import (
    OPTION_MA_LOCKED_MACRO_SMOOTH_COLS,
    score_option2a_predictions_both_scales,
)
from core.stage5_selective_smoothing_and_h2_confidence_diagnostics import (
    compute_fast_pit_coverages_50_90_95,
    compute_paired_comparison_with_confidence,
)
from core.streams import derive_stream_seed_int
from core.units import format_safe_aggregate_summary
from stages.stage3_align import MACRO_PANEL_COLUMNS
from stages.stage3_evaluate import (
    CONTROL_FAMILY_SPECS,
    LN10,
    MAX_CHUNK_BYTES,
    _estimate_fold_student_t_df,
    _fit_student_t_em_fixed_df,
    _load_open_q1_rows_from_aligned_tsv,
    _month_to_int,
    _student_t_log10_pdf,
    assign_four_state_verdict,
    build_company_split_folds,
    build_purged_time_block_folds,
    count_back_to_back_periods,
    fit_economy_ar1_params,
    generate_company_reassignment_placebo_chunk,
    generate_economy_ar1_placebo_chunk,
    verify_g1_23_coverage_on_ses,
)

FORBIDDEN_STAGE5_FEATURE_COLS = frozenset({
    "is_TW",
    "is_tw",
    "jurisdiction_exchange",
    "home_economy_iso2",
    "sampling_stratum_id",
    "model_stratum_id_2018_hist",
    "model_stratum_id_2022_hist",
    "entity_id",
})
DEFAULT_STAGE5_RIDGE_LAMBDA = 10.0
DEFAULT_STAGE5_SCALE_RIDGE = 10.0
DEFAULT_STAGE5_VAR_FLOOR = 1e-6

_FORK_VIEW_CTX = None


def _stage5_family_worker(task):
    """Fork worker evaluating one independent Stage 5 family/control with deterministic per-family seed and pinned single-thread BLAS."""
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"
    kind, fid, spec, stream_suffix = task
    ctx = _FORK_VIEW_CTX
    res = _evaluate_one_stage5_family(
        spec,
        ctx["open_rows"],
        ctx["em_rows"],
        tier=ctx["tier"],
        horizon_months=ctx["hm"],
        cutoff_month=ctx["cutoff_month"],
        macro_series_by_eco=ctx["macro_series"],
        global_series=ctx["global_series"],
        feasible_pool_overrides=ctx["fov"],
        master_seed=ctx["master_seed"],
        n1_placebo=ctx["n1"],
        k_max=ctx["k_max"],
        n_total_placebo=ctx["n_total"],
        stream_suffix=stream_suffix,
    )
    return kind, fid, res


def _assert_zero_jurisdiction_features(columns):
    bad = sorted(FORBIDDEN_STAGE5_FEATURE_COLS.intersection(set(columns)))
    if bad:
        raise LockViolationError(f"Refused: forbidden jurisdiction/metadata predictor(s) in Stage 5 evaluate-value: {bad}")


def _extract_macro_fold_matrix(
    col,
    tr_rows,
    te_rows,
    *,
    is_tb,
    tier,
    cutoff_month,
    macro_series_by_eco,
    global_series,
    np,
    sp_stats,
):
    """Computes `W5_2004_tw_us_overlap` (purged on `TB`) z-score and optional `Option M-A` `robust_softsign` for one macro column on one fold. Pure function."""
    cut_int = _month_to_int(str(cutoff_month))
    if is_tb:
        if tier == "tier1":
            ex_min, ex_max = None, None
            ex_set = {int(_month_to_int(_row_month_str(r))) for r in te_rows}
        else:
            ex_min = int(min(_month_to_int(_row_month_str(r)) for r in te_rows))
            ex_max = int(max(_month_to_int(str(r.get("sell_month") or "")) for r in te_rows))
            ex_set = None
    else:
        ex_min, ex_max, ex_set = None, None, None

    if col in GLOBAL_MACRO_COLS:
        tr_vals = np.array([float(_parse_float_opt(r.get(col))) for r in tr_rows], dtype=np.float64)
        te_vals = np.array([float(_parse_float_opt(r.get(col))) for r in te_rows], dtype=np.float64)
        z_tr, z_te = _compute_global_w5_z_pair(
            global_series.get(col, ()), tr_vals, te_vals,
            cutoff_int=cut_int, exclude_min_int=ex_min, exclude_max_int=ex_max, exclude_set=ex_set, np=np,
        )
        if z_tr is None:
            return None, None
    else:
        wp = _prepare_fixed_and_causal_window_stats(
            macro_series_by_eco, (col,), cutoff_month=str(cutoff_month),
            exclude_min_int=ex_min, exclude_max_int=ex_max, exclude_month_ints=ex_set,
        )
        f_stats = wp["fixed_by_rule"].get(LOCKED_WINDOW, {})
        z_tr = np.empty(len(tr_rows), dtype=np.float64)
        z_te = np.empty(len(te_rows), dtype=np.float64)
        for arr_out, r_sub in ((z_tr, tr_rows), (z_te, te_rows)):
            for i, r in enumerate(r_sub):
                eco = _row_eco_code(r)
                val = _parse_float_opt(r.get(col))
                st = f_stats.get(eco, {}).get(col)
                if val is None or st is None:
                    return None, None
                arr_out[i] = (float(val) - st[0]) / st[1]

    if col in OPTION_MA_LOCKED_MACRO_SMOOTH_COLS:
        tres = apply_extended_hazard3_transform("robust_softsign", z_tr, z_te, tr_rows, te_rows, np, sp_stats)
        if tres.get("status") != "ok":
            return None, None
        return tres["X_tr"][:, 0], tres["X_te"][:, 0]
    return z_tr, z_te


def _build_locked_family_fold_design(
    family_spec,
    all_rows,
    tr_idxs,
    te_idxs,
    *,
    is_tb,
    tier,
    cutoff_month,
    macro_series_by_eco,
    global_series,
    np,
    sp_stats,
):
    """Builds the exact Stage 5 locked preprocessing design matrices `(X_tr, X_te)` for one family on one fold strictly without test leakage. Pure function."""
    cols = tuple(family_spec["columns"])
    _assert_zero_jurisdiction_features(cols)
    macro_set = set(MACRO_PANEL_COLUMNS)
    tr_rows = [all_rows[int(i)] for i in tr_idxs]
    te_rows = [all_rows[int(i)] for i in te_idxs]
    is_tw_all = np.array(
        [1.0 if str(r.get("jurisdiction_exchange") or "").strip().upper() == "TW" else 0.0 for r in all_rows],
        dtype=np.float64,
    )

    parts_tr = []
    parts_te = []
    for col in cols:
        if col in macro_set:
            c_tr, c_te = _extract_macro_fold_matrix(
                col, tr_rows, te_rows, is_tb=is_tb, tier=tier, cutoff_month=cutoff_month,
                macro_series_by_eco=macro_series_by_eco, global_series=global_series, np=np, sp_stats=sp_stats,
            )
            if c_tr is None:
                return None, None, "macro_stats_unavailable"
            parts_tr.append(c_tr.reshape(-1, 1))
            parts_te.append(c_te.reshape(-1, 1))
        elif col == "earnings_yield":
            ey_all = np.array(
                [float(v) if (v := _parse_float_opt(r.get(col))) is not None else math.nan for r in all_rows],
                dtype=np.float64,
            )
            h2 = _build_h2_with_extended_h3(
                "piecewise_centered", "robust_softsign", tr_idxs, te_idxs, ey_all, is_tw_all, all_rows, np, sp_stats,
            )
            if h2.get("status") != "ok":
                return None, None, f"h2_{h2.get('status')}"
            parts_tr.append(h2["X_tr"])
            parts_te.append(h2["X_te"])
        elif col in LOG10_POSITIVE_SCALE_COLS:
            v_tr = np.array([float(_parse_float_opt(r.get(col))) for r in tr_rows], dtype=np.float64)
            v_te = np.array([float(_parse_float_opt(r.get(col))) for r in te_rows], dtype=np.float64)
            if np.any(v_tr <= 0.0) or np.any(v_te <= 0.0):
                return None, None, "nonpositive_log10_scale"
            lv_tr = np.log10(v_tr)
            lv_te = np.log10(v_te)
            mu = float(np.mean(lv_tr))
            sd = float(np.std(lv_tr))
            sd = sd if sd > 1e-12 else 1.0
            parts_tr.append(((lv_tr - mu) / sd).reshape(-1, 1))
            parts_te.append(((lv_te - mu) / sd).reshape(-1, 1))
        else:
            v_tr = np.array([float(_parse_float_opt(r.get(col))) for r in tr_rows], dtype=np.float64)
            v_te = np.array([float(_parse_float_opt(r.get(col))) for r in te_rows], dtype=np.float64)
            tres = apply_extended_hazard3_transform("robust_softsign", v_tr, v_te, tr_rows, te_rows, np, sp_stats)
            if tres.get("status") != "ok":
                return None, None, f"h3_{tres.get('status')}"
            parts_tr.append(tres["X_tr"])
            parts_te.append(tres["X_te"])

    if not parts_tr:
        return np.zeros((len(tr_rows), 0), dtype=np.float64), np.zeros((len(te_rows), 0), dtype=np.float64), "ok"
    return np.column_stack(parts_tr), np.column_stack(parts_te), "ok"


def _fit_predict_ridge_location(X_tr, m_tr, w_tr, X_te, *, fold_df, ridge_lambda, np):
    """Fits Student-t EM fixed-`df` ridge for `m` and OLS ridge for `ln(w)` on `w > 0`. Pure function."""
    n_tr, p = X_tr.shape
    n_te = X_te.shape[0]
    if p == 0:
        A_tr = np.ones((1, n_tr, 1), dtype=np.float64)
        A_te = np.ones((n_te, 1), dtype=np.float64)
        reg = np.zeros((1, 1), dtype=np.float64)
    else:
        mu = np.mean(X_tr, axis=0)
        sd = np.std(X_tr, axis=0)
        sd = np.where(sd < 1e-12, 1.0, sd)
        Z_tr = (X_tr - mu[None, :]) / sd[None, :]
        Z_te = (X_te - mu[None, :]) / sd[None, :]
        A_tr = np.column_stack([np.ones(n_tr, dtype=np.float64), Z_tr])[None, :, :]
        A_te = np.column_stack([np.ones(n_te, dtype=np.float64), Z_te])
        reg = np.zeros((p + 1, p + 1), dtype=np.float64)
        reg[1:, 1:] = float(ridge_lambda) * np.eye(p, dtype=np.float64)

    beta_m, _ = _fit_student_t_em_fixed_df(A_tr, m_tr, float(fold_df), reg=reg, var_floor=DEFAULT_STAGE5_VAR_FLOOR)
    pm_tr = A_tr[0] @ beta_m[0]
    pm_te = A_te @ beta_m[0]

    pos_tr = w_tr > 0.0
    z_tr_pos = np.log(w_tr[pos_tr])
    A_pos = A_tr[0, pos_tr, :]
    beta_z = np.linalg.solve((A_pos.T @ A_pos) + reg, A_pos.T @ z_tr_pos)
    pz_tr_pos = A_pos @ beta_z
    pz_te = A_te @ beta_z
    return pm_tr, pm_te, pz_tr_pos, pz_te, pos_tr


def evaluate_cv_gain_batched_placebos_stage5_both_scales(
    X_batch,
    m_arr,
    w_arr,
    company_idx,
    n_companies,
    comp_weights_norm,
    fold_cache,
    base_ipw_het,
    base_ipw_homo,
    *,
    ridge_lambda=DEFAULT_STAGE5_RIDGE_LAMBDA,
    scale_ridge=DEFAULT_STAGE5_SCALE_RIDGE,
    var_floor=DEFAULT_STAGE5_VAR_FLOOR,
):
    """Vectorized bounded-memory Stage 5 evaluator scoring `B` placebo copies simultaneously under BOTH locked `D4c het` AND `homo` `Option 2A` heads, mathematically matching `score_option2a_predictions_both_scales`. Pure function."""
    np, sp_stats, _, _ = _require_scientific_stack()
    B, _, p = X_batch.shape
    comp_sum_het = np.zeros((B, n_companies), dtype=np.float64)
    comp_sum_homo = np.zeros((B, n_companies), dtype=np.float64)
    comp_cnt = np.zeros(n_companies, dtype=np.float64)

    reg = np.zeros((p + 1, p + 1), dtype=np.float64)
    if p > 0 and ridge_lambda > 0.0:
        reg[1:, 1:] = float(ridge_lambda) * np.eye(p, dtype=np.float64)

    for fc in fold_cache:
        tr_i = fc["tr_idxs"]
        te_i = fc["te_idxs"]
        n_tr = tr_i.size
        n_te = te_i.size
        nu_m = float(fc["fold_df"])
        m_tr = m_arr[tr_i]
        m_te = m_arr[te_i]
        w_tr = w_arr[tr_i]
        w_te = w_arr[te_i]
        pos_tr = fc["pos_tr"]
        pos_te = fc["pos_te"]
        z_tr_pos = fc["z_tr_pos"]
        log10_p0 = fc["log10_p0"]
        log10_1mp0 = fc["log10_1mp0"]

        X_tr = X_batch[:, tr_i, :]
        mu = X_tr.mean(axis=1, keepdims=True)
        sd = X_tr.std(axis=1, keepdims=True)
        sd = np.where(sd < 1e-12, 1.0, sd)
        Z_tr = (X_tr - mu) / sd
        Z_te = (X_batch[:, te_i, :] - mu) / sd
        A_tr = np.concatenate([fc["ones_tr"][:1].repeat(B, axis=0), Z_tr], axis=2)
        A_te = np.concatenate([fc["ones_te"][:1].repeat(B, axis=0), Z_te], axis=2)

        # Student-t EM fixed-df ridge for m
        beta_m, _ = _fit_student_t_em_fixed_df(A_tr, m_tr, nu_m, reg=reg, var_floor=var_floor)
        pm_tr = np.einsum("bni,bi->bn", A_tr, beta_m)
        pm_te = np.einsum("bni,bi->bn", A_te, beta_m)
        r_m_tr = m_tr[None, :] - pm_tr
        err_m_te = m_te[None, :] - pm_te
        r_m_sq = r_m_tr * r_m_tr

        # OLS ridge for ln(w) on w > 0
        A_pos = A_tr[:, pos_tr, :]
        G_z = np.einsum("bni,bnj->bij", A_pos, A_pos) + reg[None, :, :]
        rhs_z = np.einsum("bni,n->bi", A_pos, z_tr_pos)
        beta_z = np.linalg.solve(G_z, rhs_z[..., None])[..., 0]
        pz_tr_pos = np.einsum("bni,bi->bn", A_pos, beta_z)
        pz_te = np.einsum("bni,bi->bn", A_te, beta_z)
        r_z_pos = z_tr_pos[None, :] - pz_tr_pos
        r_z_sq = r_z_pos * r_z_pos

        # 1) Homoscedastic residual variances (matching score_option2a_predictions_both_scales)
        var_m_ho = np.maximum(np.mean(r_m_sq, axis=1) * max(0.25, (nu_m - 2.0) / nu_m), float(var_floor))
        for _ in range(40):
            tau = (nu_m + 1.0) / (nu_m + r_m_sq / var_m_ho[:, None])
            new_sq = np.maximum(np.mean(tau * r_m_sq, axis=1) / np.maximum(1e-12, np.mean(tau, axis=1)), float(var_floor))
            if float(np.max(np.abs(new_sq - var_m_ho))) <= 1e-12:
                var_m_ho = new_sq
                break
            var_m_ho = new_sq
        var_z_ho = np.maximum(np.mean(r_z_sq, axis=1), float(var_floor)) if z_tr_pos.size else np.full(B, float(var_floor))

        # 2) Heteroscedastic D4c scale head (exact precomputed projection matrix per fold)
        log_abs_rm = 0.5 * np.log(r_m_sq + 1e-8)
        log_abs_rm_c = log_abs_rm - np.mean(log_abs_rm, axis=1, keepdims=True)
        beta_sm = log_abs_rm_c @ fc["P_m_T"]
        mult_m_tr = np.clip(np.exp(np.clip(beta_sm @ fc["Zs_m_tr_c_T"], -1.4, 1.4)), 0.25, 4.0)
        mult_m_te = np.clip(np.exp(np.clip(beta_sm @ fc["Zs_m_te_c_T"], -1.4, 1.4)), 0.25, 4.0)
        norm_r_sq = r_m_sq / (mult_m_tr * mult_m_tr)
        v_m0 = np.maximum(var_m_ho.copy(), float(var_floor))
        for _ in range(10):
            u_em = (nu_m + 1.0) / (nu_m + (norm_r_sq / v_m0[:, None]))
            v_m0 = np.maximum(np.mean(u_em * norm_r_sq, axis=1), float(var_floor))
        var_m_he_te = v_m0[:, None] * (mult_m_te * mult_m_te)

        if fc["has_het_z"]:
            log_abs_rz = 0.5 * np.log(r_z_sq + 1e-8)
            log_abs_rz_c = log_abs_rz - np.mean(log_abs_rz, axis=1, keepdims=True)
            beta_sz = log_abs_rz_c @ fc["P_z_T"]
            mult_z_tr = np.clip(np.exp(np.clip(beta_sz @ fc["Zs_z_tr_c_T"], -1.4, 1.4)), 0.25, 4.0)
            mult_z_te = np.clip(np.exp(np.clip(beta_sz @ fc["Zs_z_te_c_T"], -1.4, 1.4)), 0.25, 4.0)
            v_z0 = np.maximum(np.mean((r_z_pos / mult_z_tr) ** 2, axis=1), float(var_floor))
            var_z_he_te = v_z0[:, None] * (mult_z_te * mult_z_te)
        else:
            var_z_he_te = np.repeat(var_z_ho[:, None], n_te, axis=1)

        # Log10 densities
        m_ll_ho = _student_t_log10_pdf(err_m_te, nu_m, var_m_ho[:, None])
        m_ll_he = _student_t_log10_pdf(err_m_te, nu_m, var_m_he_te)

        w_ll_ho = np.full((B, n_te), log10_p0, dtype=np.float64)
        w_ll_he = np.full((B, n_te), log10_p0, dtype=np.float64)
        if np.any(pos_te):
            z_obs = fc["z_te_obs"]
            pz_obs = pz_te[:, pos_te]
            ll_pos_ho = (-z_obs[None, :] - 0.5 * np.log(2.0 * math.pi * var_z_ho[:, None]) - 0.5 * ((z_obs[None, :] - pz_obs) ** 2) / var_z_ho[:, None]) / LN10
            vz_he_pos = var_z_he_te[:, pos_te]
            ll_pos_he = (-z_obs[None, :] - 0.5 * np.log(2.0 * math.pi * vz_he_pos) - 0.5 * ((z_obs[None, :] - pz_obs) ** 2) / vz_he_pos) / LN10
            w_ll_ho[:, pos_te] = log10_1mp0 + ll_pos_ho
            w_ll_he[:, pos_te] = log10_1mp0 + ll_pos_he

        j_ho = m_ll_ho + w_ll_ho
        j_he = m_ll_he + w_ll_he
        te_co_idx = company_idx[te_i]
        for b_i in range(B):
            np.add.at(comp_sum_homo[b_i], te_co_idx, j_ho[b_i])
            np.add.at(comp_sum_het[b_i], te_co_idx, j_he[b_i])
        np.add.at(comp_cnt, te_co_idx, 1.0)

    valid_co = comp_cnt > 0.0
    cm_he = np.zeros((B, n_companies), dtype=np.float64)
    cm_ho = np.zeros((B, n_companies), dtype=np.float64)
    cm_he[:, valid_co] = comp_sum_het[:, valid_co] / comp_cnt[None, valid_co]
    cm_ho[:, valid_co] = comp_sum_homo[:, valid_co] / comp_cnt[None, valid_co]
    w_eff = comp_weights_norm * valid_co
    w_eff = w_eff / np.sum(w_eff)
    return (cm_he @ w_eff) - float(base_ipw_het), (cm_ho @ w_eff) - float(base_ipw_homo)


def _prepare_fold_scale_cache(S_tr, S_te, tr_idxs, te_idxs, m_arr, w_arr, *, scale_ridge, np):
    """Precomputes fold `D4c het` projection matrices and hurdle constants for fast exact vectorized placebos. Pure function."""
    n_tr = tr_idxs.size
    n_te = te_idxs.size
    w_tr = w_arr[tr_idxs]
    w_te = w_arr[te_idxs]
    pos_tr = w_tr > 0.0
    pos_te = w_te > 0.0
    n_zero = int(n_tr - np.sum(pos_tr))
    p0 = (n_zero + 0.5) / (n_tr + 1.0)

    mu_s = S_tr.mean(axis=0)
    sd_s = S_tr.std(axis=0)
    sd_s = np.where(sd_s < 1e-12, 1.0, sd_s)
    Zs_tr = (S_tr - mu_s[None, :]) / sd_s[None, :]
    Zs_te = (S_te - mu_s[None, :]) / sd_s[None, :]
    q_s = int(Zs_tr.shape[1])
    eye_s = float(scale_ridge) * np.eye(q_s, dtype=np.float64)

    Zs_m_mean = Zs_tr.mean(axis=0)
    Zs_m_tr_c = Zs_tr - Zs_m_mean[None, :]
    Zs_m_te_c = Zs_te - Zs_m_mean[None, :]
    P_m = np.linalg.solve((Zs_m_tr_c.T @ Zs_m_tr_c) + eye_s, Zs_m_tr_c.T)

    has_het_z = int(np.sum(pos_tr)) >= max(4, q_s + 2)
    if has_het_z:
        Zs_pos = Zs_tr[pos_tr]
        Zs_z_mean = Zs_pos.mean(axis=0)
        Zs_z_tr_c = Zs_pos - Zs_z_mean[None, :]
        Zs_z_te_c = Zs_te - Zs_z_mean[None, :]
        P_z = np.linalg.solve((Zs_z_tr_c.T @ Zs_z_tr_c) + eye_s, Zs_z_tr_c.T)
    else:
        Zs_z_tr_c = np.zeros((0, q_s), dtype=np.float64)
        Zs_z_te_c = np.zeros((0, q_s), dtype=np.float64)
        P_z = np.zeros((q_s, 0), dtype=np.float64)

    return {
        "tr_idxs": tr_idxs,
        "te_idxs": te_idxs,
        "fold_df": float(_estimate_fold_student_t_df(m_arr[tr_idxs])),
        "pos_tr": pos_tr,
        "pos_te": pos_te,
        "z_tr_pos": np.log(w_tr[pos_tr]),
        "z_te_obs": np.log(w_te[pos_te]) if np.any(pos_te) else np.zeros(0, dtype=np.float64),
        "log10_p0": math.log10(p0),
        "log10_1mp0": math.log10(1.0 - p0),
        "ones_tr": np.ones((1, n_tr, 1), dtype=np.float64),
        "ones_te": np.ones((1, n_te, 1), dtype=np.float64),
        "P_m_T": P_m.T,
        "Zs_m_tr_c_T": Zs_m_tr_c.T,
        "Zs_m_te_c_T": Zs_m_te_c.T,
        "has_het_z": has_het_z,
        "P_z_T": P_z.T,
        "Zs_z_tr_c_T": Zs_z_tr_c.T,
        "Zs_z_te_c_T": Zs_z_te_c.T,
    }


def _evaluate_one_stage5_family(
    spec,
    rows_view,
    entity_master_rows,
    *,
    tier,
    horizon_months,
    cutoff_month,
    macro_series_by_eco,
    global_series,
    feasible_pool_overrides,
    master_seed,
    n1_placebo=200,
    k_max=10,
    n_total_placebo=2600,
    ridge_lambda=DEFAULT_STAGE5_RIDGE_LAMBDA,
    scale_ridge=DEFAULT_STAGE5_SCALE_RIDGE,
    stream_suffix="primary",
):
    """Evaluates one Stage 5 family/control strictly under locked Stage 5 preprocessing across BOTH `D4c het` AND `homo` with exact dual-scale two-step placebos. Pure function."""
    np, sp_stats, _, _ = _require_scientific_stack()
    cols = tuple(spec["columns"])
    _assert_zero_jurisdiction_features(cols)
    m_key = "month" if tier == "tier1" else "buy_month"

    # Complete-case filter on non-earnings_yield columns (earnings_yield preserves TW MNAR rows cleanly under D4b pw!)
    req_non_ey = [c for c in cols if c != "earnings_yield"]
    sub = [
        r for r in rows_view
        if all(_parse_float_opt(r.get(c)) is not None for c in req_non_ey)
        and all(
            (_parse_float_opt(r.get(c)) or 0.0) > 0.0
            for c in req_non_ey
            if c in LOG10_POSITIVE_SCALE_COLS
        )
    ]
    if len(sub) < 20:
        return {"status": "insufficient_observed_rows", "family_id": spec["family_id"], "n_rows": len(sub), "n_companies": len({r["entity_id"] for r in sub})}

    uniq_cos = sorted({r["entity_id"] for r in sub})
    if len(uniq_cos) < 5:
        return {"status": "insufficient_companies", "family_id": spec["family_id"], "n_rows": len(sub), "n_companies": len(uniq_cos)}

    sub_ipw = compute_realized_stratum_ipw_weights(
        uniq_cos, entity_master_rows, side="train_company", weight_basis="train", feasible_pool_overrides=feasible_pool_overrides,
    )
    dp = sub_ipw["draw_prob_by_company"]
    co_to_idx = {c: i for i, c in enumerate(uniq_cos)}
    company_idx = np.array([co_to_idx[r["entity_id"]] for r in sub], dtype=np.int64)
    w_raw = np.array([1.0 / dp[c] for c in uniq_cos], dtype=np.float64)
    comp_w_norm = w_raw / float(np.sum(w_raw))

    m_arr = np.array([float(r["m_direction"]) for r in sub], dtype=np.float64)
    w_arr = np.array([float(r["w_gap"]) for r in sub], dtype=np.float64)
    is_tw_arr = np.array([1.0 if str(r.get("jurisdiction_exchange") or "").strip().upper() == "TW" else 0.0 for r in sub], dtype=np.float64)
    parsed_s = {
        "lag1_w_gap": np.array([float(v) if (v := _parse_float_opt(r.get("lag1_w_gap"))) is not None else math.nan for r in sub], dtype=np.float64),
        "real_2025_usd_mcap_fx": np.array([float(v) if (v := _parse_float_opt(r.get("real_2025_usd_mcap_fx"))) is not None else math.nan for r in sub], dtype=np.float64),
    }

    co_folds = build_company_split_folds(sub)
    eff_h = 1 if tier == "tier1" else max(1, int(horizon_months))
    tb_folds = build_purged_time_block_folds(sub, tier=tier, horizon_months=eff_h, n_blocks=5)

    split_out = {}
    fold_cache_by_split = {}
    for sp_name, raw_folds in (("cs", co_folds), ("tb", tb_folds)):
        if not raw_folds:
            split_out[sp_name] = {"status": "no_folds"}
            continue
        is_tb = (sp_name == "tb")
        n_cos = len(uniq_cos)
        cnt = np.zeros(n_cos, dtype=np.float64)
        acc = {
            sh: {"c_j": np.zeros(n_cos), "b_j": np.zeros(n_cos), "c_m": np.zeros(n_cos), "b_m": np.zeros(n_cos), "c_w": np.zeros(n_cos), "b_w": np.zeros(n_cos), "cf": [], "bf": [], "pm": [], "pw": [], "tw_a": [], "tw_p": []}
            for sh in ("het", "homo")
        }
        m_ae = np.zeros(n_cos); m_se = np.zeros(n_cos); w_ae = np.zeros(n_cos)
        fc_list = []
        design_dim = 0
        for f_rec in raw_folds:
            tr_i = np.flatnonzero(f_rec["train_mask"])
            te_i = np.flatnonzero(f_rec["test_mask"])
            if tr_i.size < 12 or te_i.size < 1 or int(np.sum(w_arr[tr_i] > 0.0)) < 5:
                continue
            tr_r = [sub[int(i)] for i in tr_i]
            te_r = [sub[int(i)] for i in te_i]
            S_tr, S_te = _build_scale_cov_matrices(parsed_s, tr_i, te_i, tr_r, te_r, np, sp_stats)
            if S_tr is None:
                continue
            X_tr, X_te, st_x = _build_locked_family_fold_design(
                spec, sub, tr_i, te_i, is_tb=is_tb, tier=tier, cutoff_month=cutoff_month,
                macro_series_by_eco=macro_series_by_eco, global_series=global_series, np=np, sp_stats=sp_stats,
            )
            if X_tr is None:
                continue
            design_dim = int(X_tr.shape[1])
            fc = _prepare_fold_scale_cache(S_tr, S_te, tr_i, te_i, m_arr, w_arr, scale_ridge=scale_ridge, np=np)
            fc["X_tr_obs"] = X_tr
            fc["X_te_obs"] = X_te
            fc_list.append(fc)

            # Empty baseline fit (p=0)
            b_pm_tr, b_pm_te, b_pz_tr, b_pz_te, b_pos = _fit_predict_ridge_location(
                np.zeros((tr_i.size, 0)), m_arr[tr_i], w_arr[tr_i], np.zeros((te_i.size, 0)),
                fold_df=fc["fold_df"], ridge_lambda=ridge_lambda, np=np,
            )
            b_sc = score_option2a_predictions_both_scales(
                m_arr[tr_i] - b_pm_tr, np.log(w_arr[tr_i][b_pos]) - b_pz_tr, S_tr, b_pos, w_arr[tr_i],
                b_pm_te, b_pz_te, S_te, m_arr[te_i], w_arr[te_i],
                fixed_m_df=fc["fold_df"], scale_ridge=scale_ridge, var_floor=DEFAULT_STAGE5_VAR_FLOOR, np=np, sp_stats=sp_stats,
            )

            # Candidate family fit
            c_pm_tr, c_pm_te, c_pz_tr, c_pz_te, c_pos = _fit_predict_ridge_location(
                X_tr, m_arr[tr_i], w_arr[tr_i], X_te,
                fold_df=fc["fold_df"], ridge_lambda=ridge_lambda, np=np,
            )
            c_sc = score_option2a_predictions_both_scales(
                m_arr[tr_i] - c_pm_tr, np.log(w_arr[tr_i][c_pos]) - c_pz_tr, S_tr, c_pos, w_arr[tr_i],
                c_pm_te, c_pz_te, S_te, m_arr[te_i], w_arr[te_i],
                fixed_m_df=fc["fold_df"], scale_ridge=scale_ridge, var_floor=DEFAULT_STAGE5_VAR_FLOOR, np=np, sp_stats=sp_stats,
            )

            te_co = company_idx[te_i]
            np.add.at(cnt, te_co, 1.0)
            dm = 100.0 * (m_arr[te_i] - c_pm_te)
            dw = 100.0 * np.abs(w_arr[te_i] - c_sc["pred_w_med"])
            np.add.at(m_ae, te_co, np.abs(dm))
            np.add.at(m_se, te_co, dm * dm)
            np.add.at(w_ae, te_co, dw)

            f_u_cos = np.unique(te_co)
            f_cnt_loc = np.bincount(np.searchsorted(f_u_cos, te_co), minlength=f_u_cos.size).astype(np.float64)
            f_w_loc = (1.0 / np.array([dp[uniq_cos[int(ci)]] for ci in f_u_cos]))
            f_w_loc = f_w_loc / float(np.sum(f_w_loc))
            pos_te_m = c_sc["pos_te_mask"]

            for sh in ("het", "homo"):
                a = acc[sh]
                cj, bj = c_sc[f"{sh}_joint_log10"], b_sc[f"{sh}_joint_log10"]
                np.add.at(a["c_j"], te_co, cj)
                np.add.at(a["b_j"], te_co, bj)
                np.add.at(a["c_m"], te_co, c_sc[f"{sh}_m_log10"])
                np.add.at(a["b_m"], te_co, b_sc[f"{sh}_m_log10"])
                np.add.at(a["c_w"], te_co, c_sc[f"{sh}_w_log10"])
                np.add.at(a["b_w"], te_co, b_sc[f"{sh}_w_log10"])
                a["cf"].append(float(np.sum(f_w_loc * (np.bincount(np.searchsorted(f_u_cos, te_co), weights=cj, minlength=f_u_cos.size) / f_cnt_loc))))
                a["bf"].append(float(np.sum(f_w_loc * (np.bincount(np.searchsorted(f_u_cos, te_co), weights=bj, minlength=f_u_cos.size) / f_cnt_loc))))
                a["pm"].append(c_sc[f"pit_m_{sh}"])
                a["tw_a"].append(is_tw_arr[te_i])
                if np.any(pos_te_m):
                    a["pw"].append(c_sc[f"pit_w_{sh}"])
                    a["tw_p"].append(is_tw_arr[te_i][pos_te_m])

        valid_co = cnt > 0.0
        if int(np.sum(valid_co)) < 3 or not fc_list:
            split_out[sp_name] = {"status": "insufficient_scored_folds"}
            continue
        w_eff = comp_w_norm * valid_co
        w_eff = w_eff / float(np.sum(w_eff))
        scored_cos = [uniq_cos[i] for i in np.flatnonzero(valid_co)]

        sh_res = {}
        co_maps = {}
        fold_maps = {}
        for sh in ("het", "homo"):
            a = acc[sh]
            cm_c = a["c_j"][valid_co] / cnt[valid_co]
            cm_b = a["b_j"][valid_co] / cnt[valid_co]
            c_map = {cid: float(cm_c[i]) for i, cid in enumerate(scored_cos)}
            b_map = {cid: float(cm_b[i]) for i, cid in enumerate(scored_cos)}
            co_maps[sh] = c_map
            fold_maps[sh] = a["cf"]
            c_ipw = float(np.sum(w_eff[valid_co] * cm_c))
            b_ipw = float(np.sum(w_eff[valid_co] * cm_b))
            vs_b = compute_paired_comparison_with_confidence(c_map, b_map, a["cf"], a["bf"], dp)
            tw_cat = np.concatenate(a["tw_a"])
            pw_cat = np.concatenate(a["pw"]) if a["pw"] else None
            tw_p_cat = np.concatenate(a["tw_p"]) if a["tw_p"] else None
            cal = compute_fast_pit_coverages_50_90_95(np.concatenate(a["pm"]), tw_cat, pw_cat, tw_p_cat, np)
            sh_res[sh] = {
                "cand_ipw_score": c_ipw,
                "base_ipw_score": b_ipw,
                "gain_ipw": c_ipw - b_ipw,
                "gain_m_ipw": float(np.sum(w_eff[valid_co] * ((a["c_m"][valid_co] - a["b_m"][valid_co]) / cnt[valid_co]))),
                "gain_w_ipw": float(np.sum(w_eff[valid_co] * ((a["c_w"][valid_co] - a["b_w"][valid_co]) / cnt[valid_co]))),
                "se_company_ipw": float(vs_b["se_company"]),
                "se_time_block": float(vs_b["se_time_block"]) if vs_b.get("se_time_block") is not None else None,
                "se_eff_vs_base": float(vs_b["se_eff"]),
                "z_vs_base": float(vs_b["z_stat"]),
                "p_one_sided_vs_base": float(vs_b["one_sided_conf_gt0"]),
                "calibration_pit": cal,
            }

        het_vs_homo = compute_paired_comparison_with_confidence(
            co_maps["het"], co_maps["homo"], fold_maps["het"], fold_maps["homo"], dp,
        )
        split_out[sp_name] = {
            "status": "ok",
            "n_folds": len(fc_list),
            "n_companies": int(np.sum(valid_co)),
            "design_dim": design_dim,
            "m_mae_pp": float(np.sum(w_eff[valid_co] * (m_ae[valid_co] / cnt[valid_co]))),
            "m_rmse_pp": math.sqrt(max(0.0, float(np.sum(w_eff[valid_co] * (m_se[valid_co] / cnt[valid_co]))))),
            "w_mae_pp": float(np.sum(w_eff[valid_co] * (w_ae[valid_co] / cnt[valid_co]))),
            "het": sh_res["het"],
            "homo": sh_res["homo"],
            "het_minus_homo": het_vs_homo,
        }
        fold_cache_by_split[sp_name] = fc_list

    eff_level = str(spec["level"])
    # G1-20 Option 3(a): Economy-level -> TB decides in both tiers; Company/entry -> CS in Tier 1, TB in Tier 2
    if eff_level == "economy" or tier == "tier2":
        dec_mode = "tb" if split_out.get("tb", {}).get("status") == "ok" else "cs"
    else:
        dec_mode = "cs" if split_out.get("cs", {}).get("status") == "ok" else "tb"
    if split_out.get(dec_mode, {}).get("status") != "ok":
        return {"status": "no_valid_deciding_split", "family_id": spec["family_id"], "splits": split_out}

    # Build clean full-view standardized design matrix for exact two-step placebo sweep on deciding split
    dec_fc = fold_cache_by_split[dec_mode]
    dec_info = split_out[dec_mode]
    p_dim = dec_info["design_dim"]
    if p_dim == 0:
        return {"status": "zero_design_dim", "family_id": spec["family_id"]}

    # Assemble locked-transform matrix on full `sub` rows (zero test leakage in real scores above; placebo uses exact same row/eco/stratum correlation structure)
    full_idx = np.arange(len(sub), dtype=np.int64)
    X_pl, _, st_pl = _build_locked_family_fold_design(
        spec, sub, full_idx, full_idx, is_tb=False, tier=tier, cutoff_month=cutoff_month,
        macro_series_by_eco=macro_series_by_eco, global_series=global_series, np=np, sp_stats=sp_stats,
    )
    if X_pl is None:
        return {"status": f"placebo_matrix_failed_{st_pl}", "family_id": spec["family_id"]}

    is_pure_global = all(c in GLOBAL_MACRO_COLS for c in cols)
    eco_ids = (["GLOBAL"] * len(sub)) if is_pure_global else [_row_eco_code(r) for r in sub]
    strata_ids = [r["sampling_stratum_id"] for r in sub]
    month_keys = [r[m_key] for r in sub]
    seed_int = derive_stream_seed_int(str(master_seed), f"stage5_eval|{cutoff_month}|{tier}|h{horizon_months}|{spec['family_id']}|{dec_mode}|{stream_suffix}")
    rng = np.random.default_rng(seed_int)
    ar1_params = fit_economy_ar1_params(X_pl, eco_ids, month_keys) if eff_level == "economy" else None

    # Cap chunk size strictly so 3D batch tensor + intermediates stay well under 32 MB
    chunk_cap = max(2, min(32, int(MAX_CHUNK_BYTES // max(1, len(sub) * max(1, p_dim) * 8 * 8))))

    def _run_placebo_copies(n_c):
        gh_parts = []
        go_parts = []
        done = 0
        while done < int(n_c):
            b = min(chunk_cap, int(n_c) - done)
            if eff_level == "economy":
                X_chunk, _ = generate_economy_ar1_placebo_chunk(ar1_params, eco_ids, month_keys, rng, b)
            else:
                X_chunk = generate_company_reassignment_placebo_chunk(X_pl, [r["entity_id"] for r in sub], strata_ids, month_keys, rng, b)
            gh, go = evaluate_cv_gain_batched_placebos_stage5_both_scales(
                X_chunk, m_arr, w_arr, company_idx, len(uniq_cos), comp_w_norm, dec_fc,
                dec_info["het"]["base_ipw_score"], dec_info["homo"]["base_ipw_score"],
                ridge_lambda=ridge_lambda, scale_ridge=scale_ridge, var_floor=DEFAULT_STAGE5_VAR_FLOOR,
            )
            gh_parts.append(gh)
            go_parts.append(go)
            done += b
        return np.concatenate(gh_parts), np.concatenate(go_parts)

    g1_het, g1_homo = _run_placebo_copies(int(n1_placebo))
    real_het = dec_info["het"]["gain_ipw"]
    real_homo = dec_info["homo"]["gain_ipw"]
    x1_het = int(np.sum(g1_het >= real_het))
    x1_homo = int(np.sum(g1_homo >= real_homo))
    expand = (min(x1_het, x1_homo) <= int(k_max)) and (int(n_total_placebo) > int(n1_placebo))
    if expand:
        g2_het, g2_homo = _run_placebo_copies(int(n_total_placebo) - int(n1_placebo))
        ga_het = np.concatenate([g1_het, g2_het])
        ga_homo = np.concatenate([g1_homo, g2_homo])
    else:
        ga_het, ga_homo = g1_het, g1_homo

    def _summarize_placebo(g_vec, real_g, sh_key):
        n_u = int(g_vec.size)
        b_tot = int(np.sum(g_vec >= real_g))
        p_sd = float(np.std(g_vec, ddof=1)) if n_u >= 2 else 0.0
        centre = float(np.median(g_vec))
        f95 = float(np.percentile(g_vec, 95.0))
        spreads = [p_sd, dec_info[sh_key]["se_company_ipw"]]
        if dec_info[sh_key].get("se_time_block") is not None and math.isfinite(dec_info[sh_key]["se_time_block"]):
            if eff_level == "economy":
                spreads.append(float(dec_info[sh_key]["se_time_block"]))
        se_eff = max(spreads) if spreads else 1e-6
        return {
            "n_copies_step1": int(n1_placebo),
            "exceedances_step1": int(np.sum(g_vec[:int(n1_placebo)] >= real_g)),
            "expanded_to_step2": bool(expand),
            "n_copies_used": n_u,
            "exceedances_b": b_tot,
            "exact_p_float": (b_tot + 1.0) / (n_u + 1.0),
            "placebo_centre": centre,
            "noise_floor_95": f95,
            "placebo_sd": p_sd,
            "se_effective": se_eff,
            "excess_gain": float(real_g) - centre,
        }

    n_eff_kish = float(1.0 / np.sum(comp_w_norm * comp_w_norm)) if np.sum(comp_w_norm * comp_w_norm) > 0.0 else 0.0
    return {
        "status": "ok",
        "family_id": spec["family_id"],
        "origin": spec.get("origin", "control"),
        "level": eff_level,
        "d1_partition": spec.get("d1_partition", spec.get("role", "control")),
        "columns": list(cols),
        "n_rows": len(sub),
        "n_companies": len(uniq_cos),
        "n_eff_kish": n_eff_kish,
        "covered_strata": sub_ipw["covered_strata"],
        "deciding_validation_mode": "time_block" if dec_mode == "tb" else "company_split",
        "splits": split_out,
        "placebo_het": _summarize_placebo(ga_het, real_het, "het"),
        "placebo_homo": _summarize_placebo(ga_homo, real_homo, "homo"),
    }


def _build_g1_25_scorecard(v5_doc, family_verdicts_het, family_verdicts_homo):
    """Compares student's confirmed 24-family Gate G1-25 pre-test prior (14 Yes / 10 No) honestly against realized Stage 5 verdicts. Pure function."""
    g25 = v5_doc.get("decisions", {}).get("G1-25_confirmed_pretest_prior_24_families", {})
    yes_set = set(g25.get("confirmatory_yes_8", [])) | set(g25.get("exploratory_yes_6", []))
    no_set = set(g25.get("confirmatory_no_8", [])) | set(g25.get("exploratory_no_2", []))
    rows = []
    for fid in sorted(yes_set | no_set):
        guess = "Yes" if fid in yes_set else "No"
        t1_he = family_verdicts_het.get(("tier1", fid), {})
        h1_he = family_verdicts_het.get(("h1", fid), {})
        t1_ho = family_verdicts_homo.get(("tier1", fid), {})
        h1_ho = family_verdicts_homo.get(("h1", fid), {})
        positive_tags = ("Gain shown", "Gain shown, below collection threshold", "Exploratory signal (unadjusted)")
        any_pos_het = (t1_he.get("verdict_bh") in positive_tags) or (h1_he.get("verdict_bh") in positive_tags)
        any_pos_homo = (t1_ho.get("verdict_bh") in positive_tags) or (h1_ho.get("verdict_bh") in positive_tags)
        rows.append({
            "family_id": fid,
            "student_prior_g1_25": guess,
            "partition": h1_he.get("d1_partition") or t1_he.get("d1_partition") or "",
            "tier1_verdict_het_bh": t1_he.get("verdict_bh", "not_evaluated"),
            "h1_verdict_het_bh": h1_he.get("verdict_bh", "not_evaluated"),
            "tier1_verdict_homo_bh": t1_ho.get("verdict_bh", "not_evaluated"),
            "h1_verdict_homo_bh": h1_ho.get("verdict_bh", "not_evaluated"),
            "prior_aligned_het_any_view": (guess == "Yes" and any_pos_het) or (guess == "No" and not any_pos_het),
            "prior_aligned_homo_any_view": (guess == "Yes" and any_pos_homo) or (guess == "No" and not any_pos_homo),
        })
    return {
        "total_families": len(rows),
        "student_yes_count": len(yes_set),
        "student_no_count": len(no_set),
        "aligned_count_het_any_view": sum(1 for r in rows if r["prior_aligned_het_any_view"]),
        "aligned_count_homo_any_view": sum(1 for r in rows if r["prior_aligned_homo_any_view"]),
        "transparent_audit_notes_preserved": g25.get("transparent_audit_notes_preserved", []),
        "rows": rows,
    }


def run_stage5_evaluate_value(paths, config, argv, confirm_fn=None):
    """CLI handler for Stage 5 `evaluate-value --stage stage5` using immutable `gate1_parameters_v5.json` + `d02_preregistration_v2.json`."""
    v5_path = paths["pipeline_dir"] / "gate1_parameters_v5.json"
    if not v5_path.is_file():
        print("refused\tMissing immutable gate1_parameters_v5.json required for Stage 5 evaluate-value")
        return 2
    v5_doc = json.loads(v5_path.read_text(encoding="utf-8"))
    v5_sha_ref = str(config.get("gate1_parameters_v5_sha256") or "").strip()
    if v5_sha_ref and sha256_file(v5_path) != v5_sha_ref:
        print("refused\tgate1_parameters_v5.json SHA-256 mismatch against config reference")
        return 2
    raw_cfg = dict(config)
    if config.get("_config_file") and Path(config["_config_file"]).is_file():
        raw_cfg = json.loads(Path(config["_config_file"]).read_text(encoding="utf-8"))
    try:
        eff_cfg = merge_frozen_gate1_with_addon_config(v5_doc, raw_cfg)
    except LockViolationError as exc:
        print(f"refused\t{exc}")
        return 2

    pre_reg = eff_cfg.get("d02_preregistration") or {}
    if config.get("dry_run", False):
        print("segment\tevaluate-value\tstage\tstage5\tmode\tdry-run")
        print(f"m_primary\t{pre_reg.get('m_primary')}")
        print(f"n_total_placebo_target\t{pre_reg.get('n_total_placebo_target')}")
        print("requests_sent\t0")
        return 0

    if not pre_reg.get("primary_tests"):
        print("refused\tStage 5 evaluate-value requires d02_preregistration.primary_tests")
        return 2

    cutoff_month = str(pre_reg.get("cutoff_month", "2018-12"))
    if cutoff_month != "2018-12":
        ledger_p = paths["processed_dir"] / "locks" / "opening_ledger.tsv"
        if not ledger_p.is_file() or "OPEN_2019_2022" not in ledger_p.read_text(encoding="utf-8"):
            print(f"refused\tCutoff {cutoff_month} requires OPEN_2019_2022 authorization in opening_ledger.tsv")
            return 2

    for cell in list(pre_reg.get("primary_tests", [])) + list(pre_reg.get("exploratory_tests", [])):
        t = str(cell["tier"])
        h = int(cell.get("horizon_months", 0 if t == "tier1" else 1))
        if (t == "tier1" and h != 0) or (t == "tier2" and h != 1) or t not in ("tier1", "tier2"):
            print(f"refused\tActive project-wide scope (W6 Cell 37, Entry 305) allows only tier1 h=0 and tier2 h=1; got ({t}, {h})")
            return 2

    out_dir = paths["processed_dir"] / "stage5_eval"
    report_path = out_dir / "stage5_evaluate_value_report.json"
    verdict_tsv_path = out_dir / "stage5_evaluate_value_verdicts.tsv"
    pub_summary_path = paths["pipeline_dir"] / "Replication snapshots" / "stage5_evaluate_value_summary.json"
    actions = decide_batch_overwrite_action(
        [report_path, verdict_tsv_path],
        overwrite=bool(config.get("overwrite", False)),
        overwrite_mode=str(config.get("overwrite_mode", "confirm")),
        confirm_fn=confirm_fn,
        repo_root=paths["repo_root"],
    )
    if all(actions[p] == "retain" for p in (report_path, verdict_tsv_path)):
        print(format_safe_aggregate_summary({"segment": "evaluate-value", "stage": "stage5", "status": "retained_existing", "requests_sent": 0}))
        return 0

    np, _, _, _ = _require_scientific_stack()
    locks_dir = paths["processed_dir"] / "locks"
    aligned_dir = paths["processed_dir"] / "aligned_base"
    em_rows = list(csv.DictReader(open(locks_dir / "entity_master_v1.tsv", encoding="utf-8", newline=""), delimiter="\t"))
    g_dec = eff_cfg["decisions"]
    master_seed = str(g_dec["G1-05_locked_split"]["master_seed"])
    fov = g_dec["G1-03_frame_definition"].get("s05_feasible_pool_override")
    g24 = g_dec["G1-24_thresholds_and_tolerances"]
    g23 = g_dec["G1-23_unsampled_stratum_prior"]
    fdr_bh = f"{float(g24['bh_fdr']):.2f}"
    fdr_by = f"{float(g24['by_fdr_diagnostic']):.2f}"
    d_floor = float(g24.get("delta_min_floor", 0.003))
    d_pct = float(g24.get("delta_min_pct_of_pos_control", 0.10))
    d_fb = float(g24.get("delta_min_fallback", 0.0043))
    n1 = int(pre_reg.get("n1_initial_copies", 200))
    k_max = int(pre_reg.get("k_max", 10))
    n_total = int(pre_reg.get("n_total_placebo_target", 2600))

    specs_by_id = {sp["family_id"]: sp for sp in build_canonical_24_family_specs()}
    macro_set = set(MACRO_PANEL_COLUMNS)
    all_cols_used = sorted({c for sp in specs_by_id.values() for c in sp["columns"]} | {c for sp in CONTROL_FAMILY_SPECS.values() for c in sp["columns"]})
    within_m_cols = tuple(c for c in all_cols_used if c in macro_set and c not in GLOBAL_MACRO_COLS)
    global_m_cols = tuple(c for c in all_cols_used if c in GLOBAL_MACRO_COLS)
    macro_path = aligned_dir / "macro_monthly_panel.tsv"
    macro_series = load_precutoff_macro_series_by_economy(macro_path, cutoff_month=cutoff_month, columns=within_m_cols)
    global_series = _load_global_month_series(macro_path, global_m_cols, cutoff_month=cutoff_month)

    primary_map = {(str(c["tier"]), int(c["horizon_months"])): list(c["families"]) for c in pre_reg["primary_tests"]}
    explor_map = {(str(c["tier"]), int(c["horizon_months"])): list(c["families"]) for c in pre_reg.get("exploratory_tests", [])}

    views_report = {}
    unified_exc_het, unified_n_het = {}, {}
    unified_exc_homo, unified_n_homo = {}, {}
    halted_views = []

    for tier, hm, vkey in (("tier1", 0, "tier1"), ("tier2", 1, "h1")):
        src_p = aligned_dir / ("aligned_tier1_train.tsv" if tier == "tier1" else "aligned_tier2_train.tsv")
        open_rows, load_meta = _load_open_q1_rows_from_aligned_tsv(src_p, tier=tier, cutoff_month=cutoff_month, horizon_months=max(1, hm))
        validate_open_training_request(
            open_rows, feature_columns=(), cutoff_month=cutoff_month, tier=tier,
            tier1_cutoff_policy="mask_inputs", allow_locked_test=False, allow_closed_post_cutoff=False,
        )
        b2b = count_back_to_back_periods([r["month" if tier == "tier1" else "buy_month"] for r in open_rows], 1)

        # Positive control C3 MUST pass under locked D4c het (report homo alongside!)
        c3 = _evaluate_one_stage5_family(
            CONTROL_FAMILY_SPECS["positive_control_past_range"], open_rows, em_rows,
            tier=tier, horizon_months=hm, cutoff_month=cutoff_month, macro_series_by_eco=macro_series,
            global_series=global_series, feasible_pool_overrides=fov, master_seed=master_seed,
            n1_placebo=n1, k_max=k_max, n_total_placebo=n_total, stream_suffix="pos_ctrl",
        )
        pos_ok_het = (
            c3.get("status") == "ok"
            and c3["splits"][("tb" if tier == "tier2" else "cs")]["het"]["gain_ipw"] > c3["placebo_het"]["noise_floor_95"]
            and c3["placebo_het"]["excess_gain"] > 0.0
        )
        if not pos_ok_het:
            halted_views.append(vkey)
            views_report[vkey] = {"status": "HALTED_POSITIVE_CONTROL_FAILED", "positive_control": c3, "load_meta": load_meta}
            continue

        d_min_het = max(d_floor, d_pct * c3["placebo_het"]["excess_gain"]) if c3["placebo_het"]["excess_gain"] > 0.0 else max(d_floor, d_fb)
        d_min_homo = max(d_floor, d_pct * c3["placebo_homo"]["excess_gain"]) if c3["placebo_homo"]["excess_gain"] > 0.0 else max(d_floor, d_fb)

        prim_ids = primary_map.get((tier, hm), [])
        expl_ids = explor_map.get((tier, hm), [])
        neg_ids = ("output_labour", "output_labour_us_monthly")
        tasks = (
            [("neg", nid, CONTROL_FAMILY_SPECS[nid], "neg_ctrl") for nid in neg_ids]
            + [("prim", fid, specs_by_id[fid], "primary") for fid in prim_ids]
            + [("expl", fid, specs_by_id[fid], "exploratory") for fid in expl_ids]
        )
        n_workers = max(1, min(8, int(os.environ.get("PAI_STAGE5_MAX_WORKERS", "1"))))
        raw_map = {}
        global _FORK_VIEW_CTX
        used_fork = False
        if n_workers > 1 and len(tasks) > 1:
            try:
                mp_ctx = multiprocessing.get_context("fork")
                _FORK_VIEW_CTX = {
                    "open_rows": open_rows,
                    "em_rows": em_rows,
                    "tier": tier,
                    "hm": hm,
                    "cutoff_month": cutoff_month,
                    "macro_series": macro_series,
                    "global_series": global_series,
                    "fov": fov,
                    "master_seed": master_seed,
                    "n1": n1,
                    "k_max": k_max,
                    "n_total": n_total,
                }
                with concurrent.futures.ProcessPoolExecutor(max_workers=n_workers, mp_context=mp_ctx) as pool:
                    for kind, fid, r_f in pool.map(_stage5_family_worker, tasks):
                        raw_map[(kind, fid)] = r_f
                used_fork = True
            except (OSError, ValueError, RuntimeError):
                raw_map = {}
            finally:
                _FORK_VIEW_CTX = None
        if not used_fork:
            for kind, fid, spec, suffix in tasks:
                raw_map[(kind, fid)] = _evaluate_one_stage5_family(
                    spec, open_rows, em_rows,
                    tier=tier, horizon_months=hm, cutoff_month=cutoff_month, macro_series_by_eco=macro_series,
                    global_series=global_series, feasible_pool_overrides=fov, master_seed=master_seed,
                    n1_placebo=n1, k_max=k_max, n_total_placebo=n_total, stream_suffix=suffix,
                )

        neg_res = {nid: raw_map[("neg", nid)] for nid in neg_ids}
        prim_res = {}
        expl_res = {}
        for fid in prim_ids:
            r_f = raw_map[("prim", fid)]
            prim_res[fid] = r_f
            if r_f.get("status") == "ok":
                tid = f"{vkey}|{fid}"
                unified_exc_het[tid] = r_f["placebo_het"]["exceedances_b"]
                unified_n_het[tid] = r_f["placebo_het"]["n_copies_used"]
                unified_exc_homo[tid] = r_f["placebo_homo"]["exceedances_b"]
                unified_n_homo[tid] = r_f["placebo_homo"]["n_copies_used"]
        for fid in expl_ids:
            expl_res[fid] = raw_map[("expl", fid)]

        views_report[vkey] = {
            "status": "ok",
            "tier": tier,
            "horizon_months": hm,
            "back_to_back_periods": b2b,
            "load_meta": load_meta,
            "delta_min_het": d_min_het,
            "delta_min_homo": d_min_homo,
            "positive_control_passed_het": bool(pos_ok_het),
            "positive_control": c3,
            "negative_controls": neg_res,
            "primary_families": prim_res,
            "exploratory_families": expl_res,
        }

    # Unified exact rational BH (primary) & BY (diagnostic) across m_primary = 32 for BOTH het and homo
    bh_het = evaluate_bh_fdr_exact(unified_exc_het, unified_n_het, fdr_level_text=fdr_bh, dependence_mode="bh") if unified_exc_het else None
    by_het = evaluate_bh_fdr_exact(unified_exc_het, unified_n_het, fdr_level_text=fdr_by, dependence_mode="by") if unified_exc_het else None
    bh_homo = evaluate_bh_fdr_exact(unified_exc_homo, unified_n_homo, fdr_level_text=fdr_bh, dependence_mode="bh") if unified_exc_homo else None
    by_homo = evaluate_bh_fdr_exact(unified_exc_homo, unified_n_homo, fdr_level_text=fdr_by, dependence_mode="by") if unified_exc_homo else None
    rej_bh_het = set(bh_het["rejected_test_ids"]) if bh_het else set()
    rej_by_het = set(by_het["rejected_test_ids"]) if by_het else set()
    rej_bh_homo = set(bh_homo["rejected_test_ids"]) if bh_homo else set()
    rej_by_homo = set(by_homo["rejected_test_ids"]) if by_homo else set()

    verdict_rows_tsv = []
    fv_het_map, fv_homo_map = {}, {}
    for vkey, vr in views_report.items():
        if vr.get("status") != "ok":
            continue
        verdicts_v = {}
        dm_he, dm_ho = vr["delta_min_het"], vr["delta_min_homo"]
        for part_tag, f_dict in (("primary", vr["primary_families"]), ("exploratory", vr["exploratory_families"])):
            for fid, det in f_dict.items():
                if det.get("status") != "ok":
                    continue
                tid = f"{vkey}|{fid}"
                dec_k = "tb" if det["deciding_validation_mode"] == "time_block" else "cs"
                sp_d = det["splits"][dec_k]
                p_he, p_ho = det["placebo_het"], det["placebo_homo"]
                if part_tag == "primary":
                    v_bh_he = assign_four_state_verdict(sp_d["het"]["gain_ipw"], p_he["placebo_centre"], p_he["noise_floor_95"], p_he["se_effective"], dm_he, passes_fdr=(tid in rej_bh_het))["verdict"]
                    v_by_he = assign_four_state_verdict(sp_d["het"]["gain_ipw"], p_he["placebo_centre"], p_he["noise_floor_95"], p_he["se_effective"], dm_he, passes_fdr=(tid in rej_by_het))["verdict"]
                    v_bh_ho = assign_four_state_verdict(sp_d["homo"]["gain_ipw"], p_ho["placebo_centre"], p_ho["noise_floor_95"], p_ho["se_effective"], dm_ho, passes_fdr=(tid in rej_bh_homo))["verdict"]
                    v_by_ho = assign_four_state_verdict(sp_d["homo"]["gain_ipw"], p_ho["placebo_centre"], p_ho["noise_floor_95"], p_ho["se_effective"], dm_ho, passes_fdr=(tid in rej_by_homo))["verdict"]
                else:
                    raw_he = assign_four_state_verdict(sp_d["het"]["gain_ipw"], p_he["placebo_centre"], p_he["noise_floor_95"], p_he["se_effective"], dm_he, passes_fdr=(p_he["exact_p_float"] <= 0.05))["verdict"]
                    raw_ho = assign_four_state_verdict(sp_d["homo"]["gain_ipw"], p_ho["placebo_centre"], p_ho["noise_floor_95"], p_ho["se_effective"], dm_ho, passes_fdr=(p_ho["exact_p_float"] <= 0.05))["verdict"]
                    v_bh_he = "Exploratory signal (unadjusted)" if raw_he == "Gain shown" else raw_he
                    v_by_he = v_bh_he
                    v_bh_ho = "Exploratory signal (unadjusted)" if raw_ho == "Gain shown" else raw_ho
                    v_by_ho = v_bh_ho

                fv_het_map[(vkey, fid)] = {"verdict_bh": v_bh_he, "d1_partition": det["d1_partition"]}
                fv_homo_map[(vkey, fid)] = {"verdict_bh": v_bh_ho, "d1_partition": det["d1_partition"]}
                hvh = sp_d["het_minus_homo"]
                rec_v = {
                    "view": vkey,
                    "family_id": fid,
                    "d1_partition": det["d1_partition"],
                    "level": det["level"],
                    "n_companies": det["n_companies"],
                    "n_rows": det["n_rows"],
                    "n_eff_kish": det["n_eff_kish"],
                    "deciding_validation_mode": det["deciding_validation_mode"],
                    "gain_het_ipw": sp_d["het"]["gain_ipw"],
                    "excess_het": p_he["excess_gain"],
                    "p_het": p_he["exact_p_float"],
                    "n_copies_het": p_he["n_copies_used"],
                    "verdict_het_bh": v_bh_he,
                    "verdict_het_by": v_by_he,
                    "gain_homo_ipw": sp_d["homo"]["gain_ipw"],
                    "excess_homo": p_ho["excess_gain"],
                    "p_homo": p_ho["exact_p_float"],
                    "n_copies_homo": p_ho["n_copies_used"],
                    "verdict_homo_bh": v_bh_ho,
                    "verdict_homo_by": v_by_ho,
                    "het_minus_homo_delta_ipw": hvh["delta_ipw"],
                    "het_minus_homo_se_eff": hvh["se_eff"],
                    "het_minus_homo_z": hvh["z_stat"],
                    "het_minus_homo_p_gt0": hvh["one_sided_conf_gt0"],
                    "m_mae_pp": sp_d["m_mae_pp"],
                    "w_mae_pp": sp_d["w_mae_pp"],
                    "het_m95": sp_d["het"]["calibration_pit"]["m95_all"],
                    "het_w95": sp_d["het"]["calibration_pit"]["w95_all"],
                    "homo_m95": sp_d["homo"]["calibration_pit"]["m95_all"],
                    "homo_w95": sp_d["homo"]["calibration_pit"]["w95_all"],
                }
                verdicts_v[fid] = rec_v
                verdict_rows_tsv.append(rec_v)
        vr["verdicts"] = verdicts_v

    # Optional real-SE G1-23 check across evaluated families' SE distribution (using family-level SE vector across >= 3 strata if available; compute on deciding primary families' SEs for exact transparency)
    g1_23_checks = {}
    if not halted_views and pre_reg.get("run_g1_23_real_se_check", True):
        for vkey, vr in views_report.items():
            if vr.get("status") != "ok":
                continue
            se_vec = sorted([
                float(vr["primary_families"][fid]["placebo_het"]["se_effective"])
                for fid in vr["primary_families"]
                if vr["primary_families"][fid].get("status") == "ok" and vr["primary_families"][fid]["placebo_het"]["se_effective"] > 0
            ])
            if len(se_vec) >= 3:
                g1_23_checks[vkey] = verify_g1_23_coverage_on_ses(
                    se_vec[:8], draws=int(g23.get("draws", 40_000)), bar=float(g23.get("coverage_bar", 0.88)),
                    master_seed=master_seed, stream_name=f"g1_23_stage5_real_se|{vkey}",
                )

    g1_25_scorecard = _build_g1_25_scorecard(v5_doc, fv_het_map, fv_homo_map)

    full_report = {
        "schema_version": "stage5_evaluate_value_v2",
        "segment": "evaluate-value",
        "stage": "stage5",
        "option_selected": pre_reg.get("option_selected"),
        "cutoff_month": cutoff_month,
        "master_seed": master_seed,
        "m_primary_total": len(unified_exc_het),
        "n_total_placebo_target": n_total,
        "primary_scale_head": "het_locked_d4c",
        "companion_scale_head": "homo",
        "is_tw_used_as_predictor": False,
        "locked_test_rows_read": 0,
        "post_2018_value_rows_read": 0,
        "requests_sent": 0,
        "halted_views": halted_views,
        "unified_bh_primary_het": bh_het,
        "unified_by_diagnostic_het": by_het,
        "unified_bh_primary_homo": bh_homo,
        "unified_by_diagnostic_homo": by_homo,
        "g1_23_family_se_check": g1_23_checks,
        "g1_25_pretest_prior_scorecard": g1_25_scorecard,
        "views": views_report,
    }
    assert_no_private_identifiers(full_report)
    out_dir.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(full_report, indent=2, sort_keys=True)
    if HOME_LEAK_RE.search(serialized):
        raise RuntimeError("Privacy violation: personal /home/ path detected in Stage 5 evaluate-value report")
    report_path.write_text(serialized + "\n", encoding="utf-8")

    tsv_cols = list(verdict_rows_tsv[0].keys()) if verdict_rows_tsv else ["view", "family_id"]
    with open(verdict_tsv_path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=tsv_cols, delimiter="\t", lineterminator="\n")
        w.writeheader()
        for r in verdict_rows_tsv:
            w.writerow(r)

    pub_summary = {
        "schema_version": "stage5_evaluate_value_summary_v2",
        "cutoff_month": cutoff_month,
        "option_selected": pre_reg.get("option_selected"),
        "m_primary_total": len(unified_exc_het),
        "n_total_placebo_target": n_total,
        "primary_scale_head": "het_locked_d4c",
        "companion_scale_head": "homo",
        "is_tw_used_as_predictor": False,
        "locked_test_rows_read": 0,
        "post_2018_value_rows_read": 0,
        "requests_sent": 0,
        "halted_views": halted_views,
        "unified_bh_primary_het": bh_het,
        "unified_by_diagnostic_het": by_het,
        "unified_bh_primary_homo": bh_homo,
        "unified_by_diagnostic_homo": by_homo,
        "g1_23_family_se_check": g1_23_checks,
        "g1_25_pretest_prior_scorecard": g1_25_scorecard,
        "verdict_table": verdict_rows_tsv,
        "controls_summary": {
            vkey: {
                "positive_control_passed_het": vr.get("positive_control_passed_het"),
                "delta_min_het": vr.get("delta_min_het"),
                "delta_min_homo": vr.get("delta_min_homo"),
                "c3_placebo_het": vr.get("positive_control", {}).get("placebo_het"),
                "c3_placebo_homo": vr.get("positive_control", {}).get("placebo_homo"),
                "negative_controls": {
                    nk: {"placebo_het": nv.get("placebo_het"), "placebo_homo": nv.get("placebo_homo")}
                    for nk, nv in vr.get("negative_controls", {}).items()
                },
            }
            for vkey, vr in views_report.items() if vr.get("status") == "ok"
        },
    }
    assert_no_private_identifiers(pub_summary)
    pub_txt = json.dumps(pub_summary, indent=2, sort_keys=True)
    if HOME_LEAK_RE.search(pub_txt):
        raise RuntimeError("Privacy violation: personal /home/ path detected in public summary")
    pub_summary_path.write_text(pub_txt + "\n", encoding="utf-8")

    today = datetime.datetime.now().astimezone().strftime("%Y-%m-%d")
    append_dataset_index_row(
        paths["dataset_index"],
        {
            "dataset_id": "stage5_evaluate_value_verdicts_v2",
            "stage": "stage5 (evaluate-value Option V2-A)",
            "relative_path": str(verdict_tsv_path.relative_to(paths["repo_root"])),
            "row_count": str(len(verdict_rows_tsv)),
            "sha256": sha256_file(verdict_tsv_path),
            "fetch_date": today,
            "keeping_class": "keep",
            "notes": "Stage 5 Q1_18 (tier1 h=0 + tier2 h=1, Option V2-A m_primary=32 N_total=2600) 24-family verdicts under D4c het primary + homo companion (zero Q2/Q4 or 2019-2026 reads)",
        },
    )
    summary_safe = {
        "segment": "evaluate-value",
        "stage": "stage5",
        "status": "HALTED_POSITIVE_CONTROL_FAILED" if halted_views else "ok",
        "m_primary_total": len(unified_exc_het),
        "n_total_placebo_target": n_total,
        "verdict_rows_written": len(verdict_rows_tsv),
        "halted_views_count": len(halted_views),
        "requests_sent": 0,
    }
    rec = build_run_record_dict(
        segment="evaluate-value",
        argv=argv,
        seed_text=master_seed,
        repo_root=paths["repo_root"],
        input_paths=(locks_dir / "entity_master_v1.tsv", aligned_dir / "aligned_tier1_train.tsv", aligned_dir / "aligned_tier2_train.tsv", v5_path),
        output_paths=(report_path, verdict_tsv_path, pub_summary_path),
        parameters_file=Path(config["_config_file"]) if config.get("_config_file") else v5_path,
        summary=summary_safe,
    )
    write_run_record(paths["run_records_dir"] / "stage5_evaluate-value_run_record.json", rec)
    print(format_safe_aggregate_summary(summary_safe))
    return 2 if halted_views else 0
