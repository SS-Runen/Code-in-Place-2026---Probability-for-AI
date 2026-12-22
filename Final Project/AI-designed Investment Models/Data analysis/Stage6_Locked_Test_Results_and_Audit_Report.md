# Stage 6 Locked-Test Evaluation Results and Audit Report

**Document status:** Complete live Stage 6 sequenced opening (`S1_OPEN_Q2_18` through `S8_OPEN_Q3_22`), generated programmatically on `2026-12-20` directly from `stage6_roster_lock_v1.json`, `opening_ledger.tsv`, the `8` step completion records, and all `8` tracked public `stage6_sequenced_*_summary.json` snapshots. No numbers in tables were hand-typed. *(Update `2026-12-21`: post-opening follow-up analyses and authorized `Write-up Text.md` `## The test` / `## Results` / `## How sure are you?` summaries were added afterward; see `§7` below.)*

> **Governance `§3.2` Frame-Generalization Notice (read first):** By the student's binding ruling (`Entry 311`), Stage 6 did **not** extend locked-test price downloads beyond the `263` Taiwan (`TWSE`) + `15` U.S. (`SEC`/Alpha Vantage) sealed companies already fetched in Stage 4. Consequently, every locked-test quadrant has realized Kish effective company count `n_eff_3a` below the pre-registered threshold of `30` (`21.29–24.86` for Group A Pooled `TW+US`; `14.43` for Group B `U.S.-only`). Therefore, **every locked-test primary and sensitivity table in this report carries the mandatory label `"not established for the frame"`** — results are valid out-of-sample measurements on the fetched sealed sample, **not** statistically powered generalizations to the full `11,681`-issuer universe. Post-cutoff open-company quadrants (`Q3_18` with `n_eff_3a = 51.30`, `Q3_22` with `n_eff_3a = 47.88`) meet `n_eff_3a >= 30` and carry the label `"established"`.

## 0. Plain-English Reader Guide, Units, Comparability Boundaries, and Pre-Registered Design

This report is written to be completely self-contained for any human reviewer (with or without AI assistance and without prior knowledge of internal repository codes), following `Agent_Governance_and_Quality_Gates.md §3.6`.

### 0.1 What is being predicted, and what a score means
- **Prediction targets (scale-free monthly price envelope):** For each company-month `t`, letting `A_t` be the prior month's split-only closing price (removing currency and share-price level differences between Taiwan `TWD` and U.S. `USD`), `H_t` the monthly high, and `L_t` the monthly low:
  - **Log-midpoint `m_t = 0.5 × ln(H_t × L_t / A_t^2)`:** captures average price level/movement relative to the prior month close, modeled with a heavy-tailed **Student-t** distribution whose degrees of freedom `ν` are estimated strictly on the training split (`ν = 3.26` pooled / `2.72` U.S. on `2018-12`; `3.10` pooled / `2.71` U.S. on `2022-12`).
  - **Log-range width `w_t = ln(H_t / L_t) ≥ 0`:** captures monthly volatility/spread, modeled with a **Hurdle-LogNormal** distribution (exact probability of zero-width months via Jeffreys estimate + LogNormal density on `w_t > 0`, Jacobian `1/w_t`; the linear transform `(m, w) ↔ (ln(H/A), ln(L/A))` has $2 \times 2$ Jacobian matrix determinant $|\det \mathbf{J}| = 1$, so densities are directly comparable; *notation:* 1D vectors use arrows $\vec{x}_t, \vec{s}_t$, 2D matrices/arrays use bold upper-case $\mathbf{J}$, and plain upper-case letters $H_t, L_t, A_t$ are scalar stock prices).
- **Views (active project-wide scope `h ∈ {0, 1}`):**
  - **`h1` (Tier 2, `h = 1`, PRIMARY):** 1-month-forward prediction using only economic/company information available at or before the prior month-end.
  - **`tier1` (Tier 1, `h = 0`, secondary):** same-month explanatory envelope model.
  - Multi-year horizons `h ∈ {12, 36, 60}` were formally retired project-wide (`gate1_parameters_v5.json`, `Entry 305`).
- **Primary metric — IPW `log10` Joint Predictive Likelihood (`IPW Score`):** Average $\log_{10} p(m_t, w_t \mid \vec{x}_t, \vec{s}_t)$ (per-row 1D predictor vector $\vec{x}_t$ and 1D spread-covariate vector $\vec{s}_t$) computed per company, then weighted across companies by inverse probability of inclusion (`Option 3a` primary, which excludes pre-2004 Taiwan delistings `2001-01-20..2003-11-12` from the feasible pool; `Option 3b` reports sensitivity with those delistings kept in the denominator). **Higher is better.** A gain of `Δ = +0.05` `log10` units means the model assigns **`10^0.05 ≈ 1.122×` higher geometric average probability density** to the actually observed monthly high-low outcome; `Δ = +0.10` means `1.259×`; `Δ = -0.10` means `0.794×` (20.6% worse).
- **Scale heads (never mixed in comparisons):**
  - **`het_locked_d4c_uses_lag1_w_in_scale_only` (`D4c het`, PRIMARY):** predicts residual uncertainty scale using prior-month width `lag1_w_gap` and company size `log10(mcap)` (zero jurisdiction flag `is_TW`).
  - **`homo_no_lag` (COMPANION):** constant residual scale with no lagged price volatility.
- **Constant-centre null references (take no predictor inputs; never competing candidates; do not label `"zero-input"`):**
  - **`null_ref`:** takes no predictor inputs and outputs the constant training-set mean `(m, w)` (`2018-12`: `m̂ = -0.000309, ẑ = -1.945798`) paired with the scale head's own uncertainty model (`D4c het` or `homo_no_lag`). Beating `null_ref` proves the features add genuine signal **beyond** company size and last month's volatility.
  - **`intercept_only_null`:** takes no predictor inputs and outputs the constant training-set mean `(m, w)` with constant scale (`2018-12` Setting 2: `σ_m = 0.053879, σ_z = 0.652099`). Distinct from post-opening frozen-network **`neutral baseline 0`** counterfactuals (`all_at_baseline` / `one_at_baseline` in `Stage6_Attribution_Derivatives_and_Contribution_Audit.md`), which keep frozen weights/cutoffs/spreads fixed and replace measures with standardized network input `0`, gate input `0` (below `|z| > 1.9600`), and missingness flag `0` (**not raw `0`**; softsign-smoothed measures verified to cross `0` at gate inputs `-0.0855..+0.1222`, giving identical gate state under both readings).
- **Winner rule (`G1-19` `50%` paired-SE tie-band):** First compute `best` (strictly highest full-precision `IPW Score`). Any model whose paired difference `d = score - best` satisfies `|d| ≤ 0.6745 × SE_eff` (where `SE_eff = max(SE_company, SE_time_block)` across `5` month blocks) is treated as tied with `best`. Among tied models, the winner is chosen lexicographically by `(lowest complexity_rank → fewest feature_count_slot → highest IPW Score → alphabetical id)`, **explicitly excluding data-collection cost** (`Entry 299`).
- **Strict comparability rules:** Never compare **Group A (Pooled `TW+US`)** against **Group B (`U.S.-only`)**, never compare **`D4c het`** against **`homo_no_lag`**, and note separately the pre-registered **`all_entries_of_group`** table (which includes both non-price and all-causal models) versus secondary **`no_past_price_candidates`** and **`with_past_price_candidates`** sub-tables. **Anti-jurisdiction ban (`§3.5`):** zero models receive `is_TW`, `model_stratum_id`, or country-suffixed macro splits.

### 0.2 Locked `10`-Entry Stage 6 Model Roster (`Entry 318`; `cell46_lit::*` excluded for numeric instability)

| Entry Key | Plain-English Description | Group | Origin | Past-Price Inputs Allowed? | Complexity Rank | `2018-12` Params (`h1` / `tier1`) | `2022-12` Workspace Folder |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `cell46::joint_tw_us_primary::cell46_tanh_128` | Student Original Fixed-8 Non-Price Gated Tanh-128 NN (Pooled TW+US) | `A_joint_tw_us` | `student_design` | No | `4` | `2188` / `2188` | `Data analysis/cell46_abnormal_gated_nn_train_to_2022/` |
| `cell46::us_adapted_primary::cell46_tanh_128` | Student Original Fixed-14 Non-Price Gated Tanh-128 NN (U.S.-Only) | `B_us_only` | `student_design` | No | `4` | `3986` / `3986` | `Data analysis/cell46_abnormal_gated_nn_train_to_2022/` |
| `cell46_bp::pooled_non_price_shared::bp_fs_cell46_tanh_128` | Student Best-Practices FS Non-Price Gated Tanh-128 NN (Pooled TW+US) | `A_joint_tw_us` | `student_design` | No | `4` | `775` / `774` | `Data analysis/cell46_best_practices_nn_train_to_2022/` |
| `cell46_bp::us_sec_non_price::bp_fs_cell46_tanh_128` | Student Best-Practices FS Non-Price Gated Tanh-128 NN (U.S.-Only) | `B_us_only` | `student_design` | No | `4` | `1031` / `1545` | `Data analysis/cell46_best_practices_nn_train_to_2022/` |
| `cell46_bp::pooled_all_causal_shared::bp_fs_cell46_tanh_128` | Student Best-Practices FS All-Causal Gated Tanh-128 NN (Pooled TW+US) | `A_joint_tw_us` | `student_design` | Yes | `4` | `903` / `1031` | `Data analysis/cell46_best_practices_nn_train_to_2022/` |
| `cell46_bp::us_sec_all_causal::bp_fs_cell46_tanh_128` | Student Best-Practices FS All-Causal Gated Tanh-128 NN (U.S.-Only) | `B_us_only` | `student_design` | Yes | `4` | `1802` / `1545` | `Data analysis/cell46_best_practices_nn_train_to_2022/` |
| `cell46_bp::pooled_non_price_shared::bp_fs_gated_linear` | AI #1: Best-Practices FS Non-Price Gated Linear (Pooled TW+US) | `A_joint_tw_us` | `ai_comparison` | No | `2` | `13` / `12` | `Data analysis/cell46_best_practices_nn_train_to_2022/` |
| `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru` | AI #2: FS Causal Residual GRU (Pooled TW+US) | `A_joint_tw_us` | `ai_comparison` | Yes | `5` | `340` / `366` | `Data analysis/ai_fs_sequence_model_train_to_2022/` |
| `ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge` | AI #3: FS Causal EWMA Ridge (Pooled TW+US) | `A_joint_tw_us` | `ai_comparison` | Yes | `2` | `26` / `32` | `Data analysis/ai_fs_sequence_model_train_to_2022/` |
| `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge` | AI #4: FS Causal EWMA Ridge (U.S.-Only) | `B_us_only` | `ai_comparison` | Yes | `2` | `68` / `56` | `Data analysis/ai_fs_sequence_model_train_to_2022/` |

### 0.3 What the `8` Sequenced Quadrants & Steps Are
- **Company split:** `Q1`/`Q3` are open training-side companies (`168` on `2018-12`, larger in `2022-12`); `Q2`/`Q4` are sealed locked-test companies (`278` aligned: `263` TW + `15` US; `TW-Test-A` primary keeps all `263` TW [`244` complete, `19` partial] + `15` US; `TW-Test-B` strict sensitivity keeps `223` TW + `15` US).
- **Time cutoffs:** `_18` uses `2018-12` (`Q1_18`/`Q2_18` ≤ `2018-12`; `Q3_18`/`Q4_18` = `2019-01..2026-11` covering COVID + AI eras). `_22` uses `2022-12` (`Q1_22`/`Q2_22` ≤ `2022-12`; `Q3_22`/`Q4_22` = `2023-01..2026-11` AI era only).
- **Leak-prevention order:** All `20` `2018-12` models were frozen **before** any opening (`stage6_roster_lock_v1.json`) and evaluated across `Q2_18` (`S1`), `Q4_18` (`S2`), `Q3_18` (`S3`), and the `2023-01+` slices (`S4`) **before** `Q1_22` was opened in `S5` to fit `20` completely separate `2022-12` models into `*_train_to_2022/` folders (`Entry 316`).

## 1. Sequenced Opening Audit, Option `1B` Fetch, Alignment, and Integrity Chain

- **Roster lock (`stage6_roster_lock_v1.json`):** `lock_version = 1`, frozen at `2026-12-20 16:20:54 +0800`, base `git_commit = 4d2c926f2acb81c5327231897c34cd499474e6be`, `code_manifest_files = 50`, `code_manifest_sha256 = cc5064419a2fefa4b64f321be00c54efd700bc05ddf73146c7db967f10dde44b`, `inner_cv_kind = "tb"` (student-confirmed horizon-purged time-block inner CV), Python `3.10.12` (`numpy 2.2.1`, `pandas 2.2.3`, `scipy 1.14.1`, `scikit-learn 1.6.0`).
- **Immutable ledger (`opening_ledger.tsv`):** `18` lines (`1` header + `17` data rows: `9` prior Stage 0–5 rows + `1` `STAGE6_ROSTER_LOCKED_V1` + `7` single-quadrant opening rows for `S1, S2, S3, S5, S6, S7, S8`; `S4` appended `0` rows). Public mirror is byte-identical (`SHA-256 = 7391a504135adddae3ed1b252456ca880d2504318aa5013844abbff2384b94e8`).
- **Option `1B` TWSE corporate-action detail fetch (post-`S1` ledger row, pre-alignment):** `508/508` fetched (`82` `TWTAVUDetail` + `426` `TWT49UDetail`, `0` errors, `0` remaining, `0` `stat_not_ok`, `0` requests to other hosts or price endpoints; `6` explicit-cash-dividend `TWT49U` list files skipped identically to Stage 3/4). On `S1` resume, `retained = 508` and `requests_sent = 0`.
- **Locked-test alignment (`align_locked_test`, separate `aligned_locked_test/` dir; `aligned_base_untouched = True`):** `278` companies aligned (`263` TW + `15` US; **`train_company_overlap_count = 0`**), `50886` monthly entries (`49519` Tier-1 and `49519` Tier-2 observed full-month rows), `1488` clean SEC fundamental rows, `274` `MI_INDEX` months (`0` TAIEX header mismatches), `255` `BWIBBU_d` months, `21362` macro panel rows, `4646` hashed input manifest files.
- **Cutoff isolation verification:** All `20` `2018-12` frozen artifacts live outside `*_train_to_2022/` (`is_refit_variant = false`); all `20` `2022-12` frozen artifacts live strictly inside `*_train_to_2022/` (`is_refit_variant = true`). Zero failed attempts across all `8/8` steps; `0` non-finite values written as null; `0` private entity identifiers or absolute home-directory paths across `stage6_roster_lock_v1.json`, `opening_ledger.tsv`, and all `8` summary JSONs.

| Step ID | Kind | Ledger Event / Scope | Failed Attempts | Models Verified/Fit | Results (`ok`/`not_ok`) | Comparisons (`ok`/`refused`) | Authorized Open | Authorized Locked Test | Prev SHA-256 (12) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `S1_OPEN_Q2_18` | `open_quadrant_and_score` | `LOCKED_TEST_OPENED_Q2_18` / `Q2_18` | `0` | `20` | `32` / `0` | `0` / `0` | `Q1_18` | `Q2_18` | `117896bf49c3` |
| `S2_OPEN_Q4_18` | `open_quadrant_and_score` | `LOCKED_TEST_OPENED_Q4_18` / `Q4_18` | `0` | `20` | `32` / `0` | `0` / `0` | `Q1_18` | `Q2_18,Q4_18` | `aa464b978b43` |
| `S3_OPEN_Q3_18` | `open_quadrant_and_score` | `QUADRANT_OPENED_Q3_18` / `Q3_18` | `0` | `20` | `20` / `0` | `0` / `0` | `Q1_18,Q3_18` | `Q2_18,Q4_18` | `d42c62215e49` |
| `S4_SCORE_2018_MODELS_ON_2023_ONWARD` | `score_slices_of_open_quadrants` | `none` / `none` | `0` | `20` | `52` / `0` | `0` / `0` | `Q1_18,Q3_18` | `Q2_18,Q4_18` | `c40110d2c64a` |
| `S5_OPEN_Q1_22_AND_FIT_2022_VARIANTS` | `open_training_quadrant_and_fit` | `QUADRANT_OPENED_Q1_22` / `Q1_22` | `0` | `20` | `0` / `0` | `0` / `0` | `Q1_18,Q1_22,Q3_18` | `Q2_18,Q4_18` | `e31863f659a0` |
| `S6_OPEN_Q2_22` | `open_quadrant_and_score` | `LOCKED_TEST_OPENED_Q2_22` / `Q2_22` | `0` | `20` | `32` / `0` | `0` / `0` | `Q1_18,Q1_22,Q3_18` | `Q2_18,Q2_22,Q4_18` | `c9734d9f92fb` |
| `S7_OPEN_Q4_22` | `open_quadrant_and_score` | `LOCKED_TEST_OPENED_Q4_22` / `Q4_22` | `0` | `20` | `32` / `0` | `32` / `0` | `Q1_18,Q1_22,Q3_18` | `Q2_18,Q2_22,Q4_18,Q4_22` | `3a170a429759` |
| `S8_OPEN_Q3_22` | `open_quadrant_and_score` | `QUADRANT_OPENED_Q3_22` / `Q3_22` | `0` | `20` | `20` / `0` | `20` / `0` | `Q1_18,Q1_22,Q3_18,Q3_22` | `Q2_18,Q2_22,Q4_18,Q4_22` | `362090a15337` |

### 1.1 Evaluation-Set Row Counts & Hash Fingerprints
| Step | Eval Label | Subset | View | Side | Context Quadrants | Eval Rows | Context Rows | `row_keys_sha256` (12) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `S1_OPEN_Q2_18` | `Q2_18` | `tw_test_a` | `tier1` | `locked_test_company` | `none` | `29239` | `0` | `9a1b32c9b4d6` |
| `S1_OPEN_Q2_18` | `Q2_18` | `tw_test_b` | `tier1` | `locked_test_company` | `none` | `26011` | `0` | `5269dcd4d578` |
| `S1_OPEN_Q2_18` | `Q2_18` | `tw_test_a` | `h1` | `locked_test_company` | `none` | `29239` | `0` | `44ae7f42d94e` |
| `S1_OPEN_Q2_18` | `Q2_18` | `tw_test_b` | `h1` | `locked_test_company` | `none` | `26011` | `0` | `50f79fece9db` |
| `S2_OPEN_Q4_18` | `Q4_18` | `tw_test_a` | `tier1` | `locked_test_company` | `Q2_18` | `20280` | `29239` | `75c96d3f51c1` |
| `S2_OPEN_Q4_18` | `Q4_18` | `tw_test_b` | `tier1` | `locked_test_company` | `Q2_18` | `17081` | `26011` | `7b5e07da0709` |
| `S2_OPEN_Q4_18` | `Q4_18` | `tw_test_a` | `h1` | `locked_test_company` | `Q2_18` | `20078` | `29239` | `c3bf0777e4c8` |
| `S2_OPEN_Q4_18` | `Q4_18` | `tw_test_b` | `h1` | `locked_test_company` | `Q2_18` | `16906` | `26011` | `519b339bcb87` |
| `S3_OPEN_Q3_18` | `Q3_18` | `open_train` | `tier1` | `train_company` | `Q1_18` | `13987` | `20349` | `68f3bb418dff` |
| `S3_OPEN_Q3_18` | `Q3_18` | `open_train` | `h1` | `train_company` | `Q1_18` | `13852` | `20349` | `95e3e8f4761d` |
| `S4_SCORE_2018_MODELS_ON_2023_ONWARD` | `Q4_18_rows_of_Q4_22` | `tw_test_a` | `tier1` | `locked_test_company` | `Q4_18,Q2_18` | `10383` | `39136` | `681dd7126e09` |
| `S4_SCORE_2018_MODELS_ON_2023_ONWARD` | `Q4_18_rows_of_Q4_22` | `tw_test_b` | `tier1` | `locked_test_company` | `Q4_18,Q2_18` | `8645` | `34447` | `1f28bc2efe8a` |
| `S4_SCORE_2018_MODELS_ON_2023_ONWARD` | `Q3_18_rows_of_Q3_22` | `open_train` | `tier1` | `train_company` | `Q3_18,Q1_18` | `7281` | `27055` | `de6c9acae35d` |
| `S4_SCORE_2018_MODELS_ON_2023_ONWARD` | `Q4_18_rows_of_Q4_22` | `tw_test_a` | `h1` | `locked_test_company` | `Q4_18,Q2_18` | `10170` | `38934` | `0cfda6635155` |
| `S4_SCORE_2018_MODELS_ON_2023_ONWARD` | `Q4_18_rows_of_Q4_22` | `tw_test_b` | `h1` | `locked_test_company` | `Q4_18,Q2_18` | `8467` | `34272` | `19755b2e7e43` |
| `S4_SCORE_2018_MODELS_ON_2023_ONWARD` | `Q3_18_rows_of_Q3_22` | `open_train` | `h1` | `train_company` | `Q3_18,Q1_18` | `7136` | `26920` | `732ee42009d3` |
| `S6_OPEN_Q2_22` | `Q2_22` | `tw_test_a` | `tier1` | `locked_test_company` | `none` | `39136` | `0` | `32c9681a6518` |
| `S6_OPEN_Q2_22` | `Q2_22` | `tw_test_b` | `tier1` | `locked_test_company` | `none` | `34447` | `0` | `e1bbfa134ed4` |
| `S6_OPEN_Q2_22` | `Q2_22` | `tw_test_a` | `h1` | `locked_test_company` | `none` | `39136` | `0` | `fa6abff79741` |
| `S6_OPEN_Q2_22` | `Q2_22` | `tw_test_b` | `h1` | `locked_test_company` | `none` | `34447` | `0` | `bdfe6fad1614` |
| `S7_OPEN_Q4_22` | `Q4_22` | `tw_test_a` | `tier1` | `locked_test_company` | `Q2_22` | `10383` | `39136` | `681dd7126e09` |
| `S7_OPEN_Q4_22` | `Q4_22` | `tw_test_b` | `tier1` | `locked_test_company` | `Q2_22` | `8645` | `34447` | `1f28bc2efe8a` |
| `S7_OPEN_Q4_22` | `Q4_22` | `tw_test_a` | `h1` | `locked_test_company` | `Q2_22` | `10170` | `39136` | `0cfda6635155` |
| `S7_OPEN_Q4_22` | `Q4_22` | `tw_test_b` | `h1` | `locked_test_company` | `Q2_22` | `8467` | `34447` | `19755b2e7e43` |
| `S8_OPEN_Q3_22` | `Q3_22` | `open_train` | `tier1` | `train_company` | `Q1_22` | `7281` | `27055` | `de6c9acae35d` |
| `S8_OPEN_Q3_22` | `Q3_22` | `open_train` | `h1` | `train_company` | `Q1_22` | `7136` | `27055` | `732ee42009d3` |

## 2. Pre-Registered Primary Result (`G1-19`) and Sensitivities

**Pre-registered slot:** Step **`S2_OPEN_Q4_18`**, Quadrant **`Q4_18` (`2019-01..2026-11` locked test, COVID + AI eras)**, View **`h1` (1-month forward)**, Subset **`tw_test_a` (`248` active companies: `233` TW + `15` US, `20,078` rows)**, Group **`A_joint_tw_us`**, Scale Head **`het_locked_d4c_uses_lag1_w_in_scale_only` (`D4c het`)**.

- **Primary `G1-19` Winner (pre-registered `all_entries_of_group`):** **`ai_seq::pooled_all_causal_shared::fs_causal_residual_gru::train_to_2018-12`** (`IPW Score 3a = 0.669750`, `Option 3b = 0.669559`, `Δ vs null_ref = +0.109078`, `10^Δ = 1.286×`, `p_two = 0.0037`, `4/5` time-block folds won; `Δ vs intercept_only_null = +0.157100`, `p_two = 0.0076`, `5/5` time-block folds won).
- **Frame-power tag (Governance `§3.2`):** **`not established for the frame`** (`n_eff_kish_3a = 24.8616 < 30`; `Option 3b n_eff = 25.2805`).
- **Key scientific insight:** Almost **100%** of the locked-test gain comes from predicting **monthly volatility/range width `w`**, **not** directional price movement `m` (for `fs_causal_residual_gru`: `Δ IPW_w = +0.11661`, `Δ IPW_m = -0.00753`, `ROC AUC(m > 0) = 0.5345`, `Brier Skill Score = -0.0256`). Meanwhile, **all three** `2018-12` non-price models scored **below** the `D4c het` constant-mean null (`0.560672`) — driven largely by severe `2019–2026` macro regime extrapolation (notably `epu_global_index`, where `48.63%` of rows had `|z| > 3`, `max |z| = 11.31`; see `§5.2`).

### 2.1 Primary Table (`TW-Test-A`, `D4c het`, `all_entries_of_group`) with `50%` Tie-Band & Subgroups
**Table key:** `Q4_18` | subset `tw_test_a` | view `h1` | group `A_joint_tw_us` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `24.8616` -> frame-power label: **`not established for the frame`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.560672`, `intercept_only_null` = `0.512650` | **`G1-19` winner:** `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru::train_to_2018-12` (`0.669750`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` | `w_RMSE` (pp) | `m_MAE` (pp) | Δ vs Best | `SE_eff` / `50%` bound | In `50%` band? | TW IPW (Δ null) | US IPW (Δ null) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AI #2 `fs_causal_residual_gru` all-causal **★** | ai_comparison | Yes | `0.669750` | `0.669559` | `+0.109078` (`1.286×`) | `0.0037` (`4/5`) | `+0.157100` | `28.76` | `8.05` | `+0.000000` | `0.00000` / `0.00000` | Yes | `1.0498` (`+0.0694`) | `0.5490` (`+0.1217`) |
| AI #3 `fs_causal_ewma_ridge` all-causal | ai_comparison | Yes | `0.648514` | `0.648275` | `+0.087842` (`1.224×`) | `0.0068` (`5/5`) | `+0.135864` | `29.08` | `8.11` | `-0.021237` | `0.00993` / `0.00670` | No | `1.0355` (`+0.0551`) | `0.5256` (`+0.0982`) |
| Student `cell46_bp` FS all-causal (`tanh_128`) | student_design | Yes | `0.620154` | `0.620141` | `+0.059482` (`1.147×`) | `0.0003` (`5/5`) | `+0.107504` | `30.25` | `8.05` | `-0.049597` | `0.03313` / `0.02234` | No | `1.0249` (`+0.0445`) | `0.4916` (`+0.0642`) |
| Student `cell46` fixed-8 non-price (`tanh_128`) | student_design | No | `0.516459` | `0.517668` | `-0.044214` (`0.903×`) | `0.2633` (`1/5`) | `+0.003809` | `32.42` | `7.93` | `-0.153292` | `0.07216` / `0.04867` | No | `0.9792` (`-0.0012`) | `0.3695` (`-0.0579`) |
| Student `cell46_bp` FS non-price (`tanh_128`) | student_design | No | `0.442610` | `0.444166` | `-0.118063` (`0.762×`) | `0.0492` (`0/5`) | `-0.070041` | `33.12` | `7.95` | `-0.227141` | `0.09439` / `0.06366` | No | `0.9698` (`-0.0106`) | `0.2752` (`-0.1522`) |
| AI #1 `bp_fs_gated_linear` non-price | ai_comparison | No | `0.415990` | `0.417547` | `-0.144683` (`0.717×`) | `0.0127` (`0/5`) | `-0.096660` | `33.48` | `7.93` | `-0.253761` | `0.09060` / `0.06111` | No | `0.9509` (`-0.0296`) | `0.2461` (`-0.1812`) |

### 2.2 Secondary Sensitivity: Strict `TW-Test-B` Subset (`D4c het`)
**Table key:** `Q4_18` | subset `tw_test_b` | view `h1` | group `A_joint_tw_us` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `24.8342` -> frame-power label: **`not established for the frame`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.563066`, `intercept_only_null` = `0.514978` | **`G1-19` winner:** `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru::train_to_2018-12` (`0.671712`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` | `w_RMSE` (pp) | `m_MAE` (pp) | Δ vs Best | `SE_eff` / `50%` bound | In `50%` band? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AI #2 `fs_causal_residual_gru` all-causal **★** | ai_comparison | Yes | `0.671712` | `0.671503` | `+0.108646` (`1.284×`) | `0.0039` (`4/5`) | `+0.156734` | `28.75` | `8.03` | `+0.000000` | `0.00000` / `0.00000` | Yes |
| AI #3 `fs_causal_ewma_ridge` all-causal | ai_comparison | Yes | `0.650618` | `0.650360` | `+0.087552` (`1.223×`) | `0.0070` (`5/5`) | `+0.135640` | `29.07` | `8.09` | `-0.021094` | `0.00992` / `0.00669` | No |
| Student `cell46_bp` FS all-causal (`tanh_128`) | student_design | Yes | `0.622472` | `0.622438` | `+0.059406` (`1.147×`) | `0.0003` (`5/5`) | `+0.107494` | `30.24` | `8.04` | `-0.049240` | `0.03315` / `0.02236` | No |
| Student `cell46` fixed-8 non-price (`tanh_128`) | student_design | No | `0.518666` | `0.519856` | `-0.044400` (`0.903×`) | `0.2615` (`1/5`) | `+0.003688` | `32.41` | `7.92` | `-0.153046` | `0.07220` / `0.04870` | No |
| Student `cell46_bp` FS non-price (`tanh_128`) | student_design | No | `0.445557` | `0.447087` | `-0.117509` (`0.763×`) | `0.0505` (`0/5`) | `-0.069421` | `33.10` | `7.94` | `-0.226155` | `0.09447` / `0.06372` | No |
| AI #1 `bp_fs_gated_linear` non-price | ai_comparison | No | `0.419404` | `0.420931` | `-0.143662` (`0.718×`) | `0.0135` (`0/5`) | `-0.095574` | `33.47` | `7.92` | `-0.252308` | `0.09070` / `0.06118` | No |

### 2.3 Secondary Companion Head: `homo_no_lag` (`TW-Test-A`)
**Table key:** `Q4_18` | subset `tw_test_a` | view `h1` | group `A_joint_tw_us` | head `homo_no_lag` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `24.8616` -> frame-power label: **`not established for the frame`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.512650`, `intercept_only_null` = `0.512650` | **`G1-19` winner:** `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru::train_to_2018-12` (`0.639227`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` | `w_RMSE` (pp) | `m_MAE` (pp) | Δ vs Best | `SE_eff` / `50%` bound | In `50%` band? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AI #2 `fs_causal_residual_gru` all-causal **★** | ai_comparison | Yes | `0.639227` | `0.638675` | `+0.126577` (`1.338×`) | `0.0012` (`5/5`) | `+0.126577` | `28.71` | `8.05` | `+0.000000` | `0.00000` / `0.00000` | Yes |
| AI #3 `fs_causal_ewma_ridge` all-causal | ai_comparison | Yes | `0.620649` | `0.620013` | `+0.107999` (`1.282×`) | `0.0026` (`5/5`) | `+0.107999` | `28.99` | `8.11` | `-0.018578` | `0.00634` / `0.00427` | No |
| Student `cell46_bp` FS all-causal (`tanh_128`) | student_design | Yes | `0.591676` | `0.591263` | `+0.079026` (`1.200×`) | `3.740e-05` (`5/5`) | `+0.079026` | `30.15` | `8.05` | `-0.047551` | `0.02636` / `0.01778` | No |
| Student `cell46` fixed-8 non-price (`tanh_128`) | student_design | No | `0.525862` | `0.526476` | `+0.013212` (`1.031×`) | `0.4501` (`4/5`) | `+0.013212` | `31.94` | `7.93` | `-0.113365` | `0.03783` / `0.02552` | No |
| Student `cell46_bp` FS non-price (`tanh_128`) | student_design | No | `0.455656` | `0.456593` | `-0.056994` (`0.877×`) | `0.0443` (`0/5`) | `-0.056994` | `32.89` | `7.95` | `-0.183571` | `0.06516` / `0.04395` | No |
| AI #1 `bp_fs_gated_linear` non-price | ai_comparison | No | `0.390616` | `0.391687` | `-0.122034` (`0.755×`) | `0.0198` (`0/5`) | `-0.122034` | `33.44` | `7.93` | `-0.248611` | `0.08862` / `0.05978` | No |

### 2.4 Secondary Input-Class Sub-Tables (`TW-Test-A`, `D4c het`): Non-Price Only vs. All-Causal Only
**Table key:** `Q4_18` | subset `tw_test_a` | view `h1` | group `A_joint_tw_us` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `no_past_price_candidates` (`secondary`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `24.8616` -> frame-power label: **`not established for the frame`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.560672`, `intercept_only_null` = `0.512650` | **`G1-19` winner:** `cell46::joint_tw_us_primary::cell46_tanh_128::train_to_2018-12` (`0.516459`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` | Δ vs Best | `SE_eff` / `50%` bound | In `50%` band? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Student `cell46` fixed-8 non-price (`tanh_128`) **★** | student_design | No | `0.516459` | `0.517668` | `-0.044214` (`0.903×`) | `0.2633` (`1/5`) | `+0.003809` | `+0.000000` | `0.00000` / `0.00000` | Yes |
| Student `cell46_bp` FS non-price (`tanh_128`) | student_design | No | `0.442610` | `0.444166` | `-0.118063` (`0.762×`) | `0.0492` (`0/5`) | `-0.070041` | `-0.073849` | `0.03076` / `0.02075` | No |
| AI #1 `bp_fs_gated_linear` non-price | ai_comparison | No | `0.415990` | `0.417547` | `-0.144683` (`0.717×`) | `0.0127` (`0/5`) | `-0.096660` | `-0.100469` | `0.03540` / `0.02388` | No |

**Table key:** `Q4_18` | subset `tw_test_a` | view `h1` | group `A_joint_tw_us` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `with_past_price_candidates` (`secondary`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `24.8616` -> frame-power label: **`not established for the frame`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.560672`, `intercept_only_null` = `0.512650` | **`G1-19` winner:** `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru::train_to_2018-12` (`0.669750`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` | Δ vs Best | `SE_eff` / `50%` bound | In `50%` band? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AI #2 `fs_causal_residual_gru` all-causal **★** | ai_comparison | Yes | `0.669750` | `0.669559` | `+0.109078` (`1.286×`) | `0.0037` (`4/5`) | `+0.157100` | `+0.000000` | `0.00000` / `0.00000` | Yes |
| AI #3 `fs_causal_ewma_ridge` all-causal | ai_comparison | Yes | `0.648514` | `0.648275` | `+0.087842` (`1.224×`) | `0.0068` (`5/5`) | `+0.135864` | `-0.021237` | `0.00993` / `0.00670` | No |
| Student `cell46_bp` FS all-causal (`tanh_128`) | student_design | Yes | `0.620154` | `0.620141` | `+0.059482` (`1.147×`) | `0.0003` (`5/5`) | `+0.107504` | `-0.049597` | `0.03313` / `0.02234` | No |

## 3. Complete `2018-12` Frozen Model Results Across `S1` (`Q2_18`), `S2` (`Q4_18`), `S3` (`Q3_18`), and `S4` (Unmodified on `2023+`)

Every table below separates **Group A (Pooled `TW+US`)** from **Group B (`U.S.-only`)** and **`D4c het`** from **`homo_no_lag`**. Full `tw_test_b` and `homo_no_lag` tables for every step remain stored verbatim in the corresponding `stage6_sequenced_*_summary.json` files.

### 3.1 `S1`: `Q2_18` Locked Test (`<= 2018-12`, In-Period Unseen Companies, `TW-Test-A`)

**Table key:** `Q2_18` | subset `tw_test_a` | view `h1` | group `A_joint_tw_us` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `22.2721` -> frame-power label: **`not established for the frame`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.899031`, `intercept_only_null` = `0.853436` | **`G1-19` winner:** `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru::train_to_2018-12` (`1.023344`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #2 `fs_causal_residual_gru` all-causal **★** | ai_comparison | Yes | `1.023344` | `1.021020` | `+0.124314` (`1.331×`) | `1.966e-09` (`5/5`) | `+0.169909` |
| AI #3 `fs_causal_ewma_ridge` all-causal | ai_comparison | Yes | `1.014849` | `1.012629` | `+0.115818` (`1.306×`) | `8.713e-07` (`5/5`) | `+0.161413` |
| Student `cell46_bp` FS all-causal (`tanh_128`) | student_design | Yes | `0.983906` | `0.981702` | `+0.084876` (`1.216×`) | `1.439e-06` (`5/5`) | `+0.130470` |
| Student `cell46` fixed-8 non-price (`tanh_128`) | student_design | No | `0.890150` | `0.888343` | `-0.008881` (`0.980×`) | `0.1828` (`2/5`) | `+0.036714` |
| AI #1 `bp_fs_gated_linear` non-price | ai_comparison | No | `0.879738` | `0.878112` | `-0.019292` (`0.957×`) | `0.3765` (`4/5`) | `+0.026303` |
| Student `cell46_bp` FS non-price (`tanh_128`) | student_design | No | `0.878105` | `0.876501` | `-0.020926` (`0.953×`) | `0.3308` (`2/5`) | `+0.024669` |

**Table key:** `Q2_18` | subset `tw_test_a` | view `h1` | group `B_us_only` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `11.8029` -> frame-power label: **`not established for the frame`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.864588`, `intercept_only_null` = `0.828117` | **`G1-19` winner:** `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge::train_to_2018-12` (`1.004008`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #4 `fs_causal_ewma_ridge` all-causal (US) **★** | ai_comparison | Yes | `1.004008` | `1.004008` | `+0.139420` (`1.379×`) | `5.618e-09` (`5/5`) | `+0.175891` |
| Student `cell46_bp` FS all-causal (`tanh_128`, US) | student_design | Yes | `0.983559` | `0.983559` | `+0.118971` (`1.315×`) | `1.367e-08` (`5/5`) | `+0.155442` |
| Student `cell46_bp` FS non-price (`tanh_128`, US) | student_design | No | `0.914827` | `0.914827` | `+0.050239` (`1.123×`) | `0.0081` (`5/5`) | `+0.086710` |
| Student `cell46` fixed-14 non-price (`tanh_128`, US) | student_design | No | `0.866075` | `0.866075` | `+0.001487` (`1.003×`) | `0.8205` (`4/5`) | `+0.037958` |

**Table key:** `Q2_18` | subset `tw_test_a` | view `tier1` | group `A_joint_tw_us` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `22.2721` -> frame-power label: **`not established for the frame`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.891578`, `intercept_only_null` = `0.853436` | **`G1-19` winner:** `ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge::train_to_2018-12` (`1.059602`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #3 `fs_causal_ewma_ridge` all-causal **★** | ai_comparison | Yes | `1.059602` | `1.057236` | `+0.168024` (`1.472×`) | `1.658e-07` (`5/5`) | `+0.206167` |
| AI #2 `fs_causal_residual_gru` all-causal | ai_comparison | Yes | `1.058545` | `1.056155` | `+0.166967` (`1.469×`) | `3.267e-11` (`5/5`) | `+0.205109` |
| Student `cell46_bp` FS all-causal (`tanh_128`) | student_design | Yes | `1.016514` | `1.014334` | `+0.124936` (`1.333×`) | `6.966e-08` (`5/5`) | `+0.163078` |
| Student `cell46_bp` FS non-price (`tanh_128`) | student_design | No | `0.899164` | `0.897470` | `+0.007586` (`1.018×`) | `0.6287` (`4/5`) | `+0.045728` |
| AI #1 `bp_fs_gated_linear` non-price | ai_comparison | No | `0.894015` | `0.892361` | `+0.002438` (`1.006×`) | `0.8757` (`3/5`) | `+0.040580` |
| Student `cell46` fixed-8 non-price (`tanh_128`) | student_design | No | `0.890141` | `0.888421` | `-0.001437` (`0.997×`) | `0.8396` (`2/5`) | `+0.036705` |

**Table key:** `Q2_18` | subset `tw_test_a` | view `tier1` | group `B_us_only` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `11.8029` -> frame-power label: **`not established for the frame`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.860624`, `intercept_only_null` = `0.828117` | **`G1-19` winner:** `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge::train_to_2018-12` (`1.028683`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #4 `fs_causal_ewma_ridge` all-causal (US) **★** | ai_comparison | Yes | `1.028683` | `1.028683` | `+0.168060` (`1.473×`) | `0.0013` (`4/5`) | `+0.200566` |
| Student `cell46_bp` FS all-causal (`tanh_128`, US) | student_design | Yes | `0.980178` | `0.980178` | `+0.119555` (`1.317×`) | `5.764e-09` (`5/5`) | `+0.152061` |
| Student `cell46` fixed-14 non-price (`tanh_128`, US) | student_design | No | `0.909029` | `0.909029` | `+0.048405` (`1.118×`) | `0.0221` (`4/5`) | `+0.080912` |
| Student `cell46_bp` FS non-price (`tanh_128`, US) | student_design | No | `0.906542` | `0.906542` | `+0.045918` (`1.112×`) | `0.0340` (`5/5`) | `+0.078424` |

### 3.2 `S2`: `Q4_18` Locked Test (`2019–2026`, `tier1` & Group B `h1`, `TW-Test-A`)

**Table key:** `Q4_18` | subset `tw_test_a` | view `h1` | group `B_us_only` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `14.4291` -> frame-power label: **`not established for the frame`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.499321`, `intercept_only_null` = `0.429273` | **`G1-19` winner:** `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge::train_to_2018-12` (`0.577001`) *(differs from strictly highest `cell46_bp::us_sec_all_causal::bp_fs_cell46_tanh_128::train_to_2018-12` at `0.581753` via `50%` paired-SE tie-break)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Student `cell46_bp` FS all-causal (`tanh_128`, US) | student_design | Yes | `0.581753` | `0.581753` | `+0.082432` (`1.209×`) | `0.0039` (`5/5`) | `+0.152480` |
| AI #4 `fs_causal_ewma_ridge` all-causal (US) **★** | ai_comparison | Yes | `0.577001` | `0.577001` | `+0.077680` (`1.196×`) | `0.1501` (`5/5`) | `+0.147728` |
| Student `cell46_bp` FS non-price (`tanh_128`, US) | student_design | No | `0.509729` | `0.509729` | `+0.010408` (`1.024×`) | `0.8359` (`3/5`) | `+0.080457` |
| Student `cell46` fixed-14 non-price (`tanh_128`, US) | student_design | No | `0.503482` | `0.503482` | `+0.004161` (`1.010×`) | `0.8758` (`1/5`) | `+0.074210` |

**Table key:** `Q4_18` | subset `tw_test_a` | view `tier1` | group `A_joint_tw_us` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `24.8616` -> frame-power label: **`not established for the frame`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.582641`, `intercept_only_null` = `0.514310` | **`G1-19` winner:** `ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge::train_to_2018-12` (`0.760814`) *(differs from strictly highest `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru::train_to_2018-12` at `0.764700` via `50%` paired-SE tie-break)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #2 `fs_causal_residual_gru` all-causal | ai_comparison | Yes | `0.764700` | `0.764818` | `+0.182059` (`1.521×`) | `2.652e-05` (`5/5`) | `+0.250390` |
| AI #3 `fs_causal_ewma_ridge` all-causal **★** | ai_comparison | Yes | `0.760814` | `0.760741` | `+0.178174` (`1.507×`) | `0.0005` (`5/5`) | `+0.246505` |
| Student `cell46_bp` FS all-causal (`tanh_128`) | student_design | Yes | `0.744613` | `0.744980` | `+0.161973` (`1.452×`) | `2.607e-05` (`5/5`) | `+0.230304` |
| Student `cell46` fixed-8 non-price (`tanh_128`) | student_design | No | `0.569804` | `0.570941` | `-0.012837` (`0.971×`) | `0.6391` (`2/5`) | `+0.055494` |
| Student `cell46_bp` FS non-price (`tanh_128`) | student_design | No | `0.509132` | `0.510188` | `-0.073509` (`0.844×`) | `0.0081` (`0/5`) | `-0.005178` |
| AI #1 `bp_fs_gated_linear` non-price | ai_comparison | No | `0.498287` | `0.499374` | `-0.084354` (`0.823×`) | `0.0103` (`0/5`) | `-0.016023` |

**Table key:** `Q4_18` | subset `tw_test_a` | view `tier1` | group `B_us_only` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `14.4291` -> frame-power label: **`not established for the frame`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.505944`, `intercept_only_null` = `0.429448` | **`G1-19` winner:** `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge::train_to_2018-12` (`0.650287`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #4 `fs_causal_ewma_ridge` all-causal (US) **★** | ai_comparison | Yes | `0.650287` | `0.650287` | `+0.144343` (`1.394×`) | `0.0015` (`5/5`) | `+0.220839` |
| Student `cell46_bp` FS all-causal (`tanh_128`, US) | student_design | Yes | `0.620291` | `0.620291` | `+0.114347` (`1.301×`) | `1.330e-08` (`5/5`) | `+0.190843` |
| Student `cell46_bp` FS non-price (`tanh_128`, US) | student_design | No | `0.526587` | `0.526587` | `+0.020643` (`1.049×`) | `0.5454` (`5/5`) | `+0.097139` |
| Student `cell46` fixed-14 non-price (`tanh_128`, US) | student_design | No | `0.506826` | `0.506826` | `+0.000881` (`1.002×`) | `0.9796` (`3/5`) | `+0.077378` |

### 3.3 `S3`: `Q3_18` Open Companies Post-Cutoff (`2019–2026`, powered `n_eff_3a = 51.30`)

**Table key:** `Q3_18` | subset `open_train` | view `h1` | group `A_joint_tw_us` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `51.2962` -> frame-power label: **`established`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.575475`, `intercept_only_null` = `0.514691` | **`G1-19` winner:** `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru::train_to_2018-12` (`0.709714`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #2 `fs_causal_residual_gru` all-causal **★** | ai_comparison | Yes | `0.709714` | `0.706050` | `+0.134239` (`1.362×`) | `1.003e-06` (`5/5`) | `+0.195023` |
| AI #3 `fs_causal_ewma_ridge` all-causal | ai_comparison | Yes | `0.685990` | `0.682682` | `+0.110515` (`1.290×`) | `2.656e-07` (`5/5`) | `+0.171299` |
| Student `cell46_bp` FS all-causal (`tanh_128`) | student_design | Yes | `0.653991` | `0.651517` | `+0.078516` (`1.198×`) | `9.948e-06` (`5/5`) | `+0.139300` |
| Student `cell46_bp` FS non-price (`tanh_128`) | student_design | No | `0.466884` | `0.466612` | `-0.108591` (`0.779×`) | `0.0024` (`0/5`) | `-0.047807` |
| AI #1 `bp_fs_gated_linear` non-price | ai_comparison | No | `0.424152` | `0.423905` | `-0.151323` (`0.706×`) | `0.0002` (`0/5`) | `-0.090538` |
| Student `cell46` fixed-8 non-price (`tanh_128`) | student_design | No | `0.404267` | `0.405417` | `-0.171208` (`0.674×`) | `0.2462` (`1/5`) | `-0.110424` |

**Table key:** `Q3_18` | subset `open_train` | view `h1` | group `B_us_only` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `31.9175` -> frame-power label: **`established`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.538033`, `intercept_only_null` = `0.459153` | **`G1-19` winner:** `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge::train_to_2018-12` (`0.665309`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #4 `fs_causal_ewma_ridge` all-causal (US) **★** | ai_comparison | Yes | `0.665309` | `0.665309` | `+0.127276` (`1.341×`) | `4.454e-08` (`5/5`) | `+0.206156` |
| Student `cell46_bp` FS all-causal (`tanh_128`, US) | student_design | Yes | `0.648694` | `0.648694` | `+0.110661` (`1.290×`) | `8.477e-13` (`5/5`) | `+0.189541` |
| Student `cell46_bp` FS non-price (`tanh_128`, US) | student_design | No | `0.553307` | `0.553307` | `+0.015274` (`1.036×`) | `0.5611` (`5/5`) | `+0.094154` |
| Student `cell46` fixed-14 non-price (`tanh_128`, US) | student_design | No | `0.536971` | `0.536971` | `-0.001062` (`0.998×`) | `0.9512` (`1/5`) | `+0.077818` |

**Table key:** `Q3_18` | subset `open_train` | view `tier1` | group `A_joint_tw_us` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `51.2962` -> frame-power label: **`established`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.588276`, `intercept_only_null` = `0.516822` | **`G1-19` winner:** `ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge::train_to_2018-12` (`0.779149`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #3 `fs_causal_ewma_ridge` all-causal **★** | ai_comparison | Yes | `0.779149` | `0.775993` | `+0.190873` (`1.552×`) | `9.376e-12` (`5/5`) | `+0.262327` |
| AI #2 `fs_causal_residual_gru` all-causal | ai_comparison | Yes | `0.776506` | `0.773632` | `+0.188230` (`1.543×`) | `7.152e-14` (`5/5`) | `+0.259684` |
| Student `cell46_bp` FS all-causal (`tanh_128`) | student_design | Yes | `0.739473` | `0.737872` | `+0.151197` (`1.416×`) | `3.904e-11` (`5/5`) | `+0.222651` |
| Student `cell46_bp` FS non-price (`tanh_128`) | student_design | No | `0.520853` | `0.519647` | `-0.067422` (`0.856×`) | `0.0244` (`0/5`) | `+0.004032` |
| AI #1 `bp_fs_gated_linear` non-price | ai_comparison | No | `0.510190` | `0.509031` | `-0.078086` (`0.835×`) | `0.0118` (`0/5`) | `-0.006632` |
| Student `cell46` fixed-8 non-price (`tanh_128`) | student_design | No | `0.478531` | `0.479165` | `-0.109745` (`0.777×`) | `0.3251` (`2/5`) | `-0.038291` |

**Table key:** `Q3_18` | subset `open_train` | view `tier1` | group `B_us_only` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `31.9175` -> frame-power label: **`established`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.546622`, `intercept_only_null` = `0.461375` | **`G1-19` winner:** `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge::train_to_2018-12` (`0.753555`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #4 `fs_causal_ewma_ridge` all-causal (US) **★** | ai_comparison | Yes | `0.753555` | `0.753555` | `+0.206933` (`1.610×`) | `2.890e-19` (`5/5`) | `+0.292180` |
| Student `cell46_bp` FS all-causal (`tanh_128`, US) | student_design | Yes | `0.666942` | `0.666942` | `+0.120320` (`1.319×`) | `1.558e-09` (`5/5`) | `+0.205567` |
| Student `cell46_bp` FS non-price (`tanh_128`, US) | student_design | No | `0.561510` | `0.561510` | `+0.014887` (`1.035×`) | `0.4880` (`5/5`) | `+0.100135` |
| Student `cell46` fixed-14 non-price (`tanh_128`, US) | student_design | No | `0.551891` | `0.551891` | `+0.005269` (`1.012×`) | `0.8908` (`4/5`) | `+0.090516` |

### 3.4 `S4`: Unmodified `2018-12` Models on `Q4_22` Locked Test (`2023–2026`, `TW-Test-A`)

**Table key:** `Q4_18_rows_of_Q4_22` | subset `tw_test_a` | view `h1` | group `A_joint_tw_us` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `21.2860` -> frame-power label: **`not established for the frame`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.687007`, `intercept_only_null` = `0.629150` | **`G1-19` winner:** `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru::train_to_2018-12` (`0.846594`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #2 `fs_causal_residual_gru` all-causal **★** | ai_comparison | Yes | `0.846594` | `0.848110` | `+0.159587` (`1.444×`) | `2.279e-07` (`5/5`) | `+0.217444` |
| AI #3 `fs_causal_ewma_ridge` all-causal | ai_comparison | Yes | `0.818894` | `0.820404` | `+0.131887` (`1.355×`) | `1.235e-06` (`5/5`) | `+0.189744` |
| Student `cell46_bp` FS all-causal (`tanh_128`) | student_design | Yes | `0.754698` | `0.756551` | `+0.067691` (`1.169×`) | `4.658e-05` (`5/5`) | `+0.125548` |
| Student `cell46` fixed-8 non-price (`tanh_128`) | student_design | No | `0.618055` | `0.620518` | `-0.068952` (`0.853×`) | `0.0264` (`0/5`) | `-0.011095` |
| Student `cell46_bp` FS non-price (`tanh_128`) | student_design | No | `0.560161` | `0.563190` | `-0.126846` (`0.747×`) | `0.0324` (`0/5`) | `-0.068989` |
| AI #1 `bp_fs_gated_linear` non-price | ai_comparison | No | `0.529662` | `0.532898` | `-0.157345` (`0.696×`) | `0.0127` (`0/5`) | `-0.099488` |

**Table key:** `Q4_18_rows_of_Q4_22` | subset `tw_test_a` | view `h1` | group `B_us_only` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `12.5166` -> frame-power label: **`not established for the frame`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.651985`, `intercept_only_null` = `0.564773` | **`G1-19` winner:** `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge::train_to_2018-12` (`0.805736`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #4 `fs_causal_ewma_ridge` all-causal (US) **★** | ai_comparison | Yes | `0.805736` | `0.805736` | `+0.153751` (`1.425×`) | `3.748e-07` (`5/5`) | `+0.240963` |
| Student `cell46_bp` FS all-causal (`tanh_128`, US) | student_design | Yes | `0.772411` | `0.772411` | `+0.120426` (`1.320×`) | `5.033e-06` (`5/5`) | `+0.207638` |
| Student `cell46_bp` FS non-price (`tanh_128`, US) | student_design | No | `0.694410` | `0.694410` | `+0.042425` (`1.103×`) | `0.4027` (`4/5`) | `+0.129637` |
| Student `cell46` fixed-14 non-price (`tanh_128`, US) | student_design | No | `0.634110` | `0.634110` | `-0.017875` (`0.960×`) | `0.1557` (`1/5`) | `+0.069337` |

**Table key:** `Q4_18_rows_of_Q4_22` | subset `tw_test_a` | view `tier1` | group `A_joint_tw_us` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `21.2860` -> frame-power label: **`not established for the frame`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.702208`, `intercept_only_null` = `0.624103` | **`G1-19` winner:** `ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge::train_to_2018-12` (`0.912237`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #3 `fs_causal_ewma_ridge` all-causal **★** | ai_comparison | Yes | `0.912237` | `0.913254` | `+0.210029` (`1.622×`) | `8.562e-06` (`5/5`) | `+0.288134` |
| AI #2 `fs_causal_residual_gru` all-causal | ai_comparison | Yes | `0.906957` | `0.908355` | `+0.204749` (`1.602×`) | `1.262e-06` (`5/5`) | `+0.282854` |
| Student `cell46_bp` FS all-causal (`tanh_128`) | student_design | Yes | `0.856796` | `0.858571` | `+0.154588` (`1.428×`) | `0.0002` (`5/5`) | `+0.232693` |
| Student `cell46` fixed-8 non-price (`tanh_128`) | student_design | No | `0.665375` | `0.667731` | `-0.036833` (`0.919×`) | `0.0501` (`0/5`) | `+0.041272` |
| Student `cell46_bp` FS non-price (`tanh_128`) | student_design | No | `0.652789` | `0.654959` | `-0.049419` (`0.892×`) | `0.0908` (`0/5`) | `+0.028686` |
| AI #1 `bp_fs_gated_linear` non-price | ai_comparison | No | `0.643705` | `0.646010` | `-0.058503` (`0.874×`) | `0.0870` (`0/5`) | `+0.019602` |

**Table key:** `Q4_18_rows_of_Q4_22` | subset `tw_test_a` | view `tier1` | group `B_us_only` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `12.5166` -> frame-power label: **`not established for the frame`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.659904`, `intercept_only_null` = `0.557048` | **`G1-19` winner:** `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge::train_to_2018-12` (`0.863486`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #4 `fs_causal_ewma_ridge` all-causal (US) **★** | ai_comparison | Yes | `0.863486` | `0.863486` | `+0.203583` (`1.598×`) | `6.801e-09` (`5/5`) | `+0.306438` |
| Student `cell46_bp` FS all-causal (`tanh_128`, US) | student_design | Yes | `0.780730` | `0.780730` | `+0.120826` (`1.321×`) | `1.388e-06` (`5/5`) | `+0.223681` |
| Student `cell46` fixed-14 non-price (`tanh_128`, US) | student_design | No | `0.693648` | `0.693648` | `+0.033745` (`1.081×`) | `0.4231` (`4/5`) | `+0.136600` |
| Student `cell46_bp` FS non-price (`tanh_128`, US) | student_design | No | `0.674917` | `0.674917` | `+0.015014` (`1.035×`) | `0.7332` (`3/5`) | `+0.117869` |

### 3.5 `S4`: Unmodified `2018-12` Models on `Q3_22` Open Companies (`2023–2026`, powered `n_eff_3a = 47.88`)

**Table key:** `Q3_18_rows_of_Q3_22` | subset `open_train` | view `h1` | group `A_joint_tw_us` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `47.8762` -> frame-power label: **`established`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.574011`, `intercept_only_null` = `0.494279` | **`G1-19` winner:** `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru::train_to_2018-12` (`0.712680`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #2 `fs_causal_residual_gru` all-causal **★** | ai_comparison | Yes | `0.712680` | `0.716439` | `+0.138669` (`1.376×`) | `1.147e-07` (`5/5`) | `+0.218400` |
| AI #3 `fs_causal_ewma_ridge` all-causal | ai_comparison | Yes | `0.682052` | `0.685999` | `+0.108041` (`1.282×`) | `2.654e-07` (`5/5`) | `+0.187772` |
| Student `cell46_bp` FS all-causal (`tanh_128`) | student_design | Yes | `0.640473` | `0.644462` | `+0.066463` (`1.165×`) | `0.0013` (`5/5`) | `+0.146194` |
| Student `cell46_bp` FS non-price (`tanh_128`) | student_design | No | `0.446947` | `0.452788` | `-0.127064` (`0.746×`) | `0.0006` (`0/5`) | `-0.047332` |
| AI #1 `bp_fs_gated_linear` non-price | ai_comparison | No | `0.399567` | `0.405647` | `-0.174444` (`0.669×`) | `0.0001` (`0/5`) | `-0.094712` |
| Student `cell46` fixed-8 non-price (`tanh_128`) | student_design | No | `0.368182` | `0.375281` | `-0.205828` (`0.623×`) | `0.1601` (`0/5`) | `-0.126097` |

**Table key:** `Q3_18_rows_of_Q3_22` | subset `open_train` | view `h1` | group `B_us_only` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `31.1777` -> frame-power label: **`established`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.530343`, `intercept_only_null` = `0.415940` | **`G1-19` winner:** `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge::train_to_2018-12` (`0.659944`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #4 `fs_causal_ewma_ridge` all-causal (US) **★** | ai_comparison | Yes | `0.659944` | `0.659944` | `+0.129601` (`1.348×`) | `7.735e-10` (`5/5`) | `+0.244004` |
| Student `cell46_bp` FS all-causal (`tanh_128`, US) | student_design | Yes | `0.638327` | `0.638327` | `+0.107984` (`1.282×`) | `4.341e-09` (`5/5`) | `+0.222386` |
| Student `cell46_bp` FS non-price (`tanh_128`, US) | student_design | No | `0.546825` | `0.546825` | `+0.016482` (`1.039×`) | `0.6089` (`3/5`) | `+0.130884` |
| Student `cell46` fixed-14 non-price (`tanh_128`, US) | student_design | No | `0.511746` | `0.511746` | `-0.018597` (`0.958×`) | `0.0349` (`1/5`) | `+0.095805` |

**Table key:** `Q3_18_rows_of_Q3_22` | subset `open_train` | view `tier1` | group `A_joint_tw_us` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `47.8762` -> frame-power label: **`established`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.573472`, `intercept_only_null` = `0.485998` | **`G1-19` winner:** `ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge::train_to_2018-12` (`0.772005`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #3 `fs_causal_ewma_ridge` all-causal **★** | ai_comparison | Yes | `0.772005` | `0.775359` | `+0.198533` (`1.580×`) | `9.616e-08` (`5/5`) | `+0.286007` |
| AI #2 `fs_causal_residual_gru` all-causal | ai_comparison | Yes | `0.769218` | `0.772707` | `+0.195746` (`1.569×`) | `6.359e-08` (`5/5`) | `+0.283220` |
| Student `cell46_bp` FS all-causal (`tanh_128`) | student_design | Yes | `0.713423` | `0.717463` | `+0.139950` (`1.380×`) | `8.753e-06` (`5/5`) | `+0.227425` |
| Student `cell46_bp` FS non-price (`tanh_128`) | student_design | No | `0.544583` | `0.550010` | `-0.028889` (`0.936×`) | `0.0496` (`0/5`) | `+0.058585` |
| AI #1 `bp_fs_gated_linear` non-price | ai_comparison | No | `0.537502` | `0.543056` | `-0.035970` (`0.921×`) | `0.0298` (`0/5`) | `+0.051504` |
| Student `cell46` fixed-8 non-price (`tanh_128`) | student_design | No | `0.439168` | `0.445675` | `-0.134304` (`0.734×`) | `0.2282` (`0/5`) | `-0.046830` |

**Table key:** `Q3_18_rows_of_Q3_22` | subset `open_train` | view `tier1` | group `B_us_only` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `31.1777` -> frame-power label: **`established`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.518937`, `intercept_only_null` = `0.401980` | **`G1-19` winner:** `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge::train_to_2018-12` (`0.714069`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #4 `fs_causal_ewma_ridge` all-causal (US) **★** | ai_comparison | Yes | `0.714069` | `0.714069` | `+0.195133` (`1.567×`) | `1.018e-10` (`5/5`) | `+0.312089` |
| Student `cell46_bp` FS all-causal (`tanh_128`, US) | student_design | Yes | `0.625964` | `0.625964` | `+0.107027` (`1.279×`) | `9.573e-07` (`5/5`) | `+0.223983` |
| Student `cell46_bp` FS non-price (`tanh_128`, US) | student_design | No | `0.538840` | `0.538840` | `+0.019903` (`1.047×`) | `0.4601` (`3/5`) | `+0.136859` |
| Student `cell46` fixed-14 non-price (`tanh_128`, US) | student_design | No | `0.513438` | `0.513438` | `-0.005498` (`0.987×`) | `0.8950` (`3/5`) | `+0.111458` |

## 4. `2022-12` Isolated Re-Fit (`S5`) and Paired AI-Era Comparisons (`S6`, `S7` vs. `S4`, `S8` vs. `S4`)

### 4.1 `S5` Feature-Selection, Parameter-Count, Student-`t` `ν`, and Hyperparameter Shifts (`2018-12` → `2022-12`)

Notice the striking empirical adaptation when `2019–2022` (COVID-era shock data) entered the `Q1_22` training window: **all five** pooled `h = 1` feature-selected entries (`bp_fs_cell46_tanh_128` non-price, `bp_fs_gated_linear` non-price, `bp_fs_cell46_tanh_128` all-causal, `fs_causal_residual_gru`, and `fs_causal_ewma_ridge`) **dropped `epu_global_index`** (which had `48.63%` `|z| > 3` extrapolation in `2019–2026`!). Both pooled non-price entries dropped `epu_global_index` and `ecb_ciss_monthly` (`3 → 1` features), while all three pooled all-causal entries dropped `epu_global_index` and `wg_svar` and added `earnings_yield`.

| Model | View | `# Feats` | `# Params` | `ν` (`m` df) | Added in `2022-12` | Dropped in `2022-12` | Best Hyperparams (`18` → `22`) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #3 `fs_causal_ewma_ridge` all-causal | `h1` | `3` → `2` | `26` → `26` | `3.26` → `3.10` | `earnings_yield` | `wg_svar, epu_global_index` | `{"l2_weight_decay": 500.0}` → `{"l2_weight_decay": 100.0}` |
| AI #3 `fs_causal_ewma_ridge` all-causal | `tier1` | `3` → `3` | `32` → `32` | `3.26` → `3.10` | `wg_svar` | `wg_baa_aaa_spread` | `{"l2_weight_decay": 10.0}` → `{"l2_weight_decay": 10.0}` |
| AI #2 `fs_causal_residual_gru` all-causal | `h1` | `3` → `2` | `340` → `340` | `3.26` → `3.10` | `earnings_yield` | `wg_svar, epu_global_index` | `{"l2_weight_decay": 0.01}` → `{"l2_weight_decay": 0.01}` |
| AI #2 `fs_causal_residual_gru` all-causal | `tier1` | `3` → `3` | `366` → `366` | `3.26` → `3.10` | `wg_svar` | `wg_baa_aaa_spread` | `{"l2_weight_decay": 0.01}` → `{"l2_weight_decay": 0.01}` |
| AI #4 `fs_causal_ewma_ridge` all-causal (US) | `h1` | `6` → `5` | `68` → `56` | `2.72` → `2.71` | `wg_baa_aaa_spread, roa, cash_to_assets, gross_profitability` | `debt_ex_op_lease_to_assets_ex_rou, ecb_ciss_monthly, earnings_yield, real_2025_usd_dollar_volume, lag1_m_direction` | `{"l2_weight_decay": 100.0}` → `{"l2_weight_decay": 10.0}` |
| AI #4 `fs_causal_ewma_ridge` all-causal (US) | `tier1` | `5` → `4` | `56` → `44` | `2.72` → `2.71` | `earnings_yield, ecb_ciss_monthly, trailing_12m_div_yield` | `wg_baa_aaa_spread, share_issuance_12m, asset_growth_12m, book_to_market` | `{"l2_weight_decay": 1.0}` → `{"l2_weight_decay": 1.0}` |
| Student `cell46` fixed-8 non-price (`tanh_128`) | `h1` | `8` → `8` | `2188` → `2188` | `3.26` → `3.10` | `none` | `none` | `{"l2_weight_decay": 0.1, "tau_frac": 0.2, "tau_p": 0.05}` → `{"l2_weight_decay": 1.0, "tau_frac": 0.2, "tau_p": 0.05}` |
| Student `cell46` fixed-8 non-price (`tanh_128`) | `tier1` | `8` → `8` | `2188` → `2188` | `3.26` → `3.10` | `none` | `none` | `{"l2_weight_decay": 0.1, "tau_frac": 0.2, "tau_p": 0.05}` → `{"l2_weight_decay": 0.1, "tau_frac": 0.5, "tau_p": 0.2}` |
| Student `cell46` fixed-14 non-price (`tanh_128`, US) | `h1` | `14` → `14` | `3986` → `3986` | `2.72` → `2.71` | `none` | `none` | `{"l2_weight_decay": 1.0, "tau_frac": 0.5, "tau_p": 0.05}` → `{"l2_weight_decay": 0.1, "tau_frac": 0.5, "tau_p": 0.3}` |
| Student `cell46` fixed-14 non-price (`tanh_128`, US) | `tier1` | `14` → `14` | `3986` → `3986` | `2.72` → `2.71` | `none` | `none` | `{"l2_weight_decay": 0.1, "tau_frac": 0.5, "tau_p": 0.05}` → `{"l2_weight_decay": 0.1, "tau_frac": 0.5, "tau_p": 0.05}` |
| Student `cell46_bp` FS all-causal (`tanh_128`) | `h1` | `3` → `2` | `903` → `902` | `3.26` → `3.10` | `earnings_yield` | `wg_svar, epu_global_index` | `{"l2_weight_decay": 0.01, "tau_frac": 0.15, "tau_p": 0.2}` → `{"l2_weight_decay": 0.1, "tau_frac": 0.15, "tau_p": 0.2}` |
| Student `cell46_bp` FS all-causal (`tanh_128`) | `tier1` | `3` → `3` | `1031` → `1031` | `3.26` → `3.10` | `wg_svar` | `wg_baa_aaa_spread` | `{"l2_weight_decay": 0.01, "tau_frac": 0.15, "tau_p": 0.1}` → `{"l2_weight_decay": 0.1, "tau_frac": 0.15, "tau_p": 0.2}` |
| Student `cell46_bp` FS non-price (`tanh_128`) | `h1` | `3` → `1` | `775` → `517` | `3.26` → `3.10` | `none` | `epu_global_index, ecb_ciss_monthly` | `{"l2_weight_decay": 0.01, "tau_frac": 0.15, "tau_p": 0.3}` → `{"l2_weight_decay": 1.0, "tau_frac": 0.15, "tau_p": 0.1}` |
| Student `cell46_bp` FS non-price (`tanh_128`) | `tier1` | `2` → `1` | `774` → `517` | `3.26` → `3.10` | `none` | `home_10y_yield` | `{"l2_weight_decay": 0.01, "tau_frac": 0.15, "tau_p": 0.3}` → `{"l2_weight_decay": 0.01, "tau_frac": 0.15, "tau_p": 0.3}` |
| AI #1 `bp_fs_gated_linear` non-price | `h1` | `3` → `1` | `13` → `7` | `3.26` → `3.10` | `none` | `epu_global_index, ecb_ciss_monthly` | `{"l2_weight_decay": 0.01, "tau_frac": 0.15, "tau_p": 0.3}` → `{"l2_weight_decay": 0.01, "tau_frac": 0.15, "tau_p": 0.3}` |
| AI #1 `bp_fs_gated_linear` non-price | `tier1` | `2` → `1` | `12` → `7` | `3.26` → `3.10` | `none` | `home_10y_yield` | `{"l2_weight_decay": 0.01, "tau_frac": 0.15, "tau_p": 0.1}` → `{"l2_weight_decay": 0.01, "tau_frac": 0.15, "tau_p": 0.3}` |
| Student `cell46_bp` FS all-causal (`tanh_128`, US) | `h1` | `6` → `5` | `1802` → `1545` | `2.72` → `2.71` | `wg_baa_aaa_spread, roa, cash_to_assets, gross_profitability` | `debt_ex_op_lease_to_assets_ex_rou, ecb_ciss_monthly, earnings_yield, real_2025_usd_dollar_volume, lag1_m_direction` | `{"l2_weight_decay": 0.1, "tau_frac": 0.15, "tau_p": 0.3}` → `{"l2_weight_decay": 0.1, "tau_frac": 0.15, "tau_p": 0.2}` |
| Student `cell46_bp` FS all-causal (`tanh_128`, US) | `tier1` | `5` → `4` | `1545` → `1288` | `2.72` → `2.71` | `earnings_yield, ecb_ciss_monthly, trailing_12m_div_yield` | `wg_baa_aaa_spread, share_issuance_12m, asset_growth_12m, book_to_market` | `{"l2_weight_decay": 0.1, "tau_frac": 0.15, "tau_p": 0.2}` → `{"l2_weight_decay": 0.1, "tau_frac": 0.15, "tau_p": 0.2}` |
| Student `cell46_bp` FS non-price (`tanh_128`, US) | `h1` | `3` → `6` | `1031` → `1674` | `2.72` → `2.71` | `wg_baa_aaa_spread, cash_to_assets, gross_profitability, operating_margin` | `debt_ex_op_lease_to_assets_ex_rou` | `{"l2_weight_decay": 0.01, "tau_frac": 0.15, "tau_p": 0.2}` → `{"l2_weight_decay": 0.1, "tau_frac": 0.3, "tau_p": 0.2}` |
| Student `cell46_bp` FS non-price (`tanh_128`, US) | `tier1` | `5` → `5` | `1545` → `1545` | `2.72` → `2.71` | `roa, ecb_ciss_monthly, gross_profitability, roe` | `wg_baa_aaa_spread, share_issuance_12m, asset_growth_12m, debt_ex_op_lease_to_assets_ex_rou` | `{"l2_weight_decay": 0.01, "tau_frac": 0.15, "tau_p": 0.3}` → `{"l2_weight_decay": 0.1, "tau_frac": 0.15, "tau_p": 0.1}` |

### 4.2 `S6`: `Q2_22` Locked Test (`<= 2022-12`, In-Period Unseen Companies, `TW-Test-A`, `D4c het`)

**Table key:** `Q2_22` | subset `tw_test_a` | view `h1` | group `A_joint_tw_us` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `24.2553` -> frame-power label: **`not established for the frame`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.829596`, `intercept_only_null` = `0.784506` | **`G1-19` winner:** `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru::train_to_2022-12` (`0.951900`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #2 `fs_causal_residual_gru` all-causal **★** | ai_comparison | Yes | `0.951900` | `0.950066` | `+0.122305` (`1.325×`) | `9.165e-09` (`5/5`) | `+0.167395` |
| AI #3 `fs_causal_ewma_ridge` all-causal | ai_comparison | Yes | `0.949184` | `0.947380` | `+0.119589` (`1.317×`) | `1.097e-06` (`5/5`) | `+0.164679` |
| Student `cell46_bp` FS all-causal (`tanh_128`) | student_design | Yes | `0.926331` | `0.924472` | `+0.096736` (`1.249×`) | `1.244e-10` (`5/5`) | `+0.141826` |
| AI #1 `bp_fs_gated_linear` non-price | ai_comparison | No | `0.831845` | `0.830355` | `+0.002249` (`1.005×`) | `0.6413` (`4/5`) | `+0.047339` |
| Student `cell46` fixed-8 non-price (`tanh_128`) | student_design | No | `0.826826` | `0.825346` | `-0.002770` (`0.994×`) | `0.0359` (`1/5`) | `+0.042320` |
| Student `cell46_bp` FS non-price (`tanh_128`) | student_design | No | `0.826823` | `0.825343` | `-0.002773` (`0.994×`) | `0.0358` (`1/5`) | `+0.042317` |

**Table key:** `Q2_22` | subset `tw_test_a` | view `h1` | group `B_us_only` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `12.8447` -> frame-power label: **`not established for the frame`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.784772`, `intercept_only_null` = `0.747072` | **`G1-19` winner:** `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge::train_to_2022-12` (`0.903777`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #4 `fs_causal_ewma_ridge` all-causal (US) **★** | ai_comparison | Yes | `0.903777` | `0.903777` | `+0.119005` (`1.315×`) | `4.629e-05` (`5/5`) | `+0.156705` |
| Student `cell46_bp` FS all-causal (`tanh_128`, US) | student_design | Yes | `0.883152` | `0.883152` | `+0.098380` (`1.254×`) | `2.459e-08` (`5/5`) | `+0.136080` |
| Student `cell46` fixed-14 non-price (`tanh_128`, US) | student_design | No | `0.831423` | `0.831423` | `+0.046651` (`1.113×`) | `0.0013` (`5/5`) | `+0.084351` |
| Student `cell46_bp` FS non-price (`tanh_128`, US) | student_design | No | `0.830925` | `0.830925` | `+0.046153` (`1.112×`) | `0.0053` (`5/5`) | `+0.083853` |

**Table key:** `Q2_22` | subset `tw_test_a` | view `tier1` | group `A_joint_tw_us` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `24.2553` -> frame-power label: **`not established for the frame`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.827853`, `intercept_only_null` = `0.784506` | **`G1-19` winner:** `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru::train_to_2022-12` (`1.016896`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #2 `fs_causal_residual_gru` all-causal **★** | ai_comparison | Yes | `1.016896` | `1.014720` | `+0.189043` (`1.545×`) | `1.753e-28` (`5/5`) | `+0.232390` |
| AI #3 `fs_causal_ewma_ridge` all-causal | ai_comparison | Yes | `1.009844` | `1.007828` | `+0.181991` (`1.521×`) | `3.908e-25` (`5/5`) | `+0.225338` |
| Student `cell46_bp` FS all-causal (`tanh_128`) | student_design | Yes | `0.974599` | `0.972574` | `+0.146746` (`1.402×`) | `6.820e-15` (`5/5`) | `+0.190094` |
| Student `cell46_bp` FS non-price (`tanh_128`) | student_design | No | `0.833187` | `0.831680` | `+0.005334` (`1.012×`) | `0.5184` (`4/5`) | `+0.048681` |
| Student `cell46` fixed-8 non-price (`tanh_128`) | student_design | No | `0.833100` | `0.831805` | `+0.005247` (`1.012×`) | `0.0733` (`5/5`) | `+0.048594` |
| AI #1 `bp_fs_gated_linear` non-price | ai_comparison | No | `0.831922` | `0.830416` | `+0.004069` (`1.009×`) | `0.6312` (`4/5`) | `+0.047417` |

**Table key:** `Q2_22` | subset `tw_test_a` | view `tier1` | group `B_us_only` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `12.8447` -> frame-power label: **`not established for the frame`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.789108`, `intercept_only_null` = `0.747072` | **`G1-19` winner:** `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge::train_to_2022-12` (`0.957062`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #4 `fs_causal_ewma_ridge` all-causal (US) **★** | ai_comparison | Yes | `0.957062` | `0.957062` | `+0.167954` (`1.472×`) | `1.185e-13` (`5/5`) | `+0.209990` |
| Student `cell46_bp` FS all-causal (`tanh_128`, US) | student_design | Yes | `0.923231` | `0.923231` | `+0.134123` (`1.362×`) | `1.321e-12` (`5/5`) | `+0.176159` |
| Student `cell46_bp` FS non-price (`tanh_128`, US) | student_design | No | `0.847459` | `0.847459` | `+0.058351` (`1.144×`) | `0.0017` (`5/5`) | `+0.100387` |
| Student `cell46` fixed-14 non-price (`tanh_128`, US) | student_design | No | `0.825239` | `0.825239` | `+0.036131` (`1.087×`) | `0.0168` (`5/5`) | `+0.078167` |

### 4.3 `S7`: `Q4_22` AI-Era Locked Test (`2023–2026`, `TW-Test-A`, `D4c het`) & Paired `2022-12 − 2018-12`

**Table key:** `Q4_22` | subset `tw_test_a` | view `h1` | group `A_joint_tw_us` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `21.2860` -> frame-power label: **`not established for the frame`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.691409`, `intercept_only_null` = `0.631410` | **`G1-19` winner:** `ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge::train_to_2022-12` (`0.880784`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #3 `fs_causal_ewma_ridge` all-causal **★** | ai_comparison | Yes | `0.880784` | `0.881880` | `+0.189375` (`1.547×`) | `3.053e-05` (`5/5`) | `+0.249374` |
| AI #2 `fs_causal_residual_gru` all-causal | ai_comparison | Yes | `0.876680` | `0.877962` | `+0.185271` (`1.532×`) | `9.886e-06` (`5/5`) | `+0.245270` |
| Student `cell46_bp` FS all-causal (`tanh_128`) | student_design | Yes | `0.837423` | `0.838420` | `+0.146014` (`1.400×`) | `0.0003` (`5/5`) | `+0.206013` |
| Student `cell46` fixed-8 non-price (`tanh_128`) | student_design | No | `0.683149` | `0.684980` | `-0.008260` (`0.981×`) | `0.0901` (`0/5`) | `+0.051739` |
| Student `cell46_bp` FS non-price (`tanh_128`) | student_design | No | `0.683142` | `0.684973` | `-0.008267` (`0.981×`) | `0.0901` (`0/5`) | `+0.051732` |
| AI #1 `bp_fs_gated_linear` non-price | ai_comparison | No | `0.680622` | `0.682431` | `-0.010787` (`0.975×`) | `0.2042` (`2/5`) | `+0.049212` |

**Table key:** `Q4_22` | subset `tw_test_a` | view `h1` | group `B_us_only` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `12.5166` -> frame-power label: **`not established for the frame`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.653751`, `intercept_only_null` = `0.568876` | **`G1-19` winner:** `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge::train_to_2022-12` (`0.822234`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #4 `fs_causal_ewma_ridge` all-causal (US) **★** | ai_comparison | Yes | `0.822234` | `0.822234` | `+0.168483` (`1.474×`) | `3.382e-06` (`5/5`) | `+0.253358` |
| Student `cell46_bp` FS all-causal (`tanh_128`, US) | student_design | Yes | `0.780590` | `0.780590` | `+0.126839` (`1.339×`) | `2.288e-05` (`5/5`) | `+0.211714` |
| Student `cell46` fixed-14 non-price (`tanh_128`, US) | student_design | No | `0.689555` | `0.689555` | `+0.035804` (`1.086×`) | `0.3784` (`4/5`) | `+0.120679` |
| Student `cell46_bp` FS non-price (`tanh_128`, US) | student_design | No | `0.680115` | `0.680115` | `+0.026364` (`1.063×`) | `0.5143` (`4/5`) | `+0.111239` |

**Table key:** `Q4_22` | subset `tw_test_a` | view `tier1` | group `A_joint_tw_us` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `21.2860` -> frame-power label: **`not established for the frame`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.704180`, `intercept_only_null` = `0.626543` | **`G1-19` winner:** `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru::train_to_2022-12` (`0.929402`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #2 `fs_causal_residual_gru` all-causal **★** | ai_comparison | Yes | `0.929402` | `0.930698` | `+0.225222` (`1.680×`) | `1.938e-06` (`5/5`) | `+0.302859` |
| AI #3 `fs_causal_ewma_ridge` all-causal | ai_comparison | Yes | `0.924537` | `0.925634` | `+0.220357` (`1.661×`) | `4.532e-06` (`5/5`) | `+0.297994` |
| Student `cell46_bp` FS all-causal (`tanh_128`) | student_design | Yes | `0.863479` | `0.865227` | `+0.159298` (`1.443×`) | `0.0001` (`5/5`) | `+0.236936` |
| Student `cell46` fixed-8 non-price (`tanh_128`) | student_design | No | `0.691585` | `0.693671` | `-0.012595` (`0.971×`) | `0.1324` (`1/5`) | `+0.065042` |
| Student `cell46_bp` FS non-price (`tanh_128`) | student_design | No | `0.686014` | `0.687982` | `-0.018167` (`0.959×`) | `0.1581` (`0/5`) | `+0.059471` |
| AI #1 `bp_fs_gated_linear` non-price | ai_comparison | No | `0.681701` | `0.683726` | `-0.022480` (`0.950×`) | `0.1346` (`0/5`) | `+0.055158` |

**Table key:** `Q4_22` | subset `tw_test_a` | view `tier1` | group `B_us_only` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `12.5166` -> frame-power label: **`not established for the frame`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.664519`, `intercept_only_null` = `0.561349` | **`G1-19` winner:** `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge::train_to_2022-12` (`0.868420`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #4 `fs_causal_ewma_ridge` all-causal (US) **★** | ai_comparison | Yes | `0.868420` | `0.868420` | `+0.203901` (`1.599×`) | `1.742e-07` (`5/5`) | `+0.307071` |
| Student `cell46_bp` FS all-causal (`tanh_128`, US) | student_design | Yes | `0.813415` | `0.813415` | `+0.148896` (`1.409×`) | `1.561e-06` (`5/5`) | `+0.252065` |
| Student `cell46` fixed-14 non-price (`tanh_128`, US) | student_design | No | `0.720618` | `0.720618` | `+0.056099` (`1.138×`) | `0.1026` (`4/5`) | `+0.159269` |
| Student `cell46_bp` FS non-price (`tanh_128`, US) | student_design | No | `0.715155` | `0.715155` | `+0.050636` (`1.124×`) | `0.1931` (`4/5`) | `+0.153806` |

**Paired comparison on identical `Q4_22` AI-era rows (`S7` `2022-12` re-fit minus `S4` unmodified `2018-12`, `TW-Test-A`, `D4c het`; `32/32` total across `A`+`B` `ok`, `row_key_hashes_equal = True`):**

| View | Group | Model (plain English) | `2022-12` − `2018-12` Δ IPW | `SE_eff` | 95% CI | `p_two` | Conf `Δ>0` | `TB` wins | Equal Keys? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `h1` | `A_joint_tw_us` | AI #3 `fs_causal_ewma_ridge` all-causal | `+0.061890` | `0.02419` | `[`+0.0145`, `+0.1093`]` | `0.0105` | `99.47%` | `5/5` | `True` |
| `h1` | `A_joint_tw_us` | AI #2 `fs_causal_residual_gru` all-causal | `+0.030086` | `0.01638` | `[`-0.0020`, `+0.0622`]` | `0.0662` | `96.69%` | `5/5` | `True` |
| `h1` | `A_joint_tw_us` | Student `cell46` fixed-8 non-price (`tanh_128`) | `+0.065095` | `0.02898` | `[`+0.0083`, `+0.1219`]` | `0.0247` | `98.77%` | `5/5` | `True` |
| `h1` | `A_joint_tw_us` | Student `cell46_bp` FS all-causal (`tanh_128`) | `+0.082725` | `0.03379` | `[`+0.0165`, `+0.1490`]` | `0.0144` | `99.28%` | `5/5` | `True` |
| `h1` | `A_joint_tw_us` | Student `cell46_bp` FS non-price (`tanh_128`) | `+0.122981` | `0.05641` | `[`+0.0124`, `+0.2335`]` | `0.0293` | `98.54%` | `5/5` | `True` |
| `h1` | `A_joint_tw_us` | AI #1 `bp_fs_gated_linear` non-price | `+0.150960` | `0.05636` | `[`+0.0405`, `+0.2614`]` | `0.0074` | `99.63%` | `5/5` | `True` |
| `h1` | `B_us_only` | AI #4 `fs_causal_ewma_ridge` all-causal (US) | `+0.016498` | `0.00981` | `[`-0.0027`, `+0.0357`]` | `0.0926` | `95.37%` | `5/5` | `True` |
| `h1` | `B_us_only` | Student `cell46` fixed-14 non-price (`tanh_128`, US) | `+0.055445` | `0.04088` | `[`-0.0247`, `+0.1356`]` | `0.1750` | `91.25%` | `5/5` | `True` |
| `h1` | `B_us_only` | Student `cell46_bp` FS all-causal (`tanh_128`, US) | `+0.008179` | `0.01177` | `[`-0.0149`, `+0.0313`]` | `0.4872` | `75.64%` | `3/5` | `True` |
| `h1` | `B_us_only` | Student `cell46_bp` FS non-price (`tanh_128`, US) | `-0.014295` | `0.03733` | `[`-0.0875`, `+0.0589`]` | `0.7018` | `35.09%` | `3/5` | `True` |
| `tier1` | `A_joint_tw_us` | AI #3 `fs_causal_ewma_ridge` all-causal | `+0.012300` | `0.01414` | `[`-0.0154`, `+0.0400`]` | `0.3844` | `80.78%` | `2/5` | `True` |
| `tier1` | `A_joint_tw_us` | AI #2 `fs_causal_residual_gru` all-causal | `+0.022446` | `0.01768` | `[`-0.0122`, `+0.0571`]` | `0.2042` | `89.79%` | `3/5` | `True` |
| `tier1` | `A_joint_tw_us` | Student `cell46` fixed-8 non-price (`tanh_128`) | `+0.026210` | `0.01443` | `[`-0.0021`, `+0.0545`]` | `0.0694` | `96.53%` | `5/5` | `True` |
| `tier1` | `A_joint_tw_us` | Student `cell46_bp` FS all-causal (`tanh_128`) | `+0.006682` | `0.01327` | `[`-0.0193`, `+0.0327`]` | `0.6146` | `69.27%` | `1/5` | `True` |
| `tier1` | `A_joint_tw_us` | Student `cell46_bp` FS non-price (`tanh_128`) | `+0.033225` | `0.02336` | `[`-0.0126`, `+0.0790`]` | `0.1550` | `92.25%` | `5/5` | `True` |
| `tier1` | `A_joint_tw_us` | AI #1 `bp_fs_gated_linear` non-price | `+0.037996` | `0.02564` | `[`-0.0123`, `+0.0883`]` | `0.1384` | `93.08%` | `5/5` | `True` |
| `tier1` | `B_us_only` | AI #4 `fs_causal_ewma_ridge` all-causal (US) | `+0.004934` | `0.01101` | `[`-0.0167`, `+0.0265`]` | `0.6542` | `67.29%` | `3/5` | `True` |
| `tier1` | `B_us_only` | Student `cell46` fixed-14 non-price (`tanh_128`, US) | `+0.026970` | `0.01441` | `[`-0.0013`, `+0.0552`]` | `0.0612` | `96.94%` | `5/5` | `True` |
| `tier1` | `B_us_only` | Student `cell46_bp` FS all-causal (`tanh_128`, US) | `+0.032685` | `0.01392` | `[`+0.0054`, `+0.0600`]` | `0.0189` | `99.06%` | `5/5` | `True` |
| `tier1` | `B_us_only` | Student `cell46_bp` FS non-price (`tanh_128`, US) | `+0.040238` | `0.02030` | `[`+0.0005`, `+0.0800`]` | `0.0475` | `97.63%` | `5/5` | `True` |

**Paired comparison on `Q4_22` companion head (`homo_no_lag`, `TW-Test-A`):**

| View | Group | Model (plain English) | `2022-12` − `2018-12` Δ IPW | `SE_eff` | 95% CI | `p_two` | Conf `Δ>0` | `TB` wins | Equal Keys? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `h1` | `A_joint_tw_us` | AI #3 `fs_causal_ewma_ridge` all-causal | `+0.050136` | `0.01994` | `[`+0.0111`, `+0.0892`]` | `0.0119` | `99.40%` | `5/5` | `True` |
| `h1` | `A_joint_tw_us` | AI #2 `fs_causal_residual_gru` all-causal | `+0.027055` | `0.01450` | `[`-0.0014`, `+0.0555`]` | `0.0621` | `96.89%` | `5/5` | `True` |
| `h1` | `A_joint_tw_us` | Student `cell46` fixed-8 non-price (`tanh_128`) | `+0.007305` | `0.01580` | `[`-0.0237`, `+0.0383`]` | `0.6438` | `67.81%` | `4/5` | `True` |
| `h1` | `A_joint_tw_us` | Student `cell46_bp` FS all-causal (`tanh_128`) | `+0.068106` | `0.02868` | `[`+0.0119`, `+0.1243`]` | `0.0176` | `99.12%` | `5/5` | `True` |
| `h1` | `A_joint_tw_us` | Student `cell46_bp` FS non-price (`tanh_128`) | `+0.065724` | `0.03229` | `[`+0.0024`, `+0.1290`]` | `0.0418` | `97.91%` | `5/5` | `True` |
| `h1` | `A_joint_tw_us` | AI #1 `bp_fs_gated_linear` non-price | `+0.122999` | `0.04988` | `[`+0.0252`, `+0.2208`]` | `0.0137` | `99.32%` | `5/5` | `True` |
| `h1` | `B_us_only` | AI #4 `fs_causal_ewma_ridge` all-causal (US) | `+0.021380` | `0.01235` | `[`-0.0028`, `+0.0456`]` | `0.0833` | `95.84%` | `5/5` | `True` |
| `h1` | `B_us_only` | Student `cell46` fixed-14 non-price (`tanh_128`, US) | `+0.029469` | `0.04581` | `[`-0.0603`, `+0.1192`]` | `0.5200` | `74.00%` | `4/5` | `True` |
| `h1` | `B_us_only` | Student `cell46_bp` FS all-causal (`tanh_128`, US) | `+0.004541` | `0.01436` | `[`-0.0236`, `+0.0327`]` | `0.7519` | `62.41%` | `3/5` | `True` |
| `h1` | `B_us_only` | Student `cell46_bp` FS non-price (`tanh_128`, US) | `-0.004476` | `0.04026` | `[`-0.0834`, `+0.0744`]` | `0.9115` | `45.57%` | `3/5` | `True` |
| `tier1` | `A_joint_tw_us` | AI #3 `fs_causal_ewma_ridge` all-causal | `+0.011240` | `0.01258` | `[`-0.0134`, `+0.0359`]` | `0.3716` | `81.42%` | `2/5` | `True` |
| `tier1` | `A_joint_tw_us` | AI #2 `fs_causal_residual_gru` all-causal | `+0.019511` | `0.01494` | `[`-0.0098`, `+0.0488`]` | `0.1917` | `90.42%` | `4/5` | `True` |
| `tier1` | `A_joint_tw_us` | Student `cell46` fixed-8 non-price (`tanh_128`) | `-0.002415` | `0.00819` | `[`-0.0185`, `+0.0136`]` | `0.7682` | `38.41%` | `3/5` | `True` |
| `tier1` | `A_joint_tw_us` | Student `cell46_bp` FS all-causal (`tanh_128`) | `+0.006747` | `0.01195` | `[`-0.0167`, `+0.0302`]` | `0.5723` | `71.38%` | `2/5` | `True` |
| `tier1` | `A_joint_tw_us` | Student `cell46_bp` FS non-price (`tanh_128`) | `+0.025965` | `0.01977` | `[`-0.0128`, `+0.0647`]` | `0.1890` | `90.55%` | `5/5` | `True` |
| `tier1` | `A_joint_tw_us` | AI #1 `bp_fs_gated_linear` non-price | `+0.024731` | `0.01924` | `[`-0.0130`, `+0.0624`]` | `0.1987` | `90.06%` | `5/5` | `True` |
| `tier1` | `B_us_only` | AI #4 `fs_causal_ewma_ridge` all-causal (US) | `+0.003191` | `0.01040` | `[`-0.0172`, `+0.0236`]` | `0.7590` | `62.05%` | `4/5` | `True` |
| `tier1` | `B_us_only` | Student `cell46` fixed-14 non-price (`tanh_128`, US) | `+0.007665` | `0.00777` | `[`-0.0076`, `+0.0229`]` | `0.3237` | `83.81%` | `3/5` | `True` |
| `tier1` | `B_us_only` | Student `cell46_bp` FS all-causal (`tanh_128`, US) | `+0.030899` | `0.01584` | `[`-0.0001`, `+0.0619`]` | `0.0510` | `97.45%` | `5/5` | `True` |
| `tier1` | `B_us_only` | Student `cell46_bp` FS non-price (`tanh_128`, US) | `+0.019618` | `0.03128` | `[`-0.0417`, `+0.0809`]` | `0.5305` | `73.47%` | `3/5` | `True` |

### 4.4 `S8`: `Q3_22` AI-Era Open Companies (`2023–2026`, Powered `n_eff_3a = 47.88`, `D4c het`) & Paired `2022-12 − 2018-12`

**Table key:** `Q3_22` | subset `open_train` | view `h1` | group `A_joint_tw_us` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `47.8762` -> frame-power label: **`established`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.573348`, `intercept_only_null` = `0.492592` | **`G1-19` winner:** `ai_seq::pooled_all_causal_shared::fs_causal_ewma_ridge::train_to_2022-12` (`0.736611`) *(differs from strictly highest `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru::train_to_2022-12` at `0.736954` via `50%` paired-SE tie-break)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #2 `fs_causal_residual_gru` all-causal | ai_comparison | Yes | `0.736954` | `0.740560` | `+0.163606` (`1.457×`) | `7.609e-08` (`5/5`) | `+0.244362` |
| AI #3 `fs_causal_ewma_ridge` all-causal **★** | ai_comparison | Yes | `0.736611` | `0.740099` | `+0.163264` (`1.456×`) | `1.487e-07` (`5/5`) | `+0.244019` |
| Student `cell46_bp` FS all-causal (`tanh_128`) | student_design | Yes | `0.708283` | `0.711871` | `+0.134935` (`1.364×`) | `1.247e-05` (`5/5`) | `+0.215691` |
| Student `cell46` fixed-8 non-price (`tanh_128`) | student_design | No | `0.566748` | `0.571714` | `-0.006600` (`0.985×`) | `0.0997` (`0/5`) | `+0.074155` |
| Student `cell46_bp` FS non-price (`tanh_128`) | student_design | No | `0.566740` | `0.571706` | `-0.006608` (`0.985×`) | `0.0995` (`0/5`) | `+0.074148` |
| AI #1 `bp_fs_gated_linear` non-price | ai_comparison | No | `0.563148` | `0.568082` | `-0.010200` (`0.977×`) | `0.1085` (`1/5`) | `+0.070556` |

**Table key:** `Q3_22` | subset `open_train` | view `h1` | group `B_us_only` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `31.1777` -> frame-power label: **`established`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.533994`, `intercept_only_null` = `0.416101` | **`G1-19` winner:** `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge::train_to_2022-12` (`0.666027`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #4 `fs_causal_ewma_ridge` all-causal (US) **★** | ai_comparison | Yes | `0.666027` | `0.666027` | `+0.132033` (`1.355×`) | `1.313e-08` (`5/5`) | `+0.249925` |
| Student `cell46_bp` FS all-causal (`tanh_128`, US) | student_design | Yes | `0.656099` | `0.656099` | `+0.122105` (`1.325×`) | `9.403e-10` (`5/5`) | `+0.239998` |
| Student `cell46_bp` FS non-price (`tanh_128`, US) | student_design | No | `0.573800` | `0.573800` | `+0.039806` (`1.096×`) | `0.1201` (`5/5`) | `+0.157699` |
| Student `cell46` fixed-14 non-price (`tanh_128`, US) | student_design | No | `0.551604` | `0.551604` | `+0.017611` (`1.041×`) | `0.6501` (`3/5`) | `+0.135503` |

**Table key:** `Q3_22` | subset `open_train` | view `tier1` | group `A_joint_tw_us` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `47.8762` -> frame-power label: **`established`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.572130`, `intercept_only_null` = `0.485736` | **`G1-19` winner:** `ai_seq::pooled_all_causal_shared::fs_causal_residual_gru::train_to_2022-12` (`0.787553`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #2 `fs_causal_residual_gru` all-causal **★** | ai_comparison | Yes | `0.787553` | `0.791164` | `+0.215423` (`1.642×`) | `2.152e-09` (`5/5`) | `+0.301817` |
| AI #3 `fs_causal_ewma_ridge` all-causal | ai_comparison | Yes | `0.776632` | `0.780224` | `+0.204502` (`1.601×`) | `2.531e-09` (`5/5`) | `+0.290896` |
| Student `cell46_bp` FS all-causal (`tanh_128`) | student_design | Yes | `0.710991` | `0.715222` | `+0.138860` (`1.377×`) | `9.184e-06` (`5/5`) | `+0.225255` |
| Student `cell46_bp` FS non-price (`tanh_128`) | student_design | No | `0.559462` | `0.564628` | `-0.012668` (`0.971×`) | `0.0878` (`1/5`) | `+0.073727` |
| AI #1 `bp_fs_gated_linear` non-price | ai_comparison | No | `0.555935` | `0.561133` | `-0.016196` (`0.963×`) | `0.0517` (`1/5`) | `+0.070199` |
| Student `cell46` fixed-8 non-price (`tanh_128`) | student_design | No | `0.521376` | `0.526998` | `-0.050755` (`0.890×`) | `0.1895` (`0/5`) | `+0.035640` |

**Table key:** `Q3_22` | subset `open_train` | view `tier1` | group `B_us_only` | head `het_locked_d4c_uses_lag1_w_in_scale_only` | candidate set `all_entries_of_group` (`pre_registered_winner_table`)  
**Effective sample size (`Option 3a` Kish $n_{\text{eff}}$):** `31.1777` -> frame-power label: **`established`** | **Constant-mean nulls (references, not candidates):** `null_ref` (head's own scale model) = `0.527418`, `intercept_only_null` = `0.403355` | **`G1-19` winner:** `ai_seq::us_sec_all_causal::fs_causal_ewma_ridge::train_to_2022-12` (`0.731499`) *(also strictly highest)*

| Model (plain English) | Origin | Past Price? | IPW Score (3a) | IPW Score (3b) | Δ vs `null_ref` (`10^Δ`) | Paired `p_two` / `TB` wins | Δ vs `intercept_only` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI #4 `fs_causal_ewma_ridge` all-causal (US) **★** | ai_comparison | Yes | `0.731499` | `0.731499` | `+0.204081` (`1.600×`) | `2.982e-09` (`5/5`) | `+0.328144` |
| Student `cell46_bp` FS all-causal (`tanh_128`, US) | student_design | Yes | `0.652416` | `0.652416` | `+0.124998` (`1.334×`) | `2.480e-07` (`5/5`) | `+0.249061` |
| Student `cell46` fixed-14 non-price (`tanh_128`, US) | student_design | No | `0.571924` | `0.571924` | `+0.044506` (`1.108×`) | `0.0726` (`5/5`) | `+0.168569` |
| Student `cell46_bp` FS non-price (`tanh_128`, US) | student_design | No | `0.530665` | `0.530665` | `+0.003247` (`1.008×`) | `0.9381` (`4/5`) | `+0.127309` |

**Paired comparison on identical `Q3_22` AI-era open-company rows (`S8` `2022-12` re-fit minus `S4` unmodified `2018-12`, `D4c het`; `20/20` `ok`, `row_key_hashes_equal = True`):**

| View | Group | Model (plain English) | `2022-12` − `2018-12` Δ IPW | `SE_eff` | 95% CI | `p_two` | Conf `Δ>0` | `TB` wins | Equal Keys? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `h1` | `A_joint_tw_us` | AI #3 `fs_causal_ewma_ridge` all-causal | `+0.054560` | `0.01418` | `[`+0.0268`, `+0.0823`]` | `0.0001` | `99.99%` | `5/5` | `True` |
| `h1` | `A_joint_tw_us` | AI #2 `fs_causal_residual_gru` all-causal | `+0.024274` | `0.00908` | `[`+0.0065`, `+0.0421`]` | `0.0075` | `99.62%` | `5/5` | `True` |
| `h1` | `A_joint_tw_us` | Student `cell46` fixed-8 non-price (`tanh_128`) | `+0.198566` | `0.14500` | `[`-0.0856`, `+0.4828`]` | `0.1709` | `91.46%` | `5/5` | `True` |
| `h1` | `A_joint_tw_us` | Student `cell46_bp` FS all-causal (`tanh_128`) | `+0.067810` | `0.01963` | `[`+0.0293`, `+0.1063`]` | `0.0006` | `99.97%` | `5/5` | `True` |
| `h1` | `A_joint_tw_us` | Student `cell46_bp` FS non-price (`tanh_128`) | `+0.119793` | `0.03433` | `[`+0.0525`, `+0.1871`]` | `0.0005` | `99.98%` | `5/5` | `True` |
| `h1` | `A_joint_tw_us` | AI #1 `bp_fs_gated_linear` non-price | `+0.163581` | `0.04324` | `[`+0.0788`, `+0.2483`]` | `0.0002` | `99.99%` | `5/5` | `True` |
| `h1` | `B_us_only` | AI #4 `fs_causal_ewma_ridge` all-causal (US) | `+0.006082` | `0.00632` | `[`-0.0063`, `+0.0185`]` | `0.3358` | `83.21%` | `4/5` | `True` |
| `h1` | `B_us_only` | Student `cell46` fixed-14 non-price (`tanh_128`, US) | `+0.039859` | `0.03475` | `[`-0.0282`, `+0.1080`]` | `0.2513` | `87.43%` | `5/5` | `True` |
| `h1` | `B_us_only` | Student `cell46_bp` FS all-causal (`tanh_128`, US) | `+0.017772` | `0.01284` | `[`-0.0074`, `+0.0429`]` | `0.1664` | `91.68%` | `5/5` | `True` |
| `h1` | `B_us_only` | Student `cell46_bp` FS non-price (`tanh_128`, US) | `+0.026975` | `0.01354` | `[`+0.0004`, `+0.0535`]` | `0.0463` | `97.69%` | `5/5` | `True` |
| `tier1` | `A_joint_tw_us` | AI #3 `fs_causal_ewma_ridge` all-causal | `+0.004627` | `0.01408` | `[`-0.0230`, `+0.0322`]` | `0.7424` | `62.88%` | `1/5` | `True` |
| `tier1` | `A_joint_tw_us` | AI #2 `fs_causal_residual_gru` all-causal | `+0.018335` | `0.01320` | `[`-0.0075`, `+0.0442`]` | `0.1649` | `91.75%` | `5/5` | `True` |
| `tier1` | `A_joint_tw_us` | Student `cell46` fixed-8 non-price (`tanh_128`) | `+0.082207` | `0.07280` | `[`-0.0605`, `+0.2249`]` | `0.2588` | `87.06%` | `5/5` | `True` |
| `tier1` | `A_joint_tw_us` | Student `cell46_bp` FS all-causal (`tanh_128`) | `-0.002432` | `0.01025` | `[`-0.0225`, `+0.0177`]` | `0.8124` | `40.62%` | `1/5` | `True` |
| `tier1` | `A_joint_tw_us` | Student `cell46_bp` FS non-price (`tanh_128`) | `+0.014879` | `0.01567` | `[`-0.0158`, `+0.0456`]` | `0.3422` | `82.89%` | `3/5` | `True` |
| `tier1` | `A_joint_tw_us` | AI #1 `bp_fs_gated_linear` non-price | `+0.018433` | `0.01629` | `[`-0.0135`, `+0.0504`]` | `0.2577` | `87.12%` | `4/5` | `True` |
| `tier1` | `B_us_only` | AI #4 `fs_causal_ewma_ridge` all-causal (US) | `+0.017430` | `0.02149` | `[`-0.0247`, `+0.0595`]` | `0.4173` | `79.14%` | `3/5` | `True` |
| `tier1` | `B_us_only` | Student `cell46` fixed-14 non-price (`tanh_128`, US) | `+0.058486` | `0.02785` | `[`+0.0039`, `+0.1131`]` | `0.0357` | `98.22%` | `5/5` | `True` |
| `tier1` | `B_us_only` | Student `cell46_bp` FS all-causal (`tanh_128`, US) | `+0.026452` | `0.01168` | `[`+0.0036`, `+0.0493`]` | `0.0235` | `98.83%` | `5/5` | `True` |
| `tier1` | `B_us_only` | Student `cell46_bp` FS non-price (`tanh_128`, US) | `-0.008175` | `0.02032` | `[`-0.0480`, `+0.0317`]` | `0.6875` | `34.37%` | `2/5` | `True` |

## 5. Probability for AI (`PAI W1–W6`) Secondary Diagnostics & `W5_2004` Extrapolation Audit

### 5.1 `PAI` Diagnostics on Primary `S2` `Q4_18` (`h1`, `TW-Test-A`, `D4c het`)

> **Diagnostic definitions & caveats:** `PIT ece_10` is explicitly defined in the JSON output as **`bin_weighted_ecdf_gap_at_upper_decile_edges`** (not midpoint-averaged bin ECE). Student-$t$ `CRPS` uses `128`-node Gauss-Legendre quadrature (verified pre-opening to `4.3e-6–4.7e-6` mean abs error vs. `2048` nodes). **Conditional independence (`W1`) finding:** signed residual correlation `(r_m, r_z)` is near zero (`-0.02..+0.02`), confirming mean-shift decoupling, **but `(|r_m|, r_z)` shows strong second-moment dependence** (`r ≈ +0.58–0.63`, `dCor ≈ 0.64–0.68`) — mirroring the open `Q1_18` baseline finding and showing that extreme price moves and wide intramonth ranges still co-occur during contemporaneous volatility shocks beyond `lag1_w_gap`.

| Model (Group A `h1`, `Q4_18`) | `Δ IPW_m` | `Δ IPW_w` | `m>0` AUC / BSS | `r_m,r_z` r (`dCor`) | `|r_m|,r_z` r (`dCor`) | `CRPS` `m` / `z` | `PIT ece_10` `m` / `w+` | `m90` / `m95` / `w95` | Abstain `0%→30%` IPW | `|Δ TW−US|` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AI #2 `fs_causal_residual_gru` all-causal | `-0.00753` | `+0.11661` | `0.5345` / `-0.0256` | `+0.0027` (`0.4018`) | `+0.5867` (`0.6455`) | `0.03774` / `0.32126` | `0.0123` / `0.0111` | `90.29%` / `95.12%` / `92.73%` | `0.6698` → `1.0584` | `0.0523` |
| AI #3 `fs_causal_ewma_ridge` all-causal | `-0.01434` | `+0.10218` | `0.5306` / `-0.0388` | `+0.0387` (`0.4102`) | `+0.6233` (`0.6522`) | `0.03810` / `0.32582` | `0.0174` / `0.0208` | `89.90%` / `94.96%` / `92.49%` | `0.6485` → `1.0462` | `0.0431` |
| Student `cell46_bp` FS all-causal (`tanh_128`) | `-0.00867` | `+0.06815` | `0.4951` / `-0.0339` | `+0.0153` (`0.4259`) | `+0.6491` (`0.6873`) | `0.03760` / `0.34149` | `0.0133` / `0.0179` | `90.07%` / `95.03%` / `93.01%` | `0.6202` → `1.0625` | `0.0197` |
| Student `cell46` fixed-8 non-price (`tanh_128`) | `+0.00109` | `-0.04530` | `0.5380` / `+0.0014` | `+0.0468` (`0.3954`) | `+0.6260` (`0.6442`) | `0.03650` / `0.42002` | `0.0225` / `0.1037` | `90.54%` / `95.61%` / `94.30%` | `0.5165` → `1.0821` | `0.0567` |
| Student `cell46_bp` FS non-price (`tanh_128`) | `-0.00377` | `-0.11429` | `0.5150` / `-0.0186` | `+0.0390` (`0.3797`) | `+0.6073` (`0.6216`) | `0.03695` / `0.40149` | `0.0215` / `0.0245` | `90.95%` / `95.86%` / `92.93%` | `0.4426` → `1.0569` | `0.1416` |
| AI #1 `bp_fs_gated_linear` non-price | `+0.00077` | `-0.14545` | `0.5379` / `+0.0030` | `+0.0386` (`0.3886`) | `+0.6165` (`0.6346`) | `0.03643` / `0.41364` | `0.0103` / `0.0527` | `90.63%` / `95.67%` / `90.46%` | `0.4160` → `1.0396` | `0.1517` |

| Model (Group B `U.S.-only h1`, `Q4_18`) | `Δ IPW_m` | `Δ IPW_w` | `m>0` AUC / BSS | `r_m,r_z` r (`dCor`) | `|r_m|,r_z` r (`dCor`) | `CRPS` `m` / `z` | `PIT ece_10` `m` / `w+` | `m90` / `m95` / `w95` | Abstain `0%→30%` IPW | `|Δ TW−US|` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Student `cell46_bp` FS all-causal (`tanh_128`, US) | `+0.00106` | `+0.08137` | `0.5006` / `-0.0012` | `-0.1427` (`0.4039`) | `+0.6184` (`0.6688`) | `0.05393` / `0.31779` | `0.0177` / `0.0495` | `88.80%` / `95.01%` / `93.00%` | `0.5818` → `0.9494` | `n/a` |
| AI #4 `fs_causal_ewma_ridge` all-causal (US) | `-0.00460` | `+0.08227` | `0.4664` / `-0.0408` | `-0.1484` (`0.3895`) | `+0.5860` (`0.6429`) | `0.05448` / `0.29819` | `0.0261` / `0.0315` | `89.15%` / `95.28%` / `92.56%` | `0.5770` → `0.9192` | `n/a` |
| Student `cell46_bp` FS non-price (`tanh_128`, US) | `+0.00197` | `+0.00844` | `0.4798` / `-0.0029` | `-0.1237` (`0.3284`) | `+0.5083` (`0.5396`) | `0.05391` / `0.37869` | `0.0154` / `0.1012` | `89.41%` / `95.28%` / `92.13%` | `0.5097` → `0.9155` | `n/a` |
| Student `cell46` fixed-14 non-price (`tanh_128`, US) | `+0.00093` | `+0.00324` | `0.5133` / `+0.0002` | `-0.1228` (`0.3081`) | `+0.5227` (`0.5067`) | `0.05392` / `0.40671` | `0.0180` / `0.0113` | `88.98%` / `95.01%` / `94.58%` | `0.5035` → `0.9039` | `n/a` |

### 5.2 Pre-Softsign `W5_2004` Extrapolation Audit (`X_extrap_z_te`, `2019–2026` vs. `2023–2026`)

Values measure pre-softsign z-scores relative to the `2004-01..2018-12` within-economy mean and SD. `epu_global_index`, `imf_gov_debt_gdp`, `us_rdpi_12m_pct`, `home_m2_12m_pct`, and `wg_svar` all suffered extreme post-2018 extrapolation spikes, directly explaining both the `2018-12` non-price underperformance and the dramatic recovery after `S5` re-fitting dropped `epu_global_index`.

| Macro Feature | View | `Q4_18` `n_obs` | `Q4_18` `|z|>3` | `Q4_18` `p99 |z|` | `Q4_18` `max |z|` | `Q4_22` `|z|>3` | `Q4_22` `p99 |z|` | `Q4_22` `max |z|` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `ecb_ciss_monthly` | `h1` | `19893` | `0.00%` | `2.38` | `2.38` | `0.00%` | `0.85` | `0.85` |
| `epu_global_index` | `h1` | `19893` | `48.63%` | `11.31` | `11.31` | `55.38%` | `11.31` | `11.31` |
| `home_10y_yield` | `tier1` | `19706` | `0.00%` | `2.45` | `2.46` | `0.00%` | `1.24` | `1.97` |
| `home_cb_balance_sheet_12m_pct` | `h1` | `19633` | `0.00%` | `2.49` | `2.49` | `0.00%` | `1.16` | `1.16` |
| `home_cb_balance_sheet_12m_pct` | `tier1` | `19611` | `0.00%` | `2.49` | `2.49` | `0.00%` | `1.16` | `1.16` |
| `home_m2_12m_pct` | `h1` | `19633` | `1.51%` | `4.43` | `11.50` | `1.06%` | `3.24` | `5.83` |
| `home_m2_12m_pct` | `tier1` | `19605` | `1.51%` | `4.42` | `11.50` | `1.06%` | `3.24` | `5.83` |
| `imf_current_account_gdp` | `h1` | `19759` | `11.96%` | `3.56` | `3.56` | `23.66%` | `3.56` | `3.56` |
| `imf_current_account_gdp` | `tier1` | `19958` | `24.56%` | `4.21` | `4.21` | `48.05%` | `4.21` | `4.21` |
| `imf_gov_balance_gdp` | `h1` | `19759` | `0.00%` | `1.80` | `2.63` | `0.00%` | `1.30` | `1.30` |
| `imf_gov_balance_gdp` | `tier1` | `19958` | `0.00%` | `1.80` | `2.63` | `0.00%` | `1.30` | `1.30` |
| `imf_gov_debt_gdp` | `h1` | `19759` | `37.32%` | `5.50` | `5.50` | `73.80%` | `5.50` | `5.50` |
| `imf_gov_debt_gdp` | `tier1` | `19958` | `49.11%` | `6.65` | `6.65` | `96.07%` | `6.65` | `6.65` |
| `imf_gov_revenue_gdp` | `h1` | `19759` | `0.00%` | `1.64` | `2.51` | `0.00%` | `1.64` | `2.51` |
| `imf_gov_revenue_gdp` | `tier1` | `19958` | `0.00%` | `1.64` | `2.51` | `0.00%` | `1.64` | `1.64` |
| `imf_real_gdp_growth` | `h1` | `19759` | `0.06%` | `2.77` | `3.84` | `0.00%` | `1.75` | `2.70` |
| `imf_real_gdp_growth` | `tier1` | `19958` | `0.06%` | `2.77` | `3.84` | `0.00%` | `2.43` | `2.70` |
| `us_rdpi_12m_pct` | `h1` | `698` | `18.34%` | `17.04` | `17.04` | `2.22%` | `3.04` | `3.04` |
| `us_rdpi_12m_pct` | `tier1` | `700` | `18.14%` | `17.04` | `17.04` | `2.22%` | `3.04` | `3.04` |
| `wg_baa_aaa_spread` | `h1` | `17638` | `0.00%` | `1.35` | `1.35` | `0.00%` | `0.99` | `0.99` |
| `wg_baa_aaa_spread` | `tier1` | `17615` | `0.00%` | `1.35` | `1.35` | `0.00%` | `0.99` | `0.99` |
| `wg_svar` | `h1` | `17638` | `1.17%` | `11.88` | `11.88` | `0.00%` | `2.79` | `2.79` |

## 6. Honest Assessment: Student vs. AI Models, Feature Picks, and What Transferred Across Shocks

1. **Overall winner across both cutoffs and shocks:** The AI causal sequence family dominated **every single pre-registered winner table** across all `8` steps (`S1–S4, S6–S8`), both views (`h1`, `tier1`), both groups (`A_joint_tw_us`, `B_us_only`), both TW subsets (`tw_test_a`, `tw_test_b`), and both scale heads (`D4c het`, `homo_no_lag`):
   - **Frozen `2018-12` (`S1–S4`):** `fs_causal_residual_gru` won `h1` Group A everywhere (`Q2_18`: `1.023344`, `Q4_18` **Primary**: `0.669750`, `Q3_18` powered: `0.709714`, `Q4_22` slice: `0.846594`, `Q3_22` slice powered: `0.712680`); simpler `fs_causal_ewma_ridge` won `tier1` Group A (via `G1-19` `50%` tie-break) and won **all** Group B (`U.S.-only`) `G1-19` tables (note: on `Q4_18` `h1` `B_us_only` `D4c het`, `bp_fs_cell46_tanh_128` had the strictly highest score at `0.581753` while `fs_causal_ewma_ridge` at `0.577001` won the `G1-19` `50%` tie-break).
   - **Re-fit `2022-12` (`S6–S8`):** On `Q2_22` (`<= 2022-12`), `fs_causal_residual_gru` won both `tier1` and `h1` Group A. On **AI-era `2023–2026`** (`Q4_22` locked test and powered `Q3_22`), the simpler **`fs_causal_ewma_ridge::train_to_2022-12`** (`complexity_rank = 2`, only `26` parameters) took the **`h1` Group A `G1-19` win** (`Q4_22`: `0.880784` strictly highest; `Q3_22`: `0.736611` tie-break win over GRU's `0.73695`), while `fs_causal_residual_gru::train_to_2022-12` won `tier1` Group A (`0.929402` / `0.787553`).
2. **Student's original fixed-feature model (`cell46_tanh_128`, non-price):**
   - **Honest result on `Q4_18` (`2019–2026`, `h1`, Group A, `D4c het`):** scored **`0.516459`** (`-0.044214` vs. `D4c het` null `0.560672`, `p_two = 0.2633`, `1/5` TB folds; `+0.003809` vs. `intercept_only_null`). On the powered open-company **`Q3_18`**, it dropped to **`0.40427`** (`-0.17121` vs. null). It did **not** beat the simple `lag1_w_gap + log10(mcap)` baseline under post-2018 shocks — **and** its `W5_2004` extrapolation exposure was severe (`imf_gov_debt_gdp` `37.32%–49.11%` `|z|>3`, `home_m2_12m_pct` max `11.50`, `us_rdpi_12m_pct` max `17.04`).
   - **Important nuance (fair credit to the student):** On `Q4_18` `h1` Group A (`D4c het`), the student's **fixed `8`-feature** model (`0.516459`) actually **lost less** than **both** `2018-12` fold-internal non-price selectors (`bp_fs_cell46_tanh_128`: `0.442610`; AI #1 `bp_fs_gated_linear`: `0.415990`), because those selectors picked `epu_global_index` (`48.63%` `|z|>3` in `2019–2026`). Once `S5` re-fitted on `Q1_22` (dropping `epu_global_index`), non-price models recovered sharply to near-null (`0.6806–0.6832` vs. `null_ref = 0.6914` on `Q4_22`; `0.5632–0.5667` vs. `0.5734` on `Q3_22`), confirming that **purely non-price macro/fundamental inputs add little or no net value above `lag1_w_gap + log10(mcap)` for 1-month-forward envelope prediction**.
3. **What genuinely drove predictive accuracy (and what did NOT):**
   - **Huge `w` (volatility) gains, near-zero `m` (direction) gains:** Across `Q4_18` `h1` Group A, the winning GRU gained `+0.11661` on width `w` while scoring `-0.00753` on midpoint `m` (`ROC AUC(m > 0) = 0.5345`, `BSS = -0.0256`). None of the `10` entries reliably predicted next-month price direction out-of-sample.
   - **Past-price causal sequence state beats static non-price snapshots:** Comparing `cell46_bp` **all-causal** vs. `cell46_bp` **non-price** holds the architecture (`bp_fs_cell46_tanh_128`) identical while adding causal past-price signals: on `Q4_18` `h1` Group A, it jumped from `0.442610` to **`0.620154`** (`+0.17754` `log10` units ≈ `1.505×` geometric likelihood!).
   - **Re-fitting through COVID (`S5`) dramatically helped Group A `h = 1` on `2023–2026`:** Every single Group A `h = 1` model improved in **both** `Q4_22` (`+0.0301` to `+0.1510`, `5/5` TB folds) and powered `Q3_22` (`+0.0243` to `+0.1986`, `5/5` TB folds), showing that periodic causal re-fitting matters substantially when macro regimes shift.
   - **Student's `G1-25` pre-test prior context:** Recall from `Stage5_Q1_18_Feature_Assessment_and_Stage6_Test_Roster.md` that the student's `14 Yes / 10 No` family prior had `h=1` `D4c het` `BH` `MCC = -0.0510` (`TP=1, FP=13, TN=9, FN=1`, Fisher `p = 1.0000`, `brier_score = None`). Combined with the Stage 6 locked-test results above, the honest empirical conclusion is that **volatility persistence and causal sequence dynamics — not static macro/fundamental picks or directional guessing — drive almost all out-of-sample envelope likelihood**, and the student's **anti-jurisdiction (`§3.5`)**, **sealed chronological opening (`S1..S8`)**, and **honest `n_eff < 30` under-power disclosure** guardrails held cleanly end-to-end.
4. **Known remaining limitations (disclosed transparently):**
   - Locked-test `Q2`/`Q4` frame generalization remains **`"not established for the frame"`** (`n_eff_3a = 21.29–24.86` Group A, `14.43` Group B `< 30`) due to the bounded `15`-company U.S. sealed fetch (`Entry 311`).
   - Residual `(|r_m|, r_z)` volatility-shock coupling (`dCor ≈ 0.64–0.68`) violates strict conditional independence between `m` and `w` residuals during extreme shocks — a natural next modeling improvement (joint scale-coupled / multivariate Student-$t$ residual head) beyond this project's frozen Stage 6 scope.
   - Six `TWT49U` list files with explicit cash-dividend columns were skipped (consistent with Stage 3/4 corporate-action parsing policy).

---
*Generated strictly from verified files on disk: `Data pipeline/Replication snapshots/stage6_roster_lock_v1.json`, `opening_ledger.tsv`, `stage6_sequenced_S1..S8_summary.json`, and local `processed/stage6_locked_test/sequenced_opening/*/stage6_step_completion_*.json`.*

## 7. Post-Opening Follow-Up Addendum (`2026-12-21`)

All `50` frozen code/config files listed in `stage6_roster_lock_v1.json` remain unmodified (`0` SHA-256 changes). Three post-opening follow-up analyses were executed strictly against the saved Stage 6 summaries and already-opened quadrants (zero new openings, zero refits on test data):

1. **Comparable scoring & small-sample confidence audit (Claude Fable 5.2 / Opus 5.5):** `Data pipeline/stages/stage6_guess_scoring_and_confidence.py`, tracked snapshot `Data pipeline/Replication snapshots/stage6_guess_scoring_and_confidence_summary.json`, AI report `Data analysis/Stage6_Guess_Scoring_and_Confidence_Report_by_Claude.md`, and `Writeup_figures/figure_1_*.png`, `figure_2_*.png` — small-sample Student-$t$ / weighted-SE adjustment (correcting nominal `95%` coverage from `91.7%–94.0%` [company] / `87.8%` [5 time blocks] to `~95%`), `48`-comparison multiplicity check (`0` surviving `BH` 5%), Wilson autocorrelation-adjusted upper bounds on failure months, and `2`-story course likelihood-ratio comparison.
2. **Primary-slot month-by-month attribution (Claude Opus 5.5):** `Data pipeline/stages/stage6_measure_attribution_by_month.py`, tracked snapshot `Data pipeline/Replication snapshots/stage6_measure_attribution_by_month_summary.json`, AI report `Data analysis/Stage6_Measure_Attribution_by_Month_Report_by_Claude.md`, and `Writeup_figures/figure_3_*.png` — frozen-model `Q4_18` `h1` `all_at_baseline`, `one_at_baseline`, `placebo_shift` (`12..84` months), Spearman correlations, and central finite-difference sensitivity.
3. **Exact Week 3 / Week 5 chain-rule derivatives, multi-slot attribution, epistemic hierarchy, & 3-tier contribution audit (Gemini 4 Neon):** `Data analysis/stage6_attribution_and_derivatives.py` (unit tests: `Data analysis/test_stage6_attribution_and_derivatives.py`), tracked snapshot `Data pipeline/Replication snapshots/stage6_attribution_and_derivatives_summary.json`, and generated report `Data analysis/Stage6_Attribution_Derivatives_and_Contribution_Audit.md` — extends month attribution and exact analytical chain-rule derivatives (`dScore/dz_j`, verified against central finite differences) across all `6` active (non-constant) frozen Cell 46 fixed-measure slots (including powered `Q3_18` and `Q3_22` and active U.S.-only `fixed_14` slots), reconciles `all_at_baseline` vs. `intercept_only_null`, codifies the `5`-tier epistemic attribution hierarchy, and logs the `3`-tier student/AI contribution ledger.
4. **Target-distribution nuance, baseline terminology correction, helper sync, & PAI React website (`2026-12-22`, Gemini 4 Neon):** Synced `Write-up Text.md`, `Write-up, Short.md` *(PDF not rebuilt)*, `W6 Alignment. Beyond PAI.ipynb`, `Stage5_Data_and_Preprocessing_Presentation.ipynb`, `Stage5_Analyze_Gaps_and_Readiness_Report.md`, `Stage5_Q1_18_Feature_Assessment_and_Stage6_Test_Roster.md`, `Agent_Governance_and_Quality_Gates.md`, `File_and_Folder_Catalog.md`, and the synced PAI React website (`pai-final-project/`, `20` anchored glossary cards with `useId()` exact-source return links and `<Vec>`/`<Mat>` vector-vs.-matrix notation): documented `ln(L/A)` lower-tail stretching (`14.67 -> 37.68`), `Option 2A` $(\vec{x}_i, \vec{s}_i)$ conditional-independence equation vs. `W1` `|r_m|, r_z` coupling, monthly-only intramonth-order limit, linear $2 \times 2$ Jacobian matrices $\mathbf{J}_{\text{fwd}}/\mathbf{J}_{\text{inv}}$ change-of-basis boundary (vs. nonlinear `ln` Jacobians), arrow-vector ($\vec{\cdot}$) vs. bold-matrix ($\mathbf{J}$) vs. upper-case scalar notation disambiguation, removed all `"zero-input"` labels for `null_ref`/`intercept_only_null` (describing them cleanly as constant-centre references taking no predictor inputs, distinct from frozen-network standardized `neutral baseline 0`), and verified/synced why area is the denominator of density, that patch area is `Δm × Δw` (not `m × w`), `∬_R` CDF factorization + zero-area `w = 0` term, total-mass normalization (`0.9999999999`, err `7.30e-11`), open `Q1_18` empirical patch counts (`n = 20,349`, down-month `116` vs. `91` caveat), and tilted-parallelogram double-integral conservation (`0.0057425563`, diff `4.30e-15`). All `50/50` frozen SHA-256 files in `stage6_roster_lock_v1.json` remain unchanged.

Note on live-ledger tests post-`S8`: two pre-opening assertions in `Data pipeline/tests/test_stage6_sequenced_opening.py` (`next_step == S1_OPEN_Q2_18` and `Q1_22` sealed) fail against the legitimately opened post-`S8` `opening_ledger.tsv` (`complete_verified`, `next_step = none`), as expected after Stage 6 completion.
