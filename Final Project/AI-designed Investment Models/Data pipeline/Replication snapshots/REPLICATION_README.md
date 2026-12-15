# Replication and Independent Review Guide (Stages 0–4 Locks & Gate 2 Evaluation)

This folder holds small, non-private, zero-price, zero-secret aggregate snapshots exported directly from local pipeline runs by `Data pipeline/verify_reproducible_claims.py`, `Data pipeline/core/calibration_diagnostics.py`, and `Data pipeline/core/precollection_and_ablation_diagnostics.py` so any reviewer can inspect, replicate, corroborate, or reject every empirical claim made across Stages 0–4, Gate 1 (`gate1_parameters_v1.json`, `gate1_parameters_v2.json`, and active confirmed `Option 3a` lock `gate1_parameters_v3.json`), `lock-splits`, `draw-samples`, `fetch-batch-1`, `align-entries`, Gate 2 `evaluate-value` (`d02_preregistration_v1.json`), and Stage 4 locked-test sample freezing (`draw-samples --stage stage4`, `gate2_parameters_v1.json`). Stage 4b data/pipeline mitigations (`DEF-19`–`DEF-24`), Step 6a free TWSE Wave-1 collection (`177` TW cos), completed sealed `TW-Test-A`/`TW-Test-B` free TWSE bookkeeping (`263/263` cos, `4,108` OK files, `0` AV calls), AV UTC-calendar-day quota guard (24h rolling window removed per Entry `235`), Entry `228` Option `A1` adaptive `SPLITS`, synced `21`-stratum `10,626`-schedule 4-quadrant 5-guardrail Day-1 US Pareto targeting, executed `AV-4` Day 1 (`ALT_U_S14`: `23/24` AV HTTP `200` calls, `7` `SPLITS` saved, `+15` US cos -> `213` open cos = `177` TW + `36` US, `Q1_18/Q3_18/Q1_22/Q3_22 n_eff = 54.61/51.30/53.99/47.88`, `stage3_us_sec_covered_scope = 15 >= 15`) + clean `align-entries` / `0`-diff `replay-run`, and pending manual `AV-4` Day 2 (`>= 2026-12-16 00:00:00 UTC` / `08:00:00 +08:00`) execution are tracked in `Data pipeline/Stage4_OptionE1_Mitigation_and_Status_Tracker.md`.

---

## 1. Exact Offline Verification Commands (Zero Network, Zero Paid Keys)

Run from the repository root after activating the project's canonical Python **`3.14.X`** virtual environment in your working directory (`source ~/Downloads/python_venv/.venv-3.14/bin/activate`), standardized by student decision on 2026-12-14, and execute isolated bytecode-free (`python -I -B`):

1. **Unit & `SIMULATED` calibration tests on SIMULATED / MADE-UP fixtures (`96` tests):**
   ```bash
   python -I -B -m unittest discover -s "Final Project/AI-designed Investment Models/Data pipeline/tests" -t "Final Project/AI-designed Investment Models/Data pipeline" -p "test_*.py" -v
   ```
2. **Pipeline safety/contract self-checks (`26/26`) and exact file-catalog bijection (`build-catalog --check`):**
   ```bash
   python -I -B "Final Project/AI-designed Investment Models/Data pipeline/run_data_pipeline.py" --segments verify-pipeline,build-catalog --check
   ```
3. **Plan Version 4 numerical check program (pure math / SIMULATED data):**
   ```bash
   python -I -B "Final Project/AI-designed Investment Models/Data collection plan/Checks of the numbers in the plan/plan_check_4_reconciled_checks.py" --segments all
   ```
4. **APA 7th edition citation & reference verification (`0` findings on both files):**
   ```bash
   python -I -B "Final Project/AI-designed Investment Models/Data Downloads/Reference tools/check_reference_list.py" "Final Project/AI-designed Investment Models/Data Sources.md"
   python -I -B "Final Project/AI-designed Investment Models/Data Downloads/Reference tools/check_reference_list.py" "Final Project/AI-designed Investment Models/Data pipeline/Stage2_Research_Register.md"
   ```
5. **Full offline empirical corroboration & byte-for-byte replay against committed snapshot** *(requires local git-ignored `Data Downloads/Pipeline data/raw/` and `processed/` caches populated by Stages 0–3)*:
   ```bash
   python -I -B "Final Project/AI-designed Investment Models/Data pipeline/verify_reproducible_claims.py" --verify-snapshot
   ```
6. **Source-to-measure contract (`180` mapped measures, `0` unmapped) & 3-way pipeline quality comparison against reconstructed `32226b4` & pre-fix backups** *(zero network calls)*:
   ```bash
   python -I -B "Final Project/AI-designed Investment Models/Data pipeline/core/source_mapping_and_sanity_audit.py" --audit-all --compare-backups baseline_32226b4 2026-12-15_pre_sync_and_fix
   ```

---

## 2. Committed Replication Snapshot Files in This Folder

| File | What It Lets a Reviewer Verify |
| :- | :- |
| `reproducible_claims_audit_output.json` | Complete deterministic JSON output of `verify_reproducible_claims.py` (generated on Python `3.14.10`, `sha256: d70db0862c8e1ca6bccce982e13d8c8c8411d2020db68daef2311ec35aa52c27`) covering all 5 claim groups: Stage 0 registry/probes (`21/22` OK + `bea_dataset_list` missing key), Stage 1 frame (`11,681` issuers, `4,393` excluded US derivatives) & all 4 `G1-07` diversity cuts, Stage 2 `37/37` datasets & `0/12` BLS-vs-DBnomics check, complete `G1-21` 20-currency & 5-US-deflator stability audit (full 17-currency Tier-2 distribution including `EUR`: min `0.38%`, Q1 `0.52%`, median `0.66%`, Q3 `0.88%`, max `2.15%`), Fed H.6 `M1`/`M2` break, BIS `WS_TC` credit breaks, 1,001-CIK SEC XBRL ASC 842 & ASC 606 tag counts, exact 0-diff Gate 1 lock/draw replay, dynamically counted post-`AV-4`-Day-1 Stage 3/4 fetches (`0` locked test companies, `0` unknown symbols, `24/24` `TWT49U` years OK, `213` usable training companies = `177` TW + `36` US; `35,173` raw fetched monthly rows = `27,801` TW + `7,372` US, `30` `eq_hl`), and refreshed post-fix clean `align-entries` aggregate counts (`35,138` monthly entries, `118,529` observed / `140,552` total Tier 2 horizon rows, `30` dropped `2026-12` bars, `350` intra-month split H/L flags, `3,199` hashed input manifest files, `4,317` clean SEC rows with `5,467` non-FY flows rejected and `1,250` TTM rows, `0` macro schema mismatches, `83` masked macro + `33` firm columns). |
| `stage4_anchor_story_and_s05_diagnostics.json` | Offline open-`Q1` (`<= 2018-12`, zero test exposure) diagnostic snapshot from `core/calibration_diagnostics.py` verifying Anchor Option 1 (`MI_INDEX` close) superiority `5/5`, `(m, w)` Student-t / scale-coupling & `Hurdle-LogNormal` `2.73x-3.50x` skew robustness benchmarks, `100`-world `SIMULATED` null calibration, `S05 = 211` vs `161` weight sensitivity, and expanded Point 3 Option `2A` linear vs. small-MLP benchmarks across `tw_only` (`12,804` rows / `110` cos) and `cross_market_tw_us` (`14,733` rows / `124` cos). |
| `stage4_precollection_and_ablation_diagnostics.json` | Offline open-`Q1` (`<= 2018-12`, zero Stage 5 locks, zero test exposure) plus value-free 4-quadrant (`Q1_18`, `Q3_18`, `Q1_22`, `Q3_22`) post-fix (`sha256: 73e8c436ca332490a32286c208975de79e788bf46b0c5dc55953975d118e624a`) Suites A–E diagnostic snapshot from `core/precollection_and_ablation_diagnostics.py` covering `168` `Q1` companies (`20,502` rows = `137` TW + `31` US, `81.55%` TW, `4/4` TW strata `>= 30`; `15/23` families `>= 30` cos), Kish $n_{\text{eff}}$ (`Q1_18` `54.61` [3a, `frame_effective_n = 23.64`] vs `55.88` [3b], `Q3_18` `51.30`, `Q1_22` `53.99`, `Q3_22` `47.88`, `avg4Q = 51.94`, `min4Q = 47.88`, `max_w = 182`), next-step `21`-stratum (`10,626` schedules) `core8_pool_aware` Pareto + DP stopping (`expected_k = 16.08` on `18` / `16.14` on `24`, `max_k_zero_splits = 23`) + Empirical-Bayes $S_h$ sensitivity (`4.8205x` dispersion) + XBRL split-hint confusion audit (`43.75%` recall), Section 7.5 overlap (`stage3_us_sec_covered_scope = 15 >= 15`, `failure_reason = ""`; `165` cos on `stage4_cross_market_macro_overlap`), clean `117`-feature collinearity (`55` pairs `|r| >= 0.90`; `0` `b2m`/`bby` or `tw_fx_deposits` pairs `>= 0.90`) & `0/5` statistically significant missingness signals, controlled `M0–M4` ablations (`M2a_hybrid_lin_m_mlp8_w` causal winner across `TW` [`+1.06505` CS / `+1.03207` TB] and `TW+US` [`+0.98455` CS / `+0.96844` TB, `M4 = +1.06146` TB]), and `0/12` Option `3a` vs `3b` best flips (`1/12` tie-band winner flip on `TW+US h=36`). |
| `pipeline_sanity_and_before_after_audit.json` | Offline deterministic contract & 3-way quality audit (`sha256: d9c79c65d2ca4498d481adc539bbf77e147d018bcf2f0014d470571d6390f9da`) verifying `180/180` measure-to-source bijection (`0` unmapped), `0` safety/mask/lookahead/macro-schema violations, and `0` regressions against both `baseline_32226b4` (`209 IMPROVED, 238 EQUAL, 2 DOC_ARTIFACT`) and `2026-12-15_pre_sync_and_fix` (`71 IMPROVED, 377 EQUAL, 2 DOC_ARTIFACT`). See `../Defect_Audit_and_Verification_Register.md` for full root-cause traceability. |
| `split_manifest_v1.json` | Exact frozen Gate 1 manifest (`26` strata, `9,344` train, `2,337` locked test, `min_locked_test_in_any_stratum = 33`, `min_train_in_any_stratum = 130`, master seed `20261211`, and SHA-256 hashes of `entity_catalog_unsplit.tsv`, `entity_master_v1.tsv`, `calendar_master_v1.tsv`, and `gate1_parameters_v1.json`). |
| `opening_ledger.tsv` | Immutable lock & pre-registration ledger recording Gate 1 (`LOCK_CREATED_GATE1`, Entries `161, 163`), D-02 pre-registration (`PREREGISTRATION_LOCKED_D02_V1`, Entries `191, 195`), Stage 4 locked-test sample freeze (`TEST_SAMPLE_FROZEN_STAGE4_V1`, Entries `197, 203`), Gate 1 v2 (`LOCK_CREATED_GATE1_V2`, Entries `211, 213`), and Option `3a` Gate 1 v3 (`LOCK_CREATED_GATE1_V3`, Entries `215, 217`). |
| `stage0_endpoint_probe_report.tsv` | Schema-only Stage 0 endpoint probe table (`22` probes: HTTP statuses, byte counts, row counts, date spans, field names; zero individual prices). |
| `stage1_survivorship_gauge.tsv` | Annual `1993`–`2026` SEC filer count vs. Alpha Vantage US stock coverage gauge. |
| `stage1_frame_census_report.json` | Aggregate Stage 1 frame totals, availability skew, balance SMDs, and collapsed strata scenarios (zero individual company tickers or prices). |
| `stage2_measure_census.tsv` | Complete `37`-dataset Stage 2 macro & TWSE fundamental census with spans, 9-field unit validation flags, and closeness ranks. |
| `run_records_digest.json` | Consolidated snapshot of all `14` completed Stage 0–4 run records (`test-endpoints` through Gate 2 `evaluate-value`, `stage4_draw_samples`, Stage 4 `scale-up-fetch` refreshed through `AV-4` Day 1 `ALT_U_S14`, completed sealed `scale-up-fetch_locked_test_run_record.json` [`263/263` TW feasible cos = `223/223` `TW-Test-B` + `40/40` `TW-Test-A` extension, `4,108` OK JSONs, `0` errors, `0` AV calls], refreshed post-Day-1 `align-entries` & `0`-diff `replay-run`, `verify-pipeline`, and `build-catalog`) from git-ignored `processed/run_records/` (`0` error records) plus explicit documentation of the initial `lock-splits` run-record bug (fixed in `833ef06`) and verified 0-diff replay hashes. |

---

## 3. What Remains Git-Ignored by Design (Security, Legal ToS, and Size)

- **`Secrets/`:** Never committed, listed, or indexed.
- **`Data Downloads/Pipeline data/raw/` (~3+ GiB, including sealed `stage4_locked_test_prices/` bookkeeping storage) and `processed/` (~160 MiB):** Git-ignored per `.gitignore` and Version 4 Sections 12 & 13.1 to keep `keep-private` Alpha Vantage price/listing files and sealed `locked_test_company` files strictly local and avoid committing gigabyte SEC bulk archives (`submissions.zip`, `companyfacts.zip`). Every downloaded file's URL (with keys redacted), HTTP status, byte count, and SHA-256 hash stands in tracked `Data Downloads/Pipeline data/Download index.tsv`, and every processed table/manifest's row count and SHA-256 hash stands in tracked `Data Downloads/Pipeline data/Dataset index.tsv`.
- **Re-acquiring local caches from scratch (if replicating on a fresh machine):** Provide `Secrets/SEC_User_Agent` and a free `Secrets/Alpha_Vantage_API_Key`, then run `run_data_pipeline.py` through `test-endpoints`, `census-frame`, `census-measures`, `lock-splits --config gate1_parameters_v1.json`, `draw-samples --config gate1_parameters_v1.json`, and `fetch-batch-1 --config gate1_parameters_v1.json`. (Because live SEC/AV/TWSE listings evolve daily, an identical byte-for-byte replay of the `2026-12-11` split requires the `2026-12-11` `entity_catalog_unsplit.tsv` whose SHA-256 is recorded in `split_manifest_v1.json`.)
