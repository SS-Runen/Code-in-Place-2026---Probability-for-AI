# Scope of data collection: economies, measures, companies and code

Written by the AI (Claude Fable 5.2) on 2026-11-27 at the student's order of 09:40 and three messages that followed (decision record, entries 368 to 371). It is the AI's analysis, not the student's text and not a result of the project. Nothing in it was decided by the student. Where it gives the AI's own assessment, the heading says so; the student asked for that assessment ("You may object to my method ...").

**How to read it.**

- Every number was printed by a program of this folder and is computed again by `check_report_numbers.py` (101 checks, with a planted-error mode). Numbers on what public sources hold were read in the browser on 2026-11-27 and copied by the AI; they can be read again at the addresses of source S075 and cannot be computed from a file.
- **Nothing was downloaded, no key was used, no company was removed.** Nothing was deleted while the analysis was made; three script files were deleted afterwards at the student's yes (section 9). The analyses that relate a measure to an outcome use the training side of the master split only (rule of entry 144).
- A *home economy* is the AI's stand-in for "the jurisdiction whose economy affects the company": the country of the currency in which the company reports its profit if that is not the U.S. dollar, else the country of its address. An address or a currency does not say where a company earns its income. The ruling in force (measure E08) is "country of listing or reporting".

## 0. Answers in short

1. **Economies with the most complete economy data** (section 2.2). Sixteen have debt, household income, output, spending and prices by the quarter or finer, and editions by publication date for output and prices: the United States, Canada, the United Kingdom, Japan, Australia, Ireland, Germany, Greece, the Netherlands, France, Chile, Spain, Sweden, Belgium, Italy and Denmark (tier A). Thirteen lack a household income series by the quarter and have the rest (tier B, among them Hong Kong, Israel and Singapore). China and Malaysia have debt and prices only (tier C). Taiwan has almost nothing. 2,966 companies have no home economy at all.
2. **Companies with the most complete data** (section 3). 6,010 companies have profit by fiscal year from tagged facts, 5 or more fiscal years in which a share price was also listed, and an operating business. 4,981 of them are in the United States.
3. **Narrowing by economy alone saves little** (section 4). Leaving out every economy below tier C removes 127 of the 6,010 companies. The costs lie elsewhere: in the reads of report text, where 58 of the 810 reports still unread belong to a company with a stock symbol, and in prices, where the 6,010 companies have 7,867 symbols against a free limit of 500 symbols a month.
4. **Narrowing to the best economies removes the spread that other economies bring.** With tier A only, the spread of GDP growth between the companies' economies at one date falls from 1.22 to 0.70 points; with the United States only it is 0.
5. **The AI's assessment** (section 5, asked for): narrow first by whether a company can have a price in the window, then by whether it is an operating business, then by a capped list in which every company of another economy stays and the number of U.S. companies is limited. The economy tier is then a filter of last resort that costs few companies.
6. **The economy measures** (section 2). All eight of the register are listed with their sources. A short analysis on the training side finds that, for the United States, the share of companies whose profit rose moves with GDP growth, consumption growth and unemployment, and not visibly with the two debt measures. Across the other economies nothing is visible with the data on disk.
7. **Code** (sections 8 and 9). A map of the pipeline names the three stages that have no program. One shared reader of the economy files was added with tests. Three script files are proposed for deletion and wait for the student's yes.

## 1. The order, as the AI read it

| Asked | Where answered |
|---|---|
| Enumerate the economy measures that the helper files call essential or potentially useful; evaluate their usefulness with knowledge, research and a short analysis by code | section 2 |
| Which jurisdictions have the economy data; which businesses depend on jurisdictions without it | sections 2.2, 3 and 4 |
| Which businesses and jurisdictions have the most complete data | sections 3 and 4 |
| The most fitting way to narrow the targets without losing diversity; objection allowed | section 5 |
| The Gemini report's sources (entry 369) | section 7 and `Data source catalogue.md`, section 15.3 |
| The Philippine source (entry 371) | section 6 |
| A pipeline with software and scripts | section 8 |
| Which scripts and helper files exist; update the helper files; avoid repeated functions; delete what is unnecessary | section 9 |
| The keys may be used (entry 370) | no key was needed: nothing was fetched |

## 2. The economy measures

### 2.1 What the helper files name

The eight measures of `Measures register.tsv` with status "in use":

| Measure | Series, as ruled | On disk | Beyond the disk (read on 2026-11-27, S075, unless a date is given) |
|---|---|---|---|
| E01 Government debt | BIS credit to general government; IMF `GGXWDG_NGDP`; two columns never combined | BIS: 47 areas by the quarter | IMF: 194 countries by the year (read 2026-11-25) |
| E02 Private debt | BIS; IMF `PVD_LS`; World Bank `FS.AST.PRVT.GD.ZS`; three definitions side by side | BIS: 48 areas by the quarter; World Bank by the year | IMF: 160 areas by the year (read 2026-11-25) |
| E03 Real disposable personal income, United States | FRED `DSPIC96`, `A229RX0` | **found today in the BEA's monthly file** (series A067RX and A229RX); the register said "no file" | earlier versions: FRED's archive (United States only) |
| E04 Household income outside the United States | Eurostat, OECD | nothing (descriptions of data sets) | OECD household dashboard by the quarter: 25 areas; Eurostat: 23 European areas; China's own series: 6 quarters in the copy read |
| E05 Private GDP generation | three U.S. candidates of FRED | nothing | GDP by the quarter: OECD 57 areas, IMF 71 areas (copy last updated 2025-08-25). A "private GDP" series outside the United States was not searched |
| E06 Real consumer spending by category | the BEA's monthly tables | yes, by the month | outside the United States only the total: by the quarter for 62 areas (IMF) and 42 (OECD); by category only by the year (Eurostat, read 2026-11-25) |
| E07 Real wages | two medians of the BLS; PCE price index | the price index (BEA series DPCERG); the earnings series are not on disk | OECD: average annual wages, 42 areas, by the year; hourly earnings in the OECD's revisions data set, 29 areas |
| E08 Link from a company to a jurisdiction | country of listing or reporting | address for 16,903 companies | this folder: a home economy for 18,351 of the 21,317 companies (section 3) |

Named in the helper files without being measures: the U.S. series of `Measures catalogue.md`, section 3.1 (output, prices, corporate profits, interest rates, jobs, sentiment, recessions); the 14 yearly World Bank indicators (on disk); the BIS series of household credit, company credit and the debt service ratio (on disk); yearly exchange rates (on disk); the U.S. market's return (on disk).

### 2.2 Economies by what is known of them

`economies - companies, series on disk, sources read, tier.tsv` has one row per home economy. The tiers are the AI's definition (`tier_of` in `scope_of_collection.py`):

| Tier | What is there | Economies | Companies | Of them with 5 or more fiscal years of profit and price |
|---|---|---|---|---|
| A | both BIS debt series on disk; household income, output and spending by the quarter or finer; prices by the month; editions by publication date for output and prices | US CA GB JP AU IE DE GR NL FR CL ES SE BE IT DK (16) | 16,390 | 5,522 |
| B | as A without a household income series by the quarter; government debt may be yearly only | HK IL SG BR CH MX LU IN KR AR ZA CO ID (13) | 812 | 244 |
| C | private debt by the quarter and prices by the month; no quarterly output series found | CN MY (2) | 941 | 225 |
| D | yearly World Bank series only | 35 economies | 128 | 28 |
| E | less | 10, among them Taiwan (38 companies) | 80 | 30 |
| U | no home economy: no address known, or an address in a place of registration | | 2,966 | 72 |

- **China** is the largest economy after the United States (884 companies, 217 with 5 or more years of profit and price). It has the BIS series and prices; it is in none of the OECD and IMF data sets read for output, spending or household income.
- **Tier D is a lower bound for economies outside the 36 areas whose presence was read** (for example New Zealand, Norway, Finland). They hold 128 companies together.
- **Publication dates outside the United States exist** for 42 areas (GDP, household consumption), 38 (consumer prices) and 29 (hourly earnings) in the OECD's data set of revisions, with monthly editions from February 1999. `Data source catalogue.md`, section 9.9, listed them as not found.
- 76 home economies have at least one company.

### 2.3 A short analysis: do outcomes move with the measures? (training side only)

**Outcome 1: profit of companies.** For each home economy and year, the share of companies whose profit was higher than in the fiscal year before (same currency, both years in tagged facts). Cells with fewer than 20 such pairs are left out: 133 cells in 14 economies remain, with 78,218 pairs, of which 87.9% are of the United States. The slope is the change of that share, in percentage points, per one unit of the measure; the standard error is the plain one of least squares.

| Measure (yearly, from files on disk) | United States alone, 14 or 15 years | Within an economy over the years, up to 13 economies | Between economies in the same year |
|---|---|---|---|
| GDP growth, percent | 1.573 (0.490) | 0.179 (0.200) | -0.111 (0.237) |
| Growth of household consumption, percent | 1.128 (0.367) | 0.280 (0.169) | -0.260 (0.262) |
| Growth of GNI per person, percent | 1.380 (0.416) | 0.183 (0.186) | -0.107 (0.283) |
| Change of the unemployment rate, points | -1.607 (0.536) | -0.253 (0.681) | -0.030 (0.955) |
| Inflation of consumer prices, percent | 0.163 (0.577) | 0.122 (0.383) | 1.201 (0.470) |
| E01 change of government debt, points of GDP (BIS) | -0.222 (0.233) | 0.062 (0.140) | 0.147 (0.161) |
| E02 change of private debt, points of GDP (BIS) | -0.354 (0.256) | -0.019 (0.060) | -0.102 (0.067) |
| Change of the debt service ratio, points (BIS) | -4.815 (2.223) | -0.809 (0.722) | -1.236 (0.831) |

**Outcome 2: the U.S. market.** The excess return of the U.S. market in a quarter (Kenneth French's file), 64 quarters from 2010 to 2025, against the change of each U.S. measure on disk in the same quarter, one quarter later and one quarter earlier. Slope in points of return per unit of the measure.

| Measure (by the quarter) | Same quarter | Measure one quarter later than the return | Measure one quarter earlier |
|---|---|---|---|
| E03 growth of real disposable income per person, percent | 0.327 (0.403) | -0.487 (0.403) | 0.600 (0.401) |
| E06 growth of real consumer spending, percent | -0.200 (0.594) | 2.394 (0.515) | -0.028 (0.599) |
| Rise of the PCE price index, percent | -3.349 (2.192) | 3.042 (2.219) | -4.542 (2.173) |
| E01 change of government debt, points of GDP | 1.147 (0.419) | -0.842 (0.438) | 0.600 (0.440) |
| E02 change of private debt, points of GDP | 0.694 (0.763) | -0.704 (0.777) | 1.603 (0.746) |
| Change of the debt service ratio, points | -11.408 (6.890) | -8.997 (7.073) | -13.128 (6.894) |

**What the tables show, and what they do not.**

- For the United States, years with more growth of output, consumption or income per person, and with falling unemployment, are years in which more companies raise their profit: about 1.1 to 1.6 points per point, with 44% of the variation of the yearly share explained by GDP growth. This rests on 15 years.
- The two debt measures show no clear relation with that outcome at a yearly clock.
- **Across the other economies nothing is visible.** The reasons the data allow: the cells are small, and the link of a company to its economy is an address or a currency.
- The slope on inflation between economies (1.201) fits a known cause that is no change of the business: profit is counted in money of the day, so it rises where prices rise. This is one of the "non-material changes" of the goals.
- The market's return in a quarter is followed by consumer spending in the next quarter (slope 2.394, 26% of the variation), not the other way round. Government debt as a share of GDP rises in quarters when GDP falls, so its same-quarter slope reflects the denominator.
- **Cautions.** 84 slopes were computed (`usefulness - slopes.tsv`); some large ones arise by chance. Standard errors assume independent observations, which years and quarters are not. Nothing here uses publication dates. The outcome is a share of companies, not a size of profit or a price of a single company. These are first looks to judge whether a measure is worth collecting, not findings of the project.

### 2.4 The AI's evaluation of each measure (asked for)

| Measure | Evaluation |
|---|---|
| E03, E06 and their like outside the United States (income, spending, output) | The only family with a visible relation to the profit outcome. Available by the quarter for tiers A and B, with publication dates for most. Worth collecting first. |
| E01, E02 (debt) | Best coverage of all (48 areas by the quarter, on disk) and no visible relation at a yearly clock. Cheap to keep because the files are on disk; the ratios move with GDP, which has to be handled before any use. |
| E04 (household income outside the United States) | Exists by the quarter for 25 areas. It is what separates tier A from tier B. Missing for China, Hong Kong, Israel and Singapore, which hold 1,409 of the companies outside the United States. |
| E05 (private GDP) | Three U.S. candidates; nothing comparable was found for other economies. As ruled it is a U.S. measure. |
| E07 (real wages) | The ruled series are of the United States and are not on disk. Outside it, yearly averages (42 areas) and hourly earnings (29 areas). |
| E08 (link) | The weakest part. Section 3. |

### 2.5 Measures worth considering for the list (asked in entry 369; the student decides)

| Candidate | Why | Where |
|---|---|---|
| Exchange rate of the home currency, by the month | 875 companies report their profit in another currency than the U.S. dollar while their shares are priced in dollars; a rate moves the dollar price with no change of the business | BIS, 64 areas by the month (read); yearly rates are on disk |
| Consumer prices by economy, by the month | to take inflation out of profit and price outside the United States (the slope on inflation above) | BIS, 63 areas (read) |
| Policy rate by economy | a driver of share prices that needs no company data | BIS, 49 areas by the month (read) |
| Debt service ratio | already on disk for 32 areas; named by the Gemini report | BIS file on disk |
| Operating income ("profit from operations" in the order) | measure N12 of the register, defined and not ruled on; a standard tag of the tagged facts on disk | no fetch needed; not counted here |
| Kind of income ("sources of revenue" in the order) | which of sales revenue, interest or investment income and gains a company reports | `Processed data/Essential items/revenue by company.tsv` holds it per company; revenue by segment is not in the tagged facts on disk |
| Commodity prices by the month | a driver for the 350 mining companies and others of the 6,010; the same for every economy | named by the Gemini report; not checked |

## 3. Companies: home economy and completeness

`companies - home economy and completeness.tsv` has one row for each of the 21,317 companies.

- **Home economy rests on:** the address for 17,478 companies; the reporting currency for 774; currency and address together for 80; the euro without a known member for 19. 236 have an address in a place of registration and 2,730 have no address known: these 2,966 have no home economy.
- **Path of the data:** profit by fiscal year from tagged facts 15,572; report text 2,013; tagged facts without profit by fiscal year 1,568; statement files only 140; none of these 2,024.
- **Items:** 11,970 companies have all six of total assets, equity, cash from operations, shares, capital expenditure and revenue in tagged facts (as counts; tables of values are not built).
- **Prices:** 9,633 companies have a symbol in the ticker key: 6,572 a current ticker, 3,061 an ended stock only. A span of dates is on file for 9,497.
- **Profit and price together:** the number of companies by fiscal years (2010 to 2025) in which both a profit and a listed price exist: 1 or more 8,512; 3 or more 7,107; 5 or more 6,121; 10 or more 3,576. No threshold is set by this report; the table of section 4 uses 5 to show the rest.
- **No operating business:** 1,783 companies are shell companies formed to buy a business, or pools and trusts that hold one asset (by industry code). 1,318 of them have profit by fiscal year and 1,006 a symbol; 111 have 5 or more years of profit and price.

## 4. Ways of narrowing, and what each keeps

`options - what each way of narrowing keeps.tsv`. "Spread" is the standard deviation of GDP growth between the home economies of the companies at one date, each economy weighted by its companies, averaged over 2011 to 2025. For comparison, U.S. GDP growth itself varies over those years with a standard deviation of 1.56 points. The effective number of economies is 1 when all companies share one economy.

| Way of narrowing | Companies | Home economies | Outside the United States | Effective number of economies | Spread of GDP growth |
|---|---|---|---|---|---|
| O2 profit by fiscal year and a symbol | 8,967 | 58 | 1,655 | 1.51 | 1.31 |
| O4 profit, 5 or more years with a price, an operating business | 6,010 | 49 | 959 | 1.42 | 1.22 |
| O5 O4, tier A only | 5,432 | 16 | 451 | 1.19 | 0.70 |
| O6 O4, tiers A and B | 5,673 | 29 | 692 | 1.29 | 0.85 |
| O7 O4, tiers A, B and C | 5,883 | 31 | 902 | 1.39 | 1.15 |
| O8 O4, United States only | 4,981 | 1 | 0 | 1.00 | 0.00 |
| O9 O4, other economies of tiers A, B and C | 902 | 30 | 902 | 7.41 | 2.72 |
| S500: all of O9 and 500 U.S. companies (counts only) | 1,402 | 31 | 902 | 5.46 | 2.26 |
| S902: all of O9 and 902 U.S. companies | 1,804 | 31 | 902 | 3.52 | 2.02 |
| S2000: all of O9 and 2,000 U.S. companies | 2,902 | 31 | 902 | 2.05 | 1.62 |
| T1 the report-text path | 2,013 | 46 | 405 | | |
| T2 T1 with a symbol | 153 | | | | |
| T3 T1 with a price span that reaches into 2010 to 2025 | 151 | | | | |

- **The 6,010 of O4 are spread over the kinds of company:** manufacturing 2,365; services 1,127; finance, insurance and real estate 1,127; 10 of the 11 divisions (with "no code" as one) have 30 or more companies. By largest total assets: below 10 million dollars 414; 10 to 100 million 692; 100 million to 1 billion 1,681; 1 to 10 billion 2,119; 10 billion or more 1,104. By home economy: United States 4,981; Canada 225; China 202; Israel 89; United Kingdom 74.
- **The report-text path** has no company with all six items in tagged facts (that is why it is read from text), 1,963 of its 2,013 companies filed their last report before 2021, and 151 have a price span in the window.

## 5. The AI's assessment of narrowing by economy, and another way (asked for)

**What narrowing by economy does.**

- It costs few companies: keeping tiers A to C keeps 5,883 of 6,010.
- It saves little. Company items come from the tagged facts on disk by program, at no cost per company. The economy series of tier A outside the United States come from two publishers, the OECD and the BIS, through one interface.
- If it is drawn tightly, it removes what other economies add. Tier A alone drops China, Hong Kong, Israel and Singapore, and the spread of GDP growth between economies falls from 1.22 to 0.70.
- Even with every tier, 4,981 of 6,010 companies share one economy. Keeping or dropping jurisdictions does not change that.

**Where the costs are.**

1. **Reads of report text by agents.** 810 reports of the fixed order are unread; 58 of their companies have a symbol (the earlier report of today, section 8.2). A company without a price cannot enter any analysis of prices.
2. **Prices.** The 6,010 companies have 7,867 symbols. Tiingo's free plan gives 500 symbols a month (`Data source catalogue.md`, section 2): 15.7 months. This is the binding limit of the whole collection.
3. **Economy series.** The OECD and the BIS serve tier A; tier B needs the IMF as well; China needs a source of its own.

**Another way, in this order.**

1. **Outcome first.** A company enters the costly steps only if it has a price span in the window. For the report-text path that is 151 of 2,013 companies.
2. **Operating business.** Shell companies formed to buy a business and pools or trusts holding one asset are left aside (1,783 companies; 111 of them in the 6,121).
3. **A capped list instead of a cut.** Every company of another economy in tiers A to C stays (902). The United States is capped, and its companies are drawn by the keyed order within strata of industry division, size and listing state, on each side of the master split separately. With 500 U.S. companies the list has 1,402 companies, an effective number of economies of 5.46 and a spread of 2.26; with 2,000 it has 2,902, 2.05 and 1.62.
4. **The tier as the last filter.** Economies of tiers D and E and companies without a home economy wait: 127 of the 6,010.

**What speaks against this proposal.** The short analysis found a relation in the United States and none across the other economies. A list with more weight on other economies has more spread in the economy measures, and its companies are tied to their economies by an address or a currency only. If that link is too weak to carry an analysis, the added spread is of little use, and a U.S. list with measures by the month would be the stronger design. The data on disk cannot settle this; a sample of filings with revenue by country could (`Rulings on measures and what followed.md`, section 24, found country codes for every region in 35 of 149 such filings).

## 6. The Philippines (entry 371)

- The page the student gave (source S074) could not be read: the site answered with a check against bots, which the AI did not try to pass. A search summary says that the accounts are yearly, that files for 2000 to 2023 are listed and a newer release reaches 2025, and that households are one of four sectors.
- From the sources read: output and household consumption by the quarter (IMF), prices and the policy rate by the month (BIS), 12 of the 14 yearly World Bank indicators. No BIS credit series, so the measures E01 and E02 exist by the year only (IMF, World Bank). By the tiers of this report the Philippines are in tier D.
- 8 companies of the list have a Philippine address or report in pesos. All have profit by fiscal year; 1 has a stock symbol. Companies listed only in the Philippines are not in the list, their statements are documents, and no source of their prices was checked. Reading them would be work of the costly kind of section 5, point 1.
- The source is entered in `SOURCES.md` (S074) and in `Data source catalogue.md`, section 15.2.

## 7. The Gemini report's sources (entry 369)

`Data source catalogue.md`, section 15.3, sets the report's 29 sources against the measures. In short:

- **Already used or on disk:** the SEC's data, the World Bank, the BIS total credit files, Kenneth French's library, Tiingo and Alpha Vantage.
- **Confirmed today through DBnomics:** what the report says of the OECD and the IMF as sources across countries; the BIS data set of credit-to-GDP gaps exists.
- **Leads that fit a measure and were not checked:** the BLS data on wages by industry (a finer E07, United States); the Federal Reserve's financial accounts (U.S. debt by sector); commodity prices of the World Bank and the IMF; GLEIF, which gives a legal and a head-office address per company and could strengthen the link E08; OpenFIGI, which ties identifiers of securities and could tie more ended stocks to companies.
- **Not useful under the rulings in force:** the report's seven company measures (dropped, D01) and its paid price sources.

## 8. The pipeline: stages, programs, gaps

| Stage | Program | State |
|---|---|---|
| Fetch and screen files | `General tools/download_gate.py` | in use |
| List of companies; key from symbols to companies | `General tools/build_company_list.py` | built: 21,317 companies; 9,633 with a symbol |
| Sides of the master split; reading a copy | `General tools/split_tool.py`, `General tools/data_loader.py` | split made; no table copied yet |
| Profit by company and fiscal year | `General tools/find_company_profit.py` | built: 131,288 values |
| Which company has which item in tagged facts | `General tools/find_essential_items.py`, `General tools/sort_companies_by_essential_items.py`, `General tools/find_revenue.py`, `General tools/find_physical_assets_and_capex.py` | built as counts and states |
| **Values of the other items by company and fiscal year** (total assets, equity, cash from operations, capital expenditure, shares, revenue, operating income) | none | **missing.** The tagged facts are on disk; no fetch is needed |
| Items from statement files | `General tools/extract_from_statement_files.py`, `General tools/join_statement_files.py` | built as states |
| Items from report text | `General tools/read_values_from_report_text.py`; the programs of `Ad hoc/2026-11-26 Search methods/` | paused after line 1,013; the answers are not merged |
| Economy files on disk | `General tools/economy_files.py` (new) | reader with tests; no table under `Processed data/` |
| **Economy series not on disk** (household income, output, spending, prices, policy rate, editions by publication date) | none | **missing.** DBnomics is reachable by the gate; sizes were not read |
| **Prices by month** | none (7 symbols fetched in trials) | **missing.** Bound by 500 symbols a month |
| Link from a company to an economy | `scope_of_collection.py companies` (this folder, the AI's rule) | analysis only; not ruled |
| List of targets | `scope_of_collection.py options` | options only; the student decides |
| Check of extracted values on a sample | `Ad hoc/2026-11-27 Extraction check preparation and jurisdiction scan/allocation_and_draw.py` | design only; no sample drawn |
| Checks of documents and records | `Checks/`, `General tools/check_helper_files.py` | in use |
| Models and simulations | none | not started |

## 9. Code and helper files

**Inventory** (`inventory of code files.tsv`, `inventory of functions.tsv`, `repeated code.tsv`, written by `inventory_of_scripts.py`): 116 code files with 799 functions. 98 files are of the variant; 18 are the tools of the job on agent model selection, which has its own list and was not judged here.

**Repeated functions.** 55 functions have the same body in more than one file. 40 of these involve the four copies of readers that were frozen for tests; those copies are records of a version and are meant to repeat. 15 are among files in use: a hash of a file (one form in five files of `General tools/`, another form in three files), a table reader (five one-off scripts), and helpers of the check scripts.

- **Not changed, and why.** The five programs of `General tools/` with the repeated hash function each have a record beside their table that names the program by its SHA-256. Changing the programs to share one function would break that tie between table and code, which is the only mark of version these tables have.
- **Done instead.** New code of today reads tables through `General tools/data_loader.py` and the economy files through the new `General tools/economy_files.py`; it defines no reader of its own.

**Helper files brought up to date.** `Measures register.tsv` (the eight economy rows: reader named, E03 found on disk, sources read) and its readable view (written anew by its program; the old view kept); `SOURCES.md` (S074, S075); `Data source catalogue.md` (section 15); `Folder guide.md`; `File index.md`.

**Files proposed for deletion** (the student permitted deleting unnecessary code; when this report was written none was deleted, because these files are untracked and a deletion cannot be undone). **Added at 10:46 on 2026-11-27: the student answered "Yes, delete them", and the AI deleted the three files at 10:45 (decision record, entries 373 and 374). The inventory tables of this folder show the state before the deletion.**

| File | Why it is not needed |
|---|---|
| `Ad hoc/2026-11-26 Search methods/print_misses.py` | scratch by its own first line; what it showed is in the decision record |
| `Ad hoc/2026-11-26 Search methods/compare_before_after_hits.py` | scratch by its own first line; read-only; its finding is in the decision record |
| `Ad hoc/2026-11-25 Essential items/delete_partial_files.py` | a one-off that deleted partial downloads of a finished job; it keeps a way to delete outside the gate |

Looked at and kept: the four frozen copies (records of versions); the scripts whose output tables are cited in documents (their only record of how the table was made); `Ad hoc/2026-11-27 Extraction check preparation and jurisdiction scan/economy_coverage.py`, whose table the sampling program reads.

## 10. Limits, and what was not done

- A home economy is an address or a currency. It is not where income is earned.
- Presence of a series was read for 36 areas; spans of years for two series only.
- The price span of a company comes from two lists of tickers, not from fetched prices. A symbol tied by name can be the wrong company (`Data source catalogue.md`, section 13.2).
- The thresholds (5 fiscal years; 20 pairs in a cell; 48 of 64 quarters) are the AI's and are shown with their neighbours where a table allows.
- Not done: no fetch of prices or series; no table of values for the other items; no target list; no deletion; no change to the split; the page of the Philippine agency not read.

## 11. How to repeat

From this folder, with the Python of the project's environment started as `python -I -B`:

- `scope_of_collection.py companies`, then `economies`, `options`, `usefulness` (each refuses to replace its table unless `--overwrite` is given).
- `inventory_of_scripts.py` with the arguments in its first lines.
- `check_report_numbers.py`; with `--plant-error "<name of a check>"` that check fails.
