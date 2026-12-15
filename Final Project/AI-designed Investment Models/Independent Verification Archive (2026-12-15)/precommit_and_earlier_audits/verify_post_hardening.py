"""Verify all 7 reconciliation hardenings deterministically on aligned outputs and 36 open US train CIKs. Pure aggregate-only checks."""
import copy
import csv
import hashlib
import json
import statistics
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / ".git").exists())
sys.path.insert(0, str(ROOT / "Final Project/AI-designed Investment Models/Data pipeline"))
from stages.stage3_align import (
    _parse_float_clean,
    _select_latest_shares_fundamental,
    add_months,
    parse_sec_companyfacts_for_entity,
)

SCRATCH = Path(__file__).resolve().parent
BASELINE_JSON = SCRATCH / "pre_fix_baseline_32226b4.json"
ALIGNED_DIR = ROOT / "Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/processed/aligned_base"
CF_ZIP = ROOT / "Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/raw/sec_bulk/companyfacts.zip"
OUT_JSON = SCRATCH / "post_hardening_verification.json"


def _sha256_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def main():
    baseline = json.loads(BASELINE_JSON.read_text(encoding="utf-8"))
    sec_rows = list(csv.DictReader((ALIGNED_DIR / "sec_fundamentals_train.tsv").open("r", encoding="utf-8", newline=""), delimiter="\t"))

    # 1. SEC table sanity (Liabilities==Assets, forms, currencies, short EPS, record_kind, dur_basis)
    liab_present = 0
    liab_eq_assets = 0
    curs = Counter()
    forms = Counter()
    rks = Counter()
    dbs = Counter()
    eids_ciks = {}
    ann_short_eps = 0
    for r in sec_rows:
        eids_ciks[r["entity_id"]] = r["sec_cik"]
        curs[r["currency"]] += 1
        forms[r["form"]] += 1
        rks[r["record_kind"]] += 1
        dbs[r["flow_duration_basis"]] += 1
        a = _parse_float_clean(r["assets"])
        l = _parse_float_clean(r["liabilities"])
        if l is not None:
            liab_present += 1
            if a is not None and a > 0.0 and abs(l - a) / a < 1e-6:
                liab_eq_assets += 1
        if r["form"] in {"10-K", "20-F", "40-F"} and r["eps_diluted"] and r["period_start"] and r["period_end"]:
            # Rough span check
            from datetime import date
            sp = (date.fromisoformat(r["period_end"]) - date.fromisoformat(r["period_start"])).days
            if sp < 300:
                ann_short_eps += 1

    # 2. Permutation invariance across reversed obs_list + reversed units_dict for ALL 36 open US train cos
    perm_row_diffs = 0
    perm_key_diffs = 0
    perm_col_diffs = Counter()
    with zipfile.ZipFile(CF_ZIP) as zf:
        znames = set(zf.namelist())
        for eid, cik in sorted(eids_ciks.items()):
            m = f"CIK{cik.zfill(10)}.json"
            if m not in znames:
                continue
            doc1 = json.loads(zf.read(m).decode("utf-8"))
            doc2 = copy.deepcopy(doc1)
            for _tax, tags in doc2.get("facts", {}).items():
                if not isinstance(tags, dict):
                    continue
                for _tg, tobj in tags.items():
                    if not isinstance(tobj, dict) or "units" not in tobj:
                        continue
                    tobj["units"] = {u: list(reversed(obs)) for u, obs in reversed(list(tobj["units"].items()))}
            r1, a1, aud1 = parse_sec_companyfacts_for_entity(eid, cik, doc1, return_audit=True)
            r2, a2, aud2 = parse_sec_companyfacts_for_entity(eid, cik, doc2, return_audit=True)
            if len(r1) != len(r2) or a1 != a2 or aud1 != aud2:
                perm_row_diffs += 1
            m1 = {(r["period_end"], r["form"]): r for r in r1}
            m2 = {(r["period_end"], r["form"]): r for r in r2}
            if set(m1) != set(m2):
                perm_key_diffs += 1
            for k in set(m1) & set(m2):
                for col in m1[k]:
                    if m1[k][col] != m2[k][col]:
                        perm_col_diffs[col] += 1

    # 3. US macro 2025-10 & 2026-11 deflator + 16 baseline macro col counts + entries_monthly SHA parity
    us_holes = {}
    mon_cols = list(baseline["macro_monthly_panel_parity"].keys())
    col_counts = Counter()
    with (ALIGNED_DIR / "macro_monthly_panel.tsv").open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            for c in mon_cols:
                if str(row.get(c) or "").strip():
                    col_counts[c] += 1
            if row["economy_iso2"] == "US" and row["month"] in ("2025-10", "2026-11"):
                us_holes[row["month"]] = {
                    "cpi_index_bis": row["cpi_index_bis"],
                    "deflation_tier": row["deflation_tier"],
                    "deflation_method_flag": row["deflation_method_flag"],
                    "deflator_to_2025_local_factor": row["deflator_to_2025_local_factor"],
                }
    macro_count_mismatches = {
        c: (baseline["macro_monthly_panel_parity"][c]["nonempty_count"], col_counts[c])
        for c in mon_cols
        if col_counts[c] != baseline["macro_monthly_panel_parity"][c]["nonempty_count"]
    }
    entries_sha = _sha256_file(ALIGNED_DIR.parent / "entries_monthly.tsv")

    # 4. Tier 2 US h=1 M10 mcap recovery + Q3_18 M10 % + Q3_18 quarterly medians + split-month continuity
    m10_miss = Counter()
    m10_reason = Counter()
    q3_18_m10_tot = 0
    q3_18_m10_mcap = 0
    q3_18_m10_pf = 0
    q3_18_m10_ey = 0
    q3_18_m10_roa = 0
    saw_vals = {m: {"roa": [], "asset_turnover": [], "operating_margin": []} for m in ("03", "06", "09", "12")}
    mcap_by_eid_m = {}

    with (ALIGNED_DIR / "aligned_tier2_train.tsv").open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if row["jurisdiction_exchange"] != "US" or row["horizon_months"] != "1":
                continue
            eid = row["entity_id"]
            bm = row["buy_month"]
            if row["target_status"] != "observed_full_month":
                continue
            # Also store raw mcap proxy? Reconstruct unadj mcap from aligned real_2025_usd_mcap_fx? Better check entries*causal shares directly below!
            if "2019-01" <= bm <= "2026-11":
                mm = bm[5:7]
                if mm == "10":
                    q3_18_m10_tot += 1
                    if row["real_2025_usd_mcap_fx"]:
                        q3_18_m10_mcap += 1
                    else:
                        m10_miss[bm] += 1
                        m10_reason[row["mcap_incalculable_reason"] or row["deflation_method_flag"]] += 1
                    if row["real_2025_usd_public_float"]:
                        q3_18_m10_pf += 1
                    if row["earnings_yield"]:
                        q3_18_m10_ey += 1
                    if row["roa"]:
                        q3_18_m10_roa += 1
                if mm in saw_vals:
                    for c in ("roa", "asset_turnover", "operating_margin"):
                        v = _parse_float_clean(row.get(c))
                        if v is not None:
                            saw_vals[mm][c].append(v)

    saw_summary = {
        mm: {
            "median_roa": round(statistics.median(saw_vals[mm]["roa"]), 6),
            "median_asset_turnover": round(statistics.median(saw_vals[mm]["asset_turnover"]), 6),
            "median_operating_margin": round(statistics.median(saw_vals[mm]["operating_margin"]), 6),
        }
        for mm in ("03", "06", "09", "12")
    }

    # Check actual aligned split-month mcap jumps in aligned_tier2_train vs entries_monthly + deflator
    from stages.stage3_align import _causal_split_adjusted_shares_at_month
    funds_by_eid = defaultdict(list)
    for r in sec_rows:
        funds_by_eid[r["entity_id"]].append(r)
    for eid in funds_by_eid:
        funds_by_eid[eid].sort(key=lambda r: (r["period_end"], r["form"], r["filed_date"]))

    entries_by_em = {}
    splits_by_eid = defaultdict(list)
    with (ALIGNED_DIR.parent / "entries_monthly.tsv").open("r", encoding="utf-8", newline="") as f:
        for er in csv.DictReader(f, delimiter="\t"):
            if er["jurisdiction_exchange"] != "US":
                continue
            entries_by_em[(er["entity_id"], er["month"])] = er
            if er["has_split_in_month"] == "yes":
                splits_by_eid[er["entity_id"]].append((er["split_effective_date"], float(er["split_factor_in_month"])))

    split_events_with_shares = 0
    jumps_gt_2_5x = 0
    split_ratios = []
    for eid, sp_list in sorted(splits_by_eid.items()):
        for sdt, sf in sp_list:
            ym = sdt[:7]
            prev_ym = add_months(ym, -1)
            er_n = entries_by_em.get((eid, ym))
            er_p = entries_by_em.get((eid, prev_ym))
            if not (er_n and er_p):
                continue
            f_n = _select_latest_shares_fundamental(funds_by_eid[eid], ym, mode="tier2_option_b")
            f_p = _select_latest_shares_fundamental(funds_by_eid[eid], prev_ym, mode="tier2_option_b")
            sh_n, adj_n = _causal_split_adjusted_shares_at_month(f_n, ym, funds_by_eid[eid], sp_list)
            sh_p, adj_p = _causal_split_adjusted_shares_at_month(f_p, prev_ym, funds_by_eid[eid], sp_list)
            if not (sh_n and sh_p and sh_n > 0.0 and sh_p > 0.0):
                continue
            split_events_with_shares += 1
            m_n = float(er_n["raw_close"]) * sh_n
            m_p = float(er_p["raw_close"]) * sh_p
            rat = max(m_n / m_p, m_p / m_n)
            if rat > 2.5:
                jumps_gt_2_5x += 1
            split_ratios.append({"split_date": sdt, "sf": sf, "ratio": round(m_n / m_p, 4), "adj_applied_now": adj_n})

    out = {
        "sec_table": {
            "total_rows": len(sec_rows),
            "liab_present": liab_present,
            "liab_eq_assets": liab_eq_assets,
            "ann_short_eps_lt300d": ann_short_eps,
            "currencies": dict(sorted(curs.items())),
            "forms": dict(sorted(forms.items())),
            "record_kinds": dict(sorted(rks.items())),
            "flow_duration_bases": dict(sorted(dbs.items())),
        },
        "permutation_invariance_36_cos": {
            "row_audit_diffs": perm_row_diffs,
            "key_diffs": perm_key_diffs,
            "col_diffs": dict(perm_col_diffs),
        },
        "macro_and_entries_parity": {
            "us_2025_10_2026_11_deflators": us_holes,
            "macro_nonempty_count_mismatches": macro_count_mismatches,
            "entries_sha256": entries_sha,
            "entries_matches_32226b4": entries_sha == "4cf1e9407994f01bb6e17af341f6758a0e1de0278913742b6391d6c4202a5c10",
        },
        "q3_18_m10_recovery": {
            "n_rows": q3_18_m10_tot,
            "mcap_pct": round(100.0 * q3_18_m10_mcap / max(1, q3_18_m10_tot), 2),
            "public_float_pct": round(100.0 * q3_18_m10_pf / max(1, q3_18_m10_tot), 2),
            "earnings_yield_pct": round(100.0 * q3_18_m10_ey / max(1, q3_18_m10_tot), 2),
            "roa_pct": round(100.0 * q3_18_m10_roa / max(1, q3_18_m10_tot), 2),
            "missing_mcap_by_ym": dict(m10_miss),
            "missing_mcap_reasons": dict(m10_reason),
        },
        "q3_18_quarterly_medians": saw_summary,
        "split_continuity_us_train": {
            "events_with_shares": split_events_with_shares,
            "jumps_gt_2_5x": jumps_gt_2_5x,
            "events": split_ratios,
        },
    }
    OUT_JSON.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
