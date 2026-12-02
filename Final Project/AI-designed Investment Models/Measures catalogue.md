# Measures catalogue

Variant "Evaluation of AI-designed Investment Models". Written by the AI (Claude Fable 5.2) on 2026-11-25, at the student's order of 15:03:47 (decision record, entry 48): to define and write the measures catalogue, and to show what information is available for possible correlation or causation analysis.

**How to read this file.**

- **What it is.** A list of measures with their definitions, the raw items each needs, where those items can be had for free, for how many companies or countries and for which years. It is a description of what exists.
- **What it is not.** No measure is related to share prices here. The AI computed no correlation, fitted nothing, and chose no measure. Which measures are "appropriate" is the student's decision (section 10).
- **Evidence marks.** **C** = the AI read it at the source on 2026-11-25; the source's key in `SOURCES.md` is given. **M** = from the AI's memory, not read at a source. **G** = said by the Gemini report only.
- **Checked numbers.** A number followed by an id in square brackets, such as 98,767 [M5], is computed again by `Checks/check_measures_catalogue.py`, which prints the same id. Ids that begin with W, B and M26 to M39 are counted from downloaded files. Ids M1 to M25 and F are arithmetic on values that the AI read in the browser and copied into the tables of `Ad hoc/2026-11-25 Measures catalogue readings/`; for these the script checks the arithmetic, not that the provider published those values.
- **One company as the worked example.** Apple Inc., fiscal year 2025 (29 September 2024 to 27 September 2025), from its annual report filed on 2025-10-31, as the SEC's interface returned it (S029). It is an example of how a definition works, not a finding about Apple.

## 1. What is available, at a glance

| Kind of information | Unit | How often | From when | How many | Free access | Where below |
|---|---|---|---|---|---|---|
| Items of company statements (revenue, profit, cash flows, debt, shares) | company that files with the SEC | year and quarter | 2009; few companies before mid-2011 (the AI's reading of file sizes, uncounted) | about 2,500 to 6,300 filers a year, depending on the item | SEC interfaces, no key | section 2 |
| The date on which each statement became public | filing | each filing | with the statements | each fact carries its filing date | SEC interfaces | section 2 |
| Share prices, dividends and splits, month by month | ticker symbol | day; month-end on request | 1990s for some; delisted tickers mostly from 2010 | 43,076 [M27] U.S.-dollar stock tickers, 19,342 [M28] of them ended | Tiingo, free key: 500 symbols a month | section 4 |
| U.S. economy series | the United States | month or quarter (some daily) | 1947 or later, by series | 32 [M25] series read here, 4 read earlier | FRED pages in the browser; its site turns scripts away | section 3.1 |
| Economy of other countries, yearly | country | year | 1990 to 2025 fetched | 109 to 214 countries, by indicator | World Bank interface, no key | section 3.2 |
| Debt of households, companies and government | country | quarter | 1947 for the U.S.; median country later | 47 or 48 areas; debt service for 32 | BIS interface, no key | section 3.3 |
| Debt and forecasts by country, yearly | country | year | 1950 or 1980 | 86 to 229 areas | IMF pages in the browser; its site turns scripts away | section 3.4 |
| Where a company earns its revenue | company | year | not established | not established | only in the SEC's notes files, not in its interfaces | section 5 |

## 2. Part A: company profitability and cash flow

### 2.1 Raw items, with the number of companies that report each

The definitions in the second column are the labels and descriptions of the U.S. accounting-standard tags (US-GAAP taxonomy) as the SEC's interface delivered them (C, S029). The counts are the numbers of filers for whom the SEC's "frames" interface returned a value for the calendar year (flows) or for the end of its fourth quarter (stocks) (C, S030). They were read in the browser; the check script compares this table with the saved reading and cannot repeat the reading itself.

| Tag | What it is (the tag's own description, shortened) | 2010 | 2014 | 2019 | 2024 |
|---|---|---|---|---|---|
| `RevenueFromContractWithCustomerExcludingAssessedTax` | revenue from contracts with customers, without sales taxes | none | 1 | 3052 | 2,977 [F1] |
| `Revenues` | revenue from goods sold, services rendered and other earning activities | 3101 | 3600 | 2839 | 2,514 [F2] |
| `CostOfGoodsAndServicesSold` | costs of goods produced and sold and services rendered | 952 | 914 | 2148 | 1,753 [F3] |
| `GrossProfit` | revenue less cost of goods and services sold | 2857 | 3101 | 2698 | 2,638 [F4] |
| `OperatingIncomeLoss` | operating revenues less operating expenses | 5378 | 5873 | 5234 | 5,038 [F5] |
| `NetIncomeLoss` | profit or loss after income taxes, attributable to the parent | 6988 | 7158 | 6178 | 6,087 [F6] |
| `NetCashProvidedByUsedInOperatingActivities` | cash inflow or outflow from operating activities | 6653 | 4948 | 6404 | 6,212 [F7] |
| `PaymentsToAcquirePropertyPlantAndEquipment` | cash paid for long-lived physical assets (capital expenditure) | 4592 | 4780 | 4347 | 3,962 [F8] |
| `ShareBasedCompensation` | noncash expense for paying staff in shares | 4751 | 5211 | 4826 | 4,583 [F9] |
| `PaymentsForRepurchaseOfCommonStock` | cash paid to buy back the company's own shares | 2095 | 2574 | 2411 | 2,505 [F10] |
| `PaymentsOfDividends` | cash paid as dividends | 878 | 1085 | 985 | 946 [F11] |
| `InterestExpense` | cost of borrowed funds | 4818 | 5080 | 4117 | 1,342 [F12] |
| `ResearchAndDevelopmentExpense` | costs of research and development | 2092 | 2541 | 2542 | 2,552 [F13] |
| `IncomeTaxExpenseBenefit` | current and deferred income tax | 5146 | 5741 | 5297 | 5,225 [F14] |
| `DepreciationDepletionAndAmortization` | cost of assets allocated to the period | 3278 | 3658 | 3328 | 3,050 [F15] |
| `Assets` | all recognised assets at the balance-sheet date | 6512 | 7494 | 6180 | 6,284 [F16] |
| `StockholdersEquity` | shareholders' equity attributable to the parent | 6379 | 7201 | 6448 | 6,048 [F17] |
| `LongTermDebt` | long-term debt (notes, bonds, loans; without capital leases) | 947 | 2438 | 2237 | 2,219 [F18] |
| `CommonStockSharesOutstanding` | number of common shares outstanding | 4873 | 5880 | 4938 | 4,770 [F19] |
| `OperatingLeaseLiability` | present value of lease payments owed | none | none | 4044 | 4,076 [F20] |
| `UnrecordedUnconditionalPurchaseObligationBalanceSheetAmount` | future payments owed under fixed purchase contracts that are not on the balance sheet | 38 | 158 | 143 | 287 [F21] |
| `EntityCommonStockSharesOutstanding` (cover page) | shares outstanding on a date near the filing | 919 | 3254 | 2903 | 2,832 [F22] |
| `WeightedAverageNumberOfDilutedSharesOutstanding` | average shares in the period, counting shares that could still be issued | 4350 | 4457 | 4262 | 5,644 [F23] |
| `EarningsPerShareDiluted` | net income per such share | 4054 | 4152 | 4007 | 5,553 [F24] |

What the table shows, without interpretation of causes:

- **One idea, several tags.** Revenue sits under at least two tags, and the newer one has no filer for 2010 and one for 2014. A measure built on one tag loses the companies that use another. The same holds for `InterestExpense`, whose count falls from 4117 for 2019 to 1,342 [F12] for 2024. Which other tags took its place was not looked up.
- **Items that few report.** Dividends: fewer than 1,100 filers a year. Purchase obligations off the balance sheet: 287 [F21] at most. Lease liabilities exist as a tag only from 2019.
- **Companies that report under international standards (IFRS)** in U.S. dollars: for 2019 the interface returned 185 to 250 filers for revenue, profit, operating cash flow and assets, and "not found" for 2010 and 2024. Why 2024 is not found was not established. Filers that report in other currencies are not in these counts.
- **Only whole-company facts.** The interfaces hold no fact that applies to a part of a company (S006, C).

### 2.2 Measures built from the raw items

"Source of the definition": C where the AI read it; M where the formula is the common one from the AI's memory and no source was read. Worked example: Apple, fiscal 2025, in millions of U.S. dollars unless a percent sign follows.

| Measure | Plain-words definition | Formula from the tags of 2.1 | Worked example | Source of the definition | What it leaves out |
|---|---|---|---|---|---|
| Gross profit | what is left of revenue after the direct cost of what was sold | revenue − cost of goods and services sold | 416,161 − 220,960 = 195,201 [M1]; the filing reports the same | C (tag description, S029) | selling, research and administration costs |
| Gross margin | gross profit per dollar of revenue | gross profit / revenue | 46.9 [M2] % | M | as above |
| Operating margin | operating profit per dollar of revenue | operating income / revenue | 32.0 [M3] % | M | interest and taxes |
| Net margin | profit after everything per dollar of revenue | net income / revenue | 26.9 [M4] % | M | nothing; includes one-off items |
| Return on assets | profit per dollar of assets | net income / total assets | 31.2 [M8] % (assets at year end, not the year's average) | M | how the assets are financed |
| Return on equity | profit per dollar of the owners' book value | net income / shareholders' equity | 151.9 [M9] % (equity at year end) | M | buybacks shrink equity and raise this ratio without a change in profit |
| Gross profitability | gross profit per dollar of assets | gross profit / total assets | 54.3 [M10] % | G (report, pages 2 to 4); the paper it comes from was not read | as gross profit |
| Cash from operations | cash that the business took in, less cash it paid out, in its operations | the tag itself | 111,482 | C (tag description, S029) | investment spending |
| Free cash flow | cash from operations less spending on long-lived assets | cash from operations − capital expenditure | 98,767 [M5] | C (S031): the SEC's staff call this the typical calculation and state that the measure "does not have a uniform definition" | acquisitions; pay in shares; debt that must be served |
| Free cash flow after pay in shares | the same, counting shares given to staff as a cost | free cash flow − share-based compensation | 85,904 [M6] | M; it is one reading of the student's fourth guess | the price at which shares were later bought back |
| Buybacks against pay in shares | how many dollars of buybacks per dollar of share pay | buybacks / share-based compensation | 7.05 [M7] | M; a second reading of the student's fourth guess | the number of shares issued and retired |
| Paid out to owners | cash returned to shareholders | dividends + buybacks | 106,132 [M13], which is 107.5 [M14] % of free cash flow | M | shares issued |
| Accruals | the part of profit that did not arrive as cash | (net income − cash from operations) / total assets | 0.15 [M11] % | M (one common form); G names the measure (report, pages 3 to 4) | other forms use balance-sheet changes |
| Earnings per share | profit per share | net income / diluted weighted shares | 7.46 [M12]; the filing reports 7.46 | C (tag description, S029) | |
| Debt and its cost | what is owed and what it costs a year | long-term debt; interest expense | long-term debt 90,678; no interest expense under this tag for fiscal 2025 | C (tag descriptions) | short-term debt; leases (12,490 under their own tag) |
| Obligations off the balance sheet | fixed future payments not shown as debt | the purchase-obligation tag; lease liabilities before 2019 only in the notes | 13,308 | C (tag description) | guarantees and pension shortfalls, which have other tags not looked up |

Measures that the Gemini report names and that were **not** defined here because no source was read: cash-based operating profitability, return on invested capital, cost of capital, economic value added, "quality minus junk", drift after earnings announcements, research spending treated as investment (G; `Gemini report stock-take.md`, section 4). Banks and insurers need other measures (M); none is defined here.

### 2.3 Profit, as the student defined it (added by the AI at 22:12 on 2026-11-25; decision record, entries 189 to 191 and 219)

- **The student's definition, in their words (entry 190, 19:54):** "Define profit for a period as profits after all deductions for the period are applied."
- **The student's order on it (entry 189, 19:52):** the measures needed to read or calculate profit are essential; a company whose profit cannot be calculated from disclosed figures is removed from all data sets; finance and non-finance companies need not have each other's measures.
- **The AI's reading, which the student may overrule (entry 191):** the bottom line of the income statement, after costs, interest and taxes. Where a company reports several bottom lines, net income attributable to the company's owners comes first, and the line or calculation used is written beside every value.
- **How it is read or calculated:** nine methods in a fixed order, listed at the top of `General tools/find_company_profit.py`; for companies without a tagged profit, the text of their reports is searched by `General tools/search_filing_text_for_profit.py`.
- **Where the values are:** `Processed data/Company profit/profit by company and year.tsv` (one row per company and fiscal year, with the method), `Processed data/Company profit/profit for other periods.tsv`, `Processed data/Company profit/companies and profit.tsv`; text search: `Processed data/Company profit/Text search/results.tsv`. State and open steps: `Work in progress.md`, section 2.1.
- **Not part of the definition:** commitments and other disclosures off the balance sheet are searched separately (`Work in progress.md`, section 3) and are not subtracted from profit.

## 3. Part B: the economy of a jurisdiction

### 3.1 United States, from FRED

Titles, units and frequencies as shown on each series page (C, S032). "From" is the earliest date in the page's code; for most series that is the first observation, which was not confirmed series by series. Read in the browser; nothing was downloaded, because FRED's site did not answer the download gate.

| Subject | Series id | Title on the page | Unit | How often | From |
|---|---|---|---|---|---|
| Output | `GDPC1` | Real Gross Domestic Product | billions of chained 2017 dollars, annual rate | quarter | 1947 |
| | `A939RX0Q048SBEA` | Real gross domestic product per capita | chained 2017 dollars | quarter | 1947 |
| | `GDP` | Gross Domestic Product | billions of dollars | quarter | 1947 |
| "Private GDP" candidates | `LB0000031Q020SBEA` | Real Final Sales to Private Domestic Purchasers | billions of 2017 dollars | quarter | 1947 |
| | `A195RX1Q020SBEA` | Real gross value added: GDP: Business | billions of chained 2017 dollars | quarter | 1947 |
| | `GCE`, `GCEC1` | Government Consumption Expenditures and Gross Investment, nominal and real | billions of dollars | quarter | 1947 |
| Household income | `DSPIC96`, `A229RX0` | Real disposable personal income, total and per person (S007, S008) | chained 2017 dollars | month | 1959 |
| Consumer spending by category | `PCEC96` | Real Personal Consumption Expenditures | billions of chained 2017 dollars | month | 2007 |
| | `PCEDGC96`, `PCENDC96`, `PCESC96` | the same for durable goods, nondurable goods, services | billions of chained 2017 dollars | month | 2007 |
| Wages | `LES1252881600Q` | Employed full time: Median usual weekly real earnings | 1982-84 CPI adjusted dollars | quarter | 1979 |
| | `COMPRNFB` | Nonfarm Business Sector: Real Hourly Compensation for All Workers | index, 2017 = 100 | quarter | 1947 |
| | `CES0500000003` | Average Hourly Earnings of All Employees, Total Private (not adjusted for prices) | dollars per hour | month | 2006 |
| | `AHETPI` | the same for production and nonsupervisory employees | dollars per hour | month | 1964 |
| Prices | `CPIAUCSL` | Consumer Price Index for All Urban Consumers | index, 1982-1984 = 100 | month | 1947 |
| | `PCEPI` | Personal Consumption Expenditures: Chain-type Price Index | index, 2017 = 100 | month | 1959 |
| Government debt | `GFDEGDQ188S` | Federal debt: total public debt as percent of GDP (S009) | percent | quarter | not read |
| | `GFDEBTN` | Federal Debt: Total Public Debt | millions of dollars | quarter | 1966 |
| Private debt | `QUSPAM770A` | Total Credit to Private Non-Financial Sector (data of the BIS) | percent of GDP | quarter | 1947 |
| | `HDTGPDUSQ163N` | Household debt to GDP (data of the IMF, S010) | percent | quarter | not read |
| | `CMDEBT` | Households and Nonprofit Organizations; Debt Securities and Loans | millions of dollars | quarter | 1945 |
| | `BCNSDODNS` | Nonfinancial Corporate Business; Debt Securities and Loans | millions of dollars | quarter | 1945 |
| | `TDSP` | Household Debt Service Payments as a Percent of Disposable Personal Income | percent | quarter | 2005 |
| Profits of all corporations | `CP`, `CPATAX` | Corporate Profits After Tax, without and with two adjustments of the national accounts | billions of dollars | quarter | 1947 |
| Interest rates | `FEDFUNDS` | Federal Funds Effective Rate | percent | month | 1954 |
| | `DGS10` | Market Yield on U.S. Treasury Securities at 10-Year Constant Maturity | percent | day | 1962 |
| | `T10Y2Y` | 10-Year minus 2-Year Treasury yield | percent | day | 1976 |
| | `BAMLH0A0HYM2` | ICE BofA US High Yield Index Option-Adjusted Spread | percent | day | the page holds no date before 2023-11-27 |
| Jobs | `UNRATE`, `PAYEMS` | Unemployment Rate; All Employees, Total Nonfarm | percent; thousands | month | 1948; 1939 |
| Sentiment | `UMCSENT` | University of Michigan: Consumer Sentiment | index | month | 1952 |
| Recessions | `USREC` | NBER based Recession Indicators (1 or 0) | 1 or 0 | month | 1854 |

Three worked examples, arithmetic on the latest values shown on the pages:

- **"Private GDP", one candidate.** GDP minus government consumption and investment, third quarter of 2026: 33,010.036 − 5,772.578 = 27,237 [M20] billion current dollars, 82.5 [M21] % of GDP. This subtraction is valid in current dollars only.
- **Two other candidates, as shares of real GDP in the same quarter:** real final sales to private domestic purchasers 88.1 [M23] %; real gross value added of business 78.3 [M24] %. The three candidates measure different things and give different sizes.
- **Chained dollars do not add up.** Real spending on durable goods, nondurable goods and services for September 2026 sums to 35.2 [M22] billion more than the published real total. So a category's share cannot be had by dividing real figures.

### 3.2 Other countries, from the World Bank

Downloaded through the gate (S033), years 1990 to 2025. The World Bank's list has 217 [W0] countries and territories once groups of countries are left out. Definitions are the World Bank's own notes, stored in the downloaded files `indicator <code>.json`.

| Subject | Indicator code | Name | Countries with any value | With 20 or more of the 36 years | With a value for 2023 |
|---|---|---|---|---|---|
| Output | `NY.GDP.MKTP.KD` | GDP (constant 2015 US$) | 213 [W1a] | 203 [W1b] | 203 [W1c] |
| | `NY.GDP.MKTP.KD.ZG` | GDP growth (annual %) | 214 [W2a] | 203 [W2b] | 204 [W2c] |
| | `NY.GDP.PCAP.KD` | GDP per capita (constant 2015 US$) | 213 [W3a] | 203 [W3b] | 203 [W3c] |
| Income | `NY.GNP.PCAP.KD` | GNI per capita (constant 2015 US$) | 203 [W4a] | 130 [W4b] | 154 [W4c] |
| | `NY.ADJ.NNTY.PC.KD` | Adjusted net national income per capita (constant 2015 US$) | 179 [W5a] | 118 [W5b] | 0 [W5c] |
| Consumer spending | `NE.CON.PRVT.KD` | Households and NPISHs final consumption expenditure (constant 2015 US$) | 180 [W6a] | 146 [W6b] | 163 [W6c] |
| | `NE.CON.PRVT.PC.KD` | the same per capita | 180 [W7a] | 146 [W7b] | 163 [W7c] |
| Government's share | `NE.CON.GOVT.ZS` | General government final consumption expenditure (% of GDP) | 187 [W8a] | 163 [W8b] | 173 [W8c] |
| Government debt | `GC.DOD.TOTL.GD.ZS` | Central government debt, total (% of GDP) | 109 [W9a] | 42 [W9b] | 40 [W9c] |
| Private debt | `FS.AST.PRVT.GD.ZS` | Domestic credit to private sector (% of GDP) | 186 [W10a] | 151 [W10b] | 158 [W10c] |
| Prices | `FP.CPI.TOTL.ZG` | Inflation, consumer prices (annual %) | 193 [W11a] | 178 [W11b] | 177 [W11c] |
| Jobs | `SL.UEM.TOTL.ZS` | Unemployment, total (% of total labor force), modeled ILO estimate | 187 [W12a] | 187 [W12b] | 184 [W12c] |
| Interest | `FR.INR.RINR` | Real interest rate (%) | 147 [W13a] | 113 [W13b] | 93 [W13c] |
| Currency | `PA.NUS.FCRF` | Official exchange rate (local currency per US$, period average) | 213 [W14a] | 206 [W14b] | 205 [W14c] |

- All of these are **one value a year**.
- **Government debt is thin here:** 42 [W9b] countries with 20 or more years, and central government only. The IMF's series (3.4) cover more.
- **No wage series and no spending by category** is among these indicators. Neither was searched for at the World Bank.
- The unemployment series is a modelled estimate, by its own name.

### 3.3 Debt, from the Bank for International Settlements

Downloaded through the gate (S034). Quarterly, in percent of GDP. "Areas" are countries together with a few groups of countries (the files do not mark which is which; not separated here).

| Table | Areas with data | Of these, data begin before 1990 |
|---|---|---|
| Credit to the private non-financial sector (households and companies together) | 48 [B1a] | 35 [B1b] |
| Credit to households | 48 [B2a] | 17 [B2b] |
| Credit to non-financial corporations | 48 [B3a] | 17 [B3b] |
| Credit to general government, nominal value | 47 [B4a] | 8 [B4b] |
| Debt service ratio of the private non-financial sector | 32 [B5a] | 0 [B5b]; all begin in 1999 |

The U.S. series begin in the fourth quarter of 1947 and end, in the files fetched, in the first quarter of 2026. The Philippines are in none of the five files.

### 3.4 Debt and forecasts, from the IMF

Read in the browser (C, S035); the IMF's site refused the download gate (HTTP 403), so nothing was downloaded and no count below can be repeated by script. "Areas" are countries and groups together. Definitions are the IMF's own, as its list of indicators gives them.

| Indicator id | Label | Data set | Areas | Years |
|---|---|---|---|---|
| `GGXWDG_NGDP` | General government gross debt, percent of GDP | World Economic Outlook | 226 | 1980 to 2031 (the last years are forecasts) |
| `NGDP_RPCH` | Real GDP growth | World Economic Outlook | 229 | 1980 to 2031 |
| `PCPIPCH` | Inflation rate, average consumer prices | World Economic Outlook | 228 | 1980 to 2031 |
| `LUR` | Unemployment rate | World Economic Outlook | 122 | 1980 to 2031 |
| `PVD_LS` | Private debt, loans and debt securities, percent of GDP | Global Debt Database | 160 | 1950 to 2024 |
| `HH_LS` | Household debt, loans and debt securities | Global Debt Database | 86 | 1950 to 2024 |
| `NFC_LS` | Nonfinancial corporate debt, loans and debt securities | Global Debt Database | 86 | 1950 to 2024 |
| `CG_DEBT_GDP` | Central Government Debt | Global Debt Database | 174 | 1950 to 2024 |
| `d` | Gross public debt, percent of GDP | a historical data set ("FPP") | 151 | 1800 to 2024 |

"Years" is the span over all areas; a single country can have far fewer. The interface gives today's values only: what the IMF had forecast or published at an earlier date is not in it.

## 4. Part C: the share-price side

### 4.1 What the trial with the student's Tiingo key showed

The student permitted the trial and gave a key at 15:09:46 (decision record, entry 50). The key was sent as a request header, never in an address.

- **Tiingo's public list of tickers** (S036; downloaded, no key needed) has 109,422 [M26] rows. 43,076 [M27] are stocks priced in U.S. dollars.
- Of these, the prices of 19,342 [M28] end before November 2026 and those of 23,734 [M30] run into it. So tickers that stopped trading are in the list in large number.
- **But only 61 [M29] of the ended ones end before 2010.** Companies that left the market before 2010 are almost absent. Tickers of Lehman Brothers, Enron and Bear Stearns that the AI looked for (`LEH`, `LEHMQ`, `ENE`, `ENRNQ`, `BSC`) are not in the list.
- 2,943 [M31] of the stocks have prices that begin before 2000.
- **Prices were served for ended tickers.** The AI asked for month-end prices of six ended tickers. Five returned the company meant: `TWTR` 108 [M33] months, `SHLDQ` 234 [M34], `AABA` 284 [M35], `BBBYQ` 376 [M36], `YHOO` 255 [M37].
- **One returned another company.** The list holds two rows for `MON`: 2000 to 2018 on the NYSE and 2021 to 2022 on NASDAQ. The request returned 22 [M38] months from 2021 to 2022, not the earlier company. A ticker that was used twice is not safe to ask for by its symbol.
- The files carry raw and adjusted prices, the cash dividend and the split factor for each month.
- Seven of the 500 symbols of this month are used (the six and `AAPL`).

**Alpha Vantage was not tried.** Its interface takes the key only as part of the address. The AI's rules forbid it to put a key into an address, so this trial is left to the student (section 10).

### 4.2 Measures of the price side

| Measure | Plain-words definition | Formula | Worked example (Apple) | Source of the definition |
|---|---|---|---|---|
| Price change, raw | the change of the quoted price over a period | price at the end / price at the start − 1 | October to November 2025: 278.85 / 270.37 − 1 = 3.14 [M18] % | M |
| Price change with dividends and splits | what an owner received over the period | the same on adjusted prices | 3.24 [M19] %; a dividend of 0.26 was paid in November | C (S022: Tiingo adjusts for splits and dividends); the formula M |
| Market value | what all shares together cost | price × shares outstanding | 270.37 on 2025-10-31 × 14,773,260,000 shares = 3,994 [M15] billion dollars | M |
| Price per profit, on free cash flow | market value per dollar of free cash flow | market value / free cash flow | 40.4 [M16] | M; this is the student's question form "Price per profit" |
| Price per profit, on cash from operations | the same on cash from operations | market value / cash from operations | 35.8 [M17] | M |

Cautions on the example: the share count is that of the balance-sheet date (2025-09-27) and the price that of 2025-10-31, the day the report was filed; a careful version uses the cover-page share count, which is dated near the filing. The example is one company on one date and says nothing about a relation.

## 5. Part D: the link from a company to its jurisdictions

Nothing in this part was counted. It lists what would carry the link and where it would have to be looked for.

| Carrier of the link | Where | State |
|---|---|---|
| Revenue by country or region | notes to the statements; in the SEC's Financial Statement and Notes files, not in its interfaces (S006, C: the interfaces leave out facts that apply to a part of a company) | not downloaded: the files are 41 MB to 810 MB each (S004, C). Companies choose their own regions (M) |
| Country of the head office and of incorporation | cover-page facts of each filing (M) | not looked up |
| Reporting currency | the unit of each fact (C: the interface names the unit) | available with every fact |
| Exchange where the shares trade | SEC filing history (S006, C); Tiingo's list has the exchange for each ticker (C) | available |
| Industry | the SEC's industry code in the filing history (M) | not looked up |

Without revenue by geography, the only link that the free interfaces give for a U.S. filer is "files in the U.S., reports in dollars". For a study of jurisdictions beyond that, the notes files are the one source named so far.

## 6. Part E: changes that are not changes of the business ("non-material changes")

Listed so that a jump in a series is not mistaken for a change in the company or the economy. Marked M unless a source is named.

| Measure family | Change that moves the number without a change in substance |
|---|---|
| Any item of company statements | a company switches tags (2.1: revenue, interest expense, C); a later filing restates an earlier number; the fiscal year ends in a different month; the first quarters are reported for the year to date |
| Free cash flow | no uniform definition (C, S031); lease accounting changed in 2019, which moved payments between sections of the cash-flow statement (M) |
| Per-share figures and prices | share splits; the count of shares changes through buybacks and share pay |
| Price change | whether dividends are counted (4.2: 3.14 against 3.24 percent in one month, C) |
| Real (inflation-adjusted) series | the reference year changes (FRED now shows 2017 dollars, C); chained figures do not add up (3.1, C) |
| Any economy series | revision after first publication. FRED and the IMF's interface show today's values; the earlier versions are in FRED's archive "ALFRED" (G), which was not read |
| Ratios to GDP | GDP itself is revised; a ratio can move because GDP moved |
| Debt by country | breaks in a country's series; the BIS publishes series "adjusted for breaks" (C, the series title) |
| Cross-country figures in dollars | the exchange rate moves the number |

**Added 2026-12-02 at 17:30 by Claude Fable 5.2 (decision record, entries 533 and 534): what the pipeline now does about these changes.** The student authorized modules that resolve the known non-material changes. Stage 16 of the pipeline writes forms of the measures in which each change of the table above is taken out, estimated or flagged, into tables of their own; the measures as defined and their tables are unchanged. In short, by the rows of the table:

- **A company switches tags; a later filing restates an earlier number:** the change from the year before is taken inside one annual report, under one tag; a flag names the items whose tag or method differs from the row before, and the items that the next report restated.
- **The fiscal year ends in a different month, or has another length:** a flag, and every flow also per 365 days. The year to date of first quarters does not arise: the company table holds fiscal years only.
- **Free cash flow and the lease rule of 2019:** totals without the leases that the rule put on the balance sheet, an estimated lease liability before the rule, and cash from operations on the basis before the rule for reports under international standards.
- **Share splits:** share counts on the basis of a later report, by the ratio with which each report restates the count of the year before. That the count changes through buybacks and share pay is a change of the business and is left as it is.
- **Whether dividends are counted in a price change:** both outcomes are kept, as before.
- **The reference year of real series; ratios to GDP; any economy series:** each economy value carries the days of its period, the day its file was downloaded, and its change from a year before, which is free of the reference year, the unit and the currency. Revisions are not taken out: every value of one series comes from one file.
- **Breaks in debt series:** not handled; the IMF's and the World Bank's files on disk mark no break.
- **Cross-country figures in dollars, and inflation:** every money level also in U.S. dollars at the exchange rate and the consumer prices of one base year.

The rules, the counts, and what cannot be reconciled and why: `Data collection pipeline.md`, section 20. The programs: `General tools/comparatives_from_reports.py`, `General tools/resolve_non_material_changes.py`, `General tools/price_indexes.py`. Every rule in them is the AI's; the student has not ruled on them. The parameters stand in `Non-material changes settings.tsv`.

## 7. The student's eight guesses

| The student's guess | Series or items found | Available for | Open point for the student |
|---|---|---|---|
| Debt-to-GDP ratio | U.S.: `GFDEGDQ188S`. Countries: IMF `GGXWDG_NGDP` (general government, gross), `CG_DEBT_GDP`; BIS credit to general government; World Bank `GC.DOD.TOTL.GD.ZS` | 226 areas at the IMF from 1980; 47 [B4a] at the BIS; 42 [W9b] countries with long series at the World Bank | gross or net; whole government or central only. The sources differ on both |
| Real personal disposable income | U.S.: `DSPIC96`, `A229RX0`. Countries: no series of that name found; nearest read: GNI per capita and adjusted net national income per capita (World Bank) | U.S. monthly from 1959; the two World Bank series for 130 [W4b] and 118 [W5b] countries with long series | whether a national-income figure may stand in for household income outside the U.S. |
| Company cash flows | cash from operations; free cash flow (2.2) | 6,212 [F7] filers for 2024; capital expenditure 3,962 [F8] | one year or the last four quarters |
| Cash flows after off-balance-sheet items and buybacks that offset stock-based compensation | free cash flow − share pay; buybacks / share pay; purchase obligations; lease liabilities (2.2) | share pay 4,583 [F9] filers; buybacks 2,505 [F10]; purchase obligations 287 [F21]; leases from 2019 | what counts as the cost of paying staff in shares: the expense, or the buybacks. Off-balance-sheet items are reported by few |
| Private debt levels | U.S.: `QUSPAM770A`, `CMDEBT`, `BCNSDODNS`, `TDSP`. Countries: BIS credit tables; IMF `PVD_LS`, `HH_LS`, `NFC_LS`; World Bank `FS.AST.PRVT.GD.ZS` | 48 [B1a] areas at the BIS; 160 at the IMF; 151 [W10b] countries with long series at the World Bank | the three sources define private debt differently (all credit; loans and debt securities; credit from financial corporations) |
| Private GDP generation | three U.S. candidates of different size (3.1): 82.5 [M21] %, 88.1 [M23] % and 78.3 [M24] % of GDP. Countries: not searched; 100 minus `NE.CON.GOVT.ZS` would be a fourth candidate | U.S. quarterly from 1947 | the term has no single official meaning; the choice among candidates is the student's |
| Real consumer spending by category | U.S.: `PCEDGC96`, `PCENDC96`, `PCESC96` (three broad categories) | monthly, from 2007 only; finer categories and earlier years were not searched | how fine the categories should be. Countries: not searched |
| Real wages | U.S.: `LES1252881600Q` (median), `COMPRNFB` (mean, all compensation); nominal `CES0500000003`, `AHETPI` with a price index | quarterly from 1979 or 1947 | mean or median; which price index. Countries: not searched |

## 8. What this means for a correlation or causation analysis

Facts about the data that bear on such an analysis. The AI proposes no method here.

- **Different clocks.** Company items come once a quarter, on each company's own fiscal calendar. U.S. economy series come monthly or quarterly. Country series from the World Bank and the IMF come once a year. Prices exist for every month. Any pairing has to bring them to one clock, and the slowest series sets it.
- **Known later than dated.** A company's figure for a quarter becomes public on its filing date, weeks later; each SEC fact carries that date (Apple's fiscal year ended 2025-09-27 and was filed 2025-10-31). Economy series are published after the period and revised afterwards. A price on a date can only have reacted to what was public by then.
- **How much history.** Tagged company statements: from 2009, broadly from mid-2011. Tiingo's ended tickers: mostly from 2010. U.S. real spending by category on FRED: from 2007. So the window in which company items, prices of failed companies and all U.S. series exist together is about 15 years. Which recessions fall inside that window was not read from `USREC`.
- **Few independent periods.** With about 15 years, there are about three five-year periods that do not overlap, and yearly country series give about 15 points a country. Many companies at one date share the same economy on that date, so they are not independent observations of the economy (the course's W3 notes assume independence when likelihoods are multiplied).
- **Who is missing.** Companies that left the market before 2010 are almost absent from Tiingo. A company is missing from a measure when it uses another tag. Companies outside the U.S. appear only if they file with the SEC.
- **Correlation and causation.** Everything listed is observed, not assigned: no source here records an experiment. From such data one can measure how two quantities move together. Whether one causes the other cannot be read from these data alone; it needs an argument or a situation outside them. No such situation was looked for.
- **One-to-many.** The economy side has one value for the whole United States per date, while the company side has thousands of companies. Without the link of section 5, every U.S. company gets the same economy values.

## 9. Words that the course notes do not teach

| Word | Meaning here |
|---|---|
| Tag | the fixed name under which a company files one number, so that a computer can find it |
| Flow and stock | a flow is counted over a period (revenue in a year); a stock is counted at a date (debt on 27 September) |
| Fiscal year | a company's own year of account, which need not end in December |
| Accrual | income or cost counted when it is earned or owed, not when the cash moves |
| Free cash flow | cash from operations less spending on long-lived assets; no uniform definition |
| Real | adjusted for the change of prices, so that years can be compared |
| Chained dollars | a way of making real figures in which the parts do not add up to the total |
| Seasonally adjusted | with the usual pattern of the calendar year taken out |
| Adjusted price | a past price restated so that splits and dividends do not show as jumps |
| Delisted | no longer traded on an exchange, for example after a failure or a takeover |
| Revision; vintage | a published figure is later changed; a vintage is the series as it stood on one date |
| Percent of GDP | a debt or a flow divided by the yearly output of the economy |

## 10. Decisions for the student

Nothing below is decided. The order is that of the plan's stage 3; the AI recommends none of the options.

**Added 2026-11-25, 16:02:** the student ruled on these points between 15:31 and 15:42 (decision record, entries 61 to 64). The rulings and what the AI found on them are in `Rulings on measures and what followed.md`. That document also corrects one statement of section 7 here: the three broad spending categories exist "from 2007 only" in chained dollars, while their quantity indexes begin in 1959.

1. **What makes a measure "appropriate".** Options from the plan: defined by a standard; measures what is meant; robust to the changes of section 6; available for the chosen companies and years; public on a recorded date; comparable across industries and countries; few enough for the amount of data.
2. **Measures to add or strike**, among them the measures of the Gemini report that are named but not defined here (end of 2.2).
3. **The open points of your eight guesses** (section 7, last column).
4. **Alpha Vantage.** Whether you want its trial at all now that Tiingo answered; if so, you would run it, since its key goes into the address.
5. **Companies before 2010.** Tiingo's free list has almost none that ended before 2010. Whether that limit is acceptable is tied to your choice of holding periods.
6. **The link to jurisdictions** (section 5): whether the SEC's notes files should be examined for revenue by geography. One file can be 810 MB, and the disk has about 7.7 GB free.
7. **A contact text for the SEC**, so that the counts of 2.1 can be repeated by script and no longer rest on a reading in the browser.

## 11. What was not done

- No relation between any measure and any price was computed.
- The papers behind gross profitability, accruals and cash-based operating profitability were not read; no finding of any paper is reported here.
- Terms of use of the World Bank, the BIS, FRED and the IMF were not read. Tiingo's free plan is for "Internal Use Only" (S022, C); whether numbers derived from its prices may be published in a writeup was not established.
- The SEC counts and the FRED and IMF readings were made in the browser and copied by the AI; a copying error in them would not be caught by the check script, except where the document's table is compared with the saved reading.
- Finer spending categories, wages outside the U.S., vintages of economy series, industry codes, and company facts such as bankruptcies were not searched.

## 12. Where this catalogue is overtaken by later rulings (added by the AI at 22:28 on 2026-11-25; decision record, entries 227 and 228)

Sections 1 to 11 were written at 15:03 and are left as written, apart from the note in section 10 and section 2.3. The student ruled on measures many times afterwards. This section lists every statement above that no longer holds and says where the ruling in force is written. It changes no number above and adds no measure.

**Where rulings on measures are written (five places):** `Rulings on measures and what followed.md` (rulings up to 17:32); `Stage 5 report.md`, sections 1, 9, 10 and 12 (holding periods, the two price outcomes, the lock, the dollar baseline); `Banks and insurers.md`, sections 5 to 10 (separate columns, bank and insurer measures); `Coverage and spreads.md`, section 1 (the ten company items); this file, section 2.3 (profit); `Work in progress.md`, section 3 (disclosures off the balance sheet).

| Statement above | What holds now | Where |
|---|---|---|
| Section 1, last row; section 5, first row; section 10, point 6: revenue by geography "not established", "not downloaded" | Verified in one notes file and dropped as a measure. A company gets the indicators of its country of listing or reporting | `Rulings on measures and what followed.md`, sections 24 and 26 |
| Section 2.1, row `ResearchAndDevelopmentExpense` | Research spending is dropped as a measure | the same, section 23 |
| Section 2.2, last paragraph: seven measures of the Gemini report "not defined here" | All seven are dropped | the same, sections 22 and 31 |
| Section 2.2, last paragraph: banks and insurers, "none is defined here" | Defined from sources and kept as separate columns | `Banks and insurers.md`, sections 8 to 10 |
| Section 2.2, rows "Free cash flow after pay in shares" and "Buybacks against pay in shares" | The ruling in force names two measures: the share-pay expense, and all buyback cash as one measure of total cost. No ruling strikes the two built rows ("Strike none, add none") | `Rulings on measures and what followed.md`, sections 14 and 27 |
| Section 2.2, row "Obligations off the balance sheet": other tags "not looked up" | Looked up: tags sorted into families, on both the cost and the revenue side; how they enter a measure is the student's to decide | `Work in progress.md`, section 3; `Processed data/Commitments/commitment tags.tsv` |
| Section 2.2 as a whole | The ten company items that are columns for all companies are named by a later ruling | `Coverage and spreads.md`, section 1 |
| Section 3.1 `GFDEGDQ188S`; section 3.2 `GC.DOD.TOTL.GD.ZS`; section 3.4 `CG_DEBT_GDP`; section 7, first row | Central-government debt is no longer a measure. Whole-government gross debt only, from the BIS and from the IMF (`GGXWDG_NGDP`) as two columns that are never combined | `Rulings on measures and what followed.md`, sections 13 and 30 |
| Section 3.1 and section 7, wages: the CPI-adjusted median `LES1252881600Q` | Median and mean are both kept; the price index is the PCE index, applied to the nominal medians `LEU0252881500Q` and `LEU0262881500Q`. Nothing was computed | the same, section 17 |
| Section 3.1 and section 7, spending: three broad categories, "from 2007 only" | Monthly tables by type of product and by function are on disk; the quantity indexes begin in 1959 | the same, sections 7 and 18 |
| Section 7, household income: "no series of that name found" outside the U.S. | Series found at Eurostat and the OECD for Europe and some OECD members; no values downloaded | the same, sections 6 and 16 |
| Section 4.1, last paragraph; section 10, point 4: Alpha Vantage "not tried" | Tried, with the key in the address as the student permitted for that case | the same, section 9 |
| Section 4.2, row "Price change, raw" | Two outcomes are scored, each on its own: the price change and the price change with dividends. The first needs a price adjusted for splits only; the formula of the row, on the quoted price, would show a share split as a fall. Not computed | `Stage 5 report.md`, section 10 |
| Section 5, rows "Industry" and "Country of the head office": "not looked up" | Both are in the list of companies (industry code and division; country of the business address) | `Processed data/Company list/companies.tsv` |
| Section 8: a window of "about 15 years" | The study starts in 2010; the window is January 2010 to October 2026, 202 months | `Stage 5 report.md`, sections 1 and 9 |
| Section 10, point 7: a contact text for the SEC | Given by the student; SEC counts are fetched by script | decision record, entry 64 |
| Section 10, first line: "Nothing below is decided" | Points 1 to 7 are ruled; what is open now is in the decision record, section 5 | `AI use and decision record.md`, section 5 |
| Section 11, last point: industry codes "not searched" | Industry codes are in the list of companies | `Processed data/Company list/companies.tsv` |
| Section 2.3: values of the text search | The text search records whether a row with a bottom line stands in a report; it holds no profit value | decision record, entry 226 |
| Section 2.1, the counts of filers per tag (added 23:30) | Each count is for one exact tag. A company that states the item under another tag is not in it, so a count is not the number of companies that disclose the item (the most common revenue tag alone holds the word "Tax" in its name and has two sister tags). Counts per company over every tag of an item | `Essential items by company.md`, sections 1 and 2 |
| Section 2.2, row "Free cash flow" and section 7, fourth row: capital expenditure (added 23:30) | The student ruled: a missing capital expenditure is set to zero only where the company has legitimately no long-lived physical assets; companies with a doubtful zero are removed. Being carried out | decision record, entries 234 and 239; `Work in progress.md`, section 2.4 |
| Revenue (added 23:30) | The student ruled: a company with no revenue that can be found or worked out, and no legitimate reason for it, is removed; a company before its first sale is kept. Being carried out | decision record, entries 238, 240, 242 |
| Where the values of company items come from (added 07:30 on 2026-11-26) | Three sources in this order: tagged facts (S064); the SEC statement files with lines classed by their label (S053; `Processed data/Statement files joined/`); for companies in neither, picks from the text of one report (`Values from report text.md`), which are pattern-based and not checked values. A search method for whole reports is being developed on the student's order | section 13 below; decision record, entries 246, 251, 252, 258, 261 |

## 13. The measures chosen so far, in one list (added by the AI at 07:30 on 2026-11-26 on the student's order of about 07:29, decision record, entry 263)

**What this section is.** One list of the measures and items that the student's rulings have kept, with the definition in force and where it is written. It repeats rulings; it decides nothing and adds no measure. Where it and an older section disagree, this section and section 12 hold. No measure has been related to a share price, and the table of companies and measures has not been built. The AI will keep this section current: a later ruling changes the row and gets a line under "Changes to this section".

### 13.1 Frame of the study

| Point | In force | Where |
|---|---|---|
| Goal (the student's words) | "model or simulate the relationships and interactions between the share price or stock price of a publicly traded company and the underlying fundamental drivers of share price: company profitability and economic conditions." | decision record, section 2 |
| Question forms | "How much" (size of the price change over H months, as a distribution); "Price per profit"; "Strategy contest" | decision record, entry 15 |
| Window | January 2010 to December 2025, 192 months (the student's order of 13:06 on 2026-11-26, decision record, entry 308); price information and disclosures are looked for only about periods up to 2025, and a disclosure made in 2026 about 2025 counts. Superseded: January 2010 to October 2026, 202 months | `Stage 5 report.md`, sections 1 and 9 (still state the superseded window) |
| Holding periods | 1 month to 5 years | `Stage 5 report.md`, section 9 |
| Outcome on the price side | two outcomes, each scored on its own: the price change, and the price change with dividends | `Stage 5 report.md`, section 10; section 4.2 above |
| Span of company flows | both one fiscal year and the last four quarters | `Rulings on measures and what followed.md`, section 1 (entry 62) |

### 13.2 Company items: columns for all companies

The ten items (ruling of 19:38 on 2026-11-25, `Coverage and spreads.md`, section 1):

| Item | Definition in force | Raw items and tags | State of the values |
|---|---|---|---|
| Net income (profit) | "Define profit for a period as profits after all deductions for the period are applied." The AI's reading: the bottom line of the income statement; where several, the one attributable to the owners | section 2.3; nine methods in `General tools/find_company_profit.py` | `Processed data/Company profit/`; companies without it are on the list of companies left out |
| Total assets | the balance-sheet total | section 2.1; families of tags in `General tools/find_essential_items.py` | `Processed data/Essential items/`, `Processed data/Statement files joined/` |
| Equity | total equity of the balance sheet | the same | the same |
| Cash from operations | net cash from operating activities; where a statement shows a line for continuing operations and a total including discontinued operations, the total including discontinued operations (the student's ruling of 2026-11-26, decision record, entry 302) | the same | the same |
| Share pay | the share-based pay expense of the period | section 2.1; `Rulings on measures and what followed.md`, sections 3 and 14 | counted, not built into a table |
| Buybacks | all cash paid to buy back shares, as one measure of total cost | the same | counted, not built into a table |
| Capital expenditure | cash paid for long-lived physical assets. A missing value stays an empty cell: the student's ruling of 2026-12-02 (decision record, entry 533) supersedes the zero rule that stood here until then ("A missing value is set to zero only where the company has legitimately no such assets; a doubtful zero puts the company on the list of companies left out"). Whether a company shows such assets in any filing stands in a column beside the empty cell | decision record, entries 234 and 239; the zero rule superseded by entry 533 | `Processed data/Essential items/physical assets and capital expenditure by company.tsv`; the zero rule was never applied |
| Purchase obligations off the balance sheet | commitments disclosed outside the balance sheet; how they enter a measure is the student's to decide | `Processed data/Commitments/commitment tags.tsv`; `Work in progress.md`, section 3 | tags sorted into families; no values table |
| Lease liabilities | lease liabilities of the balance sheet (from 2019) and lease commitments before | section 2.1 and section 6 | counted, not built into a table |
| Number of shares | shares outstanding; with a price it gives market value, which "Price per profit" needs | section 2.1 | `Processed data/Essential items/` |

Further items that rulings use without making them one of the ten:

| Item | Use | Where |
|---|---|---|
| Revenue | a company with no revenue that can be found or worked out, and no legitimate reason, goes on the list of companies left out; a company before its first sale is kept. For banks, lenders, insurers, funds, trusts and similar businesses a missing line of total revenue is a legitimate missing item: the company is kept and no revenue is worked out from other lines (ruling of 15:27 on 2026-11-26) | decision record, entries 238, 240, 242 and 344; `Processed data/Essential items/revenue by company.tsv` |
| Physical assets | evidence for the rule on capital expenditure | decision record, entry 234 |
| Free cash flow | cash from operations less capital expenditure (the SEC's description, S031); stays in for banks and insurers too | section 2.2; `Banks and insurers.md`, section 6 |
| Total liabilities | a measure since 2026-12-01: “Total liabilities should be included as a measure since it affects companies' profitability ratings.” Where the report tags no total, stage 6 calculates it (current plus non-current liabilities, or total assets less total equity) and marks it as calculated; the AI's rule | decision record, entries 470 and 474; register row H03 |
| Current liabilities | a measure since 2026-12-01, where tagged: “If possible, include short term and long-term liabilities in the list of measures for businesses and companies.” A missing value is flagged | decision record, entry 474; register row C17 |
| Non-current liabilities | a measure since 2026-12-01; where the report tags none, total liabilities less current liabilities, marked as calculated (the AI's rule); a missing value is flagged | decision record, entry 474; register row C18 |
| Current liabilities from the lines of the balance sheet | a measure since 2026-12-01 (proposal 2): for a row whose report tags current assets but no total of current liabilities, from the lines of its balance sheet in the SEC's financial statement data sets: the balance sheet's own line of total current liabilities; else total liabilities where every liability line is marked current; else the lines marked current, summed (a lower bound). The kind stands beside each value; never in C17 (the AI's rules) | decision record, entries 482, 490 and 493; register row C19 |

Columns built from items that every company has (`Banks and insurers.md`, section 10): return on assets, return on equity, and equity against total assets, each at the value of the year's end.

**Since 2026-12-01 (decision record, entries 470 and 474):** commitments off the balance sheet count in every family (“All off-balance-sheet items should be counted.”). A value that a report states in another currency than its row's is converted into the row's currency through the U.S. dollar, at the BIS's rates by the month (`General tools/exchange_rates.py`). Every money level of the company table also stands in U.S. dollars, the one universal unit, in a column whose name ends in "_usd". A value that cannot be converted is left out of its row and flagged; its company stays. A missing value is an empty cell, never a zero; the columns missing, values_calculated, values_not_convertible and levels_without_a_dollar_value of the company table say which values are absent, calculated or not convertible, and `General tools/data_loader.py` reads an empty cell as None with a mask (`Data collection pipeline.md`, section 11).

### 13.3 Banks and lenders, and insurers: separate columns

Ruling of 19:45 and 19:51 on 2026-11-25 (`Banks and insurers.md`, sections 8 and 10; definitions in its section 9 from the FDIC's glossary, S062, and the NAIC's glossary, S063).

| Column | Built from | Remark |
|---|---|---|
| Efficiency ratio (banks) | non-interest expense / (net interest income + non-interest income) | without the amortization of intangibles |
| Net interest income against total assets (banks) | net interest income / total assets | not the net interest margin |
| Deposits against total assets (banks) | deposits / total assets | |
| Liabilities due on demand or within a year, approximated (banks) | deposits less time deposits, plus time deposits due within a year, plus short-term borrowings, plus long-term debt due within a year | the AI's construction (option F, decision record, entry 479) for a balance sheet without a current section; never in current liabilities; a measure of its own since the student's permission of entry 490 |
| Liabilities due after a year, approximated (banks) | total liabilities less the line above | the same; never in non-current liabilities |
| Claims against premiums (insurers) | claims and benefits to policyholders / premiums earned | means different things for life and for property insurers |

Banks, insurers and other finance companies whose own items are incomplete: by the student's ruling they are reported to the student and nothing is done to them (the AI has this ruling from its working summary and did not find its entry number again when writing this section; `Banks and insurers.md` is the place to check).

### 13.4 The economy of a jurisdiction

| Measure | In force | Series or source | Where |
|---|---|---|---|
| Government debt | whole-government gross debt as a share of GDP, from the BIS and from the IMF as two columns that are never combined; central-government debt is no measure | BIS (42 countries, quarterly); IMF `GGXWDG_NGDP` (194 countries, yearly) | `Rulings on measures and what followed.md`, sections 13 and 30 |
| Private debt | all three definitions kept, each with its source's definition | BIS credit to the private non-financial sector; IMF `PVD_LS`; World Bank `FS.AST.PRVT.GD.ZS` | the same, section 4 |
| Real disposable personal income (United States) | kept as in the catalogue | `DSPIC96`, `A229RX0` | section 3.1 and section 7 |
| Household income outside the United States | series for Europe and OECD members, as wide as possible; no values downloaded | Eurostat, OECD | `Rulings on measures and what followed.md`, sections 6 and 16 |
| Private GDP generation | all three U.S. candidates kept for now | section 3.1 | the same, section 1 (entry 63) |
| Real consumer spending by category | monthly tables by type of product and by function | BEA monthly file | the same, sections 7 and 18 |
| Real wages | median and mean both kept; the price index is the PCE index, applied to the nominal medians | `LEU0252881500Q`, `LEU0262881500Q`; PCE price index | the same, section 17 |
| Link from a company to a jurisdiction | a company gets the indicators of its country of listing or reporting | `Processed data/Company list/companies.tsv` | the same, sections 24 and 26 |

### 13.5 Dropped, kept here so that nobody takes them up again by mistake

| Measure | Ruling | Where |
|---|---|---|
| The seven measures of the Gemini report (among them return on invested capital and the change in earnings per share) | dropped | `Rulings on measures and what followed.md`, sections 22 and 31; decision record, entries 87 and 107 |
| Research spending | dropped | the same, section 23 |
| Revenue by geography | dropped as a measure | the same, sections 24 and 26 |
| Central-government debt | no measure | the same, section 13 |

### 13.6 Where definitions come from: pointers

| Kind of definition | Source (key in `SOURCES.md`) |
|---|---|
| Accounting tags: labels and descriptions of the US-GAAP taxonomy as the SEC's interfaces deliver them | S029, S051 (company-concept interface); S006 (what the interfaces hold); S064 (bulk file of all tagged facts) |
| Statement lines by label | S053 (Financial Statement Data Sets; its fields are described in S003) |
| Free cash flow | S031 (SEC, Non-GAAP Financial Measures, Question 102.07) |
| Bank measures | S062 (FDIC, QBP Notes to Users) |
| Insurer measures | S063 (NAIC, Glossary of Insurance Terms) |
| World Bank indicators | S033; BIS credit and debt: S034, S041; IMF indicators: S040 |
| U.S. series pages (wages, spending) | S007 to S010, S042 |
| Tags of commitments off the balance sheet, sorted into families | `Processed data/Commitments/commitment tags.tsv` |
| Which company falls under which rule | `Processed data/Essential items/states by company.tsv`, `Processed data/Statement files joined/states by company.tsv`, `Processed data/Essential items/companies left out (list only, nothing was cut).tsv` |

### 13.7 Open on measures (the student's to decide)

How commitments enter a measure; whether insurers are cut into life and property; whether the table of companies and measures is built; which of the two government-debt columns stays after modelling attempts. The full list of open decisions is in `AI use and decision record.md`, section 5.

### 13.8 Changes to this section

- 2026-11-26, 07:30: written.
- 2026-11-26, 09:20: sections 13.9 to 13.11 added on the student's order to consolidate the measures and their definitions (decision record, entry 296). No ruling was changed and no measure was added to those in use.
- 2026-11-26, 13:06: row "Window" of 13.1: end of the window moved from October 2026 to December 2025 (192 months) on the student's order (decision record, entries 308 and 309). Sections 2 to 4 above and the lines of the table of section 8 that state 202 months were not changed and are superseded on this point.
- 2026-11-26, 15:27: row "Revenue" of 13.2: a missing line of total revenue of a bank, lender, insurer, fund, trust or similar business is a legitimate missing item; the company is kept and no revenue is worked out from other lines (the student's ruling, decision record, entry 344). Register row C11 changed in step.
- 2026-11-26, 10:46: row "Cash from operations" of 13.2: the total including discontinued operations is meant where both lines are shown (the student's ruling, decision record, entry 302).
- 2026-12-01, 13:18 (Claude Opus 5.5): rows "Total liabilities", "Current liabilities" and "Non-current liabilities" added to 13.2, and the paragraph on one universal unit and the flags of missing values (the student's ruling of 08:46 and answers of 12:47 and 12:48, decision record, entries 470 and 474). Register rows H03 (from "helper, no measure" to "in use"), C17 and C18 changed or added in step, and row C08.
- 2026-12-01, 21:09 (Claude Opus 5.5): rows "Liabilities due on demand or within a year, approximated (banks)" and "Liabilities due after a year, approximated (banks)" added to 13.3, at the student's permission to rename the measures (decision record, entry 490). Register rows B04 and B05 added in step; rows C17 and C18 point to them. Until then the approximated split of banks stood as two columns of its own inside rows C17 and C18 (decision record, entry 479).
- 2026-12-01, 21:36 (Claude Opus 5.5): no measure changed. Register rows C02, C03, H03, C17 and C18 now say that a value placed from report text may come from the column of the row's own year (the student's answer of entry 490: "Only do it for files that are already on disk"); 8 trusts whose placed equity was below a thousandth of total assets left the companies under rule R8 (the same entry: "Exclude these extremes.").
- 2026-12-01, 22:34 (Claude Opus 5.5): row "Current liabilities from the lines of the balance sheet" added to 13.2 at the student's order to build proposal 2 if it costs no more than programs and their runs (decision record, entry 493). Register row C19 added in step.
- 2026-12-02, 17:30 (Claude Fable 5.2): row "Capital expenditure" of 13.2: the zero rule is superseded; a missing value stays an empty cell (the student's ruling of 16:37:43, decision record, entry 533). In 13.7 the open point "whether a missing value is read as zero for items other than capital expenditure" is settled by the same ruling: no zero is put in for any item. Section 13.13 added: the forms of the measures adjusted for non-material changes (the student's authorization of the same message). No measure was added, dropped or redefined; register rows of 32 measures now name their forms, and row C07 the superseded rule.

### 13.9 The register: one row per measure, readable by a program (added 09:20 on 2026-11-26)

`Measures register.tsv` is the one list of every measure and item of the project: those in use, the items a rule uses, the helper items the readers extract, the measures the catalogue defines but no ruling has kept or dropped, and those dropped. Each row gives the definition, what it is built from, the ruling, the source of the definition, the program that reads or builds it, where its values are on disk (or that none are built), and how it is used. `Measures register (readable view).md` is the same content as a page to read, written by `Checks/check_measures_register.py --write-view`. That program also checks the register: every path exists, every source key and entry number is real, and every measure of sections 13.2 to 13.5 has a row. When a ruling changes a measure, the row of section 13 and the row of the register are both changed, and the check is run.

Columns built from the common items, named here in full so that the register can point at them: Return on assets (net income / total assets); Return on equity (net income / equity); Equity against total assets (equity / total assets); each with the balance-sheet values of the year's end (`Banks and insurers.md`, section 10).

### 13.10 Defined in this catalogue, neither kept nor dropped by a ruling (added 09:20 on 2026-11-26)

The student ruled "strike none, add none" (`Rulings on measures and what followed.md`, section 27). These measures are defined in sections 2.2 and 4.2 and no ruling names them as kept or as dropped; they are NOT in use, and whether they are is the student's to decide. They carry the status "defined, not ruled on" in the register.

| Measure | Defined in | Register id |
|---|---|---|
| Gross profit; gross margin; operating margin; net margin | section 2.2 | N01 to N04 |
| Gross profitability; accruals (both named by the Gemini report, neither among its seven dropped measures) | section 2.2 | N05, N09 |
| Free cash flow after pay in shares; buybacks against pay in shares (the two readings of the student's fourth guess; section 12: no ruling strikes them) | section 2.2 | N06, N07 |
| Paid out to owners; dividends | section 2.2; raw item of section 2.1 | N08, N13 |
| Earnings per share as a level (its change is dropped, section 13.5) | section 2.2 | N10 |
| Debt and its cost (long-term debt, interest expense); operating income | section 2.2; raw items of section 2.1 | N11, N12 |
| Market value; price per profit on free cash flow; price per profit on cash from operations (the question form "Price per profit" is in force; which profit stands under the price is not ruled) | section 4.2 | P03 to P05 |

### 13.11 Helper items that the readers extract and that are no measures (added 09:20 on 2026-11-26)

Total liabilities and equity (the closing total of the balance sheet), total liabilities, and interest or investment income are read from statement files and report text. No ruling makes them measures. **Changed on 2026-12-01:** total liabilities (H03) is a measure since the student's ruling of entry 470; it is listed in 13.2. They serve to find the balance sheet, to deduce total assets or equity where those are not tagged, and as evidence beside revenue. Register ids H01 to H03. How values are read from report text, and how well: `Values from report text.md`; the work on a second reader and its tests: `Work in progress.md`, section 2.8. Counts per company and item: `Essential items by company.md`.

### 13.12 Quantities that steer the collection and are no measures (added 10:55 on 2026-11-30)

Two small models of the AI steer the data collection: one judged what leaving out tiers of home economies loses (2026-11-27), the other orders the price queue. Their quantities are not measures of the project: no ruling names them, the register has no row for them, and no table of measures holds them. They are listed here so that nobody takes them for measures.

| Quantity | What it is | Where it is computed |
|---|---|---|
| Percent of an economy's companies whose profit rose, by year | the outcome of the model of 2026-11-27; built from C01 (net income) of two fiscal years in a row | `Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/scope_of_collection.py`, function profit_cells |
| O1, O2: a company's share of fiscal years with a profit above zero; its share of year pairs in which profit rose | the outcomes behind the weights of the price queue; built from C01 | `General tools/price_collection.py`, function profit_outcomes |
| O3: a company's share of calendar years in which its adjusted price at the year's end rose | third outcome behind the queue's weights, used from 200 training companies with prices on; built from the adjusted month-end prices behind P02 | `General tools/price_collection.py`, function price_outcome |
| GDP growth by year (World Bank indicator NY.GDP.MKTP.KD.ZG) | the economy measure in the model of 2026-11-27; it is none of E01 to E08 | `General tools/economy_files.py` |
| T2, V1, the information on a slope, the share of an outcome's variance between the levels of a feature, rho, the effective count, the function F | quantities of the two models | the two programs above and `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/ablation_by_tier.py` |

Equations, definitions, the file behind each term and the assumptions: `Ad hoc/2026-11-30 Models behind the information estimates/description (written by the AI, 2026-11-30).md`. The choices are the AI's; the student has not ruled on them (decision record, entry 423 and the entries that the description names in its section 11; the section was numbered 9 until the description was widened in the afternoon of 2026-11-30).

**Added 12:04 on 2026-11-30 (decision record, entry 430).** The AI's draft of options for a rule that weighs what a company adds uses further quantities that are no measures either: the median over a company's fiscal years 2010 to 2025 of C14 (return on assets), of C16 (equity against total assets) and of C13 divided by C02 (free cash flow against total assets), with their fifths and percentile scores among the served training-side companies; the yearly change of the logarithm of the adjusted year-end price and its sign; the share of that sign's variance that lies between companies; and a "volume for a price outcome" built from that share. They are computed in `Ad hoc/2026-11-30 Options for a coverage rule that weighs what a company adds/options_for_coverage.py` and explained in the note beside it, section 2.

**Added 13:47 on 2026-11-30 (decision record, entry 435).** The keyed draw of `General tools/price_draw.py` uses quantities that are no measures either: the band of a company's fiscal years with profit beside a listed price; the fifths of the medians of C14 (return on assets), C15 (return on equity), C16 (equity against total assets) and of C13 divided by C02 (free cash flow against total assets); the information in bits and the loss of a set of companies; the leverage and the chance of a company; its keyed fraction and its place. They are defined at the head of that tool and in `Ad hoc/2026-11-30 Keyed draw for the last price fetch/note (written by the AI, 2026-11-30).md`, section 2.

**Added in the afternoon of 2026-11-30 (decision record, entry 441).** All quantities of this section and of its two additions are now explained in one place, with their equations, the file behind each term, their assumptions and one meaning for each word: `Ad hoc/2026-11-30 Models behind the information estimates/description (written by the AI, 2026-11-30).md` (sections 3 and 4 for the two models, section 6 for the volume for a price outcome and the percentile rank, section 7 for the keyed draw). That document calls the percentile score a percentile rank, because the student's rule keeps "score" for a log10 likelihood.

### 13.13 Forms of the measures adjusted for non-material changes (added 17:30 on 2026-12-02 by Claude Fable 5.2; decision record, entries 533 and 534)

**What this section is.** A list of the forms that stage 16 of the pipeline writes beside the measures. A form is another way of writing a measure that is in use: it adds no measure and changes no definition. Every rule of a form is the AI's; the student authorized the stage and has not ruled on its rules. The forms stand in two tables of their own, `Processed data/Non-material changes/company measures adjusted for non-material changes.tsv` (joined to the company table by company_number and fiscal_year_end) and `Processed data/Non-material changes/economy measures with their periods and changes.tsv` (one row for each row of the economy table). A cell is empty where its form cannot be built, and a state column says why; no zero stands for a value that was not found.

| Form | For which measures | What it takes out | How it is built |
|---|---|---|---|
| A level in U.S. dollars at the exchange rate and the consumer prices of the base year | every money level of the company table (C01 to C09, C11 to C13, C17 to C19, H03, B04, B05 and the items of the bank and insurer ratios) | movements of exchange rates; inflation; for a flow also the length of the fiscal year | value / mean exchange rate of the base year x price index of the base year / price index of the value's month or months, with the index of the area that issues the currency; a flow x 365 / days of its period |
| A ratio per 365 days | C14, C15, B02 (a flow over a balance) | the length of the fiscal year | ratio x 365 / days of the flow's period |
| The change from the year before inside one report, nominal and real | C01 to C07, C11, C12, H03, C17, C18 and four items of banks and insurers | restatements; switches of tags, of the reporting currency and of accounting standards; an accounting rule that the company applied to both years of the report | (this year - the year before) / abs(the year before), both as the row's own annual report states them under one tag; flows per day; the real change puts the year before at the consumer prices of this year |
| Totals without leases | H03, C02, C17, C18, C14, C16 | the lease rule of 2019 | under the rule, less the lease liability and the right-of-use asset that the row's report tags; before it, as reported |
| State of the operating lease liability | C09 | the lease rule of 2019, from the other side | stated, absent because the row lies before the rule, or unknown; nothing is estimated. Until 2026-12-02 at 21:14 this row was "Total liabilities with operating leases", which rested on an estimate of the liability; the student ordered estimates out (decision record, entry 559) |
| Cash from operations and free cash flow on the basis before the lease rule | C04, C13 | the move of lease repayments to the financing cash flows under international standards | under international standards and the rule, less the tagged payments of lease liabilities among the financing cash flows |
| Share counts on the basis of a later report | C10 (five counts) | share splits and stock dividends; changes of the scale in which a count is tagged | count x the product of the ratios by which later reports restate the count of the year before |
| The state of a row against an accounting rule | seven rules (leases, revenue, equity investments at fair value, expected credit losses, IFRS 9, IFRS 17, long-duration insurance contracts) | nothing: a flag | the row's fiscal year end against the company's first annual report with the tags of the rule |
| Flags | every row | nothing: flags | a new reporting currency; other accounting standards; another tag or method; a fiscal year that does not end a year after the row before; figures of the year before restated in this report; an interpolated month of a price index; for B04, the parts of its sum that were not found |
| The period, the kind and the change of an economy value | E01 to E07 and the series kept beside them | the unit, the currency, the scale and the reference year of a series (in the change); a wrong time window (in the days) | first and last day of the period; for a level or an index the relative change from a year before, for a share of GDP or a rate the difference in percentage points; for a series at current prices also the real change |

What these forms cannot do, and why, is section 20.4 of `Data collection pipeline.md`.
