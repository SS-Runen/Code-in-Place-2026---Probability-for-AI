# Stage 6 Chain-Rule Derivatives, Multi-Slot Month Attribution, Epistemic Hierarchy, and Contribution Audit

**Generated programmatically** by `Data analysis/stage6_attribution_and_derivatives.py` from verified frozen Stage 6 models and ledger-authorized opened quadrants. Re-run with `--check` to verify exact byte-for-byte match against `Data pipeline/Replication snapshots/stage6_attribution_and_derivatives_summary.json` and this file.

> **Privacy & scope:** Aggregates only — zero individual stock prices, tickers, `entity_id` strings, or `/home/` paths. All `50` frozen code/config files listed in `stage6_roster_lock_v1.json` remain unmodified (`0` hash changes). Under-powered locked-test cells (`Kish n_eff < 30`) carry the mandatory Governance `§3.2` label **`"not established for the frame"`**; post-cutoff open-company cells (`Q3_18` `n_eff = 51.30`, `Q3_22` `n_eff = 31.18–47.88`) meet `n_eff >= 30` and carry **`"established"`**.

## 1. Exact Mathematical Connection to Week 3 & Week 5 (Chain-Rule Derivatives)

Following **Week 3 (`W3. Gradient Ascent. Maximum Likelihood.ipynb` and Section 3 slides)** and **Week 5 (`W5. Deep Learning. Inside a Large Language Model.ipynb`)**, the Stage 6 score is a base-10 log-likelihood:

- **Prediction Jacobian (how much the model moves its prediction per +1 baseline SD of input `z_j`):** `dm_hat/dz_j` and `dz_hat/dz_j`, chained through `robust_softsign` (`s'(u) = 1 / (1 + |u|)^2` where applied), the frozen abnormal-value gate multiplier, and the 128-unit `tanh` layer (`1 - H2^2`).
- **Upstream Score Gradient (how steeply the `log10` score penalizes error):** `dScore_m/dm_hat = ((nu + 1)(m - m_hat)) / ((nu * var_m + (m - m_hat)^2) * ln 10)` and `dScore_w/dz_hat = (ln w - z_hat) / (var_z * ln 10)` on `w > 0` (`0` on `w = 0`).
- **Chain-Rule Score Derivative:** `dScore/dz_j = (dScore_m/dm_hat)(dm_hat/dz_j) + (dScore_w/dz_hat)(dz_hat/dz_j)`.

**Critical diagnostic trap:** Because `(dScore/dy_hat)` equals **zero** when a prediction is exact and **spikes** when the residual `y - y_hat` is large, a huge `|dScore/dz_j|` often flags an input that pushed predictions *away* from realized prices (an **error lever**), not one that predicted accurately. Every slot below verifies the analytical chain rule against central finite differences (`h = 1e-5`) on all non-gate-switching observed rows.

## 2. Multi-Slot Summary Across All 6 Active Frozen Cell 46 Models

| Slot | `n_rows` / `n_cos` | `Kish n_eff` (Frame) | Counted Months | FD Verify | S1 `all_at_base` Δ (p) | S2 `all_at_base` Δ (p) | S1 Fail Mo (unadj / BH) | S2 Fail Mo (unadj / BH) | S1 Placebo Beats (Exp) | S2 Placebo Beats (Exp) | S1 ρ(`|dS/dz|`, Gain) | S2 ρ(`|dS/dz|`, Gain) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `fixed_8_2018_h1_q4` | 20078 / 248 | 24.86 (`not established for the frame`) | 94 | `PASS` | -0.01076 (0.717) | -0.00797 (0.724) | 12 / 73 | 6 / 43 | 19 (11.8) | 20 (11.8) | -0.643 | -0.333 |
| `fixed_8_2018_h1_q3` | 13852 / 179 | 51.30 (`established`) | 94 | `PASS` | -0.14165 (0.858) | -0.09281 (0.855) | 7 / 24 | 4 / 21 | 18 (11.8) | 19 (11.8) | -0.833 | -0.810 |
| `fixed_8_2018_tier1_q4` | 20280 / 248 | 24.86 (`not established for the frame`) | 95 | `PASS` | +0.00091 (0.464) | +0.00059 (0.469) | 21 / 57 | 17 / 45 | 19 (11.9) | 14 (11.9) | +0.048 | +0.214 |
| `fixed_14_2018_tier1_q4` | 1155 / 15 | 14.43 (`not established for the frame`) | 95 | `PASS` | +0.04807 (0.131) | +0.05767 (0.127) | 27 / 94 | 29 / 93 | 15 (11.9) | 15 (11.9) | +0.543 | +0.560 |
| `fixed_14_2022_h1_q4` | 571 / 13 | 12.52 (`not established for the frame`) | 46 | `PASS` | +0.06011 (0.098) | +0.05403 (0.167) | 6 / 46 | 7 / 46 | 11 (11.5) | 9 (11.5) | +0.363 | +0.433 |
| `fixed_14_2022_h1_q3` | 1279 / 33 | 31.18 (`established`) | 46 | `PASS` | +0.03919 (0.154) | +0.02955 (0.292) | 3 / 35 | 5 / 39 | 7 (11.5) | 5 (11.5) | +0.090 | +0.068 |

**Constant-predictor audit slots excluded from active attribution:**

- `fixed_14_2018_h1_q4` (`1143` rows, `15` cos, `best_hparams = {'tau_p': 0.05, 'tau_frac': 0.5, 'l2_weight_decay': 1.0, 'inner_cv_search_mode': 'factored_gate_then_l2'}`): `sd(pred_m) = 8.83e-11`, `sd(pred_z) = 7.25e-10` — Fitted model collapsed to a constant predictor under inner-CV L2=1.0; excluded from active derivative attribution.
- `fixed_8_2022_h1_q4` (`10170` rows, `235` cos, `best_hparams = {'tau_p': 0.05, 'tau_frac': 0.2, 'l2_weight_decay': 1.0, 'inner_cv_search_mode': 'factored_gate_then_l2'}`): `sd(pred_m) = 7.48e-13`, `sd(pred_z) = 1.06e-11` — Fitted model collapsed to a constant predictor under inner-CV L2=1.0; excluded from active derivative attribution.

## 3. Per-Slot Exact Chain-Rule Derivative & Intervention Tables

### 3.1 `fixed_8_2018_h1_q4` — Fixed-8 (TW+US), trained to 2018-12, next month (h=1), Q4_18 locked test (primary)

- **Frame:** `n_eff = 24.86` (`not established for the frame`), `94` counted months (`2019-01` to `2026-10`).
- **FD verification (`h = 1e-05`):** `max|Δ(dx/dz)| = 1.78e-06`, `max|Δ(dm_hat/dz)| = 2.21e-09`, `max|Δ(dz_hat/dz)| = 2.29e-07`, `max|Δ(dScore/dz)| = S1 5.50e-07 / S2 4.35e-07` (`PASS`).

| Feature | Transform | `mean|dm_hat/dz|` | `mean|dz_hat/dz|` | S1 `mean|dS/dz|` | S1 `mean(dS/dz)` | S1 Mo Largest | S1 `one_at_base` Δ (Mo > 0) | S2 `mean|dS/dz|` | S2 `one_at_base` Δ (Mo > 0) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `imf_gov_debt_gdp` | `macro_unsmoothed_z` | 0.00003 | 0.07614 | 0.05206 | -0.01601 | 86 | -0.01983 (19) | 0.04335 | -0.01443 (21) |
| `imf_current_account_gdp` | `macro_unsmoothed_z` | 0.00130 | 0.03995 | 0.02952 | -0.00860 | 0 | -0.00350 (53) | 0.02373 | -0.00039 (65) |
| `imf_real_gdp_growth` | `macro_unsmoothed_z` | 0.00334 | 0.01944 | 0.02831 | +0.00349 | 8 | +0.00034 (46) | 0.02255 | +0.00099 (48) |
| `imf_gov_revenue_gdp` | `macro_unsmoothed_z` | 0.00081 | 0.03966 | 0.02799 | +0.00845 | 0 | +0.00992 (84) | 0.02289 | +0.00712 (83) |
| `home_cb_balance_sheet_12m_pct` | `macro_unsmoothed_z` | 0.00113 | 0.02615 | 0.01891 | +0.00326 | 0 | -0.00078 (33) | 0.01527 | -0.00094 (38) |
| `imf_gov_balance_gdp` | `macro_unsmoothed_z` | 0.00000 | 0.02046 | 0.01396 | -0.00427 | 0 | +0.00453 (90) | 0.01164 | +0.00274 (87) |
| `home_m2_12m_pct` | `macro_robust_softsign` | 0.00031 | 0.01254 | 0.00777 | +0.00146 | 0 | +0.00053 (47) | 0.00672 | -0.00044 (47) |
| `share_issuance_12m` | `company_robust_softsign` | 0.00005 | 0.00564 | 0.00358 | +0.00026 | 0 | +0.00412 (86) | 0.00321 | +0.00277 (86) |

### 3.2 `fixed_8_2018_h1_q3` — Fixed-8 (TW+US), trained to 2018-12, next month (h=1), Q3_18 open post-cutoff (powered)

- **Frame:** `n_eff = 51.30` (`established`), `94` counted months (`2019-01` to `2026-10`).
- **FD verification (`h = 1e-05`):** `max|Δ(dx/dz)| = 1.78e-06`, `max|Δ(dm_hat/dz)| = 2.20e-09`, `max|Δ(dz_hat/dz)| = 2.28e-07`, `max|Δ(dScore/dz)| = S1 1.56e-07 / S2 1.88e-07` (`PASS`).

| Feature | Transform | `mean|dm_hat/dz|` | `mean|dz_hat/dz|` | S1 `mean|dS/dz|` | S1 `mean(dS/dz)` | S1 Mo Largest | S1 `one_at_base` Δ (Mo > 0) | S2 `mean|dS/dz|` | S2 `one_at_base` Δ (Mo > 0) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `imf_gov_debt_gdp` | `macro_unsmoothed_z` | 0.00004 | 0.07514 | 0.05422 | -0.02635 | 92 | -0.15111 (5) | 0.04331 | -0.09957 (10) |
| `imf_current_account_gdp` | `macro_unsmoothed_z` | 0.00130 | 0.03947 | 0.03055 | -0.01453 | 0 | -0.00386 (57) | 0.02380 | -0.00047 (68) |
| `imf_gov_revenue_gdp` | `macro_unsmoothed_z` | 0.00081 | 0.03920 | 0.02910 | +0.01415 | 0 | -0.00089 (46) | 0.02298 | -0.00066 (53) |
| `imf_real_gdp_growth` | `macro_unsmoothed_z` | 0.00333 | 0.01908 | 0.02756 | +0.00474 | 2 | +0.00218 (49) | 0.02212 | +0.00135 (47) |
| `home_cb_balance_sheet_12m_pct` | `macro_unsmoothed_z` | 0.00113 | 0.02615 | 0.01884 | +0.00668 | 0 | +0.00110 (25) | 0.01496 | +0.00086 (31) |
| `imf_gov_balance_gdp` | `macro_unsmoothed_z` | 0.00000 | 0.02021 | 0.01461 | -0.00711 | 0 | +0.01326 (74) | 0.01166 | +0.00901 (83) |
| `home_m2_12m_pct` | `macro_robust_softsign` | 0.00032 | 0.01283 | 0.00824 | +0.00187 | 0 | +0.00174 (34) | 0.00723 | +0.00087 (39) |
| `share_issuance_12m` | `company_robust_softsign` | 0.00005 | 0.00487 | 0.00275 | +0.00023 | 0 | +0.00290 (80) | 0.00244 | +0.00176 (80) |

### 3.3 `fixed_8_2018_tier1_q4` — Fixed-8 (TW+US), trained to 2018-12, same month (h=0), Q4_18 locked test

- **Frame:** `n_eff = 24.86` (`not established for the frame`), `95` counted months (`2019-01` to `2026-11`).
- **FD verification (`h = 1e-05`):** `max|Δ(dx/dz)| = 2.80e-09`, `max|Δ(dm_hat/dz)| = 4.83e-13`, `max|Δ(dz_hat/dz)| = 2.83e-11`, `max|Δ(dScore/dz)| = S1 1.57e-10 / S2 1.18e-10` (`PASS`).

| Feature | Transform | `mean|dm_hat/dz|` | `mean|dz_hat/dz|` | S1 `mean|dS/dz|` | S1 `mean(dS/dz)` | S1 Mo Largest | S1 `one_at_base` Δ (Mo > 0) | S2 `mean|dS/dz|` | S2 `one_at_base` Δ (Mo > 0) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `imf_gov_balance_gdp` | `macro_unsmoothed_z` | 0.00158 | 0.07663 | 0.05058 | -0.01271 | 95 | +0.01096 (79) | 0.04355 | +0.00763 (80) |
| `imf_gov_debt_gdp` | `macro_unsmoothed_z` | 0.00027 | 0.06595 | 0.04203 | -0.01092 | 0 | -0.00547 (36) | 0.03683 | -0.00402 (34) |
| `imf_current_account_gdp` | `macro_unsmoothed_z` | 0.00002 | 0.06375 | 0.04055 | -0.01053 | 0 | -0.00273 (67) | 0.03555 | +0.00071 (77) |
| `imf_real_gdp_growth` | `macro_unsmoothed_z` | 0.00051 | 0.03156 | 0.02052 | -0.00521 | 0 | +0.00549 (49) | 0.01780 | +0.00538 (49) |
| `imf_gov_revenue_gdp` | `macro_unsmoothed_z` | 0.00016 | 0.03068 | 0.01954 | +0.00507 | 0 | +0.00579 (74) | 0.01712 | +0.00413 (73) |
| `home_m2_12m_pct` | `macro_robust_softsign` | 0.00039 | 0.01582 | 0.00921 | +0.00148 | 0 | -0.00055 (52) | 0.00817 | -0.00137 (48) |
| `home_cb_balance_sheet_12m_pct` | `macro_unsmoothed_z` | 0.00032 | 0.00861 | 0.00568 | +0.00064 | 0 | -0.00058 (27) | 0.00487 | -0.00054 (31) |
| `share_issuance_12m` | `company_robust_softsign` | 0.00025 | 0.00374 | 0.00298 | -0.00023 | 0 | +0.00273 (81) | 0.00259 | +0.00205 (80) |

### 3.4 `fixed_14_2018_tier1_q4` — Fixed-14 (US only), trained to 2018-12, same month (h=0), Q4_18 locked test

- **Frame:** `n_eff = 14.43` (`not established for the frame`), `95` counted months (`2019-01` to `2026-11`).
- **FD verification (`h = 1e-05`):** `max|Δ(dx/dz)| = 2.80e-09`, `max|Δ(dm_hat/dz)| = 1.20e-12`, `max|Δ(dz_hat/dz)| = 6.16e-11`, `max|Δ(dScore/dz)| = S1 2.36e-10 / S2 1.29e-10` (`PASS`).

| Feature | Transform | `mean|dm_hat/dz|` | `mean|dz_hat/dz|` | S1 `mean|dS/dz|` | S1 `mean(dS/dz)` | S1 Mo Largest | S1 `one_at_base` Δ (Mo > 0) | S2 `mean|dS/dz|` | S2 `one_at_base` Δ (Mo > 0) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `operating_margin` | `company_robust_softsign` | 0.00053 | 0.13307 | 0.07815 | -0.02201 | 74 | +0.02078 (69) | 0.07492 | +0.01961 (70) |
| `home_cb_balance_sheet_12m_pct` | `macro_unsmoothed_z` | 0.00041 | 0.10307 | 0.07009 | -0.00683 | 5 | -0.00416 (65) | 0.06011 | +0.00086 (69) |
| `share_issuance_12m` | `company_robust_softsign` | 0.00043 | 0.08683 | 0.06602 | -0.00694 | 16 | +0.02174 (80) | 0.05746 | +0.02485 (80) |
| `cash_to_assets` | `company_robust_softsign` | 0.00010 | 0.06063 | 0.03833 | +0.00674 | 0 | +0.00733 (74) | 0.03676 | +0.00990 (73) |
| `imf_real_gdp_growth` | `macro_unsmoothed_z` | 0.00011 | 0.04357 | 0.02963 | -0.00033 | 0 | +0.00658 (35) | 0.02702 | +0.00420 (33) |
| `imf_gov_balance_gdp` | `macro_unsmoothed_z` | 0.00037 | 0.03886 | 0.02637 | -0.00030 | 0 | -0.00097 (65) | 0.02401 | +0.00281 (69) |
| `imf_gov_debt_gdp` | `macro_unsmoothed_z` | 0.00026 | 0.02917 | 0.01997 | -0.00023 | 0 | +0.00579 (55) | 0.01819 | +0.00355 (58) |
| `gross_profitability` | `company_robust_softsign` | 0.00037 | 0.02662 | 0.01804 | +0.00169 | 0 | -0.00994 (5) | 0.01587 | -0.01055 (4) |
| `net_debt_to_assets` | `company_robust_softsign` | 0.00030 | 0.02766 | 0.01704 | +0.00081 | 0 | -0.00622 (37) | 0.01551 | -0.00386 (37) |
| `us_rdpi_12m_pct` | `macro_unsmoothed_z` | 0.00114 | 0.01341 | 0.01281 | -0.00096 | 0 | -0.01328 (16) | 0.01023 | -0.01320 (11) |
| `imf_gov_revenue_gdp` | `macro_unsmoothed_z` | 0.00041 | 0.01702 | 0.01181 | -0.00014 | 0 | +0.00439 (79) | 0.01064 | +0.00462 (78) |
| `debt_to_assets` | `company_robust_softsign` | 0.00009 | 0.01761 | 0.01073 | -0.00145 | 0 | +0.01335 (76) | 0.00996 | +0.01463 (77) |
| `home_m2_12m_pct` | `macro_robust_softsign` | 0.00002 | 0.01208 | 0.00693 | +0.00241 | 0 | -0.01057 (21) | 0.00618 | -0.01087 (17) |
| `imf_current_account_gdp` | `macro_unsmoothed_z` | 0.00038 | 0.00625 | 0.00519 | -0.00006 | 0 | -0.00445 (11) | 0.00449 | -0.00567 (5) |

### 3.5 `fixed_14_2022_h1_q4` — Fixed-14 (US only), trained to 2022-12, next month (h=1), Q4_22 AI-era locked test

- **Frame:** `n_eff = 12.52` (`not established for the frame`), `46` counted months (`2023-01` to `2026-10`).
- **FD verification (`h = 1e-05`):** `max|Δ(dx/dz)| = 2.97e-09`, `max|Δ(dm_hat/dz)| = 6.22e-13`, `max|Δ(dz_hat/dz)| = 6.43e-11`, `max|Δ(dScore/dz)| = S1 1.16e-10 / S2 1.19e-10` (`PASS`).

| Feature | Transform | `mean|dm_hat/dz|` | `mean|dz_hat/dz|` | S1 `mean|dS/dz|` | S1 `mean(dS/dz)` | S1 Mo Largest | S1 `one_at_base` Δ (Mo > 0) | S2 `mean|dS/dz|` | S2 `one_at_base` Δ (Mo > 0) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `operating_margin` | `company_robust_softsign` | 0.00022 | 0.14504 | 0.09448 | -0.02421 | 44 | +0.02175 (33) | 0.08257 | +0.01184 (32) |
| `home_cb_balance_sheet_12m_pct` | `macro_unsmoothed_z` | 0.00094 | 0.10788 | 0.06960 | +0.01094 | 2 | +0.00396 (26) | 0.05384 | +0.00539 (30) |
| `cash_to_assets` | `company_robust_softsign` | 0.00030 | 0.09058 | 0.05981 | +0.01414 | 0 | +0.01970 (43) | 0.05176 | +0.02110 (41) |
| `imf_gov_debt_gdp` | `macro_unsmoothed_z` | 0.00030 | 0.05496 | 0.03713 | -0.01017 | 0 | -0.00265 (22) | 0.03059 | -0.00068 (25) |
| `share_issuance_12m` | `company_robust_softsign` | 0.00048 | 0.05591 | 0.03630 | +0.00557 | 0 | +0.02129 (45) | 0.03123 | +0.02332 (46) |
| `gross_profitability` | `company_robust_softsign` | 0.00032 | 0.05505 | 0.03348 | +0.00306 | 0 | -0.02161 (0) | 0.02766 | -0.01987 (0) |
| `net_debt_to_assets` | `company_robust_softsign` | 0.00016 | 0.03677 | 0.02499 | +0.00035 | 0 | +0.00054 (24) | 0.02029 | -0.00150 (18) |
| `imf_gov_balance_gdp` | `macro_unsmoothed_z` | 0.00032 | 0.03609 | 0.02465 | -0.00632 | 0 | +0.00412 (36) | 0.02020 | +0.00624 (43) |
| `imf_real_gdp_growth` | `macro_unsmoothed_z` | 0.00173 | 0.03129 | 0.02416 | +0.00660 | 0 | -0.00358 (6) | 0.01902 | -0.00516 (3) |
| `imf_gov_revenue_gdp` | `macro_unsmoothed_z` | 0.00174 | 0.02309 | 0.01976 | +0.00513 | 0 | +0.00729 (40) | 0.01525 | +0.01038 (43) |
| `home_m2_12m_pct` | `macro_robust_softsign` | 0.00032 | 0.02467 | 0.01634 | +0.00509 | 0 | -0.00407 (14) | 0.01236 | -0.00576 (8) |
| `imf_current_account_gdp` | `macro_unsmoothed_z` | 0.00034 | 0.01515 | 0.01061 | +0.00254 | 0 | -0.00221 (10) | 0.00862 | -0.00335 (3) |
| `us_rdpi_12m_pct` | `macro_unsmoothed_z` | 0.00095 | 0.01313 | 0.01058 | -0.00174 | 0 | -0.00299 (6) | 0.00768 | -0.00455 (4) |
| `debt_to_assets` | `company_robust_softsign` | 0.00004 | 0.01050 | 0.00702 | -0.00010 | 0 | +0.00797 (39) | 0.00581 | +0.00964 (44) |

### 3.6 `fixed_14_2022_h1_q3` — Fixed-14 (US only), trained to 2022-12, next month (h=1), Q3_22 AI-era open post-cutoff (powered)

- **Frame:** `n_eff = 31.18` (`established`), `46` counted months (`2023-01` to `2026-10`).
- **FD verification (`h = 1e-05`):** `max|Δ(dx/dz)| = 2.35e-06`, `max|Δ(dm_hat/dz)| = 1.22e-09`, `max|Δ(dz_hat/dz)| = 3.30e-07`, `max|Δ(dScore/dz)| = S1 1.53e-07 / S2 1.11e-07` (`PASS`).

| Feature | Transform | `mean|dm_hat/dz|` | `mean|dz_hat/dz|` | S1 `mean|dS/dz|` | S1 `mean(dS/dz)` | S1 Mo Largest | S1 `one_at_base` Δ (Mo > 0) | S2 `mean|dS/dz|` | S2 `one_at_base` Δ (Mo > 0) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `operating_margin` | `company_robust_softsign` | 0.00026 | 0.16792 | 0.11315 | -0.05391 | 46 | +0.02170 (33) | 0.11591 | +0.02927 (41) |
| `home_cb_balance_sheet_12m_pct` | `macro_unsmoothed_z` | 0.00094 | 0.10770 | 0.06744 | +0.02951 | 0 | -0.01097 (4) | 0.05854 | -0.00798 (2) |
| `cash_to_assets` | `company_robust_softsign` | 0.00025 | 0.07694 | 0.05024 | +0.01475 | 0 | +0.01741 (43) | 0.04474 | +0.02383 (44) |
| `imf_gov_debt_gdp` | `macro_unsmoothed_z` | 0.00029 | 0.05487 | 0.03462 | -0.01493 | 0 | -0.03361 (5) | 0.03341 | -0.05550 (4) |
| `share_issuance_12m` | `company_robust_softsign` | 0.00038 | 0.04429 | 0.02913 | +0.01021 | 0 | +0.00532 (30) | 0.02591 | +0.01174 (36) |
| `net_debt_to_assets` | `company_robust_softsign` | 0.00017 | 0.03954 | 0.02507 | +0.01226 | 0 | +0.00136 (37) | 0.02271 | -0.00195 (32) |
| `gross_profitability` | `company_robust_softsign` | 0.00024 | 0.04041 | 0.02364 | -0.01022 | 0 | -0.00409 (5) | 0.02366 | -0.00378 (3) |
| `imf_real_gdp_growth` | `macro_unsmoothed_z` | 0.00173 | 0.03118 | 0.02304 | +0.00824 | 0 | +0.00163 (37) | 0.02085 | +0.00143 (36) |
| `imf_gov_balance_gdp` | `macro_unsmoothed_z` | 0.00032 | 0.03606 | 0.02278 | -0.00987 | 0 | +0.00629 (38) | 0.02203 | +0.00926 (39) |
| `imf_gov_revenue_gdp` | `macro_unsmoothed_z` | 0.00174 | 0.02303 | 0.01886 | +0.00604 | 0 | -0.00089 (16) | 0.01664 | -0.00079 (12) |
| `home_m2_12m_pct` | `macro_robust_softsign` | 0.00031 | 0.02450 | 0.01424 | +0.00896 | 0 | -0.00697 (6) | 0.01192 | -0.00732 (5) |
| `us_rdpi_12m_pct` | `macro_unsmoothed_z` | 0.00095 | 0.01311 | 0.01074 | -0.00348 | 0 | -0.00061 (24) | 0.00866 | -0.00183 (14) |
| `imf_current_account_gdp` | `macro_unsmoothed_z` | 0.00034 | 0.01512 | 0.00980 | +0.00416 | 0 | -0.00060 (10) | 0.00939 | +0.00038 (12) |
| `debt_to_assets` | `company_robust_softsign` | 0.00004 | 0.01085 | 0.00702 | -0.00306 | 0 | +0.00598 (40) | 0.00590 | +0.00985 (40) |

## 4. Reconciliation: Why `all_at_baseline` Scored Above `intercept_only_null` in Setting 2

On `fixed_8_2018_h1_q4`, setting all 8 measures to their baselines yields constant center `(m_hat = +0.000521, z_hat = -1.947447)`, versus `null` training-mean center `(m_hat = -0.000309, z_hat = -1.945798)`, with calibrated Setting 2 spreads `(sd_m = 0.053933, sd_z = 0.695595)` for the network vs. `(sd_m = 0.053879, sd_z = 0.652099)` for `intercept_only_null`.

| Head | Real Score | `all_at_baseline` | Base Center + Null Spread | Null Score | Real − Null | Real − Base | Base − Null | Center Effect | Spread Effect |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Setting 1 (`null_ref`) | 0.516459 | 0.527216 | 0.560446 | 0.560672 | -0.044214 | -0.010757 | -0.033457 | -0.000226 | -0.033230 |
| Setting 2 (`intercept_only_null`) | 0.525862 | 0.533829 | 0.512305 | 0.512650 | +0.013213 | -0.007967 | +0.021179 | -0.000345 | +0.021524 |

## 5. Five-Tier Epistemic Attribution Hierarchy

| Tier | Comparison | Eval | Head | A − B | Density Factor | `n_eff` (Frame) |
| --- | --- | --- | --- | --- | --- | --- |
| Tier 1B (Feature Swap) | Pooled BP tanh-128: all-causal minus non-price (2018-12 -> Q4_18, S1) | `Q4_18` | Setting 1 | +0.17754 | 1.505× | 24.86 (`not established for the frame`) |
| Tier 1B (Feature Swap) | Pooled BP tanh-128: all-causal minus non-price (2018-12 -> Q4_18, S2) | `Q4_18` | Setting 2 | +0.13602 | 1.368× | 24.86 (`not established for the frame`) |
| Tier 1B (Feature Swap) | Pooled BP tanh-128: all-causal minus non-price (2018-12 -> Q3_18 powered, S1) | `Q3_18` | Setting 1 | +0.18711 | 1.539× | 51.30 (`established`) |
| Tier 1B (Feature Swap) | Pooled BP tanh-128: all-causal minus non-price (2022-12 -> Q4_22, S1; note non-price is constant) | `Q4_22` | Setting 1 | +0.15428 | 1.427× | 21.29 (`not established for the frame`) |
| Tier 1B (Feature Swap) | Pooled BP tanh-128: all-causal minus non-price (2022-12 -> Q3_22 powered, S1; note non-price is constant) | `Q3_22` | Setting 1 | +0.14154 | 1.385× | 47.88 (`established`) |
| Tier 1B (Feature Swap) | US-only BP tanh-128: all-causal minus non-price (2018-12 -> Q4_18, S1) | `Q4_18` | Setting 1 | +0.07202 | 1.180× | 14.43 (`not established for the frame`) |
| Tier 2 (Same Features) | Same 3 non-price inputs (2018-12 -> Q4_18, S1): tanh-128 minus gated linear | `Q4_18` | Setting 1 | +0.02662 | 1.063× | 24.86 (`not established for the frame`) |
| Tier 2 (Same Features) | Same 3 non-price inputs (2018-12 -> Q3_18 powered, S1): tanh-128 minus gated linear | `Q3_18` | Setting 1 | +0.04273 | 1.103× | 51.30 (`established`) |
| Tier 2 (Same Features) | Same 3 all-causal inputs + 6-mo window (2018-12 -> Q4_18, S1): GRU minus EWMA ridge | `Q4_18` | Setting 1 | +0.02124 | 1.050× | 24.86 (`not established for the frame`) |
| Tier 2 (Same Features) | Same 3 all-causal inputs (2018-12 -> Q4_18, S1): 6-mo GRU minus single-mo BP tanh-128 | `Q4_18` | Setting 1 | +0.04960 | 1.121× | 24.86 (`not established for the frame`) |
| Tier 2 (Same Features) | Same 2 all-causal inputs + 6-mo window (2022-12 -> Q4_22, S1): EWMA ridge minus GRU | `Q4_22` | Setting 1 | +0.00410 | 1.009× | 21.29 (`not established for the frame`) |
| Tier 2 (Same Features) | Same 2 all-causal inputs + 6-mo window (2022-12 -> Q3_22 powered, S1): EWMA ridge minus GRU | `Q3_22` | Setting 1 | -0.00034 | 0.999× | 47.88 (`established`) |
| Tier 3 (Gate + Features) | Fixed-8 (Gaussian gate) minus BP non-price (ECDF rank gate) on Q4_18 h1 S1 | `Q4_18` | Setting 1 | +0.07385 | 1.185× | 24.86 (`not established for the frame`) |
| Tier 3 (Gate + Features) | Fixed-8 (Gaussian gate) minus BP non-price (ECDF rank gate) on Q3_18 h1 S1 powered | `Q3_18` | Setting 1 | -0.06262 | 0.866× | 51.30 (`established`) |
| Tier 4 (Full Package) | Fixed-8 cell46 minus AI GRU (Q4_18 h1 S1): differs in architecture, 6-mo memory, gate, and inputs | `Q4_18` | Setting 1 | -0.15329 | 0.703× | 24.86 (`not established for the frame`) |
| Tier 4 (Full Package) | Fixed-8 cell46 minus AI GRU (Q4_18 h1 S2): differs in architecture, 6-mo memory, gate, and inputs | `Q4_18` | Setting 2 | -0.11336 | 0.770× | 24.86 (`not established for the frame`) |
| Tier 4 (Full Package) | Fixed-8 cell46 minus AI GRU (Q3_18 h1 S1 powered) | `Q3_18` | Setting 1 | -0.30545 | 0.495× | 51.30 (`established`) |

Open `Q1_18` (`h=1`) controlled ablations inside `cell46_abnormal_gated_nn` (`Stage 5`):

- `cell46::joint_tw_us_without_c1::cell46_tanh_128`: TB S1 `0.85710` / CS S1 `0.86937` | TB S2 `0.82004` / CS S2 `0.83510`.
- `cell46::joint_tw_us_empirical_rank_ablation::cell46_tanh_128`: TB S1 `0.84311` / CS S1 `0.87678` | TB S2 `0.80848` / CS S2 `0.83979`.
- `cell46::joint_tw_us_primary::cell46_tanh_128`: TB S1 `0.84199` / CS S1 `0.87542` | TB S2 `0.80773` / CS S2 `0.83844`.

## 6. Three-Tier Contribution Attribution Ledger (Grading Audit)

Corroborated strictly against `Log of analysis and data processing decisions, begun 2026-12-07.md` (Entries `1–345`) and Git history through `e79f283`:

| Contribution Tier | Documented Items | Observable Records |
| --- | --- | --- |
| **1. Student Independent** | Research question & monthly high/low target choice; initial `<= 10%` failure-month hypothesis and student definition of failure month (`Entry 327`); prohibition on `is_TW` / jurisdiction indicator predictors (`Entries 252, 272–273`); personal selection of `8` pooled + `6` U.S. fixed measures (`W6` Cell 46); `24`-family `14 Yes / 10 No` pre-test prior (`G1-25`); `128`-`tanh` 2-layer NN + normal-tail abnormal-value gating idea; `h ∈ {0, 1}` scope reduction (`Entry 305`); write-up prose in `## The question`, `## The data`, `## The model`, and `## The test` line 30; strict epistemic causality-attribution rules (`Entry 329` + `2026-12-21` prompt). | `Write-up Text.md` (lines 1–30), `W6 Alignment. Beyond PAI.ipynb`, Log Entries `252, 272, 303, 305, 327, 329`. |
| **2. Student Decision After AI Info/Analysis** | Approved Version 4 data plan (`Entry 149`); locked `D1–D6`, `H6-Split`, `W5_2004_tw_us_overlap`, `robust_softsign`, `Option M-A`, `NL-H2 pw_lin_iso`, `D4c het` (`Entries 257–273`); excluded data-collection cost from `G1-19` model tie-breaks (`Entry 299`); locked `10`-entry Stage 6 roster (`cell46_lit` dropped) & no-test-extension ruling (`Entries 311, 318`); confirmed `Option 1B` TWSE detail fetch, separate `*_train_to_2022/` folders (`Entry 316`), `Q2_18 -> Q4_18 -> Q3_18` sequence, and `inner_cv_kind = tb` (`Entries 314, 318, 322`); ordered `Secrets/` skip in `find_passages.py` (`Entry 344`); authorized AI drafts for `Write-up Text.md` `## The test`, `## Results`, and `## How sure are you?` (`Entry 325` + `2026-12-21` prompt). | Log Entries `149, 257–273, 299, 311, 314, 316, 318, 322, 325, 344`; `gate1_parameters_v1..v5.json`; `d02_preregistration_v1..v2.json`. |
| **3. AI Autonomous Execution (Gemini 4 Neon & Claude Fable 5.2 / Opus 5.5 / Sonnet 5.5)** | Provider terms audits, automated 16-segment pipeline orchestrator, lock/privacy guards, unit tests, Stage 0–5 diagnostics (`Suites 6–10`), `(m, w)` target math & `Option 2A` density scoring (`core/scoring.py`), AI candidate models (`bp_fs_*`, `ai_fs_sequence_model`), Stage 6 `508`-request `Option 1B` fetch & `S1..S8` live opening (`4d2c926`, `ba50f61`), Claude small-sample confidence & `Q4_18 h1` month attribution (`stage6_guess_scoring_and_confidence.py`, `stage6_measure_attribution_by_month.py`, `ce295d0`..`e79f283`), `Write-up Text.md` term-disambiguation pass (`a4c66d9`), and this multi-slot exact chain-rule derivative & epistemic hierarchy audit. | `Data pipeline/`, `Data analysis/`, `Replication snapshots/`, `Record of helper agent calls, begun 2026-12-07.tsv`, commits `4d2c926`, `ba50f61`, `ce295d0`, `a4c66d9`, `e79f283`. |

---
*Schema: `stage6_attribution_and_derivatives_v1` | Python: `3.10.12` | Claude `fixed_8 Q4_18 h1` parity: `PASS (tol=1e-09)`.*
