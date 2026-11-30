# API rules of the data sources: what a program of the pipeline must keep to

Variant "Evaluation of AI-designed Investment Models". Written by the AI (Claude Fable 5.2) on 2026-11-30 at the student's order of 18:47 (decision record, entry 452): "Document the API rules or usage instructions in appropriate existing or new helper files so the next time the pipeline is run, the agent does not need to look up documentation again. Include citations in-line and in a references list using the APA format." It is the AI's reading of the providers' pages and of the project's own programs. It is not the student's text, and the student can overrule any part of it.

**Read this before any run that sends a request to an outside service.** For each service it says: which program asks it and with which address; how a key is passed; the limits the service states and the limits the program keeps; what an answer looks like, including the answers that are no data; the terms on use as far as they were read; and what was not read. Section 12 is a short list of steps before a run.

**How to tell what kind of statement a sentence is.**

- A rule of a provider carries a citation with a link, and a quotation carries the section of the page it stands in. The page was read on 2026-11-30 in the app's built-in browser; every quotation below was looked up in the page's text by a line of program (a search for the exact words), and none was typed from memory. Three sentences of one page of the SEC matched only when a no-break space of the page was read as a blank; the answers for all 62 quotations are in `Checks/api rules, quotations looked up in the pages (2026-11-30).tsv`, and `Checks/check_api_rules.py` checks this file against them.
- "Observed" means: seen in the project's own files, with the count that a program printed on 2026-11-30 (`Ad hoc/2026-11-30 Partial run and data quality check/`).
- "The program" means the project's own program; what it does was read from its code on 2026-11-30.
- "Not stated" and "not read" mean exactly that. Nothing is filled in from the AI's memory.

**The pages can change.** Section 13 lists every page with the day it was read, the number of characters of its text and the beginning of the SHA-256 of that text, so that a later reader can see whether a page still says what was read. Limits and prices of the two price providers changed in the past; before a run that depends on a limit, a look at the provider's page costs a minute.

## 1. Rules of the project for every request

These are the student's rules and the AI's working rules of this variant, not rules of a provider. They are listed here so that one file is enough before a run; the entries of `AI use and decision record.md` named beside them hold the student's words.

1. **One program sends requests: `General tools/download_gate.py`.** No other program and no agent fetches a file into `Data downloads/`. The gate fetches only from a host on its list of trusted hosts, screens the file by its content, never overwrites, and writes every accepted file into `Data downloads/Download manifest.md` and `Data downloads/originals.sha256` (entry 18).
2. **One request at a time.** The gate holds a lock while it fetches, and at least 1.1 seconds lie between the starts of two fetches (its constant `SECONDS_BETWEEN_STARTS`).
3. **Keys.** The keys and the contact text are in `Keys (never commit)/`, which git ignores. No program prints them, and they are never written into a record, a manifest, a log copy or the chat. The AI does not open the key files.
   - The first price provider's key is sent as a request header from its file (the gate's option `--auth-header-file`).
   - The second price provider takes its key only in the address. The student permitted that for the collection (entry 399). The gate puts the key into the address for the request alone (option `--key-in-address-file`); the manifest and every output keep the word `KEY_FROM_FILE` in its place.
   - The contact text for the SEC is read from its file by the calling program and passed to the gate (option `--contact`); it is used only as the SEC's User-Agent.
4. **The gate asks twice unless told otherwise.** Before a download it sends a request for the size of the file (method HEAD) and then the request for the file. For a service that counts every request, the calling program passes `--skip-size-request`, as the price tool does.
5. **What the gate sends with a request:** the header `User-Agent` (for the SEC the contact text; for every other host the fixed text "Mozilla/5.0 (compatible; course-project download gate)") and the header `Accept-Encoding: identity`, which asks for an answer that is not compressed.
6. **Disk.** At least 3 GiB stay free; the gate refuses a download that would touch that reserve.
7. **No account, no terms, no payment by the AI.** The student creates accounts and accepts terms. The AI never sends the student's e-mail address to a service other than as the SEC's contact text.
8. **A page or a service that refuses a request is left alone.** The refusal is reported; no other way in is tried.
9. **Downloaded files and `Processed data/` are not committed.** For the price data this is also the provider's rule (section 3.7).

## 2. The services at a glance

| Service | What the pipeline takes from it | Stage and program | Key | Limits the service states | Limits the program keeps |
|---|---|---|---|---|---|
| Tiingo | month-end prices of stocks; the list of its symbols | 13, `General tools/price_collection.py` | yes, as a header | free plan: 500 different symbols a month, 50 requests an hour, 1,000 a day, 1 GB a month ([Tiingo, n.d.-d](https://www.tiingo.com/about/pricing)) | the same three counts; the hour and the day as the last 3,600 and 86,400 seconds; the month on three clocks; 3 seconds between requests |
| Alpha Vantage | month-end prices of symbols that Tiingo cannot take in the month; the list of delisted stocks | 13, the same program; 1, `General tools/build_company_list.py` reads the list | yes, in the address | free key: 25 requests a day ([Alpha Vantage, n.d.-b, "Frequently Asked Questions" section](https://www.alphavantage.co/support/)) | 25 requests in any 24 hours; 3 seconds between requests |
| SEC (EDGAR and data.sec.gov) | every tagged fact of every company (one bulk file); lists of companies and symbols; single filings | 1 to 8, among them `General tools/build_company_list.py`, `General tools/find_company_profit.py`, `General tools/find_item_values.py` | none | at most 10 requests a second; a declared User-Agent ([U.S. Securities and Exchange Commission, 2026, "Fair access" section](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data)) | one request at a time, at least 1.1 seconds apart; the programs that fetch filings pause longer |
| DBnomics | series of the OECD, Eurostat, the BLS, the IMF's International Financial Statistics and China's statistics office, as DBnomics republishes them | 12, `General tools/fetch_economy_series.py` | none | none stated on the page read ([DBnomics, n.d.](https://docs.db.nomics.world/web-api/)) | 50 series a call; 3 seconds between calls |
| IMF (api.imf.org) | debt, quarterly accounts, labor statistics, consumer prices | 12, the same program | none for the calls made | none stated on the page read ([International Monetary Fund, n.d.](https://data.imf.org/en/Resource-Pages/IMF-API)) | one file for all areas; 3 seconds between calls |
| BIS (stats.bis.org) | credit, consumer prices, policy rates, exchange rates | 12, the same program | none | none stated on the page read ([Bank for International Settlements, n.d.](https://stats.bis.org/api-doc/v2/)) | one file for all areas; 3 seconds between calls |
| World Bank (api.worldbank.org) | yearly indicators; public sector debt by the quarter | 12, the same program | none | not read: the help pages could not be opened on 2026-11-30 (section 9) | one file for all areas |
| BEA (apps.bea.gov) | the national accounts as whole flat files | 12, the same program | none | not read (section 10) | one file a fetch |

## 3. Tiingo (the first price provider)

### 3.1 What the program asks

- **Prices of one symbol:** `https://api.tiingo.com/tiingo/daily/<symbol>/prices?startDate=1990-01-01&endDate=<the day of the request>&resampleFreq=monthly&format=csv`, with the header `Authorization` from `Keys (never commit)/tiingo auth header.txt`. The program is `gate_call` in `General tools/price_collection.py`; the file is stored as `Data downloads/Tiingo/monthly prices <symbol> 1990-01-01 to <day>.csv`.
- **The list of symbols:** `https://apimedia.tiingo.com/docs/tiingo/daily/supported_tickers.zip`, without a key. The page says that the list "is updated daily" ([Tiingo, n.d.-c, "1.1.5 Symbology" section](https://www.tiingo.com/documentation/general/overview)). The copy on disk is of 2026-11-25.
- The parameters are those of the provider's page: `startDate` and `endDate` in the form YYYY-MM-DD, `resampleFreq` (daily, weekly, monthly, annually), `sort`, `format` and `columns` ([Tiingo, n.d.-b, "2.1.2 End-of-Day Endpoint" section, tab "Request"](https://www.tiingo.com/documentation/end-of-day)). On the format the page says: "Sets the response format of the returned data. Acceptable values are "csv" and "json". Defaults to JSON." (the same section).
- Another address of the same page, which the pipeline does not use: `https://api.tiingo.com/tiingo/daily/<ticker>` gives a symbol's name, exchange and the first and last date with prices ([Tiingo, n.d.-b, "2.1.3 Meta Endpoint" section](https://www.tiingo.com/documentation/end-of-day)). Whether such a request counts as one of the month's symbols is not stated on the pages read.

### 3.2 The key

- "There are two (2) ways to pass your API token using the REST API." They are "Pass the token directly within the request URL." and "Pass the token in your request headers." ([Tiingo, n.d.-a, "1.2.1 Connecting to the REST API" section](https://www.tiingo.com/documentation/general/connecting)). In the address the parameter is named `token`; in the headers the header is `Authorization` and its value is the word Token, a blank and the key (the same section).
- The project uses the header only (section 1, rule 3). The file `tiingo auth header.txt` holds the one line that is sent.
- "This token is used in place of your username & password throughout the API, so keep it safe like you would your password." ([Tiingo, n.d.-c, "1.1.2 Authentication" section](https://www.tiingo.com/documentation/general/overview)).
- The page names an address for a test of the key that returns no data: `https://api.tiingo.com/api/test` ([Tiingo, n.d.-a, "1.2.1 Connecting to the REST API" section](https://www.tiingo.com/documentation/general/connecting)). The pipeline has not used it. Whether it counts as a request of the hour is not stated.

### 3.3 The limits, and when they start anew

The free plan, named "STARTER" on the page: 500 "Unique Symbols per Month", 50 "Max Requests Per Hour", 1,000 "Max Requests Per Day", 1 GB "Max Bandwidth Per Month". The plan at 30 U.S. dollars a month: 110,654 symbols, 10,000 requests an hour, 100,000 a day, 40 GB ([Tiingo, n.d.-d](https://www.tiingo.com/about/pricing)).

When the counts start anew ([Tiingo, n.d.-c, "1.1.3 Usage Limits" section](https://www.tiingo.com/documentation/general/overview)):

> "Hourly Requests - Reset every hour."
>
> "Daily Requests - Reset every day at midnight EST."
>
> "Monthly Bandwidth - Reset the first of every month at midnight EST."

The same section says: "We do not rate limit to minute or second, so you are free to make your requests as you desire."

What follows, and what does not:

- **Midnight EST is 13:00 on this computer's clock** (EST is 5 hours behind UTC; the computer is 8 hours ahead of UTC). The page writes "EST"; whether the provider moves to daylight saving time in summer is not stated. In summer, midnight of U.S. Eastern daylight time is 12:00 on this computer's clock.
- **Not stated on the pages read:** when the count of different symbols of a month starts anew. The page on limits names the hour, the day and the monthly bandwidth; the count of symbols stands only on the pricing page, as "per Month". That it starts anew on the first of the month at midnight EST, like the bandwidth, is the AI's presumption and is not tested.
- **Not stated:** whether a symbol asked for twice in a month counts once. The word "unique" says so. Observed on 2026-11-30 in the evening, after the month's 500 different symbols had been asked for: six requests for six of those symbols were answered with prices (`Ad hoc/2026-11-30 Partial run and data quality check/answers of the sources to the sampled entries.tsv`). That fits a count of different symbols; it does not show how the provider counts.
- **Not stated:** what the service answers when a limit is passed. No such answer had been seen by 2026-11-30 at 19:00 (543 requests in the log, none refused).

What the program keeps (`General tools/price_collection.py`, constants `LIMITS`, `PROVIDER_CLOCKS`, `PAUSE_SECONDS`, `REST_SECONDS`; function `allowance`):

- 500 different symbols in a calendar month, counted on three clocks (UTC, UTC minus 5 hours, UTC minus 8 hours); the largest count binds, so around the end of a month the program waits until the new month has begun on all three. On this computer's clock the three begin a month at 08:00, 13:00 and 16:00 of its first day. The program was written before the page on limits was read again; by that page the clock is the second one.
- 50 requests in the last 3,600 seconds and 1,000 in the last 86,400 seconds. A count over the last 24 hours is stricter than the provider's count by the calendar day, never looser.
- 3 seconds between two requests. After an answer that names a limit the program leaves the provider alone for 6 hours.
- A symbol counts for the month as soon as it was asked for, whether or not prices came back.

### 3.4 What an answer looks like

- **A table of prices (CSV).** Observed in 498 of 500 files on disk: the first line is `date,close,high,low,open,volume,adjClose,adjHigh,adjLow,adjOpen,adjVolume,divCash,splitFactor`, and the dates go upward. **The order of the columns in the file is not the order of the table on the provider's page**, which lists date, open, high, low, close ([Tiingo, n.d.-b, "2.1.2 End-of-Day Endpoint" section, tab "Response"](https://www.tiingo.com/documentation/end-of-day)). A reader must take a column by its name, never by its place; the project's readers do.
- **The fields** ([Tiingo, n.d.-b, "2.1.2 End-of-Day Endpoint" section, tab "Response"](https://www.tiingo.com/documentation/end-of-day)): `close` and the other three prices are as traded; the four `adj` columns are adjusted; `divCash` is "The dividend paid out on "date" (note that "date" will be the "exDate" for the dividend)."; `splitFactor` is "The factor used to adjust prices when a company splits, reverse splits, or pays a distribution."
- **How prices are adjusted.** "Both raw prices and adjusted prices are available." The method is that of the Center for Research in Security Prices, and "This methodology incorporates both split and dividend adjustments." ([Tiingo, n.d.-b, "2.1.1 Overview" section](https://www.tiingo.com/documentation/end-of-day)).
- **The date of a monthly row is not always a trading day.** With `resampleFreq=monthly` the rows are "monthly: Values returned as monthly data, with days ending on the last standard business day (Mon-Fri) of each month.", and "Note: ONLY DAILY takes into account holidays. All others use standard business days" ([Tiingo, n.d.-b, "2.1.2 End-of-Day Endpoint" section, tab "Request"](https://www.tiingo.com/documentation/end-of-day)). Observed: all 88,780 rows of the 498 files are dated on the last Monday-to-Friday day of their month. So a row dated 2018-03-30 (a market holiday) holds the price of the last day on which the stock traded in that month, and the last row of a stock that stopped trading on the 10th is dated at the end of that month.
- **The last row can be a month that is not over.** "Similarly, if you provide an endDate, and it's midway through the period, we roll-forward the date to capture the whole period." (the same section). Observed: in 73 of the 498 files the last row is dated after the day of the request. The table of stage 14 ends its rows at 2025-11 and its price changes at 2025-12, so no unfinished month enters it; any other use of a price file must leave the last row out or check its date against the day of the request.
- **An answer of two characters, `[]`.** Observed twice (symbols FNGR and LFC, on 2026-11-27): the provider's list holds the symbol, and the answer has no prices. The page says of the list: "The supported_tickers.zip file includes current coverage as well as symbol reservations that we have preserved as we expand our data and licensing access for end customers." ([Tiingo, n.d.-b, "2.1.3 Meta Endpoint" section](https://www.tiingo.com/documentation/end-of-day)). Such a request still uses one of the month's 500 symbols by the program's count. The program keeps the file, logs the request as answered without prices and does not ask again.
- **Prices appear in the evening, U.S. time.** "Most US Equity prices are available at 5:30 PM EST, however exchanges may send corrections until 8 PM EST." ([Tiingo, n.d.-b, "2.1.1 Overview" section](https://www.tiingo.com/documentation/end-of-day)).

### 3.5 Symbols

- "Tiingo's symbol format uses dashes ("-") instead of periods (".") to denote share classes." ([Tiingo, n.d.-c, "1.1.5 Symbology" section](https://www.tiingo.com/documentation/general/overview)). The SEC's list writes share classes with a dash as well (observed: BRK-B).
- The list `supported_tickers.csv` has the columns `ticker,exchange,assetType,priceCurrency,startDate,endDate` and one row for each security that ever used a symbol: 109,422 rows for 107,002 symbols on the copy of 2026-11-25 (observed; `Ad hoc/2026-11-30 Whose prices a price file holds/note (written by the AI, 2026-11-30).md`).

### 3.6 Whose prices an answer holds (found in this project, not stated on the pages read)

A symbol that passed from one security to another is answered with the prices of the security whose row of the list has the latest last date, of whatever kind, a fund included: 498 of 498 price files fit that row. An ended stock whose symbol was given to another security therefore has no prices at this provider under that symbol. The student's rule of 2026-11-30 (entry 446): a price file counts for a company only if it is the company's own. The rule is in force in the table of stage 14; the price tool itself still tests only whether dates share a day (`Work in progress.md`, section of 17:44 on 2026-11-30).

### 3.7 Terms on use

- "For Basic and Power accounts, data is for internal and personal use only. You may not redistribute the data in any form." ([Tiingo, n.d.-c, "1.1.6 Permitted Use of Our Data" section](https://www.tiingo.com/documentation/general/overview)). The pricing page gives the licence of both plans for one person as "Internal Use Only" ([Tiingo, n.d.-d](https://www.tiingo.com/about/pricing)).
- What the project does about it: no price file and no table with the provider's prices is committed, and a document that goes into git does not print the provider's values. Counts of files and months, and statements that two values are equal, are not the provider's data.
- The provider's Terms of Service were not read by the AI. The student created the account and accepted them.

## 4. Alpha Vantage (the second price provider)

### 4.1 What the program asks

- **Prices of one symbol:** `https://www.alphavantage.co/query?function=TIME_SERIES_MONTHLY_ADJUSTED&symbol=<symbol>&datatype=csv&apikey=KEY_FROM_FILE` (`gate_call` in `General tools/price_collection.py`); the file is stored as `Data downloads/Alpha Vantage/monthly prices <symbol> whole history fetched <day> <time>.csv`. The function has no parameter for dates: every answer is the whole history.
- **The list of delisted stocks:** `https://www.alphavantage.co/query?function=LISTING_STATUS&state=delisted&apikey=KEY_FROM_FILE`, fetched once on 2026-11-25. "By default, state=active and the API will return a list of actively traded stocks and ETFs. Set state=delisted to query a list of delisted assets." A parameter `date` asks for the list as of a past day: "Any YYYY-MM-DD date later than 2010-01-01 is supported." The list comes only as CSV: "To ensure optimal API response time, this endpoint uses the CSV format which is more memory-efficient than JSON." ([Alpha Vantage, n.d.-a, "Listing & Delisting Status Utility" section](https://www.alphavantage.co/documentation/)).
- For the prices, "By default, datatype=json. Strings json and csv are accepted with the following specifications: json returns the monthly time series in JSON format; csv returns the time series as a CSV (comma separated value) file." ([Alpha Vantage, n.d.-a, "TIME_SERIES_MONTHLY_ADJUSTED" section](https://www.alphavantage.co/documentation/)).

### 4.2 The key

The page lists the key as a part of the address in every function ("Required: apikey") and shows no other way to pass it ([Alpha Vantage, n.d.-a, "TIME_SERIES_MONTHLY_ADJUSTED" section](https://www.alphavantage.co/documentation/)). The project passes it as section 1, rule 3 says.

### 4.3 The limits

- "We are pleased to provide free stock API service covering the majority of our datasets for 25 API requests per day and unlimited API requests for verified open-source or educational projects." ([Alpha Vantage, n.d.-b, "Frequently Asked Questions" section](https://www.alphavantage.co/support/)).
- **Not stated on the pages read:** at which hour a day begins, and how a project is "verified". Whether this course project could be verified as an educational project is a question for the student and the provider; the AI sends no request of that kind.
- What the program keeps: at most 25 requests in any 86,400 seconds, 3 seconds between two, and 6 hours without a request after an answer that names a limit. The second provider is asked only for symbols that are current in the project's key and that the first provider cannot take in the month.

### 4.4 What an answer looks like

- **A table of prices (CSV).** Observed in 49 files: the first line is `timestamp,open,high,low,close,adjusted close,volume,dividend amount`, and the dates go downward, the newest first. The file has no split factor, so the table of stage 14 builds the price change P01 only from files of the first provider.
- **The date of a row is the last trading day of the month.** "This API returns monthly adjusted time series (last trading day of each month, monthly open, monthly high, monthly low, monthly close, monthly adjusted close, monthly volume, monthly dividend) of the equity specified, covering 25+ years of historical data." ([Alpha Vantage, n.d.-a, "TIME_SERIES_MONTHLY_ADJUSTED" section](https://www.alphavantage.co/documentation/)). Observed: 7,877 of 8,122 rows are dated on the last Monday-to-Friday day of their month; 196 are dated earlier in a finished month (a holiday at the end of the month), and 49 are the first row of a file, the month of the request, which was not over. **The two providers date the same month differently** where the last business day is a holiday: the first provider writes 2018-03-30, the second 2018-03-29.
- **How prices are adjusted.** "We adjust our open, high, low, close, and volume data by both splits and cash dividend events, which is considered an industry standard methodology." ([Alpha Vantage, n.d.-b, "Frequently Asked Questions" section](https://www.alphavantage.co/support/)).
- **Answers that are no prices come with the same success code as prices, as a short text in JSON form.** The program therefore judges an answer by its first characters (`answer_kind` in `General tools/price_collection.py`):
  - a text with the name "Error Message": the provider does not serve the symbol. Observed once (FNGR on 2026-11-30; the text begins "Invalid API call. Please retry or visit the documentation"). Logged as "no such symbol"; the symbol is not asked for again.
  - a text with the name "Note" or "Information": an allowance is used up, or the function needs a paid plan. One such answer came on 2026-11-25; its file was deleted that day, so its words are not on disk. Logged as "limit"; it is no price file, and the symbol stays wanted.
- The provider asks that programs keep its answers as they are: "we ask that your language-specific library/wrapper preserves the content of our JSON/CSV responses in both success and error cases" ([Alpha Vantage, n.d.-b, "Frequently Asked Questions" section](https://www.alphavantage.co/support/)). The gate stores every answer unchanged.

### 4.5 Whose prices an answer holds (found in this project, not stated on the pages read)

As at the first provider, a symbol that passed to another security is answered with the newest holder's prices. An ended symbol that nobody took over is answered with its own history (seen for TCAP). The provider gives no list from which this could be read before a request, so the table of stage 14 tests whether a file's dates lie within the trading dates of the project's key.

### 4.6 Terms on use

"By acquiring and using an Alpha Vantage API key, you agree to our Terms of Service and Privacy Policy." ([Alpha Vantage, n.d.-b, "Claim your Free API Key" section](https://www.alphavantage.co/support/)). The Terms of Service were not read: on 2026-11-30 their address answered the browser with a file to save and not with a page, and the AI downloads no file outside the gate. The student created the key. Until the terms are read, the project treats this provider's data like the first provider's: nothing of it is committed.

## 5. SEC (EDGAR and data.sec.gov)

### 5.1 What the programs ask

| What | Address | Notes |
|---|---|---|
| every tagged fact of every company, one JSON file a company, in one archive | `https://www.sec.gov/Archives/edgar/daily-index/xbrl/companyfacts.zip` | 1,429,381,505 bytes on 2026-11-25; read as a stream, never unpacked |
| the list of companies with symbol and exchange | `https://www.sec.gov/files/company_tickers_exchange.json` | the list of the day; it changes |
| the facts of one company under one tag | `https://data.sec.gov/api/xbrl/companyconcept/CIK##########/<taxonomy>/<tag>.json` | used for single lookups and checks |
| all facts of one company | `https://data.sec.gov/api/xbrl/companyfacts/CIK##########.json` | the same content as the company's file in the archive |
| one fact of every company for one period | `https://data.sec.gov/api/xbrl/frames/<taxonomy>/<tag>/<unit>/<period>.json` | used on 2026-11-25 for counts |
| the filing history of one company | `https://data.sec.gov/submissions/CIK##########.json` | |
| one filing as text | `https://www.sec.gov/Archives/edgar/data/<company number>/<accession number>.txt` | stage 7 |
| the index of all filings of a quarter by form | `https://www.sec.gov/Archives/edgar/full-index/<year>/QTR<n>/form.gz` | |

"Where the ########## is the entity’s 10-digit central index key (CIK), including leading zeros." ([U.S. Securities and Exchange Commission, 2025, "data.sec.gov/submissions/" section](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)).

### 5.2 No key

"These APIs do not require any authentication or API keys to access." ([U.S. Securities and Exchange Commission, 2025, introduction](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)).

### 5.3 Fair access

From the section "Fair access" of the page on access ([U.S. Securities and Exchange Commission, 2026, "Fair access" section](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data)):

> "Current max request rate: 10 requests/second."
>
> "To ensure everyone has equitable access to SEC EDGAR content, please use efficient scripting. Download only what you need and please moderate requests to minimize server load."
>
> "The SEC does not allow botnets or automated tools to crawl the site."
>
> "Please declare your user agent in request headers:"

- The page's sample of declared headers has three lines: User-Agent with the text "Sample Company Name AdminContact@<sample company domain>.com", Accept-Encoding with "gzip, deflate", and Host with "www.sec.gov" (the same section).
- What the project does: the gate refuses a host of the SEC unless a contact text is passed, and sends that text as the User-Agent. The contact text is the student's and stays in its file.
- **A difference from the page's sample:** the gate sends `Accept-Encoding: identity`, not "gzip, deflate". The SEC's servers have answered every request so far. The page gives the three lines as a sample; it does not say that a request without compression is refused.
- "Automated access must comply with SEC.gov’s Privacy and Security Policy, as described in the Developer FAQs." ([U.S. Securities and Exchange Commission, 2025, "Cross Origin Resource Scripting (CORS)" section](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)). That policy and those questions were not read.

### 5.4 When the data change

- "The most efficient means to fetch large amounts of API data is the bulk archive ZIP files, which are recompiled nightly." ([U.S. Securities and Exchange Commission, 2025, "Bulk Data" section](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)). "This ZIP file is updated and republished nightly at approximately 3:00 a.m. ET." (the same page, introduction). 3:00 a.m. U.S. Eastern time is 16:00 on this computer's clock in winter and 15:00 in summer.
- "The companyfacts.zip file contains all the data from the XBRL Frame API and the XBRL Company Facts API" (the same page, "Bulk Data" section). So one company's file in the archive of 2026-11-25 and the same company's answer of a later day differ only by what was filed in between.

### 5.5 What the data are

- Only facts under a standard taxonomy and for the whole filing entity are in these files: the interfaces aggregate facts that "Use a non-custom taxonomy (e.g. us-gaap, ifrs-full, dei, or srt)" and "Apply to the entire filing entity" ([U.S. Securities and Exchange Commission, 2025, "XBRL Data APIs" section](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)). A value that a company reports only under a tag of its own, or only for a segment, is not there.
- Observed form of a company's file: facts, then the taxonomy, the tag, "units", the unit, and under it a list of facts with the names `end`, `val`, `accn`, `fy`, `fp`, `form`, `filed` and, for a flow, `start`.
- **A fact of the cover page is dated on the day it describes, not on the fiscal year end.** The share count of the cover page (tag dei:EntityCommonStockSharesOutstanding) has as its `end` the day of the count, some weeks after the fiscal year end. The item table of stage 6 keeps that day in its column note. A lookup of that fact at the fiscal year end finds nothing (seen on 2026-11-30: the AI's first check looked there and wrongly reported 81,922 rows as not found).
- "The period format is CY#### for annual data (duration 365 days +/- 30 days), CY####Q# for quarterly data (duration 91 days +/- 30 days), and CY####Q#I for instantaneous data." ([U.S. Securities and Exchange Commission, 2025, "data.sec.gov/api/xbrl/frames/" section](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)).
- "CIK numbers remain unique to the filer; they are not recycled." ([U.S. Securities and Exchange Commission, 2026, "CIK" section](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data)). A company number is therefore a safe key; a stock symbol is not (sections 3.6 and 4.5).

## 6. DBnomics

- **What the program asks** (`General tools/fetch_economy_series.py`): one series, `https://api.db.nomics.world/v22/series/<provider>/<data set>/<series>?observations=1`; and the series of a selection, 50 a call, `https://api.db.nomics.world/v22/series/<provider>/<data set>?observations=1&limit=50&dimensions=<the selection as JSON>&offset=<n>`. No key.
- "The Web API of DBnomics is hosted here: https://api.db.nomics.world/v22/." ([DBnomics, n.d., introduction](https://docs.db.nomics.world/web-api/)).
- "It is designed to query focused data, i.e. a subset of the data available on DBnomics, and not to download large datasets." and "It is recommended to add a cache layer to your application to avoid making too many requests to the Web API and to speed up data retrieval." ([DBnomics, n.d., "Usage" section](https://docs.db.nomics.world/web-api/)). The project keeps every answer on disk and asks for nothing that is on disk, which is such a cache.
- **Observed form of an answer:** JSON with the names `_meta`, `dataset` and `series`; under `series`, `docs` is the list of series, each with `series_code`, `dimensions`, `period` and `value`, the last two being lists of equal length. A value that is missing is the text "NA", not a number.
- **Observed on 2026-11-30 in the evening:** two requests for one series each ended without an answer inside the gate's 60 seconds, and the description page of the interface answered with the error 502. The service can be out of reach for a while; a program must take a missing answer as "not answered", never as "no such series".
- **DBnomics is a copy, with its own day of update.** Its copy of the IMF's International Financial Statistics was last updated on 2025-08-25 (`SOURCES.md`, S077). A series taken from DBnomics is named in the tables with the words "as DBnomics holds it".
- **Not read:** the interface's own description page (`https://api.db.nomics.world/v22/apidocs`) answered with the error 502 in the evening of 2026-11-30. The largest number of series a call may ask for is therefore not stated here; the program's 50 worked in 401 fetches on 2026-11-27. The legal terms of DBnomics were not read.

## 7. IMF (api.imf.org)

- **What the program asks:** `https://api.imf.org/external/sdmx/2.1/data/<agency>,<data set>,<version>/<key>`, with an optional `?startPeriod=`. The key has one place for each dimension, separated by points; a star stands for every value and a plus joins several values. The first place is the area. Keys in use: World Economic Outlook `IMF.RES,WEO,9.0.0/*.GGXWDG_NGDP.A`; Global Debt Database `IMF.FAD,GDD,2.0.0/*.*.A`; quarterly accounts `IMF.STA,QNEA,7.0.0/*.B1GQ+P3_S14.*.*.*.Q`; labor statistics `IMF.STA,LS,9.0.0/*.WR+U.IX+PT.*`; consumer prices `IMF.STA,CPI,5.0.0/*.CPI._T.IX.M`. No key was needed for these calls.
- "Our data are available through SDMX 2.1 and SDMX 3.0 APIs." ([International Monetary Fund, n.d., "IMF Data APIs" section](https://data.imf.org/en/Resource-Pages/IMF-API)). The page states no limit on requests. It says that the interface can be explored on another page after signing in to the portal; the AI did not sign in and did not read that page.
- **Observed form of an answer:** XML in the structure-specific form of SDMX 2.1. A `Series` element carries the dimensions as attributes (COUNTRY, INDICATOR, FREQUENCY and, for the quarterly accounts, PRICE_TYPE, S_ADJUSTMENT and TYPE_OF_TRANSFORMATION); its `Obs` elements carry TIME_PERIOD and OBS_VALUE. Periods are written 2000, 2000-Q1 and 2009-M02.
- **Two series of one area can differ only in PRICE_TYPE** (current prices and constant prices). A reader that matches by area, indicator and period alone takes two values for one; the series name of the project's table therefore holds the price type.
- **Observed on 2026-11-30:** one area is asked for by putting its code into the first place of the key, and `?startPeriod=2023-03&endPeriod=2023-03` or `?startPeriod=2019-Q2&endPeriod=2019-Q2` narrows an answer to one period (two such requests were answered).
- **Observed:** the World Economic Outlook's series run on into projections; the file names each area's latest actual year. The interface lists some series without any value. The IMF's other interface, the DataMapper, refused the gate (`SOURCES.md`, S040 and S079).
- Terms: not read. Each data file names the IMF's terms page in a line LICENSE.

## 8. BIS (stats.bis.org)

- **What the program asks:** `https://stats.bis.org/api/v2/data/dataflow/BIS/<data flow>/<version>/<key>?format=csv`. The key is built as at the IMF; the second place is the area in the four data flows in use (WS_TC, WS_LONG_CPI, WS_CBPOL, WS_XRU). No key.
- "This service offers programmatic access to the BIS statistical data and metadata released to the public." and "Users should note that the BIS SDMX API data queries return data in SDMX 2.1 format." ([Bank for International Settlements, n.d., introduction](https://stats.bis.org/api-doc/v2/)). The page states no limit on requests. The path of a data query on that page is `/data/{context}/{agencyID}/{resourceID}/{version}/{key}` on the server `https://stats.bis.org/api/v2` (the same page, "Data queries" section).
- **Observed form of an answer with `format=csv`:** one row for each observation; the dimensions are columns (FREQ, then REF_AREA or BORROWERS_CTY, and further ones that differ by data flow), followed by TITLE or TITLE_TS, TIME_PERIOD, OBS_VALUE and status columns. **The columns differ from one data flow to the next**, in number and in order: a reader must take them by name.
- **Observed on 2026-11-30:** `&startPeriod=2011-05&endPeriod=2011-05` narrows an answer to one period (two such requests were answered).
- Terms: the page links "Terms of permitted use of BIS statistics"; they were not read.

## 9. World Bank (api.worldbank.org)

- **What the program asks:** `https://api.worldbank.org/v2/country/all/indicator/<indicator>?format=json&per_page=<n>&date=<first>:<last>`; for the public sector debt by the quarter also `source=20`, with dates such as `2010Q1:2025Q4`. No key.
- **Observed form of an answer:** a list of two parts. The first is a record with `page`, `pages`, `per_page`, `total`, `sourceid` and `lastupdated`; the second is the list of observations, each with `indicator` (id and name), `country` (a two-letter id and a name), `countryiso3code`, `date` and `value`. A missing value is `null`. **If `pages` is above 1 the answer is not whole**: the request must be repeated with a larger `per_page` or for each page. In the files on disk `pages` is 1.
- **Observed on 2026-11-30:** `https://api.worldbank.org/v2/country/<three-letter code>/indicator/<indicator>?format=json&date=2014` returns the one observation of that area and year; for the debt by the quarter the date is written `2025Q4` and `source=20` is added (two such requests were answered).
- The list holds aggregates of countries next to countries (observed: "Africa Eastern and Southern" with the code AFE); a reader must take areas by the code it wants.
- **Not read:** the World Bank's help pages on this interface could not be opened on 2026-11-30: the browser refused the address `datahelpdesk.worldbank.org` because the site's certificate was for another address. No rule of the World Bank is therefore cited here; what stands above is observed. The terms on use were not read.

## 10. BEA (apps.bea.gov)

- **What the program asks:** the whole flat files `https://apps.bea.gov/national/Release/TXT/NipaDataQ.txt` and `NipaDataM.txt` (about 36 MB each), and the registers `SeriesRegister.txt` and `TablesRegister.txt` in the same folder. No key. The addresses were read from the BEA's download page on 2026-11-25 (`SOURCES.md`, S046).
- **Observed form:** the first line is `%SeriesCode,Period,Value`; a period is written 2000Q1 or 2000M01; **a value has commas between groups of three digits and stands in quotation marks** ("9,799,892"). A reader that splits lines at every comma breaks the value into pieces.
- The BEA's other interface, which needs a key, is not used. No page of rules of the BEA was read.

## 11. Rules for a reader of any of these files

These follow from sections 3 to 10 and from the checks of 2026-11-30.

1. Take a column by its name. The order of columns differs from the provider's page (Tiingo) and from one data flow to the next (BIS).
2. Judge an answer by its content before it is treated as data. Two providers send answers that are no data without an error code (`[]` at Tiingo; a short JSON text at Alpha Vantage).
3. Read a number with its separators. The BEA writes values with commas in quotation marks; a missing value is "NA" at DBnomics and `null` at the World Bank.
4. Do not treat the last row of a monthly price file as a finished month.
5. Do not treat a stock symbol as a company. A company number of the SEC is not given to another filer; a symbol is.
6. Check that an answer is whole (`pages` at the World Bank; the count of series against the selection at DBnomics).
7. Keep the source and the frequency beside every value. A copy at DBnomics, the source itself, a yearly and a quarterly series are different things (the student's rule of entry 415).

## 12. Before a run that sends requests

1. Read `Data collection pipeline.md` (the stage and its program), the newest sections of `Work in progress.md`, and this file's section on the service.
2. Print what is left: `python -I -B "General tools/price_collection.py" plan` for the two price providers (no request is made); `python -I -B "General tools/fetch_economy_series.py" list` for the economy files.
3. Check that no loop runs (`pgrep -fc "[p]rice_collection.py collect"`) and that no file named STOP lies in `Processed data/Price collection/`.
4. Start the stage's own program. Do not send a request by hand, by `curl` or from a notebook: such a request is not in the fetch log, so the program's counts of the hour and the day would be too low.
5. Read the first lines of the program's output: they name the queue and the size of the batch.
6. After the run: build the tables that depend on the new files, run their checks, and write a log entry with the counts that the programs printed.

## 13. The pages as read

All were read in the evening of 2026-11-30, between about 19:05 and 19:35 local time (UTC+8), in the app's built-in browser; the AI did not record the minute of each page. "Characters" is the length of the page's text as the browser gave it (the whole page, or its main part where the page marks one); the last column is the beginning of the SHA-256 of that text. A page that shows other text to a signed-in reader will give another number.

| Page | Address | Date on the page | Characters | SHA-256 begins |
|---|---|---|---|---|
| Tiingo, general overview | https://www.tiingo.com/documentation/general/overview | none | 5,558 | 81f424c4ac7ef3eb |
| Tiingo, connecting | https://www.tiingo.com/documentation/general/connecting | none | 4,549 | 92fb2b63ed3c8b10 |
| Tiingo, end-of-day prices | https://www.tiingo.com/documentation/end-of-day | none | 4,170 (before the tab "Request" was opened) | 35d7fcb7794a6758 |
| Tiingo, pricing | https://www.tiingo.com/about/pricing | none (a copyright line of 2026) | 2,271 | cae640511500d18f |
| Alpha Vantage, documentation | https://www.alphavantage.co/documentation/ | none | 265,389 | 140a60f9b6a8347a |
| Alpha Vantage, support | https://www.alphavantage.co/support/ | none (a copyright line of 2017 to 2026) | 4,077 | ff5ceb4e363f5978 |
| SEC, accessing EDGAR data | https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data | "Last Reviewed or Updated: Nov. 20, 2026" | 10,862 | 551c4f617e9d3a58 |
| SEC, EDGAR interfaces | https://www.sec.gov/search-filings/edgar-application-programming-interfaces | "Last Reviewed or Updated: April 8, 2025" | 5,839 | 76f76137bee41220 |
| DBnomics, Web API | https://docs.db.nomics.world/web-api/ | none | 6,966 | b050bd3e6e27a7a4 |
| IMF, API page | https://data.imf.org/en/Resource-Pages/IMF-API | none (a copyright line of 2026) | 1,052 | d15887773956316f |
| BIS, API description | https://stats.bis.org/api-doc/v2/ | none (version 2.1.0) | 2,078 | 64d540813ccd7749 |

Of the Alpha Vantage documentation, a page of 265,389 characters, the AI read the two sections on the functions in use and the list of contents, and searched the whole text by program for the quotations above. Every other page of the table was read whole, except the SEC's page on access, of which the passages on fair access, on the headers, on business hours and on company numbers were read.

**Not read, and why.**

| What | Why |
|---|---|
| Tiingo's Terms of Service | not opened; the student accepted them with the account |
| Alpha Vantage's Terms of Service | the address answered with a file to save, not with a page |
| the SEC's Privacy and Security Policy and its Developer FAQs | not opened |
| DBnomics, description of the interface (`/v22/apidocs`) and legal terms | error 502 on 2026-11-30; the terms not opened |
| the IMF's page of the interface behind a sign-in, and its terms | the AI does not sign in; the terms not opened |
| the BIS's terms of permitted use | not opened |
| the World Bank's help pages and terms | the help site's certificate was refused by the browser |
| any page of rules of the BEA | not opened |

## 14. What is the student's to decide

Nothing in this file changes a decision. Three points came up while the pages were read; the AI has started nothing on any of them.

1. **The clock of the first provider.** The provider's page says that the daily count and the monthly bandwidth start anew at midnight EST, which is 13:00 on this computer. The run of 2026-12-01 is set for 16:00 (entries 431 and 433), the latest of the three clocks the program keeps. By the page, the new month's allowance would be open from 13:00; the page does not state the clock of the count of symbols.
2. **The free allowance of the second provider.** Its page offers "unlimited API requests for verified open-source or educational projects". Whether to ask the provider for that is the student's choice.
3. **The two unread terms of service** of the price providers.

## References

- Alpha Vantage. (n.d.-a). *API documentation*. Retrieved November 30, 2026, from [https://www.alphavantage.co/documentation/](https://www.alphavantage.co/documentation/)
- Alpha Vantage. (n.d.-b). *Customer support*. Retrieved November 30, 2026, from [https://www.alphavantage.co/support/](https://www.alphavantage.co/support/)
- Bank for International Settlements. (n.d.). *BIS SDMX RESTful API* (Version 2.1.0). Retrieved November 30, 2026, from [https://stats.bis.org/api-doc/v2/](https://stats.bis.org/api-doc/v2/)
- DBnomics. (n.d.). *Web API*. DBnomics documentation. Retrieved November 30, 2026, from [https://docs.db.nomics.world/web-api/](https://docs.db.nomics.world/web-api/)
- International Monetary Fund. (n.d.). *IMF API*. IMF Data. Retrieved November 30, 2026, from [https://data.imf.org/en/Resource-Pages/IMF-API](https://data.imf.org/en/Resource-Pages/IMF-API)
- Tiingo. (n.d.-a). *Connecting to the Tiingo API documentation*. Retrieved November 30, 2026, from [https://www.tiingo.com/documentation/general/connecting](https://www.tiingo.com/documentation/general/connecting)
- Tiingo. (n.d.-b). *End-of-day (EOD) stock price API documentation*. Retrieved November 30, 2026, from [https://www.tiingo.com/documentation/end-of-day](https://www.tiingo.com/documentation/end-of-day)
- Tiingo. (n.d.-c). *General API documentation overview*. Retrieved November 30, 2026, from [https://www.tiingo.com/documentation/general/overview](https://www.tiingo.com/documentation/general/overview)
- Tiingo. (n.d.-d). *Tiingo API pricing*. Retrieved November 30, 2026, from [https://www.tiingo.com/about/pricing](https://www.tiingo.com/about/pricing)
- U.S. Securities and Exchange Commission. (2025, April 8). *EDGAR application programming interfaces (APIs)*. [https://www.sec.gov/search-filings/edgar-application-programming-interfaces](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)
- U.S. Securities and Exchange Commission. (2026, November 20). *Accessing EDGAR data*. [https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data)
