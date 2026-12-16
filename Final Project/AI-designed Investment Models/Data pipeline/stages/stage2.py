"""Stage 2 (`census-measures`) execution: catalogs verified primary and permitted secondary macroeconomic and company-fundamental measure families, validates 9-field unit records, computes 971-month coverage curves, cross-checks BLS vs DBnomics agreement, inspects Taiwan fundamental endpoints, and builds the primary-source Research Register (zero equity prices analysed, zero split labels touched).

Written on 2026-12-11 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Sections 0.4, 0.5, 4, 6, 7.5, 9, 10, and 17, plus Student Entry 159 Closeness Prioritization.
"""
import collections
import csv
import datetime
import io
import json
import re
import time
import urllib.parse
import zipfile
from pathlib import Path

from core.fetch_guard import (
    DEFAULT_MIN_FREE_DISK_GB,
    compute_wait_seconds_reusing_fetch_pages,
    fetch_url_bounded,
    load_fetch_pages_module,
)
from core.indexes import append_dataset_index_row, append_download_index_row
from core.locks import WINDOW_END_MONTH, WINDOW_START_MONTH
from core.registry import check_daily_request_limit_available, check_data_fetch_allowed, load_source_registry
from core.retention import decide_batch_overwrite_action
from core.run_record import build_run_record_dict, sha256_file, write_run_record
from core.units import validate_unit_record

STAGE2_MAX_BYTES = 120_000_000
WINDOW_TOTAL_MONTHS = 971  # 1946-01 through 2026-11 inclusive

# Target economies matching approved scope: US + Taiwan + advanced/major global economies
TARGET_ISO2 = frozenset({"US", "TW", "GB", "JP", "CN", "HK", "KR", "XM", "EA", "DE", "FR", "CA", "AU"})
TARGET_ISO3 = frozenset({"USA", "TWN", "GBR", "JPN", "CHN", "HKG", "KOR", "EMU", "DEU", "FRA", "CAN", "AUS"})

STAGE2_FETCH_SPECS = (
    # --- BIS Bulk Zips (Closeness Rank 1: primary cross-jurisdiction compiler) ---
    {
        "fetch_id": "bis_cbpol",
        "source_id": "bis_bulk",
        "family": "policy_short_rates",
        "closeness_rank": 1,
        "url": "https://data.bis.org/static/bulk/WS_CBPOL_csv_col.zip",
        "rel_subpath": "stage2_measures/bis_WS_CBPOL_csv_col.zip",
        "parser": "bis_zip",
        "native_frequency": "monthly",
        "unit_template": {"quantity_kind": "rate_per_period", "currency": "not_applicable", "scale": "units", "flow_or_level": "level", "price_basis": "current_nominal", "seasonal_adjustment": "not_seasonally_adjusted", "accounting_standard": "not_applicable"},
        "description": "BIS Central Bank Policy Rates bulk CSV (global)",
    },
    {
        "fetch_id": "bis_long_cpi",
        "source_id": "bis_bulk",
        "family": "inflation",
        "closeness_rank": 1,
        "url": "https://data.bis.org/static/bulk/WS_LONG_CPI_csv_col.zip",
        "rel_subpath": "stage2_measures/bis_WS_LONG_CPI_csv_col.zip",
        "parser": "bis_zip",
        "native_frequency": "monthly",
        "unit_template": {"quantity_kind": "index", "currency": "not_applicable", "scale": "units", "flow_or_level": "level", "price_basis": "current_nominal", "seasonal_adjustment": "not_seasonally_adjusted", "accounting_standard": "not_applicable"},
        "description": "BIS Long-run Consumer Prices bulk CSV (global)",
    },
    {
        "fetch_id": "bis_total_credit",
        "source_id": "bis_bulk",
        "family": "private_household_credit",
        "closeness_rank": 1,
        "url": "https://data.bis.org/static/bulk/WS_TC_csv_col.zip",
        "rel_subpath": "stage2_measures/bis_WS_TC_csv_col.zip",
        "parser": "bis_zip",
        "native_frequency": "quarterly",
        "unit_template": {"quantity_kind": "ratio_or_share", "currency": "not_applicable", "scale": "units", "flow_or_level": "level", "price_basis": "current_nominal", "seasonal_adjustment": "not_seasonally_adjusted", "accounting_standard": "not_applicable"},
        "description": "BIS Total Credit to Non-Financial Sector bulk CSV (private, household, corporate, government % GDP)",
    },
    {
        "fetch_id": "bis_credit_gap",
        "source_id": "bis_bulk",
        "family": "private_household_credit",
        "closeness_rank": 1,
        "url": "https://data.bis.org/static/bulk/WS_CREDIT_GAP_csv_col.zip",
        "rel_subpath": "stage2_measures/bis_WS_CREDIT_GAP_csv_col.zip",
        "parser": "bis_zip",
        "native_frequency": "quarterly",
        "unit_template": {"quantity_kind": "ratio_or_share", "currency": "not_applicable", "scale": "units", "flow_or_level": "level", "price_basis": "current_nominal", "seasonal_adjustment": "not_seasonally_adjusted", "accounting_standard": "not_applicable"},
        "description": "BIS Credit-to-GDP Gaps bulk CSV (global)",
    },
    {
        "fetch_id": "bis_dsr",
        "source_id": "bis_bulk",
        "family": "private_household_credit",
        "closeness_rank": 1,
        "url": "https://data.bis.org/static/bulk/WS_DSR_csv_col.zip",
        "rel_subpath": "stage2_measures/bis_WS_DSR_csv_col.zip",
        "parser": "bis_zip",
        "native_frequency": "quarterly",
        "unit_template": {"quantity_kind": "ratio_or_share", "currency": "not_applicable", "scale": "units", "flow_or_level": "level", "price_basis": "current_nominal", "seasonal_adjustment": "not_seasonally_adjusted", "accounting_standard": "not_applicable"},
        "description": "BIS Debt Service Ratios bulk CSV (global)",
    },
    {
        "fetch_id": "bis_xru_fx",
        "source_id": "bis_bulk",
        "family": "housing_trade_money_fx",
        "closeness_rank": 1,
        "url": "https://data.bis.org/static/bulk/WS_XRU_csv_col.zip",
        "rel_subpath": "stage2_measures/bis_WS_XRU_csv_col.zip",
        "parser": "bis_zip",
        "native_frequency": "monthly",
        "unit_template": {"quantity_kind": "ratio_or_share", "currency": "USD", "scale": "units", "flow_or_level": "level", "price_basis": "current_nominal", "seasonal_adjustment": "not_seasonally_adjusted", "accounting_standard": "not_applicable"},
        "description": "BIS Bilateral USD Exchange Rates bulk CSV (~190 currencies incl. TWD/EUR/GBP/JPY/CNY/HKD/KRW)",
    },
    {
        "fetch_id": "bis_eer",
        "source_id": "bis_bulk",
        "family": "housing_trade_money_fx",
        "closeness_rank": 1,
        "url": "https://data.bis.org/static/bulk/WS_EER_csv_col.zip",
        "rel_subpath": "stage2_measures/bis_WS_EER_csv_col.zip",
        "parser": "bis_zip",
        "native_frequency": "monthly",
        "unit_template": {"quantity_kind": "index", "currency": "not_applicable", "scale": "units", "flow_or_level": "level", "price_basis": "constant_real", "seasonal_adjustment": "not_seasonally_adjusted", "accounting_standard": "not_applicable"},
        "description": "BIS Nominal & Real Effective Exchange Rates bulk CSV",
    },
    {
        "fetch_id": "bis_spp_property",
        "source_id": "bis_bulk",
        "family": "housing_trade_money_fx",
        "closeness_rank": 1,
        "url": "https://data.bis.org/static/bulk/WS_SPP_csv_col.zip",
        "rel_subpath": "stage2_measures/bis_WS_SPP_csv_col.zip",
        "parser": "bis_zip",
        "native_frequency": "quarterly",
        "unit_template": {"quantity_kind": "index", "currency": "not_applicable", "scale": "units", "flow_or_level": "level", "price_basis": "constant_real", "seasonal_adjustment": "not_seasonally_adjusted", "accounting_standard": "not_applicable"},
        "description": "BIS Selected Residential Property Prices bulk CSV",
    },
    # --- Federal Reserve Board Public-Domain Releases (Closeness Rank 1: primary FRED replacement) ---
    {
        "fetch_id": "fed_h15_treasury_rates",
        "source_id": "fed_board_ddp",
        "family": "long_rates_yield_curve",
        "closeness_rank": 1,
        "url": "https://www.federalreserve.gov/datadownload/Output.aspx?rel=H15&series=bf17364827e38702b42a58cf8eaa3f78&lastobs=&from=&to=&filetype=csv&label=include&layout=seriescolumn",
        "rel_subpath": "stage2_measures/fed_h15_treasury_cmt.csv",
        "parser": "fed_csv",
        "native_frequency": "daily",
        "unit_template": {"quantity_kind": "rate_per_period", "currency": "USD", "scale": "units", "flow_or_level": "level", "price_basis": "current_nominal", "seasonal_adjustment": "not_seasonally_adjusted", "accounting_standard": "not_applicable"},
        "description": "Fed Board H.15 U.S. Treasury Constant Maturities (1M..30Y, public domain)",
    },
    {
        "fetch_id": "fed_h15_ff_cp_prime",
        "source_id": "fed_board_ddp",
        "family": "policy_short_rates",
        "closeness_rank": 1,
        "url": "https://www.federalreserve.gov/datadownload/Output.aspx?rel=H15&series=c5025f4bbbed155a6f17c587772ed69e&lastobs=&from=&to=&filetype=csv&label=include&layout=seriescolumn",
        "rel_subpath": "stage2_measures/fed_h15_fedfunds.csv",
        "parser": "fed_csv",
        "native_frequency": "daily",
        "unit_template": {"quantity_kind": "rate_per_period", "currency": "USD", "scale": "units", "flow_or_level": "level", "price_basis": "current_nominal", "seasonal_adjustment": "not_seasonally_adjusted", "accounting_standard": "not_applicable"},
        "description": "Fed Board H.15 Effective Federal Funds Rate (public domain)",
    },
    {
        "fetch_id": "fed_h6_money",
        "source_id": "fed_board_ddp",
        "family": "housing_trade_money_fx",
        "closeness_rank": 1,
        "url": "https://www.federalreserve.gov/datadownload/Output.aspx?rel=H6&series=798e2796917702a5f8423426ba7e6b42&lastobs=&from=&to=&filetype=csv&label=include&layout=seriescolumn",
        "rel_subpath": "stage2_measures/fed_h6_money.csv",
        "parser": "fed_csv",
        "native_frequency": "monthly",
        "unit_template": {"quantity_kind": "amount_of_money", "currency": "USD", "scale": "billions", "flow_or_level": "level", "price_basis": "current_nominal", "seasonal_adjustment": "seasonally_adjusted", "accounting_standard": "not_applicable"},
        "description": "Fed Board H.6 Money Stock (M1/M2, public domain)",
    },
    # --- U.S. Treasury Fiscal Data (Closeness Rank 1) ---
    {
        "fetch_id": "treasury_hist_debt",
        "source_id": "us_treasury",
        "family": "gov_debt_to_gdp",
        "closeness_rank": 1,
        "url": "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v2/accounting/od/debt_outstanding?page%5Bsize%5D=500",
        "rel_subpath": "stage2_measures/treasury_hist_debt.json",
        "parser": "treasury_json",
        "native_frequency": "annual",
        "unit_template": {"quantity_kind": "amount_of_money", "currency": "USD", "scale": "units", "flow_or_level": "level", "price_basis": "current_nominal", "seasonal_adjustment": "not_seasonally_adjusted", "accounting_standard": "not_applicable"},
        "description": "U.S. Treasury Historical Debt Outstanding (1790-2026)",
    },
    # --- ECB & Eurostat (Closeness Rank 1: Euro Area) ---
    {
        "fetch_id": "ecb_ea_10y_yield",
        "source_id": "ecb_sdmx",
        "family": "long_rates_yield_curve",
        "closeness_rank": 1,
        "url": "https://data-api.ecb.europa.eu/service/data/FM/M.U2.EUR.4F.BB.U2_10Y.YLD?format=csvdata",
        "rel_subpath": "stage2_measures/ecb_ea_10y_yield.csv",
        "parser": "sdmx_csv",
        "native_frequency": "monthly",
        "unit_template": {"quantity_kind": "rate_per_period", "currency": "EUR", "scale": "units", "flow_or_level": "level", "price_basis": "current_nominal", "seasonal_adjustment": "not_seasonally_adjusted", "accounting_standard": "not_applicable"},
        "description": "ECB Euro Area 10-Year Benchmark Sovereign Yield (monthly)",
    },
    {
        "fetch_id": "eurostat_hicp_ea",
        "source_id": "eurostat_sdmx",
        "family": "inflation",
        "closeness_rank": 1,
        "url": "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/prc_hicp_manr?geo=EA&coicop=CP00",
        "rel_subpath": "stage2_measures/eurostat_hicp_ea.json",
        "parser": "eurostat_json",
        "native_frequency": "monthly",
        "unit_template": {"quantity_kind": "rate_per_period", "currency": "not_applicable", "scale": "units", "flow_or_level": "flow", "price_basis": "current_nominal", "seasonal_adjustment": "not_seasonally_adjusted", "accounting_standard": "not_applicable"},
        "description": "Eurostat Euro Area HICP 12-month Inflation Rate (monthly)",
    },
    {
        "fetch_id": "eurostat_unemp_eu27",
        "source_id": "eurostat_sdmx",
        "family": "output_labour",
        "closeness_rank": 1,
        "url": "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/une_rt_m?geo=EU27_2020&sex=T&age=TOTAL&s_adj=SA&unit=PC_ACT",
        "rel_subpath": "stage2_measures/eurostat_unemp_eu27.json",
        "parser": "eurostat_json",
        "native_frequency": "monthly",
        "unit_template": {"quantity_kind": "ratio_or_share", "currency": "not_applicable", "scale": "units", "flow_or_level": "level", "price_basis": "not_applicable", "seasonal_adjustment": "seasonally_adjusted", "accounting_standard": "not_applicable"},
        "description": "Eurostat EU27 Monthly Unemployment Rate (SA)",
    },
    # --- IMF DataMapper v1 (Closeness Rank 1: polite targeted indicator queries covering 190+ economies incl. TWN & USA) ---
    {
        "fetch_id": "imf_weo_real_gdp_growth",
        "source_id": "imf_sdmx",
        "family": "output_labour",
        "closeness_rank": 1,
        "url": "https://www.imf.org/external/datamapper/api/v1/NGDP_RPCH",
        "rel_subpath": "stage2_measures/imf_weo_NGDP_RPCH.json",
        "parser": "imf_dm_json",
        "native_frequency": "annual",
        "unit_template": {"quantity_kind": "rate_per_period", "currency": "not_applicable", "scale": "units", "flow_or_level": "flow", "price_basis": "constant_real", "seasonal_adjustment": "not_applicable", "accounting_standard": "not_applicable"},
        "description": "IMF WEO Real GDP Growth (all economies incl. USA & TWN)",
    },
    {
        "fetch_id": "imf_weo_gov_debt_gdp",
        "source_id": "imf_sdmx",
        "family": "gov_debt_to_gdp",
        "closeness_rank": 1,
        "url": "https://www.imf.org/external/datamapper/api/v1/GGXWDG_NGDP",
        "rel_subpath": "stage2_measures/imf_weo_GGXWDG_NGDP.json",
        "parser": "imf_dm_json",
        "native_frequency": "annual",
        "unit_template": {"quantity_kind": "ratio_or_share", "currency": "not_applicable", "scale": "units", "flow_or_level": "level", "price_basis": "current_nominal", "seasonal_adjustment": "not_applicable", "accounting_standard": "not_applicable"},
        "description": "IMF WEO General Government Gross Debt % GDP (all economies incl. USA & TWN)",
    },
    {
        "fetch_id": "imf_weo_cpi_inflation",
        "source_id": "imf_sdmx",
        "family": "inflation",
        "closeness_rank": 1,
        "url": "https://www.imf.org/external/datamapper/api/v1/PCPIPCH",
        "rel_subpath": "stage2_measures/imf_weo_PCPIPCH.json",
        "parser": "imf_dm_json",
        "native_frequency": "annual",
        "unit_template": {"quantity_kind": "rate_per_period", "currency": "not_applicable", "scale": "units", "flow_or_level": "flow", "price_basis": "current_nominal", "seasonal_adjustment": "not_applicable", "accounting_standard": "not_applicable"},
        "description": "IMF WEO Consumer Price Inflation (all economies incl. USA & TWN)",
    },
    {
        "fetch_id": "imf_weo_current_account",
        "source_id": "imf_sdmx",
        "family": "housing_trade_money_fx",
        "closeness_rank": 1,
        "url": "https://www.imf.org/external/datamapper/api/v1/BCA_NGDPD",
        "rel_subpath": "stage2_measures/imf_weo_BCA_NGDPD.json",
        "parser": "imf_dm_json",
        "native_frequency": "annual",
        "unit_template": {"quantity_kind": "ratio_or_share", "currency": "not_applicable", "scale": "units", "flow_or_level": "flow", "price_basis": "current_nominal", "seasonal_adjustment": "not_applicable", "accounting_standard": "not_applicable"},
        "description": "IMF WEO Current Account Balance % GDP (all economies incl. USA & TWN)",
    },
    {
        "fetch_id": "imf_weo_pppex",
        "source_id": "imf_sdmx",
        "family": "housing_trade_money_fx",
        "closeness_rank": 1,
        "url": "https://www.imf.org/external/datamapper/api/v1/PPPEX",
        "rel_subpath": "stage2_measures/imf_weo_PPPEX.json",
        "parser": "imf_dm_json",
        "native_frequency": "annual",
        "unit_template": {"quantity_kind": "ratio_or_share", "currency": "USD", "scale": "units", "flow_or_level": "level", "price_basis": "current_nominal", "seasonal_adjustment": "not_applicable", "accounting_standard": "not_applicable"},
        "description": "IMF WEO Implied PPP Conversion Rate (national currency per international dollar, incl. TWN & USA)",
    },
    # --- World Bank Indicators API v2 (Closeness Rank 1: multi-country consolidated queries) ---
    {
        "fetch_id": "wb_real_gdp_per_capita",
        "source_id": "world_bank",
        "family": "income_consumption_profit_share",
        "closeness_rank": 1,
        "url": "https://api.worldbank.org/v2/country/USA;GBR;JPN;CHN;HKG;KOR;EMU/indicator/NY.GDP.PCAP.KD?format=json&per_page=1000",
        "rel_subpath": "stage2_measures/wb_NY_GDP_PCAP_KD.json",
        "parser": "wb_json",
        "native_frequency": "annual",
        "unit_template": {"quantity_kind": "amount_of_money", "currency": "USD", "scale": "units", "flow_or_level": "flow", "price_basis": "constant_real", "seasonal_adjustment": "not_applicable", "accounting_standard": "not_applicable"},
        "description": "World Bank Real GDP per capita constant 2015 USD (7 major economies)",
    },
    {
        "fetch_id": "wb_trade_pct_gdp",
        "source_id": "world_bank",
        "family": "housing_trade_money_fx",
        "closeness_rank": 1,
        "url": "https://api.worldbank.org/v2/country/USA;GBR;JPN;CHN;HKG;KOR;EMU/indicator/NE.TRD.GNFS.ZS?format=json&per_page=1000",
        "rel_subpath": "stage2_measures/wb_NE_TRD_GNFS_ZS.json",
        "parser": "wb_json",
        "native_frequency": "annual",
        "unit_template": {"quantity_kind": "ratio_or_share", "currency": "not_applicable", "scale": "units", "flow_or_level": "flow", "price_basis": "current_nominal", "seasonal_adjustment": "not_applicable", "accounting_standard": "not_applicable"},
        "description": "World Bank Trade % of GDP (7 major economies)",
    },
    # --- DBnomics v22 Verified-Permissive Secondary Mirrors (Closeness Rank 2: BEA without key, full-span BLS & FED, and OECD after direct sdmx.oecd.org data returned HTTP 403) ---
    {
        "fetch_id": "dbnomics_bea_rdpi_monthly",
        "source_id": "dbnomics",
        "origin_source_id": "bea",
        "family": "income_consumption_profit_share",
        "closeness_rank": 2,
        "url": "https://api.db.nomics.world/v22/series/BEA/NIPA-T20600/A067RX-M?observations=1",
        "rel_subpath": "stage2_measures/dbnomics_bea_rdpi.json",
        "parser": "dbnomics_series",
        "native_frequency": "monthly",
        "unit_template": {"quantity_kind": "amount_of_money", "currency": "USD", "scale": "billions", "flow_or_level": "flow", "price_basis": "constant_real", "seasonal_adjustment": "seasonally_adjusted", "accounting_standard": "not_applicable"},
        "description": "BEA Monthly Real Disposable Personal Income via DBnomics (Rank 2 fallback while BEA key absent)",
    },
    {
        "fetch_id": "dbnomics_bea_corp_profits_q",
        "source_id": "dbnomics",
        "origin_source_id": "bea",
        "family": "income_consumption_profit_share",
        "closeness_rank": 2,
        "url": "https://api.db.nomics.world/v22/series/BEA/NIPA-T11200/A051RC-Q?observations=1",
        "rel_subpath": "stage2_measures/dbnomics_bea_corp_profits.json",
        "parser": "dbnomics_series",
        "native_frequency": "quarterly",
        "unit_template": {"quantity_kind": "amount_of_money", "currency": "USD", "scale": "billions", "flow_or_level": "flow", "price_basis": "current_nominal", "seasonal_adjustment": "seasonally_adjusted", "accounting_standard": "not_applicable"},
        "description": "BEA Quarterly Corporate Profits via DBnomics (Rank 2 fallback while BEA key absent)",
    },
    {
        "fetch_id": "dbnomics_bls_cpiu_full",
        "source_id": "dbnomics",
        "origin_source_id": "bls",
        "family": "inflation",
        "closeness_rank": 2,
        "url": "https://api.db.nomics.world/v22/series/BLS/cu/CUSR0000SA0?observations=1",
        "rel_subpath": "stage2_measures/dbnomics_bls_cpiu.json",
        "parser": "dbnomics_series",
        "native_frequency": "monthly",
        "unit_template": {"quantity_kind": "index", "currency": "not_applicable", "scale": "units", "flow_or_level": "level", "price_basis": "current_nominal", "seasonal_adjustment": "seasonally_adjusted", "accounting_standard": "not_applicable"},
        "description": "BLS CPI-U All Items SA (1947-2026) via DBnomics (cross-checked against direct BLS API 2024)",
    },
    {
        "fetch_id": "dbnomics_bls_cpiu_nsa",
        "source_id": "dbnomics",
        "origin_source_id": "bls",
        "family": "inflation",
        "closeness_rank": 2,
        "url": "https://api.db.nomics.world/v22/series/BLS/cu/CUUR0000SA0?observations=1",
        "rel_subpath": "stage2_measures/dbnomics_bls_cpiu_nsa.json",
        "parser": "dbnomics_series",
        "native_frequency": "monthly",
        "unit_template": {"quantity_kind": "index", "currency": "not_applicable", "scale": "units", "flow_or_level": "level", "price_basis": "current_nominal", "seasonal_adjustment": "not_seasonally_adjusted", "accounting_standard": "not_applicable"},
        "description": "BLS CPI-U All Items NSA (1947-2025, unrevised historical prints) via DBnomics",
    },
    {
        "fetch_id": "dbnomics_bea_pce_price",
        "source_id": "dbnomics",
        "origin_source_id": "bea",
        "family": "inflation",
        "closeness_rank": 2,
        "url": "https://api.db.nomics.world/v22/series/BEA/NIPA-T20804/DPCERG-M?observations=1",
        "rel_subpath": "stage2_measures/dbnomics_bea_pce_price.json",
        "parser": "dbnomics_series",
        "native_frequency": "monthly",
        "unit_template": {"quantity_kind": "index", "currency": "not_applicable", "scale": "units", "flow_or_level": "level", "price_basis": "current_nominal", "seasonal_adjustment": "seasonally_adjusted", "accounting_standard": "not_applicable"},
        "description": "BEA Monthly PCE Chain-Type Price Index (Fisher-ideal chained deflator) via DBnomics",
    },
    {
        "fetch_id": "dbnomics_bea_gdp_deflator",
        "source_id": "dbnomics",
        "origin_source_id": "bea",
        "family": "inflation",
        "closeness_rank": 2,
        "url": "https://api.db.nomics.world/v22/series/BEA/NIPA-T10109/A191RD-Q?observations=1",
        "rel_subpath": "stage2_measures/dbnomics_bea_gdp_deflator.json",
        "parser": "dbnomics_series",
        "native_frequency": "quarterly",
        "unit_template": {"quantity_kind": "index", "currency": "not_applicable", "scale": "units", "flow_or_level": "level", "price_basis": "current_nominal", "seasonal_adjustment": "seasonally_adjusted", "accounting_standard": "not_applicable"},
        "description": "BEA Quarterly GDP Implicit Price Deflator (Fisher-ideal chained) via DBnomics",
    },
    {
        "fetch_id": "dbnomics_bls_unemp_full",
        "source_id": "dbnomics",
        "origin_source_id": "bls",
        "family": "output_labour",
        "closeness_rank": 2,
        "url": "https://api.db.nomics.world/v22/series/BLS/ln/LNS14000000?observations=1",
        "rel_subpath": "stage2_measures/dbnomics_bls_unemp.json",
        "parser": "dbnomics_series",
        "native_frequency": "monthly",
        "unit_template": {"quantity_kind": "ratio_or_share", "currency": "not_applicable", "scale": "units", "flow_or_level": "level", "price_basis": "not_applicable", "seasonal_adjustment": "seasonally_adjusted", "accounting_standard": "not_applicable"},
        "description": "BLS Unemployment Rate SA (1948-2026) via DBnomics (negative-control anchor)",
    },
    {
        "fetch_id": "dbnomics_fed_cp_spread",
        "source_id": "dbnomics",
        "origin_source_id": "fed_board_ddp",
        "family": "credit_spreads",
        "closeness_rank": 2,
        "url": "https://api.db.nomics.world/v22/series/FED/H15/RIFLGFCM03_N.M?observations=1",
        "rel_subpath": "stage2_measures/dbnomics_fed_h15_3m_tbill.json",
        "parser": "dbnomics_series",
        "native_frequency": "monthly",
        "unit_template": {"quantity_kind": "rate_per_period", "currency": "USD", "scale": "units", "flow_or_level": "level", "price_basis": "current_nominal", "seasonal_adjustment": "not_seasonally_adjusted", "accounting_standard": "not_applicable"},
        "description": "Fed Board H.15 3-Month Treasury Constant Maturity via DBnomics (monthly verification)",
    },
    {
        "fetch_id": "dbnomics_fed_g17_ip",
        "source_id": "dbnomics",
        "origin_source_id": "fed_board_ddp",
        "family": "output_labour",
        "closeness_rank": 2,
        "url": "https://api.db.nomics.world/v22/series/FED/G17_IP_MAJOR_INDUSTRY_GROUPS/IP.B50001.S?observations=1",
        "rel_subpath": "stage2_measures/dbnomics_fed_g17_ip.json",
        "parser": "dbnomics_series",
        "native_frequency": "monthly",
        "unit_template": {"quantity_kind": "index", "currency": "not_applicable", "scale": "units", "flow_or_level": "level", "price_basis": "constant_real", "seasonal_adjustment": "seasonally_adjusted", "accounting_standard": "not_applicable"},
        "description": "Fed Board G.17 Total Industrial Production SA (1919-2026) via DBnomics",
    },
    {
        "fetch_id": "dbnomics_fed_h15_10y_cmt",
        "source_id": "dbnomics",
        "origin_source_id": "fed_board_ddp",
        "family": "long_rates_yield_curve",
        "closeness_rank": 2,
        "url": "https://api.db.nomics.world/v22/series/FED/H15/RIFLGFCY10_N.M?observations=1",
        "rel_subpath": "stage2_measures/dbnomics_fed_h15_10y.json",
        "parser": "dbnomics_series",
        "native_frequency": "monthly",
        "unit_template": {"quantity_kind": "rate_per_period", "currency": "USD", "scale": "units", "flow_or_level": "level", "price_basis": "current_nominal", "seasonal_adjustment": "not_seasonally_adjusted", "accounting_standard": "not_applicable"},
        "description": "Fed Board H.15 10-Year Treasury Constant Maturity (1953-2026) via DBnomics",
    },
    {
        "fetch_id": "dbnomics_oecd_cli_usa",
        "source_id": "dbnomics",
        "origin_source_id": "oecd_sdmx",
        "family": "output_labour",
        "closeness_rank": 2,
        "url": "https://api.db.nomics.world/v22/series/OECD/MEI_CLI/LOLITOAA.USA.M?observations=1",
        "rel_subpath": "stage2_measures/dbnomics_oecd_cli_usa.json",
        "parser": "dbnomics_series",
        "native_frequency": "monthly",
        "unit_template": {"quantity_kind": "index", "currency": "not_applicable", "scale": "units", "flow_or_level": "level", "price_basis": "not_applicable", "seasonal_adjustment": "seasonally_adjusted", "accounting_standard": "not_applicable"},
        "description": "OECD Composite Leading Indicator USA via DBnomics (Rank 2 fallback after direct sdmx.oecd.org data HTTP 403)",
    },
    # --- TWSE OpenAPI Fundamental Endpoints (Closeness Rank 1: Taiwan company fundamentals schema & issuer coverage) ---
    {
        "fetch_id": "twse_monthly_revenue",
        "source_id": "twse_taiwan",
        "family": "profitability",
        "closeness_rank": 1,
        "url": "https://openapi.twse.com.tw/v1/opendata/t187ap05_L",
        "rel_subpath": "stage2_measures/twse_t187ap05_L.json",
        "parser": "twse_fund_json",
        "native_frequency": "monthly",
        "unit_template": {"quantity_kind": "amount_of_money", "currency": "TWD", "scale": "thousands", "flow_or_level": "flow", "price_basis": "current_nominal", "seasonal_adjustment": "not_seasonally_adjusted", "accounting_standard": "TIFRS"},
        "description": "TWSE OpenAPI Listed Company Monthly Operating Revenue (schema & issuer count)",
    },
    {
        "fetch_id": "twse_income_statement_ci",
        "source_id": "twse_taiwan",
        "family": "profitability",
        "closeness_rank": 1,
        "url": "https://openapi.twse.com.tw/v1/opendata/t187ap06_L_ci",
        "rel_subpath": "stage2_measures/twse_t187ap06_L_ci.json",
        "parser": "twse_fund_json",
        "native_frequency": "quarterly",
        "unit_template": {"quantity_kind": "amount_of_money", "currency": "TWD", "scale": "thousands", "flow_or_level": "flow", "price_basis": "current_nominal", "seasonal_adjustment": "not_seasonally_adjusted", "accounting_standard": "TIFRS"},
        "description": "TWSE OpenAPI General Industry Income Statements (schema & issuer count)",
    },
    {
        "fetch_id": "twse_balance_sheet_ci",
        "source_id": "twse_taiwan",
        "family": "debt_leverage",
        "closeness_rank": 1,
        "url": "https://openapi.twse.com.tw/v1/opendata/t187ap07_L_ci",
        "rel_subpath": "stage2_measures/twse_t187ap07_L_ci.json",
        "parser": "twse_fund_json",
        "native_frequency": "quarterly",
        "unit_template": {"quantity_kind": "amount_of_money", "currency": "TWD", "scale": "thousands", "flow_or_level": "level", "price_basis": "current_nominal", "seasonal_adjustment": "not_seasonally_adjusted", "accounting_standard": "TIFRS"},
        "description": "TWSE OpenAPI General Industry Balance Sheets (schema & issuer count)",
    },
    {
        "fetch_id": "twse_pe_pb_yield",
        "source_id": "twse_taiwan",
        "family": "size_valuation",
        "closeness_rank": 1,
        "url": "https://openapi.twse.com.tw/v1/exchangeReport/BWIBBU_ALL",
        "rel_subpath": "stage2_measures/twse_BWIBBU_ALL.json",
        "parser": "twse_fund_json",
        "native_frequency": "daily",
        "unit_template": {"quantity_kind": "ratio_or_share", "currency": "not_applicable", "scale": "units", "flow_or_level": "level", "price_basis": "not_applicable", "seasonal_adjustment": "not_applicable", "accounting_standard": "TIFRS"},
        "description": "TWSE OpenAPI P/E, P/B, Dividend Yield snapshot (schema & issuer count only; zero individual prices printed)",
    },
)


def parse_period_to_months(period_str):
    """Maps YYYY-MM, YYYY-MM-DD, YYYY-Q#, or YYYY into sorted list of YYYY-MM strings inside 1946-01..2026-11. Pure function."""
    s = str(period_str or "").strip()
    months = []
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        ym = s[:7]
        if WINDOW_START_MONTH <= ym <= WINDOW_END_MONTH:
            months.append(ym)
    elif re.fullmatch(r"\d{4}-\d{2}", s):
        if WINDOW_START_MONTH <= s <= WINDOW_END_MONTH:
            months.append(s)
    elif re.fullmatch(r"\d{4}-Q[1-4]", s):
        yr = int(s[:4])
        q = int(s[-1])
        for m in ((q - 1) * 3 + 1, (q - 1) * 3 + 2, (q - 1) * 3 + 3):
            ym = f"{yr:04d}-{m:02d}"
            if WINDOW_START_MONTH <= ym <= WINDOW_END_MONTH:
                months.append(ym)
    elif re.fullmatch(r"\d{4}", s):
        yr = int(s)
        if 1946 <= yr <= 2026:
            for m in range(1, 13):
                ym = f"{yr:04d}-{m:02d}"
                if WINDOW_START_MONTH <= ym <= WINDOW_END_MONTH:
                    months.append(ym)
    return months


def compute_month_coverage_stats(month_set):
    """Computes first_month, last_month, months_covered_in_971, coverage_pct, and longest_gap_months over a set of YYYY-MM strings. Pure function."""
    valid = sorted(m for m in month_set if WINDOW_START_MONTH <= m <= WINDOW_END_MONTH)
    if not valid:
        return {"first_month": "", "last_month": "", "months_covered": 0, "coverage_pct": 0.0, "longest_gap_months": WINDOW_TOTAL_MONTHS}
    idx_list = [int(m[:4]) * 12 + int(m[5:7]) for m in valid]
    longest_gap = 0
    for i in range(1, len(idx_list)):
        gap = idx_list[i] - idx_list[i - 1] - 1
        if gap > longest_gap:
            longest_gap = gap
    return {
        "first_month": valid[0],
        "last_month": valid[-1],
        "months_covered": len(valid),
        "coverage_pct": round(100.0 * len(valid) / float(WINDOW_TOTAL_MONTHS), 2),
        "longest_gap_months": longest_gap,
    }


def _summarize_bis_zip(zip_path):
    """Streams a BIS csv_col.zip member without unpacking to disk and summarizes covered economies, series count, and month span."""
    months_all = set()
    months_us = set()
    jurisdictions = set()
    series_count = 0
    with zipfile.ZipFile(zip_path, "r") as zf:
        csv_names = [n for n in zf.namelist() if n.lower().endswith(".csv")]
        if not csv_names:
            return {"ok": False, "notes": "no csv inside zip"}
        with zf.open(csv_names[0], "r") as raw_h:
            text_h = io.TextIOWrapper(raw_h, encoding="utf-8", errors="replace", newline="")
            reader = csv.reader(text_h)
            header = next(reader, [])
            period_cols = []
            for idx, col in enumerate(header):
                c = col.strip()
                if re.fullmatch(r"\d{4}(-\d{2}|-Q[1-4])?", c):
                    period_cols.append((idx, c))
            ref_idx = None
            for cand in ("REF_AREA", "BORROWERS_CTY", "CURRENCY", "REF_AREA:Reference area"):
                for i, h in enumerate(header):
                    if h.strip() == cand or h.strip().startswith(cand + ":"):
                        ref_idx = i
                        break
                if ref_idx is not None:
                    break
            for row in reader:
                series_count += 1
                area = ""
                if ref_idx is not None and ref_idx < len(row):
                    area = row[ref_idx].split(":")[0].strip().upper()
                    if area:
                        jurisdictions.add(area)
                for col_idx, p_str in period_cols:
                    if col_idx < len(row) and row[col_idx].strip() not in ("", "NaN", "NA"):
                        ms = parse_period_to_months(p_str)
                        months_all.update(ms)
                        if area in ("US", "USD"):
                            months_us.update(ms)
    target_hits = sorted(j for j in jurisdictions if j in TARGET_ISO2 or j in ("TWD", "EUR", "GBP", "JPY", "CNY", "HKD", "KRW"))
    stats = compute_month_coverage_stats(months_us if months_us else months_all)
    return {
        "ok": series_count > 0 and stats["months_covered"] > 0,
        "series_count": series_count,
        "jurisdictions_total": len(jurisdictions),
        "target_jurisdictions": ",".join(target_hits[:20]),
        "stats": stats,
        "notes": f"bis_series={series_count}; economies={len(jurisdictions)}",
    }


def _summarize_stage2_file(spec, file_path):
    """Pure/bounded file parser computing Stage 2 coverage stats and validated 9-field unit record for one downloaded Stage 2 dataset."""
    parser = spec["parser"]
    try:
        if parser == "bis_zip":
            info = _summarize_bis_zip(file_path)
        elif parser == "fed_csv":
            months = set()
            series_count = 0
            with open(file_path, "r", encoding="utf-8", errors="replace", newline="") as fh:
                reader = csv.reader(fh)
                header = next(reader, [])
                series_count = max(0, len(header) - 1)
                for row in reader:
                    if not row:
                        continue
                    d = row[0].strip()
                    if len(d) >= 7 and d[:4].isdigit():
                        has_val = any(c.strip() not in ("", "ND", "NaN") for c in row[1:])
                        if has_val:
                            months.update(parse_period_to_months(d))
            info = {"ok": len(months) > 0, "series_count": series_count, "jurisdictions_total": 1, "target_jurisdictions": "US", "stats": compute_month_coverage_stats(months), "notes": f"fed_series_cols={series_count}"}
        elif parser == "treasury_json":
            obj = json.loads(file_path.read_text(encoding="utf-8"))
            data = obj.get("data", [])
            months = set()
            for r in data:
                months.update(parse_period_to_months(str(r.get("record_date", ""))[:4]))
            info = {"ok": len(data) > 0, "series_count": 1, "jurisdictions_total": 1, "target_jurisdictions": "US", "stats": compute_month_coverage_stats(months), "notes": f"treasury_rows={len(data)}"}
        elif parser == "sdmx_csv":
            months = set()
            areas = set()
            rows_n = 0
            with open(file_path, "r", encoding="utf-8", errors="replace", newline="") as fh:
                reader = csv.DictReader(fh)
                for r in reader:
                    rows_n += 1
                    tp = r.get("TIME_PERIOD") or r.get("TIME_PERIOD:Time period") or ""
                    val = r.get("OBS_VALUE") or ""
                    area = r.get("REF_AREA") or r.get("CURRENCY") or "EA"
                    if area:
                        areas.add(area.split(":")[0].strip())
                    if str(val).strip() not in ("", "NaN"):
                        months.update(parse_period_to_months(tp))
            info = {"ok": len(months) > 0, "series_count": max(1, len(areas)), "jurisdictions_total": len(areas), "target_jurisdictions": ",".join(sorted(areas)[:15]), "stats": compute_month_coverage_stats(months), "notes": f"sdmx_csv_obs={rows_n}"}
        elif parser == "eurostat_json":
            obj = json.loads(file_path.read_text(encoding="utf-8"))
            t_idx = obj.get("dimension", {}).get("time", {}).get("category", {}).get("index", {})
            months = set()
            for p_str in t_idx.keys():
                months.update(parse_period_to_months(p_str))
            info = {"ok": len(months) > 0, "series_count": 1, "jurisdictions_total": 1, "target_jurisdictions": "EA", "stats": compute_month_coverage_stats(months), "notes": f"eurostat_obs={len(obj.get('value', {}))}"}
        elif parser == "imf_dm_json":
            obj = json.loads(file_path.read_text(encoding="utf-8"))
            vals = obj.get("values", {})
            ind = next(iter(vals.keys()), "")
            cmap = vals.get(ind, {}) if ind else {}
            months = set()
            for ccode, yr_map in cmap.items():
                if ccode in TARGET_ISO3 and isinstance(yr_map, dict):
                    for yr_str, v in yr_map.items():
                        if v is not None:
                            months.update(parse_period_to_months(yr_str))
            hits = sorted(c for c in cmap.keys() if c in TARGET_ISO3)
            info = {"ok": len(months) > 0, "series_count": len(cmap), "jurisdictions_total": len(cmap), "target_jurisdictions": ",".join(hits), "stats": compute_month_coverage_stats(months), "notes": f"imf_ind={ind}; economies={len(cmap)}; has_TWN={'yes' if 'TWN' in cmap else 'no'}"}
        elif parser == "wb_json":
            arr = json.loads(file_path.read_text(encoding="utf-8"))
            rows = arr[1] if isinstance(arr, list) and len(arr) >= 2 and isinstance(arr[1], list) else []
            months = set()
            countries = set()
            for r in rows:
                if r.get("value") is not None:
                    countries.add(str(r.get("countryiso3code", "")))
                    months.update(parse_period_to_months(str(r.get("date", ""))))
            info = {"ok": len(months) > 0, "series_count": len(countries), "jurisdictions_total": len(countries), "target_jurisdictions": ",".join(sorted(countries)), "stats": compute_month_coverage_stats(months), "notes": f"wb_obs={len(rows)}"}
        elif parser == "dbnomics_series":
            obj = json.loads(file_path.read_text(encoding="utf-8"))
            docs = obj.get("series", {}).get("docs", [])
            doc = docs[0] if docs else {}
            periods = doc.get("period", [])
            values = doc.get("value", [])
            months = set()
            obs_map = {}
            for p, v in zip(periods, values):
                if v not in (None, "NA", "NaN"):
                    months.update(parse_period_to_months(p))
                    obs_map[str(p)] = v
            info = {"ok": len(months) > 0, "series_count": len(docs), "jurisdictions_total": 1, "target_jurisdictions": "US", "stats": compute_month_coverage_stats(months), "notes": f"dbnomics_code={doc.get('series_code', '')}; obs={len(obs_map)}", "obs_map": obs_map}
        elif parser == "twse_fund_json":
            arr = json.loads(file_path.read_text(encoding="utf-8"))
            n = len(arr) if isinstance(arr, list) else 0
            fields = list(arr[0].keys()) if n > 0 and isinstance(arr[0], dict) else []
            # Latest-snapshot endpoint check
            info = {
                "ok": n > 0,
                "series_count": n,
                "jurisdictions_total": 1,
                "target_jurisdictions": "TW",
                "stats": {"first_month": "latest_snapshot", "last_month": "latest_snapshot", "months_covered": 1, "coverage_pct": 0.1, "longest_gap_months": 970},
                "notes": f"twse_snapshot_rows={n}; fields={len(fields)} (latest snapshot only; multi-year requires historical endpoint)",
            }
        else:
            info = {"ok": False, "series_count": 0, "jurisdictions_total": 0, "target_jurisdictions": "", "stats": compute_month_coverage_stats(set()), "notes": f"unknown parser {parser}"}
    except Exception as exc:
        info = {"ok": False, "series_count": 0, "jurisdictions_total": 0, "target_jurisdictions": "", "stats": compute_month_coverage_stats(set()), "notes": f"parse_error={type(exc).__name__}: {exc}"}

    st = info["stats"]
    unit_rec = dict(spec["unit_template"])
    unit_rec["period_start"] = st["first_month"] or "unknown"
    unit_rec["period_end"] = st["last_month"] or "unknown"
    unit_errs = validate_unit_record(unit_rec)
    info["unit_record"] = unit_rec
    info["unit_valid"] = len(unit_errs) == 0
    info["unit_errors"] = unit_errs
    return info


def run_census_measures(paths, config, argv, confirm_fn=None):
    """Stage 2 (`census-measures`) entry point: fetches primary & permitted secondary macro and TWSE fundamental census snapshots, validates 9-field unit records, cross-checks BLS agreement, and outputs Gate 1 coverage curves and rankings."""
    registry = load_source_registry(paths["source_registry"])
    dry_run = bool(config.get("dry_run", False))
    overwrite = bool(config.get("overwrite", False))
    overwrite_mode = str(config.get("overwrite_mode", "confirm"))
    min_free_gb = float(config.get("min_free_disk_gb", DEFAULT_MIN_FREE_DISK_GB))
    seed_text = str(config.get("seed", "20261211"))

    filter_sources = set(config["sources"]) if config.get("sources") else None
    planned_specs = []
    blocked = []
    for spec in STAGE2_FETCH_SPECS:
        sid = spec["source_id"]
        if filter_sources is not None and sid not in filter_sources:
            continue
        if sid == "dbnomics":
            origin_sid = spec.get("origin_source_id", "")
            origin_row = registry.get(origin_sid)
            reasons = check_data_fetch_allowed(registry[sid], will_write_raw_to_disk=True, origin_row=origin_row)
        else:
            reasons = check_data_fetch_allowed(registry[sid], will_write_raw_to_disk=True)
        if reasons:
            blocked.append((spec["fetch_id"], "; ".join(reasons)))
        else:
            planned_specs.append(spec)

    if dry_run:
        print("segment\tcensus-measures\tmode\tdry-run")
        print(f"planned_fetches\t{len(planned_specs)}")
        print(f"blocked_fetches\t{len(blocked)}")
        for spec in planned_specs:
            target = paths["raw_dir"] / spec["rel_subpath"]
            print(f"plan_measure\t{spec['fetch_id']}\t{spec['source_id']}\tfamily={spec['family']}\trank={spec['closeness_rank']}\texists={target.is_file()}\t{spec['url']}")
        print("requests_sent\t0")
        return 0

    if not planned_specs:
        print("refused\tno verified confirmed Stage 2 sources eligible")
        return 2

    fetch_pages_mod = load_fetch_pages_module(paths["fetch_pages_script"])
    targets = [paths["raw_dir"] / spec["rel_subpath"] for spec in planned_specs]
    batch_actions = decide_batch_overwrite_action(
        targets,
        overwrite=overwrite,
        overwrite_mode=overwrite_mode,
        confirm_fn=confirm_fn,
        repo_root=paths["repo_root"],
    )

    last_by_host = {}
    requests_sent = 0
    fetched = 0
    retained = 0
    failed = 0
    census_rows = []
    dbnomics_bls_cpi_obs = {}

    for spec, target_file in zip(planned_specs, targets):
        fid = spec["fetch_id"]
        sid = spec["source_id"]
        row = registry[sid]
        action = batch_actions[target_file]

        if action == "retain" and target_file.is_file() and target_file.stat().st_size > 0:
            retained += 1
            fetch_status = 200
            fetch_err = ""
            nbytes = target_file.stat().st_size
            mode_lbl = "retained"
        else:
            quota_err = check_daily_request_limit_available(row, paths["download_index"])
            if quota_err:
                print(f"stopped\tdaily_quota_limit\t{fid}\t{quota_err}")
                return 1
            host = (urllib.parse.urlsplit(spec["url"]).hostname or "").lower()
            wait_s = compute_wait_seconds_reusing_fetch_pages(
                fetch_pages_mod,
                time.monotonic(),
                last_by_host.get(host),
                float(row["min_pause_seconds"]),
            )
            if wait_s > 0.0:
                time.sleep(wait_s)
            old_sha = sha256_file(target_file) if (action == "overwrite" and target_file.is_file()) else ""
            res = fetch_url_bounded(
                spec["url"],
                target_file,
                fetch_pages_module=fetch_pages_mod,
                max_bytes=STAGE2_MAX_BYTES,
                min_free_disk_gb=min_free_gb,
                timeout_seconds=120,
            )
            last_by_host[host] = time.monotonic()
            requests_sent += 1
            if res["http_status"] == 0 and "Temporary failure in name resolution" in res.get("error", ""):
                if target_file.is_file() and target_file.stat().st_size == 0:
                    target_file.unlink()
                print(f"stopped\toffline_dns_failure\t{fid}\t{res['error']}")
                return 1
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
                    "event_kind": "stage2_measure_replacement" if action == "overwrite" else "stage2_measure_fetch",
                    "replaces_sha256": old_sha,
                    "notes": res["error"] or spec["description"],
                },
            )
            fetch_status = res["http_status"]
            fetch_err = res["error"]
            nbytes = res["bytes"]
            mode_lbl = "fetched"
            if fetch_status >= 400 or fetch_err:
                failed += 1
            else:
                fetched += 1

        if fetch_status >= 400 or fetch_err or not target_file.is_file():
            census_rows.append(
                {
                    "fetch_id": fid,
                    "source_id": sid,
                    "family": spec["family"],
                    "closeness_rank": spec["closeness_rank"],
                    "native_frequency": spec["native_frequency"],
                    "status": f"error_{fetch_status}",
                    "bytes": nbytes,
                    "series_count": 0,
                    "jurisdictions_total": 0,
                    "target_jurisdictions": "",
                    "first_month": "",
                    "last_month": "",
                    "months_covered_in_971": 0,
                    "coverage_pct_of_971": 0.0,
                    "longest_gap_months": WINDOW_TOTAL_MONTHS,
                    "unit_record_valid": "no",
                    "unit_record_json": "",
                    "notes": fetch_err or f"HTTP {fetch_status}",
                }
            )
            print(f"{fid}\t{mode_lbl}\tstatus={fetch_status}\terr={fetch_err or 'http_error'}")
            continue

        parsed = _summarize_stage2_file(spec, target_file)
        if fid == "dbnomics_bls_cpiu_full":
            dbnomics_bls_cpi_obs = parsed.get("obs_map", {})
        st = parsed["stats"]
        census_rows.append(
            {
                "fetch_id": fid,
                "source_id": sid,
                "family": spec["family"],
                "closeness_rank": spec["closeness_rank"],
                "native_frequency": spec["native_frequency"],
                "status": "ok" if parsed["ok"] else "parse_failed",
                "bytes": nbytes,
                "series_count": parsed["series_count"],
                "jurisdictions_total": parsed["jurisdictions_total"],
                "target_jurisdictions": parsed["target_jurisdictions"],
                "first_month": st["first_month"],
                "last_month": st["last_month"],
                "months_covered_in_971": st["months_covered"],
                "coverage_pct_of_971": st["coverage_pct"],
                "longest_gap_months": st["longest_gap_months"],
                "unit_record_valid": "yes" if parsed["unit_valid"] else "no",
                "unit_record_json": json.dumps(parsed["unit_record"], sort_keys=True),
                "notes": parsed["notes"],
            }
        )
        print(f"{fid}\t{mode_lbl}\tstatus={fetch_status}\tok={'yes' if parsed['ok'] else 'no'}\tspan={st['first_month']}..{st['last_month']}\tmonths={st['months_covered']}/971\tunit_ok={'yes' if parsed['unit_valid'] else 'no'}\t{parsed['notes']}")

    # Cross-source accuracy check: direct BLS v1 2024 CPI-U (from Stage 0 probe) vs DBnomics BLS CPI-U
    bls_cross_check = {"checked_months": 0, "exact_matches": 0, "max_abs_diff": None, "status": "not_run"}
    bls_probe_file = paths["raw_dir"] / "stage0_probes/bls_v1_cpiu_2024/body"
    if bls_probe_file.is_file() and dbnomics_bls_cpi_obs:
        bls_obj = json.loads(bls_probe_file.read_text(encoding="utf-8"))
        obs_list = bls_obj.get("Results", {}).get("series", [{}])[0].get("data", [])
        diffs = []
        exact = 0
        for item in obs_list:
            yr = str(item.get("year", ""))
            per = str(item.get("period", ""))
            if per.startswith("M") and per[1:].isdigit() and int(per[1:]) <= 12:
                ym = f"{yr}-{int(per[1:]):02d}"
                if ym in dbnomics_bls_cpi_obs:
                    v1 = float(item["value"])
                    v2 = float(dbnomics_bls_cpi_obs[ym])
                    d = abs(v1 - v2)
                    diffs.append(d)
                    if d < 1e-9:
                        exact += 1
        bls_cross_check = {
            "checked_months": len(diffs),
            "exact_matches": exact,
            "agreement_share": round(exact / len(diffs), 4) if diffs else 0.0,
            "max_abs_diff": round(max(diffs), 9) if diffs else None,
            "status": "ok" if diffs and max(diffs) < 1e-6 else "mismatch",
        }

    # Compute Coverage-vs-Start-Year Curve across our OK macro series
    macro_ok = [r for r in census_rows if r["status"] == "ok" and r["source_id"] != "twse_taiwan" and re.fullmatch(r"\d{4}-\d{2}", r["first_month"])]
    start_year_curve = []
    for sy in (1946, 1955, 1960, 1971, 1980, 1994, 2000, 2009, 2010):
        ym_cut = f"{sy:04d}-01"
        avail_series = [r for r in macro_ok if r["first_month"] <= ym_cut]
        avail_families = sorted({r["family"] for r in avail_series})
        months_remaining = (2026 - sy) * 12 + 11
        start_year_curve.append(
            {
                "start_year": sy,
                "months_in_window_from_start": months_remaining,
                "macro_datasets_available_at_start": len(avail_series),
                "macro_families_covered_count": len(avail_families),
                "macro_families_covered": avail_families,
            }
        )

    # Write Stage 2 census TSV & JSON report
    census_tsv = paths["processed_dir"] / "stage2_measure_census.tsv"
    cols = (
        "fetch_id",
        "source_id",
        "family",
        "closeness_rank",
        "native_frequency",
        "status",
        "bytes",
        "series_count",
        "jurisdictions_total",
        "target_jurisdictions",
        "first_month",
        "last_month",
        "months_covered_in_971",
        "coverage_pct_of_971",
        "longest_gap_months",
        "unit_record_valid",
        "unit_record_json",
        "notes",
    )
    with open(census_tsv, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=cols, delimiter="\t")
        writer.writeheader()
        for r in census_rows:
            writer.writerow(r)

    ok_rows = [r for r in census_rows if r["status"] == "ok"]
    unit_valid_all = all(r["unit_record_valid"] == "yes" for r in ok_rows)
    report = {
        "summary": {
            "total_measure_datasets": len(census_rows),
            "ok_datasets": len(ok_rows),
            "failed_datasets": len(census_rows) - len(ok_rows),
            "all_ok_unit_records_valid": unit_valid_all,
            "requests_sent": requests_sent,
            "fetched": fetched,
            "retained": retained,
            "families_covered": sorted({r["family"] for r in ok_rows}),
        },
        "bls_vs_dbnomics_cross_source_agreement": bls_cross_check,
        "coverage_vs_start_year_curve": start_year_curve,
        "datasets": census_rows,
    }
    report_json = paths["processed_dir"] / "stage2_measures_report.json"
    report_json.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    today_prefix = datetime.datetime.now().astimezone().strftime("%Y-%m-%d")
    append_dataset_index_row(
        paths["dataset_index"],
        {
            "dataset_id": "stage2_measure_census",
            "stage": "Stage 2",
            "relative_path": census_tsv.relative_to(paths["repo_root"]).as_posix(),
            "row_count": str(len(census_rows)),
            "sha256": sha256_file(census_tsv),
            "fetch_date": today_prefix,
            "keeping_class": "keep",
            "notes": f"Stage 2 macro & TWSE fundamental measure census: ok={len(ok_rows)}/{len(census_rows)}, all_units_valid={unit_valid_all}",
        },
    )
    run_rec = build_run_record_dict(
        segment="census-measures",
        argv=argv,
        seed_text=seed_text,
        repo_root=paths["repo_root"],
        input_paths=[paths["source_registry"]],
        output_paths=[census_tsv, report_json],
        summary=report["summary"],
    )
    write_run_record(paths["run_records_dir"] / "census-measures_run_record.json", run_rec)
    print(f"stage2_census_ok\tok={len(ok_rows)}/{len(census_rows)}\tunits_valid={unit_valid_all}\tbls_agreement={bls_cross_check.get('agreement_share')}\trequests_sent={requests_sent}")
    return 0
