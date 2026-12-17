"""Stage 4 (`draw-samples --stage stage4` and `scale-up-fetch`) execution: freezes the deterministic stratified locked-test sample manifest (zero test values read), fetches free primary Fed Board DDP zips, Taiwan CBC macro, fixed OECD SDMX, IMF/PCPS, Treasury/ECB/FHFA, 5 verified public academic datasets, full-market TWSE historical `MI_INDEX` closes (`2004-02..2026-11`) and `BWIBBU_d` valuations (`2005-09..2026-11`), and wider TWSE `FMSRFK` training-side price histories strictly inside a hard wall-clock budget (< 1 hour) and daily Alpha Vantage cap (zero Stage 5 steps, zero paid sources, zero distanced `hf_data_library` requests, zero individual prices printed).

Written on 2026-12-14 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Sections 0.2, 4 (Stage 4), 5.3, 12, 13.2, 13.3, 20.3, and Gate 2 Option A Student Authorization (Log Entries 197, 201, 202, 203).
"""
import calendar
import csv
import datetime
import json
import math
import sys
import time
import urllib.parse
from pathlib import Path

from core.fetch_guard import (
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
    redact_url_secrets,
)
from core.locks import (
    WINDOW_END_MONTH,
    LockViolationError,
    append_opening_ledger_row,
    assert_not_frozen_overwrite,
)
from core.registry import check_daily_request_limit_available, check_data_fetch_allowed, load_source_registry
from core.run_record import build_run_record_dict, sha256_file, write_error_run_record, write_run_record
from core.streams import canonical_sort_records, make_named_rng
from core.units import format_safe_aggregate_summary
from stages.stage3_lock_and_fetch import (
    AV_DAILY_SAFE_CAP,
    _extract_row_symbols,
    _print_av_quota_window_dry_run_lines,
    count_locked_test_files_on_disk,
    detect_us_splits_needed_from_monthly_adjusted,
    find_cross_side_symbol_collisions,
    find_reused_primary_symbols,
    resolve_adaptive_splits_from_monthly_file,
    run_fetch_batch_1,
)

STAGE4_MAX_BYTES = 45_000_000
DEFAULT_MAX_RUNTIME_SECONDS = 2_880  # 48 minutes hard ceiling (strictly under student's 60-minute limit)
MI_INDEX_START_MONTH = "2004-02"
BWIBBU_START_MONTH = "2005-09"

# Fast primary government, central-bank, multilateral, and verified public academic datasets (~1-2 min total)
STAGE4_OPEN_MACRO_SPECS = (
    # --- 1. Federal Reserve Board Direct DDP Full Releases & Yield Curves (Closeness Rank 1, Public Domain) ---
    {
        "fetch_id": "fed_ddp_g17_zip",
        "source_id": "fed_board_ddp",
        "family": "output_labour",
        "url": "https://www.federalreserve.gov/datadownload/Output.aspx?rel=G17&filetype=zip",
        "rel_subpath": "stage4_macro/fed_ddp_G17.zip",
        "description": "Fed Board direct G.17 Industrial Production & Capacity Utilization full DDP zip (fixes 0-byte Stage 2 file)",
    },
    {
        "fetch_id": "fed_ddp_sloos_zip",
        "source_id": "fed_board_ddp",
        "family": "credit_spreads",
        "url": "https://www.federalreserve.gov/datadownload/Output.aspx?rel=SLOOS&filetype=zip",
        "rel_subpath": "stage4_macro/fed_ddp_SLOOS.zip",
        "description": "Fed Board direct Senior Loan Officer Opinion Survey (bank lending standards, quarterly)",
    },
    {
        "fetch_id": "fed_ddp_chgdel_zip",
        "source_id": "fed_board_ddp",
        "family": "credit_spreads",
        "url": "https://www.federalreserve.gov/datadownload/Output.aspx?rel=CHGDEL&filetype=zip",
        "rel_subpath": "stage4_macro/fed_ddp_CHGDEL.zip",
        "description": "Fed Board direct Commercial Bank Charge-Off and Delinquency Rates (quarterly)",
    },
    {
        "fetch_id": "fed_ddp_dsr_zip",
        "source_id": "fed_board_ddp",
        "family": "private_household_credit",
        "url": "https://www.federalreserve.gov/datadownload/Output.aspx?rel=DSR&filetype=zip",
        "rel_subpath": "stage4_macro/fed_ddp_DSR.zip",
        "description": "Fed Board direct Household Debt Service & Financial Obligations Ratios (quarterly)",
    },
    {
        "fetch_id": "fed_ddp_h8_zip",
        "source_id": "fed_board_ddp",
        "family": "private_household_credit",
        "url": "https://www.federalreserve.gov/datadownload/Output.aspx?rel=H8&filetype=zip",
        "rel_subpath": "stage4_macro/fed_ddp_H8.zip",
        "description": "Fed Board direct H.8 Assets & Liabilities of Commercial Banks (C&I loans, bank credit)",
    },
    {
        "fetch_id": "fed_ddp_g19_zip",
        "source_id": "fed_board_ddp",
        "family": "private_household_credit",
        "url": "https://www.federalreserve.gov/datadownload/Output.aspx?rel=G19&filetype=zip",
        "rel_subpath": "stage4_macro/fed_ddp_G19.zip",
        "description": "Fed Board direct G.19 Consumer Credit Outstanding & Terms (monthly)",
    },
    {
        "fetch_id": "fed_ddp_h15_zip",
        "source_id": "fed_board_ddp",
        "family": "credit_spreads",
        "url": "https://www.federalreserve.gov/datadownload/Output.aspx?rel=H15&filetype=zip",
        "rel_subpath": "stage4_macro/fed_ddp_H15.zip",
        "description": "Fed Board direct H.15 Selected Interest Rates full DDP zip (Bank Prime, CP, Treasuries, Fed Funds)",
    },
    {
        "fetch_id": "fed_ddp_h41_zip",
        "source_id": "fed_board_ddp",
        "family": "housing_trade_money_fx",
        "url": "https://www.federalreserve.gov/datadownload/Output.aspx?rel=H41&filetype=zip",
        "rel_subpath": "stage4_macro/fed_ddp_H41.zip",
        "description": "Fed Board direct H.4.1 Factors Affecting Reserve Balances (Fed total assets)",
    },
    {
        "fetch_id": "fed_feds_2008_05_tips",
        "source_id": "fed_board_ddp",
        "family": "inflation",
        "url": "https://www.federalreserve.gov/data/yield-curve-tables/feds200805.csv",
        "rel_subpath": "stage4_macro/fed_feds200805_tips_breakeven.csv",
        "description": "Fed Board TIPS real yields and breakeven inflation expectations CSV (public domain)",
    },
    # --- 2. Central Bank of the Republic of China (Taiwan) Direct OGDL v1.0 Monthly Macro (Closeness Rank 1) ---
    {
        "fetch_id": "cbc_EF01M01en",
        "source_id": "cbc_taiwan",
        "family": "housing_trade_money_fx",
        "url": "https://cpx.cbc.gov.tw/API/DataAPI/Get?FileName=EF01M01en",
        "rel_subpath": "stage4_macro/cbc_EF01M01en.json",
        "description": "Taiwan CBC 1.Key Financial Indicators, Amount (monthly, OGDL v1.0)",
    },
    {
        "fetch_id": "cbc_EF03M01en",
        "source_id": "cbc_taiwan",
        "family": "private_household_credit",
        "url": "https://cpx.cbc.gov.tw/API/DataAPI/Get?FileName=EF03M01en",
        "rel_subpath": "stage4_macro/cbc_EF03M01en.json",
        "description": "Taiwan CBC Key Financial Indicators Continued 1 — loans & deposits (monthly, OGDL v1.0)",
    },
    {
        "fetch_id": "cbc_EF15M01en",
        "source_id": "cbc_taiwan",
        "family": "housing_trade_money_fx",
        "url": "https://cpx.cbc.gov.tw/API/DataAPI/Get?FileName=EF15M01en",
        "rel_subpath": "stage4_macro/cbc_EF15M01en.json",
        "description": "Taiwan CBC 5.Monetary Aggregates M1A/M1B/M2 monthly averages (OGDL v1.0)",
    },
    {
        "fetch_id": "cbc_EG41M01en",
        "source_id": "cbc_taiwan",
        "family": "credit_spreads",
        "url": "https://cpx.cbc.gov.tw/API/DataAPI/Get?FileName=EG41M01en",
        "rel_subpath": "stage4_macro/cbc_EG41M01en.json",
        "description": "Taiwan CBC 29.Interest Rates -F.Money Market Interest Rates CP/T-Bill (monthly, OGDL v1.0)",
    },
    {
        "fetch_id": "cbc_EG43M01en",
        "source_id": "cbc_taiwan",
        "family": "long_rates_yield_curve",
        "url": "https://cpx.cbc.gov.tw/API/DataAPI/Get?FileName=EG43M01en",
        "rel_subpath": "stage4_macro/cbc_EG43M01en.json",
        "description": "Taiwan CBC 29.Interest Rates -G.Capital Market / 10Y Taiwan Gov Bond Yields (monthly, OGDL v1.0)",
    },
    # --- 3. Direct OECD SDMX Fixed Key (Closeness Rank 1) ---
    {
        "fetch_id": "oecd_stes_cli_fixed",
        "source_id": "oecd_sdmx",
        "family": "output_labour",
        "url": "https://sdmx.oecd.org/public/rest/data/OECD.SDD.STES,DSD_STES@DF_CLI,4.1/USA+CAN+JPN+GBR+KOR+DEU+EA20+AUS+CHE+CHN+MEX+BRA+IND+ZAF+ISR.M.LI...AA...H?format=csvfile",
        "rel_subpath": "stage4_macro/oecd_stes_cli_multi.csv",
        "description": "OECD direct SDMX Composite Leading Indicators (fixed 9-dim key, EA20 requested for future XM updates; note OECD DSD_STES@DF_CLI,4.1 currently publishes zero MEASURE=LI rows for EA19/EA20/CHE/ISR, leaving XM/CH/IL honestly null without G4E or BCICP substitution)",
    },
    # --- 4. IMF DataMapper v1 (TWN + USA Verified Live) & IMF/PCPS Global Monthly Commodities ---
    {
        "fetch_id": "imf_weo_LUR",
        "source_id": "imf_sdmx",
        "family": "output_labour",
        "url": "https://www.imf.org/external/datamapper/api/v1/LUR",
        "rel_subpath": "stage2_measures/imf_weo_LUR.json",
        "description": "IMF WEO Unemployment Rate (122 economies incl. TWN & USA 1980-2031; non-LLM statistical use)",
    },
    {
        "fetch_id": "imf_weo_NGDPDPC",
        "source_id": "imf_sdmx",
        "family": "income_consumption_profits",
        "url": "https://www.imf.org/external/datamapper/api/v1/NGDPDPC",
        "rel_subpath": "stage2_measures/imf_weo_NGDPDPC.json",
        "description": "IMF WEO Nominal GDP per Capita USD (229 economies incl. TWN & USA 1980-2031; non-LLM)",
    },
    {
        "fetch_id": "imf_weo_PPPPC",
        "source_id": "imf_sdmx",
        "family": "income_consumption_profits",
        "url": "https://www.imf.org/external/datamapper/api/v1/PPPPC",
        "rel_subpath": "stage2_measures/imf_weo_PPPPC.json",
        "description": "IMF WEO GDP per Capita PPP (228 economies incl. TWN & USA 1980-2031; non-LLM)",
    },
    {
        "fetch_id": "imf_weo_GGR_G01_GDP_PT",
        "source_id": "imf_sdmx",
        "family": "gov_debt_to_gdp",
        "url": "https://www.imf.org/external/datamapper/api/v1/GGR_G01_GDP_PT",
        "rel_subpath": "stage2_measures/imf_weo_GGR_G01_GDP_PT.json",
        "description": "IMF General Government Revenue % GDP (213 economies incl. TWN 1990-2031 & USA 2001-2031; non-LLM)",
    },
    {
        "fetch_id": "imf_weo_GGXCNL_NGDP",
        "source_id": "imf_sdmx",
        "family": "gov_debt_to_gdp",
        "url": "https://www.imf.org/external/datamapper/api/v1/GGXCNL_NGDP",
        "rel_subpath": "stage2_measures/imf_weo_GGXCNL_NGDP.json",
        "description": "IMF General Government Net Lending/Borrowing % GDP (229 economies incl. TWN & USA; non-LLM)",
    },
    {
        "fetch_id": "imf_Privatedebt_all",
        "source_id": "imf_sdmx",
        "family": "private_household_credit",
        "url": "https://www.imf.org/external/datamapper/api/v1/Privatedebt_all",
        "rel_subpath": "stage2_measures/imf_Privatedebt_all.json",
        "description": "IMF Global Debt Database Private Debt All Instruments % GDP (USA 1950-2024; non-LLM)",
    },
    {
        "fetch_id": "imf_HH_ALL",
        "source_id": "imf_sdmx",
        "family": "private_household_credit",
        "url": "https://www.imf.org/external/datamapper/api/v1/HH_ALL",
        "rel_subpath": "stage2_measures/imf_HH_ALL.json",
        "description": "IMF Global Debt Database Household Debt All Instruments % GDP (USA 1950-2024; non-LLM)",
    },
    {
        "fetch_id": "imf_NFC_ALL",
        "source_id": "imf_sdmx",
        "family": "private_household_credit",
        "url": "https://www.imf.org/external/datamapper/api/v1/NFC_ALL",
        "rel_subpath": "stage2_measures/imf_NFC_ALL.json",
        "description": "IMF Global Debt Database Nonfinancial Corporate Debt % GDP (USA 1950-2024; non-LLM)",
    },
    {
        "fetch_id": "dbnomics_imf_pcps_all",
        "source_id": "dbnomics",
        "origin_source_id": "imf_sdmx",
        "family": "inflation",
        "url": "https://api.db.nomics.world/v22/series/IMF/PCPS/M.W00.PALLFNF.IX?observations=1",
        "rel_subpath": "stage4_macro/dbnomics_imf_pcps_all.json",
        "description": "IMF PCPS Monthly All-Commodities Price Index via DBnomics IMF mirror (non-LLM)",
    },
    {
        "fetch_id": "dbnomics_imf_pcps_energy",
        "source_id": "dbnomics",
        "origin_source_id": "imf_sdmx",
        "family": "inflation",
        "url": "https://api.db.nomics.world/v22/series/IMF/PCPS/M.W00.PNRG.IX?observations=1",
        "rel_subpath": "stage4_macro/dbnomics_imf_pcps_energy.json",
        "description": "IMF PCPS Monthly Energy Price Index via DBnomics IMF mirror (non-LLM)",
    },
    {
        "fetch_id": "dbnomics_imf_pcps_metals",
        "source_id": "dbnomics",
        "origin_source_id": "imf_sdmx",
        "family": "inflation",
        "url": "https://api.db.nomics.world/v22/series/IMF/PCPS/M.W00.PMETA.IX?observations=1",
        "rel_subpath": "stage4_macro/dbnomics_imf_pcps_metals.json",
        "description": "IMF PCPS Monthly Industrial Metals Price Index via DBnomics IMF mirror (non-LLM)",
    },
    # --- 5. U.S. Treasury Fiscal Data, ECB CISS, and Open US BLS via DBnomics ---
    {
        "fetch_id": "treasury_mts_table_1",
        "source_id": "us_treasury",
        "family": "gov_debt_to_gdp",
        "url": "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/mts/mts_table_1?page%5Bsize%5D=10000",
        "rel_subpath": "stage4_macro/treasury_mts_table_1.json",
        "description": "U.S. Treasury Monthly Treasury Statement Table 1 (monthly federal receipts, outlays, deficit)",
    },
    {
        "fetch_id": "treasury_avg_interest_rates",
        "source_id": "us_treasury",
        "family": "long_rates_yield_curve",
        "url": "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v2/accounting/od/avg_interest_rates?page%5Bsize%5D=10000",
        "rel_subpath": "stage4_macro/treasury_avg_interest_rates.json",
        "description": "U.S. Treasury Monthly Average Interest Rates on Marketable Treasury Securities",
    },
    {
        "fetch_id": "ecb_ciss_daily",
        "source_id": "ecb_sdmx",
        "family": "credit_spreads",
        "url": "https://data-api.ecb.europa.eu/service/data/CISS/D.U2.Z0Z.4F.EC.SS_CIN.IDX?format=csvdata",
        "rel_subpath": "stage4_macro/ecb_ciss_daily.csv",
        "description": "ECB Composite Indicator of Systemic Stress (Euro Area financial stress, daily -> monthly avg)",
    },
    {
        "fetch_id": "dbnomics_bls_payrolls",
        "source_id": "dbnomics",
        "origin_source_id": "bls",
        "family": "output_labour",
        "url": "https://api.db.nomics.world/v22/series/BLS/ce/CES0000000001?observations=1",
        "rel_subpath": "stage4_macro/dbnomics_bls_payrolls.json",
        "description": "BLS Total Nonfarm Payrolls SA (public domain, monthly full span via DBnomics)",
    },
    {
        "fetch_id": "dbnomics_bls_core_cpi",
        "source_id": "dbnomics",
        "origin_source_id": "bls",
        "family": "inflation",
        "url": "https://api.db.nomics.world/v22/series/BLS/cu/CUSR0000SA0L1E?observations=1",
        "rel_subpath": "stage4_macro/dbnomics_bls_core_cpi.json",
        "description": "BLS Core CPI-U Less Food & Energy SA (public domain, monthly full span via DBnomics)",
    },
    # --- 6. Verified Public Academic Open Datasets (Authorized Entries 201 & 203; Terms Archived terms_round5/) ---
    {
        "fetch_id": "epu_us_xlsx",
        "source_id": "epu_bbd",
        "family": "macro_uncertainty",
        "url": "https://www.policyuncertainty.com/media/US_Policy_Uncertainty_Data.xlsx",
        "rel_subpath": "stage4_academic/epu_us_monthly.xlsx",
        "description": "Baker-Bloom-Davis U.S. Monthly Economic Policy Uncertainty Index (CC BY 4.0)",
    },
    {
        "fetch_id": "epu_global_xlsx",
        "source_id": "epu_bbd",
        "family": "macro_uncertainty",
        "url": "https://www.policyuncertainty.com/media/Global_Policy_Uncertainty_Data.xlsx",
        "rel_subpath": "stage4_academic/epu_global_monthly.xlsx",
        "description": "Baker-Bloom-Davis Global Monthly Economic Policy Uncertainty Index (CC BY 4.0)",
    },
    {
        "fetch_id": "gpr_iacoviello_xls",
        "source_id": "gpr_ci",
        "family": "macro_uncertainty",
        "url": "https://www.matteoiacoviello.com/gpr_files/data_gpr_export.xls",
        "rel_subpath": "stage4_academic/gpr_caldara_iacoviello.xls",
        "description": "Caldara-Iacoviello Monthly Geopolitical Risk Index incl. Global, GPRC_TWN & GPRC_USA (CC BY)",
    },
    {
        "fetch_id": "welch_goyal_xlsx",
        "source_id": "welch_goyal",
        "family": "credit_spreads",
        "url": "https://www.ivo-welch.org/research/goyal-welch-data.xlsx",
        "rel_subpath": "stage4_academic/welch_goyal_data.xlsx",
        "description": "Welch-Goyal Equity Premium Predictor Workbook (Moody's BAA-AAA spread, svar, ntis; excluding FRED/Bloomberg cols)",
    },
    {
        "fetch_id": "ken_french_us_5f_zip",
        "source_id": "ken_french",
        "family": "equity_factors",
        "url": "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_5_Factors_2x3_CSV.zip",
        "rel_subpath": "stage4_academic/ken_french_us_5f_csv.zip",
        "description": "Kenneth R. French U.S. 5 Factors Monthly CSV zip (academic research use, keep-private)",
    },
    {
        "fetch_id": "ken_french_us_mom_zip",
        "source_id": "ken_french",
        "family": "equity_factors",
        "url": "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Momentum_Factor_CSV.zip",
        "rel_subpath": "stage4_academic/ken_french_us_mom_csv.zip",
        "description": "Kenneth R. French U.S. Momentum Factor Monthly CSV zip (academic research use, keep-private)",
    },
    {
        "fetch_id": "ken_french_apxjp_5f_zip",
        "source_id": "ken_french",
        "family": "equity_factors",
        "url": "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/Asia_Pacific_ex_Japan_5_Factors_CSV.zip",
        "rel_subpath": "stage4_academic/ken_french_apxjp_5f_csv.zip",
        "description": "Kenneth R. French Asia-Pacific ex-Japan 5 Factors Monthly CSV zip (academic research use, keep-private)",
    },
    {
        "fetch_id": "shiller_ie_data_xls",
        "source_id": "shiller_yale",
        "family": "size_valuation",
        "url": "https://img1.wsimg.com/blobby/go/e5e77e0b-59d1-44d9-ab25-4763ac982e53/downloads/0d0587e6-7cac-4f90-aca1-314aab25f4ae/ie_data.xls",
        "rel_subpath": "stage4_academic/shiller_ie_data.xls",
        "description": "Robert J. Shiller U.S. Stock Markets & CAPE (P/E10) monthly workbook since 1871",
    },
)


def _write_tsv(path, columns, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(columns), delimiter="\t", lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in columns})


def _parse_tw_num(val):
    """Parses a TWSE formatted numeric string (stripping commas and '-' placeholders) into finite float or None. Pure function."""
    s = str(val or "").strip().replace(",", "")
    if not s or s in ("-", "--", "N/A", "nan", "None"):
        return None
    try:
        fv = float(s)
    except ValueError:
        return None
    return fv if math.isfinite(fv) else None


def build_stage4_test_side_sample_draws(
    entity_master_rows,
    *,
    master_seed="20261211",
    tw_test_per_stratum=60,
    us_vc_target=30,
    us_non_vc_per_stratum=5,
):
    """Deterministic Stage 4 stratified nested-prefix draw generator for `locked_test_company` ONLY (Plan Section 4 & Section 5.3).

    Uses its own independent named stream (`stage4_test_nested_draw`) so prior training draws are never shifted.
    Refuses immediately if any `train_company` slips into the test-side draw. Zero equity prices touched. Pure function.
    """
    test_rows = [r for r in canonical_sort_records(entity_master_rows, ("entity_id",)) if r.get("side") == "locked_test_company"]
    if not test_rows:
        raise ValueError("No locked_test_company rows found in entity_master_rows")

    by_stratum = {}
    for r in test_rows:
        by_stratum.setdefault(r["sampling_stratum_id"], []).append(r)

    rng = make_named_rng(str(master_seed), "stage4_test_nested_draw")
    nested_test_rows = []
    tw_draws = []
    us_vc_draws = []
    us_explore_draws = []

    for sid in sorted(by_stratum):
        members = list(by_stratum[sid])
        rng.shuffle(members)
        n_test_h = len(members)
        is_tw = all(m.get("jurisdiction_exchange") == "TW" for m in members)
        is_vc = sid == "S00_very_complete"
        if is_tw:
            n_target = min(int(tw_test_per_stratum), n_test_h)
            role = "tw_test_stratum_sample"
            explore_flag = "no" if "active" in sid else "yes"
        elif is_vc:
            n_target = min(int(us_vc_target), n_test_h)
            role = "us_test_very_complete_anchor"
            explore_flag = "no"
        else:
            n_target = min(int(us_non_vc_per_stratum), n_test_h)
            role = "us_test_exploration_stratum"
            explore_flag = "yes"

        draw_prob = n_target / float(n_test_h) if n_target > 0 else 0.0
        ipw = (1.0 / draw_prob) if draw_prob > 0.0 else 0.0

        for rank, m in enumerate(members, start=1):
            if m.get("side") != "locked_test_company":
                raise LockViolationError(f"Non-test entity {m.get('entity_id')} entered Stage 4 test-side draw!")
            nested_rec = {
                "entity_id": m["entity_id"],
                "jurisdiction_exchange": m["jurisdiction_exchange"],
                "primary_symbol": m["primary_symbol"],
                "sec_cik": m.get("sec_cik", ""),
                "active_or_delisted": m.get("active_or_delisted", ""),
                "ipo_date": m.get("ipo_date", ""),
                "delisting_date": m.get("delisting_date", ""),
                "sampling_stratum_id": sid,
                "side": m["side"],
                "stratum_test_n": str(n_test_h),
                "stratum_draw_rank": str(rank),
            }
            nested_test_rows.append(nested_rec)
            if rank <= n_target:
                ts = dict(nested_rec)
                ts["test_sample_role"] = role
                ts["exploration_flag"] = explore_flag
                ts["source_id"] = "twse_taiwan" if is_tw else "alpha_vantage"
                ts["stratum_test_sample_n"] = str(n_target)
                ts["draw_probability"] = f"{draw_prob:.8f}"
                ts["ipw_weight"] = f"{ipw:.6f}"
                if is_tw:
                    tw_draws.append(ts)
                elif is_vc:
                    us_vc_draws.append(ts)
                else:
                    us_explore_draws.append(ts)

    tw_draws.sort(key=lambda r: (int(r["stratum_draw_rank"]), r["sampling_stratum_id"], r["entity_id"]))
    us_vc_draws.sort(key=lambda r: int(r["stratum_draw_rank"]))
    us_explore_draws.sort(key=lambda r: (int(r["stratum_draw_rank"]), r["sampling_stratum_id"], r["entity_id"]))
    us_interleaved = []
    iv, ie = 0, 0
    while iv < len(us_vc_draws) or ie < len(us_explore_draws):
        for _ in range(4):
            if iv < len(us_vc_draws):
                us_interleaved.append(us_vc_draws[iv])
                iv += 1
        if ie < len(us_explore_draws):
            us_interleaved.append(us_explore_draws[ie])
            ie += 1

    test_sample_rows = []
    for p_rank, rec in enumerate(tw_draws + us_interleaved, start=1):
        rec["test_sample_priority_rank"] = str(p_rank)
        test_sample_rows.append(rec)
    return nested_test_rows, test_sample_rows


def month_end_weekday_candidates(ym, *, max_candidates=7):
    """Returns up to `max_candidates` YYYYMMDD weekday strings stepping backward from the last calendar day of month `ym` (for TWSE month-end trading-day lookup). Pure function."""
    yr = int(ym[:4])
    mo = int(ym[5:7])
    last_day = calendar.monthrange(yr, mo)[1]
    d = datetime.date(yr, mo, last_day)
    out = []
    while d.month == mo and len(out) < int(max_candidates):
        if d.weekday() < 5:
            out.append(d.strftime("%Y%m%d"))
        d -= datetime.timedelta(days=1)
    return out


def enumerate_months_inclusive(start_ym, end_ym):
    """Returns sorted list of YYYY-MM strings from `start_ym` through `end_ym` inclusive. Pure function."""
    y, m = int(start_ym[:4]), int(start_ym[5:7])
    ey, em = int(end_ym[:4]), int(end_ym[5:7])
    out = []
    while (y, m) <= (ey, em):
        out.append(f"{y:04d}-{m:02d}")
        m += 1
        if m > 12:
            m = 1
            y += 1
    return out


def parse_twse_mi_index_payload(payload):
    """Parses a TWSE `MI_INDEX` (`type=ALLBUT0999`) JSON payload strictly by header name (`證券代號`, `開盤價`, `最高價`, `最低價`, `收盤價`; and `指數`, `收盤指數` for TAIEX with `taiex_header_mismatch` flag when missing).

    Returns `(stock_closes_dict, meta_dict)` where `stock_closes_dict` maps `{stock_code: {close, open, high, low, volume}}` and `meta_dict` holds `trade_date`, `taiex_close`, and `taiex_header_mismatch`. Pure function.
    """
    if not isinstance(payload, dict) or payload.get("stat") != "OK":
        return {}, {}
    tables = payload.get("tables") or []
    stock_tbl = None
    taiex_close = None
    saw_index_tbl = False
    for t in tables:
        flds = [str(f).strip() for f in (t.get("fields") or [])]
        if stock_tbl is None and "證券代號" in flds and "收盤價" in flds:
            stock_tbl = t
        elif any("指數" in f for f in flds) and taiex_close is None:
            saw_index_tbl = True
            t_idx = {name: i for i, name in enumerate(flds)}
            name_i = t_idx.get("指數")
            close_idx_i = t_idx.get("收盤指數")
            if name_i is None or close_idx_i is None:
                continue
            for row in t.get("data") or []:
                if isinstance(row, list) and len(row) > max(name_i, close_idx_i) and "發行量加權股價指數" in str(row[name_i]):
                    v = _parse_tw_num(row[close_idx_i])
                    if v is not None and v > 0.0:
                        taiex_close = v
                        break
    taiex_header_mismatch = bool(saw_index_tbl and taiex_close is None)
    if stock_tbl is None:
        return {}, {
            "trade_date": str(payload.get("date") or ""),
            "taiex_close": taiex_close,
            "taiex_header_mismatch": taiex_header_mismatch,
        }

    idx = {str(name).strip(): i for i, name in enumerate(stock_tbl.get("fields") or [])}
    code_i = idx["證券代號"]
    close_i = idx["收盤價"]
    open_i = idx.get("開盤價")
    high_i = idx.get("最高價")
    low_i = idx.get("最低價")
    vol_i = idx.get("成交股數")

    stocks = {}
    for row in stock_tbl.get("data") or []:
        if not isinstance(row, list) or len(row) <= max(code_i, close_i):
            continue
        code = str(row[code_i]).strip().upper()
        if not code:
            continue
        cl = _parse_tw_num(row[close_i])
        if cl is None or cl <= 0.0:
            continue
        op = _parse_tw_num(row[open_i]) if (open_i is not None and open_i < len(row)) else None
        hi = _parse_tw_num(row[high_i]) if (high_i is not None and high_i < len(row)) else None
        lo = _parse_tw_num(row[low_i]) if (low_i is not None and low_i < len(row)) else None
        vo = _parse_tw_num(row[vol_i]) if (vol_i is not None and vol_i < len(row)) else None
        stocks[code] = {
            "close": cl,
            "open": op if (op is not None and op > 0.0) else None,
            "high": hi if (hi is not None and hi > 0.0) else None,
            "low": lo if (lo is not None and lo > 0.0) else None,
            "volume": vo if (vo is not None and vo >= 0.0) else None,
        }
    return stocks, {
        "trade_date": str(payload.get("date") or ""),
        "taiex_close": taiex_close,
        "taiex_header_mismatch": taiex_header_mismatch,
    }


def parse_twse_bwibbu_payload(payload):
    """Parses a TWSE BWIBBU_d JSON payload strictly by header name (`證券代號`, `本益比`, `殖利率(%)`, `股價淨值比`).

    Handles both 5-column (2005-2016) and 7-column (2017+) schemas cleanly. Returns `{stock_code: {pe_ratio, div_yield_pct, pb_ratio, book_to_market, earnings_yield}}`. Pure function.
    """
    if not isinstance(payload, dict) or payload.get("stat") != "OK":
        return {}
    fields = payload.get("fields") or []
    idx = {str(name).strip(): i for i, name in enumerate(fields)}
    code_i = idx.get("證券代號")
    if code_i is None:
        return {}
    pe_i = idx.get("本益比")
    dy_i = idx.get("殖利率(%)")
    pb_i = idx.get("股價淨值比")

    out = {}
    for row in payload.get("data") or []:
        if not isinstance(row, list) or len(row) <= code_i:
            continue
        code = str(row[code_i]).strip().upper()
        if not code:
            continue
        pe = _parse_tw_num(row[pe_i]) if (pe_i is not None and pe_i < len(row)) else None
        dy = _parse_tw_num(row[dy_i]) if (dy_i is not None and dy_i < len(row)) else None
        pb = _parse_tw_num(row[pb_i]) if (pb_i is not None and pb_i < len(row)) else None
        b2m = (1.0 / pb) if (pb is not None and pb > 0.0) else None
        ey = (1.0 / pe) if (pe is not None and pe > 0.0) else None
        out[code] = {
            "pe_ratio": pe if (pe is not None and pe > 0.0) else None,
            "div_yield_pct": dy if (dy is not None and dy >= 0.0) else None,
            "pb_ratio": pb if (pb is not None and pb > 0.0) else None,
            "book_to_market": b2m,
            "earnings_yield": ey,
        }
    return out


def plan_stage4_tw_train_expansion(
    nested_train_rows,
    fetched_tw_syms,
    *,
    target_pre19_per_stratum=30,
    delisted_pre19_buffer=4,
    target_total_per_stratum=80,
    wave1_only=False,
):
    """Builds the deterministic Stage 4 Taiwan training expansion queue strictly along the frozen nested draw order (`side == 'train_company'`).

    Priority 1 (`wave1_pre19_n_min_fill`): Finds the smallest contiguous prefix `members[:prefix_end]` covering at least `target_pre19_per_stratum + delisted_pre19_buffer` pre-2019 entities (and always reaching past the highest already-fetched post-2003 rank), then enqueues EVERY unfetched post-2003 feasible entity inside `members[:prefix_end]` in ascending `stratum_draw_rank` so interleaved post-2018 IPOs never create rank gaps inside a sampled prefix.
    Priority 2 (`wave2_round_robin_scaleup`): Remaining unfetched post-2003 TW training companies beyond `prefix_end` up to `target_total_per_stratum` per stratum, interleaved round-robin by `stratum_draw_rank` so every TW stratum grows contiguously inside the time budget (skipped when `wave1_only=True`).
    Pure function.
    """
    tw_rows = [
        r for r in nested_train_rows
        if r.get("jurisdiction_exchange") == "TW" and r.get("side") == "train_company"
    ]
    by_stratum = {}
    for r in tw_rows:
        by_stratum.setdefault(r["sampling_stratum_id"], []).append(r)

    fetched_set = {s.strip().upper() for s in fetched_tw_syms}
    priority1 = []
    priority2 = []
    chosen_ids = set()

    for sid in sorted(by_stratum):
        members = sorted(by_stratum[sid], key=lambda r: (int(r["stratum_draw_rank"]), r["entity_id"]))
        is_delisted_stratum = "delist" in sid.lower()
        pre19_goal = int(target_pre19_per_stratum) + (int(delisted_pre19_buffer) if is_delisted_stratum else 0)
        min_del_yr = 2005 if is_delisted_stratum else 2004

        pre19_cum = 0
        last_pre19_prefix_end = 0
        max_fetched_feasible_idx = -1
        for idx_m, m in enumerate(members):
            sym = m["primary_symbol"].strip().upper()
            ipo_y = int(m["ipo_date"][:4]) if len(m.get("ipo_date", "")) >= 4 and m["ipo_date"][:4].isdigit() else 2004
            del_y = int(m["delisting_date"][:4]) if len(m.get("delisting_date", "")) >= 4 and m["delisting_date"][:4].isdigit() else 2026
            is_post03 = (del_y >= 2004)
            is_pre19 = (del_y >= min_del_yr) and (ipo_y <= 2018)
            if sym in fetched_set and is_post03:
                max_fetched_feasible_idx = idx_m
            if is_pre19 and pre19_cum < pre19_goal:
                pre19_cum += 1
                last_pre19_prefix_end = idx_m + 1

        # Contiguous feasible prefix boundary: fills both pre-2019 goal AND any interleaved skipped ranks below max fetched rank
        prefix_end = max(last_pre19_prefix_end, max_fetched_feasible_idx + 1)
        cur_total = 0
        for m in members[:prefix_end]:
            sym = m["primary_symbol"].strip().upper()
            del_y = int(m["delisting_date"][:4]) if len(m.get("delisting_date", "")) >= 4 and m["delisting_date"][:4].isdigit() else 2026
            if del_y < 2004:
                continue
            cur_total += 1
            if sym in fetched_set or m["entity_id"] in chosen_ids:
                continue
            priority1.append(dict(m, expansion_wave="wave1_pre19_n_min_fill"))
            chosen_ids.add(m["entity_id"])

        need_more = max(0, int(target_total_per_stratum) - cur_total)
        added_more = 0
        for m in members[prefix_end:]:
            if added_more >= need_more:
                break
            sym = m["primary_symbol"].strip().upper()
            if sym in fetched_set or m["entity_id"] in chosen_ids:
                continue
            del_y = int(m["delisting_date"][:4]) if len(m.get("delisting_date", "")) >= 4 and m["delisting_date"][:4].isdigit() else 2026
            if del_y >= 2004:
                priority2.append(dict(m, expansion_wave="wave2_round_robin_scaleup"))
                chosen_ids.add(m["entity_id"])
                added_more += 1

    priority1.sort(key=lambda r: (int(r["stratum_draw_rank"]), r["sampling_stratum_id"], r["entity_id"]))
    if wave1_only:
        return priority1
    priority2.sort(key=lambda r: (int(r["stratum_draw_rank"]), r["sampling_stratum_id"], r["entity_id"]))
    return priority1 + priority2


def parse_us_exploration_targets(exploration_stratum_id, default_count, valid_us_strata):
    """Parses either a single non-VC US stratum ID or comma-separated `<stratum_id>:<count>` pairs with fail-closed validation. Pure function."""
    raw = str(exploration_stratum_id or "").strip()
    if not raw:
        return []
    if "," not in raw and ":" not in raw:
        if raw == "S00_very_complete":
            raise ValueError("exploration_stratum_id must select a non-VC exploration stratum, not S00_very_complete")
        if raw not in valid_us_strata:
            raise ValueError(f"Unknown US train exploration_stratum_id: {raw!r}")
        return [(raw, max(0, int(default_count)))]

    specs = []
    seen = set()
    for part in raw.split(","):
        tok = part.strip()
        if not tok:
            raise ValueError(f"Empty token in multi-stratum exploration_stratum_id: {raw!r}")
        if ":" not in tok:
            raise ValueError(f"Multi-stratum entries must use '<stratum_id>:<count>' syntax: {tok!r}")
        sid_part, cnt_part = tok.rsplit(":", 1)
        sid = sid_part.strip()
        try:
            cnt = int(cnt_part.strip())
        except ValueError as exc:
            raise ValueError(f"Invalid integer count in exploration_stratum_id token: {tok!r}") from exc
        if cnt <= 0:
            raise ValueError(f"Stratum count must be > 0 in exploration_stratum_id token: {tok!r}")
        if sid == "S00_very_complete":
            raise ValueError("exploration_stratum_id must select non-VC exploration strata, not S00_very_complete")
        if sid not in valid_us_strata:
            raise ValueError(f"Unknown US train exploration_stratum_id: {sid!r}")
        if sid in seen:
            raise ValueError(f"Duplicate stratum in exploration_stratum_id: {sid!r}")
        seen.add(sid)
        specs.append((sid, cnt))
    return specs


def plan_stage4_us_train_expansion(
    nested_train_rows,
    entity_master_rows,
    fetched_us_syms,
    *,
    s00_target_add=9,
    exploration_stratum_id=None,
    exploration_target_add=3,
    max_us_companies=12,
    min_exploration_share=0.20,
):
    """Builds a deterministic Stage 4 US training expansion plan along frozen `stratum_draw_rank` (`side == 'train_company'`), enforcing the fail-closed reused-symbol guard, optional multi-stratum `<sid>:<count>` targets, and `>= min_exploration_share` non-VC exploration floor (`DEF-24`). Pure function."""
    reused_syms = find_reused_primary_symbols(entity_master_rows)
    cross_side_syms = find_cross_side_symbol_collisions(entity_master_rows)
    em_syms_by_eid = {
        str(em_r.get("entity_id") or "").strip(): _extract_row_symbols(em_r)
        for em_r in entity_master_rows
    }
    fetched_set = {str(s or "").strip().upper() for s in fetched_us_syms}
    valid_us_strata = set()
    by_stratum = {}
    for r in nested_train_rows:
        if r.get("jurisdiction_exchange") != "US" or r.get("side") != "train_company":
            continue
        valid_us_strata.add(r["sampling_stratum_id"])
        eid_r = str(r.get("entity_id") or "").strip()
        row_syms = _extract_row_symbols(r) | em_syms_by_eid.get(eid_r, set())
        sym_up = str(r.get("primary_symbol") or "").strip().upper()
        if not sym_up or ("US", sym_up) in reused_syms or any(("US", s) in cross_side_syms for s in row_syms) or sym_up in fetched_set:
            continue
        by_stratum.setdefault(r["sampling_stratum_id"], []).append(r)

    for sid in by_stratum:
        by_stratum[sid].sort(key=lambda r: (int(r["stratum_draw_rank"]), r["entity_id"]))

    max_total = max(0, int(max_us_companies))
    exp_specs = parse_us_exploration_targets(exploration_stratum_id, exploration_target_add, valid_us_strata)
    if not exp_specs and int(exploration_target_add) > 0:
        raise ValueError("exploration_stratum_id is required when exploration_target_add > 0")

    exp_rows = []
    for sid, cnt in exp_specs:
        rem_exp = max(0, max_total - len(exp_rows))
        take = min(cnt, rem_exp)
        for r in by_stratum.get(sid, [])[:take]:
            exp_rows.append(dict(r, expansion_role="us_exploration"))

    rem_slots = max(0, max_total - len(exp_rows))
    if float(min_exploration_share) > 0.0 and int(exploration_target_add) > 0 and not exp_rows:
        s00_cap = 0
    else:
        s00_cap = min(max(0, int(s00_target_add)), rem_slots)
        if exp_rows and float(min_exploration_share) > 0.0:
            max_total_by_floor = int(math.floor((len(exp_rows) / float(min_exploration_share)) + 1e-12))
            s00_cap = min(s00_cap, max(0, max_total_by_floor - len(exp_rows)))
    s00_rows = [
        dict(r, expansion_role="us_s00_vc")
        for r in by_stratum.get("S00_very_complete", [])[:s00_cap]
    ]
    return exp_rows + s00_rows


def _check_gate2_config_present(config):
    """Validates frozen Gate 2 config authorization before Stage 4 writes or fetches. Pure function."""
    if not config.get("frozen", False):
        return "gate2 config is missing `frozen: true`"
    decs = config.get("decisions", {})
    if not isinstance(decs, dict) or "G2-01_stage4_scope_and_constraints" not in decs:
        return "gate2 config missing required G2-01_stage4_scope_and_constraints section"
    return ""


def run_draw_samples_stage4(paths, config, argv, confirm_fn=None):
    """Stage 4 `draw-samples --stage stage4`: freezes immutable locked-test stratified nested draw manifests (`stage4_nested_draw_order_test_v1.tsv` & `stage4_test_side_sample_v1.tsv`) with zero test price access."""
    err = _check_gate2_config_present(config)
    locks_dir = paths["processed_dir"] / "locks"
    em_path = locks_dir / "entity_master_v1.tsv"
    nested_test_path = locks_dir / "stage4_nested_draw_order_test_v1.tsv"
    test_sample_path = locks_dir / "stage4_test_side_sample_v1.tsv"
    ledger_path = locks_dir / "opening_ledger.tsv"

    if config.get("dry_run", False):
        print("segment\tdraw-samples\tstage\tstage4\tmode\tdry-run")
        print(f"config_status\t{'valid_frozen_gate2' if not err else err}")
        print("planned_outputs\tlocks/stage4_nested_draw_order_test_v1.tsv, locks/stage4_test_side_sample_v1.tsv")
        print("requests_sent\t0")
        return 0
    if err:
        print(f"refused\tdraw-samples --stage stage4 cannot run: {err}")
        return 2
    if not em_path.is_file():
        print("refused\tMissing frozen entity_master_v1.tsv")
        return 2

    if nested_test_path.is_file() or test_sample_path.is_file():
        if config.get("overwrite", False):
            if nested_test_path.is_file():
                assert_not_frozen_overwrite(nested_test_path)
            if test_sample_path.is_file():
                assert_not_frozen_overwrite(test_sample_path)
        print(format_safe_aggregate_summary({
            "segment": "draw-samples",
            "stage": "stage4",
            "status": "retained_frozen_existing",
            "requests_sent": 0,
        }))
        return 0

    with open(em_path, encoding="utf-8", newline="") as fh:
        entity_master_rows = list(csv.DictReader(fh, delimiter="\t"))

    g2_draw = config["decisions"].get("G2-02_frozen_test_side_draw", {})
    master_seed = str(g2_draw.get("master_seed") or config.get("seed", "20261211"))
    nested_rows, sample_rows = build_stage4_test_side_sample_draws(
        entity_master_rows,
        master_seed=master_seed,
        tw_test_per_stratum=int(g2_draw.get("tw_test_per_stratum", 60)),
        us_vc_target=int(g2_draw.get("us_vc_target", 30)),
        us_non_vc_per_stratum=int(g2_draw.get("us_non_vc_per_stratum", 5)),
    )

    nested_cols = (
        "entity_id", "jurisdiction_exchange", "primary_symbol", "sec_cik",
        "active_or_delisted", "ipo_date", "delisting_date", "sampling_stratum_id",
        "side", "stratum_test_n", "stratum_draw_rank",
    )
    sample_cols = (
        "test_sample_priority_rank", "entity_id", "jurisdiction_exchange", "primary_symbol",
        "sec_cik", "active_or_delisted", "ipo_date", "delisting_date", "sampling_stratum_id",
        "side", "test_sample_role", "exploration_flag", "source_id",
        "stratum_test_n", "stratum_test_sample_n", "stratum_draw_rank",
        "draw_probability", "ipw_weight",
    )
    _write_tsv(nested_test_path, nested_cols, nested_rows)
    _write_tsv(test_sample_path, sample_cols, sample_rows)

    n_tw = sum(1 for r in sample_rows if r["jurisdiction_exchange"] == "TW")
    n_us = sum(1 for r in sample_rows if r["jurisdiction_exchange"] == "US")
    n_train_leak = sum(1 for r in sample_rows if r["side"] != "locked_test_company")
    if n_train_leak > 0:
        raise LockViolationError(f"Non-test entities leaked into Stage 4 test draw: {n_train_leak}")

    nested_sha = sha256_file(nested_test_path)
    sample_sha = sha256_file(test_sample_path)
    g2_param_path = paths["pipeline_dir"] / "gate2_parameters_v1.json"
    g2_sha = sha256_file(g2_param_path) if g2_param_path.is_file() else "none"
    append_opening_ledger_row(
        ledger_path,
        actor="AI (Gemini 4 Neon in Antigravity)",
        event_type="TEST_SAMPLE_FROZEN_STAGE4_V1",
        artifact_version="v1",
        cutoff_or_scope=f"locked_test_nested_{len(nested_rows)}_sample_{len(sample_rows)}_tw{n_tw}_us{n_us}_seed{master_seed}",
        authorized_by_log_entry="197, 203",
        notes=f"Froze immutable gate2_parameters_v1.json (sha256={g2_sha[:16]}), stage4_nested_draw_order_test_v1.tsv (sha256={nested_sha[:16]}) and stage4_test_side_sample_v1.tsv (sha256={sample_sha[:16]}). Zero test price values read or analysed.",
    )
    pub_ledger = paths["pipeline_dir"] / "Replication snapshots" / "opening_ledger.tsv"
    if pub_ledger.parent.is_dir():
        pub_ledger.write_bytes(ledger_path.read_bytes())

    today = datetime.datetime.now().astimezone().strftime("%Y-%m-%d")
    for did, pth, nrows, note in (
        ("stage4_nested_draw_order_test_v1", nested_test_path, len(nested_rows), "Frozen deterministic Stage 4 locked_test_company nested draw order (zero test prices read)"),
        ("stage4_test_side_sample_v1", test_sample_path, len(sample_rows), "Frozen deterministic Stage 4 stratified locked_test_company sample manifest (zero test prices read)"),
    ):
        append_dataset_index_row(
            paths["dataset_index"],
            {
                "dataset_id": did,
                "stage": "Stage 4 (draw-samples)",
                "relative_path": str(pth.relative_to(paths["repo_root"])),
                "row_count": str(nrows),
                "sha256": sha256_file(pth),
                "fetch_date": today,
                "keeping_class": "keep",
                "notes": note,
            },
        )

    summary = {
        "segment": "draw-samples",
        "stage": "stage4",
        "status": "ok",
        "n_nested_locked_test": len(nested_rows),
        "n_stage4_test_sample_total": len(sample_rows),
        "n_stage4_test_tw": n_tw,
        "n_stage4_test_us": n_us,
        "n_train_leaked": 0,
        "gate2_parameters_v1_sha256": g2_sha,
        "requests_sent": 0,
    }
    rec = build_run_record_dict(
        segment="draw-samples",
        argv=argv,
        seed_text=master_seed,
        repo_root=paths["repo_root"],
        input_paths=(em_path,),
        output_paths=(nested_test_path, test_sample_path, ledger_path),
        parameters_file=g2_param_path if g2_param_path.is_file() else None,
        summary=summary,
    )
    write_run_record(paths["run_records_dir"] / "stage4_draw_samples_run_record.json", rec)
    print(format_safe_aggregate_summary(summary))
    return 0


def _scan_fetched_us_symbols(av_us_dir):
    """Returns set of uppercase US ticker symbols with non-empty monthly_adj and splits JSONs on disk. Pure given directory state."""
    p_dir = Path(av_us_dir)
    if not p_dir.is_dir():
        return set()
    return {
        p.stem.replace("_monthly_adj", "").strip().upper()
        for p in p_dir.glob("*_monthly_adj.json")
        if p.stat().st_size > 0
        and (p_dir / (p.stem.replace("_monthly_adj", "") + "_splits.json")).is_file()
        and (p_dir / (p.stem.replace("_monthly_adj", "") + "_splits.json")).stat().st_size > 0
    }


def plan_stage4_tw_locked_test_bookkeeping(
    nested_test_rows,
    test_sample_rows,
    entity_master_rows,
    *,
    tw_test_mode="tw_test_a",
    start_year_floor=2004,
    end_year_cap=2026,
):
    """Plans deterministic TWSE FMSRFK sealed locked-test bookkeeping (`Option 3a` feasible `delisting_year >= start_year_floor`), ordering `TW-Test-B` (`stage4_test_side_sample_v1`) entities before `TW-Test-A` extension entities. Fails closed on any non-`locked_test_company` leak. Pure function."""
    mode = str(tw_test_mode or "tw_test_a").strip().lower()
    if mode not in ("tw_test_a", "tw_test_b"):
        raise ValueError(f"Unsupported tw_test_mode: {tw_test_mode!r}")

    side_by_id = {str(r.get("entity_id", "")).strip(): str(r.get("side", "")).strip() for r in entity_master_rows}
    sample_rank_by_id = {}
    for r in test_sample_rows:
        if r.get("jurisdiction_exchange") != "TW":
            continue
        eid = str(r.get("entity_id") or "").strip()
        if str(r.get("side") or "").strip() != "locked_test_company" or side_by_id.get(eid, "") != "locked_test_company":
            raise LockViolationError(f"Non-test entity {eid} leaked into Stage 4 test_sample_rows!")
        try:
            prio = int(r.get("test_sample_priority_rank") or 999999)
        except ValueError:
            prio = 999999
        sample_rank_by_id[eid] = prio

    b_rows = []
    ext_rows = []
    for r in nested_test_rows:
        if r.get("jurisdiction_exchange") != "TW":
            continue
        eid = str(r.get("entity_id") or "").strip()
        if str(r.get("side") or "").strip() != "locked_test_company" or side_by_id.get(eid, "") != "locked_test_company":
            raise LockViolationError(f"Non-test entity {eid} leaked into Stage 4 nested_test_rows!")
        sym = str(r.get("primary_symbol") or "").strip().upper()
        if not sym:
            continue
        ipo_raw = str(r.get("ipo_date") or "").strip()
        del_raw = str(r.get("delisting_date") or "").strip()
        ipo_y = int(ipo_raw[:4]) if len(ipo_raw) >= 4 and ipo_raw[:4].isdigit() else int(start_year_floor)
        del_y = int(del_raw[:4]) if len(del_raw) >= 4 and del_raw[:4].isdigit() else int(end_year_cap)
        if del_y < int(start_year_floor):
            continue  # Option 3a: exclude pre-2004 delisted entities without FMSRFK records
        s_yr = max(int(start_year_floor), ipo_y)
        e_yr = min(int(end_year_cap), del_y)
        if e_yr < s_yr:
            continue
        item = {
            "entity_id": eid,
            "primary_symbol": sym,
            "jurisdiction_exchange": "TW",
            "sampling_stratum_id": str(r.get("sampling_stratum_id") or "").strip(),
            "side": "locked_test_company",
            "stratum_draw_rank": int(r.get("stratum_draw_rank") or 999999),
            "start_year": s_yr,
            "end_year": e_yr,
            "planned_years_count": (e_yr - s_yr + 1),
        }
        if eid in sample_rank_by_id:
            item["tw_test_subset"] = "tw_test_b_sample"
            item["_sort_key"] = (0, sample_rank_by_id[eid], item["stratum_draw_rank"], item["sampling_stratum_id"], eid)
            b_rows.append(item)
        elif mode == "tw_test_a":
            item["tw_test_subset"] = "tw_test_a_extension"
            item["_sort_key"] = (1, item["stratum_draw_rank"], item["sampling_stratum_id"], eid)
            ext_rows.append(item)

    b_rows.sort(key=lambda x: x["_sort_key"])
    ext_rows.sort(key=lambda x: x["_sort_key"])
    combined = b_rows + ext_rows
    for item in combined:
        item.pop("_sort_key", None)
    return combined


def plan_stage4_us_locked_test_bookkeeping(
    test_sample_rows,
    entity_master_rows,
    fetched_sealed_us_syms,
    *,
    max_us_companies=12,
):
    """Plans deterministic Alpha Vantage sealed locked-test bookkeeping strictly along `stage4_test_side_sample_v1` `test_sample_priority_rank` (`side == 'locked_test_company'`), enforcing the reused-symbol guard and already-fetched filter. Pure function."""
    reused_syms = find_reused_primary_symbols(entity_master_rows)
    cross_side_syms = find_cross_side_symbol_collisions(entity_master_rows)
    em_syms_by_eid = {
        str(em_r.get("entity_id") or "").strip(): _extract_row_symbols(em_r)
        for em_r in entity_master_rows
    }
    side_by_id = {str(r.get("entity_id", "")).strip(): str(r.get("side", "")).strip() for r in entity_master_rows}
    fetched_set = {str(s or "").strip().upper() for s in fetched_sealed_us_syms}
    candidates = []
    for r in test_sample_rows:
        if r.get("jurisdiction_exchange") != "US":
            continue
        eid = str(r.get("entity_id") or "").strip()
        if str(r.get("side") or "").strip() != "locked_test_company" or side_by_id.get(eid, "") != "locked_test_company":
            raise LockViolationError(f"Non-test entity {eid} leaked into Stage 4 US test_sample_rows!")
        row_syms = _extract_row_symbols(r) | em_syms_by_eid.get(eid, set())
        sym = str(r.get("primary_symbol") or "").strip().upper()
        if not sym or ("US", sym) in reused_syms or any(("US", s) in cross_side_syms for s in row_syms) or sym in fetched_set:
            continue
        try:
            prio = int(r.get("test_sample_priority_rank") or 999999)
        except ValueError:
            prio = 999999
        candidates.append((
            prio,
            eid,
            {
                "entity_id": eid,
                "primary_symbol": sym,
                "jurisdiction_exchange": "US",
                "sampling_stratum_id": str(r.get("sampling_stratum_id") or "").strip(),
                "side": "locked_test_company",
                "test_sample_priority_rank": prio,
                "tw_test_subset": "us_test_sample",
            },
        ))
    candidates.sort(key=lambda t: (t[0], t[1]))
    cap = max(0, int(max_us_companies))
    return [t[2] for t in candidates[:cap]]


def count_sealed_locked_test_files_on_disk(sealed_tw_dir, sealed_av_dir, entity_master_rows):
    """Symmetric fail-closed lock audit for sealed `raw/stage4_locked_test_prices/`: checks BOTH `primary_symbol` and `all_symbols`; detects any `train_company` (or cross-side shared symbol) or unknown symbol under sealed test directories. Pure given directory state."""
    tw_sides_by_sym = {}
    us_sides_by_sym = {}
    for r in entity_master_rows:
        jx = str(r.get("jurisdiction_exchange", "")).strip().upper()
        side = str(r.get("side", "")).strip()
        target_map = tw_sides_by_sym if jx == "TW" else (us_sides_by_sym if jx == "US" else None)
        if target_map is None:
            continue
        for sym in _extract_row_symbols(r):
            target_map.setdefault(sym, set()).add(side)

    tw_syms = sorted({p.stem.split("_")[0].strip().upper() for p in Path(sealed_tw_dir).glob("*.json")}) if Path(sealed_tw_dir).is_dir() else []
    us_syms = sorted(
        {
            p.name.replace("_monthly_adj.json", "").replace("_splits.json", "").strip().upper()
            for p in Path(sealed_av_dir).glob("*.json")
            if p.name.endswith("_monthly_adj.json") or p.name.endswith("_splits.json")
        }
    ) if Path(sealed_av_dir).is_dir() else []

    train_touched = 0
    unknown = 0
    train_list = []
    unknown_list = []
    for sym in tw_syms:
        sides = tw_sides_by_sym.get(sym)
        if not sides:
            unknown += 1
            unknown_list.append(f"TW:{sym}")
        elif any(s != "locked_test_company" for s in sides):
            train_touched += 1
            train_list.append(f"TW:{sym}")
    for sym in us_syms:
        sides = us_sides_by_sym.get(sym)
        if not sides:
            unknown += 1
            unknown_list.append(f"US:{sym}")
        elif any(s != "locked_test_company" for s in sides):
            train_touched += 1
            train_list.append(f"US:{sym}")
    return {
        "sealed_tw_companies_on_disk": len(tw_syms),
        "sealed_us_companies_on_disk": len(us_syms),
        "train_companies_touched": train_touched,
        "unknown_symbols_on_disk": unknown,
        "train_symbols_detected": train_list,
        "unknown_symbols_detected": unknown_list,
    }


def _classify_us_sealed_bookkeeping_status(adj_path, spl_path):
    """Classifies sealed US locked-test bookkeeping status (`pending`, `partial`, `provider_no_data`, `complete`) strictly from file presence and top-level metadata keys without reading price values. Pure function."""
    has_adj = adj_path.is_file() and adj_path.stat().st_size > 0
    has_spl = spl_path.is_file() and spl_path.stat().st_size > 0
    n_f = int(has_adj) + int(has_spl)
    if n_f == 0:
        return 0, "pending"
    if n_f == 1:
        return 1, "partial"
    try:
        spl_doc = json.loads(spl_path.read_text(encoding="utf-8", errors="replace"))
        if isinstance(spl_doc, dict) and str(spl_doc.get("split_source") or "") in (
            "adaptive_provider_error_or_notice_skip_splits",
            "adaptive_empty_monthly_series_skip_splits",
        ):
            return 2, "provider_no_data"
    except (OSError, ValueError, TypeError):
        pass
    try:
        adj_doc = json.loads(adj_path.read_text(encoding="utf-8", errors="replace"))
        if isinstance(adj_doc, dict):
            if any(k in adj_doc for k in ("Error Message", "Note", "Information")):
                return 2, "provider_no_data"
            if (
                "Monthly Adjusted Time Series" in adj_doc
                and isinstance(adj_doc["Monthly Adjusted Time Series"], dict)
                and len(adj_doc["Monthly Adjusted Time Series"]) == 0
            ):
                return 2, "provider_no_data"
    except (OSError, ValueError, TypeError):
        pass
    return 2, "complete"


def _run_scale_up_locked_test_bookkeeping(paths, config, argv):
    """Sealed Stage 4 `locked_test_company` price bookkeeping into `raw/stage4_locked_test_prices/`. Strictly zero alignment, zero test price reads, zero Stage 5 steps."""
    err = _check_gate2_config_present(config)
    tw_test_mode = str(config.get("tw_test_mode") or "tw_test_a").strip().lower()
    if tw_test_mode not in ("tw_test_a", "tw_test_b"):
        print(f"refused\tUnsupported tw_test_mode: {tw_test_mode!r}")
        return 2

    raw_max_rt = int(config.get("max_runtime_seconds") or 10_800)
    if config.get("max_runtime_seconds") == 2880 and not any("--max-runtime-seconds" in str(a) for a in argv):
        raw_max_rt = 10_800
    max_runtime_sec = max(60, min(raw_max_rt, 14_400))  # Up to 4 hours explicit overnight free TWSE collection

    locks_dir = paths["processed_dir"] / "locks"
    em_path = locks_dir / "entity_master_v1.tsv"
    nested_test_path = locks_dir / "stage4_nested_draw_order_test_v1.tsv"
    test_sample_path = locks_dir / "stage4_test_side_sample_v1.tsv"
    if not em_path.is_file() or not nested_test_path.is_file() or not test_sample_path.is_file():
        print("refused\tMissing frozen entity_master_v1.tsv or Stage 4 test lock manifests")
        return 2

    with open(em_path, encoding="utf-8", newline="") as fh:
        entity_master_rows = list(csv.DictReader(fh, delimiter="\t"))
    with open(nested_test_path, encoding="utf-8", newline="") as fh:
        nested_test_rows = list(csv.DictReader(fh, delimiter="\t"))
    with open(test_sample_path, encoding="utf-8", newline="") as fh:
        test_sample_rows = list(csv.DictReader(fh, delimiter="\t"))

    raw_stage3 = paths["raw_dir"] / "stage3_prices"
    train_tw_dir = raw_stage3 / "twse_fmsrfk"
    train_av_dir = raw_stage3 / "av_us"
    sealed_root = paths["raw_dir"] / "stage4_locked_test_prices"
    sealed_tw_dir = sealed_root / "twse_fmsrfk"
    sealed_av_dir = sealed_root / "av_us"

    tw_start_floor = int(config.get("tw_start_year", 2004))
    tw_plan = plan_stage4_tw_locked_test_bookkeeping(
        nested_test_rows,
        test_sample_rows,
        entity_master_rows,
        tw_test_mode=tw_test_mode,
        start_year_floor=tw_start_floor,
        end_year_cap=2026,
    )
    adaptive_splits = bool(config.get("adaptive_splits", False))
    fetched_sealed_us = _scan_fetched_us_symbols(sealed_av_dir)
    us_limit = max(0, int(config.get("us_locked_test_limit", 12)))
    if adaptive_splits and us_limit == 12 and not any("--us-locked-test-limit" in str(a) for a in argv):
        us_limit = AV_DAILY_SAFE_CAP
    skip_limited = bool(config.get("skip_limited_apis", False)) or (
        bool(config.get("sources")) and "alpha_vantage" not in set(config.get("sources") or [])
    )
    source_filter = set(config.get("sources") or [])
    do_tw = (not source_filter) or ("twse_taiwan" in source_filter)
    do_us = (not skip_limited) and ((not source_filter) or ("alpha_vantage" in source_filter)) and us_limit > 0
    us_plan = (
        plan_stage4_us_locked_test_bookkeeping(
            test_sample_rows,
            entity_master_rows,
            fetched_sealed_us,
            max_us_companies=us_limit,
        )
        if do_us
        else []
    )

    tw_reqs_rem = 0
    tw_b_cnt = 0
    tw_ext_cnt = 0
    for ent in tw_plan:
        if ent["tw_test_subset"] == "tw_test_b_sample":
            tw_b_cnt += 1
        else:
            tw_ext_cnt += 1
        sym = ent["primary_symbol"]
        for yr in range(ent["start_year"], ent["end_year"] + 1):
            p = sealed_tw_dir / f"{sym}_{yr}.json"
            if not (p.is_file() and p.stat().st_size > 50):
                tw_reqs_rem += 1

    today_str = datetime.datetime.now().astimezone().strftime("%Y-%m-%d")
    av_quota = inspect_source_quota_window(
        paths["download_index"],
        "alpha_vantage",
        safe_cap=AV_DAILY_SAFE_CAP,
        window_hours=ALPHA_VANTAGE_ROLLING_WINDOW_HOURS,
        url_substring="/query?",
    )
    first_needed = 2
    if us_plan:
        first_sym = str(us_plan[0].get("primary_symbol") or "").strip().upper()
        if first_sym:
            f_adj = sealed_av_dir / f"{first_sym}_monthly_adj.json"
            f_spl = sealed_av_dir / f"{first_sym}_splits.json"
            calc_need = (0 if (f_adj.is_file() and f_adj.stat().st_size > 0) else 1) + (
                0 if (f_spl.is_file() and f_spl.stat().st_size > 0) else 1
            )
            first_needed = max(1, calc_need)

    if config.get("dry_run", False):
        print("segment\tscale-up-fetch\tmode\tlocked-test-bookkeeping-dry-run")
        print(f"config_status\t{'valid_frozen_gate2' if not err else err}")
        print(f"tw_test_mode\t{tw_test_mode}")
        print(f"max_runtime_seconds\t{max_runtime_sec}")
        print(f"skip_limited_apis\t{skip_limited}")
        print(f"planned_tw_locked_test_companies\t{len(tw_plan) if do_tw else 0}")
        print(f"planned_tw_b_sample_companies\t{tw_b_cnt if do_tw else 0}")
        print(f"planned_tw_a_extension_companies\t{tw_ext_cnt if do_tw else 0}")
        print(f"planned_tw_fmsrfk_requests_remaining\t{tw_reqs_rem if do_tw else 0}")
        print(f"tw_estimated_hours_at_2s_pause\t{round(((tw_reqs_rem * 2.3) / 3600.0) if do_tw else 0.0, 2)}")
        _print_av_quota_window_dry_run_lines(av_quota, needed_calls=first_needed)
        print(f"av_first_entity_calls_needed\t{first_needed}")
        print(f"adaptive_splits\t{adaptive_splits}")
        print(f"planned_us_locked_test_companies\t{len(us_plan)}")
        print(f"planned_us_av_requests\t{len(us_plan) * 2 if not adaptive_splits else (min(AV_DAILY_SAFE_CAP, len(us_plan) * 2) if len(us_plan) > 0 else 0)}")
        if adaptive_splits:
            print(f"planned_us_av_requests_max\t{len(us_plan) * 2}")
        print(f"storage_root_sealed\t{sealed_root.relative_to(paths['repo_root']).as_posix()}")
        print("requests_sent\t0")
        return 0

    if err:
        print(f"refused\tlocked-test-bookkeeping cannot run: {err}")
        return 2

    sealed_tw_dir.mkdir(parents=True, exist_ok=True)
    sealed_av_dir.mkdir(parents=True, exist_ok=True)

    pre_train_audit = count_locked_test_files_on_disk(train_tw_dir, train_av_dir, entity_master_rows)
    if pre_train_audit["locked_test_companies_touched"] > 0 or pre_train_audit["unknown_symbols_on_disk"] > 0:
        raise LockViolationError(f"Pre-fetch train-side lock audit failed: {pre_train_audit}")
    pre_sealed_audit = count_sealed_locked_test_files_on_disk(sealed_tw_dir, sealed_av_dir, entity_master_rows)
    if pre_sealed_audit["train_companies_touched"] > 0 or pre_sealed_audit["unknown_symbols_on_disk"] > 0:
        raise LockViolationError(f"Pre-fetch sealed-test lock audit failed: {pre_sealed_audit}")

    registry = load_source_registry(paths["source_registry"])
    for req_sid in (("twse_taiwan",) if do_tw else ()) + (("alpha_vantage",) if do_us else ()):
        if req_sid not in registry:
            print(f"refused\tSource {req_sid} missing from Source registry.tsv")
            return 2
        ref = check_data_fetch_allowed(registry[req_sid], will_write_raw_to_disk=True)
        if ref:
            print(f"refused\tSource {req_sid} not permitted: {'; '.join(ref)}")
            return 2

    fp_mod = load_fetch_pages_module(paths["fetch_pages_script"])
    last_host_ts = {}
    t0 = time.monotonic()
    deadline = t0 + max_runtime_sec
    min_disk_gb = float(config.get("min_free_disk_gb", DEFAULT_MIN_FREE_DISK_GB))
    max_bytes = int(config.get("max_bytes", STAGE4_MAX_BYTES))
    tw_pause = max(2.0, float(registry["twse_taiwan"].get("min_pause_seconds") or 2.0)) if "twse_taiwan" in registry else 2.0
    av_pause = max(1.5, float(registry["alpha_vantage"].get("min_pause_seconds") or 1.5)) if "alpha_vantage" in registry else 1.5

    stats = {
        "tw_test_mode": tw_test_mode,
        "requests_sent": 0,
        "tw_fmsrfk_http_requests": 0,
        "tw_fmsrfk_files_fetched": 0,
        "tw_fmsrfk_files_retained": 0,
        "tw_fmsrfk_errors": 0,
        "tw_companies_with_files": 0,
        "tw_b_sample_with_files": 0,
        "tw_a_extension_with_files": 0,
        "tw_companies_fully_complete": 0,
        "tw_b_sample_fully_complete": 0,
        "tw_a_extension_fully_complete": 0,
        "adaptive_splits": adaptive_splits,
        "av_requests_sent_now": 0,
        "av_splits_calls_saved": 0,
        "av_provider_no_data_companies": 0,
        "av_companies_newly_fetched": 0,
        "av_stopped_quota": False,
        "av_server_quota_error": False,
        "av_server_http_error": False,
        "av_failure_category": "",
        "av_failure_reason": "",
        "av_quota_window_before": av_quota,
        "av_quota_window_after": None,
        "stopped_by_wall_clock_budget": False,
        "offline_dns_failure": False,
        "hf_data_library_requests_sent": 0,
    }
    manifest_rows = []

    def _sealed_fetch(source_id, url, dest_path, note, min_pause, secret_values=()):
        if source_id in last_host_ts:
            wait = compute_wait_seconds_reusing_fetch_pages(fp_mod, time.monotonic(), last_host_ts[source_id], min_pause)
            if wait > 0.0:
                time.sleep(wait)
        res = fetch_url_bounded(
            url,
            dest_path,
            fetch_pages_module=fp_mod,
            max_bytes=max_bytes,
            min_free_disk_gb=min_disk_gb,
            timeout_seconds=45,
            secret_values=secret_values,
        )
        err_msg = str(res.get("error") or "")
        if res.get("http_status") == 0 and ("Temporary failure in name resolution" in err_msg or "gaierror" in err_msg):
            stats["offline_dns_failure"] = True
            return res
        last_host_ts[source_id] = time.monotonic()
        stats["requests_sent"] += 1
        exhausted = bool(res.get("allowance_exhausted"))
        if source_id == "alpha_vantage" and not exhausted and dest_path.is_file():
            notice_err = detect_alpha_vantage_non_data_notice(dest_path.read_bytes())
            if notice_err:
                dest_path.unlink(missing_ok=True)
                exhausted = True
                res = dict(res, allowance_exhausted=notice_err, bytes=0, sha256="")
        safe_redacted_url = res.get("redacted_url") or redact_url_secrets(url)
        for sec in secret_values:
            if sec:
                safe_redacted_url = safe_redacted_url.replace(sec, "REDACTED")
        http_err_tag = ""
        if not exhausted and (res.get("error") or res.get("host_refusal") or res["http_status"] >= 400 or res["http_status"] == 0):
            err_detail = str(res.get("host_refusal") or res.get("error") or f"HTTP {res['http_status']}")
            http_err_tag = f" [ERROR:{err_detail}]"
        append_download_index_row(
            paths["download_index"],
            {
                "source_id": source_id,
                "redacted_url": safe_redacted_url,
                "http_status": str(res["http_status"]),
                "bytes": str(res["bytes"]) if dest_path.is_file() else "0",
                "sha256": res["sha256"] if dest_path.is_file() else "",
                "relative_path": str(dest_path.relative_to(paths["repo_root"])) if dest_path.is_file() else "",
                "event_kind": "stage4_locked_test_bookkeeping",
                "replaces_sha256": "",
                "notes": f"{note}{' [QUOTA_NOTICE_DISCARDED]' if exhausted else ''}{http_err_tag}",
            },
            secret_values=secret_values,
        )
        return res

    for ent in tw_plan:
        sym = ent["primary_symbol"]
        s_yr = ent["start_year"]
        e_yr = ent["end_year"]
        comp_files = 0
        if do_tw and not stats["stopped_by_wall_clock_budget"] and not stats["offline_dns_failure"]:
            for yr in range(s_yr, e_yr + 1):
                if time.monotonic() >= deadline - 5.0:
                    stats["stopped_by_wall_clock_budget"] = True
                    break
                dest = sealed_tw_dir / f"{sym}_{yr}.json"
                if dest.is_file() and dest.stat().st_size > 50:
                    stats["tw_fmsrfk_files_retained"] += 1
                    comp_files += 1
                    continue
                url = f"https://www.twse.com.tw/exchangeReport/FMSRFK?response=json&date={yr}0101&stockNo={urllib.parse.quote(sym)}"
                try:
                    res = _sealed_fetch(
                        "twse_taiwan",
                        url,
                        dest,
                        f"Stage 4 sealed TWSE locked-test FMSRFK {ent['entity_id']} ({yr}; {ent['tw_test_subset']}; sealed-no-peek)",
                        tw_pause,
                    )
                    if stats["offline_dns_failure"]:
                        break
                    stats["tw_fmsrfk_http_requests"] += 1
                    if res["http_status"] == 200 and dest.is_file():
                        doc = json.loads(dest.read_text(encoding="utf-8", errors="replace"))
                        if doc.get("stat") == "OK":
                            stats["tw_fmsrfk_files_fetched"] += 1
                            comp_files += 1
                        else:
                            dest.unlink(missing_ok=True)
                    else:
                        stats["tw_fmsrfk_errors"] += 1
                        dest.unlink(missing_ok=True)
                except (OSError, ValueError, RuntimeError):
                    stats["tw_fmsrfk_errors"] += 1
                    dest.unlink(missing_ok=True)
        else:
            comp_files = sum(
                1
                for yr in range(s_yr, e_yr + 1)
                if (sealed_tw_dir / f"{sym}_{yr}.json").is_file() and (sealed_tw_dir / f"{sym}_{yr}.json").stat().st_size > 50
            )

        planned_n = ent["planned_years_count"]
        b_stat = "complete" if comp_files >= planned_n else ("partial" if comp_files > 0 else "pending")
        if comp_files > 0:
            stats["tw_companies_with_files"] += 1
            if ent["tw_test_subset"] == "tw_test_b_sample":
                stats["tw_b_sample_with_files"] += 1
            else:
                stats["tw_a_extension_with_files"] += 1
        if b_stat == "complete":
            stats["tw_companies_fully_complete"] += 1
            if ent["tw_test_subset"] == "tw_test_b_sample":
                stats["tw_b_sample_fully_complete"] += 1
            else:
                stats["tw_a_extension_fully_complete"] += 1
        manifest_rows.append({
            "entity_id": ent["entity_id"],
            "jurisdiction_exchange": "TW",
            "primary_symbol": sym,
            "sampling_stratum_id": ent["sampling_stratum_id"],
            "side": "locked_test_company",
            "tw_test_subset": ent["tw_test_subset"],
            "planned_years": str(planned_n),
            "files_on_disk": str(comp_files),
            "bookkeeping_status": b_stat,
            "storage_subdir": "raw/stage4_locked_test_prices/twse_fmsrfk",
        })

    if do_us and us_plan and not stats["offline_dns_failure"]:
        av_remaining_live = av_quota["effective_remaining"]
        av_key = None
        for ent in us_plan:
            if time.monotonic() >= deadline - 15.0:
                stats["stopped_by_wall_clock_budget"] = True
                break
            sym = ent["primary_symbol"]
            adj_dest = sealed_av_dir / f"{sym}_monthly_adj.json"
            spl_dest = sealed_av_dir / f"{sym}_splits.json"
            need_adj = not (adj_dest.is_file() and adj_dest.stat().st_size > 0)
            need_spl = not (spl_dest.is_file() and spl_dest.stat().st_size > 0)
            needed = (1 if need_adj else 0) + (1 if need_spl else 0)
            if needed == 0:
                continue
            if av_remaining_live < needed:
                stats["av_stopped_quota"] = True
                if stats["av_requests_sent_now"] == 0 and stats["av_companies_newly_fetched"] == 0:
                    stats["av_failure_category"] = "pre_flight_quota_window_blocked"
                    stats["av_failure_reason"] = format_quota_window_refusal_message(
                        av_quota,
                        needed_calls=needed,
                        context="scale-up-fetch --locked-test-bookkeeping",
                    )
                break
            if av_key is None:
                av_key = read_secret_at_runtime(paths["secrets_dir"], registry["alpha_vantage"]["secret_file_name"])
            ok_pair = True
            if need_adj:
                adj_url = f"https://www.alphavantage.co/query?function=TIME_SERIES_MONTHLY_ADJUSTED&symbol={urllib.parse.quote(sym)}&apikey={urllib.parse.quote(av_key)}"
                res = _sealed_fetch(
                    "alpha_vantage",
                    adj_url,
                    adj_dest,
                    f"Stage 4 sealed AV locked-test {ent['entity_id']} (monthly_adj; sealed-no-peek)",
                    av_pause,
                    secret_values=(av_key,),
                )
                if stats["offline_dns_failure"]:
                    ok_pair = False
                    stats["av_failure_category"] = "offline_dns_failure"
                    stats["av_failure_reason"] = "Sealed AV monthly_adj failed with offline DNS error."
                    break
                av_remaining_live = max(0, av_remaining_live - 1)
                stats["av_requests_sent_now"] += 1
                if res.get("allowance_exhausted"):
                    stats["av_stopped_quota"] = True
                    stats["av_server_quota_error"] = True
                    stats["av_failure_category"] = "server_quota_notice"
                    stats["av_failure_reason"] = (
                        f"Sealed AV locked-test monthly_adj hit server quota notice after {stats['av_requests_sent_now']} AV call(s) "
                        f"({stats['av_companies_newly_fetched']} US entities completed): {res.get('allowance_exhausted')}"
                    )
                    ok_pair = False
                elif res["http_status"] != 200 or res.get("error") or res.get("host_refusal") or not adj_dest.is_file():
                    stats["av_server_http_error"] = True
                    stats["av_failure_category"] = "server_http_error"
                    err_detail = res.get("host_refusal") or res.get("error") or f"HTTP {res['http_status']}"
                    stats["av_failure_reason"] = (
                        f"Sealed AV locked-test monthly_adj failed after {stats['av_requests_sent_now']} AV call(s): {err_detail}"
                    )
                    ok_pair = False
            if ok_pair and need_spl:
                fetch_spl_http = True
                if adaptive_splits and adj_dest.is_file():
                    need_spl_http, spl_reason = resolve_adaptive_splits_from_monthly_file(adj_dest, spl_dest, sym)
                    if not need_spl_http:
                        stats["av_splits_calls_saved"] += 1
                        if spl_reason in ("provider_error_or_notice_skip_splits", "empty_monthly_series_skip_splits"):
                            stats["av_provider_no_data_companies"] += 1
                        fetch_spl_http = False
                if fetch_spl_http:
                    spl_url = f"https://www.alphavantage.co/query?function=SPLITS&symbol={urllib.parse.quote(sym)}&apikey={urllib.parse.quote(av_key)}"
                    res = _sealed_fetch(
                        "alpha_vantage",
                        spl_url,
                        spl_dest,
                        f"Stage 4 sealed AV locked-test {ent['entity_id']} (splits; sealed-no-peek)",
                        av_pause,
                        secret_values=(av_key,),
                    )
                    if stats["offline_dns_failure"]:
                        ok_pair = False
                        stats["av_failure_category"] = "offline_dns_failure"
                        stats["av_failure_reason"] = "Sealed AV splits failed with offline DNS error."
                        break
                    av_remaining_live = max(0, av_remaining_live - 1)
                    stats["av_requests_sent_now"] += 1
                    if res.get("allowance_exhausted"):
                        stats["av_stopped_quota"] = True
                        stats["av_server_quota_error"] = True
                        stats["av_failure_category"] = "server_quota_notice"
                        stats["av_failure_reason"] = (
                            f"Sealed AV locked-test splits hit server quota notice after {stats['av_requests_sent_now']} AV call(s) "
                            f"({stats['av_companies_newly_fetched']} US entities completed): {res.get('allowance_exhausted')}"
                        )
                        ok_pair = False
                    elif res["http_status"] != 200 or res.get("error") or res.get("host_refusal") or not spl_dest.is_file():
                        stats["av_server_http_error"] = True
                        stats["av_failure_category"] = "server_http_error"
                        err_detail = res.get("host_refusal") or res.get("error") or f"HTTP {res['http_status']}"
                        stats["av_failure_reason"] = (
                            f"Sealed AV locked-test splits failed after {stats['av_requests_sent_now']} AV call(s): {err_detail}"
                        )
                        ok_pair = False
            if ok_pair:
                stats["av_companies_newly_fetched"] += 1
            if stats["av_stopped_quota"] or stats["av_server_http_error"] or stats["offline_dns_failure"]:
                break

    manifest_rows_us = []
    seen_us_sample = sorted(
        [r for r in test_sample_rows if r.get("jurisdiction_exchange") == "US"],
        key=lambda r: (int(r.get("test_sample_priority_rank") or 999999), str(r.get("entity_id") or "")),
    )
    for r in seen_us_sample:
        sym = str(r.get("primary_symbol") or "").strip().upper()
        n_f, us_b_stat = _classify_us_sealed_bookkeeping_status(
            sealed_av_dir / f"{sym}_monthly_adj.json",
            sealed_av_dir / f"{sym}_splits.json",
        )
        manifest_rows_us.append({
            "entity_id": str(r.get("entity_id") or "").strip(),
            "jurisdiction_exchange": "US",
            "primary_symbol": sym,
            "sampling_stratum_id": str(r.get("sampling_stratum_id") or "").strip(),
            "side": "locked_test_company",
            "tw_test_subset": "us_test_sample",
            "planned_years": "2",
            "files_on_disk": str(n_f),
            "bookkeeping_status": us_b_stat,
            "storage_subdir": "raw/stage4_locked_test_prices/av_us",
        })

    all_manifest_rows = manifest_rows + manifest_rows_us
    manifest_cols = (
        "entity_id",
        "jurisdiction_exchange",
        "primary_symbol",
        "sampling_stratum_id",
        "side",
        "tw_test_subset",
        "planned_years",
        "files_on_disk",
        "bookkeeping_status",
        "storage_subdir",
    )
    manifest_path = paths["processed_dir"] / "stage4_locked_test_bookkeeping_manifest.tsv"
    _write_tsv(manifest_path, manifest_cols, all_manifest_rows)
    append_dataset_index_row(
        paths["dataset_index"],
        {
            "dataset_id": "stage4_locked_test_bookkeeping_manifest",
            "stage": "Stage 4 (locked-test-bookkeeping)",
            "relative_path": str(manifest_path.relative_to(paths["repo_root"])),
            "row_count": str(len(all_manifest_rows)),
            "sha256": sha256_file(manifest_path),
            "fetch_date": today_str,
            "keeping_class": "keep",
            "notes": "Metadata-only Stage 4 sealed locked_test_company bookkeeping manifest (zero prices, zero alignment, zero test evaluation)",
        },
    )

    post_train_audit = count_locked_test_files_on_disk(train_tw_dir, train_av_dir, entity_master_rows)
    if post_train_audit["locked_test_companies_touched"] > 0 or post_train_audit["unknown_symbols_on_disk"] > 0:
        raise LockViolationError(f"Post-fetch train-side lock audit failed: {post_train_audit}")
    post_sealed_audit = count_sealed_locked_test_files_on_disk(sealed_tw_dir, sealed_av_dir, entity_master_rows)
    if post_sealed_audit["train_companies_touched"] > 0 or post_sealed_audit["unknown_symbols_on_disk"] > 0:
        raise LockViolationError(f"Post-fetch sealed-test lock audit failed: {post_sealed_audit}")

    stats["elapsed_wall_clock_seconds"] = round(time.monotonic() - t0, 2)
    stats["train_dir_locked_test_touched"] = post_train_audit["locked_test_companies_touched"]
    stats["sealed_dir_train_touched"] = post_sealed_audit["train_companies_touched"]
    stats["sealed_tw_companies_on_disk"] = post_sealed_audit["sealed_tw_companies_on_disk"]
    stats["sealed_us_companies_on_disk"] = post_sealed_audit["sealed_us_companies_on_disk"]
    stats["av_quota_window_after"] = (
        inspect_source_quota_window(
            paths["download_index"],
            "alpha_vantage",
            safe_cap=AV_DAILY_SAFE_CAP,
            window_hours=ALPHA_VANTAGE_ROLLING_WINDOW_HOURS,
            url_substring="/query?",
        )
        if do_us
        else av_quota
    )
    if stats["offline_dns_failure"]:
        lt_status, lt_rc = "offline_stopped", 1
    elif stats["av_server_quota_error"]:
        lt_status, lt_rc = "failed_av_server_quota_notice", 1
    elif stats["av_server_http_error"]:
        lt_status, lt_rc = "failed_av_http_error", 1
    elif stats["av_failure_category"] == "pre_flight_quota_window_blocked":
        lt_status, lt_rc = "refused_av_quota_window", 2
    elif stats["av_stopped_quota"]:
        lt_status, lt_rc = "quota_guarded", 0
    else:
        lt_status, lt_rc = "ok", 0
    stats["status"] = lt_status

    master_seed = str(config.get("decisions", {}).get("G2-02_frozen_test_side_draw", {}).get("master_seed") or config.get("seed", "20261211"))
    g2_param_path = paths["pipeline_dir"] / "gate2_parameters_v1.json"
    rec = build_run_record_dict(
        segment="scale-up-fetch",
        argv=argv,
        seed_text=master_seed,
        repo_root=paths["repo_root"],
        input_paths=(em_path, nested_test_path, test_sample_path),
        output_paths=(manifest_path,),
        parameters_file=g2_param_path if g2_param_path.is_file() else None,
        summary=stats,
    )
    write_run_record(paths["run_records_dir"] / "scale-up-fetch_locked_test_run_record.json", rec)
    print(format_safe_aggregate_summary({
        "segment": "scale-up-fetch",
        "mode": "locked_test_bookkeeping",
        "status": lt_status,
        "tw_test_mode": tw_test_mode,
        "elapsed_wall_clock_seconds": stats["elapsed_wall_clock_seconds"],
        "requests_sent": stats["requests_sent"],
        "tw_fmsrfk_files_fetched": stats["tw_fmsrfk_files_fetched"],
        "tw_fmsrfk_files_retained": stats["tw_fmsrfk_files_retained"],
        "tw_companies_with_files": stats["tw_companies_with_files"],
        "tw_b_sample_with_files": stats["tw_b_sample_with_files"],
        "tw_a_extension_with_files": stats["tw_a_extension_with_files"],
        "tw_companies_fully_complete": stats["tw_companies_fully_complete"],
        "tw_b_sample_fully_complete": stats["tw_b_sample_fully_complete"],
        "tw_a_extension_fully_complete": stats["tw_a_extension_fully_complete"],
        "sealed_tw_companies_on_disk": stats["sealed_tw_companies_on_disk"],
        "sealed_us_companies_on_disk": stats["sealed_us_companies_on_disk"],
        "av_requests_sent_now": stats["av_requests_sent_now"],
        "av_splits_calls_saved": stats["av_splits_calls_saved"],
        "av_provider_no_data_companies": stats["av_provider_no_data_companies"],
        "adaptive_splits": adaptive_splits,
        "av_companies_newly_fetched": stats["av_companies_newly_fetched"],
        "av_failure_category": stats["av_failure_category"],
        "train_dir_locked_test_touched": stats["train_dir_locked_test_touched"],
        "sealed_dir_train_touched": stats["sealed_dir_train_touched"],
        "stopped_by_wall_clock_budget": stats["stopped_by_wall_clock_budget"],
    }))
    if lt_rc != 0:
        fail_reason = stats["av_failure_reason"] or f"scale-up-fetch --locked-test-bookkeeping failed with status={lt_status}"
        tag = "refused" if lt_rc == 2 else "error"
        print(f"{tag}\t{fail_reason}", file=sys.stderr)
        write_error_run_record(
            paths["run_records_dir"],
            segment="scale-up-fetch",
            argv=argv,
            seed_text=master_seed,
            repo_root=paths["repo_root"],
            exit_code=lt_rc,
            error_reason=fail_reason,
            parameters_file=g2_param_path if g2_param_path.is_file() else None,
            input_paths=(em_path, nested_test_path, test_sample_path),
            extra_summary={
                "mode": "locked_test_bookkeeping",
                "failure_category": stats["av_failure_category"] or lt_status,
                "av_quota_window": stats["av_quota_window_after"],
                "requests_sent": stats["requests_sent"],
                "av_requests_sent_now": stats["av_requests_sent_now"],
                "av_companies_newly_fetched": stats["av_companies_newly_fetched"],
            },
        )
        config["_error_record_written"] = True
        return lt_rc
    return 0


def run_scale_up_fetch(paths, config, argv, confirm_fn=None):
    """Stage 4 Option A `scale-up-fetch`: time-bounded (< 1 hour), retain-by-default free open data collection across verified primary government/central-bank/multilateral sources, verified academic datasets, full-market TWSE `MI_INDEX` closes + `BWIBBU_d` valuations (reusing exact discovered trading dates), wider TWSE `FMSRFK` training-side price histories, and quota-guarded free AV S00 pulls."""
    if config.get("locked_test_bookkeeping", False):
        return _run_scale_up_locked_test_bookkeeping(paths, config, argv)
    err = _check_gate2_config_present(config)
    g2_scope = config.get("decisions", {}).get("G2-01_stage4_scope_and_constraints", {})
    max_runtime_sec = int(config.get("max_runtime_seconds") or g2_scope.get("max_wall_clock_seconds", DEFAULT_MAX_RUNTIME_SECONDS))
    if max_runtime_sec > 3_540:
        max_runtime_sec = 3_540  # Never exceed 59 minutes (strictly under student's 60-minute cap!)

    source_filter = set(config.get("sources") or [])
    skip_limited = bool(config.get("skip_limited_apis", False)) or (
        bool(source_filter) and "alpha_vantage" not in source_filter
    )
    do_tw_scale4 = (not source_filter) or ("twse_taiwan" in source_filter)
    g2_us = config.get("decisions", {}).get("G2-06_us_train_expansion", {})
    cfg_max_us = (
        config.get("max_us_companies")
        if (config.get("_max_us_companies_explicit", True) and config.get("max_us_companies") is not None)
        else g2_us.get("max_us_companies")
    )
    cfg_exp_add = config.get("exploration_target_add") or g2_us.get("exploration_target_add")
    cfg_s00_add = config.get("s00_target_add") or g2_us.get("s00_target_add")
    exp_sid = str(
        config.get("us_exploration_stratum")
        or g2_us.get("exploration_stratum_id", "")
    ).strip()
    adaptive_splits = bool(config.get("adaptive_splits", False))

    if config.get("dry_run", False):
        av_q = inspect_source_quota_window(
            paths["download_index"],
            "alpha_vantage",
            safe_cap=AV_DAILY_SAFE_CAP,
            window_hours=ALPHA_VANTAGE_ROLLING_WINDOW_HOURS,
            url_substring="/query?",
        )
        planned_macro_specs = [sp for sp in STAGE4_OPEN_MACRO_SPECS if (not source_filter or sp["source_id"] in source_filter)]
        preview_plan = None
        if (not skip_limited) and exp_sid:
            if exp_sid == "S00_very_complete":
                print("refused\texploration_stratum_id must select a non-VC exploration stratum, not S00_very_complete")
                return 2
            em_path = paths["processed_dir"] / "locks" / "entity_master_v1.tsv"
            nested_train_path = paths["processed_dir"] / "stage3_nested_draw_order_train.tsv"
            if em_path.is_file() and nested_train_path.is_file():
                with open(em_path, encoding="utf-8", newline="") as fh:
                    entity_master_rows = list(csv.DictReader(fh, delimiter="\t"))
                with open(nested_train_path, encoding="utf-8", newline="") as fh:
                    nested_train_rows = list(csv.DictReader(fh, delimiter="\t"))
                fetched_us_syms = _scan_fetched_us_symbols(paths["raw_dir"] / "stage3_prices" / "av_us")
                cap_preview = int(cfg_max_us) if cfg_max_us is not None else (18 if adaptive_splits else (AV_DAILY_SAFE_CAP // 2))
                exp_preview = int(cfg_exp_add) if cfg_exp_add is not None else (4 if adaptive_splits else 3)
                s00_preview = int(cfg_s00_add) if cfg_s00_add is not None else (14 if adaptive_splits else 9)
                try:
                    preview_plan = plan_stage4_us_train_expansion(
                        nested_train_rows,
                        entity_master_rows,
                        fetched_us_syms,
                        s00_target_add=s00_preview,
                        exploration_stratum_id=exp_sid,
                        exploration_target_add=exp_preview,
                        max_us_companies=cap_preview,
                    )
                except ValueError as exc:
                    print(f"refused\t{exc}")
                    return 2

        print("segment\tscale-up-fetch\tmode\tdry-run")
        print(f"config_status\t{'valid_frozen_gate2' if not err else err}")
        print(f"max_runtime_seconds\t{max_runtime_sec}")
        print(f"planned_open_macro_and_academic_datasets\t{len(planned_macro_specs)}")
        print(f"planned_twse_mi_index_months\t{len(enumerate_months_inclusive(MI_INDEX_START_MONTH, WINDOW_END_MONTH)) if do_tw_scale4 else 0}")
        print(f"planned_twse_bwibbu_months\t{len(enumerate_months_inclusive(BWIBBU_START_MONTH, WINDOW_END_MONTH)) if do_tw_scale4 else 0}")
        w1_mode = "wave1_only" if config.get("wave1_only") else "wave1_plus_wave2_round_robin"
        print(f"planned_twse_fmsrfk_expansion\t{'disabled_by_source_filter' if not do_tw_scale4 else f'S03+S05 pre-2019 >=30 fill (S05 buffer +4), mode={w1_mode}'}")
        print(f"skip_limited_apis\t{skip_limited}")
        if preview_plan is not None:
            n_s00_preview = sum(1 for r in preview_plan if r.get("expansion_role") == "us_s00_vc")
            n_exp_preview = sum(1 for r in preview_plan if r.get("expansion_role") == "us_exploration")
            exp_share_preview = (n_exp_preview / len(preview_plan)) if preview_plan else 0.0
            _print_av_quota_window_dry_run_lines(av_q, needed_calls=2)
            print(f"adaptive_splits\t{adaptive_splits}")
            print(f"planned_us_exploration_stratum\t{exp_sid}")
            print(f"planned_us_next_full_day_total\t{len(preview_plan)}")
            print(f"planned_us_next_full_day_s00\t{n_s00_preview}")
            print(f"planned_us_next_full_day_exploration\t{n_exp_preview}")
            print(f"planned_us_next_full_day_exploration_share\t{exp_share_preview:.4f}")
        elif not skip_limited:
            _print_av_quota_window_dry_run_lines(av_q, needed_calls=2)
        print("requests_sent\t0")
        return 0

    if err:
        print(f"refused\tscale-up-fetch cannot run: {err}")
        return 2

    em_path = paths["processed_dir"] / "locks" / "entity_master_v1.tsv"
    nested_train_path = paths["processed_dir"] / "stage3_nested_draw_order_train.tsv"
    if not em_path.is_file() or not nested_train_path.is_file():
        print("refused\tMissing entity_master_v1.tsv or stage3_nested_draw_order_train.tsv")
        return 2

    with open(em_path, encoding="utf-8", newline="") as fh:
        entity_master_rows = list(csv.DictReader(fh, delimiter="\t"))
    with open(nested_train_path, encoding="utf-8", newline="") as fh:
        nested_train_rows = list(csv.DictReader(fh, delimiter="\t"))

    raw_stage3 = paths["raw_dir"] / "stage3_prices"
    tw_fms_dir = raw_stage3 / "twse_fmsrfk"
    av_us_dir = raw_stage3 / "av_us"
    mi_index_dir = paths["raw_dir"] / "stage4_tw_mi_index"
    bwibbu_dir = paths["raw_dir"] / "stage4_tw_valuations"
    mi_index_dir.mkdir(parents=True, exist_ok=True)
    bwibbu_dir.mkdir(parents=True, exist_ok=True)
    tw_fms_dir.mkdir(parents=True, exist_ok=True)

    # Pre-fetch fail-closed lock audit
    pre_audit = count_locked_test_files_on_disk(tw_fms_dir, av_us_dir, entity_master_rows)
    if pre_audit["locked_test_companies_touched"] > 0 or pre_audit["unknown_symbols_on_disk"] > 0:
        raise LockViolationError(f"Pre-fetch lock audit failed: {pre_audit}")

    # Verify every single source (and origin provider for dbnomics mirrors) is allowed in Source registry.tsv
    registry = load_source_registry(paths["source_registry"])
    for spec in STAGE4_OPEN_MACRO_SPECS:
        sid = spec["source_id"]
        if sid not in registry:
            print(f"refused\tSource {sid} missing from Source registry.tsv")
            return 2
        if sid == "dbnomics":
            origin_sid = spec.get("origin_source_id", "")
            origin_row = registry.get(origin_sid)
            if origin_sid not in registry:
                print(f"refused\tDBnomics spec {spec['fetch_id']} missing valid origin_source_id={origin_sid!r}")
                return 2
            ref_db = check_data_fetch_allowed(registry["dbnomics"], will_write_raw_to_disk=True, origin_row=origin_row)
            if ref_db:
                print(f"refused\tDBnomics/origin check for {spec['fetch_id']} failed: {'; '.join(ref_db)}")
                return 2
        else:
            refusals = check_data_fetch_allowed(registry[sid], will_write_raw_to_disk=True)
            if refusals:
                print(f"refused\tSource {sid} not permitted: {'; '.join(refusals)}")
                return 2
    tw_ref = check_data_fetch_allowed(registry["twse_taiwan"], will_write_raw_to_disk=True)
    if tw_ref:
        print(f"refused\tSource twse_taiwan not permitted: {'; '.join(tw_ref)}")
        return 2

    fp_mod = load_fetch_pages_module(paths["fetch_pages_script"])
    last_host_ts = {}
    t0 = time.monotonic()
    deadline = t0 + max_runtime_sec
    min_disk_gb = float(config.get("min_free_disk_gb", DEFAULT_MIN_FREE_DISK_GB))
    max_bytes = int(config.get("max_bytes", STAGE4_MAX_BYTES))

    def _pace(host_key, min_pause):
        if host_key in last_host_ts:
            wait = compute_wait_seconds_reusing_fetch_pages(fp_mod, time.monotonic(), last_host_ts[host_key], min_pause)
            if wait > 0.0:
                time.sleep(wait)

    def _fetch_logged(source_id, url, dest_path, note, min_pause):
        quota_err = check_daily_request_limit_available(registry.get(source_id), paths["download_index"])
        if quota_err:
            raise RuntimeError(f"Refused {source_id}: {quota_err}")
        host_key = source_id
        _pace(host_key, min_pause)
        res = fetch_url_bounded(
            url,
            dest_path,
            max_bytes=max_bytes,
            min_free_disk_gb=min_disk_gb,
            fetch_pages_module=fp_mod,
        )
        err_msg = str(res.get("error") or "")
        if res.get("http_status") == 0 and ("Temporary failure in name resolution" in err_msg or "gaierror" in err_msg):
            raise ConnectionError(f"offline_dns_failure:{source_id}:{err_msg}")
        last_host_ts[host_key] = time.monotonic()
        append_download_index_row(
            paths["download_index"],
            {
                "source_id": source_id,
                "redacted_url": res["redacted_url"],
                "requested_at": datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z"),
                "http_status": str(res["http_status"]),
                "bytes": str(res["bytes"]),
                "sha256": res["sha256"],
                "relative_path": str(dest_path.relative_to(paths["repo_root"])) if Path(dest_path).is_file() and res.get("http_status") == 200 and not err_msg else "",
                "event_kind": "fetch",
                "replaces_sha256": "",
                "notes": note if not err_msg else f"{note} [ERROR:{err_msg}]",
            },
        )
        return res

    av_quota_start = inspect_source_quota_window(
        paths["download_index"],
        "alpha_vantage",
        safe_cap=AV_DAILY_SAFE_CAP,
        window_hours=ALPHA_VANTAGE_ROLLING_WINDOW_HOURS,
        url_substring="/query?",
    )
    stats = {
        "max_runtime_seconds": max_runtime_sec,
        "macro_and_academic_fetched": 0,
        "macro_and_academic_retained": 0,
        "macro_and_academic_failed": 0,
        "macro_failed_ids": [],
        "mi_index_months_fetched": 0,
        "mi_index_months_retained": 0,
        "mi_index_months_failed": 0,
        "mi_index_http_requests": 0,
        "bwibbu_months_fetched": 0,
        "bwibbu_months_retained": 0,
        "bwibbu_months_failed": 0,
        "bwibbu_http_requests": 0,
        "tw_fmsrfk_companies_newly_fetched": 0,
        "tw_fmsrfk_wave1_companies_completed": 0,
        "tw_fmsrfk_wave2_companies_completed": 0,
        "tw_fmsrfk_files_fetched": 0,
        "tw_fmsrfk_files_retained": 0,
        "tw_fmsrfk_http_requests": 0,
        "tw_fmsrfk_errors": 0,
        "wave1_only": bool(config.get("wave1_only", False)),
        "skip_limited_apis": skip_limited,
        "av_daily_used_before": av_quota_start["effective_used"],
        "av_quota_window_before": av_quota_start,
        "av_quota_window_after": None,
        "adaptive_splits": adaptive_splits,
        "av_requests_sent_now": 0,
        "av_splits_calls_saved": 0,
        "av_provider_no_data_companies": 0,
        "av_fetch_rc": 0,
        "av_failure_category": "",
        "av_failure_reason": "",
        "av_companies_newly_fetched": 0,
        "av_note": "",
        "hf_data_library_requests_sent": 0,
        "offline_dns_failure": False,
        "stopped_by_wall_clock_budget": False,
        "requests_sent": 0,
    }

    # --- PHASE 1: Free Primary Fed Board, Taiwan CBC, OECD, IMF/PCPS, Treasury, ECB, Academic Datasets (~1-2 min) ---
    for spec in STAGE4_OPEN_MACRO_SPECS:
        if source_filter and spec["source_id"] not in source_filter:
            continue
        if time.monotonic() >= deadline - 10.0:
            stats["stopped_by_wall_clock_budget"] = True
            break
        dest = paths["raw_dir"] / spec["rel_subpath"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.is_file() and dest.stat().st_size > 200:
            stats["macro_and_academic_retained"] += 1
            continue
        min_p = float(registry[spec["source_id"]].get("min_pause_seconds", 1.5))
        try:
            res = _fetch_logged(spec["source_id"], spec["url"], dest, f"Stage 4 Option A {spec['fetch_id']}: {spec['description']}", min_p)
            stats["requests_sent"] += 1
            if res["http_status"] == 200 and res["bytes"] > 200:
                stats["macro_and_academic_fetched"] += 1
            else:
                stats["macro_and_academic_failed"] += 1
                stats["macro_failed_ids"].append(spec["fetch_id"])
                dest.unlink(missing_ok=True)
        except ConnectionError as exc:
            stats["offline_dns_failure"] = True
            stats["macro_and_academic_failed"] += 1
            stats["macro_failed_ids"].append(f"{spec['fetch_id']}:offline")
            break
        except (OSError, ValueError, RuntimeError) as exc:
            stats["macro_and_academic_failed"] += 1
            stats["macro_failed_ids"].append(f"{spec['fetch_id']}:{type(exc).__name__}")
            dest.unlink(missing_ok=True)

    # --- PHASE 2: TWSE MI_INDEX Full-Market Month-End Closing Prices (2004-02..2026-11) ---
    # Also discovers the EXACT month-end trading date YYYYMMDD for every month so Phase 3 BWIBBU_d wastes zero holiday retries!
    tw_pause = float(registry["twse_taiwan"].get("min_pause_seconds", 2.0))
    mi_months = enumerate_months_inclusive(MI_INDEX_START_MONTH, WINDOW_END_MONTH)
    discovered_month_end_dates = {}

    if do_tw_scale4 and not stats["offline_dns_failure"]:
        for ym in mi_months:
            if time.monotonic() >= deadline - 15.0:
                stats["stopped_by_wall_clock_budget"] = True
                break
            out_p = mi_index_dir / f"mi_index_{ym.replace('-', '')}.json"
            if out_p.is_file() and out_p.stat().st_size > 1000:
                stats["mi_index_months_retained"] += 1
                try:
                    cached_doc = json.loads(out_p.read_text(encoding="utf-8", errors="replace"))
                    dt_c = str(cached_doc.get("date") or "").strip()
                    if len(dt_c) == 8 and dt_c.isdigit():
                        discovered_month_end_dates[ym] = dt_c
                except (OSError, ValueError, RuntimeError):
                    pass
                continue
            found_ok = False
            for cand_dt in month_end_weekday_candidates(ym, max_candidates=10):
                if time.monotonic() >= deadline - 15.0:
                    stats["stopped_by_wall_clock_budget"] = True
                    break
                url = f"https://www.twse.com.tw/rwd/zh/afterTrading/MI_INDEX?date={cand_dt}&type=ALLBUT0999&response=json"
                tmp_p = mi_index_dir / f"_tmp_mi_{cand_dt}.json"
                try:
                    res = _fetch_logged("twse_taiwan", url, tmp_p, f"Stage 4 TWSE MI_INDEX month-end close panel {ym} (date={cand_dt})", tw_pause)
                    stats["requests_sent"] += 1
                    stats["mi_index_http_requests"] += 1
                    if res["http_status"] == 200 and tmp_p.is_file():
                        doc = json.loads(tmp_p.read_text(encoding="utf-8", errors="replace"))
                        stocks, _ = parse_twse_mi_index_payload(doc)
                        if len(stocks) > 0:
                            tmp_p.replace(out_p)
                            discovered_month_end_dates[ym] = cand_dt
                            stats["mi_index_months_fetched"] += 1
                            found_ok = True
                            break
                except ConnectionError:
                    stats["offline_dns_failure"] = True
                    break
                except (OSError, ValueError, RuntimeError):
                    pass
                finally:
                    tmp_p.unlink(missing_ok=True)
            if stats["offline_dns_failure"]:
                break
            if not found_ok and not stats["stopped_by_wall_clock_budget"]:
                stats["mi_index_months_failed"] += 1

    # --- PHASE 3: TWSE BWIBBU_d Full-Market Monthly Valuation Panel (2005-09..2026-11), reusing exact MI_INDEX dates ---
    bwibbu_months = enumerate_months_inclusive(BWIBBU_START_MONTH, WINDOW_END_MONTH)
    if do_tw_scale4 and not stats["offline_dns_failure"]:
        for ym in bwibbu_months:
            if time.monotonic() >= deadline - 15.0:
                stats["stopped_by_wall_clock_budget"] = True
                break
            out_p = bwibbu_dir / f"bwibbu_{ym.replace('-', '')}.json"
            if out_p.is_file() and out_p.stat().st_size > 500:
                stats["bwibbu_months_retained"] += 1
                continue
            cands = []
            if ym in discovered_month_end_dates:
                cands.append(discovered_month_end_dates[ym])
            for c in month_end_weekday_candidates(ym, max_candidates=10):
                if c not in cands:
                    cands.append(c)
            found_ok = False
            for cand_dt in cands:
                if time.monotonic() >= deadline - 15.0:
                    stats["stopped_by_wall_clock_budget"] = True
                    break
                url = f"https://www.twse.com.tw/exchangeReport/BWIBBU_d?response=json&date={cand_dt}&selectType=ALL"
                tmp_p = bwibbu_dir / f"_tmp_bwibbu_{cand_dt}.json"
                try:
                    res = _fetch_logged("twse_taiwan", url, tmp_p, f"Stage 4 TWSE BWIBBU_d valuation panel {ym} (date={cand_dt})", tw_pause)
                    stats["requests_sent"] += 1
                    stats["bwibbu_http_requests"] += 1
                    if res["http_status"] == 200 and tmp_p.is_file():
                        doc = json.loads(tmp_p.read_text(encoding="utf-8", errors="replace"))
                        if doc.get("stat") == "OK" and len(doc.get("data") or []) > 0:
                            tmp_p.replace(out_p)
                            stats["bwibbu_months_fetched"] += 1
                            found_ok = True
                            break
                except ConnectionError:
                    stats["offline_dns_failure"] = True
                    break
                except (OSError, ValueError, RuntimeError):
                    pass
                finally:
                    tmp_p.unlink(missing_ok=True)
            if stats["offline_dns_failure"]:
                break
            if not found_ok and not stats["stopped_by_wall_clock_budget"]:
                stats["bwibbu_months_failed"] += 1

    # --- PHASE 4: Free Uncapped TWSE FMSRFK Training-Side Expansion (strictly side=='train_company') ---
    fetched_tw_syms = {p.stem.split("_")[0].strip().upper() for p in tw_fms_dir.glob("*.json")}
    g2_tw = config["decisions"].get("G2-05_twse_train_fmsrfk_expansion", {})
    expansion_queue = (
        plan_stage4_tw_train_expansion(
            nested_train_rows,
            fetched_tw_syms,
            target_pre19_per_stratum=30,
            delisted_pre19_buffer=4,
            target_total_per_stratum=int(g2_tw.get("target_total_per_stratum", 80)),
            wave1_only=bool(config.get("wave1_only", False)),
        )
        if (do_tw_scale4 and not stats["offline_dns_failure"])
        else []
    )
    tw_start_floor = int(config.get("tw_start_year", 2004))

    for ent in expansion_queue:
        if stats["offline_dns_failure"]:
            break
        if time.monotonic() >= deadline - 20.0:
            stats["stopped_by_wall_clock_budget"] = True
            break
        if ent.get("side") != "train_company":
            raise LockViolationError(f"Non-train entity {ent.get('entity_id')} entered Stage 4 TWSE fetch!")
        sym = ent["primary_symbol"].strip().upper()
        ipo_y = int(ent["ipo_date"][:4]) if len(ent.get("ipo_date", "")) >= 4 and ent["ipo_date"][:4].isdigit() else tw_start_floor
        del_y = int(ent["delisting_date"][:4]) if len(ent.get("delisting_date", "")) >= 4 and ent["delisting_date"][:4].isdigit() else 2026
        s_yr = max(tw_start_floor, ipo_y)
        e_yr = min(2026, del_y)
        if e_yr < s_yr:
            continue
        est_sec = (e_yr - s_yr + 1) * (tw_pause + 0.5)
        if (time.monotonic() + est_sec) > deadline:
            stats["stopped_by_wall_clock_budget"] = True
            break

        comp_ok_files = 0
        for yr in range(s_yr, e_yr + 1):
            if time.monotonic() >= deadline - 5.0:
                stats["stopped_by_wall_clock_budget"] = True
                break
            dest = tw_fms_dir / f"{sym}_{yr}.json"
            if dest.is_file() and dest.stat().st_size > 50:
                stats["tw_fmsrfk_files_retained"] += 1
                comp_ok_files += 1
                continue
            url = f"https://www.twse.com.tw/exchangeReport/FMSRFK?response=json&date={yr}0101&stockNo={sym}"
            try:
                res = _fetch_logged("twse_taiwan", url, dest, f"Stage 4 TWSE train {ent['entity_id']} FMSRFK {yr}", tw_pause)
                stats["requests_sent"] += 1
                stats["tw_fmsrfk_http_requests"] += 1
                if res["http_status"] == 200 and dest.is_file():
                    doc = json.loads(dest.read_text(encoding="utf-8", errors="replace"))
                    if doc.get("stat") == "OK":
                        stats["tw_fmsrfk_files_fetched"] += 1
                        comp_ok_files += 1
                    else:
                        dest.unlink(missing_ok=True)
                else:
                    stats["tw_fmsrfk_errors"] += 1
                    dest.unlink(missing_ok=True)
            except ConnectionError:
                stats["offline_dns_failure"] = True
                stats["tw_fmsrfk_errors"] += 1
                break
            except (OSError, ValueError, RuntimeError):
                stats["tw_fmsrfk_errors"] += 1
                dest.unlink(missing_ok=True)

        if comp_ok_files > 0:
            stats["tw_fmsrfk_companies_newly_fetched"] += 1
            if ent.get("expansion_wave") == "wave1_pre19_n_min_fill":
                stats["tw_fmsrfk_wave1_companies_completed"] += 1
            else:
                stats["tw_fmsrfk_wave2_companies_completed"] += 1

    # --- PHASE 5: Free Alpha Vantage controlled US expansion (skipped under --skip-limited-apis; guarded <= 24/rolling-24h) ---
    av_rc = 0
    av_quota_phase5 = inspect_source_quota_window(
        paths["download_index"],
        "alpha_vantage",
        safe_cap=AV_DAILY_SAFE_CAP,
        window_hours=ALPHA_VANTAGE_ROLLING_WINDOW_HOURS,
        url_substring="/query?",
    )
    av_used_now = av_quota_phase5["effective_used"]
    av_rem = av_quota_phase5["effective_remaining"]
    requested_cap = int(cfg_max_us) if cfg_max_us is not None else (18 if adaptive_splits else (AV_DAILY_SAFE_CAP // 2))
    if skip_limited:
        stats["av_note"] = "Skipped limited API calls (--skip-limited-apis / source filter): 0 Alpha Vantage requests sent."
    elif stats["offline_dns_failure"]:
        av_rc = 1
        stats["av_fetch_rc"] = 1
        stats["av_failure_category"] = "offline_dns_failure"
        stats["av_failure_reason"] = "Skipped Phase 5 Alpha Vantage due to offline DNS failure in earlier phase."
        stats["av_note"] = stats["av_failure_reason"]
    elif requested_cap == 0:
        stats["av_note"] = "Skipped Phase 5 Alpha Vantage (--max-us-companies 0): 0 AV requests sent."
    elif not exp_sid:
        av_rc = 2
        stats["av_fetch_rc"] = 2
        stats["av_failure_category"] = "missing_exploration_stratum"
        stats["av_failure_reason"] = "Refused blind US Batch-1 fallback (DEF-24): specify --us-exploration-stratum to authorize Step 6b Alpha Vantage calls."
        stats["av_note"] = stats["av_failure_reason"]
    elif av_rem < 2:
        av_rc = 2
        stats["av_fetch_rc"] = 2
        stats["av_failure_category"] = "pre_flight_quota_window_blocked"
        stats["av_failure_reason"] = format_quota_window_refusal_message(
            av_quota_phase5,
            needed_calls=2,
            context="scale-up-fetch Phase 5",
        )
        stats["av_note"] = stats["av_failure_reason"]
    elif time.monotonic() < deadline - 30.0:
        default_cap = min(av_rem, 18) if adaptive_splits else (av_rem // 2)
        max_us_today = min(av_rem, requested_cap)
        fetched_us_syms = _scan_fetched_us_symbols(av_us_dir)
        exp_target = int(cfg_exp_add) if cfg_exp_add is not None else min(4 if adaptive_splits else 3, max_us_today)
        s00_target = int(cfg_s00_add) if cfg_s00_add is not None else (14 if adaptive_splits else max(0, min(9, max_us_today - exp_target)))
        us_plan = plan_stage4_us_train_expansion(
            nested_train_rows,
            entity_master_rows,
            fetched_us_syms,
            s00_target_add=s00_target,
            exploration_stratum_id=exp_sid,
            exploration_target_add=exp_target,
            max_us_companies=max_us_today,
        )
        g1_path = paths["pipeline_dir"] / (
            "gate1_parameters_v4.json"
            if (paths["pipeline_dir"] / "gate1_parameters_v4.json").is_file()
            else (
                "gate1_parameters_v3.json"
                if (paths["pipeline_dir"] / "gate1_parameters_v3.json").is_file()
                else "gate1_parameters_v1.json"
            )
        )
        if g1_path.is_file() and us_plan:
            g1_doc = json.loads(g1_path.read_text(encoding="utf-8"))
            av_cfg = dict(config)
            av_cfg["decisions"] = g1_doc["decisions"]
            av_cfg["frozen"] = True
            av_cfg["sources"] = ["alpha_vantage"]
            av_cfg["entities"] = [r["entity_id"] for r in us_plan]
            av_cfg["max_tw_companies"] = 0
            av_cfg["max_us_companies"] = len(us_plan)
            av_cfg["adaptive_splits"] = adaptive_splits
            av_cfg["_config_file"] = str(g1_path)
            av_cfg["_suppress_error_run_record"] = True
            av_rc = run_fetch_batch_1(paths, av_cfg, argv, confirm_fn=confirm_fn)
            av_after_q = inspect_source_quota_window(
                paths["download_index"],
                "alpha_vantage",
                safe_cap=AV_DAILY_SAFE_CAP,
                window_hours=ALPHA_VANTAGE_ROLLING_WINDOW_HOURS,
                url_substring="/query?",
            )
            newly_fetched = len(_scan_fetched_us_symbols(av_us_dir) - fetched_us_syms)
            stats["av_fetch_rc"] = av_rc
            stats["av_quota_window_after"] = av_after_q
            stats["av_companies_newly_fetched"] = newly_fetched
            stats["av_failure_category"] = str(av_cfg.get("_last_error_category") or "")
            stats["av_failure_reason"] = str(av_cfg.get("_last_error_reason") or "")
            b1_rec_path = paths["run_records_dir"] / "fetch_batch_1_run_record.json"
            if b1_rec_path.is_file():
                try:
                    b1_rec = json.loads(b1_rec_path.read_text(encoding="utf-8"))
                    b1_sum = b1_rec.get("summary") or {}
                    stats["av_requests_sent_now"] = int(b1_sum.get("us_av_calls_sent_now") or 0)
                    stats["av_splits_calls_saved"] = int(b1_sum.get("us_splits_calls_saved") or 0)
                    stats["av_provider_no_data_companies"] = int(b1_sum.get("us_provider_no_data_skipped") or 0)
                except (OSError, ValueError):
                    stats["av_requests_sent_now"] = max(0, av_after_q["effective_used"] - av_used_now)
            else:
                stats["av_requests_sent_now"] = max(0, av_after_q["effective_used"] - av_used_now)
            stats["requests_sent"] += stats["av_requests_sent_now"]
            stats["av_note"] = (
                f"Pulled {newly_fetched}/{len(us_plan)} planned US companies (+S00 + {exp_sid}) using remaining {av_rem} calls (av_rc={av_rc})."
            )
    if stats["av_quota_window_after"] is None:
        stats["av_quota_window_after"] = inspect_source_quota_window(
            paths["download_index"],
            "alpha_vantage",
            safe_cap=AV_DAILY_SAFE_CAP,
            window_hours=ALPHA_VANTAGE_ROLLING_WINDOW_HOURS,
            url_substring="/query?",
        )

    # Post-fetch fail-closed lock audit
    post_audit = count_locked_test_files_on_disk(tw_fms_dir, av_us_dir, entity_master_rows)
    if post_audit["locked_test_companies_touched"] > 0 or post_audit["unknown_symbols_on_disk"] > 0:
        raise LockViolationError(f"Post-fetch lock audit failed: {post_audit}")

    stats["elapsed_wall_clock_seconds"] = round(time.monotonic() - t0, 2)
    stats["dynamically_counted_tw_companies_on_disk"] = post_audit["tw_companies_on_disk"]
    stats["dynamically_counted_us_companies_on_disk"] = post_audit["us_companies_on_disk"]
    stats["locked_test_companies_touched"] = post_audit["locked_test_companies_touched"]
    stats["unknown_symbols_on_disk"] = post_audit["unknown_symbols_on_disk"]
    stats["mi_index_total_months_on_disk"] = len(list(mi_index_dir.glob("mi_index_*.json")))
    stats["bwibbu_total_months_on_disk"] = len(list(bwibbu_dir.glob("bwibbu_*.json")))
    open_status = (
        "ok"
        if av_rc == 0
        else (
            "refused_av_quota_window"
            if stats["av_failure_category"] == "pre_flight_quota_window_blocked"
            else f"error_av_rc_{av_rc}"
        )
    )
    stats["status"] = open_status

    summary_path = paths["processed_dir"] / "stage4_scale_up_summary.json"
    summary_path.write_text(json.dumps(stats, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    master_seed = str(config.get("decisions", {}).get("G2-02_frozen_test_side_draw", {}).get("master_seed") or config.get("seed", "20261211"))
    g2_param_path = paths["pipeline_dir"] / "gate2_parameters_v1.json"
    rec = build_run_record_dict(
        segment="scale-up-fetch",
        argv=argv,
        seed_text=master_seed,
        repo_root=paths["repo_root"],
        input_paths=(em_path, nested_train_path),
        output_paths=(summary_path,),
        parameters_file=g2_param_path if g2_param_path.is_file() else None,
        summary=stats,
    )
    write_run_record(paths["run_records_dir"] / "scale-up-fetch_run_record.json", rec)
    print(format_safe_aggregate_summary({
        "segment": "scale-up-fetch",
        "status": open_status,
        "elapsed_wall_clock_seconds": stats["elapsed_wall_clock_seconds"],
        "requests_sent": stats["requests_sent"],
        "macro_and_academic_fetched": stats["macro_and_academic_fetched"],
        "macro_and_academic_failed": stats["macro_and_academic_failed"],
        "mi_index_total_months_on_disk": stats["mi_index_total_months_on_disk"],
        "bwibbu_total_months_on_disk": stats["bwibbu_total_months_on_disk"],
        "tw_fmsrfk_companies_newly_fetched": stats["tw_fmsrfk_companies_newly_fetched"],
        "dynamically_counted_tw_companies_on_disk": stats["dynamically_counted_tw_companies_on_disk"],
        "dynamically_counted_us_companies_on_disk": stats["dynamically_counted_us_companies_on_disk"],
        "av_requests_sent_now": stats["av_requests_sent_now"],
        "av_splits_calls_saved": stats["av_splits_calls_saved"],
        "av_provider_no_data_companies": stats["av_provider_no_data_companies"],
        "adaptive_splits": adaptive_splits,
        "av_companies_newly_fetched": stats["av_companies_newly_fetched"],
        "av_fetch_rc": av_rc,
        "av_failure_category": stats["av_failure_category"],
        "hf_data_library_requests_sent": 0,
        "locked_test_companies_touched": stats["locked_test_companies_touched"],
        "stopped_by_wall_clock_budget": stats["stopped_by_wall_clock_budget"],
    }))
    if av_rc != 0:
        fail_reason = stats["av_failure_reason"] or f"scale-up-fetch Phase 5 failed with exit code {av_rc}"
        tag = "refused" if av_rc == 2 else "error"
        print(f"{tag}\t{fail_reason}", file=sys.stderr)
        write_error_run_record(
            paths["run_records_dir"],
            segment="scale-up-fetch",
            argv=argv,
            seed_text=master_seed,
            repo_root=paths["repo_root"],
            exit_code=av_rc,
            error_reason=fail_reason,
            parameters_file=g2_param_path if g2_param_path.is_file() else None,
            input_paths=(em_path, nested_train_path),
            extra_summary={
                "mode": "open_train_scale_up",
                "failure_category": stats["av_failure_category"] or open_status,
                "av_quota_window": stats["av_quota_window_after"],
                "requests_sent": stats["requests_sent"],
                "av_requests_sent_now": stats["av_requests_sent_now"],
                "av_companies_newly_fetched": stats["av_companies_newly_fetched"],
            },
        )
        config["_error_record_written"] = True
        return av_rc
    return 0
