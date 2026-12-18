"""Stage 3/4 (`align-entries`) execution: split-only monthly price alignment (including TWSE `MI_INDEX` month-end closing prices under locked Anchor Option 1 with transparent VWAP fallback and negative-VWAP repair, `FMSRFK` empirical implied shares, and point-in-time `BWIBBU_d` valuation ratios [`TWT49U` corporate-action split/dividend adjustments only, never live BVPS/EPS]), intra-month split and partial-month detection, historical cutoff-safe SEC filer status, ASC 842/606 + Stage 4 SEC XBRL fundamentals, G1-21 + Stage 4 primary Fed Board/CBC/OECD/IMF/Treasury/ECB/BLS/academic macro alignment, and Tier 1 / Tier 2 canonical `aligned_base/` tables (strictly train_company only, zero canonical imputation, zero individual prices printed).

Written on 2026-12-14 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Sections 0.1, 0.2, 4, 10, 13.1, 13.2, 18, and 20 (including Section 20.3 Option A), with all verified Stage 3/4 audit contracts (S-9 historical SEC filer status from recent+archived submissions.zip files, S-10 TWSE Oct 2008 3.5% down-limit and per-company ASC 842 fiscal-year adoption flags, S-12 split-only anchors never using Alpha Vantage adjusted close plus intra-month split H/L contamination guard and <=2026-11 window filter, M2-only money supply, BIS TC_ADJUST='A' credit, Welch-Goyal `lty`/`ltr`/`corpr` exclusion, and G1-21 3-tier deflation metadata).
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
    expand_annual_index_to_monthly_causal,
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
from core.stage4_parsers import (
    load_bls_direct_v1_json,
    load_cbc_taiwan_table,
    load_ecb_ciss_monthly,
    load_epu_monthly,
    load_fed_ddp_xml_series,
    load_fed_tips_monthly,
    load_gpr_monthly,
    load_ken_french_monthly_zip,
    load_oecd_cli_multi,
    load_shiller_cape_monthly,
    load_treasury_avg_ir_notes,
    load_treasury_mts_deficit_ratio_12m,
    load_welch_goyal_monthly,
    select_single_zip_member,
)
from core.streams import canonical_sort_records
from core.units import compute_adr_market_cap, format_safe_aggregate_summary
from stages.stage1 import DOMESTIC_ANNUAL_FORMS, FOREIGN_ANNUAL_FORMS, SEC_ANCHOR_CONCEPTS
from stages.stage3_lock_and_fetch import (
    _check_gate1_config_present,
    _extract_row_symbols,
    count_locked_test_files_on_disk,
    find_cross_side_symbol_collisions,
    find_reused_primary_symbols,
)
from stages.stage4_scale_up import parse_twse_bwibbu_payload, parse_twse_mi_index_payload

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
    ("ifrs-full", "CurrentLeaseLiabilities"),
)
ASC842_LEASE_LIAB_NONCURRENT_TAGS = (
    ("us-gaap", "OperatingLeaseLiabilityNoncurrent"),
    ("ifrs-full", "NoncurrentLeaseLiabilities"),
)
ASC842_LEASE_LIAB_TOTAL_TAGS = (
    ("us-gaap", "OperatingLeaseLiability"),
    ("ifrs-full", "LeaseLiabilities"),
)
DIVIDENDS_PAID_TAGS = (
    ("us-gaap", "PaymentsOfDividends"),
    ("us-gaap", "PaymentsOfDividendsCommonStock"),
    ("ifrs-full", "DividendsPaidClassifiedAsFinancingActivities"),
    ("ifrs-full", "DividendsPaid"),
)
# Stage 4 Option A untapped SEC XBRL concepts already present in raw/sec_bulk/companyfacts.zip (Entry 202)
SEC_EXTRA_CONCEPTS = {
    "public_float": (("dei", "EntityPublicFloat"),),
    "gross_profit": (("us-gaap", "GrossProfit"), ("ifrs-full", "GrossProfit")),
    "cost_of_revenue": (
        ("us-gaap", "CostOfRevenue"),
        ("us-gaap", "CostOfGoodsAndServicesSold"),
        ("us-gaap", "CostOfGoodsSold"),
        ("ifrs-full", "CostOfSales"),
    ),
    "interest_expense": (
        ("us-gaap", "InterestExpense"),
        ("us-gaap", "InterestExpenseDebt"),
        ("us-gaap", "InterestExpenseNonoperating"),
        ("ifrs-full", "FinanceCosts"),
    ),
    "da": (
        ("us-gaap", "DepreciationDepletionAndAmortization"),
        ("us-gaap", "DepreciationAndAmortization"),
        ("us-gaap", "Depreciation"),
        ("ifrs-full", "DepreciationAndAmortisationExpense"),
    ),
    "rd_expense": (
        ("us-gaap", "ResearchAndDevelopmentExpense"),
        ("ifrs-full", "ResearchAndDevelopmentExpense"),
    ),
    "buybacks_cash": (
        ("us-gaap", "PaymentsForRepurchaseOfCommonStock"),
        ("us-gaap", "StockRepurchasedDuringPeriodValue"),
        ("ifrs-full", "PaymentsToAcquireOrRedeemEntitysShares"),
    ),
    "repurchased_shares": (
        ("us-gaap", "StockRepurchasedDuringPeriodShares"),
        ("us-gaap", "TreasuryStockSharesAcquired"),
    ),
    "assets_current": (("us-gaap", "AssetsCurrent"), ("ifrs-full", "CurrentAssets")),
    "liab_current": (("us-gaap", "LiabilitiesCurrent"), ("ifrs-full", "CurrentLiabilities")),
    "short_term_debt": (
        ("us-gaap", "ShortTermBorrowings"),
        ("us-gaap", "DebtCurrent"),
        ("us-gaap", "LongTermDebtCurrent"),
        ("ifrs-full", "ShorttermBorrowings"),
        ("ifrs-full", "CurrentPortionOfLongtermBorrowings"),
    ),
    "eps_diluted": (("us-gaap", "EarningsPerShareDiluted"), ("ifrs-full", "DilutedEarningsLossPerShare")),
    "expected_vol": (
        ("us-gaap", "ShareBasedCompensationArrangementByShareBasedPaymentAwardFairValueAssumptionsExpectedVolatilityRate"),
        ("us-gaap", "ShareBasedCompensationArrangementByShareBasedPaymentAwardFairValueAssumptionsExpectedVolatilityRateMinimum"),
    ),
}

SEC_ANNUAL_FORMS = frozenset({"10-K", "10-K405", "10-KSB", "10-KT", "20-F", "40-F"})
SEC_CORE_STATEMENT_COLS = (
    "assets",
    "liabilities",
    "equity",
    "revenue",
    "operating_income",
    "net_income",
    "operating_cash_flow",
)
SEC_ANNUAL_FLOW_COLS = (
    "eps_diluted",
    "net_income",
    "operating_cash_flow",
    "revenue",
    "operating_income",
)
SEC_FLOW_CONCEPTS = frozenset({
    "revenue",
    "gross_profit",
    "cost_of_revenue",
    "operating_income",
    "interest_expense",
    "net_income",
    "da",
    "rd_expense",
    "operating_cash_flow",
    "capex",
    "dividends_paid",
    "buybacks_cash",
    "repurchased_shares",
    "eps_diluted",
})
SEC_TTM_FLOW_CONCEPTS = (
    "revenue",
    "gross_profit",
    "cost_of_revenue",
    "operating_income",
    "interest_expense",
    "net_income",
    "da",
    "rd_expense",
    "operating_cash_flow",
    "capex",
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
    # --- Stage 4 Option A Primary Fed Board, Taiwan CBC, OECD, IMF/PCPS, Treasury, ECB, BLS, and Academic Columns ---
    "us_2y_cmt_yield",
    "us_yield_curve_10y_2y",
    "us_cp_3m_nonfin_spread",
    "us_cp_3m_fin_spread",
    "us_prime_tbill_spread",
    "us_caputl_pct",
    "us_sloos_ci_tightening",
    "us_chgdel_all_loans_pct",
    "us_fed_dsr_pct",
    "us_fed_q_period_end",
    "us_g19_cons_cred_yoy",
    "us_h8_bank_credit_12m_pct",
    "us_h8_ci_loans_12m_pct",
    "us_tips_10y_real_yield",
    "us_breakeven_10y_infl",
    "us_payrolls_12m_pct",
    "us_core_cpi_12m_pct",
    "treasury_avg_ir_notes",
    "tw_m2_12m_pct",
    "tw_interbank_call_rate",
    "tw_10y_gov_yield",
    "tw_yield_curve_10y_short",
    "tw_cp_interbank_spread",
    "tw_corp5y_gov5y_spread",
    "home_short_rate",
    "home_10y_yield",
    "home_yield_curve",
    "home_credit_spread",
    "home_m2_12m_pct",
    "oecd_cli_index",
    "ecb_ciss_monthly",
    "imf_unemp_rate",
    "imf_gdp_per_capita_usd",
    "imf_gdp_per_capita_yoy_pct",
    "imf_gdp_per_capita_ppp",
    "imf_gov_revenue_gdp",
    "imf_gov_balance_gdp",
    "imf_priv_debt_gdp",
    "imf_hh_debt_gdp",
    "imf_nfc_debt_gdp",
    "imf_pcps_all_12m_pct",
    "imf_pcps_energy_12m_pct",
    "imf_pcps_metals_12m_pct",
    "epu_us_index",
    "epu_global_index",
    "gpr_global_index",
    "gpr_home_country_index",
    "wg_baa_aaa_spread",
    "wg_svar",
    "wg_ntis",
    "shiller_cape",
    "shiller_excess_cape_yield",
    "kf_home_mkt_rf",
    "kf_home_smb",
    "kf_home_hml",
    "kf_home_rmw",
    "kf_home_cma",
    "kf_us_mom",
    "us_fed_assets_12m_pct",
    "tw_reserve_money_12m_pct",
    "home_cb_balance_sheet_12m_pct",
    "tw_fx_deposits_12m_pct",
    "us_treasury_deficit_outlay_pct",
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
    "shares_filed_date",
    "currency",
    "public_float_currency",
    "buybacks_currency",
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
    "incalculable_reason",
    "record_kind",
    "flow_duration_basis",
)

STAGE4_ALIGNED_MACRO_COLS = (
    "us_2y_cmt_yield",
    "us_yield_curve_10y_2y",
    "us_cp_3m_nonfin_spread",
    "us_cp_3m_fin_spread",
    "us_prime_tbill_spread",
    "us_caputl_pct",
    "us_sloos_ci_tightening",
    "us_chgdel_all_loans_pct",
    "us_fed_dsr_pct",
    "us_g19_cons_cred_yoy",
    "us_h8_bank_credit_12m_pct",
    "us_h8_ci_loans_12m_pct",
    "us_tips_10y_real_yield",
    "us_breakeven_10y_infl",
    "us_payrolls_12m_pct",
    "us_core_cpi_12m_pct",
    "treasury_avg_ir_notes",
    "tw_m2_12m_pct",
    "tw_interbank_call_rate",
    "tw_10y_gov_yield",
    "tw_yield_curve_10y_short",
    "tw_cp_interbank_spread",
    "tw_corp5y_gov5y_spread",
    "home_short_rate",
    "home_10y_yield",
    "home_yield_curve",
    "home_credit_spread",
    "home_m2_12m_pct",
    "oecd_cli_index",
    "ecb_ciss_monthly",
    "imf_unemp_rate",
    "imf_gdp_per_capita_usd",
    "imf_gdp_per_capita_yoy_pct",
    "imf_gdp_per_capita_ppp",
    "imf_gov_revenue_gdp",
    "imf_gov_balance_gdp",
    "imf_priv_debt_gdp",
    "imf_hh_debt_gdp",
    "imf_nfc_debt_gdp",
    "imf_pcps_all_12m_pct",
    "imf_pcps_energy_12m_pct",
    "imf_pcps_metals_12m_pct",
    "epu_us_index",
    "epu_global_index",
    "gpr_global_index",
    "gpr_home_country_index",
    "wg_baa_aaa_spread",
    "wg_svar",
    "wg_ntis",
    "shiller_cape",
    "shiller_excess_cape_yield",
    "kf_home_mkt_rf",
    "kf_home_smb",
    "kf_home_hml",
    "kf_home_rmw",
    "kf_home_cma",
    "kf_us_mom",
    "us_fed_assets_12m_pct",
    "tw_reserve_money_12m_pct",
    "home_cb_balance_sheet_12m_pct",
    "tw_fx_deposits_12m_pct",
    "us_treasury_deficit_outlay_pct",
)

STAGE4_ALIGNED_FIRM_COLS = (
    "anchor_basis_used",
    "twse_div_yield_pct",
    "monthly_turnover_pct",
    "real_2025_usd_dollar_volume",
    "earnings_yield",
    "fcf_yield",
    "buyback_yield",
    "total_shareholder_yield",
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
    "real_2025_usd_public_float",
    "expected_volatility",
    "sic_code",
    "trailing_12m_8k_count",
)

# Canonical single-source Tier 1 post-cutoff mask columns (G1-13 Option 1, DEF-09) imported by downstream stages
BASE_TIER1_MASK_MACRO_COLS = (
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
)
BASE_TIER1_MASK_FIRM_COLS = (
    "raw_unadj_mcap_local",
    "real_2025_usd_mcap_fx",
    "book_to_market",
    "operating_margin",
    "roa",
    "debt_to_assets",
    "debt_ex_op_lease_to_assets_ex_rou",
    "capex_to_assets",
)
TIER1_MASK_MACRO_COLS = BASE_TIER1_MASK_MACRO_COLS + STAGE4_ALIGNED_MACRO_COLS
TIER1_MASK_FIRM_COLS = BASE_TIER1_MASK_FIRM_COLS + tuple(
    c for c in STAGE4_ALIGNED_FIRM_COLS if c != "anchor_basis_used"
)


def apply_tier1_cutoff_mask(row, cutoff_month):
    """Applies G1-13 Tier 1 post-cutoff masking for `cutoff_month` (`2018-12` or `2022-12`), raising ValueError on any unknown cutoff and blanking all `TIER1_MASK_MACRO_COLS` and `TIER1_MASK_FIRM_COLS` on flagged `'period_ends_after_cutoff'` rows while preserving independent cutoff masks. Pure function."""
    cm = str(cutoff_month)
    if cm not in (CUTOFF_2018, CUTOFF_2022):
        raise ValueError(f"Unsupported cutoff_month: {cutoff_month!r}; must be {CUTOFF_2018!r} or {CUTOFF_2022!r}")
    out = dict(row)
    suffix = "2018" if cm == CUTOFF_2018 else "2022"
    if out.get(f"macro_tier1_masked_{suffix}") == "period_ends_after_cutoff":
        for col in TIER1_MASK_MACRO_COLS:
            if col in out:
                out[col] = ""
    if out.get(f"fund_tier1_masked_{suffix}") == "period_ends_after_cutoff":
        for col in TIER1_MASK_FIRM_COLS:
            if col in out:
                out[col] = ""
    return out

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
) + STAGE4_ALIGNED_MACRO_COLS + STAGE4_ALIGNED_FIRM_COLS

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
    "fund_filed_date",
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
) + STAGE4_ALIGNED_MACRO_COLS + STAGE4_ALIGNED_FIRM_COLS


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


def _median_positive(vals):
    """Returns the median of a non-empty list of positive floats. Pure function."""
    ys = sorted(vals)
    n = len(ys)
    return ys[n // 2] if (n % 2 == 1) else 0.5 * (ys[n // 2 - 1] + ys[n // 2])


def _extract_us_split_events_from_doc(splits_payload):
    """Extracts and canonically sorts `(effective_date, split_factor)` pairs from an Alpha Vantage `SPLITS` payload. Pure function."""
    split_events = []
    for ev in (splits_payload or {}).get("data", []):
        eff = str(ev.get("effective_date", "")).strip()
        sf = _parse_float_clean(ev.get("split_factor"))
        if len(eff) >= 10 and sf is not None and sf > 0.0 and abs(sf - 1.0) > 1e-9:
            split_events.append((eff, sf))
    split_events.sort(key=lambda x: x[0])
    return split_events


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

    split_events = _extract_us_split_events_from_doc(splits_payload)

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
            "raw_vwap": None,
            "volume": volume,
            "trade_value_local": (raw_close * volume) if (volume is not None and volume >= 0.0) else None,
            "monthly_turnover_pct": None,
            "implied_shares_fmsrfk": None,
            "close_is_mi_index": False,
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


_TW_LEADING_NUM_RE = re.compile(r"^\s*([+-]?\d[\d,]*(?:\.\d+)?)")


def _parse_tw_leading_number(raw):
    """Extracts the leading finite float from TWSE detail cells that carry trailing Chinese units (e.g. '900.00000000 股', '1 元／股'). Pure function."""
    txt = str(raw if raw is not None else "").strip()
    m = _TW_LEADING_NUM_RE.match(txt)
    return _parse_float_clean(m.group(1)) if m else None


def parse_twse_twtauu_detail_payloads(detail_payloads):
    """Parses TWSE `TWTAVUDetail` JSON payloads strictly by header name into `{(stk_no, file_date): dict}`.

    Extracts split-only new shares per 1,000 old shares (`每壹仟股換發新股票：`), separate cash refund (`每股退還股款：`), separate cash dividend (`原股每股配發現金股利：`), and paid rights (`減資並(有償)現金增資：`). Pure function.
    """
    out = {}
    items = detail_payloads.items() if isinstance(detail_payloads, dict) else detail_payloads
    for key, payload in items or ():
        if not isinstance(payload, dict) or str(payload.get("stat") or "").strip().upper() != "OK":
            continue
        fields = [str(f).strip().rstrip("：:") for f in (payload.get("fields") or [])]
        rows = payload.get("data") or []
        if not fields or not rows or not isinstance(rows[0], list):
            continue
        row = rows[0]
        f_idx = {name: i for i, name in enumerate(fields)}
        def _find(sub):
            for fname, i in f_idx.items():
                if sub in fname and i < len(row):
                    return row[i]
            return None
        new_1000 = _parse_tw_leading_number(_find("每壹仟股換發新股票"))
        cash_ref = _parse_tw_leading_number(_find("每股退還股款"))
        cash_div = _parse_tw_leading_number(_find("原股每股配發現金股利"))
        paid_sh = _parse_tw_leading_number(_find("現金增資"))
        if new_1000 is None:
            continue
        stk, fdate = str(key[0]).strip().upper(), str(key[1]).strip()
        out[(stk, fdate)] = {
            "new_per_1000": new_1000,
            "cash_refund_per_share": cash_ref if cash_ref is not None else 0.0,
            "cash_div_per_share": cash_div if cash_div is not None else 0.0,
            "paid_rights_shares": paid_sh if paid_sh is not None else 0.0,
        }
    return out


def parse_twse_twt49u_detail_payloads(detail_payloads):
    """Parses TWSE `TWT49UDetail` JSON payloads (normalizing lowercase `stat='ok'`) strictly by header name into `{(stk_no, t1_compact): dict}`.

    Separates exact `cash_div` (`(每股配發現金股利)除息`) and stock dividend per 1,000 shares (`A. 按普通股股東持股比例每千股無償配股`). Pure function.
    """
    out = {}
    items = detail_payloads.items() if isinstance(detail_payloads, dict) else detail_payloads
    for key, payload in items or ():
        if not isinstance(payload, dict) or str(payload.get("stat") or "").strip().upper() != "OK":
            continue
        fields = [str(f).strip() for f in (payload.get("fields") or [])]
        rows = payload.get("data") or []
        if not fields or not rows or not isinstance(rows[0], list):
            continue
        row = rows[0]
        def _find(sub):
            for i, fname in enumerate(fields):
                if sub in fname and i < len(row):
                    return row[i]
            return None
        cdiv = _parse_tw_leading_number(_find("每股配發現金股利"))
        stk_1000 = _parse_tw_leading_number(_find("無償配股"))
        emp_1000 = _parse_tw_leading_number(_find("員工紅利轉增資"))
        paid_sh = _parse_tw_leading_number(_find("有償"))
        if cdiv is None or stk_1000 is None:
            continue
        stk, t1 = str(key[0]).strip().upper(), str(key[1]).strip()
        out[(stk, t1)] = {
            "cash_div": cdiv,
            "stock_div_per_1000": stk_1000,
            "emp_bonus_shares": emp_1000 if emp_1000 is not None else 0.0,
            "paid_rights_shares": paid_sh if paid_sh is not None else 0.0,
        }
    return out


def parse_twse_twtauu_events(twtauu_payloads, detail_by_key=None):
    """Parses TWSE `TWTAUU` capital reduction payloads strictly by header name (`恢復買賣日期`, `股票代號`, `減資原因`, `詳細資料`).

    Preserves the S-12 split-only contract by computing share-consolidation `sf = new_per_1000 / 1000.0` from `TWTAVUDetail` (or `stop_close / resume_ref` ONLY for pure `'彌補虧損'` without cash refund), NEVER baking cash refunds into split factors. Unresolvable rows emit `sf=None` to fail closed. Pure function.
    """
    events_by_code = {}
    det_map = detail_by_key or {}
    seen = set()
    for payload in twtauu_payloads or ():
        if not isinstance(payload, dict) or str(payload.get("stat") or "").strip().upper() != "OK":
            continue
        fields = [str(name).strip() for name in (payload.get("fields") or [])]
        idx = {name: i for i, name in enumerate(fields)}
        if "恢復買賣日期" not in idx or "股票代號" not in idx:
            continue
        det_i = idx.get("詳細資料")
        cause_i = idx.get("減資原因")
        sc_i = idx.get("停止買賣前收盤價格")
        rr_i = idx.get("恢復買賣參考價")
        for row in payload.get("data") or []:
            if not isinstance(row, list) or len(row) <= max(idx["恢復買賣日期"], idx["股票代號"]):
                continue
            code = str(row[idx["股票代號"]]).strip().upper()
            eff_iso = parse_roc_date_to_iso(row[idx["恢復買賣日期"]])
            if not code or not eff_iso:
                continue
            cause = str(row[cause_i]).strip() if (cause_i is not None and cause_i < len(row)) else ""
            sc = _parse_float_clean(row[sc_i]) if (sc_i is not None and sc_i < len(row)) else None
            rr = _parse_float_clean(row[rr_i]) if (rr_i is not None and rr_i < len(row)) else None
            fdate = ""
            if det_i is not None and det_i < len(row):
                dparts = [x.strip() for x in str(row[det_i] or "").split(",") if x.strip()]
                if len(dparts) >= 2 and dparts[1].isdigit():
                    fdate = dparts[1]
            det = det_map.get((code, fdate)) if fdate else None
            sf = None
            cash_div = 0.0
            kind = f"減資({cause})" if cause else "減資"
            if det and det.get("new_per_1000") and det["new_per_1000"] > 0.0 and (det.get("paid_rights_shares") or 0.0) <= 0.0:
                sf = det["new_per_1000"] / 1000.0
                cash_div = det.get("cash_div_per_share") or 0.0
            elif cause == "彌補虧損" and sc and rr and sc > 0.0 and rr > 0.0:
                sf = sc / rr
            else:
                sf = None
                cash_div = None
                kind = "減資未解"
            dkey = (code, eff_iso, kind)
            if dkey in seen:
                continue
            seen.add(dkey)
            events_by_code.setdefault(code, []).append((eff_iso, sf, cash_div, kind, "no"))
    for code in events_by_code:
        events_by_code[code].sort(key=lambda x: x[0])
    return events_by_code


def parse_twse_twtb8u_events(twtb8u_payloads):
    """Parses TWSE `TWTB8U` par-value change payloads strictly by header name into `{code: [(eff_iso, old_par/new_par, 0.0, '面額變更', 'no')]}`. Pure function."""
    events_by_code = {}
    seen = set()
    for payload in twtb8u_payloads or ():
        if not isinstance(payload, dict) or str(payload.get("stat") or "").strip().upper() != "OK":
            continue
        fields = [str(name).strip() for name in (payload.get("fields") or [])]
        idx = {name: i for i, name in enumerate(fields)}
        if "恢復買賣日期" not in idx or "股票代號" not in idx:
            continue
        sc_i = idx.get("停止買賣前收盤價格")
        rr_i = idx.get("恢復買賣參考價")
        for row in payload.get("data") or []:
            if not isinstance(row, list) or len(row) <= max(idx["恢復買賣日期"], idx["股票代號"]):
                continue
            code = str(row[idx["股票代號"]]).strip().upper()
            eff_iso = parse_roc_date_to_iso(row[idx["恢復買賣日期"]])
            sc = _parse_float_clean(row[sc_i]) if (sc_i is not None and sc_i < len(row)) else None
            rr = _parse_float_clean(row[rr_i]) if (rr_i is not None and rr_i < len(row)) else None
            if not code or not eff_iso:
                continue
            sf = (sc / rr) if (sc and rr and sc > 0.0 and rr > 0.0) else None
            dkey = (code, eff_iso, "面額變更")
            if dkey in seen:
                continue
            seen.add(dkey)
            events_by_code.setdefault(code, []).append((eff_iso, sf, 0.0 if sf is not None else None, "面額變更", "no"))
    for code in events_by_code:
        events_by_code[code].sort(key=lambda x: x[0])
    return events_by_code


def parse_twse_twt49u_events(twt49u_payloads, detail_by_key=None):
    """Parses TWSE TWT49U JSON payloads by header name (2003-2008 17-col Schema-0 + 2009-2026 15-col paired with `TWT49UDetail` breakdown).

    For 2009+ combined `'權息'` events lacking verified `TWT49UDetail`, emits `(eff_date_iso, None, None, '權息', 'yes')` so alignment NEVER corrupts split ratios with `pb / pr` or `cash_div = tot`. Pure function.
    """
    events_by_code = {}
    det_map = detail_by_key or {}
    seen = set()
    for payload in twt49u_payloads:
        if not isinstance(payload, dict) or str(payload.get("stat") or "").strip().upper() != "OK":
            continue
        fields = payload.get("fields") or []
        idx = {str(name).strip(): i for i, name in enumerate(fields)}
        if "資料日期" not in idx or "股票代號" not in idx or "權/息" not in idx:
            continue
        det_i = idx.get("詳細資料")
        for row in payload.get("data") or []:
            if not isinstance(row, list) or len(row) <= idx["權/息"]:
                continue
            code = str(row[idx["股票代號"]]).strip().upper()
            eff_iso = parse_roc_date_to_iso(row[idx["資料日期"]])
            if not code or not eff_iso:
                continue
            kind = str(row[idx["權/息"]]).strip()
            pb = _parse_float_clean(row[idx["除權息前收盤價"]]) if "除權息前收盤價" in idx else None
            pr = _parse_float_clean(row[idx["除權息參考價"]]) if "除權息參考價" in idx else None
            dv = _parse_float_clean(row[idx["息值"]]) if "息值" in idx else None
            tot = _parse_float_clean(row[idx["權值+息值"]]) if "權值+息值" in idx else None
            t1_compact = ""
            if det_i is not None and det_i < len(row):
                dparts = [x.strip() for x in str(row[det_i] or "").split(",") if x.strip()]
                if len(dparts) >= 2 and dparts[1].isdigit():
                    t1_compact = dparts[1]
            if not t1_compact:
                t1_compact = eff_iso.replace("-", "")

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
                combined_flag = "yes"
                if dv is not None and pb and pr and pr > 0.0 and (pb - dv) > 0.0:
                    # 2003-2008 schema explicitly separates cash dividend (息值): pure rights factor = (pb - dv) / pr
                    sf = (pb - dv) / pr
                    cash_div = dv
                else:
                    det = det_map.get((code, t1_compact))
                    if det and det.get("cash_div") is not None and det.get("stock_div_per_1000") is not None:
                        cdiv = det["cash_div"]
                        stk_1000 = det["stock_div_per_1000"]
                        paid_sh = det.get("paid_rights_shares") or 0.0
                        if paid_sh <= 0.0:
                            cash_div = cdiv
                            sf = 1.0 + stk_1000 / 1000.0
                        elif pb and pr and pr > 0.0 and (pb - cdiv) > 0.0:
                            cash_div = cdiv
                            sf = (pb - cdiv) / pr
                        else:
                            sf = None
                            cash_div = None
                    else:
                        # Fail closed: never substitute pb/pr or tot on unseparable 2009+ 權息 events
                        sf = None
                        cash_div = None
            dedup_key = (code, eff_iso, kind)
            if dedup_key in seen:
                continue
            seen.add(dedup_key)
            events_by_code.setdefault(code, []).append((eff_iso, sf, cash_div, kind, combined_flag))

    for code in events_by_code:
        events_by_code[code].sort(key=lambda x: x[0])
    return events_by_code


def parse_twse_twt49u_bvps_eps(twt49u_payloads):
    """Extracts reported Book Value per Share (`最近一次申報每股 (單位)淨值`) and EPS (`最近一次申報每股 (單位)盈餘`) from TWSE TWT49U payloads into `{code: [(eff_ym, bvps, eps), ...]}` sorted by month. Pure function."""
    out = {}
    seen = set()
    for payload in twt49u_payloads:
        if not isinstance(payload, dict) or payload.get("stat") != "OK":
            continue
        fields = [str(f).strip() for f in (payload.get("fields") or [])]
        date_i = fields.index("資料日期") if "資料日期" in fields else None
        code_i = fields.index("股票代號") if "股票代號" in fields else None
        bv_i = next((i for i, f in enumerate(fields) if "淨值" in f), None)
        eps_i = next((i for i, f in enumerate(fields) if "盈餘" in f), None)
        if date_i is None or code_i is None or (bv_i is None and eps_i is None):
            continue
        for row in payload.get("data") or []:
            if not isinstance(row, list) or len(row) <= max(date_i, code_i):
                continue
            code = str(row[code_i]).strip().upper()
            eff_iso = parse_roc_date_to_iso(row[date_i])
            if not code or not eff_iso:
                continue
            bv = _parse_float_clean(row[bv_i]) if (bv_i is not None and bv_i < len(row)) else None
            ep = _parse_float_clean(row[eps_i]) if (eps_i is not None and eps_i < len(row)) else None
            if bv is None and ep is None:
                continue
            k = (code, eff_iso[:7])
            if k in seen:
                continue
            seen.add(k)
            out.setdefault(code, []).append((eff_iso[:7], bv, ep))
    for code in out:
        out[code].sort(key=lambda x: x[0])
    return out


def compute_split_only_adjusted_tw_entries(
    fmsrfk_payloads,
    twt_events_for_code,
    *,
    ipo_date="",
    delisting_date="",
    end_month_cap=WINDOW_END_MONTH,
    mi_close_by_month=None,
):
    """Builds split/rights-adjusted monthly entries from TWSE FMSRFK annual JSON payloads + parsed TWT49U events + optional `MI_INDEX` month-end closing prices (Anchor Option 1 working choice, Entries 200 & 203).

    - Repairs any negative/corrupted FMSRFK VWAP field via `TradeValueA / TradeVolumeB` (counting repaired & skipped rows transparently).
    - Computes empirical monthly implied shares outstanding `TradeVolumeB / (TurnoverRatio / 100)` (0.103% median error vs official TWSE t187ap03_L).
    - Uses `MI_INDEX` month-end closing price (`收盤價`) as `raw_close`/`adj_close` whenever available (setting `anchor_basis = 'prior_month_split_only_close'` uniformly with U.S. equities), falling back transparently to repaired FMSRFK VWAP (`prior_month_twse_split_only_vwap`) on any month without a month-end closing print (e.g., 2004-01 or Lunar New Year gaps). Pure function.
    """
    mi_map = mi_close_by_month or {}
    by_month = {}
    dropped_out_of_window = 0
    neg_vwap_repaired = 0
    neg_turnover_nulled = 0
    skipped_invalid_rows = 0

    for payload in fmsrfk_payloads:
        if not isinstance(payload, dict) or payload.get("stat") != "OK":
            continue
        fields = payload.get("fields") or []
        idx = {str(name).strip(): i for i, name in enumerate(fields)}
        if "年度" not in idx or "月份" not in idx or "最高價" not in idx or "最低價" not in idx:
            continue
        vwap_col = next((i for name, i in idx.items() if "平均價" in name), None)
        val_col = next((i for name, i in idx.items() if "成交金額" in name), None)
        vol_col = next((i for name, i in idx.items() if "成交股數" in name), None)
        turn_col = next((i for name, i in idx.items() if "週轉率" in name), None)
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
            tval = _parse_float_clean(r[val_col]) if val_col is not None and val_col < len(r) else None
            vol = _parse_float_clean(r[vol_col]) if vol_col is not None and vol_col < len(r) else None
            turn = _parse_float_clean(r[turn_col]) if turn_col is not None and turn_col < len(r) else None
            if turn is not None and turn < 0.0:
                turn = None
                neg_turnover_nulled += 1
            if (vwap is None or vwap <= 0.0) and tval is not None and vol is not None and tval > 0.0 and vol > 0.0:
                vwap = tval / vol
                neg_vwap_repaired += 1
            if hi is None or lo is None or vwap is None or hi <= 0 or lo <= 0 or vwap <= 0:
                skipped_invalid_rows += 1
                continue
            implied_sh = (vol / (turn / 100.0)) if (vol is not None and vol > 0.0 and turn is not None and turn > 0.05) else None
            by_month[ym] = (hi, lo, vwap, vol, tval, turn, implied_sh)

    all_events = list(twt_events_for_code or [])
    split_events = [(eff, sf, div, kind, comb) for eff, sf, div, kind, comb in all_events if sf is not None and sf > 0.0]
    unresolved_qxi_yms = {eff[:7] for eff, sf, _d, kind, _c in all_events if sf is None and kind == "權息"}
    unresolved_split_yms = {eff[:7] for eff, sf, _d, kind, _c in all_events if sf is None and kind != "權息"}

    rows = []
    prev_adj_close = None
    prev_raw_close = None
    prev_implied_sh = None
    prev_close_was_mi = False
    prev_split_vwap_contam = False
    prev_month = None
    mi_close_count = 0
    vwap_fallback_count = 0

    for ym in sorted(by_month):
        raw_high, raw_low, raw_vwap, volume, tval, turn, implied_sh = by_month[ym]
        mi_cl = mi_map.get(ym)
        has_mi = mi_cl is not None and mi_cl > 0.0
        raw_close = mi_cl if has_mi else raw_vwap
        if has_mi:
            mi_close_count += 1
        else:
            vwap_fallback_count += 1

        cum_sf = 1.0
        sf_in_month = 1.0
        div_amt = None if ym in unresolved_qxi_yms else 0.0
        eff_dates = []
        intra_split = False
        combined_flag = ym in unresolved_qxi_yms
        for eff, sf, div, kind, comb in split_events:
            eff_ym = eff[:7]
            if eff_ym > ym:
                cum_sf *= sf
            elif eff_ym == ym:
                if div_amt is not None and div is not None:
                    div_amt += div
                elif div is None:
                    div_amt = None
                if comb == "yes":
                    combined_flag = True
                if abs(sf - 1.0) > 1e-6:
                    sf_in_month *= sf
                    eff_dates.append(eff)
                    if is_intra_month_split_date(eff, market="TW"):
                        intra_split = True

        adj_high = raw_high / cum_sf
        adj_low = raw_low / cum_sf
        adj_close = raw_close / cum_sf

        is_partial = False
        if len(ipo_date) >= 10 and ipo_date[:7] == ym and int(ipo_date[8:10]) > 3:
            is_partial = True
        if len(delisting_date) >= 10 and delisting_date[:7] == ym and int(delisting_date[8:10]) < 26:
            is_partial = True

        has_prior = prev_month is not None and add_months(prev_month, 1) == ym
        unrecorded_jump = False
        if has_prior and abs(sf_in_month - 1.0) <= 1e-6 and ym not in unresolved_split_yms:
            if prev_raw_close and prev_raw_close > 0.0 and raw_close > 0.0 and prev_implied_sh and implied_sh and prev_implied_sh > 0.0 and implied_sh > 0.0:
                p_ret = raw_close / prev_raw_close
                s_ret = implied_sh / prev_implied_sh
                if (p_ret >= 1.8 or p_ret <= 0.55) and (0.65 <= (p_ret * s_ret) <= 1.55):
                    unrecorded_jump = True

        prior_anchor_vwap_split = bool(has_prior and prev_split_vwap_contam)

        if ym in unresolved_qxi_yms:
            hl_status = "unresolved_combined_qxi"
            intra_contam = True
        elif ym in unresolved_split_yms or unrecorded_jump:
            hl_status = "unresolved_split"
            intra_contam = True
        elif intra_split:
            hl_status = "intra_month_split_unadjusted_hl"
            intra_contam = True
        elif prior_anchor_vwap_split:
            hl_status = "prior_anchor_split_vwap_contaminated"
            intra_contam = True
        elif is_partial:
            hl_status = "partial_month_ipo_or_delisting"
            intra_contam = False
        elif adj_low > adj_high:
            hl_status = "invalid_low_gt_high"
            intra_contam = False
        else:
            hl_status = "ok_full_month"
            intra_contam = False

        anchor_prior = prev_adj_close if has_prior else None
        if prior_anchor_vwap_split:
            anchor_basis = "prior_month_twse_split_vwap_contaminated"
        elif has_prior and prev_close_was_mi:
            anchor_basis = "prior_month_split_only_close"
        elif has_prior:
            anchor_basis = "prior_month_twse_split_only_vwap"
        else:
            anchor_basis = "prior_month_split_only_close" if has_mi else "prior_month_twse_split_only_vwap"

        rows.append({
            "month": ym,
            "raw_open": None,
            "raw_high": raw_high,
            "raw_low": raw_low,
            "raw_close": raw_close,
            "raw_vwap": raw_vwap,
            "volume": volume,
            "trade_value_local": tval,
            "monthly_turnover_pct": turn,
            "implied_shares_fmsrfk": implied_sh,
            "close_is_mi_index": has_mi,
            "dividend_amount": div_amt,
            "split_factor_in_month": sf_in_month,
            "cum_split_factor_to_latest": cum_sf,
            "adj_open": None,
            "adj_high": adj_high,
            "adj_low": adj_low,
            "adj_close": adj_close,
            "adj_anchor_prior_close": anchor_prior,
            "anchor_basis": anchor_basis,
            "has_split_in_month": "yes" if (eff_dates or ym in unresolved_split_yms or unrecorded_jump) else "no",
            "split_effective_date": ";".join(eff_dates),
            "intra_month_split_hl_contaminated": "yes" if intra_contam else "no",
            "twse_combined_rights_cash_event": "yes" if combined_flag else "no",
            "entry_hl_status": hl_status,
        })
        prev_adj_close = adj_close
        prev_raw_close = raw_close
        prev_implied_sh = implied_sh
        prev_close_was_mi = has_mi
        prev_split_vwap_contam = (not has_mi) and ((abs(sf_in_month - 1.0) > 1e-6) or unrecorded_jump or (ym in unresolved_split_yms) or (ym in unresolved_qxi_yms))
        prev_month = ym

    return rows, {
        "dropped_out_of_window": dropped_out_of_window,
        "split_events_count": len(split_events),
        "neg_vwap_repaired": neg_vwap_repaired,
        "neg_turnover_nulled": neg_turnover_nulled,
        "skipped_invalid_rows": skipped_invalid_rows,
        "mi_close_count": mi_close_count,
        "vwap_fallback_count": vwap_fallback_count,
    }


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
            form_8k_months = sorted(
                fd[:7] for frm, fd in pairs
                if str(frm or "").strip().upper().startswith("8-K") and len(str(fd or "")) >= 7
            )
            results[cik10] = {
                "filer_status_2018_hist": classify_historical_sec_filer_status(pairs, "2018-12-31"),
                "filer_status_2022_hist": classify_historical_sec_filer_status(pairs, "2022-12-31"),
                "fiscal_year_end_mmdd": str(doc.get("fiscalYearEnd") or "").strip(),
                "business_country_code": str(bus.get("stateOrCountry") or "").strip(),
                "business_country_desc": str(bus.get("stateOrCountryDescription") or "").strip(),
                "state_of_inc": str(doc.get("stateOfIncorporation") or "").strip(),
                "sic": str(doc.get("sic") or "").strip(),
                "form_8k_months": form_8k_months,
                "has_f6_adr": any(str(frm or "").strip().upper().startswith("F-6") for frm, _ in pairs),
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


def resolve_sec_shares_scale_anomalies(
    sorted_items,
    us_split_events=None,
    *,
    scale_ratio_threshold=50.0,
    unit_typo_ratio_threshold=5.0,
):
    """Strictly causal zero-lookahead validation & tag-clash disambiguation for SEC XBRL `shares_outstanding` observations (`DEF-21`).

    Iterates `sorted_items` in ascending chronological `(period_end, form_bucket)` order with earliest `filed_date` prioritized first (`#2`), compares each candidate share count only against (a) same-period `net_income / eps_diluted` (when `|eps| >= 0.05`) and (b) split-adjusted `shares_outstanding` from strictly earlier `period_end < cur_end` rows (`p_val * prod(sf)` across split events not already baked into `p_row`). Flags unexplained `>= 50x` scale errors as well as `>= 5x` unit typos corroborated by either a sane same-bucket share tag or double contradiction (`#3`), without imputation or peeking at future periods.
    """
    splits = [(eff, sf) for eff, sf in (us_split_events or ()) if len(eff) >= 10 and sf is not None and sf > 0.0]
    prior_valid = []  # list of (period_end, shares_filed_date, shares_val, ni_eps_corroborated, post_period_splits)
    pending_same_date = []
    cur_end_dt = None

    def _norm_cand(c):
        if len(c) >= 7:
            pri, dpref, fkey, accn, sp_days, tag, cval = c[:7]
            f_str = str(fkey or "")
            f_norm = f_str if len(f_str) >= 10 else "9999-99-99"
            return (int(pri), int(dpref), f_norm, str(accn or "~"), int(sp_days), str(tag or ""), cval)
        pri, fdt, cval, tag = c[:4]
        f_str = str(fdt or "")
        f_norm = f_str if len(f_str) >= 10 else "9999-99-99"
        return (int(pri), 0, f_norm, "~", -1, str(tag or ""), cval)

    for (end_dt, _fb), b in sorted_items:
        if end_dt != cur_end_dt:
            if pending_same_date:
                prior_valid.extend(pending_same_date)
                pending_same_date = []
            cur_end_dt = end_dt

        vals = b["values"]
        cands = list(b.get("shares_candidates") or [])
        if not cands:
            raw_sh = vals.get("shares_outstanding")
            if raw_sh is not None:
                cands = [(b["priorities"].get("shares_outstanding", 0), str(b.get("filed_date") or ""), raw_sh, b["tags"].get("shares_outstanding", ""))]
            else:
                b["shares_scale_anomaly"] = False
                b["shares_filed_date"] = ""
                continue

        norm_cands = [_norm_cand(c) for c in cands]
        pos_cands = [nc for nc in norm_cands if nc[6] is not None and nc[6] > 0.0]
        if not pos_cands:
            # Preserve raw zero share counts (handled downstream as 'zero_shares_outstanding', not a >=50x unit-scale error)
            b["shares_scale_anomaly"] = False
            b["shares_filed_date"] = str(b.get("filed_date") or "")
            continue

        ni_v = vals.get("net_income")
        eps_v = vals.get("eps_diluted")
        ni_eps_implied = abs(ni_v / eps_v) if (ni_v is not None and eps_v is not None and abs(ni_v) > 0.0 and abs(eps_v) >= 0.05) else None
        is_dei_only_bucket = not any(vals.get(col) is not None for col in SEC_CORE_STATEMENT_COLS)

        def _split_adj_prior_ref(target_dt):
            refs = []
            for p_dt, _p_fdt, p_sh, _cor, p_post_splits in prior_valid:
                mult = 1.0
                for eff, sf in splits:
                    if p_dt < eff <= target_dt and eff not in p_post_splits:
                        mult *= sf
                refs.append(p_sh * mult)
            return _median_positive(refs) if refs else None

        # Strict PIT-first total order independent of JSON obs_list iteration: earliest filed_date FIRST, then tag priority, duration pref, accession, span, tag, val
        pos_cands.sort(key=lambda nc: (nc[2], nc[0], nc[1], nc[3], nc[4], nc[5], nc[6]))

        chosen = None
        for idx_c, (pri, _dp, f_key, _accn, _sp, c_tag, c_val) in enumerate(pos_cands):
            if c_val is None or c_val <= 0.0:
                continue
            f_dt = "" if f_key == "9999-99-99" else f_key
            ni_ok = True
            if ni_eps_implied is not None and ni_eps_implied > 0.0:
                ni_ok = max(c_val / ni_eps_implied, ni_eps_implied / c_val) < scale_ratio_threshold
            if not ni_ok:
                continue

            if not prior_valid:
                cand_cap0 = f_dt if (len(f_dt) >= 10 and f_dt > end_dt) else end_dt
                post_sp0 = frozenset(eff for eff, _ in splits if end_dt < eff <= cand_cap0) if not is_dei_only_bucket else frozenset()
                chosen = (pri, f_dt, c_val, c_tag, ni_eps_implied is not None, post_sp0)
                break

            ref_end = _split_adj_prior_ref(end_dt)
            cand_cap_dt = f_dt if (len(f_dt) >= 10 and f_dt > end_dt) else end_dt
            ref_filed = _split_adj_prior_ref(cand_cap_dt) if cand_cap_dt != end_dt else ref_end

            r_end = max(c_val / ref_end, ref_end / c_val) if (ref_end and ref_end > 0.0) else scale_ratio_threshold
            r_fld = max(c_val / ref_filed, ref_filed / c_val) if (ref_filed and ref_filed > 0.0) else scale_ratio_threshold
            min_r = min(r_end, r_fld)
            if min_r < scale_ratio_threshold:
                if min_r >= unit_typo_ratio_threshold:
                    # Causal dual-corroboration guard for ~5x-50x unit/scale typos (#3) without false-flagging real splits or NCI/preferred NI/EPS spreads
                    alt_sane = False
                    for idx_o, (_po, _dpo, fo_key, _ao, _spo, _to, oc_val) in enumerate(pos_cands):
                        if idx_o == idx_c or oc_val is None or oc_val <= 0.0:
                            continue
                        fo_dt = "" if fo_key == "9999-99-99" else fo_key
                        oc_cap = fo_dt if (len(fo_dt) >= 10 and fo_dt > end_dt) else end_dt
                        o_ref_f = _split_adj_prior_ref(oc_cap) if oc_cap != end_dt else ref_end
                        o_re = max(oc_val / ref_end, ref_end / oc_val) if (ref_end and ref_end > 0.0) else scale_ratio_threshold
                        o_rf = max(oc_val / o_ref_f, o_ref_f / oc_val) if (o_ref_f and o_ref_f > 0.0) else scale_ratio_threshold
                        if min(o_re, o_rf) < 2.0:
                            alt_sane = True
                            break
                    double_contradiction = False
                    if (not alt_sane) and ni_eps_implied is not None and ni_eps_implied > 0.0:
                        r_ni = max(c_val / ni_eps_implied, ni_eps_implied / c_val)
                        ni_vs_re = max(ni_eps_implied / ref_end, ref_end / ni_eps_implied) if (ref_end and ref_end > 0.0) else scale_ratio_threshold
                        ni_vs_rf = max(ni_eps_implied / ref_filed, ref_filed / ni_eps_implied) if (ref_filed and ref_filed > 0.0) else scale_ratio_threshold
                        if r_ni >= unit_typo_ratio_threshold and min(ni_vs_re, ni_vs_rf) < 2.0:
                            double_contradiction = True
                    if alt_sane or double_contradiction:
                        continue
                post_sp = frozenset(eff for eff, _ in splits if end_dt < eff <= cand_cap_dt) if (cand_cap_dt > end_dt and r_fld < r_end) else frozenset()
                chosen = (pri, f_dt, c_val, c_tag, ni_eps_implied is not None, post_sp)
                break

            # If sole prior anchor lacked NI/EPS corroboration and current candidate matches NI/EPS tightly (<10x), reset in-memory reference for subsequent periods only
            if len(prior_valid) == 1 and not prior_valid[0][3] and ni_eps_implied is not None and ni_eps_implied > 0.0:
                if max(c_val / ni_eps_implied, ni_eps_implied / c_val) < 10.0:
                    prior_valid.clear()
                    cand_cap_reset = f_dt if (len(f_dt) >= 10 and f_dt > end_dt) else end_dt
                    post_sp_r = frozenset(eff for eff, _ in splits if end_dt < eff <= cand_cap_reset) if not is_dei_only_bucket else frozenset()
                    chosen = (pri, f_dt, c_val, c_tag, True, post_sp_r)
                    break

        if chosen is not None:
            pri, f_dt, c_val, c_tag, corrob, post_sp = chosen
            vals["shares_outstanding"] = c_val
            b["priorities"]["shares_outstanding"] = pri
            b["tags"]["shares_outstanding"] = c_tag
            b["shares_scale_anomaly"] = False
            b["shares_filed_date"] = f_dt
            pending_same_date.append((end_dt, f_dt, c_val, corrob, post_sp))
        else:
            vals["shares_outstanding"] = None
            b["shares_scale_anomaly"] = True
            b["shares_filed_date"] = ""


def _iso_span_days(start_dt, end_dt):
    """Returns `(end_date - start_date).days` for valid ISO YYYY-MM-DD strings, else None. Pure function."""
    s = str(start_dt or "").strip()
    e = str(end_dt or "").strip()
    if len(s) < 10 or len(e) < 10:
        return None
    try:
        return (datetime.date.fromisoformat(e[:10]) - datetime.date.fromisoformat(s[:10])).days
    except ValueError:
        return None


def _ym_index(ym):
    """Converts a YYYY-MM string to a monotonic integer month index. Pure function."""
    return int(ym[:4]) * 12 + int(ym[5:7])


def _compute_exact_ttm_flow(cname, cur_end, cur_bucket_obj, annual_by_end, ytd_by_end):
    """Computes exact 12-month trailing flow (`FY_prior + YTD_cur - YTD_prior_q`) strictly from causally observed GAAP filings (`<= cur_end`) with fiscal continuity verification across all stored YTD durations (`9m`, `6m`, `3m`). Returns None if any exact component is missing (zero imputation). Pure function."""
    if cur_bucket_obj["form_bucket"] == "annual":
        return cur_bucket_obj["values"].get(cname)
    cur_dur_map = cur_bucket_obj.get("values_ytd_by_dur", {}).get(cname)
    if not cur_dur_map:
        legacy_y = cur_bucket_obj.get("values_ytd", {}).get(cname)
        if legacy_y is None:
            return None
        cur_dur_map = {legacy_y[0]: legacy_y}

    cur_m = _ym_index(cur_end[:7])
    for db in ("9m", "6m", "3m"):
        cur_y = cur_dur_map.get(db)
        if cur_y is None:
            continue
        dur_bucket, _r_c, val_cur, start_dt_cur, _e_c, _f_c, _t_c, unit_cur, _fp_c = cur_y
        best_fy = None
        best_fy_end = ""
        for fe in sorted(annual_by_end, reverse=True):
            if fe >= cur_end:
                continue
            m_diff = cur_m - _ym_index(fe[:7])
            if not (2 <= m_diff <= 10):
                continue
            fy_rec = annual_by_end[fe].get("values_annual", {}).get(cname)
            if fy_rec is None or fy_rec[6] != unit_cur:
                continue
            gap_cur = _iso_span_days(fe, start_dt_cur)
            if gap_cur is None or not (-2 <= gap_cur <= 10):
                continue
            best_fy = fy_rec
            best_fy_end = fe
            break
        if best_fy is None:
            continue

        _r_f, val_fy, start_dt_fy, _e_f, _f_f, _t_f, _u_f, _fp_f = best_fy
        target_pq_m = cur_m - 12
        pq_cands = []
        for pe, pb in ytd_by_end.items():
            if pe >= best_fy_end:
                continue
            dist = abs(_ym_index(pe[:7]) - target_pq_m)
            if dist > 1:
                continue
            pq_rec = pb.get("values_ytd_by_dur", {}).get(cname, {}).get(dur_bucket)
            if pq_rec is None:
                legacy_pq = pb.get("values_ytd", {}).get(cname)
                if legacy_pq is not None and legacy_pq[0] == dur_bucket:
                    pq_rec = legacy_pq
            if pq_rec is None or pq_rec[0] != dur_bucket or pq_rec[7] != unit_cur:
                continue
            gap_pq = _iso_span_days(start_dt_fy, pq_rec[3])
            if gap_pq is None or not (-10 <= gap_pq <= 10):
                continue
            pq_cands.append((dist, pe, pq_rec[2]))
        if pq_cands:
            pq_cands.sort(key=lambda x: (x[0], x[1]))
            return float(val_fy) + float(val_cur) - float(pq_cands[0][2])
    return None


def parse_sec_companyfacts_for_entity(entity_id, cik10, cf_doc, fiscal_year_end_mmdd="", us_split_events=None, *, return_audit=False):
    """Extracts duration-enforced, point-in-time-vintage-safe, permutation-invariant SEC XBRL fundamental intervals (annual `[300, 400]`d and quarterly/semi-annual `10-Q`/`10-QT`/`6-K` + exact GAAP TTM `12m`), ASC 606 revenue tag provenance, ASC 842 per-company adoption FY + lease-stripped ratios, and derived same-currency profitability/liquidity/leverage/cash-flow/growth ratios with causal `shares_outstanding` scale-anomaly checks. Pure function."""
    empty_audit = {
        "sec_annual_non_fy_flow_rejected": 0,
        "sec_quarterly_invalid_span_rejected": 0,
        "sec_flow_missing_start_rejected": 0,
        "sec_annual_short_wavg_shares_rejected": 0,
        "sec_ttm_computed_rows": 0,
        "sec_ttm_missing_prior_rows": 0,
        "sec_currency_mismatch_blocked": 0,
        "sec_comparative_future_concept_rejected": 0,
        "sec_dual_partial_revenue_rejected": 0,
        "sec_debt_exceeds_liabilities_blocked": 0,
    }
    facts = cf_doc.get("facts", {})
    if not isinstance(facts, dict):
        return ([], "", empty_audit) if return_audit else ([], "")

    # Exclude generic `dividends_or_payouts` aggregator and remove Assets==Liabilities fallback (`LiabilitiesAndStockholdersEquity`) from alignment
    concept_map = {k: v for k, v in dict(SEC_ANCHOR_CONCEPTS).items() if k != "dividends_or_payouts"}
    concept_map["revenue"] = tuple(concept_map["revenue"]) + (
        ("us-gaap", "SalesRevenueGoodsNet"),
        ("us-gaap", "SalesRevenueServicesNet"),
    )
    concept_map["liabilities"] = (("us-gaap", "Liabilities"), ("ifrs-full", "Liabilities"))
    concept_map["shares_outstanding"] = tuple(concept_map["shares_outstanding"]) + (
        ("ifrs-full", "WeightedAverageShares"),
        ("ifrs-full", "AdjustedWeightedAverageShares"),
    )
    concept_map["rou_assets"] = ASC842_ROU_TAGS
    concept_map["op_lease_curr"] = ASC842_LEASE_LIAB_CURRENT_TAGS
    concept_map["op_lease_noncurr"] = ASC842_LEASE_LIAB_NONCURRENT_TAGS
    concept_map["op_lease_total"] = ASC842_LEASE_LIAB_TOTAL_TAGS
    concept_map["dividends_paid"] = DIVIDENDS_PAID_TAGS
    concept_map.update(SEC_EXTRA_CONCEPTS)

    allowed_forms = {"10-K", "10-K405", "10-KSB", "10-KT", "10-Q", "10-QT", "20-F", "40-F", "6-K"}
    annual_forms = SEC_ANNUAL_FORMS
    share_concepts = {"shares_outstanding", "repurchased_shares"}
    ytd_order = {"9m": 0, "6m": 1, "3m": 2}
    records_by_key = {}
    asc842_first_fy = None
    audit = dict(empty_audit)

    for cname, tag_specs in concept_map.items():
        is_flow = cname in SEC_FLOW_CONCEPTS
        for priority_idx, (tax, tag) in enumerate(tag_specs):
            tag_obj = facts.get(tax, {}).get(tag)
            if not isinstance(tag_obj, dict):
                continue
            units_dict = tag_obj.get("units", {})
            for unit_name, obs_list in units_dict.items():
                is_shares = cname in share_concepts
                is_pure = cname == "expected_vol"
                is_per_share = cname == "eps_diluted"
                u_clean = str(unit_name or "").strip()
                if is_shares and u_clean != "shares":
                    continue
                if is_pure and u_clean != "pure":
                    continue
                if is_per_share and "/shares" not in u_clean.lower():
                    continue
                u_norm = u_clean.upper()
                if not (is_shares or is_pure or is_per_share) and (len(u_norm) != 3 or not u_norm.isalpha()):
                    continue
                is_monetary = not (is_shares or is_pure or is_per_share)
                eps_cur = ""
                if is_per_share:
                    u_pre = u_clean.split("/", 1)[0].strip().upper()
                    if len(u_pre) == 3 and u_pre.isalpha():
                        eps_cur = u_pre
                mon_cur = eps_cur if is_per_share else (u_norm if is_monetary else "")
                unit_pref = 0 if mon_cur == "USD" else (1 if mon_cur else 2)

                for obs in obs_list:
                    form_raw = str(obs.get("form") or "").strip().upper()
                    is_amend = 1 if form_raw.endswith("/A") else 0
                    form = form_raw.replace("/A", "")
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
                    fb = "annual" if form in annual_forms else "quarterly"
                    span_days = _iso_span_days(start_dt, end_dt) if start_dt else None
                    is_transition_10kt = (form == "10-KT")

                    # Enforce explicit XBRL duration tags instead of JSON obs_list positional order (with 10-KT transition period routing, #10d)
                    if is_flow:
                        if span_days is None:
                            audit["sec_flow_missing_start_rejected"] += 1
                            continue
                        if is_transition_10kt:
                            if 300 <= span_days <= 400:
                                fb = "annual"
                            elif 60 <= span_days <= 299:
                                fb = "quarterly"
                            else:
                                audit["sec_quarterly_invalid_span_rejected"] += 1
                                continue
                        elif fb == "annual":
                            if not (300 <= span_days <= 400):
                                audit["sec_annual_non_fy_flow_rejected"] += 1
                                continue
                        else:
                            if not ((60 <= span_days <= 120) or (150 <= span_days <= 305)):
                                audit["sec_quarterly_invalid_span_rejected"] += 1
                                continue
                    elif cname == "shares_outstanding" and start_dt and span_days is not None:
                        if is_transition_10kt:
                            if 300 <= span_days <= 400:
                                fb = "annual"
                            elif 60 <= span_days <= 299:
                                fb = "quarterly"
                            else:
                                audit["sec_quarterly_invalid_span_rejected"] += 1
                                continue
                        elif fb == "annual" and not (300 <= span_days <= 400):
                            audit["sec_annual_short_wavg_shares_rejected"] += 1
                            continue
                        elif fb == "quarterly" and span_days > 310:
                            audit["sec_quarterly_invalid_span_rejected"] += 1
                            continue

                    if cname in ("rou_assets", "op_lease_total", "op_lease_noncurr") and end_dt >= "2019-01-01":
                        fy_int = int(fy) if str(fy or "").isdigit() else int(end_dt[:4])
                        if asc842_first_fy is None or fy_int < asc842_first_fy:
                            asc842_first_fy = fy_int

                    key = (end_dt, fb)
                    bucket = records_by_key.setdefault(key, {
                        "period_start": "",
                        "period_end": end_dt,
                        "form": form,
                        "form_bucket": fb,
                        "fy": str(fy or ""),
                        "fp": fp or ("FY" if fb == "annual" else ""),
                        "filed_date": "",
                        "shares_filed_date": "",
                        "currency": "",
                        "values": {},
                        "priorities": {},
                        "tags": {},
                        "values_annual": {},
                        "values_3m": {},
                        "values_ytd": {},
                        "values_ytd_by_dur": {},
                        "values_annual_by_cur": {},
                        "values_3m_by_cur": {},
                        "values_ytd_by_cur_dur": {},
                        "inst_obs_by_cur": {},
                        "currencies": {},
                        "rev_obs_meta": [],
                        "meta_cands": [],
                    })
                    filed_key = filed_dt if len(filed_dt) >= 10 else "9999-99-99"
                    accn_key = str(obs.get("accn") or "").strip() or "~"
                    full_tag = f"{tax}:{tag}"
                    zero_rev_pen = 1 if (cname == "revenue" and val == 0.0) else 0
                    rank = (zero_rev_pen, filed_key, is_amend, priority_idx, unit_pref, mon_cur, accn_key, start_dt, full_tag, val)
                    bucket["meta_cands"].append(
                        (
                            0 if cname in SEC_CORE_STATEMENT_COLS else 1,
                            filed_key,
                            is_amend,
                            priority_idx,
                            unit_pref,
                            mon_cur,
                            accn_key,
                            form,
                            str(fy or ""),
                            fp,
                        )
                    )

                    if is_flow:
                        if cname == "revenue":
                            rev_db = "annual" if fb == "annual" else ("3m" if 60 <= span_days <= 120 else ("6m" if span_days <= 220 else "9m"))
                            bucket["rev_obs_meta"].append((mon_cur, full_tag, filed_dt, rev_db))
                        if fb == "annual":
                            cur_map = bucket["values_annual_by_cur"].setdefault(cname, {})
                            cur = cur_map.get(mon_cur)
                            cand = (rank, val, start_dt, end_dt, filed_dt, full_tag, mon_cur, fp)
                            if cur is None or rank < cur[0]:
                                cur_map[mon_cur] = cand
                        else:
                            if 60 <= span_days <= 120:
                                cur3_map = bucket["values_3m_by_cur"].setdefault(cname, {})
                                cur3 = cur3_map.get(mon_cur)
                                cand3 = (rank, val, start_dt, end_dt, filed_dt, full_tag, mon_cur, fp)
                                if cur3 is None or rank < cur3[0]:
                                    cur3_map[mon_cur] = cand3
                                dur_map = bucket["values_ytd_by_cur_dur"].setdefault(cname, {}).setdefault(mon_cur, {})
                                cury = dur_map.get("3m")
                                if cury is None or rank < cury[1]:
                                    dur_map["3m"] = ("3m", rank, val, start_dt, end_dt, filed_dt, full_tag, mon_cur, fp)
                            else:
                                db = "6m" if span_days <= 220 else "9m"
                                dur_map = bucket["values_ytd_by_cur_dur"].setdefault(cname, {}).setdefault(mon_cur, {})
                                cury = dur_map.get(db)
                                if cury is None or rank < cury[1]:
                                    dur_map[db] = (db, rank, val, start_dt, end_dt, filed_dt, full_tag, mon_cur, fp)
                    else:
                        if cname == "shares_outstanding":
                            sp_sort = span_days if span_days is not None else -1
                            dur_pref = 0 if (
                                not start_dt
                                or (fb == "annual" and span_days is not None and 300 <= span_days <= 400)
                                or (fb == "quarterly" and span_days is not None and 60 <= span_days <= 120)
                            ) else 1
                            if val > 0.0:
                                bucket.setdefault("shares_candidates", []).append(
                                    (priority_idx, dur_pref, filed_key, accn_key, sp_sort, full_tag, val)
                                )
                            s_rank = (filed_key, is_amend, priority_idx, dur_pref, accn_key, sp_sort, full_tag, val)
                            i_map = bucket["inst_obs_by_cur"].setdefault(cname, {})
                            cur_i = i_map.get(mon_cur)
                            if cur_i is None or s_rank < cur_i[0]:
                                i_map[mon_cur] = (s_rank, priority_idx, val, start_dt, end_dt, filed_dt, full_tag, mon_cur, fp)
                        else:
                            i_map = bucket["inst_obs_by_cur"].setdefault(cname, {})
                            cur_i = i_map.get(mon_cur)
                            if cur_i is None or rank < cur_i[0]:
                                i_map[mon_cur] = (rank, priority_idx, val, start_dt, end_dt, filed_dt, full_tag, mon_cur, fp)

    # Merge 10-KT transition instant BS/share observations into their flowless-companion 10-KT quarterly transition bucket without swallowing 10-K EntityPublicFloat (#10d-2)
    for end_dt in sorted({k[0] for k in records_by_key}):
        q_key = (end_dt, "quarterly")
        a_key = (end_dt, "annual")
        if q_key in records_by_key and a_key in records_by_key:
            qb = records_by_key[q_key]
            ab = records_by_key[a_key]
            q_has_10kt = any(mc[7] == "10-KT" for mc in qb.get("meta_cands", ()))
            ab_has_10kt = any(mc[7] == "10-KT" for mc in ab.get("meta_cands", ()))
            if q_has_10kt and ab_has_10kt and not ab.get("values_annual_by_cur") and "public_float" not in ab.get("inst_obs_by_cur", {}):
                for cn, ab_cur_map in ab.get("inst_obs_by_cur", {}).items():
                    q_cur_map = qb["inst_obs_by_cur"].setdefault(cn, {})
                    for cur_k, cand_i in ab_cur_map.items():
                        cur_i = q_cur_map.get(cur_k)
                        if cur_i is None or cand_i[0] < cur_i[0]:
                            q_cur_map[cur_k] = cand_i
                if ab.get("shares_candidates"):
                    qb.setdefault("shares_candidates", []).extend(ab["shares_candidates"])
                qb.setdefault("meta_cands", []).extend(ab.get("meta_cands", ()))
                del records_by_key[a_key]

    # Finalize selected observations deterministically in ascending chronological order with entity-consistent bucket primary currency (#10b)
    entity_prev_core_cur = ""
    for (end_dt, fb) in sorted(records_by_key):
        b = records_by_key[(end_dt, fb)]
        core_curs_by_col = {}
        for col in SEC_CORE_STATEMENT_COLS:
            cs = set(c for c in b["inst_obs_by_cur"].get(col, {}) if c)
            if fb == "annual":
                cs |= set(c for c in b["values_annual_by_cur"].get(col, {}) if c)
            else:
                cs |= set(c for c in b["values_3m_by_cur"].get(col, {}) if c)
                cs |= set(c for c in b["values_ytd_by_cur_dur"].get(col, {}) if c)
            for c in cs:
                core_curs_by_col[c] = core_curs_by_col.get(c, 0) + 1
        bucket_cur = ""
        if core_curs_by_col:
            bucket_cur = min(
                core_curs_by_col,
                key=lambda c: (-core_curs_by_col[c], 0 if c == entity_prev_core_cur else 1, 0 if c == "USD" else 1, c),
            )
            if core_curs_by_col[bucket_cur] >= 2:
                entity_prev_core_cur = bucket_cur

        def _pick_cur_entry(by_cur_map):
            if not by_cur_map:
                return None
            if "" in by_cur_map and not bucket_cur:
                return by_cur_map[""]
            if bucket_cur and bucket_cur in by_cur_map:
                return by_cur_map[bucket_cur]
            if "" in by_cur_map:
                return by_cur_map[""]
            chosen_c = min(by_cur_map, key=lambda c: (0 if c == entity_prev_core_cur else 1, 0 if c == "USD" else 1, c))
            return by_cur_map[chosen_c]

        valid_stmt_filed_dates = []
        valid_any_filed_dates = []
        selected_mon_curs = []
        flow_starts = []
        if b.get("meta_cands"):
            cur_meta = [mc for mc in b["meta_cands"] if bucket_cur and mc[5] == bucket_cur] or b["meta_cands"]
            best_meta = min(cur_meta)
            b["form"] = best_meta[7]
            b["fy"] = best_meta[8]
            b["fp"] = best_meta[9] or ("FY" if fb == "annual" else "")

        # Determine original bucket filing vintage before committing concepts so comparative future columns (filed +1..+3y later) never poison b["filed_date"] or leak into earlier rows
        inst_picks = {}
        for cname, by_cur in b["inst_obs_by_cur"].items():
            rec_i = _pick_cur_entry(by_cur)
            if rec_i is not None:
                inst_picks[cname] = rec_i
        ann_picks = {}
        m3_picks = {}
        ytd_picks = {}
        if fb == "annual":
            for cname, by_cur in b["values_annual_by_cur"].items():
                rec_a = _pick_cur_entry(by_cur)
                if rec_a is not None:
                    ann_picks[cname] = rec_a
        else:
            for cname, by_cur in b["values_3m_by_cur"].items():
                rec_3 = _pick_cur_entry(by_cur)
                if rec_3 is not None:
                    m3_picks[cname] = rec_3
            for cname, by_cur_dur in b["values_ytd_by_cur_dur"].items():
                dur_map = _pick_cur_entry(by_cur_dur)
                if dur_map:
                    ytd_picks[cname] = dur_map

        picked_stmt_fds = []
        for cname, rec_i in inst_picks.items():
            if cname != "shares_outstanding" and len(rec_i[5]) >= 10:
                picked_stmt_fds.append((cname, rec_i[5]))
        for cname, rec_a in ann_picks.items():
            if len(rec_a[4]) >= 10:
                picked_stmt_fds.append((cname, rec_a[4]))
        for cname, rec_3 in m3_picks.items():
            if len(rec_3[4]) >= 10:
                picked_stmt_fds.append((cname, rec_3[4]))
        for cname, dur_map in ytd_picks.items():
            for rec_y in dur_map.values():
                if len(rec_y[5]) >= 10:
                    picked_stmt_fds.append((cname, rec_y[5]))
        orig_core_fds = [fdt for cn, fdt in picked_stmt_fds if cn in SEC_CORE_STATEMENT_COLS]
        orig_stmt_fds = [fdt for _cn, fdt in picked_stmt_fds]
        orig_filed_date = min(orig_core_fds) if orig_core_fds else (min(orig_stmt_fds) if orig_stmt_fds else "")

        # Fail-closed partial-revenue guard: if both SalesRevenueGoodsNet and SalesRevenueServicesNet exist for a vintage/currency/duration without any total revenue tag, reject partial sub-line revenue
        total_rev_tags = {
            "us-gaap:Revenues",
            "us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax",
            "us-gaap:SalesRevenueNet",
            "us-gaap:RevenueFromContractWithCustomerIncludingAssessedTax",
            "ifrs-full:Revenue",
        }
        partial_rev_tags = {"us-gaap:SalesRevenueGoodsNet", "us-gaap:SalesRevenueServicesNet"}

        def _is_dual_partial_rev_blocked(mon_cur_v: str, full_tag_v: str, rev_db_v: str) -> bool:
            if full_tag_v not in partial_rev_tags:
                return False
            tags_at_vintage = {
                ft
                for mc_v, ft, fdt_v, db_v in b.get("rev_obs_meta", ())
                if mc_v == mon_cur_v and db_v == rev_db_v and not (orig_filed_date and len(fdt_v) >= 10 and fdt_v > orig_filed_date)
            }
            return partial_rev_tags.issubset(tags_at_vintage) and not bool(total_rev_tags & tags_at_vintage)

        for cname, rec_i in inst_picks.items():
            _r, pri, val, _st, _en, fdt, full_tag, mon_cur, _fp = rec_i
            if cname != "shares_outstanding" and orig_filed_date and len(fdt) >= 10 and fdt > orig_filed_date:
                audit["sec_comparative_future_concept_rejected"] += 1
                continue
            b["values"][cname] = val
            b["priorities"][cname] = pri
            b["tags"][cname] = full_tag
            if len(fdt) >= 10:
                valid_any_filed_dates.append(fdt)
                if cname != "shares_outstanding":
                    valid_stmt_filed_dates.append(fdt)
            if mon_cur:
                b["currencies"][cname] = mon_cur
                selected_mon_curs.append(mon_cur)

        if fb == "annual":
            for cname, rec_a in ann_picks.items():
                rank, val, st, _en, fdt, full_tag, mon_cur, _fp = rec_a
                if orig_filed_date and len(fdt) >= 10 and fdt > orig_filed_date:
                    audit["sec_comparative_future_concept_rejected"] += 1
                    continue
                if cname == "revenue" and _is_dual_partial_rev_blocked(mon_cur, full_tag, "annual"):
                    audit["sec_dual_partial_revenue_rejected"] += 1
                    continue
                b["values_annual"][cname] = rec_a
                b["values"][cname] = val
                b["priorities"][cname] = rank[3]
                b["tags"][cname] = full_tag
                if st:
                    flow_starts.append(st)
                if len(fdt) >= 10:
                    valid_any_filed_dates.append(fdt)
                    valid_stmt_filed_dates.append(fdt)
                if mon_cur:
                    b["currencies"][cname] = mon_cur
                    selected_mon_curs.append(mon_cur)
            if flow_starts:
                b["period_start"] = min(flow_starts)
            elif any(b["values"].get(c) is not None for c in SEC_CORE_STATEMENT_COLS):
                b["period_start"] = f"{end_dt[:4]}-01-01"
            else:
                b["period_start"] = end_dt
        else:
            for cname, rec_3 in m3_picks.items():
                rank, val, st, _en, fdt, full_tag, mon_cur, _fp = rec_3
                if orig_filed_date and len(fdt) >= 10 and fdt > orig_filed_date:
                    audit["sec_comparative_future_concept_rejected"] += 1
                    continue
                if cname == "revenue" and _is_dual_partial_rev_blocked(mon_cur, full_tag, "3m"):
                    audit["sec_dual_partial_revenue_rejected"] += 1
                    continue
                b["values_3m"][cname] = rec_3
                b["values"][cname] = val
                b["priorities"][cname] = rank[3]
                b["tags"][cname] = full_tag
                if st:
                    flow_starts.append(st)
                if len(fdt) >= 10:
                    valid_any_filed_dates.append(fdt)
                    valid_stmt_filed_dates.append(fdt)
                if mon_cur:
                    b["currencies"][cname] = mon_cur
                    selected_mon_curs.append(mon_cur)
            for cname, dur_map in ytd_picks.items():
                kept_dur = {}
                for db_k, rec_y in dur_map.items():
                    if orig_filed_date and len(rec_y[5]) >= 10 and rec_y[5] > orig_filed_date:
                        audit["sec_comparative_future_concept_rejected"] += 1
                    elif cname == "revenue" and _is_dual_partial_rev_blocked(rec_y[7], rec_y[6], db_k):
                        audit["sec_dual_partial_revenue_rejected"] += 1
                    else:
                        kept_dur[db_k] = rec_y
                if not kept_dur:
                    continue
                b["values_ytd_by_dur"][cname] = kept_dur
                best_db = min(kept_dur, key=lambda d: (ytd_order[d], kept_dur[d][1]))
                rec_y = kept_dur[best_db]
                b["values_ytd"][cname] = rec_y
                if cname not in b["values_3m"]:
                    if len(rec_y[5]) >= 10:
                        valid_any_filed_dates.append(rec_y[5])
                        valid_stmt_filed_dates.append(rec_y[5])
                    if rec_y[7]:
                        b["currencies"].setdefault(cname, rec_y[7])
                        selected_mon_curs.append(rec_y[7])
            if flow_starts:
                b["period_start"] = min(flow_starts)
            else:
                ytd_starts = [y[3] for yd in b["values_ytd_by_dur"].values() for y in yd.values() if y[3]]
                b["period_start"] = min(ytd_starts) if ytd_starts else end_dt

        # Point-in-time vintage preservation: bucket filed_date = max(winning concept filed_dates), excluding DEI shares cover when core statement facts exist
        fd_pool = valid_stmt_filed_dates or valid_any_filed_dates
        b["filed_date"] = max(fd_pool) if fd_pool else ""
        if bucket_cur:
            b["currency"] = bucket_cur
        else:
            core_mon_curs = [b["currencies"][c] for c in SEC_CORE_STATEMENT_COLS if b["currencies"].get(c)]
            pref_pool = core_mon_curs or selected_mon_curs
            if pref_pool:
                b["currency"] = "USD" if "USD" in pref_pool else sorted(pref_pool)[0]

    # Fallback ASC 842 adoption FY per FASB ASU 2016-02 (PBE fiscal years beginning after 2018-12-15)
    if asc842_first_fy is None:
        if len(fiscal_year_end_mmdd) == 4 and fiscal_year_end_mmdd.isdigit():
            fye_m = int(fiscal_year_end_mmdd[:2])
            fye_d = int(fiscal_year_end_mmdd[2:])
            asc842_first_fy = 2019 if (fye_m == 12 and fye_d >= 15) else 2020
        else:
            asc842_first_fy = 2019

    sorted_items = sorted(records_by_key.items())
    resolve_sec_shares_scale_anomalies(sorted_items, us_split_events=us_split_events)

    annual_by_end = {end_dt: b for (end_dt, fb), b in sorted_items if fb == "annual"}
    ytd_by_end = {end_dt: b for (end_dt, fb), b in sorted_items if fb == "quarterly" and (b["values_ytd_by_dur"] or b["values_ytd"])}

    def _find_prior_12m_bucket(cur_end_ym, cur_bucket, cur_fp, *, require_same_flow, required_concept=None):
        target_ym = add_months(cur_end_ym, -12)
        lo_ym = add_months(target_ym, -1)
        hi_ym = add_months(target_ym, 1)
        cands = []
        for (p_end, p_fb), pb in sorted_items:
            p_ym = p_end[:7]
            if not (lo_ym <= p_ym <= hi_ym):
                continue
            if required_concept is not None:
                rv = pb["values"].get(required_concept)
                if rv is None or rv <= 0.0:
                    continue
            if require_same_flow:
                if p_fb != cur_bucket:
                    continue
                if cur_fp and pb["fp"] and pb["fp"] != cur_fp:
                    continue
            dist = abs(_ym_index(p_ym) - _ym_index(target_ym))
            same_fb = 0 if p_fb == cur_bucket else 1
            cands.append((same_fb, dist, p_end, p_fb, pb))
        if not cands:
            return None
        cands.sort(key=lambda x: (x[0], x[1], x[2], x[3]))
        return cands[0][4]

    out_rows = []
    sh_hist_rows = []
    rev_12m_by_ym = {}
    _LT_TAGS_INCL_CURRENT = frozenset({
        "us-gaap:LongTermDebt",
        "us-gaap:LongTermDebtAndCapitalLeaseObligations",
        "ifrs-full:Borrowings",
    })
    _ST_CURRENT_PORTION_TAGS = frozenset({
        "us-gaap:LongTermDebtCurrent",
        "us-gaap:DebtCurrent",
        "ifrs-full:CurrentPortionOfLongtermBorrowings",
    })
    for (end_dt, fb), b in sorted_items:
        v = b["values"]
        b_curs = b["currencies"]
        incalc = []
        if b.get("shares_scale_anomaly"):
            incalc.append("sec_xbrl_shares_scale_anomaly")

        def _same_cur(*cnames):
            cs = {b_curs.get(c) for c in cnames if b_curs.get(c)}
            if len(cs) <= 1:
                return True
            incalc.append("currency_mismatch_in_ratio")
            audit["sec_currency_mismatch_blocked"] += 1
            return False

        assets = v.get("assets")
        rou = v.get("rou_assets")
        assets_ex_rou = (assets - rou) if (assets is not None and rou is not None and _same_cur("assets", "rou_assets")) else (assets if rou is None else None)
        if b_curs.get("op_lease_curr") and b_curs.get("op_lease_noncurr") and _same_cur("op_lease_curr", "op_lease_noncurr"):
            op_lease_pair_ok = True
        else:
            op_lease_pair_ok = (v.get("op_lease_curr") is None or v.get("op_lease_noncurr") is None)
        op_lease = v.get("op_lease_total")
        if op_lease is None and op_lease_pair_ok and (v.get("op_lease_curr") is not None or v.get("op_lease_noncurr") is not None):
            op_lease = (v.get("op_lease_curr") or 0.0) + (v.get("op_lease_noncurr") or 0.0)
        liab = v.get("liabilities")
        lt_debt = v.get("long_term_debt")
        lt_tag = b["tags"].get("long_term_debt", "")
        lt_debt_valid = True
        if lt_debt is not None and liab is not None and liab > 0.0 and lt_debt > liab * 1.001 and _same_cur("long_term_debt", "liabilities"):
            lt_debt_valid = False
            debt_ex_lease = None
            incalc.append("sec_lt_debt_exceeds_liabilities")
            audit["sec_debt_exceeds_liabilities_blocked"] += 1
        elif lt_debt is not None:
            if lt_tag == "ifrs-full:NoncurrentFinancialLiabilities":
                op_l_sub = v.get("op_lease_noncurr")
                lease_src = "op_lease_noncurr"
            elif lt_tag in ("ifrs-full:Borrowings", "us-gaap:LongTermDebtAndCapitalLeaseObligations"):
                op_l_sub = op_lease
                lease_src = "op_lease_total" if v.get("op_lease_total") is not None else ("op_lease_noncurr" if v.get("op_lease_noncurr") is not None else "op_lease_curr")
            else:
                op_l_sub = None
                lease_src = ""
            if op_l_sub is not None:
                debt_ex_lease = max(0.0, lt_debt - op_l_sub) if _same_cur("long_term_debt", lease_src) else None
            else:
                debt_ex_lease = lt_debt
        else:
            debt_ex_lease = None
        rev = v.get("revenue")
        op_inc = v.get("operating_income")
        net_inc = v.get("net_income")
        ocf = v.get("operating_cash_flow")
        capex = v.get("capex")
        cash = v.get("cash")
        eq = v.get("equity")
        sh = v.get("shares_outstanding")

        gp = v.get("gross_profit")
        if gp is None and rev is not None and v.get("cost_of_revenue") is not None and _same_cur("revenue", "cost_of_revenue"):
            gp = rev - v["cost_of_revenue"]
        int_exp = v.get("interest_expense")
        da = v.get("da")
        rd = v.get("rd_expense")
        ac = v.get("assets_current")
        lc = v.get("liab_current")
        st_debt = v.get("short_term_debt")
        st_tag = b["tags"].get("short_term_debt", "")
        absorbed_st_debt = (lt_debt is not None and st_debt is not None and lt_tag in _LT_TAGS_INCL_CURRENT and st_tag in _ST_CURRENT_PORTION_TAGS)
        if not lt_debt_valid:
            tot_debt = None
            tot_debt_key = None
        elif st_debt is not None and not absorbed_st_debt and lc is not None and lc > 0.0 and st_debt > lc * 1.001 and _same_cur("short_term_debt", "liab_current"):
            tot_debt = None
            tot_debt_key = None
            incalc.append("sec_st_debt_exceeds_current_liabilities")
            audit["sec_debt_exceeds_liabilities_blocked"] += 1
        elif lt_debt is not None and st_debt is not None:
            if absorbed_st_debt:
                tot_debt = lt_debt
                tot_debt_key = "long_term_debt"
            else:
                tot_debt = (lt_debt + st_debt) if _same_cur("long_term_debt", "short_term_debt") else None
                tot_debt_key = "long_term_debt"
        elif lt_debt is not None:
            tot_debt = lt_debt
            tot_debt_key = "long_term_debt"
        elif st_debt is not None:
            tot_debt = st_debt
            tot_debt_key = "short_term_debt"
        else:
            tot_debt = None
            tot_debt_key = None
        if tot_debt is not None and liab is not None and liab > 0.0 and tot_debt > liab * 1.001 and _same_cur(tot_debt_key, "liabilities"):
            tot_debt = None
            tot_debt_key = None
            incalc.append("sec_tot_debt_exceeds_liabilities")
            audit["sec_debt_exceeds_liabilities_blocked"] += 1
        net_debt = (tot_debt - cash) if (tot_debt is not None and cash is not None and _same_cur(tot_debt_key, "cash")) else None

        # Exact 12-month flows for ALL flow-to-stock ratios (12m annual on 10-K/20-F; exact GAAP TTM on 10-Q/6-K)
        if fb == "annual":
            rev_12m = rev
            gp_12m = gp
            op_inc_12m = op_inc
            int_exp_12m = int_exp
            net_inc_12m = net_inc
            da_12m = da
            rd_12m = rd
            ocf_12m = ocf
            capex_12m = capex
            ttm_used = False
        else:
            rev_12m = _compute_exact_ttm_flow("revenue", end_dt, b, annual_by_end, ytd_by_end)
            cor_12m = _compute_exact_ttm_flow("cost_of_revenue", end_dt, b, annual_by_end, ytd_by_end)
            gp_12m = _compute_exact_ttm_flow("gross_profit", end_dt, b, annual_by_end, ytd_by_end)
            if gp_12m is None and rev_12m is not None and cor_12m is not None and _same_cur("revenue", "cost_of_revenue"):
                gp_12m = rev_12m - cor_12m
            op_inc_12m = _compute_exact_ttm_flow("operating_income", end_dt, b, annual_by_end, ytd_by_end)
            int_exp_12m = _compute_exact_ttm_flow("interest_expense", end_dt, b, annual_by_end, ytd_by_end)
            net_inc_12m = _compute_exact_ttm_flow("net_income", end_dt, b, annual_by_end, ytd_by_end)
            da_12m = _compute_exact_ttm_flow("da", end_dt, b, annual_by_end, ytd_by_end)
            rd_12m = _compute_exact_ttm_flow("rd_expense", end_dt, b, annual_by_end, ytd_by_end)
            ocf_12m = _compute_exact_ttm_flow("operating_cash_flow", end_dt, b, annual_by_end, ytd_by_end)
            capex_12m = _compute_exact_ttm_flow("capex", end_dt, b, annual_by_end, ytd_by_end)
            ttm_used = any(x is not None for x in (rev_12m, gp_12m, op_inc_12m, net_inc_12m, ocf_12m, capex_12m, rd_12m))
            if b["values_ytd"]:
                if ttm_used:
                    audit["sec_ttm_computed_rows"] += 1
                else:
                    audit["sec_ttm_missing_prior_rows"] += 1

        fcf_12m = (ocf_12m - abs(capex_12m)) if (ocf_12m is not None and capex_12m is not None and _same_cur("operating_cash_flow", "capex")) else None

        # Strict 12m-basis margins & interest coverage: NEVER fall back to 3m flows on quarterly buckets!
        rev_m = rev_12m if fb == "quarterly" else rev
        op_m = op_inc_12m if fb == "quarterly" else op_inc
        da_m = da_12m if fb == "quarterly" else da
        int_m = int_exp_12m if fb == "quarterly" else int_exp

        if rev_m is not None and op_m is not None and _same_cur("operating_income", "revenue"):
            if rev_m > 0.0:
                op_margin = op_m / rev_m
            else:
                op_margin = None
                incalc.append("zero_or_neg_revenue")
        else:
            op_margin = None

        if da_m is not None and da_m < 0.0:
            ebitda_margin = None
            incalc.append("negative_da")
        elif rev_m is not None and rev_m > 0.0 and op_m is not None and da_m is not None and _same_cur("operating_income", "da", "revenue"):
            ebitda_margin = (op_m + da_m) / rev_m
        else:
            ebitda_margin = None

        if op_m is not None and int_m is not None and abs(int_m) > 0.0 and _same_cur("operating_income", "interest_expense"):
            int_cov = op_m / abs(int_m)
        else:
            int_cov = None

        curr_ratio = (ac / lc) if (ac is not None and lc is not None and lc > 0.0 and _same_cur("assets_current", "liab_current")) else None
        roe = (net_inc_12m / eq) if (net_inc_12m is not None and eq is not None and eq > 0.0 and _same_cur("net_income", "equity")) else None

        if assets is not None and assets > 0.0:
            roa = (net_inc_12m / assets) if (net_inc_12m is not None and _same_cur("net_income", "assets")) else None
            d2a = (lt_debt / assets) if (lt_debt_valid and lt_debt is not None and _same_cur("long_term_debt", "assets")) else None
            c2a = (abs(capex_12m) / assets) if (capex_12m is not None and _same_cur("capex", "assets")) else None
            gp_key = "gross_profit" if b_curs.get("gross_profit") else "revenue"
            gp_a = (gp_12m / assets) if (gp_12m is not None and _same_cur(gp_key, "assets")) else None
            cash_a = (cash / assets) if (cash is not None and _same_cur("cash", "assets")) else None
            nd_a = (net_debt / assets) if (net_debt is not None and _same_cur(tot_debt_key, "cash", "assets")) else None
            fcf_a = (fcf_12m / assets) if (fcf_12m is not None and _same_cur("operating_cash_flow", "capex", "assets")) else None
            accr_a = ((net_inc_12m - ocf_12m) / assets) if (net_inc_12m is not None and ocf_12m is not None and _same_cur("net_income", "operating_cash_flow", "assets")) else None
            aturn = (rev_12m / assets) if (rev_12m is not None and _same_cur("revenue", "assets")) else None
            rd_a = (rd_12m / assets) if (rd_12m is not None and _same_cur("rd_expense", "assets")) else None
        else:
            roa = d2a = c2a = gp_a = cash_a = nd_a = fcf_a = accr_a = aturn = rd_a = None
            if assets is not None:
                incalc.append("zero_or_neg_assets")

        if assets_ex_rou is not None and assets_ex_rou > 0.0 and debt_ex_lease is not None and _same_cur("long_term_debt", "assets"):
            d2a_ex_lease = debt_ex_lease / assets_ex_rou
        else:
            d2a_ex_lease = None

        n_core_present = sum(1 for col in SEC_CORE_STATEMENT_COLS if v.get(col) is not None)
        if assets is not None or n_core_present >= 2:
            rec_kind = "core_statement"
        elif n_core_present >= 1:
            rec_kind = "single_core_fragment"
        elif sh is not None or b.get("shares_scale_anomaly"):
            rec_kind = "dei_shares_cover"
        elif v.get("public_float") is not None:
            rec_kind = "dei_public_float"
        else:
            rec_kind = "footnote_only"

        prev_bs = _find_prior_12m_bucket(end_dt[:7], fb, b["fp"], require_same_flow=False, required_concept="assets")
        prev_fl = _find_prior_12m_bucket(end_dt[:7], fb, b["fp"], require_same_flow=True, required_concept="revenue")
        prev_sh_b = _find_prior_12m_bucket(end_dt[:7], fb, b["fp"], require_same_flow=False, required_concept="shares_outstanding")
        prev_assets = prev_bs["values"].get("assets") if prev_bs else None
        cur_ac = b_curs.get("assets") or b["currency"]
        prev_ac = (prev_bs["currencies"].get("assets") or prev_bs["currency"]) if prev_bs else ""
        if assets is not None and prev_assets is not None and prev_assets > 0.0:
            if not cur_ac or not prev_ac or cur_ac == prev_ac:
                asset_g12 = (assets / prev_assets) - 1.0
            else:
                asset_g12 = None
                incalc.append("currency_mismatch_in_ratio")
                audit["sec_currency_mismatch_blocked"] += 1
        else:
            asset_g12 = None

        prev_rev = prev_fl["values"].get("revenue") if prev_fl else None
        cur_rc = b_curs.get("revenue") or b["currency"]
        prev_rc = (prev_fl["currencies"].get("revenue") or prev_fl["currency"]) if prev_fl else ""
        if rev is not None and prev_rev is not None and prev_rev > 0.0:
            if not cur_rc or not prev_rc or cur_rc == prev_rc:
                rev_g12 = (rev / prev_rev) - 1.0
            else:
                rev_g12 = None
                incalc.append("currency_mismatch_in_ratio")
                audit["sec_currency_mismatch_blocked"] += 1
        elif fb == "quarterly" and rev_12m is not None:
            target_r12_ym = add_months(end_dt[:7], -12)
            r12_cands = []
            for (p_ym, p_fb), (p_val_12, p_cur_12) in rev_12m_by_ym.items():
                if p_val_12 is None or p_val_12 <= 0.0:
                    continue
                dist_12 = abs(_ym_index(p_ym) - _ym_index(target_r12_ym))
                if dist_12 <= 1:
                    r12_cands.append((0 if p_fb == fb else 1, dist_12, p_ym, p_val_12, p_cur_12))
            if r12_cands:
                r12_cands.sort()
                _, _, _, prev_r12_val, prev_r12_cur = r12_cands[0]
                if not cur_rc or not prev_r12_cur or cur_rc == prev_r12_cur:
                    rev_g12 = (rev_12m / prev_r12_val) - 1.0
                else:
                    rev_g12 = None
                    incalc.append("currency_mismatch_in_ratio")
                    audit["sec_currency_mismatch_blocked"] += 1
            else:
                rev_g12 = None
        else:
            rev_g12 = None
        if rev_12m is not None:
            rev_12m_by_ym[(end_dt[:7], fb)] = (rev_12m, cur_rc)

        cur_sh_rec = None
        if sh is not None and sh > 0.0:
            cur_sh_rec = {
                "period_end": end_dt,
                "filed_date": b["filed_date"],
                "shares_filed_date": b.get("shares_filed_date", ""),
                "shares_outstanding": sh,
                "record_kind": rec_kind,
            }
        prev_sh = prev_sh_b["values"].get("shares_outstanding") if (prev_sh_b and prev_sh_b is not b) else None
        sh_iss12 = None
        if cur_sh_rec is not None and prev_sh is not None and prev_sh > 0.0:
            gap_m = _ym_index(end_dt[:7]) - _ym_index(prev_sh_b["period_end"][:7])
            if 6 <= gap_m <= 18:
                prev_sh_rec = {
                    "period_end": prev_sh_b["period_end"],
                    "filed_date": prev_sh_b["filed_date"],
                    "shares_filed_date": prev_sh_b.get("shares_filed_date", ""),
                    "shares_outstanding": prev_sh,
                    "record_kind": (
                        "core_statement"
                        if (prev_sh_b["values"].get("assets") is not None or sum(1 for c in SEC_CORE_STATEMENT_COLS if prev_sh_b["values"].get(c) is not None) >= 2)
                        else ("single_core_fragment" if any(prev_sh_b["values"].get(c) is not None for c in SEC_CORE_STATEMENT_COLS) else "dei_shares_cover")
                    ),
                }
                cur_sh_adj, _ = _causal_split_adjusted_shares_at_month(cur_sh_rec, end_dt[:7], sh_hist_rows, us_split_events or ())
                prev_sh_adj, _ = _causal_split_adjusted_shares_at_month(prev_sh_rec, end_dt[:7], sh_hist_rows, us_split_events or ())
                if cur_sh_adj and prev_sh_adj and cur_sh_adj > 0.0 and prev_sh_adj > 0.0:
                    sh_iss12 = math.log(cur_sh_adj / prev_sh_adj)
        if cur_sh_rec is not None:
            sh_hist_rows.append(cur_sh_rec)

        if fb == "annual" and b["values_annual"]:
            dur_basis = "12m_annual"
        elif fb == "quarterly" and b["values_3m"] and ttm_used:
            dur_basis = "3m_and_ttm_exact"
        elif fb == "quarterly" and ttm_used:
            dur_basis = "ytd_and_ttm_exact"
        elif fb == "quarterly" and b["values_3m"]:
            dur_basis = "3m_only_no_ttm"
        elif fb == "quarterly" and b["values_ytd"]:
            dur_basis = "ytd_only_no_ttm"
        else:
            dur_basis = "none_instant"

        pstart = b["period_start"] or end_dt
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
            "shares_filed_date": b.get("shares_filed_date", ""),
            "currency": b["currency"] or "USD",
            "public_float_currency": b_curs.get("public_float", ""),
            "buybacks_currency": b_curs.get("buybacks_cash", ""),
            "xbrl_revenue_tag_used": b["tags"].get("revenue", ""),
            "asc842_adopted_fy": str(asc842_first_fy),
            "assets": _fmt_float(assets, 2),
            "rou_assets": _fmt_float(rou, 2),
            "assets_ex_rou": _fmt_float(assets_ex_rou, 2),
            "liabilities": _fmt_float(v.get("liabilities"), 2),
            "equity": _fmt_float(eq, 2),
            "revenue": _fmt_float(rev, 2),
            "operating_income": _fmt_float(op_inc, 2),
            "net_income": _fmt_float(net_inc, 2),
            "operating_cash_flow": _fmt_float(ocf, 2),
            "capex": _fmt_float(capex, 2),
            "cash": _fmt_float(cash, 2),
            "long_term_debt": _fmt_float(lt_debt, 2),
            "operating_lease_liability": _fmt_float(op_lease, 2),
            "debt_ex_op_lease": _fmt_float(debt_ex_lease, 2),
            "shares_outstanding": _fmt_float(sh, 2),
            "dividends_paid": _fmt_float(v.get("dividends_paid"), 2),
            "operating_margin": _fmt_float(op_margin, 6),
            "roa": _fmt_float(roa, 6),
            "debt_to_assets": _fmt_float(d2a, 6),
            "debt_ex_op_lease_to_assets_ex_rou": _fmt_float(d2a_ex_lease, 6),
            "capex_to_assets": _fmt_float(c2a, 6),
            "public_float": _fmt_float(v.get("public_float"), 2),
            "gross_profit": _fmt_float(gp, 2),
            "interest_expense": _fmt_float(int_exp, 2),
            "da": _fmt_float(da, 2),
            "rd_expense": _fmt_float(rd, 2),
            "buybacks_cash": _fmt_float(v.get("buybacks_cash"), 2),
            "repurchased_shares": _fmt_float(v.get("repurchased_shares"), 2),
            "assets_current": _fmt_float(ac, 2),
            "liab_current": _fmt_float(lc, 2),
            "short_term_debt": _fmt_float(st_debt, 2),
            "eps_diluted": _fmt_float(v.get("eps_diluted"), 6),
            "expected_vol": _fmt_float(v.get("expected_vol"), 6),
            "gross_profitability": _fmt_float(gp_a, 6),
            "ebitda_margin": _fmt_float(ebitda_margin, 6),
            "interest_coverage": _fmt_float(int_cov, 6),
            "current_ratio": _fmt_float(curr_ratio, 6),
            "cash_to_assets": _fmt_float(cash_a, 6),
            "net_debt_to_assets": _fmt_float(nd_a, 6),
            "fcf_to_assets": _fmt_float(fcf_a, 6),
            "accruals_to_assets": _fmt_float(accr_a, 6),
            "roe": _fmt_float(roe, 6),
            "asset_turnover": _fmt_float(aturn, 6),
            "rd_to_assets": _fmt_float(rd_a, 6),
            "asset_growth_12m": _fmt_float(asset_g12, 6),
            "revenue_growth_12m": _fmt_float(rev_g12, 6),
            "share_issuance_12m": _fmt_float(sh_iss12, 6),
            "net_income_12m": _fmt_float(net_inc_12m, 2),
            "fcf_12m": _fmt_float(fcf_12m, 2),
            "incalculable_reason": ";".join(sorted(set(incalc))),
            "record_kind": rec_kind,
            "flow_duration_basis": dur_basis,
        })

    if return_audit:
        return out_rows, str(asc842_first_fy), audit
    return out_rows, str(asc842_first_fy)


def _load_bis_monthly_by_filter(zip_path, area_col, filter_fn, *, return_audit=False):
    """Streams a BIS CSV-in-ZIP via strict single-member zip selection and extracts `{area: {YYYY-MM: float}}` matching `filter_fn(row)` while detecting header/duplicate collisions. Bounded memory."""
    out = {}
    p = Path(zip_path)
    audit = {"file": p.name, "schema_mismatches": [], "duplicate_area_rows": 0}
    if not p.is_file():
        audit["schema_mismatches"].append(f"missing_file:{p.name}")
        return (out, audit) if return_audit else out
    with zipfile.ZipFile(p) as zf:
        member, err = select_single_zip_member(zf, suffix=".csv", label=p.name)
        if err:
            audit["schema_mismatches"].append(err)
            return (out, audit) if return_audit else out
        with zf.open(member) as fh:
            reader = csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8"))
            flds = reader.fieldnames or []
            if area_col not in flds:
                audit["schema_mismatches"].append(f"{p.name}:missing_area_col:{area_col}")
                return (out, audit) if return_audit else out
            tcols = [c for c in flds if len(c) == 7 and c[4] == "-" and c[:4].isdigit()]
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
                if area in out and out[area]:
                    audit["duplicate_area_rows"] += 1
                elif ser:
                    out[area] = ser
    if audit["duplicate_area_rows"]:
        audit["schema_mismatches"].append(f"{p.name}:duplicate_area_rows={audit['duplicate_area_rows']}")
    return (out, audit) if return_audit else out


def _load_bis_quarterly_by_filter(zip_path, area_col, filter_fn, *, return_audit=False):
    """Streams a quarterly BIS CSV-in-ZIP via strict single-member zip selection and returns `{area: {quarter_end_month: (period_start_ym, period_end_ym, float)}}`. Bounded memory."""
    out = {}
    p = Path(zip_path)
    audit = {"file": p.name, "schema_mismatches": [], "duplicate_area_rows": 0}
    if not p.is_file():
        audit["schema_mismatches"].append(f"missing_file:{p.name}")
        return (out, audit) if return_audit else out
    with zipfile.ZipFile(p) as zf:
        member, err = select_single_zip_member(zf, suffix=".csv", label=p.name)
        if err:
            audit["schema_mismatches"].append(err)
            return (out, audit) if return_audit else out
        with zf.open(member) as fh:
            reader = csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8"))
            flds = reader.fieldnames or []
            if area_col not in flds:
                audit["schema_mismatches"].append(f"{p.name}:missing_area_col:{area_col}")
                return (out, audit) if return_audit else out
            qcols = [c for c in flds if "-Q" in c and len(c) == 7 and c[:4].isdigit()]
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
                if area in out and out[area]:
                    audit["duplicate_area_rows"] += 1
                elif ser:
                    out[area] = ser
    if audit["duplicate_area_rows"]:
        audit["schema_mismatches"].append(f"{p.name}:duplicate_area_rows={audit['duplicate_area_rows']}")
    return (out, audit) if return_audit else out


def _load_fed_h6_m2_only(fed_h6_csv_path, *, return_audit=False):
    """Loads strictly continuous Fed H.6 M2 SA (`M2.M`) only — NEVER raw M1 (May 2020 Reg D break; G1-21). Pure function."""
    p = Path(fed_h6_csv_path)
    audit = {"file": p.name, "schema_mismatches": [], "months": 0}
    out = {}
    if not p.is_file():
        audit["schema_mismatches"].append(f"missing_file:{p.name}")
        return (out, audit) if return_audit else out
    lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
    hidx = next((i for i, l in enumerate(lines[:15]) if "Time Period" in l), None)
    if hidx is None:
        audit["schema_mismatches"].append(f"{p.name}:missing_Time_Period_header")
        return (out, audit) if return_audit else out
    reader = csv.DictReader(lines[hidx:])
    if "M2.M" not in (reader.fieldnames or []):
        audit["schema_mismatches"].append(f"{p.name}:missing_M2.M_column")
        return (out, audit) if return_audit else out
    for row in reader:
        tp = str(row.get("Time Period", "")).strip()
        if len(tp) == 7 and tp[4] == "-" and WINDOW_START_MONTH <= tp <= WINDOW_END_MONTH:
            v = _parse_float_clean(row.get("M2.M"))
            if v is not None and v > 0.0:
                out[tp] = v
    audit["months"] = len(out)
    if not out:
        audit["schema_mismatches"].append(f"{p.name}:empty_M2.M_series")
    return (out, audit) if return_audit else out


def _load_fed_daily_to_monthly_avg(csv_path, col_name, *, return_audit=False):
    """Aggregates daily Fed H.15 CSV column to calendar-month arithmetic averages using exact `math.fsum`. Pure function."""
    p = Path(csv_path)
    audit = {"file": p.name, "column": col_name, "schema_mismatches": [], "months": 0}
    buckets = {}
    if not p.is_file():
        audit["schema_mismatches"].append(f"missing_file:{p.name}")
        return ({}, audit) if return_audit else {}
    lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
    hidx = next((i for i, l in enumerate(lines[:15]) if "Time Period" in l), None)
    if hidx is None:
        audit["schema_mismatches"].append(f"{p.name}:missing_Time_Period_header")
        return ({}, audit) if return_audit else {}
    reader = csv.DictReader(lines[hidx:])
    if col_name not in (reader.fieldnames or []):
        audit["schema_mismatches"].append(f"{p.name}:missing_column_{col_name}")
        return ({}, audit) if return_audit else {}
    for row in reader:
        tp = str(row.get("Time Period", "")).strip()
        if len(tp) >= 7:
            ym = tp[:7]
            if WINDOW_START_MONTH <= ym <= WINDOW_END_MONTH:
                v = _parse_float_clean(row.get(col_name))
                if v is not None:
                    buckets.setdefault(ym, []).append(v)
    out = {ym: math.fsum(vals) / len(vals) for ym, vals in buckets.items() if vals}
    audit["months"] = len(out)
    if not out:
        audit["schema_mismatches"].append(f"{p.name}:empty_{col_name}_series")
    return (out, audit) if return_audit else out


def _load_ecb_monthly_yield(csv_path, *, return_audit=False):
    """Loads ECB euro-area 10Y monthly yield CSV into `{YYYY-MM: float}`. Pure function."""
    p = Path(csv_path)
    audit = {"file": p.name, "schema_mismatches": [], "months": 0}
    out = {}
    if not p.is_file():
        audit["schema_mismatches"].append(f"missing_file:{p.name}")
        return (out, audit) if return_audit else out
    with open(p, encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        flds = set(reader.fieldnames or [])
        if not {"TIME_PERIOD", "OBS_VALUE"} <= flds:
            audit["schema_mismatches"].append(f"{p.name}:missing_TIME_PERIOD_or_OBS_VALUE")
            return (out, audit) if return_audit else out
        for row in reader:
            tp = str(row.get("TIME_PERIOD") or "").strip()
            v = _parse_float_clean(row.get("OBS_VALUE"))
            if len(tp) == 7 and v is not None and WINDOW_START_MONTH <= tp <= WINDOW_END_MONTH:
                out[tp] = v
    audit["months"] = len(out)
    if not out:
        audit["schema_mismatches"].append(f"{p.name}:empty_series")
    return (out, audit) if return_audit else out


def _load_dbnomics_period_map(json_path, *, allow_nonpositive=False, expected_series_code=None, return_audit=False):
    """Loads DBnomics single-series JSON into `{period_key: float}`, strictly verifying single-series `docs` membership and `expected_series_code` when supplied instead of blind `docs[0]`, and normalizing month-end `YYYY-MM-DD` strings (e.g., Fed H.15 / G.17) to `YYYY-MM`. Pure function."""
    p_path = Path(json_path)
    audit = {"file": p_path.name, "expected_series_code": expected_series_code, "schema_mismatches": []}
    if not p_path.is_file():
        audit["schema_mismatches"].append(f"missing_file:{p_path.name}")
        return ({}, audit) if return_audit else {}
    payload = json.loads(p_path.read_text(encoding="utf-8"))
    docs = payload.get("series", {}).get("docs", [])
    if not isinstance(docs, list) or not docs:
        audit["schema_mismatches"].append(f"{p_path.name}:empty_docs")
        return ({}, audit) if return_audit else {}
    if expected_series_code:
        matched = [d for d in docs if str(d.get("series_code") or "").strip() == expected_series_code]
        if len(matched) != 1:
            audit["schema_mismatches"].append(f"{p_path.name}:series_code_mismatch_expected_{expected_series_code}_got_{[d.get('series_code') for d in docs]}")
            return ({}, audit) if return_audit else {}
        doc = matched[0]
    else:
        if len(docs) != 1:
            audit["schema_mismatches"].append(f"{p_path.name}:ambiguous_docs_count_{len(docs)}")
            return ({}, audit) if return_audit else {}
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
    return (out, audit) if return_audit else out


def _quarter_end_map_to_tuples(q_end_map):
    """Converts `{YYYY-MM_quarter_end: float}` into `{q_end_ym: (q_start_ym, q_end_ym, float)}` for unified Option B quarterly selection. Pure function."""
    out = {}
    for e_ym, val in (q_end_map or {}).items():
        if len(e_ym) == 7 and e_ym[4] == "-" and e_ym[:4].isdigit() and e_ym[5:7].isdigit():
            yr, em = int(e_ym[:4]), int(e_ym[5:7])
            if em in (3, 6, 9, 12):
                s_ym = f"{yr:04d}-{em - 2:02d}"
                out[e_ym] = (s_ym, e_ym, val)
    return out


def _yoy_pct(series_map, ym):
    now = series_map.get(ym)
    p12 = series_map.get(add_months(ym, -12))
    if now is not None and p12 is not None and p12 > 0.0:
        return (now / p12 - 1.0) * 100.0
    return None


EXTRA_HOME_ECONOMY_META = {
    "BM": ("BMU", "BMD"),
    "KY": ("CYM", "KYD"),
}


def build_stage2_macro_monthly_panel(
    stage2_raw_dir,
    calendar_months,
    *,
    base_year=2025,
    stage4_macro_dir=None,
    stage4_academic_dir=None,
    extra_iso2_meta=None,
):
    """Builds canonical home-economy macro panel across key economies (`US`, `TW`, `GB`, `JP`, `CN`, `HK`, `KR`, `CA`, `XM`, `AU`, `CH`, plus foreign SEC filer domiciles `BM`, `KY`) with exact validity periods, M2-only money supply, BIS TC_ADJUST='A' credit, G1-21 3-tier deflator factors, and optional Stage 4 primary Fed Board, Taiwan CBC, OECD, IMF/PCPS, Treasury, ECB, BLS, and academic datasets without fabricating unavailable domestic indicators. Pure given files."""
    s2 = Path(stage2_raw_dir)
    s4m = Path(stage4_macro_dir) if stage4_macro_dir else None
    s4a = Path(stage4_academic_dir) if stage4_academic_dir else None

    iso2_to_meta = {}
    for cur, (iso2, iso3) in sorted(CURRENCY_AREA_MAP.items()):
        if iso2 not in iso2_to_meta:
            iso2_to_meta[iso2] = (iso3, cur)
    for iso2, meta in EXTRA_HOME_ECONOMY_META.items():
        if iso2 not in iso2_to_meta:
            iso2_to_meta[iso2] = meta
    for iso2, meta in (extra_iso2_meta or {}).items():
        if iso2 and iso2 != "UNKNOWN" and iso2 not in iso2_to_meta:
            iso2_to_meta[iso2] = meta
    iso2_list = sorted(iso2_to_meta)
    iso3_list = sorted({v[0] for v in iso2_to_meta.values()})

    schema_mismatches = []

    def _rec_audit(aud):
        if aud and aud.get("schema_mismatches"):
            schema_mismatches.extend(aud["schema_mismatches"])

    def _rec_imf_audit(aud):
        if aud and aud.get("status") not in ("ok", "empty_file", "missing_file"):
            schema_mismatches.append(f"{Path(aud.get('source_path', '')).name}:{aud.get('indicator')}:{aud.get('status')}")

    bls_overlap_audit = {}

    bis_cpi, a = load_bis_monthly_cpi_index(s2 / "bis_WS_LONG_CPI_csv_col.zip", iso2_list, return_audit=True); _rec_audit(a)
    bis_fx, a = load_bis_monthly_fx_per_usd(s2 / "bis_WS_XRU_csv_col.zip", iso2_list, return_audit=True); _rec_audit(a)
    bis_cbpol, a = _load_bis_monthly_by_filter(s2 / "bis_WS_CBPOL_csv_col.zip", "REF_AREA", lambda r: r.get("FREQ") == "M", return_audit=True); _rec_audit(a)
    # Enforce TC_ADJUST='A' (Break-Adjusted) exclusively per G1-21!
    bis_tc_gdp, a = _load_bis_quarterly_by_filter(
        s2 / "bis_WS_TC_csv_col.zip",
        "BORROWERS_CTY",
        lambda r: r.get("TC_BORROWERS") == "P" and r.get("TC_LENDERS") == "A" and r.get("VALUATION") == "M" and r.get("UNIT_TYPE") == "770" and r.get("TC_ADJUST") == "A",
        return_audit=True,
    ); _rec_audit(a)
    bis_cgap, a = _load_bis_quarterly_by_filter(
        s2 / "bis_WS_CREDIT_GAP_csv_col.zip",
        "BORROWERS_CTY",
        lambda r: r.get("TC_BORROWERS") == "P" and r.get("TC_LENDERS") == "A" and r.get("CG_DTYPE") == "C",
        return_audit=True,
    ); _rec_audit(a)
    bis_dsr, a = _load_bis_quarterly_by_filter(
        s2 / "bis_WS_DSR_csv_col.zip",
        "BORROWERS_CTY",
        lambda r: r.get("DSR_BORROWERS") == "P",
        return_audit=True,
    ); _rec_audit(a)
    bis_eer, a = _load_bis_monthly_by_filter(
        s2 / "bis_WS_EER_csv_col.zip",
        "REF_AREA",
        lambda r: r.get("FREQ") == "M" and r.get("EER_TYPE") == "R" and r.get("EER_BASKET") == "B",
        return_audit=True,
    ); _rec_audit(a)
    bis_spp, a = _load_bis_quarterly_by_filter(
        s2 / "bis_WS_SPP_csv_col.zip",
        "REF_AREA",
        lambda r: r.get("VALUE") == "R" and r.get("UNIT_MEASURE") == "771",
        return_audit=True,
    ); _rec_audit(a)

    imf_cpi_pct, a = load_imf_datamapper_annual(s2 / "imf_weo_PCPIPCH.json", "PCPIPCH", iso3_list, return_audit=True); _rec_imf_audit(a)
    imf_ppp, a = load_imf_datamapper_annual(s2 / "imf_weo_PPPEX.json", "PPPEX", iso3_list, return_audit=True); _rec_imf_audit(a)
    imf_debt, a = load_imf_datamapper_annual(s2 / "imf_weo_GGXWDG_NGDP.json", "GGXWDG_NGDP", iso3_list, return_audit=True); _rec_imf_audit(a)
    imf_gdp, a = load_imf_datamapper_annual(s2 / "imf_weo_NGDP_RPCH.json", "NGDP_RPCH", iso3_list, return_audit=True); _rec_imf_audit(a)
    imf_ca, a = load_imf_datamapper_annual(s2 / "imf_weo_BCA_NGDPD.json", "BCA_NGDPD", iso3_list, return_audit=True); _rec_imf_audit(a)
    # Stage 4 Option A IMF WEO + Global Debt Database annual series (stored in raw/stage2_measures/)
    imf_lur, a = load_imf_datamapper_annual(s2 / "imf_weo_LUR.json", "LUR", iso3_list, return_audit=True); _rec_imf_audit(a)
    imf_gdppc, a = load_imf_datamapper_annual(s2 / "imf_weo_NGDPDPC.json", "NGDPDPC", iso3_list, return_audit=True); _rec_imf_audit(a)
    imf_pppppc, a = load_imf_datamapper_annual(s2 / "imf_weo_PPPPC.json", "PPPPC", iso3_list, return_audit=True); _rec_imf_audit(a)
    imf_govrev, a = load_imf_datamapper_annual(s2 / "imf_weo_GGR_G01_GDP_PT.json", "GGR_G01_GDP_PT", iso3_list, return_audit=True); _rec_imf_audit(a)
    imf_govbal, a = load_imf_datamapper_annual(s2 / "imf_weo_GGXCNL_NGDP.json", "GGXCNL_NGDP", iso3_list, return_audit=True); _rec_imf_audit(a)
    imf_privdebt, a = load_imf_datamapper_annual(s2 / "imf_Privatedebt_all.json", "Privatedebt_all", iso3_list, return_audit=True); _rec_imf_audit(a)
    imf_hhdebt, a = load_imf_datamapper_annual(s2 / "imf_HH_ALL.json", "HH_ALL", iso3_list, return_audit=True); _rec_imf_audit(a)
    imf_nfcdebt, a = load_imf_datamapper_annual(s2 / "imf_NFC_ALL.json", "NFC_ALL", iso3_list, return_audit=True); _rec_imf_audit(a)

    us_fedfunds, a = _load_fed_daily_to_monthly_avg(s2 / "fed_h15_fedfunds.csv", "RIFSPFF_N.D", return_audit=True); _rec_audit(a)
    us_10y, a = _load_dbnomics_period_map(s2 / "dbnomics_fed_h15_10y.json", allow_nonpositive=True, expected_series_code="RIFLGFCY10_N.M", return_audit=True); _rec_audit(a)
    us_3m, a = _load_dbnomics_period_map(s2 / "dbnomics_fed_h15_3m_tbill.json", allow_nonpositive=True, expected_series_code="RIFLGFCM03_N.M", return_audit=True); _rec_audit(a)
    ea_10y, a = _load_ecb_monthly_yield(s2 / "ecb_ea_10y_yield.csv", return_audit=True); _rec_audit(a)
    us_pce, a = _load_dbnomics_period_map(s2 / "dbnomics_bea_pce_price.json", expected_series_code="DPCERG-M", return_audit=True); _rec_audit(a)
    us_rdpi, a = _load_dbnomics_period_map(s2 / "dbnomics_bea_rdpi.json", expected_series_code="A067RX-M", return_audit=True); _rec_audit(a)
    us_unemp, a = _load_dbnomics_period_map(s2 / "dbnomics_bls_unemp.json", allow_nonpositive=True, expected_series_code="LNS14000000", return_audit=True); _rec_audit(a)
    us_ip, a = _load_dbnomics_period_map(s2 / "dbnomics_fed_g17_ip.json", expected_series_code="IP.B50001.S", return_audit=True); _rec_audit(a)
    us_m2, a = _load_fed_h6_m2_only(s2 / "fed_h6_money.csv", return_audit=True); _rec_audit(a)
    us_corp_q_raw, a = _load_dbnomics_period_map(s2 / "dbnomics_bea_corp_profits.json", allow_nonpositive=True, expected_series_code="A051RC-Q", return_audit=True); _rec_audit(a)
    us_corp_q = {}
    for qstr, val in us_corp_q_raw.items():
        if "-Q" in qstr and len(qstr) == 7:
            yr, qn = int(qstr[:4]), int(qstr[6])
            s_ym = f"{yr:04d}-{(qn - 1) * 3 + 1:02d}"
            e_ym = f"{yr:04d}-{qn * 3:02d}"
            us_corp_q[e_ym] = (s_ym, e_ym, val)

    # --- Stage 4 Option A Primary Fed Board, Taiwan CBC, OECD, IMF/PCPS, Treasury, ECB, BLS ---
    us_2y = {}
    us_3m_disc = {}
    us_cp_nf90 = {}
    us_cp_f90 = {}
    us_prime = {}
    us_caputl = {}
    us_sloos_q = {}
    us_chgdel_q = {}
    us_fed_dsr_q = {}
    us_g19_lvl = {}
    us_h8_bkcred = {}
    us_h8_ci = {}
    us_fed_assets_lvl = {}
    us_tips10 = {}
    us_bkeven10 = {}
    us_payrolls = {}
    us_core_cpi = {}
    treasury_avg_ir = {}
    treasury_mts_deficit_12m = {}
    tw_m2_12m_map = {}
    tw_reserve_money_12m_map = {}
    tw_fx_deposits_12m_map = {}
    tw_interbank = {}
    tw_cp_31_90 = {}
    tw_10y_gov = {}
    tw_gov_5y = {}
    tw_corp_5y = {}
    oecd_cli_by_iso2 = {}
    ecb_ciss = {}
    pcps_all = {}
    pcps_energy = {}
    pcps_metals = {}

    if s4m and s4m.is_dir():
        h15_d, a = load_fed_ddp_xml_series(
            s4m / "fed_ddp_H15.zip",
            ("RIFSPFF_N.M", "RIFLGFCY10_N.M", "RIFLGFCY02_N.M", "RIFLGFCM03_N.M", "RIFSGFSM03_N.M", "RIFSPPNAAD90_N.M", "RIFSPPFAAD90_N.M", "RIFSPBLP_N.M"),
            return_audit=True,
        ); _rec_audit(a)
        # Prefer direct Fed Board H.15 monthly XML (Closeness Rank 1) over DBnomics/daily fallbacks (keep 3M CMT & 3M discount separate!)
        us_fedfunds = {**us_fedfunds, **h15_d.get("RIFSPFF_N.M", {})}
        us_10y = {**us_10y, **h15_d.get("RIFLGFCY10_N.M", {})}
        us_3m = {**us_3m, **h15_d.get("RIFLGFCM03_N.M", {})}
        us_3m_disc = h15_d.get("RIFSGFSM03_N.M", {})
        us_2y = h15_d.get("RIFLGFCY02_N.M", {})
        us_cp_nf90 = h15_d.get("RIFSPPNAAD90_N.M", {})
        us_cp_f90 = h15_d.get("RIFSPPFAAD90_N.M", {})
        us_prime = h15_d.get("RIFSPBLP_N.M", {})

        g17_d, a = load_fed_ddp_xml_series(s4m / "fed_ddp_G17.zip", ("IP.B50001.S", "CAPUTL.B50001.S"), return_audit=True); _rec_audit(a)
        us_ip = {**us_ip, **g17_d.get("IP.B50001.S", {})}
        us_caputl = g17_d.get("CAPUTL.B50001.S", {})

        sloos_d, a = load_fed_ddp_xml_series(s4m / "fed_ddp_SLOOS.zip", ("SUBLPDCILS_N.Q",), return_audit=True); _rec_audit(a)
        us_sloos_q = _quarter_end_map_to_tuples(sloos_d.get("SUBLPDCILS_N.Q", {}))
        chgdel_d, a = load_fed_ddp_xml_series(s4m / "fed_ddp_CHGDEL.zip", ("STFBQD%STFBAIL_XEOP_MA.Q",), return_audit=True); _rec_audit(a)
        us_chgdel_q = _quarter_end_map_to_tuples(chgdel_d.get("STFBQD%STFBAIL_XEOP_MA.Q", {}))
        dsr_d, a = load_fed_ddp_xml_series(s4m / "fed_ddp_DSR.zip", ("DSR_RATIO",), return_audit=True); _rec_audit(a)
        us_fed_dsr_q = _quarter_end_map_to_tuples(dsr_d.get("DSR_RATIO", {}))

        g19_d, a = load_fed_ddp_xml_series(s4m / "fed_ddp_G19.zip", ("DTCTL.M",), return_audit=True); _rec_audit(a)
        us_g19_lvl = g19_d.get("DTCTL.M", {})
        h8_d, a = load_fed_ddp_xml_series(s4m / "fed_ddp_H8.zip", ("B1001NCBAM", "B1023NCBAM"), return_audit=True); _rec_audit(a)
        us_h8_bkcred = h8_d.get("B1001NCBAM", {})
        us_h8_ci = h8_d.get("B1023NCBAM", {})
        h41_d, a = load_fed_ddp_xml_series(s4m / "fed_ddp_H41.zip", ("RESPPA_N.WW",), return_audit=True); _rec_audit(a)
        us_fed_assets_lvl = h41_d.get("RESPPA_N.WW", {})

        (us_tips10, us_bkeven10), a = load_fed_tips_monthly(s4m / "fed_feds200805_tips_breakeven.csv", return_audit=True); _rec_audit(a)
        treasury_avg_ir, a = load_treasury_avg_ir_notes(s4m / "treasury_avg_interest_rates.json", return_audit=True); _rec_audit(a)
        treasury_mts_deficit_12m, a = load_treasury_mts_deficit_ratio_12m(s4m / "treasury_mts_table_1.json", return_audit=True); _rec_audit(a)
        ecb_ciss, a = load_ecb_ciss_monthly(s4m / "ecb_ciss_daily.csv", return_audit=True); _rec_audit(a)
        oecd_cli_by_iso2, a = load_oecd_cli_multi(s4m / "oecd_stes_cli_multi.csv", return_audit=True); _rec_audit(a)
        us_payrolls, a = _load_dbnomics_period_map(s4m / "dbnomics_bls_payrolls.json", expected_series_code="CES0000000001", return_audit=True); _rec_audit(a)
        us_core_cpi, a = _load_dbnomics_period_map(s4m / "dbnomics_bls_core_cpi.json", expected_series_code="CUSR0000SA0L1E", return_audit=True); _rec_audit(a)
        bls_dir_p = s4m / "bls_direct_2017_2026.json"
        if bls_dir_p.is_file():
            bls_dir_map, a = load_bls_direct_v1_json(
                bls_dir_p,
                ("LNS14000000", "CES0000000001", "CUSR0000SA0L1E", "CUSR0000SA0", "CUUR0000SA0"),
                return_audit=True,
            ); _rec_audit(a)
            db_cpi_sa, _ = _load_dbnomics_period_map(s2 / "dbnomics_bls_cpiu.json", expected_series_code="CUSR0000SA0", return_audit=True)
            db_cpi_nsa, _ = _load_dbnomics_period_map(s2 / "dbnomics_bls_cpiu_nsa.json", expected_series_code="CUUR0000SA0", return_audit=True)
            for sid, old_ser in (
                ("LNS14000000", us_unemp),
                ("CES0000000001", us_payrolls),
                ("CUSR0000SA0L1E", us_core_cpi),
                ("CUSR0000SA0", db_cpi_sa),
                ("CUUR0000SA0", db_cpi_nsa),
            ):
                new_ser = bls_dir_map.get(sid, {})
                overlap_yms = sorted(ym for ym in (set(old_ser) & set(new_ser)) if "2017-01" <= ym <= "2024-12")
                if overlap_yms:
                    max_abs = max(abs(new_ser[ym] - old_ser[ym]) for ym in overlap_yms)
                    max_rel = max(
                        abs(new_ser[ym] - old_ser[ym]) / max(abs(old_ser[ym]), 1e-12)
                        for ym in overlap_yms
                    )
                    bls_overlap_audit[sid] = {
                        "overlap_months_2017_2024": len(overlap_yms),
                        "max_abs_diff": round(max_abs, 6),
                        "max_rel_diff": round(max_rel, 6),
                        "latest_month": max(new_ser) if new_ser else "",
                    }
                    if sid == "LNS14000000":
                        if max_abs > 0.35:
                            schema_mismatches.append(f"bls_direct_2017_2026.json:{sid}:overlap_abs_diff_{max_abs:.6f}_gt_0.35")
                    elif sid == "CUUR0000SA0":
                        if max_rel > 0.002:
                            schema_mismatches.append(f"bls_direct_2017_2026.json:{sid}:overlap_rel_diff_{max_rel:.6f}_gt_0.002")
                    elif sid in ("CUSR0000SA0", "CUSR0000SA0L1E"):
                        if max_rel > 0.010:
                            schema_mismatches.append(f"bls_direct_2017_2026.json:{sid}:overlap_rel_diff_{max_rel:.6f}_gt_0.010")
                    elif sid == "CES0000000001":
                        if max_rel > 0.015:
                            schema_mismatches.append(f"bls_direct_2017_2026.json:{sid}:overlap_rel_diff_{max_rel:.6f}_gt_0.015")
                    elif max_rel > 0.015:
                        schema_mismatches.append(f"bls_direct_2017_2026.json:{sid}:overlap_rel_diff_{max_rel:.6f}_gt_0.015")
            us_unemp = {**us_unemp, **bls_dir_map.get("LNS14000000", {})}
            us_payrolls = {**us_payrolls, **bls_dir_map.get("CES0000000001", {})}
            us_core_cpi = {**us_core_cpi, **bls_dir_map.get("CUSR0000SA0L1E", {})}
            # Splice validated BLS CUUR0000SA0 missing months (e.g. 2026-11) onto BIS US CPI using exact 2017-2024 median scale factor (#5)
            bls_cuur = bls_dir_map.get("CUUR0000SA0", {})
            if bls_cuur and bis_cpi.get("US") and not any(":CUUR0000SA0:" in m for m in schema_mismatches):
                bis_us = dict(bis_cpi["US"])
                ov_yms = sorted(ym for ym in (set(bis_us) & set(bls_cuur)) if "2017-01" <= ym <= "2024-12" and bls_cuur[ym] > 0.0 and bis_us[ym] > 0.0)
                if len(ov_yms) >= 12:
                    ov_ratios = sorted(bis_us[ym] / bls_cuur[ym] for ym in ov_yms)
                    r_mid = ov_ratios[len(ov_ratios) // 2] if (len(ov_ratios) % 2 == 1) else 0.5 * (ov_ratios[len(ov_ratios) // 2 - 1] + ov_ratios[len(ov_ratios) // 2])
                    for ym_b, val_b in bls_cuur.items():
                        if ym_b <= WINDOW_END_MONTH and ym_b not in bis_us and val_b > 0.0:
                            bis_us[ym_b] = val_b * r_mid
                    bis_cpi["US"] = bis_us
        pcps_all, a = _load_dbnomics_period_map(s4m / "dbnomics_imf_pcps_all.json", expected_series_code="M.W00.PALLFNF.IX", return_audit=True); _rec_audit(a)
        pcps_energy, a = _load_dbnomics_period_map(s4m / "dbnomics_imf_pcps_energy.json", expected_series_code="M.W00.PNRG.IX", return_audit=True); _rec_audit(a)
        pcps_metals, a = _load_dbnomics_period_map(s4m / "dbnomics_imf_pcps_metals.json", expected_series_code="M.W00.PMETA.IX", return_audit=True); _rec_audit(a)

        _, cbc_m2, a = load_cbc_taiwan_table(s4m / "cbc_EF15M01en.json", return_audit=True); _rec_audit(a)
        cbc_m2_key = "Monetary aggregates-M2 | Annual growth rate"
        if cbc_m2_key not in cbc_m2: schema_mismatches.append(f"cbc_EF15M01en.json:missing_col:{cbc_m2_key}")
        tw_m2_12m_map = cbc_m2.get(cbc_m2_key, {})

        _, cbc_res, a = load_cbc_taiwan_table(s4m / "cbc_EF01M01en.json", return_audit=True); _rec_audit(a)
        cbc_res_key = "Reserve money | End of period | Annual growth rate"
        if cbc_res_key not in cbc_res: schema_mismatches.append(f"cbc_EF01M01en.json:missing_col:{cbc_res_key}")
        tw_reserve_money_12m_map = cbc_res.get(cbc_res_key, {})

        _, cbc_fxdep, a = load_cbc_taiwan_table(s4m / "cbc_EF03M01en.json", return_audit=True); _rec_audit(a)
        cbc_fxdep_key = "Deposits of monetary institutions-Deposits held by enterprises & individuals-Foreign currency deposits | Annual growth rate"
        if cbc_fxdep_key not in cbc_fxdep: schema_mismatches.append(f"cbc_EF03M01en.json:missing_col:{cbc_fxdep_key}")
        tw_fx_deposits_12m_map = cbc_fxdep.get(cbc_fxdep_key, {})

        _, cbc_mm, a = load_cbc_taiwan_table(s4m / "cbc_EG41M01en.json", return_audit=True); _rec_audit(a)
        for cbc_k in ("Interbank call loans", "Commercial paper-Secondary market-31-90 days"):
            if cbc_k not in cbc_mm: schema_mismatches.append(f"cbc_EG41M01en.json:missing_col:{cbc_k}")
        tw_interbank = cbc_mm.get("Interbank call loans", {})
        tw_cp_31_90 = cbc_mm.get("Commercial paper-Secondary market-31-90 days", {})

        _, cbc_bd, a = load_cbc_taiwan_table(s4m / "cbc_EG43M01en.json", return_audit=True); _rec_audit(a)
        for cbc_k in ("Bond market-10-year gov't bond rates in secondary market", "Government bonds-5-year", "Corporate bonds-5-year"):
            if cbc_k not in cbc_bd: schema_mismatches.append(f"cbc_EG43M01en.json:missing_col:{cbc_k}")
        tw_10y_gov = cbc_bd.get("Bond market-10-year gov't bond rates in secondary market", {})
        tw_gov_5y = cbc_bd.get("Government bonds-5-year", {})
        tw_corp_5y = cbc_bd.get("Corporate bonds-5-year", {})

    # --- Stage 4 Option A Verified Public Academic Open Datasets ---
    epu_us = {}
    epu_global = {}
    gpr_dict = {}
    wg_dict = {"wg_baa_aaa_spread": {}, "wg_svar": {}, "wg_ntis": {}}
    shiller_cape = {}
    shiller_ecy = {}
    kf_us_5f = {}
    kf_us_mom = {}
    kf_apxjp_5f = {}

    if s4a and s4a.is_dir():
        epu_us, a = load_epu_monthly(
            s4a / "epu_us_monthly.xlsx",
            sheet_name="Main News Index",
            value_col="News_Based_Policy_Uncert_Index",
            return_audit=True,
        ); _rec_audit(a)
        epu_global, a = load_epu_monthly(
            s4a / "epu_global_monthly.xlsx",
            sheet_name="Sheet1",
            value_col="GEPU_current",
            return_audit=True,
        ); _rec_audit(a)
        gpr_dict, a = load_gpr_monthly(s4a / "gpr_caldara_iacoviello.xls", return_audit=True); _rec_audit(a)
        wg_dict, a = load_welch_goyal_monthly(s4a / "welch_goyal_data.xlsx", sheet_name="Monthly", return_audit=True); _rec_audit(a)
        shiller_cape, shiller_ecy, a = load_shiller_cape_monthly(s4a / "shiller_ie_data.xls", return_audit=True); _rec_audit(a)
        kf_us_5f, a = load_ken_french_monthly_zip(s4a / "ken_french_us_5f_csv.zip", return_audit=True); _rec_audit(a)
        kf_us_mom, a = load_ken_french_monthly_zip(s4a / "ken_french_us_mom_csv.zip", return_audit=True); _rec_audit(a)
        kf_apxjp_5f, a = load_ken_french_monthly_zip(s4a / "ken_french_apxjp_5f_csv.zip", return_audit=True); _rec_audit(a)

    gpr_iso2_key = {iso2: f"GPRC_{iso3}" for iso2, (iso3, _cur) in iso2_to_meta.items() if f"GPRC_{iso3}" in gpr_dict}
    apxjp_iso2 = frozenset({"TW", "HK", "KR", "AU", "SG", "CN"})

    us_cpi_base_2025 = annual_average_from_monthly(bis_cpi.get("US", {}), base_year)

    weo_max_year = int(WINDOW_END_MONTH[:4])
    imf_cpi_monthly = {}
    imf_cpi_base_2025 = {}
    imf_cpi_monthly_causal = {}
    imf_cpi_base_2025_causal = {}
    bis_cpi_base_2025 = {}
    fixed_2025_fx = {}
    fixed_2025_ppp = {}
    for iso2, (iso3, cur) in iso2_to_meta.items():
        capped_pcp = {yr: val for yr, val in imf_cpi_pct.get(iso3, {}).items() if yr <= weo_max_year}
        ann_idx = build_annual_cpi_index_from_pct_change(capped_pcp, base_year=base_year)
        mon_idx = expand_annual_index_to_monthly_log_linear(ann_idx, start_ym="1980-01", end_ym=WINDOW_END_MONTH, max_year=weo_max_year)
        mon_idx_cau = expand_annual_index_to_monthly_causal(ann_idx, start_ym="1980-01", end_ym=WINDOW_END_MONTH, max_year=weo_max_year)
        imf_cpi_monthly[iso2] = mon_idx
        imf_cpi_base_2025[iso2] = annual_average_from_monthly(mon_idx, base_year) if mon_idx else None
        imf_cpi_monthly_causal[iso2] = mon_idx_cau
        imf_cpi_base_2025_causal[iso2] = ann_idx.get(base_year) if mon_idx_cau else None
        bis_cpi_base_2025[iso2] = annual_average_from_monthly(bis_cpi.get(iso2, {}), base_year)
        fixed_2025_fx[iso2] = 1.0 if cur == "USD" else annual_average_from_monthly(bis_fx.get(iso2, {}), base_year)
        fixed_2025_ppp[iso2] = 1.0 if cur == "USD" else imf_ppp.get(iso3, {}).get(base_year)

    def _covering_quarterly(q_map, ym):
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
        oecd_ser = oecd_cli_by_iso2.get(iso2, {})
        imf_cpi_ser = imf_cpi_pct.get(iso3, {})
        imf_debt_ser = imf_debt.get(iso3, {})
        imf_gdp_ser = imf_gdp.get(iso3, {})
        imf_ca_ser = imf_ca.get(iso3, {})
        imf_lur_ser = imf_lur.get(iso3, {})
        imf_gdppc_ser = imf_gdppc.get(iso3, {})
        imf_pppppc_ser = imf_pppppc.get(iso3, {})
        imf_govrev_ser = imf_govrev.get(iso3, {})
        imf_govbal_ser = imf_govbal.get(iso3, {})
        imf_privdebt_ser = imf_privdebt.get(iso3, {})
        imf_hhdebt_ser = imf_hhdebt.get(iso3, {})
        imf_nfcdebt_ser = imf_nfcdebt.get(iso3, {})
        gpr_cty_ser = gpr_dict.get(gpr_iso2_key.get(iso2, ""), {})

        for ym in calendar_months:
            yr = int(ym[:4])
            prev12 = add_months(ym, -12)

            cpi_now = cpi_ser.get(ym)
            cpi_12m = _yoy_pct(cpi_ser, ym)

            pce_now = us_pce.get(ym) if iso2 == "US" else None
            pce_12m = _yoy_pct(us_pce, ym) if iso2 == "US" else None
            ip_now = us_ip.get(ym) if iso2 == "US" else None
            ip_12m = _yoy_pct(us_ip, ym) if iso2 == "US" else None
            m2_now = us_m2.get(ym) if iso2 == "US" else None
            m2_12m = _yoy_pct(us_m2, ym) if iso2 == "US" else None
            rdpi_now = us_rdpi.get(ym) if iso2 == "US" else None
            rdpi_12m = _yoy_pct(us_rdpi, ym) if iso2 == "US" else None

            y10 = us_10y.get(ym) if iso2 == "US" else None
            y3m = us_3m.get(ym) if iso2 == "US" else None
            y3m_disc = us_3m_disc.get(ym) if iso2 == "US" else None
            y2 = us_2y.get(ym) if iso2 == "US" else None
            yc = (y10 - y3m) if (y10 is not None and y3m is not None) else None
            yc_10_2 = (y10 - y2) if (y10 is not None and y2 is not None) else None

            cp_nf = us_cp_nf90.get(ym) if iso2 == "US" else None
            cp_f = us_cp_f90.get(ym) if iso2 == "US" else None
            pr_r = us_prime.get(ym) if iso2 == "US" else None
            # Subtract discount-basis 3M T-bill (RIFSGFSM03_N.M) from discount-basis CP (#6); keep prime spread on CMT y3m
            cp_nf_sp = (cp_nf - y3m_disc) if (cp_nf is not None and y3m_disc is not None) else None
            cp_f_sp = (cp_f - y3m_disc) if (cp_f is not None and y3m_disc is not None) else None
            pr_sp = (pr_r - y3m) if (pr_r is not None and y3m is not None) else None

            sloos_q = _covering_quarterly(us_sloos_q, ym) if iso2 == "US" else None
            chgdel_q = _covering_quarterly(us_chgdel_q, ym) if iso2 == "US" else None
            fdsr_q = _covering_quarterly(us_fed_dsr_q, ym) if iso2 == "US" else None
            fed_q_end = (sloos_q[1] if sloos_q else (chgdel_q[1] if chgdel_q else (fdsr_q[1] if fdsr_q else "")))

            g19_yoy = _yoy_pct(us_g19_lvl, ym) if iso2 == "US" else None
            h8_bk_12m = _yoy_pct(us_h8_bkcred, ym) if iso2 == "US" else None
            h8_ci_12m = _yoy_pct(us_h8_ci, ym) if iso2 == "US" else None
            fed_assets_12m = _yoy_pct(us_fed_assets_lvl, ym) if iso2 == "US" else None
            treas_dfct_v = treasury_mts_deficit_12m.get(ym) if iso2 == "US" else None
            payrolls_12m = _yoy_pct(us_payrolls, ym) if iso2 == "US" else None
            core_cpi_12m = _yoy_pct(us_core_cpi, ym) if iso2 == "US" else None

            # Taiwan CBC rates & spreads (TW only)
            tw_m2_v = tw_m2_12m_map.get(ym) if iso2 == "TW" else None
            tw_res_m_v = tw_reserve_money_12m_map.get(ym) if iso2 == "TW" else None
            tw_fx_dep_v = tw_fx_deposits_12m_map.get(ym) if iso2 == "TW" else None
            tw_ib_v = tw_interbank.get(ym) if iso2 == "TW" else None
            tw_cp_v = tw_cp_31_90.get(ym) if iso2 == "TW" else None
            tw_10y_v = tw_10y_gov.get(ym) if iso2 == "TW" else None
            tw_5g_v = tw_gov_5y.get(ym) if iso2 == "TW" else None
            tw_5c_v = tw_corp_5y.get(ym) if iso2 == "TW" else None
            tw_yc_v = (tw_10y_v - tw_ib_v) if (tw_10y_v is not None and tw_ib_v is not None) else None
            tw_cp_sp = (tw_cp_v - tw_ib_v) if (tw_cp_v is not None and tw_ib_v is not None) else None
            tw_corp5_sp = (tw_5c_v - tw_5g_v) if (tw_5c_v is not None and tw_5g_v is not None) else None

            # Unified cross-market home-economy measures (no pre-1981-09 Fed Funds basis splice onto US CMT, #7)
            ea_10y_v = ea_10y.get(ym) if iso2 == "XM" else None
            if iso2 == "US":
                home_short = y3m
                home_10y = y10
                home_cred = cp_nf_sp
                home_m2 = m2_12m
                home_cb_bs_12m = fed_assets_12m
            elif iso2 == "TW":
                home_short = tw_ib_v
                home_10y = tw_10y_v
                home_cred = tw_cp_sp
                home_m2 = tw_m2_v
                home_cb_bs_12m = tw_res_m_v
            else:
                home_short = cb_ser.get(ym)
                home_10y = ea_10y_v
                home_cred = None
                home_m2 = None
                home_cb_bs_12m = None
            home_yc = (home_10y - home_short) if (home_10y is not None and home_short is not None) else None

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
            has_any_imf = any(
                yr in s for s in (
                    imf_cpi_ser, imf_debt_ser, imf_gdp_ser, imf_ca_ser, imf_lur_ser,
                    imf_gdppc_ser, imf_pppppc_ser, imf_govrev_ser, imf_govbal_ser,
                    imf_privdebt_ser, imf_hhdebt_ser, imf_nfcdebt_ser,
                )
            )
            imf_end = f"{yr:04d}-12" if has_any_imf else ""

            gdppc_now = imf_gdppc_ser.get(yr)
            gdppc_prev = imf_gdppc_ser.get(yr - 1)
            gdppc_yoy = ((gdppc_now / gdppc_prev - 1.0) * 100.0) if (gdppc_now is not None and gdppc_prev is not None and gdppc_prev > 0.0) else None

            gpr_glob = gpr_dict.get("GPRH", {}).get(ym)
            if gpr_glob is None:
                gpr_glob = gpr_dict.get("GPR", {}).get(ym)

            if iso2 == "US":
                kf_row = kf_us_5f.get(ym, {})
            elif iso2 in apxjp_iso2:
                kf_row = kf_apxjp_5f.get(ym, {})
            else:
                kf_row = {}
            kf_mom_v = kf_us_mom.get(ym, {}).get("Mom")

            defl_info = compute_tiered_real_2025_usd(
                1.0,
                currency=cur,
                month=ym,
                target_quantity_class="tradable_financial_level",
                local_cpi_monthly=cpi_now,
                local_cpi_base_2025=bis_cpi_base_2025.get(iso2),
                imf_cpi_monthly_interp=imf_cpi_monthly_causal[iso2].get(ym),
                imf_cpi_base_2025=imf_cpi_base_2025_causal.get(iso2),
                fixed_2025_fx_per_usd=fixed_2025_fx.get(iso2),
                fixed_2025_ppp_per_usd=fixed_2025_ppp.get(iso2),
                period_fx_per_usd=fx_ser.get(ym),
                us_deflator_monthly=bis_cpi.get("US", {}).get(ym),
                us_deflator_base_2025=us_cpi_base_2025,
                us_imf_cpi_monthly_interp=imf_cpi_monthly_causal.get("US", {}).get(ym),
                us_imf_cpi_base_2025=imf_cpi_base_2025_causal.get("US"),
                imf_method_suffix="causal",
            )
            if cur == "USD" and bis_cpi.get("US", {}).get(ym) and us_cpi_base_2025:
                defl_factor = us_cpi_base_2025 / bis_cpi["US"][ym]
            elif cpi_now and bis_cpi_base_2025.get(iso2):
                defl_factor = bis_cpi_base_2025[iso2] / cpi_now
            elif imf_cpi_monthly_causal[iso2].get(ym) and imf_cpi_base_2025_causal.get(iso2):
                defl_factor = imf_cpi_base_2025_causal[iso2] / imf_cpi_monthly_causal[iso2][ym]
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
                "ea_10y_yield": _fmt_float(ea_10y_v, 4),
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
                # --- Stage 4 Option A Columns ---
                "us_2y_cmt_yield": _fmt_float(y2, 4),
                "us_yield_curve_10y_2y": _fmt_float(yc_10_2, 4),
                "us_cp_3m_nonfin_spread": _fmt_float(cp_nf_sp, 4),
                "us_cp_3m_fin_spread": _fmt_float(cp_f_sp, 4),
                "us_prime_tbill_spread": _fmt_float(pr_sp, 4),
                "us_caputl_pct": _fmt_float(us_caputl.get(ym) if iso2 == "US" else None, 4),
                "us_sloos_ci_tightening": _fmt_float(sloos_q[2] if sloos_q else None, 4),
                "us_chgdel_all_loans_pct": _fmt_float(chgdel_q[2] if chgdel_q else None, 4),
                "us_fed_dsr_pct": _fmt_float(fdsr_q[2] if fdsr_q else None, 4),
                "us_fed_q_period_end": fed_q_end,
                "us_g19_cons_cred_yoy": _fmt_float(g19_yoy, 4),
                "us_h8_bank_credit_12m_pct": _fmt_float(h8_bk_12m, 4),
                "us_h8_ci_loans_12m_pct": _fmt_float(h8_ci_12m, 4),
                "us_tips_10y_real_yield": _fmt_float(us_tips10.get(ym) if iso2 == "US" else None, 4),
                "us_breakeven_10y_infl": _fmt_float(us_bkeven10.get(ym) if iso2 == "US" else None, 4),
                "us_payrolls_12m_pct": _fmt_float(payrolls_12m, 4),
                "us_core_cpi_12m_pct": _fmt_float(core_cpi_12m, 4),
                "treasury_avg_ir_notes": _fmt_float(treasury_avg_ir.get(ym) if iso2 == "US" else None, 4),
                "tw_m2_12m_pct": _fmt_float(tw_m2_v, 4),
                "tw_interbank_call_rate": _fmt_float(tw_ib_v, 4),
                "tw_10y_gov_yield": _fmt_float(tw_10y_v, 4),
                "tw_yield_curve_10y_short": _fmt_float(tw_yc_v, 4),
                "tw_cp_interbank_spread": _fmt_float(tw_cp_sp, 4),
                "tw_corp5y_gov5y_spread": _fmt_float(tw_corp5_sp, 4),
                "home_short_rate": _fmt_float(home_short, 4),
                "home_10y_yield": _fmt_float(home_10y, 4),
                "home_yield_curve": _fmt_float(home_yc, 4),
                "home_credit_spread": _fmt_float(home_cred, 4),
                "home_m2_12m_pct": _fmt_float(home_m2, 4),
                "oecd_cli_index": _fmt_float(oecd_ser.get(ym), 4),
                "ecb_ciss_monthly": _fmt_float(ecb_ciss.get(ym), 6),
                "imf_unemp_rate": _fmt_float(imf_lur_ser.get(yr), 4),
                "imf_gdp_per_capita_usd": _fmt_float(gdppc_now, 2),
                "imf_gdp_per_capita_yoy_pct": _fmt_float(gdppc_yoy, 4),
                "imf_gdp_per_capita_ppp": _fmt_float(imf_pppppc_ser.get(yr), 2),
                "imf_gov_revenue_gdp": _fmt_float(imf_govrev_ser.get(yr), 4),
                "imf_gov_balance_gdp": _fmt_float(imf_govbal_ser.get(yr), 4),
                "imf_priv_debt_gdp": _fmt_float(imf_privdebt_ser.get(yr), 4),
                "imf_hh_debt_gdp": _fmt_float(imf_hhdebt_ser.get(yr), 4),
                "imf_nfc_debt_gdp": _fmt_float(imf_nfcdebt_ser.get(yr), 4),
                "imf_pcps_all_12m_pct": _fmt_float(_yoy_pct(pcps_all, ym), 4),
                "imf_pcps_energy_12m_pct": _fmt_float(_yoy_pct(pcps_energy, ym), 4),
                "imf_pcps_metals_12m_pct": _fmt_float(_yoy_pct(pcps_metals, ym), 4),
                "epu_us_index": _fmt_float(epu_us.get(ym), 4),
                "epu_global_index": _fmt_float(epu_global.get(ym), 4),
                "gpr_global_index": _fmt_float(gpr_glob, 4),
                "gpr_home_country_index": _fmt_float(gpr_cty_ser.get(ym), 4),
                "wg_baa_aaa_spread": _fmt_float(wg_dict["wg_baa_aaa_spread"].get(ym), 4),
                "wg_svar": _fmt_float(wg_dict["wg_svar"].get(ym), 6),
                "wg_ntis": _fmt_float(wg_dict["wg_ntis"].get(ym), 6),
                "shiller_cape": _fmt_float(shiller_cape.get(ym), 4),
                "shiller_excess_cape_yield": _fmt_float(shiller_ecy.get(ym), 6),
                "kf_home_mkt_rf": _fmt_float(kf_row.get("Mkt-RF"), 4),
                "kf_home_smb": _fmt_float(kf_row.get("SMB"), 4),
                "kf_home_hml": _fmt_float(kf_row.get("HML"), 4),
                "kf_home_rmw": _fmt_float(kf_row.get("RMW"), 4),
                "kf_home_cma": _fmt_float(kf_row.get("CMA"), 4),
                "kf_us_mom": _fmt_float(kf_mom_v, 4),
                "us_fed_assets_12m_pct": _fmt_float(fed_assets_12m, 4),
                "tw_reserve_money_12m_pct": _fmt_float(tw_res_m_v, 4),
                "home_cb_balance_sheet_12m_pct": _fmt_float(home_cb_bs_12m, 4),
                "tw_fx_deposits_12m_pct": _fmt_float(tw_fx_dep_v, 4),
                "us_treasury_deficit_outlay_pct": _fmt_float(treas_dfct_v, 4),
            }
            panel_rows.append(rec)
            macro_lookup[(iso2, ym)] = rec

    return panel_rows, macro_lookup, {
        "bis_cpi_by_iso2": bis_cpi,
        "bis_cpi_base_2025": bis_cpi_base_2025,
        "imf_cpi_monthly": imf_cpi_monthly,
        "imf_cpi_base_2025": imf_cpi_base_2025,
        "imf_cpi_monthly_causal": imf_cpi_monthly_causal,
        "imf_cpi_base_2025_causal": imf_cpi_base_2025_causal,
        "bis_fx_by_iso2": bis_fx,
        "fixed_2025_fx": fixed_2025_fx,
        "fixed_2025_ppp": fixed_2025_ppp,
        "us_cpi_base_2025": us_cpi_base_2025,
        "parser_schema_audit": {
            "macro_schema_mismatch_count": len(schema_mismatches),
            "macro_schema_mismatches": sorted(set(schema_mismatches)),
            "bls_direct_vs_dbnomics_overlap": bls_overlap_audit,
        },
    }


def _select_macro_row_option_b(macro_lookup, iso2, buy_month):
    """Selects Option B macro values whose validity period ends strictly <= `buy_month` (monthly at `buy_month`, quarterly from latest populated completed quarter <= `buy_month` within 4 quarters so lagging Q2/Q3 releases are never wiped out by a newer quarter-end (#4), annual at latest completed year <= `buy_month`, and causal Tier 2 deflation flag). Pure function."""
    m_row = macro_lookup.get((iso2, buy_month))
    if not m_row:
        return None, ""
    out = dict(m_row)
    yr, mo = int(buy_month[:4]), int(buy_month[5:7])
    last_q_end_m = (mo // 3) * 3
    if last_q_end_m == 0:
        q_end_ym = f"{yr - 1:04d}-12"
    else:
        q_end_ym = f"{yr:04d}-{last_q_end_m:02d}"

    def _latest_q_row(val_col, end_col, max_q_back=4):
        for k in range(max_q_back):
            cand_ym = add_months(q_end_ym, -3 * k)
            r_cand = macro_lookup.get((iso2, cand_ym))
            if r_cand and str(r_cand.get(val_col) or "") != "" and r_cand.get(end_col) and r_cand[end_col] <= buy_month:
                return r_cand
        return None

    # BIS credit/DSR columns independently resolve latest populated quarter <= buy_month
    credit_ends = []
    for col in ("bis_credit_priv_gdp_adj_a", "bis_credit_gap_adj_a", "bis_dsr_priv"):
        r_c = _latest_q_row(col, "bis_credit_period_end")
        if r_c:
            out[col] = r_c[col]
            credit_ends.append(r_c["bis_credit_period_end"])
        else:
            out[col] = ""
    out["bis_credit_period_end"] = max(credit_ends) if credit_ends else ""

    r_spp = _latest_q_row("bis_spp_yoy_pct", "bis_spp_period_end")
    if r_spp:
        out["bis_spp_yoy_pct"] = r_spp["bis_spp_yoy_pct"]
        out["bis_spp_period_end"] = r_spp["bis_spp_period_end"]
    else:
        out["bis_spp_yoy_pct"] = ""
        out["bis_spp_period_end"] = ""

    corp_ends = []
    for col in ("us_corp_profits_bn", "us_corp_profits_12m_pct"):
        r_cp = _latest_q_row(col, "us_corp_profits_period_end")
        if r_cp:
            out[col] = r_cp[col]
            corp_ends.append(r_cp["us_corp_profits_period_end"])
        else:
            out[col] = ""
    out["us_corp_profits_period_end"] = max(corp_ends) if corp_ends else ""

    # Fed quarterly series checked individually so 2026-06 us_fed_dsr_pct survives alongside 2026-09 SLOOS/CHGDEL (#4)
    fed_ends = []
    for col in ("us_sloos_ci_tightening", "us_chgdel_all_loans_pct", "us_fed_dsr_pct"):
        r_fd = _latest_q_row(col, "us_fed_q_period_end")
        if r_fd:
            out[col] = r_fd[col]
            fed_ends.append(r_fd["us_fed_q_period_end"])
        else:
            out[col] = ""
    out["us_fed_q_period_end"] = max(fed_ends) if fed_ends else ""

    # Annual IMF series: independent per-column completed-year lookback (strictly <= buy_month) so lagging GDD debt series are not wiped out by newer WEO years
    base_ann_yr = yr if mo == 12 else (yr - 1)
    imf_val_cols = (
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
        "imf_priv_debt_gdp",
        "imf_hh_debt_gdp",
        "imf_nfc_debt_gdp",
    )

    def _latest_ann_row(val_col, max_yr_back=4):
        for k in range(max_yr_back):
            cand_ym = f"{base_ann_yr - k:04d}-12"
            r_cand = macro_lookup.get((iso2, cand_ym))
            if (
                r_cand
                and str(r_cand.get(val_col) or "") != ""
                and r_cand.get("imf_annual_period_end")
                and r_cand["imf_annual_period_end"] <= buy_month
            ):
                return r_cand
        return None

    ann_ends = []
    for col in imf_val_cols:
        r_a = _latest_ann_row(col)
        if r_a:
            out[col] = r_a[col]
            ann_ends.append(r_a["imf_annual_period_end"])
        else:
            out[col] = ""
    out["imf_annual_period_end"] = max(ann_ends) if ann_ends else ""
    r_icpi = _latest_ann_row("imf_cpi_annual_pct")
    out["imf_cpi_period_end"] = r_icpi["imf_cpi_period_end"] if (r_icpi and r_icpi.get("imf_cpi_period_end") and r_icpi["imf_cpi_period_end"] <= buy_month) else ""

    if out.get("deflation_tier") == "tier2_imf_cpi_interp" and "_loglin" in str(out.get("deflation_method_flag") or ""):
        out["deflation_method_flag"] = str(out["deflation_method_flag"]).replace("_loglin", "_causal")

    return out, buy_month


def _select_latest_fundamental(fund_rows_sorted, target_month, *, mode, max_stale_months=18):
    """Selects fundamental record for `target_month`:
      - mode='tier1_covering': latest interval covering `target_month` (period_start[:7] <= target_month <= period_end[:7]), falling back to latest ended <= target_month within `max_stale_months`.
      - mode='tier2_option_b': strictly latest causally filed interval with `period_end[:7] <= target_month` (within `max_stale_months` staleness window) AND `filed_date <= target_month-31` (D1-A zero filing-lag look-ahead).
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
            # Prefer flow-bearing covering interval (quarterly before annual, never letting instant-only comparative BS/DEI beat a full statement), then earliest covering end
            covering.sort(key=lambda f: (f.get("flow_duration_basis") == "none_instant", f["form"] in SEC_ANNUAL_FORMS, f["period_end"], str(f.get("filed_date") or "")), reverse=False)
            return covering[0]
    month_cap = f"{target_month}-31"
    eligible = [
        f for f in fund_rows_sorted
        if f["period_end_month"] <= target_month
        and add_months(f["period_end_month"], int(max_stale_months)) >= target_month
        and (
            mode != "tier2_option_b"
            or (len(str(f.get("filed_date") or "")) >= 10 and str(f["filed_date"]) <= month_cap)
        )
    ]
    if not eligible:
        return None
    eligible.sort(key=lambda f: (f["period_end"], f.get("flow_duration_basis") != "none_instant", f["form"] in SEC_ANNUAL_FORMS, str(f.get("filed_date") or "")))
    return eligible[-1]


def _is_core_statement_row(f):
    """Returns True if an SEC fundamental row represents a core BS/IS/CF statement rather than a DEI cover-page or standalone footnote row. Pure function."""
    rk = f.get("record_kind")
    if rk:
        return rk == "core_statement"
    return bool(f.get("assets")) or sum(1 for col in SEC_CORE_STATEMENT_COLS if f.get(col)) >= 2


def _has_any_core_concept(f):
    """Returns True if an SEC fundamental row contains at least one core BS/IS/CF concept. Pure function."""
    return any(f.get(col) for col in SEC_CORE_STATEMENT_COLS)


def _select_latest_statement_fundamental(fund_rows_sorted, target_month, *, mode):
    """Selects latest SEC BS/IS/CF statement row (never overshadowed by DEI cover-page shares, EntityPublicFloat, or footnote-only buckets). Falls back to single-core fragments only when no multi-core statement exists inside the 18m window. Pure function."""
    rows = fund_rows_sorted or []
    core = [f for f in rows if _is_core_statement_row(f)]
    pick = _select_latest_fundamental(core, target_month, mode=mode)
    if pick is not None:
        return pick
    frag = [f for f in rows if _has_any_core_concept(f)]
    return _select_latest_fundamental(frag, target_month, mode=mode)


def _select_latest_annual_fundamental(fund_rows_sorted, target_month, *, mode):
    """Selects latest full-year (`10-K`/`20-F`/`40-F`, strictly 12-month annual basis) SEC IS/CF/EPS statement record for 12-month flow yields (never shadowed by short-period `10-KT` transitions, cover-page shares, Q2 EntityPublicFloat, or BS-only equity rollforwards). Pure function."""
    ann_only = [
        f for f in (fund_rows_sorted or [])
        if f.get("form") in SEC_ANNUAL_FORMS and f.get("flow_duration_basis", "12m_annual") in ("", "12m_annual") and any(f.get(c) for c in SEC_ANNUAL_FLOW_COLS)
    ]
    return _select_latest_fundamental(ann_only, target_month, mode=mode)


def _share_filed_date(f):
    """Returns true point-in-time `shares_filed_date` (falling back to statement `filed_date` only when absent). Pure function."""
    return str(f.get("shares_filed_date") or f.get("filed_date") or "").strip()


def _select_latest_shares_fundamental(fund_rows_sorted, target_month, *, mode):
    """Selects latest causally available share-count observation (cover-page DEI or BS/wavg shares), strictly enforcing `shares_filed_date <= target_month-31` under Option B (`D1-A`, zero non-PIT fallback), while preserving `sec_xbrl_shares_scale_anomaly` fail-closed flags (`DEF-21`). Pure function."""
    sh_rows = [
        f for f in (fund_rows_sorted or [])
        if f.get("shares_outstanding") or ("sec_xbrl_shares_scale_anomaly" in str(f.get("incalculable_reason") or ""))
    ]
    if mode == "tier2_option_b":
        month_cap = f"{target_month}-31"
        pit_sh = [
            f for f in sh_rows
            if len(_share_filed_date(f)) >= 10
            and _share_filed_date(f) <= month_cap
            and f["period_end_month"] <= target_month
            and add_months(f["period_end_month"], 18) >= target_month
        ]
        if not pit_sh:
            return None
        pit_sh.sort(
            key=lambda f: (
                f["period_end"],
                "sec_xbrl_shares_scale_anomaly" not in str(f.get("incalculable_reason") or ""),
                f.get("flow_duration_basis") != "none_instant",
                f.get("form") in SEC_ANNUAL_FORMS,
                _share_filed_date(f),
            )
        )
        return pit_sh[-1]
    return _select_latest_fundamental(sh_rows, target_month, mode=mode)


def _select_latest_public_float_fundamental(fund_rows_sorted, target_month, *, mode):
    """Selects latest annual (`10-K`/`20-F`/`40-F`) `EntityPublicFloat` observation within a 24m Q2-measurement staleness window (Item 10(f) measures float at Q2-end ~8-9m before 10-K filing; still strictly requires `filed_date <= target_month-31` under D1-A). Pure function."""
    pf_rows = [
        f for f in (fund_rows_sorted or [])
        if f.get("form") in SEC_ANNUAL_FORMS and f.get("public_float")
    ]
    return _select_latest_fundamental(pf_rows, target_month, mode=mode, max_stale_months=24)


def _select_latest_expected_vol_fundamental(fund_rows_sorted, target_month, *, mode):
    """Selects latest `expected_vol` (ASC 718 option-pricing assumption) observation within the 18m staleness window. Pure function."""
    ev_rows = [f for f in (fund_rows_sorted or []) if f.get("expected_vol")]
    return _select_latest_fundamental(ev_rows, target_month, mode=mode)


def _deflate_local_amount_2025_usd(amount, *, currency, home_iso2, month, defl_ctx, causal_deflation=False):
    """Deflates a positive or non-negative monetary amount to constant 2025 USD (`tradable_financial_level`) using the G1-21 3-tier helper anchored by the amount's own currency area (`cur_iso2`). When `causal_deflation=True`, Tier 2 IMF fallback uses strictly causal Option-B expansion without Y+1 or post-2026 forecast leakage. Pure function."""
    if amount is None:
        return None, "", "", ""
    cur_iso2 = CURRENCY_AREA_MAP.get(currency, (home_iso2, ""))[0] if currency else home_iso2
    imf_map_key = "imf_cpi_monthly_causal" if (causal_deflation and "imf_cpi_monthly_causal" in defl_ctx) else "imf_cpi_monthly"
    imf_base_key = "imf_cpi_base_2025_causal" if (causal_deflation and "imf_cpi_base_2025_causal" in defl_ctx) else "imf_cpi_base_2025"
    dm = compute_tiered_real_2025_usd(
        amount,
        currency=currency,
        month=month,
        target_quantity_class="tradable_financial_level",
        local_cpi_monthly=defl_ctx["bis_cpi_by_iso2"].get(cur_iso2, {}).get(month),
        local_cpi_base_2025=defl_ctx["bis_cpi_base_2025"].get(cur_iso2),
        imf_cpi_monthly_interp=defl_ctx[imf_map_key].get(cur_iso2, {}).get(month),
        imf_cpi_base_2025=defl_ctx[imf_base_key].get(cur_iso2),
        fixed_2025_fx_per_usd=defl_ctx["fixed_2025_fx"].get(cur_iso2),
        fixed_2025_ppp_per_usd=defl_ctx["fixed_2025_ppp"].get(cur_iso2),
        period_fx_per_usd=defl_ctx["bis_fx_by_iso2"].get(cur_iso2, {}).get(month),
        us_deflator_monthly=defl_ctx["bis_cpi_by_iso2"].get("US", {}).get(month),
        us_deflator_base_2025=defl_ctx["us_cpi_base_2025"],
        us_imf_cpi_monthly_interp=defl_ctx[imf_map_key].get("US", {}).get(month),
        us_imf_cpi_base_2025=defl_ctx[imf_base_key].get("US"),
        imf_method_suffix=("causal" if causal_deflation else "loglin"),
    )
    if dm["status_flag"] == "ok":
        return dm["value_2025_usd"], dm["deflation_tier"], dm["deflation_method_flag"], ""
    return None, dm["deflation_tier"], dm["deflation_method_flag"], dm["deflation_method_flag"]


def _count_trailing_12m_8k(form_8k_months, target_month):
    """Counts Form 8-K filings with filing month in `[target_month - 11m, target_month]` (strictly <= target_month). Pure function."""
    if not form_8k_months:
        return None
    start_ym = add_months(target_month, -11)
    return sum(1 for m in form_8k_months if start_ym <= m <= target_month)


def _select_twt49u_bvps_eps(bvps_eps_list, target_month):
    """Selects latest TWT49U `(eff_ym, bvps, eps)` strictly `eff_ym <= target_month` within 18 months staleness window. Pure function."""
    if not bvps_eps_list:
        return None, None
    cutoff_old = add_months(target_month, -18)
    best_bv = None
    best_eps = None
    for eff_ym, bv, ep in bvps_eps_list:
        if eff_ym > target_month:
            break
        if eff_ym >= cutoff_old:
            if bv is not None:
                best_bv = bv
            if ep is not None:
                best_eps = ep
    return best_bv, best_eps


def _convert_stmt_amount_to_price_currency(val, stmt_cur, price_cur, period_end_ym, month, defl_ctx, *, is_flow):
    """Converts a monetary SEC statement amount from `stmt_cur` into `price_cur` via BIS monthly FX (period-end for stocks; 12-month average ending at `period_end_ym` for flows). Fails closed when FX unavailable. Pure function."""
    if val is None:
        return None, False, ""
    sc = str(stmt_cur or "").strip().upper()
    pc = str(price_cur or "").strip().upper()
    if not sc or sc == pc:
        return float(val), False, ""

    def _fx_per_usd(cur_code):
        if cur_code == "USD":
            return 1.0
        entry = CURRENCY_AREA_MAP.get(cur_code)
        if not entry:
            return None
        fx_ser = defl_ctx.get("bis_fx_by_iso2", {}).get(entry[0], {})
        ref_ym = period_end_ym if (period_end_ym and len(period_end_ym) >= 7) else month
        if not is_flow:
            rate = fx_ser.get(ref_ym) or fx_ser.get(month)
            return float(rate) if (rate and rate > 0.0) else None
        for anchor_ym in (ref_ym, month):
            if not anchor_ym or len(anchor_ym) < 7:
                continue
            vals_12 = [fx_ser[add_months(anchor_ym, -k)] for k in range(12) if add_months(anchor_ym, -k) in fx_ser and fx_ser[add_months(anchor_ym, -k)] > 0.0]
            if len(vals_12) >= 6:
                return math.fsum(vals_12) / len(vals_12)
        return None

    sc_fx = _fx_per_usd(sc)
    pc_fx = _fx_per_usd(pc)
    if sc_fx is None or sc_fx <= 0.0 or pc_fx is None or pc_fx <= 0.0:
        return None, False, "missing_stmt_fx_rate"
    return float(val) * (pc_fx / sc_fx), True, ""


def _causal_split_adjusted_shares_at_month(sh_row, month, fund_rows_sorted, us_split_events):
    """Normalizes a US `sh_row` strictly onto `month`'s exact split basis (`<= month-end`, zero post-month split info): adjusts forward for splits `(period_end, month-end]` not already restated at `shares_filed_date`, and strips (`/= sf`) retroactive post-split restatements when `month_cap < eff <= max(end_dt, shares_filed_date)`. Pure function."""
    if sh_row is None:
        return None, False
    sh = _parse_float_clean(sh_row.get("shares_outstanding"))
    if sh is None or sh <= 0.0:
        return sh, False
    end_dt = str(sh_row.get("period_end") or "").strip()
    filed_dt = _share_filed_date(sh_row)
    rk = str(sh_row.get("record_kind") or "")
    month_cap = f"{month}-31"
    if len(end_dt) < 10 or not us_split_events:
        return sh, False

    splits = sorted(
        (eff, sf) for eff, sf in us_split_events
        if len(str(eff or "")) >= 10 and sf is not None and sf > 0.0
    )
    valid_hist = fund_rows_sorted or ()

    def _is_restated_for_split(s_d, s_f):
        prev_cands = [
            fr for fr in valid_hist
            if str(fr.get("period_end") or "") < s_d
            and len(_share_filed_date(fr)) >= 10
            and _share_filed_date(fr) < s_d
            and (_parse_float_clean(fr.get("shares_outstanding")) or 0.0) > 0.0
        ]
        if prev_cands:
            prev_row = max(prev_cands, key=lambda r: (r["period_end"], r.get("form", ""), _share_filed_date(r)))
            prev_sh = _parse_float_clean(prev_row.get("shares_outstanding"))
            prev_end = str(prev_row.get("period_end") or "")
            prev_fdt = _share_filed_date(prev_row)
            if prev_sh and prev_sh > 0.0:
                p_mult = 1.0
                for d0, f0 in splits:
                    if prev_end < d0 < s_d and (not prev_fdt or prev_fdt < d0):
                        p_mult *= f0
                pre_ref = prev_sh * p_mult
                if pre_ref > 0.0 and abs(math.log(s_f)) >= 0.02:
                    err_restated = abs(math.log(sh / (pre_ref * s_f)))
                    err_unadj = abs(math.log(sh / pre_ref))
                    return err_restated < err_unadj
        return rk != "dei_shares_cover"

    mult = 1.0
    adjusted = False
    for s_d, s_f in splits:
        if end_dt < s_d <= month_cap:
            if (len(filed_dt) >= 10 and filed_dt < s_d) or (not _is_restated_for_split(s_d, s_f)):
                mult *= s_f
                adjusted = True
        elif month_cap < s_d <= end_dt:
            # Covering interval ends at or after split date, so reported period-end shares are already post-split -> un-adjust to month_cap
            mult /= s_f
            adjusted = True
        elif len(filed_dt) >= 10 and max(month_cap, end_dt) < s_d <= filed_dt:
            # Fallback/covering filing was filed AFTER a split that occurred strictly after month_cap -> reverse retroactive post-split restatement
            if _is_restated_for_split(s_d, s_f):
                mult /= s_f
                adjusted = True

    return sh * mult, adjusted


_UNSET = object()


def _compute_firm_metrics_at_month(
    *,
    jx,
    currency,
    home_iso2,
    month,
    er,
    f_row,
    f_ann,
    defl_ctx,
    bwibbu_rec=None,
    twt_bvps_eps_list=None,
    ttm_div_yield=None,
    share_issuance_12m_adj=None,
    sic_code="",
    form_8k_months=None,
    f_shares=_UNSET,
    f_pub_float=_UNSET,
    f_exp_vol=None,
    shares_at_month_override=None,
    causal_deflation=False,
    is_adr=False,
    adr_ratio_r=None,
):
    """Computes unified cross-market firm valuation, size, liquidity, and quality metrics at `month` cleanly across independent statement (`f_row`), annual flow (`f_ann`), share count (`f_shares`), public float (`f_pub_float`), and expected volatility (`f_exp_vol`) tracks for both Tier 1 and Tier 2 Option B. Uses strict F-6 ADR market-cap validation via `compute_adr_market_cap`, whole-entity split-invariant earnings/FCF yields with BIS FX conversion, strict per-concept currencies, 12m-consistent flow margins (`#10a`), period-end deflation for public float (`#8`), and strictly BWIBBU_d-only TW valuations (zero TWT49U BVPS/EPS fallback). Pure function."""
    raw_mcap = None
    real_mcap_2025 = None
    mcap_tier = ""
    mcap_flag = ""
    mcap_reasons = []
    b2m = None
    earnings_yield = None
    fcf_yield = None
    buyback_yield = None
    tot_sh_yield = None
    twse_dy_pct = None
    monthly_turn = er.get("monthly_turnover_pct")
    real_dvol_2025 = None
    real_pub_float_2025 = None
    exp_vol = None

    def _add_mcap_reason(tok):
        if tok and tok not in mcap_reasons:
            mcap_reasons.append(tok)

    sh_row = f_row if f_shares is _UNSET else f_shares
    pf_row = f_ann if f_pub_float is _UNSET else f_pub_float

    if er.get("trade_value_local") is not None and er["trade_value_local"] >= 0.0:
        real_dvol_2025, _, _, _ = _deflate_local_amount_2025_usd(
            er["trade_value_local"],
            currency=currency,
            home_iso2=home_iso2,
            month=month,
            defl_ctx=defl_ctx,
            causal_deflation=causal_deflation,
        )

    if jx == "US":
        sh_raw = _parse_float_clean(sh_row["shares_outstanding"]) if sh_row else None
        sh = (
            shares_at_month_override
            if (sh_raw is not None and shares_at_month_override is not None)
            else sh_raw
        )
        if sh_row and sh is not None:
            if sh > 0.0:
                if is_adr:
                    adr_res = compute_adr_market_cap(er["raw_close"], adr_ratio_r, sh)
                    if adr_res["status_flag"] != "ok" or not math.isfinite(adr_res["market_cap"]):
                        _add_mcap_reason(adr_res["incalculable_reason"] or "missing_adr_ratio")
                    else:
                        raw_mcap = adr_res["market_cap"]
                else:
                    raw_mcap = er["raw_close"] * sh
                if raw_mcap is not None and raw_mcap > 0.0:
                    real_mcap_2025, mcap_tier, mcap_flag, defl_reason = _deflate_local_amount_2025_usd(
                        raw_mcap,
                        currency=currency,
                        home_iso2=home_iso2,
                        month=month,
                        defl_ctx=defl_ctx,
                        causal_deflation=causal_deflation,
                    )
                    if defl_reason:
                        _add_mcap_reason(defl_reason)
                    if monthly_turn is None and (not is_adr) and er.get("volume") is not None and er["volume"] >= 0.0:
                        monthly_turn = 100.0 * er["volume"] / sh
                if f_row and f_row.get("equity") and raw_mcap and raw_mcap > 0.0:
                    eq_conv, _, fx_err = _convert_stmt_amount_to_price_currency(
                        float(f_row["equity"]),
                        f_row.get("currency") or currency,
                        currency,
                        f_row.get("period_end_month") or "",
                        month,
                        defl_ctx,
                        is_flow=False,
                    )
                    if fx_err:
                        _add_mcap_reason(fx_err)
                    elif eq_conv is not None and eq_conv > 0.0:
                        b2m = eq_conv / raw_mcap
                    elif eq_conv is not None and eq_conv <= 0.0:
                        _add_mcap_reason("negative_book_equity")
            else:
                _add_mcap_reason("zero_shares_outstanding")
        elif sh_row:
            if "sec_xbrl_shares_scale_anomaly" in str(sh_row.get("incalculable_reason") or ""):
                _add_mcap_reason("sec_xbrl_shares_scale_anomaly")
            else:
                _add_mcap_reason("missing_share_class_count")

        # Whole-entity split-invariant 12m earnings & cash-flow yields (never per-share EPS/P!)
        if raw_mcap and raw_mcap > 0.0:
            ni_src_val = _parse_float_clean(f_row.get("net_income_12m")) if f_row else None
            ni_src_row = f_row
            if ni_src_val is None and f_ann:
                ni_src_val = _parse_float_clean(f_ann.get("net_income"))
                ni_src_row = f_ann
            if ni_src_val is not None and ni_src_row:
                ni_conv, _, fx_err = _convert_stmt_amount_to_price_currency(
                    ni_src_val,
                    ni_src_row.get("currency") or currency,
                    currency,
                    ni_src_row.get("period_end_month") or "",
                    month,
                    defl_ctx,
                    is_flow=True,
                )
                if fx_err:
                    _add_mcap_reason(fx_err)
                elif ni_conv is not None:
                    earnings_yield = ni_conv / raw_mcap

            fcf_src_val = _parse_float_clean(f_row.get("fcf_12m")) if f_row else None
            fcf_src_row = f_row
            if fcf_src_val is None and f_ann:
                ocf_v = _parse_float_clean(f_ann.get("operating_cash_flow"))
                cap_v = _parse_float_clean(f_ann.get("capex"))
                if ocf_v is not None and cap_v is not None and "currency_mismatch_in_ratio" not in str(f_ann.get("incalculable_reason") or ""):
                    fcf_src_val = ocf_v - abs(cap_v)
                    fcf_src_row = f_ann
            if fcf_src_val is not None and fcf_src_row:
                fcf_conv, _, fx_err = _convert_stmt_amount_to_price_currency(
                    fcf_src_val,
                    fcf_src_row.get("currency") or currency,
                    currency,
                    fcf_src_row.get("period_end_month") or "",
                    month,
                    defl_ctx,
                    is_flow=True,
                )
                if fx_err:
                    _add_mcap_reason(fx_err)
                elif fcf_conv is not None:
                    fcf_yield = fcf_conv / raw_mcap

            if f_ann:
                bb_v = _parse_float_clean(f_ann.get("buybacks_cash"))
                if bb_v is not None:
                    bb_cur = f_ann.get("buybacks_currency") or f_ann.get("currency") or currency
                    bb_conv, _, fx_err = _convert_stmt_amount_to_price_currency(
                        bb_v,
                        bb_cur,
                        currency,
                        f_ann.get("period_end_month") or "",
                        month,
                        defl_ctx,
                        is_flow=True,
                    )
                    if fx_err:
                        _add_mcap_reason(fx_err)
                    elif bb_conv is not None:
                        buyback_yield = abs(bb_conv) / raw_mcap
                        if ttm_div_yield is not None:
                            tot_sh_yield = ttm_div_yield + buyback_yield

        if pf_row:
            pf_v = _parse_float_clean(pf_row.get("public_float"))
            if pf_v is not None and pf_v > 0.0:
                pf_month = pf_row.get("period_end_month") or month
                pf_cur = pf_row.get("public_float_currency") or pf_row.get("currency") or currency
                pf_home_iso2 = CURRENCY_AREA_MAP.get(pf_cur, (home_iso2, ""))[0] if pf_cur else home_iso2
                real_pub_float_2025, _, _, _ = _deflate_local_amount_2025_usd(
                    pf_v,
                    currency=pf_cur,
                    home_iso2=pf_home_iso2,
                    month=pf_month,
                    defl_ctx=defl_ctx,
                    causal_deflation=causal_deflation,
                )

        ev_raw = (
            (f_exp_vol.get("expected_vol") if f_exp_vol else "")
            or (f_row.get("expected_vol") if f_row else "")
            or (f_ann.get("expected_vol") if f_ann else "")
        )
        exp_vol = _parse_float_clean(ev_raw)
    else:
        # Taiwan: FMSRFK empirical implied shares -> monthly market cap + strictly PIT BWIBBU_d valuation ratios (ZERO TWT49U BVPS/EPS leakage!)
        sh_imp = er.get("implied_shares_fmsrfk")
        if sh_imp is not None and sh_imp > 0.0:
            raw_mcap = er["raw_close"] * sh_imp
            real_mcap_2025, mcap_tier, mcap_flag, defl_reason = _deflate_local_amount_2025_usd(
                raw_mcap,
                currency=currency,
                home_iso2=home_iso2,
                month=month,
                defl_ctx=defl_ctx,
                causal_deflation=causal_deflation,
            )
            if defl_reason:
                _add_mcap_reason(defl_reason)
        else:
            _add_mcap_reason("missing_fmsrfk_turnover_shares")
        if bwibbu_rec:
            b2m = bwibbu_rec.get("book_to_market")
            earnings_yield = bwibbu_rec.get("earnings_yield")
            twse_dy_pct = bwibbu_rec.get("div_yield_pct")

    mcap_incalc = ";".join(mcap_reasons)

    sh_iss_final = share_issuance_12m_adj
    if sh_iss_final is None and jx != "US" and sh_row:
        sh_iss_final = _parse_float_clean(sh_row.get("share_issuance_12m"))
    cnt_8k = _count_trailing_12m_8k(form_8k_months, month) if jx == "US" else None

    is_12m_stmt = bool(
        f_row and f_row.get("flow_duration_basis") in ("12m_annual", "3m_and_ttm_exact", "ytd_and_ttm_exact")
    )

    def _stmt_or_ann_flow_ratio(col):
        val = f_row.get(col, "") if f_row else ""
        if val != "":
            return val
        return f_ann.get(col, "") if f_ann else ""

    def _flow_margin_ratio(col):
        val_stmt = f_row.get(col, "") if f_row else ""
        val_ann = f_ann.get(col, "") if f_ann else ""
        if is_12m_stmt and val_stmt != "":
            return val_stmt
        return val_ann

    return {
        "raw_unadj_mcap_local": _fmt_float(raw_mcap, 2),
        "real_2025_usd_mcap_fx": _fmt_float(real_mcap_2025, 2),
        "mcap_deflation_tier": mcap_tier,
        "mcap_deflation_method_flag": mcap_flag,
        "mcap_incalculable_reason": mcap_incalc,
        "book_to_market": _fmt_float(b2m, 6),
        "anchor_basis_used": er.get("anchor_basis", ""),
        "twse_div_yield_pct": _fmt_float(twse_dy_pct, 4),
        "monthly_turnover_pct": _fmt_float(monthly_turn, 4),
        "real_2025_usd_dollar_volume": _fmt_float(real_dvol_2025, 2),
        "earnings_yield": _fmt_float(earnings_yield, 6),
        "fcf_yield": _fmt_float(fcf_yield, 6),
        "buyback_yield": _fmt_float(buyback_yield, 6),
        "total_shareholder_yield": _fmt_float(tot_sh_yield, 6),
        "operating_margin": _flow_margin_ratio("operating_margin"),
        "roa": _stmt_or_ann_flow_ratio("roa"),
        "debt_to_assets": f_row.get("debt_to_assets", "") if f_row else "",
        "debt_ex_op_lease_to_assets_ex_rou": f_row.get("debt_ex_op_lease_to_assets_ex_rou", "") if f_row else "",
        "capex_to_assets": _stmt_or_ann_flow_ratio("capex_to_assets"),
        "gross_profitability": _stmt_or_ann_flow_ratio("gross_profitability"),
        "ebitda_margin": _flow_margin_ratio("ebitda_margin"),
        "interest_coverage": _flow_margin_ratio("interest_coverage"),
        "current_ratio": f_row.get("current_ratio", "") if f_row else "",
        "cash_to_assets": f_row.get("cash_to_assets", "") if f_row else "",
        "net_debt_to_assets": f_row.get("net_debt_to_assets", "") if f_row else "",
        "fcf_to_assets": _stmt_or_ann_flow_ratio("fcf_to_assets"),
        "accruals_to_assets": _stmt_or_ann_flow_ratio("accruals_to_assets"),
        "roe": _stmt_or_ann_flow_ratio("roe"),
        "asset_turnover": _stmt_or_ann_flow_ratio("asset_turnover"),
        "rd_to_assets": _stmt_or_ann_flow_ratio("rd_to_assets"),
        "asset_growth_12m": f_row.get("asset_growth_12m", "") if f_row else "",
        "revenue_growth_12m": f_row.get("revenue_growth_12m", "") if f_row else "",
        "share_issuance_12m": _fmt_float(sh_iss_final, 6),
        "real_2025_usd_public_float": _fmt_float(real_pub_float_2025, 2),
        "expected_volatility": _fmt_float(exp_vol, 6),
        "sic_code": sic_code if jx == "US" else "",
        "trailing_12m_8k_count": str(cnt_8k) if cnt_8k is not None else "",
    }


def _load_stage4_tw_train_panels(mi_dir, bwibbu_dir, allowed_tw_train_syms, *, return_audit=False):
    """Loads TWSE `MI_INDEX` month-end closing prices and `BWIBBU_d` valuation ratios strictly filtered to `allowed_tw_train_syms` (ZERO locked-test symbols stored in memory). Bounded memory."""
    allowed = {s.strip().upper() for s in allowed_tw_train_syms}
    mi_close_by_sym = {}
    bwibbu_by_sym = {}
    mi_months_loaded = 0
    bwibbu_months_loaded = 0
    taiex_header_mismatches = 0

    if mi_dir.is_dir():
        for p in sorted(mi_dir.glob("mi_index_*.json")):
            ym_digits = p.stem.replace("mi_index_", "")
            if len(ym_digits) != 6 or not ym_digits.isdigit():
                continue
            ym = f"{ym_digits[:4]}-{ym_digits[4:6]}"
            if not (WINDOW_START_MONTH <= ym <= WINDOW_END_MONTH):
                continue
            try:
                doc = json.loads(p.read_text(encoding="utf-8"))
            except Exception:
                continue
            stocks, mmeta = parse_twse_mi_index_payload(doc)
            if mmeta.get("taiex_header_mismatch"):
                taiex_header_mismatches += 1
            if stocks:
                mi_months_loaded += 1
                for code in allowed:
                    rec = stocks.get(code)
                    if rec and rec.get("close") is not None and rec["close"] > 0.0:
                        mi_close_by_sym.setdefault(code, {})[ym] = rec["close"]

    if bwibbu_dir.is_dir():
        for p in sorted(bwibbu_dir.glob("bwibbu_*.json")):
            ym_digits = p.stem.replace("bwibbu_", "")
            if len(ym_digits) != 6 or not ym_digits.isdigit():
                continue
            ym = f"{ym_digits[:4]}-{ym_digits[4:6]}"
            if not (WINDOW_START_MONTH <= ym <= WINDOW_END_MONTH):
                continue
            try:
                doc = json.loads(p.read_text(encoding="utf-8"))
            except Exception:
                continue
            vals = parse_twse_bwibbu_payload(doc)
            if vals:
                bwibbu_months_loaded += 1
                for code in allowed:
                    rec = vals.get(code)
                    if rec:
                        bwibbu_by_sym.setdefault(code, {})[ym] = rec

    if return_audit:
        return mi_close_by_sym, bwibbu_by_sym, mi_months_loaded, bwibbu_months_loaded, {"tw_mi_taiex_header_mismatches": taiex_header_mismatches}
    return mi_close_by_sym, bwibbu_by_sym, mi_months_loaded, bwibbu_months_loaded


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
SEC_FOREIGN_COUNTRY_CODES = {
    "A0": "CA", "A1": "CA", "A2": "CA", "A3": "CA", "A4": "CA", "A5": "CA",
    "A6": "CA", "A7": "CA", "A8": "CA", "A9": "CA", "B0": "CA",
    "Z4": "CA",
    "E9": "KY",
    "D0": "BM",
    "D8": "VG",
    "C9": "XM", "L2": "XM", "I0": "XM", "2M": "XM", "P7": "XM", "O1": "XM",
    "B2": "XM", "H5": "XM", "M7": "XM", "Q9": "XM", "R8": "XM", "T0": "XM",
    "L3": "IL",
    "K3": "HK",
    "F4": "CN",
    "X0": "GB",
    "M0": "JP",
    "M5": "KR",
    "F5": "TW",
    "C3": "AU",
    "V8": "CH",
    "U0": "SG",
    "D5": "BR",
    "O5": "MX",
    "K7": "IN",
    "T3": "ZA",
    "F3": "CL",
    "C1": "AR",
    "N8": "MY",
    "R2": "NO",
    "V7": "SE",
    "G7": "DK",
    "H9": "FI",
    "Q2": "NZ",
    "Y9": "JE",
    "Y7": "GG",
}
US_STATE_WORD_RE_LIST = ("new mexico",)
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
    "south korea": "KR",
    "korea": "KR",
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
    "cayman": "KY",
    "bermuda": "BM",
    "norway": "NO",
    "sweden": "SE",
    "denmark": "DK",
    "new zealand": "NZ",
}


def map_sec_business_country_to_iso2(business_country_code="", business_country_desc=""):
    """Maps SEC EDGAR business `stateOrCountry` / `stateOrCountryDescription` to canonical ISO2 code using official EDGAR foreign code table, whole-word description boundaries, and fail-closed `'UNKNOWN'` fallback. Pure function."""
    code = str(business_country_code or "").strip().upper()
    desc = str(business_country_desc or "").strip().lower()
    if code in US_STATE_CODES and (not desc or desc == code.lower() or any(re.search(rf"\b{re.escape(uw)}\b", desc) for uw in US_STATE_WORD_RE_LIST)):
        return "US"
    if code in SEC_FOREIGN_COUNTRY_CODES:
        return SEC_FOREIGN_COUNTRY_CODES[code]
    if desc:
        for uw in US_STATE_WORD_RE_LIST:
            if re.search(rf"\b{re.escape(uw)}\b", desc):
                return "US"
        if any(re.search(rf"\b{re.escape(ea)}\b", desc) for ea in EURO_AREA_NAMES):
            return "XM"
        for kw, iso2 in COUNTRY_DESC_TO_ISO2.items():
            if re.search(rf"\b{re.escape(kw)}\b", desc):
                return iso2
    if code in US_STATE_CODES:
        return "US"
    return "UNKNOWN"


def _map_home_economy_iso2(entity_row, sec_meta=None):
    """Maps an entity_master row to its canonical 2-letter home economy ISO2 code per G1-21 home-economy mapping (using SEC business HQ country and stateOfIncorporation only when business country is absent). Pure function."""
    jx = str(entity_row.get("jurisdiction_exchange") or "").strip().upper()
    if jx == "TW":
        return "TW"
    if sec_meta:
        bcc = str(sec_meta.get("business_country_code") or "").strip()
        bcd = str(sec_meta.get("business_country_desc") or "").strip()
        mapped = map_sec_business_country_to_iso2(bcc, bcd)
        if mapped != "UNKNOWN":
            return mapped
        if (not bcc and not bcd) and sec_meta.get("state_of_inc"):
            return map_sec_business_country_to_iso2(sec_meta.get("state_of_inc", ""), "")
        return "UNKNOWN"
    return "UNKNOWN"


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
    input_manifest_path = aligned_dir / "align_entries_input_manifest.tsv"
    out_targets = [entries_path, macro_path, fund_path, tier1_path, tier2_path, summary_path, input_manifest_path]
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
    cross_side_syms = find_cross_side_symbol_collisions(entity_master_rows)

    # Identify strictly train_company entities that have raw price files on disk
    train_by_tw_sym = {
        r["primary_symbol"].strip().upper(): r
        for r in entity_master_rows
        if r.get("jurisdiction_exchange") == "TW"
        and r.get("side") == "train_company"
        and not any(("TW", s) in cross_side_syms for s in _extract_row_symbols(r))
    }
    train_by_us_sym = {
        r["primary_symbol"].strip().upper(): r
        for r in entity_master_rows
        if r.get("jurisdiction_exchange") == "US"
        and r.get("side") == "train_company"
        and ("US", r["primary_symbol"].strip().upper()) not in reused_syms
        and not any(("US", s) in cross_side_syms for s in _extract_row_symbols(r))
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

    # 1. Load Stage 2 + Stage 4 Option A macro & academic panel + G1-21 deflators
    macro_rows, macro_lookup, defl_ctx = build_stage2_macro_monthly_panel(
        paths["raw_dir"] / "stage2_measures",
        calendar_months,
        base_year=2025,
        stage4_macro_dir=paths["raw_dir"] / "stage4_macro",
        stage4_academic_dir=paths["raw_dir"] / "stage4_academic",
    )

    # 2. Load TWSE TWT49U + TWTAUU + TWTB8U + open-train detail JSONs + Stage 4 MI_INDEX / BWIBBU_d strictly for train_company symbols ONLY (ZERO TWT49U BVPS/EPS!)
    tw_tauu_dir = raw_stage3 / "twse_twtauu"
    tw_tb8_dir = raw_stage3 / "twse_twtb8u"
    tw_tauu_det_dir = raw_stage3 / "twse_twtauu_detail"
    tw_twt49u_det_dir = raw_stage3 / "twse_twt49u_detail"
    twt_payloads = []
    twt49u_json_parse_errors = 0
    if tw_twt_dir.is_dir():
        for p in sorted(tw_twt_dir.glob("twt49u_*.json")):
            try:
                doc = json.loads(p.read_text(encoding="utf-8"))
                if str(doc.get("stat") or "").strip().upper() == "OK":
                    twt_payloads.append(doc)
            except Exception:
                twt49u_json_parse_errors += 1
                continue

    tauu_det_raw = {}
    if tw_tauu_det_dir.is_dir():
        for p in sorted(tw_tauu_det_dir.glob("*.json")):
            parts = p.stem.split("_", 1)
            if len(parts) == 2:
                try:
                    tauu_det_raw[(parts[0].upper(), parts[1])] = json.loads(p.read_text(encoding="utf-8"))
                except Exception:
                    continue
    tauu_det_parsed = parse_twse_twtauu_detail_payloads(tauu_det_raw)

    twt49u_det_raw = {}
    if tw_twt49u_det_dir.is_dir():
        for p in sorted(tw_twt49u_det_dir.glob("*.json")):
            parts = p.stem.split("_", 1)
            if len(parts) == 2:
                try:
                    twt49u_det_raw[(parts[0].upper(), parts[1])] = json.loads(p.read_text(encoding="utf-8"))
                except Exception:
                    continue
    twt49u_det_parsed = parse_twse_twt49u_detail_payloads(twt49u_det_raw)

    tauu_payloads = []
    if tw_tauu_dir.is_dir():
        for p in sorted(tw_tauu_dir.glob("twtauu_*.json")):
            try:
                doc = json.loads(p.read_text(encoding="utf-8"))
                if str(doc.get("stat") or "").strip().upper() == "OK":
                    tauu_payloads.append(doc)
            except Exception:
                continue

    twtb8u_payloads = []
    if tw_tb8_dir.is_dir():
        for p in sorted(tw_tb8_dir.glob("twtb8u_*.json")):
            try:
                doc = json.loads(p.read_text(encoding="utf-8"))
                if str(doc.get("stat") or "").strip().upper() == "OK":
                    twtb8u_payloads.append(doc)
            except Exception:
                continue

    twt_events_by_code = parse_twse_twt49u_events(twt_payloads, detail_by_key=twt49u_det_parsed)
    for m_ev_map in (parse_twse_twtauu_events(tauu_payloads, detail_by_key=tauu_det_parsed), parse_twse_twtb8u_events(twtb8u_payloads)):
        for c_ev, evs_l in m_ev_map.items():
            twt_events_by_code.setdefault(c_ev, []).extend(evs_l)
    for c_ev in twt_events_by_code:
        twt_events_by_code[c_ev].sort(key=lambda x: x[0])

    mi_close_by_sym, bwibbu_by_sym, mi_months_loaded, bwibbu_months_loaded, tw_panel_audit = _load_stage4_tw_train_panels(
        paths["raw_dir"] / "stage4_tw_mi_index",
        paths["raw_dir"] / "stage4_tw_valuations",
        fetched_tw_syms,
        return_audit=True,
    )

    # 3. Stream historical SEC filer statuses (S-9) & SEC companyfacts ONLY for fetched US train entities
    target_ciks = {
        str(e["sec_cik"]).zfill(10): e["entity_id"]
        for e in fetched_entities
        if str(e.get("sec_cik") or "").strip().isdigit()
    }
    sec_sub_zip = paths["raw_dir"] / "sec_bulk" / "submissions.zip"
    sec_cf_zip = paths["raw_dir"] / "sec_bulk" / "companyfacts.zip"
    hist_filer_by_cik = extract_historical_sec_filer_statuses_from_zip(sec_sub_zip, list(target_ciks))

    us_splits_by_eid = {}
    for ent in fetched_entities:
        if ent.get("jurisdiction_exchange") == "US":
            sym = ent["primary_symbol"].strip()
            spl_p = av_us_dir / f"{sym}_splits.json"
            if spl_p.is_file():
                us_splits_by_eid[ent["entity_id"]] = _extract_us_split_events_from_doc(
                    json.loads(spl_p.read_text(encoding="utf-8"))
                )

    sec_fund_rows_all = []
    fund_by_entity = {}
    asc842_fy_by_entity = {}
    sec_parse_audit_totals = {
        "sec_annual_non_fy_flow_rejected": 0,
        "sec_quarterly_invalid_span_rejected": 0,
        "sec_flow_missing_start_rejected": 0,
        "sec_annual_short_wavg_shares_rejected": 0,
        "sec_ttm_computed_rows": 0,
        "sec_ttm_missing_prior_rows": 0,
        "sec_currency_mismatch_blocked": 0,
        "sec_comparative_future_concept_rejected": 0,
        "sec_dual_partial_revenue_rejected": 0,
        "sec_debt_exceeds_liabilities_blocked": 0,
        "sec_causal_split_share_adjustments": 0,
    }
    if target_ciks and sec_cf_zip.is_file():
        with zipfile.ZipFile(sec_cf_zip) as zf:
            cf_avail = set(zf.namelist())
            for cik10, eid in sorted(target_ciks.items()):
                fname = f"CIK{cik10}.json"
                if fname not in cf_avail:
                    continue
                cf_doc = json.loads(zf.read(fname).decode("utf-8"))
                fye = hist_filer_by_cik.get(cik10, {}).get("fiscal_year_end_mmdd", "")
                frows, adopted_fy, ent_audit = parse_sec_companyfacts_for_entity(
                    eid,
                    cik10,
                    cf_doc,
                    fiscal_year_end_mmdd=fye,
                    us_split_events=us_splits_by_eid.get(eid, ()),
                    return_audit=True,
                )
                for ak, av in ent_audit.items():
                    sec_parse_audit_totals[ak] = sec_parse_audit_totals.get(ak, 0) + int(av)
                sec_fund_rows_all.extend(frows)
                fund_by_entity[eid] = sorted(frows, key=lambda r: (r["period_end"], r["form"], r.get("filed_date", "")))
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
        "twt49u_json_parse_errors": twt49u_json_parse_errors,
        "tw_mi_index_months_loaded": mi_months_loaded,
        "tw_bwibbu_months_loaded": bwibbu_months_loaded,
        "tw_anchor_close_rows": 0,
        "tw_anchor_vwap_fallback_rows": 0,
        "tw_bwi_neg_pe_preserved_blank_count": 0,
        "tw_fmsrfk_neg_vwap_repaired": 0,
        "tw_fmsrfk_neg_turnover_nulled": 0,
        "us_sec_shares_scale_anomalies_flagged": sum(
            1 for r in sec_fund_rows_all if "sec_xbrl_shares_scale_anomaly" in str(r.get("incalculable_reason") or "")
        ),
        "sec_parse_audit": dict(sec_parse_audit_totals),
        "parser_schema_audit": {
            **defl_ctx.get("parser_schema_audit", {"macro_schema_mismatch_count": 0, "macro_schema_mismatches": []}),
            **tw_panel_audit,
        },
        "tw_fmsrfk_rows_skipped": 0,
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
        sym_up = sym.upper()
        cik_raw = str(ent.get("sec_cik") or "").strip()
        cik10 = cik_raw.zfill(10) if cik_raw.isdigit() else ""
        sec_meta = hist_filer_by_cik.get(cik10, {})
        home_iso2 = _map_home_economy_iso2(ent, sec_meta)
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
                fms_payloads,
                twt_events_by_code.get(sym, []),
                ipo_date=ipo,
                delisting_date=delist,
                end_month_cap=WINDOW_END_MONTH,
                mi_close_by_month=mi_close_by_sym.get(sym_up, {}),
            )
            stats["dropped_out_of_window_rows"] += meta["dropped_out_of_window"]
            stats["tw_ex_events"] += meta["split_events_count"]
            stats["tw_anchor_close_rows"] += meta["mi_close_count"]
            stats["tw_anchor_vwap_fallback_rows"] += meta["vwap_fallback_count"]
            stats["tw_fmsrfk_neg_vwap_repaired"] += meta["neg_vwap_repaired"]
            stats["tw_fmsrfk_neg_turnover_nulled"] += meta["neg_turnover_nulled"]
            stats["tw_fmsrfk_rows_skipped"] += meta["skipped_invalid_rows"]
            source_id = "twse_taiwan"
            currency = "TWD"

        # Historical S-9 cutoff-safe filer status
        snap_filer = str(ent.get("domestic_vs_foreign_filer") or "unknown").strip() or "unknown"
        if cik10 and cik10 in hist_filer_by_cik:
            fs18 = sec_meta["filer_status_2018_hist"]
            fs22 = sec_meta["filer_status_2022_hist"]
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
        ent_bwibbu = bwibbu_by_sym.get(sym_up, {})
        sic_code = sec_meta.get("sic", "")
        form_8k_months = sec_meta.get("form_8k_months", [])
        is_adr_f6 = bool(sec_meta.get("has_f6_adr", False))

        # Index entity's monthly rows for Tier 2 horizon lookup, split-invariant dividend yield & 12m share issuance
        ent_by_month = {}
        adj_div_by_month = {}
        adj_shares_by_month = {}
        prev_w = None
        prev_m = None
        prev_ym = None
        for er in raw_entries:
            ym = er["month"]
            if jx == "TW" and ym in ent_bwibbu and ent_bwibbu[ym].get("earnings_yield") is None:
                stats["tw_bwi_neg_pe_preserved_blank_count"] += 1
            if er["dividend_amount"] is not None and er["cum_split_factor_to_latest"] > 0:
                adj_div_by_month[ym] = er["dividend_amount"] / er["cum_split_factor_to_latest"]
            else:
                adj_div_by_month[ym] = None
            if jx == "TW" and er.get("implied_shares_fmsrfk") and er["implied_shares_fmsrfk"] > 0.0:
                adj_shares_by_month[ym] = er["implied_shares_fmsrfk"] * er["cum_split_factor_to_latest"]
            ym_start_12 = add_months(ym, -11)
            win_divs = [adj_div_by_month.get(add_months(ym, -k), 0.0) for k in range(12)]
            if ym_start_12 in adj_div_by_month and er["adj_close"] and er["adj_close"] > 0.0 and all(dv is not None for dv in win_divs):
                div_sum_12 = math.fsum(win_divs)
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
                "raw_vwap": _fmt_float(er.get("raw_vwap"), 6),
                "volume": _fmt_float(er["volume"], 2),
                "trade_value_local": _fmt_float(er.get("trade_value_local"), 2),
                "monthly_turnover_pct": _fmt_float(er.get("monthly_turnover_pct"), 4),
                "implied_shares_fmsrfk": _fmt_float(er.get("implied_shares_fmsrfk"), 2),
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
                        m_row["us_fed_q_period_end"],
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

            # Tier 1 fundamental alignment (covering month `ym`) across 5 independent pure SEC tracks
            f_stmt = _select_latest_statement_fundamental(ent_funds, ym, mode="tier1_covering")
            f_ann_stmt = _select_latest_annual_fundamental(ent_funds, ym, mode="tier1_covering")
            f_shares = _select_latest_shares_fundamental(ent_funds, ym, mode="tier1_covering")
            f_pub_float = _select_latest_public_float_fundamental(ent_funds, ym, mode="tier1_covering")
            f_exp_vol = _select_latest_expected_vol_fundamental(ent_funds, ym, mode="tier1_covering")
            tracks_t1 = [
                r for r in (f_stmt, f_ann_stmt, f_shares, f_pub_float, f_exp_vol)
                if r and r.get("period_end_month")
            ]
            if tracks_t1:
                f_end = max(r["period_end_month"] for r in tracks_t1)
                f_row_meta = next(r for r in tracks_t1 if r["period_end_month"] == f_end)
                f_miss = ""
                f_mask_18 = "period_ends_after_cutoff" if (ym <= CUTOFF_2018 and f_end > CUTOFF_2018) else "no"
                f_mask_22 = "period_ends_after_cutoff" if (ym <= CUTOFF_2022 and f_end > CUTOFF_2022) else "no"
            else:
                f_row_meta = None
                f_end = ""
                f_miss = "not_reported" if jx == "US" else ("twse_bwibbu_and_fmsrfk_derived" if (ym in ent_bwibbu or er.get("implied_shares_fmsrfk")) else "twse_historical_fundamentals_unavailable")
                f_mask_18 = f_mask_22 = "no"

            # Strictly causal split-adjusted US shares up to month `ym` (never reads post-ym splits) & 12m net share issuance
            sh_iss_adj = None
            t1_sh_override = None
            ym_m12 = add_months(ym, -12)
            ent_us_splits = us_splits_by_eid.get(eid, ())
            if jx == "TW":
                s_now = adj_shares_by_month.get(ym)
                s_p12 = adj_shares_by_month.get(ym_m12)
                if s_now and s_p12 and s_now > 0.0 and s_p12 > 0.0:
                    sh_iss_adj = math.log(s_now / s_p12)
            elif f_shares and f_shares["shares_outstanding"]:
                sh_now_adj, _ = _causal_split_adjusted_shares_at_month(f_shares, ym, ent_funds, ent_us_splits)
                t1_sh_override = sh_now_adj
                f_p12 = _select_latest_shares_fundamental(ent_funds, ym_m12, mode="tier1_covering")
                if f_p12 is not None and f_p12 is not f_shares:
                    gap_t1_m = _ym_index(f_shares["period_end"][:7]) - _ym_index(f_p12["period_end"][:7])
                    if 6 <= gap_t1_m <= 18:
                        sh_p12_adj, _ = _causal_split_adjusted_shares_at_month(f_p12, ym, ent_funds, ent_us_splits)
                        if sh_now_adj and sh_p12_adj and sh_now_adj > 0.0 and sh_p12_adj > 0.0:
                            sh_iss_adj = math.log(sh_now_adj / sh_p12_adj)

            firm_t1 = _compute_firm_metrics_at_month(
                jx=jx,
                currency=currency,
                home_iso2=home_iso2,
                month=ym,
                er=er,
                f_row=f_stmt,
                f_ann=f_ann_stmt,
                defl_ctx=defl_ctx,
                bwibbu_rec=ent_bwibbu.get(ym),
                ttm_div_yield=ttm_div_yield,
                share_issuance_12m_adj=sh_iss_adj,
                sic_code=sic_code,
                form_8k_months=form_8k_months,
                f_shares=f_shares,
                f_pub_float=f_pub_float,
                f_exp_vol=f_exp_vol,
                shares_at_month_override=t1_sh_override,
                causal_deflation=True,
                is_adr=is_adr_f6,
            )
            t1_incalc_tokens = {
                tok.strip()
                for part in (f_stmt, f_shares)
                if part and part.get("incalculable_reason")
                for tok in str(part["incalculable_reason"]).split(";")
                if tok.strip()
            }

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
                "fund_input_period_start": f_row_meta["period_start"][:7] if f_row_meta else "",
                "fund_input_period_end": f_end,
                "fund_form": f_row_meta["form"] if f_row_meta else "",
                "fund_missing_reason": f_miss,
                "fund_tier1_masked_2018": f_mask_18,
                "fund_tier1_masked_2022": f_mask_22,
                "raw_unadj_mcap_local": firm_t1["raw_unadj_mcap_local"],
                "real_2025_usd_mcap_fx": firm_t1["real_2025_usd_mcap_fx"],
                "mcap_deflation_tier": firm_t1["mcap_deflation_tier"],
                "mcap_deflation_method_flag": firm_t1["mcap_deflation_method_flag"],
                "mcap_incalculable_reason": firm_t1["mcap_incalculable_reason"],
                "book_to_market": firm_t1["book_to_market"],
                "operating_margin": firm_t1["operating_margin"],
                "roa": firm_t1["roa"],
                "debt_to_assets": firm_t1["debt_to_assets"],
                "debt_ex_op_lease_to_assets_ex_rou": firm_t1["debt_ex_op_lease_to_assets_ex_rou"],
                "capex_to_assets": firm_t1["capex_to_assets"],
                "fund_incalculable_reason": ";".join(sorted(t1_incalc_tokens)),
            }
            for col in STAGE4_ALIGNED_MACRO_COLS:
                t1_rec[col] = m_row.get(col, "") if m_row else ""
            for col in STAGE4_ALIGNED_FIRM_COLS:
                t1_rec[col] = firm_t1.get(col, "")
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
            m_opt_b, m_b_end = _select_macro_row_option_b(macro_lookup, home_iso2, buy_ym)
            m_b_miss = "" if m_opt_b else "source_unavailable"
            # Tier 2 fundamental alignment (Option B: strictly <= buy_month across 5 independent pure SEC tracks)
            f_stmt_b = _select_latest_statement_fundamental(ent_funds, buy_ym, mode="tier2_option_b")
            f_ann_b = _select_latest_annual_fundamental(ent_funds, buy_ym, mode="tier2_option_b")
            f_shares_b = _select_latest_shares_fundamental(ent_funds, buy_ym, mode="tier2_option_b")
            f_pub_float_b = _select_latest_public_float_fundamental(ent_funds, buy_ym, mode="tier2_option_b")
            f_exp_vol_b = _select_latest_expected_vol_fundamental(ent_funds, buy_ym, mode="tier2_option_b")
            track_ends_t2 = [
                r["period_end_month"]
                for r in (f_stmt_b, f_ann_b, f_shares_b, f_pub_float_b, f_exp_vol_b)
                if r and r.get("period_end_month")
            ]
            f_b_end = max(track_ends_t2) if track_ends_t2 else ""
            track_filed_t2 = []
            for tr_k, tr_r in (("stmt", f_stmt_b), ("ann", f_ann_b), ("sh", f_shares_b), ("pf", f_pub_float_b), ("ev", f_exp_vol_b)):
                if tr_r:
                    fd_t = _share_filed_date(tr_r) if tr_k == "sh" else str(tr_r.get("filed_date") or "").strip()
                    if len(fd_t) >= 10:
                        track_filed_t2.append(fd_t)
            f_b_filed = max(track_filed_t2) if track_filed_t2 else ""
            f_b_miss = "" if track_ends_t2 else ("not_reported" if jx == "US" else ("twse_bwibbu_and_fmsrfk_derived" if (buy_ym in ent_bwibbu or buy_er.get("implied_shares_fmsrfk")) else "twse_historical_fundamentals_unavailable"))

            b_sh_iss_adj = None
            t2_sh_override = None
            buy_m12 = add_months(buy_ym, -12)
            if jx == "TW":
                s_now = adj_shares_by_month.get(buy_ym)
                s_p12 = adj_shares_by_month.get(buy_m12)
                if s_now and s_p12 and s_now > 0.0 and s_p12 > 0.0:
                    b_sh_iss_adj = math.log(s_now / s_p12)
            elif f_shares_b and f_shares_b["shares_outstanding"]:
                sh_now_adj_b, t2_sp_adj = _causal_split_adjusted_shares_at_month(f_shares_b, buy_ym, ent_funds, ent_us_splits)
                t2_sh_override = sh_now_adj_b
                if t2_sp_adj:
                    stats["sec_parse_audit"]["sec_causal_split_share_adjustments"] += 1
                f_p12 = _select_latest_shares_fundamental(ent_funds, buy_m12, mode="tier2_option_b")
                if f_p12 is not None and f_p12 is not f_shares_b:
                    gap_t2_m = _ym_index(f_shares_b["period_end"][:7]) - _ym_index(f_p12["period_end"][:7])
                    if 6 <= gap_t2_m <= 18:
                        sh_p12_adj_b, _ = _causal_split_adjusted_shares_at_month(f_p12, buy_ym, ent_funds, ent_us_splits)
                        if sh_now_adj_b and sh_p12_adj_b and sh_now_adj_b > 0.0 and sh_p12_adj_b > 0.0:
                            b_sh_iss_adj = math.log(sh_now_adj_b / sh_p12_adj_b)

            firm_t2 = _compute_firm_metrics_at_month(
                jx=jx,
                currency=currency,
                home_iso2=home_iso2,
                month=buy_ym,
                er=buy_er,
                f_row=f_stmt_b,
                f_ann=f_ann_b,
                defl_ctx=defl_ctx,
                bwibbu_rec=ent_bwibbu.get(buy_ym),
                ttm_div_yield=buy_ctx["ttm_div_yield"],
                share_issuance_12m_adj=b_sh_iss_adj,
                sic_code=sic_code,
                form_8k_months=form_8k_months,
                f_shares=f_shares_b,
                f_pub_float=f_pub_float_b,
                f_exp_vol=f_exp_vol_b,
                shares_at_month_override=t2_sh_override,
                causal_deflation=True,
                is_adr=is_adr_f6,
            )
            t2_incalc_tokens = {
                tok.strip()
                for part in (f_stmt_b, f_shares_b)
                if part and part.get("incalculable_reason")
                for tok in str(part["incalculable_reason"]).split(";")
                if tok.strip()
            }

            unresolved_break_months = sorted(
                m for m, ctx in ent_by_month.items()
                if ctx["er"]["entry_hl_status"] in ("unresolved_split", "unresolved_combined_qxi")
            )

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
                elif jx == "TW" and buy_er["entry_hl_status"] in ("unresolved_split", "unresolved_combined_qxi", "intra_month_split_unadjusted_hl") and not buy_er.get("close_is_mi_index", True):
                    t2_status = "target_buy_anchor_split_vwap_contaminated"
                elif jx == "TW" and any(buy_ym < um <= sell_ym for um in unresolved_break_months):
                    t2_status = "target_spans_unresolved_split_break"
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

                t2_rec = {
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
                    "fund_input_period_end": f_b_end,
                    "fund_filed_date": f_b_filed,
                    "fund_missing_reason": f_b_miss,
                    "real_2025_usd_mcap_fx": firm_t2["real_2025_usd_mcap_fx"],
                    "mcap_incalculable_reason": firm_t2["mcap_incalculable_reason"],
                    "book_to_market": firm_t2["book_to_market"],
                    "operating_margin": firm_t2["operating_margin"],
                    "roa": firm_t2["roa"],
                    "debt_to_assets": firm_t2["debt_to_assets"],
                    "debt_ex_op_lease_to_assets_ex_rou": firm_t2["debt_ex_op_lease_to_assets_ex_rou"],
                    "capex_to_assets": firm_t2["capex_to_assets"],
                    "fund_incalculable_reason": ";".join(sorted(t2_incalc_tokens)),
                }
                for col in STAGE4_ALIGNED_MACRO_COLS:
                    t2_rec[col] = m_opt_b.get(col, "") if m_opt_b else ""
                for col in STAGE4_ALIGNED_FIRM_COLS:
                    t2_rec[col] = firm_t2.get(col, "")
                tier2_out.append(t2_rec)
                stats["tier2_rows_total"] += 1
                if t2_status == "observed_full_month":
                    stats["tier2_observed_full_month"] += 1
                stats["tier2_by_target_status"][t2_status] = stats["tier2_by_target_status"].get(t2_status, 0) + 1

    # Collect and write complete streaming SHA-256 input manifest (DEF-08)
    raw_input_paths = []
    for raw_sub in (paths["raw_dir"] / "stage2_measures", paths["raw_dir"] / "stage4_macro", paths["raw_dir"] / "stage4_academic"):
        if raw_sub.is_dir():
            raw_input_paths.extend(p for p in raw_sub.rglob("*") if p.is_file())
    if tw_twt_dir.is_dir():
        raw_input_paths.extend(p for p in tw_twt_dir.glob("twt49u_*.json") if p.is_file())
    if tw_tauu_dir.is_dir():
        raw_input_paths.extend(p for p in tw_tauu_dir.glob("twtauu_*.json") if p.is_file())
    if tw_tb8_dir.is_dir():
        raw_input_paths.extend(p for p in tw_tb8_dir.glob("twtb8u_*.json") if p.is_file())
    if tw_tauu_det_dir.is_dir():
        raw_input_paths.extend(p for p in tw_tauu_det_dir.glob("*.json") if p.is_file() and p.stem.split("_", 1)[0].upper() in fetched_tw_syms)
    if tw_twt49u_det_dir.is_dir():
        raw_input_paths.extend(p for p in tw_twt49u_det_dir.glob("*.json") if p.is_file() and p.stem.split("_", 1)[0].upper() in fetched_tw_syms)
    mi_dir = paths["raw_dir"] / "stage4_tw_mi_index"
    if mi_dir.is_dir():
        raw_input_paths.extend(p for p in mi_dir.glob("mi_index_*.json") if p.is_file())
    bw_dir = paths["raw_dir"] / "stage4_tw_valuations"
    if bw_dir.is_dir():
        raw_input_paths.extend(p for p in bw_dir.glob("bwibbu_*.json") if p.is_file())
    if target_ciks:
        for zp in (sec_sub_zip, sec_cf_zip):
            if zp.is_file():
                raw_input_paths.append(zp)
    for ent in fetched_entities:
        jx_e = ent["jurisdiction_exchange"]
        sym_e = ent["primary_symbol"].strip()
        if jx_e == "US":
            for cand_p in (av_us_dir / f"{sym_e}_monthly_adj.json", av_us_dir / f"{sym_e}_splits.json"):
                if cand_p.is_file():
                    raw_input_paths.append(cand_p)
        else:
            raw_input_paths.extend(p for p in tw_fms_dir.glob(f"{sym_e}_*.json") if p.is_file())

    unique_inputs = sorted({p.resolve() for p in raw_input_paths}, key=lambda p: str(p.relative_to(paths["repo_root"]).as_posix()))
    manifest_rows = []
    for p in unique_inputs:
        rel_s = p.relative_to(paths["repo_root"]).as_posix()
        manifest_rows.append({
            "relative_path": rel_s,
            "bytes": str(p.stat().st_size),
            "sha256": sha256_file(p),
        })
    _write_tsv(input_manifest_path, ("relative_path", "bytes", "sha256"), manifest_rows)
    stats["input_manifest_file_count"] = len(manifest_rows)

    # Write canonical outputs honoring partial-retain safety (never overwrite any target marked 'retain'!)
    out_specs = (
        ("entries_monthly_train", entries_path, ENTRIES_MONTHLY_COLUMNS, entries_out, len(entries_out), "keep-private", "Split-only adjusted monthly price entries for fetched training companies (zero locked test; <=2026-11)"),
        ("macro_monthly_panel", macro_path, MACRO_PANEL_COLUMNS, macro_rows, len(macro_rows), "keep", "Home-economy macro panel with M2-only, BIS TC_ADJUST=A credit, and G1-21 3-tier causal deflation flags"),
        ("sec_fundamentals_train", fund_path, SEC_FUNDAMENTALS_COLUMNS, sec_fund_rows_all, len(sec_fund_rows_all), "keep", "Streamed SEC XBRL fundamentals with ASC 606 tag tracking and ASC 842 adoption/lease-stripped ratios"),
        ("aligned_tier1_train", tier1_path, ALIGNED_TIER1_COLUMNS, tier1_out, len(tier1_out), "keep-private", "Canonical Tier 1 same-month aligned training table (zero imputation, cutoff mask flags)"),
        ("aligned_tier2_train", tier2_path, ALIGNED_TIER2_COLUMNS, tier2_out, len(tier2_out), "keep-private", "Canonical Tier 2 buy-sell (h in 1,12,36,60) Option B aligned training table (zero imputation)"),
    )
    for _did, pth, cols, rows_list, _nrows, _kcls, _note in out_specs:
        if actions.get(pth) in ("write", "overwrite"):
            _write_tsv(pth, cols, rows_list)
    if actions.get(summary_path) in ("write", "overwrite"):
        summary_path.write_text(json.dumps(stats, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    today = datetime.datetime.now().astimezone().strftime("%Y-%m-%d")
    for did, pth, _cols, _rows_list, nrows, kcls, note in out_specs + (
        ("align_entries_input_manifest", input_manifest_path, None, None, len(manifest_rows), "keep", "Complete sorted SHA-256 manifest of every raw price, macro, academic, TWSE, and SEC input file read by align-entries"),
    ):
        if actions.get(pth) not in ("write", "overwrite"):
            continue
        try:
            rel_out = str(pth.relative_to(paths["repo_root"]))
        except ValueError:
            rel_out = pth.relative_to(paths["processed_dir"]).as_posix()
        append_dataset_index_row(
            paths["dataset_index"],
            {
                "dataset_id": did,
                "stage": "Stage 3 (align-entries)",
                "relative_path": rel_out,
                "row_count": str(nrows),
                "sha256": sha256_file(pth),
                "fetch_date": today,
                "keeping_class": kcls,
                "notes": note,
            },
        )

    master_seed = str(config.get("decisions", {}).get("G1-05_locked_split", {}).get("master_seed") or config.get("seed", "20261211"))
    cfg_override = str(config.get("_config_file") or "").strip()
    if cfg_override and Path(cfg_override).is_file():
        g1_param_path = Path(cfg_override)
    elif (paths["pipeline_dir"] / "gate1_parameters_v4.json").is_file():
        g1_param_path = paths["pipeline_dir"] / "gate1_parameters_v4.json"
    elif (paths["pipeline_dir"] / "gate1_parameters_v3.json").is_file():
        g1_param_path = paths["pipeline_dir"] / "gate1_parameters_v3.json"
    elif (paths["pipeline_dir"] / "gate1_parameters_v2.json").is_file():
        g1_param_path = paths["pipeline_dir"] / "gate1_parameters_v2.json"
    else:
        g1_param_path = paths["pipeline_dir"] / "gate1_parameters_v1.json"
    rec = build_run_record_dict(
        segment="align-entries",
        argv=argv,
        seed_text=master_seed,
        repo_root=paths["repo_root"],
        input_paths=(entity_master_path, calendar_master_path, input_manifest_path),
        output_paths=(entries_path, macro_path, fund_path, tier1_path, tier2_path, summary_path, input_manifest_path),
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
        "twt49u_json_parse_errors": stats["twt49u_json_parse_errors"],
        "input_manifest_file_count": stats["input_manifest_file_count"],
        "tw_mi_index_months_loaded": stats["tw_mi_index_months_loaded"],
        "tw_bwibbu_months_loaded": stats["tw_bwibbu_months_loaded"],
        "tw_anchor_close_rows": stats["tw_anchor_close_rows"],
        "tw_anchor_vwap_fallback_rows": stats["tw_anchor_vwap_fallback_rows"],
        "tw_bwi_neg_pe_preserved_blank_count": stats["tw_bwi_neg_pe_preserved_blank_count"],
        "tw_fmsrfk_neg_vwap_repaired": stats["tw_fmsrfk_neg_vwap_repaired"],
        "tw_fmsrfk_neg_turnover_nulled": stats["tw_fmsrfk_neg_turnover_nulled"],
        "us_sec_shares_scale_anomalies_flagged": stats["us_sec_shares_scale_anomalies_flagged"],
        "sec_annual_non_fy_flow_rejected": stats["sec_parse_audit"]["sec_annual_non_fy_flow_rejected"],
        "sec_comparative_future_concept_rejected": stats["sec_parse_audit"]["sec_comparative_future_concept_rejected"],
        "sec_dual_partial_revenue_rejected": stats["sec_parse_audit"]["sec_dual_partial_revenue_rejected"],
        "sec_debt_exceeds_liabilities_blocked": stats["sec_parse_audit"]["sec_debt_exceeds_liabilities_blocked"],
        "sec_ttm_computed_rows": stats["sec_parse_audit"]["sec_ttm_computed_rows"],
        "macro_schema_mismatch_count": stats["parser_schema_audit"]["macro_schema_mismatch_count"],
        "tw_mi_taiex_header_mismatches": stats["parser_schema_audit"]["tw_mi_taiex_header_mismatches"],
        "tw_fmsrfk_rows_skipped": stats["tw_fmsrfk_rows_skipped"],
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
