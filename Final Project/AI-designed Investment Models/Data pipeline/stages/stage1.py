"""Stage 1 (`census-frame`) execution: builds the unsplit multi-jurisdiction entity catalog, SEC bulk filing/XBRL anchor-item census, survivorship gauge, balance table, and 7-dimension collapsed strata proposals (zero prices fetched, zero split labels assigned).

Written on 2026-12-11 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Sections 4, 5, 6, 13.1, and 17.
"""
import collections
import csv
import datetime
import io
import json
import sys
import time
import urllib.parse
import zipfile
from pathlib import Path

from core.fetch_guard import (
    DEFAULT_MAX_BYTES_PER_RESPONSE,
    DEFAULT_MIN_FREE_DISK_GB,
    compute_wait_seconds_reusing_fetch_pages,
    detect_alpha_vantage_non_data_notice,
    fetch_url_bounded,
    load_fetch_pages_module,
    read_secret_at_runtime,
)
from core.indexes import (
    ALPHA_VANTAGE_ROLLING_WINDOW_HOURS,
    append_dataset_index_row,
    append_download_index_row,
    count_requests_in_utc_day,
    format_quota_window_refusal_message,
    inspect_source_quota_window,
)
from core.registry import check_data_fetch_allowed, load_source_registry
from core.retention import decide_batch_overwrite_action
from core.run_record import build_run_record_dict, sha256_file, write_error_run_record, write_run_record
from core.stratification import (
    classify_listing_era,
    collapse_seven_dimension_strata,
    compute_frame_balance_table,
    min_stratum_population_for_exact_split,
)

# Explicit pre-computed bounded cap from Stage 0 HEAD measurements (1.37 GiB & 1.51 GiB -> 2.05 GiB cap)
SEC_BULK_MAX_BYTES = 2_200_000_000
STAGE1_STANDARD_MAX_BYTES = 40_000_000


class AlphaVantageQuotaWindowError(RuntimeError):
    """Raised when Stage 1 Alpha Vantage listing fetch is blocked pre-flight or fails on server quota/HTTP error."""

    def __init__(self, message, *, exit_code=2, failure_category="pre_flight_quota_window_blocked", quota_info=None):
        super().__init__(message)
        self.exit_code = int(exit_code)
        self.failure_category = str(failure_category)
        self.quota_info = quota_info

ANNUAL_FORM_TYPES = frozenset({"10-K", "10-K405", "10-KSB", "10-KT", "20-F", "40-F"})
DOMESTIC_ANNUAL_FORMS = frozenset({"10-K", "10-K405", "10-KSB", "10-KT"})
FOREIGN_ANNUAL_FORMS = frozenset({"20-F", "40-F"})
DELISTING_FORM_PREFIXES = ("15", "25")

# 12 canonical SEC anchor concepts covering both US-GAAP and IFRS taxonomies (Version 4 Section 3.4 & Stage 2)
SEC_ANCHOR_CONCEPTS = (
    ("assets", (("us-gaap", "Assets"), ("ifrs-full", "Assets"))),
    ("liabilities", (("us-gaap", "Liabilities"), ("ifrs-full", "Liabilities"), ("us-gaap", "LiabilitiesAndStockholdersEquity"))),
    (
        "equity",
        (
            ("us-gaap", "StockholdersEquity"),
            ("us-gaap", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"),
            ("ifrs-full", "Equity"),
        ),
    ),
    (
        "revenue",
        (
            ("us-gaap", "Revenues"),
            ("us-gaap", "RevenueFromContractWithCustomerExcludingAssessedTax"),
            ("us-gaap", "SalesRevenueNet"),
            ("us-gaap", "RevenueFromContractWithCustomerIncludingAssessedTax"),
            ("ifrs-full", "Revenue"),
        ),
    ),
    ("operating_income", (("us-gaap", "OperatingIncomeLoss"), ("ifrs-full", "ProfitLossFromOperatingActivities"))),
    (
        "net_income",
        (
            ("us-gaap", "NetIncomeLoss"),
            ("us-gaap", "ProfitLoss"),
            ("ifrs-full", "ProfitLoss"),
            ("ifrs-full", "ProfitLossAttributableToOwnersOfParent"),
        ),
    ),
    (
        "operating_cash_flow",
        (
            ("us-gaap", "NetCashProvidedByUsedInOperatingActivities"),
            ("ifrs-full", "CashFlowsFromUsedInOperatingActivities"),
        ),
    ),
    (
        "capex",
        (
            ("us-gaap", "PaymentsToAcquirePropertyPlantAndEquipment"),
            ("ifrs-full", "PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities"),
        ),
    ),
    (
        "cash",
        (
            ("us-gaap", "CashAndCashEquivalentsAtCarryingValue"),
            ("us-gaap", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"),
            ("ifrs-full", "CashAndCashEquivalents"),
        ),
    ),
    (
        "long_term_debt",
        (
            ("us-gaap", "LongTermDebt"),
            ("us-gaap", "LongTermDebtNoncurrent"),
            ("us-gaap", "LongTermDebtAndCapitalLeaseObligations"),
            ("ifrs-full", "NoncurrentFinancialLiabilities"),
            ("ifrs-full", "Borrowings"),
        ),
    ),
    (
        "shares_outstanding",
        (
            ("dei", "EntityCommonStockSharesOutstanding"),
            ("us-gaap", "CommonStockSharesOutstanding"),
            ("us-gaap", "WeightedAverageNumberOfSharesOutstandingBasic"),
            ("ifrs-full", "NumberOfSharesIssued"),
        ),
    ),
    (
        "dividends_or_payouts",
        (
            ("us-gaap", "PaymentsOfDividends"),
            ("us-gaap", "PaymentsOfDividendsCommonStock"),
            ("us-gaap", "DividendsCommonStockCash"),
            ("us-gaap", "PaymentsForRepurchaseOfCommonStock"),
            ("ifrs-full", "DividendsPaid"),
        ),
    ),
)

STAGE1_FETCH_SPECS = (
    {
        "fetch_id": "av_listing_active",
        "source_id": "alpha_vantage",
        "url_template": "https://www.alphavantage.co/query?function=LISTING_STATUS&apikey={SECRET}",
        "secret_mode": "query",
        "max_bytes": STAGE1_STANDARD_MAX_BYTES,
        "rel_subpath": "stage1_frame/av_listing_active.csv",
        "description": "Alpha Vantage active US listings CSV",
    },
    {
        "fetch_id": "av_listing_delisted",
        "source_id": "alpha_vantage",
        "url_template": "https://www.alphavantage.co/query?function=LISTING_STATUS&state=delisted&apikey={SECRET}",
        "secret_mode": "query",
        "max_bytes": STAGE1_STANDARD_MAX_BYTES,
        "rel_subpath": "stage1_frame/av_listing_delisted.csv",
        "description": "Alpha Vantage delisted US listings CSV",
    },
    {
        "fetch_id": "sec_tickers_exchange",
        "source_id": "sec_edgar",
        "url_template": "https://www.sec.gov/files/company_tickers_exchange.json",
        "secret_mode": "sec_ua",
        "max_bytes": STAGE1_STANDARD_MAX_BYTES,
        "rel_subpath": "stage1_frame/sec_tickers_exchange.json",
        "description": "SEC EDGAR company_tickers_exchange.json",
    },
    {
        "fetch_id": "sec_submissions_zip",
        "source_id": "sec_edgar_bulk_index",
        "url_template": "https://www.sec.gov/Archives/edgar/daily-index/bulkdata/submissions.zip",
        "secret_mode": "sec_ua",
        "max_bytes": SEC_BULK_MAX_BYTES,
        "rel_subpath": "sec_bulk/submissions.zip",
        "description": "SEC EDGAR nightly submissions.zip bulk archive (read_once=yes; streamed without unpacking)",
    },
    {
        "fetch_id": "sec_companyfacts_zip",
        "source_id": "sec_edgar_bulk_index",
        "url_template": "https://www.sec.gov/Archives/edgar/daily-index/xbrl/companyfacts.zip",
        "secret_mode": "sec_ua",
        "max_bytes": SEC_BULK_MAX_BYTES,
        "rel_subpath": "sec_bulk/companyfacts.zip",
        "description": "SEC EDGAR nightly companyfacts.zip bulk archive (read_once=yes; streamed without unpacking)",
    },
    {
        "fetch_id": "twse_listed_companies",
        "source_id": "twse_taiwan",
        "url_template": "https://openapi.twse.com.tw/v1/opendata/t187ap03_L",
        "secret_mode": "none",
        "max_bytes": STAGE1_STANDARD_MAX_BYTES,
        "rel_subpath": "stage1_frame/twse_listed_companies.json",
        "description": "TWSE OpenAPI listed companies directory",
    },
    {
        "fetch_id": "twse_suspended_companies",
        "source_id": "twse_taiwan",
        "url_template": "https://openapi.twse.com.tw/v1/company/suspendListingCsvAndHtml",
        "secret_mode": "none",
        "max_bytes": STAGE1_STANDARD_MAX_BYTES,
        "rel_subpath": "stage1_frame/twse_suspended_companies.json",
        "description": "TWSE OpenAPI suspended/delisted companies directory",
    },
)


def normalize_ticker_variants(ticker):
    """Returns canonical uppercase ticker and dot/dash normalized variants for deterministic joining. Pure function."""
    raw = str(ticker or "").strip().upper()
    if not raw:
        return ()
    variants = [raw]
    for a, b in (("-", "."), (".", "-"), ("/", ".")):
        alt = raw.replace(a, b)
        if alt not in variants:
            variants.append(alt)
    return tuple(variants)


def normalize_sec_size_class(category_str):
    """Maps SEC EDGAR filer category text to canonical sec_size_class. Pure function."""
    low = str(category_str or "").lower()
    if "large accelerated" in low:
        return "large_accelerated"
    if "non-accelerated" in low:
        return "non_accelerated"
    if "accelerated" in low:
        return "accelerated"
    if "smaller reporting" in low:
        return "smaller_reporting"
    return "unknown"


def classify_us_security_subtype(symbol, name):
    """Classifies a US Alpha Vantage 'Stock' row into common_stock_or_adr vs explicit non-common derivative/preferred/debt subtypes. Pure function."""
    n = str(name or "").lower()
    s = str(symbol or "").upper().strip()
    if "-WS" in s or s.endswith("WS") or s.endswith("-W") or "warrant" in n or "when issued" in n:
        return "warrant_or_when_issued"
    if "-U" in s or " - units" in n or " units " in n or n.endswith(" units") or " unit " in n:
        return "spac_unit"
    if "-R" in s or " rights" in n or n.endswith(" right") or " right " in n:
        return "rights"
    if "-P-" in s or "-P" in s or "preferred" in n or "depositary shares" in n or "cum red" in n or ("series " in n and ("%" in n or "pref" in n or "pfd" in n)):
        return "preferred_or_dep_pref"
    if (
        "notes due" in n
        or "debentures" in n
        or "subordinated" in n
        or "senior notes" in n
        or "trust preferred" in n
        or "2x long" in n
        or "2x short" in n
        or "3x " in n
        or "leveraged" in n
        or ("daily " in n and ("long" in n or "short" in n))
    ):
        return "debt_note_or_leveraged_etp"
    return "common_stock_or_adr"


_CORP_SUFFIX_TOKENS = frozenset({
    "inc", "incorporated", "corp", "corporation", "co", "company", "ltd", "limited",
    "plc", "sa", "nv", "ag", "se", "lp", "llc", "llp", "holdings", "holding", "group",
    "class", "common", "ordinary", "shares", "stock", "adr", "ads", "new", "the", "de",
})


def normalize_issuer_name_for_exact_match(name):
    """Normalizes a legal issuer name (removing periods so S.A./N.V./L.P. collapse cleanly, then dropping standard corporate suffixes) for exact deterministic matching. Pure function."""
    no_dots = str(name or "").lower().replace(".", "")
    cleaned = "".join(ch if ch.isalnum() else " " for ch in no_dots)
    tokens = [tok for tok in cleaned.split() if tok and tok not in _CORP_SUFFIX_TOKENS]
    if len(tokens) < 1:
        return ""
    joined = " ".join(tokens)
    return joined if len(joined) >= 4 else ""


def parse_alpha_vantage_listings_csv(csv_text, default_status):
    """Parses Alpha Vantage LISTING_STATUS CSV text into normalized row dicts and summary counts. Pure function."""
    rows = []
    asset_counts = collections.Counter()
    reader = csv.DictReader(io.StringIO(csv_text))
    for r in reader:
        sym = (r.get("symbol") or "").strip().upper()
        if not sym:
            continue
        asset_type = (r.get("assetType") or "Unknown").strip()
        asset_counts[asset_type] += 1
        ipo = (r.get("ipoDate") or "").strip()
        delist = (r.get("delistingDate") or "").strip()
        if delist.lower() == "null":
            delist = ""
        if ipo.lower() == "null":
            ipo = ""
        rows.append(
            {
                "symbol": sym,
                "name": (r.get("name") or "").strip(),
                "exchange": (r.get("exchange") or "UNKNOWN").strip().upper(),
                "assetType": asset_type,
                "ipoDate": ipo,
                "delistingDate": delist,
                "status": (r.get("status") or default_status).strip().lower(),
            }
        )
    return rows, dict(asset_counts)


def parse_roc_or_iso_date_year(date_str):
    """Converts YYYYMMDD, YYYY-MM-DD, or ROC YYYMMDD (e.g., 1130102 -> 2024) into ISO YYYY-MM-DD or YYYY. Pure function."""
    s = "".join(ch for ch in str(date_str or "").strip() if ch.isdigit())
    if len(s) == 8:
        y = int(s[:4])
        if 1900 <= y <= 2030:
            return f"{y:04d}-{s[4:6]}-{s[6:8]}"
    if len(s) == 7:
        roc_y = int(s[:3])
        y = roc_y + 1911
        if 1946 <= y <= 2030:
            return f"{y:04d}-{s[3:5]}-{s[5:7]}"
    if len(s) == 6:
        roc_y = int(s[:2])
        y = roc_y + 1911
        if 1946 <= y <= 2030:
            return f"{y:04d}-{s[2:4]}-{s[4:6]}"
    return ""


def stream_sec_submissions_zip(zip_path):
    """Streams SEC EDGAR submissions.zip member-by-member (never unpacking to disk) and returns compact per-CIK metadata + annual filer counts by year (1993-2026) + normalized current/former name maps for annual filers."""
    cik_info = {}
    ticker_to_ciks = collections.defaultdict(set)
    norm_name_to_ciks = collections.defaultdict(set)
    former_name_to_ciks = collections.defaultdict(set)
    annual_filers_by_year = collections.defaultdict(set)
    members_scanned = 0
    overflow_scanned = 0

    def _scan_recent_forms(cik10, forms, report_dates, filing_dates, rec):
        n = min(len(forms), len(filing_dates))
        for i in range(n):
            f_type = str(forms[i] or "").strip().upper()
            if not f_type:
                continue
            if f_type.startswith(DELISTING_FORM_PREFIXES):
                rec["has_delisting_form"] = True
            if f_type in ANNUAL_FORM_TYPES:
                if f_type in DOMESTIC_ANNUAL_FORMS:
                    rec["has_domestic_10k"] = True
                elif f_type in FOREIGN_ANNUAL_FORMS:
                    rec["has_foreign_20f"] = True
                rdate = str(report_dates[i] if i < len(report_dates) else "").strip()
                fdate = str(filing_dates[i] or "").strip()
                yr_src = rdate if (len(rdate) >= 4 and rdate[:4].isdigit()) else fdate
                if len(yr_src) >= 4 and yr_src[:4].isdigit():
                    yr = int(yr_src[:4])
                    if 1993 <= yr <= 2026:
                        rec["annual_years"].add(yr)
                        annual_filers_by_year[yr].add(cik10)

    with zipfile.ZipFile(zip_path, "r") as zf:
        for info in zf.infolist():
            fname = info.filename
            if not fname.endswith(".json") or not fname.startswith("CIK"):
                continue
            is_overflow = "-submissions-" in fname
            cik_part = fname[3:13]
            if not cik_part.isdigit():
                continue
            cik10 = cik_part.zfill(10)
            with zf.open(info, "r") as handle:
                try:
                    data = json.load(handle)
                except json.JSONDecodeError:
                    continue
            if not isinstance(data, dict):
                continue

            rec = cik_info.get(cik10)
            if rec is None:
                rec = {
                    "cik": cik10,
                    "name": "",
                    "entityType": "",
                    "sic": "",
                    "sicDescription": "",
                    "category": "",
                    "stateOfIncorporation": "",
                    "fiscalYearEnd": "",
                    "tickers": set(),
                    "exchanges": set(),
                    "former_names": set(),
                    "has_domestic_10k": False,
                    "has_foreign_20f": False,
                    "has_delisting_form": False,
                    "annual_years": set(),
                }
                cik_info[cik10] = rec

            if not is_overflow:
                members_scanned += 1
                rec["name"] = str(data.get("name") or rec["name"]).strip()
                rec["entityType"] = str(data.get("entityType") or "").strip()
                rec["sic"] = str(data.get("sic") or "").strip()
                rec["sicDescription"] = str(data.get("sicDescription") or "").strip()
                rec["category"] = str(data.get("category") or "").strip()
                rec["stateOfIncorporation"] = str(data.get("stateOfIncorporation") or "").strip()
                rec["fiscalYearEnd"] = str(data.get("fiscalYearEnd") or "").strip()
                for t in data.get("tickers") or []:
                    ts = str(t or "").strip().upper()
                    if ts:
                        rec["tickers"].add(ts)
                        for var in normalize_ticker_variants(ts):
                            ticker_to_ciks[var].add(cik10)
                for ex in data.get("exchanges") or []:
                    exs = str(ex or "").strip().upper()
                    if exs:
                        rec["exchanges"].add(exs)
                for fn_obj in data.get("formerNames") or []:
                    if isinstance(fn_obj, dict) and fn_obj.get("name"):
                        rec["former_names"].add(str(fn_obj["name"]).strip())
                recent = (data.get("filings") or {}).get("recent") or {}
                _scan_recent_forms(
                    cik10,
                    recent.get("form") or [],
                    recent.get("reportDate") or [],
                    recent.get("filingDate") or [],
                    rec,
                )
            else:
                overflow_scanned += 1
                _scan_recent_forms(
                    cik10,
                    data.get("form") or [],
                    data.get("reportDate") or [],
                    data.get("filingDate") or [],
                    rec,
                )

    # Index normalized current & former names strictly for issuers that actually filed annual reports or hold tickers
    for cik10, rec in cik_info.items():
        if not rec["annual_years"] and not rec["tickers"]:
            continue
        nn = normalize_issuer_name_for_exact_match(rec["name"])
        if nn:
            norm_name_to_ciks[nn].add(cik10)
        for fn in rec["former_names"]:
            nfn = normalize_issuer_name_for_exact_match(fn)
            if nfn:
                former_name_to_ciks[nfn].add(cik10)

    annual_counts = {yr: len(annual_filers_by_year[yr]) for yr in range(1993, 2027)}
    return {
        "cik_info": cik_info,
        "ticker_to_ciks": ticker_to_ciks,
        "norm_name_to_ciks": norm_name_to_ciks,
        "former_name_to_ciks": former_name_to_ciks,
        "annual_filers_by_year": annual_counts,
        "members_scanned": members_scanned,
        "overflow_scanned": overflow_scanned,
    }


def stream_sec_companyfacts_zip(zip_path):
    """Streams SEC EDGAR companyfacts.zip member-by-member (never unpacking to disk), counting 12 anchor items across ALL currencies/units and fiscal years 2009-2026."""
    cik_xbrl = {}
    anchor_by_item_unit_year = collections.defaultdict(set)
    currency_cik_counts = collections.defaultdict(set)
    members_scanned = 0

    with zipfile.ZipFile(zip_path, "r") as zf:
        for info in zf.infolist():
            fname = info.filename
            if not fname.endswith(".json") or not fname.startswith("CIK"):
                continue
            cik_part = fname[3:13]
            if not cik_part.isdigit():
                continue
            cik10 = cik_part.zfill(10)
            with zf.open(info, "r") as handle:
                try:
                    data = json.load(handle)
                except json.JSONDecodeError:
                    continue
            members_scanned += 1
            facts = data.get("facts")
            if not isinstance(facts, dict) or not facts:
                continue

            taxonomies = sorted(k for k, v in facts.items() if isinstance(v, dict) and v)
            all_fys = set()
            currencies = set()
            anchor_fys = {anchor_name: set() for anchor_name, _ in SEC_ANCHOR_CONCEPTS}

            for anchor_name, tax_tag_pairs in SEC_ANCHOR_CONCEPTS:
                for tax, tag in tax_tag_pairs:
                    tag_obj = (facts.get(tax) or {}).get(tag)
                    if not isinstance(tag_obj, dict):
                        continue
                    units_map = tag_obj.get("units") or {}
                    for unit_name, obs_list in units_map.items():
                        if not isinstance(obs_list, list):
                            continue
                        u_clean = str(unit_name or "").strip()
                        is_currency = u_clean not in ("shares", "pure", "") and len(u_clean) <= 10 and "/" not in u_clean
                        for obs in obs_list:
                            if not isinstance(obs, dict):
                                continue
                            form = str(obs.get("form") or "").upper()
                            fp = str(obs.get("fp") or "").upper()
                            if fp != "FY" and form not in ANNUAL_FORM_TYPES:
                                continue
                            end_str = str(obs.get("end") or "")
                            fy_val = obs.get("fy")
                            yr = None
                            if len(end_str) >= 4 and end_str[:4].isdigit():
                                yr = int(end_str[:4])
                            elif isinstance(fy_val, int):
                                yr = fy_val
                            if yr is None or not (2009 <= yr <= 2026):
                                continue
                            all_fys.add(yr)
                            anchor_fys[anchor_name].add(yr)
                            anchor_by_item_unit_year[(anchor_name, u_clean, yr)].add(cik10)
                            if is_currency:
                                currencies.add(u_clean)
                                currency_cik_counts[u_clean].add(cik10)

            n_fys = len(all_fys)
            anchor_present_ge90 = 0
            anchor_present_ge80 = 0
            anchor_present_any = 0
            if n_fys > 0:
                for anchor_name, fy_set in anchor_fys.items():
                    ratio = len(fy_set) / float(n_fys)
                    if fy_set:
                        anchor_present_any += 1
                    if ratio >= 0.80:
                        anchor_present_ge80 += 1
                    if ratio >= 0.90:
                        anchor_present_ge90 += 1

            cik_xbrl[cik10] = {
                "has_xbrl": True,
                "taxonomies": ",".join(taxonomies),
                "currencies": ",".join(sorted(currencies)),
                "first_xbrl_fy": min(all_fys) if all_fys else "",
                "last_xbrl_fy": max(all_fys) if all_fys else "",
                "n_xbrl_fys": n_fys,
                "anchor_any_count": anchor_present_any,
                "anchor_ge80_count": anchor_present_ge80,
                "anchor_ge90_count": anchor_present_ge90,
            }

    anchor_summary_rows = []
    for (anchor_name, unit_name, yr), ciks in sorted(anchor_by_item_unit_year.items()):
        anchor_summary_rows.append(
            {
                "anchor_item": anchor_name,
                "unit": unit_name,
                "fiscal_year": yr,
                "unique_cik_count": len(ciks),
            }
        )
    currency_summary = {u: len(ciks) for u, ciks in sorted(currency_cik_counts.items(), key=lambda kv: (-len(kv[1]), kv[0]))}
    return {
        "cik_xbrl": cik_xbrl,
        "anchor_summary_rows": anchor_summary_rows,
        "currency_summary": currency_summary,
        "members_scanned": members_scanned,
    }


def _fetch_stage1_raw_inputs(paths, config, registry, confirm_fn=None):
    """Fetches or retains all 7 Stage 1 listing and bulk metadata files under strict registry, daily-limit, and retain-by-default rules."""
    overwrite = bool(config.get("overwrite", False))
    overwrite_mode = str(config.get("overwrite_mode", "confirm"))
    min_free_gb = float(config.get("min_free_disk_gb", DEFAULT_MIN_FREE_DISK_GB))
    fetch_pages_mod = load_fetch_pages_module(paths["fetch_pages_script"])

    targets = [paths["raw_dir"] / spec["rel_subpath"] for spec in STAGE1_FETCH_SPECS]
    batch_actions = decide_batch_overwrite_action(
        targets,
        overwrite=overwrite,
        overwrite_mode=overwrite_mode,
        confirm_fn=confirm_fn,
        repo_root=paths["repo_root"],
    )

    last_by_host = {}
    requests_sent = 0
    retained = 0
    fetched = 0

    for spec, target_file in zip(STAGE1_FETCH_SPECS, targets):
        sid = spec["source_id"]
        row = registry[sid]
        action = batch_actions[target_file]
        if action == "retain" and target_file.is_file() and target_file.stat().st_size > 0:
            retained += 1
            print(f"{spec['fetch_id']}\tretained\tbytes={target_file.stat().st_size}")
            continue

        daily_cap_text = row.get("daily_request_limit", "none")
        if daily_cap_text != "none":
            daily_cap = int(daily_cap_text)
            eff_cap = 24 if (sid == "alpha_vantage" and daily_cap >= 25) else daily_cap
            eff_win = ALPHA_VANTAGE_ROLLING_WINDOW_HOURS if sid == "alpha_vantage" else 0.0
            eff_sub = "/query?" if sid == "alpha_vantage" else ""
            q_info = inspect_source_quota_window(
                paths["download_index"],
                sid,
                safe_cap=eff_cap,
                window_hours=eff_win,
                url_substring=eff_sub,
            )
            if q_info["effective_remaining"] < 1:
                msg = format_quota_window_refusal_message(
                    q_info, needed_calls=1, context=f"census-frame:{spec['fetch_id']}"
                )
                if sid == "alpha_vantage":
                    raise AlphaVantageQuotaWindowError(
                        msg,
                        exit_code=2,
                        failure_category="pre_flight_quota_window_blocked",
                        quota_info=q_info,
                    )
                raise RuntimeError(msg)

        url = spec["url_template"]
        sec_ua = None
        secret_values = []
        if spec["secret_mode"] == "query":
            sec_val = read_secret_at_runtime(paths["secrets_dir"], row["secret_file_name"])
            url = url.replace("{SECRET}", urllib.parse.quote(sec_val, safe=""))
            secret_values.append(sec_val)
        elif spec["secret_mode"] == "sec_ua":
            sec_ua = read_secret_at_runtime(paths["secrets_dir"], "SEC_User_Agent")
            secret_values.append(sec_ua)

        host = (urllib.parse.urlsplit(url).hostname or "").lower()
        wait_s = compute_wait_seconds_reusing_fetch_pages(
            fetch_pages_mod,
            time.monotonic(),
            last_by_host.get(host),
            float(row["min_pause_seconds"]),
        )
        if wait_s > 0.0:
            time.sleep(wait_s)

        old_sha = sha256_file(target_file) if (action == "overwrite" and target_file.is_file()) else ""
        # Longer timeout for large SEC nightly bulk zips (1.4 - 1.5 GiB)
        timeout_s = 600 if spec["max_bytes"] > 100_000_000 else 90
        res = fetch_url_bounded(
            url,
            target_file,
            fetch_pages_module=fetch_pages_mod,
            max_bytes=spec["max_bytes"],
            min_free_disk_gb=min_free_gb,
            timeout_seconds=timeout_s,
            sec_user_agent=sec_ua,
            secret_values=tuple(secret_values),
        )
        last_by_host[host] = time.monotonic()
        requests_sent += 1

        if res["http_status"] == 0 and "Temporary failure in name resolution" in res.get("error", ""):
            if target_file.is_file() and target_file.stat().st_size == 0:
                target_file.unlink()
            raise ConnectionError(f"offline_dns_failure on {spec['fetch_id']}: {res['error']}")

        if sid == "alpha_vantage":
            raw_av_stage1 = target_file.read_bytes() if (target_file.is_file() and res.get("sha256")) else b""
            notice_err = detect_alpha_vantage_non_data_notice(raw_av_stage1)
            if res.get("allowance_exhausted") or notice_err:
                target_file.unlink(missing_ok=True)
                err_txt = notice_err or res.get("allowance_exhausted") or "Alpha Vantage quota notice discarded"
                append_download_index_row(
                    paths["download_index"],
                    {
                        "source_id": sid,
                        "redacted_url": res["redacted_url"],
                        "http_status": str(res["http_status"]),
                        "bytes": "0",
                        "sha256": "",
                        "relative_path": "",
                        "event_kind": "stage1_census_replacement" if action == "overwrite" else "stage1_census_fetch",
                        "replaces_sha256": old_sha,
                        "notes": f"{err_txt} [QUOTA_NOTICE_DISCARDED]",
                    },
                    secret_values=tuple(secret_values),
                )
                q_after = inspect_source_quota_window(
                    paths["download_index"],
                    "alpha_vantage",
                    safe_cap=24,
                    window_hours=ALPHA_VANTAGE_ROLLING_WINDOW_HOURS,
                    url_substring="/query?",
                )
                raise AlphaVantageQuotaWindowError(
                    f"Stage 1 {spec['fetch_id']} hit Alpha Vantage server quota notice: {err_txt}",
                    exit_code=1,
                    failure_category="server_quota_notice",
                    quota_info=q_after,
                )
            if res.get("error") or res.get("host_refusal") or res["http_status"] >= 400 or res["http_status"] == 0:
                target_file.unlink(missing_ok=True)
                err_txt = res.get("host_refusal") or res.get("error") or f"HTTP {res['http_status']}"
                append_download_index_row(
                    paths["download_index"],
                    {
                        "source_id": sid,
                        "redacted_url": res["redacted_url"],
                        "http_status": str(res["http_status"]),
                        "bytes": "0",
                        "sha256": "",
                        "relative_path": "",
                        "event_kind": "stage1_census_replacement" if action == "overwrite" else "stage1_census_fetch",
                        "replaces_sha256": old_sha,
                        "notes": err_txt,
                    },
                    secret_values=tuple(secret_values),
                )
                q_after = inspect_source_quota_window(
                    paths["download_index"],
                    "alpha_vantage",
                    safe_cap=24,
                    window_hours=ALPHA_VANTAGE_ROLLING_WINDOW_HOURS,
                    url_substring="/query?",
                )
                raise AlphaVantageQuotaWindowError(
                    f"Stage 1 fetch failed for {spec['fetch_id']}: {err_txt}",
                    exit_code=1,
                    failure_category="server_http_error",
                    quota_info=q_after,
                )

        rel_path = target_file.relative_to(paths["repo_root"]).as_posix() if (target_file.is_file() and res.get("sha256") and not res.get("error")) else ""
        append_download_index_row(
            paths["download_index"],
            {
                "source_id": sid,
                "redacted_url": res["redacted_url"],
                "http_status": str(res["http_status"]),
                "bytes": str(res["bytes"]),
                "sha256": res["sha256"],
                "relative_path": rel_path,
                "event_kind": "stage1_census_replacement" if action == "overwrite" else "stage1_census_fetch",
                "replaces_sha256": old_sha,
                "notes": res["error"] or spec["description"],
            },
            secret_values=tuple(secret_values),
        )
        if res["error"] or res["http_status"] >= 400:
            raise RuntimeError(f"Stage 1 fetch failed for {spec['fetch_id']}: status={res['http_status']} err={res['error']}")
        fetched += 1
        print(f"{spec['fetch_id']}\tfetched\tstatus={res['http_status']}\tbytes={res['bytes']}\tsha256={res['sha256'][:12]}")

    return {"requests_sent": requests_sent, "fetched": fetched, "retained": retained, "targets": {s["fetch_id"]: paths["raw_dir"] / s["rel_subpath"] for s in STAGE1_FETCH_SPECS}}


def run_census_frame(paths, config, argv, confirm_fn=None):
    """Stage 1 (`census-frame`) entry point: builds unsplit entity catalog, survivorship gauge, SEC anchor census, balance table, and collapsed strata proposals without fetching prices or locking splits."""
    registry = load_source_registry(paths["source_registry"])
    dry_run = bool(config.get("dry_run", False))
    pre_decisions = config.get("pre_stage0_decisions") or {}
    pre3_av_confirmed = bool(pre_decisions.get("PRE-3_alpha_vantage_non_commercial_confirmed", False))
    seed_text = str(config.get("seed", "20261211"))

    needed_sources = ("alpha_vantage", "sec_edgar", "sec_edgar_bulk_index", "twse_taiwan")
    all_reasons = []
    for sid in needed_sources:
        reasons = check_data_fetch_allowed(registry[sid], will_write_raw_to_disk=True)
        if sid == "alpha_vantage" and not pre3_av_confirmed:
            reasons.append("alpha_vantage: awaiting PRE-3 student non-commercial confirmation")
        all_reasons.extend(reasons)

    if dry_run:
        print("segment\tcensus-frame\tmode\tdry-run")
        print(f"gate_ready\t{'yes' if not all_reasons else 'no'}")
        for r in all_reasons:
            print(f"blocked\t{r}")
        for spec in STAGE1_FETCH_SPECS:
            target = paths["raw_dir"] / spec["rel_subpath"]
            print(f"plan_fetch\t{spec['fetch_id']}\t{spec['source_id']}\texists={target.is_file()}\t{spec['url_template'].replace('{SECRET}', 'REDACTED')}")
        av_q = inspect_source_quota_window(
            paths["download_index"],
            "alpha_vantage",
            safe_cap=24,
            window_hours=ALPHA_VANTAGE_ROLLING_WINDOW_HOURS,
            url_substring="/query?",
        )
        print(f"av_window_status\t{av_q['window_status']}")
        print(f"av_daily_used_today\t{av_q['effective_used']}")
        print(f"av_daily_remaining_today\t{av_q['effective_remaining']}")
        print(f"av_next_1_call_unlock_utc\t{av_q['next_1_call_unlock_utc']}")
        print(f"av_ready_for_live_fetch\t{'yes' if av_q['effective_remaining'] >= 1 else 'no'}")
        print("planned_outputs\tprocessed/entity_catalog_unsplit.tsv,processed/sec_anchor_availability_by_item_unit_year.tsv,processed/stage1_survivorship_gauge.tsv,processed/stage1_frame_census_report.json")
        print("requests_sent\t0")
        return 0

    if all_reasons:
        print(f"refused\tcensus-frame blocked by source gate: {'; '.join(all_reasons)}")
        return 2

    try:
        fetch_info = _fetch_stage1_raw_inputs(paths, config, registry, confirm_fn=confirm_fn)
    except AlphaVantageQuotaWindowError as exc:
        tag = "refused" if exc.exit_code == 2 else "error"
        print(f"{tag}\t{exc}")
        print(f"{tag}\t{exc}", file=sys.stderr)
        write_error_run_record(
            paths["run_records_dir"],
            segment="census-frame",
            argv=argv,
            seed_text=seed_text,
            repo_root=paths["repo_root"],
            exit_code=exc.exit_code,
            error_reason=str(exc),
            input_paths=[paths["source_registry"]],
            extra_summary={
                "failure_category": exc.failure_category,
                "av_quota_window": exc.quota_info,
            },
        )
        config["_error_record_written"] = True
        return exc.exit_code
    except ConnectionError as exc:
        print(f"stopped\t{exc}")
        print(f"error\t{exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"refused\t{exc}")
        return 2

    targets = fetch_info["targets"]
    print("stage1_step\tparsing_alpha_vantage_and_twse_listings")
    av_active_rows, av_active_types = parse_alpha_vantage_listings_csv(targets["av_listing_active"].read_text(encoding="utf-8", errors="replace"), "active")
    av_delisted_rows, av_delisted_types = parse_alpha_vantage_listings_csv(targets["av_listing_delisted"].read_text(encoding="utf-8", errors="replace"), "delisted")

    sec_te = json.loads(targets["sec_tickers_exchange"].read_text(encoding="utf-8"))
    sec_te_fields = sec_te.get("fields", [])
    idx_cik = sec_te_fields.index("cik")
    idx_ticker = sec_te_fields.index("ticker")
    idx_name = sec_te_fields.index("name")
    idx_exch = sec_te_fields.index("exchange")
    current_ticker_to_cik = {}
    sec_te_meta = {}
    for row in sec_te.get("data", []):
        cik10 = str(row[idx_cik]).zfill(10)
        tkr = str(row[idx_ticker] or "").strip().upper()
        exch = str(row[idx_exch] or "").strip().upper()
        sec_te_meta.setdefault(cik10, {"name": str(row[idx_name] or "").strip(), "exchanges": set()})
        if exch:
            sec_te_meta[cik10]["exchanges"].add(exch)
        for var in normalize_ticker_variants(tkr):
            current_ticker_to_cik.setdefault(var, cik10)

    sub_cache_path = paths["processed_dir"] / "sec_submissions_cache.json"
    cf_cache_path = paths["processed_dir"] / "sec_companyfacts_cache.json"
    overwrite_cache = bool(config.get("overwrite", False))

    if sub_cache_path.is_file() and not overwrite_cache:
        print("stage1_step\tloading_cached_sec_submissions_summary")
        loaded_sub = json.loads(sub_cache_path.read_text(encoding="utf-8"))
        sub_stats = {
            "cik_info": {
                k: {**v, "tickers": set(v["tickers"]), "exchanges": set(v["exchanges"]), "former_names": set(v.get("former_names", [])), "annual_years": set(v["annual_years"])}
                for k, v in loaded_sub["cik_info"].items()
            },
            "ticker_to_ciks": collections.defaultdict(set, {k: set(v) for k, v in loaded_sub["ticker_to_ciks"].items()}),
            "norm_name_to_ciks": collections.defaultdict(set, {k: set(v) for k, v in loaded_sub["norm_name_to_ciks"].items()}),
            "former_name_to_ciks": collections.defaultdict(set, {k: set(v) for k, v in loaded_sub["former_name_to_ciks"].items()}),
            "annual_filers_by_year": {int(k): v for k, v in loaded_sub["annual_filers_by_year"].items()},
            "members_scanned": loaded_sub["members_scanned"],
            "overflow_scanned": loaded_sub["overflow_scanned"],
        }
    else:
        print("stage1_step\tstreaming_sec_submissions_zip")
        sub_stats = stream_sec_submissions_zip(targets["sec_submissions_zip"])
        compact_ciks = {
            k: {**v, "tickers": sorted(v["tickers"]), "exchanges": sorted(v["exchanges"]), "former_names": sorted(v["former_names"]), "annual_years": sorted(v["annual_years"])}
            for k, v in sub_stats["cik_info"].items()
            if v["annual_years"] or v["tickers"]
        }
        sub_cache_path.write_text(
            json.dumps(
                {
                    "cik_info": compact_ciks,
                    "ticker_to_ciks": {k: sorted(v) for k, v in sub_stats["ticker_to_ciks"].items()},
                    "norm_name_to_ciks": {k: sorted(v) for k, v in sub_stats["norm_name_to_ciks"].items()},
                    "former_name_to_ciks": {k: sorted(v) for k, v in sub_stats["former_name_to_ciks"].items()},
                    "annual_filers_by_year": sub_stats["annual_filers_by_year"],
                    "members_scanned": sub_stats["members_scanned"],
                    "overflow_scanned": sub_stats["overflow_scanned"],
                }
            ),
            encoding="utf-8",
        )
    print(f"sec_submissions_ready\tmain_ciks={sub_stats['members_scanned']}\toverflow_files={sub_stats['overflow_scanned']}\tannual_or_ticker_ciks={len(sub_stats['cik_info'])}")

    if cf_cache_path.is_file() and not overwrite_cache:
        print("stage1_step\tloading_cached_sec_companyfacts_summary")
        cf_stats = json.loads(cf_cache_path.read_text(encoding="utf-8"))
    else:
        print("stage1_step\tstreaming_sec_companyfacts_zip")
        cf_stats = stream_sec_companyfacts_zip(targets["sec_companyfacts_zip"])
        cf_cache_path.write_text(json.dumps(cf_stats), encoding="utf-8")
    print(f"sec_companyfacts_ready\tmembers={cf_stats['members_scanned']}\txbrl_ciks={len(cf_stats['cik_xbrl'])}\tanchor_rows={len(cf_stats['anchor_summary_rows'])}")

    # Separate genuine US common stocks/ADRs from non-common derivatives mislabeled as 'Stock' by Alpha Vantage
    raw_us_stock_rows = [r for r in av_active_rows + av_delisted_rows if r["assetType"].lower() == "stock"]
    us_stock_rows = []
    excluded_non_common_rows = []
    non_common_subtype_counts = collections.Counter()
    for r in raw_us_stock_rows:
        subtype = classify_us_security_subtype(r["symbol"], r["name"])
        if subtype == "common_stock_or_adr":
            us_stock_rows.append(r)
        else:
            non_common_subtype_counts[subtype] += 1
            excluded_non_common_rows.append({**r, "security_subtype": subtype})

    us_by_cik = {}
    us_unmatched = []
    match_counts = collections.Counter()

    # Build year-by-year US common-stock listing survivorship denominator (1993-2026)
    us_listed_by_year = collections.Counter()
    pre2010_delisted_stocks = 0
    for r in us_stock_rows:
        ipo_yr = int(r["ipoDate"][:4]) if len(r["ipoDate"]) >= 4 and r["ipoDate"][:4].isdigit() else None
        del_yr = int(r["delistingDate"][:4]) if len(r["delistingDate"]) >= 4 and r["delistingDate"][:4].isdigit() else None
        if r["status"] == "delisted" and del_yr is not None and del_yr < 2010:
            pre2010_delisted_stocks += 1
        start_y = max(1993, ipo_yr) if ipo_yr is not None else None
        end_y = min(2026, del_yr) if del_yr is not None else 2026
        if start_y is not None and start_y <= end_y:
            for yr in range(start_y, end_y + 1):
                us_listed_by_year[yr] += 1

        matched_cik = None
        match_method = "unmatched_av_stock"
        for var in normalize_ticker_variants(r["symbol"]):
            if var in current_ticker_to_cik:
                matched_cik = current_ticker_to_cik[var]
                match_method = "sec_current_ticker"
                break
        if matched_cik is None:
            cand_ciks = set()
            for var in normalize_ticker_variants(r["symbol"]):
                cand_ciks.update(sub_stats["ticker_to_ciks"].get(var, ()))
            if len(cand_ciks) == 1:
                matched_cik = next(iter(cand_ciks))
                match_method = "sec_submissions_unique_ticker"
            elif len(cand_ciks) > 1:
                ranked = sorted(
                    cand_ciks,
                    key=lambda c: (
                        0 if c in cf_stats["cik_xbrl"] else 1,
                        -len(sub_stats["cik_info"].get(c, {}).get("annual_years", ())),
                        c,
                    ),
                )
                matched_cik = ranked[0]
                match_method = "sec_submissions_disambiguated_ticker"
        if matched_cik is None:
            norm_nm = normalize_issuer_name_for_exact_match(r["name"])
            if norm_nm:
                name_cands = set(sub_stats["norm_name_to_ciks"].get(norm_nm, ()))
                if len(name_cands) == 1:
                    matched_cik = next(iter(name_cands))
                    match_method = "sec_exact_normalized_name"
                elif len(name_cands) > 1:
                    xbrl_cands = [c for c in sorted(name_cands) if c in cf_stats["cik_xbrl"]]
                    if len(xbrl_cands) == 1:
                        matched_cik = xbrl_cands[0]
                        match_method = "sec_exact_normalized_name_xbrl_unique"
                if matched_cik is None:
                    former_cands = set(sub_stats["former_name_to_ciks"].get(norm_nm, ()))
                    if len(former_cands) == 1:
                        matched_cik = next(iter(former_cands))
                        match_method = "sec_exact_former_name"
                    elif len(former_cands) > 1:
                        xbrl_fc = [c for c in sorted(former_cands) if c in cf_stats["cik_xbrl"]]
                        if len(xbrl_fc) == 1:
                            matched_cik = xbrl_fc[0]
                            match_method = "sec_exact_former_name_xbrl_unique"

        match_counts[match_method] += 1
        if matched_cik is not None:
            bucket = us_by_cik.setdefault(matched_cik, {"cik": matched_cik, "rows": [], "match_methods": set()})
            bucket["rows"].append(r)
            bucket["match_methods"].add(match_method)
        else:
            us_unmatched.append(r)

    entities = []
    multi_symbol_issuers = 0
    for cik10 in sorted(us_by_cik.keys()):
        bucket = us_by_cik[cik10]
        rows = sorted(bucket["rows"], key=lambda x: (0 if x["status"] == "active" else 1, x["ipoDate"] or "9999", x["symbol"]))
        if len({x["symbol"] for x in rows}) > 1:
            multi_symbol_issuers += 1
        primary = rows[0]
        all_syms = sorted({x["symbol"] for x in rows})
        all_exchs = sorted({x["exchange"] for x in rows if x["exchange"]})
        any_active = any(x["status"] == "active" for x in rows)
        earliest_ipo = min((x["ipoDate"] for x in rows if x["ipoDate"]), default="")
        latest_delist = max((x["delistingDate"] for x in rows if x["delistingDate"]), default="") if not any_active else ""

        s_rec = sub_stats["cik_info"].get(cik10, {})
        x_rec = cf_stats["cik_xbrl"].get(cik10, {})
        has_xbrl = bool(x_rec.get("has_xbrl", False))
        has_10k = bool(s_rec.get("has_domestic_10k", False))
        has_20f = bool(s_rec.get("has_foreign_20f", False))
        if has_10k and not has_20f:
            filer_kind = "domestic"
            home_econ = "US"
        elif has_20f and not has_10k:
            filer_kind = "foreign"
            home_econ = "non_US_FPI"
        elif has_10k and has_20f:
            filer_kind = "mixed_domestic_foreign"
            home_econ = "US_or_FPI"
        else:
            filer_kind = "unknown"
            home_econ = "US"

        anchor_ge90 = int(x_rec.get("anchor_ge90_count", 0))
        anchor_ge80 = int(x_rec.get("anchor_ge80_count", 0))
        n_xbrl_fys = int(x_rec.get("n_xbrl_fys", 0))
        # Candidate very_complete definition (Section 3.4 proposal: SEC tagged reporter with >= 10 of 12 anchor items at >= 90% of XBRL FYs and >= 5 FYs; full histogram reported for G1-07)
        is_vc = has_xbrl and anchor_ge90 >= 10 and n_xbrl_fys >= 5

        entities.append(
            {
                "entity_id": f"US_CIK_{cik10}",
                "jurisdiction_exchange": "US",
                "exchange_group": "US",
                "exchange_names": ",".join(all_exchs),
                "home_economy_group": home_econ,
                "primary_symbol": primary["symbol"],
                "all_symbols": ",".join(all_syms),
                "symbol_count": len(all_syms),
                "issuer_name": s_rec.get("name") or primary["name"],
                "sec_cik": cik10,
                "match_method": ",".join(sorted(bucket["match_methods"])),
                "active_or_delisted": "active" if any_active else "delisted",
                "ipo_date": earliest_ipo,
                "delisting_date": latest_delist,
                "listing_era": classify_listing_era(earliest_ipo),
                "sec_tagged_reporter": "yes" if has_xbrl else "no",
                "domestic_vs_foreign_filer": filer_kind,
                "sec_size_class": normalize_sec_size_class(s_rec.get("category", "")),
                "sic": s_rec.get("sic", ""),
                "xbrl_currencies": x_rec.get("currencies", ""),
                "xbrl_first_fy": x_rec.get("first_xbrl_fy", ""),
                "xbrl_last_fy": x_rec.get("last_xbrl_fy", ""),
                "xbrl_n_fys": n_xbrl_fys,
                "anchor_ge80_count": anchor_ge80,
                "anchor_ge90_count": anchor_ge90,
                "is_very_complete": is_vc,
            }
        )

    # Deduplicate unmatched US stock rows by (symbol, ipoDate)
    seen_unmatched = set()
    for r in sorted(us_unmatched, key=lambda x: (x["symbol"], x["ipoDate"], x["status"])):
        ukey = (r["symbol"], r["ipoDate"])
        if ukey in seen_unmatched:
            continue
        seen_unmatched.add(ukey)
        entities.append(
            {
                "entity_id": f"US_SYM_{r['symbol']}_{r['ipoDate'] or 'NODATE'}",
                "jurisdiction_exchange": "US",
                "exchange_group": "US",
                "exchange_names": r["exchange"],
                "home_economy_group": "US_unmatched_sec",
                "primary_symbol": r["symbol"],
                "all_symbols": r["symbol"],
                "symbol_count": 1,
                "issuer_name": r["name"],
                "sec_cik": "",
                "match_method": "unmatched_av_stock",
                "active_or_delisted": r["status"],
                "ipo_date": r["ipoDate"],
                "delisting_date": r["delistingDate"],
                "listing_era": classify_listing_era(r["ipoDate"]),
                "sec_tagged_reporter": "no",
                "domestic_vs_foreign_filer": "unknown",
                "sec_size_class": "unknown",
                "sic": "",
                "xbrl_currencies": "",
                "xbrl_first_fy": "",
                "xbrl_last_fy": "",
                "xbrl_n_fys": 0,
                "anchor_ge80_count": 0,
                "anchor_ge90_count": 0,
                "is_very_complete": False,
            }
        )

    # Add Taiwan TWSE active & suspended/delisted listed operating companies
    tw_active_raw = json.loads(targets["twse_listed_companies"].read_text(encoding="utf-8"))
    tw_susp_raw = json.loads(targets["twse_suspended_companies"].read_text(encoding="utf-8"))
    tw_active_codes = set()
    for item in sorted(tw_active_raw, key=lambda x: str(x.get("公司代號", ""))):
        code = str(item.get("公司代號") or "").strip()
        if not code:
            continue
        tw_active_codes.add(code)
        foreign_dom = str(item.get("外國企業註冊地國") or "").strip()
        is_ky = bool(foreign_dom and foreign_dom not in ("－", "-", "無", "台灣", "中華民國"))
        list_date = parse_roc_or_iso_date_year(item.get("上市日期", ""))
        entities.append(
            {
                "entity_id": f"TW_TWSE_{code}",
                "jurisdiction_exchange": "TW",
                "exchange_group": "TW",
                "exchange_names": "TWSE",
                "home_economy_group": "TW_foreign_KY" if is_ky else "TW",
                "primary_symbol": code,
                "all_symbols": code,
                "symbol_count": 1,
                "issuer_name": str(item.get("公司簡稱") or item.get("公司名稱") or "").strip(),
                "sec_cik": "",
                "match_method": "twse_openapi_listed",
                "active_or_delisted": "active",
                "ipo_date": list_date,
                "delisting_date": "",
                "listing_era": classify_listing_era(list_date),
                "sec_tagged_reporter": "no",
                "domestic_vs_foreign_filer": "foreign" if is_ky else "domestic",
                "sec_size_class": "unknown",
                "sic": str(item.get("產業別") or "").strip(),
                "xbrl_currencies": "",
                "xbrl_first_fy": "",
                "xbrl_last_fy": "",
                "xbrl_n_fys": 0,
                "anchor_ge80_count": 0,
                "anchor_ge90_count": 0,
                "is_very_complete": False,
            }
        )

    tw_delisted_added = 0
    seen_tw_del = set()
    for item in tw_susp_raw:
        code = str(item.get("Code") or item.get("公司代號") or "").strip()
        if not code or code in tw_active_codes or code in seen_tw_del:
            continue
        seen_tw_del.add(code)
        tw_delisted_added += 1
        del_date = parse_roc_or_iso_date_year(item.get("DelistingDate") or item.get("終止上市日期") or "")
        entities.append(
            {
                "entity_id": f"TW_TWSE_{code}",
                "jurisdiction_exchange": "TW",
                "exchange_group": "TW",
                "exchange_names": "TWSE",
                "home_economy_group": "TW",
                "primary_symbol": code,
                "all_symbols": code,
                "symbol_count": 1,
                "issuer_name": str(item.get("Company") or item.get("公司名稱") or "").strip(),
                "sec_cik": "",
                "match_method": "twse_openapi_suspended",
                "active_or_delisted": "delisted",
                "ipo_date": "",
                "delisting_date": del_date,
                "listing_era": "unknown",
                "sec_tagged_reporter": "no",
                "domestic_vs_foreign_filer": "domestic",
                "sec_size_class": "unknown",
                "sic": "",
                "xbrl_currencies": "",
                "xbrl_first_fy": "",
                "xbrl_last_fy": "",
                "xbrl_n_fys": 0,
                "anchor_ge80_count": 0,
                "anchor_ge90_count": 0,
                "is_very_complete": False,
            }
        )

    entities.sort(key=lambda e: e["entity_id"])

    # Write unsplit entity catalog TSV (STRICTLY NO side / train_cv_fold columns!)
    catalog_tsv = paths["processed_dir"] / "entity_catalog_unsplit.tsv"
    catalog_cols = (
        "entity_id",
        "jurisdiction_exchange",
        "exchange_group",
        "exchange_names",
        "home_economy_group",
        "primary_symbol",
        "all_symbols",
        "symbol_count",
        "issuer_name",
        "sec_cik",
        "match_method",
        "active_or_delisted",
        "ipo_date",
        "delisting_date",
        "listing_era",
        "sec_tagged_reporter",
        "domestic_vs_foreign_filer",
        "sec_size_class",
        "sic",
        "xbrl_currencies",
        "xbrl_first_fy",
        "xbrl_last_fy",
        "xbrl_n_fys",
        "anchor_ge80_count",
        "anchor_ge90_count",
        "is_very_complete",
    )
    with open(catalog_tsv, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=catalog_cols, delimiter="\t")
        writer.writeheader()
        for e in entities:
            out_row = dict(e)
            out_row["is_very_complete"] = "yes" if e["is_very_complete"] else "no"
            writer.writerow(out_row)

    # Write excluded non-common US derivatives (warrants, SPAC units, preferreds, rights, notes/leveraged ETPs) transparently
    excl_tsv = paths["processed_dir"] / "excluded_non_common_us_securities.tsv"
    with open(excl_tsv, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=("symbol", "name", "exchange", "assetType", "ipoDate", "delistingDate", "status", "security_subtype"),
            delimiter="\t",
        )
        writer.writeheader()
        for r in sorted(excluded_non_common_rows, key=lambda x: (x["security_subtype"], x["symbol"], x["ipoDate"])):
            writer.writerow(r)

    # Write SEC anchor availability by (anchor_item, unit, fiscal_year)
    anchor_tsv = paths["processed_dir"] / "sec_anchor_availability_by_item_unit_year.tsv"
    with open(anchor_tsv, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=("anchor_item", "unit", "fiscal_year", "unique_cik_count"), delimiter="\t")
        writer.writeheader()
        for r in cf_stats["anchor_summary_rows"]:
            writer.writerow(r)

    # Write survivorship gauge TSV (1993-2026)
    surv_tsv = paths["processed_dir"] / "stage1_survivorship_gauge.tsv"
    surv_rows = []
    for yr in range(1993, 2027):
        sec_n = sub_stats["annual_filers_by_year"].get(yr, 0)
        av_n = us_listed_by_year.get(yr, 0)
        ratio = round(av_n / sec_n, 4) if sec_n > 0 else 0.0
        surv_rows.append({"year": yr, "sec_annual_filers": sec_n, "av_us_stock_listings_covering_year": av_n, "listing_to_sec_filer_ratio": ratio})
    with open(surv_tsv, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=("year", "sec_annual_filers", "av_us_stock_listings_covering_year", "listing_to_sec_filer_ratio"), delimiter="\t")
        writer.writeheader()
        for r in surv_rows:
            writer.writerow(r)

    # Compute completeness histograms for Gate 1 G1-07 (across US+TW entities)
    hist_ge90 = collections.Counter(e["anchor_ge90_count"] for e in entities if e["sec_tagged_reporter"] == "yes")
    hist_ge80 = collections.Counter(e["anchor_ge80_count"] for e in entities if e["sec_tagged_reporter"] == "yes")

    # Run deterministic 7-dimension collapsing under candidate Gate 1 G1-07 minimums
    strata_scenarios = {}
    for label, min_pop in (
        ("p_0.20_exact_min150", min_stratum_population_for_exact_split(0.20)),
        ("p_0.25_exact_min120", min_stratum_population_for_exact_split(0.25)),
        ("p_0.30_exact_min100", min_stratum_population_for_exact_split(0.30)),
        ("option2_min60", 60),
    ):
        collapsed = collapse_seven_dimension_strata(entities, min_stratum_population=min_pop)
        strata_scenarios[label] = {
            "min_stratum_population": min_pop,
            "stratum_count": len(collapsed),
            "strata": [{"stratum_id": s["stratum_id"], "count": s["count"], "rules": s["rules"]} for s in collapsed],
        }

    balance_table = compute_frame_balance_table(entities)

    # Aggregate frame skew & summary report
    us_entities = [e for e in entities if e["exchange_group"] == "US"]
    tw_entities = [e for e in entities if e["exchange_group"] == "TW"]
    sec_tagged_total = sum(1 for e in entities if e["sec_tagged_reporter"] == "yes")
    very_complete_total = sum(1 for e in entities if e["is_very_complete"])
    report = {
        "frame_totals": {
            "total_deduplicated_entities": len(entities),
            "us_deduplicated_entities": len(us_entities),
            "us_matched_to_sec_cik": len(us_by_cik),
            "us_multi_symbol_issuers_deduplicated": multi_symbol_issuers,
            "us_unmatched_av_stocks": len(us_entities) - len(us_by_cik),
            "tw_deduplicated_entities": len(tw_entities),
            "tw_active_entities": len(tw_active_codes),
            "tw_delisted_entities": tw_delisted_added,
            "av_active_asset_types": av_active_types,
            "av_delisted_asset_types": av_delisted_types,
            "us_stock_rows_before_dedup": len(us_stock_rows),
            "us_raw_av_stock_rows_including_non_common": len(raw_us_stock_rows),
            "us_excluded_non_common_derivatives": len(excluded_non_common_rows),
            "us_excluded_non_common_subtypes": dict(non_common_subtype_counts),
            "us_pre2010_delisted_stock_rows": pre2010_delisted_stocks,
            "us_match_methods": dict(match_counts),
        },
        "data_availability_skew": {
            "sec_tagged_entities_in_frame": sec_tagged_total,
            "sec_tagged_share_of_full_frame": round(sec_tagged_total / len(entities), 4) if entities else 0.0,
            "sec_tagged_share_of_us_frame": round(sec_tagged_total / len(us_entities), 4) if us_entities else 0.0,
            "very_complete_candidate_count": very_complete_total,
            "very_complete_share_of_full_frame": round(very_complete_total / len(entities), 4) if entities else 0.0,
            "anchor_ge90_histogram_among_xbrl_frame": {str(k): hist_ge90.get(k, 0) for k in range(13)},
            "anchor_ge80_histogram_among_xbrl_frame": {str(k): hist_ge80.get(k, 0) for k in range(13)},
            "sec_xbrl_currencies_top20": dict(list(cf_stats["currency_summary"].items())[:20]),
        },
        "balance_table_very_complete_vs_full_frame": balance_table,
        "survivorship_gauge_key_years": [r for r in surv_rows if r["year"] in (1995, 2000, 2005, 2008, 2009, 2010, 2015, 2018, 2020, 2022, 2024, 2025, 2026)],
        "collapsed_strata_scenarios": strata_scenarios,
        "fetch_summary": {"requests_sent": fetch_info["requests_sent"], "fetched": fetch_info["fetched"], "retained": fetch_info["retained"]},
    }
    report_json = paths["processed_dir"] / "stage1_frame_census_report.json"
    report_json.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    today_prefix = datetime.datetime.now().astimezone().strftime("%Y-%m-%d")
    for ds_id, path_obj, nrows, kc, note in (
        ("entity_catalog_unsplit", catalog_tsv, len(entities), "keep-private", "Stage 1 unsplit multi-jurisdiction entity catalog (US+TW; zero split labels; zero prices)"),
        ("sec_anchor_availability_by_item_unit_year", anchor_tsv, len(cf_stats["anchor_summary_rows"]), "keep", "Stage 1/2 SEC 12-anchor-item availability by unit/currency and fiscal year (2009-2026)"),
        ("stage1_survivorship_gauge", surv_tsv, len(surv_rows), "keep", "Stage 1 annual SEC filers vs US stock listing coverage (1993-2026)"),
        ("stage1_frame_census_report", report_json, 1, "keep-private", "Stage 1 complete frame census, skew, balance, and 7-dimension collapsed strata report"),
    ):
        append_dataset_index_row(
            paths["dataset_index"],
            {
                "dataset_id": ds_id,
                "stage": "Stage 1",
                "relative_path": path_obj.relative_to(paths["repo_root"]).as_posix(),
                "row_count": str(nrows),
                "sha256": sha256_file(path_obj),
                "fetch_date": today_prefix,
                "keeping_class": kc,
                "notes": note,
            },
        )

    run_rec = build_run_record_dict(
        segment="census-frame",
        argv=argv,
        seed_text=seed_text,
        repo_root=paths["repo_root"],
        input_paths=[paths["source_registry"]],
        output_paths=[catalog_tsv, anchor_tsv, surv_tsv, report_json],
        summary=report["frame_totals"],
    )
    write_run_record(paths["run_records_dir"] / "census-frame_run_record.json", run_rec)

    print(f"stage1_census_ok\ttotal_entities={len(entities)}\tus={len(us_entities)}\ttw={len(tw_entities)}\tsec_tagged={sec_tagged_total}\tvery_complete={very_complete_total}")
    for lbl, sc in strata_scenarios.items():
        print(f"strata_scenario\t{lbl}\tmin_pop={sc['min_stratum_population']}\tstratum_count={sc['stratum_count']}")
    return 0
