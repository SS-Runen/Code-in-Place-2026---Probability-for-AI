"""Reusable pure-function diagnostic suite for anchor-price verification, baseline joint (m, w) density & calibration benchmarking, like-for-like hurdle skew checks, 100-world simulated null calibration, and S05 delisted-weight / intra-training MLP sensitivity (strictly open training data; zero locked test access; zero individual prices emitted).

Written on 2026-12-14 (Gemini 4 Neon in Antigravity) obeying Agent_Governance_and_Quality_Gates.md. All empirical computations operate strictly on open Stage 4 Q1 (<= 2018-12) training rows (`side == 'train_company'`), and null simulation benchmarks carry explicit `"data_origin": "SIMULATED"` metadata.
"""
import argparse
import csv
import datetime
import json
import math
import re
import sys
from pathlib import Path

PIPELINE_DIR = Path(__file__).resolve().parents[1]
if str(PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(PIPELINE_DIR))

from core.locks import LockViolationError
from core.paths import build_project_paths, find_repo_root
from core.scoring import (
    compute_ipw_company_mean_score,
    compute_log_return_mae_rmse_pct,
    compute_midpoint_and_gap_target,
    compute_paired_score_difference_se,
    compute_realized_stratum_ipw_weights,
)
from core.streams import derive_stream_seed_int
from stages.stage3_align import add_months
from stages.stage3_evaluate import (
    CANDIDATE_SPEC_BY_ID,
    build_company_split_folds,
    build_purged_time_block_folds,
    evaluate_cv_gain_batched_placebos,
    evaluate_cv_model_pair,
    extract_family_dataset,
    fit_economy_ar1_params,
    fit_hurdle_lognormal_joint,
    generate_economy_ar1_placebo_chunk,
)

MAX_DIAG_ROWS = 50_000
MAX_ENTRIES_ROWS = 200_000
MAX_MC_WORLDS = 1_000
MAX_MLP_HIDDEN = 32
MAX_MLP_ITER = 200
DEFAULT_RIDGE_LAMBDA = 1e-4
DEFAULT_VAR_FLOOR = 1e-8
LN10 = math.log(10.0)

FORBIDDEN_PRIVATE_KEYS = frozenset({
    "entity_id",
    "primary_symbol",
    "all_symbols",
    "issuer_name",
    "raw_open",
    "raw_high",
    "raw_low",
    "raw_close",
    "raw_vwap",
    "adj_open",
    "adj_high",
    "adj_low",
    "adj_close",
    "adj_anchor_prior_close",
    "draw_prob_by_company",
    "ipw_weight_by_company",
    "company_means",
    "cand_company_means",
    "base_company_means",
})
ENTITY_ID_PATTERN = re.compile(r"\bE_(?:US|TW)_\d+\b")

ANCHOR_CORR_FEATURES = (
    ("kf_home_mkt_rf", "kf_home_mkt_rf (buy-month regional market return)"),
    ("lag1_m_direction", "lag1_m_direction (buy-month direction)"),
    ("lag1_w_gap", "lag1_w_gap (buy-month high-low range)"),
    ("bis_real_eer_broad", "bis_real_eer_broad (real effective FX)"),
    ("trailing_12m_div_yield", "trailing_12m_div_yield (MI_INDEX/close yield)"),
    ("imf_cpi_annual_pct", "imf_cpi_annual_pct (IMF annual CPI)"),
    ("imf_gov_debt_gdp", "imf_gov_debt_gdp (IMF gov debt/GDP)"),
    ("tw_m2_12m_pct", "tw_m2_12m_pct (CBC Taiwan M2 12m%)"),
    ("twse_div_yield_pct", "twse_div_yield_pct (BWIBBU_d div yield)"),
    ("earnings_yield", "earnings_yield (BWIBBU_d 1/PE)"),
    ("book_to_market", "book_to_market (BWIBBU_d 1/PB)"),
)

SCREENING_BENCHMARK_FAMILIES = (
    ("positive_control_lag1_w_gap", ("lag1_w_gap",), "entry", "primary"),
    ("shares_payouts_alt_rank", CANDIDATE_SPEC_BY_ID["shares_payouts"]["columns"], "company", "alternate"),
    ("inflation_primary", CANDIDATE_SPEC_BY_ID["inflation"]["columns"], "economy", "primary"),
    ("gov_debt_gdp_primary", CANDIDATE_SPEC_BY_ID["gov_debt_gdp"]["columns"], "economy", "primary"),
    ("housing_trade_money_fx_primary", CANDIDATE_SPEC_BY_ID["housing_trade_money_fx"]["columns"], "economy", "primary"),
)


def _require_scientific_stack():
    """Imports numpy, scipy, and sklearn lazily so stdlib-only helpers remain importable cleanly."""
    try:
        import numpy as np
        from scipy import optimize as sp_opt
        from scipy import stats as sp_stats
        from sklearn.neural_network import MLPRegressor
    except ImportError as exc:
        raise RuntimeError(
            "calibration_diagnostics requires Python 3.14.X with numpy, scipy, and scikit-learn installed"
        ) from exc
    return np, sp_stats, sp_opt, MLPRegressor


def assert_no_private_identifiers(payload):
    """Recursively verifies no individual price fields, ticker symbols, or company identifiers appear in aggregate JSON outputs. Pure function."""
    def _walk(node, path="root"):
        if isinstance(node, dict):
            for k, v in node.items():
                ks = str(k)
                if ks in FORBIDDEN_PRIVATE_KEYS:
                    raise LockViolationError(f"Forbidden private/company-level key {ks!r} found at {path}")
                _walk(v, f"{path}.{ks}")
        elif isinstance(node, (list, tuple)):
            for idx, item in enumerate(node):
                _walk(item, f"{path}[{idx}]")
        elif isinstance(node, str):
            if ENTITY_ID_PATTERN.search(node):
                raise LockViolationError(f"Company entity_id string leaked at {path}")

    _walk(payload)
    return True


def _wilson_ci_95(k_success, n_total):
    """Computes exact 95% Wilson score confidence interval for a binomial proportion. Pure function."""
    if n_total <= 0:
        return 0.0, 0.0
    z = 1.959963984540054
    p = float(k_success) / float(n_total)
    z2 = z * z
    denom = 1.0 + z2 / n_total
    center = (p + z2 / (2.0 * n_total)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * n_total)) / n_total)) / denom
    return max(0.0, center - half), min(1.0, center + half)


def compute_calibration_metrics(pit_values, nominal_levels=(0.50, 0.80, 0.90, 0.95, 0.99)):
    """Evaluates out-of-fold probabilistic calibration from Probability Integral Transform (PIT) values u = F_hat(y).

    A perfectly calibrated model yields Uniform(0, 1) PIT values with empirical central coverage matching nominal levels. Pure given inputs.
    """
    np, sp_stats, _, _ = _require_scientific_stack()
    arr = np.asarray(pit_values, dtype=np.float64)
    n = int(arr.shape[0])
    if n < 2:
        return {
            "n_obs": n,
            "calibration_verdict": "insufficient_observations",
            "coverages": {},
            "mean_abs_cal_error_50_95": None,
            "max_abs_cal_error_50_95": None,
            "tail_exceedance_95": None,
            "tail_exceedance_99": None,
            "pit_mean": None,
            "pit_sd": None,
            "pit_sd_ideal_uniform": 1.0 / math.sqrt(12.0),
            "pit_ks_stat": None,
            "pit_ks_pvalue": None,
        }

    u = np.clip(arr, 1e-12, 1.0 - 1e-12)
    cov_map = {}
    abs_errs_50_95 = []
    for alpha in nominal_levels:
        a = float(alpha)
        lo = 0.5 * (1.0 - a)
        hi = 0.5 * (1.0 + a)
        emp = float(np.mean((u >= lo) & (u <= hi)))
        diff = emp - a
        key = f"{int(round(a * 100)):02d}pct"
        cov_map[key] = {"nominal": a, "empirical": emp, "diff": diff}
        if a <= 0.95 + 1e-9:
            abs_errs_50_95.append(abs(diff))

    cov50_diff = cov_map.get("50pct", {}).get("diff", 0.0)
    cov90_diff = cov_map.get("90pct", {}).get("diff", 0.0)
    cov95_diff = cov_map.get("95pct", {}).get("diff", 0.0)
    mean_err = sum(abs_errs_50_95) / len(abs_errs_50_95) if abs_errs_50_95 else 0.0
    max_err = max(abs_errs_50_95) if abs_errs_50_95 else 0.0

    if cov90_diff < -0.015 or cov95_diff < -0.015:
        if cov50_diff > 0.015:
            verdict = "overconfident_in_tails_underconfident_in_center"
        else:
            verdict = "overconfident"
    elif max_err <= 0.02 and abs(cov95_diff) <= 0.015:
        verdict = "calibrated"
    elif cov90_diff > 0.015 or cov95_diff > 0.015:
        verdict = "underconfident"
    else:
        verdict = "miscalibrated_mixed"

    ks_res = sp_stats.kstest(u, "uniform")
    return {
        "n_obs": n,
        "calibration_verdict": verdict,
        "coverages": cov_map,
        "mean_abs_cal_error_50_95": mean_err,
        "max_abs_cal_error_50_95": max_err,
        "tail_exceedance_95": 1.0 - cov_map["95pct"]["empirical"] if "95pct" in cov_map else None,
        "tail_exceedance_99": 1.0 - cov_map["99pct"]["empirical"] if "99pct" in cov_map else None,
        "pit_mean": float(np.mean(u)),
        "pit_sd": float(np.std(u)),
        "pit_sd_ideal_uniform": 1.0 / math.sqrt(12.0),
        "pit_ks_stat": float(ks_res.statistic),
        "pit_ks_pvalue": float(ks_res.pvalue),
    }


def load_open_q1_tier2_h1_and_tw_entries(data_dir):
    """Loads strictly open Q1 (<= 2018-12) Tier-2 h=1 training rows and Taiwan monthly entries, failing closed on any locked_test_company or post-cutoff row. Pure given directory."""
    dpath = Path(data_dir)
    t2_path = dpath / "processed" / "aligned_base" / "aligned_tier2_train.tsv"
    ent_path = dpath / "processed" / "entries_monthly.tsv"
    em_path = dpath / "processed" / "locks" / "entity_master_v1.tsv"

    t2_rows = []
    with open(t2_path, encoding="utf-8", newline="") as fh:
        for raw in csv.DictReader(fh, delimiter="\t"):
            if raw.get("side") != "train_company":
                raise LockViolationError(f"Non-train row {raw.get('entity_id')!r} in {t2_path.name}")
            if (
                raw.get("horizon_months") != "1"
                or raw.get("cutoff_2018_pair_role") != "in_cutoff_train_pair"
                or raw.get("target_status") != "observed_full_month"
            ):
                continue
            buy_m = raw.get("buy_month", "")
            sell_m = raw.get("sell_month", "")
            if not buy_m or not sell_m or buy_m > "2018-12" or sell_m > "2018-12":
                raise LockViolationError(f"Post-2018-12 row in Q1 open filter: buy={buy_m!r}, sell={sell_m!r}")
            rec = dict(raw)
            rec["month"] = buy_m
            t2_rows.append(rec)
            if len(t2_rows) > MAX_DIAG_ROWS:
                raise RuntimeError(f"Row count exceeded bounded MAX_DIAG_ROWS={MAX_DIAG_ROWS}")

    tw_entries_map = {}
    entries_anchor_counts = {"TW": {}, "US": {}}
    total_ent_rows = 0
    if ent_path.is_file():
        with open(ent_path, encoding="utf-8", newline="") as fh:
            for raw in csv.DictReader(fh, delimiter="\t"):
                if raw.get("side") != "train_company":
                    raise LockViolationError(f"Non-train row {raw.get('entity_id')!r} in {ent_path.name}")
                total_ent_rows += 1
                if total_ent_rows > MAX_ENTRIES_ROWS:
                    raise RuntimeError(f"entries_monthly exceeded MAX_ENTRIES_ROWS={MAX_ENTRIES_ROWS}")
                jx = raw.get("jurisdiction_exchange", "")
                ab = raw.get("anchor_basis", "missing") or "missing"
                if jx in entries_anchor_counts:
                    entries_anchor_counts[jx][ab] = entries_anchor_counts[jx].get(ab, 0) + 1
                if jx == "TW" and raw.get("month", "") <= "2018-12":
                    tw_entries_map[(raw["entity_id"], raw["month"])] = {
                        "month": raw["month"],
                        "raw_close": raw.get("raw_close", ""),
                        "raw_vwap": raw.get("raw_vwap", ""),
                        "cum_split_factor_to_latest": raw.get("cum_split_factor_to_latest", ""),
                        "adj_high": raw.get("adj_high", ""),
                        "adj_low": raw.get("adj_low", ""),
                        "anchor_basis": ab,
                    }

    em_rows = []
    if em_path.is_file():
        with open(em_path, encoding="utf-8", newline="") as fh:
            for raw in csv.DictReader(fh, delimiter="\t"):
                em_rows.append({
                    "entity_id": raw["entity_id"],
                    "side": raw["side"],
                    "sampling_stratum_id": raw["sampling_stratum_id"],
                    "jurisdiction_exchange": raw.get("jurisdiction_exchange", ""),
                    "delisting_date": raw.get("delisting_date", ""),
                })

    return {
        "t2_rows": t2_rows,
        "tw_entries_map": tw_entries_map,
        "entity_master_rows": em_rows,
        "entries_anchor_counts": entries_anchor_counts,
    }


def _aggregate_cv_model_scores(
    fold_records,
    entity_ids,
    draw_prob_by_company,
    *,
    ref_fold_ipw=None,
    ref_company_means=None,
):
    """Aggregates per-fold predictions into IPW per-company Scores, paired SEs, and fold-block SEs. Pure function."""
    base_co = {}
    m_co = {}
    w_co = {}
    fold_ipw_scores = []
    fold_gains = []
    pred_m_all = []
    act_m_all = []

    for f_idx, f_rec in enumerate(fold_records):
        te_idxs = f_rec["te_idxs"]
        joint_v = f_rec["joint_log10"]
        m_v = f_rec["m_log10"]
        w_v = f_rec["w_log10"]
        fold_co = {}
        for local_i, global_i in enumerate(te_idxs):
            cid = entity_ids[int(global_i)]
            jv = float(joint_v[local_i])
            base_co.setdefault(cid, []).append(jv)
            m_co.setdefault(cid, []).append(float(m_v[local_i]))
            w_co.setdefault(cid, []).append(float(w_v[local_i]))
            fold_co.setdefault(cid, []).append(jv)
            if "pred_m" in f_rec and "act_m" in f_rec:
                pred_m_all.append(float(f_rec["pred_m"][local_i]))
                act_m_all.append(float(f_rec["act_m"][local_i]))
        if fold_co:
            fi = compute_ipw_company_mean_score(fold_co, draw_prob_by_company)["ipw_company_mean_score"]
            fold_ipw_scores.append(fi)
            if ref_fold_ipw is not None and f_idx < len(ref_fold_ipw):
                fold_gains.append(fi - float(ref_fold_ipw[f_idx]))

    j_res = compute_ipw_company_mean_score(base_co, draw_prob_by_company)
    m_res = compute_ipw_company_mean_score(m_co, draw_prob_by_company)
    w_res = compute_ipw_company_mean_score(w_co, draw_prob_by_company)

    paired_diff = 0.0
    paired_se = 0.0
    if ref_company_means is not None and j_res["n_companies"] >= 2:
        pr = compute_paired_score_difference_se(
            j_res["company_means"], ref_company_means, draw_prob_by_company, require_identical_sets=True
        )
        paired_diff = pr["paired_diff"]
        paired_se = pr["paired_se"]

    se_fold_block = math.nan
    if len(fold_gains) >= 2:
        fg_mean = math.fsum(fold_gains) / len(fold_gains)
        fg_var = math.fsum((g - fg_mean) ** 2 for g in fold_gains) / (len(fold_gains) - 1)
        se_fold_block = math.sqrt(max(0.0, fg_var) / len(fold_gains))

    out = {
        "ipw_joint_score": j_res["ipw_company_mean_score"],
        "equal_company_joint_score": j_res["equal_company_mean_score"],
        "ipw_m_score": m_res["ipw_company_mean_score"],
        "ipw_w_score": w_res["ipw_company_mean_score"],
        "n_companies": j_res["n_companies"],
        "n_eff_kish": j_res["n_eff_kish"],
        "n_entries_scored": sum(len(r["te_idxs"]) for r in fold_records),
        "paired_diff_vs_ref": paired_diff,
        "paired_se_company": paired_se,
        "se_fold_block": (None if math.isnan(se_fold_block) else se_fold_block),
        "fold_ipw_scores": fold_ipw_scores,
        "fold_gains_vs_ref": fold_gains,
    }
    if pred_m_all:
        mr = compute_log_return_mae_rmse_pct(pred_m_all, act_m_all)
        out["m_mae_pct_pts"] = mr["mae_log_return_pct_pts"]
        out["m_rmse_pct_pts"] = mr["rmse_log_return_pct_pts"]
    return out, j_res["company_means"]


def run_anchor_option1_verification(t2_rows, tw_entries_map, entity_master_rows, entries_anchor_counts):
    """Suite 1: Deterministically verifies Anchor Option 1 (MI_INDEX Close vs FMSRFK VWAP) on matched open TW Q1 h=1 rows across correlations, Company-Split CV, and Purged Time-Block CV. Pure function."""
    np, sp_stats, _, _ = _require_scientific_stack()
    matched = []
    for r in t2_rows:
        if r.get("jurisdiction_exchange") != "TW":
            continue
        buy_e = tw_entries_map.get((r["entity_id"], r["buy_month"]))
        sell_e = tw_entries_map.get((r["entity_id"], r["sell_month"]))
        if not buy_e or not sell_e:
            continue
        has_mi = (
            buy_e["month"] >= "2004-02"
            and bool(buy_e["raw_close"])
            and bool(buy_e["raw_vwap"])
            and float(buy_e["raw_close"]) != float(buy_e["raw_vwap"])
        )
        if not has_mi:
            continue
        rc = float(buy_e["raw_close"])
        rv = float(buy_e["raw_vwap"])
        if rc <= 0.0 or rv <= 0.0:
            continue
        cum_sf = float(buy_e["cum_split_factor_to_latest"])
        adj_close_mi = rc / cum_sf
        adj_vwap_buy = rv / cum_sf
        s_hi = float(sell_e["adj_high"])
        s_lo = float(sell_e["adj_low"])
        t_mi = compute_midpoint_and_gap_target(s_hi, s_lo, adj_close_mi)
        t_vw = compute_midpoint_and_gap_target(s_hi, s_lo, adj_vwap_buy)
        rec = dict(r)
        rec["_m_mi"] = t_mi["m_direction"]
        rec["_m_vw"] = t_vw["m_direction"]
        rec["_w"] = t_mi["w_gap"]
        rec["_w_vw"] = t_vw["w_gap"]
        rec["_wedge"] = t_vw["m_direction"] - t_mi["m_direction"]
        matched.append(rec)

    if len(matched) < 20:
        raise ValueError(f"Expected >= 20 matched TW Q1 anchor rows, got {len(matched)}")

    wedges = np.array([r["_wedge"] for r in matched], dtype=np.float64)
    m_mi = np.array([r["_m_mi"] for r in matched], dtype=np.float64)
    m_vw = np.array([r["_m_vw"] for r in matched], dtype=np.float64)
    w_arr = np.array([r["_w"] for r in matched], dtype=np.float64)
    max_w_diff = max(abs(r["_w"] - r["_w_vw"]) for r in matched)
    var_ratio = float(np.var(wedges) / np.var(m_vw))

    # Buy-month feature correlations comparing Close vs VWAP
    corr_table = []
    for col, label in ANCHOR_CORR_FEATURES:
        xs, y_c, y_v, y_w = [], [], [], []
        for r in matched:
            raw_v = r.get(col, "")
            if raw_v == "":
                continue
            try:
                fv = float(raw_v)
            except ValueError:
                continue
            if math.isfinite(fv):
                xs.append(fv)
                y_c.append(r["_m_mi"])
                y_v.append(r["_m_vw"])
                y_w.append(r["_wedge"])
        if len(xs) >= 50:
            xa = np.array(xs, dtype=np.float64)
            c_mi = float(np.corrcoef(xa, y_c)[0, 1])
            c_vw = float(np.corrcoef(xa, y_v)[0, 1])
            c_wd = float(np.corrcoef(xa, y_w)[0, 1])
            corr_table.append({
                "feature": col,
                "label": label,
                "n_rows": len(xs),
                "corr_m_close": c_mi,
                "corr_m_vwap": c_vw,
                "corr_wedge": c_wd,
                "abs_inflation_ratio": (abs(c_vw) / abs(c_mi)) if abs(c_mi) > 1e-6 else None,
            })

    # Dual CV baseline & predictor checks on identical matched TW rows
    tw_eids = [r["entity_id"] for r in matched]
    tw_dp = compute_realized_stratum_ipw_weights(sorted(set(tw_eids)), entity_master_rows, side="train_company")["draw_prob_by_company"]
    folds_map = {
        "purged_time_block": build_purged_time_block_folds(matched, tier="tier2", horizon_months=1),
        "company_split": build_company_split_folds(matched),
    }

    # Baseline calibration & RMSE under Close vs VWAP across both CV splits
    baseline_comparison = {}
    X_empty = np.zeros((len(matched), 0), dtype=np.float64)
    for split_name, folds in folds_map.items():
        by_anchor = {}
        for anchor_label, target_arr in (("mi_index_close", m_mi), ("fmsrfk_vwap", m_vw)):
            pits_m = []
            pred_m = []
            act_m = []
            co_scores = {}
            for fld in folds:
                tr, te = fld["train_mask"], fld["test_mask"]
                mod = fit_hurdle_lognormal_joint(X_empty[tr], target_arr[tr], w_arr[tr])
                mu_tr = float(mod["beta_m"][0])
                sd_tr = math.sqrt(float(mod["var_m"]))
                for gi in np.flatnonzero(te):
                    mv = float(target_arr[gi])
                    pred_m.append(mu_tr)
                    act_m.append(mv)
                    pits_m.append(float(sp_stats.norm.cdf((mv - mu_tr) / sd_tr)))
                    ll = (-0.5 * math.log(2.0 * math.pi * mod["var_m"]) - 0.5 * ((mv - mu_tr) ** 2) / mod["var_m"]) / LN10
                    co_scores.setdefault(matched[int(gi)]["entity_id"], []).append(ll)
            ipw_m = compute_ipw_company_mean_score(co_scores, tw_dp)["ipw_company_mean_score"]
            mr = compute_log_return_mae_rmse_pct(pred_m, act_m)
            by_anchor[anchor_label] = {
                "ipw_m_score": ipw_m,
                "m_mae_pct_pts": mr["mae_log_return_pct_pts"],
                "m_rmse_pct_pts": mr["rmse_log_return_pct_pts"],
                "m_calibration": compute_calibration_metrics(pits_m),
            }
        baseline_comparison[split_name] = by_anchor

    predictor_cv_comparison = []
    for pred_label, cols, lvl, mode in (
        ("kf_home_mkt_rf (buy-month market lookahead probe)", ("kf_home_mkt_rf",), "economy", "primary"),
        ("lag1_m_direction (buy-month return lookahead probe)", ("lag1_m_direction",), "entry", "primary"),
        ("lag1_w_gap (positive control)", ("lag1_w_gap",), "entry", "primary"),
        ("shares_payouts [primary]", CANDIDATE_SPEC_BY_ID["shares_payouts"]["columns"], "company", "primary"),
        ("shares_payouts [alternate rank]", CANDIDATE_SPEC_BY_ID["shares_payouts"]["columns"], "company", "alternate"),
        ("inflation [primary]", CANDIDATE_SPEC_BY_ID["inflation"]["columns"], "economy", "primary"),
        ("gov_debt_gdp [primary]", CANDIDATE_SPEC_BY_ID["gov_debt_gdp"]["columns"], "economy", "primary"),
        ("housing_trade_money_fx [primary]", CANDIDATE_SPEC_BY_ID["housing_trade_money_fx"]["columns"], "economy", "primary"),
    ):
        k_idx, X_mat, _ = extract_family_dataset(matched, cols, level=lvl, form_mode=mode, tier="tier2")
        if len(k_idx) < 50:
            continue
        sub = [matched[i] for i in k_idx]
        sub_eids = [r["entity_id"] for r in sub]
        sub_dp = compute_realized_stratum_ipw_weights(sorted(set(sub_eids)), entity_master_rows, side="train_company")["draw_prob_by_company"]
        sub_w = np.array([r["_w"] for r in sub], dtype=np.float64)
        sub_c = np.array([r["_m_mi"] for r in sub], dtype=np.float64)
        sub_v = np.array([r["_m_vw"] for r in sub], dtype=np.float64)
        row_out = {"predictor": pred_label, "n_rows": len(sub), "n_companies": len(set(sub_eids)), "splits": {}}
        for s_name, s_folds in (
            ("purged_time_block", build_purged_time_block_folds(sub, tier="tier2", horizon_months=1)),
            ("company_split", build_company_split_folds(sub)),
        ):
            ev_c = evaluate_cv_model_pair(X_mat, sub_c, sub_w, sub_eids, s_folds, sub_dp)
            ev_v = evaluate_cv_model_pair(X_mat, sub_v, sub_w, sub_eids, s_folds, sub_dp)
            row_out["splits"][s_name] = {
                "close": {"gain_total": ev_c["gain_ipw"], "gain_m": ev_c["gain_m_ipw"], "gain_w": ev_c["gain_w_ipw"]},
                "vwap": {"gain_total": ev_v["gain_ipw"], "gain_m": ev_v["gain_m_ipw"], "gain_w": ev_v["gain_w_ipw"]},
                "vwap_minus_close_m_gain": ev_v["gain_m_ipw"] - ev_c["gain_m_ipw"],
            }
        predictor_cv_comparison.append(row_out)

    kf_corr = next((c for c in corr_table if c["feature"] == "kf_home_mkt_rf"), None)
    tw_ab = entries_anchor_counts.get("TW", {})
    tw_tot = sum(tw_ab.values())
    tw_mi_n = sum(v for k, v in tw_ab.items() if ("mi_index" in k or ("close" in k and "vwap" not in k)))
    tb_base_close = baseline_comparison["purged_time_block"]["mi_index_close"]["ipw_m_score"]
    tb_base_vwap = baseline_comparison["purged_time_block"]["fmsrfk_vwap"]["ipw_m_score"]
    criteria = {
        "var_wedge_over_10pct_of_m_vwap": var_ratio > 0.10,
        "kf_home_mkt_rf_lookahead_inflated_under_vwap": bool(kf_corr and abs(kf_corr["corr_m_vwap"]) > 1.5 * abs(kf_corr["corr_m_close"])),
        "baseline_close_outscores_vwap": tb_base_close > tb_base_vwap,
        "w_gap_exact_anchor_invariance": max_w_diff < 1e-5,
        "tw_entries_close_anchor_coverage_ge_95pct": (tw_mi_n / tw_tot >= 0.95) if tw_tot > 0 else False,
    }
    return {
        "n_matched_tw_q1_h1_rows": len(matched),
        "n_matched_tw_companies": len(set(tw_eids)),
        "entries_monthly_anchor_basis_counts": entries_anchor_counts,
        "tw_mi_index_entry_share": (tw_mi_n / tw_tot) if tw_tot > 0 else None,
        "wedge_ln_close_over_vwap": {
            "mean": float(np.mean(wedges)),
            "sd": float(np.std(wedges)),
            "median": float(np.median(wedges)),
            "p05": float(np.percentile(wedges, 5.0)),
            "p95": float(np.percentile(wedges, 95.0)),
            "sd_m_close": float(np.std(m_mi)),
            "sd_m_vwap": float(np.std(m_vw)),
            "var_wedge_over_var_m_vwap": var_ratio,
            "corr_m_close_m_vwap": float(np.corrcoef(m_mi, m_vw)[0, 1]),
            "corr_m_vwap_wedge": float(np.corrcoef(m_vw, wedges)[0, 1]),
            "corr_m_close_wedge": float(np.corrcoef(m_mi, wedges)[0, 1]),
            "max_abs_w_gap_diff": float(max_w_diff),
        },
        "buy_month_feature_correlations": corr_table,
        "baseline_close_vs_vwap_cv": baseline_comparison,
        "predictor_cv_comparison": predictor_cv_comparison,
        "verification_criteria": criteria,
        "anchor_option1_verified_superior": all(criteria.values()),
    }


def _fit_ols_vector(X_tr, y_tr, *, ridge_lambda=DEFAULT_RIDGE_LAMBDA):
    """Fits standardized ridge OLS returning (mu_x, sd_x, beta). Pure function."""
    np, _, _, _ = _require_scientific_stack()
    n = int(y_tr.shape[0])
    p = int(X_tr.shape[1]) if X_tr.ndim == 2 else 1
    if p > 0:
        Xa = X_tr if X_tr.ndim == 2 else X_tr.reshape(n, 1)
        mu_x = Xa.mean(axis=0)
        sd_x = Xa.std(axis=0)
        sd_x = np.where(sd_x < 1e-12, 1.0, sd_x)
        Z = (Xa - mu_x[None, :]) / sd_x[None, :]
        A = np.column_stack([np.ones(n, dtype=np.float64), Z])
    else:
        mu_x = np.zeros(0, dtype=np.float64)
        sd_x = np.ones(0, dtype=np.float64)
        A = np.ones((n, 1), dtype=np.float64)
    reg = np.zeros((p + 1, p + 1), dtype=np.float64)
    if p > 0 and ridge_lambda > 0.0:
        reg[1:, 1:] = float(ridge_lambda) * np.eye(p, dtype=np.float64)
    beta = np.linalg.solve((A.T @ A) + reg, A.T @ y_tr)
    return mu_x, sd_x, beta


def _predict_ols_vector(X_arr, mu_x, sd_x, beta):
    """Evaluates linear prediction using training standardization stats. Pure function."""
    np, _, _, _ = _require_scientific_stack()
    n = int(X_arr.shape[0])
    p = int(mu_x.shape[0])
    if p > 0:
        Xa = X_arr if X_arr.ndim == 2 else X_arr.reshape(n, 1)
        Z = (Xa - mu_x[None, :]) / sd_x[None, :]
        A = np.column_stack([np.ones(n, dtype=np.float64), Z])
    else:
        A = np.ones((n, 1), dtype=np.float64)
    return A @ beta


def _build_inner_cal_mask(split_name, tr_idxs, eids, rows_sub=None, w_tr=None):
    """Builds leak-free inner 80/20 calibration split inside `tr_idxs`: purged chronological tail block for time-block CV, company-grouped for company-split CV. Pure function."""
    np, _, _, _ = _require_scientific_stack()
    n_tr = int(len(tr_idxs))
    if str(split_name) == "purged_time_block":
        if rows_sub is not None and n_tr >= 5:
            b_arr = [str(rows_sub[int(i)].get("buy_month") or rows_sub[int(i)].get("month") or "") for i in tr_idxs]
            s_arr = [str(rows_sub[int(i)].get("sell_month") or rows_sub[int(i)].get("buy_month") or rows_sub[int(i)].get("month") or "") for i in tr_idxs]
            uniq_m = sorted({bm for bm in b_arr if bm})
            if len(uniq_m) >= 5:
                for frac_div in (5, 4, 3):
                    k_val_m = max(1, len(uniq_m) // frac_div)
                    cutoff_m = uniq_m[-k_val_m]
                    inner_val = np.array([bm >= cutoff_m for bm in b_arr], dtype=bool)
                    inner_tr = np.array([sm < cutoff_m for sm in s_arr], dtype=bool)
                    pos_ok = True if w_tr is None else (int(np.sum(w_tr[inner_tr] > 0.0)) >= 5)
                    if int(np.sum(inner_val)) >= 10 and int(np.sum(inner_tr)) >= 20 and pos_ok:
                        return inner_tr, inner_val
            if len(uniq_m) < 2:
                raise ValueError(f"Cannot construct purged chronological inner calibration split from {len(uniq_m)} unique months")
            k_val_m = max(1, len(uniq_m) // 5)
            cutoff_m = uniq_m[-k_val_m]
            inner_val = np.array([bm >= cutoff_m for bm in b_arr], dtype=bool)
            inner_tr = np.array([sm < cutoff_m for sm in s_arr], dtype=bool)
            if not np.any(inner_tr):
                inner_tr = np.array([bm < cutoff_m for bm in b_arr], dtype=bool)
            return inner_tr, inner_val
        raise ValueError("purged_time_block requires rows_sub with at least 2 distinct calendar months for inner calibration split")

    tr_cos = sorted({eids[int(i)] for i in tr_idxs})
    inner_val_cos = {c for idx_c, c in enumerate(tr_cos) if (idx_c % 5) == 0}
    inner_val_mask = np.array([eids[int(i)] in inner_val_cos for i in tr_idxs], dtype=bool)
    pos_tr_ok = True if w_tr is None else (int(np.sum(w_tr[~inner_val_mask] > 0.0)) >= 5)
    if int(np.sum(inner_val_mask)) < 20 or int(np.sum(~inner_val_mask)) < 40 or not pos_tr_ok:
        inner_val_mask = (np.arange(n_tr) % 5) == 0
    return ~inner_val_mask, inner_val_mask


def _fit_student_t_residuals_clamped(residuals):
    """Fits MLE Student-t parameters (df, loc, scale) strictly on finite training residuals with bounded [2.05, 200.0] df guard. Pure function."""
    np, sp_stats, _, _ = _require_scientific_stack()
    r = np.asarray(residuals, dtype=np.float64)
    r = r[np.isfinite(r)]
    if r.size < 3:
        loc_f = float(np.mean(r)) if r.size > 0 else 0.0
        sc_f = max(1e-4, float(np.std(r)) if r.size > 0 else 1e-4)
        return 6.0, loc_f, sc_f
    if float(np.std(r)) < 1e-12:
        return 200.0, float(np.mean(r)), 1e-4
    df, loc, scale = sp_stats.t.fit(r)
    df_c = min(200.0, max(2.05, float(df))) if math.isfinite(df) else 6.0
    loc_c = float(loc) if math.isfinite(loc) else float(np.mean(r))
    scale_c = max(1e-4, float(scale) if math.isfinite(scale) else float(np.std(r)))
    return df_c, loc_c, scale_c


def benchmark_m_distributions(t2_rows, entity_master_rows):
    """Suite 2A: Benchmarks m ~ Normal vs m ~ Student-t vs m ~ Laplace on Stage 4 open Q1 Tier-2 h=1 data across both Company-Split and Purged Time-Block CV. Pure function."""
    np, sp_stats, _, _ = _require_scientific_stack()
    results = {}

    # Config A: All Q1 h=1 rows (intercept-only) & Config B: Complete-case lag1_w_gap rows (conditional)
    idx_lag, X_lag_full, _ = extract_family_dataset(t2_rows, ("lag1_w_gap",), level="entry", form_mode="primary", tier="tier2")
    configs = (
        ("unconditional_all_q1", t2_rows, np.zeros((len(t2_rows), 0), dtype=np.float64)),
        ("conditional_lag1_w_gap", [t2_rows[i] for i in idx_lag], X_lag_full),
    )

    for cfg_name, rows_c, X_c in configs:
        m_arr = np.array([float(r["m_direction"]) for r in rows_c], dtype=np.float64)
        eids = [r["entity_id"] for r in rows_c]
        dp = compute_realized_stratum_ipw_weights(sorted(set(eids)), entity_master_rows, side="train_company")["draw_prob_by_company"]
        folds_map = {
            "company_split": build_company_split_folds(rows_c),
            "purged_time_block": build_purged_time_block_folds(rows_c, tier="tier2", horizon_months=1),
        }
        excess_kurt = float(sp_stats.kurtosis(m_arr, fisher=True))
        cfg_out = {"n_rows": len(rows_c), "n_companies": len(set(eids)), "sample_m_excess_kurtosis": excess_kurt, "splits": {}}

        for split_name, folds in folds_map.items():
            fold_preds = {"m_normal": [], "m_student_t": [], "m_laplace": []}
            pits_by_mod = {"m_normal": [], "m_student_t": [], "m_laplace": []}
            fitted_dfs = []
            fitted_normal_sds = []

            for fld in folds:
                tr, te = fld["train_mask"], fld["test_mask"]
                te_idxs = np.flatnonzero(te)
                mu_x, sd_x, beta_m = _fit_ols_vector(X_c[tr], m_arr[tr])
                pred_tr = _predict_ols_vector(X_c[tr], mu_x, sd_x, beta_m)
                pred_te = _predict_ols_vector(X_c[te], mu_x, sd_x, beta_m)
                res_tr = m_arr[tr] - pred_tr
                res_te = m_arr[te] - pred_te

                # 1. Normal
                sd_norm = max(math.sqrt(max(float(np.mean(res_tr * res_tr)), DEFAULT_VAR_FLOOR)), 1e-6)
                fitted_normal_sds.append(sd_norm)
                ll_n = sp_stats.norm.logpdf(res_te, loc=0.0, scale=sd_norm) / LN10
                pit_n = sp_stats.norm.cdf(res_te, loc=0.0, scale=sd_norm)
                fold_preds["m_normal"].append({"te_idxs": te_idxs, "joint_log10": ll_n, "m_log10": ll_n, "w_log10": np.zeros_like(ll_n), "pred_m": pred_te, "act_m": m_arr[te]})
                pits_by_mod["m_normal"].append(pit_n)

                # 2. Student-t
                df_t, loc_t, sc_t = _fit_student_t_residuals_clamped(res_tr)
                fitted_dfs.append(df_t)
                ll_t = sp_stats.t.logpdf(res_te, df=df_t, loc=loc_t, scale=sc_t) / LN10
                pit_t = sp_stats.t.cdf(res_te, df=df_t, loc=loc_t, scale=sc_t)
                fold_preds["m_student_t"].append({"te_idxs": te_idxs, "joint_log10": ll_t, "m_log10": ll_t, "w_log10": np.zeros_like(ll_t), "pred_m": pred_te + loc_t, "act_m": m_arr[te]})
                pits_by_mod["m_student_t"].append(pit_t)

                # 3. Laplace (MLE loc=median, b=mean abs dev)
                loc_l = float(np.median(res_tr))
                b_l = max(float(np.mean(np.abs(res_tr - loc_l))), 1e-4)
                ll_l = sp_stats.laplace.logpdf(res_te, loc=loc_l, scale=b_l) / LN10
                pit_l = sp_stats.laplace.cdf(res_te, loc=loc_l, scale=b_l)
                fold_preds["m_laplace"].append({"te_idxs": te_idxs, "joint_log10": ll_l, "m_log10": ll_l, "w_log10": np.zeros_like(ll_l), "pred_m": pred_te + loc_l, "act_m": m_arr[te]})
                pits_by_mod["m_laplace"].append(pit_l)

            # Aggregate strictly using m_normal as reference
            ref_agg, ref_co_means = _aggregate_cv_model_scores(fold_preds["m_normal"], eids, dp)
            ref_folds = ref_agg["fold_ipw_scores"]
            split_models = {}
            for m_id in ("m_normal", "m_student_t", "m_laplace"):
                if m_id == "m_normal":
                    agg, _ = _aggregate_cv_model_scores(fold_preds[m_id], eids, dp, ref_fold_ipw=ref_folds, ref_company_means=ref_co_means)
                else:
                    agg, _ = _aggregate_cv_model_scores(fold_preds[m_id], eids, dp, ref_fold_ipw=ref_folds, ref_company_means=ref_co_means)
                agg["calibration"] = compute_calibration_metrics(np.concatenate(pits_by_mod[m_id]))
                if m_id == "m_student_t":
                    agg["median_fitted_df"] = float(np.median(fitted_dfs))
                elif m_id == "m_normal":
                    agg["median_fitted_sd"] = float(np.median(fitted_normal_sds))
                split_models[m_id] = agg
            cfg_out["splits"][split_name] = split_models

        results[cfg_name] = cfg_out

    return results


def _fit_scale_coupled_normal_on_train(dz_std, res_pos):
    """Maximizes exact training Gaussian log-likelihood for sigma(z) = exp(clip(a0 + a1*dz_std, -6, 2)) via bounded L-BFGS-B. Pure function."""
    np, sp_stats, sp_opt, _ = _require_scientific_stack()
    # OLS initialization on 0.5*ln(r^2 + 1e-6)
    target_lns = 0.5 * np.log((res_pos ** 2) + 1e-6)
    z_var = float(np.dot(dz_std, dz_std))
    a1_0 = float(np.dot(dz_std, target_lns - np.mean(target_lns)) / z_var) if z_var > 1e-12 else 0.0
    a1_0 = max(-2.5, min(2.5, a1_0))
    a0_0 = max(-5.5, min(1.5, float(np.mean(target_lns))))

    def _nll_and_grad(params):
        a0, a1 = float(params[0]), float(params[1])
        lin = np.clip(a0 + a1 * dz_std, -6.0, 2.0)
        sig2 = np.exp(2.0 * lin)
        nll = float(np.mean(lin + 0.5 * (res_pos ** 2) / sig2))
        mask_active = ((a0 + a1 * dz_std) > -6.0) & ((a0 + a1 * dz_std) < 2.0)
        d_lin = np.where(mask_active, 1.0 - (res_pos ** 2) / sig2, 0.0) / float(res_pos.shape[0])
        g0 = float(np.sum(d_lin))
        g1 = float(np.sum(d_lin * dz_std))
        return nll, np.array([g0, g1], dtype=np.float64)

    opt = sp_opt.minimize(_nll_and_grad, x0=np.array([a0_0, a1_0]), jac=True, method="L-BFGS-B", bounds=[(-6.0, 2.0), (-3.0, 3.0)])
    if np.all(np.isfinite(opt.x)):
        return float(opt.x[0]), float(opt.x[1])
    return a0_0, a1_0


def _fit_scale_coupled_student_t_on_train(dz_std, res_pos):
    """Maximizes exact training Student-t log-likelihood over (log_df, a0, a1) with scale = exp(clip(a0 + a1*dz_std, -6, 2)) via L-BFGS-B. Pure function."""
    np, sp_stats, sp_opt, _ = _require_scientific_stack()
    a0_init, a1_init = _fit_scale_coupled_normal_on_train(dz_std, res_pos)

    def _nll(params):
        log_df, a0, a1 = float(params[0]), float(params[1]), float(params[2])
        df = math.exp(log_df)
        scale = np.exp(np.clip(a0 + a1 * dz_std, -6.0, 2.0))
        val = -float(np.mean(sp_stats.t.logpdf(res_pos, df=df, loc=0.0, scale=scale)))
        return val if math.isfinite(val) else 1e12

    best_x = None
    best_fun = 1e18
    for df0 in (5.0, 12.0):
        x0 = np.array([math.log(df0), a0_init, a1_init], dtype=np.float64)
        opt = sp_opt.minimize(
            _nll,
            x0=x0,
            method="L-BFGS-B",
            bounds=[(math.log(2.1), math.log(200.0)), (-6.0, 2.0), (-3.0, 3.0)],
        )
        if math.isfinite(opt.fun) and opt.fun < best_fun and np.all(np.isfinite(opt.x)):
            best_fun = float(opt.fun)
            best_x = opt.x
    if best_x is None:
        return 6.0, a0_init, a1_init
    return math.exp(float(best_x[0])), float(best_x[1]), float(best_x[2])


def _fit_joint_mw_model_fold(X_tr, m_tr, w_tr, model_id):
    """Fits one of five proper joint (m, w) models strictly on training-fold rows. Pure function."""
    np, sp_stats, _, _ = _require_scientific_stack()
    n = int(m_tr.shape[0])
    pos = w_tr > 0.0
    n_pos = int(np.sum(pos))
    n_zero = n - n_pos
    p0_hat = (n_zero + 0.5) / (n + 1.0)
    z_pos_tr = np.log(w_tr[pos])

    # Shared p(w | X) = Hurdle-LogNormal
    mu_xw, sd_xw, beta_z = _fit_ols_vector(X_tr[pos], z_pos_tr)
    pred_z_tr = _predict_ols_vector(X_tr[pos], mu_xw, sd_xw, beta_z)
    var_z = max(float(np.mean((z_pos_tr - pred_z_tr) ** 2)), DEFAULT_VAR_FLOOR)

    # Marginal m | X fit on all training rows
    mu_xm, sd_xm, beta_m = _fit_ols_vector(X_tr, m_tr)
    pred_m_tr_all = _predict_ols_vector(X_tr, mu_xm, sd_xm, beta_m)
    res_m_all = m_tr - pred_m_tr_all
    var_m_marg = max(float(np.mean(res_m_all * res_m_all)), DEFAULT_VAR_FLOOR)

    model = {
        "model_id": model_id,
        "p0_hat": p0_hat,
        "mu_xw": mu_xw,
        "sd_xw": sd_xw,
        "beta_z": beta_z,
        "var_z": var_z,
        "mu_xm": mu_xm,
        "sd_xm": sd_xm,
        "beta_m": beta_m,
        "var_m_marg": var_m_marg,
    }

    if model_id == "indep_normal_hurdle_ln":
        return model

    if model_id == "indep_student_t_hurdle_ln":
        df_m, loc_m, sc_m = _fit_student_t_residuals_clamped(res_m_all)
        model.update({"df_m": df_m, "loc_m": loc_m, "scale_m": sc_m})
        return model

    # Coupled conditional models fit p(m | w>0, X) strictly on positive training rows (marginal fallback on w==0)
    pred_m_pos = _predict_ols_vector(X_tr[pos], mu_xm, sd_xm, beta_m)
    res_m_pos = m_tr[pos] - pred_m_pos
    dz_pos = z_pos_tr - pred_z_tr
    denom_dz = float(np.dot(dz_pos, dz_pos))
    gamma = float(np.dot(dz_pos, res_m_pos) / denom_dz) if denom_dz > 1e-12 else 0.0
    res_after_lin = res_m_pos - gamma * dz_pos
    model["gamma"] = gamma

    if model_id == "linear_corr_normal_hurdle_ln":
        model["var_m_cond"] = max(float(np.mean(res_after_lin * res_after_lin)), DEFAULT_VAR_FLOOR)
        return model

    z_mean_tr = float(np.mean(z_pos_tr))
    z_sd_tr = max(float(np.std(z_pos_tr)), 1e-6)
    dz_std_tr = (z_pos_tr - z_mean_tr) / z_sd_tr
    model["z_mean_tr"] = z_mean_tr
    model["z_sd_tr"] = z_sd_tr

    if model_id == "scale_coupled_normal_hurdle_ln":
        a0, a1 = _fit_scale_coupled_normal_on_train(dz_std_tr, res_after_lin)
        model.update({"a0": a0, "a1": a1})
        return model

    if model_id == "scale_coupled_student_t_hurdle_ln":
        # Marginal Student-t fallback for rare w==0 rows
        df_m, loc_m, sc_m = _fit_student_t_residuals_clamped(res_m_all)
        df_c, a0, a1 = _fit_scale_coupled_student_t_on_train(dz_std_tr, res_after_lin)
        model.update({"df_m": df_m, "loc_m": loc_m, "scale_m": sc_m, "df_cond": df_c, "a0": a0, "a1": a1})
        return model

    raise ValueError(f"Unknown joint model_id: {model_id!r}")


def _score_joint_mw_model_fold(model, X_te, m_te, w_te):
    """Scores held-out (m_te, w_te) under one of the 5 proper joint densities and computes m-given-w PIT values. Pure function."""
    np, sp_stats, _, _ = _require_scientific_stack()
    n = int(m_te.shape[0])
    pos = w_te > 0.0
    p0 = float(model["p0_hat"])

    # Marginal w score (Hurdle-LogNormal)
    pred_z = _predict_ols_vector(X_te, model["mu_xw"], model["sd_xw"], model["beta_z"])
    var_z = float(model["var_z"])
    w_log10 = np.full(n, math.log10(p0), dtype=np.float64)
    if np.any(pos):
        z_obs = np.log(w_te[pos])
        w_log10[pos] = math.log10(1.0 - p0) + (-z_obs - 0.5 * math.log(2.0 * math.pi * var_z) - 0.5 * ((z_obs - pred_z[pos]) ** 2) / var_z) / LN10

    pred_m = _predict_ols_vector(X_te, model["mu_xm"], model["sd_xm"], model["beta_m"])
    model_id = model["model_id"]

    if model_id == "indep_normal_hurdle_ln":
        sd_m = math.sqrt(float(model["var_m_marg"]))
        m_log10 = sp_stats.norm.logpdf(m_te, loc=pred_m, scale=sd_m) / LN10
        pit_m = sp_stats.norm.cdf(m_te, loc=pred_m, scale=sd_m)
    elif model_id == "indep_student_t_hurdle_ln":
        loc_v = pred_m + float(model["loc_m"])
        m_log10 = sp_stats.t.logpdf(m_te, df=float(model["df_m"]), loc=loc_v, scale=float(model["scale_m"])) / LN10
        pit_m = sp_stats.t.cdf(m_te, df=float(model["df_m"]), loc=loc_v, scale=float(model["scale_m"]))
        pred_m = loc_v
    elif model_id == "linear_corr_normal_hurdle_ln":
        sd_marg = math.sqrt(float(model["var_m_marg"]))
        sd_cond = math.sqrt(float(model["var_m_cond"]))
        m_log10 = sp_stats.norm.logpdf(m_te, loc=pred_m, scale=sd_marg) / LN10
        pit_m = sp_stats.norm.cdf(m_te, loc=pred_m, scale=sd_marg)
        if np.any(pos):
            z_obs = np.log(w_te[pos])
            loc_pos = pred_m[pos] + float(model["gamma"]) * (z_obs - pred_z[pos])
            m_log10[pos] = sp_stats.norm.logpdf(m_te[pos], loc=loc_pos, scale=sd_cond) / LN10
            pit_m[pos] = sp_stats.norm.cdf(m_te[pos], loc=loc_pos, scale=sd_cond)
    elif model_id == "scale_coupled_normal_hurdle_ln":
        sd_marg = math.sqrt(float(model["var_m_marg"]))
        m_log10 = sp_stats.norm.logpdf(m_te, loc=pred_m, scale=sd_marg) / LN10
        pit_m = sp_stats.norm.cdf(m_te, loc=pred_m, scale=sd_marg)
        if np.any(pos):
            z_obs = np.log(w_te[pos])
            loc_pos = pred_m[pos] + float(model["gamma"]) * (z_obs - pred_z[pos])
            dz_std = (z_obs - float(model["z_mean_tr"])) / float(model["z_sd_tr"])
            sc_pos = np.exp(np.clip(float(model["a0"]) + float(model["a1"]) * dz_std, -6.0, 2.0))
            m_log10[pos] = sp_stats.norm.logpdf(m_te[pos], loc=loc_pos, scale=sc_pos) / LN10
            pit_m[pos] = sp_stats.norm.cdf(m_te[pos], loc=loc_pos, scale=sc_pos)
    elif model_id == "scale_coupled_student_t_hurdle_ln":
        loc_marg = pred_m + float(model["loc_m"])
        m_log10 = sp_stats.t.logpdf(m_te, df=float(model["df_m"]), loc=loc_marg, scale=float(model["scale_m"])) / LN10
        pit_m = sp_stats.t.cdf(m_te, df=float(model["df_m"]), loc=loc_marg, scale=float(model["scale_m"]))
        if np.any(pos):
            z_obs = np.log(w_te[pos])
            loc_pos = pred_m[pos] + float(model["gamma"]) * (z_obs - pred_z[pos])
            dz_std = (z_obs - float(model["z_mean_tr"])) / float(model["z_sd_tr"])
            sc_pos = np.exp(np.clip(float(model["a0"]) + float(model["a1"]) * dz_std, -6.0, 2.0))
            df_c = float(model["df_cond"])
            m_log10[pos] = sp_stats.t.logpdf(m_te[pos], df=df_c, loc=loc_pos, scale=sc_pos) / LN10
            pit_m[pos] = sp_stats.t.cdf(m_te[pos], df=df_c, loc=loc_pos, scale=sc_pos)
    else:
        raise ValueError(f"Unknown joint model_id: {model_id!r}")

    return {
        "joint_log10": m_log10 + w_log10,
        "m_given_w_log10": m_log10,
        "w_log10": w_log10,
        "pit_m": pit_m,
        "pred_m": pred_m,
    }


def benchmark_joint_mw_dependence(t2_rows, entity_master_rows):
    """Suite 2B: Quantifies residual (m, w) dependence given X, benchmarks 5 proper joint p(m, w | X) densities on Score and regime-stratified calibration, and compares screening gains under independent vs scale-coupled models. Pure function."""
    np, sp_stats, _, _ = _require_scientific_stack()
    model_ids = (
        "indep_normal_hurdle_ln",
        "indep_student_t_hurdle_ln",
        "linear_corr_normal_hurdle_ln",
        "scale_coupled_normal_hurdle_ln",
        "scale_coupled_student_t_hurdle_ln",
    )

    # 1. Residual dependence diagnostics across conditioning sets on positive w > 0 rows
    dep_specs = (
        ("unconditional", (), "entry", "primary"),
        ("conditional_lag1_w_gap", ("lag1_w_gap",), "entry", "primary"),
        ("conditional_shares_payouts_alt_rank", CANDIDATE_SPEC_BY_ID["shares_payouts"]["columns"], "company", "alternate"),
    )
    residual_dependence = []
    for lbl, cols, lvl, mode in dep_specs:
        if cols:
            k_idx, X_raw, _ = extract_family_dataset(t2_rows, cols, level=lvl, form_mode=mode, tier="tier2")
            if len(k_idx) < 20:
                continue
            sub = [t2_rows[i] for i in k_idx]
        else:
            sub = list(t2_rows)
            X_raw = np.zeros((len(sub), 0), dtype=np.float64)
        m_v = np.array([float(r["m_direction"]) for r in sub], dtype=np.float64)
        w_v = np.array([float(r["w_gap"]) for r in sub], dtype=np.float64)
        pos = w_v > 0.0
        X_pos = X_raw[pos]
        z_pos = np.log(w_v[pos])
        m_pos = m_v[pos]
        mu_m, sd_m, bm = _fit_ols_vector(X_pos, m_pos)
        mu_z, sd_z, bz = _fit_ols_vector(X_pos, z_pos)
        em = m_pos - _predict_ols_vector(X_pos, mu_m, sd_m, bm)
        ez = z_pos - _predict_ols_vector(X_pos, mu_z, sd_z, bz)
        log_em2 = np.log((em ** 2) + 1e-8)
        c_log = float(np.corrcoef(log_em2, ez)[0, 1])
        residual_dependence.append({
            "conditioning": lbl,
            "n_pos_rows": int(np.sum(pos)),
            "pearson_em_ez": float(np.corrcoef(em, ez)[0, 1]),
            "spearman_em_ez": float(sp_stats.spearmanr(em, ez).statistic),
            "pearson_abs_em_ez": float(np.corrcoef(np.abs(em), ez)[0, 1]),
            "spearman_abs_em_ez": float(sp_stats.spearmanr(np.abs(em), ez).statistic),
            "pearson_ln_em2_ez": c_log,
            "r2_ln_em2_on_ez": c_log * c_log,
        })

    # 2. Proper joint density CV benchmarks (both unconditional & conditional on lag1_w_gap)
    idx_lag, X_lag, _ = extract_family_dataset(t2_rows, ("lag1_w_gap",), level="entry", form_mode="primary", tier="tier2")
    bench_configs = (
        ("unconditional_all_q1", t2_rows, np.zeros((len(t2_rows), 0), dtype=np.float64)),
        ("conditional_lag1_w_gap", [t2_rows[i] for i in idx_lag], X_lag),
    )

    density_benchmarks = {}
    for cfg_name, rows_c, X_c in bench_configs:
        m_v = np.array([float(r["m_direction"]) for r in rows_c], dtype=np.float64)
        w_v = np.array([float(r["w_gap"]) for r in rows_c], dtype=np.float64)
        eids = [r["entity_id"] for r in rows_c]
        dp = compute_realized_stratum_ipw_weights(sorted(set(eids)), entity_master_rows, side="train_company")["draw_prob_by_company"]
        folds_map = {
            "company_split": build_company_split_folds(rows_c),
            "purged_time_block": build_purged_time_block_folds(rows_c, tier="tier2", horizon_months=1),
        }
        cfg_out = {"n_rows": len(rows_c), "n_companies": len(set(eids)), "splits": {}}
        for split_name, folds in folds_map.items():
            fold_preds = {mid: [] for mid in model_ids}
            pits_all = {mid: [] for mid in model_ids}
            pits_regime = {mid: {"low_w": [], "mid_w": [], "high_w": []} for mid in model_ids}
            diag_params = {"a1_norm": [], "a1_t": [], "df_t": [], "gamma": []}

            for fld in folds:
                tr, te = fld["train_mask"], fld["test_mask"]
                te_idxs = np.flatnonzero(te)
                # Strict training-fold w>0 terciles for zero-leakage regime-stratified calibration
                w_tr_pos = w_v[tr & (w_v > 0.0)]
                q33_tr, q67_tr = np.quantile(w_tr_pos, [1.0 / 3.0, 2.0 / 3.0])
                w_te = w_v[te]
                reg_low = w_te <= float(q33_tr)
                reg_mid = (w_te > float(q33_tr)) & (w_te <= float(q67_tr))
                reg_high = w_te > float(q67_tr)

                for mid in model_ids:
                    mod = _fit_joint_mw_model_fold(X_c[tr], m_v[tr], w_v[tr], mid)
                    sc = _score_joint_mw_model_fold(mod, X_c[te], m_v[te], w_te)
                    fold_preds[mid].append({
                        "te_idxs": te_idxs,
                        "joint_log10": sc["joint_log10"],
                        "m_log10": sc["m_given_w_log10"],
                        "w_log10": sc["w_log10"],
                        "pred_m": sc["pred_m"],
                        "act_m": m_v[te],
                    })
                    pits_all[mid].append(sc["pit_m"])
                    pits_regime[mid]["low_w"].append(sc["pit_m"][reg_low])
                    pits_regime[mid]["mid_w"].append(sc["pit_m"][reg_mid])
                    pits_regime[mid]["high_w"].append(sc["pit_m"][reg_high])
                    if mid == "scale_coupled_normal_hurdle_ln":
                        diag_params["a1_norm"].append(mod["a1"])
                        diag_params["gamma"].append(mod["gamma"])
                    elif mid == "scale_coupled_student_t_hurdle_ln":
                        diag_params["a1_t"].append(mod["a1"])
                        diag_params["df_t"].append(mod["df_cond"])

            ref_agg, ref_co_means = _aggregate_cv_model_scores(fold_preds["indep_normal_hurdle_ln"], eids, dp)
            ref_folds = ref_agg["fold_ipw_scores"]
            split_models = {}
            for mid in model_ids:
                agg, _ = _aggregate_cv_model_scores(fold_preds[mid], eids, dp, ref_fold_ipw=ref_folds, ref_company_means=ref_co_means)
                agg["overall_m_calibration"] = compute_calibration_metrics(np.concatenate(pits_all[mid]))
                agg["regime_m_calibration"] = {
                    reg_k: compute_calibration_metrics(np.concatenate(pits_regime[mid][reg_k]))
                    for reg_k in ("low_w", "mid_w", "high_w")
                }
                if mid == "scale_coupled_normal_hurdle_ln":
                    agg["median_a1"] = float(np.median(diag_params["a1_norm"]))
                    agg["median_gamma"] = float(np.median(diag_params["gamma"]))
                elif mid == "scale_coupled_student_t_hurdle_ln":
                    agg["median_a1"] = float(np.median(diag_params["a1_t"]))
                    agg["median_df_cond"] = float(np.median(diag_params["df_t"]))
                split_models[mid] = agg
            cfg_out["splits"][split_name] = split_models
        density_benchmarks[cfg_name] = cfg_out

    # 3. Screening-gain stability across representative families (indep_normal vs scale_coupled_student_t, Purged Time-Block CV)
    screening_comparison = []
    for fam_label, cols, lvl, mode in SCREENING_BENCHMARK_FAMILIES:
        k_idx, X_f, _ = extract_family_dataset(t2_rows, cols, level=lvl, form_mode=mode, tier="tier2")
        if len(k_idx) < 20:
            continue
        sub = [t2_rows[i] for i in k_idx]
        eids = [r["entity_id"] for r in sub]
        dp = compute_realized_stratum_ipw_weights(sorted(set(eids)), entity_master_rows, side="train_company")["draw_prob_by_company"]
        m_v = np.array([float(r["m_direction"]) for r in sub], dtype=np.float64)
        w_v = np.array([float(r["w_gap"]) for r in sub], dtype=np.float64)
        folds = build_purged_time_block_folds(sub, tier="tier2", horizon_months=1)
        X_empty = np.zeros((len(sub), 0), dtype=np.float64)
        fam_res = {"family": fam_label, "n_rows": len(sub), "n_companies": len(set(eids)), "models": {}}

        for mid in ("indep_normal_hurdle_ln", "scale_coupled_student_t_hurdle_ln"):
            base_fp = []
            cand_fp = []
            for fld in folds:
                tr, te = fld["train_mask"], fld["test_mask"]
                te_idxs = np.flatnonzero(te)
                mb = _fit_joint_mw_model_fold(X_empty[tr], m_v[tr], w_v[tr], mid)
                mc = _fit_joint_mw_model_fold(X_f[tr], m_v[tr], w_v[tr], mid)
                sb = _score_joint_mw_model_fold(mb, X_empty[te], m_v[te], w_v[te])
                sc = _score_joint_mw_model_fold(mc, X_f[te], m_v[te], w_v[te])
                base_fp.append({"te_idxs": te_idxs, "joint_log10": sb["joint_log10"], "m_log10": sb["m_given_w_log10"], "w_log10": sb["w_log10"]})
                cand_fp.append({"te_idxs": te_idxs, "joint_log10": sc["joint_log10"], "m_log10": sc["m_given_w_log10"], "w_log10": sc["w_log10"]})
            b_agg, b_co = _aggregate_cv_model_scores(base_fp, eids, dp)
            c_agg, _ = _aggregate_cv_model_scores(cand_fp, eids, dp, ref_fold_ipw=b_agg["fold_ipw_scores"], ref_company_means=b_co)
            fam_res["models"][mid] = {
                "gain_joint_ipw": c_agg["ipw_joint_score"] - b_agg["ipw_joint_score"],
                "gain_m_given_w_ipw": c_agg["ipw_m_score"] - b_agg["ipw_m_score"],
                "gain_w_ipw": c_agg["ipw_w_score"] - b_agg["ipw_w_score"],
                "paired_se_company": c_agg["paired_se_company"],
                "se_fold_block": c_agg["se_fold_block"],
            }
        screening_comparison.append(fam_res)

    return {
        "residual_dependence": residual_dependence,
        "joint_density_benchmarks": density_benchmarks,
        "screening_gain_stability": screening_comparison,
    }


def _fit_and_score_w_family(w_tr, w_te, dist_id):
    """Fits one of 7 w >= 0 distributions strictly on training data and evaluates log10 density on all w_te and PIT on w_te > 0. Pure function."""
    np, sp_stats, _, _ = _require_scientific_stack()
    n_tr = int(w_tr.shape[0])
    pos_tr = w_tr > 0.0
    pos_te = w_te > 0.0
    n_pos_tr = int(np.sum(pos_tr))
    n_zero_tr = n_tr - n_pos_tr
    p0 = (n_zero_tr + 0.5) / (n_tr + 1.0)
    w_pos_tr = w_tr[pos_tr]
    z_pos_tr = np.log(w_pos_tr)

    ll_all = np.zeros(int(w_te.shape[0]), dtype=np.float64)
    pit_pos = np.empty(int(np.sum(pos_te)), dtype=np.float64)
    w_pos_te = w_te[pos_te]

    if dist_id == "hurdle_lognormal":
        mu_z = float(np.mean(z_pos_tr))
        sd_z = max(math.sqrt(max(float(np.mean((z_pos_tr - mu_z) ** 2)), DEFAULT_VAR_FLOOR)), 1e-6)
        ll_all[~pos_te] = math.log10(p0)
        if np.any(pos_te):
            z_obs = np.log(w_pos_te)
            ll_all[pos_te] = math.log10(1.0 - p0) + (-z_obs + sp_stats.norm.logpdf(z_obs, loc=mu_z, scale=sd_z)) / LN10
            pit_pos = sp_stats.norm.cdf(z_obs, loc=mu_z, scale=sd_z)
        return ll_all, pit_pos, p0

    if dist_id == "hurdle_log_student_t":
        df_z, loc_z, sc_z = _fit_student_t_residuals_clamped(z_pos_tr)
        ll_all[~pos_te] = math.log10(p0)
        if np.any(pos_te):
            z_obs = np.log(w_pos_te)
            ll_all[pos_te] = math.log10(1.0 - p0) + (-z_obs + sp_stats.t.logpdf(z_obs, df=df_z, loc=loc_z, scale=sc_z)) / LN10
            pit_pos = sp_stats.t.cdf(z_obs, df=df_z, loc=loc_z, scale=sc_z)
        return ll_all, pit_pos, p0

    if dist_id == "hurdle_gamma":
        a_g, _, sc_g = sp_stats.gamma.fit(w_pos_tr, floc=0.0)
        a_g = max(1e-3, float(a_g))
        sc_g = max(1e-6, float(sc_g))
        ll_all[~pos_te] = math.log10(p0)
        if np.any(pos_te):
            ll_all[pos_te] = math.log10(1.0 - p0) + sp_stats.gamma.logpdf(w_pos_te, a=a_g, loc=0.0, scale=sc_g) / LN10
            pit_pos = sp_stats.gamma.cdf(w_pos_te, a=a_g, loc=0.0, scale=sc_g)
        return ll_all, pit_pos, p0

    if dist_id == "hurdle_weibull":
        c_w, _, sc_w = sp_stats.weibull_min.fit(w_pos_tr, floc=0.0)
        c_w = max(1e-3, float(c_w))
        sc_w = max(1e-6, float(sc_w))
        ll_all[~pos_te] = math.log10(p0)
        if np.any(pos_te):
            ll_all[pos_te] = math.log10(1.0 - p0) + sp_stats.weibull_min.logpdf(w_pos_te, c=c_w, loc=0.0, scale=sc_w) / LN10
            pit_pos = sp_stats.weibull_min.cdf(w_pos_te, c=c_w, loc=0.0, scale=sc_w)
        return ll_all, pit_pos, p0

    if dist_id.startswith("shifted_lognormal_c"):
        c_shift = 0.001 if dist_id.endswith("c0001") else 0.005
        zt_tr = np.log(w_tr + c_shift)
        mu_s = float(np.mean(zt_tr))
        sd_s = max(math.sqrt(max(float(np.mean((zt_tr - mu_s) ** 2)), DEFAULT_VAR_FLOOR)), 1e-6)
        ln_c = math.log(c_shift)
        cdf_c = float(sp_stats.norm.cdf(ln_c, loc=mu_s, scale=sd_s))
        sf_c = max(1e-15, float(sp_stats.norm.sf(ln_c, loc=mu_s, scale=sd_s)))
        log_sf_c = math.log(sf_c)
        zt_te = np.log(w_te + c_shift)
        ll_all = (-zt_te + sp_stats.norm.logpdf(zt_te, loc=mu_s, scale=sd_s) - log_sf_c) / LN10
        if np.any(pos_te):
            raw_cdf = sp_stats.norm.cdf(np.log(w_pos_te + c_shift), loc=mu_s, scale=sd_s)
            pit_pos = np.clip((raw_cdf - cdf_c) / sf_c, 0.0, 1.0)
        return ll_all, pit_pos, None

    if dist_id == "half_normal":
        sig_hn = max(math.sqrt(float(np.mean(w_tr * w_tr))), 1e-6)
        ll_all = sp_stats.halfnorm.logpdf(w_te, loc=0.0, scale=sig_hn) / LN10
        if np.any(pos_te):
            pit_pos = sp_stats.halfnorm.cdf(w_pos_te, loc=0.0, scale=sig_hn)
        return ll_all, pit_pos, None

    raise ValueError(f"Unknown w distribution id: {dist_id!r}")


def benchmark_w_distributions_and_skew(t2_rows, entity_master_rows):
    """Suite 2C (also satisfying DEF-14): Benchmarks 7 w >= 0 distributions on clean IPW Score, calibration on w > 0, and exact like-for-like +5%-zero-injection skew shift across Company-Split and Purged Time-Block CV. Pure function."""
    np, _, _, _ = _require_scientific_stack()
    dist_ids = (
        "hurdle_lognormal",
        "hurdle_log_student_t",
        "hurdle_gamma",
        "hurdle_weibull",
        "shifted_lognormal_c0001",
        "shifted_lognormal_c0005",
        "half_normal",
    )
    w_arr = np.array([float(r["w_gap"]) for r in t2_rows], dtype=np.float64)
    eids = [r["entity_id"] for r in t2_rows]
    dp = compute_realized_stratum_ipw_weights(sorted(set(eids)), entity_master_rows, side="train_company")["draw_prob_by_company"]
    n_zero_obs = int(np.sum(w_arr == 0.0))
    n_tot = len(w_arr)

    # Exact analytical hurdle adjustment formula check on observed counts + 5% injected zeros
    n_inj_total = int(round(0.05 * n_tot))
    p0_before = (n_zero_obs + 0.5) / (n_tot + 1.0)
    p0_after = (n_zero_obs + n_inj_total + 0.5) / (n_tot + n_inj_total + 1.0)
    analytical_delta = math.log10(1.0 - p0_after) - math.log10(1.0 - p0_before)

    folds_map = {
        "company_split": build_company_split_folds(t2_rows),
        "purged_time_block": build_purged_time_block_folds(t2_rows, tier="tier2", horizon_months=1),
    }

    splits_out = {}
    for split_name, folds in folds_map.items():
        clean_all_fp = {d: [] for d in dist_ids}
        clean_pos_fp = {d: [] for d in dist_ids}
        inj_pos_fp = {d: [] for d in dist_ids}
        pits_pos = {d: [] for d in dist_ids}

        for fld in folds:
            tr, te = fld["train_mask"], fld["test_mask"]
            te_idxs = np.flatnonzero(te)
            te_pos_global = te_idxs[w_arr[te] > 0.0]
            w_tr = w_arr[tr]
            w_tr_inj = np.concatenate([w_tr, np.zeros(int(round(0.05 * len(w_tr))), dtype=np.float64)])
            w_te = w_arr[te]
            te_pos_local = w_te > 0.0

            for d_id in dist_ids:
                ll_c, pit_c, _ = _fit_and_score_w_family(w_tr, w_te, d_id)
                ll_i, _, _ = _fit_and_score_w_family(w_tr_inj, w_te, d_id)
                clean_all_fp[d_id].append({"te_idxs": te_idxs, "joint_log10": ll_c, "m_log10": np.zeros_like(ll_c), "w_log10": ll_c})
                clean_pos_fp[d_id].append({"te_idxs": te_pos_global, "joint_log10": ll_c[te_pos_local], "m_log10": np.zeros(len(te_pos_global)), "w_log10": ll_c[te_pos_local]})
                inj_pos_fp[d_id].append({"te_idxs": te_pos_global, "joint_log10": ll_i[te_pos_local], "m_log10": np.zeros(len(te_pos_global)), "w_log10": ll_i[te_pos_local]})
                pits_pos[d_id].append(pit_c)

        ref_all, ref_co_all = _aggregate_cv_model_scores(clean_all_fp["hurdle_lognormal"], eids, dp)
        ref_pos, ref_co_pos = _aggregate_cv_model_scores(clean_pos_fp["hurdle_lognormal"], eids, dp)
        split_res = {}
        for d_id in dist_ids:
            a_clean, _ = _aggregate_cv_model_scores(clean_all_fp[d_id], eids, dp, ref_fold_ipw=ref_all["fold_ipw_scores"], ref_company_means=ref_co_all)
            p_clean, _ = _aggregate_cv_model_scores(clean_pos_fp[d_id], eids, dp, ref_fold_ipw=ref_pos["fold_ipw_scores"], ref_company_means=ref_co_pos)
            p_inj, _ = _aggregate_cv_model_scores(inj_pos_fp[d_id], eids, dp, ref_fold_ipw=ref_pos["fold_ipw_scores"], ref_company_means=ref_co_pos)
            split_res[d_id] = {
                "clean_all_ipw_w_score": a_clean["ipw_joint_score"],
                "diff_vs_hurdle_lognormal_all": a_clean["paired_diff_vs_ref"],
                "se_co_vs_hurdle_lognormal": a_clean["paired_se_company"],
                "se_fold_vs_hurdle_lognormal": a_clean["se_fold_block"],
                "clean_pos_w_ipw_score": p_clean["ipw_joint_score"],
                "injected_5pct_zeros_pos_w_ipw_score": p_inj["ipw_joint_score"],
                "like_for_like_shift_on_pos_w": p_inj["ipw_joint_score"] - p_clean["ipw_joint_score"],
                "calibration_on_pos_w": compute_calibration_metrics(np.concatenate(pits_pos[d_id])),
            }
        splits_out[split_name] = split_res

    return {
        "n_rows": n_tot,
        "n_zero_w_rows": n_zero_obs,
        "analytical_5pct_zero_delta_log10_1mp0": analytical_delta,
        "splits": splits_out,
    }


def run_simulated_null_calibration_check(*, master_seed="20261211", n_worlds=100, n_placebo=200, n_companies=40, n_months=60):
    """Suite 2D (DEF-14): Runs `n_worlds` completely independent SIMULATED AR(1) null worlds through the exact two-step placebo test and checks empirical 5% and 10% false-positive rates with 95% Wilson intervals. Pure function."""
    np, _, _, _ = _require_scientific_stack()
    n_w = int(n_worlds)
    n_p = int(n_placebo)
    if n_w < 1 or n_w > MAX_MC_WORLDS:
        raise ValueError(f"n_worlds must lie in [1, {MAX_MC_WORLDS}], got {n_w}")

    seed_int = derive_stream_seed_int(str(master_seed), "calibration_diagnostics_null_worlds_v1")
    rng = np.random.default_rng(seed_int)

    n_co = int(n_companies)
    T = int(n_months)
    N = n_co * T
    entity_ids = []
    eco_ids = []
    month_keys = []
    rows_meta = []
    for c_i in range(n_co):
        cid = f"SIM_CO_{c_i:03d}"
        for t in range(T):
            yr = 2010 + (t // 12)
            mo = (t % 12) + 1
            ym = f"{yr:04d}-{mo:02d}"
            entity_ids.append(cid)
            eco_ids.append("SIM_US")
            month_keys.append(ym)
            rows_meta.append({"buy_month": ym, "sell_month": add_months(ym, 1), "month": ym})

    uniq_cos = sorted(set(entity_ids))
    co_to_idx = {c: i for i, c in enumerate(uniq_cos)}
    company_idx = np.array([co_to_idx[c] for c in entity_ids], dtype=np.int64)
    dp = {c: 1.0 for c in uniq_cos}
    comp_weights_norm = np.full(len(uniq_cos), 1.0 / len(uniq_cos), dtype=np.float64)
    folds = build_purged_time_block_folds(rows_meta, tier="tier2", horizon_months=1)
    X_empty = np.zeros((N, 0), dtype=np.float64)

    rho = 0.90
    inn_sd = math.sqrt(1.0 - rho * rho)
    p_values = []
    exceedance_list = []

    for w_i in range(n_w):
        # Null targets completely independent of macro predictors
        m_arr = rng.normal(0.0, 0.09, size=N)
        w_arr = np.exp(rng.normal(-2.0, 0.50, size=N))
        # Generate persistent 2-col AR(1) macro matrix shared across companies per month
        mac = np.zeros((T, 2), dtype=np.float64)
        mac[0] = rng.normal(0.0, 1.0, size=2)
        for t in range(1, T):
            mac[t] = rho * mac[t - 1] + inn_sd * rng.normal(0.0, 1.0, size=2)
        X_world = np.tile(mac, (n_co, 1))

        ev_base = evaluate_cv_model_pair(X_empty, m_arr, w_arr, entity_ids, folds, dp)
        ev_cand = evaluate_cv_model_pair(X_world, m_arr, w_arr, entity_ids, folds, dp)
        real_gain = ev_cand["gain_ipw"]

        ar1_params = fit_economy_ar1_params(X_world, eco_ids, month_keys)
        p_rng = np.random.default_rng(derive_stream_seed_int(f"{master_seed}_w{w_i}", "sim_null_ar1_placebo"))
        X_pl_chunk, _ = generate_economy_ar1_placebo_chunk(ar1_params, eco_ids, month_keys, p_rng, n_p)
        g_pl = evaluate_cv_gain_batched_placebos(
            X_pl_chunk, m_arr, w_arr, company_idx, len(uniq_cos), comp_weights_norm, folds, ev_base["cand_ipw_score"]
        )
        b_cnt = int(np.sum(g_pl >= real_gain))
        exceedance_list.append(b_cnt)
        p_values.append((b_cnt + 1.0) / (n_p + 1.0))

    p_arr = np.array(p_values, dtype=np.float64)
    rej05 = int(np.sum(p_arr <= 0.05))
    rej10 = int(np.sum(p_arr <= 0.10))
    w05_lo, w05_hi = _wilson_ci_95(rej05, n_w)
    w10_lo, w10_hi = _wilson_ci_95(rej10, n_w)
    return {
        "data_origin": "SIMULATED",
        "n_worlds": n_w,
        "n_placebo_per_world": n_p,
        "n_companies_per_world": n_co,
        "n_months_per_world": T,
        "ar1_rho": rho,
        "rejections_at_05": rej05,
        "empirical_fpr_at_05": rej05 / n_w,
        "wilson_95ci_fpr_05": [w05_lo, w05_hi],
        "rejections_at_10": rej10,
        "empirical_fpr_at_10": rej10 / n_w,
        "wilson_95ci_fpr_10": [w10_lo, w10_hi],
        "mean_p_value": float(np.mean(p_arr)),
        "sd_p_value": float(np.std(p_arr)),
        "nominal_05_inside_95ci": bool(w05_lo <= 0.05 <= w05_hi),
        "nominal_10_inside_95ci": bool(w10_lo <= 0.10 <= w10_hi),
    }


def _run_intra_training_mlp_scope(scope_rows, entity_master_rows, em_161, *, mlp_cols, master_seed, scope_tag):
    """Runs bounded small-linear & small-MLP intra-training benchmarks comparing Normal(m) vs Option 2A Student-t(m) across dual CV splits and S05=211 vs 161. Pure given inputs."""
    np, sp_stats, _, MLPRegressor = _require_scientific_stack()
    k_idx, X_mlp, _ = extract_family_dataset(scope_rows, mlp_cols, level="company", form_mode="primary", tier="tier2")
    sub = [scope_rows[i] for i in k_idx]
    if len(sub) < 40:
        return {"status": "insufficient_rows", "n_rows": len(sub)}
    m_vec = np.array([float(r["m_direction"]) for r in sub], dtype=np.float64)
    w_vec = np.array([float(r["w_gap"]) for r in sub], dtype=np.float64)
    eids = [r["entity_id"] for r in sub]
    sids = np.array([r["sampling_stratum_id"] for r in sub])
    is_s05 = np.array([sid.startswith("S05_rest") for sid in sids], dtype=bool)
    uniq_cos = sorted(set(eids))
    dp_211 = compute_realized_stratum_ipw_weights(uniq_cos, entity_master_rows, side="train_company")["draw_prob_by_company"]
    dp_161 = compute_realized_stratum_ipw_weights(uniq_cos, em_161, side="train_company")["draw_prob_by_company"]
    seed_mlp = derive_stream_seed_int(str(master_seed), f"s05_expanded_mlp_v2|{scope_tag}") % (2 ** 31 - 1)

    model_specs = (
        ("intercept_baseline_normal", "linear", 0, 1e-4, False, "normal", "in"),
        ("intercept_baseline_student_t", "linear", 0, 1e-4, False, "student_t", "in"),
        ("ridge_linear_10_normal", "linear", None, 10.0, True, "normal", "in"),
        ("ridge_linear_10_student_t", "linear", None, 10.0, True, "student_t", "in"),
        ("small_mlp_16_normal_train_sigma", "mlp", 16, 0.1, True, "normal", "in"),
        ("small_mlp_16_normal_val_sigma", "mlp", 16, 0.1, True, "normal", "val"),
        ("small_mlp_16_student_t_val_scale", "mlp", 16, 0.1, True, "student_t", "val"),
        ("small_mlp_8_reg1_student_t_val_scale", "mlp", 8, 1.0, True, "student_t", "val"),
    )
    model_ids = tuple(s[0] for s in model_specs)
    splits_out = {}

    for split_name, folds in (
        ("company_split", build_company_split_folds(sub)),
        ("purged_time_block", build_purged_time_block_folds(sub, tier="tier2", horizon_months=1)),
    ):
        fold_preds = {mid: [] for mid in model_ids}
        pits_all = {mid: [] for mid in model_ids}
        pits_s05 = {mid: [] for mid in model_ids}
        pits_act = {mid: [] for mid in model_ids}
        scores_s05 = {mid: [] for mid in model_ids}
        scores_act = {mid: [] for mid in model_ids}

        for fld_i, fld in enumerate(folds):
            tr, te = fld["train_mask"], fld["test_mask"]
            te_idxs = np.flatnonzero(te)
            tr_idxs = np.flatnonzero(tr)
            X_tr_raw, m_tr, w_tr = X_mlp[tr], m_vec[tr], w_vec[tr]
            X_te_raw, m_te, w_te = X_mlp[te], m_vec[te], w_vec[te]
            te_s05 = is_s05[te]
            pos_te = w_te > 0.0

            inner_tr_mask, inner_val_mask = _build_inner_cal_mask(split_name, tr_idxs, eids, rows_sub=sub, w_tr=w_tr)

            mu_x = X_tr_raw.mean(axis=0)
            sd_x = np.where(X_tr_raw.std(axis=0) < 1e-12, 1.0, X_tr_raw.std(axis=0))
            Z_tr = (X_tr_raw - mu_x[None, :]) / sd_x[None, :]
            Z_te = (X_te_raw - mu_x[None, :]) / sd_x[None, :]

            for mid, kind, width, reg_val, use_x, m_dist, cal_mode in model_specs:
                if kind == "linear":
                    X_in_tr = X_tr_raw if use_x else np.zeros((len(m_tr), 0), dtype=np.float64)
                    X_in_te = X_te_raw if use_x else np.zeros((len(m_te), 0), dtype=np.float64)
                    mod = fit_hurdle_lognormal_joint(X_in_tr, m_tr, w_tr, ridge_lambda=reg_val)
                    pm_tr = _predict_ols_vector(X_in_tr, mod["mu_x"], mod["sd_x"], mod["beta_m"])
                    pm_te = _predict_ols_vector(X_in_te, mod["mu_x"], mod["sd_x"], mod["beta_m"])
                    pz_te = _predict_ols_vector(X_in_te, mod["mu_x"], mod["sd_x"], mod["beta_z"])
                    res_cal = m_tr - pm_tr
                    loc_n = 0.0
                    sd_m = math.sqrt(float(mod["var_m"]))
                    sd_z = math.sqrt(float(mod["var_z"]))
                    p0 = float(mod["p0_hat"])
                else:
                    hidden = (min(int(width), MAX_MLP_HIDDEN),)
                    if cal_mode == "in":
                        Z_fit, m_fit, w_fit = Z_tr, m_tr, w_tr
                        Z_res, m_res, w_res = Z_tr, m_tr, w_tr
                    else:
                        Z_fit, m_fit, w_fit = Z_tr[inner_tr_mask], m_tr[inner_tr_mask], w_tr[inner_tr_mask]
                        Z_res, m_res, w_res = Z_tr[inner_val_mask], m_tr[inner_val_mask], w_tr[inner_val_mask]
                    pos_fit = w_fit > 0.0
                    pos_res = w_res > 0.0
                    p0 = (len(w_fit) - int(np.sum(pos_fit)) + 0.5) / (len(w_fit) + 1.0)
                    mlp_m = MLPRegressor(
                        hidden_layer_sizes=hidden, activation="relu", alpha=float(reg_val),
                        max_iter=MAX_MLP_ITER, early_stopping=True, validation_fraction=0.15,
                        random_state=int(seed_mlp + width * 10 + fld_i),
                    )
                    mlp_z = MLPRegressor(
                        hidden_layer_sizes=hidden, activation="relu", alpha=float(reg_val),
                        max_iter=MAX_MLP_ITER, early_stopping=True, validation_fraction=0.15,
                        random_state=int(seed_mlp + 500 + width * 10 + fld_i),
                    )
                    mlp_m.fit(Z_fit, m_fit)
                    mlp_z.fit(Z_fit[pos_fit], np.log(w_fit[pos_fit]))
                    res_cal = m_res - mlp_m.predict(Z_res)
                    loc_n = float(np.mean(res_cal)) if cal_mode == "val" else 0.0
                    sd_m = max(math.sqrt(max(float(np.mean((res_cal - loc_n) ** 2)), DEFAULT_VAR_FLOOR)), 1e-6)
                    if int(np.sum(pos_res)) >= 2:
                        z_cal = np.log(w_res[pos_res]) - mlp_z.predict(Z_res[pos_res])
                    else:
                        z_cal = np.log(w_fit[pos_fit]) - mlp_z.predict(Z_fit[pos_fit])
                    sd_z = max(math.sqrt(max(float(np.mean(z_cal ** 2)), DEFAULT_VAR_FLOOR)), 1e-6)
                    pm_te = mlp_m.predict(Z_te)
                    pz_te = mlp_z.predict(Z_te)

                if m_dist == "normal":
                    pred_m_eff = pm_te + loc_n
                    ll_m = sp_stats.norm.logpdf(m_te, loc=pred_m_eff, scale=sd_m) / LN10
                    pit_m = sp_stats.norm.cdf(m_te, loc=pred_m_eff, scale=sd_m)
                else:
                    df_t, loc_t, sc_t = _fit_student_t_residuals_clamped(res_cal)
                    pred_m_eff = pm_te + loc_t
                    ll_m = sp_stats.t.logpdf(m_te - pm_te, df=df_t, loc=loc_t, scale=sc_t) / LN10
                    pit_m = sp_stats.t.cdf(m_te - pm_te, df=df_t, loc=loc_t, scale=sc_t)

                ll_w = np.full(len(m_te), math.log10(p0), dtype=np.float64)
                if np.any(pos_te):
                    z_obs = np.log(w_te[pos_te])
                    ll_w[pos_te] = math.log10(1.0 - p0) + (-z_obs + sp_stats.norm.logpdf(z_obs, loc=pz_te[pos_te], scale=sd_z)) / LN10
                ll_j = ll_m + ll_w
                fold_preds[mid].append({"te_idxs": te_idxs, "joint_log10": ll_j, "m_log10": ll_m, "w_log10": ll_w, "pred_m": pred_m_eff, "act_m": m_te})
                pits_all[mid].append(pit_m)
                if np.any(te_s05):
                    pits_s05[mid].append(pit_m[te_s05])
                    scores_s05[mid].extend(ll_j[te_s05].tolist())
                pits_act[mid].append(pit_m[~te_s05])
                scores_act[mid].extend(ll_j[~te_s05].tolist())

        ref_211, ref_co_211 = _aggregate_cv_model_scores(fold_preds["intercept_baseline_normal"], eids, dp_211)
        ref_161, ref_co_161 = _aggregate_cv_model_scores(fold_preds["intercept_baseline_normal"], eids, dp_161)
        models_out = {}
        rank_211, rank_161 = [], []
        for mid in model_ids:
            a211, _ = _aggregate_cv_model_scores(fold_preds[mid], eids, dp_211, ref_fold_ipw=ref_211["fold_ipw_scores"], ref_company_means=ref_co_211)
            a161, _ = _aggregate_cv_model_scores(fold_preds[mid], eids, dp_161, ref_fold_ipw=ref_161["fold_ipw_scores"], ref_company_means=ref_co_161)
            rank_211.append((a211["ipw_joint_score"], mid))
            rank_161.append((a161["ipw_joint_score"], mid))
            cal_all = compute_calibration_metrics(np.concatenate(pits_all[mid]))
            cal_act = compute_calibration_metrics(np.concatenate(pits_act[mid]))
            cal_s05 = compute_calibration_metrics(np.concatenate(pits_s05[mid])) if pits_s05[mid] else {"status": "no_s05_rows"}
            models_out[mid] = {
                "ipw_joint_s05_211": a211["ipw_joint_score"],
                "gain_vs_normal_base_211": a211["paired_diff_vs_ref"],
                "ipw_joint_s05_161": a161["ipw_joint_score"],
                "gain_vs_normal_base_161": a161["paired_diff_vs_ref"],
                "m_rmse_pct_pts": a211.get("m_rmse_pct_pts"),
                "s05_delisted_mean_joint_score": (math.fsum(scores_s05[mid]) / len(scores_s05[mid])) if scores_s05[mid] else None,
                "active_mean_joint_score": math.fsum(scores_act[mid]) / len(scores_act[mid]),
                "calibration_all": cal_all,
                "calibration_s05_delisted": cal_s05,
                "calibration_active": cal_act,
            }
        order_211 = [m for _, m in sorted(rank_211, reverse=True)]
        order_161 = [m for _, m in sorted(rank_161, reverse=True)]
        splits_out[split_name] = {
            "models": models_out,
            "ranking_s05_211": order_211,
            "ranking_s05_161": order_161,
            "ranking_changed_by_161_vs_211": order_211 != order_161,
        }
    return {
        "n_rows": len(sub),
        "n_companies": len(uniq_cos),
        "n_s05_rows": int(np.sum(is_s05)),
        "features": list(mlp_cols),
        "splits": splits_out,
    }


def run_s05_weight_and_small_mlp_diagnostic(t2_rows, entity_master_rows, *, master_seed="20261211"):
    """Suite 3: Audits pre-coverage delistings across all 26 strata, quantifies IPW weight sensitivity under S05=211 vs S05=161, and benchmarks small linear models vs a bounded intra-training MLP on Taiwan open Q1 rows (testing S05 vs S02-S04 calibration and ranking stability). Pure function."""
    np, sp_stats, _, MLPRegressor = _require_scientific_stack()

    # 1. All-26-stratum pre-source-start delisting audit (no entity IDs emitted!)
    all_delist_audit = {}
    for row in entity_master_rows:
        if row.get("side") != "train_company":
            continue
        sid = row["sampling_stratum_id"]
        jx = row.get("jurisdiction_exchange", "")
        dl = str(row.get("delisting_date") or "").strip()
        rec = all_delist_audit.setdefault(sid, {"total_train": 0, "has_delisting_date": 0, "delisted_before_source_start": 0})
        rec["total_train"] += 1
        if dl:
            rec["has_delisting_date"] += 1
            if (jx == "TW" and dl < "2004-01-01") or (jx == "US" and dl < "1999-11-01"):
                rec["delisted_before_source_start"] += 1

    affected_strata = {sid: v for sid, v in sorted(all_delist_audit.items()) if v["delisted_before_source_start"] > 0}
    em_161 = [
        r for r in entity_master_rows
        if not (r.get("sampling_stratum_id", "").startswith("S05_rest") and r.get("side") == "train_company" and r.get("delisting_date", "") and r.get("delisting_date", "") < "2004-01-01")
    ]

    # 2. Observed Q1 h=1 TW per-stratum return/gap summary (S02..S05)
    tw_rows = [r for r in t2_rows if r.get("jurisdiction_exchange") == "TW"]
    tw_by_stratum = {}
    for r in tw_rows:
        tw_by_stratum.setdefault(r["sampling_stratum_id"], []).append(r)

    tw_stratum_stats = {}
    for sid in sorted(tw_by_stratum):
        s_rows = tw_by_stratum[sid]
        ms = np.array([float(r["m_direction"]) for r in s_rows], dtype=np.float64)
        ws = np.array([float(r["w_gap"]) for r in s_rows], dtype=np.float64)
        tw_stratum_stats[sid] = {
            "n_observed_companies": len({r["entity_id"] for r in s_rows}),
            "n_rows": len(s_rows),
            "pool_211_count": all_delist_audit[sid]["total_train"],
            "pool_feasible_count": all_delist_audit[sid]["total_train"] - all_delist_audit[sid]["delisted_before_source_start"],
            "mean_m": float(np.mean(ms)),
            "sd_m": float(np.std(ms)),
            "mean_w": float(np.mean(ws)),
            "sd_w": float(np.std(ws)),
        }

    # 3. IPW sensitivity of baseline & screening gains (S05=211 vs S05=161) on TW-only and All-Observed scopes
    ipw_family_sensitivity = {"tw_4_strata": [], "all_9_observed_strata": []}
    for scope_name, scope_rows in (("tw_4_strata", tw_rows), ("all_9_observed_strata", t2_rows)):
        for fam_label, cols, lvl, mode in SCREENING_BENCHMARK_FAMILIES:
            k_idx, X_f, _ = extract_family_dataset(scope_rows, cols, level=lvl, form_mode=mode, tier="tier2")
            if len(k_idx) < 20:
                continue
            sub = [scope_rows[i] for i in k_idx]
            eids = [r["entity_id"] for r in sub]
            m_v = np.array([float(r["m_direction"]) for r in sub], dtype=np.float64)
            w_v = np.array([float(r["w_gap"]) for r in sub], dtype=np.float64)
            folds = build_purged_time_block_folds(sub, tier="tier2", horizon_months=1)
            dp_211 = compute_realized_stratum_ipw_weights(sorted(set(eids)), entity_master_rows, side="train_company")["draw_prob_by_company"]
            dp_161 = compute_realized_stratum_ipw_weights(sorted(set(eids)), em_161, side="train_company")["draw_prob_by_company"]
            ev_211 = evaluate_cv_model_pair(X_f, m_v, w_v, eids, folds, dp_211)
            ev_161 = evaluate_cv_model_pair(X_f, m_v, w_v, eids, folds, dp_161)
            ipw_family_sensitivity[scope_name].append({
                "family": fam_label,
                "n_companies": ev_211["n_companies"],
                "n_rows": ev_211["n_entries_scored"],
                "gain_ipw_s05_211": ev_211["gain_ipw"],
                "gain_ipw_s05_161": ev_161["gain_ipw"],
                "diff_161_minus_211": ev_161["gain_ipw"] - ev_211["gain_ipw"],
                "base_ipw_s05_211": ev_211["base_ipw_score"],
                "base_ipw_s05_161": ev_161["base_ipw_score"],
            })

    # 4. Bounded intra-training small linear vs small MLP benchmark strictly on open Q1 TW rows
    mlp_cols = ("lag1_w_gap", "lag1_m_direction", "trailing_12m_div_yield", "imf_cpi_annual_pct", "imf_gov_debt_gdp", "bis_real_eer_broad")
    k_idx, X_mlp, _ = extract_family_dataset(tw_rows, mlp_cols, level="company", form_mode="primary", tier="tier2")
    sub_tw = [tw_rows[i] for i in k_idx]
    m_tw = np.array([float(r["m_direction"]) for r in sub_tw], dtype=np.float64)
    w_tw = np.array([float(r["w_gap"]) for r in sub_tw], dtype=np.float64)
    eids_tw = [r["entity_id"] for r in sub_tw]
    sids_tw = np.array([r["sampling_stratum_id"] for r in sub_tw])
    is_s05 = np.array([sid.startswith("S05_rest") for sid in sids_tw], dtype=bool)

    uniq_mlp_cos = sorted(set(eids_tw))
    dp_tw_211 = compute_realized_stratum_ipw_weights(uniq_mlp_cos, entity_master_rows, side="train_company")["draw_prob_by_company"]
    dp_tw_161 = compute_realized_stratum_ipw_weights(uniq_mlp_cos, em_161, side="train_company")["draw_prob_by_company"]
    seed_mlp = derive_stream_seed_int(str(master_seed), "s05_small_mlp_diagnostic_v1") % (2 ** 31 - 1)

    model_ids = ("intercept_baseline", "ridge_linear_1e4", "ridge_linear_10", "small_mlp_16_train_sigma", "small_mlp_16_val_sigma")
    mlp_splits_out = {}

    for split_name, folds in (
        ("company_split", build_company_split_folds(sub_tw)),
        ("purged_time_block", build_purged_time_block_folds(sub_tw, tier="tier2", horizon_months=1)),
    ):
        fold_preds = {mid: [] for mid in model_ids}
        pits_m_all = {mid: [] for mid in model_ids}
        pits_m_s05 = {mid: [] for mid in model_ids}
        pits_m_active = {mid: [] for mid in model_ids}
        scores_s05 = {mid: [] for mid in model_ids}
        scores_active = {mid: [] for mid in model_ids}

        for fld_i, fld in enumerate(folds):
            tr, te = fld["train_mask"], fld["test_mask"]
            te_idxs = np.flatnonzero(te)
            tr_idxs = np.flatnonzero(tr)
            X_tr_raw, m_tr, w_tr = X_mlp[tr], m_tw[tr], w_tw[tr]
            X_te_raw, m_te, w_te = X_mlp[te], m_tw[te], w_tw[te]
            te_s05 = is_s05[te]

            # Inner 80/20 leak-free split inside tr for calibrated MLP sigma
            inner_tr_mask, inner_val_mask = _build_inner_cal_mask(split_name, tr_idxs, eids_tw, rows_sub=sub_tw, w_tr=w_tr)

            # Standardize features strictly inside tr
            mu_x = X_tr_raw.mean(axis=0)
            sd_x = np.where(X_tr_raw.std(axis=0) < 1e-12, 1.0, X_tr_raw.std(axis=0))
            Z_tr = (X_tr_raw - mu_x[None, :]) / sd_x[None, :]
            Z_te = (X_te_raw - mu_x[None, :]) / sd_x[None, :]

            # 1..3 Intercept & Ridge models via canonical fit_hurdle_lognormal_joint
            for mid, X_in_tr, X_in_te, rl in (
                ("intercept_baseline", np.zeros((len(m_tr), 0)), np.zeros((len(m_te), 0)), 1e-4),
                ("ridge_linear_1e4", X_tr_raw, X_te_raw, 1e-4),
                ("ridge_linear_10", X_tr_raw, X_te_raw, 10.0),
            ):
                mod = fit_hurdle_lognormal_joint(X_in_tr, m_tr, w_tr, ridge_lambda=rl)
                pred_m_te = _predict_ols_vector(X_in_te, mod["mu_x"], mod["sd_x"], mod["beta_m"])
                pred_z_te = _predict_ols_vector(X_in_te, mod["mu_x"], mod["sd_x"], mod["beta_z"])
                sd_m = math.sqrt(float(mod["var_m"]))
                sd_z = math.sqrt(float(mod["var_z"]))
                p0 = float(mod["p0_hat"])
                ll_m = sp_stats.norm.logpdf(m_te, loc=pred_m_te, scale=sd_m) / LN10
                pit_m = sp_stats.norm.cdf(m_te, loc=pred_m_te, scale=sd_m)
                pos_te = w_te > 0.0
                ll_w = np.full(len(m_te), math.log10(p0), dtype=np.float64)
                if np.any(pos_te):
                    z_obs = np.log(w_te[pos_te])
                    ll_w[pos_te] = math.log10(1.0 - p0) + (-z_obs + sp_stats.norm.logpdf(z_obs, loc=pred_z_te[pos_te], scale=sd_z)) / LN10
                ll_j = ll_m + ll_w
                fold_preds[mid].append({"te_idxs": te_idxs, "joint_log10": ll_j, "m_log10": ll_m, "w_log10": ll_w, "pred_m": pred_m_te, "act_m": m_te})
                pits_m_all[mid].append(pit_m)
                pits_m_s05[mid].append(pit_m[te_s05])
                pits_m_active[mid].append(pit_m[~te_s05])
                scores_s05[mid].extend(ll_j[te_s05].tolist())
                scores_active[mid].extend(ll_j[~te_s05].tolist())

            # 4. small_mlp_16_train_sigma (in-sample residual sigma)
            pos_tr = w_tr > 0.0
            n_pos_tr = int(np.sum(pos_tr))
            p0_tr = (len(w_tr) - n_pos_tr + 0.5) / (len(w_tr) + 1.0)
            mlp_m_full = MLPRegressor(
                hidden_layer_sizes=(min(16, MAX_MLP_HIDDEN),), activation="relu", alpha=0.1,
                max_iter=MAX_MLP_ITER, early_stopping=True, validation_fraction=0.15, random_state=int(seed_mlp + fld_i),
            )
            mlp_z_full = MLPRegressor(
                hidden_layer_sizes=(min(16, MAX_MLP_HIDDEN),), activation="relu", alpha=0.1,
                max_iter=MAX_MLP_ITER, early_stopping=True, validation_fraction=0.15, random_state=int(seed_mlp + 100 + fld_i),
            )
            mlp_m_full.fit(Z_tr, m_tr)
            mlp_z_full.fit(Z_tr[pos_tr], np.log(w_tr[pos_tr]))
            sd_m_in = max(math.sqrt(max(float(np.mean((m_tr - mlp_m_full.predict(Z_tr)) ** 2)), DEFAULT_VAR_FLOOR)), 1e-6)
            sd_z_in = max(math.sqrt(max(float(np.mean((np.log(w_tr[pos_tr]) - mlp_z_full.predict(Z_tr[pos_tr])) ** 2)), DEFAULT_VAR_FLOOR)), 1e-6)
            pm_te = mlp_m_full.predict(Z_te)
            pz_te = mlp_z_full.predict(Z_te)
            ll_m = sp_stats.norm.logpdf(m_te, loc=pm_te, scale=sd_m_in) / LN10
            pit_m = sp_stats.norm.cdf(m_te, loc=pm_te, scale=sd_m_in)
            pos_te = w_te > 0.0
            ll_w = np.full(len(m_te), math.log10(p0_tr), dtype=np.float64)
            if np.any(pos_te):
                z_obs = np.log(w_te[pos_te])
                ll_w[pos_te] = math.log10(1.0 - p0_tr) + (-z_obs + sp_stats.norm.logpdf(z_obs, loc=pz_te[pos_te], scale=sd_z_in)) / LN10
            ll_j = ll_m + ll_w
            fold_preds["small_mlp_16_train_sigma"].append({"te_idxs": te_idxs, "joint_log10": ll_j, "m_log10": ll_m, "w_log10": ll_w, "pred_m": pm_te, "act_m": m_te})
            pits_m_all["small_mlp_16_train_sigma"].append(pit_m)
            pits_m_s05["small_mlp_16_train_sigma"].append(pit_m[te_s05])
            pits_m_active["small_mlp_16_train_sigma"].append(pit_m[~te_s05])
            scores_s05["small_mlp_16_train_sigma"].extend(ll_j[te_s05].tolist())
            scores_active["small_mlp_16_train_sigma"].extend(ll_j[~te_s05].tolist())

            # 5. small_mlp_16_val_sigma (fit inner 80%, calibrate sigma on inner held-out 20%)
            Z_itr, m_itr, w_itr = Z_tr[inner_tr_mask], m_tr[inner_tr_mask], w_tr[inner_tr_mask]
            Z_ival, m_ival, w_ival = Z_tr[inner_val_mask], m_tr[inner_val_mask], w_tr[inner_val_mask]
            pos_itr = w_itr > 0.0
            pos_ival = w_ival > 0.0
            p0_itr = (len(w_itr) - int(np.sum(pos_itr)) + 0.5) / (len(w_itr) + 1.0)
            mlp_m_in = MLPRegressor(
                hidden_layer_sizes=(min(16, MAX_MLP_HIDDEN),), activation="relu", alpha=0.1,
                max_iter=MAX_MLP_ITER, early_stopping=True, validation_fraction=0.15, random_state=int(seed_mlp + 200 + fld_i),
            )
            mlp_z_in = MLPRegressor(
                hidden_layer_sizes=(min(16, MAX_MLP_HIDDEN),), activation="relu", alpha=0.1,
                max_iter=MAX_MLP_ITER, early_stopping=True, validation_fraction=0.15, random_state=int(seed_mlp + 300 + fld_i),
            )
            mlp_m_in.fit(Z_itr, m_itr)
            mlp_z_in.fit(Z_itr[pos_itr], np.log(w_itr[pos_itr]))
            res_m_val_tw = m_ival - mlp_m_in.predict(Z_ival)
            loc_m_val = float(np.mean(res_m_val_tw))
            sd_m_val = max(math.sqrt(max(float(np.mean((res_m_val_tw - loc_m_val) ** 2)), DEFAULT_VAR_FLOOR)), 1e-6)
            if int(np.sum(pos_ival)) >= 2:
                z_cal_val = np.log(w_ival[pos_ival]) - mlp_z_in.predict(Z_ival[pos_ival])
            else:
                z_cal_val = np.log(w_itr[pos_itr]) - mlp_z_in.predict(Z_itr[pos_itr])
            sd_z_val = max(math.sqrt(max(float(np.mean(z_cal_val ** 2)), DEFAULT_VAR_FLOOR)), 1e-6)
            pm_te_v = mlp_m_in.predict(Z_te) + loc_m_val
            pz_te_v = mlp_z_in.predict(Z_te)
            ll_m_v = sp_stats.norm.logpdf(m_te, loc=pm_te_v, scale=sd_m_val) / LN10
            pit_m_v = sp_stats.norm.cdf(m_te, loc=pm_te_v, scale=sd_m_val)
            ll_w_v = np.full(len(m_te), math.log10(p0_itr), dtype=np.float64)
            if np.any(pos_te):
                z_obs = np.log(w_te[pos_te])
                ll_w_v[pos_te] = math.log10(1.0 - p0_itr) + (-z_obs + sp_stats.norm.logpdf(z_obs, loc=pz_te_v[pos_te], scale=sd_z_val)) / LN10
            ll_j_v = ll_m_v + ll_w_v
            fold_preds["small_mlp_16_val_sigma"].append({"te_idxs": te_idxs, "joint_log10": ll_j_v, "m_log10": ll_m_v, "w_log10": ll_w_v, "pred_m": pm_te_v, "act_m": m_te})
            pits_m_all["small_mlp_16_val_sigma"].append(pit_m_v)
            pits_m_s05["small_mlp_16_val_sigma"].append(pit_m_v[te_s05])
            pits_m_active["small_mlp_16_val_sigma"].append(pit_m_v[~te_s05])
            scores_s05["small_mlp_16_val_sigma"].extend(ll_j_v[te_s05].tolist())
            scores_active["small_mlp_16_val_sigma"].extend(ll_j_v[~te_s05].tolist())

        # Score models under BOTH S05=211 and S05=161 TW weights
        ref_211, ref_co_211 = _aggregate_cv_model_scores(fold_preds["intercept_baseline"], eids_tw, dp_tw_211)
        ref_161, ref_co_161 = _aggregate_cv_model_scores(fold_preds["intercept_baseline"], eids_tw, dp_tw_161)
        models_out = {}
        rank_211 = []
        rank_161 = []
        for mid in model_ids:
            agg_211, _ = _aggregate_cv_model_scores(fold_preds[mid], eids_tw, dp_tw_211, ref_fold_ipw=ref_211["fold_ipw_scores"], ref_company_means=ref_co_211)
            agg_161, _ = _aggregate_cv_model_scores(fold_preds[mid], eids_tw, dp_tw_161, ref_fold_ipw=ref_161["fold_ipw_scores"], ref_company_means=ref_co_161)
            rank_211.append((agg_211["ipw_joint_score"], mid))
            rank_161.append((agg_161["ipw_joint_score"], mid))
            cal_all = compute_calibration_metrics(np.concatenate(pits_m_all[mid]))
            cal_s05 = compute_calibration_metrics(np.concatenate(pits_m_s05[mid]))
            cal_act = compute_calibration_metrics(np.concatenate(pits_m_active[mid]))
            models_out[mid] = {
                "tw_ipw_joint_s05_211": agg_211["ipw_joint_score"],
                "gain_vs_base_s05_211": agg_211["paired_diff_vs_ref"],
                "se_co_211": agg_211["paired_se_company"],
                "tw_ipw_joint_s05_161": agg_161["ipw_joint_score"],
                "gain_vs_base_s05_161": agg_161["paired_diff_vs_ref"],
                "se_co_161": agg_161["paired_se_company"],
                "m_rmse_pct_pts": agg_211.get("m_rmse_pct_pts"),
                "s05_delisted_mean_joint_score": math.fsum(scores_s05[mid]) / len(scores_s05[mid]),
                "active_s02_s04_mean_joint_score": math.fsum(scores_active[mid]) / len(scores_active[mid]),
                "calibration_all_tw": cal_all,
                "calibration_s05_delisted": cal_s05,
                "calibration_active_s02_s04": cal_act,
            }
        order_211 = [m for _, m in sorted(rank_211, reverse=True)]
        order_161 = [m for _, m in sorted(rank_161, reverse=True)]
        mlp_splits_out[split_name] = {
            "models": models_out,
            "ranking_s05_211": order_211,
            "ranking_s05_161": order_161,
            "ranking_changed_by_161_vs_211": order_211 != order_161,
        }

    expanded_option2a_benchmarks = {
        "tw_only": _run_intra_training_mlp_scope(
            tw_rows, entity_master_rows, em_161, mlp_cols=mlp_cols, master_seed=master_seed, scope_tag="tw_only"
        ),
        "cross_market_tw_us": _run_intra_training_mlp_scope(
            t2_rows, entity_master_rows, em_161, mlp_cols=mlp_cols, master_seed=master_seed, scope_tag="tw_us"
        ),
    }

    return {
        "pre_source_delistings_across_all_26_strata": {
            "total_strata_audited": len(all_delist_audit),
            "affected_strata_count": len(affected_strata),
            "affected_strata": affected_strata,
            "us_delisted_strata_before_1999_11": 0,
        },
        "s05_161_vs_211_scientific_clarification": (
            "Option 3a (S05=161) is NOT required to prevent look-ahead leakage: all 50 excluded entities delisted strictly before "
            "2004-01-01 with 0 post-cutoff rows. Option 3a corrects Horvitz-Thompson target-population coverage bias "
            "(211/161 = 1.311x post-2004 S05 weight inflation)."
        ),
        "tw_q1_h1_stratum_summary": tw_stratum_stats,
        "ipw_family_gain_sensitivity_211_vs_161": ipw_family_sensitivity,
        "intra_training_mlp_benchmark": {
            "features": list(mlp_cols),
            "n_rows": len(sub_tw),
            "n_companies": len(uniq_mlp_cos),
            "n_s05_rows": int(np.sum(is_s05)),
            "splits": mlp_splits_out,
        },
        "expanded_point3_option2a_benchmarks": expanded_option2a_benchmarks,
        "dependent_tasks_deferred_until_post_point3": [
            "Stage 5+ predictive neural-network / nonlinear architecture selection and hyperparameter bounds",
            "Stage 5+ scale-coupled (m | w) and Hurdle-LogStudent-t(w) joint predictive model comparisons",
            "Settled Decision 3a: S05=161 feasible post-2004 TW pool formally locked in gate1_parameters_v3.json",
        ],
    }


def run_all_calibration_diagnostics(
    data_dir,
    *,
    master_seed="20261211",
    n_null_worlds=100,
    n_null_placebo=200,
):
    """Runs all 4 deterministic diagnostic suites on strictly open Stage 4 Q1 (<= 2018-12) training data + SIMULATED null calibration. Pure given files on disk."""
    loaded = load_open_q1_tier2_h1_and_tw_entries(data_dir)
    t2_rows = loaded["t2_rows"]
    tw_entries_map = loaded["tw_entries_map"]
    em_rows = loaded["entity_master_rows"]
    entries_anchor_counts = loaded["entries_anchor_counts"]

    suite1 = run_anchor_option1_verification(t2_rows, tw_entries_map, em_rows, entries_anchor_counts)
    suite2a = benchmark_m_distributions(t2_rows, em_rows)
    suite2b = benchmark_joint_mw_dependence(t2_rows, em_rows)
    suite2c = benchmark_w_distributions_and_skew(t2_rows, em_rows)
    suite2d = run_simulated_null_calibration_check(
        master_seed=master_seed, n_worlds=n_null_worlds, n_placebo=n_null_placebo
    )
    suite3 = run_s05_weight_and_small_mlp_diagnostic(t2_rows, em_rows, master_seed=master_seed)

    # Concise programmatic empirical-vs-assumption verdict synthesis
    tb_m = suite2a["unconditional_all_q1"]["splits"]["purged_time_block"]
    tb_j = suite2b["joint_density_benchmarks"]["unconditional_all_q1"]["splits"]["purged_time_block"]
    tb_w = suite2c["splits"]["purged_time_block"]

    verdict_summary = {
        "point1_anchor_option1_verified_superior": suite1["anchor_option1_verified_superior"],
        "point2_m_normal_vs_student_t_time_block_gain": tb_m["m_student_t"]["paired_diff_vs_ref"],
        "point2_m_normal_calibration": tb_m["m_normal"]["calibration"]["calibration_verdict"],
        "point2_m_student_t_calibration": tb_m["m_student_t"]["calibration"]["calibration_verdict"],
        "point2_mw_indep_vs_scale_coupled_t_time_block_gain": tb_j["scale_coupled_student_t_hurdle_ln"]["paired_diff_vs_ref"],
        "point2_w_hurdle_lognormal_vs_shifted_c0001_5pct_skew_ratio": (
            abs(tb_w["shifted_lognormal_c0001"]["like_for_like_shift_on_pos_w"])
            / max(1e-12, abs(tb_w["hurdle_lognormal"]["like_for_like_shift_on_pos_w"]))
        ),
        "point2_w_best_clean_distribution": max(tb_w.items(), key=lambda kv: kv[1]["clean_all_ipw_w_score"])[0],
        "point2_simulated_null_calibration_ok": bool(suite2d["nominal_05_inside_95ci"] and suite2d["nominal_10_inside_95ci"]),
    }

    report = {
        "schema_version": "1.0",
        "generated_at_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "scope_note": "Strictly open Stage 4 Q1 (<= 2018-12) Tier-2 h=1 training rows (zero locked_test_company access, zero post-2018-12 exposure, zero individual prices emitted); suite2d_null_calibration_simulated is SIMULATED.",
        "master_seed": str(master_seed),
        "open_q1_h1_counts": {"n_rows": len(t2_rows), "n_companies": len({r["entity_id"] for r in t2_rows})},
        "suite1_anchor_option1": suite1,
        "suite2a_m_distribution_benchmark": suite2a,
        "suite2b_joint_mw_dependence": suite2b,
        "suite2c_w_distributions_and_skew": suite2c,
        "suite2d_null_calibration_simulated": suite2d,
        "suite3_s05_weight_and_small_mlp": suite3,
        "programmatic_verdict_summary": verdict_summary,
    }
    assert_no_private_identifiers(report)
    return report


def _print_compact_summary(report):
    """Prints a concise aggregate-only summary table to stdout (zero individual prices/tickers). Pure side-effecting printer."""
    vs = report["programmatic_verdict_summary"]
    s1 = report["suite1_anchor_option1"]
    print(f"Open Q1 h=1 sample: {report['open_q1_h1_counts']['n_rows']} rows, {report['open_q1_h1_counts']['n_companies']} companies")
    print(f"[Suite 1] Anchor Option 1 verified superior: {vs['point1_anchor_option1_verified_superior']} (var_ratio={s1['wedge_ln_close_over_vwap']['var_wedge_over_var_m_vwap']:.4f}, criteria={s1['verification_criteria']})")
    tb_m = report["suite2a_m_distribution_benchmark"]["unconditional_all_q1"]["splits"]["purged_time_block"]
    print(f"[Suite 2A m time-block] Normal={tb_m['m_normal']['ipw_m_score']:+.5f} ({tb_m['m_normal']['calibration']['calibration_verdict']}), Student-t={tb_m['m_student_t']['ipw_m_score']:+.5f} ({tb_m['m_student_t']['calibration']['calibration_verdict']}, diff={tb_m['m_student_t']['paired_diff_vs_ref']:+.5f}), Laplace={tb_m['m_laplace']['ipw_m_score']:+.5f}")
    tb_j = report["suite2b_joint_mw_dependence"]["joint_density_benchmarks"]["unconditional_all_q1"]["splits"]["purged_time_block"]
    print(f"[Suite 2B (m,w) time-block] indep_N={tb_j['indep_normal_hurdle_ln']['ipw_joint_score']:+.5f}, linear_corr_N={tb_j['linear_corr_normal_hurdle_ln']['ipw_joint_score']:+.5f}, scale_N={tb_j['scale_coupled_normal_hurdle_ln']['ipw_joint_score']:+.5f}, scale_t={tb_j['scale_coupled_student_t_hurdle_ln']['ipw_joint_score']:+.5f} (diff={tb_j['scale_coupled_student_t_hurdle_ln']['paired_diff_vs_ref']:+.5f})")
    tb_w = report["suite2c_w_distributions_and_skew"]["splits"]["purged_time_block"]
    print(f"[Suite 2C w time-block] best_clean={vs['point2_w_best_clean_distribution']}; hurdle_LN_shift={tb_w['hurdle_lognormal']['like_for_like_shift_on_pos_w']:+.5f} vs shifted_0001={tb_w['shifted_lognormal_c0001']['like_for_like_shift_on_pos_w']:+.5f}")
    s2d = report["suite2d_null_calibration_simulated"]
    print(f"[Suite 2D SIMULATED null] n_worlds={s2d['n_worlds']}, fpr05={s2d['empirical_fpr_at_05']:.3f} {s2d['wilson_95ci_fpr_05']}, fpr10={s2d['empirical_fpr_at_10']:.3f} {s2d['wilson_95ci_fpr_10']}")
    mlp_tb = report["suite3_s05_weight_and_small_mlp"]["intra_training_mlp_benchmark"]["splits"]["purged_time_block"]
    print(f"[Suite 3 S05 & MLP time-block] ranking_changed_161_vs_211={mlp_tb['ranking_changed_by_161_vs_211']}, rank_211={mlp_tb['ranking_s05_211']}")
    exp_p3 = report["suite3_s05_weight_and_small_mlp"]["expanded_point3_option2a_benchmarks"]
    for sc_name in ("tw_only", "cross_market_tw_us"):
        tb_exp = exp_p3[sc_name]["splits"]["purged_time_block"]
        print(f"[Suite 3 Option2A {sc_name} time-block] n={exp_p3[sc_name]['n_rows']} cos={exp_p3[sc_name]['n_companies']} rank_211={tb_exp['ranking_s05_211']}")


def main(argv=None):
    """CLI entry point writing deterministic JSON reports to processed diagnostics and Replication snapshots. Returns exit code 0."""
    parser = argparse.ArgumentParser(description="Run open-training Anchor, Story/Calibration, Null Calibration, and S05/MLP diagnostics.")
    parser.add_argument("--data-dir", default="", help="Optional Data Downloads/Pipeline data directory override.")
    parser.add_argument("--output-json", default="", help="Optional primary processed JSON path override.")
    parser.add_argument("--snapshot-json", default="", help="Optional tracked Replication snapshots JSON path override (pass 'none' to skip).")
    parser.add_argument("--seed", default="20261211", help="Master seed text (default: 20261211).")
    parser.add_argument("--n-null-worlds", type=int, default=100, help="Number of SIMULATED null worlds (default: 100).")
    parser.add_argument("--n-null-placebo", type=int, default=200, help="Placebo copies per SIMULATED null world (default: 200).")
    args = parser.parse_args(argv)

    repo_root = find_repo_root(Path(__file__).resolve())
    paths = build_project_paths(repo_root)
    data_dir = Path(args.data_dir).resolve() if args.data_dir else paths["pipeline_data_dir"]
    out_path = Path(args.output_json).resolve() if args.output_json else (data_dir / "processed" / "diagnostics" / "stage4_anchor_story_and_s05_diagnostics.json")
    snap_path = None if str(args.snapshot_json).lower() == "none" else (
        Path(args.snapshot_json).resolve() if args.snapshot_json else (paths["pipeline_dir"] / "Replication snapshots" / "stage4_anchor_story_and_s05_diagnostics.json")
    )

    report = run_all_calibration_diagnostics(
        data_dir,
        master_seed=args.seed,
        n_null_worlds=args.n_null_worlds,
        n_null_placebo=args.n_null_placebo,
    )
    payload_text = json.dumps(report, indent=2, sort_keys=True) + "\n"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(payload_text, encoding="utf-8")
    if snap_path is not None:
        snap_path.parent.mkdir(parents=True, exist_ok=True)
        snap_path.write_text(payload_text, encoding="utf-8")
    _print_compact_summary(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
