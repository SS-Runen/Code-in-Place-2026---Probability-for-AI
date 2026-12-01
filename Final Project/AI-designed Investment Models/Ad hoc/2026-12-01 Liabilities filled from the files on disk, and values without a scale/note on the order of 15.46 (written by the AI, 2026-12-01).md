# The student's order and questions of 15:46 on 2026-12-01, and what followed

**Written by the AI (Claude Opus 5.5) on 2026-12-01, for the student.** It reports what the AI did on the message of 15:46:23 (decision record, entries 479 to 481): which values have no scale and what can scale them, and what the options A to G for more liabilities gave. The choices marked as the AI's are the AI's; the student has not ruled on them. Every number below stands in the table of section 10 with the saved output of this folder that printed it, or is a sum or difference of numbers there, as the text says. `check_note_numbers.py` beside this note looks each number of the table up in its output.

**Correction added on 2026-12-01 after 18:00 (decision record, entries 484 and 485), the text below left as it was written:** section 2.3 says that nothing on disk says the scale of the 2,203 values and proposes reading the reports again at the SEC. That was wrong: the texts of these reports are kept on disk as numbered rows (`Ad hoc/2026-11-26 Search methods/run on the remaining reports/texts/`). The rule E1 and E2 of section 2.3 also compared rows that do not line up across a report's documents. Both are taken up in `note on the orders of 17.24 (written by the AI, 2026-12-01).md` in this folder.

## 0. In short

- **Values without a scale.** They stand only in the two tables from report text, the 927 companies that have no file of tagged facts. Every value of the tagged facts comes in units of its currency. On the tables of 15:30, 2,892 printed values had no words on their scale, at 519 companies. Since the build of 16:30, 689 of them take the scale of another row of the same report, a rule that agreed with every value of known scale it was tried on (4,983 of 4,983). 2,203 values at 449 companies still have no scale. Guessing "units" for them would be wrong for about one value in seven, so none was guessed (section 2).
- **Companies with every business measure.** 604 companies of the report text have a row with all five numbers behind the four business measures. 236 of them still hold some value without a scale (273 before the fill). 222 hold one inside such a row (250 before). Among the companies of the tagged facts, 12,078 have such a row, and none holds a value without a scale (section 2.4).
- **Liabilities from the files on disk** (section 3):
  - A: 93 current liabilities calculated as total less non-current.
  - D: 93 totals that were smaller than their own current part replaced by total assets less equity; 85 more marked as doubtful.
  - F: 5,087 bank fiscal years with an approximated split, in columns of their own.
  - B: a column that tells a balance sheet without a current section (24,886 rows) from a missing value.
- **Report text read at the SEC** (section 4). Trials of 25 reports each:
  - E gave nothing: the balance sheets show no current section.
  - C gave 3 of 25.
  - G gave balance sheets for 15 of 25 first years.
  - The reading of G in full (2,835 reports) runs since 16:39. No rule places its values into the company table yet.
- **Faults of the AI** (section 6):
  - the approximated split took the date filed of another filing;
  - the first build with the new scales lost 26 ratios;
  - times were written without the clock.
  All are fixed or corrected; the superseded files are kept.
- **Checks** on the tables in force all pass (section 7). Nothing is committed.

## 1. The order and the questions

The student's words stand in the decision record, entry 479, and in `Log evidence/Your messages word for word (2026-12-01, fifty-fourth copy, transcript beginning 97b6682f).md`, message 82. The AI's reading, which the student may correct:
- **Requests.** The SEC states a rate (10 requests a second) and no number of requests a day (`API rules of the data sources.md`, section 5.3), so reading reports at the SEC through the download gate counts as "API calls without a limit". The price providers' requests are the finite slots; none was sent.
- **"Token consumption".** Read as the AI reading documents itself, or an agent doing so; neither was done.
- **"Business measures".** Read in the project's sense (section 0.1 of the description of the information estimates): return on assets (C14), return on equity (C15), equity against total assets (C16) and free cash flow against total assets (C13 / C02). A wider reading is answered too (section 2.4).

## 2. Values without a scale

### 2.1 Which values

A value "without a scale" is a number printed in a report whose row carries no words on its scale ("in thousands", "$000" and the like). It has no level in units, because it may stand for units, thousands or millions.

- **The tagged facts.** Every value of the SEC's file of tagged facts comes in full units of a currency, so none of the 130,921 rows of the company table holds a value without a scale. A report can state numbers in the wrong scale; stage 6 guards against that case for the equity only (one report seen on 2026-12-01).
- **Report text.** On the tables of 15:30 there were 2,892 printed values without a scale, at 519 of the 927 companies:

| Read by | Item | Values without a scale |
|---|---|---|
| the text run of 2026-11-26 | equity | 359 |
| | total assets | 355 |
| | total liabilities and equity (a helper, H01) | 338 |
| | cash from operations | 297 |
| | net income | 243 |
| | physical assets | 204 |
| | revenue | 165 |
| | capital expenditure | 152 |
| | interest or investment income (a helper, H02) | 147 |
| the reading again of 2026-12-01 | total liabilities | 309 |
| | current liabilities | 273 |
| | non-current liabilities | 50 |

Together these are 2,260 values of the text run and 632 read again.

### 2.2 What they leave empty

On the tables in force (16:30), the 2,203 values still without a scale leave empty:

- **Levels.** The levels of their own columns in the table by company and year: C01 127 rows, C02 290, C03 293, C04 270, C07 143, C11 92, C12 176, H03 as read 221, C17 as read 217, C18 as read 35.
- **Built levels** that need both inputs in units: C13 143 rows, H03 calculated as total assets less equity 287, C18 calculated as total less current 156.
- **Ratios.** Where a ratio's inputs include a value without a scale, the table holds the ratio only if it can build it from the printed numbers (both without a scale of their own). It then assumes one scale for both, and the column scale_basis or the notes say so.

| Ratio | Rows whose inputs include a value without a scale: the table holds the ratio, built from printed numbers | the table holds no ratio |
|---|---|---|
| C14 return on assets | 126 | 192 |
| C15 return on equity | 131 | 186 |
| C16 equity against total assets | 276 | 11 |

The values without a scale touch no measure of the tagged facts. They are the only source of their companies' measures: the 927 companies have no tagged facts.

### 2.3 Can they be scaled?

**Yes, where another row of the same report says the scale; otherwise not reliably.** What was tried, measured on the values whose scale is known before any rule was used (`count_values_without_a_scale.py`, run on the tables of 15:30), leaving out each value's own row:

| Evidence | Agrees with the known scale | Differs |
|---|---|---|
| E2: another row of the same statement within 150 rows (an agent's or the reader's) | 4,966 (3,076 + 1,308 + 582) | 0 |
| E4: a sum of the same balance sheet that holds in printed numbers (assets = liabilities + equity, or total = current + non-current), the other numbers' scales known | 17 (6 + 11) | 0 |
| E3: the same amount elsewhere in the report with words on its scale | 35 (20 + 13 + 2) | 7 (3 + 4) |

E1 (the same row read again with words on the scale) needs no such test.

**The rule written into stage 14.** `General tools/build_measure_tables.py`, scales_from_other_rows, takes E1, then E2, then E4. It leaves out E3, which differed in 7 of 42. Since the build of 16:30:
- **Scaled:** 689 values got a scale (E2 681, E4 7, E1 1).
- **Marked:** the long table names the scale and, in its note, where it came from; the table by company and year lists such levels in a new column, levels_with_the_scale_of_another_row.
- **Ratios:** where one number of a ratio has its scale only from another row and the other has none, the ratio is still built from the printed numbers (section 6, fault b).
- **Gained against 15:30:** C01 116 rows, C02 65, C03 66, C04 27, C11 73, C12 28, H03 as read 88, C17 as read 56, C14 44, C15 73, C16 43.

**The 2,203 others.** Nothing on disk says their scale:
- **A guess of units.** In the rows where the reader found no words on the scale and an agent read the same row, the agents gave units in 1,386, thousands in 179 and millions in 54. A guess of "units" would be wrong for 233 of those 1,619, about one in seven, and by a factor of a thousand or more. The AI did not guess.
- **The size of a number.** It allows only one scale for 2 values; it was not used as a rule.
- **What could settle more** (the AI's proposal, not done): the reports read once more at the SEC (449 companies, about 1 GB through the gate, no limited calls), looking for words on the scale in rows the reader skips, or for earnings per share. The latter is printed in units, so beside net income and the count of shares on the cover it gives the scale.

### 2.4 Companies with every business measure, and values without a scale

| | Tables of 15:30 | Tables of 16:30 |
|---|---|---|
| companies of the report text with a row that prints all five items of the four business measures (net income, total assets, equity, cash from operations, capital expenditure) | 604 | 604 |
| of them, with a value without a scale in any row and item | 273 | 236 |
| of them, with one of the five items without a scale in a row that holds all five | 250 | 222 |
| of them, with a row that holds all five items with a scale (every business measure in units) | 354 | 382 |

- **The answer to the question:** 236 of the 604 companies (222 counting only the five items in such a row).
- **The tagged facts:** 12,078 companies have a row with all four business measures (92,414 rows), and none holds a value without a scale.
- **The wider reading.** Read as "every company measure in use" (C01 to C10, C13 to C18, H03), no company of the report text qualifies: the report text never gives share pay (C05), buybacks (C06), purchase obligations (C08), lease liabilities (C09) or a share count (C10).

## 3. Options A to G: what was done on the files on disk

First a survey of the files on disk (`survey_for_the_options_a_to_g.py`, on the tables of 15:30):
- **Group sizes:** 94 rows of A (total and non-current, no current); 178 of D (total and current, total smaller than current); 24,187 rows with total liabilities only.
- **Tags of the banks** with a total only (9,499 rows) at the row's date in the row's report: deposits in 7,665, the time deposits due within a year in 5,229.

| Option | What was done (all rules are the AI's) | Rows | What remains |
|---|---|---|---|
| A | Stage 6: current liabilities = total less non-current, where a row holds those two and no current ones | 93 | the 94th row (company 1366744, fiscal year 2010): its tagged total is smaller than its tagged non-current liabilities, so the difference is below zero and nothing is calculated; D's rule covers only a total below current liabilities |
| B | Stage 6 writes, for every report a value names, whether it tags current liabilities, current assets only, or no current section (`Processed data/Company item values/current section of each report.tsv`); the company table shows it in current_section_tagged_in_the_report | rows: 103,660 current liabilities tagged, 24,886 no current section, 2,371 current assets only, 4 without a report | the column missing still lists C17 and C18; the new column tells why |
| C | Looked at with the files on disk (below) | none filled | a full reading of the 1,431 rows; the trial gave 3 of 25 (section 4) |
| D | Stage 6: where a tagged total is smaller than current liabilities and no non-current liabilities are tagged, total assets less equity take its place if they reach current liabilities; otherwise the tagged total stays with a note that it is doubtful | 93 replaced; 85 marked (the survey had counted 107 and 70 on the table; stage 6 counts with the non-controlling interest and only tagged totals) | the 85 rows |
| E | Trial at the SEC (section 4) | none | nothing to read: the balance sheets show no current section |
| F | Stage 6: for a row with a total only, where the report tags deposits, time deposits and time deposits due within a year, an approximated split (below) in two items and columns of their own | 5,087 fiscal years of 704 companies | insurers and other finance companies: no tags of maturities |
| G | Trial at the SEC; the reading in full runs (section 4) | none yet | a rule to place the values (section 9) |

**Option C, looked at.** Two groups:
- **395 rows** whose report tags current liabilities, but not at the row's date. 384 of them hold current liabilities in the row's report only at other dates and in no filing at the row's date; 11 hold them in another filing, which FALLBACK did not take (its values differ from the row's report). The 384 are early years: their report is a later annual report that states their income but no balance sheet. They belong with G.
- **1,431 rows** whose report tags current assets and no current liabilities. 111 of them hold current liabilities at the row's date in another filing; 1,320 in none. A total of current liabilities could stand there under a company's own tag, which the file of tagged facts does not hold. In the SEC's statement data set on disk (filings of the third quarter of 2026), 11 of 5,051 balance-sheet lines labelled "total current liabilities" carry a company's own tag (5,040 a standard one). So the 2026 quarterly data sets were not fetched.

**Option F, the approximated split.**
- **Current part:** deposits less time deposits (payable on demand), plus time deposits due within a year, plus the larger of short-term borrowings and the sum of their tagged kinds (repurchase agreements, federal funds, other short-term borrowings), plus long-term debt due within a year. The larger of the two is taken so that a kind inside the total is not counted twice.
- **Non-current part:** total liabilities less that sum.
- **Basis:** the test of a current liability behind it, due within twelve months or without the right to defer settlement, is IAS 1.69 as the AI recalls it, not checked against the text.
- **Refused:** no split is written where time deposits exceed deposits, where the sum exceeds total liabilities, or where a part is missing.
- **Not the firm's split:** it never fills C17 or C18. The firm states no such split.

## 4. Readings at the SEC: trials of C, E and G, and G in full

- **The samples.** 25 fiscal years of each group, drawn by a keyed hash. The seed text was written in `pick_samples_for_options_e_and_g.py` before any result was seen.
  - **E:** 2,664 rows of 647 companies that are no bank, lender, other finance company or insurer, whose report tags no current section.
  - **C:** 1,431 rows of 598 companies whose report tags current assets only.
  - **G:** 5,611 first fiscal years without total assets, with a profit, ending from 2009-10-01 on. Of the 40 G rows drawn, 15 had no annual report within 400 days in the SEC's full index on disk and were passed over.
- **The reading.** 75 reports through the download gate, one request every 3 seconds or more, the SEC contact as User-Agent; none failed. Each report was deleted after its reading (entry 189).
- **What could be tied to the rows** (`measure_the_trials_of_options_e_and_g.py`; the rules of tying are the AI's, written in that program):

| Trial | Result |
|---|---|
| E | 19 balance sheets tied to the row by its total assets show no row of current liabilities; 3 balance sheets that balance are not tied; in 3 no balance sheet that balances was found. Nothing to fill: the text confirms option B's "no current section" for every tied row |
| C | 3 rows of current liabilities in a tied balance sheet; 16 tied balance sheets without one; 4 not tied; 2 without a balance sheet that balances |
| G | 15 reports tied by net income (the year's profit in the company table), with total assets and equity (15), total liabilities (13) and current liabilities (6) in the balance sheet that balances; 10 not tied (another year, a restatement, or a misread) |

- **G in full.** `list_the_first_years_to_read.py` lists the 2,835 first years whose company filed an annual report within 400 days in the index on disk. 2,751 have none there, most likely companies whose earlier years stand only in a registration statement.
- **Its order** (`General tools/order_by_information_gain.py`): 130 with prices on disk, 63 in the stretch of the next price run, 1,426 later in the price queue, 1,216 without a row in it.
- **The reading** began at 16:39 into `Processed data/Values from report text/first years read on 2026-12-01/`. 133 reports were read in its first 7 minutes, so it should end between about 19:00 and 22:00. Its command, to go on where it stopped, is in `Data collection pipeline.md`, section 13.4.
- **What it might give.** If the trial's share holds, about 15 of every 25 reports give total assets and equity: about 1,700 of the 2,835, an estimate from 25 reports and not a count.

## 5. What changed in the tables

- **Item values** (stage 6, run of 16:24): 2,164,534 rows (2,092,935 before). The 71,599 more rows are the parts of option F and the approximated split.
  - **Counts by item:** C17 94,910 (94,817 before), H03 118,801.
  - **Current section, of the reports named by a value:** 89,478 tag current liabilities, 22,185 none, 1,858 current assets only.
- **Company table** (build of 16:30), against the build of 15:30: the same 130,921 rows.
  - **Liabilities:** 93 cells of C17 filled (option A); 93 cells of H03 and of C18 changed or filled (option D).
  - **Flags:** the columns missing and values_calculated changed in 186 rows each.
  - **Notes:** reports_of_the_values and notes changed where new items of option F were read from another filing (FALLBACK).
  - **New columns:** the two approximated columns with their dollar columns, and current_section_tagged_in_the_report.
- **Tables from report text:** the same 1,031 rows. Values gained as listed in 2.3. One row's non-current liabilities, calculated before, now stand as read, because the value read got a scale. No ratio of 15:30 is lost.

## 6. Faults of the AI

- **(a) The date filed of the approximated split.** The approximation of the run of 16:08 took the date filed and the form of total liabilities, which FALLBACK can read from a quarterly report, while it named the annual report. This hit 2 pairs of company and report, and 1 row of the company table showed the date filed of a quarterly report.
  - **Found:** by comparing the tables of 15:30 and 16:15.
  - **Fixed:** at 16:23 (test T58). A new check, K29, counted 2 on that run and 0 since.
- **(b) Ratios lost.** The first build with scales from other rows (16:15) had 26 more rows without return on assets than the build of 15:30. A value scaled from another row beside a value without any scale gave no ratio, where before both were built from the printed numbers.
  - **Found:** by comparing the counts of the two builds: 563 rows with return on assets at 16:15, 589 at 15:30 (633 less the 44 gained by 16:30).
  - **Fixed:** at 16:26 (test T57). In the build of 16:30, return on assets stands in 633 rows against 589.
- **(c) Times written without the clock.** Four file names said "tables of 16.19" for the build that began at 16:15; they were renamed. Entry 480 says 16:38 for a reading that began at 16:39; entry 481 corrects it.
- **(d) A check run without its argument.** A run of the split check without the name of the split printed only its usage line; it is kept under a name that says so.
- **Kept:** every superseded table and output stays under a name that says why.

## 7. Checks on the tables in force (item values of 16:24, company tables of 16:30)

- `Checks/check_measure_tables.py`: 29 of 29. New or extended:
  - K25 also checks current liabilities calculated by option A;
  - K27 works the approximated split out anew from its parts (5,087 rows);
  - K28 checks the table of current sections and the new column;
  - K29 checks that every value naming a report carries that report's date filed and form.
- **Raw-file check:** 0 entries unverified. 2,058,856 item values stand in the SEC's file as stated, and 105,282 calculated or approximated liabilities are checked by their formulas (K25, K27). 8,349 numbers of report text stand in the reports as printed.
- **Column check:** the same 2 findings as before (one cell with two dates, explained on 2026-11-30).
- **Other checks:** price queue 18 of 18; register 9 of 9 (rows H03, C17 and C18 extended; the readable view written anew); split 0 failures; the search for companies to leave out adds none.
- **Tests:** 559 tests of 17 programs, none failed.

## 8. Who decided what

- **The student (entry 479):** as many fills as the files on disk allow; every option attempted without limited calls or the AI's reading of documents; scripts and calls without a limit permitted.
- **The AI's choices, to be judged:**
  - the rules of A, B, D and F;
  - the scale rule (E1, E2, E4) and leaving E3 out;
  - scaling nothing by a guess;
  - no split for insurers and other finance companies;
  - not fetching the 2026 statement data sets for C;
  - reading the SEC's requests as calls without a limit, and the sense of "business measures";
  - the tying rules of the trials;
  - starting the full reading of G before a rule to place its values was written.

## 9. Open for the student

1. **The first years of G:** whether they are placed into the company table. The AI proposes, and has not written, this rule: a report's balance sheet joins the row whose profit equals its net income, printed number times scale, to half of the printed unit or 0.1 percent, in the column of that year. Its total assets, equity and liabilities then fill only the empty cells of the row, flagged as read from report text.
2. **Option C in full:** whether the 1,431 rows whose report tags current assets only are read (the trial: 3 of 25).
3. **The 2,203 values without a scale:** whether they stay as printed numbers, are scaled by a stated guess, or are read once more at the SEC for other evidence (section 2.3).
4. **The bank split:** whether the approximated split of banks stays.

## 10. The numbers and where each was printed

| Number | Value | File of this folder (beginning of its name) | Text on the line |
|---|---|---|---|
| values without a scale on the tables of 15:30 | 2892 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | printed values without a scale |
| companies with such a value, 15:30 | 519 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | companies with one |
| text run, equity | 359 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | text run of 2026-11-26 \| equity |
| text run, total assets | 355 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | text run of 2026-11-26 \| total_assets |
| text run, total liabilities and equity | 338 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | text run of 2026-11-26 \| total_liabilities_and_equity |
| text run, cash from operations | 297 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | text run of 2026-11-26 \| cash_from_operations |
| text run, net income | 243 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | text run of 2026-11-26 \| net_income |
| text run, physical assets | 204 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | text run of 2026-11-26 \| physical_assets |
| text run, revenue | 165 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | text run of 2026-11-26 \| revenue |
| text run, capital expenditure | 152 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | text run of 2026-11-26 \| capital_expenditure |
| text run, interest or investment income | 147 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | text run of 2026-11-26 \| interest_or_investment_income |
| read again, total liabilities | 309 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | read again on 2026-12-01 \| total_liabilities |
| read again, current liabilities | 273 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | read again on 2026-12-01 \| current_liabilities |
| read again, non-current liabilities | 50 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | read again on 2026-12-01 \| noncurrent_liabilities |
| E2 agrees, an agent's scale | 3076 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | an agent's scale \| E2 |
| E2 agrees, program readers' words | 1308 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | found by the program readers \| E2 |
| E2 agrees, the reader of 2026-12-01 | 582 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | found by the reader of 2026-12-01 \| E2 |
| E4 agrees, program readers' words | 6 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | found by the program readers \| E4 |
| E4 agrees, the reader of 2026-12-01 | 11 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | found by the reader of 2026-12-01 \| E4 |
| E3 agrees, an agent's scale | 20 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | an agent's scale \| E3 the same amount elsewhere in the report \| agrees |
| E3 agrees, program readers' words | 13 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | found by the program readers \| E3 |
| E3 agrees, the reader of 2026-12-01 | 2 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | found by the reader of 2026-12-01 \| E3 |
| E3 differs, millions for units | 3 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | DIFFERS (millions for units) |
| E3 differs, thousands for units | 4 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | DIFFERS (thousands for units) |
| no words found, the agent read units | 1386 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | reader: not stated \| agent: units |
| no words found, the agent read thousands | 179 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | reader: not stated \| agent: thousands |
| no words found, the agent read millions | 54 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | reader: not stated \| agent: millions |
| values whose size allows one scale only | 2 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | scales that the size allows \| text run of 2026-11-26 \| 1 |
| companies with all five items in a row | 604 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | with the five items of the four business measures printed |
| of them with a value without a scale, 15:30 | 273 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | with a value without a scale in any row and item |
| of them with one in a complete row, 15:30 | 250 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | with one of the five items without a scale in a row that holds all five |
| of them with a complete row in units, 15:30 | 354 | values without a scale, run of 2026-12-01 16.39 on the tables of 15.30 | with a row that holds all five items with a scale |
| values without a scale on the tables of 16:30 | 2203 | values without a scale, run of 2026-12-01 16.39 on the tables of 16.30 | printed values without a scale |
| companies with such a value, 16:30 | 449 | values without a scale, run of 2026-12-01 16.39 on the tables of 16.30 | companies with one |
| of the 604, with a value without a scale, 16:30 | 236 | values without a scale, run of 2026-12-01 16.39 on the tables of 16.30 | with a value without a scale in any row and item |
| of the 604, with one in a complete row, 16:30 | 222 | values without a scale, run of 2026-12-01 16.39 on the tables of 16.30 | with one of the five items without a scale in a row that holds all five |
| of the 604, with a complete row in units, 16:30 | 382 | values without a scale, run of 2026-12-01 16.39 on the tables of 16.30 | with a row that holds all five items with a scale |
| companies of the tagged facts with all four business measures | 12078 | values without a scale, run of 2026-12-01 16.39 on the tables of 16.30 | tagged facts \| rows with all four business measures |
| their rows | 92414 | values without a scale, run of 2026-12-01 16.39 on the tables of 16.30 | tagged facts \| rows with all four business measures |
| C01 empty for want of a scale | 127 | values without a scale, run of 2026-12-01 16.39 on the tables of 16.30 | \| C01_net_income \| |
| C02 empty for want of a scale | 290 | values without a scale, run of 2026-12-01 16.39 on the tables of 16.30 | \| C02_total_assets \| |
| C03 empty for want of a scale | 293 | values without a scale, run of 2026-12-01 16.39 on the tables of 16.30 | \| C03_equity \| |
| C04 empty for want of a scale | 270 | values without a scale, run of 2026-12-01 16.39 on the tables of 16.30 | \| C04_cash_from_operations \| |
| C07 empty for want of a scale | 143 | values without a scale, run of 2026-12-01 16.39 on the tables of 16.30 | \| C07_capital_expenditure_as_read \| |
| C11 empty for want of a scale | 92 | values without a scale, run of 2026-12-01 16.39 on the tables of 16.30 | \| C11_revenue \| |
| C12 empty for want of a scale | 176 | values without a scale, run of 2026-12-01 16.39 on the tables of 16.30 | \| C12_physical_assets \| |
| H03 as read empty for want of a scale | 221 | values without a scale, run of 2026-12-01 16.39 on the tables of 16.30 | \| H03_total_liabilities_as_read \| |
| C17 as read empty for want of a scale | 217 | values without a scale, run of 2026-12-01 16.39 on the tables of 16.30 | \| C17_current_liabilities_as_read \| |
| C18 as read empty for want of a scale | 35 | values without a scale, run of 2026-12-01 16.39 on the tables of 16.30 | \| C18_noncurrent_liabilities_as_read \| |
| C13 left empty | 143 | values without a scale, run of 2026-12-01 16.39 on the tables of 16.30 | built levels left empty because an input has no scale \| C13 |
| H03 calculated left empty | 287 | values without a scale, run of 2026-12-01 16.39 on the tables of 16.30 | H03_total_liabilities_calculated_as_total_assets_less_equity |
| C18 calculated left empty | 156 | values without a scale, run of 2026-12-01 16.39 on the tables of 16.30 | C18_noncurrent_liabilities_calculated_as_total_less_current |
| C14 held from printed numbers | 126 | values without a scale, run of 2026-12-01 16.39 on the tables of 16.30 | C14_return_on_assets \| the table holds the ratio |
| C14 not held | 192 | values without a scale, run of 2026-12-01 16.39 on the tables of 16.30 | C14_return_on_assets \| the table holds no ratio |
| C15 held from printed numbers | 131 | values without a scale, run of 2026-12-01 16.39 on the tables of 16.30 | C15_return_on_equity \| the table holds the ratio |
| C15 not held | 186 | values without a scale, run of 2026-12-01 16.39 on the tables of 16.30 | C15_return_on_equity \| the table holds no ratio |
| C16 held from printed numbers | 276 | values without a scale, run of 2026-12-01 16.39 on the tables of 16.30 | C16_equity_against_total_assets \| the table holds the ratio |
| C16 not held | 11 | values without a scale, run of 2026-12-01 16.39 on the tables of 16.30 | C16_equity_against_total_assets \| the table holds no ratio |
| values scaled by E2 | 681 | stage 14, company tables, the build of 2026-12-01 16.30 | (E2) |
| values scaled by E4 | 7 | stage 14, company tables, the build of 2026-12-01 16.30 | (E4) |
| values scaled by E1 | 1 | stage 14, company tables, the build of 2026-12-01 16.30 | (E1) |
| rows with current liabilities tagged | 103660 | stage 14, company tables, the build of 2026-12-01 16.30 | current section tagged in their report \| current liabilities tagged |
| rows with no current section | 24886 | stage 14, company tables, the build of 2026-12-01 16.30 | current section tagged in their report \| no current section tagged |
| rows with current assets only | 2371 | stage 14, company tables, the build of 2026-12-01 16.30 | current assets tagged, current liabilities not tagged |
| rows without a report of stage 6 | 4 | stage 14, company tables, the build of 2026-12-01 16.30 | no report of stage 6 named |
| report-text rows with C14 | 633 | stage 14, company tables, the build of 2026-12-01 16.30 | C14_return_on_assets |
| report-text rows with C14 in the superseded build of 16:15 | 563 | stage 14, company tables, a superseded build of 2026-12-01 16.15 | C14_return_on_assets |
| C01 gained in report text | 116 | tables from report text of 15.30 and 16.30 compared | column \| C01_net_income |
| C02 gained | 65 | tables from report text of 15.30 and 16.30 compared | column \| C02_total_assets |
| C03 gained | 66 | tables from report text of 15.30 and 16.30 compared | column \| C03_equity |
| C04 gained | 27 | tables from report text of 15.30 and 16.30 compared | column \| C04_cash_from_operations |
| C11 gained | 73 | tables from report text of 15.30 and 16.30 compared | column \| C11_revenue |
| C12 gained | 28 | tables from report text of 15.30 and 16.30 compared | column \| C12_physical_assets |
| H03 as read gained | 88 | tables from report text of 15.30 and 16.30 compared | column \| H03_total_liabilities_as_read |
| C17 as read gained | 56 | tables from report text of 15.30 and 16.30 compared | column \| C17_current_liabilities_as_read |
| C14 gained | 44 | tables from report text of 15.30 and 16.30 compared | column \| C14_return_on_assets |
| C15 gained | 73 | tables from report text of 15.30 and 16.30 compared | column \| C15_return_on_equity |
| C16 gained | 43 | tables from report text of 15.30 and 16.30 compared | column \| C16_equity_against_total_assets |
| A rows on the table of 15:30 | 94 | survey for the options A to G, run of 2026-12-01 15.58 | rows by group \| A total and non-current |
| D rows on the table of 15:30 | 178 | survey for the options A to G, run of 2026-12-01 15.58 | rows by group \| D total and current |
| rows with a total only | 24187 | survey for the options A to G, run of 2026-12-01 15.58 | rows by group \| total only |
| D, assets less equity reach current liabilities | 107 | survey for the options A to G, run of 2026-12-01 15.58 | total assets less equity is at least current liabilities |
| D, they do not | 70 | survey for the options A to G, run of 2026-12-01 15.58 | total assets less equity is below current liabilities too |
| C, current liabilities at other dates only, in no filing at the row's date | 384 | survey for the options A to G, run of 2026-12-01 15.58 | at the row's date in no filing |
| C, at the row's date in another filing | 11 | survey for the options A to G, run of 2026-12-01 15.58 | another date only; at the row's date in another filing |
| C, current assets only, current liabilities in another filing | 111 | survey for the options A to G, run of 2026-12-01 15.58 | C current assets only \| current liabilities at the row's date in another filing |
| C, current assets only, in no other filing | 1320 | survey for the options A to G, run of 2026-12-01 15.58 | current liabilities at the row's date in no other filing |
| banks with a total only | 9499 | survey for the options A to G, run of 2026-12-01 15.58 | F rows with total only \| banks and lenders |
| of them with deposits | 7665 | survey for the options A to G, run of 2026-12-01 15.58 | banks and lenders \| Deposits \| |
| of them with time deposits due within a year | 5229 | survey for the options A to G, run of 2026-12-01 15.58 | banks and lenders \| TimeDepositMaturitiesYearOne \| |
| item values written | 2164534 | stage 6, run of 2026-12-01 16.24 | rows written |
| option A | 93 | stage 6, run of 2026-12-01 16.24 | calculated: total liabilities less non-current liabilities |
| option D, replaced | 93 | stage 6, run of 2026-12-01 16.24 | in place of a tagged total liabilities |
| option D, marked doubtful | 85 | stage 6, run of 2026-12-01 16.24 | marked as doubtful |
| option F, fiscal years | 5087 | stage 6, run of 2026-12-01 16.24 | C17_approximation (option F) |
| option F, companies | 704 | stage 6, run of 2026-12-01 16.24 | item \| C17_approximation |
| C17 fiscal years | 94910 | stage 6, run of 2026-12-01 16.24 | item \| C17 \| |
| H03 fiscal years | 118801 | stage 6, run of 2026-12-01 16.24 | item \| H03 \| |
| reports with current liabilities tagged | 89478 | stage 6, run of 2026-12-01 16.24 | by their current section \| current liabilities tagged |
| reports with no current section | 22185 | stage 6, run of 2026-12-01 16.24 | by their current section \| no current section tagged |
| reports with current assets only | 1858 | stage 6, run of 2026-12-01 16.24 | current assets tagged, current liabilities not tagged |
| statement data set, a company's own tag | 11 | current liability lines in the statement data set | a company's own tag |
| statement data set, standard tag | 5040 | current liability lines in the statement data set | standard tag |
| statement data set, in all | 5051 | current liability lines in the statement data set | in all |
| E group, rows | 2664 | samples for the trials of options E and G | E \| rows of the group |
| E group, companies | 647 | samples for the trials of options E and G | E \| companies of the group |
| G group, rows | 5611 | samples for the trials of options E and G | G \| rows of the group |
| G drawn without an annual report | 15 | samples for the trials of options E and G | rows drawn whose company filed no annual report |
| C group, rows | 1431 | samples for the trial of option C | C \| rows of the group |
| C group, companies | 598 | samples for the trial of option C | C \| companies of the group |
| E, tied, no current liabilities | 19 | trials of options C, E and G measured | E \| verdict \| tied by total assets, but no row |
| C, current liabilities found | 3 | trials of options C, E and G measured | C \| verdict \| a row of current liabilities |
| C, tied, none found | 16 | trials of options C, E and G measured | C \| verdict \| tied by total assets, but no row |
| C, not tied | 4 | trials of options C, E and G measured | C \| verdict \| a balance sheet that balances, not tied |
| C, no balance sheet | 2 | trials of options C, E and G measured | C \| verdict \| no balance sheet |
| G, tied | 15 | trials of options C, E and G measured | G \| verdict \| tied by net income |
| G, not tied | 10 | trials of options C, E and G measured | G \| verdict \| net income read but not tied |
| G, total liabilities | 13 | trials of options C, E and G measured | G \| values that could be filled \| H03 |
| G, current liabilities | 6 | trials of options C, E and G measured | G \| values that could be filled \| C17 |
| first years to read | 2835 | first years to read, run of | written \| first years to read |
| first years without an annual report in the index | 2751 | first years to read, run of | no annual report within 400 days |
| order, prices on disk | 130 | order of the first years to read, run of | price state \| prices on disk |
| order, in the stretch | 63 | order of the first years to read, run of | in the stretch of the next price run |
| order, later in the queue | 1426 | order of the first years to read, run of | later in the price queue |
| order, no row in the queue | 1216 | order of the first years to read, run of | no row in the price queue |
| C17 cells filled in the company table | 93 | company tables of 15.30 and 16.30 compared | cells that differ \| C17_current_liabilities \| |
| missing changed | 186 | company tables of 15.30 and 16.30 compared | cells that differ \| missing \| |
| checks of the tables passed | 29 | check of the tables of measures in force | checks \| 29 |
| K29 on the run of 16:08 | 2 | check of the tables of measures, a run of 2026-12-01 16.24 on the item values of 16.08 | K29 |
| entries not verified | 0 | raw-file check on the item values of 16.24 | entries not verified |
| item values found as stated | 2058856 | raw-file check on the item values of 16.24 | the fact stands in the SEC's file with the same tag |
| liabilities checked by their formulas | 105282 | raw-file check on the item values of 16.24 | a liability that stage 6 calculated |
| numbers of report text found as printed | 8349 | raw-file check on the item values of 16.24 | the number stands in the text of the company's report |
| findings of the column check | 2 | column check on the item values of 16.24 | total \| findings |
| tests | 559 | unit tests of the general tools, run of 2026-12-01 16.32 | all programs \| tests |
| reports read in each trial | 25 | reading of the trial of option C | companies asked for |
