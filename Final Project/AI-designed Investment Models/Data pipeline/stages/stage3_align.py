"""Stage 3 (`align-entries`) execution: split-only monthly price alignment, intra-month split and partial-month detection, historical cutoff-safe SEC filer status, ASC 842/606 fundamentals, G1-21 macro alignment, and Tier 1 / Tier 2 canonical `aligned_base/` tables (strictly train_company only, zero canonical imputation, zero individual prices printed).

Written on 2026-12-14 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Sections 0.1, 0.2, 4, 10, 13.1, 13.2, 18, and 20, including all verified Stage 3 audit contracts (S-9 historical SEC filer status from recent+archived submissions.zip files, S-10 TWSE Oct 2008 3.5% down-limit and per-company ASC 842 fiscal-year adoption flags, S-12 split-only anchors never using Alpha Vantage adjusted close plus intra-month split H/L contamination guard and <=2026-11 window filter, M2-only money supply, BIS TC_ADJUST='A' credit, and G1-21 3-tier deflation metadata).
"""
import csv
import datetime
import io
import json
import math
import re
import zipfile
from pathlib import Path

from core.deflation_stability import (
    CURRENCY_AREA_MAP,
    annual_average_from_monthly,
    build_annual_cpi_index_from_pct_change,
    compute_tiered_real_2025_usd,
    expand_annual_index_to_monthly_log_linear,
    load_bis_monthly_cpi_index,
    load_bis_monthly_fx_per_usd,
    load_dbnomics_series_map,
    load_imf_datamapper_annual,
)
from core.indexes import append_dataset_index_row
from core.locks import (
    WINDOW_END_MONTH,
    WINDOW_START_MONTH,
    LockViolationError,
    validate_month_in_window,
)
from core.retention import decide_batch_overwrite_action
from core.run_record import build_run_record_dict, sha256_file, write_run_record
from core.scoring import compute_midpoint_and_gap_target
from core.streams import canonical_sort_records
from core.units import format_safe_aggregate_summary
from stages.stage1 import DOMESTIC_ANNUAL_FORMS, FOREIGN_ANNUAL_FORMS, SEC_ANCHOR_CONCEPTS
from stages.stage3_lock_and_fetch import (
    _check_gate1_config_present,
    count_locked_test_files_on_disk,
    find_reused_primary_symbols,
)

TIER2_HORIZONS_LOCKED = (1, 12, 36, 60)
CUTOFF_2018 = "2018-12"
CUTOFF_2022 = "2022-12"

# Additional ASC 842 operating lease XBRL tags for lease-stripped ratios and per-company adoption detection (G1-21 / S-10)
ASC842_ROU_TAGS = (
    ("us-gaap", "OperatingLeaseRightOfUseAsset"),
    ("ifrs-full", "RightofuseAssets"),
)
ASC842_LEASE_LIAB_CURRENT_TAGS = (
    ("us-gaap", "OperatingLeaseLiabilityCurrent"),
)
ASC842_LEASE_LIAB_NONCURRENT_TAGS = (
    ("us-gaap", "OperatingLeaseLiabilityNoncurrent"),
)
ASC842_LEASE_LIAB_TOTAL_TAGS = (
    ("us-gaap", "OperatingLeaseLiability"),
    ("ifrs-full", "LeaseLiabilities"),
)
DIVIDENDS_PAID_TAGS = (
    ("us-gaap", "PaymentsOfDividends"),
    ("us-gaap", "PaymentsOfDividendsCommonStock"),
    ("ifrs-full", "DividendsPaidClassifiedAsFinancingActivities"),
)

ROC_DATE_RE = re.compile(r"^(\d{2,3})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日$")

ENTRIES_MONTHLY_COLUMNS = (
    "entity_id",
    "jurisdiction_exchange",
    "home_economy_iso2",
    "primary_symbol",
    "sec_cik",
    "side",
    "train_cv_fold",
    "sampling_stratum_id",
    "model_stratum_id_2018_hist",
    "model_stratum_id_2022_hist",
    "filer_status_2018_hist",
    "filer_status_2022_hist",
    "filer_status_diff_vs_2026_2018",
    "filer_status_diff_vs_2026_2022",
    "month",
    "source_id",
    "currency",
    "raw_open",
    "raw_high",
    "raw_low",
    "raw_close",
    "volume",
    "dividend_amount",
    "split_factor_in_month",
    "cum_split_factor_to_latest",
    "adj_open",
    "adj_high",
    "adj_low",
    "adj_close",
    "adj_anchor_prior_close",
    "anchor_basis",
    "has_split_in_month",
    "split_effective_date",
    "intra_month_split_hl_contaminated",
    "twse_combined_rights_cash_event",
    "entry_hl_status",
    "twse_price_limit_regime",
    "twse_oct2008_down_limit_3_5pct",
    "asc842_adopted_fy",
    "asc842_active_in_month",
    "m1_reg_d_break_flag",
)

MACRO_PANEL_COLUMNS = (
    "economy_iso2",
    "economy_iso3",
    "currency",
    "month",
    "cbpol_rate",
    "cbpol_period_end",
    "us_fedfunds_rate",
    "us_10y_cmt_yield",
    "us_3m_tbill_yield",
    "us_yield_curve_10y_3m",
    "ea_10y_yield",
    "cpi_index_bis",
    "cpi_12m_pct_bis",
    "us_pce_price_index",
    "us_pce_12m_pct",
    "imf_cpi_annual_pct",
    "imf_cpi_period_end",
    "bis_credit_priv_gdp_adj_a",
    "bis_credit_gap_adj_a",
    "bis_dsr_priv",
    "bis_credit_period_end",
    "imf_gov_debt_gdp",
    "imf_real_gdp_growth",
    "imf_current_account_gdp",
    "imf_annual_period_end",
    "us_rdpi_real_bn",
    "us_rdpi_12m_pct",
    "us_corp_profits_bn",
    "us_corp_profits_12m_pct",
    "us_corp_profits_period_end",
    "us_unemp_rate",
    "us_ip_index",
    "us_ip_12m_pct",
    "us_m2_sa_bn",
    "us_m2_12m_pct",
    "bis_fx_per_usd",
    "bis_real_eer_broad",
    "bis_spp_yoy_pct",
    "bis_spp_period_end",
    "deflation_tier",
    "deflation_method_flag",
    "deflator_to_2025_local_factor",
    "fixed_2025_fx_per_usd",
    "fixed_2025_ppp_per_usd",
)

SEC_FUNDAMENTALS_COLUMNS = (
    "entity_id",
    "sec_cik",
    "period_start",
    "period_end",
    "period_end_month",
    "form",
    "fy",
    "fp",
    "derived_q4_flag",
    "filed_date",
    "currency",
    "xbrl_revenue_tag_used",
    "asc842_adopted_fy",
    "assets",
    "rou_assets",
    "assets_ex_rou",
    "liabilities",
    "equity",
    "revenue",
    "operating_income",
    "net_income",
    "operating_cash_flow",
    "capex",
    "cash",
    "long_term_debt",
    "operating_lease_liability",
    "debt_ex_op_lease",
    "shares_outstanding",
    "dividends_paid",
    "operating_margin",
    "roa",
    "debt_to_assets",
    "debt_ex_op_lease_to_assets_ex_rou",
    "capex_to_assets",
    "incalculable_reason",
)

ALIGNED_TIER1_COLUMNS = (
    "entity_id",
    "jurisdiction_exchange",
    "home_economy_iso2",
    "side",
    "train_cv_fold",
    "sampling_stratum_id",
    "model_stratum_id_2018_hist",
    "model_stratum_id_2022_hist",
    "month",
    "cutoff_2018_role",
    "cutoff_2022_role",
    "closed_until_precovid_selection",
    "target_status",
    "y_high",
    "y_low",
    "m_direction",
    "w_gap",
    "lag1_w_gap",
    "lag1_m_direction",
    "trailing_12m_div_yield",
    "twse_price_limit_regime",
    "twse_oct2008_down_limit_3_5pct",
    "asc842_adopted_fy",
    "asc842_active_in_month",
    "macro_input_period_end",
    "macro_missing_reason",
    "macro_tier1_masked_2018",
    "macro_tier1_masked_2022",
    "cbpol_rate",
    "us_fedfunds_rate",
    "us_10y_cmt_yield",
    "us_yield_curve_10y_3m",
    "ea_10y_yield",
    "cpi_12m_pct_bis",
    "us_pce_12m_pct",
    "imf_cpi_annual_pct",
    "bis_credit_priv_gdp_adj_a",
    "bis_credit_gap_adj_a",
    "bis_dsr_priv",
    "imf_gov_debt_gdp",
    "imf_real_gdp_growth",
    "imf_current_account_gdp",
    "us_rdpi_12m_pct",
    "us_corp_profits_12m_pct",
    "us_unemp_rate",
    "us_ip_12m_pct",
    "us_m2_12m_pct",
    "bis_real_eer_broad",
    "bis_spp_yoy_pct",
    "deflation_tier",
    "deflation_method_flag",
    "fund_input_period_start",
    "fund_input_period_end",
    "fund_form",
    "fund_missing_reason",
    "fund_tier1_masked_2018",
    "fund_tier1_masked_2022",
    "raw_unadj_mcap_local",
    "real_2025_usd_mcap_fx",
    "mcap_deflation_tier",
    "mcap_deflation_method_flag",
    "mcap_incalculable_reason",
    "book_to_market",
    "operating_margin",
    "roa",
    "debt_to_assets",
    "debt_ex_op_lease_to_assets_ex_rou",
    "capex_to_assets",
    "fund_incalculable_reason",
)

ALIGNED_TIER2_COLUMNS = (
    "entity_id",
    "jurisdiction_exchange",
    "home_economy_iso2",
    "side",
    "train_cv_fold",
    "sampling_stratum_id",
    "model_stratum_id_2018_hist",
    "model_stratum_id_2022_hist",
    "buy_month",
    "horizon_months",
    "sell_month",
    "cutoff_2018_pair_role",
    "cutoff_2022_pair_role",
    "target_status",
    "y_high",
    "y_low",
    "m_direction",
    "w_gap",
    "lag1_w_gap",
    "lag1_m_direction",
    "trailing_12m_div_yield",
    "twse_price_limit_regime_buy",
    "twse_oct2008_down_limit_3_5pct_sell",
    "asc842_active_at_buy",
    "macro_input_period_end",
    "macro_missing_reason",
    "cbpol_rate",
    "us_fedfunds_rate",
    "us_10y_cmt_yield",
    "us_yield_curve_10y_3m",
    "ea_10y_yield",
    "cpi_12m_pct_bis",
    "us_pce_12m_pct",
    "imf_cpi_annual_pct",
    "bis_credit_priv_gdp_adj_a",
    "bis_credit_gap_adj_a",
    "bis_dsr_priv",
    "imf_gov_debt_gdp",
    "imf_real_gdp_growth",
    "imf_current_account_gdp",
    "us_rdpi_12m_pct",
    "us_corp_profits_12m_pct",
    "us_unemp_rate",
    "us_ip_12m_pct",
    "us_m2_12m_pct",
    "bis_real_eer_broad",
    "bis_spp_yoy_pct",
    "deflation_tier",
    "deflation_method_flag",
    "fund_input_period_end",
    "fund_missing_reason",
    "real_2025_usd_mcap_fx",
    "mcap_incalculable_reason",
    "book_to_market",
    "operating_margin",
    "roa",
    "debt_to_assets",
    "debt_ex_op_lease_to_assets_ex_rou",
    "capex_to_assets",
    "fund_incalculable_reason",
)


def add_months(ym, delta):
    """Shifts a YYYY-MM string by `delta` integer calendar months. Pure function."""
    y = int(ym[:4])
    m = int(ym[5:7]) - 1 + int(delta)
    ny = y + (m // 12)
    nm = (m % 12) + 1
    return f"{ny:04d}-{nm:02d}"


def parse_roc_date_to_iso(roc_text):
    """Converts a TWSE ROC date string like '98年02月09日' or '113/05/30' to ISO 'YYYY-MM-DD' (or '' if invalid). Pure function."""
    text = str(roc_text or "").strip()
    m = ROC_DATE_RE.match(text)
    if m:
        y = int(m.group(1)) + 1911
        mo = int(m.group(2))
        d = int(m.group(3))
        if 1912 <= y <= 2100 and 1 <= mo <= 12 and 1 <= d <= 31:
            return f"{y:04d}-{mo:02d}-{d:02d}"
    parts = text.split("/")
    if len(parts) == 3 and all(p.isdigit() for p in parts):
        y = int(parts[0]) + (1911 if int(parts[0]) < 1900 else 0)
        mo, d = int(parts[1]), int(parts[2])
        if 1912 <= y <= 2100 and 1 <= mo <= 12 and 1 <= d <= 31:
            return f"{y:04d}-{mo:02d}-{d:02d}"
    return ""


def first_trading_weekday_of_month(ym, market="US"):
    """Computes the earliest non-weekend (and major New Year's Day holiday) trading date YYYY-MM-DD in `ym`. Pure function."""
    y = int(ym[:4])
    m = int(ym[5:7])
    day = 1
    while day <= 7:
        dt = datetime.date(y, m, day)
        is_weekend = dt.weekday() >= 5
        # Jan 1 is a market holiday on both US and TW exchanges; US also observes Jan 2 if Jan 1 is Sun
        is_nyd = (m == 1 and day == 1) or (market == "US" and m == 1 and day == 2 and datetime.date(y, 1, 1).weekday() == 6)
        if not is_weekend and not is_nyd:
            return dt.isoformat()
        day += 1
    return f"{ym}-01"


def is_intra_month_split_date(eff_date_iso, market="US"):
    """Returns True if split `eff_date_iso` occurs strictly after the first trading weekday of its month, contaminating unadjusted monthly [low, high]. Pure function."""
    if not eff_date_iso or len(eff_date_iso) < 10:
        return False
    first_td = first_trading_weekday_of_month(eff_date_iso[:7], market=market)
    return eff_date_iso > first_td


def _parse_float_clean(raw):
    text = str(raw if raw is not None else "").replace(",", "").strip()
    if not text or text in ("--", "NA", "N/A", "None", "null", "ND"):
        return None
    try:
        v = float(text)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def _fmt_float(val, digits=8):
    if val is None or (isinstance(val, float) and not math.isfinite(val)):
        return ""
    return f"{float(val):.{digits}f}"


def compute_split_only_adjusted_us_entries(monthly_adj_payload, splits_payload, *, ipo_date="", delisting_date="", end_month_cap=WINDOW_END_MONTH):
    """Builds split-only adjusted monthly price rows from Alpha Vantage TIME_SERIES_MONTHLY_ADJUSTED + SPLITS JSON payloads.

    CRITICAL AUDIT CONTRACT (S-12 + 2026-12-14 empirical discovery):
      - NEVER reads or uses `5. adjusted close` (which strips cash dividends across 156 observed months AND double-applied
        a 1-for-8 reverse split on 2014-08-13 as 0.125^2 = 0.015625).
      - Applies ONLY explicit `SPLITS` events (`split_factor > 0`) backward to months strictly before the split month.
      - Flags intra-month splits (`eff_date > first_trading_weekday`) as `intra_month_split_hl_contaminated = 'yes'`
        and `entry_hl_status = 'intra_month_split_unadjusted_hl'` because raw monthly high/low mix pre-split and post-split prices.
      - Drops any month outside [1946-01, end_month_cap] (e.g., partial 2026-12 bars) and reports `dropped_out_of_window`.
    Pure function.
    """
    ts = monthly_adj_payload.get("Monthly Adjusted Time Series", {})
    if not isinstance(ts, dict):
        ts = {}

    split_events = []
    for ev in (splits_payload or {}).get("data", []):
        eff = str(ev.get("effective_date", "")).strip()
        sf = _parse_float_clean(ev.get("split_factor"))
        if len(eff) >= 10 and sf is not None and sf > 0.0 and abs(sf - 1.0) > 1e-9:
            split_events.append((eff, sf))
    split_events.sort(key=lambda x: x[0])

    # Keep the latest trading date per YYYY-MM inside [WINDOW_START_MONTH, end_month_cap]
    by_month = {}
    dropped_out_of_window = 0
    for date_str, bar in sorted(ts.items()):
        if len(date_str) < 7:
            continue
        ym = date_str[:7]
        if ym < WINDOW_START_MONTH or ym > end_month_cap:
            dropped_out_of_window += 1
            continue
        by_month[ym] = (date_str, bar)

    rows = []
    prev_adj_close = None
    prev_month = None
    for ym in sorted(by_month):
        date_str, bar = by_month[ym]
        raw_open = _parse_float_clean(bar.get("1. open"))
        raw_high = _parse_float_clean(bar.get("2. high"))
        raw_low = _parse_float_clean(bar.get("3. low"))
        raw_close = _parse_float_clean(bar.get("4. close"))
        volume = _parse_float_clean(bar.get("6. volume"))
        div_amt = _parse_float_clean(bar.get("7. dividend amount")) or 0.0
        if raw_high is None or raw_low is None or raw_close is None or raw_high <= 0 or raw_low <= 0 or raw_close <= 0:
            continue

        # Cumulative split factor for all split events occurring strictly AFTER month `ym`
        cum_sf = 1.0
        month_splits = []
        for eff, sf in split_events:
            eff_ym = eff[:7]
            if eff_ym > ym:
                cum_sf *= sf
            elif eff_ym == ym:
                month_splits.append((eff, sf))

        sf_in_month = 1.0
        eff_dates = []
        intra_split = False
        for eff, sf in month_splits:
            sf_in_month *= sf
            eff_dates.append(eff)
            if is_intra_month_split_date(eff, market="US"):
                intra_split = True

        adj_open = (raw_open / cum_sf) if (raw_open is not None and raw_open > 0) else None
        adj_high = raw_high / cum_sf
        adj_low = raw_low / cum_sf
        adj_close = raw_close / cum_sf

        # Check partial IPO or delisting month
        is_partial = False
        if len(ipo_date) >= 10 and ipo_date[:7] == ym and int(ipo_date[8:10]) > 3:
            is_partial = True
        if len(delisting_date) >= 10 and delisting_date[:7] == ym and int(delisting_date[8:10]) < 26:
            is_partial = True

        if intra_split:
            hl_status = "intra_month_split_unadjusted_hl"
        elif is_partial:
            hl_status = "partial_month_ipo_or_delisting"
        elif adj_low > adj_high:
            hl_status = "invalid_low_gt_high"
        else:
            hl_status = "ok_full_month"

        # Prior month close anchor (must be immediately preceding calendar month t-1)
        anchor_prior = prev_adj_close if (prev_month is not None and add_months(prev_month, 1) == ym) else None

        rows.append({
            "month": ym,
            "raw_open": raw_open,
            "raw_high": raw_high,
            "raw_low": raw_low,
            "raw_close": raw_close,
            "volume": volume,
            "dividend_amount": div_amt,
            "split_factor_in_month": sf_in_month,
            "cum_split_factor_to_latest": cum_sf,
            "adj_open": adj_open,
            "adj_high": adj_high,
            "adj_low": adj_low,
            "adj_close": adj_close,
            "adj_anchor_prior_close": anchor_prior,
            "anchor_basis": "prior_month_split_only_close",
            "has_split_in_month": "yes" if month_splits else "no",
            "split_effective_date": ";".join(eff_dates),
            "intra_month_split_hl_contaminated": "yes" if intra_split else "no",
            "twse_combined_rights_cash_event": "no",
            "entry_hl_status": hl_status,
        })
        prev_adj_close = adj_close
        prev_month = ym

    return rows, {"dropped_out_of_window": dropped_out_of_window, "split_events_count": len(split_events)}


def parse_twse_twt49u_events(twt49u_payloads):
    """Parses TWSE TWT49U JSON payloads by header name (handling both 17-col 2003-2008 and 15-col 2009-2026 schemas).

    Returns dict `{stock_code: [(eff_date_iso, split_factor, cash_div, kind_label, combined_flag), ...]}` sorted by date.
    Pure function.
    """
    events_by_code = {}
    seen = set()
    for payload in twt49u_payloads:
        if not isinstance(payload, dict) or payload.get("stat") != "OK":
            continue
        fields = payload.get("fields") or []
        idx = {str(name).strip(): i for i, name in enumerate(fields)}
        if "資料日期" not in idx or "股票代號" not in idx or "權/息" not in idx:
            continue
        for row in payload.get("data") or []:
            if not isinstance(row, list) or len(row) <= idx["權/息"]:
                continue
            code = str(row[idx["股票代號"]]).strip()
            eff_iso = parse_roc_date_to_iso(row[idx["資料日期"]])
            if not code or not eff_iso:
                continue
            kind = str(row[idx["權/息"]]).strip()
            pb = _parse_float_clean(row[idx["除權息前收盤價"]]) if "除權息前收盤價" in idx else None
            pr = _parse_float_clean(row[idx["除權息參考價"]]) if "除權息參考價" in idx else None
            pxd = _parse_float_clean(row[idx["減除股利參考價"]]) if "減除股利參考價" in idx else None
            dv = _parse_float_clean(row[idx["息值"]]) if "息值" in idx else None
            tot = _parse_float_clean(row[idx["權值+息值"]]) if "權值+息值" in idx else None

            sf = 1.0
            cash_div = 0.0
            combined_flag = "no"
            if kind == "息":
                sf = 1.0
                cash_div = dv if dv is not None else (tot or 0.0)
            elif kind == "權":
                if pb and pr and pr > 0.0:
                    sf = pb / pr
            elif kind == "權息":
                if dv is not None and pb and pr and pr > 0.0 and (pb - dv) > 0.0:
                    # 2003-2008 schema explicitly separates cash dividend (息值): pure rights factor = (pb - dv) / pr
                    sf = (pb - dv) / pr
                    cash_div = dv
                elif pb and pr and pr > 0.0:
                    # 2009+ schema combines stock+cash dividends in summary row: use ex_div_ref/pr when strictly separable, else pb/pr with explicit flag
                    if pxd and pxd > pr:
                        sf = pxd / pr
                    else:
                        sf = pb / pr
                    combined_flag = "yes"
                    cash_div = tot or 0.0
            dedup_key = (code, eff_iso, kind)
            if dedup_key in seen:
                continue
            seen.add(dedup_key)
            events_by_code.setdefault(code, []).append((eff_iso, sf, cash_div, kind, combined_flag))

    for code in events_by_code:
        events_by_code[code].sort(key=lambda x: x[0])
    return events_by_code


def compute_split_only_adjusted_tw_entries(fmsrfk_payloads, twt_events_for_code, *, ipo_date="", delisting_date="", end_month_cap=WINDOW_END_MONTH):
    """Builds split/rights-adjusted monthly entries from TWSE FMSRFK annual JSON payloads + parsed TWT49U events.

    Uses TWSE FMSRFK monthly High (`最高價`), Low (`最低價`), and Volume-Weighted Average Price (`加權(A/B)平均價`, stored as
    `raw_close` / `adj_close` anchor since FMSRFK publishes VWAP rather than month-end close). Pure function.
    """
    by_month = {}
    dropped_out_of_window = 0
    for payload in fmsrfk_payloads:
        if not isinstance(payload, dict) or payload.get("stat") != "OK":
            continue
        fields = payload.get("fields") or []
        idx = {str(name).strip(): i for i, name in enumerate(fields)}
        if "年度" not in idx or "月份" not in idx or "最高價" not in idx or "最低價" not in idx:
            continue
        vwap_col = next((i for name, i in idx.items() if "平均價" in name), None)
        vol_col = next((i for name, i in idx.items() if "成交股數" in name), None)
        for r in payload.get("data") or []:
            if not isinstance(r, list) or len(r) < 5:
                continue
            yr_raw = str(r[idx["年度"]]).strip()
            mo_raw = str(r[idx["月份"]]).strip()
            if not yr_raw.isdigit() or not mo_raw.isdigit():
                continue
            yr = int(yr_raw) + (1911 if int(yr_raw) < 1900 else 0)
            mo = int(mo_raw)
            if not (1 <= mo <= 12):
                continue
            ym = f"{yr:04d}-{mo:02d}"
            if ym < WINDOW_START_MONTH or ym > end_month_cap:
                dropped_out_of_window += 1
                continue
            hi = _parse_float_clean(r[idx["最高價"]])
            lo = _parse_float_clean(r[idx["最低價"]])
            vwap = _parse_float_clean(r[vwap_col]) if vwap_col is not None and vwap_col < len(r) else None
            vol = _parse_float_clean(r[vol_col]) if vol_col is not None and vol_col < len(r) else None
            if hi is None or lo is None or vwap is None or hi <= 0 or lo <= 0 or vwap <= 0:
                continue
            by_month[ym] = (hi, lo, vwap, vol)

    split_events = [(eff, sf, div, kind, comb) for eff, sf, div, kind, comb in (twt_events_for_code or []) if sf > 0.0]

    rows = []
    prev_adj_close = None
    prev_month = None
    for ym in sorted(by_month):
        raw_high, raw_low, raw_vwap, volume = by_month[ym]
        cum_sf = 1.0
        sf_in_month = 1.0
        div_amt = 0.0
        eff_dates = []
        intra_split = False
        combined_flag = False
        for eff, sf, div, kind, comb in split_events:
            eff_ym = eff[:7]
            if eff_ym > ym:
                cum_sf *= sf
            elif eff_ym == ym:
                div_amt += div
                if abs(sf - 1.0) > 1e-6:
                    sf_in_month *= sf
                    eff_dates.append(eff)
                    if comb == "yes":
                        combined_flag = True
                    # Flag material intra-month rights/split (>5% adjustment after first trading day)
                    if is_intra_month_split_date(eff, market="TW") and abs(sf - 1.0) > 0.05:
                        intra_split = True

        adj_high = raw_high / cum_sf
        adj_low = raw_low / cum_sf
        adj_vwap = raw_vwap / cum_sf

        is_partial = False
        if len(ipo_date) >= 10 and ipo_date[:7] == ym and int(ipo_date[8:10]) > 3:
            is_partial = True
        if len(delisting_date) >= 10 and delisting_date[:7] == ym and int(delisting_date[8:10]) < 26:
            is_partial = True

        if intra_split:
            hl_status = "intra_month_split_unadjusted_hl"
        elif is_partial:
            hl_status = "partial_month_ipo_or_delisting"
        elif adj_low > adj_high:
            hl_status = "invalid_low_gt_high"
        else:
            hl_status = "ok_full_month"

        anchor_prior = prev_adj_close if (prev_month is not None and add_months(prev_month, 1) == ym) else None

        rows.append({
            "month": ym,
            "raw_open": None,
            "raw_high": raw_high,
            "raw_low": raw_low,
            "raw_close": raw_vwap,
            "volume": volume,
            "dividend_amount": div_amt,
            "split_factor_in_month": sf_in_month,
            "cum_split_factor_to_latest": cum_sf,
            "adj_open": None,
            "adj_high": adj_high,
            "adj_low": adj_low,
            "adj_close": adj_vwap,
            "adj_anchor_prior_close": anchor_prior,
            "anchor_basis": "prior_month_twse_split_only_vwap",
            "has_split_in_month": "yes" if eff_dates else "no",
            "split_effective_date": ";".join(eff_dates),
            "intra_month_split_hl_contaminated": "yes" if intra_split else "no",
            "twse_combined_rights_cash_event": "yes" if combined_flag else "no",
            "entry_hl_status": hl_status,
        })
        prev_adj_close = adj_vwap
        prev_month = ym

    return rows, {"dropped_out_of_window": dropped_out_of_window, "split_events_count": len(split_events)}


def classify_historical_sec_filer_status(forms_and_dates, cutoff_date_iso):
    """Classifies domestic vs foreign SEC filer status strictly from filing dates <= `cutoff_date_iso` (fixes S-9 / C-X01).

    Reads both annual (10-K/20-F/40-F) and interim (10-Q/6-K) forms strictly on or before `cutoff_date_iso`.
    Returns one of: 'domestic', 'foreign', 'mixed_domestic_foreign', 'unknown'. Pure function.
    """
    has_dom = False
    has_for = False
    dom_set = DOMESTIC_ANNUAL_FORMS | {"10-Q", "10-QSB"}
    for_set = FOREIGN_ANNUAL_FORMS | {"6-K"}
    for form, fdate in forms_and_dates:
        fd = str(fdate or "").strip()
        if not fd or fd > cutoff_date_iso:
            continue
        f_clean = str(form or "").strip().upper().replace("/A", "")
        if f_clean in dom_set:
            has_dom = True
        elif f_clean in for_set:
            has_for = True
    if has_dom and has_for:
        return "mixed_domestic_foreign"
    if has_dom:
        return "domestic"
    if has_for:
        return "foreign"
    return "unknown"


def extract_historical_sec_filer_statuses_from_zip(submissions_zip_path, target_ciks):
    """Streams ONLY `target_ciks` (main JSON + archived `filings.files` JSONs) from `submissions.zip` to compute historical filer statuses at 2018-12 and 2022-12. Bounded memory."""
    wanted = {str(c).zfill(10) for c in target_ciks if str(c).strip()}
    results = {}
    if not wanted or not Path(submissions_zip_path).is_file():
        return results
    with zipfile.ZipFile(submissions_zip_path) as zf:
        avail = set(zf.namelist())
        for cik10 in sorted(wanted):
            main_name = f"CIK{cik10}.json"
            if main_name not in avail:
                continue
            doc = json.loads(zf.read(main_name).decode("utf-8"))
            filings = doc.get("filings", {})
            pairs = []
            recent = filings.get("recent", {})
            for frm, fd in zip(recent.get("form", []), recent.get("filingDate", [])):
                pairs.append((frm, fd))
            for extra in filings.get("files", []):
                ename = extra.get("name", "")
                if ename and ename in avail:
                    edoc = json.loads(zf.read(ename).decode("utf-8"))
                    for frm, fd in zip(edoc.get("form", []), edoc.get("filingDate", [])):
                        pairs.append((frm, fd))
            bus = doc.get("addresses", {}).get("business", {}) or {}
            results[cik10] = {
                "filer_status_2018_hist": classify_historical_sec_filer_status(pairs, "2018-12-31"),
                "filer_status_2022_hist": classify_historical_sec_filer_status(pairs, "2022-12-31"),
                "fiscal_year_end_mmdd": str(doc.get("fiscalYearEnd") or "").strip(),
                "business_country_code": str(bus.get("stateOrCountry") or "").strip(),
                "business_country_desc": str(bus.get("stateOrCountryDescription") or "").strip(),
                "state_of_inc": str(doc.get("stateOfIncorporation") or "").strip(),
            }
    return results


def build_cutoff_safe_hist_model_stratum(entity_row, cutoff_year, hist_filer_status):
    """Rebuilds cutoff-safe `model_stratum_id(c)` using true historical `hist_filer_status` strictly <= cutoff (fixes S-9). Pure function."""
    ex = str(entity_row.get("exchange_group") or "unknown").strip() or "unknown"
    home = str(entity_row.get("home_economy_group") or "unknown").strip() or "unknown"
    dom = str(hist_filer_status or "unknown").strip() or "unknown"
    ipo = str(entity_row.get("ipo_date") or "").strip()
    if len(ipo) >= 4 and ipo[:4].isdigit():
        ipo_yr = int(ipo[:4])
        if ipo_yr > cutoff_year:
            era = "post_cutoff_ipo"
        elif ipo_yr < 2000:
            era = "pre_2000"
        elif ipo_yr <= 2009:
            era = "2000_2009"
        else:
            era = "2010_to_cutoff"
    else:
        era = "unknown"
    first_fy_raw = str(entity_row.get("xbrl_first_fy") or "").strip()
    sec_by_c = "yes" if (first_fy_raw.isdigit() and int(first_fy_raw) <= cutoff_year) else "no"
    return f"M{cutoff_year}|{ex}|{home}|sec={sec_by_c}|{era}|{dom}"


def parse_sec_companyfacts_for_entity(entity_id, cik10, cf_doc, fiscal_year_end_mmdd=""):
    """Extracts streamlined canonical SEC XBRL fundamental intervals (annual/quarterly), ASC 606 revenue tag provenance, and ASC 842 per-company adoption FY + lease-stripped ratios. Pure function."""
    facts = cf_doc.get("facts", {})
    if not isinstance(facts, dict):
        return [], ""

    # Gather candidate observations by (period_end, form, fp)
    concept_map = dict(SEC_ANCHOR_CONCEPTS)
    concept_map["rou_assets"] = ASC842_ROU_TAGS
    concept_map["op_lease_curr"] = ASC842_LEASE_LIAB_CURRENT_TAGS
    concept_map["op_lease_noncurr"] = ASC842_LEASE_LIAB_NONCURRENT_TAGS
    concept_map["op_lease_total"] = ASC842_LEASE_LIAB_TOTAL_TAGS
    concept_map["dividends_paid"] = DIVIDENDS_PAID_TAGS

    allowed_forms = {"10-K", "10-K405", "10-KSB", "10-KT", "10-Q", "20-F", "40-F"}
    # Prefer annual/quarterly observations keyed by (period_end, form_bucket)
    records_by_key = {}
    asc842_first_fy = None

    for cname, tag_specs in concept_map.items():
        for priority_idx, (tax, tag) in enumerate(tag_specs):
            tag_obj = facts.get(tax, {}).get(tag)
            if not isinstance(tag_obj, dict):
                continue
            units_dict = tag_obj.get("units", {})
            for unit_name, obs_list in units_dict.items():
                # Shares use 'shares'; monetary concepts use 3-letter currency codes (USD, EUR, CNY, etc.)
                is_shares = cname == "shares_outstanding"
                if is_shares and unit_name != "shares":
                    continue
                if not is_shares and (len(unit_name) != 3 or not unit_name.isalpha()):
                    continue
                for obs in obs_list:
                    form = str(obs.get("form") or "").strip().upper().replace("/A", "")
                    if form not in allowed_forms:
                        continue
                    end_dt = str(obs.get("end") or "").strip()
                    if len(end_dt) < 10 or end_dt[:7] < WINDOW_START_MONTH or end_dt[:7] > WINDOW_END_MONTH:
                        continue
                    val = _parse_float_clean(obs.get("val"))
                    if val is None:
                        continue
                    start_dt = str(obs.get("start") or "").strip()
                    filed_dt = str(obs.get("filed") or "").strip()
                    fy = obs.get("fy")
                    fp = str(obs.get("fp") or "").strip().upper()
                    # Detect per-company ASC 842 adoption FY directly from first ROU / lease liability tag
                    if cname in ("rou_assets", "op_lease_total", "op_lease_noncurr") and end_dt >= "2019-01-01":
                        fy_int = int(fy) if str(fy or "").isdigit() else int(end_dt[:4])
                        if asc842_first_fy is None or fy_int < asc842_first_fy:
                            asc842_first_fy = fy_int
                    key = (end_dt, "annual" if form in ("10-K", "10-K405", "10-KSB", "10-KT", "20-F", "40-F") else "quarterly")
                    bucket = records_by_key.setdefault(key, {
                        "period_start": start_dt,
                        "period_end": end_dt,
                        "form": form,
                        "fy": str(fy or ""),
                        "fp": fp or ("FY" if key[1] == "annual" else ""),
                        "filed_date": filed_dt,
                        "currency": "" if is_shares else unit_name,
                        "values": {},
                        "priorities": {},
                        "tags": {},
                    })
                    if not is_shares and not bucket["currency"]:
                        bucket["currency"] = unit_name
                    if start_dt and (not bucket["period_start"] or start_dt < bucket["period_start"]):
                        bucket["period_start"] = start_dt
                    if filed_dt and filed_dt > bucket["filed_date"]:
                        bucket["filed_date"] = filed_dt
                    # Keep highest-priority tag (lowest priority_idx); break ties by latest filing date
                    prev_pri = bucket["priorities"].get(cname)
                    if prev_pri is None or priority_idx < prev_pri:
                        bucket["values"][cname] = val
                        bucket["priorities"][cname] = priority_idx
                        bucket["tags"][cname] = f"{tax}:{tag}"

    # Fallback ASC 842 adoption FY per FASB ASU 2016-02 (PBE fiscal years beginning after 2018-12-15)
    if asc842_first_fy is None:
        if len(fiscal_year_end_mmdd) == 4 and fiscal_year_end_mmdd.isdigit():
            fye_m = int(fiscal_year_end_mmdd[:2])
            fye_d = int(fiscal_year_end_mmdd[2:])
            # Calendar year-end (12/16..12/31) starts FY2019 after 2018-12-15 -> adopts in FY2019; earlier FYE (e.g. June 30) starts FY2020 on 2019-07-01 -> adopts in FY2020
            asc842_first_fy = 2019 if (fye_m == 12 and fye_d >= 15) else 2020
        else:
            asc842_first_fy = 2019

    out_rows = []
    for (end_dt, _), b in sorted(records_by_key.items()):
        v = b["values"]
        assets = v.get("assets")
        rou = v.get("rou_assets")
        assets_ex_rou = (assets - rou) if (assets is not None and rou is not None) else assets
        op_lease = v.get("op_lease_total")
        if op_lease is None and (v.get("op_lease_curr") is not None or v.get("op_lease_noncurr") is not None):
            op_lease = (v.get("op_lease_curr") or 0.0) + (v.get("op_lease_noncurr") or 0.0)
        lt_debt = v.get("long_term_debt")
        debt_ex_lease = (max(0.0, lt_debt - op_lease) if (lt_debt is not None and op_lease is not None) else lt_debt)
        rev = v.get("revenue")
        op_inc = v.get("operating_income")
        net_inc = v.get("net_income")
        capex = v.get("capex")

        incalc = []
        if rev is not None and op_inc is not None:
            if rev > 0.0:
                op_margin = op_inc / rev
            else:
                op_margin = None
                incalc.append("zero_or_neg_revenue")
        else:
            op_margin = None

        if assets is not None and assets > 0.0:
            roa = (net_inc / assets) if net_inc is not None else None
            d2a = (lt_debt / assets) if lt_debt is not None else None
            c2a = (capex / assets) if capex is not None else None
        else:
            roa = d2a = c2a = None
            if assets is not None:
                incalc.append("zero_or_neg_assets")

        if assets_ex_rou is not None and assets_ex_rou > 0.0 and debt_ex_lease is not None:
            d2a_ex_lease = debt_ex_lease / assets_ex_rou
        else:
            d2a_ex_lease = None

        pstart = b["period_start"] or (f"{end_dt[:4]}-01-01" if b["fp"] == "FY" else end_dt)
        out_rows.append({
            "entity_id": entity_id,
            "sec_cik": cik10,
            "period_start": pstart,
            "period_end": end_dt,
            "period_end_month": end_dt[:7],
            "form": b["form"],
            "fy": b["fy"],
            "fp": b["fp"],
            "derived_q4_flag": "no",
            "filed_date": b["filed_date"],
            "currency": b["currency"] or "USD",
            "xbrl_revenue_tag_used": b["tags"].get("revenue", ""),
            "asc842_adopted_fy": str(asc842_first_fy),
            "assets": _fmt_float(assets, 2),
            "rou_assets": _fmt_float(rou, 2),
            "assets_ex_rou": _fmt_float(assets_ex_rou, 2),
            "liabilities": _fmt_float(v.get("liabilities"), 2),
            "equity": _fmt_float(v.get("equity"), 2),
            "revenue": _fmt_float(rev, 2),
            "operating_income": _fmt_float(op_inc, 2),
            "net_income": _fmt_float(net_inc, 2),
            "operating_cash_flow": _fmt_float(v.get("operating_cash_flow"), 2),
            "capex": _fmt_float(capex, 2),
            "cash": _fmt_float(v.get("cash"), 2),
            "long_term_debt": _fmt_float(lt_debt, 2),
            "operating_lease_liability": _fmt_float(op_lease, 2),
            "debt_ex_op_lease": _fmt_float(debt_ex_lease, 2),
            "shares_outstanding": _fmt_float(v.get("shares_outstanding"), 2),
            "dividends_paid": _fmt_float(v.get("dividends_paid"), 2),
            "operating_margin": _fmt_float(op_margin, 6),
            "roa": _fmt_float(roa, 6),
            "debt_to_assets": _fmt_float(d2a, 6),
            "debt_ex_op_lease_to_assets_ex_rou": _fmt_float(d2a_ex_lease, 6),
            "capex_to_assets": _fmt_float(c2a, 6),
            "incalculable_reason": ";".join(sorted(set(incalc))),
        })

    return out_rows, str(asc842_first_fy)


def _load_bis_monthly_by_filter(zip_path, area_col, filter_fn):
    """Streams a BIS CSV-in-ZIP and extracts `{area: {YYYY-MM: float}}` matching `filter_fn(row)`. Bounded memory."""
    out = {}
    if not Path(zip_path).is_file():
        return out
    with zipfile.ZipFile(zip_path) as zf:
        with zf.open(zf.namelist()[0]) as fh:
            reader = csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8"))
            tcols = [c for c in reader.fieldnames if len(c) == 7 and c[4] == "-" and c[:4].isdigit()]
            for row in reader:
                if not filter_fn(row):
                    continue
                area = str(row.get(area_col, "")).strip()
                if not area:
                    continue
                ser = {}
                for c in tcols:
                    v = _parse_float_clean(row.get(c))
                    if v is not None:
                        ser[c] = v
                if len(ser) > len(out.get(area, {})):
                    out[area] = ser
    return out


def _load_bis_quarterly_by_filter(zip_path, area_col, filter_fn):
    """Streams a quarterly BIS CSV-in-ZIP and returns `{area: {quarter_end_month: (period_start_ym, period_end_ym, float)}}`. Bounded memory."""
    out = {}
    if not Path(zip_path).is_file():
        return out
    with zipfile.ZipFile(zip_path) as zf:
        with zf.open(zf.namelist()[0]) as fh:
            reader = csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8"))
            qcols = [c for c in reader.fieldnames if "-Q" in c and len(c) == 7 and c[:4].isdigit()]
            for row in reader:
                if not filter_fn(row):
                    continue
                area = str(row.get(area_col, "")).strip()
                if not area:
                    continue
                ser = {}
                for c in qcols:
                    v = _parse_float_clean(row.get(c))
                    if v is not None:
                        yr = int(c[:4])
                        qn = int(c[6])
                        s_ym = f"{yr:04d}-{(qn - 1) * 3 + 1:02d}"
                        e_ym = f"{yr:04d}-{qn * 3:02d}"
                        ser[e_ym] = (s_ym, e_ym, v)
                if len(ser) > len(out.get(area, {})):
                    out[area] = ser
    return out


def _load_fed_h6_m2_only(fed_h6_csv_path):
    """Loads strictly continuous Fed H.6 M2 SA (`M2.M`) only — NEVER raw M1 (May 2020 Reg D break; G1-21). Pure function."""
    out = {}
    if not Path(fed_h6_csv_path).is_file():
        return out
    lines = Path(fed_h6_csv_path).read_text(encoding="utf-8", errors="replace").splitlines()
    hidx = next((i for i, l in enumerate(lines[:15]) if "Time Period" in l), None)
    if hidx is None:
        return out
    for row in csv.DictReader(lines[hidx:]):
        tp = str(row.get("Time Period", "")).strip()
        if len(tp) == 7 and tp[4] == "-" and WINDOW_START_MONTH <= tp <= WINDOW_END_MONTH:
            v = _parse_float_clean(row.get("M2.M"))
            if v is not None and v > 0.0:
                out[tp] = v
    return out


def _load_fed_daily_to_monthly_avg(csv_path, col_name):
    """Aggregates daily Fed H.15 CSV column to calendar-month arithmetic averages using exact `math.fsum`. Pure function."""
    buckets = {}
    if not Path(csv_path).is_file():
        return {}
    lines = Path(csv_path).read_text(encoding="utf-8", errors="replace").splitlines()
    hidx = next((i for i, l in enumerate(lines[:15]) if "Time Period" in l), None)
    if hidx is None:
        return {}
    for row in csv.DictReader(lines[hidx:]):
        tp = str(row.get("Time Period", "")).strip()
        if len(tp) >= 7:
            ym = tp[:7]
            if WINDOW_START_MONTH <= ym <= WINDOW_END_MONTH:
                v = _parse_float_clean(row.get(col_name))
                if v is not None:
                    buckets.setdefault(ym, []).append(v)
    return {ym: math.fsum(vals) / len(vals) for ym, vals in buckets.items() if vals}


def _load_ecb_monthly_yield(csv_path):
    """Loads ECB euro-area 10Y monthly yield CSV into `{YYYY-MM: float}`. Pure function."""
    out = {}
    if not Path(csv_path).is_file():
        return out
    with open(csv_path, encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            tp = str(row.get("TIME_PERIOD") or "").strip()
            v = _parse_float_clean(row.get("OBS_VALUE"))
            if len(tp) == 7 and v is not None and WINDOW_START_MONTH <= tp <= WINDOW_END_MONTH:
                out[tp] = v
    return out


def _load_dbnomics_period_map(json_path, *, allow_nonpositive=False):
    """Loads DBnomics single-series JSON into `{period_key: float}`, normalizing month-end `YYYY-MM-DD` strings (e.g., Fed H.15 / G.17) to `YYYY-MM` while keeping `YYYY-MM` and `YYYY-Q#` intact. Pure function."""
    p_path = Path(json_path)
    if not p_path.is_file():
        return {}
    payload = json.loads(p_path.read_text(encoding="utf-8"))
    docs = payload.get("series", {}).get("docs", [])
    if not docs:
        return {}
    doc = docs[0]
    out = {}
    for p_raw, v in zip(doc.get("period", []), doc.get("value", [])):
        if v is None or v == "NA":
            continue
        try:
            fv = float(v)
        except (TypeError, ValueError):
            continue
        if not math.isfinite(fv) or (not allow_nonpositive and fv <= 0.0):
            continue
        ps = str(p_raw).strip()
        if len(ps) == 10 and ps[4] == "-" and ps[7] == "-":
            ps = ps[:7]
        out[ps] = fv
    return out


def build_stage2_macro_monthly_panel(stage2_raw_dir, calendar_months, *, base_year=2025):
    """Builds canonical home-economy macro panel across key economies (`US`, `TW`, `GB`, `JP`, `CN`, `HK`, `KR`, `CA`, `XM`, `AU`, `CH`) with exact validity periods, M2-only money supply, BIS TC_ADJUST='A' credit, and G1-21 3-tier deflator factors. Pure given files."""
    s2 = Path(stage2_raw_dir)
    # Build economy list from CURRENCY_AREA_MAP (deduplicated by ISO2)
    iso2_to_meta = {}
    for cur, (iso2, iso3) in sorted(CURRENCY_AREA_MAP.items()):
        if iso2 not in iso2_to_meta:
            iso2_to_meta[iso2] = (iso3, cur)
    iso2_list = sorted(iso2_to_meta)
    iso3_list = sorted({v[0] for v in iso2_to_meta.values()})

    bis_cpi = load_bis_monthly_cpi_index(s2 / "bis_WS_LONG_CPI_csv_col.zip", iso2_list)
    bis_fx = load_bis_monthly_fx_per_usd(s2 / "bis_WS_XRU_csv_col.zip", iso2_list)
    bis_cbpol = _load_bis_monthly_by_filter(s2 / "bis_WS_CBPOL_csv_col.zip", "REF_AREA", lambda r: r.get("FREQ") == "M")
    # Enforce TC_ADJUST='A' (Break-Adjusted) exclusively per G1-21!
    bis_tc_gdp = _load_bis_quarterly_by_filter(
        s2 / "bis_WS_TC_csv_col.zip",
        "BORROWERS_CTY",
        lambda r: r.get("TC_BORROWERS") == "P" and r.get("TC_LENDERS") == "A" and r.get("VALUATION") == "M" and r.get("UNIT_TYPE") == "770" and r.get("TC_ADJUST") == "A",
    )
    bis_cgap = _load_bis_quarterly_by_filter(
        s2 / "bis_WS_CREDIT_GAP_csv_col.zip",
        "BORROWERS_CTY",
        lambda r: r.get("TC_BORROWERS") == "P" and r.get("TC_LENDERS") == "A" and r.get("CG_DTYPE") == "C",
    )
    bis_dsr = _load_bis_quarterly_by_filter(
        s2 / "bis_WS_DSR_csv_col.zip",
        "BORROWERS_CTY",
        lambda r: r.get("DSR_BORROWERS") == "P",
    )
    bis_eer = _load_bis_monthly_by_filter(
        s2 / "bis_WS_EER_csv_col.zip",
        "REF_AREA",
        lambda r: r.get("FREQ") == "M" and r.get("EER_TYPE") == "R" and r.get("EER_BASKET") == "B",
    )
    bis_spp = _load_bis_quarterly_by_filter(
        s2 / "bis_WS_SPP_csv_col.zip",
        "REF_AREA",
        lambda r: r.get("VALUE") == "R" and r.get("UNIT_MEASURE") == "771",
    )

    imf_cpi_pct = load_imf_datamapper_annual(s2 / "imf_weo_PCPIPCH.json", "PCPIPCH", iso3_list)
    imf_ppp = load_imf_datamapper_annual(s2 / "imf_weo_PPPEX.json", "PPPEX", iso3_list)
    imf_debt = load_imf_datamapper_annual(s2 / "imf_weo_GGXWDG_NGDP.json", "GGXWDG_NGDP", iso3_list)
    imf_gdp = load_imf_datamapper_annual(s2 / "imf_weo_NGDP_RPCH.json", "NGDP_RPCH", iso3_list)
    imf_ca = load_imf_datamapper_annual(s2 / "imf_weo_BCA_NGDPD.json", "BCA_NGDPD", iso3_list)

    us_fedfunds = _load_fed_daily_to_monthly_avg(s2 / "fed_h15_fedfunds.csv", "RIFSPFF_N.D")
    us_10y = _load_dbnomics_period_map(s2 / "dbnomics_fed_h15_10y.json", allow_nonpositive=True)
    us_3m = _load_dbnomics_period_map(s2 / "dbnomics_fed_h15_3m_tbill.json", allow_nonpositive=True)
    ea_10y = _load_ecb_monthly_yield(s2 / "ecb_ea_10y_yield.csv")
    us_pce = _load_dbnomics_period_map(s2 / "dbnomics_bea_pce_price.json")
    us_rdpi = _load_dbnomics_period_map(s2 / "dbnomics_bea_rdpi.json")
    us_unemp = _load_dbnomics_period_map(s2 / "dbnomics_bls_unemp.json", allow_nonpositive=True)
    us_ip = _load_dbnomics_period_map(s2 / "dbnomics_fed_g17_ip.json")
    us_m2 = _load_fed_h6_m2_only(s2 / "fed_h6_money.csv")
    us_corp_q_raw = _load_dbnomics_period_map(s2 / "dbnomics_bea_corp_profits.json", allow_nonpositive=True)
    us_corp_q = {}
    for qstr, val in us_corp_q_raw.items():
        if "-Q" in qstr and len(qstr) == 7:
            yr, qn = int(qstr[:4]), int(qstr[6])
            s_ym = f"{yr:04d}-{(qn - 1) * 3 + 1:02d}"
            e_ym = f"{yr:04d}-{qn * 3:02d}"
            us_corp_q[e_ym] = (s_ym, e_ym, val)

    us_cpi_base_2025 = annual_average_from_monthly(bis_cpi.get("US", {}), base_year)

    # Precompute IMF log-linear monthly CPI indices & fixed 2025 FX/PPP scalars per economy
    imf_cpi_monthly = {}
    imf_cpi_base_2025 = {}
    bis_cpi_base_2025 = {}
    fixed_2025_fx = {}
    fixed_2025_ppp = {}
    for iso2, (iso3, cur) in iso2_to_meta.items():
        ann_idx = build_annual_cpi_index_from_pct_change(imf_cpi_pct.get(iso3, {}), base_year=base_year)
        mon_idx = expand_annual_index_to_monthly_log_linear(ann_idx, start_ym="1980-01", end_ym=WINDOW_END_MONTH)
        imf_cpi_monthly[iso2] = mon_idx
        imf_cpi_base_2025[iso2] = annual_average_from_monthly(mon_idx, base_year) if mon_idx else None
        bis_cpi_base_2025[iso2] = annual_average_from_monthly(bis_cpi.get(iso2, {}), base_year)
        fixed_2025_fx[iso2] = 1.0 if cur == "USD" else annual_average_from_monthly(bis_fx.get(iso2, {}), base_year)
        fixed_2025_ppp[iso2] = 1.0 if cur == "USD" else imf_ppp.get(iso3, {}).get(base_year)

    def _covering_quarterly(q_map, ym):
        """Finds the quarterly observation covering month `ym` (period_start <= ym <= period_end)."""
        yr = int(ym[:4])
        mo = int(ym[5:7])
        q_end_m = ((mo - 1) // 3 + 1) * 3
        e_ym = f"{yr:04d}-{q_end_m:02d}"
        return q_map.get(e_ym)

    panel_rows = []
    macro_lookup = {}
    for iso2 in iso2_list:
        iso3, cur = iso2_to_meta[iso2]
        cpi_ser = bis_cpi.get(iso2, {})
        fx_ser = bis_fx.get(iso2, {})
        cb_ser = bis_cbpol.get(iso2, {})
        tc_ser = bis_tc_gdp.get(iso2, {})
        cg_ser = bis_cgap.get(iso2, {})
        dsr_ser = bis_dsr.get(iso2, {})
        eer_ser = bis_eer.get(iso2, {})
        spp_ser = bis_spp.get(iso2, {})
        imf_cpi_ser = imf_cpi_pct.get(iso3, {})
        imf_debt_ser = imf_debt.get(iso3, {})
        imf_gdp_ser = imf_gdp.get(iso3, {})
        imf_ca_ser = imf_ca.get(iso3, {})

        for ym in calendar_months:
            yr = int(ym[:4])
            prev12 = add_months(ym, -12)

            cpi_now = cpi_ser.get(ym)
            cpi_p12 = cpi_ser.get(prev12)
            cpi_12m = ((cpi_now / cpi_p12 - 1.0) * 100.0) if (cpi_now and cpi_p12 and cpi_p12 > 0) else None

            pce_now = us_pce.get(ym) if iso2 == "US" else None
            pce_p12 = us_pce.get(prev12) if iso2 == "US" else None
            pce_12m = ((pce_now / pce_p12 - 1.0) * 100.0) if (pce_now and pce_p12 and pce_p12 > 0) else None

            ip_now = us_ip.get(ym) if iso2 == "US" else None
            ip_p12 = us_ip.get(prev12) if iso2 == "US" else None
            ip_12m = ((ip_now / ip_p12 - 1.0) * 100.0) if (ip_now and ip_p12 and ip_p12 > 0) else None

            m2_now = us_m2.get(ym) if iso2 == "US" else None
            m2_p12 = us_m2.get(prev12) if iso2 == "US" else None
            m2_12m = ((m2_now / m2_p12 - 1.0) * 100.0) if (m2_now and m2_p12 and m2_p12 > 0) else None

            rdpi_now = us_rdpi.get(ym) if iso2 == "US" else None
            rdpi_p12 = us_rdpi.get(prev12) if iso2 == "US" else None
            rdpi_12m = ((rdpi_now / rdpi_p12 - 1.0) * 100.0) if (rdpi_now and rdpi_p12 and rdpi_p12 > 0) else None

            y10 = us_10y.get(ym) if iso2 == "US" else None
            y3m = us_3m.get(ym) if iso2 == "US" else None
            yc = (y10 - y3m) if (y10 is not None and y3m is not None) else None

            tc_q = _covering_quarterly(tc_ser, ym)
            cg_q = _covering_quarterly(cg_ser, ym)
            dsr_q = _covering_quarterly(dsr_ser, ym)
            spp_q = _covering_quarterly(spp_ser, ym)
            corp_q = _covering_quarterly(us_corp_q, ym) if iso2 == "US" else None
            corp_q_p12 = _covering_quarterly(us_corp_q, prev12) if iso2 == "US" else None
            corp_12m = (
                ((corp_q[2] / corp_q_p12[2] - 1.0) * 100.0)
                if (corp_q and corp_q_p12 and corp_q_p12[2] > 0)
                else None
            )

            credit_end = (tc_q[1] if tc_q else (cg_q[1] if cg_q else (dsr_q[1] if dsr_q else "")))
            imf_end = f"{yr:04d}-12" if (yr in imf_cpi_ser or yr in imf_debt_ser or yr in imf_gdp_ser) else ""
            if imf_end > WINDOW_END_MONTH:
                imf_end = WINDOW_END_MONTH

            # G1-21 3-tier deflation metadata for this (economy, month)
            defl_info = compute_tiered_real_2025_usd(
                1.0,
                currency=cur,
                month=ym,
                target_quantity_class="tradable_financial_level",
                local_cpi_monthly=cpi_now,
                local_cpi_base_2025=bis_cpi_base_2025.get(iso2),
                imf_cpi_monthly_interp=imf_cpi_monthly[iso2].get(ym),
                imf_cpi_base_2025=imf_cpi_base_2025.get(iso2),
                fixed_2025_fx_per_usd=fixed_2025_fx.get(iso2),
                fixed_2025_ppp_per_usd=fixed_2025_ppp.get(iso2),
                period_fx_per_usd=fx_ser.get(ym),
                us_deflator_monthly=bis_cpi.get("US", {}).get(ym),
                us_deflator_base_2025=us_cpi_base_2025,
            )
            # Local-currency 2025 deflator factor (base_2025 / cpi_t)
            if cur == "USD" and bis_cpi.get("US", {}).get(ym) and us_cpi_base_2025:
                defl_factor = us_cpi_base_2025 / bis_cpi["US"][ym]
            elif cpi_now and bis_cpi_base_2025.get(iso2):
                defl_factor = bis_cpi_base_2025[iso2] / cpi_now
            elif imf_cpi_monthly[iso2].get(ym) and imf_cpi_base_2025.get(iso2):
                defl_factor = imf_cpi_base_2025[iso2] / imf_cpi_monthly[iso2][ym]
            else:
                defl_factor = None

            rec = {
                "economy_iso2": iso2,
                "economy_iso3": iso3,
                "currency": cur,
                "month": ym,
                "cbpol_rate": _fmt_float(cb_ser.get(ym), 4),
                "cbpol_period_end": ym if ym in cb_ser else "",
                "us_fedfunds_rate": _fmt_float(us_fedfunds.get(ym) if iso2 == "US" else None, 4),
                "us_10y_cmt_yield": _fmt_float(y10, 4),
                "us_3m_tbill_yield": _fmt_float(y3m, 4),
                "us_yield_curve_10y_3m": _fmt_float(yc, 4),
                "ea_10y_yield": _fmt_float(ea_10y.get(ym) if iso2 == "XM" else None, 4),
                "cpi_index_bis": _fmt_float(cpi_now, 4),
                "cpi_12m_pct_bis": _fmt_float(cpi_12m, 4),
                "us_pce_price_index": _fmt_float(pce_now, 4),
                "us_pce_12m_pct": _fmt_float(pce_12m, 4),
                "imf_cpi_annual_pct": _fmt_float(imf_cpi_ser.get(yr), 4),
                "imf_cpi_period_end": imf_end if yr in imf_cpi_ser else "",
                "bis_credit_priv_gdp_adj_a": _fmt_float(tc_q[2] if tc_q else None, 4),
                "bis_credit_gap_adj_a": _fmt_float(cg_q[2] if cg_q else None, 4),
                "bis_dsr_priv": _fmt_float(dsr_q[2] if dsr_q else None, 4),
                "bis_credit_period_end": credit_end,
                "imf_gov_debt_gdp": _fmt_float(imf_debt_ser.get(yr), 4),
                "imf_real_gdp_growth": _fmt_float(imf_gdp_ser.get(yr), 4),
                "imf_current_account_gdp": _fmt_float(imf_ca_ser.get(yr), 4),
                "imf_annual_period_end": imf_end,
                "us_rdpi_real_bn": _fmt_float(rdpi_now, 3),
                "us_rdpi_12m_pct": _fmt_float(rdpi_12m, 4),
                "us_corp_profits_bn": _fmt_float(corp_q[2] if corp_q else None, 3),
                "us_corp_profits_12m_pct": _fmt_float(corp_12m, 4),
                "us_corp_profits_period_end": corp_q[1] if corp_q else "",
                "us_unemp_rate": _fmt_float(us_unemp.get(ym) if iso2 == "US" else None, 4),
                "us_ip_index": _fmt_float(ip_now, 4),
                "us_ip_12m_pct": _fmt_float(ip_12m, 4),
                "us_m2_sa_bn": _fmt_float(m2_now, 3),
                "us_m2_12m_pct": _fmt_float(m2_12m, 4),
                "bis_fx_per_usd": _fmt_float(1.0 if cur == "USD" else fx_ser.get(ym), 6),
                "bis_real_eer_broad": _fmt_float(eer_ser.get(ym), 4),
                "bis_spp_yoy_pct": _fmt_float(spp_q[2] if spp_q else None, 4),
                "bis_spp_period_end": spp_q[1] if spp_q else "",
                "deflation_tier": defl_info["deflation_tier"],
                "deflation_method_flag": defl_info["deflation_method_flag"],
                "deflator_to_2025_local_factor": _fmt_float(defl_factor, 8),
                "fixed_2025_fx_per_usd": _fmt_float(fixed_2025_fx.get(iso2), 6),
                "fixed_2025_ppp_per_usd": _fmt_float(fixed_2025_ppp.get(iso2), 6),
            }
            panel_rows.append(rec)
            macro_lookup[(iso2, ym)] = rec

    return panel_rows, macro_lookup, {
        "bis_cpi_by_iso2": bis_cpi,
        "bis_cpi_base_2025": bis_cpi_base_2025,
        "imf_cpi_monthly": imf_cpi_monthly,
        "imf_cpi_base_2025": imf_cpi_base_2025,
        "bis_fx_by_iso2": bis_fx,
        "fixed_2025_fx": fixed_2025_fx,
        "fixed_2025_ppp": fixed_2025_ppp,
        "us_cpi_base_2025": us_cpi_base_2025,
    }


def _select_macro_row_option_b(macro_lookup, iso2, buy_month):
    """Selects Option B macro values whose validity period ends strictly <= `buy_month` (monthly at `buy_month`, quarterly at latest completed quarter <= `buy_month`, annual at latest completed year <= `buy_month`). Pure function."""
    m_row = macro_lookup.get((iso2, buy_month))
    if not m_row:
        return None, ""
    out = dict(m_row)
    # Quarterly credit / gap: strictly last quarter with period_end <= buy_month
    yr, mo = int(buy_month[:4]), int(buy_month[5:7])
    last_q_end_m = (mo // 3) * 3
    if last_q_end_m == 0:
        q_end_ym = f"{yr - 1:04d}-12"
    else:
        q_end_ym = f"{yr:04d}-{last_q_end_m:02d}"
    q_row = macro_lookup.get((iso2, q_end_ym))
    if q_row and q_row.get("bis_credit_period_end") and q_row["bis_credit_period_end"] <= buy_month:
        out["bis_credit_priv_gdp_adj_a"] = q_row["bis_credit_priv_gdp_adj_a"]
        out["bis_credit_gap_adj_a"] = q_row["bis_credit_gap_adj_a"]
        out["bis_dsr_priv"] = q_row["bis_dsr_priv"]
        out["bis_credit_period_end"] = q_row["bis_credit_period_end"]
    else:
        out["bis_credit_priv_gdp_adj_a"] = ""
        out["bis_credit_gap_adj_a"] = ""
        out["bis_dsr_priv"] = ""
        out["bis_credit_period_end"] = ""

    if q_row and q_row.get("bis_spp_period_end") and q_row["bis_spp_period_end"] <= buy_month:
        out["bis_spp_yoy_pct"] = q_row["bis_spp_yoy_pct"]
        out["bis_spp_period_end"] = q_row["bis_spp_period_end"]
    else:
        out["bis_spp_yoy_pct"] = ""
        out["bis_spp_period_end"] = ""

    if q_row and q_row.get("us_corp_profits_period_end") and q_row["us_corp_profits_period_end"] <= buy_month:
        out["us_corp_profits_bn"] = q_row["us_corp_profits_bn"]
        out["us_corp_profits_12m_pct"] = q_row["us_corp_profits_12m_pct"]
        out["us_corp_profits_period_end"] = q_row["us_corp_profits_period_end"]
    else:
        out["us_corp_profits_bn"] = ""
        out["us_corp_profits_12m_pct"] = ""
        out["us_corp_profits_period_end"] = ""

    # Annual IMF series: strictly last completed year ending <= buy_month (Dec of yr if mo==12 else Dec of yr-1)
    ann_end_ym = f"{yr:04d}-12" if mo == 12 else f"{yr - 1:04d}-12"
    a_row = macro_lookup.get((iso2, ann_end_ym))
    if a_row and a_row.get("imf_annual_period_end") and a_row["imf_annual_period_end"] <= buy_month:
        out["imf_cpi_annual_pct"] = a_row["imf_cpi_annual_pct"]
        out["imf_gov_debt_gdp"] = a_row["imf_gov_debt_gdp"]
        out["imf_real_gdp_growth"] = a_row["imf_real_gdp_growth"]
        out["imf_current_account_gdp"] = a_row["imf_current_account_gdp"]
        out["imf_annual_period_end"] = a_row["imf_annual_period_end"]
    else:
        out["imf_cpi_annual_pct"] = ""
        out["imf_gov_debt_gdp"] = ""
        out["imf_real_gdp_growth"] = ""
        out["imf_current_account_gdp"] = ""
        out["imf_annual_period_end"] = ""

    return out, buy_month


def _select_latest_fundamental(fund_rows_sorted, target_month, *, mode):
    """Selects fundamental record for `target_month`:
      - mode='tier1_covering': latest interval covering `target_month` (period_start[:7] <= target_month <= period_end[:7]), falling back to latest ended <= target_month within 15 months.
      - mode='tier2_option_b': strictly latest interval with `period_end[:7] <= target_month` (within 18 months staleness window so stale decades-old filings never attach silently).
    Pure function.
    """
    if not fund_rows_sorted:
        return None
    if mode == "tier1_covering":
        covering = [
            f for f in fund_rows_sorted
            if f["period_start"][:7] <= target_month <= f["period_end_month"]
        ]
        if covering:
            # Prefer shortest valid covering interval (quarterly over annual), then latest end date
            covering.sort(key=lambda f: (f["form"] in ("10-K", "20-F", "40-F"), f["period_end"]), reverse=False)
            return covering[0]
    eligible = [
        f for f in fund_rows_sorted
        if f["period_end_month"] <= target_month and add_months(f["period_end_month"], 18) >= target_month
    ]
    if not eligible:
        return None
    eligible.sort(key=lambda f: (f["period_end"], f["form"] in ("10-K", "20-F", "40-F")))
    return eligible[-1]


def _classify_cutoff_pair_role(buy_month, sell_month, horizon_months, cutoff_month):
    """Classifies a Tier 2 (buy_month, sell_month) pair under `cutoff_month` per Version 4 Section 0.2 and G1-11. Pure function."""
    if cutoff_month == CUTOFF_2022 and int(horizon_months) == 60:
        return "h60_unavailable_2022_cutoff"
    if sell_month <= cutoff_month:
        return "in_cutoff_train_pair"
    if buy_month > cutoff_month:
        return "post_cutoff_future_pair"
    return "crossing_boundary_excluded"


def _write_tsv(path, columns, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(columns), delimiter="\t", lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in columns})


US_STATE_CODES = frozenset({
    "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "DC", "FL", "GA", "HI", "ID", "IL", "IN", "IA", "KS", "KY",
    "LA", "ME", "MD", "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ", "NM", "NY", "NC", "ND", "OH",
    "OK", "OR", "PA", "PR", "RI", "SC", "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY", "VI", "GU",
})
EURO_AREA_NAMES = frozenset({
    "austria", "belgium", "croatia", "cyprus", "estonia", "finland", "france", "germany", "greece",
    "ireland", "italy", "latvia", "lithuania", "luxembourg", "malta", "netherlands", "portugal",
    "slovakia", "slovenia", "spain",
})
COUNTRY_DESC_TO_ISO2 = {
    "canada": "CA",
    "china": "CN",
    "hong kong": "HK",
    "united kingdom": "GB",
    "england": "GB",
    "scotland": "GB",
    "wales": "GB",
    "japan": "JP",
    "korea": "KR",
    "south korea": "KR",
    "taiwan": "TW",
    "israel": "IL",
    "brazil": "BR",
    "australia": "AU",
    "switzerland": "CH",
    "india": "IN",
    "mexico": "MX",
    "singapore": "SG",
    "chile": "CL",
    "malaysia": "MY",
    "south africa": "ZA",
    "argentina": "AR",
}


def map_sec_business_country_to_iso2(business_country_code="", business_country_desc=""):
    """Maps SEC EDGAR business `stateOrCountry` / `stateOrCountryDescription` to canonical BIS/macro ISO2 code (e.g., Ontario, Canada -> CA; Ireland/Belgium -> XM; Israel -> IL; Hong Kong -> HK; US states -> US). Pure function."""
    code = str(business_country_code or "").strip().upper()
    desc = str(business_country_desc or "").strip().lower()
    if code in US_STATE_CODES and (not desc or desc == code.lower()):
        return "US"
    if desc:
        if any(ea in desc for ea in EURO_AREA_NAMES):
            return "XM"
        for kw, iso2 in COUNTRY_DESC_TO_ISO2.items():
            if kw in desc:
                return iso2
    if code in US_STATE_CODES:
        return "US"
    return "US"


def _map_home_economy_iso2(entity_row, sec_meta=None):
    """Maps an entity_master row to its canonical 2-letter home economy ISO2 code per G1-21 home-economy mapping (using SEC business HQ country for US-listed Foreign Private Issuers). Pure function."""
    jx = str(entity_row.get("jurisdiction_exchange") or "").strip().upper()
    if jx == "TW":
        return "TW"
    if sec_meta:
        mapped = map_sec_business_country_to_iso2(
            sec_meta.get("business_country_code", ""),
            sec_meta.get("business_country_desc", ""),
        )
        if mapped:
            return mapped
    return "US"


def run_align_entries(paths, config, argv, confirm_fn=None):
    """Stage 3 `align-entries`: builds split-only `entries_monthly.tsv` and canonical `aligned_base/` (macro, SEC fundamentals, Tier 1, Tier 2) strictly for open fetched training companies (zero canonical imputation, zero individual prices printed)."""
    err = _check_gate1_config_present(config)
    if config.get("dry_run", False):
        print("segment\talign-entries\tmode\tdry-run")
        print(f"config_status\t{'valid_frozen_gate1' if not err else err}")
        print("planned_outputs\tprocessed/entries_monthly.tsv, processed/aligned_base/{macro_monthly_panel,sec_fundamentals_train,aligned_tier1_train,aligned_tier2_train}.tsv")
        print("requests_sent\t0")
        return 0
    if err:
        print(f"refused\talign-entries cannot run: {err}")
        return 2

    entity_master_path = paths["processed_dir"] / "locks" / "entity_master_v1.tsv"
    calendar_master_path = paths["processed_dir"] / "locks" / "calendar_master_v1.tsv"
    if not entity_master_path.is_file() or not calendar_master_path.is_file():
        print("refused\tMissing frozen entity_master_v1.tsv or calendar_master_v1.tsv")
        return 2

    with open(entity_master_path, encoding="utf-8", newline="") as fh:
        entity_master_rows = list(csv.DictReader(fh, delimiter="\t"))
    with open(calendar_master_path, encoding="utf-8", newline="") as fh:
        calendar_rows = list(csv.DictReader(fh, delimiter="\t"))
    cal_by_month = {r["month"]: r for r in calendar_rows}
    calendar_months = [r["month"] for r in calendar_rows]

    raw_stage3 = paths["raw_dir"] / "stage3_prices"
    tw_twt_dir = raw_stage3 / "twse_twt49u"
    tw_fms_dir = raw_stage3 / "twse_fmsrfk"
    av_us_dir = raw_stage3 / "av_us"

    # Retain-by-default check before rewriting existing aligned outputs unless --overwrite is explicitly supplied (PRE-2)
    aligned_dir = paths["processed_dir"] / "aligned_base"
    entries_path = paths["processed_dir"] / "entries_monthly.tsv"
    macro_path = aligned_dir / "macro_monthly_panel.tsv"
    fund_path = aligned_dir / "sec_fundamentals_train.tsv"
    tier1_path = aligned_dir / "aligned_tier1_train.tsv"
    tier2_path = aligned_dir / "aligned_tier2_train.tsv"
    summary_path = aligned_dir / "align_entries_summary.json"
    out_targets = [entries_path, macro_path, fund_path, tier1_path, tier2_path, summary_path]
    overwrite = bool(config.get("overwrite", False))
    overwrite_mode = str(config.get("overwrite_mode", "confirm"))
    actions = decide_batch_overwrite_action(
        out_targets,
        overwrite=overwrite,
        overwrite_mode=overwrite_mode,
        confirm_fn=confirm_fn,
        repo_root=paths["repo_root"],
    )
    if all(actions[p] == "retain" for p in out_targets):
        print(format_safe_aggregate_summary({
            "segment": "align-entries",
            "status": "retained_existing",
            "outputs_retained": len(out_targets),
            "requests_sent": 0,
        }))
        return 0

    # Fail-closed lock audit before reading ANY price file
    lock_audit = count_locked_test_files_on_disk(tw_fms_dir, av_us_dir, entity_master_rows)
    if lock_audit["locked_test_companies_touched"] > 0 or lock_audit["unknown_symbols_on_disk"] > 0:
        raise LockViolationError(
            f"Refused align-entries: disk audit detected locked_test={lock_audit['locked_test_companies_touched']} "
            f"({lock_audit['locked_symbols_detected']}), unknown={lock_audit['unknown_symbols_on_disk']} "
            f"({lock_audit['unknown_symbols_detected']})"
        )

    reused_syms = find_reused_primary_symbols(entity_master_rows)

    # Identify strictly train_company entities that have raw price files on disk
    train_by_tw_sym = {
        r["primary_symbol"].strip().upper(): r
        for r in entity_master_rows
        if r.get("jurisdiction_exchange") == "TW" and r.get("side") == "train_company"
    }
    train_by_us_sym = {
        r["primary_symbol"].strip().upper(): r
        for r in entity_master_rows
        if r.get("jurisdiction_exchange") == "US"
        and r.get("side") == "train_company"
        and ("US", r["primary_symbol"].strip().upper()) not in reused_syms
    }

    fetched_tw_syms = sorted({p.stem.split("_")[0].strip().upper() for p in tw_fms_dir.glob("*.json")}) if tw_fms_dir.is_dir() else []
    fetched_us_syms = sorted({p.name.replace("_monthly_adj.json", "").strip().upper() for p in av_us_dir.glob("*_monthly_adj.json")}) if av_us_dir.is_dir() else []

    fetched_entities = []
    for sym in fetched_tw_syms:
        if sym in train_by_tw_sym:
            fetched_entities.append(train_by_tw_sym[sym])
    for sym in fetched_us_syms:
        if sym in train_by_us_sym:
            fetched_entities.append(train_by_us_sym[sym])
    fetched_entities = canonical_sort_records(fetched_entities, ("entity_id",))
    if not fetched_entities:
        print("refused\tNo fetched training-side price files found under raw/stage3_prices/")
        return 2

    # 1. Load Stage 2 macro panel & G1-21 deflators
    macro_rows, macro_lookup, defl_ctx = build_stage2_macro_monthly_panel(
        paths["raw_dir"] / "stage2_measures",
        calendar_months,
        base_year=2025,
    )

    # 2. Load TWSE TWT49U ex-rights/splits (all OK files, preferring 2003_20030505 over legacy 2003 error file)
    twt_payloads = []
    if tw_twt_dir.is_dir():
        for p in sorted(tw_twt_dir.glob("twt49u_*.json")):
            try:
                doc = json.loads(p.read_text(encoding="utf-8"))
                if doc.get("stat") == "OK":
                    twt_payloads.append(doc)
            except Exception:
                continue
    twt_events_by_code = parse_twse_twt49u_events(twt_payloads)

    # 3. Stream historical SEC filer statuses (S-9) & SEC companyfacts ONLY for fetched US train entities
    target_ciks = {
        str(e["sec_cik"]).zfill(10): e["entity_id"]
        for e in fetched_entities
        if str(e.get("sec_cik") or "").strip().isdigit()
    }
    sec_sub_zip = paths["raw_dir"] / "sec_bulk" / "submissions.zip"
    sec_cf_zip = paths["raw_dir"] / "sec_bulk" / "companyfacts.zip"
    hist_filer_by_cik = extract_historical_sec_filer_statuses_from_zip(sec_sub_zip, list(target_ciks))

    sec_fund_rows_all = []
    fund_by_entity = {}
    asc842_fy_by_entity = {}
    if target_ciks and sec_cf_zip.is_file():
        with zipfile.ZipFile(sec_cf_zip) as zf:
            cf_avail = set(zf.namelist())
            for cik10, eid in sorted(target_ciks.items()):
                fname = f"CIK{cik10}.json"
                if fname not in cf_avail:
                    continue
                cf_doc = json.loads(zf.read(fname).decode("utf-8"))
                fye = hist_filer_by_cik.get(cik10, {}).get("fiscal_year_end_mmdd", "")
                frows, adopted_fy = parse_sec_companyfacts_for_entity(eid, cik10, cf_doc, fiscal_year_end_mmdd=fye)
                sec_fund_rows_all.extend(frows)
                fund_by_entity[eid] = sorted(frows, key=lambda r: (r["period_end"], r["form"]))
                asc842_fy_by_entity[eid] = adopted_fy

    # 4. Build canonical entries_monthly rows + Tier 1 + Tier 2 rows
    entries_out = []
    tier1_out = []
    tier2_out = []

    stats = {
        "train_companies_aligned": len(fetched_entities),
        "tw_companies_aligned": 0,
        "us_companies_aligned": 0,
        "locked_test_companies_aligned": 0,
        "entries_monthly_total": 0,
        "dropped_out_of_window_rows": 0,
        "us_split_events": 0,
        "tw_ex_events": 0,
        "intra_month_split_hl_flagged": 0,
        "twse_oct2008_flagged_rows": 0,
        "s9_filer_status_diff_2018": 0,
        "s9_filer_status_diff_2022": 0,
        "tier1_rows_total": 0,
        "tier1_observed_full_month": 0,
        "tier2_rows_total": 0,
        "tier2_observed_full_month": 0,
        "tier2_by_target_status": {},
        "tier1_by_target_status": {},
    }

    for ent in fetched_entities:
        if ent.get("side") != "train_company":
            raise LockViolationError(f"Non-train entity {ent.get('entity_id')} entered align-entries")
        eid = ent["entity_id"]
        jx = ent["jurisdiction_exchange"]
        sym = ent["primary_symbol"].strip()
        cik_raw = str(ent.get("sec_cik") or "").strip()
        cik10 = cik_raw.zfill(10) if cik_raw.isdigit() else ""
        home_iso2 = _map_home_economy_iso2(ent, hist_filer_by_cik.get(cik10))
        ipo = str(ent.get("ipo_date") or "").strip()
        delist = str(ent.get("delisting_date") or "").strip()
        delist_ym = delist[:7] if len(delist) >= 7 else ""

        if jx == "US":
            stats["us_companies_aligned"] += 1
            adj_p = av_us_dir / f"{sym}_monthly_adj.json"
            spl_p = av_us_dir / f"{sym}_splits.json"
            adj_doc = json.loads(adj_p.read_text(encoding="utf-8"))
            spl_doc = json.loads(spl_p.read_text(encoding="utf-8")) if spl_p.is_file() else {}
            raw_entries, meta = compute_split_only_adjusted_us_entries(
                adj_doc, spl_doc, ipo_date=ipo, delisting_date=delist, end_month_cap=WINDOW_END_MONTH
            )
            stats["dropped_out_of_window_rows"] += meta["dropped_out_of_window"]
            stats["us_split_events"] += meta["split_events_count"]
            source_id = "alpha_vantage"
            currency = "USD"
        else:
            stats["tw_companies_aligned"] += 1
            fms_payloads = [
                json.loads(p.read_text(encoding="utf-8"))
                for p in sorted(tw_fms_dir.glob(f"{sym}_*.json"))
            ]
            raw_entries, meta = compute_split_only_adjusted_tw_entries(
                fms_payloads, twt_events_by_code.get(sym, []), ipo_date=ipo, delisting_date=delist, end_month_cap=WINDOW_END_MONTH
            )
            stats["dropped_out_of_window_rows"] += meta["dropped_out_of_window"]
            stats["tw_ex_events"] += meta["split_events_count"]
            source_id = "twse_taiwan"
            currency = "TWD"

        # Historical S-9 cutoff-safe filer status
        snap_filer = str(ent.get("domestic_vs_foreign_filer") or "unknown").strip() or "unknown"
        if cik10 and cik10 in hist_filer_by_cik:
            fs18 = hist_filer_by_cik[cik10]["filer_status_2018_hist"]
            fs22 = hist_filer_by_cik[cik10]["filer_status_2022_hist"]
        else:
            fs18 = "unknown"
            fs22 = "unknown"
        diff18 = "yes" if (fs18 != "unknown" and fs18 != snap_filer) else "no"
        diff22 = "yes" if (fs22 != "unknown" and fs22 != snap_filer) else "no"
        if diff18 == "yes":
            stats["s9_filer_status_diff_2018"] += 1
        if diff22 == "yes":
            stats["s9_filer_status_diff_2022"] += 1

        ms18 = build_cutoff_safe_hist_model_stratum(ent, 2018, fs18)
        ms22 = build_cutoff_safe_hist_model_stratum(ent, 2022, fs22)
        adopted_fy = asc842_fy_by_entity.get(eid, "")
        ent_funds = fund_by_entity.get(eid, [])

        # Index entity's monthly rows for Tier 2 horizon lookup & split-invariant trailing-12m dividend yield
        ent_by_month = {}
        adj_div_by_month = {}
        prev_w = None
        prev_m = None
        prev_ym = None
        for er in raw_entries:
            ym = er["month"]
            adj_div_by_month[ym] = (er["dividend_amount"] / er["cum_split_factor_to_latest"]) if er["cum_split_factor_to_latest"] > 0 else 0.0
            # Trailing 12-month split-adjusted dividend yield ending at ym (requires >= 12 months history back to ym-11)
            ym_start_12 = add_months(ym, -11)
            if ym_start_12 in adj_div_by_month and er["adj_close"] and er["adj_close"] > 0.0:
                div_sum_12 = math.fsum(
                    adj_div_by_month.get(add_months(ym, -k), 0.0) for k in range(12)
                )
                ttm_div_yield = div_sum_12 / er["adj_close"]
            else:
                ttm_div_yield = None
            cal = cal_by_month.get(ym, {})
            tw_oct2008 = "yes" if (jx == "TW" and ym == "2008-10") else "no"
            if tw_oct2008 == "yes":
                stats["twse_oct2008_flagged_rows"] += 1
            if er["intra_month_split_hl_contaminated"] == "yes":
                stats["intra_month_split_hl_flagged"] += 1
            asc842_active = "yes" if (adopted_fy and int(ym[:4]) >= int(adopted_fy)) else ("no" if adopted_fy else "not_applicable")

            entry_row = {
                "entity_id": eid,
                "jurisdiction_exchange": jx,
                "home_economy_iso2": home_iso2,
                "primary_symbol": sym,
                "sec_cik": cik10,
                "side": ent["side"],
                "train_cv_fold": ent["train_cv_fold"],
                "sampling_stratum_id": ent["sampling_stratum_id"],
                "model_stratum_id_2018_hist": ms18,
                "model_stratum_id_2022_hist": ms22,
                "filer_status_2018_hist": fs18,
                "filer_status_2022_hist": fs22,
                "filer_status_diff_vs_2026_2018": diff18,
                "filer_status_diff_vs_2026_2022": diff22,
                "month": ym,
                "source_id": source_id,
                "currency": currency,
                "raw_open": _fmt_float(er["raw_open"], 6),
                "raw_high": _fmt_float(er["raw_high"], 6),
                "raw_low": _fmt_float(er["raw_low"], 6),
                "raw_close": _fmt_float(er["raw_close"], 6),
                "volume": _fmt_float(er["volume"], 2),
                "dividend_amount": _fmt_float(er["dividend_amount"], 6),
                "split_factor_in_month": _fmt_float(er["split_factor_in_month"], 8),
                "cum_split_factor_to_latest": _fmt_float(er["cum_split_factor_to_latest"], 8),
                "adj_open": _fmt_float(er["adj_open"], 6),
                "adj_high": _fmt_float(er["adj_high"], 6),
                "adj_low": _fmt_float(er["adj_low"], 6),
                "adj_close": _fmt_float(er["adj_close"], 6),
                "adj_anchor_prior_close": _fmt_float(er["adj_anchor_prior_close"], 6),
                "anchor_basis": er["anchor_basis"],
                "has_split_in_month": er["has_split_in_month"],
                "split_effective_date": er["split_effective_date"],
                "intra_month_split_hl_contaminated": er["intra_month_split_hl_contaminated"],
                "twse_combined_rights_cash_event": er["twse_combined_rights_cash_event"],
                "entry_hl_status": er["entry_hl_status"],
                "twse_price_limit_regime": cal.get("twse_price_limit_regime", "") if jx == "TW" else "not_applicable",
                "twse_oct2008_down_limit_3_5pct": tw_oct2008,
                "asc842_adopted_fy": adopted_fy,
                "asc842_active_in_month": asc842_active,
                "m1_reg_d_break_flag": cal.get("m1_reg_d_break_flag", ""),
            }
            entries_out.append(entry_row)
            stats["entries_monthly_total"] += 1

            # Tier 1 target status & (m, w)
            t1_y_hi = t1_y_lo = t1_m = t1_w = None
            if er["entry_hl_status"] == "intra_month_split_unadjusted_hl":
                t1_status = "target_intra_month_split_unadjusted_hl"
            elif er["entry_hl_status"] == "partial_month_ipo_or_delisting":
                t1_status = "target_partial_month_excluded"
            elif er["adj_anchor_prior_close"] is None:
                t1_status = "target_missing_prior_month_anchor"
            elif er["entry_hl_status"] == "ok_full_month":
                tgt = compute_midpoint_and_gap_target(er["adj_high"], er["adj_low"], er["adj_anchor_prior_close"])
                t1_y_hi, t1_y_lo, t1_m, t1_w = tgt["y_high"], tgt["y_low"], tgt["m_direction"], tgt["w_gap"]
                t1_status = "observed_full_month"
            else:
                t1_status = "target_invalid_price_envelope"

            lag1_w = prev_w if (prev_ym is not None and add_months(prev_ym, 1) == ym) else None
            lag1_m = prev_m if (prev_ym is not None and add_months(prev_ym, 1) == ym) else None

            ent_by_month[ym] = {
                "er": er,
                "cal": cal,
                "tw_oct2008": tw_oct2008,
                "asc842_active": asc842_active,
                "lag1_w": lag1_w,
                "lag1_m": lag1_m,
                "ttm_div_yield": ttm_div_yield,
            }
            if t1_status == "observed_full_month":
                prev_w, prev_m, prev_ym = t1_w, t1_m, ym
            else:
                prev_w, prev_m, prev_ym = None, None, ym

            # Tier 1 macro alignment (covering month `ym`)
            m_row = macro_lookup.get((home_iso2, ym))
            if m_row:
                m_ends = [
                    x
                    for x in (
                        ym,
                        m_row["bis_credit_period_end"],
                        m_row["bis_spp_period_end"],
                        m_row["us_corp_profits_period_end"],
                        m_row["imf_annual_period_end"],
                    )
                    if x
                ]
                max_m_end = max(m_ends) if m_ends else ym
                m_miss = ""
                m_mask_18 = "period_ends_after_cutoff" if (ym <= CUTOFF_2018 and max_m_end > CUTOFF_2018) else "no"
                m_mask_22 = "period_ends_after_cutoff" if (ym <= CUTOFF_2022 and max_m_end > CUTOFF_2022) else "no"
            else:
                max_m_end = ""
                m_miss = "source_unavailable"
                m_mask_18 = m_mask_22 = "no"

            # Tier 1 fundamental alignment (covering month `ym`)
            f_row = _select_latest_fundamental(ent_funds, ym, mode="tier1_covering")
            if f_row:
                f_end = f_row["period_end_month"]
                f_miss = ""
                f_mask_18 = "period_ends_after_cutoff" if (ym <= CUTOFF_2018 and f_end > CUTOFF_2018) else "no"
                f_mask_22 = "period_ends_after_cutoff" if (ym <= CUTOFF_2022 and f_end > CUTOFF_2022) else "no"
            else:
                f_end = ""
                f_miss = "not_reported" if jx == "US" else "twse_historical_fundamentals_unavailable"
                f_mask_18 = f_mask_22 = "no"

            # Split-invariant raw market cap (raw_unadjusted_close * shares_outstanding) + G1-21 2025 USD conversion
            raw_mcap = None
            real_mcap_2025 = None
            mcap_tier = ""
            mcap_flag = ""
            mcap_incalc = ""
            b2m = None
            if f_row and f_row["shares_outstanding"]:
                sh = float(f_row["shares_outstanding"])
                if sh > 0.0:
                    raw_mcap = er["raw_close"] * sh
                    # Deflate monetary amount to constant 2025 USD (tradable_financial_level -> fixed 2025 market FX)
                    defl_m = compute_tiered_real_2025_usd(
                        raw_mcap,
                        currency=currency,
                        month=ym,
                        target_quantity_class="tradable_financial_level",
                        local_cpi_monthly=defl_ctx["bis_cpi_by_iso2"].get(home_iso2, {}).get(ym),
                        local_cpi_base_2025=defl_ctx["bis_cpi_base_2025"].get(home_iso2),
                        imf_cpi_monthly_interp=defl_ctx["imf_cpi_monthly"].get(home_iso2, {}).get(ym),
                        imf_cpi_base_2025=defl_ctx["imf_cpi_base_2025"].get(home_iso2),
                        fixed_2025_fx_per_usd=defl_ctx["fixed_2025_fx"].get(home_iso2),
                        fixed_2025_ppp_per_usd=defl_ctx["fixed_2025_ppp"].get(home_iso2),
                        period_fx_per_usd=defl_ctx["bis_fx_by_iso2"].get(home_iso2, {}).get(ym),
                        us_deflator_monthly=defl_ctx["bis_cpi_by_iso2"].get("US", {}).get(ym),
                        us_deflator_base_2025=defl_ctx["us_cpi_base_2025"],
                    )
                    if defl_m["status_flag"] == "ok":
                        real_mcap_2025 = defl_m["value_2025_usd"]
                    else:
                        mcap_incalc = defl_m["deflation_method_flag"]
                    mcap_tier = defl_m["deflation_tier"]
                    mcap_flag = defl_m["deflation_method_flag"]
                    if f_row["equity"] and f_row["currency"] == currency:
                        eq_v = float(f_row["equity"])
                        if eq_v > 0.0 and raw_mcap > 0.0:
                            b2m = eq_v / raw_mcap
                        elif eq_v <= 0.0:
                            mcap_incalc = (mcap_incalc + ";" if mcap_incalc else "") + "negative_book_equity"
                else:
                    mcap_incalc = "zero_shares_outstanding"
            elif f_row:
                mcap_incalc = "missing_share_class_count"

            t1_rec = {
                "entity_id": eid,
                "jurisdiction_exchange": jx,
                "home_economy_iso2": home_iso2,
                "side": ent["side"],
                "train_cv_fold": ent["train_cv_fold"],
                "sampling_stratum_id": ent["sampling_stratum_id"],
                "model_stratum_id_2018_hist": ms18,
                "model_stratum_id_2022_hist": ms22,
                "month": ym,
                "cutoff_2018_role": cal.get("cutoff_2018_role", ""),
                "cutoff_2022_role": cal.get("cutoff_2022_role", ""),
                "closed_until_precovid_selection": cal.get("closed_until_precovid_selection", ""),
                "target_status": t1_status,
                "y_high": _fmt_float(t1_y_hi, 8),
                "y_low": _fmt_float(t1_y_lo, 8),
                "m_direction": _fmt_float(t1_m, 8),
                "w_gap": _fmt_float(t1_w, 8),
                "lag1_w_gap": _fmt_float(lag1_w, 8),
                "lag1_m_direction": _fmt_float(lag1_m, 8),
                "trailing_12m_div_yield": _fmt_float(ttm_div_yield, 6),
                "twse_price_limit_regime": cal.get("twse_price_limit_regime", "") if jx == "TW" else "not_applicable",
                "twse_oct2008_down_limit_3_5pct": tw_oct2008,
                "asc842_adopted_fy": adopted_fy,
                "asc842_active_in_month": asc842_active,
                "macro_input_period_end": max_m_end,
                "macro_missing_reason": m_miss,
                "macro_tier1_masked_2018": m_mask_18,
                "macro_tier1_masked_2022": m_mask_22,
                "cbpol_rate": m_row["cbpol_rate"] if m_row else "",
                "us_fedfunds_rate": m_row["us_fedfunds_rate"] if m_row else "",
                "us_10y_cmt_yield": m_row["us_10y_cmt_yield"] if m_row else "",
                "us_yield_curve_10y_3m": m_row["us_yield_curve_10y_3m"] if m_row else "",
                "ea_10y_yield": m_row["ea_10y_yield"] if m_row else "",
                "cpi_12m_pct_bis": m_row["cpi_12m_pct_bis"] if m_row else "",
                "us_pce_12m_pct": m_row["us_pce_12m_pct"] if m_row else "",
                "imf_cpi_annual_pct": m_row["imf_cpi_annual_pct"] if m_row else "",
                "bis_credit_priv_gdp_adj_a": m_row["bis_credit_priv_gdp_adj_a"] if m_row else "",
                "bis_credit_gap_adj_a": m_row["bis_credit_gap_adj_a"] if m_row else "",
                "bis_dsr_priv": m_row["bis_dsr_priv"] if m_row else "",
                "imf_gov_debt_gdp": m_row["imf_gov_debt_gdp"] if m_row else "",
                "imf_real_gdp_growth": m_row["imf_real_gdp_growth"] if m_row else "",
                "imf_current_account_gdp": m_row["imf_current_account_gdp"] if m_row else "",
                "us_rdpi_12m_pct": m_row["us_rdpi_12m_pct"] if m_row else "",
                "us_corp_profits_12m_pct": m_row["us_corp_profits_12m_pct"] if m_row else "",
                "us_unemp_rate": m_row["us_unemp_rate"] if m_row else "",
                "us_ip_12m_pct": m_row["us_ip_12m_pct"] if m_row else "",
                "us_m2_12m_pct": m_row["us_m2_12m_pct"] if m_row else "",
                "bis_real_eer_broad": m_row["bis_real_eer_broad"] if m_row else "",
                "bis_spp_yoy_pct": m_row["bis_spp_yoy_pct"] if m_row else "",
                "deflation_tier": m_row["deflation_tier"] if m_row else "missing",
                "deflation_method_flag": m_row["deflation_method_flag"] if m_row else "missing",
                "fund_input_period_start": f_row["period_start"][:7] if f_row else "",
                "fund_input_period_end": f_end,
                "fund_form": f_row["form"] if f_row else "",
                "fund_missing_reason": f_miss,
                "fund_tier1_masked_2018": f_mask_18,
                "fund_tier1_masked_2022": f_mask_22,
                "raw_unadj_mcap_local": _fmt_float(raw_mcap, 2),
                "real_2025_usd_mcap_fx": _fmt_float(real_mcap_2025, 2),
                "mcap_deflation_tier": mcap_tier,
                "mcap_deflation_method_flag": mcap_flag,
                "mcap_incalculable_reason": mcap_incalc,
                "book_to_market": _fmt_float(b2m, 6),
                "operating_margin": f_row["operating_margin"] if f_row else "",
                "roa": f_row["roa"] if f_row else "",
                "debt_to_assets": f_row["debt_to_assets"] if f_row else "",
                "debt_ex_op_lease_to_assets_ex_rou": f_row["debt_ex_op_lease_to_assets_ex_rou"] if f_row else "",
                "capex_to_assets": f_row["capex_to_assets"] if f_row else "",
                "fund_incalculable_reason": f_row["incalculable_reason"] if f_row else "",
            }
            tier1_out.append(t1_rec)
            stats["tier1_rows_total"] += 1
            if t1_status == "observed_full_month":
                stats["tier1_observed_full_month"] += 1
            stats["tier1_by_target_status"][t1_status] = stats["tier1_by_target_status"].get(t1_status, 0) + 1

        # Tier 2 buy-sell horizon alignment (Option B: input_period_end <= buy_month t)
        for buy_ym in sorted(ent_by_month):
            buy_ctx = ent_by_month[buy_ym]
            buy_er = buy_ctx["er"]
            buy_anchor = buy_er["adj_close"]
            # Strictly Option B macro & fundamental inputs (period_end <= buy_ym)
            m_opt_b, m_b_end = _select_macro_row_option_b(macro_lookup, home_iso2, buy_ym)
            m_b_miss = "" if m_opt_b else "source_unavailable"
            f_opt_b = _select_latest_fundamental(ent_funds, buy_ym, mode="tier2_option_b")
            f_b_miss = "" if f_opt_b else ("not_reported" if jx == "US" else "twse_historical_fundamentals_unavailable")

            # Buy-month raw market cap & book-to-market strictly from <= buy_ym
            b_real_mcap = None
            b_mcap_incalc = ""
            b_b2m = None
            if f_opt_b and f_opt_b["shares_outstanding"]:
                sh = float(f_opt_b["shares_outstanding"])
                if sh > 0.0:
                    raw_mc = buy_er["raw_close"] * sh
                    dm = compute_tiered_real_2025_usd(
                        raw_mc,
                        currency=currency,
                        month=buy_ym,
                        target_quantity_class="tradable_financial_level",
                        local_cpi_monthly=defl_ctx["bis_cpi_by_iso2"].get(home_iso2, {}).get(buy_ym),
                        local_cpi_base_2025=defl_ctx["bis_cpi_base_2025"].get(home_iso2),
                        imf_cpi_monthly_interp=defl_ctx["imf_cpi_monthly"].get(home_iso2, {}).get(buy_ym),
                        imf_cpi_base_2025=defl_ctx["imf_cpi_base_2025"].get(home_iso2),
                        fixed_2025_fx_per_usd=defl_ctx["fixed_2025_fx"].get(home_iso2),
                        fixed_2025_ppp_per_usd=defl_ctx["fixed_2025_ppp"].get(home_iso2),
                        period_fx_per_usd=defl_ctx["bis_fx_by_iso2"].get(home_iso2, {}).get(buy_ym),
                        us_deflator_monthly=defl_ctx["bis_cpi_by_iso2"].get("US", {}).get(buy_ym),
                        us_deflator_base_2025=defl_ctx["us_cpi_base_2025"],
                    )
                    if dm["status_flag"] == "ok":
                        b_real_mcap = dm["value_2025_usd"]
                    else:
                        b_mcap_incalc = dm["deflation_method_flag"]
                    if f_opt_b["equity"] and f_opt_b["currency"] == currency:
                        eq_v = float(f_opt_b["equity"])
                        if eq_v > 0.0 and raw_mc > 0.0:
                            b_b2m = eq_v / raw_mc
                        elif eq_v <= 0.0:
                            b_mcap_incalc = (b_mcap_incalc + ";" if b_mcap_incalc else "") + "negative_book_equity"
                else:
                    b_mcap_incalc = "zero_shares_outstanding"
            elif f_opt_b:
                b_mcap_incalc = "missing_share_class_count"

            for h in TIER2_HORIZONS_LOCKED:
                sell_ym = add_months(buy_ym, h)
                role18 = _classify_cutoff_pair_role(buy_ym, sell_ym, h, CUTOFF_2018)
                role22 = _classify_cutoff_pair_role(buy_ym, sell_ym, h, CUTOFF_2022)
                t2_y_hi = t2_y_lo = t2_m = t2_w = None
                sell_oct2008 = "yes" if (jx == "TW" and sell_ym == "2008-10") else "no"

                if sell_ym > WINDOW_END_MONTH:
                    t2_status = "target_sell_month_beyond_window"
                elif delist_ym and sell_ym > delist_ym:
                    t2_status = "target_delisted_during_hold"
                elif sell_ym not in ent_by_month:
                    t2_status = "target_delisted_during_hold" if (ent.get("active_or_delisted") == "delisted" and sell_ym > max(ent_by_month)) else "target_price_source_unavailable"
                else:
                    sell_er = ent_by_month[sell_ym]["er"]
                    if sell_er["entry_hl_status"] == "intra_month_split_unadjusted_hl":
                        t2_status = "target_intra_month_split_unadjusted_hl"
                    elif sell_er["entry_hl_status"] == "partial_month_ipo_or_delisting":
                        t2_status = "target_partial_month_excluded"
                    elif sell_er["entry_hl_status"] == "ok_full_month":
                        tgt2 = compute_midpoint_and_gap_target(sell_er["adj_high"], sell_er["adj_low"], buy_anchor)
                        t2_y_hi, t2_y_lo, t2_m, t2_w = tgt2["y_high"], tgt2["y_low"], tgt2["m_direction"], tgt2["w_gap"]
                        t2_status = "observed_full_month"
                    else:
                        t2_status = "target_invalid_price_envelope"

                tier2_out.append({
                    "entity_id": eid,
                    "jurisdiction_exchange": jx,
                    "home_economy_iso2": home_iso2,
                    "side": ent["side"],
                    "train_cv_fold": ent["train_cv_fold"],
                    "sampling_stratum_id": ent["sampling_stratum_id"],
                    "model_stratum_id_2018_hist": ms18,
                    "model_stratum_id_2022_hist": ms22,
                    "buy_month": buy_ym,
                    "horizon_months": str(h),
                    "sell_month": sell_ym,
                    "cutoff_2018_pair_role": role18,
                    "cutoff_2022_pair_role": role22,
                    "target_status": t2_status,
                    "y_high": _fmt_float(t2_y_hi, 8),
                    "y_low": _fmt_float(t2_y_lo, 8),
                    "m_direction": _fmt_float(t2_m, 8),
                    "w_gap": _fmt_float(t2_w, 8),
                    "lag1_w_gap": _fmt_float(buy_ctx["lag1_w"], 8),
                    "lag1_m_direction": _fmt_float(buy_ctx["lag1_m"], 8),
                    "trailing_12m_div_yield": _fmt_float(buy_ctx["ttm_div_yield"], 6),
                    "twse_price_limit_regime_buy": buy_ctx["cal"].get("twse_price_limit_regime", "") if jx == "TW" else "not_applicable",
                    "twse_oct2008_down_limit_3_5pct_sell": sell_oct2008,
                    "asc842_active_at_buy": buy_ctx["asc842_active"],
                    "macro_input_period_end": m_b_end,
                    "macro_missing_reason": m_b_miss,
                    "cbpol_rate": m_opt_b["cbpol_rate"] if m_opt_b else "",
                    "us_fedfunds_rate": m_opt_b["us_fedfunds_rate"] if m_opt_b else "",
                    "us_10y_cmt_yield": m_opt_b["us_10y_cmt_yield"] if m_opt_b else "",
                    "us_yield_curve_10y_3m": m_opt_b["us_yield_curve_10y_3m"] if m_opt_b else "",
                    "ea_10y_yield": m_opt_b["ea_10y_yield"] if m_opt_b else "",
                    "cpi_12m_pct_bis": m_opt_b["cpi_12m_pct_bis"] if m_opt_b else "",
                    "us_pce_12m_pct": m_opt_b["us_pce_12m_pct"] if m_opt_b else "",
                    "imf_cpi_annual_pct": m_opt_b["imf_cpi_annual_pct"] if m_opt_b else "",
                    "bis_credit_priv_gdp_adj_a": m_opt_b["bis_credit_priv_gdp_adj_a"] if m_opt_b else "",
                    "bis_credit_gap_adj_a": m_opt_b["bis_credit_gap_adj_a"] if m_opt_b else "",
                    "bis_dsr_priv": m_opt_b["bis_dsr_priv"] if m_opt_b else "",
                    "imf_gov_debt_gdp": m_opt_b["imf_gov_debt_gdp"] if m_opt_b else "",
                    "imf_real_gdp_growth": m_opt_b["imf_real_gdp_growth"] if m_opt_b else "",
                    "imf_current_account_gdp": m_opt_b["imf_current_account_gdp"] if m_opt_b else "",
                    "us_rdpi_12m_pct": m_opt_b["us_rdpi_12m_pct"] if m_opt_b else "",
                    "us_corp_profits_12m_pct": m_opt_b["us_corp_profits_12m_pct"] if m_opt_b else "",
                    "us_unemp_rate": m_opt_b["us_unemp_rate"] if m_opt_b else "",
                    "us_ip_12m_pct": m_opt_b["us_ip_12m_pct"] if m_opt_b else "",
                    "us_m2_12m_pct": m_opt_b["us_m2_12m_pct"] if m_opt_b else "",
                    "bis_real_eer_broad": m_opt_b["bis_real_eer_broad"] if m_opt_b else "",
                    "bis_spp_yoy_pct": m_opt_b["bis_spp_yoy_pct"] if m_opt_b else "",
                    "deflation_tier": m_opt_b["deflation_tier"] if m_opt_b else "missing",
                    "deflation_method_flag": m_opt_b["deflation_method_flag"] if m_opt_b else "missing",
                    "fund_input_period_end": f_opt_b["period_end_month"] if f_opt_b else "",
                    "fund_missing_reason": f_b_miss,
                    "real_2025_usd_mcap_fx": _fmt_float(b_real_mcap, 2),
                    "mcap_incalculable_reason": b_mcap_incalc,
                    "book_to_market": _fmt_float(b_b2m, 6),
                    "operating_margin": f_opt_b["operating_margin"] if f_opt_b else "",
                    "roa": f_opt_b["roa"] if f_opt_b else "",
                    "debt_to_assets": f_opt_b["debt_to_assets"] if f_opt_b else "",
                    "debt_ex_op_lease_to_assets_ex_rou": f_opt_b["debt_ex_op_lease_to_assets_ex_rou"] if f_opt_b else "",
                    "capex_to_assets": f_opt_b["capex_to_assets"] if f_opt_b else "",
                    "fund_incalculable_reason": f_opt_b["incalculable_reason"] if f_opt_b else "",
                })
                stats["tier2_rows_total"] += 1
                if t2_status == "observed_full_month":
                    stats["tier2_observed_full_month"] += 1
                stats["tier2_by_target_status"][t2_status] = stats["tier2_by_target_status"].get(t2_status, 0) + 1

    # Write canonical outputs (git-ignored under processed/)
    _write_tsv(entries_path, ENTRIES_MONTHLY_COLUMNS, entries_out)
    _write_tsv(macro_path, MACRO_PANEL_COLUMNS, macro_rows)
    _write_tsv(fund_path, SEC_FUNDAMENTALS_COLUMNS, sec_fund_rows_all)
    _write_tsv(tier1_path, ALIGNED_TIER1_COLUMNS, tier1_out)
    _write_tsv(tier2_path, ALIGNED_TIER2_COLUMNS, tier2_out)
    summary_path.write_text(json.dumps(stats, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    today = datetime.datetime.now().astimezone().strftime("%Y-%m-%d")
    for did, pth, nrows, kcls, note in (
        ("entries_monthly_train", entries_path, len(entries_out), "keep-private", "Split-only adjusted monthly price entries for fetched training companies (zero locked test; <=2026-11)"),
        ("macro_monthly_panel", macro_path, len(macro_rows), "keep", "Home-economy macro panel with M2-only, BIS TC_ADJUST=A credit, and G1-21 3-tier deflation flags"),
        ("sec_fundamentals_train", fund_path, len(sec_fund_rows_all), "keep", "Streamed SEC XBRL fundamentals with ASC 606 tag tracking and ASC 842 adoption/lease-stripped ratios"),
        ("aligned_tier1_train", tier1_path, len(tier1_out), "keep-private", "Canonical Tier 1 same-month aligned training table (zero imputation, cutoff mask flags)"),
        ("aligned_tier2_train", tier2_path, len(tier2_out), "keep-private", "Canonical Tier 2 buy-sell (h in 1,12,36,60) Option B aligned training table (zero imputation)"),
    ):
        append_dataset_index_row(
            paths["dataset_index"],
            {
                "dataset_id": did,
                "stage": "Stage 3 (align-entries)",
                "relative_path": str(pth.relative_to(paths["repo_root"])),
                "row_count": str(nrows),
                "sha256": sha256_file(pth),
                "fetch_date": today,
                "keeping_class": kcls,
                "notes": note,
            },
        )

    master_seed = str(config.get("decisions", {}).get("G1-05_locked_split", {}).get("master_seed") or config.get("seed", "20261211"))
    g1_param_path = paths["pipeline_dir"] / "gate1_parameters_v1.json"
    rec = build_run_record_dict(
        segment="align-entries",
        argv=argv,
        seed_text=master_seed,
        repo_root=paths["repo_root"],
        input_paths=(entity_master_path, calendar_master_path),
        output_paths=(entries_path, macro_path, fund_path, tier1_path, tier2_path, summary_path),
        parameters_file=g1_param_path if g1_param_path.is_file() else None,
        summary=stats,
    )
    write_run_record(paths["run_records_dir"] / "align-entries_run_record.json", rec)

    safe_out = {
        "segment": "align-entries",
        "status": "ok",
        "train_companies_aligned": stats["train_companies_aligned"],
        "tw_companies_aligned": stats["tw_companies_aligned"],
        "us_companies_aligned": stats["us_companies_aligned"],
        "locked_test_companies_aligned": stats["locked_test_companies_aligned"],
        "entries_monthly_total": stats["entries_monthly_total"],
        "dropped_out_of_window_rows": stats["dropped_out_of_window_rows"],
        "intra_month_split_hl_flagged": stats["intra_month_split_hl_flagged"],
        "s9_filer_status_diff_2018": stats["s9_filer_status_diff_2018"],
        "s9_filer_status_diff_2022": stats["s9_filer_status_diff_2022"],
        "sec_fundamental_rows": len(sec_fund_rows_all),
        "macro_panel_rows": len(macro_rows),
        "tier1_rows_total": stats["tier1_rows_total"],
        "tier1_observed_full_month": stats["tier1_observed_full_month"],
        "tier2_rows_total": stats["tier2_rows_total"],
        "tier2_observed_full_month": stats["tier2_observed_full_month"],
        "requests_sent": 0,
    }
    print(format_safe_aggregate_summary(safe_out))
    return 0
