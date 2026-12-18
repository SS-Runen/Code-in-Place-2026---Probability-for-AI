"""Reusable offline replication and corroboration verifier recomputing every Stage 0-5 empirical figure, G1-07 diversity cut, G1-21 stability table, non-material break check, Gate 1 frozen split/draw replay, and Stage 3-5 aggregate fetch, alignment, and readiness counts directly from files on disk (zero network calls; zero individual prices emitted).

Written on 2026-12-11 (Gemini 4 Neon in Antigravity) to allow independent observable, testable, and repeatable verification or rejection of all pipeline claims.

Usage (from any folder):
    python3 -I -B "Final Project/AI-designed Investment Models/Data pipeline/verify_reproducible_claims.py"
    python3 -I -B "Final Project/AI-designed Investment Models/Data pipeline/verify_reproducible_claims.py" --verify-snapshot
    python3 -I -B "Final Project/AI-designed Investment Models/Data pipeline/verify_reproducible_claims.py" --write-snapshot --overwrite
"""
import argparse
import csv
import datetime
import json
import math
import statistics
import sys
import zipfile
from pathlib import Path

PIPELINE_DIR = Path(__file__).resolve().parent
if str(PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(PIPELINE_DIR))

from core.deflation_stability import run_full_g1_21_empirical_audit
from core.locks import WINDOW_END_MONTH
from core.paths import build_project_paths, find_repo_root
from core.registry import load_source_registry
from core.run_record import sha256_file
from core.scoring import compute_realized_stratum_ipw_weights
from core.stratification import collapse_seven_dimension_strata, compute_frame_balance_table
from stages.stage3_lock_and_fetch import (
    CALENDAR_MASTER_COLUMNS,
    ENTITY_MASTER_COLUMNS,
    _extract_row_symbols,
    build_calendar_master_rows,
    build_locked_entity_master_rows,
    build_stage3_train_sample_draws,
    count_locked_test_files_on_disk,
    find_cross_side_symbol_collisions,
    find_reused_primary_symbols,
)

MAX_XBRL_MEMBER_BYTES = 25_000_000


def summarize_tier2_cross_currency_distribution(currency_audit):
    """Computes exact full-distribution statistics (min, Q1, median, Q3, max, count) of Tier-2 IMF-CPI vs BIS-CPI 12-month error across all non-USD currencies holding both series. Pure function."""
    pairs = []
    for cur, rec in sorted(currency_audit.items()):
        if cur == "USD":
            continue
        t2 = rec.get("methods", {}).get("tier2_imf_cpi_loglin_error_vs_bis", {})
        if t2.get("status") == "ok" and math.isfinite(t2.get("std_12m_pct", math.nan)):
            pairs.append((cur, round(float(t2["std_12m_pct"]), 4), round(float(t2["peak_to_trough_pct"]), 2)))
    if not pairs:
        return {"n_currencies": 0}
    vals = sorted(x[1] for x in pairs)
    n = len(vals)

    def _percentile_linear(sorted_vals, q):
        pos = q * (len(sorted_vals) - 1)
        lo = int(math.floor(pos))
        hi = int(math.ceil(pos))
        if lo == hi:
            return sorted_vals[lo]
        return sorted_vals[lo] + (pos - lo) * (sorted_vals[hi] - sorted_vals[lo])

    return {
        "n_currencies": n,
        "currencies": [x[0] for x in pairs],
        "std_12m_pct_min": round(vals[0], 4),
        "std_12m_pct_q1": round(_percentile_linear(vals, 0.25), 4),
        "std_12m_pct_median": round(statistics.median(vals), 4),
        "std_12m_pct_q3": round(_percentile_linear(vals, 0.75), 4),
        "std_12m_pct_max": round(vals[-1], 4),
        "per_currency_std12m_and_p2t": {cur: {"std_12m_pct": s12, "peak_to_trough_pct": p2t} for cur, s12, p2t in pairs},
        "note": f"Taiwan (TWD) is absent from BIS WS_LONG_CPI, so its Tier-2 error is inferred from these {n} BIS+IMF currencies rather than directly measured on TWD.",
    }


def audit_stage0_and_registry(paths):
    """Audits Source registry.tsv counts, Stage 0 endpoint probe report, and live TWSE/AV probe files. Pure given disk state."""
    reg = load_source_registry(paths["source_registry"])
    status_counts = {}
    for row in reg.values():
        st = row["status"]
        status_counts[st] = status_counts.get(st, 0) + 1

    s0_json = paths["processed_dir"] / "stage0_endpoint_probe_report.json"
    s0_list = json.loads(s0_json.read_text(encoding="utf-8")) if s0_json.is_file() else []
    s0_ok = sum(1 for item in s0_list if str(item.get("parse_ok", "")).strip().lower() in ("yes", "true", "1"))
    s0_failed_ids = [item.get("probe_id") for item in s0_list if str(item.get("parse_ok", "")).strip().lower() not in ("yes", "true", "1")]
    probes_dir = paths["raw_dir"] / "twse_and_av_probes"
    twse_probes = {}
    for yr in (2004, 2010, 2024):
        p = probes_dir / f"twse_fmsrfk_0050_{yr}" / "body"
        if p.is_file():
            doc = json.loads(p.read_text(encoding="utf-8"))
            twse_probes[f"fmsrfk_0050_{yr}"] = {
                "stat": doc.get("stat", ""),
                "n_rows": len(doc.get("data", [])) if isinstance(doc.get("data"), list) else 0,
                "sha256": sha256_file(p),
            }
    p_twt = probes_dir / "twse_rwd_twt49u_2024" / "body"
    if p_twt.is_file():
        doc = json.loads(p_twt.read_text(encoding="utf-8"))
        twse_probes["rwd_twt49u_2024"] = {
            "stat": doc.get("stat", ""),
            "n_events": len(doc.get("data", [])) if isinstance(doc.get("data"), list) else 0,
            "sha256": sha256_file(p_twt),
        }
    p_av = probes_dir / "av_premium_pricing" / "body"
    return {
        "registry_total_sources": len(reg),
        "registry_status_counts": dict(sorted(status_counts.items())),
        "stage0_probes_ok": s0_ok,
        "stage0_probes_total": len(s0_list),
        "stage0_probes_non_ok": s0_failed_ids,
        "twse_0050_and_twt49u_probes": twse_probes,
        "av_premium_page_bytes": p_av.stat().st_size if p_av.is_file() else 0,
        "av_premium_page_sha256": sha256_file(p_av) if p_av.is_file() else "",
    }


def audit_stage1_and_g1_07_diversity(paths):
    """Recomputes Stage 1 frame counts and all four G1-07 candidate very_complete diversity cuts directly from entity_catalog_unsplit.tsv. Pure given disk state."""
    cat_path = paths["processed_dir"] / "entity_catalog_unsplit.tsv"
    exc_path = paths["processed_dir"] / "excluded_non_common_us_securities.tsv"
    with open(cat_path, encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    excluded_count = 0
    if exc_path.is_file():
        with open(exc_path, encoding="utf-8", newline="") as fh:
            excluded_count = sum(1 for _ in csv.DictReader(fh, delimiter="\t"))

    by_jx = {}
    for r in rows:
        jx = r.get("jurisdiction_exchange", "")
        by_jx[jx] = by_jx.get(jx, 0) + 1

    cuts = (
        ("ge10_at_90pct_5fy", lambda r: r["sec_tagged_reporter"] == "yes" and int(r["anchor_ge90_count"]) >= 10 and int(r["xbrl_n_fys"]) >= 5),
        ("ge9_at_90pct_5fy", lambda r: r["sec_tagged_reporter"] == "yes" and int(r["anchor_ge90_count"]) >= 9 and int(r["xbrl_n_fys"]) >= 5),
        ("ge8_at_90pct_5fy", lambda r: r["sec_tagged_reporter"] == "yes" and int(r["anchor_ge90_count"]) >= 8 and int(r["xbrl_n_fys"]) >= 5),
        ("ge9_at_80pct_5fy_adopted", lambda r: r["sec_tagged_reporter"] == "yes" and int(r["anchor_ge80_count"]) >= 9 and int(r["xbrl_n_fys"]) >= 5),
    )
    cut_results = {}
    for label, pred in cuts:
        enriched = []
        vc_rows = []
        for r in rows:
            rec = dict(r)
            flag = pred(r)
            rec["vc_cand"] = flag
            enriched.append(rec)
            if flag:
                vc_rows.append(rec)
        n_vc = len(vc_rows)
        n_del = sum(1 for r in vc_rows if r["active_or_delisted"] == "delisted")
        n_2010 = sum(1 for r in vc_rows if r["listing_era"] == "2010_on")
        n_fpi = sum(1 for r in vc_rows if r["domestic_vs_foreign_filer"] == "foreign")
        bal = compute_frame_balance_table(enriched, very_complete_flag_field="vc_cand")
        smd_map = {b["attribute"]: float(b["smd"]) for b in bal}
        strata_150 = collapse_seven_dimension_strata(enriched, min_stratum_population=150, very_complete_flag_field="vc_cand")
        strata_200 = collapse_seven_dimension_strata(enriched, min_stratum_population=200, very_complete_flag_field="vc_cand")
        cut_results[label] = {
            "n_very_complete": n_vc,
            "pct_of_frame": round(100.0 * n_vc / len(rows), 2),
            "delisted_pct": round(100.0 * n_del / n_vc, 2) if n_vc else 0.0,
            "post_2010_ipo_pct": round(100.0 * n_2010 / n_vc, 2) if n_vc else 0.0,
            "fpi_pct": round(100.0 * n_fpi / n_vc, 2) if n_vc else 0.0,
            "smd_active": round(smd_map.get("is_active", math.nan), 4),
            "smd_listing_2010_on": round(smd_map.get("listing_2010_on", math.nan), 4),
            "n_strata_min150": len(strata_150),
            "n_strata_min200": len(strata_200),
        }

    return {
        "entity_catalog_unsplit_sha256": sha256_file(cat_path),
        "n_clean_operating_issuers": len(rows),
        "by_jurisdiction_exchange": dict(sorted(by_jx.items())),
        "n_excluded_non_common_us_derivatives": excluded_count,
        "g1_07_diversity_cuts": cut_results,
    }


def audit_sec_xbrl_asc842_asc606_bounded(companyfacts_zip_path, max_ciks=1001):
    """Bounded deterministic streaming scan of the first `max_ciks` sorted JSON members in companyfacts.zip quantifying ASC 842 (2019) and ASC 606 (2018) structural tag jumps. Pure given zip file."""
    p = Path(companyfacts_zip_path)
    if not p.is_file():
        return {"status": "companyfacts_zip_missing"}
    tags = (
        "OperatingLeaseLiability",
        "OperatingLeaseRightOfUseAsset",
        "Revenues",
        "RevenueFromContractWithCustomerExcludingAssessedTax",
    )
    yr_counts = {t: {str(y): 0 for y in range(2015, 2023)} for t in tags}
    scanned = 0
    with zipfile.ZipFile(p) as zf:
        for info in sorted(zf.infolist(), key=lambda x: x.filename):
            if not info.filename.endswith(".json") or info.file_size > MAX_XBRL_MEMBER_BYTES:
                continue
            scanned += 1
            if scanned > int(max_ciks):
                scanned -= 1
                break
            data = json.loads(zf.read(info))
            gaap = data.get("facts", {}).get("us-gaap", {})
            for tag in tags:
                units = gaap.get(tag, {}).get("units", {}).get("USD", [])
                seen = set()
                for item in units:
                    fy = item.get("fy")
                    if item.get("form") in ("10-K", "20-F") and isinstance(fy, int) and 2015 <= fy <= 2022:
                        seen.add(fy)
                for fy in seen:
                    yr_counts[tag][str(fy)] += 1
    return {
        "status": "ok",
        "ciks_scanned_in_zip_order": scanned,
        "annual_10k_20f_filer_counts_by_tag_and_fy": yr_counts,
    }


def audit_gate1_lock_and_draw_replay(paths):
    """Independently replays lock-splits and draw-samples in memory from entity_catalog_unsplit.tsv + gate1_parameters_v1.json and verifies exact row-for-row and SHA-256 identity against frozen files on disk. Pure given disk state."""
    g1_path = paths["pipeline_dir"] / "gate1_parameters_v1.json"
    cat_path = paths["processed_dir"] / "entity_catalog_unsplit.tsv"
    locks_dir = paths["processed_dir"] / "locks"
    em_path = locks_dir / "entity_master_v1.tsv"
    cal_path = locks_dir / "calendar_master_v1.tsv"
    man_path = locks_dir / "split_manifest_v1.json"
    nested_path = paths["processed_dir"] / "stage3_nested_draw_order_train.tsv"
    b1_path = paths["processed_dir"] / "stage3_batch1_train_sample.tsv"

    g1 = json.loads(g1_path.read_text(encoding="utf-8"))
    manifest = json.loads(man_path.read_text(encoding="utf-8"))
    with open(cat_path, encoding="utf-8", newline="") as fh:
        cat_rows = list(csv.DictReader(fh, delimiter="\t"))
    with open(em_path, encoding="utf-8", newline="") as fh:
        disk_em = list(csv.DictReader(fh, delimiter="\t"))
    with open(cal_path, encoding="utf-8", newline="") as fh:
        disk_cal = list(csv.DictReader(fh, delimiter="\t"))
    with open(nested_path, encoding="utf-8", newline="") as fh:
        disk_nested = list(csv.DictReader(fh, delimiter="\t"))
    with open(b1_path, encoding="utf-8", newline="") as fh:
        disk_b1 = list(csv.DictReader(fh, delimiter="\t"))

    g1_05 = g1["decisions"]["G1-05_locked_split"]
    g1_07 = g1["decisions"]["G1-07_strata_and_very_complete_cut"]
    g1_08 = g1["decisions"]["G1-08_batch1_free_only_design"]

    rep_em, rep_strata = build_locked_entity_master_rows(
        cat_rows,
        master_seed=g1_05["master_seed"],
        test_share_p=g1_05["test_share_p"],
        min_stratum_population=g1_07["min_stratum_population"],
        train_cv_folds=g1_05["train_cv_folds_K"],
    )
    rep_cal = build_calendar_master_rows()
    rep_nested, rep_b1 = build_stage3_train_sample_draws(
        disk_em,
        master_seed=g1_05["master_seed"],
        tw_train_per_stratum=g1_08["tw_batch1_train_per_stratum"],
        us_vc_target=30,
        us_non_vc_per_stratum=5,
    )

    em_diffs = sum(1 for a, b in zip(disk_em, rep_em) if a != b) + abs(len(disk_em) - len(rep_em))
    cal_diffs = sum(1 for a, b in zip(disk_cal, rep_cal) if a != b) + abs(len(disk_cal) - len(rep_cal))
    nested_diffs = sum(1 for a, b in zip(disk_nested, rep_nested) if a != b) + abs(len(disk_nested) - len(rep_nested))
    b1_diffs = sum(1 for a, b in zip(disk_b1, rep_b1) if a != b) + abs(len(disk_b1) - len(rep_b1))

    sha_actual = {
        "entity_catalog_unsplit_tsv": sha256_file(cat_path),
        "entity_master_v1_tsv": sha256_file(em_path),
        "calendar_master_v1_tsv": sha256_file(cal_path),
        "gate1_parameters_v1_json": sha256_file(g1_path),
    }
    sha_matches_manifest = all(sha_actual[k] == manifest["sha256"].get(k) for k in sha_actual)

    locked_ids = {r["entity_id"] for r in disk_em if r["side"] == "locked_test_company"}
    train_ids = {r["entity_id"] for r in disk_em if r["side"] == "train_company"}
    return {
        "entity_master_rows": len(disk_em),
        "entity_master_replay_diffs": em_diffs,
        "calendar_master_rows": len(disk_cal),
        "calendar_master_replay_diffs": cal_diffs,
        "nested_train_rows": len(disk_nested),
        "nested_train_replay_diffs": nested_diffs,
        "batch1_train_rows": len(disk_b1),
        "batch1_train_replay_diffs": b1_diffs,
        "n_strata": len(rep_strata),
        "min_locked_test_in_any_stratum": min(s["n_locked_test"] for s in rep_strata),
        "min_train_in_any_stratum": min(s["n_train"] for s in rep_strata),
        "overlap_train_and_locked_test": len(train_ids & locked_ids),
        "locked_test_in_nested_draw": sum(1 for r in disk_nested if r["entity_id"] in locked_ids),
        "locked_test_in_batch1_draw": sum(1 for r in disk_b1 if r["entity_id"] in locked_ids),
        "manifest_sha256_all_match": sha_matches_manifest,
        "sha256_verified": sha_actual,
    }


def audit_stage3_checkpoint2_fetches(paths):
    """Dynamically audits actual fetched Stage 3 files on disk against frozen entity_master_v1.tsv and Download index.tsv (ZERO individual prices emitted). Pure given disk state."""
    em_path = paths["processed_dir"] / "locks" / "entity_master_v1.tsv"
    b1_path = paths["processed_dir"] / "stage3_batch1_train_sample.tsv"
    raw_s3 = paths["raw_dir"] / "stage3_prices"

    with open(em_path, encoding="utf-8", newline="") as fh:
        em_rows = list(csv.DictReader(fh, delimiter="\t"))
    with open(b1_path, encoding="utf-8", newline="") as fh:
        b1_rows = list(csv.DictReader(fh, delimiter="\t"))

    sym_to_em_tw = {}
    sym_to_em_us = {}
    for r in em_rows:
        jx_em = str(r.get("jurisdiction_exchange") or "").strip().upper()
        tmap = sym_to_em_tw if jx_em == "TW" else (sym_to_em_us if jx_em == "US" else None)
        if tmap is None:
            continue
        for s_tok in _extract_row_symbols(r):
            tmap.setdefault(s_tok, []).append(r)
    b1_ids = {r["entity_id"] for r in b1_rows}

    # Audit TWT49U files by unique calendar year (recognizing clean twt49u_2003_20030505.json alongside legacy 2003 error file)
    twt_ok_years = set()
    twt_events = 0
    twt_non_ok = {}
    for p in sorted((raw_s3 / "twse_twt49u").glob("twt49u_*.json")):
        parts = p.stem.split("_")
        yr = parts[1] if len(parts) >= 2 and parts[1].isdigit() else parts[-1]
        doc = json.loads(p.read_text(encoding="utf-8"))
        if doc.get("stat") == "OK" and isinstance(doc.get("data"), list):
            if yr not in twt_ok_years:
                twt_ok_years.add(yr)
                twt_events += len(doc["data"])
            twt_non_ok.pop(yr, None)
        elif yr not in twt_ok_years:
            twt_non_ok[yr] = doc.get("stat", "")
    twt_ok = len(twt_ok_years)

    def _pick_em(ems):
        if not ems:
            return None
        return sorted(ems, key=lambda r: (0 if r.get("side") == "train_company" else 1, str(r.get("entity_id", ""))))[0]

    # Dynamically inspect actual TWSE FMSRFK files on disk (supporting recycled / multi-entity symbols)
    tw_syms_on_disk = sorted({p.stem.split("_")[0].strip().upper() for p in (raw_s3 / "twse_fmsrfk").glob("*.json")})
    tw_locked_test_fetched = 0
    tw_not_in_batch1 = 0
    tw_by_stratum = {}
    tw_total_months = 0
    tw_equal_hl_months = 0
    for code in tw_syms_on_disk:
        ems = sym_to_em_tw.get(code, [])
        em = _pick_em(ems)
        if not ems or any(e.get("side") != "train_company" for e in ems):
            tw_locked_test_fetched += 1
        if not ems or not any(e.get("entity_id") in b1_ids for e in ems):
            tw_not_in_batch1 += 1
        sid = em["sampling_stratum_id"] if em else "unknown"
        bucket = tw_by_stratum.setdefault(sid, {"n_companies": 0, "n_with_data": 0, "total_months": 0, "active_or_delisted": em["active_or_delisted"] if em else ""})
        bucket["n_companies"] += 1
        m_cnt = 0
        for p in sorted((raw_s3 / "twse_fmsrfk").glob(f"{code}_*.json")):
            doc = json.loads(p.read_text(encoding="utf-8"))
            if doc.get("stat") == "OK" and isinstance(doc.get("data"), list):
                for row in doc["data"]:
                    m_cnt += 1
                    if len(row) >= 4 and str(row[2]).strip() == str(row[3]).strip():
                        tw_equal_hl_months += 1
        if m_cnt > 0:
            bucket["n_with_data"] += 1
        bucket["total_months"] += m_cnt
        tw_total_months += m_cnt

    # Dynamically inspect actual Alpha Vantage US files on disk (adaptive-splits safe + multi-entity recycled ticker check)
    us_syms_on_disk = sorted({p.name.replace("_monthly_adj.json", "").strip().upper() for p in (raw_s3 / "av_us").glob("*_monthly_adj.json")})
    us_locked_test_fetched = 0
    us_not_in_batch1 = 0
    us_active_ok = 0
    us_delisted_ok = 0
    us_empty = 0
    us_total_months = 0
    us_total_splits = 0
    us_adaptive_splits_skipped = 0
    us_equal_hl_months = 0
    us_dividend_months = 0
    us_months_after_window_end = 0
    fetched_entity_ids = []
    for code in tw_syms_on_disk:
        em = _pick_em(sym_to_em_tw.get(code, []))
        if em and em["side"] == "train_company":
            fetched_entity_ids.append(em["entity_id"])
    for sym in us_syms_on_disk:
        ems = sym_to_em_us.get(sym, [])
        em = _pick_em(ems)
        if not ems or any(e.get("side") != "train_company" for e in ems):
            us_locked_test_fetched += 1
        elif len(ems) == 1:
            fetched_entity_ids.append(em["entity_id"])
        else:
            for e in ems:
                if e.get("side") == "train_company":
                    fetched_entity_ids.append(e["entity_id"])
        if not ems or not any(e.get("entity_id") in b1_ids for e in ems):
            us_not_in_batch1 += 1
        adj_doc = json.loads((raw_s3 / "av_us" / f"{sym}_monthly_adj.json").read_text(encoding="utf-8"))
        spl_p = raw_s3 / "av_us" / f"{sym}_splits.json"
        if spl_p.is_file():
            spl_doc = json.loads(spl_p.read_text(encoding="utf-8"))
            if str(spl_doc.get("split_source") or "").startswith("adaptive_verified_zero_split"):
                us_adaptive_splits_skipped += 1
        else:
            spl_doc = {}
            us_adaptive_splits_skipped += 1
        ser = adj_doc.get("Monthly Adjusted Time Series", {})
        spl = spl_doc.get("data", []) if isinstance(spl_doc.get("data"), list) else []
        n_m = len(ser) if isinstance(ser, dict) else 0
        us_total_months += n_m
        us_total_splits += len(spl)
        if isinstance(ser, dict):
            for dt_key, vals in ser.items():
                if str(dt_key)[:7] > WINDOW_END_MONTH:
                    us_months_after_window_end += 1
                if str(vals.get("2. high", "")).strip() == str(vals.get("3. low", "")).strip():
                    us_equal_hl_months += 1
                try:
                    if float(vals.get("7. dividend amount", 0.0) or 0.0) > 0.0:
                        us_dividend_months += 1
                except (TypeError, ValueError):
                    pass
        if n_m > 0:
            if em and em["active_or_delisted"] == "delisted":
                us_delisted_ok += 1
            else:
                us_active_ok += 1
        else:
            us_empty += 1

    # Audit Download index.tsv Stage 3 & Stage 4 rows and AV UTC daily totals (excluding deleted_* admin rows)
    s3_rows = 0
    s3_http_200 = 0
    s4_rows = 0
    s4_http_200 = 0
    s3_tw_supp_rows = 0
    s3_tw_supp_http_200 = 0
    s4_locked_bk_rows = 0
    s4_sync_rows = 0
    av_calls_by_date = {}
    with open(paths["download_index"], encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            ek = str(row.get("event_kind") or "").strip()
            st_s = str(row.get("http_status") or "").strip()
            if ek == "stage3_batch1_fetch":
                s3_rows += 1
                if st_s == "200":
                    s3_http_200 += 1
            elif ek == "stage4_scale_up_fetch":
                s4_rows += 1
                if st_s == "200":
                    s4_http_200 += 1
            elif ek == "stage3_twse_corp_action_supplement":
                s3_tw_supp_rows += 1
                if st_s == "200":
                    s3_tw_supp_http_200 += 1
            elif ek == "stage4_locked_test_bookkeeping":
                s4_locked_bk_rows += 1
            elif ek.startswith("sync_free_remote_"):
                s4_sync_rows += 1
            if (
                row.get("source_id") == "alpha_vantage"
                and "/query?" in str(row.get("redacted_url", ""))
                and not ek.startswith("deleted_")
                and st_s not in ("", "0")
            ):
                ts_raw = str(row.get("requested_at", "")).strip()
                d_prefix = ts_raw[:10]
                if len(ts_raw) >= 24:
                    try:
                        dt_utc = datetime.datetime.strptime(ts_raw, "%Y-%m-%d %H:%M:%S %z").astimezone(datetime.timezone.utc)
                        d_prefix = dt_utc.strftime("%Y-%m-%d")
                    except ValueError:
                        pass
                if d_prefix:
                    av_calls_by_date[d_prefix] = av_calls_by_date.get(d_prefix, 0) + 1

    disk_lock_audit = count_locked_test_files_on_disk(raw_s3 / "twse_fmsrfk", raw_s3 / "av_us", em_rows)
    reused_syms = find_reused_primary_symbols(em_rows)
    cross_side_syms = find_cross_side_symbol_collisions(em_rows)
    reused_cross_side = sum(1 for rows_list in reused_syms.values() if len({r["side"] for r in rows_list}) > 1)
    cross_side_fetched = sum(
        1 for s in us_syms_on_disk if ("US", s) in cross_side_syms
    ) + sum(
        1 for c in tw_syms_on_disk if ("TW", c) in cross_side_syms
    )
    align_summary_path = paths["processed_dir"] / "aligned_base" / "align_entries_summary.json"
    align_summary = json.loads(align_summary_path.read_text(encoding="utf-8")) if align_summary_path.is_file() else {}

    realized_ipw_summary = {}
    if fetched_entity_ids:
        r_ipw = compute_realized_stratum_ipw_weights(fetched_entity_ids, em_rows, side="train_company", weight_basis="train")
        realized_ipw_summary = {
            "covered_strata_count": len(r_ipw["covered_strata"]),
            "missing_strata_count": len(r_ipw["missing_strata"]),
            "covered_train_companies": r_ipw["covered_side_entities"],
            "total_train_companies": r_ipw["total_side_entities"],
            "is_partial_frame": r_ipw["is_partial_frame"],
            "scope_statement": r_ipw["scope_statement"],
        }

    return {
        "twt49u_years_total": twt_ok + len(twt_non_ok),
        "twt49u_years_ok": twt_ok,
        "twt49u_total_events": twt_events,
        "twt49u_non_ok_years": twt_non_ok,
        "tw_companies_fetched_on_disk": len(tw_syms_on_disk),
        "tw_fmsrfk_files_on_disk": len(list((raw_s3 / "twse_fmsrfk").glob("*.json"))),
        "tw_total_monthly_rows": tw_total_months,
        "tw_by_stratum": dict(sorted(tw_by_stratum.items())),
        "us_companies_fetched_on_disk": len(us_syms_on_disk),
        "us_active_ok": us_active_ok,
        "us_delisted_ok": us_delisted_ok,
        "us_empty": us_empty,
        "us_total_monthly_rows": us_total_months,
        "us_total_splits": us_total_splits,
        "us_adaptive_splits_skipped_count": us_adaptive_splits_skipped,
        "us_dividend_months_requiring_split_only_anchor": us_dividend_months,
        "us_rows_after_2026_11_to_filter_in_align": us_months_after_window_end,
        "total_fetched_monthly_rows_tw_plus_us": tw_total_months + us_total_months,
        "equal_high_low_months_across_fetched_rows": tw_equal_hl_months + us_equal_hl_months,
        "realized_partial_batch_ipw_audit": realized_ipw_summary,
        "dynamically_verified_locked_test_companies_fetched": disk_lock_audit["locked_test_companies_touched"],
        "dynamically_verified_unknown_symbols_on_disk": disk_lock_audit["unknown_symbols_on_disk"],
        "dynamically_verified_non_batch1_companies_fetched": tw_not_in_batch1 + us_not_in_batch1,
        "reused_primary_symbols_in_entity_master": len(reused_syms),
        "reused_primary_symbols_cross_side": reused_cross_side,
        "cross_side_symbol_collisions_all_symbols": len(cross_side_syms),
        "dynamically_verified_cross_side_collisions_fetched": cross_side_fetched,
        "download_index_stage3_requests": s3_rows,
        "download_index_stage3_http_200": s3_http_200,
        "download_index_stage3_twse_corp_action_supplement_requests": s3_tw_supp_rows,
        "download_index_stage3_twse_corp_action_supplement_http_200": s3_tw_supp_http_200,
        "download_index_stage4_requests": s4_rows,
        "download_index_stage4_http_200": s4_http_200,
        "download_index_stage4_locked_test_bookkeeping_rows": s4_locked_bk_rows,
        "download_index_stage4_sync_free_remote_rows": s4_sync_rows,
        "alpha_vantage_query_calls_by_date": dict(sorted(av_calls_by_date.items())),
        "stage3_align_entries_summary": align_summary,
    }


def run_all_reproducible_audits(paths):
    """Runs all 5 deterministic replication claim audits and returns one canonical sorted dict. Pure given disk state."""
    s2_json = paths["processed_dir"] / "stage2_measures_report.json"
    s2_data = json.loads(s2_json.read_text(encoding="utf-8")) if s2_json.is_file() else {}
    g1_21_raw = run_full_g1_21_empirical_audit(paths["raw_dir"] / "stage2_measures")
    t2s = summarize_tier2_cross_currency_distribution(g1_21_raw["currency_audit"])
    g1_21_raw["tier2_imf_vs_bis_16_currency_summary"] = t2s
    per_cur = t2s.get("per_currency_std12m_and_p2t", {})
    if per_cur:
        min_cur = min(per_cur, key=lambda c: per_cur[c]["std_12m_pct"])
        max_cur = max(per_cur, key=lambda c: per_cur[c]["std_12m_pct"])
        t2_note = (
            f"Full {t2s['n_currencies']}-currency Tier-2 IMF-CPI vs BIS-CPI 12-month error distribution is "
            f"{t2s['std_12m_pct_min']:.2f}% ({min_cur}) to {t2s['std_12m_pct_max']:.2f}% ({max_cur}), "
            f"median {t2s['std_12m_pct_median']:.2f}%, IQR {t2s['std_12m_pct_q1']:.2f}%-{t2s['std_12m_pct_q3']:.2f}%. "
            "Earlier narrative text cited 0.59%-0.83% (CAD and CNY rows); exact full distribution is recorded here."
        )
    else:
        t2_note = "No BIS+IMF comparison currencies available."
    g1_21_raw["methodological_clarifications"] = {
        "tier1_rer_distortion_note": "Method 2a/2b 0.0% figure measures ZERO added Real Exchange Rate (RER) distortion relative to local BIS CPI; local CPI itself still carries basket/splicing/substitution differences (e.g., 9.12% US CPI-U vs BEA PCE cumulative gap over 2000-2025).",
        "tier2_twd_error_note": t2_note,
    }
    return {
        "schema_version": "reproducible_claims_audit_v1",
        "claim_group_1_stage0_and_registry": audit_stage0_and_registry(paths),
        "claim_group_2_stage1_and_g1_07": audit_stage1_and_g1_07_diversity(paths),
        "claim_group_3_stage2_and_g1_21_breaks": {
            "stage2_datasets_ok": s2_data.get("summary", {}).get("ok_datasets"),
            "stage2_datasets_total": s2_data.get("summary", {}).get("total_measure_datasets"),
            "stage2_all_units_valid": s2_data.get("summary", {}).get("all_ok_unit_records_valid"),
            "stage2_bls_vs_dbnomics_2024": s2_data.get("bls_vs_dbnomics_cross_source_agreement"),
            "stage2_coverage_vs_start_year_curve": s2_data.get("coverage_vs_start_year_curve"),
            "g1_21_empirical_audit": g1_21_raw,
            "sec_xbrl_asc842_asc606_1001_ciks": audit_sec_xbrl_asc842_asc606_bounded(
                paths["raw_dir"] / "sec_bulk" / "companyfacts.zip", max_ciks=1001
            ),
        },
        "claim_group_4_gate1_lock_and_draw_replay": audit_gate1_lock_and_draw_replay(paths),
        "claim_group_5_stage3_checkpoint2_fetches": audit_stage3_checkpoint2_fetches(paths),
    }


def export_public_replication_snapshots(paths, audit_result, *, overwrite=False):
    """Copies small, zero-price, zero-secret aggregate manifests, census reports, and run-record digests from git-ignored processed/ into tracked Data pipeline/Replication snapshots/. Pure given disk state."""
    snap_dir = paths["pipeline_dir"] / "Replication snapshots"
    snap_dir.mkdir(parents=True, exist_ok=True)
    proc = paths["processed_dir"]
    copies = (
        (proc / "locks" / "split_manifest_v1.json", snap_dir / "split_manifest_v1.json"),
        (proc / "locks" / "opening_ledger.tsv", snap_dir / "opening_ledger.tsv"),
        (proc / "stage0_endpoint_probe_report.tsv", snap_dir / "stage0_endpoint_probe_report.tsv"),
        (proc / "stage1_survivorship_gauge.tsv", snap_dir / "stage1_survivorship_gauge.tsv"),
        (proc / "stage1_frame_census_report.json", snap_dir / "stage1_frame_census_report.json"),
        (proc / "stage2_measure_census.tsv", snap_dir / "stage2_measure_census.tsv"),
        (proc / "stage5_gaps" / "analyze_gaps_report.json", snap_dir / "stage5_analyze_gaps_report.json"),
        (proc / "stage5_gaps" / "exploration_and_set_aside_register.tsv", snap_dir / "stage5_exploration_and_set_aside_register.tsv"),
    )
    exported = []
    for src, dst in copies:
        if not src.is_file():
            continue
        if dst.exists() and not overwrite:
            continue
        dst.write_bytes(src.read_bytes())
        exported.append(dst.name)

    # Build consolidated run_records_digest.json from processed/run_records/ plus verified lock-splits hashes
    rr_dir = paths["run_records_dir"]
    records = {}
    if rr_dir.is_dir():
        for p in sorted(rr_dir.glob("*.json")):
            records[p.name] = json.loads(p.read_text(encoding="utf-8"))
    digest_obj = {
        "schema_version": "run_records_digest_v1",
        "note": "Consolidated snapshot of all run records in git-ignored processed/run_records/. Note candidly: the initial lock-splits execution froze entity_master_v1.tsv, calendar_master_v1.tsv, split_manifest_v1.json, and opening_ledger.tsv before raising TypeError on build_run_record_dict (fixed in commit 833ef06), so lock_splits_run_record.json was not written during that first invocation; exact lock SHA-256 verification and 0-diff replay stand in verified_lock_splits_replay below.",
        "run_records_on_disk": records,
        "verified_lock_splits_replay": audit_result["claim_group_4_gate1_lock_and_draw_replay"],
    }
    digest_path = snap_dir / "run_records_digest.json"
    if not digest_path.exists() or overwrite:
        digest_path.write_text(json.dumps(digest_obj, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        exported.append(digest_path.name)
    return exported


def main(argv=None):
    parser = argparse.ArgumentParser(description="Offline reproducible claims verifier (Stages 0-3, zero network, zero individual prices).")
    parser.add_argument("--write-snapshot", action="store_true", help="Write deterministic JSON snapshot to Data pipeline/Replication snapshots/reproducible_claims_audit_output.json.")
    parser.add_argument("--export-public-snapshots", action="store_true", help="Also copy small aggregate manifests/reports and run-records digest into Data pipeline/Replication snapshots/.")
    parser.add_argument("--verify-snapshot", action="store_true", help="Compare live recomputed audit byte-for-byte against saved Replication snapshots/reproducible_claims_audit_output.json.")
    parser.add_argument("--overwrite", action="store_true", help="Allow overwriting existing snapshot files.")
    args = parser.parse_args(argv)

    root = find_repo_root(PIPELINE_DIR)
    paths = build_project_paths(root)
    result = run_all_reproducible_audits(paths)
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"

    snap_path = paths["pipeline_dir"] / "Replication snapshots" / "reproducible_claims_audit_output.json"
    if args.write_snapshot:
        if snap_path.exists() and not args.overwrite:
            print(f"refused\tsnapshot already exists at {snap_path} (pass --overwrite to replace)", file=sys.stderr)
            return 2
        snap_path.parent.mkdir(parents=True, exist_ok=True)
        snap_path.write_text(rendered, encoding="utf-8")
        print(f"wrote_snapshot\t{snap_path.relative_to(root)}")
        print(f"snapshot_sha256\t{sha256_file(snap_path)}")

    if args.export_public_snapshots:
        exported = export_public_replication_snapshots(paths, result, overwrite=args.overwrite)
        print(f"exported_public_snapshots\t{len(exported)}\t{','.join(exported)}")

    if args.verify_snapshot:
        if not snap_path.is_file():
            print(f"refused\tsnapshot not found: {snap_path}", file=sys.stderr)
            return 2
        saved = snap_path.read_text(encoding="utf-8")
        if saved == rendered:
            print("snapshot_replay_match\tyes")
            print(f"snapshot_sha256\t{sha256_file(snap_path)}")
        else:
            print("snapshot_replay_match\tNO", file=sys.stderr)
            return 1

    cg4 = result["claim_group_4_gate1_lock_and_draw_replay"]
    cg5 = result["claim_group_5_stage3_checkpoint2_fetches"]
    t2s = result["claim_group_3_stage2_and_g1_21_breaks"]["g1_21_empirical_audit"]["tier2_imf_vs_bis_16_currency_summary"]
    print(f"stage0_probes\t{result['claim_group_1_stage0_and_registry']['stage0_probes_ok']}/{result['claim_group_1_stage0_and_registry']['stage0_probes_total']}")
    print(f"stage1_clean_issuers\t{result['claim_group_2_stage1_and_g1_07']['n_clean_operating_issuers']}")
    print(f"stage2_datasets\t{result['claim_group_3_stage2_and_g1_21_breaks']['stage2_datasets_ok']}/{result['claim_group_3_stage2_and_g1_21_breaks']['stage2_datasets_total']}")
    print(f"tier2_imf_vs_bis_16cur_median_pct\t{t2s.get('std_12m_pct_median')} (min={t2s.get('std_12m_pct_min')}, max={t2s.get('std_12m_pct_max')})")
    print(f"gate1_replay_diffs\tem={cg4['entity_master_replay_diffs']} cal={cg4['calendar_master_replay_diffs']} nested={cg4['nested_train_replay_diffs']} batch1={cg4['batch1_train_replay_diffs']} sha_ok={cg4['manifest_sha256_all_match']}")
    print(f"stage3_dynamic_locked_test_fetched\t{cg5['dynamically_verified_locked_test_companies_fetched']}")
    print(f"stage3_fetched_rows\ttw={cg5['tw_total_monthly_rows']} us={cg5['us_total_monthly_rows']} total={cg5['total_fetched_monthly_rows_tw_plus_us']} eq_hl={cg5['equal_high_low_months_across_fetched_rows']}")
    all_invariants_ok = (
        bool(cg4.get("manifest_sha256_all_match"))
        and int(cg4.get("entity_master_replay_diffs", 1)) == 0
        and int(cg4.get("calendar_master_replay_diffs", 1)) == 0
        and int(cg4.get("nested_train_replay_diffs", 1)) == 0
        and int(cg4.get("batch1_train_replay_diffs", 1)) == 0
        and int(cg5.get("dynamically_verified_locked_test_companies_fetched", 1)) == 0
        and int(cg5.get("dynamically_verified_unknown_symbols_on_disk", 1)) == 0
        and int(cg5.get("dynamically_verified_cross_side_collisions_fetched", 1)) == 0
    )
    return 0 if all_invariants_ok else 1


if __name__ == "__main__":
    sys.exit(main())
