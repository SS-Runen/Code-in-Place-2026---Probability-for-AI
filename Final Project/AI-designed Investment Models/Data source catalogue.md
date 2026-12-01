# Data source catalogue

Variant "Evaluation of AI-designed Investment Models". Written by the AI (Claude Fable 5.2). State of 2026-11-25: **stage 2 of the approved plan only, share prices.** The other data kinds follow in stage 4.

> **Pointer added at 09:06 on 2026-11-26 (nothing else in this document was changed):** the one list of the measures in use, with what was dropped and what is still open, is section 13 of `Measures catalogue.md`. Where this document says something else about which measures are in use, section 13 and the later rulings it cites count; an audit of the links between the measure documents is in `Ad hoc/2026-11-26 Audit of measure documentation (by a helper agent).md`.

**How to read this file.**

- It describes sources that exist. No data file of any source below has been downloaded.
- **Evidence marks:** **C** = the AI read it at the source on the date given; the page is named by its key in `SOURCES.md`. **G** = said by the Gemini report only. **M** = the AI's memory. A source is marked as meeting a need only on a fact marked C.
- The AI describes each source against the needs of section 1 and says which it meets. It does not choose; the choice is the student's (decision record, entry 34).

## 1. What share prices are needed for

The student chose three forms of the question (decision record, entry 15). All three need the price of a share at dates one month to five years apart.

| Need | Why |
|---|---|
| N1. Companies that later failed or left the exchange are kept | the student chose the broad set of U.S.-listed companies, including later failures |
| N2. Many years of history | holding periods of up to five years |
| N3. At least one price a month | the shortest holding period is one month |
| N4. Splits and dividends are known | without them a price change is not what an owner received |
| N5. Free; an account or key is allowed | the student's answer on cost |
| N6. Limits allow a broad set or a sample of it | requests per day, symbols per month |
| N7. Terms allow this use | a course project whose numbers are published in a writeup |
| N8. A company key that can be tied to the SEC's company number | to join prices with statements |
| N9. Markets outside the U.S. | the student also chose companies in other countries |

## 2. The five sources checked

Depth rule of the plan: sources are checked fully until two meet the needs or five were checked. Five were checked; **none is shown to meet all needs by what its pages say.** What is missing in each case is in the last column.

| Source | What its own pages say (C, 2026-11-25) | Needs met by what was read | Not shown, or not met |
|---|---|---|---|
| **Tiingo, free plan** (S022 to S024) | 49,719 U.S. and Chinese stocks; price history "30+ Years"; raw and adjusted prices, adjusted for splits and dividends by the method of CRSP; its search tells active from delisted symbols; free plan: 500 different symbols a month, 50 requests an hour, 1,000 a day, 1 GB a month; licence "Internal Use Only" | N2, N3, N4, N5; N6 for a sample of up to 500 companies a month | N1: the pages say delisted symbols are in the database, not that their prices are served; this needs a trial with a key. N7: the terms of service were not read. N8: symbols only; its permanent key is announced, not available. N9: U.S. and China only |
| **Alpha Vantage, free key** (S019, S020) | a list of delisted U.S. stocks and funds for any date after 2010-01-01; a monthly series with adjusted close and dividend, "25+ years", without a premium mark; the daily adjusted series carries a premium mark; standard limit 25 requests a day | N2, N3, N4 (monthly), N5; N6 only for a small sample (25 companies a day) | N1: the pages do not say whether the monthly series is served for a delisted symbol; this needs a trial with a key. N7: terms not read. N8: symbols only. N9: not read |
| **Stooq** (S021) | daily files by market: U.S. 600 MB, U.K. 199 MB, Japan 303 MB, Hong Kong 128 MB, Poland 196 MB, Hungary 2.7 MB, world 185 MB; no account; "intended solely for personal use"; a script is turned away by a check of the browser | N3, N5, N9 (six markets) | N1, N2, N4: the page says nothing on delisted companies, on the first year or on adjustments. N6: the U.S. file is larger than the room that the disk rule leaves once it is unpacked (the AI's estimate). The files would be downloaded by the student in a browser |
| **SEC, Form 13F data sets** (S005, S025). The AI's own idea | managers report for each security the number of shares and "the fair market value of the securities listed, as of the end of the calendar quarter"; values are rounded to the dollar since a rule change, before that to a thousand dollars; the security is named by its CUSIP number; data sets from July 2013 to August 2026, 54 MB to 96 MB a quarter | N5, N7 (U.S. government data). N1 by design: a security held at a quarter's end is reported whether or not it exists today (the AI's inference) | N3: one value a quarter, not a month. N4: no splits, no dividends. N2: from 2013 only. N8: CUSIP numbers, which must be tied to company numbers. That value divided by shares gives a usable price is the AI's idea and is untested |
| **SEC, public float on the cover of annual reports** (S026). The AI's own idea | the fact "Entity Public Float": the market value of the common equity held by non-affiliates, as of the last business day of the second fiscal quarter; one value a company and year, with the company number; rows per second quarter: 1,873 [P1] in 2010, 4,987 [P2] in 2012, 4,795 [P3] in 2015, 4,277 [P4] in 2019, 4,969 [P5] in 2022, 4,298 [P6] in 2025 | N1 by design, N5, N7, N8 | N3: one value a year. N4: not a price of a share; it also moves when shares pass between affiliates and others. Serves "Price per profit" once a year, not "How much" over a month |

The six row counts are the numbers of entries that the SEC's interface returned for each period when the AI read it in the browser on 2026-11-25. They were read, not downloaded; a check script can repeat them only once the SEC interface may be used by script (section 4).

## 3. What this means for the three forms of the question

These are consequences of the table, not recommendations.

- **"How much" over one month to five years** needs N1 to N4 together. Only Tiingo and Alpha Vantage may give that for free, and for both the open point is the same: whether prices of delisted companies are served to a free key.
- **"Price per profit"** can be had once a year for about 4,000 to 5,000 companies a year from the SEC alone (public float), with the limits named above.
- **"Strategy contest"** needs what "How much" needs.
- **Holding periods.** The SEC's tagged statements begin in 2009, and few companies seem to be in them before mid-2011 (`Gemini report stock-take.md`, section 3). With about 15 years of statements, a five-year holding period leaves room for about three periods that do not overlap. This count is arithmetic on the years, not a result from data.
- **A sample instead of the whole set.** Under the free limits a broad set cannot be fetched at once: 500 symbols a month at Tiingo, 25 requests a day at Alpha Vantage. A sample drawn from the complete list of filers fits these limits (plan, section 5).
- **Other countries.** Of the five, only Stooq has markets outside the U.S. and China.

## 4. Downloads, accounts and keys that need the student

Nothing is needed until the student directs the next step. If the student wants the open points settled:

| What | Why | Who |
|---|---|---|
| A free Tiingo account and its token | to try whether prices of a few delisted companies are served | the student creates the account and accepts its terms; the AI then makes the trial |
| A free Alpha Vantage key | the same trial for its monthly series | the student |
| A contact text for the SEC | the SEC asks automated clients to name a contact; without it the AI fetches no SEC file by script | the student gives the text |
| Stooq's files | its site turns scripts away | the student would download them in a browser; the U.S. file needs room on the disk |

## 5. Leads not checked

Named by the Gemini report or remembered by the AI; nothing below was read at its source.

- Paid, so outside the student's answer on cost: EODHD (G: from $19.99 a month, with delisted companies), Massive (G), Nasdaq Data Link premium tables (G), SimFin paid plans (G), CRSP and Norgate (G).
- Free tiers named by the report: SimFin (G: 5 years), Massive (G: 2 years).
- Remembered by the AI (M): the SEC's Form N-PORT data sets (month-end holdings of funds, with value and number of shares, also for foreign shares); price series published by exchanges themselves; data sets on Kaggle and Hugging Face, whose licences differ.
- **Philippines, given by the student on 2026-11-25 to be kept for later:** PSE EDGE (S027) and its company directory (S028). Not opened yet. Added 2026-12-01 at 23:37 (entry 496): a company's pages were read in the browser at the student's order (S097); see section 9.8.

## 6. Differences from the Gemini report

- The report says Tiingo's documentation notes that delisted coverage "excludes recycled tickers and leaves some delisted IDs without prices" and cites Tiingo's search documentation (its reference 19). The text of that page as shown on 2026-11-25 (S024) holds no such statement; it says that the search tells active from delisted symbols.
- The report's limits for the free tiers of Tiingo (500 symbols a month) and Alpha Vantage (25 requests a day) agree with the vendors' pages (S022, S020).
- The report does not mention Alpha Vantage's list of delisted symbols, nor that its monthly adjusted series carries no premium mark (S019).

## 7. Added after the trial of 2026-11-25, 15:10 to 15:16

The student permitted the trial and gave a free Tiingo key (decision record, entries 50 and 52). The counts are in `Measures catalogue.md`, section 4.1, with their check ids. In short, for the table of section 2:

- **Tiingo, N1 (companies that left the exchange): met in part.** Prices of ended tickers are served to the free key: five of six tried returned the company meant. But of the U.S.-dollar stock tickers whose prices have ended, almost none ended before 2010, so earlier failures are missing.
- **Tiingo, N8 (company key): the caution is confirmed.** A symbol that was used by two companies returned the later one.
- **Alpha Vantage: still open.** No request was made with the student's key, because its interface takes the key inside the address.
- Sections 2 to 4 above are left as written on the state before the trial.

## 8. Added after the trial of 2026-11-25, 15:54 to 15:58

The student permitted the Alpha Vantage key in the address for this case (decision record, entry 64). The counts are in `Rulings on measures and what followed.md`, section 9, with their check ids.

- **Alpha Vantage, N1 (companies that left the exchange): met in part, like Tiingo.** Its list of delisted symbols is served to the free key, and an ended ticker returned its prices. Almost no stock on the list was delisted before 2010.
- **Alpha Vantage, N8 (company key): the caution holds here too.** The list names the earlier company for a symbol used twice, but the price request returned the later one.
- **Limit of the free key:** 25 requests a day and one a second (the service's own notice).
- **SEC frames interface:** now fetched by script with the student's contact text; the counts equal the earlier browser readings for the three tags compared.

## 9. Stage 4: the other data sources

Written by the AI on 2026-11-25 at 17:36, on the student's order of 17:32 (decision record, entry 107). It works within the student's rulings so far: companies from 2010 on; no revenue by geography; none of the Gemini report's measures.

- **What was done:** for each kind of data, one or two sources were opened and a sample file was fetched and counted. A number with an id such as [D1] is computed again by `Checks/check_stage4_sources.py`.
- **What was not done:** the plan's full check sheet per source and its depth rule (two sources that meet all needs, or five checked). Terms of use were not read for any source below. Nothing was joined across sources; no measure was related to a price.

### 9.1 Financial statements with filing dates

**SEC, Financial Statement Data Sets** (C, S053). One file a quarter; the one for the third quarter of 2026 was fetched (65 MB) and read as a stream. Added 2026-12-01 at 23:37 (entries 494 to 496): 61 more quarterly files, 2010q1 to 2026q2, fetched for register row C19 and kept on the student's order (S098; 5,569,617,536 bytes).

| What | Count |
|---|---|
| Filings in the quarter | 6,516 [D1] |
| Companies that filed | 6,008 [D2] |
| Quarterly reports (10-Q) | 5,263 [D3] |
| Annual reports (10-K) | 344 [D4] |
| Annual reports of foreign companies (20-F, 40-F) | 101 [D5] |
| Filings with the filing date and the time the SEC accepted them | 100.0 [D8] % |

- **Filing dates are there for every filing**, so one can tell what was public on a date. The numbers are as first filed.
- **Size:** unpacked, this one quarter is about 1 GB, most of it the table of numbers. Reading it as a stream needs no unpacking. All quarters from 2010 would be about 67 files; their total size was not added up.

### 9.2 Shares outstanding and market value

- **Shares:** tagged in the statements (counts in `Measures catalogue.md`, section 2.1).
- **Market value** needs a price times a share count, so a price ticker must be tied to an SEC company number. **This link is the weak point:**
  - The SEC's list of tickers (C, S054) has 10,400 [D10] rows for 7,988 [D11] companies; 157 [D12] rows name no exchange. It lists **current** tickers only.
  - A company that left the exchange loses its ticker in the SEC's record: Twitter's record shows 0 [D14] tickers.
  - Of the 19,281 [D16] U.S.-dollar stock tickers in Tiingo's list whose prices ended between 2010 and October 2026, 711 [D17] (3.7 [D18] %) appear in the SEC's current list, and there a match can be a different company that reused the symbol.
- **So for companies that ended, no ready key was found.** What exists to build one: the SEC record keeps a company's name and former names (Apple: 3 [D15] former names), and Alpha Vantage's delisted list gives a name per symbol. Matching by name was not tried.

### 9.3 Company facts: industry, leaving the exchange

- **Industry:** 97.1 [D6] % of the quarter's filings carry an industry code; 392 [D7] different codes appear. The files also give the country of the business address: 429 [D9] companies have one outside the United States.
- **Each company's own record** (C, S054; Apple and Twitter fetched): industry, fiscal year end, size category, former names, and its list of filings. Twitter's shows the forms for leaving an exchange (25-NSE) and for ending registration (15-12G).
- **Leaving dates for all companies** can be read from the SEC's index of all filings (C, S055; one quarter fetched): the first quarter of 2015 has 318,647 [D20] filings under 300 [D24] form types, among them 322 [D21] notices of leaving an exchange (forms 25 and 25-NSE), 264 [D22] forms ending registration, and 5,671 [D23] annual reports on form 10-K.
- **Bankruptcies:** not searched.

### 9.4 The list of companies that existed at each date

- **No single file holds it.** It can be built from the quarterly statement files (who filed, when) and the index of all filings (who left, when), from 2009 on.
- **Labels available for every company in those files,** which could serve as strata: industry code, size category, country of the business address, fiscal year end, first quarter of filing.
- **Not done:** the counts of companies per candidate stratum. The plan puts them in stage 5.

### 9.5 Economy series with their publication dates

- **United States:** ALFRED, the archive of FRED, keeps each series as it stood on past dates (read in the browser, C, S056): real disposable personal income has 1,208 stored versions, from 1 April 1960 to 29 October 2026. FRED's sites do not answer the download gate, so nothing was fetched.
- **Other countries:** not checked. The World Bank, BIS and IMF series on disk show today's figures only.

### 9.6 Exchange rates

| Source | What | Areas | Complete for 2010 to 2024 |
|---|---|---|---|
| BIS (C, S057) | yearly average against the U.S. dollar | 192 [D40] | 178 [D41] |
| World Bank (C, S033) | official rate, yearly average | 214 [D43] | 194 [D44] |

All 5 [D42] of the Philippines, South Korea, Taiwan, Japan and China are in the BIS file. Only yearly values were fetched; monthly or daily ones were not looked at.

### 9.7 Benchmarks: the market's return and the risk-free rate

**Kenneth French's data library** (C, S058; one small file fetched): monthly, the return of the U.S. market above the risk-free rate, and the risk-free rate itself (one-month Treasury bills). 1,203 [D30] months from July 1926 [D32] to month 202609 [D33]; 201 [D31] of them from January 2010. The file's first line says it was built from the CRSP database, the paid source that includes companies that later ended. United States only; other countries not looked at.

### 9.8 Other countries

| Tier | Source | What was seen | Limits |
|---|---|---|---|
| Foreign companies that file with the SEC | the same SEC files | 101 [D5] annual reports on forms 20-F and 40-F in one quarter; same tags, same filing dates | only companies listed in the U.S. |
| Open machine-readable filings | `filings.xbrl.org`, European filings (C, S059) | 27,817 [D50] filings in its index; the first record is an annual report for 2021 from Sweden | from about 2021; from the AI's memory, notes are tagged only as text; no filing was opened |
| Philippines | PSE EDGE, the site the student named (S027, S028; read in the browser on 2026-12-01, C, S097) | a company's page of financial reports shows a short annual summary as an HTML table (balance sheet: current assets, total assets, current liabilities, total liabilities, retained earnings, equity, equity of the parent, book value per share; an income statement table), in the currency and units it names. The company list with "Total 284" written here before has no reading behind it in the record and is not confirmed (entry 496) | a summary, not whole statements; other years and access by program not looked at; nothing downloaded. Until 2026-12-01 at 23:37 this row said the site was read and that statements are documents; no reading stood behind that (entry 496) |
| Japan, Korea | EDINET, Open DART | not opened | both need a key (M) |

### 9.9 What stage 4 leaves for the report of stage 5

1. **The link from ended tickers to SEC company numbers** (9.2). Without it, market value and price changes cannot be attached to the statements of companies that ended.
2. **Room on the disk** if all quarterly statement files are wanted; 7.5 GB are free.
3. **Publication dates outside the United States** (9.5): not found.
4. **Which countries** beyond the United States: the three tiers of 9.8 differ much in what they offer.

## 10. Trial: quarterly prices from the text of one annual report

Written by the AI on 2026-11-25 at 17:39, on the student's yes of 17:38 (decision record, entry 114). One company, chosen by the AI: Lehman Brothers Holdings, which failed in September 2008 and is in neither free price source. Its last annual report, for the fiscal year to 30 November 2007, was filed on 29 January 2008 (C, S060; fetched by script, 7.4 MB, 31 [D65] documents in one file).

**What the report holds.** A table "Price Range of Common Stock" with the low and the high sale price and the dividend for each quarter of two fiscal years:

- 8 [D60] quarters, fiscal 2006 and 2007; in all 8 [D66] the low is below the high.
- Fourth quarter of fiscal 2007: low 51.59 [D63], high 67.73 [D64] dollars.
- Over the two years: lowest low 49.06 [D61], highest high 86.18 [D62] dollars.

**What the trial shows.**

- **It works for this filing:** the table was found by its heading and read by a short pattern. The text also gives the number of shares on a date near the filing.
- **It gives a range, not a price:** a low and a high per quarter. No closing price, no month-end price, no price on a given day.
- **It stops before the failure:** this report ends in November 2007. Lehman failed in September 2008 and filed no later annual report, so the months in which the price collapsed are in no such table. For a company that fails, the last and most telling stretch is the part this method misses.
- **One filing proves little about the rest:** the heading and the layout differ from company to company; some put the table in an exhibit. How often a pattern would find the table across thousands of filings was not measured.
- **Nothing to pair it with:** for 2006 and 2007 there are no tagged statements; profit and cash flow would also have to be read from text.

**Not done:** a second company; quarterly reports; any price from fund-manager or insider filings.

## 11. Trial on a sample of 20 annual reports

Written by the AI on 2026-11-25 at 17:42, on the student's order of 17:39 (decision record, entry 117).

**How the sample was drawn** (script `Ad hoc/2026-11-25 Annual-report price table trial/choose_sample.py`; nobody picked by hand):

- Companies that filed an annual report on form 10-K in the first quarter of 2008: 6,238 [D70].
- Companies that filed a form for leaving an exchange or ending registration in the first quarter of 2009: 355 [D71].
- In both lists: 169 [D72]. They were ordered by a keyed hash of a fixed text and the company number, and the first 20 [D73] were taken. All 20 [D74] reports were fetched by script (C, S061; 52 MB together with section 10's file).

**The rule, written before any result was seen** (script `Ad hoc/2026-11-25 Annual-report price table trial/extract_price_tables.py` in the same folder): a "row" is a quarter label followed closely by two amounts with two decimals; a "table" is four or more rows close together, with the words "high" and "low" shortly before the first row.

**Result:**

| | Reports |
|---|---|
| A table found by the rule | 10 [D75] |
| No table found | 10 [D76] |
| Of the 10 without a table, the text says there is no public market for the security | 3 [D77] |

**What the AI saw when it read the ten extracts** (by eye; not checked by script):

- **All ten are tables of share prices.** None is a table of something else.
- **They do not measure the same thing.** Some give "sales prices", some "closing prices"; one says its prices are adjusted for a later split.
- **The rule reads some wrongly.** One report puts two years side by side, so the rule takes only the first year's two numbers. One gives two stock exchanges, one gives two classes of shares; the rule takes the first two columns it meets.

**What is not established:**

- **Why seven reports with a traded stock gave no table.** Among them are PepsiCo, Chevron and Sears Holdings. The AI did not open them; a likely cause (M) is that the table sits in an attached annual report to shareholders or is laid out with quarters as columns.
- **Whether the numbers extracted are right.** There is no second source to compare them with.

**What this adds to section 10:**

- By one simple rule, about half of the reports give a table; a third of the rest have no traded stock at all. A better rule would raise the share, at the cost of more special cases.
- **The sample is not "companies that failed".** A form for leaving an exchange is also filed when a company moves one class of security or one listing; PepsiCo and Chevron are in the sample and did not end.
- The limits of section 10 stand: a range per quarter, not a price; nothing after the last annual report; no tagged statements for those years.

## 12. Trial: a key from ended stocks to SEC companies, by name

Written by the AI on 2026-11-25 at 18:03, on the student's ruling of 17:58 (decision record, entry 126). A first trial on files already on disk; it builds no key for use.

**What was matched.** Alpha Vantage's list of delisted stocks gives a name per symbol. The SEC's index of the first quarter of 2015 gives the name and company number of everyone who filed then. The trial takes the delisted stocks that, by Alpha Vantage's dates, traded through that whole quarter, and looks for their names among the companies that filed a periodic or current report in it (forms 10-K, 10-Q, 8-K, 20-F, 40-F, 6-K).

**The rule for comparing names** (in `Checks/check_stage4_sources.py`, function `name_key`): upper case; signs removed; "&" read as "and"; common endings and share words dropped (for example Inc, Corp, Ltd, Holdings, Group, Class A, Common Stock, state abbreviations). Two names match if what remains is equal.

| | Count |
|---|---|
| Different name forms among the SEC filers of the quarter | 8,616 [D80] |
| Delisted stocks that traded through the quarter | 2,547 [D81] |
| Matched to exactly one SEC company | 1,698 [D82], which is 66.7 [D85] % |
| Matched to more than one | 23 [D83] |
| Matched to none | 826 [D84], which is 32.4 [D86] % |

**What the AI saw in a handful of cases** (by eye; not checked by script):

- **Matches that look right:** for example "Abaxis Inc" to "ABAXIS INC".
- **Misses from a later name:** Alpha Vantage shows a company's last name, the index the name at the time. "Altaba Inc" was filing as Yahoo in 2015 and is not found.
- **Misses that are not companies' common stock:** preferred-share series and similar lines of the list.
- **Misses of foreign companies** that did not file these forms.
- **Doubles:** two SEC companies with nearly the same name.

**What is not established:**

- **Whether the 1,698 matches are right.** Equal names are not proof of the same company; only six were read.
- **How many of the misses a better rule would find.** Former names are in each company's SEC record; using them means one request per company.
- **Other quarters.** A key for 2010 to 2026 needs the index of every quarter, about 67 files of 5 MB.

## 13. Built on the student's order: the list of companies and the key

Written by the AI on 2026-11-25 at 18:36 (decision record, entries 145 and 149). Both tables are made by `General tools/build_company_list.py` from downloaded files and lie under `Processed data/`, each with a record of its inputs and their hashes. No table was edited by hand.

### 13.1 The list of companies

**What it is:** one row per company that filed a periodic report (forms 10-K, 10-Q, 20-F or 40-F) in any quarter from the first of 2010 to the third of 2026, read from the SEC's index of all filings (67 files, C, S055). Each row has the first and last such quarter, the names the company used and when, the first date of a form for leaving an exchange or ending registration, and its industry code, country and size category.

| | Companies |
|---|---|
| In the list | 21,317 [D90] |
| Filed a periodic report in the third quarter of 2026 | 5,749 [D94] |
| Filed a leaving form at some time | 12,212 [D95] |
| With an industry code | 14,778 [D91] |
| **Without an industry code** | 6,539 [D92], which is 30.7 [D93] % |

| Industry division | Companies |
|---|---|
| Manufacturing | 4,709 [D96] |
| Finance, insurance, real estate | 4,000 [D97] |
| Services | 2,808 [D98] |
| Mining | 1,065 [D108] |
| Transport and utilities | 990 [D109] |
| Retail trade | 627 [D110] |
| Wholesale trade | 333 [D111] |
| Construction | 144 [D112] |
| Farming, forestry, fishing | 90 [D99] |
| Public administration and other | 12 [D113] |
| No code | 6,539 [D92] |

- **Why so many have no code.** The industry code comes from the SEC's statement files, and the AI fetched one per year (the first quarter of each year, 18 files, 1.5 GB) to save room. A company that never appears in those quarters, or that filed before tagged statements were required of it, has no code here. 1,787 [D100] of the companies without a code filed in 8 quarters or more, so they are not all short-lived. Some of the rest are trusts and funds that file annual reports and have no stock; they were not told apart.
- **What this means for the lock.** One in five of farming's 90 [D99] companies is 18 [D114]. "No code" is, as things stand, the largest group of all; under your ruling it would be a stratum of its own unless you rule otherwise.
- **A leaving form is not an ending.** It is also filed when one listing or one class of security is moved (section 11).

### 13.2 The key from stock symbols to company numbers

**What it is:** one row per stock symbol tied to an SEC company number. Current tickers come from the SEC's own list. An ended stock from Alpha Vantage's list is tied only if its name, in matching form, equals a name that exactly one company used in quarters that overlap the stock's trading dates.

| | Stocks |
|---|---|
| Delisted stocks from 2010 on in Alpha Vantage's list | 7,550 [D101] |
| Tied to exactly one company (in the key) | 3,981 [D102], which is 52.7 [D103] % |
| Several companies with that name: left out | 133 [D104] |
| No company with that name: left out | 3,302 [D105] |
| No name in the list: left out | 134 [D106] |
| Current tickers from the SEC's list (in the key) | 10,400 [D107] |

- **About half of the ended stocks are tied.** The other half stay outside any table that needs both a price and a statement. So the gap of the stage 5 report (section 3, point 1) is narrowed, not closed.
- **The share is lower than in the trial of section 12** (66.7%). The trial took only stocks that traded through one whole quarter and also counted companies that filed current reports; the list here holds only companies with periodic reports.
- **Not established:** whether the 3,981 ties are right. Equal names do not prove the same company. No tie was checked by a second fact, such as the leaving date against the delisting date.
- **Tiingo's ended tickers** carry no names, so they are tied only through Alpha Vantage's symbols and dates. A symbol used twice needs the dates to tell the two apart; that step is not built.

### 13.3 The split tool and the loader

- **`General tools/split_tool.py`** puts companies on the training or the test side: inside each industry division it orders the companies by a keyed hash of a seed text and takes the stated share, one in five by your ruling, for the test side. It writes the list of sides and a line in a register, checks itself, and makes the training and test copies of a table.
- **`General tools/data_loader.py`** is the one way to read a copy. Every reading gets a receipt; every reading of the test side is written into a list before any row is handed out and needs a purpose in words. This follows your rule that the test set may be viewed and tested against, while nothing measured on it may influence the training side.
- **Tested on made-up data** (`General tools/test_split_and_loader.py`, all labelled simulated): 36 tests, 0 failures.
- **No split has been made.** The tool needs a seed text from you, and two rulings: what happens to the companies without an industry code, and banks and insurers.
- **What the loader cannot do:** it cannot tell whether a result seen on the test side later changed a choice on the training side. It makes every reading visible so that a person can check the order of events.

## 14. After the student's orders of 18:44 and 18:46: files deleted, list rebuilt, master split made

Written by the AI on 2026-11-25 at 18:57 (decision record, entries 153 to 157).

### 14.1 Files deleted, on record

The student ordered: delete files that are not necessary under the latest rules, and keep their entries so that the addresses stay available. Each deleted file is a row in `Data downloads/Deleted files.tsv` (file, size, hash, time, reason); its row in `Data downloads/Download manifest.md` stays and holds the address. 85 [D150] files were deleted, 4.3 [D153] GB in all.

| What | Files | Why it was not needed |
|---|---|---|
| The SEC notes file of April 2026 | 1 | revenue by geography is dropped (entry 90) |
| 21 annual reports of early 2008 and the SEC's index for two quarters of 2008 and 2009 | 23 | the trials on prices before 2010; the study starts in 2010 (entry 96) |
| A working paper on earnings surprise and 8 files of Apple's figures | 9 | the two measures they served are dropped (entry 107) |
| Three failed answers of Alpha Vantage (two empty, one rate notice) | 3 | they hold no data |
| SEC statement files of 49 quarters | 49 [D151] | only each file's list of filings was needed; it is kept as a small table (14.2) |

The first four rows are 36 [D152] files. **Kept:** everything a ruling in force rests on, among it the 18 statement files fetched earlier (one per year and the latest), which hold the numbers that company measures will need.

**Later state, added by the AI at 22:10 on 2026-11-25 (decision record, entries 217 and 218):** the counts above are those of the order of 18:44 only. On the student's order of 22:06 the 17 first-quarter statement files were deleted as well; `2026q3.zip` is kept. The AI's reason: since 19:55 the file `Data downloads/SEC company facts/companyfacts.zip` (source S064) is on disk and holds every tagged fact with a standard tag of every filer for all periods, and what was read from the 17 files stays in `Ad hoc/2026-11-25 Coverage and spreads/`. What the 17 files held and that file does not: tags a company made itself, and the place of each line in the statements. The files of the profit search and the 27 trial reports were deleted too. All are rows of `Data downloads/Deleted files.tsv`, with how to fetch each again. **Rechecked at 22:16 on the student's order (entries 223, 224):** the sentence above that the 18 files "hold the numbers that company measures will need" no longer holds. The student's ruling of 18:26 is to keep the items needed, not the files; the items read are kept; the company-list builder works from the small tables of 14.2; a measures table, if ordered, would be read from the file of all tagged facts. The 17 files are not fetched again.

**What the deletions cost:** 33 numbers in two documents can no longer be computed again from their source. Their check scripts now compare them with the value saved on the last full run and say so ("retired"). This follows the student's permission of 18:46 to modify or omit a check for a file that is no longer needed.

### 14.2 The list of companies, rebuilt with industry codes from every quarter

To fill the missing industry codes the AI fetched the statement file of each of the 49 other quarters, kept its list of filings as a small table under `Processed data/SEC filer labels/` (67 [D126] tables, one per quarter, 13 MB together), and deleted the large file again. The earlier list and key are kept beside the new ones under names that say they are superseded.

| | Companies |
|---|---|
| In the list | 21,317 [D120] |
| With an industry code | 16,827 [D121] |
| Without an industry code | 4,490 [D122], which is 21.1 [D123] % (before: 30.7%) |

- **Who still has no code.** 930 [D125] of them filed in 8 quarters or more. Among those the AI saw companies such as Alabama Power and Duke Energy Progress, which report together with a parent company; the statement files list such a filing under the parent's number only. Others filed before tagged statements were required of them, or are trusts and funds. The AI did not sort them further.
- **188 [D124] companies changed division** against the first build: their industry code changed over the years, and the latest one is used.
- **The key is unchanged:** 3,981 of 7,550 ended stocks tied (13.2).

### 14.3 The master split

Made with `General tools/split_tool.py` on the student's rulings: by company; the industry division as stratum; one in five to the test side; no minimum; the student's seed text "2026-11-25_six_forty_four". The tool's own check passes: a fresh calculation gives the same side for every company.

| Industry division | Companies | On the test side |
|---|---|---|
| Manufacturing | 5,278 [D131] | 1,056 [D160] |
| Finance, insurance, real estate | 4,383 [D132] | 877 [D161] |
| Services | 3,339 [D133] | 668 [D162] |
| Mining | 1,246 [D134] | 249 [D163] |
| Transport and utilities | 1,175 [D135] | 235 [D164] |
| Retail trade | 740 [D136] | 148 [D165] |
| Wholesale trade | 380 [D137] | 76 [D166] |
| Construction | 159 [D138] | 32 [D167] |
| Farming, forestry, fishing | 110 [D139] | 22 [D168] |
| Public administration and other | 17 [D140] | 3 [D169] |
| No code | 4,490 [D141] | 898 [D170] |
| **All** | 21,317 [D127] | 4,264 [D128], which is 20.0 [D130] % |

- **Training side:** 17,053 [D129] companies.
- **"No code" is a stratum of its own.** That is the AI's application, since no ruling said otherwise. It can be left out later without changing the side of any other company, because each stratum is split on its own; the tool's tests show this.
- **Banks and insurers are in, as one stratum,** until you rule. Leaving them out later changes no other company's side either.
- **What exists and what does not:** the list of which company is on which side exists (`Data splits/master/units.csv`). No table has been copied into a training or a test copy yet, because no table for models exists; nothing has been read from a test side.

## 15. Added 2026-11-27: economy sources read at DBnomics, a Philippine source given by the student, and what the Gemini report adds

Written by the AI (Claude Fable 5.2) on 2026-11-27 at the student's messages of 09:40, 09:49 and 09:59 (decision record, entries 368, 369 and 371). **Nothing was downloaded.** The sections above are left as written. Evidence marks as in the head of this file; **S** = known from a search summary only. The numbers of this section stand in `Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/sources read on 2026-11-27 at DBnomics.tsv`, which the AI copied from what the interface answered; they can be read again at the addresses of source S075 and cannot be computed from a file on disk.

### 15.1 Read at DBnomics (C, S075)

DBnomics republishes series of the BIS, the OECD, the IMF, Eurostat and national agencies, and the download gate reaches it (section 9 of `Rulings on measures and what followed.md`). For each data set the AI counted the areas that have a series, and read whether 36 areas are among them: the areas where most of the project's companies have their address.

| Family | Data set | Clock | Areas with a series | Of the 36 areas, missing |
|---|---|---|---|---|
| Prices | BIS, consumer prices | month | 63 | Taiwan, Cayman Islands, Bermuda, British Virgin Islands |
| Policy rate | BIS, central bank policy rates | month | 49 | Singapore, Ireland, Luxembourg, Taiwan and the three registration places |
| Exchange rate | BIS, real effective exchange rate, broad basket | month | 64 | the three registration places |
| Property prices | BIS, residential property prices | quarter | 61 | Taiwan, Argentina and the three registration places |
| Government and private debt | BIS, total credit (the series of measures E01 and E02) | quarter | 48 each | Taiwan, the Philippines and the three registration places |
| Household income | OECD, household dashboard: real gross disposable income per person | quarter (Canada and the United Kingdom: 2007-Q1 to 2025-Q4) | 25 | China, Hong Kong, Israel, Singapore, Brazil, Malaysia, Switzerland, Taiwan, Mexico, Luxembourg, India, South Korea, Argentina, South Africa, the Philippines, Indonesia, Colombia and the three registration places |
| Consumer spending | OECD, household dashboard: real consumption per person | quarter and year | 42 | China, Hong Kong, Singapore, Brazil, Malaysia, Taiwan, India, Argentina, South Africa, the Philippines, Indonesia and the three registration places |
| Output | OECD, quarterly national accounts: GDP, chain-linked volume | quarter | 57 | China, Hong Kong, Singapore, Malaysia, Taiwan, the Philippines and the three registration places |
| Output and consumer spending | IMF, International Financial Statistics as DBnomics holds them (last updated 2025-08-25): real GDP; real household consumption | quarter | 71; 62 | China, Malaysia, Taiwan and the three registration places |
| Wages | OECD, average annual wages | year | 42 | China, Hong Kong, Singapore, Brazil, Malaysia, Taiwan, India, Argentina, South Africa, the Philippines, Indonesia and the three registration places |
| **Publication dates** | OECD, "Short-term economic statistics revisions": each series as each monthly edition published it, editions from February 1999 | by edition | GDP volume 42; household consumption 42; consumer prices 38 (edition of June 2010); hourly earnings 29 | for GDP: China, Hong Kong, Singapore, Malaysia, Taiwan, India, Argentina, the Philippines and the three registration places |
| Household income, China | National Bureau of Statistics of China, per capita disposable income | quarter | 1 | the copy at DBnomics holds 6 quarters only (2024-Q3 to 2025-Q4) |

- **This changes two statements above.** Section 9.5 says of publication dates for other countries "not checked", and section 9.9 lists them as not found. The OECD's data set of revisions holds them for 42 areas for GDP and household consumption, 38 for consumer prices and 29 for hourly earnings (areas counted for one edition each). No value was read.
- **On disk and not noted before.** The BEA's monthly file `Data downloads/BEA/NipaDataM.txt` holds real disposable personal income, total and per person (the BEA's series A067RX and A229RX), and the PCE price index (DPCERG). Measure E03 therefore needs no fetch from FRED for its values; FRED's archive is still the source of the earlier versions.
- **The files on disk are now read through one module,** `General tools/economy_files.py` (tests: `General tools/test_economy_files.py`).
- **Limits.** A count of areas says that a series exists, not from which year, nor how many periods it has; spans were read for two series only. The areas outside the 36 were counted and not named.

### 15.2 Philippines: the national accounts page that the student gave (S074)

- **Not read.** The page answered the built-in browser with HTTP 403 and a check against bots, which the AI did not try to pass. The points of source block S074 are from a search summary (S): the accounts appear once a year; the page lists files for 2000 to 2023 and a newer release reaches 2025; one of the four institutional sectors is households; the technical notes name disposable income per person among the derived indicators.
- **What the sources read give for the Philippines (C, S075, and the files on disk):** real GDP and real household consumption by the quarter (IMF, the copy last updated 2025-08-25); consumer prices and the policy rate by the month, the real effective exchange rate by the month and property prices by the quarter (BIS); 12 of the 14 yearly World Bank indicators with 12 or more of the 16 years. **No BIS credit series** (measures E01 and E02 by the quarter) and none of the OECD data sets read. The IMF's yearly government debt has the Philippines (`Rulings on measures and what followed.md`, section 28).
- **Companies.** 8 companies of the project's list have a Philippine address or report in Philippine pesos; all 8 have profit by fiscal year in tagged facts; 1 has a stock symbol in the ticker key. Companies listed only in the Philippines are not in the list: their statements are documents (section 9.8), and no source of their prices was checked.

### 15.3 The Gemini report's sources against the economy measures (G unless marked; `Gemini report stock-take.md`, section 3)

| Row of the stock-take | Source | Could serve | State |
|---|---|---|---|
| 17 | FRED and ALFRED | E03, E05, E07 and their earlier versions (United States) | read in the browser; FRED does not answer the gate; the values of E03 are on disk in the BEA's file (15.1) |
| 18 | Federal Reserve, Z.1 | household and company debt of the United States (the catalogue's `CMDEBT`, `BCNSDODNS`) | not checked |
| 19 | BIS, total credit, credit-to-GDP gaps, debt service ratios | E01, E02; the debt service ratio is on disk and is no measure of the register; the credit-to-GDP gap is a data set of the BIS at DBnomics (C: `Data downloads/DBnomics/provider BIS.json`), not downloaded | on disk in part |
| 20 | World Bank, World Development Indicators | yearly series of every family | on disk (14 indicators) |
| 21 | IMF, DataMapper and SDMX | E01, E02 yearly; output and consumption by the quarter | read in the browser; refused the gate; a copy at DBnomics (15.1) |
| 22 | OECD, SDMX | E04, output, consumption, wages, publication dates | read through DBnomics (15.1); the OECD's own interface was not tried |
| 23, 25 | BLS: census of employment and wages; employment statistics; job openings | wages and jobs by industry, United States (a finer E07) | not checked; the BLS is a provider at DBnomics (C, S075) |
| 24 | U.S. Census: business patterns and tables that tie industry codes | tying a wage series by industry to the SEC's industry code | not checked |
| 26, 27 | World Bank and IMF, commodity prices | no measure of the register; prices of commodities by the month | not checked |
| 28 | U.S. EIA | no measure of the register; energy prices and volumes | not checked; needs a free key |
| 29 | Kenneth French's data library | benchmark of the U.S. market (on disk); the report says it also has developed markets outside the United States | U.S. file on disk; the others not checked |
| 5, 6, 7 | European filings at `filings.xbrl.org`; GLEIF; OpenFIGI | statements of companies that do not file with the SEC; the legal and the head-office address of a company; identifiers that tie a stock symbol to a company | not checked; section 9.8 for the first |

None of the seven company measures of the Gemini report is in use (measure D01). The economy measures it names beyond the register are the credit-to-GDP gap, the debt service ratio, the spread of high-yield bonds, the gap between long and short interest rates, commodity prices and wages by industry; none is a measure of the register, and whether one is added is the student's decision. The AI's evaluation of them is in `Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/report (written by the AI, 2026-11-27).md`.

## 16. Added 2026-11-27, afternoon: the Philippine accounts on disk, the lists of areas of the data sets as files, and official sources of the economies that lacked a series

Written by the AI (Claude Fable 5.2) on 2026-11-27 at the student's order of 12:46 (decision record, entry 378: "Update the data catalogue. I permit you to attempt your own research to see if you can fill in missing data from current known data sources and data sources that you know to be potential good information sources that haven't been read properly or at all."). The sections above are left as written. Evidence marks as in the head of this file and in section 15, and one more: **A** = reported by a helper agent of the AI (Claude Sonnet 5.5 at maximum effort) from web research, in one of the two documents of source S078; the agent marks in each row whether it read the page, knows the point from a search summary only, or from memory. A point marked A was **not** read by the AI at the source and meets no need of section 1 by itself. The numbers of this section are computed by programs of `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/` from files on disk, and its report has the tables.

### 16.1 On disk now

| What | Where | Source | Read by |
|---|---|---|---|
| The Philippine Statistics Authority's "Consolidated Accounts and Income and Outlay Accounts of the Philippines": 11 Excel files, 13 sheets, yearly values 2000 to 2025 in million pesos at current prices, "As of June 2026" | `Data downloads/PSA/` | S076; downloaded by the student, copied in by the AI with a hash check before and after | `General tools/economy_files.py` (psa_yearly_table, psa_series, psa_factor_shares) |
| The lists of areas of 14 data sets under 25 selections (which area has a series) | `Data downloads/DBnomics/`, files named "series facets R01" to "R26" (R24 timed out twice and is missing) | S077; fetched through the gate | `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/economy_sources.py` |
| The SEC's notes data set of April 2026 (178 MB), fetched again; the same SHA-256 as on 2026-11-25 | `Data downloads/SEC notes data sets/2026_04_notes.zip` | S048 | `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/philippines.py` |

No series of values of any other economy was fetched.

### 16.2 The Philippines

**What the PSA files give (C, S076).** One value a year, 2000 to 2025, at current prices. For the measures of the register:

| Measure | In the files | Not in the files |
|---|---|---|
| E04 household income | the income and outlay account of households including NPISHs: total income and its five kinds, the seven uses, gross saving. Gross disposable income is not a printed line; it equals final consumption plus gross saving (6,998,550 million pesos in 2010; 22,375,309 in 2025) | a value by the quarter; a value at constant prices; income per person of households (the files give national disposable income per person) |
| E05 private GDP generation | GDP by income and by expenditure; GDP by institutional sector (non-financial corporations 47.874 percent of GDP in 2025, financial corporations 10.651, general government 8.723, households 32.752) | constant prices; quarters |
| E06 consumer spending | household final consumption expenditure, one total | spending by category; constant prices; quarters |
| E07 wages | compensation of employees, in total and by sector | a wage per worker or per hour |
| E01, E02 debt | none (the government's property expense and saving are there) | every stock of debt |

- **Checks of the reading.** Eleven accounting identities inside and between the files hold in each of the 26 years to the third decimal (`Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/philippines - identities in the PSA files.tsv` in the folder named above).
- **How much the files add to what was on disk.** The World Bank's yearly series for the Philippines are on disk (12 of 14 indicators). Growth of household gross disposable income, after the World Bank's consumer price inflation, moves with the World Bank's growth of GNI per person with a correlation of 0.959 over 2010 to 2025 (16 years), and with its real household consumption with 0.894. The files add the household sector's own income, saving and the split of GDP by sector; they add no clock finer than a year.
- **Other official sources of the Philippines (A, S078, part 1; the PSA's pages refused the agent as they refused the AI).**

| Family | Agency and series | Clock | How the agent knows |
|---|---|---|---|
| Output, consumer spending | PSA, quarterly GDP series at constant 2018 prices (said to run from Q1 1981) and household final consumption expenditure (from Q1 2000); also in the IMF's data at DBnomics (C, S077: the Philippines has both series) | quarter | search summary only |
| Prices, policy rate | PSA consumer price index; Bangko Sentral ng Pilipinas (BSP), "Summary of Monetary Policy Decisions" (decisions from 11 February 2016 in the edition read); both also at the BIS (C, S077) | month; by decision | BSP: read on the page |
| Government debt | Bureau of the Treasury, "National Government Outstanding Debt", a PDF named 1993 to 2024, and monthly press releases | month | read on the page (two pages of the PDF) |
| Private debt | BSP, loans outstanding of universal and commercial banks; depository corporations survey with historical Excel files | month | read on the page |
| Household income by the quarter | none named; the Family Income and Expenditure Survey comes every three years | | search summary only |
| Publication dates | BSP advance release calendar; PSA release calendar; dated editions stay online | | BSP: read on the page |

- **Companies (C, the project's tables).** 8 companies of the list have the Philippines as home economy (7 by a Philippine address, reporting in dollars; 1 by reporting in pesos). 5 have profit for 5 or more fiscal years. 1 has a stock symbol, and it is the only one with fiscal years that also have a listed price (PLDT Inc., company number 78150: 10 such years, 192 months of price span). The other 7 are small companies with no symbol.
- **Revenue from the Philippines (C, S048; one month of filings).** In the SEC's notes data of April 2026, 215 of 725 annual filings split revenue by geography alone under one of six revenue tags; 4 of the 215 name the Philippines as a region of revenue, and 8 annual filings have any fact that names the Philippines on a geography axis. The Philippine share of revenue, where the filing gives both numbers: 10.04, 9.40, 8.79 and 0.01 percent. None reaches 50 percent. One month, mostly reports of foreign filers for 2025; a lower bound for the year.

### 16.3 Which area has a series: now a file for every area

In the morning the AI read these lists in the browser and noted the presence of 36 areas only (section 15.1); an economy outside the 36 fell into a low tier as a lower bound. The lists are on disk now (S077), and a program reads the presence of every area. The 18 counts of areas copied by hand in the morning equal the counts from the files.

Seven selections are new: BIS exchange rates against the dollar by the month (187 of the project's economy codes); Eurostat's quarterly accounts by sector, gross disposable income of households (20); Eurostat's quarterly GDP (39); the IMF's consumer price index by the month (185), exchange rate by the month (205) and unemployment rate by the quarter (115); the BIS debt service ratio (32).

**The tiers with every area read** (the tier rule of the morning, unchanged; `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/economies - companies, series on disk, sources read, tier.tsv` in the folder named above):

| Tier | Home economies with a company | Companies | Of them with profit, 5 or more fiscal years with a listed price |
|---|---|---|---|
| A | 22 (was 16) | 16,424 | 5,537 |
| B | 16 (was 13) | 829 | 246 |
| C | 3 (was 2) | 952 | 229 |
| D | 26 (was 35) | 85 | 18 |
| E | 9 (was 10) | 61 | 19 |
| none | | 2,966 | 72 |

Moved up: Czechia, Finland, Hungary, Norway, Portugal (D to A); the euro area as a whole, for companies that report in euros without an address in a member country (E to A); New Zealand, Thailand, Türkiye (D to B); the Russian Federation (D to C). The Philippines stays in D under this rule, because the rule asks for the BIS series of private debt and the BIS has none for the Philippines; section 16.2 names the national series that would stand in its place.

**Families still without a reading, for the economies with 5 or more companies outside tier A:**

- Household income by the quarter: Hong Kong, Israel, Singapore, Brazil, Malaysia, Switzerland, Mexico, Taiwan, Luxembourg, India, South Korea, Argentina, South Africa, Colombia, the Russian Federation, Indonesia, the Philippines, New Zealand, Thailand, Türkiye, and the tier D and E economies. Sections 16.4 and 16.5 say what national sources were found.
- Output and consumer spending by the quarter: China and Malaysia (not in the IMF's copy at DBnomics nor in the OECD's sets read); Taiwan; the United Arab Emirates, Peru, the Dominican Republic, Georgia, Macao and Puerto Rico; consumer spending also for the Russian Federation.
- The BIS debt series: Taiwan, the Philippines, the United Arab Emirates, Peru, Cyprus, the Dominican Republic, Georgia, Macao, Puerto Rico.
- Publication dates for output: China, Hong Kong, Singapore, Malaysia, Taiwan, India, Argentina, Thailand, the Russian Federation, the Philippines and the tier D and E economies.
- A policy rate of their own is missing for Ireland, Luxembourg, Finland and Cyprus, which are members of the euro area; the BIS has the euro area's rate. It is also missing for Singapore, Taiwan, the United Arab Emirates, the Dominican Republic, Georgia, Macao and Puerto Rico (for Singapore, M: its central bank steers the exchange rate and sets no policy rate).
- Puerto Rico (14 companies), the U.S. Virgin Islands and Guam have none of the series under their own codes. They use the U.S. dollar; whether their companies are read with the series of the United States is not ruled.

### 16.4 Official sources in Asia and the Pacific (A, S078, part 1, unless marked)

| Economy | Household income by the quarter | Other families asked |
|---|---|---|
| Taiwan | yearly only (DGBAS, Survey of Family Income and Expenditure) | found, each read on the page by the agent: DGBAS quarterly GDP and private consumption, seasonally adjusted, chained (2021); consumer prices by the month; the central bank's discount rate (dated changes from 2008); the finance ministry's debt by the month; the central bank's "Claims on Private Sector" by the month; release calendars. First periods of the quarterly files not seen |
| China | found: National Bureau of Statistics, per capita disposable income of residents, released each quarter as a sum from January (not a single quarter), nominal with real growth | quarterly GDP as growth rates and current-price levels, no constant-price level; no quarterly consumption in the accounts (a per-person survey series exists); consumer prices by the month as percentage changes; loan prime rate by the month; central government debt by the quarter; loans by the month |
| Malaysia | yearly only (household income survey) | quarterly real GDP by kind of expenditure, with private final consumption, at constant 2015 prices: **C**, read by the AI at the public interface of data.gov.my on 2026-11-27: the first rows are dated 2015-01-01 and the last 2026-07-01, so the data set does not reach back to 2010; consumer prices by the month from 1980; overnight policy rate decisions from 2004; central government debt by the quarter; credit by the month; data under CC BY 4.0 |
| Hong Kong | a survey series: median monthly household income by the quarter (General Household Survey); not disposable income | |
| Singapore | found: "Personal Disposable Income and Saving", a quarterly release; first period not seen | |
| South Korea | found: the statistics agency's household income and expenditure survey by the quarter (income per household); the Bank of Korea was also named | |
| India | yearly only (National Accounts Statistics) | |
| Indonesia | possibly by the quarter in the statistics office's integrated accounts by sector, 2016 on; from search snippets only, the site refused access; needs checking | |

Pages that refused the agent's tools, which it did not get around: psa.gov.ph and openstat.psa.gov.ph (HTTP 403), bps.go.id (403), bi.go.id (connection reset), one page of stat.gov.tw (403); pages of SingStat's table builder and of Hong Kong's statistics department returned no text.

### 16.5 Official sources in other regions, and three international sources (A, S078, part 2, unless marked)

**Household income by the quarter:**

| Economy | Found | Series | How the agent knows |
|---|---|---|---|
| Brazil | yes, by the month | Banco Central do Brasil, gross disposable national income of households ("RNDBF"), series 29029, 29023 and 29027 of its time series system, from March 2003 to September 2026 | read on the page and at the bank's interface |
| Mexico | yes | INEGI, quarterly accounts by institutional sector (base 2018), from 2008 Q1; also in the OECD's quarterly accounts by sector, 2008 Q1 to 2026 Q1 | titles read on the page; the spans at the OECD's interface |
| Colombia | yes | DANE, quarterly national accounts by institutional sector; in the OECD's set 2016 Q1 to 2026 Q2 | read on the page and at the OECD's interface |
| South Korea | yes | in the OECD's quarterly accounts by sector, 2010 Q1 to 2024 Q4 (section 16.4 names the national survey) | read at the OECD's interface |
| South Africa | yes | South African Reserve Bank, Quarterly Bulletin, disposable income of households | search summaries only |
| Argentina | a survey measure only | INDEC, income per person from the household survey of 31 urban areas, by the quarter | search summaries only |
| Switzerland | yearly only | Federal Statistical Office, sequence of accounts by sector, 1995 to 2025; an experimental quarterly table per household, 2020 Q1 to 2023 Q2 | read on the page |
| Luxembourg | yearly only | STATEC, annual sector accounts; Eurostat marks its quarterly values as not for publication | read on the page |
| Israel | not found at the sites searched | the Bank of Israel has a table "Private Disposable Income, Consumption, And Saving" whose clock was not read | read on the page |

Release calendars or kept earlier editions were found for all eight economies of this table that were asked (Brazil, Mexico, Argentina, Colombia, Switzerland in part, Luxembourg, Israel in part, South Africa).

**The OECD's quarterly accounts by institutional sector** (data flow `DSD_NASEC1@DF_QSA` of the agency OECD.SDD.NAD, 41 area codes): gross disposable income of households and NPISH is there for South Korea, Mexico and Colombia; Brazil is in the flow without that item; South Africa and Luxembourg have it for the whole economy only; Switzerland and Israel are not in the flow. **C** for the presence of the three: the AI read the same data set at DBnomics on 2026-11-27 in the browser (selection: by the quarter, item B6G, sector S1M; 106 series; 29 area codes, among them KOR, MEX and COL; indexed by DBnomics on 2026-06-04; nothing saved to disk). **Under the tier rule this would move South Korea, Mexico and Colombia from tier B to tier A** (21, 38 and 11 companies). The tiers of section 16.3 were computed before this was known and were not computed again.

**The euro area as one economy** (Eurostat, read at its interface by the agent; area code EA21, "Euro area – 21 countries (from 2026)"): gross disposable income of households and NPISH by the quarter, nominal, 1999 Q1 to 2026 Q2 (`nasq_10_nf_tr`), and real per person as an index (`nasq_10_ki`); real GDP by the quarter 1995 Q1 to 2026 Q3 and real household consumption 1995 Q1 to 2026 Q2 (`namq_10_gdp`); consumer prices by the month, January 1996 to October 2026 (`prc_hicp_minr`). The ECB's own data portal answered every call with HTTP 503.

**The IMF's data after "International Financial Statistics"** (read by the agent at the public interface `api.imf.org`, SDMX 2.1, no account): quarterly national accounts are the data flow QNEA (version 7.0.0) of the agency IMF.STA; consumer prices the flow CPI (5.0.0); the Global Debt Database the flow GDD (2.0.0) of IMF.FAD, by the year. **China is in the quarterly accounts with real GDP and without household consumption. Malaysia is in with both** (household consumption 2015 Q1 to 2026 Q1). Taiwan has a code and no series in these two flows; the World Economic Outlook has yearly series for it. This closes the gap of section 15.1 for Malaysia's output and consumption from 2015 on and for China's output; whether the gate reaches `api.imf.org` was not tried.

### 16.6 What is still missing after this research

- **Household income by the quarter:** Taiwan, Malaysia, India, the Philippines, Switzerland and Luxembourg have yearly accounts only; Israel was not found; Hong Kong and Argentina have survey series of another kind; Indonesia is unclear; China's series is a sum from January.
- **Malaysia before 2015:** the quarterly real GDP of both sources read begins in 2015 Q1.
- **Publication-date editions** outside the OECD's set of revisions: release calendars exist for every economy asked, and dated releases stay online, but no source of earlier values as a data set was found.
- **Taiwan** is in none of the international sets read except exchange rates, the IMF's consumer prices at DBnomics and the yearly World Economic Outlook; its series are at its own agencies (section 16.4).
- **Not done:** no series of values was fetched; no point marked A was read by the AI at the source except Malaysia's quarterly GDP; first and last periods are known only where the tables say so.

## 17. Added 2026-11-30: the IMF's data portal, read at the student's order (decision record, entries 411 and 412)

Source S079. The AI's note with the numbers and their check: `Ad hoc/2026-11-30 IMF data for the gaps of the economies/note (written by the AI, 2026-11-30).md`.

- **What the portal is.** data.imf.org lists 117 data sets; its interface for programs (api.imf.org) lists 233 data flows and answers the download gate. The IMF's DataMapper (S040) refuses the gate; the data portal is another interface of the IMF.
- **What it fills for the 40 covered economies.** The IMF's columns of government debt (E01: World Economic Outlook, all 40) and of private debt (E02: Global Debt Database, 39, not the euro area as a whole); real GDP by the quarter (38 with 48 or more of 64 quarters) and real private consumption by the quarter (37).
- **What it does not fill.** Household income (E04), consumer spending by category (E06) and wages (E07: a wage rate with enough periods for 4 economies). Hong Kong's quarterly accounts are listed without values; China has no quarterly consumption; Malaysia's quarterly accounts begin in 2015.
- **After this section was written** the student decided (09:57 on 2026-11-30, decision record, entry 413) that the IMF's yearly debt series may stand in for the BIS's quarterly one in tiers B and C. 64 economies are covered since then; `Collection coverage.md` has the rule and the numbers. The two points around this one describe the state before that decision.
- **Economies outside coverage.** None reaches tier B or C under the tier rule, which asks for the BIS's quarterly series of private debt. With the IMF's yearly debt series in its place, 16 economies would have everything else that tier B asks for and 12 more what tier C asks for; 8 would not (Taiwan and Puerto Rico among them). Counts of companies: the note, point 5.
- **Addition to section 16:** its last list says that Taiwan is in the IMF's consumer prices at DBnomics. The IMF's own consumer price data set, read on 2026-11-30, holds no series for Taiwan; the two statements are about two different copies of the IMF's data.

## 18. Added 2026-12-01: exchange rates by the month, read by the pipeline to convert values (decision record, entries 470 to 472)

Source S086. These are the BIS's exchange rates against the U.S. dollar by the month, for all areas. Two files were fetched on 2026-11-27 by `General tools/fetch_economy_series.py` (rows 9998 and 9999 of `Data downloads/Download manifest.md`): one holds the average of each month, the other the rate at the end of each month. Section 9.6 above names only the yearly averages (S057).

- **What reads them.** `General tools/exchange_rates.py`, new on 2026-12-01; its text gives every rule. It keeps the months from 1999-01 (its constant FIRST_MONTH). It reads the euro from the series of the euro area (XM). For a currency that several areas share, it counts a month only where the areas agree.
- **What uses them.** Stage 6 (`General tools/find_item_values.py`) converts a value that a report states only in another currency into the currency of its row. A value at a date uses the end-of-month rate nearest to that date; a value of a period uses the average rates of its months, weighted by days. This follows the student's ruling of 08:46 on 2026-12-01 (entry 470). The conversion was tested on made-up rates and has NOT been run on the data (state at 09:17 on 2026-12-01).
- **Not yet counted by a saved program:** for how many of the values that stage 6 sets aside the files hold a rate.
