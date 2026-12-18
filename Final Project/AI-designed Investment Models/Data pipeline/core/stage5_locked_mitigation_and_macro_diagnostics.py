"""Reusable lock-compliant Stage 5 diagnostics on the student-locked base configuration (`D1 Option A` 16/8 split, `D2 pair1_10y_curve`, `D3-Window W5_2004_tw_us_overlap`, `H6-Split` `ecb_ciss_monthly` / `oecd_cli_index`, and `gate1_parameters_v4.json` tightened `5%` FDR + `0.003` floor).

Written on 2026-12-17 (Gemini 4 Neon in Google Antigravity). Evaluates `Suites 8A-8D` strictly on ledger-authorized open `Q1_18` (`<= 2018-12`, zero `locked_test_company` access, zero `2019-2026` values, zero `24`-family `evaluate-value` verdicts before student `G1-25` prior, zero private identifiers, zero `/home/` leaks).
"""
import argparse
import concurrent.futures
import csv
import datetime
from fractions import Fraction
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
from core.precollection_and_ablation_diagnostics import STAGE4_FEATURE_GROUP_SPECS
from core.scoring import (
    Z_50PCT_TWO_SIDED,
    compute_ipw_company_mean_score,
    compute_realized_stratum_ipw_weights,
    select_winner_cheapest_within_50pct_bound,
)
from core.stage5_cross_hazard_interaction_diagnostics import (
    PANEL_A_H1_MACRO_COLS,
    PANEL_A_H3_RATIO_COLS,
    PANEL_A_H4_YIELD_COLS_2,
    PANEL_A_HEAVY_MACRO_COLS,
    _compute_split_calibration,
    _precompute_view_cv_context,
    compute_exchange_leakage_probes,
    compute_matrix_collinearity_diagnostics,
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
from core.stage5_mitigation_selection_and_window_diagnostics import (
    H3_COST_RANK,
    _build_h2_with_extended_h3,
    _build_macro_matrix_from_window_cache,
    _evaluate_candidate_dual_cv,
    _filter_sorted_series,
    _prepare_fixed_and_causal_window_stats,
    _row_month_str,
    _run_g1_19_paired_ladder,
    _two_pass_mean_sd,
    apply_extended_hazard3_transform,
    fit_and_score_heteroscedastic_scale_diagnostic,
    select_inner_cv_ridge_lambda,
)
from stages.stage3_align import ALIGNED_TIER2_COLUMNS
from stages.stage3_evaluate import (
    CANDIDATE_FAMILY_SPECS,
    CONTROL_FAMILY_SPECS,
    LN10,
    _estimate_fold_student_t_df,
    _month_to_int,
    _student_t_log10_pdf,
    build_company_split_folds,
    build_purged_time_block_folds,
    count_back_to_back_periods,
    evaluate_cv_model_pair,
    extract_family_dataset,
    fit_hurdle_lognormal_joint,
    run_two_step_placebo_test,
    score_hurdle_lognormal_joint,
)
from stages.stage5_analyze_gaps import STAGE4_FAMILY_SCOPE_NOTES

LOCKED_WINDOW = "W5_2004_tw_us_overlap"
LOCKED_WINDOW_START_MONTH = "2004-01"
PANEL_A_MACRO_6_LOCKED = PANEL_A_H1_MACRO_COLS + PANEL_A_H4_YIELD_COLS_2

# Confirmatory (Q1_18 n >= 30) macro columns under D1 Option A + H6-Split + D2 pair1_10y_curve
CONFIRMATORY_WITHIN_ECO_MACRO_COLS = (
    ("cbpol_rate", "policy_short_rates"),
    ("imf_cpi_annual_pct", "inflation"),
    ("bis_credit_priv_gdp_adj_a", "private_household_credit"),
    ("bis_credit_gap_adj_a", "private_household_credit"),
    ("imf_gov_debt_gdp", "gov_debt_gdp"),
    ("bis_real_eer_broad", "housing_trade_money_fx"),
    ("imf_current_account_gdp", "housing_trade_money_fx"),
    ("home_credit_spread", "credit_spreads_stage4"),
    ("home_10y_yield", "home_yield_curve_stage4"),
    ("home_yield_curve", "home_yield_curve_stage4"),
    ("home_m2_12m_pct", "home_m2_stage4"),
    ("gpr_home_country_index", "uncertainty_epu_gpr_stage4"),
    ("kf_home_mkt_rf", "academic_factors_cape_stage4"),
    ("home_cb_balance_sheet_12m_pct", "cb_liquidity_fx_fiscal_stage4"),
    ("tw_fx_deposits_12m_pct", "tw_fx_deposits_stage4"),
)
CONFIRMATORY_GLOBAL_MACRO_COLS = (
    ("wg_baa_aaa_spread", "credit_spreads_stage4"),
    ("epu_global_index", "uncertainty_epu_gpr_stage4"),
    ("ecb_ciss_monthly", "ecb_ciss_stress_stage4"),
    ("shiller_cape", "academic_factors_cape_stage4"),
)
MACRO_SMOOTHER_OPTIONS = (
    "unsmoothed_w5_z",
    "robust_softsign",
    "robust_softsign_c3",
    "robust_arctan",
    "yeo_johnson_softsign",
)
SUITE8A_MACRO_POLICIES = (
    ("macro_none", 0),
    ("macro_heavy_only_softsign", 1),
    ("macro_all_softsign", 1),
    ("macro_all_c3_softsign", 1),
)
SUITE8A_RATIO_SMOOTHERS = (
    "yeo_johnson_softsign",
    "robust_softsign",
    "robust_softsign_c3",
    "robust_arctan",
)
SUITE8A_H2_METHODS = ("piecewise_centered", "symmetric_censored")

CONFIRMATORY_FAMILY_IDS_16 = frozenset({
    "policy_short_rates",
    "inflation",
    "private_household_credit",
    "gov_debt_gdp",
    "housing_trade_money_fx",
    "size_valuation",
    "shares_payouts",
    "credit_spreads_stage4",
    "home_yield_curve_stage4",
    "home_m2_stage4",
    "uncertainty_epu_gpr_stage4",
    "ecb_ciss_stress_stage4",
    "academic_factors_cape_stage4",
    "cb_liquidity_fx_fiscal_stage4",
    "tw_fx_deposits_stage4",
    "tw_us_valuation_stage4",
})


def build_canonical_24_family_specs():
    """Builds the D-02 v2 canonical 24-family registry enforcing H6-Split, D2 Option A pair1_10y_curve, and D1 Option A 16 confirmatory + 8 exploratory partitioning. Pure function."""
    tier2_set = set(ALIGNED_TIER2_COLUMNS)
    specs = []
    seen = set()

    for base_sp in CANDIDATE_FAMILY_SPECS:
        fid = str(base_sp["family_id"])
        cols = tuple(base_sp["columns"])
        missing = [c for c in cols if c not in tier2_set]
        if missing:
            raise ValueError(f"Family {fid!r} references missing column(s): {missing}")
        seen.add(fid)
        is_conf = fid in CONFIRMATORY_FAMILY_IDS_16
        specs.append({
            "family_id": fid,
            "origin": "stage3_registry",
            "level": str(base_sp["level"]),
            "columns": cols,
            "sensitivity_columns": (),
            "log_columns": tuple(base_sp.get("log_columns", ())),
            "cost_rank": int(base_sp["cost_rank"]),
            "d1_partition": "confirmatory_m_primary" if is_conf else "exploratory_n_lt_30",
            "q1_18_meets_n_min_30": is_conf,
            "scope_note": str(base_sp.get("scope_note", "")),
        })

    for s4_id, s4_cols, s4_lvl in STAGE4_FEATURE_GROUP_SPECS:
        fid = str(s4_id)
        if fid == "oecd_ecb_stress_stage4":
            for split_id, split_cols, is_conf, split_note in (
                (
                    "ecb_ciss_stress_stage4",
                    ("ecb_ciss_monthly",),
                    True,
                    "Global daily->monthly ECB CISS financial stress (H6-Split confirmatory n=168 >= 30)",
                ),
                (
                    "oecd_cli_stage4",
                    ("oecd_cli_index",),
                    False,
                    "US/CA OECD CLI (H6-Split exploratory n=28 < 30; honestly null on TW/XM/CH/IL)",
                ),
            ):
                if split_id in seen:
                    raise ValueError(f"Duplicate family_id {split_id!r}")
                if not set(split_cols).issubset(tier2_set):
                    raise ValueError(f"Family {split_id!r} references column absent from ALIGNED_TIER2_COLUMNS")
                seen.add(split_id)
                specs.append({
                    "family_id": split_id,
                    "origin": "stage4_newly_aligned_h6_split",
                    "level": "economy",
                    "columns": split_cols,
                    "sensitivity_columns": (),
                    "log_columns": (),
                    "cost_rank": 1,
                    "d1_partition": "confirmatory_m_primary" if is_conf else "exploratory_n_lt_30",
                    "q1_18_meets_n_min_30": is_conf,
                    "scope_note": split_note,
                })
            continue

        if fid == "home_yield_curve_stage4":
            cols = PANEL_A_H4_YIELD_COLS_2
            sens_cols = ("home_short_rate",)
            note = "D2 Option A pair1_10y_curve (home_10y_yield, home_yield_curve; home_short_rate retained for sensitivity only)"
        else:
            cols = tuple(s4_cols)
            sens_cols = ()
            note = STAGE4_FAMILY_SCOPE_NOTES.get(fid, "Stage 4 open-source family")

        if fid in seen:
            raise ValueError(f"Duplicate family_id {fid!r}")
        missing = [c for c in cols if c not in tier2_set]
        if missing:
            raise ValueError(f"Stage 4 family {fid!r} references missing column(s): {missing}")
        seen.add(fid)
        is_conf = fid in CONFIRMATORY_FAMILY_IDS_16
        specs.append({
            "family_id": fid,
            "origin": "stage4_newly_aligned",
            "level": str(s4_lvl),
            "columns": cols,
            "sensitivity_columns": sens_cols,
            "log_columns": ("real_2025_usd_mcap_fx",) if "real_2025_usd_mcap_fx" in cols else (),
            "cost_rank": 1 if s4_lvl == "economy" else 2,
            "d1_partition": "confirmatory_m_primary" if is_conf else "exploratory_n_lt_30",
            "q1_18_meets_n_min_30": is_conf,
            "scope_note": note,
        })

    if len(specs) != 24:
        raise RuntimeError(f"Expected 24 families after H6-Split, got {len(specs)}")
    n_conf = sum(1 for sp in specs if sp["d1_partition"] == "confirmatory_m_primary")
    n_exp = sum(1 for sp in specs if sp["d1_partition"] == "exploratory_n_lt_30")
    if n_conf != 16 or n_exp != 8:
        raise RuntimeError(f"Expected 16 confirmatory + 8 exploratory families, got {n_conf} + {n_exp}")
    return tuple(specs)


def _load_global_month_series(macro_path, cols, *, cutoff_month="2018-12"):
    """Loads global calendar-month macro series deduplicated by `month` `<= cutoff_month`. Pure given file state."""
    cm = str(cutoff_month)
    out = {c: {} for c in cols}
    with open(macro_path, encoding="utf-8", newline="") as fh:
        for idx, row in enumerate(csv.DictReader(fh, delimiter="\t"), start=1):
            if idx > 50_000:
                raise RuntimeError("macro_monthly_panel exceeded 50,000 rows")
            ym = str(row.get("month") or "").strip()
            if not ym or ym > cm:
                continue
            m_int = _month_to_int(ym)
            for c in cols:
                if m_int in out[c]:
                    continue
                v = _parse_float_opt(row.get(c))
                if v is not None:
                    out[c][m_int] = float(v)
    return {c: sorted(m_map.items(), key=lambda p: p[0]) for c, m_map in out.items()}


def _compute_global_w5_z_pair(pairs, tr_vals, te_vals, *, cutoff_int, exclude_min_int=None, exclude_max_int=None, exclude_set=None, np):
    """Standardizes global macro values by `2004-01..cutoff` mean/SD excluding purged TB months. Pure function."""
    s_pairs = _filter_sorted_series(
        pairs,
        cutoff_int=cutoff_int,
        exclude_min_int=exclude_min_int,
        exclude_max_int=exclude_max_int,
        exclude_set=exclude_set,
    )
    w5_lo = _month_to_int(LOCKED_WINDOW_START_MONTH)
    vals_w5 = [v for m_i, v in s_pairs if m_i >= w5_lo]
    st = _two_pass_mean_sd(vals_w5)
    if st is None:
        return None, None
    mu, sd = st
    tr_z = (np.asarray(tr_vals, dtype=np.float64) - mu) / sd
    te_z = (np.asarray(te_vals, dtype=np.float64) - mu) / sd
    return tr_z, te_z


def _build_scale_cov_matrices(parsed, tr_idxs, te_idxs, tr_rows, te_rows, np, sp_stats):
    """Builds strictly zero-`is_TW` continuous Hazard #5 scale covariates `[softsign(lag1_w_gap), miss_lw, log10(mcap), miss_mc]`. Pure function."""
    lw_tr_a = parsed["lag1_w_gap"][tr_idxs]
    lw_te_a = parsed["lag1_w_gap"][te_idxs]
    lw_ftr = np.isfinite(lw_tr_a)
    lw_fte = np.isfinite(lw_te_a)
    mc_tr_a = parsed["real_2025_usd_mcap_fx"][tr_idxs]
    mc_te_a = parsed["real_2025_usd_mcap_fx"][te_idxs]
    mc_ftr = np.isfinite(mc_tr_a) & (mc_tr_a > 0.0)
    mc_fte = np.isfinite(mc_te_a) & (mc_te_a > 0.0)
    if int(np.sum(lw_ftr)) < 10 or int(np.sum(mc_ftr)) < 10:
        return None, None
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
    if lw_res.get("status") != "ok":
        return None, None
    s_lw_tr = np.zeros(len(tr_idxs), dtype=np.float64)
    s_lw_te = np.zeros(len(te_idxs), dtype=np.float64)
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
    return S_tr, S_te


def _apply_macro_policy_matrix(X_w5_tr, X_w5_te, cols, macro_policy, tr_rows, te_rows, np, sp_stats):
    """Applies one macro-smoothing policy strictly to already `W5_2004`-standardized macro matrices. Pure function."""
    if macro_policy == "macro_none":
        return X_w5_tr.copy(), X_w5_te.copy()
    if macro_policy == "macro_heavy_only_softsign":
        target_set = set(PANEL_A_HEAVY_MACRO_COLS)
        t_name = "robust_softsign"
    elif macro_policy == "macro_all_softsign":
        target_set = set(cols)
        t_name = "robust_softsign"
    elif macro_policy == "macro_all_c3_softsign":
        target_set = set(cols)
        t_name = "robust_softsign_c3"
    else:
        raise ValueError(f"Unknown macro_policy: {macro_policy!r}")

    M_tr = X_w5_tr.copy()
    M_te = X_w5_te.copy()
    for j, col in enumerate(cols):
        if col not in target_set:
            continue
        tr_res = apply_extended_hazard3_transform(t_name, M_tr[:, j], M_te[:, j], tr_rows, te_rows, np, sp_stats)
        if tr_res.get("status") != "ok":
            return None, None
        M_tr[:, j] = tr_res["X_tr"][:, 0]
        M_te[:, j] = tr_res["X_te"][:, 0]
    return M_tr, M_te


def _evaluate_suite8a_single_macro_worker(task):
    """Evaluates Suite 8A-1 across all 19 confirmatory macro columns for `(tier1, h1, h12)`. Pure given payload."""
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

    cols_out = {}
    all_specs = tuple((c, fam, "within_economy") for c, fam in CONFIRMATORY_WITHIN_ECO_MACRO_COLS) + tuple(
        (c, fam, "global") for c, fam in CONFIRMATORY_GLOBAL_MACRO_COLS
    )
    for col, fam_id, z_scope in all_specs:
        c_rows = [r for r in rows_view if _parse_float_opt(r.get(col)) is not None]
        ctx = _precompute_view_cv_context(
            c_rows, em, fov, {}, tier=tier, horizon_months=horizon_months, macro_cols=(), raw_cols=(col,), np=np,
        )
        if ctx["status"] != "ok":
            cols_out[col] = {"status": ctx["status"], "family": fam_id, "z_scope": z_scope, "n_rows": len(c_rows)}
            continue

        rows = ctx["rows"]
        parsed_v = ctx["parsed_cols"][col]
        base_mats = {}
        for sp_name in ("cs", "tb"):
            sp_prep = ctx["splits"][sp_name]
            if sp_prep["status"] != "ok":
                continue
            f_m = []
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

                if z_scope == "within_economy":
                    wp = _prepare_fixed_and_causal_window_stats(
                        ms_eco, (col,), cutoff_month=cut_m, exclude_min_int=ex_min, exclude_max_int=ex_max,
                    ) if ex_set is None else _prepare_fixed_and_causal_window_stats(
                        ms_eco, (col,), cutoff_month=cut_m, exclude_month_ints=ex_set,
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

        transforms_doc = {}
        recs = {"cs": [], "tb": []}
        for t_name in MACRO_SMOOTHER_OPTIONS:
            mats_t = {}
            max_z_te = 0.0
            max_lev_te = 0.0
            for sp_name, fm in base_mats.items():
                sp_prep = ctx["splits"][sp_name]
                t_fm = []
                ok_t = True
                for f_idx, (z_tr, z_te) in enumerate(fm):
                    f_prep = sp_prep["folds"][f_idx]
                    tr_rows = [rows[int(i)] for i in f_prep["tr_idxs"]]
                    te_rows = [rows[int(i)] for i in f_prep["te_idxs"]]
                    if t_name == "unsmoothed_w5_z":
                        X_tr = z_tr.reshape(-1, 1)
                        X_te = z_te.reshape(-1, 1)
                        max_z_te = max(max_z_te, float(np.max(np.abs(z_te))))
                        ss = float(np.sum(z_te * z_te))
                        if ss > 1e-12:
                            max_lev_te = max(max_lev_te, float(np.max(z_te * z_te) / ss))
                    else:
                        tres = apply_extended_hazard3_transform(t_name, z_tr, z_te, tr_rows, te_rows, np, sp_stats)
                        if tres.get("status") != "ok":
                            ok_t = False
                            break
                        X_tr = tres["X_tr"]
                        X_te = tres["X_te"]
                        max_z_te = max(max_z_te, float(np.max(np.abs(X_te))))
                        max_lev_te = max(max_lev_te, float(tres.get("max_leverage_share_te") or 0.0))
                    t_fm.append((X_tr, X_te))
                if ok_t:
                    mats_t[sp_name] = t_fm

            ev, p_in = _evaluate_candidate_dual_cv(
                ctx, mats_t, horizon_months=horizon_months, use_inner_cv_ridge=False,
                fixed_ridge_lambda=1e-4, compute_calibration=False, compute_probes=True, np=np, sp_stats=sp_stats,
            )
            cost_v = 1 if t_name == "unsmoothed_w5_z" else (H3_COST_RANK[t_name] + 1)
            if ev.get("status") == "ok":
                transforms_doc[t_name] = {
                    **ev,
                    "cost_rank": cost_v,
                    "max_abs_x_te": max_z_te,
                    "max_leverage_share": max_lev_te,
                }
                for sp_n in ("cs", "tb"):
                    if sp_n in p_in:
                        recs[sp_n].append({
                            "model_id": t_name,
                            "cost_rank": cost_v,
                            "n_families": 1,
                            "company_means": p_in[sp_n]["company_means"],
                            "fold_ipw_scores": p_in[sp_n]["fold_ipw_scores"],
                        })
            else:
                transforms_doc[t_name] = {"status": ev.get("status", "failed")}

        cols_out[col] = {
            "status": "ok",
            "family": fam_id,
            "z_scope": z_scope,
            "n_rows": ctx["n_rows"],
            "n_companies": ctx["n_companies"],
            "transforms": transforms_doc,
            "g1_19_paired_ladder": _run_g1_19_paired_ladder(recs, ctx["dp"]),
        }
    return vkey, cols_out, float(time.perf_counter() - t0)


def _evaluate_suite8a_panel_a_worker(task):
    """Evaluates Suite 8A-2 (32 macro-policy x ratio-smoother x H2 combos across homo & het under W5_2004 + pair1_10y_curve) on one view. Pure given payload."""
    np, sp_stats, _, _ = _require_scientific_stack()
    t0 = time.perf_counter()
    vkey = task["vkey"]
    tier = "tier1" if vkey == "tier1" else "tier2"
    horizon_months = 0 if vkey == "tier1" else int(vkey[1:])
    rows_view = task["vrows"]
    em = task["entity_master_rows"]
    fov = task["feasible_pool_overrides"]
    ms_eco = task["macro_series"]
    cut_m = task["cutoff_month"]

    req_all = tuple(dict.fromkeys(PANEL_A_MACRO_6_LOCKED + PANEL_A_H3_RATIO_COLS))
    pa_rows = [
        r for r in rows_view
        if all(_parse_float_opt(r.get(c)) is not None for c in req_all)
        and (_parse_float_opt(r.get("earnings_yield")) is not None or r.get("jurisdiction_exchange") == "TW")
    ]
    ctx = _precompute_view_cv_context(
        pa_rows, em, fov, {}, tier=tier, horizon_months=horizon_months, macro_cols=(), raw_cols=req_all, np=np,
    )
    if ctx["status"] != "ok":
        return vkey, {"status": ctx["status"]}, {}, float(time.perf_counter() - t0)

    rows = ctx["rows"]
    parsed = ctx["parsed_cols"]
    is_tw_arr = ctx["is_tw_arr"]
    ey_all = parsed["earnings_yield"]

    macro_cache = {}
    ratio_cache = {}
    h2_cache = {}
    scale_cov_cache = []
    for sp_name in ("cs", "tb"):
        sp_prep = ctx["splits"][sp_name]
        if sp_prep["status"] != "ok":
            continue
        for mp_id, _ in SUITE8A_MACRO_POLICIES:
            macro_cache[(mp_id, sp_name)] = []
        for h3 in SUITE8A_RATIO_SMOOTHERS:
            ratio_cache[(h3, sp_name)] = []
            for h2 in SUITE8A_H2_METHODS:
                h2_cache[(h2, h3, sp_name)] = []

        for f_prep in sp_prep["folds"]:
            tr_i, te_i = f_prep["tr_idxs"], f_prep["te_idxs"]
            tr_rows = [rows[int(i)] for i in tr_i]
            te_rows = [rows[int(i)] for i in te_i]
            if sp_name == "cs":
                wp = _prepare_fixed_and_causal_window_stats(ms_eco, PANEL_A_MACRO_6_LOCKED, cutoff_month=cut_m)
            elif tier == "tier1":
                ex_m = {int(_month_to_int(_row_month_str(rows[int(i)]))) for i in te_i}
                wp = _prepare_fixed_and_causal_window_stats(ms_eco, PANEL_A_MACRO_6_LOCKED, cutoff_month=cut_m, exclude_month_ints=ex_m)
            else:
                b_lo = int(np.min([_month_to_int(_row_month_str(rows[int(i)])) for i in te_i]))
                s_hi = int(np.max([_month_to_int(str(rows[int(i)].get("sell_month") or "")) for i in te_i]))
                wp = _prepare_fixed_and_causal_window_stats(ms_eco, PANEL_A_MACRO_6_LOCKED, cutoff_month=cut_m, exclude_min_int=b_lo, exclude_max_int=s_hi)

            x_w5_tr, x_w5_te = _build_macro_matrix_from_window_cache(ctx, PANEL_A_MACRO_6_LOCKED, wp, LOCKED_WINDOW, tr_i, te_i, np, sp_stats)
            for mp_id, _ in SUITE8A_MACRO_POLICIES:
                if x_w5_tr is None:
                    macro_cache[(mp_id, sp_name)].append((None, None))
                else:
                    macro_cache[(mp_id, sp_name)].append(
                        _apply_macro_policy_matrix(x_w5_tr, x_w5_te, PANEL_A_MACRO_6_LOCKED, mp_id, tr_rows, te_rows, np, sp_stats)
                    )

            for h3 in SUITE8A_RATIO_SMOOTHERS:
                r_tr_cols, r_te_cols = [], []
                ok_r = True
                max_lev_r = 0.0
                for rc in PANEL_A_H3_RATIO_COLS:
                    tr_res = apply_extended_hazard3_transform(h3, parsed[rc][tr_i], parsed[rc][te_i], tr_rows, te_rows, np, sp_stats)
                    if tr_res.get("status") != "ok":
                        ok_r = False
                        break
                    r_tr_cols.append(tr_res["X_tr"][:, 0])
                    r_te_cols.append(tr_res["X_te"][:, 0])
                    max_lev_r = max(max_lev_r, float(tr_res.get("max_leverage_share_te") or 0.0))
                ratio_cache[(h3, sp_name)].append((np.column_stack(r_tr_cols), np.column_stack(r_te_cols), max_lev_r) if ok_r else (None, None, None))
                for h2 in SUITE8A_H2_METHODS:
                    h2_cache[(h2, h3, sp_name)].append(_build_h2_with_extended_h3(h2, h3, tr_i, te_i, ey_all, is_tw_arr, rows, np, sp_stats))

            if tier == "tier2" and int(horizon_months) in (1, 12) and sp_name == "tb":
                scale_cov_cache.append(_build_scale_cov_matrices(parsed, tr_i, te_i, tr_rows, te_rows, np, sp_stats))

    combos = {}
    recs_homo = {"cs": [], "tb": []}
    recs_het_tb = []
    m_arr, w_arr = ctx["m_arr"], ctx["w_arr"]

    for mp_id, mp_cost in SUITE8A_MACRO_POLICIES:
        for h2 in SUITE8A_H2_METHODS:
            h2_cost = 1 if h2 == "symmetric_censored" else 2
            for h3 in SUITE8A_RATIO_SMOOTHERS:
                cid = f"{mp_id}__{h2}__{h3}"
                cost_v = 1 + mp_cost + h2_cost + H3_COST_RANK[h3]
                mats_sp = {}
                max_lev = 0.0
                for sp_name in ("cs", "tb"):
                    if ctx["splits"][sp_name]["status"] != "ok":
                        continue
                    f_mats = []
                    ok_sp = True
                    m_list = macro_cache[(mp_id, sp_name)]
                    r_list = ratio_cache[(h3, sp_name)]
                    h2_list = h2_cache[(h2, h3, sp_name)]
                    for f_i in range(len(m_list)):
                        xm_tr, xm_te = m_list[f_i]
                        xr_tr, xr_te, lv_r = r_list[f_i]
                        h2_r = h2_list[f_i]
                        if xm_tr is None or xr_tr is None or h2_r.get("status") != "ok":
                            ok_sp = False
                            break
                        max_lev = max(max_lev, float(lv_r or 0.0))
                        f_mats.append((np.column_stack([xm_tr, xr_tr, h2_r["X_tr"]]), np.column_stack([xm_te, xr_te, h2_r["X_te"]])))
                    if ok_sp:
                        mats_sp[sp_name] = f_mats

                ev, p_in = _evaluate_candidate_dual_cv(
                    ctx, mats_sp, horizon_months=horizon_months, use_inner_cv_ridge=True,
                    compute_calibration=True, compute_probes=True, np=np, sp_stats=sp_stats,
                )
                if ev.get("status") != "ok":
                    combos[cid] = {"status": ev.get("status", "failed"), "macro_policy": mp_id, "h2_method": h2, "h3_transform": h3}
                    continue

                row_doc = {
                    **ev,
                    "macro_policy": mp_id,
                    "h2_method": h2,
                    "h3_transform": h3,
                    "cost_rank": cost_v,
                    "max_ratio_leverage_share": max_lev,
                }
                for sp_n in ("cs", "tb"):
                    if sp_n in p_in:
                        recs_homo[sp_n].append({
                            "model_id": cid, "cost_rank": cost_v, "n_families": 9,
                            "company_means": p_in[sp_n]["company_means"], "fold_ipw_scores": p_in[sp_n]["fold_ipw_scores"],
                            "macro_policy": mp_id, "h2_method": h2, "h3_transform": h3,
                        })

                if tier == "tier2" and int(horizon_months) in (1, 12) and "tb" in mats_sp and len(scale_cov_cache) == len(mats_sp["tb"]):
                    sp_tb = ctx["splits"]["tb"]
                    n_cos = sp_tb["n_companies"]
                    cos_sorted = sorted(sp_tb["base_company_means"])
                    sums_het = np.zeros(n_cos, dtype=np.float64)
                    f_het = []
                    pm_he, pw_he, tm_all, tw_pos = [], [], [], []
                    ok_het = True
                    for f_i, f_prep in enumerate(sp_tb["folds"]):
                        S_tr, S_te = scale_cov_cache[f_i]
                        if S_tr is None:
                            ok_het = False
                            break
                        X_tr, X_te = mats_sp["tb"][f_i]
                        tr_i, te_i = f_prep["tr_idxs"], f_prep["te_idxs"]
                        lam_use = ev["tb_fold_lambdas"][f_i] if f_i < len(ev.get("tb_fold_lambdas", ())) else (ev.get("tb_median_lambda") or 10.0)
                        hs = fit_and_score_heteroscedastic_scale_diagnostic(
                            X_tr, S_tr, m_arr[tr_i], w_arr[tr_i],
                            X_te, S_te, m_arr[te_i], w_arr[te_i],
                            ridge_lambda=float(lam_use), fixed_m_df=f_prep["fold_df"], np=np, sp_stats=sp_stats,
                        )
                        sums_het += np.bincount(f_prep["sp_te_co_idx"], weights=hs["het_joint_log10"], minlength=n_cos)
                        fc = f_prep["f_co_counts"]
                        fw = f_prep["f_w_norm"]
                        f_het.append(float(np.sum(fw * (np.bincount(f_prep["f_te_co_idx"], weights=hs["het_joint_log10"], minlength=len(fc)) / fc))))
                        pm_he.append(hs["pit_m_het"])
                        tm_all.append(is_tw_arr[te_i])
                        if np.any(hs["pos_te_mask"]):
                            pw_he.append(hs["pit_w_het"])
                            tw_pos.append(is_tw_arr[te_i][hs["pos_te_mask"]])
                    if ok_het:
                        co_he = sums_het / sp_tb["sp_co_counts"]
                        g_he = float(np.sum(sp_tb["sp_w_norm"] * co_he)) - sp_tb["base_ipw_score"]
                        cal_he = _compute_split_calibration(pm_he, pw_he, tm_all, tw_pos, np)
                        row_doc["het_tb_gain"] = g_he
                        row_doc["het_minus_homo_tb_delta"] = g_he - float(ev["tb_gain_ipw"])
                        row_doc["het_m95_tw"] = cal_he["m_tw"]["coverages"]["95pct"]["empirical"] if cal_he and cal_he.get("m_tw") else None
                        row_doc["het_m95_us"] = cal_he["m_us"]["coverages"]["95pct"]["empirical"] if cal_he and cal_he.get("m_us") else None
                        row_doc["het_w95_tw"] = cal_he["w_pos_tw"]["coverages"]["95pct"]["empirical"] if cal_he and cal_he.get("w_pos_tw") else None
                        row_doc["het_w95_us"] = cal_he["w_pos_us"]["coverages"]["95pct"]["empirical"] if cal_he and cal_he.get("w_pos_us") else None
                        recs_het_tb.append({
                            "model_id": cid, "cost_rank": cost_v + 1, "n_families": 9,
                            "company_means": {c: float(co_he[k]) for k, c in enumerate(cos_sorted)},
                            "fold_ipw_scores": f_het,
                            "macro_policy": mp_id, "h2_method": h2, "h3_transform": h3,
                        })
                combos[cid] = row_doc

    # Slice ladders by macro_policy & H2 method to test winner invariance cleanly
    sub_ladders = {"overall_homo": _run_g1_19_paired_ladder(recs_homo, ctx["dp"])}
    if len(recs_het_tb) >= 2:
        sub_ladders["overall_het_tb"] = select_winner_cheapest_within_50pct_bound(recs_het_tb, ctx["dp"], use_time_block_se_floor=True)
    for mp_id, _ in SUITE8A_MACRO_POLICIES:
        for h2 in SUITE8A_H2_METHODS:
            sub_tb = [r for r in recs_homo["tb"] if r["macro_policy"] == mp_id and r["h2_method"] == h2]
            if len(sub_tb) >= 2:
                sub_ladders[f"tb_homo__{mp_id}__{h2}"] = select_winner_cheapest_within_50pct_bound(sub_tb, ctx["dp"], use_time_block_se_floor=True)
            sub_het = [r for r in recs_het_tb if r["macro_policy"] == mp_id and r["h2_method"] == h2]
            if len(sub_het) >= 2:
                sub_ladders[f"tb_het__{mp_id}__{h2}"] = select_winner_cheapest_within_50pct_bound(sub_het, ctx["dp"], use_time_block_se_floor=True)
    for h2 in SUITE8A_H2_METHODS:
        sub_h2_ho = [r for r in recs_homo["tb"] if r["h2_method"] == h2]
        if len(sub_h2_ho) >= 2:
            sub_ladders[f"tb_homo__{h2}__all_macro_policies"] = select_winner_cheapest_within_50pct_bound(sub_h2_ho, ctx["dp"], use_time_block_se_floor=True)
        sub_h2_he = [r for r in recs_het_tb if r["h2_method"] == h2]
        if len(sub_h2_he) >= 2:
            sub_ladders[f"tb_het__{h2}__all_macro_policies"] = select_winner_cheapest_within_50pct_bound(sub_h2_he, ctx["dp"], use_time_block_se_floor=True)

    return vkey, {"status": "ok", "n_rows": ctx["n_rows"], "n_companies": ctx["n_companies"], "combinations": combos}, sub_ladders, float(time.perf_counter() - t0)


def _run_suite8a_regime_extrapolation(h1_rows, h12_rows, em, fov, macro_series, np, sp_stats):
    """Suite 8A-3: Evaluates causal rate/shock regime-extrapolation with `macro_none` vs macro smoothing on `h1` & `h12`. Pure function."""
    req_all = tuple(dict.fromkeys(PANEL_A_MACRO_6_LOCKED + PANEL_A_H3_RATIO_COLS))
    out = {}
    transfers = (
        ("tr_2004_2007_to_te_2010_2018", "2004-01", "2007-12", "2010-01", "2018-12", "all"),
        ("tr_2010_2018_to_te_2004_2007", "2010-01", "2018-12", "2004-01", "2007-12", "all"),
        ("tr_2004_2018_us_to_te_1999_2003_us", "2004-01", "2018-12", "1999-01", "2003-12", "US"),
    )
    for vk, rows_v, h_i in (("h1", h1_rows, 1), ("h12", h12_rows, 12)):
        v_res = {}
        for t_id, tr_s, tr_e, te_s, te_e, market_scope in transfers:
            # Purged disjoint date separation across buy_month and sell_month (zero overlap!)
            tr_sub = [
                r for r in rows_v
                if tr_s <= str(r.get("buy_month") or "") <= tr_e
                and tr_s <= str(r.get("sell_month") or "") <= tr_e
                and (market_scope == "all" or r.get("jurisdiction_exchange") == market_scope)
                and all(_parse_float_opt(r.get(c)) is not None for c in PANEL_A_MACRO_6_LOCKED)
            ]
            te_sub = [
                r for r in rows_v
                if te_s <= str(r.get("buy_month") or "") <= te_e
                and te_s <= str(r.get("sell_month") or "") <= te_e
                and (market_scope == "all" or r.get("jurisdiction_exchange") == market_scope)
                and all(_parse_float_opt(r.get(c)) is not None for c in PANEL_A_MACRO_6_LOCKED)
            ]
            if len(tr_sub) < 20 or len(te_sub) < 20:
                v_res[t_id] = {"status": "insufficient_rows", "n_tr": len(tr_sub), "n_te": len(te_sub)}
                continue
            te_cos = sorted({r["entity_id"] for r in te_sub})
            dp_te = compute_realized_stratum_ipw_weights(te_cos, em, side="train_company", feasible_pool_overrides=fov)["draw_prob_by_company"]
            m_tr = np.array([float(r["m_direction"]) for r in tr_sub], dtype=np.float64)
            w_tr = np.array([float(r["w_gap"]) for r in tr_sub], dtype=np.float64)
            m_te = np.array([float(r["m_direction"]) for r in te_sub], dtype=np.float64)
            w_te = np.array([float(r["w_gap"]) for r in te_sub], dtype=np.float64)
            df_tr = float(_estimate_fold_student_t_df(m_tr))
            mod_b = fit_hurdle_lognormal_joint(np.zeros((len(tr_sub), 0)), m_tr, w_tr, m_distribution="student_t", fixed_m_df=df_tr)
            sc_b = score_hurdle_lognormal_joint(mod_b, np.zeros((len(te_sub), 0)), m_te, w_te)
            base_j_co = {}
            base_m_co = {}
            base_w_co = {}
            for idx_r, r in enumerate(te_sub):
                eid = r["entity_id"]
                base_j_co.setdefault(eid, []).append(float(sc_b["joint_log10"][idx_r]))
                base_m_co.setdefault(eid, []).append(float(sc_b["m_log10"][idx_r]))
                base_w_co.setdefault(eid, []).append(float(sc_b["w_log10"][idx_r]))
            base_ipw = compute_ipw_company_mean_score(base_j_co, dp_te)["ipw_company_mean_score"]
            base_m_ipw = compute_ipw_company_mean_score(base_m_co, dp_te)["ipw_company_mean_score"]
            base_w_ipw = compute_ipw_company_mean_score(base_w_co, dp_te)["ipw_company_mean_score"]

            # Compute macro stats strictly from [tr_s, tr_e] per economy (zero test-era leakage!)
            tr_lo_i, tr_hi_i = _month_to_int(tr_s), _month_to_int(tr_e)
            stats_tr = {}
            for eco, cols_map in macro_series.items():
                stats_tr[eco] = {}
                for col in PANEL_A_MACRO_6_LOCKED:
                    vals = [v for m_i, v in cols_map.get(col, ()) if tr_lo_i <= m_i <= tr_hi_i and math.isfinite(v)]
                    st = _two_pass_mean_sd(vals)
                    if st is not None:
                        stats_tr[eco][col] = st

            def _fill_tr_te(sub_rows):
                X = np.empty((len(sub_rows), len(PANEL_A_MACRO_6_LOCKED)), dtype=np.float64)
                for j, col in enumerate(PANEL_A_MACRO_6_LOCKED):
                    for i, rr in enumerate(sub_rows):
                        eco = str(rr.get("home_economy_iso2") or rr.get("jurisdiction_exchange") or "")
                        st = stats_tr.get(eco, {}).get(col)
                        v = _parse_float_opt(rr.get(col))
                        if st is None or v is None:
                            return None
                        X[i, j] = (v - st[0]) / st[1]
                return X

            X_w5_tr = _fill_tr_te(tr_sub)
            X_w5_te = _fill_tr_te(te_sub)
            if X_w5_tr is None or X_w5_te is None:
                v_res[t_id] = {"status": "missing_train_macro_stats", "n_tr": len(tr_sub), "n_te": len(te_sub)}
                continue

            # Also check if Panel A ratios exist cleanly for full-bundle comparison vs macro-only
            pa_tr_ok = all(_parse_float_opt(r.get(c)) is not None for r in tr_sub for c in PANEL_A_H3_RATIO_COLS)
            pa_te_ok = all(_parse_float_opt(r.get(c)) is not None for r in te_sub for c in PANEL_A_H3_RATIO_COLS)
            policies_doc = {}
            for mp_id, _ in SUITE8A_MACRO_POLICIES:
                xm_tr, xm_te = _apply_macro_policy_matrix(X_w5_tr, X_w5_te, PANEL_A_MACRO_6_LOCKED, mp_id, tr_sub, te_sub, np, sp_stats)
                if xm_tr is None:
                    policies_doc[mp_id] = {"status": "failed"}
                    continue
                lam, _ = select_inner_cv_ridge_lambda(xm_tr, m_tr, w_tr, tr_sub, "tb", h_i, np=np)
                mod = fit_hurdle_lognormal_joint(xm_tr, m_tr, w_tr, ridge_lambda=float(lam), m_distribution="student_t", fixed_m_df=df_tr)
                sc = score_hurdle_lognormal_joint(mod, xm_te, m_te, w_te)
                j_co, m_co, w_co = {}, {}, {}
                for idx_r, r in enumerate(te_sub):
                    eid = r["entity_id"]
                    j_co.setdefault(eid, []).append(float(sc["joint_log10"][idx_r]))
                    m_co.setdefault(eid, []).append(float(sc["m_log10"][idx_r]))
                    w_co.setdefault(eid, []).append(float(sc["w_log10"][idx_r]))
                j_g = compute_ipw_company_mean_score(j_co, dp_te)["ipw_company_mean_score"] - base_ipw
                m_g = compute_ipw_company_mean_score(m_co, dp_te)["ipw_company_mean_score"] - base_m_ipw
                w_g = compute_ipw_company_mean_score(w_co, dp_te)["ipw_company_mean_score"] - base_w_ipw
                policies_doc[mp_id] = {
                    "status": "ok",
                    "max_abs_x_te": float(np.max(np.abs(xm_te))),
                    "ridge_lambda": float(lam),
                    "joint_gain_ipw": float(j_g),
                    "m_gain_ipw": float(m_g),
                    "w_gain_ipw": float(w_g),
                }
            v_res[t_id] = {
                "status": "ok",
                "train_range": f"{tr_s}..{tr_e}",
                "test_range": f"{te_s}..{te_e}",
                "n_tr": len(tr_sub),
                "n_te": len(te_sub),
                "n_te_companies": len(te_cos),
                "panel_a_ratios_complete_flag": bool(pa_tr_ok and pa_te_ok),
                "policies_6macro_ridge": policies_doc,
            }
        out[vk] = v_res
    return out


def _ipw_subgroup_gains(score_arr, base_arr, cos_arr, is_tw_arr, dp, np):
    """Computes IPW mean score difference overall and separately on TW and US companies. Pure function."""
    all_c, tw_c, us_c = {}, {}, {}
    for idx_r, eid in enumerate(cos_arr):
        dv = float(score_arr[idx_r] - base_arr[idx_r])
        all_c.setdefault(eid, []).append(dv)
        if is_tw_arr[idx_r] > 0.5:
            tw_c.setdefault(eid, []).append(dv)
        else:
            us_c.setdefault(eid, []).append(dv)
    return {
        "all_ipw": compute_ipw_company_mean_score(all_c, dp)["ipw_company_mean_score"] if all_c else None,
        "tw_ipw": compute_ipw_company_mean_score(tw_c, dp)["ipw_company_mean_score"] if tw_c else None,
        "us_ipw": compute_ipw_company_mean_score(us_c, dp)["ipw_company_mean_score"] if us_c else None,
    }


def _evaluate_suite8b_worker(task):
    """Suite 8B: Evaluates `is_TW` incentive under `het` scale plus TW/US decomposition and linear-branch isolation on Hazard #2 (`h1` & `h12` TB). Pure given payload."""
    np, sp_stats, _, _ = _require_scientific_stack()
    t0 = time.perf_counter()
    vkey = task["vkey"]
    horizon_months = int(vkey[1:])
    rows_view = task["vrows"]
    em = task["entity_master_rows"]
    fov = task["feasible_pool_overrides"]
    ms_eco = task["macro_series"]
    cut_m = task["cutoff_month"]

    req_all = tuple(dict.fromkeys(PANEL_A_MACRO_6_LOCKED + PANEL_A_H3_RATIO_COLS))
    pa_rows = [
        r for r in rows_view
        if all(_parse_float_opt(r.get(c)) is not None for c in req_all)
        and (_parse_float_opt(r.get("earnings_yield")) is not None or r.get("jurisdiction_exchange") == "TW")
    ]
    ctx = _precompute_view_cv_context(
        pa_rows, em, fov, {}, tier="tier2", horizon_months=horizon_months, macro_cols=(), raw_cols=req_all, np=np,
    )
    if ctx["status"] != "ok" or ctx["splits"]["tb"]["status"] != "ok":
        return vkey, {"status": "insufficient_tb_folds"}, float(time.perf_counter() - t0)

    rows = ctx["rows"]
    parsed = ctx["parsed_cols"]
    is_tw_arr = ctx["is_tw_arr"]
    ey_all = parsed["earnings_yield"]
    m_arr, w_arr = ctx["m_arr"], ctx["w_arr"]
    eids = ctx["eids"]
    dp = ctx["dp"]
    sp_tb = ctx["splits"]["tb"]
    folds = sp_tb["folds"]
    n_cos = sp_tb["n_companies"]
    cos_sorted = sorted(sp_tb["base_company_means"])

    # Precompute W5_2004 macro, scale covariates, and ratios per TB fold
    fold_cache = []
    for f_prep in folds:
        tr_i, te_i = f_prep["tr_idxs"], f_prep["te_idxs"]
        tr_rows = [rows[int(i)] for i in tr_i]
        te_rows = [rows[int(i)] for i in te_i]
        b_lo = int(np.min([_month_to_int(_row_month_str(rows[int(i)])) for i in te_i]))
        s_hi = int(np.max([_month_to_int(str(rows[int(i)].get("sell_month") or "")) for i in te_i]))
        wp = _prepare_fixed_and_causal_window_stats(ms_eco, PANEL_A_MACRO_6_LOCKED, cutoff_month=cut_m, exclude_min_int=b_lo, exclude_max_int=s_hi)
        xm_tr, xm_te = _build_macro_matrix_from_window_cache(ctx, PANEL_A_MACRO_6_LOCKED, wp, LOCKED_WINDOW, tr_i, te_i, np, sp_stats)
        S_tr, S_te = _build_scale_cov_matrices(parsed, tr_i, te_i, tr_rows, te_rows, np, sp_stats)
        fold_cache.append((f_prep, xm_tr, xm_te, S_tr, S_te, tr_rows, te_rows))

    # 8B-1: Pure is_TW incentive check under homo vs het continuous scale
    def _eval_fold_mats_pair(mats_tr_te, label_cost):
        j_ho, j_he, b_ho, b_he = [], [], [], []
        m_ho, m_he, bm_ho, bm_he = [], [], [], []
        w_ho, w_he, bw_ho, bw_he = [], [], [], []
        e_all, tw_all = [], []
        f_co_means_ho = np.zeros(n_cos, dtype=np.float64)
        f_co_means_he = np.zeros(n_cos, dtype=np.float64)
        f_scores_ho, f_scores_he = [], []
        pm_ho, pm_he, pw_ho, pw_he, tm_all, tw_pos = [], [], [], [], [], []
        col_list, leak_list = [], []

        for f_idx, (X_tr, X_te) in enumerate(mats_tr_te):
            f_prep, _xm1, _xm2, S_tr, S_te, tr_rows, _te_rows = fold_cache[f_idx]
            tr_i, te_i = f_prep["tr_idxs"], f_prep["te_idxs"]
            lam = 10.0
            if X_tr.shape[1] >= 3:
                lam, _ = select_inner_cv_ridge_lambda(X_tr, m_arr[tr_i], w_arr[tr_i], tr_rows, "tb", horizon_months, np=np)
            elif X_tr.shape[1] >= 1:
                lam = 1e-4

            hs = fit_and_score_heteroscedastic_scale_diagnostic(
                X_tr, S_tr, m_arr[tr_i], w_arr[tr_i], X_te, S_te, m_arr[te_i], w_arr[te_i],
                ridge_lambda=float(lam), fixed_m_df=f_prep["fold_df"], np=np, sp_stats=sp_stats,
            )
            hs_empty = fit_and_score_heteroscedastic_scale_diagnostic(
                np.zeros((len(tr_i), 0), dtype=np.float64), S_tr, m_arr[tr_i], w_arr[tr_i],
                np.zeros((len(te_i), 0), dtype=np.float64), S_te, m_arr[te_i], w_arr[te_i],
                ridge_lambda=1e-4, fixed_m_df=f_prep["fold_df"], np=np, sp_stats=sp_stats,
            )
            j_ho.append(hs["homo_joint_log10"])
            j_he.append(hs["het_joint_log10"])
            b_ho.append(f_prep["sb_joint"])
            b_he.append(hs_empty["het_joint_log10"])
            m_ho.append(hs["homo_m_log10"])
            m_he.append(hs["het_m_log10"])
            bm_ho.append(f_prep["sb_m"])
            bm_he.append(hs_empty["het_m_log10"])
            w_ho.append(hs["homo_w_log10"])
            w_he.append(hs["het_w_log10"])
            bw_ho.append(f_prep["sb_w"])
            bw_he.append(hs_empty["het_w_log10"])
            e_all.extend(eids[int(g)] for g in te_i)
            tw_all.append(is_tw_arr[te_i])

            s_idx = f_prep["sp_te_co_idx"]
            f_co_means_ho += np.bincount(s_idx, weights=hs["homo_joint_log10"], minlength=n_cos)
            f_co_means_he += np.bincount(s_idx, weights=hs["het_joint_log10"], minlength=n_cos)
            fc = f_prep["f_co_counts"]
            fw = f_prep["f_w_norm"]
            f_scores_ho.append(float(np.sum(fw * (np.bincount(f_prep["f_te_co_idx"], weights=hs["homo_joint_log10"], minlength=len(fc)) / fc))))
            f_scores_he.append(float(np.sum(fw * (np.bincount(f_prep["f_te_co_idx"], weights=hs["het_joint_log10"], minlength=len(fc)) / fc))))

            pm_ho.append(hs["pit_m_homo"])
            pm_he.append(hs["pit_m_het"])
            tm_all.append(is_tw_arr[te_i])
            if np.any(hs["pos_te_mask"]):
                pw_ho.append(hs["pit_w_homo"])
                pw_he.append(hs["pit_w_het"])
                tw_pos.append(is_tw_arr[te_i][hs["pos_te_mask"]])
            if X_tr.shape[1] >= 1:
                col_list.append(compute_matrix_collinearity_diagnostics(X_tr, is_tw_arr[tr_i], np))
                leak_list.append(compute_exchange_leakage_probes(X_tr, is_tw_arr[tr_i], X_te, is_tw_arr[te_i], np))

        co_ho = f_co_means_ho / sp_tb["sp_co_counts"]
        co_he = f_co_means_he / sp_tb["sp_co_counts"]
        tw_concat = np.concatenate(tw_all)
        j_sub_ho = _ipw_subgroup_gains(np.concatenate(j_ho), np.concatenate(b_ho), e_all, tw_concat, dp, np)
        m_sub_ho = _ipw_subgroup_gains(np.concatenate(m_ho), np.concatenate(bm_ho), e_all, tw_concat, dp, np)
        w_sub_ho = _ipw_subgroup_gains(np.concatenate(w_ho), np.concatenate(bw_ho), e_all, tw_concat, dp, np)
        # Compute het gains both vs empty_homo_base (total joint+scale gain) AND vs empty_het_base (pure feature gain atop het scale)
        j_sub_he_vs_ho = _ipw_subgroup_gains(np.concatenate(j_he), np.concatenate(b_ho), e_all, tw_concat, dp, np)
        j_sub_he_vs_he = _ipw_subgroup_gains(np.concatenate(j_he), np.concatenate(b_he), e_all, tw_concat, dp, np)
        m_sub_he_vs_he = _ipw_subgroup_gains(np.concatenate(m_he), np.concatenate(bm_he), e_all, tw_concat, dp, np)
        w_sub_he_vs_he = _ipw_subgroup_gains(np.concatenate(w_he), np.concatenate(bw_he), e_all, tw_concat, dp, np)

        c_ho = _compute_split_calibration(pm_ho, pw_ho, tm_all, tw_pos, np)
        c_he = _compute_split_calibration(pm_he, pw_he, tm_all, tw_pos, np)

        def _cal95(cdoc, key):
            return cdoc[key]["coverages"]["95pct"]["empirical"] if cdoc and cdoc.get(key) else None

        mean_r2l = (math.fsum(d["r2_is_tw_linear"] for d in leak_list if d.get("r2_is_tw_linear") is not None) / len(leak_list)) if leak_list else 0.0
        mean_r2q = (math.fsum(d["r2_is_tw_quadratic"] for d in leak_list if d.get("r2_is_tw_quadratic") is not None) / len(leak_list)) if leak_list else 0.0
        return {
            "summary": {
                "homo_gain_vs_empty_homo": j_sub_ho,
                "homo_m_gain": m_sub_ho,
                "homo_w_gain": w_sub_ho,
                "het_gain_vs_empty_homo": j_sub_he_vs_ho,
                "het_feature_gain_vs_empty_het": j_sub_he_vs_he,
                "het_feature_m_gain_vs_empty_het": m_sub_he_vs_he,
                "het_feature_w_gain_vs_empty_het": w_sub_he_vs_he,
                "max_cond_within_tw": max((d["cond_within_tw"] for d in col_list if d.get("cond_within_tw") is not None), default=None),
                "max_cond_within_us": max((d["cond_within_us"] for d in col_list if d.get("cond_within_us") is not None), default=None),
                "tb_fold_r2_is_tw_linear": mean_r2l,
                "tb_fold_r2_is_tw_quadratic": mean_r2q,
                "homo_m95_tw": _cal95(c_ho, "m_tw"),
                "homo_m95_us": _cal95(c_ho, "m_us"),
                "het_m95_tw": _cal95(c_he, "m_tw"),
                "het_m95_us": _cal95(c_he, "m_us"),
                "homo_w95_tw": _cal95(c_ho, "w_pos_tw"),
                "homo_w95_us": _cal95(c_ho, "w_pos_us"),
                "het_w95_tw": _cal95(c_he, "w_pos_tw"),
                "het_w95_us": _cal95(c_he, "w_pos_us"),
            },
            "rec_ho": {"cost_rank": label_cost, "n_families": 9, "company_means": {c: float(co_ho[k]) for k, c in enumerate(cos_sorted)}, "fold_ipw_scores": f_scores_ho},
            "rec_he": {"cost_rank": label_cost + 1, "n_families": 9, "company_means": {c: float(co_he[k]) for k, c in enumerate(cos_sorted)}, "fold_ipw_scores": f_scores_he},
        }

    # Build pure is_TW fold matrices + empty fold matrices
    is_tw_only_mats = [(is_tw_arr[f[0]["tr_idxs"]].reshape(-1, 1), is_tw_arr[f[0]["te_idxs"]].reshape(-1, 1)) for f in fold_cache]
    res_is_tw = _eval_fold_mats_pair(is_tw_only_mats, 1)["summary"]

    # Build 5 H2 designs under locked W5_2004 + pair1_10y_curve with both yeo_johnson_softsign and robust_softsign
    h2_designs = (
        ("symmetric_censored", 2),
        ("piecewise_centered", 3),
        ("piecewise_centered_orthogonal_resid", 4),
        ("linear_isolated_neg_ey_branch", 4),
        ("unconstrained_quad_on_h2", 5),
    )
    by_h3 = {}
    for h3 in ("yeo_johnson_softsign", "robust_softsign"):
        spec_out = {}
        recs_ho, recs_he = [], []
        for design_id, d_cost in h2_designs:
            design_mats = []
            r_neg_list = []
            ok_d = True
            for f_prep, xm_tr, xm_te, _s1, _s2, tr_rows, te_rows in fold_cache:
                tr_i, te_i = f_prep["tr_idxs"], f_prep["te_idxs"]
                r_tr_cols, r_te_cols = [], []
                for rc in PANEL_A_H3_RATIO_COLS:
                    tres = apply_extended_hazard3_transform(h3, parsed[rc][tr_i], parsed[rc][te_i], tr_rows, te_rows, np, sp_stats)
                    if tres.get("status") != "ok":
                        ok_d = False
                        break
                    r_tr_cols.append(tres["X_tr"][:, 0])
                    r_te_cols.append(tres["X_te"][:, 0])
                if not ok_d:
                    break
                R_tr, R_te = np.column_stack(r_tr_cols), np.column_stack(r_te_cols)
                base_h2 = "symmetric_censored" if design_id == "symmetric_censored" else "piecewise_centered"
                h2_r = _build_h2_with_extended_h3(base_h2, h3, tr_i, te_i, ey_all, is_tw_arr, rows, np, sp_stats)
                if h2_r.get("status") != "ok":
                    ok_d = False
                    break
                H2_tr, H2_te = h2_r["X_tr"], h2_r["X_te"]

                if design_id == "symmetric_censored":
                    X_tr_f = np.column_stack([xm_tr, R_tr, H2_tr])
                    X_te_f = np.column_stack([xm_te, R_te, H2_te])
                elif design_id == "piecewise_centered":
                    X_tr_f = np.column_stack([xm_tr, R_tr, H2_tr])
                    X_te_f = np.column_stack([xm_te, R_te, H2_te])
                    tw_tr_v = is_tw_arr[tr_i]
                    if float(np.std(H2_tr[:, 2])) > 1e-12:
                        r_neg_list.append(float(np.corrcoef(H2_tr[:, 2], tw_tr_v)[0, 1]))
                elif design_id == "piecewise_centered_orthogonal_resid":
                    Other_tr = np.column_stack([xm_tr, R_tr, H2_tr[:, :2]])
                    Other_te = np.column_stack([xm_te, R_te, H2_te[:, :2]])
                    A_o_tr = np.column_stack([np.ones(len(tr_i), dtype=np.float64), Other_tr])
                    A_o_te = np.column_stack([np.ones(len(te_i), dtype=np.float64), Other_te])
                    reg_o = np.eye(A_o_tr.shape[1], dtype=np.float64) * 1.0
                    reg_o[0, 0] = 0.0
                    gam = np.linalg.solve((A_o_tr.T @ A_o_tr) + reg_o, A_o_tr.T @ H2_tr[:, 2])
                    neg_orth_tr = H2_tr[:, 2] - (A_o_tr @ gam)
                    neg_orth_te = H2_te[:, 2] - (A_o_te @ gam)
                    if float(np.std(neg_orth_tr)) > 1e-12:
                        r_neg_list.append(float(np.corrcoef(neg_orth_tr, is_tw_arr[tr_i])[0, 1]))
                    X_tr_f = np.column_stack([Other_tr, neg_orth_tr])
                    X_te_f = np.column_stack([Other_te, neg_orth_te])
                else:
                    # Compare unconstrained quadratic (includes neg_ey_excess^2!) vs linear-isolated neg_ey branch
                    mu_ep = float(np.mean(H2_tr[:, 0]))
                    sd_ep = max(1e-12, float(np.std(H2_tr[:, 0])))
                    zep_tr = (H2_tr[:, 0] - mu_ep) / sd_ep
                    zep_te = (H2_te[:, 0] - mu_ep) / sd_ep
                    ep_sq_tr = zep_tr * zep_tr
                    ep_sq_te = zep_te * zep_te
                    ep_bm_tr = zep_tr * R_tr[:, 0]
                    ep_bm_te = zep_te * R_te[:, 0]
                    extra_tr = [ep_sq_tr, ep_bm_tr]
                    extra_te = [ep_sq_te, ep_bm_te]
                    if design_id == "unconstrained_quad_on_h2":
                        mu_ne = float(np.mean(H2_tr[:, 2]))
                        sd_ne = max(1e-12, float(np.std(H2_tr[:, 2])))
                        zne_tr = (H2_tr[:, 2] - mu_ne) / sd_ne
                        zne_te = (H2_te[:, 2] - mu_ne) / sd_ne
                        extra_tr.append(zne_tr * zne_tr)
                        extra_te.append(zne_te * zne_te)
                    X_tr_f = np.column_stack([xm_tr, R_tr, H2_tr] + extra_tr)
                    X_te_f = np.column_stack([xm_te, R_te, H2_te] + extra_te)
                design_mats.append((X_tr_f, X_te_f))

            if not ok_d:
                spec_out[design_id] = {"status": "failed"}
                continue
            ev_d = _eval_fold_mats_pair(design_mats, d_cost)
            ev_d["summary"]["mean_abs_r_neg_ey_is_tw_tr"] = (math.fsum(abs(x) for x in r_neg_list) / len(r_neg_list)) if r_neg_list else None
            spec_out[design_id] = ev_d["summary"]
            recs_ho.append({"model_id": design_id, **ev_d["rec_ho"]})
            recs_he.append({"model_id": design_id, **ev_d["rec_he"]})

        # Also check raw_is_TW + Panel A symmetric_censored (explicit comparison of leak incentive atop symmetric_censored)
        is_tw_plus_sc_mats = []
        for f_i, (f_prep, xm_tr, xm_te, _s1, _s2, tr_rows, te_rows) in enumerate(fold_cache):
            tr_i, te_i = f_prep["tr_idxs"], f_prep["te_idxs"]
            r_tr_cols, r_te_cols = [], []
            for rc in PANEL_A_H3_RATIO_COLS:
                tres = apply_extended_hazard3_transform(h3, parsed[rc][tr_i], parsed[rc][te_i], tr_rows, te_rows, np, sp_stats)
                r_tr_cols.append(tres["X_tr"][:, 0])
                r_te_cols.append(tres["X_te"][:, 0])
            h2_r = _build_h2_with_extended_h3("symmetric_censored", h3, tr_i, te_i, ey_all, is_tw_arr, rows, np, sp_stats)
            X_tr_f = np.column_stack([xm_tr, np.column_stack(r_tr_cols), h2_r["X_tr"], is_tw_arr[tr_i]])
            X_te_f = np.column_stack([xm_te, np.column_stack(r_te_cols), h2_r["X_te"], is_tw_arr[te_i]])
            is_tw_plus_sc_mats.append((X_tr_f, X_te_f))
        spec_out["panel_a_sc_plus_explicit_is_TW"] = _eval_fold_mats_pair(is_tw_plus_sc_mats, 9)["summary"]

        ladders = {}
        if len(recs_ho) >= 2:
            ladders["homo_ladder"] = select_winner_cheapest_within_50pct_bound(recs_ho, dp, use_time_block_se_floor=True)
        if len(recs_he) >= 2:
            ladders["het_ladder"] = select_winner_cheapest_within_50pct_bound(recs_he, dp, use_time_block_se_floor=True)
        by_h3[h3] = {"designs": spec_out, "g1_19_ladders": ladders}

    return vkey, {"status": "ok", "n_rows": ctx["n_rows"], "n_companies": ctx["n_companies"], "is_tw_only_incentive": res_is_tw, "by_h3": by_h3}, float(time.perf_counter() - t0)


def _evaluate_suite8c_orthogonal_h36_plus(h36_rows, h60_rows, em, fov, macro_series, np, sp_stats):
    """Suite 8C: Proves mathematically and structurally why `h >= 36` macro screening must run orthogonally (1-family-at-a-time or PCA-2) without producing `24`-family Stage 5 verdicts before G1-25. Pure function."""
    cut_m = "2018-12"
    req_all = tuple(dict.fromkeys(PANEL_A_MACRO_6_LOCKED + PANEL_A_H3_RATIO_COLS))
    canonical_24 = build_canonical_24_family_specs()
    conf_macro_specs = [sp for sp in canonical_24 if sp["d1_partition"] == "confirmatory_m_primary" and sp["level"] == "economy"]

    out = {}
    for vk, rows_v, h_i in (("h36", h36_rows, 36), ("h60", h60_rows, 60)):
        # 1. Structural purged-TB fold anatomy on full Q1_18 view
        tb_all = build_purged_time_block_folds(rows_v, tier="tier2", horizon_months=h_i, n_blocks=5)
        b2b_full = count_back_to_back_periods([r["buy_month"] for r in rows_v], h_i)
        fold_anatomy = []
        for fld in tb_all:
            tr_i = np.flatnonzero(fld["train_mask"])
            te_i = np.flatnonzero(fld["test_mask"])
            tr_us = len({rows_v[int(i)]["entity_id"] for i in tr_i if rows_v[int(i)].get("jurisdiction_exchange") == "US"})
            te_us = len({rows_v[int(i)]["entity_id"] for i in te_i if rows_v[int(i)].get("jurisdiction_exchange") == "US"})
            tr_mos = sorted({rows_v[int(i)]["buy_month"] for i in tr_i})
            te_mos = sorted({rows_v[int(i)]["buy_month"] for i in te_i})
            fold_anatomy.append({
                "fold_id": fld["fold_id"],
                "n_tr_rows": int(tr_i.size),
                "n_te_rows": int(te_i.size),
                "n_tr_us_companies": tr_us,
                "n_te_us_companies": te_us,
                "n_tr_distinct_months": len(tr_mos),
                "n_te_distinct_months": len(te_mos),
                "te_span": f"{te_mos[0]}..{te_mos[-1]}" if te_mos else "",
            })

        # 2. Panel A comparison: stacked_6macro vs PCA-2 orthogonal macro (both with symmetric_censored + yj_softsign + inner-CV ridge)
        pa_rows = [
            r for r in rows_v
            if all(_parse_float_opt(r.get(c)) is not None for c in req_all)
            and (_parse_float_opt(r.get("earnings_yield")) is not None or r.get("jurisdiction_exchange") == "TW")
        ]
        ctx = _precompute_view_cv_context(pa_rows, em, fov, {}, tier="tier2", horizon_months=h_i, macro_cols=(), raw_cols=req_all, np=np)
        pa_cmp = {"status": ctx["status"]}
        if ctx["status"] == "ok" and ctx["splits"]["tb"]["status"] == "ok":
            rows = ctx["rows"]
            parsed = ctx["parsed_cols"]
            is_tw_arr = ctx["is_tw_arr"]
            ey_all = parsed["earnings_yield"]
            tb_folds = ctx["splits"]["tb"]["folds"]
            stacked_mats = []
            pca2_mats = []
            ok_pa = True
            for f_prep in tb_folds:
                tr_i, te_i = f_prep["tr_idxs"], f_prep["te_idxs"]
                tr_rows, te_rows = [rows[int(i)] for i in tr_i], [rows[int(i)] for i in te_i]
                b_lo = int(np.min([_month_to_int(_row_month_str(rows[int(i)])) for i in te_i]))
                s_hi = int(np.max([_month_to_int(str(rows[int(i)].get("sell_month") or "")) for i in te_i]))
                wp = _prepare_fixed_and_causal_window_stats(macro_series, PANEL_A_MACRO_6_LOCKED, cutoff_month=cut_m, exclude_min_int=b_lo, exclude_max_int=s_hi)
                xm_tr, xm_te = _build_macro_matrix_from_window_cache(ctx, PANEL_A_MACRO_6_LOCKED, wp, LOCKED_WINDOW, tr_i, te_i, np, sp_stats)
                if xm_tr is None:
                    ok_pa = False
                    break
                r_tr_cols, r_te_cols = [], []
                for rc in PANEL_A_H3_RATIO_COLS:
                    tres = apply_extended_hazard3_transform("yeo_johnson_softsign", parsed[rc][tr_i], parsed[rc][te_i], tr_rows, te_rows, np, sp_stats)
                    if tres.get("status") != "ok":
                        ok_pa = False
                        break
                    r_tr_cols.append(tres["X_tr"][:, 0])
                    r_te_cols.append(tres["X_te"][:, 0])
                h2_r = _build_h2_with_extended_h3("symmetric_censored", "yeo_johnson_softsign", tr_i, te_i, ey_all, is_tw_arr, rows, np, sp_stats)
                if not ok_pa or h2_r.get("status") != "ok":
                    ok_pa = False
                    break
                R_tr, R_te = np.column_stack(r_tr_cols), np.column_stack(r_te_cols)
                H2_tr, H2_te = h2_r["X_tr"], h2_r["X_te"]
                stacked_mats.append((np.column_stack([xm_tr, R_tr, H2_tr]), np.column_stack([xm_te, R_te, H2_te])))
                # Orthogonal PCA-2 fitted strictly on purged training fold macro matrix (zero test leakage!)
                mu_m = np.mean(xm_tr, axis=0)
                sd_m = np.where(np.std(xm_tr, axis=0) > 1e-12, np.std(xm_tr, axis=0), 1.0)
                Zm_tr = (xm_tr - mu_m) / sd_m
                Zm_te = (xm_te - mu_m) / sd_m
                _, _, vt = np.linalg.svd(Zm_tr, full_matrices=False)
                P_tr = Zm_tr @ vt[:2].T
                P_te = Zm_te @ vt[:2].T
                pca2_mats.append((np.column_stack([P_tr, R_tr, H2_tr]), np.column_stack([P_te, R_te, H2_te])))
            if ok_pa:
                # Keep CS/TB metrics cleanly on TB splits only where cs != tb
                def _tb_only_diag(mats_l):
                    n_c = ctx["splits"]["tb"]["n_companies"]
                    sums = np.zeros(n_c, dtype=np.float64)
                    cols_d, leaks_d, lams = [], [], []
                    for f_i, f_p in enumerate(tb_folds):
                        X_tr, X_te = mats_l[f_i]
                        tr_i, te_i = f_p["tr_idxs"], f_p["te_idxs"]
                        tr_r = [rows[int(k)] for k in tr_i]
                        lam, _ = select_inner_cv_ridge_lambda(X_tr, ctx["m_arr"][tr_i], ctx["w_arr"][tr_i], tr_r, "tb", h_i, np=np)
                        lams.append(lam)
                        mod = fit_hurdle_lognormal_joint(X_tr, ctx["m_arr"][tr_i], ctx["w_arr"][tr_i], ridge_lambda=float(lam), m_distribution="student_t", fixed_m_df=f_p["fold_df"])
                        sc = score_hurdle_lognormal_joint(mod, X_te, ctx["m_arr"][te_i], ctx["w_arr"][te_i])
                        sums += np.bincount(f_p["sp_te_co_idx"], weights=sc["joint_log10"], minlength=n_c)
                        cols_d.append(compute_matrix_collinearity_diagnostics(X_tr, is_tw_arr[tr_i], np))
                        leaks_d.append(compute_exchange_leakage_probes(X_tr, is_tw_arr[tr_i], X_te, is_tw_arr[te_i], np))
                    co_s = sums / ctx["splits"]["tb"]["sp_co_counts"]
                    tb_g = float(np.sum(ctx["splits"]["tb"]["sp_w_norm"] * co_s)) - ctx["splits"]["tb"]["base_ipw_score"]
                    return {
                        "tb_gain_ipw": tb_g,
                        "median_lambda": float(np.median(np.array(lams, dtype=np.float64))),
                        "max_cond_pooled": max((d["cond_pooled"] for d in cols_d if d.get("cond_pooled") is not None), default=None),
                        "max_cond_within_tw": max((d["cond_within_tw"] for d in cols_d if d.get("cond_within_tw") is not None), default=None),
                        "max_cond_within_us": max((d["cond_within_us"] for d in cols_d if d.get("cond_within_us") is not None), default=None),
                        "max_vif_pooled": max((d["max_vif_pooled"] for d in cols_d if d.get("max_vif_pooled") is not None), default=None),
                        "n_rank_deficient_us_folds": sum(1 for d in cols_d if (d.get("cond_within_us") or 0.0) >= 1e9),
                        "mean_r2_is_tw_linear": math.fsum(d["r2_is_tw_linear"] for d in leaks_d if d.get("r2_is_tw_linear") is not None) / max(1, len(leaks_d)),
                        "mean_r2_is_tw_quadratic": math.fsum(d["r2_is_tw_quadratic"] for d in leaks_d if d.get("r2_is_tw_quadratic") is not None) / max(1, len(leaks_d)),
                    }
                pa_cmp = {
                    "status": "ok",
                    "n_rows": ctx["n_rows"],
                    "n_companies": ctx["n_companies"],
                    "stacked_6macro_panel_a": _tb_only_diag(stacked_mats),
                    "panel_a_pca2_orthogonal_macro": _tb_only_diag(pca2_mats),
                }

        # 3. Structural design-matrix conditioning ONLY across each of the 13 confirmatory macro families one at a time (NO target fitting / NO screening verdicts!)
        single_fam_cond = {}
        for fsp in conf_macro_specs:
            fid = fsp["family_id"]
            fcols = fsp["columns"]
            f_rows = [r for r in rows_v if all(_parse_float_opt(r.get(c)) is not None for c in fcols)]
            if len(f_rows) < 20 or len({r["entity_id"] for r in f_rows}) < 5:
                single_fam_cond[fid] = {"status": "insufficient_rows", "n_rows": len(f_rows)}
                continue
            tb_f = build_purged_time_block_folds(f_rows, tier="tier2", horizon_months=h_i, n_blocks=5)
            tw_f = np.array([1.0 if r.get("jurisdiction_exchange") == "TW" else 0.0 for r in f_rows], dtype=np.float64)
            col_arr = np.array([[float(r[c]) for c in fcols] for r in f_rows], dtype=np.float64)
            c_diags = []
            for fld in tb_f:
                tr_i = np.flatnonzero(fld["train_mask"])
                if tr_i.size >= 10:
                    c_diags.append(compute_matrix_collinearity_diagnostics(col_arr[tr_i], tw_f[tr_i], np))
            single_fam_cond[fid] = {
                "status": "ok",
                "n_cols": len(fcols),
                "n_rows": len(f_rows),
                "n_companies": len({r["entity_id"] for r in f_rows}),
                "n_tb_folds": len(tb_f),
                "max_cond_pooled": max((d["cond_pooled"] for d in c_diags if d.get("cond_pooled") is not None), default=None),
                "max_cond_within_tw": max((d["cond_within_tw"] for d in c_diags if d.get("cond_within_tw") is not None), default=None),
                "max_cond_within_us": max((d["cond_within_us"] for d in c_diags if d.get("cond_within_us") is not None), default=None),
                "max_vif_pooled": max((d["max_vif_pooled"] for d in c_diags if d.get("max_vif_pooled") is not None), default=None),
                "n_rank_deficient_us_folds": sum(1 for d in c_diags if (d.get("cond_within_us") or 0.0) >= 1e9),
            }

        out[vk] = {
            "back_to_back_periods_full_q1": b2b_full,
            "purged_tb_fold_anatomy": fold_anatomy,
            "panel_a_stacked_vs_pca2": pa_cmp,
            "orthogonal_1family_structural_conditioning": single_fam_cond,
        }

    # 4. Explicit "SIMULATED" h=36 orthogonal screening verification (1 planted-signal macro + 5 collinear noise macros)
    rng = np.random.default_rng(20261217)
    n_tw_s, n_us_s = 10, 10
    sim_months = [f"{yr}-{mo:02d}" for yr in range(2004, 2019) for mo in range(1, 13)]
    T_s = len(sim_months)
    # Generate 6 correlated AR(1) standardized macro processes per economy
    sim_rows = []
    macro_lat = {}
    for eco in ("TW", "US"):
        Z_m = np.zeros((T_s, 6), dtype=np.float64)
        base_f = np.zeros(T_s, dtype=np.float64)
        for t in range(1, T_s):
            base_f[t] = 0.90 * base_f[t - 1] + rng.normal(0.0, 0.44)
        Z_m[:, 0] = base_f + rng.normal(0.0, 0.25, T_s)
        for j in range(1, 6):
            Z_m[:, j] = 0.985 * base_f + rng.normal(0.0, 0.17, T_s)
        macro_lat[eco] = Z_m
    sim_em = []
    for c_idx in range(n_tw_s + n_us_s):
        eco = "TW" if c_idx < n_tw_s else "US"
        eid = f"SIM_{eco}_{c_idx:02d}"
        sid = "S02_sim|TW" if eco == "TW" else "S00_sim|US"
        sim_em.append({"entity_id": eid, "sampling_stratum_id": sid, "side": "train_company"})
        for t_i in range(0, T_s - 36):
            bm = sim_months[t_i]
            sm = sim_months[t_i + 36]
            sig_m = float(macro_lat[eco][t_i, 0])
            m_val = 0.08 + 0.07 * sig_m + float(rng.standard_t(5.0) * 0.10)
            w_val = max(0.05, float(math.exp(-1.2 + float(rng.normal(0.0, 0.25)))))
            row_s = {
                "entity_id": eid, "home_economy_iso2": eco, "jurisdiction_exchange": eco, "sampling_stratum_id": sid,
                "side": "train_company", "train_cv_fold": str((c_idx % 5) + 1),
                "buy_month": bm, "sell_month": sm, "month": bm, "horizon_months": "36",
                "m_direction": m_val, "w_gap": w_val,
            }
            for j in range(6):
                row_s[f"sim_m{j}"] = float(macro_lat[eco][t_i, j])
            sim_rows.append(row_s)

    sim_dp = compute_realized_stratum_ipw_weights([r["entity_id"] for r in sim_em], sim_em, side="train_company")["draw_prob_by_company"]
    sim_folds = build_purged_time_block_folds(sim_rows, tier="tier2", horizon_months=36, n_blocks=5)
    sim_m = np.array([float(r["m_direction"]) for r in sim_rows], dtype=np.float64)
    sim_w = np.array([float(r["w_gap"]) for r in sim_rows], dtype=np.float64)
    sim_eids = [r["entity_id"] for r in sim_rows]
    sim_sids = [r["sampling_stratum_id"] for r in sim_rows]
    sim_ecos = [r["home_economy_iso2"] for r in sim_rows]
    sim_bms = [r["buy_month"] for r in sim_rows]
    sim_tw = np.array([1.0 if r["home_economy_iso2"] == "TW" else 0.0 for r in sim_rows], dtype=np.float64)

    X_stack_sim = np.array([[r[f"sim_m{j}"] for j in range(6)] for r in sim_rows], dtype=np.float64)
    ev_stack_sim = evaluate_cv_model_pair(X_stack_sim, sim_m, sim_w, sim_eids, sim_folds, sim_dp, m_distribution="student_t")
    st_conds = [compute_matrix_collinearity_diagnostics(X_stack_sim[np.flatnonzero(f["train_mask"])], sim_tw[np.flatnonzero(f["train_mask"])], np)["max_vif_pooled"] for f in sim_folds]

    # Orthogonal 1-family-at-a-time on the exact same SIMULATED h=36 dataset: planted signal sim_m0 vs distractor null sim_m_noise (independent AR1)
    rng_null = np.random.default_rng(20261218)
    null_lat = {}
    for eco in ("TW", "US"):
        z_n = np.zeros(T_s, dtype=np.float64)
        for t in range(1, T_s):
            z_n[t] = 0.90 * z_n[t - 1] + rng_null.normal(0.0, 0.44)
        null_lat[eco] = z_n
    X_sig = np.array([[r["sim_m0"]] for r in sim_rows], dtype=np.float64)
    X_null = np.array([[float(null_lat[r["home_economy_iso2"]][sim_months.index(r["buy_month"])])] for r in sim_rows], dtype=np.float64)
    ev_sig = evaluate_cv_model_pair(X_sig, sim_m, sim_w, sim_eids, sim_folds, sim_dp, m_distribution="student_t")
    ev_nul = evaluate_cv_model_pair(X_null, sim_m, sim_w, sim_eids, sim_folds, sim_dp, m_distribution="student_t")
    pl_sig = run_two_step_placebo_test(
        X_sig, sim_m, sim_w, sim_eids, sim_sids, sim_ecos, sim_bms, sim_folds, sim_dp,
        ev_sig["gain_ipw"], ev_sig["base_ipw_score"], level="economy", master_seed="20261217", stream_name="sim_h36_sig",
        n1=100, k_max=5, n_total=100, m_distribution="student_t",
    )
    pl_nul = run_two_step_placebo_test(
        X_null, sim_m, sim_w, sim_eids, sim_sids, sim_ecos, sim_bms, sim_folds, sim_dp,
        ev_nul["gain_ipw"], ev_nul["base_ipw_score"], level="economy", master_seed="20261217", stream_name="sim_h36_null",
        n1=100, k_max=5, n_total=100, m_distribution="student_t",
    )
    out["simulated_orthogonal_h36_verification"] = {
        "status": "SIMULATED",
        "note": "SIMULATED h=36 test (20 firms, T=180m) verifying orthogonal 1-family screening + purged TB + AR(1) placebos.",
        "stacked_6_correlated_macros_max_vif": max(st_conds),
        "stacked_6_correlated_macros_tb_gain": float(ev_stack_sim["gain_ipw"]),
        "orthogonal_planted_signal": {
            "tb_gain_ipw": float(ev_sig["gain_ipw"]),
            "placebo_floor_95": float(pl_sig["noise_floor_95"]),
            "exact_p": float(pl_sig["exact_p_float"]),
            "clears_floor_95": bool(ev_sig["gain_ipw"] > pl_sig["noise_floor_95"]),
        },
        "orthogonal_independent_null": {
            "tb_gain_ipw": float(ev_nul["gain_ipw"]),
            "placebo_floor_95": float(pl_nul["noise_floor_95"]),
            "exact_p": float(pl_nul["exact_p_float"]),
            "clears_floor_95": bool(ev_nul["gain_ipw"] > pl_nul["noise_floor_95"]),
        },
    }
    return out


def _run_suite8d_v3_vs_v4_controls(stored_views_q1, em, fov, g3_doc, g4_doc):
    """Suite 8D: Audits ONLY built-in `lag1_w_gap` positive control (`delta_min`) & exact Fraction BH/BY hurdles comparing v3 (10% FDR) vs v4 (5% FDR + 0.003 floor). Pure function."""
    pos_spec = CONTROL_FAMILY_SPECS["positive_control_past_range"]
    v3_g24 = g3_doc["decisions"]["G1-24_thresholds_and_tolerances"]
    v4_g24 = g4_doc["decisions"]["G1-24_thresholds_and_tolerances"]

    pos_out = {}
    for vk in VIEW_KEYS:
        rows_v = stored_views_q1[vk]
        tier = "tier1" if vk == "tier1" else "tier2"
        h_i = 1 if vk == "tier1" else int(vk[1:])
        keep_idx, X_mat, _ = extract_family_dataset(rows_v, pos_spec["columns"], level=pos_spec["level"], form_mode="primary", tier=tier)
        sub = [rows_v[i] for i in keep_idx]
        np_m, _, _, _ = _require_scientific_stack()
        m_arr = np_m.array([float(r["m_direction"]) for r in sub], dtype=np_m.float64)
        w_arr = np_m.array([float(r["w_gap"]) for r in sub], dtype=np_m.float64)
        eids = [r["entity_id"] for r in sub]
        sids = [r["sampling_stratum_id"] for r in sub]
        ecos = [r.get("home_economy_iso2", "US") for r in sub]
        m_key = "month" if tier == "tier1" else "buy_month"
        m_strs = [r[m_key] for r in sub]
        dp_sub = compute_realized_stratum_ipw_weights(sorted(set(eids)), em, side="train_company", feasible_pool_overrides=fov)["draw_prob_by_company"]

        co_folds = build_company_split_folds(sub)
        tb_folds = build_purged_time_block_folds(sub, tier=tier, horizon_months=h_i)
        dec_mode = "company_split" if tier == "tier1" else "time_block"
        dec_folds = co_folds if tier == "tier1" else tb_folds
        ev_dec = evaluate_cv_model_pair(X_mat, m_arr, w_arr, eids, dec_folds, dp_sub, m_distribution="student_t")
        ev_co = evaluate_cv_model_pair(X_mat, m_arr, w_arr, eids, co_folds, dp_sub, m_distribution="student_t")
        ev_tb = evaluate_cv_model_pair(X_mat, m_arr, w_arr, eids, tb_folds, dp_sub, m_distribution="student_t")

        pl = run_two_step_placebo_test(
            X_mat, m_arr, w_arr, eids, sids, ecos, m_strs, dec_folds, dp_sub,
            ev_dec["gain_ipw"], ev_dec["base_ipw_score"], level="entry",
            master_seed="20261211", stream_name=f"suite8d|2018-12|{tier}|h{h_i}|pos_ctrl",
            n1=200, k_max=10, n_total=200, m_distribution="student_t", fixed_m_dfs_by_fold=ev_dec.get("fold_m_dfs"),
        )
        ex_g = float(ev_dec["gain_ipw"] - pl["placebo_centre"])
        v3_dmin = 0.10 * ex_g if ex_g > 0.0 else float(v3_g24.get("delta_min_fallback", 0.0043))
        v4_floor = float(v4_g24["delta_min_floor"])
        v4_dmin = max(v4_floor, 0.10 * ex_g) if ex_g > 0.0 else max(v4_floor, float(v4_g24["delta_min_fallback"]))
        pos_out[vk] = {
            "n_rows": len(sub),
            "n_companies": len(set(eids)),
            "deciding_mode": dec_mode,
            "cs_gain_ipw": float(ev_co["gain_ipw"]),
            "tb_gain_ipw": float(ev_tb["gain_ipw"]),
            "deciding_gain_ipw": float(ev_dec["gain_ipw"]),
            "placebo_centre_200": float(pl["placebo_centre"]),
            "placebo_floor_95": float(pl["noise_floor_95"]),
            "positive_control_excess_gain": ex_g,
            "clears_floor_95": bool(ev_dec["gain_ipw"] > pl["noise_floor_95"]),
            "v3_delta_min": float(v3_dmin),
            "v4_delta_min": float(v4_dmin),
            "v4_tighter_by": float(v4_dmin - v3_dmin),
        }

    # Exact rational BH/BY threshold comparison for m=16 (1 cell) and m=80 (5 cells)
    hurdles = {}
    for m_val in (16, 80):
        h_div = sum(Fraction(1, j) for j in range(1, m_val + 1))
        rows_h = {}
        for rk in (1, 2, 4, 8, 16):
            if rk > m_val:
                continue
            rows_h[str(rk)] = {
                "v3_bh_10pct": float(Fraction(rk, m_val) * Fraction("0.10")),
                "v4_bh_5pct": float(Fraction(rk, m_val) * Fraction("0.05")),
                "v3_by_10pct": float(Fraction(rk, m_val) * Fraction("0.10") / h_div),
                "v4_by_5pct": float(Fraction(rk, m_val) * Fraction("0.05") / h_div),
            }
        hurdles[f"m_{m_val}"] = {
            "m_primary": m_val,
            "by_harmonic_divisor": float(h_div),
            "n_total_for_2200_min_p": float(Fraction(1, 2201)),
            "v4_required_n_total": max(2200, 20 * m_val - 1),
            "ranks": rows_h,
        }
    return {"positive_control_by_view": pos_out, "rational_fdr_hurdles_v3_vs_v4": hurdles}


def run_stage5_locked_mitigation_and_macro_diagnostics(
    *,
    data_dir,
    pipeline_dir,
    score_quadrants_arg="authorized",
    max_workers=3,
):
    """Runs Suites 8A-8D on the student-locked base configuration (`D1 Option A`, `D2 pair1_10y_curve`, `W5_2004`, `H6-Split`, `v4` 5% FDR + 0.003 floor) strictly on ledger-authorized open quadrants. Pure given disk state."""
    np, sp_stats, _, _ = _require_scientific_stack()
    data_p = Path(data_dir).resolve()
    pipe_p = Path(pipeline_dir).resolve()
    locks_p = data_p / "processed" / "locks"
    aligned_p = data_p / "processed" / "aligned_base"

    ledger_auth = inspect_authorized_open_quadrants(locks_p / "opening_ledger.tsv")
    score_quadrants = parse_score_quadrants_arg(score_quadrants_arg, ledger_auth["authorized_open"])

    g3_doc = json.loads((pipe_p / "gate1_parameters_v3.json").read_text(encoding="utf-8"))
    v4_path = pipe_p / "gate1_parameters_v4.json"
    g4_doc = json.loads(v4_path.read_text(encoding="utf-8")) if v4_path.is_file() else g3_doc
    s05_ov = g4_doc.get("decisions", {}).get("G1-03_frame_definition", {}).get("s05_feasible_pool_override")
    feasible_pool_overrides = s05_ov if isinstance(s05_ov, dict) else None

    loaded = _load_authorized_open_views_and_suite5(
        entity_master_path=locks_p / "entity_master_v1.tsv",
        tier1_path=aligned_p / "aligned_tier1_train.tsv",
        tier2_path=aligned_p / "aligned_tier2_train.tsv",
        score_quadrants=score_quadrants,
        authorized_open=ledger_auth["authorized_open"],
    )

    within_cols = tuple(c for c, _ in CONFIRMATORY_WITHIN_ECO_MACRO_COLS)
    global_cols = tuple(c for c, _ in CONFIRMATORY_GLOBAL_MACRO_COLS)
    all_within_cols = tuple(dict.fromkeys(within_cols + PANEL_A_MACRO_6_LOCKED))
    canonical_24 = build_canonical_24_family_specs()

    scored_out = {}
    for q_id in score_quadrants:
        cut_m = "2018-12" if q_id.endswith("_18") else "2022-12"
        m_series = load_precutoff_macro_series_by_economy(aligned_p / "macro_monthly_panel.tsv", cutoff_month=cut_m, columns=all_within_cols)
        g_series = _load_global_month_series(aligned_p / "macro_monthly_panel.tsv", global_cols, cutoff_month=cut_m)

        # Suite 8A-1 (single macro columns across tier1, h1, h12) & Suite 8A-2 (Panel A 32 combos across tier1, h1, h12)
        v3_keys = ("tier1", "h1", "h12")
        workers = max(1, min(int(max_workers), len(v3_keys), os.cpu_count() or 1))
        tasks_8a1 = [
            {"vkey": vk, "vrows": loaded["stored_views"][q_id][vk], "entity_master_rows": loaded["entity_master_rows"], "feasible_pool_overrides": feasible_pool_overrides, "macro_series": m_series, "global_series": g_series, "cutoff_month": cut_m}
            for vk in v3_keys
        ]
        tasks_8a2 = [
            {"vkey": vk, "vrows": loaded["stored_views"][q_id][vk], "entity_master_rows": loaded["entity_master_rows"], "feasible_pool_overrides": feasible_pool_overrides, "macro_series": m_series, "cutoff_month": cut_m}
            for vk in v3_keys
        ]
        tasks_8b = [
            {"vkey": vk, "vrows": loaded["stored_views"][q_id][vk], "entity_master_rows": loaded["entity_master_rows"], "feasible_pool_overrides": feasible_pool_overrides, "macro_series": m_series, "cutoff_month": cut_m}
            for vk in ("h1", "h12")
        ]

        res_8a1, res_8a2, res_8b = {}, {}, {}
        if workers > 1:
            mp_ctx = multiprocessing.get_context("fork") if hasattr(os, "fork") else multiprocessing.get_context()
            with concurrent.futures.ProcessPoolExecutor(max_workers=workers, mp_context=mp_ctx) as pool:
                f_a1 = {pool.submit(_evaluate_suite8a_single_macro_worker, t): t["vkey"] for t in tasks_8a1}
                f_a2 = {pool.submit(_evaluate_suite8a_panel_a_worker, t): t["vkey"] for t in tasks_8a2}
                f_b = {pool.submit(_evaluate_suite8b_worker, t): t["vkey"] for t in tasks_8b}
                for fut in concurrent.futures.as_completed(f_a1):
                    vk, d, dt = fut.result()
                    res_8a1[vk] = d
                    print(f"[{q_id} {vk}] Suite 8A-1 completed in {dt:.1f}s", flush=True)
                for fut in concurrent.futures.as_completed(f_a2):
                    vk, d, lad, dt = fut.result()
                    res_8a2[vk] = {"panel": d, "ladders": lad}
                    print(f"[{q_id} {vk}] Suite 8A-2 completed in {dt:.1f}s", flush=True)
                for fut in concurrent.futures.as_completed(f_b):
                    vk, d, dt = fut.result()
                    res_8b[vk] = d
                    print(f"[{q_id} {vk}] Suite 8B completed in {dt:.1f}s", flush=True)
        else:
            for t in tasks_8a1:
                vk, d, _ = _evaluate_suite8a_single_macro_worker(t)
                res_8a1[vk] = d
            for t in tasks_8a2:
                vk, d, lad, _ = _evaluate_suite8a_panel_a_worker(t)
                res_8a2[vk] = {"panel": d, "ladders": lad}
            for t in tasks_8b:
                vk, d, _ = _evaluate_suite8b_worker(t)
                res_8b[vk] = d

        # Aggregate Suite 8A-1 across 3 views (focused strictly on smoother minus unsmoothed_w5_z delta & G1-19 tie-band wins!)
        macro_col_agg = {}
        all_19_cols = within_cols + global_cols
        for col in all_19_cols:
            per_t_d3 = {}
            for tn in MACRO_SMOOTHER_OPTIONS:
                vals_d = [
                    res_8a1[vk][col]["transforms"][tn]["deciding_gain_ipw"]
                    for vk in v3_keys
                    if res_8a1[vk].get(col, {}).get("status") == "ok" and res_8a1[vk][col]["transforms"].get(tn, {}).get("status") == "ok"
                ]
                tb_vals = [
                    res_8a1[vk][col]["transforms"][tn]["tb_gain_ipw"]
                    for vk in v3_keys
                    if res_8a1[vk].get(col, {}).get("status") == "ok" and res_8a1[vk][col]["transforms"].get(tn, {}).get("tb_gain_ipw") is not None
                ]
                per_t_d3[tn] = {
                    "n_views": len(vals_d),
                    "mean_dec3": (math.fsum(vals_d) / len(vals_d)) if vals_d else None,
                    "mean_tb3": (math.fsum(tb_vals) / len(tb_vals)) if tb_vals else None,
                    "max_abs_x_te": max((res_8a1[vk][col]["transforms"][tn]["max_abs_x_te"] for vk in v3_keys if res_8a1[vk].get(col, {}).get("status") == "ok" and res_8a1[vk][col]["transforms"].get(tn, {}).get("status") == "ok"), default=None),
                    "max_lev": max((res_8a1[vk][col]["transforms"][tn]["max_leverage_share"] for vk in v3_keys if res_8a1[vk].get(col, {}).get("status") == "ok" and res_8a1[vk][col]["transforms"].get(tn, {}).get("status") == "ok"), default=None),
                }
            unsm = per_t_d3["unsmoothed_w5_z"]["mean_dec3"]
            deltas = {
                tn: (per_t_d3[tn]["mean_dec3"] - unsm if (unsm is not None and per_t_d3[tn]["mean_dec3"] is not None) else None)
                for tn in MACRO_SMOOTHER_OPTIONS if tn != "unsmoothed_w5_z"
            }
            tb_wins_g119 = {vk: (res_8a1[vk][col]["g1_19_paired_ladder"].get("tb", {}).get("winner_model_id")) for vk in v3_keys if res_8a1[vk].get(col, {}).get("status") == "ok"}
            macro_col_agg[col] = {
                "family": res_8a1["h1"][col].get("family"),
                "z_scope": res_8a1["h1"][col].get("z_scope"),
                "n_companies_h1": res_8a1["h1"][col].get("n_companies"),
                "transforms_summary": per_t_d3,
                "delta_dec3_vs_unsmoothed": deltas,
                "g1_19_tb_winners_by_view": tb_wins_g119,
                "any_smoother_beats_unsmoothed_g119_tb": any(w not in (None, "unsmoothed_w5_z") for w in tb_wins_g119.values()),
            }

        # Aggregate Suite 8A-2 Panel A 32 combinations across tier1, h1, h12
        pa_8a2_agg = []
        first_c = res_8a2["tier1"]["panel"].get("combinations", {})
        for cid in sorted(first_c):
            d3, tb3, cs3 = [], [], []
            ok_c = True
            for vk in v3_keys:
                cd = res_8a2[vk]["panel"].get("combinations", {}).get(cid, {})
                if cd.get("status") != "ok":
                    ok_c = False
                    break
                d3.append(cd["deciding_gain_ipw"])
                tb3.append(cd["tb_gain_ipw"])
                cs3.append(cd["cs_gain_ipw"])
            if not ok_c:
                continue
            c_h1 = res_8a2["h1"]["panel"]["combinations"][cid]
            c_h12 = res_8a2["h12"]["panel"]["combinations"][cid]
            pa_8a2_agg.append({
                "combo_id": cid,
                "macro_policy": c_h1["macro_policy"],
                "h2_method": c_h1["h2_method"],
                "h3_transform": c_h1["h3_transform"],
                "cost_rank": c_h1["cost_rank"],
                "mean_dec3": math.fsum(d3) / 3.0,
                "mean_tb3": math.fsum(tb3) / 3.0,
                "mean_cs3": math.fsum(cs3) / 3.0,
                "deciding_by_view": {vk: res_8a2[vk]["panel"]["combinations"][cid]["deciding_gain_ipw"] for vk in v3_keys},
                "h1_tb_homo": c_h1["tb_gain_ipw"],
                "h1_tb_het": c_h1.get("het_tb_gain"),
                "h12_tb_homo": c_h12["tb_gain_ipw"],
                "h12_tb_het": c_h12.get("het_tb_gain"),
                "h1_max_r2_is_tw_lin": c_h1.get("max_r2_is_tw_linear"),
                "h1_max_r2_is_tw_quad": c_h1.get("max_r2_is_tw_quadratic"),
                "max_ratio_leverage_share": max(c_h1.get("max_ratio_leverage_share") or 0.0, c_h12.get("max_ratio_leverage_share") or 0.0),
            })
        pa_8a2_agg.sort(key=lambda d: d["mean_dec3"], reverse=True)

        s8a3 = _run_suite8a_regime_extrapolation(
            loaded["stored_views"][q_id]["h1"], loaded["stored_views"][q_id]["h12"],
            loaded["entity_master_rows"], feasible_pool_overrides, m_series, np, sp_stats,
        )
        s8c = _evaluate_suite8c_orthogonal_h36_plus(
            loaded["stored_views"][q_id]["h36"], loaded["stored_views"][q_id]["h60"],
            loaded["entity_master_rows"], feasible_pool_overrides, m_series, np, sp_stats,
        )
        s8d = _run_suite8d_v3_vs_v4_controls(loaded["stored_views"][q_id], loaded["entity_master_rows"], feasible_pool_overrides, g3_doc, g4_doc)

        scored_out[q_id] = {
            "cutoff_month": cut_m,
            "suite8a_macro_smoothing": {
                "single_macro_19cols_by_view": res_8a1,
                "single_macro_19cols_3view_summary": macro_col_agg,
                "panel_a_32combos_by_view": {vk: res_8a2[vk]["panel"] for vk in v3_keys},
                "panel_a_32combos_ladders_by_view": {vk: res_8a2[vk]["ladders"] for vk in v3_keys},
                "panel_a_32combos_3view_summary": pa_8a2_agg,
                "regime_extrapolation_6macro": s8a3,
            },
            "suite8b_h2_h5_exchange_id": res_8b,
            "suite8c_orthogonal_h36_macro_protocol": s8c,
            "suite8d_v3_vs_v4_thresholds_and_positive_control": s8d,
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
            "locked_student_rulings_active": {
                "D1": "Option A (16 confirmatory n>=30 + 8 exploratory n<30 after H6-Split)",
                "D2": "Option A pair1_10y_curve (home_10y_yield, home_yield_curve; home_short_rate dropped)",
                "D3": "Pure within-economy z-scoring without is_TW or country-suffixed splits",
                "D3_Window": LOCKED_WINDOW,
                "H6_Split": "oecd_ecb_stress_stage4 split into ecb_ciss_stress_stage4 (168 cos) + oecd_cli_stage4 (28 cos)",
                "D5": "Option A (G1-17 2019-2026 sealed until Q1_18 screening locks)",
                "D6": "Option 2 tightened via immutable gate1_parameters_v4.json (bh_fdr=0.05, by_fdr_diagnostic=0.05, delta_min=max(0.003, 10% pos_ctrl))",
            },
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
        raise LockViolationError("Personal home path leaked into serialized Stage 5 locked mitigation diagnostics payload")
    return report


def _print_compact_summary(report):
    """Prints a concise aggregate-only summary to stdout (zero prices, tickers, or entity_ids). Pure printer."""
    sb = report["scope_boundaries_enforced"]
    print(
        f"Stage5 Locked Mitigation Diagnostics (Suites 8A-8D): scored={sb['scored_open_quadrants']}, "
        f"locked_test_rows_read={sb['locked_test_rows_read']}, post_2018_value_rows_stored={sb['post_2018_value_rows_stored']}"
    )
    for q_id, q_doc in report["scored_authorized_quadrants"].items():
        s8a1 = q_doc["suite8a_macro_smoothing"]["single_macro_19cols_3view_summary"]
        beats_cnt = sum(1 for v in s8a1.values() if v.get("any_smoother_beats_unsmoothed_g119_tb"))
        print(f"  [{q_id}] Suite 8A-1 confirmatory macros where any smoother beats unsmoothed_w5_z in G1-19 TB: {beats_cnt}/{len(s8a1)}")
        top5 = q_doc["suite8a_macro_smoothing"]["panel_a_32combos_3view_summary"][:5]
        for row in top5:
            print(f"    {row['combo_id']}: dec3={row['mean_dec3']:+.5f}, h1_het={row.get('h1_tb_het')}, h12_het={row.get('h12_tb_het')}")


def main(argv=None):
    """CLI entrypoint executing Suites 8A-8D under locked Stage 5 settings and emitting JSON output."""
    parser = argparse.ArgumentParser(description="Run Stage 5 locked-configuration empirical diagnostics (Suites 8A-8D).")
    parser.add_argument("--data-dir", default="", help="Optional Data Downloads/Pipeline data override.")
    parser.add_argument("--pipeline-dir", default="", help="Optional Data pipeline directory override.")
    parser.add_argument("--out", "--output", "--output-json", dest="output_json", default="", help="Output JSON path (defaults to processed/diagnostics/stage5_locked_mitigation_and_macro_diagnostics.json).")
    parser.add_argument("--score-quadrants", default="authorized", help="Quadrants to score ('authorized' default, or comma-separated authorized quadrant IDs).")
    parser.add_argument("--max-workers", type=int, default=3, help="Bounded worker process count.")
    args = parser.parse_args(argv)

    repo_root = find_repo_root(Path(__file__).resolve())
    paths = build_project_paths(repo_root)
    data_dir = Path(args.data_dir).resolve() if args.data_dir else paths["pipeline_data_dir"]
    pipeline_dir = Path(args.pipeline_dir).resolve() if args.pipeline_dir else paths["pipeline_dir"]
    out_path = Path(args.output_json).resolve() if args.output_json else (data_dir / "processed" / "diagnostics" / "stage5_locked_mitigation_and_macro_diagnostics.json")

    report = run_stage5_locked_mitigation_and_macro_diagnostics(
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
