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

- **`G1-23` Adaptive Grid-Bayes (`tau` half-normal `0.88`) `90%` Predictive Interval Transfer (`5/5` Strata Inside PI Across All `4` Benchmarks):**
  - `lag1_w_gap`: `mu = +0.05601`, `tau = 0.02863`, `5/5` LOO inside `90%` PI.
  - `shares_payouts_alt_rank`: `mu = +0.01739`, `tau = 0.00675`, `5/5` LOO inside `90%` PI.
  - `gov_debt_gdp_primary`: `mu = +0.00723`, `tau = 0.01387`, `5/5` LOO inside `90%` PI.
  - `inflation_primary`: `mu = -0.00386`, `tau = 0.00537`, `5/5` LOO inside `90%` PI.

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
- **Resolved Student Decision (Entry `252`, `2026-12-16` — pure within-economy z-scoring without any exchange flag):** To isolate true within-economy macro relationships and prevent both linear and nonlinear models from tailoring parameters to the Taiwan-vs.-US exchange label, the student locked **pure within-economy z-scoring** (`z = (x - mean_train(economy)) / sd_train(economy)` fitted strictly on training-fold / pre-cutoff economy macro history inside isolated `model_preprocessed/<model_id>/`) **with no exchange/jurisdiction indicator (`is_TW` omitted) and no splitting into country-suffixed columns** (`imf_gov_revenue_gdp_tw` / `*_us`) as the primary preprocessing rule for shared cross-market macroeconomic level indicators (`referenced as refined option D3-A1 in the 2026-12-16 review`). Raw pooled levels and within-economy `1–5`-year changes remain explicitly labeled secondary/sensitivity forms, purged time-block CV + block-permutation placebos guard against monotonic time trends, permanent cross-country absolute-level differences across `TW` vs. `US` remain unidentifiable with only `2` primary stock markets, and empirical transfer outside `TW + US` stays explicitly bounded until third-market stock price data exist.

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

### 5.5 Hazard #5 — LOSO Subgroup Heteroskedasticity & Calibration Shift

- As shown in §4.4, training Option `2A` on the four TW strata (`S02–S05`) and predicting on held-out `S00` (mostly US) or `S05` (TW delisted) drops `m` `95%` empirical coverage to **`92.8%`** (`S00`) and **`92.3%`** (`S05`, verdict **`overconfident`**), while active newer TW strata (`S03`) reach **`96.7%`** (`underconfident`). Similarly `w > 0` ranges from `93.3%` (`S04`, `overconfident`) to `97.5%` (`S03`, `underconfident`). Per `W6 Alignment. Beyond PAI.ipynb` Cells 10–12, Stage 5+ predictive architectures should explicitly model exchange/stratum heteroskedasticity and bucketed probability calibration rather than sharing a single pooled constant variance.

### 5.6 Hazard #6 — Accepted Stage 4 Sample Caps & Stratum Gaps

- `8 / 23` families (`long_rates_yield_curve`, `income_consumption_profits`, `profitability`, `investment`, `debt_leverage`, `oecd_ecb_stress_stage4`, `us_treasury_mts_stage4`, `sec_profitability_growth_stage4`) have `19–28 < 30` open `Q1_18` companies (`us_only` or US XBRL).
- `19 / 26` strata (`56.71%` of the feasible train pool) have `0` sampled companies in `Q1_18`, producing IPW SMDs `> 0.1` on `9 / 10` attributes and `Q2`/`Q4` locked-test `n_eff = 21.27–24.86`. These reflect the student-accepted AV `25 req/day` free-quota ceiling at Stage 4 closure and set clear external-validity bounds in PAI/`W6`.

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

No Stage 5 confirmatory hypothesis test (`evaluate-value --stage stage5`), `d02_preregistration_v2.json` lock, or final PAI/`W6` predictor/model architecture has been created yet. **One of the `7` decisions below (`D3`, cross-market macroeconomic exchange de-confounding, Entry `252`) is now decided**; please confirm the remaining **`6` decisions** before we lock `d02_preregistration_v2.json` and begin Stage 5 predictor/model work:

1. **D1 — Confirmatory (`m_primary`) vs Exploratory/Subgroup-Only Family Partition (of the `23` Candidate Families):**
   - *Option A (Recommended):* Place the **`15` families meeting `Q1_18 n >= 30`** into `m_primary` (`15` confirmatory tests -> preserved BH power across `TW+US`), while assigning the **`8` families with `n = 19–28 < 30`** to US-subgroup / exploratory screening (with `oecd_ecb_stress_stage4` split or restricted to US/OECD) so `N_total` is not diluted by low-power US-only tests.
   - *Option B:* Include all `23` families (or `21` dropping `long_rates`/`private_household_credit` overlap) in `m_primary`.
2. **D2 — Mitigating Exact Collinearity in `home_yield_curve_stage4` (`VIF = 1e12`, Hazard #4):**
   - *Option A (Recommended):* Drop one algebraically redundant column in the primary tuple — keep `(home_10y_yield, home_yield_curve)` [`2` orthogonal terms: level + slope] and retain `home_short_rate` for sensitivity only.
   - *Option B:* Keep all `3` columns (`home_short_rate, home_10y_yield, home_yield_curve`) using ridge-regularized joint fits.
3. **D3 — Resolving Cross-Market Macroeconomic Exchange Confounding (Hazard #1) — `DECIDED (Student Entry 252, 2026-12-16)`:**
   - *Problem context:* Seven shared cross-market macroeconomic level indicators correlate strongly (`|r| = 0.652–0.955` Pearson / point-biserial) with whether a stock is listed in Taiwan vs. the United States, while US stocks have systematically wider baseline monthly high-low price ranges than Taiwan stocks (`mean w_gap = 0.2095` US vs. `0.1661` TW). Using raw uncentered levels confounds static exchange volatility differences with macro signals (inflating raw `gpr_home_country_index` to `+0.00324` vs. `+0.00015` within-economy, while suppressing raw `imf_gov_debt_gdp` to `+0.00093` vs. `+0.01008` within-economy). Splitting shared indicators into country-suffixed columns (e.g., `imf_gov_revenue_gdp_tw` / `imf_gov_revenue_gdp_us`) also fails this goal because it either reproduces exchange-label confounding (without an exchange intercept) or prevents learning a single shared macro parameter across jurisdictions.
   - *Pure Within-Economy Z-Score Without Any Exchange Flag (**CHOSEN — Student Entry `252`**, refined Option `A1` / `D3-A1`):* Transform each shared cross-market macro indicator into its **within-economy z-score** (`z = (x - mean_train(economy)) / sd_train(economy)` fitted strictly on training-fold / pre-cutoff economy macro history inside isolated `model_preprocessed/<model_id>/`, leaving canonical `aligned_base/` untouched) and **explicitly OMIT exchange/jurisdiction flags (`is_TW`) and country-suffixed column splits** from screening candidates and generalizable predictive models. This sets `r(z, is_TW) = 0` so both linear and nonlinear models train **one shared parameter** strictly on each economy's macro state relative to its own historical baseline rather than tailoring parameters to the Taiwan-vs.-US exchange label (on the `Q1_18` stress test: `imf_gov_debt_gdp = +0.01008`, `imf_current_account_gdp = +0.01023`, `gpr_home_country_index = +0.00015`). Preserves raw pooled levels and within-economy `1–5`-year changes as labeled secondary/sensitivity forms and relies on purged time-block CV + block-permutation placebos to guard against calendar-time trends; honest scope limit remains that permanent cross-country absolute-level differences cannot be separated with only `2` primary markets and empirical verification remains bounded to `TW + US`.
   - *Paired Exchange-Controlled Z-Score (Option `A2`, Not chosen):* Include `is_TW` in both baseline and candidate during linear screening alongside `within_economy_z` (omitted because carrying `is_TW` into nonlinear predictive models still invites tailoring parameters to TW vs. US).
   - *Raw Pooled Levels Directly (Option `B`, Retained as labeled sensitivity only):* Screen on raw pooled levels without within-economy standardization.
4. **D4 — Heavy-Tail Ratio Transform & TW `earnings_yield` MNAR Handling (Hazards #2–#3):**
   - *Option A (Recommended):* For heavy-tail company ratios (`size_valuation`, `profitability`, `shares_payouts`, `tw_us_valuation_stage4`, `sec_profitability_growth_stage4`), lock **`within_month_rank`** (or `log(mcap)` + `within_month_rank`) as primary [`operating_margin`: `-0.580 -> +0.071`; `div_yield`: `+0.0014 -> +0.0184` in ad-hoc stress test], with train-only `[p01, p99]` winsorization and an explicit TW `earnings_yield` missing/non-positive indicator for `tw_us_valuation_stage4`.
   - *Option B:* Keep raw un-winsorized levels primary and `within_month_rank` as alternate.
5. **D5 — Quadrants & Horizons Included in `d02_preregistration_v2.json` Opening Sequence (`G1-17`):**
   - *Option A (Recommended):* Keep `G1-17` `2019–2022` sealed initially, run Stage 5 `evaluate-value` on **`Q1_18`** (`h = {1, 12, 36, 60}` + Tier 1), record verdicts & student/AI lock, and ONLY THEN decide when to open `Q1_22` / `Q3_18` / `Q3_22` under explicit `N_total` accounting.
   - *Option B:* Pre-allocate `N_total` across `Q1_18` and `Q1_22` simultaneously on `v2` lock.
6. **D6 — Multiple-Testing & Evidence Tiers (`G1-24`, BH + BY + `C_grid >= 0.90`):**
   - Confirm keeping locked `G1-24` defaults (`alpha_fdr = 0.05`, `bh` primary + `by` diagnostic, `noise_floor_95` from `200` purged circular block-permutation placebos, `min_effect_gain = 0.003` log10 Score, Grid-Bayes posterior probability `>= 0.90`).
7. **D7 — Student Initial Guess (`G1-25`) & Stage 5+ Predictive Model Architecture Direction (`Option 2A` -> `Option 2B/2C/NN`):**
   - Record your **`G1-25`** prior prediction (which candidate families out of `23` you expect to help predict `[y_low, y_high]` (`m`, `w`) and why) **before** seeing Stage 5 `evaluate-value` verdicts.
   - Then choose the predictive modeling scope once Stage 5 screening opens tomorrow: (i) extend Option `2A` with exchange/stratum heteroskedastic scale + calibration buckets, (ii) coupled `(m, w)` (`w` variance conditioned on `|m|`, e.g., Option `2B`/`Log-Student-t(w)`), and/or (iii) regularized linear vs monotonic tree/neural baselines obeying PAI / `W6` interpretability and calibrated interval checks.
