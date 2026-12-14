# Replication and Independent Review Guide (Stages 0–4 Locks & Gate 2 Evaluation)

This folder holds small, non-private, zero-price, zero-secret aggregate snapshots exported directly from local pipeline runs by `Data pipeline/verify_reproducible_claims.py` and `Data pipeline/core/calibration_diagnostics.py` so any reviewer can inspect, replicate, corroborate, or reject every empirical claim made across Stages 0, 1, 2, Gate 1 (`gate1_parameters_v1.json` & immutable upgrade `gate1_parameters_v2.json` covering `G1-07`, `G1-19`, `G1-21`, Option 2A Student-t(m), and Anchor Option 1), `lock-splits`, `draw-samples`, `fetch-batch-1`, `align-entries`, Gate 2 `evaluate-value` (`d02_preregistration_v1.json`), and Stage 4 locked-test sample freezing (`draw-samples --stage stage4`, `gate2_parameters_v1.json`).

---

## 1. Exact Offline Verification Commands (Zero Network, Zero Paid Keys)

Run from the repository root on Linux using the project's canonical isolated bytecode-free Python **`3.14.X`** (`~/Downloads/python_venv/.venv-3.14/bin/python -I -B`, standardized by student decision on 2026-12-14):

1. **Unit & `SIMULATED` calibration tests on SIMULATED / MADE-UP fixtures (`63` tests):**
   ```bash
   ~/Downloads/python_venv/.venv-3.14/bin/python -I -B "Final Project/AI-designed Investment Models/Data pipeline/tests/test_data_pipeline.py"
   ```
2. **Pipeline safety/contract self-checks (`22/22`) and exact file-catalog bijection (`build-catalog --check`):**
   ```bash
   ~/Downloads/python_venv/.venv-3.14/bin/python -I -B "Final Project/AI-designed Investment Models/Data pipeline/run_data_pipeline.py" --segments verify-pipeline,build-catalog --check
   ```
3. **Plan Version 4 numerical check program (pure math / SIMULATED data):**
   ```bash
   ~/Downloads/python_venv/.venv-3.14/bin/python -I -B "Final Project/AI-designed Investment Models/Data collection plan/Checks of the numbers in the plan/plan_check_4_reconciled_checks.py" --segments all
   ```
4. **APA 7th edition citation & reference verification (`0` findings on both files):**
   ```bash
   ~/Downloads/python_venv/.venv-3.14/bin/python -I -B "Final Project/AI-designed Investment Models/Data Downloads/Reference tools/check_reference_list.py" "Final Project/AI-designed Investment Models/Data Sources.md"
   ~/Downloads/python_venv/.venv-3.14/bin/python -I -B "Final Project/AI-designed Investment Models/Data Downloads/Reference tools/check_reference_list.py" "Final Project/AI-designed Investment Models/Data pipeline/Stage2_Research_Register.md"
   ```
5. **Full offline empirical corroboration & byte-for-byte replay against committed snapshot** *(requires local git-ignored `Data Downloads/Pipeline data/raw/` and `processed/` caches populated by Stages 0–3)*:
   ```bash
   ~/Downloads/python_venv/.venv-3.14/bin/python -I -B "Final Project/AI-designed Investment Models/Data pipeline/verify_reproducible_claims.py" --verify-snapshot
   ```

---

## 2. Committed Replication Snapshot Files in This Folder

| File | What It Lets a Reviewer Verify |
| :- | :- |
| `reproducible_claims_audit_output.json` | Complete deterministic JSON output of `verify_reproducible_claims.py` (generated and verified byte-for-byte on Python `3.14.10`) covering all 5 claim groups: Stage 0 registry/probes (`21/22` OK + `bea_dataset_list` missing key), Stage 1 frame (`11,681` issuers, `4,393` excluded US derivatives) & all 4 `G1-07` diversity cuts, Stage 2 `37/37` datasets & `0/12` BLS-vs-DBnomics check, complete `G1-21` 20-currency & 5-US-deflator stability audit (full 16-currency Tier-2 distribution: min `0.38%`, Q1 `0.54%`, median `0.74%`, Q3 `0.88%`, max `2.15%`), Fed H.6 `M1`/`M2` break, BIS `WS_TC` credit breaks, 1,001-CIK SEC XBRL ASC 842 & ASC 606 tag counts, exact 0-diff Gate 1 lock/draw replay, dynamically counted Stage 3/4 fetches (`0` locked test companies, `0` unknown symbols, `24/24` `TWT49U` years OK, `148` usable training companies = `127` TW + `21` US), and Stage 4 `align-entries` aggregate counts (`27,106` monthly entries, `92,790` observed / `108,424` total Tier 2 horizon rows, `16` dropped `2026-12` bars, `282` intra-month split H/L flags, `2,756` hashed input manifest files). |
| `stage4_anchor_story_and_s05_diagnostics.json` | Offline open-`Q1` (`<= 2018-12`, zero test exposure) diagnostic snapshot from `core/calibration_diagnostics.py` verifying Anchor Option 1 (`MI_INDEX` close) superiority `5/5`, `(m, w)` Student-t / scale-coupling & `Hurdle-LogNormal` `2.73x-3.50x` skew robustness benchmarks, `100`-world `SIMULATED` null calibration, `S05 = 211` vs `161` weight sensitivity, and expanded Point 3 Option `2A` linear vs. small-MLP benchmarks across `tw_only` (`12,804` rows / `110` cos) and `cross_market_tw_us` (`14,733` rows / `124` cos). |
| `split_manifest_v1.json` | Exact frozen Gate 1 manifest (`26` strata, `9,344` train, `2,337` locked test, `min_locked_test_in_any_stratum = 33`, `min_train_in_any_stratum = 130`, master seed `20261211`, and SHA-256 hashes of `entity_catalog_unsplit.tsv`, `entity_master_v1.tsv`, `calendar_master_v1.tsv`, and `gate1_parameters_v1.json`). |
| `opening_ledger.tsv` | Immutable lock & pre-registration ledger recording Gate 1 (`LOCK_CREATED_GATE1`, Entries `161, 163`), D-02 pre-registration (`PREREGISTRATION_LOCKED_D02_V1`, Entries `191, 195`), and Stage 4 locked-test sample freeze (`TEST_SAMPLE_FROZEN_STAGE4_V1`, Entries `197, 203`). |
| `stage0_endpoint_probe_report.tsv` | Schema-only Stage 0 endpoint probe table (`22` probes: HTTP statuses, byte counts, row counts, date spans, field names; zero individual prices). |
| `stage1_survivorship_gauge.tsv` | Annual `1993`–`2026` SEC filer count vs. Alpha Vantage US stock coverage gauge. |
| `stage1_frame_census_report.json` | Aggregate Stage 1 frame totals, availability skew, balance SMDs, and collapsed strata scenarios (zero individual company tickers or prices). |
| `stage2_measure_census.tsv` | Complete `37`-dataset Stage 2 macro & TWSE fundamental census with spans, 9-field unit validation flags, and closeness ranks. |
| `run_records_digest.json` | Consolidated snapshot of completed Stage 0–4 run records (`test-endpoints` through Gate 2 `evaluate-value`, `stage4_draw_samples`, Stage 4 Option A `scale-up-fetch`, and refreshed Stage 4 `align-entries`) from git-ignored `processed/run_records/` plus explicit documentation of the initial `lock-splits` run-record bug (fixed in `833ef06`) and verified 0-diff replay hashes. |

---

## 3. What Remains Git-Ignored by Design (Security, Legal ToS, and Size)

- **`Secrets/`:** Never committed, listed, or indexed.
- **`Data Downloads/Pipeline data/raw/` (~3+ GiB) and `processed/` (~37 MiB):** Git-ignored per `.gitignore` and Version 4 Sections 12 & 13.1 to keep `keep-private` Alpha Vantage price/listing files strictly local and avoid committing gigabyte SEC bulk archives (`submissions.zip`, `companyfacts.zip`). Every downloaded file's URL (with keys redacted), HTTP status, byte count, and SHA-256 hash stands in tracked `Data Downloads/Pipeline data/Download index.tsv`, and every processed table's row count and SHA-256 hash stands in tracked `Data Downloads/Pipeline data/Dataset index.tsv`.
- **Re-acquiring local caches from scratch (if replicating on a fresh machine):** Provide `Secrets/SEC_User_Agent` and a free `Secrets/Alpha_Vantage_API_Key`, then run `run_data_pipeline.py` through `test-endpoints`, `census-frame`, `census-measures`, `lock-splits --config gate1_parameters_v1.json`, `draw-samples --config gate1_parameters_v1.json`, and `fetch-batch-1 --config gate1_parameters_v1.json`. (Because live SEC/AV/TWSE listings evolve daily, an identical byte-for-byte replay of the `2026-12-11` split requires the `2026-12-11` `entity_catalog_unsplit.tsv` whose SHA-256 is recorded in `split_manifest_v1.json`.)
