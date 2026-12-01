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
| 14 | **Tables of measures** (company measures, economy measures, price outcomes) | program | `General tools/build_measure_tables.py` (commands companies, prices, economies; tests: `General tools/test_build_measure_tables.py`; check: `Checks/check_measure_tables.py`) | **built and run on 2026-11-27 (entry 401)**; tables in `Processed data/Tables of measures/`. The price table holds the price files that were on disk when it was built: after more prices have come, move the price tables into a folder whose name says that they are superseded and run the command prices again. Not built: P03 to P05 (the share count is not ruled); the IMF's columns of E01 and E02 (no file on disk) |
| 15 | Records | program for the entry and the copies of the student's words; the main session for the text | `General tools/add_log_entry.py`, `General tools/extract_log_evidence.py`, `General tools/check_helper_files.py` | built |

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
