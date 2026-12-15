# Independent Verification Archive (2026-12-15 Option A)

This folder preserves the one-time-use clean-room verification script, baseline audit snapshot, and result JSON produced during Wave 2 Option A remediation (`Entry 239`, committed locally on `2026-12-15`) into Git history prior to working-tree deletion to save disk space.

## Hygiene & Portability Sanitization Applied
- `independent_option_a_verifier.py` and `independent_option_a_results.json` are byte-for-byte identical copies (`0` local home paths, zero imports from `Data pipeline/`, runtime `.git` root discovery).
- `pre_option_a_audit.json` had its single local repository path prefix on line 3 (`aligned_dir`) replaced with `<REPO_ROOT>` so zero local home paths appear in Git history:
  - Original local scratch copy: `44881` bytes, SHA-256 `6a165f9890390369f8ac61fa7532bd05665d9ea3875cf6402b5f69fd9c6f4394`
  - Sanitized archived copy: `44822` bytes, SHA-256 `2b61359b35441dfe8646389c024e7cf621627965c735806d9679c4d26a4938bb`
- Contains zero API keys, zero `Secrets/` contents, zero company tickers/names/`entity_id`s, and zero individual stock prices (`CES0000000001`, `CUSR0000SA0`, and `CUSR0000SA0L1E` in `pre_option_a_audit.json` are public BLS macro series IDs).

## Archived Files Inventory

| Relative Path | Bytes | SHA-256 |
| :- | -: | :- |
| `independent_option_a_results.json` | `5473` | `d60104be2cb7c8a4a6fcfc67fe7ba98b0520184d894bdcfc0a9b76f9e8525034` |
| `independent_option_a_verifier.py` | `49512` | `7399b7813dfab1ae40f2e54f1894d421f4c2358c342bd5a529f6155639159db0` |
| `pre_option_a_audit.json` | `44822` | `2b61359b35441dfe8646389c024e7cf621627965c735806d9679c4d26a4938bb` |

## Recovering Any File from Git History After Working-Tree Deletion
After the subsequent cleanup commit deletes this folder from the working tree, inspect or restore any archived file directly from Commit 1 (`<ARCHIVAL_COMMIT_SHA>`, recorded in `Data pipeline/Defect_Audit_and_Verification_Register.md` and `Log of analysis and data processing decisions, begun 2026-12-07.md`):

```bash
git show <ARCHIVAL_COMMIT_SHA>:"Final Project/AI-designed Investment Models/Independent Verification Archive (2026-12-15 Option A)/independent_option_a_verifier.py" > independent_option_a_verifier.py
```
