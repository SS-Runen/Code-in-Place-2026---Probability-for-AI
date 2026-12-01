# Values read from the text of reports, for the 2,013 companies with no value on disk

Written by the AI (Claude Fable 5.2) on 2026-11-26 at 03:45, on the student's order "Read values from text" (decision record, entry 252). Not checked by anyone else. Every number below carries the id of a check in `Checks/check_values_from_report_text.py` (28 checks; one fails with a planted error).

> **Pointer added at 09:06 on 2026-11-26 (nothing else in this document was changed):** the one list of the measures in use, with what was dropped and what is still open, is section 13 of `Measures catalogue.md`. Where this document says something else about which measures are in use, section 13 and the later rulings it cites count; an audit of the links between the measure documents is in `Ad hoc/2026-11-26 Audit of measure documentation (by a helper agent).md`.

> **Pointer added on 2026-12-01 at 13:18 by Claude Opus 5.5 (decision record, entry 474; nothing else in this document was changed):** total liabilities became a measure. For the companies read from report text it is not read; `General tools/build_measure_tables.py` calculates it in `Processed data/Tables of measures/company measures from report text.tsv` (column H03_total_liabilities_calculated_as_total_assets_less_equity) where total assets and equity both have a known scale. Current and non-current liabilities are not read from report text either; their cells stay empty, which means no value and never a zero.

## 1. What this is, and what it is not

- **What was done.** For each of the 2,013 companies that stay in the data, have no tagged facts and are in no SEC statement file, one report was fetched, read by fixed patterns and deleted (T01, T02). The program is `General tools/read_values_from_report_text.py`; its doc-string states the patterns and rules.
- **A "pick"** is one row of the report that the program took for an item, with one number of that row. A pick is not a checked value of the company.
- **Not done.** No pick was multiplied into a measure, compared with a price, or used to leave a company out. Which picks are used, if any, is the student's to decide.
- **First run discarded.** A first run ended at 01:53; a sample of 10 showed a wrong pick for 7 of 10 companies (entry 256). The reader was corrected and all reports were read again (entry 257). Only the second run is described here. The first run's tables are kept in `Processed data/Values from report text/` under names that say so.

## 2. Where the tables are

| Table | Content |
|---|---|
| `Processed data/Values from report text/companies and reports to read.tsv` | the 2,013 companies and the report read for each |
| `Processed data/Values from report text/reports read.tsv` | one line per report: size, documents, candidate rows, outcome |
| `Processed data/Values from report text/candidate rows.tsv` | every row that looks like an item, with its numbers, statement heading, scale words, currency words, years of the column headings |
| `Processed data/Values from report text/chosen values.tsv` | the picks: one row per company and item |

## 3. How many picks

2,011 of the 2,013 companies have at least one pick (T03); there are 16,361 picks (T04).

| Item | Companies with a pick | Of these, picked near a balance sheet that balances | Check |
|---|---|---|---|
| Total assets | 1,897 | 1,520 | T05 |
| Total liabilities and equity | 1,561 | 1,520 | T06 |
| Equity | 1,790 | 1,358 | T07 |
| Physical assets | 1,467 | 953 | T08 |
| Revenue | 1,752 | 1,028 | T09 |
| Interest or investment income | 1,033 | 601 | T10 |
| Net income | 1,996 | 1,282 | T11 |
| Cash from operations | 1,861 | 1,190 | T12 |
| Capital expenditure | 1,331 | 853 | T13 |
| Number of shares (from the cover) | 1,673 | not applicable | T14 |

- **"Near a balance sheet that balances"** means: the report has a row of total assets and, at most 150 rows later, a row of total liabilities and equity with the same first number; the pick stands near that pair. The other picks are the first fitting row under a statement heading, or the first fitting row anywhere in the report.
- 1,652 companies have a pick for all four of total assets, equity, net income and cash from operations (T15). For 1,068 of them all four picks stand near a balance sheet that balances (T16); for 979 of those the scale words of the picked rows also agree (T17).

## 4. Marks of doubt kept with each pick

- **Scale.** 9,211 picks of statement items have no scale words near the statement; the number is taken as printed (T18). For small companies that report in whole dollars this is right; the table cannot tell the cases apart.
- **Currency.** 303 companies have currency words kept on at least one pick (T19). The words are raw text from the report (for example "Canadian dollars", "RMB"); no amount is converted. A missing note does not prove U.S. dollars.
- **Year.** The year is the year of the column heading the number stands under, where the headings were found. Total assets is picked for a year of 2009 or 2010 for 1,270 companies (T20).
- **Column.** The column of the latest year is taken. A row with one number more than the headings have years is marked uncertain.
- **Period.** A quarterly report (10-Q) gives income for three months and cash flows for the months since the year began; the table does not state the length of the period.

## 5. How often the picks are wrong: a fresh sample

- **Sample.** 15 companies, ordered by SHA-256 of the text "fresh sample of the second run 2026-11-26" + "|" + company number, leaving out the 10 companies the reader was corrected on (T21). Each report was fetched again and its rows printed beside the picks (`Ad hoc/2026-11-26 Sample of values from text/fresh sample of 15 of the second run printed.txt`).
- **Who judged, and how.** The AI, by reading the printed rows; not the complete reports. Its judgements are in `Ad hoc/2026-11-26 Sample of values from text/judgements of the fresh sample of 15.tsv`. A pick with no fault seen is not proven right: currency and length of period were not judged.
- **Result.** 7 of the 15 companies have at least one pick judged wrong (T24); 10 of the 120 picks are judged wrong (T22, T23).

| How the pick was chosen | Picks in the sample | Judged wrong | Check |
|---|---|---|---|
| Near a balance sheet that balances | 77 | 0 | T25 |
| First row under the fitting heading | 10 | 2 | T26 |
| First row anywhere in the report | 20 | 6 | T27 |
| Number of shares from the cover | 13 | 2 | T28 |

- **What the sample can carry.** 15 companies are few. That 0 of 77 picks near a balance sheet were judged wrong does not show that such picks are always right; with 77 picks and none wrong, a true share of wrong picks of a few in a hundred would often give the same result. The AI gives no confidence figure.
- **Kinds of wrong picks seen:** a useful life or a page number taken as an amount; a row "from continued operations" taken as net income; a heading of a note taken as revenue of 0; a dash of a middle column taken as 0; a row from a table of quarters; a number of shares stated in thousands or taken from a paragraph on the company's history.

## 6. Limits

- One report per company. It gives one to three fiscal years; 95 of the companies have reports in more than 8 quarters.
- The reading is by fixed patterns: rows the patterns miss are not found, and part lines such as "Product sales" are not taken as revenue.
- Reports over 80 MB are not read (none of the 2,013 was refused for size in this run).
- None of the 2,013 companies has an industry code in the company list.

## 7. Liabilities read again on 2026-12-01 (added 14:50 by Claude Opus 5.5; decision record, entries 477 and 478)

At the student's answer of 14:16:44 on 2026-12-01 ("Yes, add them to the queue as well"), the reports of the 927 covered companies whose data path is the report text were fetched again, one report a company (the report of `Processed data/Values from report text/reports read.tsv`), and the reader of this document read three more items from them: the totals of liabilities, of current liabilities and of non-current liabilities. The tables of that reading are in `Processed data/Values from report text/liabilities read again on 2026-12-01/`; the tables of the run described above are unchanged. How the values join the table from report text, and the counts, are in `Data collection pipeline.md`, section 12.2, and in `Ad hoc/2026-12-01 Redraw of the price queue, liabilities by filing, and the report-text companies/note on the answers of 14.16 (written by the AI, 2026-12-01).md`, section 5. The numbers of sections 1 to 6 above are those of the run of 2026-11-26.

## 8. Scales from other rows of the same report, and the readings of 2026-12-01 for the company table (added 16:41 by Claude Opus 5.5; decision record, entries 479 to 481)

- **Values without a scale.** A value whose row has no words on its scale ("in thousands" and the like) has no level in units. On the tables of 15:30 on 2026-12-01 there were 2,892 such printed values (2,260 of the text run, 632 read again), at 519 companies. Since the build of 16:30, `General tools/build_measure_tables.py` gives such a value the scale of the same row read by the reader of 2026-12-01 or by an agent, else of another row of the same statement within 150 rows, else of the other numbers of a sum that holds on the same balance sheet in printed numbers (scales_from_other_rows). 689 values got a scale so; 2,203 at 449 companies have none. Measured before the rule was used, on the values whose scale was known: the scale of another row of the same statement agreed in 4,966 of 4,966 values, the sum of one balance sheet in 17 of 17; the same amount elsewhere in the report agreed in 35 of 42 and is not used. On the rows where the reader found no words on the scale and an agent read the same row, the agents gave units in 1,386 of 1,619: a scale guessed as units would be wrong for about one value in seven, so no scale is guessed.
- **A ratio** of two printed numbers is still built from the printed numbers where one of them has its scale only from another row and the other has none (the rule before 2026-12-01; the notes of the row name the ratio).
- **Readings at the SEC for the company table** (options C, E and G of the note on the answers of 14.16): trials of 25 reports each in `Processed data/Values from report text/trial of option C on 2026-12-01/`, `.../trial of option E on 2026-12-01/` and `.../trial of option G on 2026-12-01/`, and the reading of 2,835 first years in `Processed data/Values from report text/first years read on 2026-12-01/` (from 16:39). The reader and its rule of choice are those of sections 1 to 7; what was found is in `Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/`. No value of these readings stands in a table of measures.

## 9. Scales from the texts on disk, the companies without reliable scales, and values for the company table (added 18:03 by Claude Opus 5.5; decision record, entries 482 to 485)

- **The texts are on disk.** The text run of 2026-11-26 kept each report's text as numbered rows (`Ad hoc/2026-11-26 Search methods/run on the remaining reports/texts/`). The rows are numbered on through all documents of a report; the reader of 2026-12-01 numbers each document from 0 again.
- **The rule since the build of 17:37** (`General tools/find_scales_in_report_text.py`). A value without words on its scale takes the scale of its statement only where every word on the scale and every scale read for another row of the statement agree. Measured on the values of known scale: 5,025 of 5,025 agree. 912 values got a scale so; the sums of one balance sheet gave 8 more.
- **The rule it replaces.** The rule of section 8 compared the two numberings as one. Of its 689 values, 650 keep their scale and 39 have none now.
- **Companies left out.** The 407 companies that still held a value of a measure without a reliable scale are left out under rule R7 (`Companies left out of the collection.tsv`). Their rows left both tables from report text, which hold 520 companies since the build of 17:51.
- **Readings for the company table.** The readings of 2026-12-01 at the SEC (trials of options C, E and G; first years; option C in full) fill empty cells of the company table through `Processed data/Values from report text/readings for the company table.tsv` (`General tools/build_measure_tables.py`, values_for_the_row).
