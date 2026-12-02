# The data collected so far: empty cells and zeros, months with every measure, and non-material changes

Written by the AI (Claude Opus 5.5) on 2026-12-02 at 13:00, for the student's message of 12:49:12 (decision record, entries 517 and 518). The readings of the questions and the rules of the counts are the AI's; nothing in the pipeline or in the tables was changed. The counts come from the three programs in `Ad hoc/2026-12-02 Data assessment, zeros, complete months, non-material changes/`, whose printed outputs lie beside them. Sections 2 and 4 count the training side only, so that nothing measured on the test side can steer a choice (the student's rule of entry 144). Section 3 counts both sides because the student asked.

## 0. Short answers

1. **The data:** no table of data changed since the note on the pipeline recheck of this morning, whose sections 3, 4 and 9 still describe it (section 1 sums them up).
   - Deleting the 53 set-aside folders touched no table in force.
   - That note counted 168 training companies with rows in more than one currency; 131 is right (section 1).
2. **Empty entry or true zero:**
   - **In the files and through the loader, yes.** An empty cell becomes None with a mask that says "no value", and a 0 stays the number 0.
   - **In meaning, not always.** Reports usually leave out a line that would be zero. So for share pay, buybacks, capital expenditure, purchase obligations and lease liabilities, an empty cell can be a true zero or a value that was not found, and the tables cannot tell which (section 2).
3. **Companies with at least one month in which every applicable measure can be calculated:** 109 test companies and 437 training companies, of the 180 and 713 with prices.
   - Without prices no month can be complete.
   - Under the variants of section 3 the counts range from 100 to 130 test and 404 to 551 training companies.
   - What keeps most other companies from a complete month is E04, household income outside the United States.
4. **Non-material changes:**
   - **What the pipeline handles now:** the currency, inside ratios only.
   - **What it does not handle:** levels are nominal and at the exchange rate of each date; changes of accounting rules are not adjusted for; nor are switches of tags and standards, restatements, changes of fiscal year, share splits in share counts, and revisions of economy series.
   - **The changes required fall into three groups** (section 4):
     - flags that need no new data;
     - new columns from files on disk, which are new measures or new forms of measures and so need the student's consultation;
     - new downloads, only if a model may see nothing but what was known at the time.

## 1. The data collected so far

- **Tables in force:** the company tables of 22:56 on 2026-12-01 and the price tables of 06:43 on 2026-12-02. Neither changed since.
  - The company table holds 130,816 company-years: 104,230 on the training side, of 12,190 companies, and 26,586 on the test side.
  - The price table holds 105,901 company-months of 893 companies: 713 on the training side and 180 on the test side.
  - The economy table holds E01 and E02 for 64 home economies, E05 for 58, E04 for 26 outside the United States, and E03, E06 and E07 for the United States only. E08, the link from a company to its home economy, is filled for every company.
  - 15,755 companies are covered; the list of companies left out holds 416.
- **Measures:** all 34 measures in use, and the 2 used by a rule, have values. On the training side 23.3% of the cells of 17 company measures are empty (recheck note, section 3).
- **What may skew an analysis** (recheck note, section 4):
  - the companies with prices are 52.6% U.S. against 81.8% of all training companies;
  - ratios have heavy tails: 14.9% of the training values of return on assets lie beyond ±1, and equity is at or below zero in 21.3% of the training company-years of 2010 to 2025;
  - *clarified on 2026-12-02 at 15:57, after the student's rule of entry 522 that each sentence names its sets and scales:* in the two lines above, 52.6% is the share in the United States of the 713 training-side companies with prices, and 81.8% that share of all 12,190 training-side companies; of the 180 test-side companies with prices, 52.2% are in the United States (recheck note, N18 and N34). "Beyond ±1" means a return on assets below −1 or above 1 in units of the ratio itself (profit divided by total assets), that is a loss or a profit larger than total assets, not a number of standard deviations: 13,463 of the 90,577 training-side values of 2010 to 2025 (recheck note, N21);
  - values are not missing at random;
  - later years hold the survivors;
  - every level is nominal;
  - the economy series are one vintage.
- **Fitness for the models of cells 36 to 42** (recheck note, section 9):
  - fit for comparing a few models of price changes over one to twelve months, on the companies with prices;
  - less fit for three to five years and for models that need many measures at once;
  - not fit for conclusions about all covered companies, for forecasts of later months, or for claims that measures are adjusted for accounting rules (section 4 here).
- **Since the morning:**
  - `General tools/run_pipeline.py` runs the whole pipeline, and in a clone it rebuilt every table of measures with the same bytes;
  - the 53 set-aside folders that nothing relied on were moved to the trash and the student deleted them, so the disk had 17,013,563,392 bytes free at 12:50;
  - no table of data was touched.
- **Correction of the AI's note of the morning.** Section 9(e) of the note on the pipeline recheck counts 168 training companies whose rows stand in more than one currency. That count took an empty currency cell for a currency: 37 training companies have a row without a currency. 131 training companies have rows in more than one stated currency (N1 below).

## 2. Can a model tell an entry with no value from a true zero?

**(a) In the files and the loader, yes.**
- **The company table** writes no value as an empty cell and a zero as 0. Its columns missing, values_not_convertible and levels_without_a_dollar_value say why some values are absent.
- **The loader,** `General tools/data_loader.py` (function numbers_with_a_mask), gives None and a mask of False for an empty cell, and the number 0.0 with a mask of True for a 0. A model that keeps the mask, or the None, can tell them apart.
- **The loader's own caution:** numpy and pandas turn a None into NaN without an error. So a model that fills NaN with 0 and drops the mask loses the difference.

On the training side (Z1 to Z6 of the output of `count_empty_cells_and_zeros.py`), zeros are stated, and kept, in many places:
- **Company items:** buybacks are 0 in 6,486 rows, empty in 69,030 and other numbers in 28,714, of 104,230 rows.
  - Non-current liabilities are 0 in 11,988 rows. Of the 11,853 zero values of that item in the item table, 11,448 are calculated as total less current liabilities, and 405 are read as stated.
  - Revenue is 0 in 3,580 rows, and total assets in 1,049.
- **Prices:**
  - the change over one month with dividends is 0 in 3,519 company-months (an unchanged price) and empty in 185;
  - the change without dividends is empty in 9,257, most of them among the 7,613 months of files that give no split factor;
  - a month without a dividend has the dividend 0 (75,650 company-months);
  - the split factor is other than 1 in 313 months.
- **Economy measures:** E01 to E07 have no empty value and no 0; a period without a value has no row. The stand-in series have 169 zeros, such as policy rates of 0.
- **Values read from report text:** 107 cells are 0. The reader reads a dash that stands alone in a statement's column as nil, that is 0 (`General tools/read_values_from_report_text.py`); how many of the 107 come from a dash was not counted.

**(b) In meaning, not always.** Reports state a number for what a company has. They usually leave out a line that would be zero, and a company that has no buybacks seldom tags a buyback of 0. Among the 98,503 training rows with a cash-flow statement (C04 filled):

| Item | Empty | 0 | Companies never filled | Filled in some rows only | Empty rows between two filled rows of one company | Companies with an explicit 0 |
|---|---|---|---|---|---|---|
| C05 share pay | 25.2% | 1.9% | 3,066 | 3,511 | 1,944 | 1,130 |
| C06 buybacks | 64.3% | 6.6% | 7,035 | 3,999 | 3,553 | 2,642 |
| C07 capital expenditure | 19.9% | 1.9% | 2,500 | 3,204 | 2,475 | 1,083 |
| C08 purchase obligations | 92.4% | 0.2% | 10,592 | 1,581 | 434 | 93 |
| C09 operating lease liability | 75.5% | 0.3% | 7,046 | 5,002 | 456 | 301 |

- An empty cell here is either a true zero that the report did not state, or a value under a tag that the pipeline did not search. The tables hold nothing that tells the two apart, so neither can a model.
- The empty rows between two filled rows are the likeliest true zeros, since the company reported the item in the years around them. That remains a guess.
- Before 2019 an operating lease liability was not on the balance sheet at all (section 4).
- **Ratios:** a ratio is left empty where it cannot be calculated, for example with a denominator of 0 or two inputs in different currencies. A ratio of 0 means a numerator of 0.

**(c) What would let more empty cells be read as zero (the student's to choose; the AI recommends none unless asked):**
- **A ruling, item by item, that a missing line means zero** where the report holds the statement. For example: a cash-flow statement without any line of buybacks means no buybacks. The SEC's statement files on disk show each report's lines for U.S. filers, so this could be checked report by report.
- **The zero rule of C07,** which the register records and the pipeline does not yet apply: zero capital expenditure where a company legitimately has no long-lived physical assets. Its evidence stands in the column shows_physical_assets_in_any_filing.
- **No ruling:** the empty cells stay unknown, and models get the mask.

## 3. Companies with at least one month in which every applicable measure can be calculated

Counted by `Ad hoc/2026-12-02 Data assessment, zeros, complete months, non-material changes/count_companies_with_a_complete_month.py`. By the rule of entry 144 the test counts must not steer a choice made on the training side.

**The AI's reading:**
- **Month:** a calendar month from 2010-01 to 2025-12 in which the company has its price change over one month with dividends (P02).
- **Applicable measures:** those of section 10 of the note on the pipeline recheck, the AI's reading of the student's rules of 09:44:
  - every company: C01, C02, C03, C04, C07, C10, C13 to C16 and H03;
  - non-financial companies also current liabilities (C17, or C19 where the report tags no current total) and C18;
  - banks and lenders B01 to B05;
  - insurers I01;
  - other finance nothing more;
  - the economy measures of the home economy;
  - not required: share pay, buybacks, purchase obligations and lease liabilities (section 2);
  - a total of liabilities that the item table marks as doubtful does not count.
- **"Calculated correctly" for that month:**
  - the company figures come from the latest fiscal year whose report was filed by the end of the month, if that year ended at most 24 months before;
  - each economy measure has a value for a period that holds the month (the month, its quarter or its year).

| Companies | Test side | Training side |
|---|---|---|
| with prices | 180 | 713 |
| with a price change over one month in 2010 to 2025 | 180 | 712 |
| **with at least one complete month** | **109** | **437** |
| complete company-months | 9,961 | 37,053 |
| V1: the change without dividends (P01) is also required | 100 | 404 |
| V2: the figures of the fiscal year whose own period holds the month, though its report comes later | 108 | 443 |
| V3: no limit on the age of the fiscal year | 109 | 439 |
| V4: a value of C19 that is a lower bound does not count | 109 | 437 |
| V5: the economy measures by the calendar year only (the rule of the morning) | 109 | 438 |
| V6: without E04 | 130 | 551 |

**What the best month of each other company lacks.** A company may lack several measures. The best month is one with a row of the company table if any, then the one that lacks the fewest.
- **Training side:**
  - E04: 143;
  - free cash flow: 85;
  - capital expenditure: 84;
  - B04 and B05: 34;
  - B01: 31;
  - C18: 30;
  - current liabilities: 28;
  - B02: 26;
  - no fiscal year filed in the 24 months before any of its months: 18.
- **Test side:** E04 35, free cash flow and capital expenditure 26 each.

E04 exists for 26 home economies outside the United States, so a non-U.S. company in any other home economy can have no complete month while E04 is required.

## 4. Non-material changes: what the pipeline does, how often each occurs, and what each would need

Cell 39 of the student's notebook: "Non-material changes to measures are changes that do not indicate a real change to the underlying business or economic characteristic that the measure quantifies", with changes of accounting rules and of the reporting currency as examples. `Measures catalogue.md`, section 6, lists more kinds. The sizes are training-side counts from the output of `measure_non_material_changes.py` (N1 to N9), unless the table says otherwise.

| Kind | Measures touched | What the pipeline does now | How often (training side) | Change required | What it needs |
|---|---|---|---|---|---|
| 1. A company changes its reporting currency | money levels; not ratios | ratios are taken within one currency; levels stay in the row's currency, and dollar columns use the exchange rate of each date | 131 companies have rows in more than one currency; 5,284 rows are not in U.S. dollars | a flag on a company's first row in a new currency; changes over time taken only within one currency | a program change; no new data |
| 2. Exchange rates move dollar levels | the dollar columns | converted at each date's rate | from 2010 to 2025 the yearly averages of the rates moved by factors of 1.17 (CNY), 1.32 (EUR), 1.34 (GBP), 1.41 (CAD), 1.61 (AUD), 1.90 (JPY) and 3.34 (BRL) | dollar levels at one fixed rate (of a chosen year) beside those at the date's rate, or the use of ratios only | a new form of measure (consultation); the BIS's rates are on disk |
| 3. Inflation | money levels; not ratios | none: every level is nominal | U.S. consumer prices rose by 47.6% from 2010 to 2025 | real levels: a level divided by the consumer price index of the home economy | a new form of measure (consultation); the BIS's indexes are on disk |
| 4. The lease rule of 2019 (operating leases put on the balance sheet) | total liabilities, total assets, equity against total assets, return on assets, free cash flow | none (recheck note, 9(e)) | 2,828 companies show an operating lease liability for the first time in a fiscal year ending from 2019-01 to 2020-06; their total liabilities grew by a median factor of 1.117 that year, against 1.096 for 2,787 companies without such a liability | a total of liabilities without operating lease liabilities for every year, or an estimated lease liability before 2019 from the future minimum lease payments of the notes (column C09_future_minimum_operating_lease_payments), discounted; and a flag of the year of adoption | new measures (consultation); the estimate also needs a discount rate |
| 5. The revenue rule of 2018 | revenue (used by a rule), and margins, which are not built | a wide net of revenue tags | 1,721 of the 3,812 companies with revenue in 2016 or 2017 and in 2019 or 2020 show it under another tag after 2018 | a flag of the year of adoption, and a change of revenue taken from the same report, whose prior-year column is restated under the new rule | a program change; the SEC's file of tagged facts is on disk |
| 6. Other rules of those years (equity investments at fair value through profit, 2018; expected credit losses, 2020 to 2023; IFRS 9, 2018) | profit, especially of insurers and banks; the bank ratios | none | not counted | flags of the years of adoption, read from the tags of the facts | a program change; such tags are not yet read |
| 7. A switch between U.S. and international standards | every item | both standards are read side by side, and profit under international standards is kept | 147 companies have values under both; 588 only under international standards | a flag of the year of the switch. The data hold no conversion from one standard to the other | a program change |
| 8. Restatements | any item | the figure first made public for each fiscal year | not counted | the prior-year figures of later reports kept beside the first ones, and changes over time taken within one report | a program change; the file of tagged facts on disk holds them |
| 9. Switches of tags or methods | any item | cascades of methods and wide nets of tags | the method of net income changes between rows for 1,555 companies | a flag where the tag or method changes between two rows | a program change |
| 10. A change of fiscal year | flows such as profit, cash flows and buybacks; the alignment with economy measures | rows are fiscal years of 330 to 400 days. Shorter and longer periods stand apart, in `Processed data/Company profit/profit for other periods.tsv`; gaps and overlaps stand in columns of their own | 1,150 companies have fiscal years ending in more than one month of the year; no row lasts under 330 or over 400 days | flows put per day, and periods aligned to calendar months by their start and end | a program change, or a choice made in each model |
| 11. Share splits | share counts (C10), and the measures built on them (P03 to P05, not built) | the change without dividends (P01) needs a sound split factor; the change with dividends (P02) uses adjusted prices; share counts are not adjusted | 184 companies with prices had a month with a split (313 months). 3,830 companies' share counts changed by a factor of 1.9 or more between two fiscal years: splits, reverse splits and real issues together | share counts adjusted with the providers' split factors before P03 is built, or a share count taken from the same date as the price | a program change, for the companies with prices |
| 12. Dividends | price changes | both changes, with and without dividends, are kept | — | none; which outcome counts is the student's | — |
| 13. Scales of values read from report text | those values | scale rules; rule R7 took out the companies whose scale the files on disk do not establish | 3 single values without a stated scale (recheck note, 3.6) | none beyond the rules | — |
| 14. Revisions of economy series, and GDP revised under ratios to GDP | E01 to E07 | one vintage, fetched from 2026-11-25 to 2026-11-30, with today's revised values | not counted | where a model may use only what was known at the time: the dated editions of the OECD (GDP, household consumption and consumer prices), on disk in `Data downloads/DBnomics/` and not read by the economy table; for the other series, new downloads from their sources' archives of vintages, such as FRED's archive ALFRED for U.S. series | a program change for the OECD editions; new downloads for the rest |
| 15. A new reference year of real series | E03, E05, E06, E07 | one vintage, so one reference year in each series | — | the reference year recorded for each series, and all series fetched again together | a program change |
| 16. Breaks in debt series | E01, E02 | the BIS's series are those adjusted for breaks | — | none for the BIS; whether the IMF's and the World Bank's series mark breaks was not checked | a check |

**The three groups of changes:**
- **Flags, with no new data and no new measure:** kinds 1, 4 to 7 and 9 (the year of a switch or of an adoption). Each is a column that marks a row, so that a change across it is not taken for a change of the business.
- **New columns from files on disk:** kinds 2, 3, 4, 8, 10 and 11. Fixed-rate and real levels, a total of liabilities without leases or with estimated leases before 2019, restated prior-year figures, flows per day, split-adjusted share counts. These are new measures or new forms of measures, so by the student's rule they are built only after the student is consulted.
- **New downloads:** only for kind 14 (vintages of the series that the OECD's editions on disk do not cover), and only if a model may see nothing but what was known at the time.

## 5. Limits of these answers

- **The rules of section 3 are the AI's:**
  - the price change over one month as the month's outcome;
  - the limit of 24 months;
  - the economy period that holds the month;
  - the measures that apply, from the morning.

  The variants show how much each rule moves the counts.
- **Section 2** cannot measure how many empty cells are true zeros; the tables hold nothing that tells it.
- **Section 4:**
  - its counts are of the training side;
  - kinds 6, 8, 14 and 15 were not counted;
  - the share counts of kind 11 mix splits with real issues of shares;
  - the median factors of kind 4 are of all companies, while companies with large leases, such as shops and airlines, change much more.
- **Nothing was changed.** Every change of section 4 waits for the student's order. The new measures among them wait for the consultation that the student's rule asks for.
