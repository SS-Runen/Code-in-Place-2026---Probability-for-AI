# Brief 5 for `data-analyst`: replay the saved outputs of 2026-12-11, and rerun the simulated ones at other seeds

Written by the main conversation (Claude Fable 5.2) on 2026-12-14. You see nothing of that conversation; everything you need is here or in the files named here.

## Paths

- `REPO` = `/home/joachim/Documents/GitHub/Code-in-Place-2026---Probability-for-AI` (work with this as the current directory)
- `N` = `REPO/2026-12-14 08-00 Review of the pipeline as it stands and of the defects found on 2026-12-11 (report of the AI)`; you write into `N/outputs/` only (and into your scratch folder). Other helpers write other files into `N/outputs/` and `N/tools/`: touch none of theirs.
- `RUNNER` = `N/tools/replay_against_references.py` (read its docstring: it runs the commands of a manifest, saves what each prints, and compares it byte for byte with a reference file; its tests are `N/tools/test_replay_against_references.py`, 28 tests, they pass).
- `OLDF` = `/tmp/claude-1000/s/201488495666/scratchpad/from_git_aa7bfba/2026-12-11 13-39 Check of the accepted plan against the audit and survey of Stage 3 (reports of the AI)`: a folder of reports, tools and saved outputs as git commit aa7bfba holds it (read-only for you). In it:
  - `tools/` (seven programs with tests; among them `side_calculations_of_the_report.py`, which no longer exists in the working tree), `mended plan_check_2a/plan_check_2a_mended.py`;
  - `replays/` (29 files): the saved outputs of 2026-12-11, the references of this task;
  - `README.md`, and `3 Claims of the plan that need numeric or deterministic analysis, and their review.md`, whose last section "Appendix: commands that reproduce the numbers" (from line 323) names the commands; several saved outputs state their exact arguments in their first line or in the first line of each block;
  - `helper output, not yet checked/` (tables that some commands read), `numbers of the accepted plan by source.tsv`.
- `CHECKS` = `REPO/Final Project/AI-designed Investment Models/Data collection plan/Checks of the numbers in the plan/` (five check programs `plan_check_1…`, `2a`, `2b`, `3`, `4`; read-only) and the plan beside that folder: `REPO/Final Project/AI-designed Investment Models/Data collection plan/Data collection plan, fourth version, proposed 2026-12-10.md`.
- `OLD` = `/tmp/claude-1000/s/201488495666/scratchpad/project_at_5572673/Final Project/AI-designed Investment Models/Data pipeline` (the pipeline's programs at commit 5572673, the state in which the saved outputs were made) and `NEW` = `/tmp/claude-1000/s/201488495666/scratchpad/project_at_HEAD/Final Project/AI-designed Investment Models/Data pipeline` (the same at the current commit, after another AI tool changed them). Copies, read-only.
- `DATA` = `REPO/Final Project/AI-designed Investment Models/Data Downloads/Pipeline data` (read-only; only `processed/locks/` and `processed/entity_catalog_unsplit.tsv`, `processed/stage3_*.tsv` are needed, and `raw/stage2_measures/` if a deflation command turns up).
- Python: `PY314` = `~/Downloads/python_venv/.venv-3.14/bin/python` and `PY310` = `/usr/bin/python3` (3.10.12, standard library only), always with `-I -B`. The runner sets a memory limit for each command (keep its default of 4,000,000,000 bytes); run the runner itself under `ulimit -v 4000000` and `timeout`.
- Scratch: `/tmp/claude-1000/s/201488495666/scratchpad/brief_5/` (create it).

## Background

On 2026-12-11 the main conversation wrote three reports with findings about a data collection plan and a data pipeline; every number of those reports came from a program whose output was saved in `OLDF/replays/`. The student now asks whether each finding can be replicated. This task does the replication by fixed steps: run every command again and compare byte for byte; where a command looks at the pipeline's programs, run it on the programs as they were (`OLD`) and as they are (`NEW`); and rerun the simulated experiments at other seeds, to see which digits of the simulated claims depend on the seed.

## Part A: the replay

1. For every non-empty file in `OLDF/replays/` find the command or commands that produced it (the appendix, the README, the first lines of the file and of its blocks, the docstrings of the tools). Some saved outputs are several commands' outputs one after the other, each block under a line that begins with `###`; then make one manifest row per block and cut the reference for that block out of the saved file into your scratch folder (state the line range in your manifest notes). Use the programs in `OLDF/tools/` and `OLDF/mended plan_check_2a/` (the state in which the outputs were made).
2. Where a command takes `--pipeline-dir` or otherwise imports the pipeline's programs, give it `OLD` for the replay. Never point a command at `REPO/Final Project/AI-designed Investment Models/Data pipeline` for imports; data files are read from `DATA`.
3. A saved output that states its own program path or a working directory in a line can only be identical when the command is started from the same directory with the same relative path: start the commands from a working directory in which the relative paths of the saved output resolve (for example a folder in your scratch space with a symbolic link named like the folder of 2026-12-11 that points to `OLDF`), and say what you did. Where a line can still not be made equal (a path, a clock time), say which line and why, and compare the rest.
4. Write the manifest as `N/outputs/replay manifest for the saved outputs of 2026-12-11.tsv` in the runner's format, with placeholders for the paths (`--define`), plus a second table `N/outputs/replay manifest for the saved outputs of 2026-12-11, notes.tsv` with one row per saved output of `OLDF/replays/`: `saved_output`, `labels` (the manifest rows that replay it), `how_the_command_was_found`, `reference_line_range`, or `no_command_found` with the reason. Do not write a new program to imitate an output whose command you cannot find; report it.
5. Run the manifest with the runner (`--jobs` 2 or 3), outputs to `N/outputs/replays of 2026-12-14/`, results to `N/outputs/replay results of 2026-12-14.tsv`. The run over 1,000 simulated worlds takes about 21 minutes; give it a timeout of 3,600 seconds and run things in the background with `timeout` rather than waiting idle. The raw original `plan_check_2a` is expected to stop with exit code 1 after its first part (that is one of the findings); its saved error output is a reference too.
6. For each row that is not identical: the first differing line of both sides, and your reading of the cause (a path or a time; a library version; a different number).

## Part B: the same commands on the current programs

For every manifest row of part A that imports the pipeline's programs (at least: the two winner-rule parts of `side_calculations_of_the_report.py`, the replay of the split and the draws under both Python versions, and anything else you find), run the same command with `NEW` in place of `OLD`. Save the outputs under `N/outputs/replays of 2026-12-14 on the current pipeline/` and write `N/outputs/replay results of 2026-12-14 on the current pipeline.tsv` with the runner (references: the saved outputs of 2026-12-11 again). Report every differing line in full, since these differences are what the other tool's changes did. If a command fails on `NEW` because a function now refuses its input, that is a result: give the error message.

## Part C: the simulated claims at other seeds (everything here is SIMULATED)

The archived seed of each command stands in its saved output. Rerun each of these with the archived arguments but with the seeds 20261214 and 777 (two more runs each), and write one table `N/outputs/simulated claims at three seeds (SIMULATED).tsv` with the columns `claim`, `quantity`, `seed`, `draws_or_replications`, `value`, `standard_error_or_interval_if_printed`, `source_output_file`, `line`:

- `coverage_at_other_designs.py` at the design as drawn with 40,000 draws (the appendix has the full command): the coverage for each of the four values of tau.
- `simulated_caveats_of_the_plan.py noise-series` at 3,000 draws (arguments in the saved output): the share of the most that any month-level series can give that 20 no-information series take up, with its interval, and the score per entry under validation by blocks of time.
- `simulated_caveats_of_the_plan.py new-months` at 2,000 replications (arguments in the saved output): the ratio of the two spreads for each effect, with months drawn anew and with one fixed path of months, and the effective number of companies.
- `side_calculations_of_the_report.py winner-rule-simulation --pipeline-dir OLD` (4,000 datasets, 200 companies): the share of datasets in which the cheaper model wins, for each of the five deltas, beside the closed-form value that the program prints.
- `simulated_caveats_of_the_plan.py worlds-of-part-c` with 1,000 worlds: one more seed is enough here (20261214); about 21 minutes. Quantities: for every row of its table, the 5th, 50th and 95th percentile (or whatever percentiles it prints).

Keep every output file of part C in `N/outputs/simulated claims at other seeds (SIMULATED)/`, one file per run, named with the command and the seed.

## Part D: one table of numbers

`OLDF/numbers of the accepted plan by source.tsv` was written by `OLDF/tools/numbers_by_source.py`. Find its command (README, the tool's docstring, the names of the reference files and inventory tables in `OLDF`), run it again into your scratch folder, and compare with the saved table byte for byte. Then count, in the saved table and in your rerun: rows; rows with `strength` = `strong`; of those, rows by `in_inventory`; of the strong rows with `in_inventory` = `no`, how many tokens are four-digit years. If the README states the inventory tables that were given with `--inventory`, say which; if the command cannot be reconstructed exactly, say what is uncertain and give the counts of the saved table alone.

## Limits

- Write nothing inside `REPO/Final Project/`; run no command of the pipeline itself (`run_data_pipeline.py`, `verify_reproducible_claims.py`); never open a folder named `Secrets`; no internet.
- The lock files hold companies of a training side and of a test side. The commands of this task print counts only; do not print symbols or identifiers of test-side companies yourself, and print no price value.
- Do not change any file of `OLDF`, `OLD`, `NEW` or of the folder `REPO/2026-12-11 13-39 Check of the accepted plan against the audit and survey of Stage 3 (reports of the AI)/`. No `__pycache__` may appear in any of them (`-B`).
- Label everything simulated as SIMULATED in file names or first lines, as the brief does.
- Do not judge whether a finding "is legitimate" or "is resolved"; report what the runs show.

## Done looks like

1. The manifest, its notes table, the two results tables, the three output folders and the table of part C exist. Every saved output of `OLDF/replays/` has a row in the notes table.
2. Your report in the order of rule 10 of the rules for helpers: the result first: how many saved outputs were replayed, how many rows are byte-identical, which are not and why (part A); every difference on the current programs (part B); the table of part C in short (per quantity: the archived value and the values at the two other seeds); the counts of part D. Then what you did; what you checked and how, with the commands; what you did not do or could not check; every file written. Every number names the set it is counted in and its unit.
3. `git -C REPO status --short -- "Final Project"` shows the same lines before and after your work (save both listings in your scratch folder and say whether they are equal).
