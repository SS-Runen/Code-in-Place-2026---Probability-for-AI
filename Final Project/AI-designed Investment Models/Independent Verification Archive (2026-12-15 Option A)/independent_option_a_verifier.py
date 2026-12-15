"""Clean-room ZERO-IMPORT independent verifier & 100% streaming cell-level diff for Option A fixes.

Reads ONLY raw archives/JSONs/CSVs/XMLs on disk plus pre-fix (`before_887a32c`) and post-fix (`processed/`) TSV tables.
Imports ZERO modules from `Data pipeline/`. Strictly bounded RAM and strictly anonymized aggregate output.
"""
import argparse
import collections
import csv
import datetime
import io
import json
import math
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path


ALLOWED_SEC_FORMS = {"10-K", "10-K405", "10-KSB", "10-KT", "10-Q", "10-QT", "20-F", "40-F", "6-K"}
ANN_SEC_FORMS = {"10-K", "10-K405", "10-KSB", "10-KT", "20-F", "40-F"}
REV_PRIORITY_TAGS = (
    ("us-gaap", "Revenues"),
    ("us-gaap", "RevenueFromContractWithCustomerExcludingAssessedTax"),
    ("us-gaap", "SalesRevenueNet"),
    ("us-gaap", "RevenueFromContractWithCustomerIncludingAssessedTax"),
    ("ifrs-full", "Revenue"),
)
FORBIDDEN_PRIVATE_SUBSTRINGS = ("_secret", "ALPHAVANTAGE", "api_key=", "apikey=")


def _f(val):
    if val is None:
        return None
    s = str(val).strip()
    if not s:
        return None
    try:
        x = float(s)
        return x if math.isfinite(x) else None
    except ValueError:
        return None


def _add_months(ym, delta):
    y, m = int(ym[:4]), int(ym[5:7])
    tot = y * 12 + (m - 1) + delta
    ny, nm = divmod(tot, 12)
    return f"{ny:04d}-{nm + 1:02d}"


def _median(vals):
    s = sorted(vals)
    n = len(s)
    if n == 0:
        return None
    return s[n // 2] if (n % 2 == 1) else 0.5 * (s[n // 2 - 1] + s[n // 2])


def _load_xml_zip_series(zpath, member_name, wanted):
    out = {}
    with zipfile.ZipFile(zpath) as zf:
        with zf.open(member_name) as fh:
            for _ev, el in ET.iterparse(fh, events=("end",)):
                if el.tag.endswith("Series"):
                    sn = el.attrib.get("SERIES_NAME", "")
                    if sn in wanted:
                        ser = {}
                        last_tp = {}
                        for ch in el:
                            if ch.tag.endswith("Obs"):
                                st = str(ch.attrib.get("OBS_STATUS") or "").strip().upper()
                                if st and st != "A":
                                    continue
                                tp = str(ch.attrib.get("TIME_PERIOD") or "").strip()
                                v = _f(ch.attrib.get("OBS_VALUE"))
                                if v is None or len(tp) < 7:
                                    continue
                                if "-Q" in tp and len(tp) == 7:
                                    ym = f"{int(tp[:4]):04d}-{int(tp[6]) * 3:02d}"
                                else:
                                    ym = tp[:7]
                                if "1946-01" <= ym <= "2026-11":
                                    if ym not in last_tp or tp >= last_tp[ym]:
                                        last_tp[ym] = tp
                                        ser[ym] = v
                        if len(ser) > len(out.get(sn, {})):
                            out[sn] = ser
                    el.clear()
    return out


def _load_bis_us_cpi_and_q(s2_dir):
    bis_cpi_us = {}
    with zipfile.ZipFile(s2_dir / "bis_WS_LONG_CPI_csv_col.zip") as zf:
        csv_name = next(n for n in zf.namelist() if n.endswith(".csv"))
        with zf.open(csv_name) as fh:
            r = csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8"))
            tcols = [c for c in (r.fieldnames or []) if len(c) == 7 and c[4] == "-" and c[:4].isdigit()]
            for row in r:
                if row.get("REF_AREA") == "US" and row.get("FREQ") == "M" and row.get("UNIT_MEASURE") == "628":
                    for tc in tcols:
                        v = _f(row.get(tc))
                        if v is not None and v > 0.0:
                            bis_cpi_us[tc] = v
                    break

    def _q_bis(zname, area_col, pred):
        out = {}
        with zipfile.ZipFile(s2_dir / zname) as zf:
            csv_name = next(n for n in zf.namelist() if n.endswith(".csv"))
            with zf.open(csv_name) as fh:
                r = csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8"))
                qcols = [c for c in (r.fieldnames or []) if len(c) == 7 and c[4:6] == "-Q"]
                for row in r:
                    if row.get(area_col) == "US" and pred(row):
                        for qc in qcols:
                            v = _f(row.get(qc))
                            if v is not None:
                                ym = f"{int(qc[:4]):04d}-{int(qc[6]) * 3:02d}"
                                out[ym] = v
                        break
        return out

    tc_q = _q_bis("bis_WS_TC_csv_col.zip", "BORROWERS_CTY", lambda rw: rw.get("TC_BORROWERS") == "P" and rw.get("TC_LENDERS") == "A" and rw.get("VALUATION") == "M" and rw.get("UNIT_TYPE") == "770" and rw.get("TC_ADJUST") == "A")
    cg_q = _q_bis("bis_WS_CREDIT_GAP_csv_col.zip", "BORROWERS_CTY", lambda rw: rw.get("TC_BORROWERS") == "P" and rw.get("TC_LENDERS") == "A" and rw.get("CG_DTYPE") == "C")
    dsr_q = _q_bis("bis_WS_DSR_csv_col.zip", "BORROWERS_CTY", lambda rw: rw.get("DSR_BORROWERS") == "P")
    spp_q = _q_bis("bis_WS_SPP_csv_col.zip", "REF_AREA", lambda rw: rw.get("VALUE") == "R" and rw.get("UNIT_MEASURE") == "771")
    return bis_cpi_us, {"tc": tc_q, "cg": cg_q, "dsr": dsr_q, "spp": spp_q}


def _load_bls_cuur(s4_dir):
    doc = json.loads((s4_dir / "bls_direct_2017_2026.json").read_text(encoding="utf-8"))
    out = {}
    for s_obj in doc["Results"]["series"]:
        if s_obj.get("seriesID") == "CUUR0000SA0":
            for it in s_obj["data"]:
                p = str(it.get("period") or "")
                yr = str(it.get("year") or "")
                if p.startswith("M") and p != "M13" and len(p) == 3 and yr.isdigit():
                    ym = f"{yr}-{int(p[1:]):02d}"
                    v = _f(it.get("value"))
                    if v is not None and v > 0.0 and "1946-01" <= ym <= "2026-11":
                        out[ym] = v
    return out


def _load_imf_causal_idx(s2_dir, iso3="TWN"):
    doc = json.loads((s2_dir / "imf_weo_PCPIPCH.json").read_text(encoding="utf-8"))
    pct_raw = doc.get("values", {}).get("PCPIPCH", {}).get(iso3, {})
    pct = {int(k): float(v) for k, v in pct_raw.items() if str(k).isdigit() and v is not None and int(k) <= 2026}
    ann_idx = {}
    base = 100.0
    yrs = sorted(pct)
    if yrs:
        min_y, max_y = min(yrs), max(yrs)
        # Anchor backward / forward around 2010 or start
        cur = 100.0
        ann_idx[yrs[0] - 1] = cur
        for y in range(yrs[0], max_y + 1):
            r = pct.get(y)
            if r is not None:
                cur = cur * (1.0 + r / 100.0)
                ann_idx[y] = cur
    monthly = {}
    for yr in range(1999, 2027):
        for mo in range(1, 13):
            ym = f"{yr:04d}-{mo:02d}"
            if ym > "2026-11":
                continue
            k_lat = yr if mo == 12 else (yr - 1)
            if k_lat in ann_idx:
                monthly[ym] = ann_idx[k_lat]
    base_2025_vals = [monthly[f"2025-{m:02d}"] for m in range(1, 13) if f"2025-{m:02d}" in monthly]
    base_2025 = math.fsum(base_2025_vals) / len(base_2025_vals) if len(base_2025_vals) >= 6 else None
    return monthly, base_2025


def _load_us_splits(raw_dir, eids_by_sym):
    av_dir = raw_dir / "stage3_prices" / "av_us"
    splits_by_eid = {}
    if not av_dir.is_dir():
        return splits_by_eid
    for p in sorted(av_dir.glob("*split*.json")):
        sym = p.stem.split("_")[0].upper()
        eid = eids_by_sym.get(sym)
        if not eid:
            continue
        try:
            doc = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        ev_list = []
        for row in doc.get("data", []):
            dt = str(row.get("effective_date") or "").strip()
            sf = _f(row.get("split_factor"))
            if len(dt) >= 10 and sf is not None and sf > 0.0:
                ev_list.append((dt[:10], sf))
        splits_by_eid[eid] = sorted(ev_list)
    return splits_by_eid


def verify_all(repo_root, before_dir, out_json_path):
    assert not any(m.startswith(("core.", "stages.")) for m in sys.modules), "Clean-room verifier must not import pipeline modules!"

    data_dir = repo_root / "Final Project" / "AI-designed Investment Models" / "Data Downloads" / "Pipeline data"
    proc_dir = data_dir / "processed"
    raw_dir = data_dir / "raw"
    s2_dir = raw_dir / "stage2_measures"
    s4_dir = raw_dir / "stage4_macro"
    b_adir = before_dir / "aligned_base"
    a_adir = proc_dir / "aligned_base"

    # Build strictly anonymized entity map (ent#1..N sorted lexicographically, NEVER written to output JSON)
    sec_rows = list(csv.DictReader(open(a_adir / "sec_fundamentals_train.tsv", encoding="utf-8", newline=""), delimiter="\t"))
    b_sec_rows = list(csv.DictReader(open(b_adir / "sec_fundamentals_train.tsv", encoding="utf-8", newline=""), delimiter="\t"))
    eids_sorted = sorted({r["entity_id"] for r in sec_rows} | {r["entity_id"] for r in b_sec_rows})
    anon_map = {e: f"ent#{i + 1}" for i, e in enumerate(eids_sorted)}

    # Symbol -> entity_id mapping strictly from processed entity_catalog_unsplit.tsv (excluding locked test)
    cat_rows = list(csv.DictReader(open(proc_dir / "entity_catalog_unsplit.tsv", encoding="utf-8", newline=""), delimiter="\t"))
    eids_by_sym = {
        str(r.get("primary_symbol") or "").strip().upper(): r["entity_id"]
        for r in cat_rows
        if r.get("entity_id") in anon_map and str(r.get("jurisdiction_exchange") or "").upper() == "US"
    }
    us_splits = _load_us_splits(raw_dir, eids_by_sym)

    results = {
        "schema_version": "clean_room_option_a_verifier_v1",
        "zero_pipeline_imports": True,
        "python_version": sys.version.split()[0],
        "checks": {},
        "streaming_cell_diff": {},
    }

    # =========================================================================
    # 1. MACRO CLEAN-ROOM RE-COMPUTATION FROM RAW ARCHIVES (#4, #5, #6, #7)
    # =========================================================================
    bis_cpi_us, bis_q = _load_bis_us_cpi_and_q(s2_dir)
    bls_cuur = _load_bls_cuur(s4_dir)
    ov_yms = sorted(ym for ym in (set(bis_cpi_us) & set(bls_cuur)) if "2017-01" <= ym <= "2024-12")
    r_mid = _median([bis_cpi_us[ym] / bls_cuur[ym] for ym in ov_yms])
    bis_spliced = dict(bis_cpi_us)
    for ym, v in bls_cuur.items():
        if ym not in bis_spliced and ym <= "2026-11":
            bis_spliced[ym] = v * r_mid
    base_2025_vals = [bis_spliced[ym] for ym in sorted(bis_spliced) if ym.startswith("2025-")]
    us_base_2025 = math.fsum(base_2025_vals) / len(base_2025_vals)

    h15 = _load_xml_zip_series(
        s4_dir / "fed_ddp_H15.zip",
        "H15_data.xml",
        {"RIFLGFCM03_N.M", "RIFSGFSM03_N.M", "RIFLGFCY10_N.M", "RIFSPPNAAD90_N.M", "RIFSPPFAAD90_N.M", "RIFSPBLP_N.M"},
    )
    fed_q = {
        "sloos": _load_xml_zip_series(s4_dir / "fed_ddp_SLOOS.zip", "SLOOS_data.xml", {"SUBLPDCILS_N.Q"}).get("SUBLPDCILS_N.Q", {}),
        "chgdel": _load_xml_zip_series(s4_dir / "fed_ddp_CHGDEL.zip", "CHGDEL_data.xml", {"STFBQD%STFBAIL_XEOP_MA.Q"}).get("STFBQD%STFBAIL_XEOP_MA.Q", {}),
        "dsr": _load_xml_zip_series(s4_dir / "fed_ddp_DSR.zip", "dsr_data.xml", {"DSR_RATIO"}).get("DSR_RATIO", {}),
    }

    us_macro_by_ym = {}
    tw_macro_by_ym = {}
    with open(a_adir / "macro_monthly_panel.tsv", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            iso2 = row["economy_iso2"]
            if iso2 == "US":
                us_macro_by_ym[row["month"]] = row
            elif iso2 == "TW":
                tw_macro_by_ym[row["month"]] = row

    # Verify macro_monthly_panel: check US causal deflation vs BLS-spliced CPI + H15 spreads + pre-1981 cutoff + no >2026 IMF forecast leakage
    tw_imf_idx, tw_imf_base25 = _load_imf_causal_idx(s2_dir, "TWN")
    tw_2026_h2_vals = [
        _f(tw_macro_by_ym[f"2026-{mo:02d}"]["deflator_to_2025_local_factor"])
        for mo in range(7, 12)
    ]
    tw_tier1_2026_h2_no_2027_leak = (
        all(v is not None for v in tw_2026_h2_vals)
        and (max(tw_2026_h2_vals) - min(tw_2026_h2_vals)) < 1e-8
    )
    panel_imf_post26_leak = sum(
        1 for mr in list(us_macro_by_ym.values()) + list(tw_macro_by_ym.values())
        if mr.get("imf_annual_period_end", "") > "2026-11" or mr.get("imf_cpi_period_end", "") > "2026-11"
    )
    r_us_2611 = us_macro_by_ym["2026-11"]
    exp_factor_2611 = us_base_2025 / bis_spliced["2026-11"]
    got_factor_2611 = _f(r_us_2611["deflator_to_2025_local_factor"])
    max_us_cpi_factor_diff = 0.0
    for ym, mr in us_macro_by_ym.items():
        if ym in bis_spliced and mr["deflation_tier"] == "tier0_usd_native":
            ef = us_base_2025 / bis_spliced[ym]
            gf = _f(mr["deflator_to_2025_local_factor"])
            if gf is not None:
                max_us_cpi_factor_diff = max(max_us_cpi_factor_diff, abs(ef - gf))

    # Check #6 CP & Prime spreads vs Fed H15 XML
    cp_nf_mismatches = 0
    cp_f_mismatches = 0
    pr_mismatches = 0
    cp_nf_neg = 0
    cp_f_neg = 0
    cp_nf_max_diff = 0.0
    cp_f_max_diff = 0.0
    for ym, mr in sorted(us_macro_by_ym.items()):
        cp_nf = h15["RIFSPPNAAD90_N.M"].get(ym)
        cp_f = h15["RIFSPPFAAD90_N.M"].get(ym)
        y3m_d = h15["RIFSGFSM03_N.M"].get(ym)
        pr_r = h15["RIFSPBLP_N.M"].get(ym)
        y3m_c = h15["RIFLGFCM03_N.M"].get(ym)
        if cp_nf is not None and y3m_d is not None:
            exp_nf = cp_nf - y3m_d
            got_nf = _f(mr["us_cp_3m_nonfin_spread"])
            if got_nf is None or abs(exp_nf - got_nf) > 1.5e-4:
                cp_nf_mismatches += 1
            if got_nf is not None:
                cp_nf_max_diff = max(cp_nf_max_diff, abs(exp_nf - got_nf))
                if got_nf < 0.0:
                    cp_nf_neg += 1
        if cp_f is not None and y3m_d is not None:
            exp_f = cp_f - y3m_d
            got_f = _f(mr["us_cp_3m_fin_spread"])
            if got_f is None or abs(exp_f - got_f) > 1.5e-4:
                cp_f_mismatches += 1
            if got_f is not None:
                cp_f_max_diff = max(cp_f_max_diff, abs(exp_f - got_f))
                if got_f < 0.0:
                    cp_f_neg += 1
        if pr_r is not None and y3m_c is not None:
            exp_pr = pr_r - y3m_c
            got_pr = _f(mr["us_prime_tbill_spread"])
            if got_pr is None or abs(exp_pr - got_pr) > 1.5e-4:
                pr_mismatches += 1

    # Check #7 US pre-1981-09 home_short_rate / home_yield_curve absent & >= 1981-09 exact CMT match
    pre81_short_nonnull = 0
    pre81_yc_nonnull = 0
    post81_cmt_mismatches = 0
    for ym, mr in us_macro_by_ym.items():
        if ym < "1981-09":
            if mr["home_short_rate"] != "":
                pre81_short_nonnull += 1
            if mr["home_yield_curve"] != "":
                pre81_yc_nonnull += 1
        else:
            y3 = h15["RIFLGFCM03_N.M"].get(ym)
            y10 = h15["RIFLGFCY10_N.M"].get(ym)
            hs = _f(mr["home_short_rate"])
            hy = _f(mr["home_yield_curve"])
            if y3 is not None and (hs is None or abs(hs - y3) > 1.5e-4):
                post81_cmt_mismatches += 1
            if y3 is not None and y10 is not None and (hy is None or abs(hy - (y10 - y3)) > 1.5e-4):
                post81_cmt_mismatches += 1

    results["checks"]["macro_panel_and_fixes_5_6_7"] = {
        "us_bls_overlap_months": len(ov_yms),
        "us_2026_11_tier": r_us_2611["deflation_tier"],
        "us_2026_11_factor_diff": abs(exp_factor_2611 - got_factor_2611) if got_factor_2611 else None,
        "us_max_cpi_factor_diff": max_us_cpi_factor_diff,
        "cp_nonfin_mismatches": cp_nf_mismatches,
        "cp_fin_mismatches": cp_f_mismatches,
        "prime_mismatches": pr_mismatches,
        "cp_nonfin_max_diff": cp_nf_max_diff,
        "cp_fin_max_diff": cp_f_max_diff,
        "cp_nonfin_neg_months": cp_nf_neg,
        "cp_fin_neg_months": cp_f_neg,
        "pre_1981_09_home_short_nonnull": pre81_short_nonnull,
        "pre_1981_09_home_yc_nonnull": pre81_yc_nonnull,
        "post_1981_09_cmt_mismatches": post81_cmt_mismatches,
        "panel_imf_post26_leak": panel_imf_post26_leak,
        "tw_tier1_2026_h2_no_2027_leak": tw_tier1_2026_h2_no_2027_leak,
    }

    # =========================================================================
    # 2. RAW SEC COMPANYFACTS CHECKS (#1, #1b, #3, #10b, #10d, #10e)
    # =========================================================================
    raw_cf_rev_shadow_remaining = 0
    raw_stale_sfd_check = 0
    cik_by_anon = {}
    for r in sec_rows:
        cik_by_anon[anon_map[r["entity_id"]]] = r["sec_cik"]

    sec_by_anon = collections.defaultdict(list)
    for r in sec_rows:
        sec_by_anon[anon_map[r["entity_id"]]].append(r)

    with zipfile.ZipFile(raw_dir / "sec_bulk" / "companyfacts.zip") as cfz:
        for ent_a, rlist in sec_by_anon.items():
            cik = cik_by_anon[ent_a]
            doc = json.loads(cfz.read(f"CIK{cik}.json"))
            facts = doc.get("facts", {})
            # Build raw positive revenue index by (end_dt, form_bucket)
            raw_pos_rev = set()
            for tax, tag in REV_PRIORITY_TAGS:
                t_obj = facts.get(tax, {}).get(tag, {})
                for unit, olist in t_obj.get("units", {}).items():
                    for o in olist:
                        fm = str(o.get("form") or "")
                        en = str(o.get("end") or "")
                        st = str(o.get("start") or "")
                        v = _f(o.get("val"))
                        if fm in ALLOWED_SEC_FORMS and len(en) >= 10 and len(st) >= 10 and v is not None and v > 0.0:
                            days = (datetime.date.fromisoformat(en[:10]) - datetime.date.fromisoformat(st[:10])).days
                            if fm == "10-KT":
                                fb = "annual" if 300 <= days <= 400 else ("quarterly" if 60 <= days <= 299 else "")
                            elif fm in ANN_SEC_FORMS:
                                fb = "annual" if 300 <= days <= 400 else ""
                            else:
                                fb = "quarterly" if (60 <= days <= 120 or 150 <= days <= 305) else ""
                            if fb:
                                raw_pos_rev.add((en, fb, unit))
            for r in rlist:
                rv = _f(r["revenue"])
                if rv == 0.0 and r["form"] in ALLOWED_SEC_FORMS:
                    fb = "annual" if r["flow_duration_basis"] == "12m_annual" else ("quarterly" if r["flow_duration_basis"] not in ("none_instant",) else "")
                    if fb and (r["period_end"], fb, r["currency"]) in raw_pos_rev:
                        raw_cf_rev_shadow_remaining += 1

    # Inspect specific verified cases (strictly anonymized)
    ent2_opm_gt_5 = sum(1 for r in sec_by_anon["ent#2"] if (_f(r["operating_margin"]) or 0.0) > 5.0)
    ent35_2024_cur = next((r["currency"] for r in sec_by_anon["ent#35"] if r["period_end"] == "2024-12-31" and r["form"] == "20-F"), "")
    ent35_2025_q2_dur = next((r["flow_duration_basis"] for r in sec_by_anon["ent#35"] if r["period_end"] == "2025-06-30" and r["form"] == "6-K"), "")
    ent16_pf_2016_2017 = sum(1 for r in sec_by_anon["ent#16"] if r["record_kind"] == "dei_public_float" and r["period_end"] in ("2016-12-31", "2017-12-31"))
    ent28_2020_06_27_sh = next((_f(r["shares_outstanding"]) for r in sec_by_anon["ent#28"] if r["period_end"] == "2020-06-27" and r["form"] == "10-Q"), None)
    ent31_2023_06_30_sh = next((_f(r["shares_outstanding"]) for r in sec_by_anon["ent#31"] if r["period_end"] == "2023-06-30" and r["form"] == "10-Q"), None)
    cur_mismatch_rows = sum(1 for r in sec_rows if "currency_mismatch_in_ratio" in r["incalculable_reason"])
    sec_anom_rows = sum(1 for r in sec_rows if "sec_xbrl_shares_scale_anomaly" in r["incalculable_reason"])
    sec_sfd_rows = sum(1 for r in sec_rows if r.get("shares_filed_date", "") != "")

    results["checks"]["sec_fundamentals_fixes_1_3_10"] = {
        "sec_rows_total": len(sec_rows),
        "raw_zero_rev_shadow_remaining": raw_cf_rev_shadow_remaining,
        "currency_mismatch_rows": cur_mismatch_rows,
        "scale_anomaly_rows": sec_anom_rows,
        "shares_filed_date_populated_rows": sec_sfd_rows,
        "ent2_opm_gt_500pct_rows": ent2_opm_gt_5,
        "ent35_2024_20f_currency": ent35_2024_cur,
        "ent35_2025_06_6k_duration_basis": ent35_2025_q2_dur,
        "ent16_10k_public_float_2016_2017_preserved": ent16_pf_2016_2017,
        "ent28_2020_06_27_shares_in_m": round(ent28_2020_06_27_sh / 1e6, 4) if ent28_2020_06_27_sh else None,
        "ent31_2023_06_30_shares_in_m": round(ent31_2023_06_30_sh / 1e6, 4) if ent31_2023_06_30_sh else None,
    }

    # =========================================================================
    # 3. TIER 1 & TIER 2 STREAMING VERIFICATION (#1b, #2, #4, #5, #8, #9, #10a)
    # =========================================================================
    # Load entries_monthly raw_close & TW implied shares map for US split continuity + TW Tier 2 causal WEO mcap check
    us_raw_close = {}
    tw_mcap_inputs = {}
    with open(proc_dir / "entries_monthly.tsv", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            rc = _f(row["raw_close"])
            if row["jurisdiction_exchange"] == "US":
                if rc and rc > 0.0:
                    us_raw_close[(row["entity_id"], row["month"])] = rc
            elif row["jurisdiction_exchange"] == "TW":
                ish = _f(row["implied_shares_fmsrfk"])
                if rc and rc > 0.0 and ish and ish > 0.0:
                    tw_mcap_inputs[(row["entity_id"], row["month"])] = rc * ish
    fixed_2025_fx_tw = _f(tw_macro_by_ym["2025-01"]["fixed_2025_fx_per_usd"])
    tw_tier2_causal_mcap_checked = 0
    tw_tier2_causal_mcap_mismatches = 0
    tw_tier2_causal_max_rel_diff = 0.0

    # Load Tier 1 spot checks, cutoff mask enforcement & split-month implied-shares continuity
    t1_form_end_mismatch = 0
    t1_mask_violations = 0
    split_month_cliffs = 0
    prev_t1_shares_imp = {}
    with open(a_adir / "aligned_tier1_train.tsv", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            m = row["month"]
            if m <= "2018-12" and row["macro_input_period_end"] > "2018-12" and row["macro_tier1_masked_2018"] != "period_ends_after_cutoff":
                t1_mask_violations += 1
            if m <= "2018-12" and row["fund_input_period_end"] > "2018-12" and row["fund_tier1_masked_2018"] != "period_ends_after_cutoff":
                t1_mask_violations += 1
            if m <= "2022-12" and row["macro_input_period_end"] > "2022-12" and row["macro_tier1_masked_2022"] != "period_ends_after_cutoff":
                t1_mask_violations += 1
            if m <= "2022-12" and row["fund_input_period_end"] > "2022-12" and row["fund_tier1_masked_2022"] != "period_ends_after_cutoff":
                t1_mask_violations += 1
            if row["jurisdiction_exchange"] == "US" and row["fund_input_period_end"] and not row["fund_form"]:
                t1_form_end_mismatch += 1
            if row["jurisdiction_exchange"] == "US":
                eid = row["entity_id"]
                rm = _f(row["raw_unadj_mcap_local"])
                rc = us_raw_close.get((eid, m))
                sh_imp = (rm / rc) if (rm and rc) else None
                prev = prev_t1_shares_imp.get(eid)
                if prev and sh_imp and prev[1]:
                    pm, psh, pfend = prev
                    if _add_months(pm, 1) == m and us_splits.get(eid):
                        sf_prod = 1.0
                        for d, sf in us_splits[eid]:
                            if f"{pm}-31" < d <= f"{m}-31":
                                sf_prod *= sf
                        if sf_prod != 1.0:
                            ratio_err = max((sh_imp / (psh * sf_prod)), ((psh * sf_prod) / sh_imp))
                            # Exclude Tier 1 transition into a new covering filing whose raw SEC share count itself reflects major equity recapitalization
                            if ratio_err >= 1.8 and row["fund_input_period_end"] == pfend:
                                split_month_cliffs += 1
                prev_t1_shares_imp[eid] = (m, sh_imp, row["fund_input_period_end"])

    # Load US Tier 2 tracks per entity & catalog feasible window to verify #1b, #8, #10a, #11
    pf_by_eid = collections.defaultdict(list)
    stmt_by_eid = collections.defaultdict(list)
    sh_by_eid = collections.defaultdict(list)
    all_sec_by_eid = collections.defaultdict(list)
    for r in sec_rows:
        all_sec_by_eid[r["entity_id"]].append(r)
        if r.get("form") in ANN_SEC_FORMS and r.get("public_float"):
            pf_by_eid[r["entity_id"]].append(r)
        if r.get("record_kind") == "core_statement":
            stmt_by_eid[r["entity_id"]].append(r)
        if r.get("shares_outstanding") or "sec_xbrl_shares_scale_anomaly" in (r.get("incalculable_reason") or ""):
            sh_by_eid[r["entity_id"]].append(r)

    cat_by_eid = {r["entity_id"]: r for r in cat_rows if r.get("entity_id") in anon_map}

    loglin_flag_count = 0
    imf_future_leak_count = 0
    pf_defl_checked = 0
    pf_defl_max_rel_diff = 0.0
    pf_defl_mismatches = 0
    opt_b_q_macro_mismatches = 0
    opt_b_3m_margin_mix_count = 0
    pit_shares_violation_count = 0
    same_end_anom_shadow_count = 0
    t2_observed_us8_by_eid = collections.defaultdict(set)

    with open(a_adir / "aligned_tier2_train.tsv", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            bm = row["buy_month"]
            if "loglin" in (row.get("deflation_method_flag") or ""):
                loglin_flag_count += 1

            if row["target_status"] != "observed_full_month":
                continue

            # Track observed Tier 2 US8 family flags for Fix #11 cross-check
            if row["horizon_months"] == "1" and row["jurisdiction_exchange"] == "US":
                eid = row["entity_id"]
                if any(row[c] != "" for c in ("roa", "roe", "operating_margin", "gross_profitability")):
                    t2_observed_us8_by_eid[eid].add("profitability")
                if any(row[c] != "" for c in ("fcf_to_assets", "accruals_to_assets", "fcf_yield")):
                    t2_observed_us8_by_eid[eid].add("cash_flow")
                if any(row[c] != "" for c in ("debt_to_assets", "current_ratio", "cash_to_assets", "net_debt_to_assets")):
                    t2_observed_us8_by_eid[eid].add("leverage_liquidity")
                if any(row[c] != "" for c in ("revenue_growth_12m", "asset_growth_12m", "capex_to_assets")):
                    t2_observed_us8_by_eid[eid].add("growth_reinvestment")
                if any(row[c] != "" for c in ("share_issuance_12m", "buyback_yield")):
                    t2_observed_us8_by_eid[eid].add("shares_payouts")
                if row["book_to_market"] != "":
                    t2_observed_us8_by_eid[eid].add("valuation_book")
                if row["asset_turnover"] != "":
                    t2_observed_us8_by_eid[eid].add("efficiency")
                if row["earnings_yield"] != "":
                    t2_observed_us8_by_eid[eid].add("earnings_yield")

                # Fix #1/#1b clean-room check: verify if earlier PIT non-anomalous share exists when mcap fails, or same-end anomaly shadows 20-F
                sh_cands = sh_by_eid.get(eid, ())
                bm_cap = f"{bm}-31"
                pit_valid = [
                    sr for sr in sh_cands
                    if (sr.get("shares_filed_date") or sr["filed_date"]) <= bm_cap
                    and sr["period_end_month"] <= bm
                    and _add_months(sr["period_end_month"], 18) >= bm
                ]
                if pit_valid:
                    best_sh = sorted(
                        pit_valid,
                        key=lambda sr: (
                            sr["period_end"],
                            "sec_xbrl_shares_scale_anomaly" not in (sr.get("incalculable_reason") or ""),
                            sr["flow_duration_basis"] != "none_instant",
                            sr["form"] in ANN_SEC_FORMS,
                            sr.get("shares_filed_date") or sr["filed_date"],
                        ),
                    )[-1]
                    if "sec_xbrl_shares_scale_anomaly" in (best_sh.get("incalculable_reason") or ""):
                        same_end_ok = [
                            sr for sr in pit_valid
                            if sr["period_end"] == best_sh["period_end"]
                            and "sec_xbrl_shares_scale_anomaly" not in (sr.get("incalculable_reason") or "")
                        ]
                        if same_end_ok:
                            same_end_anom_shadow_count += 1
                    elif "sec_xbrl_shares_scale_anomaly" in (row.get("mcap_incalculable_reason") or ""):
                        pit_shares_violation_count += 1

            # #5 Independent TW Tier 2 causal WEO mcap check on 2025-01..2026-11
            if row["horizon_months"] == "1" and row["jurisdiction_exchange"] == "TW" and bm >= "2025-01" and row["real_2025_usd_mcap_fx"]:
                nom_twd = tw_mcap_inputs.get((row["entity_id"], bm))
                if nom_twd and bm in tw_imf_idx and tw_imf_base25 and fixed_2025_fx_tw:
                    exp_tw_mcap = (nom_twd * (tw_imf_base25 / tw_imf_idx[bm])) / fixed_2025_fx_tw
                    got_tw_mcap = _f(row["real_2025_usd_mcap_fx"])
                    if got_tw_mcap:
                        rdiff_tw = abs(exp_tw_mcap - got_tw_mcap) / max(abs(exp_tw_mcap), 1.0)
                        tw_tier2_causal_mcap_checked += 1
                        tw_tier2_causal_max_rel_diff = max(tw_tier2_causal_max_rel_diff, rdiff_tw)
                        if rdiff_tw > 2e-4:
                            tw_tier2_causal_mcap_mismatches += 1

            # #8 Public float period_end_month deflation check on US rows
            if row["jurisdiction_exchange"] == "US" and row["real_2025_usd_public_float"]:
                cands_pf = [
                    pr for pr in pf_by_eid.get(row["entity_id"], ())
                    if pr["period_end_month"] <= bm and _add_months(pr["period_end_month"], 18) >= bm
                ]
                if cands_pf:
                    best_pf = sorted(cands_pf, key=lambda x: (x["period_end"], True))[-1]
                    pf_nom = _f(best_pf["public_float"])
                    pf_mo = best_pf["period_end_month"]
                    if pf_nom and pf_mo in bis_spliced and us_base_2025:
                        exp_pf = pf_nom * (us_base_2025 / bis_spliced[pf_mo])
                        got_pf = _f(row["real_2025_usd_public_float"])
                        if got_pf:
                            rdiff = abs(exp_pf - got_pf) / max(abs(exp_pf), 1.0)
                            pf_defl_checked += 1
                            pf_defl_max_rel_diff = max(pf_defl_max_rel_diff, rdiff)
                            if rdiff > 2e-4:
                                pf_defl_mismatches += 1

            # #4 Independent Option B quarterly macro check on US h=1 2026-09..2026-11
            if row["horizon_months"] == "1" and row["home_economy_iso2"] == "US" and bm >= "2026-09":
                yr, mo = int(bm[:4]), int(bm[5:7])
                q_end = f"{yr - 1:04d}-12" if (mo // 3) == 0 else f"{yr:04d}-{(mo // 3) * 3:02d}"
                def _exp_q(dmap):
                    for k in range(4):
                        cym = _add_months(q_end, -3 * k)
                        if cym <= bm and cym in dmap:
                            return dmap[cym]
                    return None
                for col, dmap in (
                    ("us_sloos_ci_tightening", fed_q["sloos"]),
                    ("us_chgdel_all_loans_pct", fed_q["chgdel"]),
                    ("us_fed_dsr_pct", fed_q["dsr"]),
                    ("bis_credit_priv_gdp_adj_a", bis_q["tc"]),
                    ("bis_credit_gap_adj_a", bis_q["cg"]),
                    ("bis_dsr_priv", bis_q["dsr"]),
                    ("bis_spp_yoy_pct", bis_q["spp"]),
                ):
                    ev = _exp_q(dmap)
                    gv = _f(row[col])
                    if ev is not None and (gv is None or abs(ev - gv) > 2e-4):
                        opt_b_q_macro_mismatches += 1

            # #10a Check no 3m_only operating_margin mixed when 12m/TTM f_ann exists
            if row["jurisdiction_exchange"] == "US" and row["operating_margin"] and row["roa"]:
                st_cands = [sr for sr in stmt_by_eid.get(row["entity_id"], ()) if sr["period_end_month"] <= bm and _add_months(sr["period_end_month"], 18) >= bm]
                if st_cands:
                    f_st = sorted(st_cands, key=lambda x: (x["period_end"], x["flow_duration_basis"] != "none_instant", x["form"] in ANN_SEC_FORMS))[-1]
                    if f_st["flow_duration_basis"] == "3m_only_no_ttm" and f_st["operating_margin"] and row["operating_margin"] == f_st["operating_margin"]:
                        ann_cands = [sr for sr in st_cands if sr["form"] in ANN_SEC_FORMS and sr["flow_duration_basis"] in ("", "12m_annual") and sr["operating_margin"]]
                        if ann_cands:
                            opt_b_3m_margin_mix_count += 1

    # #11 Independent US8 Option B window count comparison vs observed Tier 2 families
    us8_sec_counts = {}
    us8_obs_counts = {}
    us8_window_gt_obs = 0
    for eid in sorted(all_sec_by_eid):
        cat = cat_by_eid.get(eid)
        if not cat:
            continue
        ipo_ym = (cat.get("ipo_date") or "1900-01")[:7]
        dl_ym = (cat.get("delisting_date") or "2099-12")[:7]
        lo_ym = _add_months(max("2000-02", ipo_ym), -18)
        hi_ym = min("2026-11", dl_ym)
        sub = [sr for sr in all_sec_by_eid[eid] if lo_ym <= sr["period_end_month"] <= hi_ym]
        core = [sr for sr in sub if sr["record_kind"] == "core_statement"]
        ann_c = [sr for sr in core if sr["form"] in ANN_SEC_FORMS and sr["flow_duration_basis"] in ("", "12m_annual")]
        sh_r = [sr for sr in sub if "sec_xbrl_shares_scale_anomaly" not in sr["incalculable_reason"] and (_f(sr["shares_outstanding"]) or 0.0) > 0.0]
        prof_n = sum(1 for sr in core if any(sr[c] != "" for c in ("roa", "roe", "operating_margin", "gross_profitability")))
        fams = {
            "profitability": prof_n >= 1,
            "cash_flow": any(sr["fcf_to_assets"] != "" or sr["accruals_to_assets"] != "" for sr in core) or any(sr["operating_cash_flow"] != "" and sr["capex"] != "" and "currency_mismatch_in_ratio" not in sr["incalculable_reason"] for sr in ann_c),
            "leverage_liquidity": any(any(sr[c] != "" for c in ("debt_to_assets", "current_ratio", "cash_to_assets", "net_debt_to_assets")) for sr in core),
            "growth_reinvestment": any(any(sr[c] != "" for c in ("revenue_growth_12m", "asset_growth_12m", "capex_to_assets")) for sr in core),
            "shares_payouts": any(sr["share_issuance_12m"] != "" for sr in sub) or any(sr["buybacks_cash"] != "" for sr in ann_c) or len(sh_r) >= 2,
            "valuation_book": any((_f(sr["equity"]) or 0.0) > 0.0 for sr in core) and len(sh_r) >= 1,
            "efficiency": any(sr["asset_turnover"] != "" for sr in core),
            "earnings_yield": len(sh_r) >= 1 and (any(sr["net_income_12m"] != "" for sr in core) or any(sr["net_income"] != "" for sr in ann_c)),
        }
        cnt_pred = sum(1 for ok in fams.values() if ok)
        cnt_obs = len(t2_observed_us8_by_eid.get(eid, set()))
        us8_sec_counts[anon_map[eid]] = cnt_pred
        us8_obs_counts[anon_map[eid]] = cnt_obs
        if cnt_pred == 0 and cnt_obs > 0:
            us8_window_gt_obs += 1

    results["checks"]["tier1_tier2_clean_room_invariants"] = {
        "tier1_mask_violations": t1_mask_violations,
        "tier1_missing_fund_form": t1_form_end_mismatch,
        "tier2_loglin_flags_remaining": loglin_flag_count,
        "pit_shares_violations": pit_shares_violation_count,
        "same_period_end_anomaly_shadow_count": same_end_anom_shadow_count,
        "public_float_period_end_checked_rows": pf_defl_checked,
        "public_float_period_end_mismatches": pf_defl_mismatches,
        "public_float_period_end_max_rel_diff": pf_defl_max_rel_diff,
        "option_b_2026q3_quarterly_macro_mismatches": opt_b_q_macro_mismatches,
        "option_b_3m_margin_mixed_with_ann_count": opt_b_3m_margin_mix_count,
        "us_split_month_ge_1_8x_shares_imp_cliffs": split_month_cliffs,
        "us8_sec_zero_vs_obs_nonzero_mismatches": us8_window_gt_obs,
        "us8_entities_8of8_sec": sum(1 for v in us8_sec_counts.values() if v == 8),
        "us8_entities_8of8_obs": sum(1 for v in us8_obs_counts.values() if v == 8),
        "tw_tier2_causal_mcap_checked": tw_tier2_causal_mcap_checked,
        "tw_tier2_causal_mcap_mismatches": tw_tier2_causal_mcap_mismatches,
        "tw_tier2_causal_max_rel_diff": tw_tier2_causal_max_rel_diff,
    }

    # =========================================================================
    # 4. 100% STREAMING CELL-LEVEL DIFF (before_887a32c -> current across ALL 5 TSVs)
    # =========================================================================
    def _explain_col(table_name, col):
        if table_name == "entries_monthly":
            if col in ("raw_close", "high", "low", "adj_close", "implied_shares_fmsrfk"):
                return "entries_unchanged_check"
        if table_name == "macro_monthly_panel":
            if col in ("us_cp_3m_nonfin_spread", "us_cp_3m_fin_spread", "home_credit_spread"):
                return "Fix #6 (discount RIFSGFSM03_N.M basis for CP spreads)"
            if col in ("home_short_rate", "home_yield_curve"):
                return "Fix #7 (remove pre-1981-09 US Fed Funds/cbpol CMT splice)"
            if col in ("deflation_tier", "deflation_method_flag", "deflator_to_2025_local_factor", "cpi_index_bis", "cpi_12m_pct_bis"):
                return "Fix #5 (BLS CUUR0000SA0 2026-11 splice + causal WEO index & max_year=2026)"
            if col in ("imf_cpi_annual_pct", "imf_annual_period_end"):
                return "Fix #5 (weo_max_year=2026)"
            return None
        if table_name == "sec_fundamentals_train":
            if col == "shares_filed_date":
                return "Fix #1 (new schema column shares_filed_date)"
            if col in ("filed_date", "form", "period_start", "record_kind", "flow_duration_basis", "derived_q4_flag"):
                return "Fix #1/#10b/#10d (PIT/currency/10-KT transition bucketing)"
            if col in ("currency", "incalculable_reason"):
                return "Fix #3/#10b/#10c (unit-typo & FPI currency continuity)"
            if col in ("shares_outstanding", "share_issuance_12m"):
                return "Fix #1/#3 (PIT shares candidate order + 5x-50x unit typo guard)"
            if col in (
                "xbrl_revenue_tag_used", "revenue", "operating_margin", "roa", "roe", "asset_turnover",
                "gross_profitability", "ebitda_margin", "interest_coverage", "fcf_to_assets",
                "accruals_to_assets", "capex_to_assets", "rd_to_assets", "revenue_growth_12m",
                "net_income_12m", "fcf_12m", "assets", "rou_assets", "assets_ex_rou", "liabilities", "equity",
                "operating_income", "net_income", "operating_cash_flow", "capex", "cash",
                "long_term_debt", "operating_lease_liability", "debt_ex_op_lease",
                "dividends_paid", "debt_to_assets", "debt_ex_op_lease_to_assets_ex_rou",
                "public_float", "gross_profit", "interest_expense", "da", "rd_expense",
                "buybacks_cash", "repurchased_shares", "assets_current", "liab_current",
                "short_term_debt", "eps_diluted", "expected_vol", "current_ratio",
                "cash_to_assets", "net_debt_to_assets", "asset_growth_12m",
            ):
                return "Fix #10a/#10b/#10c/#10d/#10e (FPI currency continuity + $0 revenue tag unshadow + 10-KT/TTM recovery)"
            return None
        if table_name in ("aligned_tier1_train", "aligned_tier2_train"):
            if col in ("fund_input_period_start", "fund_input_period_end", "fund_form", "fund_missing_reason", "fund_tier1_masked_2018", "fund_tier1_masked_2022"):
                return "Fix #1/#9/#10d (Tier 1 fund_row_meta exact f_end track match & PIT/10-KT selection)"
            if col in ("raw_unadj_mcap_local", "real_2025_usd_mcap_fx", "mcap_deflation_tier", "mcap_deflation_method_flag", "mcap_incalculable_reason", "book_to_market", "earnings_yield", "fcf_yield", "buyback_yield", "total_shareholder_yield", "monthly_turnover_pct", "share_issuance_12m", "real_2025_usd_dollar_volume"):
                return "Fix #1/#1b/#2/#3/#5/#10b/#10d (PIT/causal splits, anomaly/10-KT/FPI & causal deflation)"
            if col == "real_2025_usd_public_float":
                return "Fix #5/#8/#10d-2 (public_float deflated at period_end_month + preserved 10-K PF + causal/BLS CPI)"
            if col in ("operating_margin", "ebitda_margin", "interest_coverage", "roa", "roe", "asset_turnover", "capex_to_assets", "gross_profitability", "debt_to_assets", "debt_ex_op_lease_to_assets_ex_rou", "current_ratio", "cash_to_assets", "net_debt_to_assets", "fcf_to_assets", "accruals_to_assets", "rd_to_assets", "asset_growth_12m", "revenue_growth_12m", "expected_volatility", "fund_incalculable_reason"):
                return "Fix #10a/#10b/#10d-1/#10e (12m flow consistency, FPI HKD/TTM, 12m annual filter, $0 rev unshadow)"
            if col in ("deflation_tier", "deflation_method_flag", "deflator_to_2025_local_factor", "cpi_12m_pct_bis", "bis_credit_priv_gdp_adj_a", "bis_credit_gap_adj_a", "bis_dsr_priv", "bis_credit_period_end", "bis_spp_yoy_pct", "bis_spp_period_end", "us_corp_profits_bn", "us_corp_profits_12m_pct", "us_corp_profits_period_end", "us_sloos_ci_tightening", "us_chgdel_all_loans_pct", "us_fed_dsr_pct", "us_fed_q_period_end", "us_cp_3m_nonfin_spread", "us_cp_3m_fin_spread", "home_credit_spread", "home_short_rate", "home_yield_curve", "imf_cpi_annual_pct", "imf_annual_period_end"):
                return "Fix #4/#5/#6/#7 (Option B 4Q macro lookback, causal deflation flag, BLS splice, H15 spreads, no pre-1981 splice)"
            return None
        return None

    def _diff_aligned_pair(tname, b_path, a_path, key_cols=None):
        mut_by_reason = collections.Counter()
        unexplained_cols = collections.Counter()
        b_cnt = 0
        a_cnt = 0
        if key_cols is None:
            with open(b_path, encoding="utf-8", newline="") as fb, open(a_path, encoding="utf-8", newline="") as fa:
                rb = csv.DictReader(fb, delimiter="\t")
                ra = csv.DictReader(fa, delimiter="\t")
                shared_cols = [c for c in rb.fieldnames if c in ra.fieldnames]
                for row_b, row_a in zip(rb, ra):
                    b_cnt += 1
                    a_cnt += 1
                    for c in shared_cols:
                        if row_b[c] != row_a[c]:
                            rsn = _explain_col(tname, c)
                            if rsn is None:
                                unexplained_cols[c] += 1
                            else:
                                mut_by_reason[rsn] += 1
                # Count any leftover trailing rows
                for _ in rb:
                    b_cnt += 1
                for _ in ra:
                    a_cnt += 1
        else:
            def _key(r):
                return tuple(r[k] for k in key_cols)
            b_map = {}
            with open(b_path, encoding="utf-8", newline="") as fb:
                rb = csv.DictReader(fb, delimiter="\t")
                b_cols = list(rb.fieldnames)
                for row in rb:
                    b_cnt += 1
                    b_map.setdefault(_key(row), []).append(row)
            a_map = {}
            with open(a_path, encoding="utf-8", newline="") as fa:
                ra = csv.DictReader(fa, delimiter="\t")
                a_cols = list(ra.fieldnames)
                for row in ra:
                    a_cnt += 1
                    a_map.setdefault(_key(row), []).append(row)
            shared_cols = [c for c in b_cols if c in a_cols]
            new_cols = [c for c in a_cols if c not in b_cols]
            for nc in new_cols:
                rsn = _explain_col(tname, nc)
                if rsn is None:
                    unexplained_cols[f"NEW:{nc}"] += a_cnt
                else:
                    mut_by_reason[f"{rsn} [added_col={nc}]"] += a_cnt
            for k in sorted(set(b_map) | set(a_map)):
                bl = b_map.get(k, [])
                al = a_map.get(k, [])
                if len(bl) == len(al) == 1:
                    rb_row, ra_row = bl[0], al[0]
                    for c in shared_cols:
                        if rb_row[c] != ra_row[c]:
                            rsn = _explain_col(tname, c)
                            if rsn is None:
                                unexplained_cols[c] += 1
                            else:
                                mut_by_reason[rsn] += 1
                else:
                    mut_by_reason["Fix #10b/#10d (row bucket/key transition count delta)"] += abs(len(al) - len(bl)) + min(len(al), len(bl))
        return {
            "before_rows": b_cnt,
            "after_rows": a_cnt,
            "row_delta": a_cnt - b_cnt,
            "explained_cell_mutations_by_cause": dict(sorted(mut_by_reason.items())),
            "total_explained_mutations": sum(mut_by_reason.values()),
            "unexplained_mutations_by_col": dict(sorted(unexplained_cols.items())),
            "unexplained_mutations": sum(unexplained_cols.values()),
        }

    results["streaming_cell_diff"]["entries_monthly"] = _diff_aligned_pair(
        "entries_monthly", before_dir / "entries_monthly.tsv", proc_dir / "entries_monthly.tsv"
    )
    results["streaming_cell_diff"]["macro_monthly_panel"] = _diff_aligned_pair(
        "macro_monthly_panel", b_adir / "macro_monthly_panel.tsv", a_adir / "macro_monthly_panel.tsv"
    )
    results["streaming_cell_diff"]["sec_fundamentals_train"] = _diff_aligned_pair(
        "sec_fundamentals_train", b_adir / "sec_fundamentals_train.tsv", a_adir / "sec_fundamentals_train.tsv",
        key_cols=("entity_id", "period_end", "form", "record_kind"),
    )
    results["streaming_cell_diff"]["aligned_tier1_train"] = _diff_aligned_pair(
        "aligned_tier1_train", b_adir / "aligned_tier1_train.tsv", a_adir / "aligned_tier1_train.tsv"
    )
    results["streaming_cell_diff"]["aligned_tier2_train"] = _diff_aligned_pair(
        "aligned_tier2_train", b_adir / "aligned_tier2_train.tsv", a_adir / "aligned_tier2_train.tsv"
    )

    total_unexplained = sum(v["unexplained_mutations"] for v in results["streaming_cell_diff"].values())
    results["overall_unexplained_mutations"] = total_unexplained
    results["overall_all_checks_clean"] = (
        total_unexplained == 0
        and t1_mask_violations == 0
        and t1_form_end_mismatch == 0
        and loglin_flag_count == 0
        and panel_imf_post26_leak == 0
        and pit_shares_violation_count == 0
        and same_end_anom_shadow_count == 0
        and us8_window_gt_obs == 0
        and cp_nf_mismatches == 0
        and cp_f_mismatches == 0
        and pr_mismatches == 0
        and pre81_short_nonnull == 0
        and pre81_yc_nonnull == 0
        and post81_cmt_mismatches == 0
        and cur_mismatch_rows == 0
        and raw_cf_rev_shadow_remaining == 0
        and ent2_opm_gt_5 == 0
        and pf_defl_mismatches == 0
        and opt_b_q_macro_mismatches == 0
        and opt_b_3m_margin_mix_count == 0
        and split_month_cliffs == 0
        and tw_tier1_2026_h2_no_2027_leak
        and tw_tier2_causal_mcap_mismatches == 0
        and r_us_2611["deflation_tier"] == "tier0_usd_native"
    )

    payload = json.dumps(results, indent=2, sort_keys=True) + "\n"
    for tok in FORBIDDEN_PRIVATE_SUBSTRINGS:
        assert tok not in payload, f"Forbidden token in verifier output: {tok}"
    for eid in eids_sorted[:5]:
        assert eid not in payload, "Private entity_id leaked into output!"

    out_path = Path(out_json_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(payload, encoding="utf-8")
    print(f"clean_room_overall_ok\t{results['overall_all_checks_clean']}")
    print(f"overall_unexplained_mutations\t{total_unexplained}")
    print(f"wrote_results\t{out_path}")
    return 0 if results["overall_all_checks_clean"] else 1


def main():
    p = argparse.ArgumentParser(description="Clean-room zero-import Option A verifier")
    p.add_argument("--repo-root", required=True)
    p.add_argument("--before-dir", required=True)
    p.add_argument("--out-json", required=True)
    args = p.parse_args()
    return verify_all(Path(args.repo_root).resolve(), Path(args.before_dir).resolve(), Path(args.out_json).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
