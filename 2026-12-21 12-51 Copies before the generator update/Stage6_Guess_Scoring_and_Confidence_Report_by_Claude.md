# Scoring of the student's guesses and model on the locked test, and the confidence the results support

**This is a report of the AI (Claude Fable 5.2 and, from 2026-12-21, Claude Opus 5.5, both in Claude Code), written by the program `Data pipeline/stages/stage6_guess_scoring_and_confidence.py` at the student's orders of 2026-12-20 and 2026-12-21. It is not the student's write-up.** Every number below is computed by that program from aggregate result files tracked in git (`Data pipeline/Replication snapshots/`); the program scores nothing again and opens no price, no company identifier and no model file. At the student's order the saved scoring is taken as correct unless evidence shows otherwise; section 9 lists the checks that were run and what they can and cannot show. What the results mean for the research question is the student's decision; where this report draws a reading, it says so.

## 0. Short answers

Each number is repeated with its table in the section named in brackets. A "gain" is a difference of two scores on identical rows, in log10 units per company-month; a "confidence" is one-sided and comes from the small-sample method of section 4.

**The primary result** (the comparison fixed before the test): companies of the locked test side, which no model was fitted on; predictions made in 2019-01 to 2026-10, each for the following month; models frozen on data up to 2018-12; Taiwan and US pooled. It holds 248 companies (233 Taiwan + 15 US), 20078 company-months and 94 months. Its Kish effective company count is 24.86, below the pre-test bar of 30, so every statement about it carries the label "not established for the frame" (the frame is the population of listed companies that the sample was drawn from). [4]

1. **Guess: the chosen real-economy and business measures are good predictors of the monthly highest and lowest price.** The test does not show it (verdicts of the two comparisons on the primary result: Cannot tell). The student's network with the 8 fixed measures scored -0.0442 relative to a reference that knows last month's price range and the company's size (density factor x0.903; 95% interval -0.1315 to +0.0430; confidence that the true gain is above zero 14.8%; 1 of 5 time blocks won), and +0.0132 relative to a constant that uses no price information (density factor x1.031; 95% interval -0.0254 to +0.0518; confidence 76.2%; 4 of 5 time blocks won). The smallest true gain that the test would have found with 80% probability is +0.1065 (first comparison) and +0.0471 (second); the one-sided 95% upper bounds of the true gain are +0.0275 and +0.0449. Both upper bounds lie above the smallest gain worth collecting that was fixed before the test (+0.0078 and +0.0084), so the test does not exclude a gain worth collecting either. [5.1]
2. **All comparisons that test the fixed measures** (2 sets of measures x 2 views x 6 evaluation sets x 2 questions = 48 comparisons): Cannot tell: 26; Exploratory signal (unadjusted): 8; No gain worth collecting: 2; Not a test of the measures (constant predictor): 12. The unadjusted signals lie on these kinds of evaluation set: Q2 (new companies, same years as the training data): 7; Q3 (training companies, later years): 1. None survives the control for multiple comparisons (Benjamini-Hochberg at 5%): the smallest one-sided p is 0.0057 and the Benjamini-Hochberg bar for the smallest p is 0.00104. [5.1]
3. **Past prices did show a gain on the same rows.** AI recurrent model (GRU) incl. past prices: +0.1091 (95% interval +0.0175 to +0.2007; confidence 98.5%). The student's own network, fed inputs that a selector chose from candidates that include past prices (the chosen inputs include last month's price range): +0.0595 (95% interval +0.0206 to +0.0984; confidence 99.3%); its gain comes from the width of the range (`w`: +0.0682) and not from where the range lies (`m`: -0.0087). These confidences are not adjusted for the number of entries compared. [4, 6.2]
4. **Among the entries that use no past prices, the student's 8 fixed measures scored highest on the primary result.** Paired differences to it on identical rows: Student's network + auto-selected non-price measures: -0.0738 (95% interval -0.1417 to -0.0060; confidence that it scores lower 98.2%); AI gated linear + auto-selected non-price measures: -0.1005 (95% interval -0.1786 to -0.0223; confidence that it scores lower 99.2%). [6.2]
5. **Guess: failure months are outliers, 10% of months or fewer.** Not decided by the saved results. The student defines a failure month as a month in which none of the selected measures was a useful or highly correlated predictor of the month's highest and lowest price (the student's words are quoted in section 5.2). The saved files hold a monthly score for each model and none for a single measure, so they give an upper bound only: the failure months are among the months in which the network with the 8 fixed measures scored below its reference. Those were 73 of 94 months (77.7%; 95% interval 63.9% to 87.2%) against the reference that knows last month's range, and 44 of 94 (46.8%; 35.7% to 58.2%) against the constant. On the same rows the 3 entries that use past prices scored below those references in 10 to 14 of 94 months and in 8 to 13 of 94 months. Over the 36 slots in which a fixed-measure model is not a constant predictor: Not decided by the saved results: 36. [5.2]
6. **Guess: the Yes/No prior over 24 measure families.** It can be checked on training data only (the locked test scored no single family). One month ahead, primary spread model, strict reading: right for 10 of 24 families; 1 of the 14 "Yes" reached "Gain shown" and 9 of the 10 "No" stayed without one. [5.3]
7. **The model.** (a) The model takes each measure as normally distributed around a stable baseline. Share of the company-months of the primary result in which a measure lies more than 3 baseline standard deviations from its baseline mean (counted without weights among the company-months that have a value of the measure): `imf_gov_debt_gdp` 37.3%; `imf_current_account_gdp` 12.0%; `home_m2_12m_pct` 1.5%. Independent draws from a normal distribution around the baseline would give about 0.27%; the largest share is about 138 times that. These measures have one value per home economy and month, which all companies of that economy share, so the company-months are not independent observations, and most of them belong to companies listed in Taiwan; the shares show how far a series moved from its baseline in the months of the test and are not a significance test (section 6.1). (b) In cross-validation on the training data the abnormal-value gate fired in 57.9% to 69.1% of the held-out company-months (8 measures, one month ahead; the gate's two thresholds were chosen by the fit), so the fitted model treated "abnormal" as a frequent state and not as an exception. (c) The network itself can learn: with other inputs it showed a gain (point 3). (d) Its stated uncertainty on the primary result, counted over company-months without weights: 95.6% of the observed `m` and 94.3% of the observed `w` fell inside its 95% intervals, which is close to calibrated. For the US companies alone, which carry 75.9% of the weight in the score: 94.0% and 88.1%, which points to overconfidence about `w` for them. (e) 3 of the 40 frozen models predict a constant: there the training procedure itself chose not to use the inputs. [6, 2.2]
8. **Evidence on the saved scoring and the training regime.** 11 of 12 consistency checks on the saved result files pass; not passing: interpreter of the live run as recorded in the roster lock. They can expose an inconsistency; they cannot prove the scoring program right. The saved confidences use the normal distribution and no control for multiple comparisons; over the 48 comparisons of point 2 they differ from the small-sample confidences of this report by at most 3.7 percentage points. [9] The saved 95% intervals are too narrow for so few effective companies and time blocks: for independent, normally distributed differences they would hold the true gain with probability 91.7% to 94.0% in the Taiwan + US cells where the company standard error is the larger one, and with 87.8% where the time-block standard error is; the intervals of this report hold it with 95.1% to 95.3% and with 95% under the same assumptions. [9.1]

## 1. What is predicted, and what the score means

- **Entry**: one company and one month. **Targets**: `m = 0.5 * ln(H * L / A^2)` (where the month's price range lies relative to the previous month's last price `A`; `H` and `L` are the month's highest and lowest price) and `w = ln(H / L)` (how wide the range is). Both are natural-log ratios without a currency. `ln(H / A) = m + w / 2` and `ln(L / A) = m - w / 2`, so a statement about `m` and `w` is a statement about the month's highest and lowest price. Point errors are given in log points x 100 ("pp": 1 pp = 0.01 natural-log units, close to 1% of the price).
- **Views**: `tier1` explains a month from measures of the same month (gap 0); `h1` predicts a month from what was available one month before (gap 1). In the `h1` view a row carries the month in which the prediction is made (`buy_month` in the pipeline) and the predicted month is the next one; in the `tier1` view it carries the predicted month.
- **Evaluation sets**: companies were split at random, inside strata, into a training side and a locked test side; months are cut at 2018-12 and, for the second round, at 2022-12. `Q1` = training companies up to the cutoff (all fitting and all design choices), `Q2` = test-side companies up to the cutoff, `Q3` = training companies after the cutoff, `Q4` = test-side companies after the cutoff; the suffix `_18` or `_22` names the cutoff.
- **Score** (the course's score): the mean log10 probability density that a model gave to the observed `(m, w)`, first averaged per company, then averaged over companies with weights 1 / (probability that the company was drawn). Higher is better. The density is a Student-t distribution for `m` times a hurdle log-normal distribution for `w` (a probability for `w = 0` and a log-normal distribution for `w > 0`).
- **Gain**: score of a model minus score of a reference **on the same rows**, in log10 units per company-month. `10^gain` is the factor on the geometric-mean probability density: +0.05 is x1.122, +0.10 is x1.259, -0.05 is x0.891, -0.10 is x0.794.
- **Spread models ("heads")**: every entry's predicted centre is scored under two models of the spread. `het_locked_d4c_uses_lag1_w_in_scale_only` (primary, fixed before the test): the spread of both targets depends on the company's price range of the previous month and on the company's size. `homo_no_lag` (companion): one constant spread; the spread then uses no price information.
- **Two references, two questions.** `null_ref`: constant centre, same spread model as the candidate. Under the primary spread model a gain over `null_ref` asks: *do the measures add anything once last month's range and the company's size are known?* The intercept-only reference has a constant centre and a constant spread; under the constant-spread model a gain over it asks: *do the measures beat a constant when the model and the reference use no price information?*
- **Smallest gain worth collecting** (fixed by Stage 5 before the test): 0.00780 (`h1`, primary), 0.00842 (`h1`, constant spread), 0.00895 (`tier1`, primary), 0.00933 (`tier1`, constant spread), all in log10 units per company-month.
- **Kish effective company count**: `(sum of weights)^2 / sum of squared weights`; the number of equally weighted companies that would give the same precision. Below 30 a result is labelled "not established for the frame".

## 2. The models and what was fed into them

10 roster entries were frozen on data up to 2018-12 and, in separate folders, fitted again on data up to 2022-12; each has one model per view, so 40 frozen models in all. Entries by recorded origin: `ai_comparison`: 4; `student_design`: 6.

### 2.1 Roster (model dictionary)

| Entry (code identifier) | Plain description | Group | Recorded origin | Input rule | Past prices among candidate inputs | Complexity rank (locked, ordinal) |
| :- | :- | :- | :- | :- | :- | :- |
| `ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge` | AI smoothed linear model (EWMA ridge), inputs incl. past prices (Taiwan + US) | Taiwan + US | `ai_comparison` | `ai_all_causal_candidates` | yes | 2 |
| `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru` | AI recurrent model (GRU), inputs incl. past prices (Taiwan + US) | Taiwan + US | `ai_comparison` | `ai_all_causal_candidates` | yes | 5 |
| `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge` | AI smoothed linear model (EWMA ridge), inputs incl. past prices (US only) | US only | `ai_comparison` | `ai_all_causal_candidates` | yes | 2 |
| `cell46::joint_tw_us_primary::cell46_tanh_128` | Student's network, student's 8 fixed measures (Taiwan + US) | Taiwan + US | `student_design` | `student_fixed_measures` | no | 4 |
| `cell46::us_adapted_primary::cell46_tanh_128` | Student's network, student's 14 fixed measures (US only) | US only | `student_design` | `student_fixed_measures` | no | 4 |
| `cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128` | Student's network, auto-selected inputs incl. past prices (Taiwan + US) | Taiwan + US | `student_design` | `best_practices_all_causal_candidates` | yes | 4 |
| `cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128` | Student's network, auto-selected non-price measures (Taiwan + US) | Taiwan + US | `student_design` | `best_practices_non_price_candidates` | no | 4 |
| `cell46_bp::pooled_non_price_shared::bp_fs_gated_linear` | AI gated linear model, auto-selected non-price measures (Taiwan + US) | Taiwan + US | `ai_comparison` | `best_practices_non_price_candidates` | no | 2 |
| `cell46_bp::us_sec_all_causal::bp_fs_cell46_tanh_128` | Student's network, auto-selected inputs incl. past prices (US only) | US only | `student_design` | `best_practices_all_causal_candidates` | yes | 4 |
| `cell46_bp::us_sec_non_price::bp_fs_cell46_tanh_128` | Student's network, auto-selected non-price measures (US only) | US only | `student_design` | `best_practices_non_price_candidates` | no | 4 |

Words in the entry names: "student's network" = the student's design, a gate for abnormal values followed by 128 hidden units with the hyperbolic-tangent activation (`tanh`) and 2 outputs; GRU = gated recurrent unit, a small recurrent network that reads the last months in order; EWMA = exponentially weighted moving average, a smoothed history of an input; ridge = linear regression with a penalty on large coefficients; "selector" = a program that chose the inputs on training data only. The complexity rank is an ordinal label fixed before the test (lower = simpler); it is not the parameter count, which stands in 2.2.

Rows copied by program, unchanged, from the model dictionary of `Data analysis/Stage5_Q1_18_Feature_Assessment_and_Stage6_Test_Roster.md` (its section 3.0; the parameter counts in its last column come from the cross-validation on the training data and can differ from the frozen models' counts in 2.2):

| Short Label | Exact Code `entry_id` | Author / Role (Stage 6 Status) | Plain-English Architecture | Input Information Set | Complexity Rank (`G1-19`) / Actual Params (`h=1 TB`) |
| :- | :- | :- | :- | :- | :- |
| **AI #3 (Transfer `h = 0/1`)** | `ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge` | AI best `h = 0` & transfer (**Active — Entry 9/10**) | Closed-form $L_2$ ridge on `[x_t, EWMA(0.50), EWMA(0.15)]` (`L = 6` mo) | Same clean **all-causal** fold-selected pool as AI #2 | Rank `2` / `31` avg (`h1 TB`) |
| **AI #2 (Flagship `h = 1`)** | `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru` | AI best `h = 1` model (**Active — Entry 8/10**) | Linear skip + compact `8`-unit gap-aware causal GRU (`L = 6` mo, decay $0.5^{\Delta t - 1}$) via `Option 2A` MLE | **All-causal** fold-selected (`TW + US`; zero `is_TW`) | Rank `5` / `361` avg (`h1 TB`) |
| **AI #4 (U.S.-Only Sibling)** | `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge` | AI best U.S.-only model (**Active — Entry 10/10**) | Closed-form $L_2$ ridge on `[x_t, EWMA(0.50), EWMA(0.15)]` (`L = 6` mo) | Clean **all-causal** U.S. SEC + macro + lag pool | Rank `2` / `58` avg (`h1 TB`) |
| **Student Primary (Pooled)** | `cell46::joint_tw_us_primary::cell46_tanh_128` | Student mitigated design (**Active — Entry 1/10**) | Abnormal-value gate → `128` `tanh` hidden units → `2` linear outputs $(\hat{m}, \hat{z})$ via `Option 2A` MLE | `8` pure **non-price** picks (`TW + US`), Stage 5 `W5_2004` + `robust_softsign` | Rank `4` / `2,060` avg (`h1 TB`) |
| **Student Primary (U.S.)** | `cell46::us_adapted_primary::cell46_tanh_128` | Student U.S.-adapted (**Active — Entry 2/10**) | Same `128 tanh` gated network | Same `8` + `6` U.S. SEC/real-income picks (`14` total, **non-price**) | Rank `4` / `3,986` weights |
| **Student BP (Pooled All-Causal)** | `cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128` | Student architecture + Stage 5 BP (**Active — Entry 5/10**) | Same `bp_fs_cell46_tanh_128` | Fold-selected clean **all-causal** (`lag1_w_gap`, `wg_svar`, `earnings_yield` skip; `TW + US`) | Rank `4` / `1,006` avg (`h1 TB`) |
| **Student BP (Pooled Non-Price)** | `cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128` | Student architecture + Stage 5 best practices (**Active — Entry 3/10**) | `empirical_rank` ECDF gate → `128 tanh` → `2` linear outputs via `Option 2A` MLE | Fold-selected clean **non-price** global macros (`TW + US`) | Rank `4` / `646` avg (`h1 TB`) |
| **AI #1 (Strict Comparable)** | `cell46_bp::pooled_non_price_shared::bp_fs_gated_linear` | AI apples-to-apples rival (**Active — Entry 7/10**) | `empirical_rank` ECDF abnormal gate → linear outputs $(\hat{m}, \hat{z})$ via `Option 2A` MLE | Strictly **non-price** fold-selected clean global macros (`TW + US`) | Rank `2` / `10` avg (`h1 TB`) |
| **Student BP (U.S. All-Causal)** | `cell46_bp::us_sec_all_causal::bp_fs_cell46_tanh_128` | Student architecture + Stage 5 BP (**Active — Entry 6/10**) | Same `bp_fs_cell46_tanh_128` | Fold-selected clean **all-causal** U.S. SEC + macro + lag pool | Rank `4` / `1,596` avg (`h1 TB`) |
| **Student BP (U.S. Non-Price)** | `cell46_bp::us_sec_non_price::bp_fs_cell46_tanh_128` | Student architecture + Stage 5 BP (**Active — Entry 4/10**) | Same `bp_fs_cell46_tanh_128` | Fold-selected clean **non-price** U.S. SEC + macro pool | Rank `4` / `1,262` avg (`h1 TB`) |

### 2.2 The frozen models

"Spread of predictions" is the standard deviation of the model's two outputs over its own training rows, as recorded when the model was frozen. **A model whose two spreads are below 1e-06 predicts the same pair of numbers for every row: it does not use its inputs.**

| Entry (code identifier) | View | Trained to | Inputs | Input features | Parameters | Training rows | Spread of predictions (m / ln w) | Uses its inputs? | Chosen hyperparameters |
| :- | :- | :- | :- | :- | :- | :- | :- | :- | :- |
| `ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge` | h1 | 2018-12 | 3 | `wg_svar`, `lag1_w_gap`, `epu_global_index` | 26 | 20349 | 1.14e-02 / 3.84e-01 | varies | `{"l2_weight_decay": 500.0}` |
| `ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge` | h1 | 2022-12 | 2 | `lag1_w_gap`, `earnings_yield` | 26 | 27055 | 2.91e-03 / 4.05e-01 | varies | `{"l2_weight_decay": 100.0}` |
| `ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge` | tier1 | 2018-12 | 3 | `lag1_w_gap`, `earnings_yield`, `wg_baa_aaa_spread` | 32 | 20349 | 1.75e-02 / 4.30e-01 | varies | `{"l2_weight_decay": 10.0}` |
| `ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge` | tier1 | 2022-12 | 3 | `wg_svar`, `lag1_w_gap`, `earnings_yield` | 32 | 27055 | 2.74e-02 / 4.57e-01 | varies | `{"l2_weight_decay": 10.0}` |
| `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru` | h1 | 2018-12 | 3 | `wg_svar`, `lag1_w_gap`, `epu_global_index` | 340 | 20349 | 9.96e-03 / 4.04e-01 | varies | `{"l2_weight_decay": 0.01}` |
| `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru` | h1 | 2022-12 | 2 | `lag1_w_gap`, `earnings_yield` | 340 | 27055 | 2.06e-03 / 4.09e-01 | varies | `{"l2_weight_decay": 0.01}` |
| `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru` | tier1 | 2018-12 | 3 | `lag1_w_gap`, `earnings_yield`, `wg_baa_aaa_spread` | 366 | 20349 | 1.26e-02 / 4.32e-01 | varies | `{"l2_weight_decay": 0.01}` |
| `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru` | tier1 | 2022-12 | 3 | `wg_svar`, `lag1_w_gap`, `earnings_yield` | 366 | 27055 | 2.27e-02 / 4.60e-01 | varies | `{"l2_weight_decay": 0.01}` |
| `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge` | h1 | 2018-12 | 6 | `lag1_w_gap`, `debt_ex_op_lease_to_assets_ex_rou`, `ecb_ciss_monthly`, `earnings_yield`, `real_2025_usd_dollar_volume`, `lag1_m_direction` | 68 | 4606 | 9.25e-03 / 4.25e-01 | varies | `{"l2_weight_decay": 100.0}` |
| `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge` | h1 | 2022-12 | 5 | `wg_baa_aaa_spread`, `lag1_w_gap`, `roa`, `cash_to_assets`, `gross_profitability` | 56 | 5974 | 1.02e-02 / 4.42e-01 | varies | `{"l2_weight_decay": 10.0}` |
| `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge` | tier1 | 2018-12 | 5 | `wg_baa_aaa_spread`, `lag1_w_gap`, `share_issuance_12m`, `asset_growth_12m`, `book_to_market` | 56 | 4606 | 2.57e-02 / 4.63e-01 | varies | `{"l2_weight_decay": 1.0}` |
| `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge` | tier1 | 2022-12 | 4 | `lag1_w_gap`, `earnings_yield`, `ecb_ciss_monthly`, `trailing_12m_div_yield` | 44 | 5974 | 3.00e-02 / 4.85e-01 | varies | `{"l2_weight_decay": 1.0}` |
| `cell46::joint_tw_us_primary::cell46_tanh_128` | h1 | 2018-12 | 8 | `imf_real_gdp_growth`, `home_m2_12m_pct`, `home_cb_balance_sheet_12m_pct`, `imf_gov_revenue_gdp`, `imf_gov_balance_gdp`, `imf_gov_debt_gdp`, `imf_current_account_gdp`, `share_issuance_12m` | 2188 | 20349 | 3.72e-03 / 1.48e-01 | varies | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 0.1, "tau_frac": 0.2, "tau_p": 0.05}` |
| `cell46::joint_tw_us_primary::cell46_tanh_128` | h1 | 2022-12 | 8 | `imf_real_gdp_growth`, `home_m2_12m_pct`, `home_cb_balance_sheet_12m_pct`, `imf_gov_revenue_gdp`, `imf_gov_balance_gdp`, `imf_gov_debt_gdp`, `imf_current_account_gdp`, `share_issuance_12m` | 2188 | 27055 | 1.60e-12 / 2.53e-11 | **constant** | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 1.0, "tau_frac": 0.2, "tau_p": 0.05}` |
| `cell46::joint_tw_us_primary::cell46_tanh_128` | tier1 | 2018-12 | 8 | `imf_real_gdp_growth`, `home_m2_12m_pct`, `home_cb_balance_sheet_12m_pct`, `imf_gov_revenue_gdp`, `imf_gov_balance_gdp`, `imf_gov_debt_gdp`, `imf_current_account_gdp`, `share_issuance_12m` | 2188 | 20349 | 1.85e-03 / 1.47e-01 | varies | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 0.1, "tau_frac": 0.2, "tau_p": 0.05}` |
| `cell46::joint_tw_us_primary::cell46_tanh_128` | tier1 | 2022-12 | 8 | `imf_real_gdp_growth`, `home_m2_12m_pct`, `home_cb_balance_sheet_12m_pct`, `imf_gov_revenue_gdp`, `imf_gov_balance_gdp`, `imf_gov_debt_gdp`, `imf_current_account_gdp`, `share_issuance_12m` | 2188 | 27055 | 1.25e-03 / 1.15e-01 | varies | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 0.1, "tau_frac": 0.5, "tau_p": 0.2}` |
| `cell46::us_adapted_primary::cell46_tanh_128` | h1 | 2018-12 | 14 | `imf_real_gdp_growth`, `home_m2_12m_pct`, `home_cb_balance_sheet_12m_pct`, `imf_gov_revenue_gdp`, `imf_gov_balance_gdp`, `imf_gov_debt_gdp`, `imf_current_account_gdp`, `share_issuance_12m`, `us_rdpi_12m_pct`, `operating_margin`, `gross_profitability`, `debt_to_assets`, `net_debt_to_assets`, `cash_to_assets` | 3986 | 4606 | 1.18e-10 / 8.53e-10 | **constant** | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 1.0, "tau_frac": 0.5, "tau_p": 0.05}` |
| `cell46::us_adapted_primary::cell46_tanh_128` | h1 | 2022-12 | 14 | `imf_real_gdp_growth`, `home_m2_12m_pct`, `home_cb_balance_sheet_12m_pct`, `imf_gov_revenue_gdp`, `imf_gov_balance_gdp`, `imf_gov_debt_gdp`, `imf_current_account_gdp`, `share_issuance_12m`, `us_rdpi_12m_pct`, `operating_margin`, `gross_profitability`, `debt_to_assets`, `net_debt_to_assets`, `cash_to_assets` | 3986 | 5974 | 3.62e-03 / 2.56e-01 | varies | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 0.1, "tau_frac": 0.5, "tau_p": 0.3}` |
| `cell46::us_adapted_primary::cell46_tanh_128` | tier1 | 2018-12 | 14 | `imf_real_gdp_growth`, `home_m2_12m_pct`, `home_cb_balance_sheet_12m_pct`, `imf_gov_revenue_gdp`, `imf_gov_balance_gdp`, `imf_gov_debt_gdp`, `imf_current_account_gdp`, `share_issuance_12m`, `us_rdpi_12m_pct`, `operating_margin`, `gross_profitability`, `debt_to_assets`, `net_debt_to_assets`, `cash_to_assets` | 3986 | 4606 | 1.81e-03 / 2.68e-01 | varies | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 0.1, "tau_frac": 0.5, "tau_p": 0.05}` |
| `cell46::us_adapted_primary::cell46_tanh_128` | tier1 | 2022-12 | 14 | `imf_real_gdp_growth`, `home_m2_12m_pct`, `home_cb_balance_sheet_12m_pct`, `imf_gov_revenue_gdp`, `imf_gov_balance_gdp`, `imf_gov_debt_gdp`, `imf_current_account_gdp`, `share_issuance_12m`, `us_rdpi_12m_pct`, `operating_margin`, `gross_profitability`, `debt_to_assets`, `net_debt_to_assets`, `cash_to_assets` | 3986 | 5974 | 2.13e-03 / 2.81e-01 | varies | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 0.1, "tau_frac": 0.5, "tau_p": 0.05}` |
| `cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128` | h1 | 2018-12 | 3 | `wg_svar`, `lag1_w_gap`, `epu_global_index` | 903 | 20349 | 7.03e-03 / 3.59e-01 | varies | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 0.01, "tau_frac": 0.15, "tau_p": 0.2}` |
| `cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128` | h1 | 2022-12 | 2 | `lag1_w_gap`, `earnings_yield` | 902 | 27055 | 9.13e-04 / 3.29e-01 | varies | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 0.1, "tau_frac": 0.15, "tau_p": 0.2}` |
| `cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128` | tier1 | 2018-12 | 3 | `lag1_w_gap`, `earnings_yield`, `wg_baa_aaa_spread` | 1031 | 20349 | 6.13e-03 / 4.00e-01 | varies | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 0.01, "tau_frac": 0.15, "tau_p": 0.1}` |
| `cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128` | tier1 | 2022-12 | 3 | `wg_svar`, `lag1_w_gap`, `earnings_yield` | 1031 | 27055 | 1.24e-02 / 3.93e-01 | varies | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 0.1, "tau_frac": 0.15, "tau_p": 0.2}` |
| `cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128` | h1 | 2018-12 | 3 | `wg_baa_aaa_spread`, `epu_global_index`, `ecb_ciss_monthly` | 775 | 20349 | 9.11e-03 / 2.05e-01 | varies | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 0.01, "tau_frac": 0.15, "tau_p": 0.3}` |
| `cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128` | h1 | 2022-12 | 1 | `wg_baa_aaa_spread` | 517 | 27055 | 6.92e-12 / 2.00e-12 | **constant** | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 1.0, "tau_frac": 0.15, "tau_p": 0.1}` |
| `cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128` | tier1 | 2018-12 | 2 | `wg_baa_aaa_spread`, `home_10y_yield` | 774 | 20349 | 2.49e-03 / 2.20e-01 | varies | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 0.01, "tau_frac": 0.15, "tau_p": 0.3}` |
| `cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128` | tier1 | 2022-12 | 1 | `wg_baa_aaa_spread` | 517 | 27055 | 2.56e-03 / 1.38e-01 | varies | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 0.01, "tau_frac": 0.15, "tau_p": 0.3}` |
| `cell46_bp::pooled_non_price_shared::bp_fs_gated_linear` | h1 | 2018-12 | 3 | `wg_baa_aaa_spread`, `epu_global_index`, `ecb_ciss_monthly` | 13 | 20349 | 5.05e-03 / 1.95e-01 | varies | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 0.01, "tau_frac": 0.15, "tau_p": 0.3}` |
| `cell46_bp::pooled_non_price_shared::bp_fs_gated_linear` | h1 | 2022-12 | 1 | `wg_baa_aaa_spread` | 7 | 27055 | 4.63e-03 / 1.19e-01 | varies | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 0.01, "tau_frac": 0.15, "tau_p": 0.3}` |
| `cell46_bp::pooled_non_price_shared::bp_fs_gated_linear` | tier1 | 2018-12 | 2 | `wg_baa_aaa_spread`, `home_10y_yield` | 12 | 20349 | 3.15e-03 / 2.23e-01 | varies | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 0.01, "tau_frac": 0.15, "tau_p": 0.1}` |
| `cell46_bp::pooled_non_price_shared::bp_fs_gated_linear` | tier1 | 2022-12 | 1 | `wg_baa_aaa_spread` | 7 | 27055 | 2.53e-03 / 1.42e-01 | varies | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 0.01, "tau_frac": 0.15, "tau_p": 0.3}` |
| `cell46_bp::us_sec_all_causal::bp_fs_cell46_tanh_128` | h1 | 2018-12 | 6 | `lag1_w_gap`, `debt_ex_op_lease_to_assets_ex_rou`, `ecb_ciss_monthly`, `earnings_yield`, `real_2025_usd_dollar_volume`, `lag1_m_direction` | 1802 | 4606 | 1.91e-03 / 3.81e-01 | varies | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 0.1, "tau_frac": 0.15, "tau_p": 0.3}` |
| `cell46_bp::us_sec_all_causal::bp_fs_cell46_tanh_128` | h1 | 2022-12 | 5 | `wg_baa_aaa_spread`, `lag1_w_gap`, `roa`, `cash_to_assets`, `gross_profitability` | 1545 | 5974 | 1.79e-03 / 3.77e-01 | varies | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 0.1, "tau_frac": 0.15, "tau_p": 0.2}` |
| `cell46_bp::us_sec_all_causal::bp_fs_cell46_tanh_128` | tier1 | 2018-12 | 5 | `wg_baa_aaa_spread`, `lag1_w_gap`, `share_issuance_12m`, `asset_growth_12m`, `book_to_market` | 1545 | 4606 | 3.17e-03 / 3.97e-01 | varies | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 0.1, "tau_frac": 0.15, "tau_p": 0.2}` |
| `cell46_bp::us_sec_all_causal::bp_fs_cell46_tanh_128` | tier1 | 2022-12 | 4 | `lag1_w_gap`, `earnings_yield`, `ecb_ciss_monthly`, `trailing_12m_div_yield` | 1288 | 5974 | 5.53e-03 / 4.28e-01 | varies | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 0.1, "tau_frac": 0.15, "tau_p": 0.2}` |
| `cell46_bp::us_sec_non_price::bp_fs_cell46_tanh_128` | h1 | 2018-12 | 3 | `roa`, `ecb_ciss_monthly`, `debt_ex_op_lease_to_assets_ex_rou` | 1031 | 4606 | 1.98e-03 / 2.93e-01 | varies | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 0.01, "tau_frac": 0.15, "tau_p": 0.2}` |
| `cell46_bp::us_sec_non_price::bp_fs_cell46_tanh_128` | h1 | 2022-12 | 6 | `wg_baa_aaa_spread`, `roa`, `cash_to_assets`, `ecb_ciss_monthly`, `gross_profitability`, `operating_margin` | 1674 | 5974 | 9.92e-04 / 2.68e-01 | varies | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 0.1, "tau_frac": 0.3, "tau_p": 0.2}` |
| `cell46_bp::us_sec_non_price::bp_fs_cell46_tanh_128` | tier1 | 2018-12 | 5 | `wg_baa_aaa_spread`, `share_issuance_12m`, `cash_to_assets`, `asset_growth_12m`, `debt_ex_op_lease_to_assets_ex_rou` | 1545 | 4606 | 5.38e-03 / 3.12e-01 | varies | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 0.01, "tau_frac": 0.15, "tau_p": 0.3}` |
| `cell46_bp::us_sec_non_price::bp_fs_cell46_tanh_128` | tier1 | 2022-12 | 5 | `roa`, `cash_to_assets`, `ecb_ciss_monthly`, `gross_profitability`, `roe` | 1545 | 5974 | 5.13e-03 / 2.89e-01 | varies | `{"inner_cv_search_mode": "factored_gate_then_l2", "l2_weight_decay": 0.1, "tau_frac": 0.15, "tau_p": 0.1}` |

**3 of the 40 frozen models are constant predictors:** `cell46::joint_tw_us_primary::cell46_tanh_128` (h1, trained to 2022-12); `cell46::us_adapted_primary::cell46_tanh_128` (h1, trained to 2018-12); `cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128` (h1, trained to 2022-12). Their test scores compare one constant with another and say nothing about the listed inputs.

How they came about, as far as the saved files show: the search over hyperparameters on the training data chose the weight penalty `l2_weight_decay` = 1.00 for 3 of the 24 frozen models of the student's network, the largest value chosen for that network, and 3 of those 3 are constant predictors (of the 3 constant predictors, 3 are models of the student's network). So for these models the inner validation on the training data preferred shrinking the network to a constant over using the inputs.

### 2.3 Feature dictionary

| Feature (code identifier) | Among the student's 8 fixed measures (Taiwan + US) | Among the student's 14 fixed measures (US) | Short meaning (this module) |
| :- | :- | :- | :- |
| `home_cb_balance_sheet_12m_pct` | yes | yes | 12-month growth of the home central bank's balance sheet, % |
| `home_m2_12m_pct` | yes | yes | 12-month growth of the home economy's broad money supply M2, % |
| `imf_current_account_gdp` | yes | yes | current-account balance, % of GDP (annual, IMF) |
| `imf_gov_balance_gdp` | yes | yes | general government surplus (+) or deficit (-), % of GDP (annual, IMF) |
| `imf_gov_debt_gdp` | yes | yes | general government gross debt, % of GDP (annual, IMF) |
| `imf_gov_revenue_gdp` | yes | yes | general government revenue, % of GDP (annual, IMF) |
| `imf_real_gdp_growth` | yes | yes | real (inflation-adjusted) GDP growth of the home economy, % per year (annual, IMF) |
| `share_issuance_12m` | yes | yes | 12-month log change of the company's shares outstanding (issuance +, buybacks -) |
| `cash_to_assets` | no | yes | cash and equivalents / total assets |
| `debt_to_assets` | no | yes | total debt / total assets |
| `gross_profitability` | no | yes | gross profit / total assets, trailing 12 months |
| `net_debt_to_assets` | no | yes | (total debt - cash) / total assets |
| `operating_margin` | no | yes | operating income / revenue, trailing 12 months |
| `us_rdpi_12m_pct` | no | yes | 12-month growth of US real disposable personal income, % |
| `asset_growth_12m` | no | no | 12-month growth of total assets |
| `book_to_market` | no | no | book equity / market value (contains the price) |
| `debt_ex_op_lease_to_assets_ex_rou` | no | no | debt without operating leases / assets without lease assets |
| `earnings_yield` | no | no | trailing 12-month earnings / price (contains the price) |
| `ecb_ciss_monthly` | no | no | ECB composite indicator of systemic financial stress, 0 to 1 |
| `epu_global_index` | no | no | global economic policy uncertainty index (news based) |
| `home_10y_yield` | no | no | 10-year government bond yield of the home economy, % |
| `lag1_m_direction` | no | no | the company's own `m` of the previous month: where its price range lay relative to the close before (a past-price input) |
| `lag1_w_gap` | no | no | the company's own price range of the previous month, ln(high/low) (a past-price input) |
| `real_2025_usd_dollar_volume` | no | no | the month's traded value (dollar volume) in constant 2025 US dollars (contains the price) |
| `roa` | no | no | net income / total assets |
| `roe` | no | no | net income / equity |
| `trailing_12m_div_yield` | no | no | trailing 12-month dividends / price (contains the price) |
| `wg_baa_aaa_spread` | no | no | Baa minus Aaa corporate bond yield spread, percentage points |
| `wg_svar` | no | no | US stock-market variance of daily returns in the month (computed from market prices) |

Rows copied by program, unchanged, from the feature dictionary of `Data analysis/Stage5_Q1_18_Feature_Assessment_and_Stage6_Test_Roster.md` (its section 2.0: unit, public source, update frequency, market coverage and the transform applied before modelling). "Within-eco `W5_2004` z-score" means: the value minus the mean, divided by the standard deviation, both taken over 2004-01 up to the training cutoff inside the company's home economy.

| Code Column | Plain-English Meaning | Unit | Public Source | Frequency | Coverage | Locked Stage 5 Transform |
| :- | :- | :- | :- | :- | :- | :- |
| `home_cb_balance_sheet_12m_pct` | 12-month % growth in the home central bank's balance sheet (Fed H.4.1 total assets for U.S.; CBC reserve money/assets for Taiwan) | `%` (12m change) | Fed Board H.4.1 / Taiwan CBC `EF01M01en` | Monthly | `TW + US` | Within-eco `W5_2004` z-score (unsmoothed) |
| `home_m2_12m_pct` | 12-month % growth in home broad money supply (`M2`; Reg-D-break-free continuous series) | `%` (12m change) | Fed Board H.6 / Taiwan CBC | Monthly | `TW + US` | Within-eco `W5_2004` z-score + `robust_softsign` (`Option M-A`) |
| `imf_current_account_gdp` | Current-account balance (trade + income flows) divided by GDP | `% of GDP` | IMF `WEO` | Annual | `TW + US` | Within-eco `W5_2004` z-score (unsmoothed; annual step) |
| `imf_gov_balance_gdp` | General government net lending/borrowing (surplus > 0, deficit < 0) divided by GDP | `% of GDP` | IMF `WEO` | Annual | `TW + US` | Within-eco `W5_2004` z-score (unsmoothed; annual step) |
| `imf_gov_debt_gdp` | General government gross debt divided by nominal GDP | `% of GDP` | IMF World Economic Outlook (`WEO`) | Annual | `TW + US` | Within-eco `W5_2004` z-score (unsmoothed; annual step) |
| `imf_gov_revenue_gdp` | General government revenue divided by nominal GDP | `% of GDP` | IMF `WEO` | Annual | `TW + US` | Within-eco `W5_2004` z-score (unsmoothed; annual step) |
| `imf_real_gdp_growth` | Real (inflation-adjusted) annual GDP growth (**registered Negative Control `C1`**) | `%` (annual YoY) | IMF `WEO` | Annual | `TW + US` | Within-eco `W5_2004` z-score (unsmoothed; annual step) |
| `share_issuance_12m` | Net 12-month natural-log change in split-adjusted shares outstanding (positive = dilution/issuance; negative = buybacks) | Log ratio (`ln(S_t/S_{t-12})`) | SEC XBRL + Alpha Vantage splits / TWSE `FMSRFK` + `TWT49U` | Monthly/Quarterly | `TW + US` | Fold `robust_softsign` |
| `cash_to_assets` | Cash and equivalents divided by total assets | Ratio | SEC EDGAR `companyfacts` | Quarterly PIT-filed | `US` only | Fold `robust_softsign` |
| `debt_to_assets` | Total debt divided by total assets (raw accounting definition) | Ratio | SEC EDGAR `companyfacts` | Quarterly PIT-filed | `US` only | Fold `robust_softsign` (collinear with `net_debt`, `cash`) |
| `gross_profitability` | Trailing 12m gross profit divided by total assets (Novy-Marx quality measure) | Ratio | SEC EDGAR `companyfacts` | Quarterly PIT-filed | `US` only | Fold `robust_softsign` |
| `net_debt_to_assets` | `(total debt - cash) / total assets` (**exact identity `debt_to_assets - cash_to_assets`**) | Ratio | SEC EDGAR `companyfacts` | Quarterly PIT-filed | `US` only | Fold `robust_softsign` (banned in clean AI pool) |
| `operating_margin` | Trailing 12m operating income divided by trailing 12m revenue | Ratio (`-10..+1` tail) | SEC EDGAR `companyfacts` (`10-K/10-Q`) | Quarterly PIT-filed | `US` only | Fold `robust_softsign` |
| `us_rdpi_12m_pct` | 12-month % growth in U.S. real disposable personal income (chained-2017 USD) | `%` (12m change) | BEA / FRED (`A067RX-M`) | Monthly | `US` only | Within-eco `W5_2004` z-score (unsmoothed) |
| `debt_ex_op_lease_to_assets_ex_rou` | Non-lease debt divided by assets excluding ASC 842 right-of-use lease assets | Ratio | SEC EDGAR `companyfacts` | Quarterly PIT-filed | `US` only | Fold `robust_softsign` (AI clean leverage replacement) |
| `earnings_yield` | Trailing 12m earnings divided by price (`EPS / P`; TWSE blanks `EPS <= 0` = `MNAR`) | Ratio | TWSE `BWIBBU_d` / SEC+AV | Monthly | `TW + US` | `NL-H2 pw_lin_iso` linear-skip (`f_nl(X_sym) + β·ne`) |
| `ecb_ciss_monthly` | ECB Composite Indicator of Systemic Stress (global/European financial stress composite; identical calendar value across all stocks) | Index `[0, 1]` | ECB SDMX | Monthly | Global (`TW + US`) | Global `W5_2004` z-score (unsmoothed) |
| `epu_global_index` | Global Economic Policy Uncertainty news-based index | Index level | Baker–Bloom–Davis | Monthly | Global (`TW + US`) | Global `W5_2004` z-score + `robust_softsign` (`Option M-A`) |
| `lag1_w_gap` | Prior month's log high–low price swing $w_{t-1}$ (**registered Positive Control `C3`**) | Natural-log spread | TWSE `FMSRFK` / Alpha Vantage | Monthly | `TW + US` | Fold `robust_softsign` (price-lag; excluded from zero-price) |
| `roa` / `roe` | Return on assets (`net_income / assets`) / return on equity (`net_income / equity`) | Ratio | SEC EDGAR `companyfacts` | Quarterly PIT-filed | `US` only | Fold `robust_softsign` |
| `trailing_12m_div_yield` | Trailing 12-month cash dividends divided by current price | Ratio (`0..1+`) | TWSE `BWIBBU_d`/events & Alpha Vantage | Monthly | `TW + US` | Fold `robust_softsign` |
| `wg_baa_aaa_spread` | Moody's Baa minus Aaa corporate bond yield spread (credit risk premium) | `% pts` (yield diff) | Welch–Goyal dataset | Monthly | Global (`TW + US`) | Global `W5_2004` z-score (unsmoothed) |
| `wg_svar` | Monthly U.S. stock-market realized daily return variance (Welch–Goyal `svar`) | Variance (`r^2`) | Welch–Goyal dataset | Monthly | Global (`TW + US`) | Global `W5_2004` z-score (unsmoothed) |

The Stage 5 dictionary holds no row for: `asset_growth_12m`, `book_to_market`, `home_10y_yield`, `lag1_m_direction`, `real_2025_usd_dollar_volume`. For these only the short meaning above is given; source, frequency and transform were not copied and are not asserted here.

Abbreviations inside the copied rows (glosses of the AI): PIT = point in time (the value as it was filed at the time); MLE = maximum likelihood estimation; `Option 2A` = the probability density of section 1; `W5_2004` = the baseline window from 2004-01 up to the training cutoff; `robust_softsign(x)` = `u / (1 + |u|)` with `u = (x - training median) / (1.349 x training interquartile range)`, which bounds extreme values; ECDF = empirical cumulative distribution function; `is_TW` = an indicator of the Taiwan market, which no model may use; `Suite 10C` = a Stage 5 check that predictions do not reveal the market; BP = best practices; TB = cross-validation by time blocks; `h = 1` or `h1` = one month ahead; `TW` = Taiwan; AV = Alpha Vantage; TWSE = Taiwan Stock Exchange; CBC = Taiwan's central bank; SEC EDGAR = the filing system of the US Securities and Exchange Commission; BEA = US Bureau of Economic Analysis; FRED = the data service of the Federal Reserve Bank of St. Louis; IMF WEO = the International Monetary Fund's World Economic Outlook; PCPS = the IMF's Primary Commodity Price System; ECB = European Central Bank; MNAR = missing not at random; ASC 842 = the US accounting standard for leases.

### 2.4 Fitting again on data up to 2022-12

Features dropped and added by the entries that select their own features (the fixed-measure entries keep theirs by the student's ruling):

| Entry | View | Inputs 2018 -> 2022 | Dropped | Added |
| :- | :- | :- | :- | :- |
| `ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge` | h1 | 3 -> 2 | `wg_svar`, `epu_global_index` | `earnings_yield` |
| `ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge` | tier1 | 3 -> 3 | `wg_baa_aaa_spread` | `wg_svar` |
| `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru` | h1 | 3 -> 2 | `wg_svar`, `epu_global_index` | `earnings_yield` |
| `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru` | tier1 | 3 -> 3 | `wg_baa_aaa_spread` | `wg_svar` |
| `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge` | h1 | 6 -> 5 | `debt_ex_op_lease_to_assets_ex_rou`, `ecb_ciss_monthly`, `earnings_yield`, `real_2025_usd_dollar_volume`, `lag1_m_direction` | `wg_baa_aaa_spread`, `roa`, `cash_to_assets`, `gross_profitability` |
| `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge` | tier1 | 5 -> 4 | `wg_baa_aaa_spread`, `share_issuance_12m`, `asset_growth_12m`, `book_to_market` | `earnings_yield`, `ecb_ciss_monthly`, `trailing_12m_div_yield` |
| `cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128` | h1 | 3 -> 2 | `wg_svar`, `epu_global_index` | `earnings_yield` |
| `cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128` | tier1 | 3 -> 3 | `wg_baa_aaa_spread` | `wg_svar` |
| `cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128` | h1 | 3 -> 1 | `epu_global_index`, `ecb_ciss_monthly` | none |
| `cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128` | tier1 | 2 -> 1 | `home_10y_yield` | none |
| `cell46_bp::pooled_non_price_shared::bp_fs_gated_linear` | h1 | 3 -> 1 | `epu_global_index`, `ecb_ciss_monthly` | none |
| `cell46_bp::pooled_non_price_shared::bp_fs_gated_linear` | tier1 | 2 -> 1 | `home_10y_yield` | none |
| `cell46_bp::us_sec_all_causal::bp_fs_cell46_tanh_128` | h1 | 6 -> 5 | `debt_ex_op_lease_to_assets_ex_rou`, `ecb_ciss_monthly`, `earnings_yield`, `real_2025_usd_dollar_volume`, `lag1_m_direction` | `wg_baa_aaa_spread`, `roa`, `cash_to_assets`, `gross_profitability` |
| `cell46_bp::us_sec_all_causal::bp_fs_cell46_tanh_128` | tier1 | 5 -> 4 | `wg_baa_aaa_spread`, `share_issuance_12m`, `asset_growth_12m`, `book_to_market` | `earnings_yield`, `ecb_ciss_monthly`, `trailing_12m_div_yield` |
| `cell46_bp::us_sec_non_price::bp_fs_cell46_tanh_128` | h1 | 3 -> 6 | `debt_ex_op_lease_to_assets_ex_rou` | `wg_baa_aaa_spread`, `cash_to_assets`, `gross_profitability`, `operating_margin` |
| `cell46_bp::us_sec_non_price::bp_fs_cell46_tanh_128` | tier1 | 5 -> 5 | `wg_baa_aaa_spread`, `share_issuance_12m`, `asset_growth_12m`, `debt_ex_op_lease_to_assets_ex_rou` | `roa`, `ecb_ciss_monthly`, `gross_profitability`, `roe` |

## 3. Which numbers can be compared with which

An **evaluation cell** is one opening step, one evaluation set, one view, one Taiwan subset, one group and one spread model; inside a cell every entry is scored on the same rows of the same companies (checked: section 9).

| Comparison | Comparable? | Why |
| :- | :- | :- |
| Two entries inside one cell | **Yes**: raw scores, gains and paired differences | Same rows, same companies, same weights. |
| An entry whose inputs include past prices against an entry with non-price inputs, inside one cell | **Yes as scores; they answer different questions** | The scores are of the same outcomes. The entries differ in the information they may use, so a difference between them shows what past prices add; it is not a contest between model designs. |
| The same entry in two evaluation sets (raw score) | **No** | The rows differ. The reference that uses no measure scores 0.8990 on Q2_18 and 0.5607 on Q4_18 (`h1`, Taiwan + US, primary spread model): a raw score mostly shows how calm the months of the set were. |
| The same entry in two evaluation sets (gain over the reference of each set) | **Partly**: same unit, different question | A gain is measured against the same kind of reference on each set's own rows. It still depends on the set: Q2 holds new companies in the training years, Q4 new companies in later years, Q3 training companies in later years. |
| Taiwan + US group against US-only group | **No** | Different companies and weights. The US part of a pooled model's score is a slice of a model trained on both markets, not a US-only model; that both hold the same number of US companies does not make the rows identical (not verified). |
| Model frozen at 2018-12 against the model fitted again to 2022-12 | **Only on identical rows** | Steps S7 and S8 score both on the same rows after 2022-12 (years 2023 to 2026); row-key hashes equal: section 9. Scores of the 2018 model on its rows after 2018-12 (years 2019 to 2026) are not comparable with scores of the 2022 model on the rows after 2022-12. |
| `tier1` against `h1` | **No** | Different information (same month against one month earlier) and different rows. A difference between them is a difference between explaining and predicting, not between models. |
| Primary spread model against constant spread, same entry and rows | **Numerically yes, as a test of the measures no** | Both are log10 densities of the same outcomes. Their difference measures what last month's range and the company's size add to the spread, which every entry and the reference get alike. |
| Score against point errors, interval coverage or direction skill | **No** | They measure different properties (whole distribution, centre only, interval width, sign only) and cannot be converted into each other. Point errors of the references were not saved, so point-error skill over a reference cannot be stated. |
| Cross-validation on the training data against the locked test | **Loosely**: sign and size of the gain only | Cross-validation fits a model per fold on training companies; the test scores one frozen model on other rows. Design choices were made on the training data, so its gains lean optimistic. |
| Cells with a Kish effective company count below 30 | **Comparable, but "not established for the frame"** | Too few effective companies to generalize to all listed companies; this holds for every cell of new companies in this test. |

**The most comparable metric the saved results allow** is therefore the paired gain over a reference on identical rows, with its interval; across cells it can be read beside the gain of the best entry of the same cell.

## 4. Scores in comparable terms

How the uncertainty is computed (the AI's method; the saved results use the normal distribution on the larger of two standard errors). Two standard errors are saved with every paired difference: one from the spread between companies, one from the spread between 5 blocks of months. Here each gets a Student-t reference with its own degrees of freedom (company standard error: the effective number of weighted terms minus 1; time-block standard error: 5 blocks, so 4), and the less certain of the two is reported. In a cell that pools Taiwan and US companies the saved company standard error is first multiplied by a factor slightly above 1, because its formula is expected to come out too small when a few companies carry much of the weight; the factor is 1 in a US-only cell (section 9.1 gives the factor of every cell and how well the resulting intervals hold their stated 95%). "Confidence gain > 0" is the one-sided confidence that the true gain is above zero; "smallest detectable gain" is the true gain that a one-sided 5% test would have found with 80% probability.

**The primary result: new companies, predictions made from 2019-01 to 2026-10, each for the following month, models frozen at 2018-12, Taiwan + US. Spread model: primary spread model (spread uses last month's price range and company size). Reference: `null_ref`, score 0.5607.** Companies: 248 (233 Taiwan + 15 US); company-months: 20078; Kish effective company count: 24.86 ("not established for the frame"); the US companies carry 75.9% of the weight; degrees of freedom used for the company standard error: 14.2 (exact value if every company of a market had the same weight and the same variance: 14.3); factor on the saved company standard error: 1.030.

| Entry | Past prices among inputs | Parameters | Score | Gain over the reference | Density factor | 95% interval of the gain | Confidence gain > 0 | Time blocks won | Smallest detectable gain | Gain from m / from w | Gain in Taiwan / in US |
| :- | :- | :- | :- | :- | :- | :- | :- | :- | :- | :- | :- |
| AI recurrent model (GRU) incl. past prices | yes | 340 | 0.6698 | +0.1091 | x1.286 | +0.0175 to +0.2007 | 98.5% | 4 of 5 | +0.1012 | -0.0075 / +0.1166 | +0.0694 / +0.1217 |
| AI smoothed linear model incl. past prices | yes | 26 | 0.6485 | +0.0878 | x1.224 | +0.0160 to +0.1597 | 98.6% | 5 of 5 | +0.0874 | -0.0143 / +0.1022 | +0.0551 / +0.0982 |
| Student's network + auto-selected inputs incl. past prices | yes | 903 | 0.6202 | +0.0595 | x1.147 | +0.0206 to +0.0984 | 99.3% | 5 of 5 | +0.0445 | -0.0087 / +0.0682 | +0.0445 / +0.0642 |
| Student's network + 8 fixed measures | no | 2188 | 0.5165 | -0.0442 | x0.903 | -0.1315 to +0.0430 | 14.8% | 1 of 5 | +0.1065 | +0.0011 / -0.0453 | -0.0012 / -0.0579 |
| Student's network + auto-selected non-price measures | no | 775 | 0.4426 | -0.1181 | x0.762 | -0.2505 to +0.0144 | 3.8% | 0 of 5 | +0.1617 | -0.0038 / -0.1143 | -0.0106 / -0.1522 |
| AI gated linear + auto-selected non-price measures | no | 13 | 0.4160 | -0.1447 | x0.717 | -0.2729 to -0.0165 | 1.5% | 0 of 5 | +0.1564 | +0.0008 / -0.1455 | -0.0296 / -0.1812 |

**The primary result: new companies, predictions made from 2019-01 to 2026-10, each for the following month, models frozen at 2018-12, Taiwan + US. Spread model: constant spread (the spread uses no price information). Reference: `intercept_only_null`, score 0.5127.** Companies: 248 (233 Taiwan + 15 US); company-months: 20078; Kish effective company count: 24.86 ("not established for the frame"); the US companies carry 75.9% of the weight; degrees of freedom used for the company standard error: 14.2 (exact value if every company of a market had the same weight and the same variance: 14.3); factor on the saved company standard error: 1.030.

| Entry | Past prices among inputs | Parameters | Score | Gain over the reference | Density factor | 95% interval of the gain | Confidence gain > 0 | Time blocks won | Smallest detectable gain | Gain from m / from w | Gain in Taiwan / in US |
| :- | :- | :- | :- | :- | :- | :- | :- | :- | :- | :- | :- |
| AI recurrent model (GRU) incl. past prices | yes | 340 | 0.6392 | +0.1266 | x1.338 | +0.0405 to +0.2126 | 99.5% | 5 of 5 | +0.1050 | n/a | n/a |
| AI smoothed linear model incl. past prices | yes | 26 | 0.6206 | +0.1080 | x1.282 | +0.0289 to +0.1871 | 99.5% | 5 of 5 | +0.0966 | n/a | n/a |
| Student's network + auto-selected inputs incl. past prices | yes | 903 | 0.5917 | +0.0790 | x1.200 | +0.0367 to +0.1213 | 99.8% | 5 of 5 | +0.0516 | n/a | n/a |
| Student's network + 8 fixed measures | no | 2188 | 0.5259 | +0.0132 | x1.031 | -0.0254 to +0.0518 | 76.2% | 4 of 5 | +0.0471 | n/a | n/a |
| Student's network + auto-selected non-price measures | no | 775 | 0.4557 | -0.0570 | x0.877 | -0.1195 to +0.0055 | 3.5% | 0 of 5 | +0.0763 | n/a | n/a |
| AI gated linear + auto-selected non-price measures | no | 13 | 0.3906 | -0.1220 | x0.755 | -0.2376 to -0.0064 | 2.0% | 0 of 5 | +0.1411 | n/a | n/a |

Reading aid: "Gain from m / from w" splits the gain into the part from where the range lies (`m`) and the part from how wide it is (`w`); "Gain in Taiwan / in US" are the gains inside each market's companies (saved without standard errors, so no confidence can be attached to them).

### 4.1 Which entry the pre-test rule selected on each evaluation set

The rule fixed before the test: among the entries of a group, those within 0.6745 paired standard errors of the highest score are tied; a tie goes to the lower complexity rank, then to fewer measure families. Primary spread model; the pre-registered primary result is the first row.

| Evaluation set | View | Group | Entries compared | Entry selected by the rule | Highest-scoring entry | Rule chose a cheaper tied entry | Frame label as saved | Note |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Q4_18 (new companies, later years) | h1 | Taiwan + US | 6 | AI recurrent model (GRU) incl. past prices | AI recurrent model (GRU) incl. past prices | no | not established for the frame |  |
| Q2_18 (new companies, same years as the training data) | h1 | Taiwan + US | 6 | AI recurrent model (GRU) incl. past prices | AI recurrent model (GRU) incl. past prices | no | not established for the frame |  |
| Q2_18 (new companies, same years as the training data) | tier1 | Taiwan + US | 6 | AI smoothed linear model incl. past prices | AI smoothed linear model incl. past prices | no | not established for the frame |  |
| Q2_18 (new companies, same years as the training data) | h1 | US only | 4 | AI smoothed linear model incl. past prices (US) | AI smoothed linear model incl. past prices (US) | no | not established for the frame |  |
| Q2_18 (new companies, same years as the training data) | tier1 | US only | 4 | AI smoothed linear model incl. past prices (US) | AI smoothed linear model incl. past prices (US) | no | not established for the frame |  |
| Q4_18 (new companies, later years) | tier1 | Taiwan + US | 6 | AI smoothed linear model incl. past prices | AI recurrent model (GRU) incl. past prices | yes | not established for the frame |  |
| Q4_18 (new companies, later years) | h1 | US only | 4 | AI smoothed linear model incl. past prices (US) | Student's network + auto-selected incl. past prices (US) | yes | not established for the frame |  |
| Q4_18 (new companies, later years) | tier1 | US only | 4 | AI smoothed linear model incl. past prices (US) | AI smoothed linear model incl. past prices (US) | no | not established for the frame |  |
| Q3_18 (training companies, later years) | h1 | Taiwan + US | 6 | AI recurrent model (GRU) incl. past prices | AI recurrent model (GRU) incl. past prices | no | established |  |
| Q3_18 (training companies, later years) | tier1 | Taiwan + US | 6 | AI smoothed linear model incl. past prices | AI smoothed linear model incl. past prices | no | established |  |
| Q3_18 (training companies, later years) | h1 | US only | 4 | AI smoothed linear model incl. past prices (US) | AI smoothed linear model incl. past prices (US) | no | established |  |
| Q3_18 (training companies, later years) | tier1 | US only | 4 | AI smoothed linear model incl. past prices (US) | AI smoothed linear model incl. past prices (US) | no | established |  |
| Q2_22 (new companies, same years as the training data) | h1 | Taiwan + US | 6 | AI recurrent model (GRU) incl. past prices | AI recurrent model (GRU) incl. past prices | no | not established for the frame |  |
| Q2_22 (new companies, same years as the training data) | tier1 | Taiwan + US | 6 | AI recurrent model (GRU) incl. past prices | AI recurrent model (GRU) incl. past prices | no | not established for the frame |  |
| Q2_22 (new companies, same years as the training data) | h1 | US only | 4 | AI smoothed linear model incl. past prices (US) | AI smoothed linear model incl. past prices (US) | no | not established for the frame |  |
| Q2_22 (new companies, same years as the training data) | tier1 | US only | 4 | AI smoothed linear model incl. past prices (US) | AI smoothed linear model incl. past prices (US) | no | not established for the frame |  |
| Q4_22 (new companies, later years) | h1 | Taiwan + US | 6 | AI smoothed linear model incl. past prices | AI smoothed linear model incl. past prices | no | not established for the frame |  |
| Q4_22 (new companies, later years) | tier1 | Taiwan + US | 6 | AI recurrent model (GRU) incl. past prices | AI recurrent model (GRU) incl. past prices | no | not established for the frame |  |
| Q4_22 (new companies, later years) | h1 | US only | 4 | AI smoothed linear model incl. past prices (US) | AI smoothed linear model incl. past prices (US) | no | not established for the frame |  |
| Q4_22 (new companies, later years) | tier1 | US only | 4 | AI smoothed linear model incl. past prices (US) | AI smoothed linear model incl. past prices (US) | no | not established for the frame |  |
| Q3_22 (training companies, later years) | h1 | Taiwan + US | 6 | AI smoothed linear model incl. past prices | AI recurrent model (GRU) incl. past prices | yes | established |  |
| Q3_22 (training companies, later years) | tier1 | Taiwan + US | 6 | AI recurrent model (GRU) incl. past prices | AI recurrent model (GRU) incl. past prices | no | established |  |
| Q3_22 (training companies, later years) | h1 | US only | 4 | AI smoothed linear model incl. past prices (US) | AI smoothed linear model incl. past prices (US) | no | established |  |
| Q3_22 (training companies, later years) | tier1 | US only | 4 | AI smoothed linear model incl. past prices (US) | AI smoothed linear model incl. past prices (US) | no | established |  |

Of these 24 tables the rule selected an entry with the student's fixed measures in 0 and an entry whose candidate inputs include past prices in 24.

### 4.2 All cells: the highest-scoring entry and the student's fixed-measure entry

| Evaluation set | Models trained to | View | Group | Companies (Taiwan + US) | Kish n_eff | Score of `null_ref` | Highest-scoring entry | Its gain | Gain of the student's fixed-measure entry | 95% interval | Confidence gain > 0 |
| :- | :- | :- | :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Q2_18 (new companies, same years as the training data) | 2018-12 | h1 | Taiwan + US | 233 (221 + 12) | 22.3 | 0.8990 | AI recurrent model (GRU) incl. past prices | +0.1243 | -0.0089 | -0.0274 to +0.0096 | 12.7% |
| Q2_18 (new companies, same years as the training data) | 2018-12 | h1 | US only | 12 (0 + 12) | 11.8 | 0.8646 | AI smoothed linear model incl. past prices (US) | +0.1394 | +0.0015 (constant predictor) | -0.0130 to +0.0159 | 58.8% |
| Q2_18 (new companies, same years as the training data) | 2018-12 | tier1 | Taiwan + US | 233 (221 + 12) | 22.3 | 0.8916 | AI smoothed linear model incl. past prices | +0.1680 | -0.0014 | -0.0211 to +0.0183 | 42.5% |
| Q2_18 (new companies, same years as the training data) | 2018-12 | tier1 | US only | 12 (0 + 12) | 11.8 | 0.8606 | AI smoothed linear model incl. past prices (US) | +0.1681 | +0.0484 | -0.0000 to +0.0968 | 97.5% |
| Q4_18 (new companies, later years) | 2018-12 | h1 | Taiwan + US | 248 (233 + 15) | 24.9 | 0.5607 | AI recurrent model (GRU) incl. past prices | +0.1091 | -0.0442 | -0.1315 to +0.0430 | 14.8% |
| Q4_18 (new companies, later years) | 2018-12 | h1 | US only | 15 (0 + 15) | 14.4 | 0.4993 | Student's network + auto-selected incl. past prices (US) | +0.0824 | +0.0042 (constant predictor) | -0.0532 to +0.0615 | 56.1% |
| Q4_18 (new companies, later years) | 2018-12 | tier1 | Taiwan + US | 248 (233 + 15) | 24.9 | 0.5826 | AI recurrent model (GRU) incl. past prices | +0.1821 | -0.0128 | -0.0732 to +0.0476 | 32.8% |
| Q4_18 (new companies, later years) | 2018-12 | tier1 | US only | 15 (0 + 15) | 14.4 | 0.5059 | AI smoothed linear model incl. past prices (US) | +0.1443 | +0.0009 | -0.0734 to +0.0752 | 51.0% |
| Q3_18 (training companies, later years) | 2018-12 | h1 | Taiwan + US | 179 (145 + 34) | 51.3 | 0.5755 | AI recurrent model (GRU) incl. past prices | +0.1342 | -0.1712 | -0.4744 to +0.1320 | 13.0% |
| Q3_18 (training companies, later years) | 2018-12 | h1 | US only | 34 (0 + 34) | 31.9 | 0.5380 | AI smoothed linear model incl. past prices (US) | +0.1273 | -0.0011 (constant predictor) | -0.0365 to +0.0344 | 47.6% |
| Q3_18 (training companies, later years) | 2018-12 | tier1 | Taiwan + US | 179 (145 + 34) | 51.3 | 0.5883 | AI smoothed linear model incl. past prices | +0.1909 | -0.1097 | -0.3388 to +0.1193 | 16.9% |
| Q3_18 (training companies, later years) | 2018-12 | tier1 | US only | 34 (0 + 34) | 31.9 | 0.5466 | AI smoothed linear model incl. past prices (US) | +0.2069 | +0.0053 | -0.0730 to +0.0836 | 55.4% |
| Q3_18_rows_of_Q3_22 (training companies, later years) | 2018-12 | h1 | Taiwan + US | 174 (141 + 33) | 47.9 | 0.5740 | AI recurrent model (GRU) incl. past prices | +0.1387 | -0.2058 | -0.5072 to +0.0955 | 8.7% |
| Q3_18_rows_of_Q3_22 (training companies, later years) | 2018-12 | h1 | US only | 33 (0 + 33) | 31.2 | 0.5303 | AI smoothed linear model incl. past prices (US) | +0.1296 | -0.0186 (constant predictor) | -0.0393 to +0.0022 | 3.4% |
| Q3_18_rows_of_Q3_22 (training companies, later years) | 2018-12 | tier1 | Taiwan + US | 174 (141 + 33) | 47.9 | 0.5735 | AI smoothed linear model incl. past prices | +0.1985 | -0.1343 | -0.3635 to +0.0949 | 12.1% |
| Q3_18_rows_of_Q3_22 (training companies, later years) | 2018-12 | tier1 | US only | 33 (0 + 33) | 31.2 | 0.5189 | AI smoothed linear model incl. past prices (US) | +0.1951 | -0.0055 | -0.0906 to +0.0796 | 44.8% |
| Q4_18_rows_of_Q4_22 (new companies, later years) | 2018-12 | h1 | Taiwan + US | 235 (222 + 13) | 21.3 | 0.6870 | AI recurrent model (GRU) incl. past prices | +0.1596 | -0.0690 | -0.1389 to +0.0010 | 2.6% |
| Q4_18_rows_of_Q4_22 (new companies, later years) | 2018-12 | h1 | US only | 13 (0 + 13) | 12.5 | 0.6520 | AI smoothed linear model incl. past prices (US) | +0.1538 | -0.0179 (constant predictor) | -0.0481 to +0.0124 | 9.1% |
| Q4_18_rows_of_Q4_22 (new companies, later years) | 2018-12 | tier1 | Taiwan + US | 235 (222 + 13) | 21.3 | 0.7022 | AI smoothed linear model incl. past prices | +0.2100 | -0.0368 | -0.0792 to +0.0055 | 4.1% |
| Q4_18_rows_of_Q4_22 (new companies, later years) | 2018-12 | tier1 | US only | 13 (0 + 13) | 12.5 | 0.6599 | AI smoothed linear model incl. past prices (US) | +0.2036 | +0.0337 | -0.0585 to +0.1260 | 78.0% |
| Q2_22 (new companies, same years as the training data) | 2022-12 | h1 | Taiwan + US | 255 (242 + 13) | 24.3 | 0.8296 | AI recurrent model (GRU) incl. past prices | +0.1223 | -0.0028 (constant predictor) | -0.0064 to +0.0009 | 5.2% |
| Q2_22 (new companies, same years as the training data) | 2022-12 | h1 | US only | 13 (0 + 13) | 12.8 | 0.7848 | AI smoothed linear model incl. past prices (US) | +0.1190 | +0.0467 | +0.0149 to +0.0784 | 99.3% |
| Q2_22 (new companies, same years as the training data) | 2022-12 | tier1 | Taiwan + US | 255 (242 + 13) | 24.3 | 0.8279 | AI recurrent model (GRU) incl. past prices | +0.1890 | +0.0052 | -0.0029 to +0.0134 | 92.6% |
| Q2_22 (new companies, same years as the training data) | 2022-12 | tier1 | US only | 13 (0 + 13) | 12.8 | 0.7891 | AI smoothed linear model incl. past prices (US) | +0.1680 | +0.0361 | -0.0037 to +0.0759 | 96.7% |
| Q4_22 (new companies, later years) | 2022-12 | h1 | Taiwan + US | 235 (222 + 13) | 21.3 | 0.6914 | AI smoothed linear model incl. past prices | +0.1894 | -0.0083 (constant predictor) | -0.0192 to +0.0027 | 6.4% |
| Q4_22 (new companies, later years) | 2022-12 | h1 | US only | 13 (0 + 13) | 12.5 | 0.6538 | AI smoothed linear model incl. past prices (US) | +0.1685 | +0.0358 | -0.0532 to +0.1248 | 80.2% |
| Q4_22 (new companies, later years) | 2022-12 | tier1 | Taiwan + US | 235 (222 + 13) | 21.3 | 0.7042 | AI recurrent model (GRU) incl. past prices | +0.2252 | -0.0126 | -0.0315 to +0.0063 | 8.6% |
| Q4_22 (new companies, later years) | 2022-12 | tier1 | US only | 13 (0 + 13) | 12.5 | 0.6645 | AI smoothed linear model incl. past prices (US) | +0.2039 | +0.0561 | -0.0191 to +0.1313 | 93.5% |
| Q3_22 (training companies, later years) | 2022-12 | h1 | Taiwan + US | 174 (141 + 33) | 47.9 | 0.5733 | AI recurrent model (GRU) incl. past prices | +0.1636 | -0.0066 (constant predictor) | -0.0148 to +0.0016 | 5.6% |
| Q3_22 (training companies, later years) | 2022-12 | h1 | US only | 33 (0 + 33) | 31.2 | 0.5340 | AI smoothed linear model incl. past prices (US) | +0.1320 | +0.0176 | -0.0617 to +0.0969 | 67.3% |
| Q3_22 (training companies, later years) | 2022-12 | tier1 | Taiwan + US | 174 (141 + 33) | 47.9 | 0.5721 | AI recurrent model (GRU) incl. past prices | +0.2154 | -0.0508 | -0.1303 to +0.0288 | 10.2% |
| Q3_22 (training companies, later years) | 2022-12 | tier1 | US only | 33 (0 + 33) | 31.2 | 0.5274 | AI smoothed linear model incl. past prices (US) | +0.2041 | +0.0445 | -0.0061 to +0.0951 | 95.9% |

(Primary spread model; reference `null_ref`. Each row is one cell; rows must not be compared by raw score: section 3. The sets named `..._rows_of_...` are the rows after 2022-12 (years 2023 to 2026) of a set of the first cutoff, scored with the models frozen at 2018-12.)

## 5. The student's guesses, scored

### 5.1 Guess: real economic measures and business profitability measures are good predictors of the monthly highest and lowest price

The family of comparisons that test this guess (the AI's definition, made after the results were known, hence the control for multiple comparisons): 2 sets of measures x 2 views x 6 evaluation sets x 2 questions = 48 comparisons. Verdicts: Cannot tell: 26; Exploratory signal (unadjusted): 8; No gain worth collecting: 2; Not a test of the measures (constant predictor): 12. Multiplicity: smallest one-sided p for a gain 0.00574; Benjamini-Hochberg at 5% needs the smallest p at or below 0.00104 and Benjamini-Yekutieli at or below 0.000234; comparisons surviving: 0 (Benjamini-Hochberg), 0 (Benjamini-Yekutieli).

Verdict rules: "Gain shown" = one-sided 95% lower bound above zero and survival of Benjamini-Hochberg at 5% in this family; "Exploratory signal (unadjusted)" = lower bound above zero without that survival; "No gain worth collecting" = one-sided 95% upper bound below the smallest gain worth collecting; "Cannot tell" = neither; "Not a test of the measures" = the model is a constant predictor.

| Measures | Trained to | View | Evaluation set | Question | Companies (Taiwan + US) | Kish n_eff | Gain | Density factor | 95% interval | One-sided 95% upper bound | Confidence gain > 0 | Confidence gain > smallest worth collecting | Smallest detectable gain | Time blocks won | Verdict |
| :- | :- | :- | :- | :- | :- | :- | :- | :- | :- | :- | :- | :- | :- | :- | :- |
| 8 fixed | 2018-12 | h1 | Q2_18 (new companies, same years as the training data) | adds to last month's range? | 233 (221 + 12) | 22.3 | -0.0089 | x0.980 | -0.0274 to +0.0096 | +0.0053 | 12.7% | 3.3% | +0.0203 | 2 of 5 | No gain worth collecting; not established for the frame |
| 8 fixed | 2018-12 | h1 | Q2_18 (new companies, same years as the training data) | beats a constant, no prices? | 233 (221 + 12) | 22.3 | +0.0117 | x1.027 | -0.0228 to +0.0462 | +0.0382 | 80.0% | 59.8% | +0.0378 | 4 of 5 | Cannot tell; not established for the frame |
| 8 fixed | 2018-12 | h1 | Q4_18 (new companies, later years) | adds to last month's range? | 248 (233 + 15) | 24.9 | -0.0442 | x0.903 | -0.1315 to +0.0430 | +0.0275 | 14.8% | 11.1% | +0.1065 | 1 of 5 | Cannot tell; not established for the frame |
| 8 fixed | 2018-12 | h1 | Q4_18 (new companies, later years) | beats a constant, no prices? | 248 (233 + 15) | 24.9 | +0.0132 | x1.031 | -0.0254 to +0.0518 | +0.0449 | 76.2% | 60.3% | +0.0471 | 4 of 5 | Cannot tell; not established for the frame |
| 8 fixed | 2018-12 | h1 | Q3_18 (training companies, later years) | adds to last month's range? | 179 (145 + 34) | 51.3 | -0.1712 | x0.674 | -0.4744 to +0.1320 | +0.0811 | 13.0% | 11.9% | +0.3786 | 1 of 5 | Cannot tell |
| 8 fixed | 2018-12 | h1 | Q3_18 (training companies, later years) | beats a constant, no prices? | 179 (145 + 34) | 51.3 | -0.0785 | x0.835 | -0.2494 to +0.0924 | +0.0637 | 17.9% | 15.4% | +0.2134 | 2 of 5 | Cannot tell |
| 8 fixed | 2018-12 | tier1 | Q2_18 (new companies, same years as the training data) | adds to last month's range? | 233 (221 + 12) | 22.3 | -0.0014 | x0.997 | -0.0211 to +0.0183 | +0.0137 | 42.5% | 10.9% | +0.0216 | 2 of 5 | Cannot tell; not established for the frame |
| 8 fixed | 2018-12 | tier1 | Q2_18 (new companies, same years as the training data) | beats a constant, no prices? | 233 (221 + 12) | 22.3 | +0.0107 | x1.025 | -0.0206 to +0.0419 | +0.0347 | 80.1% | 54.4% | +0.0342 | 4 of 5 | Cannot tell; not established for the frame |
| 8 fixed | 2018-12 | tier1 | Q4_18 (new companies, later years) | adds to last month's range? | 248 (233 + 15) | 24.9 | -0.0128 | x0.971 | -0.0732 to +0.0476 | +0.0368 | 32.8% | 22.6% | +0.0737 | 2 of 5 | Cannot tell; not established for the frame |
| 8 fixed | 2018-12 | tier1 | Q4_18 (new companies, later years) | beats a constant, no prices? | 248 (233 + 15) | 24.9 | +0.0221 | x1.052 | -0.0065 to +0.0506 | +0.0455 | 94.0% | 82.3% | +0.0349 | 5 of 5 | Cannot tell; not established for the frame |
| 8 fixed | 2018-12 | tier1 | Q3_18 (training companies, later years) | adds to last month's range? | 179 (145 + 34) | 51.3 | -0.1097 | x0.777 | -0.3388 to +0.1193 | +0.0808 | 16.9% | 15.0% | +0.2860 | 2 of 5 | Cannot tell |
| 8 fixed | 2018-12 | tier1 | Q3_18 (training companies, later years) | beats a constant, no prices? | 179 (145 + 34) | 51.3 | -0.0640 | x0.863 | -0.2267 to +0.0987 | +0.0714 | 21.5% | 18.3% | +0.2032 | 2 of 5 | Cannot tell |
| 8 fixed | 2022-12 | h1 | Q2_22 (new companies, same years as the training data) | adds to last month's range? | 255 (242 + 13) | 24.3 | -0.0028 | x0.994 | -0.0064 to +0.0009 | +0.0000 | 5.2% | 0.1% | +0.0040 | 1 of 5 | Not a test of the measures (constant predictor); not established for the frame |
| 8 fixed | 2022-12 | h1 | Q2_22 (new companies, same years as the training data) | beats a constant, no prices? | 255 (242 + 13) | 24.3 | +0.0005 | x1.001 | -0.0015 to +0.0025 | +0.0021 | 70.5% | <0.1% | +0.0024 | 3 of 5 | Not a test of the measures (constant predictor); not established for the frame |
| 8 fixed | 2022-12 | h1 | Q4_22 (new companies, later years) | adds to last month's range? | 235 (222 + 13) | 21.3 | -0.0083 | x0.981 | -0.0192 to +0.0027 | +0.0007 | 6.4% | 0.4% | +0.0133 | 0 of 5 | Not a test of the measures (constant predictor); not established for the frame |
| 8 fixed | 2022-12 | h1 | Q4_22 (new companies, later years) | beats a constant, no prices? | 235 (222 + 13) | 21.3 | +0.0031 | x1.007 | -0.0024 to +0.0085 | +0.0075 | 87.9% | 2.6% | +0.0066 | 5 of 5 | Not a test of the measures (constant predictor); not established for the frame |
| 8 fixed | 2022-12 | h1 | Q3_22 (training companies, later years) | adds to last month's range? | 174 (141 + 33) | 47.9 | -0.0066 | x0.985 | -0.0148 to +0.0016 | +0.0003 | 5.6% | 0.1% | +0.0103 | 0 of 5 | Not a test of the measures (constant predictor) |
| 8 fixed | 2022-12 | h1 | Q3_22 (training companies, later years) | beats a constant, no prices? | 174 (141 + 33) | 47.9 | +0.0033 | x1.008 | -0.0003 to +0.0069 | +0.0063 | 96.4% | 0.3% | +0.0045 | 4 of 5 | Not a test of the measures (constant predictor) |
| 8 fixed | 2022-12 | tier1 | Q2_22 (new companies, same years as the training data) | adds to last month's range? | 255 (242 + 13) | 24.3 | +0.0052 | x1.012 | -0.0029 to +0.0134 | +0.0115 | 92.6% | 13.8% | +0.0089 | 5 of 5 | Cannot tell; not established for the frame |
| 8 fixed | 2022-12 | tier1 | Q2_22 (new companies, same years as the training data) | beats a constant, no prices? | 255 (242 + 13) | 24.3 | +0.0116 | x1.027 | +0.0012 to +0.0219 | +0.0195 | 98.2% | 71.1% | +0.0113 | 5 of 5 | Exploratory signal (unadjusted); not established for the frame |
| 8 fixed | 2022-12 | tier1 | Q4_22 (new companies, later years) | adds to last month's range? | 235 (222 + 13) | 21.3 | -0.0126 | x0.971 | -0.0315 to +0.0063 | +0.0028 | 8.6% | 1.4% | +0.0229 | 1 of 5 | No gain worth collecting; not established for the frame |
| 8 fixed | 2022-12 | tier1 | Q4_22 (new companies, later years) | beats a constant, no prices? | 235 (222 + 13) | 21.3 | +0.0063 | x1.015 | -0.0076 to +0.0202 | +0.0177 | 82.9% | 32.4% | +0.0169 | 4 of 5 | Cannot tell; not established for the frame |
| 8 fixed | 2022-12 | tier1 | Q3_22 (training companies, later years) | adds to last month's range? | 174 (141 + 33) | 47.9 | -0.0508 | x0.890 | -0.1303 to +0.0288 | +0.0154 | 10.2% | 6.8% | +0.0993 | 0 of 5 | Cannot tell |
| 8 fixed | 2022-12 | tier1 | Q3_22 (training companies, later years) | beats a constant, no prices? | 174 (141 + 33) | 47.9 | -0.0353 | x0.922 | -0.1051 to +0.0345 | +0.0228 | 15.6% | 10.1% | +0.0871 | 0 of 5 | Cannot tell |
| 14 fixed (US) | 2018-12 | h1 | Q2_18 (new companies, same years as the training data) | adds to last month's range? | 12 (0 + 12) | 11.8 | +0.0015 | x1.003 | -0.0130 to +0.0159 | +0.0133 | 58.8% | 17.8% | +0.0174 | 4 of 5 | Not a test of the measures (constant predictor); not established for the frame |
| 14 fixed (US) | 2018-12 | h1 | Q2_18 (new companies, same years as the training data) | beats a constant, no prices? | 12 (0 + 12) | 11.8 | -0.0005 | x0.999 | -0.0097 to +0.0086 | +0.0065 | 44.0% | 2.7% | +0.0100 | 3 of 5 | Not a test of the measures (constant predictor); not established for the frame |
| 14 fixed (US) | 2018-12 | h1 | Q4_18 (new companies, later years) | adds to last month's range? | 15 (0 + 15) | 14.4 | +0.0042 | x1.010 | -0.0532 to +0.0615 | +0.0512 | 56.1% | 44.7% | +0.0698 | 1 of 5 | Not a test of the measures (constant predictor); not established for the frame |
| 14 fixed (US) | 2018-12 | h1 | Q4_18 (new companies, later years) | beats a constant, no prices? | 15 (0 + 15) | 14.4 | +0.0142 | x1.033 | -0.0025 to +0.0309 | +0.0279 | 95.5% | 76.5% | +0.0203 | 5 of 5 | Not a test of the measures (constant predictor); not established for the frame |
| 14 fixed (US) | 2018-12 | h1 | Q3_18 (training companies, later years) | adds to last month's range? | 34 (0 + 34) | 31.9 | -0.0011 | x0.998 | -0.0365 to +0.0344 | +0.0284 | 47.6% | 30.7% | +0.0442 | 1 of 5 | Not a test of the measures (constant predictor) |
| 14 fixed (US) | 2018-12 | h1 | Q3_18 (training companies, later years) | beats a constant, no prices? | 34 (0 + 34) | 31.9 | +0.0100 | x1.023 | +0.0000 to +0.0200 | +0.0183 | 97.5% | 62.7% | +0.0124 | 4 of 5 | Not a test of the measures (constant predictor) |
| 14 fixed (US) | 2018-12 | tier1 | Q2_18 (new companies, same years as the training data) | adds to last month's range? | 12 (0 + 12) | 11.8 | +0.0484 | x1.118 | -0.0000 to +0.0968 | +0.0865 | 97.5% | 95.5% | +0.0562 | 4 of 5 | Exploratory signal (unadjusted); not established for the frame |
| 14 fixed (US) | 2018-12 | tier1 | Q2_18 (new companies, same years as the training data) | beats a constant, no prices? | 12 (0 + 12) | 11.8 | +0.0393 | x1.095 | -0.0050 to +0.0836 | +0.0754 | 96.2% | 91.8% | +0.0534 | 4 of 5 | Exploratory signal (unadjusted); not established for the frame |
| 14 fixed (US) | 2018-12 | tier1 | Q4_18 (new companies, later years) | adds to last month's range? | 15 (0 + 15) | 14.4 | +0.0009 | x1.002 | -0.0734 to +0.0752 | +0.0618 | 51.0% | 40.9% | +0.0905 | 3 of 5 | Cannot tell; not established for the frame |
| 14 fixed (US) | 2018-12 | tier1 | Q4_18 (new companies, later years) | beats a constant, no prices? | 15 (0 + 15) | 14.4 | +0.0221 | x1.052 | -0.0577 to +0.1019 | +0.0876 | 72.0% | 63.2% | +0.0971 | 4 of 5 | Cannot tell; not established for the frame |
| 14 fixed (US) | 2018-12 | tier1 | Q3_18 (training companies, later years) | adds to last month's range? | 34 (0 + 34) | 31.9 | +0.0053 | x1.012 | -0.0730 to +0.0836 | +0.0704 | 55.4% | 46.2% | +0.0976 | 4 of 5 | Cannot tell |
| 14 fixed (US) | 2018-12 | tier1 | Q3_18 (training companies, later years) | beats a constant, no prices? | 34 (0 + 34) | 31.9 | +0.0118 | x1.028 | -0.0759 to +0.0994 | +0.0846 | 60.7% | 52.3% | +0.1093 | 4 of 5 | Cannot tell |
| 14 fixed (US) | 2022-12 | h1 | Q2_22 (new companies, same years as the training data) | adds to last month's range? | 13 (0 + 13) | 12.8 | +0.0467 | x1.113 | +0.0149 to +0.0784 | +0.0726 | 99.3% | 98.7% | +0.0384 | 5 of 5 | Exploratory signal (unadjusted); not established for the frame |
| 14 fixed (US) | 2022-12 | h1 | Q2_22 (new companies, same years as the training data) | beats a constant, no prices? | 13 (0 + 13) | 12.8 | +0.0400 | x1.097 | +0.0117 to +0.0683 | +0.0631 | 99.4% | 98.4% | +0.0342 | 5 of 5 | Exploratory signal (unadjusted); not established for the frame |
| 14 fixed (US) | 2022-12 | h1 | Q4_22 (new companies, later years) | adds to last month's range? | 13 (0 + 13) | 12.5 | +0.0358 | x1.086 | -0.0532 to +0.1248 | +0.1085 | 80.2% | 74.8% | +0.1076 | 4 of 5 | Cannot tell; not established for the frame |
| 14 fixed (US) | 2022-12 | h1 | Q4_22 (new companies, later years) | beats a constant, no prices? | 13 (0 + 13) | 12.5 | +0.0315 | x1.075 | -0.0726 to +0.1356 | +0.1166 | 74.0% | 68.2% | +0.1259 | 4 of 5 | Cannot tell; not established for the frame |
| 14 fixed (US) | 2022-12 | h1 | Q3_22 (training companies, later years) | adds to last month's range? | 33 (0 + 33) | 31.2 | +0.0176 | x1.041 | -0.0617 to +0.0969 | +0.0835 | 67.3% | 59.9% | +0.0988 | 3 of 5 | Cannot tell |
| 14 fixed (US) | 2022-12 | h1 | Q3_22 (training companies, later years) | beats a constant, no prices? | 33 (0 + 33) | 31.2 | +0.0060 | x1.014 | -0.1099 to +0.1219 | +0.1023 | 54.2% | 48.3% | +0.1444 | 3 of 5 | Cannot tell |
| 14 fixed (US) | 2022-12 | tier1 | Q2_22 (new companies, same years as the training data) | adds to last month's range? | 13 (0 + 13) | 12.8 | +0.0361 | x1.087 | -0.0037 to +0.0759 | +0.0667 | 96.7% | 93.5% | +0.0436 | 5 of 5 | Exploratory signal (unadjusted); not established for the frame |
| 14 fixed (US) | 2022-12 | tier1 | Q2_22 (new companies, same years as the training data) | beats a constant, no prices? | 13 (0 + 13) | 12.8 | +0.0291 | x1.069 | -0.0048 to +0.0631 | +0.0569 | 95.7% | 88.7% | +0.0411 | 5 of 5 | Exploratory signal (unadjusted); not established for the frame |
| 14 fixed (US) | 2022-12 | tier1 | Q4_22 (new companies, later years) | adds to last month's range? | 13 (0 + 13) | 12.5 | +0.0561 | x1.138 | -0.0191 to +0.1313 | +0.1176 | 93.5% | 90.2% | +0.0909 | 4 of 5 | Cannot tell; not established for the frame |
| 14 fixed (US) | 2022-12 | tier1 | Q4_22 (new companies, later years) | beats a constant, no prices? | 13 (0 + 13) | 12.5 | +0.0409 | x1.099 | -0.0532 to +0.1350 | +0.1178 | 81.9% | 76.1% | +0.1138 | 4 of 5 | Cannot tell; not established for the frame |
| 14 fixed (US) | 2022-12 | tier1 | Q3_22 (training companies, later years) | adds to last month's range? | 33 (0 + 33) | 31.2 | +0.0445 | x1.108 | -0.0061 to +0.0951 | +0.0866 | 95.9% | 91.9% | +0.0631 | 5 of 5 | Exploratory signal (unadjusted) |
| 14 fixed (US) | 2022-12 | tier1 | Q3_22 (training companies, later years) | beats a constant, no prices? | 33 (0 + 33) | 31.2 | +0.0321 | x1.077 | -0.0316 to +0.0959 | +0.0851 | 84.4% | 76.5% | +0.0794 | 5 of 5 | Cannot tell |

The 2018-12 models on the rows after 2022-12 (years 2023 to 2026) alone (slices of the sets above, so no new evidence; shown because the student asked how the models trained before COVID do in the latest years):

| Measures | View | Rows | Question | Gain | 95% interval | Confidence gain > 0 |
| :- | :- | :- | :- | :- | :- | :- |
| 8 fixed | h1 | Q3_18_rows_of_Q3_22 (training companies, later years) | adds to last month's range? | -0.2058 | -0.5072 to +0.0955 | 8.7% |
| 8 fixed | h1 | Q3_18_rows_of_Q3_22 (training companies, later years) | beats a constant, no prices? | -0.0910 | -0.2615 to +0.0794 | 14.3% |
| 8 fixed | h1 | Q4_18_rows_of_Q4_22 (new companies, later years) | adds to last month's range? | -0.0690 | -0.1389 to +0.0010 | 2.6% |
| 8 fixed | h1 | Q4_18_rows_of_Q4_22 (new companies, later years) | beats a constant, no prices? | -0.0020 | -0.0427 to +0.0387 | 45.9% |
| 8 fixed | tier1 | Q3_18_rows_of_Q3_22 (training companies, later years) | adds to last month's range? | -0.1343 | -0.3635 to +0.0949 | 12.1% |
| 8 fixed | tier1 | Q3_18_rows_of_Q3_22 (training companies, later years) | beats a constant, no prices? | -0.0739 | -0.2372 to +0.0895 | 18.2% |
| 8 fixed | tier1 | Q4_18_rows_of_Q4_22 (new companies, later years) | adds to last month's range? | -0.0368 | -0.0792 to +0.0055 | 4.1% |
| 8 fixed | tier1 | Q4_18_rows_of_Q4_22 (new companies, later years) | beats a constant, no prices? | +0.0112 | -0.0215 to +0.0438 | 76.5% |
| 14 fixed (US) | h1 | Q3_18_rows_of_Q3_22 (training companies, later years) | adds to last month's range? | -0.0186 | -0.0393 to +0.0022 | 3.4% |
| 14 fixed (US) | h1 | Q3_18_rows_of_Q3_22 (training companies, later years) | beats a constant, no prices? | +0.0085 | -0.0015 to +0.0185 | 95.3% |
| 14 fixed (US) | h1 | Q4_18_rows_of_Q4_22 (new companies, later years) | adds to last month's range? | -0.0179 | -0.0481 to +0.0124 | 9.1% |
| 14 fixed (US) | h1 | Q4_18_rows_of_Q4_22 (new companies, later years) | beats a constant, no prices? | +0.0062 | -0.0062 to +0.0186 | 85.0% |
| 14 fixed (US) | tier1 | Q3_18_rows_of_Q3_22 (training companies, later years) | adds to last month's range? | -0.0055 | -0.0906 to +0.0796 | 44.8% |
| 14 fixed (US) | tier1 | Q3_18_rows_of_Q3_22 (training companies, later years) | beats a constant, no prices? | +0.0067 | -0.0862 to +0.0997 | 55.8% |
| 14 fixed (US) | tier1 | Q4_18_rows_of_Q4_22 (new companies, later years) | adds to last month's range? | +0.0337 | -0.0585 to +0.1260 | 78.0% |
| 14 fixed (US) | tier1 | Q4_18_rows_of_Q4_22 (new companies, later years) | beats a constant, no prices? | +0.0375 | -0.0617 to +0.1367 | 78.8% |

### 5.2 Guess: failure months are outliers, 10% of months or fewer

The student's definition of a failure month (the student's words of 2026-12-21): "A failure month is a month where none of the metrics I selected was a useful or highly correlated predictor of the monthly share price highest and lowest value." The saved result files hold a monthly score for each model and none for a single measure, so failure months in this definition cannot be counted from them. They give an upper bound. A month in which the model that was given the student's measures together scored above its reference is taken as a month in which the measures were useful (a month above the reference by luck is counted in the same way, which favours the guess); the failure months are therefore among the months in which that model scored below its reference. In a month below the reference a single measure can still have been useful or highly correlated; the saved files do not show whether it was. The last column of the second table says what a row can say about the guess: "Confirmed by the upper bound" when the upper end of the 95% interval of the share of months below the reference is at most 10%; "Holds for the counted months; not established beyond them" when the share is at most 10% and its interval reaches above; "Not decided by the saved results" when the share is above 10%, which neither confirms nor refutes the guess. This rule is the AI's. Until 2026-12-21 this report called a month below the reference a "failure month"; that reading was the AI's proposal, and the student's definition replaced it.

How the months are counted: the company weights are renormalised inside each month. The saved files hold a monthly value only for a month with at least 5 scored companies, so a month with fewer cannot be counted: that leaves out 0 months per row on the sets of later years (Q3, Q4) and 31 to 33 months per row on the sets of new companies in the training years (Q2); the second table gives the number for each row, with the fewest and the most companies in a counted month. The 95% interval of the share is a Wilson interval on a number of months reduced for serial dependence ("effective months").

Entries on the primary result: 6 (predictions made from 2019-01 to 2026-10, each for the following month; new companies, Taiwan + US):

| Entry | Reference | Months counted | Months below the reference | Share | 95% interval of the share |
| :- | :- | :- | :- | :- | :- |
| AI smoothed linear model incl. past prices | `null_ref` (knows last month's range) | 94 | 13 | 13.8% | 6.9% to 25.7% |
| AI smoothed linear model incl. past prices | intercept-only (no prices) | 94 | 10 | 10.6% | 4.7% to 22.5% |
| AI recurrent model (GRU) incl. past prices | `null_ref` (knows last month's range) | 94 | 10 | 10.6% | 4.2% to 24.6% |
| AI recurrent model (GRU) incl. past prices | intercept-only (no prices) | 94 | 8 | 8.5% | 2.9% to 22.2% |
| Student's network + 8 fixed measures | `null_ref` (knows last month's range) | 94 | 73 | 77.7% | 63.9% to 87.2% |
| Student's network + 8 fixed measures | intercept-only (no prices) | 94 | 44 | 46.8% | 35.7% to 58.2% |
| Student's network + auto-selected inputs incl. past prices | `null_ref` (knows last month's range) | 94 | 14 | 14.9% | 7.8% to 26.5% |
| Student's network + auto-selected inputs incl. past prices | intercept-only (no prices) | 94 | 13 | 13.8% | 6.9% to 25.8% |
| Student's network + auto-selected non-price measures | `null_ref` (knows last month's range) | 94 | 78 | 83.0% | 68.5% to 91.6% |
| Student's network + auto-selected non-price measures | intercept-only (no prices) | 94 | 75 | 79.8% | 66.0% to 88.9% |
| AI gated linear + auto-selected non-price measures | `null_ref` (knows last month's range) | 94 | 80 | 85.1% | 74.7% to 91.7% |
| AI gated linear + auto-selected non-price measures | intercept-only (no prices) | 94 | 78 | 83.0% | 72.1% to 90.2% |

The fixed-measure entries on every evaluation set:

| Measures | Trained to | View | Evaluation set | Reference | Counted months, first to last (in the `h1` view: the month the prediction is made in) | Companies in a counted month (fewest to most) | Months left out (no published value) | Months counted | Months below the reference (upper bound on the failure months) | Share | 95% interval of the share | Effective months | What the row says about the guess of at most 10% failure months |
| :- | :- | :- | :- | :- | :- | :- | :- | :- | :- | :- | :- | :- | :- |
| 8 fixed | 2018-12 | h1 | Q2_18 (new companies, same years as the training data) | `null_ref` (knows last month's range) | 2002-05 to 2018-11 | 5 to 201 | 31 | 197 | 109 | 55.3% | 46.2% to 64.1% | 114.3 | Not decided by the saved results |
| 8 fixed | 2018-12 | h1 | Q2_18 (new companies, same years as the training data) | intercept-only (no prices) | 2002-05 to 2018-11 | 5 to 201 | 31 | 197 | 76 | 38.6% | 29.4% to 48.6% | 95.0 | Not decided by the saved results |
| 8 fixed | 2018-12 | h1 | Q4_18 (new companies, later years) | `null_ref` (knows last month's range) | 2019-01 to 2026-10 | 198 to 232 | 0 | 94 | 73 | 77.7% | 63.9% to 87.2% | 46.7 | Not decided by the saved results |
| 8 fixed | 2018-12 | h1 | Q4_18 (new companies, later years) | intercept-only (no prices) | 2019-01 to 2026-10 | 198 to 232 | 0 | 94 | 44 | 46.8% | 35.7% to 58.2% | 71.5 | Not decided by the saved results |
| 8 fixed | 2018-12 | h1 | Q3_18 (training companies, later years) | `null_ref` (knows last month's range) | 2019-01 to 2026-10 | 131 to 169 | 0 | 94 | 75 | 79.8% | 68.9% to 87.6% | 69.0 | Not decided by the saved results |
| 8 fixed | 2018-12 | h1 | Q3_18 (training companies, later years) | intercept-only (no prices) | 2019-01 to 2026-10 | 131 to 169 | 0 | 94 | 65 | 69.1% | 56.7% to 79.3% | 61.0 | Not decided by the saved results |
| 8 fixed | 2018-12 | tier1 | Q2_18 (new companies, same years as the training data) | `null_ref` (knows last month's range) | 2002-06 to 2018-12 | 5 to 201 | 31 | 197 | 96 | 48.7% | 39.9% to 57.7% | 117.4 | Not decided by the saved results |
| 8 fixed | 2018-12 | tier1 | Q2_18 (new companies, same years as the training data) | intercept-only (no prices) | 2002-06 to 2018-12 | 5 to 201 | 31 | 197 | 94 | 47.7% | 37.5% to 58.2% | 85.5 | Not decided by the saved results |
| 8 fixed | 2018-12 | tier1 | Q4_18 (new companies, later years) | `null_ref` (knows last month's range) | 2019-01 to 2026-11 | 198 to 232 | 0 | 95 | 62 | 65.3% | 52.3% to 76.3% | 56.8 | Not decided by the saved results |
| 8 fixed | 2018-12 | tier1 | Q4_18 (new companies, later years) | intercept-only (no prices) | 2019-01 to 2026-11 | 198 to 232 | 0 | 95 | 28 | 29.5% | 20.5% to 40.4% | 77.9 | Not decided by the saved results |
| 8 fixed | 2018-12 | tier1 | Q3_18 (training companies, later years) | `null_ref` (knows last month's range) | 2019-01 to 2026-11 | 131 to 169 | 0 | 95 | 67 | 70.5% | 50.7% to 84.8% | 24.5 | Not decided by the saved results |
| 8 fixed | 2018-12 | tier1 | Q3_18 (training companies, later years) | intercept-only (no prices) | 2019-01 to 2026-11 | 131 to 169 | 0 | 95 | 61 | 64.2% | 47.0% to 78.4% | 32.5 | Not decided by the saved results |
| 8 fixed | 2022-12 | h1 | Q2_22 (new companies, same years as the training data) | `null_ref` (knows last month's range) | 2002-05 to 2022-11 | 5 to 213 | 31 | 245 | 177 | 72.2% | 65.9% to 77.8% | 216.4 | Not a test of the measures (constant predictor) |
| 8 fixed | 2022-12 | h1 | Q2_22 (new companies, same years as the training data) | intercept-only (no prices) | 2002-05 to 2022-11 | 5 to 213 | 31 | 245 | 154 | 62.9% | 54.3% to 70.7% | 130.5 | Not a test of the measures (constant predictor) |
| 8 fixed | 2022-12 | h1 | Q4_22 (new companies, later years) | `null_ref` (knows last month's range) | 2023-01 to 2026-10 | 207 to 232 | 0 | 46 | 37 | 80.4% | 66.4% to 89.5% | 43.5 | Not a test of the measures (constant predictor) |
| 8 fixed | 2022-12 | h1 | Q4_22 (new companies, later years) | intercept-only (no prices) | 2023-01 to 2026-10 | 207 to 232 | 0 | 46 | 11 | 23.9% | 13.9% to 37.9% | 46.0 | Not a test of the measures (constant predictor) |
| 8 fixed | 2022-12 | h1 | Q3_22 (training companies, later years) | `null_ref` (knows last month's range) | 2023-01 to 2026-10 | 136 to 169 | 0 | 46 | 37 | 80.4% | 66.0% to 89.7% | 41.2 | Not a test of the measures (constant predictor) |
| 8 fixed | 2022-12 | h1 | Q3_22 (training companies, later years) | intercept-only (no prices) | 2023-01 to 2026-10 | 136 to 169 | 0 | 46 | 22 | 47.8% | 32.7% to 63.4% | 37.0 | Not a test of the measures (constant predictor) |
| 8 fixed | 2022-12 | tier1 | Q2_22 (new companies, same years as the training data) | `null_ref` (knows last month's range) | 2002-06 to 2022-12 | 5 to 213 | 31 | 245 | 103 | 42.0% | 33.7% to 50.9% | 122.3 | Not decided by the saved results |
| 8 fixed | 2022-12 | tier1 | Q2_22 (new companies, same years as the training data) | intercept-only (no prices) | 2002-06 to 2022-12 | 5 to 213 | 31 | 245 | 73 | 29.8% | 22.9% to 37.7% | 144.9 | Not decided by the saved results |
| 8 fixed | 2022-12 | tier1 | Q4_22 (new companies, later years) | `null_ref` (knows last month's range) | 2023-01 to 2026-11 | 207 to 232 | 0 | 47 | 33 | 70.2% | 56.0% to 81.3% | 47.0 | Not decided by the saved results |
| 8 fixed | 2022-12 | tier1 | Q4_22 (new companies, later years) | intercept-only (no prices) | 2023-01 to 2026-11 | 207 to 232 | 0 | 47 | 15 | 31.9% | 20.4% to 46.2% | 47.0 | Not decided by the saved results |
| 8 fixed | 2022-12 | tier1 | Q3_22 (training companies, later years) | `null_ref` (knows last month's range) | 2023-01 to 2026-11 | 136 to 169 | 0 | 47 | 39 | 83.0% | 69.9% to 91.1% | 47.0 | Not decided by the saved results |
| 8 fixed | 2022-12 | tier1 | Q3_22 (training companies, later years) | intercept-only (no prices) | 2023-01 to 2026-11 | 136 to 169 | 0 | 47 | 36 | 76.6% | 60.1% to 87.7% | 33.8 | Not decided by the saved results |
| 14 fixed (US) | 2018-12 | h1 | Q2_18 (new companies, same years as the training data) | `null_ref` (knows last month's range) | 2002-05 to 2018-11 | 5 to 12 | 33 | 195 | 84 | 43.1% | 34.5% to 52.0% | 119.4 | Not a test of the measures (constant predictor) |
| 14 fixed (US) | 2018-12 | h1 | Q2_18 (new companies, same years as the training data) | intercept-only (no prices) | 2002-05 to 2018-11 | 5 to 12 | 33 | 195 | 94 | 48.2% | 41.0% to 55.5% | 176.5 | Not a test of the measures (constant predictor) |
| 14 fixed (US) | 2018-12 | h1 | Q4_18 (new companies, later years) | `null_ref` (knows last month's range) | 2019-01 to 2026-10 | 10 to 13 | 0 | 94 | 58 | 61.7% | 49.3% to 72.7% | 62.6 | Not a test of the measures (constant predictor) |
| 14 fixed (US) | 2018-12 | h1 | Q4_18 (new companies, later years) | intercept-only (no prices) | 2019-01 to 2026-10 | 10 to 13 | 0 | 94 | 37 | 39.4% | 30.1% to 49.5% | 94.0 | Not a test of the measures (constant predictor) |
| 14 fixed (US) | 2018-12 | h1 | Q3_18 (training companies, later years) | `null_ref` (knows last month's range) | 2019-01 to 2026-10 | 26 to 30 | 0 | 94 | 59 | 62.8% | 51.6% to 72.7% | 76.9 | Not a test of the measures (constant predictor) |
| 14 fixed (US) | 2018-12 | h1 | Q3_18 (training companies, later years) | intercept-only (no prices) | 2019-01 to 2026-10 | 26 to 30 | 0 | 94 | 45 | 47.9% | 38.1% to 57.9% | 94.0 | Not a test of the measures (constant predictor) |
| 14 fixed (US) | 2018-12 | tier1 | Q2_18 (new companies, same years as the training data) | `null_ref` (knows last month's range) | 2002-06 to 2018-12 | 5 to 12 | 33 | 195 | 64 | 32.8% | 24.1% to 43.0% | 91.4 | Not decided by the saved results |
| 14 fixed (US) | 2018-12 | tier1 | Q2_18 (new companies, same years as the training data) | intercept-only (no prices) | 2002-06 to 2018-12 | 5 to 12 | 33 | 195 | 54 | 27.7% | 19.3% to 38.0% | 85.5 | Not decided by the saved results |
| 14 fixed (US) | 2018-12 | tier1 | Q4_18 (new companies, later years) | `null_ref` (knows last month's range) | 2019-01 to 2026-11 | 10 to 13 | 0 | 95 | 37 | 38.9% | 26.8% to 52.7% | 50.9 | Not decided by the saved results |
| 14 fixed (US) | 2018-12 | tier1 | Q4_18 (new companies, later years) | intercept-only (no prices) | 2019-01 to 2026-11 | 10 to 13 | 0 | 95 | 30 | 31.6% | 20.4% to 45.4% | 49.7 | Not decided by the saved results |
| 14 fixed (US) | 2018-12 | tier1 | Q3_18 (training companies, later years) | `null_ref` (knows last month's range) | 2019-01 to 2026-11 | 26 to 30 | 0 | 95 | 31 | 32.6% | 21.8% to 45.7% | 55.8 | Not decided by the saved results |
| 14 fixed (US) | 2018-12 | tier1 | Q3_18 (training companies, later years) | intercept-only (no prices) | 2019-01 to 2026-11 | 26 to 30 | 0 | 95 | 30 | 31.6% | 20.6% to 45.1% | 51.7 | Not decided by the saved results |
| 14 fixed (US) | 2022-12 | h1 | Q2_22 (new companies, same years as the training data) | `null_ref` (knows last month's range) | 2002-05 to 2022-11 | 5 to 13 | 33 | 243 | 93 | 38.3% | 28.2% to 49.4% | 77.5 | Not decided by the saved results |
| 14 fixed (US) | 2022-12 | h1 | Q2_22 (new companies, same years as the training data) | intercept-only (no prices) | 2002-05 to 2022-11 | 5 to 13 | 33 | 243 | 69 | 28.4% | 21.4% to 36.6% | 133.8 | Not decided by the saved results |
| 14 fixed (US) | 2022-12 | h1 | Q4_22 (new companies, later years) | `null_ref` (knows last month's range) | 2023-01 to 2026-10 | 10 to 13 | 0 | 46 | 8 | 17.4% | 8.6% to 32.1% | 38.6 | Not decided by the saved results |
| 14 fixed (US) | 2022-12 | h1 | Q4_22 (new companies, later years) | intercept-only (no prices) | 2023-01 to 2026-10 | 10 to 13 | 0 | 46 | 9 | 19.6% | 10.5% to 33.6% | 43.5 | Not decided by the saved results |
| 14 fixed (US) | 2022-12 | h1 | Q3_22 (training companies, later years) | `null_ref` (knows last month's range) | 2023-01 to 2026-10 | 26 to 30 | 0 | 46 | 15 | 32.6% | 17.6% to 52.2% | 24.9 | Not decided by the saved results |
| 14 fixed (US) | 2022-12 | h1 | Q3_22 (training companies, later years) | intercept-only (no prices) | 2023-01 to 2026-10 | 26 to 30 | 0 | 46 | 16 | 34.8% | 18.6% to 55.5% | 22.1 | Not decided by the saved results |
| 14 fixed (US) | 2022-12 | tier1 | Q2_22 (new companies, same years as the training data) | `null_ref` (knows last month's range) | 2002-06 to 2022-12 | 5 to 13 | 33 | 243 | 88 | 36.2% | 28.1% to 45.2% | 118.4 | Not decided by the saved results |
| 14 fixed (US) | 2022-12 | tier1 | Q2_22 (new companies, same years as the training data) | intercept-only (no prices) | 2002-06 to 2022-12 | 5 to 13 | 33 | 243 | 73 | 30.0% | 22.1% to 39.3% | 106.3 | Not decided by the saved results |
| 14 fixed (US) | 2022-12 | tier1 | Q4_22 (new companies, later years) | `null_ref` (knows last month's range) | 2023-01 to 2026-11 | 10 to 13 | 0 | 47 | 5 | 10.6% | 3.4% to 28.8% | 23.9 | Not decided by the saved results |
| 14 fixed (US) | 2022-12 | tier1 | Q4_22 (new companies, later years) | intercept-only (no prices) | 2023-01 to 2026-11 | 10 to 13 | 0 | 47 | 6 | 12.8% | 5.8% to 25.8% | 43.2 | Not decided by the saved results |
| 14 fixed (US) | 2022-12 | tier1 | Q3_22 (training companies, later years) | `null_ref` (knows last month's range) | 2023-01 to 2026-11 | 26 to 30 | 0 | 47 | 5 | 10.6% | 4.2% to 24.2% | 38.3 | Not decided by the saved results |
| 14 fixed (US) | 2022-12 | tier1 | Q3_22 (training companies, later years) | intercept-only (no prices) | 2023-01 to 2026-11 | 26 to 30 | 0 | 47 | 7 | 14.9% | 7.4% to 27.7% | 47.0 | Not decided by the saved results |

Over the 48 rows of this table: Not a test of the measures (constant predictor): 12; Not decided by the saved results: 36.

What would decide the guess: a result for each single measure in each month, for example the monthly score of a model that is given one measure alone, or the correlation of a measure with `m` and `w` across the companies of a month, each compared with what measures without information reach by chance (among 8 or 14 measures, one can look useful or correlated in a month by chance alone). The saved files hold no such result. 7 of the 8 measures of the pooled set have one value per economy and month, so inside one month they differ between economies and not between the companies of one economy; for those measures a correlation across the companies of one economy in one month does not exist. Whether such an analysis is run on the opened test rows, how "useful" and "highly correlated" are measured, and which thresholds apply are the student's decisions.

A related number from the training data only (cross-validation on Q1_18, before the test); it is not a second test of the guess. The student's model treats a company-month as abnormal when the share of its measures that lie in the tails reaches a threshold; the tail probability and that share are both chosen by the fit. The share of held-out company-months in which this gate fired, averaged over the folds:

| Measures | View | Validation split | Share of held-out company-months with the gate fired |
| :- | :- | :- | :- |
| 8 fixed | h1 | by company | 69.1% |
| 8 fixed | h1 | by time block | 57.9% |
| 8 fixed | tier1 | by company | 40.9% |
| 8 fixed | tier1 | by time block | 31.8% |
| 14 fixed (US) | h1 | by company | 50.9% |
| 14 fixed (US) | h1 | by time block | 33.9% |
| 14 fixed (US) | tier1 | by company | 30.7% |
| 14 fixed (US) | tier1 | by time block | 12.7% |

Because the thresholds were tuned for the score and not to find outliers, this says how the fit used the gate; it does not say how often the measures failed, and it counts no failure month.

### 5.3 Guess: the Yes/No prior over 24 measure families (training data only)

The student marked 14 of 24 families "Yes" (will show a gain) and 10 "No" before the screening. The family verdicts exist only for the open training quadrant Q1_18; **the locked test scored no single family**, so this guess cannot be checked on test data. "Right (strict)" counts a "Yes" as right only when the family reached "Gain shown" after multiplicity control; "right (lenient)" also accepts an unadjusted exploratory signal.

| View | Spread model | Families with a verdict | Right (strict) | Of which | Right (lenient) |
| :- | :- | :- | :- | :- | :- |
| h1 | primary | 24 | 10 (41.7%) | 1 of the 14 "Yes"; 9 of the 10 "No" | 10 (41.7%) |
| h1 | constant spread | 24 | 11 (45.8%) | 2 of the 14 "Yes"; 9 of the 10 "No" | 14 (58.3%) |
| tier1 | primary | 24 | 10 (41.7%) | 2 of the 14 "Yes"; 8 of the 10 "No" | 11 (45.8%) |
| tier1 | constant spread | 24 | 10 (41.7%) | 2 of the 14 "Yes"; 8 of the 10 "No" | 11 (45.8%) |

## 6. The student's model, checked

### 6.1 Assumption: each measure is normally distributed around a stable baseline

The saved audit covers the economy-level measures, which were standardized with their own mean and standard deviation of the baseline window (2004-01 up to the training cutoff, inside each home economy). The table gives the share of the rows (company-months) of an evaluation set whose standardized value lies more than 3 baseline standard deviations from the baseline mean, counted without weights among the rows that have a value of the measure (their number is in the last column); one month ahead, primary Taiwan subset; only measures with more than 1% are listed. Independent draws from a normal distribution with exactly that mean and standard deviation would give about 0.27%.

How to read a share (the AI's reading): each of these measures has one value per home economy and month (the annual measures of the IMF one per home economy and year), which all companies of that economy share, so the rows are not independent observations. A share says in how large a part of the company-months a series lay outside its baseline range, and a large share can rest on few distinct values. The audit shows how far a series moved from its baseline after the baseline window; it is not a significance test. The student assumes the normal distribution for periods of economic and business stability, and the model's gate is meant for the values outside it; the audit does not say which months were stable. The rows of the 8 fixed measures mix the companies listed in Taiwan and in the US, and most of them belong to companies listed in Taiwan: on the primary result at most 1410 of the 20078 rows can belong to the 15 US-listed companies (one row per company and month, 94 months). The rows of the 14 fixed measures belong to US-listed companies only.

| Measures | Baseline up to | Evaluation set | Measure | Share of rows beyond 3 baseline SD | 99th percentile of the absolute standardized value | Rows (with a value of the measure) |
| :- | :- | :- | :- | :- | :- | :- |
| 8 fixed | 2018-12 | Q2_18 | `home_cb_balance_sheet_12m_pct` | 1.7% | 3.60 | 28693 |
| 14 fixed (US) | 2018-12 | Q2_18 | `home_cb_balance_sheet_12m_pct` | 5.8% | 3.92 | 1144 |
| 14 fixed (US) | 2018-12 | Q2_18 | `imf_real_gdp_growth` | 5.1% | 3.10 | 1414 |
| 8 fixed | 2018-12 | Q4_18 | `home_m2_12m_pct` | 1.5% | 4.43 | 19633 |
| 8 fixed | 2018-12 | Q4_18 | `imf_current_account_gdp` | 12.0% | 3.56 | 19759 |
| 8 fixed | 2018-12 | Q4_18 | `imf_gov_debt_gdp` | 37.3% | 5.50 | 19759 |
| 14 fixed (US) | 2018-12 | Q4_18 | `home_m2_12m_pct` | 42.6% | 11.50 | 698 |
| 14 fixed (US) | 2018-12 | Q4_18 | `imf_real_gdp_growth` | 1.5% | 3.84 | 824 |
| 14 fixed (US) | 2018-12 | Q4_18 | `us_rdpi_12m_pct` | 18.3% | 17.04 | 698 |
| 8 fixed | 2018-12 | Q3_18 | `home_m2_12m_pct` | 7.0% | 9.77 | 13454 |
| 8 fixed | 2018-12 | Q3_18 | `imf_current_account_gdp` | 11.0% | 3.56 | 13716 |
| 8 fixed | 2018-12 | Q3_18 | `imf_gov_debt_gdp` | 33.9% | 5.50 | 13716 |
| 14 fixed (US) | 2018-12 | Q3_18 | `home_m2_12m_pct` | 42.1% | 11.50 | 2249 |
| 14 fixed (US) | 2018-12 | Q3_18 | `imf_gov_balance_gdp` | 1.6% | 3.52 | 2511 |
| 14 fixed (US) | 2018-12 | Q3_18 | `imf_gov_debt_gdp` | 2.4% | 4.03 | 2511 |
| 14 fixed (US) | 2018-12 | Q3_18 | `imf_real_gdp_growth` | 1.5% | 3.60 | 2511 |
| 14 fixed (US) | 2018-12 | Q3_18 | `us_rdpi_12m_pct` | 17.7% | 17.04 | 2249 |
| 8 fixed | 2022-12 | Q2_22 | `home_cb_balance_sheet_12m_pct` | 1.3% | 3.09 | 38401 |
| 14 fixed (US) | 2022-12 | Q2_22 | `home_cb_balance_sheet_12m_pct` | 4.3% | 3.66 | 1528 |
| 14 fixed (US) | 2022-12 | Q2_22 | `home_m2_12m_pct` | 5.1% | 3.82 | 1736 |
| 14 fixed (US) | 2022-12 | Q2_22 | `us_rdpi_12m_pct` | 2.3% | 3.77 | 1736 |
| 8 fixed | 2022-12 | Q4_22 | `imf_current_account_gdp` | 23.7% | 3.03 | 9992 |
| 8 fixed | 2022-12 | Q4_22 | `imf_gov_debt_gdp` | 23.7% | 4.03 | 9992 |
| 8 fixed | 2022-12 | Q3_22 | `imf_current_account_gdp` | 21.4% | 3.03 | 7048 |
| 8 fixed | 2022-12 | Q3_22 | `imf_gov_debt_gdp` | 21.6% | 4.03 | 7048 |
| 14 fixed (US) | 2022-12 | Q3_22 | `imf_gov_debt_gdp` | 1.2% | 8.33 | 1191 |

### 6.2 The two-layer network with other inputs, and the student's measures against measures chosen by a selector

On the primary result the same two-layer network scores 0.5165 with the student's 8 fixed measures (gain -0.0442), 0.4426 with automatically selected non-price measures (gain -0.1181) and 0.6202 when the selector may also pick past-price inputs (gain +0.0595; confidence gain > 0: 99.3%). The gain of that last entry lies in the width of the range (`w`: +0.0682) and not in where the range lies (`m`: -0.0087). These three share one cell, so the scores are directly comparable.

Entries that use no past prices, compared with each other on identical rows (saved secondary tables, primary spread model, sets after the cutoffs; a negative difference means the candidate scores lower than the highest-scoring entry of the table; the companion spread model is in the JSON summary):

| Evaluation set | View | Group | Highest-scoring entry without past prices | Candidate | Candidate minus highest | 95% interval | Confidence candidate is lower | Time blocks won by the candidate | Note |
| :- | :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Q4_18 (new companies, later years) | h1 | Taiwan + US | Student's network + 8 fixed measures | Student's network + auto-selected non-price measures | -0.0738 | -0.1417 to -0.0060 | 98.2% | 0 of 5 |  |
| Q4_18 (new companies, later years) | h1 | Taiwan + US | Student's network + 8 fixed measures | AI gated linear + auto-selected non-price measures | -0.1005 | -0.1786 to -0.0223 | 99.2% | 0 of 5 |  |
| Q4_18 (new companies, later years) | tier1 | Taiwan + US | Student's network + 8 fixed measures | Student's network + auto-selected non-price measures | -0.0607 | -0.1202 to -0.0011 | 97.6% | 0 of 5 |  |
| Q4_18 (new companies, later years) | tier1 | Taiwan + US | Student's network + 8 fixed measures | AI gated linear + auto-selected non-price measures | -0.0715 | -0.1260 to -0.0170 | 98.9% | 0 of 5 |  |
| Q4_18 (new companies, later years) | h1 | US only | Student's network + auto-selected non-price (US) | Student's network + 14 fixed measures (US) | -0.0062 | -0.1563 to +0.1438 | 53.5% | 1 of 5 | the candidate is a constant predictor |
| Q4_18 (new companies, later years) | tier1 | US only | Student's network + auto-selected non-price (US) | Student's network + 14 fixed measures (US) | -0.0198 | -0.1001 to +0.0606 | 73.3% | 2 of 5 |  |
| Q3_18 (training companies, later years) | h1 | Taiwan + US | Student's network + auto-selected non-price measures | Student's network + 8 fixed measures | -0.0626 | -0.3251 to +0.1998 | 68.5% | 4 of 5 |  |
| Q3_18 (training companies, later years) | h1 | Taiwan + US | Student's network + auto-selected non-price measures | AI gated linear + auto-selected non-price measures | -0.0427 | -0.0966 to +0.0111 | 95.4% | 1 of 5 |  |
| Q3_18 (training companies, later years) | tier1 | Taiwan + US | Student's network + auto-selected non-price measures | Student's network + 8 fixed measures | -0.0423 | -0.2637 to +0.1791 | 65.0% | 2 of 5 |  |
| Q3_18 (training companies, later years) | tier1 | Taiwan + US | Student's network + auto-selected non-price measures | AI gated linear + auto-selected non-price measures | -0.0107 | -0.0189 to -0.0024 | 98.9% | 0 of 5 |  |
| Q3_18 (training companies, later years) | h1 | US only | Student's network + auto-selected non-price (US) | Student's network + 14 fixed measures (US) | -0.0163 | -0.0720 to +0.0393 | 72.3% | 1 of 5 | the candidate is a constant predictor |
| Q3_18 (training companies, later years) | tier1 | US only | Student's network + auto-selected non-price (US) | Student's network + 14 fixed measures (US) | -0.0096 | -0.0892 to +0.0700 | 59.7% | 3 of 5 |  |
| Q4_22 (new companies, later years) | h1 | Taiwan + US | Student's network + 8 fixed measures | Student's network + auto-selected non-price measures | -0.0000 | -0.0000 to +0.0000 | 92.0% | 0 of 5 | the highest-scoring entry is a constant predictor; the candidate is a constant predictor |
| Q4_22 (new companies, later years) | h1 | Taiwan + US | Student's network + 8 fixed measures | AI gated linear + auto-selected non-price measures | -0.0025 | -0.0169 to +0.0118 | 66.0% | 2 of 5 | the highest-scoring entry is a constant predictor |
| Q4_22 (new companies, later years) | tier1 | Taiwan + US | Student's network + 8 fixed measures | Student's network + auto-selected non-price measures | -0.0056 | -0.0286 to +0.0175 | 73.1% | 2 of 5 |  |
| Q4_22 (new companies, later years) | tier1 | Taiwan + US | Student's network + 8 fixed measures | AI gated linear + auto-selected non-price measures | -0.0099 | -0.0361 to +0.0163 | 82.3% | 2 of 5 |  |
| Q4_22 (new companies, later years) | h1 | US only | Student's network + 14 fixed measures (US) | Student's network + auto-selected non-price (US) | -0.0094 | -0.0386 to +0.0197 | 75.4% | 0 of 5 |  |
| Q4_22 (new companies, later years) | tier1 | US only | Student's network + 14 fixed measures (US) | Student's network + auto-selected non-price (US) | -0.0055 | -0.0313 to +0.0204 | 67.4% | 1 of 5 |  |
| Q3_22 (training companies, later years) | h1 | Taiwan + US | Student's network + 8 fixed measures | Student's network + auto-selected non-price measures | -0.0000 | -0.0000 to -0.0000 | 98.9% | 0 of 5 | the highest-scoring entry is a constant predictor; the candidate is a constant predictor |
| Q3_22 (training companies, later years) | h1 | Taiwan + US | Student's network + 8 fixed measures | AI gated linear + auto-selected non-price measures | -0.0036 | -0.0229 to +0.0157 | 68.4% | 2 of 5 | the highest-scoring entry is a constant predictor |
| Q3_22 (training companies, later years) | tier1 | Taiwan + US | Student's network + auto-selected non-price measures | Student's network + 8 fixed measures | -0.0381 | -0.1176 to +0.0414 | 83.2% | 1 of 5 |  |
| Q3_22 (training companies, later years) | tier1 | Taiwan + US | Student's network + auto-selected non-price measures | AI gated linear + auto-selected non-price measures | -0.0035 | -0.0061 to -0.0010 | 99.1% | 0 of 5 |  |
| Q3_22 (training companies, later years) | h1 | US only | Student's network + auto-selected non-price (US) | Student's network + 14 fixed measures (US) | -0.0222 | -0.0740 to +0.0296 | 80.6% | 0 of 5 |  |
| Q3_22 (training companies, later years) | tier1 | US only | Student's network + 14 fixed measures (US) | Student's network + auto-selected non-price (US) | -0.0413 | -0.1151 to +0.0326 | 86.8% | 2 of 5 |  |

In 8 of these 16 tables an entry with the student's fixed measures is the highest-scoring entry without past prices; in 6 of them that entry is not a constant predictor.

### 6.3 Are the stated probabilities calibrated?

Calibration, point errors and direction skill on the primary result, under the primary spread model. "Inside 95% interval": the share of company-months, counted without weights, in which the observed value lay inside the central 95% interval of the model's own predictive distribution (for `w` among the company-months with a positive `w`); calibrated is 95%, lower means overconfident, higher underconfident. The columns by market are given because the US companies carry 75.9% of the weight in the score, while a count without weights is dominated by the more numerous Taiwan companies (233 of 248). Mean absolute errors: the absolute difference between the observed value and the predicted centre (for `w` the predicted median), in log points x 100, averaged inside each company and then over the companies with the weights of the score. Direction skill: the area under the ROC curve of the model's probability that `m` is above zero, over company-months without weights.

| Entry | m inside 95% interval | w inside 95% interval | m: Taiwan / US | w: Taiwan / US | Mean absolute error of m (pp) | Mean absolute error of w (pp) | Direction skill (AUC; 0.5 = none) |
| :- | :- | :- | :- | :- | :- | :- | :- |
| AI recurrent model (GRU) incl. past prices | 95.1% | 92.7% | 95.2% / 93.5% | 92.8% / 91.0% | 8.05 | 12.18 | 0.535 |
| AI smoothed linear model incl. past prices | 95.0% | 92.5% | 95.1% / 93.0% | 92.6% / 90.7% | 8.11 | 12.37 | 0.531 |
| Student's network + auto-selected inputs incl. past prices | 95.0% | 93.0% | 95.1% / 93.4% | 93.3% / 88.8% | 8.05 | 13.45 | 0.495 |
| Student's network + 8 fixed measures | 95.6% | 94.3% | 95.7% / 94.0% | 94.7% / 88.1% | 7.93 | 15.62 | 0.538 |
| Student's network + auto-selected non-price measures | 95.9% | 92.9% | 96.0% / 93.5% | 93.5% / 84.3% | 7.95 | 16.22 | 0.515 |
| AI gated linear + auto-selected non-price measures | 95.7% | 90.5% | 95.8% / 93.4% | 90.9% / 82.5% | 7.93 | 16.62 | 0.538 |

### 6.4 Fitting again on data up to 2022-12

Paired difference "model fitted to 2022-12 minus model frozen at 2018-12" on identical rows after 2022-12 (years 2023 to 2026), one month ahead, primary Taiwan subset:

| Entry | Evaluation set | Spread model | 2022 model minus 2018 model | 95% interval | Confidence the 2022 model is better | Time blocks won | Note |
| :- | :- | :- | :- | :- | :- | :- | :- |
| AI smoothed linear model incl. past prices | Q4_22 | primary | +0.0619 | +0.0074 to +0.1164 | 98.5% | 5 of 5 |  |
| AI recurrent model (GRU) incl. past prices | Q4_22 | primary | +0.0301 | -0.0068 to +0.0670 | 94.9% | 5 of 5 |  |
| Student's network + 8 fixed measures | Q4_22 | primary | +0.0651 | -0.0002 to +0.1304 | 97.5% | 5 of 5 | the 2022 model is a constant predictor |
| Student's network + auto-selected inputs incl. past prices | Q4_22 | primary | +0.0827 | +0.0066 to +0.1589 | 98.2% | 5 of 5 |  |
| Student's network + auto-selected non-price measures | Q4_22 | primary | +0.1230 | -0.0041 to +0.2501 | 97.2% | 5 of 5 | the 2022 model is a constant predictor |
| AI gated linear + auto-selected non-price measures | Q4_22 | primary | +0.1510 | +0.0240 to +0.2780 | 98.8% | 5 of 5 |  |
| AI smoothed linear model incl. past prices | Q4_22 | constant spread | +0.0501 | +0.0052 to +0.0951 | 98.4% | 5 of 5 |  |
| AI recurrent model (GRU) incl. past prices | Q4_22 | constant spread | +0.0271 | -0.0056 to +0.0597 | 95.2% | 5 of 5 |  |
| Student's network + 8 fixed measures | Q4_22 | constant spread | +0.0073 | -0.0283 to +0.0429 | 66.8% | 4 of 5 | the 2022 model is a constant predictor |
| Student's network + auto-selected inputs incl. past prices | Q4_22 | constant spread | +0.0681 | +0.0035 to +0.1327 | 98.0% | 5 of 5 |  |
| Student's network + auto-selected non-price measures | Q4_22 | constant spread | +0.0657 | -0.0070 to +0.1385 | 96.4% | 5 of 5 | the 2022 model is a constant predictor |
| AI gated linear + auto-selected non-price measures | Q4_22 | constant spread | +0.1230 | +0.0106 to +0.2354 | 98.3% | 5 of 5 |  |
| AI smoothed linear model incl. past prices (US) | Q4_22 | primary | +0.0165 | -0.0050 to +0.0380 | 94.0% | 5 of 5 |  |
| Student's network + 14 fixed measures (US) | Q4_22 | primary | +0.0554 | -0.0340 to +0.1449 | 89.9% | 5 of 5 | the 2018 model is a constant predictor |
| Student's network + auto-selected incl. past prices (US) | Q4_22 | primary | +0.0082 | -0.0176 to +0.0340 | 74.9% | 3 of 5 |  |
| Student's network + auto-selected non-price (US) | Q4_22 | primary | -0.0143 | -0.0960 to +0.0674 | 35.4% | 3 of 5 |  |
| AI smoothed linear model incl. past prices (US) | Q4_22 | constant spread | +0.0214 | -0.0056 to +0.0484 | 94.5% | 5 of 5 |  |
| Student's network + 14 fixed measures (US) | Q4_22 | constant spread | +0.0295 | -0.0708 to +0.1297 | 73.4% | 4 of 5 | the 2018 model is a constant predictor |
| Student's network + auto-selected incl. past prices (US) | Q4_22 | constant spread | +0.0045 | -0.0269 to +0.0360 | 62.1% | 3 of 5 |  |
| Student's network + auto-selected non-price (US) | Q4_22 | constant spread | -0.0045 | -0.0926 to +0.0837 | 45.7% | 3 of 5 |  |
| AI smoothed linear model incl. past prices | Q3_22 | primary | +0.0546 | +0.0249 to +0.0842 | 99.7% | 5 of 5 |  |
| AI recurrent model (GRU) incl. past prices | Q3_22 | primary | +0.0243 | +0.0056 to +0.0430 | 99.4% | 5 of 5 |  |
| Student's network + 8 fixed measures | Q3_22 | primary | +0.1986 | -0.0997 to +0.4968 | 90.8% | 5 of 5 | the 2022 model is a constant predictor |
| Student's network + auto-selected inputs incl. past prices | Q3_22 | primary | +0.0678 | +0.0274 to +0.1082 | 99.7% | 5 of 5 |  |
| Student's network + auto-selected non-price measures | Q3_22 | primary | +0.1198 | +0.0492 to +0.1904 | 99.8% | 5 of 5 | the 2022 model is a constant predictor |
| AI gated linear + auto-selected non-price measures | Q3_22 | primary | +0.1636 | +0.0435 to +0.2836 | 99.0% | 5 of 5 |  |
| AI smoothed linear model incl. past prices | Q3_22 | constant spread | +0.0476 | +0.0215 to +0.0737 | 99.8% | 5 of 5 |  |
| AI recurrent model (GRU) incl. past prices | Q3_22 | constant spread | +0.0231 | +0.0064 to +0.0399 | 99.6% | 5 of 5 |  |
| Student's network + 8 fixed measures | Q3_22 | constant spread | +0.0926 | -0.0815 to +0.2668 | 85.6% | 5 of 5 | the 2022 model is a constant predictor |
| Student's network + auto-selected inputs incl. past prices | Q3_22 | constant spread | +0.0543 | +0.0204 to +0.0881 | 99.8% | 5 of 5 |  |
| Student's network + auto-selected non-price measures | Q3_22 | constant spread | +0.0641 | +0.0215 to +0.1067 | 99.6% | 5 of 5 | the 2022 model is a constant predictor |
| AI gated linear + auto-selected non-price measures | Q3_22 | constant spread | +0.1336 | +0.0383 to +0.2288 | 99.1% | 5 of 5 |  |
| AI smoothed linear model incl. past prices (US) | Q3_22 | primary | +0.0061 | -0.0068 to +0.0190 | 82.8% | 4 of 5 |  |
| Student's network + 14 fixed measures (US) | Q3_22 | primary | +0.0399 | -0.0311 to +0.1108 | 87.0% | 5 of 5 | the 2018 model is a constant predictor |
| Student's network + auto-selected incl. past prices (US) | Q3_22 | primary | +0.0178 | -0.0084 to +0.0440 | 91.2% | 5 of 5 |  |
| Student's network + auto-selected non-price (US) | Q3_22 | primary | +0.0270 | -0.0007 to +0.0546 | 97.2% | 5 of 5 |  |
| AI smoothed linear model incl. past prices (US) | Q3_22 | constant spread | +0.0176 | -0.0061 to +0.0413 | 93.0% | 4 of 5 |  |
| Student's network + 14 fixed measures (US) | Q3_22 | constant spread | -0.0023 | -0.1199 to +0.1152 | 48.4% | 3 of 5 | the 2018 model is a constant predictor |
| Student's network + auto-selected incl. past prices (US) | Q3_22 | constant spread | +0.0159 | -0.0065 to +0.0383 | 92.1% | 5 of 5 |  |
| Student's network + auto-selected non-price (US) | Q3_22 | constant spread | +0.0466 | -0.0027 to +0.0959 | 96.8% | 5 of 5 |  |

## 7. The course's two-story comparison for the fixed measures

Story "no gain": the true gain over the intercept-only reference is 0. Story "gain as in training": the true gain is what cross-validation on the training data showed. Gap = score of "gain as in training" minus score of "no gain" at the observed test gain, in log10 units (+1: ten times as likely under "gain as in training"). "Smallest possible gap" is the most the test could have favoured "no gain" whatever it had found: when it is close to 0, the test could not tell the stories apart. The training split is the one that matches the test set: by company for new companies in the training years, by time block for later years.

**Constant spread: these rows isolate the measures** (the model and the reference use no price information).

| Measures | View | Test set | Training split | Gain in training | Gain on the test set | Gap | Likelihood ratio (10^gap) | Probability of "gain as in training" if both start equal | Smallest possible gap | Note |
| :- | :- | :- | :- | :- | :- | :- | :- | :- | :- | :- |
| 8 fixed | h1 | Q2_18 | by company | +0.0141 (SE 0.0106) | +0.0117 (SE 0.0124) | +0.069 | 1.17 | 54.0% | -0.503 |  |
| 8 fixed | h1 | Q3_18 | by time block | +0.0010 (SE 0.0197) | -0.0785 (SE 0.0832) | -0.006 | 0.99 | 49.6% | -0.012 |  |
| 8 fixed | h1 | Q4_18 | by time block | +0.0010 (SE 0.0197) | +0.0132 (SE 0.0175) | -0.101 | 0.79 | 44.2% | -0.178 |  |
| 8 fixed | tier1 | Q2_18 | by company | +0.0154 (SE 0.0165) | +0.0107 (SE 0.0113) | -0.067 | 0.86 | 46.2% | -0.438 |  |
| 8 fixed | tier1 | Q3_18 | by time block | +0.0046 (SE 0.0223) | -0.0640 (SE 0.0792) | -0.026 | 0.94 | 48.5% | -0.026 |  |
| 8 fixed | tier1 | Q4_18 | by time block | +0.0046 (SE 0.0223) | +0.0221 (SE 0.0129) | +0.233 | 1.71 | 63.1% | -0.308 |  |
| 14 fixed (US) | h1 | Q2_18 | by company | +0.0544 (SE 0.0221) | -0.0005 (SE 0.0033) | -2.137 | 0.01 | 0.7% | -2.146 | the frozen model is a constant predictor: not a test of the measures |
| 14 fixed (US) | h1 | Q3_18 | by time block | +0.0295 (SE 0.0299) | +0.0100 (SE 0.0049) | +0.029 | 1.07 | 51.7% | -1.003 | the frozen model is a constant predictor: not a test of the measures |
| 14 fixed (US) | h1 | Q4_18 | by time block | +0.0295 (SE 0.0299) | +0.0142 (SE 0.0078) | +0.072 | 1.18 | 54.2% | -0.811 | the frozen model is a constant predictor: not a test of the measures |
| 14 fixed (US) | tier1 | Q2_18 | by company | +0.0608 (SE 0.0223) | +0.0393 (SE 0.0201) | +0.544 | 3.50 | 77.8% | -1.782 |  |
| 14 fixed (US) | tier1 | Q3_18 | by time block | +0.0554 (SE 0.0319) | +0.0118 (SE 0.0430) | -0.223 | 0.60 | 37.4% | -0.751 |  |
| 14 fixed (US) | tier1 | Q4_18 | by time block | +0.0554 (SE 0.0319) | +0.0221 (SE 0.0370) | -0.144 | 0.72 | 41.8% | -0.776 |  |

**Primary spread model, for completeness: not a test of the measures alone.** Here the gain over the intercept-only reference mixes what the measures add with what last month's price range adds to the spread, in training and on the test set alike; a large gap in this table says that the whole package repeated its training gain, not that the measures did.

| Measures | View | Test set | Training split | Gain in training | Gain on the test set | Gap | Likelihood ratio (10^gap) | Probability of "gain as in training" if both start equal | Smallest possible gap | Note |
| :- | :- | :- | :- | :- | :- | :- | :- | :- | :- | :- |
| 8 fixed | h1 | Q2_18 | by company | +0.0511 (SE 0.0121) | +0.0367 (SE 0.0226) | +0.448 | 2.81 | 73.7% | -3.906 |  |
| 8 fixed | h1 | Q3_18 | by time block | +0.0353 (SE 0.0242) | -0.1104 (SE 0.1277) | -0.118 | 0.76 | 43.2% | -0.468 |  |
| 8 fixed | h1 | Q4_18 | by time block | +0.0353 (SE 0.0242) | +0.0038 (SE 0.0217) | -0.372 | 0.42 | 29.8% | -0.636 |  |
| 8 fixed | tier1 | Q2_18 | by company | +0.0513 (SE 0.0174) | +0.0367 (SE 0.0187) | +0.633 | 4.29 | 81.1% | -2.034 |  |
| 8 fixed | tier1 | Q3_18 | by time block | +0.0369 (SE 0.0309) | -0.0383 (SE 0.0932) | -0.113 | 0.77 | 43.5% | -0.333 |  |
| 8 fixed | tier1 | Q4_18 | by time block | +0.0369 (SE 0.0309) | +0.0555 (SE 0.0126) | +3.698 | 4992.89 | >99.9% | -0.732 |  |
| 14 fixed (US) | h1 | Q2_18 | by company | +0.1149 (SE 0.0313) | +0.0380 (SE 0.0228) | -0.486 | 0.33 | 24.6% | -3.157 | the frozen model is a constant predictor: not a test of the measures |
| 14 fixed (US) | h1 | Q3_18 | by time block | +0.0780 (SE 0.0418) | +0.0778 (SE 0.0309) | +1.153 | 14.23 | 93.4% | -0.981 | the frozen model is a constant predictor: not a test of the measures |
| 14 fixed (US) | h1 | Q4_18 | by time block | +0.0780 (SE 0.0418) | +0.0742 (SE 0.0342) | +0.824 | 6.67 | 87.0% | -0.954 | the frozen model is a constant predictor: not a test of the measures |
| 14 fixed (US) | tier1 | Q2_18 | by company | +0.1032 (SE 0.0254) | +0.0809 (SE 0.0271) | +1.720 | 52.53 | 98.1% | -3.732 |  |
| 14 fixed (US) | tier1 | Q3_18 | by time block | +0.1015 (SE 0.0393) | +0.0905 (SE 0.0292) | +1.848 | 70.54 | 98.6% | -1.669 |  |
| 14 fixed (US) | tier1 | Q4_18 | by time block | +0.1015 (SE 0.0393) | +0.0774 (SE 0.0777) | +0.149 | 1.41 | 58.5% | -1.494 |  |

Caution for both tables: cross-validation fits a fresh model per fold, while the test scores one frozen model, so a gain in training is a gain of the fitting procedure and not of the frozen model. The standard errors are taken as normal here, as in the course's method; with so few effective companies the gaps are rough.

## 8. What limits the confidence beyond sampling error

- **Effective number of companies.** In the 16 cells of new companies (primary Taiwan subset) the Kish effective company count runs from 11.8 to 24.9; the bar fixed before the test is 30: every result on new companies is "not established for the frame".
- **The pooled result is mostly a US result.** In the Taiwan + US cells of new companies the US companies (12 to 15 of them, beside 221 to 242 Taiwan companies) carry 72.5% to 75.9% of the weight, because each of them stands for more undrawn companies than a Taiwan company does (a company's weight is one over its probability of being drawn). A pooled gain is therefore decided mostly by the US companies, although they are the smaller part of the companies of these cells.
- **One stretch of history.** The later-years sets cover one sequence of months (2019 to 2026 or 2023 to 2026), cut into 5 time blocks; shocks common to all companies of a month are only partly covered by 5 blocks.
- **The reference under the primary spread model already knows last month's price range.** A gain over `null_ref` is a gain on top of that knowledge; the constant-spread rows answer the question without any price information.
- **New companies in the training years (Q2) share their months with the training data.** A measure that has one value per economy and month can then act as a label of the month; a gain on Q2 is weaker evidence for prediction than a gain on later years.
- **The joint density treats `m` and `w` as independent given the inputs.** On the primary result the saved diagnostic of the network with the 8 fixed measures gives a Pearson correlation of 0.63 between the size of the standardized error in `m` and the standardized error in ln `w` (20078 rows with a positive `w`, unweighted; each error is divided by the spread that the primary spread model states for it); under independence it would be near zero. Every entry and both references are scored under the same assumption; how much it moves a paired gain was not measured.
- **The confidences assume that the paired differences of companies are independent and roughly normal.** Under exactly that assumption, with one weight per company of a market and one variance, the intervals of this report hold the true gain with the probabilities of section 9.1, close to the stated 95%. Real company differences have heavier tails and unequal variances, and companies share shocks of the whole market, which the time-block standard error covers with only 5 blocks; how far that moves the true probabilities was not measured.
- **This analysis was designed after the results were known.** Its family of comparisons, its Student-t references and its rule for what the months below the reference say about the failure-month guess are the AI's choices of 2026-12-20 and 2026-12-21; the definition of a failure month is the student's (2026-12-21); the pre-registered primary result is the winner table of step S2 alone.

## 9. Consistency checks on the saved result files

At the student's order the saved scoring is taken as correct unless evidence shows otherwise. These checks can expose an inconsistency in the saved files. They cannot show that the scoring program was right, and they score nothing again.

| Check | Result | Detail |
| :- | :- | :- |
| score minus null ref equals paired gain | passes | n_checked: 440; max_abs_difference: 3.89e-16 |
| score minus intercept only reference equals paired gain | passes | n_checked: 440; max_abs_difference: 3.33e-16 |
| m part plus w part equals score | passes | n_checked: 440; max_abs_difference: 5.55e-16 |
| se eff is max of the two and z is gain over se eff | passes | n_checked: 880; max_abs_difference_se: 0; max_abs_difference_z: 0 |
| companion head two references are the same | passes | n_checked: 220; max_abs_difference: 0 |
| one company universe per cell | passes | n_cells: 84; n_cells_with_more_than_one_universe: 0 |
| reference score same for every entry of a cell | passes | n_cells_checked: 84; max_spread: 0 |
| intercept only reference score same for every entry of a cell | passes | n_cells_checked: 84; max_spread: 0 |
| us weight share same for every entry of a cell | passes | n_cells_checked: 52; max_spread: 4.66e-15 |
| rows of the 2018 model slices equal rows of the 2022 variant sets | passes | n_pairs_checked: 6; n_pairs_with_equal_row_key_hash: 6 |
| ledger roster lock precedes every opening and openings are in order | passes | events_found: 8; events_wanted: 8; time_stamps_in_the_same_order: True |
| interpreter of the live run as recorded in the roster lock | **does not pass** | python_version: 3.10.12; project_rule_requires: Python 3.14.X (log entry 184, governance 4.1) |

The roster lock records that the live run used Python 3.10.12 with numpy 2.2.1, pandas 2.2.3, scikit-learn 1.6.0, scipy 1.14.1. The project's rule asks for Python 3.14.X. The other checks of this section pass, and none of them could show a difference that the interpreter caused; whether the scores reproduce under Python 3.14 was not tested.

Constant predictors on the evaluation rows: the lock records the spread of the predictions on the training rows only. Indirect evidence from the saved results: where two constant predictors were scored on identical rows (4 saved comparisons), their scores differ by at most 7.8e-06 log10 units per company-month, as expected when both predict a constant there too. The model files were not opened.

Not verified by this program: the scoring code itself, the fitting of the models, and the alignment of prices and measures.

### 9.1 How well the uncertainty statements hold their stated 95%

The saved results state a 95% interval as the gain plus or minus 1.96 times the larger of the two standard errors (normal reference). Two properties of that method were worked out. Both numbers below are computed for differences that are independent and normally distributed with one variance (differences of companies, or of time blocks); they are calculations, not simulations, and real data need not follow those assumptions.

**1. The saved company standard error is expected to be too small where a few companies carry much of the weight.** Its square is `n / (n - 1) x sum of (weight share)^2 x (company difference - weighted mean)^2`. A company with a large weight share pulls the weighted mean towards its own value, so its squared distance from that mean comes out too small. With one weight per Taiwan company and one per US company (the US share of the weight is solved from the saved scores), the expected ratio of the saved squared standard error to the true variance is the column "Expected ratio"; this report multiplies the saved company standard error by 1 / sqrt(ratio), the column "Factor applied". The last three columns give the probability that a nominal 95% interval built from the company standard error holds the true gain.

| Evaluation sets with these companies (Taiwan + US cells) | Companies (Taiwan + US) | US share of the weight | Expected ratio | Factor applied | Degrees of freedom used | Saved method (normal reference, saved standard error) | Student-t, saved standard error | This report (Student-t, corrected standard error) |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| Q2_22 | 242 + 13 | 72.5% | 0.934 | 1.035 | 12.2 | 92.0% | 94.5% | 95.2% |
| Q4_18 | 233 + 15 | 75.9% | 0.942 | 1.030 | 14.2 | 92.4% | 94.5% | 95.2% |
| Q4_18_rows_of_Q4_22, Q4_22 | 222 + 13 | 75.9% | 0.932 | 1.036 | 12.2 | 91.9% | 94.5% | 95.2% |
| Q2_18 | 221 + 12 | 72.5% | 0.928 | 1.038 | 11.2 | 91.7% | 94.5% | 95.3% |
| Q3_18 | 145 + 34 | 77.9% | 0.979 | 1.011 | 34.3 | 94.0% | 94.8% | 95.1% |
| Q3_18_rows_of_Q3_22, Q3_22 | 141 + 33 | 77.9% | 0.978 | 1.011 | 33.3 | 93.9% | 94.8% | 95.1% |

In the other cells (US only; 12 to 34 companies) the weights of the single companies are not saved, so no factor is applied; with equal weights the saved method's interval holds the true gain with probability 92.4% to 94.2% and this report's with 95.0% to 95.1%.

**2. Few time blocks.** Where the time-block standard error is the larger of the two, the saved interval rests on 5 blocks. A normal-reference 95% interval then holds the true gain with probability 87.8% when the block differences are independent and normal; the Student-t interval used in this report holds it with 95%. Of the 48 comparisons of section 5.1 the time-block standard error is the larger of the two saved standard errors in 8.

Where a probability in this subsection is below 95%, the saved interval is too narrow and the saved confidence too sure; this is evidence about the stated uncertainty, not about the scores. The formulas behind this subsection, the degrees of freedom, the smallest detectable gain, the two-story comparison and the interval of the share of months below the reference were derived a second time from the problem statements alone by a separate AI helper that did not see this program (`blind-checker`, Claude Fable 5.2 at effort max, 2026-12-20); the values it reported are held as reference numbers in this program's unit tests and are compared there with this program's functions wherever it has a function for the same quantity. For the effective number of months the helper also derived an exact small-sample form, for which this program has no function: it uses the large-sample form `n (1 - r) / (1 + r)`, only for a positive autocorrelation `r`, where that form is the smaller of the two and so gives the wider interval.

## 10. Figures

![Figure 1](../Writeup_figures/figure_1_gain_over_reference_on_new_companies_after_2018.png)

Figure 1. The primary result. Each marker is one entry's gain over a reference that uses no measure, on the same company-months; the bar is its 95% interval (small-sample method of section 4). Left: the reference knows last month's price range and the company's size. Right: the reference is a constant. An interval that crosses the zero line leaves open whether the true gain is above or below zero.

![Figure 2](../Writeup_figures/figure_2_monthly_gain_of_the_8_fixed_measures.png)

Figure 2. The primary result month by month for the student's network with the 8 fixed measures: its company-weighted score of the month minus the reference's. A bar below zero is a month in which the network scored below the reference; the student's failure months are among those months (section 5.2).

## 11. Inputs

All files are in `Data pipeline/Replication snapshots/`, except the Stage 5 report, which is in `Data analysis/`.

| Input file | SHA-256 | Bytes |
| :- | :- | :- |
| `Stage5_Q1_18_Feature_Assessment_and_Stage6_Test_Roster.md` | `1729a9c3712d6a1895f2b22a745e3e3b974a192433fa22f607f52dfd0c573316` | 86172 |
| `opening_ledger.tsv` | `7391a504135adddae3ed1b252456ca880d2504318aa5013844abbff2384b94e8` | 8277 |
| `stage5_evaluate_value_summary.json` | `b0cd8184f7e2c075a0c97fb033b691c7baeffa5c2c6e3e6c48bd47d10b340069` | 134351 |
| `stage5_q1_18_model_comparison_summary.json` | `4da2828d2bae8e6d1720c3eaf4cd1bab7fd5d0576c624b7c3ac3e4cc553647c7` | 2480313 |
| `stage6_roster_lock_v1.json` | `117896bf49c37cf313353ab136cf7b49d306b6e23c76fe5e03a39f2827b4d32b` | 52864 |
| `stage6_sequenced_S1_OPEN_Q2_18_summary.json` | `343c563e56acd1945b8dbfece30682b8926e93e9cb2376626b584c6db1fb66e3` | 3125702 |
| `stage6_sequenced_S2_OPEN_Q4_18_summary.json` | `c0ec25a863083d4098686583afd5a02b677b1af65a03bdbf5c81882b8bf9180e` | 1849212 |
| `stage6_sequenced_S3_OPEN_Q3_18_summary.json` | `9ed27c901d29f55533c12d208bed7ff8cd09ff3243f6e3ac3388c7d389b9c1e1` | 1153494 |
| `stage6_sequenced_S4_SCORE_2018_MODELS_ON_2023_ONWARD_summary.json` | `6f57d18e15ab1d448f5a2fbf951d242d97f4b3680f794f36d736116bdce0a789` | 2169735 |
| `stage6_sequenced_S5_OPEN_Q1_22_AND_FIT_2022_VARIANTS_summary.json` | `8388992f498cf227f7082576673c765ee0f7d60533b3b7ff201c3e97dafc8c0f` | 35208 |
| `stage6_sequenced_S6_OPEN_Q2_22_summary.json` | `52a0edfc3422df511bc3acb7b7f759834e1913e7219771499cd38380327cefdb` | 3632062 |
| `stage6_sequenced_S7_OPEN_Q4_22_summary.json` | `d3f5cb41058ba7d5f3a557d57c33cfe580694a01fe9fe86d563e70893e48fff4` | 1417194 |
| `stage6_sequenced_S8_OPEN_Q3_22_summary.json` | `42f751272d443796fa7d31cdeda8aad7f3912936b0e2254351bcb2383120ac71` | 884404 |

## 12. Text offered for the student's write-up

The paragraphs below are written by this program for three places of `Write-up Text.md`, with every number taken from the summary. They are in the first person because they are meant to stand in the student's document; the student decides which of them stay and what the results mean; "failure month" has the student's definition (section 5.2). The image paths are relative to the folder of `Write-up Text.md`. `--compare-with-writeup` reports which of these paragraphs stand unchanged in a file.

### 12.1 For one paragraph to add at the end of the section "The test"

The locked test set is the group of companies that the stratified random split had put on the test side, so that no model would be fitted on them. The 20 models trained on data up to 2018-12 and the pipeline's 50 program and parameter files were frozen on 2026-12-20 by recording their hashes in a lock file (the opening ledger records the lock at 16:21:08, time zone +0800). The locked data were opened after that, step by step, between 16:21:19 and 17:32:32 of the same day; the set of the primary result was opened at 16:54:21. The comparison fixed before the test as the primary result is: companies of the test side; predictions made from 2019-01 to 2026-10, each for the following month; models frozen on data up to 2018-12; companies listed in Taiwan and in the US together. It holds 248 companies (233 Taiwan, 15 US), 20,078 company-months and 94 months; a company of the test side is counted when it has at least one scored company-month in these months. Each company is weighted by one over its probability of being drawn; the 15 US companies carry 75.9% of the weight, and the sample counts for about 25 equally weighted companies (Kish effective number 24.86). The Kish effective number of companies (24.86) is below the minimum of 30 that was fixed before the test for statements about the whole population of listed companies that the sample was drawn from, so every result below describes this sample and carries the label "not established for the frame".

### 12.2 For the section "Results"

The AI (Claude Fable 5.2 and Claude Opus 5.5 in Claude Code) wrote and ran a program that computed the numbers of this section and of the next one and drew the two figures, all from the result files that the scoring run saved; the AI also drafted the text of both sections and of the last paragraph of "The test". That program did not repeat the scoring. A score is the mean log10 probability density that a model gave to the observed pair $(m, w)$ of a company-month, averaged first inside each company and then over the companies with their weights; higher is better. A gain is a model's score minus a reference's score on the same rows: a gain of +0.05 means that the model's probability density per company-month is 1.12 times the reference's, as a weighted geometric mean over the company-months.

On the primary result I compare my network with a reference that uses none of my measures and predicts the same centre for every company-month, in two settings. Setting 1, the primary one: for my network and for the reference alike, the spread of the predicted distribution may depend on the company's price range of the previous month and on the company's size. My network with my 8 fixed measures (7 of the economy: real GDP growth; the growth of the money supply and of the central bank's balance sheet; and 4 ratios to GDP: government revenue, government balance, government debt and the current-account balance; 1 of the company: the growth of its number of shares) scored 0.5165 and the reference 0.5607: a difference of -0.0442 (as a geometric mean, 0.903 times the reference's probability density; 95% interval -0.1315 to +0.0430). Setting 2: neither prediction uses any price information, and the spread of the predicted distribution is one constant. My network scored 0.5259 and the reference, which is then one constant prediction, 0.5127: a difference of +0.0132 (as a geometric mean, 1.031 times the reference's probability density; 95% interval -0.0254 to +0.0518). Models that were allowed past prices as inputs gained in setting 1 on the same rows: the AI's recurrent model +0.1091 (95% interval +0.0175 to +0.2007), and my own network with the 3 inputs that a selection program chose (the company's own price range of the previous month, the variance of daily returns of the US stock market, and a global index of economic policy uncertainty) +0.0595 (95% interval +0.0206 to +0.0984); the gain of the latter came from the width of the range ($w$: +0.0682) and not from where the range lies ($m$: -0.0087). On identical rows my network with my 8 measures scored, relative to the AI's recurrent model, -0.1533 in setting 1 (95% interval -0.3125 to +0.0060) and -0.1134 in setting 2 (95% interval -0.1995 to -0.0273). Of the 3 models that saw no past prices, mine with my 8 measures scored highest in setting 1; the 2 others whose measures a selection program had chosen scored -0.0738 and -0.1005 relative to it. Month by month, my network scored below the reference in 73 of 94 months (77.7%) in setting 1 and in 44 of 94 (46.8%) in setting 2.

![Figure 1: gain of each model over a reference on the primary result, with 95% intervals](Writeup_figures/figure_1_gain_over_reference_on_new_companies_after_2018.png)

**Figure 1.** Gain over the reference on the primary result (left: setting 1; right: setting 2). Each marker is a model's score minus the reference's score on the same rows, in log10 probability density per company-month; the bar is its 95% interval. What to see: the 3 models that may use past prices (triangles) lie to the right of zero, and their intervals do not reach it; my network with my 8 fixed measures (circle) lies at -0.044 in setting 1 and at +0.013 in setting 2, and both of its intervals include zero.

![Figure 2: monthly gain of the network with the 8 fixed measures over each reference](Writeup_figures/figure_2_monthly_gain_of_the_8_fixed_measures.png)

**Figure 2.** My network with my 8 fixed measures, month by month: its score minus the reference's in each month in which a prediction was made (top: setting 1; bottom: setting 2). A bar below zero is a month in which it scored below the reference. What to see: the bars are below zero in 73 of 94 months in setting 1 and in 44 of 94 in setting 2. The longest unbroken run of months above the reference is 2020-11 to 2021-05 (7 months) in setting 1 and 2020-10 to 2021-05 (8 months) in setting 2.

### 12.3 For the section "How sure are you?"

What I am most sure of: in this test the AI's recurrent model, which was allowed past prices, predicted the next month's highest and lowest price better than my network with the 8 measures I chose. On identical rows my network scored -0.1134 relative to it in setting 2 (95% interval -0.1995 to -0.0273; one-sided confidence that the true difference is below zero: 98.9%) and -0.1533 in setting 1 (95% interval -0.3125 to +0.0060; the same kind of confidence: 97.1%). These confidences are not adjusted for the number of models compared. My first guess was that the measures I chose would be good predictors of a month's highest and lowest price. The locked test does not confirm it: the one-sided confidence that the true gain of my 8 measures is above zero is 14.8% in setting 1 and 76.2% in setting 2. Of the 48 comparisons that test my fixed measures (2 sets of measures; predictions for the same month and for the following month; 6 evaluation sets; 2 settings), 0 show a gain after the control for multiple comparisons; 26 cannot tell, 8 show a signal only before that control, 2 show no gain worth collecting, and in 12 the fitted model predicted a constant, so nothing was tested. The test cannot rule out a small gain either: with 95% confidence the true gain is below +0.0275 (setting 1) and +0.0449 (setting 2), and both bounds lie above the smallest gain worth collecting that was fixed before the test (+0.0078 and +0.0084). The sample counts for only about 25 companies: a true gain would have had to be +0.1065 (setting 1) or +0.0471 (setting 2) for the test to find it with 80% probability. US real disposable income and my measures of business profitability and debt (operating margin, gross profitability, and debt, net debt and cash relative to assets) entered only the US variant with 14 measures. Its model for the following month trained on data up to 2018-12 predicted a constant, and each of its other tests rests on 12 to 34 US companies. So the test says little about that part of my guess.

My second guess was that failure months are outliers, 10% of the months or fewer. A failure month is a month where none of the metrics I selected was a useful or highly correlated predictor of the monthly share price highest and lowest value. The saved results cannot count such months, because they hold a score per month for each model and none for a single measure. They give an upper bound: I count a month in which my network with my 8 measures together scored above its reference as a month in which the measures were useful (also when it did so by luck, which favours my guess), so the failure months are among the other months. Those were 73 of 94 months (77.7%; 95% interval 63.9% to 87.2%) in setting 1 and 44 of 94 (46.8%; 95% interval 35.7% to 58.2%) in setting 2. Both shares are above 10%, and each is only an upper bound on the share of failure months, so the test neither confirms nor refutes this guess: in a month in which the network scored below its reference, a single measure can still have been useful or highly correlated, and the saved results do not show whether it was. For comparison, the 3 models that were allowed past prices scored below the same references in 10 to 14 of 94 months (setting 1) and in 8 to 13 of 94 months (setting 2). Of my 24 yes-or-no guesses about families of measures, which could be checked on training data only, 10 were right for the following month in setting 1, counting a "yes" as right when the family showed a gain after the control for multiple comparisons: 1 of my 14 "yes" and 9 of my 10 "no".

What the test says about my model. My model takes each measure as normally distributed, in stable periods, around its mean in a baseline period (2004-01 to 2018-12). Among the company-months of the primary result that have a value of the measure, counted without weights, general government gross debt lay more than 3 baseline standard deviations from its baseline mean in 37.3% and current-account balance in 12.0%; for my other 5 economy-level measures that share was at most 1.5%. Independent draws from a normal distribution around the baseline would give 0.27%. These measures have one value per home economy and month, which all companies of that economy share, so the company-months are not independent observations; at most 1,410 of the 20,078 company-months belong to the 15 US-listed companies, so the shares mostly describe the economy-level series of the companies listed in Taiwan. In cross-validation on the training data, the part of my model that marks a company-month as abnormal did so for 57.9% to 69.1% of the held-out company-months, with the two thresholds that the fit chose. In the fitted model, "abnormal" was therefore the usual state and not an exception. The network's own statement of uncertainty: counted over the company-months of the primary result without weights, 95.6% of the observed $m$ and 94.3% of the observed $w$ fell inside its 95% intervals, which is close to calibrated. For the 15 US companies alone, which carry 75.9% of the weight in the score, 94.0% of the observed $m$ and 88.1% of the observed $w$ did, which points to overconfidence about $w$ for them. The network itself can learn: with past prices among its inputs it scored above the reference, and its 95% interval lies above zero (+0.0206 to +0.0984; not adjusted for the number of models compared).

How far I trust the numbers: the scoring run was taken as correct and was not repeated. 11 of 12 consistency checks on the saved result files pass (the one that does not: the run used Python 3.10.12, and the project's rule asks for Python 3.14). The 95% intervals that the run saved were too narrow for so few companies and so few blocks of months: if the differences between companies are independent and normally distributed, such an interval holds the true gain in 92.4% of cases where the spread between companies decides, and in 87.8% where the spread between the 5 blocks of months decides. The intervals in this write-up are widened so that they hold it in about 95% under the same assumption; real differences between companies are not exactly independent or normal. What would change my mind: a locked test with at least 30 effective companies, above all with more US companies, in which the 95% interval of the gain of my measures lies above zero after the control for multiple comparisons would make me believe that they predict; one in which that gain is, with 95% confidence, below the smallest gain worth collecting that was fixed before the test (+0.0084 in setting 2) would make me drop them. On the primary result this test shows neither. My second guess can be decided only by a result for each single measure in each month, which the saved results do not hold.

