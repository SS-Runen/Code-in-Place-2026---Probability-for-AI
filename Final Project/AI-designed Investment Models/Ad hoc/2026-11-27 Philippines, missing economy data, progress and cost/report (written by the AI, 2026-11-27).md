# The Philippines, sources for missing economy data, what is processed and checked, what the tiers cost, and the cost of the remaining work

Written by the AI (Claude Fable 5.2) on 2026-11-27 at the student's messages of 12:46 to 12:59 (decision record, entries 378 to 380). It is the AI's analysis, not the student's text and not a result of the project. Nothing here was decided by the student unless an entry of the decision record is cited for it. Where the student asked a question that calls for a judgement, the AI's assessment is given and marked as such.

Every number was printed by a program of this folder and is recomputed by `check_report_numbers.py` (with a planted-error mode), except numbers quoted from the project's records, which carry the entry they stand in. Three documents of this folder were written by helper agents (Claude Sonnet 5.5 at maximum effort) and say so in their names; section 8 says what the AI checked in them.

## 0. Answers in short

1. **The Philippines.** The eleven files are in `Data downloads/PSA/`, copied with a hash check before and after; the originals are untouched in the folder of downloads. They hold yearly values at current prices for 2000 to 2025. 8 companies of the list are Philippine, and 1 of them has a share price on file. In one month of filings, 4 of 215 annual filings that split revenue by geography name the Philippines, with at most 10.04 percent of revenue. **The AI's assessment:** as a source of economy measures the Philippines is usable by the year now and by the quarter after fetches from official sources that the research found; as a source of companies it is one company. Keeping it costs almost nothing and adds almost nothing to an analysis across companies. Section 2.
2. **The catalogue** has a new section 16. The lists of areas of the data sets are on disk as files now, and the tiers were computed again for every economy: ten economies moved up, among them the euro area as a whole. Section 3.
3. **Processed so far.** 15,572 companies have profit by fiscal year from tagged facts (131,288 values). 2,013 companies are on the path of report text; agents answered 1,013 of its 1,823 requests. For the other company items no table of values exists yet, and share prices are on disk for 7 symbols. Section 4.
4. **Checked so far.** The profit values agree with a second SEC table in 56,685 of 56,732 company-years (entry 198). The values from report text have checks of form and of copying; how often a reader took the wrong line was never measured on these reports. **The AI's assessment:** a first analysis on the training side is worthwhile now for the profit values from tagged facts; further inspection of the report-text values would cost more than it can add to such an analysis, because only 153 of those 2,013 companies have a stock symbol. Section 4.3.
5. **What leaving out tiers loses.** Leaving out tiers D and E removes 36 of 5,940 companies and between 0 and 8 percent of the information on a slope between GDP growth and the profit outcome, depending on how extreme values are treated. Tier A alone keeps 39 to 69 percent. The United States alone keeps 9 to 16 percent, and none of it when each year has its own level. Section 5.
6. **Time and cost of the remaining agent reads.** 722 requests of companies in tiers A to E have no answer (810 with the companies without a home economy). At the measured rates they would take about 5.1 hours of running time, 1.5 five-hour limits and about 20 points of the weekly limit, or 229 U.S. dollars at list prices. About half of that is the main session that starts the agents; a program that starts them would save it. 49 of the 722 companies have a stock symbol. Section 6.

## 1. The orders

- Entry 378 (12:46 and 12:47): update the data catalogue, with permission for research on missing data; use the PSA files to assess the Philippines; copy them with hash checks and leave deletion to the student; how many companies are processed and how much is checked; how long and how costly the remaining work is, under the agent model assignment guide.
- Entry 379 (12:50): permission to analyse what is lost when companies are removed by tier, with models described by equations.
- Entry 380 (12:58 and 12:59): encouragement to hand rote work, or work that does not need the session's model, to helper agents on cheaper models or to scripts, where quality does not fall.

## 2. The Philippines

### 2.1 The files

- 11 files, 13 sheets, 236,630 bytes; each sheet says "As of June 2026", "Annual 2000 to 2025", and all but the sheet of derived indicators "At Current Prices" in million pesos. `PSA files taken in.tsv` has each file's hashes: the original, the copy before acceptance and the accepted file are equal for all 11. The download gate screened each copy (an Office file of the zipped kind, no macro part, no embedded object).
- A reader was added to `General tools/economy_files.py` (standard library only), with 10 new tests. Eleven accounting identities inside and between the files hold in all 26 years; this checks the reader and the files against each other.
- For the register's measures (the table is in `Data source catalogue.md`, section 16.2): the files serve household income (E04), household consumption in one total (E06), GDP and its split by sector (E05) and compensation of employees (E07), each by the year and at current prices. They hold no debt (E01, E02), no value by the quarter, no value at constant prices.
- Household gross disposable income (final consumption plus gross saving; the files print no such line) grew by 8.19 percent a year on average from 2011 to 2025 at current prices, and by 4.72 percent after the World Bank's consumer price inflation (standard deviation 4.54 points; lowest −9.87, highest 10.65).
- **How much is new.** That growth moves with the World Bank's growth of GNI per person (on disk before) with a correlation of 0.959 over 2010 to 2025, and with the World Bank's real household consumption with 0.894. By the year, the files add little that the World Bank's series did not carry; what they add is the household sector's own account and the split of GDP by sector.

### 2.2 Other sources for the Philippines

From the research of a helper agent (source S078, part 1; the PSA's pages refused the agent as they had refused the AI): quarterly GDP and household consumption at constant prices (PSA; also in the IMF's data at DBnomics); consumer prices and the policy rate by the month (PSA, Bangko Sentral ng Pilipinas, BIS); the national government's outstanding debt by the month (Bureau of the Treasury, a PDF); bank loans by the month (Bangko Sentral). No quarterly household income was found; the family income survey comes every three years. The catalogue's section 16.2 has the table with the agent's own marks of how it knows each point.

Under the tier rule of the morning the Philippines stays in tier D, because the rule asks for the BIS series of private debt and the BIS has none. With the national series named above it would have what tier B has.

### 2.3 Companies based in the Philippines

`philippines - companies of the list.tsv`: 8 companies. 7 have a Philippine address and report in U.S. dollars; they are small, have no stock symbol, and 4 of them have profit for 5 or more fiscal years. 1 reports in pesos (PLDT Inc.): profit for 10 fiscal years, 2 symbols, a price span of 192 months, all six other items tagged. It is the only Philippine company that could enter an analysis with share prices.

Companies listed only in the Philippines do not file with the SEC and are not in the list.

### 2.4 Companies that earn revenue in the Philippines

Revenue by geography was dropped as a measure (entry 107), and tagged facts on disk carry no split by region. The one source on disk is the SEC's notes data of April 2026, fetched again for this question (178 MB, the same SHA-256 as the first download).

- 725 annual filings; 651 with revenue under one of six tags; 215 with revenue split by geography alone.
- 4 of the 215 name the Philippines as a region of revenue. 8 annual filings have any fact that names the Philippines on a geography axis.
- Philippine share of revenue where the filing gives both numbers: MoneyHero Ltd 10.04 percent, Gravity Co., Ltd. 9.40, FinVolution Group 8.79, One & One Green Technologies 0.01. None reaches 50 percent; 1 reaches 10 percent.
- **Limits.** One month, in which most annual filings are those of foreign filers for 2025; a filing that names the Philippines under "Asia" or "Other" is not counted; a lower bound.

### 2.5 The AI's assessment (asked for)

- **As an economy with known measures:** yes by the year (the PSA files, the World Bank's series), and by the quarter for output, consumption, prices, the policy rate and debt once the national series are fetched. Household income stays yearly.
- **As a place of companies:** 1 company with prices. One company cannot carry an analysis of an economy; in a pooled analysis it is one of 5,940.
- **As a place of revenue:** in the sample of one month no company depends on the Philippines for most of its revenue, and 1 of 215 has a tenth of it there.
- So the choice hardly matters for cost or for information. The AI would not spend agent reads or price quota on Philippine companies beyond PLDT, and would keep the economy series, which cost a few small fetches. The decision is the student's.

## 3. Research: what was filled in

The catalogue's section 16 has the detail. In short:

- **A gap of the morning closed.** The lists of areas were read in the browser in the morning and noted for 36 areas only; economies outside them sat in tier D as a lower bound. `economy_sources.py` fetched the lists through the download gate (25 files; one selection timed out twice) and computes the presence of every area. All 18 counts copied by hand in the morning equal the counts from the files.
- **Tiers with every area read:** A 22 economies with a company (16,424 companies), B 16 (829), C 3 (952), D 26 (85), E 9 (61), no home economy 2,966. Ten economies moved up: Czechia, Finland, Hungary, Norway, Portugal and the euro area as a whole to A; New Zealand, Thailand and Türkiye to B; the Russian Federation to C.
- **Household income by the quarter outside the OECD's household dashboard and Eurostat's sets** (helper agents, S078): found for China (a sum from January, per person), Singapore, South Korea, Mexico, Colombia, South Africa and, by the month, Brazil; a survey of another kind in Hong Kong and Argentina; yearly only in Taiwan, Malaysia, India, the Philippines, Switzerland and Luxembourg; not found for Israel; unclear for Indonesia.
- **The OECD's quarterly accounts by sector** hold the item for South Korea, Mexico and Colombia (read by the AI itself at DBnomics). Under the tier rule the three would move from tier B to tier A. The tables of this report were computed before that and do not include it; it concerns 70 companies.
- **The IMF's data after International Financial Statistics** (a helper agent read the IMF's public interface): quarterly accounts for China with real GDP and without household consumption, and for Malaysia with both from 2015 Q1.
- **Malaysia's quarterly real GDP** exists at the official open-data interface from 2015 Q1 to 2026 Q3 (read by the AI itself); it does not reach back to 2010.
- **Still missing** after this research: the list in section 16.3 of the catalogue. No series of values was fetched; fetching is a step for the student to order.

## 4. What is processed, and what is checked

### 4.1 Companies by path (`progress - companies by data path and tier.tsv`)

| Path | Companies | In tiers A to E | No home economy |
|---|---|---|---|
| Profit by fiscal year from tagged facts | 15,572 | 15,304 | 268 |
| Tagged facts without a profit by fiscal year | 1,568 | 1,379 | 189 |
| Report text (one annual report per company) | 2,013 | 1,658 | 355 |
| Statement files only | 140 | 10 | 130 |
| None of these | 2,024 | 0 | 2,024 |
| All | 21,317 | 18,351 | 2,966 |

### 4.2 What exists as values

| Product | What is on disk | What is not |
|---|---|---|
| Profit by company and fiscal year | 131,288 values for 15,572 companies; 120,011 of them for fiscal years 2010 to 2025 | |
| The other company items from tagged facts (assets, equity, cash from operations, shares, capital expenditure, revenue) | which company has which item | **no table of values by fiscal year**; no program yet |
| Values from report text accepted by programs | 6,970 values, and 69 settled by an identity | joined into no table |
| Agent answers on report text | 1,013 of 1,823 requests; 5,475 answer lines: 4,086 found, 1,265 not disclosed, 124 unclear | 810 requests; no merge into a table |
| The pattern reader's picks | 16,361 picks for 2,011 companies | whether they are used is not ruled |
| Share prices | 7 symbols | every other symbol |
| Economy measures | raw downloads; the PSA files; no table | every table of measures |
| The master split | which company is on which side | no table of values copied to a side |

Of the 6,010 companies with profit by fiscal year, 5 or more fiscal years with a listed price and an operating business, 5,940 have a home economy: 5,447 in tier A, 243 in B, 214 in C, 17 in D, 19 in E.

### 4.3 What was checked for correctness

A helper agent listed every check on record (`correctness checks on record (by a helper agent, Sonnet 5.5).md`: 55 checks, 16 products, 37 open points, each with file, entry and line). The AI checked ten of its quoted results against the decision record; all ten stand in the entries named. The main ones:

| Product | Check | Result | Entry |
|---|---|---|---|
| Profit from tagged facts | against the SEC's statement data sets, every company-year that both hold by the first method | equal in 56,685 of 56,732; 47 differ | 198 |
| | against the raw facts file | 6 of 6 rows equal | 228 |
| Statement-file extraction | against tagged values, 40 companies by keyed hash | 330 values equal, 0 different | 247 |
| Pattern reader's picks | read by the AI, 15 companies by keyed hash | 10 of 120 picks judged wrong | 258 |
| Values accepted by two program readers | on fresh training-side reports, against a reference read | 130 of 131, and 116 of 117, the same | 293, 301 |
| Agent answers | form, every file | no fault left | 318 and later |
| | the number stands in the row cited, 381 files | 1,412 of 1,419 | 349 |
| Agent reads as a method | against a second agent read on fresh reports | 147 of 193 the same and 41 both none; 152 of 207 the same and 48 both none | 293, 301 |
| | against tagged values, 12 reports | no number differs from every tagged value | 348 |

Not checked, in the records' own words: "Not measured at all: how often a reader picks the wrong line in one of the project's own reports". The profit methods other than the first were compared with nothing. The ticker key's ties by name were checked by no second fact. The reference reads were read once.

**The AI's assessment (asked for).**

- **Profit from tagged facts is checked far enough for a first analysis.** 43 percent of its values were compared with a second table and 0.08 percent of those differed. What remains open is of another kind: which tag is the profit the student defined, first-filed against restated values, fiscal years outside the window. A first analysis on the training side shows such things as outliers more cheaply than reading filings does.
- **The other items need a program, not inspection.** Their values are in the facts file on disk. A program that tabulates them can be checked the way entry 247 checked 40 companies.
- **The report-text values are not worth more inspection for this purpose.** They are one report per company, mostly for 2009 to 2011, and 153 of the 2,013 companies have a stock symbol. They cannot enter an analysis over time, and few can enter one with prices.
- **What blocks a sanity check with share prices is prices,** not correctness: 7 symbols are on disk, and the free plan gives 500 symbols a month.
- So the AI's answer to "is it worthwhile now": yes for profit against economy measures on the training side, with the test side kept for the methods that come out of it; no further inspection first. For anything with prices, the price fetch comes first.

## 5. What is lost when tiers are left out

Asked for by entry 379. Programs: `ablation_by_tier.py`. Everything that uses an outcome uses the training side only.

### 5.1 Features (`ablation - features kept by each set.tsv`)

The set is the 5,940 companies with profit by fiscal year, 5 or more fiscal years with a listed price, an operating business and a home economy.

| Set | Companies | Home economies | Outside the U.S. | Reporting currencies | Not reporting in dollars, percent | Industry divisions with 30 or more | Spread of log10 size |
|---|---|---|---|---|---|---|---|
| Tiers A to E | 5,940 | 49 | 959 | 26 | 6.58 | 10 | 1.096 |
| Tiers A to D | 5,921 | 45 | 940 | 25 | 6.52 | 10 | 1.096 |
| Tiers A to C | 5,904 | 37 | 923 | 23 | 6.45 | 10 | 1.096 |
| Tiers A and B | 5,690 | 34 | 709 | 21 | 4.71 | 9 | 1.098 |
| Tier A | 5,447 | 20 | 466 | 9 | 3.47 | 9 | 1.092 |
| United States only | 4,981 | 1 | 0 | 1 | 0.00 | 9 | 1.062 |

Industry, size and the share of companies with all six other items tagged hardly change with the tier: these features are carried by the United States. What the tiers change is the number of economies, of currencies and of companies under international accounting rules (form 20-F or 40-F: 13.27 percent in tiers A to E, 0.60 percent in the United States alone).

### 5.2 Spread of GDP growth over company-years (`ablation - spread of economy measures by set.tsv`)

| Set | Spread over all company-years | Between economies within a year | Share of the variance that lies between economies, percent |
|---|---|---|---|
| Tiers A to E | 2.054 | 1.269 | 38.2 |
| Tiers A to C | 2.011 | 1.206 | 36.0 |
| Tiers A and B | 1.872 | 0.919 | 24.1 |
| Tier A | 1.804 | 0.801 | 19.7 |
| United States only | 1.559 | 0.000 | 0.0 |

The table has ten more measures.

### 5.3 Information on a slope, with equations

**The model.** A cell is one home economy e in one year t. n is the number of fiscal-year pairs of training-side companies in the cell, p the percent of them with a higher profit than the year before, x an economy measure.

- p[e,t] = a[e] + b · x[e,t] + u[e,t] + s[e,t]
- a[e] is the economy's own level. u is what moves all companies of a cell together and is not x; its variance is T2. s is the sampling noise of a share; its variance is V1 / n, with V1 = P · (100 − P) and P the pooled percent.
- Weight of a cell: w = 1 / (T2 + V1 / n).
- Information on b: I = sum over cells of w · (x − weighted mean of x in the cell's economy)². The standard error of b is 1 / √I.
- With a level for each year as well, I is 1 over the b-entry of the inverse of X'WX.
- **Derivative with respect to the size of a cell:** dI/dn = (x − mean)² · V1 / (T2 · n + V1)². It falls with the square of n. A cell reaches half of its largest possible weight, 1 / T2, at n = V1 / T2.

**Estimates from the training side** (725 cells, 81,453 pairs, P = 51.31, V1 = 2,498.3; x = GDP growth): T2 = 8.43, so companies of one economy and year move together with a standard deviation of 2.90 points beyond what GDP growth explains. Half weight is reached at 296 pairs. For the United States alone the model gives a standard error of 0.497 for the slope; the morning's plain regression gave 0.490.

**What one more company adds** (`ablation - what one more company adds to a cell.tsv`):

| Pairs in the cell | Weight, percent of the largest possible | Gain in information from one more pair |
|---|---|---|
| 5 | 1.66 | 0.0010083 |
| 20 | 6.32 | 0.0009150 |
| 100 | 25.22 | 0.0005830 |
| 1,000 | 77.13 | 0.0000545 |
| 4,500 | 93.82 | 0.0000040 |

A further pair in a cell of 5 adds about 250 times what it adds in a cell of 4,500, which is the size of a United States cell. For an economy-level relation the United States is nearly used up: with at most 1,000 pairs a year it would keep 82.4 percent of its information (standard error 0.547 against 0.497), with 500 pairs 67.1 percent (0.607).

**Shares of the information by set** (`ablation - information on the slope of GDP growth, with extreme values and small cells taken out.tsv`). Left number: each economy has its own level. Right number: each year has its own level too.

| Set | Every cell | GDP growth held within its 5th and 95th percentile | Cells with 5 or more pairs | Cells with 20 or more pairs |
|---|---|---|---|---|
| Tiers A to E | 100; 100 | 100; 100 | 100; 100 | 100; 100 |
| Tiers A to D | 99.6; 99.0 | 99.4; 98.3 | 99.7; 99.2 | 100; 100 |
| Tiers A to C | 82.9; 71.3 | 95.5; 92.0 | 99.7; 99.2 | 100; 100 |
| Tiers A and B | 75.6; 59.6 | 84.5; 71.3 | 90.8; 82.5 | 90.7; 83.2 |
| Tier A | 54.1; 43.1 | 55.3; 39.4 | 65.6; 60.2 | 69.0; 63.9 |
| United States only | 8.8; 0 | 15.9; 0 | 10.8; 0 | 14.2; 0 |

**Why the first column cannot be taken alone.** In it, tiers D and E carry 17 percent of the information with 0.5 percent of the pairs. That comes from a few cells with extreme values: Macao in 2020 (GDP growth −54.40 percent, 2 pairs) and in 2023 (+75.31 percent, 1 pair) give 5.38 and 4.72 percent of all information. The 15 cells that give most hold 53.0 percent of it, and most of them are the years 2020 and 2021; Ireland's 24.62 percent of 2015 is among them. A straight line through such values is an assumption that the data cannot test. With extreme values held in, or with small cells left out, tiers D and E carry between 0 and 4.5 percent (between 0 and 8.0 percent when each year has its own level).

**Score view** (the course's score, log10 likelihood). Under the same model the expected gain in the score of one yearly United States cell from knowing GDP growth is ½ · log10(1 + b² · var(x) / (T2 + V1/n)) = 0.1199. Its derivative with respect to the variance of the measure is b² / (2 · ln 10 · (T2 + V1/n + b² · var(x))) = 0.03538 per squared point: more spread in a measure raises the score that the measure can earn, as long as the slope holds.

### 5.4 What this says for the decision, and what it does not

- Leaving out tiers D and E is nearly free: 36 companies, and little information unless one trusts a line through Macao's two years.
- Leaving out tier C as well (China, Malaysia, the Russian Federation) costs 214 companies and 7.3 to 11.0 points of the information (11.7 to 20.7 when each year has its own level). Leaving out tier B as well costs 243 companies and a further 21.5 to 29.2 points (16.5 to 31.9).
- The United States alone loses the comparison between economies altogether.
- Against the first slope of the morning, the same caution holds: within the other economies the slope of GDP growth was 0.179 with a standard error of 0.200. More information on a slope is of use only if there is a slope, and the link of a company to an economy is an address or a currency.
- The model is about an economy-level relation. For relations between a company's own figures and its price, every company counts as one, and there the tiers matter in proportion to their companies.
- No price outcome could be used: prices are on disk for 7 symbols.

## 6. Time and cost of the remaining work

The AI reads "the analysis on all remaining unprocessed companies" as the processing that the earlier companies received, up to values that can be put on a side of the master split. A model is not designed and is not estimated here.

### 6.1 What was measured

From the helper agents' own transcripts (`agent_usage.py`, 1,293 agents, the three of this job among them) and from the app's usage readings in the session transcripts (`usage_readings.py`, 122 readings):

| | Agent read with search hits, Sonnet at effort high | Whole-report read, Sonnet, no effort given |
|---|---|---|
| Agents measured | 774 | 108 |
| Tokens of all kinds, mean | 387,462 (89.2 percent read from the cache) | |
| Cost at list prices, U.S. dollars: mean; median; ninth decile | 0.1592; 0.1530; 0.1930 | 0.5994; 0.4850; 1.1158 |
| Seconds from the agent's first to its last line: mean; median | 20.1; 18 | 37.8; 34 |

Per agent read in the run, the main session included (11 stretches between two usage readings, 212 reads, Sonnet as main session): 0.426 minutes, 0.2075 points of the 5-hour limit, 0.0283 points of the weekly limit for all models. The main session read 1,448,242 tokens from its cache per agent it started, which is 0.1574 U.S. dollars at list prices and 49.7 percent of the cost of a read.

- **A fact the records did not have.** The transcripts write an effort level beside each answer of a helper agent. For every agent that was started without an effort setting (the reference reads, the method tests, lines 1 to 238 of the fixed order) it is "medium". The records said the level was not on record.
- **Prices** are those of the API reference bundled with Claude Code (cached 2026-11-03), not read at the price page today: Sonnet 5.5 at 2 and 10 U.S. dollars per million tokens of input and output, 0.10 for cache reads, cache writes at 1.25 times the input price. Under the student's plan no such bill exists; the points of the limits are the cost that binds.
- The weekly percentages fell from 74 to 28 between two readings on 2026-11-26 (14:29 and 15:04) while the reset time stayed the same. The plan's limits changed then; the AI does not know why. The rates above are all from after that change.

### 6.2 The remaining agent reads (`estimate - remaining agent reads by tier.tsv`)

| Tier | Requests without an answer | Of them with a stock symbol | U.S. dollars at list prices, agents; with the main session | Running hours | Five-hour limits | Weekly points |
|---|---|---|---|---|---|---|
| A | 638 | 46 | 101.57; 202.01 | 4.53 | 1.32 | 18.1 |
| B | 33 | 2 | 5.25; 10.45 | 0.23 | 0.07 | 0.9 |
| C | 44 | 1 | 7.00; 13.93 | 0.31 | 0.09 | 1.2 |
| D | 7 | 0 | 1.11; 2.22 | 0.05 | 0.01 | 0.2 |
| E | 0 | 0 | 0; 0 | 0 | 0 | 0 |
| A to E | 722 | 49 | 114.94; 228.61 | 5.13 | 1.50 | 20.4 |
| No home economy | 88 | 9 | 14.01; 27.86 | 0.63 | 0.18 | 2.5 |
| All | 810 | 58 | 128.95; 256.48 | 5.76 | 1.68 | 22.9 |

- **Calendar time.** 1.5 five-hour limits means at least two windows. One window holds about 482 reads (3.4 hours of running); the other 240 need the next window. So the reads of tiers A to E cannot finish in less than about 6.7 hours of clock time, and only if nothing else draws on the plan.
- **If a program starts the agents** (the run's loop of starting an agent, checking the form of its answer and moving a faulty file aside is rote): the agents' own cost stays, the main session's falls away. Computed, not measured: 114.94 U.S. dollars, 0.75 five-hour limits and 10.3 weekly points for tiers A to E.
- **Under the guide** (section 2.2, row A) these reads are Sonnet 5.5 at effort high or above, which is what the run used from line 239 on. The guide names xhigh for whole-document reads; a whole-report read cost 3.8 times a read with search hits at the levels measured.
- **Uncertainty.** Between the 11 stretches the points of the 5-hour limit per read ran from 0.1538 to 0.2750, so the totals can be off by a third either way. The weekly rate rests on 6 points in all.

### 6.3 The other stages

| Stage | For which companies | Agent cost | Time |
|---|---|---|---|
| Values of the other company items by fiscal year | 15,304 companies in tiers A to E with profit by fiscal year | none; a program over the facts file on disk | minutes of computer time (875 companies were read in 5.3 seconds today); the program and its checks have to be written first |
| Fetch of the economy series | tiers A to C: 41 economies | none | minutes; a few dozen small files through the gate |
| Share prices by the month | the 5,940 companies have 7,729 symbols | none | 15.5 months at 500 symbols a month in the free plan. The 923 companies outside the United States in tiers A to C have 1,323 symbols (2.6 months); with 500 companies of the United States at their average of 1.28 symbols, about 1,961 symbols (3.9 months) |
| The correctness check that was designed in the morning | a sample | per second read as in 6.1 | not sized; the choices are open (the earlier report, section 5.3) |
| Companies with tagged facts and no profit by fiscal year | 1,379 in tiers A to E | not known | what they need is not decided: they have profit for other periods only, or none |

The AI's own work on programs is not estimated by rule. As a measure: the scope analysis of the morning (programs, tables, a report with 101 checks) used 21 points of a 5-hour limit, 3 weekly points for all models and 7 for Fable.

### 6.4 The AI's assessment (asked for by the question's form)

The remaining agent reads are the dearest step and the one with the least use for the goals: 49 of their 722 companies have a stock symbol, and each company has one report, mostly for 2009 to 2011. The steps that open the most data cost no agent: the program for the other items, the economy fetch, and a price list small enough for the quota. The order of these steps is the student's decision.

## 7. Helper agents and programs (entry 380)

| Job | Kind (guide, section 2.2) | Who | Size |
|---|---|---|---|
| Every check of correctness on record, with places | B, knowledge work over many documents | helper agent, Sonnet 5.5 at maximum effort | 588,823 tokens, 131 tool uses, 24 minutes |
| Official sources in Asia and the Pacific | C, research on the web | helper agent, Sonnet 5.5 at maximum effort | 424,909 tokens, 202 tool uses, 29 minutes |
| Official sources in other regions; three international sources | C | helper agent, Sonnet 5.5 at maximum effort | 500,713 tokens, 247 tool uses, 39 minutes |
| Fetching the lists of areas; counting; token and usage figures from transcripts | H, rote work | programs of this folder | |
| The tier analysis, the reader of the PSA files, the estimates, this report, the records | E, F and G | the AI's main session | |

## 8. What the AI checked in the helper agents' documents

- **Correctness checks on record:** ten quoted results were looked up in the decision record at the lines named; all ten stand there. The rest of its 55 rows was not checked row by row. It reported two departures from its task: it searched with shell commands because it had no search tool, and it corrected cells of its one file after writing it. It ran no program and changed no other file.
- **Asia and the Pacific:** one point was read by the AI at the source (Malaysia's quarterly real GDP: first rows 2015-01-01, last 2026-07-01). The agent states that a quote marked "read on the page" is the text its fetch tool returned, not compared with the raw page. Its fetch tool stored 6 PDFs in a folder of its own outside the project; nothing was saved in the project.
- **Other regions and international sources:** one point was read by the AI at the source (the OECD's quarterly accounts by sector at DBnomics: the item is there by the quarter for 29 area codes, among them South Korea, Mexico and Colombia). The agent read the public interfaces of Eurostat, the IMF and the OECD itself and gives first and last periods from their answers; the AI did not read those again. Its fetch tool stored 2 PDFs and 4 small answers of the OECD's interface in a folder of its own outside the project.
- **Cost of the three agents** at list prices, from their transcripts: 7.53, 5.42 and 7.06 U.S. dollars, 20.01 together. The transcripts write the effort "max" beside each of their answers. The token counts in section 7 are the tool's own; with every read from the cache counted, the three used 29.9, 27.7 and 25.7 million tokens.

## 9. Corrections to earlier statements

1. **Size groups of companies that report in another currency (the morning's scope tables).** The size table of the project holds total assets in U.S. dollars only, and 0 where a company has none in dollars. The morning's company table put such companies into the group "below 10 million". Of the 5,940 companies of section 5.1, 228 were affected; after conversion with the BIS yearly exchange rates, 114 of them are in the group "10 billion or more", 54 in "1 to 10 billion", 41 in "100 million to 1 billion", 12 in "10 to 100 million", 5 below 10 million and 2 unknown. `sizes in U.S. dollars of companies that report in another currency.tsv` has the converted values (865 of 875 companies). The morning's table is left as written; its column largest_total_assets must not be used for companies that do not report in dollars.
2. **Tier D was a lower bound** for economies outside the 36 areas read in the morning, as the morning's report said. With every area read, ten economies moved up (section 3). The morning's counts by tier are superseded by section 3; its option table changes by at most 21 companies in a row (5,904 instead of 5,883 for tiers A to C).
3. **The effort level of early helper agents** is on record in the transcripts after all: "medium" (section 6.1).

## 10. Limits

- A home economy is an address or a reporting currency, not the place where income is earned.
- Every outcome in section 5 is one binary outcome of profit by the year. No price, no quarter, no other company item.
- The information figures are what a model implies, not measured errors of an estimate. They depend on T2, on the straight line and on the weight given to extreme values.
- The lists of areas say that a series exists, not from when. The IMF's copy at DBnomics ends in August 2025.
- The research of the helper agents is theirs; the catalogue marks it A. No national series was fetched.
- The cost figures come from one run of 774 reads on one kind of report and from 11 stretches between usage readings.

## 11. How to repeat

From this folder, with the Python of the project's environment started as `python -I -B`:

- `check_report_numbers.py` recomputes the numbers of this report; `--plant-error "<name of a check>"` shows that a check can fail.
- `take_in_student_files.py` (dry run without `--take-in`), `philippines.py accounts | companies | revenue`, `economy_sources.py fetch | presence`, `progress_and_cost.py progress | estimate`, `ablation_by_tier.py sizes | features | spread | information | leverage`, `agent_usage.py <session folders>`, `usage_readings.py <transcripts>`. Each refuses to replace its own tables unless `--overwrite` is given.
- The tiers: `scope_of_collection.py economies --out-folder <this folder> --readings "<this folder>/sources read by program (all areas).tsv"` (the program of the morning's folder, with one new option).

## 12. Added at the student's question of 14:06: what "no stock symbol" means (decision record, entry 383)

The question: "If a company has no stock symbol, does that mean it there was no record of it offering publicly traded stock?" **No.** In this report and in the project's tables, "has a stock symbol" means only that the project's key `Processed data/Ticker to company key/key.tsv` has a row for the company. Program: `symbols_and_public_trading.py`.

**What the key holds** (`Data source catalogue.md`, section 13.2): 10,400 current tickers from the SEC's own list, 2,574 of them marked as traded over the counter; and 3,981 ended stocks from one vendor's list of 7,550 stocks delisted since 2010, tied to a company only where the name matched exactly one company. 3,569 ended stocks of that list were not tied. The vendor's list on disk names six exchanges (NASDAQ, NYSE, NYSE ARCA, BATS, NYSE MKT, AMEX) and no over-the-counter market, so a stock that was only ever quoted over the counter and has ended is not in it.

**Two other records of traded stock, for the 11,684 companies without a symbol in the key:**

| Record | Companies without a symbol that could be looked up | With the record |
|---|---|---|
| Tagged cover-page fact "public float" above zero in an annual report (the market value of the shares held by outsiders) | 7,684 have a file of tagged facts | 4,939 |
| Words for a trading symbol together with the name of a market, in the annual report read as text | 1,860 companies of the report-text path | 1,047 |

- Of the 4,939, the largest public float stated is 100 million or more (in the unit stated, U.S. dollars for 4,923) for 1,681 companies, 10 to 100 million for 1,736, 1 to 10 million for 1,027 and below 1 million for 495. 4,794 of them have profit by fiscal year, and 1,641 of those state a public float above zero in 5 or more years. 612 filed their last report in 2012 or earlier, 2,523 between 2013 and 2019, and 1,804 in 2020 or later.
- Of the 1,860 report texts, 1,062 use words for a trading symbol, 1,586 name a market, 525 say that there is no public market, 361 say so and use no words for a symbol, and 218 have none of these words. This is a search for words: it does not prove trading, and the words can stand in another context.
- For comparison, where the key has a symbol: 4,780 of 6,572 companies with a current ticker and 2,624 of 3,061 with an ended stock state a public float above zero.

**What no symbol can truly mean.** A company files with the SEC because it registered securities or has many holders. The securities need not be stock and need not trade: issuers of bonds only, issuers of asset-backed securities (1,800 in the list), trusts, partnerships, subsidiaries that file with their parent, and companies whose registered shares were never quoted.

**What follows for the numbers above.** A count such as "49 of the 722 companies have a stock symbol" says for how many companies a price can be asked for today with the symbols the project has. It does not say how many had traded stock. The companies with profit by fiscal year that could have prices are up to 8,967 with a symbol and 4,794 more with a public float, if their symbols and a price source for them are found. Neither is found yet:

- **Symbols:** not searched. Leads on disk or free: the companies' own words in the report texts; the cover-page fact for the trading symbol in filings since 2019; the SEC's file of each company's filings, which names its tickers.
- **Prices:** the one price vendor whose ticker list is on disk has 20,268 tickers marked "PINK" and others traded over the counter, but only 104 over-the-counter tickers whose last date is 2015 or earlier. For small companies that stopped reporting in 2010 to 2012, a symbol alone will probably not yield a price series there.

## 13. Added at the student's order of 15:03: telling a model that an economy measure is missing (decision record, entry 387)

The order: "Explore ways to impute missing economic data or to fill them in such that a model can be "informed" numerically that the economic data is missing or unavailable instead of treating it as an arbitrary numeric value like zero." Program: `missing_data_and_pick.py missing`. It is an exploration; nothing is decided.

**The ways, for a line y = a + b · x + noise in which x is sometimes missing:**

| Way | What the model is given | What goes wrong or right |
|---|---|---|
| Zero | x = 0 | the model is told a value that is false; the prediction is shifted by b times the mean of x |
| Mean | x = the mean of the known values | right on average only if values are missing by chance; the prediction is too sure, because an unknown x is treated as known |
| Flag | the mean, and a second number that is 1 where x is missing and 0 elsewhere, with its own coefficient | the model can learn that cells with a missing measure differ; still too sure |
| Flag and spread | as flag, and a wider prediction: variance = noise variance + b² · variance of x | this is what the line gives when x is unknown and averaged over; the prediction says how unsure it is |
| A coarser value | the yearly value for a missing quarter, with a flag that says so | uses what is known; the flag keeps the model from reading it as a quarterly value |
| A value from other measures | x predicted from measures that are known for the same economy and date, with its own spread | helps where measures move together; needs its own check, and the predicted value must never be stored as if it were data |
| No filling | a method that takes "missing" as a value of its own, such as a tree that sends missing values down their own branch | no made-up number at all; not every method can do it |

**What the numbers show.** Part 1 is SIMULATED: 20,000 made-up cells from the line fitted to the United States on the training side (slope 1.573, noise 2.958 points), with x hidden in about 30 percent of them.

| x hidden | Way | Mean error, points | Inside the 90 percent interval, percent | Score (mean log10 density) |
|---|---|---|---|---|
| by chance | zero | −3.585 | 61.7 | −1.5498 |
| | mean | 0.127 | 79.5 | −1.2329 |
| | flag | 0.208 | 79.5 | −1.2336 |
| | flag and spread | 0.208 | 90.5 | −1.1997 |
| more often where it is low | zero | −2.440 | 71.8 | −1.3926 |
| | mean | 1.733 | 73.8 | −1.3197 |
| | flag | −0.256 | 78.8 | −1.2471 |
| | flag and spread | −0.256 | 88.9 | −1.2084 |

- Zero is the worst way in both cases. The mean alone is wrong by 1.733 points when the measure is missing more often in weak years, and the flag takes that error away. Only the wider prediction is calibrated (about 90 percent inside a 90 percent interval) and it has the best score.
- The spread can also be learned from the cells with a hidden measure themselves, without the formula; in the second case that gave 90.6 percent and a score of −1.2076.
- **On the real training cells** (133 cells of covered economies with 20 or more pairs, x hidden in a keyed 30 percent, 20 of them predicted) all ways score alike (−1.4986 to −1.5115). The slope of GDP growth across economies is weak there, so a missing value costs little. With 20 cells the ways cannot be told apart.

**The AI's reading.** For a model scored by likelihood, a missing measure is best given as a flag together with a wider prediction, never as zero. A measure that is known by the year and missing by the quarter is given as the yearly value with a flag. Whether missing values are filled from other measures is a choice for when a model is designed.

## 14. Added at the student's question of 15:03: picking what to pass through the pipeline (entry 387)

The question: "is there a way to intelligently pick which companies and jurisdictions to read and pass through the pipeline to reduce pipeline cost without losing significant information". Program: `missing_data_and_pick.py pick`. Covered set (tiers A, B, C), training side for everything that uses an outcome.

**Yes. The principle:** pass a company through when the information it adds is large for its cost. Section 5.3 gives the information one more company adds to its economy and year: it falls with the square of the number of companies already there. So the pick is uneven on purpose.

**1. For relations between an economy's measures and companies: keep every company of the small economies, and cut the United States.** With GDP growth held within its 5th and 95th percentile:

| United States, pairs of fiscal years a year at most | Share of its pairs kept, percent | Information kept, percent (economy levels free; with year levels free too) |
|---|---|---|
| 100 | 2.2 | 86.8; 95.2 |
| 250 | 5.5 | 90.8; 96.9 |
| 500 | 10.9 | 94.1; 98.1 |
| 1,000 | 21.8 | 96.8; 99.0 |
| 2,000 | 43.6 | 98.8; 99.6 |

A tenth of the United States keeps 94 to 98 percent of that information.

**2. For relations between a company's own figures and its price, every company counts the same,** and the standard error grows with the square root of the cut. Of the 5,904 covered companies with profit, 5 or more fiscal years with a listed price and an operating business: all 923 outside the United States and 500 of the United States (1,423) give a standard error 2.04 times that of the whole set; with 1,000 of the United States 1.75 times; with 2,000, 1.42 times. A draw within strata of industry and size, on each side of the master split, loses less than a draw by chance where the strata differ; by how much is not computed.

**3. For agent reads: the pick is to read few or none.** The 715 open requests in coverage are of companies with one annual report each, and 49 of them have a symbol in the key. None of them is in the set of point 2. If reads are resumed, companies with a symbol first is the pick that can reach a price.

**4. For prices, which are the scarce quota:** the set of point 2 with 500 companies of the United States needs about 1,961 symbols, 3.9 months at 500 a month, against 15.5 months for all.

**What this does not know.** The information figures are for one profit outcome by the year and a straight line (section 5.3 and its limits). No relation with a price was tested, because prices are on disk for 7 symbols. The size of the cut and the strata are the student's choices; nothing was drawn.
