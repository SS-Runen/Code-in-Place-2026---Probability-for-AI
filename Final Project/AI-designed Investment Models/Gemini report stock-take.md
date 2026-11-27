# Gemini report stock-take

Variant "Evaluation of AI-designed Investment Models". Written by the AI (Claude Fable 5.2) on 2026-11-25 (stage 1 of the approved plan). It lists what the report of Gemini Deep Research names: data sources, measures, series codes and references. The report is source S001 in `SOURCES.md`; the student ran Gemini and brought the PDF (decision record, entry 7).

**How to read this file.**

- Everything here is what the report **says**. It carries mark **G** (named in the Gemini report, not checked) unless a line says **C** (the AI read the provider's own page on 2026-11-25; the page is named by its key in `SOURCES.md`).
- A number followed by an id in square brackets, such as 66 [G3], is computed by `Checks/check_gemini_stock_take.py`, which prints the same id.
- Page numbers are pages of the PDF. The text copy for searching is `Source search/texts/Gemini Deep Research Report (text copy).txt`.
- Nothing of the report's strategy is adopted. The student directs the analysis (decision record, entry 34).

## 1. The file

- `Gemini Deep Research Report.pdf`: 14 [G1] pages, 375,698 [G2] bytes, SHA-256 begins `bc968f51`, saved 2026-11-25 10:53. The download gate's screening finds no JavaScript and no embedded file in it.
- Title on page 1: "Quantitative Valuation, Fundamental Durability, and Verified Public Data Architecture (1-Month to 5-Year Horizons)".
- It is a second report: page 1 speaks of "earlier drafts" and page 6 of "the first report". Neither is on disk, and the student's prompts are not either.

## 2. Page map

| Pages | Part of the report |
|---|---|
| 1 | Two summary findings; Part I begins; 1. Source Provenance Audit |
| 2 to 3 | 2. Signal Decay, Rebalance Cadence, and Execution Drag (with a table by horizon) |
| 3 to 4 | 3. Cash-Flow Valuation, Profit Factors, and Contrarian Checks (formulas; accruals; cash-based operating profitability) |
| 4 to 5 | 4. Macroeconomic Regimes, Factor Timing, and Signal Filtering |
| 5 to 6 | 5. Machine Learning Constraints, Multiple Testing, and Validation Failures |
| 6 to 7 | Part II; 1. Corporate Fundamentals and Entity Linkage |
| 7 | 2. Equity Prices and Delisted Entities |
| 7 to 8 | 3. Macroeconomic, Labor, Commodity, and Benchmark Feeds |
| 8 to 10 | 4. Consolidated Appropriateness & Integration Matrix |
| 10 | End-to-End Implementation Checklist |
| 10 to 14 | Works cited |

## 3. Data sources that the report names

29 [G10] sources by the AI's count; a source with several products (the SEC, the BIS) is counted once per product that the report treats on its own.

| # | Source | Data kind | What the report says about it | Page | Checked by the AI |
|---|---|---|---|---|---|
| 1 | SEC, Financial Statement and Notes Data Sets | company statements with notes | 2009 to October 2026; eight tables; monthly files joined into quarterly ones after a year; hold segment data and note details | 6 | C (S004): January 2009 to October 2026; monthly, joined into quarterly after a year. The eight tables and the note details: not checked |
| 2 | SEC, Financial Statement Data Sets | company statements | January 2009 to September 2026; face financials; segments added to the numbers table | 6 | C (S003): same dates; a field for segments was added in December 2024 |
| 3 | SEC, `data.sec.gov` interfaces (company facts, frames) | company statements | JSON interfaces; a User-Agent and at most 10 requests a second are required | 6 | C (S002, S006): 10 requests a second; a declared User-Agent is asked for; no key needed. Only facts that apply to the whole company (the report does not say this) |
| 4 | SimFin | company statements, prices | free tier: 5 years, delayed, 500 credits a month; paid from $35 a month for 15 years, $71 for 20 or more | 6 to 7 | not checked |
| 5 | ESEF filings at `filings.xbrl.org` | company statements, Europe and UK | free; mandatory reporting only from financial years 2020 or 2021 | 7 | not checked |
| 6 | GLEIF Golden Copy | company identity and ownership | 3,502,723 identity records; 493,659 ownership records; updated three times a day | 7 | not checked |
| 7 | OpenFIGI, version 3 | identifiers of securities | free with a free key; version 2 was retired in June 2026 | 7 | not checked |
| 8 | Stooq | share prices | completeness for delisted companies and adjustments not verified | 7 | not checked |
| 9 | SEC, Market Structure Data Sets | market statistics | statistics for 4,800 or more securities, not daily prices | 7 | not checked |
| 10 | Massive (formerly Polygon.io), free plan | share prices | history capped at 2 years; $199 a month for 20 or more years | 7 | not checked |
| 11 | Alpha Vantage, free tier | share prices | 25 requests a day | 7 | not checked |
| 12 | Tiingo, free tier | share prices | 500 different symbols a month, internal use only; some delisted companies without prices | 7 | not checked |
| 13 | EODHD, paid | share prices including delisted companies | from $19.99 a month; 26,000 or more delisted U.S. symbols, mostly from January 2000 | 7 | not checked |
| 14 | Nasdaq Data Link, premium tables | delisting returns | for cross-checks | 7 | not checked |
| 15 | CRSP | share prices | named as an institutional feed for cross-checks | 7 | not checked |
| 16 | Norgate | share prices | named as a feed for cross-checks | 7 | not checked |
| 17 | FRED and ALFRED | economy series, with earlier versions | eight series codes (section 5); one series' versions begin only on 2014-09-18; one begins in the first quarter of 2005 | 7 to 8 | C (S007 to S010): four of the eight codes and what they measure. The two dates: not checked |
| 18 | Federal Reserve, Z.1 | financial accounts | bulk files | 7 | not checked |
| 19 | BIS, total credit and credit-to-GDP gaps | debt of companies, households and government | quarterly; with gaps and debt service ratios | 8 | not checked |
| 20 | World Bank, World Development Indicators | economy series, many countries | for controls across countries | 8 | not checked |
| 21 | IMF, DataMapper and SDMX | economy series, many countries | for controls across countries | 8 | not checked |
| 22 | OECD, SDMX | economy series, many countries | 60 downloads an hour; no access through a VPN | 8 | not checked |
| 23 | BLS, Quarterly Census of Employment and Wages | jobs and wages by industry and place | more than 95% of U.S. jobs; published within 6 months; some cells withheld | 8 | not checked |
| 24 | U.S. Census, County Business Patterns and industry-code concordances | businesses by industry and place; code tables | mappings between the two industry codings are many-to-many | 8 | not checked |
| 25 | BLS, Current Employment Statistics and JOLTS | jobs, earnings, openings | "only partially verified" by the report itself | 8 | not checked |
| 26 | World Bank, commodity price sheet | commodity prices | monthly from 1960, in nominal dollars | 8 | not checked |
| 27 | IMF, primary commodity prices and terms of trade | commodity prices | named with the sheet above | 8 | not checked |
| 28 | U.S. EIA, open data interface version 2 | energy data | free key; 5,000 rows a request | 8 | not checked |
| 29 | Kenneth R. French data library | returns of groups of shares | July 1963 to September 2026; developed markets daily from July 1990 | 8 | not checked |

**One difference between the report and what the AI read.** The report speaks of a panel of 17 years (204 months, 2009 to 2026) of tagged SEC statements (pages 1 and 5). The SEC's quarterly files are 13.22 KB for 2009 Q1 and 14.31 MB for 2011 Q2, against 55.26 MB for 2011 Q3 (S003, C). That few companies are in the early files is the AI's reading of these sizes and has not been counted.

## 4. Measures and methods that the report names

Not checked, not adopted. The definitions go into `Measures catalogue.md` in stage 3 only after they are read at their sources.

| Measure or method, as the report names it | Page |
|---|---|
| Cash-based operating profitability ("CBOP"), and the same divided by market value ("COP/P") | 2 to 4 |
| Gross profitability | 2 to 4 |
| Return on invested capital ("ROIC"), cost of capital ("WACC"), and their difference | 2 to 3 |
| Operating profit after tax ("NOPLAT"), economic value added ("EVA"), free cash flow, discounted cash flow; three formulas that tie them | 3 |
| Accruals; the report says a strategy on accruals alone has faded | 3 to 4 |
| Composites: "quality minus junk", return on equity, a profitability factor, the drift after earnings announcements | 2 to 4 |
| Spending on research and development treated as an investment over five years | 4 |
| Economy: the gap of credit to GDP, debt service ratios, the spread of high-yield bonds, the gap between long and short interest rates, real disposable income, commodity prices, wages by industry | 4 to 5, 7 to 8 |
| Methods of testing: purged cross-validation, corrections for many trials, standard errors for overlapping returns, redraws in blocks | 5 to 6 |

## 5. Series codes

8 [G9] codes of FRED are named on page 7: `A939RX0Q048SBEA`, `GFDEGDQ188S`, `HDTGPDUSQ163N`, `DSPIC96`, `A229RX0`, `BAMLH0A0HYM2`, `T10Y2Y`, `USREC`. The report does not say what each measures. Four were read at FRED on 2026-11-25 (C): `DSPIC96` real disposable personal income (S007); `A229RX0` the same per person (S008); `GFDEGDQ188S` federal total public debt as percent of GDP (S009); `HDTGPDUSQ163N` household debt to GDP, data of the IMF under its copyright (S010). The other four: not checked.

## 6. References

Listed by `Ad hoc/2026-11-25 Gemini report stock-take/list_references.py` into `Ad hoc/2026-11-25 Gemini report stock-take/references.tsv` in the same folder.

- 66 [G3] numbered references, each with one address; 66 [G4] different addresses.
- All 66 [G5] printed addresses are also stored in the PDF as link targets; the PDF stores 93 [G6] link targets in all, because a link that runs over two lines is stored twice.
- The addresses lie on 32 [G7] different sites. Most often: `www.sec.gov` (7), `alfred.stlouisfed.org` (5), `data.bis.org` (4), `mba.tuck.dartmouth.edu` (4).
- 8 [G8] titles are printed more than once under different addresses, for example references 2, 40 and 42. So the report cites fewer than 66 different works.
- None of the 66 was opened through the report's links by the AI. The SEC and FRED pages that the AI read were reached by their own addresses.

## 7. Cautions

1. **Citations are attached loosely.** Reference 11, a price page of SimFin, is the only citation for a sentence about five vendors (page 1). Reference 22, a page of the BIS on credit gaps, is cited for a sentence about peer-reviewed journals and "direct numerical checks" (page 2). So a claim counts as checked only when it was read at its own source.
2. **The report's "computational checks" cannot be checked from files.** It gives numbers from simulations and from a "17-year SEC XBRL panel" (pages 1 to 6): rejection rates, shares of usable training data, valuations to two decimal places. No code and no data for them is on disk. They are recorded as "simulated by Gemini, not reproduced".
3. **Its prices and limits of vendors are dated claims** (free tiers, monthly fees, request limits). They change; each is read at the vendor's page before anything rests on it.
4. **Its scope is wider than this project's.** It designs a trading strategy with methods that the course does not teach. The student's rule for this variant is that the student directs the analysis; the report is used as a list of leads.
