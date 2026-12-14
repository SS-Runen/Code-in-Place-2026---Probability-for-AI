# Brief 2 for `program-writer`: probes of the pipeline's data files

Written by the main conversation (Claude Fable 5.2) on 2026-12-14. You see nothing of that conversation; everything you need is here or in the files named here.

## Paths

- `REPO` = `/home/joachim/Documents/GitHub/Code-in-Place-2026---Probability-for-AI`
- `N` = `REPO/2026-12-14 08-00 Review of the pipeline as it stands and of the defects found on 2026-12-11 (report of the AI)` (the only folder of the repository you may write into: `N/tools/` for the program and its tests, `N/outputs/` for saved outputs). Another helper writes other files into `N/tools/` at the same time: create only the two files named below and touch no other file there.
- `OLD` = `/tmp/claude-1000/s/201488495666/scratchpad/project_at_5572673/Final Project/AI-designed Investment Models/Data pipeline` (the pipeline's programs at git commit 5572673; a copy, read-only)
- `NEW` = `/tmp/claude-1000/s/201488495666/scratchpad/project_at_HEAD/Final Project/AI-designed Investment Models/Data pipeline` (the same at the current commit; a copy, read-only)
- `DATA` = `REPO/Final Project/AI-designed Investment Models/Data Downloads/Pipeline data` (real data, read-only)
  - `DATA/processed/locks/entity_master_v1.tsv`: 11,681 companies, one row each. Columns used here: `entity_id`, `jurisdiction_exchange` (`TW` or `US`), `primary_symbol`, `sec_cik`, `sec_tagged_reporter`, `domestic_vs_foreign_filer`, `xbrl_n_fys`, `anchor_ge80_count`, `anchor_ge90_count`, `is_very_complete_v1`, `sampling_stratum_id`, `side` (`train_company` or another value), list data only.
  - `DATA/processed/stage3_batch1_train_sample.tsv`: the 375 training-side companies of the first batch. Columns: `batch1_priority_rank`, `entity_id`, `jurisdiction_exchange`, `primary_symbol`, `sampling_stratum_id`, `side`, `stratum_train_n`, `stratum_draw_rank`, `batch1_role`, `stratum_batch1_n`, `draw_probability`, `ipw_weight` and others.
  - `DATA/raw/stage3_prices/av_us/<SYMBOL>_monthly_adj.json` and `<SYMBOL>_splits.json` (9 companies), `DATA/raw/stage3_prices/twse_fmsrfk/<SYMBOL>_<YEAR>.json` (123 files of 8 companies): price files of training-side companies.
  - `DATA/raw/stage2_measures/`: economy-level series (no company data).
  - `DATA/raw/sec_bulk/submissions.zip` (1.58 GB): filing histories from the SEC, one member `CIK##########.json` per company (further members named `…-submissions-###.json` hold older filings).
  - `DATA/Download index.tsv`: one row per request that the pipeline sent.
- Python: `~/Downloads/python_venv/.venv-3.14/bin/python -I -B`, every run under `ulimit -v 4000000` and `timeout`. numpy 2.5.4 and scipy 1.18.1 are installed there.
- Scratch space for your own trials: `/tmp/claude-1000/s/201488495666/scratchpad/brief_2/` (create it).

## Background

On 2026-12-11 the main conversation reported findings about data that the pipeline had written (weights of a sample, a benchmark of deflation methods, price fields, strata). Another AI tool then changed programs and documents and says the findings are resolved. The student ordered a check of two things for every finding: was it real (can its numbers be reproduced from the files), and is it gone. Your program is the instrument for the findings that live in data files. It must be reusable: every path is an argument, so the same probes can be run again when more data has been fetched.

## Limits (in addition to the rule files you already have)

- Write nothing inside `REPO/Final Project/`. Import pipeline modules only from `OLD` or `NEW` (`--pipeline-dir`), never from `REPO/Final Project/...`. Run no pipeline command (`run_data_pipeline.py`, `verify_reproducible_claims.py`): some of them write records into the project's data folder. You may read `NEW/verify_reproducible_claims.py` to see how the pipeline parses the raw files.
- Never open anything inside a folder named `Secrets`. No request to the internet.
- **Print no price value** (no high, low, close, adjusted close, volume, dividend amount, split factor) and write none into any file. Print counts, shares of rows, and the bins described below. Values of economy-level series (price indexes of countries) and statistics of them may be printed.
- **Test side.** The entity master holds both sides; reading it is bookkeeping. Print no symbol and no identifier of a test-side company. The price folders hold training-side companies only; if your program finds a file there whose symbol belongs to a test-side row, it must not open that file: count it and go on. Probe 4 below reads filing histories (forms and dates, no values); it reports its counts for training-side companies and for all companies separately, as counts only.
- **Keys.** The download index holds addresses in which keys were replaced by the text `REDACTED`. Print no address and no part of one; print counts only.
- Bounded memory: read `submissions.zip` member by member (`zipfile`), never the whole archive; stream the TSV files row by row where a full list is not needed; state the largest list each function builds.
- Coding standards of the repository: pure functions whenever possible (functions that compute take what they use as arguments and return values; only `main` and small input/output functions touch disk or stdout); no formatting rules to follow. Output: labels and data only (tab-separated lines `probe`, `case`, `quantity`, `value`), no explanations; explanations belong in docstrings.

## The program: `N/tools/defect_probes_of_the_data.py` with `N/tools/test_defect_probes_of_the_data.py`

`defect_probes_of_the_data.py PROBE [paths as arguments] [--pipeline-dir DIR]`, plus `all`. Where a probe calls a function of the pipeline and that function does not exist in the given version, print `<probe>\tfunction_present\t<name>\tno` and go on.

### Probe 1 `realized-weights` (finding S-6: the weights recorded in the sample file hold only when the whole batch has data; 17 of 375 companies have data)

Arguments: `--entity-master`, `--sample`, `--tw-dir`, `--us-dir`, `--pipeline-dir`.

- The companies with data: the distinct symbols in the file names of the two price folders (`<SYMBOL>_<YEAR>.json`; `<SYMBOL>_monthly_adj.json`), mapped to rows of the entity master by `jurisdiction_exchange` and `primary_symbol`.
- By your own code, per `sampling_stratum_id`: `R` = training-side companies of the stratum in the entity master; `n` = rows of the stratum in the sample file; `f` = companies of the stratum with data; the recorded weight of the sample file (`ipw_weight`; say whether it equals `R / n` for every row, and whether it equals `stratum_train_n / stratum_batch1_n`); the weight that makes the `f` companies stand for the `R` (`R / f`); the factor between the two (`n / f`).
- Print one block of lines per stratum that has data (`R`, `n`, `f`, recorded weight, `R / f`, factor), then: number of strata in the sample file by `n` (how many strata have 5, 30, 60 … rows); number of strata with data and without; training-side companies in the strata with data and in all strata; the largest factor divided by the smallest; and the share of the total weight that the Taiwan companies with data carry among all companies with data, once with the recorded weights and once with `R / f`.
- Is the set of companies with data, in each stratum, exactly the first `f` rows of that stratum when the sample rows are ordered by `stratum_draw_rank`? And when ordered by `batch1_priority_rank`? Print yes or no per stratum for both orders.
- If `core.scoring.compute_realized_stratum_ipw_weights` exists in `--pipeline-dir`: call it with the entity ids of the companies with data and the entity master rows (`side="train_company"`, `weight_basis="train"` and `"frame"`), and print the largest absolute difference between its weights and yours (for `"frame"`: stratum size in the whole entity master divided by `f`), plus its `covered_strata` count, `missing_strata` count and `is_partial_frame`.
- Text search over every `.py` file of `--pipeline-dir`: number of lines that hold `ipw_weight` or `draw_probability` (print file, line number, line cut to 160 characters), so that a reader sees which programs read the recorded columns.

### Probe 2 `very-complete-and-training-share` (findings 5.11 and 5.12)

Argument: `--entity-master`. Counts of companies only.

- Rows; rows with `is_very_complete_v1` equal to `yes` (print the distinct values of that column with counts first); rows that satisfy `sec_tagged_reporter == 'yes' and anchor_ge80_count >= 9 and xbrl_n_fys >= 5`; rows where that rule and the column disagree; rows with `sec_tagged_reporter == 'yes' and anchor_ge90_count == 12`; rows with `sec_tagged_reporter == 'yes' and anchor_ge90_count >= 11`.
- Per `sampling_stratum_id`: size, training-side count, training share; then the smallest and largest training share over the strata (6 decimals), the number of strata, and `largest share / smallest share − 1` in percent (4 decimals). Also, in exact decimal arithmetic, the number of strata whose test-side count is not `stratum size × 0.2` rounded half up.

### Probe 3 `price-fields` (findings S-12 and S-13: which price field is adjusted for what; months whose highest and lowest price are equal)

Arguments: `--us-dir`, `--tw-dir`, `--entity-master`, `--window-end` (default `2026-11`). Find the structure of the files by reading `NEW/verify_reproducible_claims.py` (function `audit_stage3_checkpoint2_fetches`) and the keys of one file. Counts and bins only.

- United States: files; companies; monthly rows; rows whose month lies after `--window-end`; rows whose highest price equals the lowest; rows with a dividend amount above 0; number of split events in the `_splits.json` files; companies with at least one split event and companies with none.
- For every split event whose effective month and the month before it are both in the monthly series: let `r(t) = close(t) / adjusted close(t)`; compute `q = (r(month before) / r(effective month)) / split factor`. Print how many events have `q` within 5% of 1, within 20% of 1 but not 5%, and outside; and how many events could not be evaluated, with the reason as a label (no month before, no such month in the series, factor not readable). Then the same with the inverse reading (`q' = (r(effective month) / r(month before)) / split factor`), so that the direction is not assumed.
- For the companies without a split event: number of companies in which `r(t)` is not constant over the months (largest `r` divided by smallest `r`, minus 1, above 1e-6), and for those companies the number of months with a dividend above 0.
- Taiwan: files; companies; monthly rows; rows whose highest price equals the lowest.

### Probe 4 `filer-status-drift` (finding S-9: the strata that models use take the company's filer status from the lists of 2026; the plan wants only facts valid at the cutoff)

Arguments: `--entity-master`, `--submissions-zip`, `--cutoffs` (default `2018-12,2022-12`), `--max-members` (optional bound for trials).

The other tool's count, which you reproduce first: for every company of the entity master with a `sec_cik` and `domestic_vs_foreign_filer` in {`domestic`, `foreign`, `mixed_domestic_foreign`}, read the member `CIK<cik padded to 10 digits>.json`, take `filings.recent.form` and `filings.recent.filingDate`, and classify the forms filed up to and including each cutoff month: `domestic` if any of {10-K, 10-Q, 10-K/A, 10-Q/A} and none of {20-F, 40-F, 6-K, 20-F/A, 40-F/A}; `foreign` if the reverse; `mixed_domestic_foreign` if both; no status if neither. Print, per cutoff, for all companies and for training-side companies separately: companies read; companies with a status at the cutoff; companies whose status at the cutoff differs from the column of the entity master; that share in percent (2 decimals).

Then, because `filings.recent` holds only the latest filings of a company, a second count that also reads the members `CIK##########-submissions-###.json` (their top level holds `form` and `filingDate` lists): the same quantities, plus the number of companies for which older members existed. Say in the output which count is which (`recent_only`, `with_older_members`).

### Probe 5 `deflation-tier2` (findings 5.14: the error of the chosen deflation method was written as constants; the error range of the tier used for Taiwan was stated too narrowly)

Arguments: `--stage2-raw-dir`, `--pipeline-dir`. Economy-level series only.

- Call `core.deflation_stability.run_full_g1_21_empirical_audit(stage2_raw_dir)` of the given version (read the function first to learn the structure of what it returns). For every currency in the result print: whether the entry `methods["tier2_imf_cpi_loglin_error_vs_bis"]` exists and its `std_12m_pct`; and for `methods["method2ab_local_cpi_fixed_2025_anchor"]`: `std_1m_pct`, `std_12m_pct`, `std_60m_pct`, `peak_to_trough_pct`, `jan_jump_ratio` (full precision) and whether the keys `benchmark_scope` and `note` exist.
- Summary: number of currencies; number with a tier-2 value; smallest, first quartile, median, third quartile, largest of the tier-2 `std_12m_pct` (say which quantile method) with the currencies of the smallest and the largest; whether `TWD` has a tier-2 value; the number of currencies whose tier-2 value lies inside [0.59, 0.83].
- In the source of `core/deflation_stability.py` of the given version: the number of lines inside `run_full_g1_21_empirical_audit` that assign a literal `0.0` to one of the keys `std_1m_pct`, `std_12m_pct`, `std_60m_pct`, `peak_to_trough_pct`.

### Probe 6 `download-index` (statements of the survey: 165 requests of the first fetch, 23 calls to one provider's API on 2026-12-11, no key in an address)

Argument: `--download-index`. Read the header first. Counts only, no address.

- Rows; rows per calendar day of the time column; the first and the last time.
- Rows whose address holds `alphavantage.co/query?`: count per day; how many of them hold `apikey=REDACTED`; how many hold `apikey=` followed by anything else (count only).
- Rows from `2026-12-11 13:33:00` on (the first fetch of prices): count; count per host (host name only); counts per HTTP status; number of those rows whose saved file (the path column) does not exist on disk.

## Tests

With made-up fixtures labelled SIMULATED, in temporary directories: every pure function (the weights of probe 1 on a made-up sample with a hand-computed answer; the prefix check; the rule of probe 2 and the half-up rounding; the split bins of probe 3 on made-up monthly rows with a planted split and a planted dividend; the classification of forms of probe 4 with a made-up zip of three companies including one with an older member; the quantiles of probe 5; the counts of probe 6 on a made-up index that holds one unredacted key, which the test must show is counted and never printed). Tests must not need `DATA`.

## Done looks like

1. The two files exist in `N/tools/`; the tests pass under the Python command above (give the command and the last lines of the output).
2. `all` was run on the real paths, once with `--pipeline-dir OLD` and once with `--pipeline-dir NEW`, outputs saved as `N/outputs/data probes with the pipeline at 5572673, output.txt` and `N/outputs/data probes with the current pipeline, output.txt`, their error outputs beside them (`… error output.txt`). If probe 4 takes long, run it once and say so; give the time each probe took.
3. No `__pycache__` folder under `N`, `OLD`, `NEW` or `DATA`; `git -C REPO status --short -- "Final Project"` shows the same lines before and after your work (save both listings in your scratch space and say whether they are equal).
4. Your report in the order of rule 10 of the rules for helpers: the result first (every number with the set it is counted in and its unit); what you did; what you checked and how, with the commands; what you did not do or could not check; every file written. Do not judge whether a finding "is resolved": report what the files show. If something in this brief is impossible or contradicts what you find, do the part that is clear and say exactly what is missing.
