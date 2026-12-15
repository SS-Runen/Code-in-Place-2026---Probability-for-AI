"""Reusable open-training pre-collection targeting diagnostics (Kish n_eff, balance, overlap, feasibility, value-free 4-quadrant 5-guardrail targeting audit, non-peeking collinearity/missingness) and deferred M0-M4 predictive-mitigation ablations across dual CV and h={1,12,36,60} (zero Stage 5 locks, zero locked-test access, zero individual prices emitted).

Written on 2026-12-14 (Gemini 4 Neon in Antigravity) implementing Audit_098ce9c_Revalidation_and_Mitigation_Plan.md Section 6 and User Entry 217 under Agent_Governance_and_Quality_Gates.md. Suites B-E strictly consume open Q1 (<= 2018-12) training rows (`side == 'train_company'`), and Suite A's 4-quadrant targeting audit strictly reads value-free training availability/stratum metadata plus public SEC/locked-test metadata with zero Stage 5 steps, zero D-02 v2 locks, and zero individual stock prices, ticker symbols, or company identifiers emitted.
"""
import argparse
import csv
import datetime
import json
import math
import sys
import zipfile
from collections import Counter
from itertools import combinations_with_replacement
from pathlib import Path

PIPELINE_DIR = Path(__file__).resolve().parents[1]
if str(PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(PIPELINE_DIR))

from core.calibration_diagnostics import (
    DEFAULT_RIDGE_LAMBDA,
    DEFAULT_VAR_FLOOR,
    LN10,
    MAX_ENTRIES_ROWS,
    MAX_MLP_HIDDEN,
    MAX_MLP_ITER,
    _aggregate_cv_model_scores,
    _fit_ols_vector,
    _fit_scale_coupled_student_t_on_train,
    _fit_student_t_residuals_clamped,
    _predict_ols_vector,
    _require_scientific_stack,
    assert_no_private_identifiers,
    compute_calibration_metrics,
)
from core.locks import LockViolationError
from core.paths import build_project_paths, find_repo_root
from core.scoring import (
    Z_50PCT_TWO_SIDED,
    compute_ipw_company_mean_score,
    compute_paired_score_difference_se,
    compute_realized_stratum_ipw_weights,
    select_winner_cheapest_within_50pct_bound,
)
from core.streams import derive_stream_seed_int
from stages.stage3_align import (
    TIER2_HORIZONS_LOCKED,
    map_sec_business_country_to_iso2,
    parse_sec_companyfacts_for_entity,
)
from stages.stage3_lock_and_fetch import find_reused_primary_symbols
from stages.stage4_scale_up import plan_stage4_us_train_expansion
from stages.stage3_evaluate import (
    CANDIDATE_FAMILY_SPECS,
    CANDIDATE_SPEC_BY_ID,
    _estimate_fold_student_t_df,
    _fit_student_t_em_fixed_df,
    _parse_float_opt,
    _student_t_log10_pdf,
    build_company_split_folds,
    build_purged_time_block_folds,
    count_back_to_back_periods,
    evaluate_cv_model_pair,
    extract_family_dataset,
    fit_hurdle_lognormal_joint,
    score_hurdle_lognormal_joint,
)

MAX_Q1_H1_ROWS = 50_000
MAX_Q1_ALL_HORIZON_ROWS = 120_000
MAX_MC_M4_DRAWS = 100
S05_STRATUM_ID = "S05_rest|exchange_group=TW|active_or_delisted=delisted"
S05_OPTION3A_OVERRIDES = {S05_STRATUM_ID: {"n_side_pool": 161, "n_frame_total": 204}}
ABLATION_BENCHMARK_COLS = (
    "lag1_w_gap",
    "lag1_m_direction",
    "trailing_12m_div_yield",
    "imf_cpi_annual_pct",
    "imf_gov_debt_gdp",
    "bis_real_eer_broad",
)
STAGE4_FEATURE_GROUP_SPECS = (
    ("credit_spreads_stage4", ("home_credit_spread", "wg_baa_aaa_spread"), "economy"),
    ("home_yield_curve_stage4", ("home_short_rate", "home_10y_yield", "home_yield_curve"), "economy"),
    ("home_m2_stage4", ("home_m2_12m_pct",), "economy"),
    ("uncertainty_epu_gpr_stage4", ("epu_global_index", "gpr_home_country_index"), "economy"),
    ("oecd_ecb_stress_stage4", ("ecb_ciss_monthly", "oecd_cli_index"), "economy"),
    ("academic_factors_cape_stage4", ("kf_home_mkt_rf", "shiller_cape"), "economy"),
    ("cb_liquidity_fx_fiscal_stage4", ("home_cb_balance_sheet_12m_pct",), "economy"),
    ("tw_fx_deposits_stage4", ("tw_fx_deposits_12m_pct",), "economy"),
    ("us_treasury_mts_stage4", ("us_treasury_deficit_outlay_pct",), "economy"),
    ("tw_us_valuation_stage4", ("book_to_market", "earnings_yield"), "company"),
    ("sec_profitability_growth_stage4", ("gross_profitability", "roe", "revenue_growth_12m"), "company"),
)
MISSINGNESS_DIAG_SPECS = (
    ("miss_sec_fund", ("operating_margin",)),
    ("miss_bwibbu_val", ("book_to_market",)),
    ("miss_div_yield", ("trailing_12m_div_yield",)),
    ("miss_earnings_yield", ("earnings_yield",)),
    ("miss_home_credit_spread", ("home_credit_spread",)),
)
NON_FEATURE_NUMERIC_EXCLUDE = frozenset({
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
    "status_flag",
    "y_high",
    "y_low",
    "m_direction",
    "w_gap",
    "deflation_tier",
    "twse_oct2008_down_limit_3_5pct_sell",
    "asc842_active_at_buy",
    "sic_code",
})


def load_open_q1_multiview_context(data_dir):
    """Loads bounded, strictly open Q1 (<= 2018-12) training-side metadata, Tier 1 counts, Tier 2 multi-horizon rows, entries_monthly microstructure counts, and disk symbol sets (failing closed on locked_test_company or post-cutoff contamination). Pure given files on disk."""
    dpath = Path(data_dir)
    proc = dpath / "processed"
    raw = dpath / "raw"

    with open(proc / "locks" / "entity_master_v1.tsv", encoding="utf-8", newline="") as fh:
        em_rows = [
            {
                "entity_id": r["entity_id"],
                "jurisdiction_exchange": r["jurisdiction_exchange"],
                "sampling_stratum_id": r["sampling_stratum_id"],
                "side": r["side"],
                "ipo_date": r.get("ipo_date", ""),
                "delisting_date": r.get("delisting_date", ""),
                "primary_symbol": r.get("primary_symbol", ""),
                "train_cv_fold": r.get("train_cv_fold", ""),
            }
            for r in csv.DictReader(fh, delimiter="\t")
        ]

    with open(proc / "stage3_nested_draw_order_train.tsv", encoding="utf-8", newline="") as fh:
        nested_train = [
            {
                "entity_id": r["entity_id"],
                "jurisdiction_exchange": r["jurisdiction_exchange"],
                "sampling_stratum_id": r["sampling_stratum_id"],
                "side": r["side"],
                "ipo_date": r.get("ipo_date", ""),
                "delisting_date": r.get("delisting_date", ""),
                "primary_symbol": r.get("primary_symbol", ""),
                "stratum_draw_rank": int(r["stratum_draw_rank"]),
            }
            for r in csv.DictReader(fh, delimiter="\t")
        ]

    tw_dir = raw / "stage3_prices" / "twse_fmsrfk"
    us_dir = raw / "stage3_prices" / "av_us"
    fetched_tw_syms = {p.name.split("_")[0].strip().upper() for p in tw_dir.glob("*.json")} if tw_dir.is_dir() else set()
    fetched_us_syms = {p.name.replace("_monthly_adj.json", "").strip().upper() for p in us_dir.glob("*_monthly_adj.json")} if us_dir.is_dir() else set()

    # Tier 1 open Q1 observed companies by stratum (strictly bounded streaming)
    t1_cos_by_stratum = {}
    t1_status_counts = {}
    t1_path = proc / "aligned_base" / "aligned_tier1_train.tsv"
    with open(t1_path, encoding="utf-8", newline="") as fh:
        for raw_r in csv.DictReader(fh, delimiter="\t"):
            if raw_r.get("side") != "train_company":
                raise LockViolationError(f"Non-train row {raw_r.get('entity_id')!r} in {t1_path.name}")
            if raw_r.get("cutoff_2018_role") != "in_cutoff_train_months":
                continue
            ym = raw_r.get("month", "")
            if not ym or ym > "2018-12":
                raise LockViolationError(f"Post-2018-12 month {ym!r} leaked into Q1 Tier 1 filter")
            st = raw_r.get("target_status", "")
            t1_status_counts[st] = t1_status_counts.get(st, 0) + 1
            if st == "observed_full_month":
                t1_cos_by_stratum.setdefault(raw_r["sampling_stratum_id"], set()).add(raw_r["entity_id"])

    # Tier 2 open Q1 rows across horizons {1, 12, 36, 60}
    t2_path = proc / "aligned_base" / "aligned_tier2_train.tsv"
    t2_h1_rows = []
    t2_rows_by_h = {h: [] for h in TIER2_HORIZONS_LOCKED}
    t2_status_by_h = {h: {} for h in TIER2_HORIZONS_LOCKED}
    t2_status_by_h_stratum = {h: {} for h in TIER2_HORIZONS_LOCKED}
    compact_keys = (
        "entity_id",
        "jurisdiction_exchange",
        "home_economy_iso2",
        "side",
        "train_cv_fold",
        "sampling_stratum_id",
        "buy_month",
        "sell_month",
        "horizon_months",
        "m_direction",
        "w_gap",
        "twse_price_limit_regime_buy",
        "macro_input_period_end",
        "fund_input_period_end",
    ) + ABLATION_BENCHMARK_COLS

    # Precompute family-level multi-horizon coverage while streaming Tier 2 rows (O(1) RAM)
    all_balance_specs = (
        [(s["family_id"], tuple(s["columns"]), s["level"], "stage3_registry") for s in CANDIDATE_FAMILY_SPECS]
        + [(fid, cols, lvl, "stage4_newly_aligned") for fid, cols, lvl in STAGE4_FEATURE_GROUP_SPECS]
    )
    fam_h_stats = {
        (fid, h): {"n_rows": 0, "tw_cos": set(), "us_cos": set(), "months": set()}
        for fid, _, _, _ in all_balance_specs
        for h in TIER2_HORIZONS_LOCKED
    }

    total_kept = 0
    with open(t2_path, encoding="utf-8", newline="") as fh:
        rd = csv.DictReader(fh, delimiter="\t")
        t2_fieldnames = list(rd.fieldnames or [])
        for raw_r in rd:
            if raw_r.get("side") != "train_company":
                raise LockViolationError(f"Non-train row {raw_r.get('entity_id')!r} in {t2_path.name}")
            if raw_r.get("cutoff_2018_pair_role") != "in_cutoff_train_pair":
                continue
            h = int(raw_r.get("horizon_months") or 0)
            if h not in t2_rows_by_h:
                continue
            buy_m = raw_r.get("buy_month", "")
            sell_m = raw_r.get("sell_month", "")
            if not buy_m or not sell_m or buy_m > "2018-12" or sell_m > "2018-12":
                raise LockViolationError(f"Post-2018-12 row in Q1 T2 filter: buy={buy_m!r}, sell={sell_m!r}")
            st = raw_r.get("target_status", "")
            sid = raw_r["sampling_stratum_id"]
            t2_status_by_h[h][st] = t2_status_by_h[h].get(st, 0) + 1
            s_map = t2_status_by_h_stratum[h].setdefault(sid, {})
            s_map[st] = s_map.get(st, 0) + 1
            if st != "observed_full_month":
                continue
            total_kept += 1
            if total_kept > MAX_Q1_ALL_HORIZON_ROWS:
                raise RuntimeError(f"Open Q1 rows exceeded MAX_Q1_ALL_HORIZON_ROWS={MAX_Q1_ALL_HORIZON_ROWS}")
            jx_r = raw_r.get("jurisdiction_exchange", "")
            eid_r = raw_r["entity_id"]
            for fid_b, cols_b, _, _ in all_balance_specs:
                if all(_parse_float_opt(raw_r.get(cb)) is not None for cb in cols_b):
                    frec = fam_h_stats[(fid_b, h)]
                    frec["n_rows"] += 1
                    frec["months"].add(buy_m)
                    if jx_r == "TW":
                        frec["tw_cos"].add(eid_r)
                    elif jx_r == "US":
                        frec["us_cos"].add(eid_r)
            if h == 1:
                if len(t2_h1_rows) >= MAX_Q1_H1_ROWS:
                    raise RuntimeError(f"Open Q1 h=1 rows exceeded MAX_Q1_H1_ROWS={MAX_Q1_H1_ROWS}")
                full_rec = dict(raw_r)
                full_rec["month"] = buy_m
                t2_h1_rows.append(full_rec)
            comp_rec = {k: raw_r.get(k, "") for k in compact_keys}
            comp_rec["month"] = buy_m
            t2_rows_by_h[h].append(comp_rec)

    # Entries microstructure & anchor counts (bounded stream)
    ent_path = proc / "entries_monthly.tsv"
    ent_summary = {
        "q1_rows": 0,
        "all_rows": 0,
        "q1_w_zero": 0,
        "all_w_zero": 0,
        "q1_intra_month_split": 0,
        "q1_tw_oct2008_3_5pct": 0,
        "q1_tw_limit_pct7": 0,
        "q1_tw_limit_pct10": 0,
        "q1_tw_anchor_counts": {},
        "q1_w_zero_by_stratum": {},
    }
    if ent_path.is_file():
        with open(ent_path, encoding="utf-8", newline="") as fh:
            for raw_r in csv.DictReader(fh, delimiter="\t"):
                if raw_r.get("side") != "train_company":
                    raise LockViolationError(f"Non-train row {raw_r.get('entity_id')!r} in {ent_path.name}")
                ent_summary["all_rows"] += 1
                if ent_summary["all_rows"] > MAX_ENTRIES_ROWS:
                    raise RuntimeError(f"entries_monthly exceeded MAX_ENTRIES_ROWS={MAX_ENTRIES_ROWS}")
                ym = raw_r.get("month", "")
                jx = raw_r.get("jurisdiction_exchange", "")
                sid = raw_r.get("sampling_stratum_id", "")
                ahi = _parse_float_opt(raw_r.get("adj_high"))
                alo = _parse_float_opt(raw_r.get("adj_low"))
                is_w0 = (ahi is not None and alo is not None and abs(ahi - alo) <= 1e-12)
                if is_w0:
                    ent_summary["all_w_zero"] += 1
                if ym <= "2018-12":
                    ent_summary["q1_rows"] += 1
                    rec_s = ent_summary["q1_w_zero_by_stratum"].setdefault(sid, {"rows": 0, "w_zero": 0})
                    rec_s["rows"] += 1
                    if is_w0:
                        ent_summary["q1_w_zero"] += 1
                        rec_s["w_zero"] += 1
                    if raw_r.get("intra_month_split_hl_contaminated") == "yes":
                        ent_summary["q1_intra_month_split"] += 1
                    if raw_r.get("twse_oct2008_down_limit_3_5pct") == "yes":
                        ent_summary["q1_tw_oct2008_3_5pct"] += 1
                    if jx == "TW":
                        ab = raw_r.get("anchor_basis", "missing") or "missing"
                        ent_summary["q1_tw_anchor_counts"][ab] = ent_summary["q1_tw_anchor_counts"].get(ab, 0) + 1
                        lim = raw_r.get("twse_price_limit_regime", "")
                        if lim == "pct_7":
                            ent_summary["q1_tw_limit_pct7"] += 1
                        elif lim == "pct_10":
                            ent_summary["q1_tw_limit_pct10"] += 1

    return {
        "entity_master_rows": em_rows,
        "nested_train_rows": nested_train,
        "fetched_tw_syms": fetched_tw_syms,
        "fetched_us_syms": fetched_us_syms,
        "t1_cos_by_stratum": t1_cos_by_stratum,
        "t1_status_counts": t1_status_counts,
        "t2_fieldnames": t2_fieldnames,
        "t2_h1_rows": t2_h1_rows,
        "t2_rows_by_h": t2_rows_by_h,
        "t2_status_by_h": t2_status_by_h,
        "t2_status_by_h_stratum": t2_status_by_h_stratum,
        "family_h_stats": fam_h_stats,
        "all_balance_specs": all_balance_specs,
        "entries_summary": ent_summary,
    }


def _build_em_161_pool(entity_master_rows):
    """Returns copy of `entity_master_rows` excluding ONLY pre-2004 TW S05_rest delisted entities (Option 3a). Pure function."""
    return [
        r
        for r in entity_master_rows
        if not (
            r.get("sampling_stratum_id") == S05_STRATUM_ID
            and r.get("delisting_date")
            and r["delisting_date"] < "2004-01-01"
        )
    ]


def _compute_kish_from_stratum_counts(obs_counts_by_stratum, pool_counts_by_stratum):
    """Computes realized Kish effective company count n_eff and covered pool share strictly from stratum counts. Pure function."""
    active = {sid: int(n) for sid, n in obs_counts_by_stratum.items() if int(n) > 0}
    if not active:
        return {"n_eff_kish": 0.0, "n_observed_companies": 0, "n_covered_strata": 0, "covered_pool_share": 0.0}
    sum_w = 0.0
    sum_w2 = 0.0
    n_obs_tot = 0
    covered_pool = 0
    for sid, n_obs in active.items():
        pool_n = int(pool_counts_by_stratum[sid])
        w_h = float(pool_n) / float(n_obs)
        sum_w += float(n_obs) * w_h
        sum_w2 += float(n_obs) * (w_h * w_h)
        n_obs_tot += n_obs
        covered_pool += pool_n
    total_pool = sum(int(v) for v in pool_counts_by_stratum.values())
    n_eff = (sum_w * sum_w) / sum_w2 if sum_w2 > 0.0 else 0.0
    return {
        "n_eff_kish": n_eff,
        "n_observed_companies": n_obs_tot,
        "n_covered_strata": len(active),
        "covered_pool_entities": covered_pool,
        "total_pool_entities": total_pool,
        "covered_pool_share": (covered_pool / total_pool) if total_pool > 0 else 0.0,
    }


def run_stratum_targeting_and_balance_audit(ctx):
    """Suite A (Audit §6 Checks 1 & 2): All-26-stratum deficits, nested-prefix contiguity audit, Kish n_eff marginal gain per free API request, and Stage 3 + Stage 4 cross-jurisdiction balance and Section 7.5 overlap audit. Pure given loaded context."""
    em_rows = ctx["entity_master_rows"]
    em_161 = _build_em_161_pool(em_rows)
    nested_by_stratum = {}
    for r in ctx["nested_train_rows"]:
        nested_by_stratum.setdefault(r["sampling_stratum_id"], []).append(r)

    obs_by_h_sid = {h: {} for h in TIER2_HORIZONS_LOCKED}
    for h, rows_h in ctx["t2_rows_by_h"].items():
        for r in rows_h:
            obs_by_h_sid[h].setdefault(r["sampling_stratum_id"], set()).add(r["entity_id"])

    # Compute stratum pool sizes under Option 3a (161/204) and Option 3b (211/264)
    pool_frame_3b, pool_train_3b = {}, {}
    pool_frame_3a, pool_train_3a = {}, {}
    pre19_feasible_train = {}
    fetched_count_by_stratum = {}
    jx_by_stratum = {}

    for r in em_rows:
        sid = r["sampling_stratum_id"]
        jx_by_stratum[sid] = r["jurisdiction_exchange"]
        pool_frame_3b[sid] = pool_frame_3b.get(sid, 0) + 1
        if r["side"] == "train_company":
            pool_train_3b[sid] = pool_train_3b.get(sid, 0) + 1
            sym = r["primary_symbol"].strip().upper()
            f_set = ctx["fetched_tw_syms"] if r["jurisdiction_exchange"] == "TW" else ctx["fetched_us_syms"]
            if sym in f_set:
                fetched_count_by_stratum[sid] = fetched_count_by_stratum.get(sid, 0) + 1

    for r in em_161:
        sid = r["sampling_stratum_id"]
        pool_frame_3a[sid] = pool_frame_3a.get(sid, 0) + 1
        if r["side"] == "train_company":
            pool_train_3a[sid] = pool_train_3a.get(sid, 0) + 1
            ipo = r.get("ipo_date", "")
            dl = r.get("delisting_date", "")
            is_pre19 = (not ipo or ipo <= "2018-10-31") and (not dl or dl >= ("2005-01-01" if sid == S05_STRATUM_ID else "2004-01-01"))
            if is_pre19:
                pre19_feasible_train[sid] = pre19_feasible_train.get(sid, 0) + 1

    # Estimate mean TW FMSRFK request years per unfetched feasible member
    tw_avg_reqs = {}
    stratum_table = []
    for sid in sorted(pool_frame_3b):
        jx = jx_by_stratum[sid]
        f_set = ctx["fetched_tw_syms"] if jx == "TW" else ctx["fetched_us_syms"]
        members = sorted(nested_by_stratum.get(sid, []), key=lambda x: (x["stratum_draw_rank"], x["entity_id"]))
        feasible_members = [
            m for m in members
            if not (sid == S05_STRATUM_ID and m.get("delisting_date") and m["delisting_date"] < "2004-01-01")
        ]
        fetched_ranks = [m["stratum_draw_rank"] for m in feasible_members if m["primary_symbol"].strip().upper() in f_set]
        max_f_rank = max(fetched_ranks) if fetched_ranks else 0
        missing_feasible_ranks = [
            m["stratum_draw_rank"]
            for m in feasible_members
            if m["stratum_draw_rank"] <= max_f_rank and m["primary_symbol"].strip().upper() not in f_set
        ]

        # Pre-2019 prefix depth in TW
        pre19_cnt = 0
        rank_for_30_pre19 = None
        new_reqs_for_30_pre19 = 0
        for m in feasible_members:
            ipo = m.get("ipo_date", "")
            dl = m.get("delisting_date", "")
            is_p19 = (not ipo or ipo <= "2018-10-31") and (not dl or dl >= ("2005-01-01" if sid == S05_STRATUM_ID else "2004-01-01"))
            if is_p19:
                pre19_cnt += 1
            if m["primary_symbol"].strip().upper() not in f_set and rank_for_30_pre19 is None:
                if jx == "TW":
                    sy = max(2004, int(ipo[:4]) if len(ipo) >= 4 and ipo[:4].isdigit() else 2004)
                    ey = min(2026, int(dl[:4]) if len(dl) >= 4 and dl[:4].isdigit() else 2026)
                    if ey >= sy:
                        new_reqs_for_30_pre19 += (ey - sy + 1)
                else:
                    new_reqs_for_30_pre19 += 2
            if pre19_cnt == 30 and rank_for_30_pre19 is None:
                rank_for_30_pre19 = m["stratum_draw_rank"]

        if jx == "TW":
            unfetched_tw = [m for m in feasible_members[:60] if m["primary_symbol"].strip().upper() not in f_set]
            if unfetched_tw:
                yrs = []
                for m in unfetched_tw:
                    ipo = m.get("ipo_date", "")
                    dl = m.get("delisting_date", "")
                    sy = max(2004, int(ipo[:4]) if len(ipo) >= 4 and ipo[:4].isdigit() else 2004)
                    ey = min(2026, int(dl[:4]) if len(dl) >= 4 and dl[:4].isdigit() else 2026)
                    yrs.append(max(1, ey - sy + 1))
                tw_avg_reqs[sid] = sum(yrs) / len(yrs)
            else:
                tw_avg_reqs[sid] = 10.0

        n_h1 = len(obs_by_h_sid[1].get(sid, set()))
        stratum_table.append({
            "stratum_id": sid,
            "jurisdiction_exchange": jx,
            "n_frame_total_3b": pool_frame_3b[sid],
            "n_train_pool_3b": pool_train_3b[sid],
            "n_feasible_frame_3a": pool_frame_3a[sid],
            "n_feasible_train_3a": pool_train_3a[sid],
            "n_pre2019_feasible_train": pre19_feasible_train.get(sid, 0),
            "n_fetched_on_disk": fetched_count_by_stratum.get(sid, 0),
            "n_open_q1_t1": len(ctx["t1_cos_by_stratum"].get(sid, set())),
            "n_open_q1_h1": n_h1,
            "n_open_q1_h12": len(obs_by_h_sid[12].get(sid, set())),
            "n_open_q1_h36": len(obs_by_h_sid[36].get(sid, set())),
            "n_open_q1_h60": len(obs_by_h_sid[60].get(sid, set())),
            "deficit_to_n_min_30_h1": max(0, 30 - n_h1),
            "max_fetched_feasible_rank": max_f_rank,
            "missing_feasible_ranks_below_max": missing_feasible_ranks,
            "rank_needed_for_30_pre2019": rank_for_30_pre19,
            "est_reqs_to_fill_30_pre2019_contiguously": new_reqs_for_30_pre19 if rank_for_30_pre19 else None,
        })

    # Current realized Kish n_eff under Option 3a (primary) & 3b (sensitivity)
    obs_h1_counts = {sid: len(obs_by_h_sid[1].get(sid, set())) for sid in pool_train_3a}
    base_3a_tr = _compute_kish_from_stratum_counts(obs_h1_counts, pool_train_3a)
    base_3a_fr = _compute_kish_from_stratum_counts(obs_h1_counts, pool_frame_3a)
    base_3b_tr = _compute_kish_from_stratum_counts(obs_h1_counts, pool_train_3b)
    n_tw_h1 = sum(len(obs_by_h_sid[1].get(sid, set())) for sid, jx in jx_by_stratum.items() if jx == "TW")
    n_us_h1 = sum(len(obs_by_h_sid[1].get(sid, set())) for sid, jx in jx_by_stratum.items() if jx == "US")

    # Counterfactual marginal value per API request across under-filled strata (Option 3a primary basis)
    counterfactual_actions = []
    # A. Explicit multi-company scenarios
    # 1. TW S03 contiguous fill to pre-2019 >=30 (prefix through rank 70 -> +13 Q1 companies from +40 total companies ~316 TWSE requests)
    s03_row = next(r for r in stratum_table if r["stratum_id"].startswith("S03_rest"))
    s03_counts = dict(obs_h1_counts)
    s03_target_n = max(30, s03_row["n_open_q1_h1"])
    s03_counts[s03_row["stratum_id"]] = s03_target_n
    k_s03 = _compute_kish_from_stratum_counts(s03_counts, pool_train_3a)
    s03_reqs = s03_row["est_reqs_to_fill_30_pre2019_contiguously"] or 0
    if s03_row["n_open_q1_h1"] < 30:
        counterfactual_actions.append({
            "action_id": "tw_s03_contiguous_to_30_q1",
            "source_type": "twse_uncapped_free",
            "stratum_id": s03_row["stratum_id"],
            "added_q1_companies": 30 - s03_row["n_open_q1_h1"],
            "est_http_requests": int(s03_reqs),
            "new_n_eff_kish_train_3a": k_s03["n_eff_kish"],
            "delta_n_eff_kish": k_s03["n_eff_kish"] - base_3a_tr["n_eff_kish"],
            "delta_covered_pool_share": k_s03["covered_pool_share"] - base_3a_tr["covered_pool_share"],
            "delta_n_eff_per_request": (k_s03["n_eff_kish"] - base_3a_tr["n_eff_kish"]) / max(1, int(s03_reqs)),
        })

    # 2. Every US stratum (0 or under n_min=30) at +5 exploration & to n_min=30 (2 AV calls/company)
    for row in stratum_table:
        if row["jurisdiction_exchange"] != "US":
            continue
        sid = row["stratum_id"]
        cur = row["n_open_q1_h1"]
        for target_n, tag in ((min(30, cur + 5), "plus_5"), (30, "to_30")):
            add_n = target_n - cur
            if add_n <= 0:
                continue
            mod_c = dict(obs_h1_counts)
            mod_c[sid] = target_n
            k_m = _compute_kish_from_stratum_counts(mod_c, pool_train_3a)
            reqs = 2 * add_n
            d_neff = k_m["n_eff_kish"] - base_3a_tr["n_eff_kish"]
            d_cov = k_m["covered_pool_share"] - base_3a_tr["covered_pool_share"]
            counterfactual_actions.append({
                "action_id": f"{sid}__{tag}",
                "source_type": "alpha_vantage_24_per_day_capped",
                "stratum_id": sid,
                "added_q1_companies": add_n,
                "est_http_requests": reqs,
                "new_n_eff_kish_train_3a": k_m["n_eff_kish"],
                "delta_n_eff_kish": d_neff,
                "delta_covered_pool_share": d_cov,
                "delta_n_eff_per_request": d_neff / reqs,
                "delta_covered_share_per_request": d_cov / reqs,
            })

    ranked_by_neff_per_req = sorted(counterfactual_actions, key=lambda r: r["delta_n_eff_per_request"], reverse=True)
    ranked_by_cov_per_req = sorted(
        [r for r in counterfactual_actions if r["delta_covered_pool_share"] > 0.0],
        key=lambda r: r.get("delta_covered_share_per_request", 0.0),
        reverse=True,
    )

    # 3. Exact contiguous-rank Option E1 1-day (24 AV reqs) & Option A1 adaptive-SPLITS (18 queued / worst-case 12) schedules (DEF-24, Entry 228)
    def _simulate_exact_us_schedule(
        exp_sid,
        *,
        s00_add=9,
        exp_add=3,
        max_us_override=None,
        adaptive_splits=False,
        base_counts=obs_h1_counts,
    ):
        max_total = int(max_us_override) if max_us_override is not None else (int(s00_add) + int(exp_add))
        selected = plan_stage4_us_train_expansion(
            ctx["nested_train_rows"],
            em_rows,
            ctx["fetched_us_syms"],
            s00_target_add=s00_add,
            exploration_stratum_id=exp_sid,
            exploration_target_add=exp_add,
            max_us_companies=max_total,
        )

        def _eval_prefix(prefix_rows):
            mod = dict(base_counts)
            s00_q1_yield = 0
            exp_q1_yield = 0
            for sel in prefix_rows:
                ipo = str(sel.get("ipo_date") or "")
                dl = str(sel.get("delisting_date") or "")
                min_dl = "2000-02-01" if sel.get("jurisdiction_exchange") == "US" else "2004-02-01"
                is_q1 = (not ipo or ipo <= "2018-10-31") and (not dl or dl >= min_dl)
                if is_q1:
                    sid_sel = sel["sampling_stratum_id"]
                    mod[sid_sel] = mod.get(sid_sel, 0) + 1
                    if sid_sel == "S00_very_complete":
                        s00_q1_yield += 1
                    else:
                        exp_q1_yield += 1
            return s00_q1_yield, exp_q1_yield, _compute_kish_from_stratum_counts(mod, pool_train_3a)

        s00_q1_yield, exp_q1_yield, k_res = _eval_prefix(selected)
        out_rec = {
            "exploration_stratum_id": exp_sid,
            "planned_companies_total": len(selected),
            "est_av_requests": 2 * len(selected) if not adaptive_splits else min(24, 2 * len(selected)),
            "s00_q1_yield": s00_q1_yield,
            "exploration_q1_yield": exp_q1_yield,
            "result": k_res,
        }
        if adaptive_splits and len(selected) > 12:
            w_s00, w_exp, w_res = _eval_prefix(selected[:12])
            out_rec["worst_case_all_split_12"] = {
                "planned_companies_total": 12,
                "est_av_requests": 24,
                "s00_q1_yield": w_s00,
                "exploration_q1_yield": w_exp,
                "result": w_res,
            }
        return out_rec

    s06_sid = "S06_rest|exchange_group=US|home_economy_group=US_or_FPI+non_US_FPI|active_or_delisted=active|sec_size_class=accelerated+unknown"
    s07_sid = "S07_rest|exchange_group=US|home_economy_group=US_or_FPI+non_US_FPI|active_or_delisted=active|sec_size_class=large_accelerated"
    s08_sid = "S08_rest|exchange_group=US|home_economy_group=US_or_FPI+non_US_FPI|active_or_delisted=active|sec_size_class=non_accelerated"
    s09_sid = "S09_rest|exchange_group=US|home_economy_group=US_or_FPI+non_US_FPI|active_or_delisted=delisted"
    s14_sid = "S14_rest|exchange_group=US|home_economy_group=US|sec_tagged_reporter=yes|active_or_delisted=active|listing_era=2000_2009"
    s17_sid = "S17_rest|exchange_group=US|home_economy_group=US|sec_tagged_reporter=yes|active_or_delisted=active|listing_era=2010_on|domestic_vs_foreign_filer=domestic|sec_size_class=non_accelerated"
    s20_sid = "S20_rest|exchange_group=US|home_economy_group=US|sec_tagged_reporter=yes|active_or_delisted=active|listing_era=pre_2000"
    s21_sid = "S21_rest|exchange_group=US|home_economy_group=US|sec_tagged_reporter=yes|active_or_delisted=delisted|listing_era=2000_2009"
    option_e1_candidates = {
        "E1_A_S17_recommended": _simulate_exact_us_schedule(s17_sid),
        "E1_B_S20": _simulate_exact_us_schedule(s20_sid),
        "E1_C_S21": _simulate_exact_us_schedule(s21_sid),
        "E1_D_S09": _simulate_exact_us_schedule(s09_sid),
        "warning_literal_S12": _simulate_exact_us_schedule(
            "S12_rest|exchange_group=US|home_economy_group=US_unmatched_sec|active_or_delisted=delisted|listing_era=2010_on"
        ),
    }
    option_a1_adaptive_candidates = {
        "B1_S20_18": _simulate_exact_us_schedule(s20_sid, s00_add=14, exp_add=4, adaptive_splits=True),
        "B2_S17_2_S20_2_18": _simulate_exact_us_schedule(f"{s17_sid}:2,{s20_sid}:2", s00_add=14, exp_add=4, adaptive_splits=True),
        "B3_S20_2_S21_2_18": _simulate_exact_us_schedule(f"{s20_sid}:2,{s21_sid}:2", s00_add=14, exp_add=4, adaptive_splits=True),
        "B4_S17_4_18": _simulate_exact_us_schedule(s17_sid, s00_add=14, exp_add=4, adaptive_splits=True),
        "ALT_U_S08_1_S09_1_S20_2_18": _simulate_exact_us_schedule(f"{s08_sid}:1,{s09_sid}:1,{s20_sid}:2", s00_add=14, exp_add=4, adaptive_splits=True),
        "ALT_U_S14_S08_1_S09_1_S14_2_18": _simulate_exact_us_schedule(f"{s08_sid}:1,{s09_sid}:1,{s14_sid}:2", s00_add=14, exp_add=4, adaptive_splits=True),
        "TOP_S14_ACT_S06_1_S08_1_S14_2_18": _simulate_exact_us_schedule(f"{s06_sid}:1,{s08_sid}:1,{s14_sid}:2", s00_add=14, exp_add=4, adaptive_splits=True),
        "ALT_W_S08_1_S20_3_18": _simulate_exact_us_schedule(f"{s08_sid}:1,{s20_sid}:3", s00_add=14, exp_add=4, adaptive_splits=True),
        "ALT_H_S09_2_S20_2_18": _simulate_exact_us_schedule(f"{s09_sid}:2,{s20_sid}:2", s00_add=14, exp_add=4, adaptive_splits=True),
        "ALT_Q_S07_1_S09_1_S20_2_18": _simulate_exact_us_schedule(f"{s07_sid}:1,{s09_sid}:1,{s20_sid}:2", s00_add=14, exp_add=4, adaptive_splits=True),
    }

    sched_3a_cos = dict(obs_h1_counts)
    sched_3a_cos["S00_very_complete"] = max(30, obs_h1_counts.get("S00_very_complete", 0))
    sched_3a_cos[s03_row["stratum_id"]] = max(30, obs_h1_counts.get(s03_row["stratum_id"], 0))
    for ex_sid in (
        "S09_rest|exchange_group=US|home_economy_group=US_or_FPI+non_US_FPI|active_or_delisted=delisted",
        "S07_rest|exchange_group=US|home_economy_group=US_or_FPI+non_US_FPI|active_or_delisted=active|sec_size_class=large_accelerated",
        "S12_rest|exchange_group=US|home_economy_group=US_unmatched_sec|active_or_delisted=delisted|listing_era=2010_on",
        "S14_rest|exchange_group=US|home_economy_group=US|sec_tagged_reporter=yes|active_or_delisted=active|listing_era=2000_2009",
        "S21_rest|exchange_group=US|home_economy_group=US|sec_tagged_reporter=yes|active_or_delisted=delisted|listing_era=2000_2009",
    ):
        sched_3a_cos[ex_sid] = max(5, obs_h1_counts.get(ex_sid, 0))
    k_combo = _compute_kish_from_stratum_counts(sched_3a_cos, pool_train_3a)

    # Cross-jurisdiction balance & Section 7.5 overlap audit across Stage 3 + Stage 4 groups
    balance_table = []
    all_specs = ctx.get("all_balance_specs") or (
        [(s["family_id"], tuple(s["columns"]), s["level"], "stage3_registry") for s in CANDIDATE_FAMILY_SPECS]
        + [(fid, cols, lvl, "stage4_newly_aligned") for fid, cols, lvl in STAGE4_FEATURE_GROUP_SPECS]
    )
    fam_h_stats = ctx.get("family_h_stats", {})
    for fid, cols, lvl, origin in all_specs:
        entry_rec = {"family_id": fid, "level": lvl, "origin": origin, "columns": list(cols), "by_horizon": {}}
        for h in TIER2_HORIZONS_LOCKED:
            frec = fam_h_stats.get((fid, h))
            if frec is None:
                rows_h = ctx["t2_rows_by_h"][h]
                sub_rows = [r for r in rows_h if all(_parse_float_opt(r.get(c)) is not None for c in cols)]
                cos_tw = {r["entity_id"] for r in sub_rows if r["jurisdiction_exchange"] == "TW"}
                cos_us = {r["entity_id"] for r in sub_rows if r["jurisdiction_exchange"] == "US"}
                months_s = [r["buy_month"] for r in sub_rows]
                n_r = len(sub_rows)
            else:
                cos_tw = frec["tw_cos"]
                cos_us = frec["us_cos"]
                months_s = frec["months"]
                n_r = frec["n_rows"]
            n_co = len(cos_tw | cos_us)
            tw_share = (len(cos_tw) / n_co) if n_co > 0 else None
            b2b = count_back_to_back_periods(months_s, h) if months_s else 0
            over75 = bool(tw_share is not None and (tw_share > 0.75 or (1.0 - tw_share) > 0.75))
            entry_rec["by_horizon"][f"h{h}"] = {
                "n_rows": n_r,
                "n_companies": n_co,
                "n_tw_companies": len(cos_tw),
                "n_us_companies": len(cos_us),
                "tw_company_share": tw_share,
                "single_jurisdiction_over_75pct": over75,
                "back_to_back_periods": b2b,
                "meets_min_3_b2b": b2b >= 3,
                "meets_n_min_30": n_co >= 30,
            }
        balance_table.append(entry_rec)

    # Exact Section 7.5 common-case overlap in global_tw_us and us_sec_covered scopes on Q1 h=1
    q1_h1 = ctx["t2_h1_rows"]
    global_cols_s3 = []
    us_cols_s3 = []
    for s in CANDIDATE_FAMILY_SPECS:
        h1_b = next(x["by_horizon"]["h1"] for x in balance_table if x["family_id"] == s["family_id"])
        if h1_b["n_companies"] >= 50:
            global_cols_s3.extend(s["columns"])
        if h1_b["n_companies"] >= 10:
            us_cols_s3.extend(s["columns"])
    g_s3_rows = [r for r in q1_h1 if all(_parse_float_opt(r.get(c)) is not None for c in global_cols_s3)]
    u_s3_rows = [r for r in q1_h1 if all(_parse_float_opt(r.get(c)) is not None for c in us_cols_s3)]

    global_cols_s4_macro = [
        c
        for fid, cols, lvl in STAGE4_FEATURE_GROUP_SPECS
        if lvl == "economy"
        and all(c not in ("oecd_cli_index", "tw_fx_deposits_12m_pct", "us_treasury_deficit_outlay_pct") for c in cols)
        for c in cols
    ]
    g_s4_rows = [r for r in q1_h1 if all(_parse_float_opt(r.get(c)) is not None for c in global_cols_s4_macro)]

    return {
        "open_q1_h1_totals": {
            "n_rows": len(q1_h1),
            "n_companies": len({r["entity_id"] for r in q1_h1}),
            "n_tw_companies": n_tw_h1,
            "n_us_companies": n_us_h1,
            "tw_company_share": n_tw_h1 / max(1, n_tw_h1 + n_us_h1),
            "single_jurisdiction_over_75pct_flag": (n_tw_h1 / max(1, n_tw_h1 + n_us_h1)) > 0.75,
            "n_strata_ge_30": sum(1 for r in stratum_table if r["n_open_q1_h1"] >= 30),
        },
        "kish_n_eff_baseline": {
            "option3a_train_161": base_3a_tr,
            "option3a_frame_204": base_3a_fr,
            "option3b_train_211_sensitivity": base_3b_tr,
        },
        "stratum_table_26": stratum_table,
        "marginal_gain_top10_by_neff_per_req": ranked_by_neff_per_req[:10],
        "marginal_gain_top10_by_covered_share_per_req": ranked_by_cov_per_req[:10],
        "recommended_combined_schedule_preview": {
            "next_1day_us_24reqs": {
                "description": "+9 US S00 (18 reqs) + +3 E1-A US S17_rest active exploration (6 reqs, 25% of day; exact contiguous Q1 yield)",
                "result": option_e1_candidates["E1_A_S17_recommended"]["result"],
            },
            "option_e1_us_candidates_exact_contiguous": option_e1_candidates,
            "option_a1_adaptive_18_candidates": option_a1_adaptive_candidates,
            "multi_day_combined_target": {
                "description": f"TW S03 contiguous fill to >=30 Q1 (~{int(s03_reqs)} free TWSE reqs remaining) + US S00 ->30 + US exploration S07/S09/S12/S14/S21 to >=5 each",
                "result": k_combo,
            },
        },
        "feature_balance_and_horizons": balance_table,
        "section75_common_case_overlap_h1": {
            "stage3_global_tw_us_scope": {
                "n_rows": len(g_s3_rows),
                "n_companies": len({r["entity_id"] for r in g_s3_rows}),
                "n_tw": len({r["entity_id"] for r in g_s3_rows if r["jurisdiction_exchange"] == "TW"}),
                "n_us": len({r["entity_id"] for r in g_s3_rows if r["jurisdiction_exchange"] == "US"}),
                "passes_floor_15": len({r["entity_id"] for r in g_s3_rows}) >= 15,
            },
            "stage3_us_sec_covered_scope": {
                "n_rows": len(u_s3_rows),
                "n_companies": len({r["entity_id"] for r in u_s3_rows}),
                "passes_floor_15": len({r["entity_id"] for r in u_s3_rows}) >= 15,
                "failure_reason": "" if len({r["entity_id"] for r in u_s3_rows}) >= 15 else "Includes all-zero/small-sample US SEC fundamental families; currently < 15 companies.",
            },
        "stage4_cross_market_macro_overlap": {
            "n_rows": len(g_s4_rows),
            "n_companies": len({r["entity_id"] for r in g_s4_rows}),
            "n_tw": len({r["entity_id"] for r in g_s4_rows if r["jurisdiction_exchange"] == "TW"}),
            "n_us": len({r["entity_id"] for r in g_s4_rows if r["jurisdiction_exchange"] == "US"}),
        },
    },
    }


MULTIQUADRANT_WINDOWS = (
    ("Q1_18", "2000-02", "2018-12"),
    ("Q3_18", "2019-01", "2026-11"),
    ("Q1_22", "2000-02", "2022-12"),
    ("Q3_22", "2023-01", "2026-11"),
)
US8_SEC_FAMILIES = (
    ("profitability", ("roa", "roe", "operating_margin", "gross_profitability")),
    ("cash_flow", ("fcf_to_assets", "accruals_to_assets", "operating_cash_flow")),
    ("leverage_liquidity", ("debt_to_assets", "current_ratio", "cash_to_assets")),
    ("growth_reinvestment", ("revenue_growth_12m", "asset_growth_12m", "capex_to_assets")),
    ("shares_payouts", ("share_issuance_12m", "shares_outstanding")),
    ("valuation_book", ("equity", "shares_outstanding")),
    ("efficiency", ("asset_turnover", "revenue", "assets")),
    ("earnings_per_share", ("eps_diluted", "net_income")),
)
def _price_months_in_window(row, w0, w1):
    """Computes source-feasible price months overlapping `[w0, w1]` strictly from listing/delisting metadata. Pure function."""
    jx = str(row.get("jurisdiction_exchange") or "US").strip().upper()
    floor_ym = "2004-02" if jx == "TW" else "2000-02"
    ipo_raw = str(row.get("ipo_date") or "").strip()
    dl_raw = str(row.get("delisting_date") or "").strip()
    ipo_ym = ipo_raw[:7] if len(ipo_raw) >= 7 else "1900-01"
    dl_ym = dl_raw[:7] if len(dl_raw) >= 7 else "2099-12"
    s_ym = max(floor_ym, ipo_ym, w0)
    e_ym = min(w1, dl_ym)
    if e_ym < s_ym:
        return 0
    return (int(e_ym[:4]) - int(s_ym[:4])) * 12 + (int(e_ym[5:7]) - int(s_ym[5:7])) + 1


def _kish_with_max_weight(obs_counts, pool_counts):
    """Computes Kish n_eff, covered pool share, stratum count, and maximum IPW weight from stratum counts. Pure function."""
    base = _compute_kish_from_stratum_counts(obs_counts, pool_counts)
    max_w = 0.0
    max_w_stratum = ""
    for sid, n_obs in obs_counts.items():
        if int(n_obs) > 0 and sid in pool_counts:
            w_h = float(pool_counts[sid]) / float(n_obs)
            if w_h > max_w or (w_h == max_w and sid < max_w_stratum):
                max_w = w_h
                max_w_stratum = sid.split("|")[0]
    base["max_w"] = max_w
    base["max_w_stratum"] = max_w_stratum
    return base


def _pareto_dominates(cand_b, cand_a, keys):
    """Returns True iff candidate B strictly Pareto-dominates candidate A on maximization objectives `keys`. Pure function."""
    at_least_all = True
    strictly_one = False
    for k in keys:
        vb = cand_b[k]
        va = cand_a[k]
        if vb + 1e-12 < va:
            at_least_all = False
            break
        if vb > va + 1e-12:
            strictly_one = True
    return at_least_all and strictly_one


def _compute_pareto_skyline(items, keys):
    """Computes exact non-dominated label set maximizing `keys` (`1e-12` tolerance) matching `_pareto_dominates`. Pure function."""
    k_list = tuple(keys)
    if not items or not k_list:
        return set()
    n_k = len(k_list)
    records = [(tuple(float(item[k]) for k in k_list), item["label"]) for item in items]
    records.sort(key=lambda r: tuple(-v for v in r[0]) + (r[1],))
    front = []
    for vals, lbl in records:
        dominated = False
        for f_vals, _ in front:
            at_least = True
            strictly = False
            for idx in range(n_k):
                fb = f_vals[idx]
                ca = vals[idx]
                if fb + 1e-12 < ca:
                    at_least = False
                    break
                if fb > ca + 1e-12:
                    strictly = True
            if at_least and strictly:
                dominated = True
                break
        if dominated:
            continue
        if front and front[-1][0][0] <= vals[0] + 1e-12:
            kept = []
            for f_vals, f_lbl in front:
                if f_vals[0] <= vals[0] + 1e-12:
                    at_least = True
                    strictly = False
                    for idx in range(n_k):
                        va = vals[idx]
                        fb = f_vals[idx]
                        if va + 1e-12 < fb:
                            at_least = False
                            break
                        if va > fb + 1e-12:
                            strictly = True
                    if at_least and strictly:
                        continue
                kept.append((f_vals, f_lbl))
            front = kept
        front.append((vals, lbl))
    return {lbl for _, lbl in front}


def evaluate_multiquadrant_guardrailed_targeting(
    data_dir,
    entity_master_rows=None,
    nested_train_rows=None,
    fetched_us_syms=None,
):
    """Value-free 4-quadrant (`Q1_18`, `Q3_18`, `Q1_22`, `Q3_22`) & 5-guardrail Pareto targeting audit (zero price values, zero locked_test_prices reads, zero Stage 5 steps). Pure given files on disk."""
    dpath = Path(data_dir)
    proc = dpath / "processed"
    raw = dpath / "raw"

    em_path = proc / "locks" / "entity_master_v1.tsv"
    em_disk_by_id = {}
    if em_path.is_file():
        with open(em_path, encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                em_disk_by_id[r["entity_id"]] = r

    if entity_master_rows is None:
        em_full = list(em_disk_by_id.values())
    else:
        em_full = []
        for r in entity_master_rows:
            merged = dict(em_disk_by_id.get(r["entity_id"], {}))
            merged.update(r)
            em_full.append(merged)

    if nested_train_rows is None:
        nt_path = proc / "stage3_nested_draw_order_train.tsv"
        with open(nt_path, encoding="utf-8", newline="") as fh:
            nested_rows = [
                {
                    "entity_id": r["entity_id"],
                    "jurisdiction_exchange": r["jurisdiction_exchange"],
                    "sampling_stratum_id": r["sampling_stratum_id"],
                    "side": r["side"],
                    "ipo_date": r.get("ipo_date", ""),
                    "delisting_date": r.get("delisting_date", ""),
                    "primary_symbol": r.get("primary_symbol", ""),
                    "stratum_draw_rank": int(r["stratum_draw_rank"]),
                }
                for r in csv.DictReader(fh, delimiter="\t")
            ]
    else:
        nested_rows = list(nested_train_rows)

    if fetched_us_syms is None:
        us_dir = raw / "stage3_prices" / "av_us"
        fetched_us_set = {p.name.replace("_monthly_adj.json", "").strip().upper() for p in us_dir.glob("*_monthly_adj.json")} if us_dir.is_dir() else set()
    else:
        fetched_us_set = {str(s or "").strip().upper() for s in fetched_us_syms}

    em_by_id = {r["entity_id"]: r for r in em_full}
    em_161 = _build_em_161_pool(em_full)
    pool_train_3a = {}
    for r in em_161:
        if r.get("side") == "train_company":
            sid = r["sampling_stratum_id"]
            pool_train_3a[sid] = pool_train_3a.get(sid, 0) + 1

    # Stream ONLY value-free availability metadata columns from aligned_tier2_train.tsv (never read y_high/y_low/m_direction/w_gap!)
    base_by_qh = {(q, h): set() for q, _, _ in MULTIQUADRANT_WINDOWS for h in TIER2_HORIZONS_LOCKED}
    baseline_econ = Counter()
    seen_train_eids = set()
    t2_path = proc / "aligned_base" / "aligned_tier2_train.tsv"
    if t2_path.is_file():
        with open(t2_path, encoding="utf-8", newline="") as fh:
            for raw_r in csv.DictReader(fh, delimiter="\t"):
                if raw_r.get("side") != "train_company":
                    raise LockViolationError(f"Non-train row found in {t2_path.name} during value-free targeting audit")
                eid = raw_r["entity_id"]
                if eid not in seen_train_eids:
                    seen_train_eids.add(eid)
                    iso2 = str(raw_r.get("home_economy_iso2") or "").strip() or "UNKNOWN"
                    baseline_econ[iso2] += 1
                if raw_r.get("target_status") != "observed_full_month":
                    continue
                try:
                    h = int(raw_r.get("horizon_months") or 0)
                except ValueError:
                    continue
                if h not in TIER2_HORIZONS_LOCKED:
                    continue
                bm = raw_r.get("buy_month", "")
                sm = raw_r.get("sell_month", "")
                if sm and sm <= "2018-12":
                    base_by_qh[("Q1_18", h)].add(eid)
                if bm >= "2019-01" and sm and sm <= "2026-11":
                    base_by_qh[("Q3_18", h)].add(eid)
                if sm and sm <= "2022-12":
                    base_by_qh[("Q1_22", h)].add(eid)
                if bm >= "2023-01" and sm and sm <= "2026-11":
                    base_by_qh[("Q3_22", h)].add(eid)

    base_by_s_h1 = {}
    base_by_s_h36 = {}
    baseline_open_quadrants = {}
    for q, _, _ in MULTIQUADRANT_WINDOWS:
        eids_h1 = base_by_qh[(q, 1)]
        eids_h36 = base_by_qh[(q, 36)]
        s_h1 = Counter(em_by_id[e]["sampling_stratum_id"] for e in eids_h1 if e in em_by_id)
        s_h36 = Counter(em_by_id[e]["sampling_stratum_id"] for e in eids_h36 if e in em_by_id)
        base_by_s_h1[q] = s_h1
        base_by_s_h36[q] = s_h36
        k1 = _kish_with_max_weight(s_h1, pool_train_3a) if s_h1 else {"n_eff_kish": 0.0, "n_observed_companies": 0, "n_covered_strata": 0, "covered_pool_share": 0.0, "max_w": 0.0, "max_w_stratum": ""}
        n_tw = sum(1 for e in eids_h1 if em_by_id.get(e, {}).get("jurisdiction_exchange") == "TW")
        n_us = sum(1 for e in eids_h1 if em_by_id.get(e, {}).get("jurisdiction_exchange") == "US")
        by_h = {}
        for h in TIER2_HORIZONS_LOCKED:
            s_h = base_by_qh[(q, h)]
            by_h[f"h{h}"] = {
                "n_us": sum(1 for e in s_h if em_by_id.get(e, {}).get("jurisdiction_exchange") == "US"),
                "n_total": len(s_h),
            }
        baseline_open_quadrants[q] = {
            "h1_n_companies": len(eids_h1),
            "h1_n_tw_companies": n_tw,
            "h1_n_us_companies": n_us,
            "h1_tw_company_share": (n_tw / max(1, n_tw + n_us)),
            "h1_n_eff_kish": k1["n_eff_kish"],
            "h1_covered_pool_share": k1["covered_pool_share"],
            "h1_n_covered_strata": k1["n_covered_strata"],
            "h1_max_w": k1["max_w"],
            "h1_max_w_stratum": k1["max_w_stratum"],
            "by_horizon": by_h,
        }

    # Bounded-memory lazy readers for public SEC bulk archives (companyfacts.zip & submissions.zip, never locked_test_prices)
    cf_zip_path = raw / "sec_bulk" / "companyfacts.zip"
    sub_zip_path = raw / "sec_bulk" / "submissions.zip"
    cf_zip = zipfile.ZipFile(cf_zip_path) if cf_zip_path.is_file() else None
    sub_zip = zipfile.ZipFile(sub_zip_path) if sub_zip_path.is_file() else None
    cf_names = set(cf_zip.namelist()) if cf_zip is not None else set()
    sub_names = set(sub_zip.namelist()) if sub_zip is not None else set()
    sec_cache = {}
    econ_cache = {}
    split_hint_cache = {}

    def _sec_and_econ(row):
        eid = row["entity_id"]
        if eid in sec_cache:
            return sec_cache[eid], econ_cache[eid]
        cik_raw = str(row.get("sec_cik") or "").strip()
        fn = f"CIK{cik_raw.zfill(10)}.json" if cik_raw.isdigit() else ""
        iso2 = "US"
        if sub_zip is not None and fn and fn in sub_names:
            try:
                sdoc = json.loads(sub_zip.read(fn))
                biz = (sdoc.get("addresses") or {}).get("business") or {}
                iso2 = map_sec_business_country_to_iso2(
                    biz.get("stateOrCountry", ""),
                    biz.get("stateOrCountryDescription", ""),
                ) or "US"
            except (OSError, ValueError, RuntimeError):
                iso2 = "US"
        econ_cache[eid] = iso2

        fams_by_q = {q: 0 for q, _, _ in MULTIQUADRANT_WINDOWS}
        has_split_tag = False
        if cf_zip is not None and fn and fn in cf_names:
            try:
                cdoc = json.loads(cf_zip.read(fn))
                gaap = (cdoc.get("facts") or {}).get("us-gaap") or {}
                has_split_tag = any("StockSplit" in tag or "ReverseStockSplit" in tag for tag in gaap)
                recs, _ = parse_sec_companyfacts_for_entity(eid, cik_raw.zfill(10), cdoc)
                for q, w0, w1 in MULTIQUADRANT_WINDOWS:
                    lo = f"{int(w0[:4]) - 1}-01-01"
                    hi = f"{w1}-31"
                    sub_recs = [
                        rec for rec in recs
                        if rec.get("period_end", "") and lo <= rec["period_end"] <= hi and (rec.get("filed_date", "") or "") <= hi
                    ]
                    fams_by_q[q] = sum(
                        1
                        for _, cols in US8_SEC_FAMILIES
                        if any(any(rec.get(col) not in (None, "") for rec in sub_recs) for col in cols)
                    )
            except (OSError, ValueError, RuntimeError):
                pass
        sec_cache[eid] = fams_by_q
        split_hint_cache[eid] = has_split_tag
        return fams_by_q, iso2

    try:
        # Value-free Day-2 locked-test metadata & public SEC alignment (NEVER opens raw/stage4_locked_test_prices)
        test_sample_path = proc / "locks" / "stage4_test_side_sample_v1.tsv"
        day2_meta = {"present": False, "top_cuts": {}, "top24_non_s00_prefixes": []}
        day2_non_s00_set = set()
        if test_sample_path.is_file():
            with open(test_sample_path, encoding="utf-8", newline="") as fh:
                us_ts = [r for r in csv.DictReader(fh, delimiter="\t") if r.get("jurisdiction_exchange") == "US"]
            us_ts.sort(key=lambda r: (int(r.get("test_sample_priority_rank") or 999999), r.get("entity_id", "")))
            day2_meta["present"] = True
            for k in (12, 18, 24):
                sub_k = us_ts[:k]
                st_counts = dict(sorted(Counter(r["sampling_stratum_id"].split("|")[0] for r in sub_k).items()))
                p_cov = {}
                f8_cov = {}
                full4 = 0
                for r in sub_k:
                    full_r = em_by_id.get(r["entity_id"], r)
                    fams, _ = _sec_and_econ(full_r)
                    ok4 = True
                    for q, w0, w1 in MULTIQUADRANT_WINDOWS:
                        tq = q.replace("Q1", "Q2").replace("Q3", "Q4")
                        pm_ok = _price_months_in_window(full_r, w0, w1) >= 3
                        f8_ok = pm_ok and (fams[q] == 8)
                        p_cov[tq] = p_cov.get(tq, 0) + (1 if pm_ok else 0)
                        f8_cov[tq] = f8_cov.get(tq, 0) + (1 if f8_ok else 0)
                        if not f8_ok:
                            ok4 = False
                    if ok4:
                        full4 += 1
                day2_meta["top_cuts"][f"top_{k}"] = {
                    "n_us_test_entities": len(sub_k),
                    "stratum_prefix_counts": st_counts,
                    "price_cov_by_quadrant": p_cov,
                    "full_8fam_sec_by_quadrant": f8_cov,
                    "all_4q_full8": full4,
                }
            day2_non_s00_set = {
                r["sampling_stratum_id"].split("|")[0]
                for r in us_ts[:24]
                if r.get("sampling_stratum_id") != "S00_very_complete"
            }
            day2_meta["top24_non_s00_prefixes"] = sorted(day2_non_s00_set)

        # Group ALL unfetched US train candidates by stratum using exact Stage 4 sort order
        reused = find_reused_primary_symbols(em_full)
        by_stratum_unfetched = {}
        sid_by_prefix = {}
        for r in nested_rows:
            if r.get("jurisdiction_exchange") != "US" or r.get("side") != "train_company":
                continue
            sid = r["sampling_stratum_id"]
            pref = sid.split("|")[0]
            sid_by_prefix[pref] = sid
            sym_up = str(r.get("primary_symbol") or "").strip().upper()
            if sym_up and ("US", sym_up) not in reused and sym_up not in fetched_us_set:
                by_stratum_unfetched.setdefault(sid, []).append(r)

        for sid in by_stratum_unfetched:
            by_stratum_unfetched[sid].sort(key=lambda r: (int(r["stratum_draw_rank"]), r["entity_id"]))

        unfetched_cnt_by_prefix = Counter({pref: len(by_stratum_unfetched.get(sid, [])) for pref, sid in sid_by_prefix.items()})
        avail_prefixes = sorted(
            p for p in unfetched_cnt_by_prefix if p != "S00_very_complete" and unfetched_cnt_by_prefix[p] > 0
        )

        def _evaluate_schedule(label, exp_counts_dict):
            spec = ",".join(f"{sid_by_prefix[p]}:{cnt}" for p, cnt in sorted(exp_counts_dict.items()))
            total_exp_req = sum(exp_counts_dict.values())
            plan = plan_stage4_us_train_expansion(
                nested_rows,
                em_full,
                fetched_us_set,
                s00_target_add=14,
                exploration_stratum_id=spec,
                exploration_target_add=total_exp_req,
                max_us_companies=14 + total_exp_req,
            )
            s00s = [em_by_id[p["entity_id"]] for p in plan if p["expansion_role"] != "us_exploration"]
            exps = [em_by_id[p["entity_id"]] for p in plan if p["expansion_role"] == "us_exploration"]
            alls = [em_by_id[p["entity_id"]] for p in plan]

            q_h1, q_w12, q_h36 = {}, {}, {}
            for q, w0, w1 in MULTIQUADRANT_WINDOWS:
                b1 = Counter(base_by_s_h1[q])
                b12 = Counter(base_by_s_h1[q])
                b36 = Counter(base_by_s_h36[q])
                for idx, p in enumerate(plan):
                    r = em_by_id[p["entity_id"]]
                    pm = _price_months_in_window(r, w0, w1)
                    if pm >= 3:
                        b1[r["sampling_stratum_id"]] += 1
                        if idx < 12:
                            b12[r["sampling_stratum_id"]] += 1
                    if pm >= 38:
                        b36[r["sampling_stratum_id"]] += 1
                q_h1[q] = _kish_with_max_weight(b1, pool_train_3a) if b1 else {"n_eff_kish": 0.0, "covered_pool_share": 0.0, "n_covered_strata": 0, "max_w": 0.0, "max_w_stratum": ""}
                q_w12[q] = _kish_with_max_weight(b12, pool_train_3a) if b12 else {"n_eff_kish": 0.0}
                q_h36[q] = _kish_with_max_weight(b36, pool_train_3a) if b36 else {"n_eff_kish": 0.0}

            exp_econ = Counter(_sec_and_econ(r)[1] for r in exps)
            sics_all = {str(r.get("sic") or "")[:2] for r in alls if len(str(r.get("sic") or "")) >= 2}
            for r in alls:
                _sec_and_econ(r)
            s00_hints = sum(1 for r in s00s if split_hint_cache.get(r["entity_id"], False))
            exp_hints = sum(1 for r in exps if split_hint_cache.get(r["entity_id"], False))
            exp_h_by_q = {}
            q_full8 = {}
            for q, w0, w1 in MULTIQUADRANT_WINDOWS:
                exp_h_by_q[q] = {
                    f"h{h}": sum(1 for r in exps if _price_months_in_window(r, w0, w1) >= (h + 2))
                    for h in TIER2_HORIZONS_LOCKED
                }
                q_full8[q] = sum(
                    1 for r in alls if _price_months_in_window(r, w0, w1) >= 3 and _sec_and_econ(r)[0][q] == 8
                )
            full_4q_8sec = sum(
                1 for r in alls if all(_price_months_in_window(r, w0, w1) >= 3 and _sec_and_econ(r)[0][q] == 8 for q, w0, w1 in MULTIQUADRANT_WINDOWS)
            )
            q_neffs = [q_h1[q]["n_eff_kish"] for q, _, _ in MULTIQUADRANT_WINDOWS]
            w12_neffs = [q_w12[q]["n_eff_kish"] for q, _, _ in MULTIQUADRANT_WINDOWS]
            h36_neffs = [q_h36[q]["n_eff_kish"] for q, _, _ in MULTIQUADRANT_WINDOWS]
            return {
                "label": label,
                "exploration_stratum_spec": spec,
                "planned_companies_total": len(plan),
                "q1_18_h1_neff": q_h1["Q1_18"]["n_eff_kish"],
                "q3_18_h1_neff": q_h1["Q3_18"]["n_eff_kish"],
                "q1_22_h1_neff": q_h1["Q1_22"]["n_eff_kish"],
                "q3_22_h1_neff": q_h1["Q3_22"]["n_eff_kish"],
                "avg4Q_h1": sum(q_neffs) / 4.0,
                "min4Q_h1": min(q_neffs),
                "avg_w12_h1": sum(w12_neffs) / 4.0,
                "min_w12_h1": min(w12_neffs),
                "avg4Q_h36": sum(h36_neffs) / 4.0,
                "max_w": max(q_h1[q]["max_w"] for q, _, _ in MULTIQUADRANT_WINDOWS),
                "q1_pool": q_h1["Q1_18"]["covered_pool_share"],
                "q3_pool": q_h1["Q3_18"]["covered_pool_share"],
                "n_covered_strata_q1": q_h1["Q1_18"]["n_covered_strata"],
                "n_covered_strata_q3": q_h1["Q3_18"]["n_covered_strata"],
                "exp_months": sum(_price_months_in_window(r, "2000-02", "2026-11") for r in exps),
                "exp_months_sec_era_2009plus": sum(_price_months_in_window(r, "2009-01", "2026-11") for r in exps),
                "exp_horizon_reach": exp_h_by_q,
                "delisted_count": sum(1 for r in exps if r.get("active_or_delisted") == "delisted"),
                "exp_home_economy_iso2": dict(sorted(exp_econ.items())),
                "non_us_fpi_count": sum(v for k, v in exp_econ.items() if k != "US"),
                "all18_2digit_sic_count": len(sics_all),
                "sec_split_tag_hints": {"s00_hints": s00_hints, "exp_hints": exp_hints, "total_hints": s00_hints + exp_hints},
                "split_tag_hints_total": s00_hints + exp_hints,
                "per_q_full_8sec": q_full8,
                "full_4q_8sec": full_4q_8sec,
                "day2_matches": sum(1 for p in exp_counts_dict if p in day2_non_s00_set),
            }

        # Named Option A1 benchmarks (filtered safely when partial test strata exist)
        named_defs = (
            ("ALT_U", {"S08_rest": 1, "S09_rest": 1, "S20_rest": 2}),
            ("ALT_U_S14", {"S08_rest": 1, "S09_rest": 1, "S14_rest": 2}),
            ("TOP_S14_ACT", {"S06_rest": 1, "S08_rest": 1, "S14_rest": 2}),
            ("ALT_W_S14", {"S08_rest": 1, "S14_rest": 3}),
            ("ALT_W", {"S08_rest": 1, "S20_rest": 3}),
            ("ALT_H", {"S09_rest": 2, "S20_rest": 2}),
            ("ALT_Q", {"S07_rest": 1, "S09_rest": 1, "S20_rest": 2}),
            ("B1", {"S20_rest": 4}),
            ("B2", {"S17_rest": 2, "S20_rest": 2}),
            ("B3", {"S20_rest": 2, "S21_rest": 2}),
            ("B4", {"S17_rest": 4}),
            ("TOP1_AVG4Q_1S06_1S08_2S09", {"S06_rest": 1, "S08_rest": 1, "S09_rest": 2}),
            ("TOP_D2_1S06_1S07_1S08_1S09", {"S06_rest": 1, "S07_rest": 1, "S08_rest": 1, "S09_rest": 1}),
            ("TOP_BAL_ACT_1S06_1S08_2S20", {"S06_rest": 1, "S08_rest": 1, "S20_rest": 2}),
        )
        named_candidates = {}
        for nm, cmap in named_defs:
            if all(p in sid_by_prefix and unfetched_cnt_by_prefix[p] >= cnt for p, cnt in cmap.items()):
                named_candidates[nm] = _evaluate_schedule(nm, cmap)

        # Precompute bounded per-candidate metadata once so ALL 21 non-VC US strata (up to 10,626 schedules) evaluate cleanly
        def _cand_meta(row):
            fams, iso2 = _sec_and_econ(row)
            pms = {q: _price_months_in_window(row, w0, w1) for q, w0, w1 in MULTIQUADRANT_WINDOWS}
            f8 = {q: (pms[q] >= 3 and fams[q] == 8) for q, _, _ in MULTIQUADRANT_WINDOWS}
            sic_raw = str(row.get("sic") or "")
            return {
                "sid": row["sampling_stratum_id"],
                "pms": pms,
                "tot_mo": _price_months_in_window(row, "2000-02", "2026-11"),
                "mo_2009plus": _price_months_in_window(row, "2009-01", "2026-11"),
                "f8": f8,
                "all4_f8": all(f8.values()),
                "del": 1 if row.get("active_or_delisted") == "delisted" else 0,
                "iso2": iso2,
                "fpi": 1 if iso2 != "US" else 0,
                "sic2": sic_raw[:2] if len(sic_raw) >= 2 else "",
                "split_hint": 1 if split_hint_cache.get(row["entity_id"], False) else 0,
                "h_by_q": {
                    q: {f"h{h}": (1 if pms[q] >= (h + 2) else 0) for h in TIER2_HORIZONS_LOCKED}
                    for q, _, _ in MULTIQUADRANT_WINDOWS
                },
            }

        s00_unfetched_14 = [em_by_id[r["entity_id"]] for r in by_stratum_unfetched.get("S00_very_complete", [])[:14]]
        s00_meta_full = [_cand_meta(r) for r in s00_unfetched_14]
        s00_meta_w12 = s00_meta_full[:8]
        cand_meta_by_pref = {
            p: [_cand_meta(em_by_id[r["entity_id"]]) for r in by_stratum_unfetched[sid_by_prefix[p]][:4]]
            for p in avail_prefixes
        }

        bp_h1 = {
            q: base_by_s_h1[q] + Counter(m["sid"] for m in s00_meta_full if m["pms"][q] >= 3)
            for q, _, _ in MULTIQUADRANT_WINDOWS
        }
        bp_w12 = {
            q: base_by_s_h1[q] + Counter(m["sid"] for m in s00_meta_w12 if m["pms"][q] >= 3)
            for q, _, _ in MULTIQUADRANT_WINDOWS
        }
        bp_h36 = {
            q: base_by_s_h36[q] + Counter(m["sid"] for m in s00_meta_full if m["pms"][q] >= 38)
            for q, _, _ in MULTIQUADRANT_WINDOWS
        }
        s00_sics = {m["sic2"] for m in s00_meta_full if m["sic2"]}
        s00_f8 = {q: sum(1 for m in s00_meta_full if m["f8"][q]) for q, _, _ in MULTIQUADRANT_WINDOWS}
        s00_4q8 = sum(1 for m in s00_meta_full if m["all4_f8"])
        s00_split_hints = sum(m["split_hint"] for m in s00_meta_full)
        planned_total_fast = 4 + len(s00_meta_full)

        def _evaluate_fast_combo(label, cnts):
            exps_m = []
            for p, cnt in sorted(cnts.items()):
                exps_m.extend(cand_meta_by_pref[p][:cnt])
            q_h1, q_w12, q_h36 = {}, {}, {}
            for q, _, _ in MULTIQUADRANT_WINDOWS:
                b1 = Counter(bp_h1[q])
                b12 = Counter(bp_w12[q])
                b36 = Counter(bp_h36[q])
                for m in exps_m:
                    if m["pms"][q] >= 3:
                        b1[m["sid"]] += 1
                        b12[m["sid"]] += 1
                    if m["pms"][q] >= 38:
                        b36[m["sid"]] += 1
                q_h1[q] = _kish_with_max_weight(b1, pool_train_3a) if b1 else {"n_eff_kish": 0.0, "covered_pool_share": 0.0, "n_covered_strata": 0, "max_w": 0.0, "max_w_stratum": ""}
                q_w12[q] = _kish_with_max_weight(b12, pool_train_3a) if b12 else {"n_eff_kish": 0.0}
                q_h36[q] = _kish_with_max_weight(b36, pool_train_3a) if b36 else {"n_eff_kish": 0.0}
            exp_econ = Counter(m["iso2"] for m in exps_m)
            sics_all = s00_sics | {m["sic2"] for m in exps_m if m["sic2"]}
            exp_hints = sum(m["split_hint"] for m in exps_m)
            exp_h_by_q = {
                q: {
                    f"h{h}": sum(m["h_by_q"][q][f"h{h}"] for m in exps_m)
                    for h in TIER2_HORIZONS_LOCKED
                }
                for q, _, _ in MULTIQUADRANT_WINDOWS
            }
            q_full8 = {
                q: s00_f8[q] + sum(1 for m in exps_m if m["f8"][q])
                for q, _, _ in MULTIQUADRANT_WINDOWS
            }
            q_neffs = [q_h1[q]["n_eff_kish"] for q, _, _ in MULTIQUADRANT_WINDOWS]
            w12_neffs = [q_w12[q]["n_eff_kish"] for q, _, _ in MULTIQUADRANT_WINDOWS]
            h36_neffs = [q_h36[q]["n_eff_kish"] for q, _, _ in MULTIQUADRANT_WINDOWS]
            return {
                "label": label,
                "exploration_stratum_spec": ",".join(f"{sid_by_prefix[p]}:{cnt}" for p, cnt in sorted(cnts.items())),
                "planned_companies_total": planned_total_fast,
                "q1_18_h1_neff": q_h1["Q1_18"]["n_eff_kish"],
                "q3_18_h1_neff": q_h1["Q3_18"]["n_eff_kish"],
                "q1_22_h1_neff": q_h1["Q1_22"]["n_eff_kish"],
                "q3_22_h1_neff": q_h1["Q3_22"]["n_eff_kish"],
                "avg4Q_h1": sum(q_neffs) / 4.0,
                "min4Q_h1": min(q_neffs),
                "avg_w12_h1": sum(w12_neffs) / 4.0,
                "min_w12_h1": min(w12_neffs),
                "avg4Q_h36": sum(h36_neffs) / 4.0,
                "max_w": max(q_h1[q]["max_w"] for q, _, _ in MULTIQUADRANT_WINDOWS),
                "q1_pool": q_h1["Q1_18"]["covered_pool_share"],
                "q3_pool": q_h1["Q3_18"]["covered_pool_share"],
                "n_covered_strata_q1": q_h1["Q1_18"]["n_covered_strata"],
                "n_covered_strata_q3": q_h1["Q3_18"]["n_covered_strata"],
                "exp_months": sum(m["tot_mo"] for m in exps_m),
                "exp_months_sec_era_2009plus": sum(m["mo_2009plus"] for m in exps_m),
                "exp_horizon_reach": exp_h_by_q,
                "delisted_count": sum(m["del"] for m in exps_m),
                "exp_home_economy_iso2": dict(sorted(exp_econ.items())),
                "non_us_fpi_count": sum(m["fpi"] for m in exps_m),
                "all18_2digit_sic_count": len(sics_all),
                "sec_split_tag_hints": {"s00_hints": s00_split_hints, "exp_hints": exp_hints, "total_hints": s00_split_hints + exp_hints},
                "split_tag_hints_total": s00_split_hints + exp_hints,
                "per_q_full_8sec": q_full8,
                "full_4q_8sec": s00_4q8 + sum(1 for m in exps_m if m["all4_f8"]),
                "day2_matches": sum(1 for p in cnts if p in day2_non_s00_set),
            }

        # Exhaustive combinatorial search across ALL available non-VC US strata
        all_combos = []
        if avail_prefixes:
            for combo in combinations_with_replacement(avail_prefixes, 4):
                cnts = Counter(combo)
                if all(unfetched_cnt_by_prefix[p] >= cnt for p, cnt in cnts.items()):
                    lbl = "+".join(f"{cnt}{p[:3]}" for p, cnt in sorted(cnts.items()))
                    all_combos.append(_evaluate_fast_combo(lbl, cnts))

        core6_keys = (
            "avg4Q_h1",
            "min4Q_h1",
            "avg4Q_h36",
            "full_4q_8sec",
            "day2_matches",
            "exp_months",
        )
        full10_keys = (
            "avg4Q_h1",
            "min4Q_h1",
            "avg4Q_h36",
            "q1_pool",
            "q3_pool",
            "exp_months",
            "full_4q_8sec",
            "delisted_count",
            "non_us_fpi_count",
            "day2_matches",
        )
        core6_nondom = _compute_pareto_skyline(all_combos, core6_keys)
        full10_nondom = _compute_pareto_skyline(all_combos, full10_keys)
        for cand in all_combos:
            cand["is_core6_pareto_nondominated"] = cand["label"] in core6_nondom
            cand["is_full10_pareto_nondominated"] = cand["label"] in full10_nondom

        by_label = {c["label"]: c for c in all_combos}
        by_avg = sorted(all_combos, key=lambda c: (-c["avg4Q_h1"], c["label"]))
        by_min = sorted(all_combos, key=lambda c: (-c["min4Q_h1"], c["label"]))
        by_h36 = sorted(all_combos, key=lambda c: (-c["avg4Q_h36"], c["label"]))
        avg_rank_map = {c["label"]: i for i, c in enumerate(by_avg, 1)}
        min_rank_map = {c["label"]: i for i, c in enumerate(by_min, 1)}
        h36_rank_map = {c["label"]: i for i, c in enumerate(by_h36, 1)}
        top10_full4q8_ge15_maxw182 = [
            c for c in by_avg if c["full_4q_8sec"] >= 15 and c["max_w"] <= 182.0 + 1e-12
        ][:10]

        parity_fields = (
            "planned_companies_total",
            "q1_18_h1_neff",
            "q3_18_h1_neff",
            "q1_22_h1_neff",
            "q3_22_h1_neff",
            "avg4Q_h1",
            "min4Q_h1",
            "avg_w12_h1",
            "min_w12_h1",
            "avg4Q_h36",
            "max_w",
            "q1_pool",
            "q3_pool",
            "n_covered_strata_q1",
            "n_covered_strata_q3",
            "exp_months",
            "exp_months_sec_era_2009plus",
            "delisted_count",
            "non_us_fpi_count",
            "all18_2digit_sic_count",
            "split_tag_hints_total",
            "full_4q_8sec",
            "day2_matches",
        )
        for nm, rec in named_candidates.items():
            cmap_lbl = "+".join(
                f"{part.split(':')[1]}{part.split(':')[0][:3]}"
                for part in rec["exploration_stratum_spec"].split(",")
                if ":" in part
            ) if ":" in rec["exploration_stratum_spec"] else f"4{rec['exploration_stratum_spec'][:3]}"
            match_c = by_label.get(cmap_lbl)
            if match_c is not None:
                for pf in parity_fields:
                    if abs(float(rec[pf]) - float(match_c[pf])) > 1e-12:
                        raise ValueError(
                            f"Fast-loop parity mismatch for {nm} ({cmap_lbl}) on {pf}: {rec[pf]} != {match_c[pf]}"
                        )
                rec["exhaustive_label"] = match_c["label"]
                rec["is_core6_pareto_nondominated"] = match_c["is_core6_pareto_nondominated"]
                rec["is_full10_pareto_nondominated"] = match_c["is_full10_pareto_nondominated"]
                rec["rank_avg4Q_h1"] = avg_rank_map[match_c["label"]]
                rec["rank_min4Q_h1"] = min_rank_map[match_c["label"]]
                rec["rank_avg4Q_h36"] = h36_rank_map[match_c["label"]]

        def _build_sched_summary(lbl):
            row = by_label.get(lbl)
            return {
                "label": lbl,
                "present": row is not None,
                "is_core6_pareto_nondominated": row["is_core6_pareto_nondominated"] if row else None,
                "is_full10_pareto_nondominated": row["is_full10_pareto_nondominated"] if row else None,
                "rank_avg4Q_h1": avg_rank_map.get(lbl),
                "rank_min4Q_h1": min_rank_map.get(lbl),
                "rank_avg4Q_h36": h36_rank_map.get(lbl),
                "dominated_by_count_core6": sum(
                    1 for c in all_combos if c["label"] != lbl and _pareto_dominates(c, row, core6_keys)
                ) if row else None,
                "dominated_by_count_full10": sum(
                    1 for c in all_combos if c["label"] != lbl and _pareto_dominates(c, row, full10_keys)
                ) if row else None,
            }

        return {
            "methodology_note": (
                "Plan Section 5.3 defines non-exploration allocation via n_h proportional to N_h^alpha * S_h / sqrt(c_h) using "
                "within-stratum excess-gain dispersion S_h. While non-S00 US strata have n <= 1 observed company, S_h is unestimable "
                "inside those strata, so Stage 4 operationalizes Section 5.3 using Option 3a Kish n_eff (implicitly uniform S_h) paired "
                "with 5 guardrails (4-quadrant/per-quadrant 8/8 SEC completeness vs survivorship bias, h={1,12,36,60} horizon reach, "
                "core-6 and full-10 Pareto frontiers with max_w and company-month depth, home_economy_iso2 + 2-digit SIC diversity, "
                "and Day-2 metadata overlap) under Plan Section 0.2 and D-X05 strictly value-free bookkeeping "
                "(zero price values or raw/stage4_locked_test_prices reads)."
            ),
            "baseline_open_train_quadrants": baseline_open_quadrants,
            "baseline_home_economy_iso2": dict(sorted(baseline_econ.items())),
            "day2_locked_test_metadata_alignment": day2_meta,
            "named_option_a1_candidates_4q": named_candidates,
            "exhaustive_all_us_non_vc_pareto_summary": {
                "n_non_vc_strata_searched": len(avail_prefixes),
                "n_evaluated": len(all_combos),
                "core6_pareto_objectives_all_maximized": list(core6_keys),
                "n_core6_pareto_nondominated": len(core6_nondom),
                "full10_pareto_objectives_all_maximized": list(full10_keys),
                "n_full10_pareto_nondominated": len(full10_nondom),
                "top10_by_avg4Q_h1": by_avg[:10],
                "top5_by_min4Q_h1": by_min[:5],
                "top5_by_avg4Q_h36": by_h36[:5],
                "top10_full4q8_ge15_maxw182": top10_full4q8_ge15_maxw182,
                "alt_u_summary": _build_sched_summary("1S08+1S09+2S20"),
                "alt_u_s14_summary": _build_sched_summary("1S08+1S09+2S14"),
                "top_s14_act_summary": _build_sched_summary("1S06+1S08+2S14"),
            },
        }
    finally:
        if cf_zip is not None:
            cf_zip.close()
        if sub_zip is not None:
            sub_zip.close()


def run_source_feasibility_and_exploration_audit(ctx, repo_root):
    """Suite B (Audit §6 Checks 3 & 4): Registry summary, all-26-stratum frame-wide pre-source delistings (train + locked_test metadata only), microstructure/halted/delisted rates, >=20% anti-skew exploration check, and Grid-Bayes stratum count readiness. Pure given inputs."""
    reg_path = Path(repo_root) / "Final Project" / "AI-designed Investment Models" / "Data pipeline" / "Source registry.tsv"
    by_status, by_keep = {}, {}
    if reg_path.is_file():
        with open(reg_path, encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                st = r.get("status", "unknown")
                kp = r.get("keeping_class", "unknown")
                by_status[st] = by_status.get(st, 0) + 1
                by_keep[kp] = by_keep.get(kp, 0) + 1

    # Frame-wide pre-source delisting audit on BOTH sides (no tickers/entity_ids)
    pre_source_by_stratum = {}
    for r in ctx["entity_master_rows"]:
        sid = r["sampling_stratum_id"]
        jx = r["jurisdiction_exchange"]
        side = r["side"]
        dl = str(r.get("delisting_date") or "").strip()
        cutoff_dl = "2004-01-01" if jx == "TW" else "1999-11-01"
        rec = pre_source_by_stratum.setdefault(
            sid, {"train_total": 0, "test_total": 0, "train_pre_source": 0, "test_pre_source": 0, "min_delist": "", "max_pre_delist": ""}
        )
        if side == "train_company":
            rec["train_total"] += 1
        elif side == "locked_test_company":
            rec["test_total"] += 1
        if dl and dl < cutoff_dl:
            if side == "train_company":
                rec["train_pre_source"] += 1
            elif side == "locked_test_company":
                rec["test_pre_source"] += 1
            if not rec["min_delist"] or dl < rec["min_delist"]:
                rec["min_delist"] = dl
            if not rec["max_pre_delist"] or dl > rec["max_pre_delist"]:
                rec["max_pre_delist"] = dl

    affected_pre_source = {
        sid: v for sid, v in sorted(pre_source_by_stratum.items()) if (v["train_pre_source"] + v["test_pre_source"]) > 0
    }

    # Anti-skew & exploration breakdown among currently fetched/open train companies
    obs_h1 = {r["sampling_stratum_id"]: set() for r in ctx["t2_h1_rows"]}
    for r in ctx["t2_h1_rows"]:
        obs_h1[r["sampling_stratum_id"]].add(r["entity_id"])
    n_vc = len(obs_h1.get("S00_very_complete", set()))
    n_non_vc_tw = sum(len(v) for k, v in obs_h1.items() if k != "S00_very_complete" and "|exchange_group=TW|" in k)
    n_non_vc_us = sum(len(v) for k, v in obs_h1.items() if k != "S00_very_complete" and "|exchange_group=US|" in k)
    n_tot_obs = n_vc + n_non_vc_tw + n_non_vc_us

    # US rate-limited exploration fraction on disk (non-S00 US fetched / total US fetched)
    em_us_tr = [r for r in ctx["entity_master_rows"] if r["side"] == "train_company" and r["jurisdiction_exchange"] == "US"]
    us_disk_vc = sum(1 for r in em_us_tr if r["primary_symbol"].strip().upper() in ctx["fetched_us_syms"] and r["sampling_stratum_id"] == "S00_very_complete")
    us_disk_non_vc = sum(1 for r in em_us_tr if r["primary_symbol"].strip().upper() in ctx["fetched_us_syms"] and r["sampling_stratum_id"] != "S00_very_complete")
    us_disk_tot = us_disk_vc + us_disk_non_vc

    delist_shares_by_h = {}
    for h in TIER2_HORIZONS_LOCKED:
        st_m = ctx["t2_status_by_h"][h]
        tot = sum(st_m.values())
        dl_n = st_m.get("target_delisted_during_hold", 0)
        obs_n = st_m.get("observed_full_month", 0)
        delist_shares_by_h[f"h{h}"] = {
            "total_in_cutoff": tot,
            "observed_full_month": obs_n,
            "delisted_during_hold": dl_n,
            "delisted_share": (dl_n / tot) if tot > 0 else 0.0,
        }

    return {
        "source_registry_summary": {"by_status": by_status, "by_keeping_class": by_keep},
        "pre_source_delisting_all_frame_audit": {
            "total_strata_audited": len(pre_source_by_stratum),
            "affected_strata_any_side": affected_pre_source,
            "note": "Only TW S05_rest has pre-source train entities (50 train + 10 test, Option 3a=161/204); US S11_rest has 0 pre-1999-11 train entities and 1 historical 1997-04-01 locked_test entity (train pool untouched).",
        },
        "entries_microstructure_and_halted_months": ctx["entries_summary"],
        "tier2_q1_delisted_during_hold_by_horizon": delist_shares_by_h,
        "anti_skew_exploration_status": {
            "open_q1_h1_vc_count": n_vc,
            "open_q1_h1_non_vc_tw_count": n_non_vc_tw,
            "open_q1_h1_non_vc_us_count": n_non_vc_us,
            "open_q1_h1_non_vc_share": ((n_non_vc_tw + n_non_vc_us) / n_tot_obs) if n_tot_obs > 0 else 0.0,
            "us_fetched_on_disk_vc": us_disk_vc,
            "us_fetched_on_disk_non_vc": us_disk_non_vc,
            "us_fetched_on_disk_non_vc_share": (us_disk_non_vc / us_disk_tot) if us_disk_tot > 0 else 0.0,
            "us_meets_20pct_exploration_floor": ((us_disk_non_vc / us_disk_tot) >= 0.20) if us_disk_tot > 0 else False,
            "av_free_quota_note": (
                "24 req/day = 12 US companies/day at fixed 2 calls/co (9 S00 + 3 non-very_complete = 25.0%), "
                "or 18 queued under Option A1 adaptive SPLITS (14 S00 + 4 non-very_complete = 22.2%, >= 20% "
                "guaranteed at every stopping point because exploration runs first)."
            ),
        },
        "grid_bayes_prior_readiness": {
            "current_strata_ge_30_in_q1_h1": sum(1 for v in obs_h1.values() if len(v) >= 30),
            "post_tw_s03_contiguous_fill_strata_ge_30": sum(1 for k, v in obs_h1.items() if len(v) >= 30 or k.startswith("S03_rest")),
            "post_tw_s03_plus_us_s00_strata_ge_30": sum(1 for k, v in obs_h1.items() if len(v) >= 30 or k.startswith("S03_rest") or k == "S00_very_complete"),
            "g1_23_requirement_note": "Strict coverage >= 0.88; adding S03_rest (4) and S00_very_complete (5) narrows hierarchical tau_hat_DL uncertainty across US and TW before pooling unsampled US strata.",
        },
    }


def _compute_quantiles_p01_p50_p99(vals):
    """Computes p01, p50, p99 quantiles without emitting min/max extremes (Governance Gate §1.2). Pure function."""
    np, _, _, _ = _require_scientific_stack()
    arr = np.asarray(vals, dtype=np.float64)
    q1, q50, q99 = np.percentile(arr, [1.0, 50.0, 99.0])
    return float(q1), float(q50), float(q99)


def run_feature_redundancy_and_missingness_audit(ctx):
    """Suite C (Audit §6 Check 5, strictly non-peeking on Q1 h=1): computes p01/p50/p99 feature coverage, identifies collinear pairs (|r| >= 0.90), tests Plan §7.2 binary missingness indicators, and checks primary-vs-alternate form stability on the two already-benchmarked families. Pure given context."""
    np, _, _, _ = _require_scientific_stack()
    rows = ctx["t2_h1_rows"]
    em_rows = ctx["entity_master_rows"]
    em_161 = _build_em_161_pool(em_rows)
    n_rows = len(rows)

    cand_cols = [
        c for c in ctx["t2_fieldnames"]
        if c not in NON_FEATURE_NUMERIC_EXCLUDE
        and not c.endswith("_reason")
        and not c.endswith("_flag")
        and not c.endswith("_end")
        and not c.endswith("_start")
        and not c.endswith("_used")
    ]

    is_tw = np.array([r["jurisdiction_exchange"] == "TW" for r in rows], dtype=bool)
    is_us = np.array([r["jurisdiction_exchange"] == "US" for r in rows], dtype=bool)
    n_tw = int(np.sum(is_tw))
    n_us = int(np.sum(is_us))

    # Build bounded column matrix (NaN for missing/non-numeric)
    col_names = []
    col_vecs = []
    col_profiles = []
    for c in cand_cols:
        arr = np.full(n_rows, np.nan, dtype=np.float64)
        for i, r in enumerate(rows):
            fv = _parse_float_opt(r.get(c))
            if fv is not None:
                arr[i] = fv
        valid = np.isfinite(arr)
        n_v = int(np.sum(valid))
        if n_v < 20:
            continue
        p01, p50, p99 = _compute_quantiles_p01_p50_p99(arr[valid])
        col_profiles.append({
            "column": c,
            "n_valid_all": n_v,
            "valid_rate_all": n_v / n_rows,
            "valid_rate_tw": int(np.sum(valid & is_tw)) / max(1, n_tw),
            "valid_rate_us": int(np.sum(valid & is_us)) / max(1, n_us),
            "p01": p01,
            "p50": p50,
            "p99": p99,
        })
        if float(np.std(arr[valid])) > 1e-12:
            col_names.append(c)
            col_vecs.append(arr)

    # Pairwise Pearson correlations (strictly non-peeking, n_overlap >= 100)
    M = np.column_stack(col_vecs) if col_vecs else np.zeros((n_rows, 0), dtype=np.float64)
    k_cols = len(col_names)
    high_corr_pairs = []
    for i in range(k_cols):
        vi = M[:, i]
        fi = np.isfinite(vi)
        for j in range(i + 1, k_cols):
            both = fi & np.isfinite(M[:, j])
            n_b = int(np.sum(both))
            if n_b < 100:
                continue
            xi = vi[both]
            xj = M[both, j]
            sdi = float(np.std(xi))
            sdj = float(np.std(xj))
            if sdi < 1e-12 or sdj < 1e-12:
                continue
            r_val = float(np.corrcoef(xi, xj)[0, 1])
            if math.isfinite(r_val) and abs(r_val) >= 0.90:
                high_corr_pairs.append({
                    "col_a": col_names[i],
                    "col_b": col_names[j],
                    "n_overlap": n_b,
                    "pearson_r": r_val,
                    "abs_r": abs(r_val),
                })
    high_corr_pairs.sort(key=lambda d: (-d["abs_r"], d["col_a"], d["col_b"]))

    # Plan Section 7.2 binary missingness-indicator diagnostic under Option 2A & 3a vs 3b
    eids = [r["entity_id"] for r in rows]
    uniq_eids = sorted(set(eids))
    dp_3a = compute_realized_stratum_ipw_weights(uniq_eids, em_161, side="train_company")["draw_prob_by_company"]
    dp_3b = compute_realized_stratum_ipw_weights(uniq_eids, em_rows, side="train_company")["draw_prob_by_company"]
    m_arr = np.array([float(r["m_direction"]) for r in rows], dtype=np.float64)
    w_arr = np.array([float(r["w_gap"]) for r in rows], dtype=np.float64)
    co_folds = build_company_split_folds(rows)
    tb_folds = build_purged_time_block_folds(rows, tier="tier2", horizon_months=1)

    missingness_results = []
    for m_id, check_cols in MISSINGNESS_DIAG_SPECS:
        ind = np.array(
            [[1.0 if any(_parse_float_opt(r.get(c)) is None for c in check_cols) else 0.0] for r in rows],
            dtype=np.float64,
        )
        n_miss = int(np.sum(ind > 0.5))
        if n_miss < 20 or n_miss > (n_rows - 20):
            continue
        ev_tb_3a = evaluate_cv_model_pair(ind, m_arr, w_arr, eids, tb_folds, dp_3a, m_distribution="student_t")
        ev_tb_3b = evaluate_cv_model_pair(ind, m_arr, w_arr, eids, tb_folds, dp_3b, m_distribution="student_t")
        ev_co_3a = evaluate_cv_model_pair(ind, m_arr, w_arr, eids, co_folds, dp_3a, m_distribution="student_t")
        missingness_results.append({
            "missingness_flag_id": m_id,
            "source_columns": list(check_cols),
            "n_missing_rows": n_miss,
            "missing_rate": n_miss / n_rows,
            "tb_gain_option3a_161": ev_tb_3a["gain_ipw"],
            "tb_se_co_3a": ev_tb_3a["se_company_ipw"],
            "tb_se_fold_3a": ev_tb_3a["se_fold_block"],
            "tb_gain_option3b_211": ev_tb_3b["gain_ipw"],
            "co_gain_option3a_161": ev_co_3a["gain_ipw"],
            "co_se_co_3a": ev_co_3a["se_company_ipw"],
        })

    # Comparable-form stability check strictly on already-benchmarked families (lag1_w_gap & shares_payouts)
    form_stability = []
    for fid, cols, lvl in (
        ("positive_control_lag1_w_gap", ("lag1_w_gap",), "entry"),
        ("shares_payouts", CANDIDATE_SPEC_BY_ID["shares_payouts"]["columns"], "company"),
    ):
        rec_f = {"family_id": fid, "forms": {}}
        for f_mode in ("primary", "alternate"):
            k_idx, X_f, _ = extract_family_dataset(rows, cols, level=lvl, form_mode=f_mode, tier="tier2")
            sub = [rows[i] for i in k_idx]
            sub_eids = [r["entity_id"] for r in sub]
            sub_m = np.array([float(r["m_direction"]) for r in sub], dtype=np.float64)
            sub_w = np.array([float(r["w_gap"]) for r in sub], dtype=np.float64)
            sub_tb = build_purged_time_block_folds(sub, tier="tier2", horizon_months=1)
            sub_co = build_company_split_folds(sub)
            dp_s3a = compute_realized_stratum_ipw_weights(sorted(set(sub_eids)), em_161, side="train_company")["draw_prob_by_company"]
            dp_s3b = compute_realized_stratum_ipw_weights(sorted(set(sub_eids)), em_rows, side="train_company")["draw_prob_by_company"]
            ev_tb3a = evaluate_cv_model_pair(X_f, sub_m, sub_w, sub_eids, sub_tb, dp_s3a, m_distribution="student_t")
            ev_tb3b = evaluate_cv_model_pair(X_f, sub_m, sub_w, sub_eids, sub_tb, dp_s3b, m_distribution="student_t")
            ev_co3a = evaluate_cv_model_pair(X_f, sub_m, sub_w, sub_eids, sub_co, dp_s3a, m_distribution="student_t")
            rec_f["forms"][f_mode] = {
                "n_rows": len(sub),
                "n_companies": len(set(sub_eids)),
                "tb_gain_option3a_161": ev_tb3a["gain_ipw"],
                "tb_gain_m_3a": ev_tb3a["gain_m_ipw"],
                "tb_gain_w_3a": ev_tb3a["gain_w_ipw"],
                "tb_gain_option3b_211": ev_tb3b["gain_ipw"],
                "co_gain_option3a_161": ev_co3a["gain_ipw"],
            }
        form_stability.append(rec_f)

    return {
        "n_rows_q1_h1": n_rows,
        "n_numeric_features_profiled": len(col_profiles),
        "feature_profiles": col_profiles,
        "collinear_pairs_abs_r_ge_090": high_corr_pairs,
        "missingness_mechanism_option2a": missingness_results,
        "benchmarked_form_stability_option2a": form_stability,
    }


def _fit_ridge_t_linear(X_tr, m_tr, df_m, ridge_lambda=10.0):
    """Fits standardized Student-t linear regression at fixed `df_m` with ridge penalty matching Option 2A. Pure function."""
    np, _, _, _ = _require_scientific_stack()
    n = int(m_tr.shape[0])
    p = int(X_tr.shape[1]) if X_tr.ndim == 2 else 1
    if p > 0:
        Xa = X_tr if X_tr.ndim == 2 else X_tr.reshape(n, 1)
        mu_x = Xa.mean(axis=0)
        sd_x = np.where(Xa.std(axis=0) < 1e-12, 1.0, Xa.std(axis=0))
        Z = (Xa - mu_x[None, :]) / sd_x[None, :]
        A = np.column_stack([np.ones(n, dtype=np.float64), Z])
    else:
        mu_x = np.zeros(0, dtype=np.float64)
        sd_x = np.ones(0, dtype=np.float64)
        A = np.ones((n, 1), dtype=np.float64)
    reg = np.zeros((p + 1, p + 1), dtype=np.float64)
    if p > 0 and ridge_lambda > 0.0:
        reg[1:, 1:] = float(ridge_lambda) * np.eye(p, dtype=np.float64)
    beta, scale_sq = _fit_student_t_em_fixed_df(A, m_tr, float(df_m), reg=reg, var_floor=DEFAULT_VAR_FLOOR)
    return mu_x, sd_x, beta, scale_sq


def _fit_multi_scale_student_t_on_train(S_tr_std, res_tr, init_df=5.0, init_a0=-2.5, init_a1=0.0):
    """Fits Student-t scale model sigma(S) = exp(clip(a0 + S @ a, -6, 2)) jointly with log(df) via L-BFGS-B and tiny 1e-4 slope regularization. Pure function."""
    np, sp_stats, sp_opt, _ = _require_scientific_stack()
    k = int(S_tr_std.shape[1])
    x0 = np.zeros(2 + k, dtype=np.float64)
    x0[0] = math.log(min(200.0, max(2.1, float(init_df))))
    x0[1] = float(init_a0)
    if k >= 1:
        x0[2] = float(init_a1)
    bounds = [(math.log(2.1), math.log(200.0)), (-6.0, 2.0)] + [(-2.5, 2.5)] * k

    def _nll(params):
        df = math.exp(float(params[0]))
        a0 = float(params[1])
        a_vec = params[2:]
        lin = np.clip(a0 + (S_tr_std @ a_vec), -6.0, 2.0)
        sc = np.exp(lin)
        val = -float(np.mean(sp_stats.t.logpdf(res_tr, df=df, loc=0.0, scale=sc)))
        val += 1e-4 * float(np.sum(a_vec * a_vec))
        return val if math.isfinite(val) else 1e12

    opt = sp_opt.minimize(_nll, x0=x0, method="L-BFGS-B", bounds=bounds)
    if np.all(np.isfinite(opt.x)) and math.isfinite(opt.fun):
        return math.exp(float(opt.x[0])), float(opt.x[1]), np.array(opt.x[2:], dtype=np.float64)
    fallback_a = np.zeros(k, dtype=np.float64)
    if k >= 1:
        fallback_a[0] = float(init_a1)
    return float(init_df), float(init_a0), fallback_a


def _group_subgroup_masks(sub_rows):
    """Builds non-overlapping & diagnostic subgroup masks on open Q1 evaluation rows (zero entity_id emission). Pure function."""
    np, _, _, _ = _require_scientific_stack()
    sids = [r["sampling_stratum_id"] for r in sub_rows]
    jxs = [r["jurisdiction_exchange"] for r in sub_rows]
    bms = [r["buy_month"] for r in sub_rows]
    masks = {
        "all": np.ones(len(sub_rows), dtype=bool),
        "s05_delisted": np.array([s == S05_STRATUM_ID for s in sids], dtype=bool),
        "active_tw_s02_s04": np.array([j == "TW" and s != S05_STRATUM_ID for j, s in zip(jxs, sids)], dtype=bool),
        "us_all": np.array([j == "US" for j in jxs], dtype=bool),
        "twse_limit_pct7_le_2015_05": np.array([j == "TW" and b <= "2015-05" for j, b in zip(jxs, bms)], dtype=bool),
        "twse_limit_pct10_ge_2015_06": np.array([j == "TW" and b >= "2015-06" for j, b in zip(jxs, bms)], dtype=bool),
        "regime_2004_2007": np.array(["2004-01" <= b <= "2007-12" for b in bms], dtype=bool),
        "regime_2008_2009_gfc": np.array(["2008-01" <= b <= "2009-12" for b in bms], dtype=bool),
        "regime_2010_2011": np.array(["2010-01" <= b <= "2011-12" for b in bms], dtype=bool),
        "regime_2012_2017": np.array(["2012-01" <= b <= "2017-12" for b in bms], dtype=bool),
        "regime_2018": np.array(["2018-01" <= b <= "2018-12" for b in bms], dtype=bool),
    }
    return {k: v for k, v in masks.items() if int(np.sum(v)) >= 20}


def _evaluate_ablation_scope(scope_rows, entity_master_rows, em_161, *, master_seed, scope_tag, run_mlps=True):
    """Runs controlled M0-M4 predictive-mitigation ablations on identical complete-case company/row sets inside `scope_rows` under Option 3a (161, primary) & Option 3b (211, sensitivity). Pure given inputs."""
    np, sp_stats, _, MLPRegressor = _require_scientific_stack()
    k_idx, X_mat, _ = extract_family_dataset(scope_rows, ABLATION_BENCHMARK_COLS, level="company", form_mode="primary", tier="tier2")
    sub = [scope_rows[i] for i in k_idx]
    if len(sub) < 40:
        return {"status": "insufficient_rows", "n_rows": len(sub)}

    m_vec = np.array([float(r["m_direction"]) for r in sub], dtype=np.float64)
    w_vec = np.array([float(r["w_gap"]) for r in sub], dtype=np.float64)
    lagw_log = np.log(np.maximum(np.array([float(r["lag1_w_gap"]) for r in sub], dtype=np.float64), 1e-4))
    abs_lagm = np.abs(np.array([float(r["lag1_m_direction"]) for r in sub], dtype=np.float64))
    eids = [r["entity_id"] for r in sub]
    uniq_cos = sorted(set(eids))
    dp_3a = compute_realized_stratum_ipw_weights(uniq_cos, em_161, side="train_company")["draw_prob_by_company"]
    dp_3b = compute_realized_stratum_ipw_weights(uniq_cos, entity_master_rows, side="train_company")["draw_prob_by_company"]
    sg_masks = _group_subgroup_masks(sub)
    base_seed = derive_stream_seed_int(str(master_seed), f"ablation_v1|{scope_tag}") % (2 ** 31 - 1)
    mc_rng = np.random.default_rng(derive_stream_seed_int(str(master_seed), f"m4_mc_pit|{scope_tag}"))

    causal_specs = [
        ("M0_intercept", 0.0, 0),
        ("M0_ridge10", 1.0, 6),
        ("M1a_pred_heterosk_lagw", 2.0, 6),
        ("M1b_pred_heterosk_multi", 2.5, 6),
        ("M3_pred_heterosk_hurdle_log_t", 2.5, 6),
    ]
    if run_mlps:
        causal_specs.extend([
            ("M2a_hybrid_lin_m_mlp8_w", 3.0, 6),
            ("M2b_full_mlp8_heterosk", 4.0, 6),
            ("M2c_full_mlp8_homosk", 4.0, 6),
        ])
    all_specs = causal_specs + [("M4_factorized_joint_t", 3.0, 6)]
    all_mids = [s[0] for s in all_specs]
    cost_map = {s[0]: (s[1], s[2]) for s in all_specs}

    # Exact m/w ratio geometry diagnostic (explaining why scale-coupled m|w is platykurtic)
    pos_all = w_vec > 0.0
    r_mw = m_vec[pos_all] / w_vec[pos_all]
    r_q = np.percentile(r_mw, [1.0, 5.0, 25.0, 50.0, 75.0, 95.0, 99.0])
    geometry_diag = {
        "n_pos_w_rows": int(np.sum(pos_all)),
        "share_abs_m_over_w_le_050": float(np.mean(np.abs(r_mw) <= 0.50)),
        "share_abs_m_over_w_le_025": float(np.mean(np.abs(r_mw) <= 0.25)),
        "m_over_w_p01_p05_p25_p50_p75_p95_p99": [float(x) for x in r_q],
        "m_excess_kurtosis": float(sp_stats.kurtosis(m_vec, fisher=True)),
        "m_over_w_excess_kurtosis": float(sp_stats.kurtosis(r_mw, fisher=True)),
    }

    splits_out = {}
    for split_name, folds in (
        ("purged_time_block", build_purged_time_block_folds(sub, tier="tier2", horizon_months=1)),
        ("company_split", build_company_split_folds(sub)),
    ):
        fold_preds = {mid: [] for mid in all_mids}
        pits_m = {mid: {} for mid in all_mids}
        pits_w = {mid: [] for mid in all_mids}
        te_idx_all = []
        diag_params = {"m1a_df": [], "m1a_a1": [], "m3_df_w": [], "m4_df_c": [], "m4_a1": [], "m4_gamma": []}

        # Track 5-seed robustness for M2a, M2b, M2c
        mlp_seeds = range(5) if run_mlps else ()
        mlp_seed_folds = {mid: {sd_i: [] for sd_i in mlp_seeds} for mid in ("M2a_hybrid_lin_m_mlp8_w", "M2b_full_mlp8_heterosk", "M2c_full_mlp8_homosk")}

        for fld_i, fld in enumerate(folds):
            tr, te = fld["train_mask"], fld["test_mask"]
            te_idxs = np.flatnonzero(te)
            tr_idxs = np.flatnonzero(tr)
            te_idx_all.append(te_idxs)

            X_tr, X_te = X_mat[tr], X_mat[te]
            m_tr, m_te = m_vec[tr], m_vec[te]
            w_tr, w_te = w_vec[tr], w_vec[te]
            lw_tr, lw_te = lagw_log[tr], lagw_log[te]
            alm_tr, alm_te = abs_lagm[tr], abs_lagm[te]
            pos_tr = w_tr > 0.0
            pos_te = w_te > 0.0
            z_tr_pos = np.log(w_tr[pos_tr])
            n_tr = len(m_tr)
            n_te = len(m_te)

            # Standardize X strictly on tr
            mu_x = X_tr.mean(axis=0)
            sd_x = np.where(X_tr.std(axis=0) < 1e-12, 1.0, X_tr.std(axis=0))
            Z_tr = (X_tr - mu_x[None, :]) / sd_x[None, :]
            Z_te = (X_te - mu_x[None, :]) / sd_x[None, :]

            # Standardize lagw_log strictly on tr
            lw_mu = float(np.mean(lw_tr))
            lw_sd = max(float(np.std(lw_tr)), 1e-6)
            zlw_tr = (lw_tr - lw_mu) / lw_sd
            zlw_te = (lw_te - lw_mu) / lw_sd

            # Fit fold df for M0 / M1 linear Option 2A
            fold_df = _estimate_fold_student_t_df(m_tr)

            # Shared Hurdle-LogNormal(w | X) with ridge_lambda=10.0
            mod_r10 = fit_hurdle_lognormal_joint(X_tr, m_tr, w_tr, ridge_lambda=10.0, m_distribution="student_t", fixed_m_df=fold_df)
            sc_r10 = score_hurdle_lognormal_joint(mod_r10, X_te, m_te, w_te)
            sc_r10_tr = score_hurdle_lognormal_joint(mod_r10, X_tr, m_tr, w_tr)
            p0_tr = float(mod_r10["p0_hat"])
            pred_z_tr_all = _predict_ols_vector(X_tr, mod_r10["mu_x"], mod_r10["sd_x"], mod_r10["beta_z"])
            pred_z_te_all = _predict_ols_vector(X_te, mod_r10["mu_x"], mod_r10["sd_x"], mod_r10["beta_z"])
            sd_z_r10 = math.sqrt(float(mod_r10["var_z"]))

            def _w_pit_normal(pz, sdz):
                if not np.any(pos_te):
                    return np.empty(0, dtype=np.float64)
                return sp_stats.norm.cdf(np.log(w_te[pos_te]), loc=pz[pos_te], scale=sdz)

            # 1. M0_intercept
            mod_int = fit_hurdle_lognormal_joint(np.zeros((n_tr, 0)), m_tr, w_tr, ridge_lambda=10.0, m_distribution="student_t", fixed_m_df=fold_df)
            sc_int = score_hurdle_lognormal_joint(mod_int, np.zeros((n_te, 0)), m_te, w_te)
            pit_m_int = sp_stats.t.cdf(m_te - sc_int["pred_m"], df=fold_df, loc=0.0, scale=math.sqrt(float(mod_int["var_m"])))
            fold_preds["M0_intercept"].append({"te_idxs": te_idxs, "joint_log10": sc_int["joint_log10"], "m_log10": sc_int["m_log10"], "w_log10": sc_int["w_log10"], "pred_m": sc_int["pred_m"], "act_m": m_te})
            pits_m["M0_intercept"].setdefault("arr", []).append(pit_m_int)
            pits_w["M0_intercept"].append(_w_pit_normal(np.full(n_te, float(mod_int["beta_z"][0])), math.sqrt(float(mod_int["var_z"]))))

            # 2. M0_ridge10
            pit_m_r10 = sp_stats.t.cdf(m_te - sc_r10["pred_m"], df=fold_df, loc=0.0, scale=math.sqrt(float(mod_r10["var_m"])))
            fold_preds["M0_ridge10"].append({"te_idxs": te_idxs, "joint_log10": sc_r10["joint_log10"], "m_log10": sc_r10["m_log10"], "w_log10": sc_r10["w_log10"], "pred_m": sc_r10["pred_m"], "act_m": m_te})
            pits_m["M0_ridge10"].setdefault("arr", []).append(pit_m_r10)
            pits_w["M0_ridge10"].append(_w_pit_normal(pred_z_te_all, sd_z_r10))

            # 3. M1a_pred_heterosk_lagw
            res_r10_tr = m_tr - sc_r10_tr["pred_m"]
            df_m1a, a0_m1a, a1_m1a = _fit_scale_coupled_student_t_on_train(zlw_tr, res_r10_tr)
            diag_params["m1a_df"].append(df_m1a)
            diag_params["m1a_a1"].append(a1_m1a)
            sc_te_m1a = np.exp(np.clip(a0_m1a + a1_m1a * zlw_te, -6.0, 2.0))
            ll_m1a = _student_t_log10_pdf(m_te - sc_r10["pred_m"], df_m1a, sc_te_m1a * sc_te_m1a)
            pit_m1a = sp_stats.t.cdf(m_te - sc_r10["pred_m"], df=df_m1a, loc=0.0, scale=sc_te_m1a)
            j_m1a = ll_m1a + sc_r10["w_log10"]
            fold_preds["M1a_pred_heterosk_lagw"].append({"te_idxs": te_idxs, "joint_log10": j_m1a, "m_log10": ll_m1a, "w_log10": sc_r10["w_log10"], "pred_m": sc_r10["pred_m"], "act_m": m_te})
            pits_m["M1a_pred_heterosk_lagw"].setdefault("arr", []).append(pit_m1a)
            pits_w["M1a_pred_heterosk_lagw"].append(_w_pit_normal(pred_z_te_all, sd_z_r10))

            # 4. M1b_pred_heterosk_multi (3 causal scale features: z_lagw, pred_z(X), |lag1_m_direction|)
            pz_mu, pz_sd = float(np.mean(pred_z_tr_all)), max(float(np.std(pred_z_tr_all)), 1e-6)
            alm_mu, alm_sd = float(np.mean(alm_tr)), max(float(np.std(alm_tr)), 1e-6)
            S_tr = np.column_stack([zlw_tr, (pred_z_tr_all - pz_mu) / pz_sd, (alm_tr - alm_mu) / alm_sd])
            S_te = np.column_stack([zlw_te, (pred_z_te_all - pz_mu) / pz_sd, (alm_te - alm_mu) / alm_sd])
            df_m1b, a0_m1b, av_m1b = _fit_multi_scale_student_t_on_train(S_tr, res_r10_tr, init_df=df_m1a, init_a0=a0_m1a, init_a1=a1_m1a)
            sc_te_m1b = np.exp(np.clip(a0_m1b + (S_te @ av_m1b), -6.0, 2.0))
            ll_m1b = _student_t_log10_pdf(m_te - sc_r10["pred_m"], df_m1b, sc_te_m1b * sc_te_m1b)
            pit_m1b = sp_stats.t.cdf(m_te - sc_r10["pred_m"], df=df_m1b, loc=0.0, scale=sc_te_m1b)
            j_m1b = ll_m1b + sc_r10["w_log10"]
            fold_preds["M1b_pred_heterosk_multi"].append({"te_idxs": te_idxs, "joint_log10": j_m1b, "m_log10": ll_m1b, "w_log10": sc_r10["w_log10"], "pred_m": sc_r10["pred_m"], "act_m": m_te})
            pits_m["M1b_pred_heterosk_multi"].setdefault("arr", []).append(pit_m1b)
            pits_w["M1b_pred_heterosk_multi"].append(_w_pit_normal(pred_z_te_all, sd_z_r10))

            # 5. M3_pred_heterosk_hurdle_log_t (M1a Student-t(m) + Hurdle-LogStudent-t(w))
            res_z_tr = z_tr_pos - pred_z_tr_all[pos_tr]
            df_w, loc_w, sc_w = _fit_student_t_residuals_clamped(res_z_tr)
            diag_params["m3_df_w"].append(df_w)
            ll_w_t = np.full(n_te, math.log10(p0_tr), dtype=np.float64)
            pit_w_t = np.empty(int(np.sum(pos_te)), dtype=np.float64)
            if np.any(pos_te):
                z_obs = np.log(w_te[pos_te])
                ll_w_t[pos_te] = math.log10(1.0 - p0_tr) + (-z_obs + sp_stats.t.logpdf(z_obs, df=df_w, loc=pred_z_te_all[pos_te] + loc_w, scale=sc_w)) / LN10
                pit_w_t = sp_stats.t.cdf(z_obs, df=df_w, loc=pred_z_te_all[pos_te] + loc_w, scale=sc_w)
            j_m3 = ll_m1a + ll_w_t
            fold_preds["M3_pred_heterosk_hurdle_log_t"].append({"te_idxs": te_idxs, "joint_log10": j_m3, "m_log10": ll_m1a, "w_log10": ll_w_t, "pred_m": sc_r10["pred_m"], "act_m": m_te})
            pits_m["M3_pred_heterosk_hurdle_log_t"].setdefault("arr", []).append(pit_m1a)
            pits_w["M3_pred_heterosk_hurdle_log_t"].append(pit_w_t)

            # 6. M2a / M2b / M2c (5-seed regularized MLP(8, alpha=1.0) runs strictly inside inner 80/20 company split of tr)
            if run_mlps:
                tr_cos = sorted({eids[int(i)] for i in tr_idxs})
                val_cos = {c for idx_c, c in enumerate(tr_cos) if (idx_c % 5) == 0}
                inner_val = np.array([eids[int(i)] in val_cos for i in tr_idxs], dtype=bool)
                if int(np.sum(inner_val)) < 20 or int(np.sum(~inner_val)) < 40:
                    inner_val = (np.arange(len(tr_idxs)) % 5) == 0
                inner_tr = ~inner_val
                Z_itr, m_itr, w_itr = Z_tr[inner_tr], m_tr[inner_tr], w_tr[inner_tr]
                Z_ival, m_ival, w_ival = Z_tr[inner_val], m_tr[inner_val], w_tr[inner_val]
                pos_itr, pos_ival = w_itr > 0.0, w_ival > 0.0
                p0_itr = (len(w_itr) - int(np.sum(pos_itr)) + 0.5) / (len(w_itr) + 1.0)
                zlw_ival = zlw_tr[inner_val]

                for sd_i in mlp_seeds:
                    s_off = sd_i * 1000
                    mlp_m = MLPRegressor(
                        hidden_layer_sizes=(8,), activation="relu", alpha=1.0, max_iter=MAX_MLP_ITER,
                        early_stopping=True, validation_fraction=0.15, random_state=int(base_seed + s_off + fld_i),
                    )
                    mlp_z = MLPRegressor(
                        hidden_layer_sizes=(8,), activation="relu", alpha=1.0, max_iter=MAX_MLP_ITER,
                        early_stopping=True, validation_fraction=0.15, random_state=int(base_seed + s_off + 500 + fld_i),
                    )
                    mlp_m.fit(Z_itr, m_itr)
                    mlp_z.fit(Z_itr[pos_itr], np.log(w_itr[pos_itr]))
                    pm_val = mlp_m.predict(Z_ival)
                    res_m_val = m_ival - pm_val
                    pm_te_mlp = mlp_m.predict(Z_te)
                    pz_te_mlp = mlp_z.predict(Z_te)
                    if int(np.sum(pos_ival)) >= 5:
                        z_res_val = np.log(w_ival[pos_ival]) - mlp_z.predict(Z_ival[pos_ival])
                    else:
                        z_res_val = np.log(w_itr[pos_itr]) - mlp_z.predict(Z_itr[pos_itr])
                    sd_z_mlp = max(math.sqrt(max(float(np.mean(z_res_val ** 2)), DEFAULT_VAR_FLOOR)), 1e-6)
                    ll_w_mlp = np.full(n_te, math.log10(p0_itr), dtype=np.float64)
                    pit_w_mlp = np.empty(int(np.sum(pos_te)), dtype=np.float64)
                    if np.any(pos_te):
                        z_obs = np.log(w_te[pos_te])
                        ll_w_mlp[pos_te] = math.log10(1.0 - p0_itr) + (-z_obs + sp_stats.norm.logpdf(z_obs, loc=pz_te_mlp[pos_te], scale=sd_z_mlp)) / LN10
                        pit_w_mlp = sp_stats.norm.cdf(z_obs, loc=pz_te_mlp[pos_te], scale=sd_z_mlp)

                    # M2a: hybrid linear M1a m + MLP w
                    frec_2a = {"te_idxs": te_idxs, "joint_log10": ll_m1a + ll_w_mlp, "m_log10": ll_m1a, "w_log10": ll_w_mlp, "pred_m": sc_r10["pred_m"], "act_m": m_te}
                    mlp_seed_folds["M2a_hybrid_lin_m_mlp8_w"][sd_i].append(frec_2a)
                    if sd_i == 0:
                        fold_preds["M2a_hybrid_lin_m_mlp8_w"].append(frec_2a)
                        pits_m["M2a_hybrid_lin_m_mlp8_w"].setdefault("arr", []).append(pit_m1a)
                        pits_w["M2a_hybrid_lin_m_mlp8_w"].append(pit_w_mlp)

                    # M2b: full MLP8 heteroskedastic m (inner-val Student-t scale on lag1_w_gap) + MLP w
                    df_2b, a0_2b, a1_2b = _fit_scale_coupled_student_t_on_train(zlw_ival, res_m_val)
                    sc_te_2b = np.exp(np.clip(a0_2b + a1_2b * zlw_te, -6.0, 2.0))
                    ll_m2b = _student_t_log10_pdf(m_te - pm_te_mlp, df_2b, sc_te_2b * sc_te_2b)
                    pit_m2b = sp_stats.t.cdf(m_te - pm_te_mlp, df=df_2b, loc=0.0, scale=sc_te_2b)
                    frec_2b = {"te_idxs": te_idxs, "joint_log10": ll_m2b + ll_w_mlp, "m_log10": ll_m2b, "w_log10": ll_w_mlp, "pred_m": pm_te_mlp, "act_m": m_te}
                    mlp_seed_folds["M2b_full_mlp8_heterosk"][sd_i].append(frec_2b)
                    if sd_i == 0:
                        fold_preds["M2b_full_mlp8_heterosk"].append(frec_2b)
                        pits_m["M2b_full_mlp8_heterosk"].setdefault("arr", []).append(pit_m2b)
                        pits_w["M2b_full_mlp8_heterosk"].append(pit_w_mlp)

                    # M2c: full MLP8 homoskedastic inner-val Student-t scale (Point 3 #1 baseline)
                    df_2c, loc_2c, sc_2c = _fit_student_t_residuals_clamped(res_m_val)
                    ll_m2c = sp_stats.t.logpdf(m_te - pm_te_mlp, df=df_2c, loc=loc_2c, scale=sc_2c) / LN10
                    pit_m2c = sp_stats.t.cdf(m_te - pm_te_mlp, df=df_2c, loc=loc_2c, scale=sc_2c)
                    frec_2c = {"te_idxs": te_idxs, "joint_log10": ll_m2c + ll_w_mlp, "m_log10": ll_m2c, "w_log10": ll_w_mlp, "pred_m": pm_te_mlp, "act_m": m_te}
                    mlp_seed_folds["M2c_full_mlp8_homosk"][sd_i].append(frec_2c)
                    if sd_i == 0:
                        fold_preds["M2c_full_mlp8_homosk"].append(frec_2c)
                        pits_m["M2c_full_mlp8_homosk"].setdefault("arr", []).append(pit_m2c)
                        pits_w["M2c_full_mlp8_homosk"].append(pit_w_mlp)

            # 7. M4_factorized_joint_t: p(w | X) * p(m | w, X) with MC-marginalized predictive PIT
            pred_m_pos = sc_r10_tr["pred_m"][pos_tr]
            res_m_pos = m_tr[pos_tr] - pred_m_pos
            dz_pos = z_tr_pos - pred_z_tr_all[pos_tr]
            denom_dz = float(np.dot(dz_pos, dz_pos))
            gamma_4 = float(np.dot(dz_pos, res_m_pos) / denom_dz) if denom_dz > 1e-12 else 0.0
            res_after_lin = res_m_pos - gamma_4 * dz_pos
            zm_4 = float(np.mean(z_tr_pos))
            zs_4 = max(float(np.std(z_tr_pos)), 1e-6)
            dz_std_4 = (z_tr_pos - zm_4) / zs_4
            df_c4, a0_c4, a1_c4 = _fit_scale_coupled_student_t_on_train(dz_std_4, res_after_lin)
            diag_params["m4_df_c"].append(df_c4)
            diag_params["m4_a1"].append(a1_c4)
            diag_params["m4_gamma"].append(gamma_4)

            ll_m4 = np.array(sc_r10["m_log10"], dtype=np.float64)
            if np.any(pos_te):
                z_obs_te = np.log(w_te[pos_te])
                loc_pos_te = sc_r10["pred_m"][pos_te] + gamma_4 * (z_obs_te - pred_z_te_all[pos_te])
                sc_pos_te = np.exp(np.clip(a0_c4 + a1_c4 * ((z_obs_te - zm_4) / zs_4), -6.0, 2.0))
                ll_m4[pos_te] = sp_stats.t.logpdf(m_te[pos_te], df=df_c4, loc=loc_pos_te, scale=sc_pos_te) / LN10

            # Marginalized causal predictive PIT via MAX_MC_M4_DRAWS of w ~ Hurdle-LogNormal(X_te)
            # Zero draws use marginal Student-t CDF; positive draws integrate over conditional Student-t CDF
            u_is_zero = mc_rng.random((n_te, MAX_MC_M4_DRAWS)) < p0_tr
            z_mc = pred_z_te_all[:, None] + sd_z_r10 * mc_rng.normal(0.0, 1.0, size=(n_te, MAX_MC_M4_DRAWS))
            loc_mc = sc_r10["pred_m"][:, None] + gamma_4 * (z_mc - pred_z_te_all[:, None])
            sc_mc = np.exp(np.clip(a0_c4 + a1_c4 * ((z_mc - zm_4) / zs_4), -6.0, 2.0))
            cdf_pos_mc = sp_stats.t.cdf(m_te[:, None], df=df_c4, loc=loc_mc, scale=sc_mc)
            cdf_marg_mc = np.broadcast_to(pit_m_r10[:, None], (n_te, MAX_MC_M4_DRAWS))
            pit_m4_marg = np.mean(np.where(u_is_zero, cdf_marg_mc, cdf_pos_mc), axis=1)

            fold_preds["M4_factorized_joint_t"].append({"te_idxs": te_idxs, "joint_log10": ll_m4 + sc_r10["w_log10"], "m_log10": ll_m4, "w_log10": sc_r10["w_log10"], "pred_m": sc_r10["pred_m"], "act_m": m_te})
            pits_m["M4_factorized_joint_t"].setdefault("arr", []).append(pit_m4_marg)
            pits_w["M4_factorized_joint_t"].append(_w_pit_normal(pred_z_te_all, sd_z_r10))

        # Aggregate scores across Option 3a (161) and Option 3b (211), plus G1-19 cheapest-within-50% ladder
        te_concat = np.concatenate(te_idx_all)
        ref_3a, ref_co_3a = _aggregate_cv_model_scores(fold_preds["M0_intercept"], eids, dp_3a)
        ref_3b, ref_co_3b = _aggregate_cv_model_scores(fold_preds["M0_intercept"], eids, dp_3b)

        models_summary = {}
        cands_3a, cands_3b = [], []
        for mid in all_mids:
            a3a, co_m_3a = _aggregate_cv_model_scores(
                fold_preds[mid], eids, dp_3a, ref_fold_ipw=ref_3a["fold_ipw_scores"], ref_company_means=ref_co_3a
            )
            a3b, co_m_3b = _aggregate_cv_model_scores(
                fold_preds[mid], eids, dp_3b, ref_fold_ipw=ref_3b["fold_ipw_scores"], ref_company_means=ref_co_3b
            )
            cr, nf = cost_map[mid]
            rec_cand_3a = {
                "model_id": mid,
                "cost_rank": cr,
                "n_families": nf,
                "company_means": co_m_3a,
                "fold_ipw_scores": a3a["fold_ipw_scores"],
            }
            rec_cand_3b = {
                "model_id": mid,
                "cost_rank": cr,
                "n_families": nf,
                "company_means": co_m_3b,
                "fold_ipw_scores": a3b["fold_ipw_scores"],
            }
            cands_3a.append(rec_cand_3a)
            cands_3b.append(rec_cand_3b)

            pit_all = np.concatenate(pits_m[mid]["arr"])
            pit_w_all = np.concatenate(pits_w[mid]) if pits_w[mid] else np.empty(0, dtype=np.float64)
            sg_cals = {
                sg_k: compute_calibration_metrics(pit_all[sg_masks[sg_k][te_concat]])
                for sg_k in sg_masks
                if int(np.sum(sg_masks[sg_k][te_concat])) >= 20
            }

            m_entry = {
                "cost_rank": cr,
                "ipw_joint_3a": a3a["ipw_joint_score"],
                "ipw_m_3a": a3a["ipw_m_score"],
                "ipw_w_3a": a3a["ipw_w_score"],
                "gain_vs_m0_3a": a3a["paired_diff_vs_ref"],
                "se_co_3a": a3a["paired_se_company"],
                "se_tb_3a": a3a["se_fold_block"],
                "ipw_joint_3b": a3b["ipw_joint_score"],
                "gain_vs_m0_3b": a3b["paired_diff_vs_ref"],
                "equal_company_joint_score": a3a["equal_company_joint_score"],
                "m_mae_pct_pts": a3a.get("m_mae_pct_pts"),
                "m_rmse_pct_pts": a3a.get("m_rmse_pct_pts"),
                "w_calibration": compute_calibration_metrics(pit_w_all),
                "subgroup_m_calibration": sg_cals,
            }
            if mid in mlp_seed_folds and mlp_seed_folds[mid]:
                s_scores_3a = []
                s_w_3a = []
                s_scores_3b = []
                for sd_i in mlp_seeds:
                    as_3a, _ = _aggregate_cv_model_scores(mlp_seed_folds[mid][sd_i], eids, dp_3a)
                    as_3b, _ = _aggregate_cv_model_scores(mlp_seed_folds[mid][sd_i], eids, dp_3b)
                    s_scores_3a.append(as_3a["ipw_joint_score"])
                    s_w_3a.append(as_3a["ipw_w_score"])
                    s_scores_3b.append(as_3b["ipw_joint_score"])
                m_entry["seed_stability_5seeds"] = {
                    "n_seeds": len(s_scores_3a),
                    "joint_3a_mean": float(np.mean(s_scores_3a)),
                    "joint_3a_sd": float(np.std(s_scores_3a)),
                    "joint_3a_min": float(min(s_scores_3a)),
                    "joint_3a_max": float(max(s_scores_3a)),
                    "w_3a_mean": float(np.mean(s_w_3a)),
                    "w_3a_sd": float(np.std(s_w_3a)),
                    "joint_3b_mean": float(np.mean(s_scores_3b)),
                }
            models_summary[mid] = m_entry

        use_tb = (split_name == "purged_time_block")
        causal_cands_3a = [c for c in cands_3a if c["model_id"] != "M4_factorized_joint_t"]
        causal_cands_3b = [c for c in cands_3b if c["model_id"] != "M4_factorized_joint_t"]
        sel_causal_3a = select_winner_cheapest_within_50pct_bound(causal_cands_3a, dp_3a, use_time_block_se_floor=use_tb)
        sel_causal_3b = select_winner_cheapest_within_50pct_bound(causal_cands_3b, dp_3b, use_time_block_se_floor=use_tb)
        sel_with_m4_3a = select_winner_cheapest_within_50pct_bound(cands_3a, dp_3a, use_time_block_se_floor=use_tb)

        splits_out[split_name] = {
            "models": models_summary,
            "causal_g1_19_ladder_option3a": sel_causal_3a,
            "causal_g1_19_ladder_option3b": sel_causal_3b,
            "with_m4_g1_19_ladder_option3a": sel_with_m4_3a,
            "winner_changed_3a_vs_3b": sel_causal_3a["winner_model_id"] != sel_causal_3b["winner_model_id"],
            "best_changed_3a_vs_3b": sel_causal_3a["diagnostic_strictly_highest_model_id"] != sel_causal_3b["diagnostic_strictly_highest_model_id"],
            "diag_fitted_params": {k: (float(np.median(v)) if v else None) for k, v in diag_params.items()},
        }

    return {
        "status": "ok",
        "scope_tag": scope_tag,
        "n_rows": len(sub),
        "n_companies": len(uniq_cos),
        "n_tw_companies": len({r["entity_id"] for r in sub if r["jurisdiction_exchange"] == "TW"}),
        "n_us_companies": len({r["entity_id"] for r in sub if r["jurisdiction_exchange"] == "US"}),
        "features_strictly_buy_month_known": list(ABLATION_BENCHMARK_COLS),
        "m4_geometry_diagnostic": geometry_diag,
        "splits": splits_out,
    }


def _run_multihorizon_stability_audit(ctx, em_161):
    """Evaluates M0_intercept, M0_ridge10, M1a_pred_heterosk_lagw, and M3_pred_heterosk_hurdle_log_t on Purged Time-Block CV across h in {1, 12, 36, 60} for TW-only and TW+US open Q1 cohorts. Pure function."""
    out = {}
    for scope_name, jx_filter in (("tw_only", ("TW",)), ("cross_market_tw_us", ("TW", "US"))):
        by_h = {}
        for h in TIER2_HORIZONS_LOCKED:
            raw_rows = [r for r in ctx["t2_rows_by_h"][h] if r["jurisdiction_exchange"] in jx_filter]
            k_idx, X_mat, _ = extract_family_dataset(raw_rows, ABLATION_BENCHMARK_COLS, level="company", form_mode="primary", tier="tier2")
            sub = [raw_rows[i] for i in k_idx]
            if len(sub) < 40 or len({r["entity_id"] for r in sub}) < 10:
                by_h[f"h{h}"] = {"status": "insufficient_rows_or_companies", "n_rows": len(sub)}
                continue
            folds = build_purged_time_block_folds(sub, tier="tier2", horizon_months=h)
            if len(folds) < 2:
                by_h[f"h{h}"] = {"status": "insufficient_purged_time_blocks", "n_rows": len(sub), "n_folds": len(folds)}
                continue
            np, sp_stats, _, _ = _require_scientific_stack()
            m_vec = np.array([float(r["m_direction"]) for r in sub], dtype=np.float64)
            w_vec = np.array([float(r["w_gap"]) for r in sub], dtype=np.float64)
            lagw_log = np.log(np.maximum(np.array([float(r["lag1_w_gap"]) for r in sub], dtype=np.float64), 1e-4))
            eids = [r["entity_id"] for r in sub]
            uniq_cos = sorted(set(eids))
            ipw_3a = compute_realized_stratum_ipw_weights(uniq_cos, em_161, side="train_company")
            dp_3a = ipw_3a["draw_prob_by_company"]
            dp_3b = compute_realized_stratum_ipw_weights(uniq_cos, ctx["entity_master_rows"], side="train_company")["draw_prob_by_company"]
            is_s05 = np.array([r["sampling_stratum_id"] == S05_STRATUM_ID for r in sub], dtype=bool)
            b2b = count_back_to_back_periods([r["buy_month"] for r in sub], h)

            mids = ("M0_intercept", "M0_ridge10", "M1a_pred_heterosk_lagw", "M3_pred_heterosk_hurdle_log_t")
            fpreds = {k: [] for k in mids}
            pits_all = {k: [] for k in mids}
            pits_s05 = {k: [] for k in mids}
            te_all = []
            for fld in folds:
                tr, te = fld["train_mask"], fld["test_mask"]
                te_idxs = np.flatnonzero(te)
                te_all.append(te_idxs)
                X_tr, X_te = X_mat[tr], X_mat[te]
                m_tr, m_te = m_vec[tr], m_vec[te]
                w_tr, w_te = w_vec[tr], w_vec[te]
                lw_tr, lw_te = lagw_log[tr], lagw_log[te]
                lw_mu, lw_sd = float(np.mean(lw_tr)), max(float(np.std(lw_tr)), 1e-6)
                zlw_tr, zlw_te = (lw_tr - lw_mu) / lw_sd, (lw_te - lw_mu) / lw_sd
                pos_tr, pos_te = w_tr > 0.0, w_te > 0.0
                if int(np.sum(pos_tr)) < 5:
                    continue
                fold_df = _estimate_fold_student_t_df(m_tr)
                mod_int = fit_hurdle_lognormal_joint(np.zeros((len(m_tr), 0)), m_tr, w_tr, ridge_lambda=10.0, m_distribution="student_t", fixed_m_df=fold_df)
                sc_int = score_hurdle_lognormal_joint(mod_int, np.zeros((len(m_te), 0)), m_te, w_te)
                pit_int = sp_stats.t.cdf(m_te - sc_int["pred_m"], df=fold_df, loc=0.0, scale=math.sqrt(float(mod_int["var_m"])))
                fpreds["M0_intercept"].append({"te_idxs": te_idxs, "joint_log10": sc_int["joint_log10"], "m_log10": sc_int["m_log10"], "w_log10": sc_int["w_log10"], "pred_m": sc_int["pred_m"], "act_m": m_te})
                pits_all["M0_intercept"].append(pit_int)
                pits_s05["M0_intercept"].append(pit_int[is_s05[te]])

                mod_r10 = fit_hurdle_lognormal_joint(X_tr, m_tr, w_tr, ridge_lambda=10.0, m_distribution="student_t", fixed_m_df=fold_df)
                sc_r10 = score_hurdle_lognormal_joint(mod_r10, X_te, m_te, w_te)
                sc_r10_tr = score_hurdle_lognormal_joint(mod_r10, X_tr, m_tr, w_tr)
                pit_r10 = sp_stats.t.cdf(m_te - sc_r10["pred_m"], df=fold_df, loc=0.0, scale=math.sqrt(float(mod_r10["var_m"])))
                fpreds["M0_ridge10"].append({"te_idxs": te_idxs, "joint_log10": sc_r10["joint_log10"], "m_log10": sc_r10["m_log10"], "w_log10": sc_r10["w_log10"], "pred_m": sc_r10["pred_m"], "act_m": m_te})
                pits_all["M0_ridge10"].append(pit_r10)
                pits_s05["M0_ridge10"].append(pit_r10[is_s05[te]])

                df_m1a, a0_m1a, a1_m1a = _fit_scale_coupled_student_t_on_train(zlw_tr, m_tr - sc_r10_tr["pred_m"])
                sc_te_m1a = np.exp(np.clip(a0_m1a + a1_m1a * zlw_te, -6.0, 2.0))
                ll_m1a = _student_t_log10_pdf(m_te - sc_r10["pred_m"], df_m1a, sc_te_m1a * sc_te_m1a)
                pit_m1a = sp_stats.t.cdf(m_te - sc_r10["pred_m"], df=df_m1a, loc=0.0, scale=sc_te_m1a)
                fpreds["M1a_pred_heterosk_lagw"].append({"te_idxs": te_idxs, "joint_log10": ll_m1a + sc_r10["w_log10"], "m_log10": ll_m1a, "w_log10": sc_r10["w_log10"], "pred_m": sc_r10["pred_m"], "act_m": m_te})
                pits_all["M1a_pred_heterosk_lagw"].append(pit_m1a)
                pits_s05["M1a_pred_heterosk_lagw"].append(pit_m1a[is_s05[te]])

                pred_z_tr = _predict_ols_vector(X_tr, mod_r10["mu_x"], mod_r10["sd_x"], mod_r10["beta_z"])
                pred_z_te = _predict_ols_vector(X_te, mod_r10["mu_x"], mod_r10["sd_x"], mod_r10["beta_z"])
                df_w, loc_w, sc_w = _fit_student_t_residuals_clamped(np.log(w_tr[pos_tr]) - pred_z_tr[pos_tr])
                p0_tr = float(mod_r10["p0_hat"])
                ll_w_t = np.full(len(m_te), math.log10(p0_tr), dtype=np.float64)
                if np.any(pos_te):
                    z_obs = np.log(w_te[pos_te])
                    ll_w_t[pos_te] = math.log10(1.0 - p0_tr) + (-z_obs + sp_stats.t.logpdf(z_obs, df=df_w, loc=pred_z_te[pos_te] + loc_w, scale=sc_w)) / LN10
                fpreds["M3_pred_heterosk_hurdle_log_t"].append({"te_idxs": te_idxs, "joint_log10": ll_m1a + ll_w_t, "m_log10": ll_m1a, "w_log10": ll_w_t, "pred_m": sc_r10["pred_m"], "act_m": m_te})
                pits_all["M3_pred_heterosk_hurdle_log_t"].append(pit_m1a)
                pits_s05["M3_pred_heterosk_hurdle_log_t"].append(pit_m1a[is_s05[te]])

            if not fpreds["M0_intercept"]:
                by_h[f"h{h}"] = {"status": "no_valid_purged_folds_with_positive_w", "n_rows": len(sub)}
                continue
            ref_h, ref_co_h = _aggregate_cv_model_scores(fpreds["M0_intercept"], eids, dp_3a)
            ref_h_b, ref_co_h_b = _aggregate_cv_model_scores(fpreds["M0_intercept"], eids, dp_3b)
            mods_h = {}
            cands_h_3a, cands_h_3b = [], []
            for mid in mids:
                a3a, cm_3a = _aggregate_cv_model_scores(fpreds[mid], eids, dp_3a, ref_fold_ipw=ref_h["fold_ipw_scores"], ref_company_means=ref_co_h)
                a3b, cm_3b = _aggregate_cv_model_scores(fpreds[mid], eids, dp_3b, ref_fold_ipw=ref_h_b["fold_ipw_scores"], ref_company_means=ref_co_h_b)
                cr = 0.0 if mid == "M0_intercept" else (1.0 if mid == "M0_ridge10" else (2.0 if mid == "M1a_pred_heterosk_lagw" else 2.5))
                nf = 0 if mid == "M0_intercept" else 6
                cands_h_3a.append({"model_id": mid, "cost_rank": cr, "n_families": nf, "company_means": cm_3a, "fold_ipw_scores": a3a["fold_ipw_scores"]})
                cands_h_3b.append({"model_id": mid, "cost_rank": cr, "n_families": nf, "company_means": cm_3b, "fold_ipw_scores": a3b["fold_ipw_scores"]})
                s05_p = np.concatenate(pits_s05[mid]) if pits_s05[mid] else np.empty(0, dtype=np.float64)
                mods_h[mid] = {
                    "ipw_joint_3a": a3a["ipw_joint_score"],
                    "ipw_joint_3b": a3b["ipw_joint_score"],
                    "gain_vs_m0_3a": a3a["paired_diff_vs_ref"],
                    "m_rmse_pct_pts": a3a.get("m_rmse_pct_pts"),
                    "cal_all": compute_calibration_metrics(np.concatenate(pits_all[mid])),
                    "cal_s05": compute_calibration_metrics(s05_p) if len(s05_p) >= 20 else {"n_obs": len(s05_p)},
                }
            # Ladder requires >= 2 folds for time_block SE floor; fall back to co SE if purged folds < 2
            tb_floor_ok = len(ref_h["fold_ipw_scores"]) >= 2
            sel_h_3a = select_winner_cheapest_within_50pct_bound(cands_h_3a, dp_3a, use_time_block_se_floor=tb_floor_ok)
            sel_h_3b = select_winner_cheapest_within_50pct_bound(cands_h_3b, dp_3b, use_time_block_se_floor=tb_floor_ok)
            scored_n = sum(len(x["te_idxs"]) for x in fpreds["M0_intercept"])
            by_h[f"h{h}"] = {
                "status": "ok",
                "n_rows_eligible": len(sub),
                "n_rows_scored_oof": scored_n,
                "n_companies": len(uniq_cos),
                "n_active_purged_folds": len(fpreds["M0_intercept"]),
                "back_to_back_periods": b2b,
                "n_eff_kish_3a": compute_ipw_company_mean_score({r["entity_id"]: [1.0] for r in sub}, dp_3a)["n_eff_kish"],
                "models": mods_h,
                "winner_3a": sel_h_3a["winner_model_id"],
                "winner_3b": sel_h_3b["winner_model_id"],
                "strictly_highest_3a": sel_h_3a["diagnostic_strictly_highest_model_id"],
                "winner_changed_3a_vs_3b": sel_h_3a["winner_model_id"] != sel_h_3b["winner_model_id"],
            }
        out[scope_name] = by_h
    return out


def run_predictive_mitigation_ablations(ctx, *, master_seed="20261211", run_mlps=True):
    """Suite D (Audit §6 Check 6 & Deferred (d) Ablation): Evaluates M0-M4 causal predictive vs structural joint models on TW-only and cross-market TW+US cohorts plus h in {1,12,36,60} purged multi-horizon stability under Option 3a (161) and Option 3b (211). Pure given context."""
    em_161 = _build_em_161_pool(ctx["entity_master_rows"])
    tw_rows = [r for r in ctx["t2_h1_rows"] if r["jurisdiction_exchange"] == "TW"]
    return {
        "h1_scopes": {
            "tw_only": _evaluate_ablation_scope(
                tw_rows, ctx["entity_master_rows"], em_161, master_seed=master_seed, scope_tag="tw_only", run_mlps=run_mlps
            ),
            "cross_market_tw_us": _evaluate_ablation_scope(
                ctx["t2_h1_rows"], ctx["entity_master_rows"], em_161, master_seed=master_seed, scope_tag="cross_market_tw_us", run_mlps=run_mlps
            ),
        },
        "multihorizon_purged_tb_stability": _run_multihorizon_stability_audit(ctx, em_161),
    }


def summarize_option3a_vs_3b_sensitivity(suite_a, suite_c, suite_d):
    """Suite E: Aggregates Option 3a (161/204) vs Option 3b (211/264) sensitivity shifts across Kish n_eff, missingness/form checks, h=1 model ladders, and multi-horizon runs. Pure function."""
    flip_checks = []
    for scope_name, sc_out in suite_d["h1_scopes"].items():
        if sc_out.get("status") != "ok":
            continue
        for split_name, sp_out in sc_out["splits"].items():
            flip_checks.append({
                "test": f"h1|{scope_name}|{split_name}",
                "winner_3a": sp_out["causal_g1_19_ladder_option3a"]["winner_model_id"],
                "winner_3b": sp_out["causal_g1_19_ladder_option3b"]["winner_model_id"],
                "winner_changed": sp_out["winner_changed_3a_vs_3b"],
                "best_changed": sp_out["best_changed_3a_vs_3b"],
            })
    for scope_name, by_h in suite_d["multihorizon_purged_tb_stability"].items():
        for h_k, h_out in by_h.items():
            if h_out.get("status") == "ok":
                flip_checks.append({
                    "test": f"multihorizon|{scope_name}|{h_k}",
                    "winner_3a": h_out["winner_3a"],
                    "winner_3b": h_out["winner_3b"],
                    "winner_changed": h_out["winner_changed_3a_vs_3b"],
                    "best_changed": False,
                })
    k3a = suite_a["kish_n_eff_baseline"]["option3a_train_161"]["n_eff_kish"]
    k3b = suite_a["kish_n_eff_baseline"]["option3b_train_211_sensitivity"]["n_eff_kish"]
    return {
        "n_eff_kish_3a_161": k3a,
        "n_eff_kish_3b_211": k3b,
        "n_eff_kish_shift_3a_minus_3b": k3a - k3b,
        "n_ladder_comparisons": len(flip_checks),
        "n_winner_flips_3a_vs_3b": sum(1 for c in flip_checks if c["winner_changed"]),
        "n_strictly_best_flips_3a_vs_3b": sum(1 for c in flip_checks if c["best_changed"]),
        "comparisons": flip_checks,
        "missingness_max_abs_gain_shift": max(
            (abs(r["tb_gain_option3a_161"] - r["tb_gain_option3b_211"]) for r in suite_c["missingness_mechanism_option2a"]),
            default=0.0,
        ),
    }


def run_all_precollection_and_ablation_diagnostics(data_dir, repo_root, *, master_seed="20261211", run_mlps=True):
    """Runs Suites A-E strictly on open Stage 4 Q1 (<= 2018-12) training data with zero Stage 5 steps, zero locked-test access, and zero individual price leakage. Pure given files on disk."""
    ctx = load_open_q1_multiview_context(data_dir)
    suite_a = run_stratum_targeting_and_balance_audit(ctx)
    suite_a["multiquadrant_guardrailed_targeting_v1"] = evaluate_multiquadrant_guardrailed_targeting(
        data_dir,
        ctx["entity_master_rows"],
        ctx["nested_train_rows"],
        ctx["fetched_us_syms"],
    )
    suite_b = run_source_feasibility_and_exploration_audit(ctx, repo_root)
    suite_c = run_feature_redundancy_and_missingness_audit(ctx)
    suite_d = run_predictive_mitigation_ablations(ctx, master_seed=master_seed, run_mlps=run_mlps)
    suite_e = summarize_option3a_vs_3b_sensitivity(suite_a, suite_c, suite_d)

    report = {
        "schema_version": "1.0",
        "generated_at_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "scope_note": "Strictly open Stage 4 Q1 (<= 2018-12) training rows across Tier 1 & Tier 2 h={1,12,36,60}; zero Stage 5 locks or BH selection run, zero locked_test_company access, zero post-2018-12 exposure, zero individual prices/IDs emitted.",
        "master_seed": str(master_seed),
        "gate1_v3_active_option3a_counts": {"s05_train_pool": 161, "s05_frame_pool": 204, "s05_sensitivity_train_pool": 211},
        "suite_a_stratum_targeting_and_balance": suite_a,
        "suite_b_source_feasibility_and_exploration": suite_b,
        "suite_c_feature_redundancy_and_missingness": suite_c,
        "suite_d_predictive_mitigation_ablations": suite_d,
        "suite_e_option3a_vs_3b_sensitivity": suite_e,
    }
    assert_no_private_identifiers(report)
    return report


def _print_compact_summary(report):
    """Prints a concise aggregate-only summary to stdout (zero prices, tickers, or entity_ids). Pure printer."""
    sa = report["suite_a_stratum_targeting_and_balance"]
    tot = sa["open_q1_h1_totals"]
    print(f"Open Q1 h=1: {tot['n_rows']} rows, {tot['n_companies']} cos (TW={tot['n_tw_companies']}, US={tot['n_us_companies']}, tw_share={tot['tw_company_share']:.4f}), strata>=30={tot['n_strata_ge_30']}")
    k3a = sa["kish_n_eff_baseline"]["option3a_train_161"]
    k3b = sa["kish_n_eff_baseline"]["option3b_train_211_sensitivity"]
    print(f"[Suite A] Kish n_eff(3a=161)={k3a['n_eff_kish']:.2f} cov={k3a['covered_pool_share']:.4f} | n_eff(3b=211)={k3b['n_eff_kish']:.2f}")
    sb = report["suite_b_source_feasibility_and_exploration"]
    print(f"[Suite B] Affected pre-source strata={list(sb['pre_source_delisting_all_frame_audit']['affected_strata_any_side'].keys())}; Q1 w==0={sb['entries_microstructure_and_halted_months']['q1_w_zero']}/{sb['entries_microstructure_and_halted_months']['q1_rows']}")
    sc = report["suite_c_feature_redundancy_and_missingness"]
    print(f"[Suite C] Numeric cols={sc['n_numeric_features_profiled']}, collinear(|r|>=0.90)={len(sc['collinear_pairs_abs_r_ge_090'])}, missingness_checks={len(sc['missingness_mechanism_option2a'])}")
    sd = report["suite_d_predictive_mitigation_ablations"]
    for scope_name in ("tw_only", "cross_market_tw_us"):
        tb = sd["h1_scopes"][scope_name]["splits"]["purged_time_block"]
        win = tb["causal_g1_19_ladder_option3a"]["winner_model_id"]
        best = tb["causal_g1_19_ladder_option3a"]["diagnostic_strictly_highest_model_id"]
        print(f"[Suite D {scope_name} purged_tb] causal_winner={win}, strictly_highest={best}, m4_score={tb['models']['M4_factorized_joint_t']['ipw_joint_3a']:+.5f}")
    se = report["suite_e_option3a_vs_3b_sensitivity"]
    print(f"[Suite E] 3a vs 3b winner_flips={se['n_winner_flips_3a_vs_3b']}/{se['n_ladder_comparisons']}, best_flips={se['n_strictly_best_flips_3a_vs_3b']}/{se['n_ladder_comparisons']}")


def main(argv=None):
    """CLI entrypoint writing deterministic JSON reports to processed/diagnostics and Replication snapshots. Returns exit code 0."""
    parser = argparse.ArgumentParser(description="Run open-training Pre-Collection Targeting & Predictive-Mitigation Ablation Diagnostics (zero Stage 5 steps).")
    parser.add_argument("--data-dir", default="", help="Optional Data Downloads/Pipeline data directory override.")
    parser.add_argument("--output-json", default="", help="Optional processed diagnostics JSON override.")
    parser.add_argument("--snapshot-json", default="", help="Optional Replication snapshots JSON override (pass 'none' to skip).")
    parser.add_argument("--seed", default="20261211", help="Master seed text (default: 20261211).")
    parser.add_argument("--skip-mlp", action="store_true", help="Skip 5-seed MLP runs (linear/M0/M1/M3/M4 only).")
    args = parser.parse_args(argv)

    repo_root = find_repo_root(Path(__file__).resolve())
    paths = build_project_paths(repo_root)
    data_dir = Path(args.data_dir).resolve() if args.data_dir else paths["pipeline_data_dir"]
    out_path = Path(args.output_json).resolve() if args.output_json else (data_dir / "processed" / "diagnostics" / "stage4_precollection_and_ablation_diagnostics.json")
    snap_path = None if str(args.snapshot_json).lower() == "none" else (
        Path(args.snapshot_json).resolve() if args.snapshot_json else (paths["pipeline_dir"] / "Replication snapshots" / "stage4_precollection_and_ablation_diagnostics.json")
    )

    report = run_all_precollection_and_ablation_diagnostics(
        data_dir, repo_root, master_seed=args.seed, run_mlps=not bool(args.skip_mlp)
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
