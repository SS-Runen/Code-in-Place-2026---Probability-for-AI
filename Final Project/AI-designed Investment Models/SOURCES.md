# Sources

Variant "Evaluation of AI-designed Investment Models". One block per source, written by the AI when a source is first read or named. The fields are fixed so that a script can check them and so that APA in-line citations and full references can be made from them when the student asks.

**How read:** **C** = read at the source by the AI. **R** = fetched by an AI helper agent. **S** = known from a search summary only. **M** = AI memory. **G** = named in the Gemini report only. **named only** = named by the student, not read by the AI.

**Dates of access** are local dates (UTC+8). A page of FRED prints its own retrieval date in U.S. Central time, which was one day earlier.

**Sources that the Gemini report cites** are not listed here one by one; they are in `Gemini report stock-take.md` with mark G, and get a block here when the AI reads them.

**Deleted files (added 2026-11-25).** A source block whose files were deleted carries a line "files on disk". Every row of `Data downloads/Download manifest.md` keeps its address after a deletion; `Data downloads/Deleted files.tsv` lists what was deleted, when and why.

## S001

- kind: AI report
- author: Gemini Deep Research (Google), run by the student
- date: no date in the report; the PDF was saved on 2026-11-25
- title: Quantitative Valuation, Fundamental Durability, and Verified Public Data Architecture (1-Month to 5-Year Horizons)
- publisher: none; a PDF made from a Google Docs document
- address: the file `Gemini Deep Research Report.pdf` in this folder
- accessed: 2026-11-25
- how read: C; all 14 pages
- terms: none stated in the file
- first named by: the student
- used in: decision record, entries 7 and 13; `Gemini report stock-take.md`
- note: a second report; it speaks of a "first report" and "earlier drafts" that are not on disk, and the student's prompts are not on disk either (decision record, entry 15)

## S002

- kind: web page
- author: U.S. Securities and Exchange Commission
- date: no date read
- title: Accessing EDGAR Data
- publisher: SEC.gov
- address: https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data
- accessed: 2026-11-25
- how read: C; in the built-in browser; the first 9,000 characters of the page text
- terms: U.S. government page; its fair-access rules are part of what was read
- first named by: the AI
- used in: plan version 3, section 11.4; `Data source catalogue.md`
- note: at most 10 requests a second; automated clients are asked to declare a User-Agent, and the sample holds a company name and a contact e-mail; indexes of all filings from 1994 Q3; CIK numbers are not recycled
- note (added 2026-11-30): read again on 2026-11-30 in the built-in browser for `API rules of the data sources.md` (decision record, entry 452): the section "Fair access" with its sample of headers, and the section "CIK"; the page then said "Last Reviewed or Updated: Nov. 20, 2026". The page's text had 10,862 characters; the quotations used are checked by `Checks/check_api_rules.py`.

## S003

- kind: web page with data files
- author: U.S. Securities and Exchange Commission
- date: last reviewed or updated 2026-09-30, as the page says
- title: Financial Statement Data Sets
- publisher: SEC.gov
- address: https://www.sec.gov/data-research/sec-markets-data/financial-statement-data-sets
- accessed: 2026-11-25
- how read: C; in the built-in browser; whole page text
- terms: the page's disclaimer was read; no licence text was read
- first named by: the Gemini report (its reference 6)
- used in: plan version 3, section 11.4; `Data source catalogue.md`
- note: January 2009 to September 2026; one ZIP file a quarter; numbers "as filed"; no data file was downloaded
- note (added 2026-12-01 at 23:37, entry 496): the data sets of this page are the source of register row C19 (current liabilities from the lines of the balance sheet); the files fetched for it are S098.

## S004

- kind: web page with data files
- author: U.S. Securities and Exchange Commission
- date: no date read
- title: Financial Statement and Notes Data Sets
- publisher: SEC.gov
- address: https://www.sec.gov/data-research/sec-markets-data/financial-statement-notes-data-sets
- accessed: 2026-11-25
- how read: C; in the built-in browser; the first 4,200 characters of the page text
- terms: the page's disclaimer was read; no licence text was read
- first named by: the Gemini report (its references 1 and 4)
- used in: plan version 3, section 11.4; `Data source catalogue.md`
- note: January 2009 to October 2026; monthly files that are joined into quarterly files after a year; no data file was downloaded

## S005

- kind: web page with data files
- author: U.S. Securities and Exchange Commission
- date: no date read
- title: Form 13F Data Sets
- publisher: SEC.gov
- address: https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets
- accessed: 2026-11-25
- how read: C; in the built-in browser; the first 3,200 characters of the page text
- terms: the page's disclaimer was read; no licence text was read
- first named by: the AI
- used in: plan version 3, section 11.4; `Data source catalogue.md`
- note: July 2013 to August 2026; no data file was downloaded

## S006

- kind: web page
- author: U.S. Securities and Exchange Commission
- date: last reviewed or updated 2025-04-08, as the page says
- title: EDGAR Application Programming Interfaces (APIs)
- publisher: SEC.gov
- address: https://www.sec.gov/search-filings/edgar-application-programming-interfaces
- accessed: 2026-11-25
- how read: C; in the built-in browser; whole page text
- terms: the page points to the SEC's Privacy and Security Policy for automated access; that policy was not read
- first named by: the Gemini report (its reference 8)
- used in: plan version 3, section 11.4; `Data source catalogue.md`
- note: no key needed; only facts with a standard tag that apply to the whole filing entity; forms 10-Q, 10-K, 8-K, 20-F, 40-F, 6-K and their variants; two bulk ZIP files rebuilt nightly
- note (added 2026-11-30): read again on 2026-11-30 in the built-in browser for `API rules of the data sources.md` (decision record, entry 452): whole page (5,839 characters), still dated "Last Reviewed or Updated: April 8, 2025". The Privacy and Security Policy and the Developer FAQs that it points to were not read.

## S007

- kind: data series page
- author: U.S. Bureau of Economic Analysis
- date: updated 2026-10-29, as the page says
- title: Real Disposable Personal Income [DSPIC96]
- publisher: FRED, Federal Reserve Bank of St. Louis
- address: https://fred.stlouisfed.org/series/DSPIC96
- accessed: 2026-11-25
- how read: C; in the built-in browser; the first 1,400 characters of the page text
- terms: not read
- first named by: the Gemini report
- used in: plan version 3, section 11.1
- note: billions of chained 2017 dollars, seasonally adjusted annual rate; monthly; the chart's data run from 1959-01 to 2026-09; no data file was downloaded

## S008

- kind: data series page
- author: U.S. Bureau of Economic Analysis
- date: updated 2026-10-29, as the page says
- title: Real Disposable Personal Income: Per Capita [A229RX0]
- publisher: FRED, Federal Reserve Bank of St. Louis
- address: https://fred.stlouisfed.org/series/A229RX0
- accessed: 2026-11-25
- how read: C; in the built-in browser; the first 1,400 characters of the page text
- terms: not read
- first named by: the Gemini report
- used in: plan version 3, section 11.1
- note: chained 2017 dollars, seasonally adjusted annual rate; monthly

## S009

- kind: data series page
- author: U.S. Office of Management and Budget; Federal Reserve Bank of St. Louis
- date: updated 2026-10-28, as the page says
- title: Federal Debt: Total Public Debt as Percent of Gross Domestic Product [GFDEGDQ188S]
- publisher: FRED, Federal Reserve Bank of St. Louis
- address: https://fred.stlouisfed.org/series/GFDEGDQ188S
- accessed: 2026-11-25
- how read: C; in the built-in browser; the first 900 characters of the page text
- terms: not read
- first named by: the Gemini report
- used in: plan version 3, section 11.1
- note: percent of GDP, seasonally adjusted; quarterly; built by the bank from two other series

## S010

- kind: data series page
- author: International Monetary Fund
- date: updated 2026-10-01, as the page says
- title: Household Debt to GDP for United States [HDTGPDUSQ163N]
- publisher: FRED, Federal Reserve Bank of St. Louis
- address: https://fred.stlouisfed.org/series/HDTGPDUSQ163N
- accessed: 2026-11-25
- how read: C; in the built-in browser; the first 1,100 characters of the page text
- terms: the page says the data are copyrighted by the International Monetary Fund and reprinted with permission; the IMF's terms were not read
- first named by: the Gemini report
- used in: plan version 3, section 11.1
- note: ratio, not seasonally adjusted; quarterly

## S011

- kind: software documentation
- author: SQLite developers
- date: no date read
- title: SQLite FTS5 Extension
- publisher: sqlite.org
- address: https://www.sqlite.org/fts5.html
- accessed: 2026-11-25
- how read: C; fetched by a script; the passage on the function bm25()
- terms: not read
- first named by: the AI
- used in: plan version 3, section 9; `Source search/How the search works.md`
- note: the two constants of its BM25 formula are fixed at 1.2 and 0.75; the title is from the AI's memory, the passage was read

## S012

- kind: web page
- author: Australian Bureau of Statistics
- date: last updated 2023-03-01, as the page says; marked by the bureau as archived content
- title: Basic Survey Design: Sample Design
- publisher: abs.gov.au
- address: https://www.abs.gov.au/websitedbs/d3310114.nsf/home/Basic+Survey+Design+-+Sample+Design
- accessed: 2026-11-25
- how read: C; fetched by a script; the passages on stratified sampling, its advantages and disadvantages, the number of strata and allocation
- terms: not read
- first named by: the AI; found by a web search limited to the student's list of preferred sites
- used in: plan version 3, section 5
- note: the title is formed from the page's address; the passages were read

## S013

- kind: software documentation
- author: scikit-learn developers
- date: no date; documentation of scikit-learn 1.9.1
- title: 3.1. Cross-validation: evaluating estimator performance
- publisher: scikit-learn.org
- address: https://scikit-learn.org/stable/modules/cross_validation.html
- accessed: 2026-11-25
- how read: C; fetched by a script; the passages on stratification by class labels, on grouped data and on time series data
- terms: the page's footer names the BSD License for scikit-learn
- first named by: the AI
- used in: plan version 3, section 5

## S014

- kind: book, online edition
- author: Rob J Hyndman; George Athanasopoulos
- date: third edition; the site says "Modified 20 November 2026"
- title: Forecasting: Principles and Practice; chapter 5, The forecaster's toolbox
- publisher: OTexts
- address: https://otexts.com/fpp3/accuracy.html
- accessed: 2026-11-25
- how read: C; fetched by a script; the passage on training and test sets
- terms: not read
- first named by: the AI
- used in: plan version 3, section 5

## S015

- kind: newsletter article
- author: DeepLearning.AI (The Batch); the article's own author was not read
- date: not read
- title: not read; the address names "the problem with LLM-powered search" and "agentic doc retrieval"
- publisher: info.deeplearning.ai
- address: https://info.deeplearning.ai/gpt-6-cyber-versus-linux-the-problem-with-llm-powered-search-llms-edit-model-weights-agentic-doc-retrieval-1
- accessed: not accessed by the AI
- how read: named only; the student quoted a passage of it in the message of 2026-11-25 12:35:15
- terms: not read
- first named by: the student
- used in: decision record, entry 8
- note: the address is given here without the tracking part that followed a question mark in the student's message

## S016

- kind: conference paper
- author: not read; the student's quoted passage links the word "BM25" to this address
- date: not read
- title: not read
- publisher: trec.nist.gov (Text REtrieval Conference, U.S. National Institute of Standards and Technology)
- address: https://trec.nist.gov/pubs/trec3/papers/city.ps.gz
- accessed: not accessed by the AI
- how read: named only
- terms: not read
- first named by: the student, inside the quoted passage
- used in: decision record, entry 8
- note: a compressed PostScript file; PostScript is a programming language, so the AI does not download it under the student's condition for downloads

## S017

- kind: software documentation
- author: Microsoft
- date: not read
- title: not read; the address names full-text keyword search in Azure DocumentDB
- publisher: learn.microsoft.com
- address: http://learn.microsoft.com/en-us/azure/documentdb/full-text-search-keyword
- accessed: not accessed by the AI
- how read: named only
- terms: not read
- first named by: the student
- used in: decision record, entry 8

## S018

- kind: course page
- author: Anthropic
- date: not read
- title: not read; the address names "BM25 lexical search" in the course "Building with the Claude API"
- publisher: academy.claude.com
- address: https://academy.claude.com/courses/building-with-the-claude-api/bm25-lexical-search
- accessed: not accessed by the AI
- how read: named only
- terms: not read
- first named by: the student
- used in: decision record, entry 8

## S019

- kind: software documentation
- author: Alpha Vantage Inc.
- date: no date read
- title: API Documentation
- publisher: alphavantage.co
- address: https://www.alphavantage.co/documentation/
- accessed: 2026-11-25
- how read: C; fetched by a script; the passages on the listing and delisting status, on the monthly adjusted series, and the headings that carry a premium mark
- terms: the terms page was fetched but its text could not be read by the script; not read
- first named by: the Gemini report (as a vendor; it cites no Alpha Vantage page)
- used in: `Data source catalogue.md`
- note (added 2026-11-30): read again on 2026-11-30 in the built-in browser for `API rules of the data sources.md` (decision record, entry 452): the list of contents and the sections "TIME_SERIES_MONTHLY_ADJUSTED" and "Listing & Delisting Status Utility"; the whole text (265,389 characters) was searched by program for the quotations used. The terms page answered the browser with a file to save and was not read.

## S020

- kind: web page
- author: Alpha Vantage Inc.
- date: no date read
- title: Alpha Vantage Premium API Key
- publisher: alphavantage.co
- address: https://www.alphavantage.co/premium/
- accessed: 2026-11-25
- how read: C; fetched by a script; the passage on the standard usage limit and the first prices
- terms: not read
- first named by: the AI
- used in: `Data source catalogue.md`

## S021

- kind: web page with data files
- author: Stooq
- date: the page says "Last update: 25 Nov 2026, 02:44 CET"
- title: Free Historical Market Data
- publisher: stooq.com
- address: https://stooq.com/db/h/
- accessed: 2026-11-25
- how read: C; in the built-in browser; whole page text. A script got only a notice that the site needs JavaScript to verify the browser
- terms: the page says the data is "intended solely for personal use" and that commercial use is prohibited; the terms of service were not read
- first named by: the Gemini report (as a vendor; it cites no Stooq page)
- used in: `Data source catalogue.md`
- note: no data file was downloaded

## S022

- kind: web page
- author: Tiingo Inc.
- date: copyright 2026, as the page says
- title: Tiingo API Pricing
- publisher: tiingo.com
- address: https://www.tiingo.com/about/pricing
- accessed: 2026-11-25; read again on 2026-11-27
- how read: C; in the built-in browser; whole page text. On 2026-11-27 also a picture of the page, because the page draws the paid plan's number of symbols as an image that the page text leaves out
- note: as shown on 2026-11-27: plan "Starter" at 0 U.S. dollars: 500 different symbols a month, 50 requests an hour, 1,000 a day, 1 GB a month; plan "Power" for one person at 30 U.S. dollars a month (or 300 a year): 110,650 different symbols a month, 10,000 requests an hour, 100,000 a day, 40 GB a month
- terms: the page gives the licence of both individual plans as "Internal Use Only"; the terms of service were not read
- first named by: the AI
- used in: `Data source catalogue.md`
- note (added 2026-11-30): read again on 2026-11-30 in the built-in browser for `API rules of the data sources.md` (decision record, entry 452): whole page text (2,271 characters). As shown then: plan "STARTER" with 500 different symbols a month, 50 requests an hour, 1,000 a day and 1 GB a month; plan "POWER" at 30 U.S. dollars a month with 110,654 different symbols a month (the note of 2026-11-27 above says 110,650, read from a picture of the page), 10,000 requests an hour, 100,000 a day and 40 GB.

## S023

- kind: software documentation
- author: Tiingo Inc.
- date: no date read
- title: End-of-Day (EOD) Stock Price API Documentation
- publisher: tiingo.com
- address: https://www.tiingo.com/documentation/end-of-day
- accessed: 2026-11-25
- how read: C; in the built-in browser; the 4,151 characters of text that the page showed, searched for seven words
- terms: not read
- first named by: the AI
- used in: `Data source catalogue.md`
- note (added 2026-11-30): read again on 2026-11-30 in the built-in browser for `API rules of the data sources.md` (decision record, entry 452): whole page text (4,170 characters as the page opens, 5,105 with the tabs named "Request" open, which show the parameters of a request).

## S024

- kind: software documentation
- author: Tiingo Inc.
- date: no date read
- title: Search API Documentation
- publisher: tiingo.com
- address: https://www.tiingo.com/documentation/utilities/search
- accessed: 2026-11-25
- how read: C; in the built-in browser; the 1,754 characters of text that the page showed
- terms: not read
- first named by: the Gemini report (its reference 19)
- used in: `Data source catalogue.md`

## S025

- kind: web page
- author: U.S. Securities and Exchange Commission, Division of Investment Management
- date: one answer on the page is marked "Updated: March 6, 2026"
- title: Frequently Asked Questions About Form 13F
- publisher: SEC.gov
- address: https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f
- accessed: 2026-11-25
- how read: C; in the built-in browser; seven passages of the 60,391 characters of page text
- terms: U.S. government page
- first named by: the AI
- used in: `Data source catalogue.md`

## S026

- kind: data interface
- author: U.S. Securities and Exchange Commission
- date: no date; the interface is updated as filings arrive (S006)
- title: Frames interface, fact "Entity Public Float" (taxonomy dei, unit USD)
- publisher: data.sec.gov
- address: https://data.sec.gov/api/xbrl/frames/dei/EntityPublicFloat/USD/CY2019Q2I.json
- accessed: 2026-11-25
- how read: C; in the built-in browser; the description, the field names and the number of rows of six periods (the second quarter of 2010, 2012, 2015, 2019, 2022 and 2025); no value of any company was read and nothing was saved
- terms: U.S. government data; the SEC's rules for automated access apply (S002)
- first named by: the AI
- used in: `Data source catalogue.md`

## S027

- kind: web site
- author: The Philippine Stock Exchange, Inc.
- date: not read
- title: PSE EDGE
- publisher: edge.pse.com.ph
- address: https://edge.pse.com.ph/
- accessed: not accessed by the AI
- how read: named only; the student gave it on 2026-11-25 as a site for information about Philippine stocks, to be kept for later
- terms: not read
- first named by: the student
- used in: `Data source catalogue.md`
- note (added 2026-12-01 at 23:37, decision record, entries 495 and 496): the student said on 2026-12-01 that PSE EDGE is accessible in the browser and named a page; the AI read it then (S097). Until then this block said that the AI had not accessed the site, while `Data source catalogue.md` (section 9.8) marked it as read; no entry of the decision record tells of an earlier reading, so that mark had no reading behind it.

## S028

- kind: web page
- author: The Philippine Stock Exchange, Inc.
- date: not read
- title: PSE EDGE, company directory
- publisher: edge.pse.com.ph
- address: https://edge.pse.com.ph/companyDirectory/form.do
- accessed: not accessed by the AI
- how read: named only; given by the student with S027
- terms: not read
- first named by: the student
- used in: `Data source catalogue.md`
- note (added 2026-12-01 at 23:37, entry 496): the company directory itself was still not opened by the AI on 2026-12-01; see S027 and S097.

## S029

- kind: data interface
- author: U.S. Securities and Exchange Commission
- date: no date; the facts read were filed on 2025-10-31
- title: Company concept interface: facts of Apple Inc. (CIK 320193) for 24 US-GAAP tags
- publisher: SEC.gov
- address: https://data.sec.gov/api/xbrl/companyconcept/CIK0000320193/us-gaap/NetCashProvidedByUsedInOperatingActivities.json (and the same address with 23 other tag names)
- accessed: 2026-11-25
- how read: C; in the built-in browser; label, description and the fiscal-2025 value of each tag, copied into `Ad hoc/2026-11-25 Measures catalogue readings/SEC Apple fiscal 2025 (read in the browser).tsv`
- terms: U.S. government data
- first named by: the AI
- used in: `Measures catalogue.md`, sections 2 and 4
- note: the labels and descriptions are those of the US-GAAP taxonomy as the interface delivers them; no file was downloaded

## S030

- kind: data interface
- author: U.S. Securities and Exchange Commission
- date: no date
- title: Frames interface: number of filers per tag and period, 28 tags, four years
- publisher: SEC.gov
- address: https://data.sec.gov/api/xbrl/frames/us-gaap/NetIncomeLoss/USD/CY2024.json (and the same pattern for the other tags and periods)
- accessed: 2026-11-25
- how read: C; in the built-in browser; only the count of facts of each answer was read, copied into `Ad hoc/2026-11-25 Measures catalogue readings/SEC companies per tag and year (read in the browser).tsv`
- terms: U.S. government data
- first named by: the AI
- used in: `Measures catalogue.md`, section 2.1
- note: about 110 addresses were read from one browser page with pauses between them; not repeatable by script until the student gives a contact text for the SEC

## S031

- kind: web page
- author: U.S. Securities and Exchange Commission, Division of Corporation Finance
- date: last update shown on the page: December 13, 2022
- title: Non-GAAP Financial Measures (Compliance and Disclosure Interpretations), Question 102.07
- publisher: SEC.gov
- address: https://www.sec.gov/rules-regulations/staff-guidance/corporation-finance-interpretations/non-gaap-financial-measures
- accessed: 2026-11-25
- how read: C; in the built-in browser; the passage of Question 102.07 on free cash flow
- terms: U.S. government page
- first named by: the AI
- used in: `Measures catalogue.md`, sections 2.2 and 6
- note: free cash flow is "typically calculated as cash flows from operating activities ... less capital expenditures" and "does not have a uniform definition"

## S032

- kind: web pages
- author: Federal Reserve Bank of St. Louis (the data come from the agencies named on each page)
- date: no date; latest observations of 2026
- title: FRED series pages of 32 series
- publisher: FRED, Federal Reserve Bank of St. Louis
- address: https://fred.stlouisfed.org/series/GDPC1 (and the same pattern for the other 31 ids listed in `Measures catalogue.md`, section 3.1)
- accessed: 2026-11-25
- how read: C; in the built-in browser; title, units, frequency, source, earliest date in the page and latest value, copied into `Ad hoc/2026-11-25 Measures catalogue readings/FRED series (read in the browser).tsv`
- terms: not read; each page says that its data are copyrighted and points to a notice
- first named by: the AI; four of the ids by the Gemini report
- used in: `Measures catalogue.md`, sections 3.1 and 7
- note: FRED's site did not answer the download gate (time-out), so nothing was downloaded

## S033

- kind: data interface
- author: World Bank
- date: no date; fetched 2026-11-25
- title: World Development Indicators through the Indicators interface, version 2: 14 indicators for 1990 to 2025, their definitions, and the list of countries
- publisher: World Bank
- address: https://api.worldbank.org/v2/country/all/indicator/NY.GDP.MKTP.KD?format=json&per_page=10000&date=1990:2025 (and the same pattern for the other codes; all addresses are in `Data downloads/Download manifest.md`)
- accessed: 2026-11-25
- how read: C; downloaded through the gate into `Data downloads/World Bank/` (29 files)
- terms: not read
- first named by: the Gemini report (as a source); the AI chose the 14 codes
- used in: `Measures catalogue.md`, section 3.2
- note: no key needed

## S034

- kind: data interface
- author: Bank for International Settlements
- date: no date; fetched 2026-11-25
- title: Credit to the non-financial sector (data flow WS_TC) and debt service ratios (WS_DSR), all countries
- publisher: BIS Data Portal
- address: https://stats.bis.org/api/v2/data/dataflow/BIS/WS_TC/2.0/Q..P.A.M.770.A?format=csv (and four more addresses, in `Data downloads/Download manifest.md`)
- accessed: 2026-11-25
- how read: C; downloaded through the gate into `Data downloads/BIS/` (6 files)
- terms: not read
- first named by: the Gemini report (as a source); the AI chose the tables
- used in: `Measures catalogue.md`, section 3.3
- note: no key needed

## S035

- kind: data interface
- author: International Monetary Fund
- date: no date
- title: IMF DataMapper interface: list of 132 indicators and the data of 10 of them
- publisher: IMF
- address: https://www.imf.org/external/datamapper/api/v1/indicators
- accessed: 2026-11-25
- how read: C; in the built-in browser; copied into `Ad hoc/2026-11-25 Measures catalogue readings/IMF DataMapper indicators (read in the browser).tsv`
- terms: not read
- first named by: the Gemini report (as a source); the AI chose the indicators
- used in: `Measures catalogue.md`, section 3.4
- note: the site refused the download gate (HTTP 403), so nothing was downloaded

## S036

- kind: data files
- author: Tiingo
- date: no date; fetched 2026-11-25
- title: List of supported tickers, and month-end prices of seven tickers
- publisher: Tiingo
- address: https://apimedia.tiingo.com/docs/tiingo/daily/supported_tickers.zip and https://api.tiingo.com/tiingo/daily/<ticker>/prices
- accessed: 2026-11-25
- how read: C; downloaded through the gate into `Data downloads/Tiingo/` (8 files); the prices with the student's key, sent as a header
- terms: free plan: "Internal Use Only" (S022); the student created the account
- first named by: the Gemini report; the student gave the key
- used in: `Measures catalogue.md`, section 4
- note: seven of the 500 symbols of the month were used

## S037

- kind: web page
- author: Tiingo
- date: not read
- title: Documentation: general overview
- publisher: Tiingo
- address: https://www.tiingo.com/documentation/general/overview
- accessed: 2026-11-25
- how read: named only; given by the student on 2026-11-25, not opened by the AI in this step
- terms: not read
- first named by: the student
- used in: decision record, entry 50
- note: 
- note (added 2026-11-30): now read by the AI: read again on 2026-11-30 in the built-in browser for `API rules of the data sources.md` (decision record, entry 452): whole page text (5,558 characters). It states when the counts of requests start anew (the hour; the day at midnight EST; the monthly bandwidth on the first of the month at midnight EST) and that the data of the free plan are for internal and personal use only and may not be redistributed.

## S038

- kind: web page
- author: Alpha Vantage
- date: not read
- title: API documentation
- publisher: Alpha Vantage
- address: https://www.alphavantage.co/documentation/
- accessed: 2026-11-25
- how read: named by the student on 2026-11-25; the same page was read earlier as S019
- terms: see S019
- first named by: the student
- used in: decision record, entry 50
- note: no request with the student's key was made
- note (added 2026-11-27, decision record, entry 397): the page was read again in the built-in browser at the student's pointer; searched by program for seven words in its 265,477 characters of text. As shown then: the monthly adjusted series gives the last trading day of each month with close, adjusted close, volume and dividend, "covering 25+ years of historical data"; the key is a required part of the address (apikey), and the word "header" does not occur in the page's text; bulk quotes are marked as a premium, real-time endpoint

## S039

- kind: data files
- author: U.S. Securities and Exchange Commission
- date: fetched 2026-11-25
- title: Frames interface: 21 files, one per accounting tag, calendar year 2024 or its fourth-quarter end
- publisher: U.S. Securities and Exchange Commission
- address: https://data.sec.gov/api/xbrl/frames/us-gaap/<tag>/<unit>/<period>.json
- accessed: 2026-11-25
- how read: fetched by script through the download gate with the contact text the student gave (C); files in `Data downloads/SEC frames/`
- terms: fair-access rule read (S005); other terms not read
- first named by: the AI
- used in: `Rulings on measures and what followed.md`, sections 3 and 5
- note: the counts for three tags equal the AI's browser readings of S030

## S040

- kind: web interface
- author: International Monetary Fund
- date: read 2026-11-25
- title: DataMapper interface: list of indicators (132) and the series GG_DEBT_GDP, CG_DEBT_GDP, GGXWDG_NGDP
- publisher: International Monetary Fund
- address: https://www.imf.org/external/datamapper/api/v1/indicators
- accessed: 2026-11-25
- how read: in the built-in browser (C); counts computed by a short program of the AI inside the page and copied into `Ad hoc/2026-11-25 Rulings follow-up/IMF government debt (read in the browser).tsv`
- terms: not read
- first named by: the AI (same interface as S035)
- used in: `Rulings on measures and what followed.md`, sections 2 and 4
- note: the site refuses the download gate (HTTP 403); not repeatable by script

## S041

- kind: web page
- author: Bank for International Settlements
- date: last release named on the page: 14 September 2026
- title: Credit to the non-financial sector: overview
- publisher: Bank for International Settlements
- address: https://data.bis.org/topics/TOTAL_CREDIT
- accessed: 2026-11-25
- how read: in the built-in browser (C); the section "About" in full
- terms: not read (the page has a question "Can I republish the BIS statistics?" that the AI did not open)
- first named by: the AI
- used in: `Rulings on measures and what followed.md`, section 4
- note: 

## S042

- kind: web pages
- author: Federal Reserve Bank of St. Louis (FRED); data of the U.S. Bureau of Labor Statistics and the U.S. Bureau of Economic Analysis
- date: read 2026-11-25
- title: 15 series pages (wages; real personal consumption expenditures) and the lists of tables of releases 53 and 54
- publisher: Federal Reserve Bank of St. Louis
- address: https://fred.stlouisfed.org/series/LEU0262881500Q (and the same pattern for the other ids); https://fred.stlouisfed.org/release/tables?rid=54
- accessed: 2026-11-25
- how read: in the built-in browser (C); copied into `Ad hoc/2026-11-25 Rulings follow-up/FRED wage and spending series (read in the browser).tsv`
- terms: not read
- first named by: the AI
- used in: `Rulings on measures and what followed.md`, sections 7 and 8
- note: 11 series ids that the AI guessed do not exist at FRED and are not listed

## S043

- kind: data files
- author: DBnomics (CEPREMAP); descriptions of data sets of Eurostat and the OECD
- date: fetched 2026-11-25
- title: One search result and three descriptions of Eurostat data sets (nama_10_co3_p3, nasq_10_ki, tec00113)
- publisher: DBnomics
- address: https://api.db.nomics.world/v22/datasets/Eurostat/nama_10_co3_p3 (and the same pattern)
- accessed: 2026-11-25
- how read: fetched through the download gate (C); files in `Data downloads/DBnomics/`
- terms: not read
- first named by: the AI
- used in: `Rulings on measures and what followed.md`, sections 6 and 7
- note: a second search and the description of the OECD data set DSD_HHDASH@DF_HHDASH_INDIC timed out and were not repeated

## S044

- kind: data files
- author: Alpha Vantage
- date: fetched 2026-11-25
- title: List of delisted symbols; monthly adjusted prices for TWTR and MON
- publisher: Alpha Vantage
- address: https://www.alphavantage.co/query?function=LISTING_STATUS&state=delisted&apikey=KEY_FROM_FILE (the key itself is in no record)
- accessed: 2026-11-25
- how read: fetched through the download gate with the student's key in the address, as the student permitted for this case (C); files in `Data downloads/Alpha Vantage/`
- terms: not read
- first named by: Gemini report (S001); documentation S019 and S038
- used in: `Rulings on measures and what followed.md`, section 9
- note: three earlier answers (two empty, one rate notice) are kept as downloaded
- files on disk: three of this source's files deleted 2026-11-25 (two empty answers, one rate notice); the list of delisted symbols and the two price files are kept

## S045

- kind: web interface
- author: Organisation for Economic Co-operation and Development
- date: read 2026-11-25
- title: Household indicators dashboard (data flow DSD_HHDASH@DF_HHDASH_INDIC), values for 2024
- publisher: OECD
- address: https://sdmx.oecd.org/public/rest/data/OECD.SDD.NAD,DSD_HHDASH@DF_HHDASH_INDIC,/all?startPeriod=2024-Q1&endPeriod=2024-Q4&format=csvfilewithlabels
- accessed: 2026-11-25
- how read: once in the built-in browser (C); counts computed inside the page and copied by the AI into `Rulings on measures and what followed.md`, section 16
- terms: not read
- first named by: the AI (found through DBnomics, S043)
- used in: `Rulings on measures and what followed.md`, section 16
- note: the same address timed out through the download gate; a second request in the browser was refused (HTTP 403) and not retried; the meaning of the measure codes is the AI's reading

## S046

- kind: data files
- author: U.S. Bureau of Economic Analysis
- date: fetched 2026-11-25; data through September 2026
- title: National income and product accounts: flat file of all monthly data, table register, series register
- publisher: U.S. Bureau of Economic Analysis
- address: https://apps.bea.gov/national/Release/TXT/NipaDataM.txt (and TablesRegister.txt, SeriesRegister.txt in the same folder)
- accessed: 2026-11-25
- how read: fetched through the download gate (C); files in `Data downloads/BEA/`; the addresses were read from the Bureau's download page in the browser
- terms: not read
- first named by: the student (entry 77 names the BEA's monthly tables)
- used in: `Rulings on measures and what followed.md`, section 18
- note: 

## S047

- kind: web search
- author: various; not read
- date: searched 2026-11-25
- title: Two web searches on free prices of companies delisted before 2010 and on Kenneth French's data library
- publisher: not applicable
- address: not applicable; the result pages named included eodhd.com, quantconnect.com, library.hbs.edu and mba.tuck.dartmouth.edu
- accessed: 2026-11-25
- how read: search summaries only (S); no source page was opened
- terms: not applicable
- first named by: the AI
- used in: `Rulings on measures and what followed.md`, section 19
- note: nothing from these summaries counts as established

## S048

- kind: data file
- author: U.S. Securities and Exchange Commission
- date: data set for April 2026; fetched 2026-11-25
- title: Financial Statement and Notes Data Sets, 2026_04_notes.zip
- publisher: U.S. Securities and Exchange Commission
- address: https://www.sec.gov/files/dera/data/financial-statement-notes-data-sets/2026_04_notes.zip
- accessed: 2026-11-25
- how read: fetched by script through the download gate with the student's contact text (C); read as a stream by `Ad hoc/2026-11-25 Rulings follow-up/count_revenue_by_geography.py`, nothing unpacked; file in `Data downloads/SEC notes data sets/`
- terms: fair-access rule read (S005); other terms not read
- first named by: the AI (plan version 3, section 11.4)
- used in: `Rulings on measures and what followed.md`, section 24
- note: the file for February 2026 failed the gate's rule on unpacked size and waits unopened in `Data downloads/_incoming/`
- files on disk: deleted 2026-11-25 18:47 on the student's order; the address above is still valid
- added 2026-11-27: fetched again through the download gate at 12:56 on 2026-11-27 for the question on revenue from the Philippines (decision record, entry 378); the file is `Data downloads/SEC notes data sets/2026_04_notes.zip` again, with the same SHA-256 as the first download (manifest rows 84 and 9912); read as a stream by `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/philippines.py`

## S049

- kind: web page (article)
- author: Collins, E.
- date: 2006-02-08
- title: Five Cheap Companies that Create Value
- publisher: Morningstar; reposted on the pages of A. Damodaran, Stern School of Business, New York University
- address: https://pages.stern.nyu.edu/~adamodar/New_Home_Page/articles/ROICrules.html
- accessed: 2026-11-25
- how read: in the built-in browser (C); the three formula lines and the paragraphs around them
- terms: not read
- first named by: the AI (found by web search)
- used in: `Rulings on measures and what followed.md`, section 31.1
- note: a practitioner's article, not a standard or a peer-reviewed paper

## S050

- kind: working paper (PDF)
- author: Livnat, J.
- date: draft of 2003-06-12
- title: Post-Earnings-Announcement Drift: The Role of Revenue Surprises and Earnings Persistence
- publisher: New York University, Stern School of Business; copy in the NYU Faculty Digital Archive
- address: https://archive.nyu.edu/bitstream/2451/27572/2/SSRN-id416302.pdf
- accessed: 2026-11-25
- how read: fetched through the download gate (C); the passage "Estimation of the earnings surprise (SUE)" read as text; file in `Data downloads/Papers/`
- terms: not read
- first named by: the AI (found by web search)
- used in: `Rulings on measures and what followed.md`, section 31.2
- note: a working paper, not peer reviewed when posted; the search had been for a 2006 paper by Livnat and Mendenhall, which was not read
- files on disk: deleted 2026-11-25 18:47 on the student's order; the address above is still valid

## S051

- kind: data files
- author: U.S. Securities and Exchange Commission
- date: fetched 2026-11-25
- title: Company-concept interface, Apple Inc. (CIK 320193), eight tags
- publisher: U.S. Securities and Exchange Commission
- address: https://data.sec.gov/api/xbrl/companyconcept/CIK0000320193/us-gaap/<tag>.json
- accessed: 2026-11-25
- how read: fetched by script through the download gate with the student's contact text (C); files in `Data downloads/SEC company concepts/`
- terms: fair-access rule read (S005); other terms not read
- first named by: the AI (same interface as S029)
- used in: `Rulings on measures and what followed.md`, section 31
- note: 
- files on disk: all eight files deleted 2026-11-25 18:47 on the student's order; the address pattern above is still valid

## S052

- kind: web page
- author: CFA Institute
- date: 2026 curriculum
- title: Capital Investments and Capital Allocation (refresher reading, summary page)
- publisher: CFA Institute
- address: https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/capital-investments-and-capital-allocation
- accessed: 2026-11-25
- how read: in the built-in browser (C); summary only
- terms: not read
- first named by: the AI (found by web search)
- used in: `Rulings on measures and what followed.md`, section 31.1 (named as holding no formula)
- note: the full reading is not on the page

## S053

- kind: data file
- author: U.S. Securities and Exchange Commission
- date: fetched or read 2026-11-25
- title: Financial Statement Data Sets, 2026q3.zip
- publisher: U.S. Securities and Exchange Commission
- address: https://www.sec.gov/files/dera/data/financial-statement-data-sets/2026q3.zip
- accessed: 2026-11-25
- how read: fetched by script through the download gate with the student's contact text (C); read as a stream, nothing unpacked
- terms: not read
- first named by: the AI (plan version 3, section 11.4)
- used in: `Data source catalogue.md`, section 9.1, 9.3
- note: the fair-access rule was read (S005)
- files on disk: the files of 49 quarters were fetched and deleted again on 2026-11-25 after their lists of filings were kept in `Processed data/SEC filer labels/`; of the 18 files then kept, the 17 of the first quarters 2010 to 2026 were DELETED at 22:08 on 2026-11-25 on the student's order (decision record, entries 217 and 218) and `2026q3.zip` is kept; to read one again: fetch `https://www.sec.gov/files/dera/data/financial-statement-data-sets/` plus the file name (for example `2015q1.zip`; the full address is in its row of `Data downloads/Download manifest.md`, rows 191 to 207) through `General tools/download_gate.py` and compare the SHA-256 with the row; if the SEC has reissued the file the hash differs; every address is in the manifest
- note (added 2026-12-01 at 23:37, entry 496): 61 further quarterly files of this series were fetched on 2026-12-01 and are kept; see S098.

## S054

- kind: data files
- author: U.S. Securities and Exchange Commission
- date: fetched or read 2026-11-25
- title: List of company tickers with exchanges; filing records (submissions) of Apple Inc. and Twitter, Inc.
- publisher: U.S. Securities and Exchange Commission
- address: https://www.sec.gov/files/company_tickers_exchange.json; https://data.sec.gov/submissions/CIK0000320193.json
- accessed: 2026-11-25
- how read: fetched by script through the download gate (C)
- terms: not read
- first named by: the AI
- used in: `Data source catalogue.md`, section 9.2, 9.3
- note: the two companies are the AI's choice of examples

## S055

- kind: data file
- author: U.S. Securities and Exchange Commission
- date: fetched or read 2026-11-25
- title: EDGAR full index by form type, 2015, first quarter
- publisher: U.S. Securities and Exchange Commission
- address: https://www.sec.gov/Archives/edgar/full-index/2015/QTR1/form.gz
- accessed: 2026-11-25
- how read: fetched by script through the download gate (C); read as a stream
- terms: not read
- first named by: the AI
- used in: `Data source catalogue.md`, section 9.3
- note: one quarter only, chosen by the AI
- files on disk: the index files of 2008 Q1 and 2009 Q1 deleted 2026-11-25 18:47 on the student's order; the 67 files from 2010 Q1 on are kept

## S056

- kind: web page
- author: Federal Reserve Bank of St. Louis (ALFRED)
- date: fetched or read 2026-11-25
- title: Real Disposable Personal Income, list of stored versions
- publisher: Federal Reserve Bank of St. Louis (ALFRED)
- address: https://alfred.stlouisfed.org/series?seid=DSPIC96
- accessed: 2026-11-25
- how read: in the built-in browser (C); the number of stored versions was counted inside the page and copied by the AI
- terms: not read
- first named by: the AI
- used in: `Data source catalogue.md`, section 9.5
- note: not repeatable by script

## S057

- kind: data file
- author: Bank for International Settlements
- date: fetched or read 2026-11-25
- title: Exchange rates against the U.S. dollar, yearly averages, all areas
- publisher: Bank for International Settlements
- address: https://stats.bis.org/api/v2/data/dataflow/BIS/WS_XRU/1.0/A...A?format=csv
- accessed: 2026-11-25
- how read: fetched through the download gate (C)
- terms: not read
- first named by: the AI
- used in: `Data source catalogue.md`, section 9.6
- note: 

## S058

- kind: data file
- author: French, K. R.
- date: fetched or read 2026-11-25
- title: Fama/French research data factors, monthly (CSV)
- publisher: French, K. R.
- address: https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_CSV.zip
- accessed: 2026-11-25
- how read: fetched through the download gate (C)
- terms: not read
- first named by: Gemini report (S001)
- used in: `Data source catalogue.md`, section 9.7
- note: the file states that it was created using the 202609 CRSP database

## S059

- kind: web interface
- author: XBRL International
- date: fetched or read 2026-11-25
- title: filings.xbrl.org, index of filings, first page
- publisher: XBRL International
- address: https://filings.xbrl.org/api/filings?page%5Bsize%5D=1
- accessed: 2026-11-25
- how read: fetched through the download gate (C)
- terms: not read
- first named by: Gemini report (S001)
- used in: `Data source catalogue.md`, section 9.8
- note: only the count and the first record were read

## S060

- kind: data file (filing)
- author: Lehman Brothers Holdings Inc.
- date: filed 2008-01-29; fiscal year ended 2007-11-30
- title: Annual report on Form 10-K, accession number 0001104659-08-005476
- publisher: U.S. Securities and Exchange Commission (EDGAR)
- address: https://www.sec.gov/Archives/edgar/data/806085/0001104659-08-005476.txt
- accessed: 2026-11-25
- how read: fetched by script through the download gate with the student's contact text (C); the table "Price Range of Common Stock" read as text; found through the full index for 2008, first quarter (same interface as S055)
- terms: fair-access rule read (S005); other terms not read
- first named by: the AI
- used in: `Data source catalogue.md`, section 10
- note: the company is the AI's choice
- files on disk: deleted 2026-11-25 18:47 on the student's order; the address above is still valid

## S061

- kind: data files (filings)
- author: twenty companies; list in `Ad hoc/2026-11-25 Annual-report price table trial/sample.tsv`
- date: filed between 2008-01-29 and 2008-03-31
- title: Twenty annual reports on Form 10-K, drawn by a keyed hash from the SEC's full index
- publisher: U.S. Securities and Exchange Commission (EDGAR)
- address: https://www.sec.gov/Archives/edgar/data/<company number>/<accession number>.txt; index: https://www.sec.gov/Archives/edgar/full-index/2008/QTR1/form.gz and .../2009/QTR1/form.gz
- accessed: 2026-11-25
- how read: fetched by script through the download gate with the student's contact text (C); read by a fixed rule; ten extracts read by the AI by eye
- terms: fair-access rule read (S005); other terms not read
- first named by: the AI
- used in: `Data source catalogue.md`, section 11
- note: 
- files on disk: all twenty files deleted 2026-11-25 18:47 on the student's order; the addresses are in the manifest

## S062

- kind: web document
- author: Federal Deposit Insurance Corporation
- date: read 2026-11-25
- title: QBP Notes to Users, second quarter 2026 (glossary of the Quarterly Banking Profile)
- publisher: Federal Deposit Insurance Corporation
- address: https://www.fdic.gov/quarterly-banking-profile/qbp-notes-users-second-quarter-2026.pdf
- accessed: 2026-11-25
- how read: fetched through the download gate (C); the glossary entries read as text; file in `Data downloads/FDIC/`
- terms: not read
- first named by: the AI (found by web search)
- used in: `Banks and insurers.md`, section 9
- note: the text of two entries was cut at a page break; the AI added `fdic.gov` to the gate's hosts; an earlier attempt to open the notes of the fourth quarter of 2024 in the browser showed the student a save dialog instead of a page

## S063

- kind: web document
- author: National Association of Insurance Commissioners
- date: read 2026-11-25
- title: Glossary of Insurance Terms
- publisher: National Association of Insurance Commissioners
- address: https://content.naic.org/glossary-insurance-terms
- accessed: 2026-11-25
- how read: in the built-in browser (C); eight entries read; the page's cookie banner was neither accepted nor used
- terms: not read
- first named by: the AI (found by web search)
- used in: `Banks and insurers.md`, section 9
- note: the entry for the expense ratio is quoted as it stands

## S064

- kind: data file
- author: U.S. Securities and Exchange Commission
- date: fetched 2026-11-25 19:53 to 19:56; the SEC rebuilds the file nightly
- title: Bulk file of the "company facts" interface: every tagged fact of every filer, one JSON file per company
- publisher: U.S. Securities and Exchange Commission
- address: https://www.sec.gov/Archives/edgar/daily-index/xbrl/companyfacts.zip
- accessed: 2026-11-25
- how read: fetched by script through the download gate with the student's contact text (C); 1,429,381,505 bytes; read as a stream, one company at a time, never unpacked; file in `Data downloads/SEC company facts/`
- terms: fair-access rule read (S005); other terms not read
- first named by: the AI (plan version 3, section 11.4, as one of the SEC's two bulk files)
- used in: `General tools/find_company_profit.py`; decision record, entry 192
- note: 20,620 companies; 19.6 GB unpacked, so the gate's limit on unpacked size was raised for this one file by a flag, under the student's permission of entry 189
- files on disk: kept for now; may be deleted later at the AI's discretion under entry 189, with the address above still valid

## S065

- kind: set of documents (complete submissions of annual and quarterly reports)
- author: the filing companies; published by the U.S. Securities and Exchange Commission
- date: fetched 2026-11-25 from 20:05; the reports were filed between 2010 and 2026
- title: Reports on forms 10-K, 20-F, 40-F and 10-Q of companies without a tagged profit, one report per company
- publisher: U.S. Securities and Exchange Commission, EDGAR
- address: https://www.sec.gov/Archives/edgar/data/ followed by the company number and the submission's number; the address of every single file is in `Processed data/Company profit/Text search/results.tsv` (column `address`), in `Processed data/Company profit/Text search/reports to read.tsv` (column `file`), in `Data downloads/Download manifest.md`, and for the 27 files of the trial in `Ad hoc/2026-11-25 Profit search/text trial picks.tsv`
- accessed: 2026-11-25
- how read: fetched by script through the download gate with the student's contact text (C); searched by `General tools/search_filing_text_for_profit.py`; the rows found in the trial of 27 were read by the AI
- terms: fair-access rule read (S005); other terms not read
- first named by: the AI, for the student's order of entry 189
- used in: decision record, entries 196 and 197
- also used (added 23:30 on 2026-11-25): reports of the same kind, fetched the same way and deleted after reading, for the follow-up of the profit text search (entry 230), for total assets, equity and cash from operations (entries 233 and 239; `Ad hoc/2026-11-25 Essential items/items in the text of the reports read.tsv`, column `address`) and for capital expenditure (entry 234; `Ad hoc/2026-11-25 Essential items/capital expenditure in the text of the reports read.tsv`, column `address`). Every file has its row in `Data downloads/Download manifest.md` and in `Data downloads/Deleted files.tsv`.
- files on disk: none. The 27 files of the trial (names began "SEC filings/text trial") were DELETED at 22:07 on 2026-11-25 on the student's order of entry 217 (decision record, entry 218); to read one again: fetch the address in its row of `Data downloads/Download manifest.md` (rows 249 and after, names begin "SEC filings/text trial") through `General tools/download_gate.py` and compare the SHA-256 with the row and with `Data downloads/Deleted files.tsv`. The files of the full search are deleted after reading and listed in `Data downloads/Deleted files.tsv`, on the student's permission of entry 189

## S066

- kind: company filing
- author: Meta Platforms, Inc.
- date: see title
- title: Quarterly report on form 10-Q for the quarter ended 2026-09-30
- publisher: U.S. Securities and Exchange Commission, EDGAR
- address: https://www.sec.gov/Archives/edgar/data/1326801/000162828026066773/meta-20260930.htm
- accessed: 2026-11-25
- how read: in the built-in browser, by searching the page's text for stated words and reading the excerpts (C for the excerpts quoted in `Work in progress.md`, section 3.6; the rest of the document was not read)
- terms: fair-access rule read (S005); other terms not read
- first named by: the student (decision record, entry 211)
- used in: `Work in progress.md`, section 3.6; decision record, entry 212
- note: test target for the search for off-balance-sheet disclosures: leases not yet commenced, non-cancelable contractual commitments, exposure to unconsolidated data center ventures
- files on disk: none yet; to be fetched through the gate after the profit search ends


## S067

- kind: company filing
- author: Alphabet Inc.
- date: see title
- title: Quarterly report on form 10-Q for the quarter ended 2026-09-30
- publisher: U.S. Securities and Exchange Commission, EDGAR
- address: https://www.sec.gov/Archives/edgar/data/1652044/000165204426000084/goog-20260930.htm
- accessed: 2026-11-25
- how read: in the built-in browser, by searching the page's text for stated words and reading the excerpts (C for the excerpts quoted in `Work in progress.md`, section 3.6; the rest of the document was not read)
- terms: fair-access rule read (S005); other terms not read
- first named by: the student (decision record, entry 211)
- used in: `Work in progress.md`, section 3.6; decision record, entry 212
- note: test target for the search for off-balance-sheet disclosures: leases not yet commenced, revenue backlog
- files on disk: none yet; to be fetched through the gate after the profit search ends


## S068

- kind: company filing
- author: Space Exploration Technologies Corp.
- date: see title
- title: Quarterly report on form 10-Q for the quarter ended 2026-09-30
- publisher: U.S. Securities and Exchange Commission, EDGAR
- address: https://www.sec.gov/Archives/edgar/data/1181412/000162828026066880/spcx-20260930.htm
- accessed: 2026-11-25
- how read: in the built-in browser, by searching the page's text for stated words and reading the excerpts (C for the excerpts quoted in `Work in progress.md`, section 3.6; the rest of the document was not read)
- terms: fair-access rule read (S005); other terms not read
- first named by: the student (decision record, entry 211)
- used in: `Work in progress.md`, section 3.6; decision record, entry 212
- note: test target for the search for off-balance-sheet disclosures: unconditional obligations, letters of credit, backlog
- files on disk: none yet; to be fetched through the gate after the profit search ends


## S069

- kind: company filing
- author: Anthropic, PBC
- date: see title
- title: Amendment No. 3 to the registration statement on form S-1, filed 2026-11-17
- publisher: U.S. Securities and Exchange Commission, EDGAR
- address: https://www.sec.gov/Archives/edgar/data/2130357/000162828026074338/anthropicpbc-sx1ax3.htm
- accessed: 2026-11-25
- how read: in the built-in browser, by searching the page's text for stated words and reading the excerpts (C for the excerpts quoted in `Work in progress.md`, section 3.6; the rest of the document was not read)
- terms: fair-access rule read (S005); other terms not read
- first named by: the student (decision record, entry 211)
- used in: `Work in progress.md`, section 3.6; decision record, entry 212
- note: test target for the search for off-balance-sheet disclosures: aggregate committed spend, remaining performance obligations; no tagged numbers
- files on disk: none yet; to be fetched through the gate after the profit search ends

## S070

- kind: web page
- author: Google Cloud
- date: last updated 2026-01-14 (as the page states)
- title: What is full-text search?
- publisher: Google LLC
- address: https://cloud.google.com/discover/what-is-full-text-search?hl=en
- accessed: 2026-11-26
- how read: in the built-in browser, the page's text up to its list of applications (C)
- terms: not read
- first named by: the student (decision record, entry 261)
- used in: `Work in progress.md`, section 2.8; decision record, entry 264
- note: names the steps of indexing (tokenization, stemming, stop-word removal, an index from words to places) and three kinds of search: basic keyword search, fuzzy search (spelling variants), proximity search (words near each other)
- files on disk: none

## S071

- kind: web page
- author: Karl E. Mundt Library, Dakota State University
- date: no date on the page
- title: Information Systems & Computer Science Resources: Search Techniques
- publisher: Dakota State University
- address: https://library.dsu.edu/c.php?g=22496&p=133198
- accessed: 2026-11-26
- how read: in the built-in browser, the whole page text (C)
- terms: not read
- first named by: the student (decision record, entry 261)
- used in: `Work in progress.md`, section 2.8; decision record, entry 264
- note: Boolean operators AND, OR, NOT; phrase searching; truncation and wildcards; nesting with brackets
- files on disk: none

## S072

- kind: patent application
- author: Tang, Y., Hu, Q., & Yang, Y.
- date: filed 2005-10-25, published 2007-08-29
- title: Full text query and search systems and methods of use (EP1825395A2)
- publisher: European Patent Office, shown by Google Patents
- address: https://patents.google.com/patent/EP1825395A2/en
- accessed: 2026-11-26
- how read: in the built-in browser; only the abstract in the page's description field could be read, the page body did not render (C for the abstract only)
- terms: not read
- first named by: the student (decision record, entry 261)
- used in: `Work in progress.md`, section 2.8; decision record, entry 264
- note: a whole text as the query; ranking by an information-content score (Shannon information) with p-values for the chance that a hit is a random match; scoring by phrase matches and sentence similarity. The student listed it under more complicated methods, to be tried only with a measurable gain in accuracy
- files on disk: none

## S073

- kind: preprint (not peer reviewed when posted)
- author: Tamang, S., Vyas, A., & Hazarika, T.
- date: 2026-08-06, version 2 of 2026-08-07
- title: Beyond Top-K: Replacing Black-Box Retrieval with Interpretable Agentic Operations (arXiv:2608.06305)
- publisher: arXiv
- address: https://arxiv.org/abs/2608.06305
- accessed: 2026-11-26
- how read: in the built-in browser: the abstract page whole, and from the HTML version the abstract, the section on limitations and the conclusion (C for these parts; the method and result sections were not read)
- terms: not read
- first named by: the student (decision record, entry 261)
- used in: `Work in progress.md`, section 2.8; decision record, entry 264
- note: on one 780-page government financial report: 86.8% of content lines are table rows; a figure takes its unit from a header a median of 13 lines above it; 27 to 30% of numeric chunks had no fiscal-year header at every chunk size tried. An agent with three deterministic operations (normalized lexical search, structural navigation, bounded span reads) answered 58.8% of 51 questions against 15.7% for dense retrieval; BM25 was statistically indistinguishable from the agent. The authors' limits: one document, one model, 51 questions, benchmark built by the authors and grown while the experiment ran. DOI https://doi.org/10.48550/arXiv.2608.06305
- files on disk: none

## S074

- kind: web page of a statistical agency
- author: Philippine Statistics Authority
- date: not read
- title: Consolidated Accounts and Income and Outlay Accounts: Data Series
- publisher: Philippine Statistics Authority (psa.gov.ph)
- address: https://psa.gov.ph/statistics/ca-and-income-and-outlay-accounts/data-series
- accessed: 2026-11-27, not read: the site answered the built-in browser with HTTP 403 and a page that checks for bots, which the AI did not try to pass
- how read: named only by the student; S for the points of the note (a web search limited to psa.gov.ph, known from its summary only)
- terms: not read
- first named by: the student (decision record, entry 371)
- used in: `Data source catalogue.md`, section 15; `Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/report (written by the AI, 2026-11-27).md`
- note: from the search summary (S, not read at the page): the accounts are released once a year; the page lists Excel files of the accounts for 2000 to 2023, and a newer release reaches 2025; the income and outlay accounts have one account for each of four institutional sectors, one of them households together with non-profit institutions serving households; the technical notes name derived indicators such as gross saving and disposable income per person. Quarterly figures stand in other products of the agency (its quarterly national accounts; its table service at openstat.psa.gov.ph), which were not opened.
- files on disk: none

## S075

- kind: data interface (descriptions of data sets and lists of series; no values)
- author: DBnomics (CEPREMAP), which republishes series of the BIS, the OECD, the IMF, Eurostat and the National Bureau of Statistics of China
- date: read 2026-11-27; the interface gives each data set's own date of update (the IMF's International Financial Statistics as held there: 2025-08-25)
- title: List of providers, descriptions of data sets and lists of series of 12 data sets (named in the note)
- publisher: DBnomics
- address: https://api.db.nomics.world/v22/providers (and, by the same pattern, /datasets/PROVIDER/DATASET, /series/PROVIDER/DATASET with a choice of dimensions, and /search)
- accessed: 2026-11-27
- how read: in the built-in browser (C): a script in the page read the interface's answers and counted the areas that have a series; nothing was saved to disk. What was read is copied by the AI into `Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/sources read on 2026-11-27 at DBnomics.tsv`
- terms: not read
- first named by: the AI (DBnomics itself is S043; the Gemini report names the BIS, the IMF and the OECD, `Gemini report stock-take.md`, section 3, rows 19, 21 and 22)
- used in: `Data source catalogue.md`, section 15; `Ad hoc/2026-11-27 Scope of data collection (jurisdictions, economy measures, scripts)/report (written by the AI, 2026-11-27).md`
- note: data sets read: BIS WS_LONG_CPI, WS_CBPOL, WS_EER, WS_SPP, WS_TC; OECD DSD_HHDASH@DF_HHDASH_INDIC, DSD_NAMAIN1@DF_QNA, DSD_EARNINGS@AV_AN_WAGE, DSD_STES_REVISIONS@DF_STES_REVISIONS; IMF IFS; NBS Q_A0501; Eurostat nasq_10_ki (its description is on disk since 2026-11-25). Presence was read for 36 areas, those where most of the project's companies are; for the other areas only the number of areas with a series was read. The list has 94 providers, among them statistical offices or central banks of Canada, China, the United Kingdom, Japan, Brazil, Mexico, India, Germany and France; none of the Philippines, Hong Kong, Singapore, Israel, Taiwan or Malaysia.
- files on disk: none

## S076

- kind: data files of a statistical agency (11 Excel files, 13 sheets)
- author: Philippine Statistics Authority
- date: each sheet says "As of June 2026"; the student downloaded the files on 2026-11-27
- title: Consolidated Accounts and Income and Outlay Accounts of the Philippines, Annual 2000 to 2025, At Current Prices (tables A to M: four consolidated accounts; the income and outlay account of non-financial corporations, of financial corporations, of general government and of households including NPISHs; factor shares by institutional sector; taxes; derived indicators)
- publisher: Philippine Statistics Authority (psa.gov.ph)
- address: https://psa.gov.ph/statistics/ca-and-income-and-outlay-accounts/data-series (the page the student named in entry 371; the address of each file is not known to the AI)
- accessed: 2026-11-27 by the student in their own browser; the page itself refused the AI's browser (S074)
- how read: the files on disk, by program (C): `General tools/economy_files.py` (functions xlsx_sheets, psa_yearly_table, psa_series, psa_factor_shares); eleven accounting identities inside and between the files hold in all 26 years (`Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/philippines - identities in the PSA files.tsv`)
- terms: not read by the AI
- first named by: the student (decision record, entries 371 and 378)
- used in: `Data source catalogue.md`, section 16; `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/report (written by the AI, 2026-11-27).md`; `Measures register.tsv`, row E04
- note: values in million pesos at current prices, one value a year; no value at constant prices, no price index, no debt stock and no value by the quarter stands in these files; the sheet of derived indicators states no unit. Copied by the AI from the student's folder of downloads with a hash check before and after (`Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/PSA files taken in.tsv`); the originals were left where they were
- files on disk: `Data downloads/PSA/` (11 files, 236,630 bytes; manifest rows 9901 to 9911)

## S077

- kind: data interface (for each data set and selection: the codes of every dimension, with the number of series each code has; no values)
- author: DBnomics (CEPREMAP), which republishes series of the BIS, the OECD, the IMF, Eurostat and the National Bureau of Statistics of China
- date: fetched 2026-11-27; each file gives the date at which DBnomics indexed the data set
- title: Lists of series by dimension for 25 selections of 14 data sets (BIS WS_LONG_CPI, WS_CBPOL, WS_EER, WS_SPP, WS_TC, WS_XRU, WS_DSR; OECD DSD_HHDASH@DF_HHDASH_INDIC, DSD_NAMAIN1@DF_QNA, DSD_EARNINGS@AV_AN_WAGE, DSD_STES_REVISIONS@DF_STES_REVISIONS; IMF IFS; NBS Q_A0501; Eurostat nasq_10_ki, nasq_10_nf_tr, namq_10_gdp)
- publisher: DBnomics
- address: https://api.db.nomics.world/v22/series/PROVIDER/DATASET?facets=1&limit=1&observations=0&dimensions=... (the full address of each file stands in its row of `Data downloads/Download manifest.md`)
- accessed: 2026-11-27
- how read: fetched by script through the download gate, one call at a time (C); read by program (`Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/economy_sources.py`). The same interface was read in the browser in the morning (S075); the 18 counts of areas copied by hand then are equal to the counts from these files
- terms: not read
- first named by: the AI (DBnomics itself is S043)
- used in: `Data source catalogue.md`, section 16; `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/report (written by the AI, 2026-11-27).md`; `Measures register.tsv`, row E04
- note: a list says that a series exists for an area under the selection, not from which period nor how many periods it has. The copy of the IMF's International Financial Statistics at DBnomics was last updated on 2025-08-25 (S075). One selection, the IMF's policy rate by the month, timed out twice and is not on disk
- files on disk: `Data downloads/DBnomics/` (25 files whose names begin with "series facets R01" to "series facets R26", without R24; manifest rows 9913 to 9937). Added 2026-11-27 for the note `Ad hoc/2026-11-27 Target list (processed companies in tiers A to C)/note (written by the AI, 2026-11-27).md`: one more file of the same kind, whose name begins with "series facets R27" (the OECD's data set of publication-date editions for output, household consumption and prices, all editions; manifest row 9944)

## S078

- kind: two documents written by helper agents of the AI from web research (not sources themselves: each row of them names its own source by address)
- author: two helper agents (Claude Sonnet 5.5 at maximum effort), started by the AI on 2026-11-27
- date: 2026-11-27
- title: National sources of economy series, part 1 (Asia and the Pacific) and part 2 (other regions and three international sources)
- publisher: none (files of this project)
- address: `Ad hoc/2026-11-27 Philippines, missing economy data, progress and cost/national sources, part 1, Asia and the Pacific (by a helper agent, Sonnet 5.5).md`; the second document has the same name with "part 2, other regions and international"
- accessed: 2026-11-27
- how read: by helper agents with web search and web fetch tools; each row is marked by the agent as read on the page, known from a search summary only, or from memory. A quote marked "read on the page" is the text the fetch tool returned, which the agents did not compare with the raw page. The AI checked at the source only the points that `Data source catalogue.md`, section 16, marks C
- terms: one statement seen by the agent (OpenDOSM, Malaysia: CC BY 4.0); otherwise not read
- first named by: the AI (decision record, entry 378 permits research)
- used in: `Data source catalogue.md`, section 16
- note: agencies named for the Philippines: Philippine Statistics Authority (quarterly accounts and consumer prices; its pages refused the agents too), Bangko Sentral ng Pilipinas (policy rate, loans of banks, depository corporations survey, release calendar), Bureau of the Treasury (outstanding debt of the national government by the month). For the other economies see the two documents
- files on disk: the two documents; no data file

## S079

- kind: data portal of an international organization, and its interface for programs
- author: International Monetary Fund
- date: the data sets carry their own dates of publication: World Economic Outlook 2026-10-13; Global Debt Database 2025-09-17; national economic accounts by the quarter, consumer price index and labor statistics 2026-11-29 (as the portal's list showed them on 2026-11-30)
- title: IMF Data (list of data sets); data sets World Economic Outlook (WEO), Global Debt Database (GDD), National Economic Accounts (NEA), Quarterly Data (QNEA), Consumer Price Index (CPI), Labor Statistics (LS)
- publisher: International Monetary Fund
- address: https://data.imf.org/en/Datasets (the portal); https://api.imf.org/external/sdmx/2.1/ (the interface for programs: `dataflow`, `datastructure`, `codelist` and `data`)
- accessed: 2026-11-30
- how read: the portal's list of data sets in the built-in browser, on the page that the student had opened (C); the interface by the download gate, one call at a time (C); the files by program (`Ad hoc/2026-11-30 IMF data for the gaps of the economies/imf_coverage.py`, `General tools/build_measure_tables.py`)
- terms: not read. Each data file names the IMF's terms page in its line LICENSE ("© International Monetary Fund Copyright. All Rights Reserved. https://www.imf.org/external/terms.htm") and a suggested citation.
- first named by: the student (message of 09:25 on 2026-11-30; decision record, entry 411). The quarterly accounts of the same interface were first fetched on 2026-11-27 for three economies (entry 387).
- used in: `Measures register.tsv`, rows E01, E02 and E05; `Processed data/Tables of measures/economy measures.tsv` (source "IMF"); `Ad hoc/2026-11-30 IMF data for the gaps of the economies/note (written by the AI, 2026-11-30).md`; `Data source catalogue.md`, section 17; `Collection coverage.md`, section 5, point 7
- note: this interface answers the download gate, unlike the IMF's DataMapper (S040), which refuses it. The World Economic Outlook's series run on into projections; the file names each area's latest actual year, for 29 areas as a fiscal year ("FY2024/25"). The interface lists some series without any value (Hong Kong's quarterly accounts). The data set "National Accounts Main Aggregates" gave no series for the four areas asked. The portal has no data set of household accounts.
- note (added 2026-12-02; decision record, entries 533 and 534): since stage 16 two more things are read from these files. `General tools/price_indexes.py` reads the consumer price index by the month for an area that has no index of the BIS (S099). `General tools/resolve_non_material_changes.py` reads, in the World Economic Outlook file, the notes of each area on its reporting year (the attributes START_END_MONTHS_OF_REPORTING_YEAR and METHODOLOGY_NOTES): for 6 of the 64 covered economies they say that a year of the debt series is a fiscal year, or name a rule of filing.
- files on disk: `Data downloads/IMF/` (27 files: one of 2026-11-27 and 26 of 2026-11-30; six of the 26 are data files, the others are the list of data flows, structures, code lists and lists of series keys)

## S080

- kind: journal article (mathematics of optimization)
- author: G. L. Nemhauser, L. A. Wolsey and M. L. Fisher
- date: December 1978
- title: An analysis of approximations for maximizing submodular set functions—I
- publisher: Mathematical Programming, volume 14, pages 265 to 294 (Springer)
- address: https://doi.org/10.1007/BF01588971
- accessed: 2026-11-30
- how read: the abstract at the publisher's page in the built-in browser (C). The article is behind a paywall and was not read. The AI named the result from memory first (M) and then read the abstract.
- terms: not read; nothing was downloaded
- first named by: the AI (description of the models behind the information estimates, 2026-11-30; decision record, entry 423)
- used in: `Ad hoc/2026-11-30 Models behind the information estimates/description (written by the AI, 2026-11-30).md`, section 4.3; `Data collection pipeline.md`, section 5, addition of 2026-11-30
- note: the abstract states that for a nondecreasing submodular function z with z of the empty set equal to 0 and at most K elements, a greedy heuristic always gives a value of at least 1 − ((K − 1)/K)^K times the optimal value, with the limiting value (e − 1)/e. It is cited for how far a greedy order can fall short in the simplest case. The price queue's case differs (a company can cost more than one symbol; the weights are measured anew while the queue is worked through), so no bound is claimed for the queue.
- files on disk: none

## S081

- kind: software documentation
- author: Tiingo
- date: no date on the page
- title: Connecting to the Tiingo API Documentation
- publisher: Tiingo
- address: https://www.tiingo.com/documentation/general/connecting
- accessed: 2026-11-30
- how read: C; in the built-in browser; whole page text (4,549 characters)
- terms: see S037 and S022; the Terms of Service were not read
- first named by: the AI, from the page that the student named (S037); read under the student's order of 18:47 on 2026-11-30 (decision record, entry 452)
- used in: `API rules of the data sources.md`, section 3.2
- note: two ways to pass the key: as the parameter token of the address, or as the header Authorization with the word Token before the key. The project uses the header only.

## S082

- kind: web page
- author: Alpha Vantage
- date: no date on the page (a copyright line of 2017 to 2026)
- title: Customer Support
- publisher: Alpha Vantage
- address: https://www.alphavantage.co/support/
- accessed: 2026-11-30
- how read: C; in the built-in browser; whole page text (4,077 characters)
- terms: the page says that using a key means agreeing to the Terms of Service and the Privacy Policy; the address of the terms answered the browser with a file to save and was not read
- first named by: the AI (the documentation page that the student named, S038, points to it); read under the student's order of 18:47 on 2026-11-30 (decision record, entry 452)
- used in: `API rules of the data sources.md`, sections 4.3, 4.4 and 4.6
- note: the free service gives 25 requests a day, and unlimited requests for verified open-source or educational projects; prices are adjusted for splits and cash dividends. The hour at which a day begins is not stated.

## S083

- kind: software documentation
- author: DBnomics
- date: no date on the page
- title: Web API (DBnomics documentation)
- publisher: DBnomics (CEPREMAP)
- address: https://docs.db.nomics.world/web-api/
- accessed: 2026-11-30
- how read: C; in the built-in browser; the main part of the page (6,966 characters); searched for limits, keys and terms
- terms: the page links "Legal Terms"; not read
- first named by: the AI; read under the student's order of 18:47 on 2026-11-30 (decision record, entry 452)
- used in: `API rules of the data sources.md`, section 6
- note: the interface is meant for focused queries, not for whole data sets, and a cache is recommended; no key and no limit on requests are named. The interface's own description (https://api.db.nomics.world/v22/apidocs) answered with the error 502 that evening and was not read.

## S084

- kind: web page
- author: International Monetary Fund
- date: no date on the page (a copyright line of 2026)
- title: IMF API (heading "IMF Data APIs")
- publisher: International Monetary Fund, IMF Data
- address: https://data.imf.org/en/Resource-Pages/IMF-API
- accessed: 2026-11-30
- how read: C; in the built-in browser; whole page text (1,052 characters)
- terms: not read
- first named by: the AI; read under the student's order of 18:47 on 2026-11-30 (decision record, entry 452)
- used in: `API rules of the data sources.md`, section 7
- note: the data are offered through interfaces of SDMX 2.1 and SDMX 3.0; the page names no limit on requests. A further page of the interface needs a sign-in to the portal and was not opened.

## S085

- kind: software documentation
- author: Bank for International Settlements
- date: no date on the page (version 2.1.0)
- title: BIS SDMX RESTful API
- publisher: Bank for International Settlements
- address: https://stats.bis.org/api-doc/v2/
- accessed: 2026-11-30
- how read: C; in the built-in browser; whole page text (2,078 characters) and the description that the page loads (title, text, server and the list of paths)
- terms: the page links "Terms of permitted use of BIS statistics"; not read
- first named by: the AI; read under the student's order of 18:47 on 2026-11-30 (decision record, entry 452)
- used in: `API rules of the data sources.md`, section 8
- note: data queries return data in the form of SDMX 2.1; the server is https://stats.bis.org/api/v2; the page names no key and no limit on requests.

## S086

- kind: data files
- author: Bank for International Settlements
- date: fetched 2026-11-27
- title: Exchange rates against the U.S. dollar by the month, all areas: average of the month, and end of the month
- publisher: Bank for International Settlements
- address: https://stats.bis.org/api/v2/data/dataflow/BIS/WS_XRU/1.0/M...A?format=csv ; https://stats.bis.org/api/v2/data/dataflow/BIS/WS_XRU/1.0/M...E?format=csv
- accessed: 2026-11-27
- how read: fetched through the download gate by `General tools/fetch_economy_series.py` (C); read by program, `General tools/exchange_rates.py`
- terms: not read (S085 names a page of terms of permitted use of BIS statistics)
- first named by: the AI
- used in: `Data source catalogue.md`, section 18; `General tools/exchange_rates.py`
- note: rows 9998 and 9999 of `Data downloads/Download manifest.md`. Entered here on 2026-12-01 (decision record, entry 472); until then the two files stood in the manifest only.
- note (added 2026-12-02; decision record, entries 533 and 534): since stage 16 the file of the monthly averages is also read by `General tools/resolve_non_material_changes.py` (the mean rate of the base year) and by `General tools/price_indexes.py` (only its columns CURRENCY and REF_AREA, to learn which area issues a currency).

## S087

- kind: a document written by a helper agent of the AI from web research (not a source itself: each of its items names its own source by address)
- author: a helper agent (Claude Sonnet 5.5 at maximum effort), started by the AI on 2026-12-01 at 21:21 (the time of its task file)
- date: 2026-12-01
- title: Sources on current liabilities across jurisdictions and filing formats: the report of a helper agent
- publisher: none (a file of this project)
- address: `Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/sources on current liabilities across jurisdictions, report of a helper agent (Sonnet 5.5, 2026-12-01).md`
- accessed: 2026-12-01
- how read: by the helper agent with web search and web fetch tools; the agent says for each page how much of it it read. The AI looked the quotations of the pages that opened in its browser up in the pages' text (S088 to S096; the answers are in the table `Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/quotations of the helper agent looked up in the pages, 2026-12-01 21.51 to 21.55 (answers of look_up_quotations_in_the_open_page.js).tsv`). The pages of ifrs.org did not open in the AI's browser, and the AI opened none of the PDF files: what they say is known from this report only (R).
- terms: not read
- first named by: the AI, for the student's question of 21:02 on 2026-12-01 (decision record, entry 490)
- used in: `Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/note on the answers of 21.02 (written by the AI, 2026-12-01).md`, section 6.1
- note: items used with the mark R: IFRS 18 replaces IAS 1 for annual periods beginning on or after 1 January 2027, with its paragraphs 96 and 101(d) (item 1c); the dates of ESEF (items 3a-iii and 3a-iv); EDINET's Inline XBRL and its taxonomies (items 6a-ii, 6b and 6c); the CSA's notice of 25 June 2026 (item 7c). The report also names sources that the note does not use (items 3a-ii, 4a, 4b, 4c, 5a-ii and 5b-ii).
- files on disk: the report

## S088

- kind: regulation (the text of an accounting standard as adopted in the EU)
- author: European Commission
- date: 2008-12-17
- title: Commission Regulation (EC) No 1274/2008 of 17 December 2008 amending Regulation (EC) No 1126/2008 adopting certain international accounting standards in accordance with Regulation (EC) No 1606/2002 of … (the title as the browser's tab showed it, cut short); its annex holds the text of IAS 1
- publisher: legislation.gov.uk
- address: https://www.legislation.gov.uk/eur/2008/1274/annex/adopted/data.xht?view=snippet&wrap=true
- accessed: 2026-12-01
- how read: R (the helper agent, S087, items 1a and 1b: the text of IAS 1 in full) and C (the AI looked the quotations of paragraphs 60, 63 and 69 up in the page's text in the built-in browser, and read the paragraph number before each; all found; the page's text had 134,004 characters)
- terms: not read
- first named by: the helper agent (S087)
- used in: the note on the answers of 21.02, section 6.1
- note: the EU text of 2008; later amendments of IAS 1 were not read. Paragraph 60: current and non-current assets and liabilities as separate classifications, except when a presentation based on liquidity is reliable and more relevant. Paragraph 63: financial institutions as an example of such entities. Paragraph 69: the four criteria of a current liability.

## S089

- kind: regulation (three sections of Regulation S-X)
- author: U.S. Securities and Exchange Commission (Code of Federal Regulations, title 17, part 210)
- date: the edition of the Code of 2025; the file of § 210.5-02 holds the date 2025-04-01
- title: § 210.5-02 Balance sheets (under the heading Commercial and Industrial Companies); § 210.7-03 Balance sheets (Insurance Companies); § 210.9-03 Balance sheets (Bank Holding Companies)
- publisher: U.S. Government Publishing Office, govinfo.gov
- address: https://www.govinfo.gov/content/pkg/CFR-2025-title17-vol3/xml/CFR-2025-title17-vol3-sec210-5-02.xml ; https://www.govinfo.gov/content/pkg/CFR-2025-title17-vol3/xml/CFR-2025-title17-vol3-sec210-7-03.xml ; https://www.govinfo.gov/content/pkg/CFR-2025-title17-vol3/xml/CFR-2025-title17-vol3-sec210-9-03.xml
- accessed: 2026-12-01
- how read: R (the helper agent, S087, items 2a and 2b) and C (the browser showed each XML file as text; the AI looked the quotations up in it, counted the word "current" in the two rules of insurers and banks, and read each section's number, subject and heading)
- terms: not read (U.S. government publication)
- first named by: the helper agent (S087)
- used in: the note on the answers of 21.02, section 6.1
- note: § 210.5-02 has the heading "Current Liabilities, When Appropriate" and the caption "Total current liabilities, when appropriate."; the word "current" occurs 0 times in § 210.7-03 and 0 times in § 210.9-03 (markup included); § 210.9-03 has "Short-term borrowing."; § 210.7-03 asks that notes payable, bonds, mortgages and similar obligations be stated as "(1) short-term debt and (2) long-term debt including capitalized leases." The U.S. definition of a current liability in the accounting standards was not read.

## S090

- kind: web page
- author: European Securities and Markets Authority (ESMA)
- date: no date read
- title: Electronic Reporting
- publisher: ESMA
- address: https://www.esma.europa.eu/issuer-disclosure/electronic-reporting (the address the helper agent gave, https://www.esma.europa.eu/policy-activities/corporate-disclosure/european-single-electronic-format, leads there)
- accessed: 2026-12-01
- how read: R (the helper agent, S087, items 3a-i, 3b and 3c) and C (the AI looked the quotations up in the page's text: four of the agent's five stand as written; the fifth stands with a space before its closing parenthesis; the page's text had 8,186 characters and holds no "2020")
- terms: not read
- first named by: the helper agent (S087)
- used in: the note on the answers of 21.02, section 6.1
- note: the European Single Electronic Format (ESEF): annual financial reports in XHTML; IFRS consolidated statements tagged with Inline XBRL; the primary statements marked up in detail, the notes in blocks as of 1 January 2022; the taxonomy an extension of the IFRS Accounting Taxonomy

## S091

- kind: web page
- author: Financial Conduct Authority (United Kingdom)
- date: last updated 10/03/2026, as the page prints it
- title: Company annual financial reporting in electronic format
- publisher: FCA
- address: https://www.fca.org.uk/markets/company-annual-financial-reporting-electronic-format
- accessed: 2026-12-01
- how read: R (the helper agent, S087, item 5a-i) and C (the AI looked the quotation up in the page's text: found; 5,034 characters)
- terms: not read
- first named by: the helper agent (S087)
- used in: the note on the answers of 21.02, section 6.1
- note: the group financials of listed issuers prepared under IFRS must be tagged with iXBRL

## S092

- kind: guidance page
- author: not read on the page (a page on GOV.UK on filing accounts with Companies House)
- date: updated 23 October 2026, as the page says
- title: Preparing and filing Companies House accounts
- publisher: GOV.UK
- address: https://www.gov.uk/government/publications/filing-your-companies-house-accounts/life-of-a-company-part-1-accounts (the address the helper agent gave, https://www.gov.uk/government/publications/life-of-a-company-annual-requirements/life-of-a-company-part-1-accounts, leads there)
- accessed: 2026-12-01
- how read: R (the helper agent, S087, item 5a-iii) and C (the AI looked the quotation up in the page's text: found; 79,964 characters)
- terms: not read
- first named by: the helper agent (S087)
- used in: the note on the answers of 21.02, section 6.1
- note: from 1 April 2028 accounts can be filed with Companies House only with commercial software, in iXBRL

## S093

- kind: regulation (a schedule of a statutory instrument of the United Kingdom)
- author: not read on the page (a statutory instrument of the United Kingdom, 2008 No. 410)
- date: 2008 (the helper agent reports a latest amendment shown of 31/12/2020; not checked by the AI)
- title: The Large and Medium-sized Companies and Groups (Accounts and Reports) Regulations 2008, Schedule 1
- publisher: legislation.gov.uk
- address: https://www.legislation.gov.uk/uksi/2008/410/schedule/1
- accessed: 2026-12-01
- how read: R (the helper agent, S087, item 5b-i) and C (the AI looked the three captions up in the page's text: all found; 88,562 characters)
- terms: not read
- first named by: the helper agent (S087)
- used in: the note on the answers of 21.02, section 6.1
- note: balance-sheet Format 1 has "Creditors: amounts falling due within one year", "Total assets less current liabilities" and "Creditors: amounts falling due after more than one year"

## S094

- kind: press release (provisional translation)
- author: Financial Services Agency (Japan)
- date: 2008-03-17, as the page prints it ("March 17, 2008")
- title: FSA launches new electronic corporate disclosure system (EDINET)
- publisher: Financial Services Agency
- address: https://www.fsa.go.jp/en/news/2008/20080317.html
- accessed: 2026-12-01
- how read: R (the helper agent, S087, item 6a-i) and C (the AI looked the quotation up in the page's text: found, with the rest of its sentence; 3,100 characters)
- terms: not read
- first named by: the helper agent (S087)
- used in: the note on the answers of 21.02, section 6.1
- note: filers submit the financial statements of their annual and other securities reports in XBRL "for fiscal years starting in or after April 2008"

## S095

- kind: web page
- author: Ontario Securities Commission
- date: no date on the page
- title: XBRL
- publisher: OSC
- address: https://www.osc.ca/en/xbrl
- accessed: 2026-12-01
- how read: R (the helper agent, S087, item 7a) and C (the AI looked the quotation up in the page's text: found; 3,988 characters)
- terms: not read
- first named by: the helper agent (S087)
- used in: the note on the answers of 21.02, section 6.1
- note: voluntary XBRL filings are supplementary; issuers must file their financial statements in PDF. The page names SEDAR, the filing system before SEDAR+, so it may be old.

## S096

- kind: web page
- author: Alberta Securities Commission
- date: the notice is marked withdrawn, "06/09/2023" as printed (the page does not say whether the day or the month comes first)
- title: Regulatory Instrument Details: 51-323 XBRL Filing Program and Request for Volunteers [CSA Notice] - Withdrawn
- publisher: ASC
- address: https://www.asc.ca/securities-law-and-policy/regulatory-instruments/51-323
- accessed: 2026-12-01
- how read: R (the helper agent, S087, item 7b) and C (the AI looked the heading up in the page's text: it stands there in capitals; the page's table reads "51-323 Withdrawn - XBRL Filing Program and Request for Volunteers Withdrawn - CSA Notice - 06/09/2023"; 854 characters)
- terms: not read
- first named by: the helper agent (S087)
- used in: the note on the answers of 21.02, section 6.1
- note: the page also lists a news release of Jan 19, 2007: "Canada's securities regulators launch eXtensible Business Reporting Language (XBRL) voluntary filing program"

## S097

- kind: web pages
- author: The Philippine Stock Exchange, Inc.
- date: the page shows the annual report "For the fiscal year ended : Dec 31, 2025"; no date of the page read
- title: PSE EDGE, Company Information and Financial Reports of company 197 (First Philippine Holdings Corporation)
- publisher: edge.pse.com.ph
- address: https://edge.pse.com.ph/companyInformation/form.do?cmpy_id=197 ; https://edge.pse.com.ph/companyPage/financial_reports_view.do?cmpy_id=197
- accessed: 2026-12-01
- how read: C; in the built-in browser at the student's order (decision record, entry 495); the page text of both pages (2,419 and 2,682 characters), read by a line of program in the page; nothing downloaded
- terms: not read
- first named by: the student (message of 23:36:35 on 2026-12-01, with a table of the second page selected)
- used in: `Data source catalogue.md`, section 9.8; the decision record, entry 496
- note: the page of financial reports shows, as an HTML table and not as a document, a short annual summary: "Currency(and units, if applicable) : PHP IN MILLION"; balance sheet items current assets, total assets, current liabilities, total liabilities, retained earnings, stockholders' equity, equity of the parent and book value per share, for the current and the previous year; and an income statement table. Only the summary was read; whether PSE EDGE also offers whole statements, other years or a way for programs to fetch the tables was not looked at.

## S098

- kind: data files
- author: U.S. Securities and Exchange Commission
- date: fetched 2026-12-01 from 22:25
- title: Financial Statement Data Sets, 61 quarterly files (the quarters from 2010q1 to 2026q2 in which the target reports of register row C19 were filed)
- publisher: U.S. Securities and Exchange Commission
- address: https://www.sec.gov/files/dera/data/financial-statement-data-sets/ plus the quarter's file name (for example 2012q1.zip); each address is in its row of `Data downloads/Download manifest.md`
- accessed: 2026-12-01
- how read: fetched by `General tools/current_liabilities_from_balance_sheet_lines.py` through the download gate with the student's contact text (C); read as streams (members sub.txt, pre.txt and num.txt), nothing unpacked
- terms: not read; the fair-access rule was read (S005)
- first named by: the AI (proposal 2; decision record, entries 493 and 494)
- used in: register row C19; `Processed data/Current liabilities from balance-sheet lines/`; `Data source catalogue.md`, section 9.1; `Data collection pipeline.md`, section 17
- note: 5,569,617,536 bytes together; kept on the student's order of 23:36 on 2026-12-01 ("Retain the 61 SEC files for now. List them as data sources."; entry 495)
- files on disk: the 61 files in `Data downloads/SEC financial statement data sets/`, beside `2026q3.zip` (S053)

## S099

- kind: data file
- author: Bank for International Settlements
- date: fetched 2026-11-27
- title: Consumer prices by the month, index, all areas (data set WS_LONG_CPI, unit 628)
- publisher: Bank for International Settlements
- address: https://stats.bis.org/api/v2/data/dataflow/BIS/WS_LONG_CPI/1.0/M..628?format=csv
- accessed: 2026-11-27 (the download); read by program for stage 16 on 2026-12-02
- how read: fetched through the download gate by `General tools/fetch_economy_series.py` (C); read by program: `General tools/build_measure_tables.py` (the economy table, series kept beside the measures) and, since 2026-12-02, `General tools/price_indexes.py`
- terms: not read (S085 names a page of terms of permitted use of BIS statistics)
- first named by: the AI
- used in: `General tools/price_indexes.py`; `Processed data/Non-material changes/` (the levels at the prices of the base year and the real changes of stage 16); `Data collection pipeline.md`, section 20
- note: row 9995 of `Data downloads/Download manifest.md`; entered here on 2026-12-02 (decision record, entries 533 and 534); until then the file stood in the manifest only. The file marks the index of the United States for October 2025 as missing (the value NaN with the status M); no other month of a row currency of the company table is missing between its first and its last month from 2000 on. `Non-material changes settings.tsv` says what the programs do with that month.
- files on disk: `Data downloads/BIS/consumer prices by the month index all areas (2026-11-27).csv`

## S100

- kind: accounting standards, named and not read
- author: Financial Accounting Standards Board (United States); International Accounting Standards Board
- date: the standards' first fiscal years as the AI recalls them: revenue 2018, leases 2019, equity investments at fair value 2018, expected credit losses 2020 to 2023, IFRS 9 2018, IFRS 17 2023, long-duration insurance contracts 2023
- title: ASC 606 and IFRS 15 (revenue from contracts with customers); ASC 842 and IFRS 16 (leases); ASU 2016-01 (equity investments at fair value through net income); ASU 2016-13 (expected credit losses); IFRS 9 (financial instruments); IFRS 17 (insurance contracts); ASU 2018-12 (long-duration insurance contracts); ASC 260 (earnings per share: share counts restated for a split)
- publisher: Financial Accounting Standards Board; IFRS Foundation
- address: none read
- accessed: not accessed
- how read: M; the AI named these rules, their first years, what each changed, and the tags that mark them from its memory. No text of a standard and no list of tags was read for this work
- terms: not applicable
- first named by: the AI (stage 16; decision record, entries 533 and 534)
- used in: `General tools/comparatives_from_reports.py` (the list RULES and its tag patterns); `General tools/resolve_non_material_changes.py`; `Data collection pipeline.md`, section 20; `Measures catalogue.md`, sections 6 and 13.13
- note: what the files on disk show about these statements is in `Data collection pipeline.md`, section 20.5: the calendar years in which the companies' annual reports first use the tags of each rule. That count supports the first years named here; it does not show what a standard says. Statements that rest on this block alone: that operating lease payments stay in cash from operations under U.S. standards; that international standards put the repayment of lease liabilities among the financing cash flows; that a company may apply the revenue rule and the lease rule without restating the year before; that weighted average share counts are restated for a split.

## S101

- kind: web page (release calendar)
- author: Bank for International Settlements
- date: no date on the page; its 944 entries have release days from 2022-09-30 to 2027-05-27
- title: Release calendar of BIS statistics
- publisher: Bank for International Settlements (BIS Data Portal)
- address: https://data.bis.org/release-calendar
- accessed: 2026-12-02
- how read: C; in the built-in browser. An excerpt was kept as extracted text by `General tools/keep_page_text.py`; the kept file says how its text was taken out of the page and what was left out, and holds the SHA-256 that a script computed inside the page for the same text
- terms: not read
- first named by: the AI (the list of calendars in the open questions of 2026-12-02); read under the student's order of entry 539 and answer of entry 541 of the decision record
- used in: `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/measure_delays_from_the_kept_release_calendars.py`; `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`, section 8
- note: the address that the AI remembered (www.bis.org/statistics/relcal.htm) led to this page. The page says of its days: "Data are released no later than the specified date." Each entry has a topic, a release day, a kind of release and the period it is for. Kept: 182 of the 944 entries, those of the topics TOTAL_CREDIT (credit to the non-financial sector, the data set of E01 and E02 by the quarter), DSR, CPI, CBPOL, XRU and EER; for the last three only the earliest entry of each period. Counted from the kept file: credit and debt service ratios 6 months after the quarter in each of 13 past releases (2023-Q1 to 2026-Q1); consumer prices 1 month after the month in each of 32 past releases (2024-03 to 2026-10); policy rates and bilateral exchange rates 1 month in 31 of 32 past first releases and 0 months in one. The calendar holds no release before 2022-09-30, and none of these six topics before 2023-09-18.
- files on disk: `Pages kept as extracted text/BIS/Release calendar of BIS statistics, entries of six topics (kept on 2026-12-02 at 18.32).txt` (SHA-256 403cfad5e2ff58e071e28a5837252d8f143287acf2f64b1b2dfb21d9c65f7b8a)

## S102

- kind: web pages (release schedule of two years)
- author: U.S. Bureau of Economic Analysis
- date: no date on the pages; the schedules of the years 2025 and 2026
- title: Release Schedule (the page of the year 2026 and the page "2025 Schedule")
- publisher: U.S. Bureau of Economic Analysis
- address: https://www.bea.gov/news/schedule/full and https://www.bea.gov/news/schedule/full-2025
- accessed: 2026-12-02
- how read: C; in the built-in browser. An excerpt was kept as extracted text by `General tools/keep_page_text.py`; the kept file says how its text was taken out of the page and what was left out, and holds the SHA-256 that a script computed inside the page for the same text
- terms: not read
- first named by: the AI (the list of calendars in the open questions of 2026-12-02); read under the student's order of entry 539 and answer of entry 541 of the decision record
- used in: `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/measure_delays_from_the_kept_release_calendars.py`; `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`, section 8
- note: kept: every row that names "Personal Income and Outlays", "Gross Domestic Product" or "GDP (": 28 of the 66 release rows of 2026 and 25 of the 58 of 2025. Of the kept rows, 10 of 2026 and 2 of 2025 are marked "New Date", and the advance estimate of GDP of the third quarter of 2025 is marked "Cancelled". Counted from the kept files: personal income and outlays 1 month after the month in 18 of 24 months, 2 months in 4 and 3 months in 2 (September and October 2025); first estimate of GDP 1 month after the quarter in 6 of 8 quarters, 2 months in one and 3 months in one (the third quarter of 2025). The pages hold no schedule of a year before 2025; a page for 2027 exists and was not read.
- files on disk: `Pages kept as extracted text/BEA/Release schedule of 2026, rows on GDP and on personal income and outlays (kept on 2026-12-02 at 18.33).txt` (SHA-256 dc287f6591652d6c0fed5f1cd08129fdba7ecc811c57216c537328cf3b882c4b); `Pages kept as extracted text/BEA/Release schedule of 2025, rows on GDP and on personal income and outlays (kept on 2026-12-02 at 18.33).txt` (SHA-256 4481889cad85643bc3ad367db18fcc1882a2d16da684b4f1db773496edc61258)

## S103

- kind: web page (release schedule)
- author: U.S. Bureau of Labor Statistics
- date: no date on the page; releases from 2026-10-21 to 2027-10-20
- title: Schedule of Releases for the Usual Weekly Earnings of Wage and Salary Workers
- publisher: U.S. Bureau of Labor Statistics
- address: https://www.bls.gov/schedule/news_release/wkyeng.htm
- accessed: 2026-12-02
- how read: C; in the built-in browser. An excerpt was kept as extracted text by `General tools/keep_page_text.py`; the kept file says how its text was taken out of the page and what was left out, and holds the SHA-256 that a script computed inside the page for the same text
- terms: not read
- first named by: the AI (the list of calendars in the open questions of 2026-12-02); read under the student's order of entry 539 and answer of entry 541 of the decision record
- used in: `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/measure_delays_from_the_kept_release_calendars.py`; `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`, section 8
- note: kept: the 5 rows of the schedule (third quarter of 2026 to third quarter of 2027), each released 20 or 21 days after the end of its quarter, which is 1 month in whole months; 1 of the 5 releases lay before the day of the reading. The page links to schedules of earlier years and names a calendar file; neither was read or fetched.
- files on disk: `Pages kept as extracted text/BLS/Schedule of releases for the usual weekly earnings of wage and salary workers (kept on 2026-12-02 at 18.34).txt` (SHA-256 508671c28594a6deb4f5dd7cabca9be75556f7f7611a8278d35f78d63a44a3b8)

## S104

- kind: web page
- author: International Monetary Fund
- date: no date on the page (a copyright line of 2026)
- title: World Economic Outlook Databases
- publisher: International Monetary Fund
- address: https://www.imf.org/en/publications/sprolls/world-economic-outlook-databases
- accessed: 2026-12-02
- how read: C; in the built-in browser. An excerpt was kept as extracted text by `General tools/keep_page_text.py`; the kept file says how its text was taken out of the page and what was left out, and holds the SHA-256 that a script computed inside the page for the same text
- terms: not read
- first named by: the AI (the list of calendars in the open questions of 2026-12-02); read under the student's order of entry 539 and answer of entry 541 of the decision record
- used in: `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/measure_delays_from_the_kept_release_calendars.py`; `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`, section 8
- note: the page says that the database is made in a twice-yearly exercise and published with the reports of April and of September or October, and that since October 2025 it is found through the IMF's data portal. The page showed no list of editions and no publication day. Kept: 3 of its 7 lines of visible text.
- files on disk: `Pages kept as extracted text/IMF/World Economic Outlook databases, the page's text on when the database is made (kept on 2026-12-02 at 18.34).txt` (SHA-256 6ed24c8a9aca194f14561b810ce068cb4287ea78e2b77aeb2c15db9071a86501)

## S105

- kind: web page (list of reports)
- author: International Monetary Fund
- date: no date on the page; its list runs to the report of 2026-10-13
- title: World Economic Outlook Reports
- publisher: International Monetary Fund
- address: https://www.imf.org/en/publications/weo
- accessed: 2026-12-02
- how read: C; in the built-in browser. An excerpt was kept as extracted text by `General tools/keep_page_text.py`; the kept file says how its text was taken out of the page and what was left out, and holds the SHA-256 that a script computed inside the page for the same text
- terms: not read
- first named by: the AI (the list of calendars in the open questions of 2026-12-02); read under the student's order of entry 539 and answer of entry 541 of the decision record
- used in: `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/measure_delays_from_the_kept_release_calendars.py`; `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`, section 8
- note: the list has 10 pages of 10 reports each; pages 1 to 7 were read: 70 reports with days from 2009-07-08 to 2026-10-13. Kept: the day, the title and the address of each of the 70. Counted from the kept file for the years 2010 to 2026: the year's report of spring has a day in April in 16 years and in March in one; the report of autumn in October in 15 years and in September in two. The day is the one the page shows beside a report; for some reports the address of the report holds another day (for the report of April 2020 the page shows April 6 and the address 2020/04/14), so the day on the page is not in every case the day on which the database came out. Which report first holds an economy's value of the year before as an actual value is not on the page.
- files on disk: `Pages kept as extracted text/IMF/World Economic Outlook reports, the list of reports with their days, 2009 to 2026 (kept on 2026-12-02 at 18.37).txt` (SHA-256 86a6643d5d37ce049f2a649282569b50ab6baf879f95c1e107d6787bb3a24e80)

## S106

- kind: web page (data set)
- author: International Monetary Fund
- date: no date on the page (a copyright line of 2026)
- title: Global Debt Database
- publisher: International Monetary Fund (DataMapper)
- address: https://www.imf.org/external/datamapper/datasets/GDD
- accessed: 2026-12-02
- how read: C; in the built-in browser. An excerpt was kept as extracted text by `General tools/keep_page_text.py`; the kept file says how its text was taken out of the page and what was left out, and holds the SHA-256 that a script computed inside the page for the same text
- terms: not read
- first named by: the AI (the list of calendars in the open questions of 2026-12-02); read under the student's order of entry 539 and answer of entry 541 of the decision record
- used in: `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/measure_delays_from_the_kept_release_calendars.py`; `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`, section 8
- note: on 2026-12-02 the page names its private debt and its public debt indicators with the years "1950 - 2024" and its latest monitor as "2025 Global Debt Monitor" (a PDF file, not fetched). It states no day of an update. So the values of 2025 were not on the page 11 months after the end of that year. Kept: 5 of its 65 lines of visible text. The download gate was refused by this host on an earlier day; the browser was not.
- files on disk: `Pages kept as extracted text/IMF/Global Debt Database, the years its page names and its latest monitor (kept on 2026-12-02 at 18.37).txt` (SHA-256 f66aae85de0c3befc25b653eef64dc65786228c6ce9a7e692c97b4adf8102ef0)
- note (added 2026-12-02; decision record, entries 557 and 558): the student read the file "2025 Global Debt Monitor" and found that it bears the month September 2025 and no day; the AI has not opened the file. The months in which the values of 2020 to 2024 were published are dated by five blogs of the IMF (S116).

## S107

- kind: web page (list of data updates)
- author: World Bank
- date: no date on the page; its updates run from December 2010 to December 2024
- title: Data Updates and Errata
- publisher: World Bank Data Help Desk
- address: https://datahelpdesk.worldbank.org/knowledgebase/articles/906522-data-updates-and-errata
- accessed: 2026-12-02
- how read: C; in the built-in browser. An excerpt was kept as extracted text by `General tools/keep_page_text.py`; the kept file says how its text was taken out of the page and what was left out, and holds the SHA-256 that a script computed inside the page for the same text
- terms: not read
- first named by: the AI (the list of calendars in the open questions of 2026-12-02); read under the student's order of entry 539 and answer of entry 541 of the decision record
- used in: `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/measure_delays_from_the_kept_release_calendars.py`; `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`, section 8
- note: the page lists 106 updates of the World Development Indicators under headings of a month and a year, and says that from January 2025 the announcements are in new release notes. The address that the AI remembered for those notes (datatopics.worldbank.org/world-development-indicators/release-note/) answered with the HTTP status 403 and was not read. Kept: 21 sentences. Counted from the kept file: the national accounts of a year were released in July of the next year for 11 of the 14 data years 2010 to 2023 and in June for 3. The page names monetary indicators, to which domestic credit to the private sector belongs, together with the July update in the six years 2012 to 2017, and in August 2016 an update of all monetary series for 2015.
- files on disk: `Pages kept as extracted text/World Bank/Data updates and errata of the World Development Indicators, sentences on yearly national accounts and monetary data (kept on 2026-12-02 at 18.39).txt` (SHA-256 2381b7ff7826aa2a3e941e44e43eada9a9dfb7a35a13d488a3c12feea57768ab)
- note (added 2026-12-02; decision record, entry 554): the address named above as answering with the status 403 was one that the AI remembered wrongly. The release notes stand at another address, which this page links; they were read, and two of them are kept (S115).

## S108

- kind: web page (release dates)
- author: Organisation for Economic Co-operation and Development
- date: 19 November 2026; updated on 24 November 2026
- title: Release dates for OECD statistics news releases
- publisher: OECD
- address: https://www.oecd.org/en/data/insights/statistical-releases/release-dates-for-oecd-statistics-news-releases.html
- accessed: 2026-12-02
- how read: C; in the built-in browser. An excerpt was kept as extracted text by `General tools/keep_page_text.py`; the kept file says how its text was taken out of the page and what was left out, and holds the SHA-256 that a script computed inside the page for the same text
- terms: not read
- first named by: the AI (the list of calendars in the open questions of 2026-12-02); read under the student's order of entry 539 and answer of entry 541 of the decision record
- used in: `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/measure_delays_from_the_kept_release_calendars.py`; `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`, section 8
- note: the page gives release days of 2026 by kind of news release and does not say which quarter or month a day is for. Kept: the days of the sections on household income ("Growth and economic well-being": 4 days), OECD GDP growth (4 days), G20 GDP growth (5 days) and inflation (12 days). The OECD's site had refused the download gate on 2026-11-25; the browser was not refused.
- files on disk: `Pages kept as extracted text/OECD/Release dates for OECD statistics news releases, sections on household income, GDP and inflation (kept on 2026-12-02 at 18.40).txt` (SHA-256 bcfcc21bcfffdaf5da0ed10b2f3665f11e648fdea401ac572e65ae45f49f58dc)

## S109

- kind: web page (list of news releases)
- author: Organisation for Economic Co-operation and Development
- date: the entries read have days from 15 October to 19 November 2026
- title: Insights (OECD Data Insights), the list under the heading "Statistics news releases"
- publisher: OECD
- address: https://www.oecd.org/en/data/insights.html
- accessed: 2026-12-02
- how read: C; in the built-in browser. An excerpt was kept as extracted text by `General tools/keep_page_text.py`; the kept file says how its text was taken out of the page and what was left out, and holds the SHA-256 that a script computed inside the page for the same text
- terms: not read
- first named by: the AI (the list of calendars in the open questions of 2026-12-02); read under the student's order of entry 539 and answer of entry 541 of the decision record
- used in: `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/measure_delays_from_the_kept_release_calendars.py`; `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`, section 8
- note: kept: 3 of the 8 entries that the list showed, those that name GDP growth, household income or inflation. They tie three release days of S108 to their periods: GDP growth of the third quarter of 2026 on 2026-11-19 (2 months after the quarter), household income of the second quarter of 2026 on 2026-11-16 (5 months), inflation of September 2026 on 2026-11-06 (2 months).
- files on disk: `Pages kept as extracted text/OECD/Insights page, three news releases of November 2026 with the period each names (kept on 2026-12-02 at 18.40).txt` (SHA-256 b096df41bb5145f9c6b3f0eee3401c55c335e84b374432fd05d14138cb1ce931)

## S110

- kind: web page (release calendar)
- author: Eurostat
- date: no date on the page; the week of 28 September to 2 October 2026
- title: Release calendar
- publisher: Eurostat (European Commission)
- address: https://ec.europa.eu/eurostat/news/release-calendar?start=1790546400000&type=dayGridWeek
- accessed: 2026-12-02
- how read: C; in the built-in browser. An excerpt was kept as extracted text by `General tools/keep_page_text.py`; the kept file says how its text was taken out of the page and what was left out, and holds the SHA-256 that a script computed inside the page for the same text
- terms: not read
- first named by: the AI (the list of calendars in the open questions of 2026-12-02); read under the student's order of entry 539 and answer of entry 541 of the decision record
- used in: `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/measure_delays_from_the_kept_release_calendars.py`; `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`, section 8
- note: the calendar shows one week at a time. Three weeks were opened (30 November to 4 December 2026, 5 to 9 October 2026, 28 September to 2 October 2026); the last holds the entry "First release sector accounts (households and businesses), Q2/2026" on 2026-10-02, which is 94 days or 4 whole months after the quarter. Kept: the 6 entries of the theme "Economy and finance" of that week. No other release of the sector accounts was read. The page showed a notice on cookies, which was neither accepted nor refused.
- files on disk: `Pages kept as extracted text/Eurostat/Release calendar, week of 28 September to 2 October 2026, theme Economy and finance (kept on 2026-12-02 at 18.42).txt` (SHA-256 0dd64669f5f5ed8e809c87385cb53e0103526479e01fcdf5c4576f8a4ecd8d38)

## S111

- kind: web page (release calendar)
- author: National Bureau of Statistics of China
- date: 2025-12-26, as the bureau's list of calendars dates it
- title: Regular Press Release Calendar of NBS in 2026
- publisher: National Bureau of Statistics of China
- address: https://www.stats.gov.cn/english/PressRelease/ReleaseCalendar/202512/t20251226_1962154.html
- accessed: 2026-12-02
- how read: C; in the built-in browser. An excerpt was kept as extracted text by `General tools/keep_page_text.py`; the kept file says how its text was taken out of the page and what was left out, and holds the SHA-256 that a script computed inside the page for the same text
- terms: not read
- first named by: the AI (the list of calendars in the open questions of 2026-12-02); read under the student's order of entry 539 and answer of entry 541 of the decision record
- used in: `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/measure_delays_from_the_kept_release_calendars.py`; `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`, section 8
- note: reached from the bureau's list of calendars (https://www.stats.gov.cn/english/PressRelease/ReleaseCalendar/), which names a calendar for each year back to 2017 at least; only the calendar of 2026 was read. Kept: the heading row, the rows on the national economic performance, the consumer price index and the quarterly report on households' income and consumption expenditure, and notes 1 to 3 of 15. Note 1 says that the dates are preliminary; note 2 that a release presents the data of the month, quarter or year before. Counted from the kept file: the quarterly report on households' income comes 15 to 19 days after the quarter in each of its 4 releases of 2026, which is 1 whole month.
- files on disk: `Pages kept as extracted text/National Bureau of Statistics of China/Regular press release calendar of 2026, rows on the economy, consumer prices and household income (kept on 2026-12-02 at 18.43).txt` (SHA-256 d3ada47c97fd3721cdc2288ef9554006192f1d06913a4f3ba1254a91f51ba238)

## S112

- kind: web pages (release schedules of 17 years)
- author: U.S. Bureau of Labor Statistics
- date: no date on the pages; the schedules of the years 2010 to 2026
- title: Schedule of Releases for 2010 (and each year to 2016); Schedule of Selected Releases 2017 (and each year to 2026)
- publisher: U.S. Bureau of Labor Statistics
- address: https://www.bls.gov/schedule/2010/home.htm and the same address with each year to 2026; they are linked from https://www.bls.gov/bls/archived_sched.htm
- accessed: 2026-12-02
- how read: C; in the built-in browser. Excerpts were kept as extracted text by `General tools/keep_page_text.py`, one file for each page; each kept file says how its text was taken out and what was left out, and holds the SHA-256 that a script computed inside the page for the same text
- terms: not read
- first named by: the AI; read under the student's order of entry 553 of the decision record ("Read older schedules")
- used in: `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`, section 10.5
- note: kept from each page: the rows whose release names the usual weekly earnings, 4 a year, 68 in all, for the fourth quarter of 2009 to the third quarter of 2026. The days are the real days of past releases: the third quarter of 2013 stands on 2013-11-01 and the third quarter of 2025 on 2025-12-04. The page of 2026 names its first release "Annual 2025" and has no row for the fourth quarter of 2025. The list of prior years reaches back to 2000; the years before 2010 were not read.
- files on disk: `Pages kept as extracted text/BLS/` (17 files whose names begin with "Schedule of releases of"; the SHA-256 of each stands in `Pages kept as extracted text/List of pages kept.tsv`)

## S113

- kind: web pages (release calendars of nine years)
- author: National Bureau of Statistics of China
- date: each calendar carries the day of its posting in the bureau's list; the calendars of the years 2017 to 2025
- title: Regular Press Release Calendar of NBS in 2017 (and each year to 2025)
- publisher: National Bureau of Statistics of China
- address: the nine addresses that the bureau's list https://www.stats.gov.cn/english/PressRelease/ReleaseCalendar/ gives for these years; each kept file names its own
- accessed: 2026-12-02
- how read: C; in the built-in browser. Excerpts were kept as extracted text by `General tools/keep_page_text.py`, one file for each page; each kept file says how its text was taken out and what was left out, and holds the SHA-256 that a script computed inside the page for the same text
- terms: not read
- first named by: the AI; read under the student's order of entry 553 of the decision record ("Read older schedules")
- used in: `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`, section 10.5
- note: kept from each page: the heading row, the row on the monthly report on the consumer price index and the row on the quarterly report on income (named "Quarterly Report on Residents Income and Expenditure" until 2023 and "Quarterly Report on Households' Income and Consumption Expenditure" from 2024); for 2025 also the row on the national economic performance. In the calendar of 2017 the quarterly report has no day in January. The days are the bureau's plan for the year, which its notes call preliminary. The calendars of 2015 and 2016 were read and not kept: the AI's filter found no row on the quarterly report on income in them. Calendars before 2015 stand on a further page of the list, which was not opened.
- files on disk: `Pages kept as extracted text/National Bureau of Statistics of China/` (9 files whose names begin with "Regular press release calendar of" and name the years 2017 to 2025; SHA-256 values in `Pages kept as extracted text/List of pages kept.tsv`)

## S114

- kind: web pages (ten pages of a news archive)
- author: U.S. Bureau of Economic Analysis
- date: no date on the pages; rows published from 2010-03-01 to 2026-10-29
- title: Archive (news releases whose title holds the words Personal Income and Outlays)
- publisher: U.S. Bureau of Economic Analysis
- address: https://www.bea.gov/news/archive?field_related_product_target_id=All&created_1=All&title=Personal%20Income%20and%20Outlays&page=0 and the same address with page=1 to page=9
- accessed: 2026-12-02
- how read: C; in the built-in browser. Excerpts were kept as extracted text by `General tools/keep_page_text.py`, one file for each page; each kept file says how its text was taken out and what was left out, and holds the SHA-256 that a script computed inside the page for the same text
- terms: not read
- first named by: the AI; read under the student's order of entry 553 of the decision record ("Read older schedules")
- used in: `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`, section 10.5
- note: the archive lists 20 releases to a page, newest first, each with a day in its column Published. Kept: all 200 rows of the first ten pages, for the months 2010-01 to 2026-09. Seen and not looked into: the row for December 2018 carries the day 2019-02-19; the months January and February 2019 have no row under this title; one row of April 2011 stands twice; the newest row is September 2026 although the schedule of 2026 (S102) names 2026-11-25 for October 2026. The rows of 2025 and 2026 agree with the days of the schedules in S102. The archive's pages for the first estimates of GDP were not read.
- files on disk: `Pages kept as extracted text/BEA/` (10 files whose names begin with "News archive, releases named Personal Income and Outlays"; SHA-256 values in `Pages kept as extracted text/List of pages kept.tsv`)

## S115

- kind: web pages (a list of release notes and two notes)
- author: World Bank
- date: the notes of July 2025 and July 2026
- title: WDI Technical and Release Notes; WDI Quarterly Update: July 2025; WDI Quarterly Update: July 2026
- publisher: World Bank
- address: https://datatopics.worldbank.org/world-development-indicators/release-note-toc.html ; https://datatopics.worldbank.org/world-development-indicators/release-note/jul-2025.html ; https://datatopics.worldbank.org/world-development-indicators/release-note/jul-2026.html
- accessed: 2026-12-02
- how read: C; in the built-in browser. Excerpts were kept as extracted text by `General tools/keep_page_text.py`, one file for each page; each kept file says how its text was taken out and what was left out, and holds the SHA-256 that a script computed inside the page for the same text
- terms: not read
- first named by: the AI; read under the student's order of entry 553 of the decision record ("Read older schedules")
- used in: `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`, section 10.5
- note: the list names 12 release notes, from December 2024 to November 2026. Read: the two notes of July. Each says that the database was updated on July 1 of its year and that the national accounts of the year before were released with it (2024 on 2025-07-01, 2025 on 2026-07-01). Kept: that one line of each note. The list itself and the ten other notes were not kept. This is the page that S107 says could not be read: the address that the AI had remembered was wrong, and the right one, which the help-desk page links, answered the browser.
- files on disk: `Pages kept as extracted text/World Bank/` (2 files whose names begin with "Release note of the World Development Indicators of July"; SHA-256 values in `Pages kept as extracted text/List of pages kept.tsv`)

## S116

- kind: web pages (five articles of a blog)
- author: International Monetary Fund (IMF Blog)
- date: 2021-12-15; 2022-12-12; 2023-09-13; 2024-12-02; 2025-09-17
- title: Global Debt Reaches a Record $226 Trillion; Riding the Global Debt Rollercoaster; Global Debt Is Returning to its Rising Trend; Persistent Fall in Private Borrowing Brings Global Debt Down; Global Debt Remains Above 235% of World GDP
- publisher: International Monetary Fund
- address: https://www.imf.org/en/Blogs/Articles/2021/12/15/blog-global-debt-reaches-a-record-226-trillion ; https://www.imf.org/en/Blogs/Articles/2022/12/12/riding-the-global-debt-rollercoaster ; https://www.imf.org/en/Blogs/Articles/2023/09/13/global-debt-is-returning-to-its-rising-trend ; https://www.imf.org/en/blogs/articles/2024/12/02/persistent-fall-in-private-borrowing-brings-global-debt-down ; https://www.imf.org/en/blogs/articles/2025/09/17/global-debt-remains-above-235-of-world-gdp
- accessed: 2026-12-02
- how read: C; in the built-in browser. The heading, the day and one line of each article were kept as extracted text by `General tools/keep_page_text.py`; each kept file holds the SHA-256 that a script computed inside the page for the same text
- terms: not read
- first named by: the student named the article of 2025-09-17 (decision record, entry 557); that article links the one of 2024-12-02; the AI remembered the addresses of the three earlier ones, and they answered the browser
- used in: `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`, section 10.7
- note: each article gives its figures according to the latest update of the IMF's Global Debt Database, and the article of 2024-12-02 says that the values for 2023 are now available from the just released database. By the student's rule of evidence (entry 557) the day of each article dates the update: the values of 2020 in December 2021, of 2021 in December 2022, of 2022 in September 2023, of 2023 in December 2024, of 2024 in September 2025. Only one line of each article was read for this; the articles were not read whole. No such document was looked for for the values of 2019 and earlier.
- files on disk: `Pages kept as extracted text/IMF/` (5 files whose names begin with "Blog of"; SHA-256 values in `Pages kept as extracted text/List of pages kept.tsv`)

## S117

- kind: web page
- author: International Monetary Fund
- date: no date on the page
- title: World Economic Outlook (WEO) - Frequently Asked Questions
- publisher: International Monetary Fund
- address: https://www.imf.org/en/publications/weo/frequently-asked-questions
- accessed: 2026-12-02
- how read: C; in the built-in browser; the passages around the words "fiscal year" were read (the page's text has 294,775 characters; it was not read whole and nothing of it was kept on disk)
- terms: not read
- first named by: the AI, looking up question Q8 under the student's permission of entry 559 of the decision record
- used in: `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`, section 11
- note: the page does not say under which calendar year a fiscal year of a country is filed in the database. It says that the date of the last update and the notes for a country and series stand in the column of country and series notes of the file by country, and it names the statistical appendix. It explains the series of GDP corresponding to the fiscal year as the GDP over the same months as the fiscal data. The statistical appendix was not read.
- files on disk: none

## S118

- kind: report (a PDF file, the statistical appendix of a publication)
- author: International Monetary Fund
- date: 2026-10-13 (the title in the file's properties: "World Economic Outlook, October 2026; Statistical Appendix; October 13, 2026")
- title: World Economic Outlook, October 2026: Online Statistical Appendix
- publisher: International Monetary Fund
- address: https://www.imf.org/-/media/files/publications/weo/2026/october/english/statsappendix.pdf
- accessed: 2026-12-02
- how read: C; the student downloaded the file by hand after the site refused the download gate with HTTP 403; the AI took it in and searched its extracted text (pdftotext) for the names of three economies and the words "fiscal year"; the 27 pages were not read one by one
- terms: not read
- first named by: the AI (question Q8); the address of the file as downloaded was given by the student (decision record, entry 569)
- used in: `Ad hoc/2026-12-02 Non-material changes resolved, rules on zeros, and the plan for presenting data to models/open questions before the presentation to models is built (written by the AI, 2026-12-02).md`, section 13; `Data collection pipeline.md`, section 25 does not use it
- note: Online Table F gives the reporting period of government finance data as April to March for Hong Kong SAR and Singapore and as October to September for Thailand, and none for their national accounts. Online Table G gives the latest actual year of government finance as 2025/26, 2024/25 and 2024/25. Online Box A1 speaks of Singapore's FY2025 as the year whose budget was carried out through the end of 2025. The places read do not say under which year of the database a fiscal year of the three is filed.
- files on disk: `Data downloads/IMF/ONLINE STATISTICAL APPENDIX - IMF.org.pdf` (not in git); the lines used, as extracted text: `Pages kept as extracted text/IMF/World Economic Outlook of October 2026, online statistical appendix, the lines on the reporting periods of Hong Kong, Singapore and Thailand (kept on 2026-12-02 at 23.06).txt`
