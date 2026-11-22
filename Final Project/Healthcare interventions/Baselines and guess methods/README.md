# Baselines and guess methods: calculations for the second round of guesses

Final project, Probability for AI, healthcare variant. Written by the AI (Claude) on 2026-11-21 at the student's order (decision record, entries 150 and 152), and brought up to date on 2026-11-22 (entries 155, 158, 160 and 171). The student ordered the calculations and set the rule that the analysis pipeline stays untouched. The AI wrote the scripts and chose the details that are marked below as gap-fills.

**Nothing in this folder is a result of the project, and nothing is decided here.** The numbers are there so that the student's guesses for the test sets are not made blind. Which baseline, weight or start value is used is the student's decision. **The student decided on 2026-11-22, before any test set was opened: their own baseline, baseline 1 (no effect), is their second-round guess** (decision record, entry 161). The AI then wrote the numbers of the sheet `baseline 1 no effect.csv` into the student's form in the pipeline, at the student's instruction; how, and where each number comes from, is in `Comparison of Aggregate Health Metrics/Analysis/28 Program for the test rule/How the form of the second round was filled.md`.

## 1. What this folder is, and what it is not

- **It is not part of the analysis pipeline.** No script of the method "Comparison of Aggregate Health Metrics" calls anything here. The replication check and the central script do not list these scripts.
- **It changes nothing in the pipeline.** The student's order: "Calculate the baselines without affecting the analysis pipeline, e.g., import functions from the analysis pipeline if that is appropriate instead of modifying pipeline function outputs to serve both the baseline and end-to-end analysis." The scripts import the pipeline's functions and read its saved results. They write only into this folder.
- **It uses the pipeline's data.** Three scripts read the training copies of the Illinois and Oregon studies, through the pipeline's functions. Script 6 shows that those copies have the SHA-256 recorded when they were built.
- **It was untracked until 2026-11-22.** The student had ordered the results to be recorded "in un-tracked persistent files" (entry 152). On 2026-11-22 the student ordered everything to be committed before the test sets were opened (entry 161), and the folder was committed then.
- **Scripts 1 to 6 read no test copy.** They were written and run while every test set was locked. Script 7 was written, rehearsed on training data and its hash recorded before any test set was opened; it reads the test copies of the two studies through the pipeline's loader, which refuses them until the student's opening is logged (decision record, entries 159 and 160). All files hold group summaries only: averages, shares, differences, standard errors and counts.
- **What stood before the test is listed with hashes.** `Recorded before the test.sha256` holds the SHA-256 of every file of this folder as it was before a test set was opened, and of the files of the pipeline that fix the test run. Left out are this README, the list itself, and the saved output of the rehearsal of script 7, which prints the hash of the list and is written after it. The list was written at 08:14 on 2026-11-22 and written anew at 10:48, after the student's decision on the second-round guess; its own text says what changed in between. Script 7 checks the files it scores against that list. **State of the listed files on 2026-11-22, after the work of entry 171:** 48 of the 51 have the listed SHA-256 (`sha256sum -c` on the hash lines of the list, run from this folder). The three with other content are in part 2 of the list: the log of openings, which the opening wrote; the note on the form, in which two lines changed for the student's confirmation of entry 165; and the central script `aggregate_comparison.py`, which the AI changed after the test, on 2026-11-22: its segment `pipeline-tests` no longer starts its tools where a dataset they need is absent, and `all` gives the status of a part that failed before the status of a part that was not run. The functions of the central script that run and compare the test side were not changed. The versions that the list names are those of commit `bed51a9`.

## 2. What lies where

| Folder | What it calculates | Reads | File to read first |
|---|---|---|---|
| `1 Baselines and weights` | Baseline 1 (no effect) and baseline 2 (the training difference carried over) per outcome. The weighted guess with start value 0 for the weights 0, 0.25, 0.5, 0.75 and 1 and for two rules of thumb: centre, spread, and the average gap against each baseline | the saved training differences and standard errors; no data copy | `Baselines and weights.md` |
| `2 Before-programme differences` | Illinois outcomes 3 to 6: how far apart the two study groups were before the programme, in standard errors | Illinois training copies | `Before-programme differences.md` |
| `3 Earlier trials` | Baseline 3. What other randomised trials of similar levers found (`Earlier trials.md`: sources, how each was read, what was not found), and the curves that their numbers give as start values: for the Illinois outcomes 1, 2, 3, 5 and 6 and the Oregon outcomes 11 and 12 | published numbers typed into `earlier_trials.csv`; no data copy | `Earlier trials.md`, then `Start values from other trials.md` |
| `4 Per-person bars` | For the two methods the student plans: the error of predicting each person by the average of everyone, and by the average of the person's study group | Illinois and Oregon training copies | `Per-person bars.md` |
| `5 Weighted guess formula check (simulated)` | A check of the weighted guess's formulas with simulated numbers (random numbers, not data) | nothing | `formula_check output.txt` |
| `6 Baselines on the training copies` | Baselines 1 and 2 carried out on the training copies themselves: the twelve differences and standard errors again from the data; the chance of each difference if there is no effect, from the normal curve and counted among redraws; both baselines as curves for the test difference with the student's lines at 5%; and guess sheets in the form of the second round | Illinois and Oregon training copies | `Baselines on the training copies.md` |
| `7 Baselines scored on the test differences` (run on 2026-11-22 at 10:53, after the opening) | Every curve that was on record before the test (the seven guess sheets, and the 76 curves from other trials of `3 Earlier trials/start_values.csv`), scored on the twelve differences of the test copies: where the difference lies on the curve, the score, and the gap against each story of the accepted rule. Each outcome by itself; nothing is added up; nothing is chosen | Illinois and Oregon test copies, only after the student's opening; the pipeline's saved output of the test side (as text) | `score_on_test_differences output.txt`; the same numbers as a table in `scores_on_the_test_differences.csv` |

In the folder itself: `guess_formulas.py` (the formulas, with their derivation in words), `pipeline_access.py` (the one place that reaches into the pipeline, read only), `run_all.py` (runs and checks everything).

Each script has a saved output, `<script> output.txt`, with every number it prints and its own checks. The `.md` and `.csv` files beside it are written by the script. `6 Baselines on the training copies/guess sheets/` holds seven files in the form of the second round of guesses (row, outcome, unit, centre, spread): one per baseline and per weight. Six of them are not the student's guesses. The seventh, `baseline 1 no effect.csv`, holds the numbers of the student's second-round guess since the student's decision of entry 161. No script of this folder writes into the student's form, `second_round_guesses.csv` in the pipeline; script 6 compares the form with that sheet (check T8).

## 3. How to run it

From this folder, with the Python environment of the project (`requirements.txt` one folder up):

```
python -I -B run_all.py
```

It runs every script twice and reports whether the printed text equals the saved output, whether the second run equals the first, and whether any file of the pipeline or of `Data downloads` changed (fingerprint by size and SHA-256 before and after, with the pipeline's own function). `python -I -B run_all.py --write` also saves the outputs. **Run it with `--write` right after any change of a script or of `earlier_trials.csv`**: on 2026-11-21 a change was cut off before that, and the saved output of one script was out of date until the next day (decision record, entry 155).

On 2026-11-22 at 10:46, before any test set was opened: 6 of 6 scripts the same in both runs, 38 of 38 checks inside the scripts passed, script 7 reported as not run because the test sets were locked, and 695 of 695 files of the method folder and of `Data downloads` unchanged by the runs. On the same day at 10:53, after the student's opening of the two test sets (10:51): 7 of 7 scripts the same in both runs, 43 of 43 checks passed (script 7: 5 of 5), and 697 of 697 files outside the folder unchanged; the output of script 7 was saved then for the first time.

**From a fresh clone of the repository** (2026-11-22 at 13:21; decision record, entry 171): in a clone in a new folder outside the project, with the copies of the two studies built there from the fifteen downloaded files (guide, section 7.2) and the two test sets opened in the clone's own log (guide, section 11.8), the same command gave 7 of 7 scripts the same in both runs, 43 of 43 checks passed, and 235 of 235 files outside the folder unchanged. A person who has not opened the test sets in their own copy gets script 7 reported as not run; that case was seen in the project before the opening (above) and was not run in the clone.

## 4. Which functions of the pipeline are used

| Module of the pipeline | What is used |
|---|---|
| `Data pipeline/health_data.py` | `load_training` (through the functions below), `analysis_rng` for every random number, `SPLITS` for the place of the copies and their record |
| `Analysis/22 Replication check/adopted_jobs.py` | `jobs`, `difference`, `redraws`, `slope`: the twelve comparisons in the adopted versions |
| `Analysis/11 Chance check/chance_check.py` | `cell`, `combined`, `redraw`, `yes_no`: difference of two averages and its 2,000 redraws |
| `Analysis/18 Illinois revisions from the paper/illinois_revisions.py` | `differences`, `redraw_both` |
| `Analysis/23 Band yardsticks/band_yardsticks.py` | `illinois_tables`, `oregon_tables`, `same_rows`, `wavg`, `wsd`: one line per person the adopted comparison uses |
| `Analysis/24 Test rule without categories/score_rule.py` | `stories`, `log10_height`, `guess_score_gap`, `expected_gap`: the two stories' curves and the score |
| `Analysis/25 Check of the description of the method/description_check.py` | `null_source`, `null_redraws`, `share_at_least`, `chance_at_least`: redraws in which there is no effect by construction |
| `Analysis/27 Lines at 5 percent/threshold_rule.py` | `difference_line`, `gap_line`: the student's lines at 5% |
| `Analysis/28 Program for the test rule/apply_test_rule.py` | `read_guesses`: the reader of the form of the second round. Scripts 1 to 6 call nothing that loads a test copy. Script 7 also uses `side_results`, `locked`, `inner_masks` and `part_loader`: the twelve differences of the test copies as the pipeline calculates them (after the opening), and of the pipeline's inner test part for its rehearsal |
| `Central script/disk_state.py` | `fingerprint`, `compare_fingerprints`, `difference_lines` (in `run_all.py` only) |
| Saved outputs and tables of folders 22, 23, 24, 25, 26 and 27; the first three columns of the form in folder 28 | read as text: to take the saved training results, to check this folder's numbers against the pipeline's, and to give the guess sheets the form's names |

## 5. Gap-fills by the AI

The student ordered the calculations, not these details. Each can be changed.

1. **A third case in the tables of average gaps.** The AI had offered the cases "no effect is true" and "effect is true". In those two cases one of the two baselines is the truth itself, and no curve can score higher on average than the true one. The AI added the case "the guess's own curve is true".
2. **Before-programme differences, version B.** Every person with an earlier value, and for spending the months of coverage in the earlier period as weights.
3. **Start values from other trials.** The uncertainty of a start value is shown as its standard error and as twice that. For spending, smoking and the Oregon outcomes a second variant scales the published effect by the ratio of the control groups' levels.
4. **The Accelerated Benefits numbers** (Oregon outcomes 11 and 12). That trial gave a health plan to one group, while about 40% of its control group had coverage. The AI turned its differences into the effect of an offer by lottery: difference × (this project's gain in coverage) / 60. The report prints no standard error; the AI calculated one from the two shares and the group sizes. Both steps and their assumptions are written at the top of `3 Earlier trials/start_values_from_other_trials.py`.
5. **Per-person bars.** Squared error; a normal curve per person; 5 folds dealt by a seeded shuffle of persons (Illinois) or households (Oregon); the weights of the adopted comparison; for Oregon a bar per number of names on the lottery list.
6. **Script 6, from its part 4 on,** takes the training differences and standard errors as the pipeline saved them, with six decimals, because the pipeline's program for the test copies does the same. Calculated from the unrounded numbers, the lines at 5% differ in the sixth decimal.
7. **Guess sheets.** The AI wrote them so that each baseline exists in the form the pipeline's program reads. Nobody ordered them by name. (On 2026-11-22 the student made one of them, baseline 1, their second-round guess.)
8. **Where the folder lies.** Beside the method folder, not inside it, so that the central script's fingerprints and checks do not see it.

## 6. Two things a reader should know

- **A correction of what the AI said before.** In entry 151 the AI called the before-programme differences of Illinois rows 3 to 6 "real cases of chance alone", and gave the numbers of the persons the adopted comparison uses (version A). That holds without a condition only for version B. Version A uses persons who also have a later value, and who has a later value may depend on the offer: 72.6% of the lever group and 75.9% of the control group answered the smoking question of the 2017 survey (folder 18). `2 Before-programme differences` gives both versions.
- **The report of the Accelerated Benefits Demonstration** lies in `Data downloads`, where the student saved it on 2026-11-21. It is not entered in the download manifest or in the pipeline's record of original files, so the pipeline's own fingerprint check reports one unrecorded file. Where the file is kept, and whether it is recorded, is the student's decision (decision record, entry 158).
