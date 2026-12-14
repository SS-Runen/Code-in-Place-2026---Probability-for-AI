# Brief 1 for `program-writer`: a replay runner and probes of the pipeline's code

Written by the main conversation (Claude Fable 5.2) on 2026-12-14. You see nothing of that conversation; everything you need is here or in the files named here.

## Paths

- `REPO` = `/home/joachim/Documents/GitHub/Code-in-Place-2026---Probability-for-AI`
- `N` = `REPO/2026-12-14 08-00 Review of the pipeline as it stands and of the defects found on 2026-12-11 (report of the AI)` (the only folder of the repository you may write into: `N/tools/` for programs and tests, `N/outputs/` for saved outputs)
- `OLD` = `/tmp/claude-1000/s/201488495666/scratchpad/project_at_5572673/Final Project/AI-designed Investment Models/Data pipeline` (the pipeline's programs as they were at git commit 5572673; a copy, read-only for you)
- `NEW` = `/tmp/claude-1000/s/201488495666/scratchpad/project_at_HEAD/Final Project/AI-designed Investment Models/Data pipeline` (the same programs at the current commit; a copy, read-only for you)
- `CHANGES` = `/tmp/claude-1000/s/201488495666/scratchpad/inputs/pipeline_code_changes_5572673_to_HEAD.diff` (what changed between the two)
- `EARLIER_TOOL` = `/tmp/claude-1000/s/201488495666/scratchpad/from_git_aa7bfba/2026-12-11 13-39 Check of the accepted plan against the audit and survey of Stage 3 (reports of the AI)/tools/side_calculations_of_the_report.py` (a program of the main conversation of 2026-12-11; read its functions `built_in_company_set_cases`, `share_cheaper_wins`, `ranks_where_double_precision_breaks_the_tie`; do not import it)
- `DATA` = `REPO/Final Project/AI-designed Investment Models/Data Downloads/Pipeline data` (real data; read-only; see "Limits")
- Python: `~/Downloads/python_venv/.venv-3.14/bin/python -I -B`, every run under `ulimit -v 4000000` and `timeout`. numpy 2.5.4, scipy 1.18.1 and statsmodels 0.15.0 are installed there.
- Scratch space for your own trials: `/tmp/claude-1000/s/201488495666/scratchpad/brief_1/` (create it).

## Background

On 2026-12-11 the main conversation reported defects in the pipeline's programs. Another AI tool then changed the programs (`CHANGES`) and says the defects are resolved. The student ordered a check of two things for every defect: was it real (can it be reproduced on `OLD`), and is it gone (can a test show that it is absent from `NEW`). Your two programs are the instruments for the defects that live in code. They must be reusable: they take the pipeline folder as an argument, so the same probes can be run on any later version.

## Limits (in addition to the rule files you already have)

- Write nothing inside `REPO/Final Project/`. Import pipeline modules only from `OLD` or `NEW` (never from `REPO/Final Project/...`), so that no cache folder can appear in the project. Read `DATA` only where a probe below says so.
- Run no pipeline command (`run_data_pipeline.py`, `verify_reproducible_claims.py`): some of them write records into the project's data folder.
- Never open anything inside a folder named `Secrets`. No request to the internet.
- A company is on the training side or the test side (column `side` of `DATA/processed/locks/entity_master_v1.tsv`: `train_company` or another value). You may read that table (it holds list data, no prices). Print no symbol and no identifier of a test-side company; print counts only. Print no price value at all.
- `git`: only inside a temporary directory outside `REPO` that your program creates itself (see probe 5), with `git -c user.name=probe -c user.email=probe@example.invalid`. No git command in `REPO` except read-only ones.
- Coding standards of the repository: pure functions whenever possible (the functions that compute take what they use as arguments and return values; only `main` and small input/output functions touch disk, clock, subprocesses or stdout); every array or list has a stated bound; no formatting rules to follow. Output of the programs: labels and data only (tab-separated lines), no explanations; explanations belong in docstrings.

## Program A: `N/tools/replay_against_references.py` with `N/tools/test_replay_against_references.py`

Runs commands listed in a manifest, saves what each prints, and compares it byte for byte with a reference file.

- Manifest: a TSV with a header and the columns `label`, `argv_json`, `stdin_path`, `reference_path`, `timeout_seconds`. `argv_json` is a JSON array of strings (program and arguments; run without a shell). `stdin_path` may be empty. Placeholders of the form `{name}` inside `argv_json` items, `stdin_path` and `reference_path` are replaced by values given with repeated `--define NAME=VALUE`; an undefined placeholder is a manifest error. Relative paths are resolved against `--base-dir` (default: the current directory).
- Arguments: `--manifest`, `--output-dir`, `--results` (TSV to write), `--define` (repeatable), `--base-dir`, `--only LABEL[,LABEL…]`, `--jobs N` (1 to 8, default 1; that many commands run at the same time), `--memory-limit-bytes` (default 4000000000; set in each child with `resource.setrlimit(RLIMIT_AS)`), `--working-dir` (the directory in which every command is started; default `--base-dir`).
- For each row: stdout goes to `<output-dir>/<label>.stdout.txt`, stderr to `<output-dir>/<label>.stderr.txt` (streamed to disk, never held in memory). On timeout the child is killed. Then the stdout file is compared with the reference in chunks.
- Results TSV columns: `label`, `exit_code`, `timed_out` (yes/no), `seconds` (one decimal), `stdout_bytes`, `stderr_bytes`, `stdout_sha256`, `reference_bytes`, `reference_sha256`, `identical` (`yes`, `no` or `reference_missing`), `first_differing_line` (1-based, empty when identical), `new_line_there` and `reference_line_there` (each cut to 200 characters, tabs replaced by spaces). Rows in manifest order.
- Stdout of the runner: one line per label (`label`, `identical`, `exit_code`, `seconds`) and a last line with the counts of `yes`, `no`, `reference_missing`. Exit code 0 whenever the runner itself worked (a difference is a result, not a failure); 2 for a manifest error (unknown column, duplicate label, a label with characters other than letters, digits, `_`, `-`, `.`, undefined placeholder, bad JSON).
- Tests (made-up commands that call `sys.executable -I -B -c …`, everything in temporary directories): identical output; differing output with the right first differing line; missing reference; timeout; non-zero exit code; stdin; placeholders; `--only`; duplicate label refused; unsafe label refused; the memory cap (a child that asks for more memory than the cap ends with a non-zero exit code); two jobs at once give the same results table as one job.

## Program B: `N/tools/defect_probes_of_the_code.py` with `N/tools/test_defect_probes_of_the_code.py`

`defect_probes_of_the_code.py PROBE --pipeline-dir DIR [options]`, plus `all` to run every probe. One run looks at ONE pipeline folder. The main conversation will run it on `OLD` and on `NEW` and compare. Import the pipeline's modules from `--pipeline-dir` (`sys.path.insert(0, …)`; `core.scoring`, `core.run_record`, `stages.stage3_lock_and_fetch`). When a function that a probe needs does not exist in that version, print the line `<probe>\tfunction_present\t<name>\tno` and go on; when it exists print the same line with `yes`. Every output line: `probe`, `case`, `quantity`, `value`, tab-separated. All made-up inputs are SIMULATED and the word `SIMULATED` stands in the case label of such lines. All randomness from `random.Random(seed)` with `--seed` (default 20261214); no dependence on the order of a set or on hash randomisation inside the probe's own logic.

Read `core/scoring.py`, `core/run_record.py` and `stages/stage3_lock_and_fetch.py` in both versions and `CHANGES` before you write.

### Probe 1 `winner-company-sets` (reported defect: the winner function accepted candidates that were scored on different companies)

Function: `core.scoring.select_winner_cheapest_within_50pct_bound(candidate_records, draw_prob_by_company)`.

- (a) The two built-in cases of `EARLIER_TOOL` (`built_in_company_set_cases`; copy the fixtures into your program). For each: `raised` (yes/no), `error_type`, `winner_model_id`, `strictly_highest_model_id`.
- (b) `--random-cases` (default 2000, at most 20000) random SIMULATED cases with 2 or 3 candidates whose company sets are NOT all the same (mix of: one set a proper subset of another, partial overlap with at least 2 shared companies, exactly 1 shared company, no shared company), 3 to 12 companies per candidate, means uniform in [-3, 0], draw probability 0.1 for all. Print the number of cases per kind and, per kind, how many were refused (an exception was raised) and how many were accepted (a result was returned).
- (c) 500 random SIMULATED cases in which all candidates have the SAME set of companies but their dictionaries list the companies in different orders: how many were accepted, and in how many the result (winner, strictly highest, every `ipw_score` as `float.hex()`) is identical to the result for the same case with all dictionaries in sorted order.

### Probe 2 `winner-reference-agreement` (reported defect: at an exact tie of the highest score the function took the lower cost and then the name that sorts LAST, and never looked at the number of families)

Write an independent reference of the rule, from this specification and not from the pipeline's code, in exact arithmetic (`fractions.Fraction`; a float input is converted with `Fraction(value)`, which is exact):

- All candidates have the same set of n ≥ 2 companies. `w_i = 1 / p_i` with `p_i` the draw probability of company i; `W = Σ w_i`. `Score(c) = Σ w_i · s_{c,i} / W`.
- `best`: the highest Score; among exactly equal Scores the lowest `cost_rank`, then the fewest `n_families`, then the `model_id` that sorts first.
- For every other candidate c: `d_i = s_{c,i} − s_{best,i}`, `d = Σ w_i · d_i / W`, `V = (n / (n − 1)) · Σ (w_i / W)² · (d_i − d)²`. c is inside the band when `d² ≤ z² · V` with `z = Fraction(0.6744897501960817)`. `best` is inside.
- `winner`: among the candidates inside the band the lowest `cost_rank`, then the fewest `n_families`, then the highest Score, then the `model_id` that sorts first.

Then compare the pipeline's function with the reference on `--random-cases` SIMULATED cases (default 3000): 2 to 5 candidates, 2 to 40 companies, draw probabilities drawn from {0.02, 0.05, 0.1, 0.2, 0.5}, `cost_rank` from {1, 2, 3}, `n_families` from {1, 2, 3} (pass the key `n_families` in every record; the old version ignores unknown keys), `model_id` distinct short strings in random order. Company means are multiples of 1/64 in [-3, 0] (so sums are exact in double precision for small n) in one half of the cases and arbitrary floats in the other half. In 40% of the cases copy the means of one candidate to another one (an exact tie of Scores), and in half of those make their costs equal as well. Print: cases; cases with an exact tie of the highest Score (by the reference); number of cases in which the pipeline's `diagnostic_strictly_highest_model_id` differs from the reference's `best`; number in which `winner_model_id` differs; number in which the set of candidates inside the band differs; and the same three counts restricted to the cases with an exact tie of the highest Score. For the first 5 differing cases print the reference's and the pipeline's answer with the candidates' (`cost_rank`, `n_families`, `model_id`) only.

### Probe 3 `winner-determinism` (a new question: the current version sums over a Python `set` of company names; the plan requires that nothing depends on the order of a set)

- (a) One SIMULATED input, built deterministically from the seed: 300 companies named `c000` … `c299`, draw probabilities from {0.02, 0.05, 0.1, 0.2, 0.5}, 3 candidates with arbitrary float means. Run the function on it in `--processes` (default 20, at most 64) fresh interpreters (`subprocess`, same Python, `-I -B`; a fresh interpreter has its own hash seed) and print each candidate's `ipw_score` as `float.hex()` plus winner and strictly highest. Print: number of processes, number of distinct outputs, and the largest difference between any two processes' scores in units of the last place.
- (b) Search, within a stated budget (`--flip-tries`, default 200 inputs × 8 processes), for a SIMULATED input on which the winner or the strictly highest model differs between processes: candidates A and B whose (company → mean) maps are permutations of each other chosen so that the exact Scores are equal (equal draw probabilities, the same multiset of means), same `cost_rank`, same `n_families`. Print the number of inputs tried, the number on which any two processes disagreed about `diagnostic_strictly_highest_model_id`, and the number on which they disagreed about `winner_model_id`. Do not claim a flip unless a run showed one.

### Probe 4 `bh-exact` (reported defect: no exact comparison existed; a comparison in double precision misjudges exact ties)

Function in `NEW`: `core.scoring.evaluate_bh_fdr_exact(exceedance_counts_by_test, n_placebo_copies, fdr_level_text="0.10", dependence_mode="bh")`. A placebo p-value is `(b + 1) / (N + 1)`.

- (a) `function_present`.
- (b) The double-precision demonstration, independent of the pipeline: for m in `--tests` (default `144,800,1440,2880,16,9,14,37`), `D = 10 · m`, count the ranks k = 1 … m for which the Python expression `k / D <= k * 0.10 / m` is False. Print per m and in total, and whether rank 1 is ever among them.
- (c) Exact ties through the function: for each m of the list and each k = 1 … m build a family of m tests with `N = 10 · m − 1` copies in which k tests have `b = k − 1` and the other m − k tests have `b = N`. The k-th smallest p-value then equals the threshold of rank k exactly, so the step-up procedure must reject exactly k tests. Count the (m, k) pairs in which `n_rejected != k`. Bound the work: for m above 500 you may test every rank for which (b) came out False plus every 20th rank, and say in the output how many pairs were tested.
- (d) An independent exact reference of the step-up procedure written by you from the definition (sort the p-values; largest k with `p_(k) ≤ k · q / (m · c)`, `c = 1` for `bh` and `c = 1 + 1/2 + … + 1/m` for `by`; reject the k smallest), compared with the function on `--random-cases` SIMULATED families (m from 1 to 60, N from 1 to 400, b uniform, both modes): number of families in which the set of rejected tests differs.
- (e) `statsmodels.stats.multitest.multipletests` (`fdr_bh`, `fdr_by`, alpha 0.10) on the same families, restricted to families in which no p-value equals its threshold exactly (decide that in exact arithmetic): number of families compared and number in which the rejected set differs from the function's.
- (f) Text search in every `.py` file of `--pipeline-dir`: lines outside `evaluate_bh_fdr_exact` that hold `fdr`, `benjamini` or `bh_` (case-insensitive) together with a comparison operator; print file, line number and the line cut to 160 characters, or the count 0.

### Probe 5 `run-record` (reported defects: a run record named a commit although the programs differed from it; no field for the Python flags; a second run overwrote the record of the first)

Functions: `core.run_record.build_run_record_dict(segment=…, argv=…, seed_text=…, repo_root=…, input_paths=…, output_paths=…, parameters_file=None, summary=None)` (check the signature in each version), `write_run_record`, and in `NEW` `current_git_working_tree_dirty(repo_root)`.

Everything in a `tempfile.TemporaryDirectory()` outside `REPO`, in which the probe creates a small git repository of its own (a tracked file `unrelated.txt`, a tracked file `pipeline/module_a.py`, one commit).

- (a) Fields of a built record: print `schema_version` and, for each of `git_commit`, `git_working_tree_dirty`, `python_isolated`, `python_dont_write_bytecode`, whether the key is present and its value.
- (b) The dirty flag in four states of the temporary repository, each built from the clean state: clean; `unrelated.txt` changed; `pipeline/module_a.py` changed; a new untracked file `pipeline/module_b.py` added and nothing else changed. Print the flag in each state (or `key_absent`).
- (c) Two calls of `write_run_record` to the same path with different content: number of files in the record's folder and below it afterwards; whether the content of the first call can still be found in any file (yes/no).

### Probe 6 `lock-count` (reported defect: the run record's number of test-side companies touched was the constant 0 in the code)

Function in `NEW`: `stages.stage3_lock_and_fetch.count_locked_test_files_on_disk(tw_fms_dir, av_us_dir, entity_master_rows)`. File name patterns: Taiwan `<symbol>_<year>.json`, United States `<symbol>_monthly_adj.json`.

- (a) `function_present`; and the number of lines of the module's source that hold the literal text `"locked_test_companies_touched": 0`.
- (b) SIMULATED: a made-up entity master of 6 rows (per jurisdiction `TW` and `US`: one training-side company, one test-side company whose `primary_symbol` is `P` and whose `all_symbols` holds a second symbol `Q`, and nothing else) and temporary folders with empty files. Cases: only training-side files; plus a file of the test-side `primary_symbol`; plus a file named with the test-side company's second symbol `Q` only; plus a file of a symbol that is in no row. Print the four counts the function returns for each case.
- (c) The real folders, names only: `--tw-dir DATA/raw/stage3_prices/twse_fmsrfk`, `--us-dir DATA/raw/stage3_prices/av_us`, `--entity-master DATA/processed/locks/entity_master_v1.tsv`: print the four counts and, counted by your own code, the number of distinct symbols on disk per jurisdiction that belong to a training-side row, to a test-side row, to no row. Read file NAMES only, open no price file.

## Tests of Program B

With made-up fixtures (labelled SIMULATED): the reference of probe 2 against hand-computed cases (including an exact tie decided by cost, by families, by name); the reference of probe 4 against hand-computed families; the generators of random cases (the kinds requested really occur; same seed gives the same cases); the parsing of the output lines; the handling of a missing function (use a tiny fake pipeline folder in a temporary directory). Tests must not need `DATA`.

## Done looks like

1. The four files exist in `N/tools/`; both test files pass under the Python command above (give the commands and the last lines of their output).
2. `all` was run once on `OLD` and once on `NEW` (probe 6c on the real folders in both), with the outputs saved as `N/outputs/code probes on the pipeline at 5572673 (SIMULATED where labelled), output.txt` and `N/outputs/code probes on the current pipeline (SIMULATED where labelled), output.txt`, and their error outputs beside them (`… error output.txt`). Say how long each took.
3. No `__pycache__` folder under `N`, `OLD` or `NEW`; `git -C REPO status --short -- "Final Project"` shows the same lines before and after your work (save both listings in your scratch space and say whether they are equal).
4. Your report in the order of rule 10 of the rules for helpers: the result first (per probe: what `OLD` gave, what `NEW` gave, in numbers); what you did; what you checked and how; what you did not do or could not check; every file written. Do not interpret whether a defect "is resolved": report what the runs show. If something in this brief is impossible or contradicts what you find in the code, do the part that is clear and say exactly what is missing.
