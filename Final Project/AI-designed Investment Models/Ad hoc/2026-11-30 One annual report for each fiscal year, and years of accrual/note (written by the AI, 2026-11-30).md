# One annual report for each fiscal year, profits listed by their period, and the companies taken out of the data sets

Written by the AI (Claude Fable 5.2) on 2026-11-30, after the student's message of 21:42 (decision record, entry 461; the work is entry 462). The student has not read or confirmed this note. Every number below was printed by a program; section 10 names the output and the line for each, and `check_note_numbers.py` of this folder looks each one up again.

Words: a **fiscal year end** is the last day of a fiscal year of one company. A **row** is one company and one fiscal year end in the company table by fiscal year. A **report** is one annual report as filed with the SEC (forms 10-K, 20-F, 40-F and their amendments), named by its number at the SEC. "Before" means the tables in force at 21:03 on 2026-11-30.

## 0. In short

- **Total assets and equity are aligned.** Every value of a fiscal year end is now read from one annual report, in one currency. Before, 43,133 of 129,199 fiscal year ends held values of reports filed on different days; now none does.
- **Rows that could not be true:** 46 fiscal year ends were corrected by reading another report, and 63 fiscal year ends of 48 companies were left out because no report states values for them that can be true together.
- **Profits are listed by the period in which they were accrued:** first day, last day, the calendar year in which most of the days lie, and the fiscal year before. No period was merged or dropped. The price tool pairs fiscal years by these periods and in one currency.
- **165 companies are left out** (159 before, six more now) and are out of the list of companies and of the master split. No side of the split was drawn again.
- **Your question:** it is not true that such companies can only be found after the whole pipeline has run. They are found from the SEC's file on disk before any request or token is spent on them (section 6).
- **The run of 2026-12-01 needs a new queue file** (section 7).

## 1. What was ordered, and how each order was read

The student's words are in entry 461 and in `Log evidence/Your messages word for word (2026-11-30, forty-fifth copy, transcript beginning 97b6682f).md`, message 71. The readings are the AI's.

| Order | Read as |
|---|---|
| Align the assets and equity by the date on which the values were valid and truthful; correct the rows with errors if they can be corrected, otherwise remove them | Both values are dated on the fiscal year end already. What was not aligned is the report each was read from. Stage 6 now chooses the report first and reads every value of a fiscal year end from it. "Rows with errors" are rows whose values cannot be true on one balance sheet: total assets below zero, equity above total assets, physical assets (net) above total assets |
| List profits under the year they were accrued; for fiscal year ends less than 350 days apart keep the filings as the source of truth | Stage 4 writes the period of each profit as the filing states it, and the calendar year in which most of its days lie. No period is merged or dropped. "The mistakes you found" are the faults of naming and pairing fiscal years of entry 458, finding 5 |
| The four companies whose purchase obligations cannot be turned into amounts are removed and barred | They are on the list since 20:58. Their rows are now also out of the list of companies and of the master split |
| Remove the companies that use more than one currency over fiscal years from every data set | The 155 of rule R1 were out of the list of targets. A third rule, R3, covers a company whose other values stand in more than one currency over the years. All listed companies are out of the list of companies and of the master split |
| Commit | After the checks, without a push |

## 2. Total assets and equity: one annual report for each fiscal year

### 2.1 What was wrong

Stage 6 chose the tag first and then the report: for each item it took its preferred tag from the report that was filed first with that tag. Total assets usually came from the annual report of the year itself. Equity often came from a later report, because the preferred tag for equity (the total including non-controlling interests) was first used in a later report that repeats the earlier year. If the later report restated the year, the two values of one row belonged to two versions of the balance sheet.

Stage 4 did the same for the profit: a figure of its first method from a later report was taken before a figure of its second method from the report filed first.

### 2.2 The rule now

1. For each fiscal year end the annual reports that state a profit figure are taken in the order in which they were filed. The profit is read from the first of them in which one of the nine methods gives a value (stage 4, `General tools/find_company_profit.py`).
2. Every item of that fiscal year end is read from the same report (stage 6, `General tools/find_item_values.py`). Within the report the tags are tried in their order, as before. A fiscal year end without a profit is read from the report filed first that holds a value for it.
3. The currency of the row is the currency of its profit. A value that the report states only in another unit is set aside into a table of its own and is in no table of measures.
4. An item that the report does not hold has no value (section 5 is about this).
5. A measure of two values (return on assets, return on equity, equity against total assets, free cash flow, the bank and insurer measures) is built only from two values of one report in one currency (stage 14, `General tools/build_measure_tables.py`).

Each row of the company table now names its report (`report`) and the day on which it was filed (`date_filed`).

### 2.3 Rows that could not be true

| | Before | Now |
|---|---|---|
| Fiscal year ends with total assets below zero | 10 | 0 |
| Fiscal year ends with equity above total assets | 201 | 0 |
| Fiscal year ends with physical assets (a net tag) above total assets | 190 | 0 |

- **Corrected: 46 fiscal year ends.** The report filed first states values that contradict each other, and a later report holds the items for the same day without the contradiction. The whole row is read from the later report. In 71 rows of the company table the profit and the items come from two reports (a corrected row, or a row whose profit report holds no item); return on assets and return on equity are not built there, and the column notes says why.
- **Left out: 63 fiscal year ends of 48 companies.** No annual report states values for the day that can be true together: 46 with equity above total assets, 14 with physical assets above total assets, 6 with total assets below zero (a fiscal year end can have more than one). Such a fiscal year end has no row in the item table and none in the company table; 58 of the 63 had a profit. The list with the values is `Processed data/Company item values/fiscal years corrected or left out.tsv`.
- **Five covered companies have no row left,** because every one of their fiscal year ends was left out (equity above total assets in each). None has a stock symbol in the key, so none is in the queue of the run.
- The earlier count of 349 fiscal year ends with physical assets above total assets included a tag for physical assets before depreciation, which can stand above total assets. It is not tested.

### 2.4 What it changed in the values

Counted for the 16,012 companies covered at 22:12, against the 1,870,450 values of before:

| | Values | Share of the values of before |
|---|---|---|
| The same value | 1,809,103 | 96.7 percent |
| Another value or unit | 5,776 | 0.3 percent |
| A value before, none now (the row's report does not hold the item) | 55,571 | 3.0 percent |
| A value now, none before | 2,545 | |

For total assets the three counts are 116,505, 203 and 449; for equity 125,982, 1,257 and 440. In 123 fiscal year ends physical assets came from a net tag before and come from the tag before depreciation now, and in 432 capital expenditure came from a main tag before and is the largest of the other tags of its family now: in those rows the row's report holds only the weaker tag. The column method of the item table says which tag stands behind a value.

The profit changed in 826 of 127,531 fiscal years of covered companies, and 2 calculated profits are gone because their two facts come from two reports.

## 3. Profits under the period in which they were accrued

### 3.1 The columns

`Processed data/Company profit/profit by company and year.tsv` now has, for each profit: `period_start`, `fiscal_year_end`, `days_from_first_to_last_day`, `year_of_accrual`, `days_in_the_year_of_accrual`, `report`, `fiscal_year_before`, `days_between_the_fiscal_year_before_and_this_period` and `days_shared_with_another_period`. The company table by fiscal year carries the same columns.

- **The year of accrual** is the calendar year in which most days of the period lie. For 19,920 of the 129,629 fiscal years in the table it is not the calendar year of the fiscal year end. A fiscal year from July to June has 184 of its days in the earlier year: it is listed under the earlier year, and the column beside it shows that the split is close to half.
- **The fiscal year before** is the listed period that ends at most seven days from the day before this period begins. 112,910 fiscal years have one; 112,612 of them begin exactly on the day after.

### 3.2 Fiscal year ends less than 350 days apart

Nothing was merged or dropped. Each period stays under the dates of its filing, and `days_shared_with_another_period` marks 2,227 fiscal years that overlap another listed period of the same company; 515 of them share 300 days or more. Among the covered companies 122 pairs of fiscal year ends lie 1 to 10 days apart and 1,084 pairs lie 11 to 349 days apart. A keyed sample of ten pairs was printed with its facts (the output is in this folder). Of the five pairs that lie 1 to 10 days apart, four state the same profit under two end dates and one states two different profits in reports of two different years. In all five pairs that lie 11 to 349 days apart, a report filed later states a period that overlaps the earlier fiscal year, with another profit. Why a company's reports do so (a merger, a changed fiscal year) was not looked up.

A reader who wants one profit for each year must choose among overlapping periods. No program chooses for the reader.

### 3.3 The mistakes corrected

- **`profit_outcomes` of `General tools/price_collection.py`** filed a profit under the calendar year of its fiscal year end. It now counts each fiscal year under its year of accrual and pairs a fiscal year only with its fiscal year before, in one currency. The weights of the price tool's own queue moved little: the weight of size from 0.2333 to 0.2321, the rho from 0.5644 to 0.5641 (this includes the six companies that left). The queue of the keyed draw, which orders the run, does not use these weights.
- **The table from report text** grouped its rows by the calendar year of the period end and called it "year". The column is now `year_as_named_in_the_text_run`, and `year_of_accrual` is worked out from the period end and the months of the flows where both are recorded (304 of 1,031 rows).
- **Not changed:** three one-off programs of earlier notes pair years by the calendar year of the fiscal year end. They are records of what was computed then and read tables that are kept.

## 4. The companies left out: 165, and out of the master split

| Rule | Companies |
|---|---|
| R1: the profit stands in more than one currency over the fiscal years | 156 |
| R2: a purchase obligation tagged in a unit that is no currency | 4 |
| R3: the values stand in more than one currency over the fiscal years in another way | 5 |

- **Six are new** (found at 22:27). Five have one or two fiscal years in another currency than the rest (rule R3). One (company 1009922) falls under rule R1 because the report filed first for its fiscal year 2018 tags the figures in U.S. dollars, and its other reports in Canadian dollars; two later reports tag the same number in Canadian dollars (the facts are printed in a file of this folder). The rule as ordered leaves the company out; taking its row out of the list puts it back.
- **Why six and not 269.** The 269 companies that the earlier note counted as mixing currencies "otherwise" were counted on tables whose rows could hold values of several reports. With one report and one currency for each row, 259 values of 136 companies are set aside because their report states them only in another currency; those companies keep their other values and stay.
- **Out of the master split.** `General tools/find_companies_to_leave_out.py take-out` took the 165 companies out of the list of companies (21,152 rows now) and out of the units of the master split (21,152 in force, 4,235 on the test side; 136 of the 165 were on the training side and 29 on the test side). The side of every company that stays is the side of the draw of 2026-11-25. The check of the split builds the units file of the draw again from the units in force and the units taken out, and its SHA-256 is the one recorded at the draw.
- **Still on disk:** 27 price files of 23 listed companies, fetched before the companies were listed. They are named in `Processed data/Companies left out/`. By the student's rule of entry 234 a dropped company's source files need not be removed; the AI deletes none.

## 5. A choice of the student's: an item that the row's report does not hold

With one report for each row, 55,571 values of before are gone: the row's report does not hold the item, and another report does. Stage 6 has an option, `--fallback "agreeing reports"`, that reads such an item from another annual report if that report states the same total assets, equity, total liabilities, cash from operations and revenue as the row's report (at least one of them in common) and holds no contradiction itself. It is not in force.

| | Rule in force (no fallback) | With the option |
|---|---|---|
| Values of before that are gone | 55,571 (3.0 percent) | 17,593 (0.9 percent) |
| Values that come from a second report | 0 | 37,981, each marked in its note |

The rule in force is the plain reading of the order: every value of a row from one report. The option keeps more values at the price of rows that are no longer from one report. Switching is one run of stage 6 and of the company tables of stage 14; stage 6 took a little over four minutes today.

## 6. The question on finding such companies beforehand

"Is it true that there is no method that would preemptively remove such companies from the data pipeline with a lower cost in terms of tokens and API call counts versus removing them after running the full pipeline and executing checks?"

No, that is not true, and the pipeline does not work that way.

- **The search costs no request and no token.** It reads two tables that are made from the SEC's file of all company facts, which is one download for all companies and is on disk. It runs after stages 4 and 6 and before the three stages that send a request for each company or start an agent (the report texts, the agent reads, the prices).
- **It cannot be made cheaper in requests or tokens,** because it already costs none. It cannot run earlier than stage 4 either: the currency of a company's profits is not known before its facts are read, and the list of companies of stage 1 holds no currency.
- **What was spent cannot be had back:** 27 price files were fetched for 23 of these companies before the rules existed.
- **What the AI wrote at 21:27** was about converting currencies, not about finding the companies: no conversion was built, because the order ruled out methods that cost more than a correction after the fact.
- **Three places are new today:** stage 1 writes no row for a listed company, stage 4 does not read one, and the fetch loop passes over every queue row of one, whatever queue file it is given.

## 7. The run of 2026-12-01

The queue file written at 21:00 lacks the six companies of 22:27 (four rows; one of the first 425 symbols would have gone to one of them). A third file was written, without the 110 rows of the 165 companies: 8,071 rows, the first 425 symbols reach rank 524, none of them for a listed company. The command is in the last section of `Work in progress.md`.

The loop now also passes over listed companies by itself: with any of the three queue files it reads the same 8,071 rows.

## 8. Checks

- **Tests of the tools:** all pass. New or changed: stage 4 (11 tests, new file), stage 6 (29), stage 6b (17), stage 14 (38), the split tool (46), the price tool (43), the coverage (32).
- **`Checks/check_measure_tables.py`:** 20 of 20. Six are new and count the rules of this note anew from the tables, without the builders' code: one report and one unit for each fiscal year end; no row for a fiscal year end left out; no contradiction left; no covered company in two currencies; the year of accrual counted day by day and the fiscal year before searched anew for a sample of 478 rows.
- **`Checks/check_price_queue.py`:** 18 of 18. **The split:** 0 failures.
- **The two data checks of 2026-11-30 on the rebuilt tables:** the column check found 2 findings in 125 tables, both the one cell of the table from report text that holds two dates, as before. The raw-file check found every entry in its raw file: 0 not verified.

## 9. What was not done, and what is the student's to say

- **Not done:** no request was sent; no downloaded file was deleted; the economy tables were not built again (the same 64 home economies are covered); the notes of earlier work today were not changed, and four of their checks no longer match the tables, as before.
- **The student's to say:** the option of section 5; whether the five covered companies without a row stay in the list of targets; whether a company with one fiscal year in another currency is left out as a whole (the rule as ordered) or loses only that fiscal year; return on equity where equity is below zero; the 27 price files.
- **A limit of the rule on rows that cannot be true:** it tests three relations. A row can be wrong in a way that these do not show.
- **A limit of "the report filed first":** it is the report in which a value first became public. A later report may correct an error of the first one. The rule takes the first, and takes a later one only where the first contradicts itself.

## 10. The numbers and where each was printed

Files are in this folder unless a path is given. `check_note_numbers.py` reads this table: each value must stand in the named file on a line that holds the text of the last column.

| Number | Value | File | Text of the line |
|---|---|---|---|
| fiscal year ends before | 129199 | count of the change, second run | before: fiscal year ends with a value |
| of them with values of reports filed on different days | 43133 | count of the change, second run | before: rows whose values come from reports filed on different days |
| now from more than one report | 0 | count of the change, second run | now (none): rows whose values come from more than one report (must be 0) |
| equity above total assets before | 201 | count of the change, second run | before: rows with equity above total assets |
| physical assets above total assets before | 190 | count of the change, second run | before: rows with physical assets, net, above total assets |
| total assets below zero before | 10 | count of the change, second run | before: rows with total assets below zero |
| values before | 1870450 | count of the change, second run | before: values |
| the same value | 1809103 | count of the change, second run | item (none) \| ALL ITEMS |
| another value or unit | 5776 | count of the change, second run | item (none) \| ALL ITEMS |
| a value before, none now | 55571 | count of the change, second run | item (none) \| ALL ITEMS |
| a value now, none before | 2545 | count of the change, second run | item (none) \| ALL ITEMS |
| total assets, the same | 116505 | count of the change, second run | item (none) \| C02 |
| total assets, another | 203 | count of the change, second run | item (none) \| C02 |
| total assets, gone | 449 | count of the change, second run | item (none) \| C02 |
| equity, the same | 125982 | count of the change, second run | item (none) \| C03 |
| equity, another | 1257 | count of the change, second run | item (none) \| C03 |
| equity, gone | 440 | count of the change, second run | item (none) \| C03 |
| physical assets, net before and gross now | 123 | count of the change, second run | now (none): C12 was a net tag before and is the gross tag now |
| capital expenditure, main tag before and family now | 432 | count of the change, second run | now (none): C07 was a main tag before and is the largest of the family now |
| profits with another value or unit | 826 | count of the change, second run | profit: fiscal years with another value or unit now |
| profits of covered companies before | 127531 | count of the change, second run | profit: fiscal years before \| |
| calculated profits gone | 2 | count of the change, second run | profit: fiscal years before that have no profit now |
| with the option: values gone | 17593 | count of the change, second run | item (agreeing reports) \| ALL ITEMS |
| corrected | 46 | numbers of the tables before and now | now \| fiscal years corrected or left out |
| left out | 63 | numbers of the tables before and now | now \| fiscal years corrected or left out |
| companies with a fiscal year end left out | 48 | numbers of the tables before and now | now \| fiscal years corrected or left out |
| left out, equity above total assets | 46 | numbers of the tables before and now | now \| fiscal years corrected or left out |
| left out, physical assets above total assets | 14 | numbers of the tables before and now | now \| fiscal years corrected or left out |
| left out, total assets below zero | 6 | numbers of the tables before and now | now \| fiscal years corrected or left out |
| values set aside | 259 | numbers of the tables before and now | now \| values set aside |
| companies with a value set aside | 136 | numbers of the tables before and now | now \| values set aside |
| fiscal years in the profit table | 129629 | numbers of the tables before and now | now \| periods of the profit table |
| year of accrual is not the year of the end | 19920 | numbers of the tables before and now | now \| periods of the profit table |
| with a fiscal year before | 112910 | numbers of the tables before and now | now \| periods of the profit table |
| begin on the day after | 112612 | numbers of the tables before and now | now \| periods of the profit table |
| share days with another period | 2227 | numbers of the tables before and now | now \| periods of the profit table |
| share 300 days or more | 515 | numbers of the tables before and now | now \| periods of the profit table |
| companies left out | 165 | numbers of the tables before and now | now \| list of companies left out |
| by rule R1 | 156 | numbers of the tables before and now | now \| list of companies left out |
| by rule R3 | 5 | numbers of the tables before and now | now \| list of companies left out |
| units in force | 21152 | numbers of the tables before and now | now \| master split |
| units in force on the test side | 4235 | numbers of the tables before and now | now \| master split |
| units taken out on the test side | 29 | numbers of the tables before and now | now \| master split |
| covered companies now | 16006 | numbers of the tables before and now | now \| coverage |
| home economies now | 64 | numbers of the tables before and now | now \| coverage |
| rows of the company table now | 129204 | numbers of the tables before and now | now \| company table by fiscal year |
| price files of companies left out | 27 | queue for the run, source files | sources \| pairs of a company left out |
| companies with such a file | 23 | queue for the run, source files | sources \| pairs of a company left out |
| rows of the queue for the run | 8071 | queue for the run, source files | written \| Processed data/Price collection |
| rank reached by the first 425 symbols | 524 | queue for the run, source files | queue \| the queue without the companies left out |
| rows of the 165 companies in the queue | 110 | queue for the run, source files | queue \| rows 8181 |
| covered companies without a row | 5 | queue for the run, source files | no row \| covered companies 16006 |
| rows the loop reads from each queue file | 8071 | the loop's reading of the queue files | queue file \| price queue of the keyed draw.tsv |
| sides that differ from a fresh calculation | 0 | check of the master split after the take-out | units \| 21317 |
| units taken out that were on the training side | 136 | check of the master split after the take-out | units taken out \| 165 |
| rows whose profit and items come from two reports | 71 | stage 14, company tables | rows whose profit was read from another annual report than the items |
| fiscal year ends left out that had a profit | 58 | stage 14, company tables | of those, fiscal year ends with a profit in the profit table |
| rows from report text with a year of accrual | 304 | stage 14, company tables | rows from report text with a value \| year_of_accrual |
| rows of the table from report text | 1031 | stage 14, company tables | in the table from report text 927 |
| companies in the company table by fiscal year | 15074 | stage 14, company tables | companies \| covered 16006 |
| with the option: values from a second report | 37981 | count of the change, second run | now (agreeing reports): values read from another annual report than the row's |
| weight of size before | 0.2333 | price tool, weights and queue of 2026-11-30 21.03 | weights used \| home_economy 0.0573 |
| rho before | 0.5644 | price tool, weights and queue of 2026-11-30 21.03 | weights used \| home_economy 0.0573 |
| weight of size now | 0.2321 | price tool, weights and queue of 2026-11-30 22.39 | weights used \| home_economy 0.0561 \| |
| rho now | 0.5641 | price tool, weights and queue of 2026-11-30 22.39 | weights used \| home_economy 0.0561 \| |
| pairs of fiscal year ends 1 to 10 days apart | 122 | ten cases of fiscal year ends | cases \| 1 to 10 days |
| pairs 11 to 349 days apart | 1084 | ten cases of fiscal year ends | cases \| 1 to 10 days |
| findings of the column check | 2 | column check on the rebuilt tables | total \| findings |
| tables read by the column check | 125 | column check on the rebuilt tables | A \| tables read |
| entries not verified by the raw-file check | 0 | raw-file check on the rebuilt tables | total \| entries not verified |
| item values found in the SEC's file | 1816557 | raw-file check on the rebuilt tables | S1 item values \| verified |
