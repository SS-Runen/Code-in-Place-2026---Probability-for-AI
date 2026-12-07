# Data collection plan: the approved plan and the checks of its numbers

Written by the AI (Claude Fable 5.2, main conversation) on 2026-12-07. This folder holds the plan for the data collection of the project in `Final Project/AI-designed Investment Models/` and the programs that produced numbers the plan cites. It holds no data of any provider: the programs use simulated or made-up numbers only.

## State on 2026-12-07

- The student approved the third version of the plan at 21:37:52 +0800 (time of the transcript record of the approval).
- At 21:40:16 +0800 the student ordered that implementation does not start yet. None of the plan's stages is carried out. Section 19 of the plan lists the first steps.
- This folder was saved after that order, which also said to save what must survive a restart of the computer and to commit what will be used again.

## Files

| File | What it is |
| :- | :- |
| `Data collection plan, third version, approved 2026-12-07.md` | The plan as the student approved it: a byte-for-byte copy of the AI's working plan file, which lives outside the repository. Its head still says "for the student's approval" and "Nothing in it is carried out yet", because it is the text that was approved. It is not changed; a later version gets a new file. |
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

## What these checks are not

- They are scratch programs written while planning, with long explanatory print lines. Section 18 of the plan foresees tested analysis programs that are first run on simulated data; those replace these checks when they exist.
- No second, independent derivation has been made (the helper `blind-checker` was not started while the application was in plan mode).
- Check 1 prints 70.1 companies for a gain of 0.3 spreads between companies, the solution of a formula for a number of companies that need not be whole. The smallest whole number with a probability of at least 0.80 is 71 (check 3), and 71 is what the plan states.
