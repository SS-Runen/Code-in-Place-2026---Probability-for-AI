**This report was written by an AI (Claude Opus 5.5, helper `general-purpose` standing in for `program-writer`) through the program `Data pipeline/stages/stage6_measure_attribution_by_month.py`; every number in it is generated from the program's JSON summary. It is not the student's write-up. The method is the AI's (chosen by the main conversation, Claude Opus 5.5); the student has not ruled on it.**

# Stage 6: month-by-month contribution of the student's guessed measures to the locked-test score

## 1. Question and reading

The student's question: in how many months did the guessed measures have noticeable predictive value for the monthly highest and lowest share price. The student's definition, quoted: "A failure month is a month where none of the metrics I selected was a useful or highly correlated predictor of the monthly share price highest and lowest value."

Reading used here (the AI's): A measure is read as useful in a month when setting that measure alone to the model's baseline lowers the month's weighted mean log10 density with a one-sided p below 0.05 (unadjusted; a second count applies Benjamini-Hochberg at 5% over months x measures). A failure month is then a counted month in which no single measure is useful in that sense. This reading is the AI's; 'highly correlated' is reported separately (Spearman per month) and does not enter the count.

## 2. Terms and units

- `m` (direction) and `w` (width, ln(high/low)) describe a month's highest and lowest price relative to the previous close; both are dimensionless natural-log quantities. The model predicts their centre; the spread comes from a scale model (the head).
- Score of a company-month: the log10 of the probability density the model gave to the observed (m, w) (Student-t for m, hurdle log-normal for w). Higher is better. A difference of D in log10 density means the density was 10^D times as high.
- Setting 1 = head `het_locked_d4c_uses_lag1_w_in_scale_only`: the primary spread model, whose spread also uses last month's price range and the company's size (price-derived inputs). Setting 2 = head `homo_no_lag`: a constant spread, which uses no price information. Setting 2 isolates the measures more cleanly; setting 1's spread uses price-derived inputs.
- Delta_t of an intervention: in calendar month t, the company-weighted mean (Option 3a sampling weights, renormalised in the month) of [log10 density with the measures as they were] minus [log10 density with the intervention], in log10 density per company-month. Delta_t > 0 means the measures as they were scored better.
- SE_t, df and p: weighted standard error sqrt(n/(n-1) sum w_i^2 (d_i - Delta_t)^2) / sum w_i over the n companies of the month; df = Kish effective number of companies minus 1; p = one-sided Student-t probability of a Delta_t this large if the true mean were 0. BH = Benjamini-Hochberg false-discovery control at 5%, computed with exact fractions.
- Counted month: a calendar month (the month in which the prediction is made; the predicted month is the next one) with at least 5 scored companies, the floor below which the tracked Stage 6 summaries publish no monthly value.

## 3. Method (the AI's)

1. The frozen model of each entry is loaded and verified exactly as Stage 6 step S2 did, the rows are loaded only through the ledger-gated loader, and the Stage 6 scores are recomputed and compared with the saved S2 summary (overall score, both references, every month). The program's own prediction path, aggregation and engine call must agree with the Stage 6 path before anything else is computed.
2. Interventions on the fixed measures only (same frozen weights, gate thresholds, spread head and rows): `all_at_baseline` (every measure observed at the centre of the model's standardisation: network input 0, gate input 0, missing flag 0); `one_at_baseline:<measure>` (one measure so, the others as they were); `placebo_shift:<k>` (every measure replaced by its value k = 12, 24, ..., 84 months earlier, circularly: economy-level measures by calendar month from one table per home economy, company-level measures by position in the company's own months).
3. Per month and head: Delta_t, SE_t, df, one-sided p, BH over months; placebo comparison; one-at-a-time tests for the failure-month count; Spearman correlations of company-level measures with m and w; finite-difference sensitivity (not an attribution) and the share of company-months whose abnormal-value gate switches.

## 4. The student's network with the 8 fixed measures (Taiwan and US listings) (`cell46::joint_tw_us_primary::cell46_tanh_128`)

Set: quadrant Q4_18 (locked-test companies, months after 2018-12), view h1 (measures of a month predict the next month's range), company subset tw_test_a; 20078 rows (company-months) of 248 companies, prediction months 2019-01 to 2026-10 (94 calendar months). Kish effective number of companies: 24.86; frame label: "not established for the frame".

Reproduction gate: passed (absolute tolerance 1e-09; saved values not rounded). Largest own-path differences per head: setting 1 0.000000000000; setting 2 0.000000000000. Code files changed since the roster lock: 2.

Counts in calendar months of the set above (label: "Exploratory signal (unadjusted)"; frame: "not established for the frame"):

| head | counted months | all at baseline: Delta_t > 0 | p < 0.05 | BH 5% | real beats all 7 placebo shifts | expected if exchangeable | a single measure p < 0.05 | failure months (unadjusted) | a single measure BH 5% (months x measures) | failure months (BH) | total over all months, log10 density per company-month |
| :- | :- | :- | :- | :- | :- | :- | :- | :- | :- | :- | :- |
| setting 1 | 94 | 41 | 10 | 2 | 19 | 11.8 | 82 | 12 | 21 | 73 | -0.01076 (SE 0.01850, p 0.7168) |
| setting 2 | 94 | 38 | 11 | 2 | 20 | 11.8 | 88 | 6 | 51 | 43 | -0.00797 (SE 0.01321, p 0.7239) |

Counted months in which no single measure had a p-value (standard error 0 or df <= 0), which count as failure months under the reading above: setting 1 0; setting 2 0.

Per measure, one at a time at baseline (months of the counted set; total in log10 density per company-month):

| measure | kind | setting 1: Delta_t > 0 / p < 0.05 / BH | setting 2: Delta_t > 0 / p < 0.05 / BH |
| :- | :- | :- | :- |
| imf_real_gdp_growth | economy_level | 46 / 21 / 2; total 0.00034 | 48 / 19 / 2; total 0.00099 |
| home_m2_12m_pct | economy_level | 47 / 11 / 1; total 0.00053 | 47 / 15 / 4; total -0.00044 |
| home_cb_balance_sheet_12m_pct | economy_level | 33 / 6 / 1; total -0.00078 | 38 / 7 / 1; total -0.00094 |
| imf_gov_revenue_gdp | economy_level | 84 / 28 / 4; total 0.00992 | 83 / 36 / 13; total 0.00712 |
| imf_gov_balance_gdp | economy_level | 90 / 49 / 6; total 0.00453 | 87 / 58 / 20; total 0.00274 |
| imf_gov_debt_gdp | economy_level | 19 / 0 / 0; total -0.01983 | 21 / 0 / 0; total -0.01443 |
| imf_current_account_gdp | economy_level | 53 / 28 / 8; total -0.00350 | 65 / 37 / 26; total -0.00039 |
| share_issuance_12m | company_level | 86 / 29 / 1; total 0.00412 | 86 / 32 / 5; total 0.00277 |

"Highly correlated": Spearman correlation per month across the month's companies (unweighted):

| measure | within-month correlation | months |
| :- | :- | :- |
| home_cb_balance_sheet_12m_pct | not defined within a month: one value per home economy | distinct values per month: 2 to 2 |
| home_m2_12m_pct | not defined within a month: one value per home economy | distinct values per month: 2 to 2 |
| imf_current_account_gdp | not defined within a month: one value per home economy | distinct values per month: 3 to 4 |
| imf_gov_balance_gdp | not defined within a month: one value per home economy | distinct values per month: 3 to 4 |
| imf_gov_debt_gdp | not defined within a month: one value per home economy | distinct values per month: 3 to 4 |
| imf_gov_revenue_gdp | not defined within a month: one value per home economy | distinct values per month: 3 to 4 |
| imf_real_gdp_growth | not defined within a month: one value per home economy | distinct values per month: 3 to 4 |
| share_issuance_12m | 94 months with a correlation | two-sided p < 0.05 with m: 13 months; with w: 20 months; either: 29 months (Exploratory signal (unadjusted)) |

Sensitivity (finite differences, not an attribution; derivative of log10 density per standardised unit of the gate input; months in which the measure had the largest weighted mean absolute derivative; gate switches as company-months with a switch / company-months with a value):

| h | measure | setting 1: months largest | setting 2: months largest | gate switches |
| :- | :- | :- | :- | :- |
| 0.01 | imf_real_gdp_growth | 7 | 1 | 0 / 19759 |
| 0.01 | home_m2_12m_pct | 0 | 0 | 0 / 19633 |
| 0.01 | home_cb_balance_sheet_12m_pct | 0 | 0 | 0 / 19633 |
| 0.01 | imf_gov_revenue_gdp | 0 | 0 | 0 / 19759 |
| 0.01 | imf_gov_balance_gdp | 0 | 0 | 0 / 19759 |
| 0.01 | imf_gov_debt_gdp | 87 | 93 | 15 / 19759 |
| 0.01 | imf_current_account_gdp | 0 | 0 | 0 / 19759 |
| 0.01 | share_issuance_12m | 0 | 0 | 10 / 19155 |
| 0.1 | imf_real_gdp_growth | 8 | 1 | 0 / 19759 |
| 0.1 | home_m2_12m_pct | 0 | 0 | 377 / 19633 |
| 0.1 | home_cb_balance_sheet_12m_pct | 0 | 0 | 522 / 19633 |
| 0.1 | imf_gov_revenue_gdp | 0 | 0 | 0 / 19759 |
| 0.1 | imf_gov_balance_gdp | 0 | 0 | 0 / 19759 |
| 0.1 | imf_gov_debt_gdp | 86 | 93 | 61 / 19759 |
| 0.1 | imf_current_account_gdp | 0 | 0 | 1810 / 19759 |
| 0.1 | share_issuance_12m | 0 | 0 | 113 / 19155 |

Baseline diagnostics (rows of the set; gate input at which the training network input crosses 0, and whether its magnitude lies below the gate's threshold 1.960):

| measure | kind | rows unobserved | missing flag | gate input at network 0 | status | same gate state |
| :- | :- | :- | :- | :- | :- | :- |
| home_cb_balance_sheet_12m_pct | economy_level | 445 | False | 0.0000 | same_value | True |
| home_m2_12m_pct | economy_level | 445 | True | 0.0754 | interpolated | True |
| imf_current_account_gdp | economy_level | 319 | True | 0.0000 | same_value | True |
| imf_gov_balance_gdp | economy_level | 319 | True | 0.0000 | same_value | True |
| imf_gov_debt_gdp | economy_level | 319 | True | 0.0000 | same_value | True |
| imf_gov_revenue_gdp | economy_level | 319 | True | 0.0000 | same_value | True |
| imf_real_gdp_growth | economy_level | 319 | True | 0.0000 | same_value | True |
| share_issuance_12m | company_level | 923 | False | 0.0635 | interpolated | True |

## 5. The student's network with the 14 fixed measures (US listings only) (`cell46::us_adapted_primary::cell46_tanh_128`)

Set: quadrant Q4_18 (locked-test companies, months after 2018-12), view h1 (measures of a month predict the next month's range), company subset tw_test_a; 1143 rows (company-months) of 15 companies, prediction months 2019-01 to 2026-10 (94 calendar months). Kish effective number of companies: 14.43; frame label: "not established for the frame".

Reproduction gate: passed (absolute tolerance 1e-09; saved values not rounded). Largest own-path differences per head: setting 1 0.000000000000; setting 2 0.000000000000. Code files changed since the roster lock: 2.

**Constant predictor:** the predictions on the evaluation rows have standard deviations 0.000000000088 (m) and 0.000000000725 (ln w), below 1e-06: the model does not use its inputs, so the counts below are not a test of the measures.

Counts in calendar months of the set above (label: "Exploratory signal (unadjusted)"; frame: "not established for the frame"):

| head | counted months | all at baseline: Delta_t > 0 | p < 0.05 | BH 5% | real beats all 7 placebo shifts | expected if exchangeable | a single measure p < 0.05 | failure months (unadjusted) | a single measure BH 5% (months x measures) | failure months (BH) | total over all months, log10 density per company-month |
| :- | :- | :- | :- | :- | :- | :- | :- | :- | :- | :- | :- |
| setting 1 | 94 | 62 | 20 | 2 | 11 | 11.8 | 64 | 30 | 0 | 94 | 0.00000 (SE 0.00000, p 0.0551) |
| setting 2 | 94 | 69 | 25 | 3 | 10 | 11.8 | 68 | 26 | 0 | 94 | 0.00000 (SE 0.00000, p 0.0576) |

Counted months in which no single measure had a p-value (standard error 0 or df <= 0), which count as failure months under the reading above: setting 1 0; setting 2 0.

Per measure, one at a time at baseline (months of the counted set; total in log10 density per company-month):

| measure | kind | setting 1: Delta_t > 0 / p < 0.05 / BH | setting 2: Delta_t > 0 / p < 0.05 / BH |
| :- | :- | :- | :- |
| imf_real_gdp_growth | economy_level | 50 / 8 / 0; total 0.00000 | 51 / 6 / 0; total 0.00000 |
| home_m2_12m_pct | economy_level | 46 / 12 / 0; total -0.00000 | 55 / 16 / 0; total -0.00000 |
| home_cb_balance_sheet_12m_pct | economy_level | 54 / 15 / 0; total -0.00000 | 59 / 17 / 0; total -0.00000 |
| imf_gov_revenue_gdp | economy_level | 53 / 16 / 0; total 0.00000 | 55 / 14 / 0; total 0.00000 |
| imf_gov_balance_gdp | economy_level | 48 / 13 / 0; total -0.00000 | 47 / 12 / 0; total 0.00000 |
| imf_gov_debt_gdp | economy_level | 54 / 16 / 0; total 0.00000 | 59 / 15 / 0; total 0.00000 |
| imf_current_account_gdp | economy_level | 47 / 12 / 0; total -0.00000 | 43 / 10 / 0; total -0.00000 |
| share_issuance_12m | company_level | 75 / 15 / 0; total 0.00000 | 84 / 18 / 0; total 0.00000 |
| us_rdpi_12m_pct | economy_level | 44 / 7 / 0; total -0.00000 | 43 / 6 / 0; total -0.00000 |
| operating_margin | company_level | 62 / 19 / 0; total 0.00000 | 71 / 19 / 0; total 0.00000 |
| gross_profitability | company_level | 30 / 2 / 0; total -0.00000 | 31 / 3 / 0; total -0.00000 |
| debt_to_assets | company_level | 66 / 12 / 0; total 0.00000 | 70 / 9 / 0; total 0.00000 |
| net_debt_to_assets | company_level | 60 / 13 / 0; total 0.00000 | 64 / 11 / 0; total 0.00000 |
| cash_to_assets | company_level | 73 / 13 / 0; total 0.00000 | 74 / 15 / 0; total 0.00000 |

"Highly correlated": Spearman correlation per month across the month's companies (unweighted):

| measure | within-month correlation | months |
| :- | :- | :- |
| cash_to_assets | 94 months with a correlation | two-sided p < 0.05 with m: 8 months; with w: 17 months; either: 23 months (Exploratory signal (unadjusted)) |
| debt_to_assets | 94 months with a correlation | two-sided p < 0.05 with m: 5 months; with w: 6 months; either: 10 months (Exploratory signal (unadjusted)) |
| gross_profitability | 94 months with a correlation | two-sided p < 0.05 with m: 8 months; with w: 12 months; either: 20 months (Exploratory signal (unadjusted)) |
| home_cb_balance_sheet_12m_pct | not defined within a month: one value per home economy | distinct values per month: 1 to 1 |
| home_m2_12m_pct | not defined within a month: one value per home economy | distinct values per month: 1 to 1 |
| imf_current_account_gdp | not defined within a month: one value per home economy | distinct values per month: 2 to 3 |
| imf_gov_balance_gdp | not defined within a month: one value per home economy | distinct values per month: 2 to 3 |
| imf_gov_debt_gdp | not defined within a month: one value per home economy | distinct values per month: 2 to 3 |
| imf_gov_revenue_gdp | not defined within a month: one value per home economy | distinct values per month: 2 to 3 |
| imf_real_gdp_growth | not defined within a month: one value per home economy | distinct values per month: 2 to 3 |
| net_debt_to_assets | 94 months with a correlation | two-sided p < 0.05 with m: 5 months; with w: 8 months; either: 11 months (Exploratory signal (unadjusted)) |
| operating_margin | 94 months with a correlation | two-sided p < 0.05 with m: 7 months; with w: 11 months; either: 17 months (Exploratory signal (unadjusted)) |
| share_issuance_12m | 94 months with a correlation | two-sided p < 0.05 with m: 7 months; with w: 25 months; either: 29 months (Exploratory signal (unadjusted)) |
| us_rdpi_12m_pct | not defined within a month: one value per home economy | distinct values per month: 1 to 1 |

Sensitivity (finite differences, not an attribution; derivative of log10 density per standardised unit of the gate input; months in which the measure had the largest weighted mean absolute derivative; gate switches as company-months with a switch / company-months with a value):

| h | measure | setting 1: months largest | setting 2: months largest | gate switches |
| :- | :- | :- | :- | :- |
| 0.01 | imf_real_gdp_growth | 0 | 0 | 0 / 824 |
| 0.01 | home_m2_12m_pct | 3 | 3 | 0 / 698 |
| 0.01 | home_cb_balance_sheet_12m_pct | 46 | 52 | 0 / 698 |
| 0.01 | imf_gov_revenue_gdp | 0 | 0 | 0 / 824 |
| 0.01 | imf_gov_balance_gdp | 0 | 0 | 0 / 824 |
| 0.01 | imf_gov_debt_gdp | 0 | 0 | 3 / 824 |
| 0.01 | imf_current_account_gdp | 0 | 0 | 0 / 824 |
| 0.01 | share_issuance_12m | 20 | 10 | 0 / 952 |
| 0.01 | us_rdpi_12m_pct | 0 | 0 | 0 / 698 |
| 0.01 | operating_margin | 25 | 29 | 0 / 987 |
| 0.01 | gross_profitability | 0 | 0 | 0 / 748 |
| 0.01 | debt_to_assets | 0 | 0 | 0 / 765 |
| 0.01 | net_debt_to_assets | 0 | 0 | 0 / 775 |
| 0.01 | cash_to_assets | 0 | 0 | 0 / 1126 |
| 0.1 | imf_real_gdp_growth | 0 | 0 | 0 / 824 |
| 0.1 | home_m2_12m_pct | 3 | 3 | 1 / 698 |
| 0.1 | home_cb_balance_sheet_12m_pct | 48 | 50 | 5 / 698 |
| 0.1 | imf_gov_revenue_gdp | 0 | 0 | 0 / 824 |
| 0.1 | imf_gov_balance_gdp | 0 | 0 | 0 / 824 |
| 0.1 | imf_gov_debt_gdp | 0 | 0 | 3 / 824 |
| 0.1 | imf_current_account_gdp | 0 | 0 | 0 / 824 |
| 0.1 | share_issuance_12m | 18 | 11 | 0 / 952 |
| 0.1 | us_rdpi_12m_pct | 0 | 0 | 3 / 698 |
| 0.1 | operating_margin | 25 | 30 | 1 / 987 |
| 0.1 | gross_profitability | 0 | 0 | 0 / 748 |
| 0.1 | debt_to_assets | 0 | 0 | 11 / 765 |
| 0.1 | net_debt_to_assets | 0 | 0 | 0 / 775 |
| 0.1 | cash_to_assets | 0 | 0 | 7 / 1126 |

Baseline diagnostics (rows of the set; gate input at which the training network input crosses 0, and whether its magnitude lies below the gate's threshold 1.960):

| measure | kind | rows unobserved | missing flag | gate input at network 0 | status | same gate state |
| :- | :- | :- | :- | :- | :- | :- |
| cash_to_assets | company_level | 17 | True | 0.1222 | interpolated | True |
| debt_to_assets | company_level | 378 | True | 0.0044 | interpolated | True |
| gross_profitability | company_level | 395 | True | 0.0323 | interpolated | True |
| home_cb_balance_sheet_12m_pct | economy_level | 445 | True | 0.0000 | same_value | True |
| home_m2_12m_pct | economy_level | 445 | True | 0.1121 | interpolated | True |
| imf_current_account_gdp | economy_level | 319 | True | 0.0000 | same_value | True |
| imf_gov_balance_gdp | economy_level | 319 | True | 0.0000 | same_value | True |
| imf_gov_debt_gdp | economy_level | 319 | True | 0.0000 | same_value | True |
| imf_gov_revenue_gdp | economy_level | 319 | True | 0.0000 | same_value | True |
| imf_real_gdp_growth | economy_level | 319 | True | 0.0000 | same_value | True |
| net_debt_to_assets | company_level | 368 | True | 0.0142 | interpolated | True |
| operating_margin | company_level | 156 | True | -0.0855 | interpolated | True |
| share_issuance_12m | company_level | 191 | True | 0.0310 | interpolated | True |
| us_rdpi_12m_pct | economy_level | 445 | True | 0.0000 | same_value | True |

## 6. Limits

- The counts hold for these frozen models only: they measure the measures' contribution given this network, its weights and its gate, not the measures' value as predictors in general.
- Economy-level measures are one value per economy and month, shared by all companies of that economy; within a month they cannot separate companies, and their monthly gain is carried by the network's response to the economy's level.
- The baseline lies outside the distribution of the test period (a measure is never at its centre in every row), and the placebo shifts misalign the measures with the months; both interventions move the inputs to places the model may treat differently from the real data for reasons other than the measures' information.
- Setting 1's spread uses price-derived inputs (last month's price range and the company's size); setting 2 (constant spread) isolates the measures more cleanly.
- Post hoc and exploratory: the method was chosen after the test results were known; months are serially dependent, so the per-month p-values and the Benjamini-Hochberg counts are not confirmatory.
- Conditional on the months that happened (added on 2026-12-21 by the main conversation, Claude Opus 5.5 at effort max): the standard error of a month is taken over that month's companies with the month's market outcome held fixed, and the standard error of the total over all months is taken over the companies' means across the months of the test period. A month counts as a gain when the measures raised the score across that month's companies; this also happens without any information in the measures, when a measure shifts most companies' predictions in one direction and that month's prices happened to move the same way. The per-month counts (and the failure months, which rest on them) therefore do not show that the measures carry information. Whether the gains are more than such chance alignment can only be asked across months: by the total over all months and by the comparison with the placebo shifts, whose expected count holds if the real alignment and the shifts were exchangeable, while the dependence of the months makes its spread larger than a binomial one.
- The student's network with the 14 fixed measures (US listings only): the Kish effective number of companies of the slot is 14.43, below 30: "not established for the frame".
- The student's network with the 14 fixed measures (US listings only) is a constant predictor on the evaluation rows: its counts are not a test of the measures.
- The student's network with the 8 fixed measures (Taiwan and US listings): the Kish effective number of companies of the slot is 24.86, below 30: "not established for the frame".
- The baseline also replaces missing values (missingness carries information through the missing flags and the gate); for `home_m2_12m_pct` and the company-level measures the baseline is a point of the model's standardised inputs, not one raw value (see the baseline diagnostics).
- The finite-difference sensitivity is local and does not attribute the score; the gate is a step function and its gradient is 0 almost everywhere, so the gate-switch share is reported instead.

## Text offered for the write-up (draft of the AI, for the student to accept, change or drop)

In an exploratory re-scoring by the AI, the student's network with the 8 fixed measures (frozen on data up to 2018-12) was scored on the locked-test companies of test subset A (Taiwan and US listings), for predictions made in the months from 2019-01 to 2026-10, once with the measures as they were and once with all 8 measures set to the model's baseline (the centre of the model's own standardisation); the frozen model and the rows were the same otherwise. With a constant spread (setting 2, which uses no price information), 94 calendar months had at least 5 scored companies and were counted. In 38 of these 94 months, the measures as they were gave a higher company-weighted mean log10 probability density than the baseline; this gain had a one-sided p-value below 0.05 in 11 of the 94 months and passed the Benjamini-Hochberg correction at 5% over the counted months in 2 of the 94 months. In 6 of the 94 months, no single measure set alone to its baseline lowered that density with a one-sided p-value below 0.05 (failure months, reading 'useful' as this gain). With the primary spread model (setting 1, whose spread also uses last month's price range and the company's size), the four counts were 41, 10, 2 and 12 of 94 counted months. Over all counted months together, the difference between the measures as they were and the baseline was -0.00797 (setting 2) and -0.01076 (setting 1) log10 density per company-month, with one-sided p-values for a gain of 0.72 and 0.72. A month counts as a gain when the measures raised the score across that month's companies, which can also happen by chance when the measures shift most predictions in the direction in which that month's prices happened to move; the measures as they were beat all 7 versions of themselves shifted by 12 to 84 months in 20 (setting 2) and 19 (setting 1) of the counted months, against 11.8 expected if the alignment with the months did not matter. These counts hold for this frozen model only and are exploratory (the method was chosen after the test results were known), not established for the frame, because the effective number of companies (Kish) of the slot is 24.9, below 30.
