# Data collection plan: the approved plan and the checks of its numbers

Written by the AI (Claude Fable 5.2, main conversation) on 2026-12-07. This folder holds the plan for the data collection of the project in `Final Project/AI-designed Investment Models/` and the programs that produced numbers the plan cites. It holds no data of any provider: the programs use simulated or made-up numbers only.

## State on 2026-12-11

- The student approved the fourth version of the data collection plan (`Data collection plan, fourth version, proposed 2026-12-10.md`, SHA-256 `b014716a22c71dca...`; log entry 149). Per Choice C1 (log entry 142), Version 4 now stands alone as the **approved plan in force**, superseding Version 3 (`Data collection plan, third version, approved 2026-12-07.md`, preserved in git commit `6990397` as untouched historical record). The filename and header of the approved Version 4 file remain untouched as the approved baseline text.
- Per the student's order (log entry 149), an archival planning commit stores all planning files — including the four one-time-use 2026-12-10 audit/inventory reports — in Git history alongside an explicit reusable-vs.-disposable inventory in the commit message, immediately followed by removing those four one-time-use files and starting local plan execution (Section 19 Step 1 and Stage 0 local foundations, pausing before any network or keyed API requests pending Group A choices `PRE-1` to `PRE-5`).

## State on 2026-12-10

- Following an independent audit (Gemini 4 Neon, log entry 64, corrected in entry 109), a counter-audit (Claude Fable 5.2, entries 104 to 106), student design decisions (entries 68 to 116 and Choice C1 standalone decision in entry 142), two helper-agent inventories and two audits (Claude Fable 5.2 + helpers `many-files-reader` and `long-document-reader`, entries 118 to 132 and 138 to 144), deterministic verification in `plan_check_4_reconciled_checks.py`, and two independent read-only adversarial subagent reviews with deterministic counterchecks (Gemini 4 Neon in Antigravity), the proposed fourth version (`Data collection plan, fourth version, proposed 2026-12-10.md`) was finalized as a completely standalone revision beside the untouched approved third version, with all useful Version 3 rules, facts, and caveats transferred inline and marked `(from Version 3)`.
- Implementation has not started; Version 3 remains in force until the student approves Version 4 and makes the pre-Stage-0 decisions listed in Section 17 Group A (`PRE-1` to `PRE-5`).

## State on 2026-12-07

- The student approved the third version of the plan at 21:37:52 +0800 (time of the transcript record of the approval).
- At 21:40:16 +0800 the student ordered that implementation does not start yet. None of the plan's stages is carried out. Section 19 of the plan lists the first steps.
- This folder was saved after that order, which also said to save what must survive a restart of the computer and to commit what will be used again.

## Files

| File | What it is |
| :- | :- |
| `Data collection plan, fourth version, proposed 2026-12-10.md` | **APPROVED plan in force (approved 2026-12-11, log entry 149).** Fourth version of the plan (written and finalized by Gemini 4 Neon in Antigravity on 2026-12-10 after verifying both 2026-12-10 audits, both helper inventories, and counterchecking independent adversarial subagent reviews), saved beside the untouched superseded third version. Completely standalone text (Choice C1 decision, log entry 142) transferring all useful correct Version 3 rules, source facts, and caveats inline with origin marks, incorporating the student's 2026-12-10 decisions (Option 3 two-tier targets, Option B buy-month alignment, fixed `1946-01`–`2026-11` window with disjoint non-imputation status flags and downstream model-specific preprocessing, Option 1 Common Locked Core locked after Gate 1 with dual cutoffs `<= 2018-12` and `<= 2022-12`, permitted non-US advanced-economy exchanges, centralized 16-segment CLI with retain-by-default / `--overwrite`), and mapping all 30 open student decisions 1-to-1 (`PRE-1`–`PRE-5`, `G1-01`–`G1-25`) in Section 17. Untouched approved baseline text; later revisions get a new file. |
| `Data collection plan, third version, approved 2026-12-07.md` | **Superseded historical baseline (replaced in full by Version 4 on 2026-12-11, log entries 142 and 149; preserved in git commit `6990397`).** The third version as originally approved on 2026-12-07: a byte-for-byte copy of the AI's working plan file, which lives outside the repository. Never changed. |
| `Inventory of differences between the third and the fourth version, written by a helper agent 2026-12-10.md` | One-time-use line-by-line inventory comparing Version 3 and the initial draft of Version 4 (written by Claude Code helper `many-files-reader` on 2026-12-10). Committed in the 2026-12-11 archival planning commit solely for Git history preservation prior to immediate deletion (log entry 149). |
| `Revision proposal for the fourth version, written 2026-12-10.md` | One-time-use 60-item audit and revision proposal for the initial draft of Version 4 (written by Claude Fable 5.2 on 2026-12-10). Committed in the 2026-12-11 archival planning commit solely for Git history preservation prior to immediate deletion (log entry 149). |
| `Inventory of the third version against the revised fourth version, written by a helper agent 2026-12-10.md` | One-time-use line-by-line inventory comparing Version 3 against the revised 715-line Version 4 (written by Claude Code helper `many-files-reader` on 2026-12-10). Committed in the 2026-12-11 archival planning commit solely for Git history preservation prior to immediate deletion (log entry 149). |
| `Second audit of the revised fourth version, written 2026-12-10.md` | One-time-use second audit of the revised 715-line Version 4 (35 defects/open items, 48 absent Version 3 items, Section 11 standalone checklist; written by Claude Fable 5.2 on 2026-12-10; all verified findings resolved in approved Version 4). Committed in the 2026-12-11 archival planning commit solely for Git history preservation prior to immediate deletion (log entry 149). |
| `Checks of the numbers in the plan/plan_check_4_reconciled_checks.py` | Centralized, reusable, pure-function, bounded-memory verification CLI for Version 4 (written and updated by Gemini 4 Neon in Antigravity on 2026-12-10, following `.claude/rules/Coding Standards for Any Language.md`). Runs any check segment in isolation via `--segments` (`calendar-splits`, `multi-macro-leakage`, `selection-tool-edge-cases`, `verdict-overlap`, `unsampled-stratum-coverage`, `power-and-correlation`, `placebo-two-step`, `sampling-and-data-rules`, `self-test`, or `all`), retains existing `--output` files by default unless `--overwrite` is supplied, passes all 35 programmatic self-test checks under `ulimit -v 4000000`, uses seed `20261210` for all SIMULATED checks, and reads no provider data. |
| `Checks of the numbers in the plan/plan_check_4_reconciled_checks, output of the saved program.txt` | Deterministic output of `plan_check_4_reconciled_checks.py --segments all` (verified byte-for-byte identical on rerun). |
| `Checks of the numbers in the plan/plan_check_1_formulas_and_skew_adjustments.py` | Sample sizes, the range that holds 50%, complete cases, the effective number of companies and the funding rule (plan section 3.4); the largest of several estimates (3.2); allocation over strata (section 5); pooling across strata and the range for a stratum that is not sampled (7.3). Saved with changes, see below. |
| `Checks of the numbers in the plan/plan_check_2a_precision_of_the_noise_floor.py` | How precise a noise floor is that is taken from 200, 1,000 or 2,200 placebo copies (plan section 3.4). Exactly as it ran in the session. It prints its part A and then stops with an error in a print statement; that is how it ran. |
| `Checks of the numbers in the plan/plan_check_2b_placebo_and_verdict_rules.py` | The corrected run of the same program without part A: the steps of the false-discovery control (3.4); the faulty "no gain" rule of the second plan version against the corrected rule (0.3); economy-level placebo series under validation by company and by blocks of time (0.3); company-level families against series reassigned between companies (0.3). Exactly as it ran in the session. |
| `Checks of the numbers in the plan/plan_check_3_formulas_recomputed.py` | A recomputation of the plan's formulas and arithmetic, made before the third version was submitted (sections 0.3, 1.4, 3.2, 3.4, 11.2). Exactly as it ran in the session. |
| the three files `…, output as printed in the session.txt` | What the programs 2a, 2b and 3 printed in the session, copied from the session transcript by a program. In the file of check 2a the first line, "Exit code 1", was added by the application. |
| `Checks of the numbers in the plan/plan_check_1_formulas_and_skew_adjustments, output of the saved program.txt` | What the saved, changed program of check 1 prints. |

## How the files were made and checked

- The four programs ran in the session on 2026-12-07 as inline programs on standard input, at 19:09:56 (check 1), 20:44:31 (2a), 20:44:59 (2b) and 21:22:39 (3) +0800 (times from the session transcript). A program copied each program text and its output from the transcript into this folder on the same day.
- Check 1 was changed when it was saved. In the session its items 5 and 8 used stratum sizes that were counts taken from Tiingo's public ticker list, and its item 10 restated counts from that list. Tiingo's terms of use, as the AI read them on 2026-12-07, do not let a user of its free plan keep its data or numbers derived from it. So the saved program uses made-up stratum sizes in items 5 and 8 and has no item 10. A program compared the output of the saved program with the session's output: the lines of items 1 to 4, 6, 7 and 9 are equal; the lines of items 5 and 8 differ, as they must; item 10 is gone. The first copy of the session's output of check 1 stood in this folder for about two minutes before the AI noticed the counts in it; it was removed and was never committed. Those counts remain in the session transcript, which the AI cannot change.
- Re-run on 2026-12-07 at 21:45 +0800 with Python 3.14.10, numpy 2.5.4, scipy 1.18.1 and statsmodels 0.15.0: the outputs of checks 2a, 2b and 3 were equal to the saved session outputs byte for byte, for check 2a including its error text and its exit code 1.
- All random numbers come from the seed 20261207. The programs read no file and write no file.

## How to run a check again

From the folder `Checks of the numbers in the plan`:

    ( ulimit -v 4000000; timeout 540 ~/Downloads/python_venv/.venv-3.14/bin/python -I -B - < plan_check_2b_placebo_and_verdict_rules.py )

The program is given on standard input, as in the session; only then is the error text of check 2a the same as in the saved output. Check 2b takes about 20 seconds, the others a few seconds at most.

To run the Version 4 verification CLI (`plan_check_4_reconciled_checks.py`) from the repository root under the project's Python 3.14.10 environment with `-I -B` (if executed inside a restricted sandbox without access to the external venv where system `/usr/bin/python3` holds `numpy`/`scipy` in user site-packages, use `/usr/bin/python3 -B` as a sandbox fallback only):

    ( ulimit -v 4000000; ~/Downloads/python_venv/.venv-3.14/bin/python -I -B "Final Project/AI-designed Investment Models/Data collection plan/Checks of the numbers in the plan/plan_check_4_reconciled_checks.py" --segments self-test )
    ( ulimit -v 4000000; ~/Downloads/python_venv/.venv-3.14/bin/python -I -B "Final Project/AI-designed Investment Models/Data collection plan/Checks of the numbers in the plan/plan_check_4_reconciled_checks.py" --segments all )

## What these checks are not

- They are scratch programs written while planning, with long explanatory print lines. Section 18 of the plan foresees tested analysis programs that are first run on simulated data; those replace these checks when they exist.
- No second, independent derivation has been made (the helper `blind-checker` was not started while the application was in plan mode).
- Check 1 prints 70.1 companies for a gain of 0.3 spreads between companies, the solution of a formula for a number of companies that need not be whole. The smallest whole number with a probability of at least 0.80 is 71 (check 3), and 71 is what the plan states.
