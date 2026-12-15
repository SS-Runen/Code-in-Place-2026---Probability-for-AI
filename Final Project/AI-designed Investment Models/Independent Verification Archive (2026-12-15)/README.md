# Independent Verification Archive (2026-12-15)

This folder preserves all standalone independent verification scripts, extracted inline terminal verification checks, Layer 4 blind adversarial subagent audit output, backup-segregation script, JSON result artifacts, and earlier 2026-12-14/15 pre-commit audit baselines/benchmarks into Git history prior to working-tree deletion to save disk space.

## Hygiene & Portability Sanitization Applied
- All hardcoded local home-directory workspace and scratch paths in copied `.py` files were replaced with portable runtime `.git` root discovery (`Path(__file__).resolve().parents`) and `Path(__file__).resolve().parent` output paths.
- All inline terminal verification snippets (`transcript_full.jsonl` lines `L8071`–`L8348`) were extracted into `inline_terminal_verification_checks.py` with their original inspection logic preserved inside named functions.
- The Layer 4 blind adversarial audit report (`9b988c05-ba03-43fe-9b74-36887bb30483`, `L8296`) had its outer `<SYSTEM_MESSAGE>` wrapper and local home-directory prefix stripped.
- Every archived `.py` file passes `ast.parse()` and preserves its single-line module docstring header for `File_and_Folder_Catalog.md` bijection.
- Contains zero API keys, zero `Secrets/` contents, zero company tickers/names/`entity_id`s, and zero individual stock prices.

## Archived Files Inventory

| Relative Path | Bytes | SHA-256 |
| :- | -: | :- |
| `independent_backup_cell_diff_and_mutations.py` | `24227` | `d17b0651baa0c3c3f1ac59a4a578289e1ba570538dc5b26b3b76dad1da0714ae` |
| `independent_cleanroom_oracle.py` | `79179` | `8e786f49e1f83739b0f939e7f368638faee496d281f89e14c3595d835b5d18f3` |
| `independent_cleanroom_oracle_results.json` | `8777` | `601d204951d3afe3dac15dc18fddbe91e89eca3296e2f032f4a18a965429f09f` |
| `independent_external_ground_truth_check.py` | `13932` | `c0bf6d3f28ddb6f6d236a790bcc20d9953c09bb15f7cc8640841c3235bc20e88` |
| `independent_external_ground_truth_results.json` | `1649` | `e65a1d71b38ccf5183981e14ce4f9ae27cd7054c6afa9cb3262533514cb45d62` |
| `independent_layer2_results.json` | `19882` | `543ff8d08e8c30f521f16f080ee6a6a27a59a40ec3bb1a959bde34d6a5d0e2d9` |
| `inline_terminal_verification_checks.py` | `36909` | `85457b4f0f7ba6b5ed4854561e53c919726c47a0dd216c9d1f371ec84691ffff` |
| `layer4_blind_adversarial_audit_report.md` | `21531` | `bec8c99e4ab0a62ab29a72266c9188ade759ff07313ef8ed1d3ec05d73713541` |
| `precommit_and_earlier_audits/after_comparison_summary.json` | `36992` | `5ee99d30a3ebeaf36a9d1ef38014d1882503169cb954bad539189398c42349f4` |
| `precommit_and_earlier_audits/audit_verify_stage4_claims.py` | `23459` | `0027b2a06fc8d88ee0319854668068e484016a8b07bb144aacf35298580c229c` |
| `precommit_and_earlier_audits/benchmark_mitigations.py` | `7988` | `e4105a7e934d35fccc02826d9a62d8b798718e4a016eb2e6a163dc4f5df44359` |
| `precommit_and_earlier_audits/compare_before_after.py` | `18302` | `0e61a6d1cf080e528f11cfaf570bed57de7f6c652d15aa02135e9af21b29ede3` |
| `precommit_and_earlier_audits/post_hardening_verification.json` | `4905` | `afe6bf03bf3e8a2deac564edd305e21c09d105a6d06ef5d38f05856f95086366` |
| `precommit_and_earlier_audits/pre_fix_baseline_32226b4.json` | `945657` | `fcc7d984e074aa0ba6f061fe75a603d8f574b9d2d197274fffd1256bb44a348c` |
| `precommit_and_earlier_audits/research_dois.tsv` | `1912` | `a25261ad330dd081a09dedf912e7d7f08dc0942d432552657bc9d5fd2c842f74` |
| `precommit_and_earlier_audits/research_dois_inflation.tsv` | `293` | `9827b9a7ccd864f90108c67e82a05d513a05317ec2c011693768061b5d78c148` |
| `precommit_and_earlier_audits/sync_free_remote_report.json` | `2452` | `ef2e77f55a0aad28c9db2cb08757a7896d4f65011e9f4cf6a1f96058e97740e1` |
| `precommit_and_earlier_audits/verify_post_hardening.py` | `11726` | `a19ca59d201d16239ba078e030d27e08b7d18d5bc049fe9798c29e115bef3f97` |
| `segregate_backups.py` | `9539` | `008bd349ac3ecff0af0e311b015bb20e01c1be7efcf83a0e2f836c99329371e9` |

## Recovering Any File from Git History After Working-Tree Deletion
After the subsequent cleanup commit deletes this folder from the working tree, inspect or restore any archived file directly from Commit 1 (`<ARCHIVAL_COMMIT_SHA>`, recorded in `Data pipeline/Defect_Audit_and_Verification_Register.md` and `Log of analysis and data processing decisions, begun 2026-12-07.md`):

```bash
git show <ARCHIVAL_COMMIT_SHA>:"Final Project/AI-designed Investment Models/Independent Verification Archive (2026-12-15)/independent_cleanroom_oracle.py" > independent_cleanroom_oracle.py
```
