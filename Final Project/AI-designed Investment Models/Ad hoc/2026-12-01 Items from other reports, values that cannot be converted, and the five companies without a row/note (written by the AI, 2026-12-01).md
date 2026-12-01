# Items read from other filings; an equity corrected from the report's own balance sheet; 128 more companies left out

**Written by the AI (Claude Fable 5.2) on 2026-12-01**, for the student's three answers of 07:22 (decision record, entry 465). The decisions are the student's; how each was read, every rule of a program and every number below is the AI's work and is written out so that it can be judged. No helper agent was used. No request was sent to any provider. No downloaded file was deleted. Nothing of this is committed.

Each number of sections 0 to 9 stands in section 10 with the saved output that printed it; `check_note_numbers.py` of this folder looks every one of them up.

## 0. In short

- **Answer 1 is in force.** An item that a row's annual report lacks is now read from another filing of the same company that states the same main values for the same day and period. 45,154 of the 1,842,086 values in force come from another filing (2.45 percent): 37,233 from another annual report and 7,921 from a filing of another form, mostly quarterly reports. 29,856 rows of the company table (23.3 percent) hold at least one such value.
- **Answer 2 is in force, and it is wider than before.** 127 more companies left: each has a money value that its report states only in another currency than the currency of its row, and that no other filing states in the row's currency. Among them are General Electric, Apache and Regeneron. For 81 of the 127 the only such values are totals of commitments, for example a possible loss from a dispute that the report states in euros. **This is the AI's reading of the student's sentence; section 4 says how to put a company back.**
- **Answer 3.** Four of the five companies have rows again: their own report holds the equity that fits its balance sheet. The fifth, Kaskad Corp., cannot be corrected from the files on disk and was put on the list under a new rule, R6.
- **Now in force:** 293 companies on the list of companies left out; 15,878 covered companies in 64 home economies; 21,024 units of the master split (4,205 on the test side); 127,899 rows of 14,951 companies in the company table by fiscal year.
- **The run of 16:00 today** reads a new queue file, without the rows of the 293 companies. The command is in the last section of `Work in progress.md` and in section 7 below.
- **Checks:** every test of the tools passes; `Checks/check_measure_tables.py` 23 of 23 (three are new); `Checks/check_price_queue.py` 18 of 18; the raw-file check found no value that is not verified.

## 1. The student's three answers, and how the AI read them

The student wrote each answer under a question of the AI (copy: `Log evidence/Your messages word for word (2026-12-01, forty-seventh copy, transcript beginning 97b6682f).md`, message 74).

1. On an item that a row's report lacks: “Yes, replace missing information with information from other data sources if it appears they are reporting about the same company, jurisdiction, and time window.”
   Read as: the option of stage 6 comes into force, and the three things named become tests that a program runs (section 2). “other data sources” is wider than the AI's question, which named another annual report: the filings of other forms in the same file of the SEC are read too.
2. On a company with one fiscal year in another currency: “Remove the company if there are financial data values that cannot be converted into one universal measure by the pipeline.”
   Read as: the whole company leaves, and the sentence holds for every company with a money value that the pipeline cannot bring into the one currency of its row (section 4). The AI read “one universal measure” as one measure for all values of one company. It did NOT read it as U.S. dollars for all companies (section 4.4).
3. On the five covered companies without a row: “The five covered companies with no row left should stay as targets if there are no errors, omissions, defects, low information gain filtering, or other rules that disqualify them.”
   Read as: the AI looks at each of the five for these grounds (section 5). An error of every fiscal year end that the files on disk cannot correct was read as an error that disqualifies.

## 2. An item that the row's report lacks is read from another filing (answer 1)

### 2.1 The rule in force

Stage 6 (`General tools/find_item_values.py`, constant FALLBACK, now "agreeing reports, then other filings") still reads every value of a fiscal year end from one annual report, the report of the profit. For an item that this report does not hold, it now tries the company's other annual reports in the order in which they were filed, and after them the company's filings of every other form. A value is taken from a filing only if all of this holds:

| What the student named | The test a program runs |
|---|---|
| the same company | the filing stands in the company's own file of tagged facts, and it states the same values as the row's report for every one of six main items that both hold, at least one: total assets, equity, the owners' equity, total liabilities, cash from operations, revenue (to half a unit of the currency) |
| the same jurisdiction | the same company number, for which the list of companies holds one home economy; and the same currency: a money value is taken only in the currency of the row. The SEC's file states no jurisdiction for a single filing, so nothing more can be tested for one filing (section 2.4) |
| the same time window | a value at a date: the same day. A value of a year: a period that ends on the row's fiscal year end and begins on a day on which a period of the row begins (the period of the profit, or of a year value of the row's report) |

Two more conditions keep a row true in itself: nothing is read from a filing that holds a contradiction (equity above total assets, and so on), and a value once read belongs to the row, so that a later filing must agree with it too.

The value keeps the number, the form and the filing date of the filing it was read from in the table of item values, and its note says where it was read. Stage 14 (`General tools/build_measure_tables.py`) counts it as a value of the row's report: a measure is built from it, the columns `report` and `date_filed` of the row still name the row's own report, and the column `notes` lists the items that were read from another filing.

### 2.2 Which other data sources are on disk

- **Other annual reports of the company** in the SEC's file. A report of a later year states the year before again; an amended report states the same year.
- **Filings of other forms** in the same file. A quarterly report states the balance sheet of the fiscal year end before it. Counted in the tables in force: 6,953 values from the form 10-Q, 439 from 10-Q/A, 246 from 8-K.
- **The report text** (stages 7 to 9) is no source for these rows: it was read only for the 927 companies without a file of tagged facts, which have their own table.
- Nothing else on disk states an item of a company.

### 2.3 The numbers

Counted once for all 16,006 companies that were covered this morning, by `count_the_fallback.py`, before anything was put in force:

| Way of reading a missing item | Values read from another annual report | Values read from a filing of another form |
|---|---|---|
| none (the rule until today): 1,816,832 values in all | 0 | 0 |
| another annual report, without the test of the time window (only this count ran it) | 37,966 | 0 |
| another annual report | 37,706 | 0 |
| another annual report, then other filings (in force) | 37,705 | 7,971 |

In the tables in force (15,878 companies): 1,842,086 values at 127,758 fiscal year ends of 14,951 companies; 37,233 values from another annual report and 7,921 from a filing of another form, at 29,856 fiscal year ends of 10,284 companies.

What the company table gained, counted on the 127,874 rows that stand in the table of 2026-11-30 and in the table of today (`numbers_before_and_now.py`):

| Column | Cells that got a value |
|---|---|
| C06 buybacks | 3,279 |
| C11 revenue | 2,366 |
| the owners' equity | 2,210 |
| C05 share pay | 1,908 |
| B02 net interest income against total assets | 1,568 |
| C12 physical assets | 1,131 |
| C13 free cash flow | 1,106 |
| C07 capital expenditure | 1,086 |
| C02 total assets | 447 |
| C16 equity against total assets | 435 |
| B03 deposits against total assets | 339 |
| C14 return on assets | 273 |
| C04 cash from operations | 229 |
| C03 equity | 215 |
| C15 return on equity | 204 |
| I01 claims against premiums | 51 |
| B01 efficiency ratio | 45 |

No level changed because of a value read elsewhere: in 5 rows a level lost its value or changed, and all 5 are fiscal year ends that are now corrected in their own report (section 3). Two measures changed in rows that had them before, because one of their inputs is now a tagged value: B01 in 174 rows, in every one of which the amortization of intangibles was not tagged in the row's report and is now taken out; and B02 in 10 rows, in every one of which net interest income was calculated before and is a tagged value now.

### 2.4 Jurisdiction: what could not be tested, and two counts

The SEC's file names no jurisdiction for a filing. Two things in it go with a jurisdiction, and the AI counted them and did NOT make them tests, because neither says that the company was in another jurisdiction:

- 114 values come from an annual report of another family of forms than the row's report (a row read from a 20-F, a value from a 10-K, and the like). The form says how the company files with the SEC, not where it is.
- 44 values stand in another taxonomy than the row's first value (us-gaap beside ifrs-full). One filing can use tags of both.

Both counts are of the 16,006 companies. If the student wants either made a test, it is one condition in `item_values`.

### 2.5 Limits known to the AI

- A later report can state a share count after a split in the new count. The agreement test does not look at share counts, so such a count can be read into an earlier row. Which share count is used is the student's open ruling; no measure is built from one.
- A value read from another filing became public on that filing's date, which can be later than the row's `date_filed`. The date stands in the table of item values, not in the company table.

## 3. An equity above total assets, corrected from the balance sheet of the same report

### 3.1 What was seen

On 2026-11-30 stage 6 left 63 fiscal year ends without a row, because their values cannot be true together. The AI looked at what every filing states for those days (`classify_left_out_rows.py`): 45 held an equity above total assets, 12 physical assets above total assets, 3 total assets below zero, and 3 two of these at once. Among the fiscal year ends with an equity above total assets:

- in 23 the same report states, under another equity tag, exactly total assets less total liabilities. The tag that stage 6 reads first held something else: the owners' part where the owners' tag held the total; the total with the wrong sign; or, for a fund, a number that is not its net assets;
- in 2 the equity read is total assets less total liabilities with the other sign, and no tag states the right one;
- in 6 the report states no total liabilities;
- in 15 the tags do not say which number is wrong.

### 3.2 The rule

`equity_by_the_balance_sheet` of stage 6: where a report's equity stands above its total assets and the report states total liabilities in the same currency, total assets less total liabilities is worked out. If another equity tag of the report states exactly that amount, that tag is the equity. If none does and the equity read is that amount with the other sign, the equity is the amount worked out, and the note of the value names what the fact states. The row stays in its own report, so its measures of profit and an item are built. Only if a contradiction remains is another annual report read, as before.

- **A guard.** No correction where the equity read is a thousand, a million or a billion times the amount that fits: the report then states total assets in thousands or millions as if they were units, and a corrected row would stand in the wrong scale beside its profit. The guard stops one correction: Hill-Rom Holdings, fiscal year 2021, whose fiscal year end stays left out.
- **The owners' equity** is touched only where it was read from the very fact that stands above total assets.
- **The order of entry 461** covers this: “Correct the rows with errors if they can be corrected based on available data. Otherwise, remove those rows.”

### 3.3 The numbers

In the tables in force: 37 fiscal year ends of 26 companies are corrected from the balance sheet of their own report (24 of them had no row yesterday; 13 were corrected yesterday by reading another annual report); 34 fiscal year ends of 31 companies are corrected by reading another annual report; 36 fiscal year ends of 32 companies are left out. 25 rows of the company table are new.

### 3.4 Not corrected, and what the files could still do (nothing of this was done)

- Of the 63 fiscal year ends of yesterday, 26 have another filing of any form that states total assets and an equity that is not above them. Stage 6 corrects a row only from an annual report, because it then reads the whole row from that report; a quarterly report holds no values of a year.
- Where physical assets stand above total assets and total liabilities and equity confirm total assets, the item in error is the physical assets. The row could keep its other values and leave that item empty. Example in the saved output: the three fiscal years of American Shared Hospital Services.
- An equity with the wrong sign that does not stand above total assets is no contradiction; it is neither found nor corrected (test T31b of stage 6).

## 4. Companies with a value that the pipeline cannot convert (answer 2)

### 4.1 The reading

Stage 6 sets a money value aside when the row's report states it only in another currency than the currency of the row, because the pipeline converts no currency. Until today such a company was counted and kept. The AI now reads the student's sentence as holding for these companies, for three reasons: the sentence names values that the pipeline cannot convert, and these are such values; the student's order of entry 459 named companies that “otherwise mix currencies in their financial reports”; and the four companies of rule R2 left for one obligation that could not be turned into an amount (entry 461).

### 4.2 Two rules more

| Rule | What it finds | Companies |
|---|---|---|
| R4 | an annual report states a money value only in another currency than the currency of its row, and no other filing states the item in the row's currency | 127 |
| R5 | a money item other than a purchase obligation is tagged in a unit that is no currency | 0 |

Answer 1 was applied first: where another filing states the item in the row's currency, the item is read there and nothing is set aside. That took the class from 136 companies (259 values) to 127 companies (239 values).

### 4.3 Who the 127 are

Counted before they were listed (`who_leaves.py`), together with the one company of rule R6:

- 128 companies: 98 on the training side and 30 on the test side of the master split; 45 with the United States as home economy, 31 with China, 17 with Canada, the rest in 15 other economies.
- 239 values at 203 fiscal year ends. For 81 companies the only values set aside are totals of commitments, which enter no measure; for 46 another item is set aside too.
- 1,330 rows of the company table by fiscal year left with them.
- 98 have a symbol in the key; 13 had months in the price table (955 months); 87 had a row still to fetch in the queue of the run, and 5 of its first 425 symbols were theirs.
- The largest by total assets among those that report in dollars: General Electric (one value: a possible loss from a dispute of 65 million euros in fiscal year 2016), Apache, Regeneron, Amphenol, Magna International, Biogen, Blackstone Mortgage Trust, Southern Copper, Iron Mountain, UGI.

### 4.4 What the AI did not read into the sentence

A company that reports every value in one currency other than the U.S. dollar stays. The pipeline converts none of its values either; its measures of two values are free of the currency, and its levels stand in its own currency (column `currency`). The table of sizes of 2026-11-27 names 875 companies that report in another currency than the dollar; 725 of them are covered now. **If the student meant U.S. dollars for all companies, these would leave too, and the AI needs to be told.**

### 4.5 To put a company back

Take its row out of `Companies left out of the collection.tsv`, build the coverage anew, and run stages 4, 6 and 14 (`Data collection pipeline.md`, section 9.3). Its unit of the master split has to be put back by hand from `Data splits/master/units taken out.csv`, with the side that stands there; no program does that. To put all 127 back, take out every row whose rule begins R4.

### 4.6 The other way, not built

The exchange rates of the BIS are on disk. A step that converts a value into the row's currency at the rate of its day or year would keep these companies. The student chose removal on 2026-11-30 when the AI reported that no conversion exists; the AI built none and did not start one.

## 5. The five covered companies without a row (answer 3)

| Company | What its filings state for the days left out | What was done |
|---|---|---|
| American Doctors Online, Inc. (1164191), fiscal years 2013 and 2014 | the tag for equity with non-controlling interests holds 2,439,034 and 1,500,954, above total assets; the owners' tag holds -16,318 and -911,296, which is total assets less total liabilities in each year | corrected: two rows |
| Maxima Group Inc. (1596448), fiscal year 2014 | equity 5,763 beside total assets of 320 and total liabilities of 6,083; three later quarterly reports state -5,763 for the same day | corrected: the sign is turned; one row |
| wShares Enhanced Gold ETF (1799858), fiscal year 2021 | the tag for equity holds 1,800,018, above total assets of 1,754,576; the tag for net assets holds 1,753,602, which is total assets less total liabilities | corrected: one row |
| Franklin Ethereum Trust (2011535), fiscal years ending March 2025 and March 2026 | as the fund above: the tag for net assets fits, the tag for equity does not | corrected: two rows |
| Kaskad Corp. (1680228), fiscal years ending May 2016 and May 2017 | the tag for total assets holds the same number as the tag for physical assets (3,249), and the tag for total liabilities (5,884) is current assets plus that number; no tag states the true total | not corrected; listed under rule R6 |

- **Errors:** all five had one; four are corrected from the report itself. Kaskad's cannot be settled from tagged facts. Its report text could settle it, and that text is not on disk.
- **Omissions:** none of the five has a symbol in the key, so none was or is a target of the price run.
- **Low information gain:** no filter of that kind takes a company out. The five are in tiers A and B.
- **Other rules:** none of R1 to R5 holds for any of them.
- **Rule R6** (new, `General tools/find_companies_to_leave_out.py`): every fiscal year end of the company was left out by stage 6, so the company has no row. It finds Kaskad Corp. alone. Without it Kaskad would stay a covered company that adds nothing to any table.

## 6. What is in force now

| | 2026-11-30, 22:48 | Now |
|---|---|---|
| Companies on the list of companies left out | 165 | 293 (156 by R1, 4 by R2, 5 by R3, 127 by R4, 1 by R6) |
| Covered companies (home economies) | 16,006 (64) | 15,878 (64) |
| Units of the master split in force (on the test side) | 21,152 (4,235) | 21,024 (4,205) |
| Units taken out, kept with their side | 165 | 293 (234 training, 59 test) |
| Fiscal years in the profit table (companies) | 129,629 (15,407) | 128,305 (15,279) |
| Values in the table of item values | 1,816,557 | 1,842,086 |
| Rows of the company table by fiscal year (companies) | 129,204 (15,074) | 127,899 (14,951) |
| Covered companies in neither company table | 5 | 0 |
| Rows of the table from report text (companies) | 1,031 (927) | 1,031 (927) |
| Months in the price table (companies) | 60,891 (484) | 59,936 (471) |
| The price tool's own queue: companies to fetch (symbols) | 7,940 (9,649) | 7,856 (9,550) |

The left column is that of the note of 2026-11-30 (`Ad hoc/2026-11-30 One annual report for each fiscal year, and years of accrual/note (written by the AI, 2026-11-30).md`); its numbers were printed and checked there. The sides of the split were not drawn again: `General tools/split_tool.py check --split-name master` decides the side of all 21,317 units of the draw anew (0 differ) and builds the units file of the draw again with its SHA-256, which begins 07cd151515aa9f1c. The economy tables did not change.

Every earlier table is kept in a folder of `Processed data/` whose name says why it was superseded. 41 price files of 36 listed companies are on disk; they are named in `Processed data/Companies left out/price files on disk of the 293 companies left out by 07.57 on 2026-12-01 (source files marked as dropped; none was deleted).tsv`. The AI deleted none.

## 7. The run of 16:00 on 2026-12-01

- **The queue file:** `Processed data/Price collection/price queue of the keyed draw, without the 293 companies left out by 07.57 on 2026-12-01 (rows left out, nothing else changed).tsv`: 7,984 rows; its SHA-256 begins d9293bb35750d53d. It is the queue of the keyed draw of 13:40 on 2026-11-30 (8,181 rows) without the 197 rows of the 293 companies. Order, ranks and chances are unchanged; the queue was not built anew.
- **The loop would pass the same rows over by itself:** from the queue file of 22:40 on 2026-11-30 it reads the same 7,984 rows and passes 87 over.
- **The command** is in the last section of `Work in progress.md`.

## 8. Checks

- Every `General tools/test_*.py` passes. New tests: stage 6 has 42 (13 new: the equity from the balance sheet, the three ways of reading a missing item, the time window, filings of other forms, a value in another currency that another filing states in the row's); stage 14 has 42 (4 new); stage 6b has 20 (3 new: R4 and R5 as rules, R6).
- `Checks/check_measure_tables.py`: 23 of 23. K21 looks at all 45,154 values read from another filing: none names the row's own report, none of a year begins on a day on which no period of the row begins. K22 works the 37 corrected equities out again. K23: no value of a covered company is set aside. K05 and K15 were changed with the rule. Each new check fails when its counted value is made wrong.
- `Checks/check_price_queue.py`: 18 of 18. Its checks C12 and C14 compared two numbers rounded to one decimal for equality; today the value lay at the edge of a rounding step (91.0503 here, 91.0 in the tool's table) and C12 failed although nothing was wrong. Both now ask that the value lies within 0.06 of the stated one. The failing run is kept beside the passing one.
- The two data checks of 2026-11-30, run on the rebuilt tables: the column check has 2 findings, the one cell of the text table with two dates, as before. The raw-file check found 0 entries not verified: 1,842,077 item values stand in the SEC's file as facts with the same tag, unit, date, value, filing date and form; the 9 equity values that stage 6 worked out stand there with the other sign; 128,129 profits were looked up and 176 are calculated.

## 9. Seen on the way and not changed (the student's to say)

- **Very large returns on assets.** Of 113,461 rows with a return on assets, 5,538 are above 10 in size, 1,692 above 100 and 474 above 1,000. Many are shells with total assets of a few dollars. Some may be reports that state part of their numbers in thousands or millions as if they were units, as the one in section 3.2 does; no test looks for that, and a threshold would be the student's to set.
- **Two sizes not converted.** The table of sizes in U.S. dollars of 2026-11-27 has no value for 2 covered companies because it found no yearly exchange rate (tenge 2025, dirham 2024). The BIS's yearly file on disk holds a rate for both. The table was not rebuilt.
- The points of sections 2.4, 2.5 and 3.4.

## 10. The numbers and where each was printed

| Number of | Value | Saved output of this folder (beginning of its name) | Text on the same line |
|---|---|---|---|
| values in force | 1842086 | stage 6, the run in force | rows written |
| values from another annual report, in force | 37233 | stage 6, the run in force | values read from another annual report than the row's |
| values from a filing of another form, in force | 7921 | stage 6, the run in force | values read from a filing of another form |
| fiscal year ends with a value read elsewhere | 29856 | stage 6, the run in force | fiscal years with a value read from another filing |
| companies with such a fiscal year end | 10284 | stage 6, the run in force | companies with a fiscal year that has a value read from another filing |
| covered companies read | 15878 | stage 6, the run in force | covered companies read |
| corrected by another annual report | 34 | stage 6, the run in force | fiscal years corrected by reading another annual report |
| companies of those | 31 | stage 6, the run in force | companies with a fiscal year corrected by reading another annual report |
| corrected from the own balance sheet | 37 | stage 6, the run in force | fiscal years corrected from the balance sheet of the same annual report |
| companies of those | 26 | stage 6, the run in force | companies with a fiscal year corrected from the balance sheet |
| left out | 36 | stage 6, the run in force | fiscal years left out because no annual report |
| companies of those | 32 | stage 6, the run in force | companies with a fiscal year left out |
| values read elsewhere, in all | 45154 | numbers of the tables before and now | values read from another filing in all |
| percent of all values | 2.45 | numbers of the tables before and now | percent of all values |
| fiscal year ends of the item table | 127758 | numbers of the tables before and now | item table \| values |
| companies of the item table | 14951 | numbers of the tables before and now | item table \| values |
| rows with an item read elsewhere, percent | 23.3 | numbers of the tables before and now | percent of the rows now |
| values from 10-Q | 6953 | numbers of the tables before and now | by the form of that filing |
| values from 10-Q/A | 439 | numbers of the tables before and now | by the form of that filing |
| values from 8-K | 246 | numbers of the tables before and now | by the form of that filing |
| companies of the text table | 927 | numbers of the tables before and now | table from report text |
| rows of the text table | 1031 | numbers of the tables before and now | table from report text |
| companies covered this morning | 16006 | count of the ways to read a missing item | covered companies |
| values, way none | 1816832 | count of the ways to read a missing item | count \| none \| values \| |
| annual report, without the period test | 37966 | count of the ways to read a missing item | without the period test \| values read from another annual report |
| annual report, with the test | 37706 | count of the ways to read a missing item | count \| agreeing reports \| values read from another annual report |
| annual report, then other filings | 37705 | count of the ways to read a missing item | then other filings \| values read from another annual report |
| other forms | 7971 | count of the ways to read a missing item | then other filings \| values read from a filing of another form |
| another family of forms | 114 | count of the ways to read a missing item | another family of forms than the row's \| all |
| another taxonomy | 44 | count of the ways to read a missing item | another taxonomy than the row's first value \| all |
| set aside, way none: values | 259 | count of the ways to read a missing item | count \| none \| values set aside in another currency |
| set aside, way none: companies | 136 | count of the ways to read a missing item | count \| none \| companies with such a value \| |
| rows in both tables | 127874 | numbers of the tables before and now | rows in both |
| C06 gained | 3279 | numbers of the tables before and now | C06_buybacks |
| C11 gained | 2366 | numbers of the tables before and now | C11_revenue |
| owners' equity gained | 2210 | numbers of the tables before and now | C03_equity_of_the_owners |
| C05 gained | 1908 | numbers of the tables before and now | C05_share_pay |
| B02 gained | 1568 | numbers of the tables before and now | B02_net_interest_income_against_total_assets |
| C12 gained | 1131 | numbers of the tables before and now | C12_physical_assets |
| C13 gained | 1106 | numbers of the tables before and now | C13_free_cash_flow |
| C07 gained | 1086 | numbers of the tables before and now | C07_capital_expenditure |
| C02 gained | 447 | numbers of the tables before and now | C02_total_assets |
| C16 gained | 435 | numbers of the tables before and now | C16_equity_against_total_assets |
| B03 gained | 339 | numbers of the tables before and now | B03_deposits_against_total_assets |
| C14 gained | 273 | numbers of the tables before and now | C14_return_on_assets |
| C04 gained | 229 | numbers of the tables before and now | C04_cash_from_operations |
| C03 gained | 215 | numbers of the tables before and now | C03_equity \| |
| C15 gained | 204 | numbers of the tables before and now | C15_return_on_equity |
| I01 gained | 51 | numbers of the tables before and now | I01_claims_against_premiums |
| B01 gained | 45 | numbers of the tables before and now | B01_efficiency_ratio |
| B01 changed | 174 | numbers of the tables before and now | B01_efficiency_ratio |
| B02 changed | 10 | numbers of the tables before and now | B02_net_interest_income_against_total_assets |
| rows with a level lost or changed | 5 | numbers of the tables before and now | rows in which a level (C01 to C12) lost its value or changed |
| left out yesterday | 63 | the 63 fiscal year ends left out | left out \| fiscal year ends |
| equity above total assets | 45 | the 63 fiscal year ends left out | count \| contradiction \| equity above total assets \| |
| physical assets above total assets | 12 | the 63 fiscal year ends left out | count \| contradiction \| physical assets, net, above total assets \| |
| total assets below zero | 3 | the 63 fiscal year ends left out | count \| contradiction \| total assets below zero \| |
| another equity tag fits | 23 | the 63 fiscal year ends left out | another equity tag of the same report equals A - L |
| sign wrong | 2 | the 63 fiscal year ends left out | its sign is wrong |
| no total liabilities | 6 | the 63 fiscal year ends left out | no total liabilities in the report |
| none of these | 15 | the 63 fiscal year ends left out | count \| class \| none of these |
| another filing without the contradiction | 26 | the 63 fiscal year ends left out | another filing states total assets and an equity that is not above them |
| own balance sheet, left out before | 24 | numbers of the tables before and now | of them left out before |
| own balance sheet, corrected before | 13 | numbers of the tables before and now | of them corrected before by reading another annual report |
| rows only now | 25 | numbers of the tables before and now | rows only now 25 |
| R4 companies | 127 | search for companies to leave out, run of | R4, a report states a money value only in another currency |
| R5 companies | 0 | search for companies to leave out, run of | R5, a money item other than a purchase obligation |
| set aside in the first run: values | 239 | who the rules R4 to R6 find | values set aside \| values |
| companies found | 128 | who the rules R4 to R6 find | companies \| 128 |
| on the training side | 98 | who the rules R4 to R6 find | by side of the master split |
| on the test side | 30 | who the rules R4 to R6 find | by side of the master split |
| United States | 45 | who the rules R4 to R6 find | by home economy |
| China | 31 | who the rules R4 to R6 find | by home economy |
| Canada | 17 | who the rules R4 to R6 find | by home economy |
| fiscal year ends with a value set aside | 203 | who the rules R4 to R6 find | fiscal year ends with such a value |
| only commitments | 81 | who the rules R4 to R6 find | companies with only totals of commitments set aside |
| another item too | 46 | who the rules R4 to R6 find | companies with another item set aside |
| rows of the company table | 1330 | who the rules R4 to R6 find | company table by fiscal year |
| with a symbol | 98 | who the rules R4 to R6 find | companies with a symbol in the key |
| months in the price table | 955 | who the rules R4 to R6 find | with months in the price table |
| with a row still to fetch | 87 | who the rules R4 to R6 find | with a row still to fetch |
| size table rows | 875 | sizes that the table of 2026-11-27 | sizes table \| rows |
| of them covered now | 725 | sizes that the table of 2026-11-27 | companies of the table that are covered |
| list | 293 | the list of companies left out by rule | companies 293 |
| R1 | 156 | the list of companies left out by rule | R1 the profit by fiscal year |
| R2 | 4 | the list of companies left out by rule | R2 a purchase obligation |
| R3 | 5 | the list of companies left out by rule | R3 the money values |
| R6 | 1 | the list of companies left out by rule | R6 every fiscal year end |
| home economies | 64 | numbers of the tables before and now | home economies with a covered company |
| units in force | 21024 | check of the master split | units in force |
| on the test side | 4205 | check of the master split | units in force |
| taken out, training | 234 | check of the master split | units taken out |
| taken out, test | 59 | check of the master split | units taken out |
| units of the draw | 21317 | check of the master split | sides that differ from a fresh calculation |
| SHA-256 of the draw | 07cd151515aa9f1c | check of the master split | as drawn |
| fiscal years of the profit table | 128305 | stage 4, the run in force | periods \| fiscal years \| |
| companies of the profit table | 15279 | stage 4, the run in force | profit found for at least one fiscal year |
| rows of the company table | 127899 | stage 14, company tables | in the table by fiscal year |
| months of the price table | 59936 | stage 14, price tables | prices \| rows |
| companies of the price table | 471 | stage 14, price tables | covered companies with a row in the price table |
| companies to fetch | 7856 | price tool, weights and queue | to fetch at the provider |
| symbols to fetch | 9550 | price tool, weights and queue | symbols to fetch, each counted once |
| price files of listed companies | 41 | price files on disk of the companies left out, run of | of them with the file on disk |
| listed companies with a price file | 36 | price files on disk of the companies left out, run of | companies 36 |
| rows of the new queue | 7984 | queue for the run without the 293 | written \| |
| rows of the queue as drawn | 8181 | queue for the run without the 293 | queue \| rows 8181 |
| rows of the listed companies | 197 | queue for the run without the 293 | rows of the 293 companies left out |
| SHA-256 of the new queue | d9293bb35750d53d | queue for the run without the 293 | written \| |
| checks of the tables | 23 | check of the tables of measures | checks \| |
| equity values worked out, verified | 9 | raw-file check on the rebuilt tables | an equity that stage 6 worked out |
| item values verified as facts | 1842077 | raw-file check on the rebuilt tables | the fact stands in the SEC's file with the same tag |
| profits looked up | 128129 | raw-file check on the rebuilt tables | S2 profit \| verified \| a fact |
| profits calculated | 176 | raw-file check on the rebuilt tables | calculated from several facts |
| entries not verified | 0 | raw-file check on the rebuilt tables | total \| entries not verified |
| findings of the column check | 2 | column check on the rebuilt tables | total \| findings |
| checks of the queue | 18 | check of the price queue with a tolerance | checks \| |
| percent worked out in C12 | 91.0503 | check of the price queue with a tolerance | C12 |
| rows with a return on assets | 113461 | very large returns on assets | with a return on assets |
| above 10 | 5538 | very large returns on assets | above 10 in size |
| above 100 | 1692 | very large returns on assets | above 100 in size |
| above 1,000 | 474 | very large returns on assets | above 1000 in size |
