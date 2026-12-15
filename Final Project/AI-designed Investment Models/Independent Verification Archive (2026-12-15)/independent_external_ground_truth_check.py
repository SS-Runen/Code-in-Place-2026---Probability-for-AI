"""Layer 3 Verification: Live Free External Agency & SEC EDGAR Spot-Checks (zero AV/hf_data_library requests, zero secret/ticker/price output)."""
from __future__ import annotations

import csv
import io
import json
import math
import random
import time
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

REPO_ROOT = next(p for p in Path(__file__).resolve().parents if (p / ".git").exists())
MODEL_ROOT = REPO_ROOT / "Final Project" / "AI-designed Investment Models"
DATA_ROOT = MODEL_ROOT / "Data Downloads" / "Pipeline data"
ALIGNED_DIR = DATA_ROOT / "processed" / "aligned_base"
SEC_UA_FILE = MODEL_ROOT / "Secrets" / "SEC_User_Agent"
OUT_JSON = Path(__file__).resolve().parent / "independent_external_ground_truth_results.json"

MAX_BYTES = 10_000_000


def _pf(x) -> float | None:
    if x is None:
        return None
    s = str(x).strip()
    if not s or s.lower() in {"na", "nan", "null", "none", "-", "."}:
        return None
    try:
        v = float(s.replace(",", ""))
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def _add_months(ym: str, delta: int) -> str:
    idx = (int(ym[:4]) * 12 + int(ym[5:7]) - 1) + delta
    y, m0 = divmod(idx, 12)
    return f"{y:04d}-{m0 + 1:02d}"


def _http_get_bytes(url: str, *, headers: dict[str, str] | None = None, timeout: int = 30) -> tuple[int, bytes]:
    req = urllib.request.Request(url, headers=headers or {"User-Agent": "PAI-Research-Verification/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = resp.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise RuntimeError(f"Response exceeded {MAX_BYTES} bytes for {url}")
        return int(resp.status), data


def check_live_sec_edgar() -> dict:
    if not SEC_UA_FILE.is_file():
        return {"status": "skipped_missing_sec_ua"}
    ua = SEC_UA_FILE.read_text(encoding="utf-8").strip()
    if not ua:
        return {"status": "skipped_empty_sec_ua"}

    # Group sec_fundamentals_train.tsv rows by CIK in memory
    by_cik: dict[str, list[dict[str, str]]] = {}
    with (ALIGNED_DIR / "sec_fundamentals_train.tsv").open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            cik = str(r["sec_cik"]).strip().zfill(10)
            by_cik.setdefault(cik, []).append(r)

    # Categorize CIKs without logging identifiers: DEI cover-bearing, split/PF-bearing, and rich multi-concept
    cands_dei = sorted(c for c, rs in by_cik.items() if any(r["record_kind"] == "dei_shares_cover" for r in rs) and any(r["record_kind"] == "core_statement" for r in rs))
    cands_pf = sorted(c for c, rs in by_cik.items() if any(r["record_kind"] == "dei_public_float" for r in rs))
    cands_all = sorted(by_cik)

    rng = random.Random(20261211)
    picks: list[str] = []
    if cands_dei:
        picks.append(rng.choice(cands_dei))
    pf_rem = [c for c in cands_pf if c not in picks]
    if pf_rem:
        picks.append(rng.choice(pf_rem))
    for c in cands_all:
        if len(picks) >= 3:
            break
        if c not in picks:
            picks.append(c)

    tags_to_check = {
        "assets": (("us-gaap", "Assets"), ("ifrs-full", "Assets")),
        "equity": (("us-gaap", "StockholdersEquity"), ("us-gaap", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"), ("ifrs-full", "Equity")),
        "revenue": (("us-gaap", "RevenueFromContractWithCustomerExcludingAssessedTax"), ("us-gaap", "Revenues"), ("us-gaap", "SalesRevenueNet"), ("ifrs-full", "Revenue")),
        "net_income": (("us-gaap", "NetIncomeLoss"), ("us-gaap", "ProfitLoss"), ("ifrs-full", "ProfitLoss")),
        "shares_outstanding": (("dei", "EntityCommonStockSharesOutstanding"), ("us-gaap", "CommonStockSharesOutstanding"), ("us-gaap", "WeightedAverageNumberOfSharesOutstandingBasic")),
        "public_float": (("dei", "EntityPublicFloat"),),
    }

    samples_summary = []
    for idx, cik10 in enumerate(picks):
        time.sleep(0.35)
        url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik10}.json"
        status, raw_bytes = _http_get_bytes(url, headers={"User-Agent": ua, "Accept": "application/json"}, timeout=45)
        live_doc = json.loads(raw_bytes.decode("utf-8"))
        facts = live_doc.get("facts", {})
        del raw_bytes, live_doc

        # Count any filings strictly after 2026-12-11
        post_cut_filings = 0
        raw_obs_by_col: dict[str, list[tuple[str, float, str]]] = {}
        for col, specs in tags_to_check.items():
            for tax, tag in specs:
                tobj = facts.get(tax, {}).get(tag)
                if not isinstance(tobj, dict):
                    continue
                for uobs in tobj.get("units", {}).values():
                    for ob in uobs:
                        fd = str(ob.get("filed") or "")
                        if fd > "2026-12-11":
                            post_cut_filings += 1
                        v = _pf(ob.get("val"))
                        ed = str(ob.get("end") or "")
                        if v is not None and len(ed) >= 10:
                            raw_obs_by_col.setdefault(col, []).append((ed, v, fd))

        checked = 0
        matched = 0
        max_rel_err = 0.0
        for row in by_cik[cik10]:
            ed = row["period_end"]
            for col in tags_to_check:
                gv = _pf(row.get(col))
                if gv is None:
                    continue
                cands = [v for e, v, fd in raw_obs_by_col.get(col, []) if e == ed and (not fd or fd <= "2026-12-11" or fd == row.get("filed_date", ""))]
                checked += 1
                tol = max(0.05, abs(gv) * 1e-6)
                if cands:
                    best = min(abs(v - gv) for v in cands)
                    rel = best / max(abs(gv), 1.0)
                    max_rel_err = max(max_rel_err, rel)
                    if best <= tol:
                        matched += 1

        samples_summary.append({
            "sample_label": f"us_cik_sample_{idx}",
            "http_status": status,
            "aligned_rows": len(by_cik[cik10]),
            "historical_fact_checks": checked,
            "historical_fact_matches": matched,
            "match_rate_pct": round(100.0 * matched / max(1, checked), 2),
            "max_rel_err": float(f"{max_rel_err:.3e}"),
            "post_2026_12_11_live_obs_count": post_cut_filings,
        })

    return {"samples": samples_summary}


def check_live_macro_agencies() -> dict:
    panel: dict[tuple[str, str], dict[str, str]] = {}
    with (ALIGNED_DIR / "macro_monthly_panel.tsv").open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            panel[(r["economy_iso2"], r["month"])] = r

    spot_months = ("2025-06", "2026-01", "2026-10", "2026-11")
    results: dict[str, dict] = {}

    # 1. Live BLS API v1 POST
    time.sleep(0.3)
    req_body = json.dumps({
        "seriesid": ["LNS14000000", "CES0000000001", "CUSR0000SA0L1E"],
        "startyear": "2024",
        "endyear": "2026",
    }).encode("utf-8")
    bls_req = urllib.request.Request(
        "https://api.bls.gov/publicAPI/v1/timeseries/data/",
        data=req_body,
        headers={"Content-Type": "application/json", "User-Agent": "PAI-Research-Verification/1.0"},
        method="POST",
    )
    with urllib.request.urlopen(bls_req, timeout=30) as resp:
        bls_status = int(resp.status)
        bls_payload = json.loads(resp.read(MAX_BYTES).decode("utf-8"))
    bls_live: dict[str, dict[str, float]] = {}
    for s in bls_payload.get("Results", {}).get("series", []):
        m = {}
        for ob in s.get("data", []):
            per = ob.get("period", "")
            v = _pf(ob.get("value"))
            if per.startswith("M") and per != "M13" and v is not None:
                m[f"{ob['year']}-{per[1:]}"] = v
        bls_live[s["seriesID"]] = m

    bls_checks = 0
    bls_matches = 0
    bls_max_abs = 0.0
    for ym in spot_months:
        r = panel.get(("US", ym), {})
        eu = bls_live.get("LNS14000000", {}).get(ym)
        gu = _pf(r.get("us_unemp_rate"))
        if eu is not None or gu is not None:
            bls_checks += 1
            if eu is not None and gu is not None and abs(eu - gu) <= 2e-4:
                bls_matches += 1
                bls_max_abs = max(bls_max_abs, abs(eu - gu))
        p12 = _add_months(ym, -12)
        for col, sid in (("us_payrolls_12m_pct", "CES0000000001"), ("us_core_cpi_12m_pct", "CUSR0000SA0L1E")):
            v1, v0 = bls_live.get(sid, {}).get(ym), bls_live.get(sid, {}).get(p12)
            exp = ((v1 / v0 - 1.0) * 100.0) if (v1 is not None and v0 is not None and v0 > 0) else None
            got = _pf(r.get(col))
            if exp is not None or got is not None:
                bls_checks += 1
                if exp is not None and got is not None and abs(exp - got) <= 2e-4:
                    bls_matches += 1
                    bls_max_abs = max(bls_max_abs, abs(exp - got))
    results["bls_api_v1_live"] = {
        "http_status": bls_status,
        "checks": bls_checks,
        "matches": bls_matches,
        "max_abs_err": round(bls_max_abs, 6),
    }

    # 2. Live IMF DataMapper PCPIPCH/EURO
    time.sleep(0.5)
    imf_status, imf_bytes = _http_get_bytes(
        "https://www.imf.org/external/datamapper/api/v1/PCPIPCH/EURO",
        headers={"Accept": "*/*", "User-Agent": "PAI-Research-Verification/1.0"},
    )
    imf_euro = json.loads(imf_bytes.decode("utf-8")).get("values", {}).get("PCPIPCH", {}).get("EURO", {})
    imf_checks = 0
    imf_matches = 0
    imf_max_abs = 0.0
    for yr_s in ("2023", "2024", "2025", "2026"):
        ym = f"{yr_s}-06"
        exp = _pf(imf_euro.get(yr_s))
        got = _pf(panel.get(("XM", ym), {}).get("imf_cpi_annual_pct"))
        if exp is not None or got is not None:
            imf_checks += 1
            if exp is not None and got is not None and abs(exp - got) <= 2e-4:
                imf_matches += 1
                imf_max_abs = max(imf_max_abs, abs(exp - got))
    results["imf_datamapper_euro_live"] = {
        "http_status": imf_status,
        "checks": imf_checks,
        "matches": imf_matches,
        "max_abs_err": round(imf_max_abs, 6),
    }

    # 3. Live OECD SDMX DF_CLI (USA+CAN+AUS recent slice)
    time.sleep(0.5)
    oecd_url = "https://sdmx.oecd.org/public/rest/data/OECD.SDD.STES,DSD_STES@DF_CLI,4.1/USA+CAN+AUS.M.LI...AA...H?format=csvfile&startPeriod=2025-01"
    oecd_status, oecd_bytes = _http_get_bytes(oecd_url)
    iso3_2 = {"USA": "US", "CAN": "CA", "AUS": "AU"}
    oecd_live: dict[tuple[str, str], float] = {}
    for row in csv.DictReader(io.StringIO(oecd_bytes.decode("utf-8"))):
        iso2 = iso3_2.get(row.get("REF_AREA", ""))
        tp = row.get("TIME_PERIOD", "")
        v = _pf(row.get("OBS_VALUE"))
        if iso2 and tp and v is not None:
            oecd_live[(iso2, tp)] = v
    oecd_checks = 0
    oecd_matches = 0
    oecd_max_abs = 0.0
    for iso2 in ("US", "CA", "AU"):
        for ym in ("2025-06", "2026-01", "2026-10", "2026-11"):
            exp = oecd_live.get((iso2, ym))
            got = _pf(panel.get((iso2, ym), {}).get("oecd_cli_index"))
            if exp is not None or got is not None:
                oecd_checks += 1
                if exp is not None and got is not None and abs(exp - got) <= 2e-4:
                    oecd_matches += 1
                    oecd_max_abs = max(oecd_max_abs, abs(exp - got))
    results["oecd_sdmx_cli_live"] = {
        "http_status": oecd_status,
        "live_rows_2025_plus": len(oecd_live),
        "checks": oecd_checks,
        "matches": oecd_matches,
        "max_abs_err": round(oecd_max_abs, 6),
    }

    # 4. Live Fed H.15 zip RIFLGFCM03_N.M
    time.sleep(0.5)
    fed_status, fed_bytes = _http_get_bytes("https://www.federalreserve.gov/datadownload/Output.aspx?rel=H15&filetype=zip", timeout=45)
    fed_live: dict[str, float] = {}
    with zipfile.ZipFile(io.BytesIO(fed_bytes)) as zf:
        with zf.open("H15_data.xml") as fh:
            for _ev, elem in ET.iterparse(fh, events=("end",)):
                if elem.tag.split("}")[-1] == "Series":
                    if elem.attrib.get("SERIES_NAME") == "RIFLGFCM03_N.M":
                        for ch in elem:
                            if ch.tag.split("}")[-1] == "Obs" and ch.attrib.get("OBS_STATUS") == "A":
                                tp = ch.attrib.get("TIME_PERIOD", "")[:7]
                                fv = _pf(ch.attrib.get("OBS_VALUE"))
                                if fv is not None:
                                    fed_live[tp] = fv
                    elem.clear()
    fed_checks = 0
    fed_matches = 0
    fed_max_abs = 0.0
    for ym in ("2025-06", "2026-01", "2026-10", "2026-11"):
        exp = fed_live.get(ym)
        got = _pf(panel.get(("US", ym), {}).get("us_3m_tbill_yield"))
        if exp is not None or got is not None:
            fed_checks += 1
            if exp is not None and got is not None and abs(exp - got) <= 2e-4:
                fed_matches += 1
                fed_max_abs = max(fed_max_abs, abs(exp - got))
    results["fed_h15_3m_cmt_live"] = {
        "http_status": fed_status,
        "total_live_obs": len(fed_live),
        "checks": fed_checks,
        "matches": fed_matches,
        "max_abs_err": round(fed_max_abs, 6),
    }
    return results


def main() -> int:
    sec_res = check_live_sec_edgar()
    macro_res = check_live_macro_agencies()
    out = {
        "schema_version": "independent_layer3_external_ground_truth_v1",
        "sec_edgar_live_spot_check": sec_res,
        "macro_agencies_live_spot_check": macro_res,
    }
    OUT_JSON.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
