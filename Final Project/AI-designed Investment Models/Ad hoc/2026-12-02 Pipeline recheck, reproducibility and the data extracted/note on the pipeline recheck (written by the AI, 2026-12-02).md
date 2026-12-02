# Pipeline recheck, reproducibility from a clone, the data extracted, and what may skew an analysis

**Written by the AI (Claude Opus 5.5) on 2026-12-02, at the student's request of 08:47 (decision record, entry 500).** This note is the AI's work, not the student's. The questions are the student's. Every rule of counting, every class and every judgement below is the AI's, and the student may correct any of them. The AI recommends nothing here.

Nothing in force was changed: no stage was run on the data of this computer, nothing was fetched, and commit 8b3c9ac was not pushed. The test of a clone ran on throwaway copies of the repository in the AI's scratch folder, outside the repository. Every number comes from a printed output in this folder (section 11 names each), and `Ad hoc/2026-12-02 Pipeline recheck, reproducibility and the data extracted/check_note_numbers.py` computes them again.

**The test side.** Every breakdown of the data by year, kind, economy or size is of the training side; the test side appears only as totals. The student's rule of entry 144 lets no measure done on the test set influence what is done on the training set, so a choice about missing values or outliers should rest on the training-side numbers.

## 0. Short answers

1. **One-time use.** Of the 65 commands of the 31 programs of `General tools/`, 13 made a fixed result once and are not part of a rebuild: the master split and its events, the searches for companies to leave out and the put-back, the keyed draw of the last price fetch, the order of the readings at the SEC, and two text searches of 2026-11-25 and 2026-11-26 (section 1.2). Nine fetch from the network, 29 are run again by every rebuild, and 14 are records of the work or helpers. The programs of `Ad hoc/` are one-offs by design, but some stages rest on them (section 1.2).
2. **Can a clone run the pipeline end to end and reproduce the data? Not as the repository stands.**
   - **What a clone has.** The code and all 19 test programs, which pass. It also has the registers, the master split, and the answers of the agents of the report-text run.
   - **What it lacks.** Every raw file (1,829 on disk here, 12,377 more deleted after use), the keys, and six files that stage 14 needs to place the values of the readings at the SEC of 2026-12-01.
   - **Fetching again.** Most of the raw files come from sources that keep changing, so they would come back with other bytes. The price files would take about two months at the free plans.
   - **Given every input that this computer holds,** a clone rebuilt every table of measures with the same bytes as in force. The tables that differ are tables no measure reads, and each differs for a reason found (section 2.3).
3. **Measures that can be computed.** All 34 measures in use, and the 2 that a rule uses, have values. The 3 price measures P03 to P05 and the 13 measures N01 to N13 are defined but not ruled on, and are not built. How much of each measure exists differs widely (section 3).
4. **Missing data.** On the training side, 23.3% of the cells of 17 company measures are empty. Buybacks are missing in two thirds of the company-years, and purchase obligations in 93%. Prices exist for 893 of the 15,755 covered companies (5.7%). Only 5,309 of 95,186 training company-years of 2010 to 2025 can be paired with a price change over the 12 months after the report was filed.
5. **Skew.** Large effects, in the AI's judgement:
   - **The companies with prices** are not like the covered companies: 52.6% of them are in the United States, against 81.8% of all training companies. They are larger, and fewer of their company-years are losses.
   - **Ratios have very heavy tails:** equity is at or below zero in 21.3% of the training company-years, and 14.9% of the returns on assets lie beyond ±1.
   - *Clarified on 2026-12-02 at 15:57, after the student's rule of entry 522 that each sentence names its sets and scales:* 52.6% is the share in the United States of the 713 training-side companies with prices, and 81.8% that share of all 12,190 training-side companies (N18); of the 180 test-side companies with prices, 52.2% are in the United States (N34). "Beyond ±1" means a return on assets below −1 or above 1 in units of the ratio itself (profit divided by total assets), that is a loss or a profit larger than total assets, not a number of standard deviations: 13,463 of the 90,577 training-side values of 2010 to 2025 (N21).
   - **Values are not missing at random.** A company-year without buybacks is a loss in 64.4% of cases, one with buybacks in 24.7%.
   - **The panel loses companies over time:** 4,649 of 12,190 training companies have no row after 2019.

   Smaller effects: other currencies (5.1% of the rows), values read from report text (about 1%), and calculated values, which are exact sums or differences of other items. Section 4 gives each effect with its numbers.
6. **All the measures** (the student's question of 09:15). No company on either side has all 34 measures in use, and none can: the bank and insurer measures exclude each other, and some economy measures exist only for the United States or only outside it.
   - **All the measures that apply to a company,** by the AI's rule, in at least one company-year of 2010 to 2025 together with a 12-month price change: 12 test and 28 training companies.
   - **Under a looser rule** (without share pay, buybacks, purchase obligations and lease liabilities, which a company may have none of): 96 test and 390 training companies (section 8).
7. **Fitness for the models of cells 36 to 42.**
   - **Fit,** in the AI's judgement, for comparing a few models at horizons of one to twelve months, on the companies with prices (about 650 training and 160 test companies at 12 months), each model scored on the same test rows.
   - **Less fit** at three to five years and for models that need many measures at once.
   - **Not fit** for conclusions about all covered companies, for claims about forecasts of later months, or for data said to be adjusted for rules of accounting (section 9).
8. **Companies with prices and every measure that applies to them** (the student's rules of 09:44). The count asks for every year of the company's life within 2010 to 2025, and lets financial companies lack the measures that do not apply to them.
   - **Test side:** 39 of the 180 companies with prices.
   - **Training side:** 180 of the 713 companies with prices.

   Single changes of the rules move these numbers to between 0 and 210 (section 10).


## 1. The pipeline as it stands

### 1.1 The stages, in the order a rebuild from the raw files would run them

No helper file holds an order from the raw files to the tables in force. Each rerun order in `Data collection pipeline.md` (sections 9.3, 11.4, 14.2, 15.3, 16.2 and 17.2) begins from tables already on disk. The AI put the following order together from those sections and the programs' own inputs. It is the order of the command rebuild of `Ad hoc/2026-12-02 Pipeline recheck, reproducibility and the data extracted/clone_test.py`. No step of it fetches.

| Step | Stage | Program and command | Reads (besides the outputs of earlier steps) |
|---|---|---|---|
| 1 | 1 | `General tools/build_company_list.py` labels, companies, key | the SEC's full index and statement files, its list of symbols, Alpha Vantage's list of delisted stocks, the register of companies left out |
| 2 | 3 | `General tools/collection_coverage.py build` | tables of `Ad hoc/` of 2026-11-27 (in git), the report-text run (in git), the IMF files, the register |
| 3 | 5 | `General tools/find_commitment_facts.py`, `General tools/choose_commitment_tags.py`, `General tools/find_essential_items.py`, `General tools/find_revenue.py`, `General tools/find_physical_assets_and_capex.py`, `General tools/sort_companies_by_essential_items.py` | the SEC's file of all tagged company facts |
| 4 | 4 | `General tools/find_company_profit.py` | the same file |
| 5 | 6 | `General tools/find_item_values.py` | the same file, the BIS's exchange rates |
| 6 | 6b | `General tools/find_companies_to_leave_out.py find` (a search, no change) | a superseded list of companies that only this computer holds (section 1.3) |
| 7 | — | `General tools/find_scales_in_report_text.py --write` | the report texts of 2026-11-26 (not in git) |
| 8 | 14 | `General tools/build_measure_tables.py` extract, economies, columns, companies | the economy files; the readings at the SEC of 2026-12-01, the table that names them and their tables of picks (none of them in git) |
| 9 | 5, 14a | for each statement file: `General tools/extract_from_statement_files.py extract` and `General tools/current_liabilities_from_balance_sheet_lines.py extract`; then `General tools/join_statement_files.py`, and `targets` and `build` of the second | the SEC's quarterly statement files |
| 10 | 14 | `General tools/build_measure_tables.py companies` again (to place C19), then `prices` | the price files |
| 11 | 13 | `General tools/price_collection.py queue` | describes what is still to fetch; the price fetch is over (entry 431) |

The readings at the SEC (`General tools/read_values_from_report_text.py run`), the price fetch, the fetch of economy series and of statement files are fetches, and are not in this order.

### 1.2 One-time use

`Ad hoc/2026-12-02 Pipeline recheck, reproducibility and the data extracted/inventory_of_the_pipeline.py programs` sorts every command of the 31 programs of `General tools/` (tests left out). Each use is the AI's judgement and comes with its reason in the program. The count is 29 run again by a rebuild, 9 fetch, 13 one-time, 3 records of the work and 11 library or helper.

The 13 commands of one-time use:

| Program | Command | Why one-time |
|---|---|---|
| `General tools/split_tool.py` | make, take-out, put-back | the master split was made once and is never made again (the student's rule); its events are recorded in git (`Data splits/`) |
| `General tools/find_companies_to_leave_out.py` | find, review, put-back | the searches under rules R1 to R8 and the put-back of 292 companies at 12:58 on 2026-12-01; their result is the register in git. The command take-out, which applies the register, is part of a rebuild |
| `General tools/price_draw.py` | build, capacity | the keyed draw of 13:40 on 2026-11-30, which ordered the last price fetch (a copy is in git), and the count of what the run of 2026-12-01 could fetch |
| `General tools/order_by_information_gain.py` | order | the order of the readings at the SEC of 2026-12-01 |
| `General tools/search_filing_text_for_profit.py` | pick, search | the profit text search of 2026-11-25 and 2026-11-26 (its command run fetched, and counts as a fetch) |
| `General tools/search_filing_text_for_commitments.py` | search, recall | a search of report texts for commitments, and its measure on known cases |

**The programs of `Ad hoc/`.** These 154 programs in 29 folders are one-offs by the rule of the folder guide. But some stages rest on them:
- **Stage 3.** The tables that the coverage reads were written on 2026-11-27 by `Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/scope_of_collection.py` and `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/economy_sources.py`.
- **Stages 7 to 10.** These are programs of `Ad hoc/2026-11-26 Search methods/`.
- **Two general tools load a program of `Ad hoc/` as code.** `General tools/collection_coverage.py` loads `Ad hoc/2026-11-30 IMF data for the gaps of the economies/imf_coverage.py`. `General tools/price_collection.py` loads `Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/scope_of_collection.py`.

All of these programs and the tables they wrote are in git.

### 1.3 What the check of the code found

- **No dead code.** Of the 469 functions at the top level of the programs of `General tools/`, none has a name that stands nowhere else (command unused of the inventory program). This test goes by name, so it cannot tell a call from a mention in a comment.
- **The tests pass in a clone.** All 19 test programs end without a failure in a fresh clone (section 2.1).
- **Four tables in force were built by an earlier version of their program** (command records of the inventory program):
  - the key from symbols to companies (2026-11-25);
  - the commitment tags (2026-11-25);
  - the essential items (2026-11-25);
  - the store of economy series and the economy tables (2026-11-30).

  The list of companies, the profit table, the item values, the company tables and the price tables were built by the code now in HEAD. The coverage and C19 record no code hash. A rebuild with the code in HEAD may therefore give other bytes for the four, and section 2.3 shows whether it does.
- **Inputs that only this computer holds:**
  - Stage 14 places the readings at the SEC through `Processed data/Values from report text/readings for the company table.tsv`, a five-row table that no program writes. That table names five tables of picks in `Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/`. None of the six is in git (section 5).
  - The search of stage 6b (find, review) reads by default a superseded company list in `Processed data/Company list/`.
  - `General tools/order_by_information_gain.py` reads a queue file whose name is written in its code.
  - Stage 5's states by essential items reads a table of the profit text search of 2026-11-25 that no program writes (2.3).
- **Programs that do not stop when an input is absent.**
  - In a clone without raw files, stage 1 ended without an error and wrote a list of 0 companies.
  - Stage 14 places no reading when the table of readings is absent; its own text says "An absent table gives nothing". It skips a reading whose picks are absent with a note in its record, without stopping.
- **Programs that the pipeline document does not name:**
  - `General tools/find_commitment_facts.py` and `General tools/choose_commitment_tags.py`, which write the commitment tags that stages 6 and 6b read;
  - `General tools/extract_from_statement_files.py` and `General tools/join_statement_files.py`, the statement-file path of stage 5;
  - the two text searches.

  The pipeline document names each of them 0 times; `File index.md` and the measures register do name them.

## 2. Can a clone reproduce the data on this computer?

### 2.1 What a clone holds

`Ad hoc/2026-12-02 Pipeline recheck, reproducibility and the data extracted/clone_test.py` (command make) made a shallow clone of HEAD (commit 8b3c9ac, 8,413 files) in the AI's scratch folder; the command bare of the same program looked at it:
- **Present:** the code; the registers (`Measures register.tsv`, `Companies left out of the collection.tsv`, `Corrections to values from report text.tsv`); the master split (`Data splits/`); the requests, answers and accepted values of the report-text run, among them the 1,013 answers of agents; the tables of `Ad hoc/` that the coverage and stage 14 read.
- **Absent:**
  - every raw file of `Data downloads/` but its three records;
  - the 2,013 report texts;
  - all of `Processed data/`, including the readings at the SEC of 2026-12-01 and their table;
  - the tables of picks;
  - `Keys (never commit)/`.
- **Tests:** 19 of 19 test programs end without a failure.
- **Stage 1 in the bare clone:** it ends with exit 0 and writes a company list of 0 rows.

### 2.2 The raw files, and what fetching them again would take

From `Ad hoc/2026-12-02 Pipeline recheck, reproducibility and the data extracted/trace_the_raw_inputs.py`:

- **The manifest** has 16,446 rows for 14,206 different files. The download gate fetched all of them, each with its address and SHA-256, between 2026-11-25 15:08 and 2026-12-02 06:41. Eleven files of the Philippine Statistics Authority were downloaded by the student in their own browser, which no program can repeat, and copied in by the AI.
- **On disk and deleted:** 1,829 files are on disk now; 12,377 were deleted after use, 12,358 of them filings of the SEC. The report texts and the readings were written from those filings.
- **Archival and changing sources.** The AI sorts each source by whether it changes the file after the day of the fetch:
  - archival: SEC filings, quarterly statement files, full index of past quarters; 274 of the files on disk;
  - changing: the SEC's file of tagged facts (rebuilt every night), its lists of companies, the price providers, the economy sources; 1,555 of the files on disk.

  A file of a changing source, fetched again, comes back with other bytes, and the tables built from it can differ. The manifest's SHA-256 shows that a file differs, but cannot bring back its old bytes.
- **The tables in force rest on:**
  - 968 price files (894 of Tiingo, 74 of Alpha Vantage), fetched from 2026-11-25 to 2026-12-02;
  - 37 raw files of the economy store;
  - the file of tagged facts fetched at 19:56 on 2026-11-25;
  - 62 quarterly statement files.

  Stage 5's statement extracts in force cover 67 quarters; 5 of their statement files are deleted.
- **What a person needs to fetch again:**
  - **SEC:** a contact of their own as User-Agent; the SEC allows at most 10 requests a second, and the gate keeps 3 seconds or more between fetches.
  - **Tiingo:** a key of their own; its free plan allows 500 different symbols a month, so the 894 files take two months.
  - **Alpha Vantage:** a key of their own; at the project's 25 requests a day, 74 files take three days.
  - **The 11 Philippine files:** a hand download in a browser.


### 2.3 The same raw files given to a clone: the rebuild

**What the clone was given.** the command give of the same program linked into a second clone, by hard links:
- the 1,830 downloaded files on this computer;
- the 1,869 report texts of the text run of 2026-11-26, and the five tables of picks and orders;
- the outputs of the readings at the SEC of 2026-12-01 and the table that names them (22 files).

A first try with symbolic links failed at stage 3, for a reason of the test, not of the pipeline: the coverage program resolved a raw file's path to this computer's folder. Its outputs are kept in `Ad hoc/2026-12-02 Pipeline recheck, reproducibility and the data extracted/superseded runs/`.

**The run.** the command rebuild of the same program ran the 148 steps of the order of 1.1 (the 62 statement files make 124 of them) from 09:04 to 09:53. Then the command compare compared 32 of the clone's tables with the tables in force.

**147 of the 148 steps ended without an error.** The one that failed is stage 5's states by essential items (`General tools/sort_companies_by_essential_items.py`). It reads `Processed data/Company profit/Text search/companies by class.tsv`, which no program in the repository writes. That table was made on 2026-11-25 from three parts:
- the printed output of `Ad hoc/2026-11-25 Profit search/classify_text_search_results.py`;
- the results of the profit text search, which are not in git;
- the AI's reading of 128 reports (`Ad hoc/2026-11-25 Profit search/judgements after reading.tsv`, in git).

**19 of the 32 tables came out with the same bytes as in force.** They include every table of measures:
- the company table by fiscal year;
- the two tables of report text;
- the four economy tables;
- the price table and its table of files;
- the two tables of C19.

The item values, the profit table, the coverage and the commitment tags also came out the same. The other 13 differ, each for a reason found by looking at the differing rows:

| Table | Difference | Reason |
|---|---|---|
| list of companies | 60 rows | the five statement files deleted here (2010q2 to 2011q2) held the only label of 44 companies, which in the clone get no industry code, division, country or size; 16 more name an earlier quarter of their label |
| companies and profit (a summary) | 44 rows | the industry division of the same 44 companies |
| key from symbols to companies | 14 rows only in force | built on 2026-11-25 by an earlier version of its program; the 14 rows are of companies that rule R7 left out later |
| tag catalogue of commitments | 182 rows | built on 2026-11-25 on the list before 416 companies were left out (its counts of companies per tag) |
| essential items; revenue; physical assets and capital expenditure | 460, 9 and 53 rows only in force | built on 2026-11-25: rows of the 416 companies left out since, and the industry codes of the 44 |
| states by essential items | not rebuilt | the step that failed |
| scales of values read from report text | 2,460 rows only in force | written at 17:35 on 2026-12-01, minutes before rule R7 left out the 406 companies to which all 2,460 rows belong |
| the two joined statement tables | 490 and 17,361 rows only in force; 74 and 16,875 only in the clone | built from 67 statement files on the earlier list; the clone has 62 and the list without the 416 companies |
| store of economy series | same rows, other bytes | the header of the packed file |
| the price tool's queue | 5,894 rows | the clone has no fetch log of the price tool, so the tool cannot know which symbols the second provider gave up |

**So, given the same inputs, the code in HEAD builds every measure in force again, value for value.** What differs lies in tables that no table of measures reads. Of those differences, one input matters for a reader of the list of companies: the five statement files deleted here, which change the industry codes of 44 companies.

### 2.4 What stands between a clone and the tables in force

1. **The raw files.** None is in git. A person must fetch again the 1,829 files on disk here and those deleted after use:
   - **Archival files** (SEC filings, statement files, full index) should come back with the same bytes.
   - **Changing files** (the file of tagged facts, the lists of symbols, the price files, the economy files) come back with other bytes, so the tables would differ by what their sources changed after 2026-11-25 to 2026-12-02.
2. **Keys and a contact** of the person's own, and a hand download of the 11 Philippine files (2.2).
3. **The readings at the SEC of 2026-12-01** (5,002 reports). Their outputs, the table that names them and its five tables of picks and orders are not in git (section 5). Without them, a clone's company table lacks 5,728 values in 1,741 company-years, and its table of report text lacks 658 liabilities of 406 companies.
4. **The report texts of 2026-11-26** (1,869 read by the scales program; 580 MB with the others). They are not in git. They can be written again by fetching their archival reports with `Ad hoc/2026-11-26 Search methods/fetch_remaining_and_write_texts.py`; this was not tested here.
5. **The profit text search's table of classes,** which no program writes. Without it, stage 5's states table cannot be rebuilt; no table of measures reads it.
6. **The price tool's fetch log.** Without it the price tool's queue differs; no table of measures reads it.
7. **An order from the raw files to the tables.** None is written down. The order of 1.1 worked in the clone.
8. **No warning on a missing input** (1.3). A clone that lacks one input gets an empty or a shorter table without an error.

**The answer to the student's question:**
- **From the repository alone:** no.
- **With every input that this computer holds:** yes for every table of measures, value for value.
- **With the raw files fetched again today:** the tables would differ wherever a source has changed since the fetch.


## 3. The data extracted

### 3.1 Which measures exist

`Measures register.tsv` has 58 rows: 34 measures in use, 2 used by a rule (C11 revenue, C12 physical assets), 16 defined and not ruled on, 2 helpers and 4 dropped.
- **Measures with values.** All 34 in use and the 2 used by a rule have values in the tables in force, in very different amounts (3.2 to 3.5).
- **Measures not built:**
  - P03 to P05 (market value and two price-per-profit measures), because the share count is not ruled on;
  - N01 to N13.

The company table holds 130,816 company-years (one company and one fiscal year end each): 104,230 on the training side, of 12,190 companies, and 26,586 on the test side.

### 3.2 Company measures: how many company-years have a value

Counted by `Ad hoc/2026-12-02 Pipeline recheck, reproducibility and the data extracted/count_the_measures_and_what_is_missing.py`. A measure is present when its column is filled; C09 (four kinds of lease liability) and C10 (five share counts) when any of their columns is. Bank measures are counted over the rows of banks and lenders, I01 over the rows of insurers.

**An empty cell does not tell whether the company had none of the item, or whether the pipeline did not find it.** This matters most for buybacks, purchase obligations and leases, which many companies do not have.

| Measure | Training: rows with a value | Test: rows with a value | Training companies with a value in some year |
|---|---|---|---|
| C01 net income | 98.6% | 98.8% | 12,190 |
| C02 total assets | 91.9% | 91.8% | 12,164 |
| C03 equity | 98.7% | 98.9% | 12,163 |
| C04 cash from operations | 94.5% | 94.5% | 12,081 |
| C05 share pay | 71.0% | 72.8% | 9,124 |
| C06 buybacks | 33.8% | 34.3% | 5,155 |
| C07 capital expenditure | 75.8% | 76.5% | 9,690 |
| C08 purchase obligations | 7.2% | 7.5% | 1,598 |
| C09 lease liabilities | 48.5% | 49.3% | 7,790 |
| C10 number of shares | 91.3% | 91.2% | 11,668 |
| C11 revenue (used by a rule) | 71.3% | 72.2% | 9,410 |
| C12 physical assets (used by a rule) | 76.4% | 76.9% | 10,072 |
| C13 free cash flow | 75.7% | 76.4% | 9,679 |
| C14 return on assets | 89.9% | 90.1% | 12,103 |
| C15 return on equity | 97.5% | 97.9% | 12,159 |
| C16 equity against total assets | 90.5% | 90.7% | 12,088 |
| C17 current liabilities | 73.4% | 73.2% | 10,074 |
| C18 non-current liabilities | 73.2% | 73.0% | 10,064 |
| C19 current liabilities from the lines of the balance sheet | 1.3% | 1.3% | 546 |
| H03 total liabilities | 92.1% | 91.9% | 12,170 |
| B01 efficiency ratio (of bank rows) | 73.2% | 72.2% | 736 |
| B02 net interest income against total assets (of bank rows) | 75.9% | 76.5% | 813 |
| B03 deposits against total assets (of bank rows) | 68.9% | 70.3% | 793 |
| B04 liabilities due within a year, approximated (of bank rows) | 42.5% | 44.7% | 559 |
| B05 liabilities due after a year, approximated (of bank rows) | 42.5% | 44.7% | 559 |
| I01 claims against premiums (of insurer rows) | 62.8% | 63.4% | 130 |

**Missing cells, in sum.** Take the 17 company measures that are counted over all rows (C01 to C10, C13 to C18, H03; not C11, C12 or C19). Of their 1,771,910 cells on the training side, 413,272 are empty (23.3%).

**C19** is meant only for the 2,355 company-years whose report tags current assets but no total of current liabilities, so its 1.3% is not a gap.

### 3.3 Where values are missing (training side, years of accrual 2010 to 2025: 95,186 company-years)

- **By year.** The core items are nearly complete in every year: C01 99.2% to 99.8%, C03 98.3% to 99.6%. Share pay, buybacks and revenue fill up over time: C05 from 65.3% (2010) to 78.3% (2025), C06 from 27.3% to 40.5%, C11 from 63.7% to 79.2%.
- **By kind.**
  - Banks and lenders have current liabilities in 12.3% of their rows, insurers in 20.3%; their balance sheets have no current section.
  - The 737 rows of companies without an industry code lack nearly everything beyond profit, equity and total assets: C05 4.2%, C07 1.5%, C17 1.2%.
- **By economy.** Companies outside the United States have share pay less often (61.4% against 72.8%), buybacks less often (20.1% against 36.3%), and current liabilities more often (81.5% against 72.0%).
- **By size** (fifths of total assets in U.S. dollars within each year). From the smallest fifth to the largest:
  - buybacks rise from 3.5% to 63.6%;
  - capital expenditure from 40.4% to 88.7%;
  - share pay from 44.1% to 83.8%;
  - current liabilities fall from 89.8% to 65.2%, as the banks are large.
- **Complete company-years:**
  - C01 to C04: 90,221 (94.8%);
  - C13 to C16: 71,842 (75.5%);
  - the twelve measures C01 to C04, C07, C13 to C16, H03, C17 and C18: 59,132 (62.1%).
- **Length of the panels.** 7,652 of the 12,190 training companies have a return on assets in 5 or more of the years 2010 to 2025.

### 3.4 Economy measures

**Home economies with a value:**

| Measure | Home economies |
|---|---|
| E01 government debt | 64 |
| E02 private debt | 64 |
| E03 real disposable income | 1 (the United States) |
| E04 household income outside the United States | 26 |
| E05 output | 58 |
| E06 consumer spending by category | 1 |
| E07 real wages | 1 |

- **For training company-years of 2010 to 2025,** the share whose home economy has the measure in the company-year's year is:

  | Measure | Share |
  |---|---|
  | E01 | 100.0% |
  | E02 | 100.0% |
  | E03 | 84.2% |
  | E04 | 92.1% |
  | E05 | 99.6% |
  | E06 | 84.2% |
  | E07 | 84.2% |

  E03, E06 and E07 are U.S. measures, and 84.2% of those company-years are of U.S. companies.
- **E08,** the link from a company to its home economy, is filled in every row.
- **Mixed frequencies and sources.** The measures come by the month, the quarter or the year, and E05 comes from the IMF, the OECD (as DBnomics holds it) or the BEA, depending on the economy.
- **Stand-ins.** The table also holds 21 columns of stand-ins (exchange rates, consumer prices, policy rates), present for every home economy.

### 3.5 Prices

The price table holds 105,901 company-months: 84,160 on the training side, 21,741 on the test side.
- **Companies.** It covers 893 companies, 713 of them on the training side: 5.7% of the 15,755 covered companies.
- **Rows with a price change:**

  | Horizon | P02 (with dividends) | P01 (without dividends) |
  |---|---|---|
  | 1 month | 99.8% | — |
  | 12 months | 90.0% | 81.4% |
  | 60 months | 53.9% | 48.6% |

  P01 needs a split factor, which Alpha Vantage's files lack and 10 Tiingo pairs fail.
- **Pairing with the company measures.** The training companies with prices have 6,824 company-years in 2010 to 2025. Of these, 5,309 have a price change over the 12 months from the month the report was filed, and 5,334 from the month of the fiscal year end. All training company-years of those years number 95,186.

### 3.6 Values read from report text

The table of the companies read from report text has 563 company-years of 520 companies (443 on the training side, 120 on the test side).
- **Measures.** Net income stands in 520 rows, return on assets in 472.
- **Scales.** In 560 rows every scale is known, in 2 rows some are, and 1 row stands as printed.
- **Single values.** Of the 4,831 values, 3,143 are in thousands, 1,350 in units and 335 in millions; 3 have no stated scale.
- **R7 and C19.** Rule R7 took out the 407 companies whose measure values have no scale that the files on disk establish. C19 adds a value to 1,694 company-years, 1,343 of them on the training side.


## 4. What may skew an analysis, and how much

Measured by `Ad hoc/2026-12-02 Pipeline recheck, reproducibility and the data extracted/measure_what_may_skew_analyses.py` (training side; years of accrual 2010 to 2025 unless said otherwise). Each effect is a property of the data; how an analysis takes it into account is the student's choice.

### 4.1 Who has prices (the largest effect on any analysis of price changes)

- **Against all training companies.** The 713 training companies with prices differ from all 12,190 training companies:

  | | With prices | All training companies |
  |---|---|---|
  | in the United States | 52.6% | 81.8% |
  | from tier B economies | 18.7% | 5.0% |
  | of other finance | 7.7% | 13.8% |

  The total variation distance of the mix of home economies is 0.292 (0 is the same mix, 1 no overlap).
- **Against the companies with a symbol** in the price provider's list (6,777 on the training side), the 725 with prices on disk show the same picture:

  | | With prices on disk | All with a symbol |
  |---|---|---|
  | in the United States | 52.7% | 81.0% |
  | below 10 million dollars | 16.8% | 9.0% |
  | 100 million to 1 billion dollars | 28.4% | 32.8% |
- **Their fundamentals differ too:**

  | | With prices | Without prices |
  |---|---|---|
  | company-years that are losses | 43.0% | 51.3% |
  | median of the latest total assets | 627 million dollars | 183 million dollars |
  | median return on assets | 0.0091 | −0.0011 |
- **Why.** The order of the fetch aimed at a spread over home economies, industries, sizes, kinds, listings and the fifths of four measures, not at a random sample:
  - **the price tool's own queue** until 13:24 on 2026-11-30, which chose without chance and gave the 382 companies that had prices when the keyed draw was built;
  - **then the keyed draw,** whose chance for each company is recorded in git (`Ad hoc/2026-11-30 Keyed draw for the last price fetch/queue of the keyed draw as written at 13.40 on 2026-11-30 (copy; the folder of processed data is not in git).tsv`, column chance_at_the_symbols_planned).
- **Effect.** Averages, rates and fitted relations taken over the companies with prices describe a mix in which non-U.S. companies have 2.6 times their share among the training companies. The pairing of 3.5 leaves 5,309 training company-years for a price change over 12 months, and the 60-month changes start no later than 2020-12. The AI judges this the largest effect for any analysis of price changes.

### 4.2 Heavy tails and ratios with a small or negative denominator

- **Equity at or below zero** in 20,265 of the 95,186 training company-years (21.3%). Return on equity is filled in 20,128 of them, and a loss over a negative equity gives a positive return on equity.
- **Equity against total assets** is below zero in 17,964 rows; its lowest hundredth lies below −356.
- **Return on assets** has a median of about 0. Its lowest twentieth lies below −8.5 and its lowest hundredth below −175, and 13,463 of its 90,577 values (14.9%) lie beyond −1 or 1.
- **Return on equity:** 16,532 of 93,934 values (17.6%) lie beyond −1 or 1, and 2,315 beyond −10 or 10.
- **The AI's reading of the cause:** many filers are very small or insolvent companies whose losses are many times their total assets.
- **Effect.** A mean, a variance or a least-squares fit of these ratios is driven by the company-years in their tails (the 13,463 returns on assets beyond −1 or 1 and the hundredth below −175). A story with a normal distribution would give them very low scores. Medians, ranks and bounded transforms are much less affected.

### 4.3 Values are not missing at random

- **Buybacks.** Company-years without buybacks are losses in 64.4% of cases, those with buybacks in 24.7%.
- **Capital expenditure:** 69.1% against 45.6%.
- **Share pay:** 58.0% against 48.1%.
- **Current liabilities:** the other way, 32.2% without against 56.0% with. The AI's reading, not measured here: banks and insurers, which mostly lack current liabilities (3.3), make losses less often.
- **Size.** The size gradient of 3.3 says the same.
- **Effect.**
  - Dropping every company-year with an empty cell keeps the larger and more profitable companies: 62.1% of the company-years stay for the twelve measures of 3.3.
  - Filling an empty buyback with zero is right where the company bought none and wrong where the pipeline did not find it, and the table cannot tell the two apart.

### 4.4 Comparability across companies

- **Kinds.** The training side has 9,234 company-years of banks and lenders, 2,192 of insurers, 11,223 of other finance and 737 without an industry code. Their balance sheets differ: banks have no current section, so current liabilities and the ratios built on total assets mean different things for them.
- **Accounting.**
  - Profit under international standards in 4,749 training company-years, profit including minority owners in 5,914, profit to common shareholders in 1,754.
  - Calculated profit in 139 company-years.
- **Calculated items.** Non-current liabilities are total less current liabilities in 77.9% of their values, and total liabilities are calculated in 18.2% of theirs. They add no information beyond their inputs and carry their errors.
- **Values read from report text:** 1.4% of total assets and 1.2% of current liabilities in the company table, besides the 563 company-years of 3.6.
- **C19** is a lower bound in 665 of its 1,694 company-years (both sides).

### 4.5 Units and currencies

- **Currencies.** 5,284 training company-years (5.1%) are in another currency than the U.S. dollar.
- **Ratios** are taken within one currency, so the currency does not change them.
- **Dollar levels** use the BIS's exchange rates, so the change of a dollar level over time mixes the company's change with the exchange rate's.
- **No deflation.** Every level is nominal: a dollar of 2010 and of 2025 count alike.

### 4.6 Time

- **Fiscal year ends.** 75.0% of the training fiscal years end in December. The rest end in other months (June 5.1%, September 4.5%, March 4.3%, January 2.6%, and the other months 0.9% to 1.5% each). So a calendar-year economy measure, or a price change from a fixed month, covers another stretch of such a company's year.
- **Year of accrual.** 16,315 training company-years (15.7%) have a year of accrual other than the calendar year of their fiscal year end.
- **Outside the window.** 9,044 (8.7%) lie outside 2010 to 2025.
- **The price window.** The price table runs from 2009-12 to 2025-11. A change over 12 months starts in 2024-12 at the latest, one over 60 months in 2020-12, so outcomes over five years come from markets of 2010 to 2025 only and start no later than 2020.
- **Vintages.** The economy files were fetched between 2026-11-25 and 2026-11-30. Their values are the vintage of those days, and their sources revise them.

### 4.7 The panel

- **Years with a row in 2010 to 2025, per training company:** 556 companies have one year, 3,516 two to four, 4,027 five to nine, and 4,074 ten to sixteen.
- **Last year with a row:** 4,649 companies end before 2020, 2,033 in 2020 to 2023, 669 in 2024 and 4,822 in 2025.
- **Effect.** The company-years of later years hold the survivors. A comparison across years mixes companies that left (acquired, delisted or failed) with those that stayed.
- **Ended listings.** Among the training companies with a symbol, 31.2% have only an ended listing; among those with prices, 27.0%.

### 4.8 Who is covered at all

- **Coverage.** 15,755 of the 21,317 companies of the coverage table are covered (tiers A to C, processed, with a profit figure). The other 5,562 are outside.
- **Companies left out.** 416 companies are listed by the register: 407 under rule R7 (82.1% of them in the United States, against 81.6% of the covered companies), 8 under R8 and 1 under R6. R7 takes out companies with a measure value read from report text whose scale the files on disk do not establish.

### 4.9 What the AI could not measure

- **Wrong values that pass the checks.** The raw-file check finds every looked-up value as its file states it. It does not catch a value taken under the wrong tag, or a fiscal year paired with the wrong report.
- **None or not found.** Whether an empty cell means "none" or "not found" (4.3).
- **Later restatements.** Restatements after the day each file was fetched.

### 4.10 How much, in short (the AI's judgement)

- **For an analysis of profitability from company measures,** the effects rank:
  1. the tails of the ratios (4.2);
  2. the values missing not at random (4.3);
  3. the mix of kinds (4.4);
  4. the panel's survivors (4.7);
  5. the alignment of fiscal years with calendar years (4.6);
  6. the currencies, scales and values from report text (4.5, 3.6): small, each touching about 1% to 5% of the company-years.
- **For an analysis of price changes,** the small and unlike set of companies with prices (4.1) comes first, then the tails, then the missing values, and then the short window for long horizons (4.6).


## 5. A correction: commit 8b3c9ac left out five inputs of stage 14

The AI's reading of the student's order of entry 498 was its rule L6 in `Ad hoc/2026-12-02 Commit of the work after 0c0980b/select_and_check_the_files_of_the_commit.py`. That rule treated every table of `Ad hoc/` that is not a copy of a register or a record of a check as data, and left it out.

**Five of the tables left out are inputs, not data in that sense.** Stage 14 reads them to know which report each reading at the SEC read, and for which company and fiscal year:
- `Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/order of the first years to read from report text, 2026-12-01.tsv`
- `Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/order of the reports of option C to read from report text, 2026-12-01.tsv`
- `Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/picks of the trial of option C.tsv`
- `Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/picks of the trial of option E.tsv`
- `Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/picks of the trial of option G.tsv`

They hold company numbers, CIKs, names, forms, dates filed, fiscal year ends and addresses of reports. The two orders also hold ranks, estimated bits and keyed fractions. None holds a value of a measure.

**The sixth input** is `Processed data/Values from report text/readings for the company table.tsv`, which no program writes. It lies in `Processed data/`, which is never committed (the student's order of 2026-11-27).

**What a clone loses without the six.** Its stage 14 places none of the 5,728 values that the readings placed into 1,741 company-years (record of the company tables of 22:56 on 2026-12-01):

| Item | Company-years |
|---|---|
| total assets | 1,655 |
| total liabilities | 1,632 |
| current liabilities | 1,169 |
| non-current liabilities | 1,168 |
| equity | 104 |

**The readings' outputs.** The outputs of the readings themselves (5,002 reports read at the SEC on 2026-12-01) lie in `Processed data/Values from report text/`. They are values read from reports, so they are data under the order. Without them, a clone must fetch the 5,002 reports again to place the same values, and stage 14 also loses 658 liabilities of 406 companies read from report text.

The two halves of the order pull apart for these files: "Do not commit any data files", and "Commit all code and helper files necessary for replication". For the five tables, the AI's choice was wrong, because stage 14 reads them.

**Options for the student (the AI recommends none):**
- **(a)** Commit the five tables. For the table of readings, either:
  - commit a copy outside `Processed data/`, which needs stage 14 to read it from there (one path in `General tools/build_measure_tables.py`); or
  - keep it out and say so in `Data collection pipeline.md`.
- **(b)** Keep all six out, and write in `Data collection pipeline.md` that a clone places no reading of 2026-12-01.
- **(c)** Anything else the student prefers.

*Added at 10:12:* at the student's answer of 10:10 (entry 505), the five tables were committed at 10:11 as 0f7856e (entry 506). The table of readings in `Processed data/` is still not in git, so its two options under (a) remain open. The outputs of the readings, which are data, remain out of git too.

## 6. Open for the student, nothing started

1. The options of section 5.
2. Whether `Data collection pipeline.md` gets one order from the raw files to the tables (the order of 1.1), or whether a program should run it.
3. Whether the programs that go on when an input is absent should stop instead: stage 1 writes an empty list, and stage 14 places no reading.
4. *Corrected at 10:12:* this point first said "Whether to push commit 8b3c9ac (asked at 07:38, not answered)". That was wrong when it was written: commit 8b3c9ac was pushed at 08:18 on 2026-12-02, not by the AI, and the AI had not looked at git before writing. The five tables of section 5 were committed at 10:11 as 0f7856e (entry 505), which is not pushed.
5. The AI's readings of the student's rules in sections 8 and 10, any of which the student may change:
   - other finance counted as financial services;
   - share pay, buybacks, purchase obligations and leases not required;
   - E04 required for companies outside the United States;
   - a company's life taken from its rows in the company table;
   - a doubtful total of liabilities not counted.


## 8. Companies with all the measures, and with all their measures (the student's questions of 09:15, entry 501)

Counted by `Ad hoc/2026-12-02 Pipeline recheck, reproducibility and the data extracted/count_companies_with_all_their_measures.py`. The test side is counted because the student asked. By the student's rule of entry 144, these counts must not steer a choice made on the training side; the training side is shown beside them because models are fitted there. The company-years are those of 2010 to 2025.

**"All the measures": none, on either side, and none can.** No covered company has all 34 measures in use in even one company-year of 2010 to 2025. The most that any company has is 29 of 34, on each side. The 34 cannot meet in one company:
- the measures of banks (B01 to B05) and of insurers (I01) exclude each other;
- C19 stands only where the report tags no total of current liabilities;
- E03, E06 and E07 exist only for the United States, and E04 only outside it.

**"All their measures."** The AI's rule of which measures apply to a company:
- **Every company:** C01 to C10, C13 to C16 and H03.
- **By kind:**
  - banks and lenders also B01 to B05, but not C17 and C18, as their balance sheets have no current section;
  - insurers also I01, but not C17 and C18;
  - every other kind also C18, and current liabilities as C17 or, where the report tags no current total, as C19.
- **Economy:** E01, E02, E05 and E08 for every company; E03, E06 and E07 for U.S. companies; E04 for the others.
- **Prices:** P01 and P02.

A second, looser rule leaves out C05 share pay, C06 buybacks, C08 purchase obligations and C09 lease liabilities, because a company may have none of them and the tables cannot tell "none" from "not found". It also asks only for P02, the change with dividends, because P01 needs a split factor that one provider never gives.

The three levels:
- **L1:** each measure in some company-year;
- **L2:** at least one company-year with all of them, and a price change over 12 months from the month that company-year's report was filed;
- **L3:** every company-year so.

| Companies | Test side | Training side |
|---|---|---|
| covered (of them read from report text, with a few measures only) | 3,152 (107) | 12,603 (413) |
| with a company-year of 2010 to 2025 in the company table | 3,040 | 12,173 |
| all 34 measures (L1) | 0 | 0 |
| all their measures, L1, without prices | 256 | 889 |
| all their measures, L2, without prices | 199 | 693 |
| all their measures, L2, with a price change | 12 | 28 |
| all their measures, L3, without prices / with prices | 1 / 0 | 13 / 0 |
| looser rule, L1, without prices | 1,973 | 7,817 |
| looser rule, L2, without prices | 1,951 | 7,738 |
| looser rule, L2, with a price change | 96 | 390 |
| looser rule, L3, without prices / with prices | 831 / 2 | 3,398 / 8 |
| companies with a price change in some month | 180 | 712 |

**In company-years.**
- **Training side, complete under the looser rule:** 56,115 company-years, of which 2,994 have a price change over 12 months.
- **Under the strict rule:** 3,238, of which 134 have one.
- **On the test side:** 14,201 and 808 under the looser rule; 860 and 49 under the strict rule.

## 9. Fitness of the data for trying out several models as cells 36 to 42 of the notebook describe them

`W6 Alignment. Beyond PAI.ipynb` was read and not changed. The plan, in the AI's words:
- several models of price changes over one month to five years;
- their distributions fitted on the training side;
- each model scored by the likelihood of the price changes on a test side that was not used to choose or fit it (cells 37 and 38);
- the two sides split by company, by a stratified random draw (cell 39);
- measures adjusted for changes that are not material, such as rules of accounting and the currency of reporting (cell 39);
- companies kept where their home economy has the economy measures (cells 40 and 41).

Cell 42 states that the availability of data was not controlled. The student's rule of the decision record, section 2, asks that models compared with each other have comparable training data and an identical test set.

Counted by `Ad hoc/2026-12-02 Pipeline recheck, reproducibility and the data extracted/assess_fitness_for_the_models.py`. That program counts companies and company-years only, and looks at no price change or measure value, so that the student's guess before looking stays possible. The assessment is the AI's judgement.

**(a) Outcomes over one month to five years.** Price changes with dividends (P02), from the month in which a company-year's report was filed:

| Horizon | Training side: company-years (companies) | Test side: company-years (companies) |
|---|---|---|
| 1 month | 6,003 (688) | 1,602 (174) |
| 12 months | 5,309 (652) | 1,420 (160) |
| 36 months | 3,928 (542) | 1,082 (139) |
| 60 months | 2,770 (413) | 772 (115) |

- **P01 has fewer:** 4,882 (599) and 1,347 (150) at 12 months.
- **Five-year changes** start no later than 2020-12 (4.6).
- **Independence.** The company-years of one company are not independent of each other. In the AI's judgement, a comparison of models on the test side rests on about 160 companies at 12 months and 115 at five years, more than on the 1,420 and 772 company-years.
- **Precision.** How finely two models can be told apart depends on the spread of the price changes and on how alike a company's years are. This note does not measure either.

**(b) Inputs: company and economy measures.**
- **What the priced company-years lack.** Among the 5,309 training company-years with a 12-month price change:
  - 21.6% lack E04, household income of a home economy outside the United States, which exists for 26 economies;
  - 12.9% lack free cash flow and 12.6% capital expenditure;
  - 10.5% lack non-current liabilities and 10.1% current liabilities;
  - fewer than 7% lack any other measure.
- **Complete rows.** Under the looser rule of section 8, 2,994 training company-years of 390 companies and 808 test company-years of 96 companies have every measure and the price change. Under the strict rule, 134 of 28 and 49 of 12.
- **Effect.** A model that uses many measures at once has far fewer complete rows than one that uses a few. Models can be scored on an identical test set in one of two ways:
  - every model gives a prediction for every test row whatever cells are empty (the flags of cell 44 allow that);
  - or the test rows are cut to those that every model can use.

**(c) The same test set for every model.**
- **Fixed by the split.** The master split fixes the test side.
- **The two sides look alike.** The companies with prices are alike on the two sides: 52.2% of the 180 test companies and 52.6% of the 713 training companies are in the United States; banks and lenders are 6.1% and 8.4%.
- **But both differ from the covered companies** (4.1). A score on the test side speaks for the mix of companies with prices, not for all covered companies. This is the population shift that cell 42 warns of, and section 4.1 measures it. The chances of the keyed draw are on record; those of the earlier queue are not.

**(d) A split by company shares the calendar.** Both sides hold company-years of the same years 2010 to 2025, as cell 39 chose. A movement common to all companies in a month, such as a fall of the whole market, is in the training data and in the test data alike. A test score therefore measures how well a model fits companies it has not seen in months it has seen; it does not measure a forecast of months that come later.

**(e) Changes that are not material.**
- **Currency.** Ratios are taken within one currency, and dollar levels use the BIS's exchange rates. 168 training companies have rows in more than one currency. (Corrected on 2026-12-02 at 13:04, decision record, entry 518: that count took an empty currency cell for a currency. 131 training companies have rows in more than one stated currency, and 37 have a row without a currency; `Ad hoc/2026-12-02 Data assessment, zeros, complete months, non-material changes/note on the data, zeros, complete months and non-material changes (written by the AI, 2026-12-02).md`, section 1.)
- **Accounting rules.** The data in force are not adjusted for them:
  - The operating lease liability stands in 0.0% of the training company-years of 2010 to 2015, 0.1% in 2016, 0.2% in 2017, 5.7% in 2018, and 52.2% to 68.4% from 2019 on, when a U.S. rule put operating leases on the balance sheet. Total liabilities and equity against total assets of such companies change in 2019 for a reason that is not a change of the business.
  - Profit under international standards stands beside U.S. profit (4,749 training company-years).

  Cell 39 says that measures were adjusted for changes of accounting rules. For the data in force this holds for the currency, not for rules of accounting.

**(f) Economy measures of the home economy.**
- E01, E02 and E05 exist for nearly every company-year.
- E04 is missing for more than a fifth of the priced training company-years.
- E03, E06 and E07 exist only for U.S. companies. So a model that uses them has another set of inputs for U.S. companies than for the others.

**(g) Trying out many models on one test set.** Each look at the test scores is a test of its own. With about 160 test companies at 12 months, the more models are compared on one test set, the likelier it is that the best score is the best by chance. How many is too many depends on the spread of the scores, which this note does not measure.

**In short (the AI's judgement).**
- **Fit:** comparing a few models of price changes at horizons of one to twelve months, on the mix of companies with prices (about 650 training and 160 test companies), with each model scored on the same test rows.
- **Less fit:** horizons of three to five years, which rest on 139 and 115 test companies and starts up to 2020; and models that need many measures at once.
- **Not fit as the data stand:**
  - conclusions about all covered companies (c);
  - claims about forecasts of later months (d);
  - measures said to be adjusted for rules of accounting (e).


## 10. Companies with prices and every measure that applies to them, 2010 to 2025 (the student's message of 09:44, entry 502)

**The student's rules.** A share price is necessary. A bank or financial services company may lack the measures that do not apply to financial businesses, and a non-financial company needs none of the measures specific to financial businesses. The window is 2010 to 2025, with exceptions for companies that failed or were created inside it.

Counted by `Ad hoc/2026-12-02 Pipeline recheck, reproducibility and the data extracted/count_companies_with_prices_and_their_measures.py`. The test side is counted because the student asked; by the rule of entry 144 the counts must not steer a choice made on the training side.

**The AI's reading of the rules:**
- **Prices:** the price table holds a month-end share price for the company.
- **Financial companies:** the kinds banks and lenders (industry codes 60 and 61), insurers (63 and 64) and other finance (62 and 65 to 67). Other finance includes real estate, trusts and blank-check companies, so reading it as "financial services" is the AI's choice.
- **Measures for every company:** C01, C02, C03, C04, C07, C10, C13 to C16 and H03.
- **Measures by kind:**
  - non-financial companies also current liabilities (C17, or C19 where the report tags no current total) and C18;
  - banks and lenders also B01 to B05;
  - insurers also I01;
  - other finance nothing more.

  Financial companies need neither C17, C18 nor C19: their balance sheets have no current section.
- **Not required:** share pay, buybacks, purchase obligations and lease liabilities, because a company may have none of them and the tables cannot tell "none" from "not found".
- **Economy:** the economy measures of the home economy, as in section 8.
- **Computed properly:** a value counts when its cell is filled. One exception: a total of liabilities that the item table marks as doubtful (85 values replaced by total assets less equity on 2026-12-01) does not count.
- **Life:** a company's life runs from its first to its last year of accrual with a row in the company table within 2010 to 2025. So a company created or failed inside the window is judged on its own years.
  - Every year of the life must have a row with every applicable measure. A year without a row is a gap.
  - A year counts when at least one of its rows is complete, since a year may also hold a short transition period.

| Companies | Test side | Training side |
|---|---|---|
| covered | 3,152 | 12,603 |
| with a row of 2010 to 2025 | 3,040 | 12,173 |
| with prices (of them financial) | 180 (33) | 713 (137) |
| **with prices and every applicable measure in every year of their life (of them financial)** | **39 (1)** | **180 (15)** |
| V1: also share pay, buybacks, purchase obligations and lease liabilities | 0 | 0 |
| V2: without E04 | 42 | 210 |
| V3: also a share price in every year of the life | 34 | 137 |
| V4: banks without B04 and B05 (which are approximations) | 41 | 193 |
| V5: a doubtful total of liabilities counts | 39 | 182 |

- **Why V1 is 0.** Lease liabilities have a tag only from 2019 (9(e)), so no company whose life starts before 2019 has them in every year.
- **In years rather than companies.** Of the 6,852 years of life of the training companies with prices, 3,903 are complete, 3,603 of them with a share price in that year. On the test side, 1,009 of 1,787 are complete, 952 with a share price.
- **The lives of the complete companies:**

  | | Training side | Test side |
  |---|---|---|
  | 10 to 16 years | 101 | 29 |
  | 5 to 9 years | 50 | 7 |
  | 2 to 4 years | 29 | 3 |
  | from 2010 to 2025 | 77 | 23 |
  | end before 2025 | 55 | 10 |
  | start after 2010 | 34 | 5 |
  | both start after 2010 and end before 2025 | 14 | 1 |
- **What keeps the other companies with prices from being complete.** These are training-side counts of companies that lack the measure in at least one year of their life; a company may lack several:

  | Measure | Companies |
  |---|---|
  | return on assets | 264 |
  | equity against total assets | 263 |
  | non-current liabilities | 259 |
  | current liabilities | 254 |
  | total assets | 250 |
  | total liabilities | 250 |
  | free cash flow | 215 |
  | capital expenditure | 214 |
  | E04 | 174 |
  | number of shares | 116 |
  | B04 and B05 | 51 banks |

  A single missing year is enough. For example, a year without total assets also takes return on assets and equity against total assets from that year.


## 11. The numbers and their sources

All outputs named here lie in `Ad hoc/2026-12-02 Pipeline recheck, reproducibility and the data extracted/`. `Ad hoc/2026-12-02 Pipeline recheck, reproducibility and the data extracted/check_note_numbers.py` computes each number of this table again with its own code: from the tables in force, from the download records, or, for N02 to N06 and N28, from the saved output named. It compares the result with the number as stated. It has a planted-error mode that must fail.

| Id | What | Number as stated | Output |
|---|---|---|---|
| N01 | rows of the measures register; in use; used by a rule; defined, not ruled on; helpers; dropped | 58; 34; 2; 16; 2; 4 | measures and what is missing |
| N02 | commands of `General tools/` by use | rebuild 29; fetch 9; one-time 13; records 3; library 11 | inventory, programs |
| N03 | functions of `General tools/`; used nowhere | 469; 0 | inventory, unused |
| N04 | programs of `Ad hoc/`; folders of `Ad hoc/`; programs of `General tools/` | 154; 29; 31 | (counted on disk) |
| N05 | test programs that end without a failure in a clone | 19 of 19 | bare clone |
| N06 | stage 1 in a bare clone: exit code; rows written | exit 0; rows 0 | bare clone |
| N07 | manifest rows; different files; on disk; deleted; deleted filings of the SEC; downloaded by the student | 16,446; 14,206; 1,829; 12,377; 12,358; 11 | raw inputs |
| N11 | company-years; training; test; training companies | 130,816; 104,230; 26,586; 12,190 | measures and what is missing |
| N12 | empty cells of 17 company measures, training side | 413,272 of 1,771,910 (23.3%) | measures and what is missing |
| N13 | training company-years with a value | C05 74,028 (71.0%); C06 35,200 (33.8%); C07 79,001 (75.8%); C08 7,490 (7.2%); C09 50,541 (48.5%); C17 76,553 (73.4%); C19 1,343 (1.3%) | measures and what is missing |
| N14 | complete training company-years of 2010 to 2025: C01 to C04; C13 to C16; the twelve measures | 90,221 (94.8%); 71,842 (75.5%); 59,132 (62.1%) of 95,186 | measures and what is missing |
| N15 | training companies with a return on assets in 5 or more years | 7,652 of 12,190 | measures and what is missing |
| N16 | training company-years of 2010 to 2025 whose home economy has E03 that year | 80,178 (84.2%) | measures and what is missing |
| N17 | companies with prices; of them training; covered companies; training company-years paired with P02 over 12 months from the month of filing | 893; 713; 15,755 (5.7%); 5,309 of 95,186 | measures and what is missing |
| N18 | in the United States: training companies with prices; all training companies | 52.6%; 81.8% | what may skew analyses |
| N20 | training company-years of 2010 to 2025 with equity at or below zero | 20,265 of 95,186 (21.3%) | what may skew analyses |
| N21 | returns on assets beyond −1 or 1 | 13,463 of 90,577 (14.9%) | what may skew analyses |
| N22 | December year ends; year of accrual not the calendar year of the year end; rows outside 2010 to 2025 (training) | 75.0%; 16,315 (15.7%); 9,044 (8.7%) | what may skew analyses |
| N23 | company-years with a loss: with buybacks; without | 24.7%; 64.4% | what may skew analyses |
| N24 | calculated: non-current liabilities; total liabilities | 77.9%; 18.2% | what may skew analyses |
| N25 | training company-years in another currency | 5,284 (5.1%) | what may skew analyses |
| N26 | training companies whose last year with a row is before 2020 | 4,649 | what may skew analyses |
| N27 | companies left out under rule R7 (in the United States) | 407 (82.1%) | what may skew analyses |
| N28 | tables rebuilt in the clone with the same bytes as in force | 19 of 32 | comparison of the rebuilt tables |
| N29 | the most measures in use that one company has; companies with all 34: test; training | 29 of 34; 0; 0 | companies with all their measures |
| N30 | companies with all their measures and a 12-month price change (L2): strict rule, test; strict, training; looser rule, test; looser, training | 12; 28; 96; 390 | companies with all their measures |
| N31 | complete company-years with a 12-month price change, looser rule: test; training | 808; 2,994 | companies with all their measures |
| N32 | company-years (companies) with P02 over 12 months from the month of filing: training; test | 5,309 (652); 1,420 (160) | fitness for the models |
| N33 | the same over 60 months: training; test | 2,770 (413); 772 (115) | fitness for the models |
| N34 | companies with prices that are in the United States: training; test | 52.6%; 52.2% | fitness for the models |
| N35 | training company-years with an operating lease liability: 2018; 2019 | 5.7%; 52.2% | fitness for the models |
| N36 | training companies with rows in more than one currency | 168 of 12,190 | fitness for the models |
| N37 | priced training company-years with a 12-month price change that lack E04 | 1,149 of 5,309 (21.6%) | fitness for the models |
| N38 | companies with prices and every applicable measure in every year of their life: test; training | 39; 180 | companies with prices and their measures |
| N39 | companies with prices and a row of 2010 to 2025 (of them financial): test; training | 180 (33); 713 (137) | companies with prices and their measures |
| N40 | the variants V1 to V5, each as test; training | 0; 0; 42; 210; 34; 137; 41; 193; 39; 182 | companies with prices and their measures |
| N41 | complete years of life of companies with prices: test; training | 1,009 of 1,787; 3,903 of 6,852 | companies with prices and their measures |
