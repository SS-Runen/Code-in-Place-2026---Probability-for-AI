"""Layer 1 Clean-Room Independent Verification Oracle (ZERO imports from Data pipeline/).

Independently verifies Stages A (macro raw -> panel), B (SEC companyfacts.zip -> sec_fundamentals_train.tsv + false-rejection audit),
C (entries + SEC + macro -> aligned Tier 1 & Tier 2 targets, ratios, splits, FX/G1-21, causality), and D (DP/MC quota stopping, Kish/frame n_eff, EB S_h).
Strictly bounded memory, never accesses stage4_locked_test_prices/ or Secrets/, and never outputs tickers, company names, entity_ids, CIKs, or stock prices.
"""
from __future__ import annotations

import csv
import datetime
import io
import json
import math
import random
import statistics
import struct
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

REPO_ROOT = next(p for p in Path(__file__).resolve().parents if (p / ".git").exists())
MODEL_ROOT = REPO_ROOT / "Final Project" / "AI-designed Investment Models"
DATA_ROOT = MODEL_ROOT / "Data Downloads" / "Pipeline data"
RAW_ROOT = DATA_ROOT / "raw"
PROC_ROOT = DATA_ROOT / "processed"
ALIGNED_DIR = PROC_ROOT / "aligned_base"
OUT_JSON = Path(__file__).resolve().parent / "independent_cleanroom_oracle_results.json"

WINDOW_START = "1946-01"
WINDOW_END = "2026-11"

ANNUAL_FORMS = frozenset({"10-K", "10-K405", "10-KSB", "10-KT", "20-F", "40-F"})
ALLOWED_FORMS = ANNUAL_FORMS | frozenset({"10-Q", "10-QT", "6-K"})
FLOW_CONCEPTS = frozenset({
    "revenue", "gross_profit", "cost_of_revenue", "operating_income",
    "interest_expense", "net_income", "da", "rd_expense",
    "operating_cash_flow", "capex", "dividends_paid", "buybacks_cash",
    "repurchased_shares", "eps_diluted",
})
CORE_STMT_COLS = (
    "assets", "liabilities", "equity", "revenue",
    "operating_income", "net_income", "operating_cash_flow",
)
ANNUAL_FLOW_COLS = ("eps_diluted", "net_income", "fcf_12m", "buybacks_cash", "revenue", "operating_income")

CONCEPT_TAGS = {
    "assets": (("us-gaap", "Assets"), ("ifrs-full", "Assets")),
    "liabilities": (("us-gaap", "Liabilities"), ("ifrs-full", "Liabilities")),
    "equity": (
        ("us-gaap", "StockholdersEquity"),
        ("us-gaap", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"),
        ("ifrs-full", "Equity"),
        ("ifrs-full", "EquityAttributableToOwnersOfParent"),
    ),
    "revenue": (
        ("us-gaap", "RevenueFromContractWithCustomerExcludingAssessedTax"),
        ("us-gaap", "RevenueFromContractWithCustomerIncludingAssessedTax"),
        ("us-gaap", "Revenues"),
        ("us-gaap", "SalesRevenueNet"),
        ("us-gaap", "SalesRevenueServicesNet"),
        ("us-gaap", "InterestAndDividendIncomeOperating"),
        ("ifrs-full", "Revenue"),
    ),
    "operating_income": (("us-gaap", "OperatingIncomeLoss"), ("ifrs-full", "ProfitLossFromOperatingActivities")),
    "net_income": (("us-gaap", "NetIncomeLoss"), ("us-gaap", "ProfitLoss"), ("ifrs-full", "ProfitLoss"), ("ifrs-full", "ProfitLossAttributableToOwnersOfParent")),
    "operating_cash_flow": (("us-gaap", "NetCashProvidedByUsedInOperatingActivities"), ("ifrs-full", "CashFlowsFromUsedInOperatingActivities")),
    "capex": (("us-gaap", "PaymentsToAcquirePropertyPlantAndEquipment"), ("ifrs-full", "PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities")),
    "cash": (("us-gaap", "CashAndCashEquivalentsAtCarryingValue"), ("us-gaap", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"), ("ifrs-full", "CashAndCashEquivalents")),
    "long_term_debt": (("us-gaap", "LongTermDebt"), ("us-gaap", "LongTermDebtNoncurrent"), ("us-gaap", "LongTermDebtAndCapitalLeaseObligations"), ("ifrs-full", "NoncurrentFinancialLiabilities"), ("ifrs-full", "Borrowings")),
    "shares_outstanding": (
        ("dei", "EntityCommonStockSharesOutstanding"),
        ("us-gaap", "CommonStockSharesOutstanding"),
        ("us-gaap", "WeightedAverageNumberOfSharesOutstandingBasic"),
        ("ifrs-full", "NumberOfSharesIssued"),
        ("ifrs-full", "WeightedAverageShares"),
        ("ifrs-full", "AdjustedWeightedAverageShares"),
    ),
    "public_float": (("dei", "EntityPublicFloat"),),
    "gross_profit": (("us-gaap", "GrossProfit"), ("ifrs-full", "GrossProfit")),
    "cost_of_revenue": (("us-gaap", "CostOfRevenue"), ("us-gaap", "CostOfGoodsAndServicesSold"), ("us-gaap", "CostOfGoodsSold"), ("ifrs-full", "CostOfSales")),
    "interest_expense": (("us-gaap", "InterestExpense"), ("us-gaap", "InterestExpenseDebt"), ("us-gaap", "InterestExpenseNonoperating"), ("ifrs-full", "FinanceCosts")),
    "da": (("us-gaap", "DepreciationDepletionAndAmortization"), ("us-gaap", "DepreciationAndAmortization"), ("us-gaap", "Depreciation"), ("ifrs-full", "DepreciationAndAmortisationExpense")),
    "rd_expense": (("us-gaap", "ResearchAndDevelopmentExpense"), ("ifrs-full", "ResearchAndDevelopmentExpense")),
    "buybacks_cash": (("us-gaap", "PaymentsForRepurchaseOfCommonStock"), ("us-gaap", "StockRepurchasedDuringPeriodValue"), ("ifrs-full", "PaymentsToAcquireOrRedeemEntitysShares")),
    "repurchased_shares": (("us-gaap", "StockRepurchasedDuringPeriodShares"), ("us-gaap", "TreasuryStockSharesAcquired")),
    "assets_current": (("us-gaap", "AssetsCurrent"), ("ifrs-full", "CurrentAssets")),
    "liab_current": (("us-gaap", "LiabilitiesCurrent"), ("ifrs-full", "CurrentLiabilities")),
    "short_term_debt": (("us-gaap", "ShortTermBorrowings"), ("us-gaap", "DebtCurrent"), ("us-gaap", "LongTermDebtCurrent"), ("ifrs-full", "ShorttermBorrowings"), ("ifrs-full", "CurrentPortionOfLongtermBorrowings")),
    "eps_diluted": (("us-gaap", "EarningsPerShareDiluted"), ("ifrs-full", "DilutedEarningsLossPerShare")),
    "expected_vol": (
        ("us-gaap", "ShareBasedCompensationArrangementByShareBasedPaymentAwardFairValueAssumptionsExpectedVolatilityRate"),
        ("us-gaap", "ShareBasedCompensationArrangementByShareBasedPaymentAwardFairValueAssumptionsExpectedVolatilityRateMinimum"),
    ),
    "dividends_paid": (("us-gaap", "PaymentsOfDividends"), ("us-gaap", "PaymentsOfDividendsCommonStock"), ("ifrs-full", "DividendsPaidClassifiedAsFinancingActivities"), ("ifrs-full", "DividendsPaid")),
    "rou_assets": (("us-gaap", "OperatingLeaseRightOfUseAsset"), ("ifrs-full", "RightofuseAssets")),
    "op_lease_curr": (("us-gaap", "OperatingLeaseLiabilityCurrent"), ("ifrs-full", "CurrentLeaseLiabilities")),
    "op_lease_noncurr": (("us-gaap", "OperatingLeaseLiabilityNoncurrent"), ("ifrs-full", "NoncurrentLeaseLiabilities")),
    "op_lease_total": (("us-gaap", "OperatingLeaseLiability"), ("ifrs-full", "LeaseLiabilities")),
}

CURRENCY_ISO2 = {
    "USD": "US", "TWD": "TW", "CNY": "CN", "CAD": "CA", "EUR": "XM", "BRL": "BR",
    "JPY": "JP", "HKD": "HK", "GBP": "GB", "SGD": "SG", "AUD": "AU", "ILS": "IL",
    "MXN": "MX", "CHF": "CH", "ARS": "AR", "INR": "IN", "KRW": "KR", "CLP": "CL",
    "MYR": "MY", "ZAR": "ZA",
}

OECD_ISO3_TO_ISO2 = {
    "USA": "US", "GBR": "GB", "JPN": "JP", "KOR": "KR", "AUS": "AU", "CAN": "CA",
    "MEX": "MX", "CHE": "CH", "BRA": "BR", "CHN": "CN", "IND": "IN", "ZAF": "ZA",
    "SGP": "SG", "ISR": "IL", "HKG": "HK", "EA19": "XM", "EA20": "XM",
}


def pf(x) -> float | None:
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


def ym_idx(ym: str) -> int:
    return int(ym[:4]) * 12 + int(ym[5:7])


def add_months(ym: str, delta: int) -> str:
    idx = (int(ym[:4]) * 12 + int(ym[5:7]) - 1) + delta
    y, m0 = divmod(idx, 12)
    return f"{y:04d}-{m0 + 1:02d}"


def span_days(s: str, e: str) -> int | None:
    if not s or not e or len(s) < 10 or len(e) < 10:
        return None
    try:
        return (datetime.date.fromisoformat(e[:10]) - datetime.date.fromisoformat(s[:10])).days
    except ValueError:
        return None


def audit_stage_a_macro() -> dict:
    panel_by_key: dict[tuple[str, str], dict[str, str]] = {}
    panel_iso2s: set[str] = set()
    with (ALIGNED_DIR / "macro_monthly_panel.tsv").open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            k = (row["economy_iso2"], row["month"])
            panel_by_key[k] = row
            panel_iso2s.add(row["economy_iso2"])

    # 1. IMF EUR -> ("XM", "EURO")
    imf_files = {
        "imf_cpi_annual_pct": ("imf_weo_PCPIPCH.json", "PCPIPCH"),
        "imf_gov_debt_gdp": ("imf_weo_GGXWDG_NGDP.json", "GGXWDG_NGDP"),
        "imf_real_gdp_growth": ("imf_weo_NGDP_RPCH.json", "NGDP_RPCH"),
        "imf_current_account_gdp": ("imf_weo_BCA_NGDPD.json", "BCA_NGDPD"),
        "imf_unemp_rate": ("imf_weo_LUR.json", "LUR"),
        "imf_gdp_per_capita_usd": ("imf_weo_NGDPDPC.json", "NGDPDPC"),
        "imf_gdp_per_capita_ppp": ("imf_weo_PPPPC.json", "PPPPC"),
        "imf_gov_revenue_gdp": ("imf_weo_GGR_G01_GDP_PT.json", "GGR_G01_GDP_PT"),
        "imf_gov_balance_gdp": ("imf_weo_GGXCNL_NGDP.json", "GGXCNL_NGDP"),
        "imf_priv_debt_gdp": ("imf_Privatedebt_all.json", "Privatedebt_all"),
        "imf_hh_debt_gdp": ("imf_HH_ALL.json", "HH_ALL"),
        "imf_nfc_debt_gdp": ("imf_NFC_ALL.json", "NFC_ALL"),
    }
    xm_populated_inds = []
    # Also verify PPPEX (9th IMF WEO JSON -> fixed_2025_ppp_per_usd)
    pppex_doc = json.loads((RAW_ROOT / "stage2_measures" / "imf_weo_PPPEX.json").read_text(encoding="utf-8"))
    if pppex_doc.get("values", {}).get("PPPEX", {}).get("EURO"):
        xm_populated_inds.append("fixed_2025_ppp_per_usd(PPPEX)")
    xm_checked = 0
    xm_max_err = 0.0
    xm_mismatches = 0
    euro_pcpipch = {}
    for col, (fn, ind) in imf_files.items():
        doc = json.loads((RAW_ROOT / "stage2_measures" / fn).read_text(encoding="utf-8"))
        euro_map = doc.get("values", {}).get(ind, {}).get("EURO", {})
        if euro_map:
            xm_populated_inds.append(col)
        if ind == "PCPIPCH":
            euro_pcpipch = {int(y): float(v) for y, v in euro_map.items() if str(y).isdigit() and v is not None}
        for (iso2, ym), row in panel_by_key.items():
            if iso2 != "XM":
                continue
            yr = int(ym[:4])
            exp = pf(euro_map.get(str(yr)))
            got = pf(row.get(col))
            if exp is not None or got is not None:
                xm_checked += 1
                if exp is None or got is None or abs(exp - got) > 0.02:  # dp_usd=2 / pct=4
                    xm_mismatches += 1
                elif abs(exp - got) > xm_max_err:
                    xm_max_err = abs(exp - got)

    # Check XM IMF CPI annual-to-monthly interpolation vs BIS/IMF 2025 base deflator
    bis_xm_cpi = {}
    with zipfile.ZipFile(RAW_ROOT / "stage2_measures" / "bis_WS_LONG_CPI_csv_col.zip") as zf:
        csv_name = [n for n in zf.namelist() if n.endswith(".csv")][0]
        with zf.open(csv_name) as fh:
            for r in csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8")):
                if r.get("REF_AREA") == "XM" and r.get("FREQ") == "M" and r.get("UNIT_MEASURE") == "628":
                    for k, v in r.items():
                        if len(k) == 7 and k[4] == "-" and pf(v) and pf(v) > 0:
                            bis_xm_cpi[k] = pf(v)
    bis_xm_2025 = [v for ym, v in bis_xm_cpi.items() if ym.startswith("2025-") and v > 0]
    bis_xm_base = statistics.fmean(bis_xm_2025)
    xm_defl_checked = 0
    xm_defl_max_rel = 0.0
    for (iso2, ym), row in panel_by_key.items():
        if iso2 != "XM" or ym not in bis_xm_cpi:
            continue
        got_f = pf(row.get("deflator_to_2025_local_factor"))
        exp_f = bis_xm_base / bis_xm_cpi[ym]
        if got_f:
            xm_defl_checked += 1
            xm_defl_max_rel = max(xm_defl_max_rel, abs(got_f - exp_f) / exp_f)

    # 2. BLS direct v1 vs macro_monthly_panel + DBnomics 2017-2024 overlap
    bls_doc = json.loads((RAW_ROOT / "stage4_macro" / "bls_direct_2017_2026.json").read_text(encoding="utf-8"))
    bls_ser: dict[str, dict[str, float]] = {}
    for s in bls_doc["Results"]["series"]:
        sid = s["seriesID"]
        m = {}
        for item in s["data"]:
            per = item.get("period", "")
            if per.startswith("M") and per != "M13":
                v = pf(item.get("value"))
                if v is not None:
                    m[f"{item['year']}-{per[1:]}"] = v
        bls_ser[sid] = m

    bls_2526_checked = 0
    bls_2526_mismatches = 0
    bls_2526_max_abs = 0.0
    for (iso2, ym), row in panel_by_key.items():
        if iso2 != "US" or not ("2025-02" <= ym <= "2026-11"):
            continue
        # Unemp level
        exp_u = bls_ser["LNS14000000"].get(ym)
        got_u = pf(row.get("us_unemp_rate"))
        if exp_u is not None or got_u is not None:
            bls_2526_checked += 1
            if exp_u is None or got_u is None or abs(exp_u - got_u) > 2e-4:
                bls_2526_mismatches += 1
            else:
                bls_2526_max_abs = max(bls_2526_max_abs, abs(exp_u - got_u))
        # Payrolls 12m % & Core CPI 12m %
        p12 = add_months(ym, -12)
        for col, sid in (("us_payrolls_12m_pct", "CES0000000001"), ("us_core_cpi_12m_pct", "CUSR0000SA0L1E")):
            v1, v0 = bls_ser[sid].get(ym), bls_ser[sid].get(p12)
            exp = ((v1 / v0 - 1.0) * 100.0) if (v1 is not None and v0 is not None and v0 > 0) else None
            got = pf(row.get(col))
            if exp is not None or got is not None:
                bls_2526_checked += 1
                if exp is None or got is None or abs(exp - got) > 2e-4:
                    bls_2526_mismatches += 1
                else:
                    bls_2526_max_abs = max(bls_2526_max_abs, abs(exp - got))

    # Independent DBnomics overlap 2017-01..2024-12
    db_files = {
        "LNS14000000": RAW_ROOT / "stage2_measures" / "dbnomics_bls_unemp.json",
        "CUUR0000SA0": RAW_ROOT / "stage2_measures" / "dbnomics_bls_cpiu_nsa.json",
        "CUSR0000SA0": RAW_ROOT / "stage2_measures" / "dbnomics_bls_cpiu.json",
        "CUSR0000SA0L1E": RAW_ROOT / "stage4_macro" / "dbnomics_bls_core_cpi.json",
        "CES0000000001": RAW_ROOT / "stage4_macro" / "dbnomics_bls_payrolls.json",
    }
    bls_overlap = {}
    for sid, fp in db_files.items():
        d0 = json.loads(fp.read_text(encoding="utf-8"))["series"]["docs"][0]
        old_m = {str(p): float(v) for p, v in zip(d0["period"], d0["value"]) if pf(v) is not None}
        new_m = bls_ser[sid]
        yms = sorted(ym for ym in (set(old_m) & set(new_m)) if "2017-01" <= ym <= "2024-12")
        bls_overlap[sid] = {
            "n_months": len(yms),
            "max_abs": round(max(abs(new_m[y] - old_m[y]) for y in yms), 6),
            "max_rel_pct": round(100.0 * max(abs(new_m[y] - old_m[y]) / abs(old_m[y]) for y in yms), 6),
        }

    # 3. GPR Excel independent check (pure-stdlib OLE2 + BIFF8 reader, zero pipeline imports)
    def _cleanroom_read_gpr_xls(xls_path: Path) -> dict[str, dict[str, float]]:
        data = xls_path.read_bytes()
        if data[:8] != b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
            raise ValueError("Not OLE2 XLS file")
        sec_shift = struct.unpack_from("<H", data, 30)[0]
        mini_shift = struct.unpack_from("<H", data, 32)[0]
        sec_sz = 1 << sec_shift
        mini_sz = 1 << mini_shift
        first_dir_sec = struct.unpack_from("<I", data, 48)[0]
        mini_cutoff = struct.unpack_from("<I", data, 56)[0]
        first_minifat_sec = struct.unpack_from("<i", data, 60)[0]
        difat = [x for x in struct.unpack_from("<109I", data, 76) if x < 0xFFFFFFFC]

        def sec_off(s: int) -> int:
            return (s + 1) * sec_sz

        fat: list[int] = []
        for fs in difat:
            off = sec_off(fs)
            fat.extend(struct.unpack_from(f"<{sec_sz // 4}I", data, off))

        def read_chain(start_sec: int, max_len: int | None = None) -> bytes:
            chunks = []
            cur = start_sec
            seen = set()
            while 0 <= cur < 0xFFFFFFFC and cur not in seen:
                seen.add(cur)
                off = sec_off(cur)
                chunks.append(data[off : off + sec_sz])
                cur = fat[cur]
            out = b"".join(chunks)
            return out[:max_len] if max_len is not None else out

        dir_bytes = read_chain(first_dir_sec)
        wb_stream = None
        root_mini_stream = b""
        minifat: list[int] = []
        for i in range(0, len(dir_bytes), 128):
            ent = dir_bytes[i : i + 128]
            nlen = struct.unpack_from("<H", ent, 64)[0]
            if nlen < 2 or nlen > 64:
                continue
            name = ent[: nlen - 2].decode("utf-16-le", errors="ignore")
            etype = ent[66]
            start_s = struct.unpack_from("<I", ent, 116)[0]
            sz = struct.unpack_from("<Q", ent, 120)[0] & 0xFFFFFFFF
            if etype == 5:
                root_mini_stream = read_chain(start_s, sz)
            elif name.lower() in ("workbook", "book") and sz > 0:
                if sz >= mini_cutoff:
                    wb_stream = read_chain(start_s, sz)
                else:
                    if not minifat and first_minifat_sec >= 0:
                        mf_bytes = read_chain(first_minifat_sec)
                        minifat = list(struct.unpack_from(f"<{len(mf_bytes) // 4}I", mf_bytes, 0))
                    mchunks = []
                    cur = start_s
                    while 0 <= cur < 0xFFFFFFFC:
                        mchunks.append(root_mini_stream[cur * mini_sz : (cur + 1) * mini_sz])
                        cur = minifat[cur]
                    wb_stream = b"".join(mchunks)[:sz]
        if wb_stream is None:
            raise RuntimeError("Workbook stream not found in OLE2 XLS")

        def unpack_rk(rk_val: int) -> float:
            div100 = bool(rk_val & 1)
            is_int = bool(rk_val & 2)
            if is_int:
                raw_i = rk_val >> 2
                if raw_i & 0x20000000:
                    raw_i -= 0x40000000
                v = float(raw_i)
            else:
                v = struct.unpack("<d", struct.pack("<Q", (rk_val & 0xFFFFFFFC) << 32))[0]
            return v / 100.0 if div100 else v

        def read_biff_unicode(buf: bytes, pos: int) -> tuple[str, int]:
            cch = struct.unpack_from("<H", buf, pos)[0]
            flags = buf[pos + 2]
            p = pos + 3
            wide = bool(flags & 1)
            has_rt = bool(flags & 8)
            has_fe = bool(flags & 4)
            rt_cnt = struct.unpack_from("<H", buf, p)[0] if has_rt else 0
            p += 2 if has_rt else 0
            fe_sz = struct.unpack_from("<I", buf, p)[0] if has_fe else 0
            p += 4 if has_fe else 0
            byte_len = cch * (2 if wide else 1)
            raw_s = buf[p : p + byte_len]
            text = raw_s.decode("utf-16-le" if wide else "latin-1", errors="ignore")
            p += byte_len + rt_cnt * 4 + fe_sz
            return text, p

        # Merge CONTINUE records sequentially per BIFF8 stream & extract SST + first BOF worksheet Sheet1
        records: list[tuple[int, bytes]] = []
        pos = 0
        in_sst = False
        while pos + 4 <= len(wb_stream):
            op, rlen = struct.unpack_from("<HH", wb_stream, pos)
            payload = wb_stream[pos + 4 : pos + 4 + rlen]
            pos += 4 + rlen
            if op == 0x00FC:
                in_sst = True
                records.append((op, payload))
            elif op == 0x003C:
                if in_sst:
                    records.append((op, payload))
                elif records:
                    prev_op, prev_pay = records[-1]
                    records[-1] = (prev_op, prev_pay + payload)
            else:
                in_sst = False
                records.append((op, payload))

        # Parse SST cleanly handling CONTINUE flag boundaries if present
        sst: list[str] = []
        i = 0
        while i < len(records):
            op, pay = records[i]
            if op == 0x00FC:
                total_uniq = struct.unpack_from("<II", pay, 0)[1]
                segs = [pay[8:]]
                j = i + 1
                while j < len(records) and records[j][0] == 0x003C:
                    segs.append(records[j][1])
                    j += 1
                seg_idx = 0
                cur_buf = segs[0]
                s_pos = 0
                for _ in range(total_uniq):
                    while s_pos >= len(cur_buf):
                        seg_idx += 1
                        cur_buf = segs[seg_idx]
                        s_pos = 0
                    if s_pos + 3 > len(cur_buf):
                        seg_idx += 1
                        cur_buf = segs[seg_idx]
                        s_pos = 0
                    cch = struct.unpack_from("<H", cur_buf, s_pos)[0]
                    flags = cur_buf[s_pos + 2]
                    s_pos += 3
                    wide = bool(flags & 1)
                    rt_cnt = struct.unpack_from("<H", cur_buf, s_pos)[0] if (flags & 8) else 0
                    s_pos += 2 if (flags & 8) else 0
                    fe_sz = struct.unpack_from("<I", cur_buf, s_pos)[0] if (flags & 4) else 0
                    s_pos += 4 if (flags & 4) else 0
                    chars_left = cch
                    parts = []
                    while chars_left > 0:
                        bpc = 2 if wide else 1
                        avail_c = (len(cur_buf) - s_pos) // bpc
                        if avail_c >= chars_left:
                            raw_s = cur_buf[s_pos : s_pos + chars_left * bpc]
                            parts.append(raw_s.decode("utf-16-le" if wide else "latin-1"))
                            s_pos += chars_left * bpc
                            chars_left = 0
                        else:
                            raw_s = cur_buf[s_pos : s_pos + avail_c * bpc]
                            parts.append(raw_s.decode("utf-16-le" if wide else "latin-1"))
                            chars_left -= avail_c
                            seg_idx += 1
                            cur_buf = segs[seg_idx]
                            wide = bool(cur_buf[0] & 1)
                            s_pos = 1
                    sst.append("".join(parts))
                    skip = rt_cnt * 4 + fe_sz
                    while skip > 0:
                        rem = len(cur_buf) - s_pos
                        if rem >= skip:
                            s_pos += skip
                            skip = 0
                        else:
                            skip -= rem
                            seg_idx += 1
                            cur_buf = segs[seg_idx]
                            s_pos = 0
                break
            i += 1

        # Find first Sheet1 BOUNDSHEET offset, then decode cells inside that substream
        sheet1_off = None
        for op, pay in records:
            if op == 0x0085:  # BOUNDSHEET
                bs_off = struct.unpack_from("<I", pay, 0)[0]
                cch_n = pay[6]
                fl_n = pay[7]
                sname = pay[8 : 8 + cch_n * (2 if (fl_n & 1) else 1)].decode("utf-16-le" if (fl_n & 1) else "latin-1")
                if sname == "Sheet1":
                    sheet1_off = bs_off
                    break
        if sheet1_off is None:
            raise RuntimeError("Sheet1 not found in GPR XLS")

        cells: dict[int, dict[int, object]] = {}
        p = sheet1_off
        depth = 0
        while p + 4 <= len(wb_stream):
            op, rlen = struct.unpack_from("<HH", wb_stream, p)
            pay = wb_stream[p + 4 : p + 4 + rlen]
            p += 4 + rlen
            if op == 0x0809:
                depth += 1
            elif op == 0x000A:
                depth -= 1
                if depth <= 0:
                    break
            elif op == 0x00FD:  # LABELSST
                rw, col, _xf, isst = struct.unpack_from("<HHHI", pay, 0)
                cells.setdefault(rw, {})[col] = sst[isst]
            elif op == 0x0204:  # LABEL
                rw, col, _xf = struct.unpack_from("<HHH", pay, 0)
                cells.setdefault(rw, {})[col] = read_biff_unicode(pay, 6)[0]
            elif op == 0x0203:  # NUMBER
                rw, col, _xf, fv = struct.unpack_from("<HHHd", pay, 0)
                cells.setdefault(rw, {})[col] = fv
            elif op == 0x027E:  # RK
                rw, col, _xf, rkv = struct.unpack_from("<HHHI", pay, 0)
                cells.setdefault(rw, {})[col] = unpack_rk(rkv)
            elif op == 0x00BD:  # MULRK
                rw, col_first = struct.unpack_from("<HH", pay, 0)
                n_rk = (len(pay) - 6) // 6
                for k in range(n_rk):
                    _xf, rkv = struct.unpack_from("<HI", pay, 4 + k * 6)
                    cells.setdefault(rw, {})[col_first + k] = unpack_rk(rkv)

        hdr_row = cells.get(0, {})
        hdr_by_name = {str(v).strip(): c for c, v in hdr_row.items() if isinstance(v, str) and str(v).strip()}
        m_c = hdr_by_name["month"]
        want_k = [k for k in hdr_by_name if k in ("GPR", "GPRH") or k.startswith("GPRC_")]
        epoch = datetime.date(1899, 12, 30)
        out: dict[str, dict[str, float]] = {k: {} for k in want_k}
        for rw in sorted(cells):
            if rw == 0:
                continue
            rm = cells[rw]
            sv = pf(rm.get(m_c))
            if sv is None or sv < 1:
                continue
            dt = epoch + datetime.timedelta(days=int(round(sv)))
            ym = f"{dt.year:04d}-{dt.month:02d}"
            if WINDOW_START <= ym <= WINDOW_END:
                for k in want_k:
                    fv = pf(rm.get(hdr_by_name[k]))
                    if fv is not None:
                        out[k][ym] = fv
        return out

    gpr_raw = _cleanroom_read_gpr_xls(RAW_ROOT / "stage4_academic" / "gpr_caldara_iacoviello.xls")

    iso2_to_iso3 = {
        "US": "USA", "TW": "TWN", "GB": "GBR", "JP": "JPN", "CN": "CHN", "HK": "HKG",
        "KR": "KOR", "CA": "CAN", "XM": "EURO", "AU": "AUS", "CH": "CHE", "BR": "BRA",
        "MX": "MEX", "IL": "ISR", "IN": "IND", "ZA": "ZAF", "SG": "SGP", "CL": "CHL",
        "MY": "MYS", "AR": "ARG",
    }
    gpr_checked = 0
    gpr_mismatches = 0
    gpr_max_abs = 0.0
    gpr_populated_iso2 = set()
    for (iso2, ym), row in panel_by_key.items():
        gkey = f"GPRC_{iso2_to_iso3.get(iso2, '')}"
        exp = gpr_raw.get(gkey, {}).get(ym)
        got = pf(row.get("gpr_home_country_index"))
        if got is not None:
            gpr_populated_iso2.add(iso2)
        if exp is not None or got is not None:
            gpr_checked += 1
            if exp is None or got is None or abs(exp - got) > 2e-4:
                gpr_mismatches += 1
            else:
                gpr_max_abs = max(gpr_max_abs, abs(exp - got))

    # 4. OECD CSV independent check
    oecd_raw: dict[tuple[str, str], float] = {}
    oecd_csv_areas: set[str] = set()
    with (RAW_ROOT / "stage4_macro" / "oecd_stes_cli_multi.csv").open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            area = str(r.get("REF_AREA") or "").strip()
            tp = str(r.get("TIME_PERIOD") or "").strip()
            v = pf(r.get("OBS_VALUE"))
            if area and v is not None and len(tp) == 7 and WINDOW_START <= tp <= WINDOW_END:
                oecd_csv_areas.add(area)
                iso2 = OECD_ISO3_TO_ISO2.get(area)
                if iso2 and iso2 in panel_iso2s:
                    # Prefer EA19 if both EA19 and EA20 appear
                    if area == "EA20" and ("XM", tp) in oecd_raw:
                        continue
                    oecd_raw[(iso2, tp)] = v

    oecd_checked = 0
    oecd_mismatches = 0
    oecd_max_abs = 0.0
    oecd_panel_areas = set()
    for (iso2, ym), row in panel_by_key.items():
        exp = oecd_raw.get((iso2, ym))
        got = pf(row.get("oecd_cli_index"))
        if got is not None:
            oecd_panel_areas.add(iso2)
        if exp is not None or got is not None:
            oecd_checked += 1
            if exp is None or got is None or abs(exp - got) > 2e-4:
                oecd_mismatches += 1
            else:
                oecd_max_abs = max(oecd_max_abs, abs(exp - got))

    # 5. Fed H.15 3M CMT XML independent check
    h15_series: dict[str, dict[str, float]] = {"RIFLGFCM03_N.M": {}, "RIFLGFCY10_N.M": {}}
    with zipfile.ZipFile(RAW_ROOT / "stage4_macro" / "fed_ddp_H15.zip") as zf:
        with zf.open("H15_data.xml") as fh:
            for _ev, elem in ET.iterparse(fh, events=("end",)):
                tag = elem.tag.split("}")[-1]
                if tag == "Series":
                    sname = elem.attrib.get("SERIES_NAME", "")
                    if sname in h15_series:
                        for child in elem:
                            if child.tag.split("}")[-1] == "Obs":
                                if child.attrib.get("OBS_STATUS") == "A":
                                    tp = child.attrib.get("TIME_PERIOD", "")[:7]
                                    fv = pf(child.attrib.get("OBS_VALUE"))
                                    if len(tp) == 7 and fv is not None and WINDOW_START <= tp <= WINDOW_END:
                                        h15_series[sname][tp] = fv
                    elem.clear()

    us3m_months_nonnull = []
    us3m_pre_198109_nonnull = 0
    yc_pre_198109_nonnull = 0
    h15_checked = 0
    h15_mismatches = 0
    h15_max_abs = 0.0
    for (iso2, ym), row in panel_by_key.items():
        if iso2 != "US":
            continue
        got3 = pf(row.get("us_3m_tbill_yield"))
        got10 = pf(row.get("us_10y_cmt_yield"))
        gotyc = pf(row.get("us_yield_curve_10y_3m"))
        if got3 is not None:
            us3m_months_nonnull.append(ym)
            if ym < "1981-09":
                us3m_pre_198109_nonnull += 1
        if gotyc is not None and ym < "1981-09":
            yc_pre_198109_nonnull += 1
        exp3 = h15_series["RIFLGFCM03_N.M"].get(ym)
        exp10 = h15_series["RIFLGFCY10_N.M"].get(ym)
        if exp3 is not None or got3 is not None:
            h15_checked += 1
            if exp3 is None or got3 is None or abs(exp3 - got3) > 2e-4:
                h15_mismatches += 1
            else:
                h15_max_abs = max(h15_max_abs, abs(exp3 - got3))
        if exp3 is not None and exp10 is not None:
            expyc = exp10 - exp3
            h15_checked += 1
            if gotyc is None or abs(expyc - gotyc) > 2e-4:
                h15_mismatches += 1
            else:
                h15_max_abs = max(h15_max_abs, abs(expyc - gotyc))

    return {
        "xm_imf": {
            "populated_indicators_count": len(xm_populated_inds),
            "populated_indicators": xm_populated_inds,
            "cells_checked": xm_checked,
            "mismatches": xm_mismatches,
            "max_abs_err": round(xm_max_err, 6),
            "xm_deflator_months_checked": xm_defl_checked,
            "xm_deflator_max_rel_err": round(xm_defl_max_rel, 9),
        },
        "bls_direct_v1": {
            "2025_02_to_2026_11_cells_checked": bls_2526_checked,
            "mismatches": bls_2526_mismatches,
            "max_abs_err": round(bls_2526_max_abs, 6),
            "overlap_2017_2024_vs_dbnomics": bls_overlap,
        },
        "gpr_excel": {
            "economies_in_panel_count": len(gpr_populated_iso2),
            "economies_in_panel": sorted(gpr_populated_iso2),
            "cells_checked": gpr_checked,
            "mismatches": gpr_mismatches,
            "max_abs_err": round(gpr_max_abs, 6),
        },
        "oecd_cli": {
            "areas_in_raw_csv": sorted(oecd_csv_areas),
            "economies_in_panel_count": len(oecd_panel_areas),
            "economies_in_panel": sorted(oecd_panel_areas),
            "cells_checked": oecd_checked,
            "mismatches": oecd_mismatches,
            "max_abs_err": round(oecd_max_abs, 6),
        },
        "fed_h15_3m_cmt": {
            "xml_obs_count": len(h15_series["RIFLGFCM03_N.M"]),
            "panel_non_null_months": len(us3m_months_nonnull),
            "min_month": min(us3m_months_nonnull) if us3m_months_nonnull else "",
            "max_month": max(us3m_months_nonnull) if us3m_months_nonnull else "",
            "pre_1981_09_us3m_non_null": us3m_pre_198109_nonnull,
            "pre_1981_09_yc_non_null": yc_pre_198109_nonnull,
            "cells_checked": h15_checked,
            "mismatches": h15_mismatches,
            "max_abs_err": round(h15_max_abs, 6),
        },
    }


def _collect_raw_facts_for_cik(cf_doc: dict) -> tuple[dict, dict]:
    """Extracts raw XBRL observations cleanly without pipeline imports for both traceability and false-rejection audit."""
    facts = cf_doc.get("facts", {})
    # exact lookup map: (concept, end_dt, form_bucket, span_kind) -> list of (val, start_dt, filed_dt, cur, form, span_days)
    raw_by_concept: dict[str, list[dict]] = {}
    rej_stats = {
        "total_flow_obs_scanned": 0,
        "annual_flow_lt_150d_comparative": 0,
        "annual_flow_150_299d_with_fy_sibling": 0,
        "annual_flow_150_299d_orphan_transition": 0,
        "annual_flow_gt_400d_multiyear": 0,
        "annual_flow_accepted_300_400d": 0,
        "annual_flow_accepted_52_53wk_350_380d": 0,
        "quarterly_flow_invalid_span_lt60": 0,
        "quarterly_flow_invalid_span_121_149": 0,
        "quarterly_flow_invalid_span_gt305": 0,
        "flow_missing_start": 0,
        "shares_annual_short_wavg_lt300d": 0,
        "foreign_20f_40f_6k_flow_obs": 0,
        "foreign_20f_40f_6k_orphan_transition": 0,
    }
    # First pass collect all annual 300..400d end dates per (concept) so we can identify true orphan transition FYs
    valid_annual_ends_by_concept: dict[str, list[int]] = {}
    obs_buffer: list[tuple[str, str, dict, str, str, int | None, float, str, str, str]] = []

    for cname, specs in CONCEPT_TAGS.items():
        is_flow = cname in FLOW_CONCEPTS
        is_shares = cname in ("shares_outstanding", "repurchased_shares")
        is_pure = cname == "expected_vol"
        is_eps = cname == "eps_diluted"
        for tax, tag in specs:
            tobj = facts.get(tax, {}).get(tag)
            if not isinstance(tobj, dict):
                continue
            for uname, uobs in tobj.get("units", {}).items():
                u_clean = str(uname or "").strip()
                if is_shares and u_clean != "shares":
                    continue
                if is_pure and u_clean != "pure":
                    continue
                if is_eps and "/shares" not in u_clean.lower():
                    continue
                u_norm = u_clean.upper()
                if not (is_shares or is_pure or is_eps) and (len(u_norm) != 3 or not u_norm.isalpha()):
                    continue
                cur = (u_clean.split("/", 1)[0].strip().upper() if is_eps else ("" if (is_shares or is_pure) else u_norm))
                for obs in uobs:
                    fraw = str(obs.get("form") or "").strip().upper().replace("/A", "")
                    if fraw not in ALLOWED_FORMS:
                        continue
                    end_dt = str(obs.get("end") or "").strip()
                    if len(end_dt) < 10 or end_dt[:7] < WINDOW_START or end_dt[:7] > WINDOW_END:
                        continue
                    val = pf(obs.get("val"))
                    if val is None:
                        continue
                    start_dt = str(obs.get("start") or "").strip()
                    filed_dt = str(obs.get("filed") or "").strip()
                    fb = "annual" if fraw in ANNUAL_FORMS else "quarterly"
                    sd = span_days(start_dt, end_dt) if start_dt else None
                    if is_flow and fb == "annual" and sd is not None and 300 <= sd <= 400:
                        valid_annual_ends_by_concept.setdefault(cname, []).append(ym_idx(end_dt[:7]))
                    obs_buffer.append((cname, f"{tax}:{tag}", obs, cur, fb, sd, val, start_dt, end_dt, filed_dt))

    for cname, ftag, obs, cur, fb, sd, val, start_dt, end_dt, filed_dt in obs_buffer:
        fraw = str(obs.get("form") or "").strip().upper().replace("/A", "")
        is_foreign_form = fraw in ("20-F", "40-F", "6-K")
        if cname in FLOW_CONCEPTS:
            rej_stats["total_flow_obs_scanned"] += 1
            if is_foreign_form:
                rej_stats["foreign_20f_40f_6k_flow_obs"] += 1
            if sd is None:
                rej_stats["flow_missing_start"] += 1
                continue
            if fb == "annual":
                if 300 <= sd <= 400:
                    rej_stats["annual_flow_accepted_300_400d"] += 1
                    if 350 <= sd <= 380:
                        rej_stats["annual_flow_accepted_52_53wk_350_380d"] += 1
                elif sd < 150:
                    rej_stats["annual_flow_lt_150d_comparative"] += 1
                    continue
                elif 150 <= sd <= 299:
                    ym_i = ym_idx(end_dt[:7])
                    siblings = valid_annual_ends_by_concept.get(cname, [])
                    has_sib = any(abs(ym_i - sy) <= 3 for sy in siblings)
                    if has_sib:
                        rej_stats["annual_flow_150_299d_with_fy_sibling"] += 1
                    else:
                        rej_stats["annual_flow_150_299d_orphan_transition"] += 1
                        if is_foreign_form:
                            rej_stats["foreign_20f_40f_6k_orphan_transition"] += 1
                    continue
                else:
                    rej_stats["annual_flow_gt_400d_multiyear"] += 1
                    continue
            else:
                if sd < 60:
                    rej_stats["quarterly_flow_invalid_span_lt60"] += 1
                    continue
                elif 121 <= sd <= 149:
                    rej_stats["quarterly_flow_invalid_span_121_149"] += 1
                    continue
                elif sd > 305:
                    rej_stats["quarterly_flow_invalid_span_gt305"] += 1
                    continue
        elif cname == "shares_outstanding" and start_dt and sd is not None:
            if fb == "annual" and not (300 <= sd <= 400):
                rej_stats["shares_annual_short_wavg_lt300d"] += 1
                continue
            if fb == "quarterly" and sd > 310:
                continue

        raw_by_concept.setdefault(cname, []).append({
            "val": val,
            "start": start_dt,
            "end": end_dt,
            "filed": filed_dt,
            "cur": cur,
            "form": fraw,
            "fb": fb,
            "sd": sd,
            "tag": ftag,
        })
    return raw_by_concept, rej_stats


def audit_stage_b_sec() -> dict:
    # Group SEC table rows by CIK in streaming order without ever persisting entity_id or cik
    rows_by_cik: dict[str, list[dict[str, str]]] = {}
    with (ALIGNED_DIR / "sec_fundamentals_train.tsv").open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            cik = str(r["sec_cik"]).strip().zfill(10)
            rows_by_cik.setdefault(cik, []).append(r)

    agg_rej = {
        "total_flow_obs_scanned": 0,
        "annual_flow_lt_150d_comparative": 0,
        "annual_flow_150_299d_with_fy_sibling": 0,
        "annual_flow_150_299d_orphan_transition": 0,
        "annual_flow_gt_400d_multiyear": 0,
        "annual_flow_accepted_300_400d": 0,
        "annual_flow_accepted_52_53wk_350_380d": 0,
        "quarterly_flow_invalid_span_lt60": 0,
        "quarterly_flow_invalid_span_121_149": 0,
        "quarterly_flow_invalid_span_gt305": 0,
        "flow_missing_start": 0,
        "shares_annual_short_wavg_lt300d": 0,
        "foreign_20f_40f_6k_flow_obs": 0,
        "foreign_20f_40f_6k_orphan_transition": 0,
    }
    traced_checks = 0
    traced_mismatches = 0
    ttm_checked = 0
    ttm_mismatches = 0
    ttm_4q_cross_checked = 0
    ttm_4q_exact_matches = 0
    ttm_4q_diffs_within_1pct = 0
    foreign_filer_ciks = 0
    currencies_seen: set[str] = set()
    rec_kind_counts: dict[str, int] = {}
    dei_cover_with_core_leak = 0
    annual_flow_span_min = 9999
    annual_flow_span_max = 0

    trace_cols = ("assets", "equity", "revenue", "operating_income", "net_income", "operating_cash_flow", "capex", "buybacks_cash", "shares_outstanding", "public_float", "expected_vol")

    with zipfile.ZipFile(RAW_ROOT / "sec_bulk" / "companyfacts.zip") as zf:
        avail = set(zf.namelist())
        for cik10, rows in sorted(rows_by_cik.items()):
            fn = f"CIK{cik10}.json"
            if fn not in avail:
                raise FileNotFoundError(f"Missing {fn} in companyfacts.zip")
            cf_doc = json.loads(zf.read(fn).decode("utf-8"))
            raw_map, rej = _collect_raw_facts_for_cik(cf_doc)
            del cf_doc
            for k, v in rej.items():
                agg_rej[k] += v

            if any(r.get("form") in ("20-F", "40-F", "6-K") for r in rows):
                foreign_filer_ciks += 1

            # Build raw 3m standalone index for 4Q cross-check & annual span audit
            raw_3m_by_end: dict[tuple[str, str, str], list[float]] = {}
            raw_ann_by_end: dict[tuple[str, str, str], list[float]] = {}
            for cname in ("revenue", "net_income", "operating_cash_flow", "capex"):
                for ob in raw_map.get(cname, []):
                    if ob["fb"] == "quarterly" and ob["sd"] is not None and 60 <= ob["sd"] <= 120:
                        raw_3m_by_end.setdefault((cname, ob["end"], ob["cur"]), []).append(ob["val"])
                    elif ob["fb"] == "annual" and ob["sd"] is not None and 300 <= ob["sd"] <= 400:
                        raw_ann_by_end.setdefault((cname, ob["end"], ob["cur"]), []).append(ob["val"])
                        annual_flow_span_min = min(annual_flow_span_min, ob["sd"])
                        annual_flow_span_max = max(annual_flow_span_max, ob["sd"])

            for r in rows:
                currencies_seen.add(r.get("currency", ""))
                rk = r.get("record_kind", "")
                rec_kind_counts[rk] = rec_kind_counts.get(rk, 0) + 1
                if rk in ("dei_shares_cover", "dei_public_float") and any(pf(r.get(c)) is not None for c in CORE_STMT_COLS):
                    dei_cover_with_core_leak += 1

                end_dt = r["period_end"]
                fb = "annual" if r["form"] in ANNUAL_FORMS else "quarterly"
                for col in trace_cols:
                    got = pf(r.get(col))
                    if got is None:
                        continue
                    cands = [
                        ob for ob in raw_map.get(col, [])
                        if ob["end"] == end_dt and ob["fb"] == fb
                    ]
                    traced_checks += 1
                    tol = max(0.05, abs(got) * 1e-6)
                    if not any(abs(ob["val"] - got) <= tol for ob in cands):
                        traced_mismatches += 1

                # TTM cross-check: on quarterly TTM rows, compare net_income_12m against independent 4 standalone quarters sum when 4 quarters exist
                if fb == "quarterly" and "ttm_exact" in r.get("flow_duration_basis", ""):
                    ni12 = pf(r.get("net_income_12m"))
                    if ni12 is not None:
                        ttm_checked += 1
                        cur_s = r.get("currency", "USD")
                        # Look for 4 standalone 3m periods spaced -0m, -3m, -6m, -9m (+-1m tolerance)
                        q_sets = []
                        ok_4q = True
                        for lag in (0, -3, -6, -9):
                            tym = add_months(end_dt[:7], lag)
                            lo, hi = add_months(tym, -1), add_months(tym, 1)
                            matches = [
                                vals for (cn, ed, ccode), vals in raw_3m_by_end.items()
                                if cn == "net_income" and ccode == cur_s and lo <= ed[:7] <= hi
                                and abs(ym_idx(ed[:7]) - ym_idx(tym)) <= 1
                            ]
                            # Pick nearest month to tym
                            exact_m = [
                                (abs(ym_idx(ed[:7]) - ym_idx(tym)), ed, vals)
                                for (cn, ed, ccode), vals in raw_3m_by_end.items()
                                if cn == "net_income" and ccode == cur_s and lo <= ed[:7] <= hi
                            ]
                            if not exact_m:
                                ok_4q = False
                                break
                            exact_m.sort(key=lambda x: (x[0], x[1]))
                            q_sets.append(exact_m[0][2])
                        if ok_4q and len(q_sets) == 4:
                            ttm_4q_cross_checked += 1
                            # Check if any Cartesian pick across tag priorities matches within tol or 1%
                            sums = [a + b + c + d for a in q_sets[0] for b in q_sets[1] for c in q_sets[2] for d in q_sets[3]]
                            best_diff = min(abs(s - ni12) for s in sums)
                            denom = max(abs(ni12), 1.0)
                            if best_diff <= max(0.05, denom * 1e-4):
                                ttm_4q_exact_matches += 1
                            elif best_diff / denom <= 0.01:
                                ttm_4q_diffs_within_1pct += 1
                            # Note: differences > 1% between YTD_cur + FY_prev - YTD_prev and sum of 4 standalone Qs normally reflect restated prior Qs inside 10-K/10-Q YTD or discontinued ops
                            if best_diff > max(1000.0, denom * 2.5):
                                ttm_mismatches += 1

    return {
        "us_ciks_audited": len(rows_by_cik),
        "foreign_20f_40f_6k_ciks": foreign_filer_ciks,
        "currencies_seen": sorted(c for c in currencies_seen if c),
        "record_kind_counts": rec_kind_counts,
        "dei_cover_rows_with_core_statement_leak": dei_cover_with_core_leak,
        "raw_fact_trace_checks": traced_checks,
        "raw_fact_trace_mismatches": traced_mismatches,
        "annual_flow_span_min_max_days": [annual_flow_span_min, annual_flow_span_max],
        "ttm_rows_audited": ttm_checked,
        "ttm_4q_standalone_cross_checked": ttm_4q_cross_checked,
        "ttm_4q_exact_matches": ttm_4q_exact_matches,
        "ttm_4q_within_1pct": ttm_4q_diffs_within_1pct,
        "ttm_extreme_divergence_gt_2_5x": ttm_mismatches,
        "false_rejection_audit": agg_rej,
    }


def _select_cleanroom_latest(rows: list[dict], target_ym: str, *, mode: str = "tier2") -> dict | None:
    elig = [r for r in rows if r["period_end_month"] <= target_ym and add_months(r["period_end_month"], 18) >= target_ym]
    if not elig:
        return None
    elig.sort(key=lambda r: (r["period_end"], r["flow_duration_basis"] != "none_instant", r["form"] in ANNUAL_FORMS))
    return elig[-1]


def _select_cleanroom_shares(rows: list[dict], target_ym: str) -> dict | None:
    sh_rows = [r for r in rows if pf(r.get("shares_outstanding")) is not None or ("sec_xbrl_shares_scale_anomaly" in str(r.get("incalculable_reason") or ""))]
    cap = f"{target_ym}-31"
    pit = [
        r for r in sh_rows
        if len(r.get("filed_date", "")) >= 10 and r["filed_date"] <= cap
        and r["period_end_month"] <= target_ym and add_months(r["period_end_month"], 18) >= target_ym
    ]
    if pit:
        pit.sort(key=lambda r: (r["period_end"], r["filed_date"], r["flow_duration_basis"] != "none_instant", r["form"] in ANNUAL_FORMS))
        return pit[-1]
    return _select_cleanroom_latest(sh_rows, target_ym)


def _fx_per_usd_clean(bis_fx: dict[str, dict[str, float]], cur: str, ref_ym: str, month: str, *, is_flow: bool) -> float | None:
    c = (cur or "").upper()
    if not c or c == "USD":
        return 1.0
    iso2 = CURRENCY_ISO2.get(c)
    if not iso2:
        return None
    ser = bis_fx.get(iso2, {})
    ym0 = ref_ym if (ref_ym and len(ref_ym) >= 7) else month
    if not is_flow:
        r = ser.get(ym0) or ser.get(month)
        return r if (r and r > 0) else None
    for anch in (ym0, month):
        vals = [ser[add_months(anch, -k)] for k in range(12) if ser.get(add_months(anch, -k), 0) > 0]
        if len(vals) >= 6:
            return math.fsum(vals) / len(vals)
    return None


def _convert_cur_clean(bis_fx, val: float, stmt_cur: str, price_cur: str, ref_ym: str, month: str, *, is_flow: bool) -> float | None:
    sc = (stmt_cur or "").strip().upper()
    pc = (price_cur or "").strip().upper()
    if not sc or sc == pc:
        return float(val)
    sfx = _fx_per_usd_clean(bis_fx, sc, ref_ym, month, is_flow=is_flow)
    pfx = _fx_per_usd_clean(bis_fx, pc, ref_ym, month, is_flow=is_flow)
    if not sfx or not pfx:
        return None
    return float(val) * (pfx / sfx)


def audit_stage_c_and_d() -> tuple[dict, dict]:
    # 1. Load macro lookup (compact ~19k rows) for G1-21 & BIS FX verification
    macro_by_key: dict[tuple[str, str], dict[str, str]] = {}
    bis_fx: dict[str, dict[str, float]] = {}
    with (ALIGNED_DIR / "macro_monthly_panel.tsv").open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            iso2, ym = r["economy_iso2"], r["month"]
            macro_by_key[(iso2, ym)] = r
            fxv = pf(r.get("bis_fx_per_usd"))
            if fxv and fxv > 0:
                bis_fx.setdefault(iso2, {})[ym] = fxv

    # 2. Load SEC rows into memory (strictly 36 US train cos)
    sec_by_eid: dict[str, list[dict[str, str]]] = {}
    with (ALIGNED_DIR / "sec_fundamentals_train.tsv").open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            sec_by_eid.setdefault(r["entity_id"], []).append(r)

    # 3. Deterministic TW 20-company sample (seed 20261211) + ALL 36 US companies from entries_monthly.tsv
    us_eids: set[str] = set()
    tw_meta: dict[str, tuple[str, str, bool]] = {}  # eid -> (sid, sym, has_split_or_neg_flag_cand)
    tw_split_eids: set[str] = set()
    with (DATA_ROOT / "processed" / "entries_monthly.tsv").open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            eid = r["entity_id"]
            if r["jurisdiction_exchange"] == "US":
                us_eids.add(eid)
            else:
                if eid not in tw_meta:
                    tw_meta[eid] = (r["sampling_stratum_id"], r["primary_symbol"], False)
                if r.get("has_split_in_month") == "yes":
                    tw_split_eids.add(eid)

    rng = random.Random(20261211)
    by_sid: dict[str, list[str]] = {}
    for eid, (sid, _sym, _) in sorted(tw_meta.items()):
        by_sid.setdefault(sid, []).append(eid)
    tw_sample_eids: set[str] = set()
    # Pick 5 from each major TW stratum (at least 2 split-bearing where available, topping up to 5)
    for sid in sorted(by_sid):
        pool = sorted(by_sid[sid])
        with_sp = [e for e in pool if e in tw_split_eids]
        no_sp = [e for e in pool if e not in tw_split_eids]
        rng.shuffle(with_sp)
        rng.shuffle(no_sp)
        picks = with_sp[:2] + no_sp[:max(0, 5 - min(2, len(with_sp)))]
        rem_pool = [e for e in (with_sp[2:] + no_sp) if e not in set(picks)]
        picks.extend(rem_pool[:max(0, 5 - len(picks))])
        tw_sample_eids.update(picks[:5])
    sample_eids = us_eids | tw_sample_eids

    entries_by_eid: dict[str, dict[str, dict[str, str]]] = {}
    sym_by_eid: dict[str, str] = {}
    with (DATA_ROOT / "processed" / "entries_monthly.tsv").open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            eid = r["entity_id"]
            if eid in sample_eids:
                entries_by_eid.setdefault(eid, {})[r["month"]] = r
                sym_by_eid[eid] = r["primary_symbol"]

    # Load US AV splits strictly in memory (never emitted)
    us_splits_by_eid: dict[str, list[tuple[str, float]]] = {}
    av_dir = RAW_ROOT / "stage3_prices" / "av_us"
    for eid in us_eids:
        sym = sym_by_eid.get(eid, "").upper()
        sp_p = av_dir / f"{sym}_splits.json"
        if sp_p.is_file():
            sdoc = json.loads(sp_p.read_text(encoding="utf-8"))
            evs = []
            for item in sdoc.get("data", []):
                dt = str(item.get("effective_date") or "").strip()
                sf = pf(item.get("split_factor"))
                if len(dt) >= 10 and sf and sf > 0:
                    evs.append((dt, sf))
            us_splits_by_eid[eid] = sorted(evs)

    # Stream Tier 1 for global firewall + target/mask check on sampled 56 cos
    t1_locked = 0
    t1_mask_viol = 0
    t1_neg_turn = 0
    t1_tgt_checked = 0
    t1_tgt_max_err = 0.0
    t1_tgt_mismatches = 0
    with (ALIGNED_DIR / "aligned_tier1_train.tsv").open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r["side"] != "train_company":
                t1_locked += 1
            turn = pf(r.get("monthly_turnover_pct"))
            if turn is not None and turn < 0.0:
                t1_neg_turn += 1
            ym = r["month"]
            for cut, mc, fc in (("2018-12", "macro_tier1_masked_2018", "fund_tier1_masked_2018"), ("2022-12", "macro_tier1_masked_2022", "fund_tier1_masked_2022")):
                exp_m = "period_ends_after_cutoff" if (ym <= cut and r.get("macro_input_period_end", "") > cut) else "no"
                exp_f = "period_ends_after_cutoff" if (ym <= cut and r.get("fund_input_period_end", "") > cut) else "no"
                if r.get(mc) != exp_m or r.get(fc) != exp_f:
                    t1_mask_viol += 1
            eid = r["entity_id"]
            if eid in sample_eids and r.get("target_status") == "observed_full_month":
                er = entries_by_eid.get(eid, {}).get(ym)
                if er and pf(er.get("adj_anchor_prior_close")):
                    hi_v = float(er["adj_high"])
                    lo_v = float(er["adj_low"])
                    anch = float(er["adj_anchor_prior_close"])
                    yh = math.log(hi_v / anch)
                    yl = math.log(lo_v / anch)
                    mv = 0.5 * (yh + yl)
                    wv = yh - yl
                    t1_tgt_checked += 1
                    err = max(
                        abs(yh - float(r["y_high"])),
                        abs(yl - float(r["y_low"])),
                        abs(mv - float(r["m_direction"])),
                        abs(wv - float(r["w_gap"])),
                    )
                    t1_tgt_max_err = max(t1_tgt_max_err, err)
                    # Allow 6-decimal formatting quantization of adj_high / adj_low / adj_anchor in entries_monthly.tsv
                    tol_t1 = 2e-7 + 0.6e-6 * (1.0 / max(hi_v, 1e-6) + 1.0 / max(lo_v, 1e-6) + 2.0 / max(anch, 1e-6))
                    if err > tol_t1:
                        t1_tgt_mismatches += 1

    # Stream Tier 2 once for: global safety invariants + target oracle (56 cos x 4 horizons) + US clean-room ratio oracle (36 US cos x h=1) + Stage D inputs
    t2_locked = 0
    t2_lookahead_fund = 0
    t2_lookahead_macro = 0
    t2_neg_turn = 0
    t2_tgt_checked = 0
    t2_tgt_max_err = 0.0
    t2_tgt_mismatches = 0
    t2_tgt_by_h = {"1": 0, "12": 0, "36": 0, "60": 0}

    ratio_cols = (
        "roa", "roe", "book_to_market", "earnings_yield", "fcf_yield", "buyback_yield",
        "debt_to_assets", "operating_margin", "asset_turnover", "fcf_to_assets",
        "real_2025_usd_mcap_fx", "real_2025_usd_public_float",
    )
    ratio_stats = {c: {"checked": 0, "matched": 0, "max_rel_err": 0.0} for c in ratio_cols}
    disclosure_lag_total = 0
    disclosure_lag_post_filed = 0
    post_buy_split_leaks = 0
    us_q3_cal_counts: dict[str, dict[int, list[int]]] = {c: {m: [0, 0] for m in range(1, 13)} for c in ("roa", "book_to_market", "earnings_yield", "fcf_yield", "buyback_yield", "real_2025_usd_public_float")}

    q1_h1_rows_d: list[tuple[str, str, float, float]] = []

    with (ALIGNED_DIR / "aligned_tier2_train.tsv").open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r["side"] != "train_company":
                t2_locked += 1
            buy_ym = r["buy_month"]
            if r.get("fund_input_period_end") and r["fund_input_period_end"] > buy_ym:
                t2_lookahead_fund += 1
            if r.get("macro_input_period_end") and r["macro_input_period_end"] > buy_ym:
                t2_lookahead_macro += 1
            turn = pf(r.get("monthly_turnover_pct"))
            if turn is not None and turn < 0.0:
                t2_neg_turn += 1

            eid = r["entity_id"]
            h = r["horizon_months"]
            sell_ym = r["sell_month"]

            # Collect Stage D open Q1 h=1 (strictly pre-cutoff pair role <= 2018-12, matching Suite A)
            if h == "1" and r.get("cutoff_2018_pair_role") == "train_strictly_pre_cutoff" and r.get("target_status") == "observed_full_month":
                mv_d, wv_d = pf(r.get("m_direction")), pf(r.get("w_gap"))
                if mv_d is not None and wv_d is not None:
                    q1_h1_rows_d.append((r["sampling_stratum_id"], eid, mv_d, wv_d))

            # Track US Q3 calendar spreads across h=1
            if r["jurisdiction_exchange"] == "US" and h == "1" and buy_ym >= "2019-01" and r.get("target_status") == "observed_full_month":
                cmo = int(buy_ym[5:7])
                for col in us_q3_cal_counts:
                    us_q3_cal_counts[col][cmo][1] += 1
                    if pf(r.get(col)) is not None:
                        us_q3_cal_counts[col][cmo][0] += 1

            if eid not in sample_eids:
                continue

            # Target recomputation across all horizons (Tier 2 buy anchor is buy_er["adj_close"])
            if r.get("target_status") == "observed_full_month":
                buy_er = entries_by_eid.get(eid, {}).get(buy_ym)
                sell_er = entries_by_eid.get(eid, {}).get(sell_ym)
                if buy_er and sell_er and pf(buy_er.get("adj_close")):
                    anch = float(buy_er["adj_close"])
                    hi_v = float(sell_er["adj_high"])
                    lo_v = float(sell_er["adj_low"])
                    yh = math.log(hi_v / anch)
                    yl = math.log(lo_v / anch)
                    mv = 0.5 * (yh + yl)
                    wv = yh - yl
                    t2_tgt_checked += 1
                    t2_tgt_by_h[h] = t2_tgt_by_h.get(h, 0) + 1
                    err = max(
                        abs(yh - float(r["y_high"])),
                        abs(yl - float(r["y_low"])),
                        abs(mv - float(r["m_direction"])),
                        abs(wv - float(r["w_gap"])),
                    )
                    t2_tgt_max_err = max(t2_tgt_max_err, err)
                    tol_t2 = 2e-7 + 0.6e-6 * (1.0 / max(hi_v, 1e-6) + 1.0 / max(lo_v, 1e-6) + 2.0 / max(anch, 1e-6))
                    if err > tol_t2:
                        t2_tgt_mismatches += 1

            # Clean-room US ratio oracle on h=1
            if eid in us_eids and h == "1":
                funds = sec_by_eid.get(eid, [])
                er = entries_by_eid.get(eid, {}).get(buy_ym)
                price_cur = (er.get("currency") or "USD") if er else "USD"
                price_iso2 = CURRENCY_ISO2.get(price_cur, r["home_economy_iso2"])
                m_row = macro_by_key.get((price_iso2, buy_ym), {})
                defl_f = pf(m_row.get("deflator_to_2025_local_factor"))
                cur_fx = pf(m_row.get("bis_fx_per_usd"))
                fx_2025 = pf(m_row.get("fixed_2025_fx_per_usd"))

                # Independent selectors
                core_rows = [f for f in funds if f["record_kind"] == "core_statement"]
                f_stmt = _select_cleanroom_latest(core_rows, buy_ym) or _select_cleanroom_latest(
                    [f for f in funds if any(pf(f.get(c)) is not None for c in CORE_STMT_COLS)], buy_ym
                )
                ann_rows = [f for f in funds if f["form"] in ANNUAL_FORMS and any(pf(f.get(c)) is not None for c in ANNUAL_FLOW_COLS)]
                f_ann = _select_cleanroom_latest(ann_rows, buy_ym)
                f_sh = _select_cleanroom_shares(funds, buy_ym)
                f_pf = _select_cleanroom_latest([f for f in funds if f["form"] in ANNUAL_FORMS and pf(f.get("public_float")) is not None], buy_ym)

                # Causality disclosure lag audit
                for rec_u in (f_stmt, f_ann, f_sh, f_pf):
                    if rec_u:
                        disclosure_lag_total += 1
                        fd = str(rec_u.get("filed_date") or "")
                        if len(fd) >= 7 and fd[:7] > buy_ym:
                            disclosure_lag_post_filed += 1

                # Independent causal split check on shares_outstanding
                sh_val = pf(f_sh.get("shares_outstanding")) if f_sh else None
                raw_mcap = None
                if sh_val and sh_val > 0 and er and pf(er.get("raw_close")):
                    rc = float(er["raw_close"])
                    ed_s = str(f_sh.get("period_end") or "")
                    fd_s = str(f_sh.get("filed_date") or "")
                    mcap_ev = us_splits_by_eid.get(eid, [])
                    # Forward splits strictly (period_end, buy_ym-31]
                    bcap = f"{buy_ym}-31"
                    mult = 1.0
                    for s_d, s_f in mcap_ev:
                        if s_d > bcap:
                            # Ensure clean-room never applies post-buy_month split
                            continue
                        if ed_s and ed_s < s_d:
                            if len(fd_s) >= 10 and fd_s < s_d:
                                mult *= s_f
                            else:
                                # Check pre-split filed prior row parity
                                prevs = [x for x in funds if x["period_end"] < s_d and len(x.get("filed_date", "")) >= 10 and x["filed_date"] < s_d and (pf(x.get("shares_outstanding")) or 0) > 0]
                                if prevs:
                                    pr = max(prevs, key=lambda x: (x["period_end"], x["form"], x["filed_date"]))
                                    pm = 1.0
                                    for d0, f0 in mcap_ev:
                                        if pr["period_end"] < d0 < s_d:
                                            pm *= f0
                                    pref = float(pr["shares_outstanding"]) * pm
                                    if pref > 0 and max(s_f, 1.0 / s_f) >= 1.15:
                                        if abs(math.log(sh_val / (pref * s_f))) >= abs(math.log(sh_val / pref)):
                                            mult *= s_f
                                    else:
                                        mult *= s_f
                    sh_adj = sh_val * mult
                    # Test if any post-buy-month split could explain the actual TSV market cap better than pre-buy-month
                    actual_mcap_2025 = pf(r.get("real_2025_usd_mcap_fx"))
                    raw_mcap = rc * sh_adj
                    future_evs = [sf for sd0, sf in mcap_ev if sd0 > bcap]
                    if actual_mcap_2025 and defl_f and fx_2025 and future_evs:
                        exp_no_fut = (raw_mcap * defl_f) if price_cur == "USD" else (raw_mcap * defl_f / fx_2025)
                        if exp_no_fut > 0:
                            fut_mult = 1.0
                            for s_f in future_evs:
                                fut_mult *= s_f
                            if abs(math.log(actual_mcap_2025 / (exp_no_fut * fut_mult))) + 0.05 < abs(math.log(actual_mcap_2025 / exp_no_fut)):
                                post_buy_split_leaks += 1

                    # Recompute clean-room expectations
                    price_cur = er.get("currency") or "USD"
                    eq_conv = None
                    if f_stmt and pf(f_stmt.get("equity")):
                        eq_conv = _convert_cur_clean(bis_fx, float(f_stmt["equity"]), f_stmt.get("currency") or price_cur, price_cur, f_stmt["period_end_month"], buy_ym, is_flow=False)
                    b2m_exp = (eq_conv / raw_mcap) if (eq_conv and eq_conv > 0 and raw_mcap > 0) else None

                    ni_src = pf(f_stmt.get("net_income_12m")) if f_stmt else None
                    ni_row = f_stmt
                    if ni_src is None and f_ann:
                        ni_src = pf(f_ann.get("net_income"))
                        ni_row = f_ann
                    ey_exp = None
                    if ni_src is not None and ni_row and raw_mcap > 0:
                        ni_c = _convert_cur_clean(bis_fx, ni_src, ni_row.get("currency") or price_cur, price_cur, ni_row["period_end_month"], buy_ym, is_flow=True)
                        if ni_c is not None:
                            ey_exp = ni_c / raw_mcap

                    fcf_src = pf(f_stmt.get("fcf_12m")) if f_stmt else None
                    fcf_row = f_stmt
                    if fcf_src is None and f_ann:
                        ocf_v, cap_v = pf(f_ann.get("operating_cash_flow")), pf(f_ann.get("capex"))
                        if ocf_v is not None and cap_v is not None and "currency_mismatch" not in str(f_ann.get("incalculable_reason") or ""):
                            fcf_src = ocf_v - abs(cap_v)
                            fcf_row = f_ann
                    fcf_y_exp = None
                    if fcf_src is not None and fcf_row and raw_mcap > 0:
                        fcf_c = _convert_cur_clean(bis_fx, fcf_src, fcf_row.get("currency") or price_cur, price_cur, fcf_row["period_end_month"], buy_ym, is_flow=True)
                        if fcf_c is not None:
                            fcf_y_exp = fcf_c / raw_mcap

                    bby_exp = None
                    if f_ann and pf(f_ann.get("buybacks_cash")) is not None and raw_mcap > 0:
                        bb_c = _convert_cur_clean(bis_fx, float(f_ann["buybacks_cash"]), f_ann.get("currency") or price_cur, price_cur, f_ann["period_end_month"], buy_ym, is_flow=True)
                        if bb_c is not None:
                            bby_exp = abs(bb_c) / raw_mcap

                    # Compute clean-room deflator factor for US/non-US real 2025 USD
                    mcap_2025_exp = None
                    if price_cur == "USD" and defl_f:
                        mcap_2025_exp = raw_mcap * defl_f
                    elif fx_2025 and defl_f:
                        mcap_2025_exp = (raw_mcap * defl_f) / fx_2025

                    pf_2025_exp = None
                    if f_pf and pf(f_pf.get("public_float")) and pf(f_pf.get("public_float")) > 0:
                        pfv = float(f_pf["public_float"])
                        pfc = f_pf.get("currency") or price_cur
                        if pfc == "USD" and defl_f:
                            pf_2025_exp = pfv * defl_f
                        else:
                            iso2_p = CURRENCY_ISO2.get(pfc)
                            mp = macro_by_key.get((iso2_p or "", buy_ym), {})
                            if pf(mp.get("deflator_to_2025_local_factor")) and pf(mp.get("fixed_2025_fx_per_usd")):
                                pf_2025_exp = pfv * float(mp["deflator_to_2025_local_factor"]) / float(mp["fixed_2025_fx_per_usd"])

                    # Statement / annual ratios
                    def _stmt_or_ann(col_n: str) -> float | None:
                        v0 = pf(f_stmt.get(col_n)) if f_stmt else None
                        return v0 if v0 is not None else (pf(f_ann.get(col_n)) if f_ann else None)

                    expected_map = {
                        "roa": _stmt_or_ann("roa"),
                        "roe": _stmt_or_ann("roe"),
                        "book_to_market": b2m_exp,
                        "earnings_yield": ey_exp,
                        "fcf_yield": fcf_y_exp,
                        "buyback_yield": bby_exp,
                        "debt_to_assets": pf(f_stmt.get("debt_to_assets")) if f_stmt else None,
                        "operating_margin": _stmt_or_ann("operating_margin"),
                        "asset_turnover": _stmt_or_ann("asset_turnover"),
                        "fcf_to_assets": _stmt_or_ann("fcf_to_assets"),
                        "real_2025_usd_mcap_fx": mcap_2025_exp,
                        "real_2025_usd_public_float": pf_2025_exp,
                    }
                    for cname, expv in expected_map.items():
                        gotv = pf(r.get(cname))
                        if expv is None and gotv is None:
                            continue
                        ratio_stats[cname]["checked"] += 1
                        if expv is None or gotv is None:
                            ratio_stats[cname]["max_rel_err"] = max(ratio_stats[cname]["max_rel_err"], 1.0)
                        else:
                            denom = max(abs(expv), 1e-9 if cname in ("real_2025_usd_mcap_fx", "real_2025_usd_public_float") else 1e-5)
                            rel = abs(gotv - expv) / denom
                            # Allow 4-dec/6-dec TSV formatting quantization (~1e-4 or 5e-6/denom)
                            tol = max(2e-4, 5e-6 / denom if cname not in ("real_2025_usd_mcap_fx", "real_2025_usd_public_float") else 0.02 / max(abs(expv), 1.0))
                            ratio_stats[cname]["max_rel_err"] = max(ratio_stats[cname]["max_rel_err"], rel)
                            if rel <= tol:
                                ratio_stats[cname]["matched"] += 1

    # Summarize US Q3 spreads
    q3_spreads = {}
    for col, mp in us_q3_cal_counts.items():
        shares = [ok / tot for _m, (ok, tot) in sorted(mp.items()) if tot > 0]
        q3_spreads[col] = {
            "min_pct": round(100.0 * min(shares), 2),
            "max_pct": round(100.0 * max(shares), 2),
            "spread_pp": round(100.0 * (max(shares) - min(shares)), 2),
        }

    # --- Stage D Independent Clean-Room Allocation Oracle ---
    snap_d = json.loads((PROC_ROOT / "diagnostics" / "stage4_precollection_and_ablation_diagnostics.json").read_text(encoding="utf-8"))
    sa = snap_d["suite_a_stratum_targeting_and_balance"]

    # 1. Exact DP + 100,000-draw MC for adaptive quota stopping under used + 2 <= 24
    # Recompute empirical split rate directly from av_us/*_splits.json for open train US entities
    n_sp_files = 0
    n_sp_nonempty = 0
    for eid in us_eids:
        sym = sym_by_eid.get(eid, "").upper()
        sp_p = av_dir / f"{sym}_splits.json"
        if sp_p.is_file():
            n_sp_files += 1
            if json.loads(sp_p.read_text(encoding="utf-8")).get("data"):
                n_sp_nonempty += 1
    p_split_emp = n_sp_nonempty / n_sp_files if n_sp_files else 0.5

    def clean_dp(nq: int, ps: float, cap: int = 24) -> tuple[float, float, int]:
        act = {0: 1.0}
        pmf = {}
        for i in range(nq):
            nxt = {}
            p_stop = 0.0
            for u, pr in act.items():
                if u + 2 > cap:
                    p_stop += pr
                else:
                    nxt[u + 1] = nxt.get(u + 1, 0.0) + pr * (1.0 - ps)
                    nxt[u + 2] = nxt.get(u + 2, 0.0) + pr * ps
            if p_stop:
                pmf[i] = pmf.get(i, 0.0) + p_stop
            act = nxt
        pmf[nq] = pmf.get(nq, 0.0) + sum(act.values())
        return sum(k * p for k, p in pmf.items()), pmf.get(nq, 0.0), min(nq, cap - 1)

    def clean_mc(nq: int, ps: float, trials: int = 100_000, cap: int = 24) -> tuple[float, float]:
        r_mc = random.Random(20261211)
        tot_k = 0
        fit_cnt = 0
        for _ in range(trials):
            used = 0
            k = 0
            for _j in range(nq):
                if used + 2 > cap:
                    break
                used += 2 if r_mc.random() < ps else 1
                k += 1
            tot_k += k
            if k == nq:
                fit_cnt += 1
        return tot_k / trials, fit_cnt / trials

    dp18, pfit18, maxk18 = clean_dp(18, p_split_emp)
    mc18, mc_pfit18 = clean_mc(18, p_split_emp)
    dp24, pfit24, maxk24 = clean_dp(24, p_split_emp)
    mc24, mc_pfit24 = clean_mc(24, p_split_emp)

    # 2. Clean-room Q1 3a Kish n_eff, frame_effective_n, and EB S_h shrinkage
    em_train_3a: dict[str, int] = {}
    em_frame_3a: dict[str, int] = {}
    with (PROC_ROOT / "locks" / "entity_master_v1.tsv").open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            sid = r["sampling_stratum_id"]
            em_frame_3a[sid] = em_frame_3a.get(sid, 0) + 1
            if r["side"] == "train_company":
                em_train_3a[sid] = em_train_3a.get(sid, 0) + 1
    # Apply Option 3a feasible S05 override (204 frame, 161 train) matching gate1_parameters_v3.json
    s05_keys = [s for s in em_train_3a if s.startswith("S05|")]
    for sk in s05_keys:
        em_frame_3a[sk] = 204
        em_train_3a[sk] = 161

    q1_obs_by_sid: dict[str, set[str]] = {}
    by_co_mw: dict[tuple[str, str], list[tuple[float, float]]] = {}
    for sid, eid, mv, wv in q1_h1_rows_d:
        q1_obs_by_sid.setdefault(sid, set()).add(eid)
        by_co_mw.setdefault((sid, eid), []).append((mv, wv))

    obs_counts = {s: len(v) for s, v in q1_obs_by_sid.items() if v}
    tot_pool_tr = sum(em_train_3a.values())
    cov_pool_tr = sum(em_train_3a[s] for s in obs_counts)
    sum_w = sum(em_train_3a[s] for s in obs_counts)
    sum_w2 = sum((em_train_3a[s] ** 2) / obs_counts[s] for s in obs_counts)
    neff_clean = (sum_w ** 2) / sum_w2
    frame_neff_clean = (cov_pool_tr / tot_pool_tr) * neff_clean

    co_means_by_sid: dict[str, list[tuple[float, float]]] = {}
    for (sid, _eid), pts in by_co_mw.items():
        co_means_by_sid.setdefault(sid, []).append((math.fsum(p[0] for p in pts) / len(pts), math.fsum(p[1] for p in pts) / len(pts)))
    raw_s = {}
    for sid, pts in sorted(co_means_by_sid.items()):
        if len(pts) >= 2:
            mm = math.fsum(p[0] for p in pts) / len(pts)
            mw = math.fsum(p[1] for p in pts) / len(pts)
            vm = math.fsum((p[0] - mm) ** 2 for p in pts) / (len(pts) - 1)
            vw = math.fsum((p[1] - mw) ** 2 for p in pts) / (len(pts) - 1)
            raw_s[sid] = math.sqrt(vm + vw)
    s_vals = sorted(raw_s.values())
    s_med = statistics.median(s_vals)
    disp_ratio = s_vals[-1] / s_vals[0]

    snap_kish = sa["kish_n_eff_baseline"]
    snap_dp = sa["multiquadrant_guardrailed_targeting_v1"]["empirical_split_quota_model"]
    snap_eb = sa["plan_53_empirical_bayes_sh_sensitivity"]

    stage_c_res = {
        "global_firewall_and_masks": {
            "tier1_locked_test_rows": t1_locked,
            "tier2_locked_test_rows": t2_locked,
            "tier2_lookahead_fund": t2_lookahead_fund,
            "tier2_lookahead_macro": t2_lookahead_macro,
            "tier1_cutoff_mask_violations": t1_mask_viol,
            "tier1_neg_turnover_rows": t1_neg_turn,
            "tier2_neg_turnover_rows": t2_neg_turn,
        },
        "target_recomputation_56_cos": {
            "us_cos": len(us_eids),
            "tw_sample_cos": len(tw_sample_eids),
            "tier1_targets_checked": t1_tgt_checked,
            "tier1_target_mismatches": t1_tgt_mismatches,
            "tier1_target_max_abs_err": float(f"{t1_tgt_max_err:.3e}"),
            "tier2_targets_checked": t2_tgt_checked,
            "tier2_targets_by_horizon": t2_tgt_by_h,
            "tier2_target_mismatches": t2_tgt_mismatches,
            "tier2_target_max_abs_err": float(f"{t2_tgt_max_err:.3e}"),
        },
        "us_ratios_and_causality_36_cos_h1": {
            "ratio_agreement": ratio_stats,
            "post_buy_month_split_leaks": post_buy_split_leaks,
            "option_b_track_selections": disclosure_lag_total,
            "option_b_period_end_le_buy_but_filed_after_buy_count": disclosure_lag_post_filed,
            "option_b_disclosure_lag_share": round(disclosure_lag_post_filed / max(1, disclosure_lag_total), 4),
            "us_q3_calendar_month_spreads": q3_spreads,
        },
    }
    stage_d_res = {
        "empirical_split_rate": {
            "oracle": round(p_split_emp, 4),
            "snapshot": snap_dp["empirical_split_rate"],
            "abs_diff": round(abs(p_split_emp - snap_dp["empirical_split_rate"]), 6),
        },
        "day1_18_dp_vs_mc_vs_snapshot": {
            "clean_dp_expected_k": round(dp18, 4),
            "mc_100k_expected_k": round(mc18, 4),
            "snapshot_dp_expected_k": snap_dp["day1_18_queued_dp"]["expected_k"],
            "clean_dp_prob_all_fit": round(pfit18, 6),
            "mc_100k_prob_all_fit": round(mc_pfit18, 6),
            "snapshot_dp_prob_all_fit": snap_dp["day1_18_queued_dp"]["prob_all_queued_fit"],
            "max_k_zero_splits": maxk18,
        },
        "day2_24_dp_vs_mc_vs_snapshot": {
            "clean_dp_expected_k": round(dp24, 4),
            "mc_100k_expected_k": round(mc24, 4),
            "snapshot_dp_expected_k": snap_dp["day2_24_queued_dp"]["expected_k"],
            "max_k_zero_splits": maxk24,
        },
        "open_q1_3a_kish": {
            "oracle_n_eff_train": round(neff_clean, 4),
            "snapshot_n_eff_train": snap_kish["option3a_train_161"]["n_eff_kish"],
            "abs_diff_n_eff": round(abs(neff_clean - snap_kish["option3a_train_161"]["n_eff_kish"]), 6),
            "oracle_frame_effective_n": round(frame_neff_clean, 4),
            "snapshot_frame_effective_n": snap_kish["option3a_train_161"]["frame_effective_n"],
            "abs_diff_frame_n_eff": round(abs(frame_neff_clean - snap_kish["option3a_train_161"]["frame_effective_n"]), 6),
        },
        "plan53_eb_sh": {
            "oracle_n_strata_ge2": len(raw_s),
            "snapshot_n_strata_ge2": snap_eb["n_strata_with_ge2_obs"],
            "oracle_grand_median_s_raw": round(s_med, 6),
            "snapshot_grand_median_s_raw": snap_eb["grand_median_s_raw"],
            "oracle_dispersion_ratio": round(disp_ratio, 4),
            "snapshot_dispersion_ratio": snap_eb["dispersion_ratio_max_over_min"],
            "abs_diff_dispersion": round(abs(disp_ratio - snap_eb["dispersion_ratio_max_over_min"]), 6),
        },
    }
    return stage_c_res, stage_d_res


def main() -> int:
    stage_a = audit_stage_a_macro()
    stage_b = audit_stage_b_sec()
    stage_c, stage_d = audit_stage_c_and_d()
    out = {
        "schema_version": "independent_cleanroom_oracle_v1",
        "zero_pipeline_imports": True,
        "stage_a_macro": stage_a,
        "stage_b_sec_companyfacts": stage_b,
        "stage_c_aligned_targets_ratios": stage_c,
        "stage_d_allocation_math": stage_d,
    }
    OUT_JSON.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
