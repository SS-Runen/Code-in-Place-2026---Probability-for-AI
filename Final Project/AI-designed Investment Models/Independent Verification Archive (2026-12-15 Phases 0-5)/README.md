# Independent Verification Archive (2026-12-15–2026-12-16 Phases 0–5)

Sanitized archival snapshot of the Phases 0–5 clean-room verification scripts, deterministic remediation state ledger, and verification results preserved in local Git history prior to one-time artifact cleanup. All user-home paths have been stripped/parameterized (`0` `/home/` paths), zero individual equity prices/tickers/entity IDs are present, and all `86/86` scarce-quota/unique raw backups in `Data Downloads/Pipeline data/processed/backups/PROTECTED_SCARCE_QUOTA_AND_UNIQUE_RAW/` remain untouched.

## Archived Files (`5`)

| File | Description |
| :- | :- |
| `README.md` | Manifest and offline verification notes for the Phases 0–5 remediation verification archive. |
| `independent_phases0_5_verifier.py` | Zero-pipeline-import clean-room verifier checking `18` invariants across `entries_monthly.tsv`, `macro_monthly_panel.tsv`, `sec_fundamentals_train.tsv`, `aligned_tier1_train.tsv`, `aligned_tier2_train.tsv`, SEC/TWSE raw zips, `86/86` protected backups, and `0` `/home/` leaks. |
| `cleanroom_verification_report.json` | Machine-written output of `independent_phases0_5_verifier.py` (`cleanroom_overall_all_checks_clean: true`, `18/18` checks clean, `0` protected backup mismatches). |
| `remediation_loop_state.json` | Deterministic remediation ledger tracking all `53/53` verified items across Phases 0.5–5 (`status: verified_done`). |
| `check_remediation_gate.py` | Portable sanitized remediation gate runner verifying `unittest` (`174/174` with `PAI_REQUIRE_SCIENTIFIC_STACK=1`), `check_reference_list.py`, `check_helper_files.py`, `verify-pipeline`, `build-catalog --check`, `replay-run --strict`, `verify_reproducible_claims.py`, `source_mapping_and_sanity_audit.py --audit-all`, `86/86` protected backups, and `0` `/home/` leaks. |

## Frozen Canonical Baseline Checksums & Verification Summary

- Active gate config: `Data pipeline/gate1_parameters_v3.json` (Option `3a`: `S05 = 161 / 204`).
- `align-entries` `pipeline_code_sha256`: `57c3f20260607bd6329a5995aea8a39496323abb4da4d17f01e5afe654646111` (`3,454` manifest inputs, `0` locked-test rows).
- Reproducible claims snapshot SHA-256: `8a4693606f5eed36b5a7c8b0dd0d14e948f85d16f3c0afc4f4051753c1440e62` (`snapshot_replay_match = yes`).
- Verification counts at archival: `174/174` unit tests OK (`0` skips, `PAI_REQUIRE_SCIENTIFIC_STACK=1`), `29/29` `verify-pipeline` PASS, `0`-diff `replay-run --strict`, `180/180` source-to-measure bijection (`0` unmapped), `18/18` zero-import clean-room checks PASS, Blind Review Gate #2 `6/6` follow-up PASS, `stage3_us_sec_covered_scope = 13 < 15` honestly recorded, `0` `/home/` leaks, and `0` `__pycache__` directories.

## Portable Replay Usage

Activate an external Python `3.14.X` environment with `PAI_REQUIRE_SCIENTIFIC_STACK=1`, then run from the repository root:

```bash
python -I -B "Final Project/AI-designed Investment Models/Independent Verification Archive (2026-12-15 Phases 0-5)/check_remediation_gate.py" --phase 5 --run-tests --run-pipeline-gates
```
