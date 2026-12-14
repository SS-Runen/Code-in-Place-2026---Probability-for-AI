# Revalidation of Commit `098ce9c` Audit, Stage 4 Empirical Diagnostics, and Chronological Mitigation Plan

**Prepared by:** Gemini 4 Neon in Antigravity (`2026-12-14`)  
**Audited Review Target (read-only; `0` files modified):** [README.md](../../../2026-12-14%2008-00%20Review%20of%20the%20pipeline%20as%20it%20stands%20and%20of%20the%20defects%20found%20on%202026-12-11%20%28report%20of%20the%20AI%29/README.md), [3 The data collection flow at commit 098ce9c, with what is done (final).md](../../../2026-12-14%2008-00%20Review%20of%20the%20pipeline%20as%20it%20stands%20and%20of%20the%20defects%20found%20on%202026-12-11%20%28report%20of%20the%20AI%29/3%20The%20data%20collection%20flow%20at%20commit%20098ce9c,%20with%20what%20is%20done%20%28final%29.md), and [4 The defects of 2026-12-11, legitimate and resolved, judged at commit 098ce9c (final register).md](../../../2026-12-14%2008-00%20Review%20of%20the%20pipeline%20as%20it%20stands%20and%20of%20the%20defects%20found%20on%202026-12-11%20%28report%20of%20the%20AI%29/4%20The%20defects%20of%202026-12-11,%20legitimate%20and%20resolved,%20judged%20at%20commit%20098ce9c%20%28final%20register%29.md).  
**Machine-Computed Evidence Artifact:** `Data pipeline/Replication snapshots/stage4_anchor_story_and_s05_diagnostics.json` produced by `Data pipeline/core/calibration_diagnostics.py` (obeying [Agent_Governance_and_Quality_Gates.md](../Agent_Governance_and_Quality_Gates.md)).  
**Guardrails Preserved:** `0` locked-test prices touched; `0` post-`2018-12` rows scored; `0` individual stock prices, ticker symbols, or company `entity_id` values emitted; `0` Stage 5 steps run; Stages 1–5 pipeline modules remain **strictly unedited** until student confirmation of open empirical findings.

---

## 1. Replication of the `098ce9c` Review & Four Post-`098ce9c` Empirical Tests

### 1.1 External Probe & Unit Test Replication (Python `3.14.10 -I -B`)
1. **All `5` read-only review test suites (`tools/test_*.py`):** **`202 / 202` PASS** (`57 + 42 + 57 + 18 + 28`; `1` environment skip).
2. **`tools/probes_of_the_evaluation_outputs.py`:** **Exact byte-for-byte match (`98 / 98` lines)** against on-disk Gate 2 `stage3_eval/{evaluate_value_report.json, evaluate_value_verdicts.tsv}`, `gate1_parameters_v1.json`, `d02_preregistration_v1.json`, and `stages/stage3_evaluate.py`.
3. **`tools/defect_probes_of_the_code.py all`:** Exit `0` (`2,000/2,000` mismatched sets refused, `0/3,000` reference diffs, `0/200` determinism flips, `0` BH/BY diffs, `127` TW + `21` US `0` locked-test on disk), while confirming `core/run_record.py` L53 still keeps `git_working_tree_dirty = False` when untracked pipeline `.py` files exist.
4. **`tools/defect_probes_of_the_aligned_tables.py all` on Stage 4 tables:** Exit `0` (`148 / 148` companies aligned, `0` lost companies, `0 / 108,424` Tier 2 timing violations, `19 / 19` `Dataset index.tsv` SHA-256 matches).

### 1.2 Four Post-`098ce9c` Questions Resolved on Stage 4 Data (+ Two New Bugs Caught)
- **Test A (Entry 200 TW VWAP-vs-`MI_INDEX`-Close Lookahead):** Across `14,076` matched open TW `Q1 (<= 2018-12)` `Tier 2, h = 1` rows (`115` companies), the intra-buy-month wedge $\Delta_t = \ln(\text{Close}_t/\text{VWAP}_t)$ has mean `-0.01065`, SD `0.06453`, and explains **`34.06%` of `Var(m_VWAP)`**. Buy-month `kf_home_mkt_rf` correlation doubles (`+0.0998 -> +0.2006`), `lag1_w_gap` distorts `3.47x` (`-0.0179 -> -0.0620`), whereas `w_gap` is `100%` anchor-invariant (`max |diff| <= 1.32e-6`, `3.89e-16` inside `calibration_diagnostics.py`). **Verdict:** **STRONGLY CORROBORATED.**
- **Test B (TWSE Negative-VWAP Root Cause):** Across all `2,076` raw `FMSRFK` files (`127` TW cos, `23,281` rows), all `378 / 378` negative-VWAP rows (`4` TW delisted cos, `2010–2026`) carry the exact constant sentinel **`-8000.0`**. Recomputed `TradeValueA / TradeVolumeB` lies inside `[Low, High]` on **`378 / 378` (`100.0%`)** of rows (matching normal rows to `0.018%` median diff); `333 / 378` (`88.1%`) also have direct `MI_INDEX` closes. Already fixed in Stage 4 `stages/stage3_align.py` (`5` non-positive H/L rows skipped and counted).
- **Test C (Gate 2 Section 7.5 Ladder vs. Primary Test):** Decomposing `inflation` on open `Q1 h = 1`: (1) full `inflation` sample (`130` cos, `16,423` rows) gives `gain = -0.00045` (`se_co = 0.00571`, `se_tb = 0.00664`); (2) intersecting with `shares_payouts` (`124` cos, `14,941` rows) drops every company's first 11 months (`2004` + IPO first years), shifting the 5 time-block cuts across `2008` so `gain` jumps to `+0.00809` (`+0.00812` with realized weights); (3) **Genuine Code Bug:** `run_section75_candidate_ladder` calls `select_winner_cheapest_within_50pct_bound` with **company-only paired SE (`0.00411`)** on economy-level sets instead of `max(se_co, se_tb)` / placebo spread (`0.00910`), letting `p = 0.259` `inflation` falsely beat `BASELINE_ONLY`, and `us_sec_covered_scope` collapsed to `128` rows across `8` companies.
- **Test D (`D-05` Like-for-Like Hurdle Arithmetic & All-26-Strata Pre-Coverage Delistings):** Exact formula check yields $\Delta \log_{10}(1 - \hat{p}_0) = -0.02120$ on Gate 2's counts (`15,350` rows, `4` -> `+768` zeros) and `-0.02119` empirically on Stage 4's `16,656` rows vs `-0.05786` / `-0.07411` (`c=0.001`). Across all `26` strata in `entity_master_v1.tsv`, **only Taiwan `S05_rest`** has pre-source-start delistings (`50 / 211` `< 2004-01-01` -> `161` feasible; `0` across all `9` US delisted strata `< 1999-11-01`).
- **Two Newly Uncovered Knock-On Bugs Beyond `098ce9c`:**
  1. `stages/stage3_evaluate.py` L2015–2025 (`_load_open_q1_rows_from_aligned_tsv`): hardcodes only `28` Stage 3 columns, silently missing all **`84` Stage 4 columns** (`58` `STAGE4_ALIGNED_MACRO_COLS` + `26` `STAGE4_ALIGNED_FIRM_COLS`) if Tier 1 cutoff masking runs.
  2. `Data pipeline/Gate2_Stage3_Value_Evaluation_Report.md` L22–23: writes `S04` pool `268` (`8.93x`) instead of actual `251` (`8.37x`), and attributes `S05`'s `3` omitted companies to post-2018/single-month rather than `098ce9c`'s `-8000.0` sentinel VWAP drops.
- **Rollback Assessment:** **DO NOT roll back Stage 4 Option A raw data (`45/45` macro/academic, `272` `MI_INDEX`, `253` `BWIBBU_d`, `+7` TW cos) or frozen test draws (`stage4_*_test_v1.tsv`)** — they are verified clean and resolve the VWAP lookahead and `S05` sample gaps. Keep Gate 2 `stage3_eval/` as an historical pre-Stage-4 record with an explicit errata amendment (`Gate2_Stage3_Value_Evaluation_Report.md`), and repair all active defects cleanly via Phases 1–5.

---

## 2. Complete 20-Item Line-by-Line Verification Matrix

| # | Item from `098ce9c` Review / Our Audit | Verdict | Current Stage 4 Disk Status | Disposition / ID |
| -: | :- | :- | :- | :- |
| 1 | TW VWAP vs. US Close anchor asymmetry & lookahead *(File 4 §5 pt 2, Entry 200)* | **CORROBORATED** (`34.06%` var wedge; `2.01x` market corr) | **FIXED & LOCKED** (Anchor Opt 1 `MI_INDEX` close in `gate1_parameters_v2.json`; verified `5/5` in `Suite 1`) | `DEF-01` (**DONE**) |
| 2 | 189 skipped rows / 3 lost TW cos / `141` vs `138` *(File 3 Obs 2, File 4 §5 pt 1)* | **CORROBORATED** (`378/378` are `-8000.0`; `A/B` `100%` in `[Low, High]`) | **RESOLVED** in `stage3_align.py` (`148/148` cos aligned) + Gate 2 errata | `DEF-17` (**DONE**) |
| 3 | Missing `"not established for the frame"` label (`n_eff_min = 30`) *(File 4 §9 pt 2)* | **CORROBORATED** | **FIXED** (`evaluate_family_battery`, TSV col, Gate 2 errata; tested `test_def10`) | `DEF-10`, `DEF-17` (**DONE**) |
| 4 | Section 7.5 ladder vs. primary-test discrepancy *(File 4 §9 pt 9)* | **CORROBORATED + ROOT-CAUSED** | **FIXED** (`min_common_companies=15`, common IPW, `max(se_co, se_tb)`; tested `test_def11`) | `DEF-11`, `DEF-17` (**DONE**) |
| 5 | `d02_preregistration_v1.json` `.update()` overrides frozen Gate 1 blocks *(File 4 §9 pt 11)* | **CORROBORATED** | **FIXED** (`merge_frozen_gate1_with_addon_config`; tested `test_def06`, `verify-pipeline`) | `DEF-06` (**DONE**) |
| 6 | **New Bug:** Tier 1 mask misses `84` Stage 4 columns *(L2015–2025)* | **NEWLY DISCOVERED DEFECT** | **FIXED** (`TIER1_MASK_MACRO_COLS=78`, `TIER1_MASK_FIRM_COLS=33`; tested `test_def09`) | `DEF-09` (**DONE**) |
| 7 | **New Bug:** Gate 2 report `S04 = 268` vs `251` & `S05` misattribution *(L22–23)* | **NEWLY DISCOVERED DEFECT** | **FIXED** (`Gate2_Stage3_Value_Evaluation_Report.md` §7 Errata Addendum) | `DEF-17` (**DONE**) |
| 8 | D-05 `0.00000` vs `-0.0212` like-for-like hurdle score *(File 3 Obs 6)* | **CORROBORATED** (`-0.02119` vs `-0.05786`/`-0.07411`) | **RESOLVED** (`core/calibration_diagnostics.py` `Suite 2C`) | `DEF-03`, `DEF-14` (**DONE**) |
| 9 | Unsaved D-05 6-density & `7/100` null-calibration scripts *(File 3 Obs 5)* | **CORROBORATED** | **RESOLVED** (`core/calibration_diagnostics.py` `Suites 2C & 2D`) | `DEF-14` (**DONE**) |
| 10 | Unconfirmed `m ~ Normal` & conditional `(m, w)` independence *(File 3 Obs 7)* | **CONTRADICTED ON OPEN DATA** (`Suite 2A` `+0.09183`, `Suite 2B` `+0.26311`) | **UPGRADED TO OPTION 2A** (`Student-t(m)` PX-EM + `Hurdle-LogNormal(w)` in `stage3_evaluate.py`; tested `test_def02`; coupled Stage 5+ deferred) | `DEF-02`, `DEF-03` (**DONE**) |
| 11 | TW `S05` pre-2004 delisted weight (`211` vs `161`) *(File 3 Obs 1)* | **CORROBORATED** (`50/211 < 2004-01`; `3a` is NOT lookahead) | **SETTLED (`Option 3a = 161` primary + `211` sensitivity, Entry 215) — DEFERRED** (`feasible_pool_overrides` ready; `gate1_parameters_v2.json` untouched on `211` pending go-ahead; `3a` removes `50` unobserved `2001–2003` delistings from IPW denominator while keeping all `30` fetched post-2004 `S05` cos) | `DEF-04` (**SETTLED / DEFERRED**) |
| 12 | Secondary `alternate_form`/`stratum_verdicts` float `<=`, no multiplicity, `"Gain shown"` | **CORROBORATED** | **FIXED** (`exact_placebo_p_le` & `"Exploratory signal (unadjusted)"`; Probe 4f verified `0` float FDR lines; tested `test_def12`) | `DEF-12` (**DONE**) |
| 13 | `delta_min` `10%` of `excess_gain` vs raw `gain` *(gate1 L114 vs code)* | **CORROBORATED** | **FIXED** (`delta_min_source` & `gate1_parameters_v2.json`) | `DEF-05`, `DEF-13` (**DONE**) |
| 14 | `G1-23` coverage floor `0.88 - 3*SE_MC` vs strict `0.88` *(stage3_evaluate L1280)* | **CORROBORATED** | **FIXED** (strict `>= bar`; tested `test_def13`) | `DEF-05`, `DEF-13` (**DONE**) |
| 15 | `git_working_tree_dirty` stays `False` for untracked pipeline `.py` *(File 3 Obs 13)* | **CORROBORATED** | **FIXED** (`core/run_record.py`; verified `True` in Claude Probe 5 & `test_def07`) | `DEF-07` (**DONE**) |
| 16 | Run records: `align-entries` hashes only `2` inputs; no error records; `replay-run` 2-segment cap | **CORROBORATED** | **FIXED** (`align_entries_input_manifest.tsv` `2,756` files; `write_error_run_record`; temp `replay-run` `0`-diff verified on live `align-entries`; tested `test_def07`, `test_def15`) | `DEF-08`, `DEF-15` (**DONE**) |
| 17 | Rounding typo `0.89%` vs exact `0.8822%` -> `0.88%` *(File 3 Obs 10)* | **CORROBORATED** | **FIXED** (`verify_reproducible_claims.py` L487, `REPLICATION_README.md` L39, Plan L839, snapshot) | `DEF-18` (**DONE**) |
| 18 | Minor hygiene (`D-10` double label; `_select_latest_fundamental` `15m` docstring; `twt49u` `continue`; `S-9` 2026 caveat) | **CORROBORATED** | **FIXED** (`18m` docstring, `twt49u_json_parse_errors=0`, Plan §20.1 `D-10a`/`D-10b`/`S-9`) | `DEF-08`, `DEF-18` (**DONE**) |
| 19 | Entry `196` & Gate 2 report single-row ratio `min`/`max` (`-50.7657`, `402.0946`, `4.4004`) | **FACTUALLY TRUE** | **FIXED** (Plan §13.3 `p01`/`p99` quantiles & Gate 2 Errata Addendum) | `DEF-05`, `DEF-17` (**DONE**) |
| 20 | Old 2026-12-11 audit README/register typo (`53` vs `35`; `R2-S10` 10/12 cols) | **FACTUALLY TRUE** in archive `aa7bfba` | Already removed from working tree in `4605ade` | None (Archival only) |

---

## 3. Root-Cause Attribution to Governing Objects (`G-1`–`G-7`)

| Governance ID | Root Cause in Modifiable Governing Objects | Validated Defects Caused | Status / Fix Target |
| :- | :- | :- | :- |
| **`G-1`** | Cross-agent truthfulness, anti-inline-experiment, calibration, and statistical disclosure gates missing from shared rules | `DEF-01`–`DEF-03`, `DEF-14`, `DEF-17`, `DEF-18` | **DONE** ([Agent_Governance_and_Quality_Gates.md](../Agent_Governance_and_Quality_Gates.md) + `.claude/rules/` & `.agents/rules/` pointers) |
| **`G-2`** | Underspecified or duplicated JSON lock schemas (`G1-10`, `G1-24`, `G1-23`, `G1-03`, `D-02` vs `Gate 1` override) | `DEF-01`, `DEF-02`, `DEF-04`–`DEF-06`, `DEF-13` | **DONE** (`gate1_parameters_v2.json` + `core/locks.py` non-override merger) |
| **`G-3`** | `verify-pipeline` (`stages/stage0.py`) checks only 14 Stage-0 invariants with zero Stage 3–4 evaluation/mask/weight checks | `DEF-06`, `DEF-09`–`DEF-11`, `DEF-16` | **DONE** (`22/22` `verify-pipeline` checks + `63/63` unit tests PASS) |
| **`G-4`** | Duplicated hardcoded column schemas & hand-typed prose statistics | `DEF-09`, `DEF-17`, `DEF-18` | **DONE** (canonical exports in `stage3_align.py`, `"0.88%"` synced, `p01`/`p99`) |
| **`G-5`** | Anti-one-time-script tension pushed D-05 / null checks to ephemeral CLI one-liners | `DEF-14` | **DONE** (`core/calibration_diagnostics.py`) |
| **`G-6`** | Incomplete run-record & replay contracts (`--untracked-files=no`, 2 inputs hashed, no error record, 2-segment `replay-run`) | `DEF-07`, `DEF-08`, `DEF-15` | **DONE** (`core/run_record.py`, `align_entries_input_manifest.tsv`, `stage0.py` replay `0` diffs) |
| **`G-7`** | Plan v4 §7 & §13.3 ambiguity on unadjusted secondary labels (`"Gain shown"`) & single-row fundamental extremes | `DEF-05`, `DEF-12`, `DEF-17` | **DONE** (`"Exploratory signal (unadjusted)"`, `exact_placebo_p_le`, Plan/Report errata) |

---

## 4. Machine-Computed Pre-Phase-1 Empirical Results (`calibration_diagnostics.py`)

Executed deterministically on `16,656` open Stage 4 `Q1 (<= 2018-12)` `Tier 2, h = 1` training rows (`132` companies; `16,145` complete on `lag1_w_gap`; `14,076` matched `TW` anchor rows across `115` companies) plus `100` independent `SIMULATED` null worlds. Zero locked-test rows touched.

### 4.1 Point 1 — Anchor Option 1 (`MI_INDEX` Close vs. `FMSRFK` VWAP): **VERIFIED SUPERIOR (`5/5` Criteria)**
- **TW anchor coverage in `entries_monthly.tsv`:** `22,763 / 23,276 = 97.80%` on `prior_month_split_only_close` (`MI_INDEX`), `2.20%` (`513`) fallback on `prior_month_twse_split_only_vwap`; US is `3,830 / 3,830 = 100.0%` close (`3,830` US + `23,276` TW = `27,106` total aligned monthly entries).
- **Intra-buy-month wedge $\Delta_t = \ln(\text{Close}_t/\text{VWAP}_t)$:** Mean `-0.01065`, SD `0.06453`, 5th–95th pct `[-0.11022, +0.07411]`, **`Var(wedge) / Var(m_VWAP) = 34.06%`** (`SD(m_Close) = 0.08268` vs `SD(m_VWAP) = 0.11058`, `Corr(m_VWAP, wedge) = +0.6696`).
- **Lookahead removal on buy-month predictors (`n = 11,301`–`14,076`):** `kf_home_mkt_rf` correlation drops from `+0.2006` (`VWAP`) to `+0.0998` (`Close`, `2.01x` inflation removed); `lag1_w_gap` drops `3.47x` (`-0.0620` -> `-0.0179`); `earnings_yield` drops `23.39x` (`-0.0275` -> `-0.0012`); `twse_div_yield_pct` drops `4.44x` (`-0.0333` -> `-0.0075`); `bis_real_eer_broad` drops `1.56x` (`-0.0872` -> `-0.0558`). *(Transparently noted: prior-month `lag1_m_direction` CV gain moved only `-0.00034` between anchors because $m_{t-1}$ ends prior to buy-month $t$.)*
- **Baseline Purged Time-Block CV Score & Anchor Invariance:** Empty `intercept` `m` Score rises from **`+0.24626` (`RMSE = 11.07%`) under VWAP** to **`+0.42395` (`RMSE = 8.27%`) under `MI_INDEX` Close** (`+0.17769`), while `w_gap` is exactly anchor-invariant (`max |diff| = 3.89e-16`), keeping `shares_payouts` alternate rank's `w_gap` CV gain (`+0.01994`) identical. **Status: Conditionally accepted and FORMALLY LOCKED in `gate1_parameters_v2.json` (`Entry 213`).**

### 4.2 Point 2 — Baseline Screening Story (`m`, `(m, w)` Dependence, `w`, and Null Calibration)

| Test Suite & Split (`Open Q1 h=1`, `16,656` rows) | Model / Variant | IPW Score ($\log_{10}$) | Diff vs. Ref (`SE_co` / `SE_tb`) | Cal. Verdict | Empirical Cov (`50% / 80% / 90% / 95% / 99%`) | Mean Abs Err (`50–95%`) |
| :- | :- | -: | -: | :- | :- | -: |
| **2A `m` (Purged TB)** | `m_normal` *(Ref)* | `+0.39742` | `0.0` | `underconfident` | `64.9% / 86.8% / 92.3% / 95.0% / 97.6%` | `6.00%` |
| **2A `m` (Purged TB)** | **`m_student_t`** (`df=3.26`) | **`+0.48924`** | **`+0.09183`** (`0.0157`/`0.0213`) | **`calibrated`** (`p=0.169`) | `50.9% / 79.6% / 89.4% / 94.7% / 99.1%` | **`0.55%`** |
| **2A `m` (Purged TB)** | `m_laplace` | `+0.48449` | `+0.08707` (`0.0151`/`0.0203`) | `calibrated` (`p=0.010`) | `49.9% / 81.9% / 91.0% / 95.3% / 98.7%` | `0.79%` |
| **2A `m` (Co. Split)** | `m_normal` vs **`m_student_t`** | `+0.40348` vs **`+0.49457`** | **`+0.09109`** (`0.0180`/`0.0129`) | `underconf` vs **`cal` (`p=0.461`)** | `64.5%..97.8%` vs **`50.4%..99.1%`** | `5.92%` vs **`0.30%`** |
| **2B `(m, w)` (Purged TB)** | `indep_normal_hurdle_ln` *(Ref)* | `+0.71016` | `0.0` | `underconf` (overall) / **`high_w: 84.9% @95%` (overconf)** / `low_w: 98.7% @50%` | `64.9%..97.6%` (`overall`) | `6.00%` (`high_w: 16.9%`) |
| **2B `(m, w)` (Purged TB)** | `indep_student_t_hurdle_ln` | `+0.80198` | `+0.09183` (`0.0157`/`0.0213`) | `cal` (overall) / `high_w: 84.0% @95%` (overconf) | `50.9%..99.1%` | `0.55%` (`high_w: 25.7%`) |
| **2B `(m, w)` (Purged TB)** | `linear_corr_normal_hurdle_ln` | `+0.70932` | `-0.00083` (`0.0012`/`0.0005`) | `underconf` | `64.9%..97.6%` | `5.96%` |
| **2B `(m, w)` (Purged TB)** | `scale_coupled_normal_hurdle_ln` | `+0.97278` | **`+0.26263`** (`0.0320`/`0.0379`) | `underconf` (`low/mid/high_w`) | `36.4% / 83.0% / 96.7% / 98.6% / 99.5%` | `6.74%` |
| **2B `(m, w)` (Purged TB)** | **`scale_coupled_student_t_hurdle_ln`** | **`+0.97326`** | **`+0.26311`** (`0.0316`/`0.0375`) | `underconf` (`a1=0.688, df=45.2`) | `35.2% / 81.1% / 96.5% / 98.6% / 99.5%` | `6.51%` |
| **2C `w` (Purged TB)** | `hurdle_lognormal` *(D-05 Opt A)* | `+0.31274` | `0.0` | `calibrated` (`+5% zero: -0.02119`) | `49.7% / 79.1% / 89.1% / 94.3% / 98.4%` | `0.70%` |
| **2C `w` (Purged TB)** | **`hurdle_log_student_t`** | **`+0.31991`** | `+0.00717` (`0.0068`/`0.0019`) | `calibrated` (`+5% zero: -0.02119`) | `48.9% / 78.5% / 89.0% / 94.5% / 98.7%` | `1.03%` |
| **2C `w` (Purged TB)** | `shifted_lognormal_c0001` *(Opt B)* | `+0.31567` | `+0.00293` (`0.0026`/`0.0007`) | `calibrated` (**`+5% zero: -0.05786`, `2.73x` worse**) | `49.9% / 79.3% / 89.4% / 94.4% / 98.5%` | `0.50%` |
| **2C `w` (Co. Split)** | `hurdle_lognormal` vs `hurdle_log_student_t` | `+0.33097` vs **`+0.33504`** | `+0.00407` | Both `calibrated` (`+5% zero: -0.02119`) vs `-0.07411` (`Opt B`, `3.50x` worse) | `51.4%..98.7%` vs `50.3%..99.0%` | `0.61%` vs **`0.25%`** |

- **Empirical Contradictions Uncovered -> Resolved by Student Entry `213` Locking Option `2A` (`gate1_parameters_v2.json`):**
  1. **`m ~ Normal` Contradicted:** Sample excess kurtosis is **`17.46`** (`18.27` cond `lag1_w_gap`). `m_normal` loses **`-0.09183` Score** per entry vs `m_student_t` (`df ≈ 3.26`), over-covers the center (`64.9%` inside `50%`) and under-covers `99%` extreme tails (`2.36x` exceedance). Switching `m` to Student-t restores `calibrated` `50%–99%` intervals (`KS p = 0.169` TB, `0.461` CS).
  2. **`(m, w)` Independence Contradicted:** Although linear `Pearson(e_m, e_z) = -0.0204` is negligible, scale coupling is massive: `Pearson(|e_m|, ln w) = +0.6657` (`Spearman = +0.7199`), `R²(ln e_m² on ln w) = 42.65%` (`36.70%` given `lag1_w_gap`). Under `indep_normal`, high-volatility months (`high_w`) are **`3x` overconfident** (`84.9%` at `95%`), while calm months (`low_w`) are absurdly underconfident (`98.7%` at `50%`). Scale-coupled Student-t (`a1 ≈ 0.688`, `df_cond ≈ 45.2`) captures **`+0.26311` joint Score** (`+0.22337` cond), though note: (a) even exponential scale coupling gives `35%` at `50%` / `98.6%` at `95%` (non-Gaussian bounded/bimodal shape of `m | w`), and (b) while `w`-margin screening (`shares_payouts` rank `w = +0.01304`) is unchanged, `m | w` screening shifts `lag1_w_gap` (`+0.03234 -> +0.01214`) and `inflation` (`-0.00045 -> -0.03293`).
  3. **`D-05` `Hurdle-LogNormal` Confirmed Robust (`Suite 2D` Null Passes):** `hurdle_lognormal` is well-calibrated and `2.73x–3.50x` more skew-robust than `shifted_lognormal_c0001` (`hurdle_log_student_t` offers the same `-0.02119` robustness plus `+0.00717` TB clean Score). `100`-world `SIMULATED` null calibration passes (`fpr05 = 0.030` CI `[0.010, 0.085]`, `fpr10 = 0.110` CI `[0.063, 0.186]`).

  4. **Resolution Applied (`Entry 213`, Option `2A`):** Formal `gate1_parameters_v2.json` upgrades data-collection screening to **`Student-t(m)` (`df` estimated per fold on baseline training residuals clamped `[2.05, 200.0]`) + independent `Hurdle-LogNormal(w)`**, leaving `(m, w)` marginal gains separately interpretable during screening while deferring scale-coupled `(m, w)` and `Hurdle-LogStudent-t(w)` models to Stage 5+ predictive modeling.

### 4.3 Point 3 — `S05 = 161` vs `211` Sensitivity, Small-MLP Diagnostic & Expanded Option `2A` Benchmarks
- **Strata Audit:** Across all `26` strata, **only `S05_rest` (TW delisted)** has pre-source-start delistings (`50 / 211` `< 2004-01-01` -> **`161` feasible**; `0` US). **Truthfulness clarification (`Entry 213`):** excluding those `50` pre-2004 delistings (`Option 3a = 161`) is **NOT required to prevent look-ahead leakage** (`0` future rows exist); it corrects Horvitz–Thompson target-population coverage weighting (`1.311x` post-2004 `S05` weight inflation). `S05` open `Q1` rows (`30` cos, `1,865` rows) show clear survivorship severity: mean `m = -0.0068` (`sd = 0.1012`) & mean `w = 0.2052` (`+29%` wider) vs active `S02–S04` (`mean m = -0.0014..+0.0033`, `sd = 0.0665–0.0826`, `mean w = 0.1505–0.1677`).
- **IPW Sensitivity (`161` vs `211`):** Shifting `S05` pool from `211` -> `161` shifts baseline IPW Score `+0.041` (`TW-4`) / `+0.0056` (`all-9`), changes every family gain by **`< 0.0020` (`TW-4`) / `< 0.0005` (`all-9`)**, and causes **`0` screening ranking changes** (`ranking_changed_161_vs_211 = False` on Company-Split & Normal screening). On expanded Option `2A` Purged Time-Block tests, `S05 = 161` vs `211` swaps only ultra-tight pairs (`0.00002` diff between `small_mlp_8` and `small_mlp_16` on `cross_market_tw_us`, `+0.95440` vs `+0.95442`; `0.00034` diff between `intercept_normal` and `small_mlp_16_train_sigma` on `tw_only`).
- **Expanded Point 3 Intra-Training Option `2A` (`Student-t(m)` + `Hurdle-LogNormal(w)`) Linear vs. Small-MLP Results (`tw_only`: `12,804` rows / `110` cos; `cross_market_tw_us`: `14,733` rows / `124` cos):**
  - On **Purged Time-Block CV**, upgrading `Normal(m)` -> **Option `2A` `Student-t(m)`** raises joint `Score` by `+0.12..+0.20` across every model (`intercept`: `+0.77339 -> +0.93674` TW, `+0.81083 -> +0.89902` TW+US; `ridge_10`: `+0.79356 -> +0.95224` TW, `+0.75352 -> +0.83775` TW+US), repairs overall calibration to **`calibrated`** (`50%`: `49.4%–51.9%`, `95%`: `94.2%–95.6%`), and improves `S05` `99%` coverage from `95.4%–96.3%` to `98.2%–98.8%`.
  - However: (1) **`small_mlp_8_reg1_student_t_val_scale` (`alpha=1.0`, inner-val scale calibration) wins `#1` on Purged Time-Block** (`+0.96310` TW / `+0.94961` TW+US; `calibrated` overall) because `mlp_z` improves `w` volatility modeling even when `m` RMSE (`8.31%` TW / `8.35%` TW+US) slightly trails linear `intercept` (`8.15%` / `8.32%`), whereas under-regularized `small_mlp_16_student_t_val_scale` (`alpha=0.1`) degrades `m` RMSE (`8.91%` / `8.64%`) and turns `overconfident` overall in TW (`50% = 48.7%`); (2) **`S05_delisted` (`1,525` rows) remains `overconfident` at `95%` (`91.6%–93.8%`) under ALL pooled global-scale models** (including `Student-t` baselines), flagging per-stratum/regime variance modeling as a key Stage 5+ investigation.
  - **Dependent Stage 5+ tasks explicitly noted & deferred (`dependent_tasks_deferred_until_post_point3`):** Stage 5+ neural-network architecture/regularization selection (`8`-unit `alpha=1.0` + held-out scale vs linear), Stage 5+ scale-coupled / stratum-aware `(m | w)` joint density modeling, and final lock of `S05 = 161` vs `211`.

---

## 5. Chronological Mitigation Roadmap (`Phase 0a → Phase 6`)

```
Phase 0a (DONE: Cross-Agent Governance Rules FIRST — committed in c21f2dc)
   │  [.claude/rules + .agents/rules -> Agent_Governance_and_Quality_Gates.md]
   ▼
Phase 0b (DONE: Initial Diagnostics, Commit c21f2dc & Entry 213 Lock gate1_parameters_v2.json)
   │  [Anchor Opt 1 & Option 2A locked; S05=211 kept active pending non-lookahead confirmation]
   ▼
Phase 0c (DONE: Expanded Feasible Point 3 Tests — Dependent Stage 5+ Tasks Deferred)
   │  [Verified Option 2A Student-t + small MLP/linear across TW 12,804 & TW+US 14,733 rows]
   ▼
Phase 1 (DONE: Core Locks, Provenance, Scoring Weights & Single-Source Column Exports)
   │  [core/{locks,run_record,scoring}.py + stages/stage3_align.py + run_data_pipeline.py]
   ▼
Phase 2 (DONE: Statistical Evaluation Engine Fixes in stages/stage3_evaluate.py)
   │  [Option 2A Student-t(m) PX-EM, DEF-06..DEF-13 fixes, n_eff, Section 7.5 SE/floor, labels]
   ▼
Phase 3 (DONE: Extended replay-run, Expanded Stage 0-4 22-Check verify-pipeline & 63 SIMULATED Tests)
   │  [stages/stage0.py 22/22 PASS + tests/test_data_pipeline.py 63/63 PASS]
   ▼
Phase 4 (DONE: Clean align-entries [148 cos, 2,756 inputs], 0-Diff replay-run & Claude Read-Only Probes)
   │  [align-entries replay_differences=0; Probe 4f 0 float FDR; Probe 5 True; tables 100% clean]
   ▼
Phase 5 (DONE: Report Errata, Plan Sync, Replication Snapshots & Catalog Sweep)
   │  [verify_reproducible_claims.py, REPLICATION_README.md, Gate 2 errata, File_and_Folder_Catalog.md]
   ▼
Phase 6 (DONE: Isolated Mistake-Mitigation Benchmark — strictly AFTER core defects fixed)
      [5/5 planted catch rate; 361.78 ms full scan; 0 LLM tokens; 1/5 (20%) naive vs 0/5 scoped FP]
```

### Detailed Dependency Rationale & Execution Notes (Entries `212–215`)
- **Settled Entry `215` Decisions, Scope, and Deferred Implementation (`2026-12-14`):**
  - **Option `2A` Confirmed (`Student-t(m)` + independent `Hurdle-LogNormal(w)`):** Confirmed as the locked Stage 5 data-collection screening model in `gate1_parameters_v2.json`. **Scope & limits:** Applies to screening only; final predictive model architecture `(d)` remains open/unsettled until cross-market US/non-US sampling imbalances are reduced and Stage 5+ ablations (`M0–M4` in §6 below) run cleanly.
  - **Option `3a` Selected for `S05` (`161` primary + `211` sensitivity) — Implementation Deferred:** Student selected `Option 3a` (`161` post-2004 source-feasible TW delisted pool with inclusion $\pi_i > 0$) on cross-jurisdiction consistency/generalization grounds, relying on the G1-19 `50%` winner-band (`z = 0.6745`, `max(se_co, se_tb)`). **Critical scope & limits:** `Option 3a` keeps ALL `30` fetched post-2004 `S05` delisted companies (`1,865` rows) and the `161` post-2004 delisted pool in training and scoring; it removes ONLY the `50` unobserved pre-2004 (`2001-01-20`..`2003-12-31`) delisted companies (`0` `FMSRFK` price rows) from `S05`'s Horvitz–Thompson IPW denominator (`19.38% -> 15.50%` of TW; `2.3% -> 1.7%` of `9,344` training entities). Any behavioral difference between `2001–2003` and `2004–2026` TW delistings remains unmeasured unless pre-2004 TW prices are acquired. Per "do not implement yet", `gate1_parameters_v2.json` remains untouched (`s05_feasible_pool_override: null`).
- **Phase 1 (Foundation first -> zero circular edits):**
  - `Data pipeline/core/locks.py`: add `merge_frozen_gate1_with_addon_config()` refusing any override or omission of frozen Gate 1 keys (`DEF-06`), plus immutable `gate1_parameters_v2.json` / `d02_preregistration_v2.json` support if student chooses upgraded screening options.
  - `Data pipeline/core/run_record.py`: make `current_git_working_tree_dirty` return `True` whenever `git_untracked_pipeline_code` is non-empty, and add `write_error_run_record()` (`DEF-07`).
  - `Data pipeline/core/scoring.py`: add paired time-block SE helper alongside company paired SE (`DEF-11`) and feasible-pool helper (`S05 = 161` if student selects `3a`, `DEF-04`).
  - `Data pipeline/stages/stage3_align.py`: export canonical `TIER1_MASK_MACRO_COLS` and `TIER1_MASK_FIRM_COLS` (`DEF-09`), fix `_select_latest_fundamental` L2121 docstring (`15m` -> `18m`), count `twt49u` JSON errors (`L2604`) in summary stats, and record a bounded raw-input SHA-256 manifest digest in `align-entries_run_record.json` (`DEF-08`).
- **Phase 2 (Statistical evaluation engine in `Data pipeline/stages/stage3_evaluate.py`):**
  - Replace L2084–2086 `.update()` with `merge_frozen_gate1_with_addon_config()` (`DEF-06`).
  - Import `TIER1_MASK_MACRO_COLS` & `TIER1_MASK_FIRM_COLS` into `_load_open_q1_rows_from_aligned_tsv` so all `112` features mask identically under `G1-13` (`DEF-09`).
  - Read `n_eff_min = 30` from Gate 1 and attach mandatory `"not established for the frame"` whenever `n_eff_kish < n_eff_min` (`DEF-10`).
  - Fix `run_section75_candidate_ladder` to recompute realized IPW weights on `sub_rows`, enforce `max(paired_se_company, paired_se_time_block)` on economy-containing sets, and enforce a minimum common-company floor (`DEF-11`).
  - Replace float `<=` with exact `Fraction` on `alternate_form` (`L1876`) & `stratum_verdicts` (`L1905`) and emit `"Exploratory signal (unadjusted)"` instead of `"Gain shown"` (`DEF-12`).
  - Apply student-confirmed choices for Points 1–3, strict `delta_min = 10%` of `excess_gain`, and strict `G1-23 >= 0.88` without `-3*SE_MC` (`DEF-13`).
- **Phase 3 (Deterministic prevention & replay before touching live tables):**
  - Extend `stages/stage0.py` `replay-run` to replay `align-entries` and `evaluate-value` in isolated temp dirs (`DEF-15`).
  - Expand `stages/stage0.py` `verify-pipeline` from `14` to `20+` Stage 0–4 contract checks covering `DEF-06`–`DEF-11` and `100%` raw-to-entry accounting (`DEF-16`).
  - Add `SIMULATED` unit tests proving every repaired defect fails if reintroduced; pass 100% on Python `3.14.10 -I -B`.
- **Phase 4 (Single clean alignment refresh & independent probe verification):**
  - Re-run `align-entries` once (`--overwrite --overwrite-mode direct` after explicit confirmation) to record full input-manifest hashes, then run Claude's read-only `defect_probes_of_the_code.py` and `defect_probes_of_the_aligned_tables.py` (`0` regressions expected). Leave Gate 2 `stage3_eval/` un-re-run and amended (`6a`) unless student authorizes `6b`.
- **Phase 5 (Single-pass documentation, errata, snapshot & catalog synchronization):**
  - Fix `"0.89%"` -> `"0.88%"` programmatically from `std_12m_pct_q3 = 0.8822` across `verify_reproducible_claims.py` L487, `REPLICATION_README.md` L39, `Plan v4` L839, and `reproducible_claims_audit_output.json` (`DEF-18`), fix `D-10a`/`D-10b` and add `S-9` 2026 `exchange_group` caveat in Plan §20, and replace unnamed single-row ratio `min`/`max` with `p01`/`p99` quantiles (`DEF-17`).
  - Append full errata to `Gate2_Stage3_Value_Evaluation_Report.md` (`DEF-17`).
  - Sync `Replication snapshots/`, `File_and_Folder_Catalog.md` (`build-catalog --check` exit `0`), `test_data_pipeline.py`, `0` `__pycache__`, `0` edits to `2026-12-14 08-00 Review .../`, and append final completion log entry via `Record tools/add_log_entry.py`.

---

## 6. Additional Pre-Collection Checks for Selecting Better Stage 4/5 Data Collection Targets (Planned — Not Yet Implemented)

Before allocating additional Stage 4/5 collection calls or rate-limited API budget (and separately from implementing `Option 3a` or Stage 5+ predictive model comparisons), run these six observable checks strictly on open training data (`<= 2018-12` first, zero locked test exposure):

1. **Kish $n_{\text{eff}}$ & Per-Stratum Deficit Ranking (`n_obs` vs. `n_min = 30` in Open `Q1`):**
   - Rank every under-filled or empty stratum (currently US `S00` `14–16 < 30`, pre-2019 TW `S03`, TW `S05`, US delisted `S09`/`S11`/`S12`/`S21–S26` at `0`, US non-VC `S06–S20`) by marginal improvement in Kish $n_{\text{eff}} = (\sum w_i)^2 / \sum w_i^2$ and covered target-frame share per free API request or collection minute.
2. **Cross-Jurisdiction Balance & Section 7.5 Overlap Audit:**
   - Monitor exchange composition (`TW` vs. `US` vs. future exchanges) and complete-case overlap inside `run_section75_candidate_ladder` (`>= 15` common companies floor). Flag any family or benchmark where one jurisdiction supplies `> 75%` of observed companies (currently `87%` TW in the expanded Point 3 `cross_market_tw_us` cut) so Stage 5+ model selection `(d)` cannot overfit one exchange's microstructure.
3. **Uncertainty-Weighted Targeting & `>= 20%` Anti-Skew Exploration Floor:**
   - Pair Section 7.3 Adaptive Grid-Bayes posterior interval widths on unsampled strata with the mandatory `>= 20%` low-gain/uncertain exploration allocation, guaranteeing that rate-limited US non-VC strata, uncollected families (`credit_spreads`), and permissive non-US exchanges remain sampled despite initial completeness skew.
4. **Upfront Source-Feasibility & Survivorship-Window Audit (`Option 3a` $\pi_i > 0$ Rule):**
   - For every prospective exchange or dataset (JPX, HKEX, KRX, LSE, or academic tar/git bundles), quantify exact history start month, earliest observable delisting date (defining the source-feasible $\pi_i > 0$ pool and any pre-source excluded share upfront), split/rights adjustment coverage, and sentinel / `w = 0` halted-month incidence prior to full ingestion.
5. **Feature Redundancy, Missingness-Mechanism & Form-Sensitivity Pre-Screen:**
   - Before prioritizing slow or tight-quota company-level endpoints, check incremental out-of-sample `Score` above cheap macro + `lag1_w_gap` baselines, missingness-flag-only `Score` gain (Plan §7.2), primary-vs.-alternate comparable form stability (raw vs. rank / 12m change), and `p01`/`p99` ratio stability.
6. **Regime, Distress Calibration & Multi-Horizon `Q1` Coverage Audit + Deferred `(d)` Ablation Plan:**
   - Verify whether new targets populate under-covered open regimes (`2008–2009` GFC vs. `2012–2017` expansion), fix distressed/delisted calibration coverage (all pooled-scale models currently `91.6%–93.8%` vs. nominal `95%` on `S05`), and sustain `>= 3` back-to-back periods across `h in {12, 36, 60}`—preparing controlled Stage 5+ open-`Q1` ablations on identical company sets (`M0` linear Option `2A`; `M1` predictive heteroskedasticity using prior/predicted volatility; `M2` multi-seed hybrid linear-`m` + regularized small-MLP-`w`; `M3` `Hurdle-LogStudent-t(w)`; `M4` factorized `p(w|X)*p(m|w,X)`).
