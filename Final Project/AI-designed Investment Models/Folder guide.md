# Folder guide

Variant "Evaluation of AI-designed Investment Models". Written by the AI (Claude Fable 5.2) on 2026-11-25 from section 3 of the plan that the student approved (decision record, entry 37). It says where each kind of file lies and which rules hold for the folders. It is kept current: a new folder is entered here when it is made.

Parts of this guide are proposals of the AI that the student approved with the plan. The student's own orders behind it are quoted in the decision record, section 2 (folders, downloads and splits; data and splits in common; overwrites and deletes; a central script per model).

## 1. What lies where

Everything lies in `Final Project/AI-designed Investment Models/`. A folder marked "not made yet" is made when it is first needed.

```
Gemini Deep Research Report.pdf     where the student put it; not moved
AI use and decision record.md       the detailed log of the student's actions and the AI's
AI-NOTES.md                         the short running list, at most 300 words
File index.md                       where the work stands; one row per file or folder, with pointers
SOURCES.md                          one block per source, fit for APA references
Folder guide.md                     this guide
Measures catalogue.md               result 1 of the search (not made yet)
                                    [added 09:06 on 2026-11-26: the file exists since stage 3; its section 13 is the one list of the measures in use]
Measures register.tsv               [added 09:20 on 2026-11-26] one row per measure: definition, ruling, program, values, use; start here for any question on a measure
Measures register (readable view).md the same as a page to read, written by a program
Data source catalogue.md            result 2 of the search
API rules of the data sources.md    [added 2026-11-30] what each outside service asks of a program: key, limits, form of the answers,
                                    terms; with citations. Read it before a run that sends requests
Companies left out of the collection.tsv  [added 2026-11-30] the companies that the student ordered out of the list of targets, with the rule
                                    and the evidence for each; the coverage reads it; a program only ever adds rows
Corrections to values from report text.tsv  [added 2026-11-30] the student's corrections of single values read from a report; stage 14
                                    applies them at every run
Gemini report stock-take.md         what the Gemini report names: sources, measures, codes, references
Log evidence/                       word-for-word copies, written by a script from the session transcript:
                                    the student's messages, the AI's questions with their options in the
                                    order shown, and each plan version as it was handed over
Keys (never commit)/                the student's keys for data accounts; git ignores the folder; no script prints them
Data downloads/                     every downloaded file of every source, as downloaded; never changed
    Download manifest.md            one row per file: source, address, size, SHA-256, type found,
                                    screening result, terms, who, when
    originals.sha256                the hashes, for re-checking
    _incoming/                      where a download waits until it is screened
    <source name>/                  one folder per source
Processed data/                     tables made from the downloads by code; shared by all
                                    models; can be rebuilt
    <table name>/                   the table and its record: inputs with hashes, code hash, rows, columns
Data splits/                        (not made yet) training copies and locked test copies of processed tables
    Split register.md               every split: unit, method, strata, share, seed text, tables, who decided, state
    Test set readings.csv           one line per opening, written at the student's decision
    <split name>/units.csv          which unit is on which side
    <split name>/units taken out.csv   (since 2026-11-30) the units taken out of the split after it was drawn, with the side each had; no side is decided again
    <split name>/training/          copies
    <split name>/test (locked)/     copies
General tools/                      code used for more than one purpose, with tests
Source search/                      the search tool, its tests, its query log, the texts it searches
Ad hoc/<date> <purpose>/            (not made yet) one-off scripts with their outputs; nothing imports from here
Checks/                             numeric checks of the documents at this level
Models and simulations/             (not made yet)
    Comparison register.md          which results are compared, and what they must share
    <model or simulation name>/     everything of one model: its code; one central script with a main
                                    method, so that one command runs it; settings; outputs; its own
                                    checks; `README.md` and `Data use.md`
```

Two entries were added while the plan was carried out and are not in the plan's tree: `Log evidence/` (2026-11-25, for the student's order that proposals, their order and decisions are recorded) and `Gemini report stock-take.md` (2026-11-25, stage 1).

## 2. Rules

1. **One direction.** `Data downloads` → `Processed data` → `Data splits` → a model. No step writes backwards.
2. **Downloads are never changed.** Only the download gate (`General tools/download_gate.py`) writes into `Data downloads`, and only new files. A newer version of a file gets its own dated folder. After screening a file is set read-only; `originals.sha256` lets any later run re-check it. A difference gives a warning and stops nothing.
3. **Processed tables are made by code only**, never edited by hand. Each has a record that names its inputs by hash, so it can be rebuilt and compared.
4. **Splits are copies of processed tables**, made only by the split tool. A check counts that the copies together hold exactly the rows the split rule covers, that no unit is on both sides, and how many rows the rule leaves out and why.
5. **A model reads data only through the one loader** in `General tools`. Its code holds no path into `Data downloads`, `Processed data` or `test (locked)`; a test scans for that.
6. **Specific against general.** Code that one model uses lives in that model's folder. When a second model needs it, it moves to `General tools` with tests, and the log says so. One-off work goes to `Ad hoc` and is never imported.
7. **One central script per model or simulation, with a main method.** One command runs the model from the copies to its results; `--help` lists its steps; its `README.md` gives the command and what to expect, so that another person or AI agent can repeat and check it.
8. **A model may use its own sampling, processing and subsets of the training data**, kept in its folder with a record. If a model uses other test data than the master test set, that is written into its `README.md` and `Data use.md`, the split register, the comparison register, the file index, and beside each of its results.
9. **No overwrite or delete happens by default.** A script that can overwrite or delete does so only on input from the person who runs it: a typed y or n, or a flag. When the AI runs such a script it asks the student first and gives that input only after the student's yes; that part is the AI's reading of the student's rule. Downloaded files are outside this: they are never overwritten (rule 2).

## 3. What is not built yet, and why

The split tool, the loader, scoring and the compliance checker are described in the approved plan (sections 5 and 6) and are **not built**. The student directs the analysis (decision record, entry 34); the AI builds them when the student directs a model or a comparison.

## 4. Downloads in short

The student permitted downloads without asking under a condition (decision record, entry 18). The download gate keeps to it: the source must be the publisher's own site or an established repository; the size is read first; a file waits in `Data downloads/_incoming/` until it is screened by the type found in its content; a file that fails stays there unopened and the student is told; nothing is deleted. At least 3 GB of the disk stays free (the AI's own rule). The full rules are in section 4 of the approved plan and in the gate's own text.

## Added 2026-11-25, 18:36

- **Made:** `Processed data/Company list/` and `Processed data/Ticker to company key/`, each a table with its record, written by `General tools/build_company_list.py`.
- **Not made yet:** `Data splits/`. The split tool and the loader exist and are tested; no split has been made.
- **Changed by the student's ruling of 18:23 (decision record, entry 144):** the test set may be read by the AI for tests, and nothing measured on it may influence the training side. The list that the plan called "Test set openings" is therefore a list of readings, `Data splits/Test set readings.csv`, written by the loader at every reading of the test side. The earlier rule that the test copies are read only after an opening line no longer holds.

## Added 2026-11-25, 18:57

- **Made:** `Data splits/master/` (the list of sides, `units.csv`, and its entry) and `Data splits/Split register.md`; `Processed data/SEC filer labels/` (one small table per quarter).
- **Rule 2 changed by the student's order of 18:44 (decision record, entry 153):** a downloaded file is still never changed, but one that is no longer needed may be deleted on the student's order. Each deletion is written into `Data downloads/Deleted files.tsv`; the manifest row with the address stays. The gate's command `retire` does this and deletes nothing without the flag `--yes-delete`.
- **A superseded processed table is kept** beside the new one under a name that says so; nothing was overwritten.

## Added 2026-11-25, 20:10

- **Made:** `Processed data/Company profit/` (written by `General tools/find_company_profit.py`), with `Processed data/Company profit/Text search/` inside it (written by `General tools/search_filing_text_for_profit.py`); `Data downloads/SEC company facts/` (one bulk file, read as a stream); `Ad hoc/2026-11-25 Profit search/` (the scripts and tables that sorted the companies without a profit by cause).
- **Rule 2 as applied to the profit search (student's order of 19:52, decision record, entry 189):** reports fetched for one company may be deleted after they were read. The search tool deletes only when it is started with the flag `--delete-after-reading`, and only through the gate's `retire` command, so every deleted file is in `Data downloads/Deleted files.tsv` and its address stays in the manifest.
- **The gate's limit on unpacked size** was raised by a flag for the one bulk file of company facts (19.6 GB unpacked, never unpacked).

## Added 2026-11-25, 22:05 (student's order of 22:00, decision record, entry 214)

**The tree of section 1 shows the plan's layout. What exists on disk beyond it, and where it belongs:**

- At the top level: `Work in progress.md` (methods and state for going on after a shutdown; entry 208); the result documents `Gemini report stock-take.md`, `Rulings on measures and what followed.md`, `Stage 5 report.md`, `Banks and insurers.md`, `Coverage and spreads.md`; `Keys (never commit)/`; `Log evidence/`.
- `Processed data/Commitments/` (written by `General tools/find_commitment_facts.py` and `General tools/choose_commitment_tags.py`).
- A processed folder that was replaced is kept beside the new one with "(superseded)" in its name: `Processed data/Company profit, first run 20.00 (superseded)/`, and until 2026-12-02 Processed data/Commitments, first pass 21.33 (superseded)/, which was moved into the user's trash at the student's order of that day (decision record, entry 515), with 52 other folders on which nothing relied. Rule 9 stands: nothing is overwritten without the student's input, so the AI moves the old tables aside.
- `Ad hoc/2026-11-25 Commitment search trial/`.
- Still not made: `Models and simulations/`, `Checks/` for the profit and commitment searches, and any copy of a table under `Data splits/master/` (the split itself exists).
- What every file is for: `File index.md`. What is running and what comes next: `Work in progress.md`.

## Added 2026-11-27 (student's order of 09:40, decision record, entry 368)

- **Made:** `General tools/economy_files.py`, the one reader of the downloaded economy files (World Bank, BIS, the BEA's monthly file, Kenneth French's factors), with `General tools/test_economy_files.py`. New code reads these files through it. The older check scripts and one-off scripts that read them with their own lines are left as they were run.
- **Made:** `Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/` (analysis for the student's decision on the scope of collection; nothing imports from it). Its report holds a map of the pipeline: which program serves which stage, and which stages have no program yet.
- **Still not made:** any table of economy measures under `Processed data/`; any program that fetches prices or economy series for all companies; `Models and simulations/`.
- **Rule 9 as applied on 2026-11-27:** the AI gave its own new scripts the flag to replace their own outputs of the same job, written minutes before and cited nowhere. No table of the project and no file written before that job was replaced. The readable view of the measures register was written anew after the old one was moved aside under a name that says so.

## Added 2026-11-27 at 13:45 (student's order of 12:46, decision record, entry 378)

- **Made:** `Data downloads/PSA/` (11 Excel files of the Philippine Statistics Authority that the student downloaded). **How a file that the student downloaded comes into `Data downloads/`:** rule 2 says that only the download gate writes there. The gate has no command for a file that is already on the computer, so `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/take_in_student_files.py` does it with the gate's own functions: it reads the original's hash, copies the file into `Data downloads/_incoming/`, compares the hashes, has the gate screen and accept the copy (manifest row, hash line, read-only), and compares the hash once more. It never changes, moves or deletes the original; without the flag `--take-in` it is a dry run.
- **Made:** in `General tools/economy_files.py`, a reader of Excel files of the zipped kind with the standard library, and readers of the PSA's accounts; `General tools/test_economy_files.py` has 25 tests now.
- **Made:** `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/` (the AI's report with its programs, tables and number check; three documents by helper agents with their task files). Nothing imports from it. Its programs load the program of the morning's folder `Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/scope_of_collection.py` by its path for four functions, so that none is written twice; that program got one new option, `--readings`, and its outputs of the morning are unchanged.
- **Fetched through the gate:** 25 lists of areas from DBnomics into `Data downloads/DBnomics/`, and the SEC's notes data set of April 2026 again into `Data downloads/SEC notes data sets/` (178 MB; the same SHA-256 as the first download, which had been deleted on the student's order of 2026-11-25). Whether it is deleted again is the student's decision.
- **Rule 9 as applied:** the AI gave its own new programs the flag to replace their own tables of the same job, written minutes before and cited nowhere else. The readable view of the measures register was moved aside under a name that says so before the view was written anew; the view of before stands in git at commit 9483b73 as well.
- **Still not made:** any table of economy measures under `Processed data/`; a program for the values of the other company items by fiscal year; a program that fetches prices; `Models and simulations/`.

## Added 2026-11-27 at 14:51 (student's permission and order of 14:38, decision record, entry 385)

- **Two new helper files at the top:** `Collection coverage.md` (the tiers of economies and which companies collection covers) and `Data collection pipeline.md` (which stage is done by a program and which by an agent). A collection job starts by reading the second.
- **Made:** `General tools/collection_coverage.py` with `General tools/test_collection_coverage.py`; `Processed data/Collection coverage/` (written by it); `Checks/check_collection_coverage.py`.
- **Made:** `Ad hoc/2026-11-26 Search methods/run_agent_reads.py` with `Ad hoc/2026-11-26 Search methods/test_run_agent_reads.py`. It lies in the folder of the run it serves, beside the run's form check and merge program, because it knows that run's files (rule 6: code of one method lives in that method's folder). When it starts agents it writes into a folder named "runs by the program" beside the answers of the run (a log and the tool's record of each call; the folder is made at the first run) and, for a faulty answer, into a folder beside the answers; it overwrites and deletes nothing.
- **Rule added by the student (entry 385), kept by the programs:** rote steps are done by programs; no session starts reading agents by hand one after another; only companies and economies in coverage are collected.

## Added 2026-11-27 at 15:46 (student's questions of 15:25, decision record, entry 390)

- **Made:** `Ad hoc/2026-11-27 Target list (processed companies in tiers A to C)/` (the AI's note with its program, tables and number check; nothing imports from it). Its program loads two programs by their paths for one function each, so that none is written twice: `Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/scope_of_collection.py` and `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/economy_sources.py`. Its command editions fetched one file through the download gate into `Data downloads/DBnomics/` (a list of editions; manifest row 9944).
- **Changed:** nothing in `Processed data/`; the coverage table is as it was.

## Added 2026-11-27 at 16:07 (student's decision of 15:59, decision record, entry 394)

- **Changed:** `General tools/collection_coverage.py` holds the new rule on companies (tier A, B or C; processed when the list was limited; a profit figure) and reads the files of the report-text run for it; `General tools/test_collection_coverage.py` has 24 tests; `Checks/check_collection_coverage.py` was written anew (33 checks); `Collection coverage.md` was written anew.
- **Built anew:** `Processed data/Collection coverage/` (16,103 covered companies). **Kept until 2026-12-02:** the table as it stood before, in the folder Processed data/Collection coverage, all companies of tiers A to C, built 14.44 (superseded 2026-11-27)/ (a copy made before the build; the hashes of the three files were compared); it was moved into the user's trash on 2026-12-02 at the student's order (decision record, entry 515).
- **Rule kept by the tool:** a build that would change the set of covered companies is refused unless the option `--covered-set-may-change` is given.

## Added 2026-11-27 at 16:21 (student's order of 16:09, decision record, entry 396)

- **Made:** `General tools/price_collection.py` with `General tools/test_price_collection.py`; `Checks/check_price_queue.py`; `Processed data/Price collection/` (written by the tool). The tool is general, because every later fetch of prices goes through it (rule 6). It loads `Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/scope_of_collection.py` by its path for the reader of the provider's list.
- **Not made:** no price was fetched. When a fetch runs, the gate writes the price files into `Data downloads/Tiingo/` as before, and the tool writes its log of requests into `Processed data/Price collection/`.

## Added 2026-11-30 at 10:55 (student's order of 10:28, decision record, entry 423)

This addition also names what was made since the addition of 16:21 on 2026-11-27, which this guide had not listed. Every file is in `File index.md`.

- **Made on 2026-11-27 after 15:00 (decision record, entries 388 and 398 to 404):** `General tools/fetch_economy_series.py` (the list of economy series to fetch; each fetch is one call of the download gate; its printed outputs are in `Processed data/Economy collection/`); `General tools/find_item_values.py` with `General tools/test_find_item_values.py` (writes `Processed data/Company item values/`); `General tools/build_measure_tables.py` with `General tools/test_build_measure_tables.py` (writes `Processed data/Tables of measures/`); `Checks/check_measure_tables.py`. Price files lie in `Data downloads/Tiingo/` and `Data downloads/Alpha Vantage/`.
- **Made on 2026-11-30 (entries 407 to 422):** `Data downloads/IMF/` (files of the IMF's interface for programs); `Ad hoc/2026-11-30 IMF data for the gaps of the economies/`; `Processed data/Economy series/` (the store of extracted economy series; the raw economy files stay on disk until the measures are final, entry 421).
- **Made for the order of entry 423:** `Ad hoc/2026-11-30 Models behind the information estimates/` (the AI's description of the two small models that steered the collection, widened on 2026-11-30 at the order of entry 441 into the one full explanation of all five estimates of what a company adds; its number check, copies of two tables of the price queue as they stood at 10:02, a small count program, four printed outputs and a copy of the AI's recap in chat of 08:30). Nothing imports from it, and it holds no new analysis.
- **Made for the order of entry 429 (added 12:04 on 2026-11-30; decision record, entry 430):** `Ad hoc/2026-11-30 Options for a coverage rule that weighs what a company adds/` (the AI's note with options for a rule that weighs what a company adds, the program that prints its numbers with nine tables and its printed output, the number check, a copy of the queue's weights as the run read them, and four subfolders with superseded runs). A draft: nothing imports from it and no pipeline file was changed.
- **Made for the orders of entries 431 and 433 (added 13:47 on 2026-11-30; decision record, entry 435):** the tool `General tools/price_draw.py` with its tests `General tools/test_price_draw.py`; the queue it wrote, `Processed data/Price collection/price queue of the keyed draw.tsv`, beside the price tool's own queue in `Processed data/Price collection/`; `Ad hoc/2026-11-30 Keyed draw for the last price fetch/` (the AI's note, the comparison of orders with its tables, the build's printed output, the number check). In `Processed data/Price collection/` there are also the printed outputs of the two loops of 2026-11-30 (the one that was paused at 13:24 and the one that runs on the queue of the draw) and the stop file that paused the first, kept under a name that says so.
- **Made for the order of entry 444 (added 16:44 on 2026-11-30; decision record, entry 445):** `Ad hoc/2026-11-30 Whose prices a price file holds/` (the AI's note on which rows of the price table are another company's prices, its program, six tables, a copy of the pairs table of 15:50 and its check). Nothing imports from it, and it changes no pipeline file.
- **Made for the student's answers of entry 465 (added 08:25 on 2026-12-01; decision record, entry 466):** `Ad hoc/2026-12-01 Items from other reports, values that cannot be converted, and the five companies without a row/` (the AI's note on the three answers, its counting programs, their saved outputs and the check of the note's numbers). Nothing imports from it. Two of its programs write one table each into `Processed data/` and replace none: the queue of the run without the companies left out, and the list of their price files on disk.
- **In git and not in git (added 14:18 on 2026-11-30; decision record, entries 436 and 437):** `Processed data/` and the downloaded files are not in git, by the student's order of 2026-11-27; `File index.md`, section "What is in git", says what each commit took. A record of the price fetch that a reader needs in order to judge the order of the fetch is therefore kept as a copy beside the AI's note in `Ad hoc/2026-11-30 Keyed draw for the last price fetch/` (the queue of the keyed draw, the companies given when it was built, the fetch log).
- **Tables that a running program writes anew:** at each re-ordering the price loop replaces `Processed data/Price collection/feature weights.tsv`, `Processed data/Price collection/price queue.tsv`, `Processed data/Price collection/queue - what a stretch from the start holds.tsv` and `Processed data/Price collection/symbols without prices of their company.tsv`. A document that states their numbers keeps a copy of the tables beside it and says of which build they are.
- **Superseded folders under `Processed data/`:** each is kept beside the new one under a name that says what it was and why it was replaced (rule 9).
- **Still not made:** `Models and simulations/`.
- **A delimiter in git (added 2026-12-01 at 09:17; decision record, entries 471 and 472):** commit 0c0980b holds Claude Fable 5.2's work up to 08:56 on 2026-12-01, as it stood when its usage credits ran out. Changes after that commit are Claude Opus 5.5's, until the decision record names another model.
- **Made for the student's answers of 12:47 and 12:48 on 2026-12-01 (added 14:00; decision record, entries 474 to 476):** the AI's note on these answers, `Ad hoc/2026-12-01 Items from other reports, values that cannot be converted, and the five companies without a row/note on the rulings of 12.47 (written by the AI, 2026-12-01).md`, and beside it in the same folder its number check, its counting and comparing programs and the saved outputs of every stage, check and test run after 12:47. Nothing imports from it, and its programs write nothing. New beside it: `Data splits/master/units put back.csv` (units put back into the master split, written by `General tools/split_tool.py put-back`) and the folder Processed data/Superseded documents/ (documents that a program wrote anew, kept as they stood; moved into the user's trash on 2026-12-02 at the student's order, decision record, entry 515).
- **Made for the student's answers of 14:16 on 2026-12-01 (added 14:41; decision record, entries 477 and 478):** `Ad hoc/2026-12-01 Redraw of the price queue, liabilities by filing, and the report-text companies/` holds the measurement of a redraw of the price queue, the counts of the rows without current or non-current liabilities, the list and the order of the 927 companies of the report text whose reports were read again, the AI's note on these answers with its number check, and the saved output of every run, check and test of this work. Nothing imports from it. New in `General tools/`: `General tools/order_by_information_gain.py` (the order of a targeted collection) with its tests. New: the folder `Processed data/Values from report text/liabilities read again on 2026-12-01/` (the tables of the reading again; the reports were deleted after their reading).
- **Made for the student's order and questions of 15:46 on 2026-12-01 (added 16:41; decision record, entries 479 to 481):** `Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/` holds the AI's note on that order, the survey of the files on disk for options A to G, the count and validation of the values without a scale, the trials of options C, E and G at the SEC and the list and order of the first years read in full, with every output. The tables of the trials and of the full reading stand under `Processed data/Values from report text/` (folders named for the trial or the reading and the date); stage 6 writes one table more, `Processed data/Company item values/current section of each report.tsv`.
- **Made for the student's orders of 17:24 to 17:29 on 2026-12-01 (decision record, entries 482 to 485):** the same folder, `Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/`, holds the note on these orders, the programs that list the companies of rule R7, compare the scales of two statements and list the reports of option C, and every output. New in `General tools/`: `General tools/find_scales_in_report_text.py` with its tests. New in `Processed data/Values from report text/`: the table of scales found in the texts, the table of readings for the company table and the folder of the reading of option C.
- **Made after 19:05 on 2026-12-01 (decision record, entries 487 and 488):** in the same folder, two counting programs (the columns of other years; the readings and the values placed), the outputs of the ends of the readings of G and C, their choices, the build of 20:06 and every check and test after it, and section 11 of the note on the orders of 17.24. The tables of measures of the build of 17:51 stand set aside under `Processed data/`, in a folder whose name says why.
- **Made for the student's answers of 21:02 on 2026-12-01 (decision record, entries 490 and 491):** in the same folder, the note on the answers of 21.02 with its number check, the program that measures where current liabilities could be summed from their tagged line items, and the outputs of rule R8, the take-out, the stages run again and every check. For the note's section 6.1 (other jurisdictions and filing formats; entries 491 and 492), the same folder also holds the helper agent's report on the sources, saved word for word, the program that looked its quotations up in their pages in the app's browser, and the table of its answers; the sources are S087 to S096 of `SOURCES.md`. The files replaced by that run stand set aside under `Processed data/` in folders whose names name rule R8.
- **Made for the student's answers of 22:15 on 2026-12-01 (decision record, entries 493 and 494):** `Ad hoc/2026-12-01 Current liabilities from balance-sheet lines (proposal 2)/` holds the note on these answers with its number check, the probe of the balance sheets without a current total, the comparison of the company tables with those of 21:25, the counts of the targets and of the statement files, and every output, with the first three lines of the price run of 23:14. New in `General tools/`: `General tools/current_liabilities_from_balance_sheet_lines.py` (stage 14a) with its tests. New in `Processed data/`: `Processed data/Current liabilities from balance-sheet lines/` (the lines kept from the SEC's statement files and the result table of C19), and the company tables of 21:25 set aside in a folder whose name says why. The 61 statement files fetched stand in `Data downloads/SEC financial statement data sets/`.
- **Made after the price run of 23:14 on 2026-12-01 ended (2026-12-02; decision record, entry 497):** `Ad hoc/2026-12-02 After the price run of 2026-12-01 23.14/` holds the program that counts the run (`Ad hoc/2026-12-02 After the price run of 2026-12-01 23.14/count_the_run.py`) with its output, and the outputs of the checks after the run and of the measurement of a redraw. New in `Processed data/`: the price tables of 06:43 with their record and output in `Processed data/Tables of measures/`, the price tool's queue of 06:43 in `Processed data/Price collection/`, and two folders set aside whose names say why: Processed data/Price collection/queue tables of the build of 2026-12-01 21.26 (superseded 2026-12-02, the prices of the run of 2026-12-01 23.14 were added)/ and Processed data/Tables of measures, price tables of the build of 2026-12-01 13.19 (superseded 2026-12-02, the prices of the run of 2026-12-01 23.14 were added, and companies left out since 13.19 are no longer covered)/, both moved into the user's trash on 2026-12-02 at the student's order (decision record, entry 515). The 425 price files of the run lie in `Data downloads/Tiingo/` and `Data downloads/Alpha Vantage/`.
- **Made for the commit ordered on 2026-12-02 (decision record, entry 498):** `Ad hoc/2026-12-02 Commit of the work after 0c0980b/` holds the program that chose the files of the commit and checked them (`Ad hoc/2026-12-02 Commit of the work after 0c0980b/select_and_check_the_files_of_the_commit.py`) with its printed outputs. Which kinds of files are committed and which stay out is in `File index.md`, section "What is in git", the addition of 2026-12-02.
- **Made for the student's requests of 08:47, 09:15 and 09:44 on 2026-12-02 (decision record, entries 500 to 503):** `Ad hoc/2026-12-02 Pipeline recheck, reproducibility and the data extracted/` holds the note on the pipeline recheck with its number check, the programs that test a throwaway clone, sort the programs by use, trace the raw files, count the measures and the data missing, measure what may skew an analysis, count the companies with all their measures and assess the fitness of the data for the models, and every printed output. The clones lay in the AI's scratch folder, outside the repository; both were deleted on 2026-12-02, at 11:39 and 12:07, at the student's order of 11:34 (decision record, entries 510 and 512).
- **Made for the student's order of 10:37 on 2026-12-02 (added 11:06; decision record, entries 509 and 511):** `General tools/run_pipeline.py`, the data collection pipeline in one program, with its tests `General tools/test_run_pipeline.py`; how it is used is in `Data collection pipeline.md`, section 19. Each run of it that runs a step or a check makes a new folder under Processed data/Pipeline runs, named with its date, time and command, for the printed output of each program and a report of the run; a step run with `--set-aside` moves the outputs it would replace into a folder beside theirs whose name says when and before which step. `Ad hoc/2026-12-02 Central pipeline program, tests in clones/` holds its tests in throwaway clones, the checks made before the clones were deleted, and every printed output; the clones were deleted after the tests (entry 512).
- **Made for the student's question of 12:18 on 2026-12-02 (added 12:37; decision record, entries 513 and 514):** `Ad hoc/2026-12-02 Set-aside folders that no program names/` holds the note on what relies on the 58 folders set aside under `Processed data/` that no program names, the program that searched the code, saved outputs and documents for them, the program that ran the checks of notes, and every printed output. At the student's order of 12:38 (entry 515) the 53 folders on which nothing relied were moved into the user's trash; the same folder holds the table of their 381 files with bytes and SHA-256 written before the move, the check of the move, and the 50 rows taken out of `File index.md`, kept word for word. The 5 folders of groups G1 to G3 stay in `Processed data/`.
- **Made for the student's message of 12:49 on 2026-12-02 (added 13:05; decision record, entries 517 and 518):** `Ad hoc/2026-12-02 Data assessment, zeros, complete months, non-material changes/` holds the note on the data collected so far, on empty entries and true zeros, on the companies with at least one month in which every applicable measure can be calculated, and on non-material changes, with its three counting programs, its number check and every printed output. Nothing in the pipeline or the tables was changed.
