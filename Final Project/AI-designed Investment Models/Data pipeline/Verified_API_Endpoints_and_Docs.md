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
- **Data Caveats:** XBRL begins 2009; domestic Form 10-Q covers Q1–Q3 only (Q4 derived); foreign private issuers file 20-F annual + 6-K interim.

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
  - Monthly adjusted close + dividend: `function=TIME_SERIES_MONTHLY_ADJUSTED&symbol=<SYM>` (free).
  - Corporate action splits: `function=SPLITS&symbol=<SYM>` (free; 1 request per symbol — required for explicit split flags and split-invariant market cap).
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
- **Live-Verified Multi-Year Historical Endpoints (`www.twse.com.tw`, verified HTTP 200 on 2026-12-11 using non-frame ETF `0050`):**
  - Historical monthly trading (1 full year = `12` months per request): `https://www.twse.com.tw/exchangeReport/FMSRFK?response=json&date=YYYY0101&stockNo=<CODE>` — verified HTTP 200 for `2004`, `2010`, and `2024`; returns `['年度', '月份', '最高價' (HighestPrice), '最低價' (LowestPrice), '加權(A/B)平均價' (WeightedAvgPrice), '成交筆數', '成交金額(A)', '成交股數(B)', '週轉率(%)']`. Free, no API key, no daily cap (polite `2.5s` pacing -> all `1,098` active Taiwan companies x 20 years finishes in `~15` hours).
  - Full-market annual ex-rights / ex-dividend / split adjustment table (1 request per year for the ENTIRE market!): `https://www.twse.com.tw/rwd/zh/exRight/TWT49U?startDate=YYYY0101&endDate=YYYY1231&response=json` — verified HTTP 200 for `2024` (`1,184` corporate-action rows including pre-ex close, post-ex reference price, ex-dividend-only reference price, rights+dividend values, and latest book value/share & EPS; `24` requests cover `2003`–`2026` in `< 1` minute).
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
  - **Efficiency & Rate Guardrails:** Respect `60 data downloads / hour` limit by fetching **consolidated multi-country/multi-indicator blocks** rather than per-series micro-requests; NEVER pass blocked parameters `lastNObservations` or `firstNObservations`; cache locally in git-ignored `raw/`.

### 3.11 IMF SDMX 3.0 API & DataMapper API v1 (`imf_sdmx`, `keep` — non-LLM, paced targeted queries)
- **Primary Docs & Verified Live Endpoints:**
  - **IMF SDMX 3.0 API (active, no key required for public reads):** `https://api.imf.org/external/sdmx/3.0` — live structure endpoint `/structure/dataflow/all/all/latest` verified HTTP 200 (`405,202` bytes, **`237` dataflows** including `QNEA`, `MFS`, `GFS`, `EER`, `BOP`, `PI`, `CPI`, with 2026 vintages). Legacy `dataservices.imf.org` is deprecated/decommissioned.
  - **IMF DataMapper API v1 (active, no key):** `https://www.imf.org/external/datamapper/api/v1/indicators` verified HTTP 200 (`48,417` bytes, **`132` flagship indicators** including **World Economic Outlook (October 2026)**).
  - **Secondary Permitted Mirror (when larger multi-dataset retrieval is needed):** DBnomics v22 `IMF` provider (`106` IMF datasets verified live HTTP 200), explicitly allowed under *"The Use of IMF Data"* (`"Whether obtained directly from the IMF or another party"`).
- **License & Compliance Guardrails:** `https://www.imf.org/en/about/copyright-and-terms` (**Effective October 11, 2024**, verified live in student-navigated Tab 8). *"The Use of IMF Data"* permits downloading, extracting, copying, deriving, publishing, and distributing IMF statistical Data with attribution (`Source: International Monetary Fund, Database Name, <link>`) and explicit disclosure of material transformations. **Strict compliance rules:** (1) Polite targeted API queries (`min_pause_seconds=1.5`, well below `10 req / 5s`; NO automated bulk site scraping of `imf.org`); (2) non-LLM statistical/econometric modeling only (NEVER train an LLM on IMF content); (3) check third-party caveats on individual series.

---

## 4. Explicitly Excluded, Fallback, & Anti-Bot-Blocked Sources (Complete 31-Source Summary)

- **Confirmed Active Open Sources (`17` Sources — Entries 156 & 159):** `alpha_vantage` (`keep-private`, equities/listings/splits ONLY), `twse_taiwan`, `sec_edgar`, `sec_edgar_bulk_index` (`read_once=yes`), `fed_board_ddp`, `us_treasury`, `bls`, `bea`, `bis_bulk`, `ecb_sdmx`, `eurostat_sdmx`, `world_bank`, `gleif_lei`, `openfigi`, `dbnomics` (secondary aggregator, verified-permissive origins only), `oecd_sdmx`, and `imf_sdmx` (targeted paced SDMX 3.0/DataMapper API or DBnomics IMF passthrough; non-LLM only).
- **Excluded by Verified Primary Terms (`12` Sources — DO NOT FETCH):** `fred`, `yahoo_finance`, `hkex_hong_kong`, `finnhub`, `google_finance`, `lse_london`, `jpx_japan`, `krx_south_korea`, `sse_szse_china`, `pse_edge`, `b3_brazil`, and `nasdaq_data_link`.
- **Fallback (`1` Source — ZERO REQUESTS):** `tiingo` (`fallback_no_requests`).
- **Anti-Bot Blocked (`1` Source — Kept Excluded for This Run per Entry 159; Never Bypassed):** `stooq` (SHA-256 proof-of-work anti-bot challenge `POST /__verify`; if ever manually verified/permitted in future, lowest Closeness priority behind primary sources).
