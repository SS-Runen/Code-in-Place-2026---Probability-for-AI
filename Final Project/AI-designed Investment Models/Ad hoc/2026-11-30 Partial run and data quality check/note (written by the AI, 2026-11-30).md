# A partial run of the pipeline and a check of the data: what was run, what was found, what was not checked

Variant "Evaluation of AI-designed Investment Models". Written by the AI (Claude Fable 5.2) on 2026-11-30 at the student's order of 18:43 (decision record, entries 451 and 454): "Check if there are enough resources left to do a partial run of the data collection pipeline. If there are, run it. After the run finishes, check the data quality." It holds the AI's work and the AI's readings. It is not the student's text and not a result of the project.

Every number in the tables below was printed by a program of this folder; `check_note_numbers.py` builds the rows of the tables from the saved outputs and requires that this note holds them word for word. No pipeline file was changed, no table in force was replaced, and no new price was fetched.

## 0. In short

- **No request for a new price was possible.** The first price provider's 500 symbols of November were used up, and the second provider's 25 requests of 24 hours as well. The economy files had nothing missing. So the stages that fetch had nothing they could do on the evening of 2026-11-30.
- **The part that could run was run:** stages 6 and 14, which turn the downloaded files into the tables of the analysis, were built again from the files on disk into a folder of their own. All 13 tables came out with the same bytes as the tables in force.
- **Columns:** in 120 tables with 3.6 million rows no row has another number of cells than its heading. Every price row of the table equals the provider's file, and every price change and every built ratio that the program computed again came out the same.
- **Entries against the raw files:** every item value, profit figure, economy value and key row that could be looked up stands in the file it came from. A sample of 33 entries was traced one by one; for 25 of them the source itself was asked again, and the 23 answers that came back are the same as the tables.
- **Found on the way** (section 8): one cell with two dates; 129 rows whose items are in two currencies; one value from a report whose printed number is itself doubtful; and that the two price providers date the same month differently.
- **Not checked** (section 9): whether a source is right, whether the right line or tag was chosen for an item, whether an ended stock was tied to the right company, and nothing of the companies' home economies.

## 1. The resources at 18:56

| Resource | State | Next |
|---|---|---|
| First price provider (Tiingo) | new symbols left in the month 0; requests left in the hour 50 and in 24 hours 607; requests for a new symbol possible now: 0 | from 2026-12-01 16:00:00 |
| Second price provider (Alpha Vantage) | requests left in 24 hours 0; possible now: 0 | from 2026-12-01 08:25:16 |
| Economy files of stage 12 | 32 files on disk and 17 sets of pages complete; none missing | nothing to fetch |
| Disk | 21.1 GiB free, 18.1 GiB above the 3 GiB that the gate keeps free | enough |
| Working memory | 6,466 MiB available; the project's programs run under a cap of 3,906 MiB | enough |
| Fetch loop | 0 running; a file named STOP: no | free |

- The counts of the two price providers are the price tool's own (`allowance` in `General tools/price_collection.py`), computed from its fetch log; no request was made to find them.
- The tool waits for a new month on three clocks and takes the latest, which is 16:00 on this computer. The first provider's own page says that its day and its monthly bandwidth start anew at midnight EST, which is 13:00 here (`API rules of the data sources.md`, section 3.3). The run of 2026-12-01 at 16:00 is the student's decision (entries 431 and 433) and is not touched by this.
- The plan under which the AI works, read with the app's tool at 18:49: 4 percent of the five-hour limit used, 30 percent of the weekly limit for all models, 57 percent of the weekly limit for the model of this session. Those limits were no obstacle.
- The run of 2026-12-01 lay 21 hours ahead. Nothing was done that takes a request away from it: the 6 requests to the first provider of section 6 were for symbols already asked for in November, and they were made in November on all three clocks.

## 2. The partial run

Which stages. The stages that fetch (12, economy series; 13, prices) had nothing they could do. The stages that turn downloads into tables can run at any time. Stage 6 (`General tools/find_item_values.py`) read the SEC's file of tagged facts again for all 16,171 covered companies, and stage 14 (`General tools/build_measure_tables.py`, commands companies, prices, economies and columns) built the tables of measures from that. The program `partial_run.py` points both at a new folder, so no table in force was touched, and then compares every table with the one in force.

| What | Result |
|---|---|
| Stages run again | stage 6, find_item_values.py: 247 seconds, exit code 0; stage 14, build_measure_tables.py companies: 10 seconds, exit code 0; stage 14, build_measure_tables.py prices: 4 seconds, exit code 0; stage 14, build_measure_tables.py economies: 4 seconds, exit code 0; stage 14, build_measure_tables.py columns: 1 seconds, exit code 0 |
| Tables compared line by line | 13; with a differing line: 0; with the same bytes: 13; lines in all: 2,318,730 |
| Records of the runs compared | 4; with a key that differs and should not: 0 |

- What this shows: the tables in force are what the programs as they stand now make of the files as they lie on disk now. The company and economy tables had been built in the morning by an earlier state of the builder's file; the same tables come out of the present one.
- What it does not show: that the programs are right. Sections 4 to 6 look at that.
- The tables built again lie in `Processed data/Partial run of 2026-11-30 18.57 (stages 6 and 14 built again for a check; these tables are not in force)/` (119 MB, not in git). They can be deleted; the AI deletes nothing without the student's word.

## 3. The files as downloaded

| What | Result |
|---|---|
| Downloaded files hashed again | 1,322 have the hash recorded at their download; 0 differ; 0 are missing; 9,599 more are on record as deleted |

The download gate's own command `verify` did this. A file that still has its hash is the file that the source sent.

## 4. Columns out of line

The program `check_columns.py` reads every table of twelve folders of `Processed data/` and every price file. Its head says what each test is and that every test is the AI's choice.

| Test | Result |
|---|---|
| A. Every table of the pipeline | 120 tables, 1,193 columns, 3,585,006 rows; rows with another number of cells than the heading: 0; empty or repeated names in a heading: 0; findings: 2, both about one cell; ways of writing of a table that the check names with their reason: 14 |
| B. Every price file as downloaded | 498 price tables of the first provider and 49 of the second, 96,902 rows; findings: 0; answers on disk that are no price table: 3 |
| C1. Four built columns of the company table computed again | C13: 100,013 rows, 0 differ; C14: 116,096 rows, 0 differ; C15: 127,763 rows, 0 differ; C16: 116,828 rows, 0 differ; cells left empty because the two inputs are in different currencies: 233; other unexplained cells: 0 |
| C1. Rows with inputs in two currencies | 129 rows of 79 companies |
| C2 and C3. The price table against the price files | 64,043 rows of 536 pairs; equal to the file: traded price 64,043, adjusted price 64,043, dividend 64,043, split factor 58,246; price changes computed again and equal: P02 380,028, P01 340,898; P01 cells empty by the builder's rule 39,130; periods that the builder's rule leaves empty 68,273; faults: 0 |

- **The one cell.** In `company measures from report text.tsv`, the row of company 1125536 and year 2010 has two dates in the cell period_end (2010-01-29 and 2010-01-31). The values behind it are spot-check answers: the flows are dated 2010-01-29, the balance-sheet items 2010-01-31. The builder joins the dates it finds. Whether such a row is kept as it is, is the student's to say.
- **Ways of writing that are no fault,** each named in the output with its reason: a form type of the SEC that is a number (425); a column named profit that holds words in one table of states; lines of reports kept with their blanks.
- **The first run of this check reported 89 findings.** All but the one cell were the AI's own rules being too narrow (a date written as eight digits in the SEC's tables, the tier letters E and U, two dates of the key joined in one cell). The rules were corrected; the output of the first run is kept.
- **What the tests cannot see:** two columns of the same kind that changed places in every row alike (two columns of amounts, say). Sections 4, C2 and C3, and 5 are the guard against that: they compare cells with the raw files by the names of the raw columns.

## 5. Entries against the files they came from

The program `verify_against_raw_files.py` looks every entry up with readers of its own; it calls no reader of the pipeline.

| Table | Result |
|---|---|
| S1. Item values of stage 6 against the SEC's file of tagged facts | 1,891,314 rows: the same tag, unit, end date, value, date filed and form |
| S2. Profit of stage 4 against the same file | 131,171 rows with the same unit, end date, value, date filed and form; 117 rows calculated from several facts and not looked up |
| S3. Company table of stage 14 against the tables of stages 4 and 6 | 1,768,036 level cells and 129,123 profit cells equal |
| E. Economy measures of stage 14 against their raw files | BIS 74,406; DBnomics 44,858; IMF 43,228; BEA 33,042; World Bank 3,985; computed again by the builder's rule and equal 521; in all 200,040 rows |
| K. Key from symbols to companies against the two raw lists | 10,400 current symbols stand in the SEC's list with their company number and exchange; 3,981 ended symbols stand in the list of delisted stocks with their name and both dates |
| T. Values read from report text against the text | 7,111 numbers stand in the text as printed; 4 stand with other separators; 48 are zeros, not searched for; 3 rows have no number |
| Entries not verified by these lookups | 0 |
| Sample traced one by one | 33 entries; 29 come from a downloaded file, and all 29 of those files have the hash recorded at their download |

- **The four numbers "with other separators"** are printed in their reports as "75,3598", "12 905", "32,231" (followed by ".0") and "3,0 66 , 767". The digits are those of the table. The first is a doubt of its own (section 8).
- **The sample.** An entry's place is the SHA-256 of the seed text "data quality check of 2026-11-30, sample of entries", the family and the entry's key; the smallest places of each family are taken. The seed text was fixed in the program before any result was seen. Drawn: 6 price rows, 6 item values, 3 profit figures, 10 economy values (2 from each of 5 raw forms), 4 rows of the key, 4 values from report text. The copy in this folder leaves the price providers' values out; the copy with them is in `Processed data/Data quality check of 2026-11-30/`.
- **A mistake of the AI in the first run:** it looked the share count of the cover page up at the fiscal year end and reported 81,922 rows as not found. That fact is dated on the day of the count, which the item table keeps in its column note. The second run looks there; the output of the first run is kept.

## 6. The sources themselves, asked again

The program `ask_the_sources_again.py` took the sample to the sources through the download gate, one narrow request for each entry.

| What | Result |
|---|---|
| Sources asked again for the sampled entries | 24 requests; entries with the same answer today: 23; entries without an answer: 2; entries with another answer: 0; entries not asked again: 8 |

- **The same answer today:** 9 tagged facts at the SEC (6 item values, 3 profit figures), 2 symbols in the SEC's list of the day, 6 price rows at the first price provider (the four cells close, adjClose, divCash and splitFactor), 2 values at the BIS, 2 at the IMF and 2 at the World Bank.
- **No answer:** the 2 requests to DBnomics ended without an answer inside 60 seconds; its description page answered with an error the same evening. This says nothing about the values.
- **Not asked again:** 2 values of the BEA (it gives them only as whole files of about 36 MB), 2 ended symbols of the key (the second provider allowed no request), 4 values from report text (the text was written from a filing that is on disk).
- A source can revise a value. That 23 of 23 answers are the same means that none of these was revised since the download, and that the files on disk are what the sources serve.
- The answers are kept as downloaded in `Data downloads/Checks against the sources/` and stand in the download manifest. The 6 requests to the first provider are not in the price tool's fetch log, which only that tool writes.

## 7. Each check shown to fail

| What | Result |
|---|---|
| Planted errors | 9 trials, one for each planted error; trials in which the program reported the error: 8; the trial that reported nothing, repeated after its planted error was corrected, reported 2 errors |

The trials change one value or one row in memory, never on disk: a row that lost a cell, text in a number column, two price columns that changed places, a wrong ratio, a wrong price, and one wrong value in each of the lookups of the economy table, the key, the report text and the item table.

The trial of the key reported nothing at first. Its planted error changed the company number of the first row of the key, an ended symbol, and the lookup of an ended symbol does not use the company number: no raw file states which company an ended stock belongs to (section 9). The planted error was corrected to change what the lookup does look at (the company number of a current row, a trading date of an ended row), and the repeated trial reported both.

## 8. What the student may want to know

None of these is a fault of a column. Each is stated as found; what follows from it is the student's to say.

1. **Two dates in one cell** (section 4): company 1125536, year 2010, in the table from report text.
2. **Rows with items in two currencies.** In the company table by fiscal year, 129 rows of 79 companies have a ratio left empty because its two inputs are in different currencies (a profit in Canadian dollars beside assets in U.S. dollars, for example). The builder leaves such a ratio empty, as its text says. But the level cells of such a row stand side by side in different currencies, and the column currency names only one of them. The column notes says "more than one currency among the items"; the item table of stage 6 has the unit of every value. An analysis that uses levels must read one of the two.
3. **One number whose print is itself doubtful.** Company 794929, equity at the end of 2018: the report prints "(75,3598)" beside "(69,208)" for the year before. The table holds -753,598. With the comma moved, the print could also stand for another number. The AI cannot tell which from the text.
4. **The two price providers date the same month differently.** The first provider dates a monthly row on the last Monday-to-Friday day of the month, also when that day was a holiday and also in the month in which a stock stopped trading; the second dates it on the last trading day (`API rules of the data sources.md`, sections 3.4 and 4.4). In the price table the column month is the same for both; the column date is not. A join by date across the two providers would lose rows.
5. **The last row of a price file can be an unfinished month** (73 files of the first provider, 49 of the second). The price table ends at 2025-11 and uses none of them.
6. **Three answers on disk are no price tables:** FNGR at both providers and LFC at the first. Two of November's 500 symbols bought nothing.
7. **From the providers' pages** (`API rules of the data sources.md`, section 14): the first provider's clock is midnight EST; the second provider offers unlimited requests to verified educational projects; the terms of service of both were not read.

## 9. What was not checked

- **Whether a source is right.** Every lookup compares a table with a source, or a source with itself on another day.
- **Whether the right tag or the right line was chosen for an item.** The lookups show that a value stands in the raw file under the tag, date and filing that the table names; they do not show that this tag is the right reading of "total assets" or "revenue" for that company. For values from report text they show that the digits stand in the report, not that they stand in the right line or with the right scale and sign.
- **The 117 profit figures that are calculated** from several facts.
- **Whether an ended stock was tied to the right company.** 3,981 rows of the key rest on a match of names; no raw file states the tie.
- **Whose prices a file holds** beyond the rule of entry 446 (`Ad hoc/2026-11-30 Whose prices a price file holds/note (written by the AI, 2026-11-30).md`).
- **Home economy, tier, kind and industry division of a company,** the master split, and the coverage table: not looked up in any raw file here.
- **Tables outside stage 6 and stage 14** were read for their columns (section 4, test A) but not looked up entry by entry.
- **The sources asked again** are 25 entries. That is a spot check, not a measure of how often a source differs.

## 10. Mistakes of the AI in this work

1. It typed the time 19.10 into the name of the partial run's folder before the start; the run began at 18:57. The folder was renamed; the run's own output still shows the first name, and its file says so in its name.
2. Its first lookup of the cover-page share count used the wrong date (section 5).
3. Its first rules for the column check took five ways of writing of the tables for faults (section 4).
4. While reading the second provider's pages it opened the address of the terms of service, which answered with a file to save; the browser showed the student a save dialog. Nothing was downloaded by the AI.

## 11. Files

In this folder (`Ad hoc/2026-11-30 Partial run and data quality check/`): the programs `resources_left.py`, `partial_run.py`, `check_columns.py`, `verify_against_raw_files.py`, `ask_the_sources_again.py` and `check_note_numbers.py`; the saved output of every run, each named with what it is; `columns of every table.tsv` (one row for each of the 1,193 columns: counts by kind of cell, the values if they are few); `sample of entries traced to their raw records (the price providers' values left out).tsv`; `answers of the sources to the sampled entries.tsv`.

Not in git: the tables built again and the sample with the providers' values (both under `Processed data/`), and the 24 answers of the sources (`Data downloads/Checks against the sources/`).

## 12. How to repeat

From the variant folder, with `python -I -B` of the project's interpreter and the downloaded data on the computer:

```
"Ad hoc/2026-11-30 Partial run and data quality check/resources_left.py"
"Ad hoc/2026-11-30 Partial run and data quality check/partial_run.py" --out-folder "Processed data/<a new folder>"
"General tools/download_gate.py" verify
"Ad hoc/2026-11-30 Partial run and data quality check/check_columns.py"
"Ad hoc/2026-11-30 Partial run and data quality check/verify_against_raw_files.py"
"Ad hoc/2026-11-30 Partial run and data quality check/ask_the_sources_again.py" --contact-file "Keys (never commit)/sec contact header.txt"
"Ad hoc/2026-11-30 Partial run and data quality check/check_note_numbers.py"
```

The last but one prints what it would ask and asks nothing; with `--run` it sends its requests. On another day the allowances, the sources' answers and the price files on disk are others, so the counts of sections 1, 4 and 6 will differ; the sample of section 5 is the same as long as the tables are.
