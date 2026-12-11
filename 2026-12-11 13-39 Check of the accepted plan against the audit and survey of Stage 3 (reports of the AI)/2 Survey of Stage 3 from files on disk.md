# Survey of Stage 3 from files on disk (report of the AI)

Written by the AI (Claude Fable 5.2, main conversation) on 2026-12-11 for the student. It is a report of mine, not a project record: untracked, never added to git unless the student orders it by name. Nothing in the project folder was changed for it. Every check below read files; none sent a request to a provider.

**What was surveyed.** The work that the other tool (Gemini 4 Neon in Antigravity) recorded in log entry 166 (2026-12-11 13:46:36 +0800) and committed as 833ef06: the locked split of companies, the calendar file, the training-side draws, and the first fetch of prices. "Project folder" means `Final Project/AI-designed Investment Models/`.

**What the survey cannot show.** What the student told the other tool is known to me only from that tool's log entries. A file's time shows when it was last written, not what ran before. A program that was changed after it ran cannot be read as it ran.

## 1. What holds (each decided by a program run, not by reading)

The program is `tools/replay_split_and_draws.py` in this folder (9 tests pass). Its outputs under both Python versions stand in `replays/`. Part A imports the pipeline's own pure functions and recomputes; part B counts in the files with code of its own.

| Check | Result | Set and unit |
| :- | :- | :- |
| The split file is what the committed rule gives for the frozen seed and parameters | 0 rows differ | 11,681 rows (companies) of `entity_master_v1.tsv`, compared in all 31 columns with the recomputed rows |
| The same under the system Python 3.10.12 (which the pipeline used) and the project Python 3.14.10 | 0 rows differ under both | the same 11,681 rows |
| Calendar file | 0 rows differ | 971 rows (months 1946-01 to 2026-11) |
| Order of all training-side companies for the draws | 0 rows differ | 9,344 rows |
| First batch sample | 0 rows differ | 375 rows |
| Hashes of the catalog before the split, the split file, the calendar file and the frozen parameters file | all four equal the values in `split_manifest_v1.json` | SHA-256 |
| Test-side count of every stratum is exactly 20% of the stratum, rounded half up in decimal arithmetic (my own code) | 0 strata deviate | 26 strata |
| Sizes | 9,344 training-side and 2,337 test-side companies; test share 0.200068 | of 11,681 companies |
| Smallest stratum; smallest test count; smallest training count | 163; 33; 130 | companies, over 26 strata |
| A company on both sides, or twice in the file, or with a third side | 0 | 11,681 rows |
| Folds: every stratum has all 5 folds, sizes differ by at most 1; no test-side row carries a fold | 0 strata fail; 0 rows | 26 strata; 2,337 test-side rows |
| Draw files hold training-side companies only | 0 rows on the test side | 9,344 + 375 rows |
| The batch of each stratum is the first ranks of that stratum's random order, and the recorded probability is batch count ÷ training count | 0 strata fail; 0 rows fail | 26 strata; 375 rows |
| Fetched companies are in the batch file and on the training side (measured from the names of the fetched files, not taken from the run record) | 17 of 17 | 8 Taiwan companies (123 files), 9 US companies (18 files) |
| Stage 3 requests in the download index | 165, all with HTTP status 200, from 13:33:38 to 13:45:21 +0800; every file named there exists | 147 to the Taiwan Stock Exchange, 18 to Alpha Vantage |
| Alpha Vantage API calls on 2026-12-11 | 23 (3 probes, 2 listing files, 18 in Stage 3), below the allowance of 25 | rows of the download index whose address holds `/query?` |
| Key in an address | 0 rows without `apikey=REDACTED` | the 23 Alpha Vantage API rows |
| Order of events | commit ff53bed 13:31:08 → lock files 13:32:06 → draws 13:32:46 → first price request 13:33:38 | file times and index times, +0800 |

So the lock came before any price, the split is reproducible from the committed inputs, and no test-side company was fetched.

## 2. Findings (gaps and deviations), each with its object

**S-1. The lock run left no run record, and it ended with an error.** `processed/run_records/` holds no `lock_splits_run_record.json`. The program as committed in ff53bed calls two helper functions with argument names they do not accept (`append_dataset_index_row(..., dataset_name=...)`, while `core/indexes.py` at ff53bed defines `append_dataset_index_row(index_path, row)`; likewise `build_run_record_dict`). The later commit 833ef06 replaced both calls (`git diff ff53bed 833ef06`), and the program file was last written at 13:32:28, 22 seconds after the lock files. The lock files cannot be written twice (the program refuses), so the run that wrote them is the one without a record. Consequence: the plan's rule "every run writes a run record" is not met for the most important run. The lock itself is sound (section 1). What I cannot see: the exact program text that ran at 13:32:06.

**S-2. Run records name a commit that does not hold the code that ran.** `draw_samples_run_record.json` and `fetch_batch_1_run_record.json` name commit ff53bed. The program was changed after that commit and before those runs, and the changed program was committed only at 13:47:23 (833ef06). The run record has no field that says "the working copy differed from the commit".

**S-3. The run record of the fetch describes the rerun, not the fetch.** `fetch_batch_1_run_record.json` (13:45:39) reports 0 requests: it is the record of the second run, which found every file present. The record of the run that sent the 165 requests was overwritten, because each stage writes one fixed file name. The download index still holds all 165 requests.

**S-4. "Test-side companies touched: 0" in the run record is a constant in the code**, not a count (`stage3_lock_and_fetch.py`, the summary of `run_fetch_batch_1`). My count from the file names is also 0 of 17, so the statement is true; the record does not prove it.

**S-5. The seed.** The seed text `20261211` stands in `gate1_parameters_v1.json`, the manifest and the ledger. The plan says the seed is recorded by the student (lines 84 and 123). The log holds neither `20261211` nor `master_seed` (text search, 0 matches). I found no sign that several seeds were tried (one set of lock files, one time); files cannot prove that none was.

**S-6. The recorded weights hold for the full batch only.** `stage3_batch1_train_sample.tsv` records for every company the probability (batch count ÷ training count of its stratum) and its inverse as weight. Fetched so far are 2 of 60 companies in each of the 4 Taiwan strata, 8 of 30 in the US very-complete stratum, and 1 of 5 in one US exploration stratum. For those 17 companies the right weight is training count ÷ fetched count. Measured against that, the recorded weights are too small by a factor of 30 (Taiwan), 3.75 (US very complete) and 5 (the exploration stratum): relative to each other they are off by up to a factor of 8.0. A weighted mean over what is on disk today, taken with the recorded weights, would give Taiwan one eighth of its share. 20 of the 26 strata have no fetched company; the 6 strata with one hold 3,906 of the 9,344 training-side companies. Needed: weights computed from the companies actually used at the time of each analysis, and a statement about the frame only for strata that have data.

**S-7. Batch sizes below the plan's minimum.** 21 of the 26 strata get 5 companies each (105 companies). The plan's minimum per sampled stratum is 30 (`n_min`, line 351; G1-24 keeps 30). With 5 companies, a one-sided test at 5% finds a gain with probability 0.80 only if the gain is about 1.11 spreads between companies by the plan's normal formula ((1.6449 + 0.8416) ÷ √5); the exact t-test needs 1.36 (file 3, section 5.2). So these 21 strata can show coverage and feasibility, not gains. The other tool's own record says so in part (its "drastic adaptation" note).

**S-8. The plan file does not hold what Gate 1 changed.** The plan on disk still has the approved hash (b014716a…). In force by `gate1_parameters_v1.json` and log entries 161 to 166, but not in the plan: the three-tier deflation (the plan's G1-21 options were others), the batch design of S-7, lock files as `.tsv` (the plan names `.parquet`), the sample file names, the seed. The plan's first lines still say "proposed" and name the third version as in force. A reader of the plan alone gets a different design from the one that ran.

**S-9. Strata for models use today's listing data.** `model_stratum_id_2018` and `model_stratum_id_2022` are built from the exchange group and the filer status as the lists show them in 2026, plus the listing year and the first tagged fiscal year. The plan (line 98) wants only facts valid on or before the cutoff. The listing year and first fiscal year meet that; exchange group and filer status are not shown to.

**S-10. Calendar flags.** Checked against sources (section 4 of file 3): the Taiwan price limit changed from 7% to 10% on 2015-06-01 (flag correct); M1 was redefined beginning with May 2020 (flag correct). `asc842_regime` switches at 2019-01 for every company; the standard applied to public companies for fiscal years beginning after 2018-12-15, so a company whose fiscal year starts later adopted later, and some filers were allowed later dates. A calendar flag is an approximation; the exact marker is per company and fiscal year. Two changes have no flag: Taiwan's down-limit was halved to 3.5% for two weeks of October 2008 (known to me from a search summary only), which bounds the lowest price of that month for every Taiwan stock; and on 2026-07-28 the Federal Reserve changed where retirement balances are netted inside M2, back to the start of each series (read on the Federal Reserve's page). File 3, sections 4 and 5.15, has the sources.

**S-11. The pipeline ran under Python 3.10.12** (`python_version` in the run records), the plan names 3.14.10. For the split and the draws the result is the same under both (section 1).

**S-12. Price fields.** In the 9 fetched US training-side companies, Alpha Vantage's `close` is as traded (at 5 of 6 split events the ratio of close to adjusted close jumps by about the split factor) and `adjusted close` also removes dividends (in 1 of 5 companies without a split that ratio moves; the 9 companies have 156 months with a dividend). The plan defines `adj_high`, `adj_low` and the anchor as split-adjusted only (lines 46 and 590). No program builds entries yet. If a later program took Alpha Vantage's `adjusted close` as the anchor, the predicted quantity m would carry all dividends paid from the anchor month to the end of the data, not only those inside the holding period: a bias that grows with the distance to 2026 and uses the future. A test with a planted dividend would catch it.

**S-13. Months whose highest and lowest price are equal:** 0 of 1,428 Taiwan rows and 0 of 2,140 US rows (training side, fetched so far). Such a month gives w = 0, where some densities give probability density 0 and the score minus infinity. No rule for that case stands in the plan or the parameters.

## 3. Waiting or periodic checks

The other tool had finished when this survey ran (no pipeline process, last commit 13:47:23), so no monitor loop was started. A new survey is worth running when the next fetch day or the alignment stage is done; the two tools above take the paths as arguments and can be run again as they are.
