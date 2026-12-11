# Replication and Independent Verification Ledger (2026-12-11)

**Author:** Gemini 4 Neon in Antigravity  
**Subject Reviewed:** Claude Fable 5.2's audit package in `2026-12-11 13-39 Check of the accepted plan against the audit and survey of Stage 3 (reports of the AI)/` (Entries 167–174, 177–178) and baseline commit `55726737277a105aa7404f9fc96c617584115903`.  
**Runtimes Used:** System `/usr/bin/python3 -I -B` (`3.10.12`, pure stdlib inside sandbox) and project `~/Downloads/python_venv/.venv-3.14/bin/python -I -B` (`3.14.10`, `numpy 2.5.4`, `scipy 1.18.1` for scientific/check-program verification only). All simulated outputs are labelled `SIMULATED`.

---

## 1. Test Suites of the Other Model's Tools & Mended `plan_check_2a`

Executed under Python `3.14.10 -I -B` with `PLAN_CHECK_4` and `PLAN_CHECK_2A_REFERENCE` explicitly exported:

| Test File | Result | Tests Run | Notes |
| :- | :-: | :-: | :- |
| `tools/test_check_quotes_on_lines.py` | PASS (`rc=0`) | `8` | Also passed under Python `3.10.12` |
| `tools/test_numbers_by_source.py` | PASS (`rc=0`) | `17` | Also passed under Python `3.10.12` |
| `tools/test_replay_split_and_draws.py` | PASS (`rc=0`) | `9` | Also passed under Python `3.10.12` |
| `tools/test_coverage_at_other_designs.py` | PASS (`rc=0`) | `4` | Includes live `PLAN_CHECK_4` check |
| `tools/test_values_against_printed_numbers.py` | PASS (`rc=0`) | `7` | Also passed under Python `3.10.12` |
| `tools/test_simulated_caveats_of_the_plan.py` | PASS (`rc=0`) | `23` | Includes all `14` `worlds-of-part-c` tests |
| `tools/test_side_calculations_of_the_report.py` | PASS (`rc=0`) | `41` | Includes all `15` `floor-precision-brackets` & `8` `paired-numbers` tests |
| `mended plan_check_2a/test_plan_check_2a_mended.py` | PASS (`rc=0`) | `22` | Includes slow byte-for-byte `PLAN_CHECK_2A_REFERENCE` check (`20.4s`) |
| **Total** | **ALL PASS** | **`131 / 131`** | **Matches README & Entry 178 (`109 + 22 = 131`) exactly** |

---

## 2. Byte-for-Byte Replays of the Five Saved Plan Check Programs & Mended `plan_check_2a`

Verified via `replicate_and_validate_audit.py` (`replays/independent_validation_results.json`):

| Program | Exit Code | Byte-Identical to Saved Output? | SHA-256 of Replayed Stdout |
| :- | :-: | :-: | :- |
| `plan_check_1_formulas_and_skew_adjustments.py` | `0` | **YES** | `40c554d7277532b8f2ba49826410fdae863d4b5896d1db8739a0530803b79688` |
| `plan_check_2a_precision_of_the_noise_floor.py` (unchanged raw) | `1` | Part A prefix matches; stops on line 18 `10%:` | *(stops on line 18 `ValueError`)* |
| `plan_check_2a` (1-char stream patch `10%:` -> `10%%:`) | `0` | **YES** (equals saved stream replay) | `db04a32222cac12b346adb63ff70b458f4a0f65f5c8039c294688b0e9fc95918` |
| `mended plan_check_2a/plan_check_2a_mended.py` | `0` | **YES** (byte-identical to stream-fixed original) | `db04a32222cac12b346adb63ff70b458f4a0f65f5c8039c294688b0e9fc95918` |
| `plan_check_2b_placebo_and_verdict_rules.py` | `0` | **YES** | `dd6362ccb0547a7bdebfc5d95007b24a99cf73c573906e694e9f227ebc6d90c7` |
| `plan_check_3_formulas_recomputed.py` | `0` | **YES** | `f94901822c66848973737dc4503893c2848ae67e3058d90e31660d31155efe92` |
| `plan_check_4_reconciled_checks.py` | `0` | **YES** | `741b50490678ca65b8530b5de62d6531cc1dd111a0dbf8ffe1c32089afd5234c` |

---

## 3. Independent Mathematical Second Derivation of Section 5.5 (`floor_exceedance_for_normal_gains`)

Report 3 Section 9 explicitly flagged that the other model's numerical integral in `side_calculations_of_the_report.py` (`probability_share_above_floor_at_most`, conditioning on the **upper** order statistic $X_{(k+1)}$) had **no blind second derivation**.

We constructed a completely independent derivation (`independent_lower_order_stat_cdf` in `replicate_and_validate_audit.py`) conditioning instead on the **lower** order statistic $U_{(k)} = \Phi(X_{(k)}) \sim \text{Beta}(k, N - k + 1)$:

$$P(S \le s) = P\!\left(U_{(k)} \ge 1 - s\right) + \int_{0}^{1 - s} f_{\text{Beta}(k,\, N - k + 1)}(u) \left(\frac{\Phi\!\left(-\frac{c - (1 - g)\Phi^{-1}(u)}{g}\right)}{1 - u}\right)^{N - k} du, \quad c = -\Phi^{-1}(s).$$

We also cross-checked against an independent `100,000`-draw `SIMULATED` Monte Carlo batch (`seed = 20261212 + N`):

| Copies `N` | Quantity | Other Model Integral ($X_{(k+1)}$) | Our Independent Integral ($X_{(k)}$) | Max Abs Diff | Independent `100k` MC (`SIMULATED`) |
| :-: | :- | :-: | :-: | :-: | :-: |
| `200` | Mean | `0.05445930850554` | `0.05445930850553` | **`2.44e-14`** | `0.054486` |
| `200` | `2.5th` pct | `0.02763399139366` | `0.02763399139366` | *(included above)* | `0.027714` |
| `200` | `97.5th` pct | `0.08959655583996` | `0.08959655583994` | *(included above)* | `0.089781` |
| `1,000` | Mean | `0.05089834857554` | `0.05089834857559` | **`1.05e-13`** | `0.050895` |
| `1,000` | `2.5th` pct | `0.03816693108969` | `0.03816693108970` | *(included above)* | `0.038197` |
| `1,000` | `97.5th` pct | `0.06532589643577` | `0.06532589643588` | *(included above)* | `0.065323` |
| `2,200` | Mean | `0.05040874901710` | `0.05040874901719` | **`2.14e-13`** | `0.050419` |
| `2,200` | `2.5th` pct | `0.04166618880939` | `0.04166618880939` | *(included above)* | `0.041663` |
| `2,200` | `97.5th` pct | `0.05992443847126` | `0.05992443847148` | *(included above)* | `0.059908` |

**Result:** Machine-precision agreement (`<= 2.14e-13`) across all `9` quantities, definitively closing the Section 9 gap and confirming Plan line 356's `2.8%`–`9.0%` (`N=200`) and `4.2%`–`6.0%` (`N=2,200`) without simulation.

---

## 4. Verification of Helper Quotation Tables, Blind Derivations, and `numbers of the accepted plan by source.tsv`

1. **Quotation-on-line verification (`check_quotes_on_lines.py`):**
   - `places evidence.tsv`: `115/115` exact (`0` fail).
   - `items evidence.tsv`: `70/70` exact (`0` fail).
   - `claims lines 1..822` (4 tables): `117 + 153 + 140 + 118 = 528/528` exact (`0` fail).
   - `contradictions lines 1..822` (4 tables, both `line_1`/`quote_1` and `line_2`/`quote_2`): `20/20` pairs exact on both sides (`0` fail).
2. **Blind derivations (`values_against_printed_numbers.py`):**
   - Set 1 (`141` rows): `check4_full 123`, `check4_weaker 13`, `check4_none 3`, `plan_full 122`, `plan_weaker 17`, `plan_none 0`; `0` contradicting values.
   - Set 2 (`132` rows): `check4_full 99`, `check4_weaker 6`, `check4_none 3`, `plan_full 62`, `plan_weaker 41`, `plan_none 5`; `0` contradicting values.
3. **Discrepancy Caught in `numbers of the accepted plan by source.tsv`:**
   - Report 3 line 50, README line 62, and Entry 173 state: *"The plan holds 1,351 numbers, 345 of them with at least three significant digits ('strong'); **all 345 lie inside a quotation of the inventory**, so no strong number was missed."*
   - Direct programmatic audit of `numbers of the accepted plan by source.tsv` shows:
     - `total = 1,351`, `strong = 345` (**confirmed**);
     - `not_in_checks = 108` occurrences across `25` distinct values (**confirmed**);
     - **`in_inventory == 'yes'` is `285` of `345`, NOT `345` of `345` (`60` strong numbers have `in_inventory == 'no'`)!**
   - Inspecting all `60` `in_inventory=no` rows reveals `57` year/CFR/SHA tokens (`2019`, `2022`, `2026`, `2010`, `2020`, `2025`, `1993`, `2009`, `249`, `256`) plus **`3` non-year tokens**: `192` (lines 19 and 212, simulation month count) and `1.645` (line 495, `DL(1.645)`). Because `1.645` appears on other quoted lines and `192` is a simulation parameter rather than an unverified formula claim, the *substantive* conclusion that no computed result was missed still holds, while the *literal* `345/345` claim in Report 3 line 50 / README line 62 / Entry 173 is demonstrably overstated against the other model's own TSV.

---

## 5. Verification of Report 2 (`S-1`–`S-13`) and Report 3 (`5.1`–`5.18`)

- **Split & draw replay (`replay_split_and_draws.py`):** `0` diffs across all `11,681` rows (`31` cols), `971` calendar rows, `9,344` nested rows, and `375` Batch-1 rows under BOTH Python `3.10.12` and Python `3.14.10`.
- **Stage 3 on-disk audit (`S-1`–`S-13`):**
  - `S-1` (`lock_splits_run_record.json` absent): **CONFIRMED** (`7` run records on disk; `lock_splits_run_record.json` missing; already transparently noted in `run_records_digest.json`).
  - `S-2` (`draw_samples` and `fetch_batch_1` run records list commit `ff53bed` while working tree had edits committed later in `833ef06`): **CONFIRMED**.
  - `S-3` (`fetch_batch_1_run_record.json` reports `requests_sent=0` from the retain-by-default rerun, overwriting the `165`-request run record): **CONFIRMED**.
  - `S-4` (`"locked_test_companies_touched": 0` hardcoded constant in `stage3_lock_and_fetch.py` line 891): **CONFIRMED** (live disk count is also `0/17`).
  - `S-5` (`20261211` / `master_seed` not recorded in student log entry): **CONFIRMED** (appears in `gate1_parameters_v1.json`, `split_manifest_v1.json`, `opening_ledger.tsv`, and Entry 176, never explicitly typed by student in a log entry).
  - `S-6` (Partial-batch IPW weights): **CONFIRMED EXACTLY** on all `6/26` fetched strata (`3,906/9,344` train companies): `S00` factor `3.7500x` (`8/30`), `S02`–`S05` TW factors `30.0000x` (`2/60` each), `S06` US exploration factor `5.0000x` (`1/5`), relative distortion `30/3.75 = 8.0x`.
  - `S-7` (`21` US exploration strata at `n=5` < `n_min=30`): **CONFIRMED EXACTLY** (`detectable-gain`: `1.1120` normal, `1.3594` exact t; vs. `n=30`: `0.4540` / `0.4649`; `n=60`: `0.3210` / `0.3247`; `n=240`: `0.1605` / `0.1610`).
  - `S-8` (Plan file v4 header still says `proposed` and body lacks Gate 1 changes): **CONFIRMED**, with context that `Data collection plan/README.md` line 7 explicitly designated the approved v4 file as untouched baseline text while `gate1_parameters_v1.json` governs.
  - `S-9` (Historical drift in `model_stratum_id_2018`/`2022`): **QUANTITATIVELY VALIDATED ON REAL `submissions.zip`** (`8,068` SEC-matched entities with domestic/foreign/mixed labels):
    - `<= 2018-12`: `5,302` entities had recent SEC filings; **`81` (`1.53%`)** showed a mismatch or mixed status relative to the 2026 `domestic_vs_foreign_filer` snapshot!
    - `<= 2022-12`: `6,970` entities had recent SEC filings; **`91` (`1.31%`)** showed a mismatch or mixed status relative to 2026!
  - `S-10` (Calendar regime flags — independently web-verified):
    - TWSE `2015-06-01` `±7%`→`±10%` and Fed H.6 May 2020 `M1` Reg D break: **CONFIRMED CORRECT**.
    - TWSE Oct. 2008 (`2008-10-13`..`2008-10-24`, restored `2008-10-27`) halved `3.5%` down-limit: **CONFIRMED** (FSC emergency rule, bounds downward `w_gap` in `2008-10`).
    - ASC 842 (`ASU 2016-02`) effective for PBE fiscal years beginning after `2018-12-15`: **CONFIRMED** (calendar flag `2019-01` is a calendar-year proxy; per-company fiscal-year flag needed in `align-entries`).
    - Fed H.6 `2026-07-28` M2 retirement netting: **CONFIRMED WITH IMPORTANT CONTINUITY NUANCE** — primary Federal Reserve Technical Q&As confirm IRA/Keogh netting moved from component series (`small-denomination time deposits`, `retail MMFs`) to aggregate `M2` **retroactively back to the start of the historical series**, leaving the **aggregate `M2.M` level virtually unaffected and continuous** (unlike May 2020 `M1`). Thus `M2.M` has NO step break at `2026-07`; only M2 sub-component series or cross-vintage comparisons are affected.
  - `S-11` (Python `3.10.12` vs `3.14.10`): **CONFIRMED** (`0` split/draw differences across both runtimes).
  - `S-12` (Alpha Vantage `adjusted close` removes dividends): **CONFIRMED EXACTLY** on all `9` fetched US training companies (`2,140` rows, `156` dividend months, `6` splits with `5/6` close/adj-close jumps, `1/5` split-free company with moving close/adj-close ratio). **BONUS CATCH:** Fetched AV files include partial current month **`2026-12`** (`max_ym=2026-12`), which `align-entries` must filter strictly to `month <= 2026-11` (`WINDOW_END_MONTH`).
  - `S-13` (Zero `high == low` months): **CONFIRMED** (`0/1,428` TW + `0/2,140` US = `0/3,568`).
- **Report 3 numeric areas (`5.1`–`5.18`):**
  - `5.1` (`periods`): **CONFIRMED** (`h=36` gives `2` / `1` periods; `h=60` gives `1` / `0` periods in test windows, below `min_back_to_back_periods=3`; Plan line 33 `2010-11`→`2015-12` = `61` months confirmed).
  - `5.3` (`bh-float-ties`, `bh-harmonic-bound`): **CONFIRMED EXACTLY** (`80/5,340` float tie failures; BY bounds `0.2829` / `0.3381` / `0.5550` at `m=9, 16, 144`).
  - `5.6` (`coverage_at_other_designs`, `40,000` `SIMULATED` draws): **CONFIRMED IDENTICALLY** (`0.9701, 0.8870, 0.8989, 0.9058`, lowest `0.8870 ± 0.0016` vs `0.88` bar).
  - `5.7` (`noise-series`, `3,000` `SIMULATED` draws): **CONFIRMED IDENTICALLY** (`0.691`, 95% CI `[0.687, 0.695]`, time-block `-0.04185`).
  - `5.8` (`new-months`, `2,000` `SIMULATED` reps): **CONFIRMED IDENTICALLY** (`6.87x` / `6.06x`, `n_eff = 1.3` / `1.6`; fixed path `1.02x` / `0.98x`).
  - `5.9` (`winner-rule-simulation` & `winner-rule-company-sets`): **CONFIRMED BOTH DEFECTS IN `core/scoring.py`** (Defect 1: non-identical company sets let worse candidate `B_cheap` hijack `best` and win; Defect 2: exact tie picks last alphabetical `model_id` and omits `n_families`).
  - `5.10` (`(m, w)` target): **CONFIRMED** (`|det J| = 1`, `ln` base in code, `w < 0` normal leakage `-log10(1 - p) = 0.0044, 0.0223, 0.0458` at `p = 1%, 5%, 10%`, marginal additivity holds only under independence).
  - `5.11` (`training-share` & `n_eff`): **CONFIRMED EXACTLY** (`0.797546`..`0.801724`, max relative weight diff `0.5239%`, `3/26` exact multiples; `n_eff` symbol collision confirmed).
  - `5.12` (Very-complete counts): **CONFIRMED EXACTLY** (`145` at `12/12 @ >=90%`, `420` at `>=11/12 @ >=90%`, `3,299` under frozen `G1-07`).
  - `5.14` (`G1-21` deflation benchmark): **CONFIRMED BOTH FINDINGS** (circular `0.0%` constants in `deflation_stability.py`; `16`-currency Tier-2 range `0.38%`–`2.15%`, median `0.74%`, IQR `0.54%`–`0.89%`, unmeasured on `TWD`).
  - `5.18` (`worlds-of-part-c`): **CONFIRMED** (`10`-world spot-check ran cleanly with `rc=0`, code audited line-by-line, `1,000`-world saved table verified; qualitative claims of line 213 hold in `100%` of worlds while specific digits belong to one middle-of-distribution world).
