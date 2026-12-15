# Blind Adversarial Pipeline Audit (`ed76a6f` / Pre-Day-2 Fixes)

**Audit Environment & Scope Note:** `.venv-3.14` does not exist in this sandbox, so all read-only verification scripts were run offline under `/usr/bin/python3 -I -B` (`Python 3.10.12`). Strictly untouched (never read or accessed): `core/source_mapping_and_sanity_audit.py`, `<antigravity_brain_dir>/`, `raw/stage4_locked_test_prices/`, and `Secrets/`. Zero tickers, company names, `entity_id` values, `sec_cik` values, or stock prices appear below.

---

## Executive Verdict Summary

| Attack Angle | Status | Primary Failing Modules / Lines |
| :- | :- | :- |
| **1. SEC DEI & statement separation + TTM** | **`[CONFIRMED_BUG]`** | `stages/stage3_align.py#L139`, `#L1256`, `#L1316`, `#L1463`, `#L1496`, `#L1523`, `#L1594-L1601`, `#L1692`, `#L3342-L3344`, `#L3382-L3386`, `#L4017-L4026`, `#L4130-L4132` |
| **2. Causal split adjustment** | **`[CONFIRMED_BUG]`** | `stages/stage3_align.py#L3006-L3018`, `#L3141-L3181`, `#L4043-L4048`, `#L4189-L4196` |
| **3. FX conversion & G1-21 3-tier deflation** | **`[CONFIRMED_BUG]`** | `core/deflation_stability.py#L21`, `#L204-L228`; `stages/stage3_align.py#L2423-L2469`, `#L2538-L2550`, `#L3342-L3344` |
| **4. Macro fixes & Option B alignment** | **`[CONFIRMED_BUG]`** | `stages/stage3_align.py#L2467-L2469`, `#L2533`, `#L2644`, `#L2865-L2909`, `#L4003-L4004`; `core/stage4_parsers.py#L495-L497`, `#L679-L725` |
| **5. Allocation math (`precollection_and_ablation_diagnostics.py`)** | **`[CONFIRMED_BUG]`** | `core/precollection_and_ablation_diagnostics.py#L455-L548`, `#L1004-L1087`, `#L1415-L1422`, `#L1838-L1847` *(Note: DP stopping `L403-L452` is `[CORROBORATED_CLEAN]`)* |

---

## Attack Angle 1: SEC DEI & Statement Separation + TTM Calculation — **`[CONFIRMED_BUG]`**

### Confirmed Defects & Counterexamples
1. **Stale `filed_date` vs. later-filed `shares_outstanding` (`stages/stage3_align.py#L1316`, `#L1634-L1640`, `#L1692`):**
   - `resolve_sec_shares_scale_anomalies` (`#L1316`) sorts share candidates by `(priority_idx, dur_pref, filed_key, accn_key, ...)` — prioritizing tag hierarchy **ahead of** `filed_date` — and never updates a per-concept `shares_filed_date` (`#L1351-L1355`). Meanwhile `parse_sec_companyfacts_for_entity` stamps the entire bucket with `b["filed_date"] = min(valid_filed_dates)` (`#L1692`) across all concepts (`#L1640`, `#L1654`, `#L1686`).
   - **Empirical counterexample (`sec_fundamentals_train.tsv`, `4,317` rows across `36` US train CIKs):** **`44` rows** hold a `shares_outstanding` value whose true earliest XBRL `filed` date in `companyfacts.zip` is **1–3 years later** than the row's stamped `filed_date` (e.g., `period_end=2009-12-31` `10-K` stamped `filed_date=2010-02-24` using `shares_outstanding` first filed `2012-02-22`; `2011-06-30` `10-Q` stamped `2011-08-09` using shares first filed `2012-08-08`), bypassing Option B's `filed_date <= month_cap` guard (`#L3011`).

2. **`DEF-21` `scale_ratio_threshold = 50.0` misses `~10x` XBRL unit/scale errors (`stages/stage3_align.py#L1256`, `#L1325`, `#L1339`):**
   - **Concrete zero-split counterexample (`splits=[]`):** A US train issuer reports `2020-05-04` (`100,474,713` shares) -> `2020-06-27` (`10-Q`, `core_statement`, `filed=2020-08-05`: **`10,553,258`** shares) -> `2020-08-03` (`100,568,194` shares), a `9.52x` drop followed by a `9.53x` rebound. Because `9.52 < 50.0`, `DEF-21` clears it (`incalculable_reason = ""`). In `aligned_tier1_train.tsv`, `2020-05` and `2020-06` use `10,553,258` shares, inflating `book_to_market` (`5.774449` / `4.885521` vs. `0.452771` in `2020-07`) and `earnings_yield` (`0.331651` / `0.280596` vs. `0.028456` in `2020-07`) by **`~10.8x`** (`real_2025_usd_mcap_fx` suppressed ~10x).

3. **Mixed-period ratios via `_stmt_or_ann_flow_ratio` fallback (`stages/stage3_align.py#L3382-L3386`, `#L3403-L3418`):**
   - When `_select_latest_statement_fundamental` picks a `3m_only_no_ttm`, `ytd_only_no_ttm`, or `none_instant` row (`f_stmt`), `_compute_firm_metrics_at_month` reads `operating_margin` / `ebitda_margin` / `interest_coverage` from `f_stmt` (a 3m quarter flow or blank) while falling back to `f_ann` (`10-K` up to 12m older) for `roa`, `roe`, `capex_to_assets`, `gross_profitability`, `fcf_to_assets`, `accruals_to_assets`, `asset_turnover`, and `rd_to_assets` whenever `f_stmt` lacks 12m TTM.
   - **Empirical count:** In `aligned_tier1_train.tsv` (`7,342` US rows), `f_stmt` has `none_instant` (`4,591`), `3m_only_no_ttm` (`87`), `12m_annual` (`735`), `3m_and_ttm_exact` (`256`), `ytd_and_ttm_exact` (`23`), `EMPTY` (`1,650`); **`3,341` Tier-1 US rows** and **`7,296` Tier-2 US rows** simultaneously populate `operating_margin` and `roa` on a `3m_only_no_ttm`, `ytd_only_no_ttm`, or `none_instant` `f_stmt`. On `sec_fundamentals_train.tsv`, `79` of `114` non-TTM flow rows already hold 3m `operating_margin` without `roa`.

4. **Tier 1 `fund_input_period_end` vs. `fund_form` track mismatch + unmasked cutoff values (`stages/stage3_align.py#L4017-L4026`, `#L4130-L4135`):**
   - `fund_form` comes from `f_row_meta` (`f_stmt`, e.g., `10-Q`), while `fund_input_period_end = max(track_ends_t1)` includes `f_ann_stmt` (`YYYY-12`). Thus `2023-01..2023-05` for an issuer prints `fund_input_period_end=2023-12, fund_form=10-Q`. Moreover, `fund_tier1_masked_2018` (`28` rows marked `"period_ends_after_cutoff"`) and `fund_tier1_masked_2022` leave all `28` flagged rows' feature values (`book_to_market`, `operating_margin`, `roa`, etc.) unmasked/non-null on disk.

5. **`10-KT` span rejections, `unit_pref` currency mixing on `20-F`/`6-K`, and `ytd_order` overwrite (`stages/stage3_align.py#L139`, `#L1463`, `#L1496`, `#L1522-L1536`, `#L1594-L1601`, `#L1695-L1696`, `#L1888-L1915`):**
   - `SEC_ANNUAL_FORMS` (`#L139`) includes `"10-KT"`, subjecting transition reports to `300 <= span_days <= 400` (`#L1523`), rejecting short transition-year flows (`sec_annual_non_fy_flow_rejected = 5,467`, `sec_quarterly_invalid_span_rejected = 172` in `align_entries_summary.json`).
   - `unit_pref = 0 if mon_cur == "USD"` (`#L1496`, `#L1566`) picks `USD` convenience translations per concept independently of local reporting currency (`HKD`/`EUR`/`CNY`). On an `HK`-domiciled FPI in `sec_fundamentals_train.tsv`, `2022–2023` `20-F` and `2024-06-30` `6-K` use `HKD`, `2024-12-31` `20-F` mixes `USD` + `HKD` (`incalculable_reason=currency_mismatch_in_ratio`), `2024-12-31` `6-K` comparative is `HKD`, and `2025-06-30` `6-K` switches to `USD`.
   - `ytd_order = {"9m": 0, "6m": 1, "3m": 2}` (`#L1463`, `#L1594-L1601`) stores only one entry in `values_ytd`, overwriting `3m` with `9m`/`6m`; if prior-year `t-12` only has `3m`, `_compute_exact_ttm_flow` (`#L1419`: `pq_rec[0] != dur_bucket`) fails to match `3m` to `3m` (`sec_ttm_missing_prior_rows = 114`). (Note: where all components exist, `_compute_exact_ttm_flow` `FY_prior + YTD_cur - YTD_prior_q` is algebraically exact, including 52/53-week FYs via `-2 <= gap_cur <= 10` `#L1401` and `-10 <= gap_pq <= 10` `#L1422`; the `11` rows where `net_income_12m != sum(4 trailing 3m quarters)` all arise from comparative Q4 `10-Q` restatements differing from `10-K` `FY`.)
   - `real_2025_usd_public_float` (`#L3342-L3344`) deflates Q2 `EntityPublicFloat` at current `month` rather than `pf_row["period_end_month"]`, introducing up to **`12.09%`** CPI deflation error in the `>= 2009-01` SEC era (`2020-12 -> 2022-06`, affecting `110` Tier-1 and `8,288` Tier-2 rows with lag `> 12m`, max `18m`).

---

## Attack Angle 2: Causal Split Adjustment — **`[CONFIRMED_BUG]`**

### Confirmed Defects & Counterexamples
1. **Retroactive post-split share leakage via `pit_sh` fallback & Tier 1 (`stages/stage3_align.py#L3006-L3018`, `#L3141-L3181`, `#L4043`, `#L4189`):**
   - Under `mode="tier2_option_b"`, `_select_latest_shares_fundamental` (`#L3006-L3018`) falls back to `_select_latest_fundamental(..., mode=mode)` (no `filed_date` check!) whenever `pit_sh` (`filed_date <= target_month-31`) is empty. Under `mode="tier1_covering"`, it never filters `filed_date` at all (`#L3018`).
   - `_causal_split_adjusted_shares_at_month` (`#L3141`) only adjusts forward across `end_dt < eff <= month_cap` and **never un-adjusts (`sh / sf`)** when `filed_dt > month_cap` and a split occurred in `(month_cap, filed_dt]`.
   - **Empirical Tier 2 (`aligned_tier2_train.tsv`) counterexamples:** **`30` pre-split `buy_month`s across `2` US companies** (`21` with non-blank `real_2025_usd_mcap_fx`) select a post-split-filed `sh_row`:
     - Issuer A (`2010-08-31` `2.0x` split): `2009-12..2010-07` attaches `150.2M–151.3M` post-split shares (`filed 2010-11-03` / `2011-02-03`) against pre-split prices, inflating `2010-07` market cap to `$14.68B` (`b2m=0.129506`), then collapsing **`-54.2%`** to `$6.73B` (`b2m=0.282258`) in `2010-08` when `raw_close` halves!
     - Issuer B (`2010-09-03` `2.0x` split): `2009-09` attaches `72.13M` post-split shares (`filed 2010-11-02`, `b2m=0.198566`) before dropping `2x` to `36.31M` in `2010-06` once a pre-split `pit_sh` becomes available.
   - **Empirical Tier 1 (`aligned_tier1_train.tsv`) counterexamples:** **`86` pre-split months across `13` US companies** (`70` non-blank `mcap` months across all `13` companies) leak unreversed post-split shares across splits of `0.031x`, `0.0833x` (`1-for-12`), `0.1x` (`1-for-10`), `0.125x`, `0.3333x`, `1.221x`, `1.228x`, `1.253x`, `2.0x`, and `3.0x`. E.g., on a `2023-04-25` (`0.1x` reverse split) US issuer, `2023-01..2023-03` absorbs `4,973,088` post-split shares from `2023-05-01` `10-Q`, compressing `mcap` 10x and driving `earnings_yield` to `-9.18` / `-7.98` / `-9.86`; on a `2026-02-13` (`0.0833x`) FPI, `2025-08..2026-01` absorbs `1,935,996` post-split shares (`20-F` `filed 2026-04-24`), inflating `b2m` up to `14.758` (`10.487` in `2026-01`) before collapsing to `1.531` in `2026-02`.

2. **Additional bugs inside `_causal_split_adjusted_shares_at_month` & `share_issuance_12m` (`stages/stage3_align.py#L3161-L3179`, `#L4193-L4196`):**
   - `#L3161-L3162`: When `filed_dt >= s_d` and no prior `filed_date < s_d` share row exists (`not prev_cands`), `continue` assumes `sh` is already split-adjusted without corroboration.
   - `#L3168-L3171`: `p_mult` multiplies `prev_sh` for splits `prev_end < d0 < s_d` without verifying `prev_row["filed_date"] < d0`, double-counting any intermediate split already reflected in `prev_row`.
   - `#L3173`: `max(s_f, 1.0 / s_f) >= 1.15` bypasses restatement detection for `< 15%` stock splits/dividends and forces `mult *= s_f` (`#L3178`), double-adjusting small splits when `filed_dt >= s_d`.
   - `#L4193-L4196`: `share_issuance_12m` calls `_select_latest_shares_fundamental` at `buy_ym` and `buy_m12`, exposing it to asymmetric `pit_sh`/fallback vintage shifts and the `44`-row `#L1692` `filed_date` falsification (`L3149`).

---

## Attack Angle 3: FX Conversion & G1-21 3-Tier Deflation — **`[CONFIRMED_BUG]`**

### Confirmed Findings & Defects
1. **`EURO` IMF WEO CPI works, EXCEPT `PPPEX` lacks `EURO` (`core/deflation_stability.py#L21`, `imf_weo_PPPEX.json`):**
   - Verified on disk: `imf_weo_PCPIPCH.json` holds `"EURO"` (`1991–2031`, `41` years), so `CURRENCY_AREA_MAP["EUR"] = ("XM", "EURO")` populates `XM` IMF CPI (`macro_monthly_panel.tsv` has `187` Tier-3 pre-1990, `442` Tier-1 BIS `1990-01..2026-10`, `1` Tier-2 `2026-11`).
   - However, `imf_weo_PPPEX.json` contains `"DEU"` (`1980–2031`) and **no `"EURO"` key**, leaving `fixed_2025_ppp_per_usd = ""` (`None`) for `XM` (`EUR`) across all `971` months (safe only because `tradable_financial_level` anchors at `fixed_2025_fx_per_usd = 0.887208`, whereas `domestic_economic_level` for `EUR` would fall back to market FX).

2. **`2026-11` abrupt drop from `tier0`/`tier1` to `tier2_imf_cpi_interp` while validated `bls_direct` CPI goes unused (`stages/stage3_align.py#L2423-L2469` vs. `core/deflation_stability.py#L517-L524`):**
   - `bis_WS_LONG_CPI` ends at `2026-10` for `US`, `XM`, `HK`, `CN` (`2026-09` for `JP`), and is absent for `TW`. Although `stage3_align.py#L2427-L2469` parses and validates `bls_direct_2017_2026.json` (`CUSR0000SA0`, `CUUR0000SA0` through `2026-11`), unlike `deflation_stability.py#L520-524`, `stage3_align.py` **never splices `bls_direct` onto US deflation**!
   - As a result, in **`2026-11`**, `US` drops out of `tier0_usd_native` into `tier2_imf_cpi_interp` (`0.953874 -> 0.956387` reversal), and `XM` (`0.954229 -> 0.961136`, `+0.72%` jump), `HK`, and `CN` drop out of `tier1_bis_local_cpi` into `tier2_imf_cpi_interp`.

3. **Future-year & WEO-forecast leakage in `expand_annual_index_to_monthly_log_linear` (`core/deflation_stability.py#L204-L228`; `stages/stage3_align.py#L2545`):**
   - Mid-year log-linear interpolation (`k_lo + 0.5` to `k_hi + 0.5`) uses annual average `k_hi = Y + 1` inside H2 (`July–December`) of year `Y`. Because `imf_weo_PCPIPCH.json` includes projections through `2031`, all `TW` Tier-2 months in H2 of year `Y` (and `US`/`XM`/`HK`/`CN` in `2026-11`) embed year `Y+1` inflation (`period_end = (Y+1)-12 > buy_month`), including **`2027` IMF WEO forecasts** inside `2026-07..2026-11`.

4. **`_convert_stmt_amount_to_price_currency` (`stages/stage3_align.py#L3089-L3121`) vs. `L3342-L3344` & `L1496`:**
   - Stock vs. flow FX rates inside `_convert_stmt_amount_to_price_currency` (`L3106-3115`: period-end `ref_ym` for stocks vs. 12m trailing average ending at `ref_ym` for flows) match Plan v4 §10 rules and fail closed (`missing_stmt_fx_rate`) if FX is unavailable; the residual bug is upstream per-concept `USD` mixing (`L1496`) and deflating `public_float` at `month` instead of `pf_row["period_end_month"]` (`L3342-L3344`, up to `12.09%` error `>= 2009`).

---

## Attack Angle 4: Macro Fixes & Option B Alignment — **`[CONFIRMED_BUG]`**

### Confirmed Defects & Mixed Verdict on H.15 / BLS
1. **Fed H.15 `RIFLGFCM03_N.M` justification vs. `home_short_rate` basis splice (`stages/stage3_align.py#L2385-L2391`, `#L2644`, `#L2661`):**
   - **Standardization corroborated:** `RIFLGFCM03_N.M` (`543` rows, `1981-09..2026-11`, `max_abs_diff = 0.000000` vs. DBnomics, all `OBS_STATUS = A`) avoids splicing pre-1981-09 3M secondary-market discount yields (`RIFSGFSM03_N.M`, `971` rows `1946-01..2026-11`) onto 3M CMT (`1981-09+`), consistent with `Data Sources.md` and `Plan v4` §10 accuracy/comparability rules while preserving 100% of `1999–2026` `us_yield_curve_10y_3m`.
   - **`[CONFIRMED_BUG]` in `home_short_rate` / `home_yield_curve` (`#L2644`, `#L2661`):** Because `y3m` is empty before `1981-09`, `#L2644` falls back (`home_short = y3m if y3m is not None else cb_ser.get(ym)`), silently splicing **Effective Fed Funds (`16.83%` in `1981-08`, `home_yield_curve = -1.89%`)** directly onto **3M Treasury CMT (`15.61%` in `1981-09`, `home_yield_curve = -0.29%`)**.

2. **Option B wipes out lagging quarterly macro series in `2026-09..2026-11` (`stages/stage3_align.py#L2865-L2909`):**
   - `_select_macro_row_option_b` checks ONLY `q_row = macro_lookup.get((iso2, q_end_ym))` for the single most recent completed calendar quarter (`2026-09` for `buy_month in 2026-09..2026-11`), without falling back to the latest non-empty prior quarter `<= q_end_ym`.
   - Because `bis_credit_priv_gdp_adj_a`, `bis_credit_gap_adj_a`, `bis_dsr_priv`, `bis_spp_yoy_pct`, and `us_fed_dsr_pct` end at `2026-06` (`2026-Q2`), all `aligned_tier2_train.tsv` `h=1` rows drop from `30/170` populated in `2026-08` (`26` US + `4` non-US for BIS credit/SPP; `26` US for `us_fed_dsr_pct`) to **`0 / 170` across every single `2026-09`, `2026-10`, and `2026-11` buy month (`510` `h=1` rows wiped out)** — valid `2026-Q2` data available in August disappears in September.

3. **OECD CLI & Country GPR still broken for Euro Area (`XM`) (`core/stage4_parsers.py#L495-L497`, `#L679-L725`; `stages/stage3_align.py#L2533`):**
   - `oecd_stes_cli_multi.csv` contains `12` economies (`AU, BR, CA, CN, DE, GB, IN, JP, KR, MX, US, ZA`, ending `2026-11`), with **`0` `EA19`/`EA20` (`XM`) rows**; because `DE` is not in `CURRENCY_AREA_MAP`, all `791` German CLI months are dropped (`11` panel economies) and **`XM` has `0` `oecd_cli_index` rows**.
   - `stage3_align.py#L2533` queries `f"GPRC_{iso3}"` = `"GPRC_EURO"` for `XM` (`EUR`) and `"GPRC_SGP"` for `SG`; neither column exists in `gpr_caldara_iacoviello.xls` (which has `GPRC_DEU`, `GPRC_FRA`, `GPRC_ITA`, etc.), leaving **`XM` with `0 / 503` `gpr_home_country_index` months**.

4. **BLS Direct v1 benchmark-revision splice, Welch-Goyal cutoff, Option B & Tier-1 masks (`stages/stage3_align.py#L2440-L2469`, `#L2860-L2937`, `#L4003-L4004`):**
   - Overwriting `{**us_payrolls, **bls_dir_map}` (`#L2468`) places BLS benchmark-revised `2017-01..2025-01` payrolls (`-801.0k` / `-0.5036%` revision at `2025-01`) alongside unrevised `<= 2016-12` DBnomics payrolls (`2017-01` itself had `0.0` diff, while `LNS14000000` YoY shifted up to `2.9161 pp` at `2021-11`).
   - `welch_goyal_data.xlsx` ends at `2025-12` (blank in `2026-01..2026-11`). Option B (`#L2859-2937`) passes literal `period_end <= buy_month` (`0` violations on `macro_input_period_end`), ignoring publication lags per Plan v4 Rule `Option B` (note Dec `buy_month` `YYYY-12` receives full-year IMF WEO annuals ending `YYYY-12`, and H2 `TW` Tier-2 deflation leaks year `Y+1` via Angle 3). As in Angle 1, `macro_tier1_masked_2018`/`2022` are unmasked in cell values (though `0` Tier-1 rows trigger `macro_tier1_masked_2018` in current data).

---

## Attack Angle 5: Allocation Math (`core/precollection_and_ablation_diagnostics.py`) — **`[CONFIRMED_BUG]`**

### 1. Quota DP Stopping Distribution (`#L403-L452`) — **`[CORROBORATED_CLEAN]`**
- Independent DP recomputation matches `compute_adaptive_quota_stopping_distribution` exactly at `p = 16/36`, `daily_cap = 24`:
  - `n=18`: `expected_k = 16.0808`, `prob_all_queued_fit = 0.157936`, `PMF sum = 1.000000000000`.
  - `n=24`: `expected_k = 16.1361`, `prob_all_queued_fit = 0.0`, `PMF sum = 1.000000000000`.
- The `used + 2 > cap` stopping condition (`#L431`) accurately reflects `stages/stage4_scale_up.py#L1515-L1516` and `stages/stage3_lock_and_fetch.py#L1122-L1125`, which pre-compute `needed = (1 if need_adj else 0) + (1 if need_spl else 0) = 2` before fetching `adj`.

### 2. `US8_SEC_ALIGNED_FAMILIES` & `count_us8_sec_aligned_families_in_window` (`#L1004-L1087`, `#L1415-L1422`) — **`[CONFIRMED_BUG]`**
- Audited against `aligned_tier2_train.tsv` across all open US train company-quadrant pairs (`h=1`): **`68` mismatches** (`pred_fams` vs. `actual_any_fams` or `actual_min_fams < 8`), including **`3` false `8/8` predictions** and **`3` false `< 8` predictions**:
  1. **Ignores 18m alignment with price window (`0/8` actual vs. `8/8` predicted):** A US train entity whose SEC history ended `2024-04-15` (`> 18m` stale during its `9` Tier-2 `h=1` rows in `2026-03..2026-11`) receives **`8/8`** from `count_us8_sec_aligned_families_in_window` in both `Q3_18` and `Q3_22`, despite **`0/8`** aligned families existing in `aligned_tier2_train.tsv`.
  2. **Broken `profitability` threshold (`#L1059`):** `prof_n >= min(2, max(1, len(core_recs)))` marks an issuer with `3` `core_statement` rows (`prof_n = 1` profitability-bearing + `2` BS/non-profitability) as **`7/8` (`profitability=False`)** in `Q1_18` and `Q1_22`, even though `aligned_tier2_train.tsv` populates **`8/8`** families across its `8` rows.
  3. **Inconsistent `filed_date` vs. Option B (`#L1420` vs. `#L2958`) & 12m vs. 18m lookback (`#L1416`):** `#L1420` filters `(rec.get("filed_date","") or "") <= hi`, scoring a `2016+`-filing issuer **`0/8`** in `Q1_18`, whereas Option B ignores statement `filed_date` and populates **`8/8`** in `aligned_tier2_train.tsv` (`211` `Q1_18` rows). Also `#L1072-1085` ignore `sec_xbrl_shares_scale_anomaly`, `currency_mismatch_in_ratio`, and `missing_stmt_fx_rate`.

### 3. `compute_plan53_empirical_bayes_sh_allocation` (`#L455-L548`) vs. Plan §5.3 — **`[CONFIRMED_BUG]`**
- **Wrong $c_h$ (`#L518`):** Hardcodes `c_h = 1.0` for `TW` vs. `2.0` for `US`, contradicting `run_stratum_targeting_and_balance_audit` (`#L633-L645`, where TW `FMSRFK` requires `~10–23` yearly HTTP requests per company) as well as quota cost (`0` AV quota for TW vs. `24 req/day` cap for US).
- **Wrong $S_h$ (`#L456-L485`):** Computes outcome dispersion $\sqrt{\text{Var}(m) + \text{Var}(w)}$ (`grand_median_s_raw = 0.067855`, `4.8205x` ratio across `7` multi-obs strata dominated by `n_obs = 2` in `S14_rest`) instead of Plan §5.3's (`Plan v4 §5.3#L445`) median **per-company excess-gain spread** across non-set-aside measure families.
- **Omitted `n_h >= 30` floor (`Plan v4#L447` vs. `#L513-L539`):** Unconstrained proportional shares assign `< 30` companies (at `B=375`) to **`25/26` strata (`alpha=0, 0.5`)** and **`24/26` (`alpha=1`)** (`us_target_share_eb_sh = 0.823432` on `pool_train_3a` vs. `0.823050` on `pool_frame_3a`).

### 4. `frame_effective_n` vs. `core8_pool_aware_keys` (`#L365-L400`, `#L1838-L1847`) — **`[UNVERIFIED_CONCERN]`** *(Minor Pareto-objective omission)*
- `_compute_kish_from_stratum_counts` (`#L365-L400`) accurately computes `n_eff_kish = 54.6102`, `covered_pool_share = 0.432860`, and `frame_effective_n = 23.6386` (open Q1 train 3a; `23.6777` frame 3a; `24.3584` train 3b). However, `core8_pool_aware_pareto_objectives_all_maximized` (`#L1838-L1847`) includes only `q1_pool` (`Q1_18`) and `q3_pool` (`Q3_18`), omitting `Q1_22`/`Q3_22` pool coverage and omitting `avg4Q_frame_eff_n` / `min4Q_frame_eff_n` directly as objectives.
