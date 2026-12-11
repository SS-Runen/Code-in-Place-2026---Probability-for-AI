# Independent Review, Replication, and Validation of Claude Fable 5.2's 2026-12-11 Audit (Gemini 4 Neon)

Written by **Gemini 4 Neon in Antigravity** on **2026-12-11** at the student's order to read, replicate, numerically validate, deliver verdicts on, and act upon the audit reports produced by **Claude Fable 5.2** in `2026-12-11 13-39 Check of the accepted plan against the audit and survey of Stage 3 (reports of the AI)/` after commit `55726737277a105aa7404f9fc96c617584115903`.

This folder is strictly separate from the other model's folder so authorship, independent computations, verdicts, and applied fixes remain unambiguous. It stands at the repository root (outside `Final Project/AI-designed Investment Models/`) so the pipeline's exact-bijection catalog check (`build-catalog --check`) stays untouched and clean.

## Integrity & Non-Contamination Guarantees

- Zero files in `Secrets/` were read, listed, indexed, or committed.
- Zero individual security prices were printed or stored in any file in this folder.
- Zero locked test-side company values were accessed (only aggregate bookkeeping counts verified against `entity_master_v1.tsv`).
- Frozen immutable files (`entity_master_v1.tsv`, `calendar_master_v1.tsv`, `split_manifest_v1.json`, `opening_ledger.tsv`, `gate1_parameters_v1.json`) and preserved historical check `plan_check_2a_precision_of_the_noise_floor.py` were NEVER modified or overwritten.
- Approved baseline plan text (`Data collection plan, fourth version, proposed 2026-12-10.md`, SHA-256 `b014716a...e60692`) was NOT silently edited because modifying the approved plan or issuing `gate1_parameters_v2.json` is explicitly a Student Decision (`ASK_CLARIFICATION`).
- All simulated outputs are explicitly labelled `SIMULATED`.

## Contents & Lifecycle Classification (Reusable vs. One-Time-Use)

| File | Purpose | Lifecycle Classification |
| :- | :- | :- |
| `README.md` | This overview, integrity guarantees, file map, and reproduction commands. | **Active reference** (kept until student resolves the 9 `ASK_CLARIFICATION` items; archived in archival commit). |
| `2_Structured_Verdict_and_Action_Register.tsv` | Machine-readable 53-row register covering every finding in Reports 1, 2, and 3, all 16 distinct contradictions, all 6 implementation needs, and all 9 student decisions, with independent check evidence, verdict, rationale, knock-on effects, and affected files. | **Active reference** (kept on disk so follow-up revisions on student answers can be applied with full context; archived in archival commit). |
| `2_Detailed_Verdicts_Rationale_and_Knock_On_Effects.md` | Human-readable structured dossier grouping all verdicts (`ACCEPT_AND_FIX_NOW`, `ACCEPT_FUTURE_STAGE_REQUIREMENT`, `ACCEPT_PARTIAL_WITH_CAVEAT`, `ACCEPT_DOCUMENT_ONLY`, `ASK_CLARIFICATION`, `REJECT_LITERAL_OVERSTATEMENT`) with full justification, evidence, and knock-on analysis. | **Active reference** (kept on disk for student review and decision-making; archived in archival commit). |
| `1_Replication_and_Verification_Ledger.md` | Verbatim replication record of all 8 test suites (`131/131`), 5 `plan_check` replays, independent lower-order-statistic second derivation of Section `5.5`, on-disk `S-1`–`S-13` & `S-9` `submissions.zip` audit, primary web verification of `S-10`, and `numbers_by_source.tsv` audit (`285/345` catch). | **One-time-use** (committed first to Git history for grading/replication, then deleted cleanly in the cleanup commit). |
| `replicate_and_validate_audit.py` | Pure-function Python `3.14.10` replication and independent lower-order-statistic second-derivation script for the 2026-12-11 audit pass. | **One-time-use** (committed first to Git history, then deleted cleanly in the cleanup commit; all permanent reusable verification logic lives in `Data pipeline/verify_reproducible_claims.py`, `Data pipeline/core/scoring.py`, and `Data pipeline/tests/test_data_pipeline.py`). |
| `replays/independent_validation_results.json` | Machine-readable JSON output of `replicate_and_validate_audit.py` (zero prices, zero secrets, zero personal paths). | **One-time-use** (committed first to Git history, then deleted cleanly in the cleanup commit). |

## Lifecycle Classification of the Other Model's Folder (`2026-12-11 13-39 Check of the accepted plan...`, `130` files total)

- **Committed first in Archival Commit, then KEPT as Reusable Tools (`14` files = `6` tools + `6` tests + `2` mended `plan_check_2a` files):**
  - `tools/coverage_at_other_designs.py` & `test_coverage_at_other_designs.py` (needed at Gate 2 to verify `G1-23` 40,000-draw coverage on actual Gate-2 strata and real standard errors).
  - `tools/replay_split_and_draws.py` & `test_replay_split_and_draws.py` (independent split/draw verifier reusable across Stages 3, 4, and 6).
  - `tools/check_quotes_on_lines.py` & `test_check_quotes_on_lines.py` (general quote-to-line checker reusable on reports/writeup).
  - `tools/numbers_by_source.py` & `test_numbers_by_source.py` (general number-to-source provenance checker reusable on final writeup).
  - `tools/values_against_printed_numbers.py` & `test_values_against_printed_numbers.py` (general table-vs-prose checker reusable on final writeup).
  - `tools/simulated_caveats_of_the_plan.py` & `test_simulated_caveats_of_the_plan.py` (reusable simulation suite backing Version 4's caveats).
  - `mended plan_check_2a/plan_check_2a_mended.py` & `test_plan_check_2a_mended.py` (mended pure-function copy created per Student Entry 174 without altering preserved `plan_check_2a`).
- **Committed first in Archival Commit (preserved forever in Git history), then DELETED as One-Time-Use in Cleanup Commit (`116` files + empty `monitor/`):**
  - `scratch folder of the session, kept (not deleted)/` (`66` session temp/helper scripts and git dumps; the other model's README explicitly notes nothing in it is a result).
  - `replays/` (`29` one-time 2026-12-11 stdout/stderr capture files).
  - `helper output, not yet checked/` (`14` one-time intermediate helper TSV tables).
  - `numbers of the accepted plan by source.tsv` (`1` one-time 2026-12-11 scan).
  - `tools/side_calculations_of_the_report.py` & `tools/test_side_calculations_of_the_report.py` (`2` files tied to single sentences of Report 3; permanent reusable BH-FDR exact-integer & winner-rule math is now integrated and tested in `Final Project/AI-designed Investment Models/Data pipeline/core/scoring.py`).
  - `1 Compliance of the accepted plan with the second audit.md`, `2 Survey of Stage 3 from files on disk.md`, `3 Claims of the plan that need numeric or deterministic analysis, and their review.md`, `README.md` (`4` one-time 2026-12-11 audit report documents, archived permanently in Git history alongside Entries 171–173 & 178, mirroring the `1046694` -> `9fd4fb9` archival-and-cleanup lifecycle of the 2026-12-10 audit files).
  - `monitor/` (empty unused folder).
