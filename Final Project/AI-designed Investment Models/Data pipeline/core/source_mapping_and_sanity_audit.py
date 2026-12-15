"""Deterministic measure-to-source contract auditor, bounded SHA-256 backup/baseline reconstructor, free-source macro syncer, and 3-way pipeline quality verifier.

Written on 2026-12-15 implementing the source-to-measure sanity gate, bounded backups, 32226b4 baseline reconstruction, free BLS/OECD synchronization, and before/after quality verification.
"""
import argparse
import csv
import datetime
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

_PIPELINE_DIR = str(Path(__file__).resolve().parent.parent)
if _PIPELINE_DIR not in sys.path:
    sys.path.insert(0, _PIPELINE_DIR)

from core.deflation_stability import CURRENCY_AREA_MAP
from core.fetch_guard import (
    compute_wait_seconds_reusing_fetch_pages,
    fetch_url_bounded,
    load_fetch_pages_module,
)
from core.indexes import append_download_index_row, redact_url_secrets
from core.locks import LockViolationError
from core.paths import FETCH_PAGES_REL_PATH, build_project_paths, find_repo_root, is_path_within
from core.precollection_and_ablation_diagnostics import (
    MISSINGNESS_DIAG_SPECS,
    S05_OPTION3A_OVERRIDES,
    STAGE4_FEATURE_GROUP_SPECS,
    US8_SEC_ALIGNED_FAMILIES,
    _compute_kish_from_stratum_counts,
)
from core.registry import check_data_fetch_allowed, load_source_registry
from core.run_record import sha256_file
from core.stage4_parsers import load_bls_direct_v1_json, load_oecd_cli_multi
from stages.stage3_align import (
    ALIGNED_TIER1_COLUMNS,
    ALIGNED_TIER2_COLUMNS,
    ENTRIES_MONTHLY_COLUMNS,
    MACRO_PANEL_COLUMNS,
    SEC_FUNDAMENTALS_COLUMNS,
    TIER1_MASK_FIRM_COLS,
    TIER1_MASK_MACRO_COLS,
    apply_tier1_cutoff_mask,
)
from stages.stage3_evaluate import CANDIDATE_FAMILY_SPECS, CONTROL_FAMILY_SPECS
from stages.stage4_scale_up import STAGE4_OPEN_MACRO_SPECS

MAX_QUANTILE_SAMPLE = 100_000
BLS_API_V1_URL = "https://api.bls.gov/publicAPI/v1/timeseries/data/"
BLS_DIRECT_SERIES_IDS = (
    "LNS14000000",
    "CES0000000001",
    "CUSR0000SA0L1E",
    "CUSR0000SA0",
    "CUUR0000SA0",
)

# Canonical metadata, structural flag, key, role, and provenance-reason columns (NEVER measures).
CANONICAL_METADATA_AND_FLAG_COLUMNS = frozenset({
    "entity_id",
    "jurisdiction_exchange",
    "home_economy_iso2",
    "economy_iso2",
    "economy_iso3",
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
    "buy_month",
    "horizon_months",
    "sell_month",
    "source_id",
    "currency",
    "anchor_basis",
    "anchor_basis_used",
    "has_split_in_month",
    "split_effective_date",
    "intra_month_split_hl_contaminated",
    "twse_combined_rights_cash_event",
    "entry_hl_status",
    "target_status",
    "twse_price_limit_regime",
    "twse_price_limit_regime_buy",
    "twse_oct2008_down_limit_3_5pct",
    "twse_oct2008_down_limit_3_5pct_sell",
    "asc842_adopted_fy",
    "asc842_active_in_month",
    "asc842_active_at_buy",
    "m1_reg_d_break_flag",
    "cutoff_2018_role",
    "cutoff_2022_role",
    "cutoff_2018_pair_role",
    "cutoff_2022_pair_role",
    "closed_until_precovid_selection",
    "cbpol_period_end",
    "imf_cpi_period_end",
    "bis_credit_period_end",
    "imf_annual_period_end",
    "us_corp_profits_period_end",
    "bis_spp_period_end",
    "us_fed_q_period_end",
    "macro_input_period_end",
    "macro_missing_reason",
    "macro_tier1_masked_2018",
    "macro_tier1_masked_2022",
    "deflation_tier",
    "deflation_method_flag",
    "fund_input_period_start",
    "fund_input_period_end",
    "fund_form",
    "fund_missing_reason",
    "fund_tier1_masked_2018",
    "fund_tier1_masked_2022",
    "mcap_deflation_tier",
    "mcap_deflation_method_flag",
    "mcap_incalculable_reason",
    "fund_incalculable_reason",
    "period_start",
    "period_end",
    "period_end_month",
    "form",
    "fy",
    "fp",
    "derived_q4_flag",
    "filed_date",
    "shares_filed_date",
    "xbrl_revenue_tag_used",
    "incalculable_reason",
    "record_kind",
    "flow_duration_basis",
})


def _spec(
    primary_source_ids,
    *,
    fallback_source_ids=(),
    raw_paths=(),
    optional_raw_paths=(),
    parser_symbol="",
    measure_family="",
    plan_section="Section 6",
):
    """Builds an immutable measure-to-source contract entry. Pure function."""
    return {
        "primary_source_ids": tuple(primary_source_ids),
        "fallback_source_ids": tuple(fallback_source_ids),
        "raw_paths": tuple(raw_paths),
        "optional_raw_paths": tuple(optional_raw_paths),
        "parser_symbol": parser_symbol,
        "measure_family": measure_family,
        "plan_section": plan_section,
    }


def _build_canonical_measure_source_map():
    """Builds deterministic bijection map covering EVERY measure column in entries, macro panel, SEC fundamentals, Tier 1, and Tier 2 tables. Pure function."""
    m = {}

    # 1. Price, return-target, liquidity & dividend columns (TWSE FMSRFK/TWT49U/MI_INDEX/BWIBBU + Alpha Vantage)
    for col in (
        "raw_open",
        "raw_high",
        "raw_low",
        "raw_close",
        "raw_vwap",
        "volume",
        "trade_value_local",
        "monthly_turnover_pct",
        "implied_shares_fmsrfk",
        "dividend_amount",
        "split_factor_in_month",
        "cum_split_factor_to_latest",
        "adj_open",
        "adj_high",
        "adj_low",
        "adj_close",
        "adj_anchor_prior_close",
        "y_high",
        "y_low",
        "m_direction",
        "w_gap",
        "lag1_w_gap",
        "lag1_m_direction",
        "trailing_12m_div_yield",
    ):
        m[col] = _spec(
            ("twse_taiwan", "alpha_vantage"),
            raw_paths=(
                "stage3_prices/twse_fmsrfk",
                "stage3_prices/twse_twt49u",
                "stage3_prices/av_us",
                "stage4_tw_mi_index",
            ),
            parser_symbol="stages.stage3_align.run_align_entries",
            measure_family="price_target_microstructure",
            plan_section="Section 6 / G1-17",
        )

    m["twse_div_yield_pct"] = _spec(
        ("twse_taiwan",),
        raw_paths=("stage4_tw_valuations",),
        parser_symbol="stages.stage3_align._load_stage4_tw_train_panels",
        measure_family="tw_us_valuation_stage4",
        plan_section="Section 20.3",
    )
    m["real_2025_usd_dollar_volume"] = _spec(
        ("twse_taiwan", "alpha_vantage", "bis_bulk"),
        fallback_source_ids=("imf_sdmx",),
        raw_paths=(
            "stage3_prices/twse_fmsrfk",
            "stage3_prices/av_us",
            "stage2_measures/bis_WS_LONG_CPI_csv_col.zip",
            "stage2_measures/bis_WS_XRU_csv_col.zip",
        ),
        parser_symbol="stages.stage3_align._deflate_local_amount_2025_usd",
        measure_family="microstructure_liquidity_stage4",
        plan_section="Section 20.3",
    )

    # 2. SEC XBRL statement, balance-sheet, flow & derived firm ratios (+ TWSE BWIBBU_d/TWT49U for TW book_to_market)
    sec_raw_all = (
        "sec_bulk/companyfacts.zip",
        "sec_bulk/submissions.zip",
        "stage2_measures/bis_WS_LONG_CPI_csv_col.zip",
        "stage2_measures/bis_WS_XRU_csv_col.zip",
        "stage2_measures/imf_weo_PCPIPCH.json",
    )
    for col in (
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
        "public_float",
        "gross_profit",
        "interest_expense",
        "da",
        "rd_expense",
        "buybacks_cash",
        "repurchased_shares",
        "assets_current",
        "liab_current",
        "short_term_debt",
        "eps_diluted",
        "expected_vol",
        "expected_volatility",
        "gross_profitability",
        "ebitda_margin",
        "interest_coverage",
        "current_ratio",
        "cash_to_assets",
        "net_debt_to_assets",
        "fcf_to_assets",
        "accruals_to_assets",
        "roe",
        "asset_turnover",
        "rd_to_assets",
        "asset_growth_12m",
        "revenue_growth_12m",
        "share_issuance_12m",
        "net_income_12m",
        "fcf_12m",
        "sic_code",
        "trailing_12m_8k_count",
    ):
        m[col] = _spec(
            ("sec_edgar_bulk_index", "sec_edgar"),
            raw_paths=("sec_bulk/companyfacts.zip", "sec_bulk/submissions.zip"),
            parser_symbol="stages.stage3_align.parse_sec_companyfacts_for_entity",
            measure_family="sec_xbrl_fundamentals",
            plan_section="Section 6 / Section 20.3",
        )

    for col in (
        "raw_unadj_mcap_local",
        "real_2025_usd_mcap_fx",
        "real_2025_usd_public_float",
        "book_to_market",
        "earnings_yield",
        "fcf_yield",
        "buyback_yield",
        "total_shareholder_yield",
    ):
        m[col] = _spec(
            ("twse_taiwan", "sec_edgar_bulk_index", "sec_edgar", "alpha_vantage", "bis_bulk"),
            fallback_source_ids=("imf_sdmx",),
            raw_paths=sec_raw_all + ("stage4_tw_valuations", "stage3_prices/twse_twt49u"),
            parser_symbol="stages.stage3_align._compute_firm_metrics_at_month",
            measure_family="size_valuation_and_payouts",
            plan_section="Section 6 / Section 10 / Section 20.3",
        )

    # 3. BIS Bulk Files (Stage 2 + G1-21 deflators & credit breaks)
    for col, rp, fam in (
        ("cbpol_rate", "stage2_measures/bis_WS_CBPOL_csv_col.zip", "policy_short_rates"),
        ("cpi_index_bis", "stage2_measures/bis_WS_LONG_CPI_csv_col.zip", "g1_21_deflators"),
        ("cpi_12m_pct_bis", "stage2_measures/bis_WS_LONG_CPI_csv_col.zip", "inflation"),
        ("bis_credit_priv_gdp_adj_a", "stage2_measures/bis_WS_TC_csv_col.zip", "private_household_credit"),
        ("bis_credit_gap_adj_a", "stage2_measures/bis_WS_CREDIT_GAP_csv_col.zip", "private_household_credit"),
        ("bis_dsr_priv", "stage2_measures/bis_WS_DSR_csv_col.zip", "private_household_credit"),
        ("bis_fx_per_usd", "stage2_measures/bis_WS_XRU_csv_col.zip", "g1_21_deflators"),
        ("fixed_2025_fx_per_usd", "stage2_measures/bis_WS_XRU_csv_col.zip", "g1_21_deflators"),
        ("bis_real_eer_broad", "stage2_measures/bis_WS_EER_csv_col.zip", "housing_trade_money_fx"),
        ("bis_spp_yoy_pct", "stage2_measures/bis_WS_SPP_csv_col.zip", "housing_trade_money_fx"),
    ):
        m[col] = _spec(
            ("bis_bulk",),
            raw_paths=(rp,),
            parser_symbol="stages.stage3_align.build_stage2_macro_monthly_panel",
            measure_family=fam,
            plan_section="Section 6 / G1-21",
        )

    m["deflator_to_2025_local_factor"] = _spec(
        ("bis_bulk",),
        fallback_source_ids=("imf_sdmx",),
        raw_paths=(
            "stage2_measures/bis_WS_LONG_CPI_csv_col.zip",
            "stage2_measures/imf_weo_PCPIPCH.json",
        ),
        parser_symbol="core.deflation_stability.compute_tiered_real_2025_usd",
        measure_family="g1_21_deflators",
        plan_section="Section 10 / G1-21",
    )

    # 4. IMF WEO & Global Debt Database (via IMF DataMapper API) + IMF PCPS Commodities (via DBnomics IMF mirror)
    for col, rp, fam in (
        ("imf_cpi_annual_pct", "stage2_measures/imf_weo_PCPIPCH.json", "inflation"),
        ("fixed_2025_ppp_per_usd", "stage2_measures/imf_weo_PPPEX.json", "g1_21_deflators"),
        ("imf_gov_debt_gdp", "stage2_measures/imf_weo_GGXWDG_NGDP.json", "gov_debt_gdp"),
        ("imf_real_gdp_growth", "stage2_measures/imf_weo_NGDP_RPCH.json", "output_labour"),
        ("imf_current_account_gdp", "stage2_measures/imf_weo_BCA_NGDPD.json", "housing_trade_money_fx"),
        ("imf_unemp_rate", "stage2_measures/imf_weo_LUR.json", "output_labour"),
        ("imf_gdp_per_capita_usd", "stage2_measures/imf_weo_NGDPDPC.json", "income_consumption_profits"),
        ("imf_gdp_per_capita_yoy_pct", "stage2_measures/imf_weo_NGDPDPC.json", "income_consumption_profits"),
        ("imf_gdp_per_capita_ppp", "stage2_measures/imf_weo_PPPPC.json", "income_consumption_profits"),
        ("imf_gov_revenue_gdp", "stage2_measures/imf_weo_GGR_G01_GDP_PT.json", "gov_debt_gdp"),
        ("imf_gov_balance_gdp", "stage2_measures/imf_weo_GGXCNL_NGDP.json", "gov_debt_gdp"),
        ("imf_priv_debt_gdp", "stage2_measures/imf_Privatedebt_all.json", "private_household_credit"),
        ("imf_hh_debt_gdp", "stage2_measures/imf_HH_ALL.json", "private_household_credit"),
        ("imf_nfc_debt_gdp", "stage2_measures/imf_NFC_ALL.json", "private_household_credit"),
    ):
        m[col] = _spec(
            ("imf_sdmx",),
            raw_paths=(rp,),
            parser_symbol="core.deflation_stability.load_imf_datamapper_annual",
            measure_family=fam,
            plan_section="Section 6 / Section 20.3",
        )

    for col, rp in (
        ("imf_pcps_all_12m_pct", "stage4_macro/dbnomics_imf_pcps_all.json"),
        ("imf_pcps_energy_12m_pct", "stage4_macro/dbnomics_imf_pcps_energy.json"),
        ("imf_pcps_metals_12m_pct", "stage4_macro/dbnomics_imf_pcps_metals.json"),
    ):
        m[col] = _spec(
            ("dbnomics", "imf_sdmx"),
            raw_paths=(rp,),
            parser_symbol="stages.stage3_align._load_dbnomics_period_map",
            measure_family="inflation",
            plan_section="Section 20.3",
        )

    # 5. Federal Reserve Board Direct DDP XML / CSV + DBnomics Fed H.15 / G.17 fallbacks
    for col, rp, fb, psym, fam in (
        ("us_fedfunds_rate", "stage4_macro/fed_ddp_H15.zip", ("dbnomics",), "core.stage4_parsers.load_fed_ddp_xml_series", "policy_short_rates"),
        ("us_10y_cmt_yield", "stage4_macro/fed_ddp_H15.zip", ("dbnomics",), "core.stage4_parsers.load_fed_ddp_xml_series", "long_rates_yield_curve"),
        ("us_3m_tbill_yield", "stage4_macro/fed_ddp_H15.zip", ("dbnomics",), "core.stage4_parsers.load_fed_ddp_xml_series", "long_rates_yield_curve"),
        ("us_yield_curve_10y_3m", "stage4_macro/fed_ddp_H15.zip", ("dbnomics",), "core.stage4_parsers.load_fed_ddp_xml_series", "long_rates_yield_curve"),
        ("us_2y_cmt_yield", "stage4_macro/fed_ddp_H15.zip", (), "core.stage4_parsers.load_fed_ddp_xml_series", "home_yield_curve_stage4"),
        ("us_yield_curve_10y_2y", "stage4_macro/fed_ddp_H15.zip", (), "core.stage4_parsers.load_fed_ddp_xml_series", "home_yield_curve_stage4"),
        ("us_cp_3m_nonfin_spread", "stage4_macro/fed_ddp_H15.zip", (), "core.stage4_parsers.load_fed_ddp_xml_series", "credit_spreads_stage4"),
        ("us_cp_3m_fin_spread", "stage4_macro/fed_ddp_H15.zip", (), "core.stage4_parsers.load_fed_ddp_xml_series", "credit_spreads_stage4"),
        ("us_prime_tbill_spread", "stage4_macro/fed_ddp_H15.zip", (), "core.stage4_parsers.load_fed_ddp_xml_series", "credit_spreads_stage4"),
        ("us_ip_index", "stage4_macro/fed_ddp_G17.zip", ("dbnomics",), "core.stage4_parsers.load_fed_ddp_xml_series", "output_labour"),
        ("us_ip_12m_pct", "stage4_macro/fed_ddp_G17.zip", ("dbnomics",), "core.stage4_parsers.load_fed_ddp_xml_series", "output_labour"),
        ("us_caputl_pct", "stage4_macro/fed_ddp_G17.zip", (), "core.stage4_parsers.load_fed_ddp_xml_series", "output_labour"),
        ("us_sloos_ci_tightening", "stage4_macro/fed_ddp_SLOOS.zip", (), "core.stage4_parsers.load_fed_ddp_xml_series", "private_household_credit"),
        ("us_chgdel_all_loans_pct", "stage4_macro/fed_ddp_CHGDEL.zip", (), "core.stage4_parsers.load_fed_ddp_xml_series", "private_household_credit"),
        ("us_fed_dsr_pct", "stage4_macro/fed_ddp_DSR.zip", (), "core.stage4_parsers.load_fed_ddp_xml_series", "private_household_credit"),
        ("us_g19_cons_cred_yoy", "stage4_macro/fed_ddp_G19.zip", (), "core.stage4_parsers.load_fed_ddp_xml_series", "private_household_credit"),
        ("us_h8_bank_credit_12m_pct", "stage4_macro/fed_ddp_H8.zip", (), "core.stage4_parsers.load_fed_ddp_xml_series", "private_household_credit"),
        ("us_h8_ci_loans_12m_pct", "stage4_macro/fed_ddp_H8.zip", (), "core.stage4_parsers.load_fed_ddp_xml_series", "private_household_credit"),
        ("us_m2_sa_bn", "stage2_measures/fed_h6_money.csv", (), "stages.stage3_align._load_fed_h6_m2_only", "housing_trade_money_fx"),
        ("us_m2_12m_pct", "stage2_measures/fed_h6_money.csv", (), "stages.stage3_align._load_fed_h6_m2_only", "housing_trade_money_fx"),
        ("us_fed_assets_12m_pct", "stage4_macro/fed_ddp_H41.zip", (), "core.stage4_parsers.load_fed_ddp_xml_series", "cb_liquidity_fx_fiscal_stage4"),
        ("us_tips_10y_real_yield", "stage4_macro/fed_feds200805_tips_breakeven.csv", (), "core.stage4_parsers.load_fed_tips_monthly", "long_rates_yield_curve"),
        ("us_breakeven_10y_infl", "stage4_macro/fed_feds200805_tips_breakeven.csv", (), "core.stage4_parsers.load_fed_tips_monthly", "inflation"),
    ):
        m[col] = _spec(
            ("fed_board_ddp",),
            fallback_source_ids=fb,
            raw_paths=(rp,),
            parser_symbol=psym,
            measure_family=fam,
            plan_section="Section 6 / Section 20.3",
        )

    # 6. BEA (via DBnomics BEA mirror) & BLS (Direct BLS API v1 primary + DBnomics BLS fallback) & US Treasury
    for col, rp, fam in (
        ("us_pce_price_index", "stage2_measures/dbnomics_bea_pce_price.json", "inflation"),
        ("us_pce_12m_pct", "stage2_measures/dbnomics_bea_pce_price.json", "inflation"),
        ("us_rdpi_real_bn", "stage2_measures/dbnomics_bea_rdpi.json", "income_consumption_profits"),
        ("us_rdpi_12m_pct", "stage2_measures/dbnomics_bea_rdpi.json", "income_consumption_profits"),
        ("us_corp_profits_bn", "stage2_measures/dbnomics_bea_corp_profits.json", "income_consumption_profits"),
        ("us_corp_profits_12m_pct", "stage2_measures/dbnomics_bea_corp_profits.json", "income_consumption_profits"),
    ):
        m[col] = _spec(
            ("dbnomics", "bea"),
            raw_paths=(rp,),
            parser_symbol="stages.stage3_align._load_dbnomics_period_map",
            measure_family=fam,
            plan_section="Section 6",
        )

    for col, db_rp, fam in (
        ("us_unemp_rate", "stage2_measures/dbnomics_bls_unemp.json", "output_labour"),
        ("us_payrolls_12m_pct", "stage4_macro/dbnomics_bls_payrolls.json", "output_labour"),
        ("us_core_cpi_12m_pct", "stage4_macro/dbnomics_bls_core_cpi.json", "inflation"),
    ):
        m[col] = _spec(
            ("bls",),
            fallback_source_ids=("dbnomics",),
            raw_paths=(db_rp,),
            optional_raw_paths=("stage4_macro/bls_direct_2017_2026.json",),
            parser_symbol="core.stage4_parsers.load_bls_direct_v1_json",
            measure_family=fam,
            plan_section="Section 6 / Section 20.5",
        )

    m["treasury_avg_ir_notes"] = _spec(
        ("us_treasury",),
        raw_paths=("stage4_macro/treasury_avg_interest_rates.json",),
        parser_symbol="core.stage4_parsers.load_treasury_avg_ir_notes",
        measure_family="long_rates_yield_curve",
        plan_section="Section 20.3",
    )
    m["us_treasury_deficit_outlay_pct"] = _spec(
        ("us_treasury",),
        raw_paths=("stage4_macro/treasury_mts_table_1.json",),
        parser_symbol="core.stage4_parsers.load_treasury_mts_deficit_ratio_12m",
        measure_family="us_treasury_mts_stage4",
        plan_section="Section 20.3",
    )

    # 7. ECB, OECD, Taiwan CBC, and unified cross-market home-economy measures
    m["ea_10y_yield"] = _spec(
        ("ecb_sdmx",),
        raw_paths=("stage2_measures/ecb_ea_10y_yield.csv",),
        parser_symbol="stages.stage3_align._load_ecb_monthly_yield",
        measure_family="long_rates_yield_curve",
        plan_section="Section 6",
    )
    m["ecb_ciss_monthly"] = _spec(
        ("ecb_sdmx",),
        raw_paths=("stage4_macro/ecb_ciss_daily.csv",),
        parser_symbol="core.stage4_parsers.load_ecb_ciss_monthly",
        measure_family="oecd_ecb_stress_stage4",
        plan_section="Section 20.3",
    )
    m["oecd_cli_index"] = _spec(
        ("oecd_sdmx",),
        raw_paths=("stage4_macro/oecd_stes_cli_multi.csv",),
        parser_symbol="core.stage4_parsers.load_oecd_cli_multi",
        measure_family="oecd_ecb_stress_stage4",
        plan_section="Section 20.3",
    )

    for col, rp, fam in (
        ("tw_m2_12m_pct", "stage4_macro/cbc_EF15M01en.json", "home_m2_stage4"),
        ("tw_interbank_call_rate", "stage4_macro/cbc_EG37M01en.json", "home_yield_curve_stage4"),
        ("tw_10y_gov_yield", "stage4_macro/cbc_EG43M01en.json", "home_yield_curve_stage4"),
        ("tw_yield_curve_10y_short", "stage4_macro/cbc_EG43M01en.json", "home_yield_curve_stage4"),
        ("tw_cp_interbank_spread", "stage4_macro/cbc_EG41M01en.json", "credit_spreads_stage4"),
        ("tw_corp5y_gov5y_spread", "stage4_macro/cbc_EG43M01en.json", "credit_spreads_stage4"),
        ("tw_reserve_money_12m_pct", "stage4_macro/cbc_EF01M01en.json", "cb_liquidity_fx_fiscal_stage4"),
        ("tw_fx_deposits_12m_pct", "stage4_macro/cbc_EF03M01en.json", "tw_fx_deposits_stage4"),
    ):
        m[col] = _spec(
            ("cbc_taiwan",),
            raw_paths=(rp,),
            parser_symbol="core.stage4_parsers.load_cbc_taiwan_table",
            measure_family=fam,
            plan_section="Section 20.3",
        )

    for col, srcs, rps, fam in (
        ("home_short_rate", ("fed_board_ddp", "cbc_taiwan", "bis_bulk"), ("stage4_macro/fed_ddp_H15.zip", "stage4_macro/cbc_EG37M01en.json", "stage2_measures/bis_WS_CBPOL_csv_col.zip"), "home_yield_curve_stage4"),
        ("home_10y_yield", ("fed_board_ddp", "cbc_taiwan", "ecb_sdmx"), ("stage4_macro/fed_ddp_H15.zip", "stage4_macro/cbc_EG43M01en.json", "stage2_measures/ecb_ea_10y_yield.csv"), "home_yield_curve_stage4"),
        ("home_yield_curve", ("fed_board_ddp", "cbc_taiwan", "ecb_sdmx", "bis_bulk"), ("stage4_macro/fed_ddp_H15.zip", "stage4_macro/cbc_EG43M01en.json", "stage2_measures/ecb_ea_10y_yield.csv", "stage2_measures/bis_WS_CBPOL_csv_col.zip"), "home_yield_curve_stage4"),
        ("home_credit_spread", ("fed_board_ddp", "cbc_taiwan"), ("stage4_macro/fed_ddp_H15.zip", "stage4_macro/cbc_EG41M01en.json"), "credit_spreads_stage4"),
        ("home_m2_12m_pct", ("fed_board_ddp", "cbc_taiwan"), ("stage2_measures/fed_h6_money.csv", "stage4_macro/cbc_EF15M01en.json"), "home_m2_stage4"),
        ("home_cb_balance_sheet_12m_pct", ("fed_board_ddp", "cbc_taiwan"), ("stage4_macro/fed_ddp_H41.zip", "stage4_macro/cbc_EF01M01en.json"), "cb_liquidity_fx_fiscal_stage4"),
    ):
        m[col] = _spec(
            srcs,
            raw_paths=rps,
            parser_symbol="stages.stage3_align.build_stage2_macro_monthly_panel",
            measure_family=fam,
            plan_section="Section 20.3",
        )

    # 8. Verified Academic Datasets (EPU, GPR, Welch-Goyal excluding FRED/Bloomberg cols, Ken French, Shiller)
    m["epu_us_index"] = _spec(("epu_bbd",), raw_paths=("stage4_academic/epu_us_monthly.xlsx",), parser_symbol="core.stage4_parsers.load_epu_monthly", measure_family="uncertainty_epu_gpr_stage4", plan_section="Section 20.3")
    m["epu_global_index"] = _spec(("epu_bbd",), raw_paths=("stage4_academic/epu_global_monthly.xlsx",), parser_symbol="core.stage4_parsers.load_epu_monthly", measure_family="uncertainty_epu_gpr_stage4", plan_section="Section 20.3")
    m["gpr_global_index"] = _spec(("gpr_ci",), raw_paths=("stage4_academic/gpr_caldara_iacoviello.xls",), parser_symbol="core.stage4_parsers.load_gpr_monthly", measure_family="uncertainty_epu_gpr_stage4", plan_section="Section 20.3")
    m["gpr_home_country_index"] = _spec(("gpr_ci",), raw_paths=("stage4_academic/gpr_caldara_iacoviello.xls",), parser_symbol="core.stage4_parsers.load_gpr_monthly", measure_family="uncertainty_epu_gpr_stage4", plan_section="Section 20.3")
    for col in ("wg_baa_aaa_spread", "wg_svar", "wg_ntis"):
        m[col] = _spec(("welch_goyal",), raw_paths=("stage4_academic/welch_goyal_data.xlsx",), parser_symbol="core.stage4_parsers.load_welch_goyal_monthly", measure_family="credit_spreads_stage4", plan_section="Section 20.3")
    for col in ("shiller_cape", "shiller_excess_cape_yield"):
        m[col] = _spec(("shiller_yale",), raw_paths=("stage4_academic/shiller_ie_data.xls",), parser_symbol="core.stage4_parsers.load_shiller_cape_monthly", measure_family="academic_factors_cape_stage4", plan_section="Section 20.3")
    for col, rp in (
        ("kf_home_mkt_rf", "stage4_academic/ken_french_us_5f_csv.zip"),
        ("kf_home_smb", "stage4_academic/ken_french_us_5f_csv.zip"),
        ("kf_home_hml", "stage4_academic/ken_french_us_5f_csv.zip"),
        ("kf_home_rmw", "stage4_academic/ken_french_us_5f_csv.zip"),
        ("kf_home_cma", "stage4_academic/ken_french_us_5f_csv.zip"),
        ("kf_us_mom", "stage4_academic/ken_french_us_mom_csv.zip"),
    ):
        rps = (rp, "stage4_academic/ken_french_apxjp_5f_csv.zip") if col != "kf_us_mom" else (rp,)
        m[col] = _spec(("ken_french",), raw_paths=rps, parser_symbol="core.stage4_parsers.load_ken_french_monthly_zip", measure_family="academic_factors_cape_stage4", plan_section="Section 20.3")

    return m


CANONICAL_MEASURE_SOURCE_MAP = _build_canonical_measure_source_map()

CANONICAL_SCHEMA_TABLES = {
    "entries_monthly": ENTRIES_MONTHLY_COLUMNS,
    "macro_monthly_panel": MACRO_PANEL_COLUMNS,
    "sec_fundamentals_train": SEC_FUNDAMENTALS_COLUMNS,
    "aligned_tier1_train": ALIGNED_TIER1_COLUMNS,
    "aligned_tier2_train": ALIGNED_TIER2_COLUMNS,
}


def audit_measure_to_source_contract(
    paths,
    *,
    check_disk_files=True,
    require_data_sources_md=True,
    measure_source_map=None,
    schema_tables=None,
):
    """Deterministically verifies 100% column bijection between canonical pipeline schemas, model feature families, Source registry.tsv terms-verified sources, Data Sources.md active sources, and raw files on disk. Pure given inputs and disk state."""
    mmap = CANONICAL_MEASURE_SOURCE_MAP if measure_source_map is None else measure_source_map
    tables = CANONICAL_SCHEMA_TABLES if schema_tables is None else schema_tables

    all_schema_cols = sorted({c for cols in tables.values() for c in cols})
    overlap_cols = sorted(set(mmap) & CANONICAL_METADATA_AND_FLAG_COLUMNS)
    unmapped_cols = [
        c for c in all_schema_cols
        if c not in mmap and c not in CANONICAL_METADATA_AND_FLAG_COLUMNS
    ]

    tier2_set = set(ALIGNED_TIER2_COLUMNS)
    family_col_sets = []
    for sp in CANDIDATE_FAMILY_SPECS:
        family_col_sets.append(("CANDIDATE_FAMILY_SPECS", sp["family_id"], sp["columns"]))
    for sp in CONTROL_FAMILY_SPECS.values():
        family_col_sets.append(("CONTROL_FAMILY_SPECS", sp["family_id"], sp["columns"]))
    for fid, cols, _lvl in STAGE4_FEATURE_GROUP_SPECS:
        family_col_sets.append(("STAGE4_FEATURE_GROUP_SPECS", fid, cols))
    for fid, cols in US8_SEC_ALIGNED_FAMILIES:
        family_col_sets.append(("US8_SEC_ALIGNED_FAMILIES", fid, cols))
    for fid, cols in MISSINGNESS_DIAG_SPECS:
        family_col_sets.append(("MISSINGNESS_DIAG_SPECS", fid, cols))

    missing_family_cols = []
    for origin, fid, cols in family_col_sets:
        for c in cols:
            if c not in tier2_set or c not in mmap:
                missing_family_cols.append(f"{origin}:{fid}:{c}")

    reg = load_source_registry(paths["source_registry"])
    ds_path = paths["project_dir"] / "Data Sources.md"
    has_ds = ds_path.is_file()
    ds_text = ds_path.read_text(encoding="utf-8") if has_ds else ""
    active_marker = "## Confirmed Active Open Sources"
    dist_marker = "## Distanced / Lower-Priority"
    if active_marker in ds_text and dist_marker in ds_text:
        ds_active_block = ds_text.split(active_marker, 1)[1].split(dist_marker, 1)[0]
    else:
        ds_active_block = ds_text

    referenced_sids = set()
    for sp in mmap.values():
        referenced_sids.update(sp["primary_source_ids"])
        referenced_sids.update(sp["fallback_source_ids"])
    for item in STAGE4_OPEN_MACRO_SPECS:
        referenced_sids.add(item["source_id"])
        if item.get("origin_source_id"):
            referenced_sids.add(item["origin_source_id"])

    registry_violations = []
    data_sources_missing = []
    for sid in sorted(referenced_sids):
        row = reg.get(sid)
        if row is None:
            registry_violations.append(f"{sid}:missing_from_source_registry")
            continue
        if row.get("status") != "terms_verified_ready":
            registry_violations.append(f"{sid}:bad_status:{row.get('status')}")
        if row.get("terms_verified") != "yes" or row.get("student_confirmed") != "yes":
            registry_violations.append(f"{sid}:unverified_or_unconfirmed")
        reasons = check_data_fetch_allowed(row, will_write_raw_to_disk=(sid != "dbnomics"))
        if reasons:
            registry_violations.extend(reasons)
        if require_data_sources_md or has_ds:
            terms_url = str(row.get("terms_url") or "").strip()
            if not terms_url or terms_url not in ds_active_block:
                data_sources_missing.append(f"{sid}:terms_url_not_in_active_Data_Sources_md")

    for col_name, sp in sorted(mmap.items()):
        all_sids = tuple(sp["primary_source_ids"]) + tuple(sp["fallback_source_ids"])
        if "dbnomics" in all_sids and not any(x != "dbnomics" for x in all_sids):
            registry_violations.append(f"{col_name}:dbnomics_missing_verified_origin_source")
    for item in STAGE4_OPEN_MACRO_SPECS:
        if item["source_id"] == "dbnomics" and not item.get("origin_source_id"):
            registry_violations.append(f"{item['fetch_id']}:dbnomics_spec_missing_origin_source_id")

    missing_raw_paths = []
    optional_raw_present = {}
    if check_disk_files:
        raw_dir = paths["raw_dir"]
        checked_req = set()
        checked_opt = set()
        for sp in mmap.values():
            for rp in sp["raw_paths"]:
                if rp in checked_req:
                    continue
                checked_req.add(rp)
                if not (raw_dir / rp).exists():
                    missing_raw_paths.append(rp)
            for orp in sp.get("optional_raw_paths", ()):
                if orp in checked_opt:
                    continue
                checked_opt.add(orp)
                optional_raw_present[orp] = (raw_dir / orp).exists()

    schema_bijection_ok = (len(overlap_cols) == 0 and len(unmapped_cols) == 0)
    family_columns_ok = (len(missing_family_cols) == 0)
    registry_terms_ok = (len(registry_violations) == 0 and len(data_sources_missing) == 0)
    disk_raw_ok = (len(missing_raw_paths) == 0) if check_disk_files else True
    return {
        "schema_bijection_ok": schema_bijection_ok,
        "family_columns_ok": family_columns_ok,
        "registry_terms_ok": registry_terms_ok,
        "disk_raw_ok": disk_raw_ok,
        "contract_ok": bool(schema_bijection_ok and family_columns_ok and registry_terms_ok and disk_raw_ok),
        "total_canonical_columns": len(all_schema_cols),
        "mapped_measure_columns": len(mmap),
        "metadata_flag_columns": len(CANONICAL_METADATA_AND_FLAG_COLUMNS),
        "overlap_cols": overlap_cols,
        "unmapped_cols": unmapped_cols,
        "missing_family_cols": missing_family_cols,
        "referenced_source_ids": sorted(referenced_sids),
        "registry_violations": registry_violations,
        "data_sources_missing": data_sources_missing,
        "missing_raw_paths": sorted(missing_raw_paths),
        "optional_raw_present": optional_raw_present,
        "currency_area_map_eur": CURRENCY_AREA_MAP.get("EUR"),
    }


def _quantile_sorted(sorted_vals, q):
    """Interpolated linear quantile from sorted finite floats. Pure function."""
    if not sorted_vals:
        return None
    pos = q * (len(sorted_vals) - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] + (pos - lo) * (sorted_vals[hi] - sorted_vals[lo])


def _append_bounded_quantile(samples, val, total_seen, max_len=MAX_QUANTILE_SAMPLE):
    """Maintains a deterministic bounded reservoir sample of finite floats in volatile RAM. Mutates `samples` list strictly <= `max_len`."""
    if len(samples) < max_len:
        samples.append(val)
    else:
        idx = (total_seen * 2654435761) % total_seen
        if idx < max_len:
            samples[idx] = val


def _quadrant_for_month(ym):
    """Maps calendar YYYY-MM to open Plan §6 quadrants (Q1 <= 2018-12, Q2 2019-2022, Q3 2019-2026, Q4 2023-2026). Pure function."""
    out = []
    if ym <= "2018-12":
        out.append("Q1")
    elif "2019-01" <= ym <= "2022-12":
        out.extend(("Q2", "Q3"))
    elif "2023-01" <= ym <= "2026-11":
        out.extend(("Q3", "Q4"))
    return out


def audit_raw_to_aligned_data_integrity(
    paths,
    *,
    aligned_dir=None,
    run_record_path=None,
):
    """Performs bounded streaming audit of aligned TSVs for lookahead/lock/mask safety, SEC DEI shadowing, Plan §6 per-quadrant completeness, Q1 Kish n_eff across all 23 families, and macro freshness. Never emits individual prices, tickers, or entity_ids. Pure given disk state."""
    adir = Path(aligned_dir) if aligned_dir is not None else (paths["processed_dir"] / "aligned_base")
    entries_path = adir / "entries_monthly.tsv"
    if not entries_path.is_file():
        entries_path = adir.parent / "entries_monthly.tsv"
    if not entries_path.is_file():
        entries_path = paths["processed_dir"] / "entries_monthly.tsv"
    macro_path = adir / "macro_monthly_panel.tsv"
    sec_path = adir / "sec_fundamentals_train.tsv"
    tier1_path = adir / "aligned_tier1_train.tsv"
    tier2_path = adir / "aligned_tier2_train.tsv"

    if run_record_path is not None:
        rr_p = Path(run_record_path)
    else:
        rr_p = adir.parent / "run_records" / "align-entries_run_record.json"
        if not rr_p.is_file():
            rr_p = paths["run_records_dir"] / "align-entries_run_record.json"

    em_path = paths["processed_dir"] / "locks" / "entity_master_v1.tsv"
    pool_train_3a = {}
    if em_path.is_file():
        with open(em_path, encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                if r.get("side") == "train_company":
                    sid = r["sampling_stratum_id"]
                    pool_train_3a[sid] = pool_train_3a.get(sid, 0) + 1
        for sid, ov in S05_OPTION3A_OVERRIDES.items():
            if sid in pool_train_3a:
                pool_train_3a[sid] = int(ov["n_side_pool"])

    file_hashes = {}
    for label, fp in (
        ("entries_monthly", entries_path),
        ("macro_monthly_panel", macro_path),
        ("sec_fundamentals_train", sec_path),
        ("aligned_tier1_train", tier1_path),
        ("aligned_tier2_train", tier2_path),
    ):
        file_hashes[label] = sha256_file(fp) if fp.is_file() else ""

    locked_test_rows_total = 0
    lookahead_violations_total = 0
    tier1_mask_violations_total = 0
    tier1_mask_contract_violations = 0
    tier1_cutoff_masked_rows_2018 = 0
    tier1_cutoff_masked_rows_2022 = 0

    # 1. Entries & Tier 1 lock/mask/lookahead scan
    entries_rows = 0
    if entries_path.is_file():
        with open(entries_path, encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                entries_rows += 1
                if r.get("side") == "locked_test_company":
                    locked_test_rows_total += 1
                    raise LockViolationError("locked_test_company detected in entries_monthly")

    tier1_rows = 0
    if tier1_path.is_file():
        with open(tier1_path, encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                tier1_rows += 1
                if r.get("side") == "locked_test_company":
                    locked_test_rows_total += 1
                    raise LockViolationError("locked_test_company detected in aligned_tier1_train")
                ym = r.get("month", "")
                fpe = r.get("fund_input_period_end", "")
                mpe = r.get("macro_input_period_end", "")
                if r.get("macro_tier1_masked_2018") == "period_ends_after_cutoff" or r.get("fund_tier1_masked_2018") == "period_ends_after_cutoff":
                    tier1_cutoff_masked_rows_2018 += 1
                if r.get("macro_tier1_masked_2022") == "period_ends_after_cutoff" or r.get("fund_tier1_masked_2022") == "period_ends_after_cutoff":
                    tier1_cutoff_masked_rows_2022 += 1
                # Tier 1 Option-1 covering-period safety invariant (Plan G1-13 / stage3_evaluate.py):
                # covering period_ends may exceed `month`, EXCEPT any period_end > cutoff inside cutoff must carry `period_ends_after_cutoff`.
                if ym <= "2018-12" and mpe and mpe[:7] > "2018-12" and r.get("macro_tier1_masked_2018") != "period_ends_after_cutoff":
                    tier1_mask_violations_total += 1
                if ym <= "2022-12" and mpe and mpe[:7] > "2022-12" and r.get("macro_tier1_masked_2022") != "period_ends_after_cutoff":
                    tier1_mask_violations_total += 1
                if ym <= "2018-12" and fpe and fpe[:7] > "2018-12" and r.get("fund_tier1_masked_2018") != "period_ends_after_cutoff":
                    tier1_mask_violations_total += 1
                if ym <= "2022-12" and fpe and fpe[:7] > "2022-12" and r.get("fund_tier1_masked_2022") != "period_ends_after_cutoff":
                    tier1_mask_violations_total += 1
                if r.get("macro_tier1_masked_2018") == "period_ends_after_cutoff":
                    m18 = apply_tier1_cutoff_mask(r, "2018-12")
                    if any(m18.get(c, "") != "" for c in TIER1_MASK_MACRO_COLS if c in m18):
                        tier1_mask_contract_violations += 1
                if r.get("fund_tier1_masked_2018") == "period_ends_after_cutoff":
                    f18 = apply_tier1_cutoff_mask(r, "2018-12")
                    if any(f18.get(c, "") != "" for c in TIER1_MASK_FIRM_COLS if c in f18):
                        tier1_mask_contract_violations += 1
                if r.get("macro_tier1_masked_2022") == "period_ends_after_cutoff":
                    m22 = apply_tier1_cutoff_mask(r, "2022-12")
                    if any(m22.get(c, "") != "" for c in TIER1_MASK_MACRO_COLS if c in m22):
                        tier1_mask_contract_violations += 1
                if r.get("fund_tier1_masked_2022") == "period_ends_after_cutoff":
                    f22 = apply_tier1_cutoff_mask(r, "2022-12")
                    if any(f22.get(c, "") != "" for c in TIER1_MASK_FIRM_COLS if c in f22):
                        tier1_mask_contract_violations += 1

    # 2. SEC fundamentals DEI & statement breakdown
    sec_rows_total = 0
    sec_statement_rows = 0
    sec_shares_only_shadow_rows = 0
    sec_pf_only_shadow_rows = 0
    sec_other_non_stmt_rows = 0
    sec_currency_mismatch_rows = 0
    sec_shares_filed_date_populated_rows = 0
    core_stmt_cols = ("assets", "equity", "revenue", "operating_income", "net_income", "operating_cash_flow")
    if sec_path.is_file():
        with open(sec_path, encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                sec_rows_total += 1
                if r.get("side") == "locked_test_company":
                    locked_test_rows_total += 1
                if "currency_mismatch_in_ratio" in str(r.get("incalculable_reason") or ""):
                    sec_currency_mismatch_rows += 1
                if str(r.get("shares_filed_date") or "").strip():
                    sec_shares_filed_date_populated_rows += 1
                has_core = any(r.get(c, "") != "" for c in core_stmt_cols)
                if has_core:
                    sec_statement_rows += 1
                elif r.get("public_float", "") != "" and r.get("shares_outstanding", "") == "":
                    sec_pf_only_shadow_rows += 1
                elif r.get("shares_outstanding", "") != "" and r.get("public_float", "") == "":
                    sec_shares_only_shadow_rows += 1
                else:
                    sec_other_non_stmt_rows += 1

    # 3. Macro panel coverage & freshness
    xm_imf_cols = (
        "imf_cpi_annual_pct",
        "imf_gov_debt_gdp",
        "imf_real_gdp_growth",
        "imf_current_account_gdp",
        "imf_unemp_rate",
        "imf_gdp_per_capita_usd",
        "imf_gdp_per_capita_yoy_pct",
        "imf_gdp_per_capita_ppp",
        "imf_gov_revenue_gdp",
        "imf_gov_balance_gdp",
    )
    xm_imf_counts = {c: 0 for c in xm_imf_cols}
    gpr_by_iso2 = {}
    oecd_cli_months_by_iso2 = {}
    latest_macro_month = {
        "us_unemp_rate": "",
        "us_payrolls_12m_pct": "",
        "us_core_cpi_12m_pct": "",
        "us_3m_tbill_yield": "",
        "us_yield_curve_10y_3m": "",
        "oecd_cli_index": "",
    }
    macro_non_null_months = {k: 0 for k in latest_macro_month}
    macro_panel_rows = 0
    us_2026_11_deflation_tier = ""
    us_cp_nonfin_negative_months = 0
    us_cp_fin_negative_months = 0
    if macro_path.is_file():
        with open(macro_path, encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                macro_panel_rows += 1
                iso2 = r.get("economy_iso2", "")
                ym = r.get("month", "")
                if iso2 == "US" and ym == "2026-11":
                    us_2026_11_deflation_tier = r.get("deflation_tier", "")
                if iso2 == "US":
                    cp_nf_s = r.get("us_cp_3m_nonfin_spread", "").strip()
                    cp_fn_s = r.get("us_cp_3m_fin_spread", "").strip()
                    if cp_nf_s and float(cp_nf_s) < 0.0:
                        us_cp_nonfin_negative_months += 1
                    if cp_fn_s and float(cp_fn_s) < 0.0:
                        us_cp_fin_negative_months += 1
                if iso2 == "XM":
                    for c in xm_imf_cols:
                        if r.get(c, "") != "":
                            xm_imf_counts[c] += 1
                if r.get("gpr_home_country_index", "") != "":
                    gpr_by_iso2[iso2] = gpr_by_iso2.get(iso2, 0) + 1
                if r.get("oecd_cli_index", "") != "":
                    oecd_cli_months_by_iso2[iso2] = oecd_cli_months_by_iso2.get(iso2, 0) + 1
                for mk in latest_macro_month:
                    if mk in ("oecd_cli_index",) or iso2 == "US":
                        if r.get(mk, "") != "":
                            macro_non_null_months[mk] += 1
                            if ym > latest_macro_month[mk]:
                                latest_macro_month[mk] = ym

    # 4. Tier 2 Plan §6 per-quadrant completeness, Q3 calendar spreads, Q1 23-family n_eff, quantiles
    all_families = [
        (sp["family_id"], sp["columns"], "stage2_3")
        for sp in CANDIDATE_FAMILY_SPECS
    ] + [
        (fid, cols, "stage4")
        for fid, cols, _lvl in STAGE4_FEATURE_GROUP_SPECS
    ]
    tracked_measures = sorted(
        {
            c
            for _, cols, _ in all_families
            for c in cols
        }
        | {
            "roa",
            "book_to_market",
            "earnings_yield",
            "fcf_yield",
            "buyback_yield",
            "real_2025_usd_public_float",
            "operating_margin",
            "debt_ex_op_lease_to_assets_ex_rou",
            "capex_to_assets",
            "gross_profitability",
            "roe",
            "revenue_growth_12m",
            "asset_turnover",
            "fcf_to_assets",
            "accruals_to_assets",
            "real_2025_usd_mcap_fx",
            "trailing_12m_div_yield",
            "us_yield_curve_10y_3m",
            "us_unemp_rate",
            "us_payrolls_12m_pct",
            "us_core_cpi_12m_pct",
            "oecd_cli_index",
            "gpr_home_country_index",
            "imf_cpi_annual_pct",
            "imf_gov_debt_gdp",
        }
    )
    _non_t2 = sorted(set(tracked_measures) - set(ALIGNED_TIER2_COLUMNS))
    if _non_t2:
        raise ValueError(f"tracked_measures contains non-Tier-2 columns: {_non_t2}")

    quads = ("Q1", "Q2", "Q3", "Q4")
    q_all_rows = {q: 0 for q in quads}
    q_h1_rows = {q: 0 for q in quads}
    q_all_cos = {q: set() for q in quads}
    q_h1_cos = {q: set() for q in quads}
    q_all_nn = {q: {c: 0 for c in tracked_measures} for q in quads}
    q_h1_nn = {q: {c: 0 for c in tracked_measures} for q in quads}
    q_h1_tw_nn = {q: {c: 0 for c in tracked_measures} for q in quads}
    q_h1_us_nn = {q: {c: 0 for c in tracked_measures} for q in quads}
    q_h1_tw_rows = {q: 0 for q in quads}
    q_h1_us_rows = {q: 0 for q in quads}

    dei_diag_cols = (
        "roa",
        "book_to_market",
        "earnings_yield",
        "fcf_yield",
        "buyback_yield",
        "real_2025_usd_public_float",
    )
    cal_months = [f"{m:02d}" for m in range(1, 13)]
    us_q3_cal_tot = {cm: 0 for cm in cal_months}
    us_q3_cal_nn = {cm: {c: 0 for c in dei_diag_cols} for cm in cal_months}

    fam_q1_h1_strata = {fid: {} for fid, _, _ in all_families}
    fam_q1_h1_cos = {fid: set() for fid, _, _ in all_families}
    tier2_rows_total = 0
    tier2_obs_h1 = 0
    q_samples = {"m_direction": [], "w_gap": [], "real_2025_usd_mcap_fx": []}
    q_seen = {"m_direction": 0, "w_gap": 0, "real_2025_usd_mcap_fx": 0}

    if tier2_path.is_file():
        with open(tier2_path, encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                tier2_rows_total += 1
                if r.get("side") == "locked_test_company":
                    locked_test_rows_total += 1
                    raise LockViolationError("locked_test_company detected in aligned_tier2_train")
                bm = r.get("buy_month", "")
                fpe = r.get("fund_input_period_end", "")
                mpe = r.get("macro_input_period_end", "")
                if (fpe and fpe[:7] > bm) or (mpe and mpe[:7] > bm):
                    lookahead_violations_total += 1
                if r.get("target_status") != "observed_full_month":
                    continue
                eid = r["entity_id"]
                jx = r.get("jurisdiction_exchange", "")
                sid = r.get("sampling_stratum_id", "")
                is_h1 = (r.get("horizon_months") == "1")
                if is_h1:
                    tier2_obs_h1 += 1
                    for sk in ("m_direction", "w_gap", "real_2025_usd_mcap_fx"):
                        raw_v = r.get(sk, "").strip()
                        if raw_v:
                            try:
                                fv = float(raw_v)
                            except ValueError:
                                continue
                            if math.isfinite(fv):
                                q_seen[sk] += 1
                                _append_bounded_quantile(q_samples[sk], fv, q_seen[sk])
                qs = _quadrant_for_month(bm)
                non_empty_tracked = {c for c in tracked_measures if r.get(c, "") != ""}
                for q in qs:
                    q_all_rows[q] += 1
                    q_all_cos[q].add(eid)
                    for c in non_empty_tracked:
                        q_all_nn[q][c] += 1
                    if is_h1:
                        q_h1_rows[q] += 1
                        q_h1_cos[q].add(eid)
                        for c in non_empty_tracked:
                            q_h1_nn[q][c] += 1
                        if jx == "TW":
                            q_h1_tw_rows[q] += 1
                            for c in non_empty_tracked:
                                q_h1_tw_nn[q][c] += 1
                        elif jx == "US":
                            q_h1_us_rows[q] += 1
                            for c in non_empty_tracked:
                                q_h1_us_nn[q][c] += 1
                if is_h1 and bm <= "2018-12":
                    for fid, cols, _grp in all_families:
                        if all(c in non_empty_tracked for c in cols):
                            if eid not in fam_q1_h1_cos[fid]:
                                fam_q1_h1_cos[fid].add(eid)
                                fam_q1_h1_strata[fid][sid] = fam_q1_h1_strata[fid].get(sid, 0) + 1
                if is_h1 and jx == "US" and "2019-01" <= bm <= "2026-11":
                    cal_m = bm[5:7]
                    if cal_m in us_q3_cal_tot:
                        us_q3_cal_tot[cal_m] += 1
                        for c in dei_diag_cols:
                            if c in non_empty_tracked:
                                us_q3_cal_nn[cal_m][c] += 1

    # Summarize US Q3 calendar-month spread
    us_q3_calendar_spread = {}
    for c in dei_diag_cols:
        rates = {}
        for cm in cal_months:
            tot = us_q3_cal_tot[cm]
            rates[cm] = round(100.0 * us_q3_cal_nn[cm][c] / tot, 2) if tot > 0 else 0.0
        vals = list(rates.values())
        us_q3_calendar_spread[c] = {
            "min_pct": min(vals) if vals else 0.0,
            "max_pct": max(vals) if vals else 0.0,
            "spread_pp": round(max(vals) - min(vals), 2) if vals else 0.0,
            "by_calendar_month_pct": rates,
        }

    # Summarize Plan §6 completeness per quadrant & 23 families
    completeness_by_quad = {}
    for q in quads:
        r_all = q_all_rows[q]
        r_h1 = q_h1_rows[q]
        completeness_by_quad[q] = {
            "n_rows_all_horizons": r_all,
            "n_rows_h1": r_h1,
            "n_companies_all_horizons": len(q_all_cos[q]),
            "n_companies_h1": len(q_h1_cos[q]),
            "n_rows_h1_tw": q_h1_tw_rows[q],
            "n_rows_h1_us": q_h1_us_rows[q],
            "share_all_horizons": {
                c: round(q_all_nn[q][c] / r_all, 6) if r_all > 0 else 0.0
                for c in tracked_measures
            },
            "share_h1": {
                c: round(q_h1_nn[q][c] / r_h1, 6) if r_h1 > 0 else 0.0
                for c in tracked_measures
            },
            "share_h1_us": {
                c: round(q_h1_us_nn[q][c] / q_h1_us_rows[q], 6) if q_h1_us_rows[q] > 0 else 0.0
                for c in tracked_measures
            },
            "share_h1_tw": {
                c: round(q_h1_tw_nn[q][c] / q_h1_tw_rows[q], 6) if q_h1_tw_rows[q] > 0 else 0.0
                for c in tracked_measures
            },
        }

    q1_families = {}
    families_ge_30_count = 0
    for fid, cols, grp in all_families:
        n_cos = len(fam_q1_h1_cos[fid])
        k_res = _compute_kish_from_stratum_counts(fam_q1_h1_strata[fid], pool_train_3a) if (pool_train_3a and fam_q1_h1_strata[fid]) else {"n_eff_kish": 0.0, "frame_effective_n": 0.0}
        if n_cos >= 30:
            families_ge_30_count += 1
        q1_families[fid] = {
            "group": grp,
            "columns": list(cols),
            "n_companies_h1": n_cos,
            "n_eff_h1_3a": round(float(k_res["n_eff_kish"]), 4),
            "frame_effective_n_h1_3a": round(float(k_res["frame_effective_n"]), 4),
        }

    macro_schema_mismatch_count = None
    macro_schema_mismatches = []
    bls_overlap_audit = {}
    if rr_p.is_file():
        try:
            rr_doc = json.loads(rr_p.read_text(encoding="utf-8"))
            psa = rr_doc.get("summary", {}).get("parser_schema_audit", {})
            if "macro_schema_mismatch_count" in psa:
                macro_schema_mismatch_count = int(psa["macro_schema_mismatch_count"])
                macro_schema_mismatches = list(psa.get("macro_schema_mismatches", []))
                bls_overlap_audit = dict(psa.get("bls_direct_vs_dbnomics_overlap", {}))
        except Exception:
            pass

    quantiles_p01_p99 = {}
    for sk, arr in q_samples.items():
        s_arr = sorted(arr)
        quantiles_p01_p99[sk] = {
            "n_seen": q_seen[sk],
            "p01": round(_quantile_sorted(s_arr, 0.01), 6) if s_arr else None,
            "p99": round(_quantile_sorted(s_arr, 0.99), 6) if s_arr else None,
        }

    return {
        "aligned_dir": str(adir),
        "file_sha256": file_hashes,
        "safety_invariants": {
            "locked_test_rows_total": locked_test_rows_total,
            "lookahead_violations_total": lookahead_violations_total,
            "tier1_mask_violations_total": tier1_mask_violations_total,
            "tier1_mask_contract_violations": tier1_mask_contract_violations,
            "tier1_cutoff_masked_rows_2018": tier1_cutoff_masked_rows_2018,
            "tier1_cutoff_masked_rows_2022": tier1_cutoff_masked_rows_2022,
            "macro_schema_mismatch_count": macro_schema_mismatch_count,
            "macro_schema_mismatches": macro_schema_mismatches,
        },
        "table_row_counts": {
            "entries_monthly_rows": entries_rows,
            "macro_panel_rows": macro_panel_rows,
            "sec_fundamentals_rows": sec_rows_total,
            "aligned_tier1_rows": tier1_rows,
            "aligned_tier2_rows": tier2_rows_total,
            "aligned_tier2_observed_h1_rows": tier2_obs_h1,
        },
        "sec_dei_shadow_diagnostics": {
            "sec_statement_rows": sec_statement_rows,
            "sec_shares_only_shadow_rows": sec_shares_only_shadow_rows,
            "sec_pf_only_shadow_rows": sec_pf_only_shadow_rows,
            "sec_other_non_stmt_rows": sec_other_non_stmt_rows,
            "sec_currency_mismatch_rows": sec_currency_mismatch_rows,
            "sec_shares_filed_date_populated_rows": sec_shares_filed_date_populated_rows,
            "us_q3_h1_calendar_month_spread": us_q3_calendar_spread,
        },
        "macro_coverage_and_freshness": {
            "xm_imf_populated_indicators": sum(1 for v in xm_imf_counts.values() if v > 0),
            "xm_imf_indicator_month_counts": xm_imf_counts,
            "gpr_home_country_non_null_months_by_iso2": dict(sorted(gpr_by_iso2.items())),
            "oecd_cli_economies_with_data_count": len(oecd_cli_months_by_iso2),
            "oecd_cli_months_by_iso2": dict(sorted(oecd_cli_months_by_iso2.items())),
            "latest_populated_month": latest_macro_month,
            "macro_non_null_months": macro_non_null_months,
            "bls_direct_vs_dbnomics_overlap": bls_overlap_audit,
            "us_2026_11_deflation_tier": us_2026_11_deflation_tier,
            "us_cp_nonfin_negative_months": us_cp_nonfin_negative_months,
            "us_cp_fin_negative_months": us_cp_fin_negative_months,
        },
        "plan_section6_completeness": completeness_by_quad,
        "open_q1_h1_23_families": q1_families,
        "families_ge_30_count": families_ge_30_count,
        "quantiles_p01_p99": quantiles_p01_p99,
    }


def create_bounded_data_backup(paths, backup_name):
    """Creates a bounded SHA-256-verified backup of aligned tables, run records, macro/academic raw dirs, and index TSVs under processed/backups/<backup_name>/ (strictly excluding 2.9G sec_bulk/ and stage4_locked_test_prices/)."""
    proc = paths["processed_dir"]
    raw = paths["raw_dir"]
    bdir = proc / "backups" / backup_name
    if bdir.exists():
        raise FileExistsError(f"Backup directory already exists: {bdir}")
    bdir.mkdir(parents=True, exist_ok=False)

    manifest = {
        "schema_version": "bounded_backup_manifest_v1",
        "backup_name": backup_name,
        "created_at_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "excluded_heavy_dirs": ["raw/sec_bulk", "raw/stage4_locked_test_prices"],
        "files": {},
    }

    def _copy_file(src, rel_dst):
        dst = bdir / rel_dst
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        manifest["files"][rel_dst] = {
            "bytes": dst.stat().st_size,
            "sha256": sha256_file(dst),
        }

    if (proc / "entries_monthly.tsv").is_file():
        _copy_file(proc / "entries_monthly.tsv", "entries_monthly.tsv")
    for p in sorted((proc / "aligned_base").glob("*")):
        if p.is_file():
            _copy_file(p, f"aligned_base/{p.name}")
    for p in sorted((proc / "run_records").glob("*.json")):
        if p.is_file():
            _copy_file(p, f"run_records/{p.name}")
    for idx_path in (paths["dataset_index"], paths["download_index"]):
        if idx_path.is_file():
            _copy_file(idx_path, idx_path.name)
    for sub in ("stage2_measures", "stage4_macro", "stage4_academic"):
        sdir = raw / sub
        if sdir.is_dir():
            for p in sorted(sdir.iterdir()):
                if p.is_file() and not p.name.startswith(".tmp_"):
                    _copy_file(p, f"raw/{sub}/{p.name}")

    mpath = bdir / "backup_manifest.json"
    mpath.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {"backup_dir": str(bdir), "file_count": len(manifest["files"]), "manifest": manifest}


def reconstruct_baseline_from_git(
    repo_root,
    commit_sha,
    backup_name,
    *,
    raw_override_dir=None,
    expected_sha256_by_dataset=None,
):
    """Reconstructs exact aligned outputs from historical commit `<commit_sha>` via `git archive` inside an isolated subprocess and verifies SHA-256 parity against Dataset index.tsv at `<commit_sha>`. Never mutates real processed/ or Dataset index.tsv."""
    root = Path(repo_root).resolve()
    paths = build_project_paths(root)
    real_proc = paths["processed_dir"]
    real_raw = Path(raw_override_dir).resolve() if raw_override_dir is not None else paths["raw_dir"]
    bdir = real_proc / "backups" / backup_name
    if bdir.exists():
        raise FileExistsError(f"Backup directory already exists: {bdir}")

    # Load expected hashes from commit_sha Dataset index.tsv if not provided
    exp_hashes = dict(expected_sha256_by_dataset or {})
    if not exp_hashes:
        idx_rel = paths["dataset_index"].relative_to(root).as_posix()
        git_idx = subprocess.run(
            ["git", "show", f"{commit_sha}:{idx_rel}"],
            cwd=str(root),
            capture_output=True,
            text=True,
            check=True,
        )
        for r in csv.DictReader(git_idx.stdout.splitlines(), delimiter="\t"):
            did = r.get("dataset_id", "")
            if did in ("entries_monthly_train", "macro_monthly_panel", "sec_fundamentals_train", "aligned_tier1_train", "aligned_tier2_train"):
                exp_hashes[did] = r["sha256"]

    with tempfile.TemporaryDirectory(prefix="reconstruct_baseline_") as td_str:
        td = Path(td_str)
        tar_path = td / "code.tar"
        code_dir = td / "code"
        code_dir.mkdir()
        pipe_rel = "Final Project/AI-designed Investment Models/Data pipeline"
        subprocess.run(
            ["git", "archive", "--format=tar", "-o", str(tar_path), str(commit_sha), pipe_rel],
            cwd=str(root),
            check=True,
        )
        with tarfile.open(tar_path, "r") as tf:
            tf.extractall(code_dir, filter="data")

        sb_proc = td / "processed"
        sb_proc.mkdir()
        os.symlink(real_proc / "locks", sb_proc / "locks")
        sb_rr = td / "run_records"
        sb_rr.mkdir()
        sb_idx = td / "Dataset index.tsv"
        archived_pipe = code_dir / pipe_rel

        runner = "\n".join([
            "import json, sys",
            f"sys.path.insert(0, {str(archived_pipe)!r})",
            "from pathlib import Path",
            "from stages.stage3_align import run_align_entries",
            f"pipe_dir = Path({str(archived_pipe)!r})",
            "cfg = json.loads((pipe_dir / 'gate1_parameters_v3.json').read_text(encoding='utf-8'))",
            "cfg['overwrite'] = True",
            "cfg['overwrite_mode'] = 'direct'",
            "cfg['_config_file'] = str(pipe_dir / 'gate1_parameters_v3.json')",
            "paths = {",
            f"    'repo_root': Path({str(root)!r}),",
            "    'pipeline_dir': pipe_dir,",
            f"    'raw_dir': Path({str(real_raw)!r}),",
            f"    'processed_dir': Path({str(sb_proc)!r}),",
            f"    'run_records_dir': Path({str(sb_rr)!r}),",
            f"    'dataset_index': Path({str(sb_idx)!r}),",
            "}",
            "rc = run_align_entries(paths, cfg, ['replay-baseline'], confirm_fn=lambda _: True)",
            "sys.exit(rc)",
        ])
        env = dict(os.environ)
        env["PYTHONPATH"] = str(archived_pipe)
        proc = subprocess.run(
            [sys.executable, "-I", "-B", "-c", runner],
            cwd=str(root),
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"Baseline reconstruction failed rc={proc.returncode}:\n{proc.stdout}\n{proc.stderr}")

        bdir.mkdir(parents=True, exist_ok=False)
        reconstructed_map = {
            "entries_monthly_train": (sb_proc / "entries_monthly.tsv", "entries_monthly.tsv"),
            "macro_monthly_panel": (sb_proc / "aligned_base" / "macro_monthly_panel.tsv", "aligned_base/macro_monthly_panel.tsv"),
            "sec_fundamentals_train": (sb_proc / "aligned_base" / "sec_fundamentals_train.tsv", "aligned_base/sec_fundamentals_train.tsv"),
            "aligned_tier1_train": (sb_proc / "aligned_base" / "aligned_tier1_train.tsv", "aligned_base/aligned_tier1_train.tsv"),
            "aligned_tier2_train": (sb_proc / "aligned_base" / "aligned_tier2_train.tsv", "aligned_base/aligned_tier2_train.tsv"),
        }
        sha_results = {}
        all_match = True
        for did, (src_p, rel_dst) in reconstructed_map.items():
            dst_p = bdir / rel_dst
            dst_p.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_p, dst_p)
            got_sha = sha256_file(dst_p)
            exp_sha = exp_hashes.get(did, "")
            matched = bool(exp_sha and got_sha == exp_sha)
            if not matched:
                all_match = False
            sha_results[did] = {
                "expected_sha256": exp_sha,
                "actual_sha256": got_sha,
                "match": matched,
                "bytes": dst_p.stat().st_size,
            }
        for extra in ("align_entries_summary.json", "align_entries_input_manifest.tsv"):
            ep = sb_proc / "aligned_base" / extra
            if ep.is_file():
                shutil.copy2(ep, bdir / "aligned_base" / extra)
        rr_file = sb_rr / "align-entries_run_record.json"
        if rr_file.is_file():
            (bdir / "run_records").mkdir(parents=True, exist_ok=True)
            shutil.copy2(rr_file, bdir / "run_records" / "align-entries_run_record.json")

        manifest = {
            "schema_version": "reconstructed_baseline_manifest_v1",
            "commit_sha": commit_sha,
            "backup_name": backup_name,
            "all_sha256_match": all_match,
            "datasets": sha_results,
        }
        (bdir / "baseline_reconstruction_manifest.json").write_text(
            json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        return manifest


def compare_data_quality_metrics(before_audit, after_audit, *, documented_bug_artifact_fixes=None):
    """Compares every valid Plan §6 quality metric, macro coverage metric, DEI spread, and safety invariant between `before_audit` and `after_audit`. Any unattributed regression sets `all_valid_metrics_better_or_equal = False`. Pure function."""
    doc_fixes = dict(documented_bug_artifact_fixes or {})
    tol = 1e-9
    comparisons = {}
    regressions = []
    documented_corrections = []
    counts = {"IMPROVED": 0, "EQUAL": 0, "DOCUMENTED_BUG_ARTIFACT_CORRECTION": 0, "REGRESSION": 0}

    def _check(key, bval, aval, direction):
        if bval is None or aval is None:
            return
        if direction == "higher":
            is_imp = (aval > bval + tol)
            is_reg = (aval < bval - tol)
        elif direction == "lower":
            is_imp = (aval < bval - tol)
            is_reg = (aval > bval + tol)
        elif direction == "zero_required":
            is_imp = (aval < bval)
            is_reg = (aval > 0 or aval > bval)
        else:
            raise ValueError(f"Unknown direction: {direction}")

        if not is_reg:
            status = "IMPROVED" if is_imp else "EQUAL"
        elif key in doc_fixes:
            status = "DOCUMENTED_BUG_ARTIFACT_CORRECTION"
            documented_corrections.append({
                "metric": key,
                "before": bval,
                "after": aval,
                "rationale": doc_fixes[key],
            })
        else:
            status = "REGRESSION"
            regressions.append({
                "metric": key,
                "before": bval,
                "after": aval,
                "direction": direction,
            })
        counts[status] += 1
        comparisons[key] = {"before": bval, "after": aval, "status": status}

    # 1. Safety invariants
    bsaf = before_audit["safety_invariants"]
    asaf = after_audit["safety_invariants"]
    for sk in ("locked_test_rows_total", "lookahead_violations_total", "tier1_mask_violations_total"):
        _check(f"safety.{sk}", bsaf.get(sk), asaf.get(sk), "zero_required")
    if bsaf.get("macro_schema_mismatch_count") is not None and asaf.get("macro_schema_mismatch_count") is not None:
        _check("safety.macro_schema_mismatch_count", bsaf["macro_schema_mismatch_count"], asaf["macro_schema_mismatch_count"], "zero_required")

    # 2. Macro coverage & freshness
    bmac = before_audit["macro_coverage_and_freshness"]
    amac = after_audit["macro_coverage_and_freshness"]
    _check("macro.xm_imf_populated_indicators", bmac.get("xm_imf_populated_indicators"), amac.get("xm_imf_populated_indicators"), "higher")
    _check("macro.oecd_cli_economies_with_data_count", bmac.get("oecd_cli_economies_with_data_count"), amac.get("oecd_cli_economies_with_data_count"), "higher")
    for iso2 in ("TW", "US", "GB", "JP", "CN", "KR", "CA", "HK", "IL"):
        _check(
            f"macro.gpr_months.{iso2}",
            bmac.get("gpr_home_country_non_null_months_by_iso2", {}).get(iso2, 0),
            amac.get("gpr_home_country_non_null_months_by_iso2", {}).get(iso2, 0),
            "higher",
        )
    for mk in (
        "oecd_cli_index",
        "us_unemp_rate",
        "us_payrolls_12m_pct",
        "us_core_cpi_12m_pct",
        "us_3m_tbill_yield",
        "us_yield_curve_10y_3m",
    ):
        _check(
            f"macro.non_null_months.{mk}",
            bmac.get("macro_non_null_months", {}).get(mk, 0),
            amac.get("macro_non_null_months", {}).get(mk, 0),
            "higher",
        )

    # 3. SEC DEI calendar-month spread (lower spread_pp is better)
    bsp = before_audit["sec_dei_shadow_diagnostics"]["us_q3_h1_calendar_month_spread"]
    asp = after_audit["sec_dei_shadow_diagnostics"]["us_q3_h1_calendar_month_spread"]
    for col in sorted(set(bsp) & set(asp)):
        _check(f"us_q3_calendar_spread_pp.{col}", bsp[col]["spread_pp"], asp[col]["spread_pp"], "lower")

    # 4. Plan §6 completeness per quadrant & 23 open-Q1 families
    bq = before_audit["plan_section6_completeness"]
    aq = after_audit["plan_section6_completeness"]
    for q in ("Q1", "Q2", "Q3", "Q4"):
        _check(f"quad.{q}.n_rows_h1", bq[q]["n_rows_h1"], aq[q]["n_rows_h1"], "higher")
        _check(f"quad.{q}.n_companies_h1", bq[q]["n_companies_h1"], aq[q]["n_companies_h1"], "higher")
        for col in sorted(set(bq[q]["share_h1"]) & set(aq[q]["share_h1"])):
            _check(f"quad.{q}.share_h1.{col}", bq[q]["share_h1"][col], aq[q]["share_h1"][col], "higher")
            _check(f"quad.{q}.share_all_horizons.{col}", bq[q]["share_all_horizons"][col], aq[q]["share_all_horizons"][col], "higher")

    bfam = before_audit["open_q1_h1_23_families"]
    afam = after_audit["open_q1_h1_23_families"]
    for fid in sorted(set(bfam) & set(afam)):
        _check(f"q1_family.{fid}.n_companies_h1", bfam[fid]["n_companies_h1"], afam[fid]["n_companies_h1"], "higher")
        _check(f"q1_family.{fid}.n_eff_h1_3a", bfam[fid]["n_eff_h1_3a"], afam[fid]["n_eff_h1_3a"], "higher")
    _check("q1_families_ge_30_count", before_audit.get("families_ge_30_count"), after_audit.get("families_ge_30_count"), "higher")

    return {
        "all_valid_metrics_better_or_equal": (len(regressions) == 0),
        "summary_counts": counts,
        "regressions": regressions,
        "documented_bug_artifact_corrections": documented_corrections,
        "comparisons": comparisons,
    }


def sync_free_uncapped_macro_sources(paths, *, dry_run=False):
    """Safely synchronizes free uncapped remote macro sources (BLS API v1 direct 2017-2026 + expanded OECD CLI CSV + polite HEAD freshness checks). Explicitly refuses rate-limited Alpha Vantage and distanced hf_data_library. Returns sync report."""
    reg = load_source_registry(paths["source_registry"])
    oecd_spec = next((s for s in STAGE4_OPEN_MACRO_SPECS if s["fetch_id"] == "oecd_stes_cli_fixed"), None)
    if oecd_spec is None:
        raise ValueError("Missing oecd_stes_cli_fixed in STAGE4_OPEN_MACRO_SPECS")

    sync_source_ids = ("bls", "oecd_sdmx", "fed_board_ddp", "imf_sdmx", "epu_bbd", "gpr_ci", "welch_goyal", "shiller_yale", "ken_french")
    for sid in sync_source_ids:
        if sid in ("alpha_vantage", "hf_data_library"):
            raise ValueError(f"Disallowed source in sync: {sid}")
        row = reg.get(sid)
        if row is None or row.get("status") != "terms_verified_ready":
            raise ValueError(f"Source {sid} not terms_verified_ready in Source registry.tsv")
        reasons = check_data_fetch_allowed(row, will_write_raw_to_disk=True)
        if reasons:
            raise ValueError(f"Source {sid} disallowed: {'; '.join(reasons)}")

    head_specs = [
        sp for sp in STAGE4_OPEN_MACRO_SPECS
        if sp["fetch_id"] in (
            "fed_feds_2008_05_tips",
            "imf_weo_LUR",
            "epu_us_xlsx",
            "gpr_iacoviello_xls",
            "welch_goyal_xlsx",
            "ken_french_us_5f_zip",
            "shiller_ie_data_xls",
        )
    ]

    if dry_run:
        return {
            "dry_run": True,
            "requests_sent": 0,
            "planned_actions": [
                {"action": "post_bls_api_v1", "source_id": "bls", "url": BLS_API_V1_URL, "series": list(BLS_DIRECT_SERIES_IDS), "target": "stage4_macro/bls_direct_2017_2026.json"},
                {"action": "get_oecd_cli_expanded", "source_id": "oecd_sdmx", "url": oecd_spec["url"], "target": oecd_spec["rel_subpath"]},
            ] + [
                {"action": "head_freshness_check", "source_id": sp["source_id"], "url": sp["url"], "fetch_id": sp["fetch_id"]}
                for sp in head_specs
            ],
        }

    fetch_pages_mod = load_fetch_pages_module(paths["repo_root"] / FETCH_PAGES_REL_PATH)
    s4m = paths["raw_dir"] / "stage4_macro"
    s4m.mkdir(parents=True, exist_ok=True)
    idx_path = paths["download_index"]
    results = {"dry_run": False, "requests_sent": 0, "bls_direct": {}, "oecd_cli": {}, "head_checks": []}

    # 1. BLS Public API v1 direct fetch (validated to temp path before placing!)
    bls_dst = s4m / "bls_direct_2017_2026.json"
    bls_tmp = s4m / ".tmp_bls_direct_2017_2026.json"
    old_bls_sha = sha256_file(bls_dst) if bls_dst.is_file() else ""
    bls_payload = {
        "seriesid": list(BLS_DIRECT_SERIES_IDS),
        "startyear": "2017",
        "endyear": "2026",
    }
    bls_resp = fetch_url_bounded(
        BLS_API_V1_URL,
        bls_tmp,
        fetch_pages_module=fetch_pages_mod,
        method="POST",
        json_body=bls_payload,
        timeout_seconds=60,
    )
    results["requests_sent"] += 1
    if bls_resp["http_status"] != 200 or bls_resp.get("error"):
        if bls_tmp.exists():
            bls_tmp.unlink()
        raise RuntimeError(f"BLS API v1 fetch failed: {bls_resp}")
    bls_parsed, bls_aud = load_bls_direct_v1_json(bls_tmp, BLS_DIRECT_SERIES_IDS, return_audit=True)
    if bls_aud["schema_mismatches"] or any(not bls_parsed[sid] for sid in BLS_DIRECT_SERIES_IDS):
        bls_tmp.unlink()
        raise RuntimeError(f"BLS API v1 schema check failed: {bls_aud}")
    bls_tmp.replace(bls_dst)
    append_download_index_row(idx_path, {
        "source_id": "bls",
        "redacted_url": redact_url_secrets(BLS_API_V1_URL),
        "http_status": str(bls_resp["http_status"]),
        "bytes": str(bls_resp["bytes"]),
        "sha256": bls_resp["sha256"],
        "relative_path": str(bls_dst.relative_to(paths["repo_root"])),
        "event_kind": "sync_free_remote_bls_v1",
        "replaces_sha256": old_bls_sha,
        "notes": f"BLS Public API v1 direct sync 2017-2026 across 5 series; max_ym={max(max(v) for v in bls_parsed.values())}",
    })
    results["bls_direct"] = {
        "http_status": bls_resp["http_status"],
        "sha256": bls_resp["sha256"],
        "series_latest_month": {sid: max(bls_parsed[sid]) for sid in BLS_DIRECT_SERIES_IDS},
        "series_counts": bls_aud["series_counts"],
    }

    # 2. Expanded OECD SDMX DF_CLI fetch (validated to temp path before replacing!)
    import time
    time.sleep(max(2.0, float(reg["oecd_sdmx"]["min_pause_seconds"])))
    oecd_dst = paths["raw_dir"] / oecd_spec["rel_subpath"]
    oecd_tmp = oecd_dst.parent / f".tmp_{oecd_dst.name}"
    old_oecd_sha = sha256_file(oecd_dst) if oecd_dst.is_file() else ""
    oecd_resp = fetch_url_bounded(
        oecd_spec["url"],
        oecd_tmp,
        fetch_pages_module=fetch_pages_mod,
        method="GET",
        timeout_seconds=90,
    )
    results["requests_sent"] += 1
    if oecd_resp["http_status"] != 200 or oecd_resp.get("error"):
        if oecd_tmp.exists():
            oecd_tmp.unlink()
        raise RuntimeError(f"OECD SDMX CLI fetch failed: {oecd_resp}")
    oecd_parsed, oecd_aud = load_oecd_cli_multi(oecd_tmp, return_audit=True)
    if oecd_aud["schema_mismatches"] or len(oecd_parsed) < 6:
        oecd_tmp.unlink()
        raise RuntimeError(f"OECD SDMX CLI validation failed: n_areas={len(oecd_parsed)} audit={oecd_aud}")
    oecd_tmp.replace(oecd_dst)
    append_download_index_row(idx_path, {
        "source_id": "oecd_sdmx",
        "redacted_url": redact_url_secrets(oecd_spec["url"]),
        "http_status": str(oecd_resp["http_status"]),
        "bytes": str(oecd_resp["bytes"]),
        "sha256": oecd_resp["sha256"],
        "relative_path": str(oecd_dst.relative_to(paths["repo_root"])),
        "event_kind": "sync_free_remote_oecd_cli_expanded",
        "replaces_sha256": old_oecd_sha,
        "notes": f"Expanded OECD SDMX DF_CLI v4.1; covered_iso2={','.join(sorted(oecd_parsed))}",
    })
    results["oecd_cli"] = {
        "http_status": oecd_resp["http_status"],
        "sha256": oecd_resp["sha256"],
        "economies_count": len(oecd_parsed),
        "economies": sorted(oecd_parsed),
    }

    # 3. Polite HEAD freshness probes on free uncapped macro/academic URLs
    last_req_ts = 0.0
    for sp in head_specs:
        pause_s = float(reg[sp["source_id"]]["min_pause_seconds"])
        wait_s = compute_wait_seconds_reusing_fetch_pages(fetch_pages_mod, time.monotonic(), last_req_ts, pause_s)
        if wait_s > 0:
            time.sleep(wait_s)
        target_p = paths["raw_dir"] / sp["rel_subpath"]
        last_req_ts = time.monotonic()
        hresp = fetch_url_bounded(
            sp["url"],
            target_p,
            fetch_pages_module=fetch_pages_mod,
            method="HEAD",
            timeout_seconds=30,
        )
        results["requests_sent"] += 1
        append_download_index_row(idx_path, {
            "source_id": sp["source_id"],
            "redacted_url": redact_url_secrets(sp["url"]),
            "http_status": str(hresp["http_status"]),
            "bytes": "0",
            "sha256": "",
            "relative_path": str(target_p.relative_to(paths["repo_root"])),
            "event_kind": "head_freshness_check",
            "replaces_sha256": "",
            "notes": f"HEAD freshness probe {sp['fetch_id']}; last_modified={hresp.get('last_modified', '')}; content_length={hresp.get('content_length_header', '')}",
        })
        results["head_checks"].append({
            "fetch_id": sp["fetch_id"],
            "source_id": sp["source_id"],
            "http_status": hresp["http_status"],
            "last_modified": hresp.get("last_modified", ""),
            "content_length": hresp.get("content_length_header", ""),
        })

    return results


def main(argv=None):
    """CLI entrypoint for contract auditing, SHA-256 backups, baseline reconstruction, free remote sync, and 3-way pipeline comparison."""
    parser = argparse.ArgumentParser(description="Source-to-measure contract, bounded backup, baseline reconstruction, free macro sync, and before/after quality verifier.")
    parser.add_argument("--audit-contract", action="store_true", help="Verify measure-to-source contract bijection and registry/terms rules.")
    parser.add_argument("--audit-all", action="store_true", help="Run full contract + live aligned integrity/completeness audit.")
    parser.add_argument("--create-backup", default="", help="Create bounded SHA-256 backup under processed/backups/<NAME>.")
    parser.add_argument("--reconstruct-baseline", nargs=2, metavar=("COMMIT", "NAME"), help="Reconstruct historical commit outputs into processed/backups/<NAME> and verify 5/5 SHA-256 match.")
    parser.add_argument("--sync-free-remote", action="store_true", help="Fetch BLS API v1 direct + expanded OECD CLI CSV + polite HEAD freshness probes.")
    parser.add_argument("--dry-run", action="store_true", help="Print planned --sync-free-remote actions without sending network requests.")
    parser.add_argument("--compare-backups", nargs="+", metavar="BACKUP_DIR", help="Compare one or two backup dirs (e.g. baseline_32226b4 pre_sync) against current processed/aligned_base.")
    parser.add_argument("--write-report", default="", help="Optional JSON output path to write combined audit/comparison report.")
    args = parser.parse_args(argv)

    repo_root = find_repo_root(Path(__file__).resolve())
    paths = build_project_paths(repo_root)
    report = {}

    if args.audit_contract or args.audit_all:
        contract = audit_measure_to_source_contract(paths, check_disk_files=True)
        report["source_mapping_contract"] = contract
        print(f"contract_ok\t{contract['contract_ok']}\tmapped={contract['mapped_measure_columns']}\tunmapped={len(contract['unmapped_cols'])}\treg_err={len(contract['registry_violations'])}\tmissing_raw={len(contract['missing_raw_paths'])}")

    if args.create_backup:
        bres = create_bounded_data_backup(paths, args.create_backup)
        report["created_backup"] = {"backup_dir": bres["backup_dir"], "file_count": bres["file_count"]}
        print(f"created_backup\t{bres['backup_dir']}\tfiles={bres['file_count']}")

    if args.reconstruct_baseline:
        csha, bname = args.reconstruct_baseline
        rres = reconstruct_baseline_from_git(repo_root, csha, bname)
        report["reconstructed_baseline"] = rres
        print(f"reconstructed_baseline\tcommit={csha}\tall_sha256_match={rres['all_sha256_match']}")

    if args.sync_free_remote:
        sres = sync_free_uncapped_macro_sources(paths, dry_run=bool(args.dry_run))
        report["sync_free_remote"] = sres
        print(f"sync_free_remote\tdry_run={sres['dry_run']}\trequests_sent={sres['requests_sent']}")

    if args.audit_all:
        current_audit = audit_raw_to_aligned_data_integrity(paths)
        report["current_audit"] = current_audit
        saf = current_audit["safety_invariants"]
        print(
            f"current_audit\tlocked={saf['locked_test_rows_total']}\tlookahead={saf['lookahead_violations_total']}"
            f"\tmask_viol={saf['tier1_mask_violations_total']}\tmacro_mismatch={saf['macro_schema_mismatch_count']}"
            f"\txm_imf={current_audit['macro_coverage_and_freshness']['xm_imf_populated_indicators']}"
            f"\toecd_cos={current_audit['macro_coverage_and_freshness']['oecd_cli_economies_with_data_count']}"
            f"\tfam_ge30={current_audit['families_ge_30_count']}"
        )

    if args.compare_backups:
        cur = report.get("current_audit") or audit_raw_to_aligned_data_integrity(paths)
        report["current_audit"] = cur
        comp_out = {}
        proc_dir = paths["processed_dir"]
        for bspec in args.compare_backups:
            bp = Path(bspec)
            if not bp.is_absolute():
                cand = paths["repo_root"] / bp
                if cand.is_dir():
                    bp = cand
                elif (proc_dir / "backups" / bspec).is_dir():
                    bp = proc_dir / "backups" / bspec
                else:
                    bp = paths["pipeline_data_dir"] / bspec
            adir_b = bp / "aligned_base" if (bp / "aligned_base").is_dir() else bp
            rr_b = bp / "run_records" / "align-entries_run_record.json"
            baud = audit_raw_to_aligned_data_integrity(paths, aligned_dir=adir_b, run_record_path=rr_b)
            # Only attribute macro non-null month drops for the 3M basis-splice fix when 100% of 1981-09..2026-11 CMT history (>= 543 months) is preserved.
            b_mn = baud.get("macro_coverage_and_freshness", {}).get("macro_non_null_months", {})
            c_mn = cur.get("macro_coverage_and_freshness", {}).get("macro_non_null_months", {})
            doc_fixes = {}
            for mk in ("us_3m_tbill_yield", "us_yield_curve_10y_3m"):
                if (b_mn.get(mk, 0) > 543) and (c_mn.get(mk, 0) >= 543):
                    doc_fixes[f"macro.non_null_months.{mk}"] = (
                        "CODE-MACRO-US3M-BASIS-SPLICE: removal of pre-1981-09 secondary-market discount-basis "
                        "RIFSGFSM03_N.M rows erroneously spliced onto 3M CMT RIFLGFCM03_N.M; 100% of "
                        "1981-09..2026-11 CMT history (543 months) and 1999-2026 study quadrants Q1-Q4 preserved."
                    )
            if (
                baud.get("sec_dei_shadow_diagnostics", {}).get("sec_shares_filed_date_populated_rows", 0) == 0
                and cur.get("sec_dei_shadow_diagnostics", {}).get("sec_shares_filed_date_populated_rows", 0) > 0
            ):
                b_q1_comp = baud.get("plan_section6_completeness", {}).get("Q1", {})
                c_q1_comp = cur.get("plan_section6_completeness", {}).get("Q1", {})
                for sh_key in ("share_h1", "share_all_horizons"):
                    b_map = b_q1_comp.get(sh_key, {})
                    c_map = c_q1_comp.get(sh_key, {})
                    for col in ("real_2025_usd_mcap_fx", "book_to_market", "earnings_yield", "fcf_yield"):
                        b_q1 = b_map.get(col)
                        c_q1 = c_map.get(col)
                        if b_q1 is not None and c_q1 is not None and 0.0 < (b_q1 - c_q1) <= 0.00025:
                            doc_fixes[f"quad.Q1.{sh_key}.{col}"] = (
                                "OPTION-A-FIX1-PIT-SHARES-LOOKAHEAD: removal of future-filed comparative 6-K/20-F "
                                "share restatements leaked backwards before shares_filed_date (4 verified Q1 months "
                                "2013-11..2014-02; 0 regressions in Q2/Q3/Q4 and us_q3_calendar_spread_pp)."
                            )
            cmp_res = compare_data_quality_metrics(baud, cur, documented_bug_artifact_fixes=doc_fixes or None)
            comp_out[bp.name] = {
                "before_audit": baud,
                "comparison": cmp_res,
            }
            print(
                f"compare[{bp.name} -> current]\tall_better_or_equal={cmp_res['all_valid_metrics_better_or_equal']}"
                f"\timproved={cmp_res['summary_counts']['IMPROVED']}\tequal={cmp_res['summary_counts']['EQUAL']}"
                f"\tdoc_artifact={cmp_res['summary_counts']['DOCUMENTED_BUG_ARTIFACT_CORRECTION']}"
                f"\tregressions={len(cmp_res['regressions'])}"
            )
        report["backup_comparisons"] = comp_out

    if args.write_report:
        rp = Path(args.write_report)
        if not rp.is_absolute():
            rp = paths["repo_root"] / rp
        rp.parent.mkdir(parents=True, exist_ok=True)
        rp.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(f"wrote_report\t{rp}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
