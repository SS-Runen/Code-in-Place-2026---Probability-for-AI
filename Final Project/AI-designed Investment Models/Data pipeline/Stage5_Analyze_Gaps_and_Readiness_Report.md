# Stage 5 `analyze-gaps` & Modeling Readiness Report (Pre-D-02 v2)

> **Stage 4 Status:** **CLOSED** at local commit `f12cd60` (Decision Log Entry `250`, `Replication snapshots/opening_ledger.tsv` row `7`, `STAGE4_CLOSED_ENTER_STAGE5`).  
> **Gate 1 Lock & Stage 5 Hard-Stop Boundary (STRICTLY ENFORCED):** Active Gate 1 lock is `gate1_parameters_v4.json` (`Replication snapshots/opening_ledger.tsv` row `8`, chaining `v3 -> v2 -> v1`: `5%` `BH`/`BY` FDR and `delta_min = max(0.003, 10% pos_ctrl)` at `N_total = 2,200`, while `stage5_analyze_gaps_report.json` was generated at Stage 4 close under `gate1_parameters_v3.json`). This report covers ONLY Stage 5 `analyze-gaps` diagnostics on open Quadrant `Q1_18` (pre-cutoff `<= 2018-12`, training companies `train_company`) plus value-free multi-quadrant and sealed availability counts under the frozen `Option 2A` screening baseline (Student-$t$ midpoint `m` + Hurdle-LogNormal log-gap `w`, `Option 3a` `S05` feasible pool `161 / 204` primary and `Option 3b` `211 / 264` sensitivity), with Gate `G1-17` keeping post-2018 open quadrants (`Q3_18`, `Q1_22`, `Q3_22`) and locked-test quadrants (`Q2_18`, `Q4_18`, `Q2_22`, `Q4_22`) strictly unqueried prior to Stage 5 `D-02 v2` preregistration (`d02_preregistration_v2.json`):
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
> - `Data Downloads/Pipeline data/processed/diagnostics/stage5_hazard_mitigation_diagnostics.json` (`Stage 5 Single-Hazard Diagnostics`)  
> - `Data Downloads/Pipeline data/processed/diagnostics/stage5_cross_hazard_interaction_diagnostics.json` (`Suites 6A–6D`)  
> - `Data Downloads/Pipeline data/processed/diagnostics/stage5_mitigation_selection_and_window_diagnostics.json` (`Suites 7A–7C`)  
> - `Data Downloads/Pipeline data/processed/diagnostics/stage5_locked_mitigation_and_macro_diagnostics.json` (`Suites 8A–8D`)  
> - `Data Downloads/Pipeline data/processed/diagnostics/stage5_selective_smoothing_and_h2_confidence_diagnostics.json` (`Suites 9A–9B`)  
> - `Data Downloads/Pipeline data/processed/diagnostics/stage5_coupled_pair_smoothing_audit.json` (`Suite 9C`)  
> - `Data Downloads/Pipeline data/processed/diagnostics/stage5_nonlinear_mitigation_diagnostics.json` (`Suite 10`, open `Q1_18 <= 2018-12` exploratory nonlinear diagnostics)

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
| `m` / `w` | **Midpoint return `m` (`m_direction`) / Range `w` (`w_gap`)** | Target monthly interval summaries derived from natural-log returns relative to prior-month split-only close anchor (`Anchor Option 1`: `y_low = ln(adj_low / adj_anchor)`, `y_high = ln(adj_high / adj_anchor)`): midpoint `m = (y_low + y_high) / 2` and normalized price range `w = y_high - y_low >= 0` (`z = ln(w)` for `w > 0`). |
| `CS` / `TB` / `CV` / `dec` | **`CV` (`Cross-Validation`: `5`-fold out-of-sample), `CS` (Company-Split `CV`), `TB` (horizon-purged Time-Block `CV`), `dec = min(CS, TB)`** | `CV` holds out either random entities (`CS`, `5` folds) or contiguous calendar blocks (`TB`, `5` folds with symmetric `h`-month boundary purging and embargo); `dec` takes the conservative bottleneck `min(CS, TB)`. `cs3` / `tb3` / `dec3` average across the `3` clean views `{tier1, h1, h12}`. |
| `LOSO` / `LOO` | **`LOSO` (Leave-One-Stratum-Out) / `LOO` (Leave-One-Out Grid-Bayes)** | `LOSO` (`§4.4`, `§5.5`) fits Option `2A` on `4` eligible strata (`n >= 20` companies) and predicts on the held-out `5`th stratum; `G1-23` `LOO` (`§4.4`) tests whether each held-out stratum's gain lies inside the `90%` Predictive Interval (`PI`) fitted on the other `4` strata. |
| `homo` / `het` | **Homoscedastic (`homo`) vs Heteroscedastic (`het`) Scale** | `homo` fits one fold-constant residual variance `sigma_m^2, sigma_z^2` (Option `2A` baseline); `het` fits market-agnostic continuous-covariate residual variance `sigma_m(S_i)^2, sigma_z(S_i)^2` (`§5.5.3`) with zero `is_TW` indicator. |
| `M1` / `M2` / `M3` / `M4` | **4 Model-Selection Rules (`Suite 9B`, `§6.2`, & `Suite 10A-1`)** | `M1`: plain `argmax(dec3)` (per-view `min(CS, TB)` mean; no parsimony or safety check); `M2`: Gate `G1-19` `50%`-SE tie band choosing lowest `cost_rank` within `0.6745 * SE_eff` (`Z_50PCT_TWO_SIDED`, using `TB`-only `IPW` on `common_3v_cos` borrowing `h1`'s `dp`); `M3`: `_is_safe`-filtered `G1-19` (`tb_r2l <= 0` and `max_cond_within_tw < 1e6` in `Suite 9B`; `Suite 10A-1` additionally excludes `pw_quad` explicitly; `cs_r2l` can still pass `Suite 9B`'s `_is_safe` — see `§6.2` caveat); `M4` (`M4_75`, `M4_90`, `M4_95`): greedy confidence-gated ladder along `cost_rank` (`P(cand > cur) >= {75%, 90%, 95%}` + `cal_err <= cur + 0.01`, path-dependent so lower-bar `M4_75` can climb a different branch than `M4_95` and minimax is evaluated separately rather than inside the greedy loop) + `M4_minimax` (minimizing worst-case regret inside safe pool). |
| `none` / `tri` / `tail` / `all_c3` / `all_soft` / `nested` / `Option M-A` | **`Suite 9A–9C` Macro Smoothing Policies (`§5.1.3`)** | `none` (`macro_none`): unsmoothed `W5_2004` z-scores; `tri` (`macro_selective_tri_evidence`): smooths the `6/19` confirmatory columns with `tri_s or tri_b` in `Suite 9A` (`tri_s` = `rob_soft` passes `_passes_tri`; `tri_b` = best bounded smoother passes `_passes_tri`); `Option M-A`: locked `4`-col `Suite 9C` set (`epu_global_index`, `home_m2_12m_pct`, `bis_credit_priv_gdp_adj_a`, `us_treasury_deficit_outlay_pct`); `tail` (`macro_rule_unsupervised_tail_gate`): unsupervised `train kurt > 3.0` or `max |z| > 4.5` (`10/19` cols); `nested` (`macro_rule_nested_inner_g119`): zero-peeking outer-fold inner `TB` selector; `all_c3` (`macro_all_c3_softsign`): `rob_soft_c3` on all macros; `all_soft` (`macro_all_softsign`): `rob_soft` on all macros. |

### 0.2 Project, Defect, Hazard, Decision & Window Codes

| Domain | Standardized Codes & Full Definitions |
|---|---|
| **Defect Families (`Defect_Audit_and_Verification_Register.md`)** | `CODE-ALIGN-DEI-SHADOW`: fixed Stage 1/3 SEC Document & Entity Information (`DEI`) cover-page row shadowing; `CODE-ALLOC-SEC-SCHEMA-DRIFT`: fixed Stage 4 allocation schema mismatch; `CODE-ALLOC-QUOTA-SPLIT-OPTIMISM`: fixed uncalibrated XBRL split hints; `PLAN+CODE-ALLOC-KISH-UNCOVERED-BLIND`: covered-only Kish targeting gap; `PLAN+CODE-ALLOC-UNIFORM-SH-PROXY`: uniform dispersion fallback gap; `EXT+AMP-SAMPLE-CAP-FLOOR-GAP`: external `24 req/day` U.S. API cap sample-floor gap; `EXT-XBRL-NONVC-SCALE-NOISE` + `DEF-21`: upstream issuer XBRL `>= 50x` / `5x–50x` share-unit jump guard. |
| **Structural Hazards (`§5`)** | `H1` (`§5.1`): Cross-market exchange confounding in shared macro levels; `H2` (`§5.2`): TW `earnings_yield` Missing Not At Random (`MNAR`) left-truncation; `H3` (`§5.3`): Heavy-tail financial ratio outliers; `H4` (`§5.4`): Exact algebraic collinearity (`VIF = 1e12`) in `home_yield_curve_stage4`; `H5` (`§5.5`): `LOSO` subgroup heteroskedasticity and calibration shift; `H6` (`§5.6`): Accepted Stage 4 US/OECD sample caps and `19/26` stratum gaps. |
| **Quadrants, Splits & Baselines** | `Q1_18`, `Q3_18`, `Q1_22`, `Q3_22` (open training quadrants split by cutoff `2018-12` [`_18`] and `2022-12` [`_22`]); `Q2_18`, `Q4_18`, `Q2_22`, `Q4_22` (sealed locked-test quadrants). `S00..S25`: `26` sampling strata (`S00_very_complete` US vs `S02–S05` TW vs `S06–S25` US). `C1..C3` (`C1`, `C2`, `C3`): `3` built-in benchmark controls (`output_labour`, `output_labour_us_monthly`, `positive_control_past_range`). `Option 2A` (`Student-t(m) + Hurdle-LogNormal(w)` linear ridge baseline), `Option 2B` (coupled `w ~ |m|`), `Option 2C` (nonlinear extension), `Option 3a` (`S05` pool `161/204`), `Option 3b` (`S05` pool `211/264`). `TW-Test-A` (`263` TW + `15` US) and `TW-Test-B` (`223` strict TW + `15` US). `D-02 v1/v2` (`d02_preregistration_v1/v2.json`), `ID` (`Identifier`). |
| **Gate 1 Frozen Rules (`v1..v4`)** | `G1-01..G1-25`: Project governance locks (`G1-03` stratum frame; `G1-11` `h=60` restricted to `2018-12` cutoff; `G1-16` 2022 refit rule; `G1-17` 2019–2026 seal; `G1-19` `50%` SE tie-band parsimony ladder; `G1-21` causal `home_economy_macro`; `G1-23` `>= 0.88` `LOSO` `90%` `PI`; `G1-24` `v4` `5%` `BH`/`BY` FDR + `delta_min >= 0.003` + `C_grid >= 0.90`; `G1-25` pre-test prior recorded before Stage 5 `evaluate-value`). `LOCK_CREATED_GATE1_V4` & `STAGE4_CLOSED_ENTER_STAGE5` (`opening_ledger.tsv` Rows `7–8`). |
| **Stage 5 Student Decisions (`§8`)** | **Locked:** `D1` (`Option A`: `16` confirmatory + `8` exploratory), `H6-Split` (split `ecb_ciss_stress_stage4` `n=168` from `oecd_cli_stage4` `n=28`), `D2` (`Option A` `pair1_10y_curve`), `D3` (pure within-economy macro z-scoring without `is_TW` or country-suffixed splits [`D3-A1`]), `D3-Window` (`W5_2004_tw_us_overlap`, `2004-01..cutoff`), **Orthogonal `1`-family `h >= 36` macro screening** (`Entry 260`), **`D4a-ratio & NL-H3 = robust_softsign`** (`Entries 262, 270–271`, `H3` linear Stage 5 & all nonlinear learners), **`D4a-macro & NL-Macro = Option M-A + 1-family Option D1`** (`Entries 260, 264, 272–273`, `Path NL-M1`: `4` cols `epu_global_index`, `home_m2_12m_pct`, `bis_credit_priv_gdp_adj_a`, `us_treasury_deficit_outlay_pct` smoothed via `robust_softsign`, keeping coupled `home_yield_curve_stage4` & `long_rates_yield_curve` plus unproven/harmed series unsmoothed; unconditional normative ban on `is_TW` & jurisdiction-specific predictors without testing explicit `is_TW`), **`D4b = Option H2-H` & `NL-H2 = pw_lin_iso` linear-skip (`Entries 268–269`)** (`pw` in `1`-family Stage 5 linear screening, `pw_lin_iso` linear expansion `[ep, np, ne, z(ep^2), z(ep*bm)]` in stacked multi-macro linear models alongside a matched-`pw` diagnostic baseline for clean macro-interaction attribution, and `pw_lin_iso` additive linear-skip `f_nl(X_sym) + beta_ne * ne` across nonlinear models; `pw_quad`/`pw_orth` rejected), **`D4c = het`** (`Entry 262`, zero-`is_TW` continuous scale), `D5` (`G1-17` Option A), and `D6` (`Option 2` `gate1_parameters_v4.json`). **Pending Confirmation (`§8.2`):** **ALL Stage 5 preprocessing & screening rules are LOCKED; ONLY deferrable `D7`** (`G1-25` prior & final measure/model architecture, carrying the mandatory `Suite 10C` nonlinear `is_TW` `ROC-AUC`/`BSS` audit guardrail) remains open. |
| **10 Proposed Pre-Cutoff Windows (`W0..W9`)** | `W0_full_pre_cutoff` (`W0`: `1946-01`), `W1_50y_1969` (`W1`: `1969-01`, 50y), `W2_1980_weo_era` (`W2`: `1980-01`), `W3_1995_cbc_yield_era` (`W3`: `1995-01`), `W4_1999_equity_start` (`W4`: `1999-01`), **`W5_2004_tw_us_overlap` (`W5`: `2004-01`, LOCKED `D3-Window`)**, `W6_per_col_matched_tw_us_start` (`Window W6`: per-col `max(TW_start, US_start)`), `W7_rolling_10y_causal` (`W7`: causal 120m), `W8_rolling_15y_causal` (`W8`: causal 180m), `W9_expanding_causal` (`W9`: causal `<= t`, `min_obs=12`). |

### 0.3 Statistical, Predictive, Transform & Confidence Metrics

| Term / Symbol | Full Definition & Role |
|---|---|
| `IPW` / `n_eff` / `SMD` | **Inverse Probability Weighting** (`N_h / n_h` sampling-frame weights) / **Kish Effective Sample Size** (`(sum w)^2 / sum w^2`) / **Standardized Mean Difference** (`(mean_sample - mean_frame) / pooled_sd`; balance target `<= 0.1`). |
| `SE`, `SE_company`, `SE_time_block`, `SE_eff`, `z`, `P(Delta > 0)` | **Standard Error** of paired candidate difference `Delta = score_A - score_B`: `SE_company` (`IPW` company-clustered SE), `SE_time_block` (paired across `5` `TB` folds, `df = 4`), **`SE_eff = max(SE_company, SE_time_block)`**, Wald statistic **`z = Delta / SE_eff`**, and one-sided Gaussian confidence **`P(Delta > 0) = Phi(z)`** (`ci95_low/high` = `Delta +/- 1.96 * SE_eff`). *(Note: when `SE_time_block` [`df = 4`] binds, Gaussian intervals are narrower than exact Student-$t_4$ [`t_{0.975,4} = 2.776`, `1.42x` wider `95%` CI; `z = 2.0` gives `97.7%` Gaussian vs `94.2%` $t_4$ one-sided], and pooling `h12` with `tier1`/`h1` across fold index `k` introduces a small calendar-block offset.)* |
| `SD` / `IQR` / `MAD` / `MAE` / `RMSE` / `MLE` | **Standard Deviation** / **Interquartile Range** (`p75 - p25`) / **Median Absolute Deviation** (`1.4826 * MAD`) / **Mean Absolute Error** (`mMAE`, `wMAE` in percentage points `pp`) / **Root Mean Squared Error** / **Maximum Likelihood Estimation**. |
| `VIF` / `ctw` / `cus` / `cond` / `RD_US` | **Variance Inflation Factor** (`>= 10` high, `1e12` singular) / Condition numbers within `TW` (`ctw`), within `US` (`cus`), and pooled (`cond`) / Rank-Deficient `US` folds (`RD_US`). |
| `PCA` / `PCA-2` / `AR(1)` / `EM` | **Principal Component Analysis** (`2` training-fitted orthogonal macro PCs in `Suite 8C`) / First-order Autoregressive process / **Expectation-Maximization** (`10`-step weighted Student-$t$ residual variance update in `het`). |
| `OLS` / `GLM` / `NN` / `BN` | **Ordinary Least Squares** / **Generalized Linear Model** / **Neural Network** / **Bayesian Network**. |
| `LogReg` / `HGB` / `MLP` / `Spline` | **Logistic Regression** (`L2`-regularized binary classifier) / **Histogram-based Gradient Boosting** (`HistGradientBoostingRegressor` & `HistGradientBoostingClassifier`) / **Multi-Layer Perceptron** (2-layer regularized neural network `MLPRegressor` & `MLPClassifier`) / **`SplineTransformer` + Ridge** (B-spline basis expansion with $L_2$ ridge penalty). |
| `ROC-AUC` / `BSS` / `OOF` / `linear-skip` | **Area Under the Receiver Operating Characteristic Curve** (`0.50` = random guessing, `1.00` = perfect separation) / **Brier Skill Score** ($1 - \text{BS}_{\text{model}} / \text{BS}_{\text{climatology}}$; `<= 0` = no skill over prevalence baseline) / **Out-of-Fold** out-of-sample CV predictions / **Linear-Skip Guardrail** ($\hat{y} = f_{\text{nl}}(X_{\text{sym}}) + \beta_{ne}\cdot ne$, confining the `US`-only negative earnings-yield branch $ne$ strictly to an additive linear slope). |
| `BH` / `BY` / `FDR` / `C_grid` / `delta_min` | **Benjamini–Hochberg** (`5%` primary `v4` FDR) / **Benjamini–Yekutieli** (`5%` arbitrary-dependence diagnostic `v4` FDR) / **False Discovery Rate** / Grid-Bayes posterior probability (`G1-23` `coverage_bar >= 0.88` on `90%` `PI` transfer using adaptive HalfNormal prior scale; `G1-24` `>= 0.90` funding bar) / Minimum practical excess `log10` Score gain (`max(0.003, 10% pos_ctrl)` in `v4`). |
| `MNAR` / `MCAR` / `ECDF` | **Missing Not At Random** (`TWSE BWIBBU_d` omits `P/E` when `earnings <= 0`) / **Missing Completely At Random** / **Empirical Cumulative Distribution Function** (`train_ecdf_probit`). |
| `het_f` / `het_vs_eh` | Pure feature likelihood gain atop `het` baseline (`het_feature_gain_vs_empty_het`) / Combined feature + scale gain atop empty `homo` (`het_gain_vs_empty_homo`). |
| `H3` Smoother Codes | `rob_soft` = `robust_softsign`, `rob_soft_c3` = `robust_softsign_c3` (`c=3`), `rob_atan` = `robust_arctan`, `rob_atan_c3` = `robust_arctan_c3`, `rob_tanh_c3` = `robust_tanh_c3`, `rob_sig` = `robust_sigmoid`, `rob_asinh` = `robust_asinh`, `yj_soft` = `yeo_johnson_softsign`, `winsor_p01_p99` = `1%–99%` winsorization, `train_ecdf_probit` = Empirical CDF probit. |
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
| `dmu` | `abs(mean_TW - mean_US)` shift between `TW` and `US` z-score means across `Panel A h1` evaluation rows (`2004–2018` overlap) |
| `r2l` / `r2q` / `r2_quad` | Out-of-fold linear / quadratic $R^2$ predicting `is_TW` from model features (exchange-identity leakage; `<= 0` is safe; see `§5.2.4` & `§6.2` for `Suite 8B`/`9B`/`10A-1` `4/5` TB fold scaling and `p > 16` caveats) |
| `lev` / `max_lev` / `max\|x\|` / `max_abs_x_te` | In `Suite 7A` (`Table 5.3A`), 1D squared-deviation share `max_i z_i^2 / sum_j z_j^2` (proportional to hat leverage in a centered 1-predictor regression) / Maximum out-of-sample predictor magnitude `max_ij \|X_te[i, j]\|` |
| `cs3` / `tb3` / `dec3` / `dec5` / `ho3` | Mean `CS`, `TB`, and deciding `min(CS, TB)` IPW $\log_{10}$ likelihood gain across `3` views (`tier1, h1, h12`) or `5` views (`tier1, h1, h12, h36, h60`) / Homoscedastic (`homo`) `3`-view deciding IPW gain |
| `m95` / `w95` / `mMAE` / `wMAE` / `calErr95` / `cal12` / `out50` | Empirical `95%` `PIT-cdf` coverage for midpoint `m` and positive gap `w > 0` / Mean `MAE` (`pp`) for `m` and `w` / Mean `|cov95 - 0.95|` calibration error (`cal12` = at `h12`) / Count of views (`0..3`) clearing `+0.6745 * SE_eff` (`G1-19` `50%` tie band, `Z_50PCT_TWO_SIDED`) |
| `raw_z` / `fwd` / `rev` | Unsmoothed `W5_2004` $z$-score without bounded ratio smoothing / Forward `Q1_18` regime extrapolation (`2004–2007 -> 2010–2018`) / Reverse regime extrapolation (`2010–2018 -> 2004–2007`) |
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
  - *(Note: TW counts above differ by `1–2` entities from `Data collection plan v4 §20.7` [`222/233/243/222` in `TW-Test-A`, `195/193/208/182` in `TW-Test-B`] because `stage5_analyze_gaps.py` enforces a stricter `h=1` full-month boundary filter `max_ipo = 2018-10-31`, `min_dl_tw = 2019-03-01` vs. Plan `§20.7`'s raw manifest date-span counts.)*
  - **Key readiness implication:** Locked-test `n_eff < 30` across all 4 quadrants (`21.27–24.86`) because only `15` US locked-test companies were affordable within free AV Day 2 quota. Stage 6 confirmatory power will reflect this pre-known US test ceiling.

### 2.3 Accuracy, Schema Integrity & Precision Contracts

- **Parser & Schema Audits (`align_entries_summary.json`):** `macro_schema_mismatch_count = 0`, `tw_mi_taiex_header_mismatches = 0`, `twt49u_json_parse_errors = 0`, `sec_currency_mismatch_blocked = 0`, `s9_filer_status_diff_2018 = 0`, `s9_filer_status_diff_2022 = 0`, `locked_test_companies_aligned = 0`.
- **Causal & Quality Filters Applied:** `5,538` non-FY annual flows, `1,290` comparative future concepts, `173` invalid-span quarterly buckets, `107` short-WAVG share rows, `46` missing-start flow rows rejected; `1,239` exact GAAP TTM quarterly rows built; `30` causal split-share adjustments and `28` `>= 50x` US share-scale anomalies flagged; `378` TW negative-turnover rows nulled and `378` negative VWAPs repaired; `5,747` TW `BWIBBU_d` non-positive P/E rows kept explicitly blank; `5` BLS-direct vs DBnomics overlapping series (`96` months `2017–2024`) verified within rounding tolerance (`0.0000–0.0263` max rel diff).
- **Precision (`Stage 2` Census & `PIT-filing` vs Period-End Scope):** `37 / 37` datasets have validated `unit_record_valid = yes` (`18` monthly, `8` quarterly, `8` annual, `3` daily), exact `10-K/10-Q/20-F` `period_start..period_end` and strict **`PIT-filing`** (`filed_date <= buy_month-31`, locked under Phase 2 `Decision D1-A` superseding Plan v4 §0.1 on SEC rows to prevent comparative-restatement look-ahead) in Tier 2, exact month-end `BWIBBU_d`/`MI_INDEX`/`FMSRFK` dates in TW, while macroeconomic series remain aligned by `input_period_end <= buy_month` (`period-end` basis; macro publication-lag/vintage revisions are not modeled).
- **Reason-Code Provenance (`140,552` Tier-2 / `35,138` Tier-1 rows):** Zero `macro_missing_reason` failures (`100%` matched); `1,650` Tier-1 / `9,932` Tier-2 US `not_reported` SEC fundamentals, `382` / `1,528` TW `twse_historical_fundamentals_unavailable`; **`mcap_incalculable_reason` (Tier-2 / Tier-1):** `missing_adr_ratio = 736 / 217`, `missing_fmsrfk_turnover_shares = 1,616 / 404`, `negative_book_equity = 248 / 65`, `sec_xbrl_shares_scale_anomaly = 64 / 59`; **`fund_incalculable_reason` (Tier-2 / Tier-1):** `sec_xbrl_shares_scale_anomaly = 156 / 59`, `zero_or_neg_revenue = 60 / 18`, `negative_da = 16 / 3`, `sec_lt_debt_exceeds_liabilities = 16 / 2`, `sec_st_debt_exceeds_current_liabilities = 28 / 0`.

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
| `S00_very_complete` | `27 / 4,211` | `0.8111` | **`overconfident`** (`46.9% / 87.5% / 92.8%`) | `calibrated` (`94.0%`) | `0.0000 / 0.0003` | `+0.0769` / `+0.0142` |
| `S02` (TW `2000_2009`) | `34 / 5,561` | `0.9661` | `calibrated` (`50.3% / 89.9% / 95.2%`) | `underconfident` (`96.2%`) | `0.0002 / 0.0002` | `+0.0531` / `+0.0236` |
| `S03` (TW `2010_on`) | `32 / 1,778` | `1.0770` | `underconfident` (`54.0% / 93.5% / 96.7%`) | `underconfident` (`97.5%`) | `0.0000 / 0.0002` | `+0.0450` / `+0.0148` |
| `S04` (TW `pre_2000`) | `34 / 5,953` | `0.9935` | `underconfident` (`55.2% / 91.8% / 96.3%`) | `overconfident` (`93.3%`) | `0.0005 / 0.0001` | `+0.0605` / `+0.0189` |
| `S05` (TW delisted) | `37 / 2,451` | `0.7606` | **`overconfident`** (`42.7% / 85.2% / 92.3%`) | `calibrated` (`93.6%`) | `0.0000 / 0.0003` | `+0.0404` / `+0.0004` |

- **`G1-23` Adaptive Grid-Bayes (adaptive HalfNormal prior scale `5 * max(median(s_h), tau_hat_DL)`; `G1-23` coverage bar `>= 0.88`) `90%` Predictive Interval (`PI`) Leave-One-Out (`LOO`) Transfer (`5/5` Strata Inside `90%` `PI` Across All `4` Benchmarks; each held-out stratum's observed gain is tested against the hierarchical posterior predictive distribution fitted on the remaining `4` strata):**
  - *(Diagnostic-only implementation caveat: in `stages/stage5_analyze_gaps.py` `L1242–1243` and `L1611–1612`, the `LOSO` predictor-gain and `§5.1.1`/`§5.3.1` ad-hoc `folds 1–3 -> 4–5` stress-test blocks re-estimate Student-$t$ `m_df` per candidate fit rather than passing `fixed_m_df=mb["m_df"]`, whereas production `stage3_evaluate.py` `L555` and all `Suites 6–10` strictly enforce `G1-10` `fixed_m_df`.)*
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

- **Ad-Hoc Open-`Q1_18` Stress Test (`folds 1–3` [`101` cos, `13,064` rows] -> `folds 4–5` [`67` cos, `7,285` rows], Option `2A`; see `§4.4` `fixed_m_df` diagnostic-only note):**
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
- **Selective Macro Smoothing Rules (`D4a-macro`, `Suite 9A` & `Suite 9C`):** Evaluate bounded transforms (`robust_softsign`, `robust_softsign_c3`, `robust_arctan`, `yeo_johnson_softsign`) fitted strictly on training-fold `W5_2004` macro z-scores vs unsmoothed `unsmoothed_w5_z` under **`heteroscedastic` (`het`)** and `homoscedastic` (`homo`) scales, screening **1 macro column / 1 family at a time** (locked student directive 2026-12-17) across `tier1`, `h1`, and `h12`:
  1. `macro_selective_tri_evidence` (`tri`): `_passes_tri` (`stage5_selective_smoothing_and_h2_confidence_diagnostics.py:1417–1435`) requires under `het`: (i) `mean_dec3_het(T) > mean_dec3_het(un)` AND `pos_outside_50pct_views >= 2` views clearing **`+0.6745 * SE_eff`** (`Z_50PCT_TWO_SIDED`) in `TB`, (ii) `d_mmae <= +0.02` AND `d_wmae <= +0.02` (pp), and (iii) `d_cal <= +0.005`. `Suite 9A` flags `tri_s` (`4/19` conf passing under `rob_soft`) and `tri_b` (`6/19` conf passing under best bounded smoother), and `Suite 9B`'s `tri` applied `robust_softsign` to the `6`-col union `tri_s or tri_b` (including `bis_credit_gap_adj_a` and `home_credit_spread` even though they passed `tri_b` under `yj_soft`/`rob_atan` — reinforcing why `Suite 9C` + locked `Option M-A` superseded `tri`).
  2. `macro_rule_nested_inner_g119` (`nested`, zero outer peeking): inside each outer `TB` fold, select `smoothed` vs `unsmoothed` on the inner purged training folds using `G1-19` `50%`-SE parsimony plus inner guard `mae_so <= mae_un + 0.0002`.
  3. `macro_rule_unsupervised_tail_gate` (`tail`, zero-`Y` rule): smooth inside training fold iff `excess_kurtosis(z_tr) > 3.0` or `max |z_tr| > 4.5`.
  4. Blanket baselines (`macro_none`, `macro_all_softsign`, `macro_all_c3_softsign`).
  5. **`Option M-A` (Locked `D4a-macro` & `NL-Macro`, `Entries 264, 272–273`):** Apply `robust_softsign` strictly to the `4` `Suite 9C`-verified non-coupled targets (`epu_global_index`, `home_m2_12m_pct`, `bis_credit_priv_gdp_adj_a`, `us_treasury_deficit_outlay_pct`), keeping coupled yield-curve pairs (`home_yield_curve_stage4`, `long_rates_yield_curve`) and unproven/harmed series unsmoothed.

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

- **Comparability Guard (`W7–W9`) & `1980-01` (`W2`) Check:** On `imf_gov_debt_gdp` (`US 2001-01`) and `home_cb_balance_sheet_12m_pct` (`US 2003-12`), `W7–W9` return `cv_mode = company_split_only_tb_purged_empty` (`tb = None`) and drop early-fold test rows lacking `>= 12` trailing months; on true `CS`-only (`cs3`), `W0/W1/W2` achieves `+0.00854` on `home_cb_balance_sheet_12m_pct` alongside `TB = +0.01267`, vs `W9` `+0.00851`. On `1980-01` (`W2`), `11/13` shared `TW+US` series already begin `>= 1980-01`, so `W2` leaves `imf_gov_debt_gdp` / `imf_current_account_gdp` / `gpr` / `cb_bs` identical to `W0`/`W1` while trimming pre-1980 `home_10y_yield` (`US 1953-04`); however `W5_2004` reduces `6m` `r2l` further to `-0.037` (`max|r| = 0.221`) and wins `G1-19 TB` on `home_10y_yield` (`t1..h12`) and `6m` (`h1/h12`).

**Table 5.1C — Legacy `Suite 8A-1` & `8A-3` Under `W5_2004` (`homo` Scan + `6`-Macro Out-of-Regime Extrapolation)**

- *`Suite 8A-1` (`homo`, `19` confirmatory macros, `G1-19` `TB`):* `11/19` macros beat `un` on `>= 1` view (`bis_credit_priv_gdp_adj_a` `+0.03381`, `home_credit_spread` `+0.01344`, `imf_gov_debt_gdp` `+0.00329`, `home_m2_12m_pct` `+0.00312`, `epu_global_index` `+0.00258`, `home_10y_yield` `+0.00149`, `imf_cpi_annual_pct` `+0.00130`, `bis_credit_gap_adj_a` `+0.00060`), while `8/19` keep `un` across all `3` views (including `kf_home_mkt_rf` `+0.01380`, `home_cb_balance_sheet_12m_pct` `+0.00234`, `gpr_home_country_index` `-0.00258`).
- *`Suite 8A-3` Out-of-Regime Extrapolation (`6`-macro Ridge, `2004–2007 <-> 2010–2018`, `n_tr = 4,294 <-> n_te = 12,676` on `h1`):* `macro_none` produces `max_abs_x_te = 57.69` (`2004–2007 -> 2010–2018`) and `12.27` (reverse), causing linear extrapolation collapse (`h1`: `-0.28586` fwd / `-0.47176` rev; `h12`: `-0.18358` / `-0.03896`); `macro_heavy_only_softsign` still hits `57.69` (`-0.29422` / `-0.51789` on `h1`). By contrast, `macro_all_softsign` caps `max|x| <= 2.92` (`-0.00635` fwd / `+0.00288` rev on `h1`; `-0.02969` / `+0.00501` on `h12`), and `macro_all_c3_softsign` caps `max|x| <= 5.12` (`-0.02293` / `-0.04875` `h1`; `-0.03738` / `+0.02486` `h12`).

**Table 5.1D — `Suite 9A` Locked `1`-Family Orthogonal Selective Macro Smoothing Benchmark (All `25` Macro Columns, `Q1_18`, `het` Scale)**

*(Evaluated via `core/stage5_selective_smoothing_and_h2_confidence_diagnostics.py` [`--max-workers 5`, exit `0`] strictly 1 column / 1 family at a time under locked `W5_2004 + het`. `tri_s` / `tri_b` = passes `_passes_tri` under `rob_soft` / best bounded smoother; `d` = paired `3`-view `Delta_ipw` vs `un`; `z` / `P` = `Delta / SE_eff` & `Phi(z)`; `tb` = `TB` fold wins `/ 5`; `out50` = views `/ 3` clearing `+0.6745 * SE_eff`; `dM, dW, dC` = `rob_soft - un` change in `mMAE (pp)`, `wMAE (pp)`, and `calErr95` [`<= +0.02/+0.005` gate]; `Ext` = worst `het` extrapolation gain `un -> rob_soft` across `2004–2007 <-> 2010–2018` [`N/A` when short-span/single-window]; `Nest` = zero-peeking outer-fold `nested_inner_g119` folds smoothed `/ 15` and `Delta / z`. Note `Suite 9A:1182–1185` `lag1_w_gap == 0.0` falsy-zero bug maps `~0.08%` zero-width rows to `NaN` in the extrapolation helper only.)*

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

**Table 5.1F — `Suite 9C` Coupled-Pair Smoothing Reconciliation Audit (`5` Multi-Column Economy Families, `Q1_18`, `W5_2004 + het`, `robust_softsign`)**

*(Executed via `core/stage5_selective_smoothing_and_h2_confidence_diagnostics.py --pair-audit-only` [`stage5_coupled_pair_smoothing_audit.json`, `0` HTTP, `locked_test_rows_read = 0`, `post_2018_value_rows_stored = 0`]. Tests all `4` states inside each `2`-column family simultaneously to verify the student rule: keep coupled pairs out of partial smoothing and smooth only with empirical gain and zero adverse coupled-pair degradation.)*

| `2`-Column Family (`common_3v_cos`, `D1`) | Config (`robust_softsign`) | `dec3_het` | `tb3_het` | `Delta` vs `both_unsmoothed` (`z`, `P`, `tb`) | `mMAE` / `wMAE` / `calErr95` | `Suite 9C` Reconciliation Verdict |
|---|---|---|---|---|---|---|
| **`uncertainty_epu_gpr_stage4`** (`157`, `conf`) | `both_unsmoothed` | `-0.00171` | `-0.00171` | `ref` | `15.6266 / 9.6943 / 0.00759` | Baseline |
| *(Uncoupled indices)* | **`only_epu_global_index`** *(Target)* | **`+0.00126`** | **`+0.00126`** | **`+0.00203`** (`+1.67, 95.3%, 4/5`) | **`15.5993 / 9.6560 / 0.00713`** | **VERIFIED WIN:** dominates all `3` rivals; `95.3%` confidence |
| | `both_smoothed` | `-0.00118` | `-0.00041` | `+0.00172` (`+1.24, 89.3%, 5/5`) | `15.5768 / 9.6881 / 0.00802` | `gpr` (`only -0.00553`) degrades `dec3` & `cal` vs `only_epu` |
| **`private_household_credit`** (`28`, `conf`) | `both_unsmoothed` | `-0.03061` | `-0.03061` | `ref` | `16.2258 / 10.8602 / 0.02321` | Baseline (`both_unsm` weakest) |
| *(US/non-TW BIS pair)* | **`only_bis_credit_priv_gdp_adj_a`** *(Target)* | `-0.01374` | `-0.01374` | `+0.01835` (`+0.74, 77.1%, 2/5`) | `16.2300 / 10.7104 / 0.01593` | **VERIFIED CLEAN:** huge `dec3`, `wMAE`, `cal` lift (`mMAE +0.0042`) |
| | `only_bis_credit_gap_adj_a` / `both_smoothed` | `-0.03548` / **`-0.01245`** | `-0.03548` / `-0.01245` | `-0.00421` (`34.6%`) / `+0.02027` (`82.0%`) | `16.2346 / 10.6674 / 0.01487` (`both`) | `gap` alone hurts; `both` slightly nudges `mMAE +0.0088` |
| **`home_yield_curve_stage4`** (`157`, `conf`) | `both_unsmoothed` *(Target)* | `-0.00210` | `-0.00141` | `ref` | `16.2516 / 9.7632 / 0.00533` | **KEEP BOTH UNSMOOTHED:** algebraic curve coupling (`D2`) |
| *(Coupled curve `D2`)* | `only_home_10y` / `only_curve` / `both` | `-0.00125` / `-0.00129` / `-0.00019` | `-0.00125` / `-0.00029` / `+0.00073` | `P=53.1% / 85.0% / 68.6%` | `wMAE +0.021..+0.041 pp` worse | Joint `Panel_A` `Suite 9B` drops `-0.00473 -> -0.01052` under `only_10y` |
| **`credit_spreads_stage4`** (`156`, `conf`) | `both_unsmoothed` | `-0.01243` | `-0.01243` | `ref` | `15.6321 / 9.9301 / 0.00800` | Baseline (note: `Strict tri_s=T` dropped `home_credit_spread`) |
| *(Separate spreads)* | `only_home_credit_spread` | **`-0.00492`** | **`-0.00374`** | **`+0.01113`** (`+0.78, 78.3%, 2/5`) | `15.6335 / 9.8379 / 0.00670` | Beats `both_unsm` & `both` (`-0.00827`); optional add-back (`P=78.3%`) |
| **`long_rates_yield_curve`** (`26`, `expl`) | **`only_us_yield_curve_10y_3m`** *(Best)* | **`+0.00212`** | **`+0.00325`** | **`+0.00039`** (`+0.69, 75.5%, 4/5`) | **`16.3271`** / `10.4407` / **`0.01000`** | Cleanest `dec3/tb3/mMAE/cal` (`wMAE +0.0058 pp`) |
| *(Coupled US `10y` & `10y-3m`)* | `both_unsmoothed` | `+0.00142` | `+0.00231` | `ref` | `16.3371 /` **`10.4348`** `/ 0.01046` | Preserves coupled curve identity cleanly |
| | **`both_smoothed`** *(Old `Strict tri_s=T`)* | **`+0.00111`** | **`+0.00178`** | **`-0.00147`** (**`-0.86, 19.4%, 1/5`**) | `16.3263 /` **`10.4662`** `/ 0.01030` | **RECONCILIATION CONFLICT:** `both_smoothed` **WORSENS** vs `both_unsm` (`us_10y_cmt` alone `-0.00159`) |

#### 5.1.5 Current Status & Decision Link

- **Locked (`D3`, `D3-Window`, Orthogonal `1`-Family `h >= 36` Screening, `D4a-macro & NL-Macro = Option M-A + 1-family Option D1` [`Path NL-M1`]):** `D3` (pure within-economy z-scoring without `is_TW` or country-suffixed columns, Entry `252`), `D3-Window = W5_2004_tw_us_overlap` (`2004-01..cutoff`, Entry `257`), orthogonal `1`-family `h >= 36` macro screening (Entry `260`), **`D4a-macro = Option M-A`** (`Entry 264`, `4` cols), and **`NL-Macro = Option M-A + 1-family Option D1`** (`Entries 272–273`, `Path NL-M1`) are formally locked across both linear and nonlinear Stage 5 setups. Under the student's unconditional normative anti-jurisdiction rule (`Entries 45, 49, 252, 272–273`), `is_TW` and any feature encouraging jurisdiction-specific price estimation are rejected even if empirically predictive at high confidence, with **no** test run for explicit `is_TW` benefit in nonlinear models. Across tested macro-policy rivals (`Suites 8C, 9A–9C, 10B-2, 10C`), `Option M-A + 1-family Option D1` dominates `macro_all_softsign` (which fails `Suite 9B` `Panel_A_ext` linear `tb_r2l <= 0` at `+0.100..+0.109`, lifts `Suite 10C` `Panel_A` `LogReg CS ROC-AUC` `0.785 -> 0.875` / `CS_BSS +0.169 -> +0.464` / `TB 0.466 -> 0.629` without fixing `HGB` `0.996`, hurts `6` confirmatory + `2` exploratory series in `Suite 9A`, breaks coupled yield curves in `Suite 9C`, and adds zero `HGB`/`Spline` CV gain), `macro_all_c3_softsign` (smooths `21` unproven columns and scores worse on `ridge`/`spline`), `macro_none` (forfeits proven gains on `epu`, `home_m2`, `us_treasury_deficit`, and `Suite 10B-2` `MLP`/`ridge`), and stacked multi-macro screening (`h >= 36` rank collapse + `Suite 10C` `0.987–0.998` `HGB`/`MLP` `CS ROC-AUC`), while keeping Stage 5 `1`-family linear screening blinded (`LogReg 0.314–0.583`). **Accepted Extrapolation & `D7` Nonlinear Audit Guardrails (`Suites 10B-3, 10C`):** Leaving `EXTRAP_ONLY` series unsmoothed preserves in-regime `Q1_18` fit while accepting `Suite 10B-3` fixed-weight parametric extrapolation risk on post-`2018` shocks (addressable at model/training level in `D7`); and before deploying any future nonlinear model under `D7` combining country-specific macros (`imf_*`/`home_credit_spread`, `Suite 10C` `HGB CS_AUC = 0.924–0.973`) or stacked macros (`0.987–0.998`), agents MUST audit out-of-fold `is_TW` `ROC-AUC`/`BSS` and prefer firm-level + global macros (`ecb_ciss_monthly`/`epu_global_index`, `0.319–0.404`) or anti-fingerprinting constraints if the learner acts as a jurisdiction proxy.
- **Locked Macro Smoother Target Set (`D4a-macro & NL-Macro = Option M-A`, `Entries 264, 272–273` — `4` cols):** `Suite 9C` reconciled the student's no-adverse-effect + coupled-pair rule cleanly across **all `3` confirmatory targets (`epu_global_index` `P=95.3%`, `home_m2_12m_pct` `P=94.7%`, `bis_credit_priv_gdp_adj_a` `d=+0.01835`, `P=77.1%` / `Suite 9A P=83.8%`, `wMAE -0.1498`, `cal 0.02321 -> 0.01593`, slight `mMAE +0.0042 pp`)**, keeping coupled **`home_yield_curve_stage4`** unsmoothed, and exploratory **`us_treasury_deficit_outlay_pct` (`P=100.0%`)**, while proving **`both_smoothed` on exploratory `long_rates_yield_curve` violates the rule (`d = -0.00147`, `1/5 TB`, `wMAE +0.0314 pp`)**. **`Option M-A` (`4` cols)** locks `robust_softsign` strictly on `epu_global_index`, `home_m2_12m_pct`, `bis_credit_priv_gdp_adj_a`, and `us_treasury_deficit_outlay_pct`, leaves **both** coupled yield-curve pairs (`home_yield_curve_stage4` & `long_rates_yield_curve`) plus optional uncoupled `home_credit_spread` and all unproven/harmed series unsmoothed, and `Suite 10` (`§6.4`) confirmed keeping static `Option M-A` + `1`-family `Option D1` (`Path NL-M1`).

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
- **`linear_isolated_neg_ey_branch` (`pw_lin_iso`, `cost=+1` over `pw`):** expands `[ep, np, ne, z(ep^2), z(ep * bm)]` on the symmetric `TW + US` positive branch while constraining `ne` strictly linear (omitting `ne^2`).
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

*(Methodological Disclosure on `Table 5.2A` `TB r2l/r2q` & `Panel_A_ext`: (a) In `Suites 8B, 9B, 10A-1`, `r2l`/`r2q` across `5` `TB` folds summed the `4` valid multi-exchange folds [`Fold 0` is `US`-only pre-`2004`] and divided by `len(leak_list) = 5`, scaling printed `TB` `r2l`/`r2q` values by `4/5` [`0.800` instead of `1.000` for `is_tw_only_incentive`]; sign `<= 0` vs `> 0` is invariant, so `_is_safe` verdicts did not flip. (b) `compute_exchange_leakage_probes` [`stage5_cross_hazard_interaction_diagnostics.py:286`] skips quadratic expansion when `p > 16` or `p == 1`, copying `r2_quad = r2_lin` silently on `Panel_A_ext` `pw_lin_iso` [`p = 17`] and `pw_quad` [`p = 18`]; `Suite 10C` independently probed `Panel_A_ext` nonlinearly without a `p <= 16` cap [`0.991–0.998` `CS_AUC`], leaving locked decisions unchanged.)*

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
- Across all safe linear slices (`Suite 8–9B`), `piecewise_centered` (`pw` or `pw_lin_iso`) beats `symmetric_censored` (`sc`) at **`P = 97.5%–99.7%`** (`z = +1.96..+2.70`, `5/5` TB wins), whereas **`pw` vs `pw_lin_iso` is a genuine statistical tie (`P = 55%–82%`)**. Specifically, **audit correction (`Entry 267`):** in `Suite 9B` (`W5_2004 + robust_softsign + het`, `macro_none`), **`pw_lin_iso`** (`cost = 6`, `-0.004725` on `Panel_A`, `M1/M2/M3_best/M4_minimax`) held the narrow point-score lead over **`pw`** (`cost = 5`, `-0.007469`, `M2/M3_g1_19` & `M4_75/90/95`).
- **`Suite 10` (`§6.4`) sharpens the exact choice:** on **`Standalone_Val`** (`book_to_market + trailing_12m_div_yield + H2(earnings_yield)`, zero macro columns, `n = 138`), **`pw` cleanly wins `M1–M4`** (`+0.01110` vs `pw_lin_iso +0.01000`, `P = 70.6%`; `pw - sc = +0.01002, P = 98.97%`), whereas inside **`Option M-A` stacked macro panels**, `pw_lin_iso` retains a narrow point lead (`Panel_A_OptionMA -0.00333` vs `-0.00470`, `P = 79.0%`; `Panel_A_ext_OptionMA -0.00925` vs `-0.00989`, `P = 62.2%`). For **nonlinear models** (`Suite 10A-2`), `pw_lin_iso`'s additive linear-skip guardrail (`f_nl(X_sym) + beta_ne * ne`) beats `sc` across `HGB`/`MLP`/`Spline` (`P = 93.1%–99.1%`), edges unconstrained `pw` on `Standalone_Val` (`3/3` learners), and curbs unconstrained `pw_3col` nonlinear tree `is_TW` classification leakage (`0.7788 CS ROC-AUC` vs `sc 0.5581`, `Suite 10C`). `pw_quad` remains **rejected** (`cs_r2l` `4×` higher, `tb_r2l > 0`, `h12` overfit).

#### 5.2.5 Current Status & Decision Link

- **LOCKED (`D4b = Option H2-H` & `NL-H2 = pw_lin_iso` linear-skip, Student `Entries 268–269`, `2026-12-18`, standardized from prior `Hybrid D4b-H` wording):** Following confirmation that `H2` mitigates Hazard #2 (`TW` `earnings_yield` `MNAR` left-truncation — `593` negative US rows vs. `0` negative TW rows in `Q1_18 h=1` because `TWSE BWIBBU_d` omits `P/E` when `EPS <= 0` — while blocking quadratic/nonlinear `ne` exchange-identity leakage), **`Option H2-H`** is formally locked across three regimes: (1) **`pw`** (`[ep, np, ne]`, `cost = 5`) for **`1`-family orthogonal Stage 5 linear screening (`Option D1`)** (`M1–M4` winner on `Standalone_Val`: `+0.01110` vs. `pw_lin_iso +0.01000`, `P = 70.6%`; `pw - sc = +0.01002, P = 98.97%, 5/5 TB`); (2) **`pw_lin_iso` linear expansion** (`[ep, np, ne, z(ep^2), z(ep*bm)]`, `cost = 6`) for **stacked multi-macro / multi-family linear models** (`Panel_A_OptionMA -0.00333` vs. `-0.00470`, `P = 79.0%`; `Panel_A_ext_OptionMA -0.00925` vs. `-0.00989`, `P = 62.2%`; `Suite 8B h12 +0.01767` vs. `+0.01364`), retaining matched **`pw` (`3`-col)** as a labeled diagnostic baseline when isolating pure macro-interaction gains so the `+2` positive-branch polynomial terms are not conflated with macro interactions; and (3) **`NL-H2 = pw_lin_iso` additive linear-skip guardrail** ($\hat{y} = f_{\text{nl}}(X_{\text{sym}}) + \hat{\beta}_{ne}\cdot ne$, where $f_{\text{nl}}$ sees strictly symmetric $X_{\text{sym}}$ and $ne$ enters only via ridge linear skip $\lambda = 10$) across all nonlinear model variants (`Spline`, `HGB`, `MLP` — curbing `pw_3col` `HGB` `is_TW` `CS` `ROC-AUC` leakage from `0.779 -> 0.558`, beating `sc` at `P = 93.1%–99.1%`, and winning `3/3` nonlinear `Standalone_Val` point estimates). **`pw_quad`** (`ne^2` `4×` higher `cs_r2l`, `tb_r2l > 0`, `h12` overfit) and **`pw_orth`** (within-`TW` `cond = 1e12` singularity) remain permanently rejected.

---

### 5.3 Hazard #3 (`H3`) — Authentic Heavy-Tail Ratio Outliers Destabilizing Unbounded Linear Fits

#### 5.3.1 Diagnostic Evidence

- **Authentic extreme counts & `G1-24` `p01`/`p50`/`p99` quantiles in `Q1_18 h=1` (verified real GAAP/crash/special-dividend events, NOT pipeline errors):** `us_div_yield > 0.5 = 26` (`tw_div_yield > 0.5 = 0`; driven by 2008–2009 crash prices over trailing 12m cash dividends + 1 special dividend), `book_to_market > 10 = 22`, `operating_margin < -5 = 53` (`n = 1,711`: `p01 = -16.42, p50 = 0.077, p99 = 0.525`), `roe |x| > 5 = 10` (`n = 2,040`: `p01 = -2.357, p50 = 0.055, p99 = 2.028`, driven by tiny positive book equity), `gross_profitability > 2 = 61` (`n = 1,392`: `p01 = -0.014, p50 = 0.330, p99 = 8.251`, asset-light franchise/service firms), `asset_turnover < 0 = 15`. *(Per `G1-24`, single-row ratio `min`/`max` extremes and industry codes are omitted.)*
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
- **LOCKED (`D4a-ratio & NL-H3 = robust_softsign`, Student Entries `262 & 270–271`, `2026-12-18`):** **`robust_softsign`** (`cost = 1`, closed-form, parameter-free, `0` boundary ties, lowest `max_lev` in `Suite 7A`) is formally locked for **both** `Q1_18 <= 2018-12` linear Stage 5 screening and all nonlinear learners (`Spline`, `HGB`, `MLP`), overriding noisy plain `M1` `argmax` flips (`yeo_johnson_softsign` / `robust_arctan` sit within `< 95%` confidence noise: `|z| <= 1.13`, `p_two = 25.7%–77.2%` in `Suite 9B`; in `Suite 10B-1`, `raw_z` catastrophically collapses `ridge_linear`, `spline_ridge`, `mlp`, AND the `pw_lin_iso` additive linear-skip `+ beta_ne * ne` attached to `hgb` on `Panel_A_OptionMA` [`-3.2211, wMAE = 9.88e7`], whereas pure tree splits [`hgb` on `Panel_B` with no linear skip] are monotone-invariant [`hgb__raw_z = -0.04841, wMAE = 8.8422` vs `hgb__robust_softsign = -0.04812, wMAE = 8.8424`], noting also `ridge`/`spline` scored unclipped `exp(pred_z)` while `hgb`/`mlp` clipped `pred_z` to `[-20, 20]`). Every rival bounded-smoother lead over `robust_softsign` stays strictly `< 95%` (highest `hgb` `yj_soft - rob_soft`: `delta = +0.00097`, `se_eff = se_time_block = 0.001317`, `z = +0.74`, one-sided `76.93%`, `p_two = 46.13%`), while `robust_softsign` beats `yeo_johnson_softsign` on `spline_ridge` purged `TB` CV at `97.97%` one-sided (`delta_ipw = +0.001488`, `se_eff = se_company = 0.000727`, `z = +2.0466`, `p_two = 4.07%`, `5/5 TB` folds; `CS` edges toward `yj_soft`, leaving `dec3` `-0.00658` vs. `-0.00651`) and beats `robust_softsign_c3` on `hgb` at `99.25%`/`99.39%` (`p_two = 1.51%/1.21%`). *(Because `d02_preregistration_v2.json` is not yet created, paired-confidence caveats [`§8.1` item `5`] are documented transparently in case the student elects to revisit after review; `NL-Macro = Option M-A + 1-family Option D1` [`Path NL-M1`] is formally LOCKED in `§8.1` item `6` [`Entries 272–273`], leaving only `D7` in `§8.2`.)*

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

- **LOCKED (`D4c = het`, Student Entry `262`, 2026-12-18):** Zero-`is_TW` `het` continuous residual scale (`§5.5.3`) is formally locked (`P = 97.9%–99.99%` across `Panel A`, `Panel A_ext`, and `Panel B`), ready for `d02_preregistration_v2.json`. *(`Suite 10A-2` & `10B-1`, `§6.4`, confirm `het` also strongly beats `homo` across nonlinear `Spline`/`HGB`/`MLP` heads at `P = 95.7%–100.0%` on `Panel_A_OptionMA`, `Standalone_Val`, and `Panel_B` except `MLP Panel_B` `n = 16` small-sample overfit.)*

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
3. **`Suite 8A-2` (`32`-Combo `W5_2004 + pair1_10y_curve` Top Scores):** Under unsmoothed `macro_none`, `pw + yj_soft` topped `dec3` at `+0.00943` (`tier1 +0.00831`, `h1 homo +0.01506` / combined `het_gain_vs_empty_homo +0.03309`, `h12 +0.00492` / combined `het_gain_vs_empty_homo +0.01364` — whereas `§6.2` `Tables 6.2A–C` report pure feature gain above the `het` baseline `het_feature_gain_vs_empty_het`), while `macro_all_softsign + pw + yj_soft` scored lower in-regime (`dec3 = +0.00737`) and `rob_soft` won `tier1` (`macro_none`) and multi-policy `h1` via `G1-19` parsimony.

### 6.2 Full In-Context Interaction Matrix & `4`-Method (`M1–M4`) Selection Confidence Audit (`Suite 9B`)

Executed via `core/stage5_selective_smoothing_and_h2_confidence_diagnostics.py` (`--max-workers 5`, exit `0`) across **`3` Panels × `5` Macro Policies × `4` `H2` Methods (`us_cont` on `Panel B`) × `5` `H3` Smoothers** (`100` combinations on `Panel_A`, `100` on `Panel_A_ext`, `25` on `Panel_B`), scored over **`3` common views (`tier1, h1, h12`)** with exact paired **`SE_eff = max(SE_company, SE_time_block)`** and `Phi(z)` confidence:

- **Critical Safety & Selection-Audit Disclosures (`_is_safe`, `M1–M4`, & Leakage Probes):**
  1. *`_is_safe` vs `pw_quad`:* `run_4method_selection_audit` filters candidates through `_is_safe(r): tb_r2l <= 0.0 and max_cond_within_tw < 1e6` (`Suite 10A-1` additionally excludes `pw_quad` explicitly). On **`Panel_A`**, `all_soft__pw_quad__yj_soft` (`tb_r2l = -0.054`) and `all_c3__pw_quad__yj_soft` (`tb_r2l = -0.023`) barely slip past `tb_r2l <= 0`, **even though their `CS` linear `is_TW` leakage jumps `4×` (`cs_r2l = +0.300..+0.320` vs `+0.054..+0.079` for `pw` / `pw_lin_iso`, `cs_r2q = +0.623..+0.661`)**, `none__pw_quad__yj_soft` (`+0.018`) & `tri__pw_quad__yj_soft` (`+0.002`) directly violate `tb_r2l <= 0`, and `pw_quad` overfits `h12` (`-0.0177..-0.0238`). Notice **`M4` at `90%` and `95%` confidence automatically eliminates `pw_quad` on `Panel_A` (`none__pw__rob_soft`)**! Accordingly, `pw_quad` is rejected regardless of raw `M1/M3` flags.
  2. *`M1` vs `M2`/`M3`/`vs #1` & `M4` greedy ladder quirks (`§0.1`, `stage5_selective_smoothing...:1771–1840`):* `M1` ranks per-view `mean_dec3_het_feature`, whereas `M2`/`M3`/`vs #1` compare **TB-only IPW means** on `common_3v_cos` borrowing `h1`'s `dp` weights (which is why `Table 6.2B` Row `#2` prints `vs #1 d = +0.00054` and Row `#26` `tri__pw_quad__yj_soft` was flagged `M3_strictly_highest` solely on `TB`); the `M4` greedy cost-ladder (`sorted_safe`) is path-dependent (`Panel_A_ext`: `M4_75` stops on `cost=6` `pw` while `M4_95` reaches `cost=7` `pw_lin_iso` with slightly lower `dec3`), applies `cal_err <= cur + 0.01` using unweighted `calErr95`, does not check minimax regret inside the loop, and `C4a`/`C4b` (`4/5` `TB` `r2l` scaling; `p > 16` copying `r2_quad = r2_lin` on `Panel_A_ext` `pw_lin_iso`/`pw_quad`) plus `C9` (Gaussian `Phi(z)` vs $t_4$) apply to `Tables 6.2A–C`. **None** of the student's locked decisions (`§8.1`) depended on `pw_quad` or `Panel_A_ext M4_95`.

**Table 6.2A — `Panel_A` (`n_cos = 135` Common 3-View; `6` Core Macros + `2` Ratios + `H2` `earnings_yield`) Top Clean & Reference Combinations**

*(Overall `Panel_A` `het` Audit: `M1/M2/M3/M4_75` flagged `all_soft__pw_quad__yj_soft` [`cs_r2l = +0.320`, rejected on `ne^2` leakage]; **`M4_90%` & `M4_95%` = `none__pw__rob_soft`**; `M4_minimax` safe ex-`pw_quad` favors `pw_lin_iso`.)*

| Rank (`dec3_het`) & Combo ID (`Macro__H2__H3`) | `c` | `dec3` (`het` / `homo`) | `t1 / h1 / h12` (`dec het`) | `het - homo` (`z`, `P`) | `r2l` (`CS / TB`) | `h1` `mMAE / wMAE` (`m95 TW/US`) | `h12` `mMAE` (`m95 TW/US`, `w95`, `cal12`) | `vs #1` (`d, se, z, P, tb`) |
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

| Rank (`dec3_het`) & Combo ID | `c` | `Safe?` (`tb_r2l`) | `dec3` (`het` / `homo`) | `t1 / h1 / h12` (`dec het`) | `het - homo` (`z`, `P`) | `r2l` (`CS / TB`) | `h1` `m95` (`TW/US`) | `h12` `m95` (`TW/US`, `w95`, `cal12`) | `vs #1` (`d, se, z, P, tb`) |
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

| Rank & Combo (`Macro__us_cont__H3`) | `c` | `dec3` (`het` / `homo`) | `t1 / h1 / h12` (`dec het`) | `het - homo` (`z`, `P`) | `h1` `mMAE / wMAE` (`m95 US`) | `h12` `mMAE` (`m95`, `w95`, `cal12`) | `vs #1` (`d, se, z, P, tb`) |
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
| `h1` (`n=166`, `pos_ctrl = +0.04337`) | `delta_min = 0.004337` | `delta_min = 0.004337` | Equal (`clears_floor_95 = True`) |
| **`h12` (`n=156`, `pos_ctrl = +0.02722`)** | `delta_min = 0.002722` | **`delta_min = 0.003000`** | **`v4` tighter by `+0.000278` (`clears_floor_95 = True`)** |
| **`h36` (`n=143`, `pos_ctrl = +0.01405`)** | `delta_min = 0.001405` | **`delta_min = 0.003000`** | **`v4` tighter by `+0.001595` (`clears_floor_95 = True`)** |
| `h60` (`n=124`, `pos_ctrl = -0.01191`) | `delta_min = 0.004300` (fallback) | `delta_min = 0.004300` (fallback) | `clears_floor_95 = False` (`tb_gain = -0.01416`) |
| Primary **`BH` Rank-`1` Hurdle** (`m=16` single-view / `m=80` pooled) | `0.006250` / `0.001250` | **`0.003125`** / **`0.000625`** | **Achievable at `N_total = 2,200`** (`0.0004543 < 0.000625`; `0` extra copies!) |
| Diagnostic **`BY` Rank-`1` Hurdle** (`m=16` / `m=80`) | `0.001849` / `0.000252` | **`0.000924`** / **`0.000126`** | Single-view `m=16` passes at `2,200`; pooled `m=80` rank-1 `BY` (`1/7944`) requires rank `>= 4` (`0.000503 > 0.0004543`) or `N_total >= 8,000` |

*(No Stage 5 `evaluate-value` verdicts have been computed for any of the `24` candidate families; `N_total` stays `2,200` per `gate1_parameters_v4.json`, with `0` HTTP requests and `0` extra placebo compute unless the student explicitly requests a `BY`-rank-1 increase before `d02_preregistration_v2.json`.)*

### 6.4 `Suite 10`: Exploratory Nonlinear Mitigation, Regime Extrapolation & Jurisdiction-Leakage Audit (`stage5_nonlinear_mitigation_diagnostics.json`)

> **Strict Exploratory Scope (`Q1_18 <= 2018-12` Only) & Inner-Pipeline Notes:** All `96/96` live `Suite 10` jobs (`core/stage5_nonlinear_mitigation_diagnostics.py`, `0` `NaN`/`Inf`) ran exclusively inside internal cross-sectional (`5`-fold company `CS`), purged time-block (`5`-fold `TB`), and internal chronological slices inside open `Q1_18 <= 2018-12` (`locked_test_rows_read = 0`, `post_2018_value_rows_stored = 0`, `d02_v2_preregistration_created = False`, `predictive_model_designed = False`). Per Student `Entry 266`, omitting `>= 2019` COVID/AI shocks preserves strict out-of-sample test seals, while internal `Q1_18` CV splits provide exploratory preprocessing guidance rather than locked-test guarantees. *(Methodological notes: `Suite 10` searches `SUITE10_RIDGE_GRID = (1.0, 10.0, 100.0, 500.0, 2000.0, 10000.0)` vs. `Suite 9B`'s `DEFAULT_RIDGE_GRID = (0.01..2000.0)`, accounting for the `+0.00140` shift between identical-feature `Suite 9B Panel_A (none, pw_lin_iso, rob_soft)` [`-0.00473`] and `Suite 10A-1 Panel_A_OptionMA` [`-0.00333`]; residual `het` scales fit on in-sample training residuals for `ridge_linear`/`spline_ridge` vs. inner-OOF residuals for `hgb`/`mlp`; inner CV tunes `lambda` on Gaussian MSE while outer folds score under Student-$t$; and open `Q1_18` was reused across `Suites 6–10`, confirming why `Q3_18`, `Q1_22`, `Q3_22`, and `Q2`/`Q4` remain sealed.)*

#### Table 6.4A: `Suite 10A-1` — Linear `Option M-A` (`W5_2004 + robust_softsign + het`, `Q1_18`) `H2` Discrimination

| Panel (`n_cos`) | Variant (`cost`) | `dec3` (`CS/TB min`) | `tb3` | `ho3` | `tier1 / h1 / h12` | `wMAE / mMAE` (`pp`) | `calErr95` | `r2l (cs/tb)` | Paired vs `sc` & `pw` / Audit `M1–M4` |
|---|---|---|---|---|---|---|---|---|---|
| `Standalone_Val` (`138`) | **`pw`** (`5`) | **`+0.01110`** | **`+0.01180`** | **`+0.01881`** | `+0.01938 / +0.02124 / -0.00730` | `7.601 / 14.479` | `0.00621` | `-0.0000 / -0.1115` | `pw-sc`: `+0.01002` (`z=+2.32, P=98.97%, 5/5`); **`M1–M4 = pw`** |
| `Standalone_Val` (`138`) | `pw_lin_iso` (`6`) | `+0.01000` | `+0.01092` | `+0.01698` | `+0.01768 / +0.01879 / -0.00646` | `7.662 / 14.413` | `0.00653` | `+0.0232 / -0.0935` | `pw_lin_iso-pw`: `-0.00122` (`z=-0.54, P=29.36%, 3/5`) |
| `Standalone_Val` (`138`) | `sc` (`4`) / `pw_quad` (`7`) | `+0.00073` / `+0.00487` | `+0.00087` / `+0.00894` | `+0.00912` / `+0.01159` | — | `7.789` / `7.746` | `0.00610` / `0.00653` | `+0.2286 / +0.0338` (`pw_quad`) | `pw_quad` fails safety (`tb_r2l > 0`) |
| `Panel_A_OptionMA` (`135`) | **`pw_lin_iso`** (`6`) | **`-0.00333`** | **`-0.00222`** | **`+0.01031`** | `-0.00145 / +0.00274 / -0.01127` | `7.824 / 14.816` | `0.01176` | `+0.0648 / -0.1758` | `pw_lin_iso-pw`: `+0.00213` (`z=+0.81, P=79.00%, 3/5`); **`M1–M4_75/minimax = pw_lin_iso`** |
| `Panel_A_OptionMA` (`135`) | `pw` (`5`) | `-0.00470` | `-0.00470` | `+0.00895` | `-0.00346 / +0.00245 / -0.01309` | `7.833 / 14.861` | `0.01171` | `+0.0537 / -0.1870` | `pw-sc`: `+0.01261` (`z=+1.99, P=97.66%, 3/5`); **`M4_90/95 = pw`** |
| `Panel_A_OptionMA` (`135`) | `sc` (`4`) / `pw_quad` (`7`) | `-0.01802` / `-0.00736` | `-0.01802` / `-0.00175` | `-0.00369` / `+0.00536` | — | `8.048` / `7.893` | `0.01139` / `0.01155` | `+0.2437 / -0.0271` (`pw_quad`) | `pw_lin_iso-sc`: `+0.01474` (`z=+2.32, P=98.98%, 4/5`) |
| `Panel_A_ext_OptionMA` (`135`) | **`pw_lin_iso`** (`6`) | **`-0.00925`** | **`-0.00212`** | **`+0.00486`** | `-0.02034 / +0.00535 / -0.01276` | `7.894 / 14.513` | `0.01387` | `+0.3957 / -0.1251` | `pw_lin_iso-pw`: `+0.00099` (`z=+0.31, P=62.19%, 3/5`); **`M1,M2,M3_best,minimax = pw_lin_iso`** |
| `Panel_A_ext_OptionMA` (`135`) | `pw` (`5`) | `-0.00989` | `-0.00291` | `+0.00386` | `-0.02250 / +0.00556 / -0.01272` | `7.907 / 14.507` | `0.01372` | `+0.3962 / -0.1239` | `pw-sc`: `+0.01010` (`z=+2.02, P=97.85%, 5/5`); **`M3_g1_19, M4_75/90/95 = pw`** |
| `Panel_A_ext_OptionMA` (`135`) | `sc` (`4`) / `pw_quad` (`7`) | `-0.02152` / `-0.01596` | `-0.01413` / `-0.00111` | `-0.00749` / `-0.00123` | `sc`: `-0.04080 / -0.00222 / -0.02156`; `pw_quad`: `-0.02013 / +0.00306 / -0.03080` | `w`: `8.091 / 7.938`; `m`: `14.516 / 14.518` | `0.01366` / `0.01363` | `+0.4767 / -0.0891` (`pw_quad`) | `pw_lin_iso-sc`: `+0.01108` (`z=+2.20, P=98.63%, 5/5`) |

#### Table 6.4B: `Suite 10A-2` — Nonlinear `H2` Guardrail (`linear-skip` `pw_lin_iso` vs Unconstrained `pw` & `sc`)

| Panel (`n_cos`) | Learner + `H2` Form | `dec3` | `tb3` | `ho3` | `wMAE / mMAE` (`pp`) | `calErr95` | `het_vs_homo` (`z, P`) | Contrast (`P`, `tb`) & `h1` Output Leakage (`CS_AUC` `LR/HGB/MLP`) |
|---|---|---|---|---|---|---|---|---|
| `Standalone_Val` (`138`) | `ridge_linear` `pw` / `pw_lin_iso` / `sc` | **`+0.01110`** / `+0.01000` / `+0.00073` | `+0.01180` / `+0.01092` / `+0.00087` | `+0.01881` / `+0.01698` / `+0.00912` | `7.601 / 14.479` (`pw`) | `0.00621` | `z=+6.20..+6.51, P=100%` | `pw_lin_iso-sc`: `P=96.63%`; `pw_lin_iso` leak: `0.741 / 0.779 / 0.618` |
| `Standalone_Val` (`138`) | `spline_ridge` `pw_lin_iso` / `pw_uncon` / `sc` | **`+0.00577`** / `+0.00206` / `+0.00043` | `+0.00921` / `+0.00574` / `+0.00210` | `+0.01332` / `+0.00848` / `+0.00742` | `7.700 / 14.598` | `0.00735` | `z=+5.74..+5.89, P=100%` | `iso-uncon`: `+0.00459` (`P=81.41%, 4/5`); leak: `0.709/0.756/0.724` vs `0.676/0.734/0.701` |
| `Standalone_Val` (`138`) | `hgb` `pw_lin_iso` / `pw_uncon` / `sc` | **`-0.00047`** / `-0.00336` / `-0.00818` | `+0.00028` / `-0.00015` / `-0.00745` | `+0.00918` / `+0.00590` / `+0.00248` | `7.618 / 14.746` | `0.00783` | `z=+6.40..+6.44, P=100%` | `iso-sc`: `+0.00678` (`P=97.48%, 5/5`); `iso-uncon`: `+0.00067` (`P=61.55%`); **leak `0.683/0.684/0.656` < `0.708/0.710/0.708`** |
| `Standalone_Val` (`138`) | `mlp` `pw_lin_iso` / `pw_uncon` / `sc` | **`-0.00376`** / `-0.01023` / `-0.01250` | `-0.00376` / `-0.00515` / `-0.01250` | `+0.00410` / `-0.00141` / `-0.00340` | `7.797 / 14.683` | `0.00704` | `z=+6.73..+7.05, P=100%` | `iso-sc`: `+0.00851` (`P=99.04%, 5/5`); `iso-uncon`: `+0.00110` (`P=63.61%`); `mlp_iso` < `ridge_lin` (`P=1.32%, 1/5`) |
| `Panel_A_OptionMA` (`135`) | `ridge_linear` `pw_lin_iso` / `pw` / `sc` | **`-0.00333`** / `-0.00470` / `-0.01802` | `-0.00222` / `-0.00470` / `-0.01802` | `+0.01031` / `+0.00895` / `-0.00369` | `7.824 / 14.816` | `0.01176` | `z=+2.92..+3.24, P>=99.8%` | `pw_lin_iso` leak: `0.490 / 0.672 / 0.473` (`CS_BSS +0.044`) |
| `Panel_A_OptionMA` (`135`) | `spline_ridge` `pw_lin_iso` / `pw_uncon` / `sc` | **`-0.00658`** / `-0.00805` / `-0.01563` | `-0.00339` / `+0.00637` / `-0.01420` | `+0.00702` / `+0.00487` / `-0.00190` | `7.850 / 14.736` | `0.01340` | `z=+3.10..+3.42, P>=99.9%` | `iso-sc`: `+0.01037` (`P=99.09%, 5/5`); `iso-uncon`: `-0.00984` (`P=10.75%, 0/5`) |
| `Panel_A_OptionMA` (`135`) | `hgb` `pw_lin_iso` / `pw_uncon` / `sc` | **`-0.00611`** / `-0.00629` / `-0.01648` | `-0.00138` / `-0.00178` / `-0.01050` | `+0.00311` / `+0.00263` / `-0.00532` | `7.760 / 14.799` | `0.00515` | `z=+6.11..+6.21, P=100%` | `iso-sc`: `+0.00807` (`P=97.91%, 5/5`); `iso-uncon`: `+0.00012` (`P=51.77%`); **lowest `calErr95 = 0.00515`** |
| `Panel_A_OptionMA` (`135`) | `mlp` `pw_lin_iso` / `pw_uncon` / `sc` | `-0.10384` / `-0.08072` / `-0.11207` | `-0.10384` / `-0.08072` / `-0.11207` | `-0.09018` / `-0.07675` / `-0.09668` | `8.246 / 15.726` (`iso`); `8.178 / 15.696` (`uncon`) | `0.01680` / `0.01265` | `z=+1.48..+2.79, P>=93.1%` | `iso-sc`: `+0.00777` (`P=97.88%`); `iso-uncon`: `-0.02162` (`P=8.69%, 1/5`); **`mlp` severely underperforms `ridge_lin` (`d=-0.10096, P=0.02%`)** |

#### Table 6.4C: `Suite 10B-1 / 10B-2 / 10B-3` — Nonlinear Ratio Smoothers, Macro Smoothing Policies & Regime Extrapolation

| Suite & Slice (`n`) | Key Finding Across `ridge_linear`, `spline_ridge`, `hgb`, & `mlp` |
|---|---|
| **`Suite 10B-1` `Panel_A_OptionMA`** (`135`, ratio smoothers) | **`raw_z` catastrophically collapses `ridge_linear`, `spline_ridge`, `mlp`, AND the `pw_lin_iso` linear-skip attached to `hgb`**: `ridge -3.7579` (`wMAE = 5.89e35`), `hgb -3.2211` (`wMAE = 9.88e7`), `mlp -2.6881` (`wMAE = 9.55e7`), `spline -1.3785` (`wMAE = 9.03e17`); note `ridge`/`spline` scored unclipped `exp(pred_z)` whereas `hgb`/`mlp` clipped `pred_z` to `[-20, 20]`, and `hgb`'s `-3.2211` came purely from the unbounded linear-skip `+ beta_ne * ne` (pure tree splits without linear-skip are monotone-invariant on `Panel_B`). Every bounded smoother restores stability: on `ridge_linear`/`hgb`, `yeo_johnson_softsign` (`-0.00190`/`-0.00437`), `robust_softsign` (`-0.00333`/`-0.00611`), and `robust_arctan` (`-0.00438`/`-0.00638`) tie cleanly within noise (`P = 55%–77%`), while `robust_softsign_c3` significantly hurts `hgb` (`d=-0.00234, z=-2.43, P=0.75%`) and `ridge_linear` (`P=2.74%`), and on `spline_ridge`, `yeo_johnson_softsign` loses significantly to `robust_softsign` (`d=-0.00149, z=-2.05, P=2.03%, 0/5 TB`). `het` adds `z=+1.71..+6.41` (`P=95.7%–100.0%`) across all bounded smoothers. |
| **`Suite 10B-1` `Panel_B`** (`16`, US-only SEC) | `raw_z` explodes `ridge` (`-6.2249`) & `spline` (`-36.7021`), whereas `spline`/`ridge` with bounded smoothers achieve `+0.0247..+0.0301` (`rob_atan` `+0.03007` vs `rob_soft` `+0.02999` on `spline`; `yj_soft +0.02956` on `ridge`; all within noise `P=58%–80%`). Meanwhile, `hgb` without linear skip is monotone-invariant (`raw_z -0.04841, wMAE = 8.8422` vs `rob_soft -0.04812, wMAE = 8.8424`), and `hgb` / `mlp` (`-0.2739..-0.2801`) struggle on `n = 16` (`mlp` `het_vs_homo` `z = -0.11..-0.44` noisy overfit on tiny sample). |
| **`Suite 10B-2` `Panel_A_ext`** (`135`, macro policies) | `hgb` is virtually invariant across all `4` monotone macro transforms (`-0.01233` to `-0.01256`: `macro_option_ma -0.01233`, `macro_none -0.01235`, `macro_all_c3_softsign -0.01255`, `macro_all_softsign -0.01256`, `z=+0.08..+0.65`) because trees split purely on rank order; `spline_ridge` stays tightly clustered (`-0.00198` `macro_none` vs `-0.00258` `macro_option_ma` vs `-0.00325` `macro_all_softsign`, `P=60%–64%`). On `ridge_linear`, `Option M-A` improves over `macro_none` (`d=+0.00741, z=+1.54, P=93.77%`) and `macro_all_softsign` edges higher (`-0.00584`, `P=79.75%` vs `M-A`). On **`mlp`**, macro compression produces large stabilization gains (`macro_option_ma -0.11468` vs `macro_none -0.13322`, `d=+0.01881, z=+2.67, P=99.62%, 5/5 TB`; `macro_all_softsign -0.09186`, `P=75.9%` vs `M-A`). |
| **`Suite 10B-3` Regime Transfers** (`2004–07 <-> 2010–18`) | **Empirical `neg_ey = 0` discovery:** open `Q1_18 2004–2007` has **`0` negative `earnings_yield` rows** (`1,994` `h1` / `1,153` `h12`), so causal `fwd` transfer (`2004–07 -> 2010–18`) runs **`sc`-only**, while `rev` (`2010–18 -> 2004–07`, `499`/`427` `neg_ey`) scores both `sc` and `pw_lin_iso`. Under `fwd`, `macro_option_ma` & `macro_none` leave `max \|X_te\| = 57.69–81.71`, collapsing `fwd` extrapolations (`ridge Panel_A h1/h12 = -1.135/-563.35`, `Panel_A_ext h1/h12 = -0.630/-324.35`, **`mlp` `Panel_A h1/h12 = -1.857/-3.611`, `Panel_A_ext h1/h12 = -1.334/-7.955`**), whereas **`macro_all_softsign` / `macro_all_c3_softsign`** bound **`max \|X_te\| = 2.11–7.54`**, rescuing linear/spline `fwd h1` (`Panel_A ridge = -0.00161/+0.00278`, `Panel_A_ext spline = -0.01031`). Under `rev`, `pw_lin_iso` consistently preserves clean transfer relative to `sc` (`Panel_A h1 ridge +0.06335 vs +0.06236`; `h12 spline +0.04924 vs +0.04583`; `hgb +0.1167..+0.1323` positive `h12` across macro regimes). *(Note `Suite 10B-3:1834–1837` falsy-zero `lag1_w_gap == 0.0 or math.nan` affects `~0.08%` zero-width rows only.)* |

#### Table 6.4D: `Suite 10C` — Nonlinear `is_TW` Classification & Calibration Probes (`LogReg / HGB / MLP` `OOF`)

| Probe Group | Feature Set & Transformation | `CS` `ROC-AUC` (`LR / HGB / MLP`) | `CS` `BSS` (`LR / HGB / MLP`) | `TB` `ROC-AUC` (`LR / HGB / MLP`) | Key Methodological Finding |
|---|---|---|---|---|---|
| `h2_encodings` (`h1`; `h12` similar) | `sc_2col` (`[ep, np]`) | `0.560 / 0.558 / 0.409` | `-0.015 / -0.023 / -0.274` | `0.612 / 0.619 / 0.445` | `HGB` & `LogReg` near chance (`h12` `HGB` `CS/TB = 0.549/0.598`); symmetry suppresses exchange ID |
| `h2_encodings` (`h1`; `h12` similar) | `pw_3col` (`[ep, np, ne]`) | `0.558 / 0.779 / 0.765` | `-0.015 / +0.286 / +0.241` | `0.610 / 0.804 / 0.782` | Nonlinear `HGB`/`MLP` split exact `ne != 0` `US`-only indicator (`h12` `HGB` `0.771/0.805`); **`LogReg` stays at `0.558`** |
| `h2_encodings` (`h1`; `h12` similar) | `pw_quad_with_ratios` | `0.823 / 0.894 / 0.822` | `+0.356 / +0.463 / +0.365` | `0.896 / 0.944 / 0.887` | Confirms why `pw_quad` (`ne^2`) leaks `is_TW` even linearly (`LogReg` `0.823–0.896`; `h12` `HGB` `0.881/0.927`) |
| `single_shared_macros_h1` | `ecb_ciss_monthly` (`rob_soft` / `un`) | `0.335 / 0.404 / 0.367` | `-0.052 / -0.037 / -0.023` | `0.497 / 0.498 / 0.498` | Genuine zero `is_TW` signal for both linear and nonlinear classifiers |
| `single_shared_macros_h1` | `epu_global_index` (`rob_soft` / `un`) | `0.330 / 0.388 / 0.375` | `-0.052 / -0.035 / -0.027` | `0.488 / 0.492 / 0.497` | Genuine zero `is_TW` signal everywhere (`TB` ~`0.49`) |
| `single_shared_macros_h1` | `gpr_home` / `home_10y` / `home_m2` (`rob_soft`) | `0.35–0.36 / 0.68–0.73 / 0.40–0.54` | `LogReg -0.05`, `HGB +0.11..+0.22` | `0.48–0.58 / 0.35–0.63 / 0.49–0.57` | Moderate nonlinear `CS` shape difference; collapses under purged `TB` |
| `single_shared_macros_h1` | `home_cb_bs` / `home_yield_curve` (`rob_soft`) | `0.476 / 0.835 / 0.389` (`cb`); `0.318 / 0.697 / 0.423` (`yc`) | `cb HGB +0.351`; `yc HGB +0.161` | `0.613/0.655/0.533` (`cb`); `0.559/0.560/0.574` (`yc`) | `cb` `un` raises `MLP CS_AUC -> 0.597`; both attenuate cleanly in purged `TB` |
| `single_shared_macros_h1` | `home_credit_spread` (`un` vs `rob_soft`) & `imf_*` (`rob_soft`) | `0.319–0.583` (`LR`) / **`0.924–0.973`** (`HGB`) | `LR -0.06`, **`HGB +0.649..+0.769`** | `TB` `HGB`: `0.894` (`spread`), `0.815` (`ca`), `0.448–0.667` (others) | **`W5` `z`-scoring suppresses marginal `LogReg`, NOT nonlinear tree splits**; on `home_credit_spread`, smoothing cuts `MLP` leakage sharply (`un` `CS_AUC 0.8884, BSS +0.4912` -> `rob_soft` `0.5724, BSS -0.0304`) |
| `stacked_macro_panels_h1` | `Panel_A` (`macro_none = Option M-A`, `macros_only`) | `0.785 / 0.996 / 0.987` | `+0.169 / +0.962 / +0.796` | `0.466 / 0.825 / 0.892` | `Panel_A` contains no `epu`/`home_m2` (`Option M-A = macro_none`); stacking gives `HGB`/`MLP` `>= 0.987` `CS` `is_TW` separation |
| `stacked_macro_panels_h1` | `Panel_A` (`macro_all_softsign`, `macros_only`) | `0.875 / 0.996 / 0.983` | `+0.464 / +0.962 / +0.802` | `0.629 / 0.829 / 0.773` | Global softsign across `Panel_A` macros further lifts `LogReg CS_AUC` (`0.785 -> 0.875`) without changing tree `HGB` separation (`0.996`) |
| `stacked_macro_panels_h1` | `Panel_A_ext` (`Option M-A` `macros_only` / `+pw`) | `0.993 / 0.998 / 0.997` | `+0.906 / +0.977 / +0.953` | `0.975 / 0.892 / 0.974` (`+pw`: `0.981 / 0.892 / 0.992`) | Confirms Stage 5 must keep **1-family-at-a-time (`Option D1`)** screening for Stage 5 hypothesis tests and address stacked macro exchange-fingerprint risk before nonlinear multi-macro deployment |

---

## 7. Plan Section 8: Complete Candidate-Family (`23` Stage-4-Close -> `24` Post-`H6-Split`) + `3`-Control Readiness Register

*(Columns `#` through `VIF>=10?` preserve the Stage-4-close `23`-family counts verbatim from `Replication snapshots/stage5_exploration_and_set_aside_register.tsv`. Under locked **`D1` Option A + `H6-Split` + `D2 pair1_10y_curve` + `D3` + `D4a–D4c` (`Entries 252–273`)** (`build_canonical_24_family_specs()` in `core/stage5_locked_mitigation_and_macro_diagnostics.py`), row `#17` **`oecd_ecb_stress_stage4`** splits into **`ecb_ciss_stress_stage4`** [`n = 168`, `Q3_18/Q1_22/Q3_22 = 177/184/173`, `confirmatory_m_primary`] + **`oecd_cli_stage4`** [`n = 28`, `exploratory_n_lt_30`] and `#14` **`home_yield_curve_stage4`** uses `(home_10y_yield, home_yield_curve)` [`home_short_rate` sensitivity-only], giving **`24` families = `16` confirmatory (`n >= 30`) + `8` exploratory (`n < 30`) + `3` controls** (`all 24 families = pending_student_d02_v2_preregistration`); the final column states current **Locked Stage 5 Readiness Notes**.)*

| `#` | `family_id` | Origin | Level | `Q1_18` Cos (`>=30?`) | `Q3_18` / `Q1_22` / `Q3_22` Cos | `Heavy Tail?` | `VIF>=10?` | Locked Stage 5 Readiness Note |
|---|---|---|---|---|---|---|---|---|
| 1 | `policy_short_rates` | `stage3_registry` | `economy` | `30` (`yes`) | `31 / 31 / 30` | `no` | `no` | `ready_n_ge_30`; `level_and_12m_change_plus_time_block_se` |
| 2 | `long_rates_yield_curve` | `stage3_registry` | `economy` | `27` (`no`) | `27 / 27 / 26` | `no` | `no` | `Q1_18 n=27<30` (`US`-only); kept unsmoothed (`Option M-A`, coupled `Suite 9C`) |
| 3 | `inflation` | `stage3_registry` | `economy` | `167` (`yes`) | `176 / 183 / 171` | `no` | `no` | `ready_n_ge_30`; `W5_2004` within-economy z (`imf_cpi` unsmoothed `Option M-A`) |
| 4 | `private_household_credit` | `stage3_registry` | `economy` | `30` (`yes`) | `31 / 31 / 30` | `no` | `no` | `ready_n_ge_30`; **`bis_credit_priv_gdp_adj_a` `rob_soft` (`Option M-A`)**; `gap` unsmoothed |
| 5 | `gov_debt_gdp` | `stage3_registry` | `economy` | `167` (`yes`) | `176 / 183 / 171` | `no` | `no` | `ready_n_ge_30` (**Hazard #1:** disjoint `r=-0.919`; **within-economy `W5_2004` z-scoring ONLY — `is_TW` permanently banned, `Entries 252, 272–273`**) |
| 6 | `income_consumption_profits` | `stage3_registry` | `economy` | `27` (`no`) | `27 / 27 / 26` | **`yes`** | `no` | `Q1_18 n=27<30; heavy_tail_p01_p99_review` (`us_corp_profits`; unsmoothed `Option M-A`) |
| 7 | `housing_trade_money_fx` | `stage3_registry` | `economy` | `167` (`yes`) | `176 / 183 / 171` | `no` | `no` | `ready_n_ge_30` (**Hazard #1:** `imf_current_account_gdp` disjoint `r=+0.880`; `W5_2004` z-score) |
| 8 | `size_valuation` | `stage3_registry` | `company` | `150` (`yes`) | `174 / 166 / 170` | **`yes`** | `no` | **Locked `robust_softsign` (`D4a-ratio`/`NL-H3`)** + `z(log10(mcap))` *(historical `within_month_rank` permanently rejected)* |
| 9 | `profitability` | `stage3_registry` | `company` | `24` (`no`) | `28 / 26 / 26` | **`yes`** | `no` | `Q1_18 n=24<30` (**Hazard #3:** **locked `robust_softsign`**; historical `within_month_rank` permanently rejected) |
| 10 | `investment` | `stage3_registry` | `company` | `23` (`no`) | `26 / 25 / 23` | `no` | `no` | `Q1_18 n=23<30` |
| 11 | `debt_leverage` | `stage3_registry` | `company` | `26` (`no`) | `29 / 28 / 25` | `no` | `no` | `Q1_18 n=26<30` |
| 12 | `shares_payouts` | `stage3_registry` | `company` | `159` (`yes`) | `176 / 176 / 171` | **`yes`** | `no` | **Locked `robust_softsign` (`D4a-ratio`/`NL-H3`)** *(historical `within_month_rank` permanently rejected)* |
| 13 | `credit_spreads_stage4` | `stage4_newly_aligned` | `economy` | `164` (`yes`) | `169 / 179 / 164` | `no` | `no` | `ready_n_ge_30`; unsmoothed in `Option M-A` |
| 14 | `home_yield_curve_stage4` | `stage4_newly_aligned` | `economy` | `166` (`yes`) | `173 / 181 / 168` | **`yes`** | **`yes`** | **Locked `D2 = pair1_10y_curve`** `(home_10y_yield, home_yield_curve)` [`home_short_rate` sensitivity-only], unsmoothed (`Option M-A`) |
| 15 | `home_m2_stage4` | `stage4_newly_aligned` | `economy` | `164` (`yes`) | `172 / 179 / 167` | `no` | `no` | `ready_n_ge_30`; **`home_m2_12m_pct` `rob_soft` (`Option M-A`, `Suite 9A/9C`)** |
| 16 | `uncertainty_epu_gpr_stage4` | `stage4_newly_aligned` | `economy` | `165` (`yes`) | `175 / 181 / 170` | **`yes`** | `no` | `ready_n_ge_30`; **`epu_global_index` `rob_soft` (`Option M-A`, `P=95.3%/99.1%`)**; `gpr` `W5` z-score unsmoothed |
| 17 | `oecd_ecb_stress_stage4` | `stage4_newly_aligned` | `economy` | `28` (`no`) | `28 / 28 / 27` | `no` | `no` | **Locked `H6-Split`:** splits into confirmatory `ecb_ciss_stress_stage4` (`n=168`) + exploratory `oecd_cli_stage4` (`n=28`) |
| 18 | `academic_factors_cape_stage4` | `stage4_newly_aligned` | `economy` | `164` (`yes`) | `173 / 179 / 168` | **`yes`** | `no` | `heavy_tail_p01_p99_review` (`kf_home_mkt_rf`; unsmoothed `Option M-A`) |
| 19 | `cb_liquidity_fx_fiscal_stage4` | `stage4_newly_aligned` | `economy` | `164` (`yes`) | `172 / 179 / 167` | **`yes`** | `no` | `heavy_tail_p01_p99_review` (`us_fed_assets` QE `p99 = 113.97%`; unsmoothed `Option M-A`) |
| 20 | `tw_fx_deposits_stage4` | `stage4_newly_aligned` | `economy` | `137` (`yes`) | `145 / 152 / 141` | `no` | `no` | `ready_n_ge_30` (`TW` single-market; unsmoothed `Option M-A`) |
| 21 | `us_treasury_mts_stage4` | `stage4_newly_aligned` | `economy` | `27` (`no`) | `27 / 27 / 26` | `no` | `no` | `Q1_18 n=27<30` (`US` `2016–2018` in `Q1_18`); **`us_treasury_deficit_outlay_pct` `rob_soft` (`Option M-A`, `P=100%`)** |
| 22 | `tw_us_valuation_stage4` | `stage4_newly_aligned` | `company` | `148` (`yes`) | `170 / 164 / 163` | **`yes`** | `no` | **Locked `D4b = Option H2-H`** (`pw` 1-fam linear / `pw_lin_iso` stacked linear / `NL-H2` linear-skip + **`robust_softsign`**) |
| 23 | `sec_profitability_growth_stage4` | `stage4_newly_aligned` | `company` | `19` (`no`) | `25 / 22 / 21` | **`yes`** | `no` | `Q1_18 n=19<30`; **locked `robust_softsign` (`D4a-ratio`/`NL-H3`)** |
| C1 | `output_labour` | `built_in_control` | `economy` | `control` | `control` | `no` | `no` | Negative control warning sign only (`imf_real_gdp_growth`) |
| C2 | `output_labour_us_monthly` | `built_in_control` | `economy` | `control` | `control` | `no` | `no` | Negative control warning sign only (`us_unemp_rate`, `us_ip_12m_pct`) |
| C3 | `positive_control_past_range` | `built_in_control` | `entry` | `control` | `control` | `no` | `no` | Positive control (`lag1_w_gap`; MUST pass Tier 1 & Tier 2 `h=1`) |

---

## 8. Student Decision Register (Locked Decisions & Remaining Confirmations Before `d02_preregistration_v2.json`)

No Stage 5 confirmatory hypothesis test (`evaluate-value --stage stage5`), `d02_preregistration_v2.json` lock, or final `PAI` / `Week-6 notebook` predictive model architecture has been created yet.

### 8.1 Formally Locked Rulings (`Entries 252, 255, 257, 258, 260, 262, 264, 268–273`) & `H1–H5` Status Audit

1. **`D1` + `H6-Split` — `LOCKED` (Entry `257`, `Option A` + `H6-Split`):** `16` confirmatory (`n >= 30`, including `ecb_ciss_stress_stage4` `n=168`) + `8` exploratory (`n < 30`, including `oecd_cli_stage4` `n=28`) + `3` controls.
2. **`D2` — `LOCKED` (Entry `257`, `Option A = pair1_10y_curve`):** Primary tuple `(home_10y_yield, home_yield_curve)`; `home_short_rate` sensitivity-only.
3. **`D3` & `D3-Window` — `LOCKED` (Entries `252, 257, 272–273`):** Pure within-economy z-scoring omitting `is_TW` and country-suffixed splits (`§5.1.3`) over `W5_2004_tw_us_overlap` (`2004-01..cutoff`), under the student's unconditional anti-jurisdiction rule (`Entries 252, 272–273`) and accepted linear Stage 5 unsmoothed-macro extrapolation trade-offs (`Suite 10` probed nonlinear behavior separately in `§6.4`).
4. **Orthogonal `1`-Family `h >= 36` Macro Screening — `LOCKED` (Entry `260`):** Screen `1` macro family at a time with block-permutation / `AR(1)` placebos rather than stacking slow macro columns simultaneously (`§5.4.4`).
5. **`D4a-ratio` & `NL-H3` — `LOCKED` (`Entries 262, 270–271`, `robust_softsign`):** Parameter-free, `0`-tie closed-form bounded smoother (`cost = 1`) for financial ratios in **both** `Q1_18 <= 2018-12` linear Stage 5 screening and all nonlinear learners (`Spline`, `HGB`, `MLP`). Under `Suite 9B` linear CV, `yj_soft` leads sit inside `p_two = 25.7%–77.2%` noise; under `Suite 10B-1` nonlinear CV (`Panel_A_OptionMA` `n=135` & `Panel_B` `n=16`), `raw_z` collapses `ridge_linear`, `spline_ridge`, `mlp`, and the `pw_lin_iso` linear-skip attached to `hgb` on `Panel_A_OptionMA` (while pure tree splits without linear-skip on `Panel_B` are monotone-invariant), every rival bounded-smoother lead over `robust_softsign` stays `< 95%` (highest `hgb` `yj_soft`: `delta = +0.00097`, `se_eff = se_time_block = 0.001317`, `z = +0.74`, one-sided `76.93%`, `p_two = 46.13%`), while `robust_softsign` beats `yeo_johnson_softsign` on `spline_ridge` purged `TB` CV (`delta_ipw = +0.001488`, binding `se_company = 0.000727 > se_time_block = 0.000496`, `z = +2.0466`, `5/5 TB` folds, one-sided Gaussian Wald `97.97%`, `p_two = 4.07%`, `95% CI [+0.000063, +0.002913]`) and beats `robust_softsign_c3` on `hgb` at `99.25%`/`99.39%` (`p_two = 1.51%/1.21%`). *(Methodological caveats: `paired_contrasts` measures purged `TB` while `CS` edges slightly toward `yj_soft`, leaving `dec3` `-0.00658` vs. `-0.00651`; contrasts are unadjusted exploratory frequentist Gaussian Wald `1 - p_one_sided` statistics rather than prior-free Bayesian posteriors; and `df = 4` `t_4` tails yield lower confidence whenever `se_time_block` binds. `d02_preregistration_v2.json` remains uncreated.)*
6. **`D4a-macro` & `NL-Macro` — `LOCKED` (`Entries 260, 264, 272–273`, `Option M-A + 1-family Option D1`, `Path NL-M1`):** Applies `robust_softsign` in both linear and nonlinear Stage 5 open-`Q1_18` strictly to **`3` confirmatory targets (`epu_global_index` `P=95.3%`/`99.1%`, `home_m2_12m_pct` `P=94.7%`, `bis_credit_priv_gdp_adj_a` `d=+0.01835`, `P=77.1%`/`83.8%`, `wMAE -0.1498`, `cal 0.02321 -> 0.01593`, minor `mMAE +0.0042 pp`)** plus **`1` exploratory target (`us_treasury_deficit_outlay_pct` `P=100.0%`)**, keeping **both** coupled yield-curve pairs (**`home_yield_curve_stage4`** and exploratory **`long_rates_yield_curve`**), optional uncoupled `home_credit_spread`, and all unproven/`EXTRAP_ONLY` series unsmoothed (`Suite 9C`, Table `5.1F`), combined with strict **`1`-family orthogonal Stage 5 screening (`Option D1`)**. Consistent with the student's unconditional anti-jurisdiction rule (`Entries 45, 49, 252, 272–273` — rejecting `is_TW` or any jurisdiction-specific predictor even if empirically predictive at high confidence, with **no** test run for explicit `is_TW` nonlinear gain), `Option M-A + 1-family Option D1` dominates `macro_all_softsign` (fails `Panel_A_ext` `tb_r2l <= 0` at `+0.100..+0.109`, worsens `Panel_A` `LogReg CS ROC-AUC` `0.785 -> 0.875`, hurts `6` confirmatory + `2` exploratory macros in `Suite 9A`, breaks coupled curves in `Suite 9C`), `macro_all_c3_softsign` (weaker `ridge`/`spline`), `macro_none` (forfeits proven `epu`/`home_m2`/`us_treasury_deficit` & `MLP` `99.62%` gains), and stacked multi-macro screening (`h >= 36` rank collapse + `Suite 10C` `0.987–0.998` `HGB`/`MLP` `CS_AUC`), while keeping Stage 5 `1`-family linear screening blinded (`LogReg 0.314–0.583`). Explicitly carries accepted `Suite 10B-3` parametric out-of-range macro extrapolation exposure (addressable at model/training level in `D7`) and the **mandatory `D7` nonlinear `is_TW` `ROC-AUC`/`BSS` audit guardrail** (`Suite 10C` showed `HGB` on single `imf_*`/`home_credit_spread` reaches `0.924–0.973` `CS_AUC` and stacked `Option M-A` panels reach `0.987–0.998`, so any future multi-macro / country-macro nonlinear `D7` model must audit out-of-fold `is_TW` `ROC-AUC`/`BSS` and prefer firm + global macros [`0.319–0.404`] or anti-fingerprinting constraints if it acts as a jurisdiction proxy).
7. **`D4c` — `LOCKED` (Entry `262`, `het`):** Zero-`is_TW` continuous residual-scale covariates (`rob_soft(lag1_w_gap)`, `miss_lag1_w_gap`, `z(log10(mcap))`, `miss_mcap`), proven at `P = 97.9%–99.99%`.
8. **`D5` — `LOCKED` (Entry `255`, `G1-17` `Option A`):** Keep `G1-17` `2019–2026` (`Q3_18`, `Q1_22`, `Q3_22`) sealed until `Q1_18` locks (`h = 60` applies to `2018-12` only per `G1-11`).
9. **`D6` — `LOCKED` (Entries `257–258`, `gate1_parameters_v4.json`, `opening_ledger.tsv` Row `8`):** `bh_fdr = 0.05`, `by_fdr_diagnostic = 0.05`, `delta_min = max(0.003, 10% pos_ctrl)` at `N_total = 2,200` (`§6.3`).
10. **`D4b` & `NL-H2` — `LOCKED` (`Entries 268–269`, `Option H2-H`, `§§5.2.3–5.2.5`, `§6.4`):** `piecewise_centered` empirically beats `symmetric_censored` (`P >= 97.5%–99.7%`, `5/5 TB` wins) while **`pw_quad`** (`ne^2` `4×` higher `cs_r2l`, `tb_r2l > 0`, `h12` overfit) and **`pw_orth`** (within-`TW` `cond = 1e12` singularity) remain permanently rejected. Under locked **`Option H2-H`**: (a) **`1`-family orthogonal Stage 5 linear screening (`Option D1`)** uses **`pw`** (`[ep, np, ne]`, `cost = 5`, `M1–M4` winner on `Standalone_Val` `+0.01110` vs. `pw_lin_iso +0.01000`, `P = 70.6%`); (b) **stacked multi-macro / multi-family linear models** use **`pw_lin_iso` linear expansion** (`[ep, np, ne, z(ep^2), z(ep*bm)]`, `cost = 6`, leading `Panel_A_OptionMA -0.00333` vs. `-0.00470` [`P = 79.0%`], `Panel_A_ext_OptionMA -0.00925` vs. `-0.00989` [`P = 62.2%`], and `Suite 8B h12 +0.01767` vs. `+0.01364`), **with matched `pw` (`3`-col) retained as a labeled diagnostic ablation baseline** whenever attributing incremental gains to macro interactions vs. the `+2` positive-branch polynomial terms; and (c) **nonlinear model variants (`Spline`, `HGB`, `MLP`)** lock **`NL-H2 = pw_lin_iso` additive linear-skip guardrail** ($\hat{y} = f_{\text{nl}}(X_{\text{sym}}) + \hat{\beta}_{ne}\cdot ne$, blocking `pw_3col` `HGB` `is_TW` `CS` `ROC-AUC` leakage `0.779 -> 0.558`, beating `sc` at `P = 93.1%–99.1%`, and winning `3/3` nonlinear `Standalone_Val` point estimates).

### 8.2 Remaining Student Confirmation Checklist (Post-`Suite 10`, Before `d02_preregistration_v2.json`)

*(All Stage 5 preprocessing and screening rules — `D1–D6`, `H6-Split`, `NL-H2`, `NL-H3`, and `NL-Macro = Option M-A + 1-family Option D1` [`Path NL-M1`] — are now formally LOCKED in `§8.1`, items `1–10`.)*

1. **`D7` — Student Initial Prior (`G1-25`) & Final Measure/Model Architecture Selection — `IN PROGRESS (CELL 46 ISOLATED WORKSPACE READY; PREREGISTRATION v2 & REAL-DATA TRAINING DEFERRED)`:**
   - Kept unpreregistered (`d02_preregistration_v2.json` uncreated, Stage 5 `evaluate-value` unrun, `trained_on_real_data = False`, all `Q2`/`Q4` and `2019–2026` seals intact) while the student prepares candidate models in isolated workspaces (`Entries 264, 266, 272, 290–298`).
   - **Mandatory `D7` Nonlinear Anti-Jurisdiction Audit Guardrail (`Suite 10C` & Entries `272–273`):** Consistent with the student's unconditional anti-jurisdiction rule (`Agent_Governance_and_Quality_Gates.md §3.5`), any future nonlinear model under `D7` combining country-specific macros (`imf_*`, `home_credit_spread`) or stacked multi-macro panels MUST audit out-of-fold `is_TW` `ROC-AUC`/`BSS` (`Suite 10C` showed `HGB`/`MLP` reconstruct `is_TW` at `0.924–0.998` `CS ROC-AUC` even with `is_TW` omitted) and prefer firm-level + global macros (`ecb_ciss_monthly`, `epu_global_index`, `CS_AUC = 0.319–0.404`) or anti-fingerprinting architectural constraints if the learner operates as a jurisdiction proxy, while also checking `Option M-A` parametric macro extrapolation bounds (`Suite 10B-3`) via tree architectures or expanding-window training strategies rather than regime-switched preprocessing.
   - **Student's First Isolated `D7` Candidate Model (`cell46_abnormal_gated_nn`, Entries `290–300`):** Prepared strictly inside isolated `Data analysis/cell46_abnormal_gated_nn/` (outputs routed to git-ignored `Data Downloads/Pipeline data/processed/model_preprocessed/cell46_abnormal_gated_nn/`, leaving canonical `Data pipeline/` and `aligned_base/` untouched) implementing the revised `W6 Alignment. Beyond PAI.ipynb` Cell 46 model (`128 tanh -> 2 linear` predicting `(\hat{m}, \hat{z} = \ln w)` with zero prior `(m, w)` inputs in the neural network location predictors, evaluated across **`Tier 1` (`h = 0`) + `Tier 2` (`h = 1, 12, 36, 60`)** views, with locked **`D4c het` (`het_locked_d4c_uses_lag1_w_in_scale_only`)** as the official primary `Option 2A` residual-scale head alongside `homo_no_lag` and `het_mcap_only_no_lag` zero-lag companion diagnostics, `option2a_mle` / `gaussian_mse`, dual frozen `CS` + purged `TB` CV with `min(CS, TB)` deciding sanity check, inner-CV grid over `(tau_p, tau_frac, lambda_L2)` centered at `tau_p = 0.20`, `pre_softsign_z` tail mitigation, comparable `plain_ridge` / `gated_linear` / `cell46_tanh_128` ladder, and `8` identically scored variants including `h=1` normality, loss, and `C1` ablations):
     - *Locked Joint `TW + US` feature set (`8` pure non-price shared features, confirmed Entry `299`):* `imf_real_gdp_growth` (built-in negative control `C1`, kept deliberately as a hypothesis test with matched no-`C1` ablation), `home_m2_12m_pct` (`Option M-A` smoothed), `home_cb_balance_sheet_12m_pct`, `imf_gov_revenue_gdp`, `imf_gov_balance_gdp`, `imf_gov_debt_gdp`, `imf_current_account_gdp`, and `share_issuance_12m`.
     - *Locked US-Adapted sibling feature set (`14` pure non-price features, confirmed Entry `299` without adding the `13` unreviewed US-only SEC metrics, evaluated on identical `Option 2A` IPW Score against Joint's US-company subgroup):* adds `us_rdpi_12m_pct`, `operating_margin`, `gross_profitability`, `debt_to_assets`, `net_debt_to_assets`, and `cash_to_assets`; student explicitly confirmed keeping the collinear triple `(debt_to_assets, net_debt_to_assets, cash_to_assets)` together (handled numerically by $L_2$ regularization + `robust_softsign`, flagged in `audit_notes`, accepting input-gradient splitting in `W6` Cell 57 attribution).
     - *Locked `G1-19` Model-Grading Tie-Break Rule (Entry `299`, applies to all candidate model grading):* Within `G1-19`'s `50%` paired-SE tie band, candidate models are ordered **lexicographically by `(model complexity -> feature count)`** (`plain_ridge < gated_linear < cell46_tanh_128`, then fewer input features, then highest IPW Score, then alphabetical), explicitly **excluding data collection cost** from model grading (distinct from Stage 3/4 data-collection budget allocation).
     - *Model-specific risk scope (`Entry 296`):* The student explicitly accepted `Suite 10C` annual-IMF nonlinear `is_TW` fingerprinting risk and `C1` (`imf_real_gdp_growth`) inclusion **strictly for this Cell 46 model** (keeping mandatory OOF `is_TW` `ROC-AUC`/`BSS` audits and `min(CS, TB)` reporting active), while preserving the global `§3.5` anti-jurisdiction rule unchanged for Stage 5 screening and future models. Full chronology of student decisions, corrected definition misunderstandings (`monthly_turnover_pct`, `home_m2_12m_pct`), resolved prompt/specification ambiguities, and Student vs. AI contributions is recorded in Decision Log Entries `290–302`.
   - **AI-Designed Ideal Candidate Model (`ai_fs_sequence_model`, Entries `301–302`):** Prepared strictly inside isolated `Data analysis/ai_fs_sequence_model/` (outputs routed to git-ignored `Data Downloads/Pipeline data/processed/model_preprocessed/ai_fs_sequence_model/`, `trained_on_real_data = False`, all seals intact) per student order (`Entry 301`) to test the hypothesis that fold-internal feature selection paired with a recurrent/transformer architecture best predicts **`Tier 1` (`h = 0`) and `Tier 2` (`h = 1`)** across all quadrants and both cutoffs (`2018-12`, `2022-12`, excluding `h = 12, 36, 60` for now; fail-closed on `opening_ledger.tsv`):
     - *Strict Global `§3.5` + `Suite 10C` Purity (ZERO exceptions):* Bans all annual country-specific `imf_*` series and `home_credit_spread` from the pooled nonlinear candidate pool (`17` shared `TW + US` causal columns in `all_causal_shared` + `10`-col `non_price_shared` companion track), runs fold-internal `2`-stage feature selection (Stage A: inner-CV `HGB` `is_TW` `ROC-AUC <= 0.70` purity filter; Stage B: forward-stepwise + drop-one pruning capped at `<= 8` features under `Option 2A` `D4c het` likelihood), and enforces locked `W5_2004`, `Option M-A`, `NL-H3` `robust_softsign`, `NL-H2` `pw_lin_iso` linear-skip on `earnings_yield`, and `D2` `pair1_10y_curve`.
     - *Comparable Sequence Ladder & Exact `Option 2A` MLE Gradients:* Evaluates `fs_linear_ridge` (complexity `1`), `fs_causal_ewma_ridge` (complexity `2`), AI flagship **`fs_causal_residual_gru`** (complexity `3`: compact `H = 8` gap-aware causal residual GRU with exact BPTT Option 2A MLE gradients verified `<= 3.78e-10`), and **`fs_causal_residual_transformer`** (complexity `4`: compact `d = 8` causal masked single-head self-attention residual Transformer with exact analytical gradients verified `<= 3.28e-10`) on identical `L = 6` strictly causal per-company sequences, graded under locked `D4c het` primary `Option 2A` IPW Score, `min(CS, TB)`, `G1-19` lexicographic `(model complexity -> feature count)` excluding collection cost, post-selection `Suite 10C` OOF `is_TW` audit, and `W6` Cell 57 input-lag gradient attributions.
