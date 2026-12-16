# Verified Public API Documentation, Versions, Dates, and Usage Handbook

Persistent, crash-safe operational reference compiled directly from live primary provider documentation fetched on **2026-12-11** (every fetch recorded with HTTP status and SHA-256 hash in `Data Downloads/Pipeline data/Download index.tsv`; raw copies stored locally in git-ignored `Data Downloads/Pipeline data/raw/api_docs/` and `raw/terms/`). Committed to Git so every verified endpoint URL, API version, document date, rate limit, authentication rule, and provider quirk survives any computer shutdown.

**Zero secrets appear in this file.** Any required API key or SEC User-Agent stays strictly untracked inside `Secrets/` and is loaded solely in memory at HTTP request time.

**Standing Source Prioritization Rule ("Closeness Principle", Student Decision Entry 159):** All else being equal, always prioritize **primary sources** (fewest transmission hops and lowest corruption risk) and **least restrictive, most efficient sources** first (e.g., direct Federal Reserve Board / BEA / BLS / U.S. Treasury / ECB / Eurostat / BIS / World Bank / OECD / IMF official APIs, SEC EDGAR, and TWSE OpenAPI). Use secondary aggregators (such as DBnomics) or lower-priority fallbacks only when no closer primary source covers the target series, when the closer source prohibits access, or when doing so cleanly adheres to provider bulk-download limits.

---

## 1. Equity Prices, Corporate Actions, Exchange Listings, and Company Fundamentals

### 1.1 SEC EDGAR Data APIs & Nightly Bulk Archives (`sec_edgar`, `sec_edgar_bulk_index`)
- **Is `https://www.sec.gov/search-filings/edgar-application-programming-interfaces` the right reference?** **YES — verified directly on 2026-12-11.** It is the official, latest free-to-use SEC EDGAR data retrieval API reference (`data.sec.gov`), explicitly separated from the filer-submission APIs (companies filing forms).
- **Primary Docs & Verified Dates:**
  - `https://www.sec.gov/search-filings/edgar-application-programming-interfaces` — Page date: **June 6, 2024**; Last Reviewed/Updated: **April 8, 2025** (SHA-256 `a77432aac987...`).
  - `https://www.sec.gov/os/accessing-edgar-data` — Last Reviewed/Updated: **November 20, 2026** (SHA-256 `6dc1e61a...`).
- **Authentication & Rate Limit:** No API key. Mandatory declared `User-Agent` header (`Secrets/SEC_User_Agent`, sent to `*.sec.gov` hosts ONLY). Official max rate: `10 req/s` (pipeline enforces polite `<= 2 req/s` / `min_pause_seconds=0.5`). No CORS.
- **Authoritative Endpoints & Official Efficiency Instructions:**
  - Ticker/CIK/Exchange lookup tables (from Nov. 20, 2026 page): `https://www.sec.gov/files/company_tickers.json`, `https://www.sec.gov/files/company_tickers_exchange.json`.
  - Per-company submissions history (10-digit zero-padded CIK): `https://data.sec.gov/submissions/CIK##########.json`.
  - Per-company whole-entity XBRL facts (all non-custom US-GAAP/IFRS/DEI/SRT concepts in 1 call): `https://data.sec.gov/api/xbrl/companyfacts/CIK##########.json`.
  - Per-company single XBRL concept: `https://data.sec.gov/api/xbrl/companyconcept/CIK##########/<taxonomy>/<tag>.json`.
  - Cross-company XBRL frame (one calendar period `CY####`, `CY####Q#`, or `CY####Q#I`): `https://data.sec.gov/api/xbrl/frames/<taxonomy>/<tag>/<unit>/<period>.json` *(note: frames are unit-specific; a USD-only query misses non-USD foreign filers)*.
  - **SEC's explicitly recommended most efficient bulk downloads** (recompiled nightly ~3:00 a.m. ET; `sec_edgar_bulk_index` marked `read_once=yes`):
    - `https://www.sec.gov/Archives/edgar/daily-index/xbrl/companyfacts.zip`
    - `https://www.sec.gov/Archives/edgar/daily-index/bulkdata/submissions.zip`
- **Data Caveats & Expanded Deducible XBRL / Submissions Coverage:** Under SEC Regulation S-T (Rule 405, Rules 201–202), NOT all filings generate XBRL tags (`isXBRL=0` pre-2009, pre-2017 IFRS `20-F`, non-financial `10-K/A` amendments, and most `6-K` / narrative `8-K` filings) — always cross-check `submissions.zip` `isXBRL` / `isInlineXBRL` flags before treating missing XBRL facts as parser failures. Furthermore, `companyfacts.zip` includes **only whole-entity facts in non-custom taxonomies** (`us-gaap`, `ifrs-full`, `dei`, `srt`), excluding filer custom extension tags and dimensioned axis breakdowns. Note `submissions.zip` contains `1,001,983` members (`996,407` CIKs + `5,576` overflow) and `companyfacts.zip` contains `20,991` CIKs. Deducible non-cover-page US-GAAP/IFRS metrics must follow strict accounting & PIT guards: separate `dei:EntityCommonStockSharesOutstanding` / `dei:EntityPublicFloat` cover-page facts from financial-statement selectors; enforce `filed_date <= buy_month-31` and earliest `filed_date` priority over tag preference across all selectors using an `_UNSET` sentinel so explicit `f_shares=None` never falls back to `f_row` (using `max_stale_months=24` specifically for Reg S-K Item 10(f) Q2-measured `EntityPublicFloat` paired with strict PIT `filed_date <= buy_month-31`, vs `18m` for statements/shares/vol); parse `submissions.zip` earliest original filing dates (`orig_filed_date`) and reject comparative-column rows where `fdt > orig_filed_date` (`sec_comparative_future_concept_rejected = 1,290`), sort `s_rank` by earliest `filed_key`, require `mc[5] == bucket_cur`, and permit sole pre-ASC-606 `SalesRevenueGoodsNet`/`SalesRevenueServicesNet` fallback only under the `dual_partial_line` guard; detect `F-6*` ADR registrations (`has_f6_adr`) in `submissions.zip` and wire `compute_adr_market_cap` (`missing_adr_ratio` fail-closed); use official EDGAR 2-char foreign codes (`E9->KY`, `D0->BM`, etc.) and whole-word description boundaries (`"UNKNOWN"` default); NEVER subtract `us-gaap:OperatingLeaseLiability` from US-GAAP `LongTermDebt`/`LongTermDebtNoncurrent` (ASC 842), NEVER add `LongTermDebtCurrent` onto total `LongTermDebt`, and enforce 3-part accounting debt bounds (`lt_debt <= liabilities * 1.001`, unabsorbed `st_debt <= liabilities_current * 1.001`, `tot_debt <= liabilities * 1.001`, failing closed via `sec_debt_exceeds_liabilities_blocked = 3`); preserve per-concept `public_float_currency` / `buybacks_currency` for non-USD FPIs; and keep TTM ratios strictly `12m` without 3m mixing while populating quarterly `12m_ttm` `revenue_growth_12m` via `rev_12m_by_ym` (`sec_ttm_computed_rows = 1,239`).
- **NOTE on `api.edgarfiling.sec.gov`:** Separate from public read APIs on `data.sec.gov`; hosts EDGAR Next **Filer Submission & Account Management APIs** (requiring filer/user API tokens) and is not a data-retrieval source for this pipeline.

### 1.2 Alpha Vantage (`alpha_vantage`, `keep-private`)
- **Primary Docs & Verified Dates:**
  - `https://www.alphavantage.co/documentation/` (fetched 2026-12-11, HTTP 200, 1,064,397 bytes).
  - `https://www.alphavantage.co/terms_of_service/` (PDF, undated; SHA-256 `88ed3d22...`).
- **Authentication & Rate Limit:** Free personal API key (`Secrets/Alpha_Vantage_API_Key`, sent via query param and strictly redacted in `Download index.tsv`). Free key cap: **`25 req/day`** tracked across runs in `Download index.tsv`; pipeline `min_pause_seconds=1.5`.
- **Live-Verified Paid Tiers (`https://www.alphavantage.co/premium/`, fetched 2026-12-11, HTTP 200, SHA-256 logged in `Download index.tsv`):**
  - `plan15`: **`$49.99/month`** — **`75 API requests/minute`**, **no daily request cap**, plus unlocks full-length daily bars (`TIME_SERIES_DAILY_ADJUSTED`). At polite `60 req/min`, downloads `960` US companies (`1,920` req) in **`32` minutes** and all `10,319` US operating issuers (`20,638` req) in **`5.7` hours** under the exact same verified Alpha Vantage ToS (no delete-on-cancel clause).
  - Higher monthly tiers: `150 req/min` (`$99.99/mo`), `300 req/min` (`$149.99/mo`), `600 req/min` (`$199.99/mo`), `1,200 req/min` (`$249.99/mo`).
- **Base URL & Verified Equity Functions (NEVER call Economic Indicators or Commodities APIs — ToS Section 20 binds those to FRED API ToS):**
  - Base URL: `https://www.alphavantage.co/query`
  - Active/delisted listing CSVs: `function=LISTING_STATUS` (optional `&state=delisted&date=YYYY-MM-DD`; delisted queryable after `2010-01-01`).
  - Monthly OHLCV: `function=TIME_SERIES_MONTHLY&symbol=<SYM>` (free, >25 yrs history).
  - Monthly adjusted close + dividend: `function=TIME_SERIES_MONTHLY_ADJUSTED&symbol=<SYM>` (free; `detect_us_splits_needed_from_monthly_adjusted` checks `nodiv_factor_jump`, `div_month_factor_jump`, `cumulative_factor_drift`, and `terminal_bar_adj_close_mismatch`).
  - Corporate action splits: `function=SPLITS&symbol=<SYM>` (free; 1 request per symbol — required for explicit split flags and split-invariant market cap). Provider `"Information"`/`"Note"` notices are discarded atomically without persisting `adj_dest` or stub `*_splits.json` (`av_stopped_quota=True`), whereas `"Error Message"` (unlisted/bad symbol) writes explicit `"split_source": "adaptive_provider_error_or_notice_skip_splits"` -> `"provider_no_data"`.
  - *Premium-gated (not on free key):* `TIME_SERIES_DAILY` with `outputsize=full`, `TIME_SERIES_DAILY_ADJUSTED`, Realtime Bulk Quotes, Intraday.
- **Usage Scope:** Student confirmed personal non-commercial use and non-affiliation with financial firms (log entries 153, 156); raw price data remains local and git-ignored (`keep-private`).

### 1.3 Taiwan Stock Exchange OpenAPI (`twse_taiwan`, `keep`)
- **Primary Docs & Verified Version:**
  - OpenAPI v1.0 Swagger spec: `https://openapi.twse.com.tw/v1/swagger.json` (fetched 2026-12-11, HTTP 200, `143` endpoints, SHA-256 `6f47523a...`).
  - License: Taiwan Open Government Data License v1.0 (`https://data.gov.tw/license`, dated July 27, 2015, CC BY 4.0–compatible, SHA-256 `2ceffd1b...`) + TWSE Terms (`https://www.twse.com.tw/zh/terms/use.html`, 2023, SHA-256 `f5623e2c...`).
- **Authentication & Rate Limit:** No API key required. All endpoints are HTTP `GET` returning JSON under base URL `https://openapi.twse.com.tw/v1`. Pipeline enforces polite `min_pause_seconds=2.0`.
- **Key Verified Endpoints (from live `swagger.json` — NOTE: OpenAPI v1.0 trading & fundamental endpoints return latest-period snapshots only):**
  - Company directory & listings: `/opendata/t187ap03_L` (`1,098` listed companies, `1962`–`2026`), `/company/newlisting`, `/company/suspendListingCsvAndHtml` (`264` delisted/suspended).
  - Latest-snapshot prices & fundamentals: `/exchangeReport/FMSRFK_ALL` (latest month only, e.g., `11511` = Nov. 2026), `/exchangeReport/BWIBBU_ALL` (latest P/E, P/B, yield), `/opendata/t187ap05_L` (latest monthly revenue, `1,091` rows), `/opendata/t187ap06_L_ci` (income statement, `1,053` rows), `/opendata/t187ap07_L_ci` (balance sheet, `1,053` rows).
- **Live-Verified Multi-Year Historical Endpoints (`www.twse.com.tw` report endpoints; distinguish from `openapi.twse.com.tw/v1/swagger.json` latest snapshots — verify `data.gov.tw` Open Data dataset authorization & mandatory OGDL v1.0 Section 3.2 Exhibit attribution before use):**
  - Historical monthly trading (1 full year = `12` months per request; archive starts `1992/01/01` [ROC `81/01/01`], while close-anchored & split-adjusted study coverage starts `2004-01`/`2004-02`): `https://www.twse.com.tw/exchangeReport/FMSRFK?response=json&date=YYYY0101&stockNo=<CODE>` — returns **unadjusted** `HighestPrice`, `LowestPrice`, `TradeValueA` (exact NT$), `TradeVolumeB` (exact shares, NOT lots), `WeightedAvgPriceAB`, `TurnoverRatio` (`%`; `0.01%` rounding causes extreme `<= 0.05%` implied-share noise -> mask low turnover). `TradeVolumeB / (TurnoverRatio / 100)` reproduces official TWSE `t187ap03_L` issued shares with `0.103%` median relative error when turnover is cleanly populated.
  - Full-market month-end closing prices, sector indices & market breadth (`2004/02/11..2026/11`): `https://www.twse.com.tw/rwd/zh/afterTrading/MI_INDEX?date=YYYYMMDD&type=ALLBUT0999&response=json`.
  - Full-market historical valuation panel (`BWIBBU_d`, `2005/09/02..2026/11`, `P/E`, `DividendYield%`, `P/B`): `https://www.twse.com.tw/exchangeReport/BWIBBU_d?response=json&date=YYYYMMDD&selectType=ALL`. **Critical TWSE Notes caveats:** (1) `P/E` is output as `"-"` whenever `EPS <= 0` or MOPS filings are incomplete (do NOT overwrite loss-making firms with outside snapshots); (2) `DividendYield (%)` includes **stock dividends at par value** plus cash dividends; (3) when no closing trade occurs, `ClosingPrice` can appear as `"0.00"` while valuation ratios still use Article 58-3 reference price; non-NT$10 par stocks carry `*` in `Name`.
  - Full-market annual ex-rights / ex-dividend table (`TWT49U`, starts `2003/05/05`, NOT in `openapi.twse.com.tw/v1/swagger.json` — only pre-event `TWT48U_ALL` is in OpenAPI): `https://www.twse.com.tw/rwd/zh/exRight/TWT49U?startDate=YYYY0101&endDate=YYYY1231&response=json`. **Three critical `TWT49U` rules from official ZH Notes:**
    1. **NEVER extract `最近一次申報每股淨值` / `盈餘` from historical `TWT49U` files:** TWSE populates those columns dynamically with live 2026 Q3 (or final pre-delisting) master values (`92.8%` `reported_year > event_year`), which causes catastrophic future look-ahead leakage if aligned historically!
    2. **`減除股利參考價` (`pxd`) formula already removes BOTH cash and stock dividends:** `(PrevClose - CashDiv) / (1 + StockDivRatio)`, whereas `權值+息值` combines stock-dividend value + cash dividend (`PrevClose - ExRefPrice`). Combined `"權息"` events (`2009–2026`) MUST separate cash vs stock dividends explicitly via `https://www.twse.com.tw/rwd/zh/exRight/TWT49UDetail?STK_NO=<CODE>&T1=<YYYYMMDD>&response=json` (note lowercase `"stat": "ok"` and numeric `'C. (有償) 現金增資'` vs `'按股東持股比例每千股認購'`: `sf = 1 + stk/1000` when `paid_rights == 0`, `(pb - cash_div)/pr` when `paid_rights > 0` and cash dividend is separated, else fail closed as `unresolved_combined_qxi`) — NEVER use `pb / pr` (which bakes cash dividends into split-only prices) or `cash_div = tot`.
    3. **`TWT49U` explicitly excludes capital reductions (`減資`, `TWTAUU` `/exchangeReport/TWTAUU` & `TWTAVUDetail` `/rwd/zh/reducation/TWTAVUDetail?STK_NO=<CODE>&FILE_DATE=<YYYYMMDD>&response=json`, since `2011/01/01`) and par-value changes (`面額變更`, `TWTB8U` `/exchangeReport/TWTB8U`, e.g., NT$10 -> NT$1):** Note `TWTAUU` `詳細資料` uses `"<CODE>  ,<YYYYMMDD>"` and `TWTAVUDetail` uses lowercase `"stat": "ok"`; always extract split-only share-consolidation ratios (`new_per_1000 / 1000.0`, or `stop_close / resume_ref` only on pure `'彌補虧損'`, excluding cash refunds), complete `265/265` polite fetches across `twse_twtauu`, `twse_twtb8u`, open-train `twse_twtauu_detail`, and open-train `twse_twt49u_detail` (`0` errors, `0` locked-test detail queries), mask `implied_shares_fmsrfk` at `monthly_turnover_pct <= 0.05`, and mark any unresolvable jump (`price_ret >= 1.8` or `<= 0.55` paired with inverse `implied_shares_fmsrfk`) explicitly as `unresolved_split` / `intra_month_split_hl_contaminated` (`> 1e-6` split threshold aligned with US), propagating `unresolved_split` and `unresolved_combined_qxi` into `prev_split_vwap_contam` and blocking multi-horizon TW Tier-2 target windows (`target_spans_unresolved_split_break = 437`) so zero `observed_full_month` rows span unresolved breaks.
  - Additional endpoint caveats: `BFT41U` volume (`TradeVolume`) is in **lots (`1,000` shares)** except offshore ETFs/TDRs; `TWTB4U` day-trading stats finalize at **`T+2`**; TWSE/TPEx 4-digit equity tickers follow single-code use (sequential `69XX–99XX` since `2023/02/13`). Other verified market endpoints: `FMTQIK`, `MI_5MINS_HIST`, `MI_MARGN`, `BFI82U`.
- **Mandatory OGDL v1.0 Section 3.2 Attribution (void ab initio if omitted):** `Taiwan Stock Exchange Corporation [year] [dataset name] — Open Government Data License: https://data.gov.tw/license`.

---

## 2. Entity Resolution (Issuer Deduplication)

### 2.1 OpenFIGI API v3 (`openfigi`, `keep`)
- **Primary Docs & Verified Version:** `https://www.openfigi.com/api/documentation` (fetched 2026-12-11, HTTP 200). **API v3** is the current latest version.
- **License:** Irrevocable Public Domain Dedication of FIGI Identifiers (`https://www.openfigi.com/docs/terms-of-service`, Last Updated **November 27, 2018**, SHA-256 `814e025e...`).
- **Base URL & Endpoints:** `https://api.openfigi.com/v3/mapping` (`POST`), `/v3/mapping/values/:key` (`GET`), `/v3/search` (`POST`), `/v3/filter` (`POST`).
- **Authentication & Verified Rate Limits (60-second window; honor `retry-after` on HTTP 429):**
  - Without API key: `/v3/mapping` max **`25 req/min`**, **`10 jobs/req`** (`15,000` results/job); `/v3/search` & `/v3/filter` max **`5 req/min`**.
  - With optional free API key (`X-OPENFIGI-APIKEY` header): `/v3/mapping` max **`250 req/min`**, **`100 jobs/req`**; `/v3/search` & `/v3/filter` max **`20 req/min`**.
- **Critical Provider Instruction for Historical/Delisted Stocks:** Unlisted and delisted equities are **excluded by default** — requests resolving delisted frame entities **MUST** pass `"includeUnlistedEquities": true`.

### 2.2 GLEIF Global LEI API v1 & Golden Copy (`gleif_lei`, `keep`)
- **Primary Docs & Verified Version:** `https://www.gleif.org/en/lei-data/gleif-api` (fetched 2026-12-11, HTTP 200; production v1 launched fall 2020, backed by GLEIF Golden Copy).
- **License:** **CC0 1.0 Universal** (`https://www.gleif.org/en/meta/lei-data-terms-of-use/`, SHA-256 `120c659d...`).
- **Access & Endpoints:** No API key required. REST JSON:API at `https://api.gleif.org/api/v1/lei-records` (supports filters, ISIN/BIC/MIC relationship mappings, parent/child corporate hierarchy) plus downloadable Golden Copy / ISIN-to-LEI / MIC-to-LEI relationship files (prefer bulk relationship files over per-company API calls when resolving thousands of issuers). Pipeline enforces `min_pause_seconds=1.5`.

---

## 3. Macroeconomic & Cross-Jurisdiction Open Sources (FRED Replaced)

### 3.1 Board of Governors of the Federal Reserve System (`fed_board_ddp`, `keep` — primary replacement for FRED)
- **Primary Docs & Verified Dates:**
  - Disclaimer: `https://www.federalreserve.gov/disclaimer.htm` (Last Update: **August 2, 2024**, SHA-256 `7ba38ff5...` — explicitly **public domain** unless marked third-party; cite Board as source).
  - Data Download Program page: `https://www.federalreserve.gov/datadownload/` (fetched 2026-12-11, HTTP 200) and `https://www.federalreserve.gov/releases/h15/` (HTTP 200).
- **Critical Retirement Notice Verified Live on 2026-12-11:**
  - *"Build Your Package"* in DDP has been retired.
  - **Preformatted DDP packages remain active through March 31, 2027** (DDP page scheduled for removal July 1, 2027).
  - **XML/CSV release files remain available directly on Board statistical release pages (12/12 verified live HTTP 200 on 2026-12-14):** Preformatted full-release DDP zips at `https://www.federalreserve.gov/datadownload/Output.aspx?rel=<REL>&filetype=zip` for **`CP`** (Commercial Paper rates & outstandings, `6.3 MB`), **`G17`** (Industrial Production & Capacity Utilization, `8.6 MB`), **`H10`** (FX rates incl. TWD/USD, `1.8 MB`), **`H8`** (Commercial Bank Credit & C&I Loans, `8.5 MB`), **`G19`** (Consumer Credit, `607 KB`), **`SLOOS`** (Senior Loan Officer Opinion Survey bank lending standards, `246 KB`), **`CHGDEL`** (Bank Loan Charge-Off & Delinquency Rates, `282 KB`), **`DSR`** (Household Debt Service & Financial Obligations Ratios, `23 KB`), **`H15`** (all Selected Interest Rates incl. Bank Prime, Commercial Paper, 11 Treasury maturities `1M..30Y` — `us_3m_tbill_yield` and `us_yield_curve_10y_3m` standardized strictly on consistent 3M Constant Maturity `RIFLGFCM03_N.M` [`1981-09..2026-11`, `543` mo] without splicing pre-`1981-09` discount-basis `RIFSGFSM03_N.M`), **`H6`** (Money Stock `M2`), **`H41`** (Fed Balance Sheet / Reserve Balances), **`Z1`** (Financial Accounts); plus direct CSVs `https://www.federalreserve.gov/data/yield-curve-tables/feds200628.csv` (nominal zero-coupon Treasury yield curve) and `feds200805.csv` (TIPS real yields & breakeven inflation expectations). No API key required; Closeness Rank 1; pipeline enforces `min_pause_seconds=1.5`.

### 3.2 U.S. Treasury Fiscal Data API (`us_treasury`, `keep`)
- **Primary Docs & Verified Version:** `https://fiscaldata.treasury.gov/api-documentation/` (fetched 2026-12-11, HTTP 200). Endpoints are versioned per table (`v1` or `v2`, verified on each dataset's detail page).
- **License:** Explicitly open data for non-commercial and commercial use (`https://fiscaldata.treasury.gov/about-us/#license`, SHA-256 `ba28fa58...`).
- **Base URL & Usage:** `https://api.fiscaldata.treasury.gov/services/api/fiscal_service/<endpoint>` (e.g., `v1/accounting/od/rates_of_exchange`, `v2/accounting/od/debt_to_penny`, `v2/accounting/od/avg_interest_rates`). **No API key required.** Supports `GET`, `fields=`, `filter=`, `sort=`, `format=json|csv`, `page[number]=`, `page[size]=`. Pipeline enforces `min_pause_seconds=1.5`.

### 3.3 U.S. Bureau of Labor Statistics Public Data API (`bls`, `keep`)
- **Primary Docs & Verified Versions & Dates:**
  - Overview: `https://www.bls.gov/developers/` (Last Modified: **February 9, 2016**, fetched 2026-12-11, HTTP 200).
  - Signatures v2: `https://www.bls.gov/developers/api_signature_v2.htm` (fetched 2026-12-11, HTTP 200).
  - Terms of Service: `https://www.bls.gov/developers/termsOfService.htm` (Last Modified: **August 30, 2023**, SHA-256 `0467acdb...`).
- **Active Versions:**
  - **v2.0 (latest, registration key optional/free):** `https://api.bls.gov/publicAPI/v2/timeseries/data/` (`POST` JSON with `registrationkey`, up to `50` series per query, `20`-year span per request, `500` queries/day, optional `calculations`/`annualaverage`/`catalog`).
  - **v1.0 (unregistered fallback, no key — synced 2026-12-15):** `https://api.bls.gov/publicAPI/v1/timeseries/data/` (lower daily query/series/year limits; `POST` synced `stage4_macro/bls_direct_2017_2026.json` HTTP `200` covering `2017–2026-11` across `LNS14000000`, `CES0000000001`, `CUSR0000SA0L1E`, `CUSR0000SA0`, and `CUUR0000SA0`, verified against DBnomics across 96-month `2017–2024` overlaps).
- **Mandatory Attribution:** Cite retrieval date and state: *"BLS.gov cannot vouch for the data or analyses derived from these data after the data have been retrieved from BLS.gov."*

### 3.4 U.S. Bureau of Economic Analysis Data API (`bea`, `keep`)
- **Primary Docs & Verified Date:** `https://apps.bea.gov/API/_pdf/bea_web_service_api_user_guide.pdf` (User Guide dated **April 20, 2026**, SHA-256 `21f9a5fa...`; `https://apps.bea.gov/api/` redirects to `/api/signup/`).
- **Base URL, Methods & Rate Limits:** `https://apps.bea.gov/api/data` (`GET` with free 36-char `UserID` from `Secrets/BEA_API_Key`, redacted in indexes; methods `GetDataSetList`, `GetParameterList`, `GetParameterValues`, `GetData`; JSON/XML). Throttling limits: **`100 req/min`**, **`100 MB/min`**, **`30 errors/min`** (HTTP 429 with `RETRY-AFTER`).
- **Mandatory Attribution:** *"This product uses the Bureau of Economic Analysis (BEA) Data API but is not endorsed or certified by BEA."*

### 3.5 Bank for International Settlements Bulk Downloads & SDMX API v2 (`bis_bulk`, `keep`)
- **Primary Docs & Verified Dates:**
  - Bulk Downloads: `https://data.bis.org/bulkdownload` (fetched 2026-12-11, HTTP 200; datasets updated **7 December 2026** — single zipped CSV/SDMX2.1 files covering Credit to the non-financial sector, Credit-to-GDP gaps, Debt service ratios, Central bank policy rates, Exchange rates, Debt securities, Global liquidity).
  - SDMX REST API v2: `https://stats.bis.org/api/v2` (Swagger docs at `https://stats.bis.org/api-doc/v2/`, fetched 2026-12-11, HTTP 200, SHA-256 `f48ef72b...`).
  - Terms: `https://www.bis.org/terms_conditions.htm` (SHA-256 `fc482dc0...` — non-commercial download/redistribution permitted; cite BIS as source).
- **Efficiency & Cross-Jurisdiction Deflation Note:** Prefer single zipped bulk CSV downloads over hundreds of SDMX per-series requests; stream/extract zip members bounded in memory. Under `EXTRA_HOME_ECONOMY_META`, `BM` and `KY` populate global/market macro indicators (`22` panel economies, `0` missing `macro_input_period_end` rows) without fabricating domestic macro columns: `BM` retains deflator tier `"missing"`, while `KY` consumes real BIS `WS_XRU` `KYD/USD` exchange-rate rows (`683` rows -> genuine `tier3_fx_then_us_deflator`).

### 3.6 European Central Bank Data Portal SDMX REST API (`ecb_sdmx`, `keep`)
- **Primary Docs:** `https://data.ecb.europa.eu/help/api/overview` and `https://data.ecb.europa.eu/help/api/data` (fetched 2026-12-11, HTTP 200).
- **License:** `https://www.ecb.europa.eu/services/disclaimer/html/index.en.html` (Copyright 2026, SHA-256 `42feb424...` — free statistical reuse with ECB attribution and explicit statement of modifications).
- **Base URL & Official Usage Instructions:** `https://data-api.ecb.europa.eu/service/` (no API key). Discover flows via `/service/dataflow`; retrieve series via `/service/data/{flowRef}/{key}` (CSV/SDMX-JSON/XML); supports `updatedAfter` ISO-8601 delta queries, `If-Modified-Since`, and `includeHistory=false|true`.

### 3.7 Eurostat Dissemination API (`eurostat_sdmx`, `keep`)
- **Primary Docs & Verified Versions:** `https://ec.europa.eu/eurostat/web/user-guides/data-browser/api-data-access/api-introduction` (fetched 2026-12-11, HTTP 200).
- **License:** CC BY 4.0 / EC Decision (`https://ec.europa.eu/eurostat/help/copyright-notice`, SHA-256 `87689236...`; unrestricted non-commercial reuse; cite dataset DOI/datacode + access date + state modifications).
- **Base URLs & Latest Protocols:** Main base `https://ec.europa.eu/eurostat/api/dissemination` (no API key). Supports **Statistics API 1.0** (`.../statistics/1.0/data/{datasetCode}` JSON-stat), **SDMX 2.1**, **SDMX 3.0**, and **Async API 1.0** (Swagger UI at `https://ec.europa.eu/eurostat/api/dissemination/swagger-ui`). Updated twice daily at 11:00 and 23:00 CET (always latest snapshot; store fetch date).

### 3.8 World Bank Indicators API v2 (`world_bank`, `keep`)
- **Primary Docs & Verified Version:** `https://datahelpdesk.worldbank.org/knowledgebase/articles/889392-about-the-indicators-api-documentation` (fetched 2026-12-11, HTTP 200). **API v2** is the ONLY active version (v1 discontinued June 19, 2020).
- **License:** CC BY 4.0 + mediation/arbitration addendum (`https://www.worldbank.org/ext/en/legal/terms-conditions/datasets`, Last Updated **March 23, 2018**, SHA-256 `59bab5d8...`; check per-indicator metadata for third-party exceptions).
- **Base URL & Usage:** `https://api.worldbank.org/v2/country/{iso}/indicator/{code}?format=json&per_page=1000` (no API key required; ~16,000 indicators across 45+ databases).

### 3.9 DBnomics Web API v22 (`dbnomics`, `keep` — origin-license gated, secondary aggregator)
- **Primary Docs & Verified Version:** `https://api.db.nomics.world/v22/apidocs` (fetched 2026-12-11, HTTP 200; **v22** Swagger UI).
- **License:** Aggregated datasets under ODbL (`https://db.nomics.world/about`, Copyright 2015–2026 CEPREMAP, SHA-256 `3b7ace12...`), **strictly subject to each original provider's license**.
- **Base URL & Guardrail:** `https://api.db.nomics.world/v22/` (no API key; endpoints `/v22/providers`, `/v22/datasets/{provider}`, `/v22/series/{provider}/{dataset}`). **Strict guardrails:** (1) NEVER pull FRED or third-party-restricted provider series through DBnomics; (2) under the student's **Closeness Principle (Entry 159)**, prefer closer primary provider APIs first unless DBnomics fills a coverage gap or cleanly aggregates IMF statistical datasets (`106` IMF datasets verified live HTTP 200 on 2026-12-11).

### 3.10 OECD SDMX REST API v1.5.0 & v2.0.0 (`oecd_sdmx`, `keep`)
- **Primary Docs & Verified Versions:**
  - Live OpenAPI v1 spec (`SDMX RESTful API, v1.5.0`): `https://sdmx.oecd.org/public/swagger/v1/swagger.json` (fetched 2026-12-11, HTTP 200, `156,531` bytes).
  - Live OpenAPI v2 spec (`SDMX RESTful API, v2.0.0`): `https://sdmx.oecd.org/public/swagger/v2/swagger.json` (fetched 2026-12-11, HTTP 200, `67,536` bytes).
  - Official Guide URL: `https://www.oecd.org/en/data/insights/data-explainers/2024/09/api.html` (HTML page returned HTTP 403 to plain script; OpenAPI specs fetched cleanly from `sdmx.oecd.org`).
- **License:** `https://www.oecd.org/en/about/terms-conditions.html` (Last updated **1 July 2024**, verified in Tab 7; Section 3 explicitly permits extracting, downloading, copying, adapting, and API access for any purpose including commercial with OECD citation; check per-dataset metadata for third-party exceptions).
- **Base URL & Efficiency Rules:** `https://sdmx.oecd.org/public/rest` (no API key).
  - v2 paths: `/rest/v2/structure/{structure}/{agencyId}/{resourceId}/{version}`, `/rest/v2/data/{context}/{agencyId}/{resourceId}/{version}/{key}`, `/rest/v2/availability/...`.
  - v1 paths: `/rest/data/{flowRef}/{key}/{providerRef}`, `/rest/availableconstraint/...`.
  - **Efficiency & Rate Guardrails:** Respect `60 data downloads / hour` limit by fetching **consolidated multi-country/multi-indicator blocks** rather than per-series micro-requests; NEVER pass blocked parameters `lastNObservations` or `firstNObservations`; cache locally in git-ignored `raw/`. **Live-verified fixed 9-dimension CLI endpoint (re-probed 2026-12-15, HTTP 200):** `/rest/data/OECD.SDD.STES,DSD_STES@DF_CLI,4.1/USA+CAN+JPN+GBR+KOR+DEU+EA20+AUS+CHE+CHN+MEX+BRA+IND+ZAF+ISR.M.LI...AA...H?format=csvfile` (`DSD_STES@DF_CLI,4.1` is the sole OECD CLI dataflow: requesting `EA19` or `EA20` returns HTTP 404 / `0` `MEASURE=LI` rows for `EA19`, `EA20`, `CHE`, and `ISR`, which only publish `BCICP` Business Confidence and `CCICP` Consumer Confidence; UK-bearing `G4E` = `DEU+FRA+ITA+GBR` MUST NOT be substituted for `XM`, so `XM`, `CH`, and `IL` remain honestly null while `12` covered economies return in CSV [`AU, BR, CA, CN, DE, GB, IN, JP, KR, MX, US, ZA`], `11` populated in panel), alongside `DSD_STES@DF_BTS` (Business Confidence), `DSD_STES@DF_CS` (Consumer Confidence), `DSD_STES@DF_FINMARK` (Financial Market), `DSD_STES@DF_SAHM` (Sahm Rule recession indicator), and `DSD_AN_HOUSE_PRICES@DF_HOUSE_PRICES`.

### 3.11 IMF SDMX 3.0 API & DataMapper API v1 (`imf_sdmx`, `keep` — non-LLM, paced targeted queries)
- **Primary Docs & Verified Live Endpoints:**
  - **IMF SDMX 3.0 API (active, no key required for public reads):** `https://api.imf.org/external/sdmx/3.0` — live structure endpoint `/structure/dataflow/all/all/latest` verified HTTP 200 (`405,202` bytes, **`237` dataflows** including `QNEA`, `MFS`, `GFS`, `EER`, `BOP`, `PI`, `CPI`, `PCPS`, with 2026 vintages). Legacy `dataservices.imf.org` is deprecated/decommissioned.
  - **IMF DataMapper API v1 (active, no key; requires standard `Accept: */*` header via `fetch_guard.py` + `1.5s` pause):** `https://www.imf.org/external/datamapper/api/v1/indicators` verified HTTP 200 (`48,417` bytes, **`132` flagship indicators** including **World Economic Outlook (October 2026)**). **Live-verified `TWN` + `USA` coverage (2026-12-14):** `LUR` (Unemployment), `NGDPDPC` (GDP/capita USD), `PPPPC` (GDP/capita PPP), `GGXCNL_NGDP` (Fiscal balance % GDP), `GGXWDG_NGDP` (Gov gross debt % GDP), `NGDP_RPCH` (Real GDP growth), `PCPIPCH` (CPI inflation), `BCA_NGDPD` (Current account % GDP), `PPPEX` (PPP rate) all cover **both `TWN` and `USA` `1980–2031`**; `GGR_G01_GDP_PT` (Gov revenue % GDP) covers `TWN 1990–2031` & `USA 2001–2031`; `Privatedebt_all`, `HH_ALL`, and `NFC_ALL` cover `USA 1950–2024` (`TWN=NONE`).
  - **Secondary Permitted Mirror (when larger multi-dataset retrieval is needed):** DBnomics v22 `IMF` provider (`106` IMF datasets incl. `IMF/PCPS` `1,236` monthly global commodity price series verified live HTTP 200), explicitly allowed under *"The Use of IMF Data"* (`"Whether obtained directly from the IMF or another party"`).
- **License & Compliance Guardrails:** `https://www.imf.org/en/about/copyright-and-terms` (**Effective October 11, 2024**, verified live in student-navigated Tab 8). *"The Use of IMF Data"* permits downloading, extracting, copying, deriving, publishing, and distributing IMF statistical Data with attribution (`Source: International Monetary Fund, Database Name, <link>`) and explicit disclosure of material transformations. **Strict compliance rules:** (1) Polite targeted API queries (`min_pause_seconds=1.5`, well below `10 req / 5s`; NO automated bulk site scraping of `imf.org`); (2) non-LLM statistical/econometric modeling only (NEVER train an LLM on IMF content); (3) check third-party caveats on individual series.

### 3.12 Central Bank of the Republic of China (Taiwan) Statistical Database (`cbc_taiwan`, `keep` — Closeness Rank 1 Taiwan Macro)
- **Primary Portal & License (Verified 2026-12-14):** `https://cpx.cbc.gov.tw/` (SHA-256 `cb2a1e01...`) under Taiwan Open Government Data License v1.0 (`https://data.gov.tw/license`, CC BY 4.0–compatible). No API key required; `min_pause_seconds=1.5`.
- **Base Endpoint & 8 Live-Verified HTTP 200 Monthly Tables (`https://cpx.cbc.gov.tw/API/DataAPI/Get?FileName=<CODE>`):**
  - `EF01M01en` & `EF03M01en` (Key Financial Indicators), `EF15M01en` (Monthly Monetary Aggregates `M1A`/`M1B`/`M2`), `EG31M01en` (Bank Deposit/Lending Rates), `EG37M01en` (Interbank Call Loan Rate — removed from `STAGE4_OPEN_MACRO_SPECS` as redundant with `EG41M01en` and verified unreferenced across all `3,454` `align-entries` manifest inputs in Phase 4), `EG41M01en` (Money Market Interbank Call Loan + Commercial Paper / T-Bill Rates — active single source for Taiwan short rates & CP spreads), `EG43M01en` (Capital Market / 10-Year Taiwan Government Bond Yields — enables Taiwan yield curve), `BP01M01en` (Monthly FX Rates). Fills Taiwan macro gaps absent from BIS bulk files.

---

## 4. Verified Public Academic & Auxiliary Open Datasets (Authorized Entries 201 & 203; Terms Archived `raw/terms_round5/`)

- **Baker, Bloom & Davis Economic Policy Uncertainty (`epu_bbd`, `keep`, CC BY 4.0):** `https://www.policyuncertainty.com/index.html` (SHA-256 `0e123cc0...`). Monthly `media/US_Policy_Uncertainty_Data.xlsx` & `media/Global_Policy_Uncertainty_Data.xlsx` (HTTP 200).
- **Caldara & Iacoviello Geopolitical Risk Index (`gpr_ci`, `keep`, CC BY):** `https://www.matteoiacoviello.com/gpr.htm` (SHA-256 `460c3cba...`). Direct monthly Excel `https://www.matteoiacoviello.com/gpr_files/data_gpr_export.xls` (HTTP 200) covering Global GPR plus all **`18`** country-specific **`GPRC_*`** series (`503` months, including `GPRC_TWN`, `GPRC_USA`, `GPRC_CAN`, `GPRC_HKG`, `GPRC_ISR`, etc.; Feb 2018 Fed IFDP No. 1222 `10.17016/IFDP.2018.1222` provenance).
- **Welch & Goyal Equity Premium Predictor Dataset (`welch_goyal`, `keep`, Public Academic Replication Archive):** `https://www.ivo-welch.org/professional/goyal-welch/` (SHA-256 `46d09f9c...`). Monthly/quarterly/annual workbook `https://www.ivo-welch.org/research/goyal-welch-data.xlsx` & annual CSV `goyal-welch-data.csv` (`1871–2025`, HTTP 200). **Compliance guardrail:** strictly exclude post-2022 `lty` (FRED) and `ltr`/`corpr` (Bloomberg); consume only non-FRED/non-Bloomberg Moody's `BAA – AAA` corporate default spread, `svar` (stock variance), `ntis` (net equity expansion), and valuation aggregates.
- **Kenneth R. French Data Library (`ken_french`, `keep-private`, Academic Research Use):** `https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html` (SHA-256 `caa77075...`). Monthly CSV zips `ftp/F-F_Research_Data_5_Factors_2x3_CSV.zip`, `ftp/F-F_Momentum_Factor_CSV.zip`, and `ftp/Asia_Pacific_ex_Japan_5_Factors_CSV.zip` (HTTP 200; personal academic use only, zero commercial redistribution).
- **Robert J. Shiller Online Stock Market Data (`shiller_yale`, `keep`, Public Academic Dataset):** `http://www.econ.yale.edu/~shiller/data.htm` (SHA-256 `9ff945ce...`) / `https://shillerdata.com/`. Monthly `ie_data.xls` (`1871–present`, HTTP 200) carrying U.S. `CAPE` (`P/E10`) and S&P 500 real earnings/dividends.

---

## 5. Distanced / Lower-Priority Non-Primary Open Sources (Refer To ONLY After Closer Sources Exhausted — Entry 203)

- **HF Data Library (`hf_data_library`, `keep-private`, `fallback_no_requests`, Closeness Rank 3):**
  - **Maintainer & Permanent DOI:** Prof. Ahmed Elkassabgi (University of Central Arkansas), Zenodo DOI `10.5281/zenodo.19501604`, docs at `https://huggingface.co/datasets/elkassabgi/hfdatalibrary/raw/main/README.md` (SHA-256 `9d5e8bb5...`), data hub `https://hfdatalibrary.com`.
  - **License & Upstream Terms:** **CC BY 4.0** plus mandatory IEX attribution and [IEX Historical Data Terms of Use](https://www.iex.io/legal/hist-data-terms) (SHA-256 `28da2b2d...`).
  - **Scope & Why Distanced (`0` Requests in Stage 4):** Covers `1,253` U.S. stocks/ETFs derived from IEX Exchange HIST trade reports ONLY from **`2022-03-07` to present** (cannot populate pre-2019 `Q1` or `2004–2021`), represents `~2–3%` of consolidated U.S. volume (single-venue reference tape, not full consolidated tape), and requires free account registration. Per Student Entry 203, remains `fallback_no_requests` until closer, direct, no-registration/standard-API primary sources are exhausted.

---

## 6. Explicitly Excluded, Fallback, & Anti-Bot-Blocked Sources (Complete 38-Source Summary)

- **Confirmed Active Open Sources (`23` Sources — Entries 156, 159, 201 & 203):** `alpha_vantage` (`keep-private`, equities/listings/splits ONLY), `twse_taiwan`, `sec_edgar`, `sec_edgar_bulk_index` (`read_once=yes`), `fed_board_ddp`, `us_treasury`, `bls`, `bea`, `bis_bulk`, `ecb_sdmx`, `eurostat_sdmx`, `world_bank`, `gleif_lei`, `openfigi`, `dbnomics` (secondary aggregator, verified-permissive origins only), `oecd_sdmx`, `imf_sdmx` (targeted paced SDMX 3.0/DataMapper API or DBnomics IMF passthrough; non-LLM only), `cbc_taiwan` (OGDL v1.0 primary Taiwan macro), `epu_bbd` (CC BY 4.0), `gpr_ci` (CC BY), `welch_goyal` (non-FRED/non-Bloomberg columns only), `ken_french` (`keep-private`, academic only), and `shiller_yale`.
- **Distanced / Lower-Priority Open Sources (`1` Source — `fallback_no_requests`, ZERO Requests in Stage 4):** `hf_data_library` (Closeness Rank 3, CC BY 4.0 + IEX Historical Terms, starts `2022-03-07`, free registration required).
- **Excluded by Verified Primary Terms (`12` Sources — DO NOT FETCH):** `fred`, `yahoo_finance`, `hkex_hong_kong`, `finnhub`, `google_finance`, `lse_london`, `jpx_japan`, `krx_south_korea`, `sse_szse_china`, `pse_edge`, `b3_brazil`, and `nasdaq_data_link`.
- **Other Fallback (`1` Source — ZERO REQUESTS):** `tiingo` (`fallback_no_requests`).
- **Anti-Bot Blocked (`1` Source — Kept Excluded for This Run per Entry 159; Never Bypassed):** `stooq` (SHA-256 proof-of-work anti-bot challenge `POST /__verify`; if ever manually verified/permitted in future, sits at lowest Closeness priority behind primary sources).
