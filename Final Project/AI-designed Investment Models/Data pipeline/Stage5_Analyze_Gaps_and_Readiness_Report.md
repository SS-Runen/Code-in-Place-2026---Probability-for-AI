# Stage 5 `analyze-gaps` & Modeling Readiness Report (Pre-D-02 v2)

> **Stage 4 Status:** **CLOSED** at local commit `f12cd60` (Entry `250`, `opening_ledger.tsv` row `7`, `STAGE4_CLOSED_ENTER_STAGE5`).  
> **Stage 5 Hard-Stop Boundary (STRICTLY ENFORCED):** This report covers ONLY `analyze-gaps` diagnostics on open `Q1_18` (`<= 2018-12`, `train_company`) values plus value-free multi-quadrant/sealed availability counts under the locked Option `2A` screening baseline (`Student-t(m) + Hurdle-LogNormal(w)`, `Option 3a` `S05 = 161/204` primary + `211/264` sensitivity).  
> - `d02_v2_preregistration_created = False`  
> - `stage5_evaluate_value_executed = False`  
> - `predictive_model_designed = False`  
> - `post_2018_value_rows_stored = 0` (`G1-17` `2019–2022` values remain closed)  
> - `locked_test_rows_read = 0` (`Q2`/`Q4` raw price directories remain strictly sealed)  
> - `requests_sent = 0`  
>
> Machine-verifiable sources (`0`-diff strict replay via `run_data_pipeline.py --segments replay-run --strict`; `snapshot_replay_match = yes`):  
> - `Data pipeline/Replication snapshots/stage5_analyze_gaps_report.json`  
> - `Data pipeline/Replication snapshots/stage5_exploration_and_set_aside_register.tsv`

---

## 1. Stage 4 Closure & Scope Summary

At Stage 4 close (`213` aligned open training companies = `177` TW + `36` US; `35,138` Tier-1 rows; `140,552` Tier-2 rows across `h = {1, 12, 36, 60}`; `116/116` protected scarce-quota Tier-1 backups intact; `0` locked-test companies aligned):

- **Open `Q1_18` (`<= 2018-12`, `h=1`, `observed_full_month`):** **`168` companies** (`137` TW + `31` US), **`20,349` company-month pairs** out of `20,836` in-role pairs (`20,349 / 20,972` Tier-1 rows), Kish `n_eff` = **`54.6102`** under Option `3a` (`55.8813` under Option `3b`), covered feasible pool share = **`43.29%`** across **`7` covered strata** (`S00`, `S02`, `S03`, `S04`, `S05`, `S09`, `S14`), and **`228` back-to-back months**.
- **23 Candidate Families (`12` Stage 3 + `11` Stage 4 + `3` Built-In Controls):** **`15 / 23`** families already meet `n >= 30` companies in open `Q1_18 h=1`; **`8 / 23`** remain `< 30` due to the external US/OECD `24 req/day` Alpha Vantage cap (`19–28` US/SEC/Treasury/OECD companies).
- **Stage 5 Multi-Quadrant & Sealed Readiness:** All four open quadrants (`Q1_18`, `Q3_18`, `Q1_22`, `Q3_22`) hold `n_eff = 47.88–54.61` at `h=1`; sealed `Q2`/`Q4` metadata manifests confirm **`263/263`** TW (`TW-Test-A`, `223/223` strict `TW-Test-B`) and **`15`** complete US `locked_test_company` entities with **`21.29–24.86`** Kish `n_eff` (`TW-Test-A`).

---

## 2. Plan Section 6: Completeness, Accuracy & Precision

### 2.1 Open-Side Multi-Quadrant & Horizon Coverage (Value-Free Outside `Q1_18`)

| Quadrant | Cutoff | Data Mode | Tier 1 Obs / Tot (Cos; `n_eff` 3a) | Tier 2 `h=1` Obs / Tot (Cos: TW/US; b2b; `n_eff` 3a / 3b; delist; fam>=30) | Tier 2 `h=12` Obs / Tot (Cos; b2b; `n_eff` 3a; delist) | Tier 2 `h=36` Obs / Tot (Cos; b2b; `n_eff` 3a; delist) | Tier 2 `h=60` Obs / Tot (Cos; b2b; `n_eff` 3a; delist) |
|---|---|---|---|---|---|---|---|
| `Q1_18` | `2018-12` | Open values | `20,349 / 20,972` (`168`; `54.6102`) | `20,349 / 20,836` (`168`: `137`/`31`; `228`; `54.6102` / `55.8813`; `33` [`0.16%`]; `15/23`) | `18,540 / 19,369` (`159`; `19`; `50.0602`; `354` [`1.83%`]) | `15,006 / 16,213` (`143`; `6`; `45.0616`; `762` [`4.70%`]) | `11,812 / 13,104` (`127`; `3`; `43.0986`; `884` [`6.75%`]) |
| `Q3_18` | `2018-12` | Counts only (`G1-17`) | `13,987 / 14,166` (`179`; `51.2962`) | `13,852 / 14,166` (`179`: `145`/`34`; `94`; `51.2962` / `51.9451`; `8` [`0.06%`]; `15/23`) | `11,913 / 14,166` (`176`; `7`; `50.1321`; `85` [`0.60%`]) | `8,041 / 14,166` (`150`; `2`; `47.4547`; `191` [`1.35%`]) | `4,615 / 14,166` (`139`; `1`; `42.6520`; `189` [`1.33%`]) |
| `Q1_22` | `2022-12` | Counts only (`G1-17`) | `27,055 / 27,756` (`184`; `53.9857`) | `27,055 / 27,611` (`184`: `152`/`32`; `276`; `53.9857` / `55.1935`; `39` [`0.14%`]; `15/23`) | `25,054 / 26,022` (`176`; `23`; `51.3395`; `429` [`1.65%`]) | `21,074 / 22,626` (`161`; `7`; `51.7575`; `1,028` [`4.54%`]) | `0 / 0` (`h=60` crosses `2026-11`) |
| `Q3_22` | `2022-12` | Counts only (`G1-17`) | `7,281 / 7,382` (`174`; `47.8762`) | `7,136 / 7,382` (`174`: `141`/`33`; `46`; `47.8762` / `47.0009`; `2` [`0.03%`]; `15/23`) | `5,279 / 7,382` (`169`; `3`; `44.4914`; `24` [`0.33%`]) | `1,546 / 7,382` (`144`; `1`; `42.0030`; `22` [`0.30%`]) | `0 / 0` (`h=60` crosses `2026-11`) |

- **Section 7.5 Composite Scopes (`Q1_18` -> `Q3_18` `h=1`):**
  - `stage3_global_tw_us_scope` (`4` core cross-market families): **`158`** -> **`173`** companies.
  - `stage4_cross_market_macro_overlap`: **`164`** -> **`169`** companies.
  - `stage3_us_sec_covered_scope`: **`13`** (`Q1_18`) -> **`14`** (`Q3_18`), still below the `>= 15` floor (`stage3_us_sec_covered_passes_15 = False`); while **`24`** (`Q1_18`) -> **`30`** (`Q3_18`) US companies carry at least `8/8` aligned SEC fundamental families across some window.
- **`Q1_18` Usable Entries by Buy Year (`h=1` / `h=12` / `h=36` / `h=60`):**
  - `1999–2003` (US-only pre-TWSE `FMSRFK`): `12, 147, 162, 167, 166` rows/yr (`h=1`).
  - `2004–2009` (`FMSRFK` TWSE joins `2004-01`): `1,118, 1,121, 1,115, 1,127, 1,114, 1,163` rows/yr (`h=1`).
  - `2010–2018`: `1,221, 1,305, 1,368, 1,432, 1,503, 1,548, 1,547, 1,563, 1,450` rows/yr (`h=1`; `2018` slightly lower `1,450` only because `2018-12` buy cannot finish `h=1` before `2018-12`).
- **Macro Panel Completeness (`22` Economies, `1946-01..2026-11`):** Every economy covers all **`971 / 971`** months (`100.0%`, `longest_gap_months = 0`), with `74` populated macro columns for `US`, `44` for `TW`, `32–41` for major FPI markets, and `13` for tax-domicile jurisdictions (`BM`, `KY`).

### 2.2 Sealed `Q2`/`Q4` Locked-Test Metadata-Only Coverage (`0` Price Reads)

- **Bookkeeping Counts on Disk:** TW **`263`** entities (`244` `complete`, `19` `partial` in boundary listing years); US **`15`** `complete` (`120` `pending` capped by `25 req/day` free AV limit).
- **`TW-Test-A` (`263` TW + `15` US):**
  - `Q2_18`: `221` TW + `12` US (`n_eff_3a = 22.2721`, `3b = 22.7281`, `covered_pool_share_3a = 41.08%`, `6` strata)
  - `Q4_18`: `231` TW + `15` US (`n_eff_3a = 24.8606`, `3b = 25.2794`, `covered_pool_share_3a = 46.88%`, `8` strata)
  - `Q2_22`: `242` TW + `13` US (`n_eff_3a = 24.2553`, `3b = 24.7507`, `41.08%`, `6` strata)
  - `Q4_22`: `220` TW + `13` US (`n_eff_3a = 21.2852`, `3b = 21.4927`, `46.88%`, `8` strata)
- **`TW-Test-B` (`223` strict subset + `15` US):**
  - `Q2_18`: `194` TW + `12` US (`n_eff_3a = 22.2274`, `3b = 22.6825`)
  - `Q4_18`: `192` TW + `15` US (`n_eff_3a = 24.8331`, `3b = 25.2515`)
  - `Q2_22`: `207` TW + `13` US (`n_eff_3a = 24.2110`, `3b = 24.7056`)
  - `Q4_22`: `181` TW + `13` US (`n_eff_3a = 21.2651`, `3b = 21.4726`)
  - **Key readiness implication:** Locked-test `n_eff < 30` across all 4 quadrants (`21.27–24.86`) because only `15` US locked-test companies were affordable within free AV Day 2 quota. Stage 6 confirmatory power will reflect this pre-known US test ceiling.

### 2.3 Accuracy, Schema Integrity & Precision Contracts

- **Parser & Schema Audits (`align_entries_summary.json`):** `macro_schema_mismatch_count = 0`, `tw_mi_taiex_header_mismatches = 0`, `twt49u_json_parse_errors = 0`, `sec_currency_mismatch_blocked = 0`, `s9_filer_status_diff_2018 = 0`, `s9_filer_status_diff_2022 = 0`, `locked_test_companies_aligned = 0`.
- **Causal & Quality Filters Applied:** `5,538` non-FY annual flows, `1,290` comparative future concepts, `173` invalid-span quarterly buckets, `107` short-WAVG share rows, `46` missing-start flow rows rejected; `1,239` exact GAAP TTM quarterly rows built; `30` causal split-share adjustments and `28` `>= 50x` US share-scale anomalies flagged; `378` TW negative-turnover rows nulled and `378` negative VWAPs repaired; `5,747` TW `BWIBBU_d` non-positive P/E rows kept explicitly blank; `5` BLS-direct vs DBnomics overlapping series (`96` months `2017–2024`) verified within rounding tolerance (`0.0000–0.0263` max rel diff).
- **Precision (`Stage 2` Census):** `37 / 37` datasets have validated `unit_record_valid = yes` (`18` monthly, `8` quarterly, `8` annual, `3` daily), exact `10-K/10-Q/20-F` `period_start..period_end` and `filed_date <= buy_month-31` PIT gating in Tier 2, and exact month-end `BWIBBU_d`/`MI_INDEX`/`FMSRFK` dates in TW.
- **Reason-Code Provenance (`140,552` Tier-2 / `35,138` Tier-1 rows):** Zero `macro_missing_reason` failures (`100%` matched); `1,650` Tier-1 / `9,932` Tier-2 US `not_reported` SEC fundamentals, `382` / `1,528` TW `twse_historical_fundamentals_unavailable`, `736` `missing_adr_ratio`, `1,616` `missing_fmsrfk_turnover_shares`, `248` `negative_book_equity`, `64` Tier-2 `sec_xbrl_shares_scale_anomaly`, `60` `zero_or_neg_revenue`, `16` `negative_da`, `16` `sec_lt_debt_exceeds_liabilities`, `28` `sec_st_debt_exceeds_current_liabilities`.

---

## 3. Plan Section 6: Skew, Balance & Missingness Structure

### 3.1 Stratum Representation (`7` Covered vs `19` Uncovered Out of `26` Strata)

| Stratum (`Q1_18 h=1` Covered) | Exchange | Obs Cos (`n`) | Sample Share | Pool `3a` (Share) | Pool `3b` | `IPW Weight (3a)` | Meets `n >= 30` |
|---|---|---|---|---|---|---|---|
| `S00_very_complete` | `US` | `27` | `16.07%` | `2,639` (`28.39%`) | `2,639` | `97.74` | `False` (`27 < 30`) |
| `S02_rest|TW|active|2000_2009` | `TW` | `34` | `20.24%` | `289` (`3.11%`) | `289` | `8.50` | `True` |
| `S03_rest|TW|active|2010_on` | `TW` | `32` | `19.05%` | `338` (`3.64%`) | `338` | `10.56` | `True` |
| `S04_rest|TW|active|pre_2000` | `TW` | `34` | `20.24%` | `251` (`2.70%`) | `251` | `7.38` | `True` |
| `S05_rest|TW|delisted` | `TW` | `37` | `22.02%` | `161` (`1.73%`) | `211` | `4.35` | `True` |
| `S09_rest|US|FPI|delisted` | `US` | `2` | `1.19%` | `182` (`1.96%`) | `182` | `91.00` | `False` |
| `S14_rest|US|dom|sec=yes|active|2000_2009` | `US` | `2` | `1.19%` | `163` (`1.75%`) | `163` | `81.50` | `False` |
| **Remaining `19` US Strata (Uncovered in `Q1_18`)** | `US` | `0` | `0.00%` | **`5,271` (`56.71%`)** | `5,271` | undefined | `False` |

Notice the `22.4×` weight ratio between US `S00_very_complete` (`97.74`) and TW `S05_rest` (`4.35`), plus **`56.71%`** (`5,271 / 9,294` train pool) residing in `19` unsampled US strata (`S06–S25`, `S12` etc. absent pre-2018 or queued post-Day-1).

### 3.2 Sample-vs-Frame Binary Balance (`SMD`, Option `3a` Primary / `3b` Sensitivity)

- **Unweighted imbalances (`|SMD| > 0.1`): `10 / 10`** attributes; **IPW Option `3a`: `9 / 10`** (Option `3b`: `8 / 10`):
  - `exchange_is_TW`: sample `81.55%` -> IPW `25.83%` vs frame `11.20%` (`SMD_unw = +1.9898`, **`SMD_ipw = +0.3833`**).
  - `is_active`: sample `75.60%` -> IPW `86.61%` vs frame `62.71%` (`SMD_ipw = +0.5717`); `is_delisted` `SMD_ipw = -0.5717`.
  - `sec_tagged_reporter`: sample `18.45%` -> IPW **`74.17%`** vs frame `69.47%` (`SMD_unw = -1.1982`, **`SMD_ipw = +0.1047`** — nearly balanced under IPW!).
  - `listing_pre_2000` (`SMD_ipw = +0.3489`), `listing_2000_2009` (`+0.2547`), `listing_2010_on` (`-0.6008` because `S12`/`S13`/`S16` US 2010+ active strata are unsampled), `domestic_filer` (`+0.4566`), `foreign_filer` (**`-0.0872` — balanced `< 0.1`**!).

### 3.3 Entry Composition & Missingness Correlations (`Q1_18 h=1`, `20,349` Rows)

- **Jurisdiction / Home Economy / Era / Industry:** `77.36%` TW (`15,743` rows) vs `22.64%` US (`4,606` rows: `4,157` US domestic + `233` `XM` + `175` `BM` + `41` `CA`); `63.58%` `2010s`, `36.37%` `2000s`, `0.06%` `1999`; `44` distinct known 2-digit SIC codes (`unknown` `12.04%` = TW delisted/historical, `28` `8.26%`, `24` `6.83%`, `25` `6.56%`, `26` `4.72%`).
- **Strong Structural Missingness Correlations (Non-MCAR):**
  - `miss_sec_fund` (`operating_margin`): **`91.59%`** overall (`100%` TW, `62.85%` US, **`100%` pre-2009** vs `87.87%` in `2009–2018`; `r(TW) = +0.5602`, `r(2009+) = -0.2017`).
  - `miss_bwibbu_val` (`book_to_market`): `22.18%` overall (`12.21%` TW, `56.25%` US, `52.47%` pre-2009 vs `8.75%` `2009–2018`; `r(2009+) = -0.4855`, `r(TW) = -0.4436`).
  - `miss_earnings_yield`: `38.10%` overall (`32.22%` TW [suppressed P/E <= 0], `58.16%` US, `64.41%` pre-2009 vs `26.43%` `2009–2018`).
  - `miss_oecd_cli` (`79.37%`), `miss_cbpol_rate` (`78.22%`), `miss_credit_priv` (`78.22%`): **`100%` TW missing** vs `3.8%–8.9%` US (`r(TW) = +0.9425` to `+0.9754`).
  - `miss_home_credit_spread` (`2.50%`) and `miss_div_yield` (`8.60%`, mostly `pre_2009 = 18.37%` -> `2009_2018 = 4.26%`) have nearly symmetric cross-market coverage.

---

## 4. Plan Section 7.3 Zero-Cost Replays & Transfer Checks (`Option 2A`)

### 4.1 Survivor Replay (`2010–2018` Open `Q1`)

- **`all_2010_2018_unbiased` (`154` cos, `12,937` rows, `27` delisted cos):** `mean(m) = -0.00027`, `mean(w) = 0.15125`, baseline TB IPW Score = **`0.94497`**.
- **`drop_delisted_le_2018` (`135` cos, `11,934` rows, `-19` cos / `-1,003` rows):** baseline Score inflated **`+0.00854`** (`0.95352`), positive-control gain inflated **`+0.02190`**.
- **`drop_all_delisted_2026_survivor_bias` (`127` cos, `11,245` rows, `-27` cos / `-1,692` rows):** `mean(m)` shifts **`+0.00060`**, `mean(w)` shrinks **`-0.00301`** (narrower ranges), baseline Score falsely inflates **`+0.01467`** (`0.95964`), `lag1_w_gap` positive-control gain inflates **`+0.04248`**, and `shares_payouts_primary` shifts `-0.00612`.
- **Conclusion:** Retaining post-2004 delisted entities (`S05` / US `S09`) is empirically indispensable; naive survivor filtering materially flatters log-likelihood scores and widens positive-control artifact gaps.

### 4.2 Completeness Replay (`S00_very_complete` Masked to Non-VC Patterns)

- `s00_unmasked_option2a` (`27` cos, `4,211` rows): baseline TB Score = **`0.8083`** (`m MAE = 6.305%`), `lag1_w_gap` gain = **`+0.0832`**, `shares_payouts_alt_rank` = **`+0.0088`**, `gov_debt_gdp_primary` = **`+0.0076`**, `shares_payouts_primary` (unranked US `div_yield`) = **`-0.0259`**.
- **Deterministic Non-VC Masking on `S00` (`s00_masked_to_tw_non_vc` / `s00_masked_to_us_non_vc`):** Under TW non-VC missingness (`100%` SEC missing, slightly sparser `pre_2009` dividends `20.56%` vs `11.85%`) and US non-VC missingness, core benchmark gains hold steadily (`lag1_w_gap = +0.0853 / +0.0842`, `shares_payouts_alt_rank = +0.0092 / +0.0094`, `gov_debt_gdp_primary = +0.0076 / +0.0076`). Note that `observed_us_non_vc_option2a` itself (`4` cos, `395` rows) has baseline **`0.5693`** (`MAE = 7.590%`) and unstable small-sample negative CV gains (`lag1_w_gap = -0.0843`), underscoring why `n=4` non-VC US cannot stand alone without hierarchical shrinkage.

### 4.3 Jurisdiction Mapping Test (`home_economy_macro` vs Listing `US` Macro, Small-N Descriptive)

- **Scope (`status = descriptive_small_n_fpi_diagnostic`):** Strictly `4` US-listed non-US FPI training companies (`449` `Q1_18 h=1` rows: `2` `XM` [`233` rows], `1` `BM` [`175` rows], `1` `CA` [`41` rows]) — **zero formal inference**.
- **Coverage Drop Under `G1-21` `home_economy_macro`:** Because `BM` has `13` populated macro columns and `XM` lacks US-style home monetary series, home macro coverage on FPI rows is `274/449` (`61.0%`) for `imf_cpi` / `cbpol_rate` / `imf_gov_debt_gdp` / `imf_current_account_gdp`, `41/449` (`9.1%`) for `oecd_cli` / `gpr_home_country_index` / `bis_dsr`, and `0/449` (`0.0%`) for `home_m2_12m_pct` / `home_credit_spread` / `home_cb_balance_sheet_12m_pct` / `kf_home_*`, versus `97.3%–100.0%` (`89.5%` CB balance sheet) under `listing_exchange_US_macro`. On common observed rows (`3` cos, `262–274` rows), `gov_debt_gdp` differed `+0.0084` (`home > US`), while `inflation` (`-0.0527`) and `housing_trade_money_fx` (`-0.1803`) favored US macro (purely descriptive on `3` firms).
- **Readiness Note:** `G1-21` causal `home_economy_macro` remains the canonical baseline rule, with FPI listing-US sensitivity preserved as a post-screening check rather than mixed ad-hoc during primary confirmatory scoring.

### 4.4 Leave-One-Stratum-Out (`LOSO`) Transfer & `G1-23` Grid-Bayes Coverage (`>= 20` Cos/Stratum)

Across the `5` strata with `>= 20` open `Q1_18` companies (`S00`, `S02`, `S03`, `S04`, `S05`):

| Held-Out Stratum | Held Cos / Rows | Baseline Joint Score | `m` Calib Verdict (`50%` / `90%` / `95%`) | `w > 0` Calib Verdict (`95%`) | Obs `p(w=0)` / Pred `p0` | Out-of-Stratum Gain `lag1_w_gap` / `div_alt_rank` |
|---|---|---|---|---|---|---|
| `S00_very_complete` | `27 / 4,211` | `0.8111` | **`overconfident`** (`47.0% / 87.5% / 92.8%`) | `calibrated` (`94.0%`) | `0.0000 / 0.0003` | `+0.0769` / `+0.0142` |
| `S02` (TW `2000_2009`) | `34 / 5,561` | `0.9661` | `calibrated` (`50.3% / 89.9% / 95.2%`) | `underconfident` (`96.2%`) | `0.0002 / 0.0002` | `+0.0531` / `+0.0236` |
| `S03` (TW `2010_on`) | `32 / 1,778` | `1.0770` | `underconfident` (`54.0% / 93.5% / 96.7%`) | `underconfident` (`97.5%`) | `0.0000 / 0.0002` | `+0.0450` / `+0.0148` |
| `S04` (TW `pre_2000`) | `34 / 5,953` | `0.9935` | `underconfident` (`55.2% / 91.8% / 96.3%`) | `overconfident` (`93.3%`) | `0.0005 / 0.0001` | `+0.0605` / `+0.0189` |
| `S05` (TW delisted) | `37 / 2,451` | `0.7606` | **`overconfident`** (`42.7% / 85.2% / 92.3%`) | `calibrated` (`93.6%`) | `0.0000 / 0.0003` | `+0.0404` / `+0.0004` |

- **`G1-23` Adaptive Grid-Bayes (`tau` half-normal `0.88`) `90%` Predictive Interval (`PI`) Leave-One-Out (`LOO`) Transfer (`5/5` Strata Inside `90%` `PI` Across All `4` Benchmarks; each held-out stratum's observed gain is tested against the hierarchical posterior predictive distribution fitted on the remaining `4` strata):**
  - `lag1_w_gap`: `mu = +0.05601`, `tau = 0.02863`, `5/5` Leave-One-Out (`LOO`) inside `90%` Predictive Interval (`PI`).
  - `shares_payouts_alt_rank`: `mu = +0.01739`, `tau = 0.00675`, `5/5` `LOO` inside `90%` `PI`.
  - `gov_debt_gdp_primary`: `mu = +0.00723`, `tau = 0.01387`, `5/5` `LOO` inside `90%` `PI`.
  - `inflation_primary`: `mu = -0.00386`, `tau = 0.00537`, `5/5` `LOO` inside `90%` `PI`.

---

## 5. Pre-Modeling Data Quality & Structural Hazard Stress-Test Audit

Cross-checking all `20,349` open `Q1_18 h=1` rows (`0` duplicate keys, `0` target/horizon/causal invariant violations across `h={1,12,36,60}` and Tier 1, `0` non-finite floats across `21,362` macro rows, and verified unadjusted Alpha Vantage `7. dividend amount` matching `SPLITS` events) confirmed **zero remaining pipeline parsing/unit/formula bugs**. However, **`compute_cross_market_confounding_and_asymmetry_audit()`** isolated **six genuine structural data hazards** that will distort naive Stage 5+ screening or predictive models unless addressed in `d02_preregistration_v2.json` and model architecture design:

### 5.1 Hazard #1 — Severe Cross-Market Exchange Confounding in Shared Macro Levels

Seven shared macro columns correlate strongly with `is_TW` (`|r| = 0.652–0.955`), three with **completely disjoint TW vs US support**:

| Shared Column | `r(col, is_TW)` | Disjoint Ranges? | TW Range `[min, p50, max]` | US Range `[min, p50, max]` |
|---|---|---|---|---|
| `imf_gov_revenue_gdp` | **`-0.9547`** | **`True`** | `[15.05, 16.09, 18.43]` | `[28.22, 30.85, 47.02]` |
| `imf_gdp_per_capita_usd` | **`-0.9262`** | `False` | `[14,041, 20,839, 25,102]` | `[19,630, 48,471, 60,293]` |
| `imf_gov_debt_gdp` | **`-0.9187`** | **`True`** | `[32.1, 35.9, 39.2]` | `[53.5, 95.7, 107.5]` |
| `imf_current_account_gdp` | **`+0.8803`** | **`True`** | `[4.0, 8.9, 14.0]` | `[-5.8, -2.7, 3.3]` |
| `gpr_home_country_index` | **`-0.8497`** | `False` | `[0.000, 0.026, 0.209]` | `[0.057, 2.043, 13.229]` |
| `home_10y_yield` | **`-0.6949`** | `False` | `[0.66, 1.47, 2.97]` | `[0.611, 3.000, 6.66]` |
| `imf_gov_balance_gdp` | **`+0.6522`** | `False` | `[-4.3, -0.9, 0.1]` | `[-13.2, -4.4, 0.2]` |

- **Ad-Hoc Open-`Q1_18` Hazard Stress Test (`folds 1–3` [`101` cos, `13,064` rows] -> `folds 4–5` [`67` cos, `7,285` rows], Option `2A`):**
  - **`imf_gov_debt_gdp`:** Pooled `raw_level_only` gives **`+0.00093`** (`< is_tw_only = +0.00342`), whereas **`within_economy_z_only = +0.01008`** (`10.8×` larger!) and `is_tw + within_economy_z = +0.01386` (**`+0.01044` net of exchange**).
  - **`imf_current_account_gdp`:** `is_tw_only = +0.00456`, `raw_level_only = +0.01212`, `within_economy_z_only = +0.01023`, **`is_tw + within_economy_z = +0.01466`** (**`+0.01011` net of exchange**).
  - **`gpr_home_country_index`:** `is_tw_only = +0.00415` exceeds `raw_level_only = +0.00324` (`r = -0.850` makes raw GPR act mainly as an inferior US/TW proxy!), leaving **`+0.00014` net of exchange** (`is_tw + within_economy_z = +0.00429`).
- **Implication (`W6 Alignment. Beyond PAI.ipynb` Cells 8–9):** A pooled linear/GLM screening or prediction model fed raw cross-market macro levels without an exchange/stratum intercept or within-economy de-meaning will mistake baseline Taiwan-vs.-US stock-price range volatility differences (`mean w_gap = 0.2095` US [`sd = 0.1771`] vs. `0.1661` TW [`sd = 0.1104`]; `sd(m_direction) = 0.1011` US vs. `0.0796` TW; unweighted Pearson / point-biserial `|r| = 0.652–0.955` across the `7` macro series above) for fiscal/geopolitical effects on stock prices.
- **Resolved Student Decision (Entry `252`, `2026-12-16` — pure within-economy z-scoring without any exchange flag):** To isolate true within-economy macro relationships and prevent both linear and nonlinear models from tailoring parameters to the Taiwan-vs.-US exchange label, the student locked **pure within-economy z-scoring** (`z = (x - mean_train(economy)) / sd_train(economy)` fitted strictly on training-fold / pre-cutoff economy macro history from `macro_monthly_panel.tsv` inside isolated `model_preprocessed/<model_id>/`) **with no exchange/jurisdiction indicator (`is_TW` omitted) and no splitting into country-suffixed columns** (`imf_gov_revenue_gdp_tw` / `*_us`) as the primary preprocessing rule for shared cross-market macroeconomic level indicators (`referenced as refined option D3-A1 in the 2026-12-16 review`). **Exact pre-cutoff `macro_monthly_panel.tsv` upstream data sources (`<= 2018-12`, all `22` panel economies):** IMF WEO (`imf_sdmx`, `raw/stage2_measures/imf_weo_*.json`: **`20/22`** economies `AR, AU, BR, CA, CH, CL, CN, GB, HK, IL, IN, JP, KR, MX, MY, SG, TW, US, XM, ZA` for `imf_gov_debt_gdp`, `imf_gov_revenue_gdp`, `imf_gov_balance_gdp`, `imf_current_account_gdp`, `imf_gdp_per_capita_usd`; `BM`/`KY` absent), BIS Bulk (`bis_bulk`, `raw/stage2_measures/bis_WS_TC_csv_col.zip`, `bis_WS_CREDIT_GAP_csv_col.zip`, `bis_WS_DSR_csv_col.zip`: **`19/22`** excluding `TW, BM, KY` for `bis_credit_priv_gdp_adj_a` & `bis_credit_gap_adj_a`, **`14/22`** for `bis_dsr_priv`), IMF Global Debt Database (`imf_sdmx`, `raw/stage2_measures/imf_Privatedebt_all.json`, `imf_HH_ALL.json`, `imf_NFC_ALL.json`: **`10/22`** `BR, CA, CH, CL, GB, IL, JP, KR, MX, US` for `imf_priv_debt_gdp`, `imf_hh_debt_gdp`, `imf_nfc_debt_gdp`), Caldara-Iacoviello GPR (`gpr_ci`, `raw/stage4_academic/gpr_caldara_iacoviello.xls`: **`18/22`** excluding `BM, KY, SG, XM` for `gpr_home_country_index`), sovereign yields & short rates (`fed_board_ddp` `raw/stage4_macro/fed_ddp_H15.zip`, `cbc_taiwan` `raw/stage4_macro/cbc_EG41M01en.json` & `raw/stage4_macro/cbc_EG43M01en.json`, `ecb_sdmx` `raw/stage2_measures/ecb_ea_10y_yield.csv`, `bis_bulk` `raw/stage2_measures/bis_WS_CBPOL_csv_col.zip`: **`3/22`** `TW, US, XM` for `home_10y_yield` & `home_yield_curve`; **`19/22`** excluding `BM, KY, SG` for `home_short_rate`), and central-bank balance sheet growth (`raw/stage4_macro/fed_ddp_H41.zip` + `raw/stage4_macro/cbc_EF01M01en.json`: **`2/22`** `TW, US` for `home_cb_balance_sheet_12m_pct`). Test and future inputs reuse frozen training per-economy `(mean, sd)` baselines (or an unseen economy's own pre-prediction historical macro baseline if a new jurisdiction is introduced). **The common pre-cutoff baseline start window remains intentionally UNDECIDED / DEFERRED pending later student selection (do not lock one without asking the student).** Raw pooled levels and within-economy `1–5`-year changes remain explicitly labeled secondary/sensitivity forms, purged time-block CV + block-permutation placebos guard against monotonic time trends, permanent cross-country absolute-level differences across `TW` vs. `US` remain unidentifiable with only `2` primary stock markets, and empirical transfer outside `TW + US` stays explicitly bounded until third-market stock price data exist.

### 5.2 Hazard #2 — TW `earnings_yield` MNAR Left-Truncation

- **`earnings_yield_mnar_truncation` in `Q1_18 h=1`:**
  - **TW:** `10,670 / 15,743` valid (`32.22%` missing vs only `12.21%` missing `book_to_market`), with **`0` negative rows** (TWSE `BWIBBU_d` omits `P/E` whenever `earnings <= 0`).
  - **US:** `1,927 / 4,606` valid (`58.16%` missing), with **`593` negative rows (`30.77%` of valid US rows)**.
- **Implication:** Whenever `tw_us_valuation_stage4` (`earnings_yield`) is modeled alongside TW and US firms without an explicit negative/missing indicator or cross-market missingness interaction, zero/negative-earnings TW companies drop out selectively (MNAR), biasing complete-case TW coefficients upward toward profitable TW firms.

### 5.3 Hazard #3 — Authentic Heavy-Tail Ratio Outliers Destabilizing Unbounded Linear Fits

- **Authentic extreme counts in `Q1_18 h=1` (verified real GAAP/crash/special-dividend events, NOT pipeline errors):** `us_div_yield > 0.5 = 26` (`tw_div_yield > 0.5 = 0`; driven by 2008–2009 crash prices over trailing 12m cash dividends + 1 special dividend), `book_to_market > 10 = 22`, `operating_margin < -5 = 53` (`min = -72.19`), `roe |x| > 5 = 10` (`min = -2,919` from tiny positive equity), `gross_profitability > 2 = 61` (`max = 9.05`, asset-light franchise/service `SIC 5500`), `asset_turnover < 0 = 15`.
- **Ad-Hoc Open-`Q1_18` Ratio Form Stress Test (`folds 1–3` -> `folds 4–5` out-of-sample Joint Gain, Option `2A`):**

| Raw vs Robust Form (`Q1_18`) | `n_train / n_test` | `raw_level` Joint Gain | `train_winsor_p01_p99` Joint Gain | `within_month_rank` Joint Gain |
|---|---|---|---|---|
| `operating_margin` (`train p01=-11.23, p99=0.59`) | `1,207 / 504` | **`-0.57980`** (outlier blowup) | **`+0.00636`** | **`+0.07124`** |
| `trailing_12m_div_yield` (`train p01=0.0, p99=0.133`) | `11,993 / 6,607` | `+0.00139` | **`+0.01445`** | **`+0.01841`** |
| `earnings_yield` (`train p01=-0.176, p99=0.314`) | `7,561 / 5,036` | `+0.00070` | **`+0.00116`** | **`+0.00337`** |
| `book_to_market` (`train p01=0.083, p99=3.277`) | `9,653 / 6,183` | `+0.00007` | `-0.00196` | **`+0.00041`** |

- **`10 / 23` candidate families** trigger heavy-tail flags (`income_consumption_profits`, `size_valuation`, `profitability`, `shares_payouts`, `home_yield_curve_stage4`, `uncertainty_epu_gpr_stage4`, `academic_factors_cape_stage4`, `cb_liquidity_fx_fiscal_stage4`, `tw_us_valuation_stage4`, `sec_profitability_growth_stage4`). Naive linear regression on raw un-winsorized `operating_margin` blows up out-of-sample by **`-0.580` log10 Score**!

### 5.4 Hazard #4 — Exact Algebraic Collinearity (`VIF = 1e12`) in `home_yield_curve_stage4`

- Across all `13` multi-column VIF groups (`min_complete = 100`), `12` groups have benign `VIF = 1.00–2.28`, while **`home_yield_curve_stage4`** (`home_short_rate`, `home_10y_yield`, `home_yield_curve`) has **exact linear dependence (`home_yield_curve = home_10y_yield - home_short_rate`, `max_vif = 1e12` in both single-family and `stage4_global_macro_overlap`)**, and `ecb_ciss_monthly` reaches moderate `VIF = 6.53` inside `stage4_global_macro_overlap` (`n = 19,247`). Any Stage 5 multivariate design using unregularized OLS must drop one of the three yield-curve terms or apply ridge regularization.

### 5.5 Hazard #5 — Leave-One-Stratum-Out (`LOSO`) Subgroup Heteroskedasticity & Calibration Shift

- Referring directly to the **Leave-One-Stratum-Out (`LOSO`) direct out-of-stratum calibration table in `§4.4`** (where an Option `2A` baseline is trained on `4` of the `5` strata holding `>= 20` companies and tested on the `5`th held-out stratum—distinct from the `G1-23` hierarchical Grid-Bayes Leave-One-Out [`LOO`] `90%` Predictive Interval [`PI`] bullet list underneath that table): training on the four `TW` strata (`S02–S05`) and predicting on held-out `S00` (mostly `US`) or `S05` (`TW` delisted) drops `m` `95%` empirical coverage to **`92.8%`** (`S00`) and **`92.3%`** (`S05`, verdict **`overconfident`**), while active newer `TW` strata (`S03`) reach **`96.7%`** (`underconfident`). Similarly `w > 0` ranges from `93.3%` (`S04`, `overconfident`) to `97.5%` (`S03`, `underconfident`). Per `W6 Alignment. Beyond PAI.ipynb` Cells 10–12, Stage 5+ predictive architectures should explicitly model continuous/subgroup heteroskedasticity and bucketed probability calibration rather than sharing a single pooled constant variance.

### 5.6 Hazard #6 — Accepted Stage 4 Sample Caps & Stratum Gaps

- `8 / 23` families (`long_rates_yield_curve`, `income_consumption_profits`, `profitability`, `investment`, `debt_leverage`, `oecd_ecb_stress_stage4`, `us_treasury_mts_stage4`, `sec_profitability_growth_stage4`) have `19–28 < 30` open `Q1_18` companies (`us_only` or US XBRL).
- `19 / 26` strata (`56.71%` of the feasible train pool) have `0` sampled companies in `Q1_18`, producing IPW SMDs `> 0.1` on `9 / 10` attributes and `Q2`/`Q4` locked-test `n_eff = 21.27–24.86`. These reflect the student-accepted AV `25 req/day` free-quota ceiling at Stage 4 closure and set clear external-validity bounds in PAI/`W6`.

### 5.7 Cross-Hazard Interaction & Dual-CV Mitigation Analysis (Open `Q1_18`, `Tier 1` + `h={1,12,36,60}`)

Evaluated via [stage5_cross_hazard_interaction_diagnostics.py](core/stage5_cross_hazard_interaction_diagnostics.py) (`Suites 6A–6D` strictly on authorized open `Q1_18` under dual `5`-fold Company-Split [`CS`] and horizon-purged Time-Block [`TB`] CV with block-purged macro baselines and Option `3a` IPW weighting; `locked_test_rows_read = 0`, `post_2018_value_rows_stored = 0`, `G1-17` `2019–2026` closed; `Q2`/`Q4` sealed):

1. **`Suite 6A` — Hazard #3 Single-Column Dual CV (`9` Columns × `8` Transforms; Distinguishing Smoothers Without Premature Tie-Breaking):**
   - `raw_z` suffers catastrophic `Option 2A` blowups (`roe` `4`-view mean deciding `-386.25`, `h1 CS = -985.83`, `max_lev = 1.000`; `operating_margin` `-1071.68`; `gross_profitability` `-22.34`; `trailing_12m_div_yield` `-0.9301`).
   - `winsor_p01_p99` creates massive `[p01, p99]` boundary ties and zero extreme tail distinction (`min_tail = 0.000`: `2,708` ties on `book_to_market`, `2,793` on `earnings_yield`, `2,619` on `div_yield`, `5,106` on `home_cb_balance_sheet_12m_pct`, `15,407` on `home_short_rate`, `996` on `operating_margin`, `1,082` on `roe`), while `robust_sigmoid` also saturates float64 boundaries (`127` ties on `gross_profitability`, `84` on `operating_margin`, `44` on `roe`, `123` on `div_yield`, `55` on `book_to_market`, `5,545` on `home_short_rate`, `1,237` on `home_cb_balance_sheet_12m_pct`).
   - `within_month_rank` erases cross-month macro/regime levels (`min_cross_time = -0.868` to `0.000`, collapses US-only `us_fed_assets_12m_pct` identically to `0.0`, fails US `operating_margin` `mean_cs = -0.0764` and `roe` `-0.0362`, and underperforms `softsign`/`arctan` on `div_yield` `mean_dec = +0.00447` vs `+0.01425`/`+0.01374`).
   - `robust_asinh` stays unbounded logarithmically (leaving higher outlier leverage `max_lev = 0.3436` on `roe` and `0.2433` on `gross_profitability`).
   - **`0`-tie bounded algebraic smoothers (`robust_softsign`, `robust_arctan`, `yeo_johnson_softsign`) form a tight frontier (`0` ties, `min_rho = 1.0000`, `min_tail = 1.000`):** `yeo_johnson_softsign` slightly leads `div_yield` (`mean_dec = +0.01539` vs `softsign +0.01425`, `arctan +0.01374`), whereas parameter-free closed-form `robust_softsign` and `robust_arctan` match or edge it on `roe`/`operating_margin` with lower `roe` `h1` leverage (`0.050–0.053` vs `0.150`), and smoothing heavy-tail macros (`home_cb_balance_sheet_12m_pct`, `gpr_home_country_index`) improves `Panel A tier1` (`+0.00800–+0.00830` vs `+0.00685`) while trading slightly on `h1` (`-0.0056` vs `-0.0039`). **Because `G1-17` `2019–2026` and `Q2`/`Q4` remain sealed and frontier spreads are tiny (`~0.0005–0.001`), no single smoother is uniquely established across all quadrants and cutoffs yet.**
2. **`Suite 6B` (`Panel A TW+US`: `tier1` `15,487` [`118 TW / 25 US`], `h1` `15,021` [`118 / 23`], `h12` `13,491`, `h36` `10,397`, `h60` `7,616`) — Critical Pairwise Interactions Exposed:**
   - **Hazard #1 × Hazard #4 Singularity & Stealth Quadratic Leakage:** Keeping all `3` within-economy z-scored yield terms (`home_short_rate, home_10y_yield, home_yield_curve`) collapses pooled `cond` slightly yet leaves **`max_cond_within_tw = 1e12`** (`tier1..h60`) and **`max_cond_within_us = 446.7–1e12`**, spikes `CS` `R²(is_TW ~ X)` to `0.606` linear / `0.904` quadratic (`0.959` combined with `H1`), and crashes `h1 TB = -0.53788` (vs `-0.03189` for `2col`). Dropping `home_short_rate` (`2col`: `home_10y_yield, home_yield_curve`) eliminates exact within-economy singularity (`ctw = 1.4–2.5`, `cus = 1.4–2.2` on `tier1..h12`), **however asymmetric pre-cutoff baselines** (`US 1953` vs `TW 1994` on `home_10y_yield`) still yield `r2l = 0.219, r2q = 0.644` (`h1` `2col` alone), reinforcing why the Student must later review the common pre-cutoff baseline window (`§5.1`).
   - **Hazard #2 × Hazard #3 (`earnings_yield` + `book_to_market` + `div_yield`):** On `h1` (`h2_x_h3`), `piecewise_centered` + `robust_arctan` (`cs=+0.03084, tb=+0.02710`) or `robust_softsign` (`cs=+0.03068, tb=+0.02675`) leads `symmetric_censored` (`+0.0201–+0.0203`), `covariate_imputed` (`+0.0186–+0.0189`), and `naive_tw_flag_imp0` (`+0.0039–+0.0043`). Crucially: (a) `covariate_imputed` uses `book_to_market` & `div_yield`, doubling `ctw` (`1.86 -> 4.28`) with stronger negative redundancy (`int_cs = -0.0087`) when joined with them; (b) **`piecewise_centered` creates a non-linear exchange leak (`r2l = +0.0001–0.0006` near `0`, YET `r2q = +0.255–0.259` on `h1` and `+0.243` on `h12`)** because `neg_ey_excess^2 == 0` identically on `100%` of TW rows vs nonzero on `~31%` of US rows (and `20/76` `piecewise_centered` specs fail cleanly on purged `h36`/`h60` folds when `< 3` US negative-`ey` rows survive horizon purging), whereas **`symmetric_censored__robust_softsign` keeps BOTH `r2l = -0.007` and `r2q = +0.041` (`0.016` on `h12`) and runs cleanly across all `5` views**.
3. **`Suite 6C` (`76` Full-Stack Combinations) & `Suite 6D` (`Panel B US SEC Exploratory`, `12–20 < 30` Cos, `Hazard #6`):**
   - `0 / 56` `5`-view Panel A stacks clear all `7` strict structural gates simultaneously when stacking `6` unregularized/lightly-regularized (`lambda=1e-4`) slow macro series alongside firm ratios: horizon-purged `h36`/`h60` leave too few US calendar years (`cus = 1.23e8`, `tb = -5.8` to `-186.2`), proving slow macro families must be screened orthogonally or heavily regularized in `d02_preregistration_v2.json`. Across the cleanest `3`-view span (`tier1, h1, h12`), the `0`-tie top frontier is **`piecewise_centered` + `2col` + (`yeo_johnson_softsign` `-0.01907` / `robust_softsign` `-0.01950` / `robust_arctan` `-0.01966`, with `domain-split` macro smoothing leading `tier1` at `+0.00800–+0.00830`)**, while `symmetric_censored` (`-0.0350` to `-0.0354`) eliminates quadratic `neg_ey_excess^2` exchange leakage (`r2q = 0.04` in `h2_x_h3`).
   - **Hazard #5 Persistence:** Across ALL full-stack bundles on `Panel A h1 TB`, TW remains mildly overconfident (`m_95 = 92.7%–92.8%`, `w_95 = 92.1%–92.2%`) relative to US (`m_95 = 94.7%–94.8%`, `w_95 = 94.5%–94.6%`), confirming heteroskedastic scale modeling stays required downstream.
   - **Panel B (`US` SEC Exploratory `tier1` `1,461`/`20` cos -> `h36` `688`/`16`, `h60` `CS`-only `349`/`12`):** `robust_arctan` (`+0.06012` `tier1`, `+0.01941` `h1`) and `robust_softsign` (`+0.05557` `tier1`, `+0.01424` `h1`) with `2col` outperform `within_month_rank` (`-0.11` to `-0.12` on `h1`), while `h36` joint fits (`lambda=1e-4`) explode (`-10.5` to `-1713`) due to sparse post-2009 US SEC years under horizon purging (`Hazard #6`).

### 5.8 Head-to-Head Comparison of Baseline Windows, Outlier Smoothers, & Cross-Hazard Mitigations (`Suites 7A–7C`)

Evaluated via [stage5_mitigation_selection_and_window_diagnostics.py](core/stage5_mitigation_selection_and_window_diagnostics.py) strictly on authorized open `Q1_18` (`<= 2018-12`, all `5` views `tier1, h1, h12, h36, h60`, dual Company-Split [`CS`] and purged Time-Block [`TB`] Cross-Validation [`CV`], Inverse Probability Weighting [`IPW`] Option `3a`, exact `G1-19` `50%` paired-Standard-Error [`SE`] tie bands via `core/scoring.py`, and inner-CV ridge penalty grid `lambda in {0.01, 1, 10, 100, 500, 2000}`; `locked_test_rows_read = 0`, `post_2018_value_rows_stored = 0`, `hazard1_baseline_start_window = deferred_undecided_pending_student`).

#### Table 5.8A — Pre-Cutoff History Starts in `macro_monthly_panel.tsv` (`<= 2018-12`, Shared `TW + US` Series + Selected `BIS` Credit Series)

| Macro Column | Populated Economies (`<= 2018-12`) | `US` Start..End (`all` / `>=1980` / `>=2004` Months) | `TW` Start..End (`all` / `>=1980` / `>=2004` Months) | Common `TW + US` Overlap Start |
|---|---|---|---|---|
| `imf_gov_revenue_gdp` | `20` | `2001-01..2018-12` (`216 / 216 / 180`) | `1990-01..2018-12` (`348 / 348 / 180`) | `2001-01` |
| `imf_gov_debt_gdp` | `20` | `2001-01..2018-12` (`216 / 216 / 180`) | `1997-01..2018-12` (`264 / 264 / 180`) | `2001-01` |
| `imf_gov_balance_gdp` | `20` | `2001-01..2018-12` (`216 / 216 / 180`) | `1980-01..2018-12` (`468 / 468 / 180`) | `2001-01` |
| `imf_current_account_gdp` | `20` | `1980-01..2018-12` (`468 / 468 / 180`) | `1984-01..2018-12` (`420 / 420 / 180`) | `1984-01` |
| `imf_gdp_per_capita_usd` | `20` | `1980-01..2018-12` (`468 / 468 / 180`) | `1980-01..2018-12` (`468 / 468 / 180`) | `1980-01` |
| `imf_cpi_annual_pct` | `20` | `1980-01..2018-12` (`468 / 468 / 180`) | `1980-01..2018-12` (`468 / 468 / 180`) | `1980-01` |
| `gpr_home_country_index` | `18` | `1985-01..2018-12` (`408 / 408 / 180`) | `1985-01..2018-12` (`408 / 408 / 180`) | `1985-01` |
| `home_10y_yield` | `3` | `1953-04..2018-12` (`789 / 468 / 180`) | `1994-12..2018-12` (`278 / 278 / 180`) | `1994-12` |
| `home_short_rate` | `19` | `1981-09..2018-12` (`448 / 448 / 180`) | `1991-10..2018-12` (`327 / 327 / 180`) | `1991-10` |
| `home_yield_curve` | `3` | `1981-09..2018-12` (`448 / 448 / 180`) | `1994-12..2018-12` (`278 / 278 / 180`) | `1994-12` |
| `home_cb_balance_sheet_12m_pct` | `2` | `2003-12..2018-12` (`181 / 181 / 180`) | `1987-05..2018-12` (`380 / 380 / 180`) | `2003-12` |
| `home_credit_spread` | `2` | `1997-01..2018-12` (`260 / 260 / 176`) | `1991-10..2018-12` (`327 / 327 / 180`) | `1997-01` |
| `home_m2_12m_pct` | `2` | `1960-01..2018-12` (`708 / 468 / 180`) | `1988-05..2018-12` (`368 / 368 / 180`) | `1988-05` |
| `bis_credit_priv_gdp_adj_a` | `19` | `1947-10..2018-12` (`855 / 468 / 180`) | `NONE` | `N/A` (non-TW) |
| `bis_dsr_priv` | `14` | `1999-01..2018-12` (`240 / 240 / 180`) | `NONE` | `N/A` (non-TW) |

- **Empirical takeaway on `1980-01` (`W2_1980_weo_era`):** **`11 / 13`** core shared `TW + US` macroeconomic series already start on or after `1980-01` for both Taiwan and the US; only **`2 / 13`** (`home_10y_yield` [`US 1953-04`] and `home_m2_12m_pct` [`US 1960-01`]) have pre-`1980` US observations. Therefore setting a `1980-01` cutoff (`W2`) leaves `imf_gov_debt_gdp`, `imf_current_account_gdp`, `gpr_home_country_index`, and `home_cb_balance_sheet_12m_pct` unchanged vs. `W0_full_pre_cutoff` (`1946-01`) and `W1_50y_1969` (`1969-01`), while changing `home_10y_yield` (`US 6.13% ± 3.29%` vs. `W0 5.82% ± 2.85%` vs. `W1 6.41% ± 2.99%`; `TW 2.78% ± 1.88%`) and `home_m2_12m_pct`.

#### Table 5.8B — Head-to-Head Comparison of All `10` Proposed Hazard #1 Pre-Cutoff Baseline Windows (`Suite 7B`, Open `Q1_18`)

*(Higher predictive likelihood gain is better; lower `10y |dmu|` and lower exchange-identity leakage `r2l` / `r2q` are better. Rows `W7–W9` use `CS`-only on `imf_gov_debt_gdp` and `home_cb_balance_sheet_12m_pct` because early purged `TB` folds lack `>= 12` trailing US months—see comparability note below.)*

| Window ID (`cost_rank`) | Rule / Start | `10y abs(dmu)` | `H4_2col` Leak `r2l / r2q` | `6m` Leak `r2l / r2q` (`max abs(r)`) | `home_10y_yield` `cs3 / tb3 / dec3` | `imf_gov_debt_gdp` `cs3 / tb3` | `imf_current_account` `cs3 / tb3 / dec3` | `home_cb_bs_12m` `cs3 / tb3 / dec3` | `6m` Ridge `dec3` (`h1 tb / h12 tb / h36 tb`) |
|---|---|---|---|---|---|---|---|---|---|
| `W0_full_pre_cutoff` (`1`) | `1946-01..cutoff` | `0.517` | `+0.152 / +0.609` | `+0.392 / +0.803` (`0.603`) | `-0.01165 / -0.00702 / -0.01363` | `+0.00750 / +0.00058` | `+0.00910 / +0.00284 / +0.00209` | **`+0.00854 / +0.01267 / +0.00775`** (`G1-19` `t1..h36`) | `-0.03259` (`-0.028 / -0.044 / -1.385`) |
| `W1_50y_1969` (`1`) | `1969-01..cutoff` (`50y`) | `0.657` | `+0.265 / +0.765` | `+0.522 / +0.875` (`0.694`) | `-0.01525 / -0.01101 / -0.01836` | `+0.00750 / +0.00058` | `+0.00910 / +0.00284 / +0.00209` | **`+0.00854 / +0.01267 / +0.00775`** | `-0.03160` (`-0.025 / -0.050 / -1.184`; `G1-19 t1`) |
| `W2_1980_weo_era` (`1`) | `1980-01..cutoff` | `0.447` | `+0.097 / +0.504` | `+0.320 / +0.782` (`0.551`) | `-0.00972 / -0.00733 / -0.01283` | `+0.00750 / +0.00058` | `+0.00910 / +0.00284 / +0.00209` | **`+0.00854 / +0.01267 / +0.00775`** | `-0.03273` (`-0.028 / -0.043 / -1.366`) |
| `W3_1995_cbc_yield_era` (`1`) | `1995-01..cutoff` | `0.396` | `+0.051 / +0.378` | `+0.197 / +0.638` (`0.470`) | `-0.00071 / -0.00175 / -0.00452` | `+0.00726 / +0.00025` | `+0.00636 / -0.00046 / -0.00188` | `+0.00603 / +0.00919 / +0.00342` | `-0.03315` (`-0.028 / -0.045 / -1.283`) |
| `W4_1999_equity_start` (`1`) | `1999-01..cutoff` | `0.422` | `-0.000 / +0.271` | `+0.056 / +0.595` (`0.405`) | `+0.00055 / -0.00178 / -0.00371` | `+0.00694 / +0.00180` | `+0.00292 / +0.00219 / -0.00063` | `+0.00535 / +0.00766 / +0.00211` | `-0.03422` (`-0.029 / -0.040 / -1.953`) |
| **`W5_2004_tw_us_overlap`** (`1`) | `2004-01..cutoff` | `0.499` | **`-0.068 / -0.054`** | **`-0.037 / +0.317`** (`0.221`) | **`+0.00389 / +0.00350 / +0.00131`** (`G1-19 t1..h12`) | `+0.00566 / +0.00154` | `+0.00285 / +0.00461 / +0.00101` | `+0.00530 / +0.00822 / +0.00284` | **`-0.02332`** (`-0.024 / -0.020 / -2.052`; `G1-19 h1/h12`) |
| `W6_per_col_matched_tw_us_start` (`2`) | Per-col `max(TW,US)` | `0.392` | `+0.050 / +0.379` | `+0.184 / +0.596` (`0.470`) | `-0.00071 / -0.00173 / -0.00449` | `+0.00592` / **`+0.00297`** | `+0.00783 / +0.00012 / -0.00078` | `+0.00530 / +0.00819 / +0.00281` | `-0.03067` (`-0.026 / -0.039 / -1.063`) |
| `W7_rolling_10y_causal` (`2`) | Causal `120m` (`min_obs=12`) | `0.085` | `-0.018 / +0.201` | `+0.079 / +0.483` (`0.195`) | `+0.00589 / +0.00162 / +0.00162` | `+0.00225 / None (CS-only)` | `+0.00303 / -0.00112 / -0.00165` | `+0.00741 / None (CS-only)` | `-0.08119` (`-0.045 / -0.096 / -0.492`; `G1-19 h60`) |
| `W8_rolling_15y_causal` (`2`) | Causal `180m` (`min_obs=12`) | `0.171` | `-0.073 / +0.272` | `+0.062 / +0.543` (`0.289`) | `+0.00695 / -0.00616 / -0.00616` | `+0.00165 / None (CS-only)` | **`+0.00550 / +0.00695 / +0.00431`** | `+0.00593 / None (CS-only)` | `-0.10920` (`-0.045 / -0.110 / -0.582`) |
| `W9_expanding_causal` (`2`) | Causal `<= t` (`min_obs=12`) | `0.239` | **`+0.016 / +0.062`** | `+0.071 / +0.516` (`0.399`) | `-0.00171 / -0.00701 / -0.00701` | `+0.00252 / None (CS-only)` | `+0.00827 / +0.00455 / +0.00357` | `+0.00851 / None (CS-only)` | **`-0.02154`** (`-0.017 / -0.030 / -0.449`; `G1-19 h36`) |

- **Critical Comparability Guard & Evaluation of `1980-01` (`W2_1980_weo_era`):**
  1. **`CS`-Only vs. Dual-CV Fairness Check (`W7–W9`):** On `imf_gov_debt_gdp` (`US` starts `2001-01`) and `home_cb_balance_sheet_12m_pct` (`US` starts `2003-12`), `W7`, `W8`, and `W9` return `cv_mode = company_split_only_tb_purged_empty` (`tb_gain_ipw = None`) across all `5` views because early `TB` folds hold `< 12` trailing US months. Comparing `W9` `dec3 = +0.00851` (`CS`-only) directly against `W0/W1/W2` `dec3 = +0.00775` (`min(CS, TB)`) is **not** apples-to-apples: on `CS`-only (`cs3`), `W0/W1/W2` achieves **`+0.00854`** on `home_cb_balance_sheet_12m_pct` (slightly ahead of `W9` `+0.00851`) alongside `TB = +0.01267`, and on `imf_gov_debt_gdp` `W0/W1/W2` achieves `cs3 = +0.00750` vs. `W9` `+0.00252`. In contrast, the regularized `6`-macro bundle (`6m`) **did** complete full dual-CV (`CS` + `TB`) for all `10` windows across all `5` views.
  2. **Re-evaluating `W2_1980_weo_era` (`1980-01`):** Compared to `W1_50y_1969` (`1969-01`) and `W0_full_pre_cutoff` (`1946-01`), `1980-01` strictly lowers `home_10y_yield` `|dmu|` (`0.657 -> 0.517 -> 0.447`), lowers `H4_2col` leakage (`r2l/r2q`: `0.265/0.765 -> 0.152/0.609 -> 0.097/0.504`), lowers `6`-macro `max|r|` (`0.694 -> 0.603 -> 0.551`), and improves single-column `home_10y_yield` (`dec3 -0.01836 -> -0.01363 -> -0.01283`), while preserving full `1987–2003` signal on `home_cb_balance_sheet_12m_pct` (`tb3 = +0.01267`) and identical results on the other `4/5` single macros. **Trade-off vs. `W5_2004_tw_us_overlap` / `W6_per_col_matched_tw_us_start` / `W9_expanding_causal`:** Because `TW` `home_10y_yield` only starts in `1994-12` (`TW` `2004–2018` `1.61%` vs. `1994–2018` `2.78%`), `W2` still leaves high `home_10y_yield` `1980–2018` US mean (`6.13% ± 3.29%`) and higher `6m` leakage (`r2l = +0.320`, `max|r| = 0.551`) than `W5_2004` (`r2l = -0.037`, `max|r| = 0.221`, winning `G1-19 TB` on `home_10y_yield` `tier1..h12` and `6m` `h1/h12`), `W6` (`10y |dmu| = 0.392`, highest dual-CV `imf_debt tb3 = +0.00297`), and `W9` (lowest `H4_2col r2q = 0.062`, best regularized `6m dec3 = -0.02154`). **Full-stack `Suite 7C` tested `5` windows (`W0, W1, W5, W6, W8`), leaving the Hazard #1 baseline window UNDECIDED / DEFERRED pending student choice.**

#### Table 5.8C — Head-to-Head Comparison of All `13` Hazard #3 Outlier Transforms (`Suite 7A` [`9` Cols × `5` Views = `42` `TB` Cells] & `Suite 7C Panel B` [`h4_2col`])

| Transform (`H3`) | `cost_rank` | `Suite 7A` `3`-View Mean (`dec3`) | `G1-19 TB` Wins (`n=42`) | `argmax TB` Wins (`n=42`) | In `TB` `50%` Band | Total Ties (`Max Cell`) | `min_tail_distinct` | `min_ct` (Cross-Time Order) | `max_lev` | `Panel B US SEC` (`h1 / h12` `dec`) |
|---|---|---|---|---|---|---|---|---|---|---|
| **`robust_arctan`** | `1` | **`+0.00280`** | `1` | `0` | `31.0%` | **`0`** (`0`) | **`1.000`** | `+0.000` (`+0.260–1.0` ex-`div`) | `0.223` | **`+0.0393` / `+0.0052`** (`G1-19 h1`) |
| `robust_sigmoid` | `1` | `+0.00262` | `1` | `0` | `35.7%` | `7,223` (`2,855`) | `0.000` | `+0.000` | `0.285` | `—` |
| **`robust_softsign`** | `1` | **`+0.00262`** | `1` | `0` | `33.3%` | **`0`** (`0`) | **`1.000`** | `+0.000` (`+0.260–1.0` ex-`div`) | **`0.178`** | `+0.0376` / `+0.0062` |
| `robust_softsign_c3` | `1` | `+0.00258` | `0` | `0` | `28.6%` | `0` (`0`) | `1.000` | `+0.000` | `0.291` | `+0.0348` / `+0.0108` (`G1-19 t1`) |
| `robust_arctan_c3` | `1` | `+0.00232` | `2` | `2` | `35.7%` | `0` (`0`) | `1.000` | `+0.000` | `0.335` | `—` |
| `robust_tanh_c3` | `1` | `+0.00217` | `5` | `2` | `35.7%` | `6,185` (`2,855`) | `0.000` | `+0.000` | `0.304` | `—` |
| `winsor_p01_p99` | `1` | `+0.00147` | `11` | `7` | `57.1%` | `35,182` (`8,313`) | `0.000` | `+0.000` | `0.231` | `+0.0257` / `+0.0100` |
| `yeo_johnson_softsign` | `2` | `+0.00084` | `5` | `6` | `40.5%` | `0` (`0`) | `1.000` | `+0.000` | `0.180` | `+0.0371` / **`+0.0234`** (`G1-19 h12`) |
| `robust_asinh` | `1` | `+0.00067` | `1` | `0` | `23.8%` | `0` (`0`) | `1.000` | `+0.000` | `0.344` | `—` |
| `signed_log1p` | `1` | `-0.00010` | `2` | `1` | `26.2%` | `0` (`0`) | `1.000` | `+0.000` | `0.419` | `—` |
| `train_ecdf_probit` | `3` | `-0.01043` | `1` | `1` | `33.3%` | `0` (`0`) | `1.000` | `+0.000` | `0.491` | `+0.0077` / `-0.0017` |
| `within_month_rank` | `2` | **`-0.01707`** | `6` | **`18`** | `69.0%` | `0` (`0`) | `0.000` | **`-0.868`** (`home_short_rate`) | `0.155` | **`-0.0613` / `-0.0581`** (CS fails) |
| `raw_z` | `1` | **`-57.19169`** | `6` | `5` | `35.7%` | `0` (`0`) | `1.000` | `+0.000` | `1.000` | `—` |

- **Key `G1-19` & Smoother Finding (`Suite 7A`):** Plain argmax over individual cells selects noisy/collapsing transforms (`within_month_rank` wins `18/42` individual `TB` argmax cells yet collapses cross-column `dec3 = -0.01707`, zeroes `us_fed_assets_12m_pct`, breaks cross-month ordering `min_ct = -0.868`, and fails US SEC `Panel B`; `winsor_p01_p99` creates `35,182` boundary ties with `min_tail_distinct = 0.000`). Closed-form `0`-tie smoothers (`robust_arctan`, `robust_softsign`) lead the `3`-view mean (`+0.00280 / +0.00262`) with `min_tail_distinct = 1.000` and stay inside the `G1-19` `50%` tie band on `book_to_market`, macro series, and `operating_margin`. Note `min_ct = 0.000` in the `9`-column minimum occurs strictly on `trailing_12m_div_yield` (high tie share at zero dividend yield), whereas on macro and valuation series smoothers preserve cross-time rank correlation (`+0.958` to `+1.000`).

#### Table 5.8D — Head-to-Head Comparison of Hazard #2 (`earnings_yield` MNAR) & Hazard #4 (`home_yield_curve_stage4`) Methods (`Suite 6B` Pairwise + `Suite 7C` Regularized `Panel A`)

| Benchmark Scope & Method | `cost_rank` | `cs / tb` (`h1`) | `cs / tb` (`h12`) | `dec3` (`t1,h1,h12`) | `h36 / h60` `TB` Status | Max Leak `r2l / r2q` | `cond` (`tier1..h12` / `all5`) |
|---|---|---|---|---|---|---|---|
| **`Suite 6B` Pairwise `H2 × H3` (`robust_softsign`) — `piecewise_centered`** | — | **`+0.03068 / +0.02675`** | **`+0.00520 / -0.00056`** | — | `TB = None` (`<3` neg `ey` rows) | **`+0.0006` / `+0.2554`** (`h1`) | `ctw=1.86, cus=2.12` |
| **`Suite 6B` Pairwise `H2 × H3` (`robust_softsign`) — `symmetric_censored`** | — | `+0.02010 / +0.02014` | `-0.00055 / -0.00653` | — | **All `5` `TB` views OK** | **`-0.0066` / `+0.0411`** (`h1`) | `ctw=1.86, cus=1.86` |
| `Suite 6B` Pairwise `H2 × H3` (`robust_softsign`) — `covariate_imputed` | — | `+0.01856 / +0.01858` | `-0.00052 / -0.00709` | — | All `5` `TB` views OK | `-0.0065 / +0.0474` (`h1`) | `ctw=4.00, cus=2.77` (`2×` `ctw`) |
| `Suite 6B` Pairwise `H2 × H3` (`robust_softsign`) — `naive_tw_flag_imp0` | — | `+0.00425 / +0.00682` | `-0.00844 / -0.01652` | — | All `5` `TB` views OK | `+0.1185 / +0.2922` (`h1`) | `ctw=2.85, cus=1.51` |
| **`Suite 6B` Pairwise `H1 × H4` — `h4_2col_wz` vs `h4_3col_wz` (`h1`)** | — | `-0.02109` / **`-0.04755`** vs `-0.00208` / **`-0.44202`** | `-0.05511 / -0.12932` vs `-0.04998 / -0.13856` | — | `Dual-CV` | `2col`: `+0.429/+0.811` vs `3col`: **`+0.694/+0.959`** | `2col ctw=6.07` vs `3col ctw=1e12` |
| **`Suite 7C` `Panel A` Unregularized (`lam=1e-4`): `W0__pw__softsign__h4_2col`** | `4` | `+0.02380 / -0.00389` | `-0.01667 / -0.06146` | **`-0.01950`** | `h36/h60 TB = None` | `0.475 / 0.934` | `cond = 61.4` |
| **`Suite 7C` `Panel A` Ridge: `W0__pw__softsign__h4_2col__inner_ridge`** | `4` | `+0.02505` / **`+0.01099`** (`G1-19 h1`) | `-0.01133 / -0.00059` | **`+0.00395`** | `h36/h60 TB = None` | `0.475 / 0.934` | `cond = 61.4` |
| `Suite 7C` `Panel A` Ridge: `W0__pw__softsign__h4_3col__inner_ridge` | `5` | `+0.03166 / +0.01052` | `-0.01743 / -0.00523` | `+0.00219` | `h36/h60 TB = None` | **`0.731 / 0.959`** | **`cond = 1e12`** |
| `Suite 7C` `Panel A` Ridge: `W0__pw__arctan__h4_2col__inner_ridge` | `4` | `+0.02482 / +0.01040` | `-0.00621` / **`+0.00001`** (`G1-19 h12`) | **`+0.00525`** | `h36/h60 TB = None` | `0.476 / 0.934` | `cond = 61.3` |
| `Suite 7C` `Panel A` Ridge: `W5_2004__pw__softsign__h4_2col__inner_ridge` | `4` | `+0.03221 / +0.01333` | `+0.00782 / +0.00315` | **`+0.00800`** | `h36/h60 TB = None` | **`0.153 / 0.583`** | `cond = 61.4` |
| `Suite 7C` `Panel A` Ridge: `W5_2004__pw__yj_softsign__h4_2col__inner_ridge` | `5` | `+0.03191 / +0.01506` | `+0.01038 / +0.00492` | **`+0.00943`** | `h36/h60 TB = None` | `0.164 / 0.598` | `cond = 61.4` |
| **`Suite 7C` `Panel A` Ridge: `W0__sc__softsign__h4_2col__inner_ridge`** | `3` | `+0.00880 / -0.00147` | `-0.01993 / -0.01192` | `-0.00996` | All `5` `TB` (`h36=-1.71, h60=-68.3`) | `0.476 / 0.936` | `tier1..h12 ctw<=11.8, cus<=41.8`; `h36 TB cus=1e12` |
| `Suite 7C` `Panel A` Ridge: `W6__sc__softsign__h4_2col__inner_ridge` | `4` | `+0.01144 / +0.00122` | `-0.01397 / -0.01237` | `-0.00738` | All `5` `TB` (`h36=-1.33, h60=-86.6`) | `0.325 / 0.834` | `tier1..h12` low; `h36/h60 TB cus=1e12` |
| `Suite 7C` `Panel A` Ridge: `W5_2004__sc__softsign__h4_2col__inner_ridge` | `3` | `+0.01628 / +0.00168` | `-0.00194 / -0.00810` | `-0.00602` | All `5` `TB` (`h36=-2.50, h60=-60.2`) | **`0.156 / 0.557`** | `tier1..h12` low; `h36/h60 TB cus=1e12` |

#### Table 5.8E — Head-to-Head Comparison of Hazard #5 Continuous-Covariate Scale Adaptation (`Suite 7C`, Zero `is_TW`)

*(Residual scale for midpoint `m` [Student-$t(\nu)$] and log-gap `w` [LogNormal] conditioned solely on `[robust_softsign(lag1_w_gap), miss_lw, log10(mcap), miss_mc]`, zero exchange flag; `G1-19` winner `W0__pw__softsign__h4_2col__inner_ridge` is invariant across `homo` and `het` on both `h1` and `h12`.)*

| Frontier Stack (`inner_ridge`, `h4_2col`) | `h1 TB` `homo -> het` (`delta`) | `h1 TW m95` `homo -> het` | `h1 US m95` `homo -> het` | `h12 TB` `homo -> het` (`delta`) | `h12 TW m95` `homo -> het` | `h12 US m95` `homo -> het` |
|---|---|---|---|---|---|---|
| **`W0__piecewise_centered__robust_softsign`** (`G1-19` winner) | `+0.01099 ->` **`+0.02864`** (`+0.01765`) | `93.15% ->` **`94.52%`** | `94.96% -> 95.02%` | `-0.00059 ->` **`+0.01626`** (`+0.01685`) | `91.84% -> 93.49%` | `93.12% -> 92.28%` |
| `W0__symmetric_censored__robust_softsign` | `-0.00147 ->` **`+0.01581`** (`+0.01728`) | `93.15% ->` **`94.51%`** | `94.90% -> 94.96%` | `-0.01192 -> +0.00327` (`+0.01519`) | `91.84% -> 93.49%` | `93.12% -> 92.35%` |
| `W0__symmetric_censored__robust_softsign_c3` | `-0.00290 -> +0.01426` (`+0.01716`) | `93.16% -> 94.51%` | `94.90% -> 94.90%` | `-0.01405 -> +0.00214` (`+0.01619`) | `91.80% -> 93.54%` | `92.84% -> 92.35%` |
| `W0__symmetric_censored__train_ecdf_probit` | `-0.00176 -> +0.01596` (`+0.01772`) | `93.18% -> 94.53%` | `94.96% -> 94.84%` | `-0.01573 -> +0.00091` (`+0.01663`) | `91.85% -> 93.48%` | `92.98% -> 92.28%` |
| `W0__symmetric_censored__yeo_johnson_softsign` | `-0.00036 ->` **`+0.01724`** (`+0.01760`) | `93.20% -> 94.52%` | `94.96% -> 95.02%` | `-0.01152 -> +0.00469` (`+0.01621`) | `91.81% -> 93.47%` | `93.26% -> 92.63%` |
| `W6__piecewise_centered__robust_softsign` | `+0.01321 ->` **`+0.03128`** (`+0.01806`) | `93.30% ->` **`94.63%`** | `95.14% -> 94.90%` | `-0.00121 -> +0.01258` (`+0.01379`) | `92.23% -> 93.93%` | `93.54% -> 92.98%` |
| `W6__symmetric_censored__robust_softsign` | `+0.00122 ->` **`+0.01878`** (`+0.01755`) | `93.27% ->` **`94.59%`** | `95.08% -> 94.90%` | `-0.01237 -> -0.00004` (`+0.01234`) | `92.23% -> 93.91%` | `93.54% -> 93.33%` |
| `W8__symmetric_censored__robust_softsign` | `-0.02047 -> -0.00038` (`+0.02008`) | `94.17% -> 95.17%` | `94.78% -> 94.72%` | `-0.11492 -> -0.11240` (`+0.00253`) | `91.96% -> 93.50%` | `92.28% -> 91.30%` |

- **Regularized `US` `SEC` `Panel B` Rescue (`Suite 7C`, `12–20 < 30` cos):** Inner-CV ridge lifts `Panel B` `tier1` (`+0.0513`–`+0.0576`), `h1` (`+0.0348`–`+0.0393`; `G1-19 TB` winner `us_sec_full_continuous__robust_arctan__h4_2col__inner_ridge`), and **`h12`** (`+0.0052`–`+0.0234` vs. `-0.18`–`-0.39` unregularized; `G1-19 TB` winner `yeo_johnson_softsign`) over `within_month_rank` (`dec = -0.0724` `tier1`, `-0.0613` `h1`, `-0.0581` `h12`), while `h36` (`16` cos) still collapses under horizon purging (`-9.4` to `-315.9`), confirming slow macro series must be screened orthogonally rather than stacked jointly at `h >= 36`.

---

## 6. Plan Section 8: Complete 23-Family + 3-Control Readiness Register

*(Sorted verbatim from `Replication snapshots/stage5_exploration_and_set_aside_register.tsv`; `all 23 families = pending_student_d02_v2_preregistration`)*

| `#` | `family_id` | Origin | Level | `Q1_18` Cos (`>=30?`) | `Q3_18` / `Q1_22` / `Q3_22` Cos | `Heavy Tail?` | `VIF>=10?` | Priority / Form Readiness Note |
|---|---|---|---|---|---|---|---|---|
| 1 | `policy_short_rates` | `stage3_registry` | `economy` | `30` (`yes`) | `31 / 31 / 30` | `no` | `no` | `ready_n_ge_30`; `level_and_12m_change_plus_time_block_se` |
| 2 | `long_rates_yield_curve` | `stage3_registry` | `economy` | `27` (`no`) | `27 / 27 / 26` | `no` | `no` | `Q1_18 n=27<30` (US-only) |
| 3 | `inflation` | `stage3_registry` | `economy` | `167` (`yes`) | `176 / 183 / 171` | `no` | `no` | `ready_n_ge_30`; `r_with_TW` low (`imf_cpi`) |
| 4 | `private_household_credit` | `stage3_registry` | `economy` | `30` (`yes`) | `31 / 31 / 30` | `no` | `no` | `ready_n_ge_30` (mostly US) |
| 5 | `gov_debt_gdp` | `stage3_registry` | `economy` | `167` (`yes`) | `176 / 183 / 171` | `no` | `no` | `ready_n_ge_30` (**Hazard #1:** disjoint `r=-0.919`; needs within-economy z / exchange ctrl) |
| 6 | `income_consumption_profits` | `stage3_registry` | `economy` | `27` (`no`) | `27 / 27 / 26` | **`yes`** | `no` | `Q1_18 n=27<30; heavy_tail_p01_p99_review` (`us_corp_profits`) |
| 7 | `housing_trade_money_fx` | `stage3_registry` | `economy` | `167` (`yes`) | `176 / 183 / 171` | `no` | `no` | `ready_n_ge_30` (**Hazard #1:** `imf_current_account_gdp` disjoint `r=+0.880`) |
| 8 | `size_valuation` | `stage3_registry` | `company` | `150` (`yes`) | `174 / 166 / 170` | **`yes`** | `no` | `heavy_tail_p01_p99_review`; `within_month_rank` / log `mcap` |
| 9 | `profitability` | `stage3_registry` | `company` | `24` (`no`) | `28 / 26 / 26` | **`yes`** | `no` | `Q1_18 n=24<30; heavy_tail` (**Hazard #3:** `raw = -0.580` vs `rank = +0.071`) |
| 10 | `investment` | `stage3_registry` | `company` | `23` (`no`) | `26 / 25 / 23` | `no` | `no` | `Q1_18 n=23<30` |
| 11 | `debt_leverage` | `stage3_registry` | `company` | `26` (`no`) | `29 / 28 / 25` | `no` | `no` | `Q1_18 n=26<30` |
| 12 | `shares_payouts` | `stage3_registry` | `company` | `159` (`yes`) | `176 / 176 / 171` | **`yes`** | `no` | `heavy_tail_p01_p99_review` (**Hazard #3:** `rank = +0.0184` vs `raw = +0.0014`) |
| 13 | `credit_spreads_stage4` | `stage4_newly_aligned` | `economy` | `164` (`yes`) | `169 / 179 / 164` | `no` | `no` | `ready_n_ge_30` |
| 14 | `home_yield_curve_stage4` | `stage4_newly_aligned` | `economy` | `166` (`yes`) | `173 / 181 / 168` | **`yes`** | **`yes`** | `heavy_tail` (`home_short_rate`) + **`VIF = 1e12`** (**Hazard #4**) |
| 15 | `home_m2_stage4` | `stage4_newly_aligned` | `economy` | `164` (`yes`) | `172 / 179 / 167` | `no` | `no` | `ready_n_ge_30` |
| 16 | `uncertainty_epu_gpr_stage4` | `stage4_newly_aligned` | `economy` | `165` (`yes`) | `175 / 181 / 170` | **`yes`** | `no` | `heavy_tail` (**Hazard #1:** `gpr` `r=-0.850`, net gain `+0.00014`) |
| 17 | `oecd_ecb_stress_stage4` | `stage4_newly_aligned` | `economy` | `28` (`no`) | `28 / 28 / 27` | `no` | `no` | `Q1_18 n=28<30` (`oecd_cli` US/CA only; `ecb_ciss` global `168` cos if separated) |
| 18 | `academic_factors_cape_stage4` | `stage4_newly_aligned` | `economy` | `164` (`yes`) | `173 / 179 / 168` | **`yes`** | `no` | `heavy_tail_p01_p99_review` (`kf_home_mkt_rf`) |
| 19 | `cb_liquidity_fx_fiscal_stage4` | `stage4_newly_aligned` | `economy` | `164` (`yes`) | `172 / 179 / 167` | **`yes`** | `no` | `heavy_tail_p01_p99_review` (`us_fed_assets` QE `p99 = 113.97%`) |
| 20 | `tw_fx_deposits_stage4` | `stage4_newly_aligned` | `economy` | `137` (`yes`) | `145 / 152 / 141` | `no` | `no` | `ready_n_ge_30` (`TW` single-market) |
| 21 | `us_treasury_mts_stage4` | `stage4_newly_aligned` | `economy` | `27` (`no`) | `27 / 27 / 26` | `no` | `no` | `Q1_18 n=27<30` (`US` single-market, `2016–2018` in `Q1_18`) |
| 22 | `tw_us_valuation_stage4` | `stage4_newly_aligned` | `company` | `148` (`yes`) | `170 / 164 / 163` | **`yes`** | `no` | `heavy_tail` + **Hazard #2:** TW `earnings_yield` `0` neg rows MNAR |
| 23 | `sec_profitability_growth_stage4` | `stage4_newly_aligned` | `company` | `19` (`no`) | `25 / 22 / 21` | **`yes`** | `no` | `Q1_18 n=19<30; heavy_tail` (`roe`, `revenue_growth`, `gross_prof`) |
| C1 | `output_labour` | `built_in_control` | `economy` | `control` | `control` | `no` | `no` | Negative control warning sign only (`imf_real_gdp_growth`) |
| C2 | `output_labour_us_monthly` | `built_in_control` | `economy` | `control` | `control` | `no` | `no` | Negative control warning sign only (`us_unemp_rate`, `us_ip_12m_pct`) |
| C3 | `positive_control_past_range` | `built_in_control` | `entry` | `control` | `control` | `no` | `no` | Positive control (`lag1_w_gap`; MUST pass Tier 1 & Tier 2 `h=1`) |

---

## 7. Student Decision Menu (For Tomorrow Before `d02_preregistration_v2.json` & Predictive Modeling)

No Stage 5 confirmatory hypothesis test (`evaluate-value --stage stage5`), `d02_preregistration_v2.json` lock, or final PAI/`W6` predictor/model architecture has been created yet. **Two of the `7` decisions below (`D3`, cross-market macroeconomic exchange de-confounding, Entry `252`; and `D5`, `G1-17` initial open-quadrant seal Option A, Entry `255`) are now decided** (with the Hazard #1 common pre-cutoff baseline start window remaining **UNDECIDED / DEFERRED** pending review of `§5.8` `Suite 7B`); please confirm the remaining **`5` decisions** before we lock `d02_preregistration_v2.json` and begin Stage 5 predictor/model work:

1. **D1 — Confirmatory (`m_primary`) vs Exploratory/Subgroup-Only Family Partition (of the `23` Candidate Families):**
   - *Option A (Recommended):* Place the **`15` families meeting `Q1_18 n >= 30`** into `m_primary` (`15` confirmatory tests -> preserved BH power across `TW+US`), while assigning the **`8` families with `n = 19–28 < 30`** to US-subgroup / exploratory screening (with `oecd_ecb_stress_stage4` split or restricted to US/OECD) so `N_total` is not diluted by low-power US-only tests.
   - *Option B:* Include all `23` families (or `21` dropping `long_rates`/`private_household_credit` overlap) in `m_primary`.
2. **D2 — Mitigating Exact Collinearity in `home_yield_curve_stage4` (`VIF = 1e12`, Hazard #4 & `H1 × H4` Interaction):**
   - *Option A (Recommended — Verified Across All `5` Open `Q1_18` Views):* Drop `home_short_rate` in the primary tuple — keep `(home_10y_yield, home_yield_curve)` [`2` orthogonal terms: level + slope] (`ctw = 1.4–2.5, cus = 1.4–2.2` on `tier1..h12` vs `3col` within-TW `1e12` singularity, `r2_quad = 0.904–0.959`, and `h1 TB = -0.538` crash), and retain `home_short_rate` for sensitivity only. *(Note §5.7: even under `2col` within-economy z, asymmetric pre-cutoff windows give `r2q = 0.644` and stacking `6` slow macro series causes `h36`/`h60` TB ill-conditioning under `lambda=1e-4` — so macro families should be screened orthogonally / heavily regularized, and the common pre-cutoff baseline window remains deferred to student review.)*
   - *Option B:* Keep all `3` columns (`home_short_rate, home_10y_yield, home_yield_curve`) using ridge-regularized joint fits.
3. **D3 — Resolving Cross-Market Macroeconomic Exchange Confounding (Hazard #1) — `DECIDED (Student Entry 252, 2026-12-16)`:**
   - *Problem context:* Seven shared cross-market macroeconomic level indicators correlate strongly (`|r| = 0.652–0.955` Pearson / point-biserial) with whether a stock is listed in Taiwan vs. the United States, while US stocks have systematically wider baseline monthly high-low price ranges than Taiwan stocks (`mean w_gap = 0.2095` US vs. `0.1661` TW). Using raw uncentered levels confounds static exchange volatility differences with macro signals (inflating raw `gpr_home_country_index` to `+0.00324` vs. `+0.00015` within-economy, while suppressing raw `imf_gov_debt_gdp` to `+0.00093` vs. `+0.01008` within-economy). Splitting shared indicators into country-suffixed columns (e.g., `imf_gov_revenue_gdp_tw` / `imf_gov_revenue_gdp_us`) also fails this goal because it either reproduces exchange-label confounding (without an exchange intercept) or prevents learning a single shared macro parameter across jurisdictions.
   - *Pure Within-Economy Z-Score Without Any Exchange Flag (**CHOSEN — Student Entry `252`**, refined Option `A1` / `D3-A1`):* Transform each shared cross-market macro indicator into its **within-economy z-score** (`z = (x - mean_train(economy)) / sd_train(economy)` fitted strictly on training-fold / pre-cutoff economy history from `macro_monthly_panel.tsv` across all available panel economies [`20/22` IMF WEO fiscal/debt/macro, `19/22` BIS private credit, `14/22` BIS DSR, `10/22` IMF GDD private debt, `18/22` Caldara-Iacoviello GPR, `3/22` Fed/CBC/ECB 10Y yields, `19/22` short rates, `2/22` TW/US CB balance sheet] inside isolated `model_preprocessed/<model_id>/`, leaving canonical `aligned_base/` untouched) and **explicitly OMIT exchange/jurisdiction flags (`is_TW`) and country-suffixed column splits** from screening candidates and generalizable predictive models. Test and future inputs reuse frozen training per-economy baselines (or an unseen economy's own pre-prediction historical macro baseline if a new jurisdiction is added), while **the exact common pre-cutoff baseline start window remains UNDECIDED / DEFERRED pending student selection**. Preserves raw pooled levels and within-economy `1–5`-year changes as labeled secondary/sensitivity forms and relies on purged time-block CV + block-permutation placebos to guard against calendar-time trends; honest scope limit remains that permanent cross-country absolute-level differences cannot be separated with only `2` primary markets and empirical verification remains bounded to `TW + US`.
   - *Paired Exchange-Controlled Z-Score (Option `A2`, Not chosen):* Include `is_TW` in both baseline and candidate during linear screening alongside `within_economy_z` (omitted because carrying `is_TW` into nonlinear predictive models still invites tailoring parameters to TW vs. US).
   - *Raw Pooled Levels Directly (Option `B`, Retained as labeled sensitivity only):* Screen on raw pooled levels without within-economy standardization.
4. **D4 — Heavy-Tail Ratio Transform & TW `earnings_yield` MNAR Handling (Hazards #2–#3 Cross-Hazard Evidence, Updated `§5.8` `Suites 7A/7C`):**
   - *Option A1 (Closed-Form Bounded Smoother + Domain-Split + Piecewise-Centered `earnings_yield` — Strongest on `tier1/h1/h12` with `lam = 500–2000`):* Use **`robust_softsign`** or **`robust_arctan`** (`cost=1`, `0` boundary ties, `tail = 1.0`, within `G1-19` `50%` tie band; or `yeo_johnson_softsign` [`cost=2`] on multi-column bundles) alongside `piecewise_centered` `[ey_pos, is_nonpos, neg_ey_excess]` (`+0.00943` / `+0.00800` `3`-view dual-CV mean with `W5_2004` + inner-CV ridge, **`W0__piecewise_centered__robust_softsign__h4_2col` wins `G1-19 TB` on `h1`**; accepts `r2_is_tw_quadratic = 0.255` nonlinear variance leak and `h36/h60` `TB` `insufficient_negative_ey` fallback), plus continuous-covariate Hazard #5 heteroskedastic scale adaptation (`+0.017` `h1` TB score boost, zero `is_TW`, `100%` winner invariance).
   - *Option A2 (Strict All-`5`-View Dual-CV / Non-Exchange-Leakage Alternative — `symmetric_censored` `[ey_pos, is_nonpos]` + `robust_softsign` / `robust_arctan`):* Completes all `5` views in `TB` (`0` purged fold drops) with near-zero linear AND quadratic `is_TW` leakage (`r2l = -0.007, r2q = 0.041` on `h1` `h2_x_h3`, `0.016` on `h12`), trading `~0.010–0.014` `3`-view joint likelihood (`3`-view `-0.0044..-0.0075` vs `+0.0080..+0.0094` stacked, yet positive `h1` `+0.0158..+0.0188` once Hazard #5 scale is added!) and leaving `h <= 12` vs `h >= 36` orthogonal macro screening.
   - *Option B (Superseded `v1` Rank / Truncation / Raw Unwinsorized Sensitivities):* `within_month_rank` (wins `18/42` individual TB argmax cells by noise yet collapses `-0.01707` across columns, erases cross-month levels `min_ct = -0.275..0.000`, and fails US SEC `Panel B`), `winsor_p01_p99` (`max_ties = 8,313`, `tail = 0.000`), `train_ecdf_probit` (`-0.01043` cross-column mean), or `raw_z` (`-57.19` cross-column mean).
5. **D5 — Quadrants & Horizons Included in `d02_preregistration_v2.json` Opening Sequence (`G1-17`) — `DECIDED (Student Entry 255, 2026-12-17)`:**
   - ***CHOSEN (Student Entry `255`, Option A):* Keep `G1-17` `2019–2026` (`Q3_18`, `Q1_22`, `Q3_22`) sealed initially**, run Stage 5 `evaluate-value` and lock `Q1_18` (`h = {1, 12, 36, 60}` + Tier 1) first, and ONLY THEN open `Q1_22` / `Q3_18` / `Q3_22` under explicit `N_total` accounting. **COVID-vs.-AI cutoff reconciliation (`G1-11`/`G1-16`):** Pre-COVID designs freeze on `<= 2018-12` (`Q1_18`) and can be evaluated across `2019–2022` (COVID/inflation shock) vs `2023–2026` (AI era) slices inside `Q3_18`, while `2022-12` (`Q1_22 -> Q3_22`) tests models updated with COVID history strictly on `2023–2026` alongside unchanged frozen pre-COVID refits (`G1-16` Option 2) — subject to the locked **`G1-11` horizon limit that `h = 60` applies to cutoff `2018-12` only** (`Q1_22`/`Q3_22` hold `0 / 0` `h=60` rows within `<= 2026-11`).
   - *Option B (Not chosen):* Pre-allocate `N_total` across `Q1_18` and `Q1_22` simultaneously on `v2` lock.
6. **D6 — Multiple-Testing & Evidence Tiers (`G1-24`, BH + BY + `C_grid >= 0.90`):**
   - Confirm keeping locked `G1-24` defaults (`alpha_fdr = 0.05`, `bh` primary + `by` diagnostic, `noise_floor_95` from `200` purged circular block-permutation placebos, `min_effect_gain = 0.003` log10 Score, Grid-Bayes posterior probability `>= 0.90`).
7. **D7 — Student Initial Guess (`G1-25`) & Stage 5+ Predictive Model Architecture Direction (`Option 2A` -> `Option 2B/2C/NN`):**
   - Record your **`G1-25`** prior prediction (which candidate families out of `23` you expect to help predict `[y_low, y_high]` (`m`, `w`) and why) **before** seeing Stage 5 `evaluate-value` verdicts.
   - Then choose the predictive modeling scope once Stage 5 screening opens tomorrow: (i) extend Option `2A` with continuous/subgroup heteroskedastic scale + calibration buckets, (ii) coupled `(m, w)` (`w` variance conditioned on `|m|`, e.g., Option `2B`/`Log-Student-t(w)`), and/or (iii) regularized linear vs monotonic tree/neural baselines obeying `PAI` (`Probability for AI`) / `W6` interpretability and calibrated interval checks.

---

## 8. Glossary of Acronyms, Dataset Codes & Comparison Metrics

Every acronym, domain code, ISO-2 economy code, and table shorthand used in this report is defined below.

### 8.1 Validation, Statistical & Scoring Terms
| Term | Full Name & Role in Report |
|---|---|
| `CV` | Cross-Validation (specifically `5`-fold out-of-sample cross-validation in `Suites 6A–7C`) |
| `CS` | Company-Split Cross-Validation (entities grouped disjointly into `5` folds so all rows of a firm stay in one fold) |
| `TB` | Purged Time-Block Cross-Validation (contiguous calendar blocks with horizon purging & embargo between train and test blocks) |
| `LOSO` | Leave-One-Stratum-Out (`§4.4` table & `§5.5` Hazard #5: fitting Option `2A` on `4` eligible strata [`>= 20` companies] and calibrating directly on the `5`th held-out stratum) |
| `LOO` | Leave-One-Out (used in `§4.4` bottom bullet list for `G1-23` hierarchical Grid-Bayes leave-one-stratum-out transfer: predicting each held-out stratum's true & observed gain from the other `4` strata) |
| `PI` | Predictive Interval (specifically the `90%` Bayesian posterior predictive interval in `§4.4` / `G1-23`) |
| `PIT` | **Two meanings by context:** (1) **Point-in-Time** (`§2.3`: ensuring `10-K/10-Q/20-F` `filed_date <= buy_month-31` and month-end TWSE dates with zero look-ahead); (2) **Probability Integral Transform** (`§4.4` & `stage5_analyze_gaps.py`: CDF `F(y)` evaluated to test nominal calibration coverages `50% / 90% / 95%`) |
| `IPW` | Inverse Probability Weighting (using frozen Option `3a` / `3b` stratum pool weights `N_h / n_h` so company means estimate the target frame) |
| `n_eff` | Kish effective sample size (`(sum w)^2 / sum w^2`) under Option `3a` / `3b` IPW weights |
| `SMD` | Standardized Mean Difference (`(mean_sample - mean_frame) / pooled_sd` checking binary balance `abs(SMD) <= 0.1`) |
| `SE` / `SD` | Standard Error (paired company & time-block SE in `core/scoring.py`) / Standard Deviation |
| `IQR` / `MAE` | Interquartile Range (`p75 - p25`) / Mean Absolute Error |
| `VIF` | Variance Inflation Factor (detecting multicollinearity; `>= 10` flagged, `1e12` = exact linear dependence in Hazard #4) |
| `OLS` / `GLM` / `NN` | Ordinary Least Squares / Generalized Linear Model / Neural Network |
| `BH` / `BY` / `FDR` | Benjamini–Hochberg (primary `G1-24` False Discovery Rate procedure) / Benjamini–Yekutieli (arbitrary-dependence diagnostic `FDR`) / False Discovery Rate |
| `MNAR` / `MCAR` | Missing Not At Random (e.g., TWSE omitting `P/E` when `earnings <= 0` in Hazard #2) / Missing Completely At Random |
| `ECDF` | Empirical Cumulative Distribution Function (`train_ecdf_probit` fits training empirical CDF and maps to Gaussian quantiles) |

### 8.2 Accounting, Market & Data-Source Codes
| Code | Full Name & Context |
|---|---|
| `AV` | Alpha Vantage (US equity prices, fundamentals, and splits under the `24–25 req/day` free API cap) |
| `SEC` / `XBRL` | U.S. Securities and Exchange Commission / eXtensible Business Reporting Language (`companyfacts.zip` & `submissions.zip`) |
| `GAAP` | Generally Accepted Accounting Principles (US financial statement accounting standard) |
| `FY` / `TTM` / `WAVG` | Fiscal Year / Trailing Twelve Months / Weighted Average (shares outstanding) |
| `P/E` / `VWAP` | Price-to-Earnings ratio / Volume-Weighted Average Price |
| `SIC` / `FPI` | Standard Industrial Classification (`2`-digit industry grouping) / Foreign Private Issuer (non-US firm listed on US exchange) |
| `VC` | Very Complete (`S00_very_complete` stratum; **not** venture capital) |
| `TWSE` | Taiwan Stock Exchange (`Data Sources.md` line 25 historical open-data report endpoints below) |
| `FMSRFK` / `MI_INDEX` / `BWIBBU_d` / `TWT49U` | `TWSE` monthly high/low/turnover report (`FMSRFK`), daily closing/market index report (`MI_INDEX`), daily P/E, P/B, and dividend yield report (`BWIBBU_d`), and ex-dividend/ex-rights reference-price report (`TWT49U`) |
| `IMF` / `WEO` / `GDD` | International Monetary Fund / World Economic Outlook (`imf_weo_*`) / Global Debt Database (`imf_Privatedebt_all`, `imf_HH_ALL`, `imf_NFC_ALL`) |
| `BIS` / `DSR` | Bank for International Settlements / Debt Service Ratio (`bis_dsr_priv`) |
| `BLS` / `Fed DDP` | U.S. Bureau of Labor Statistics / Federal Reserve Board Data Download Program (`fed_ddp_H15.zip`, `fed_ddp_H41.zip`) |
| `CB` / `CBC` / `ECB` / `CISS` | Central Bank / Central Bank of the Republic of China (Taiwan) / European Central Bank / Composite Indicator of Systemic Stress (`ecb_ciss_monthly`) |
| `OECD` / `CLI` | Organisation for Economic Co-operation and Development / Composite Leading Indicator (`oecd_cli_index`) |
| `GPR` / `EPU` / `CAPE` | Geopolitical Risk index (Caldara–Iacoviello) / Economic Policy Uncertainty index / Cyclically Adjusted Price-to-Earnings ratio (Shiller) |
| `QE` / `MTS` / `PAI` | Quantitative Easing / U.S. Monthly Treasury Statement / Probability for AI (Stanford Code in Place 2026 course; `W6` = Week 6 notebook) |

### 8.3 Project Identifiers & `ISO-2` Economy Codes
| Code Group | Exact Mapping |
|---|---|
| `Q1_18`, `Q3_18`, `Q1_22`, `Q3_22`, `Q2`, `Q4` | Open training (`Q1`, `Q3`) vs. locked-test (`Q2`, `Q4`) quadrants split by cutoffs `_18` (`2018-12`) and `_22` (`2022-12`) per `G1-17` & `opening_ledger.tsv` |
| `Option 2A` / `2B` / `3a` / `3b` | `gate1_parameters_v3.json` locked baseline model (`Option 2A`: `Student-t(m) + Hurdle-LogNormal(w)`; `Option 2B`: coupled `w ~ abs(m)`) and `S05` pool sizes (`Option 3a`: `S05 = 161/204`; `Option 3b`: `211/264`) |
| `G1-01..G1-25` | Locked Gate 1 rules (`G1-11` horizon limits, `G1-16` 2022 refit rule, `G1-17` 2019–2026 seal, `G1-19` `cheapest_within_50pct_bound_ladder`, `G1-21` causal `home_economy_macro`, `G1-23` hierarchical Grid-Bayes `PI`, `G1-24` `BH+BY+C_grid>=0.90` thresholds, `G1-25` student prior guess) |
| `S00..S25`, `D1..D7`, `W0..W9`, `C1..C3` | `26` Sampling strata (`S00–S25`), Stage 5 `7`-item Student Decision Menu (`D1–D7`), `10` proposed Hazard #1 baseline windows (`W0–W9`), and `3` built-in negative/positive control families (`C1–C3`) |
| `22` `ISO-2` Macro Panel Economies | `AR` Argentina, `AU` Australia, `BM` Bermuda, `BR` Brazil, `CA` Canada, `CH` Switzerland, `CL` Chile, `CN` China, `GB` United Kingdom, `HK` Hong Kong, `IL` Israel, `IN` India, `JP` Japan, `KR` South Korea, `KY` Cayman Islands, `MX` Mexico, `MY` Malaysia, `SG` Singapore, `TW` Taiwan, `US` United States, `XM` Euro Area, `ZA` South Africa |

### 8.4 Table Shorthand Tokens (`Suites 6A–7C` & `§§1–5`)
| Token | Exact Meaning |
|---|---|
| `Cos` / `b2b` / `fam` | Companies (`entities`) / Back-to-Back adjacent months / Candidate families |
| `mcap` / `ey` / `lam` | Market capitalization / `earnings_yield` / Ridge regularization penalty $\lambda$ |
| `dmu` | `abs(mean_TW - mean_US)` shift between `TW` and `US` z-score means across `2004–2018` |
| `r2l` / `r2q` | Out-of-fold linear / quadratic $R^2$ predicting `is_TW` from model features (exchange-identity leakage; lower is cleaner) |
| `ctw` / `cus` / `cond` | Within-Taiwan, within-US, and overall feature-matrix condition numbers (`1e12` indicates exact collinearity or rank deficiency) |
| `lev` (`max_leverage_share`) | Maximum hat-matrix leverage `max_i h_ii` on regularized/weighted design matrix across test observations |
| `dec3` / `dec5` | Mean deciding `min(CS, TB)` IPW $\log_{10}$ likelihood gain across `3` views (`tier1, h1, h12`) or `5` views (`tier1, h1, h12, h36, h60`) |
| `m95` / `w95` | Empirical coverage of nominal `95%` prediction intervals for midpoint `m` and positive range `w > 0` |
