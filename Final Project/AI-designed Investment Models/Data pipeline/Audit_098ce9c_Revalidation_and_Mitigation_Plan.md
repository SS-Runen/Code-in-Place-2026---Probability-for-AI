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
| 1 | TW VWAP vs. US Close anchor asymmetry & lookahead *(File 4 §5 pt 2, Entry 200)* | **CORROBORATED** (`34.06%` var wedge; `2.01x` market corr) | Fixed in data (`97.80%` TW on close); now **verified superior `5/5`** (`Suite 1`) | `DEF-01` (Lock pending Phase 1–5 execution) |
| 2 | 189 skipped rows / 3 lost TW cos / `141` vs `138` *(File 3 Obs 2, File 4 §5 pt 1)* | **CORROBORATED** (`378/378` are `-8000.0`; `A/B` `100%` in `[Low, High]`) | **RESOLVED** in Stage 4 `stage3_align.py` (`148/148` cos aligned) | Historical Gate 2 errata (`DEF-17`) |
| 3 | Missing `"not established for the frame"` label (`n_eff_min = 30`) *(File 4 §9 pt 2)* | **CORROBORATED** (`0` code refs in `stage3_evaluate.py`; `n_eff = 12.97–29.13`) | **OPEN** in `stage3_evaluate.py` & Gate 2 report | `DEF-10`, `DEF-17` |
| 4 | Section 7.5 ladder vs. primary-test discrepancy *(File 4 §9 pt 9)* | **CORROBORATED + ROOT-CAUSED** (company-only SE on economy + fold shift + `8`-co US collapse) | **OPEN** in `stages/stage3_evaluate.py` L1423+ | `DEF-11`, `DEF-17` |
| 5 | `d02_preregistration_v1.json` `.update()` overrides frozen Gate 1 blocks *(File 4 §9 pt 11)* | **CORROBORATED** (`stage3_evaluate.py` L2084–2086) | **OPEN** | `DEF-06` |
| 6 | **New Bug:** Tier 1 mask misses `84` Stage 4 columns *(L2015–2025)* | **NEWLY DISCOVERED DEFECT** | **OPEN** in `stages/stage3_evaluate.py` | `DEF-09` |
| 7 | **New Bug:** Gate 2 report `S04 = 268` vs `251` & `S05` misattribution *(L22–23)* | **NEWLY DISCOVERED DEFECT** | **OPEN** in `Gate2_Stage3_Value_Evaluation_Report.md` | `DEF-17` |
| 8 | D-05 `0.00000` vs `-0.0212` like-for-like hurdle score *(File 3 Obs 6)* | **CORROBORATED** (`-0.02119` vs `-0.05786`/`-0.07411`) | Verified in `Suite 2C`; Hurdle still `2.73x–3.50x` stronger | `DEF-03`, `DEF-14` |
| 9 | Unsaved D-05 6-density & `7/100` null-calibration scripts *(File 3 Obs 5)* | **CORROBORATED** | **RESOLVED** via reusable `core/calibration_diagnostics.py` (`Suites 2C & 2D`) | `DEF-14` (**DONE**) |
| 10 | Unconfirmed `m ~ Normal` & conditional `(m, w)` independence *(File 3 Obs 7)* | **CONTRADICTED ON OPEN DATA** (`Suite 2A` `+0.09183` & `Suite 2B` `+0.26311`) | Documented verbatim below; paused for student `2A/2B/2C` choice | `DEF-02`, `DEF-03` |
| 11 | TW `S05` pre-2004 delisted weight (`211` vs `161`) *(File 3 Obs 1)* | **CORROBORATED** (`50/211 < 2004-01`; `0` US; `0` ranking flips in `Suite 3`) | Paused for student `3a` (`161`) vs `3b` (`211`) frame choice | `DEF-04` |
| 12 | Secondary `alternate_form`/`stratum_verdicts` float `<=`, no multiplicity, `"Gain shown"` | **CORROBORATED** (`stage3_evaluate.py` L1876 & L1905) | **OPEN** | `DEF-12` |
| 13 | `delta_min` `10%` of `excess_gain` vs raw `gain` *(gate1 L114 vs code)* | **CORROBORATED** | **APPROVED** (`0.003136` = `10%` of `excess_gain`); lock schema pending Phase 1 | `DEF-05`, `DEF-13` |
| 14 | `G1-23` coverage floor `0.88 - 3*SE_MC` vs strict `0.88` *(stage3_evaluate L1280)* | **CORROBORATED** | **APPROVED** (strict `>= 0.88`); code update pending Phase 2 | `DEF-05`, `DEF-13` |
| 15 | `git_working_tree_dirty` stays `False` for untracked pipeline `.py` *(File 3 Obs 13)* | **CORROBORATED** (`core/run_record.py` L53 `--untracked-files=no`) | **OPEN** | `DEF-07` |
| 16 | Run records: `align-entries` hashes only `2` inputs; no error records; `replay-run` 2-segment cap | **CORROBORATED** (`stage0.py` L830+) | **OPEN** | `DEF-08`, `DEF-15` |
| 17 | Rounding typo `0.89%` vs exact `0.8822%` -> `0.88%` *(File 3 Obs 10)* | **CORROBORATED** (`verify_reproducible_claims.py` L487, Plan L839, `REPLICATION_README.md` L39) | **OPEN** | `DEF-18` |
| 18 | Minor hygiene (`D-10` double label; `_select_latest_fundamental` `15m` docstring L2121; `twt49u` silent `continue` L2604; `S-9` 2026 `exchange_group` caveat) | **CORROBORATED** | **OPEN** | `DEF-08`, `DEF-18` |
| 19 | Entry `196` & Gate 2 report single-row ratio `min`/`max` (`-50.7657`, `402.0946`, `4.4004`) | **FACTUALLY TRUE** | **APPROVED** (replace with `p01`/`p99` quantiles only in Plan L687 & future reports) | `DEF-05`, `DEF-17` |
| 20 | Old 2026-12-11 audit README/register typo (`53` vs `35`; `R2-S10` 10/12 cols) | **FACTUALLY TRUE** in archive `aa7bfba` | Already removed from working tree in `4605ade` | None (Archival only) |

---

## 3. Root-Cause Attribution to Governing Objects (`G-1`–`G-7`)

| Governance ID | Root Cause in Modifiable Governing Objects | Validated Defects Caused | Status / Fix Target |
| :- | :- | :- | :- |
| **`G-1`** | Cross-agent truthfulness, anti-inline-experiment, calibration, and statistical disclosure gates missing from shared rules | `DEF-01`–`DEF-03`, `DEF-14`, `DEF-17`, `DEF-18` | **DONE in Phase 0a** ([Agent_Governance_and_Quality_Gates.md](../Agent_Governance_and_Quality_Gates.md) + `.claude/rules/` & `.agents/rules/` pointers) |
| **`G-2`** | Underspecified or duplicated JSON lock schemas (`G1-10`, `G1-24`, `G1-23`, `G1-03`, `D-02` vs `Gate 1` override) | `DEF-01`, `DEF-02`, `DEF-04`–`DEF-06`, `DEF-13` | Versioned governance lock + `core/locks.py` non-override merger (Phase 1) |
| **`G-3`** | `verify-pipeline` (`stages/stage0.py`) checks only 14 Stage-0 invariants with zero Stage 3–4 evaluation/mask/weight checks | `DEF-06`, `DEF-09`–`DEF-11`, `DEF-16` | Expand `verify-pipeline` to `20+` invariants + `SIMULATED` tests (Phase 3) |
| **`G-4`** | Duplicated hardcoded column schemas & hand-typed prose statistics | `DEF-09`, `DEF-17`, `DEF-18` | Import canonical `stages/stage3_align.py` tuples; derive all numbers from JSON (Phases 1, 2, 5) |
| **`G-5`** | Anti-one-time-script tension pushed D-05 / null checks to ephemeral CLI one-liners | `DEF-14` | **DONE** via reusable `core/calibration_diagnostics.py` |
| **`G-6`** | Incomplete run-record & replay contracts (`--untracked-files=no`, 2 inputs hashed, no error record, 2-segment `replay-run`) | `DEF-07`, `DEF-08`, `DEF-15` | Fix `core/run_record.py`, `stages/stage3_align.py`, `stages/stage0.py` (Phases 1 & 3) |
| **`G-7`** | Plan v4 §7 & §13.3 ambiguity on unadjusted secondary labels (`"Gain shown"`) & single-row fundamental extremes | `DEF-05`, `DEF-12`, `DEF-17` | Relabel exploratory diagnostics cleanly; update Plan §20.4 / L687 & report errata (Phases 2 & 5) |

---

## 4. Machine-Computed Pre-Phase-1 Empirical Results (`calibration_diagnostics.py`)

Executed deterministically on `16,656` open Stage 4 `Q1 (<= 2018-12)` `Tier 2, h = 1` training rows (`132` companies; `16,145` complete on `lag1_w_gap`; `14,076` matched `TW` anchor rows across `115` companies) plus `100` independent `SIMULATED` null worlds. Zero locked-test rows touched.

### 4.1 Point 1 — Anchor Option 1 (`MI_INDEX` Close vs. `FMSRFK` VWAP): **VERIFIED SUPERIOR (`5/5` Criteria)**
- **TW anchor coverage in `entries_monthly.tsv`:** `22,763 / 23,276 = 97.80%` on `prior_month_split_only_close` (`MI_INDEX`), `2.20%` (`513`) fallback on `prior_month_twse_split_only_vwap`; US is `3,830 / 3,830 = 100.0%` close (`3,830` US + `23,276` TW = `27,106` total aligned monthly entries).
- **Intra-buy-month wedge $\Delta_t = \ln(\text{Close}_t/\text{VWAP}_t)$:** Mean `-0.01065`, SD `0.06453`, 5th–95th pct `[-0.11022, +0.07411]`, **`Var(wedge) / Var(m_VWAP) = 34.06%`** (`SD(m_Close) = 0.08268` vs `SD(m_VWAP) = 0.11058`, `Corr(m_VWAP, wedge) = +0.6696`).
- **Lookahead removal on buy-month predictors (`n = 11,301`–`14,076`):** `kf_home_mkt_rf` correlation drops from `+0.2006` (`VWAP`) to `+0.0998` (`Close`, `2.01x` inflation removed); `lag1_w_gap` drops `3.47x` (`-0.0620` -> `-0.0179`); `earnings_yield` drops `23.39x` (`-0.0275` -> `-0.0012`); `twse_div_yield_pct` drops `4.44x` (`-0.0333` -> `-0.0075`); `bis_real_eer_broad` drops `1.56x` (`-0.0872` -> `-0.0558`). *(Transparently noted: prior-month `lag1_m_direction` CV gain moved only `-0.00034` between anchors because $m_{t-1}$ ends prior to buy-month $t$.)*
- **Baseline Purged Time-Block CV Score & Anchor Invariance:** Empty `intercept` `m` Score rises from **`+0.24626` (`RMSE = 11.07%`) under VWAP** to **`+0.42395` (`RMSE = 8.27%`) under `MI_INDEX` Close** (`+0.17769`), while `w_gap` is exactly anchor-invariant (`max |diff| = 3.89e-16`), keeping `shares_payouts` alternate rank's `w_gap` CV gain (`+0.01994`) identical. **Status: Conditionally accepted by student -> Ready to formally lock in Phase 1.**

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

- **Empirical Contradictions Uncovered (Paused for Student Choice `2A / 2B / 2C`):**
  1. **`m ~ Normal` Contradicted:** Sample excess kurtosis is **`17.46`** (`18.27` cond `lag1_w_gap`). `m_normal` loses **`-0.09183` Score** per entry vs `m_student_t` (`df ≈ 3.26`), over-covers the center (`64.9%` inside `50%`) and under-covers `99%` extreme tails (`2.36x` exceedance). Switching `m` to Student-t restores `calibrated` `50%–99%` intervals (`KS p = 0.169` TB, `0.461` CS).
  2. **`(m, w)` Independence Contradicted:** Although linear `Pearson(e_m, e_z) = -0.0204` is negligible, scale coupling is massive: `Pearson(|e_m|, ln w) = +0.6657` (`Spearman = +0.7199`), `R²(ln e_m² on ln w) = 42.65%` (`36.70%` given `lag1_w_gap`). Under `indep_normal`, high-volatility months (`high_w`) are **`3x` overconfident** (`84.9%` at `95%`), while calm months (`low_w`) are absurdly underconfident (`98.7%` at `50%`). Scale-coupled Student-t (`a1 ≈ 0.688`, `df_cond ≈ 45.2`) captures **`+0.26311` joint Score** (`+0.22337` cond), though note: (a) even exponential scale coupling gives `35%` at `50%` / `98.6%` at `95%` (non-Gaussian bounded/bimodal shape of `m | w`), and (b) while `w`-margin screening (`shares_payouts` rank `w = +0.01304`) is unchanged, `m | w` screening shifts `lag1_w_gap` (`+0.03234 -> +0.01214`) and `inflation` (`-0.00045 -> -0.03293`).
  3. **`D-05` `Hurdle-LogNormal` Confirmed Robust (`Suite 2D` Null Passes):** `hurdle_lognormal` is well-calibrated and `2.73x–3.50x` more skew-robust than `shifted_lognormal_c0001` (`hurdle_log_student_t` offers the same `-0.02119` robustness plus `+0.00717` TB clean Score). `100`-world `SIMULATED` null calibration passes (`fpr05 = 0.030` CI `[0.010, 0.085]`, `fpr10 = 0.110` CI `[0.063, 0.186]`).

### 4.3 Point 3 — `S05 = 161` vs `211` Sensitivity & Intra-Training Small-MLP Diagnostic
- **Strata Audit:** Across all `26` strata, **only `S05_rest` (TW delisted)** has pre-source-start delistings (`50 / 211` `< 2004-01-01` -> **`161` feasible**; `0` US). `S05` open `Q1` rows (`30` cos, `1,865` rows) show clear survivorship severity: mean `m = -0.0068` (`sd = 0.1012`) & mean `w = 0.2052` (`+29%` wider) vs active `S02–S04` (`mean m = -0.0014..+0.0033`, `sd = 0.0665–0.0826`, `mean w = 0.1505–0.1677`).
- **IPW Sensitivity (`161` vs `211`):** Shifting `S05` pool from `211` -> `161` shifts baseline IPW Score `+0.041` (`TW-4`) / `+0.0056` (`all-9`), changes every family gain by **`< 0.0020` (`TW-4`) / `< 0.0005` (`all-9`)**, and causes **`0` model ranking changes** (`ranking_changed_161_vs_211 = False`).
- **Bounded Small ReLU MLP (`16` units) vs. Ridge on `12,804` TW rows (`110` cos):**
  - On **`company_split`** (same `2004–2018` months across firms): `small_mlp_16_val_sigma` (`+0.9116` at `S05=161`) > `small_mlp_16_train_sigma` (`+0.9056`) > `ridge_linear_10` (`+0.8812`) > `intercept_baseline` (`+0.8404`).
  - On **`purged_time_block`** (future unseen time periods): **`ridge_linear_10` wins (`+0.8384` / `+0.7936`) > `intercept_baseline` (`+0.8148`) > `small_mlp_16_train_sigma` (`+0.7949`) > `small_mlp_16_val_sigma` (`+0.7465`)** — both MLPs **underperform even the empty intercept**, and `small_mlp_16_train_sigma` becomes **`overconfident` on `S05` (`89.44%` at `95%`, `2.1x` exceedance; `94.62%` at `99%`, `5.4x` exceedance)**.

---

## 5. Chronological Mitigation Roadmap (`Phase 0a → Phase 5`)

```
Phase 0a (DONE: Cross-Agent Governance Rules FIRST — zero duplication, low token)
   │  [.claude/rules + .agents/rules -> Agent_Governance_and_Quality_Gates.md; untested hooks/skills deferred]
   ▼
Phase 0b (DONE: Empirical Diagnostics — PAUSED FOR STUDENT FINAL LOCKS ON POINTS 2 & 3)
   │  [core/calibration_diagnostics.py verified; Point 1 confirmed 5/5; Point 2 contradicted; Point 3 awaiting 161 vs 211]
   ▼
Phase 1 (GATED: Core Locks, Provenance, Scoring Weights & Single-Source Column Exports)
   │  [core/{locks,run_record,scoring}.py + stages/stage3_align.py — foundation imported by downstream stages]
   ▼
Phase 2 (GATED: Statistical Evaluation Engine Fixes in stages/stage3_evaluate.py)
   │  [Consumes Phase 1 locks, realized weights, all 112 Tier-1 columns, Student-confirmed story, & n_eff/SE/label fixes]
   ▼
Phase 3 (GATED: Extended replay-run, Expanded Stage 0-4 verify-pipeline & SIMULATED Tests)
   │  [stages/stage0.py + tests/test_data_pipeline.py — proves all code defects fail-closed before live data rerun]
   ▼
Phase 4 (GATED: Clean Verification Refresh of align-entries + Independent Read-Only Probe Check)
   │  [Runs align-entries ONCE with input-manifest SHA-256 + Claude read-only probes; Gate 2 amended per 6a]
   ▼
Phase 5 (GATED STRICTLY LAST: Report Errata, Plan Sync, Replication Snapshots & Catalog Sweep)
      [verify_reproducible_claims.py, REPLICATION_README.md, Plan §20, Gate 2 errata, File_and_Folder_Catalog.md in 1 pass]
```

### Detailed Dependency Rationale & Pending Edits (Phases 1–5 Strictly Gated on Student Decisions)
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
