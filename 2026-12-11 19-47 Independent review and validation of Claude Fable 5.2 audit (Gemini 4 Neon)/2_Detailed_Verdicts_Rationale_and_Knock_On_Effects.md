# Structured Verdicts, Rationale, Evidence, and Knock-On Effects (Review of Claude Fable 5.2's 2026-12-11 Audit)

**Author:** Gemini 4 Neon in Antigravity  
**Companion Machine-Readable Table:** `2_Structured_Verdict_and_Action_Register.tsv`  
**Replication Proof:** `1_Replication_and_Verification_Ledger.md` and `replays/independent_validation_results.json`

---

## Executive Summary of Verdicts

Claude Fable 5.2's three reports (`1 Compliance...`, `2 Survey of Stage 3...`, `3 Claims...`), seven tools (`109` passing tests), and mended `plan_check_2a` (`22` passing tests) are **overwhelmingly sound, reproducible, and high-value**. Every core mathematical calculation, byte-for-byte replay, and on-disk stage count replicated cleanly — including our **independent lower-order-statistic second derivation** of the Section `5.5` numerical integral (agreeing to `2.44e-14`–`2.14e-13`, closing Report 3 Section 9's stated gap).

Across the entire audit, our verdicts separate cleanly into six categories:
1. **`ACCEPT_AND_FIX_NOW` (9 items — applied immediately in `Final Project/AI-designed Investment Models/Data pipeline/` with new unit tests):** Genuine code defects (`core/scoring.py` Defects 1 & 2), partial-batch IPW weight math (`S-6` & `5.11`), exact whole-number BH-FDR step (`5.3` Finding 2), run-record provenance & non-overwriting history (`S-2`, `S-3`, `Place 30`), dynamic locked-test-touch count (`S-4`), and truthful empirical deflation wording/calculation (`5.14` Findings 1 & 2).
2. **`ACCEPT_FUTURE_STAGE_REQUIREMENT` (5 items — locked as mandatory engineering contracts for `align-entries`, `evaluate-value`, and `scale-up-fetch`):** Quantitatively validated `S-9` historical SEC filer drift (`1.31%`–`1.53%`), `S-12` split-only anchor (never AV dividend-adjusted close!) + bonus catch filtering partial `2026-12`, `S-10` verified calendar/accounting nuances (TWSE Oct. 2008 `3.5%` down-limit, per-company ASC 842 FY flag, Fed H.6 `2026-07-28` continuous aggregate `M2.M`), `5.6` real-SE Gate-2 coverage rerun, and `C-X01`/`D-X04`/`D-X05`/`D-X06` contractual disambiguations.
3. **`ACCEPT_DOCUMENT_ONLY` (6 items — recorded accurately with zero code/lock mutation):** `S-1` (already fixed in `833ef06` and documented in `run_records_digest.json`), `S-7` (`n=5` US exploration power `1.11` normal / `1.36` exact `t`), `S-11` (Python `3.10.12` vs `3.14.10` exact parity), `5.1` (`h=36, 60` descriptive-only under `min_back_to_back_periods=3`), `5.5` (non-simulated floor precision verified independently), `5.7`/`5.8` (reproducible caveats), `5.12` (intentional `G1-07` `3,299` pool), and minor baseline-plan wording/arithmetic slips.
4. **`ASK_CLARIFICATION` (9 Student Decisions `D-01` through `D-09` — matching Report 3 Section 11, NEVER decided unilaterally by AI per PAI 2026 rules):** Listed with clear options, rationale, and knock-on effects below.
5. **`REJECT_LITERAL_OVERSTATEMENT` (1 item — caught independently against the other model's own TSV):** Report 3 line 50 / README line 62 / Entry 173 state `"all 345 lie inside a quotation of the inventory"`, whereas `numbers of the accepted plan by source.tsv` itself holds **`285/345` `in_inventory=yes`** and **`60/345` `in_inventory=no`** (`57` year/CFR/SHA tokens + `3` non-year tokens: `192` on lines 19 & 212 and `1.645` on line 495). Substantively no computed claim was missed, so this is a literal precision correction rather than a flaw in the audit's conclusions.

---

## Category 1 — `ACCEPT_AND_FIX_NOW` (Applied Immediately in This Pass)

### 1.1 `core/scoring.py` — Enforce Identical Company Sets (`5.9` Defect 1, HIGH SEVERITY)
- **Rationale & Evidence:** `select_winner_cheapest_within_50pct_bound` previously scored each model on its own `company_means` keys and paired on the intersection. In Claude Fable 5.2's reproduced 2-shared-company fixture, `B_cheap` (`-1.60` on shared `{c, d}` vs. `A_dear` `-0.95`) had four easy unshared companies (`-0.10`), causing `B_cheap` to hijack `strictly_highest` (`-0.60`), reject `A_dear` from the tie band, and win. This directly violates `G1-19`'s identical-company-set rule.
- **Fix Applied:** Both `select_winner_cheapest_within_50pct_bound` and `compute_paired_score_difference_se` (`require_identical_sets=True` default) now validate that every candidate carries the exact identical non-empty set of company IDs (and `>= 2` companies whenever `>= 2` candidates are compared), raising `ValueError` immediately on any mismatch.
- **Knock-On Effects:** Guarantees zero silent apples-to-oranges winner corruption in `evaluate-value` and `score-locked-test`. Existing unit tests pass identically; new regression tests verify immediate `ValueError` on both the 1-shared-company and 2-shared-company cases.

### 1.2 `core/scoring.py` — Fix Exact-Tie Precedence Order (`5.9` Defect 2)
- **Rationale & Evidence:** Line 138 used `max(..., key=(ipw_score, -cost_rank, model_id))`, which broke exact ties by selecting the **last** alphabetical `model_id` (`Z` before `A`) and ignored Plan line 521's `fewest families` step (`highest full-precision Score -> lowest collection cost -> fewest families -> alphabetical name`).
- **Fix Applied:** Added backwards-compatible optional `n_families` (default `0`) on candidate records and switched `best` selection to `min(scored, key=lambda r: (-r["ipw_score"], r["cost_rank"], r["n_families"], r["model_id"]))` and tie-band winner selection to `min(tied, key=lambda r: (r["cost_rank"], r["n_families"], -r["ipw_score"], r["model_id"]))`.
- **Knock-On Effects:** Exact parity with Plan line 521 while keeping all existing callers backwards compatible.

### 1.3 `core/scoring.py` — Dynamic Realized-Sample IPW Weights & Kish $n_{\text{eff}}$ Clarity (`S-6` & `5.11`)
- **Rationale & Evidence:** Verified on disk that using full-batch `stage3_batch1_train_sample.tsv` weights on the 17 fetched training companies under-weights Taiwan `30x`, US `S00` `3.75x`, and US `S06` `5x` (`8.0x` relative distortion), while 20/26 strata have zero fetched firms (`3,906/9,344` train companies covered). Also verified that `N_h / n_h` (whole-frame) vs. `R_h / n_h` (training-side) differ by `<= 0.5239%` across the 26 strata due to half-up rounding, and that `n_eff_min = 30` denotes Kish $n_{\text{eff}} = (\sum w_i)^2 / \sum w_i^2$.
- **Fix Applied:** Added pure function `compute_realized_stratum_ipw_weights(observed_entity_ids, entity_master_rows, *, side="train_company", weight_basis="train")` returning realized `draw_prob_by_company`, `ipw_weight_by_company`, `covered_strata`, `missing_strata`, `covered_train_companies`, `total_train_companies`, `is_partial_frame`, and an explicit scope caveat string whenever `missing_strata` is non-empty. Supports both `weight_basis="train"` (`R_h / n_h`) and `weight_basis="frame"` (`N_h / n_h`).
- **Knock-On Effects:** Eliminates partial-batch weight bias in any interim Stage 3 analysis and provides transparent frame-vs-train weight comparability.

### 1.4 `core/scoring.py` — Exact Whole-Number Benjamini-Hochberg & Benjamini-Yekutieli Step (`5.3` Finding 2 & Finding 3 readiness)
- **Rationale & Evidence:** Confirmed `80/5,340` exact-tie failures in IEEE-754 double precision when `N_total = 10 * m - 1` (e.g., ranks `43, 81, 86` at `m = 144`).
- **Fix Applied:** Added pure function `evaluate_bh_fdr_exact(exceedance_counts, n_placebo_copies, *, fdr_level_text="0.10", dependence_mode="bh")` comparing exact rational `Fraction(b + 1, N + 1) <= Fraction(rank, m) * fdr_frac / divisor` (where `divisor = 1` for `"bh"` and exact harmonic `sum(Fraction(1, j) for j in 1..m)` for `"by"`).
- **Knock-On Effects:** Zero floating-point tie failures (`5,340/5,340` exact passes verified by unit test), and immediately supports whichever dependence choice (`bh`, `by`, or both) the student selects under Decision `D-03`.

### 1.5 `core/run_record.py` — Record Dirty Working Tree, Python Flags, and Immutable Run History (`S-2`, `S-3`, `Place 30`)
- **Rationale & Evidence:** Verified that prior `run_record_v1` omitted `git_working_tree_dirty` and interpreter isolation flags (`-I -B`), and `write_run_record()` overwrote fixed filenames (`fetch_batch_1_run_record.json` lost its 165-request summary when overwritten by the 0-request rerun).
- **Fix Applied:** Added `current_git_working_tree_dirty(repo_root)`, `git_working_tree_dirty`, `python_isolated`, and `python_dont_write_bytecode` to `build_run_record_dict()`, and updated `write_run_record()` to ALWAYS write an immutable archive copy into `<record_dir>/history/<stem>_<utc_timestamp>_<short_sha>.json` (never overwriting prior history records) alongside updating the latest pointer file.
- **Knock-On Effects:** Complete run-by-run provenance across every future Stage 3–6 invocation; `compare_run_records_for_replay()` treats `git_working_tree_dirty` as a non-blocking `env_warning`.

### 1.6 `stages/stage3_lock_and_fetch.py` — Dynamic Fail-Closed Locked-Test Count & Frozen Seed Read (`S-4`, `S-9` warning)
- **Rationale & Evidence:** Line 891 hardcoded `"locked_test_companies_touched": 0`, and line 898 defaulted `seed_text` to `config.get("seed")` instead of frozen `G1-05` `master_seed`.
- **Fix Applied:** Added pure helper `count_locked_test_files_on_disk(tw_fms_dir, av_us_dir, entity_master_rows)` dynamically inspecting every fetched/retained TW and US price file against frozen `entity_master_v1.tsv`; `run_fetch_batch_1` now computes the live count, raises `LockViolationError` if `> 0`, records the computed count in the run summary, reads `master_seed` from frozen `G1-05` config, and documents `S-9`'s measured `1.3%`–`1.5%` historical filer drift on `build_cutoff_safe_model_stratum_id`.
- **Knock-On Effects:** Fail-closed dynamic proof on every fetch run; zero change to frozen lock or draw behavior (`0`-diff replay preserved).

### 1.7 `core/deflation_stability.py` & `G1_19_and_G1_21_Methodology_and_Assumption_Audit.md` — Non-Circular Benchmark Computation & Exact 16-Currency Tier-2 Distribution (`5.14` Findings 1 & 2)
- **Rationale & Evidence:** `deflation_stability.py` lines 539–548 hardcoded literal `0.0` constants for Tier 1 rather than computing the converted series, and `G1_19_and_G1_21_Methodology_and_Assumption_Audit.md` lines 59 & 90 still cited `0.59%–0.83%` across `17` economies instead of the exact recomputed `16`-currency range `0.38%` (`CHF`) to `2.15%` (`INR`), median `0.74%`, IQR `0.54%`–`0.89%` (unmeasured for `TWD`).
- **Fix Applied:** Computed `m2ab_log` directly in `deflation_stability.py` through `compute_log_series_distortion_metrics()` with an explicit non-circular `benchmark_scope` note (`"Measures zero added Real Exchange Rate (RER) drift relative to local BIS CPI; does NOT measure true local inflation basket/substitution error—see 9.12% US CPI-U vs BEA PCE gap."`), corrected lines 59 & 90 of `G1_19_and_G1_21_Methodology_and_Assumption_Audit.md`, added Section 4 summarizing all verified errata & engineering requirements, expanded `verify_reproducible_claims.py` to also check `S-6` realized weights and `S-12` AV dividend/2026-12 aggregates, and refreshed `Replication snapshots/reproducible_claims_audit_output.json` with verified `--verify-snapshot` byte-for-byte match.
- **Knock-On Effects:** Frozen `gate1_parameters_v1.json` remains unconditionally immutable (its Tier-2 string erratum is transparently documented in Section 4 of the Methodology Reference and in `REPLICATION_README.md`).

---

## Category 2 — `ACCEPT_FUTURE_STAGE_REQUIREMENT` (Locked Engineering Contracts for Upcoming Segments)

1. **`S-12` (CRITICAL — `align-entries`):** Reconstruct split-only adjustment factors strictly from `SPLITS` (US) and `TWT49U` (TW) — NEVER use Alpha Vantage `5. adjusted close` as the price anchor (confirmed `156` dividend months across the 9 fetched US firms). Also strictly filter `month <= 2026-11` (`WINDOW_END_MONTH`) to drop Alpha Vantage's partial current month `2026-12` (`BONUS CATCH`). Enforce both with planted-dividend and planted-`2026-12` unit tests.
2. **`S-9` (HIGH — `align-entries`):** Because `81/5,302` (`1.53%`) pre-2018 filers and `91/6,970` (`1.31%`) pre-2022 filers show domestic-vs-foreign form drift in `submissions.zip`, `align-entries` must compute historical `domestic_vs_foreign_filer(c)` from SEC filing dates `<= c` rather than passing the 2026 snapshot column inside `model_stratum_id(c)` to cutoff models.
3. **`S-10` (MEDIUM — `align-entries`):** Without mutating frozen `calendar_master_v1.tsv`, emit supplemental alignment flags: (i) `twse_oct2008_down_limit_3_5pct` for `2008-10` (`2008-10-13`..`2008-10-24` emergency `3.5%` down-limit), (ii) per-company-fiscal-year `asc842_adopted_fy` from actual SEC XBRL `OperatingLease*` tags and FY start dates, and (iii) document that Fed H.6 `2026-07-28` IRA/Keogh netting was retroactively back-calculated so aggregate `M2.M` has NO step break (only M2 sub-components were restated).
4. **`5.6` (REQUIRED PRE-GATE-2 — `evaluate-value`):** Re-run `coverage_at_other_designs.py` (`40,000` draws) on the **actual Gate-2 strata counts and real estimated standard errors** before Gate 2 (`0.8870` preview narrowly passes `0.88` under assumed SEs).
5. **Plan Tensions `C-X01`, `D-X04`, `D-X05`, `D-X06` (`align-entries`, `evaluate-value`, `scale-up-fetch`):** Require explicit `opening_ledger.tsv` check before View 2 passes `allow_closed_post_cutoff=True`; keep Stage 4 test-side integrity checks strictly value-free bookkeeping reads (never invoking the test-side scoring reader); `D-X06` stays moot while Tiingo is excluded/fallback.

---

## Category 3 — `ASK_CLARIFICATION` (9 Student Decisions — Offered With Options, Zero Unilateral Override)

1. **`D-01` (`S-5` — Confirm master seed `20261211`):**
   - *Option A (Recommended):* Confirm `20261211` in the decision log so the student-recorded seed provenance is complete (zero data change).
   - *Option B:* Leave as-is (recorded in frozen `gate1_parameters_v1.json`, `split_manifest_v1.json`, and `opening_ledger.tsv` only).
2. **`D-02` (`5.3` Finding 1 — Timing of freezing `m_primary` and primary test list):**
   - *Option A (Recommended):* Pre-register exact `m_primary` and the exact primary test list right before running `evaluate-value` at Stage 3 / Gate 2 (after verifying which strata/families have valid data, strictly before computing any real Score).
   - *Option B:* Pre-register `m_primary` now (e.g., `14` pooled tests = `9` macro + `5` streamlined fundamental families at primary horizon `h=1`, giving `N_total >= 139`, or `200`→`2,200` two-step).
3. **`D-03` (`5.3` Finding 3 — Multiple-testing dependence assumption):**
   - *Option A:* Keep standard Benjamini-Hochberg at `10%` FDR and explicitly state its positive-dependence (`PRDS`) assumption.
   - *Option B:* Switch to Benjamini-Yekutieli (`0.10 / H_m`, valid under arbitrary dependence; `~5.6x` more placebo copies at `m=144`, lower power).
   - *Option C (Recommended):* Keep BH `10%` as primary decision rule (stating positive-dependence assumption) AND print the exact BY verdict beside it as a sensitivity diagnostic (`core/scoring.py` already implements both!).
4. **`D-04` (`5.9` — Keep or narrow the 50% winner-rule band `z = 0.6745`):**
   - *Option A (Recommended):* Keep `z = 0.6745` (student's delegation rule) knowing the exact lean (`37.2%` chance a model `1 SE` worse wins if cheaper; `9.3%` at `2 SE`), always displaying the strictly-highest-Score diagnostic alongside.
   - *Option B:* Narrow the band (e.g., `z = 0.50` or `z = 0.25`) in a versioned `gate1_parameters_v2.json`.
5. **`D-05` (`5.10` & `S-13` — Density support for `w >= 0`, `w = 0` rule, and log base):**
   - *Option A (Recommended):* Lock natural logarithm (`ln`, matching `core/scoring.py`) for `(m, w)` coordinates, and specify a non-negative support density for `w` (e.g., half-normal / truncated-normal / folded-normal on `[0, inf)`, which naturally has positive density at `w = 0` so no `high == low` month ever gives `-inf` Score!), comparing against unconstrained bivariate normal as a sensitivity check.
   - *Option B:* Use unconstrained bivariate normal on `(m, w)` as baseline and report the exact `P(w < 0)` mass and truncated comparison alongside.
   - *Option C:* Use a strictly positive density (e.g., log-normal on `w > 0`) paired with an explicit zero-inflated hurdle probability `P(w = 0)` for any `high == low` month.
6. **`D-06` (`5.14` Finding 2 — Taiwan `TWD` Tier-2 deflation error `0.38%`–`2.15%` inferred vs. fetching Taiwan monthly CPI):**
   - *Option A (Recommended):* Accept Tier-2 IMF WEO `PCPIPCH` log-linear monthly chain for `TWD` with the transparently corrected 16-currency cross-validation range (`0.38%`–`2.15%`, median `0.74%`, IQR `0.54%`–`0.89%`), since monetary levels are only ~10% of features and within-exchange size ranks are 100% CPI/FX-free.
   - *Option B:* Fetch official monthly Taiwan CPI directly from Taiwan's DGBAS (Directorate-General of Budget, Accounting and Statistics) after Stage 0 terms review so `TWD` moves to Tier 1 with direct monthly CPI.
7. **`D-07` (`5.14` — Fixed `2025` base year & `2019`–`2026` macro inspection relative to `2018-12` cutoff):**
   - *Option A (Recommended):* Keep single constant `2025 USD` unit-of-account anchor across all views (noting explicitly that one constant per currency cancels identically in all ratios, growth rates, within-currency ranks, and `(m, w)` targets, and that `2019`–`2026` macro series were inspected strictly for deflation-method stability with zero stock prices touched), AND compute a `2018`-anchored sensitivity check for pre-COVID monetary levels.
   - *Option B:* Anchor pre-COVID (`<= 2018-12`) monetary levels strictly to `2018` FX/PPP/CPI (`2018 USD`) and `2022`/no-cutoff monetary levels to `2025 USD`.
8. **`D-08` (`Report 1` & `S-8` — Reconciling the Plan v4 file text with Gate 1 changes & errata):**
   - *Option A (Recommended):* Leave approved baseline `Data collection plan, fourth version, proposed 2026-12-10.md` untouched (matching `Data collection plan/README.md` line 7) and rely on immutable `gate1_parameters_v1.json` + `G1_19_and_G1_21_Methodology_and_Assumption_Audit.md` Section 4 as the official Gate 1 Governance Addendum (optionally adding a 1-line status banner at top of v4 only if desired).
   - *Option B:* Edit Plan v4 in place to reflect approval status, Gate 1 decisions, and the 3 arithmetic slips (`A-X02`, `B-X04`, `B-X09`).
   - *Option C:* Write a clean standalone `Data collection plan, fifth version` incorporating all Gate 1 decisions and audit errata.
9. **`D-09` (`5.18` — Plan line 213 simulated-world digits):**
   - *Option A (Recommended if Plan stays baseline under `D-08` Option A):* Keep line 213 untouched in the baseline file and note the 1,000-world 5th–95th percentile ranges (`centre +0.00045..+0.00388`, `floor +0.00330..+0.02287`, ratio `4.6x..133.5x`) in the Methodology Reference errata.
   - *Option B (if Plan is edited under `D-08` Option B/C):* Replace line 213's single-world digits with the 1,000-world 5th–95th percentile ranges.
   - *Option C:* State line 213 qualitatively only (without single-world digits).
