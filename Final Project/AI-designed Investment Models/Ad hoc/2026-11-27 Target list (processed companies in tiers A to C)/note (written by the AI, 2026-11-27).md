# Target list under the student's plan of 2026-11-27, 15:25: who is on it, what is missing, how long the rest takes

Variant "Evaluation of AI-designed Investment Models". **Written by the AI (Claude Fable 5.2) on 2026-11-27, not by the student,** for the student's message of 15:25:12 (decision record, entry 390).

**Who decided what.**

- The plan is the student's: to "limit the analysis and data collection to companies that have been processed so far and which meet the criteria for tier C or higher", and to "keep the US companies analyzed so far in the list of business whose data should be filled in if needed".
- What counts as "processed so far" and as "fully processed" is the AI's reading. The student has not ruled on it. Every count is given per group, so that another reading can be added up.
- Nothing was changed by this work: the coverage table that the collection programs read is as it was, no company was removed, and no agent read was run. One small file was fetched (a list of editions, section 5).

**Added at 16:07, after the student's answer of 15:59 (decision record, entry 394).** The student made the plan the rule, with the 16,103 companies of section 2 that have a profit figure: “Yes, the 16,103” The coverage table was built anew at 16:03 with that rule (`Collection coverage.md`). The rest of this note stands as written before that answer: in it "coverage" means every company of tiers A to C, and the sentence above that nothing was changed describes the state before the answer. The program and the check of this folder now read the table's column tier_covered, and their tables came out identical.

Numbers marked [T..] are recomputed by `check_note_numbers.py` of this folder. Program: `target_list.py` of this folder.

## 0. The answers in short

1. **"Free quota"** meant the limit of the price provider, Tiingo, for an account that pays nothing: 500 different stock symbols a month. It is not a limit of the Claude seat (section 1).
2. **On the list:** 17,490 [T03] companies in 40 [T04] home economies are processed so far in tiers A to C. Of them 16,103 [T11] have a profit figure, and 8,783 [T18] of those have a stock symbol, without which no price can be fetched (section 2).
3. **Not yet fully processed:** all 17,490. No company has every measure of the register. Profit by fiscal year is in a table for 15,179 [T06]; the values of the other company items are in no table; prices are on disk for 4 [T36] companies; no table of economy measures exists (sections 3 and 4).
4. **Time:** everything except prices is a matter of hours. Prices under the free plan take 21 [T28] months for the companies with a profit figure and a symbol; under the provider's paid plan, less than one month (section 5).

## 1. What "free quota" meant

The sentence of the earlier answer: "the 1,423-company set needs about 1,961 symbols, roughly 4 months of the free quota against 15.5 for all".

- **Whose quota.** Month-end share prices come from Tiingo. The key in `Keys (never commit)/` belongs to a free account that the student made on 2026-11-25 (decision record, entries 50 and 52; `SOURCES.md`, S036).
- **The limits,** as Tiingo's pricing page showed them on 2026-11-27 (`SOURCES.md`, S022; read in the built-in browser):

| Plan | Price | Different symbols a month | Requests an hour | Requests a day |
|---|---|---|---|---|
| "Starter" | 0 U.S. dollars | 500 | 50 | 1,000 |
| "Power", for one person | 30 U.S. dollars a month | 110,650 | 10,000 | 100,000 |

- **The arithmetic.** One company needs each of its symbols once. 1,961 symbols at 500 a month are 3.9 months. Seven of November's 500 are used (the trial of entry 52).
- **The Claude seat** is a different limit. By the app's usage tool the plan is "Team"; it limits the AI's own work (sessions, agent reads), not downloads of prices. Reading at 15:40 on 2026-11-27: 78 percent of the 5-hour limit used, 89 percent of the weekly limit for all models, 55 percent of the weekly limit for the model Fable; the weekly limits start anew on 2026-11-29 at about 06:00.
- **A recount.** The earlier figure counted rows of the symbol key. Counted as different symbols that are in Tiingo's list, the same set needs about 1,836 [T62] symbols (3.7 months). Section 8 has the correction.

## 2. Who is on the list

Coverage (tiers A, B, C) holds 18,205 [T01] companies in 41 [T02] home economies. By what the pipeline has done with each:

| Group | Companies | Tier A | Tier B | Tier C | With a profit figure | With a stock symbol in the key |
|---|---|---|---|---|---|---|
| Profit by fiscal year is in the table | 15,179 [T06] | 13,679 | 721 | 779 | 15,179 | 8,706 |
| Report text, read by an agent | 894 [T07] | 799 | 38 | 57 | 887 | 76 |
| Report text, no request to an agent was written | 37 [T08] | 34 | 0 | 3 | 37 | 2 |
| Tagged facts read, no profit by fiscal year found | 1,370 [T09] | 1,266 | 36 | 68 | 0 | 407 |
| Statement files only | 10 [T10] | 8 | 1 | 1 | 0 | 2 |
| **Processed so far (the five rows above)** | **17,490 [T03]** | 15,786 | 796 | 908 | 16,103 [T11] | 9,193 [T64] |
| Report text, waiting for an agent read (not processed) | 715 [T05] | 638 | 33 | 44 | | 49 |

- **United States:** 14,412 [T14] of the 17,490; outside it 3,078 [T15]. With a profit figure: 13,203 [T16] and 2,900 [T17].
- **Home economies:** 40 of the 41 have a processed company: 21 [T68] of tier A, 16 [T69] of tier B, 3 [T70] of tier C. The one without is Portugal: its one company waits for an agent read.
- **Which count serves the goal.** The register (row C01) says that a company without profit goes on the list of companies left out. By that rule the list for a profitability analysis is the 16,103 with a profit figure. The 1,387 [T13] without one are processed, with the result "none found".
- **A company of the report-text groups** has the figures of one report only: 818 annual reports and 113 [T73] quarterly ones; 720 [T72] of the 931 reports were filed in 2010 or 2011. 924 [T12] of the 931 have a profit figure; it stands in the files of the report-text run, not in the profit table.

**For the price side** only companies with a stock symbol count:

| Set | Companies | In the United States | Different symbols in the key | Of them in Tiingo's list |
|---|---|---|---|---|
| Processed, with a profit figure and a symbol | 8,783 [T18] | 7,169 | 10,932 [T19] | 10,369 [T20] |
| Profit in the table, and 1 or more fiscal years with profit and a listed price | 8,281 [T21] | 6,806 | 10,379 | 9,961 [T22] |
| The same with 5 or more such years, operating businesses only | 5,904 [T23] | 4,981 [T25] | 7,570 | 7,191 [T24] |
| Of the last row: outside the United States | 923 [T26] | 0 | 1,305 | 1,238 [T27] |

A company has several symbols where the key ties several to it. "No symbol" means only that the project's key has none (entry 384); the student decided against a second key (entry 385).

## 3. What a complete company needs, and how many have it

The AI's reading of "fully processed" for the goal (profitability, and the price of the share, from company and economy measures of the register): (1) profit by fiscal year in a table; (2) the values of the other company items by fiscal year in a table; (3) month-end prices on disk, for a company with a symbol; (4) the measures of its home economy in a table.

| Step | State for the 17,490 companies |
|---|---|
| 1. Profit by fiscal year in a table | 15,179 have it. 924 have a profit figure only in the files of the report-text run; the program that joins them into a table exists and was never run. 1,387 have none |
| 2. Values of the other company items | none. No program builds them (stage 6 of `Data collection pipeline.md`). The tagged facts on disk hold the six items counted so far (total assets, equity, cash from operations, number of shares, capital expenditure, revenue) for the 15,179 as follows: all six for 11,707 [T32], five for 1,835 [T33], four for 1,472 [T34], three or fewer for 165 [T35] |
| 3. Month-end prices | 4 [T36] companies have a price file (the 7 [T37] files of the trial of 2026-11-25). No program fetches prices (stage 13) |
| 4. Economy measures as a table | none. No program builds the table (stage 14). Section 4 says which series are on disk |

So the count of companies on the list that are not yet fully processed is 17,490 of 17,490. For share pay, buybacks, lease liabilities and purchase obligations the register (rows C05, C06, C08, C09) records counts only, no values.

## 4. The home economies of the list: what is on disk

For the 40 home economies, of the 64 quarters of 2010 to 2025. Table: `target list - economy series on disk by home economy.tsv`.

| Measure (row of the register) | Values on disk for 48 or more quarters | Fewer | None on disk |
|---|---|---|---|
| Government debt, BIS (E01) | 39 [T38] economies | | South Korea |
| Private debt, BIS (E02) | 40 [T39] | | |
| Household income by the quarter (E03, E04) | 20 [T40] | | 20: China and the euro area as a whole are in a source list read; 18 are in none of the lists read |
| Real output by the quarter (E05) | 39 [T41] | Malaysia, 44 [T43] quarters | |
| Real household consumption by the quarter (E06) | 38 [T42] | Malaysia, 44 | China |
| Consumer prices by the month | none | | a source list read has a series for 40 [T44] |
| Policy rate | none | | for 36 [T45]; not for Singapore, and not for Ireland, Luxembourg and Finland under their own codes |
| Exchange rate by the month | none | | for 40 [T46] |
| Publication-date editions of output | none | | for 32 [T47] |
| Publication-date editions of prices | none | | for 33 [T48] |

- **Recent quarters.** The series of real output and consumption are the IMF's as DBnomics holds them; they end in early 2025, so an economy has 60 to 62 of the 64 quarters. The last quarters of 2025 need another source.
- **Household income** for South Korea, Mexico and Colombia is in the OECD's quarterly accounts by sector (`Data source catalogue.md`, section 16.5), which is not among the lists on disk.
- **United States.** Its monthly accounts are on disk with all 192 months for the four series checked (disposable personal income, total and per person, in chained dollars; real consumer spending and its price index). Not on disk: the three candidate series of row E05 and the two earnings series of row E07 (the FRED site did not answer the download gate on 2026-11-25; no other source was tried).
- **Yearly series** of the World Bank are on disk for 39 of the 40 with 11 to 14 of the 14 indicators; the euro area as a whole has none under its code.

## 5. How long the remaining steps take

| Step | What sets the time | Time |
|---|---|---|
| Values of the other company items | one pass over the tagged facts of 16,549 [T55] companies | about 4 minutes of running, timed on a sample of 300 [T56] files (4.2 and 4.4 seconds in two runs). The program is not written |
| Join of the report-text answers | the program exists | minutes. Two points are open first (revenue answers of banks; the sign of capital expenditure) |
| Economy series without publication dates | 12 [T53] files, if each area has one series: prices, policy rate, exchange rate, output and consumption from the OECD, household income from Eurostat, wages | 2.0 [T54] minutes at the pace of this afternoon's fetch (10.2 seconds a file, from five files) |
| Publication-date editions | 192 [T49] monthly editions from 2010 to 2025 are in the OECD's data set, with 23,597 [T50] series of output, household consumption and prices; 472 [T51] files of 50 series | 1.34 [T52] hours at the same pace |
| Series of the United States that are not on disk | a source has to be settled | not estimated |
| Tables of measures | one program | minutes of running. The program is not written |
| **Prices** | Tiingo's limit of 500 new symbols a month | see below |

**Prices under the free plan** (months counted from December 2026; the table `target list - time for prices by set.tsv` has both starts):

| Set | Symbols in Tiingo's list | Months at 500 a month | Last month |
|---|---|---|---|
| Processed, with a profit figure and a symbol (8,783 companies) | 10,369 | 21 [T28] | August 2028 |
| Profit in the table, 1 or more years with profit and a listed price (8,281) | 9,961 | 20 [T29] | July 2028 |
| 5 or more such years, operating businesses (5,904) | 7,191 | 15 [T30] | February 2028 |
| Of these, outside the United States (923) | 1,238 | 3 [T31] | February 2027 |

Under the paid plan every set fits into one month's allowance of 110,650 symbols; 10,369 requests are about one hour at 10,000 an hour.

**The programs that are not written** (values of company items, the price fetch, the tables of measures) are work of a session. It was not measured. For scale, by the times of the decision record this afternoon: two programs with 31 tests, a check and two helper files took 14.5 minutes (entries 385 to 386); the fetch program, six fetches, an exploration and two report sections took 8 minutes (entries 387 to 388). These three are larger, because each company item has rules (matching a value to a fiscal year, the zero rule of capital expenditure, the ruling of entry 302). The AI's estimate, not measured: one to three hours of session time for all three.

**Rulings that these programs wait for** (the student's; `Measures register.tsv`): which count of shares and at which date (C10); how purchase obligations enter a measure (C08); the zero rule of capital expenditure is not applied yet (C07); which of the three candidates stands for private GDP generation, and what stands for it outside the United States (E05); market value and price per profit are defined and not ruled on (P03 to P05).

**Agent reads.** The 715 companies that wait are not on the list under the plan, so no agent read is needed. If they were added: 5.07 [T61] hours of running at the pace measured before (main session included).

## 6. What changes the time for prices

Options, not a recommendation. The choice is the student's.

1. **An order of fetching.** With 500 symbols a month, what is fetched first decides what can be analysed first. The 923 companies outside the United States with 5 or more years need 3 months.
2. **A cut of the United States for the price side only.** The profitability analysis can keep every company; the price analysis then uses the companies whose prices are on disk. Section 14 of the report of the folder `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/` has what a cut keeps.
3. **The paid plan for one month** (30 U.S. dollars). The catalogue records paid sources as outside the student's earlier answer on cost. The page gives the licence of both plans as "Internal Use Only"; the terms of service were not read.
4. **A second free source beside it.** Alpha Vantage allows 25 requests a day (`Data source catalogue.md`). Prices of two providers would then stand side by side, adjusted by two methods; that was not tried.
5. **What is left of November:** 493 symbols. No program fetches prices yet.

## 7. Limits of these counts

- "In Tiingo's list" means that the symbol stands in its list of U.S.-dollar stocks. Whether the prices behind a symbol are of the company meant is not checked; a symbol that was used by two companies returned the later one in the trial (entry 52). 144 [T71] symbols of the first set of section 2 are tied to more than one of its companies.
- Whether Tiingo counts its month as a calendar month was not read. The months above assume it.
- The files of economy series are counted as if each area had one series; the pace rests on five files.
- A count of quarters says that a value exists, not that the series is the one a measure needs (adjusted for seasons or not, per person or in total).
- The time to write the three programs is an estimate of the AI, not a measurement.
- No relation between any measure and a price could be looked at: prices are on disk for 4 companies.

## 8. Corrections of earlier statements of the AI

1. **Quarterly GDP of China and the Russian Federation.** Entry 388 of the decision record, `Collection coverage.md` (section 6) and the AI's answer in chat said that GDP has a value in 64 of the 64 quarters for both. That count is of GDP at current prices: 64 [T58]. Real GDP, which the measure asks for, has 60 [T57] quarters for each (from 2011 Q1). For Malaysia both have 44. The line in `Collection coverage.md` is corrected; the record gets a correction entry.
2. **Symbols.** The earlier answer and the report of the afternoon (sections 6 and 14) counted rows of the symbol key: 1,323 for the 923 companies outside the United States, and about 1,961 for the set with 500 companies of the United States. Some rows repeat a symbol for the same company, and some symbols are not in Tiingo's list. Counted as different symbols: 1,305 and about 1,934 [T63]; of them in Tiingo's list: 1,238 and about 1,836. The months change from 3.9 to 3.7.

## 9. How to repeat

From the folder of the variant, with the project's Python (`-I -B`):

```
python -I -B "Ad hoc/2026-11-27 Target list (processed companies in tiers A to C)/target_list.py" list --overwrite
python -I -B "Ad hoc/2026-11-27 Target list (processed companies in tiers A to C)/target_list.py" economies --overwrite
python -I -B "Ad hoc/2026-11-27 Target list (processed companies in tiers A to C)/target_list.py" editions
python -I -B "Ad hoc/2026-11-27 Target list (processed companies in tiers A to C)/target_list.py" time --overwrite
python -I -B "Ad hoc/2026-11-27 Target list (processed companies in tiers A to C)/check_note_numbers.py"
```

The command `editions` fetches one file through the download gate if it is not on disk. The check takes `--plant-error T03` (any id) to show that it can fail.
