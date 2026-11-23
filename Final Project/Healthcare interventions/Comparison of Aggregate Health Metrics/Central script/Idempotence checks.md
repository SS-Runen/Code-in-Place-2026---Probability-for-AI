# Idempotence checks of this method: purpose, scope and rules

Method "Comparison of Aggregate Health Metrics", final project, Probability for AI. Written by the AI (Claude) on 2026-11-21 at the student's order (decision record, entry 148). The student ordered the checks and set the rule of scope in section 3. The AI chose the mechanisms in section 4.

This file is for anyone, a person or an AI agent, who has to decide how to check idempotence here, or whether a change calls for more checks.

## 1. What "idempotent" means here

A step is idempotent when doing it again changes nothing: the second run gives the same output as the first, byte for byte, and leaves every file and every input as it was.

Three properties are checked. A step may fail any one of them alone.

| Property | Meaning | An example of a failure |
|---|---|---|
| Same output | The same input gives the same output on every call or run. | A function that draws random numbers without a fixed seed. |
| Nothing else changes | The step changes no input, no data file and no file other than its own products. | A function that sorts the table it was given in place. |
| No hidden input | The output does not depend on what ran before, on the order of steps, on the clock or on a global setting. | A script whose numbers change when another script ran first. |

## 2. Purpose

- **A result must depend only on three things:** the downloaded files, the code, and the written decisions. If a step is not idempotent, something else decides the numbers as well, and nobody knows what.
- **Replication needs it.** Another person who runs the work again and sees a different number must be able to conclude that the data or the code differ. That conclusion is only valid if a repeated run on the same data and code cannot differ.
- **Partial runs need it.** The central script runs single segments and single steps. That is only safe if a step gives the same result alone as inside a full run, and if running it twice does no harm.
- **The locked test sets need it.** The side of each unit must come out the same in every build. Otherwise a unit could be training data in one build and test data in another.

## 3. Scope: which data the checks cover

**The rule, set by the student:** the checks cover the data that the analysis uses. Extending them to datasets that no result uses is a waste of time and effort. Extending them because the analysis was extended to more data is mandatory.

**How the rule is carried out:**
- The datasets in use are the datasets read by the chain of steps behind the present results. That chain is named in `aggregate_comparison.py` (`RESULT_CHAIN`, now the steps 22, 27 and 28), and what each step reads is written in the table `SCRIPTS` of `Analysis/22 Replication check/replication_check.py`.
- The central script works the list out from that table (function `scope`). On 2026-11-21 it gives two datasets: `illinois_wellness` and `oregon_health_insurance`.
- The function checks (step 30) record which training copies the twelve comparisons ask the loader for, and check those. On 2026-11-21 these are five files.
- So when the chain starts to read another dataset or file, the checks cover it without a further change. Nobody has to remember to extend them.
- **The test copies (added 2026-11-22, decision record, entries 159 and 160).** Until a test set is opened, no result uses a test copy, and the checks only hash the test copies. From the opening on, the results of the test side use the test copies of the datasets in use, so by the student's rule the checks cover them: the functions on the test rows (`Analysis/31 Checks on the test side/`, checks K4 to K6) and the run on the test copies as a whole (`aggregate_comparison.py idempotence`, last part). The central script decides this from the opening log and from the saved outputs of the test side; nobody has to switch it on. The test sets of the seven datasets that no result uses stay locked and are not read.
- The project holds copies of seven more datasets, which no result uses. They are not rebuilt by these checks. The existing tests of the pipeline code use four of them as small test material (`Data pipeline/test_pipeline_functions.py`, test D6); that is a test of the code, not of this method's data.

## 4. The mechanisms

| Level | What is checked | Where | How to run it |
|---|---|---|---|
| Functions of the analysis | Each function behind the twelve results is called twice: same output bit for bit, input unchanged, global random state untouched; the twelve are also calculated in reverse order; the training copies keep their SHA-256. The check first shows that it catches made-up functions that break each rule. | `Analysis/30 Idempotence of the functions/function_idempotence.py` | `aggregate_comparison.py analysis --group functions` |
| Functions of the data pipeline | The pure functions give the same output and leave their input unchanged; units come out on the same side from rows in shuffled order; builds under four Python hash seeds give the same bytes. | `Data pipeline/test_pipeline_functions.py` (groups U and D) | `aggregate_comparison.py pipeline-tests --sandbox <new folder>` |
| One script | What it prints equals its saved output byte for byte; every file of its folder has the same SHA-256 after the run as before. | `replication_check.run_one` | `aggregate_comparison.py analysis` |
| The data pipeline as a whole | The datasets in use are built a second time in a temporary folder outside the project. Every generated file (training copy, test copy, row map, unit table, schema) is compared by SHA-256 with the project's. The folder is then deleted. | `aggregate_comparison.py`, function `rebuild_and_compare` | `aggregate_comparison.py idempotence` |
| Everything as a whole | Size and SHA-256 of every file of the method folder and of the downloads, without the four documents that no program writes (since 2026-11-23; below, "Which files which check looks at"), are taken before the first part and compared after `verify`, after the second build and after each run of the scripts. | `aggregate_comparison.py`, function `idempotence` | `aggregate_comparison.py idempotence` |
| Functions on the rows of the test side (since 2026-11-22; rehearsed on an inner split of the training copies, run on the test copies only after the student's opening) | The program's function `side_results` is called twice and with the twelve outcomes in reverse order: same output bit for bit, global random state untouched. The loader of the test copies gives the same table on a second call. The test copies keep the SHA-256 recorded at the build. | `Analysis/31 Checks on the test side/test_side_checks.py` (checks K4, K5, K6) | `aggregate_comparison.py analysis --steps 31` (rehearsal); `aggregate_comparison.py final-test` (test side) |
| The run on the test copies as a whole (since 2026-11-22; only when the test sets of the datasets in use are opened and the saved outputs of the test side exist) | The programs of the test side (three since 2026-11-23: the accepted rule, the checks, the group summaries) are run again (`--runs` times). What each prints is compared with its saved output, the lines of the opening log left out. Size and SHA-256 of every file of the method folder and of the downloads are compared after each run with the state before the first part. | `aggregate_comparison.py`, functions `test_side` and `idempotence` | `aggregate_comparison.py idempotence` |

`aggregate_comparison.py all` holds the lines "The data pipeline as a whole", "Everything as a whole" and "The run on the test copies as a whole".

**Why a second build elsewhere, and not a second build in place.** The pipeline refuses to overwrite an existing copy. That rule protects the copies, so it stays. A build in another folder, compared file by file with the first, shows the same thing without touching the first.

**Why hashes.** Two files with the same SHA-256 hold the same bytes. So equal hashes show that every row, every value and every summary statistic of two files are equal, without anyone reading a value. This matters for the test copies, which stay unread.

**What happens when a script's own table comes out different (since 2026-11-22; decision record, entries 176 to 178).** The level "One script" reports it: the result line is `DIFFERENT` and names the file. Until that day the earlier table was gone at that moment. Now the central script keeps a copy of the files of the script's folder before it starts the script, describes each such file as it was and as it is now (bytes, lines, columns, date, SHA-256), asks the person whether the new content may stand, and puts the earlier content back after a no, and also where no answer can be read. So a run of these checks without a person at the keyboard leaves every file as it found it, also when a script fails the check. The report of the failure is not changed by that, and rule 8 of section 5 stands: nobody answers yes to make a check pass before the cause is known. A run in which the tables come out the same leads to no question.

**Which files which check looks at (since 2026-11-22; decision record, entries 181 and 182).** Until 2026-11-23 the fingerprints of the level "Everything as a whole" covered every file of the method folder, and the comparison of a script's folder before and after its run covered every file of that folder, the documents that no program writes among them. **Since 2026-11-23 both leave those documents out** (decision record, entry 186; the student's words: "The hash checks should always skip them."). The four documents are named in `disk_state.py` (`COMMENTARY`). So a run that changed one of them, such as this one, would not be reported by these checks and would not lead to a question; git still shows such a change. The list of hashes in force (`Methods and replication guide.md`, section 7.6) is another kind of check: it says whether a file is as it was when the list was last written. The student ordered: "The file checks should only apply to analysis steps, not to metadata or commentary." So that list holds the programs, the tables, the saved outputs and the documents that a script writes, and it does not hold the documents that no program writes, which are edited directly. A change of this document therefore gives no warning of a hash mismatch.

## 5. Rules for whoever changes the method

1. **A new function that the results pass through** gets a line in step 30: called twice, with the three properties of section 1.
2. **A new analysis script** gets a line in the table `SCRIPTS`, with the datasets it reads, and a saved output. It is then covered at the level of one script and of the whole.
3. **A new dataset or file that the results use** needs no change to the checks if rule 2 was followed. Run `aggregate_comparison.py idempotence` once and read the line "datasets in use": the new dataset must be named there. If it is not, the table `SCRIPTS` or `RESULT_CHAIN` is incomplete, and that is the thing to correct.
4. **Do not extend the second build to datasets that no result uses.** It costs time and shows nothing about the results.
5. **A step that must write the time or another changing value** (the build record does) writes it to a record file that is not among the compared files, and says so. It never writes it into a data file or a result.
6. **A random step** takes its numbers from `health_data.analysis_rng("<purpose>")` and from nowhere else.
7. **A program that runs on the test copies** gets a line in the table `TEST_SIDE` of `aggregate_comparison.py` and a mode `--side test` that stops, without reading a test copy, while a test set is locked. Its printed text is saved once with `final-test --write` and compared from then on. It is not put into the table `SCRIPTS` in that mode, because a person who repeats the work has not opened a test set; a run on the training copies can be put there, as steps 28, 31 and 32 do (steps 28 and 31 as a rehearsal on parts of the training copies, step 32 with its whole calculation on the training copies).
8. **If a check fails, the failure is reported with its lines.** Nobody loosens a check, replaces a saved output or deletes a record to make it pass before the cause is known.
9. **The lists of hashes in force are written last** (the student's order of 2026-11-22; decision record, entry 183: "Make sure to finalize file edits or states and finish the "final state", including checks and bug fixes, of all function throughout the whole research and analysis steps (baselines, main research question answers, ad hoc calculations, etc.) before locking in any hases."). First every edit of a listed file is finished. Then every check of every part passes on those final files: the method, the run on the test copies, the side calculations for baselines and guesses, and the tools. An error that a check finds is repaired, and the checks are run again. Only then are the lists written, and each of the two commands asks before it replaces a list.

## 6. What these checks do not show

- They do not show that the method is right. A wrong calculation can be perfectly repeatable.
- All runs were made on one computer with one version of Python, numpy, pandas and scipy. Another numpy version may draw other random numbers from the same seed (`Methods and replication guide.md`, section 7).
- The record `build_info.json` holds the time of a build and differs between two builds by design. It is not among the compared generated files.
- The second build reads the downloads and writes copies, test rows included, into a temporary folder. The files are hashed and no value is read. The folder is deleted when the comparison ends.
