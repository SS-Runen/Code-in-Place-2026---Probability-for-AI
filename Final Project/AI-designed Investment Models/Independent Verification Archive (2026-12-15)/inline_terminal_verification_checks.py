"""Archived inline terminal Python verification scripts executed during the 2026-12-15 Layers 1-4 independent audit.

Extracted verbatim from conversation execution history (`transcript_full.jsonl`) and wrapped as named functions
with portable repository-root discovery for archival in Git history.
"""
from __future__ import annotations

import os
from contextlib import contextmanager
from pathlib import Path


def _find_repo_root() -> Path:
    return next(p for p in Path(__file__).resolve().parents if (p / ".git").exists())


@contextmanager
def _cwd_repo_root():
    prev = Path.cwd()
    os.chdir(_find_repo_root())
    try:
        yield
    finally:
        os.chdir(prev)


def check_l8071_compare_raw_vs_pre_fix_manifest() -> None:
    """Transcript line L8071 (tool call #3): Compare raw files against pre-fix backup manifest."""
    with _cwd_repo_root():
        import hashlib, json
        from pathlib import Path
        root = Path("Final Project/AI-designed Investment Models/Data Downloads/Pipeline data")
        bdir = root / "processed/backups/2026-12-15_pre_sync_and_fix"
        m = json.loads((bdir / "backup_manifest.json").read_text())
        changed_raw, missing_raw, same_raw = [], [], 0
        for rel, info in sorted(m["files"].items()):
            if not rel.startswith("raw/"):
                continue
            cur = root / rel
            if not cur.exists():
                missing_raw.append(rel)
            else:
                h = hashlib.sha256(cur.read_bytes()).hexdigest()
                if h != info["sha256"]:
                    changed_raw.append((rel, info["bytes"], cur.stat().st_size))
                else:
                    same_raw += 1
        print(f"same_raw={same_raw} changed_raw={changed_raw} missing_raw={missing_raw}")


def check_l8079_compare_old_vs_new_oecd_cli_csv() -> None:
    """Transcript line L8079 (tool call #0): Compare old and new OECD CLI CSVs."""
    with _cwd_repo_root():
        import csv
        from pathlib import Path
        old_p = Path("Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/processed/backups/2026-12-15_pre_sync_and_fix/raw/stage4_macro/oecd_stes_cli_multi.csv")
        new_p = Path("Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/raw/stage4_macro/oecd_stes_cli_multi.csv")
        def read_map(p):
            out = {}
            with p.open("r", encoding="utf-8", newline="") as f:
                for row in csv.DictReader(f):
                    out[(row.get("REF_AREA",""), row.get("TIME_PERIOD",""))] = row.get("OBS_VALUE","")
            return out
        old_m, new_m = read_map(old_p), read_map(new_p)
        old_areas = sorted({k[0] for k in old_m})
        new_areas = sorted({k[0] for k in new_m})
        diffs = [k for k, v in old_m.items() if new_m.get(k) != v]
        missing = [k for k in old_m if k not in new_m]
        print(f"old_areas={old_areas} ({len(old_m)} rows)")
        print(f"new_areas={new_areas} ({len(new_m)} rows)")
        print(f"old_vs_new_diffs={len(diffs)} missing_in_new={len(missing)}")
        if diffs[:5]:
            print("sample_diffs:", [(k, old_m[k], new_m.get(k)) for k in diffs[:5]])


def check_l8255_audit_150_299d_annual_flow_spans() -> None:
    """Transcript line L8255 (tool call #2): Audit 150-299d annual flow spans across 36 CIKs."""
    with _cwd_repo_root():
        import zipfile, json, datetime
        from pathlib import Path
        # Quickly inspect the 144 orphan 150-299d annual flow spans across the 36 SEC CIKs in sec_fundamentals_train.tsv
        import csv
        ciks = sorted({str(r["sec_cik"]).strip().zfill(10) for r in csv.DictReader(open("Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/processed/aligned_base/sec_fundamentals_train.tsv"), delimiter="\t")})
        ann_forms = {"10-K", "10-K405", "10-KSB", "10-KT", "20-F", "40-F"}
        spans = []
        with zipfile.ZipFile("Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/raw/sec_bulk/companyfacts.zip") as zf:
            for idx, c in enumerate(ciks):
                doc = json.loads(zf.read(f"CIK{c}.json"))
                # collect valid 300-400d annual flow ends for Revenue/NetIncome/OCF for this CIK
                valid_fy_yms = set()
                cand_150_299 = []
                for tax, td in (doc.get("facts") or {}).items():
                    for tag, tobj in td.items():
                        if not isinstance(tobj, dict): continue
                        for uobs in (tobj.get("units") or {}).values():
                            for ob in uobs:
                                frm = str(ob.get("form") or "").upper().replace("/A", "")
                                if frm not in ann_forms: continue
                                s, e = str(ob.get("start") or ""), str(ob.get("end") or "")
                                if len(s) < 10 or len(e) < 10: continue
                                try:
                                    sd = (datetime.date.fromisoformat(e[:10]) - datetime.date.fromisoformat(s[:10])).days
                                except ValueError: continue
                                if 300 <= sd <= 400:
                                    valid_fy_yms.add(e[:7])
                                elif 150 <= sd <= 299 and tag in ("Revenues","RevenueFromContractWithCustomerExcludingAssessedTax","SalesRevenueNet","NetIncomeLoss","OperatingIncomeLoss","NetCashProvidedByUsedInOperatingActivities","PaymentsToAcquirePropertyPlantAndEquipment"):
                                    cand_150_299.append((idx, tag, sd, e[:7], ob.get("fp")))
                for x in cand_150_299:
                    y0 = int(x[3][:4])*12 + int(x[3][5:7])
                    any_fy_near = any(abs(y0 - (int(v[:4])*12 + int(v[5:7]))) <= 3 for v in valid_fy_yms)
                    spans.append((x[0], x[1], x[2], x[3], x[4], any_fy_near))
        print("Total 150-299d annual core flow obs across 36 CIKs:", len(spans), "any_fy_near_on_cik=False:", sum(1 for x in spans if not x[5]))
        for x in spans[:15]:
            print(" ", x)


def check_l8263_classify_orphan_150_299d_periods() -> None:
    """Transcript line L8263 (tool call #1): Classify orphan 150-299d annual flow periods across CIKs."""
    with _cwd_repo_root():
        import zipfile, json, datetime, csv
        ciks = sorted({str(r["sec_cik"]).strip().zfill(10) for r in csv.DictReader(open("Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/processed/aligned_base/sec_fundamentals_train.tsv"), delimiter="\t")})
        ann_forms = {"10-K", "10-K405", "10-KSB", "10-KT", "20-F", "40-F"}
        with zipfile.ZipFile("Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/raw/sec_bulk/companyfacts.zip") as zf:
            for idx, c in enumerate(ciks):
                doc = json.loads(zf.read(f"CIK{c}.json"))
                valid_fy_yms = set()
                cand = []
                for tax, td in (doc.get("facts") or {}).items():
                    for tag, tobj in td.items():
                        if not isinstance(tobj, dict): continue
                        for uobs in (tobj.get("units") or {}).values():
                            for ob in uobs:
                                frm = str(ob.get("form") or "").upper().replace("/A", "")
                                if frm not in ann_forms: continue
                                s, e = str(ob.get("start") or ""), str(ob.get("end") or "")
                                if len(s) < 10 or len(e) < 10: continue
                                try: sd = (datetime.date.fromisoformat(e[:10]) - datetime.date.fromisoformat(s[:10])).days
                                except ValueError: continue
                                if 300 <= sd <= 400: valid_fy_yms.add(e[:7])
                                elif 150 <= sd <= 299 and tag in ("Revenues","RevenueFromContractWithCustomerExcludingAssessedTax","SalesRevenueNet","NetIncomeLoss","OperatingIncomeLoss","NetCashProvidedByUsedInOperatingActivities","PaymentsToAcquirePropertyPlantAndEquipment"):
                                    cand.append((frm, s[:10], e[:10], sd, ob.get("fp"), tag))
                orphans = [x for x in cand if not any(abs((int(x[2][:4])*12+int(x[2][5:7])) - (int(v[:4])*12+int(v[5:7]))) <= 3 for v in valid_fy_yms)]
                if orphans:
                    print(f"CIK_idx={idx} total_valid_fy_yms={len(valid_fy_yms)} earliest_valid_fy={min(valid_fy_yms) if valid_fy_yms else None} latest_valid_fy={max(valid_fy_yms) if valid_fy_yms else None} orphan_periods={sorted({(x[0], x[1], x[2], x[3], x[4]) for x in orphans})}")


def check_l8269a_sample_us_3m_and_ar_macro_diffs() -> None:
    """Transcript line L8269 (tool call #1): Inspect sample US 3M and AR macro diffs across backups."""
    with _cwd_repo_root():
        import csv
        from pathlib import Path
        b1 = Path("Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/processed/backups/EXPENDABLE_REDUNDANT_DERIVED/baseline_32226b4/aligned_base/macro_monthly_panel.tsv")
        b2 = Path("Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/processed/backups/EXPENDABLE_REDUNDANT_DERIVED/2026-12-15_pre_sync_and_fix/aligned_base/macro_monthly_panel.tsv")
        cur = Path("Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/processed/aligned_base/macro_monthly_panel.tsv")
        def lm(p): return {(r["economy_iso2"], r["month"]): r for r in csv.DictReader(p.open(), delimiter="\t")}
        m1, m2, mc = lm(b1), lm(b2), lm(cur)
        for ym in ("1981-08", "1981-09", "1999-12", "2000-01"):
            print("US", ym, "3m:", m1[("US",ym)]["us_3m_tbill_yield"], "->", m2[("US",ym)]["us_3m_tbill_yield"], "->", mc[("US",ym)]["us_3m_tbill_yield"],
                  "| yc:", m1[("US",ym)]["us_yield_curve_10y_3m"], "->", mc[("US",ym)]["us_yield_curve_10y_3m"])
        for iso2 in ("AR",):
            for ym in ("2026-10", "2026-11"):
                for col in ("deflation_tier", "deflation_method_flag", "deflator_to_2025_local_factor"):
                    if m1[(iso2,ym)][col] != mc[(iso2,ym)][col] or m2[(iso2,ym)][col] != mc[(iso2,ym)][col]:
                        print(iso2, ym, col, ":", m1[(iso2,ym)][col], "|", m2[(iso2,ym)][col], "|", mc[(iso2,ym)][col])


def check_l8269b_tier1_mask_flag_semantics() -> None:
    """Transcript line L8269 (tool call #2): Check Tier 1 mask flag semantics on aligned table."""
    with _cwd_repo_root():
        import csv
        # Check cutoff mask logic on Tier 1 actual columns
        rows = list(csv.DictReader(open("Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/processed/aligned_base/aligned_tier1_train.tsv"), delimiter="\t"))
        bad = 0
        counts = {}
        for r in rows:
            k = (r["month"] <= "2018-12", r["macro_tier1_masked_2018"], r["fund_tier1_masked_2018"])
            counts[k] = counts.get(k, 0) + 1
        print("Tier1 (month<=2018-12, macro_mask_18, fund_mask_18):", counts)
        counts22 = {}
        for r in rows:
            k = (r["month"] <= "2022-12", r["macro_tier1_masked_2022"], r["fund_tier1_masked_2022"])
            counts22[k] = counts22.get(k, 0) + 1
        print("Tier1 (month<=2022-12, macro_mask_22, fund_mask_22):", counts22)


def check_l8269c_annual_coverage_short_span_ciks() -> None:
    """Transcript line L8269 (tool call #3): Check annual coverage on CIKs with 150-299d facts."""
    with _cwd_repo_root():
        import zipfile, json, csv
        # Verify CIK_idx 10, 14, 16, 31 had regular Dec FY 10-K in those exact years in sec_fundamentals_train.tsv
        rows = list(csv.DictReader(open("Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/processed/aligned_base/sec_fundamentals_train.tsv"), delimiter="\t"))
        ciks = sorted({str(r["sec_cik"]).strip().zfill(10) for r in rows})
        for idx in (10, 14, 16, 31):
            c = ciks[idx]
            ann_yms = sorted(r["period_end_month"] for r in rows if str(r["sec_cik"]).strip().zfill(10) == c and r["form"] in ("10-K","10-K405","10-KSB","10-KT","20-F","40-F") and r["record_kind"]=="core_statement")
            print(f"CIK_idx={idx}: core_statement 10-K end_months = {ann_yms}")


def check_l8298_corroborate_layer4_macro_and_sec() -> None:
    """Transcript line L8298 (tool call #0): Corroborate key Layer 4 subagent findings on disk."""
    with _cwd_repo_root():
        import csv, json, zipfile
        from pathlib import Path

        root = Path("Final Project/AI-designed Investment Models/Data Downloads/Pipeline data")
        # 1. Check distinct cutoff_2018_pair_role values & 2026-09..11 BIS/DSR wipeout in aligned_tier2_train.tsv
        roles = {}
        bis_by_m = {}
        with (root / "processed/aligned_base/aligned_tier2_train.tsv").open() as f:
            for r in csv.DictReader(f, delimiter="\t"):
                if r["horizon_months"] == "1":
                    roles[r["cutoff_2018_pair_role"]] = roles.get(r["cutoff_2018_pair_role"], 0) + 1
                    bm = r["buy_month"]
                    if "2026-07" <= bm <= "2026-11":
                        d = bis_by_m.setdefault(bm, [0, 0, 0])
                        d[0] += 1
                        if r.get("bis_credit_priv_gdp_adj_a"): d[1] += 1
                        if r.get("us_fed_dsr_pct"): d[2] += 1
        print("cutoff_2018_pair_role (h=1):", roles)
        print("2026-07..11 (tot, bis_credit, us_fed_dsr):", sorted(bis_by_m.items()))

        # 2. Check Tier 2 post-split share leakage count on disk & Tier 1 post-split count & 44 filed_date mismatches
        sec_by_eid = {}
        with (root / "processed/aligned_base/sec_fundamentals_train.tsv").open() as f:
            for r in csv.DictReader(f, delimiter="\t"):
                sec_by_eid.setdefault(r["entity_id"], []).append(r)

        # Check actual shares_outstanding earliest filed_date in companyfacts.zip for those 36 CIKs
        ciks = {r["entity_id"]: str(r["sec_cik"]).strip().zfill(10) for rs in sec_by_eid.values() for r in rs}
        stale_filed = 0
        drop_10x = 0
        with zipfile.ZipFile(root / "raw/sec_bulk/companyfacts.zip") as zf:
            for eid, rs in sec_by_eid.items():
                doc = json.loads(zf.read(f"CIK{ciks[eid]}.json"))
                # map (end, form, round(val,2)) -> min(filed)
                sh_min_f = {}
                for tax, tag in (("dei","EntityCommonStockSharesOutstanding"),("us-gaap","CommonStockSharesOutstanding"),("us-gaap","WeightedAverageNumberOfSharesOutstandingBasic"),("ifrs-full","NumberOfSharesIssued"),("ifrs-full","WeightedAverageShares"),("ifrs-full","AdjustedWeightedAverageShares")):
                    for ob in ((doc.get("facts",{}).get(tax,{}).get(tag,{}).get("units",{}).get("shares")) or []):
                        fraw = str(ob.get("form") or "").upper().replace("/A","")
                        k = (str(ob.get("end") or ""), fraw, round(float(ob["val"]), 2))
                        fd = str(ob.get("filed") or "")
                        if fd and (k not in sh_min_f or fd < sh_min_f[k]):
                            sh_min_f[k] = fd
                prev_sh = None
                for r in rs:
                    sv = r.get("shares_outstanding")
                    if sv:
                        v = float(sv)
                        fraw = r["form"]
                        k = (r["period_end"], fraw, round(v, 2))
                        mf = sh_min_f.get(k, "")
                        if mf and r["filed_date"] and mf > r["filed_date"]:
                            stale_filed += 1
                        if prev_sh and prev_sh > 0 and max(v/prev_sh, prev_sh/v) >= 8.0 and max(v/prev_sh, prev_sh/v) < 50.0:
                            drop_10x += 1
                        prev_sh = v
        print(f"sec_stale_filed_date_on_shares={stale_filed} non_split_checked_8x_to_50x_jumps={drop_10x}")


def check_l8304_corroborate_layer4_cpi_and_unit_rebound() -> None:
    """Transcript line L8304 (tool call #1): Independently verify Layer 4 subagent findings on disk."""
    with _cwd_repo_root():
        import csv, json
        from pathlib import Path
        root = Path("Final Project/AI-designed Investment Models/Data Downloads/Pipeline data")
        # 1. Verify 2026-10 vs 2026-11 deflation_tier drop for US/XM/HK/CN in macro_monthly_panel.tsv
        with (root / "processed/aligned_base/macro_monthly_panel.tsv").open() as f:
            mp = {(r["economy_iso2"], r["month"]): r for r in csv.DictReader(f, delimiter="\t")}
        for iso in ("US", "XM", "HK", "CN", "TW"):
            print(iso, "2026-10:", mp[(iso,"2026-10")]["deflation_tier"], mp[(iso,"2026-10")]["deflator_to_2025_local_factor"],
                  "| 2026-11:", mp[(iso,"2026-11")]["deflation_tier"], mp[(iso,"2026-11")]["deflator_to_2025_local_factor"])
        print("US home_short_rate 1981-08 vs 1981-09:", mp[("US","1981-08")]["home_short_rate"], mp[("US","1981-08")]["home_yield_curve"],
              "|", mp[("US","1981-09")]["home_short_rate"], mp[("US","1981-09")]["home_yield_curve"])
        print("XM oecd_cli non-null:", sum(1 for (i,m), r in mp.items() if i=="XM" and r["oecd_cli_index"]),
              "XM gpr_home non-null:", sum(1 for (i,m), r in mp.items() if i=="XM" and r["gpr_home_country_index"]),
              "XM fixed_2025_ppp:", mp[("XM","2025-06")]["fixed_2025_ppp_per_usd"])

        # 2. Verify Tier 2 & Tier 1 post-split share leakage (split in (ym, filed_date] when sh_row filed_date > ym)
        sec = {}
        with (root / "processed/aligned_base/sec_fundamentals_train.tsv").open() as f:
            for r in csv.DictReader(f, delimiter="\t"):
                sec.setdefault(r["entity_id"], []).append(r)
        sym_map = {}
        with (root / "processed/entries_monthly.tsv").open() as f:
            for r in csv.DictReader(f, delimiter="\t"):
                if r["jurisdiction_exchange"] == "US":
                    sym_map[r["entity_id"]] = r["primary_symbol"].upper()
        splits = {}
        for eid, sym in sym_map.items():
            p = root / "raw/stage3_prices/av_us" / f"{sym}_splits.json"
            if p.is_file():
                splits[eid] = [(x["effective_date"], float(x["split_factor"])) for x in json.loads(p.read_text()).get("data", [])]
        # Count T2 buy_months where ALL available <=buy_ym share rows within 18m had filed_date > split_date > buy_ym-31
        def add_m(ym, d):
            y, m = divmod(int(ym[:4])*12 + int(ym[5:7]) - 1 + d, 12)
            return f"{y:04d}-{m+1:02d}"
        t2_leaks, t2_leak_cos = 0, set()
        with (root / "processed/aligned_base/aligned_tier2_train.tsv").open() as f:
            for r in csv.DictReader(f, delimiter="\t"):
                if r["jurisdiction_exchange"] != "US" or r["horizon_months"] != "1": continue
                eid, bm = r["entity_id"], r["buy_month"]
                sh_rs = [x for x in sec.get(eid, []) if x["shares_outstanding"] and x["period_end_month"] <= bm and add_m(x["period_end_month"], 18) >= bm]
                if not sh_rs: continue
                cap = f"{bm}-31"
                pit = [x for x in sh_rs if len(x["filed_date"]) >= 10 and x["filed_date"] <= cap]
                if pit: continue
                # Fallback row selected with filed_date > cap
                pick = max(sh_rs, key=lambda x: (x["period_end"], x["flow_duration_basis"] != "none_instant", x["form"] in {"10-K","10-K405","10-KSB","10-KT","20-F","40-F"}))
                fd = pick["filed_date"]
                if any(cap < sd <= fd and abs(sf - 1.0) > 0.05 for sd, sf in splits.get(eid, [])):
                    t2_leaks += 1
                    t2_leak_cos.add(eid)
        print(f"Verified T2 pit_sh fallback post-split leaks: {t2_leaks} buy_months across {len(t2_leak_cos)} US cos")

        # 3. Verify 9.52x zero-split share drop (100.5M -> 10.55M -> 100.6M)
        found_95x = 0
        for eid, rs in sec.items():
            if splits.get(eid): continue
            sh_seq = [(r["period_end"], float(r["shares_outstanding"])) for r in rs if r["shares_outstanding"]]
            for i in range(1, len(sh_seq)-1):
                p0, v0 = sh_seq[i-1]
                p1, v1 = sh_seq[i]
                p2, v2 = sh_seq[i+1]
                if v0 > 0 and v1 > 0 and v2 > 0 and (v0/v1 >= 8.0 and v2/v1 >= 8.0):
                    found_95x += 1
                    print(f"Zero-split ~10x drop+rebound confirmed: {p0}->{p1}->{p2} ratios={v0/v1:.2f}x, {v2/v1:.2f}x")
        print("Total zero-split >=8x drop+rebound anomalies:", found_95x)


def check_l8321_inspect_us_2025_10_and_2026_11_deflation_diff() -> None:
    """Transcript line L8321 (tool call #1): Inspect US 2025-10 and 2026-11 deflation diff."""
    with _cwd_repo_root():
        import csv
        from pathlib import Path
        base = Path("Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/processed")
        for label, p in [
            ("baseline_32226b4", base / "backups/EXPENDABLE_REDUNDANT_DERIVED/baseline_32226b4/aligned_base/macro_monthly_panel.tsv"),
            ("pre_sync", base / "backups/EXPENDABLE_REDUNDANT_DERIVED/2026-12-15_pre_sync_and_fix/aligned_base/macro_monthly_panel.tsv"),
            ("current", base / "aligned_base/macro_monthly_panel.tsv"),
        ]:
            with p.open(encoding="utf-8") as fh:
                for r in csv.DictReader(fh, delimiter="\t"):
                    if r["economy_iso2"] == "US" and r["month"] in ("2025-09", "2025-10", "2025-11", "2026-10", "2026-11"):
                        print(label, r["month"], "tier=", r["deflation_tier"], "flag=", r["deflation_method_flag"], "defl=", r["deflator_to_2025_local_factor"], "home_cs=", r["home_credit_spread"], "us3m=", r["us_3m_tbill_yield"])


def check_l8327_verify_fed_h15_xml_basis_metadata() -> None:
    """Transcript line L8327 (tool call #1): Verify Fed H.15 XML basis metadata."""
    with _cwd_repo_root():
        import zipfile, xml.etree.ElementTree as ET
        from pathlib import Path
        zp = Path("Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/raw/stage4_macro/fed_ddp_H15.zip")
        with zipfile.ZipFile(zp) as zf:
            xml_name = [n for n in zf.namelist() if n.endswith(".xml")][0]
            with zf.open(xml_name) as fh:
                for ev, elem in ET.iterparse(fh, events=("end",)):
                    if elem.tag.endswith("Series"):
                        sn = elem.attrib.get("SERIES_NAME", "")
                        if sn in ("RIFSPPNAAD90_N.M", "RIFSPPFAAD90_N.M", "RIFSGFSM03_N.M", "RIFLGFCM03_N.M", "RIFLGFCY10_N.M"):
                            print(sn, elem.attrib)
                            for ch in elem:
                                if ch.tag.endswith("Annotations"):
                                    for a in ch:
                                        print("  ann:", [(c.tag.split("}")[-1], c.text) for c in a])
                        elem.clear()


def check_l8330_compare_us_cp_spreads_cmt_vs_discount() -> None:
    """Transcript line L8330 (tool call #1): Compare US CP spreads under CMT vs discount basis."""
    with _cwd_repo_root():
        import csv
        from pathlib import Path
        p = Path("Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/processed/aligned_base/macro_monthly_panel.tsv")
        neg_nf = pos_nf = neg_f = pos_f = 0
        with p.open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                if r["economy_iso2"] != "US": continue
                if r["us_cp_3m_nonfin_spread"]:
                    v = float(r["us_cp_3m_nonfin_spread"])
                    if v < 0: neg_nf += 1
                    else: pos_nf += 1
                if r["us_cp_3m_fin_spread"]:
                    v = float(r["us_cp_3m_fin_spread"])
                    if v < 0: neg_f += 1
                    else: pos_f += 1
        print("current (vs 3M CMT): nonfin neg/pos=", neg_nf, pos_nf, "fin neg/pos=", neg_f, pos_f)

        pb = Path("Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/processed/backups/EXPENDABLE_REDUNDANT_DERIVED/2026-12-15_pre_sync_and_fix/aligned_base/macro_monthly_panel.tsv")
        neg_nf = pos_nf = neg_f = pos_f = 0
        with pb.open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                if r["economy_iso2"] != "US": continue
                if r["us_cp_3m_nonfin_spread"]:
                    v = float(r["us_cp_3m_nonfin_spread"])
                    if v < 0: neg_nf += 1
                    else: pos_nf += 1
                if r["us_cp_3m_fin_spread"]:
                    v = float(r["us_cp_3m_fin_spread"])
                    if v < 0: neg_f += 1
                    else: pos_f += 1
        print("pre_sync (vs 3M disc TB): nonfin neg/pos=", neg_nf, pos_nf, "fin neg/pos=", neg_f, pos_f)


def check_l8343_corroborate_split_leak_and_public_float_lag() -> None:
    """Transcript line L8343 (tool call #1): Corroborate Layer 4 split leak and public float lag."""
    with _cwd_repo_root():
        import csv, json, math
        from pathlib import Path

        PROC = Path("Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/processed")
        RAW = Path("Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/raw")

        eid_to_sym = {}
        with (PROC / "locks/entity_master_v1.tsv").open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                if r["side"] == "train_company" and r["jurisdiction_exchange"] == "US":
                    eid_to_sym[r["entity_id"]] = r["primary_symbol"].upper()

        splits_by_eid = {}
        for eid, sym in eid_to_sym.items():
            p = RAW / "stage3_prices/av_us" / f"{sym}_splits.json"
            if p.is_file():
                d = json.loads(p.read_text(encoding="utf-8")).get("data") or []
                evs = []
                for x in d:
                    dt = str(x.get("effective_date") or "")[:10]
                    sf = float(x.get("split_factor") or 1.0)
                    if dt and sf > 0 and abs(sf - 1.0) > 1e-9:
                        evs.append((dt, sf))
                if evs:
                    splits_by_eid[eid] = sorted(evs)

        sec_by_eid = {}
        with (PROC / "aligned_base/sec_fundamentals_train.tsv").open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                sec_by_eid.setdefault(r["entity_id"], []).append(r)

        def mdiff(a, b): return (int(a[:4]) - int(b[:4])) * 12 + (int(a[5:7]) - int(b[5:7]))

        def select_sh(funds, ym, mode):
            cands = [f for f in funds if f.get("shares_outstanding") and float(f["shares_outstanding"]) > 0 and f["period_end_month"] <= ym and 0 <= mdiff(ym, f["period_end_month"]) <= 18]
            if not cands: return None
            if mode == "tier2_option_b":
                cap = f"{ym}-31"
                pit = [f for f in cands if f.get("filed_date") and f["filed_date"] <= cap]
                if pit:
                    return max(pit, key=lambda f: (f["period_end"], f["filed_date"], f["form"]))
            return max(cands, key=lambda f: (f["period_end"], f["filed_date"], f["form"]))

        t1_leak_months = 0; t1_leak_mcap = 0; t1_leak_eids = set()
        with (PROC / "aligned_base/aligned_tier1_train.tsv").open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                eid = r["entity_id"]
                if eid not in splits_by_eid: continue
                ym = r["month"]
                fsh = select_sh(sec_by_eid.get(eid, []), ym, "tier1")
                if not fsh or not fsh.get("filed_date"): continue
                cap = f"{ym}-31"; fd = fsh["filed_date"]
                if fd > cap and any(cap < sd <= fd for sd, _ in splits_by_eid[eid]):
                    t1_leak_months += 1; t1_leak_eids.add(eid)
                    if r.get("real_2025_usd_mcap_fx"): t1_leak_mcap += 1

        t2_leak_months = 0; t2_leak_mcap = 0; t2_leak_eids = set()
        with (PROC / "aligned_base/aligned_tier2_train.tsv").open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                if r["horizon_months"] != "1": continue
                eid = r["entity_id"]
                if eid not in splits_by_eid: continue
                ym = r["buy_month"]
                fsh = select_sh(sec_by_eid.get(eid, []), ym, "tier2_option_b")
                if not fsh or not fsh.get("filed_date"): continue
                cap = f"{ym}-31"; fd = fsh["filed_date"]
                if fd > cap and any(cap < sd <= fd for sd, _ in splits_by_eid[eid]):
                    t2_leak_months += 1; t2_leak_eids.add(eid)
                    if r.get("real_2025_usd_mcap_fx"): t2_leak_mcap += 1

        macro = {}
        with (PROC / "aligned_base/macro_monthly_panel.tsv").open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                if r["deflator_to_2025_local_factor"]:
                    macro[(r["economy_iso2"], r["month"])] = float(r["deflator_to_2025_local_factor"])

        pf_max_pct_err = 0.0; pf_lag_gt12_t1 = 0
        with (PROC / "aligned_base/aligned_tier1_train.tsv").open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                eid = r["entity_id"]
                if eid not in eid_to_sym or not r.get("real_2025_usd_public_float"): continue
                ym = r["month"]
                pfs = [f for f in sec_by_eid.get(eid, []) if f.get("public_float") and float(f["public_float"]) > 0 and f["period_end_month"] <= ym and 0 <= mdiff(ym, f["period_end_month"]) <= 18]
                if not pfs: continue
                pf = max(pfs, key=lambda f: (f["period_end"], f["filed_date"]))
                if mdiff(ym, pf["period_end_month"]) > 12: pf_lag_gt12_t1 += 1
                d_cur = macro.get(("US", ym)); d_pe = macro.get(("US", pf["period_end_month"]))
                if d_cur and d_pe and (pf.get("currency") or "USD") == "USD":
                    pf_max_pct_err = max(pf_max_pct_err, abs(d_cur / d_pe - 1.0) * 100.0)

        print(json.dumps({
            "tier1_post_split_share_leak": {"months": t1_leak_months, "nonblank_mcap_months": t1_leak_mcap, "us_cos": len(t1_leak_eids)},
            "tier2_h1_post_split_share_leak": {"months": t2_leak_months, "nonblank_mcap_months": t2_leak_mcap, "us_cos": len(t2_leak_eids)},
            "public_float_deflation_lag": {"t1_lag_gt12m_rows": pf_lag_gt12_t1, "max_cpi_pct_err": round(pf_max_pct_err, 2)},
        }, indent=2))


def check_l8348_verify_layer1_targets_and_stage_d_parity() -> None:
    """Transcript line L8348 (tool call #0): Verify Layer 1 targets and Stage D parity."""
    with _cwd_repo_root():
        import csv, json, math, random, statistics
        from pathlib import Path

        PROC = Path("Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/processed")
        entries = {}
        us_eids = set()
        tw_eids = set()
        with (PROC / "entries_monthly.tsv").open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                if r.get("side") != "train_company": continue
                eid = r["entity_id"]
                entries.setdefault(eid, {})[r["month"]] = r
                if r["jurisdiction_exchange"] == "US": us_eids.add(eid)
                elif r["jurisdiction_exchange"] == "TW": tw_eids.add(eid)
        rng = random.Random(20261211)
        tw_sample = set(rng.sample(sorted(tw_eids), 20))
        check_eids = us_eids | tw_sample

        def add_m(ym, k):
            y, m = int(ym[:4]), int(ym[5:7])
            tot = y * 12 + (m - 1) + k
            return f"{tot // 12:04d}-{tot % 12 + 1:02d}"

        t1_chk = t1_mis = t1_mask_rows_unmasked = t1_mask_rows_total = 0
        t1_max_err = 0.0
        with (PROC / "aligned_base/aligned_tier1_train.tsv").open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                eid, ym = r["entity_id"], r["month"]
                if r.get("fund_tier1_masked_2018") == "period_ends_after_cutoff":
                    t1_mask_rows_total += 1
                    if r.get("roa") or r.get("book_to_market") or r.get("operating_margin"):
                        t1_mask_rows_unmasked += 1
                if eid not in check_eids or r["target_status"] != "observed_full_month": continue
                er = entries[eid].get(ym)
                prev_er = entries[eid].get(add_m(ym, -1))
                if not er or not prev_er or not prev_er.get("adj_close"): continue
                anch = float(prev_er["adj_close"])
                hi, lo = float(er["adj_high"]), float(er["adj_low"])
                yh, yl = math.log(hi / anch), math.log(lo / anch)
                mv, wv = 0.5 * (yh + yl), yh - yl
                err = max(abs(yh - float(r["y_high"])), abs(yl - float(r["y_low"])), abs(mv - float(r["m_direction"])), abs(wv - float(r["w_gap"])))
                t1_chk += 1
                t1_max_err = max(t1_max_err, err)
                if err > 2e-5: t1_mis += 1

        t2_chk = t2_mis = 0
        t2_max_err = 0.0
        t2_by_h = {}
        q1_obs = {}
        by_co_mw = {}
        with (PROC / "aligned_base/aligned_tier2_train.tsv").open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                eid, bym, h = r["entity_id"], r["buy_month"], int(r["horizon_months"])
                if h == 1 and r["target_status"] == "observed_full_month" and r.get("cutoff_2018_pair_role") == "in_cutoff_train_pair" and r.get("m_direction") and r.get("w_gap"):
                    sid = r["sampling_stratum_id"]
                    q1_obs.setdefault(sid, set()).add(eid)
                    by_co_mw.setdefault((sid, eid), []).append((float(r["m_direction"]), float(r["w_gap"])))
                if eid not in check_eids or r["target_status"] != "observed_full_month": continue
                b_er = entries[eid].get(bym)
                s_er = entries[eid].get(add_m(bym, h))
                if not b_er or not s_er or not b_er.get("adj_close"): continue
                anch = float(b_er["adj_close"])
                hi, lo = float(s_er["adj_high"]), float(s_er["adj_low"])
                yh, yl = math.log(hi / anch), math.log(lo / anch)
                mv, wv = 0.5 * (yh + yl), yh - yl
                err = max(abs(yh - float(r["y_high"])), abs(yl - float(r["y_low"])), abs(mv - float(r["m_direction"])), abs(wv - float(r["w_gap"])))
                t2_chk += 1
                t2_by_h[h] = t2_by_h.get(h, 0) + 1
                t2_max_err = max(t2_max_err, err)
                if err > 2e-5: t2_mis += 1

        em_train = {}
        with (PROC / "locks/entity_master_v1.tsv").open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                if r["side"] == "train_company":
                    em_train[r["sampling_stratum_id"]] = em_train.get(r["sampling_stratum_id"], 0) + 1
        for sk in [k for k in em_train if k.startswith("S05")]:
            em_train[sk] = 161
        obs_c = {s: len(v) for s, v in q1_obs.items() if v}
        sum_w = sum(em_train[s] for s in obs_c)
        sum_w2 = sum((em_train[s] ** 2) / obs_c[s] for s in obs_c)
        neff = (sum_w ** 2) / sum_w2
        frame_neff = (sum_w / sum(em_train.values())) * neff

        co_means = {}
        for (sid, eid), pts in by_co_mw.items():
            co_means.setdefault(sid, []).append((sum(p[0] for p in pts)/len(pts), sum(p[1] for p in pts)/len(pts)))
        raw_s = {}
        for sid, pts in co_means.items():
            if len(pts) >= 2:
                mm = sum(p[0] for p in pts)/len(pts); mw = sum(p[1] for p in pts)/len(pts)
                vm = sum((p[0]-mm)**2 for p in pts)/(len(pts)-1); vw = sum((p[1]-mw)**2 for p in pts)/(len(pts)-1)
                raw_s[sid] = math.sqrt(vm + vw)
        s_vals = sorted(raw_s.values())
        print(json.dumps({
            "tier1_targets": {"checked": t1_chk, "mismatches": t1_mis, "max_err": float(f"{t1_max_err:.3e}")},
            "tier2_targets": {"checked": t2_chk, "by_h": t2_by_h, "mismatches": t2_mis, "max_err": float(f"{t2_max_err:.3e}")},
            "tier1_fund_masked_2018": {"flagged_rows": t1_mask_rows_total, "unmasked_feature_rows": t1_mask_rows_unmasked},
            "stage_d_q1_3a_kish": {"n_eff_kish": round(neff, 6), "frame_effective_n": round(frame_neff, 6), "obs_strata": len(obs_c)},
            "stage_d_eb_sh": {"n_strata_ge2": len(raw_s), "grand_median_s_raw": round(statistics.median(s_vals), 6), "dispersion_ratio": round(s_vals[-1]/s_vals[0], 4)},
        }, indent=2))
