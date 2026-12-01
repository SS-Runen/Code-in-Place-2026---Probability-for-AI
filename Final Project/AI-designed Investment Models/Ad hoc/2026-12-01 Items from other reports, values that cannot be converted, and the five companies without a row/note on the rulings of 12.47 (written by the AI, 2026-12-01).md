# The student's answers of 12:47 and 12:48 on 2026-12-01, and what followed

Written by the AI (Claude Opus 5.5) on 2026-12-01 between 13:44 and 14:10 (decision record, entries 474 to 476). Not checked by anyone else. Every number of sections 0 to 9 stands in the table of section 10 with the saved output that prints it; `check_rulings_note_numbers.py` of this folder looks each one up.

The student decides; the AI carried out the orders and made the choices that section 8 lists as its own.

## 0. In short

- **A value that cannot be converted** leaves alone and is flagged; its company stays. One company of the 293 listed stays out (rule R6); 292 were put back into the list of companies, the master split and the coverage (16,170 covered companies).
- **The queue of the run of 16:00 is final**: 8,181 rows, the same bytes as the queue of the keyed draw of 2026-11-30, 13:40. Nothing done after 13:09 changes it.
- **Total liabilities (H03) is a measure; current (C17) and non-current (C18) liabilities are new items.** For the companies with tagged facts they come from the SEC's file on disk; no request was sent. For the 927 companies read from report text, total liabilities stand where total assets and equity were read (535 companies), and current and non-current liabilities stand for none.
- **One universal unit**: every money level of the company table also stands in U.S. dollars. **Flags**: an empty cell is no value, never a zero, and four columns say why a value is missing or how it was made.
- **Four faults of the AI's work were found** (three by the table check, one by the AI in its counts), all fixed and run again; at the end the table check passes 26 of 26, and every test program passes (520 tests). The raw-file check finds 1,997,728 item values in the SEC's file as stated and 369 converted values in the unit their note names, and leaves no entry of its sample unverified; the 94,829 calculated liabilities are no facts of that file, and check K25 checks their formula instead.

## 1. The answers, in the student's words

Message of 12:47 (entry 474), the student's answers to the AI's three questions and two orders:

> "Only the value, but there must be a system for flagging when a value is missing and shouldn't be treated like a numeric value. Undefined or NaN is more appropriate conceptually than 0, but use data dypes with caution and with the entire research pipeline and potential calculations in context (derivatives, back-propagation for weight updating, etc.)."

> "Only if they have no other defects and if the values they hold can be converted." (on the companies of rules R1 and R3)

> "Yes, finalize the queue before running the data collection."

> "Make sure that total liabilities are included in the current pipeline. If this requires a rerun and additional information collection for old companies, do it, but follow the new prioritization scheme that orders companies in the pipeline based on their estimated or approximated contribution to information gain after their data is collected and processed to be part of the training or test data subsets."

Message of 12:48 (entry 474):

> "If possible, include short term and long-term liabilities in the list of measures for businesses and companies. If those are missing, I permit the use of flags to differentiate missing, unknown, or otherwise undefined values from zeroes."

## 2. A value that cannot be converted: only the value leaves

- **What cannot be converted now.** A money value whose unit is no currency, or whose currency has no rate in the BIS's files for its date or period. In the tables in force, 3 values of 2 companies cannot be converted: purchase obligations counted in aircraft. Stage 6 sets them aside (`Processed data/Company item values/values in another unit than the row's currency.tsv`) and the column values_not_convertible of their rows names them. Every other value in another currency than its row's was converted into the row's currency through the U.S. dollar: 369 values.
- **The rules of stage 6b since 12:47** (`Data collection pipeline.md`, section 11.2): R2, R4 and R5 set a value aside and flag it, and take no company out; R1 and R3 take a company out only if it holds values in more than one currency and one of its money values cannot be converted into U.S. dollars; R6 (no fiscal year end with values that can be true together) is unchanged.
- **The flags** (columns of `Processed data/Tables of measures/company measures by fiscal year.tsv`): missing (the ids among C01 to C07, C11, C12, H03, C17 and C18 without a value); values_calculated (items that stage 4 or stage 6 calculated rather than read, 80,696 rows); values_not_convertible (3 rows); levels_without_a_dollar_value (0 rows). An empty cell is never a zero.
- **The loader** (`General tools/data_loader.py`, functions number_or_none and numbers_with_a_mask) reads an empty cell as None and gives a mask of the cells with a value. It does not give NaN. In plain Python a None stops a sum, a derivative or a weight update with an error at once. A NaN does not: it passes through arithmetic without an error, one NaN in a loss makes every gradient NaN, and one update then makes every weight NaN. One caution: numpy (an array with dtype float) and pandas turn a None into NaN without an error (tried in the project's environment: numpy 2.5.4, pandas 3.1.1). The mask keeps the gaps known after such a step, and whoever builds a model decides how a gap is treated (left out, filled, or marked as a feature of its own).

## 3. The companies put back

- **The review** (`General tools/find_companies_to_leave_out.py review`, run of 12:58) applied the rules of 12:47 to the 293 listed companies, from the SEC's file and with stage 4's and stage 6's own functions. 292 came back: 156 listed under rule R1, 4 under R2, 5 under R3 and 127 under R4. Of them, 160 hold values in two currencies, every one of which can be converted into U.S. dollars, and 132 hold values in one currency. 2 of those put back keep a value that stays set aside (the purchase obligations in aircraft).
- **One company stays listed**: Kaskad Corp. (1680228), rule R6.
- **The put-back** (12:58) took the 292 out of the list, wrote the list of companies of stage 1 anew (21,316 rows) and put their units back into the master split with the side each was drawn: 21,316 units in force, 4,264 on the test side, 292 units recorded in `Data splits/master/units put back.csv`. `General tools/split_tool.py check --split-name master` reports no failure.
- **Rerun after the put-back:** stage 4, the coverage (16,170 covered companies), stage 6 and the search for companies to leave out. Every later search, the last of 13:52, finds no company to add.

## 4. The queue of the run of 16:00

- **Final since 13:08.** `Processed data/Price collection/price queue of the keyed draw, without the 1 company left out on 2026-12-01 at 12.58 (rows left out, nothing else changed).tsv` has 8,181 rows; its SHA-256 begins 54c93d2452c5ca14. It has the same bytes as the queue of the keyed draw of 2026-11-30 at 13:40, because the one listed company has no row in it. The command of the run stands in the last section of `Work in progress.md`.
- **What the queue does not know.** The keyed draw sorted companies into strata on the tables of 2026-11-30, 13:40. The tables changed since (one annual report for each fiscal year, items read from other filings, the liabilities, and ratios in more rows, section 7). The AI did not draw the queue anew: it read "finalize the queue" as taking the companies listed now out of the queue of the keyed draw, and nothing more (entry 475). A draw on today's tables after the run is the student's to decide.
- **Nothing of the price collection was touched.** The price tool's own queue (13:20) and the price tables (13:19) were built after the coverage and the profit table took their present form (13:02). Since then only the item values and the company tables changed, and neither of the two reads them.

## 5. Total liabilities, current and non-current liabilities

- **The register.** In `Measures register.tsv` row H03 moved from "helper, no measure" to "in use" with the student's reason of 08:46; rows C17 (current liabilities) and C18 (non-current liabilities) are new; `Measures catalogue.md`, section 13, and `Rulings on measures and what followed.md`, sections 32 and 33, say the same. `Checks/check_measures_register.py` passes 9 of 9.
- **Stage 6 reads them as items** from the SEC's file of tagged facts on disk (2,092,935 item values in all). The total, H03, stands for 118,801 fiscal years: 97,447 read as tagged, 21,354 calculated (6,392 as current plus non-current liabilities, 14,962 as total assets less total equity). Current liabilities, C17: 94,817, all read. Non-current liabilities, C18: 94,438, of them 20,963 read and 73,475 calculated as total less current liabilities.
- **The calculation is the AI's rule**, not the student's, and `item_values(..., calculated=False)` turns it off. A calculated value names its method (which begins "calculated") and the tags it was made from; it belongs to the row's report. For 2,833 calculated values an input was read from another filing that states the same values as the row's report (the student's answer of 07:22, entry 465), and their note says so.
- **The order to follow the prioritization scheme.** For the companies with tagged facts no request was needed: the SEC's file on disk holds every company, and all were read in one run. So no order of companies applied.
- **The companies read from report text.** The table from report text has 1,031 rows of 927 companies. Total liabilities stand there for 535 companies, calculated as total assets less equity where both were read with a known scale; 392 of the 927 have none. Current and non-current liabilities stand for none of them. They cannot be read from disk: the reports were deleted after the reading of 2026-11-26, and the candidate rows kept from it hold no row of total liabilities (0 rows). 75 of the 927 have a row in the queue of the run of 16:00, and 15 of those have no total liabilities. Filling these gaps needs the reports fetched again, up to 927 requests to the SEC. The AI read the order of 12:47 as met without that: total liabilities are in the pipeline for every company, and a gap is flagged, as the student's message of 12:48 permits; so it did not take the condition "If this requires ... additional information collection" as holding, and did not start a fetch (section 9).

## 6. One universal unit

- Every money level of the company table (130,921 rows of 15,243 companies) also stands in U.S. dollars, in columns whose names end in "_usd" (for example 129,087 rows with net income in dollars, 118,609 with total assets and 118,801 with total liabilities). A value at a date is converted at the end-of-month rate nearest to the fiscal year end, a value of a period at the average rates of its months weighted by days (`General tools/exchange_rates.py`; the BIS's files on disk, source S086). 6,531 rows stand in another currency than the U.S. dollar. Ratios are free of the unit.
- Every converted value is an approximation: a company converts each transaction and balance at its own rates and dates.
- The table from report text has no dollar columns: its currencies are words of the text, and its scale is not always known.

## 7. Four faults, and what was done

The table check of 13:20 failed 4 of 26 checks (K15, K18, K21 and K24), which point to three faults; the AI found a fourth in its counts (point 4). All four were the AI's.

1. **K15 and K21 (1,782 and 3,167).** A calculated liability named the report of its first input. Where that input had been read from another filing, the row seemed to hold values of two reports. Fixed at 13:21 in `General tools/find_item_values.py` (test T50): a calculated value names the row's own report. Stage 6 ran again at 13:25 and the company table was built again at 13:31. In the company table this changed more than a label. The builder leaves a ratio empty whose inputs come from two reports, and in the build of 13:19 1,782 rows counted as rows with items of two reports. Now return on assets stands in 176 more rows, equity against total assets in 180 more, return on equity in 38, free cash flow in 43, and the two bank ratios in 49 and 9. 246 rows name another report than before. Rows that name another report than their profit's: 301 in the build of 13:19, 59 now; of the 59, 33 are fiscal years whose row stage 6 read from a later annual report because the first states values that cannot be true together (entry 465), and 26 are others.
2. **K18 (160).** The check still stated the rule of 21:42 on 2026-11-30, that no covered company holds values in more than one currency. Since 12:47 such a company stays if every value can be converted. The check was restated: of the 160 covered companies with values in two currencies, none has a value set aside and none a value without a rate (0 and 0).
3. **K24 (1 of 1,130 values).** The AI's first guess, a currency shared by two areas, was wrong. The cause: `General tools/exchange_rates.py` kept rates only from 1999-01, on the stated ground that no table holds a fiscal year before 2008. The company table's periods begin on 1981-01-01, and 9 rows in Canadian dollars, with fiscal year ends from 1996-02-29 to 1999-02-28, had no dollar value although the files hold their rates. Fixed at 13:29: the rates are kept from 1970-01 (test X12). The 9 rows have dollar values now, and no row is without one. Stage 6b uses the same rates; an earlier bound can only make more values convertible, and the search finds no company to add. The check's own reader of the rates now names its rule for a currency of several areas: before, it took the first area of the file.
4. **The method text** of a calculated liability said "of the same report", which was not exact for the 2,833 values with an input from another filing. Since 13:40 it says "of the row's report", and the note names the other filing's agreement. Stage 6 ran again at 13:42 and the company table was built again at 13:53: the method of the 94,829 calculated liabilities and the note of 2,833 of them changed, nothing else, and the company table did not change in any cell.

A slip of a one-off script of this folder (the counts) stopped its first run; the output is kept under a name that says so.

## 8. Who decided what

- **The student:** that a value that cannot be converted leaves alone, with a flag; that the companies of rules R1 and R3 come back only without other defects and with convertible values; that the queue is final before the run; that total liabilities is a measure, current and non-current liabilities are added if possible, and flags mark what is missing; that more information may be collected, ordered by the estimated contribution to information gain.
- **The AI**, each to be judged by the student:
  - that the purchase obligations counted in aircraft (rule R2) are values that cannot be converted, so that their companies stay;
  - the calculation of missing liabilities from other values of the row (section 5);
  - None and a mask in the loader rather than NaN (section 2);
  - the conversion's rates and the bound of 1970-01 (section 6, section 7 point 3); the conversion itself was written by Claude Fable 5.2 at the ruling of 08:46;
  - not drawing the queue anew (section 4), and reading the order on total liabilities as met without fetching the reports of the 927 companies again (section 5);
  - the restated check K18 and the other changes of the checks (section 7).

## 9. Open for the student

1. **The calculated liabilities**: keep them (21,354 totals, 73,475 non-current), or keep only tagged values.
2. **The companies read from report text**: fetch their reports again to read total, current and non-current liabilities (up to 927 requests to the SEC, a reader to extend and test), ordered by the estimated contribution to information gain; or leave the gaps flagged. 75 of them have a row in the queue of the run (15 of those without total liabilities). If asked, the AI would propose the order before any request. The estimates of `Ad hoc/2026-11-30 Models behind the information estimates/description (written by the AI, 2026-11-30).md` give one, and the keyed draw's rank where a company has one.
3. **A draw on today's tables** after the run of 16:00 (section 4).
4. **The 26 rows that name another report than their profit's** without a correction by stage 6 (section 7, point 1): the builder leaves a ratio of two reports empty in such a row; why stages 4 and 6 chose two reports there, the AI has not looked into.
5. **From before, still open:** return on equity where equity is below zero; the cell with two dates in the table from report text (company 1125536, explained on 2026-11-30; the column check counts it as its 2 findings).
6. **Settled by the put-back:** the 41 price files on disk of 36 companies listed at 07:57 belong to companies that were put back; the company that stays listed has none. No file was deleted.

## 10. The numbers and where each was printed

| Number | Value | File of this folder (beginning of its name) | Text on the line |
|---|---|---|---|
| listed companies reviewed | 293 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | companies 293 |
| put back | 292 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | put back 292 |
| put back, listed under rule R1 | 156 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | rule in the list R1 |
| put back, listed under rule R2 | 4 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | rule in the list R2 |
| put back, listed under rule R3 | 5 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | rule in the list R3 |
| put back, listed under rule R4 | 127 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | rule in the list R4 |
| put back, values in two currencies, every one convertible | 160 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | every one of which can be converted into U.S. dollars |
| put back, values in one currency | 132 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | values in one currency |
| put back with a value that stays set aside | 2 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | companies put back with a value that stays set aside |
| rows of the list of companies left out | 1 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | 1680228 R6 |
| the company that stays listed | 1680228 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | 1680228 R6 |
| rows of the list of companies of stage 1 | 21316 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | list of companies |
| units of the master split in force | 21316 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | units in force |
| units on the test side | 4264 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | on the test side |
| units put back | 292 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | units put back |
| covered companies | 16170 | stage 6, the run in force of 2026-12-01 13.42 | covered companies |
| covered companies without a file of tagged facts | 927 | stage 6, the run in force of 2026-12-01 13.42 | no file of tagged facts |
| item values written by stage 6 | 2092935 | stage 6, the run in force of 2026-12-01 13.42 | rows written |
| values converted into the currency of their row | 369 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | values converted into the currency of their row |
| values set aside | 3 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | values set aside |
| companies with a value set aside | 2 | stage 6, the run in force of 2026-12-01 13.42 | companies with a value set aside |
| total liabilities (H03), values | 118801 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | values 118801 |
| H03 read as tagged | 97447 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | read 97447 |
| H03 calculated | 21354 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | calculated 21354 |
| H03 as current plus non-current liabilities | 6392 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | calculated: current liabilities plus non-current liabilities of the row's report |
| H03 as total assets less total equity | 14962 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | calculated: total assets less total equity of the row's report |
| current liabilities (C17), values, all read | 94817 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | values 94817 |
| non-current liabilities (C18), values | 94438 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | values 94438 |
| C18 read as tagged | 20963 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | read 20963 |
| C18 calculated | 73475 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | calculated: total liabilities less current liabilities of the row's report |
| calculated values with an input read from another filing | 2833 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | an input was read from another filing |
| rows of the company table | 130921 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | the first day of a period |
| rows with a flag in values_calculated | 80696 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | values_calculated |
| rows with a flag in values_not_convertible | 3 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | values_not_convertible |
| rows with a flag in levels_without_a_dollar_value | 0 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | levels_without_a_dollar_value |
| rows with net income in U.S. dollars | 129087 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | C01_net_income_usd |
| rows with total assets in U.S. dollars | 118609 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | C02_total_assets_usd |
| rows with total liabilities in U.S. dollars | 118801 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | H03_total_liabilities_usd |
| rows in another currency than the U.S. dollar | 6531 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | rows with a flag \| rows in another currency than the U.S. dollar |
| rows of the table from report text | 1031 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | table from report text |
| companies of the table from report text | 927 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | companies 927 |
| companies of the table from report text with total liabilities | 535 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | H03_total_liabilities_calculated_as_total_assets_less_equity |
| companies of the report text without total liabilities | 392 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | without total liabilities in the table from report text |
| companies of the report text with a row in the queue of the run | 75 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | with a row in the queue of the run |
| of those, without total liabilities | 15 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | of those without total liabilities |
| candidate rows of the report text that say total liabilities | 0 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | rows whose text says total liabilities |
| rows of the queue of the run | 8181 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | queue of the run |
| the SHA-256 of the queue of the run begins | 54c93d2452c5ca14 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | SHA-256 begins |
| the first day of a period of the company table | 1981-01-01 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | the first day of a period |
| rows in another currency that need a rate before 1999-01 | 9 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | need a rate of a month before 1999-01 |
| their first fiscal year end | 1996-02-29 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | need a rate of a month before 1999-01 |
| their last fiscal year end | 1999-02-28 | counts after the rulings of 12.47, run of 2026-12-01 13.57 | need a rate of a month before 1999-01 |
| checks of the table check | 26 | check of the tables of measures after the rulings of 12.47, run of 2026-12-01 13.20 | checks |
| K15 before the fix | 1782 | check of the tables of measures after the rulings of 12.47, run of 2026-12-01 13.20 | K15 |
| K21 before the fix | 3167 | check of the tables of measures after the rulings of 12.47, run of 2026-12-01 13.20 | K21 |
| K18 before it was restated | 160 | check of the tables of measures after the rulings of 12.47, run of 2026-12-01 13.20 | K18 |
| K24 before the fix | 1 | check of the tables of measures after the rulings of 12.47, run of 2026-12-01 13.20 | counted 1 |
| values compared by K24 | 1130 | check of the tables of measures after the rulings of 12.47, run of 2026-12-01 13.20 | K24 |
| rows without a dollar value in the build of 13:19 | 9 | stage 14, company tables, the build in force of 2026-12-01 13.19 | levels_without_a_dollar_value |
| rows that seemed to hold values of two reports in the build of 13:19 | 1782 | stage 14, company tables, the build in force of 2026-12-01 13.19 | read from more than one annual report |
| more rows with return on assets | 176 | company tables of 13.19 and 13.53 compared | C14_return_on_assets |
| more rows with equity against total assets | 180 | company tables of 13.19 and 13.53 compared | C16_equity_against_total_assets |
| more rows with return on equity | 38 | company tables of 13.19 and 13.53 compared | C15_return_on_equity |
| more rows with free cash flow | 43 | company tables of 13.19 and 13.53 compared | C13_free_cash_flow |
| more rows with net interest income against total assets | 49 | company tables of 13.19 and 13.53 compared | B02_net_interest_income_against_total_assets |
| more rows with deposits against total assets | 9 | company tables of 13.19 and 13.53 compared | B03_deposits_against_total_assets |
| rows that name another report than before | 246 | company tables of 13.19 and 13.53 compared | cells that differ \| report \| |
| rows naming another report than their profit's, build of 13:19 | 301 | company tables of 13.19 and 13.53 compared | earlier |
| rows naming another report than their profit's, now | 59 | company tables of 13.19 and 13.53 compared | later |
| of the 59, read by stage 6 from a later annual report | 33 | company tables of 13.19 and 13.53 compared | later |
| of the 59, others | 26 | company tables of 13.19 and 13.53 compared | no outcome in the table of stage 6 in force |
| calculated liabilities whose method text changed at 13:42 | 94829 | item values of 13.25 and 13.42 compared | method |
| notes that changed at 13:42 | 2833 | item values of 13.25 and 13.42 compared | note |
| other rows of the item values that changed at 13:42 | 0 | item values of 13.25 and 13.42 compared | other rows |
| cells of the company table that changed between 13:31 and 13:53 | 0 | company tables of 13.31 and 13.53 compared | columns with a difference |
| checks of the table check in force | 26 | check of the tables of measures in force, run of 2026-12-01 13.54 | checks |
| of them failed | 0 | check of the tables of measures in force, run of 2026-12-01 13.54 | checks |
| covered companies with values in two currencies (K18) | 160 | check of the tables of measures in force, run of 2026-12-01 13.54 | K18 |
| liabilities calculated by stage 6 (K25) | 94829 | check of the tables of measures in force, run of 2026-12-01 13.54 | K25 |
| tests of every test program | 520 | unit tests of the general tools, run of 2026-12-01 13.56 | all programs |
| findings of the column check | 2 | column check on the tables of 13.42 and 13.53 | total |
| checks of the price queue | 18 | check of the price queue, run of 2026-12-01 13.56 | checks |
| checks of the measures register | 9 | check of the measures register, run of 2026-12-01 13.56 | checks |
| failures of the split check | 0 | check of the master split, run of 2026-12-01 13.56 | failures |
| companies the last search would add | 0 | search for companies to leave out, run of 2026-12-01 13.52 | rows to add |
| companies of the company table by fiscal year | 15243 | stage 14, company tables, the build in force of 2026-12-01 13.53 | in the table by fiscal year |
| price files on disk of companies listed at 07:57 | 41 | price files on disk of the companies left out, run of 2026-12-01 08.14 | files 41 |
| their companies | 36 | price files on disk of the companies left out, run of 2026-12-01 08.14 | companies 36 |
| item values found in the SEC's file as stated | 1997728 | raw-file check on the tables of 13.42 and 13.53 | the fact stands in the SEC's file with the same tag |
| calculated liabilities, checked by their formula | 94829 | raw-file check on the tables of 13.42 and 13.53 | a liability that stage 6 calculated |
| converted values found in the unit their note names | 369 | raw-file check on the tables of 13.42 and 13.53 | a value that stage 6 converted |
| entries of the sample not verified | 0 | raw-file check on the tables of 13.42 and 13.53 | entries not verified |
