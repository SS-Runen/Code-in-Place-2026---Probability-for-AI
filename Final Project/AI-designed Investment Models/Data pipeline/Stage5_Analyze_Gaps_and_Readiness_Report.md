# Stage 5 `analyze-gaps` & Modeling Readiness Report (Pre-D-02 v2)

> **Stage 4 Status:** **CLOSED** at local commit `f12cd60` (Decision Log Entry `250`, `Replication snapshots/opening_ledger.tsv` row `7`, `STAGE4_CLOSED_ENTER_STAGE5`).  
> **Stage 5 Hard-Stop Boundary (STRICTLY ENFORCED):** This report covers ONLY Stage 5 `analyze-gaps` diagnostics on open Quadrant `Q1_18` (pre-cutoff `<= 2018-12`, training companies `train_company`) plus value-free multi-quadrant and sealed availability counts under the frozen Stage 4 `Option 2A` screening baseline (Student-$t$ midpoint `m` + Hurdle-LogNormal log-gap `w`, `Option 3a` `S05` feasible pool `161 / 204` primary and `Option 3b` `211 / 264` sensitivity), with Gate `G1-17` keeping post-2018 open quadrants (`Q3_18`, `Q1_22`, `Q3_22`) and locked-test quadrants (`Q2_18`, `Q4_18`, `Q2_22`, `Q4_22`) strictly unqueried prior to Stage 5 `D-02 v2` preregistration (`d02_preregistration_v2.json`):
> - `d02_v2_preregistration_created = False`
> - `stage5_evaluate_value_executed = False`
> - `predictive_model_designed = False`
> - `post_2018_value_rows_stored = 0` (`G1-17` `2019–2026` open values remain closed)
> - `locked_test_rows_read = 0` (`Q2`/`Q4` raw price directories remain strictly sealed)
> - `requests_sent = 0`
>
> Machine-verifiable baseline snapshots (`0`-diff strict replay via `run_data_pipeline.py --segments replay-run --strict`; `snapshot_replay_match = yes`):  
> - `Data pipeline/Replication snapshots/stage5_analyze_gaps_report.json`  
> - `Data pipeline/Replication snapshots/stage5_exploration_and_set_aside_register.tsv`  
> - `Data Downloads/Pipeline data/processed/diagnostics/stage5_locked_mitigation_and_macro_diagnostics.json` (`Suites 8A–8D`)  
> - `Data Downloads/Pipeline data/processed/diagnostics/stage5_selective_smoothing_and_h2_confidence_diagnostics.json` (`Suites 9A–9B`)

---

## 0. Complete Definitions, Acronyms, Codes & Disambiguation Reference

Every dual-meaning term, acronym, project identifier, defect code, structural hazard code, statistical metric, data-source tag, and `ISO-2` economy code used across `§§1–8` is defined here **before its first use** in the main report.

### 0.1 Disambiguation of Dual-Meaning Terms & Shorthand

| Ambiguous Token | Disambiguated Forms Used in `§§1–8` | Exact Meaning & Why Disambiguated |
|---|---|---|
| `PIT` | **`PIT-filing`** vs **`PIT-cdf`** | `PIT-filing` = causal **Point-in-Time** accounting cutoff (`filed_date <= buy_month-31`, `§2.3`) preventing look-ahead leakage; `PIT-cdf` = **Probability Integral Transform** `F(y)` (`§4.4`, `§5.5`, `§6.2`) measuring empirical `50%` / `90%` / `95%` prediction-interval calibration (`m95`, `w95`, `calErr95`). |
| `W6` | **`Week-6 notebook`** vs **`Window W6`** | `Week-6 notebook` = course alignment reference `W6 Alignment. Beyond PAI.ipynb` (`PAI` = Probability for AI); `Window W6` = proposed per-column matched `TW + US` baseline window `W6_per_col_matched_tw_us_start` (`§5.1.4`). |
| `VC` | **`Very Complete` (`S00_very_complete`)** | Sampling stratum `S00` of U.S. firms with long complete Alpha Vantage + SEC EDGAR histories (does **not** mean Venture Capital). |
| `Cos` | **Companies (`entities`)** | Distinct corporate issuers (`entity_id` rows) in `entity_master_v1.tsv`, matching the usage in `Data collection plan v4` and `Defect_Audit_and_Verification_Register.md`. |
| `m` / `w` | **Midpoint return `m` (`m_direction`) / Range `w` (`w_gap`)** | Target monthly interval summaries derived from `[y_low, y_high]`: midpoint `m = (y_low + y_high) / 2` and normalized price range `w = y_high - y_low >= 0` (`z = log(w)` for `w > 0`). |
| `CS` / `TB` / `CV` / `dec` | **`CV` (`Cross-Validation`: `5`-fold out-of-sample), `CS` (Company-Split `CV`), `TB` (horizon-purged Time-Block `CV`), `dec = min(CS, TB)`** | `CV` holds out either random entities (`CS`, `5` folds) or contiguous calendar blocks (`TB`, `5` folds with symmetric `h`-month boundary purging and embargo); `dec` takes the conservative bottleneck `min(CS, TB)`. `cs3` / `tb3` / `dec3` average across the `3` clean views `{tier1, h1, h12}`. |
| `LOSO` / `LOO` | **`LOSO` (Leave-One-Stratum-Out) / `LOO` (Leave-One-Out Grid-Bayes)** | `LOSO` (`§4.4`, `§5.5`) fits Option `2A` on `4` eligible strata (`n >= 20` companies) and predicts on the held-out `5`th stratum; `G1-23` `LOO` (`§4.4`) tests whether each held-out stratum's gain lies inside the `90%` Predictive Interval (`PI`) fitted on the other `4` strata. |
| `homo` / `het` | **Homoscedastic (`homo`) vs Heteroscedastic (`het`) Scale** | `homo` fits one fold-constant residual variance `sigma_m^2, sigma_z^2` (Option `2A` baseline); `het` fits market-agnostic continuous-covariate residual variance `sigma_m(S_i)^2, sigma_z(S_i)^2` (`§5.5.3`) with zero `is_TW` indicator. |
| `M1` / `M2` / `M3` / `M4` | **4 Model-Selection Rules (`Suite 9B`, `§6.2`)** | `M1`: plain `argmax(dec3)` (no parsimony or safety check); `M2`: Gate `G1-19` `50%`-SE tie band choosing lowest `cost_rank` within `0.5 * SE_eff` of `M1` best; `M3`: `_is_safe`-filtered `G1-19` (`tb_r2l <= 0` and `max_cond_within_tw < 1e6`) — note `cs_r2l` can still pass `_is_safe` (`pw_quad` disclosure in `§6.2`); `M4` (`M4_75`, `M4_90`, `M4_95`): Confidence-gated parsimony requiring `P(cand > rival) >= {75%, 90%, 95%}` + `M4_minimax` (minimizing worst-case regret inside safe pool). |
| `none` / `tri` / `tail` / `all_c3` / `all_soft` / `nested` | **`Suite 9A–9B` Macro Smoothing Policies (`§5.1.3`)** | `none` (`macro_none`): unsmoothed `W5_2004` z-scores; `tri` (`macro_selective_tri_evidence`): smooth only the `6/19` confirmatory columns clearing all `3` evidence gates in `Suite 9A`; `tail` (`macro_rule_unsupervised_tail_gate`): unsupervised `train kurt > 3.0` or `max |z| > 4.5` (`10/19` cols); `nested` (`macro_rule_nested_inner_g119`): zero-peeking outer-fold inner `TB` selector; `all_c3` (`macro_all_c3_softsign`): `rob_soft_c3` on all macros; `all_soft` (`macro_all_softsign`): `rob_soft` on all macros. |

### 0.2 Project, Defect, Hazard, Decision & Window Codes

| Domain | Standardized Codes & Full Definitions |
|---|---|
| **Defect Families (`Defect_Audit_and_Verification_Register.md`)** | `CODE-ALIGN-DEI-SHADOW`: fixed Stage 1/3 SEC Document & Entity Information (`DEI`) cover-page row shadowing; `CODE-ALLOC-SEC-SCHEMA-DRIFT`: fixed Stage 4 allocation schema mismatch; `CODE-ALLOC-QUOTA-SPLIT-OPTIMISM`: fixed uncalibrated XBRL split hints; `PLAN+CODE-ALLOC-KISH-UNCOVERED-BLIND`: covered-only Kish targeting gap; `PLAN+CODE-ALLOC-UNIFORM-SH-PROXY`: uniform dispersion fallback gap; `EXT+AMP-SAMPLE-CAP-FLOOR-GAP`: external `24 req/day` U.S. API cap sample-floor gap; `EXT-XBRL-NONVC-SCALE-NOISE` + `DEF-21`: upstream issuer XBRL `>= 50x` / `5x–50x` share-unit jump guard. |
| **Structural Hazards (`§5`)** | `H1` (`§5.1`): Cross-market exchange confounding in shared macro levels; `H2` (`§5.2`): TW `earnings_yield` Missing Not At Random (`MNAR`) left-truncation; `H3` (`§5.3`): Heavy-tail financial ratio outliers; `H4` (`§5.4`): Exact algebraic collinearity (`VIF = 1e12`) in `home_yield_curve_stage4`; `H5` (`§5.5`): `LOSO` subgroup heteroskedasticity and calibration shift; `H6` (`§5.6`): Accepted Stage 4 US/OECD sample caps and `19/26` stratum gaps. |
| **Quadrants, Splits & Baselines** | `Q1_18`, `Q3_18`, `Q1_22`, `Q3_22` (open training quadrants split by cutoff `2018-12` [`_18`] and `2022-12` [`_22`]); `Q2_18`, `Q4_18`, `Q2_22`, `Q4_22` (sealed locked-test quadrants). `S00..S25`: `26` sampling strata (`S00_very_complete` US vs `S02–S05` TW vs `S06–S25` US). `C1..C3` (`C1`, `C2`, `C3`): `3` built-in benchmark controls (`output_labour`, `output_labour_us_monthly`, `positive_control_past_range`). `Option 2A` (`Student-t(m) + Hurdle-LogNormal(w)` linear ridge baseline), `Option 2B` (coupled `w ~ |m|`), `Option 2C` (nonlinear extension), `Option 3a` (`S05` pool `161/204`), `Option 3b` (`S05` pool `211/264`). `TW-Test-A` (`263` TW + `15` US) and `TW-Test-B` (`223` strict TW + `15` US). `D-02 v1/v2` (`d02_preregistration_v1/v2.json`), `ID` (`Identifier`). |
| **Gate 1 Frozen Rules (`v1..v4`)** | `G1-01..G1-25`: Project governance locks (`G1-03` stratum frame; `G1-11` `h=60` restricted to `2018-12` cutoff; `G1-16` 2022 refit rule; `G1-17` 2019–2026 seal; `G1-19` `50%` SE tie-band parsimony ladder; `G1-21` causal `home_economy_macro`; `G1-23` `>= 0.88` `LOSO` `90%` `PI`; `G1-24` `v4` `5%` `BH`/`BY` FDR + `delta_min >= 0.003` + `C_grid >= 0.90`; `G1-25` pre-test prior recorded before Stage 5 `evaluate-value`). `LOCK_CREATED_GATE1_V4` & `STAGE4_CLOSED_ENTER_STAGE5` (`opening_ledger.tsv` Rows `7–8`). |
| **Stage 5 Student Decisions (`§8`)** | **Locked:** `D1` (`Option A`: `16` confirmatory + `8` exploratory), `H6-Split` (split `ecb_ciss_stress_stage4` `n=168` from `oecd_cli_stage4` `n=28`), `D2` (`Option A` `pair1_10y_curve`), `D3` (pure within-economy macro z-scoring without `is_TW` or country-suffixed splits [`D3-A1`]), `D3-Window` (`W5_2004_tw_us_overlap`, `2004-01..cutoff`), `D5` (`G1-17` Option A), `D6` (`Option 2` `gate1_parameters_v4.json`), plus **Orthogonal `1`-family `h >= 36` macro screening** (2026-12-17). **Conditionally Applied / Pending Confirmation (`§8.2`):** `D4a-macro` (selective macro smoothing policy options `S1` tri-evidence, `S2` high-confidence `P >= 94.7%`, `S3` zero-peeking nested `G1-19`, `S0` unsmoothed), `D4a-ratio` (`H3` ratio smoother), `D4b` (`H2` `piecewise_centered` sub-variant `pw_lin_iso` vs `pw`), `D4c` (`H5` `het` scale), and deferrable `D7` (`G1-25` prior + Stage 5+ architecture). |
| **10 Proposed Pre-Cutoff Windows (`W0..W9`)** | `W0_full_pre_cutoff` (`W0`: `1946-01`), `W1_50y_1969` (`W1`: `1969-01`, 50y), `W2_1980_weo_era` (`W2`: `1980-01`), `W3_1995_cbc_yield_era` (`W3`: `1995-01`, also referenced in early `§0` key as post-Cold-War/CBC `1990/1995`), `W4_1999_equity_start` (`W4`: `1999-01`), **`W5_2004_tw_us_overlap` (`W5`: `2004-01`, LOCKED `D3-Window`)**, `W6_per_col_matched_tw_us_start` (`Window W6`: per-col `max(TW_start, US_start)`), `W7_rolling_10y_causal` (`W7`: causal 120m), `W8_rolling_15y_causal` (`W8`: causal 180m), `W9_expanding_causal` (`W9`: causal `<= t`, `min_obs=12`). |

### 0.3 Statistical, Predictive, Transform & Confidence Metrics

| Term / Symbol | Full Definition & Role |
|---|---|
| `IPW` / `n_eff` / `SMD` | **Inverse Probability Weighting** (`N_h / n_h` sampling-frame weights) / **Kish Effective Sample Size** (`(sum w)^2 / sum w^2`) / **Standardized Mean Difference** (`(mean_sample - mean_frame) / pooled_sd`; balance target `<= 0.1`). |
| `SE`, `SE_company`, `SE_time_block`, `SE_eff`, `z`, `P(Delta > 0)` | **Standard Error** of paired candidate difference `Delta = score_A - score_B`: `SE_company` (`IPW` company-clustered SE), `SE_time_block` (paired across `5` `TB` folds), **`SE_eff = max(SE_company, SE_time_block)`**, Wald statistic **`z = Delta / SE_eff`**, and one-sided Gaussian confidence **`P(Delta > 0) = Phi(z)`** (`ci95_low/high` = `Delta +/- 1.96 * SE_eff`). |
| `SD` / `IQR` / `MAD` / `MAE` / `RMSE` / `MLE` | **Standard Deviation** / **Interquartile Range** (`p75 - p25`) / **Median Absolute Deviation** (`1.4826 * MAD`) / **Mean Absolute Error** (`mMAE`, `wMAE` in percentage points `pp`) / **Root Mean Squared Error** / **Maximum Likelihood Estimation**. |
| `VIF` / `ctw` / `cus` / `cond` / `RD_US` | **Variance Inflation Factor** (`>= 10` high, `1e12` singular) / Condition numbers within `TW` (`ctw`), within `US` (`cus`), and pooled (`cond`) / Rank-Deficient `US` folds (`RD_US`). |
| `PCA` / `PCA-2` / `AR(1)` / `EM` | **Principal Component Analysis** (`2` training-fitted orthogonal macro PCs in `Suite 8C`) / First-order Autoregressive process / **Expectation-Maximization** (`10`-step weighted Student-$t$ residual variance update in `het`). |
| `OLS` / `GLM` / `NN` / `BN` | **Ordinary Least Squares** / **Generalized Linear Model** / **Neural Network** / **Bayesian Network**. |
| `BH` / `BY` / `FDR` / `C_grid` / `delta_min` | **Benjamini–Hochberg** (`5%` primary `v4` FDR) / **Benjamini–Yekutieli** (`5%` arbitrary-dependence diagnostic `v4` FDR) / **False Discovery Rate** / Grid-Bayes posterior probability (`G1-23` `>= 0.88` `LOSO`; `G1-24` `>= 0.90` funding bar) / Minimum practical excess `log10` Score gain (`max(0.003, 10% pos_ctrl)` in `v4`). |
| `MNAR` / `MCAR` / `ECDF` | **Missing Not At Random** (`TWSE BWIBBU_d` omits `P/E` when `earnings <= 0`) / **Missing Completely At Random** / **Empirical Cumulative Distribution Function** (`train_ecdf_probit`). |
| `het_f` / `het_vs_eh` | Pure feature likelihood gain atop `het` baseline (`het_feature_gain_vs_empty_het`) / Combined feature + scale gain atop empty `homo` (`het_gain_vs_empty_homo`). |
| `H3` Smoother Codes | `rob_soft` = `robust_softsign`, `rob_soft_c3` = `robust_softsign_c3` (`c=3`), `rob_atan` = `robust_arctan`, `rob_rob_atan_c3` = `robust_arctan_c3`, `rob_tanh_c3` = `robust_tanh_c3`, `rob_sig` = `robust_sigmoid`, `rob_asinh` = `robust_asinh`, `yj_soft` = `yeo_johnson_softsign`, `winsor_p01_p99` = `1%–99%` winsorization, `train_ecdf_probit` = Empirical CDF probit. |
| `H2` Encoding Codes | `sc` = `symmetric_censored` `[ep, np]`, `pw` = `piecewise_centered` `[ep, np, ne]`, `pw_orth` = `piecewise_centered_orthogonal_resid`, `pw_lin_iso` = `linear_isolated_neg_ey_branch` (`[ep, np, ne, ep^2, ep*bm]`), `pw_quad` = `unconstrained_quad_on_h2` (adds `ne^2`), `us_cont` = `us_full_continuous` (`Panel B` U.S.-only SEC). |

### 0.4 Accounting, Market, Data Sources & `22` `ISO-2` Jurisdiction Codes

| Code Group | Full Expansion & Project Meaning |
|---|---|
| **Vendors & Protocols** | `AV` = Alpha Vantage (`24–25 req/day` US cap, `function=SPLITS`); `API` = Application Programming Interface; `HTTP` = Hypertext Transfer Protocol; `SIMULATED` = synthetic regression-test dataset. |
| **SEC EDGAR & Accounting** | `SEC` = U.S. Securities and Exchange Commission (`submissions.zip`, `companyfacts.zip`), forms `10-K` (annual), `10-KT` (transition), `10-Q` (quarterly), `20-F` (FPI); `XBRL` = eXtensible Business Reporting Language; `DEI` = Document & Entity Information cover-page taxonomy; `GAAP` = Generally Accepted Accounting Principles; `ASC` = Accounting Standards Codification (`ASC 842` / `606`); `FY` = Fiscal Year; `TTM` = Trailing Twelve Months; `WAVG` = Weighted Average shares; `P/E` = Price-to-Earnings; `P/B` = Price-to-Book; `EY` = `earnings_yield`; `BVPS` = Book Value Per Share; `EPS` = Earnings Per Share; `VWAP` = Volume-Weighted Average Price; `SIC` = Standard Industrial Classification; `FPI` = Foreign Private Issuer. |
| **Taiwan Stock Exchange (`TWSE`)** | `FMSRFK` = monthly stock price/high/low/turnover; `MI_INDEX` = daily market close/index; `BWIBBU_d` = daily `P/E`, `P/B`, dividend yield; `TWT49U` / `TWTAUU` / `TWTAVU` / `TWTB8U` = ex-rights/ex-dividend, capital-reduction, and par-value reference tables. |
| **Macro & Academic Sources** | `IMF` = International Monetary Fund (`WEO` = World Economic Outlook, `GDD` = Global Debt Database, `SDMX` = Statistical Data and Metadata eXchange); `BIS` = Bank for International Settlements (`DSR` = Debt Service Ratio); `BLS` = U.S. Bureau of Labor Statistics; `BEA` = Bureau of Economic Analysis; `Fed DDP` = Federal Reserve Board Data Download Program (`CMT` = Constant Maturity Treasury, `CP` = Commercial Paper); `CB` = Central Bank; `CBC` = Central Bank of the Republic of China (Taiwan); `ECB CISS` = European Central Bank Composite Indicator of Systemic Stress (`ecb_ciss_monthly`); `OECD CLI` = Organisation for Economic Co-operation and Development Composite Leading Indicator (`oecd_cli_index`); `GPR` = Geopolitical Risk (Caldara–Iacoviello); `EPU` = Economic Policy Uncertainty; `CAPE` = Cyclically Adjusted `P/E` (Shiller); `QE` / `ZIRP` = Quantitative Easing / Zero Interest-Rate Policy; `MTS` = U.S. Monthly Treasury Statement; `PAI` = Probability for AI (`Code in Place 2026`). |
| **`22` `ISO-2` Macro Panel Economies** | `AR` Argentina, `AU` Australia, `BM` Bermuda, `BR` Brazil, `CA` Canada, `CH` Switzerland, `CL` Chile, `CN` China, `GB` United Kingdom, `HK` Hong Kong, `IL` Israel, `IN` India, `JP` Japan, `KR` South Korea, `KY` Cayman Islands, `MX` Mexico, `MY` Malaysia, `SG` Singapore, `TW` Taiwan, `US` United States, `XM` Euro Area, `ZA` South Africa. |

### 0.5 Compact Table Token Key

| Token | Exact Meaning |
|---|---|
| `b2b` / `fam` / `m_primary` / `N_total` | Back-to-Back adjacent months / Candidate families / Confirmatory primary family count (`16`) / Total permutation placebo count (`2,200`) |
| `mcap` / `ey` / `bm` / `lam` / `un` | Market capitalization / `earnings_yield` / `book_to_market` / Ridge regularization penalty $\lambda$ / Unsmoothed `W5_2004` z-score (`unsmoothed_w5_z`) |
| `dmu` | `abs(mean_TW - mean_US)` shift between `TW` and `US` z-score means across `2004–2018` |
| `r2l` / `r2q` / `r2_quad` | Out-of-fold linear / quadratic $R^2$ predicting `is_TW` from model features (exchange-identity leakage; `<= 0` is safe) |
| `lev` / `max_lev` / `max\|x\|` / `max_abs_x_te` | Maximum hat-matrix leverage `max_i h_ii` across test observations / Maximum out-of-sample predictor magnitude `max_ij \|X_te[i, j]\|` |
| `cs3` / `tb3` / `dec3` / `dec5` | Mean `CS`, `TB`, and deciding `min(CS, TB)` IPW $\log_{10}$ likelihood gain across `3` views (`tier1, h1, h12`) or `5` views (`tier1, h1, h12, h36, h60`) |
| `m95` / `w95` / `mMAE` / `wMAE` / `calErr95` / `cal12` / `out50` | Empirical `95%` `PIT-cdf` coverage for midpoint `m` and positive gap `w > 0` / Mean `MAE` (`pp`) for `m` and `w` / Mean `|cov95 - 0.95|` calibration error (`cal12` = at `h12`) / Count of views (`0..3`) clearing `+0.5 * SE_eff` (`G1-19` `50%` tie band) |
| `c` / `cost_rank` | Parsimony complexity rank (`1` = simplest linear/closed-form; higher = extra branch/power/interaction/smoothing parameters) |

---

## 1. Stage 4 Closure & Scope Summary

At Stage 4 close (`213` aligned open training companies = `177` TW + `36` US; `35,138` Tier-1 rows; `140,552` Tier-2 rows across `h = {1, 12, 36, 60}`; `116/116` protected scarce-quota Tier-1 backups intact; `0` locked-test companies aligned):

- **Open `Q1_18` (`<= 2018-12`, `h=1`, `observed_full_month`):** **`168` companies** (`137` TW + `31` US), **`20,349` company-month pairs** out of `20,836` in-role pairs (`20,349 / 20,972` Tier-1 rows), Kish `n_eff` = **`54.6102`** under Option `3a` (`55.8813` under Option `3b`), covered feasible pool share = **`43.29%`** across **`7` covered strata** (`S00`, `S02`, `S03`, `S04`, `S05`, `S09`, `S14`), and **`228` back-to-back months**.
- **Candidate Families (`23` Stage-4-Close -> `24` Post-`H6-Split` + `3` Built-In Controls):** **`15 / 23`** Stage-4 families (now **`16 / 24`** under locked `H6-Split`) meet `n >= 30` companies in open `Q1_18 h=1`; **`8 / 24`** remain `< 30` due to the external US/OECD `24 req/day` Alpha Vantage cap (`19–28` US/SEC/Treasury/OECD companies).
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
- **Precision (`Stage 2` Census):** `37 / 37` datasets have validated `unit_record_valid = yes` (`18` monthly, `8` quarterly, `8` annual, `3` daily), exact `10-K/10-Q/20-F` `period_start..period_end` and `filed_date <= buy_month-31` `PIT-filing` gating in Tier 2, and exact month-end `BWIBBU_d`/`MI_INDEX`/`FMSRFK` dates in TW.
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

| Held-Out Stratum | Held Cos / Rows | Baseline Joint Score | `m` Calib Verdict (`50%` / `90%` / `95%` `PIT-cdf`) | `w > 0` Calib Verdict (`95%` `PIT-cdf`) | Obs `p(w=0)` / Pred `p0` | Out-of-Stratum Gain `lag1_w_gap` / `div_alt_rank` |
|---|---|---|---|---|---|---|
| `S00_very_complete` | `27 / 4,211` | `0.8111` | **`overconfident`** (`47.0% / 87.5% / 92.8%`) | `calibrated` (`94.0%`) | `0.0000 / 0.0003` | `+0.0769` / `+0.0142` |
| `S02` (TW `2000_2009`) | `34 / 5,561` | `0.9661` | `calibrated` (`50.3% / 89.9% / 95.2%`) | `underconfident` (`96.2%`) | `0.0002 / 0.0002` | `+0.0531` / `+0.0236` |
| `S03` (TW `2010_on`) | `32 / 1,778` | `1.0770` | `underconfident` (`54.0% / 93.5% / 96.7%`) | `underconfident` (`97.5%`) | `0.0000 / 0.0002` | `+0.0450` / `+0.0148` |
| `S04` (TW `pre_2000`) | `34 / 5,953` | `0.9935` | `underconfident` (`55.2% / 91.8% / 96.3%`) | `overconfident` (`93.3%`) | `0.0005 / 0.0001` | `+0.0605` / `+0.0189` |
| `S05` (TW delisted) | `37 / 2,451` | `0.7606` | **`overconfident`** (`42.7% / 85.2% / 92.3%`) | `calibrated` (`93.6%`) | `0.0000 / 0.0003` | `+0.0404` / `+0.0004` |

- **`G1-23` Adaptive Grid-Bayes (`tau` half-normal `0.88`) `90%` Predictive Interval (`PI`) Leave-One-Out (`LOO`) Transfer (`5/5` Strata Inside `90%` `PI` Across All `4` Benchmarks; each held-out stratum's observed gain is tested against the hierarchical posterior predictive distribution fitted on the remaining `4` strata):**
  - `lag1_w_gap`: `mu = +0.05601`, `tau = 0.02863`, `5/5` Leave-One-Out (`LOO`) inside `90%` `PI`.
  - `shares_payouts_alt_rank`: `mu = +0.01739`, `tau = 0.00675`, `5/5` `LOO` inside `90%` `PI`.
  - `gov_debt_gdp_primary`: `mu = +0.00723`, `tau = 0.01387`, `5/5` `LOO` inside `90%` `PI`.
  - `inflation_primary`: `mu = -0.00386`, `tau = 0.00537`, `5/5` `LOO` inside `90%` `PI`.

---

## 5. Pre-Modeling Data Quality & Structural Hazard Audit (Uniform 5-Part Structure)

Cross-checking all `20,349` open `Q1_18 h=1` rows (`0` duplicate keys, `0` target/horizon/causal invariant violations across `h={1,12,36,60}` and Tier 1, `0` non-finite floats across `21,362` macro rows, and verified unadjusted Alpha Vantage `7. dividend amount` matching `SPLITS` events) confirmed **zero remaining pipeline parsing/unit/formula bugs**. However, **`compute_cross_market_confounding_and_asymmetry_audit()`** isolated **six genuine structural data hazards** (`H1`–`H6`) that distort naive Stage 5+ screening or predictive models unless mitigated consistently. Each hazard below is organized uniformly across five standardized parts (`Diagnostic Evidence`, `Modeling Implication`, `Mitigation Design & Exact Mathematical Specification`, `Single-Hazard Benchmark Evidence`, `Current Status & Decision Link`).

### 5.1 Hazard #1 (`H1`) — Severe Cross-Market Exchange Confounding in Shared Macro Levels

#### 5.1.1 Diagnostic Evidence

Seven shared macroeconomic columns correlate strongly with `is_TW` (`|r| = 0.652–0.955`), three with **completely disjoint TW vs US support**:

| Shared Column | `r(col, is_TW)` | Disjoint Ranges? | TW Range `[min, p50, max]` | US Range `[min, p50, max]` |
|---|---|---|---|---|
| `imf_gov_revenue_gdp` | **`-0.9547`** | **`True`** | `[15.05, 16.09, 18.43]` | `[28.22, 30.85, 47.02]` |
| `imf_gdp_per_capita_usd` | **`-0.9262`** | `False` | `[14,041, 20,839, 25,102]` | `[19,630, 48,471, 60,293]` |
| `imf_gov_debt_gdp` | **`-0.9187`** | **`True`** | `[32.1, 35.9, 39.2]` | `[53.5, 95.7, 107.5]` |
| `imf_current_account_gdp` | **`+0.8803`** | **`True`** | `[4.0, 8.9, 14.0]` | `[-5.8, -2.7, 3.3]` |
| `gpr_home_country_index` | **`-0.8497`** | `False` | `[0.000, 0.026, 0.209]` | `[0.057, 2.043, 13.229]` |
| `home_10y_yield` | **`-0.6949`** | `False` | `[0.66, 1.47, 2.97]` | `[0.611, 3.000, 6.66]` |
| `imf_gov_balance_gdp` | **`+0.6522`** | `False` | `[-4.3, -0.9, 0.1]` | `[-13.2, -4.4, 0.2]` |

- **Ad-Hoc Open-`Q1_18` Stress Test (`folds 1–3` [`101` cos, `13,064` rows] -> `folds 4–5` [`67` cos, `7,285` rows], Option `2A`):**
  - `imf_gov_debt_gdp`: Pooled `raw_level_only` gives **`+0.00093`** (`< is_tw_only = +0.00342`), whereas **`within_economy_z_only = +0.01008`** (`10.8×` larger!) and `is_tw + within_economy_z = +0.01386` (`+0.01044` net of exchange).
  - `imf_current_account_gdp`: `is_tw_only = +0.00456`, `raw_level_only = +0.01212`, `within_economy_z_only = +0.01023`, `is_tw + within_economy_z = +0.01466` (`+0.01011` net of exchange).
  - `gpr_home_country_index`: `is_tw_only = +0.00415` exceeds `raw_level_only = +0.00324` (`r = -0.850` makes raw GPR act mainly as an inferior US/TW proxy!), leaving `+0.00014` net of exchange (`is_tw + within_economy_z = +0.00429`).

**Table 5.1A — Pre-Cutoff History Starts in `macro_monthly_panel.tsv` (`<= 2018-12`, Shared `TW + US` Series + Selected `BIS` Credit Series)**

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

#### 5.1.2 Modeling Implication

Per `W6 Alignment. Beyond PAI.ipynb` Cells 8–9, a pooled linear/`GLM` screening or prediction model fed raw cross-market macro levels without an exchange/stratum intercept or within-economy de-meaning mistakes baseline Taiwan-vs.-US stock-price range volatility differences (`mean w_gap = 0.2095` US [`sd = 0.1771`] vs. `0.1661` TW [`sd = 0.1104`]; `sd(m_direction) = 0.1011` US vs. `0.0796` TW; unweighted Pearson / point-biserial `|r| = 0.652–0.955`) for fiscal or geopolitical causality on stock prices. Moreover, asymmetric historical starts (`US 1953` vs `TW 1994` on `home_10y_yield`) induce a nonzero `(mean_TW - mean_US)` shift `dmu` unless matched to a common overlap baseline.

#### 5.1.3 Mitigation Design & Exact Mathematical Specification

- **Locked Within-Economy Z-Scoring (`D3` / `D3-A1`, Entry `252` + `D3-Window = W5_2004_tw_us_overlap`, Entry `257`):** Transform macroeconomic level series into within-economy z-scores
  $$z_{i,e,t} = \frac{x_{e,t} - \mu_{\text{train}}(e)}{\sigma_{\text{train}}(e)}$$
  fitted strictly over **`2004-01` through each quadrant's cutoff** (`2004-01..2018-12` for `Q1_18`, purged of held-out `TB` test blocks inside `CV`) using `macro_monthly_panel.tsv` inside isolated `model_preprocessed/<model_id>/`, explicitly **omitting `is_TW` and country-suffixed column splits** (`imf_gov_revenue_gdp_tw` / `*_us`, per `W6 Alignment. Beyond PAI.ipynb` Cell 46). Frozen per-economy training moments `(mu_train(e), sigma_train(e))` are reused on test and future inputs (or an unseen jurisdiction's own pre-prediction historical macro baseline if a new market is added).
- **Exact Upstream `macro_monthly_panel.tsv` Sources (`<= 2018-12`, All `22` Economies):** IMF WEO (`imf_sdmx`, `raw/stage2_measures/imf_weo_*.json`: `20/22` economies `AR, AU, BR, CA, CH, CL, CN, GB, HK, IL, IN, JP, KR, MX, MY, SG, TW, US, XM, ZA` for `imf_gov_debt_gdp`, `imf_gov_revenue_gdp`, `imf_gov_balance_gdp`, `imf_current_account_gdp`, `imf_gdp_per_capita_usd`; `BM`/`KY` absent), BIS Bulk (`bis_bulk`, `raw/stage2_measures/bis_WS_TC_csv_col.zip`, `bis_WS_CREDIT_GAP_csv_col.zip`, `bis_WS_DSR_csv_col.zip`: `19/22` excluding `TW, BM, KY` for `bis_credit_priv_gdp_adj_a` & `bis_credit_gap_adj_a`, `14/22` for `bis_dsr_priv`), IMF Global Debt Database (`raw/stage2_measures/imf_Privatedebt_all.json`, `imf_HH_ALL.json`, `imf_NFC_ALL.json`: `10/22`), Caldara–Iacoviello GPR (`raw/stage4_academic/gpr_caldara_iacoviello.xls`: `18/22` excluding `BM, KY, SG, XM`), sovereign yields & short rates (`fed_ddp_H15.zip`, `cbc_EG41M01en.json`, `cbc_EG43M01en.json`, `ecb_ea_10y_yield.csv`, `bis_WS_CBPOL_csv_col.zip`: `3/22` `TW, US, XM` for `home_10y_yield` & `home_yield_curve`; `19/22` for `home_short_rate`), and central-bank balance sheet growth (`fed_ddp_H41.zip` + `cbc_EF01M01en.json`: `2/22` `TW, US` for `home_cb_balance_sheet_12m_pct`).
- **Selective Macro Smoothing Rules (`D4a-macro`, `Suite 9A`):** Evaluate bounded transforms (`robust_softsign`, `robust_softsign_c3`, `robust_arctan`, `yeo_johnson_softsign`) fitted strictly on training-fold `W5_2004` macro z-scores vs unsmoothed `unsmoothed_w5_z` under **`heteroscedastic` (`het`)** and `homoscedastic` (`homo`) scales, screening **1 macro column / 1 family at a time** (locked student directive 2026-12-17) across `tier1`, `h1`, and `h12`:
  1. `macro_selective_tri_evidence` (`tri`): smooth a confirmatory column ONLY when **all three** empirical criteria pass simultaneously under `het`: (i) `3`-view `dec3` improvement (`pos_outside_50pct_views >= 2` views clearing `+0.5 * SE_eff` in `TB`, AND pooled `3`-view `Delta_ipw > 0`), (ii) non-degraded mean `MAE` (`mMAE` or `wMAE` improves/matches), and (iii) non-degraded `95%` `PIT-cdf` calibration (`delta(calErr95) <= 0`).
  2. `macro_rule_nested_inner_g119` (`nested`, zero outer peeking): inside each outer `TB` fold, select `smoothed` vs `unsmoothed` on the inner purged training folds using `G1-19` `50%`-SE parsimony.
  3. `macro_rule_unsupervised_tail_gate` (`tail`, zero-`Y` rule): smooth inside training fold iff `excess_kurtosis(z_tr) > 3.0` or `max |z_tr| > 4.5`.
  4. Blanket baselines (`macro_none`, `macro_all_softsign`, `macro_all_c3_softsign`).

#### 5.1.4 Single-Hazard Benchmark Evidence

**Table 5.1B — Head-to-Head Comparison of All `10` Proposed Hazard #1 Pre-Cutoff Baseline Windows (`Suite 7B`, Open `Q1_18`)**

*(Higher predictive likelihood gain is better; lower `10y |dmu|` and lower exchange-identity leakage `r2l` / `r2q` are better. Rows `W7–W9` use `CS`-only on `imf_gov_debt_gdp` and `home_cb_balance_sheet_12m_pct` because early purged `TB` folds lack `>= 12` trailing US months—see comparability note below.)*

| Window ID (`cost_rank`) | Rule / Start | `10y abs(dmu)` | `H4_2col` Leak `r2l / r2q` | `6m` Leak `r2l / r2q` (`max abs(r)`) | `home_10y_yield` `cs3 / tb3 / dec3` | `imf_gov_debt_gdp` `cs3 / tb3` | `imf_current_account` `cs3 / tb3 / dec3` | `home_cb_bs_12m` `cs3 / tb3 / dec3` | `6m` Ridge `dec3` (`h1 tb / h12 tb / h36 tb`) |
|---|---|---|---|---|---|---|---|---|---|
| `W0_full_pre_cutoff` (`1`) | `1946-01..cutoff` | `0.517` | `+0.152 / +0.609` | `+0.392 / +0.803` (`0.603`) | `-0.01165 / -0.00702 / -0.01363` | `+0.00750 / +0.00058` | `+0.00910 / +0.00284 / +0.00209` | **`+0.00854 / +0.01267 / +0.00775`** (`G1-19` `t1..h36`) | `-0.03259` (`-0.028 / -0.044 / -1.385`) |
| `W1_50y_1969` (`1`) | `1969-01..cutoff` (`50y`) | `0.657` | `+0.265 / +0.765` | `+0.522 / +0.875` (`0.694`) | `-0.01525 / -0.01101 / -0.01836` | `+0.00750 / +0.00058` | `+0.00910 / +0.00284 / +0.00209` | **`+0.00854 / +0.01267 / +0.00775`** | `-0.03160` (`-0.025 / -0.050 / -1.184`; `G1-19 t1`) |
| `W2_1980_weo_era` (`1`) | `1980-01..cutoff` | `0.447` | `+0.097 / +0.504` | `+0.320 / +0.782` (`0.551`) | `-0.00972 / -0.00733 / -0.01283` | `+0.00750 / +0.00058` | `+0.00910 / +0.00284 / +0.00209` | **`+0.00854 / +0.01267 / +0.00775`** | `-0.03273` (`-0.028 / -0.043 / -1.366`) |
| `W3_1995_cbc_yield_era` (`1`) | `1995-01..cutoff` | `0.396` | `+0.051 / +0.378` | `+0.197 / +0.638` (`0.470`) | `-0.00071 / -0.00175 / -0.00452` | `+0.00726 / +0.00025` | `+0.00636 / -0.00046 / -0.00188` | `+0.00603 / +0.00919 / +0.00342` | `-0.03315` (`-0.028 / -0.045 / -1.283`) |
| `W4_1999_equity_start` (`1`) | `1999-01..cutoff` | `0.422` | `-0.000 / +0.271` | `+0.056 / +0.595` (`0.405`) | `+0.00055 / -0.00178 / -0.00371` | `+0.00694 / +0.00180` | `+0.00292 / +0.00219 / -0.00063` | `+0.00535 / +0.00766 / +0.00211` | `-0.03422` (`-0.029 / -0.040 / -1.953`) |
| **`W5_2004_tw_us_overlap`** (`1`) | `2004-01..cutoff` | `0.499` | **`-0.068 / -0.054`** | **`-0.037 / +0.317`** (`0.221`) | **`+0.00389 / +0.00350 / +0.00131`** (`G1-19 t1..h12`) | `+0.00566 / +0.00154` | `+0.00285 / +0.00461 / +0.00101` | `+0.00530 / +0.00822 / +0.00284` | **`-0.02332`** (`-0.024 / -0.020 / -2.052`; `G1-19 h1/h12`) |
| `Window W6` (`2`, matched start) | Per-col `max(TW,US)` | `0.392` | `+0.050 / +0.379` | `+0.184 / +0.596` (`0.470`) | `-0.00071 / -0.00173 / -0.00449` | `+0.00592` / **`+0.00297`** | `+0.00783 / +0.00012 / -0.00078` | `+0.00530 / +0.00819 / +0.00281` | `-0.03067` (`-0.026 / -0.039 / -1.063`) |
| `W7_rolling_10y_causal` (`2`) | Causal `120m` (`min_obs=12`) | `0.085` | `-0.018 / +0.201` | `+0.079 / +0.483` (`0.195`) | `+0.00589 / +0.00162 / +0.00162` | `+0.00225 / None (CS-only)` | `+0.00303 / -0.00112 / -0.00165` | `+0.00741 / None (CS-only)` | `-0.08119` (`-0.045 / -0.096 / -0.492`; `G1-19 h60`) |
| `W8_rolling_15y_causal` (`2`) | Causal `180m` (`min_obs=12`) | `0.171` | `-0.073 / +0.272` | `+0.062 / +0.543` (`0.289`) | `+0.00695 / -0.00616 / -0.00616` | `+0.00165 / None (CS-only)` | **`+0.00550 / +0.00695 / +0.00431`** | `+0.00593 / None (CS-only)` | `-0.10920` (`-0.045 / -0.110 / -0.582`) |
| `W9_expanding_causal` (`2`) | Causal `<= t` (`min_obs=12`) | `0.239` | **`+0.016 / +0.062`** | `+0.071 / +0.516` (`0.399`) | `-0.00171 / -0.00701 / -0.00701` | `+0.00252 / None (CS-only)` | `+0.00827 / +0.00455 / +0.00357` | `+0.00851 / None (CS-only)` | **`-0.02154`** (`-0.017 / -0.030 / -0.449`; `G1-19 h36`) |

- **Comparability Guard (`W7–W9`) & `1980-01` (`W2`) Check:** On `imf_gov_debt_gdp` (`US 2001-01`) and `home_cb_balance_sheet_12m_pct` (`US 2003-12`), `W7–W9` return `cv_mode = company_split_only_tb_purged_empty` (`tb = None`); on true `CS`-only (`cs3`), `W0/W1/W2` achieves `+0.00854` on `home_cb_balance_sheet_12m_pct` alongside `TB = +0.01267`, vs `W9` `+0.00851`. On `1980-01` (`W2`), `11/13` shared `TW+US` series already begin `>= 1980-01`, so `W2` leaves `imf_gov_debt_gdp` / `imf_current_account_gdp` / `gpr` / `cb_bs` identical to `W0`/`W1` while trimming pre-1980 `home_10y_yield` (`US 1953-04`); however `W5_2004` reduces `6m` `r2l` further to `-0.037` (`max|r| = 0.221`) and wins `G1-19 TB` on `home_10y_yield` (`t1..h12`) and `6m` (`h1/h12`).

**Table 5.1C — Legacy `Suite 8A-1` & `8A-3` Under `W5_2004` (`homo` Scan + `6`-Macro Out-of-Regime Extrapolation)**

- *`Suite 8A-1` (`homo`, `19` confirmatory macros, `G1-19` `TB`):* `11/19` macros beat `un` on `>= 1` view (`bis_credit_priv_gdp_adj_a` `+0.03381`, `home_credit_spread` `+0.01344`, `imf_gov_debt_gdp` `+0.00329`, `home_m2_12m_pct` `+0.00312`, `epu_global_index` `+0.00258`, `home_10y_yield` `+0.00149`, `imf_cpi_annual_pct` `+0.00130`, `bis_credit_gap_adj_a` `+0.00060`), while `8/19` keep `un` across all `3` views (including `kf_home_mkt_rf` `+0.01380`, `home_cb_balance_sheet_12m_pct` `+0.00234`, `gpr_home_country_index` `-0.00258`).
- *`Suite 8A-3` Out-of-Regime Extrapolation (`6`-macro Ridge, `2004–2007 <-> 2010–2018`, `n_tr = 4,294 <-> n_te = 12,676` on `h1`):* `macro_none` produces `max_abs_x_te = 57.69` (`2004–2007 -> 2010–2018`) and `12.27` (reverse), causing linear extrapolation collapse (`h1`: `-0.28586` fwd / `-0.47176` rev; `h12`: `-0.18358` / `-0.03896`); `macro_heavy_only_softsign` still hits `57.69` (`-0.29422` / `-0.51789` on `h1`). By contrast, `macro_all_softsign` caps `max|x| <= 2.92` (`-0.00635` fwd / `+0.00288` rev on `h1`; `-0.02969` / `+0.00501` on `h12`), and `macro_all_c3_softsign` caps `max|x| <= 5.12` (`-0.02293` / `-0.04875` `h1`; `-0.03738` / `+0.02486` `h12`).

**Table 5.1D — `Suite 9A` Locked `1`-Family Orthogonal Selective Macro Smoothing Benchmark (All `25` Macro Columns, `Q1_18`, `het` Scale)**

*(Evaluated via `core/stage5_selective_smoothing_and_h2_confidence_diagnostics.py` [`--max-workers 5`, exit `0`] strictly 1 column / 1 family at a time under locked `W5_2004 + het`. `d` = paired `3`-view `Delta_ipw` vs `un`; `z` / `P` = `Delta / SE_eff` & `Phi(z)`; `tb` = `TB` fold wins `/ 5`; `out50` = views `/ 3` clearing `+0.5 * SE_eff`; `dM, dW, dC` = `rob_soft - un` change in `mMAE (pp)`, `wMAE (pp)`, and `calErr95` [`< 0` improves]; `Ext` = worst `het` extrapolation gain `un -> rob_soft` across `2004–2007 <-> 2010–2018` [`N/A` when short-span/single-window]; `Nest` = zero-peeking outer-fold `nested_inner_g119` folds smoothed `/ 15` and `Delta / z`.)*

| Macro Column (`19` Conf `conf` + `6` Expl `expl`) | `Class` | `tri_s / tri_b / tail` | `kurt / max\|z\|` | `un` `dec3` | `rob_soft` `dec3` (`d`, `z`, `P`, `tb`, `out50`) | `dM / dW / dC` (`rob_soft - un`) | `Best Smoother` (`dec3`, `d`, `z`, `P`, `out50`) | `Nest` `/15` (`d`, `z`) | `Ext` (`un -> rob_soft`) |
|---|---|---|---|---|---|---|---|---|---|
| `epu_global_index` (`conf`) | **`SMOOTH`** | `T / T / F` | `+0.02 / 2.95` | `+0.00116` | `+0.00330` (`+0.00361, +2.37, 99.1%, 5/5, 2/3`) | `-0.0390 / -0.0462 / -0.00072` | `yj_soft` (`+0.00365, +0.00431, +2.61, 99.5%, 2/3`) | `7/15 (+0.00322, +2.27)` | `-0.5830 -> -0.0781` |
| `home_m2_12m_pct` (`conf`) | **`SMOOTH`** | `T / T / F` | `-0.09 / 3.01` | `+0.00161` | `+0.00474` (`+0.00432, +1.61, 94.7%, 4/5, 3/3`) | `-0.0821 / -0.0124 / -0.00174` | `rob_atan` (`+0.00507, +0.00439, +2.00, 97.7%, 3/3`) | `11/15 (+0.00220, +1.50)` | `-0.1767 -> -0.0684` |
| `bis_credit_priv_gdp_adj_a` (`conf`) | **`SMOOTH`** | `T / T / T` | `+1.86 / 12.35` | `-0.06966` | `-0.03379` (`+0.03540, +0.99, 83.8%, 2/5, 3/3`) | `-0.0550 / -0.3311 / -0.01220` | `rob_soft` (`-0.03379, +0.03540, +0.99, 83.8%, 3/3`) | `12/15 (+0.03128, +0.87)` | `-0.0694 -> -0.0090` |
| `home_10y_yield` (`conf`)* | **`SMOOTH`** | `T / T / T` | `+0.18 / 6.12` | `-0.00226` | `+0.00127` (`+0.00659, +0.98, 83.7%, 3/5, 2/3`) | `-0.1218 / -0.0411 / -0.00012` | `rob_soft` (`+0.00127, +0.00659, +0.98, 83.7%, 2/3`) | `8/15 (+0.00322, +0.96)` | `-1.0296 -> -0.2252` |
| `home_credit_spread` (`conf`) | **`SMOOTH`** | `F / T / T` | `+1.72 / 8.70` | `-0.02179` | `-0.01126` (`+0.01035, +0.59, 72.1%, 2/5, 1/3`) | `-0.0094 / -0.0792 / -0.00118` | `rob_atan` (`-0.01071, +0.01110, +0.65, 74.2%, 2/3`) | `4/15 (-0.00135, -0.94)` | `-0.5028 -> -0.0760` |
| `bis_credit_gap_adj_a` (`conf`) | **`SMOOTH`** | `F / T / F` | `-1.38 / 2.56` | `-0.00085` | `-0.00132` (`+0.00192, +0.37, 64.3%, 3/5, 1/3`) | `+0.0399 / -0.0473 / -0.00122` | `yj_soft` (`-0.00003, +0.00548, +0.68, 75.3%, 2/3`) | `7/15 (+0.00013, +0.04)` | `-0.0256 -> -0.0044` |
| `imf_gov_debt_gdp` (`conf`) | `EXTRAP_ONLY` | `F / F / T` | `-0.78 / 4.71` | `+0.00074` | `+0.00455` (`+0.00519, +1.12, 86.9%, 3/5, 1/3`) | `-0.0088 / -0.0723 / -0.00161` | `rob_atan` (`+0.00521, +0.00536, +1.32, 90.7%, 1/3`) | `7/15 (+0.00489, +2.72)` | `-2.2854 -> -0.4240` |
| `imf_cpi_annual_pct` (`conf`) | `EXTRAP_ONLY` | `F / F / F` | `-0.05 / 2.34` | `-0.00268` | `-0.00189` (`+0.00162, +1.44, 92.6%, 5/5, 2/3`) | `+0.0395 / -0.0266 / -0.00044` | `rob_atan` (`-0.00188, +0.00119, +1.17, 87.9%, 2/3`) | `9/15 (+0.00207, +2.82)` | `-0.4387 -> -0.0832` |
| `imf_current_account_gdp` (`conf`) | `EXTRAP_ONLY` | `F / F / F` | `-0.92 / 3.70` | `+0.00389` | `+0.00275` (`+0.00415, +0.51, 69.4%, 3/5, 0/3`) | `-0.1094 / -0.1451 / -0.00008` | `rob_soft_c3` (`+0.00380, +0.00351, +0.58, 71.8%, 2/3`) | `10/15 (-0.00027, -0.20)` | `-0.9817 -> -0.1583` |
| `cbpol_rate` (`conf`) | `EXTRAP_ONLY` | `F / F / T` | `+0.98 / 8.74` | `-0.00049` | `+0.00209` (`+0.00199, +0.42, 66.4%, 4/5, 1/3`) | `+0.0859 / -0.0700 / -0.00041` | `yj_soft` (`+0.00308, +0.00437, +0.48, 68.3%, 0/3`) | `2/15 (+0.00044, +0.46)` | `-0.0154 -> +0.0007` |
| `shiller_cape` (`conf`) | `EXTRAP_ONLY` | `F / F / T` | `+2.57 / 6.29` | `-0.01516` | `-0.00846` (`+0.00656, +0.32, 62.4%, 2/5, 0/3`) | `-0.0049 / -0.0074 / -0.00007` | `yj_soft` (`-0.00824, +0.00681, +0.32, 62.6%, 0/3`) | `8/15 (+0.00126, +0.31)` | `-0.3834 -> -0.0218` |
| `home_yield_curve` (`conf`) | `KEEP_UNSM` | `F / F / F` | `-0.24 / 3.76` | `-0.00726` | `-0.00550` (`+0.00170, +0.86, 80.4%, 3/5, 1/3`) | `-0.0647 / +0.0041 / +0.00024` | `yj_soft` (`-0.00521, +0.00198, +0.81, 79.2%, 1/3`) | `2/15 (+0.00060, +0.86)` | `-0.0192 -> -0.0229` |
| `bis_real_eer_broad` (`conf`) | `KEEP_UNSM` | `F / F / F` | `-0.24 / 4.10` | `-0.01047` | `-0.01007` (`+0.00114, +0.33, 63.1%, 2/5, 0/3`) | `+0.0030 / +0.0140 / +0.00080` | `rob_soft` (`-0.01007, +0.00114, +0.33, 63.1%, 0/3`) | `6/15 (-0.00008, -0.15)` | `-0.0193 -> -0.0117` |
| `ecb_ciss_monthly` (`conf`) | `EXTRAP_ONLY` | `F / F / F` | `+2.19 / 4.32` | `+0.00464` | `+0.00162` (`-0.00288, -0.40, 34.5%, 2/5, 1/3`) | `-0.0097 / +0.0780 / +0.00116` | `rob_soft_c3` (`+0.00248, -0.00207, -0.44, 32.9%, 1/3`) | `3/15 (+0.00071, +0.86)` | `-0.0742 -> -0.0331` |
| `wg_baa_aaa_spread` (`conf`) | `EXTRAP_ONLY` | `F / F / T` | `+6.31 / 4.90` | `+0.00258` | `+0.00062` (`-0.00261, -0.62, 26.8%, 1/5, 1/3`) | `+0.0483 / +0.0851 / +0.00028` | `rob_atan` (`+0.00095, -0.00226, -0.55, 29.2%, 1/3`) | `4/15 (-0.00093, -0.67)` | `-0.1843 -> -0.0743` |
| `home_cb_balance_sheet_12m_pct` (`conf`) | `EXTRAP_ONLY` | `F / F / T` | `+3.07 / 4.22` | `+0.00274` | `-0.00042` (`-0.00974, -0.66, 25.5%, 1/5, 0/3`) | `-0.0324 / +0.1287 / +0.00064` | `rob_soft_c3` (`+0.00061, -0.00748, -0.62, 26.8%, 0/3`) | `3/15 (-0.00894, -0.60)` | `-0.8895 -> -0.0701` |
| `kf_home_mkt_rf` (`conf`) | `KEEP_UNSM` | `F / F / T` | `+2.38 / 4.71` | `+0.01304` | `+0.01014` (`-0.00226, -1.10, 13.5%, 0/5, 0/3`) | `+0.0297 / +0.0238 / +0.00003` | `rob_soft_c3` (`+0.01105, -0.00188, -2.01, 2.2%, 0/3`) | `5/15 (-0.00024, -0.54)` | `-0.0060 -> -0.0033` |
| `tw_fx_deposits_12m_pct` (`conf`) | `EXTRAP_ONLY` | `F / F / F` | `+0.10 / 3.34` | `-0.00825` | `-0.00962` (`-0.00146, -1.30, 9.7%, 2/5, 0/3`) | `-0.0020 / +0.0191 / +0.00007` | `rob_soft_c3` (`-0.00925, -0.00102, -1.08, 14.1%, 0/3`) | `3/15 (-0.00032, -1.20)` | `-0.0474 -> -0.0349` |
| `gpr_home_country_index` (`conf`) | `KEEP_UNSM` | `F / F / T` | `+59.30 / 24.28` | `-0.00302` | `-0.00674` (`-0.00444, -1.92, 2.7%, 1/5, 0/3`) | `-0.0068 / +0.0567 / +0.00124` | `rob_soft_c3` (`-0.00602, -0.00361, -1.89, 2.9%, 0/3`) | `1/15 (-0.00033, -1.17)` | `-0.0094 -> -0.0071` |
| `us_treasury_deficit_outlay_pct` (`expl`) | `EXPL_SMOOTH` | `T / T / F` | `-0.65 / 2.41` | **`-35.37876`** | **`-0.18215`** (`+33.85891, +5.32, 100.0%, N/A, 2/3`) | **`-17.0864 / -1.787e8 / -0.04865`** | `yj_soft` (`-0.13874, +33.90120, +5.32, 100.0%, 2/3`) | `10/15 (+0.00107, +1.27)` | `N/A` (`2016–18`) |
| `us_yield_curve_10y_3m` (`expl`) | `EXPL_SMOOTH` | `T / T / F` | `-0.36 / 3.76` | `-0.00148` | `+0.00016` (`+0.00205, +1.54, 93.9%, 4/5, 2/3`) | `-0.0227 / +0.0002 / -0.00054` | `yj_soft` (`+0.00028, +0.00235, +1.47, 93.0%, 2/3`) | `10/15 (+0.00198, +1.54)` | `N/A` (`expl`) |
| `us_10y_cmt_yield` (`expl`) | `EXPL_SMOOTH` | `T / T / T` | `-0.46 / 6.12` | `-0.00278` | `-0.00171` (`+0.00110, +0.64, 74.0%, 2/5, 2/3`) | `-0.0318 / +0.0080 / -0.00031` | `yj_soft` (`-0.00145, +0.00235, +0.92, 82.0%, 2/3`) | `5/15 (+0.00101, +0.94)` | `N/A` (`expl`) |
| `us_rdpi_12m_pct` (`expl`) | `KEEP_UNSM` | `F / F / F` | `+1.06 / 4.24` | `-0.00367` | `-0.00125` (`+0.00312, +1.22, 88.9%, 2/5, 2/3`) | `+0.0267 / -0.0781 / -0.00079` | `rob_soft` (`-0.00125, +0.00312, +1.22, 88.9%, 2/3`) | `6/15 (+0.00162, +1.15)` | `N/A` (`expl`) |
| `us_corp_profits_12m_pct` (`expl`) | `KEEP_UNSM` | `F / F / F` | `+1.21 / 3.53` | `+0.00105` | `-0.00033` (`-0.00211, -1.64, 5.0%, 3/5, 0/3`) | `-0.0372 / +0.0458 / +0.00029` | `rob_soft_c3` (`+0.00088, -0.00083, -1.01, 15.6%, 0/3`) | `4/15 (-0.00175, -1.64)` | `N/A` (`expl`) |
| `oecd_cli_index` (`expl`) | `KEEP_UNSM` | `F / F / F` | `+2.16 / 3.97` | `+0.01240` | `+0.00854` (`-0.00705, -1.96, 2.5%, 1/5, 0/3`) | `+0.0502 / +0.1386 / -0.00003` | `rob_soft_c3` (`+0.00986, -0.00511, -2.34, 1.0%, 0/3`) | `0/15 (+0.00000, +0.00)` | `N/A` (`expl`) |

**Table 5.1E — `Suite 9A` Exact Apples-to-Apples Aggregate Across All `19` Confirmatory Macro Columns (`TB het` vs `dec3`, `Q1_18`)**

*(Because `nested_inner_g119` and `unsup_tail_gate` run per-outer-`TB`-fold dynamically, both `TB het` [`3`-view mean] and `dec3` [`min(CS, TB)`] are shown separately without mixing metric definitions.)*

| Policy Evaluated Across `19` Confirmatory Columns (`3` Views `tier1, h1, h12`) | Mean `TB het` Score | Mean `dec3` Score | Mean `mMAE` (`pp`) | Mean `wMAE` (`pp`) | Mean `calErr95` | Key Audit Verdict |
|---|---|---|---|---|---|---|
| `macro_none` (`0/19` smoothed) | `-0.00495` | `-0.00587` | `15.7151` | `9.9045` | `0.00987` | Baseline; weakest `wMAE` and calibration |
| `macro_rule_unsupervised_tail_gate` (`10/19` cols via tail rule) | `-0.00320` | `N/A` | `15.7061` | `9.8917` | `0.00952` | Triggers `gpr` (`P=2.7%`) & `kf_mkt` (`P=13.5%`); misses `epu`, `home_m2` |
| **`macro_rule_nested_inner_g119` (Zero Outer Peeking)** | **`-0.00298`** | `N/A` | **`15.6904`** | `9.8951` | `0.00933` | Strictly beats `macro_none` on every metric with zero peeking |
| **`macro_selective_tri_evidence` (`rob_soft` on `6/19`)** | **`-0.00163`** | **`-0.00299`** | `15.7010` | **`9.8752`** | **`0.00896`** | Strongest closed-form selective gains (`+0.00332` `TB`, `-0.00091` `calErr`) |
| **`macro_selective_tri_evidence` (`best_t` on `6/19`)** | **`-0.00141`** | **`-0.00286`** | `15.7003` | **`9.8720`** | **`0.00894`** | Best single-col selective score (`+0.00354` `TB` over `macro_none`) |
| `macro_all_softsign` (`19/19` smoothed) | `-0.00170` | `-0.00305` | `15.6993` | `9.8798` | `0.00906` | Slightly worse than `tri`; hurts `gpr`/`oecd`/`kf` and triggers `Panel_A_ext` `tb_r2l > 0` (`§6.2`) |
| `macro_all_c3_softsign` (`19/19` smoothed at `c=3`) | `-0.00274` | `-0.00375` | `15.7091` | `9.8883` | `0.00945` | Milder tail shrinkage; safe on `Panel_A_ext` |

*Joint Multi-Macro Caveat on `home_10y_yield`:* In single-family `Suite 9A`, `home_10y_yield` passes all 3 evidence gates (`+0.00659, P=83.7%, mMAE -0.1218 pp`), whereas `home_yield_curve` fails (`no_empirical_proof_keep_unsmoothed`, `wMAE +0.0041`, `calErr +0.00024`). Inside joint `Panel_A` (`home_10y_yield` + `home_yield_curve` both active), smoothing `home_10y_yield` without smoothing `home_yield_curve` distorts their term-structure relationship and reduces `Panel_A h12` (`-0.01326 -> -0.02320` on `pw_lin_iso + yj_soft`, `§6.2`), whereas inside `Panel_A_ext` (`home_yield_curve` paired with `9` other TW+US macros) `tri` substantially **improves** `dec3` (`-0.01945 -> -0.01321`). Only `epu_global_index` (`P = 99.1%–99.5%`) and `home_m2_12m_pct` (`P = 94.7%–97.7%`) individually clear `>= 94.7%` paired confidence in `1`-col screening.

#### 5.1.5 Current Status & Decision Link

- **Locked:** `D3` (pure within-economy z-scoring without `is_TW` or country-suffixed columns, Entry `252`), `D3-Window = W5_2004_tw_us_overlap` (`2004-01..cutoff`, Entry `257`), and orthogonal `1`-family `h >= 36` macro screening (2026-12-17).
- **Pending Student Confirmation (`D4a-macro`, `§8.2`):** Select among **`S1` Selective Tri-Evidence (`6/19` cols, couple-guarding `home_10y_yield` when paired jointly with `home_yield_curve`)**, **`S2` High-Confidence Selective (`2/19` cols `P >= 94.7%`: `epu_global_index`, `home_m2_12m_pct` [+ exploratory `us_treasury_deficit_outlay_pct`])**, **`S3` Zero-Peeking `nested_inner_g119`**, or **`S0` Unsmoothed (`macro_none`)**.

---

### 5.2 Hazard #2 (`H2`) — TW `earnings_yield` `MNAR` Left-Truncation

#### 5.2.1 Diagnostic Evidence

- **`earnings_yield_mnar_truncation` in `Q1_18 h=1`:**
  - **TW:** `10,670 / 15,743` valid (`32.22%` missing vs only `12.21%` missing `book_to_market`), with **`0` negative rows** (`TWSE BWIBBU_d` omits `P/E` whenever `earnings <= 0`).
  - **US:** `1,927 / 4,606` valid (`58.16%` missing), with **`593` negative rows (`30.77%` of valid US rows)**.

#### 5.2.2 Modeling Implication

Whenever `tw_us_valuation_stage4` (`earnings_yield`) is modeled alongside TW and US firms without an explicit negative/missing indicator or symmetric branch encoding, zero- and negative-earnings TW companies drop out selectively (`MNAR`), biasing complete-case TW coefficients upward toward profitable TW firms; conversely, retaining an unconstrained quadratic term `ne^2` on the US-only observed negative branch creates `ne^2 > 0` exclusively on US loss-making firms while `ne^2 == 0` identically on all TW rows, giving nonlinear models an indirect exchange cue (`r2_quad`).

#### 5.2.3 Mitigation Design & Exact Mathematical Specification

Partition observations into positive earnings $\mathcal{P} = \{i : \text{EY}_i > 0\}$, non-positive/missing indicator $I_{\le 0, i} = \mathbf{1}[\text{EY}_i \text{ missing or } \text{EY}_i \le 0]$, and observed non-positive earnings $\mathcal{N} = \{i : \text{EY}_i \text{ observed and } \text{EY}_i \le 0\}$ (in `Q1_18`, solely `US`). Fit bounded smoother $T(\cdot)$ (`§5.3.3`) strictly on $\mathcal{P}_{\text{tr}}$ and center $\text{ep}_i = (\tilde{x}_{\text{pos},i} - \mu_{+})$ on $\mathcal{P}$ (`0` elsewhere):

- **`symmetric_censored` (`sc`, `2` cols `[ep, np]`):** outputs $[\text{ep}_i,\, I_{\le 0,i}]$. Both `TW` and `US` share identical support and indicator semantics (`I = 1` denotes non-positive earnings symmetrically), omitting continuous negative `US` severity.
- **`piecewise_centered` (`pw`, `3` cols `[ep, np, ne]`):** retains `[ep, np]` and adds a training-centered linear branch fit solely on $\mathcal{N}_{\text{tr}}$: $\text{ne}_i = \tilde{x}_{\text{neg},i} - \mu_{-}$ for $i \in \mathcal{N}$ (`0` for $i \in \mathcal{P}$ and all `TW` `MNAR` rows), blocking first-order `corr(ne, is_TW)` linear shift while preserving US negative-`P/E` granularity.
- **`linear_isolated_neg_ey_branch` (`pw_lin_iso`, `cost=+1` over `pw`):** expands `[ep, np, ne, ep^2, ep * bm]` on the symmetric `TW + US` positive branch while constraining `ne` strictly linear (omitting `ne^2`).
- **`unconstrained_quad_on_h2` (`pw_quad` — tested & REJECTED):** adds `ne^2`, creating nonlinear exchange leakage.
- **`piecewise_centered_orthogonal_resid` (`pw_orth` — tested & REJECTED):** projects `ne` orthogonally to `[1, X_macro, X_ratio, ep, np]`, inducing `max_cond_within_tw = 1e12` singularity inside TW-only subsets.

#### 5.2.4 Single-Hazard Benchmark Evidence

**Table 5.2A — `Suite 8B`: `H2` Exchange-Identity Mitigations & Subgroup Performance Under `W5_2004 + yj_soft` (`Q1_18`)**

| `H2` / Reference Design (`Panel A` `n_h1=141`, `n_h12=135`) | `h1` `het_f` (`All` / `TW` / `US`) | `h1` `het_vs_eh` (`All` / `TW` / `US`) | `h1` `homo` (`All` / `TW` / `US`) | `h1` `het` `95%` `PIT-cdf` (`TW_m, US_m, TW_w, US_w`) | `h1` Mean `TB` `r2l / r2q` | `h12` `het_vs_eh` (`All` / `TW` / `US`) | `h12` `homo` (`All` / `TW` / `US`) |
|---|---|---|---|---|---|---|---|
| `is_tw_only_incentive` (`is_TW` alone, no fundamentals) | `+0.00033` (`-0.00151`/`+0.00097`) | `+0.02851` (`+0.02417`/`+0.03003`) | `+0.00088` (`-0.00123`/`+0.00161`) | `0.955, 0.953, 0.946, 0.938` | **`0.800` / `0.800`** | `+0.02500` (`+0.02421`/`+0.02528`) | `-0.00494` (`-0.00337`/`-0.00548`) |
| `panel_a_sc_plus_explicit_is_TW` (`sc` + `is_TW` appended) | `-0.00178` (`-0.01836`/`+0.00400`) | `+0.02641` (`+0.00732`/`+0.03306`) | `+0.00767` (`-0.01814`/`+0.01666`) | `0.942, 0.952, 0.930, 0.928` | **`0.800` / `0.800`** | `+0.02182` (`+0.04484`/`+0.01380`) | `+0.00675` (`+0.02540`/`+0.00025`) |
| **`sc` (`symmetric_censored`, `cost=2`)** | `-0.00795` (`-0.02095`/`-0.00342`) | `+0.02024` (`+0.00473`/`+0.02564`) | `+0.00304` (`-0.02076`/`+0.01132`) | `0.942, 0.952, 0.931, 0.927` | `-0.171` / `-0.302` | `+0.00191` (`+0.05374`/`-0.01613`) | `-0.00591` (`+0.03304`/`-0.01947`) |
| **`pw` (`piecewise_centered`, `cost=3`)** *(h1 `G1-19 het` win)* | `+0.00491` (`-0.02113`/`+0.01397`) | `+0.03309` (`+0.00456`/`+0.04303`) | `+0.01506` (`-0.02080`/`+0.02755`) | `0.942, 0.952, 0.929, 0.933` | `-0.171` / `-0.246` | `+0.01364` (`+0.05352`/`-0.00024`) | `+0.00492` (`+0.03279`/`-0.00478`) |
| **`pw_orth` (`orthogonal_resid`, `cost=4`)** *(TW `cond=1e12`)* | `+0.00484` (`-0.02102`/`+0.01384`) | `+0.03302` (`+0.00466`/`+0.04290`) | `+0.01509` (`-0.02072`/`+0.02756`) | `0.942, 0.952, 0.929, 0.933` | `-0.171` / `-0.246` | `+0.01318` (`+0.05393`/`-0.00100`) | `+0.00452` (`+0.03318`/`-0.00547`) |
| **`pw_lin_iso` (`cost=4`)** *(h12 `G1-19` sole win)* | **`+0.00504`** (`-0.01558`/`+0.01222`) | `+0.03323` (`+0.01011`/`+0.04128`) | `+0.01566` (`-0.01564`/`+0.02656`) | `0.943, 0.952, 0.931, 0.932` | `-0.164` / `-0.250` | **`+0.01767`** (**`+0.05434`/`+0.00490`**) | **`+0.00651`** (`+0.03307`/`-0.00274`) |
| **`pw_quad` (`cost=5`)** *(REJECTED: `ne^2` leak)* | `+0.00885` (`-0.01394`/`+0.01679`) | `+0.03704` (`+0.01174`/`+0.04585`) | `+0.02015` (`-0.01387`/`+0.03200`) | `0.943, 0.951, 0.930, 0.938` | `+0.001` / `-0.240` | `+0.00713` (`+0.04184`/`-0.00496`) | `-0.00003` (`+0.02351`/`-0.00823`) |

**Table 5.2B — `Suite 9B`: In-Context Conditional `H2` Paired Confidence (`Delta / SE_eff / z / P(Delta > 0) / TB` Wins) Under Locked Mitigation Combinations (`het` Scale)**

| Slice `(Macro Policy, H3 Smoother)` | `#1` / `M1` Candidate (`dec3`) | `pw` (`cost-1` vs `pw_lin_iso`) `dec3` & `vs #1` (`Delta, z, P, tb`) | `pw_lin_iso` `dec3` & `vs #1` | `sc` (`vs #1`, `P`, `tb`) | `M3` / `M4_75` / `M4_95` Winner |
|---|---|---|---|---|---|
| `Panel_A` `(none, rob_soft)` | `pw_lin_iso` (`-0.00473`) | `-0.00747` (`-0.00247, -0.86, 19.5%, 2/5`) | `#1` (`tb_r2l = -0.176`) | `-0.02255` (`-0.01696, 0.7%, 0/5`) | `M3,M4_75 = pw_lin_iso`; `M4_90/95 = pw` |
| `Panel_A` `(none, yj_soft)` | `pw_quad` (`-0.00341`, UNSAFE `tb_r2l=+0.018`) | `-0.00533` (`-0.00191, -0.24, 40.6%, 1/5`) | **`-0.00356`** (`-0.00044, -0.05, 47.8%, 1/5`) | `-0.02021` (`-0.01599, 8.2%, 0/5`) | **`M3,M4_75–95 = pw`** (`minimax = pw_lin_iso`) |
| `Panel_A` `(tri, rob_soft)` | `pw_quad` (`-0.00922`, `tb_r2l=-0.037`) | `-0.01355` (`-0.00438, -0.90, 18.4%, 0/5`) | `-0.01052` (`-0.00175, -0.36, 35.9%, 1/5`) | `-0.02804` (`-0.01841, 2.2%, 0/5`) | `M3,M4_75 = pw_lin_iso`; `M4_90/95 = pw` |
| `Panel_A` `(tri, yj_soft)` | `pw_quad` (`-0.00310`, UNSAFE `tb_r2l=+0.002`) | `-0.01157` (`-0.00829, -1.26, 10.4%, 0/5`) | **`-0.00949`** (`-0.00664, -1.01, 15.5%, 0/5`) | `-0.02573` (`-0.02176, 1.9%, 0/5`) | **`M3,M4_75–95 = pw`** (`minimax = pw_lin_iso`) |
| `Panel_A_ext` `(none, rob_soft)` | `pw_lin_iso` (`-0.01928`) | **`-0.02026`** (`-0.00081, -0.24, 40.5%, 3/5`) | `#1` (`tb_r2l = -0.077`) | `-0.03315` (`-0.01325, 1.2%, 0/5`) | **`M2,M3,M4_75–95 = pw`** (`minimax = pw_lin_iso`) |
| `Panel_A_ext` `(tri, rob_soft)` | `pw_lin_iso` (`-0.01403`) | **`-0.01418`** (`-0.00113, -0.36, 35.8%, 3/5`) | `#1` (`tb_r2l = -0.102`) | `-0.02760` (`-0.01407, 1.0%, 0/5`) | **`M2,M3,M4_75–95 = pw`** (`minimax = pw_lin_iso`) |
| `Panel_A_ext` `(tri, yj_soft)` | **`pw`** (`-0.01321`) | **`#1`** (`tb_r2l = -0.095`) | `-0.01373` (`+0.00081, +0.32, 62.6%, 3/5`) | `-0.02736` (`-0.01308, 0.8%, 0/5`) | **`M1,M2,M3,M4_75–95,minimax = pw`** |

- Adding `is_TW` explicitly (`is_tw_only` or `sc + is_TW`) **reduces** overall performance (`+0.02641` vs `pw +0.03309` on `h1` `het`), proving `piecewise_centered`'s advantage comes from genuine US negative-`EY` information rather than exchange-ID sorting.
- Across all safe slices, `piecewise_centered` (`pw` or `pw_lin_iso`) beats `symmetric_censored` (`sc`) at **`P = 97.5%–99.7%`** (`z = +1.96..+2.70`, `5/5` TB wins), whereas **`pw` vs `pw_lin_iso` is a genuine statistical tie (`P = 55%–82%`)** where `pw` wins `M4_90/95` on parsimony (`cost -1`) and `pw_lin_iso` leads `Panel_A` `M1/M4_minimax` + `Suite 8B h12` (`+0.01767` vs `+0.01364`). `pw_quad` is **rejected** despite occasional `h1` raw scores (`cs_r2l` `4×` higher at `+0.286..+0.572`, trips `tb_r2l > 0` on `Panel_A`, and degrades `h12` to `-0.0201..-0.0238`).

#### 5.2.5 Current Status & Decision Link

- **Conditionally Applied (`D4b`, Student 2026-12-17):** `piecewise_centered` family accepted empirically over `sc`, and `pw_quad` rejected due to exchange leakage and `h12` overfit.
- **Pending Sub-Variant Confirmation (`§8.2`):** Confirm **`pw_lin_iso`** (default anti-quadratic-leakage + `h12` leader, `cost +1`) vs **`pw`** (`[ep, np, ne]`, `cost -1` `M4_95` parsimony winner).

---

### 5.3 Hazard #3 (`H3`) — Authentic Heavy-Tail Ratio Outliers Destabilizing Unbounded Linear Fits

#### 5.3.1 Diagnostic Evidence

- **Authentic extreme counts in `Q1_18 h=1` (verified real GAAP/crash/special-dividend events, NOT pipeline errors):** `us_div_yield > 0.5 = 26` (`tw_div_yield > 0.5 = 0`; driven by 2008–2009 crash prices over trailing 12m cash dividends + 1 special dividend), `book_to_market > 10 = 22`, `operating_margin < -5 = 53` (`min = -72.19`), `roe |x| > 5 = 10` (`min = -2,919` from tiny positive equity), `gross_profitability > 2 = 61` (`max = 9.05`, asset-light franchise/service `SIC 5500`), `asset_turnover < 0 = 15`.
- **`10 / 24` post-`H6-Split` candidate families** trigger heavy-tail flags (`income_consumption_profits`, `size_valuation`, `profitability`, `shares_payouts`, `home_yield_curve_stage4`, `uncertainty_epu_gpr_stage4`, `academic_factors_cape_stage4`, `cb_liquidity_fx_fiscal_stage4`, `tw_us_valuation_stage4`, `sec_profitability_growth_stage4`).
- **Ad-Hoc Open-`Q1_18` Stress Test (`folds 1–3` -> `folds 4–5` out-of-sample Joint Gain, Option `2A`):**

| Raw vs Robust Form (`Q1_18`) | `n_train / n_test` | `raw_level` Joint Gain | `train_winsor_p01_p99` Joint Gain | `within_month_rank` Joint Gain |
|---|---|---|---|---|
| `operating_margin` (`train p01=-11.23, p99=0.59`) | `1,207 / 504` | **`-0.57980`** (outlier blowup) | **`+0.00636`** | **`+0.07124`** |
| `trailing_12m_div_yield` (`train p01=0.0, p99=0.133`) | `11,993 / 6,607` | `+0.00139` | **`+0.01445`** | **`+0.01841`** |
| `earnings_yield` (`train p01=-0.176, p99=0.314`) | `7,561 / 5,036` | `+0.00070` | **`+0.00116`** | **`+0.00337`** |
| `book_to_market` (`train p01=0.083, p99=3.277`) | `9,653 / 6,183` | `+0.00007` | `-0.00196` | **`+0.00041`** |

#### 5.3.2 Modeling Implication

Linear/GLM models fit on unbounded ratio z-scores (`raw_z`) suffer single-observation leverage `max_lev -> 1.000` and catastrophic likelihood collapse (`-386` to `-1,071` in `Suite 6A`), whereas quantile clipping (`winsor_p01_p99`) destroys extreme-tail ordering via thousands of boundary ties (`min_tail_distinct = 0.000`) and `within_month_rank` erases cross-month economic regimes (`min_ct = -0.868`) and fails U.S. `SEC` `Panel B`. Strictly monotone **algebraic bounded smoothers** fit inside each training fold eliminate blowups (`0` ties, `min_tail = 1.000`, `max_lev ~ 0.002–0.003`) while retaining relative tail differences.

#### 5.3.3 Mitigation Design & Exact Mathematical Specification

Given training-fold values $v_{\text{tr}}$, compute $\text{med} = \text{median}(v_{\text{tr}})$ and Gaussian-consistent robust scale $s_{\text{rob}} = \text{IQR}(v_{\text{tr}})/1.3489795$ if $\text{IQR} > 10^{-12}$, else $1.4826022 \cdot \text{MAD}(v_{\text{tr}})$ if $\text{MAD} > 10^{-12}$, else $\text{SD}(v_{\text{tr}})$ (or `1.0`). Form $z_{\text{rob}} = (v - \text{med}) / s_{\text{rob}}$, apply a strictly monotone bounded map $\tilde{x}$ into $(-1, 1)$, and z-standardize $X = (\tilde{x} - \mu_{\text{tr}}(\tilde{x})) / \sigma_{\text{tr}}(\tilde{x})$ strictly inside each training fold:

- **`robust_softsign` (`rob_soft`, `cost=1`):** $\tilde{x} = \dfrac{z_{\text{rob}}}{1 + |z_{\text{rob}}|}$ (closed-form, parameter-free)
- **`robust_softsign_c3` (`rob_soft_c3`, `cost=1`):** $\tilde{x} = \dfrac{z_{\text{rob}}/3}{1 + |z_{\text{rob}}/3|}$ (preserves a wider near-linear core for $|z_{\text{rob}}| \lesssim 3$)
- **`robust_arctan` (`rob_atan`, `cost=1`):** $\tilde{x} = \dfrac{2}{\pi} \arctan(z_{\text{rob}})$ (closed-form, parameter-free)
- **`yeo_johnson_softsign` (`yj_soft`, `cost=2`):** fit parametric Yeo–Johnson power transform $y = \psi_{\hat{\lambda}}(z_{\text{rob}})$ on training $z_{\text{rob}}$ via `MLE`, z-standardize $z_y = (y - \mu_{\text{tr}}(y)) / \sigma_{\text{tr}}(y)$, then apply $\tilde{x} = \dfrac{z_y}{1 + |z_y|}$.

#### 5.3.4 Single-Hazard Benchmark Evidence

**Table 5.3A — `Suite 7A` (`9` Cols × `5` Views = `42` `TB` Cells) & `Suite 7C Panel B` Head-to-Head Comparison of `13` Transforms**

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
| `within_month_rank` | `2` | **`-0.01707`** | `6` | **`18`** | `69.0%` | `0` (`0`) | `0.000` | **`-0.868`** (`home_short_rate`) | `0.155` | **`-0.0613` / `-0.0581`** (`CS` fails) |
| `raw_z` | `1` | **`-57.19169`** | `6` | `5` | `35.7%` | `0` (`0`) | `1.000` | `+0.000` | `1.000` | `—` |

**Table 5.3B — `Suite 9B`: In-Context `D4a-ratio` Smoother Sensitivity Under Locked `W5_2004 + pair1_10y_curve + het` (Does Selective Macro Smoothing Shift the Ratio Winner?)**

| Panel & Fixed Context `(Macro Policy, H2 Method)` | `M1` Plain `argmax` Winner (`dec3`) | #2 & #3 Closed-Form Runners-Up (`dec3`, `vs M1`: `Delta, SE_eff, z, P, tb`) | `M3` Safety-Gated `G1-19` & `M4_75` Winner | Does `macro_selective_tri_evidence` (`tri`) Flip the Winner? |
|---|---|---|---|---|
| `Panel_A` `(none, pw)` | `yj_soft` (`-0.00533`) | `rob_soft` (`-0.00747`: `-0.00170, 0.00161, -1.05, 14.6%, 2/5`); `rob_atan` (`-0.00852`: `z=-1.13`) | `yj_soft` (`rob_soft_c3` rejected `z=-1.97, P=2.5%`) | No under `pw`; tie between `yj_soft`/`rob_soft` (`z <= 1.05`) |
| `Panel_A` `(tri, pw)` | `yj_soft` (`-0.01157`) | `rob_soft` (`-0.01355`: `-0.00148, 0.00159, -0.93, 17.7%, 2/5`); `rob_atan` (`-0.01415`: `z=-0.86`) | `yj_soft` | No (`z <= 0.93`) |
| `Panel_A` `(none, pw_lin_iso)` | `yj_soft` (`-0.00356`) | **`rob_soft`** (`-0.00473`: `-0.00070, 0.00153, -0.46, 32.3%, 2/5`); `rob_atan` (`-0.00541`: `z=-0.62`) | **`rob_soft`** (`cost=1`, `z=-0.46`) | Both `none` & `tri` select `yj_soft` (`M1`) / `rob_soft` (`M3/M4_75`) |
| `Panel_A` `(tri, pw_lin_iso)` | `yj_soft` (`-0.00949`) | **`rob_soft`** (`-0.01052`: `-0.00051, 0.00146, -0.35, 36.4%, 2/5`); `rob_atan` (`-0.01118`: `z=-0.50`) | **`rob_soft`** (`cost=1`, `z=-0.35`) | No (`P = 64%–68%`, flat frontier) |
| `Panel_A_ext` `(none, pw_lin_iso)` | **`rob_soft`** (`-0.01928`) | `rob_atan` (`-0.01938`: `d=+0.00045, z=+1.11, 3/5`); `yj_soft` (`-0.01945`: `d=+0.00050, z=+0.31`) | **`rob_atan`** (`M3`), `rob_soft` (`M4_75`) | **YES (`M1` flip):** switching `none -> tri` flips `M1` from `rob_soft` to `yj_soft` |
| `Panel_A_ext` `(tri, pw)` | `yj_soft` (`-0.01321`) | **`rob_soft`** (`-0.01418`: `-0.00090, 0.00140, -0.64, 26.1%, 1/5`); `rob_atan` (`-0.01456`: `z=-0.29`) | `rob_atan` (`M3`), `rob_soft` (`M4_75`) | Matches `(none, pw)` inside `P = 61%–74%` |
| `Panel_A_ext` `(tri, pw_lin_iso)` | `yj_soft` (`-0.01373`) | **`rob_soft`** (`-0.01403`: `-0.00057, 0.00155, -0.37, 35.5%, 1/5`); `rob_atan` (`-0.01465`: `z=-0.31`) | **`rob_soft`** (`cost=1`) | **YES (`M1` flip vs `none`)**; `M3/M4` hold `rob_soft` |
| `Panel_B` `(none, us_cont)` | `yj_soft` (`+0.03249`) | `rob_soft_c3` (`+0.03131`: `-0.00198, z=-0.29, 3/5`); `rob_atan_c3` (`+0.02891`: `z=-0.50`) | `rob_soft_c3` | **YES (`M1 & M3` flip):** switching `none -> tri` flips ALL `M1–M4` to **`rob_atan`** |
| `Panel_B` `(tri, us_cont)` | **`rob_atan`** (`+0.03228`) | `yj_soft` (`+0.03161`: `-0.00042, z=-0.12, 2/5`); `rob_soft` (`+0.03127`: `z=-0.59, P=27.7%`) | **`rob_atan`** (`M1,M2,M3,M4_75,minimax`) | Under `all_c3`: `M1=yj_soft (+0.03399)`, `M3/M4=rob_atan (+0.03230)` |

#### 5.3.5 Current Status & Decision Link

- **Superseded / Rejected:** `raw_z`, `winsor_p01_p99`, `robust_sigmoid`, `within_month_rank`.
- **Pending Student Confirmation (`D4a-ratio`, `§8.2`):** The `3` clean `0`-tie smoothers (`rob_soft`, `rob_atan`, `yj_soft`) sit within `|z| <= 1.13` (`P = 55%–87%`, well below `95%`), which is why `M1` flips across `none` vs `tri`. Confirm between **`robust_softsign`** (`M3`/`M4` closed-form parsimony winner on `Panel A`/`Panel A_ext`), **`yeo_johnson_softsign`** (`M1` raw argmax on `Panel A` & `Panel A_ext + tri`), or **`robust_arctan`** (`Suite 7A` & `Panel B + tri` winner).

---

### 5.4 Hazard #4 (`H4`) — Exact Algebraic Collinearity (`VIF = 1e12`) in `home_yield_curve_stage4`

#### 5.4.1 Diagnostic Evidence

Across all `13` multi-column `VIF` groups (`min_complete = 100`), `12` groups have benign `VIF = 1.00–2.28`, while **`home_yield_curve_stage4`** (`home_short_rate`, `home_10y_yield`, `home_yield_curve`) has **exact linear dependence (`home_yield_curve = home_10y_yield - home_short_rate`, `max_vif = 1e12` in both single-family and `stage4_global_macro_overlap`)**, and `ecb_ciss_monthly` reaches moderate `VIF = 6.53` inside `stage4_global_macro_overlap` (`n = 19,247`).

#### 5.4.2 Modeling Implication

Unregularized `OLS` breaks down (`max_cond_within_tw = 1e12`, `h1 TB = -0.44202` pairwise `3`-col vs `-0.04755` `2`-col; `Suite 6B` stacked `3`-col `r2_quad = 0.959`), AND even under `pair1_10y_curve`, stacking `6` slow macro series simultaneously at `h >= 36` where `2 * h` months are purged per `TB` fold causes `US` fold singularity (`cond = 1e12`, `max_VIF = 92.75`, `tb_gain = -2.437` / `-60.199`).

#### 5.4.3 Mitigation Design & Exact Mathematical Specification

1. **Within-Family Orthogonalization (`D2` `Option A = pair1_10y_curve`, Entry `257`):** Drop `home_short_rate` from the primary tuple, retaining **`(home_10y_yield, home_yield_curve)`** (`level + slope`) and keeping `home_short_rate` strictly for labeled sensitivity runs.
2. **Locked Orthogonal `1`-Family Macro Screening Protocol for `h >= 36` (Student 2026-12-17):** Screen slow macroeconomic families **one family at a time** against Option `2A` (with optional `het` scale or training-fitted `PCA-2` orthogonal macro nuisance controls) on horizon-purged `5`-fold `TB` CV (`purge = h` months on both sides of each test block) with `W5_2004` z-scores, keeping inner-CV ridge regularization (`home_yield_curve_stage4` reaches `max_cond_within_tw = 795.85` at `h=60`), and scoring exact randomization $p$-values via stationary circular block-permutation / `AR(1)` macro placebos (`exact_p = (1 + count(placebo >= obs)) / (N + 1)`).

#### 5.4.4 Single-Hazard Benchmark Evidence

- **`Suite 6B` Pairwise `H1 × H4` & `Suite 7C` Panel A Ridge:** On `W0` Panel A Ridge, keeping all `3` yield cols leaves `cond = 1e12` (`dec3 = +0.00219`, `max r2l/r2q = 0.731 / 0.959`), whereas `pair1_10y_curve` (`2col`) reduces `cond` to `61.4` and raises `dec3` to `+0.00943` (`W5_2004 + yj_soft`, `r2l = 0.164`).

**Table 5.4A — `Suite 8C`: Orthogonal `h >= 36` Macro Screening Protocol (`W5_2004`, `h36 = 6 b2b`, `h60 = 3 b2b`)**

| Design at `h36` / `h60` (`Q1_18`) | `h36` Pooled Cond / `US` Cond | `h36` Max `VIF` / `RD_US` / `tb_gain` | `h60` Pooled Cond / `US` Cond | `h60` Max `VIF` / `RD_US` / `tb_gain` |
|---|---|---|---|---|
| **Stacked `6`-macro `Panel A` (`n_co=124 / 110`)** | `21.40` / **`1e12` (singular)** | **`92.75`** / **`1` RD** / **`-2.4370`** | `16.24` / **`102.69`** | **`53.81`** / `0` / **`-60.1987`** |
| **Orthogonal `PCA-2` `Panel A` (`2` within-fold PCs)** | `1.87` / `4.56` | **`1.38`** / `0` / `-0.1298` | `1.96` / `3.33` | **`1.48`** / `0` / `-0.2199` |
| **Orthogonal `1`-family screening (`12 / 13` families)** | `1.00–3.49` / `1.00–3.49` | **`1.00–3.56`** / `0` / `G1-24 per-fam` | `1.00–7.97` / `1.00–7.97` | `1.00–16.38` / `0` / `G1-24 per-fam` |
| **Orthogonal `1`-family `home_yield_curve_stage4` (`2` cols)** | `4.11` / `2.13` (`TW 14.99`) | **`4.74`** / `0` / `ridge >= 10` | `9.16` / `6.56` (**`TW 795.85`**) | **`21.46`** / `0` / `requires ridge` |

- **`SIMULATED` Protocol Verification (`Suite 8C`, `20` firms × `180` months, `6` correlated `AR(1)` macros):** Stacking produces `max_VIF = 74.78`, whereas orthogonal `1`-family screening passes the planted signal (`tb_gain_ipw = +0.1743 > floor_95 = +0.0206`, `exact_p = 0.0099`, `clears_floor_95 = True`) and rejects the independent null (`tb_gain_ipw = -0.0193`, `floor_95 = +0.0074`, `exact_p = 0.8911`, `clears_floor_95 = False`).

#### 5.4.5 Current Status & Decision Link

- **LOCKED:** `D2` (`Option A = pair1_10y_curve`, Entry `257`) and **orthogonal `1`-family `h >= 36` macro screening** (Student 2026-12-17). No open decision remains on `H4`.

---

### 5.5 Hazard #5 (`H5`) — `LOSO` Subgroup Heteroskedasticity & Calibration Shift

#### 5.5.1 Diagnostic Evidence

Per the `§4.4` `LOSO` transfer audit (`5` strata with `>= 20` open `Q1_18` companies), fitting homoscedastic Option `2A` on `4` strata and predicting on the `5`th drops midpoint `m` `95%` `PIT-cdf` coverage to **`92.8%`** on `S00` (US) and **`92.3%`** on `S05` (TW delisted; both `overconfident`), while active TW `S03` reaches **`96.7%`** (`underconfident`), and `w > 0` `95%` `PIT-cdf` varies from **`93.3%`** (`S04`, `overconfident`) to **`97.5%`** (`S03`, `underconfident`). Across `Suite 6C` unadapted `homo` stacks (`Panel A h1`), `TW` midpoint `m95` remains under-covered (`92.7%–92.8%`) vs `US` (`94.7%–94.8%`).

#### 5.5.2 Modeling Implication

Per `W6 Alignment. Beyond PAI.ipynb` Cells 10–12, sharing one pooled constant residual variance `(sigma_m^2, sigma_z^2)` miscalibrates prediction intervals by `~2–4` percentage points across firm size, liquidity, and volatility regimes, wasting log-likelihood and producing systematically overconfident intervals on volatile US and delisted TW issuers.

#### 5.5.3 Mitigation Design & Exact Mathematical Specification

- **`homo` (Baseline Option `2A`):** single fold-constant variance `(sigma_m^2, sigma_z^2)` for Student-$t(m)$ ($\nu_m$ estimated on fold training residuals) and Hurdle-LogNormal ($w > 0$).
- **`het` (Heteroscedastic Zero-`is_TW` Continuous-Covariate Scale, `fit_and_score_heteroscedastic_scale_diagnostic`):** forms `4` market-agnostic scale covariates per row (with zero exchange indicator):
  $$S_i = \bigl[\text{rob\_soft}(\text{lag1\_w\_gap}_i),\; \mathbf{1}[\text{miss}_{\text{lag1\_w},i}],\; z_{\log_{10}(\text{mcap})_i},\; \mathbf{1}[\text{miss}_{\text{mcap},i}]\bigr]$$
  Fits Ridge regressions (`lambda = 10`) on fold training log-absolute residuals $\tfrac{1}{2}\log(r_{m,i}^2 + 10^{-8}) \sim S_i$ and (on $w_i > 0$) $\tfrac{1}{2}\log(r_{z,i}^2 + 10^{-8}) \sim S_i$, clamps predicted scale multipliers $\mu_{m,i}, \mu_{z,i} \in [0.25, 4.0]$, refines base Student-$t$ variance $v_{m,0}$ via `10` weighted `EM` iterations $u_i = (\nu_m + 1)/(\nu_m + r_{m,i}^2 / (\mu_{m,i}^2 v_{m,0}))$, and scores `(sigma_{m,i}^2, sigma_{z,i}^2)` row-wise.

#### 5.5.4 Single-Hazard Benchmark Evidence

- **Legacy `Suite 7C` & `Suite 8B`:** Under `W0` / `Window W6`, `het` added `+0.017–+0.018` (`h1`) and `+0.012–+0.017` (`h12`), lifting `TW m95` from `93.15% -> 94.52%`.

**Table 5.5A — `Suite 9B`: Paired `3`-View `het` Minus `homo` Confidence & `95%` `PIT-cdf` Calibration Across All `3` Panels (`Q1_18`)**

| Panel & Representative Clean Model (`TB het` vs `homo`) | `dec3` `het` / `homo` | Paired `het - homo` (`Delta_ipw`, `SE_eff`, `z`, `P(Delta > 0)`) | `h1` `m95` (`TW / US`) & `w95` (`all`) | `h12` `m95` (`TW / US`) & `w95` (`all`) |
|---|---|---|---|---|
| `Panel_A`: `none__pw_lin_iso__yj_soft` | `-0.00356 / +0.01079` | **`+0.01913`** (`z = +3.08, P = 99.9%`) | `94.3% / 95.2%` (`w95 93.1%`) | `94.5% / 93.5%` (`w95 93.1%`, `cal12 = 0.0125`) |
| `Panel_A`: `none__pw_lin_iso__rob_soft` | `-0.00473 / +0.00986` | **`+0.01894`** (`z = +3.02, P = 99.9%`) | `94.2% / 95.2%` (`w95 93.0%`) | `94.4% / 93.4%` (`w95 93.0%`, `cal12 = 0.0133`) |
| `Panel_A`: `none__pw__rob_soft` | `-0.00747 / +0.00800` | **`+0.01799`** (`z = +2.81, P = 99.8%`) | `94.2% / 95.2%` (`w95 92.8%`) | `94.6% / 93.3%` (`w95 93.1%`, `cal12 = 0.0122`) |
| `Panel_A`: `all_soft__pw_quad__yj_soft` | `-0.00075 / +0.01042` | **`+0.02188`** (`0.00588, +3.72, 99.99%, 5/5 TB`) | `94.5% / 95.2%` (`w95 92.9%`) | `94.3% / 93.8%` (`w95 92.8%`, `cal12 = 0.0146`) |
| `Panel_A_ext`: `tri__pw__yj_soft` | `-0.01321 / +0.00036` | **`+0.01966`** (`z = +3.30, P = 99.95%`) | `94.0% / 94.8%` (`w95 91.8%`) | `93.7% / 92.4%` (`w95 93.0%`, `cal12 = 0.0171`) |
| `Panel_A_ext`: `tri__pw_lin_iso__yj_soft` | `-0.01373 / +0.00013` | **`+0.02012`** (`z = +3.42, P = 99.97%`) | `94.0% / 94.6%` (`w95 91.9%`) | `93.8% / 92.5%` (`w95 93.0%`, `cal12 = 0.0169`) |
| `Panel_A_ext`: `tri__pw_lin_iso__rob_soft` | `-0.01403 / -0.00005` | **`+0.01962`** (`z = +3.24, P = 99.94%`) | `94.0% / 94.7%` (`w95 91.9%`) | `93.8% / 92.3%` (`w95 92.9%`, `cal12 = 0.0174`) |
| `Panel_B` (`US` SEC): `all_c3__us_cont__yj_soft` | `+0.03399 / +0.03805` | **`+0.03866`** (`z = +2.12, P = 98.3%`) | `N/A / 96.9%` | `N/A / 92.8%` (`w95 93.3%`, `cal12 = 0.0196`) |
| `Panel_B` (`US` SEC): `tri__us_cont__rob_atan` | `+0.03228 / +0.03720` | **`+0.03792`** (`z = +2.06, P = 98.0%`) | `N/A / 96.9%` | `N/A / 92.7%` (`w95 93.1%`, `cal12 = 0.0211`) |
| `Panel_B` (`US` SEC): `none__us_cont__rob_soft_c3` | `+0.03131 / +0.03504` | **`+0.03894`** (`z = +2.12, P = 98.3%`) | `N/A / 96.9%` | `N/A / 92.9%` (`w95 93.7%`, `cal12 = 0.0171`) |

*(Note: In `Suite 9B`, `dec3_het` denotes pure feature contribution **above the `het` empty baseline** [`het_feature_gain_vs_empty_het`], whereas paired `het - homo` tests the **full scale upgrade** [`het` feature fit minus `homo` feature fit]. Across every panel and horizon, `het` wins at **`P = 97.9%–99.99%`** [`z = +2.02..+3.72`].)*

#### 5.5.5 Current Status & Decision Link

- **CONDITIONALLY ACCEPTED / EMPIRICALLY PROVEN (`D4c = het`):** Zero-`is_TW` `het` continuous scale is proven at `P >= 97.9%–99.99%` across `Panel A`, `Panel A_ext`, and `Panel B`, ready for formal lock in `d02_preregistration_v2.json`.

---

### 5.6 Hazard #6 (`H6`) — Accepted Stage 4 Sample Caps & Stratum Gaps

#### 5.6.1 Diagnostic Evidence

- `8 / 24` post-`H6-Split` families (`long_rates_yield_curve`, `income_consumption_profits`, `profitability`, `investment`, `debt_leverage`, `oecd_cli_stage4`, `us_treasury_mts_stage4`, `sec_profitability_growth_stage4`) have `19–28 < 30` open `Q1_18` companies (`us_only` or US XBRL).
- `19 / 26` strata (`56.71%` of the feasible train pool) have `0` sampled companies in `Q1_18`, producing IPW SMDs `> 0.1` on `9 / 10` attributes (`§3.2`) and `Q2`/`Q4` locked-test `n_eff = 21.27–24.86` (`§2.2`).

#### 5.6.2 Modeling Implication

Pooling low-power `n = 19–28` US/OECD families into the same primary Benjamini–Hochberg (`BH`) FDR family as `n = 137–168` `TW + US` tests would dilute multi-market confirmatory power, while unsampled U.S. strata restrict external generalization beyond covered strata (`EXT+AMP-SAMPLE-CAP-FLOOR-GAP`).

#### 5.6.3 Mitigation Design & Exact Mathematical Specification

- **`D1` (`Option A`) + `H6-Split` (`build_canonical_24_family_specs()`):** Split Stage 4 family `#17` (`oecd_ecb_stress_stage4`) into global **`ecb_ciss_stress_stage4`** (`n = 168` `Q1_18`, `177/184/173` across `Q3_18/Q1_22/Q3_22`, moved into confirmatory `m_primary`) and US/CA-only **`oecd_cli_stage4`** (`n = 28`, exploratory), separating `n >= 30` (`16` confirmatory families) from `n < 30` (`8` exploratory/subgroup families).

#### 5.6.4 Single-Hazard Benchmark Evidence

Zero extra API calls were needed; `H6-Split` immediately recovered a `16`th high-power global confirmatory family (`ecb_ciss_monthly`, `n = 168` `Q1_18` companies) without diluting `BH` FDR control or mixing covered vs uncovered U.S. strata in confirmatory `m_primary`.

#### 5.6.5 Current Status & Decision Link

- **LOCKED (`D1` Option A + `H6-Split`, Entry `257`):** Canonical `24`-family partition (`16` confirmatory + `8` exploratory + `3` controls, `§7`) is frozen.

---

## 6. Cross-Hazard Interaction Benchmarks, Selection Confidence Audit & Multiple-Testing Tightening

### 6.1 Prior Cross-Hazard Interaction Synthesis (`Suites 6B–6D, 7C, 8A-2`)

Evaluated across `core/stage5_cross_hazard_interaction_diagnostics.py` (`Suites 6A–6D`) and `core/stage5_mitigation_selection_and_window_diagnostics.py` (`Suites 7A–7C`), with `Suite 8A-2` testing `32` locked `W5_2004 + pair1_10y_curve` combinations (`Panel A` `homo` + `het`):

1. **Stacking Unregularized Slow Macros Fails at `h >= 36` (`Suite 6C`):** `0 / 56` `5`-view Panel A stacks clear all `7` structural gates when `lambda = 1e-4`, proving regularized inner-CV ridge (`h <= 12`) and orthogonal `1`-family screening (`h >= 36`) are required.
2. **Pairwise `H1 × H4` (`Suite 6B`) & Regularized `Panel B` Rescue (`Suite 7C`):** Dropping `home_short_rate` + inner-CV ridge (`lambda in {0.01, 1, 10, 100, 500, 2000}`) rescues `Panel A` (`h1` `+0.01099` -> `+0.01506` under `W5`) AND `Panel B` US SEC (`tier1 +0.0513–+0.0576`, `h1 +0.0348–+0.0393`, `h12 +0.0052–+0.0234` vs `-0.18.. -0.39` unregularized).
3. **`Suite 8A-2` (`32`-Combo `W5_2004 + pair1_10y_curve` Top Scores):** Under unsmoothed `macro_none`, `pw + yj_soft` topped `dec3` at `+0.00943` (`tier1 +0.00831`, `h1 homo +0.01506 / het +0.03309`, `h12 +0.00492 / +0.01364`), while `macro_all_softsign + pw + yj_soft` scored lower in-regime (`dec3 = +0.00737`) and `rob_soft` won `tier1` (`macro_none`) and multi-policy `h1` via `G1-19` parsimony.

### 6.2 Full In-Context Interaction Matrix & `4`-Method (`M1–M4`) Selection Confidence Audit (`Suite 9B`)

Executed via `core/stage5_selective_smoothing_and_h2_confidence_diagnostics.py` (`--max-workers 5`, exit `0`) across **`3` Panels × `5` Macro Policies × `4` `H2` Methods (`us_cont` on `Panel B`) × `5` `H3` Smoothers** (`100` combinations on `Panel_A`, `100` on `Panel_A_ext`, `25` on `Panel_B`), scored over **`3` common views (`tier1, h1, h12`)** with exact paired **`SE_eff = max(SE_company, SE_time_block)`** and `Phi(z)` confidence:

- **Critical Safety Audit Disclosure (`_is_safe` vs `pw_quad`):** `run_4method_selection_audit` filters candidates through `_is_safe(r): tb_r2l <= 0.0 and max_cond_within_tw < 1e6`. On **`Panel_A`**, `all_soft__pw_quad__yj_soft` (`tb_r2l = -0.054`) and `all_c3__pw_quad__yj_soft` (`tb_r2l = -0.023`) barely slip past `tb_r2l <= 0`, **even though their `CS` linear `is_TW` leakage jumps `4×` (`cs_r2l = +0.300..+0.320` vs `+0.054..+0.079` for `pw` / `pw_lin_iso`, `cs_r2q = +0.623..+0.661`)**, `none__pw_quad__yj_soft` (`+0.018`) & `tri__pw_quad__yj_soft` (`+0.002`) directly violate `tb_r2l <= 0`, and `pw_quad` overfits `h12` (`-0.0177..-0.0238`). Notice **`M4` at `90%` and `95%` confidence automatically eliminates `pw_quad` on `Panel_A` (`none__pw__rob_soft`)**! Accordingly, `pw_quad` is rejected regardless of raw `M1/M3` flags.

**Table 6.2A — `Panel_A` (`n_cos = 135` Common 3-View; `6` Core Macros + `2` Ratios + `H2` `earnings_yield`) Top Clean & Reference Combinations**

*(Overall `Panel_A` `het` Audit: `M1/M2/M3/M4_75` flagged `all_soft__pw_quad__yj_soft` [`cs_r2l = +0.320`, rejected on `ne^2` leakage]; **`M4_90%` & `M4_95%` = `none__pw__rob_soft`**; `M4_minimax` safe ex-`pw_quad` favors `pw_lin_iso`.)*

| Rank (`dec3_het`) & Combo ID (`Macro__H2__H3`) | `c` | `dec3` (`het` / `homo`) | `t1 / h1 / h12` (`TB het`) | `het - homo` (`z`, `P`) | `r2l` (`CS / TB`) | `h1` `mMAE / wMAE` (`m95 TW/US`) | `h12` `mMAE` (`m95 TW/US`, `w95`, `cal12`) | `vs #1` (`d, se, z, P, tb`) |
|---|---|---|---|---|---|---|---|---|
| `1.` `all_soft__pw_quad__yj_soft` *(REJ `cs_r2l`)* | `9` | `-0.00075 / +0.01042` | `+0.0115 / +0.0064 / -0.0201` | `+0.02188` (`+3.72, 100.0%`) | `+0.320 / -0.054` | `5.368 / 7.737` (`94.5 / 95.2%`) | `34.18` (`94.3 / 93.8%`, `92.8%`, `.0146`) | `#1` |
| `4.` `none__pw_quad__yj_soft` *(UNSAFE `tb_r2l`)* | `8` | `-0.00341 / +0.01215` | `+0.0047 / +0.0089 / -0.0238` | `+0.01797` (`+2.87, 99.8%`) | `+0.286 / +0.018` | `5.361 / 7.714` (`94.3 / 95.1%`) | `34.55` (`94.1 / 92.9%`, `93.3%`, `.0139`) | `-0.00697, .0076, -0.92, 18.0%, 2/5` |
| **`5.` `none__pw_lin_iso__yj_soft` (#1 SAFE)** | `7` | **`-0.00356`** `/ +0.01079` | `-0.0025 / +0.0050 /` **`-0.0133`** | `+0.01913` (`+3.08, 99.9%`) | **`+0.079 / -0.160`** | `5.360 / 7.700` (`94.3 / 95.2%`) | `33.75` (`94.5 / 93.5%`, `93.2%`, `.0125`) | `-0.00741, .0085, -0.87, 19.3%, 1/5` |
| `6.` `all_c3__pw_lin_iso__yj_soft` | `8` | `-0.00419 / +0.00917` | `+0.0019 / +0.0006 / -0.0150` | `+0.02000` (`+3.30, 100.0%`) | `+0.108 / -0.179` | `5.377 / 7.732` (`94.2 / 95.2%`) | `33.95` (`94.2 / 93.8%`, `93.0%`, `.0140`) | `-0.00754, .0066, -1.13, 12.8%, 0/5` |
| **`8.` `none__pw_lin_iso__rob_soft`** | `6` | **`-0.00473`** `/ +0.00986` | `-0.0020 / +0.0027 / -0.0149` | `+0.01894` (`+3.02, 99.9%`) | **`+0.065 / -0.176`** | `5.363 / 7.737` (`94.2 / 95.2%`) | `33.83` (`94.4 / 93.4%`, `93.1%`, `.0133`) | `-0.00811, .0088, -0.92, 17.9%, 1/5` |
| `9.` `all_soft__pw_lin_iso__yj_soft` | `8` | `-0.00486 / +0.00790` | `+0.0035 / +0.0011 / -0.0192` | `+0.02115` (`+3.62, 100.0%`) | `+0.147 / -0.193` | `5.367 / 7.725` (`94.5 / 95.2%`) | `34.06` (`94.3 / 93.9%`, `92.6%`, `.0155`) | `-0.00627, .0066, -0.96, 16.9%, 0/5` |
| `10.` `none__pw__yj_soft` | `6` | `-0.00533 / +0.00943` | `-0.0036 / +0.0049 / -0.0173` | `+0.01868` (`+3.02, 99.9%`) | `+0.069 / -0.171` | `5.361 / 7.712` (`94.2 / 95.2%`) | `33.81` (`94.6 / 93.5%`, `93.3%`, `.0120`) | `-0.00889, .0114, -0.78, 21.8%, 1/5` |
| `11.` `none__pw_lin_iso__rob_atan` | `6` | `-0.00541 / +0.00926` | `-0.0026 / +0.0026 / -0.0162` | `+0.01888` (`+3.00, 99.9%`) | `+0.065 / -0.179` | `5.363 / 7.749` (`94.1 / 95.2%`) | `33.91` (`94.4 / 93.4%`, `93.0%`, `.0132`) | `-0.00856, .0085, -1.01, 15.6%, 1/5` |
| `13.` `all_soft__pw__yj_soft` | `7` | `-0.00556 / +0.00737` | `+0.0010 / +0.0013 / -0.0189` | `+0.02025` (`+3.44, 100.0%`) | `+0.140 / -0.203` | `5.365 / 7.730` (`94.5 / 95.2%`) | `34.16` (`94.4 / 93.7%`, `92.8%`, `.0143`) | `-0.00829, .0066, -1.25, 10.5%, 0/5` |
| `19.` **`none__pw__rob_soft` (`M4_90/95` WIN)** | `5` | `-0.00747 / +0.00800` | `-0.0049 / +0.0024 / -0.0199` | `+0.01799` (`+2.81, 99.8%`) | **`+0.054 / -0.187`** | `5.362 / 7.749` (`94.2 / 95.2%`) | `33.95` (`94.6 / 93.3%`, `93.1%`, `.0122`) | `-0.01058, .0113, -0.94, 17.4%, 1/5` |
| *(Ref)* `tri__pw_lin_iso__yj_soft` | `8` | `-0.00949 / +0.00510` *(caveat)* | `-0.0064 / +0.0011 / -0.0232` | `+0.01884` (`+3.06, 99.9%`) | `+0.078 / -0.171` | `5.357 / 7.742` (`94.3 / 95.2%`) | `34.49` (`94.0 / 93.7%`, `92.8%`, `.0165`) | vs `none`: `d=-0.00597, z=-1.32, P=9.3%` |

**Table 6.2B — `Panel_A_ext` (`n_cos = 135`, `10` Extended `TW + US` Macros) Top Combinations (`all_soft` Fails Safety, `tri` Wins Cleanly)**

*(Overall `Panel_A_ext` `het` Audit: ALL `macro_all_softsign` & `macro_rule_unsupervised_tail_gate` rows FAIL `_is_safe` [`tb_r2l = +0.071..+0.147`]; `M1` [`unsafe`] = `all_soft__pw__yj_soft`; **`M2`** = `all_soft__pw_lin_iso__rob_atan` [`unsafe`]; **`M3` (`G1-19` safe)** = `all_c3__pw__rob_atan`; **`M3` (`strict` safe)** = `tri__pw_quad__yj_soft`; **`M4_75%` = `tri__pw__rob_soft`**; **`M4_90%` = `tri__pw__yj_soft`**; **`M4_95%` = `tri__pw_lin_iso__rob_soft`**; **`M4_minimax` = `tri__pw_lin_iso__yj_soft`**.)*

| Rank (`dec3_het`) & Combo ID | `c` | `Safe?` (`tb_r2l`) | `dec3` (`het` / `homo`) | `t1 / h1 / h12` (`TB het`) | `het - homo` (`z`, `P`) | `r2l` (`CS / TB`) | `h1` `m95` (`TW/US`) | `h12` `m95` (`TW/US`, `w95`, `cal12`) | `vs #1` (`d, se, z, P, tb`) |
|---|---|---|---|---|---|---|---|---|---|
| `1.` `all_soft__pw__yj_soft` *(FAILS)* | `7` | **`False`** (`+0.109`) | `-0.00736 / +0.00559` | `-0.0105 / -0.0024 / -0.0092` | `+0.02117` (`+3.63, 100.0%`) | `+0.514 /` **`+0.109`** | `93.9 / 94.6%` | `93.9 / 92.5%`, `92.9%`, `.0166` | `#1` |
| `2.` `all_soft__pw_lin_iso__rob_soft` *(FAILS)* | `7` | **`False`** (`+0.100`) | `-0.00765 / +0.00543` | `-0.0076 / -0.0037 / -0.0117` | `+0.02130` (`+3.64, 100.0%`) | `+0.508 /` **`+0.100`** | `93.9 / 94.6%` | `93.8 / 92.4%`, `92.8%`, `.0177` | `+0.00054, .0024, +0.23, 59.0%, 3/5` |
| **`10.` `tri__pw__yj_soft` (#1 SAFE ex-`quad`; `M4_90`)** | `7` | **`True`** (`-0.095`) | **`-0.01321`** `/ +0.00036` | `-0.0227 / -0.0040 /` **`-0.0129`** | `+0.01966` (`+3.30, 100.0%`) | `+0.482 /` **`-0.095`** | `94.0 / 94.8%` | `93.7 / 92.4%`, `93.0%`, `.0171` | `-0.00647, .0098, -0.66, 25.5%, 0/5` |
| **`11.` `tri__pw_lin_iso__yj_soft` (`M4_minimax`)** | `8` | **`True`** (`-0.096`) | **`-0.01373`** `/ +0.00013` | `-0.0212 / -0.0036 / -0.0164` | `+0.02012` (`+3.42, 100.0%`) | `+0.481 /` **`-0.096`** | `94.0 / 94.6%` | `93.8 / 92.5%`, `93.0%`, `.0169` | `-0.00565, .0098, -0.58, 28.2%, 1/5` |
| **`13.` `tri__pw_lin_iso__rob_soft` (`M4_95%` WIN)** | `7` | **`True`** (`-0.102`) | **`-0.01403`** `/ -0.00005` | `-0.0201 / -0.0048 / -0.0172` | `+0.01962` (`+3.24, 99.9%`) | `+0.477 /` **`-0.102`** | `94.0 / 94.7%` | `93.8 / 92.3%`, `92.9%`, `.0174` | `-0.00623, .0098, -0.64, 26.2%, 2/5` |
| **`14.` `tri__pw__rob_soft` (`M4_75%` WIN)** | `6` | **`True`** (`-0.101`) | `-0.01418 / -0.00050` | `-0.0227 / -0.0053 / -0.0146` | `+0.01929` (`+3.19, 99.9%`) | `+0.478 /` **`-0.101`** | `94.0 / 94.8%` | `93.7 / 92.3%`, `92.9%`, `.0176` | `-0.00736, .0104, -0.71, 23.8%, 1/5` |
| `15.` `tri__pw__rob_atan` | `6` | **`True`** (`-0.102`) | `-0.01456 / -0.00090` | `-0.0223 / -0.0047 / -0.0166` | `+0.01961` (`+3.25, 99.9%`) | `+0.478 / -0.102` | `94.0 / 94.8%` | `93.8 / 92.2%`, `92.9%`, `.0173` | `-0.00698, .0105, -0.67, 25.3%, 1/5` |
| `25.` `all_c3__pw__rob_atan` (`M3 G1-19`) | `6` | **`True`** (`-0.100`) | `-0.01586 / -0.00175` | `-0.0241 / -0.0053 / -0.0182` | `+0.01937` (`+3.21, 99.9%`) | `+0.480 / -0.100` | `93.7 / 94.7%` | `93.8 / 92.3%`, `93.1%`, `.0166` | `-0.00800, .0078, -1.03, 15.2%, 0/5` |
| `26.` `tri__pw_quad__yj_soft` *(REJ `cs_r2l`)* | `9` | `True` (`-0.018`) | `-0.01693 / -0.00154` | `-0.0195 / -0.0014 / -0.0299` | `+0.01945` (`+3.16, 99.9%`) | **`+0.552`** `/ -0.018` | `94.0 / 94.7%` | `93.8 / 92.5%`, `93.1%`, `.0158` | `-0.00250, .0104, -0.24, 40.5%, 3/5` |
| *(Ref)* `none__pw__yj_soft` | `6` | `True` (`-0.070`) | `-0.01945 / -0.00376` | `-0.0429 / -0.0019 / -0.0135` | `+0.01829` (`+2.92, 99.8%`) | `+0.399 / -0.070` | `94.2 / 94.8%` | `93.9 / 92.0%`, `93.3%`, `.0151` | vs `all_soft`: `d=-0.01280, z=-1.23, P=10.9%` |
| *(Ref)* `none__pw_lin_iso__rob_soft` | `6` | `True` (`-0.077`) | `-0.01928 / -0.00318` | `-0.0395 / -0.0032 / -0.0151` | `+0.01756` (`+2.73, 99.7%`) | `+0.392 / -0.077` | `94.2 / 94.8%` | `93.9 / 91.7%`, `93.3%`, `.0152` | vs `tri__pw__rob_soft`: gain `+0.006–+0.007` |

**Table 6.2C — `Panel_B` (`n_cos = 16` Common 3-View, U.S. `SEC` Exploratory) Macro-Policy & Smoother Confidence Audit**

*(Overall `Panel_B` `het` Audit: `M1 = all_c3__us_cont__yj_soft`; **`M2/M3/M4_75/M4_90/M4_95 = none__us_cont__rob_soft_c3`** [`cost=4`]; `M4_minimax = all_c3__us_cont__rob_soft`; under fixed **`tri`**: **`M1–M4_75, minimax = tri__us_cont__rob_atan`**.)*

| Rank & Combo (`Macro__us_cont__H3`) | `c` | `dec3` (`het` / `homo`) | `t1 / h1 / h12` (`TB het`) | `het - homo` (`z`, `P`) | `h1` `mMAE / wMAE` (`m95 US`) | `h12` `mMAE` (`m95`, `w95`, `cal12`) | `vs #1` (`d, se, z, P, tb`) |
|---|---|---|---|---|---|---|---|
| `1.` `all_c3__us_cont__yj_soft` | `6` | **`+0.03399`** `/ +0.03805` | `+0.0545 / +0.0308 / +0.0166` | `+0.03866` (`+2.12, 98.3%`) | `6.134 / 8.501` (`96.9%`) | `40.08` (`92.8%`, `93.3%`, `.0196`) | `#1` |
| `2.` `all_soft__us_cont__yj_soft` | `6` | `+0.03381 / +0.03817` | `+0.0553 / +0.0339 / +0.0123` | `+0.03843` (`+2.10, 98.2%`) | `6.117 / 8.472` (`97.0%`) | `40.18` (`92.8%`, `93.0%`, `.0211`) | `-0.00017, .0023, -0.07, 47.0%, 2/5` |
| `3.` `none__us_cont__yj_soft` | `5` | `+0.03249 / +0.03657` | `+0.0563 / +0.0136 / +0.0276` | `+0.03884` (`+2.10, 98.2%`) | `6.160 / 8.739` (`96.8%`) | `39.87` (`92.8%`, `93.3%`, `.0196`) | `-0.00157, .0098, -0.16, 43.6%, 3/5` |
| **`6.` `tri__us_cont__rob_atan` (`M1–M4` under `tri`)** | `5` | **`+0.03228`** `/ +0.03720` | `+0.0537 / +0.0152 / +0.0280` | `+0.03792` (`+2.06, 98.0%`) | `6.161 / 8.674` (`96.9%`) | `39.88` (`92.7%`, `93.1%`, `.0211`) | `-0.00193, .0061, -0.32, 37.5%, 2/5` |
| `9.` `tri__us_cont__yj_soft` | `6` | `+0.03161 / +0.03615` | `+0.0551 / +0.0126 / +0.0271` | `+0.03838` (`+2.06, 98.0%`) | `6.163 / 8.742` (`96.9%`) | `39.85` (`92.7%`, `93.3%`, `.0201`) | `-0.00235, .0078, -0.30, 38.2%, 2/5` |
| `10.` `all_c3__us_cont__rob_soft` (`minimax`) | `5` | `+0.03142 / +0.03629` | `+0.0490 / +0.0285 / +0.0168` | `+0.03780` (`+2.10, 98.2%`) | `6.132 / 8.457` (`96.9%`) | `40.17` (`92.8%`, `92.6%`, `.0231`) | `-0.00288, .0037, -0.78, 21.9%, 3/5` |
| **`11.` `none__us_cont__rob_soft_c3` (`M2–M4` WIN)** | `4` | `+0.03131 / +0.03504` | `+0.0557 / +0.0120 / +0.0262` | `+0.03894` (`+2.12, 98.3%`) | `6.159 / 8.730` (`96.9%`) | `39.90` (`92.9%`, `93.7%`, `.0171`) | `-0.00354, .0095, -0.37, 35.5%, 2/5` |
| `12.` `tri__us_cont__rob_soft` | `5` | `+0.03127 / +0.03638` | `+0.0515 / +0.0137 / +0.0287` | `+0.03780` (`+2.02, 97.9%`) | `6.161 / 8.703` (`97.0%`) | `39.86` (`92.8%`, `93.0%`, `.0211`) | `-0.00274, .0058, -0.48, 31.7%, 2/5` |

---

### 6.3 Multiple-Testing Tightening (`gate1_parameters_v4.json`, `Suite 8D`)

**Table 6.3A — `gate1_parameters_v3.json` (`10%` FDR) vs. Locked `gate1_parameters_v4.json` (`5%` FDR + `0.003` Floor) at `N_total = 2,200`**

| Metric / `Q1_18` Positive Control View (`lag1_w_gap`) | `v3` (`10%` FDR, `10%` pos ctrl) | `v4` (`5%` FDR, `max(0.003, 10% pos ctrl)`) | Exact Comparison / Feasibility at `N_total = 2,200` (`min_p = 1/2201 = 0.0004543`) |
|---|---|---|---|
| `tier1` (`n=167`, `pos_ctrl = +0.05231`) | `delta_min = 0.005231` | `delta_min = 0.005231` | Equal (`+0.05231` `> 0.03`; `clears_floor_95 = True`) |
| `h1` (`n=167`, `pos_ctrl = +0.04337`) | `delta_min = 0.004337` | `delta_min = 0.004337` | Equal (`clears_floor_95 = True`) |
| **`h12` (`n=156`, `pos_ctrl = +0.02722`)** | `delta_min = 0.002722` | **`delta_min = 0.003000`** | **`v4` tighter by `+0.000278` (`clears_floor_95 = True`)** |
| **`h36` (`n=143`, `pos_ctrl = +0.01405`)** | `delta_min = 0.001405` | **`delta_min = 0.003000`** | **`v4` tighter by `+0.001595` (`clears_floor_95 = True`)** |
| `h60` (`n=124`, `pos_ctrl = -0.01191`) | `delta_min = 0.004300` (fallback) | `delta_min = 0.004300` (fallback) | `clears_floor_95 = False` (`tb_gain = -0.01416`) |
| Primary **`BH` Rank-`1` Hurdle** (`m=16` single-view / `m=80` pooled) | `0.006250` / `0.001250` | **`0.003125`** / **`0.000625`** | **Achievable at `N_total = 2,200`** (`0.0004543 < 0.000625`; `0` extra copies!) |
| Diagnostic **`BY` Rank-`1` Hurdle** (`m=16` / `m=80`) | `0.001849` / `0.000252` | **`0.000924`** / **`0.000126`** | Single-view `m=16` passes at `2,200`; pooled `m=80` rank-1 `BY` (`1/7944`) requires rank `>= 4` (`0.000503 > 0.0004543`) or `N_total >= 8,000` |

*(No Stage 5 `evaluate-value` verdicts have been computed for any of the `24` candidate families; `N_total` stays `2,200` per `gate1_parameters_v4.json`, with `0` HTTP requests and `0` extra placebo compute unless the student explicitly requests a `BY`-rank-1 increase before `d02_preregistration_v2.json`.)*

---

## 7. Plan Section 8: Complete Candidate-Family (`23` Stage-4-Close -> `24` Post-`H6-Split`) + `3`-Control Readiness Register

*(Rows below reflect the verbatim `23`-family Stage-4-close snapshot `Replication snapshots/stage5_exploration_and_set_aside_register.tsv`. Under locked **`D1` Option A + `H6-Split` + `D2 pair1_10y_curve`** (`build_canonical_24_family_specs()` in `core/stage5_locked_mitigation_and_macro_diagnostics.py`), row `#17` **`oecd_ecb_stress_stage4`** splits into **`ecb_ciss_stress_stage4`** [`n = 168`, `Q3_18/Q1_22/Q3_22 = 177/184/173`, `confirmatory_m_primary`] + **`oecd_cli_stage4`** [`n = 28`, `exploratory_n_lt_30`] and `#14` **`home_yield_curve_stage4`** uses `(home_10y_yield, home_yield_curve)` [`home_short_rate` sensitivity-only], giving **`24` families = `16` confirmatory (`n >= 30`) + `8` exploratory (`n < 30`) + `3` controls**; `all 24 families = pending_student_d02_v2_preregistration`)*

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
| 22 | `tw_us_valuation_stage4` | `stage4_newly_aligned` | `company` | `148` (`yes`) | `170 / 164 / 163` | **`yes`** | `no` | `heavy_tail` + **Hazard #2:** TW `earnings_yield` `0` neg rows `MNAR` |
| 23 | `sec_profitability_growth_stage4` | `stage4_newly_aligned` | `company` | `19` (`no`) | `25 / 22 / 21` | **`yes`** | `no` | `Q1_18 n=19<30; heavy_tail` (`roe`, `revenue_growth`, `gross_prof`) |
| C1 | `output_labour` | `built_in_control` | `economy` | `control` | `control` | `no` | `no` | Negative control warning sign only (`imf_real_gdp_growth`) |
| C2 | `output_labour_us_monthly` | `built_in_control` | `economy` | `control` | `control` | `no` | `no` | Negative control warning sign only (`us_unemp_rate`, `us_ip_12m_pct`) |
| C3 | `positive_control_past_range` | `built_in_control` | `entry` | `control` | `control` | `no` | `no` | Positive control (`lag1_w_gap`; MUST pass Tier 1 & Tier 2 `h=1`) |

---

## 8. Student Decision Register (Locked Decisions & Remaining Confirmations Before `d02_preregistration_v2.json`)

No Stage 5 confirmatory hypothesis test (`evaluate-value --stage stage5`), `d02_preregistration_v2.json` lock, or final `PAI` / `Week-6 notebook` predictive model architecture has been created yet.

### 8.1 Locked & Conditionally Applied Rulings

1. **`D1` + `H6-Split` — `LOCKED` (Entry `257`, `Option A` + `H6-Split`):** `16` confirmatory (`n >= 30`, including `ecb_ciss_stress_stage4` `n=168`) + `8` exploratory (`n < 30`, including `oecd_cli_stage4` `n=28`) + `3` controls.
2. **`D2` — `LOCKED` (Entry `257`, `Option A = pair1_10y_curve`):** Primary tuple `(home_10y_yield, home_yield_curve)`; `home_short_rate` sensitivity-only.
3. **`D3` & `D3-Window` — `LOCKED` (Entries `252 & 257`):** Pure within-economy z-scoring omitting `is_TW` and country-suffixed splits (`§5.1.3`) over `W5_2004_tw_us_overlap` (`2004-01..cutoff`).
4. **Orthogonal `1`-Family `h >= 36` Macro Screening — `LOCKED` (Student 2026-12-17):** Screen `1` macro family at a time with block-permutation / `AR(1)` placebos rather than stacking slow macro columns simultaneously (`§5.4.4`).
5. **`D5` — `LOCKED` (Entry `255`, `G1-17` `Option A`):** Keep `G1-17` `2019–2026` (`Q3_18`, `Q1_22`, `Q3_22`) sealed until `Q1_18` locks (`h = 60` applies to `2018-12` only per `G1-11`).
6. **`D6` — `LOCKED` (Entries `257–258`, `gate1_parameters_v4.json`, `opening_ledger.tsv` Row `8`):** `bh_fdr = 0.05`, `by_fdr_diagnostic = 0.05`, `delta_min = max(0.003, 10% pos_ctrl)` at `N_total = 2,200` (`§6.3`).
7. **`D4c = het` & `D4b` Family — `CONDITIONALLY ACCEPTED / EMPIRICALLY PROVEN`:** Zero-`is_TW` `het` continuous scale (`§5.5.4`) beats `homo` at `P = 97.9%–99.99%` across all panels; `piecewise_centered` (`pw`/`pw_lin_iso`) beats `symmetric_censored` (`P >= 97.5%–99.7%`), and `pw_quad` is rejected (`cs_r2l` `4×` higher + `h12` overfit).

### 8.2 Remaining Confirmation / Selection Items Before Locking `d02_preregistration_v2.json`

1. **`D4a-macro` — Evidence-Based Selective Macro Smoothing Policy (`§5.1.4–§5.1.5` & `§6.2`):**

| Candidate Option | Confirmatory Macro Cols Smoothed | `Suite 9A` 19-Col `TB het` / `mMAE` / `wMAE` / `calErr95` | `Panel_A_ext` `r2l (TB)` & `dec3` Effect | Key Strength & Exact Caveat |
|---|---|---|---|---|
| **`S1`: `macro_selective_tri_evidence`** *(Recommended in-context winner)* | `6 / 19`: `epu`, `home_m2`, `bis_credit_priv`, `home_credit_spread`, `bis_credit_gap`, `home_10y_yield`*(guard)* + `3/6` expl | **`-0.00163`** (`best -0.00141`) / `15.7010` / **`9.8752`** / **`0.00896`** | Safe (`-0.095..-0.103`); lifts `dec3` `-0.01945 -> -0.01321` | Best `TB` & `95%` `PIT-cdf` cal; `Panel_A` joint caveat if `home_10y_yield` smoothed without `home_yield_curve` |
| **`S2`: High-Confidence (`P >= 94.7%`) Subset** | `2 / 19`: `epu_global_index` (`P=99.1–99.5%`), `home_m2_12m_pct` (`P=94.7–97.7%`) [+ expl `us_treasury_deficit` `P=100%`] | No multi-col yield distortion; `>= 94.7%` single-col proof only | Safe (`home_10y_yield` untouched) | Strict `P >= 94.7%` discipline; leaves `bis_credit_priv` (`+0.0354, P=83.8%`) unsmoothed |
| **`S3`: Zero-Peeking `macro_rule_nested_inner_g119`** | Dynamic per outer fold via inner `G1-19` `TB` | **`-0.00298`** / **`15.6904`** / `9.8951` / `0.00933` | Strictly zero outer peeking | Best `mMAE`, beats `macro_none` on all `4` metrics; adds dynamic inner-CV choice |
| **`S0`: `macro_none` (Unsmoothed)** | `0 / 19` | `-0.00495` / `15.7151` / `9.9045` / `0.00987` | Safe (`-0.070`), weaker `Panel_A_ext` & extrap | Best on narrow `Panel_A` `6`-macro bundle; vulnerable to out-of-regime macro spikes |

2. **`D4a-ratio` — `H3` Company-Ratio Bounded Smoother (`§5.3.4`, `§6.2`):** Because selective macro smoothing flips plain `M1` winners across panels within a narrow `P = 55%–87%` band, select between:

| Candidate Smoother | `cost` | `Panel_A` (`none` / `tri` + `pw_lin_iso`) | `Panel_A_ext` (`none` / `tri` + `pw_lin_iso`) | `Panel_B` (`none` / `tri`) | Verdict Summary |
|---|---|---|---|---|---|
| **`robust_softsign` (`rob_soft`)** *(Default `M3`/`M4` parsimony)* | `1` | **`M3/M4_75`** (`-0.00473`, `P=32–36%` vs `yj_soft`), **`M4_90/95` w/ `pw`** | **`M1 (none)` & `M3/M4_95` (`tri`)** (`-0.01403`) | `+0.03127` (`tri`) | Closed-form, parameter-free, lowest `max_lev` (`Suite 7A`), wins `M3`/`M4` across `Panel A` & `Panel A_ext` |
| **`yeo_johnson_softsign` (`yj_soft`)** *(`M1` raw argmax)* | `2` | **`M1`** (`-0.00356` `none` / `-0.00949` `tri`) | **`M1` & `M4_minimax` (`tri`)** (`-0.01321` `pw`) | **`M1 (none)`** (`+0.03249`), #2 `tri` | Highest raw `dec3` on `Panel A` & `Panel A_ext + tri`; `cost+1` (`MLE` power $\hat{\lambda}$) |
| **`robust_arctan` (`rob_atan`)** *(`Suite 7A` & `Panel B`)* | `1` | `#3` (`-0.00541` `none`) | **`M3 (pw)`** | **`M1–M4 (tri)` (`+0.03228`)** | Best overall `Suite 7A` (`+0.00280`) & `Panel B` under `tri` |

3. **`D4b` Sub-Variant Confirmation (`pw_lin_iso` vs `pw`, `§5.2.4`, `§6.2`):** Confirm between **`pw_lin_iso`** (`[ep, np, ne, ep^2, ep*bm]`, `cost +1`, `M1`/`M4_minimax` on `Panel_A`, wins `Suite 8B h12`, blocks quadratic `ne^2` asymmetry on `TW+US`) vs **`pw`** (`[ep, np, ne]`, `cost -1`, `M4_90/95` on `Panel_A`, `M2/M3/M4` on `Panel_A_ext`, `z = 0.05–0.90` tie with `pw_lin_iso`).
4. **`D7` — Student Initial Prior (`G1-25`) & Stage 5+ Architecture (`Option 2A` -> `Option 2B/2C/NN`) — `DEFERRABLE`:** Per `G1-25`, only needs to be recorded in `d02_preregistration_v2.json` immediately before running Stage 5 `evaluate-value` after `D4a–D4c` lock.
