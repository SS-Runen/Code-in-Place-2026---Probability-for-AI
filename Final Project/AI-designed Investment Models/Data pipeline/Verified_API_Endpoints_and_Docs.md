# Verified Public API Documentation, Versions, Dates, and Usage Handbook

Persistent, crash-safe operational reference compiled directly from live primary provider documentation fetched on **2026-12-11** (every fetch recorded with HTTP status and SHA-256 hash in `Data Downloads/Pipeline data/Download index.tsv`; raw copies stored locally in git-ignored `Data Downloads/Pipeline data/raw/api_docs/` and `raw/terms/`). Committed to Git so every verified endpoint URL, API version, document date, rate limit, authentication rule, and provider quirk survives any computer shutdown.

**Zero secrets appear in this file.** Any required API key or SEC User-Agent stays strictly untracked inside `Secrets/` and is loaded solely in memory at HTTP request time.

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
- **Data Caveats:** XBRL begins 2009; domestic Form 10-Q covers Q1–Q3 only (Q4 derived); foreign private issuers file 20-F annual + 6-K interim.

### 1.2 Alpha Vantage (`alpha_vantage`, `keep-private`)
- **Primary Docs & Verified Dates:**
  - `https://www.alphavantage.co/documentation/` (fetched 2026-12-11, HTTP 200, 1,064,397 bytes).
  - `https://www.alphavantage.co/terms_of_service/` (PDF, undated; SHA-256 `88ed3d22...`).
- **Authentication & Rate Limit:** Free personal API key (`Secrets/Alpha_Vantage_API_Key`, sent via query param and strictly redacted in `Download index.tsv`). Free key cap: **`25 req/day`** tracked across runs in `Download index.tsv`; pipeline `min_pause_seconds=1.5`.
- **Base URL & Verified Equity Functions (NEVER call Economic Indicators or Commodities APIs — ToS Section 20 binds those to FRED API ToS):**
  - Base URL: `https://www.alphavantage.co/query`
  - Active/delisted listing CSVs: `function=LISTING_STATUS` (optional `&state=delisted&date=YYYY-MM-DD`; delisted queryable after `2010-01-01`).
  - Monthly OHLCV: `function=TIME_SERIES_MONTHLY&symbol=<SYM>` (free, >25 yrs history).
  - Monthly adjusted close + dividend: `function=TIME_SERIES_MONTHLY_ADJUSTED&symbol=<SYM>` (free).
  - Corporate action splits: `function=SPLITS&symbol=<SYM>` (free; 1 request per symbol — required for explicit split flags and split-invariant market cap).
  - *Premium-gated (not on free key):* `TIME_SERIES_DAILY` with `outputsize=full`, `TIME_SERIES_DAILY_ADJUSTED`, Realtime Bulk Quotes, Intraday.
- **Usage Scope:** Student confirmed personal non-commercial use and non-affiliation with financial firms (log entries 153, 156); raw price data remains local and git-ignored (`keep-private`).

### 1.3 Taiwan Stock Exchange OpenAPI (`twse_taiwan`, `keep`)
- **Primary Docs & Verified Version:**
  - OpenAPI v1.0 Swagger spec: `https://openapi.twse.com.tw/v1/swagger.json` (fetched 2026-12-11, HTTP 200, `143` endpoints, SHA-256 `6f47523a...`).
  - License: Taiwan Open Government Data License v1.0 (`https://data.gov.tw/license`, dated July 27, 2015, CC BY 4.0–compatible, SHA-256 `2ceffd1b...`) + TWSE Terms (`https://www.twse.com.tw/zh/terms/use.html`, 2023, SHA-256 `f5623e2c...`).
- **Authentication & Rate Limit:** No API key required. All endpoints are HTTP `GET` returning JSON under base URL `https://openapi.twse.com.tw/v1`. Pipeline enforces polite `min_pause_seconds=2.0`.
- **Key Verified Endpoints (from live `swagger.json`):**
  - Company directory & listings: `/opendata/t187ap03_L` (listed company basic info), `/company/newlisting`, `/company/suspendListingCsvAndHtml` (suspended/delisted companies).
  - Prices & valuation snapshots: `/exchangeReport/FMSRFK_ALL` (monthly trading info), `/exchangeReport/STOCK_DAY_ALL` (daily trading), `/exchangeReport/STOCK_DAY_AVG_ALL`, `/exchangeReport/BWIBBU_ALL` (P/E, dividend yield, P/B), `/exchangeReport/TWT48U_ALL` (ex-rights/ex-dividend announcements).
  - Company fundamentals: `/opendata/t187ap05_L` (monthly operating revenue), `/opendata/t187ap06_L_*` (income statements by sector), `/opendata/t187ap07_L_*` (balance sheets by sector), `/opendata/t187ap45_L` (dividend distributions).
- **Mandatory Attribution:** `Taiwan Stock Exchange Corporation [year] [dataset name] — Open Government Data License: https://data.gov.tw/license`.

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
  - **XML/CSV release files remain available directly on Board statistical release pages** (`H.15` Selected Interest Rates, `Z.1` Financial Accounts/Debt, `G.17` Industrial Production, `H.10/G.5` FX Rates, `H.6` Money Stock, `G.19` Consumer Credit, `H.8` Bank Assets/Liabilities, Yield Curve Models). No API key required; pipeline enforces `min_pause_seconds=1.5`.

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
  - **v1.0 (unregistered fallback, no key):** `https://api.bls.gov/publicAPI/v1/timeseries/data/` (lower daily query/series/year limits).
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
- **Efficiency Note:** Prefer single zipped bulk CSV downloads over hundreds of SDMX per-series requests; stream/extract zip members bounded in memory.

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

### 3.9 DBnomics Web API v22 (`dbnomics`, `keep` — origin-license gated)
- **Primary Docs & Verified Version:** `https://api.db.nomics.world/v22/apidocs` (fetched 2026-12-11, HTTP 200; **v22** Swagger UI).
- **License:** Aggregated datasets under ODbL (`https://db.nomics.world/about`, Copyright 2015–2026 CEPREMAP, SHA-256 `3b7ace12...`), **strictly subject to each original provider's license**.
- **Base URL & Guardrail:** `https://api.db.nomics.world/v22/` (no API key; endpoints `/v22/providers`, `/v22/datasets/{provider}`, `/v22/series/{provider}/{dataset}`). **Strict guardrail:** NEVER pull FRED or third-party-restricted provider series through DBnomics; query only original providers whose terms are verified permissive in `Source registry.tsv`.

---

## 4. Explicitly Excluded, Newly Verified, & Anti-Bot-Blocked Sources (Complete 31-Source Summary)

- **Newly Verified Permissive / Conditional via Browser Audit (2 Sources — Awaiting Student Confirmation):**
  - `oecd_sdmx` (`https://www.oecd.org/en/about/terms-conditions.html`, Last updated `1 July 2024`): Section 3 permits extracting, downloading, copying, adapting, and API access for any purpose including commercial with OECD citation (check per-dataset third-party metadata). Awaits student confirmation & OECD SDMX API doc verification.
  - `imf_sdmx` (`https://www.imf.org/en/about/copyright-and-terms`, Effective `October 11, 2024`, navigated live by student in Tab 8): *"The Use of IMF Data"* explicitly permits downloading, extracting, copying, creating derivative works, publishing, and distributing IMF statistical Data with attribution; **however**, General Terms continue to prohibit *"bulk download of information by automated technology without explicit permission"* and *"training of large language models (LLMs) without explicit permission"* (our statistical models are not LLMs). Awaits student choice: check official `data.imf.org` API permissions, use selective manual/DBnomics retrieval, or exclude IMF.
- **Excluded by Verified Primary Terms (12 Sources — DO NOT FETCH):** `fred` (forbids caching/archiving & ML/AI training via API), `yahoo_finance` (forbids automated collection/scraping), `hkex_hong_kong` (forbids scraping/TDM & AI/pattern model training), `finnhub` (forbids sharing derived results & mandates deletion), `google_finance`, `lse_london` (LSEG Sec 10 bans all bots/scripts/AI tools/bulk downloads even for personal use), `jpx_japan` (Jul 29, 2026 terms ban adaptation without permission, warn against automatic retrieval, and restrict AI analysis), `krx_south_korea` (blanket ban on reproduction without prior permission), `sse_szse_china` (reproduction strictly prohibited), `pse_edge` (forbids electronic storage & derivative works without written consent), `b3_brazil` (forbids autonomous data access & reproduction/modification), and `nasdaq_data_link` (Data AI Policy v1.1 Jun 1, 2026 & Legal May 11, 2026 ban AI/ML training without express written Service Order/AI license).
- **Fallback (ZERO REQUESTS):** `tiingo` (`fallback_no_requests`).
- **Anti-Bot Blocked (1 Source — Never Bypassed):** `stooq` (SHA-256 proof-of-work anti-bot challenge `POST /__verify`).
