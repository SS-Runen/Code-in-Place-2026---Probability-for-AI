"""Compare pre-fix (32226b4) baseline snapshot against post-fix aligned TSVs and diagnostics. Pure, aggregate-only."""
import csv
import datetime as dt
import hashlib
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / ".git").exists())
SCRATCH = Path(__file__).resolve().parent
BASELINE_JSON = SCRATCH / "pre_fix_baseline_32226b4.json"
ALIGNED_DIR = ROOT / "Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/processed/aligned_base"
DIAG_JSON = ROOT / "Final Project/AI-designed Investment Models/Data pipeline/Replication snapshots/stage4_precollection_and_ablation_diagnostics.json"
OUT_JSON = SCRATCH / "after_comparison_summary.json"

MULTIQUADRANT_WINDOWS = (
    ("Q1_18", "2000-02", "2018-12"),
    ("Q3_18", "2019-01", "2026-11"),
    ("Q1_22", "2000-02", "2022-12"),
    ("Q3_22", "2023-01", "2026-11"),
)
ANNUAL_FORMS = frozenset({"10-K", "20-F", "40-F"})
SEC_TRACKED_COLS = (
    "roa",
    "roe",
    "operating_margin",
    "book_to_market",
    "debt_to_assets",
    "asset_turnover",
    "fcf_to_assets",
    "accruals_to_assets",
    "earnings_yield",
    "fcf_yield",
    "buyback_yield",
    "real_2025_usd_public_float",
    "share_issuance_12m",
    "real_2025_usd_mcap_fx",
)


def _parse_iso_date(text):
    t = str(text or "").strip()
    if len(t) == 10 and t[4] == "-" and t[7] == "-":
        return dt.date.fromisoformat(t)
    return None


def _is_us_side(row):
    return str(row.get("jurisdiction_exchange") or "").strip() == "US"


def audit_sec_fundamentals(path):
    """Computes SEC fundamental table integrity and distribution metrics cleanly by streaming TSV rows."""
    stats = Counter()
    record_kinds = Counter()
    duration_bases = Counter()
    max_span = 0
    with path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            stats["total_rows"] += 1
            rk = str(row.get("record_kind") or "")
            fdb = str(row.get("flow_duration_basis") or "")
            record_kinds[rk] += 1
            duration_bases[fdb] += 1
            if any(str(row.get(c) or "").strip() for c in ("assets", "equity", "revenue", "net_income")):
                stats["core_bs_is_rows"] += 1
            else:
                stats["non_core_rows"] += 1
            ds = _parse_iso_date(row.get("period_start"))
            de = _parse_iso_date(row.get("period_end"))
            df = _parse_iso_date(row.get("filed_date"))
            span = (de - ds).days + 1 if (ds and de) else None
            if span is not None and span > max_span:
                max_span = span
            form = str(row.get("form") or "").strip()
            if form in ANNUAL_FORMS and str(row.get("eps_diluted") or "").strip():
                if span is not None and 300 <= span <= 400:
                    stats["ann_with_eps_12m"] += 1
                elif span is not None and span < 300:
                    stats["ann_with_eps_short_lt300d"] += 1
            if de and df and (df - de).days > 180:
                stats["filed_gt_pe_plus_180d"] += 1
            if str(row.get("period_end_month") or "").strip() <= "2018-12" and str(row.get("filed_date") or "")[:4] > "2018":
                stats["pre2019_with_filed_gt_2018"] += 1
            for col in ("asset_growth_12m", "revenue_growth_12m", "share_issuance_12m"):
                if str(row.get(col) or "").strip():
                    stats[f"nonempty_{col}"] += 1
    out = dict(stats)
    out["max_span_days"] = max_span
    out["record_kinds"] = dict(sorted(record_kinds.items()))
    out["flow_duration_bases"] = dict(sorted(duration_bases.items()))
    return out


def audit_tier2_us_h1(path):
    """Streams aligned_tier2_train.tsv to compute US h=1 quadrant coverage, calendar-month coverage, and quarterly medians."""
    quad_tot = Counter()
    quad_nonempty = {q: Counter() for q, _, _ in MULTIQUADRANT_WINDOWS}
    cal_tot = Counter()
    cal_nonempty = {f"{m:02d}": Counter() for m in range(1, 13)}
    saw_vals = {m: {"roa": [], "asset_turnover": [], "operating_margin": []} for m in ("03", "06", "09", "12")}

    with path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if row.get("horizon_months") != "1" or row.get("target_status") != "observed_full_month":
                continue
            if not _is_us_side(row):
                continue
            ym = str(row.get("buy_month") or "")
            sm = str(row.get("sell_month") or "")
            row_qs = []
            if sm and sm <= "2018-12":
                row_qs.append("Q1_18")
            if ym >= "2019-01" and sm and sm <= "2026-11":
                row_qs.append("Q3_18")
            if sm and sm <= "2022-12":
                row_qs.append("Q1_22")
            if ym >= "2023-01" and sm and sm <= "2026-11":
                row_qs.append("Q3_22")
            for q in row_qs:
                quad_tot[q] += 1
                for c in SEC_TRACKED_COLS:
                    if str(row.get(c) or "").strip():
                        quad_nonempty[q][c] += 1
            if "Q3_18" in row_qs:
                mm = ym[5:7]
                cal_tot[mm] += 1
                for c in SEC_TRACKED_COLS:
                    if str(row.get(c) or "").strip():
                        cal_nonempty[mm][c] += 1
                if mm in saw_vals:
                    for c in ("roa", "asset_turnover", "operating_margin"):
                        v = str(row.get(c) or "").strip()
                        if v:
                            fv = float(v)
                            if math.isfinite(fv):
                                saw_vals[mm][c].append(fv)

    q3_18_cal_month_pct = {}
    for m in range(1, 13):
        mm = f"{m:02d}"
        n = cal_tot[mm]
        q3_18_cal_month_pct[mm] = {
            "n_rows": n,
            "pct": {c: round(100.0 * cal_nonempty[mm][c] / n, 2) if n else 0.0 for c in SEC_TRACKED_COLS},
        }
    quadrant_pct = {}
    for q, _, _ in MULTIQUADRANT_WINDOWS:
        n = quad_tot[q]
        quadrant_pct[q] = {
            "n_rows": n,
            "pct": {c: round(100.0 * quad_nonempty[q][c] / n, 2) if n else 0.0 for c in SEC_TRACKED_COLS},
        }
    saw_medians = {}
    for mm in ("03", "06", "09", "12"):
        saw_medians[mm] = {
            "n_roa": len(saw_vals[mm]["roa"]),
            "median_roa": round(statistics.median(saw_vals[mm]["roa"]), 6) if saw_vals[mm]["roa"] else None,
            "n_asset_turnover": len(saw_vals[mm]["asset_turnover"]),
            "median_asset_turnover": round(statistics.median(saw_vals[mm]["asset_turnover"]), 6) if saw_vals[mm]["asset_turnover"] else None,
            "n_operating_margin": len(saw_vals[mm]["operating_margin"]),
            "median_operating_margin": round(statistics.median(saw_vals[mm]["operating_margin"]), 6) if saw_vals[mm]["operating_margin"] else None,
        }
    return {
        "q3_18_cal_month_pct": q3_18_cal_month_pct,
        "quadrant_pct": quadrant_pct,
        "q3_18_quarterly_sawtooth_medians": saw_medians,
    }


def audit_tier1_us_obs(path):
    """Streams aligned_tier1_train.tsv to check observed US count, ROA non-empty count, and 2018-12 causal mask count."""
    n_obs = 0
    n_roa = 0
    n_masked_2018 = 0
    with path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if row.get("target_status") != "observed_full_month" or not _is_us_side(row):
                continue
            n_obs += 1
            if str(row.get("roa") or "").strip():
                n_roa += 1
            if str(row.get("fund_tier1_masked_2018") or "").strip() not in ("", "0", "false", "no"):
                n_masked_2018 += 1
    return {"n_obs": n_obs, "n_roa": n_roa, "n_masked_2018": n_masked_2018}


def _sha256_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def audit_macro_parity(path, baseline_parity):
    """Checks whole-file SHA-256 parity and per-column nonempty_count + cell-level digest vs pre-fix macro_monthly_panel_parity."""
    cols = list(baseline_parity.keys())
    hashers_raw = {c: hashlib.sha256() for c in cols}
    hashers_nul = {c: hashlib.sha256() for c in cols}
    counts = Counter()
    with path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            for c in cols:
                v = str(row.get(c) or "")
                hashers_raw[c].update(v.encode("utf-8"))
                hashers_nul[c].update((v + "\x00").encode("utf-8"))
                if v.strip():
                    counts[c] += 1
    file_sha = _sha256_file(path)
    entries_sha = _sha256_file(path.parent.parent / "entries_monthly.tsv")
    count_mismatches = [c for c in cols if counts[c] != baseline_parity[c]["nonempty_count"]]
    digest_matches_nul = sum(1 for c in cols if hashers_nul[c].hexdigest() == baseline_parity[c]["sha256"])
    digest_matches_raw = sum(1 for c in cols if hashers_raw[c].hexdigest() == baseline_parity[c]["sha256"])
    return {
        "macro_file_sha256": file_sha,
        "macro_file_matches_32226b4": file_sha == "5a33a02ba728486c1a3446f8a7745e5c2a88958f8c226ecb06526a0f9ea6b4fc",
        "entries_file_sha256": entries_sha,
        "entries_file_matches_32226b4": entries_sha == "4cf1e9407994f01bb6e17af341f6758a0e1de0278913742b6391d6c4202a5c10",
        "checked_cols": len(cols),
        "count_mismatch_count": len(count_mismatches),
        "digest_matches_nul": digest_matches_nul,
        "digest_matches_raw": digest_matches_raw,
    }


def audit_diagnostics_diff(b_diag, a_full):
    """Compares pre-fix and post-fix diagnostics JSON across Scope, Families, Missingness, and Suite D."""
    b_scope = b_diag["stage3_us_sec_covered_scope"]
    a_scope = a_full["suite_a_stratum_targeting_and_balance"]["section75_common_case_overlap_h1"]["stage3_us_sec_covered_scope"]

    b_fb = {r["family_id"]: r for r in b_diag["feature_balance_and_horizons"]}
    a_fb = {r["family_id"]: r for r in a_full["suite_a_stratum_targeting_and_balance"]["feature_balance_and_horizons"]}

    def _nmin30_by_h(fb_map):
        out = {}
        for h in ("h1", "h12", "h36", "h60"):
            out[h] = sum(1 for r in fb_map.values() if r["by_horizon"][h]["meets_n_min_30"])
        return out

    miss_cmp = {}
    b_prof = b_diag["suite_c_top_missingness"]["feature_profiles"]
    a_prof = a_full["suite_c_feature_redundancy_and_missingness"]["feature_profiles"]
    for feat in sorted(set(("miss_sec_fund", *SEC_TRACKED_COLS))):
        if feat in b_prof and feat in a_prof:
            miss_cmp[feat] = {
                "before_miss": b_prof[feat].get("overall_missing_rate"),
                "after_miss": a_prof[feat].get("overall_missing_rate"),
                "before_us_miss": b_prof[feat].get("us_missing_rate"),
                "after_us_miss": a_prof[feat].get("us_missing_rate"),
            }

    b_sd = b_diag["suite_d_h1_scopes"]
    a_sd = a_full["suite_d_predictive_mitigation_ablations"]["h1_scopes"]
    suite_d_cmp = {}
    for scope in ("tw_only", "cross_market_tw_us"):
        suite_d_cmp[scope] = {}
        for spl in ("purged_time_block", "company_split"):
            if spl not in b_sd[scope]["splits"] or spl not in a_sd[scope]["splits"]:
                continue
            bs = b_sd[scope]["splits"][spl]
            as_ = a_sd[scope]["splits"][spl]
            suite_d_cmp[scope][spl] = {
                "before_winner": bs["causal_g1_19_ladder_option3a"]["winner_model_id"],
                "after_winner": as_["causal_g1_19_ladder_option3a"]["winner_model_id"],
                "before_best": bs["causal_g1_19_ladder_option3a"]["diagnostic_strictly_highest_model_id"],
                "after_best": as_["causal_g1_19_ladder_option3a"]["diagnostic_strictly_highest_model_id"],
                "models_ipw_joint_3a": {
                    mid: {
                        "before": bs["models"][mid]["ipw_joint_3a"],
                        "after": as_["models"][mid]["ipw_joint_3a"],
                        "delta": round(as_["models"][mid]["ipw_joint_3a"] - bs["models"][mid]["ipw_joint_3a"], 6),
                    }
                    for mid in sorted(set(bs["models"]) & set(as_["models"]))
                },
            }

    return {
        "stage3_us_sec_covered_scope": {"before": b_scope, "after": a_scope},
        "n_min30_families_by_horizon": {"before": _nmin30_by_h(b_fb), "after": _nmin30_by_h(a_fb)},
        "miss_sec_fund_family": {"before": b_fb.get("miss_sec_fund"), "after": a_fb.get("miss_sec_fund")},
        "suite_c_sec_missingness": miss_cmp,
        "suite_d_comparison": suite_d_cmp,
        "sec_aligned_quality_audit": a_full["suite_a_stratum_targeting_and_balance"]["multiquadrant_guardrailed_targeting_v1"].get("sec_aligned_quality_audit"),
    }


def main():
    baseline = json.loads(BASELINE_JSON.read_text(encoding="utf-8"))
    after_full = json.loads(DIAG_JSON.read_text(encoding="utf-8"))

    sec_after = audit_sec_fundamentals(ALIGNED_DIR / "sec_fundamentals_train.tsv")
    t2_after = audit_tier2_us_h1(ALIGNED_DIR / "aligned_tier2_train.tsv")
    t1_after = audit_tier1_us_obs(ALIGNED_DIR / "aligned_tier1_train.tsv")
    macro_parity = audit_macro_parity(ALIGNED_DIR / "macro_monthly_panel.tsv", baseline["macro_monthly_panel_parity"])
    diag_cmp = audit_diagnostics_diff(baseline["diagnostics_snapshot"], after_full)

    # Assert exact US h=1 quadrant denominators & macro parity
    for q in ("Q1_18", "Q3_18", "Q1_22", "Q3_22"):
        b_n = baseline["aligned_tier2_train_us_h1"]["quadrant_pct"][q]["n_rows"]
        a_n = t2_after["quadrant_pct"][q]["n_rows"]
        assert b_n == a_n, f"Quadrant {q} denominator mismatch: {b_n} vs {a_n}"
    assert macro_parity["macro_file_matches_32226b4"], f"Macro file SHA-256 changed: {macro_parity['macro_file_sha256']}"
    assert macro_parity["entries_file_matches_32226b4"], f"Entries file SHA-256 changed: {macro_parity['entries_file_sha256']}"
    assert macro_parity["count_mismatch_count"] == 0, f"Macro count mismatches: {macro_parity}"

    summary = {
        "sec_fundamentals_train": {"before": baseline["sec_fundamentals_train"], "after": sec_after},
        "aligned_tier2_train_us_h1": {"before": baseline["aligned_tier2_train_us_h1"], "after": t2_after},
        "aligned_tier1_train_us_obs": {"before": baseline["aligned_tier1_train_us_obs"], "after": t1_after},
        "macro_parity": macro_parity,
        "diagnostics": diag_cmp,
    }
    OUT_JSON.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    print("=== SEC FUNDAMENTALS TRAIN (BEFORE -> AFTER) ===")
    for k in ("total_rows", "core_bs_is_rows", "non_core_rows", "ann_with_eps_12m", "ann_with_eps_short_lt300d", "filed_gt_pe_plus_180d", "pre2019_with_filed_gt_2018", "nonempty_asset_growth_12m", "nonempty_revenue_growth_12m", "nonempty_share_issuance_12m", "max_span_days"):
        print(f"  {k}: {baseline['sec_fundamentals_train'].get(k)} -> {sec_after.get(k)}")
    print(f"  record_kinds: {sec_after['record_kinds']}")
    print(f"  flow_duration_bases: {sec_after['flow_duration_bases']}")

    print("\n=== Q3_18 US h=1 CALENDAR-MONTH ROA % (BEFORE -> AFTER) ===")
    for m in range(1, 13):
        mm = f"{m:02d}"
        b_p = baseline["aligned_tier2_train_us_h1"]["q3_18_cal_month_pct"][mm]["pct"]
        a_p = t2_after["q3_18_cal_month_pct"][mm]["pct"]
        n_r = t2_after["q3_18_cal_month_pct"][mm]["n_rows"]
        print(f"  M{mm} (n={n_r}): roa {b_p['roa']}->{a_p['roa']}% | btm {b_p['book_to_market']}->{a_p['book_to_market']}% | ey {b_p['earnings_yield']}->{a_p['earnings_yield']}% | pf {b_p['real_2025_usd_public_float']}->{a_p['real_2025_usd_public_float']}% | sh12 {b_p['share_issuance_12m']}->{a_p['share_issuance_12m']}%")

    print("\n=== QUADRANT US h=1 COVERAGE % (BEFORE -> AFTER) ===")
    for q in ("Q1_18", "Q3_18", "Q1_22", "Q3_22"):
        bp = baseline["aligned_tier2_train_us_h1"]["quadrant_pct"][q]["pct"]
        ap = t2_after["quadrant_pct"][q]["pct"]
        print(f"  [{q} n={t2_after['quadrant_pct'][q]['n_rows']}] " + ", ".join(f"{c}: {bp[c]}->{ap[c]}%" for c in ("roa", "operating_margin", "book_to_market", "debt_to_assets", "asset_turnover", "fcf_to_assets", "earnings_yield", "fcf_yield", "buyback_yield", "real_2025_usd_public_float", "share_issuance_12m")))

    print("\n=== Q3_18 QUARTERLY MEDIANS (BEFORE -> AFTER) ===")
    for mm in ("03", "06", "09", "12"):
        bm = baseline["aligned_tier2_train_us_h1"]["q3_18_quarterly_sawtooth_medians"][mm]
        am = t2_after["q3_18_quarterly_sawtooth_medians"][mm]
        print(f"  M{mm}: roa {bm['median_roa']} (n={bm['n_roa']}) -> {am['median_roa']} (n={am['n_roa']}) | at {bm['median_asset_turnover']} (n={bm['n_asset_turnover']}) -> {am['median_asset_turnover']} (n={am['n_asset_turnover']}) | om={am['median_operating_margin']} (n={am['n_operating_margin']})")

    print(f"\n=== TIER 1 US OBS: before={baseline['aligned_tier1_train_us_obs']} -> after={t1_after} ===")
    print(f"=== MACRO SHA-256 PARITY: file_match_32226b4={macro_parity['macro_file_matches_32226b4']} entries_match_32226b4={macro_parity['entries_file_matches_32226b4']} checked={macro_parity['checked_cols']} count_mismatches={macro_parity['count_mismatch_count']} nul_matches={macro_parity['digest_matches_nul']} raw_matches={macro_parity['digest_matches_raw']} ===")
    print(f"=== DIAGNOSTICS: us_sec_scope {diag_cmp['stage3_us_sec_covered_scope']['before']} -> {diag_cmp['stage3_us_sec_covered_scope']['after']} ===")
    print(f"=== N_MIN>=30 FAMILIES: {diag_cmp['n_min30_families_by_horizon']} ===")
    print("=== SUITE C US MISSINGNESS RATE (BEFORE -> AFTER) ===")
    for feat, mc in diag_cmp["suite_c_sec_missingness"].items():
        print(f"  {feat}: overall {mc['before_miss']}->{mc['after_miss']} | us {mc['before_us_miss']}->{mc['after_us_miss']}")
    print("=== SUITE D (PURGED_TB & COMPANY_SPLIT) ===")
    print(json.dumps(diag_cmp["suite_d_comparison"], indent=2))


if __name__ == "__main__":
    main()
