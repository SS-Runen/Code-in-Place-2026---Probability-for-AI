# Data collection pipeline: which step is done by a program and which by an agent

Variant "Evaluation of AI-designed Investment Models". Written by the AI (Claude Fable 5.2) on 2026-11-27 under the student's permission of 14:38 (decision record, entry 385): "I permit you to redesign the pipeline and edit any relevant helper files and memories so that rote tasks are designated to a script instead." and "when I ask an agent to collect data, rote tasks that do not require creativity are handled by code and script files in a way that reduces the need for an agent to consume tokens."

**Read this before any collection job.** It says, for each stage, who does it, with which command, and what its state is. The student decides what is collected; this file only says how.

## 1. The rule

1. **A program does every rote step:** choosing the next company, fetching, counting, searching text, checking the form of an answer, moving files, starting agents one after another, keeping the log of a run. The student's words: entries 8, 235, 261, 380 and 385 of the decision record.
2. **An agent reads a document only where programs could not settle a value,** and where a second, independent read is wanted. At present that is stage 9 below, and the second reader of stage 11.
3. **No session starts reading agents by hand, one company after another.** The loop is the program of stage 9. A session that is asked to collect data runs that program and looks at its log.
4. **The main session keeps what needs judgement:** the design of methods, statistics, code, and the records. It may also do a job itself when it is the best choice for it (the student's clarification in entry 385).
5. **Only what is in coverage is collected:** the companies of tiers A, B and C that were processed by 15:59 on 2026-11-27 and have a profit figure: 16,171 companies in 64 home economies since 2026-11-30 (the student's decisions of entries 394 and 413; `Collection coverage.md`, section 3). From 2026-11-27 to that day it was 16,103 companies in 40 economies; the decision of entry 413 lets the IMF's yearly debt series stand in for the BIS's quarterly one in tiers B and C. The programs read the coverage table, column covered, and pass everything else over.
7. **A stand-in keeps its own column** (the student's rule of 2026-11-30, decision record, entry 415). Where a series of one source stands in for a series of another, as the IMF's yearly debt series do for the BIS's quarterly ones, the two are never written into one column, and a yearly series shares no column with a quarterly one. What one value covers must be readable from the table: the long table of economy measures has the columns source and frequency; `General tools/build_measure_tables.py columns` writes the list of columns and the debt measures in columns, one table for each frequency; `Checks/check_measure_tables.py`, check K12, guards it. An empty cell stays empty.
6. **Standing limits that the programs keep:** one fetching job at a time through the download gate; no overwrite and no delete without a flag; agents download nothing; one reading agent at a time; a cost limit and a company limit on every run that starts agents.

## 2. The stages

"State" says what exists on 2026-11-27. A path that begins with `Ad hoc/` is a one-off program that is run from its own folder.

| # | Stage | Done by | Program | State |
|---|---|---|---|---|
| 1 | List of companies; key from stock symbols to companies | program | `General tools/build_company_list.py` | built, run |
| 2 | Master split (which company is on the training side and which on the test side); reading a side | program | `General tools/split_tool.py`, `General tools/data_loader.py` | built, run |
| 3 | Home economy of each company; lists of areas of the economy data sets; tier of each economy; coverage | program | `Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/scope_of_collection.py` (command companies); `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/economy_sources.py` (commands fetch and presence); then `General tools/collection_coverage.py build` | built, run; the first two are one-offs and would have to move into `General tools/` if they are needed often. Since 16:03 on 2026-11-27 the coverage tool also reads the files of the report-text run and applies the rule of entry 394; it refuses a build that would change the set of covered companies unless the option `--covered-set-may-change` is given |
| 4 | Profit by fiscal year from tagged facts | program | `General tools/find_company_profit.py` | built, run for all companies |
| 5 | Which company has which other item in tagged facts (assets, equity, cash from operations, shares, capital expenditure, revenue) | program | `General tools/find_essential_items.py`, `General tools/sort_companies_by_essential_items.py`, `General tools/find_revenue.py`, `General tools/find_physical_assets_and_capex.py` | built, run |
| 6 | **Values of the other items by fiscal year** | program | `General tools/find_item_values.py` (tests: `General tools/test_find_item_values.py`) | **built and run on 2026-11-27 (entry 401)** for the 16,103 covered companies: 15,179 have values, 924 have no file of tagged facts (their values are in the report text). **Run again on 2026-11-30 (entry 414) for the 16,171 companies of the wider coverage:** 15,244 have values, 927 have no file of tagged facts, 1,891,314 rows. Output: `Processed data/Company item values/`. No open ruling is decided: the candidates stand side by side as items |
| 7 | Report-text path, for companies without tagged facts: fetch one annual report, write its text | program | `Ad hoc/2026-11-26 Search methods/fetch_remaining_and_write_texts.py` | built, run (2,013 texts) |
| 8 | Read values out of the text by two program readers; accept where they agree; settle by an accounting identity; write the request and the search hits for what stays open | program | `General tools/read_values_from_report_text.py`, `Ad hoc/2026-11-26 Search methods/independent_reader.py`, `Ad hoc/2026-11-26 Search methods/settle_by_identity.py`, `Ad hoc/2026-11-26 Search methods/write_spot_check_requests_two_readers.py`, `Ad hoc/2026-11-26 Search methods/write_search_hits.py` | built, run |
| 9 | **Read what the programs left open** | **an agent** for the reading (Sonnet at effort high; guide, section 2.2, row A); **a program** for everything around it | `Ad hoc/2026-11-26 Search methods/run_agent_reads.py`, which calls the form check of `Ad hoc/2026-11-26 Search methods/check_spot_check_answers.py` | program built and tested on 2026-11-27, **not run**; 1,013 of 1,823 requests were answered before, by agents that a main session started by hand; the run is paused at the student's order (entry 363). Since the decision of entry 394 no request without an answer is of a covered company: the program finds nothing to read, and no agent read is needed |
| 10 | Join the answers into one table | program | `Ad hoc/2026-11-26 Search methods/merge_spot_checks.py` | built, never run; two points are open first (revenue answers of banks; the sign of capital expenditure). 924 covered companies have their profit figure only in these answers and in the table of accepted values, so the join is still needed for them **Added 2026-11-27 (entry 401):** the join is now done inside `General tools/build_measure_tables.py` (command companies), which reads the text run as this program reads it; this program itself was not run. The two open points are not decided there: a revenue answer listed under entry 344 has no value, and capital expenditure stands as read. |
| 11 | Check of correctness on a sample: draw the sample; second read; compare | program for the draw and the comparison; **an agent** for the second read | `Ad hoc/2026-11-27 Extraction check preparation and jurisdiction scan/allocation_and_draw.py` | draw program built, nothing drawn; the choices are the student's |
| 12 | **Economy series (values)** for the economies in coverage | program, through the download gate | `General tools/fetch_economy_series.py` (commands list and fetch; what to fetch is a list in the program); readers: `General tools/economy_files.py` | built on 2026-11-27 (entry 387); first six fetches done: the IMF's quarterly accounts for China, Malaysia and the Russian Federation; the OECD's household dashboard (real disposable income per person); the IMF's real GDP and real household consumption by the quarter as DBnomics holds them. Also on disk: BIS debt, World Bank yearly series, the U.S. monthly accounts, the Philippine yearly accounts. Not fetched yet: prices, policy rates and exchange rates by the month, publication-date editions, national sources. Added 2026-11-27: the list of editions of the OECD's data set of publication-date editions is on disk (192 monthly editions for 2010 to 2025 with 23,597 series of output, household consumption and prices: 472 files of 50 series, about 1.3 hours at the pace of the first fetches; `Ad hoc/2026-11-27 Target list (processed companies in tiers A to C)/note (written by the AI, 2026-11-27).md`, section 5) **Added 2026-11-27 (entry 401):** the whole list has been fetched (401 fetches accepted in the run of 16:43, 0 failed). The list now also holds the monthly consumer prices, policy rates and exchange rates of the BIS, the BEA's quarterly file, the two earnings series of the BLS, Eurostat's household income, China's income per person, the OECD's wages, quarterly GDP and consumption per person, and the OECD's publication-date editions of 2010 to 2025. **Added 2026-11-30 (entries 411 and 412):** six files from the IMF's own interface (data sets of data.imf.org; source S079), all areas in one file each: government debt of the World Economic Outlook, the Global Debt Database, the quarterly accounts (two files), labor statistics and consumer prices; the list says 31 files on disk and none missing. |
| 13 | **Share prices by the month** | program, through the download gate | `General tools/price_collection.py` (commands weights, queue, plan, fetch, collect) | **built and tested on 2026-11-27 (entry 396); the fetch was not run.** The tool orders the covered companies so that an early stop loses as little as possible, and keeps the fetching inside the limits (section 5). The free plan gives 500 different symbols a month, 50 requests an hour and 1,000 a day (the provider's page, read again on 2026-11-27; its paid plan for one person: 110,650 symbols a month for 30 U.S. dollars). For the covered companies processed so far that have a profit figure and a symbol, 10,369 symbols are in the provider's list: 21 months of the free plan (`Ad hoc/2026-11-27 Target list (processed companies in tiers A to C)/note (written by the AI, 2026-11-27).md`, section 5) **Added 2026-11-27 (entries 398 to 401):** fetching has begun. The command collect is a paced loop over Tiingo and Alpha Vantage inside their limits (Alpha Vantage's key goes into the address by the student's permission of entry 399); a lock of the download gate lets only one fetch run at a time. Both providers answer a symbol that was later given to another company with the later holder's prices; the price table of stage 14 gives such a file no row. Open fault: the guard for Alpha Vantage tests the listing of the company, not of the symbol. **Added 2026-11-30 at 14:18 (entries 404, 431 to 435):** that fault was repaired on 2026-11-27 (entry 404). The student decided on 2026-11-30 that the price fetch ends with one run of eight hours on 2026-12-01. Until 12:39 on 2026-11-30 the loop fetched by this tool's own queue (400 requests); since 13:40 it fetches by the queue of the keyed draw of `General tools/price_draw.py`, which `collect --queue-file` reads (sections 5 and 6). |
| 14 | **Tables of measures** (company measures, economy measures, price outcomes) | program | `General tools/build_measure_tables.py` (commands companies, prices, economies; tests: `General tools/test_build_measure_tables.py`; check: `Checks/check_measure_tables.py`) | **built and run on 2026-11-27 (entry 401)**; tables in `Processed data/Tables of measures/`. The price table holds the price files that were on disk when it was built: after more prices have come, move the price tables into a folder whose name says that they are superseded and run the command prices again. Not built: P03 to P05 (the share count is not ruled); the IMF's columns of E01 and E02 (no file on disk) Since 2026-12-02 (decision record, entries 564 and 565) a zero that a report prints as a dash is taken only where a sum of its balance sheet confirms it; section 24 |
| 15 | Records | program for the entry and the copies of the student's words; the main session for the text | `General tools/add_log_entry.py`, `General tools/extract_log_evidence.py`, `General tools/check_helper_files.py` | built |
| 16 | **Forms of the measures adjusted for non-material changes** (added 2026-12-02; decision record, entries 533 and 534) | program | `General tools/comparatives_from_reports.py`, `General tools/resolve_non_material_changes.py` (commands companies, economies, settings), `General tools/price_indexes.py`; tests: `General tools/test_comparatives_from_reports.py`, `General tools/test_resolve_non_material_changes.py`; check: `Checks/check_non_material_changes.py` | **built and run on 2026-12-02 (section 20)**; tables in `Processed data/Non-material changes/`; the tables of stage 14 are unchanged |
| 17 | **The home economy of each row of the company table** (added 2026-12-02; decision record, entries 559 and 562) | program | `General tools/home_economy_by_row.py` | built and run on 2026-12-02; the table is `Processed data/Home economy of each row/home economy of each row.tsv`; section 22 |
| 18 | **The fiscal year that each company-month reads (the table of keys)** (added 2026-12-02; decision record, entries 563 and 565) | program | `General tools/keys_for_models.py`, with the settings of `Presentation settings.tsv` | built and run on 2026-12-02; the table is `Processed data/Keys for models/fiscal year that each company-month reads.tsv`; section 23 |

**State on 2026-11-30 after the coverage was widened (decision record, entries 413 and 414).** Stage 3: the coverage table was built anew at 10:01 with the wider tier rule (16,171 companies in 64 home economies). Stages 6 and 14 were run again for it: the company table by fiscal year has 15,244 companies and 130,959 rows, the table from report text 927 companies and 1,031 rows, the economy table 188,466 rows for 64 economies. Stage 13: the queue was ordered anew at 10:02 (8,319 companies to fetch with 10,075 symbols). The outputs of before are kept in folders whose names say superseded.

## 3. Stage 9 in detail: agent reads without a main session

**Before 2026-11-27** a main session did the loop by hand. Measured from the transcripts (774 reads; `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/report (written by the AI, 2026-11-27).md`, section 6):

- an agent read cost 0.1592 U.S. dollars at list prices on average, and the main session that started it 0.1574, so 49.7 percent of the whole was the loop;
- an agent gave 5.94 answers on average; each answer after the first read 69,369 tokens from the cache again in the median agent, and 60,230 in the agent with the least. Most of that is context that an agent started from the app carries (tools, skills, memory).

**Now** the program does the loop:

```
python -I -B "Ad hoc/2026-11-26 Search methods/run_agent_reads.py" --max-companies 20
python -I -B "Ad hoc/2026-11-26 Search methods/run_agent_reads.py" --max-companies 20 --max-cost-usd 3 --run
```

- The first line is a dry run: it prints which companies would be read and the command, and starts nothing.
- The second starts one agent after another with the command-line tool in an empty working folder, with the tools Read and Write only, no MCP servers and no skills. Two one-word test calls on 2026-11-27 showed 5,254 tokens of fixed context in that setting (3,348 written, 1,906 read) against 12,863 when started inside the repository with default settings.
- What the agent is told is unchanged: the prompt is, word for word, the one of lines 879 to 1,013 of the fixed order (checked by program), and the task and instruction files are the same.
- After each agent the program compares every file of the method folder before and after (only the new answer may have changed), checks the form of the answer, moves a faulty answer aside and starts one new agent, and writes a line to the file log.tsv in a folder named "runs by the program" beside the answers of the run (made at the first run), with the tool's own figures of cost and tokens. So each answer is tied to the call that made it.
- It stops at the company limit, at the cost limit, at a file named STOP in the data folder, after three companies in a row without an answer, or when the tool reports a usage limit.
- Tests: `Ad hoc/2026-11-26 Search methods/test_run_agent_reads.py` (15 tests with a stand-in for the tool; no agent is started).

**What is saved, and what is not known.** The main session's half falls away. What an agent read itself costs with the lean start is **not measured**: no read was run, because the run is paused. The log of a first run of a few companies would show it. Fewer tokens per read are to be expected; in dollars the saving on the agent may be smaller, because the command-line tool wrote to the cache at the one-hour price in the two test calls (4 instead of 2.50 U.S. dollars per million tokens for Sonnet).

**In coverage and without an answer:** none since 16:03 on 2026-11-27 (decision record, entry 394). Before that it was 715 requests; all 810 requests without an answer are now of companies outside coverage, and a dry run of the program prints "in coverage 0".

## 4. What a session does when the student asks it to collect data

1. Read this file, `Work in progress.md` (the newest sections) and `Collection coverage.md`.
2. Find the stage in the table of section 2. If its program is built, run it; do not do its work by hand.
3. If the stage has no program, say so and write the program first (with tests), unless the job is a single small lookup.
4. For agent reads: a dry run first; then `--run` with a company limit and a cost limit; read the log, not the answers one by one.
5. Write a log entry with what was run, its limits, and the figures of the log.
6. Start no reading agent by hand. Hand a job to a helper agent on a cheaper model only if it is reading or research that no program can do, with the model and effort of the guide's section 2.2 and one output file.
7. **Added 2026-11-30 (decision record, entries 452 and 455):** before a stage that sends requests, read the section of `API rules of the data sources.md` on the service it asks: the key and how it is passed, the limits the service states and those the program keeps, what an answer looks like and which answers are no data. The file exists so that no session has to look the providers' pages up again; its section 13 says on which day each page was read.

## 5. Targeting under limits: whose prices are fetched first (added 2026-11-27 at 16:21; decision record, entries 396 and 397)

The student's order: “Based on the limits, implement a separate set of mechanisms in to ensure that the companies targeted for data collection are as diverse as possible and that the information or feature data collected has as much of a measurable effect as possible on profitability and price of publicly traded stock. Make efficient, proportionate, and targeted good use of the AI tokens and the information gathering rate limits.”

The tool is `General tools/price_collection.py`. It does not change who is covered (`Collection coverage.md`); it decides the order and the pace. Its choices (the features, the outcomes, the function F) are the AI's and are not ruled by the student.

**The four mechanisms.**

1. **Weights (command weights).** For each company feature (home economy, industry division, size, kind, listing) the tool measures, on the training side only, which part of the differences in profitability between companies lies between the levels of the feature. Two outcomes of a company are used: the share of its fiscal years with a profit above zero, and the share of its pairs of fiscal years in which profit rose. Once month-end prices are on disk for 200 or more training companies, a third outcome joins by itself: the share of calendar years in which the adjusted price rose. So the weights follow what the data show about profitability now, and about price as soon as prices exist.
2. **Queue (command queue).** With w the weight of a feature and N the effective number of companies of one of its levels in a set, F = sum of w · N / (N + h), h = (1 − w) / w. F grows with every company, and less the more its levels are already filled. The queue takes next the company with the largest gain of F per symbol to fetch. Every stretch of the queue from its start is then a best set for its number of symbols, so a limit that stops the fetch early costs as little as possible. A company with more fiscal years counts for more, but years of one company are alike, so 16 years count as about 1.7 companies.
3. **Allowance (command plan).** From the tool's own log and the price files on disk the tool counts what the provider's limits still allow: different symbols this calendar month, requests this hour, requests today.
4. **Fetch (command fetch).** A dry run unless `--run` is given. It takes the next symbols of the queue, one call of the download gate each, never above the allowance; it logs every request, stops at a file named STOP or after three failures in a row, and never asks twice for a symbol that is on disk.

**For a session that is asked to fetch prices.** Run `plan`, then `fetch --max-requests N` as a dry run, then with `--run`. After a batch, run `queue --overwrite`: the companies with prices stand first, the weights are measured anew and the rest is ordered again. Read the log, not the files one by one. The tables are in `Processed data/Price collection/`; `Checks/check_price_queue.py` recounts the queue without loading the tool.

**Tokens and limits.** Fetching is a program and costs no AI tokens; an agent is not part of this loop. Tokens go into writing and checking programs, not into rote steps.

**What F does and does not say.** F is about differences between groups of companies (economies, industries, sizes, kinds, listings). For a relation between a company's own figures and its price every company counts alike, and more companies keep helping. F is one function chosen by the AI; another choice of features or outcomes gives another order.

**Alpha Vantage.** It is a second free source of monthly adjusted prices (25 requests a day). It takes its key only inside the address. The student permitted that for one trial (entry 64), so the tool plans with it and refuses to fetch from it until the student says so.

**Added 2026-11-27 at 18:26 (decision record, entries 399, 403 and 404). What changed in this section.**

- **Alpha Vantage is used.** The student permitted it at 16:27 (entry 399), so the sentence above describes the state before that. The tool fetches from it only what Tiingo cannot take this month, and only symbols whose own row of the key says "current" (the queue's column `symbols_to_fetch_that_are_current_in_the_key`). Before the repair of 18:16 the test was the company's listing, which let an ended symbol of a company with a current symbol through.
- **The paced loop (command collect).** `collect --hours H` runs batch after batch inside both providers' limits, measures the weights and orders the queue anew after every 100 new price files, and ends when nothing is left inside the month's limits, when the next batch would start after the hours given, or at a file named STOP in `Processed data/Price collection/`. It is a program and costs no AI tokens. It runs only while the computer and the session that started it stay on.
- **Whose prices a file holds.** Both providers answer a symbol with the prices of its newest holder only. A symbol counts for a company only where the dates fit the company's rows of the key for that symbol. Before a request, the tool compares the span of the symbol in the provider's list with the company's trading dates in the key; after a request, it compares the dates of the file in the same way. A company is "to fetch" while one of its symbols is missing; it has "prices on disk" when none is missing and one file fits.
- **The flag for missing prices.** `Processed data/Price collection/symbols without prices of their company.tsv` lists every pair of company and symbol that gives no prices of that company, with the reason (the provider's list holds the symbol only for other dates; the file holds other dates; the file holds no row of prices) and where the company stands (prices under another symbol; to fetch under another symbol; no prices of its own from the two providers).
- **An empty answer.** Tiingo answers a symbol that it lists but has no prices for with an empty file. Tiingo is not asked again; if the symbol is current in the key, it stays open for Alpha Vantage.
- **After a fetch.** Move the two price tables, their record and the printed output of the last prices run from `Processed data/Tables of measures/` into a folder beside it whose name says superseded; run `General tools/build_measure_tables.py prices`; then run `Checks/check_measure_tables.py` and `Checks/check_price_queue.py`.

**Added 2026-11-30 at 09:24 (decision record, entries 409 and 410). The loop goes on in December, and how it crosses the end of a month.**

- **The student's decision (entry 409):** the price loop goes on in December.
- **Which clock counts a month.** The tool does not know by which clock a provider counts its calendar month. It counts the month's symbols on three clocks (UTC, U.S. Eastern, U.S. Pacific) and lets the largest count bind. A loop that runs across the end of a month therefore waits until the new month has begun on all three; on this computer that is 16:00 on the first day of the month, and a minute more.
- **A note instead of prices.** An answer that the gate accepted is judged by its content at both providers. A note on a limit is logged with the outcome "limit", does not count as a price file, leaves the symbol wanted, and makes the loop leave that provider alone for six hours. Tiingo's empty answer (the two characters `[]`) still counts as its answer for the symbol.
- **The loop no longer ends when a month is used up.** It waits for the new month, as long as the hours given allow.
- **Starting it for a month:** `General tools/price_collection.py collect --hours 744` (31 days). It is a background task of the session and stops when the app or the computer is closed; a session that finds it stopped starts it again, after the steps of the point "After a fetch" above.

**Added 2026-11-30 at 10:55 (decision record, entry 423). A correction, the price outcome, and where the equations are.**

- **Correction of the AI's wording in point 2 of this section.** "Every stretch of the queue from its start is then a best set for its number of symbols" says more than is shown. The order is greedy: each step takes the largest gain of F per symbol. No proof is given that a stretch is the best possible set. For the simplest case (a function that never falls and whose gains fall as the set grows, with a limit on the number of items) a greedy set is known to reach at least about 63 percent of the best possible value (`SOURCES.md`, S080; the abstract was read, not the article). In the queue a company can cost more than one symbol and the weights are measured anew, so no bound is claimed for it.
- **The price outcome is about to join the weights.** At the queue build of 10:02 on 2026-11-30 the table `Processed data/Price collection/feature weights.tsv` held 179 training companies with the third outcome (the share of calendar years in which the adjusted price rose); it joins from 200. After the batch of 10:30 the command weights printed 208, with nothing written. At its next re-ordering the running loop measures the weights with the three outcomes: by that printed output the weight of the home economy rises from 0.0349 to 0.0869 and that of the industry division falls from 0.0945 to 0.0630. The 208 companies are those that the queue fetched first, so they are not a random part of the covered companies.
- **One difference between two programs.** The queue's second outcome (profit rose from one fiscal year to the next) does not test that the two years are in the same currency; the tier analysis of 2026-11-27 does.
- **Where the equations, the definitions, the file behind each term and the assumptions are:** `Ad hoc/2026-11-30 Models behind the information estimates/description (written by the AI, 2026-11-30).md`, section 4 (the queue) and section 3 (the information on a slope by tier).

**Added 2026-11-30 at 12:04 (decision record, entry 430). The price outcome has joined the weights; two properties of the order as built; options drafted.**

- **The price outcome joined the weights at the loop's re-ordering of 11:36** (239 training companies had it). The weights became 0.0764 for the home economy, 0.0630 for the industry division, 0.2337 for size, 0.1736 for kind and 0.0405 for listing; rho stayed 0.5642. The order changed little: of the 2,146 companies that the next 2,500 symbols hold under the weights of 10:02, 2,140 are also there under the new weights.
- **Within a group the order as built is a pick by years.** Companies with equal levels of the five features and an equal number of symbols to fetch are taken by their count of years, and by the keyed hash only among equal counts: the companies stand in the order of the hash in 589 of 868 such groups. Ended listings are 18.7 percent of the companies in the next 500 symbols and 31.8 percent of all companies to fetch.
- **The count of years is measured on profit, not on prices.** rho 0.5642 is the share between companies of the yearly 0 or 1 "profit above zero". For the yearly 0 or 1 "price rose" the price files on disk give 0.0596 (239 training-side companies), so a company's years of prices are less alike than the count assumes.
- **Options, drafted and not decided:** `Ad hoc/2026-11-30 Options for a coverage rule that weighs what a company adds/note (written by the AI, 2026-11-30).md`, section 5: the queue as built; every company counted once, which makes the order within a group a draw by the keyed hash; the same with fifths of three business measures as further features; a draw with chances set beforehand. The tool is unchanged, and the running loop keeps the order as built.

**Added 2026-11-30 at 13:47 (decision record, entries 431, 433, 434 and 435). The price fetch ends with one run on 2026-12-01; its order is a keyed draw.**

- **The student's order:** company data are collected only as far as one run of eight hours on 2026-12-01 reaches, started by the student at 16:00 through a session; the order of that run keeps as much variance over strata and measures as possible, with a random element; the seed text is that of the master split. The loop for the whole of December is not started.
- **What can still be fetched:** 143 symbols on 2026-11-30 (the rest of November's allowance at the first provider) and, from 16:00 on 2026-12-01 for eight hours, 400 at the first provider and 25 at the second: 568 symbols. `General tools/price_draw.py capacity` plays a run through with the limit functions of the price tool.
- **The order:** `General tools/price_draw.py build` gives every company still to fetch a chance in proportion to what it adds, per symbol, to the spread over six strata and the fifths of four measures, given the companies that have prices; a company stands at its keyed fraction divided by its chance. The order was written at 13:40 on 2026-11-30 to `Processed data/Price collection/price queue of the keyed draw.tsv`. It is fixed: it is not built anew before the run of 2026-12-01, because the symbols of both days are one draw.
- **How the loop uses it:** `General tools/price_collection.py collect --queue-file` reads that queue and leaves this tool's own weights and queue as they are. With `--second-provider-takes-next` the second provider takes the next current symbols of the queue, and both providers together fetch one unbroken stretch from the start.
- **The pause:** the loop that ran on the price queue as built was ended at 13:24 on 2026-11-30 with the stop file, without a loss (entry 434); a loop on the queue of the draw began at 13:40 for the 143 symbols of that day.
- **The run of 2026-12-01 and what follows it:** the steps are in `Work in progress.md` (section of 13:47 on 2026-11-30) and in `Ad hoc/2026-11-30 Keyed draw for the last price fetch/note (written by the AI, 2026-11-30).md`, section 6. After the run the price tool's own queue is built anew, so that `Checks/check_price_queue.py` describes the files on disk, and the price tables are built anew.
- **The price queue as built stays as a description** of the order that was used until 13:24 on 2026-11-30, when 382 companies had prices.

**Added 2026-11-30 at 15:54 (decision record, entry 443). A fault in whose prices a file holds; and a symbol that two companies are to fetch.**

- **The fault.** The point "Whose prices a file holds" above tests a file by its dates. That test lets a file through for two companies when a symbol passed from one company to another and the newer holder's file reaches back into the older holder's trading dates. In the price tables built at 15:50 on 2026-11-30, 15 of the 544 symbols with a file are listed for two companies; in 9 of them the older holder gets no rows, and in 6 (AMTD, DCM, ECHO, HCC, HIVE, HZN) both companies get rows from the one file. The six companies with an ended listing then carry 15, 192, 192, 4, 19 and 93 months that the AI reads as the newer holder's prices; this reading rests on the names and dates in the key and was not checked against another source of prices. 410 of the 559 pairs of company and symbol are not tested by date at all, because their row of the key has no trading date.
- **Not repaired.** A change of this rule, and whether these rows leave the price table, are the student's to say. A reused symbol whose newer holder is not a company of the project cannot be found by looking for two companies with one file.
- **A symbol that two companies are to fetch.** In the queue of the keyed draw 37 symbols are each to be fetched for two companies. The chances count such a symbol once for each company and the stretch counts it once; when it is fetched for one company, the tool counts the file for the other too. 3 companies had prices in this way when the loop of 2026-11-30 ended, and 2 more are expected with the run of 2026-12-01.

**Added 2026-11-30 at 16:44 (decision record, entries 444 and 445). The fault worked out; a rule proposed and not yet chosen.**

- **How the first provider answers.** Its list of symbols has one row for every security that ever used a symbol. All 498 price files of that provider that hold prices fit the row with the latest last date, by their first and their last date. So whose prices a file holds can be read from the list.
- **What is wrong in the price table of 15:50:** 9 pairs of company and symbol, in 9 companies, hold 589 of the 64,632 months from a file that is not the company's own (the six of the addition above, and three whose newer holder is no company of the project: a fund and two stocks that the files on disk do not name).
- **The rule that the AI proposes (R1):** for a row of the key with trading dates, a file counts only if the row that the provider answers with is the row with those two trading dates; at the second provider, which gives no list, the file must lie within the trading dates; a current symbol counts as now. Other options: leave the rule (R0), or let no ended stock count (R2, which removes 123 companies).
- **The fetch:** 6 of the 425 symbols left for the run of 2026-12-01 are not the asked company's own, and 5 of them bring a file that counts for nobody. The AI proposes to leave the queue of the keyed draw and that run as they are.
- **Nothing is changed.** The numbers, the nine pairs, what the files cannot show and the options are in `Ad hoc/2026-11-30 Whose prices a price file holds/note (written by the AI, 2026-11-30).md`. The choice is the student's.

**Added 2026-11-30 at 17:44 (decision record, entries 446 and 447). The student's rule: only a company's own row counts. It is in force in the price table.**

- **The rule (entry 446).** For a pair of company and symbol whose rows of the key all have trading dates, a price file gives rows only if it is the company's own. At the first provider that means: the row of the provider's list of symbols with the latest last date, of any kind and currency, has the two trading dates of one of those rows (to 7 days). Where there is no such list (the second provider, or a symbol that the list does not hold) it means: the file's dates lie within the trading dates of one of those rows, with 31 days of slack at each end. A current symbol, whose row of the key has no trading date, is not checked, as before.
- **Where it is in force.** In `General tools/build_measure_tables.py`, command `prices` (function `own_file`), and, written a second time, in `Checks/check_measure_tables.py` (ids K13 and K14). The table of pairs has a new last column that states the verdict and its reason for every pair.
- **The price tables built at 17:41 on 2026-11-30:** 536 pairs with rows, 64,043 months, 507 covered companies. Against the tables of 15:50, the months of exactly nine pairs went to zero, 589 months in all; nothing else changed.
- **Where it is not in force.** `General tools/price_collection.py` still asks whether dates share a day, when it decides which companies it counts as served and as having prices on disk. It therefore counts 516 companies with prices on disk, 9 more than the price table has. The queue of the keyed draw and the run of 2026-12-01 are as they were; 5 of that run's 425 requests will bring a file that gives no rows to anyone.
- **The steps "After a fetch" above are unchanged.** Run after the run of 2026-12-01, they build the price tables with this rule.
- **Still not verified:** whether a current symbol of the SEC's list is the security that the provider answers with, and whether an ended stock was tied to the right company by its name (`Ad hoc/2026-11-30 Whose prices a price file holds/note (written by the AI, 2026-11-30).md`, section 5).

## 6. The price fetch from its start to its end: the steps to repeat it, the measures of what a company adds, and who decided what (added 2026-11-30 at 14:18; decision record, entries 436 and 437)

Written for a reader who wants to repeat the price fetch, or to judge what the student decided and what the AI chose. Every line names the entries of `AI use and decision record.md` it rests on; the student's words stand there in full, and `Log evidence/` holds them word for word.

### 6.1 The steps, in the order in which they were taken

All commands run from the variant folder with the interpreter `/home/joachim/Downloads/python_venv/.venv-3.14/bin/python -I -B` (standard library only). A request to a provider is made only by `General tools/download_gate.py`, which the price tool calls once for each symbol; the gate reads the keys from `Keys (never commit)/`, which is not in git. Tables go to `Processed data/Price collection/`, price files to `Data downloads/Tiingo/` and `Data downloads/Alpha Vantage/`; none of these is in git.

| Step | When | What was run | What it did |
|---|---|---|---|
| 1 | 2026-11-27, and again by the loop after every 100 new price files | `General tools/price_collection.py weights --overwrite` | measured, on the training side, how much of the variance of company outcomes lies between the levels of five company features; wrote `Processed data/Price collection/feature weights.tsv` |
| 2 | the same | `General tools/price_collection.py queue --overwrite` | ordered the covered companies that have a served symbol by the largest growth of F per symbol; wrote `Processed data/Price collection/price queue.tsv` and two tables beside it |
| 3 | 2026-11-27 from 16:29, and 2026-11-30 from 08:22 to 12:39 | `General tools/price_collection.py collect --hours H` | the paced loop inside both providers' limits: 400 requests by that queue (350 answered with prices by the first provider, 49 by the second, 1 answered by the second with "no such symbol"), each written to `Processed data/Price collection/fetch log.tsv` |
| 4 | 2026-11-30 13:24 | a file named STOP put into `Processed data/Price collection/` | ended the loop between two batches; no request was cut off (entry 434) |
| 5 | 2026-11-30 13:32 and 13:43 | `General tools/price_draw.py capacity --start "2026-12-01 16:00:00" --hours 8` | played the run through with the price tool's own limit functions: 400 requests at the first provider and 25 at the second; no request was made |
| 6 | 2026-11-30 13:40 | `General tools/price_draw.py build --symbols 568 --power 1 --write` | computed the chances and wrote `Processed data/Price collection/price queue of the keyed draw.tsv` |
| 7 | 2026-11-30 from 13:40 | `General tools/price_collection.py collect --hours 2.6 --providers Tiingo --queue-file "Processed data/Price collection/price queue of the keyed draw.tsv"` | fetches the 143 symbols that were left of November's allowance, by the order of the draw |
| 8 | 2026-12-01 16:00, started by a session that the student prompts | `General tools/price_collection.py collect --hours 8 --queue-file "Processed data/Price collection/price queue of the keyed draw.tsv" --second-provider-takes-next` | the last run: up to 400 symbols at the first provider and 25 at the second |
| 9 | after step 8 | `General tools/price_collection.py queue --overwrite`, then `General tools/build_measure_tables.py prices`, then `Checks/check_measure_tables.py` and `Checks/check_price_queue.py` | the price tool's own queue and the price tables built anew from the files on disk, and checked |

Added 2026-11-30 at 15:54 (entry 443): the loop of row 7 ended at 15:49 with all 143 requests answered, and the steps of row 9 were carried out once for that day, from 15:49 to 15:51; they are carried out again after row 8.

What a repetition gives. The same commands on another day meet other allowances and other answers of the providers, so they fetch another set of symbols. What can be repeated exactly is the order of the draw: with the same files on disk, `price_draw.py build` gives the same chances, and with the same seed text the same order. `Ad hoc/2026-11-30 Keyed draw for the last price fetch/check_note_numbers.py` does this on the computer that holds the data: it puts the state of 13:40 together again from the queue file and computes the chances and the order anew.

### 6.2 The estimates of what a company adds, in one list (brought into line with the full explanation in the afternoon of 2026-11-30; decision record, entry 441)

Five estimates were used between 2026-11-27 and 2026-11-30. All five are the AI's constructions; the student has not ruled on their form. This is the short list. The one full explanation, with every equation, the file behind each term, the assumptions and one meaning for each word, is `Ad hoc/2026-11-30 Models behind the information estimates/description (written by the AI, 2026-11-30).md`. Until that afternoon this section listed four of the five under the name "measures" and pointed to three documents for the equations.

Two words of this list: a feature is a property that sorts the companies into groups (home economy, industry division, size, kind, listing, and for the keyed draw the band of years); a level is one group of a feature, or one fifth of a business measure.

| Estimate | What it is | Outcome data it uses | Where it is computed | What it was used for | Section of the full explanation |
|---|---|---|---|---|---|
| 1. Information on a slope | I(S) = the sum, over the cells (home economy, year) of S, of w * (x - the mean of x in the economy)^2, with w = 1 / (T2 + V1 / n), n the pairs of fiscal years of the cell and x GDP growth. One more pair in a cell adds (x - mean)^2 * V1 / (T2 * n + V1)^2 | training side only: whether profit rose from one fiscal year to the next | `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/ablation_by_tier.py` | the question which tiers of home economies to keep (2026-11-27) and the comparisons of 2026-11-30; never an order of the fetch | 3 |
| 2. F of the price queue | F(S) = the sum, over five company features d and their levels l, of w_d * N_l / (N_l + h_d), with h_d = (1 - w_d) / w_d. N_l counts the companies of level l in S, each as m / (1 + (m - 1) * rho) for its m fiscal years with profit beside a listed price. w_d is the share of the variance of company outcomes that lies between the levels of d. A company adds the growth of F; the queue takes the largest growth per symbol | training side only: two outcomes from profit (the share of fiscal years with a profit above zero, the share of year pairs in which profit rose) and, from 11:36 on 2026-11-30, a third from the price files on disk | `General tools/price_collection.py` | the order of the fetch from 2026-11-27 to 12:39 on 2026-11-30 | 4 |
| 3. Volume for a price outcome | the sum over the companies of m / (1 + (m - 1) * rho), with rho the share of the variance of the yearly 0 or 1 "price rose" that lies between companies. A company adds its own term, whatever the set | training side only: the yearly price changes of the companies with prices on disk | `Ad hoc/2026-11-30 Options for a coverage rule that weighs what a company adds/options_for_coverage.py` and `Ad hoc/2026-11-30 Keyed draw for the last price fetch/compare_orders.py` | comparisons of orders only | 6.1 |
| 4. Spread of a business measure | the sum over the companies of (r - the mean of r)^2, with r the company's percentile rank on the measure among the served companies of the training side; reported divided by the number of companies. It is what the precision of a straight line between the measure and an outcome grows with | none | the same two programs | comparisons of orders only | 6.2 |
| 5. Information in bits, loss, leverage and chance of the keyed draw | With x the row of a company (1 for the constant and for each of its ten levels: one of each of six features and of each of four business measures) and M(S) = L + the sum of x x' over S: information(S) = (log2 det M(S) - log2 det L) / 2; loss(S) = the mean over all served companies of x' M(S)^-1 x; leverage h = x' M^-1 x; a company adds log2(1 + h) / 2 bits; chance p = min(1, s * (h / c)^power) with c the symbols still to fetch; place = keyed fraction / p | none | `General tools/price_draw.py` | the order of the fetch from 13:40 on 2026-11-30 | 7 |

None of the five was tested by fitting a model that predicts prices, and they do not agree on which order of the fetch holds most (the full explanation, section 7.5). The notes in which estimates 3 to 5 were first written keep their text and point to the full explanation: `Ad hoc/2026-11-30 Options for a coverage rule that weighs what a company adds/note (written by the AI, 2026-11-30).md`, `Ad hoc/2026-11-30 Keyed draw for the last price fetch/note (written by the AI, 2026-11-30).md` and `Ad hoc/2026-11-30 Keyed draw for the last price fetch/answer on how the spread was measured (written by the AI, 2026-11-30).md`.

### 6.3 Who decided what in the price fetch

| What | The student | The AI | Entries |
|---|---|---|---|
| Which companies are covered at all | decided that tier C stays in coverage (387), that the list is limited to the companies processed by then that have a profit figure (394), and that the IMF's yearly debt series may stand in for the BIS's quarterly one (413) | proposed the tiers, wrote the rule into `General tools/collection_coverage.py` and built the table | 387, 388, 394, 395, 413, 414 |
| Prices are fetched inside the free limits, in an order that keeps the fetched companies diverse and informative | asked for it and ordered it | designed the five features, the weights, F, the greedy order and the pacing, and named them as its own choices | 396 to 401 |
| Two faults of the queue | ordered the repair, and then the start of the collection | found the faults, repaired them and started the loop | 403, 404 |
| The loop goes on in December | decided it | found that the tool would have counted the month by the wrong clock, and repaired that | 409, 410 |
| What the "small models" of the AI were | asked for a check of a recollection and for a description | found that no model had predicted a price, and described the two models with their equations | 423 to 426 |
| The criteria of selection, and options for a rule that weighs what a company adds | asked for both | stated that coverage is decided by what data exist; drafted the options A0 to A3 and P0 to P3 and recommended A1 and P1 | 427 to 430 |
| The choice among those options | chose none of them; gave the order of entry 431 instead | none | 431 |
| The fetch ends with one run of eight hours; its order is to keep variance over strata and measures, with a random element | ordered it | worked out that 568 symbols can still be fetched; designed the keyed draw | 431, 432, 435 |
| The start at 16:00 by a session; the pause if it is safe; the seed text of the master split; no check of the presumption | decided all four | checked that the pause is safe and made it; used that seed text; made no test on outcomes and said what the numbers of the model show | 433, 434, 435 |
| The presumption that randomization and maximization of variance reduce the loss in accuracy | stated it; it is not tested on outcomes | none | 431, 433, 435 |
| Inside the draw: six features, four business measures, a ridge of 8, the power 1 | has not ruled | chose them | 435 |
| These texts and the commit of 2026-11-30 | ordered them | wrote and committed | 436, 437 |
| What a "level" is, and one full explanation of how the AI estimated what a company adds | asked the question; ordered the update and that the explanations be brought together | found that its texts used the word in four senses and "strata" for features; made the description the one full explanation of five estimates; reworded the head of the draw's tool without changing its code | 441, 442 |

Which companies have prices at the end follows from both: the student set the limits (the free plans, one last run, its hour) and the aims; the AI's formulas turned them into an order. When the order of the draw was built, 382 companies had prices, all fetched by the queue as built; the stretch of the draw that can still be fetched holds 522 more.

### 6.4 What a reader can check

- **With the repository alone:** the tests of the two tools on made-up inputs (`General tools/test_price_collection.py`, 41 tests; `General tools/test_price_draw.py`, 19 tests), and `Ad hoc/2026-11-30 Keyed draw for the last price fetch/verify_draw_from_files_in_git.py` (7 checks on a copy of the queue of the draw, the list of the 382 companies given, a copy of the fetch log and the split register: every keyed fraction comes from the seed text of the master split, every place is the keyed fraction divided by the chance, the companies stand in the order of their places, and the requests since 13:40 on 2026-11-30 are the first symbols of that order).
- **With the downloaded and processed data on the computer:** `Ad hoc/2026-11-30 Keyed draw for the last price fetch/check_note_numbers.py` (40 checks; the chances and the order computed anew), `Checks/check_price_queue.py` and `Checks/check_measure_tables.py`, and `Ad hoc/2026-11-30 Models behind the information estimates/check_description_numbers.py` (152 checks on the full explanation of the five estimates; it computes the levels, the chances and the leverages anew).
- **Not checkable by anyone:** whether another order would have given better models. No model of prices has been fitted yet.

## 7. Checking the data against the raw files and the sources (added 2026-11-30 at 19:55; decision record, entries 451 and 454)

On the evening of 2026-11-30 no stage that fetches could do anything (both price providers' allowances were used up, and no economy file was missing). The stages that need no request were run again and the data were checked. The note is `Ad hoc/2026-11-30 Partial run and data quality check/note (written by the AI, 2026-11-30).md`; the programs are one-offs of that folder and change no pipeline file.

| What | Program | When to run it again |
|---|---|---|
| what is left to run (allowances, disk, memory, loops), without a request | `Ad hoc/2026-11-30 Partial run and data quality check/resources_left.py` | before a run |
| stages 6 and 14 built again into a new folder and compared with the tables in force | `Ad hoc/2026-11-30 Partial run and data quality check/partial_run.py --out-folder "Processed data/<a new folder>"` | after a change to a program of stage 6 or 14, to see that the tables in force are what the program now writes |
| every download hashed again | `General tools/download_gate.py verify` | at any time |
| columns out of line in every table and every price file; price changes and ratios computed again | `Ad hoc/2026-11-30 Partial run and data quality check/check_columns.py` | after the price tables are built anew, so after the run of 2026-12-01 |
| every item value, profit figure, economy value, key row and text value looked up in its raw file; a keyed sample traced one by one | `Ad hoc/2026-11-30 Partial run and data quality check/verify_against_raw_files.py` | after stage 6 or 14 is run on new files |
| the sample taken to the sources themselves, through the gate | `Ad hoc/2026-11-30 Partial run and data quality check/ask_the_sources_again.py --contact-file "Keys (never commit)/sec contact header.txt"` (with `--run` it sends its requests) | only at the student's word: it sends requests |

Result of 2026-11-30: the 13 tables built again have the same bytes as the tables in force; no row of 120 tables has another number of cells than its heading; every entry that could be looked up stands in its raw file; of 25 sampled entries taken to the sources, 23 got the same answer and 2 got none. What these checks cannot show is in the note's section 9.

## 8. Stage 6b: companies left out of the collection, and corrections of single values (added 2026-11-30 at 21:24; decision record, entries 459 and 460)

The student ordered on 2026-11-30 that companies whose reporting currency changes over their fiscal years leave the list of targets, because the pipeline converts no currency of a company's values, and that companies with a purchase obligation tagged in a unit that is no currency leave it as well; and that such companies cost no request and no token in future.

| # | Stage | Done by | Program | State |
|---|---|---|---|---|
| 6b | **Companies left out:** find them and keep the list | program | `General tools/find_companies_to_leave_out.py` (commands find and show; tests: `General tools/test_find_companies_to_leave_out.py`) | built and run on 2026-11-30: 159 companies in `Companies left out of the collection.tsv` (155 by rule R1, the profit in more than one currency over the fiscal years; 4 by rule R2, a purchase obligation in a unit that is no currency) |

- **Where it stands.** After stage 4 (rule R1 reads the profit table, which holds every company) and again after stage 6 (rule R2 reads the item table). `find` prints what the rules find; `find --write` adds the new companies to the list. Then `General tools/collection_coverage.py build --overwrite --covered-set-may-change`, and the stages after it for the companies that are left.
- **The list only grows.** After a company has left the coverage, stage 6 no longer reads it, so rule R2 could not find it again; the list is what keeps it out. Only the student takes a row out.
- **What reads the list:** the coverage tool, and through the coverage table every stage that spends requests or tokens (7, 9 and 13). The loop of stage 13 reads the queue file it is given and not the coverage: a queue written before a company was left out has to be written again without its rows (as done for the run of 2026-12-01; `Work in progress.md`, last section).
- **Counted, not removed:** companies that mix currencies in another way (another item changes currency; the values of one fiscal year are in more than one currency). `find --write` writes them to `Processed data/Companies left out/`. On 2026-11-30 they were 269.
- **Corrections of single values from report text.** `Corrections to values from report text.tsv` at the top of the variant holds the student's corrections (one row on 2026-11-30). `General tools/build_measure_tables.py companies` applies them at every run and writes the correction into the column note; the files of the text run are not changed. A correction applies only while the run holds the number that the correction says was read.
- **The note** with the counts and with two questions of the student on years and filings: `Ad hoc/2026-11-30 Companies left out, and two questions on years and filings/note (written by the AI, 2026-11-30).md`.
- **The numbers of section 1, rule 5, and of section 2 above are those of their day.** Since this evening the coverage is 16,012 companies in 64 home economies; the item table has 15,085 companies and 1,870,450 rows; the company table by fiscal year 129,341 rows; the price table 61,017 months of 485 companies.

## 9. One annual report for each fiscal year; profits listed by the period in which they were accrued; companies taken out of the master split (added 2026-11-30 at 22:47; decision record, entries 461 and 462)

The student's orders of 21:42 on 2026-11-30, in the student's words: "Modify the pipeline so it aligns assets and equity by the date those asset and equity values were valid and truthful. Correct the rows with errors if they can be corrected based on available data. Otherwise, remove those rows." "List profits under the year they were accrued." For companies with fiscal year ends less than 350 days apart: "keep the filings as the source of truth and apply the same rule of listing profits or other financial information under the date at which they were accrued or valid according to the filing contents." The companies left out "and their associated training or test data rows are to be removed". How the AI read each order is in entry 461; what was done, with its numbers, is in `Ad hoc/2026-11-30 One annual report for each fiscal year, and years of accrual/note (written by the AI, 2026-11-30).md`.

### 9.1 What a row of the tables is now

- **A fiscal year is a period that an annual report states,** with a first day and a last day. Stage 4 (`General tools/find_company_profit.py`) writes both (`period_start`, `fiscal_year_end`), the calendar year in which most days of the period lie (`year_of_accrual`, with `days_in_the_year_of_accrual`), the number of the report the profit was read from (`report`), the fiscal year that the period follows (`fiscal_year_before`: the listed period that ends at most seven days from the day before this one begins, with the days between the two), and how many days the period shares with another listed period of the company (`days_shared_with_another_period`).
- **No period is merged or dropped.** Two fiscal year ends of one company that lie less than 350 days apart both stay, each under its own dates: one fiscal year that two filings date differently, or the periods of a company whose history was told anew after a merger or a change of its fiscal year. A reader who wants one profit for each year, or the change from one year to the next, uses `fiscal_year_before` and `days_shared_with_another_period`; never the calendar year of the fiscal year end.
- **Which report is read.** For each fiscal year end the annual reports that state a profit figure are taken in the order in which they were filed, and the profit is read from the first in which a method of the cascade gives a value: the report first, the method second. Stage 6 (`General tools/find_item_values.py`) then reads every item of that fiscal year end from the same report. So total assets and equity of a row are the two sides of one balance sheet, and the row has one date on which it became public (`date_filed`).
- **One currency for each row:** the currency of its profit. A value that the report states only in another unit is written to `Processed data/Company item values/values in another unit than the row's currency.tsv`, not to the table of item values, because the pipeline converts no currency.
- **Rows that cannot be true.** Total assets below zero, equity above total assets, or physical assets (a net tag) above total assets, by more than half a unit of the currency: stage 6 reads the whole row from a later annual report that holds the items without such a contradiction, or, if there is none, gives the fiscal year end no row. Both cases are listed in `Processed data/Company item values/fiscal years corrected or left out.tsv` with the values. Stage 14 gives a fiscal year end that was left out no row either, with or without a profit. **Since 2026-12-01 an equity above total assets is first corrected from the balance sheet of the same report; see section 10.1.**
- **An item that the row's report does not hold has no value.** The option `--fallback "agreeing reports"` of stage 6 would read it from another annual report that states the same main values; it is NOT in force (the student has not ruled on it). **Changed on 2026-12-01: the student ruled on it, and such an item is now read from another filing; see section 10.1.**
- **Stage 14** (`General tools/build_measure_tables.py companies`): the company table by fiscal year carries the columns of the period, `report` and `date_filed`. C13 to C16, the B measures and I01 are built only from two values of one report in one currency. The table from report text names its year `year_as_named_in_the_text_run` and has `period_start_by_the_months` and `year_of_accrual`, filled where the flows of the row have one period end and one number of months.
- **Stage 13** (`General tools/price_collection.py`): the function `profit_outcomes` counts each fiscal year under its year of accrual and pairs a fiscal year only with its fiscal year before, in one currency. The loop passes over every queue row of a company of the list of companies left out (`rows_to_fetch`).

### 9.2 Companies left out: three rules, and five places that keep a listed company out

| Rule | What it finds | Ordered in |
|---|---|---|
| R1 | the profit by fiscal year stands in more than one currency over the fiscal years | entry 459 |
| R2 | a purchase obligation tagged in a unit that is no currency (read from the table of item values and from the table of values set aside) | entry 459 |
| R3 | the money values of the fiscal years (the profit or another item) stand in more than one currency in another way than R1 | entry 461 |

**Since 2026-12-01 there are six rules; see section 10.2.**

A company of `Companies left out of the collection.tsv` is passed over by: stage 1 (`General tools/build_company_list.py companies` writes no row for it); stage 2 (its unit is taken out of `Data splits/master/units.csv`, so no training copy or test copy of a table holds a row of it); stage 3 (the coverage: not covered); stage 4 (not read); stage 13 (the loop). The search costs no request and no token: its two tables come from the SEC's bulk file on disk, and it runs before the stages that send a request for each company or start an agent (7, 9 and 13).

### 9.3 The order in which the stages are run after a change

1. Stage 4, after its four tables were moved into a folder whose name says why they are superseded: `python -I -B "General tools/find_company_profit.py"`.
2. Stage 6, after its folder was moved in the same way: `python -I -B "General tools/find_item_values.py"`.
3. Stage 6b: `python -I -B "General tools/find_companies_to_leave_out.py" find`, and with `--write` if it finds a company that is not in the list.
4. If the list grew: a copy of `Processed data/Collection coverage/` under a name that says so, then `python -I -B "General tools/collection_coverage.py" build --overwrite --covered-set-may-change`; then steps 2 and 3 again, until the search adds nothing.
5. `python -I -B "General tools/find_companies_to_leave_out.py" take-out --overwrite` (the list of companies and the units of the master split), then `python -I -B "General tools/split_tool.py" check --split-name master` (0 failures; the units file of the draw is built again with its SHA-256), then stage 4 once more.
6. Stage 14 for the company tables and the price tables (each set moved aside first), then `General tools/price_collection.py weights --overwrite` and `queue --overwrite`.
7. The checks: every `General tools/test_*.py`; `Checks/check_measure_tables.py` (20 checks: K15 to K20 test the rules of this section anew from the tables; 23 checks since 2026-12-01, K21 to K23 for the rules of section 10); `Checks/check_price_queue.py`; and the two data checks of section 7.

On 2026-11-30 steps 1 to 5 ran from 22:18 to 22:36 on this computer (stage 4 took 3 minutes 37 seconds each of its two times, stage 6 a little over 4 minutes each of its two times) and sent no request.

### 9.4 The numbers of 2026-11-30, 22:36

| | Before (tables of 21:03) | Now |
|---|---|---|
| Companies in the list of companies left out | 159 | 165 |
| Covered companies | 16,012 | 16,006 |
| Units of the master split in force (on the test side) | 21,317 (4,264) | 21,152 (4,235) |
| Fiscal years in the profit table (all companies of the list of companies) | 131,288 | 129,629 |
| Values in the table of item values | 1,870,450 | 1,816,557 |
| Rows of the company table by fiscal year (companies) | 129,341 (15,085) | 129,204 (15,074) |
| Months in the price table (companies) | 61,017 (485) | 60,891 (484) |

Of the 129,199 fiscal year ends of the item table of before, 43,133 held values of reports filed on different days; now none does. 201 held equity above total assets, 190 physical assets (net) above total assets and 10 total assets below zero; now none does: 46 fiscal year ends were corrected by reading another report and 63 were left out.

**The numbers of sections 1, 2 and 8 above are those of their day.**

## 10. Items read from other filings; an equity corrected from the report's own balance sheet; six rules of removal (added 2026-12-01 at 08:26; decision record, entries 465 and 466)

The student's answers of 07:22 on 2026-12-01, in the student's words: “Yes, replace missing information with information from other data sources if it appears they are reporting about the same company, jurisdiction, and time window.” “Remove the company if there are financial data values that cannot be converted into one universal measure by the pipeline.” “The five covered companies with no row left should stay as targets if there are no errors, omissions, defects, low information gain filtering, or other rules that disqualify them.” How the AI read each answer is in entry 465; what was done, with its numbers, is in `Ad hoc/2026-12-01 Items from other reports, values that cannot be converted, and the five companies without a row/note (written by the AI, 2026-12-01).md`.

### 10.1 What a row of the tables is now (this changes two points of section 9.1)

- **Still one annual report for each fiscal year end.** Every value that the report of the profit holds is read from it, in one currency.
- **An item that this report does not hold is read from another filing of the company** (stage 6, `General tools/find_item_values.py`, constant FALLBACK, now "agreeing reports, then other filings"; the other two ways, "none" and "agreeing reports", stay as options). The other annual reports are tried in the order in which they were filed, then the filings of every other form. A value is taken only if the filing passes the three tests that the student named:

| The student's word | The test |
|---|---|
| the same company | the filing stands in the company's own file of tagged facts and states the same values as the row's report for every one of six main items that both hold, at least one (total assets, equity, the owners' equity, total liabilities, cash from operations, revenue; to half a unit of the currency) |
| the same jurisdiction | the same company number and the same currency: a money value is taken only in the currency of the row. The SEC's file states no jurisdiction for a single filing, so no more can be tested for one filing |
| the same time window | a value at a date: the same day; a value of a year: a period that ends on the row's fiscal year end and begins on a day on which a period of the row begins |

- **Nothing is read from a filing that holds a contradiction,** and a value once read belongs to the row: a later filing must agree with it too.
- **Where the value was read stays visible.** In the table of item values the value keeps the number, the form and the filing date of its filing, and its note says that it was read there. In the company table the columns `report` and `date_filed` still name the row's own report, and the column `notes` lists the items read from another filing.
- **Stage 14** (`General tools/build_measure_tables.py`) counts such a value as a value of the row's report: a measure is built from it and a value of the row's report. A value of another report without that note is still not combined (the rule of section 9.1).
- **An equity above total assets is first corrected from the balance sheet of the same report** (function `equity_by_the_balance_sheet` of stage 6). Total assets less total liabilities of the report is worked out. If another equity tag of the report states exactly that amount, that tag is the equity; if none does and the equity read is that amount with the other sign, the equity is the amount worked out. No correction where the equity read is a thousand, a million or a billion times the amount that fits (the report then mixes scales). Only if a contradiction remains is another annual report read, or the fiscal year end left out, as in section 9.1. The table `Processed data/Company item values/fiscal years corrected or left out.tsv` names each case with its values.

### 10.2 Companies left out: six rules

| Rule | What it finds | Ordered in |
|---|---|---|
| R1 | the profit by fiscal year stands in more than one currency over the fiscal years | entry 459 |
| R2 | a purchase obligation tagged in a unit that is no currency | entry 459 |
| R3 | the money values of the fiscal years (the profit or another item) stand in more than one currency in another way than R1 | entry 461 |
| R4 | an annual report states a money value only in another currency than the currency of its row, and no other filing states the item in the row's currency (stage 6 sets such a value aside) | entry 465 |
| R5 | a money item other than a purchase obligation is tagged in a unit that is no currency | entry 465 |
| R6 | every fiscal year end of the company was left out by stage 6, so that the company has no row | entry 465 |

- **R4 and R5 were counted and kept until 2026-12-01** (under the names M3 and M4). The AI read the student's second answer as holding for them, because the pipeline converts no currency of a company's values.
- **What the AI did not read into that answer:** a company that reports every value in one currency other than the U.S. dollar stays. Its measures of two values are free of the currency; its levels stand in its own currency (column `currency` of the company table).
- **The five places that keep a listed company out** are those of section 9.2. The search still costs no request and no token.
- **After the search has run to its end, no value of a covered company is set aside** and every covered company has a row in one of the two company tables; `Checks/check_measure_tables.py` tests both (K23, K02).

### 10.3 The order of the stages

That of section 9.3. Stage 6 reads the coverage, so the search of stage 6b is run on the tables of a first stage 6 run, the coverage is built anew, and stage 6 is run again; the second search then adds nothing. On 2026-12-01 the steps ran from 07:50 to 08:08 on this computer and sent no request.

### 10.4 The numbers of 2026-12-01, 08:08

| | 2026-11-30, 22:48 | Now |
|---|---|---|
| Companies in the list of companies left out | 165 | 293 (156 by R1, 4 by R2, 5 by R3, 127 by R4, 1 by R6) |
| Covered companies (home economies) | 16,006 (64) | 15,878 (64) |
| Units of the master split in force (on the test side) | 21,152 (4,235) | 21,024 (4,205) |
| Fiscal years in the profit table | 129,629 | 128,305 |
| Values in the table of item values | 1,816,557 | 1,842,086, of them 45,154 read from another filing |
| Fiscal year ends corrected by reading another annual report / from their own balance sheet / left out | 46 / none / 63 | 34 / 37 / 36 |
| Rows of the company table by fiscal year (companies) | 129,204 (15,074) | 127,899 (14,951) |
| Covered companies without a row in either company table | 5 | 0 |
| Months in the price table (companies) | 60,891 (484) | 59,936 (471) |

**The numbers of sections 1, 2, 8 and 9 above are those of their day.**

### 10.5 Changed in code after the numbers of 10.4, not yet run (added 2026-12-01 at 09:17; decision record, entries 470 to 472)

- Stage 6 (`General tools/find_item_values.py`) now converts a value that the row's report states only in another currency into the currency of its row, through the U.S. dollar, with the BIS's rates by the month on disk (`General tools/exchange_rates.py`). Only a value that cannot be converted is set aside; the option `--no-conversion` gives back the rule of sections 9.1 and 10.
- This is the start of the student's ruling of 08:46 on 2026-12-01 (entry 470). The code is tested by program; it was NOT run on the data. The tables in force are those of section 10.4, and their record of stage 6 names an earlier version of the program.
- What is still to do, and in which order: `Work in progress.md`, last section.

## 11. Values that cannot be converted, companies put back, liabilities, one universal unit and flags of missing values (added 2026-12-01 at 13:19 by Claude Opus 5.5; decision record, entries 470 to 475)

The student's ruling of 08:46 and answers of 12:47 and 12:48 on 2026-12-01, in the student's words: values “should be converted to a universal unit (e.g., approximated or exact US dollar values) or removed if that is impossible to engineer into the pipeline”; when a value cannot be converted, “Only the value” leaves, with “a system for flagging when a value is missing and shouldn't be treated like a numeric value”; the companies of rules R1 and R3 come back “Only if they have no other defects and if the values they hold can be converted”; “Total liabilities should be included as a measure”; and “If possible, include short term and long-term liabilities”. Section 10.5 is overtaken: the conversion runs now. The numbers are in `Ad hoc/2026-12-01 Items from other reports, values that cannot be converted, and the five companies without a row/note on the rulings of 12.47 (written by the AI, 2026-12-01).md`.

### 11.1 Stage 6

- **Conversion.** A value that the row's report states only in another currency is converted into the currency of its row through the U.S. dollar (`General tools/exchange_rates.py`: the BIS's rates by the month on disk, source S086). Only a value that cannot be converted is set aside: a unit that is no currency, a currency or month without a rate, or a converted value that would contradict the row's other values. A converted value is marked in its note.
- **Liabilities.** Total liabilities (H03), current liabilities (C17) and non-current liabilities (C18) are read as items. Where the report tags no total, it is calculated from current plus non-current liabilities, or from total assets less total equity (less a tagged non-controlling interest where the equity read is the owners' alone). Where it tags no non-current liabilities, they are calculated as total less current. A calculated value has a method that begins "calculated". This is the AI's rule; `item_values(..., calculated=False)` leaves it out. Since the change of the code at 13:21 (tables of the rerun of 13:25 on), a calculated value names the row's own report, with the date filed and form of a value of that report; where an input was read from another filing, its note says so (before, it named the report of its first input, which could be another filing; checks K15 and K21 found 1,782 and 3,167 such cases in the run of 13:13; decision record, entry 476).

### 11.2 Stage 6b: the rules since 12:47

| Rule | What it finds | Takes the company out? |
|---|---|---|
| R1 | the profit stands in more than one currency over the fiscal years, and a money value of the company cannot be converted into U.S. dollars | yes |
| R2 | a purchase obligation in a unit that is no currency | no: the value is set aside and flagged |
| R3 | the money values stand in more than one currency otherwise, and a value cannot be converted | yes |
| R4 | a value that stage 6 could not convert into the row's currency | no: set aside and flagged |
| R5 | another money item in a unit that is no currency | no: set aside and flagged |
| R6 | every fiscal year end left out by stage 6, so that the company has no row | yes |

- **Review and put-back.** `General tools/find_companies_to_leave_out.py review` applies these rules to every listed company from the SEC's file; `put-back --overwrite` takes the companies that the review marks "put back" out of the list, writes the list of companies of stage 1 anew from the full list kept on 2026-11-30 without the companies that stay listed, and puts their units back into the master split with the side they were drawn (`General tools/split_tool.py put-back`; `Data splits/master/units put back.csv`). The command find still only adds rows.

### 11.3 Stage 14 and the loader

- **One universal unit.** Every money level of the company table also stands in U.S. dollars (columns ending in "_usd"): a value at a date at the end-of-month rate nearest to the fiscal year end, a flow at the average rates of its months weighted by days. Ratios are free of the unit. The rates are read from 1970-01 on since the change of the code at 13:29; until then they were read from 1999-01 on, and 9 rows in Canadian dollars whose periods have months before 1999 had no dollar value although the files hold their rates (check K24; decision record, entry 476). The table from report text has no dollar columns: its currencies are words of the text, and its scale is not always known.
- **Flags.** An empty cell is no value and never a zero. The column missing lists the ids among C01 to C07, C11, C12, H03, C17 and C18 without a value; values_calculated lists calculated items; values_not_convertible names the values set aside; levels_without_a_dollar_value lists the levels without a rate into U.S. dollars.
- **The loader.** `General tools/data_loader.py` reads an empty cell as None with a mask (numbers_with_a_mask). It uses None and not NaN, because in plain Python None stops arithmetic at once while NaN spreads silently through sums, derivatives and weight updates. numpy (dtype float) and pandas turn a None into NaN without an error, so the mask is what keeps a gap known. A model decides how to treat the gaps when it is built.

### 11.4 The order of the stages after a change

That of section 9.3, with two steps more: after a change of the rules, `General tools/find_companies_to_leave_out.py review --write` and `put-back --overwrite` come before stage 4, because the put-back changes the list of companies that stage 4 reads; after stage 4, the coverage (`build --overwrite --covered-set-may-change`), then stage 6 and the search again.

**The numbers of sections 1, 2 and 8 to 10 above are those of their day.**

## 12. Targeted collection, liabilities from report text, and the sources of each value (added 2026-12-01 at 14:38 by Claude Opus 5.5; decision record, entries 477 and 478)

The student's answer of 14:16:44 on 2026-12-01, in the student's words: the reports of the companies read from report text are fetched again (“Yes, add them to the queue as well. If they do not need information from the limited pricing API calls, don't waste API calls on them. The data pipeline functions should be modularized and flexible enough to accommodate such targeted data collection or augmentation.”); the queue is redrawn “if there is benefit”; “If several data sources need to be listed for certain values, do it.” The numbers are in `Ad hoc/2026-12-01 Redraw of the price queue, liabilities by filing, and the report-text companies/`.

### 12.1 A targeted collection in four steps

A collection that completes some items for some companies, without a new program:

1. **The list.** A table with a column company_number, a column values_missing (how many of the wanted values each company lacks), and whatever the fetching program needs (for the reader of report text: cik, name, form, date_filed, address). A one-off program writes it; for the liabilities of 2026-12-01: `Ad hoc/2026-12-01 Redraw of the price queue, liabilities by filing, and the report-text companies/companies_to_read_again_for_liabilities.py`.
2. **The order.** `General tools/order_by_information_gain.py order --input <list> --output <ordered list> --name "<name of the order>"` (tests: `General tools/test_order_by_information_gain.py`). Keys, in this order: the price state (prices on disk; in the stretch of the next price run; later in the price queue; no row in it), values missing (more first), the information that the company adds in estimate 5 of the keyed draw at the set of companies that have prices after the next run (log2(1 + h) / 2 bits), and a keyed fraction. It reads the price queue and changes nothing in it.
3. **The fetch.** For reports: `General tools/read_values_from_report_text.py run --picks <ordered list> --contact-file "Keys (never commit)/sec contact header.txt" --output-folder <a folder of its own> --file-prefix "<words>" --order-entry <entry>`, then `choose --output-folder <the same folder>`. The reader reads, since 2026-12-01, the totals of liabilities, of current liabilities and of non-current liabilities beside its earlier items, and keeps every digit of a number with a decimal part (until then 6 significant digits; `choose` gives the digits back from the row's text for tables written before). A stop loses at most the report in work; the same command goes on where it stopped. Each report is deleted through the gate after its reading (entry 189).
4. **The tables.** Stage 14 (`build_measure_tables.py companies`, after the company tables in force are set aside), then the checks of section 9.3, step 7.

### 12.2 Liabilities from report text

`General tools/build_measure_tables.py companies` reads the chosen values of `Processed data/Values from report text/liabilities read again on 2026-12-01/` where that folder holds them. A company's three totals join the year of the text run whose total assets were printed as the same number as the total assets read again, or agree with them in units within rounding: the same balance sheet and column. A value has a level in units only where its own row has words on the scale, or where it and the total assets read again both stand inside the balance sheet that balances and that scale is known; otherwise it stands as a printed number in the long table only (rule of the build of 15:30; the build of 15:16 also took the scale from total assets outside the value's balance sheet, for 71 values). The table from report text has five columns more: H03_total_liabilities_as_read, C17_current_liabilities_as_read, C18_noncurrent_liabilities_as_read, C18_noncurrent_liabilities_calculated_as_total_less_current, report_read_again. Its column missing lists H03, C17 and C18 where they have no value, as in the table by fiscal year.

### 12.3 The sources of each value

- **Stage 6.** A calculated value whose input was read from another filing names that filing by its accession number in its note (before 14:32 on 2026-12-01 the code wrote only that an input came from another filing; the rerun of stage 6 at 14:33 wrote the new notes).
- **Stage 14.** The company table has a last column, reports_of_the_values. It is filled where the values of a row name more than one report: every report with its date filed and the ids of the values it gave, the earliest filed first. Empty means that every value of the row names the report in the column report.

## 13. Liabilities filled from the files on disk (options A, B, D and F), scales from other rows of a report, and trials of options E and G (added 2026-12-01 by Claude Opus 5.5; decision record, entries 479 and 480)

The student's order of 15:46:23 on 2026-12-01, in the student's words: “Perform as much data fills as you can given data on disk. Attempt all options to fill in liability information using a synthesis of options A to G except parts where new downloads that require token consumption or consumption of finite API call "slots" is required. If an action can be done mostly through scripts, code, or API calls without a limit, you may do it.” The options are those of section 4 of the AI's note on the answers of 14.16. Every rule below is the AI's. The numbers, with the output that printed each, are in `Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/` and its note.

### 13.1 Stage 6 (`General tools/find_item_values.py`)

- **A.** Where a row holds total and non-current liabilities and no current ones, current liabilities are the total less non-current liabilities (method "calculated: total liabilities less non-current liabilities of the row's report"), the mirror of the rule for C18.
- **D.** Where a tagged total is smaller than the current liabilities of the same row and the row holds no non-current liabilities, total assets less equity take its place if they reach current liabilities (method "calculated: total assets less total equity of the row's report, in place of a tagged total liabilities that is smaller than current liabilities"; the note names the tagged value). Otherwise the tagged total stays and its note says that it is doubtful; no part is calculated from it.
- **F.** Where a row holds total liabilities and neither part, and the report tags deposits, time deposits and the time deposits due within a year (a bank's notes), an approximated split is written as two items of their own, C17_approximation and C18_approximation: deposits less time deposits (payable on demand), plus time deposits due within a year, plus the larger of short-term borrowings and the sum of their tagged kinds, plus long-term debt due within a year; the rest of total liabilities is the non-current part. The test of a current liability behind it is IAS 1.69 (due within twelve months, or no right to defer settlement), as the AI recalls it; it was not checked against the text. The eight parts are items of stage 6 (B_time_deposits, B_time_deposits_due_within_a_year, B_short_term_borrowings, B_repurchase_agreements_and_federal_funds, B_repurchase_agreements, B_federal_funds_purchased, B_other_short_term_borrowings, B_debt_due_within_a_year). The approximation never fills C17 or C18. No split is approximated for insurers and other finance companies: the tags on disk give no maturity of their reserves, payables or other liabilities.
- **B.** For every report that a value names, whether it tags current liabilities, current assets only, or no current section, in a new table beside the item values: `Processed data/Company item values/current section of each report.tsv`.
- **Not rules of stage 6:** C (the 395 rows whose report tags current liabilities only for other dates are early years whose balance sheet no tagged filing on disk states, so they belong to G; the 1,431 rows whose report tags current assets only hold no tagged total of current liabilities, and a company's own tag for that total is rare in the SEC's statement data set on disk); E and G (they need the text of reports at the SEC; trials in 13.4).

### 13.2 Stage 14 (`General tools/build_measure_tables.py companies`)

- The company table has two columns of levels more, C17_current_liabilities_approximated_from_maturities and C18_noncurrent_liabilities_approximated_as_total_less_that, each with its dollar column, and the column current_section_tagged_in_the_report (from the table of 13.1, B). The column reports_of_the_values stays last.
- **Report text: scales from other rows of the same report** (scales_from_other_rows). A printed number without words on its scale gets the scale of the same row read by the reader of 2026-12-01 or by an agent (E1), else of another row of the same statement within 150 rows (E2), else of the other numbers of a sum that holds on the same balance sheet in printed numbers (E4). Measured on the values of known scale before the rule was used: E2 agreed in 4,966 of 4,966 values and E4 in 17 of 17; a test of the same amount elsewhere in the report differed in 7 of 42 and is not used. The long table names the scale and, in its note, where it came from; the table by company and year lists such levels in levels_with_the_scale_of_another_row. A value without such evidence keeps no level.

### 13.3 Checks

`Checks/check_measure_tables.py`: K25 also checks current liabilities calculated by option A; K27 works the approximated split out anew from its parts; K28 checks the table of current sections and the new column. The raw-file check (`Ad hoc/2026-11-30 Partial run and data quality check/verify_against_raw_files.py`) counts C17 calculated and the approximated split apart from the facts it looks up, as it does for the other calculated liabilities (their formulas are K25 and K27).

### 13.4 Trials of options E and G

`Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/pick_samples_for_options_e_and_g.py` draws 25 fiscal years of each group (C, E, G) by a keyed hash; the reader of 12.1 step 3 read their reports at the SEC into `Processed data/Values from report text/trial of option C on 2026-12-01/`, `Processed data/Values from report text/trial of option E on 2026-12-01/` and `Processed data/Values from report text/trial of option G on 2026-12-01/`; `Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/measure_the_trials_of_options_e_and_g.py` counts what could be tied to the rows: E 0 of 25 (the balance sheets tied by total assets show no current section), C 3 of 25, G 15 of 25 (tied by net income; total assets and equity 15, total liabilities 13, current liabilities 6). Nothing of the trials enters a table of measures: placing values read from report text into the company table needs a rule of stage 14 of its own, which is not written.

The reading of G in full runs since 16:39 on 2026-12-01 (entry 480): the list of `Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/list_the_first_years_to_read.py` (2,835 first years whose company filed an annual report within 400 days in the SEC's full index on disk), its order by `General tools/order_by_information_gain.py`, and the reader's run into `Processed data/Values from report text/first years read on 2026-12-01/`. Its command, to go on where it stopped:

```
ulimit -v 4000000 && timeout 36000 /home/joachim/Downloads/python_venv/.venv-3.14/bin/python -I -B "General tools/read_values_from_report_text.py" run --picks "Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/order of the first years to read from report text, 2026-12-01.tsv" --contact-file "Keys (never commit)/sec contact header.txt" --output-folder "Processed data/Values from report text/first years read on 2026-12-01" --file-prefix "first years" --order-entry 479 --seconds 3
```

Then `choose --output-folder` on the same folder.

### 13.5 The order of the stages after a change

As in 11.4. Stage 6 writes one table more, which stage 14 reads; the price tables and the price tool's queue read nothing that changed here.

## 14. Fills from disk first, scales from the texts of reports, rule R7, values read from report text in the company table, and readings at the SEC by program (added 2026-12-01 at 18:03 by Claude Opus 5.5; decision record, entries 482 to 485)

The student's orders of 17:24, 17:26 and 17:29 on 2026-12-01, in the student's words: "the priority before starting any queue to download data and expend tokens on data collection is to fill in data based on information available on disk. Check if the pipeline is flexible enough to execute both methods, then start filling using data already on disk."; "Any values without a scale after the cheap data collection and filling attempts are to be mapped to their companies and removed from the training subset, test subset, and the list or lists of companies and businesses for which to collect data."; "Remove the measure values of companies with information that cannot be reliably scaled. Those companies are to be excluded from the data collection targets." The numbers are in `Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/` and its note on the orders of 17.24.

### 14.1 Both ways of filling, as the pipeline does them since 2026-12-01

- **From the files on disk.**
  - Stage 6 fills and flags liabilities from the SEC's file of tagged facts (section 13).
  - `General tools/find_scales_in_report_text.py --write` finds the scale of a value of report text in the texts of the reports kept on disk (`Ad hoc/2026-11-26 Search methods/run on the remaining reports/texts/`). It writes `Processed data/Values from report text/scales found in the report texts.tsv`, which stage 14 reads.
  - Stage 14 places values read from report text into empty cells of the company table, by the readings that `Processed data/Values from report text/readings for the company table.tsv` names.
  - Rule R7 of stage 6b (`General tools/find_companies_to_leave_out.py`), with `take-out` and the coverage, removes a company whose measure values cannot be reliably scaled.
- **By a program at the SEC** (no agent, no token for a report, no call of a limited service), in the steps of section 12.1:
  1. the list;
  2. its order (`General tools/order_by_information_gain.py`);
  3. `General tools/read_values_from_report_text.py run` with `--output-folder`, and `--per-report` where a company has several reports to read;
  4. `choose`;
  5. a row of the table of readings;
  6. stage 14.
- **Limits found on 2026-12-01:**
  - The download gate takes one reading at a time. Two readings at once collide when two fetches start in the same second (entry 199; 4 reports not fetched on 2026-12-01).
  - A reading keeps the candidate rows, not the report's text: a later need of a text means fetching it again. The text run of 2026-11-26 kept its texts, and they gave the scales of 2026-12-01.
  - A new measure is built only after the student is consulted (entry 482).

### 14.2 The order of the stages after a change

As in 11.4, with three steps more:
- `find_scales_in_report_text.py --write` before stage 14, where the report text or its readings changed;
- `choose` on a reading before stage 14 reads it;
- rule R7 (`find --write`, then `take-out --overwrite`, then the coverage with `--covered-set-may-change`, stage 4, stage 6, stage 14, and the price tool's own weights and queue) after stage 14 has written the long table of report text.

### 14.3 The readings that go on (commands, one at a time)

After the reading of G (section 13.4) has ended:
1. Its reports not fetched, again (a report stopped for its size is not asked again): the command of section 13.4 with `--retry-not-fetched`.
2. The reading of option C, going on where it stopped at 17:58:

```
ulimit -v 4000000 && timeout 36000 /home/joachim/Downloads/python_venv/.venv-3.14/bin/python -I -B "General tools/read_values_from_report_text.py" run --per-report --retry-not-fetched --picks "Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/order of the reports of option C to read from report text, 2026-12-01.tsv" --contact-file "Keys (never commit)/sec contact header.txt" --output-folder "Processed data/Values from report text/current liabilities read on 2026-12-01" --file-prefix "current liabilities" --order-entry 482 --seconds 3
```

3. `choose --output-folder` on both folders, then stage 14 and the checks.

## 15. The readings of G and C done, and the company tables built with them (added 2026-12-01 at 20:23 by Claude Opus 5.5; decision record, entries 487 and 488)

The steps of 14.3 are done. The numbers, with the output that printed each, are in section 11 of the AI's note on the orders of 17.24 (`Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/`).

### 15.1 What the readings gave

- **Reading of G** (`Processed data/Values from report text/first years read on 2026-12-01/`): 2,831 of 2,835 reports read; 4 were stopped for their size and are not asked for again.
- **Reading of C** (`Processed data/Values from report text/current liabilities read on 2026-12-01/`): 1,169 of 1,170 reports read; 1 was stopped for its size.
- **Build of 20:06** (stage 14): values placed into 1,641 rows of first years and 94 rows of C.
  - Most of C's balance sheets show no row of current liabilities: 840 of its rows tie by total assets and have nothing to fill.
  - Rule R7, as a dry run after the build, found no company more.

### 15.2 Changes of the programs

- **`General tools/read_values_from_report_text.py run`** fetches a report (with `--per-report`) or a company (without it) at most once in a run, also where the picks name it on several rows (reports_to_read; tests V58 and V59).
- **`General tools/find_companies_to_leave_out.py`**: the lines of rule R7 stand after the `if`/`else` on the item table again (test L29). From 17:39 to 20:08 they made that `else` the `else` of a loop: every run printed that the item table is not on disk and printed R6's count as 0, though no list was changed by it.
- **`Checks/check_measure_tables.py`, K30**: a reading's report may be the row's own report (column `report`), not only one named in reports_of_the_values, which the builder fills only where a row's values name more than one report.

### 15.3 The order of the stages after a new reading

1. The reading (`run`), then `choose --output-folder` on its folder.
2. A row for it in `Processed data/Values from report text/readings for the company table.tsv`, if it has none.
3. Stage 14, after the company tables in force are set aside file by file.
4. Rule R7 as a dry run (`find_companies_to_leave_out.py find`). If it lists a company, follow the steps of rule R7 in 14.2.
5. The checks. The raw-file check with `--parts S,T` writes no sample; with all five parts, its default, it writes its sample of entries traced anew (entry 488).

`General tools/find_scales_in_report_text.py` needs no new run for a reading of other reports: it reads the texts of 2026-11-26 and the folder read again.

### 15.4 Measured, not built

A report that is the row's report for the year before states the row's values in its column of the year before, but the tie of stage 14 reads the column of the latest year. Tying by the column of the row's own year would fill 4 rows more of first years and 30 of C (`Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/measure_the_columns_of_other_years.py`). It is the student's to decide.

## 16. The answers of 21:02 on 2026-12-01: rule R8, the split of banks as measures of its own, and the column of the row's own year (added 2026-12-01 at 21:36 by Claude Opus 5.5; decision record, entries 490 and 491)

The student's answers of 21:02:33, in the student's words: on MESABI TRUST and seven CurrencyShares trusts, whose equity placed from report text was 3 or 0 as printed, "Exclude these extremes."; on tying a report by the column of the row's own year, "Only do it for files that are already on disk."; on the bank split, "I permit renaming the measures." The numbers are in `Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/` and its note on the answers of 21.02.

### 16.1 What changed in the programs

- **Rule R8** of stage 6b (`General tools/find_companies_to_leave_out.py`, test L30): a company leaves when an equity placed from report text is below a thousandth of its row's total assets (EQUITY_FRACTION). It reads the company table (`--company-table`). It found the 8 trusts; after their take-out it finds none.
- **The split of banks** (option F of section 13.1) is register rows B04 and B05 since 21:07. The items of stage 6 are B04 and B05 (until then C17_approximation and C18_approximation). The columns of the company table are B04_liabilities_due_on_demand_or_within_a_year_approximated and B05_liabilities_due_after_a_year_approximated_as_total_less_b04, each with its dollar column (until then C17_current_liabilities_approximated_from_maturities and C18_noncurrent_liabilities_approximated_as_total_less_that). Checks K27 and K29 and the raw-file check read the new names. Two one-off programs of the folder of section 13 read the old column names; they ran before the change and are kept as they ran.
- **The column of the row's own year** (`General tools/build_measure_tables.py`, values_for_the_row, columns_of, own_year_of_the_row; tests T64 to T67):
  - Where the column that `choose` read (the latest year) does not tie, the column whose heading names the row's own year is tried with the same tie. It is taken from the numbers of every column that the readings keep on disk, and nothing is fetched.
  - Fiscal years ending in January to March are left out, since their year in a heading is not certain.
  - The balance sheet must balance in that column, and every value comes from that column of its own row. The verdict, the method and the note name the column.
  - Check K30 explains such values by its own reading of the columns.

### 16.2 The order of the stages, as run from 21:15

`find --write` (R8), `take-out --overwrite`, coverage `build --overwrite --covered-set-may-change` (15,755 covered), stage 4, stage 6, stage 14 (the build of 21:25, written at 21:26), rules R7 and R8 as a dry run (no company more), `price_collection.py queue --overwrite`, and the checks. The files replaced by each step stand in folders whose names say why.

### 16.3 The price run of 16:00

Its command is unchanged. Its first line now names 416 companies left out and 19 rows passed over (MSB, rank 1803, is the 19th). The run can fetch about 425 symbols, so it fetches the same symbols as before.

## 17. Current liabilities from the lines of the balance sheet (C19), and the price run (added 2026-12-01 at 23:19 by Claude Opus 5.5; decision record, entries 493 and 494)

The student's answers of 22:15:14, in the student's words: "Do not restore the committed raw file sample."; on PSE EDGE, "Do not change the data source catalogues until confirmation is incidentally found whether the PSE EDGE system is accessible. For now, don't expend tokens on it."; and "If the proposal 2 costs exceed that of scripts and code execution, skip it. Otherwise, build it, then once data is filled in properly and the queue for data collection is sound, start the price data collection." The numbers are in `Ad hoc/2026-12-01 Current liabilities from balance-sheet lines (proposal 2)/` and its note on the answers of 22.15.

### 17.1 The new stage 14a

`General tools/current_liabilities_from_balance_sheet_lines.py` (tests U01 to U19) writes into `Processed data/Current liabilities from balance-sheet lines/`:
- `targets`: the rows of the company table whose report tags current assets but no total of current liabilities (2,355 rows; those already filled from report text included, for the comparison), with the quarter of their date filed (`Processed data/Current liabilities from balance-sheet lines/targets.tsv`).
- `run-all --contact-file "Keys (never commit)/sec contact header.txt" --last 2026q3`: for each quarter of the targets without output, the SEC's financial statement data set from `Data downloads/SEC financial statement data sets/`, or fetched through the download gate, then `extract`. Nothing is deleted. On 2026-12-01 it fetched 61 files (5,569,617,536 bytes).
- `extract --zip Z --quarter Q [--only-check]`: `Processed data/Current liabilities from balance-sheet lines/filings <quarter>.tsv`, `Processed data/Current liabilities from balance-sheet lines/lines <quarter>.tsv` (every line of the balance sheet of each target report, with its value at each target date) and `Processed data/Current liabilities from balance-sheet lines/check <quarter>.tsv` (the annual balance sheets of every filer of the quarter that show a standard total of current liabilities).
- `build [--overwrite]`: `Processed data/Current liabilities from balance-sheet lines/current liabilities from the lines of the balance sheet.tsv`, one row per target row, with its kind:
  - kind 1: the balance sheet's own line of total current liabilities;
  - kind 2: all liability lines marked current, so that total liabilities are current;
  - kind 3: the lines marked current, summed, a lower bound;
  - or no value, with its reason.

Stage 14 (`General tools/build_measure_tables.py`, LINES_TABLE, with_lines_value, test T68) places a value as item C19 only beside the row's own report: column C19_current_liabilities_from_the_lines_of_the_balance_sheet, its dollar column, and C19_how. C19 never fills C17. Check K31 of `Checks/check_measure_tables.py` reads it anew from the kept lines; the raw-file check counts its cells apart.

### 17.2 The order after a change

`targets` (after a build of stage 14 whose rows change), `run-all` (only quarters without output; the files on disk are read, not fetched again), `build --overwrite`, then stage 14 and the checks as in 16.2.
- The price tool's own queue reads neither the company tables nor C19, and needs no new build for it.
- The rules of the kinds and of the check may change without a new fetch: the lines are kept, and `extract --only-check` writes the check files again from the files on disk.

### 17.3 The price run

It started at 23:14:57 with the command of `Work in progress.md` (section of 18:02); only its output file is named for its real start. Its first line named 416 companies left out and 19 rows passed over, as foreseen in 16.3.

## 18. The price run ended, and the steps after it (added 2026-12-02 at 06:49 by Claude Opus 5.5; decision record, entry 497)

- **The run of 17.3** ended at 06:41:13 on 2026-12-02 because the eight hours were over. It made 425 requests (400 at Tiingo, 25 at Alpha Vantage), all accepted, for 391 companies; Tiingo's answer for AGII holds no row of prices. It was the last price fetch of the project (entry 431); no loop is to be started. (Added 2026-12-02 at 15:56: since the change of section 19.9, the student can open the collection again in `Price collection settings.tsv`; until then this line holds.)
- **The steps after a fetch** (section 6.1, step 9 of its table) were run at 06:43: `General tools/price_collection.py queue --overwrite`, then `General tools/build_measure_tables.py prices`, each after the tables it replaces were set aside under a name that says why; then `Checks/check_measure_tables.py`, `Checks/check_price_queue.py`, the column check and the raw-file check with part P only (it does not write the sample).
- **What the price tables hold now:** 974 price files, 991 pairs of company and symbol, 953 pairs with rows, 105,901 rows, 893 covered companies with a row. 10 pairs of Tiingo fail the split test in a month and so have P02 but no P01, as the builder's text says.
- **Counts and outputs:** `Ad hoc/2026-12-02 After the price run of 2026-12-01 23.14/` (`Ad hoc/2026-12-02 After the price run of 2026-12-01 23.14/count_the_run.py` counts the run from its printed output and judges each file again with the price tool's own tests of an answer).

## 19. The pipeline in one program: `General tools/run_pipeline.py` (added 2026-12-02 at 11:04 by Claude Opus 5.5; decision record, entries 509 and 511; section 19.7 added at 12:11, entries 511 and 512)

The student's order of 10:37:31 (entry 509), in the student's words: “Centralize the data collection pipeline into one script with a main method and functions for executing parts of the pipeline. Identify the pipeline stages, permit running stages and checks separately where possible without changing the pipeline, implement error handling that includes informative error messages that explain what prerequisites are missing and which catch unexpected errors, permit running integrity or quality checks on their own, and use the main method to run the data collection pipeline end-to-end. You may put this script in the @"Final Project/AI-designed Investment Models/" folder or in an appropriate sub-folder.”

`General tools/run_pipeline.py` runs the programs of the stages and checks of this document, each as a process of its own, and changes none of them. The order of the steps, what each needs and what each writes are written in the program as data (its lists STEPS, FETCHES and CHECKS), so that the command `list` prints them and a test checks the order. Its tests: `General tools/test_run_pipeline.py` (41 tests on made-up programs in two temporary folders, which it removes when every test passes and keeps, naming them, after a failure; with `--plant-error` one expected value is made wrong, and that test fails). Since 2026-12-02 at 15:55 (section 19.9): 55 tests in three temporary folders; since 16:14, 56. How it was tested in clones: section 19.7. It is run from the variant folder, for example:

```
python -I -B "General tools/run_pipeline.py" status
python -I -B "General tools/run_pipeline.py" all --set-aside
python -I -B "General tools/run_pipeline.py" check
```

### 19.1 Commands and options

| Command | What it does |
|---|---|
| `list` | every step, fetch step and check: the program with its arguments, what it needs and what it writes; last, whether a step needs an input that only a later step writes |
| `status [STEP ...]` | for each step: whether its prerequisites are present, with a message for each one missing, and how many of its outputs exist; it runs nothing |
| `run STEP [STEP ...]` | the steps named, in the order of the pipeline; a stage number (for example `14`) names all the steps of that stage |
| `check [NAME ...]` | checks by name or by group (data, tests, records, documents); without a name, the data checks and the tests |
| `fetch STEP [STEP ...]` | the steps that send requests; only with `--allow-requests`. The step prices runs only while `Price collection settings.tsv` says state open, and only with `--hours H` (section 19.9) |
| `all` | the main method: the 29 local steps in order, then the 10 data checks and the 24 test programs (29 local steps and 24 test programs since stage 17 was added on 2026-12-02, section 22; until then 28 steps as this row said; until stage 16 was added on 2026-12-02 at 17:27: 25 steps, 9 data checks, 20 test programs; section 20; 22 test programs until the tests of `General tools/keep_page_text.py` were written on 2026-12-02, section 21) (30 local steps and 25 test programs since stage 18 was added on 2026-12-02, section 23) |

| Option | What it does |
|---|---|
| `--set-aside` | before a step runs, its outputs that exist are moved into a folder beside theirs named "<folder>, set aside on <date and time> before step <step> of run_pipeline.py"; nothing is deleted. Without it, a step whose outputs exist is not run (code 5), unless the same run wrote them |
| `--keep-going` | after a failed step, the steps after it run if their prerequisites are present; the run still ends with the code of the first failure |
| `--from STEP`, `--to STEP` | a part of the order of `all`, both ends included |
| `--dry-run` | says what would run, what is missing and what would be set aside, taking the outputs of the steps before it in the same dry run as written; it runs, moves and writes nothing, not even the report of the run |
| `--allow-requests` | permits the command `fetch` |
| `--hours H` | for the fetch step prices only (added 2026-12-02, section 19.9): the price loop ends when its next batch would start later than H hours from now; its time limit is H hours and one hour more |
| `--memory-gb N` | the cap on the address space of each program (default 4) |
| `--step-timeout SECONDS` | the time limit of each program (default 3600), except the price loop, which has a time limit of its own |

### 19.2 The steps of `all`, in order

The order is the one the AI put together on 2026-12-02 from sections 9.3, 11.4, 14.2, 15.3, 16.2 and 17.2 and from the programs' inputs; it rebuilt the tables of measures in a clone (`Ad hoc/2026-12-02 Pipeline recheck, reproducibility and the data extracted/note on the pipeline recheck (written by the AI, 2026-12-02).md`, sections 1.1 and 2.3). No step sends a request. The outputs are named relative to the folder Processed data.

| # | Step | Stage | Program and arguments | Writes |
|---|---|---|---|---|
| 1 | 1-labels | 1 | `General tools/build_company_list.py` labels | SEC filer labels/<quarter>.tsv for each statement file on disk |
| 2 | 1-companies | 1 | `General tools/build_company_list.py` companies | Company list/companies.tsv |
| 3 | 1-key | 1 | `General tools/build_company_list.py` key | Ticker to company key/key.tsv |
| 4 | 3-coverage | 3 | `General tools/collection_coverage.py` build --overwrite | Collection coverage/ (companies, economies, record) |
| 5 | 5-commitment-facts | 5 | `General tools/find_commitment_facts.py` | Commitments/tag catalogue.tsv and the candidate facts |
| 6 | 5-commitment-tags | 5 | `General tools/choose_commitment_tags.py` | Commitments/commitment tags.tsv |
| 7 | 5-essential-items | 5 | `General tools/find_essential_items.py` | Essential items/items by company.tsv |
| 8 | 5-revenue | 5 | `General tools/find_revenue.py` | Essential items/revenue by company.tsv |
| 9 | 5-physical-assets | 5 | `General tools/find_physical_assets_and_capex.py` | Essential items/physical assets and capital expenditure by company.tsv |
| 10 | 4-profit | 4 | `General tools/find_company_profit.py` | Company profit/ (profit by company and year, and two more tables) |
| 11 | 5-states | 5 | `General tools/sort_companies_by_essential_items.py` | Essential items/states by company.tsv |
| 12 | 6-item-values | 6 | `General tools/find_item_values.py` | Company item values/ |
| 13 | scales | 14 | `General tools/find_scales_in_report_text.py` --write | Values from report text/scales found in the report texts.tsv |
| 14 | 14-economy-store | 14 | `General tools/build_measure_tables.py` extract | Economy series/ (the packed store) |
| 15 | 14-economy-measures | 14 | `General tools/build_measure_tables.py` economies | Tables of measures/economy measures.tsv |
| 16 | 14-economy-columns | 14 | `General tools/build_measure_tables.py` columns | the economy measures in columns, and the debt measures by the quarter and by the year |
| 17 | 14-company-tables | 14 | `General tools/build_measure_tables.py` companies | the company tables, a first build without C19 |
| 18 | 5-statement-files | 5 | `General tools/extract_from_statement_files.py` extract, once for each statement file on disk | Statement files/ (four tables for each quarter) |
| 19 | 5-statement-files-joined | 5 | `General tools/join_statement_files.py` | Statement files joined/ |
| 20 | 14a-targets | 14a | `General tools/current_liabilities_from_balance_sheet_lines.py` targets | Current liabilities from balance-sheet lines/targets.tsv |
| 21 | 14a-lines | 14a | the same program, extract, once for each statement file on disk | the same folder, three tables for each quarter |
| 22 | 14a-build | 14a | the same program, build | the same folder: C19 |
| 23 | 14-company-tables-with-c19 | 14 | `General tools/build_measure_tables.py` companies --overwrite | the company tables again, with C19; it replaces only the first build of the same run |
| 24 | 14-prices | 14 | `General tools/build_measure_tables.py` prices | the price tables |
| 25 | 13-price-queue | 13 | `General tools/price_collection.py` queue --overwrite | Price collection/ (the four queue tables) |
| 26 | 16-comparatives | 16 | `General tools/comparatives_from_reports.py` | Non-material changes/: the values of each report for its own year and the year before, the lease items of each report, the first fiscal year with the tags of an accounting rule (added 2026-12-02, section 20) |
| 27 | 16-company-forms | 16 | `General tools/resolve_non_material_changes.py` companies | Non-material changes/company measures adjusted for non-material changes.tsv, with its legend and record |
| 28 | 16-economy-forms | 16 | `General tools/resolve_non_material_changes.py` economies | Non-material changes/economy measures with their periods and changes.tsv, with its record |

- **By name only:** 6b-take-out (`General tools/find_companies_to_leave_out.py` take-out --overwrite), after the student adds companies to `Companies left out of the collection.tsv`. It changes `Data splits/master/units.csv`, which git holds.
- **Skipped by `all` with a message:** 5-states, when `Processed data/Company profit/Text search/companies by class.tsv` is absent. No program writes that table, and no table of measures reads the output of the step. Run by name, the step stops with code 2 instead.
- **Outputs named by quarter:** only the tables of the statement files on disk are outputs of steps 1, 18 and 21. The tables of a quarter whose statement file is no longer on disk (2010q2 to 2011q2 on the computer that made the data) cannot be written again: they are never set aside, and the steps after them read them where they stand.
- **The coverage (step 4):** the coverage program refuses to build while its folder holds any file, its saved outputs included, unless it is given `--overwrite`. The pipeline program gives it that option only after it has set the program's three tables aside or found none, and it never gives `--covered-set-may-change`. When it has set the earlier table aside, it compares the covered sets itself and stops the run if they differ (code 3), so that the student's list does not change unnoticed.

### 19.3 Steps that send requests

The command `fetch` with `--allow-requests` runs them by name; `all` never runs them. `API rules of the data sources.md` is read first. Each step reads its key or the SEC contact from its file in `Keys (never commit)/`; the program names the files and never prints what they hold.

| Step | Stage | Program and arguments |
|---|---|---|
| statement-files | 5 | `General tools/extract_from_statement_files.py` run-all with the SEC contact file; without `--delete-after-reading`, so the files stay on disk for stage 14a |
| statement-files-for-c19 | 14a | `General tools/current_liabilities_from_balance_sheet_lines.py` run-all with the SEC contact file and `--last 2026q3` |
| economy-series | 12 | `General tools/fetch_economy_series.py` fetch |
| reading-first-years, reading-option-c, reading-liabilities-again, reading-trial-c, reading-trial-e, reading-trial-g | 14 | `General tools/read_values_from_report_text.py` run, with the picks, output folder, file prefix and order entry of each reading of 2026-12-01, and at least 3 seconds from one request to the next; then its command choose |
| prices | 13 | `General tools/price_collection.py` collect, with the hours, providers, queue and rule of the second provider of section 19.9. It runs only while `Price collection settings.tsv` says state open; that file says closed, as the student decided in entry 431, and while it does the program refuses the step (code 7). Before the change of 2026-12-02 (tested at 15:55) the step was closed in the program's code |

None of these steps was run in the tests: no request was sent.

### 19.4 Checks

| Group | Checks | Run by `check` without a name and at the end of `all` |
|---|---|---|
| data | non-material-changes (stage 16; added 2026-12-02, section 20.5), tables, price-queue, register, split, leave-out (the search of stage 6b as a dry run), raw-files (parts S and T), raw-files-economy-and-key (parts E and K), raw-files-prices (part P), columns | yes |
| tests | the 24 test programs of `General tools/` (the twenty-fourth, `General tools/test_home_economy_by_row.py`, since stage 17, section 22) (20 until 2026-12-02 at 17:27; two test stage 16; the twenty-third, `General tools/test_keep_page_text.py`, was added on 2026-12-02, section 21) (25 since stage 18, section 23: the twenty-fifth is `General tools/test_keys_for_models.py`) | yes |
| records | helper-files (`General tools/check_helper_files.py`) | no |
| documents | api-rules and the 11 number checks of documents in `Checks/` | no: each checks a document of its date, and a failure can mean that the document describes an earlier state |

- A check whose prerequisites are missing is not run; the message names each missing input as for a step, and the checks after it still run.
- The column check writes its profile of every column again, into `Ad hoc/2026-11-30 Partial run and data quality check/columns of every table.tsv`, which git holds. Before it runs, the pipeline program keeps a copy of the earlier profile in the folder of the run.
- The raw-file check runs by parts, so it does not write its sample anew (it does that only with all five parts).
- **The column check ends with code 1 whenever it has a finding.** On the tables in force since 06:44 on 2026-12-02 it has 30 findings that stand: the 2 known ones in `Processed data/Tables of measures/company measures from report text.tsv` and 28 in the Tiingo file of CAB, which gives the price table no row (section 18; entry 497). So `all`, and `check` without a name, end with code 6 on these tables as long as those findings stand.
- **The register check needs every file the register names in backticks.** Among them is `Processed data/Values from report text/chosen values.tsv`, the chosen values of the first reading at the SEC on 2026-11-26. No step writes or reads that table, and git does not hold it. On a computer without it, check K4 of the register check fails (section 19.7).

### 19.5 Errors and their messages

| Code | When | What the message says |
|---|---|---|
| 0 | every step and check passed | |
| 2 | a prerequisite is missing; or a step, check or group is unknown | each missing input, what it is and how to get it: the step that writes it; for a downloaded file, the number of rows of `Data downloads/Download manifest.md` for it, up to two of its addresses with the command of the download gate and the options its host needs (the SEC's contact, a price provider's key file, no request for the size), and whether a file was downloaded by hand in a browser, which no program can repeat; for a file in git, to check out the repository again; for a file that only the computer that made the data holds, what made it |
| 3 | a program ended with an error or went past its time limit; or the covered set changed | the step, the command, the program's last lines and the folder of its whole output |
| 4 | a program ended without an error but wrote an empty or missing output | the outputs without data and the program's last lines (some programs end so when an input is absent, or when they refuse to replace a file) |
| 5 | outputs exist that the run did not write | the outputs (up to 20) and the option `--set-aside` |
| 6 | a check failed | the check and its last lines; this code comes before code 2 of a check that was not run |
| 7 | a fetch step without `--allow-requests`, or the closed price fetch | why it is refused |
| 70 | an unexpected error of the pipeline program | the error's type and message, with the step; the report of the run keeps the traceback |
| 130 | stopped by the person running it | that the step in progress may have left partial outputs |

Each run writes the output of each program, and a report of the run, into a folder under Processed data/Pipeline runs named with its date, time and command (the first run makes the folder; a second run of the same command in the same minute gets a folder of its own). The report is written line by line, so that a run stopped from outside leaves it. Each program runs under a cap on its address space and a time limit, as the project's rule on bounded memory asks.

### 19.6 What the program does not do

- **Commands of one-time use** are not in it (the note above, section 1.2): the making and the changes of the master split; the searches, review and put-back of stage 6b (its search runs as the check leave-out, as a dry run); the keyed draw; the order by information gain; the two text searches; and the programs of `Ad hoc/` of stages 3 and 7 to 11.
- **Inputs that no step writes** are named in its messages with how they were made: the classes of the profit text search of 2026-11-25, the report texts of 2026-11-26 and the outputs of the readings at the SEC of 2026-12-01. The chosen values of the first reading at the SEC of 2026-11-26 are no input of any step; only the register check (section 19.4) and the document check `Checks/check_values_from_report_text.py` read them.

### 19.7 How it was tested (added 2026-12-02 at 12:11 by Claude Opus 5.5; decision record, entries 511 and 512)

The programs and printed outputs are in `Ad hoc/2026-12-02 Central pipeline program, tests in clones/`. The clones were made by `Ad hoc/2026-12-02 Central pipeline program, tests in clones/test_run_pipeline_in_clones.py` at 11:01 on 2026-12-02 with the version of `General tools/run_pipeline.py` whose SHA-256 begins fd6db12d. No request was sent.

- **Tests on made-up programs:** `General tools/test_run_pipeline.py`, 41 tests, all pass; with `--plant-error`, test S03 fails, as planned.
- **A clone as git holds it, without the data of this computer:**

  | Command | Code | What it said |
  |---|---|---|
  | `list`, `status` | 0 | `status` found one step with every required prerequisite |
  | `all` | 2 | it named the missing statement files, with the commands of the download gate |
  | `run 3-coverage`, `run 14-prices` | 2 | each named its missing inputs |
  | `run no-such-step` | 2 | the step is unknown |
  | `check split` | 0 | |
  | `check tables` | 2 | not run: its tables are missing, and it named them |
  | `fetch prices`, `fetch economy-series` | 7 | the price fetch is closed; the other needs `--allow-requests` |

- **A clone given every input of this computer by hard links.** The inputs were:
  - the 1,830 downloaded files;
  - the 1,869 report texts of 2026-11-26;
  - the outputs of the six readings at the SEC of 2026-12-01;
  - the profit text search's table of classes.

  `all --set-aside` ran from 11:01:46 to 11:57:29. All 25 steps ran, none failed and none was skipped (5-states ran, since its table of classes was given). Of the 29 checks, 27 passed and 2 failed, and the run ended with code 6:
  - **register:** check K4 failed on one path, `Processed data/Values from report text/chosen values.tsv`, which the clone was not given (19.4). On this computer the same check passed 9 of 9 at 11:59.
  - **columns:** 30 findings, in the same lines as the column check on this computer at 06:44 (19.4).
- **The tables of that run** were compared at 11:59 with the tables in force and with those of the clone of 09:04 (`Ad hoc/2026-12-02 Pipeline recheck, reproducibility and the data extracted/note on the pipeline recheck (written by the AI, 2026-12-02).md`, section 2.3). Of the 539 tables that the run's steps write:
  - **462 have the same bytes as in force.** Among them are every table of measures (the company table by fiscal year, the two tables of report text, the five economy and debt tables, the two price tables), the item values, the two tables of C19, the coverage, the profit table and the price tool's four queue tables. The clone of 09:04 built three of the queue tables otherwise, because it lacked the fetch log, which git holds since commit ca6db9d.
  - **63 have the same lines in other bytes:** 62 packed quarterly tables of the statement files and the packed store of economy series. For 3 of the 62 tables, the unpacked bytes were compared and are equal.
  - **14 differ.** 10 of them differ for the reasons that section 2.3 of the recheck note found: the five statement files deleted here, tables built before companies were left out, and a key built by an earlier version of its program. The other 4 were not compared at 09:53; their differing rows were looked at:
    - **candidate facts of commitments:** 9 rows only in force, all of company 65172 (MESABI TRUST). Rule R8 left that company out on 2026-12-01, after these tables were built at 21:47 on 2026-11-25.
    - **tags in the wide net not chosen:** the same build; for 3 tags, the count of companies in the clone is lower by one, the same company.
    - **states by essential items** (built at 22:49 on 2026-11-25): 416 of the 460 rows only in force are of the companies left out since. The other 44 rows, and the 44 rows only in the clone, show an industry code in force and none in the clone in the 6 rows printed, as for the 44 companies of section 2.3; the 44 company numbers were not matched one by one.
    - **further registrants matched by name:** its count takes in the five quarters 2010q2 to 2011q2, whose tables the clone lacks. For the three names checked, those quarters give exactly the difference: 36, 36 and 214 in force against 10, 10 and 192 in the clone.
  - **Against the clone of 09:04:** 470 tables have the same bytes and 64 the same lines. 3 differ: three of the four queue tables, for the fetch log. 2 are absent there, because step 5-states failed in that clone.
- **Seen, not acted on:** in `Processed data/Statement files joined/further registrants matched by name.tsv`, the column filings_with_this_name counts runs of consecutive value rows of one filing and one name, not filings. For company 4962 it holds 214 for 9 filings (`Ad hoc/2026-12-02 Central pipeline program, tests in clones/count_runs_and_filings_of_further_registrants.py`). No step reads the table as an input.
- **Not tested in a clone:** the program as it stands now (SHA-256 beginning 133fd616). It differs from the tested version in the dry run (the outputs of earlier steps count as written) and in its docstring; tests D01 and D02 cover the change. The steps that send requests were not run.
- **After the tests:**
  - the temporary folders that the test programs left in `/tmp` were deleted;
  - it was checked that no clone held the last copy of a file of this computer and that no run in a clone wrote through a hard link: 0 and 0;
  - the clones were deleted at 11:39 and 12:07, at the student's order of 11:34 (entries 510 and 512).
- **Corrected in this section at 12:11:**
  - the heading named entries 509 and 510, but entry 510 is the order to delete the clones;
  - the tests were 39 when the section was written at 11:04;
  - the row of `--dry-run` did not say that the outputs of earlier steps count as written.

### 19.8 What a copy of the repository needs to run the pipeline (added 2026-12-02 at 13:38 by Claude Opus 5.5; decision record, entries 519 and 520)

Written for the student's order of 13:35:03 (entry 519): “Commit all files necessary for the pipeline to be documented and fully replicable for anyone who clones this repository.” Git holds every program, test, check, record and decision file that the steps of section 19.2 read, among them, since the commit of entry 520, `Processed data/Company profit/Text search/companies by class.tsv` (the classes of the profit text search of 2026-11-25, which no program writes). By the student's rules of entry 498 and of 10:15 on 2026-12-02 (entry 507), git holds no raw source file and no table of the data set. Someone with a copy of the repository therefore has to make the rest:

| What | How | Will it have the same bytes as on the computer that made the data? |
|---|---|---|
| `Keys (never commit)/` with `Keys (never commit)/sec contact header.txt`, `Keys (never commit)/alpha vantage key.txt` and `Keys (never commit)/tiingo auth header.txt` | their own SEC contact (the User-Agent the SEC asks for) and their own keys of Alpha Vantage and Tiingo; read `API rules of the data sources.md` first. Git holds no file of this folder, so a copy has to make the folder itself | — |
| the downloaded files (`Data downloads/`) | `General tools/download_gate.py`, with the address of each file in `Data downloads/Download manifest.md`; or the fetch steps statement-files, statement-files-for-c19 and economy-series (section 19.3). `Data downloads/originals.sha256` lists the SHA-256 of the files used here, so a new download can be compared | The quarterly statement data sets of the SEC are files of past quarters. Files that their sources publish anew (the SEC's company facts and lists of symbols and companies, the economy series, the prices) can differ. The AI has not tested a rebuild from new downloads |
| the 2,013 report texts of 2026-11-26 | `Ad hoc/2026-11-26 Search methods/fetch_remaining_and_write_texts.py` (requests to the SEC) | not tested |
| the outputs of the six readings at the SEC of 2026-12-01 | the fetch steps reading-first-years, reading-option-c, reading-liabilities-again, reading-trial-c, reading-trial-e and reading-trial-g (section 19.3); their picks and orders are in git (commit 0f7856e) | not tested |
| the price files of Tiingo and Alpha Vantage | the program refuses the fetch step prices (the price fetch is closed, entry 431); a copy can be fetched only through `General tools/download_gate.py`, file by file, with the addresses of the manifest. No value of a price provider is in git (the providers' terms; the student's rule). Since 2026-12-02 at 15:56 (section 19.9): the step is refused while `Price collection settings.tsv` says closed, as it does in git; a copy of the repository that opens it there runs the price loop with its own keys | Adjusted prices change after each later split or dividend, and providers can revise past values, so the values can differ. Not tested |
| `Processed data/Values from report text/chosen values.tsv` (the first reading at the SEC of 2026-11-26) | no step writes it; only check K4 of the register check reads it, and that check fails without it (section 19.4) | — |

Then `General tools/run_pipeline.py status` names what is still missing, and `all` builds the tables (section 19.2). With every input of the computer that made the data, a clone rebuilt every table of measures with the same bytes (section 19.7); from new downloads that has not been tried.

### 19.9 Opening the price collection again (added 2026-12-02 at 15:56 by Claude Opus 5.5; decision record, entries 522 and 523)

The student's words (entry 522): “If needed, revise the pipeline so I can "open" price data collection in the future.”

- **Why a change was needed.** Before this change (made on 2026-12-02 and tested at 15:55) the fetch step prices was closed in the code of `General tools/run_pipeline.py` (its kind was "closed"), so opening it meant editing the program. The step also called `General tools/price_collection.py collect` without `--hours`, which that program requires, and every step had the time limit of `--step-timeout` (3600 seconds by default), which would have stopped a loop of more than one hour.
- **The switch: `Price collection settings.tsv`**, in the variant folder. It is a file of collection decisions, which the student's rule of entry 507 lets git hold. Each of its four rows gives a setting, its value, the allowed values, what the value does and who set it:

  | Setting | Value now | What it does |
  |---|---|---|
  | state | closed (set by the student in entry 431) | open: `fetch prices --allow-requests --hours H` runs the price loop; closed: that command is refused with code 7 and sends no request |
  | queue | `Processed data/Price collection/price queue of the keyed draw.tsv` | the queue whose rows the loop fetches, in its order. With the tool's own queue, `Processed data/Price collection/price queue.tsv`, the loop measures its weights and orders that queue anew after every 100 new price files; any other table is passed as `--queue-file` and keeps its order |
  | second provider takes next | yes | Alpha Vantage takes the next current symbols of the queue (`--second-provider-takes-next`) |
  | providers | Tiingo,Alpha Vantage | the providers that the loop asks; each needs its key file, `Keys (never commit)/tiingo auth header.txt` or `Keys (never commit)/alpha vantage key.txt` |

  The values of queue, second provider takes next and providers are those of the last run (2026-12-01 23:14 to 2026-12-02 06:41). That run read a copy of the queue of the keyed draw under a longer name; the two files have the same SHA-256 and the same bytes (compared on 2026-12-02 between 15:44 and 15:55).
- **To open it** (the student's decision): in the row state, write open as the value, and in the column set by who opened it with the entry of the decision record. Check the other three rows, read `API rules of the data sources.md`, and run, for example:

  ```
  python -I -B "General tools/run_pipeline.py" fetch prices --allow-requests --hours 8
  ```

  The steps after a fetch are `run 14-prices 13-price-queue --set-aside` and `check price-queue raw-files-prices columns`; section 18 ran the same two programs by hand. The collection stays open, for any number of such runs, until the row state says closed again.
- **What the program refuses.** Each refusal comes with a message that names the reason and says how to open the collection; none sends a request:
  - an absent or unreadable file, a file without the columns setting and value, a missing or doubled setting, a state other than open or closed, open with an empty column set by, a queue that is not a table (.tsv) inside the variant folder, a rule of the second provider other than yes or no, or a provider other than Tiingo or Alpha Vantage: code 7, and the collection counts as closed;
  - open, without `--allow-requests`: code 7;
  - open, without `--hours` or with a number of hours that is not above 0: code 2;
  - open, with an input absent (the queue, the key file of a provider named, the download gate, the register of companies left out; with the tool's own queue also the inputs of step 13-price-queue): code 2, naming each.
- **The time limit of the loop** is H hours and one hour more, whatever `--step-timeout` says, because the last batch starts before the hours are over and may end after them. Every other step keeps `--step-timeout`.
- **What the change does not do:**
  - It did not change `General tools/price_collection.py`, which, run by hand, did not read the settings file. That changed at 16:13 on 2026-12-02, at the student's answer of 16:08:13 (entry 525); see the next point.
  - It does not rebuild the queue of the keyed draw. That queue was built for the symbols of one eight-hour run (entries 431 and 433). For a longer collection the student may want a new draw first (`General tools/price_draw.py build --symbols N --write --overwrite`), or the tool's own queue.
  - It does not change the providers' limits. They are the price tool's (LIMITS in `General tools/price_collection.py`): at Tiingo 500 new symbols a calendar month, 50 requests an hour and 1,000 a day; at Alpha Vantage 25 requests a day. The loop counts what the run of 2026-12-01 already used in December.
- **The guard in the price tool (added 2026-12-02 at 16:14 by Claude Opus 5.5; decision record, entry 525).** The student's words: “Yes, add the guard”, the answer to the question whether `General tools/price_collection.py` run by hand should also refuse while the settings say closed.
  - The rules by which the settings file is read were moved, without a change of what they do, from `General tools/run_pipeline.py` into `General tools/price_collection_switch.py`, which both programs load. That module imports only the standard library, so the price tool still loads on a system without the module `resource`, which `General tools/run_pipeline.py` needs.
  - `General tools/price_collection.py collect` and `fetch --run` refuse at their start (exit code 2) while the file does not say open, whether they are run by hand or by `General tools/run_pipeline.py`. The refusal names who closed the collection, or what is wrong with the file, and sends no request.
  - The file is read again before every request and during every wait, so a loop that is running stops sending requests once the file no longer says open. Its log ends with "ended | the price collection is closed ...".
  - `fetch` without `--run`, `plan`, `weights` and `queue` send no request and still work; while the collection is closed, `fetch` without `--run` says that `--run` would be refused.
  - Not covered at 16:14: `General tools/download_gate.py` could still fetch a single file of a price provider when a person ran it by hand with the address and key options (section 19.8); it did not read the settings file. That changed at 16:19; see the next point.
- **The guard in the download gate (added 2026-12-02 at 16:22 by Claude Opus 5.5; decision record, entry 527).** The student's words: “Yes, guard the gate”, the answer to the question whether the download gate should also refuse price-provider requests while the collection is closed.
  - Rule 7 of `General tools/download_gate.py`: no request goes to a price provider while `Price collection settings.tsv` does not say open. A price provider is a host of `PRICE_PROVIDER_HOSTS` in `General tools/price_collection_switch.py` (tiingo.com, alphavantage.co) or a subdomain of one. The rule covers every request to those hosts, not only requests for prices: the lists of symbols too, Tiingo's at apimedia.tiingo.com and Alpha Vantage's delisted stocks at www.alphavantage.co (the AI's reading of the answer, entry 527). Both lists are on disk; a copy of the repository that has to fetch them opens the collection in its own copy first.
  - The gate refuses (exit code 2) before any request, the request for the size included, and before a key file is read; the line names the host and says who closed the collection or what is wrong with the settings file. A redirect from another host to a price provider is refused in the same case. Requests to other hosts are not affected.
  - While the file says open, the gate lets both providers be asked, whatever the row providers names; that row tells the price loop which providers to ask.
  - The messages of `General tools/run_pipeline.py` for a missing file of the price providers now say this too.
  - **Narrowed at 16:34 (decision record, entry 529).** The student's words: “No. Only block price information collection and other heavy data collection tasks.” Since then rule 7 covers only requests for price information. The two lists of symbols pass (Tiingo's `supported_tickers.zip` at apimedia.tiingo.com, and Alpha Vantage's `LISTING_STATUS` at www.alphavantage.co; `is_price_list_request` in `General tools/price_collection_switch.py`). Every other request to a provider counts as price information, also a kind not named there, so an unknown kind stays blocked. A request for Alpha Vantage's list still counts against its allowance of 25 requests a day. Heavy downloads of every source are covered by section 19.10.
- **Tested:** `General tools/test_run_pipeline.py` passes 55 tests. 14 are new (R05, Q01 to Q07, S09, C09 to C13) and 2 were changed (R04, C01). Added at 16:14: R06 (the two programs read the file with the same module), so 56 tests pass; `General tools/test_price_collection.py` passes 47 tests, 4 of them new (T44 to T47: closed, absent, closed during a run, the reason given), and with `--plant-error` 1 fails, as planned; `General tools/test_price_draw.py` passes 19 of 19. On the variant folder, `General tools/price_collection.py collect --hours 0` and `fetch --max-requests 1 --run`, each given a gate path that does not exist (so that no request could go out even if the guard failed), were refused with exit code 2, and `Processed data/Price collection/fetch log.tsv` kept its size and time. Added at 16:22: `General tools/test_download_gate.py` passes 71 tests, 16 of them new (T32: which hosts are price providers; T33: closed, absent, another host, open, and redirects), with urllib's opener replaced by a stand-in that records addresses and answers with an error, so that no test request can leave the computer. A scratch copy of the gate without rule 7 fails 4 of them. Asked of the gate with the variant's own settings file, without a request, rule 7 refuses an address of Tiingo and one of Alpha Vantage and lets one of the SEC pass. They run in temporary folders with a made-up settings file and made-up stand-ins of the loop's inputs, the key files among them. The open loop was reached only as a dry run, so no request was sent. With `--plant-error`, 1 test fails, as planned. On the variant folder at 15:55, `fetch prices --allow-requests --hours 1 --dry-run` was refused with code 7, because the file says closed; `status` and `list` print the state of the collection. Changed at 16:34: see section 19.10 for the tests of the narrowed rule 7 and of rule 8.

### 19.10 Heavy collection (added 2026-12-02 at 16:34 by Claude Opus 5.5; decision record, entries 529 to 531)

- **Why.** The student's message of 16:27:58 (entry 529) asked that only price information and "other heavy data collection tasks" be blocked. Asked which tasks are heavy, the student chose “Files over a size bound” (100 MB, decimal: 100,000,000 bytes, from any source) and “Its own settings file” (entry 530).
- **The file.** `Heavy collection settings.tsv`, in the variant folder and in git, has two settings:
  - `state`: open or closed, closed as written. Opening needs who opened it and the entry of the decision record in the column set by.
  - `largest file while closed`: a whole number of bytes, 100000000 as written.
  - An absent or invalid file counts as closed with the bound 100,000,000 bytes. `General tools/price_collection_switch.py` reads the file (`read_heavy_settings`, `heavy_settings`, `heavy_byte_bound`, `heavy_state_text`).
- **Rule 8 of `General tools/download_gate.py`.** While the file does not say open, the gate takes no file larger than the bound, from any host:
  - a file whose stated size is larger is refused after the size request and before the download (exit code 2);
  - a download whose size is not stated (as with `--skip-size-request`) is stopped once more bytes than the bound have arrived; the partial file stays in `Data downloads/_incoming`, and nothing is deleted;
  - the bound only lowers the byte limit `--max-bytes` that the caller passes, never raises it. Unpacking an archive already on disk is not a collection and is not affected.
- **What it blocks, counted in the files the gate had accepted by 2026-12-02.** Of the 16,446 files listed in `Data downloads/Download manifest.md`, 45 are larger than 100,000,000 bytes: 42 of the 194 SEC quarterly financial statement data sets, the SEC company facts (1,429,381,505 bytes), and the 2 SEC notes data sets. The largest of the other 16,401 files is the statement data set `2013q1.zip`, at 99,173,442 bytes. So while heavy collection is closed, the fetch steps statement-files and statement-files-for-c19 of `General tools/run_pipeline.py` get only the quarterly files at or below the bound; the readings of report text (the largest SEC report text accepted so far has 76.21 MB) and the economy series (no file of a source outside the SEC above 37 MB) are not stopped by the bound.
- **In `General tools/run_pipeline.py`.** `list` and `status` print the state of heavy collection under that of the price collection. The messages for missing statement files and for the company facts, and the notes of the two fetch steps of statement files, say that the gate refuses files above the bound while the file is closed.
- **Tested.** `General tools/test_download_gate.py` passes 92 tests, 21 of them new: T34 (11 addresses: which ask for price information), T35 (closed: the two lists pass, a price request is still refused), T36 (absent file; a stated size above the bound refused before the download; a download without a stated size stopped above the bound; a bound above `--max-bytes` changes nothing; open; open with an empty set by; a bound that is not a whole number). During T36 urllib's opener is replaced by a stand-in that serves 801 made-up bytes, so no test request leaves the computer; the real lock file and `Data downloads/Download manifest.md` kept their sizes and times. A scratch copy of the gate whose bound is never applied fails 2 of them (T36.2, T36.3), and a copy with the old rule 7 fails 2 (T35.1, T35.2). `General tools/test_run_pipeline.py` passes 57 tests (R07 new: the variant's own heavy settings file is valid), `General tools/test_price_collection.py` 47. Asked of the gate with the variant's own files, without a request: the two lists pass rule 7, a Tiingo and an Alpha Vantage price address are refused, an SEC address passes, and rule 8 gives the bound 100,000,000 bytes.

## 20. Stage 16: forms of the measures adjusted for non-material changes (added 2026-12-02 at 17:36 by Claude Fable 5.2; decision record, entries 533 and 534)

**Why.** The student's authorization of 16:37:43 on 2026-12-02 (entry 533): “I authorize you to extend or update the pipeline to include sections or modules for resolving all currently known non-material changes so that companies or businesses and economic information values reflect changes to the underlying measured idea or concept. Ideally, changes to exchange rates, accounting rules,  filing terminologies, filing tags, etc. should not affect the numeric representation or model interpretation of any measure. If you believe such a reconciliation is impossible, take note and explain.” A non-material change, in the words of the student's notebook (cell 38), is a change that does "not indicate a real change to the underlying business or economic characteristic that the measure quantifies".

**What a reader must know first.**
- **Nothing was replaced.** The tables of measures of stage 14 are as they were. Stage 16 writes new tables beside them, in `Processed data/Non-material changes/`.
- **Every rule of the stage is the AI's.** The student authorized the stage and has not ruled on its rules. The parameters stand in `Non-material changes settings.tsv`, in git, so that the student can change them without a change of a program.
- **A cell is empty where a form cannot be built,** and a column beside it says why. No zero stands for a value that was not found (the student's ruling of the same message; section 20.6).
- **Counts of this section name their set.** "Training-side rows" are the 104,230 rows of the company table whose company is on the training side of the master split; the table has 130,816 rows on both sides together. Counts that could steer a choice are given for the training side only (the student's rule of entry 144).

### 20.1 The three steps, their tables and their settings

| Step of `General tools/run_pipeline.py` | Program | Reads | Writes |
|---|---|---|---|
| 16-comparatives | `General tools/comparatives_from_reports.py` | the SEC's file of all tagged company facts, one company at a time; the company table | `Processed data/Non-material changes/values of each report for its own year and the year before.tsv.gz`; `Processed data/Non-material changes/lease items of each report.tsv.gz`; `Processed data/Non-material changes/first fiscal year with the tags of an accounting rule.tsv`; `Processed data/Non-material changes/record of the comparatives.json` |
| 16-company-forms | `General tools/resolve_non_material_changes.py companies` | the company table; the table of item values; the three tables of the step before; the BIS's exchange rates and consumer prices; the IMF's consumer prices; the settings | `Processed data/Non-material changes/company measures adjusted for non-material changes.tsv` (one row for each row of the company table, in its order); `Processed data/Non-material changes/columns of the adjusted company table.tsv` (the legend); `Processed data/Non-material changes/record of the adjusted company table.json` |
| 16-economy-forms | `General tools/resolve_non_material_changes.py economies` | the economy table; the consumer prices; the notes of the IMF's World Economic Outlook file; the download manifest; the settings | `Processed data/Non-material changes/economy measures with their periods and changes.tsv` (one row for each row of the economy table, in its order); `Processed data/Non-material changes/record of the economy table with periods and changes.json` |

- **The check:** `python -I -B "General tools/run_pipeline.py" check non-material-changes` runs `Checks/check_non_material_changes.py` (section 20.5).
- **The settings** (`Non-material changes settings.tsv`): base year 2017; share count tolerance 0.005; restatement tolerance 0.005; (until 2026-12-02 at 21:14 also a lease ratio lowest 0.3 and highest 1.5; taken out with the estimate, section 20.8) a single missing month of a price index: interpolate. Each row of the file says what its value does. `python -I -B "General tools/resolve_non_material_changes.py" settings` prints them as read; with a problem in the file nothing is built.
- **Run times on this computer on 2026-12-02:** 16-comparatives 279 seconds, 16-company-forms 124 seconds, 16-economy-forms 5 seconds (the run of 17:27:35 to 17:34:22).
- **Place in the end-to-end run:** the three steps are the last steps of `all`, which had 28 steps then (29 since stage 17, section 22).

### 20.2 What each kind of non-material change gets

The kinds are those of the AI's note of 2026-12-02 on non-material changes (section 4) and of `Measures catalogue.md`, section 6. "Taken out" means that the form does not move when the change happens. "Estimated" means taken out by a rule with an assumption. "Flagged" means that a column marks the row and the number is left as it is.

| # | Kind of change | What stage 16 does | Columns (adjusted company table unless said) |
|---|---|---|---|
| 1 | A company changes its reporting currency | **Flagged**, and **taken out of the change over one year**: the change is taken inside one report, where both years stand in one currency. Levels: see 2 | currency_compared_with_the_row_before; the change columns of 8 |
| 2 | Exchange rates move dollar levels | **Taken out**: every money level in U.S. dollars at ONE rate for all years, the mean of the BIS's twelve monthly average rates of the base year | <level>_usd_at_the_prices_and_rate_of_the_base_year |
| 3 | Inflation | **Taken out**, in the same column: the level at the consumer prices of the base year, by the index of the area that issues the row's currency | the same column; price_index_of_the_currency and the factors beside it |
| 4 | The lease rule of 2019 | **Taken out** where the report tags the amounts: totals without leases. **Marked as absent** the other way: the lease liability of a year before the rule is not estimated (section 20.8; until 2026-12-02 at 21:14 it was estimated). **Flagged** otherwise | rule_leases_on_the_balance_sheet; lease_adjustment; H03_total_liabilities_without_lease_liabilities, C02_total_assets_without_lease_assets, C17_ and C18_ likewise; C09_operating_lease_liability_state; C04_ and C13_..._on_the_basis_before_the_lease_rule |
| 5 | The revenue rule of 2018 | **Flagged**; **taken out of the change over one year** where the company applied the rule to both years of a report | rule_revenue_from_contracts_with_customers; C11_revenue_change_from_the_year_before_in_the_same_report |
| 6 | Other rules (equity investments at fair value, expected credit losses, IFRS 9, IFRS 17, long-duration insurance contracts) | **Flagged**, one column for each rule | rule_equity_investments_at_fair_value_through_profit and four more |
| 7 | A switch between U.S. and international standards | **Flagged**; the change inside one report is taken under one set of standards | standards_of_the_row; standards_compared_with_the_row_before |
| 8 | Restatements | **Taken out of the change over one year**; **flagged** in the row whose report restates | <item>_change_from_the_year_before_in_the_same_report and <item>_real_change_...; values_of_the_year_before_restated_in_this_report |
| 9 | Switches of tags or methods | **Flagged**; the change inside one report uses one tag for both years | items_under_another_tag_or_method_than_the_row_before; pairs_under_two_tags |
| 10 | The length and the end of the fiscal year | **Taken out** of flows and of the ratios of a flow to a balance: per 365 days. A moved year end is **flagged** | days_of_the_period; the adjusted flows; C14_, C15_ and B02_..._per_365_days; fiscal_year_end_compared_with_the_row_before |
| 11 | Share splits | **Taken out** along the chain of reports that restate the count of the year before | <count>_on_the_basis_of_a_later_report; share_count_restated_in_this_report_by; share_count_factor_to_that_basis; share_count_basis_fiscal_year_end |
| 12 | Dividends in price changes | nothing needed: both outcomes are kept (P01, P02) | — |
| 13 | Scales of values read from report text | nothing new: the scale rules of stage 14 | — |
| 14 | Revisions of economy series | **Recorded**: the day each file was downloaded. Every value of one series comes from one file, so no revision lies between two values of a series | fetched_on (economy table with periods) |
| 15 | A new reference year of a real series; units and currencies of economy series | **Taken out** in the change from a year before | kind_of_series; change_from_a_year_before; real_change_from_a_year_before (economy table with periods) |
| 16 | Breaks in debt series | not handled (section 20.4) | — |
| — | The time window of an economy value | **Recorded**: first and last day of each period; for the IMF's yearly debt series the fiscal year where the file states one | period_first_day; period_last_day; period_basis (economy table with periods) |

### 20.3 The rules in detail

**The level at the prices and the rate of the base year (kinds 1, 2, 3, 10).**
- **Formula:** value / mean exchange rate of the base year x price factor; for a value of a period also x 365 / days of the period.
- **Exchange rate:** units of the currency for one U.S. dollar, the mean of the BIS's twelve monthly average rates of the base year. The dollar has the rate 1.
- **Price factor of a value at a date:** index of the base year (the mean of its twelve months) / index of the month of the date.
- **Price factor of a value of a period:** the amount is taken as spread evenly over the days of the period; each month's part is put at the prices of the base year.
- **Which index:** the consumer price index of the area that issues the currency of the value, not of the company's home economy. A number in U.S. dollars loses value with U.S. prices, wherever the company works. The BIS's index is used; where the BIS has none for the area, the IMF's (from 2009). Among the 32 currencies of the rows of the company table, the tenge and the dong get the IMF's index, and the New Taiwan dollar has none.
- **The base year 2017** is the AI's choice. It is the reference year of the chained dollars in the BEA's files on disk (E03, E05, E06). Another base year multiplies every adjusted level of one currency by one factor.
- **A missing month of an index.** The BIS's file marks the U.S. index of October 2025 as missing. By the setting "interpolate", a month without an index between two months that have one gets the geometric mean of the two, and the column price_index_months_interpolated names it in every row that uses it. Only a month of a price index is filled; no value of a company or of an economy measure is.
- **Each level uses the unit and the period of its own item,** as the table of item values states them.

**The change from the year before inside one report (kinds 1, 5, 7, 8, 9).**
- An annual report states the year before beside its own year. `General tools/comparatives_from_reports.py` reads both from the row's own report, by the rules of stage 6 for a row's report (the tags in their order, the equity corrected from the report's own balance sheet, the liabilities calculated).
- **The year before** is the latest fiscal year end of the company that lies 300 to 430 days before the row's and for which the same report states a value.
- **The change** is (this year - the year before) / |the year before|. Flows are put per day of their periods first. It is left empty where the report states no year before, where the year before is 0, and where the two years stand under two tags; the last case is named in pairs_under_two_tags.
- **The real change** puts the year before at the consumer prices of this year (the index of the currency; for a flow the mean index over each period).
- **Restated.** Where the figure of the year before in this report differs from the figure that the row before holds by more than the restatement tolerance, the item is listed with the ratio. Where the two figures stand under two tags, the entry says so, because the difference may then come from the tag.

**The lease rule (kind 4).**
- **The state of a row** comes from the company's own reports: the fiscal year end of its first annual report (by the day filed) that uses a tag of the rule. A company without such a report is "before" the rule in every fiscal year that ends before 2019, and of unknown state after.
- **Without leases.** Before the rule the totals as reported hold no operating lease. Under the rule: total liabilities less the lease liability, total assets less the right-of-use asset, current and non-current liabilities less the two parts, each only where the row's report tags the amount. A part that is not tagged is not taken for zero: its column stays empty, and lease_adjustment says so.
- **[Superseded on 2026-12-02 by section 20.8: no estimate is made any more.]** **With leases, estimated.** Before the rule: the future minimum payments of the note x a lease ratio. The ratio is the company's own (its first lease liability under the rule divided by the minimum payments of the year before), if it lies between the two bounds of the settings; otherwise the median of the training-side companies that have a ratio of their own.
- **Cash from operations.** Under international standards the rule moved the repayment of lease liabilities to the financing cash flows; the column on the basis before the rule subtracts the tagged payments again. Under U.S. standards the column is cash from operations as reported.
- **International standards:** the lease liability holds every lease, also those that were finance leases before the rule, so the totals without leases step down by those at the first year under the rule.

**Share counts (kind 11).**
- A report restates the share count of the year before for a split. The ratio of that restated count to the count that the row before holds is read from the weighted average number of basic shares; if the report has none, from the diluted average, the count of the balance sheet, or the shares issued, in this order.
- A ratio within the share count tolerance of 1 counts as 1 (reports round their counts).
- Each count is multiplied by the product of the later ratios. The adjusted counts of a company then stand on the basis of the last report that the chain reaches; where a report states no count of the year before, the chain ends and the earlier rows keep the basis of the report before the gap.
- A ratio of 1000 or 0.001 is a change of the scale in which a count is tagged (thousands in one report, units in another), not a split. The chain puts those rows on one scale too.

**The accounting rules (kinds 5, 6).** One column for each of seven rules, with the state of the row against the company's first annual report with the tags of the rule. The tags of each rule are a pattern in `General tools/comparatives_from_reports.py` (RULES), chosen by the AI from memory (`SOURCES.md`, S100).

**The economy table with periods (kinds 14, 15, and the time window).**
- **Days:** a year, a quarter or a month as named. For the IMF's yearly debt series the notes of the file name a fiscal year for some areas (section 20.5); period_basis says what the days are.
- **Kind of series:** share of GDP, rate, price index, exchange rate, level at constant prices, level at current prices, or level with prices not classified, read from the unit, the description and the series code that stage 14 writes.
- **Change from a year before:** the same period one year earlier. A difference in percentage points for a share of GDP or a rate; else the relative change. For a level at current prices also the real change, with the consumer price index of the economy.

### 20.4 What cannot be reconciled, and why

1. **Levels across a switch of accounting standards (kind 7).** U.S. and international standards measure several items by different rules. A report under one set states nothing under the other, and no file on disk holds a bridge between the two. So a level before the switch and a level after it cannot be put on one basis. What is left: the flag, and the change inside the first report under the new standards, which states its year before under the new standards too.
2. **Levels across an accounting rule that a company applied from one year on (kinds 5, 6).** A company that adopts a rule without restating the year before shows the effect as one adjustment of its opening balances. The SEC's file of company facts holds only facts without a breakdown, and that adjustment is tagged with a breakdown; so the files on disk hold no figure for the effect of the revenue rule, the credit-loss rule or the fair-value rule on revenue, profit or liabilities. For leases the amounts on the balance sheet are tagged every year and can be taken out; the other rules have no such yearly tag. What is left: the state columns, and the change inside one report, which is free of the rule in every year after the first, and in the first year only where the company restated the year before.
3. **Rows under the lease rule without tagged lease amounts.** 2,324 training-side rows belong to a company that is under the rule by its tags while the row's report tags no lease liability for the year; 7,381 training-side rows end after 2018 and belong to a company without any tag of the rule. For these rows it is not known whether a lease liability is inside the totals, and their columns without leases are empty.
4. **The lease liability before the rule is an estimate, and only for rows with a note.** 23,073 of the 67,422 training-side rows before the rule have future minimum payments and get an estimate; the others have none. The estimate assumes that the ratio of the liability to the minimum payments was the same in earlier years.
5. **A switch of tags whose two tags mean different things (kind 9).** A program cannot know whether two tags stand for one quantity. The flag names the row; the change inside one report uses one tag.
6. **Restatements older than the year before (kind 8).** A report restates one year before for a balance, and the table keeps the figure first made public. A whole series on the basis of the latest report does not exist in the files.
7. **Exchange rates inside a company's own figures (kinds 1, 2).** The adjusted level uses one rate for the reporting currency. A company that reports in U.S. dollars and works in another currency carries exchange-rate movements inside its reported figures; no tagged fact read here states them. Across a change of reporting currency, the levels of the two currencies in dollars of the base year compare only as well as the base year's exchange rate compares the two currencies' buying power.
8. **Inflation and historical cost.** One consumer price index stands for every use of the money. A balance sheet holds assets at the prices of the years in which they were bought; dividing its total by one index does not put those assets at the prices of one year.
9. **Share splits where no report restates.** Where a report states no count of the year before, the chain ends. Where a company does not restate, the split stays in the counts. The comparison with the price files (section 20.5) shows how often.
10. **Revisions of economy series (kind 14).** The tables hold the values as revised by late November 2026. What was first published is on disk only for some series of OECD members (384 files of dated editions, read by no program); for every other series it would need new downloads. Whether a model may see only what was known at the time is a question of the presentation to the models (the AI's plan of 2026-12-02, decision D2).
11. **Breaks in debt series (kind 16).** The BIS's series are those adjusted for breaks. The IMF's World Economic Outlook file and the World Bank's file mark no break at any observation, so a break in them cannot be found from the files.
12. **Levels of economy series across economies.** A level in the currency of an economy, or an index, compares within an economy over time. To compare levels between economies would need purchasing-power rates, which are not on disk. The change from a year before compares across economies.
13. **The table of companies read from report text** (563 rows of 520 companies, both sides together; no company of it has a row in the company table) is not covered by stage 16.
14. **The price outcomes** are not changed. A price change in U.S. dollars holds exchange-rate movements for a company that works in another currency, and inflation over the holding period. Both are part of what an owner in dollars received; whether an outcome in real terms is wanted is the student's decision, because the outcome is one of the decisions reserved for the student.

### 20.5 Counts of the run of 2026-12-02 and checks

**Step 16-comparatives (both sides together; counts of what the reports state).**
- 113,735 of the 130,816 rows of the company table name a report that states a fiscal year end before.
- 2,022,691 values of a row's own year were read; 1,672,241 of them have a value of the year before in the same report; 4,390 of those stand under another tag.

**Step 16-company-forms (training-side rows; 104,230).**
- **Levels:** total assets have an adjusted value in 95,749 rows; 3 rows have a level without an adjusted value (their currency, the New Taiwan dollar, has no price index on disk). 4,429 rows use the interpolated month of the U.S. index.
- **Changes inside one report:** profit in 88,482 rows, total assets in 79,983, revenue in 60,297. 2,908 rows have a pair under two tags. 16,336 rows name an item whose year before was restated.
- **Flags:** another currency than the row before in 215 rows; other standards in 243; an item under another tag or method in 22,958; a fiscal year end that is not a year after the row before in 1,895.
- **Lease rule:** 67,422 rows before the rule; 5,956 in a company's first report under it; 23,471 after; 7,381 without tags and after 2018. Taken out: the liability and the asset in 25,460 rows, the liability alone in 1,643. Not adjusted although under the rule: 2,324.
- **[Superseded on 2026-12-02 by section 20.8: the lease ratio is no longer worked out.]** **Lease ratio:** 2,278 training-side companies have a ratio of their own; its median is 0.776 and its quartiles are 0.660 and 0.919 (the liability in dollars per dollar of minimum payments). 12,242 rows are estimated with a company's own ratio and 10,831 with the median.
- **Share counts:** 5,205 rows restate the count of the row before by a ratio other than 1.

**Step 16-economy-forms.** 200,040 rows of 1,811 series, as in the economy table. By kind: 81,448 rows of a level at constant prices, 40,492 of an exchange rate, 22,868 of a rate, 17,859 of a share of GDP, 16,614 of a level at current prices, 15,752 of a price index, and 5,007 of a level whose prices the texts do not let the program classify. 15,748 rows have a real change. 148 rows have a period that is not the period as named (the IMF's fiscal years, below).

**The first annual reports with the tags of a rule, by calendar year (both sides together; a count of files).** Leases: 3,620 companies in 2019 and 1,258 in 2020, of 7,480. Revenue: 3,056 in 2018 and 1,191 in 2019, of 6,864. Expected credit losses: 465 in 2020, of 1,955; 58 lie before 2020. Equity investments at fair value: 404 in 2018, of 1,391. These years fit the first years of the rules as the AI recalls them. Later years are mostly companies whose first annual report on file is later. The count does not show that the tag patterns catch every company under a rule.

**The IMF's fiscal years.** For 6 of the 64 covered economies the notes of the World Economic Outlook file name a reporting year that is not the calendar year, or a rule of filing: Barbados, Hong Kong, India, Singapore and Thailand (April to March, or October to September), and South Africa (a rule of filing beside January to December). For Barbados and India the file states the rule, and the days are those of the fiscal year. For Hong Kong, Singapore and Thailand it states only the months; the days shown are those of the calendar year, and period_basis says that they may be off by months.

**Checks.**
- **Tests on made-up data:** `General tools/test_comparatives_from_reports.py` 20 of 20; `General tools/test_resolve_non_material_changes.py` 49 of 49; `General tools/test_run_pipeline.py` 59 of 59; `General tools/test_build_measure_tables.py` 71 of 71. With `--plant-error` each of the first two reports one failure, as planned.
- **The check of the tables,** `Checks/check_non_material_changes.py`, works them out anew with its own reading of the BIS's files and loads none of the programs of the stage: 11 of 11 checks pass (run of 17:35 through `General tools/run_pipeline.py check non-material-changes`; both sides together). Worked out anew without a difference: total assets at the prices and the rate of 2017 for 120,160 rows, the profit per 365 days for 128,977 rows, the lease arithmetic of 108,812 rows and of 29,016 estimates, the change of total assets inside one report for 100,479 rows, 104,240 links of the chain of share counts, and 191,059 changes of economy values. With `--plant-error K03` 1 check fails, as planned. The first run of the check, at 17:34, failed K06 for 140 of the 29,016 estimates: the check had allowed too little for the six decimals with which the table writes the lease ratio. The check was corrected; the table was not changed. Its output is kept in `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/`.
- **Share counts against the price files** (`Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/compare_share_restatements_with_price_file_splits.py`; training side only; corrected at 17:43, see the note below): 3,941 pairs of rows that follow each other belong to a training-side company whose price file has a split factor for every month between the two filings. By what the price file shows: **in 3,748 pairs no split;** in 3,600 of them the report restates nothing, in 74 the ratio is a change of the scale of the tagged count (about 1000 or 0.001), in 17 it lies within 2 percent of 1 but outside the share count tolerance, and in 57 it is another ratio. **In 173 pairs a split strictly between the two filings;** in 106 of them the ratio agrees with the split (within 2 percent), in 54 the report restates nothing, in 12 the ratio is another one, and in 1 it is a change of scale. **In 20 pairs a split only in one of the two filing months,** which may lie before the earlier filing or after the later one; they show nothing either way. So the rule finds 106 of the 173 splits that the price files show between two filings. Of the 54 that it misses, 41 belong to companies whose home economy is outside the United States; for such a company a split in the price file may be a change of the number of shares that one depositary share stands for, which does not change the share count (the AI's conjecture; not checked). 586 more pairs could not be compared, because the price file lacks a month. Of the 5,205 training-side rows with a ratio other than 1, the two most frequent ratios are 1000 (441 rows) and 0.001 (428 rows).
  - *Correction of 17:43.* The first form of this point, written at 17:36, said that the rule finds 141 of 207 pairs with a split. The counting program had then two cases that overlapped: a split in a filing month counted as a split, and a ratio of 1 beside it as agreeing. The program now tells three cases apart; its first output is kept beside the new one under a name that says so.

### 20.6 Rules that put a zero where no value was found

The student's ruling of 16:37:43 (entry 533): “If any rules permit or require a zero value to be placed in a cell, row, or column for which a value could not be found by the current pipeline, I declare that such rules are superseded so that models can differentiate between true zero values declared by information sources versus values for which a measure or quantity could not be found, derived, or calculated.” What the AI found in the programs and the helper files, and what it did; the full list with the counts is `Rulings on measures and what followed.md`, section 35.

| Rule | Where | Ever applied to a value on disk | What was done |
|---|---|---|---|
| A missing capital expenditure is set to zero where the company has legitimately no long-lived physical assets | register row C07; `Measures catalogue.md`, 13.2 | no: no program applied it | superseded in the register and the catalogue; the cell stays empty, and the column shows_physical_assets_in_any_filing stands beside it |
| An empty dividend cell of a price file is read as 0, an empty split factor as 1 | `General tools/build_measure_tables.py`, monthly_prices | no: in the 976 files of the two price folders the old and the new reader give the same result | changed: an empty cell is not stated (None), and the cell of the price table would be empty |
| The parts of a bank's approximated split that the report does not tag count as nothing inside the sum (B04) | `General tools/find_item_values.py`, with_the_split_approximated | yes: 3,361 of the 3,989 training-side rows with B04 lack at least one of the two parts (short-term borrowings; long-term debt due within a year) | B04 is unchanged; the new column B04_parts_not_found names the parts, so that a part not found is not taken for a part of zero |
| A dash that stands alone in a column of a statement is read as 0 | `General tools/read_values_from_report_text.py`, tokens_in | yes: of the 5,728 values placed from report text into the company table (both sides together), 231 are 0; in the three readings that feed them, 1,892 of the 2,086 chosen values of 0 are printed as a dash | **not changed.** The AI reads a dash in the item's own column as the report's mark for nil, so as a zero that the source states. The student may rule otherwise; section 35 of the rulings document gives the counts **Changed on 2026-12-02 at 22:40 at the student's order (decision record, entries 564 and 565; section 24): a zero read from a dash is now taken only where a sum of the balance sheet confirms it; otherwise it is a value not found** |

Unchanged, because a column beside the value already says what was not found: the efficiency ratio of banks without a tagged amortization of intangibles (B01_amortization_of_intangibles_taken_out); the profit read from continuing operations where no discontinued operations are tagged (C01_method); current liabilities summed from the lines marked current, a lower bound (C19_how). A zero that is calculated from two stated values, such as non-current liabilities where total and current liabilities are equal, is kept: the ruling names a value that could not be "found, derived, or calculated".

### 20.7 Limits

- The rules were not read against the texts of the accounting standards (`SOURCES.md`, S100).
- The stage was run on the tables of 2026-12-01 and 2026-12-02. After a new build of the company table or the economy table it has to be run again; `General tools/run_pipeline.py all` does that.
- The records of the tables of stage 14 name the hash of `General tools/build_measure_tables.py` as it was when they were built. The price reader of that program changed today; the tables were not built again, because the change gives the same result for every price file on disk.
- The adjusted table has no copy for models yet: no table has (the AI's plan of 2026-12-02).

### 20.8 Changed on 2026-12-02 at the student's order: no estimate of the lease liability (decision record, entries 559 and 562)

- **The order:** “I order you to replace estimates of measures required in the future with features or features with a corresponding flag that marks the measure as absent or unknown, similar to the treatment of measures that could not be calculated or determined by the data pipeline.”
- **Taken out of the adjusted table:** C09_operating_lease_liability_estimated_before_the_rule and H03_total_liabilities_with_operating_leases, each also at the prices and the rate of the base year; lease_estimate; lease_ratio_used. Taken out of the program: the function that worked out a company's lease ratio and the median ratio of the training side. Taken out of `Non-material changes settings.tsv`: the two bounds of the lease ratio; it has four settings now.
- **Put in their place:** the column C09_operating_lease_liability_state. Its states: stated (the row's report or the company table holds a lease liability); absent (the row lies before the lease rule, and a report did not have to state the liability then); unknown (under the rule by the company's tags, and none found for the year); unknown (not known whether the row is under the rule). Nothing is estimated, and an absent or unknown liability is an empty cell, never a zero.
- **What a report before the rule did state** stays in the company table: the future minimum payments under operating leases (C09_future_minimum_operating_lease_payments).
- **Counts on the 104,230 training-side rows:** absent 65,849; stated 28,689; unknown because it is not known whether the row is under the rule 7,368; unknown although under the rule 2,324. The adjusted table has 125 columns (130 before).
- **The totals without leases** (section 20.3) are untouched: they take out amounts that a report tags and estimate nothing.
- **Run:** step 16-company-forms through `General tools/run_pipeline.py` with its earlier outputs set aside into `Processed data/Non-material changes, set aside on 2026-12-02 21.14 before step 16-company-forms of run_pipeline.py/` (the run report: set aside at 21:14, done at 21:16). Rule 9 was kept; nothing was deleted.
- **Tests and check:** `General tools/test_resolve_non_material_changes.py` 49 tests pass. `Checks/check_non_material_changes.py` passes 11 of 11; its K06 now checks, with its own reading of the lease items, that every row has a state, that a row marked as stated holds a liability, and that the table has no column of an estimate.
- **Superseded by this section:** the row of kind 4 in section 20.2 as it read before, the bullet "With leases, estimated" in section 20.3, and the bullet "Lease ratio" in section 20.5.

## 21. Pages kept as extracted text: the release calendars (added 2026-12-02 at 18:51 by Claude Fable 5.2; decision record, entries 539, 541 and 547)

**Not a stage yet.** No step of `General tools/run_pipeline.py` reads these files. They are the sources for the publication delays that the rule "latest known by then" needs (entry 537). The table of delays and everything else of the presentation to models is not built: the student resolves the open questions first (entry 539).

- **What is kept.** 12 text files of 8 sources in `Pages kept as extracted text/`, listed in `Pages kept as extracted text/List of pages kept.tsv` and entered in `SOURCES.md` as S101 to S111: the release calendar of the BIS; the BEA's release schedules of 2025 and 2026; the BLS's schedule for the usual weekly earnings; two pages of the IMF on the World Economic Outlook and its page of the Global Debt Database; the World Bank's list of data updates of the World Development Indicators; the OECD's release dates and three of its news releases of November 2026; one week of Eurostat's release calendar; and the calendar of 2026 of the National Bureau of Statistics of China.
- **How a page is kept.** A page is read in a browser. A script run inside the page builds the lines to keep and computes their SHA-256. `General tools/keep_page_text.py keep` writes the lines with a head (address, time read from the clock, who, how, what was left out) and refuses the text if its SHA-256 differs from the one computed inside the page. The tool sends no request; the download gate is unchanged and still keeps no web page.
- **To check the kept files:** `python -I -B "General tools/keep_page_text.py" verify` hashes every listed file again; a difference is a warning and stops nothing.
- **To repeat a reading:** open the address that the kept file names; the file says which part of the page was kept. A page changes with time (a calendar moves on), so a later reading gives another text; it is kept beside the earlier one, never over it.
- **What was counted from them:** `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/measure_delays_from_the_kept_release_calendars.py` (a one-off program outside the pipeline; its printed output stands beside it) counts, for each source, how many whole months after a period its value is released.
- **Tests:** `General tools/test_keep_page_text.py`, 17 tests on made-up texts; `General tools/run_pipeline.py` finds test programs by their names, so `all` and `check` run it with the others (23 test programs now).
- **Limits.** Every kept file is an excerpt that passed through the AI's reading. The pages show past releases for a few years only. One address answered with the HTTP status 403 and was not read (the World Bank's release notes since January 2025).

**Added 2026-12-02 at 20:32 (decision record, entries 553 and 554): what these pages are for has changed, and there are more of them.** The student ruled that an economy value is aligned with the period that it measures and that a model may read it for that period, whenever it was published (entry 553). So no publication delay decides what a model may read, and the sentence above that calls these pages the sources of such delays no longer holds. They are now the sources of one data point beside a value: the month in which the value of a period was published, entered only where a page states it for that very period; no rhythm is assumed. The folder holds 50 kept files since entry 554 (schedules of the BLS for 2010 to 2026, calendars of China's statistics bureau for 2017 to 2025, ten pages of the BEA's news archive, and two release notes of the World Bank were added; S112 to S115). The folder is in git by the student's order (commits 4b5d739 and 1980f7d); the tool that writes and verifies it is not yet. Nothing of the presentation to models is built.

**Added 2026-12-02 at 20:44 (decision record, entries 557 and 558).** The folder of kept pages holds 55 files: five excerpts of blogs of the IMF were added, which date the updates of its Global Debt Database for the values of 2020 to 2024 (S116; commit 4c949ef).

## 22. Stage 17: the home economy of each row of the company table (added 2026-12-02 at 21:25 by Claude Fable 5.2; decision record, entries 559 and 562)

**The order:** “Work the home economy out for each row if you have the data on disk for it or if working it out does not require many downloads per company. A home economy applies to all rows for which there was no more up-to-date new home economy.”

- **Program and step:** `General tools/home_economy_by_row.py build`, step 17-home-economy of `General tools/run_pipeline.py`, the last step of the end-to-end run, which now has 29 local steps. It downloads nothing and takes about four seconds.
- **Inputs, both on disk:** the company table (for each row its fiscal year end, the day its report was filed and its currency) and the 67 tables of SEC filer labels of stage 1 (2010q1 to 2026q3: for each company and quarter one filing with the country of its business address and the day it was filed).
- **The rule for one row** is the AI's rule of 2026-11-27, moved from a one-off script into the program; the student has not ruled on its parts. A reporting currency other than the U.S. dollar names the economy that issues it (for the euro the country of the address if it is a member of the euro area, else the euro area as a whole). Otherwise the country of the business address counts, unless it is a place where companies are only registered. Otherwise the rule gives nothing.
- **What is new per row:** the currency is the row's own; the address is that of the company's newest label filed on or before the day the row's report was filed. A row filed before the company's first label takes that label, and a column says so.
- **A row for which the rule gives nothing** takes the home economy of the nearest earlier row that has one. A row before the company's first row with one takes that first one, and the column basis says that it comes from a later row. A company without any stays without: the cell is empty, never a guess.
- **Output:** `Processed data/Home economy of each row/home economy of each row.tsv`, one row for each of the 130,816 rows of the company table in its order, and its record. The column home_economy of the company table is left as it is.
- **Counts on the 104,230 training-side rows of 12,190 companies:** 98,834 rows rest on the address, 4,525 on the currency, 535 on currency and address, 126 on the euro without a known member; 13 are carried forward and 183 taken from a later row; 14 have none. 3,356 rows have another home economy than the company table gives their company. 679 companies have more than one home economy over their rows, 11,509 one, 2 none. 152 rows were filed before their company's first label, and 34 rows are of companies without a label.
- **Tests:** `General tools/test_home_economy_by_row.py`, 13 tests on made-up companies and labels; with it the end-to-end run has 24 test programs. `General tools/test_run_pipeline.py` passes 60 tests (R10 is new).
- **Limits.** The labels begin in 2010, so an earlier row can only take the company's first label. A label states where a company has its business address, not where it earns its income. Which economy a currency names, which places count as places of registration and which countries are in the euro area are lists in the program, typed by the AI.

## 23. Stage 18: the fiscal year that each company-month reads (added 2026-12-02 at 22:40 by Claude Fable 5.2; decision record, entries 563 and 565)

**The answer that set the rule:** the box asked "For a price month of June 2019, which fiscal year's company values apply?", and the student answered “Fiscal year 2019” (entry 563). With the student's rule of entries 553 and 561 (information is aligned by the period it is about) this means: a company's month reads the fiscal year that the month lies in, whenever the report on that year was filed. It replaces the rule of entry 539 (the latest fiscal year filed by the end of the month).

- **Program and step:** `General tools/keys_for_models.py build`, step 18-keys of `General tools/run_pipeline.py`, now the last of the 30 local steps of the end-to-end run. It downloads nothing and takes about four seconds.
- **Inputs, all on disk:** the company table (for each row its period start, fiscal year end and day filed), the table of month-end prices of step 14-prices (which company has a price in which month), the home economy of each row of stage 17, and the settings.
- **The rule for one company and month.** A month lies in a fiscal year if the last day of the month is on or after the row's period start and on or before its fiscal year end. If no row covers the month, the month reads the latest fiscal year that ended before it, but only if that year ended at most 24 whole months before the end of the month; otherwise it reads none, and a column gives the reason. If two rows cover the month, the one that ends first is read and the others are counted in a column. A row without a period start is taken to begin on the day after the fiscal year end of a year before.
- **Settings:** `Presentation settings.tsv`, three rows; each says what its value does and who set it. (1) The largest age in months of an earlier fiscal year: 24. (2) A row filed more than 24 months after its fiscal year end: applies. (3) A row with a day filed before its fiscal year end: never applies. A problem in the file stops the build.
- **Output:** `Processed data/Keys for models/fiscal year that each company-month reads.tsv` (14,786,312 bytes), one row for each distinct company and month with a price on either side (a company with two symbols has one row), and `Processed data/Keys for models/record of the keys.json`. Columns: the company, its side, the month and its last day; the fiscal year end that applies and how it applies; the three ages that the student accepted in entry 559 (the months from the fiscal year end to the end of the month, the days from the day the report was filed to the end of the month, the fiscal year end itself) with the day filed; the period start and how it is known; the count of other rows that cover the month; the home economy of that row; a note on that row.
- **The ages are signed.** For a month inside its fiscal year the months from the fiscal year end are zero or below (June 2019 in a fiscal year that ends in December 2019: -6). The days from the day filed are below zero where the report was filed after the end of the month.
- **Counts of the run of 21:58 on 2026-12-02, training side** (713 companies with a price; 80,219 company-months, each a company in a month in which it has a price; months 2009-12 to 2025-11): 69,303 company-months lie in a fiscal year of the company's rows; 2,962 read the latest earlier fiscal year; 7,067 read none because no fiscal year of the company covers the month or ended before it; 887 read none because the latest earlier fiscal year is older than 24 months. Of the 72,265 with a fiscal year: the report was filed after the end of the month for 69,964, by the end of the month for 2,292, and on a day the table does not hold for 9; all 72,265 have a home economy of that row; 1,744 read a row filed more than 24 months after its fiscal year end; for 362 another row covers the month too; for 129 the period start was taken as a year before the end. Both sides together: 893 companies and 101,366 company-months. The run of 22:27 (after the company table was rebuilt, section 24) wrote the same table byte for byte.
- **Whose choices these are.** The student's: the fiscal year a month lies in (entry 563); the number 24 (entries 539 and 559); the three ages (entry 559). The AI's, until the student rules: that 24 months is also the limit for a month that lies in no fiscal year; that a row filed more than 24 months late applies (the student ruled in entry 559 that such rows never apply, under the rule that entry 563 replaced); that a row filed before its fiscal year end never applies; which of two rows that cover a month is read; the signs of the ages. Section 12 of `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md` puts them to the student.
- **A word corrected:** the 83,875 "company-months" of the decision record's entries 540 to 562 are rows of the price table, one for each symbol of a company and month. The distinct training-side company-months are 80,219.
- **Tests:** `General tools/test_keys_for_models.py`, 15 tests (Y01 to Y15) on made-up companies; with a planted error one fails. `General tools/test_run_pipeline.py` passes 61 tests (R11 is new). The end-to-end run has 25 test programs.
- **Limits.** The table is a key, not the data for models: the loader that hands values, masks and ages to a model is not built. A month without a price has no row. The period start of a row is that of its profit in the company table; where it is absent, a year is assumed.

## 24. A dash in a column of a statement: taken as zero only where a sum confirms it (added 2026-12-02 at 22:40 by Claude Fable 5.2; decision record, entries 564 and 565)

**The order:** “If it is possible to infer whether a dash means zero, not applicable to the business, etc., infer the correct treatment agentically, using scripts and code, or both methods. When the meaning of a dash is ambiguous, treat it as a value that is not found or unknown.”

- **Where a dash enters.** `General tools/read_values_from_report_text.py` (tokens_in) reads a dash that stands alone in a row of a statement as the number 0. Stage 14 (`General tools/build_measure_tables.py`) placed such numbers into empty cells of the company table (total assets C02, equity C03, total liabilities H03, current liabilities C17, non-current liabilities C18) and into the table of values from report text. Values tagged in the machine-readable reports are numbers and never a dash.
- **The rule, which is the AI's.** A 0 that the kept text of its row prints as a dash, or whose printing the kept text does not show, is taken as a value only where a sum of the same balance sheet confirms it with values that were not themselves read from a dash. Otherwise it is a value not found: the cell stays empty, and no other value is worked out from it. A zero printed with a digit is a stated zero and is taken as before.
- **The sums.** Total assets are total liabilities plus equity. Total liabilities are current plus non-current liabilities. Liabilities are not negative; so total liabilities are at least a known part of them, total assets are at least an equity above zero, and a part of total liabilities that are zero is zero. A confirmed dash counts as a known zero for the next sum.
- **Known values and tolerance.** Known are the row's own values of stage 6 and the values that the same report prints with digits in the same column. A sum confirms a dash where it gives at most half of the balance sheet's printed unit in size. For the liabilities read again of the table from report text the sums are formed in printed numbers among the rows chosen inside the same balance sheet, for the same year of the column.
- **Three verdicts.** "zero: a sum confirms it"; "not zero by a sum: treated as not found"; "no sum to test it: treated as not found". The program does not tell a dash that means "not applicable to the business" apart from the other dashes without a confirming sum: all of them are treated as not found.
- **The table of every such zero:** `Processed data/Tables of measures/zeros read from a dash in report text, each with its verdict.tsv` (17,940 bytes), written by the steps 14-company-tables and 14-company-tables-with-c19: the company, its side, the table and row concerned, the reading and the report, the year of the column read, how the number is printed, the verdict, the sum that decided, and the kept text of the row.
- **Counts of the build of 22:18 on 2026-12-02, both sides together unless said.** Company table: 54 zeros read from a dash, in 51 of its 130,816 rows; 43 are confirmed by a sum and stay zero, 1 is refuted by a sum, 10 have no sum to test them. Training side: 27 confirmed, 1 refuted, 8 without a sum. Nine rows changed (7 of them on the training side): 24 cells of the five totals are now empty, of which 17 held a 0 and 7 held a value that had been worked out from a 0 read from a dash; beside them only their forms in dollars and the descriptive columns missing, notes, values_calculated, values_read_from_report_text and reports_of_the_values changed. Table of values from report text: of the liabilities read again on 2026-12-01, 15 were zeros read from a dash; 2 are confirmed and stay, 13 are no longer placed (4,818 rows where the table had 4,831).
- **The refuted case** is company 278130, fiscal year end 2010-02-27: the total assets read as 0 stood in the balance sheet of a savings plan inside the report, beside an equity of the row of 303,134,000.
- **Steps run again through `General tools/run_pipeline.py`, each with its earlier outputs set aside:** 14-company-tables-with-c19 at 22:18; 14a-targets, 16-comparatives, 16-company-forms, 17-home-economy and 18-keys from 22:20 to 22:27; 14a-build at 22:27. Compared byte for byte with what was set aside: the three tables of comparatives, the home economy of each row, the table of keys and the table of C19 are the same; the adjusted company table differs in the nine rows; the targets of C19 differ in the cell of current liabilities of two rows.
- **Checks afterwards, all passed:** tables (31 checks), non-material-changes (11), leave-out (no company to add to the list), raw-files (0 entries not verified).
- **Built once more at 22:42 (added at 22:42; decision record, entry 566):** a paragraph was added to the description text of the program after the build of 22:18, so step 14-company-tables-with-c19 was run again; its four tables are byte for byte the same, and the record now names the program as it stands.
- **Tests:** T69 to T76 of `General tools/test_build_measure_tables.py` (79 tests pass): the place of the number taken, how a number is printed, the three verdicts, and both tables.
- **Not done.** (a) 182 further values of the table of values from report text are 0 (138 answered by agents in the spot checks of 2026-11-26, 44 accepted by the two program readers). The tables do not say whether the report prints a dash or a digit for them; they are unchanged. The rows of those reports are on disk as numbered text, so a program could say how each is printed. For 126 of the 182 the item has no sum (revenue, capital expenditure, cash from operations, interest or investment income, net income, physical assets); what a dash means there only a reading of the report can say. (b) The 23 zeros without a sum (10 in the company table, 13 in the table from report text) could be settled by reading their reports; the AI has not read them, and the texts of the reports behind the 10 are not on disk.
- **Limits.** A balance sheet with temporary equity between liabilities and equity makes total assets less equity larger than total liabilities; a dash for total liabilities is then not confirmed although it may be right. The kept text of a row ends after 300 characters; a number beyond that counts as printed in a way that is not known and is treated like a dash.

## 25. The zeros of the text run, and the helper file of dashes not resolved (added 2026-12-02 at 23:55 by Claude Fable 5.2; decision record, entries 567 to 570)

**The orders:** “If you can work through them with scripts, work through them. If not, leave them as a to-do item in the work-in-progress lists or helper files, then go on.” and “If you cannot work through what a dash means, treat it as an unknown value but keep track in an appropriate helper file or new file of which dashes you could not resolve in a token-efficient way.” This section completes point (a) under "Not done" of section 24.

- **What is judged now:** the 182 values of the table of values from report text that are 0 and were answered by an agent or accepted by the two program readers. Stage 14 looks each up in the row of the report that it names, in the report texts of 2026-11-26 on disk (`Ad hoc/2026-11-26 Search methods/run on the remaining reports/texts/`, not in git). Without those texts every such zero counts as printed in a way that is not known and is treated like a dash.
- **How printed:** 27 are written with a digit 0 and stay as stated zeros; 155 are printed as a dash.
- **The sums** are those of section 24, formed among the values of the same company and year, with two additions: the closing line of the balance sheet (total liabilities and equity) equals total assets; physical assets are zero where total assets are zero. Amounts are the levels in units where every value that is not zero has one, else the printed numbers where all state the same scale; values with and without a level are not summed.
- **Verdicts for the 155 dashes, both sides together:** 11 confirmed by a sum and kept as zero (total assets 5, closing line 5, equity 1); 39 without a sum that could be formed (total assets 12, closing line 12, equity 9, physical assets 6); 105 of items that have no sum at all (revenue 50, capital expenditure 25, interest or investment income 12, cash from operations 11, net income 7). Training side: 4, 25 and 73.
- **What happens to a dash that no sum confirms (144 values):** its number is taken out; the row stays in the long table with a note. The period end, the months and the currency recorded with it still date its row of the table of measures from report text; only the value is unknown.
- **The helper file:** `Dashes not resolved.tsv` in the variant folder (36,368 bytes), one line for each dash that was not taken as zero: 168 lines for both sides together, 11 of the company table, 13 of the liabilities read again and 144 of the text run. Columns: company_number, side, table, fiscal_year_end_or_year, column_or_item, reading, report_or_text_row, how_the_number_is_printed, why_not_resolved, row_as_kept. Written by `General tools/build_measure_tables.py unresolved-dashes`, step 14-unresolved-dashes of `General tools/run_pipeline.py`, which runs only by name. It is not in git, because that one step writes it again from the tables (the student's rule of entry 571).
- **Checks:** K32 of `Checks/check_measure_tables.py` compares the helper file with `Processed data/Tables of measures/zeros read from a dash in report text, each with its verdict.tsv`; K33 looks for a zero left in a cell or number of such a dash. 33 checks pass. A failure of K32 after a new build means: run the step 14-unresolved-dashes again.
- **Tests:** T77 to T83 of `General tools/test_build_measure_tables.py` (86 tests pass).
- **Effect on the tables:** the company table is unchanged, so the tables of stages 14a, 16, 17 and 18 stand. In the table of measures from report text 81 of 563 rows changed in the build of 23:02; among them 50 cells of revenue, 25 of capital expenditure, 12 of total assets, 11 of cash from operations, 9 of equity, 7 of net income and 6 of physical assets are now empty.
- **Runs:** built at 23:02 and again at 23:08 on 2026-12-02, each with the outputs before set aside. The first build also dropped the period and the currency of a row whose number was taken out; the second keeps them.
- **Limits.** A dash in a column in which other rows of the same statement print digits is, by convention, a nil amount; the program does not use that, because it cannot test it. Most of the 105 dashes of items without a sum are probably true zeros of companies without the activity; they count as unknown until someone reads the reports. The text run does not record which column of a row it read; a row that prints both a dash and a digit 0 would count as not known (no such row occurred).
