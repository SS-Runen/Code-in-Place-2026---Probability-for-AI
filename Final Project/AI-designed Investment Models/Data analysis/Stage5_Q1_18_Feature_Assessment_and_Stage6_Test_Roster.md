# Stage 5 `Q1_18` Feature Assessment, Frozen Stage 6 Test Roster, & Locked-Test Readiness Specification

> **Document Date:** `2026-12-20` (recorded per Student Decisions `Entries 311–318`, updated after pre-opening `PAI` `Q1_18` baseline and isolated `S1..S8` dress rehearsal in `Entry 321`; outside `Write-up Text.md`, which remains untouched by this record).  
> **Active Horizon Scope (`gate1_parameters_v5.json`):** Same-month explanation **`Tier 1` (`h = 0`)** and one-month-forward prediction **`Tier 2` (`h = 1`) ONLY** across all quadrants (`Q1–Q4`) and both cutoffs (`2018-12`, `2022-12`). Multi-year horizons `h ∈ {12, 36, 60}` are retired project-wide (`Entry 305`).  
> **Seals Status (Strictly Enforced):** `locked_test_rows_read = 0`, `post_2018_value_rows_read = 0`, `requests_sent = 0`, `opening_ledger.tsv = 10 lines (1 header + 9 frozen data rows)`. Quadrants `Q3_18`, `Q1_22`, `Q3_22` (`2019–2026`) and locked-test quadrants `Q2_18`, `Q4_18`, `Q2_22`, `Q4_22` remain **100% sealed** pending explicit post-rehearsal student green light (`Entry 318`).  
> **Primary Machine-Readable Sources Cited:** `Data pipeline/Replication snapshots/stage5_evaluate_value_summary.json`, `Data pipeline/Replication snapshots/stage5_q1_18_model_comparison_summary.json`, `Data pipeline/Replication snapshots/stage5_analyze_gaps_report.json`, `Data pipeline/Replication snapshots/stage6_preopening_rehearsal_and_pai_q1_18_summary.json`, and git-ignored `Data Downloads/Pipeline data/processed/diagnostics/stage5_feature_target_correlation_q1_18.tsv` plus per-workspace `Q1_18` evaluation JSONs under `Data Downloads/Pipeline data/processed/model_preprocessed/`.

---

## 0. How to Read This Dossier (Self-Contained Guide for Outside Human & AI-Assisted Reviewers)

This dossier is written so that an outside human reviewer **without AI** and/or an **AI-assisted human reviewer** who did not participate in creating the project can audit every target, unit, score, feature, model, and conclusion without reading chat history or decoding project jargon. Every numeric result below comes directly from the saved machine-written JSON/TSV files cited above (re-verified programmatically on `2026-12-20`).

### 0.1 What Is Being Predicted (Targets & Units)

For each company-month, we predict the **monthly high–low stock price envelope** $[L_t, H_t]$ relative to the **prior-month split-only closing price** $A_t$ (so dollar vs. Taiwan-dollar share price levels cancel out completely; dividends are NOT baked into the anchor):

- **Midpoint return $m_t = \frac{1}{2}\ln\!\left(\frac{H_t L_t}{A_t^2}\right) \in \mathbb{R}$** (dimensionless natural-log return): measures whether the geometric center of the month's price range moved up ($m_t > 0$) or down ($m_t < 0$) versus the prior month's close. Small values match simple percentage returns closely (`m_t = +0.01 ≈ +1%`).
- **Log high–low range $w_t = \ln\!\left(\frac{H_t}{L_t}\right) \ge 0$** (dimensionless natural-log spread, modeled on $z_t = \ln w_t$ when $w_t > 0$): measures intra-month volatility/price swing. `w_t = 0.10` means the month's high was $e^{0.10} \approx 1.105$ (`+10.5%`) above the low; `w_t = 0.00` means a completely flat/limit-locked month ($H_t = L_t$, handled by a discrete zero-width hurdle probability $\hat{p}_0$).
- **Error units (`pp`):** `MAE` and `RMSE` on $m$ and $w$ are reported in **log-return percentage points** (`1 pp = 0.01` log units, so `wMAE = 8.06 pp` means the median-range forecast misses the observed monthly high–low log spread by `0.0806` on average).
- **Two active prediction tasks (horizons):**
  - **`Tier 1` (`h = 0`, same-month explanation):** Uses economic/company values whose reporting period covers month $t$ to explain month $t$'s $(m_t, w_t)$ (causal cutoff masks prevent post-cutoff data from entering).
  - **`Tier 2` (`h = 1`, 1-month-forward prediction — Primary Result):** Uses only values whose period ended **on or before** month $t - 1$ (`filed_date <= buy_month-31` for U.S. SEC filings) to forecast month $t$'s $(m_t, w_t)$. Multi-year horizons (`12, 36, 60` months) were retired project-wide (`Entry 305`).

### 0.2 How Models Are Scored (Units & Intuitive Likelihood-Ratio Scale)

- **Primary Score (`IPW per-company mean joint log10 likelihood`):** Every model outputs a full **probability distribution** $p(m_t, w_t \mid X_t)$ (not just a single guess). Each company-month earns $\log_{10} p(m_t, w_t \mid X_t)$ (higher is better; sharper *and* better-calibrated densities earn higher scores; overconfident misses are punished severely). Scores are averaged **within each company first**, then weighted across companies by **Inverse Probability Weighting (`IPW`)** $w_c = N_{h(c)} / n_{h(c)}$ so oversampled strata do not dominate the target population.
- **Intuitive meaning of a score gap $\Delta\text{Score}$ (per stock-month):**
  | Score Difference $\Delta\log_{10}\text{Score}$ | Per-Month Likelihood Density Ratio ($10^{\Delta}$) | Compounded Over 12 Months ($10^{12\Delta}$) | Practical Meaning |
  |---|---|---|---|
  | `+0.003` (`delta_min` floor) | `1.007×` (`+0.7%`) | `1.09×` | Minimum economically meaningful single-family screening edge |
  | `+0.010` | `1.023×` (`+2.3%`) | `1.32×` | Modest, real probabilistic improvement |
  | `+0.033` (AI #1 vs. Student `cell46`, `h=1`) | `1.078×` (`+7.8%`) | `2.47×` | Substantial improvement from cleaner macro features alone |
  | `+0.088` (AI #2 GRU vs. Student `cell46`, `h=1`) | `1.226×` (`+22.6%`) | `11.50×` | Large gain driven mostly by volatility persistence ($w$) |
  | `+0.124` (AI #2 GRU vs. null baseline, `h=1`) | `1.329×` (`+32.9%`) | `30.42×` | Total open-data skill of best model over constant-baseline null |
- **Null baseline (`null_base_ipw_score`):** A no-feature model predicting only the training fold's average $(m, \ln w)$ (`0.8067` Pooled `h=1 TB`, `0.8091` Pooled `h=0 TB`, `0.7678` U.S. `h=1 TB`, `0.7685` U.S. `h=0 TB`). **`delta_vs_null`** = model Score minus null Score (`> 0` beats guessing the average; `< 0` worse than guessing the average).
- **Additive decomposition (`Score = m_score + w_score`):** Because `Option 2A` models $m$ and $w$ conditionally independently, `ipw_m_score` + `ipw_w_score` equals total `ipw_score` exactly — letting reviewers see whether a model improved **return direction ($m$)** or **price-swing volatility ($w$)**.
- **Two uncertainty-width heads (NEVER compare across different heads):**
  - **`D4c het` (Primary — `het_locked_d4c_uses_lag1_w_in_scale_only`):** Adjusts each stock-month's predicted uncertainty width $(\sigma_{m,i}, \sigma_{z,i})$ continuously using prior-month volatility (`lag1_w_gap`) and company size (`log10(mcap)`), with **zero exchange flag (`is_TW`)**.
  - **`homo_no_lag` (Companion):** Uses one single constant uncertainty width $(\sigma_m, \sigma_z)$ fitted on training data — isolating pure mean/median prediction skill with zero volatility-scaling help from past prices or firm size.
- **Two cross-validation splits (open `Q1_18 <= 2018-12`):**
  - **`CS` (`5`-fold Company-Split):** Tests generalization to **unseen companies** sharing the same calendar months.
  - **`TB` (`5`-fold horizon-purged Time-Block — primary open mirror):** Tests generalization to **unseen calendar time regimes** (preventing macro series from acting as calendar-date labels).
- **`G1-19` tie-band winner rule:** Two models on the **exact same company set** (`entity_universe_sha256`) are statistically tied if their paired difference $|d| \le 0.6745 \times SE_{\text{eff}}$ (`50%` two-sided tie-band; $SE_{\text{eff}} = \max(SE_{\text{company}}, SE_{\text{time\_block}})$ on `TB`). Ties go to the **simpler** model lexicographically: `(ordinal complexity_rank -> feature_count_slot -> highest exact IPW Score -> alphabetical entry_id)`, **explicitly excluding data collection cost**.
- **Diagnostic metrics:**
  - **`cal_err_95`:** $|\text{empirical 95\% interval coverage} - 0.95|$ (`0.000` = perfectly calibrated; `0.005` = `0.5` percentage points off).
  - **`Suite 10C` `is_TW` `ROC-AUC` (`BSS`):** Trains an auxiliary classifier (`LogReg` linear / `HGB` nonlinear trees) to guess whether a stock is listed in Taiwan vs. the U.S. strictly from the model's inputs or outputs (`0.50` = zero exchange fingerprint; `1.00` = perfect exchange fingerprint; `BSS <= 0` = zero skill over base rate).
  - **Kish `n_eff`:** Effective sample size after accounting for unequal sampling weights $(\sum w_i)^2 / \sum w_i^2$. Any cell with $n_{\text{eff}} < 30$ must carry the label **`"not established for the frame"`**.

### 0.3 Strict Apples-to-Apples Comparability Rules (Do NOT Mix!)

1. **Group A (`TW + US` Pooled, `n = 168`) vs. Group B (`US`-only, `n = 31`):** Different company universes and different null baselines (`0.8067` vs. `0.7678`). **Never compare Group A raw scores directly against Group B raw scores.**
2. **`D4c het` vs. `homo_no_lag`:** Always compare `het` to `het` and `homo` to `homo`.
3. **Zero-price inputs vs. All-causal (lag/price-containing) inputs:** Student's Cell 46 models (`cell46`, `cell46_lit`) and AI #1 (`bp_fs_gated_linear`) intentionally **exclude** prior-month stock price swings (`lag1_w_gap`) and price-based ratios (`earnings_yield`, `book_to_market`). AI #2 (`GRU`), AI #3 (`EWMA` pooled), and AI #4 (`EWMA` U.S.) **include** them. Compare zero-price against zero-price to isolate feature-selection skill; compare zero-price against all-causal to measure the total value of price-history persistence.
4. **Stage 5 single-family screening vs. multi-feature models:** Stage 5 screens one measure family at a time on that family's own complete-case company subset (`n = 19..168`), so single-family verdicts cannot be added directly or treated as pooled-model scores.

---

## Definitions & Acronyms Used in This Dossier

- **AI:** Artificial Intelligence. **API:** Application Programming Interface. **AV:** Alpha Vantage. **BH / BY:** Benjamini–Hochberg / Benjamini–Yekutieli False Discovery Rate (`FDR`) step-up controls (`5%` primary `BH`, `5%` arbitrary-dependence diagnostic `BY`, exact `fractions.Fraction`).
- **BSS:** Brier Skill Score ($1 - \text{BS}_{\text{model}} / \text{BS}_{\text{climatology}}$; `<= 0` = no skill over prevalence). **ROC-AUC:** Area Under the Receiver Operating Characteristic Curve (`0.50` = random guessing, `1.00` = perfect separation).
- **BPTT:** Backpropagation Through Time. **CDF / PDF:** Cumulative Distribution Function / Probability Density Function. **CRPS:** Continuous Ranked Probability Score. **CV / CS / TB:** Cross-Validation / `5`-fold Company-Split `CV` (cross-company) / `5`-fold horizon-purged Time-Block `CV` (temporal regime; `TB` at `h = 1` on Pooled `TW+US` is the closest open-data mirror of the Primary Result).
- **ECDF:** Empirical Cumulative Distribution Function. **ECE:** Expected Calibration Error. **EM:** Expectation-Maximization. **EWMA:** Exponentially Weighted Moving Average.
- **GRU:** Gated Recurrent Unit (recurrent neural network). **HGB:** Histogram-based Gradient Boosting (`HistGradientBoostingRegressor` / `HistGradientBoostingClassifier`). **IPW:** Inverse Probability Weighting (`N_h / n_h`). **IQR:** Interquartile Range (`p75 - p25`). **Kish `n_eff`:** Effective sample size $(\sum w_i)^2 / \sum w_i^2$.
- **KS:** Kolmogorov–Smirnov statistic. **LogReg:** `L2`-regularized Logistic Regression. **MAE / RMSE:** Mean Absolute Error / Root Mean Squared Error (reported in log-return percentage points `pp`). **MCC:** Matthews Correlation Coefficient. **MLE:** Maximum Likelihood Estimation. **MLP:** Multi-Layer Perceptron. **MNAR:** Missing Not At Random (`TWSE BWIBBU_d` suppresses `P/E` when `EPS <= 0`).
- **OOF:** Out-of-Fold. **PAI:** Probability for AI (`Code in Place 2026`). **PIT-cdf / PIT-filing:** Probability Integral Transform `F(y)` calibration check vs. causal Point-in-Time SEC filing-date cutoff (`filed_date <= buy_month-31`).
- **SD / SE / SE_eff:** Standard Deviation / Standard Error / $\max(\text{SE}_{\text{company}}, \text{SE}_{\text{time\_block}})$ on `TB`. **SEC / XBRL:** U.S. Securities and Exchange Commission / eXtensible Business Reporting Language. **TW / TWSE / US:** Taiwan / Taiwan Stock Exchange / United States. **VIF:** Variance Inflation Factor.

---

## 1. Scope, Seal Verification & Locked-Test Sample Decision

- **Training-data assessment slice:** Open Quadrant `Q1_18` (pre-cutoff `<= 2018-12`, `train_company` rows only):
  - **Group A — Pooled `TW + US`:** `168` companies (`137` TW + `31` US), `20,349` company-month rows (`h = 1` Kish `n_eff_3a = 54.6102`, `Option 3a` `S05 = 161` train / `204` frame feasible pool).
  - **Group B — `US`-only:** `31` companies, `4,606` company-month rows (separate entity universe; **never** paired directly against Group A).
- **Immutable Locks in Force (`opening_ledger.tsv` rows `1–9`):**
  - `gate1_parameters_v5.json` (`sha256` prefix `4088fe394b9e5416`, chained to `v1..v4`): active `h ∈ {0, 1}` scope, `G1-19` model-grading tie-break lexicographically `(model complexity -> feature count)` **excluding data collection cost**, confirmed Gate `G1-25` `14 Yes / 10 No` pre-test prior, and locked Stage 5 preprocessing rules.
  - `d02_preregistration_v2.json` (`sha256` prefix `c49f8f4430396464`, `Option V2-A`): `m_primary = 32` (`16` confirmatory families × `2` active views `tier1` + `h1`), `N_total = 2,600` circular block-permutation placebos (`5%` `BH` primary + `5%` `BY` diagnostic), `D4c het` primary + `homo_no_lag` companion.
- **Hard Seals Preserved:** `locked_test_rows_read == 0`, `post_2018_value_rows_read == 0`, `requests_sent == 0`.
- **Student's Locked-Test Data Decision (`Entry 311`, `2026-12-20`):** The student explicitly chose **NOT** to extend locked-test price data (no additional Alpha Vantage U.S. locked-test fetches). Stage 6 will therefore evaluate strictly on the already-fetched sealed metadata manifests recorded in `Data pipeline/Replication snapshots/stage5_analyze_gaps_report.json`:

| Locked-Test Quadrant | Cutoff | `TW-Test-A` Primary (`TW` feasible + `US` complete; `263` TW [`244` complete, `19` partial] + `15` US) | `n_eff_3a` (`3b`) / `frame_effective_n_3a` / Pool Share / Strata | `TW-Test-B` Strict Sensitivity (`223` TW + `15` US) | `n_eff_3a` (`3b`) | Meets `n_eff >= 30`? |
|---|---|---|---|---|---|---|
| `Q2_18` | `2018-12` | `221` TW + `12` US | `22.2721` (`22.7281`) / `9.1500` / `41.08%` / `6` | `194` TW + `12` US | `22.2274` (`22.6825`) | **`False`** |
| **`Q4_18` (Primary Result `G1-19`)** | **`2018-12`** | **`231` TW + `15` US** | **`24.8606`** (`25.2794`) / `11.6557` / `46.88%` / `8` | **`192` TW + `15` US** | **`24.8331`** (`25.2515`) | **`False`** |
| `Q2_22` | `2022-12` | `242` TW + `13` US | `24.2553` (`24.7507`) / `9.9648` / `41.08%` / `6` | `207` TW + `13` US | `24.2110` (`24.7056`) | **`False`** |
| `Q4_22` | `2022-12` | `220` TW + `13` US | `21.2852` (`21.4927`) / `9.9794` / `46.88%` / `8` | `181` TW + `13` US | `21.2651` (`21.4726`) | **`False`** |

- **Pre-Disclosed Governance `§3.2` Power Caveat:** Because Kish `n_eff_3a = 21.2852–24.8606 < 30` across all four sealed locked-test quadrants (driven by Alpha Vantage's free `25 req/24h` U.S. cap), Stage 6 primary-cell frame-generalization claims MUST carry the explicit tag **`"not established for the frame"`** alongside wide paired standard errors (`SE_eff`). That caveat applies identically to Student and AI entries.

---

## 2. Training-Data (`Q1_18`) Assessment of Student's Informative-Feature & Family Guesses

### 2.0 Plain-English Feature Dictionary (All 23 Features Assessed Below)

Every feature listed in `§2.1` is defined below so reviewers can evaluate the economic meaning, units, update lag, market coverage, and preprocessing without inspecting code. In all pooled cross-market models using locked Stage 5 preprocessing, **within-economy `W5_2004` z-scoring** converts each domestic macro series into `(value - eco_mean_2004_to_cutoff) / eco_sd_2004_to_cutoff` (dimensionless standard deviations from that economy's own historical baseline, zero `is_TW` indicator). **`robust_softsign(x)`** applies `u / (1 + |u|)` where `u = (x - train_median) / (1.349 * train_IQR)`, bounding extreme outliers smoothly into `(-1, +1)` while preserving strict ordering.

| Code Column | Plain-English Meaning | Unit | Public Source | Frequency | Coverage | Locked Stage 5 Transform |
|---|---|---|---|---|---|---|
| **Student's 8 Joint `TW + US` Picks (Zero-Price)** | | | | | | |
| `home_cb_balance_sheet_12m_pct` | 12-month % growth in the home central bank's balance sheet (Fed H.4.1 total assets for U.S.; CBC reserve money/assets for Taiwan) | `%` (12m change) | Fed Board H.4.1 / Taiwan CBC `EF01M01en` | Monthly | `TW + US` | Within-eco `W5_2004` z-score (unsmoothed) |
| `share_issuance_12m` | Net 12-month natural-log change in split-adjusted shares outstanding (positive = dilution/issuance; negative = buybacks) | Log ratio (`ln(S_t/S_{t-12})`) | SEC XBRL + Alpha Vantage splits / TWSE `FMSRFK` + `TWT49U` | Monthly/Quarterly | `TW + US` | Fold `robust_softsign` |
| `home_m2_12m_pct` | 12-month % growth in home broad money supply (`M2`; Reg-D-break-free continuous series) | `%` (12m change) | Fed Board H.6 / Taiwan CBC | Monthly | `TW + US` | Within-eco `W5_2004` z-score + `robust_softsign` (`Option M-A`) |
| `imf_gov_debt_gdp` | General government gross debt divided by nominal GDP | `% of GDP` | IMF World Economic Outlook (`WEO`) | Annual | `TW + US` | Within-eco `W5_2004` z-score (unsmoothed; annual step) |
| `imf_gov_revenue_gdp` | General government revenue divided by nominal GDP | `% of GDP` | IMF `WEO` | Annual | `TW + US` | Within-eco `W5_2004` z-score (unsmoothed; annual step) |
| `imf_gov_balance_gdp` | General government net lending/borrowing (surplus > 0, deficit < 0) divided by GDP | `% of GDP` | IMF `WEO` | Annual | `TW + US` | Within-eco `W5_2004` z-score (unsmoothed; annual step) |
| `imf_current_account_gdp` | Current-account balance (trade + income flows) divided by GDP | `% of GDP` | IMF `WEO` | Annual | `TW + US` | Within-eco `W5_2004` z-score (unsmoothed; annual step) |
| `imf_real_gdp_growth` | Real (inflation-adjusted) annual GDP growth (**registered Negative Control `C1`**) | `%` (annual YoY) | IMF `WEO` | Annual | `TW + US` | Within-eco `W5_2004` z-score (unsmoothed; annual step) |
| **Student's +6 U.S.-Adapted Picks (Zero-Price, U.S. Only)** | | | | | | |
| `operating_margin` | Trailing 12m operating income divided by trailing 12m revenue | Ratio (`-10..+1` tail) | SEC EDGAR `companyfacts` (`10-K/10-Q`) | Quarterly PIT-filed | `US` only | Fold `robust_softsign` |
| `cash_to_assets` | Cash and equivalents divided by total assets | Ratio | SEC EDGAR `companyfacts` | Quarterly PIT-filed | `US` only | Fold `robust_softsign` |
| `us_rdpi_12m_pct` | 12-month % growth in U.S. real disposable personal income (chained-2017 USD) | `%` (12m change) | BEA / FRED (`A067RX-M`) | Monthly | `US` only | Within-eco `W5_2004` z-score (unsmoothed) |
| `gross_profitability` | Trailing 12m gross profit divided by total assets (Novy-Marx quality measure) | Ratio | SEC EDGAR `companyfacts` | Quarterly PIT-filed | `US` only | Fold `robust_softsign` |
| `debt_to_assets` | Total debt divided by total assets (raw accounting definition) | Ratio | SEC EDGAR `companyfacts` | Quarterly PIT-filed | `US` only | Fold `robust_softsign` (collinear with `net_debt`, `cash`) |
| `net_debt_to_assets` | `(total debt - cash) / total assets` (**exact identity `debt_to_assets - cash_to_assets`**) | Ratio | SEC EDGAR `companyfacts` | Quarterly PIT-filed | `US` only | Fold `robust_softsign` (banned in clean AI pool) |
| **Key Features Student Rejected, Omitted, or Replaced** | | | | | | |
| `ecb_ciss_monthly` | ECB Composite Indicator of Systemic Stress (global/European financial stress composite; identical calendar value across all stocks) | Index `[0, 1]` | ECB SDMX | Monthly | Global (`TW + US`) | Global `W5_2004` z-score (unsmoothed) |
| `wg_baa_aaa_spread` | Moody's Baa minus Aaa corporate bond yield spread (credit risk premium) | `% pts` (yield diff) | Welch–Goyal dataset | Monthly | Global (`TW + US`) | Global `W5_2004` z-score (unsmoothed) |
| `epu_global_index` | Global Economic Policy Uncertainty news-based index | Index level | Baker–Bloom–Davis | Monthly | Global (`TW + US`) | Global `W5_2004` z-score + `robust_softsign` (`Option M-A`) |
| `imf_pcps_energy_12m_pct` | 12-month % change in IMF global energy commodity price index | `%` (12m change) | IMF PCPS | Monthly | Global (`TW + US`) | Global `W5_2004` z-score (unsmoothed) |
| `trailing_12m_div_yield` | Trailing 12-month cash dividends divided by current price | Ratio (`0..1+`) | TWSE `BWIBBU_d`/events & Alpha Vantage | Monthly | `TW + US` | Fold `robust_softsign` |
| `lag1_w_gap` | Prior month's log high–low price swing $w_{t-1}$ (**registered Positive Control `C3`**) | Natural-log spread | TWSE `FMSRFK` / Alpha Vantage | Monthly | `TW + US` | Fold `robust_softsign` (price-lag; excluded from zero-price) |
| `wg_svar` | Monthly U.S. stock-market realized daily return variance (Welch–Goyal `svar`) | Variance (`r^2`) | Welch–Goyal dataset | Monthly | Global (`TW + US`) | Global `W5_2004` z-score (unsmoothed) |
| `earnings_yield` | Trailing 12m earnings divided by price (`EPS / P`; TWSE blanks `EPS <= 0` = `MNAR`) | Ratio | TWSE `BWIBBU_d` / SEC+AV | Monthly | `TW + US` | `NL-H2 pw_lin_iso` linear-skip (`f_nl(X_sym) + β·ne`) |
| `roa` / `roe` | Return on assets (`net_income / assets`) / return on equity (`net_income / equity`) | Ratio | SEC EDGAR `companyfacts` | Quarterly PIT-filed | `US` only | Fold `robust_softsign` |
| `debt_ex_op_lease_to_assets_ex_rou` | Non-lease debt divided by assets excluding ASC 842 right-of-use lease assets | Ratio | SEC EDGAR `companyfacts` | Quarterly PIT-filed | `US` only | Fold `robust_softsign` (AI clean leverage replacement) |

### 2.1 Feature-by-Feature Scorecard on Old Locked-In Primary View (`Q1_18`, `h = 1`, Inputs `<= t - 1`)

Correlations below come from `stage5_feature_target_correlation_q1_18.tsv` (`view = h1`, `form = stage5_locked`, unweighted/IPW Pearson `r_ipw` against midpoint return `m_direction` and positive log-range `ln_w_gap_pos`, partial `r` controlling for `is_TW`, `5`-fold `TB` sign agreement); single-family verdicts come from `stage5_evaluate_value_summary.json` (`D4c het`, `delta_min_het = 0.00780` on `h = 1`, `0.00895` on `tier1`); fold-internal selection rates come from `ai_fs_sequence_all_tracks_q1_18.json` (`h = 1`, out of `5` folds; identical pools in `cell46_best_practices_nn`).

| Feature (Student Status) | `n` Cos | Locked `h = 1` `r_ipw(m)` / `r_ipw(ln w)` (partial `ln w` \| `is_TW`) | Stage 5 `h = 1` `D4c het` Single-Family Verdict | Fold-Internal Selection / Stage A `is_TW` Rejection (`h = 1`, `/5` folds) | Honest Assessment |
|---|---|---|---|---|---|
| **Student's 8 Joint `TW + US` Picks (Kept for Stage 6)** | | | | | |
| `home_cb_balance_sheet_12m_pct` (Accepted) | `164` | `+0.002` / `+0.203` (`+0.102`, `tb 3/4`) | **`Gain shown` (`BH+BY`, `+0.0160, p=0.0004`)** | Pooled `non_price` Stage A **rejected `5/5`** (`HGB AUC 0.897–0.912`) | **Strong signal hit** (1 of only 2 confirmatory `h=1` winners), but nonlinearly leaks `TW` vs. `US` central-bank dynamics. |
| `share_issuance_12m` (Accepted) | `154` | `-0.003` / `+0.229` (`+0.045`, `tb 2/4`) | *(Stage 5 `shares_payouts` tested `trailing_12m_div_yield` instead)* | Pooled Stage A **rejected `5/5`** (`AUC 0.807–0.831`); U.S. `non_price` selected `1/5 TB`, `2/5 CS` | **Partial hit** on U.S.; cross-market issuance distributions differ sharply between `TW` and `US`. |
| `home_m2_12m_pct` (Accepted) | `164` | `+0.007` / `+0.128` (`+0.122`, `tb 4/5`) | `Cannot tell` (`+0.0051, p=0.0600`) | Pooled Stage A **rejected `5/5`** (`AUC 0.756–0.837`) | **Borderline weak signal** (`p = 0.06` alone) with nonlinear `is_TW` fingerprint. |
| `imf_gov_debt_gdp` (Accepted) | `167` | `+0.042` / `-0.202` (`-0.233`, `tb 2/5`) | `Cannot tell` (`+0.0027, p=0.1692`) | **Banned** from pooled nonlinear pool (`Suite 10C` annual IMF `CS AUC > 0.92`) | **Unproven at `h = 1` & high fingerprinting risk** (drove `cell46_tanh_128` `HGB` pred `AUC = 0.8095`). |
| `imf_gov_revenue_gdp` (Accepted) | `167` | `-0.062` / `+0.084` (`+0.200`, `tb 3/5`) | *(Not standalone Stage 5 family)* | **Banned** from pooled nonlinear pool (`Suite 10C`) | **Miss / fingerprinting risk:** annual step-function, weak `m` `TB` stability (`2/5`). |
| `imf_gov_balance_gdp` (Accepted) | `167` | `-0.063` / `+0.006` (`-0.035`, `tb 3/5`) | *(Not standalone Stage 5 family)* | **Banned** from pooled nonlinear pool (`Suite 10C`) | **Miss / fingerprinting risk:** near-zero partial range correlation (`-0.035`). |
| `imf_current_account_gdp` (Accepted) | `167` | `+0.019` / `-0.163` (`-0.213`, `tb 2/5`) | `Cannot tell` (`housing_trade_money_fx`: `-0.0067, p=0.4776`) | **Banned** from pooled nonlinear pool (`Suite 10C`) | **Miss at `h = 1`:** unstable `TB` sign agreement (`2/5`) and annual `is_TW` proxy. |
| `imf_real_gdp_growth` (Accepted as `C1` test) | `167` | `-0.053` / `+0.014` (`+0.098`, `tb 4/5`) | **Negative control `C1` (`excess -0.0312, p=1.0000`)** | **Banned** (`C1` control) | **Clear miss (confirmed negative control):** removing `C1` improved every Cell 46 topology on `h = 1 TB` (`+0.0135..+0.0151` `tanh_128`). |
| **Student's +6 U.S.-Adapted Picks (Kept for Stage 6)** | | | | | |
| `operating_margin` (Accepted) | `24` | `-0.004` / **`-0.525`** (`tb 3/3`) | `Cannot tell` (`het`, `n=24`) / `Exploratory signal` (`homo`, `+0.0372, p=0.0023`) | U.S. selected **`4/5 CS`** (`non_price`), `3/5 CS` (`all_causal`); #1 U.S. Cell 46 gradient | **Strong hit** for U.S. volatility (`w`); masked by small `n = 24` under `het`. |
| `cash_to_assets` (Accepted) | `29` | `+0.025` / **`+0.227`** (`tb 3/3`) | *(In U.S. SEC pool)* | U.S. `non_price` selected **`3/5 TB`**, `2/5 CS`; `all_causal` `1/5 TB`, `1/5 CS` | **Solid hit** for zero-price U.S. prediction. |
| `us_rdpi_12m_pct` (Accepted) | `27` | `-0.037` / `-0.050` (`m tb 5/5`) | `Cannot tell` (`n=27, p=0.3483`) | U.S. `all_causal` selected **`3/5 TB`**, `1/5 CS` | **Validated** real-income pick in multi-feature U.S. models. |
| `gross_profitability` (Accepted) | `19` | `+0.022` / `-0.148` (`tb 2/3`) | `Cannot tell` (`het p=0.0581`) / `Exploratory signal` (`homo p=0.0265`) | U.S. `all_causal` selected `1/5 CS` | **Modest hit** (small `n = 19`, borderline `p = 0.058`). |
| `debt_to_assets` & `net_debt_to_assets` (Accepted) | `26 / 24` | `-0.033..-0.035` / `-0.033..+0.008` | `debt_leverage` (`debt_ex_op_lease`): `Cannot tell` (`n=26, p=0.2189`) | Clean `debt_ex_op_lease_to_assets_ex_rou` selected **`5/5 TB`** (`us_sec_non_price`), **`3/5 TB`** (`us_sec_all_causal`) | **Leverage intuition strongly validated**, though exact raw identity `net_debt = debt - cash` splits Cell 46 gradients. |
| **Key Features Student Rejected or Omitted** | | | | | |
| `ecb_ciss_monthly` (**Rejected**) | `168` | `-0.033` / **`+0.270`** (`+0.215`, `tb 5/5`) | `Cannot tell` alone (`+0.0134, p=0.0311` unadjusted) | Pooled `non_price` **`5/5 CS`, `2/5 TB`**; U.S. `non_price` `4/5 CS` | **Major miss in rejection:** zero `is_TW` signal (`r_isTW = -0.0002`), strong global stress predictor. |
| `wg_baa_aaa_spread` (**Rejected**) | `168` | `-0.034` / **`+0.256`** (`+0.216`, `tb 3/5`) | `Cannot tell` alone (`-0.0093, p=0.5970`) | Pooled `non_price` **`5/5 CS`, `3/5 TB`**; U.S. `non_price` **`4/5 TB`** | **Major miss in rejection:** zero `is_TW` signal (`r_isTW = -0.0014`), top credit-spread signal. |
| `epu_global_index` (**Rejected**) | `168` | `+0.013` / `-0.062` (`-0.140`, `tb 2/5`) | `Cannot tell` alone (`+0.0002, p=0.1194`) | Pooled `non_price` **`5/5 CS`, `3/5 TB`** | **Major miss in rejection:** clean global policy-uncertainty complement inside multi-macro sets. |
| `imf_pcps_energy_12m_pct` (**Rejected**) | `168` | `-0.033` / `+0.040` (`+0.059`, `tb 3/5`) | *(Not standalone Stage 5 family)* | Pooled `non_price` **`5/5 CS`, `2/5 TB`** | **Miss in rejection:** only `4` features selected on `pooled_non_price_shared`, and student rejected all `4` (`+0.0327` `h=1 TB` left on table). |
| `trailing_12m_div_yield` (**Rejected**) | `159` | `+0.003` / **`-0.227`** (`-0.266`, `tb 5/5`) | **`Gain shown` (`BH+BY`, `+0.0104, p=0.0004`)** | Pooled Stage A rejected `5/5`; U.S. `all_causal` selected `2/5 CS` | **Miss in rejection:** 2nd of only 2 confirmatory `BH+BY` winners at `h = 1`. |
| `lag1_w_gap` (Omitted by zero-price design) | `166` | `-0.033` / **`+0.566`** (`+0.519`, `tb 5/5`) | **`C3` positive control (`excess +0.0780, p=0.0004`)** | **`5/5`** on every all-causal track (`TB` & `CS`) | **Dominant volatility persistence driver** explaining most of the `0.8748 -> 0.9303` jump. |
| `wg_svar` (Rejected in `academic_factors_cape_stage4`) | `168` | **`-0.122`** / **`+0.274`** (`+0.209`, `tb 5/5`) | `h=1` `Cannot tell` (`tier1` **`BH+BY` `Gain shown`**) | Pooled `all_causal` **`3/5 TB`, `5/5 CS`** | **Major miss in rejection:** strongest shared monthly realized-variance predictor. |
| `earnings_yield` (Omitted by zero-price design) | `168` | `+0.009` / `+0.101` (`+0.029`, `tb 3/4`) | `h=1` `Cannot tell` (`tier1` **`BH+BY` `Gain shown`**) | Pooled `all_causal` `2/5 TB` (`3/5` Stage A rej.); U.S. `4/5 CS`, `2/5 TB` | **Strong valuation signal** (with `NL-H2 pw_lin_iso` linear-skip guardrail). |
| `roa` / `roe` (Not in Cell 46 `+6`) | `29` | `+0.001 / -0.002` / **`-0.392 / -0.374`** (`tb 3/3`) | `profitability` (`roa`, `operating_margin`): `homo` `Exploratory signal` | U.S. `non_price` `roa` `3/5 TB`, `roe` `2/5 TB` | Complements `operating_margin` strongly on U.S. volatility. |

*(Note: Adding the `+6` U.S. picks lifted Student's Cell 46 `tanh_128` U.S.-only `h = 1 TB het` by **`+0.0322`** (`0.8136` on `us_only_shared_features_control` → `0.8458` on `us_adapted_primary`, and `+0.0457` when `C1` is also dropped: `0.8593`).)*

### 2.2 Gate `G1-25` 24-Family Pre-Test Prior Scorecard (`14 Yes / 10 No`)

- **Strictly `h = 1` alone (counting `Gain shown` and `Exploratory signal (unadjusted)` as positive detections):**
  - **`D4c het` (Primary):** **`10 / 24` (`41.7%`) aligned** — `2 / 14` `Yes` aligned (`cb_liquidity_fx_fiscal_stage4` confirmatory `BH+BY`, `us_treasury_mts_stage4` exploratory unadjusted `p = 0.0396`); `8 / 10` `No` aligned (`No` misses: `shares_payouts` `BH+BY Gain shown`, `oecd_cli_stage4` exploratory unadjusted `p = 0.0373`).
  - **`homo_no_lag` (Companion):** **`14 / 24` (`58.3%`) aligned** — `5 / 14` `Yes` aligned (`cb_liquidity_fx_fiscal_stage4`, `size_valuation` `BH`, `profitability`, `sec_profitability_growth_stage4`, `us_treasury_mts_stage4`); `9 / 10` `No` aligned (sole `No` miss: `shares_payouts`).
- **Across either active view (`h = 0` or `h = 1`, official `stage5_evaluate_value_summary.json` scorecard):** **`12 / 24` (`50.0%`)** under `D4c het`, **`13 / 24` (`54.2%`)** under `homo_no_lag`.
- **Controls & `G1-23` Hierarchical Bayes Transfer Check (both views pass):**
  - `C3` positive control (`lag1_w_gap`): `tier1` `excess = +0.08945`, `delta_min_het = 0.00895`, `p = 0.0003845`; `h = 1` `excess = +0.07795`, `delta_min_het = 0.00780`, `p = 0.0003845`.
  - `C1` negative control (`imf_real_gdp_growth`): `tier1` `excess = -0.03234, p = 1.0000`; `h = 1` `excess = -0.03116, p = 1.0000`.
  - `C2` negative control (`us_unemp_rate`, `us_ip_12m_pct`): `tier1` `p = 0.2189`; `h = 1` `p = 0.3682`.
  - `G1-23` `90%` `PI` coverage (`40,000` draws, target `>= 0.88`): `tier1 = 0.90985`, `h = 1 = 0.91188` (`passes_bar = True`).
  - **Confirmatory `BH` & `BY` hits (`m_primary = 32`, `5%`, `D4c het`):** **`6 / 32`** cleared BOTH `BH` and `BY` (`p = 1/2601 = 0.0003845`): `h1|cb_liquidity_fx_fiscal_stage4`, `h1|shares_payouts`, `tier1|academic_factors_cape_stage4`, `tier1|cb_liquidity_fx_fiscal_stage4`, `tier1|shares_payouts`, `tier1|tw_us_valuation_stage4`.
- **Low-power caveat:** U.S. exploratory families (`n = 19–27`: `debt_leverage`, `income_consumption_profits`, `profitability`, `investment`, `long_rates_yield_curve`) frequently score `Cannot tell` individually due to small sample size rather than proven absence of predictive signal.

### 2.3 Key `Q1_18` Findings: `m`-vs.-`w` Decomposition, Gate Trigger Rate, `Suite 10C`, & Complexity Rank Audit

- **Where predictive skill lives (`h = 1 TB`, `D4c het`):** Across Group A (`n = 168`, null `TB = 0.8067`, `CS = 0.8243`), `ipw_m_score` sits in a tight band (`0.5066–0.5211` for non-overfit models), whereas `ipw_w_score` spans `0.2951` (`cell46::joint_tw_us_primary::plain_ridge`) to **`0.4168`** (`ai_seq::pooled_all_causal_shared::fs_causal_residual_gru`). Student's economic picks matched rivals on midpoint return `m` (`0.5203–0.5207`) but trailed sharply on monthly range `w`.
- **Abnormal-month trigger rate vs. `<= 10%` intuition:** Inner CV triggered the abnormal-value gate on **`31.8%` (`tier1`) / `57.9%` (`h = 1`)** of `joint_tw_us_primary` months (`12.7%` / `33.9%` on `us_adapted_primary`, and `23.6%` / `42.3%` on `bp_fs_gated_linear`) — behaving as a soft regime switch rather than a rare-tail shock detector.
- **`Suite 10C` Out-of-Fold `is_TW` `ROC-AUC` (`BSS`) Audit (`Group A CS`, `is_TW` banned as input everywhere):**
  - `cell46_lit::joint_tw_us_literal::literal_tanh_128`: inputs `LogReg 0.9963 (0.9502) / HGB 0.9981 (0.9596)` (`tier1`), `0.9966 (0.9499) / 0.9982 (0.9616)` (`h = 1`); predictions `HGB 0.7114 (0.1605) / LogReg 0.6285 (0.0595)` (`tier1`), `HGB 0.7831 (0.1815) / LogReg 0.6589 (0.0587)` (`h = 1`). *(Severe linear + nonlinear confounding.)*
  - `cell46::joint_tw_us_primary::cell46_tanh_128`: `W5_2004` killed linear input leakage (`LogReg 0.4217 / 0.4235`, `BSS < 0`), **but nonlinear `HGB` still separated inputs at `0.9998 (0.9853) / 1.0000 (0.9949)` and predictions at `0.7651 (0.1776)` (`tier1`) / `0.8095 (0.2287)` (`h = 1`)** via annual `imf_*` series.
  - **All 3 Pooled AI Entries:** prediction `is_TW` **eliminated completely** (`tier1` / `h = 1` `HGB ROC-AUC [BSS]`): `bp_fs_gated_linear = 0.4517 (-0.0336) / 0.4102 (-0.0450)`, `fs_causal_residual_gru = 0.4970 (-0.0279) / 0.4900 (-0.0301)`, `fs_causal_ewma_ridge = 0.4967 (-0.0333) / 0.4877 (-0.0241)`.
- **Complexity Rank vs. Actual Fitted Parameter Count Audit (`UNIFIED_COMPLEXITY_RANK` in `Data analysis/reconcile_q1_18_model_comparison.py`):** Complexity was assigned as a **fixed ordinal integer rank (`1..6`)**, NOT a continuous parameter count or effective degrees of freedom:
  - Rank `1`: `plain_ridge` / `literal_plain_ridge` / `bp_fs_plain_ridge` / `fs_linear_ridge` (`6–24` FS params; `32–58` fixed Cell 46 params; exact $2d_{\text{in}} + 2$).
  - Rank `2`: `gated_linear` / `literal_gated_linear` / `bp_fs_gated_linear` / `fs_causal_ewma_ridge` (`7–13` `bp_fs_gated_linear` `non_price` params on `h=1 TB`; `14–68` `EWMA` params; `42–74` fixed gated linear).
  - Rank `3`: `fs_spline_ridge` (`12–60` params) / `bp_fs_cell46_tanh_16` (`183` params, fold 0).
  - Rank `4`: `cell46_tanh_128` / `literal_tanh_128` / `bp_fs_cell46_tanh_128` (**`1,289–3,986` weights**) and `fs_hgb` (logs feature count `2–11`, actually `2 × 100` depth-3 trees `<= 1,600` leaves).
  - Rank `5`: `fs_causal_residual_gru` (**`288–522` params**) and `literal_legacy_3layer` (**`18,954–20,496` params**, including `16,512` algebraically redundant `128×128` weights).
  - Rank `6`: `fs_causal_residual_transformer` (**`318–408` params**).
  - **Stage 6 Mitigation:** Always report **both** the locked `G1-19` ordinal `complexity_rank` (preserving preregistered reproducibility) **and** actual fitted parameter count / $\text{df}_{\text{eff}}$ side by side.

### 2.4 Controlled Effects of Student's Choices — Numeric & Descriptive Summary (`Q1_18`, Programmatically Verified)

Each row isolates **one specific design decision** on an **identical `entity_universe_sha256` subset** (Group A `n = 168` Pooled `TW + US`, OR Group B `n = 31` `US`-only — never mixed), pairing exact metric deltas with a plain-English verdict:

| Decision / Contrast (Scope & View) | Baseline → Comparison (Exact `TB` `D4c het` / `homo`) | Exact Δ (`het` / `homo`) & `m`/`w` Split | `wMAE` (`pp`) / `cal_err_95` | `is_TW` Leak (`LogReg` in / `HGB` pred) | Plain-English Effect |
|---|---|---|---|---|---|
| **1a. Stage 5 Mitigations vs. Raw Unmitigated (`Group A`, `h = 1`, same `8` features)** | `cell46_lit` (`0.8550` / `0.8185`) → `cell46` (`0.8420` / `0.8077`) | **`-0.0130` / `-0.0107`** (`m +0.0017`, `w -0.0147`) | `10.09 → 10.32` / `0.0077 → 0.0049` | `LogReg in: 0.9966 → 0.4235` (`HGB in` still `0.9982 → 1.0000`) | **Removed linear exchange shortcut & improved calibration:** raw literal inputs let the network predict `is_TW` linearly (`99.7%` AUC), slightly inflating pooled `w` score; Stage 5 `W5_2004` killed linear leakage, improved `CS` (`0.8633 → 0.8754`), and cut `cal_err_95` from `0.0077 → 0.0049`, though annual IMF series still leaked nonlinearly (`HGB pred 0.8095`). |
| **1b. Stage 5 Mitigations vs. Raw Unmitigated (`Group B`, `h = 0` & `h = 1`, same `14` features)** | `literal_plain_ridge tier1` (`-0.5835` / `-0.9072`) → `cell46 tier1` (`0.8700` / `0.8239`); `literal_tanh_128 h1` (`0.8112` / `0.7570`) → `cell46 h1` (`0.8458` / `0.7973`) | **`+1.4535`** (`tier1` linear rescue); **`+0.0346` / `+0.0403`** (`h = 1` `tanh_128`) | `tier1` lin: `821,405.49 → 9.82`; `h1` `tanh`: `11.30 → 10.59` / `0.0109 → 0.0085` | N/A (U.S.-only) | **Prevented catastrophic outlier explosion:** raw U.S. accounting ratios blew up unmitigated linear regression to `wMAE = 821,405.49 pp` and degraded raw `tanh_128` (`tier1` `0.7172`, `wMAE 26.06 pp`); `robust_softsign` fixed both accuracy and calibration. |
| **2. Keeping Negative Control `C1` (`imf_real_gdp_growth`) vs. Dropping It (`h = 1`)** | `without_c1` (`A: 0.8571`, `B: 0.8593`) → `primary` (`A: 0.8420`, `B: 0.8458`) | **`A: -0.0151`**, **`B: -0.0135`** (`A w: -0.0148`, `B w: -0.0141`) | `A: 10.12 → 10.32`; `B: 10.26 → 10.59` | Same annual-IMF pool | **Confirmed cost of keeping `C1`:** keeping real GDP growth hurt `h = 1` volatility prediction on both Pooled (`-3.42%`/mo density) and U.S.-only (`-3.06%`/mo density). Retained strictly in Student's Stage 6 model per `Entry 311`. |
| **3. Adding `+6` U.S. SEC/Real-Income Features (`Group B`, `h = 1`, `tanh_128`)** | `us_only_shared_features_control` (`0.8136` / `0.7610`) → `us_adapted_primary` (`0.8458` / `0.7973`) | **`+0.0322` / `+0.0363`** (`m +0.0006`, `w +0.0316`) | `11.32 → 10.59` / `0.0098 → 0.0085` | N/A (U.S.-only) | **Validated U.S. business-metric intuition:** adding `operating_margin`, `cash_to_assets`, `us_rdpi_12m_pct`, `gross_profitability`, and leverage lifted U.S.-only `h = 1` likelihood by **`+7.70%`/mo (`2.43×`/yr)**, and on `tier1` (`0.8700`) even beat `bp_fs_gated_linear` (`0.8158`) by **`+0.0541`**. |
| **4. Student's Fixed `8` Zero-Price Picks vs. AI #1 Fold-Selected `4` Global Macros (`Group A`, `h = 1`)** | `cell46` (`0.8420` / `0.8077`) → `bp_fs_gated_linear` (`0.8747` / `0.8363`) | **`+0.0327` / `+0.0286`** (`m -0.0019`, `w +0.0346`) | `10.32 → 9.68` / `0.0049 → 0.0078` | `HGB pred: 0.8095 → 0.4102` (`BSS -0.0450`) | **Major gain with zero leakage & `~200×` fewer parameters:** replacing Student's domestic/IMF list with just `4` rejected global stress/uncertainty macros (`ecb_ciss`, `baa_aaa`, `epu_global`, `energy`) gained **`+7.82%`/mo** density, erased nonlinear `is_TW` leakage, and shrank weights from `2,316` to `7–13`. |
| **5. Student's `128-tanh` Architecture: Fixed Picks vs. Clean All-Causal Features (`Group A`, `h = 1` & `h = 0`)** | `cell46` (`h1: 0.8420`, `h0: 0.8461`) → `bp_fs_cell46_tanh_128` (`h1: 0.9175`, `h0: 0.9689`) | **`h1: +0.0755`**, **`h0: +0.1228`** | `h1: 10.32 → 8.51`; `h0: 10.18 → 7.96` | `HGB pred: 0.8095 → 0.4650` (`h1`) | **Architecture was NOT the bottleneck:** Student's `128 tanh` design jumped to #3 overall on `h = 1` and **#1 raw `TB` score on `h = 0` (`0.9689`)** once fed clean fold-selected features — proving the gap came primarily from feature selection, not model capacity. |
| **6. Zero-Price vs. All-Causal Sequence Models (`Group A`, `h = 1`)** | `bp_fs_gated_linear` (`0.8747`) → `EWMA` (`0.9186`) → `GRU` (`0.9303`) | **`+0.0439`** (`EWMA`), **`+0.0557`** (`GRU`; **`+0.0884`** vs Student `cell46`, `z=+3.01, P=99.87%`) | `9.68 → 8.09 → 8.06` / `0.0078 → 0.0045 → 0.0056` | `HGB pred: 0.4102 → 0.4877 → 0.4900` | **Volatility persistence dominates:** adding prior-month swing (`lag1_w_gap`) and market variance (`wg_svar`) drove almost the entire gain on `w` (`+0.0605` from `bp_fs_gated_linear` to `GRU`), while return direction (`m`) stayed flat (`0.5136–0.5203`). |
| **7. Exact `Option 2A` MLE vs. `gaussian_mse` Objective (`Group A`, `h = 1`)** | `gaussian_mse` (`0.8313` / `0.7979`) → `option2a_mle` (`0.8420` / `0.8077`) | **`+0.0107` / `+0.0099`** (`m +0.0055`, `w +0.0051`) | `10.46 → 10.32` / `0.0082 → 0.0049` | Same input pool | **Aligned loss function helped both `m` and `w`:** training directly on exact `Student-t + Hurdle-LogNormal` likelihood rather than squared error beat `gaussian_mse` cleanly and cut `95%` calibration error nearly in half. |

*(All `2018-12` frozen non-refit vs. `2022-12` re-fit head-to-head comparisons on `2023–2026` AI-era `Q4_22` data follow the exact same `entity_universe_sha256` rule under `G1-16` Option 2 once Stage 6 is explicitly unlocked.)*

---

## 3. Frozen Stage 6 Locked-Test Model Roster (`Entry 318` — 10 Entries: 6 Student Entries + 4 AI Comparison Entries)

> **Roster Revision (`Entries 314, 316, 318`):** Per the student's final pre-opening ruling, the unmitigated literal design (`cell46_lit::joint_tw_us_literal::literal_tanh_128` and `cell46_lit::us_adapted_literal::literal_tanh_128`) was **excluded from active Stage 6 testing** due to documented numeric instability/unmitigated explosion risk (retained solely as historical `Q1_18` diagnostic contrasts in `§2.4`). In its place, the **`4` best-practices `bp_fs_cell46_tanh_128` tracks** (`cell46_bp`, combining the student's `128`-tanh gated architecture with locked Stage 5 preprocessing and fold-internal feature selection; reported **strictly apart by input rule**: non-price vs. all-causal and Group A vs. Group B) join the **`2` mitigated `cell46` primary entries** (`6` Student entries total) alongside the **`4` locked AI comparison entries** (`10` entries × `2` active views `tier1`/`h1` = **`20` `2018-12` frozen models** + **`20` separate `2022-12` re-fit variants**).
> **Separate Files & Folders by Training-Data Range (`Entry 316`):** Every `2022-12` re-fit variant lives in its own separate folder, script, test file, `model_id` (`<base>_train_to_2022`), and artifact directory (`processed/model_preprocessed/<base>_train_to_2022/stage6_frozen_train_to_2022/`), never overwriting `2018-12` artifacts:
> - `Data analysis/cell46_abnormal_gated_nn_train_to_2022/` (`cell46_abnormal_gated_nn_train_to_2022.py` + `test_cell46_abnormal_gated_nn_train_to_2022.py`)
> - `Data analysis/cell46_best_practices_nn_train_to_2022/` (`cell46_best_practices_nn_train_to_2022.py` + `test_cell46_best_practices_nn_train_to_2022.py`)
> - `Data analysis/ai_fs_sequence_model_train_to_2022/` (`ai_fs_sequence_model_train_to_2022.py` + `test_ai_fs_sequence_model_train_to_2022.py`)
> **Sequenced Opening Order & Option `1B` Truthfulness Note (`Entries 314, 316, 318`):** Once authorized, opening proceeds strictly one ledger row per quadrant in order: **`S1_OPEN_Q2_18 -> S2_OPEN_Q4_18 -> S3_OPEN_Q3_18 -> S4_SCORE_2018_MODELS_ON_2023_ONWARD -> S5_OPEN_Q1_22_AND_FIT_2022_VARIANTS -> S6_OPEN_Q2_22 -> S7_OPEN_Q4_22 -> S8_OPEN_Q3_22`** (`S4` appends `0` ledger rows; `2018-12` models run unmodified on `2023+`, while `2022-12` variants re-fit features/smoothing/scalers/gates/inner-CV on `Q1_22`). **Option `1B` (`stage6_tw_locked_detail_fetch.py`)** runs strictly after `S1`'s `LOCKED_TEST_OPENED_Q2_18` row and fetches **`508` remaining TWSE `TWTAVUDetail`/`TWT49UDetail` corporate-action breakdown JSONs** (`82` `TWTAVUDetail` + `426` `TWT49UDetail` across `263` TW locked-test symbols, `>= 1,014.0s` at `2.0s` pacing) for **already-collected `2004–2026` dates** — it does **NOT** fetch newer calendar dates or new stock prices.

### 3.0 Plain-English Model & Workspace Dictionary (Active `Entry 318` Roster + Historical Excluded Contrast)

| Short Label | Exact Code `entry_id` | Author / Role (Stage 6 Status) | Plain-English Architecture | Input Information Set | Complexity Rank (`G1-19`) / Actual Params (`h=1 TB`) |
|---|---|---|---|---|---|
| **Student Primary (Pooled)** | `cell46::joint_tw_us_primary::cell46_tanh_128` | Student mitigated design (**Active — Entry 1/10**) | Abnormal-value gate → `128` `tanh` hidden units → `2` linear outputs $(\hat{m}, \hat{z})$ via `Option 2A` MLE | `8` pure **non-price** picks (`TW + US`), Stage 5 `W5_2004` + `robust_softsign` | Rank `4` / `2,060` avg (`h1 TB`) |
| **Student Primary (U.S.)** | `cell46::us_adapted_primary::cell46_tanh_128` | Student U.S.-adapted (**Active — Entry 2/10**) | Same `128 tanh` gated network | Same `8` + `6` U.S. SEC/real-income picks (`14` total, **non-price**) | Rank `4` / `3,986` weights |
| **Student BP (Pooled Non-Price)** | `cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128` | Student architecture + Stage 5 best practices (**Active — Entry 3/10**) | `empirical_rank` ECDF gate → `128 tanh` → `2` linear outputs via `Option 2A` MLE | Fold-selected clean **non-price** global macros (`TW + US`) | Rank `4` / `646` avg (`h1 TB`) |
| **Student BP (U.S. Non-Price)** | `cell46_bp::us_sec_non_price::bp_fs_cell46_tanh_128` | Student architecture + Stage 5 BP (**Active — Entry 4/10**) | Same `bp_fs_cell46_tanh_128` | Fold-selected clean **non-price** U.S. SEC + macro pool | Rank `4` / `1,262` avg (`h1 TB`) |
| **Student BP (Pooled All-Causal)** | `cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128` | Student architecture + Stage 5 BP (**Active — Entry 5/10**) | Same `bp_fs_cell46_tanh_128` | Fold-selected clean **all-causal** (`lag1_w_gap`, `wg_svar`, `earnings_yield` skip; `TW + US`) | Rank `4` / `1,006` avg (`h1 TB`) |
| **Student BP (U.S. All-Causal)** | `cell46_bp::us_sec_all_causal::bp_fs_cell46_tanh_128` | Student architecture + Stage 5 BP (**Active — Entry 6/10**) | Same `bp_fs_cell46_tanh_128` | Fold-selected clean **all-causal** U.S. SEC + macro + lag pool | Rank `4` / `1,596` avg (`h1 TB`) |
| **AI #1 (Strict Comparable)** | `cell46_bp::pooled_non_price_shared::bp_fs_gated_linear` | AI apples-to-apples rival (**Active — Entry 7/10**) | `empirical_rank` ECDF abnormal gate → linear outputs $(\hat{m}, \hat{z})$ via `Option 2A` MLE | Strictly **non-price** fold-selected clean global macros (`TW + US`) | Rank `2` / `10` avg (`h1 TB`) |
| **AI #2 (Flagship `h = 1`)** | `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru` | AI best `h = 1` model (**Active — Entry 8/10**) | Linear skip + compact `8`-unit gap-aware causal GRU (`L = 6` mo, decay $0.5^{\Delta t - 1}$) via `Option 2A` MLE | **All-causal** fold-selected (`TW + US`; zero `is_TW`) | Rank `5` / `361` avg (`h1 TB`) |
| **AI #3 (Transfer `h = 0/1`)** | `ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge` | AI best `h = 0` & transfer (**Active — Entry 9/10**) | Closed-form $L_2$ ridge on `[x_t, EWMA(0.50), EWMA(0.15)]` (`L = 6` mo) | Same clean **all-causal** fold-selected pool as AI #2 | Rank `2` / `31` avg (`h1 TB`) |
| **AI #4 (U.S.-Only Sibling)** | `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge` | AI best U.S.-only model (**Active — Entry 10/10**) | Closed-form $L_2$ ridge on `[x_t, EWMA(0.50), EWMA(0.15)]` (`L = 6` mo) | Clean **all-causal** U.S. SEC + macro + lag pool | Rank `2` / `58` avg (`h1 TB`) |
| *Student Literal (Pooled)* | `cell46_lit::joint_tw_us_literal::literal_tanh_128` | *Excluded from Stage 6 (`Entry 318`)* | *Fixed `(0.20, 0.20)` gate, `gaussian_mse` loss* | *Raw pooled mean/SD z-score, unfiltered flags (`8` picks)* | *Rank `4` / `~2,442` weights* |
| *Student Literal (U.S.)* | `cell46_lit::us_adapted_literal::literal_tanh_128` | *Excluded from Stage 6 (`Entry 318`)* | *Fixed `(0.20, 0.20)` gate, `gaussian_mse` loss* | *Raw pooled mean/SD z-score, unfiltered flags (`14` picks)* | *Rank `4` / `~3,984` weights* |

All `10` active entries below are **frozen before unsealing `Q2`/`Q4`**, exclude `is_TW` and `model_stratum_id` unconditionally, and will be scored on identical `entity_universe_sha256` subsets (`Group A` Pooled `TW+US` vs. `Group B` `US`-only, and **non-price** vs. **all-causal** reported apart — **never** cross-paired) under the exact same `Option 2A` `D4c het` primary and `homo_no_lag` companion IPW $\log_{10}$ likelihood scale.

### 3.1 Student's 6 Active Stage 6 Entries (`cell46` Original Picks Retained by `Entry 311` + `4` `cell46_bp` Tracks Added by `Entry 318`)

| Roster Role | Entry ID | Group / Input Rule | Architecture & Avg Params (`h=1 TB`) | Exact Features & Preprocessing | `Q1_18` `tier1 TB` `het` (`homo`) | `Q1_18` `h = 1 TB` `het` (`homo`) | `Q1_18` `h = 1 CS` `het` |
|---|---|---|---|---|---|---|---|
| **Entry 1/10 — Student Primary (Pooled)** | `cell46::joint_tw_us_primary::cell46_tanh_128` | Group A (`TW+US`) / non-price | Abnormal gate $\to$ `128 tanh` $\to$ `2` linear (`2,060` avg); Rank `4` | All `8` pure non-price shared features (`imf_real_gdp_growth` [`C1`], `home_m2_12m_pct`, `home_cb_balance_sheet_12m_pct`, `imf_gov_revenue_gdp`, `imf_gov_balance_gdp`, `imf_gov_debt_gdp`, `imf_current_account_gdp`, `share_issuance_12m`); locked Stage 5 (`W5_2004`, `Option M-A`, `robust_softsign`, `\|r(miss,is_TW)\|<0.30`), `pre_softsign_z` inner-CV gate, exact `Option 2A` MLE. Accepts `Suite 10C` annual-IMF risk. | `0.8461` (`0.8137`) | `0.8420` (`0.8077`) | `0.8754` |
| **Entry 2/10 — Student Primary (U.S.)** | `cell46::us_adapted_primary::cell46_tanh_128` | Group B (`US`-only) / non-price | Abnormal gate $\to$ `128 tanh` $\to$ `2` linear (`3,986` avg); Rank `4` | Those `8` **+ `6`** U.S. non-price features (`us_rdpi_12m_pct`, `operating_margin`, `gross_profitability`, `debt_to_assets`, `net_debt_to_assets`, `cash_to_assets` = `14` total, keeping collinear triple); same locked Stage 5 + `Option 2A` MLE. | `0.8700` (`0.8239`) | `0.8458` (`0.7973`) | `0.8791` |
| **Entry 3/10 — Student BP (Pooled Non-Price)** | `cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128` | Group A (`TW+US`) / non-price | ECDF gate $\to$ `128 tanh` (`646` avg); Rank `4` | `10`-col non-price pool; Stage A `HGB AUC <= 0.70` + Stage B fold-internal selection; locked Stage 5 + `Option 2A` MLE. | `0.8699` (`0.8343`) | `0.8690` (`0.8310`) | *(see snapshot)* |
| **Entry 4/10 — Student BP (U.S. Non-Price)** | `cell46_bp::us_sec_non_price::bp_fs_cell46_tanh_128` | Group B (`US`-only) / non-price | ECDF gate $\to$ `128 tanh` (`1,262` avg); Rank `4` | Clean U.S. SEC + macro non-price pool; fold-internal selection + locked Stage 5 + `Option 2A` MLE. | `0.8278` (`0.7955`) | `0.8710` (`0.8084`) | *(see snapshot)* |
| **Entry 5/10 — Student BP (Pooled All-Causal)** | `cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128` | Group A (`TW+US`) / all-causal | ECDF gate $\to$ `128 tanh` (`1,006` avg); Rank `4` | Clean `17`-col all-causal pool (`NL-H2` linear skip on `earnings_yield`); fold-internal Stage A+B + locked Stage 5. | **`0.9689`** (`0.9323`) | `0.9175` (`0.8749`) | *(see snapshot)* |
| **Entry 6/10 — Student BP (U.S. All-Causal)** | `cell46_bp::us_sec_all_causal::bp_fs_cell46_tanh_128` | Group B (`US`-only) / all-causal | ECDF gate $\to$ `128 tanh` (`1,596` avg); Rank `4` | Clean `22`-col U.S. SEC + macro + causal-lag pool; fold-internal selection + locked Stage 5. | `0.9164` (`0.8632`) | `0.9234` (`0.8398`) | *(see snapshot)* |

*(Both `cell46_lit` literal contrasts remain excluded from active Stage 6 execution per `Entry 318` due to unmitigated numeric instability; their historical `Q1_18` scores remain documented in `§2.4` only.)*

### 3.2 AI's Four (`4`) Locked Comparison Entries (All Clean `Suite 10C` `HGB` Pred `is_TW AUC <= 0.497`)

| AI Slot | Entry ID | Group | Role & Why Selected | Architecture & Params (`h=1 TB`) | Candidate Pool & `h=1 TB` Fold-Selected Features | `Q1_18` `tier1 TB` `het` (`homo`) | `Q1_18` `h = 1 TB` `het` (`homo`) | `Q1_18` `h = 1 CS` `het` / `TB cal95` |
|---|---|---|---|---|---|---|---|---|
| **AI #1 (Strict Comparable)** | `cell46_bp::pooled_non_price_shared::bp_fs_gated_linear` | Group A (`TW+US`) | **Strict apples-to-apples comparable entry:** matches exact `Option 2A` scale, **strict zero-price/zero-lag input set**, and gated-linear family. Beats Student `cell46_tanh_128` (`0.8420`) by `+0.0327` on `h=1 TB` with **zero `is_TW` leakage** (`HGB` pred `0.4102`, `BSS -0.0450`). | `empirical_rank` ECDF abnormal gate $\to$ linear (`7–13` params); Rank `2` | `10`-col `pooled_non_price_shared` pool; Stage A (`HGB AUC <= 0.70`) rejected all `5` domestic/country macros `5/5`; Stage B picked only `4` global macros (`epu_global_index`, `wg_baa_aaa_spread`, `ecb_ciss_monthly`, `imf_pcps_energy_12m_pct`; avg `2.0` `h=1 TB`, `1.6` `tier1 TB`). | `0.8617` (`0.8274`) | **`0.8747`** (`0.8363`) | `0.8745` / `0.0078` |
| **AI #2 (Flagship `h = 1`)** | `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru` | Group A (`TW+US`) | **Uncontested `h = 1` `G1-19` `TB` winner** (`0` rivals inside 50% tie-band on both `het` & `homo`; beats Student by `+0.0884`, `z=+3.01, P=99.87%`); #1 `tier1 CS` (`1.0248`). `HGB` pred `0.4900` (`BSS -0.0301`). | Residual linear skip + compact `H = 8` gap-aware causal GRU (`L = 6` mo, decay `0.5^(dt-1)`, `288–418` params); Rank `5` | `17`-col `pooled_all_causal_shared` pool (`NL-H2` linear skip on `earnings_yield`); Stage A rejected `7` cols `5/5` (`book_to_market`, `home_m2_12m_pct`, `home_yield_curve`, `real_2025_usd_mcap_fx`, `real_2025_usd_dollar_volume`, `share_issuance_12m`, `trailing_12m_div_yield`) + `earnings_yield` `3/5`; Stage B avg `3.4` (`lag1_w_gap 5/5`, `wg_svar 3/5`, `earnings_yield 2/5`, `epu_global_index 2/5`, etc.). | `0.9623` (`0.9201`) | **`0.9303`** (`0.8852`, `wMAE 8.06 pp`) | `0.9593` / `0.0056` |
| **AI #3 (Parsimonious `h = 0` & Transfer)** | `ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge` | Group A (`TW+US`) | **`G1-19` `TB` winner on `tier1` (`h = 0`)** (`het` & `homo`); #2 overall on `h = 1 TB` (`-0.0118` vs GRU, `z=-0.89`, `wMAE 8.09 pp`); lowest `h = 1` `cal_err_95` (`0.0045`) among top pooled models; low-variance closed-form ridge for post-2018 shock transfer. `HGB` pred `0.4877`. | Closed-form $L_2$ ridge on `[X_t, EWMA(0.50), EWMA(0.15)]` (`L = 6` mo, `14–44` params); Rank `2` | Identical `17`-col `pooled_all_causal_shared` pool & fold-selected features as AI #2 (`avg 3.4` `h=1 TB`, `4.2` `tier1 TB`). | **`0.9677`** (`0.9264`) | `0.9186` (`0.8695`) | `0.9512` / `0.0045` |
| **AI #4 (U.S.-Only Sibling)** | `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge` | Group B (`US`-only) | **Top U.S.-only cross-horizon entry:** strictly highest raw `h = 1 TB het` (`0.9247`, `+0.0790` vs Student U.S. `0.8458`, `z=+2.40, P=99.19%`), `G1-19 h=1 TB homo` winner (`0.8295`), `tier1 CS` winner (`0.9259`), highest avg `TB het` (`0.9224`) across both horizons, and ~60× fewer params than `us_adapted` `tanh_128` (`38–68` vs. `3,986`). | Closed-form $L_2$ ridge on `[X_t, EWMA(0.50), EWMA(0.15)]` (`L = 6` mo, `38–68` params); Rank `2` | `22`-col `us_sec_all_causal` pool (SEC fundamentals + U.S. macros + causal lags); `h=1 TB` avg `5.0` (`lag1_w_gap 5/5`, `lag1_m_direction 4/5`, `debt_ex_op_lease_to_assets_ex_rou 3/5`, `us_rdpi_12m_pct 3/5`, `earnings_yield 2/5`, `wg_baa_aaa_spread 2/5`, etc.). | `0.9201` (`0.8596`) | **`0.9247`** (`0.8295`, `wMAE 8.66 pp`) | `0.9142` / `0.0096` |

*(Why these 4 beat alternatives: `fs_hgb` was excluded because it severely overfit calendar regimes [`CS 0.9661 -> TB 0.8642`]; `fs_causal_residual_transformer` was excluded because its past-lag gradients collapsed to `0.0` on `h = 1` and it trailed both GRU and EWMA ridge; `bp_fs_cell46_tanh_128` was very close [`0.9689` raw `tier1 TB`, `0.9175` `h=1 TB`, `0.9234` U.S. `h=1 TB`], but selecting `bp_fs_gated_linear` [zero-price comparable], `GRU` [`h=1` champion], `EWMA` pooled [`h=0` champion & low-variance transfer], and `EWMA` U.S. [small-sample U.S. champion] maximizes both comparability and regime-shift robustness within the 4-entry cap.)*

---

## 4. Complete Statistical, Probability-Distribution, Preprocessing, Hazard-Mitigation & Data-Quality Contract for Stage 6

### 4.1 Prediction Targets, Probability Distributions & Scoring Formula (`Option 2A`)

- **Invertible Targets (Anchor Option 1: prior-month split-only close $A_t$ via TWSE `MI_INDEX` / AV adjusted anchor; *notation:* 1D vectors use arrows $\vec{\cdot}$, 2D matrices/arrays use bold upper-case such as $\mathbf{J}, \mathbf{X}, \mathbf{I}$, and plain upper-case letters $H_t, L_t, A_t, N_{h(c)}$ are scalar variables/counts):**
  $$m_t = \frac{1}{2}\ln\!\left(\frac{H_t L_t}{A_t^2}\right) \in \mathbb{R}, \qquad w_t = \ln\!\left(\frac{H_t}{L_t}\right) \ge 0, \qquad z_t = \ln w_t \text{ for } w_t > 0.$$
  Linear coordinate $2 \times 2$ Jacobian matrix determinant $|\det \mathbf{J}| = 1$, so the joint density on $(m_t, w_t)$ equals the exact joint density on normalized log-high/log-low returns $(\ln(H_t/A_t), \ln(L_t/A_t))$ **strictly on $w_t > 0$** (the Jacobian matrix equals the change-of-basis matrix strictly because the coordinate transform is linear with zero constant offset, unlike nonlinear $\ln$ maps whose Jacobians only rescale local displacements/areas; honest caveats: $\ln(L_t/A_t)$ raises excess kurtosis `2.6×` from `14.67 → 37.68`, skew `−1.558 → −4.006`, because raw $L/A$ is boxed against `0`, and monthly-only $(H_t, L_t)$ aggregates cannot test intramonth high/low order).
- **Conditional Generative Distribution (fitted strictly on training data before touching Stage 6 locked-test rows; $\vec{x}_i$ is row $i$'s 1D predictor vector and $\vec{s}_i$ is its 1D spread-covariate vector):**
  - **Midpoint return $m_i \mid \vec{x}_i, \vec{s}_i$:** Student-$t$ centered at $\hat{m}_i$ with training-fold MLE degrees of freedom $\nu \in [2.05, 200]$ and scale $\sigma_{m, i} > 0$:
    $$p(m_i \mid \vec{x}_i, \vec{s}_i) = \frac{\Gamma((\nu+1)/2)}{\sqrt{\nu\pi}\,\sigma_{m,i}\,\Gamma(\nu/2)}\left(1 + \frac{(m_i - \hat{m}_i)^2}{\nu\,\sigma_{m,i}^2}\right)^{-(\nu+1)/2}.$$
  - **Range $w_i \mid \vec{x}_i, \vec{s}_i$:** Hurdle-Log-Normal with Jeffreys-smoothed zero-width atom $\hat{p}_0 = \frac{n_{\text{train}}(w=0)+0.5}{n_{\text{train}}+1}$ (handling exact flat/limit-locked $H_t = L_t$ months, `0.059%` of pre-2019 `h=1` rows) and exact 1D Jacobian $1/w_i$ on $w_i > 0$:
    $$p(w_i \mid \vec{x}_i, \vec{s}_i) = (1-\hat{p}_0)\frac{1}{w_i\,\sigma_{z,i}\sqrt{2\pi}}\exp\!\left(-\frac{(\ln w_i - \hat{z}_i)^2}{2\sigma_{z,i}^2}\right), \quad w_i > 0.$$
  - **Primary Aggregate Score:** Per-company mean $\log_{10} p(m_i, w_i \mid \vec{x}_i, \vec{s}_i)$ averaged across companies with **realized `IPW` weights** $w_c = N_{h(c)} / n_{h(c)}$ (recomputed on the exact common-company universe matching `entity_universe_sha256`; `Option 3a` `S05` frame denominator `204` / train `161`, alongside `Option 3b` `264` sensitivity).
  - **Three Residual-Scale Heads:**
    1. **`het_locked_d4c_uses_lag1_w_in_scale_only` (Primary `D4c het`):** $L_2$-regularized $\ln|\text{residual}|$ regression + `10`-step weighted Student-$t$ `EM` using `[robust_softsign(lag1_w_gap), miss_lag1_w_gap, z(log10(mcap)), miss_mcap]` — **zero `is_TW` indicator**.
    2. **`homo_no_lag` (Required Companion):** Single training-fitted constant $(\sigma_m, \sigma_z)$ with zero prior-price or market-cap information anywhere (isolates pure location skill from scale-head gain, especially critical for zero-price entries).
    3. **`het_mcap_only_no_lag` (Diagnostic):** Scale conditioned on `log10(mcap)` + `miss_mcap` only (zero lag).
- **`G1-19` Winner Rule on Stage 6:** Require identical `entity_universe_sha256`; treat models within $\pm 0.6745 \times SE_{\text{eff}}$ (`50%` two-sided uncertainty band) as tied; break ties lexicographically by `(ordinal complexity_rank -> feature_count_slot -> highest full-precision IPW Score -> alphabetical entry_id)` **excluding data collection cost**, reported side by side with actual fitted parameter counts / $\text{df}_{\text{eff}}$.

### 4.2 Data Quality Measures, Hazards `H1–H6` & Locked Mitigations Carried Into Stage 6

| Hazard / Quality Contract | Locked Mitigation Applied Strictly Without Refitting on Locked-Test Prices | Stage 6 Monitoring Requirement |
|---|---|---|
| **`H1` Cross-market macro confounding** (`|r| = 0.652–0.955` raw; disjoint `TW` vs `US` ranges on 3 IMF series) | **`D3` + `D3-Window = W5_2004_tw_us_overlap`:** Reuse **frozen pre-cutoff training-side per-economy** $(\mu_{\text{eco}}, \sigma_{\text{eco}})$ (`2004-01..2018-12` for `Q2_18`/`Q4_18`; `2004-01..2022-12` for `Q2_22`/`Q4_22`) — zero `is_TW`, zero `model_stratum_id` predictor, zero country-suffixed splits. | Verify `max \|z_te\|` on `2019–2026` (`Q4_18`, `Q4_22`) rates/yields/macros (low-rate `2004–2018` baseline extrapolation risk from `Suite 10B-3`). |
| **`H2` `TW` `earnings_yield` `MNAR` truncation** (`EPS <= 0` blanked in `BWIBBU_d`) | **`D4b Option H2-H` + `NL-H2 pw_lin_iso` linear-skip:** $f_{\text{nl}}(\vec{x}_{\text{sym}}) + \beta_{ne} \cdot ne$ (1D symmetric feature vector $\vec{x}_{\text{sym}}$; code label `X_sym`; confining `US`-only negative `EY` to a linear additive term; `pw_quad`/`pw_orth` banned). | Check `TW` vs `US` residual bias and `Suite 10C` prediction `is_TW` `ROC-AUC`/`BSS`. |
| **`H3` Heavy-tail financial ratios & macro extremes** (`raw_z` blew up `literal_plain_ridge` to `wMAE = 821,405 pp`) | **`D4a-ratio`/`NL-H3 = robust_softsign`** (`x / (1 + |x|)` on median/IQR-scaled ratios) + **`Option M-A`** (`robust_softsign` on `epu_global_index`, `home_m2_12m_pct`, `bis_credit_priv_gdp_adj_a`, `us_treasury_deficit_outlay_pct` only; `21/25` other macros unsmoothed). | Contrast mitigated vs. `cell46_lit` blowup transparently; log clipped/extreme predictions (`pred_z_clip = [-20, 20]`). |
| **`H4` Algebraic collinearity** (`home_yield_curve` `VIF = 1e12`; US `net_debt = debt - cash`) | **`D2 pair1_10y_curve`** (`home_10y_yield, home_yield_curve`; `home_short_rate` sensitivity-only); US AI pool uses clean `debt_ex_op_lease_to_assets_ex_rou`; Cell 46 retains student's collinear triple with `L2` regularization + gradient-splitting disclosure. | Confirm zero singular-matrix failures and report `W6` Cell 57 input-gradient attributions. |
| **`H5` Subgroup heteroskedasticity & calibration shift** (`US` wider `w_gap`: `0.2095` vs `TW 0.1661`) | **`D4c het`** continuous scale head (zero `is_TW`) + required **`homo_no_lag`** companion. | Report `m50/m90/m95`, `w95`, `cal_err_95` separately for `TW` and `US`. |
| **`H6` Sample caps & missing strata** (`19/26` strata uncovered pre-2018; locked-test `n_eff < 30`) | **`H6-Split`** (`ecb_ciss_stress_stage4` separated from `oecd_cli_stage4`); **`Option 3a`** (`S05 = 161/204`) + `Option 3b` sensitivity; **`TW-Test-A` + `TW-Test-B`** sensitivity. | Tag all primary cells `"not established for the frame"` (`n_eff_3a = 21.29–24.86 < 30`). |
| **Data-quality & causality guards** (`Decision D1-A`, `G1-16`, `G1-17`, `G1-21`, `ASC 842/606`, `DEF-19..24`) | Strict SEC `PIT-filing` (`filed_date <= buy_month-31`); macro `input_period_end <= buy_month` (no vintage revisions modeled); `|r(miss, is_TW)| < 0.30` missing-flag filter (except `cell46_lit`); unresolved split/capital-reduction/par-value contamination masks; `>= 50x` and `5x–50x` XBRL share-scale anomaly guards; `3`-tier causal deflation (no future WEO forecasts); zero locked-test CV retraining (`G1-16`: freeze `2018-12` model for `Q2_18`/`Q4_18`, refit strictly on `Q1_22` for `Q2_22`/`Q4_22`). | Verify `0` `entity_id` overlap against `train_company`, `0` NaN/Inf predictions, `0` schema/mask violations before emitting Stage 6 outputs. |

---

## 5. `PAI` (`W1–W6`) Course-Aligned Secondary Diagnostic Metrics for Stage 6

In addition to primary `Option 2A` IPW $\log_{10}$ likelihood Score (never overriding `G1-19`), compute these **7 secondary diagnostics** during the authorized Stage 6 evaluation:

1. **Conditional-Independence Residual Audit (`W1` Independence):** Pearson, Spearman, and distance correlation between standardized residuals $(r_{m,i}, r_{z,i})$ and between $(|r_{m,i}|, r_{z,i})$, testing `Option 2A`'s factorization $p(m, w \mid \vec{x}, \vec{s}) = p(m \mid \vec{x}, \vec{s})\,p(w \mid \vec{x}, \vec{s})$.
2. **Target-Decomposed Skill & Directional `ROC-AUC`/`BSS` (`W2` & `W4`):** Separate $\Delta \log_{10} L_m$ and $\Delta \log_{10} L_w$ vs. the null baseline, plus binary directional `ROC-AUC` and `BSS` for $\mathbb{I}(m_t > 0)$ using $P(m_t > 0 \mid \vec{x}_t, \vec{s}_t) = 1 - F_{t,\nu}(-\hat{m}_i/\sigma_{m,i})$.
3. **Full-Distribution Calibration (`W2` & `W6`):** `PIT-cdf` Kolmogorov–Smirnov (`KS`) statistic against $\text{Uniform}(0,1)$, decile `ECE`, and proper-scoring Continuous Ranked Probability Score (`CRPS`) on both $m$ and $w$.
4. **Selective-Abstention ("I Don't Know") Risk-Coverage Curve (`W6` Calibration):** Rank test months by predicted $(\sigma_{m,i}, \sigma_{z,i})$ from `D4c het` and report IPW Score and `MAE` when abstaining on the most uncertain `10%`, `20%`, and `30%` of months.
5. **Effective Degrees of Freedom & Generalization Gap (`W3–W5` Parsimony):** Supplement ordinal `complexity_rank` (`1..6`) with $\text{df}_{\text{eff}} = \operatorname{tr}(\mathbf{X}(\mathbf{X}^\top \mathbf{X} + \lambda \mathbf{I})^{-1}\mathbf{X}^\top)$ (where bold upper-case $\mathbf{X}$ is the $n \times p$ stacked feature design matrix [2D array] and $\mathbf{I}$ is the $p \times p$ identity matrix, distinct from per-row 1D input vector $\vec{x}_i$ and plain upper-case scalar variables) (ridge/EWMA), active shrunk parameter counts (GRU/MLPs), and $\text{Score}_{\text{train}} - \text{Score}_{\text{test}}$.
6. **Subgroup Fairness & Leakage Parity (`W6` Model Bias):** Report $|\Delta \text{IPW}_{\text{TW}} - \Delta \text{IPW}_{\text{US}}|$, $|\text{m95}_{\text{TW}} - \text{m95}_{\text{US}}|$, $|\text{w95}_{\text{TW}} - \text{w95}_{\text{US}}|$, and `Suite 10C` prediction `is_TW` `ROC-AUC`/`BSS`.
7. **Pre-Test Judgment Evaluation (`W1` Bayes & `WRITEUP-TEMPLATE.md`):** `2×2` confusion matrix (`TP/FP/TN/FN`), `MCC`, Fisher's exact test on `G1-25` (`14 Yes / 10 No`), and Brier score for any pre-test confidence probabilities the student chooses to state before unsealing Stage 6.

---

### 5.1 Pre-Opening Open-`Q1_18` Baseline of All `7` `PAI` (`W1–W6`) Diagnostics, `CRPS` Audit, & `inner_cv_kind` (`tb` vs. `cs`) Empirical Evidence

Generated programmatically on **open `Q1_18` (`<= 2018-12`, `train_company` only; `locked_test_rows_read = 0`, `post_2018_value_rows_read = 0`, `requests_sent = 0`)** by `Data analysis/run_stage6_preopening_rehearsal_and_pai.py` and saved to `Data pipeline/Replication snapshots/stage6_preopening_rehearsal_and_pai_q1_18_summary.json`. Replayed out-of-fold `TB` scores matched `stage5_q1_18_model_comparison_summary.json` **bit-for-bit (`max_abs_parity_diff_het = 0.0`, `max_homo_diff = 0.0`, `max_abstain0_gap = 3.33e-16` across all `20/20` `(entry_key, view)` pairs)**.

#### (a) `W1` Conditional-Independence Residual Audit (`r_m` vs. `r_z` and `|r_m|` vs. `r_z`, `Option 2A` Assumption Check)

| `entry_key` | View | `n_pos` | `het` `r(r_m,r_z)` / `rho` / `dCor` | `het` `r(\|r_m\|,r_z)` / `rho` / `dCor` | `homo` `dCor(r_m,r_z)` | `homo` `dCor(\|r_m\|,r_z)` (`r`) |
|---|---|---|---|---|---|---|
| `cell46::joint_tw_us_primary::cell46_tanh_128` | `tier1` | `20337` | `-0.0669` / `-0.0619` / `0.3297` | `+0.5405` / `+0.5234` / `0.5468` | `0.4227` | `0.6831` (`+0.6437`) |
| `cell46::joint_tw_us_primary::cell46_tanh_128` | `h1` | `20337` | `-0.0562` / `-0.0407` / `0.3411` | `+0.5684` / `+0.5624` / `0.5727` | `0.4305` | `0.6998` (`+0.6528`) |
| `cell46::us_adapted_primary::cell46_tanh_128` | `tier1` | `4598` | `-0.1749` / `-0.1087` / `0.3114` | `+0.5356` / `+0.5085` / `0.5044` | `0.3995` | `0.6391` (`+0.6323`) |
| `cell46::us_adapted_primary::cell46_tanh_128` | `h1` | `4598` | `-0.1744` / `-0.1030` / `0.3170` | `+0.5331` / `+0.5083` / `0.5113` | `0.4123` | `0.6636` (`+0.6482`) |
| `cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128` | `tier1` | `20337` | `-0.0355` / `-0.0477` / `0.3350` | `+0.5455` / `+0.5356` / `0.5596` | `0.4317` | `0.7001` (`+0.6384`) |
| `cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128` | `h1` | `20337` | `-0.0478` / `-0.0441` / `0.3508` | `+0.5713` / `+0.5561` / `0.5822` | `0.4327` | `0.7003` (`+0.6486`) |
| `cell46_bp::us_sec_non_price::bp_fs_cell46_tanh_128` | `tier1` | `4598` | `-0.1156` / `-0.0601` / `0.2929` | `+0.5163` / `+0.4979` / `0.4974` | `0.3957` | `0.6482` (`+0.6298`) |
| `cell46_bp::us_sec_non_price::bp_fs_cell46_tanh_128` | `h1` | `4598` | `-0.1620` / `-0.0896` / `0.3253` | `+0.5488` / `+0.5321` / `0.5339` | `0.4169` | `0.6736` (`+0.6560`) |
| `cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128` | `tier1` | `20337` | `-0.0049` / `-0.0237` / `0.3760` | `+0.6101` / `+0.6169` / `0.6454` | `0.3482` | `0.5733` (`+0.5188`) |
| `cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128` | `h1` | `20337` | `-0.0497` / `-0.0352` / `0.4145` | `+0.6785` / `+0.6702` / `0.7018` | `0.4112` | `0.6713` (`+0.6311`) |
| `cell46_bp::us_sec_all_causal::bp_fs_cell46_tanh_128` | `tier1` | `4598` | `-0.1464` / `-0.0602` / `0.3688` | `+0.6381` / `+0.6183` / `0.6331` | `0.3569` | `0.5809` (`+0.5874`) |
| `cell46_bp::us_sec_all_causal::bp_fs_cell46_tanh_128` | `h1` | `4598` | `-0.1917` / `-0.0759` / `0.3938` | `+0.6456` / `+0.6210` / `0.6533` | `0.3756` | `0.6021` (`+0.6159`) |
| `cell46_bp::pooled_non_price_shared::bp_fs_gated_linear` | `tier1` | `20337` | `-0.0484` / `-0.0608` / `0.3365` | `+0.5454` / `+0.5344` / `0.5607` | `0.4314` | `0.6990` (`+0.6357`) |
| `cell46_bp::pooled_non_price_shared::bp_fs_gated_linear` | `h1` | `20337` | `-0.0469` / `-0.0452` / `0.3605` | `+0.5811` / `+0.5734` / `0.6005` | `0.4401` | `0.7123` (`+0.6535`) |
| `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru` | `tier1` | `20337` | `-0.0428` / `-0.0303` / `0.3467` | `+0.5175` / `+0.5762` / `0.5921` | `0.3206` | `0.5250` (`+0.4176`) |
| `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru` | `h1` | `20337` | `-0.0551` / `-0.0366` / `0.3935` | `+0.6624` / `+0.6436` / `0.6634` | `0.3819` | `0.6216` (`+0.6067`) |
| `ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge` | `tier1` | `20337` | `-0.0489` / `-0.0287` / `0.3537` | `+0.5186` / `+0.5838` / `0.6055` | `0.3289` | `0.5417` (`+0.4170`) |
| `ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge` | `h1` | `20337` | `-0.0607` / `-0.0404` / `0.3902` | `+0.6562` / `+0.6403` / `0.6548` | `0.3751` | `0.6070` (`+0.5933`) |
| `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge` | `tier1` | `4598` | `-0.1420` / `-0.0660` / `0.3392` | `+0.5978` / `+0.5567` / `0.5673` | `0.3083` | `0.4830` (`+0.5427`) |
| `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge` | `h1` | `4598` | `-0.2158` / `-0.0897` / `0.3890` | `+0.6307` / `+0.5935` / `0.6274` | `0.3608` | `0.5587` (`+0.5997`) |

*Key empirical discovery:* While signed linear/rank residual correlation `(r_m, r_z)` stays small on pooled `TW+US` (`-0.0049` to `-0.0669`; slightly negative `-0.1156` to `-0.2158` on `US`-only, reflecting mild leverage/skew effect), **`(|r_m|, r_z)` exhibits strong second-moment dependence** (`Pearson r = +0.5163` to `+0.6785`, `dCor = 0.4974` to `0.7018` under `D4c het`). Contemporaneous intra-month volatility shocks widen realized $|m_t - \hat{m}_t|$ and $\ln w_t - \hat{z}_t$ together beyond prior-month `lag1_w_gap` scaling (`Option 2A` retains conditional independence strictly for preregistered Stage 6 comparability, flagging joint shock-scale coupling for future research). Note that `dCor` uses the corrected fourth-root denominator and subsampling (`MAX_DCOR_SUBSAMPLE`).

#### (b) `W2/W4` Decomposed Skill, Directional `ROC-AUC`/`BSS`, & `W2/W6` Calibration (`ece_10` = `bin_weighted_ecdf_gap_at_upper_decile_edges`)

| `entry_key` | View | `IPW het` (`homo`) | `dm` / `dw` vs. null `het` | Dir `AUC` (`BSS`) | `m` `KS` / `ECE10` | `w+` `KS` / `ECE10` | `CRPS(m)` / `CRPS(z)` |
|---|---|---|---|---|---|---|---|
| `cell46::joint_tw_us_primary::cell46_tanh_128` | `tier1` | `0.8461` (`0.8137`) | `-0.0042` / `+0.0052` | `0.4783` (`-0.0221`) | `0.0221` / `0.0109` | `0.0557` / `0.0309` | `0.04242` / `0.3729` |
| `cell46::joint_tw_us_primary::cell46_tanh_128` | `h1` | `0.8420` (`0.8077`) | `-0.0006` / `-0.0022` | `0.5003` (`-0.0044`) | `0.0075` / `0.0031` | `0.0642` / `0.0402` | `0.04209` / `0.3804` |
| `cell46::us_adapted_primary::cell46_tanh_128` | `tier1` | `0.8700` (`0.8239`) | `-0.0003` / `+0.0635` | `0.4915` (`-0.0077`) | `0.0211` / `0.0093` | `0.0277` / `0.0141` | `0.04732` / `0.3453` |
| `cell46::us_adapted_primary::cell46_tanh_128` | `h1` | `0.8458` (`0.7973`) | `+0.0021` / `+0.0215` | `0.5226` (`-0.0008`) | `0.0306` / `0.0126` | `0.0233` / `0.0112` | `0.04725` / `0.3744` |
| `cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128` | `tier1` | `0.8699` (`0.8343`) | `-0.0005` / `+0.0255` | `0.4909` (`-0.0112`) | `0.0182` / `0.0076` | `0.0295` / `0.0137` | `0.04209` / `0.3622` |
| `cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128` | `h1` | `0.8690` (`0.8310`) | `-0.0049` / `+0.0292` | `0.4872` (`-0.0241`) | `0.0418` / `0.0243` | `0.0610` / `0.0373` | `0.04252` / `0.3579` |
| `cell46_bp::us_sec_non_price::bp_fs_cell46_tanh_128` | `tier1` | `0.8278` (`0.7955`) | `+0.0041` / `+0.0169` | `0.5420` (`+0.0051`) | `0.0206` / `0.0092` | `0.0532` / `0.0303` | `0.04697` / `0.3437` |
| `cell46_bp::us_sec_non_price::bp_fs_cell46_tanh_128` | `h1` | `0.8710` (`0.8084`) | `+0.0021` / `+0.0467` | `0.5222` (`+0.0000`) | `0.0255` / `0.0102` | `0.0405` / `0.0220` | `0.04726` / `0.3451` |
| `cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128` | `tier1` | `0.9689` (`0.9323`) | `+0.0094` / `+0.1145` | `0.5381` (`-0.0001`) | `0.0195` / `0.0070` | `0.0261` / `0.0128` | `0.04147` / `0.2904` |
| `cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128` | `h1` | `0.9175` (`0.8749`) | `-0.0017` / `+0.0744` | `0.4924` (`-0.0050`) | `0.0217` / `0.0109` | `0.0354` / `0.0205` | `0.04212` / `0.3136` |
| `cell46_bp::us_sec_all_causal::bp_fs_cell46_tanh_128` | `tier1` | `0.9164` (`0.8632`) | `+0.0020` / `+0.1076` | `0.5296` (`+0.0027`) | `0.0213` / `0.0092` | `0.0343` / `0.0154` | `0.04701` / `0.2854` |
| `cell46_bp::us_sec_all_causal::bp_fs_cell46_tanh_128` | `h1` | `0.9234` (`0.8398`) | `+0.0005` / `+0.1007` | `0.5155` (`-0.0010`) | `0.0248` / `0.0102` | `0.0253` / `0.0123` | `0.04724` / `0.2971` |
| `cell46_bp::pooled_non_price_shared::bp_fs_gated_linear` | `tier1` | `0.8617` (`0.8274`) | `-0.0067` / `+0.0234` | `0.4807` (`-0.0260`) | `0.0172` / `0.0064` | `0.0148` / `0.0076` | `0.04242` / `0.3583` |
| `cell46_bp::pooled_non_price_shared::bp_fs_gated_linear` | `h1` | `0.8747` (`0.8363`) | `-0.0025` / `+0.0324` | `0.4758` (`-0.0156`) | `0.0317` / `0.0172` | `0.0530` / `0.0311` | `0.04232` / `0.3545` |
| `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru` | `tier1` | `0.9623` (`0.9201`) | `+0.0082` / `+0.1091` | `0.5726` (`+0.0053`) | `0.0211` / `0.0094` | `0.0248` / `0.0121` | `0.04186` / `0.2778` |
| `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru` | `h1` | `0.9303` (`0.8852`) | `-0.0073` / `+0.0929` | `0.4830` (`-0.0229`) | `0.0346` / `0.0181` | `0.0469` / `0.0274` | `0.04252` / `0.2914` |
| `ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge` | `tier1` | `0.9677` (`0.9264`) | `+0.0067` / `+0.1160` | `0.5685` (`+0.0073`) | `0.0168` / `0.0079` | `0.0216` / `0.0100` | `0.04183` / `0.2803` |
| `ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge` | `h1` | `0.9186` (`0.8695`) | `-0.0072` / `+0.0810` | `0.4834` (`-0.0316`) | `0.0418` / `0.0237` | `0.0321` / `0.0174` | `0.04275` / `0.2899` |
| `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge` | `tier1` | `0.9201` (`0.8596`) | `+0.0079` / `+0.1054` | `0.5795` (`+0.0118`) | `0.0395` / `0.0160` | `0.0328` / `0.0144` | `0.04619` / `0.2613` |
| `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge` | `h1` | `0.9247` (`0.8295`) | `-0.0030` / `+0.1056` | `0.5039` (`-0.0207`) | `0.0536` / `0.0221` | `0.0223` / `0.0125` | `0.04757` / `0.2799` |

*Student-$t$ `CRPS` quadrature check (`n_rows_sampled = 4096`, raised from `n_q = 64` to `n_q = 128` in `stage6_locked_test.py`):*
- `cell46::joint_tw_us_primary::cell46_tanh_128` `tier1` (`df = 3.2839`): `abs_mean_diff_64_vs_2048 = 1.41e-5` → `abs_mean_diff_128_vs_2048 = 4.65e-6` (`max_row_abs_diff` `1.96e-3` → `1.01e-3`).
- `cell46::joint_tw_us_primary::cell46_tanh_128` `h1` (`df = 3.2891`): `abs_mean_diff_64_vs_2048 = 1.29e-5` → `abs_mean_diff_128_vs_2048 = 4.57e-6` (`max_row_abs_diff` `2.12e-3` → `1.08e-3`).
- `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru` `tier1` (`df = 3.2839`): `1.48e-5` → `4.33e-6` (`1.89e-3` → `9.95e-4`).
- `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru` `h1` (`df = 3.2891`): `1.34e-5` → `4.63e-6` (`2.11e-3` → `1.07e-3`).

#### (c) `W3–W5` Parsimony, `W6` Selective Abstention, & `W6` Subgroup Fairness / `TB`-OOF `is_TW` Audit

| `entry_key` | View | Rank / `n_params` | Abstain `0%` / `10%` / `20%` / `30%` `IPW` (`wMAE pp`) | `\|ΔIPW\|` / `\|m95\|` / `\|w95\|` (`TW−US`) | `TB`-OOF Pred `is_TW` `LogReg` / `HGB` (`BSS`) |
|---|---|---|---|---|---|
| `cell46::joint_tw_us_primary::cell46_tanh_128` | `tier1` | `4` / `2214` | `0.8461(10.18)` / `0.9690(8.39)` / `1.0152(7.97)` / `1.0540(7.66)` | `0.0044` / `0.0061` / `0.0193` | `0.5132(+0.0032)` / `0.9165(+0.5018)` |
| `cell46::joint_tw_us_primary::cell46_tanh_128` | `h1` | `4` / `2060` | `0.8420(10.32)` / `0.9691(8.56)` / `1.0363(7.81)` / `1.1058(7.23)` | `0.0102` / `0.0038` / `0.0189` | `0.5594(+0.0133)` / `0.9714(+0.7849)` |
| `cell46::us_adapted_primary::cell46_tanh_128` | `tier1` | `4` / `3986` | `0.8700(9.82)` / `0.9576(8.24)` / `1.0170(7.59)` / `1.0608(7.20)` | `n/a` | `insufficient_subgroup_companies` |
| `cell46::us_adapted_primary::cell46_tanh_128` | `h1` | `4` / `3986` | `0.8458(10.59)` / `0.9480(8.70)` / `1.0125(7.94)` / `1.0631(7.45)` | `n/a` | `insufficient_subgroup_companies` |
| `cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128` | `tier1` | `4` / `594` | `0.8699(9.80)` / `0.9872(8.02)` / `1.0390(7.52)` / `1.0699(7.37)` | `0.0278` / `0.0034` / `0.0161` | `0.4455(-0.0058)` / `0.5547(+0.0986)` |
| `cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128` | `h1` | `4` / `646` | `0.8690(9.74)` / `0.9919(7.92)` / `1.0559(7.18)` / `1.1184(6.68)` | `0.0142` / `0.0040` / `0.0113` | `0.4694(-0.0051)` / `0.5600(+0.0793)` |
| `cell46_bp::us_sec_non_price::bp_fs_cell46_tanh_128` | `tier1` | `4` / `1365` | `0.8278(10.13)` / `0.9053(8.76)` / `0.9533(8.25)` / `0.9964(7.83)` | `n/a` | `insufficient_subgroup_companies` |
| `cell46_bp::us_sec_non_price::bp_fs_cell46_tanh_128` | `h1` | `4` / `1262` | `0.8710(10.01)` / `0.9688(8.20)` / `1.0360(7.47)` / `1.0864(6.96)` | `n/a` | `insufficient_subgroup_companies` |
| `cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128` | `tier1` | `4` / `1186` | `0.9689(7.96)` / `1.0702(6.91)` / `1.1216(6.42)` / `1.1821(6.01)` | `0.0357` / `0.0046` / `0.0045` | `0.5614(+0.0037)` / `0.6194(+0.0446)` |
| `cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128` | `h1` | `4` / `1006` | `0.9175(8.51)` / `1.0304(7.15)` / `1.1082(6.52)` / `1.1609(6.08)` | `0.0174` / `0.0041` / `0.0125` | `0.5641(+0.0071)` / `0.6263(+0.0632)` |
| `cell46_bp::us_sec_all_causal::bp_fs_cell46_tanh_128` | `tier1` | `4` / `1391` | `0.9164(8.59)` / `1.0055(7.45)` / `1.0593(6.90)` / `1.1007(6.51)` | `n/a` | `insufficient_subgroup_companies` |
| `cell46_bp::us_sec_all_causal::bp_fs_cell46_tanh_128` | `h1` | `4` / `1596` | `0.9234(8.86)` / `1.0309(7.24)` / `1.0906(6.67)` / `1.1379(6.24)` | `n/a` | `insufficient_subgroup_companies` |
| `cell46_bp::pooled_non_price_shared::bp_fs_gated_linear` | `tier1` | `2` / `9` | `0.8617(9.73)` / `0.9750(8.01)` / `1.0327(7.40)` / `1.0680(7.13)` | `0.0176` / `0.0029` / `0.0161` | `0.4388(-0.0058)` / `0.5564(+0.0995)` |
| `cell46_bp::pooled_non_price_shared::bp_fs_gated_linear` | `h1` | `2` / `10` | `0.8747(9.68)` / `1.0019(7.81)` / `1.0642(7.11)` / `1.1335(6.54)` | `0.0151` / `0.0039` / `0.0120` | `0.4951(-0.0041)` / `0.5605(+0.1021)` |
| `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru` | `tier1` | `5` / `397` | `0.9623(8.33)` / `1.0505(7.21)` / `1.0989(6.57)` / `1.1333(6.21)` | `0.0196` / `0.0021` / `0.0045` | `0.5510(+0.0026)` / `0.5812(+0.0409)` |
| `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru` | `h1` | `5` / `361` | `0.9303(8.06)` / `1.0363(6.81)` / `1.0861(6.30)` / `1.1692(5.77)` | `0.0051` / `0.0036` / `0.0143` | `0.5379(-0.0013)` / `0.6087(+0.0631)` |
| `ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge` | `tier1` | `2` / `39` | `0.9677(8.20)` / `1.0517(7.19)` / `1.1075(6.48)` / `1.1411(6.16)` | `0.0227` / `0.0053` / `0.0070` | `0.5547(+0.0048)` / `0.5804(+0.0381)` |
| `ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge` | `h1` | `2` / `31` | `0.9186(8.09)` / `1.0171(6.92)` / `1.0630(6.45)` / `1.1556(5.86)` | `0.0091` / `0.0008` / `0.0106` | `0.5461(+0.0037)` / `0.6219(+0.0653)` |
| `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge` | `tier1` | `2` / `49` | `0.9201(8.11)` / `1.0043(6.95)` / `1.0507(6.53)` / `1.0894(6.16)` | `n/a` | `insufficient_subgroup_companies` |
| `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge` | `h1` | `2` / `58` | `0.9247(8.66)` / `1.0280(7.03)` / `1.0765(6.53)` / `1.1229(6.16)` | `n/a` | `insufficient_subgroup_companies` |

*Why `TB`-OOF `HGB AUC` exceeds `CS`-OOF `HGB AUC` (`§2.3`):* Inside `TB`-OOF, the auxiliary tree is evaluated on **same-calendar-month** rows of held-out blocks across companies, letting macro-only `cell46` annual IMF steps separate `TW` vs. `US` at `0.9165–0.9714` (vs. `0.7651–0.8095` on `CS`-OOF). The 3 AI pooled entries stay sharply lower (`0.5564–0.6219` `TB`-OOF; `0.4102–0.4970` `CS`-OOF).

#### (d) `W1` Diagnostic 7 (`G1-25` `14 Yes / 10 No` Pre-Test Prior; `brier_score = None` per `Entry 314(4b)`)

| Evaluation Mode (`n = 24`) | `TP` / `FP` / `TN` / `FN` | Accuracy | `MCC` | Fisher Exact Two-Sided `p` |
|---|---|---|---|---|
| `h1_only_het_bh` | `1` / `13` / `9` / `1` | `0.4167` | `-0.0510` | `1.0000` |
| `h1_only_homo_bh` | `2` / `12` / `9` / `1` | `0.4583` | `+0.0639` | `1.0000` |
| `any_active_view_het_bh` | `2` / `12` / `8` / `2` | `0.4167` | `-0.0756` | `1.0000` |
| `any_active_view_homo_bh` | `3` / `11` / `8` / `2` | `0.4583` | `+0.0173` | `1.0000` |

#### (e) `inner_cv_kind`: `"tb"` (Purged Time-Block) vs. `"cs"` (Company-Split) Forward Holdout (`Q1_18 h = 1`, `<= 2015-12` `n = 15,657` → `2016-01..2018-12` `n = 4,560`, `Entry 320(1)`)

| Entry | `tb` `het` (`homo`) | `cs` `het` (`homo`) | `tb − cs` `het` (`homo`) | `tb` Selected (`n_p`, key hparams) | `cs` Selected (`n_p`, key hparams) |
|---|---|---|---|---|---|
| `cell46::joint_tw_us_primary::cell46_tanh_128` | `0.99405` (`0.96113`) | `0.90769` (`0.88292`) | **`+0.08636`** (`+0.07822`) | `8` (`1804`, `l2=0.1, τ_p=0.2, τ_f=0.5`) | `8` (`1804`, `l2=0.01, τ_p=0.3, τ_f=0.2`) |
| `cell46_bp::pooled_non_price_shared::bp_fs_gated_linear` | `0.99133` (`0.94313`) | `0.99015` (`0.94374`) | **`+0.00119`** (`-0.00062`) | `2` (`10`, `l2=0.01, τ_p=0.1, τ_f=0.15`) | `4` (`16`, `l2=0.01, τ_p=0.2, τ_f=0.3`) |
| `ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge` | `1.06936` (`1.00617`) | `1.02080` (`0.97816`) | **`+0.04856`** (`+0.02801`) | `5` (`44`, `l2=100.0`) | `8` (`62`, `l2=1.0`) |
| `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru` | `1.06505` (`1.00421`) | `0.77962` (`0.81170`) | **`+0.28543`** (`+0.19252`) | `5` (`418`, `l2=0.01`) | `8` (`496`, `l2=0.01`) |

*Recommendation:* Retain **`inner_cv_kind = "tb"`** (horizon-purged time-block inner CV). Company-split inner CV selected more features and weaker `L2` regularization because held-out companies shared calendar regimes, degrading forward `2016–2018` generalization sharply on both `cell46_tanh_128` (`-0.0864`) and `fs_causal_residual_gru` (`-0.2854`).

---

## 6. Verified Stage 6 Readiness & Completed Isolated `S1..S8` Dress Rehearsal (`HARD STOP` Before `freeze`)

All Stage 6 execution prerequisites from `§1–§5` are now **implemented, unit-tested, and end-to-end rehearsed strictly inside an isolated temporary repository built solely from open `Q1_18` data** (`data_origin = "SIMULATED_TIME_SHIFTED_FROM_OPEN_Q1_18_ONLY"`, `month_shift_applied = +72`, `16` pretend train companies + `14` pretend locked-test companies, compact rehearsal optimization `inner_maxiter=6, outer_maxiter=14`; **production `STAGE6_FIT_PARAMETERS_V1` untouched**):

1. **Completed fail-closed alignment, adapters, `2022-12` workspaces, & `S1..S8` orchestrator:** `stages/stage6_locked_test.py` (separate `aligned_locked_test/`, `n_q=128` CRPS, `ece_10_definition`, Option `1B` detail manifest hashing, corrected `dCor` fourth-root & `m95/w95` keys), `stages/stage6_tw_locked_detail_fetch.py` (`25/25` unit tests; `508` remaining breakdown events, `0` sent), `stages/stage6_model_adapters.py` (`_ensure_import_paths` spawn-stub guard), `3` separate `*_train_to_2022/` folders/files/tests (`Entry 316`), `stages/stage6_sequenced_opening.py` (one-quadrant-per-ledger-row guard, chained completion hashes, `_has_forbidden_dict_key` privacy check), and `run_data_pipeline.py` CLI wiring (`--stage stage6-tw-details` & `--stage stage6-sequenced`).
2. **Isolated `S1..S8` Dress Rehearsal Results (`stage6_preopening_rehearsal_and_pai_q1_18_summary.json`):**
   - Actions/steps executed (all exit `0`): `status -> freeze -> record-freeze -> S1_OPEN_Q2_18 -> S2_OPEN_Q4_18 -> S3_OPEN_Q3_18 -> S4_SCORE_2018_MODELS_ON_2023_ONWARD -> S5_OPEN_Q1_22_AND_FIT_2022_VARIANTS -> S6_OPEN_Q2_22 -> S7_OPEN_Q4_22 -> S8_OPEN_Q3_22`.
   - `all_steps_complete_verified = True`, `next_step_after_s8 = None`, `failed_attempts_count = 0`, `ledger_data_rows_in_temp_repo = 9` (`S4` added `0`).
   - `models_frozen_2018 = 20`, `models_refit_2022 = 20`, `verify_2018_identical_bytes = "20/20"`, `verify_2022_identical_bytes = "20/20"`, `distinct_artifact_dirs_verified = True`.
   - `s7_comparisons_count = 32` (`s7_all_ok_and_row_keys_equal = True`), `s8_comparisons_count = 20` (`s8_all_ok_and_row_keys_equal = True`), `privacy_leaks_detected = 0`, `real_opening_ledger_untouched = True`, `requests_sent = 0`.
3. **Final Pre-Run Gate (Waiting on Student per `Entry 318`):** All real seals remain **`100%` closed** (`opening_ledger.tsv = 10` lines, `aligned_locked_test/` and `stage6_locked_test/` do not exist, `0` HTTP requests). Awaiting explicit student confirmation of **(a)** green light to begin `freeze -> record-freeze -> S1..S8` (including the `~17`-minute `508`-request Option `1B` TWSE breakdown fetch inside `S1`), and **(b)** `inner_cv_kind = "tb"` (recommended by `§5.1(e)`).
