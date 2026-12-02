# Work in progress: methods, running jobs and how to go on

Written by the AI (Claude Fable 5.2), on the student's order of 2026-11-25 21:34 (decision record, entry 208). Purpose: after a shutdown, anyone (the student, this AI in a new session, another AI) can see from this file and from the files it names what was being done, by which method, and how to go on. It is brought up to date at every step; the time of the last update is on the next line. Statements about counts are taken from the named files, not from memory.

**Last update: 2026-11-25 23:37**

## 1. How to find the state without this file

- What was ordered and decided: `AI use and decision record.md` (the last entries first).
- What every file is: `File index.md`; where things go: `Folder guide.md`.
- What each tool does: the text at the top of each script in `General tools/`.
- Every download and deletion: `Data downloads/Download manifest.md`, `Data downloads/Deleted files.tsv`.
- Python for every command below: `/home/joachim/Downloads/python_venv/.venv-3.14/bin/python -I -B`, started in the variant's folder, under `ulimit -v` (3,000,000 to 4,000,000).

## 2. Jobs that run in the background

A job that was cut off leaves its output tables as far as they got. How to tell whether a job still runs: `pgrep -f <script name>`.

### 2.1 Text search for profit (order of 19:52, entries 189, 197, 199)

- **Started** 20:12. **Command:** `"General tools/search_filing_text_for_profit.py" run --picks "Processed data/Company profit/Text search/reports to read.tsv" --results "Processed data/Company profit/Text search/results.tsv" --contact-file "Keys (never commit)/sec contact header.txt" --delete-after-reading`
- **Definition used (the student's, entry 190):** "Define profit for a period as profits after all deductions for the period are applied." The AI's reading and the nine methods: `Measures catalogue.md`, section 2.3.
- **Method:** for each of 2,533 companies without a tagged profit, up to four reports in a fixed order (table `Processed data/Company profit/Text search/reports to read.tsv`, column `rank`); each is fetched through the download gate, its text cut into rows, searched for a row that begins with a name of the bottom line and holds a number; the fetched file is deleted through the gate. One row per company is added to `Processed data/Company profit/Text search/results.tsv`.
- **To go on after a stop:** start the same command again. Companies that already have a row are skipped. Nothing is replaced.
- **Rule while it runs:** no other fetch through the gate. The gate names its waiting folder by the second, and two fetches in one second make one fail (entry 199).
- **State at 21:47:** 1,845 of 2,533 companies have a row.
- **State at 22:24 (check ordered by the student, entries 225 and 226):** 2,506 of 2,533 have a row; the job runs. At 22:22 (2,467 rows): bottom line found 2,198; none found 256; not fetched 13 (11 by the gate's "File exists" collision of the job's own fetches, 1 server error 502, 1 stopped at 80 MB).
- **ENDED at 22:26 (exit code 0).** Its last line: companies with a bottom line found 2,236; none found in the reports read 287; no report could be read 10; together 2,533. The steps under "After it ends" are not started. The gate is free.
- **What "found" means, and its weakness (entry 226):** a row begins with a name of the bottom line and holds a number; no value per period is extracted. The rule also takes rows such as "Net Profits Royalties", "net profits interest", "per unit", "before other items", percentages, discontinued operations. A stricter test on the kept rows passes 1,997 of 2,217; of the other 220, 24 were read (keyed hash "strict 22:24|" + company number): 22 real, 2 doubtful. The reports are deleted; only the up to four kept rows can be read without fetching again.
- **500 empty waiting folders** stand in `Data downloads/_incoming/`; left by the gate; not deleted.
- **FOLLOW-UP DONE at 22:41 (entries 229, 230):** steps 1, 2, 3 (both parts), 5 and 6 below are carried out; step 4 (the 1,800 unread asset-backed issuers) is put to the student. Result and limits: `Profit text search results.md`; check: `Checks/check_profit_text_search.py`. Tables: `Processed data/Company profit/Text search/companies by class.tsv`, `Processed data/Company profit/Text search/companies with no profit found (list only, nothing was cut).tsv`, `Processed data/Company profit/Text search/results of the second fetch.tsv`; my reading: `Ad hoc/2026-11-25 Profit search/judgements after reading.tsv`. Left undone: 3 companies not settled, 2 reports over 80 MB unread, 255 not opened one by one, no profit values read out of the text, the search tool's missed names not added to its rule. The gate is free; `Data downloads/SEC filings/` is empty.
- **After it ends (the steps as planned; see the line above for their state):**
  1. Count `Processed data/Company profit/Text search/results.tsv` by group and outcome.
  2. Fetch again the reports whose outcome begins "not fetched".
  3. (Added 22:25, entry 226.) Read the kept rows of every "found" company that fails the stricter test (220 at 22:24) and mark each as real bottom line or doubtful; fetch a doubtful one again only if its kept rows cannot settle it. When fetching again (step 2), wait until the clock's second has changed since the last fetch, since 1.1 seconds from start to start did not prevent collisions.
  3. Read every company with "no bottom line found" one by one (entry 201 names doubtful kinds: partnerships, royalty trusts, small companies) and widen the search words if they were missed.
  4. Decide about the 1,800 asset-backed issuers that were not read (only a sample of 30 is in the run).
  5. Write the list of companies left out, as a list only; the list of companies is not cut and the master split is not made again (entry 191).
  6. Write the results document with a check script and a planted-error run.

### 2.3 Reading one report of each company whose tags lack total assets, equity or cash from operations (student's order "Read them first", entry 233)

- **Started** 23:01 in the background. **Command:** `"Ad hoc/2026-11-25 Essential items/read_reports_for_items.py" --picks "Ad hoc/2026-11-25 Essential items/reports of the companies to read.tsv" --out "Ad hoc/2026-11-25 Essential items/items in the text of the reports read.tsv" --contact-file "Keys (never commit)/sec contact header.txt"`
- **Method:** 255 companies (`Ad hoc/2026-11-25 Essential items/companies to read.tsv`); one report each (latest annual report, else latest 10-Q); fetched through the gate three seconds apart, searched for rows that begin with a name of total assets, equity or cash from operations, deleted through the gate. One row per company is added to the output table.
- **To go on after a stop:** start the same command again; companies with a row are skipped; nothing is replaced. A file left in `Data downloads/SEC filings/` by a stop is deleted through the gate (`retire --yes-delete --reason`).
- **Rule while it runs:** no other fetch through the gate.
- **After it ends:** count per item found or not; read the rows of every company where an item was not found and judge it; write the judgements; add the result to `Essential items by company.md` with checked numbers; put to the student which companies, if any, meet their rule for leaving out. The list of companies left out is not changed without the student's ruling.

### 2.4 Reading one report of each of 971 companies for capital expenditure (student's order of 23:02, entry 234)

- **Job 2.3 ended** before 23:19 (all 255 companies have a row); its evaluation is the next step.
- **Started** 23:19 in the background. **Command:** `"Ad hoc/2026-11-25 Essential items/read_reports_for_items.py" --items capex --picks "Ad hoc/2026-11-25 Essential items/reports of the companies to read for capital expenditure.tsv" --out "Ad hoc/2026-11-25 Essential items/capital expenditure in the text of the reports read.tsv" --contact-file "Keys (never commit)/sec contact header.txt"`
- **Who is read** (`Ad hoc/2026-11-25 Essential items/companies to read for capital expenditure.tsv`): companies that stay, have tagged facts and no cash paid for physical assets under a wide net of tags (`Processed data/Essential items/physical assets and capital expenditure by company.tsv`): 599 with physical assets tagged, 215 with depreciation only, 157 with neither but with revenue in an industry that usually needs physical assets (the AI's list of industry codes, written in the list's making; sizes from `Processed data/Essential items/size by company.tsv`).
- **To go on after a stop:** the same command; companies with a row are skipped. A file left in `Data downloads/SEC filings/` is deleted through the gate.
- **Rule while it runs:** no other fetch through the gate. It will take about an hour or more.
- **After it ends:** classes of capital expenditure: tag; stated in the text (value not read); zero set (no physical assets in tags or text, or never any revenue, or an industry that needs none); doubtful (physical assets or depreciation and no cash paid for them in tags or text). The student ordered doubtful ones removed (entry 234): they go on the list of companies left out, as a list.
- **Rule on revenue (entries 238, 240, 241):** companies with no revenue and no legitimate reason are dropped; a company before its first sale is kept (student, 23:22). Nobody is dropped under it so far: every kind of company without a revenue tag has a named reason; which ordinary companies are before their first sale and which use another tag was not read.

### 2.5 Revenue under a wide net of tags (student's orders of 23:23 and 23:28, entries 242, 243, 245)

- **Running since 23:28** in the background, about 4 minutes, reads only the facts file. **Command:** `"General tools/find_revenue.py"` (writes `Processed data/Essential items/revenue by company.tsv`; refuses to replace it without `--overwrite`).
- **DONE at 23:37 (entry 248): the corrected table is checked and the two faulty files below are deleted.** Earlier text: **A faulty first run** is moved aside: `Processed data/Essential items/revenue by company (first run 23.27, wrong, the skip rule dropped tags that hold the word Tax).tsv` and `Ad hoc/2026-11-25 Essential items/companies to read for revenue (first list 23.27, wrong, built on the wrong scan).tsv`. The student ordered them replaced (entry 243): delete both once the corrected table is checked (check: Apple, company number 320193, and three companies with large sales must show revenue), and note the deletion in the decision record and the file index.
- **After it ends:** classes per company: revenue under a tag; no revenue but interest income or gains; the company states revenue of zero; no income line of any kind. Write the list of the last class to `Ad hoc/2026-11-25 Essential items/companies to read for revenue.tsv`, pick one report each, and read them for a revenue line when the gate is free (after job 2.4), with a revenue pattern added to `Ad hoc/2026-11-25 Essential items/read_reports_for_items.py`. Rules (entries 238, 240, 242): removed only if no revenue can be found or worked out and no legitimate reason holds; a company before its first sale is kept.
- **Queue for the gate after 2.4:** (1) the revenue reading; (2) a further pass for the 99 companies with an item still not found and the 19 reports not fetched in job 2.3 (look for the sentence that a statement of cash flows is not required; the main document only for reports over 80 MB).
- **A source for tags** (entry 245): member pre.txt of `Data downloads/SEC financial statement data sets/2026q3.zip` gives the tag of every line of every statement of that quarter; an income statement whose first line is an expense has no revenue line.

### 2.6 SEC statement files of all quarters (student's order of 23:31, entries 246 and 247) — ENDED 23:58 on 2026-11-25; joined per company at 00:06 on 2026-11-26 (entry 251)

- **Command:** `"General tools/extract_from_statement_files.py" run-all --contact-file "Keys (never commit)/sec contact header.txt" --delete-after-reading`
- **What it does:** for each quarter 2010q1 to 2026q2 without output: fetch the file through the gate, extract by label (see the script's text), delete the file through the gate. Outputs per quarter in `Processed data/Statement files/`: `filings <quarter>.tsv`, `labelled items <quarter>.tsv.gz`, `first lines of income statements <quarter>.tsv`, `tags by class <quarter>.tsv`.
- **To go on after a stop:** the same command; finished quarters are skipped; unfinished outputs of a quarter are moved aside under a name that says so. A statement file left in `Data downloads/SEC financial statement data sets/` other than `2026q3.zip` is deleted through the gate.
- **Rule while it runs:** no other fetch through the gate.
- **JOB 2.4 WAS STOPPED at 23:35** at 243 of 971 companies (entry 247). It can be continued with its command of section 2.4 (rows are skipped), but first the list of companies to read is to be made anew from the statement files.
- **State at 00:06 on 2026-11-26 (entry 251):** all 67 quarters (2010q1 to 2026q3) have their four outputs; the run printed "quarters extracted | 65 | failed | 0"; no statement file is left on disk except `Data downloads/SEC financial statement data sets/2026q3.zip`. Step 1 below is done: `"General tools/join_statement_files.py"` (no arguments; refuses if an output exists; about 2.5 minutes; test `General tools/test_join_statement_files.py`, 14 tests) wrote `Processed data/Statement files joined/` with `items by company.tsv`, `states by company.tsv` and `further registrants matched by name.tsv`. A first run with a looser name rule tied some names wrongly and is kept as `Processed data/Statement files joined, first run 00.00 (superseded, some subsidiary names tied wrongly)/`. Step 2 was done before (entry 248). Steps 3 and 4 are open. **Found:** of the 19,233 companies that stay, 17,208 are in a statement file and 2,025 are in none; of those 2,025, 2,013 also have no tagged facts, so no value of any item is on disk for them (counts printed by a scratch calculation, not yet in a checked document). **Not reconciled:** grouping by the column `tags_in_the_file` gives 17,075 staying companies with tagged facts and 2,158 without, against 17,085 and 2,148 in `Essential items by company.md`.
- **After it ends:**
  1. Join the quarters per company (co-registrant names matched to company numbers among the further registrants of the filing); per company and item: found under a standard tag, under a company-made tag, as co-registrant, or not.
  2. Check the corrected revenue table (`Processed data/Essential items/revenue by company.tsv`), then delete the faulty table and list (student's order, entry 243).
  3. Make anew the lists of companies to read in report text: for capital expenditure, for revenue, and the further pass for total assets, equity and cash from operations; read them (gate).
  4. Classes and lists under the student's rules (entries 231, 234, 238, 240, 242): capital expenditure zero or doubtful; revenue; companies left out, as a list. Update `Essential items by company.md` and its check.

### 2.7 Values from the text of one report for each of 2,013 companies (student's order "Read values from text", entries 252 to 254) — FIRST RUN ENDED 01:53, ITS PICKS NOT USABLE (entry 256); READER CORRECTED; SECOND RUN ENDED 03:42 on 2026-11-26; PICKS MADE, FRESH SAMPLE READ, RESULT IN `Values from report text.md` (entry 258)

- **State at 03:45 (read this first; the bullets below are older and kept for the record):** the second run read all 2,013 reports; no job is running. Picks: `Processed data/Values from report text/chosen values.tsv` (16,361 picks, 2,011 companies). Fresh sample of 15: 7 companies with at least one pick judged wrong; 0 of 77 picks near a balance sheet that balances judged wrong, 8 of 30 other statement picks, 2 of 13 share counts. Numbers and limits: `Values from report text.md`, checked by `Checks/check_values_from_report_text.py` (28 checks). **Nothing was decided on the picks: which are used (for example only those near a balance sheet that balances, 1,068 companies with all four core items), whether a larger sample is read, whether more reports per company are read, is the student's to decide.** The reader was not changed after the fresh sample; if it is changed, the sample no longer describes the table and a new one is needed.

- **State at 02:01 (read this first; the bullets below it are of the first run and are kept for the record):** the first run read all 2,013 reports (one after a retry with the new flag `--retry-not-fetched`). A keyed sample of 10 companies read against the reports showed every pick right for only 3 (entry 256: wrong scale, numbers of running text, wrong line, wrong column, currency not kept, rows missed). The reader was corrected (entry 257; 44 tests) and tried twice on the same 10 reports. The first run's three tables and the tries are kept in `Processed data/Values from report text/` under names that say so. The second run uses the same command as below and writes `Processed data/Values from report text/candidate rows.tsv` and `Processed data/Values from report text/reports read.tsv` anew. No other fetch through the gate while it runs. If it stops: the same command goes on; add `--retry-not-fetched` at the end to try failed fetches again.
- **After the second run ends:** (1) `"General tools/read_values_from_report_text.py" choose`; (2) read a FRESH keyed sample (not the 10 of the tuning sample `Processed data/Values from report text/companies of the sample of 10.tsv`): change `SEED` in `Ad hoc/2026-11-26 Sample of values from text/print_sample.py` to a new text, say so in the log, and compare picks with report rows; report how many of the sampled companies have every pick right; (3) count per item how many of the 2,013 have a pick, and how many picks carry a mark of doubt (scale not stated, scales disagree, column uncertain, not near a balance sheet that balances); (4) put the numbers into a checked document with a check script; (5) the picks are pattern-based: they are not to be called values of the companies without the sample's error count beside them.

- **Who:** the 2,013 companies that stay, have no tagged facts and are in no statement file. List with the report to read for each: `Processed data/Values from report text/companies and reports to read.tsv` (the report is the one the profit text search read: 1,432 10-K, 287 20-F, 239 10-Q, 55 40-F).
- **Command:** `"General tools/read_values_from_report_text.py" run --picks "Processed data/Values from report text/companies and reports to read.tsv" --contact-file "Keys (never commit)/sec contact header.txt"`
- **What it does:** per company: fetch the report through the gate, write its candidate rows (row text, numbers, statement heading before it, words on the scale, years of the column headings) into `Processed data/Values from report text/candidate rows.tsv`, one line per report into `Processed data/Values from report text/reports read.tsv`, delete the report through the gate. At least 3 seconds per company; about 2 hours expected.
- **To go on after a stop:** the same command; companies already in the table of reports read are skipped.
- **Rule while it runs:** no other fetch through the gate.
- **Done at 00:12 while the run goes on (the running job keeps the program text it started with; the reading part was not changed):** step (1) below; `choose` now looks first for the balance sheet that balances and takes rows near it, and writes a column `how_chosen`; 24 tests.
- **After it ends:** (1) improve the rule of choice in the command `choose` before running it: the try showed that "first row under the fitting heading" can take a row from a table of several years or a quarterly table; use the pair total assets = total liabilities and equity to find the balance sheet and take rows near it; (2) run `choose` (writes `Processed data/Values from report text/chosen values.tsv`, refuses if it exists); (3) read a keyed sample of chosen rows against the reports in the browser; (4) count per item how many of the 2,013 have a value; (5) put the numbers into a checked document.
- **Limits known:** one report gives one to three fiscal years; 95 of the companies have reports in more than 8 quarters; part lines such as "Product sales" are not taken as revenue; reports over 80 MB are not read.
- **Tests:** `General tools/test_read_values_from_report_text.py` (24 tests on made-up reports, planted-error mode). Two tries on 6 real reports are kept beside the outputs under names that say so.

### 2.2 Catalogue of tags and candidate commitment facts (orders of 21:31 and 21:32, entries 205 to 207)

- **Ended.** First pass 21:33 to 21:39; second pass with a wider net 21:45 to 21:47 (section 3.5). **Command:** `"General tools/find_commitment_facts.py"`
- **Method:** one pass over `Data downloads/SEC company facts/companyfacts.zip`; writes `Processed data/Commitments/tag catalogue.tsv` (every tag used in annual reports, with label, description and number of companies) and `candidate facts.tsv.gz` (annual-report facts of tags whose name holds a word part of the wide net `BROAD` in the script).
- **To go on after a stop:** the two tables are written whole or not at all in a useful state; delete nothing by hand, run the command with `--overwrite` only on the student's yes, or move the unfinished tables aside under a name that says so and run it again.
- **Reads only the file on disk; does not conflict with 2.1.**

### 2.8 A search method for whole reports that is as accurate as an agentic read (student's order of 07:26 on 2026-11-26, entry 261) — STARTED 07:27

- **The order in short (full words: decision record, section 2 and entry 261):** a non-agentic search may replace an agentic read if its accuracy is statistically indistinguishable from the agentic read; several methods may be combined; simple methods first, complicated ones only with a measurable gain; agentic reads are kept for documents where no accurate method is found; test on documents sampled at random within strata of textual traits; then search whole reports with the method or methods picked; search results may be reviewed agentically.
- **Standing facts it starts from:** the pattern reader `General tools/read_values_from_report_text.py` and its picks (`Values from report text.md`): in a fresh sample 7 of 15 companies had a pick judged wrong; picks near a balance sheet that balances 0 of 77 wrong. "Not found" so far means "no row fitted the patterns" (entry 260).
- **Steps (the AI's reading; change if the student rules otherwise):**
  1. Read the four sources the student named and enter them in `SOURCES.md`.
  2. Draw the test documents: a random sample within strata of textual traits (length of the text; whether a balance sheet that balances was found; distance between the target rows; kind of form), keyed by SHA-256, from the 2,013 reports; keep these reports on disk while testing (manifest rows; deleted through the gate afterwards).
  3. Reference values: an agentic read of each sampled report (whole text of the main document and exhibit 13), written to a table before any method is scored against it.
  4. Implement candidate methods as bounded, standard-library programs with tests (candidates: the present row patterns; exact phrase and Boolean search with proximity; BM25 over passages; statement-block location followed by row patterns; combinations by vote).
  5. Score each method against the reference per item: right value, wrong value, missed; compare with the agentic read by a stated test; write the numbers into a checked document.
  6. Pick the method or methods; run them over whole reports of the companies with missing values; agentic reads for the documents where the picked methods disagree or carry marks of doubt.
- **Done at 07:29:** step 1 (sources S070 to S073, entry 264). **Also ordered at about 07:29 (entry 263) and done at 07:31 (entry 265):** `Measures catalogue.md` has section 13, the measures chosen so far in one list; keep it current at every later ruling on a measure (add a line under its 13.8).
- **Rules while it runs:** one fetching job at a time through the gate; every scratch run under `ulimit -v` and `timeout`; times from `date`; nothing measured on the test side of the master split may influence the training side (the 2,013 companies are on both sides; the sample is used only to judge a search method for values, not to relate any value to a price).

- **Added at 07:43 on 2026-11-26 (state of section 2.8; nothing above was removed):** steps 2 to 5 are done once; step 6 is NOT started. Files, all in `Ad hoc/2026-11-26 Search methods/`: `Ad hoc/2026-11-26 Search methods/draw_sample.py` and `Ad hoc/2026-11-26 Search methods/sample of reports.tsv` (36 reports, 9 strata); `Ad hoc/2026-11-26 Search methods/fetch_sample_and_write_texts.py`, `Ad hoc/2026-11-26 Search methods/texts/` and `Ad hoc/2026-11-26 Search methods/texts written.tsv` (the reports as numbered rows; the 36 downloads are still on disk under `Data downloads/SEC filings/` with names beginning "test document for search methods" and are to be deleted through the gate when testing ends); `Ad hoc/2026-11-26 Search methods/instructions for a reference read.md` and `Ad hoc/2026-11-26 Search methods/reference reads/` (36 agentic reads by Sonnet helper agents); `Ad hoc/2026-11-26 Search methods/search_methods.py` (six methods and a vote), its two outputs `Ad hoc/2026-11-26 Search methods/answers of the methods (first version).tsv` and `Ad hoc/2026-11-26 Search methods/answers of the methods (second version, with cluster).tsv`; `Ad hoc/2026-11-26 Search methods/score_methods.py`; `Ad hoc/2026-11-26 Search methods/agreement_table.py`. **Result (entries 272 and 273):** the best single method (patterns) gives the same value as the reference for 230 of 326 items, 70 other values; only values on which all six methods agree are close to the reference (69 of 71). **No method is picked. Open for the student:** how to go on (improve the methods on the fault kinds of entry 272 and test on fresh reports; accept only values all methods agree on and read the rest agentically; a second agentic read of the 36 to measure how often two reads disagree; agentic reads of all reports, about 169,000 tokens per report in this sample). The test half of the sample is no longer unseen (entry 272, point 6). Log entries are now written with `General tools/add_log_entry.py` (time from the clock; no entry is edited).

- **Added at 08:13 on 2026-11-26 (section 2.8, after the student's orders of entries 276 and 277; nothing above was removed):** failures sorted into kinds, the reader and the methods changed from them, acceptance rules measured, and spot checks by agents tried; see the log entry written at this time for all numbers. In short, on the 36 development reports: patterns alone 250 of 291 statement items the same as the reference; values on which patterns and combined strict agree, 139 of 140 the same; accepted values plus spot checks of the rest, 286 of 291. **This is not a test** (same reports as used for development; same model for reference and spot check). New files in `Ad hoc/2026-11-26 Search methods/`: `Ad hoc/2026-11-26 Search methods/classify_failures.py`, `Ad hoc/2026-11-26 Search methods/acceptance_rules.py`, `Ad hoc/2026-11-26 Search methods/write_spot_check_requests.py`, `Ad hoc/2026-11-26 Search methods/merge_spot_checks.py`, `Ad hoc/2026-11-26 Search methods/instructions for a spot check.md`, folder `Ad hoc/2026-11-26 Search methods/spot checks/`, the answers of the methods in five versions and the failures by kind in four, and two kept earlier program texts (names ending in `.py.txt`). **The pipeline as it stands:** (1) fetch the report through the gate and write it as numbered rows; (2) `search_methods.py run`; (3) accept the values where `patterns` and `combined strict` agree; (4) spot check of the other items by an agent with the programs' picks; (5) merge. **Next step if the student orders it:** a test on fresh reports (new draw with another key text in `draw_sample.py`, whole-document reference reads, the pipeline run blind), and only after that the 2,013 reports. The tables of the second run in `Processed data/Values from report text/` were made with the reader BEFORE these changes.

- **Added at 08:41 on 2026-11-26 (section 2.8, test on fresh reports, student's order of entry 279; nothing above was removed):** the test is DONE and logged in entry 281 (set-up in entry 280). Data folder `Ad hoc/2026-11-26 Search methods/test on fresh reports/`: 36 fresh reports, programs frozen (hash list `Ad hoc/2026-11-26 Search methods/test on fresh reports/programs as frozen for the test.sha256`, unchanged at scoring), 36 reference reads, 36 spot checks, merged table and failures tables, token counts per agent in `Ad hoc/2026-11-26 Search methods/test on fresh reports/token counts/agents as the app reported them.tsv`. Result on the nine statement items: reference found 271; patterns alone the same for 208; accepted values plus spot checks the same for 250 (development reports: 286 of 291). The acceptance rule (patterns equal to combined strict) accepted 138 items of which 16 are not the same as the reference (development: 1 of 140), in reports 1019654, 1095330, 1130126, 1343257, 1660078. So the pipeline is NOT shown to be as accurate as a whole-document read. No program was changed after the test. NOT done: nothing run on the remaining reports; the 72 sample downloads (names beginning "test document for search methods") are still under `Data downloads/SEC filings/`; what follows is the student's to decide.

- **Added at 08:44 on 2026-11-26 (section 2.8, misses of the fresh test analysed, student's order of entry 284; nothing above was removed):** the 28 differing statement items were printed with their report rows and sorted by cause (entry 285; the scratch script print_misses.py of `Ad hoc/2026-11-26 Search methods/` (deleted on 2026-11-27 at the student's yes; decision record, entries 373 and 374), `Ad hoc/2026-11-26 Search methods/test on fresh reports/misses printed with report rows.txt`, `Ad hoc/2026-11-26 Search methods/test on fresh reports/misses by cause (judged by the AI).tsv`). Accepted values: 9 faults of the row reader that all methods share, 3 from one report whose headings contradict its figures, 4 judgements on the definition. Spot checks: 12 differences between two agent reads, none a misread number. Deterministic cross-checks that do not share the reader (ties between statements, scale from per-share amounts, plausibility bounds, a second reader) were named to the student and NOT built. The 36 fresh reports have now been looked at; a further test needs a new fresh sample. Nothing built or changed; next step is the student's to decide.

- **Added at 08:46 on 2026-11-26 (section 2.8, coverage of failure kinds and adjustment for the shared reader, student's messages of entry 286; nothing above was removed):** see entry 287 for all numbers. Programs `Ad hoc/2026-11-26 Search methods/coverage_of_combinations.py` and `Ad hoc/2026-11-26 Search methods/stages_of_failures.py`. Fresh reports, patterns, 63 failures: 37 the shared reader never offered the reference row, 19 reading faults (scale, column), 7 locating faults; a perfect choice among the nine existing methods would reach 217 of 271. The six methods share one reader, so they cannot cover each other's reader faults. Named to the student and NOT built: an arithmetic reader for totals, ties for column and net income, scale checks, word ranking over all numeric rows of a located statement. Any change needs a new fresh sample for a test. Next step is the student's to decide.

- **Added at 09:12 on 2026-11-26 (section 2.8, second reader built and second test done, student's order of entry 288; nothing above was removed):** see entries 290 to 293. Rule since entry 290: reader development only on reports of companies on the training side of the master split; test samples drawn from training-side companies only. New: `Ad hoc/2026-11-26 Search methods/independent_reader.py` (second reader, no shared code with the pattern reader), `Ad hoc/2026-11-26 Search methods/evaluate_two_readers.py`, `Ad hoc/2026-11-26 Search methods/write_spot_check_requests_two_readers.py`; test folder `Ad hoc/2026-11-26 Search methods/second test on fresh reports/` (36 reports, frozen hashes, reference reads, spot checks, merged table, failures tables, token counts). Pipeline: accept where pattern reader and independent reader give the same number and scale, spot check by an agent for the rest. Result on 36 fresh reports: 277 of 283 found statement items the same as the whole-document read; 131 accepted with 1 miss; no reading fault among the 6 differences. OWED: unit tests with a planted-error mode for the independent reader; index rows are covered by the folder row. NOT done: nothing run on the remaining reports of the 2,013; 108 sample downloads (names beginning "test document for search methods") are still under `Data downloads/SEC filings/`; other measures of `Measures catalogue.md` section 13 (share pay, buybacks, purchase obligations, lease liabilities, number of shares) are not covered by this pipeline. Documentation of measures: audit in `Ad hoc/2026-11-26 Audit of measure documentation (by a helper agent).md`; pointers to section 13 added to seven documents; gaps that need the student's decision are listed there. Next step is the student's to decide.

- **Added at 09:20 on 2026-11-26 (unit tests of the second reader; measures consolidated; student's orders of entries 294 and 296; nothing above was removed):** `Ad hoc/2026-11-26 Search methods/test_independent_reader.py` (37 tests, two planted-error modes; entry 295). The tests showed two faults; the reader was changed AFTER the second test, the tested version is kept as `Ad hoc/2026-11-26 Search methods/independent_reader (as frozen for the second test, kept 2026-11-26).py.txt`; the changed reader is NOT tested on fresh reports, and all three samples are now development data. Measures: `Measures register.tsv` is the one list (53 rows), with `Measures register (readable view).md` and `Checks/check_measures_register.py`; `Measures catalogue.md` sections 13.9 to 13.11 (entry 297). At every ruling on a measure: change section 13 AND the register row, run the check, move the view aside and write it anew. NOT done: no reader run on the remaining reports (the student said to consolidate the measures first; a run of that size needs the student's explicit request); the 108 sample downloads are still on disk.

- **Added at 10:04 on 2026-11-26 (third test, of the changed second reader; student's order of entry 299; nothing above was removed):** see entries 300 and 301. Folder `Ad hoc/2026-11-26 Search methods/third test on fresh reports/` (36 reports of training-side companies; 14 frozen files, unchanged at scoring). Result: 268 of 273 found statement items the same as the whole-document read; 117 accepted with 1 miss; no reading fault among the 8 differences. Seen twice now: both readers take operating cash flow of continuing operations where the reference takes the total including discontinued operations; which of the two is meant is a question of definition for the student. All four samples (144 reports) are now seen. NOT done: nothing run on the remaining reports (a run of that size needs the student's explicit request); 144 sample downloads (names beginning "test document for search methods") are still under `Data downloads/SEC filings/`. Next step is the student's to decide.

- **Added at 10:47 on 2026-11-26 (ruling on cash from operations, entry 302, applied in entry 303; nothing above was removed):** cash from operations is the total including discontinued operations where a statement also shows a continuing-operations line. Applied in `Ad hoc/2026-11-26 Search methods/independent_reader.py` (tests 39, all pass), in both instruction files for agents, in `Measures catalogue.md` section 13.2 and in `Measures register.tsv` row C04. NOT applied in the pattern reader or in the tables made earlier from tagged facts and statement files. The reader with this rule is not tested on fresh reports; on the seen reports the agreement rule has no accepted miss left in the second and third samples. Open: whether to run the pipeline on the remaining reports (needs the student's explicit request); deleting the 144 sample downloads through the gate.

- **Added at 10:50 on 2026-11-26 (run on the remaining reports, student's order of entry 304; nothing above was removed):** see entry 305. A BACKGROUND JOB IS RUNNING: `Ad hoc/2026-11-26 Search methods/fetch_remaining_and_write_texts.py` with the flag that deletes each download through the gate, data folder `Ad hoc/2026-11-26 Search methods/run on the remaining reports/` (1,869 reports in `Ad hoc/2026-11-26 Search methods/run on the remaining reports/reports to run.tsv`; texts in its folder `texts/`; progress in `texts written.tsv` there). If it stopped (shutdown), start it again with `SEARCH_METHODS_DATA` set to that folder, `--contact-file "Keys (never commit)/sec contact header.txt"` and the delete flag; it skips texts that exist. One fetching job at a time. AFTER IT ENDS: with the same data folder run `Ad hoc/2026-11-26 Search methods/search_methods.py run`, `Ad hoc/2026-11-26 Search methods/independent_reader.py run` and `Ad hoc/2026-11-26 Search methods/write_spot_check_requests_two_readers.py` (no agents needed). NOT started and waiting for the student: the spot checks by helper agents (about 65,000 tokens per report; by the AI's rough measure they do not fit into the rest of this week's plan). For the 144 sampled reports whole-document reference reads exist already.

- **Added at 13:01 on 2026-11-26 (program-driven part of the run on the remaining reports ENDED; entry 307; hold of entry 306 in force; nothing above was removed):** NO JOB IS RUNNING. 1,869 texts written, every download of the run deleted through the gate. Both readers and the request writer ran by program (12:42 to 12:59): tables `Ad hoc/2026-11-26 Search methods/run on the remaining reports/answers of the methods.tsv`, `Ad hoc/2026-11-26 Search methods/run on the remaining reports/answers of the independent reader.tsv`, `Ad hoc/2026-11-26 Search methods/run on the remaining reports/spot checks/accepted values.tsv` and 1,826 requests in `Ad hoc/2026-11-26 Search methods/run on the remaining reports/spot checks/requests/`. Counted: 6,970 statement items accepted (both readers agree), 9,842 left open, over 1,868 reports; one report (company number 1345564) gave no value to either reader; 1,475 companies have at least one accepted item, 42 all nine; counts by item in entry 307. NOT DONE: spot checks of the open items (on hold until the student says so; no helper agent is started); the accepted values are joined into no table of the project; they are not checked by a reference read on these reports. To repeat: each of the three programs refuses to replace an existing output, so move the old tables aside first; data folder through the environment variable SEARCH_METHODS_DATA.

## 3. The mechanism for off-balance-sheet disclosures: design

The student's requirement (entry 205): the disclosures "must be found despite weak or hard-to-find and distant pointers to them", also when "very far" from the balance sheet or "scattered and semantically separated". Entry 206: execution after the run of 2.1; design and test now where it does not conflict.

### 3.1 Part A: tagged facts (no fetch needed)

1. Catalogue of all tags with labels and descriptions (job 2.2).
2. **Choice of commitment tags, from the catalogue, not from memory:** search the catalogue's names, labels and descriptions with stated words; read the hits; write the chosen tags with a family for each into `Processed data/Commitments/commitment tags.tsv` (columns: taxonomy, tag, family, why). Families planned: purchase obligations; lease payments not on the balance sheet (including leases not yet started); other contractual obligations; guarantees and indemnities; letters of credit and surety; unfunded lending or investment commitments; loss contingencies and litigation; exposure to entities that are not consolidated.
3. Table of commitment facts per company, year and family, from `candidate facts.tsv.gz` and the chosen tags; coverage counts by year and group of companies.
4. Known limit: the SEC's file holds standard tags only; a company's own tags and disclosures in words are not in it. That is what part B is for.

### 3.2 Part B: the whole text of a report (fetching waits for 2.1)

**Written and tested at 21:38:** `General tools/search_filing_text_for_commitments.py` (commands `search` and `recall`; the rules as built are in the text at its top and are the ones to trust if they differ from this section) and `General tools/test_search_filing_text_for_commitments.py` (27 tests on made-up reports, all pass; with `--planted-errors` all 27 fail as they should). State of the tests and of the trial on real reports: section 3.4.

1. **Every document of the submission is read**, the main report and every exhibit, cut into passages (a table row is one passage; other text is cut at paragraph ends). Each passage keeps its document, its number, and its distance in passages from the balance sheet.
2. **Four ways in which a passage is caught, each recorded beside the passage:**
   - *words and amount:* the passage holds words of a family and a money amount;
   - *words, amount follows:* the passage holds the words and one of the next passages is a table row or sentence with amounts (a heading or lead-in sentence above a table);
   - *under a heading:* the passage holds an amount and stands in a section whose heading holds words of a family, even if the passage itself holds none of them (a table of years and amounts);
   - *by pointer:* a passage with words of a family points elsewhere ("see Note 12", "Item 7", "Exhibit 99"); the passages with amounts in the place pointed to are caught even if they hold none of the words.
3. **Words of the families** are not only the names ("purchase obligations", "commitments") but also weaker signs: "obligated to", "minimum purchase", "take-or-pay", "non-cancelable", "not yet commenced", "committed to purchase/spend/fund", "termination fee", "penalty", "liquidated damages", "guarantee", "letters of credit", "surety", "unfunded", "indemnif", "maximum exposure", "off-balance sheet". The list is in the tool; it is widened from the labels of the chosen tags (3.1, step 2) and from misses found by the test of step 5.
4. **Nothing depends on nearness to the balance sheet**; the distance is recorded so that a test can show that far passages are caught.
5. **Test of how much is found (to run after 2.1):** for reports in which the company itself tagged a commitment amount (part A), check whether the text search catches a passage that holds that amount. The share caught is the measure; every miss is read and the words or rules are changed, then the test is run again on other reports, so that the rules are not fitted to the reports they are tested on.
6. **Tests that can run now:** made-up reports (labelled "simulated") with disclosures planted far from the balance sheet, in an exhibit, under a heading without the words, behind a pointer, and a report with none (nothing may be caught); and the reports on disk in `Data downloads/SEC filings/`.
7. **Limits known in advance:** wording outside the list is missed unless a heading or pointer leads to it; a search by words does not understand meaning; an amount given only in a picture or a scanned exhibit is not read; the search finds and shows passages, it does not yet decide which amount is the total or avoid counting one commitment twice.

### 3.4 State of part B at 21:40 (from the files named)

- **Tests on made-up reports:** 27 of 27 pass. They plant six disclosures at least 3,000 passages from the balance sheet or in an exhibit: weak words with the amount in the sentence; a lead-in sentence above a table; a table without any of the words under the heading "Commitments and Contingencies"; a table without the words reached only by "see Note 21" written 3,000 passages earlier; leases not yet commenced in an exhibit; a termination fee. Controls: passages with amounts and none of the words, a report without commitments, a picture document, years in tables.
- **Three faults found by the first runs and corrected:** a lead-in sentence was taken for a section heading and its "section" ran on for hundreds of passages; the look-ahead after a heading ran into the next note; on real reports the rule "under a heading" caught 1,737 of 1,803 passages, mostly unrelated (a section now ends at the next heading outside a table that is a new numbered note or holds no family words, and after 80 passages at most). Also corrected: a tag that runs over a line end left pieces of markup in the text; the letters "rs" inside "years 2001" were read as rupees.
- **Trial on four real reports on disk** (small companies, annual reports of 2010): table `Ad hoc/2026-11-25 Commitment search trial/caught passages, four reports on disk.tsv`; the first, too greedy result is kept beside it under a name that says so. Caught passages per report after the corrections: 37, 80, 49, 32. In one report (company 1452384) I read 26 caught passages picked by a keyed order: they include the table "Unrecorded contractual obligations" with operating lease obligations and purchase obligations, the sentence on being "contingently liable" for bonds and letters of credit, and tax assessments with penalties; some are beside the point (a credit facility that mentions a guarantee; an unrecognized tax benefit).
- **Not yet shown:** how much of what companies disclose is caught (the test of 3.2, step 5, needs reports fetched after job 2.1); how the tool does on large recent reports (Alphabet, Meta, Microsoft), which are not on disk; how many caught passages are beside the point, measured on more than one report.
- **Known weaknesses to work on:** one passage can be caught for several families; the same sentence repeated in a report is caught each time; headings are recognised by form only (short, no sentence end), which real reports do not always follow.

### 3.5 Both sides (student's ruling of 21:40, entry 211) — done at 21:48

The searches "do not have to focus on losses"; they cover "losses, profits, and other variants of legally binding or otherwise material costs and revenue". Done:

- Text tool: a seventh family, "revenue and receipts under contract, not yet recognized" (remaining performance obligations, backlog, contracted but not recognized, customers' minimum commitments, lease payments to be received, milestone payments, possible gains). Tests: 29 of 29 pass, 29 of 29 fail with planted errors.
- Tags: `General tools/find_commitment_facts.py` was run again at 21:45 with a wider net (the first pass is kept in `Processed data/Commitments, first pass 21.33 (superseded)/`): 17,140 companies read, 13,602 tags, 1,118 in the wide net, 1,144,173 candidate fact rows. `General tools/choose_commitment_tags.py` then chose 199 tags by rules on the tag's name, 62 of them totals and the rest parts of schedules, in 13 families, into `Processed data/Commitments/commitment tags.tsv`; what the rules leave out of the wide net is in `Processed data/Commitments/tags in the wide net not chosen.tsv` for reading. The rules are the AI's and stand at the top of that script.
- Companies of the list that use at least one chosen total tag in an annual report, per family (counted at 21:47 from `candidate facts.tsv.gz`, before the correction of total and part on the receipts side, so the family "lease payments to be received" is to be counted again): operating lease payments 9,176; capital and finance lease payments 3,522; guarantees, letters of credit, surety 2,379; other commitments 2,341; purchase obligations 2,102; possible losses from disputes 1,990; revenue under contract not yet recognized 1,568; contractual obligations 1,337; lending and funding commitments 517; possible gains 119; lease payments not yet started 29; exposure to entities not consolidated 17.
- **Not built yet:** the table of commitment facts per company, year and family, and its coverage counts by year and group with a check script.

### 3.6 The student's four test targets (entry 211), read in the browser at 21:41 to 21:45; nothing fetched to disk yet

Addresses (all under https://www.sec.gov/Archives/edgar/data/):

| Company | Address after the common part | Form | What I found by searching the page's text in the browser |
|---|---|---|---|
| Meta | 1326801/000162828026066773/meta-20260930.htm | 10-Q, quarter to 2026-09-30 | balance sheet at 4% of the text; leases not yet commenced "approximately $355.73 billion" and "$454.52 billion of non-cancelable contractual commitments" at 13% and again at 38%; a table of maximum exposure to unconsolidated data center ventures (lease commitments 18,476; future funding commitments 3,703; maximum residual value guarantees 41,493; total 68,404, in millions) at 11%; civil penalties; no backlog or remaining performance obligations found by my words |
| Alphabet | 1652044/000165204426000084/goog-20260930.htm | 10-Q, quarter to 2026-09-30 | balance sheet at 5%; leases not yet commenced "future lease payments of $130.5 billion that are not yet recorded" at 31% and again at 76% with the pointer "see Note 4"; a short-term lease with "a remaining non-cancelable commitment of approximately $6.0 billion"; revenue side: "$567.7 billion of remaining performance obligations (\"revenue backlog\")" at 17%; a repurchase right treated as a financial guarantee; 1,829 tagged numbers in the page |
| SpaceX | 1181412/000162828026066880/spcx-20260930.htm | 10-Q, quarter to 2026-09-30 | balance sheet at 6%; "Unconditional Obligations" with a table of non-cancelable contractual commitments by year, total 37,840 (millions) at 42%, with "Refer to Note 6"; letters of credit of $1,470 million; revenue side: backlog and deferred revenue at 18%; guarantees of loans; 1,592 tagged numbers |
| Anthropic | 2130357/000162828026074338/anthropicpbc-sx1ax3.htm | S-1/A, amendment 3, filed 2026-11-17 | 14.5 MB page; balance sheet at 87% of the text; "aggregate committed spend of approximately $900.9 billion" from purchase commitments, lease agreements and leases not yet commenced, first at 2% and repeated in many places (2% to 99%); "minimum purchase commitments, take-or-pay provisions"; revenue side: remaining performance obligations "$13.8 billion" at 91%, customers' minimum spend commitments at 40%; no tagged numbers in the page |

**Criteria for a test target (the AI's wording; the student may change them) and how the four meet them:**

1. Public and fetchable through the gate from the publisher: all four (www.sec.gov).
2. Holds off-balance-sheet items with amounts: all four.
3. Items stand far from the balance sheet or are repeated in scattered places: all four (Anthropic most: the balance sheet stands near the end, the commitments near the start).
4. Holds both sides, costs and revenue: Alphabet, SpaceX, Anthropic. Meta: cost side only, by the words I searched.
5. Has a pointer to another place: Alphabet ("see Note 4"), SpaceX ("Refer to Note 6").
6. Has an answer key that does not come from my search: Meta, Alphabet, SpaceX carry the company's own tags in the page, and the file of tagged facts on disk holds their quarterly facts; Anthropic has none, so its key must be made by reading, and it is the test of text without any tag.
7. Not used to build the rules: no longer fully true. I have now seen excerpts, and I searched them with words like the tool's. They serve as targets for building; a measure of how much is caught needs other reports that I have not looked at.

**Limits of the four:** three are quarterly reports and one a registration statement, while the study uses annual reports; Anthropic is not in the list of companies (it has filed no periodic report); in the browser Anthropic's page shows only its cover as visible text, the rest was read from the page's full text, so the tool must be checked on the raw file.

**Steps after job 2.1 (need the gate):**
1. Fetch the four pages through the gate into `Data downloads/SEC filings/` (the Anthropic page is 14.5 MB; the others are smaller).
2. Run `search_filing_text_for_commitments.py search` on them; table into `Ad hoc/2026-11-25 Commitment search trial/`.
3. Run `recall` with these amounts as the key: Meta 355.73 billion, 454.52 billion, 68,404 million, 41,493 million, 18,476 million, 3,703 million; Alphabet 130.5 billion, 6.0 billion, 567.7 billion; SpaceX 37,840 million, 1,470 million, and its backlog amount (to be read); Anthropic 900.9 billion, 451.6 billion, 70.7 billion, 13.8 billion. Add the companies' own quarterly tags of the chosen families from the file of tagged facts.
4. Read every miss and every kind of catch that is beside the point; change words or rules; run the 29 tests again.
5. Then measure on reports not yet looked at.

### 3.3 What is not part of the mechanism

How a commitment enters a measure of profit or cash flow, which penalties count, and what is material: the student's to decide (entry 207).

## 4. Order of next steps

1. Write the text tool of 3.2 and its tests; run the tests. (done at 21:38; section 3.4)
2. Job 2.2 ended at 21:39 and was run again at 21:45 with the revenue side; tags chosen (section 3.5). Still to do: build the table of commitment facts per company, year and family; count coverage; check script.
3. When job 2.1 ends: its follow-up steps (2.1, "After it ends").
4. Then, with the gate free: fetch reports for the test of 3.2 step 5; improve; then the wider run, whose size (how many companies and years; room on disk) is put to the student before it starts.
5. (Done at 22:05 on the student's order of 22:00, entry 214: all record files checked against the disk and brought up to date; see entry 215.) Records at every step: decision record, this file, `File index.md`, `AI-NOTES.md` (300 words at most), `SOURCES.md`; then `General tools/check_helper_files.py`.

## 4a. Essential items by company (student's order of 22:42, entries 231 and 232) — done at 22:51

- **Done:** `General tools/find_essential_items.py` (one pass over the facts file, about 4 minutes; writes `Processed data/Essential items/items by company.tsv`; refuses to replace it without `--overwrite`), then `General tools/sort_companies_by_essential_items.py` (writes `Processed data/Essential items/states by company.tsv` and `Processed data/Essential items/companies left out (list only, nothing was cut).tsv`; same refusal). Document `Essential items by company.md`, check `Checks/check_essential_items.py`.
- **State:** 2,084 companies on the list under the student's rule on net income; nothing cut; master split unchanged.
- **Waiting for the student:** the open points in the decision record, section 5 (first point).
- **Not done:** no report read for the companies whose tags lack an item; the SEC's notes files and the FDIC's figures not used; no values for the 2,148 companies without tagged facts.

## 5. Files on disk: audit of 22:06 (student's order, entry 217; carried out in entry 218)

**Rule applied.** A file is deleted only if (a) it can be fetched again from an address on record, (b) no running job reads it, (c) no check script and no step of section 4 or 2.1 reads it. Records stay: the row in `Data downloads/Download manifest.md` (address, size, SHA-256), a row in `Data downloads/Deleted files.tsv` (time, reason, how to read again), and the lines in `File index.md` and `SOURCES.md` now say DELETED. Deleting goes through `General tools/download_gate.py retire --yes-delete --reason ...`.

**Deleted at 22:07 to 22:08:**
- 27 trial reports `Data downloads/SEC filings/text trial ...` (63,142,546 bytes; manifest rows 259 to 285; source S065).
- 17 statement files `Data downloads/SEC financial statement data sets/20??q1.zip` (1,537,830,957 bytes; manifest rows 191 to 207).
- 2,653 empty waiting folders under `Data downloads/_incoming/` older than ten minutes (no file in them; no record names them). The running job makes one per fetch and leaves it empty; they can be removed again the same way when no job runs: `find "Data downloads/_incoming" -mindepth 1 -maxdepth 1 -type d -empty -mmin +10`.

**Kept, with the reason (do not delete without a new look):**
- `Data downloads/SEC company facts/companyfacts.zip` (1.4 GB): read by `find_company_profit.py` and `find_commitment_facts.py`; needed for the recall test of 3.6 (the companies' own tags) and for any rerun.
- `Data downloads/SEC full index/` (286 MB): needed to pick reports (step 2.1.4 on the asset-backed issuers; the wider run of section 4, step 4).
- `Data downloads/SEC financial statement data sets/2026q3.zip` and the small files of BEA, World Bank, BIS, Tiingo, Alpha Vantage, FDIC, SEC frames, SEC company lists, DBnomics, Kenneth French, filings.xbrl.org (about 155 MB together): read by check scripts in `Checks/`.
- Everything the AI made (`Processed data/` including the folders named "superseded", `Ad hoc/`, `Log evidence/`, `Data splits/`): not on the internet, so outside the order; the superseded tables (about 42 MB) are kept because the rule on overwrites says to keep them aside.
- `Keys (never commit)/`: the student's.

**Room on disk:** 4.4 GB free before, 5.9 GB after (`df`, 22:08).

**WITHDRAWN at 22:16 (entries 223, 224): after a recheck ordered by the student the 17 files are not needed and are NOT fetched; nothing was fetched. The text that follows is kept only as the way to fetch them if a later step needs them.** Earlier text: Decision of 22:13 (entry 221): the 17 first-quarter statement files are fetched again. NOT DONE YET at 22:14; waits until job 2.1 has ended (`pgrep -f search_filing_text_for_profit.py` prints nothing).** For each year 2010 to 2026, one at a time, at least 1.1 seconds apart: `"General tools/download_gate.py" fetch --url https://www.sec.gov/files/dera/data/financial-statement-data-sets/<year>q1.zip --source "SEC financial statement data sets" --terms "SEC: public data; fair-access rule read (S005)" --who "AI (Claude)" --contact "$(cut -d' ' -f2- 'Keys (never commit)/sec contact header.txt')"`. Then compare each new SHA-256 with the first one on record (manifest rows 191 to 207), write the result into the decision record, and change the lines that say DELETED for these 17 files in `File index.md`, `SOURCES.md` and `Data source catalogue.md` (section 14.1) to say fetched again. The rows in `Data downloads/Deleted files.tsv` stay.

## Added 2026-11-26 at 14:25: model and effort level of helper agents (decision record, entries 319 to 323 and 325 to 327; entry 324 is another session's)

- The AI's guide: `2026-11-26 13-46 Agent model selection for the investment-models project/Agent model assignment guide.md` (section 2.2: which model and effort level for which kind of job; section 8: working rules). It lies outside this folder at the student's order (entry 321).
- OPEN, the student's decision (entry 327): how the effort level of helper agents is set. Claude Code's documentation gives medium as the default of all four models and says that a helper agent on another model than the session does not get the session's level. Until the decision the AI starts a Sonnet, Opus or Haiku agent only for a job whose every result it checks at the source.
- The run of spot checks (entries 314 to 318) belongs to another session; this note changes nothing in it. The effort level of its agents is not on record.

## Added 2026-11-26 at 14:33: effort level of helper agents decided (decision record, entry 328)

- The point marked OPEN in the note on the model and effort level of helper agents is decided: the student chose option (a), per call. The AI passes the model and the effort level of section 2.2 of the guide with each call that starts a helper agent for this variant.
- A session that was started before this decision does not learn of it by itself. The run of spot checks of the other session is not changed by it.

## Added 2026-11-26 at 15:01: a test of reading configurations is running (decision record, entries 331 and 334)

- What: 12 annual reports of training-side companies with tagged figures, each read whole by three configurations (Sonnet 5.5 without an effort setting, Sonnet 5.5 at xhigh, Opus 5.5 at xhigh), one reader at a time, started by `2026-11-26 13-46 Agent model selection for the investment-models project/tools/run_test_round_1.sh`. It writes only into `2026-11-26 13-46 Agent model selection for the investment-models project/test on the project's own reports/`.
- Progress: the file "part 2 run log.txt" in that folder. To stop it: put a file named STOP into that folder; the reader that is running finishes first. To go on after a stop: the command of section 5 of `2026-11-26 13-46 Agent model selection for the investment-models project/README.md`.
- It shares the usage limits with the spot checks of the other session.

## Added 2026-11-26 at 15:05: spot checks of the remaining reports, state after the review and the search hits (decision record, entries 314 to 318, 324, 330 and 335 to 338)

- **Done:** 238 of 1,823 reports have answer files in `Ad hoc/2026-11-26 Search methods/run on the remaining reports/spot checks/answers/` (fixed order: `Ad hoc/2026-11-26 Search methods/run on the remaining reports/spot checks/order of the spot checks.txt`; the next is line 239, company 1269527). Form check `Ad hoc/2026-11-26 Search methods/check_spot_check_answers.py`: 0 faults. Nothing merged yet (`Ad hoc/2026-11-26 Search methods/merge_spot_checks.py` waits).
- **Review (entry 330):** `Ad hoc/2026-11-26 Search methods/review_spot_check_answers.py` (no copy errors seen) and `Ad hoc/2026-11-26 Search methods/compare_answers_with_company_facts.py` (the facts file holds none of these companies). Open for the student: revenue of banks (pattern 1), exhibits missing from some 20-F texts (pattern 3), dashes written as 0 (pattern 4).
- **Search hits (entries 335, 336):** `Ad hoc/2026-11-26 Search methods/write_search_hits.py` wrote `Ad hoc/2026-11-26 Search methods/run on the remaining reports/spot checks/search hits/` (one file per request). The run goes on with the task `Ad hoc/2026-11-26 Search methods/run on the remaining reports/task for a spot check (one company at a time, with search hits).md`, one company at a time, model Sonnet at effort "high" (entry 328, guide section 2.2, row A). Interim instruction until the student rules: revenue of a bank without a total revenue line is answered "unclear" with the totals in the note.
- **Left by a stopped attempt, not used:** two folders `Ad hoc/2026-11-26 Search methods/run on the remaining reports/spot checks/requests with search hits, first writing, left by an attempt stopped at 14-40 on 2026-11-26, not used/` and `Ad hoc/2026-11-26 Search methods/run on the remaining reports/spot checks/requests with search hits, incomplete (1,667 of 1,823), left by an attempt stopped at 14-40 on 2026-11-26, not used/` (entry 336).
- **Per company:** launch one agent with the task above; when it ends, run the form check (environment variable SEARCH_METHODS_DATA set to the data folder); move a faulty file aside into `Ad hoc/2026-11-26 Search methods/run on the remaining reports/spot checks/answers (faulty form, moved aside 2026-11-26)/` and have the same agent write it again; read usage every few companies.
- **Disk:** 3,291,820,032 bytes free before 15:03 (entry 337), near the floor of 3 GB; the spot checks add a few KB per company.

## Added 2026-11-26 at 15:24: answer-line list added to the search-hit files; the run is paused (decision record, entries 341 to 343)

- The search-hit files in `Ad hoc/2026-11-26 Search methods/run on the remaining reports/spot checks/search hits/` start and end with the exact list of the lines of the answer file (the first writing is kept beside it under a name that says superseded). Dashes stay written as found 0 (the student's decision, entry 342). Revenue of banks: waits for the student's ruling; the interim instruction (answer "unclear" with the totals in the note) stands.
- The run of spot checks is PAUSED at the student's order (entry 341): 246 answer files, next company 1486788 (line 247 of the order file). To go on: launch one agent per company with the task file `Ad hoc/2026-11-26 Search methods/run on the remaining reports/task for a spot check (one company at a time, with search hits).md` (model Sonnet, effort "high", Read and Write tools only), run the form check after each, and read usage every few companies.

## Added 2026-11-26 at 15:35: revenue of banks and similar businesses ruled (decision record, entries 344 and 345)

- The student ruled (entry 344): a missing line of total revenue of a bank, lender, insurer, fund, trust or similar business is a legitimate missing item; the company is kept; no revenue is worked out from other lines. Carried out in the agents' instructions (point 5 of `Ad hoc/2026-11-26 Search methods/run on the remaining reports/instructions added for search hits (2026-11-26).md`), in `Measures register.tsv` (row C11) and `Measures catalogue.md` (13.2, 13.8). Ten earlier revenue answers must not be used as revenue: `Ad hoc/2026-11-26 Search methods/run on the remaining reports/spot checks/revenue answers read as a legitimate missing item (entry 344).tsv` (a merge step reads them as legitimate missing items).
- The run of spot checks goes on at line 247 of the order file (company 1486788).

## Added 2026-11-26 at 16:07: the test of reading configurations has ended (decision record, entries 346 to 349)

- Round 1 ended at 15:46: 36 reads, none failed. Entry 348 and section 12 of `2026-11-26 13-46 Agent model selection for the investment-models project/Agent model assignment guide.md` hold the result: no configuration gave a wrong number for an item with a tagged value, the three configurations could not be told apart, and a read by Sonnet cost about half of a read by Opus.
- Entry 349: the answers on disk (reference reads and spot checks of training-side companies) were checked by program against the report rows they cite; no number was absent from its report.
- The student's order of entry 346: the job on agent model selection reads the project's raw files in place and unchanged and fetches nothing that is on disk. Entry 347: nothing it had fetched was a copy of a project file; its 13 raw submissions (89.6 MB, in its own folder) are no longer needed, and deleting them is the student's decision.
- A by-product for this project (entry 348, point 7): text reads give capital expenditure with the sign as printed, negative in the 9 cases of round 1, while the tagged values of the same filings are positive.
- Nothing of that job is running. What is open: entry 348, point 9.

- Added at 16:16 (entries 351 and 352): on the student's yes the 13 raw submissions of that job were deleted from its own folder (89,612,152 bytes); a list with each file's SHA-256 is kept there. No file of this project was deleted or changed.

## Added 2026-11-26 at 16:50: which model reads documents, with conclusions and limits (decision record, entry 353 and the AI's answer that follows it)

- **The plan.** The student plans to use Sonnet for the document-processing steps (entry 353). The AI's answer: a reasonable decision, on three conditions. The AI reads "document-processing steps" as the steps in which stated values and facts are read out of report texts and other documents: whole-report reads, spot checks, audits of documents.
- **Condition 1: the effort level is passed with every call that starts such a helper agent** (the student's decision of entry 328): xhigh for whole-report reads and spot checks, maximum for work over many documents. A helper agent started without a setting probably runs at medium.
- **Condition 2: the checks stay, whichever model reads.** Form by program. The number in the cited row by program: `2026-11-26 13-46 Agent model selection for the investment-models project/tools/check_answers_on_disk_against_rows.py` reads the answer folders and texts of the search methods and changes nothing. A second, independent read for values that matter. A second look at every answer "unclear" and at every report that does not print the item as one plain line.
- **Condition 3: Sonnet is not given what is not reading.** Calculations and joins on tables go to a program, or to Opus or Fable where judgement is needed. Reasoning, statistics and the design of methods go to Fable, or to Opus when Fable's limit is short.
- **Limits.** The evidence from this project is small: 12 annual reports of 2010 to 2012 with tagged, cleanly printed statements (entry 348), and a check that the numbers of the answers on disk stand in the rows cited (entry 349). How often a reader picks the wrong line in one of the project's own reports is not measured. The full list is the block "Conclusions and limits in short" at the top of `2026-11-26 13-46 Agent model selection for the investment-models project/Agent model assignment guide.md`.

- Added at 17:00 (decision record, entry 355 and the entry of this job after it): the three conditions above are the AI's advice. The student said of the session that runs the spot checks that it is not to be made to change its effort level and is to be informed of the results; it was informed at 17:00 with a message that is no order. Entry 328 was decided for the helper agents that the session on agent model selection starts.

- Added at 17:17 (decision record, entries 357 and 358): spot checks done for lines 1 to 487 of the fixed order, none missing; next is line 488, company 1371531 (1,336 left). The rule for choosing the next company, the range finished and the figures are in `Ad hoc/2026-11-26 Search methods/run on the remaining reports/spot checks/progress of the spot checks (2026-11-26 17-16).md` (untracked). One company (1107563, line 477) was run on Sonnet at effort max at the student's order; the rest run at effort high. The run goes on until the usage limit stops it.

## Added 2026-11-27 at 09:37: the spot-check run is paused; a correctness check is prepared and the jurisdictions were scanned (decision record, entries 363 to 367)

- **State of the run.** Paused at the student's order (entry 363) after line 1,013 of the fixed order (company 1279740). 1,013 answer files stand; the form check found no fault. 810 lines have no answer; the next would be line 1,014 (company 1316854). Nothing is resumed without the student's word. The sentence above that the rest run at effort high holds from line 239 on only: no effort level was passed for lines 1 to 238 (entry 366).
- **"Master split"** is the student's word for the master training and test data, all business data of the project (entry 364): the folder `Data splits/master/` and `Data splits/Split register.md`. No extracted value stands in it, and `Ad hoc/2026-11-26 Search methods/merge_spot_checks.py` has not been run.
- **What was made** (untracked folder `Ad hoc/2026-11-27 Extraction check preparation and jurisdiction scan/`): the AI's report `Ad hoc/2026-11-27 Extraction check preparation and jurisdiction scan/report (written by the AI, 2026-11-27).md`. It covers the economic data on disk by country; the order and the versions of the extraction, deduced from the session transcripts (4 versions and 15 prompt versions of the spot checks); the features that may change the quality of an extraction; a stratified sampling design by a helper agent (Fable 5.2) with its program `Ad hoc/2026-11-27 Extraction check preparation and jurisdiction scan/allocation_and_draw.py`, which draws nothing unless it is given a seed text and a new path; diversity and completeness against the goals; and the open points (its section 8.3). `Ad hoc/2026-11-27 Extraction check preparation and jurisdiction scan/check_report_numbers.py` recomputes the report's numbers (189 checks, with a planted-error mode).
- **Nothing is decided and nothing was drawn.** The choices of the check are the student's (report, section 5.3): the size, how the spot-check run is cut, how the use for the goal comes in, the side of the master split, the second reader and the third look, the seed text. Not built yet: the instruction file for the second reader, the comparing and the estimating program, the fetch of filings for tagged values.
- **Read first when the work goes on:** sections 0, 5.3 and 8.3 of the report, and sections 7 to 9 of `Ad hoc/2026-11-26 Search methods/run on the remaining reports/spot checks/progress of the spot checks (2026-11-26 17-16).md`.

## Added 2026-11-27 at 10:38: scope of data collection (economies, economy measures, companies, code); decision record, entries 368 to 372

- **The order** (entry 368, with entries 369 to 371): narrow the collection to lower its cost without losing diversity; find the economies and companies with the most complete data; evaluate the economy measures; map the code; delete what is unnecessary.
- **What was made** (untracked folder `Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/`): the AI's report `Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/report (written by the AI, 2026-11-27).md`; `Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/scope_of_collection.py` with its tables (one row per company with a home economy and its completeness; one row per economy with its tier; what each way of narrowing keeps; a short analysis of slopes); an inventory of all code files; a check script of 101 checks.
- **New general tool:** `General tools/economy_files.py` reads the downloaded economy files (World Bank, BIS, the BEA's monthly file, Kenneth French's factors); tests in `General tools/test_economy_files.py`. New code reads these files through it.
- **Found:** the values of measure E03 are on disk in the BEA's monthly file. Publication dates outside the United States exist in an OECD data set (read at DBnomics, nothing downloaded). `Measures register.tsv`, `SOURCES.md` and `Data source catalogue.md` (section 15) say so now.
- **Nothing is decided on the scope.** No company was removed, no target list was made, nothing was fetched. Open for the student: the way of narrowing (report, sections 4 and 5); the choices of the correctness check of the section above; whether the spot-check run goes on.
- **Deleted at 10:45 on 2026-11-27, at the student's yes (entries 373 and 374):** the three script files that the report's section 9 named as unnecessary (print_misses.py and compare_before_after_hits.py of the search methods; delete_partial_files.py of the essential items). They were untracked and cannot be brought back. Nothing else was deleted.
- **Missing stages of the pipeline** (report, section 8): a program for the values of the other company items by fiscal year (the tagged facts are on disk); a program that fetches the economy series that are not on disk; a program that fetches prices (bound by 500 symbols a month in the free plan).

## Added 2026-11-27 at 10:58: files committed on main at the student's order (decision record, entries 375 and 376)

- The AI committed the records, helper files, new code, the master split, the records of the downloads, the log evidence and the one-off work with the agent answers. What is in git, what was committed although the AI is not sure it is needed, and what was left out is in `File index.md`, section "What is in git". The hash is in the decision record, in the entry after entry 376.
- Not committed and still on disk: `Processed data/`, the downloaded data, the keys, the report texts.
- The AI did not push. The student plans to push and to delete code that is no longer needed afterwards.

## Added 2026-11-27 at 13:45: the Philippines, the catalogue, what is processed and checked, tiers, cost of the remaining work (decision record, entries 378 to 380 and the AI's entries after them)

- **The orders** (entries 378 to 380): update the catalogue with research; assess the Philippines with the PSA files the student downloaded; say how much is processed and checked; estimate time and cost of the remaining work; permission to analyse what leaving out tiers loses; hand rote work to cheaper helper agents or to scripts where quality does not fall.
- **Read first:** `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/report (written by the AI, 2026-11-27).md`, section 0. Its numbers are recomputed by `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/check_report_numbers.py` (103 checks; planted-error mode).
- **On disk now:** `Data downloads/PSA/` (the student's 11 files, copied in with hash checks; the originals are untouched in the student's folder of downloads, and deleting them is the student's); 25 lists of areas in `Data downloads/DBnomics/`; the SEC's notes data of April 2026 again.
- **Changed helper files:** `Data source catalogue.md` (new section 16), `SOURCES.md` (S076 to S078; a note in S048), `Measures register.tsv` (row E04) with its readable view written anew, `File index.md`, `Folder guide.md`. `General tools/economy_files.py` reads Excel files and the PSA's accounts (25 tests).
- **Tiers with every area read** (the table `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/economies - companies, series on disk, sources read, tier.tsv` of that folder supersedes the morning's): A 22 economies, B 16, C 3, D 26, E 9. Not yet in that table: the OECD's quarterly accounts by sector would move South Korea, Mexico and Colombia from B to A (catalogue, section 16.5).
- **Corrections on record** (report, section 9): the morning's size groups are wrong for companies that do not report in dollars; the effort level of helper agents started without a setting was "medium" by the transcripts.
- **Nothing is decided.** Open for the student, as before: the way of narrowing the collection; the choices of the correctness check; whether the agent reads go on at line 1,014. New facts for these decisions: the report's sections 4.3, 5.4 and 6. Also the student's: whether the notes file (178 MB) and the superseded view of the register are deleted; whether any economy series is fetched.
- **Missing stages of the pipeline, unchanged:** a program for the values of the other company items by fiscal year; a fetch of economy series; a fetch of prices. New and not built: a program that starts the agent reads without a main session (the report, section 6.2, computes what it would save).
- **Helper agents of this job:** three, Sonnet 5.5 at maximum effort; their documents and task files are in the folder; what the AI checked in them is in the report's section 8 and in the decision record.
- **Open and noticed at the end of this job (2026-11-27, 13:50):** `AI-NOTES.md`, the short list of at most 300 words, still shows the state of 2026-11-25 and stands at 297 words. Bringing it to today means cutting some of its lines; which ones is the student's choice, since the list serves the student's own statement on the use of AI. The AI changed nothing in it.
- **Added at 14:22 on 2026-11-27 (entries 383 and 384): "no stock symbol" does not mean no traded stock.** It means the project's key has no row for the company. 4,939 of the 11,684 companies without a symbol state a public float above zero in tagged facts (4,794 of them with profit by fiscal year), and 1,047 of 1,860 report texts of companies without a symbol name a trading symbol and a market. The report of the folder named above has this as section 12; tables: `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/companies without a symbol in the key that state a public float above zero.tsv` and the table of words in the report texts beside it. Not searched: the symbols of these companies, and a price source for them. Open for the student: whether a second key is built from the companies' own filings.

## Added 2026-11-27 at 14:51: coverage cut to tiers A, B and C; the pipeline's rote steps given to programs (decision record, entry 385 and the AI's entries after it)

- **The student decided (entry 385):** no second symbol key from the companies' own filings; tiers D and E "or lower" are out of data collection coverage; rote tasks go to scripts, and the AI may redesign the pipeline and edit helper files and memories for that; the main session may do a job itself when it is the best choice.
- **Coverage now:** 18,205 companies in 41 home economies (tiers A, B, C). Outside: 3,112 companies (85 in tier D, 61 in tier E, 2,966 without a home economy; the last by the AI's reading of "or lower"). Nothing was deleted and no table was cut; the programs pass over what is outside. Read `Collection coverage.md`; the table is `Processed data/Collection coverage/companies.tsv`, written by `General tools/collection_coverage.py build`.
- **Read before any collection job:** `Data collection pipeline.md`.
- **Agent reads:** the loop is a program now, `Ad hoc/2026-11-26 Search methods/run_agent_reads.py` (dry run without `--run`). It was tested with a stand-in and NOT run: the run is still paused (entry 363). In coverage and without an answer: 715 requests; the next is line 1,015 of the fixed order (company 1433564), because line 1,014 is of a company outside coverage. What a read costs with the lean start is not measured yet; a first run of a few companies, at the student's word, would show it in the program's log.
- **Tier C** (China, Malaysia, the Russian Federation): `Collection coverage.md`, section 6, says what an analysis would still need and how currency values come into common units (one fixed rate per currency; the yearly average of 2015 fits the World Bank's series).
- **Open for the student:** whether Taiwan, the Philippines and Puerto Rico stay outside (`Collection coverage.md`, section 5); whether the agent reads resume, and with which limits; the missing programs of stages 6, 12, 13 and 14 of the pipeline file.

## Added 2026-11-27 at 15:10: tier C stays; scripted fetch of economy series; missing measures; picking (decision record, entry 387 and the AI's entry after it)

- **The student decided (entry 387):** the cost of a read is not measured yet (no agent read is run); tier C stays in coverage; economy data may be fetched by script.
- **Built and run:** `General tools/fetch_economy_series.py` (stage 12 of `Data collection pipeline.md`). Six files fetched through the gate: the IMF's quarterly accounts for China, Malaysia and the Russian Federation, the OECD's household dashboard, and the IMF's real GDP and household consumption by the quarter from DBnomics. To fetch more, add a line to the list in the program and run `fetch`.
- **Explored, nothing decided:** how a model is told that a measure is missing (report of the folder of 2026-11-27, section 13: a flag and a wider prediction, never zero) and how to pick what passes through the pipeline (section 14: every covered company outside the United States and a cut of the United States; few or no agent reads).
- **Not done:** the tier table was not built again with the fetched series (Malaysia and the Russian Federation would move to tier B); prices, policy rates, exchange rates by the month and publication-date editions are not fetched; no company was drawn.

## Added 2026-11-27 at 15:46: the student's plan to limit the list to processed companies; counts, what is missing, time (decision record, entries 390 to 393)

- **The student's plan (entry 390), not an order yet:** limit analysis and collection to the companies processed so far in tiers A to C, and keep the companies of the United States that are processed. The student's goal as stated there: a profitability analysis and a prediction of the share price from the company and economy measures of `Measures register.tsv`.
- **Counts** (`Ad hoc/2026-11-27 Target list (processed companies in tiers A to C)/note (written by the AI, 2026-11-27).md`; "processed so far" is the AI's reading): 17,490 companies in 40 home economies; 16,103 with a profit figure; 8,783 of those with a stock symbol. 715 companies of the report-text path wait for an agent read and would fall off the list, so no agent read would be needed.
- **Fully processed: none.** Profit by fiscal year is in a table for 15,179; the values of the other company items are in no table (no program); prices are on disk for 4 companies (no program); no table of economy measures exists (no program).
- **Time:** everything but prices is hours: a pass over the tagged facts takes about 4 minutes, the missing economy files minutes, the publication-date editions about 1.3 hours; the three programs are not written. Prices under the provider's free plan (500 different symbols a month): 21 months for the 10,369 symbols of the companies with a profit figure and a symbol; 3 months for the 923 companies outside the United States with 5 or more fiscal years of profit and a listed price; under the provider's paid plan, less than a month.
- **"Free quota"** in the AI's earlier answer meant the price provider's limit, not the student's Claude seat.
- **The student's clarification (entry 391):** "model" in the order of entry 387 means a prediction model, an AI model or a statistical model; the student prefers flagging among the ways the AI listed. The AI had read it so. Tested was one straight-line model, on simulated cells; no neural network or other learned model was run, and on the real training cells the ways could not be told apart.
- **Corrections (entry 392):** real GDP by the quarter has 60 of 64 quarters for China and the Russian Federation, not 64 (that was GDP at current prices); symbols are now counted as different symbols that are in the provider's list.
- **Open for the student:** whether the plan becomes the rule of the coverage table, and with which reading of "processed so far"; which companies get prices first under 500 symbols a month, or another way (the note, section 6); the rulings that the missing programs wait for (the note, section 5); how a missing measure is given to a model (flagging preferred; whether the prediction is also made wider is not decided).

## Added 2026-11-27 at 16:07: coverage limited to the 16,103 processed companies that have a profit figure (decision record, entries 394 and 395)

- **The student decided (entry 394):** “Yes, the 16,103” in answer to the AI's question whether to limit the coverage table to the 16,103 processed companies that have a profit figure. The plan of entry 390 is now the rule.
- **The rule** (`Collection coverage.md`, section 3): a company is covered if its home economy is in tier A, B or C, it was processed when the list was limited, and it has a profit figure. What "processed" and "profit figure" mean is the AI's reading, which the student had before them.
- **The table** `Processed data/Collection coverage/companies.tsv` was built anew at 16:03: 16,103 covered companies in 40 home economies (tier A 14,505, tier B 759, tier C 839; training side 12,870, test side 3,233). 2,102 companies of tiers A to C left coverage: 715 that waited for an agent read and 1,387 processed without a profit figure. Portugal has no covered company. Nothing was deleted; the earlier table is kept beside it under a name that says so.
- **The list is fixed:** the coverage tool refuses a build that would change the set of covered companies unless `--covered-set-may-change` is given.
- **Agent reads:** none is needed. All 810 requests without an answer are of companies outside coverage; the program of the reads finds nothing to do.
- **Still to do for the covered companies** (nothing of it is ordered): the join of the report-text answers for 924 companies; the values of the company items other than profit; prices (8,783 covered companies have a symbol; 21 months under the price provider's free plan); the economy series that are not on disk and the table of measures. See `Ad hoc/2026-11-27 Target list (processed companies in tiers A to C)/note (written by the AI, 2026-11-27).md`, sections 3 to 6.
- **Open for the student:** how prices are fetched under 500 symbols a month (the note, section 6); the rulings that the missing programs wait for (the note, section 5); how a missing measure is given to a model (flagging preferred, entry 391; whether the prediction is also made wider is not decided).

## Added 2026-11-27 at 16:21: price sources and the targeting of the price collection (decision record, entries 396 and 397)

- **The student asked** whether there is another source of prices, naming the Alpha Vantage key, and ordered mechanisms that make the companies targeted as diverse as possible, the data collected as telling as possible for profitability and price, and the use of tokens and limits efficient.
- **Other sources:** Alpha Vantage (free key: 25 requests a day, monthly adjusted prices; the key goes only inside the address, which the student permitted for one trial only, entry 64; a new word is needed). Without limits but coarser, from the SEC: Form 13F values at quarter ends and the public float once a year (`Data source catalogue.md`). With both providers about 1,261 symbols a month instead of 500.
- **Built, tested, not run:** `General tools/price_collection.py` (read `Data collection pipeline.md`, section 5). Weights measured on the training side: size 0.2368, kind 0.1698, industry division 0.0942, listing 0.0603, home economy 0.0339. Queue: 8,679 companies, 10,365 different symbols. The first 493 symbols (what is left of November at Tiingo) hold 478 companies in 38 home economies and 91.0 percent of F; a keyed random order holds 402 companies in 21 economies and 72.4 percent.
- **Open for the student:** whether the fetch starts, and with how many symbols; whether Alpha Vantage is used (the key in the address); whether the features, the outcomes and F of the tool are the ones wanted. The register's rows P01 and P02 still name no program; they are to be updated when prices are fetched.

## Added 2026-11-27 at 16:36: the student ordered the remaining collection; what runs and how to go on (decision record, entries 398 and 399)

Written by the AI (Claude Fable 5.2). The student permitted (entry 398) the join of stage 10 if still needed, the values of the other company items (stage 6), prices (stage 13), all remaining economy series (stage 12) and the tables of measures (stage 14), adjusted to the providers' limits; and (entry 399) every available source, also Alpha Vantage with its key inside the address (only through the gate's option `--key-in-address-file`; the AI does not open the key file).

**Order of work (a later session goes on at the first step that is not marked done):**

1. Prices at Tiingo: first batch of 50 symbols started at 16:30 with `General tools/price_collection.py fetch --max-requests 50 --run` (log: `Processed data/Price collection/fetch log.tsv`). Then a paced loop (a new command of the price tool, to be written) that takes 50 symbols an hour until the month's 493 new symbols are used, and 25 symbols a day at Alpha Vantage (companies with a current ticker only, because Alpha Vantage gives a reused symbol's newest holder: its file for MON on disk is not Monsanto).
2. The download gate gets a lock, so that two programs can never fetch at the same moment.
3. Economy series: `General tools/fetch_economy_series.py list` shows what its list holds; the remaining series (prices by the month, policy rates, exchange rates, publication-date editions, household income of South Korea, Mexico and Colombia, the U.S. candidates for private GDP generation and for wages) are to be added to its list and fetched.
4. Stage 6 (values of the other company items by fiscal year from the tagged facts), then the join of stage 10 for the 924 covered companies whose profit figure is only in the report-text run, then stage 14 (tables of measures). The open points of the register are not decided by the AI: the tables carry values and name what stays open.
5. Records: log entry, pipeline file, file index, folder guide, this file.

**Usage of the AI plan at 16:27:** five-hour limit 95 percent (new at 17:20), weekly 92 percent (new on 2026-11-29 at about 06:00), weekly Fable 61 percent. If the session stops at a limit, nothing is lost: every program reads what is on disk and goes on from there.

## Added 2026-11-27 at 16:44: state when the usage limit was reached (decision record, entry 400)

- **Running without the AI:** the economy fetch, `General tools/fetch_economy_series.py fetch --max 700`; output in `Processed data/Economy collection/`. If it was interrupted, the same command goes on where it stopped; a file named `STOP economy fetch` in `Data downloads/` ends the publication-date part.
- **Prices:** 50 symbols on disk from the first batch. Next: `General tools/price_collection.py collect --hours <n>` (new; paces Tiingo at 50 an hour and Alpha Vantage at 25 a day; ends by itself; a file named STOP in `Processed data/Price collection/` ends it). Run its tests first (`General tools/test_price_collection.py`; result at 16:43: tests | 30 | failed | 0 ). Tiingo allows the next batch from about 17:33.
- **Still to do, in this order:** update `Checks/check_price_queue.py` so that it counts price files of Alpha Vantage; stage 6 (values of the other company items); the join of stage 10; stage 14 (tables of measures); then the pipeline file, the file index, the folder guide, `SOURCES.md` and the register rows P01 and P02.
- **For the student to decide:** whether the BLS file with the misleading name is retired; the stray folder moved to the AI's scratchpad needs nothing.

## Added 2026-11-27 at 17:46: item values and tables of measures built; the price loop runs (decision record, entry 401)

Written by the AI (Claude Fable 5.2). The student did not answer the question of 16:44; the AI went on under the order of entry 398 (its reading, stated in entry 401).

**Runs now.** The paced price loop, started at 17:24 from the project folder: `General tools/price_collection.py`, command `collect --hours 12`. Printed output: `Processed data/Price collection/collection loop run of 2026-11-27 17.24 (output of the program).txt`. It costs no AI tokens. It ends by itself (Tiingo's symbols of the month used up, or 12 hours); a file named STOP in `Processed data/Price collection/` ends it sooner. If it was stopped, the same command goes on where it stopped: it counts from its log what the limits still allow. The economy fetch of 16:43 has ended; nothing of its list is left.

**Built in this stretch (commands in the programs' texts).**
- Stage 6: `General tools/find_item_values.py` -> `Processed data/Company item values/`.
- Stages 10 and 14: `General tools/build_measure_tables.py` (commands companies, prices, economies) -> `Processed data/Tables of measures/`. The join of the report-text answers is inside the command companies.
- Check: `Checks/check_measure_tables.py` (9 checks, none failed at 17:44).

**When more prices are on disk.** Move the two price tables, their record and their printed output from `Processed data/Tables of measures/` into a folder whose name says that they are superseded; run `build_measure_tables.py prices`; run `Checks/check_measure_tables.py`. After the loop has ended (it measures the queue anew at its end): run `Checks/check_price_queue.py`, which now counts the price files of Alpha Vantage.

**Known faults, not repaired.**
1. The guard for Alpha Vantage in `General tools/price_collection.py` (function symbols_for_second_provider) tests the listing of the company, not of the symbol: ended symbols of companies with a current listing were sent (BV, LTMAY) and came back with a later holder's prices. Repair before the next batch at Alpha Vantage: give it only symbols whose own row of the key is not ended.
2. The queue counts a symbol as fetched although the file holds a later holder's prices (Tiingo: MON, DOLE, AIFU; Alpha Vantage: BV, LTMAY). `Processed data/Tables of measures/price files by company and symbol.tsv` marks them (column file_overlaps_the_key_trading_dates); the price table gives them no row.
3. Not brought up to date: `SOURCES.md` and `Folder guide.md`. (The rows of `Measures register.tsv` and its readable view were brought up to date at 17:48; decision record, entry 402.) Of the two warnings of the helper-file check that entry 400 could not explain, one names a superseded readable view that is no longer on disk; the other is not explained.
4. The BLS file with the misleading name (entry 400) is still on disk; whether it is retired is the student's decision.

**Open, the student's.** The rulings of the register (share count, purchase obligations, zero rule of capital expenditure, private GDP, market value); P03 to P05 wait for them. Stage 11 (check of correctness on a sample). Whether the loop is started again in December, when Tiingo allows 500 new symbols.

## Added 2026-11-27 at 18:26: the price queue repaired; the collection started again for economies, then companies (decision record, entries 403 and 404)

**The order (entry 403, message of 18:05:44).** “Yes, and if no other errors remain after, start the data collection pipeline for both jurisdictions and then businesses.” The AI's reading of it stands in entry 403 and is not confirmed by the student.

**What runs now.** The paced price loop, started at 18:24 with `collect --hours 77` (background task `bkrzw94d2` of the session; output `Processed data/Price collection/collection loop run of 2026-11-27 18.24 (output of the program).txt`).

- Tiingo: 50 symbols an hour until the month's 500 are used (393 were left at 18:20); first batch at 18:37:37.
- Alpha Vantage: 25 requests a day; the next batch at about 17:25 on 2026-11-28.
- It ends by itself on 2026-11-30, before December. Whether it is started again in December is the student's decision.
- A file named STOP in `Processed data/Price collection/` ends it sooner. It runs only while this computer and the session's app stay on.

**When the loop has ended, or after any batch.** The four steps stand in `Data collection pipeline.md`, section 5, last point ("After a fetch").

**What was repaired (entry 404).**

1. `General tools/price_collection.py`: Alpha Vantage gets only symbols whose own row of the key says "current"; a symbol counts for a company only where the dates fit the company's rows of the key; a new table flags the pairs without prices; a current symbol with an empty file at Tiingo stays open for Alpha Vantage; the text at the top of the tool is up to date.
2. `General tools/build_measure_tables.py`, command prices: a pair of company and symbol is tested against all of its rows of the key (company 1413855 had got no price row).
3. `Checks/check_price_queue.py` works the new rule out anew (18 checks); the tests of the two tools have 37 and 20 cases.

**Corrections of the section of 17:46 and of entry 401.**

- Of the five price files named there as holding a later holder's prices, two were fetched for the current holder and are right for it (DOLE for Dole plc, BV for BrightView Holdings); they only give nothing to the earlier holders of the symbol. AIFU is one company with two rows of the key. MON and LTMAY hold no prices of the company they stood for.
- 126 companies had a price file under one of their symbols; 120 had a row in the price table of 17:44, and 121 have one in the table of 18:21.

**Economies.** `fetch_economy_series.py fetch` at 18:24: 25 files on disk, 16 selections complete, nothing fetched. Still without a file: the IMF columns of E01 and E02 (the IMF's DataMapper refuses the download gate, `SOURCES.md` S040; another interface of the IMF was not tried for them).

**Errors and gaps that remain.**

1. `Checks/check_gemini_stock_take.py` cannot run: its document was deleted from the working folder by the student on 2026-11-27 (entry 378). It does not touch the collection.
2. The helper-file check prints two warnings for entry 403, which quotes the AI's own question in the quotation marks kept for the student's words. The entry cannot be edited (the log is append-only).
3. `SOURCES.md` and `Folder guide.md` are not brought up to date for the work since 16:25. `General tools/fetch_economy_series.py` has no test file.
4. The BLS file with the misleading name is still on disk (the student's decision). The tables program does not read it.

**Open, the student's.** As in the section of 17:46; and whether the loop is started again in December.

## Added 2026-11-30 at 08:28: resumed after a restart; the loop of 2026-11-27 had fetched nothing; it runs again today (decision record, entries 406 and 407)

**What happened.** The computer and the app were closed after the last message of 2026-11-27. The price loop started at 18:24 that day was a background task of the session and ended with it, before its first batch (18:37:37). Nothing was fetched between 17:37 on 2026-11-27 and 08:22 on 2026-11-30. The session's scratchpad under /tmp was emptied by the restart.

**What runs now.** The paced price loop, started at 08:22 on 2026-11-30 with `collect --hours 15.5` (output `Processed data/Price collection/collection loop run of 2026-11-30 08.22 (output of the program).txt`).

- First batches: Tiingo 50 of 50 accepted; Alpha Vantage 24 of 25 accepted.
- Tiingo goes on with 50 symbols an hour until the 393 symbols of November are used; by the AI's estimate that is at about 15:30.
- The loop ends before midnight, so that December stays the student's decision.
- It stops if the app or the computer is closed. A file named STOP in `Processed data/Price collection/` ends it sooner.

**When it has ended.** The steps of `Data collection pipeline.md`, section 5, last point ("After a fetch"): set the price tables aside, build them anew, run the two checks.

**Lessons for a session that resumes after a break** (the AI's own working rules).

1. Look at the disk before trusting the last message of the session: outputs of programs, the fetch log, file times.
2. A background task of the session does not outlive the app. What has to run while the app is closed needs another way of running, which the student has to choose.
3. Nothing that is to be kept goes into the scratchpad under /tmp.
4. Read the helper files again before acting: the session holds a summary of its earlier part, not the earlier part.

**Open, the student's.** As in the section of 18:26 on 2026-11-27. The question of December is due now: on 2026-12-01 Tiingo allows 500 new symbols.

## Added 2026-11-30 at 09:24: December is decided; the tool is ready for the end of a month (decision record, entries 409 and 410)

**The decision (entry 409, message of 09:17:42).** “Yes, continue”: the price loop goes on in December.

**What runs now.** Still the loop of 08:22 (`collect --hours 15.5`). It holds the tool as it stood at 08:22; the change of 09:21 does not touch it. It ends by itself when the 393 symbols of November are used, at about 15:30 by the AI's estimate.

**What the session does when that loop has ended** (or the next session, if the app was closed before):

1. The steps "After a fetch" of `Data collection pipeline.md`, section 5: set the price tables aside, build them anew, run `Checks/check_measure_tables.py` and `Checks/check_price_queue.py`.
2. Start the loop for December: `General tools/price_collection.py collect --hours 744`, as a background task, with its output written to `Processed data/Price collection/` under the name "collection loop run of <date> <time> (output of the program).txt".
3. Log both.

**What the December loop will do.** Alpha Vantage: 25 requests every 24 hours. Tiingo: nothing until December has begun on all three clocks of the tool (16:01 on 2026-12-01 here), then 50 symbols an hour until 500 are used. It orders the queue anew after every 100 new price files.

**Changed in the tool on 2026-11-30 at 09:21** (`General tools/price_collection.py`; tests: 41 cases, none failed): the month is counted on three clocks; an answer is judged by its content at both providers; the loop waits for a new month instead of ending. Details: `Data collection pipeline.md`, section 5, the addition of today.

**Not decided:** a way to keep the loop running while the app is closed. The AI named the options to the student at 08:36; no choice was made.

## Added 2026-11-30 at 09:49: the IMF data portal read; the IMF columns of E01 and E02 are in the table; coverage unchanged (decision record, entries 411 and 412)

**The order (entry 411, message of 09:25:04).** The student permitted the IMF's data portal as a source, research on economies outside coverage, and a wider coverage where the data meet the required timeline, granularity and usefulness. The AI's reading stands in entry 411.

**What is new on disk.**

- `Data downloads/IMF/`: 26 files of 2026-11-30 from the IMF's interface for programs (source S079).
- `Processed data/Tables of measures/economy measures.tsv`: built anew at 09:43:56 with 153,022 rows. New rows have the source "IMF": E01 (government debt, 40 covered economies), E02 (private debt, 39), E05 (real GDP by the quarter, 39) and supporting series.
- `Ad hoc/2026-11-30 IMF data for the gaps of the economies/`: the AI's note, the program, its table and its check.

**What the scan found, in one line each.** The details and the counts are in the note of that folder.

- Debt: the IMF fills its columns of E01 and E02.
- Output and private consumption by the quarter: for 38 and 37 of the 40 covered economies.
- Household income, spending by category, wages: not in the IMF's portal.
- Coverage: unchanged. No economy changes its tier under the rule as it stands. What a change of the rule would add is in `Collection coverage.md`, section 5, point 7; the change is the student's decision.

**Rule learned in this stretch (the AI's own).** A helper file cites a log entry only after the entry is written: the register's check refuses a number beyond the last entry, and then writes no readable view.

**Unchanged from the section before:** the price loop of 08:22 runs; what follows when it ends is listed there.

**Open, the student's.** Whether a yearly debt series of the IMF may stand in for the BIS's quarterly one in the tier rule (it would bring in up to 28 economies with 68 processed companies that have a profit figure). The open rulings of the register. Stage 11.

## Added 2026-11-30 at 10:09: the coverage is wider: 16,171 companies in 64 home economies (decision record, entries 413 and 414)

**The decision (entry 413, message of 09:57:42).** “Yes, widen”: the IMF's yearly debt series may stand in for the BIS's quarterly one in tiers B and C. The AI's reading of the details stands in entry 413. The AI had expected little gain from widening and had said so.

**What changed.**

- `General tools/collection_coverage.py`: the tier rule; 30 tests.
- `Processed data/Collection coverage/`: built anew at 10:01. 68 companies entered, none left. 27 economies have tier B or C through the IMF's series; 24 of them have a covered company.
- `Collection coverage.md`: sections 2 to 5, 7 and 8; its check passes (33 checks).
- Item values, company tables and economy table: run again for the wider coverage. The numbers are in `Data collection pipeline.md`, the paragraph before section 3.
- Price queue: ordered anew at 10:02. 29 of the 68 new companies have a symbol to fetch; 23 of them stand within the first 500 ranks.

**What runs.** The price loop of 08:22, unchanged. It reads the queue before every batch, so the batches from 10:30 on ask for the new companies first. What follows when it ends is in the section of 09:24.

**What the 24 new economies lack.** A debt series by the quarter (all). A series of household income (23). Real GDP by the quarter in the IMF's files (6). These gaps have to be flagged for a model; nothing was filled in.

**Not done.** The price tables (no price of a new company is on disk yet). The OECD's publication-date editions for the new economies. `Folder guide.md`.

**Open, the student's.** The open rulings of the register. Stage 11. Whether Taiwan (38 companies) and Puerto Rico (14) are to be brought in from other sources: the IMF's files do not hold what the rule asks for.

## Added 2026-11-30 at 10:14: a stand-in keeps its own column (decision record, entries 415 and 416)

**The rule (entry 415, message of 10:10:06).** “When you have columns from the IMF stand in for the BIS columns, they should be in separate columns so that any analysis or model can find out which measures cover a quarter and which measures cover a year.” The AI's reading stands in entry 415; rule 7 of `Data collection pipeline.md`, section 1, holds it for the programs.

**State.** The long table of economy measures already kept every source and frequency apart. New in `Processed data/Tables of measures/`: the list of columns (180 columns: 28 by the quarter, 10 by the year, 142 by the month) and the two debt measures in columns, one table by the quarter (the BIS's two columns, 40 economies) and one by the year (the IMF's two and the World Bank's one, 64 economies). `Checks/check_measure_tables.py` has 12 checks; none fails.

**After the economy table is built anew,** run `General tools/build_measure_tables.py columns --overwrite` as well, after setting its three tables aside.

**Open.** No wide table exists for measures other than debt; four series kinds hold more than one frequency in the long table (entry 416). The check of the note of 2026-11-27 on the target list stops with an error since the IMF's files of today lie in the folder it reads; it is not repaired.

## Added 2026-11-30 at 10:17: household income of the OECD sector accounts added; what is next for the jurisdictions (decision record, entries 417 and 418)

**The order (entry 417, message of 10:14:27).** Fill in more and finer data on the covered jurisdictions, beside the running price collection, without keeping every raw file for good. Projections stay out (confirmed).

**Done.** `General tools/fetch_economy_series.py` has one more selection (the OECD's quarterly accounts by sector, household income; 3 files, 940 kilobytes). The economy table has 197,480 rows; 26 covered economies have a household income series, South Korea, Mexico and Colombia among them. The checks pass (12).

**How to fetch beside the price loop.** Both use the download gate, one fetch at a time. Keep an economy fetch short and run it between the loop's hourly batches: a request of the loop that waits more than 300 seconds ends the loop.

**Next, not started.**

1. The table of readings and the tier of South Korea, Mexico and Colombia (tier B to A; no coverage changes).
2. Debt by the quarter for the 24 economies that entered on 2026-11-30 (a candidate source: the quarterly public sector debt of the World Bank and the IMF; not read yet).
3. Household income for the 38 covered economies without a series; wages and consumer spending by category outside the United States; Hong Kong's quarterly accounts.
4. A store of extracted series, so that raw economy files can be retired with the gate's command retire (record in `Data downloads/Deleted files.tsv`). Until then every raw file stays: the economy table is built from them. A retirement needs the student's yes for the files named.

## Added 2026-11-30 at 10:25: the store of extracted economy series exists; no raw file is retired (decision record, entries 419 and 420)

**The decision (entry 419).** “Yes, build it”: build the store. It is no yes to a deletion.

**State.** `Processed data/Economy series/` holds every series that the economy table uses (all areas, from 2000 on; 327,276 rows; 2.6 megabytes packed) and a record of the 36 raw files it was read from (173 megabytes). The economy table built from the store alone has the same bytes as the one built from the raw files.

**How to use it.** After a new fetch: `General tools/build_measure_tables.py extract --overwrite` (set the store aside first), then `economies` as before, or `economies --from-store` where raw files are gone.

**Before any raw file is retired.** (1) The student's yes for the files named. (2) Checks K09 to K11 of `Checks/check_measure_tables.py` must read the store's record instead of the raw files. (3) Retire with `General tools/download_gate.py retire`, which records the file in `Data downloads/Deleted files.tsv`. The store holds only the series in use: a retired file has to be fetched again for any other series.

**Decided at 10:25:53 on 2026-11-30 (decision record, entry 421):** “Keep until final”: the 36 raw economy files stay on disk until the measures are final. Run `extract` after every new economy fetch so that the store stays in step.

**Added at 10:28 on 2026-11-30 (decision record, entry 422):** government debt by the quarter from the World Bank (quarterly public sector debt) is on disk and in the economy table as a supporting series with its own source: 43 covered economies, among them 12 of the 24 new ones with 48 or more quarters. The economy table has 200,040 rows; the store was written again (37 raw files). Still open from the list above: the table of readings and the tiers; private debt by the quarter for the new economies; household income for 38 economies; wages and spending by category outside the United States; Hong Kong. `SOURCES.md` lacks entries for the two sources of today after S079 (the OECD sector accounts at DBnomics; the World Bank quarterly public sector debt).

## Added 2026-11-30 at 10:57: the models behind the information estimates described; the student's recollection checked (decision record, entries 423 to 426)

- **The order (entry 423):** check a recollection, find the files that show what was done and decided, update the helper files, and describe the model with equations, definitions, data sources and assumptions.
- **The recollection:** right that small models with equations were used to judge what groups of companies add; not right that a price was predicted, that anything was drawn from strata for these estimates, or that accuracy was measured by group. Details and where the parts may come from: `Ad hoc/2026-11-30 Models behind the information estimates/description (written by the AI, 2026-11-30).md`, section 0.
- **Written:** that description with its number check `Ad hoc/2026-11-30 Models behind the information estimates/check_description_numbers.py` (78 checks, none failed). No new analysis; no table of the project replaced.
- **To watch:** the price outcome joins the queue's weights at the loop's next re-ordering (208 training companies had it at 10:37; 200 are needed). The weights of the home economy and of the industry division then change most. The description's section 4.6 has the numbers and two cautions.
- **Not repaired, the student's to say:** the estimator of T2 in the tier analysis of 2026-11-27 (8.43 as programmed, 8.85 with one set of cells for both of its parts); the queue's second outcome compares two fiscal years without testing their currency.
- **Not started, the student's to choose:** the shares of information by set for the tiers as widened on 2026-11-30; a learning curve on the training side (the first k companies of the queue against k random ones, scored by the log10 likelihood of a fitted model), which is the nearest thing to the procedure the student remembered.
- **`AI-NOTES.md`:** its list of 297 words still shows 2026-11-25; a note above its line says so. Which lines give way to newer ones is the student's choice.
- **Next for a session:** unchanged from the sections above: when the price loop ends, set the price tables aside, build them anew, run the two checks, and start the loop for December.

## Added 2026-11-30 at 11:06: the selection criteria stated at the student's question (decision record, entries 427 and 428)

- **The question (entry 427):** which criteria select the companies whose data are processed, and whether any of them chooses by a measure of the business so as to gain information.
- **The answer (entry 428):** coverage is decided by what data exist: a home economy in tier A, B or C, processed by 15:59 on 2026-11-27, and a profit figure. No condition weighs what a company would add. The order of the price fetch is the one step with an objective of the kind of information; it orders and does not change who is covered. `Collection coverage.md`, section 5, point 8 says so.
- **No rule was changed.** Whether the rule should weigh what a company adds (fiscal years, other items, a stock symbol, companies already covered in the same economy and industry) is the student's to say.

## Added 2026-11-30 at 12:04: options drafted for a rule that weighs what a company adds (decision record, entries 429 and 430)

- **The order (entry 429):** the student's answer “Yes, draft options” to the AI's question whether to draft options for a coverage rule that weighs what a company adds.
- **Written (entry 430):** the note `Ad hoc/2026-11-30 Options for a coverage rule that weighs what a company adds/note (written by the AI, 2026-11-30).md`; the program `Ad hoc/2026-11-30 Options for a coverage rule that weighs what a company adds/options_for_coverage.py` (run of 11:50, nine tables, printed output in the folder); the check `Ad hoc/2026-11-30 Options for a coverage rule that weighs what a company adds/check_note_numbers.py` (150 checks, none failed).
- **Main findings:** for the 16,171 covered companies the company data are processed, so choosing companies saves a scarce resource only in the price fetch (8,219 companies to fetch, 9,975 symbols, 20 months at 500 a month). What a company adds depends on the relation: a spread over home economies for relations with economy measures, the number of companies and of their years for relations with prices. The queue as built gives the most of both among the options, and within a group of equal features it takes the companies with more years first, which is a pick and not a draw. Business measures separate the price outcome among the 239 training-side companies with prices on disk, and the orders already spread the companies almost evenly over their fifths.
- **The AI's recommendation, not a decision:** keep the covered list and add a table of marks (option A1); count every company once in the price queue (option P1); no business measure in the order for now.
- **Waiting for the student:** which of A0 to A3 and of P0 to P3; how far the fetch goes; whether companies that are no operating business stay in analyses and in the price fetch; the seed text if P3 is chosen.
- **Nothing was changed:** the coverage table, the price queue and the running loop are as they were. If P1 is chosen: the count in the function `units_of` of `General tools/price_collection.py`, `Checks/check_price_queue.py` brought in step, the queue built anew, and the loop started again, because it holds the program as it was at 08:22.
- **Next for a session:** unchanged from the sections above: when the price loop ends, set the price tables aside, build them anew, run the two checks, and start the loop for December.

## Added 2026-11-30 at 12:30: the price fetch is to end after one run of eight hours on 2026-12-01; work stopped early (decision record, entries 431 and 432)

- **The order (entry 431):** company data are to be collected only as far as one run of eight hours on 2026-12-01 reaches, and the order of that run is to keep as much variance over strata and measures as possible, with a random element. The loop for the whole of December (entry 409) is not started.
- **Stopped early (entry 432):** the usage limit of the student's account was reached. Entry 432 holds what was found and what is left.
- **Found so far:** 193 symbols were left of Tiingo's 500 for November at 12:26; today's loop takes them and then ends by itself. By the tool's rule on the month's clocks, a run on 2026-12-01 can fetch at Tiingo only from 16:01; eight hours from 16:00 give about 400 symbols (an estimate, not yet simulated).
- **Not done:** the simulation of the run for several starting hours; the comparison of candidate orders and the check of the student's presumption; the order as a tool; the note. The design the AI had begun: a keyed draw in which a company's chance grows with what it adds to the spread over strata and measures, given the companies that have prices, with the companies placed by their keyed fraction divided by their chance; `collect` would then run with `--no-rebuild` on that order.
- **When today's loop ends:** set the price tables aside, build them anew, run the two checks (the steps of `Data collection pipeline.md`, section 5). Do not start the loop for December.
- **Waiting for the student:** the hour at which the eight hours begin (16:00 gives the most); whether today's loop runs to its end; whether the second provider takes part; the seed text of the draw.

## Added 2026-11-30 at 13:47: THE RUN OF 2026-12-01 AT 16:00, and the keyed draw that orders it (decision record, entries 431 and 433 to 435)

**CHANGED A THIRD TIME IN THE SAME POINT on 2026-12-01 at 08:23 (decision record, entries 465 and 466): the queue file of points 2, 4 and 5 is now the one of the LAST section of this file (`price queue of the keyed draw, without the 293 companies left out by 07.57 on 2026-12-01 (rows left out, nothing else changed).tsv`); the files named in the next two paragraphs are superseded.**

**CHANGED AGAIN IN THE SAME POINT on 2026-11-30 at 22:46 (decision record, entries 461 and 462): the queue file of points 2, 4 and 5 is now the one of the LAST section of this file (`price queue of the keyed draw, without the 165 companies left out by 22.27 on 2026-11-30 (rows left out, nothing else changed).tsv`); the file named in the next paragraph is superseded.**

**CHANGED IN ONE POINT on 2026-11-30 at 21:24 (decision record, entries 459 and 460): the queue file of points 2, 4 and 5.** The run reads `Processed data/Price collection/price queue of the keyed draw, without the companies left out on 2026-11-30 (rows left out, nothing else changed).tsv`, not the file named below. The command to use is in the last section of this file, whose title begins "THE RUN OF 2026-12-01 AT 16:00 READS ANOTHER QUEUE FILE". Everything else of this section holds.

**For the session that the student prompts at 16:00 on 2026-12-01.** Work from the variant folder. The run is the last price fetch of the project (entry 431).

1. **Check:** no collection loop is running (`pgrep -fc "[p]rice_collection.py collect"` prints 0) and no file named STOP lies in `Processed data/Price collection/`.
2. **Do not build the queue of the draw anew.** `Processed data/Price collection/price queue of the keyed draw.tsv` was written at 13:40 on 2026-11-30 (its SHA-256 begins 54c93d2452c5ca14); the symbols fetched on 2026-11-30 and those of this run are one draw. Build it anew only if the student says so (for example for another power).
3. **Optional, no request is made:** `General tools/price_draw.py capacity --start "2026-12-01 16:00:00" --hours 8` should print 400 requests at the first provider and 25 at the second.
4. **Start the run as a background task:**

```
ulimit -v 4000000 && timeout 30000 /home/joachim/Downloads/python_venv/.venv-3.14/bin/python -I -B "General tools/price_collection.py" collect --hours 8 --queue-file "Processed data/Price collection/price queue of the keyed draw.tsv" --second-provider-takes-next > "Processed data/Price collection/collection loop run of 2026-12-01 16.00 by the queue of the keyed draw (output of the program).txt" 2>&1
```

5. **Look at the first lines of the output:** they must name `price queue of the keyed draw.tsv` and show a batch of 50 at the first provider, then a batch of up to 25 at the second. Eight batches follow one another about 63 minutes apart; the last begins at about 23:21. A start before 16:00 makes the loop wait for 16:01; a later start still gives eight batches with `--hours 8`.
6. **When the run has ended:** `General tools/price_collection.py queue --overwrite` (the price tool's own queue, so that its check describes the files on disk); set the price tables aside under a name that says so and build them anew with `General tools/build_measure_tables.py prices`; run `Checks/check_measure_tables.py` and `Checks/check_price_queue.py`; write the result into the decision record. Start no further loop.
7. **Log the student's prompt and the start** as the rules of the decision record ask (a copy of the student's messages first).

**State on 2026-11-30 at 13:47:**

- **The pause (entry 434):** the loop on the price queue as built was ended at 13:24 with the stop file; nothing was lost.
- **The order (entry 435):** a keyed draw at power 1 for 568 symbols (143 on 2026-11-30, 400 and 25 on 2026-12-01). 382 companies had prices when it was built; the stretch planned holds 522 more. Note: `Ad hoc/2026-11-30 Keyed draw for the last price fetch/note (written by the AI, 2026-11-30).md`.
- **Running:** a loop on the queue of the draw for the 143 symbols of 2026-11-30, first provider only, started at 13:40 (background task of the session; printed output in `Processed data/Price collection/`). Its first batch of 50 was accepted; two batches follow (50 and 43). It ends by itself when November's 500 are used up.
- **When that loop has ended:** build the price tool's own queue anew, set the price tables aside and build them anew, run the two checks (the steps of point 6).
- **The student's to say, not blocking:** whether the power stays 1 for the run of 2026-12-01 (power 2 keeps more variance and makes the chances more unequal; the note's section 4 has the numbers); whether companies that are no operating business stay in the draw.
- **No longer planned:** the loop for the whole of December.

## Added 2026-11-30 at 14:18: the helper files completed for a reader who repeats or judges the work; the commit of 2026-11-30 (decision record, entries 436 and 437)

- **The order (entry 436):** write down what the AI's answer on the keyed draw held, so that the steps can be repeated and the parts of the student and of the AI can be judged; then commit helper files and code, without the keys.
- **Added:** `Data collection pipeline.md`, section 6 (the steps of the price fetch in order, the four measures of what a company adds in one list, who decided what, what a reader can check); a note on the stage 13 row of its table; rows in `File index.md` and its section "What is in git"; an addition to the list of open decisions at the end of `AI use and decision record.md`; copies of three records of the price fetch and a check that needs only files in git, in `Ad hoc/2026-11-30 Keyed draw for the last price fetch/`.
- **The student changed the description of the project** in `W6 Alignment. Beyond PAI.ipynb` on 2026-11-30 (commits of 13:53 and 14:05, not the AI's). The AI read its cells 36 to 44 at 14:13: the project is now described as a comparison of stock price prediction models with one month to five years between predictions; cells 40 to 42 describe how the list of companies was trimmed and ordered; cell 43 is a heading on measures of information gained by adding a company, and cell 44 is empty. Section 6.2 of `Data collection pipeline.md` holds those measures in one list.
- **Still running at the time of the commit:** the loop on the queue of the draw for the 143 symbols of 2026-11-30 (second batch due at 14:43). The steps for when it ends, and for the run of 2026-12-01, are in the section above this one.

## Added 2026-11-30 at 14:36: the student's understanding of the spread checked; two questions answered (decision record, entries 439 and 440)

- **The answer:** `Ad hoc/2026-11-30 Keyed draw for the last price fetch/answer on how the spread was measured (written by the AI, 2026-11-30).md`, with its program and check beside it.
- **What it says in short:** no average by stratum and no variance inside a stratum was computed; what is compared with and without a company is the information of the whole set. The 382 companies that had prices are far from a random set (none of 200 random sets came near them). Against a draw with the same chance for all, the keyed draw had more information and a lower loss in 200 of 200 repeated draws; whether that makes price models more accurate is not measured.
- **Named and not carried out, the student's to choose:** to fit each model on all companies with prices and on the drawn companies alone, weighted with one over the chance.
- **Not in git:** everything written after commit c6cbf8a of 14:22 (entries 438 to 440, this section, the answer with its program, tables and check).

## Added 2026-11-30 at 15:46: what a "level" is; one full explanation of how the AI estimated what a company adds (decision record, entries 441 and 442)

- **The question (entry 441):** what a "level" is in the AI's answer and in three of its documents. A level is one group of a company feature (home economy, industry division, size, kind, listing, band of years) or one fifth, or the group "no value", of a business measure; every company has exactly one of each. The AI's texts had used the word in four senses, and "strata" for the six features of the keyed draw; the meanings are fixed in section 0.1 of the description named below.
- **The order (entry 441):** bring the description of the models up to date, or the file that explains more completely, and bring the explanations together. No file held all of it, so the description became the one full explanation: `Ad hoc/2026-11-30 Models behind the information estimates/description (written by the AI, 2026-11-30).md`. It covers five estimates (information on a slope; F of the price queue; volume for a price outcome; spread of a business measure; information in bits of the keyed draw), each with its equations, the file behind each term, its assumptions and what one more company adds. Its check had 151 checks at its run of 15:45 and has 152 since its run of 15:53, none failed.
- **Where the shorter texts are:** the options note, the keyed-draw note and the answer of 14:36 keep their text and point to the description at their head; `Data collection pipeline.md`, section 6.2, is the short list of the five; the head of `General tools/price_draw.py` was reworded (words only).
- **Three things a later session should know.** The estimate of the keyed draw rates companies with a missing measure highest, because "no value" is a level of its own (10 companies of the frame; 1 in the stretch as written). The five estimates do not agree on which order of the fetch holds most. None of them was tested against the accuracy of a prediction.
- **The run of 2026-12-01 at 16:00 is not changed by any of this.** Its steps are in the section of 13:47 above, whose title is in capital letters. The queue of the keyed draw stays as written at 13:40 and is not built anew.
- **A trap for whoever copies the fetch log into git again.** Two checks read the newest file in `Ad hoc/2026-11-30 Keyed draw for the last price fetch/` whose name begins "fetch log as it stood at": `Ad hoc/2026-11-30 Keyed draw for the last price fetch/verify_draw_from_files_in_git.py`, which is glad of a newer copy, and `Ad hoc/2026-11-30 Keyed draw for the last price fetch/check_answer_numbers.py`, which needs the copy of 14:15 and fails with a newer one. A newer copy therefore needs another beginning of its name and a line in the first check that names it.
- **For the notebook:** cell 43 of `W6 Alignment. Beyond PAI.ipynb` is a heading on measures of information gained by adding a company and cell 44 was empty when the AI read it; sections 0.1 to 0.3 of the description are the shortest account of those estimates. The writeup is the student's.
- **Not in git:** everything written after commit c6cbf8a of 14:22 (entries 438 to 442, the sections of 14:36 and of this hour, the answer of 14:36 with its program, tables and check, the description in its new version with its check, the pointers in the three notes, and the changes to `Data collection pipeline.md`, `Measures catalogue.md`, `File index.md`, `Folder guide.md` and `General tools/price_draw.py`).

## Added 2026-11-30 at 15:54: the loop of 2026-11-30 has ended and its steps are done; a fault found in whose prices a file holds (decision record, entry 443)

- **The loop on the queue of the keyed draw ended at 15:49.** All 143 requests since 13:40 were answered with prices: 143 symbols of 131 companies, at the ranks 1 to 131 of the queue of the draw. November's allowance at the first provider is used up.
- **The steps after a fetch are done for 2026-11-30:** the price tool's own queue built anew at 15:49 (516 companies with prices on disk, 8,047 to fetch with 9,782 symbols), the price tables of 2026-11-27 moved into a folder whose name says superseded and built anew at 15:50 (549 price files, 64,632 rows, 516 covered companies with a row), and both checks run without a failure (`Checks/check_measure_tables.py`, 12 checks; `Checks/check_price_queue.py`, 18 checks).
- **For the run of 2026-12-01 at 16:00 nothing changes.** Its steps are in the section of 13:47 above, whose title is in capital letters. The stretch still to fetch holds 391 companies with 425 symbols. The queue of the keyed draw is not built anew.
- **A symbol can be listed for two companies.** 37 symbols of the queue of the draw are each to be fetched for two companies. 3 companies that were not asked for have prices now because of that, and 2 more will come with the run of 2026-12-01, so up to 909 companies, not 904, have prices at the end.
- **THE FAULT, not repaired:** one price file can give rows to two companies in the price table. It happens when a symbol passed from one company to another and the newer holder's file reaches back into the older holder's trading dates. Found for 6 symbols (AMTD, DCM, ECHO, HCC, HIVE, HZN): six companies with an ended listing carry 15, 192, 192, 4, 19 and 93 months of what the AI reads as another company's prices. 410 of the 559 pairs of company and symbol are not tested by date at all, because their row of the key has no trading date. Entry 443 has the company numbers and two examples. Prices should not be analysed before the student has ruled on this; the rule of whose prices a file holds is in `Data collection pipeline.md`, section 5.
- **Not in git:** as the section above says, and also entry 443, this section, and the additions of this hour to `Data collection pipeline.md` and to the description.

## Added 2026-11-30 at 16:44: whose prices a price file holds, worked out; a rule proposed and NOT YET CHOSEN (decision record, entries 444 and 445)

- **The order (entry 444):** work out which rows of the price table are another company's prices, and propose a rule.
- **The note:** `Ad hoc/2026-11-30 Whose prices a price file holds/note (written by the AI, 2026-11-30).md`, with its program, six tables and its check (50 checks, none failed).
- **What it found:** the first provider answers a symbol with the newest row of its list of symbols (498 of 498 files). 9 companies carry 589 months that are not their own (0.9 percent of the price table): symbols AMTD, CHAA, CZOOF, DCM, ECHO, HCC, HIVE, HZN and PULS. The price tool's test, whether the dates share a day, lets a newer holder's file through when its history reaches back into the older holder's trading dates.
- **The options:** R0 leave the rule; R1 only a company's own row counts (the AI's proposal: 9 companies and 589 months leave the price table); R2 also no ended stock at all (123 companies leave).
- **WAITING FOR THE STUDENT:** which rule. Until then the price table of 15:50 holds the nine pairs, and prices should not be analysed as if every row were the company's own.
- **If the student chooses R1:** change `General tools/build_measure_tables.py` (command `prices`, where a pair gets its rows) and `Checks/check_measure_tables.py`, set the price tables aside and build them anew. The AI proposes not to touch `General tools/price_collection.py` or the queue of the keyed draw before the run of 2026-12-01: 5 of that run's 425 requests bring a file that counts for nobody, and four checks of today's notes put the state of 13:40 together with the price tool's present test.
- **The run of 2026-12-01 at 16:00 is not changed by any of this.** Its steps are in the section of 13:47 above, whose title is in capital letters.
- **Not in git:** as the two sections above say, and also entries 444 and 445, this section and the folder of the note.

## Added 2026-11-30 at 17:44: the student chose the rule "only a company's own row counts"; it is in force in the price table (decision record, entries 446 and 447)

- **The decision (entry 446):** the rule R1 of `Ad hoc/2026-11-30 Whose prices a price file holds/note (written by the AI, 2026-11-30).md`.
- **Carried out (entry 447):** in `General tools/build_measure_tables.py` (command `prices`, function `own_file`) and in `Checks/check_measure_tables.py` (ids K13 and K14). The price tables of 15:50 were moved into a folder whose name says superseded and built anew at 17:41: 507 covered companies with rows, 64,043 months. The nine pairs of another holder's prices have no rows; nothing else changed.
- **The earlier warning no longer holds for those nine companies.** What stays unverified in the price table: current symbols rest on the SEC's list alone (419 pairs), and 120 pairs with rows rest on an ended stock tied to a company by its name.
- **Not changed, on purpose:** `General tools/price_collection.py` and the queue of the keyed draw. The price tool counts 516 companies with prices on disk; the price table has 507. Whether the rule also goes into the price tool after the run of 2026-12-01 is the student's to say.
- **For the session of 2026-12-01:** nothing new to do. The steps after the run build the price tables with the rule, and `Checks/check_measure_tables.py` then has 14 checks. Three more pairs are expected to get no rows (API, ORLA, CAB).
- **Not in git:** everything written after commit c6cbf8a of 14:22 on 2026-11-30: entries 438 to 447, the sections of this file from 14:36 on, the answer of 14:36 and the note on whose prices a file holds with their programs, tables and checks, the description in its new version, and the changes to `General tools/build_measure_tables.py`, `General tools/test_build_measure_tables.py`, `Checks/check_measure_tables.py`, `General tools/price_draw.py` (words of its head only) and the helper files.

## Added 2026-11-30 at 17:50: the second commit of 2026-11-30; the price files of the nine companies named for the student (decision record, entries 448 and 449)

- **The commit (entry 448):** 8c6e91e of 17:47 on main, 53 files; not pushed by the AI. It holds everything written up to entry 448. Not in it: entry 449, this section, a paragraph of `File index.md` on the commit, and one changed line of `Checks/check_measure_tables.py` (id K14).
- **The student wants to delete the raw files of the nine companies by hand.** The AI named the nine price files and deleted nothing. Each company has one price file and no other downloaded file of its own.
- **Six of the nine files must stay if the prices of six other companies are to stay:** AMTD, DCM, ECHO, HCC, HIVE and HZN are the own price files of other covered companies. **Three give rows to nobody:** CHAA, CZOOF and PULS.
- **What a deletion of the three does:** PULS stands at rank 44 of the queue of the keyed draw, so the run of 2026-12-01 fetches it again unless it is deleted after that run. Without CHAA and CZOOF the checks of the four notes of 2026-11-30 find 380 companies given at 13:40 instead of 382 and fail, because they put that state together from the files on disk; they would have to read the list of the given companies that is in git instead.
- **After a deletion by hand:** the files are still named in `Data downloads/Download manifest.md` and `Data downloads/originals.sha256`; by the rule of entry 153 each deletion is to be written into `Data downloads/Deleted files.tsv`, which the AI does when the student says which files were deleted.

## Added 2026-11-30 at 17:58: the checks of the notes stay as they are (decision record, entry 450)

- **The student's answer (entry 450):** not now, to the AI's offer to make the checks of the four notes of 2026-11-30 independent of the price files of CHAA and CZOOF. Nothing was changed.
- **For a later session:** if those four checks fail with 380 companies given at 13:40 instead of 382, the two price files have been deleted by hand. The remedy is the one of the section above: let the checks read the list of the given companies that is in git. It needs the student's word.
- **Not in git:** entries 449 and 450, the two sections above this one and this section, a paragraph of `File index.md`, and one changed line of `Checks/check_measure_tables.py` (id K14).

## Added 2026-11-30 at 19:55: a partial run and a check of the data; the API rules are written down (decision record, entries 451 to 455)

- **The student's orders (entries 451 and 452):** check whether enough resources are left for a partial run of the pipeline, run it if so, then check the quality of the data against the raw sources; and write the API rules down with citations so that no session has to look them up again. The student named the two price providers' documentation pages (entry 453).
- **Done (entry 454).** No request for a new price was possible at 18:56 (the first provider from 2026-12-01 16:00:00 by the tool's count, the second from 08:25:16), so no price was fetched. Stages 6 and 14 were built again into a folder of their own: all 13 tables have the same bytes as those in force. The column check, the lookups in the raw files and the sample taken to the sources found no entry that differs from its source. The note with every count, what was found on the way and what was not checked: `Ad hoc/2026-11-30 Partial run and data quality check/note (written by the AI, 2026-11-30).md`.
- **Done (entry 455).** `API rules of the data sources.md`, checked by `Checks/check_api_rules.py`. **Read it before the run of 2026-12-01**, sections 3, 4 and 12.
- **Nothing of the run of 2026-12-01 was changed.** The section above titled "THE RUN OF 2026-12-01 AT 16:00" holds its steps as before. The queue of the keyed draw was not built anew. After that run, the two programs `check_columns.py` and `verify_against_raw_files.py` of the folder named above can be run on the new price tables (the first reads every price file; neither sends a request).
- **The student's to decide, nothing started:** (1) the first provider's page says its day and its monthly bandwidth start anew at midnight EST, which is 13:00 here; the tool waits until 16:00, and the page does not state the clock of the count of symbols; (2) the second provider offers unlimited requests to verified educational projects; (3) the terms of service of both price providers are unread; (4) the row of company 1125536 with two period ends; (5) rows of the company table whose items are in two currencies beside one currency column (129 rows have a ratio left empty for that reason); (6) the equity of company 794929 for 2018, printed "(75,3598)" in its report; (7) whether the tables built again (119 MB under `Processed data/`) are deleted.
- **For a later session.** Six requests to the first price provider were made at 19:26 on 2026-11-30 outside the price tool, for symbols already asked for in November; they are in the download manifest (`Data downloads/Checks against the sources/`), not in the fetch log. The tool's count of the last 24 hours is therefore 6 too low until 19:26 on 2026-12-01; with 400 planned requests against a limit of 1,000 this changes nothing.
- **Not in git:** everything of this section (see `File index.md`, section "What is in git", addition of this evening).
## Added 2026-11-30 at 20:02: this evening's work is not committed (decision record, entry 456)

- **The student's answer (entry 456):** not now, to the AI's question whether to commit this evening's work on main. Nothing was committed; the AI commits only at the student's order.
- **Not in git:** what `File index.md` lists in its section "What is in git", addition of 19:55 on 2026-11-30, and also entry 456, this section and the forty-second copy in `Log evidence/`.
- **Still the student's to decide, nothing started:** the points of the section above (the first price provider's clock, the second provider's offer to educational projects, the two unread terms of service, the three single findings in the tables, and whether the tables built again are deleted).

## Added 2026-11-30 at 20:16: which changes of code the data check calls for; NOTHING WAS CHANGED (decision record, entries 457 and 458)

- **The student's question (entry 457):** are changes of code necessary after the checks, also in the earlier stages. **The AI's answer (entry 458):** `Ad hoc/2026-11-30 Partial run and data quality check/answer on whether code changes are necessary (written by the AI, 2026-11-30).md`. No program, table or rule was changed; every change below waits for the student's order.
- **For the run of 2026-12-01: no change is necessary.**
- **Wrong in the tables now:** (1) the equity of company 794929 for 2018 in `Processed data/Tables of measures/company values from report text.tsv` (-753,598; the report's own lines add to -75,359); (2) five values of the item C08 with a unit that is no currency (`unit_fits` in `General tools/find_item_values.py`).
- **Needed before the tables are analysed:** (3) one currency for a company in stages 4 and 6 (698 rows mix currencies; 155 companies change the currency of their profit over the years); (4) advisable: the items of a fiscal year from one filing (stage 6); (5) `profit_outcomes` in `General tools/price_collection.py` pairs years by the calendar year of the fiscal year end and compares across currencies: correct it before any analysis uses outcomes from profit. The weights that ordered the earlier fetch moved by 0.0013 at most, so nothing done needs redoing.
- **The student's ruling:** (6) return on equity on equity below zero (23,576 rows where a loss gives a ratio above zero).
- **If the changes are ordered:** do them after the run. A change to stage 4 or 6 gives another company table, and the checks of the notes of 2026-11-30 on the keyed draw read that table: keep the tables in force today under a name that says so and let those checks read them.
- **For an analysis:** join the two price providers by month; 25 companies have two symbols with rows for the same month (2,692 pairs of company and month).
- **Not in git:** this section, entries 457 and 458, the answer with its three programs and their outputs, and the forty-third copy in `Log evidence/`.

## Added 2026-11-30 at 21:24: THE RUN OF 2026-12-01 AT 16:00 READS ANOTHER QUEUE FILE; 159 companies were left out of the collection (decision record, entries 459 and 460)

**SUPERSEDED IN ONE POINT at 22:46 on 2026-11-30: the queue file and the command of this section. Use the file and the command of the LAST section of this file (six more companies were left out at 22:27).**

**For the session that the student prompts at 16:00 on 2026-12-01.** The steps are those of the section above titled "THE RUN OF 2026-12-01 AT 16:00", with one change: the queue file.

- **Why.** At the student's order of 20:48 on 2026-11-30, 159 companies left the list of targets (155 whose profit stands in more than one currency over their fiscal years, 4 with a purchase obligation tagged as a count). The loop of the price tool reads the queue file it is given and does not look at the coverage, so the queue of the keyed draw was written a second time without the 106 rows of these companies. Order, ranks and chances are those of 13:40; the queue was NOT built anew.
- **The file:** `Processed data/Price collection/price queue of the keyed draw, without the companies left out on 2026-11-30 (rows left out, nothing else changed).tsv` (8,075 rows; its SHA-256 begins 5a8b9be6f3a062e1). Do not build it anew and do not use the first file for the run.
- **The command:**

```
ulimit -v 4000000 && timeout 30000 /home/joachim/Downloads/python_venv/.venv-3.14/bin/python -I -B "General tools/price_collection.py" collect --hours 8 --queue-file "Processed data/Price collection/price queue of the keyed draw, without the companies left out on 2026-11-30 (rows left out, nothing else changed).tsv" --second-provider-takes-next > "Processed data/Price collection/collection loop run of 2026-12-01 16.00 by the queue of the keyed draw (output of the program).txt" 2>&1
```

- **The first lines of the output** must name this file and show a batch of 50 at the first provider.
- **Not tried by the AI:** a dry run of the command fetch on the new file (the app's permission system refused it). Checked instead: the tool's function that picks the next symbols reads the file (the first 425 symbols reach rank 523, none for a company left out), and the tool's 41 tests pass. If the session of the run wants a dry run first: the same command with `fetch --max-requests 5` in place of `collect --hours 8`, and without `--run`, prints what it would fetch and fetches nothing.
- **After the run,** as before: the price tool's own queue anew, the price tables set aside and built anew, the two checks, a log entry. The price tables now hold covered companies only, so no row of a company left out comes back.

**What else changed on the evening of 2026-11-30 (entry 460).**

- **The list:** `Companies left out of the collection.tsv` at the top of the variant. The coverage reads it (`General tools/collection_coverage.py`); `General tools/find_companies_to_leave_out.py` (stage 6b) finds new such companies after stages 4 and 6 and only ever adds rows. To put a company back, the student takes its row out and the coverage is built anew.
- **The coverage** is 16,012 companies in 64 home economies (it was 16,171). Stage 6, the company and price tables of stage 14 and the price tool's queue were built anew; the earlier tables are kept under names that say so.
- **A corrected value:** `Corrections to values from report text.tsv` (one row: company 794929, equity of 2018). Stage 14 applies it at every run.
- **Four checks of earlier notes of 2026-11-30 no longer match** (the description of the information estimates, the two on the keyed draw, the options for a coverage rule): those notes describe the tables before the removal. To run them again they would have to read the kept tables; that needs the student's word.
- **The note:** `Ad hoc/2026-11-30 Companies left out, and two questions on years and filings/note (written by the AI, 2026-11-30).md`.

**The student's to decide, nothing started:** whether the 269 companies that mix currencies otherwise leave as well; whether stage 4 is changed so that a profit stands under the year in which it was accrued (note, section 7); whether stage 6 takes the items of a fiscal year from one filing (section 8); whether rule R2 removes the four companies or only their five values; the 26 price files of 22 companies left out, which are still on disk.

**Not in git:** everything of this evening (see `File index.md`, section "What is in git").

## Added 2026-11-30 at 22:46: THE RUN OF 2026-12-01 AT 16:00 READS A THIRD QUEUE FILE; one annual report for each fiscal year; profits listed by their period; 165 companies out of the master split (decision record, entries 461 and 462)

**SUPERSEDED IN ONE POINT at 08:23 on 2026-12-01: the queue file and the command of this section. Use the file and the command of the LAST section of this file (128 more companies were left out at 07:57 on 2026-12-01). The three choices named at the end of this section as the student's were answered by the student at 07:22 on 2026-12-01 (decision record, entry 465).**

**For the session that the student prompts at 16:00 on 2026-12-01.** The steps are those of the section above titled "THE RUN OF 2026-12-01 AT 16:00", with one change: the queue file. The file named in the section of 21:24 is superseded.

- **Why.** At the student's order of 21:42 on 2026-11-30 six more companies were put on the list of companies left out at 22:27 (165 in all). The queue file written at 21:00 still holds four rows of them, and one of the first 425 symbols would have gone to one of them. The queue of the keyed draw was therefore written a third time, without the 110 rows of the 165 companies. Order, ranks and chances are those of 13:40; the queue was NOT built anew.
- **The file:** `Processed data/Price collection/price queue of the keyed draw, without the 165 companies left out by 22.27 on 2026-11-30 (rows left out, nothing else changed).tsv` (8,071 rows; its SHA-256 begins 0ca2e3d3f576b2b2). Do not build it anew.
- **The command:**

```
ulimit -v 4000000 && timeout 30000 /home/joachim/Downloads/python_venv/.venv-3.14/bin/python -I -B "General tools/price_collection.py" collect --hours 8 --queue-file "Processed data/Price collection/price queue of the keyed draw, without the 165 companies left out by 22.27 on 2026-11-30 (rows left out, nothing else changed).tsv" --second-provider-takes-next > "Processed data/Price collection/collection loop run of 2026-12-01 16.00 by the queue of the keyed draw (output of the program).txt" 2>&1
```

- **The first lines of the output** must name this file, then say `left out | companies in the list of companies left out 165 | rows of the queue still to fetch that are passed over because their company is in that list 0`, then show a batch of 50 at the first provider.
- **A second safety net (new).** The loop itself now passes over every queue row of a company that stands in `Companies left out of the collection.tsv` (function `rows_to_fetch` of `General tools/price_collection.py`). With any of the three queue files it reads the same 8,071 rows; the saved output of that reading is in the folder of the note below. So a run started with an earlier command would send no request for a listed company either; its second line would then show 4 or 110 rows passed over instead of 0.
- **Not tried by the AI:** the command collect, and a dry run of the command fetch (the app's permission system had refused the dry run earlier in the evening). No request was sent to a price provider in this work. Checked instead: the tool's 43 tests, which run the loop against a stand-in for the download gate; the tool's own functions on the three queue files; `Checks/check_price_queue.py` (18 of 18).
- **After the run,** as before: `General tools/price_collection.py queue --overwrite`, the price tables set aside and `General tools/build_measure_tables.py prices`, then `Checks/check_measure_tables.py` (now 20 checks) and `Checks/check_price_queue.py`, then a log entry. No further loop.

**What changed on the evening of 2026-11-30 after 21:42 (entry 462).** The full account with its numbers is `Ad hoc/2026-11-30 One annual report for each fiscal year, and years of accrual/note (written by the AI, 2026-11-30).md`; how the pipeline works now is `Data collection pipeline.md`, section 9.

- **Stage 4** (`General tools/find_company_profit.py`): each profit is listed with the period in which it was accrued (first day, last day, the calendar year in which most of its days lie), with the report it was read from, and with the fiscal year before. The report is chosen first and the method second. No period is merged or dropped.
- **Stage 6** (`General tools/find_item_values.py`): every value of a fiscal year end is read from ONE annual report, in one currency. A fiscal year end whose values cannot be true together is read from another report that states them without the contradiction (46 fiscal year ends), or gets no row (63 fiscal year ends of 48 companies).
- **Stage 6b** (`General tools/find_companies_to_leave_out.py`): a third rule, R3, for a company whose values stand in more than one currency over its fiscal years in another way than rule R1; and the command `take-out`, which takes the listed companies out of the list of companies and of the units of the master split without drawing any side again.
- **Stage 14** (`General tools/build_measure_tables.py`): the company table carries the period, the year of accrual, the fiscal year before, the report and its date of filing; a measure is built only from two values of one report.
- **Stage 13** (`General tools/price_collection.py`): fiscal years are paired by the periods of the profit table and in one currency, no longer by the calendar year of the fiscal year end; and the safety net named above.
- **Now in force:** the list of companies left out has 165 rows (156 by rule R1, 4 by R2, 5 by R3). The coverage is 16,006 companies in 64 home economies. The master split has 21,152 units in force (4,235 on the test side); 165 were taken out and stand in `Data splits/master/units taken out.csv` with the side they had. The profit table has 129,629 fiscal years of 15,407 companies; the item table 1,816,557 values at 129,062 fiscal year ends; the company table by fiscal year 129,204 rows of 15,074 companies; the price table 60,891 months of 484 companies. Every earlier table is kept in a folder whose name says why it was superseded.
- **Checks:** every test of the tools passes; `Checks/check_measure_tables.py` 20 of 20 (six checks are new); `Checks/check_price_queue.py` 18 of 18; the split check passes and builds the units file of the draw again with its SHA-256.

**The student's to decide, nothing started:**

- Whether an item that the row's report does not hold may be read from another annual report that states the same main values (the option `--fallback "agreeing reports"` of stage 6). The rule in force leaves such an item without a value: 3.0 percent of the values of before are gone, against 0.9 percent with the option (note, section 5).
- Whether the five covered companies whose fiscal year ends were all left out stay in the list of targets (none has a symbol in the key, so none is in the queue of the run).
- Whether a company with one fiscal year in another currency (five of the six companies of 22:27) is left out as a whole or only loses that fiscal year. The rule as ordered leaves the company out.
- Return on equity where equity is below zero; the four checks of earlier notes that no longer match the tables; the 27 price files on disk of 23 companies left out (listed in `Processed data/Companies left out/`; the AI deletes none).

## Added 2026-12-01 at 08:23: THE RUN OF 2026-12-01 AT 16:00 READS A FOURTH QUEUE FILE; items read from other filings; an equity corrected from the report's own balance sheet; 293 companies out of the master split (decision record, entries 465 and 466)

**For the session that the student prompts at 16:00 on 2026-12-01.** The steps are those of the section above titled "THE RUN OF 2026-12-01 AT 16:00", with one change: the queue file. The files named in the sections of 21:24 and 22:46 on 2026-11-30 are superseded.

- **Why.** At the student's answers of 07:22 on 2026-12-01 (entry 465) 128 more companies were put on the list of companies left out at 07:57 (293 in all). The queue file written at 22:40 on 2026-11-30 still holds 87 rows of them, and 5 of its first 425 symbols would have gone to them. The queue of the keyed draw was therefore written a fourth time, without the 197 rows of the 293 companies. Order, ranks and chances are those of 13:40 on 2026-11-30; the queue was NOT built anew.
- **The file:** `Processed data/Price collection/price queue of the keyed draw, without the 293 companies left out by 07.57 on 2026-12-01 (rows left out, nothing else changed).tsv` (7,984 rows; its SHA-256 begins d9293bb35750d53d). Do not build it anew.
- **The command:**

```
ulimit -v 4000000 && timeout 30000 /home/joachim/Downloads/python_venv/.venv-3.14/bin/python -I -B "General tools/price_collection.py" collect --hours 8 --queue-file "Processed data/Price collection/price queue of the keyed draw, without the 293 companies left out by 07.57 on 2026-12-01 (rows left out, nothing else changed).tsv" --second-provider-takes-next > "Processed data/Price collection/collection loop run of 2026-12-01 16.00 by the queue of the keyed draw (output of the program).txt" 2>&1
```

- **The first lines of the output** must name this file, then say `left out | companies in the list of companies left out 293 | rows of the queue still to fetch that are passed over because their company is in that list 0`, then show a batch of 50 at the first provider.
- **The loop's own safety net** (function `rows_to_fetch` of `General tools/price_collection.py`) passes over every queue row of a listed company. From the file of 22:40 on 2026-11-30 it reads the same 7,984 rows and passes 87 over (`Ad hoc/2026-12-01 Items from other reports, values that cannot be converted, and the five companies without a row/queue_for_the_run.py`, saved output in that folder). So a run started with the earlier command would send no request for a listed company either; its second line would then show 87 rows passed over.
- **If the student puts companies back before the run** (takes rows out of `Companies left out of the collection.tsv`): this queue file has no rows for them. Use the file of 22:40 on 2026-11-30 then (the command of the section of 22:46); the loop passes over what is still listed.
- **Not tried by the AI:** the command collect, and a dry run of the command fetch (the app's permission system had refused the dry run on 2026-11-30). No request was sent to a price provider in this work. Checked instead: the tool's 43 tests; the tool's own functions on the queue files; `Checks/check_price_queue.py` (18 of 18).
- **After the run,** as before: `General tools/price_collection.py queue --overwrite`, the price tables set aside and `General tools/build_measure_tables.py prices`, then `Checks/check_measure_tables.py` (now 23 checks) and `Checks/check_price_queue.py`, then a log entry. No further loop.

**What changed on the morning of 2026-12-01 (entry 466).** The full account with its numbers is `Ad hoc/2026-12-01 Items from other reports, values that cannot be converted, and the five companies without a row/note (written by the AI, 2026-12-01).md`; how the pipeline works now is `Data collection pipeline.md`, section 10.

- **Stage 6** (`General tools/find_item_values.py`): an item that the row's annual report lacks is read from another filing of the company (another annual report first, then a filing of another form) that states the same main values for the same day and period, in the row's currency. And an equity that stands above total assets is first corrected from the balance sheet of the same report, where another equity tag of the report states total assets less total liabilities, or the equity read is that amount with the other sign.
- **Stage 14** (`General tools/build_measure_tables.py`): a value read from another filing counts as a value of the row's report; measures are built from it; the column notes lists such items.
- **Stage 6b** (`General tools/find_companies_to_leave_out.py`): three rules more. R4: a report states a money value only in another currency than its row's, and no other filing states the item in the row's currency (127 companies; until today this class was counted and kept). R5: another money item in a unit that is no currency (0 companies). R6: every fiscal year end of the company was left out by stage 6, so that it has no row (1 company).
- **Now in force:** the list of companies left out has 293 rows (156 by R1, 4 by R2, 5 by R3, 127 by R4, 1 by R6). The coverage is 15,878 companies in 64 home economies. The master split has 21,024 units in force (4,205 on the test side); 293 were taken out and stand in `Data splits/master/units taken out.csv` with the side they had. The profit table has 128,305 fiscal years of 15,279 companies; the item table 1,842,086 values, of which 45,154 were read from another filing; the company table by fiscal year 127,899 rows of 14,951 companies, and no covered company is without a row; the price table 59,936 months of 471 companies. Every earlier table is kept in a folder whose name says why it was superseded.
- **Checks:** every test of the tools passes; `Checks/check_measure_tables.py` 23 of 23 (three checks are new); `Checks/check_price_queue.py` 18 of 18 (two of its checks now compare within a stated tolerance); the split check passes and builds the units file of the draw again with its SHA-256; the two data checks of 2026-11-30 on the rebuilt tables: 2 findings of the column check, as before, and no entry that is not verified in the raw-file check.
- **NOT COMMITTED.** The student has not ordered a commit of this work.

**The student's to say, nothing started:**

- Whether "one universal measure" in the student's second answer means one currency for each company (as the AI read it) or U.S. dollars for all companies. Under the second reading the companies that report in one other currency would leave too; the AI did not do that (note, section 4.4).
- Whether the 127 companies of rule R4 stay out. 81 of them have only totals of commitments in another currency, which enter no measure; General Electric is among them (note, section 4.3). To put a company back: note, section 4.5.
- The points that the note lists in its sections 2.4, 2.5, 3.4 and 9 (two counts on jurisdiction; share counts after a split; rows that the files could still correct; very large returns on assets).
- From before: return on equity where equity is below zero; the four checks of earlier notes that no longer match the tables; the price files on disk of the listed companies (41 files of 36 companies now, named in `Processed data/Companies left out/`; the AI deletes none).

## Added 2026-12-01 at 09:17: WORK OF FABLE 5.2 PRESERVED IN COMMIT 0c0980b; THE SESSION GOES ON WITH OPUS 5.5; THE RUN OF 2026-12-01 AT 16:00 IS UNCHANGED (decision record, entries 468 to 472)

**For the session that the student prompts at 16:00 on 2026-12-01.** Nothing about the run has changed since the section of 08:23: the list of companies left out still has 293 rows, and the queue file and the command are those of that section. The command, repeated so that the last section of this file always holds it:

```
ulimit -v 4000000 && timeout 30000 /home/joachim/Downloads/python_venv/.venv-3.14/bin/python -I -B "General tools/price_collection.py" collect --hours 8 --queue-file "Processed data/Price collection/price queue of the keyed draw, without the 293 companies left out by 07.57 on 2026-12-01 (rows left out, nothing else changed).tsv" --second-provider-takes-next > "Processed data/Price collection/collection loop run of 2026-12-01 16.00 by the queue of the keyed draw (output of the program).txt" 2>&1
```

The first lines of the output must name this queue file, then say `left out | companies in the list of companies left out 293 | rows of the queue still to fetch that are passed over because their company is in that list 0`, then show a batch of 50 at the first provider. After the run, the steps of the section of 08:23.

**What happened after 08:23.**

- 08:35, 08:38 and 08:46: the student's order of an exemption for companies with details that do not affect a measure; the order to read `Measures register.tsv` and `Measures catalogue.md`; and the ruling: total liabilities is a measure, every item off the balance sheet counts, and a value in another currency is converted to a universal unit (U.S. dollars, exact or approximated) or removed if that is impossible (entries 468 to 470).
- Claude Fable 5.2 began the ruling and stopped at 08:56, when its usage credits ran out. Commit 0c0980b (09:13) holds its work as it stood. Changes after that commit are Claude Opus 5.5's (entries 471 and 472).

**State of the ruling of entry 470: nothing of it is in force in the tables.**

- Written and tested by program, NOT run on the data: `General tools/exchange_rates.py` (the BIS's rates by the month on disk; conversion through the U.S. dollar; `General tools/test_exchange_rates.py`, 11 tests) and its use in `General tools/find_item_values.py` (a value that the row's report states only in another currency is converted into the row's currency; it is set aside only if it cannot be converted; options `--no-conversion` and `--rates-folder`; 49 tests).
- The tables under `Processed data/` are those built between 08:02 and 08:08. A rerun of stage 6 now converts, because conversion is the program's default.
- The exemption of entry 468 covers no value under the ruling of entry 470, in the AI's reading of that entry: total liabilities and every family of commitments affect a measure.

**Next steps, in order, with who does each.** Fable 5.2 is not available, so the agent model guide's column for that case applies (`2026-11-26 13-46 Agent model selection for the investment-models project/Agent model assignment guide.md`, section 2.2, at the top of the repository): code, tables and analysis go to Opus 5.5; records and rote work go to no agent.

1. **The student's answers, where a step depends on them.** (a) Whether the run of 16:00 waits for companies to be put back, or runs on the queue file above. (b) Whether a company with a value that cannot be converted leaves as a whole (the rule in force) or only loses that value (entry 470, point 4). (c) Whether the companies of rules R1 and R3 come back now that values can be converted (entry 470, point 6). Cell 39 of the student's notebook counts the reporting currency among the non-material changes that the measures are adjusted for.
2. **Register and catalogue** (records; the main session, no agent). In `Measures register.tsv`, row H03 moves from "helper, no measure" to "in use", with the student's reason, and row C08 counts every family of commitments. Then `Measures catalogue.md`, section 13 and its list of changes, and `Checks/check_measures_register.py` with its readable view.
3. **Code** (the main session). Add the levels in U.S. dollars to the company table (entry 470, point 3). Change the texts of rules R4 and R5 in `General tools/find_companies_to_leave_out.py` to "cannot be converted". Add a step that puts a listed company back: its row leaves `Companies left out of the collection.tsv` (entry 470, point 5), its row returns to `Processed data/Company list/companies.tsv`, and its unit returns to `Data splits/master/units.csv` with the side recorded in `Data splits/master/units taken out.csv`. That needs a new command of `General tools/split_tool.py`, with tests. Add checks of converted values to `Checks/check_measure_tables.py`.
4. **Rerun** (programs), in the order of `Data collection pipeline.md`, section 9.3: stage 6 with the conversion, stage 6b, the put-back, the coverage, the split check, stage 4, stage 14, the price tool's weights and queue, a new queue file for the run if the list changed, then the checks and the two data checks.
5. **Records.** A note with its numbers and their check; then `Data collection pipeline.md`, `Collection coverage.md`, `File index.md`, this file and the decision record.

**Open from before:** return on equity where equity is below zero; the four checks of earlier notes; the 41 price files of 36 listed companies on disk (the AI deletes none); the points of sections 2.4, 2.5, 3.4 and 9 of `Ad hoc/2026-12-01 Items from other reports, values that cannot be converted, and the five companies without a row/note (written by the AI, 2026-12-01).md`.

**NOT COMMITTED after 0c0980b:** the records and helper files of entries 471 and 472.

## Added 2026-12-01 at 13:09: THE RUN OF 2026-12-01 AT 16:00 READS A FIFTH QUEUE FILE, FINAL; 292 companies were put back (decision record, entries 474 and 475)

**For the session that the student prompts at 16:00 on 2026-12-01.** The steps are those of the section above titled "THE RUN OF 2026-12-01 AT 16:00", with one change: the queue file. The files named in the sections of 21:24 and 22:46 on 2026-11-30 and of 08:23 and 09:17 on 2026-12-01 are superseded. The student ordered the queue to be final before the run (entry 474).

- **Why.** At the student's answers of 12:47 (entry 474) a value that cannot be converted no longer takes its company out, and the companies of rules R1 and R3 come back where every value they hold can be converted into U.S. dollars and no other rule holds. The review of the 293 listed companies (`General tools/find_companies_to_leave_out.py review`) put 292 back at 12:58; one company stays listed (rule R6, no symbol in the key). Stages 4 and 6 and the coverage were run again: 16,170 covered companies.
- **The file:** `Processed data/Price collection/price queue of the keyed draw, without the 1 company left out on 2026-12-01 at 12.58 (rows left out, nothing else changed).tsv` (8,181 rows; its SHA-256 begins 54c93d2452c5ca14). It has the same bytes as the queue of the keyed draw of 13:40 on 2026-11-30, because the one listed company has no row in it. Order, ranks and chances are those of the keyed draw. Do not build it anew.
- **The command:**

```
ulimit -v 4000000 && timeout 30000 /home/joachim/Downloads/python_venv/.venv-3.14/bin/python -I -B "General tools/price_collection.py" collect --hours 8 --queue-file "Processed data/Price collection/price queue of the keyed draw, without the 1 company left out on 2026-12-01 at 12.58 (rows left out, nothing else changed).tsv" --second-provider-takes-next > "Processed data/Price collection/collection loop run of 2026-12-01 16.00 by the queue of the keyed draw (output of the program).txt" 2>&1
```

- **The first lines of the output** must name this file, then say `left out | companies in the list of companies left out 1 | rows of the queue still to fetch that are passed over because their company is in that list 0`, then show a batch of 50 at the first provider.
- **While the run goes on,** no session builds the price tables or the price tool's own weights and queue; those steps come after the run, as the section above says.
- **After the run,** as before: `General tools/price_collection.py queue --overwrite`, the price tables set aside and `General tools/build_measure_tables.py prices`, then `Checks/check_measure_tables.py` and `Checks/check_price_queue.py`, then a log entry. No further loop.

**Still going on in the session of the AI after this section was written (entry 474):** total liabilities as a measure, current and non-current liabilities as items, the levels in U.S. dollars, the flags of missing values, the register and the catalogue, and the company tables built anew. None of it changes the queue or the list.

## Added 2026-12-01 at 14:05: THE RUN OF 2026-12-01 AT 16:00 IS UNCHANGED (same queue file, same command); the work of entry 474 is done and checked (decision record, entry 476)

**For the session that the student prompts at 16:00 on 2026-12-01.** The steps, the queue file and the command are those of the section of 13:09 above. Nothing done after 13:09 changes the queue or the list of companies left out. The command, the same as there:

```
ulimit -v 4000000 && timeout 30000 /home/joachim/Downloads/python_venv/.venv-3.14/bin/python -I -B "General tools/price_collection.py" collect --hours 8 --queue-file "Processed data/Price collection/price queue of the keyed draw, without the 1 company left out on 2026-12-01 at 12.58 (rows left out, nothing else changed).tsv" --second-provider-takes-next > "Processed data/Price collection/collection loop run of 2026-12-01 16.00 by the queue of the keyed draw (output of the program).txt" 2>&1
```

- **The first lines of the output** must name the queue file, then say `left out | companies in the list of companies left out 1 | rows of the queue still to fetch that are passed over because their company is in that list 0`, then show a batch of 50 at the first provider.
- **While the run goes on,** no session builds the price tables or the price tool's own weights and queue. After the run: `General tools/price_collection.py queue --overwrite`, the price tables set aside and `General tools/build_measure_tables.py prices`, then `Checks/check_measure_tables.py` and `Checks/check_price_queue.py`, then a log entry. No further loop.

**Done since 13:09 (entry 476; the AI's note: `Ad hoc/2026-12-01 Items from other reports, values that cannot be converted, and the five companies without a row/note on the rulings of 12.47 (written by the AI, 2026-12-01).md`):**
- Total liabilities (H03) is a measure; current (C17) and non-current (C18) liabilities are items, read and, where a report tags none, calculated (the AI's rule). Every money level of the company table also stands in U.S. dollars; empty cells mean no value, and the flag columns say why.
- Four faults found by the checks and fixed: a calculated liability named the report of its first input (fixed 13:21); the check K18 stated a rule that the answers of 12:47 overtook (restated); the exchange rates were kept only from 1999-01, so 9 rows in Canadian dollars had no dollar value (fixed 13:29, rates from 1970-01); the method text of a calculated liability said "of the same report" (exact since 13:40).
- In force: the item values of the run of 13:42 and the company tables of the build of 13:53 (`Processed data/`). The price tables of 13:19 and the price tool's queue of 13:20 stay in force: neither reads what changed.
- Checks on the tables in force: `Checks/check_measure_tables.py` 26 of 26; `Checks/check_price_queue.py` 18 of 18; `Checks/check_measures_register.py` 9 of 9; the split check 0 failures; the column check the same 2 findings as at 08:11 (one cell with two dates, explained on 2026-11-30); the raw-file check: 1,997,728 item values found in the SEC's file as stated, 369 converted values in the unit their note names, the 94,829 calculated liabilities checked by their formula (K25), no entry of the sample unverified; 520 tests of the 16 test programs, none failed.

**The student's to decide, nothing started:** whether the calculated liabilities stay; whether the reports of the 927 companies read from report text are fetched again to read their liabilities (up to 927 requests to the SEC, ordered by the estimated contribution to information gain; 392 of them have no total liabilities now, and none has current or non-current liabilities); whether the queue is drawn anew on today's tables after the run (the draw of 2026-11-30 used the tables of that day).

**NOT COMMITTED after 0c0980b:** everything of entries 471 to 476 (git status shows the changed and new files).

## Added 2026-12-01 at 14:31: THE RUN OF 2026-12-01 AT 16:00 IS UNCHANGED (same queue file, same command); a redraw was measured and not taken; the reports of the 927 companies read from report text are read again at the SEC (decision record, entry 477)

**For the session that the student prompts at 16:00 on 2026-12-01.** The steps, the queue file and the command are those of the section of 13:09 above. The command, the same as there:

```
ulimit -v 4000000 && timeout 30000 /home/joachim/Downloads/python_venv/.venv-3.14/bin/python -I -B "General tools/price_collection.py" collect --hours 8 --queue-file "Processed data/Price collection/price queue of the keyed draw, without the 1 company left out on 2026-12-01 at 12.58 (rows left out, nothing else changed).tsv" --second-provider-takes-next > "Processed data/Price collection/collection loop run of 2026-12-01 16.00 by the queue of the keyed draw (output of the program).txt" 2>&1
```

- **The first lines of the output** must name the queue file, then say `left out | companies in the list of companies left out 1 | rows of the queue still to fetch that are passed over because their company is in that list 0`, then show a batch of 50 at the first provider.
- **While the run goes on,** no session builds the price tables or the price tool's own weights and queue. After the run: `General tools/price_collection.py queue --overwrite`, the price tables set aside and `General tools/build_measure_tables.py prices`, then `Checks/check_measure_tables.py` and `Checks/check_price_queue.py`, then a log entry. No further loop.
- **The queue is final; a redraw was measured and not taken.** The student's answer of 14:16:44 (entry 477): "if there is benefit to reordering or redrawing the queue before the [run], do it now"; "Finalize the queue order before starting the queue." The AI measured a draw by the same rule on the files in force at 14:20 against the queue of the run, both on those files (`Ad hoc/2026-12-01 Redraw of the price queue, liabilities by filing, and the report-text companies/compare_queue_with_a_redraw.py`, output beside it). The run can fetch 425 symbols (400 at the first provider, 25 at the second, played through at 14:20 without a request). The companies still to fetch are the same 8,047 as in the queue. 358 of them have another fifth of a business measure now. A redraw with the same seed text would change 6 of the 391 companies of the run's stretch. Information of the companies with prices and the stretch: 103.43 bits with a redraw against 103.30 with the queue; loss 0.04373 against 0.04385. Over 30 other keys the two designs give 103.42 and 103.40 bits on average, while single draws differ by 0.34 bits (standard deviation). The AI took that as no benefit and kept the queue. A redraw would also split the draw of 2026-11-30 into two designs with different chances. After the run, the student's answer asks for a redraw "if the order needs to be changed or recalculated"; the AI will measure that again on the files of then.
- **A second fetch, at the SEC, began at 14:29 and may still run at 16:00.** `General tools/read_values_from_report_text.py run` reads the reports of the 927 companies of the table from report text again, for total, current and non-current liabilities, one report a company, in the order of `Ad hoc/2026-12-01 Redraw of the price queue, liabilities by filing, and the report-text companies/order of the reading of liabilities from report text, 2026-12-01.tsv`. Output: `Processed data/Values from report text/liabilities read again on 2026-12-01/`. It sends no request to a price provider. About 3.6 seconds a report, so it should end at about 15:25. Both runs use the download gate, which lets one fetch through at a time; if both run, they take turns and neither stops the other. The price run need not wait for it.

**Done between 14:17 and 14:31 (entry 477):** the measurement of the redraw; the reader of report text extended by three liability totals and by a folder of its own for a reading again (51 tests); a new tool, `General tools/order_by_information_gain.py` (10 tests), that orders a targeted collection by price state, values missing, the bits of estimate 5 and a keyed fraction; the order of the 927 companies (75 later in the price queue first, then 852 with no row in it; none has prices on disk or is in the run's stretch).

**Still to do in the session of the AI (entry 477), none of it touching the price run:** the choice of the liability rows read again and their place in the table from report text; the names of every source filing in the company table where a row's values come from more than one report; the counts of the firms without current or non-current liabilities, for the student, with what can still be calculated.

**NOT COMMITTED after 0c0980b:** everything of entries 471 to 477.

## Added 2026-12-01 at 15:35: THE RUN OF 2026-12-01 AT 16:00 IS STILL UNCHANGED (same queue file, same command as in the section of 14:31); the work of entry 477 is done (decision record, entry 478)

**For the session that the student prompts at 16:00 on 2026-12-01.** Use the command of the section of 14:31 above, unchanged. The SEC fetch of that section ended at 15:16:10: no other fetch runs. The price queue check passed at 14:54 (18 of 18).

**Done (entry 478; the AI's note: `Ad hoc/2026-12-01 Redraw of the price queue, liabilities by filing, and the report-text companies/note on the answers of 14.16 (written by the AI, 2026-12-01).md`):**
- In force: the item values of the run of 14:50 (the same rows as the run of 14:33, whose notes name the filings of a calculated value's inputs) and the company tables of the build of 15:30. The company table has a last column, reports_of_the_values. The table from report text has five liability columns from the reports read again.
- The 927 reports read again: liabilities placed for 768 companies. Current liabilities for 277, non-current for 200 (none before); 632 of the 1,243 values have no known scale and stand as printed numbers.
- Two faults of the AI found and fixed: digits lost in numbers with a decimal part, and a scale taken from outside a value's balance sheet. The superseded tables are kept under names that say so.
- The firms without current or non-current liabilities are counted for the student, with options A to G (note, sections 3 and 4); none is applied.

**After the run of 16:00,** besides the steps of the section of 13:09: measure again whether the order needs a redraw (the student's answer of entry 477), with `Ad hoc/2026-12-01 Redraw of the price queue, liabilities by filing, and the report-text companies/compare_queue_with_a_redraw.py` on the files of then.

**The student's to decide:** the options A to G for more liabilities; the 632 values read again without a known scale.

**NOT COMMITTED after 0c0980b:** everything of entries 471 to 478.

## Added 2026-12-01 at 16:40: THE RUN OF 2026-12-01 AT 16:00 IS STILL UNCHANGED (same queue file, same command); liabilities filled from the files on disk, scales from other rows of a report, and a reading of first years at the SEC running in the background (decision record, entries 479 to 481)

**For the session that the student prompts for the price run.** Use the command of the section of 14:31 above, unchanged; it is repeated here:

```
ulimit -v 4000000 && timeout 30000 /home/joachim/Downloads/python_venv/.venv-3.14/bin/python -I -B "General tools/price_collection.py" collect --hours 8 --queue-file "Processed data/Price collection/price queue of the keyed draw, without the 1 company left out on 2026-12-01 at 12.58 (rows left out, nothing else changed).tsv" --second-provider-takes-next > "Processed data/Price collection/collection loop run of 2026-12-01 16.00 by the queue of the keyed draw (output of the program).txt" 2>&1
```

- Nothing done after 15:35 changes the queue file, the list of companies left out or the price tables; `Checks/check_price_queue.py` passed 18 of 18 at 16:17.
- **An SEC reading runs in the background since 16:39** (the AI's, entry 480): `General tools/read_values_from_report_text.py run` reads 2,835 annual reports of first fiscal years (option G) into `Processed data/Values from report text/first years read on 2026-12-01/`, one request every 3 seconds or more, through the download gate with the SEC contact as User-Agent, each report deleted after its reading; 133 reports were read in its first 7 minutes (16:39 to 16:46), so it should end between about 19:00 and 22:00, as the reports' sizes allow. It sends no request to a price provider. The gate lets one fetch through at a time: if the price run starts, the two take turns and neither stops the other. To stop the reading, end its process; what it has read stays, and the same command (in the AI's note, section 4) goes on where it stopped.
- After the price run, the steps of the section of 13:09, and the measurement of a redraw (section of 15:35), as before.

**Done since 15:35 (entries 479 to 481; the AI's note: `Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/note on the order of 15.46 (written by the AI, 2026-12-01).md`):**
- In force: the item values of the run of 16:24 and the company tables of the build of 16:30 (`Processed data/`). The price tables of 13:19 and the price tool's queue of 13:20 stay in force.
- Stage 6: options A (93 current liabilities as total less non-current), D (93 totals replaced by total assets less equity, 85 marked as doubtful), F (an approximated split for 5,087 bank fiscal years, in columns of its own), B (the current section of each report; new column current_section_tagged_in_the_report).
- Stage 14: 689 values of report text got the scale of another row of the same report; 2,203 stay without one.
- Trials at the SEC (75 reports): E gave nothing, C 3 of 25, G 15 of 25.
- Two faults of the AI fixed (the date filed of the approximated split; ratios lost in the first build with the new scales), and times written without the clock in four file names and in entry 480 (corrected in entry 481).
- Checks on the tables in force: table check 29 of 29; raw-file check 0 unverified; column check the same 2 findings; register 9 of 9; split 0 failures; 559 tests, none failed.

**The student's to decide:** see the decision record, section 5, the addition of 16:40.

**NOT COMMITTED after 0c0980b:** everything of entries 471 to 481.

## Added 2026-12-01 at 18:02: THE RUN OF 2026-12-01 AT 16:00 USES THE SAME COMMAND, BUT ITS FIRST LINE NOW NAMES 408 COMPANIES LEFT OUT; 407 companies whose measure values cannot be reliably scaled were left out; values read from report text fill the company table; SEC readings by program go on (decision record, entries 482 to 485)

**For the session that the student prompts for the price run.** The command is unchanged:

```
ulimit -v 4000000 && timeout 30000 /home/joachim/Downloads/python_venv/.venv-3.14/bin/python -I -B "General tools/price_collection.py" collect --hours 8 --queue-file "Processed data/Price collection/price queue of the keyed draw, without the 1 company left out on 2026-12-01 at 12.58 (rows left out, nothing else changed).tsv" --second-provider-takes-next > "Processed data/Price collection/collection loop run of 2026-12-01 16.00 by the queue of the keyed draw (output of the program).txt" 2>&1
```

- **Its first lines** name the queue file, then say `left out | companies in the list of companies left out 408 | rows of the queue still to fetch that are passed over because their company is in that list 18` (no longer 1 and 0: rule R7 of entry 483), then show a batch of 50 at the first provider. None of the 18 rows lies in the stretch that the run can fetch, so the run fetches the same symbols as before.
- The price tool's own weights and queue were built anew at 17:57 for the coverage without rule R7's companies (`Checks/check_price_queue.py` 18 of 18); the run reads its own queue file, not these. After the run, the steps of the section of 13:09 as before.
- **SEC readings by program run in the background, one at a time through the download gate** (two at once collide in the gate; entry 484): the reading of 2,835 first years (option G) since 16:39; after it, the AI retries its reports that were not fetched (not those stopped for their size) and goes on with the reading of option C (`Processed data/Values from report text/current liabilities read on 2026-12-01/`, stopped at 17:58 after 114 reports; command in `Data collection pipeline.md`, section 14). They send no request to a price provider. If the price run starts meanwhile, the gate lets the two take turns.

**Done since 16:41 (entries 482 to 485; the AI's note: `Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/note on the orders of 17.24 (written by the AI, 2026-12-01).md`):**
- In force: the profit table of the run of 17:41, the coverage of 17:45 (15,763 covered), the item values of the run of 17:45 (the same bytes as at 16:24), the company tables of the build of 17:51, the list of companies (20,909) and the master split (20,909 units in force, 4,170 on the test side) without rule R7's companies.
- Scales from the texts on disk (`General tools/find_scales_in_report_text.py`): 912 values; the 407 companies whose measure values still have none are left out (rule R7).
- Values read from report text placed into the company table (READINGS_TABLE of the builder): 59 values of 20 rows from the trials so far; the full readings follow.
- Checks: 30 of 30; raw-file check 0 unverified; column check the same 2 findings; price queue 18 of 18; register 9 of 9; split 0 failures.

**The student's to decide:** the two proposals of new measures (decision record, section 5, the addition of 18:02).

**NOT COMMITTED after 0c0980b:** everything of entries 471 to 485.

## Added 2026-12-01 at 19:14: THE PRICE RUN OF 2026-12-01 AT 16:00 HAS NOT BEEN STARTED; ITS COMMAND IS STILL THAT OF THE SECTION OF 18:02; the reading of G is done, the reading of C runs (decision record, entry 487)

- **Price run.** No output file of it and no loop running between 19:05 and 19:10. The command in the section of 18:02 is the one to use; nothing of this section changes it (the run reads its own fixed queue file; stage 14 and the readings of report text change nothing it reads).
- **Reading of G** (2,835 first years): done; 2,831 reports read, 4 stopped for their size; `choose` written (`Processed data/Values from report text/first years read on 2026-12-01/chosen values.tsv`).
- **Reading of C** runs in the background since 19:10 (1,074 reports to read; about an hour), with the command of `Data collection pipeline.md` section 14.3. A stop loses at most the report in work: the same command goes on where it stopped. Since 19:08 the reader fetches a report at most once in a run (entry 487; the order of C names 225 reports on two or more rows).
- **After C, in this order:** `choose --output-folder "Processed data/Values from report text/current liabilities read on 2026-12-01"`; `Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/measure_the_columns_of_other_years.py` (counts only); set the 5 company-table files of the build of 17:51 aside, file by file (entry 486); stage 14 (`build_measure_tables.py companies`); rule R7 as a dry run (`find_companies_to_leave_out.py find`, without `--write`); the checks; a records entry. The scale tool (`find_scales_in_report_text.py`) needs no new run: it reads neither reading.

## Added 2026-12-01 at 20:23: THE PRICE RUN OF 2026-12-01 AT 16:00 HAS STILL NOT BEEN STARTED; ITS COMMAND IS STILL THAT OF THE SECTION OF 18:02; the readings of G and C are done and in the company tables (decision record, entry 488)

- **Price run.** No output file of it and no loop running at 20:23. Use the command of the section of 18:02 unchanged. Its first lines still name 408 companies left out and 18 rows passed over: rule R7 added no company.
- **Done since 19:14 (the AI's note: section 11 of `Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/note on the orders of 17.24 (written by the AI, 2026-12-01).md`):**
  - The reading of C ended at 20:04 (1,169 of 1,170 reports), and both readings' values were chosen.
  - In force: the company tables of the build of 20:06, with values placed into 1,641 rows of first years and 94 rows of C. The item values of 17:45, the coverage of 17:45 (15,763 covered), the list of companies (20,909) and the master split (20,909 units, 4,170 on the test side) are unchanged.
  - Rule R7 (dry run): no company more; `Companies left out of the collection.tsv` keeps 408 rows.
  - Fixed: the leave-out tool's misplaced `else` (test L29) and K30's search for the report read.
  - Checks: tables 30 of 30; raw-file check 0 unverified; column check the same 2 findings; price queue 18 of 18; split 0 failures; tests 580, none failed.
- **The student's to decide:**
  1. the two proposals of new measures (decision record, section 5, the addition of 18:02);
  2. whether to tie by the column of the row's own year (4 + 30 rows);
  3. whether MESABI TRUST and the 7 CurrencyShares trusts, whose placed equity is 3 or 0 as printed, stay among the companies;
  4. whether to restore the committed version of the raw-file check's sample, which the AI's run of 20:13 wrote anew.

**NOT COMMITTED after 0c0980b:** everything of entries 471 to 488.

## Added 2026-12-01 at 21:37: THE PRICE RUN OF 2026-12-01 AT 16:00 HAS STILL NOT BEEN STARTED; ITS COMMAND IS STILL THAT OF THE SECTION OF 18:02, BUT ITS FIRST LINE NOW NAMES 416 COMPANIES LEFT OUT AND 19 ROWS PASSED OVER (decision record, entries 490 and 491)

- **Price run.** No loop running at 21:37. The command of the section of 18:02 is unchanged. Its first lines now say `left out | companies in the list of companies left out 416 | rows of the queue still to fetch that are passed over because their company is in that list 19`: MESABI TRUST (MSB, rank 1803) is the 19th, far past the about 425 symbols the run can fetch, so the run fetches the same symbols as before.
- **Done at the student's answers of 21:02 (entry 490):**
  - Rule R8 took out MESABI TRUST and 7 CurrencyShares trusts (`Companies left out of the collection.tsv` 416 rows; list of companies 20,901; master split 20,901 units, 4,169 on the test side; coverage 15,755).
  - The split of banks is register rows B04 and B05 (items B04 and B05; new column names).
  - Stage 14 ties a report also by the column of the row's own year, from the readings' tables on disk.
- **In force:** the profit table of the run of 21:15, the coverage of 21:15, the item values of 21:20, the company tables of the build of 21:25 (written 21:26), and the price tool's own queue of 21:26.
- **Checks:** tables 30 of 30; raw-file check (parts S and T) 0 unverified; column check the same 2 findings; price queue 18 of 18; split 0 failures; register 9 of 9; tests 585, none failed.
- **The student's to decide:** proposal 2 (current liabilities summed from their tagged line items), after the AI's answer on where it applies; whether to restore the committed version of the raw-file check's sample (entry 488).

**NOT COMMITTED after 0c0980b:** everything of entries 471 to 491.

## Added 2026-12-01 at 22:07: THE PRICE RUN OF 2026-12-01 AT 16:00 HAS STILL NOT BEEN STARTED; ITS COMMAND IS STILL THAT OF THE SECTION OF 18:02, AND ITS FIRST LINE STILL NAMES 416 COMPANIES LEFT OUT AND 19 ROWS PASSED OVER (decision record, entries 491 and 492)

- **Price run.** No process of `General tools/price_collection.py` was running at 22:07. Nothing that the run reads has changed since the section of 21:37.
- **Done since 21:37:**
  - Section 6.1 of `Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/note on the answers of 21.02 (written by the AI, 2026-12-01).md` answers the student's question on proposal 2: other jurisdictions, filing formats, the files on disk and companies.
    - Its sources were found by a helper agent (its report is saved in that folder).
    - The AI looked the agent's quotations up in their pages in the app's browser.
    - The sources are S087 to S096 of `SOURCES.md`.
  - Entry 491 (the AI's work since 21:02) and entry 492 (the student's message of 21:24:41, logged late).
  - The decision record's section 5 has an addition of 22:04.
  - Rows were added to `File index.md` and `Folder guide.md`, and the row of the five folders set aside was split into five.
- **Checks:** the note's numbers 57 of 57; register 9 of 9; helper files 47 warnings, of which only 2 are new since 20:24 (two program names in entry 491 written without their folder; the entry stays as written).
- **The student's to decide:**
  - proposal 2, with the answer of sections 6 and 6.1 of the note;
  - whether to restore the committed version of the raw-file check's sample (entry 488);
  - the disagreement between `Data source catalogue.md` (section 9.8: PSE EDGE read in the browser) and `SOURCES.md` (S027, S028: never accessed by the AI).

**NOT COMMITTED after 0c0980b:** everything of entries 471 to 492.

## Added 2026-12-01 at 23:18: THE PRICE RUN STARTED AT 23:14 (decision record, entries 493 and 494); proposal 2 built as register row C19

- **Price run.** Started at 23:14:57 with the command of the section of 18:02. Only its output file is named for its real start: `Processed data/Price collection/collection loop run of 2026-12-01 23.14 by the queue of the keyed draw (output of the program).txt`.
  - Its first lines: the keyed draw's queue; `left out | companies in the list of companies left out 416 | rows of the queue still to fetch that are passed over because their company is in that list 19`; Tiingo's allowance 50 for the hour, 50 chosen.
  - It runs for up to 8 hours (`--hours 8`, `timeout 30000`), and the AI's session is notified when it ends. To stop it earlier, put a file named STOP into `Processed data/Price collection/`.
  - After the run: the steps of the section of 13:09 as before (build the price tables, run their checks, write a log entry with the counts that the programs printed).
- **Done at the student's answers of 22:15 (entry 493):**
  - The raw-file check's sample stays as written at 20:13. `Data source catalogue.md` and `SOURCES.md` were not changed after 22:15 (the order on the catalogues until PSE EDGE is confirmed).
  - Proposal 2 built (it costs only programs and their runs):
    - `General tools/current_liabilities_from_balance_sheet_lines.py` (stage 14a) and its output folder `Processed data/Current liabilities from balance-sheet lines/`;
    - register row C19, and the columns C19_current_liabilities_from_the_lines_of_the_balance_sheet, its dollar column and C19_how in the company table;
    - 1,694 of 2,355 target rows have a value;
    - 61 statement files of the SEC fetched through the gate (5,569,617,536 bytes), kept in `Data downloads/SEC financial statement data sets/`; none deleted.
- **In force:** the company tables of the build of 22:56 (those of 21:25 set aside); the result table of C19 built at 22:56. The profit table, coverage, item values and the price tool's queue are unchanged since the section of 21:37.
- **Checks:** tables 31 of 31 (K31 new); raw files 0 unverified; column check the same 2 findings; master split 0 failures; rules R1 to R8 no company more; price queue 18 of 18; register 9 of 9; tests 605, none failed. The note: `Ad hoc/2026-12-01 Current liabilities from balance-sheet lines (proposal 2)/note on the answers of 22.15 (written by the AI, 2026-12-01).md`.
- **The student's to decide:**
  - whether C19 (or which of its kinds) may fill C17;
  - whether the 61 statement files stay on disk;
  - whether S003 may get a note on this use;
  - the disagreement on PSE EDGE, until it is confirmed by the way.

**NOT COMMITTED after 0c0980b:** everything of entries 471 to 494.

## Added 2026-12-02 at 06:48: THE PRICE RUN OF 2026-12-01 AT 23:14 HAS ENDED; THE STEPS AFTER IT ARE DONE; NO FURTHER LOOP (decision record, entry 497)

- **The run** ended at 06:41:13 on 2026-12-02 ("the time given is over"). 425 requests, all accepted: 400 at Tiingo (8 batches), 25 at Alpha Vantage (1 batch); 424 files hold prices, Tiingo's answer for AGII holds none. 391 companies, ranks 132 to 522 of the queue of the keyed draw. This was the last price fetch of the project (entry 431): no loop is to be started.
- **Done after the run, as the section of 13:09 on 2026-12-01 says:**
  - the price tool's own queue built anew at 06:43 (907 companies with prices on disk, 516 before); its tables of 21:26 copied aside into `Processed data/Price collection/queue tables of the build of 2026-12-01 21.26 (superseded 2026-12-02, the prices of the run of 2026-12-01 23.14 were added)/`;
  - the price tables built anew at 06:43 (974 price files, 105,901 rows, 893 covered companies with a row, 507 before); those of 13:19 moved into `Processed data/Tables of measures, price tables of the build of 2026-12-01 13.19 (superseded 2026-12-02, the prices of the run of 2026-12-01 23.14 were added, and companies left out since 13.19 are no longer covered)/`;
  - checks: tables 31 of 31; price queue 18 of 18; raw-file check part P 0 unverified; column check 30 findings (the 2 known ones, and 28 in the Tiingo file of CAB, which gives the price table no row);
  - the redraw measured again, as the section of 15:35 on 2026-12-01 said; nothing was redrawn.
- **The outputs:** `Ad hoc/2026-12-02 After the price run of 2026-12-01 23.14/` (the counts of the run and their program, the checks, the measurement of a redraw).
- **In force:** the price tables of 06:43 and the price tool's queue of 06:43 on 2026-12-02; the company tables of the build of 22:56 on 2026-12-01; the profit table, coverage and item values as in the section of 23:18.
- **Seen, not acted on:** 10 pairs of Tiingo fail the split test (223 months, 184 of them of AWRE), so they have P02 and no P01; the CAB file has empty and out-of-order cells but gives no row.

**NOT COMMITTED after 0c0980b:** everything of entries 471 to 497.

## Added 2026-12-02 at 07:36: the commit of the work after 0c0980b, ordered at 07:26 (decision record, entry 498)

- The student ordered a commit of all code and helper files needed for replication and judgment, with the splits and registers, and without data files, raw source files or the data set for training and testing (entry 498).
- The files are chosen and checked by `Ad hoc/2026-12-02 Commit of the work after 0c0980b/select_and_check_the_files_of_the_commit.py`; what is in and what stays out is in `File index.md`, section "What is in git", the addition of 2026-12-02.
- The commit is made on the branch main, without a push; its hash is in the entry of the decision record that follows entry 498.
- Nothing else changed: the price fetch is over (section of 06:48), and no loop runs.

**Added 2026-12-02 at 07:37: commit 8b3c9ac (07:37:30, branch main, not pushed; decision record, entry 499).** It holds the work of entries 471 to 498 as chosen in the section above. NOT COMMITTED after 8b3c9ac: entry 499 and this line.

## Added 2026-12-02 at 09:57: the pipeline rechecked, a clone tested, the data counted (decision record, entries 500 to 503); nothing in force changed

- The note: `Ad hoc/2026-12-02 Pipeline recheck, reproducibility and the data extracted/note on the pipeline recheck (written by the AI, 2026-12-02).md`; its number check passes 37 of 37.
- A clone cannot run the pipeline end to end from the repository alone. Given every input of this computer, a clone rebuilt every table of measures with the same bytes (note, section 2).
- Companies with prices and every measure that applies to them in every year of their life within 2010 to 2025: 39 test and 180 training companies, under the AI's reading of the student's rules of 09:44 (note, section 10).
- A correction of the AI's own work: commit 8b3c9ac left out five tables of picks and orders that stage 14 reads (note, section 5); the student's options are listed there.
- The student's to decide: the note's section 6.
- Two throwaway clones lie in the AI's scratch folder; the second holds hard links to 3,726 files of this computer.
- Found at 09:58 (entry 504): four superseded readable views of the measures register are no longer in the working folder (on disk at about 08:50; in git since c6cbf8a). The AI deleted none and restored none; who deleted them is not known to it.

NOT COMMITTED after 8b3c9ac: entries 499 to 504 and the work of entries 500 to 503.

**Added 2026-12-02 at 10:12: commit 0f7856e (10:11:40, branch main, not pushed; decision record, entries 505 and 506).** It holds only the five tables of picks and orders that stage 14 reads to place the readings at the SEC (note on the pipeline recheck, section 5). Commit 8b3c9ac was pushed at 08:18 on 2026-12-02, not by the AI (entry 506 corrects entry 500). Still not in git: the table of readings in `Processed data/` (its options remain open), and the note, programs, records and helper files written after 8b3c9ac. NOT COMMITTED after 0f7856e: entries 499 to 506 and the work of entries 500 to 506.

**Added 2026-12-02 at 10:19: commit ca6db9d (10:19:20, branch main, not pushed; decision record, entries 507 and 508).** At the student's order of 10:15 it holds the 46 files that govern the collection order, the draws and the decisions on what is collected: the price tool's fetch log and queues, the queues of the keyed draw, the coverage, the decisions on companies left out and put back, the table of readings and the reports read, the reports to read of the profit text search, the list of companies and the key from symbols to companies, and the inputs of the orders of 2026-12-01 under `Ad hoc/`. These are the first files of `Processed data/` in git; datasets and raw files stay out (the list of what stayed out is in entry 508). The branch is two commits ahead of origin/main. NOT COMMITTED after ca6db9d: entries 499 to 508 and the work of entries 500 to 508.

## Added 2026-12-02 at 12:14: the pipeline in one program (entries 509 and 511); the clones deleted (entries 510 and 512); nothing in force changed

- **The program:** `General tools/run_pipeline.py`, the data collection pipeline in one program, with the main method `all` (the 25 local steps in order, then 9 data checks and 20 test programs). How to use it: `Data collection pipeline.md`, section 19. Its tests: `General tools/test_run_pipeline.py`, 41 of 41.
- **Tested in clones** (section 19.7): given every input of this computer, `all --set-aside` ran the 25 steps without a failure, and every table of measures came out with the same bytes as in force. 27 of 29 checks passed. The register check fails without the chosen values of 2026-11-26, which the clone was not given. The column check has the 30 findings that stand on this computer since 06:44, so `all` ends with code 6 on the tables in force.
- **Not run on this computer's tables:** that would set aside every table it rebuilds, and needs the student's yes (rule 9 of `Folder guide.md`).
- **Deleted at the student's order of 11:34:** all five clones of the day (the last two at 12:07, after the comparison of their tables), the scratch copies, and the test folders left in `/tmp`. Before that, a check found no file of this computer whose last copy lay in a clone. The line of the section of 09:57 on two clones in the AI's scratch folder no longer holds. The 76 folders set aside under `Processed data/`, the raw downloads and the files in git are kept.
- **Open for the student:** the decision record, section 5, the addition of 12:14.

NOT COMMITTED after ca6db9d: entries 499 to 512 and the work of entries 500 to 512.

## Added 2026-12-02 at 12:37: what relies on the 58 set-aside folders (decision record, entries 513 and 514); nothing moved or deleted

- The student asked whether the files that no program names are essential to any ad hoc or data-filling task. The answer is `Ad hoc/2026-12-02 Set-aside folders that no program names/note on what relies on the set-aside folders (written by the AI, 2026-12-02).md`.
- Data collection and filling need none of the 58: the clone run of section 19.7 of `Data collection pipeline.md` held none of them.
- By the AI's reading, ad hoc tasks rely on 5 folders (249.3 MB):
  - G1: the state of four notes of 2026-11-30 whose checks fail;
  - G2: the tables of three collection decisions;
  - G3: the only record of a count that register row P01 states.

  Nothing relies on the other 53 (1,424.5 MB).
- The checks of notes, run today: 11 of 23 pass. Of the others, only the 4 of G1 fail for want of one of these folders.
- Open for the student: which folders are kept (the note, section 5); whether the four checks of 2026-11-30 are changed to read the kept tables.

NOT COMMITTED after ca6db9d: entries 499 to 514 and the work of entries 500 to 514.

## Added 2026-12-02 at 12:45: the 53 set-aside folders moved into the trash (decision record, entries 515 and 516)

- **The move:** at the student's order of 12:38 ("Delete files that are known to be unnecessary."), the 53 folders under `Processed data/` on which nothing relies were moved into the user's trash. The 5 folders of groups G1 to G3 stay.
- **The checks:** `Ad hoc/2026-12-02 Set-aside folders that no program names/check_the_move_to_the_trash.py` passes 5 of 5, and the pipeline's `status` finds every prerequisite.
- **The trash:** it was not emptied. The 1,424.5 MB are freed only when it is, and the folders can be restored until then. One folder lies in the trash inside a wrapper folder, because its name was too long for the trash's record.
- **The helper files:** 50 rows of `File index.md` were taken out and kept word for word in the Ad hoc folder. The helper check shows 62 warnings: the 56 of before, and 6 for entries of the decision record that name moved folders.
- **Open for the student:** whether the trash is emptied of these folders; whether the four checks of 2026-11-30 are changed to read the kept tables.

NOT COMMITTED after ca6db9d: entries 499 to 516 and the work of entries 500 to 516.

## Added 2026-12-02 at 13:05: the data assessed; empty entries and zeros; complete months; non-material changes (decision record, entries 517 and 518); nothing changed

- **The trash:** the student deleted the 53 folders from the trash. At 12:50 the trash was empty and 17,013,563,392 bytes were free.
- **The note:** `Ad hoc/2026-12-02 Data assessment, zeros, complete months, non-material changes/note on the data, zeros, complete months and non-material changes (written by the AI, 2026-12-02).md`; its number check passes 72 of 72.
- **Empty entry or zero:** kept apart in the files and by the loader (None and a mask against 0). In meaning, an empty cell of share pay, buybacks, capital expenditure, purchase obligations or lease liabilities can be a zero that the report did not state.
- **At least one complete month:** 109 of 180 test and 437 of 713 training companies with prices, by the AI's reading; the variants give 100 to 130 and 404 to 551.
- **Non-material changes:** sixteen kinds. The pipeline adjusts only ratios for the currency. The changes each kind would need are flags, new columns from files on disk (new measures, which need the student's consultation), or new downloads for vintages of economy series.
- **Correction of the morning's note:** 131 training companies, not 168, have rows in more than one stated currency.
- **Open for the student:** empty cells read as zero, item by item; which changes of section 4 of the note are made; which reading of a complete month counts.

NOT COMMITTED after ca6db9d: entries 499 to 518 and the work of entries 500 to 518.

**Added 2026-12-02 at 16:04: commit 41cae72 (13:39:56, branch main, not pushed; decision record, entries 519 to 521).** At the student's order of 13:35:03 it holds 134 files for a copy of the repository, chosen by `Ad hoc/2026-12-02 Commit for replication from a copy of the repository/choose_the_files_of_the_commit.py`; `Data collection pipeline.md`, section 19.8, says what a copy has to make itself.

## Added 2026-12-02 at 16:04: the price collection can be opened again; zeros and the data for non-material changes (decision record, entries 522 to 524)

- **The switch:** `Price collection settings.tsv` (in the variant folder) says closed, as the student decided in entry 431. While it says open, `python -I -B "General tools/run_pipeline.py" fetch prices --allow-requests --hours H` runs the price loop with the queue, providers and rule of the second provider written there; the loop's time limit is H hours and one hour more. Read `API rules of the data sources.md` first. After a fetch: `run 14-prices 13-price-queue --set-aside`, then `check price-queue raw-files-prices columns`. `Data collection pipeline.md`, section 19.9. Tests: 55 of 55 pass. **Start no price loop unless the student opens the collection.**
- **Decided by the student (entry 522):** the models only need to tell a reported zero from a value not found; no empty cell is read as zero. Reports name, in each sentence, the set a number is counted in, the set it is compared with, and the unit of every bound (memory reports-name-sets-and-scales; section 2 of the decision record).
- **Economy zeros:** E01 to E07 hold no 0 and no empty value in the long table (91,662 rows); a value not found is a missing row or an empty cell. The 24 zeros of the World Bank's public-sector debt series for Israel (not used by any measure) stand for values not given. Note: `Ad hoc/2026-12-02 Economy zeros and the data for non-material changes/note on zeros in economy measures and the data for non-material changes (written by the AI, 2026-12-02).md`.
- **Non-material changes:** no kind needs a download for each company; only kind 14 (earlier editions of economy series) needs downloads, one for each series or edition. The other kinds use data on disk, among them the IMF's consumer price file for the 15 covered economies without the BIS's index.
- **Open for the student:** whether and when to open the price collection, and with which queue and hours; whether `General tools/price_collection.py` run by hand should also obey the switch; which non-material changes are made (the new measures among them after consultation); whether tables that a copy cannot rebuild are committed; whether the nine deletions are committed.

NOT COMMITTED after 41cae72: entries 521 to 524 and the work of entries 522 to 524.

**Added 2026-12-02 at 16:16 (decision record, entries 525 and 526): the guard.** At the student's answer "Yes, add the guard", `General tools/price_collection.py` also sends no request while `Price collection settings.tsv` does not say open, run by hand or by the pipeline; a running loop stops once the file no longer says open. Both programs read the file through `General tools/price_collection_switch.py`. Tests: price tool 47 of 47, pipeline program 56 of 56, price draw 19 of 19. Open for the student: whether `General tools/download_gate.py` should also refuse requests to the price providers while the collection is closed. NOT COMMITTED after 41cae72: entries 521 to 526 and their work.

**Added 2026-12-02 at 16:23 (decision record, entries 527 and 528): the gate guarded.** At the student's answer "Yes, guard the gate", `General tools/download_gate.py` sends no request to a price provider (tiingo.com, alphavantage.co and their subdomains, lists of symbols included) while `Price collection settings.tsv` does not say open, and follows no redirect to one (its rule 7). Tests: gate 71 of 71 (none reaches the network), price tool 47 of 47, pipeline program 56 of 56. Open for the student: whether the lists of symbols should stay allowed while the collection is closed; whether the row providers should also bind the gate while it is open. NOT COMMITTED after 41cae72: entries 521 to 528 and their work.

**Added 2026-12-02 at 16:35 (decision record, entries 529 to 531): price information and heavy downloads blocked, lists allowed; commit ordered.** Rule 7 of `General tools/download_gate.py` now blocks only requests for price information while `Price collection settings.tsv` is closed; the providers' lists of symbols pass. Rule 8: while `Heavy collection settings.tsv` (new, in git) is closed, the gate takes no file larger than 100,000,000 bytes from any source. Tests: gate 92, pipeline 57, price tool 47, all passing, none reaching the network. The student ordered a commit of the pipeline changes (entry 529); the nine deletions and the data files stay out of it. Open: whether the deletions are committed; push.

**Added 2026-12-02 at 17:39 (decision record, entries 533 and 534): stage 16, the ruling on zeros, and the plan for the presentation to models.** By Claude Fable 5.2 (the student set the model back at 16:37:37). (1) Stage 16 is built and run: `Processed data/Non-material changes/` holds the adjusted company table and the economy table with periods and changes; the tables of stage 14 are unchanged. Three steps at the end of `General tools/run_pipeline.py all` (28 steps now) and the check non-material-changes (11 of 11 at 17:35). Every rule is the AI's; the parameters stand in `Non-material changes settings.tsv`. What cannot be reconciled and why: `Data collection pipeline.md`, section 20.4. (2) The ruling on zeros: the zero rule of capital expenditure is superseded in the register and the catalogue; the price reader keeps an empty dividend or split cell empty (no table changed); B04 gets a column that names the parts not found; a dash in a statement column stays a stated zero by the AI's reading (`Rulings on measures and what followed.md`, section 35). (3) The plan for the presentation is written and not built; five decisions wait for the student (D1 to D5). (4) Not done: no commit (the last is 75132fb); nothing deleted (three set-aside folders of the first run stand beside the new folder); the report-text table of 563 rows has no adjusted form; the accounting rules were named from memory and not read at a source. Next: the student's answers on D1 to D5, on the dash, and on what to commit.

**Added 2026-12-02 at 18:05 (decision record, entries 537 to 540; the time was read from the clock by the program that wrote this line): decisions on the presentation, a new working rule, and the open questions.** The student decided: economy values by the latest period known by the end of the month (entry 537); company values by the latest fiscal year filed by then, at most 24 months old, with their age told to models; delays from the sources' release calendars, kept on disk as sources; building waits (entry 539). New working rule (entry 538): no time is written before the clock shows it; the writing step reads the clock. The AI's list of nineteen open questions: `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`. Nothing is built, no calendar is read, no request was sent. Next: the student's answers, first on how a web page may be kept on disk (Q1), then the reading of the calendars.

## Added 2026-12-02 at 18:51: five more answers of the student; the release calendars read and kept; nothing built (decision record, entries 541 to 547)

- **Decided by the student:** a web page is kept as extracted text (541); a measured delay may replace a release calendar (542); an economy value has a largest age of 24 months, for series of every rhythm, and a series by the quarter or the month may get one month of margin on its delay, a series by the year none (543, 546); models may read the series kept beside the measures if the pipeline includes them in the data it hands to models (544).
- **Checked:** the student's assumption about the OECD's dated editions (545): it holds as far as the files go; the editions cover 31 of the 46 home economies of the training-side companies with a price. Program and output in `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/`.
- **Read and kept:** 12 pages of 8 sources as text in `Pages kept as extracted text/` (547), with `General tools/keep_page_text.py`; sources S101 to S111. One address answered 403 (the World Bank's release notes since January 2025).
- **Counted:** the delays in whole months from those pages (`Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/measure_delays_from_the_kept_release_calendars.py`). Of the 1,811 series of the economy table, 663 are in groups for which a kept page gives a delay, 117 in the group for which the OECD's editions give a measured one, 31 in a group for which the AI only assumes one (the household consumption of the OECD's dashboard, assumed to come out with its income), and 1,000 in groups without any.
- **Not built:** nothing of the presentation to models; no table of delays. The open points are in section 8 of `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`.
- **Next:** the student's answers to the points of that section 8, and to the questions Q8 and Q10 to Q19 that are still open. No request was sent by a program; nothing is committed after 75132fb.

**Added 2026-12-02 at 19:25 (decision record, entry 549).** The student confirmed that the age of an economy value is counted to the month of the price outcome with which it is paired. Still nothing built; the open points are R2, R3, N1 to N10, Q8 and Q10 to Q19 of `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`.

**Added 2026-12-02 at 19:45 (decision record, entries 550 to 552).** The student answered N1 (the first edition that holds a period gives its known-from month; a fixed delay only before the editions and outside their areas) and N2 (the bounds that can be worked out from the release), and asked for the other open points in plain terms. Written as section 9 of `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`, with units, the reason for each question, what is missing and where its context stands; one count program was added (`Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/count_what_the_groups_without_a_delay_hold.py`). Open with the student: the reading of their sentences on aligning; N3 to N10; Q8 and Q10 to Q19. Still nothing built and nothing committed after 75132fb.

## Added 2026-12-02 at 20:32: the student's rule on aligning economic data replaces the AI's reading of "latest known by then" (decision record, entries 553 to 555)

- **The rule (entry 553):** an economy value is aligned with the period that it measures, and a model may read it for that period, whenever it was published. The month of publication is a data point of its own beside the value and gates nothing. No rhythm is assumed for it: it is entered only where a schedule, a calendar, a news archive or a dated edition states it.
- **Replaced:** the AI's reading of entry 537 and what it built on it in entries 539 to 552 (publication delays as a gate, the margin, the order of evidence). Company values are not touched (entry 539).
- **Done (entry 554):** older schedules read and kept (BLS 2010 to 2026, China 2017 to 2025, the BEA's archive of personal income and outlays 2010 to 2026, two release notes of the World Bank); `Pages kept as extracted text/` now holds 50 files and is in git (commits 4b5d739 and 1980f7d, not pushed). The World Bank needs no download: the AI's address was wrong.
- **Open with the student (section 10.6 of `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`):** what a model reads when a series has no value for the period of the month (the largest age of 24 months); that a value of a period also holds what happened later inside the period; whether the known-from month is wanted as a data point; the fiscal years of Hong Kong, Singapore and Thailand (Q8); and Q10 to Q19 as before.
- **Waiting for the student:** the file "2025 Global Debt Monitor" of the IMF, which the student offered to download.
- **Not read yet:** the BEA's archive for the first estimates of GDP; earlier releases of the OECD, Eurostat and the BIS; China's calendars before 2017.
- **Still nothing built** of the presentation to models.

**Added 2026-12-02 at 20:44 (decision record, entries 556 to 558).** Decided by the student: when a series has no value for the period of the month, a model may read the latest earlier value up to 24 months old, with its period and age (556). The student's rule of evidence for the IMF's Global Debt Database (557): its updates are dated by official IMF documents that refer to them. Five IMF blogs read and kept (558): the values of 2020, 2021, 2022, 2023 and 2024 were published in December 2021, December 2022, September 2023, December 2024 and September 2025. `Pages kept as extracted text/` holds 55 files, all in git (third commit 4c949ef, not pushed). Nothing is waiting for a download any more. Open with the student: A2, A3 and A4 of section 10.6 of `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`, and Q10 to Q19. Still nothing built.

## Added 2026-12-02 at 21:25: the student's rulings of 21:06 to 21:09; the lease estimate taken out; a home economy for each row (decision record, entries 559 to 562)

- **The student's general rule (561):** aligning economic and business information matters more than keeping a model to what entities could know at the time.
- **Settled (559, 560):** the known-from month as a masked data point; the three ages; rows by their own report, values from later filings included; the 9,816 late rows never apply; the base year 2017 stays; both forms side by side; one economy table; the keys as a table; the split tool may make the copies; more may be downloaded on economy measures and jurisdictions.
- **Done (562):** stage 16 no longer estimates the lease liability (a state column instead; 125 columns; check 11 of 11); new stage 17 with the home economy of each row (3,356 of 104,230 training-side rows differ from the company's one home economy). 29 local steps, 24 test programs.
- **Open with the student:** which fiscal year a company's month reads (C1 of section 11.4 of `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`); the fiscal years of three economies in the IMF's debt series (Q8).
- **Next, in this order:** the table of publication months; the economy table for models; the table of keys (after C1); the copies by the split tool; the loader function and its tests; steps, checks and documents. Nothing of this is built. Nothing is committed after 4c949ef.

**Added 2026-12-02 at 22:40 (decision record, entries 563 to 565): the table of keys, and the rule on dashes.** By Claude Fable 5.2.

- **Decided by the student (563):** a company's month reads the fiscal year it lies in, whenever the report was filed (“Fiscal year 2019”).
- **Ordered by the student (564):** fetch the IMF file through the gate and ask the student if it fails; infer what a dash means, and treat an ambiguous dash as not found; keep the folders set aside.
- **Done (565):** stage 18, the table of keys (`Processed data/Keys for models/fiscal year that each company-month reads.tsv`; training side 80,219 company-months, 72,265 with a fiscal year). The rule on dashes in stage 14: a zero read from a dash stays only where a sum of the balance sheet confirms it (company table: 54 such zeros, 43 confirmed; 9 of 130,816 rows changed). Stages 14a, 16, 17 and 18 run again; four data checks pass. 30 local steps, 25 test programs.
- **Refused:** the IMF's site answered the gate with HTTP 403 for the statistical appendix of the October 2026 World Economic Outlook. The student is asked to download it.
- **Open with the student:** the five points of the table of keys that are the AI's reading (section 12.2 of `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`); whether the 182 zeros of the table from report text whose printing is not recorded are worked through (section 12.6); Q8 after the file is there.
- **Next, in this order:** the table of publication months; the economy table for models; the copies by the split tool; the loader function and its tests; steps, checks and documents. Nothing of this is built. Nothing is committed after 4c949ef.

**Added 2026-12-02 at 23:09 (decision record, entries 567 to 570): the dashes of the text run, the helper file of dashes not resolved, the IMF file; stopped at the usage limit.** By Claude Fable 5.2.

- **Ordered by the student (567, 568):** work through the 182 zeros of the text run by program; a dash whose meaning a program cannot settle is an unknown value, and a helper file keeps track of those dashes.
- **Done (570):** all 182 looked up in the report texts on disk: 27 written with a digit stay, 11 dashes confirmed by a sum stay, 144 dashes are unknown values now. `Dashes not resolved.tsv` lists every dash not taken as zero (168 lines, both sides together). The company table is unchanged. Check tables: 33 of 33.
- **The IMF file (569, 570):** taken in as `Data downloads/IMF/ONLINE STATISTICAL APPENDIX - IMF.org.pdf`. It gives the months of the fiscal years (Hong Kong and Singapore April to March, Thailand October to September) and not the year under which a fiscal year is filed. Q8 stays the student's choice.
- **TO DO, left when the usage limit was reached:** read the result of the check raw-files (started 23:03, on the tables of 23:02) or run it again; run the checks leave-out and values-from-report-text and all test programs on the tables of 23:08; bring `Data collection pipeline.md`, `File index.md`, `SOURCES.md`, the open-questions document and the rulings document up to date for entries 567 to 570; commit the kept page of the appendix under the standing order of entry 553; then begin the table of publication months.
- **TO DO, later and only if the student wants it:** settle the 168 dashes of `Dashes not resolved.tsv` by reading their reports.

**RESUME HERE. Added 2026-12-02 at 23:59 (decision record, entries 571 and 572): the state at the end of the session of 2026-12-02, written for a start after a restart of the computer.** By Claude Fable 5.2.

*What is done and checked.*
- The collection pipeline has 30 local steps and 25 test programs; stages 16 (forms adjusted for non-material changes), 17 (home economy of each row) and 18 (the fiscal year that each company-month reads) are built.
- The rule on dashes is in stage 14: a zero that a report prints as a dash stays only where a sum confirms it; all others are unknown values, listed in `Dashes not resolved.tsv` (168 lines).
- The tables on disk are those of the build of 23:08 on 2026-12-02. On them these checks passed: tables (33), leave-out, values-from-report-text (28), non-material-changes (11), register (9), raw-files (0 entries not verified); all 25 test programs are clean; the helper check gives its 72 standing warnings.
- Committed and pushed at the student's order of entry 571, in the commit made after entry 572 (`git log` shows it): programs, settings, helper documents, registers, the copies of the student's words, the kept lines of the IMF's appendix.

*What is not in git, on purpose* (the student's rule of entry 571: no file that a program writes again): everything under `Processed data/`; `Dashes not resolved.tsv` (written again by `General tools/run_pipeline.py run 14-unresolved-dashes`); `Measures register (readable view).md` (written again by `Checks/check_measures_register.py --write-view` after the present file is moved aside); the printed outputs of one-off programs. Also not in git: raw downloads, the folder of keys, the student's notebook, and nine deletions that only the student can order committed.

*First steps after a restart.*
1. Read this block, then entries 563 to 572 of `AI use and decision record.md`, then section 13 of `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`.
2. Run `General tools/run_pipeline.py status`: it says which outputs are on disk. Nothing has to be built again; the files under `Processed data/` survive a restart. The session's temporary folder does not survive and holds nothing that is needed.
3. Python for every program: `/home/joachim/Downloads/python_venv/.venv-3.14/bin/python -I -B`, under `ulimit -v 4000000` and `timeout`.

*The build that comes next, in this order (nothing of it is begun).*
1. **The table of publication months:** for each economy series and period the month in which the value was published, only where a source states it; masked elsewhere; no rhythm assumed (entries 553 and 559). Sources on disk: the dated editions of the OECD (the first edition that holds a period); the release calendars and archives kept under `Pages kept as extracted text/` (BIS, BEA, BLS, IMF, World Bank, OECD, Eurostat, China); the five IMF blogs that date the Global Debt Database. The one-off programs that already read them: `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/measure_delays_from_the_kept_release_calendars.py`, `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/check_what_the_oecd_editions_on_disk_cover.py`, `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/measure_publication_delays_from_the_oecd_editions.py`. To write: a program in `General tools/` with tests, a step of the pipeline program, a check.
2. **The economy table for models:** one table for both sides; each value with its period, its publication month and a mask; a month without a value of its own period reads the latest earlier value up to 24 months old, with its age (entry 556).
3. **The copies** by `General tools/split_tool.py copy --split-name master`, also locked test copies; the price table must be unpacked first.
4. **The loader** in `General tools/data_loader.py` with tests: values, masks, periods, ages, publication months; both forms of a measure side by side (as reported, adjusted).
5. Steps, checks and documents for 1 to 4.

*Still to read, by the student's order "Do not assume any rhythm. Read older schedules":* the BEA's news archive for the first estimates of GDP; earlier releases of the OECD, Eurostat and the BIS (its calendar begins 2022-09); China's calendars before 2017.

*Waiting for the student (each is put with its options in the open-questions document).*
- K1 to K4 of the table of keys (section 12.2): the settings of `Presentation settings.tsv` are the AI's reading; K1 goes against the letter of the ruling of entry 559.
- Q8 (section 13.2): under which year the IMF files the fiscal years of Hong Kong, Singapore and Thailand; the appendix gives the months, not the rule.
- Whether the 168 dashes of `Dashes not resolved.tsv` are settled by reading their reports.
- Whether `Dashes not resolved.tsv` and the readable view of the register go into git after all, so that a reader of the repository sees them without running a program.
- Whether the outcomes on the price side get a form in real terms; whether the nine deletions are committed; whether `General tools/run_pipeline.py all --set-aside` is run on this computer's tables.

*Standing limits.* The price fetch and the heavy collection are closed; only the student opens them. Fourteen folders set aside under `Processed data/` are retained until the student deletes them or orders it. No commit and no push without the student's word.
