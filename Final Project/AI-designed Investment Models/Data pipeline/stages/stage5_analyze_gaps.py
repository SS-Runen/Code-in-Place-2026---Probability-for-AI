"""Stage 5 (`analyze-gaps`) open-training gap, balance, survivorship, completeness-replay, jurisdiction-mapping, LOSO transfer, and exploration-register engine (zero Stage 5 D-02 v2 locks, zero model/predictor design, zero locked-test price access, zero individual prices emitted).

Written on 2026-12-16 implementing Version 4 Sections 0.2, 4, 6, 7.2, 7.3, 8, 13.2, and 18 on closed Stage 4 data (`f12cd60`) while keeping 2019-2022 closed (G1-17) and Q2/Q4 locked test strictly sealed.
"""
import csv
import datetime
import json
import math
import random
from collections import Counter
from pathlib import Path

from core.calibration_diagnostics import assert_no_private_identifiers, compute_calibration_metrics
from core.indexes import append_dataset_index_row
from core.locks import LockViolationError, merge_frozen_gate1_with_addon_config, validate_open_training_request
from core.precollection_and_ablation_diagnostics import (
    STAGE4_FEATURE_GROUP_SPECS,
    US8_SEC_ALIGNED_FAMILIES,
    _compute_group_vif_audit,
    _compute_kish_from_stratum_counts,
    _compute_quantiles_p01_p50_p99,
)
from core.retention import decide_batch_overwrite_action
from core.run_record import build_run_record_dict, sha256_file, write_run_record
from core.scoring import compute_ipw_company_mean_score, compute_realized_stratum_ipw_weights
from core.stratification import compute_binary_smd, compute_frame_balance_table
from core.streams import derive_stream_seed_int
from core.units import format_safe_aggregate_summary
from stages.stage3_align import ALIGNED_TIER2_COLUMNS, TIER1_MASK_FIRM_COLS, TIER1_MASK_MACRO_COLS, TIER2_HORIZONS_LOCKED
from stages.stage3_evaluate import (
    CANDIDATE_FAMILY_SPECS,
    CANDIDATE_SPEC_BY_ID,
    CONTROL_FAMILY_SPECS,
    LN10,
    _parse_float_opt,
    _require_numpy_scipy,
    _student_t_log10_pdf,
    build_company_split_folds,
    build_purged_time_block_folds,
    compute_adaptive_grid_bayes_pooling,
    count_back_to_back_periods,
    evaluate_cv_model_pair,
    extract_family_dataset,
    fit_hurdle_lognormal_joint,
    score_hurdle_lognormal_joint,
)
from stages.stage3_lock_and_fetch import _check_gate1_config_present

MAX_Q1_H1_ROWS = 50_000
MAX_TIER1_ROWS = 50_000
MAX_TIER2_ROWS = 200_000
MAX_MACRO_ROWS = 50_000
MIN_LOSO_STRATUM_COMPANIES = 20
DEFAULT_COMPLETENESS_MIN_ROWS = 200

OPEN_QUADRANT_SPECS = (
    ("Q1_18", "2018-12", "cutoff_2018_role", "in_cutoff_train_months", "cutoff_2018_pair_role", "in_cutoff_train_pair", "open_pre_cutoff_2018"),
    ("Q3_18", "2018-12", "cutoff_2018_role", "future_post_cutoff_months", "cutoff_2018_pair_role", "post_cutoff_future_pair", "availability_count_only_g1_17_closed"),
    ("Q1_22", "2022-12", "cutoff_2022_role", "in_cutoff_train_months", "cutoff_2022_pair_role", "in_cutoff_train_pair", "availability_count_only_g1_17_closed"),
    ("Q3_22", "2022-12", "cutoff_2022_role", "future_post_cutoff_months", "cutoff_2022_pair_role", "post_cutoff_future_pair", "availability_count_only_g1_17_closed"),
)

MISSINGNESS_FLAG_SPECS = (
    ("miss_sec_fund", ("operating_margin",)),
    ("miss_bwibbu_val", ("book_to_market",)),
    ("miss_div_yield", ("trailing_12m_div_yield",)),
    ("miss_earnings_yield", ("earnings_yield",)),
    ("miss_home_credit_spread", ("home_credit_spread",)),
    ("miss_oecd_cli", ("oecd_cli_index",)),
    ("miss_cbpol_rate", ("cbpol_rate",)),
    ("miss_credit_priv", ("bis_credit_priv_gdp_adj_a",)),
)

# Macro columns compared under home_economy_macro (G1-21) vs listing_exchange_US_macro (Plan §7.3 item 7)
JURISDICTION_SHARED_MACRO_COLS = (
    "cbpol_rate",
    "imf_cpi_annual_pct",
    "imf_gov_debt_gdp",
    "imf_real_gdp_growth",
    "imf_current_account_gdp",
    "bis_credit_priv_gdp_adj_a",
    "bis_credit_gap_adj_a",
    "bis_dsr_priv",
    "bis_real_eer_broad",
    "bis_spp_yoy_pct",
    "home_short_rate",
    "home_10y_yield",
    "home_yield_curve",
    "home_credit_spread",
    "home_m2_12m_pct",
    "oecd_cli_index",
    "imf_unemp_rate",
    "imf_gdp_per_capita_usd",
    "imf_gdp_per_capita_yoy_pct",
    "imf_gdp_per_capita_ppp",
    "imf_gov_revenue_gdp",
    "imf_gov_balance_gdp",
    "imf_priv_debt_gdp",
    "imf_hh_debt_gdp",
    "imf_nfc_debt_gdp",
    "gpr_home_country_index",
    "kf_home_mkt_rf",
    "kf_home_smb",
    "kf_home_hml",
    "kf_home_rmw",
    "kf_home_cma",
    "home_cb_balance_sheet_12m_pct",
)

STAGE4_FAMILY_SCOPE_NOTES = {
    "credit_spreads_stage4": "Home credit spread + Welch-Goyal Baa-Aaa spread (Decision D3-A)",
    "home_yield_curve_stage4": "Unified home short rate, 10Y yield, and yield-curve slope",
    "home_m2_stage4": "Unified continuous M2 12-month growth (Reg-D safe)",
    "uncertainty_epu_gpr_stage4": "Baker-Bloom-Davis Global EPU + Caldara-Iacoviello home GPR",
    "oecd_ecb_stress_stage4": "ECB CISS + OECD CLI (honestly null for XM/CH/IL without G4E proxy)",
    "academic_factors_cape_stage4": "Kenneth French regional Mkt-RF + Shiller CAPE",
    "cb_liquidity_fx_fiscal_stage4": "Home central-bank balance sheet 12m growth (Fed H.4.1 / CBC EF01M01)",
    "tw_fx_deposits_stage4": "Taiwan foreign-currency deposits 12m growth (CBC EF03M01)",
    "us_treasury_mts_stage4": "US Treasury Monthly Statement deficit/outlay ratio",
    "tw_us_valuation_stage4": "Point-in-time book-to-market & earnings yield (BWIBBU_d + SEC PIT)",
    "sec_profitability_growth_stage4": "SEC XBRL gross profitability, ROE, and 12m TTM revenue growth",
}


def build_canonical_23_family_specs():
    """Builds the canonical 23-family registry (12 Stage 2-3 + 11 Stage 4) verified against `ALIGNED_TIER2_COLUMNS`. Pure function."""
    tier2_set = set(ALIGNED_TIER2_COLUMNS)
    specs = []
    seen = set()
    for base_sp in CANDIDATE_FAMILY_SPECS:
        fid = str(base_sp["family_id"])
        cols = tuple(base_sp["columns"])
        missing = [c for c in cols if c not in tier2_set]
        if missing:
            raise ValueError(f"Family {fid!r} references column(s) absent from ALIGNED_TIER2_COLUMNS: {missing}")
        seen.add(fid)
        specs.append({
            "family_id": fid,
            "origin": "stage3_registry",
            "level": str(base_sp["level"]),
            "columns": cols,
            "log_columns": tuple(base_sp.get("log_columns", ())),
            "cost_rank": int(base_sp["cost_rank"]),
            "scope_note": str(base_sp.get("scope_note", "")),
        })
    for s4_id, s4_cols, s4_lvl in STAGE4_FEATURE_GROUP_SPECS:
        fid = str(s4_id)
        if fid in seen:
            raise ValueError(f"Duplicate family_id {fid!r} in Stage 4 feature specs")
        cols = tuple(s4_cols)
        missing = [c for c in cols if c not in tier2_set]
        if missing:
            raise ValueError(f"Stage 4 family {fid!r} references column(s) absent from ALIGNED_TIER2_COLUMNS: {missing}")
        seen.add(fid)
        specs.append({
            "family_id": fid,
            "origin": "stage4_newly_aligned",
            "level": str(s4_lvl),
            "columns": cols,
            "log_columns": ("real_2025_usd_mcap_fx",) if "real_2025_usd_mcap_fx" in cols else (),
            "cost_rank": 1 if s4_lvl == "economy" else 2,
            "scope_note": STAGE4_FAMILY_SCOPE_NOTES.get(fid, "Stage 4 open-source family"),
        })
    return tuple(specs)


def _month_to_int(ym):
    """Converts YYYY-MM to monotonic integer month index. Pure function."""
    return int(ym[:4]) * 12 + (int(ym[5:7]) - 1)


def _is_nonempty_numeric_str(raw_val):
    """Checks strictly value-free numeric availability without storing or evaluating magnitudes. Pure function."""
    if raw_val is None:
        return False
    s = str(raw_val).strip()
    if not s:
        return False
    return s.lower() not in ("nan", "none", "null", "na")


def _build_pool_maps(entity_master_rows, feasible_pool_overrides):
    """Computes Option 3a (with configured overrides) and unadjusted Option 3b stratum pools + EM lists. Pure function."""
    pool_train_3b = Counter()
    pool_frame_3b = Counter()
    test_pool_3b = Counter()
    jx_by_stratum = {}
    em_by_id = {}
    train_ids = set()

    for r in entity_master_rows:
        eid = str(r["entity_id"])
        sid = str(r["sampling_stratum_id"])
        side = str(r.get("side", ""))
        em_by_id[eid] = r
        jx_by_stratum[sid] = str(r.get("jurisdiction_exchange", ""))
        pool_frame_3b[sid] += 1
        if side == "train_company":
            pool_train_3b[sid] += 1
            train_ids.add(eid)
        elif side == "locked_test_company":
            test_pool_3b[sid] += 1

    pool_train_3a = Counter(pool_train_3b)
    pool_frame_3a = Counter(pool_frame_3b)
    test_pool_3a = Counter(test_pool_3b)
    overrides = feasible_pool_overrides if isinstance(feasible_pool_overrides, dict) else {}
    for sid, ov in overrides.items():
        if sid not in pool_train_3b:
            raise LockViolationError(f"Unknown stratum_id in feasible_pool_overrides: {sid!r}")
        if not isinstance(ov, dict):
            raise LockViolationError(f"Invalid override payload for {sid!r}")
        if "n_side_pool" in ov:
            pool_train_3a[sid] = int(ov["n_side_pool"])
        if "n_frame_total" in ov:
            pool_frame_3a[sid] = int(ov["n_frame_total"])
        if "n_side_pool" in ov and "n_frame_total" in ov:
            test_pool_3a[sid] = int(ov["n_frame_total"]) - int(ov["n_side_pool"])

    # Entity-master view filtered to Option 3a feasible entities (for balance table checks)
    pre_dl_excluded = {sid: (pool_frame_3b[sid] - pool_frame_3a[sid]) for sid in pool_frame_3b if pool_frame_3a[sid] < pool_frame_3b[sid]}
    em_3a = []
    if pre_dl_excluded:
        for r in entity_master_rows:
            sid = str(r["sampling_stratum_id"])
            dl = str(r.get("delisting_date") or "").strip()
            jx = str(r.get("jurisdiction_exchange") or "")
            cutoff_dl = "2004-01-01" if jx == "TW" else "1999-11-01"
            if sid in pre_dl_excluded and dl and dl < cutoff_dl:
                continue
            em_3a.append(r)
    else:
        em_3a = list(entity_master_rows)

    return {
        "em_by_id": em_by_id,
        "em_3a": em_3a,
        "train_ids": train_ids,
        "jx_by_stratum": jx_by_stratum,
        "pool_train_3a": dict(pool_train_3a),
        "pool_frame_3a": dict(pool_frame_3a),
        "test_pool_3a": dict(test_pool_3a),
        "pool_train_3b": dict(pool_train_3b),
        "pool_frame_3b": dict(pool_frame_3b),
        "test_pool_3b": dict(test_pool_3b),
    }


def stream_multiquadrant_and_q1_dataset(
    *,
    tier1_path,
    tier2_path,
    macro_path,
    entity_master_rows,
    family_specs,
    feasible_pool_overrides=None,
    test_sample_path=None,
    locked_bookkeeping_path=None,
):
    """Streams canonical TSVs in bounded memory, separating open Q1(2018-12) values from strictly value-free multi-quadrant availability counts and sealed test-manifest metadata.

    Enforces `entity_id in train_ids` directly against `entity_master_v1.tsv` (never trusting row `side` alone) and refuses any post-2018-12 row entering Q1 value analysis. Pure given files on disk.
    """
    pools = _build_pool_maps(entity_master_rows, feasible_pool_overrides)
    train_ids = pools["train_ids"]
    em_by_id = pools["em_by_id"]

    # 1. Stream macro_monthly_panel.tsv for Plan §6 macro span/gap summary + Q1 US macro lookup (<= 2018-12 only)
    macro_measure_cols = [c for c in TIER1_MASK_MACRO_COLS]
    macro_eco_stats = {}
    us_macro_by_month = {}
    macro_rows_seen = 0
    if macro_path is not None and Path(macro_path).is_file():
        with open(macro_path, encoding="utf-8", newline="") as fh:
            for raw in csv.DictReader(fh, delimiter="\t"):
                macro_rows_seen += 1
                if macro_rows_seen > MAX_MACRO_ROWS:
                    raise RuntimeError(f"macro_monthly_panel exceeded MAX_MACRO_ROWS={MAX_MACRO_ROWS}")
                eco = str(raw.get("economy_iso2") or "").strip()
                ym = str(raw.get("month") or "").strip()
                if not eco or not ym:
                    continue
                if eco == "US" and ym <= "2018-12":
                    us_macro_by_month[ym] = {c: raw.get(c, "") for c in JURISDICTION_SHARED_MACRO_COLS}
                e_rec = macro_eco_stats.setdefault(eco, {"rows": 0, "months": set(), "col_months": {c: set() for c in macro_measure_cols}})
                e_rec["rows"] += 1
                e_rec["months"].add(ym)
                for c in macro_measure_cols:
                    if _is_nonempty_numeric_str(raw.get(c)):
                        e_rec["col_months"][c].add(ym)

    # 2. Stream aligned_tier1_train.tsv (availability & status counts only across 4 quadrants + start-year counts)
    t1_quad_stats = {
        q_id: {"total_rows": 0, "target_status": Counter(), "obs_cos_by_sid": Counter(), "obs_cos": set(), "tw_cos": set(), "us_cos": set()}
        for q_id, *_ in OPEN_QUADRANT_SPECS
    }
    t1_missing_reasons = {"macro_missing_reason": Counter(), "fund_missing_reason": Counter(), "mcap_incalculable_reason": Counter(), "fund_incalculable_reason": Counter()}
    t1_rows_seen = 0
    with open(tier1_path, encoding="utf-8", newline="") as fh:
        for raw in csv.DictReader(fh, delimiter="\t"):
            t1_rows_seen += 1
            if t1_rows_seen > MAX_TIER1_ROWS:
                raise RuntimeError(f"aligned_tier1_train exceeded MAX_TIER1_ROWS={MAX_TIER1_ROWS}")
            eid = str(raw.get("entity_id") or "")
            if raw.get("side") != "train_company" or eid not in train_ids:
                raise LockViolationError(f"Locked-test or unauthorized entity {eid!r} detected in {Path(tier1_path).name}")
            sid = str(raw.get("sampling_stratum_id") or "")
            jx = str(raw.get("jurisdiction_exchange") or "")
            tstat = str(raw.get("target_status") or "")
            for rk in t1_missing_reasons:
                t1_missing_reasons[rk][str(raw.get(rk) or "")] += 1
            for q_id, _cut, rcol, rval, *_ in OPEN_QUADRANT_SPECS:
                if raw.get(rcol) != rval:
                    continue
                qs = t1_quad_stats[q_id]
                qs["total_rows"] += 1
                qs["target_status"][tstat] += 1
                if tstat == "observed_full_month":
                    if eid not in qs["obs_cos"]:
                        qs["obs_cos"].add(eid)
                        qs["obs_cos_by_sid"][sid] += 1
                        if jx == "TW":
                            qs["tw_cos"].add(eid)
                        elif jx == "US":
                            qs["us_cos"].add(eid)

    # 3. Stream aligned_tier2_train.tsv once:
    #    - strictly value-free availability across all (Q1_18, Q3_18, Q1_22, Q3_22) x h in {1,12,36,60}
    #    - load ONLY open Q1(2018-12) h=1 observed_full_month rows into memory
    fam_tuples = [(sp["family_id"], sp["columns"]) for sp in family_specs]
    s3_global_cols = tuple(c for fid, cols in fam_tuples if fid in {"inflation", "gov_debt_gdp", "housing_trade_money_fx", "shares_payouts"} for c in cols)
    s4_cross_macro_cols = tuple(
        c
        for sp in family_specs
        if sp["origin"] == "stage4_newly_aligned" and sp["level"] == "economy"
        for c in sp["columns"]
        if c not in ("oecd_cli_index", "tw_fx_deposits_12m_pct", "us_treasury_deficit_outlay_pct")
    )
    us_sec_all_cols = tuple(c for sp in family_specs if sp["origin"] == "stage3_registry" and sp["level"] in ("economy", "company") for c in sp["columns"])
    us_8sec_checks_cols = US8_SEC_ALIGNED_FAMILIES

    t2_quad_h = {
        (q_id, h): {
            "total_rows": 0,
            "obs_rows": 0,
            "target_status": Counter(),
            "obs_cos": set(),
            "tw_cos": set(),
            "us_cos": set(),
            "obs_cos_by_sid": Counter(),
            "delist_by_sid": Counter(),
            "total_by_sid": Counter(),
            "months": set(),
            "fam_obs": {fid: {"n_rows": 0, "cos": set(), "tw_cos": set(), "us_cos": set(), "months": set()} for fid, _ in fam_tuples},
            "scope_cos": {"stage3_global_tw_us_scope": set(), "stage4_cross_market_macro_overlap": set(), "stage3_us_sec_covered_scope": set(), "us_8of8_sec_aligned": {}},
        }
        for q_id, *_ in OPEN_QUADRANT_SPECS
        for h in TIER2_HORIZONS_LOCKED
    }
    t2_missing_reasons = {"macro_missing_reason": Counter(), "fund_missing_reason": Counter(), "mcap_incalculable_reason": Counter(), "fund_incalculable_reason": Counter()}
    q1_usable_by_buy_year = Counter()
    q1_h1_rows = []
    post_2018_value_rows_stored = 0
    locked_test_rows_read = 0
    t2_rows_seen = 0
    t2_fieldnames = ()

    with open(tier2_path, encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        t2_fieldnames = tuple(reader.fieldnames or ())
        for raw in reader:
            t2_rows_seen += 1
            if t2_rows_seen > MAX_TIER2_ROWS:
                raise RuntimeError(f"aligned_tier2_train exceeded MAX_TIER2_ROWS={MAX_TIER2_ROWS}")
            eid = str(raw.get("entity_id") or "")
            if raw.get("side") != "train_company" or eid not in train_ids:
                locked_test_rows_read += 1
                raise LockViolationError(f"Locked-test or unauthorized entity {eid!r} detected in {Path(tier2_path).name}")
            h = int(raw.get("horizon_months") or 0)
            if h not in TIER2_HORIZONS_LOCKED:
                continue
            sid = str(raw.get("sampling_stratum_id") or "")
            jx = str(raw.get("jurisdiction_exchange") or "")
            buy_m = str(raw.get("buy_month") or "")
            sell_m = str(raw.get("sell_month") or "")
            tstat = str(raw.get("target_status") or "")
            for rk in t2_missing_reasons:
                t2_missing_reasons[rk][str(raw.get(rk) or "")] += 1

            # Determine active value-free family availability booleans once per row
            col_avail = {}
            for _fid, fcols in fam_tuples:
                for c in fcols:
                    if c not in col_avail:
                        col_avail[c] = _is_nonempty_numeric_str(raw.get(c))

            for q_id, _cut, _r1, _v1, pair_col, pair_val, _mode_tag in OPEN_QUADRANT_SPECS:
                if raw.get(pair_col) != pair_val:
                    continue
                cell = t2_quad_h[(q_id, h)]
                cell["total_rows"] += 1
                cell["target_status"][tstat] += 1
                cell["total_by_sid"][sid] += 1
                if tstat == "target_delisted_during_hold":
                    cell["delist_by_sid"][sid] += 1
                if tstat != "observed_full_month":
                    continue
                cell["obs_rows"] += 1
                cell["months"].add(buy_m)
                if eid not in cell["obs_cos"]:
                    cell["obs_cos"].add(eid)
                    cell["obs_cos_by_sid"][sid] += 1
                    if jx == "TW":
                        cell["tw_cos"].add(eid)
                    elif jx == "US":
                        cell["us_cos"].add(eid)
                for fid, fcols in fam_tuples:
                    if all(col_avail[c] for c in fcols):
                        fo = cell["fam_obs"][fid]
                        fo["n_rows"] += 1
                        fo["cos"].add(eid)
                        fo["months"].add(buy_m)
                        if jx == "TW":
                            fo["tw_cos"].add(eid)
                        elif jx == "US":
                            fo["us_cos"].add(eid)
                if h == 1:
                    if all(_is_nonempty_numeric_str(raw.get(c)) for c in s3_global_cols):
                        cell["scope_cos"]["stage3_global_tw_us_scope"].add(eid)
                    if all(_is_nonempty_numeric_str(raw.get(c)) for c in s4_cross_macro_cols):
                        cell["scope_cos"]["stage4_cross_market_macro_overlap"].add(eid)
                    if all(_is_nonempty_numeric_str(raw.get(c)) for c in us_sec_all_cols):
                        cell["scope_cos"]["stage3_us_sec_covered_scope"].add(eid)
                    if jx == "US":
                        umap = cell["scope_cos"]["us_8of8_sec_aligned"].setdefault(eid, [0] * len(us_8sec_checks_cols))
                        for idx_u, (_ufam, ucols) in enumerate(us_8sec_checks_cols):
                            if any(_is_nonempty_numeric_str(raw.get(uc)) for uc in ucols):
                                umap[idx_u] = 1
                if q_id == "Q1_18" and buy_m:
                    q1_usable_by_buy_year[(h, buy_m[:4])] += 1

            # Store actual values ONLY for open Q1(2018-12) Tier-2 h=1 observed_full_month rows
            if h == 1 and raw.get("cutoff_2018_pair_role") == "in_cutoff_train_pair" and tstat == "observed_full_month":
                if not buy_m or not sell_m or buy_m > "2018-12" or sell_m > "2018-12":
                    raise LockViolationError(f"Post-2018-12 pair leaked into Q1_18 open store: buy={buy_m!r}, sell={sell_m!r}")
                if len(q1_h1_rows) >= MAX_Q1_H1_ROWS:
                    raise RuntimeError(f"Q1_18 h=1 rows exceeded MAX_Q1_H1_ROWS={MAX_Q1_H1_ROWS}")
                rec = dict(raw)
                rec["month"] = buy_m
                q1_h1_rows.append(rec)

    if q1_h1_rows:
        validate_open_training_request(
            q1_h1_rows,
            feature_columns=(),
            cutoff_month="2018-12",
            tier="tier2",
            allow_locked_test=False,
            allow_closed_post_cutoff=False,
        )

    # 4. Metadata-only sealed Q2/Q4 locked-test availability summary (NEVER reads raw price files)
    sealed_meta = compute_sealed_test_metadata_coverage(
        entity_master_rows=entity_master_rows,
        pools=pools,
        test_sample_path=test_sample_path,
        locked_bookkeeping_path=locked_bookkeeping_path,
    )

    return {
        "pools": pools,
        "em_by_id": em_by_id,
        "macro_rows_seen": macro_rows_seen,
        "macro_eco_stats": macro_eco_stats,
        "us_macro_by_month": us_macro_by_month,
        "t1_rows_seen": t1_rows_seen,
        "t1_quad_stats": t1_quad_stats,
        "t1_missing_reasons": t1_missing_reasons,
        "t2_rows_seen": t2_rows_seen,
        "t2_fieldnames": t2_fieldnames,
        "t2_quad_h": t2_quad_h,
        "t2_missing_reasons": t2_missing_reasons,
        "q1_usable_by_buy_year": q1_usable_by_buy_year,
        "q1_h1_rows": q1_h1_rows,
        "sealed_meta": sealed_meta,
        "guard_counts": {
            "locked_test_rows_read": locked_test_rows_read,
            "post_2018_value_rows_stored": post_2018_value_rows_stored,
        },
    }


def _months_in_range_ym(ym_set, w0, w1):
    """Counts unique YYYY-MM strings inside [w0, w1]. Pure function."""
    return sum(1 for ym in ym_set if w0 <= ym <= w1)


def compute_sealed_test_metadata_coverage(*, entity_master_rows, pools, test_sample_path=None, locked_bookkeeping_path=None):
    """Computes strictly value-free metadata coverage for sealed Q2/Q4 quadrants without touching raw price files. Pure given manifest tables."""
    if not locked_bookkeeping_path or not Path(locked_bookkeeping_path).is_file():
        return {"status": "manifest_not_present"}
    tw_b_ids = set()
    if test_sample_path and Path(test_sample_path).is_file():
        with open(test_sample_path, encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                if r.get("jurisdiction_exchange") == "TW":
                    tw_b_ids.add(str(r["entity_id"]))

    with open(locked_bookkeeping_path, encoding="utf-8", newline="") as fh:
        bk_rows = list(csv.DictReader(fh, delimiter="\t"))
    em_by_id = pools["em_by_id"]
    tw_on_disk_ids = set()
    tw_b_on_disk_ids = set()
    us_complete_ids = set()
    us_status_counts = Counter()
    tw_status_counts = Counter()
    for r in bk_rows:
        eid = str(r.get("entity_id") or "")
        jx = str(r.get("jurisdiction_exchange") or "")
        st = str(r.get("bookkeeping_status") or "")
        f_cnt = int(r.get("files_on_disk") or 0)
        if jx == "TW":
            tw_status_counts[st] += 1
            if f_cnt > 0:
                tw_on_disk_ids.add(eid)
                if eid in tw_b_ids:
                    tw_b_on_disk_ids.add(eid)
        elif jx == "US":
            us_status_counts[st] += 1
            if st == "complete":
                us_complete_ids.add(eid)

    q_windows = (
        ("Q2_18", "2000-02", "2018-12", "2018-10-31", "2004-02-01", "2000-02-01"),
        ("Q4_18", "2019-01", "2026-11", "2026-09-30", "2019-03-01", "2019-03-01"),
        ("Q2_22", "2000-02", "2022-12", "2022-10-31", "2004-02-01", "2000-02-01"),
        ("Q4_22", "2023-01", "2026-11", "2026-09-30", "2023-03-01", "2023-03-01"),
    )

    def _subset_cov(tw_set):
        active_ids = tw_set | us_complete_ids
        out_q = {}
        for q_lbl, w0, w1, max_ipo, min_dl_tw, min_dl_us in q_windows:
            c_by_sid = Counter()
            tw_n, us_n = 0, 0
            for eid in sorted(active_ids):
                em = em_by_id.get(eid)
                if not em:
                    continue
                ipo = str(em.get("ipo_date") or "").strip()
                dl = str(em.get("delisting_date") or "").strip()
                jx = str(em.get("jurisdiction_exchange") or "")
                min_dl = min_dl_tw if jx == "TW" else min_dl_us
                if ipo and ipo > max_ipo:
                    continue
                if dl and dl < min_dl:
                    continue
                c_by_sid[em["sampling_stratum_id"]] += 1
                if jx == "TW":
                    tw_n += 1
                elif jx == "US":
                    us_n += 1
            sorted_c_by_sid = dict(sorted(c_by_sid.items()))
            k3a = _compute_kish_from_stratum_counts(sorted_c_by_sid, pools["test_pool_3a"])
            k3b = _compute_kish_from_stratum_counts(sorted_c_by_sid, pools["test_pool_3b"])
            out_q[q_lbl] = {
                "tw_feasible_cos": tw_n,
                "us_complete_cos": us_n,
                "n_eff_kish_3a": k3a["n_eff_kish"],
                "covered_pool_share_3a": k3a["covered_pool_share"],
                "frame_effective_n_3a": k3a["frame_effective_n"],
                "n_covered_strata": k3a["n_covered_strata"],
                "n_eff_kish_3b": k3b["n_eff_kish"],
                "meets_n_eff_30": k3a["n_eff_kish"] >= 30.0,
            }
        return out_q

    return {
        "status": "ok_metadata_only",
        "tw_bookkeeping_status": dict(sorted(tw_status_counts.items())),
        "us_bookkeeping_status": dict(sorted(us_status_counts.items())),
        "tw_test_a": _subset_cov(tw_on_disk_ids),
        "tw_test_b": _subset_cov(tw_b_on_disk_ids),
    }


def compute_plan_section6_completeness_accuracy_precision(ctx, *, align_summary, measure_census_rows, family_specs):
    """Computes Plan Section 6 Completeness, Accuracy, and Precision diagnostics across open quadrants, horizons, and macro series. Pure given streamed context."""
    pools = ctx["pools"]
    t2_quad_h = ctx["t2_quad_h"]

    # 1. Macro series completeness out of 971 months
    macro_summary = []
    for eco, erec in sorted(ctx["macro_eco_stats"].items()):
        m_sorted = sorted(erec["months"])
        m_ints = [_month_to_int(m) for m in m_sorted]
        max_gap = max((m_ints[i] - m_ints[i - 1] - 1 for i in range(1, len(m_ints))), default=0)
        pop_cols = sum(1 for ms in erec["col_months"].values() if len(ms) > 0)
        macro_summary.append({
            "economy_iso2": eco,
            "months_present": len(m_sorted),
            "pct_of_971": len(m_sorted) / 971.0,
            "first_month": m_sorted[0] if m_sorted else "",
            "last_month": m_sorted[-1] if m_sorted else "",
            "longest_gap_months": max_gap,
            "populated_macro_columns": pop_cols,
        })

    # 2. Quadrant x Horizon summary (Tier 1 & Tier 2 h={1,12,36,60})
    quadrants_summary = {}
    for q_id, cut_m, *_rest, mode_tag in OPEN_QUADRANT_SPECS:
        t1s = ctx["t1_quad_stats"][q_id]
        t1_c3a = _compute_kish_from_stratum_counts(dict(sorted(t1s["obs_cos_by_sid"].items())), pools["pool_train_3a"])
        horizons_out = {}
        for h in TIER2_HORIZONS_LOCKED:
            cell = t2_quad_h[(q_id, h)]
            tot = cell["total_rows"]
            dl_n = cell["target_status"].get("target_delisted_during_hold", 0)
            sorted_obs_sid = dict(sorted(cell["obs_cos_by_sid"].items()))
            k3a = _compute_kish_from_stratum_counts(sorted_obs_sid, pools["pool_train_3a"])
            k3b = _compute_kish_from_stratum_counts(sorted_obs_sid, pools["pool_train_3b"])
            b2b = count_back_to_back_periods(cell["months"], h) if cell["months"] else 0
            fam_ge30 = sum(1 for fo in cell["fam_obs"].values() if len(fo["cos"]) >= 30)
            h_rec = {
                "total_in_role_rows": tot,
                "observed_full_month_rows": cell["obs_rows"],
                "n_companies": len(cell["obs_cos"]),
                "n_tw_companies": len(cell["tw_cos"]),
                "n_us_companies": len(cell["us_cos"]),
                "tw_company_share": len(cell["tw_cos"]) / max(1, len(cell["obs_cos"])),
                "back_to_back_periods": b2b,
                "meets_min_3_b2b": b2b >= 3,
                "n_eff_kish_3a": k3a["n_eff_kish"],
                "covered_pool_share_3a": k3a["covered_pool_share"],
                "frame_effective_n_3a": k3a["frame_effective_n"],
                "n_covered_strata": k3a["n_covered_strata"],
                "n_eff_kish_3b": k3b["n_eff_kish"],
                "delisted_during_hold_count": dl_n,
                "delisted_during_hold_share": (dl_n / tot) if tot > 0 else 0.0,
                "target_status_counts": dict(sorted(cell["target_status"].items())),
                "families_meeting_n_min_30": fam_ge30,
                "families_total": len(family_specs),
            }
            if h == 1:
                us_8_cnt = sum(1 for vec in cell["scope_cos"]["us_8of8_sec_aligned"].values() if sum(vec) == 8)
                h_rec["section75_scopes"] = {
                    "stage3_global_tw_us_scope": len(cell["scope_cos"]["stage3_global_tw_us_scope"]),
                    "stage4_cross_market_macro_overlap": len(cell["scope_cos"]["stage4_cross_market_macro_overlap"]),
                    "stage3_us_sec_covered_scope": len(cell["scope_cos"]["stage3_us_sec_covered_scope"]),
                    "stage3_us_sec_covered_passes_15": len(cell["scope_cos"]["stage3_us_sec_covered_scope"]) >= 15,
                    "us_8of8_sec_aligned_companies": us_8_cnt,
                }
            horizons_out[f"h{h}"] = h_rec

        quadrants_summary[q_id] = {
            "cutoff_month": cut_m,
            "data_exposure_mode": mode_tag,
            "tier1": {
                "total_rows": t1s["total_rows"],
                "observed_full_month_rows": t1s["target_status"].get("observed_full_month", 0),
                "n_companies": len(t1s["obs_cos"]),
                "n_tw_companies": len(t1s["tw_cos"]),
                "n_us_companies": len(t1s["us_cos"]),
                "n_eff_kish_3a": t1_c3a["n_eff_kish"],
                "target_status_counts": dict(sorted(t1s["target_status"].items())),
            },
            "tier2": horizons_out,
        }

    # 3. Usable entries by start year inside open Q1(2018-12)
    q1_by_year = {}
    for h in TIER2_HORIZONS_LOCKED:
        y_map = {}
        for (qh, yr), cnt in sorted(ctx["q1_usable_by_buy_year"].items()):
            if qh == h:
                y_map[yr] = cnt
        q1_by_year[f"h{h}"] = y_map

    # 4. Per-family multi-quadrant availability table (h=1 across Q1_18, Q3_18, Q1_22, Q3_22)
    family_quadrant_coverage = []
    for sp in family_specs:
        fid = sp["family_id"]
        by_q = {}
        for q_id, *_ in OPEN_QUADRANT_SPECS:
            fo = t2_quad_h[(q_id, 1)]["fam_obs"][fid]
            n_co = len(fo["cos"])
            by_q[q_id] = {
                "n_rows": fo["n_rows"],
                "n_companies": n_co,
                "n_tw": len(fo["tw_cos"]),
                "n_us": len(fo["us_cos"]),
                "meets_n_min_30": n_co >= 30,
                "months_covered": len(fo["months"]),
            }
        family_quadrant_coverage.append({
            "family_id": fid,
            "origin": sp["origin"],
            "level": sp["level"],
            "columns": list(sp["columns"]),
            "by_quadrant_h1": by_q,
        })

    # 5. Precision metadata from Stage 2 measure census
    freq_counts = Counter()
    unit_valid_cnt = 0
    for r in measure_census_rows:
        freq_counts[str(r.get("native_frequency") or "unknown")] += 1
        if str(r.get("unit_record_valid") or "") == "yes":
            unit_valid_cnt += 1

    return {
        "completeness": {
            "quadrants": quadrants_summary,
            "family_coverage_h1_all_quadrants": family_quadrant_coverage,
            "q1_18_usable_entries_by_buy_year": q1_by_year,
            "tier1_missing_reason_counts": {k: dict(sorted(v.items())) for k, v in ctx["t1_missing_reasons"].items()},
            "tier2_missing_reason_counts": {k: dict(sorted(v.items())) for k, v in ctx["t2_missing_reasons"].items()},
            "macro_panel_by_economy_out_of_971": macro_summary,
        },
        "accuracy_and_causal_contracts": {
            "align_entries_summary": align_summary,
            "bls_direct_vs_dbnomics_overlap": align_summary.get("parser_schema_audit", {}).get("bls_direct_vs_dbnomics_overlap", {}),
            "sec_parse_audit": align_summary.get("sec_parse_audit", {}),
            "macro_schema_mismatch_count": align_summary.get("parser_schema_audit", {}).get("macro_schema_mismatch_count"),
            "tw_fmsrfk_neg_turnover_nulled": align_summary.get("tw_fmsrfk_neg_turnover_nulled"),
            "tw_fmsrfk_neg_vwap_repaired": align_summary.get("tw_fmsrfk_neg_vwap_repaired"),
            "us_sec_shares_scale_anomalies_flagged": align_summary.get("us_sec_shares_scale_anomalies_flagged"),
            "locked_test_companies_aligned": align_summary.get("locked_test_companies_aligned"),
        },
        "precision": {
            "stage2_census_datasets": len(measure_census_rows),
            "stage2_unit_records_valid": unit_valid_cnt,
            "stage2_native_frequency_counts": dict(sorted(freq_counts.items())),
            "sec_validity_period_exactness": "Exact 10-K/10-Q/20-F period_start/period_end + PIT filed_date <= buy_month-31 enforced in Tier 2",
            "twse_valuation_precision": "BWIBBU_d exact last trading day per month; FMSRFK exact calendar month H/L + MI_INDEX close",
        },
    }


def _compute_ipw_and_unweighted_smd_table(obs_em_rows, frame_em_rows, draw_prob_map):
    """Computes Plan §7.3 item 5 binary balance SMD table comparing sample (unweighted & IPW) vs reference frame. Pure function."""
    if not obs_em_rows or not frame_em_rows:
        return []
    checks = (
        ("exchange_is_US", lambda e: e.get("exchange_group") == "US"),
        ("exchange_is_TW", lambda e: e.get("exchange_group") == "TW"),
        ("is_active", lambda e: e.get("active_or_delisted") == "active"),
        ("is_delisted", lambda e: e.get("active_or_delisted") == "delisted"),
        ("sec_tagged_reporter", lambda e: e.get("sec_tagged_reporter") == "yes"),
        ("listing_pre_2000", lambda e: e.get("listing_era") == "pre_2000"),
        ("listing_2000_2009", lambda e: e.get("listing_era") == "2000_2009"),
        ("listing_2010_on", lambda e: e.get("listing_era") == "2010_on"),
        ("domestic_filer", lambda e: e.get("domestic_vs_foreign_filer") == "domestic"),
        ("foreign_filer", lambda e: e.get("domestic_vs_foreign_filer") == "foreign"),
    )
    tot_w = math.fsum(1.0 / draw_prob_map[r["entity_id"]] for r in obs_em_rows if r["entity_id"] in draw_prob_map) or 1.0
    out = []
    for attr, fn in checks:
        obs_f = [bool(fn(r)) for r in obs_em_rows]
        frm_f = [bool(fn(r)) for r in frame_em_rows]
        p_unw = sum(obs_f) / len(obs_f)
        p_ipw = math.fsum((1.0 / draw_prob_map[r["entity_id"]]) for r in obs_em_rows if r["entity_id"] in draw_prob_map and fn(r)) / tot_w
        p_frm = sum(frm_f) / len(frm_f)
        smd_unw = compute_binary_smd(obs_f, frm_f)
        denom_ipw = math.sqrt(0.5 * (p_ipw * (1.0 - p_ipw) + p_frm * (1.0 - p_frm)))
        if denom_ipw > 0.0:
            smd_ipw = (p_ipw - p_frm) / denom_ipw
        elif p_ipw == p_frm:
            smd_ipw = 0.0
        else:
            smd_ipw = math.copysign(math.inf, p_ipw - p_frm)
        out.append({
            "attribute": attr,
            "sample_unweighted_share": round(p_unw, 4),
            "sample_ipw_share": round(p_ipw, 4),
            "frame_share": round(p_frm, 4),
            "smd_unweighted": round(smd_unw, 4) if math.isfinite(smd_unw) else str(smd_unw),
            "smd_ipw": round(smd_ipw, 4) if math.isfinite(smd_ipw) else str(smd_ipw),
            "imbalanced_unweighted_gt_0_1": abs(smd_unw) > 0.1,
            "imbalanced_ipw_gt_0_1": abs(smd_ipw) > 0.1,
        })
    return out


def compute_skew_and_balance_diagnostics(ctx, *, entity_master_rows, feasible_pool_overrides):
    """Computes Plan §6 Skew & Balance diagnostics: 26-stratum shares, SMDs (unweighted & IPW, Option 3a & 3b), SIC/economy/decade shares, and missingness correlations. Pure given context."""
    q1_rows = ctx["q1_h1_rows"]
    pools = ctx["pools"]
    em_by_id = ctx["em_by_id"]
    em_3a = pools["em_3a"]

    obs_by_sid = Counter()
    obs_eids = sorted({r["entity_id"] for r in q1_rows})
    for eid in obs_eids:
        em = em_by_id[eid]
        obs_by_sid[em["sampling_stratum_id"]] += 1

    # Full 26-stratum sample share vs feasible train pool share (Option 3a primary & 3b sensitivity)
    tot_obs = len(obs_eids)
    tot_pool_3a = sum(pools["pool_train_3a"].values()) or 1
    tot_pool_3b = sum(pools["pool_train_3b"].values()) or 1
    stratum_table = []
    for sid in sorted(pools["pool_train_3a"]):
        n_obs = obs_by_sid.get(sid, 0)
        p_3a = pools["pool_train_3a"][sid]
        p_3b = pools["pool_train_3b"][sid]
        stratum_table.append({
            "stratum_id": sid,
            "jurisdiction_exchange": pools["jx_by_stratum"].get(sid, ""),
            "n_q1_h1_observed": n_obs,
            "sample_share": n_obs / max(1, tot_obs),
            "feasible_train_pool_3a": p_3a,
            "feasible_pool_share_3a": p_3a / tot_pool_3a,
            "raw_train_pool_3b": p_3b,
            "raw_pool_share_3b": p_3b / tot_pool_3b,
            "ipw_weight_3a": (p_3a / n_obs) if n_obs > 0 else None,
            "meets_n_min_30": n_obs >= 30,
        })

    # Realized IPW SMDs on Option 3a (primary) and Option 3b (sensitivity)
    obs_em_rows = [em_by_id[eid] for eid in obs_eids]
    ipw_3a = compute_realized_stratum_ipw_weights(obs_eids, entity_master_rows, side="train_company", feasible_pool_overrides=feasible_pool_overrides)
    ipw_3b = compute_realized_stratum_ipw_weights(obs_eids, entity_master_rows, side="train_company", feasible_pool_overrides=None)
    smd_3a = _compute_ipw_and_unweighted_smd_table(obs_em_rows, em_3a, ipw_3a["draw_prob_by_company"])
    smd_3b = _compute_ipw_and_unweighted_smd_table(obs_em_rows, entity_master_rows, ipw_3b["draw_prob_by_company"])
    vc_vs_frame = compute_frame_balance_table(entity_master_rows)

    # Entry shares by jurisdiction, home_economy, decade, listing_era, and 2-digit SIC group
    n_q1 = max(1, len(q1_rows))
    by_jx = Counter(r.get("jurisdiction_exchange", "") for r in q1_rows)
    by_eco = Counter(r.get("home_economy_iso2", "") for r in q1_rows)
    by_era = Counter(em_by_id[r["entity_id"]].get("listing_era", "unknown") for r in q1_rows)
    by_decade = Counter(("pre_2000" if r["buy_month"] < "2000-01" else ("2000s" if r["buy_month"] <= "2009-12" else "2010s_pre_covid")) for r in q1_rows)
    by_sic2 = Counter()
    for r in q1_rows:
        sic = str(r.get("sic_code") or em_by_id[r["entity_id"]].get("sic") or "").strip()
        by_sic2[sic[:2] if len(sic) >= 2 and sic[:2].isdigit() else "unknown"] += 1

    # Correlation of missingness flags with exchange, era (pre-2009 vs 2009+), delisted status, and SIC known vs unknown
    np, _sp_stats = _require_numpy_scipy()
    n_rows = len(q1_rows)
    f_is_tw = np.array([1.0 if r.get("jurisdiction_exchange") == "TW" else 0.0 for r in q1_rows], dtype=np.float64)
    f_is_2009p = np.array([1.0 if r.get("buy_month", "") >= "2009-01" else 0.0 for r in q1_rows], dtype=np.float64)
    f_is_del = np.array([1.0 if em_by_id[r["entity_id"]].get("active_or_delisted") == "delisted" else 0.0 for r in q1_rows], dtype=np.float64)
    f_sic_pre50 = np.array([1.0 if (str(r.get("sic_code") or em_by_id[r["entity_id"]].get("sic") or "")[:2].isdigit() and int(str(r.get("sic_code") or em_by_id[r["entity_id"]].get("sic") or "")[:2]) < 50) else 0.0 for r in q1_rows], dtype=np.float64)

    def _safe_bin_corr(a, b):
        if n_rows < 2:
            return None
        sa, sb = float(np.std(a)), float(np.std(b))
        if sa < 1e-12 or sb < 1e-12:
            return None
        v = float(np.corrcoef(a, b)[0, 1])
        return round(v, 4) if math.isfinite(v) else None

    miss_corrs = []
    for mid, mcols in MISSINGNESS_FLAG_SPECS:
        m_ind = np.array([1.0 if any(_parse_float_opt(r.get(c)) is None for c in mcols) else 0.0 for r in q1_rows], dtype=np.float64)
        n_m = int(np.sum(m_ind > 0.5))
        tw_m = (int(np.sum((m_ind > 0.5) & (f_is_tw > 0.5))) / max(1, int(np.sum(f_is_tw > 0.5))))
        us_m = (int(np.sum((m_ind > 0.5) & (f_is_tw < 0.5))) / max(1, int(np.sum(f_is_tw < 0.5))))
        pre09_m = (int(np.sum((m_ind > 0.5) & (f_is_2009p < 0.5))) / max(1, int(np.sum(f_is_2009p < 0.5))))
        p09_m = (int(np.sum((m_ind > 0.5) & (f_is_2009p > 0.5))) / max(1, int(np.sum(f_is_2009p > 0.5))))
        miss_corrs.append({
            "missing_flag_id": mid,
            "columns": list(mcols),
            "overall_missing_rate": n_m / max(1, n_rows),
            "tw_missing_rate": tw_m,
            "us_missing_rate": us_m,
            "pre_2009_missing_rate": pre09_m,
            "2009_2018_missing_rate": p09_m,
            "corr_with_exchange_TW": _safe_bin_corr(m_ind, f_is_tw),
            "corr_with_era_2009plus": _safe_bin_corr(m_ind, f_is_2009p),
            "corr_with_delisted": _safe_bin_corr(m_ind, f_is_del),
            "corr_with_sic_lt_50": _safe_bin_corr(m_ind, f_sic_pre50),
        })

    return {
        "stratum_table_26": stratum_table,
        "smd_balance": {
            "very_complete_vs_full_frame": vc_vs_frame,
            "open_q1_h1_vs_feasible_frame_3a": smd_3a,
            "open_q1_h1_vs_raw_frame_3b_sensitivity": smd_3b,
            "n_imbalanced_ipw_3a_gt_0_1": sum(1 for r in smd_3a if r["imbalanced_ipw_gt_0_1"]),
            "n_imbalanced_unweighted_3a_gt_0_1": sum(1 for r in smd_3a if r["imbalanced_unweighted_gt_0_1"]),
        },
        "q1_h1_entry_shares": {
            "by_jurisdiction": {k: {"rows": v, "share": v / n_q1} for k, v in sorted(by_jx.items())},
            "by_home_economy": {k: {"rows": v, "share": v / n_q1} for k, v in sorted(by_eco.items())},
            "by_listing_era": {k: {"rows": v, "share": v / n_q1} for k, v in sorted(by_era.items())},
            "by_decade": {k: {"rows": v, "share": v / n_q1} for k, v in sorted(by_decade.items())},
            "by_sic2_top15": [{"sic2": k, "rows": v, "share": v / n_q1} for k, v in sorted(by_sic2.items(), key=lambda kv: (-kv[1], kv[0]))[:15]],
            "n_distinct_known_sic2": sum(1 for k in by_sic2 if k != "unknown"),
        },
        "missingness_correlations": miss_corrs,
    }


def _score_option2a_benchmarks_on_rows(sub_rows, entity_master_rows, *, feasible_pool_overrides, m_distribution="student_t"):
    """Computes Option 2A Student-t(m) + Hurdle-LogNormal(w) Purged Time-Block baseline Score and gains on already-benchmarked families. Pure function."""
    np, _ = _require_numpy_scipy()
    if len(sub_rows) < 20 or len({r["entity_id"] for r in sub_rows}) < 3:
        return {"status": "insufficient_rows_or_companies", "n_rows": len(sub_rows)}
    eids = [r["entity_id"] for r in sub_rows]
    uniq = sorted(set(eids))
    # Filter feasible overrides strictly to strata present in sub_rows or known in entity_master_rows
    dp = compute_realized_stratum_ipw_weights(uniq, entity_master_rows, side="train_company", feasible_pool_overrides=feasible_pool_overrides)["draw_prob_by_company"]
    folds = build_purged_time_block_folds(sub_rows, tier="tier2", horizon_months=1)
    if not folds:
        return {"status": "insufficient_time_blocks", "n_rows": len(sub_rows)}

    m_arr = np.array([float(r["m_direction"]) for r in sub_rows], dtype=np.float64)
    w_arr = np.array([float(r["w_gap"]) for r in sub_rows], dtype=np.float64)
    ev_base = evaluate_cv_model_pair(np.zeros((len(sub_rows), 0), dtype=np.float64), m_arr, w_arr, eids, folds, dp, m_distribution=m_distribution)

    specs = (
        ("positive_control_past_range", ("lag1_w_gap",), "entry", "primary"),
        ("shares_payouts_primary", ("trailing_12m_div_yield",), "company", "primary"),
        ("shares_payouts_alt_rank", ("trailing_12m_div_yield",), "company", "alternate"),
        ("inflation_primary", ("imf_cpi_annual_pct",), "economy", "primary"),
        ("gov_debt_gdp_primary", ("imf_gov_debt_gdp",), "economy", "primary"),
    )
    gains = {}
    for label, cols, lvl, fmode in specs:
        k_idx, X_mat, _ = extract_family_dataset(sub_rows, cols, level=lvl, form_mode=fmode, tier="tier2")
        if len(k_idx) < 20:
            gains[label] = {"status": "insufficient_rows", "n_rows": len(k_idx)}
            continue
        f_sub = [sub_rows[i] for i in k_idx]
        f_eids = [r["entity_id"] for r in f_sub]
        if len(set(f_eids)) < 3:
            gains[label] = {"status": "insufficient_companies", "n_rows": len(f_sub)}
            continue
        f_folds = build_purged_time_block_folds(f_sub, tier="tier2", horizon_months=1)
        if not f_folds:
            gains[label] = {"status": "insufficient_folds", "n_rows": len(f_sub)}
            continue
        f_dp = compute_realized_stratum_ipw_weights(sorted(set(f_eids)), entity_master_rows, side="train_company", feasible_pool_overrides=feasible_pool_overrides)["draw_prob_by_company"]
        fm = np.array([float(r["m_direction"]) for r in f_sub], dtype=np.float64)
        fw = np.array([float(r["w_gap"]) for r in f_sub], dtype=np.float64)
        ev = evaluate_cv_model_pair(X_mat, fm, fw, f_eids, f_folds, f_dp, m_distribution=m_distribution)
        gains[label] = {
            "status": "ok",
            "n_rows": len(f_sub),
            "n_companies": ev["n_companies"],
            "tb_gain_ipw": ev["gain_ipw"],
            "tb_gain_m_ipw": ev["gain_m_ipw"],
            "tb_gain_w_ipw": ev["gain_w_ipw"],
            "se_company_ipw": ev["se_company_ipw"],
            "se_fold_block": ev["se_fold_block"],
        }

    return {
        "status": "ok",
        "n_rows": len(sub_rows),
        "n_companies": len(uniq),
        "n_eff_kish": ev_base["n_eff_kish"],
        "baseline_tb_ipw_score": ev_base["base_ipw_score"],
        "m_mae_pct_pts": ev_base["cand_m_mae_pct_pts"],
        "m_rmse_pct_pts": ev_base["cand_m_rmse_pct_pts"],
        "benchmark_gains": gains,
    }


def run_survivor_replay_diagnostic(q1_h1_rows, entity_master_rows, *, feasible_pool_overrides, m_distribution="student_t"):
    """Plan §7.3 item 6a zero-cost Survivor Replay on 2010–2018 open Q1 data comparing full cohort vs dropping pre-2019 and all-2026 delistings. Pure function."""
    np, _ = _require_numpy_scipy()
    em_by_id = {str(r["entity_id"]): r for r in entity_master_rows}
    rows_2010 = [r for r in q1_h1_rows if r.get("buy_month", "") >= "2010-01"]
    if len(rows_2010) < 20:
        return {"status": "insufficient_2010plus_rows", "n_rows": len(rows_2010)}

    def _is_del_le_2018(eid):
        dl = str(em_by_id[eid].get("delisting_date") or "").strip()
        return bool(dl and dl <= "2018-12-31")

    def _is_del_any(eid):
        return em_by_id[eid].get("active_or_delisted") == "delisted"

    cohorts = (
        ("all_2010_2018_unbiased", rows_2010),
        ("drop_delisted_le_2018", [r for r in rows_2010 if not _is_del_le_2018(r["entity_id"])]),
        ("drop_all_delisted_2026_survivor_bias", [r for r in rows_2010 if not _is_del_any(r["entity_id"])]),
    )

    out_cohorts = {}
    for cid, crows in cohorts:
        if not crows:
            out_cohorts[cid] = {"status": "empty"}
            continue
        uniq = sorted({r["entity_id"] for r in crows})
        m_v = np.array([float(r["m_direction"]) for r in crows], dtype=np.float64)
        w_v = np.array([float(r["w_gap"]) for r in crows], dtype=np.float64)
        m_q01, m_q50, m_q99 = _compute_quantiles_p01_p50_p99(m_v)
        w_q01, w_q50, w_q99 = _compute_quantiles_p01_p50_p99(w_v)
        scored = _score_option2a_benchmarks_on_rows(crows, entity_master_rows, feasible_pool_overrides=feasible_pool_overrides, m_distribution=m_distribution)
        out_cohorts[cid] = {
            "n_rows": len(crows),
            "n_companies": len(uniq),
            "n_tw_companies": sum(1 for eid in uniq if em_by_id[eid].get("jurisdiction_exchange") == "TW"),
            "n_us_companies": sum(1 for eid in uniq if em_by_id[eid].get("jurisdiction_exchange") == "US"),
            "n_delisted_companies": sum(1 for eid in uniq if _is_del_any(eid)),
            "m_direction_stats": {"mean": float(np.mean(m_v)), "sd": float(np.std(m_v)), "p01": m_q01, "p50": m_q50, "p99": m_q99},
            "w_gap_stats": {"mean": float(np.mean(w_v)), "sd": float(np.std(w_v)), "zero_rate": float(np.mean(w_v <= 1e-12)), "p01": w_q01, "p50": w_q50, "p99": w_q99},
            "option2a_evaluation": scored,
        }

    ref = out_cohorts["all_2010_2018_unbiased"]
    deltas = {}
    if ref.get("option2a_evaluation", {}).get("status") == "ok":
        for cid in ("drop_delisted_le_2018", "drop_all_delisted_2026_survivor_bias"):
            sub_ev = out_cohorts.get(cid, {}).get("option2a_evaluation", {})
            if sub_ev.get("status") != "ok":
                continue
            g_diff = {}
            for fk, fv in ref["option2a_evaluation"]["benchmark_gains"].items():
                sv = sub_ev["benchmark_gains"].get(fk, {})
                if fv.get("status") == "ok" and sv.get("status") == "ok":
                    g_diff[fk] = sv["tb_gain_ipw"] - fv["tb_gain_ipw"]
            deltas[cid] = {
                "delta_companies": out_cohorts[cid]["n_companies"] - ref["n_companies"],
                "delta_rows": out_cohorts[cid]["n_rows"] - ref["n_rows"],
                "delta_mean_m": out_cohorts[cid]["m_direction_stats"]["mean"] - ref["m_direction_stats"]["mean"],
                "delta_mean_w": out_cohorts[cid]["w_gap_stats"]["mean"] - ref["w_gap_stats"]["mean"],
                "delta_baseline_tb_score": sub_ev["baseline_tb_ipw_score"] - ref["option2a_evaluation"]["baseline_tb_ipw_score"],
                "delta_benchmark_gains": g_diff,
            }

    return {"status": "ok", "cohorts": out_cohorts, "survivorship_bias_deltas_vs_unbiased": deltas}


def run_completeness_replay_diagnostic(q1_h1_rows, entity_master_rows, *, master_seed, feasible_pool_overrides, m_distribution="student_t"):
    """Plan §7.3 item 6b zero-cost Completeness Replay: masks S00_very_complete rows to match non-VC missingness patterns deterministically. Pure function."""
    cols_to_audit = ("lag1_w_gap", "trailing_12m_div_yield", "book_to_market", "operating_margin", "imf_cpi_annual_pct", "home_credit_spread")
    s00_rows = [r for r in q1_h1_rows if r.get("sampling_stratum_id") == "S00_very_complete"]
    tw_nonvc = [r for r in q1_h1_rows if r.get("jurisdiction_exchange") == "TW" and r.get("sampling_stratum_id") != "S00_very_complete"]
    us_nonvc = [r for r in q1_h1_rows if r.get("jurisdiction_exchange") == "US" and r.get("sampling_stratum_id") != "S00_very_complete"]

    def _era_miss_rates(grp_rows):
        rates = {}
        for era_lbl, pred in (("pre_2009", lambda ym: ym < "2009-01"), ("2009_2018", lambda ym: ym >= "2009-01")):
            erows = [r for r in grp_rows if pred(r.get("buy_month", ""))]
            rates[era_lbl] = {
                "n_rows": len(erows),
                "col_missing_rate": {
                    c: (sum(1 for r in erows if _parse_float_opt(r.get(c)) is None) / len(erows)) if erows else 1.0
                    for c in cols_to_audit
                },
            }
        return rates

    pattern_rates = {
        "s00_very_complete": _era_miss_rates(s00_rows),
        "tw_non_vc": _era_miss_rates(tw_nonvc),
        "us_non_vc": _era_miss_rates(us_nonvc),
    }

    if len(s00_rows) < 20 or len({r["entity_id"] for r in s00_rows}) < 3:
        return {"status": "insufficient_s00_rows", "era_missing_patterns": pattern_rates}

    unmasked_s00 = _score_option2a_benchmarks_on_rows(s00_rows, entity_master_rows, feasible_pool_overrides=feasible_pool_overrides, m_distribution=m_distribution)
    tw_nonvc_eval = _score_option2a_benchmarks_on_rows(tw_nonvc, entity_master_rows, feasible_pool_overrides=feasible_pool_overrides, m_distribution=m_distribution)
    us_nonvc_eval = _score_option2a_benchmarks_on_rows(us_nonvc, entity_master_rows, feasible_pool_overrides=feasible_pool_overrides, m_distribution=m_distribution)

    # Sort S00 rows deterministically before masking with independent seeded RNG stream
    sorted_s00 = sorted(s00_rows, key=lambda r: (r["entity_id"], r["buy_month"]))
    replay_results = {}
    for pat_name in ("us_non_vc", "tw_non_vc"):
        rng = random.Random(derive_stream_seed_int(str(master_seed), f"stage5_analyze_gaps|completeness_replay|{pat_name}"))
        pat = pattern_rates[pat_name]
        masked_rows = []
        for r in sorted_s00:
            era = "pre_2009" if r.get("buy_month", "") < "2009-01" else "2009_2018"
            mc = pat[era]["col_missing_rate"]
            nr = dict(r)
            for c in cols_to_audit:
                target_miss = mc[c]
                cur_obs = _parse_float_opt(nr.get(c)) is not None
                cur_miss = pattern_rates["s00_very_complete"][era]["col_missing_rate"][c]
                if cur_obs and target_miss > cur_miss and cur_miss < 1.0:
                    drop_prob = min(1.0, (target_miss - cur_miss) / max(1e-9, 1.0 - cur_miss))
                    if rng.random() < drop_prob:
                        nr[c] = ""
            masked_rows.append(nr)
        replay_results[f"s00_masked_to_{pat_name}"] = _score_option2a_benchmarks_on_rows(
            masked_rows, entity_master_rows, feasible_pool_overrides=feasible_pool_overrides, m_distribution=m_distribution
        )

    return {
        "status": "ok",
        "era_missing_patterns": pattern_rates,
        "s00_unmasked_option2a": unmasked_s00,
        "s00_masked_replays": replay_results,
        "observed_tw_non_vc_option2a": tw_nonvc_eval,
        "observed_us_non_vc_option2a": us_nonvc_eval,
    }


def run_jurisdiction_mapping_diagnostic(q1_h1_rows, us_macro_by_month, entity_master_rows, *, feasible_pool_overrides, m_distribution="student_t"):
    """Plan §7.3 item 7 Jurisdiction Mapping Test on non-domestic FPIs: compares G1-21 canonical `home_economy_macro` vs counterfactual `listing_exchange_US_macro`. Pure function."""
    np, _ = _require_numpy_scipy()
    fpi_rows = [r for r in q1_h1_rows if r.get("jurisdiction_exchange") and r.get("home_economy_iso2") and r["jurisdiction_exchange"] != r["home_economy_iso2"]]
    if not fpi_rows:
        return {"status": "no_fpi_rows_in_q1_h1"}

    fpi_cos = sorted({r["entity_id"] for r in fpi_rows})
    by_eco = Counter(r["home_economy_iso2"] for r in fpi_rows)
    by_eco_cos = {}
    for r in fpi_rows:
        by_eco_cos.setdefault(r["home_economy_iso2"], set()).add(r["entity_id"])

    # Counterfactual rows substituting US listing-exchange macro values on shared columns
    listing_us_rows = []
    for r in fpi_rows:
        alt = dict(r)
        us_m = us_macro_by_month.get(r["buy_month"], {})
        for c in JURISDICTION_SHARED_MACRO_COLS:
            if c in us_m:
                alt[c] = us_m[c]
        listing_us_rows.append(alt)

    col_coverage_diff = []
    for c in JURISDICTION_SHARED_MACRO_COLS:
        n_home = sum(1 for r in fpi_rows if _parse_float_opt(r.get(c)) is not None)
        n_us = sum(1 for r in listing_us_rows if _parse_float_opt(r.get(c)) is not None)
        col_coverage_diff.append({
            "column": c,
            "home_economy_valid_rows": n_home,
            "listing_us_valid_rows": n_us,
            "home_coverage_rate": n_home / len(fpi_rows),
            "listing_us_coverage_rate": n_us / len(fpi_rows),
        })

    # Descriptive Option 2A score comparison across canonical-only vs common-observed cross-market macro families
    macro_specs = (
        ("inflation", ("imf_cpi_annual_pct",)),
        ("gov_debt_gdp", ("imf_gov_debt_gdp",)),
        ("housing_trade_money_fx", ("bis_real_eer_broad", "imf_current_account_gdp")),
        ("home_m2_stage4", ("home_m2_12m_pct",)),
    )
    descriptive_scores = {}
    if len(fpi_cos) >= 3:
        for fid, cols in macro_specs:
            k_h, X_h, _ = extract_family_dataset(fpi_rows, cols, level="economy", form_mode="primary", tier="tier2")
            k_u, X_u, _ = extract_family_dataset(listing_us_rows, cols, level="economy", form_mode="primary", tier="tier2")
            common_idx = sorted(set(k_h) & set(k_u))
            rec = {"home_n_rows": len(k_h), "listing_us_n_rows": len(k_u), "common_n_rows": len(common_idx)}
            if len(common_idx) >= 20 and len({fpi_rows[i]["entity_id"] for i in common_idx}) >= 3:
                common_h = [fpi_rows[i] for i in common_idx]
                common_u = [listing_us_rows[i] for i in common_idx]
                c_eids = [r["entity_id"] for r in common_h]
                c_folds = build_purged_time_block_folds(common_h, tier="tier2", horizon_months=1)
                c_dp = compute_realized_stratum_ipw_weights(sorted(set(c_eids)), entity_master_rows, side="train_company", feasible_pool_overrides=feasible_pool_overrides)["draw_prob_by_company"]
                pos_h = {gi: li for li, gi in enumerate(k_h)}
                pos_u = {gi: li for li, gi in enumerate(k_u)}
                Xh_c = np.vstack([X_h[pos_h[gi]] for gi in common_idx])
                Xu_c = np.vstack([X_u[pos_u[gi]] for gi in common_idx])
                cm = np.array([float(r["m_direction"]) for r in common_h], dtype=np.float64)
                cw = np.array([float(r["w_gap"]) for r in common_h], dtype=np.float64)
                if c_folds:
                    ev_h = evaluate_cv_model_pair(Xh_c, cm, cw, c_eids, c_folds, c_dp, m_distribution=m_distribution)
                    ev_u = evaluate_cv_model_pair(Xu_c, cm, cw, c_eids, c_folds, c_dp, m_distribution=m_distribution)
                    rec["common_companies"] = len(set(c_eids))
                    rec["home_tb_gain_ipw"] = ev_h["gain_ipw"]
                    rec["listing_us_tb_gain_ipw"] = ev_u["gain_ipw"]
                    rec["delta_home_minus_listing_us"] = ev_h["gain_ipw"] - ev_u["gain_ipw"]
            descriptive_scores[fid] = rec

    return {
        "status": "descriptive_small_n_fpi_diagnostic",
        "scope_qualifier": f"Descriptive diagnostic strictly over {len(fpi_cos)} US-listed non-US FPI training companies ({len(fpi_rows)} Q1_18 h=1 rows); zero formal inference.",
        "n_fpi_companies": len(fpi_cos),
        "n_fpi_rows": len(fpi_rows),
        "by_home_economy": {k: {"n_companies": len(by_eco_cos[k]), "n_rows": v} for k, v in sorted(by_eco.items())},
        "macro_column_coverage_comparison": col_coverage_diff,
        "common_row_tb_score_comparison_option2a": descriptive_scores,
    }


def run_leave_one_stratum_out_transfer_diagnostic(q1_h1_rows, entity_master_rows, *, feasible_pool_overrides, m_distribution="student_t", min_stratum_companies=MIN_LOSO_STRATUM_COMPANIES):
    """Plan §7.3 item 4 Leave-One-Stratum-Out transfer test: checks both Option 2A model calibration/gain transfer and G1-23 Grid-Bayes 90% predictive-interval coverage. Pure function."""
    np, sp_stats = _require_numpy_scipy()
    by_sid = {}
    for r in q1_h1_rows:
        by_sid.setdefault(r["sampling_stratum_id"], []).append(r)

    eligible_sids = sorted(sid for sid, srows in by_sid.items() if len({r["entity_id"] for r in srows}) >= int(min_stratum_companies))
    if len(eligible_sids) < 2:
        return {"status": "fewer_than_2_eligible_strata", "eligible_strata": eligible_sids}

    # 1. Direct out-of-stratum Option 2A model transfer + calibration (PITs for m and active w > 0)
    direct_transfer = []
    # 2. Within-stratum excess-gain / CV-gain SEs for Grid-Bayes G1-23 leave-one-out predictive interval check
    gb_specs = (
        ("lag1_w_gap", ("lag1_w_gap",), "entry", "primary"),
        ("shares_payouts_alt_rank", ("trailing_12m_div_yield",), "company", "alternate"),
        ("inflation_primary", ("imf_cpi_annual_pct",), "economy", "primary"),
        ("gov_debt_gdp_primary", ("imf_gov_debt_gdp",), "economy", "primary"),
    )
    stratum_records_by_fam = {lbl: [] for lbl, *_ in gb_specs}

    for held_sid in eligible_sids:
        held_rows = by_sid[held_sid]
        train_rows = [r for sid, srows in by_sid.items() if sid != held_sid and sid in eligible_sids for r in srows]
        if len(train_rows) < 20 or len(held_rows) < 10:
            continue
        tr_m = np.array([float(r["m_direction"]) for r in train_rows], dtype=np.float64)
        tr_w = np.array([float(r["w_gap"]) for r in train_rows], dtype=np.float64)
        te_m = np.array([float(r["m_direction"]) for r in held_rows], dtype=np.float64)
        te_w = np.array([float(r["w_gap"]) for r in held_rows], dtype=np.float64)
        mod_base = fit_hurdle_lognormal_joint(np.zeros((len(train_rows), 0), dtype=np.float64), tr_m, tr_w, m_distribution=m_distribution)
        sc_base = score_hurdle_lognormal_joint(mod_base, np.zeros((len(held_rows), 0), dtype=np.float64), te_m, te_w)

        res_m_te = te_m - sc_base["pred_m"]
        sd_m = math.sqrt(float(mod_base["var_m"]))
        if m_distribution == "student_t":
            pit_m = sp_stats.t.cdf(res_m_te / sd_m, df=float(mod_base["m_df"]))
        else:
            pit_m = sp_stats.norm.cdf(res_m_te / sd_m)
        m_cal = compute_calibration_metrics(pit_m)

        pos_te = te_w > 0.0
        w_pos_cal = None
        if int(np.sum(pos_te)) >= 5:
            z_pos = np.log(te_w[pos_te])
            pred_z_val = float(mod_base["beta_z"][0])
            sd_z = math.sqrt(float(mod_base["var_z"]))
            w_pos_cal = compute_calibration_metrics(sp_stats.norm.cdf((z_pos - pred_z_val) / sd_z))

        # Out-of-stratum Score transfers for positive control & shares_payouts alt rank
        fam_transfers = {}
        for fam_lbl, cols, lvl, fmode in (("lag1_w_gap", ("lag1_w_gap",), "entry", "primary"), ("shares_payouts_alt_rank", ("trailing_12m_div_yield",), "company", "alternate")):
            k_tr, X_tr_f, _ = extract_family_dataset(train_rows, cols, level=lvl, form_mode=fmode, tier="tier2")
            k_te, X_te_f, _ = extract_family_dataset(held_rows, cols, level=lvl, form_mode=fmode, tier="tier2")
            if len(k_tr) >= 20 and len(k_te) >= 10:
                sub_tr = [train_rows[i] for i in k_tr]
                sub_te = [held_rows[i] for i in k_te]
                mtr = np.array([float(r["m_direction"]) for r in sub_tr], dtype=np.float64)
                wtr = np.array([float(r["w_gap"]) for r in sub_tr], dtype=np.float64)
                mte = np.array([float(r["m_direction"]) for r in sub_te], dtype=np.float64)
                wte = np.array([float(r["w_gap"]) for r in sub_te], dtype=np.float64)
                mb = fit_hurdle_lognormal_joint(np.zeros((len(sub_tr), 0), dtype=np.float64), mtr, wtr, m_distribution=m_distribution)
                mc = fit_hurdle_lognormal_joint(X_tr_f, mtr, wtr, m_distribution=m_distribution)
                sb = score_hurdle_lognormal_joint(mb, np.zeros((len(sub_te), 0), dtype=np.float64), mte, wte)
                sc = score_hurdle_lognormal_joint(mc, X_te_f, mte, wte)
                fam_transfers[fam_lbl] = {
                    "n_test_rows": len(sub_te),
                    "out_of_stratum_joint_gain": float(np.mean(sc["joint_log10"] - sb["joint_log10"])),
                    "out_of_stratum_m_gain": float(np.mean(sc["m_log10"] - sb["m_log10"])),
                    "out_of_stratum_w_gain": float(np.mean(sc["w_log10"] - sb["w_log10"])),
                }

        direct_transfer.append({
            "held_out_stratum": held_sid,
            "n_held_companies": len({r["entity_id"] for r in held_rows}),
            "n_held_rows": len(held_rows),
            "baseline_joint_score": float(np.mean(sc_base["joint_log10"])),
            "baseline_m_calibration_verdict": m_cal["calibration_verdict"],
            "baseline_m_cov50": m_cal["coverages"].get("50pct", {}).get("empirical"),
            "baseline_m_cov90": m_cal["coverages"].get("90pct", {}).get("empirical"),
            "baseline_m_cov95": m_cal["coverages"].get("95pct", {}).get("empirical"),
            "baseline_w_pos_cal_verdict": w_pos_cal["calibration_verdict"] if w_pos_cal else None,
            "baseline_w_pos_cov95": w_pos_cal["coverages"].get("95pct", {}).get("empirical") if w_pos_cal else None,
            "observed_zero_w_rate": float(np.mean(te_w <= 1e-12)),
            "predicted_zero_w_p0": float(mod_base["p0_hat"]),
            "out_of_stratum_predictor_gains": fam_transfers,
        })

        # Compute within-stratum Purged TB CV gains & SEs for Grid-Bayes G1-23 pooling
        for fam_lbl, cols, lvl, fmode in gb_specs:
            k_s, X_s, _ = extract_family_dataset(held_rows, cols, level=lvl, form_mode=fmode, tier="tier2")
            if len(k_s) < 20:
                continue
            sub_s = [held_rows[i] for i in k_s]
            s_eids = [r["entity_id"] for r in sub_s]
            if len(set(s_eids)) < 3:
                continue
            s_folds = build_purged_time_block_folds(sub_s, tier="tier2", horizon_months=1)
            if not s_folds:
                continue
            s_dp = compute_realized_stratum_ipw_weights(sorted(set(s_eids)), entity_master_rows, side="train_company", feasible_pool_overrides=feasible_pool_overrides)["draw_prob_by_company"]
            sm = np.array([float(r["m_direction"]) for r in sub_s], dtype=np.float64)
            sw = np.array([float(r["w_gap"]) for r in sub_s], dtype=np.float64)
            ev_s = evaluate_cv_model_pair(X_s, sm, sw, s_eids, s_folds, s_dp, m_distribution=m_distribution)
            spreads = [x for x in (ev_s["se_company_ipw"], ev_s["se_fold_block"]) if x is not None and math.isfinite(x) and x > 0]
            if spreads:
                stratum_records_by_fam[fam_lbl].append({
                    "stratum_id": held_sid,
                    "theta_hat": float(ev_s["gain_ipw"]),
                    "se": float(max(spreads)),
                })

    grid_bayes_loso = {}
    for fam_lbl, recs in stratum_records_by_fam.items():
        if len(recs) >= 3:
            gb = compute_adaptive_grid_bayes_pooling(recs, delta_min=0.0043)
            loo = gb.get("leave_one_out_transfer", [])
            n_inside = sum(1 for x in loo if x.get("inside_predictive_90_with_obs_se"))
            grid_bayes_loso[fam_lbl] = {
                "n_strata_pooled": gb["n_strata"],
                "post_mean_mu": gb["post_mean_mu"],
                "post_mean_tau": gb["post_mean_tau"],
                "tau_hat_dl": gb["tau_hat_dl"],
                "loo_inside_90_count": n_inside,
                "loo_total_checks": len(loo),
                "leave_one_out_transfer": loo,
            }
        else:
            grid_bayes_loso[fam_lbl] = {"status": "fewer_than_3_eligible_strata", "n_strata": len(recs)}

    return {
        "status": "ok",
        "eligible_strata": eligible_sids,
        "direct_model_transfer_option2a": direct_transfer,
        "grid_bayes_g1_23_loso_transfer": grid_bayes_loso,
    }


def compute_family_form_and_collinearity_readiness(q1_h1_rows, family_specs):
    """Computes p01/p50/p99 heavy-tail readiness flags per family and multi-way VIF collinearity diagnostics on Q1_18 h=1 without selecting predictors or running Stage 5 evaluate-value. Pure function."""
    per_family = []
    vif_groups = []
    unique_cols = tuple(dict.fromkeys(c for sp in family_specs for c in sp["columns"]))
    seen_cols = {c: [] for c in unique_cols}
    for r in q1_h1_rows:
        for c in unique_cols:
            fv = _parse_float_opt(r.get(c))
            if fv is not None:
                seen_cols[c].append(fv)

    for sp in family_specs:
        fid = sp["family_id"]
        cols = sp["columns"]
        if len(cols) >= 2:
            vif_groups.append((f"{sp['origin']}|{fid}", cols))
        col_stats = []
        any_heavy_tail = False
        for c in cols:
            vals = seen_cols.get(c, [])
            if len(vals) < 20:
                col_stats.append({"column": c, "n_valid": len(vals), "status": "insufficient_valid_rows"})
                continue
            p01, p50, p99 = _compute_quantiles_p01_p50_p99(vals)
            max_abs_tail = max(abs(p01), abs(p99))
            scale_ref = max(1e-6, abs(p50))
            heavy_tail = (max_abs_tail / scale_ref) > 10.0 or (c in ("operating_margin", "book_to_market", "trailing_12m_div_yield", "earnings_yield", "fcf_yield", "buyback_yield", "interest_coverage"))
            if heavy_tail:
                any_heavy_tail = True
            col_stats.append({
                "column": c,
                "n_valid": len(vals),
                "p01": p01,
                "p50": p50,
                "p99": p99,
                "heavy_tail_flag": bool(heavy_tail),
            })
        per_family.append({
            "family_id": fid,
            "origin": sp["origin"],
            "level": sp["level"],
            "columns": col_stats,
            "heavy_tail_form_review_needed": any_heavy_tail,
        })

    global_macro_vif_cols = tuple(
        c
        for sp in family_specs
        if sp["origin"] == "stage4_newly_aligned" and sp["level"] == "economy"
        for c in sp["columns"]
        if c not in ("oecd_cli_index", "tw_fx_deposits_12m_pct", "us_treasury_deficit_outlay_pct")
    )
    if len(global_macro_vif_cols) >= 2:
        vif_groups.append(("stage4_global_macro_overlap", global_macro_vif_cols))
    vif_audit = _compute_group_vif_audit(q1_h1_rows, vif_groups, min_complete=100)

    return {
        "family_quantile_profiles_p01_p50_p99": per_family,
        "heavy_tail_families": [x["family_id"] for x in per_family if x["heavy_tail_form_review_needed"]],
        "group_vif_collinearity_audit": vif_audit,
        "high_vif_ge_10_groups": [x["group_id"] for x in vif_audit if x["has_vif_ge_10"]],
    }


def build_exploration_and_set_aside_register(*, family_specs, completeness_out, readiness_out, stage3_verdicts_rows):
    """Builds the deterministic Plan Section 8 exploration & set-aside register TSV rows covering all 23 candidate families + 3 built-in controls (never pre-setting aside without Stage 5 evaluate-value). Pure function."""
    s3_by_fid = {str(r["family_id"]): r for r in stage3_verdicts_rows if r.get("family_id")}
    cov_by_fid = {r["family_id"]: r for r in completeness_out["completeness"]["family_coverage_h1_all_quadrants"]}
    tail_by_fid = {r["family_id"]: r for r in readiness_out["family_quantile_profiles_p01_p50_p99"]}
    high_vif_set = set(readiness_out["high_vif_ge_10_groups"])

    rows_out = []
    for sp in family_specs:
        fid = sp["family_id"]
        cov = cov_by_fid[fid]["by_quadrant_h1"]
        q1c = cov["Q1_18"]
        q3c = cov["Q3_18"]
        q122 = cov["Q1_22"]
        q322 = cov["Q3_22"]
        s3 = s3_by_fid.get(fid, {})
        tail_rec = tail_by_fid.get(fid, {})
        vif_key = f"{sp['origin']}|{fid}"
        in_heavy = bool(tail_rec.get("heavy_tail_form_review_needed", False))
        in_vif = vif_key in high_vif_set

        if fid in s3_by_fid:
            hist_verdict = f"{s3.get('verdict_bh_primary', '')} (Gate2 n={s3.get('n_companies', '')}; rows={s3.get('n_rows', '')}; p={s3.get('exact_p_float', '')})"
        else:
            hist_verdict = "not_in_d02_v1_stage4_addition"

        reasons = []
        if not q1c["meets_n_min_30"]:
            reasons.append(f"Q1_18 n={q1c['n_companies']}<30")
        if in_heavy:
            reasons.append("heavy_tail_p01_p99_review")
        if in_vif:
            reasons.append("multivariate_vif_ge_10")

        if sp["level"] == "economy":
            rec_form = "level_and_12m_change_plus_time_block_se"
        elif in_heavy:
            rec_form = "within_month_rank_or_train_winsorized_candidate"
        else:
            rec_form = "primary_ratio_and_within_month_rank"

        rows_out.append({
            "family_id": fid,
            "origin": sp["origin"],
            "level": sp["level"],
            "cost_rank": str(sp["cost_rank"]),
            "columns": ",".join(sp["columns"]),
            "q1_18_h1_companies": str(q1c["n_companies"]),
            "q1_18_h1_rows": str(q1c["n_rows"]),
            "q3_18_h1_companies": str(q3c["n_companies"]),
            "q1_22_h1_companies": str(q122["n_companies"]),
            "q3_22_h1_companies": str(q322["n_companies"]),
            "q1_18_meets_n_min_30": "yes" if q1c["meets_n_min_30"] else "no",
            "heavy_tail_flag": "yes" if in_heavy else "no",
            "vif_ge_10_flag": "yes" if in_vif else "no",
            "gate2_historical_verdict": hist_verdict,
            "stage5_register_status": "pending_student_d02_v2_preregistration",
            "candidate_form_note_for_v2": rec_form,
            "exploration_priority_reason": "; ".join(reasons) if reasons else "ready_n_ge_30",
        })

    for cid in sorted(CONTROL_FAMILY_SPECS):
        csp = CONTROL_FAMILY_SPECS[cid]
        rows_out.append({
            "family_id": cid,
            "origin": "built_in_control",
            "level": csp["level"],
            "cost_rank": str(csp["cost_rank"]),
            "columns": ",".join(csp["columns"]),
            "q1_18_h1_companies": "control",
            "q1_18_h1_rows": "control",
            "q3_18_h1_companies": "control",
            "q1_22_h1_companies": "control",
            "q3_22_h1_companies": "control",
            "q1_18_meets_n_min_30": "control",
            "heavy_tail_flag": "no",
            "vif_ge_10_flag": "no",
            "gate2_historical_verdict": f"{csp['role']}",
            "stage5_register_status": f"control_{csp['role']}",
            "candidate_form_note_for_v2": csp["scope_note"],
            "exploration_priority_reason": csp["role"],
        })
    return rows_out


def compute_cross_market_confounding_and_asymmetry_audit(q1_h1_rows, family_specs, *, m_distribution="student_t"):
    """Audits open Q1(2018-12) structural data hazards before Stage 5+ modeling: exchange confounding, TW MNAR earnings_yield truncation, authentic heavy tails, and an ad-hoc fold-based (folds 1-3 -> 4-5) stress test. Pure function."""
    np, sp_stats = _require_numpy_scipy()
    sorted_rows = sorted(q1_h1_rows, key=lambda r: (str(r.get("entity_id", "")), str(r.get("buy_month", ""))))

    # 1. Exchange-confounded shared columns across TW and US
    cand_cols = sorted({c for sp in family_specs for c in sp["columns"]} | {
        "imf_gov_revenue_gdp", "imf_gdp_per_capita_usd", "imf_gov_balance_gdp",
        "earnings_yield", "book_to_market", "trailing_12m_div_yield",
        "real_2025_usd_mcap_fx", "monthly_turnover_pct",
    })
    confounded_cols = []
    for c in cand_cols:
        tw_vals = []
        us_vals = []
        for r in sorted_rows:
            fv = _parse_float_opt(r.get(c))
            if fv is None:
                continue
            jx = r.get("jurisdiction_exchange")
            if jx == "TW":
                tw_vals.append(fv)
            elif jx == "US":
                us_vals.append(fv)
        if len(tw_vals) < 10 or len(us_vals) < 10:
            continue
        x_all = np.array(tw_vals + us_vals, dtype=np.float64)
        t_all = np.array([1.0] * len(tw_vals) + [0.0] * len(us_vals), dtype=np.float64)
        sx = float(np.std(x_all))
        st = float(np.std(t_all))
        r_tw = float(np.corrcoef(x_all, t_all)[0, 1]) if (sx > 1e-12 and st > 1e-12) else 0.0
        if not math.isfinite(r_tw):
            r_tw = 0.0
        tw_mn, tw_mx = float(min(tw_vals)), float(max(tw_vals))
        us_mn, us_mx = float(min(us_vals)), float(max(us_vals))
        disjoint = (tw_mx < us_mn) or (us_mx < tw_mn)
        if abs(r_tw) >= 0.65 or disjoint:
            tw01, tw50, tw99 = _compute_quantiles_p01_p50_p99(tw_vals)
            us01, us50, us99 = _compute_quantiles_p01_p50_p99(us_vals)
            confounded_cols.append({
                "column": c,
                "r_with_is_tw": round(r_tw, 6),
                "ranges_disjoint": bool(disjoint),
                "tw_n": len(tw_vals),
                "tw_min": round(tw_mn, 6),
                "tw_p01": tw01,
                "tw_p50": tw50,
                "tw_p99": tw99,
                "tw_max": round(tw_mx, 6),
                "us_n": len(us_vals),
                "us_min": round(us_mn, 6),
                "us_p01": us01,
                "us_p50": us50,
                "us_p99": us99,
                "us_max": round(us_mx, 6),
            })
    confounded_cols.sort(key=lambda d: (-abs(d["r_with_is_tw"]), d["column"]))

    # 2. Cross-market MNAR asymmetries & authentic extreme heavy-tail counts
    tw_tot = tw_ey_ok = tw_ey_neg = tw_bm_ok = 0
    us_tot = us_ey_ok = us_ey_neg = 0
    us_div_gt05 = tw_div_gt05 = roe_abs_gt5 = om_lt_m5 = bm_gt10 = gp_gt2 = at_lt0 = 0
    for r in sorted_rows:
        jx = r.get("jurisdiction_exchange")
        ey = _parse_float_opt(r.get("earnings_yield"))
        bm = _parse_float_opt(r.get("book_to_market"))
        dv = _parse_float_opt(r.get("trailing_12m_div_yield"))
        roe = _parse_float_opt(r.get("roe"))
        om = _parse_float_opt(r.get("operating_margin"))
        gp = _parse_float_opt(r.get("gross_profitability"))
        at = _parse_float_opt(r.get("asset_turnover"))
        if jx == "TW":
            tw_tot += 1
            if ey is not None:
                tw_ey_ok += 1
                if ey < 0.0:
                    tw_ey_neg += 1
            if bm is not None:
                tw_bm_ok += 1
            if dv is not None and dv > 0.5:
                tw_div_gt05 += 1
        elif jx == "US":
            us_tot += 1
            if ey is not None:
                us_ey_ok += 1
                if ey < 0.0:
                    us_ey_neg += 1
            if dv is not None and dv > 0.5:
                us_div_gt05 += 1
        if roe is not None and abs(roe) > 5.0:
            roe_abs_gt5 += 1
        if om is not None and om < -5.0:
            om_lt_m5 += 1
        if bm is not None and bm > 10.0:
            bm_gt10 += 1
        if gp is not None and gp > 2.0:
            gp_gt2 += 1
        if at is not None and at < 0.0:
            at_lt0 += 1

    asymmetries = {
        "earnings_yield_mnar_truncation": {
            "tw_total_rows": tw_tot,
            "tw_valid_rows": tw_ey_ok,
            "tw_neg_rows": tw_ey_neg,
            "tw_missing_rate": (1.0 - (tw_ey_ok / tw_tot)) if tw_tot else 1.0,
            "tw_book_to_market_missing_rate": (1.0 - (tw_bm_ok / tw_tot)) if tw_tot else 1.0,
            "us_total_rows": us_tot,
            "us_valid_rows": us_ey_ok,
            "us_neg_rows": us_ey_neg,
            "us_missing_rate": (1.0 - (us_ey_ok / us_tot)) if us_tot else 1.0,
        },
        "authentic_heavy_tail_counts": {
            "us_div_yield_gt_0_5": us_div_gt05,
            "tw_div_yield_gt_0_5": tw_div_gt05,
            "roe_abs_gt_5": roe_abs_gt5,
            "operating_margin_lt_m5": om_lt_m5,
            "book_to_market_gt_10": bm_gt10,
            "gross_profitability_gt_2": gp_gt2,
            "asset_turnover_lt_0": at_lt0,
        },
    }

    # 3. Ad-hoc independent open-Q1_18 company split (folds 1-3 train -> folds 4-5 test) data-hazard stress test
    adhoc_train = [r for r in sorted_rows if str(r.get("train_cv_fold") or "").strip() in ("1", "2", "3")]
    adhoc_test = [r for r in sorted_rows if str(r.get("train_cv_fold") or "").strip() in ("4", "5")]
    tr_cos = sorted({r["entity_id"] for r in adhoc_train})
    te_cos = sorted({r["entity_id"] for r in adhoc_test})
    if len(adhoc_train) < 20 or len(adhoc_test) < 20 or len(tr_cos) < 3 or len(te_cos) < 3 or (set(tr_cos) & set(te_cos)):
        stress = {
            "status": "insufficient_split_rows",
            "n_train_rows": len(adhoc_train),
            "n_test_rows": len(adhoc_test),
            "n_train_companies": len(tr_cos),
            "n_test_companies": len(te_cos),
        }
    else:
        def _score_adhoc_design(tr_sub, X_tr, te_sub, X_te):
            tr_m = np.array([float(r["m_direction"]) for r in tr_sub], dtype=np.float64)
            tr_w = np.array([float(r["w_gap"]) for r in tr_sub], dtype=np.float64)
            te_m = np.array([float(r["m_direction"]) for r in te_sub], dtype=np.float64)
            te_w = np.array([float(r["w_gap"]) for r in te_sub], dtype=np.float64)
            mb = fit_hurdle_lognormal_joint(np.zeros((len(tr_sub), 0), dtype=np.float64), tr_m, tr_w, m_distribution=m_distribution)
            mc = fit_hurdle_lognormal_joint(X_tr, tr_m, tr_w, m_distribution=m_distribution)
            sb = score_hurdle_lognormal_joint(mb, np.zeros((len(te_sub), 0), dtype=np.float64), te_m, te_w)
            sc = score_hurdle_lognormal_joint(mc, X_te, te_m, te_w)
            return {
                "joint_gain": float(np.mean(sc["joint_log10"] - sb["joint_log10"])),
                "m_gain": float(np.mean(sc["m_log10"] - sb["m_log10"])),
                "w_gain": float(np.mean(sc["w_log10"] - sb["w_log10"])),
            }

        def _within_month_centered_rank(rows_sub, vals_sub):
            by_ym = {}
            for idx_r, rr in enumerate(rows_sub):
                by_ym.setdefault(str(rr.get("buy_month") or ""), []).append(idx_r)
            ranks = np.zeros(len(rows_sub), dtype=np.float64)
            for _ym, idxs in sorted(by_ym.items()):
                n_m = len(idxs)
                if n_m <= 1:
                    continue
                rk = sp_stats.rankdata(np.array([vals_sub[i] for i in idxs], dtype=np.float64), method="average")
                scaled = 2.0 * (rk - 1.0) / float(n_m - 1) - 1.0
                for pos_i, orig_i in enumerate(idxs):
                    ranks[orig_i] = float(scaled[pos_i])
            return ranks.reshape(-1, 1)

        conf_macro_tests = {}
        for col in ("imf_gov_debt_gdp", "imf_current_account_gdp", "gpr_home_country_index"):
            tr_sub = [r for r in adhoc_train if _parse_float_opt(r.get(col)) is not None and r.get("jurisdiction_exchange") in ("TW", "US")]
            te_sub = [r for r in adhoc_test if _parse_float_opt(r.get(col)) is not None and r.get("jurisdiction_exchange") in ("TW", "US")]
            tr_tw = [float(_parse_float_opt(r.get(col))) for r in tr_sub if r.get("jurisdiction_exchange") == "TW"]
            tr_us = [float(_parse_float_opt(r.get(col))) for r in tr_sub if r.get("jurisdiction_exchange") == "US"]
            te_jx = {r.get("jurisdiction_exchange") for r in te_sub}
            if len(tr_sub) < 20 or len(te_sub) < 20 or len(tr_tw) < 5 or len(tr_us) < 5 or not te_jx:
                conf_macro_tests[col] = {"status": "insufficient_tw_us_representation", "n_train": len(tr_sub), "n_test": len(te_sub)}
                continue
            v_tr = np.array([float(_parse_float_opt(r.get(col))) for r in tr_sub], dtype=np.float64)
            v_te = np.array([float(_parse_float_opt(r.get(col))) for r in te_sub], dtype=np.float64)
            is_tw_tr = np.array([[1.0 if r.get("jurisdiction_exchange") == "TW" else 0.0] for r in tr_sub], dtype=np.float64)
            is_tw_te = np.array([[1.0 if r.get("jurisdiction_exchange") == "TW" else 0.0] for r in te_sub], dtype=np.float64)
            raw_mu = float(np.mean(v_tr))
            raw_sd = float(np.std(v_tr))
            raw_sd = raw_sd if raw_sd > 1e-12 else 1.0
            X_raw_tr = ((v_tr - raw_mu) / raw_sd).reshape(-1, 1)
            X_raw_te = ((v_te - raw_mu) / raw_sd).reshape(-1, 1)

            stats_jx = {}
            for jx_lbl, arr_j in (("TW", tr_tw), ("US", tr_us)):
                jm = float(np.mean(arr_j))
                js = float(np.std(arr_j))
                stats_jx[jx_lbl] = (jm, js if js > 1e-12 else 1.0)
            wz_tr = np.array([[(v_tr[i] - stats_jx[tr_sub[i]["jurisdiction_exchange"]][0]) / stats_jx[tr_sub[i]["jurisdiction_exchange"]][1]] for i in range(len(tr_sub))], dtype=np.float64)
            wz_te = np.array([[(v_te[i] - stats_jx[te_sub[i]["jurisdiction_exchange"]][0]) / stats_jx[te_sub[i]["jurisdiction_exchange"]][1]] for i in range(len(te_sub))], dtype=np.float64)
            X_both_tr = np.hstack([is_tw_tr, wz_tr])
            X_both_te = np.hstack([is_tw_te, wz_te])

            sc_tw = _score_adhoc_design(tr_sub, is_tw_tr, te_sub, is_tw_te)
            sc_raw = _score_adhoc_design(tr_sub, X_raw_tr, te_sub, X_raw_te)
            sc_wz = _score_adhoc_design(tr_sub, wz_tr, te_sub, wz_te)
            sc_both = _score_adhoc_design(tr_sub, X_both_tr, te_sub, X_both_te)
            conf_macro_tests[col] = {
                "status": "ok",
                "n_train": len(tr_sub),
                "n_test": len(te_sub),
                "is_tw_only": sc_tw,
                "raw_level_only": sc_raw,
                "within_economy_z_only": sc_wz,
                "is_tw_plus_within_economy_z": sc_both,
                "delta_macro_net_of_exchange": sc_both["joint_gain"] - sc_tw["joint_gain"],
            }

        tail_form_tests = {}
        for col in ("trailing_12m_div_yield", "book_to_market", "earnings_yield", "operating_margin"):
            tr_sub = [r for r in adhoc_train if _parse_float_opt(r.get(col)) is not None]
            te_sub = [r for r in adhoc_test if _parse_float_opt(r.get(col)) is not None]
            if len(tr_sub) < 20 or len(te_sub) < 20 or len({r["entity_id"] for r in tr_sub}) < 3 or len({r["entity_id"] for r in te_sub}) < 3:
                tail_form_tests[col] = {"status": "insufficient_rows", "n_train": len(tr_sub), "n_test": len(te_sub)}
                continue
            v_tr = np.array([float(_parse_float_opt(r.get(col))) for r in tr_sub], dtype=np.float64)
            v_te = np.array([float(_parse_float_opt(r.get(col))) for r in te_sub], dtype=np.float64)
            r_mu = float(np.mean(v_tr))
            r_sd = float(np.std(v_tr))
            r_sd = r_sd if r_sd > 1e-12 else 1.0
            X_raw_tr = ((v_tr - r_mu) / r_sd).reshape(-1, 1)
            X_raw_te = ((v_te - r_mu) / r_sd).reshape(-1, 1)

            q01 = float(np.quantile(v_tr, 0.01))
            q99 = float(np.quantile(v_tr, 0.99))
            w_tr = np.clip(v_tr, q01, q99)
            w_te = np.clip(v_te, q01, q99)
            w_mu = float(np.mean(w_tr))
            w_sd = float(np.std(w_tr))
            w_sd = w_sd if w_sd > 1e-12 else 1.0
            X_win_tr = ((w_tr - w_mu) / w_sd).reshape(-1, 1)
            X_win_te = ((w_te - w_mu) / w_sd).reshape(-1, 1)

            X_rk_tr = _within_month_centered_rank(tr_sub, v_tr)
            X_rk_te = _within_month_centered_rank(te_sub, v_te)
            tail_form_tests[col] = {
                "status": "ok",
                "n_train": len(tr_sub),
                "n_test": len(te_sub),
                "train_p01": q01,
                "train_p99": q99,
                "raw_level": _score_adhoc_design(tr_sub, X_raw_tr, te_sub, X_raw_te),
                "train_winsor_p01_p99": _score_adhoc_design(tr_sub, X_win_tr, te_sub, X_win_te),
                "within_month_rank": _score_adhoc_design(tr_sub, X_rk_tr, te_sub, X_rk_te),
            }

        stress = {
            "status": "ok",
            "scope_qualifier": "Ad-hoc independent open-Q1(2018-12) company split (folds 1-3 train -> folds 4-5 test) data-quality hazard stress test ONLY (zero locked test, zero 2019-2022 values, zero final PAI predictor/model selection).",
            "n_train_rows": len(adhoc_train),
            "n_test_rows": len(adhoc_test),
            "n_train_companies": len(tr_cos),
            "n_test_companies": len(te_cos),
            "exchange_confounding_macro_test": conf_macro_tests,
            "heavy_tail_ratio_form_test": tail_form_tests,
        }

    return {
        "exchange_confounded_shared_columns": confounded_cols,
        "cross_market_asymmetries": asymmetries,
        "adhoc_open_q1_hazard_stress_test": stress,
    }


def execute_analyze_gaps_core(
    *,
    entity_master_rows,
    tier1_path,
    tier2_path,
    macro_path,
    align_summary,
    measure_census_rows,
    stage3_verdicts_rows,
    config,
    test_sample_path=None,
    locked_bookkeeping_path=None,
):
    """Pure orchestrator executing Stage 5 `analyze-gaps` strictly on open Q1(2018-12) values plus value-free multi-quadrant availability counts. Pure given inputs."""
    family_specs = build_canonical_23_family_specs()
    decisions_map = config.get("decisions", {})
    master_seed = str(decisions_map.get("G1-05_locked_split", {}).get("master_seed") or config.get("seed", "20261211"))
    g1_03 = decisions_map.get("G1-03_frame_definition", {})
    g1_10 = decisions_map.get("G1-10_baseline_model_and_modularity", {})
    m_dist = str(g1_10.get("m_distribution", "student_t")).strip() or "student_t"
    s05_override_raw = g1_03.get("s05_feasible_pool_override")
    feasible_pool_overrides = s05_override_raw if isinstance(s05_override_raw, dict) else None

    ctx = stream_multiquadrant_and_q1_dataset(
        tier1_path=tier1_path,
        tier2_path=tier2_path,
        macro_path=macro_path,
        entity_master_rows=entity_master_rows,
        family_specs=family_specs,
        feasible_pool_overrides=feasible_pool_overrides,
        test_sample_path=test_sample_path,
        locked_bookkeeping_path=locked_bookkeeping_path,
    )

    sec6 = compute_plan_section6_completeness_accuracy_precision(
        ctx,
        align_summary=align_summary,
        measure_census_rows=measure_census_rows,
        family_specs=family_specs,
    )
    skew_bal = compute_skew_and_balance_diagnostics(
        ctx,
        entity_master_rows=entity_master_rows,
        feasible_pool_overrides=feasible_pool_overrides,
    )
    surv_replay = run_survivor_replay_diagnostic(
        ctx["q1_h1_rows"],
        entity_master_rows,
        feasible_pool_overrides=feasible_pool_overrides,
        m_distribution=m_dist,
    )
    comp_replay = run_completeness_replay_diagnostic(
        ctx["q1_h1_rows"],
        entity_master_rows,
        master_seed=master_seed,
        feasible_pool_overrides=feasible_pool_overrides,
        m_distribution=m_dist,
    )
    jx_map = run_jurisdiction_mapping_diagnostic(
        ctx["q1_h1_rows"],
        ctx["us_macro_by_month"],
        entity_master_rows,
        feasible_pool_overrides=feasible_pool_overrides,
        m_distribution=m_dist,
    )
    loso = run_leave_one_stratum_out_transfer_diagnostic(
        ctx["q1_h1_rows"],
        entity_master_rows,
        feasible_pool_overrides=feasible_pool_overrides,
        m_distribution=m_dist,
    )
    readiness = compute_family_form_and_collinearity_readiness(ctx["q1_h1_rows"], family_specs)
    hazard_audit = compute_cross_market_confounding_and_asymmetry_audit(ctx["q1_h1_rows"], family_specs, m_distribution=m_dist)
    register_rows = build_exploration_and_set_aside_register(
        family_specs=family_specs,
        completeness_out=sec6,
        readiness_out=readiness,
        stage3_verdicts_rows=stage3_verdicts_rows,
    )

    q1_t2_h1 = sec6["completeness"]["quadrants"]["Q1_18"]["tier2"]["h1"]
    report = {
        "schema_version": "stage5_analyze_gaps_v1",
        "segment": "analyze-gaps",
        "stage": "stage5",
        "master_seed": master_seed,
        "m_distribution": m_dist,
        "s05_feasible_pool_override_active": bool(feasible_pool_overrides),
        "feasible_pool_overrides": feasible_pool_overrides,
        "scope_boundaries_enforced": {
            "open_value_cutoff_month": "2018-12",
            "post_2018_value_rows_stored": ctx["guard_counts"]["post_2018_value_rows_stored"],
            "locked_test_rows_read": ctx["guard_counts"]["locked_test_rows_read"],
            "d02_v2_preregistration_created": False,
            "stage5_evaluate_value_executed": False,
            "predictive_model_designed": False,
        },
        "stage4_closure_summary": {
            "open_q1_18_h1_companies": q1_t2_h1["n_companies"],
            "open_q1_18_h1_rows": q1_t2_h1["observed_full_month_rows"],
            "open_q1_18_h1_n_eff_3a": q1_t2_h1["n_eff_kish_3a"],
            "families_total": len(family_specs),
            "families_q1_18_ge_30": q1_t2_h1["families_meeting_n_min_30"],
            "families_q1_18_below_30": len(family_specs) - q1_t2_h1["families_meeting_n_min_30"],
            "sealed_test_metadata_only": ctx["sealed_meta"],
        },
        "section6_metrics": sec6,
        "skew_and_balance": skew_bal,
        "section73_zero_cost_replays": {
            "survivor_replay_2010_2018": surv_replay,
            "completeness_replay_s00": comp_replay,
            "jurisdiction_mapping_fpi_test": jx_map,
            "leave_one_stratum_out_transfer": loso,
        },
        "cross_market_confounding_and_asymmetry_audit": hazard_audit,
        "d02_v2_readiness_diagnostics": readiness,
        "exploration_register_summary": {
            "total_rows": len(register_rows),
            "candidate_families": len(family_specs),
            "built_in_controls": len(CONTROL_FAMILY_SPECS),
            "families_below_n_min_30_q1_18": [r["family_id"] for r in register_rows if r["q1_18_meets_n_min_30"] == "no"],
            "heavy_tail_review_families": readiness["heavy_tail_families"],
        },
    }
    assert_no_private_identifiers(report)
    return report, register_rows


def _resolve_gate1_config_for_stage5(paths, config):
    """Resolves and verifies frozen Gate 1 config chain (`gate1_parameters_v4.json` default). Pure given files on disk."""
    eff_config = dict(config)
    status_str = str(config.get("status") or "").strip()
    cfg_file_raw = str(config.get("_config_file") or "").strip()
    g4_ref_sha = str(config.get("gate1_parameters_v4_sha256") or "").strip()
    g3_ref_sha = str(config.get("gate1_parameters_v3_sha256") or "").strip()
    g2_ref_sha = str(config.get("gate1_parameters_v2_sha256") or "").strip()
    g1_ref_sha = str(config.get("gate1_parameters_v1_sha256") or "").strip()

    # Case 1: config itself is a frozen Gate 1 lock file (v1/v2/v3/v4), not an external addon
    if status_str.startswith("FROZEN_IMMUTABLE_GATE1_PARAMETERS") or (
        cfg_file_raw and Path(cfg_file_raw).name in (
            "gate1_parameters_v1.json",
            "gate1_parameters_v2.json",
            "gate1_parameters_v3.json",
            "gate1_parameters_v4.json",
        )
    ):
        if cfg_file_raw and Path(cfg_file_raw).is_file():
            base_g1_path = Path(cfg_file_raw)
        elif "V4" in status_str:
            base_g1_path = paths["pipeline_dir"] / "gate1_parameters_v4.json"
        elif "V3" in status_str:
            base_g1_path = paths["pipeline_dir"] / "gate1_parameters_v3.json"
        elif "V2" in status_str:
            base_g1_path = paths["pipeline_dir"] / "gate1_parameters_v2.json"
        else:
            base_g1_path = paths["pipeline_dir"] / "gate1_parameters_v1.json"
        if not base_g1_path.is_file():
            return None, base_g1_path, f"Missing canonical frozen Gate 1 lock file: {base_g1_path.name}"
        g1_doc = json.loads(base_g1_path.read_text(encoding="utf-8"))
        # Preserve runtime CLI flags while sourcing frozen lock fields directly from disk
        eff_config = dict(g1_doc)
        for rt_k in ("overwrite", "overwrite_mode", "dry_run", "seed", "stage", "_config_file", "_raw_args"):
            if rt_k in config:
                eff_config[rt_k] = config[rt_k]
        return eff_config, base_g1_path, _check_gate1_config_present(eff_config)

    if g4_ref_sha:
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
            return None, base_g1_path, f"Missing referenced frozen lock file: {base_g1_path.name}"
        actual_sha = sha256_file(base_g1_path)
        if actual_sha != expected_g1_sha:
            return None, base_g1_path, f"{base_g1_path.name} SHA-256 mismatch: expected {expected_g1_sha}, got {actual_sha}"
        g1_doc = json.loads(base_g1_path.read_text(encoding="utf-8"))
        try:
            eff_config = merge_frozen_gate1_with_addon_config(g1_doc, config)
        except LockViolationError as exc:
            return None, base_g1_path, str(exc)
    elif config.get("decisions") or config.get("frozen"):
        if not base_g1_path.is_file():
            return None, base_g1_path, f"Missing canonical frozen Gate 1 lock file: {base_g1_path.name}"
        g1_doc = json.loads(base_g1_path.read_text(encoding="utf-8"))
        try:
            eff_config = merge_frozen_gate1_with_addon_config(g1_doc, config)
        except LockViolationError as exc:
            return None, base_g1_path, str(exc)
    return eff_config, base_g1_path, _check_gate1_config_present(eff_config)


def run_analyze_gaps(paths, config, argv, confirm_fn=None):
    """Stage 5 `analyze-gaps` CLI handler: requires formal Stage 4 closure in `opening_ledger.tsv`, executes Plan §§6–8 gap/bias diagnostics on open Q1(2018-12) without touching locked test or 2019-2022 values, and stops prior to model/predictor design."""
    eff_config, base_g1_path, err = _resolve_gate1_config_for_stage5(paths, config)
    locks_dir = paths["processed_dir"] / "locks"
    aligned_dir = paths["processed_dir"] / "aligned_base"
    entity_master_path = locks_dir / "entity_master_v1.tsv"
    calendar_master_path = locks_dir / "calendar_master_v1.tsv"
    ledger_path = locks_dir / "opening_ledger.tsv"
    test_sample_path = locks_dir / "stage4_test_side_sample_v1.tsv"
    locked_bk_path = paths["processed_dir"] / "stage4_locked_test_bookkeeping_manifest.tsv"
    tier1_path = aligned_dir / "aligned_tier1_train.tsv"
    tier2_path = aligned_dir / "aligned_tier2_train.tsv"
    macro_path = aligned_dir / "macro_monthly_panel.tsv"
    align_summary_path = aligned_dir / "align_entries_summary.json"
    s2_census_path = paths["processed_dir"] / "stage2_measure_census.tsv"
    s3_verdicts_path = paths["processed_dir"] / "stage3_eval" / "evaluate_value_verdicts.tsv"

    ledger_text = ledger_path.read_text(encoding="utf-8") if ledger_path.is_file() else ""
    stage4_closed = "STAGE4_CLOSED_ENTER_STAGE5" in ledger_text

    if config.get("dry_run", False):
        print("segment\tanalyze-gaps\tmode\tdry-run")
        print("stage\tstage5")
        print(f"config_status\t{'valid_frozen_gate1' if not err else err}")
        print(f"stage4_closed_in_ledger\t{'yes' if stage4_closed else 'no_requires_STAGE4_CLOSED_ENTER_STAGE5'}")
        print(f"candidate_families_total\t{len(build_canonical_23_family_specs())}")
        print("planned_outputs\tprocessed/stage5_gaps/analyze_gaps_report.json,processed/stage5_gaps/exploration_and_set_aside_register.tsv")
        print("requests_sent\t0")
        return 0

    if err or eff_config is None:
        print(f"refused\tanalyze-gaps cannot run: {err}")
        return 2

    if not stage4_closed:
        print("refused\tanalyze-gaps requires Stage 4 closure entry STAGE4_CLOSED_ENTER_STAGE5 in opening_ledger.tsv")
        return 2

    for req_p in (entity_master_path, ledger_path, tier1_path, tier2_path, macro_path):
        if not req_p.is_file():
            print(f"refused\tMissing prerequisite file for analyze-gaps: {req_p.name}")
            return 2

    try:
        _require_numpy_scipy()
    except RuntimeError as exc:
        print(f"refused\t{exc}")
        return 2

    out_dir = paths["processed_dir"] / "stage5_gaps"
    report_path = out_dir / "analyze_gaps_report.json"
    reg_path = out_dir / "exploration_and_set_aside_register.tsv"
    out_targets = [report_path, reg_path]

    actions = decide_batch_overwrite_action(
        out_targets,
        overwrite=bool(eff_config.get("overwrite", False)),
        overwrite_mode=str(eff_config.get("overwrite_mode", "confirm")),
        confirm_fn=confirm_fn,
        repo_root=paths["repo_root"],
    )
    if all(actions[p] == "retain" for p in out_targets):
        print(format_safe_aggregate_summary({
            "segment": "analyze-gaps",
            "stage": "stage5",
            "status": "retained_existing",
            "outputs_retained": len(out_targets),
            "requests_sent": 0,
        }))
        return 0

    with open(entity_master_path, encoding="utf-8", newline="") as fh:
        entity_master_rows = list(csv.DictReader(fh, delimiter="\t"))
    align_summary = json.loads(align_summary_path.read_text(encoding="utf-8")) if align_summary_path.is_file() else {}
    s2_rows = []
    if s2_census_path.is_file():
        with open(s2_census_path, encoding="utf-8", newline="") as fh:
            s2_rows = list(csv.DictReader(fh, delimiter="\t"))
    s3_rows = []
    if s3_verdicts_path.is_file():
        with open(s3_verdicts_path, encoding="utf-8", newline="") as fh:
            s3_rows = list(csv.DictReader(fh, delimiter="\t"))

    report, reg_rows = execute_analyze_gaps_core(
        entity_master_rows=entity_master_rows,
        tier1_path=tier1_path,
        tier2_path=tier2_path,
        macro_path=macro_path,
        align_summary=align_summary,
        measure_census_rows=s2_rows,
        stage3_verdicts_rows=s3_rows,
        config=eff_config,
        test_sample_path=test_sample_path if test_sample_path.is_file() else None,
        locked_bookkeeping_path=locked_bk_path if locked_bk_path.is_file() else None,
    )

    out_dir.mkdir(parents=True, exist_ok=True)
    if actions.get(report_path) in ("write", "overwrite"):
        report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    reg_cols = [
        "family_id", "origin", "level", "cost_rank", "columns",
        "q1_18_h1_companies", "q1_18_h1_rows", "q3_18_h1_companies", "q1_22_h1_companies", "q3_22_h1_companies",
        "q1_18_meets_n_min_30", "heavy_tail_flag", "vif_ge_10_flag", "gate2_historical_verdict",
        "stage5_register_status", "candidate_form_note_for_v2", "exploration_priority_reason",
    ]
    if actions.get(reg_path) in ("write", "overwrite"):
        with open(reg_path, "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=reg_cols, delimiter="\t", lineterminator="\n")
            w.writeheader()
            for rr in reg_rows:
                w.writerow(rr)

    today = datetime.datetime.now().astimezone().strftime("%Y-%m-%d")
    for ds_id, ds_p, ds_cnt, ds_note in (
        ("stage5_analyze_gaps_report", report_path, len(reg_rows), "Stage 5 analyze-gaps Plan Sec 6-8 report on closed Stage 4 data (open Q1 values + value-free multi-quadrant/sealed availability counts only; zero locked test)"),
        ("stage5_exploration_and_set_aside_register", reg_path, len(reg_rows), "Stage 5 Plan Sec 8 exploration & set-aside readiness register across 23 candidate families + 3 built-in controls (pre-D02 v2)"),
    ):
        if actions.get(ds_p) in ("write", "overwrite") and ds_p.is_file():
            try:
                rel_p = str(ds_p.relative_to(paths["repo_root"]))
            except ValueError:
                rel_p = ds_p.relative_to(paths["processed_dir"]).as_posix()
            append_dataset_index_row(
                paths["dataset_index"],
                {
                    "dataset_id": ds_id,
                    "stage": "stage5 (analyze-gaps)",
                    "relative_path": rel_p,
                    "row_count": str(ds_cnt),
                    "sha256": sha256_file(ds_p),
                    "fetch_date": today,
                    "keeping_class": "keep",
                    "notes": ds_note,
                },
            )

    decisions_map = eff_config.get("decisions", {})
    master_seed = str(decisions_map.get("G1-05_locked_split", {}).get("master_seed") or eff_config.get("seed", "20261211"))
    input_paths = [
        p for p in (
            entity_master_path,
            calendar_master_path,
            ledger_path,
            test_sample_path,
            locked_bk_path,
            tier1_path,
            tier2_path,
            macro_path,
            align_summary_path,
            s2_census_path,
            s3_verdicts_path,
        ) if p.is_file()
    ]
    summary_safe = {
        "segment": "analyze-gaps",
        "stage": "stage5",
        "status": "ok",
        "open_q1_18_h1_companies": report["stage4_closure_summary"]["open_q1_18_h1_companies"],
        "open_q1_18_h1_rows": report["stage4_closure_summary"]["open_q1_18_h1_rows"],
        "open_q1_18_h1_n_eff_3a": round(report["stage4_closure_summary"]["open_q1_18_h1_n_eff_3a"], 4),
        "families_total": report["stage4_closure_summary"]["families_total"],
        "families_q1_18_ge_30": report["stage4_closure_summary"]["families_q1_18_ge_30"],
        "locked_test_rows_read": report["scope_boundaries_enforced"]["locked_test_rows_read"],
        "post_2018_value_rows_stored": report["scope_boundaries_enforced"]["post_2018_value_rows_stored"],
        "requests_sent": 0,
    }
    rec = build_run_record_dict(
        segment="analyze-gaps",
        argv=argv,
        seed_text=master_seed,
        repo_root=paths["repo_root"],
        input_paths=tuple(input_paths),
        output_paths=(report_path, reg_path),
        parameters_file=base_g1_path if base_g1_path.is_file() else None,
        summary=summary_safe,
    )
    write_run_record(paths["run_records_dir"] / "analyze-gaps_run_record.json", rec)
    print(format_safe_aggregate_summary(summary_safe))
    return 0
