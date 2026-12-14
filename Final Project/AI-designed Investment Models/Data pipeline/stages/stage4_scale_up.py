"""Stage 4 (`draw-samples --stage stage4` and `scale-up-fetch`) execution: freezes the deterministic stratified locked-test sample manifest (zero test values read), fetches free primary Fed Board DDP zips, Taiwan CBC macro, fixed OECD SDMX, IMF/PCPS, Treasury/ECB/FHFA, 5 verified public academic datasets, full-market TWSE historical `MI_INDEX` closes (`2004-02..2026-11`) and `BWIBBU_d` valuations (`2005-09..2026-11`), and wider TWSE `FMSRFK` training-side price histories strictly inside a hard wall-clock budget (< 1 hour) and daily Alpha Vantage cap (zero Stage 5 steps, zero paid sources, zero distanced `hf_data_library` requests, zero individual prices printed).

Written on 2026-12-14 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Sections 0.2, 4 (Stage 4), 5.3, 12, 13.2, 13.3, 20.3, and Gate 2 Option A Student Authorization (Log Entries 197, 201, 202, 203).
"""
import calendar
import csv
import datetime
import json
import math
import time
from pathlib import Path

from core.fetch_guard import (
    DEFAULT_MIN_FREE_DISK_GB,
    compute_wait_seconds_reusing_fetch_pages,
    fetch_url_bounded,
    load_fetch_pages_module,
)
from core.indexes import append_dataset_index_row, append_download_index_row, count_daily_requests_in_index
from core.locks import (
    WINDOW_END_MONTH,
    LockViolationError,
    append_opening_ledger_row,
    assert_not_frozen_overwrite,
)
from core.registry import check_data_fetch_allowed, load_source_registry
from core.run_record import build_run_record_dict, sha256_file, write_run_record
from core.streams import canonical_sort_records, make_named_rng
from core.units import format_safe_aggregate_summary
from stages.stage3_lock_and_fetch import (
    AV_DAILY_SAFE_CAP,
    count_locked_test_files_on_disk,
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
        "fetch_id": "fed_ddp_cp_zip",
        "source_id": "fed_board_ddp",
        "family": "credit_spreads",
        "url": "https://www.federalreserve.gov/datadownload/Output.aspx?rel=CP&filetype=zip",
        "rel_subpath": "stage4_macro/fed_ddp_CP.zip",
        "description": "Fed Board direct Commercial Paper rates & outstandings full DDP zip (public domain)",
    },
    {
        "fetch_id": "fed_ddp_g17_zip",
        "source_id": "fed_board_ddp",
        "family": "output_labour",
        "url": "https://www.federalreserve.gov/datadownload/Output.aspx?rel=G17&filetype=zip",
        "rel_subpath": "stage4_macro/fed_ddp_G17.zip",
        "description": "Fed Board direct G.17 Industrial Production & Capacity Utilization full DDP zip (fixes 0-byte Stage 2 file)",
    },
    {
        "fetch_id": "fed_ddp_h10_zip",
        "source_id": "fed_board_ddp",
        "family": "housing_trade_money_fx",
        "url": "https://www.federalreserve.gov/datadownload/Output.aspx?rel=H10&filetype=zip",
        "rel_subpath": "stage4_macro/fed_ddp_H10.zip",
        "description": "Fed Board direct H.10 Foreign Exchange Rates full DDP zip (incl. TWD/USD)",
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
        "fetch_id": "fed_feds_2006_28_yc",
        "source_id": "fed_board_ddp",
        "family": "long_rates_yield_curve",
        "url": "https://www.federalreserve.gov/data/yield-curve-tables/feds200628.csv",
        "rel_subpath": "stage4_macro/fed_feds200628_nominal_yc.csv",
        "description": "Fed Board Gurkaynak-Sack-Wright nominal zero-coupon Treasury yield curve CSV (public domain)",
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
        "fetch_id": "cbc_EG31M01en",
        "source_id": "cbc_taiwan",
        "family": "policy_short_rates",
        "url": "https://cpx.cbc.gov.tw/API/DataAPI/Get?FileName=EG31M01en",
        "rel_subpath": "stage4_macro/cbc_EG31M01en.json",
        "description": "Taiwan CBC 29.Interest Rates -B.Rates of Banks (monthly, OGDL v1.0)",
    },
    {
        "fetch_id": "cbc_EG37M01en",
        "source_id": "cbc_taiwan",
        "family": "policy_short_rates",
        "url": "https://cpx.cbc.gov.tw/API/DataAPI/Get?FileName=EG37M01en",
        "rel_subpath": "stage4_macro/cbc_EG37M01en.json",
        "description": "Taiwan CBC 29.Interest Rates -E.Interbank Call Loan Rates (monthly, OGDL v1.0)",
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
    {
        "fetch_id": "cbc_BP01M01en",
        "source_id": "cbc_taiwan",
        "family": "housing_trade_money_fx",
        "url": "https://cpx.cbc.gov.tw/API/DataAPI/Get?FileName=BP01M01en",
        "rel_subpath": "stage4_macro/cbc_BP01M01en.json",
        "description": "Taiwan CBC Monthly Exchange Rates USD/TWD & majors (OGDL v1.0)",
    },
    # --- 3. Direct OECD SDMX Fixed Key (Closeness Rank 1) ---
    {
        "fetch_id": "oecd_stes_cli_fixed",
        "source_id": "oecd_sdmx",
        "family": "output_labour",
        "url": "https://sdmx.oecd.org/public/rest/data/OECD.SDD.STES,DSD_STES@DF_CLI,4.1/USA+JPN+GBR+KOR+DEU+EA19.M.LI...AA...H?format=csvfile",
        "rel_subpath": "stage4_macro/oecd_stes_cli_multi.csv",
        "description": "OECD direct SDMX Composite Leading Indicators (fixed 9-dim key, USA/JPN/GBR/KOR/DEU/EA19)",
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
    """Parses a TWSE `MI_INDEX` (`type=ALLBUT0999`) JSON payload strictly by header name (`證券代號`, `開盤價`, `最高價`, `最低價`, `收盤價`).

    Returns `(stock_closes_dict, meta_dict)` where `stock_closes_dict` maps `{stock_code: {close, open, high, low, volume}}` and `meta_dict` holds `trade_date` and `taiex_close` (if present). Pure function.
    """
    if not isinstance(payload, dict) or payload.get("stat") != "OK":
        return {}, {}
    tables = payload.get("tables") or []
    stock_tbl = None
    taiex_close = None
    for t in tables:
        flds = [str(f).strip() for f in (t.get("fields") or [])]
        if "證券代號" in flds and "收盤價" in flds:
            stock_tbl = t
        elif any("指數" in f for f in flds) and taiex_close is None:
            for row in t.get("data") or []:
                if isinstance(row, list) and len(row) >= 2 and "發行量加權股價指數" in str(row[0]):
                    v = _parse_tw_num(row[1])
                    if v is not None and v > 0.0:
                        taiex_close = v
                        break
    if stock_tbl is None:
        return {}, {"trade_date": str(payload.get("date") or ""), "taiex_close": taiex_close}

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
    return stocks, {"trade_date": str(payload.get("date") or ""), "taiex_close": taiex_close}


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
):
    """Builds the deterministic Stage 4 Taiwan training expansion queue strictly along the frozen nested draw order (`side == 'train_company'`).

    Priority 1 (`wave1_pre19_n_min_fill`): Finds the smallest contiguous prefix `members[:prefix_end]` covering at least `target_pre19_per_stratum + delisted_pre19_buffer` pre-2019 entities (and always reaching past the highest already-fetched post-2003 rank), then enqueues EVERY unfetched post-2003 feasible entity inside `members[:prefix_end]` in ascending `stratum_draw_rank` so interleaved post-2018 IPOs never create rank gaps inside a sampled prefix.
    Priority 2 (`wave2_round_robin_scaleup`): Remaining unfetched post-2003 TW training companies beyond `prefix_end` up to `target_total_per_stratum` per stratum, interleaved round-robin by `stratum_draw_rank` so every TW stratum grows contiguously inside the time budget.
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
    priority2.sort(key=lambda r: (int(r["stratum_draw_rank"]), r["sampling_stratum_id"], r["entity_id"]))
    return priority1 + priority2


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

    if nested_test_path.is_file() and test_sample_path.is_file():
        if config.get("overwrite", False):
            assert_not_frozen_overwrite(nested_test_path)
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


def run_scale_up_fetch(paths, config, argv, confirm_fn=None):
    """Stage 4 Option A `scale-up-fetch`: time-bounded (< 1 hour), retain-by-default free open data collection across verified primary government/central-bank/multilateral sources, verified academic datasets, full-market TWSE `MI_INDEX` closes + `BWIBBU_d` valuations (reusing exact discovered trading dates), wider TWSE `FMSRFK` training-side price histories, and quota-guarded free AV S00 pulls."""
    err = _check_gate2_config_present(config)
    g2_scope = config.get("decisions", {}).get("G2-01_stage4_scope_and_constraints", {})
    max_runtime_sec = int(config.get("max_runtime_seconds") or g2_scope.get("max_wall_clock_seconds", DEFAULT_MAX_RUNTIME_SECONDS))
    if max_runtime_sec > 3_540:
        max_runtime_sec = 3_540  # Never exceed 59 minutes (strictly under student's 60-minute cap!)

    if config.get("dry_run", False):
        print("segment\tscale-up-fetch\tmode\tdry-run")
        print(f"config_status\t{'valid_frozen_gate2' if not err else err}")
        print(f"max_runtime_seconds\t{max_runtime_sec}")
        print(f"planned_open_macro_and_academic_datasets\t{len(STAGE4_OPEN_MACRO_SPECS)}")
        print(f"planned_twse_mi_index_months\t{len(enumerate_months_inclusive(MI_INDEX_START_MONTH, WINDOW_END_MONTH))}")
        print(f"planned_twse_bwibbu_months\t{len(enumerate_months_inclusive(BWIBBU_START_MONTH, WINDOW_END_MONTH))}")
        print("planned_twse_fmsrfk_expansion\tS03+S05 pre-2019 >=30 fill (S05 buffer +4), then round-robin all 4 TW train strata")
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
            ref_db = check_data_fetch_allowed(registry["dbnomics"], will_write_raw_to_disk=False)
            origin_sid = spec.get("origin_source_id", "")
            if ref_db or origin_sid not in registry:
                print(f"refused\tDBnomics spec {spec['fetch_id']} missing valid origin_source_id={origin_sid!r}: {'; '.join(ref_db)}")
                return 2
            ref_orig = check_data_fetch_allowed(registry[origin_sid], will_write_raw_to_disk=True)
            if ref_orig:
                print(f"refused\tOrigin source {origin_sid} for {spec['fetch_id']} not permitted: {'; '.join(ref_orig)}")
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
    today_str = datetime.datetime.now().astimezone().strftime("%Y-%m-%d")

    def _pace(host_key, min_pause):
        if host_key in last_host_ts:
            wait = compute_wait_seconds_reusing_fetch_pages(fp_mod, time.monotonic(), last_host_ts[host_key], min_pause)
            if wait > 0.0:
                time.sleep(wait)

    def _fetch_logged(source_id, url, dest_path, note, min_pause):
        host_key = source_id
        _pace(host_key, min_pause)
        res = fetch_url_bounded(
            url,
            dest_path,
            max_bytes=max_bytes,
            min_free_disk_gb=min_disk_gb,
            fetch_pages_module=fp_mod,
        )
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
                "relative_path": str(dest_path.relative_to(paths["repo_root"])),
                "event_kind": "fetch",
                "replaces_sha256": "",
                "notes": note,
            },
        )
        return res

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
        "av_daily_used_before": count_daily_requests_in_index(paths["download_index"], "alpha_vantage", today_str),
        "av_requests_sent_now": 0,
        "av_note": "",
        "hf_data_library_requests_sent": 0,
        "stopped_by_wall_clock_budget": False,
        "requests_sent": 0,
    }

    # --- PHASE 1: Free Primary Fed Board, Taiwan CBC, OECD, IMF/PCPS, Treasury, ECB, Academic Datasets (~1-2 min) ---
    for spec in STAGE4_OPEN_MACRO_SPECS:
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
        except (OSError, ValueError, RuntimeError) as exc:
            stats["macro_and_academic_failed"] += 1
            stats["macro_failed_ids"].append(f"{spec['fetch_id']}:{type(exc).__name__}")
            dest.unlink(missing_ok=True)

    # --- PHASE 2: TWSE MI_INDEX Full-Market Month-End Closing Prices (2004-02..2026-11) ---
    # Also discovers the EXACT month-end trading date YYYYMMDD for every month so Phase 3 BWIBBU_d wastes zero holiday retries!
    tw_pause = float(registry["twse_taiwan"].get("min_pause_seconds", 2.0))
    mi_months = enumerate_months_inclusive(MI_INDEX_START_MONTH, WINDOW_END_MONTH)
    discovered_month_end_dates = {}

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
        for cand_dt in month_end_weekday_candidates(ym, max_candidates=7):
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
            except (OSError, ValueError, RuntimeError):
                pass
            finally:
                tmp_p.unlink(missing_ok=True)
        if not found_ok and not stats["stopped_by_wall_clock_budget"]:
            stats["mi_index_months_failed"] += 1

    # --- PHASE 3: TWSE BWIBBU_d Full-Market Monthly Valuation Panel (2005-09..2026-11), reusing exact MI_INDEX dates ---
    bwibbu_months = enumerate_months_inclusive(BWIBBU_START_MONTH, WINDOW_END_MONTH)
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
        for c in month_end_weekday_candidates(ym, max_candidates=6):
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
            except (OSError, ValueError, RuntimeError):
                pass
            finally:
                tmp_p.unlink(missing_ok=True)
        if not found_ok and not stats["stopped_by_wall_clock_budget"]:
            stats["bwibbu_months_failed"] += 1

    # --- PHASE 4: Free Uncapped TWSE FMSRFK Training-Side Expansion (strictly side=='train_company') ---
    fetched_tw_syms = {p.stem.split("_")[0].strip().upper() for p in tw_fms_dir.glob("*.json")}
    g2_tw = config["decisions"].get("G2-05_twse_train_fmsrfk_expansion", {})
    expansion_queue = plan_stage4_tw_train_expansion(
        nested_train_rows,
        fetched_tw_syms,
        target_pre19_per_stratum=30,
        delisted_pre19_buffer=4,
        target_total_per_stratum=int(g2_tw.get("target_total_per_stratum", 80)),
    )
    tw_start_floor = int(config.get("tw_start_year", 2004))

    for ent in expansion_queue:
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
                if res["http_status"] == 200:
                    doc = json.loads(dest.read_text(encoding="utf-8", errors="replace"))
                    if doc.get("stat") == "OK":
                        stats["tw_fmsrfk_files_fetched"] += 1
                        comp_ok_files += 1
                    else:
                        dest.unlink(missing_ok=True)
                else:
                    stats["tw_fmsrfk_errors"] += 1
                    dest.unlink(missing_ok=True)
            except (OSError, ValueError, RuntimeError):
                stats["tw_fmsrfk_errors"] += 1
                dest.unlink(missing_ok=True)

        if comp_ok_files > 0:
            stats["tw_fmsrfk_companies_newly_fetched"] += 1
            if ent.get("expansion_wave") == "wave1_pre19_n_min_fill":
                stats["tw_fmsrfk_wave1_companies_completed"] += 1
            else:
                stats["tw_fmsrfk_wave2_companies_completed"] += 1

    # --- PHASE 5: Free Alpha Vantage S00_very_complete quota check (strictly <= 24/day) ---
    av_used_now = count_daily_requests_in_index(paths["download_index"], "alpha_vantage", today_str)
    av_rem = max(0, AV_DAILY_SAFE_CAP - av_used_now)
    if av_rem < 2:
        stats["av_note"] = f"Daily free Alpha Vantage guard already reached ({av_used_now}/{AV_DAILY_SAFE_CAP} on {today_str}); 0 AV requests sent to stay compliant with 25/day limit."
    elif time.monotonic() < deadline - 30.0:
        max_us_today = av_rem // 2
        g1_path = paths["pipeline_dir"] / "gate1_parameters_v1.json"
        if g1_path.is_file():
            g1_doc = json.loads(g1_path.read_text(encoding="utf-8"))
            av_cfg = dict(config)
            av_cfg["decisions"] = g1_doc["decisions"]
            av_cfg["frozen"] = True
            av_cfg["sources"] = ["alpha_vantage"]
            av_cfg["max_tw_companies"] = 0
            av_cfg["max_us_companies"] = max_us_today
            run_fetch_batch_1(paths, av_cfg, argv, confirm_fn=confirm_fn)
            av_after = count_daily_requests_in_index(paths["download_index"], "alpha_vantage", today_str)
            stats["av_requests_sent_now"] = max(0, av_after - av_used_now)
            stats["requests_sent"] += stats["av_requests_sent_now"]
            stats["av_note"] = f"Pulled up to {max_us_today} free US companies using remaining {av_rem} daily calls."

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
        "status": "ok",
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
        "hf_data_library_requests_sent": 0,
        "locked_test_companies_touched": stats["locked_test_companies_touched"],
        "stopped_by_wall_clock_budget": stats["stopped_by_wall_clock_budget"],
    }))
    return 0
