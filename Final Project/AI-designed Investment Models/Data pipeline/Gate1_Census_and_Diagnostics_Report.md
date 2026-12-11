# Gate 1 Census, Uncertainty, and Budget Diagnostics Report (Stages 0–2 Complete)

Compiled directly from live Stage 0 (`test-endpoints`), Stage 1 (`census-frame`), and Stage 2 (`census-measures`) pipeline executions on **2026-12-11** (SHA-256 provenance recorded in `Data Downloads/Pipeline data/Download index.tsv` and `Dataset index.tsv`; zero equity prices analysed; zero split labels assigned; `lock-splits` NOT executed).

---

## 1. Stage 0 Endpoint Probes (`PRE-1` Option 3 — Status, Schema, and Row Counts Only)

- **Result:** **`21 / 22` probes OK** across all 16 sources with available credentials (`0` individual stock prices printed; non-frame ETF `SPY` used for Alpha Vantage & OpenFIGI); **`1` skipped** (`bea_dataset_list`: `Secrets/BEA_API_Key` not present yet — bridged cleanly via DBnomics `BEA` mirror in Stage 2).
- **Critical operational measurements:**
  1. **Alpha Vantage `TIME_SERIES_MONTHLY_ADJUSTED` (`av_monthly_adj_spy`):** HTTP 200, **`325` monthly rows (`1999-12-31..2026-12-10`)**, carries **all 7 fields** (`1. open`, `2. high`, `3. low`, `4. close`, `5. adjusted close`, `6. volume`, **`7. dividend amount`**). This eliminates the 3rd `DIVIDENDS` request, reducing Batch-1 cost from `3` to **`2` requests per symbol** (`TIME_SERIES_MONTHLY_ADJUSTED` + `SPLITS`) — cutting a 730-company Batch 1 from 89 days down to **60 days** on the free `25` req/day key.
  2. **SEC EDGAR Nightly Bulk Archives (`HEAD` pre-check):** `submissions.zip` = **`1,511.24 MiB`**, `companyfacts.zip` = **`1,365.37 MiB`** (`Last-Modified: Thu, 10 Dec 2026`); streamed member-by-member in Stage 1 without unpacking (`28 GiB` free disk -> `~25 GiB` remaining).
  3. **TWSE OpenAPI (`twse_taiwan`):** `t187ap03_L` returned `1,098` listed Taiwan companies (`1962`–`2026`), and `FMSRFK_ALL` returned `38,380` rows **for a single month only (`11511` = November 2026)**. Likewise, TWSE OpenAPI fundamental endpoints (`t187ap05_L`, `t187ap06_L_ci`, `t187ap07_L_ci`, `BWIBBU_ALL`) return **latest-period snapshots only**. Multi-year Taiwan history requires TWSE's year-by-year historical endpoints (`twse.com.tw/exchangeReport/FMSRFK`) and MOPS, flagged below for Gate 1 `G1-02`.
  4. **DBnomics live provider count:** Measured anew at **`94` live providers** (closing Version 4 Section 1.2's unverified count).
  5. **OECD & IMF:** OECD SDMX v1.5 structure XML returned HTTP 200 (**`1,557` dataflows**), while direct `sdmx.oecd.org` data CSV returned HTTP 403 (never bypassed; bridged via DBnomics `OECD` mirror per Entry 159 Closeness Principle). IMF SDMX 3.0 (`api.imf.org/external/sdmx/3.0`) returned **`237` dataflows** (HTTP 200) and IMF DataMapper v1 returned **`132` indicators** updated to **World Economic Outlook (October 2026)** covering **both `USA` and `TWN` (Taiwan)**.

---

## 2. Stage 1 Unsplit Frame Census & Adaptive Data-Quality Adjustments (`census-frame`)

All 7 Stage 1 listing/bulk inputs (`2` Alpha Vantage, `3` SEC EDGAR, `2` TWSE OpenAPI) succeeded with HTTP 200 and full SHA-256 hashes. Streaming `submissions.zip` (`996,407` CIKs + `5,576` overflow files) and `companyfacts.zip` (`20,991` members, `18,403` XBRL CIKs) uncovered two high-impact data-quality issues that we fixed immediately in Stage 1 v1.1 (zero extra network calls):

1. **Non-Common Derivative Contamination in Alpha Vantage `"Stock"` Lists:** Out of `16,106` US rows Alpha Vantage labeled `assetType = Stock` (`8,449` active + `7,657` delisted; plus `8,172` ETFs excluded), **`4,393` rows (`27.3%`)** were actually non-common derivatives (`1,836` warrants/when-issued, `1,306` SPAC units, `965` preferreds, `160` rights, `126` debt notes/leveraged ETPs). Separating them into `processed/excluded_non_common_us_securities.tsv` prevents wasting **more than 1 in 4 Batch-1 free API calls** on non-operating securities.
2. **Delisted SEC Issuer Recovery (`+3,414` CIKs Recovered):** Because SEC wipes `tickers` upon delisting, ticker-only matching caught only `90` delisted US common stocks (`very_complete` was `99.06%` active, `SMD = +1.28`). Adding exact normalized current-name (`2,895`) and former-name (`404`) matching against SEC annual filers lifted SEC CIK matches from `5,699` to **`8,415` (`81.5%` of US common-stock issuers)**, lifted SEC XBRL tagged coverage from `35.1%` to **`69.1%` of the full US+TW frame (`78.2%` of US common stocks)**, and expanded delisted representation inside `very_complete` (`784` issuers) **20-fold** from `0.94%` to **`18.88%`** (`SMD` dropped from `+1.28` to `+0.43`).

### Key Frame Totals & Skew Balance Table (`entity_catalog_unsplit.tsv` — `11,681` Deduplicated Operating Issuers)
- **Total operating-company legal issuers:** **`11,681`** (`10,319` US common stocks/ADRs after deduplicating `742` multi-symbol SEC issuers + `1,362` Taiwan TWSE [`1,098` active + `264` delisted]).
- **SEC XBRL tagged reporters:** **`8,073`** (`69.11%` of full frame; `78.23%` of US frame), spanning **`USD` (`15,507` total XBRL CIKs)** plus **`~1,100+` non-USD foreign private issuers** (`CNY: 283`, `CAD: 261`, `EUR: 147`, `BRL: 52`, `JPY: 48`, `HKD: 45`, `GBP: 44`, `TWD: 14`, `KRW: 10`, etc.).
- **Remaining severe imbalances in `very_complete` (`784` issuers, `6.71%` of frame) vs. full frame (`|SMD| > 0.1`):**
  - `listing_pre_2000`: `73.85%` vs. `21.97%` (`SMD = +1.215`)
  - `listing_2010_on`: `6.76%` vs. `58.39%` (`SMD = -1.320`)
  - `sec_tagged_reporter`: `100.00%` vs. `69.11%` (`SMD = +0.945`)
  - `domestic_filer`: `88.39%` vs. `66.40%` (`SMD = +0.545`)
  - `exchange_is_TW`: `0.00%` vs. `11.66%` (`SMD = -0.514`)
  - `is_active`: `81.12%` vs. `62.38%` (`SMD = +0.426`)
  - *(Balanced: `foreign_filer` `SMD = -0.079`, `listing_2000_2009` `SMD = +0.052`.)*

### Survivorship Gauge (`1993`–`2026`, Clean US Common Stocks vs. SEC Annual Filers)
| Year | SEC Annual Filers (`10-K`/`20-F`/`40-F`) | AV US Common-Stock Listings Covering Year | Coverage Ratio | Implication for `G1-04` |
| :-: | :-: | :-: | :-: | :- |
| 1995 | 5,147 | 1,657 | `0.322` | ~68% missing (survivors only) |
| 2000 | 9,749 | 2,455 | `0.252` | **~75% missing** (`49` pre-2010 delisted rows total) |
| 2005 | 9,994 | 3,246 | `0.325` | ~68% missing |
| 2009 | 10,025 | 4,050 | `0.404` | ~60% missing; XBRL phase-in starts (`1,405` Assets filers) |
| 2010 | 9,655 | 4,235 | `0.439` | AV delisting coverage begins (`2010-01-01+`) |
| 2012 | — | — | — | Full multi-size SEC XBRL coverage (`8,029` Assets filers) |
| 2015 | 8,352 | 5,331 | `0.638` | Steadily rising coverage |
| 2018 | 7,744 | 5,561 | `0.718` | Pre-COVID cutoff `2018-12` |
| 2022 | 8,455 | 6,465 | `0.765` | Secondary cutoff `2022-12` |
| 2024–2025 | 7,803 / 7,775 | 6,294 / 6,573 | `0.807`–`0.845` | High coverage (remaining gap = OTC/debt-only SEC filers) |

### Exact 7-Dimension Collapsed Stratum Counts (`G1-07`)
- `p = 0.20` (`MIN_STRATUM_POPULATION = 150`, recommended exact split): **`32` strata** (`1` `very_complete` [`784`] + `27` other US strata [`9,535`] + `4` TW strata [`1,362`]).
- `p = 0.25` (`min_pop = 120`): **`38` strata**.
- `p = 0.30` (`min_pop = 100`): **`43` strata**.
- `Option 2` (`min_pop = 60`): **`48` strata**.
- **SEC 12-Anchor-Item Histogram (`G1-07` insight):** Among `8,073` XBRL frame companies, `dividends_or_payouts` (`3,341` USD filers in 2024) and `long_term_debt` (`3,244`) are legitimately absent for debt-free / non-dividend growth companies, whereas the `9` universal balance-sheet/income/cash-flow items cover `5,358`–`7,158` filers. Requiring `>= 10/12` at `>= 90%` yields `784` `very_complete` issuers (`>= 9/12` yields `1,213`; `>= 10/12` at `>= 80%` yields `2,207`).

---

## 3. Stage 2 Measure Census, Accuracy Check, and Research Register (`census-measures`)

- **Result:** **`33 / 33` Stage 2 datasets OK** (`all_ok_unit_records_valid = True`, `requests_sent = 0` verified on retain-by-default rerun).
- **Coverage-vs-Start-Year Curve (`971`-month window `1946-01`..`2026-11`):**
  - `1946` (`971` mo): **`4 / 9` macro families** (`gov_debt_to_gdp` `971/971`, `inflation` `970/971`, `output_labour` `970/971`, `private_household_credit` `966/971`).
  - `1955` (`863` mo): **`8 / 9` macro families** (`13` datasets; adds `policy_short_rates` `869/971`, `long_rates_yield_curve` `884/971`, `housing_trade_money_fx` `935/971`, `income_consumption_profit_share` `957/971`).
  - `1980` (`563` mo): **`8 / 9` macro families** (`25` datasets across USA, **TWN**, GBR, JPN, CHN, HKG, KOR, EA).
  - **`1994` (`395` mo) & `2000` (`323` mo, matching Alpha Vantage's `1999-12` price start):** **`9 / 9` macro families (`100%`, `29` datasets)**.
- **Critical Cross-Source Accuracy Catch (Validates Entry 159 Closeness Principle!):** Comparing direct primary **BLS API (`bls`)** 2024 CPI-U SA against DBnomics' `BLS/cu/CUSR0000SA0` mirror showed **`0/12` exact matches (`max_abs_diff = 0.238` index points = `0.076%`)** because DBnomics stopped syncing BLS at **`2025-01`** and therefore missed BLS's Feb. 2025 / Feb. 2026 seasonal-factor revisions AND all 2025–2026 months. Similarly, DBnomics `OECD/MEI_CLI` stopped at **`2023-12`**. Action: use direct primary **BLS API** (paging 10-year spans on v1, or 20-year spans if student adds a free BLS v2 key) for US CPI/unemployment, and optionally add a free `Secrets/BEA_API_Key` for direct primary BEA access.
- **Primary-Source Research Register (`Stage2_Research_Register.md`):** **`17` Crossref-verified peer-reviewed journal papers** (`check_reference_list.py`: `0` findings), **all published on or before `2018-12` (`1979`–`2017`)**, supporting `G1-18` Option 2 while honestly noting full paywalled PDFs were not read.

---

## 4. Exact Batch-1 Budget Options at Measured `2` Req/Symbol (`G1-08`, Free `25` Req/Day AV Key)

| Batch-1 Option (US Alpha Vantage Symbols at `2` req/symbol + `20` retry reserve) | US Companies | Total AV Requests | Calendar Days (`25`/day) | Strata Covered at `>= 30` Floor (`p=0.20`, `28` US strata) |
| :- | :-: | :-: | :-: | :- |
| **Compact 30-Day Pilot** (`120` VC + `6` key US strata x `30` + `2` exploration probes x `30`) | `360` | `740` | **`30` days** | `9` of `28` US strata (`20%` exploration = `60`–`72`) |
| **Focused 44-Day Batch 1** (`150` VC + `10` US strata x `30` + `3` probes x `30`) | `540` | `1,100` | **`44` days** | `14` of `28` US strata (`17%`–`20%` exploration) |
| **Version-4 Example Base** (`220` VC + `12` US strata x `30` + `5` probes x `30`) | `730` | `1,480` | **`60` days** | `18` of `28` US strata (`20.5%` exploration = `150`) |
| **Full US Stratum Floor** (`150` VC + all `27` other US strata x `30`) | `960` | `1,940` | **`78` days** | All `28` of `28` US strata (zero unsampled US strata!) |

*(Taiwan TWSE companies consume **0** Alpha Vantage quota if TWSE historical monthly endpoints are approved under `G1-02`.)*

---

## 5. Gate 1 Addendum (2026-12-11, Entry 161): TWSE Historical Probes, 72-Hour Paid-vs-Free Proof, `G1-07` Diversity Analysis, & Answers to `G1-19` / `G1-21`

### 5.1 Live-Verified TWSE Historical & Corporate-Actions Endpoints (`G1-02`)
Probed live on **2026-12-11** using non-frame ETF **`0050`** (Yuanta Taiwan Top 50 ETF; zero individual operating-stock prices printed; SHA-256 hashes appended to `Download index.tsv`):
- **Historical monthly high/low (`FMSRFK`):** `https://www.twse.com.tw/exchangeReport/FMSRFK?response=json&date=YYYY0101&stockNo=<CODE>` — HTTP 200 across **`2004`, `2010`, and `2024`** (`12` monthly rows per request: `HighestPrice`, `LowestPrice`, `WeightedAvgPrice`, `Transactions`, `TradeValue`, `TradeVolume`, `TurnoverRatio`). Free, no API key, no daily cap.
- **Full-market annual splits / ex-rights / ex-dividends (`TWT49U`):** `https://www.twse.com.tw/rwd/zh/exRight/TWT49U?startDate=YYYY0101&endDate=YYYY1231&response=json` — HTTP 200 for `2024` returning **`1,184` full-market events** in 1 request, with both post-ex reference price (`除權息參考價`) and ex-dividend-only reference price (`減除股利參考價`), separating stock splits/rights cleanly from cash dividends across all 24 years (`2003`–`2026`) in `< 1` minute (`24` requests).

### 5.2 Exact 72-Hour Collection Window Proof: Free vs. Paid Sources (`G1-04`, `G1-08`)
With **72 hours (3 calendar days)** to collect price data:
- **Alpha Vantage Free Key (`25` req/day):** Gives at most **`70` remaining requests over 3 days = `35` US companies total** (`2` req/symbol). Option (d) (`960` US companies) requires **`78` calendar days** on the free key — physically impossible in 72 hours.
- **Live-Verified Paid vs. Free Comparison (fetched 2026-12-11 from `https://www.alphavantage.co/premium/`):**

| Route | Cost | 72-Hour US Capacity (`2` req/sym) | 72-Hour TW Capacity (`FMSRFK` + `TWT49U`) | Total Wall-Clock Time | Verified Legal / ToS Profile |
| :- | :-: | :- | :- | :-: | :- |
| **Route 1 (100% Free)** | `$0` | **`35` US companies** (`1` stratum only) | **All `1,098` active TWSE companies** (`20` yrs, `~22,000` req at `2.5s`) | `~16` hrs (TW) + 3 days (US cap) | Both verified permissive (`keep-private` AV + CC BY 4.0–compatible TWSE OGDL v1.0). |
| **Route 2 (Alpha Vantage Premium `plan15` 1 month + Free TWSE)** | **`$49.99`** *(1 mo)* | **`960` US companies (all US strata) in `32` min**, OR **all `10,319` US operating companies in `5.7` hrs** (at `60 req/min`; plan allows `75 req/min`, no daily cap; also unlocks full daily bars!) | **All `1,098` active TWSE companies** (`~15` hrs) | **`~16`–`21` hrs total** (easily inside 72h!) | **Identical verified Alpha Vantage ToS** (personal non-commercial, NO forced deletion upon canceling, user retains IP in developed outputs). |
| **Route 3 (Tiingo Power 1 month + Free TWSE)** | `$30.00` *(1 mo)* | Up to `10,319` US + CN stocks (`10,000 req/hr`) | Same (`~15` hrs) | `~17` hrs total | **5 strict ToS restrictions** (Section 11.3): MUST delete all raw/processed data when plan ends, NO sharing models/outputs with 3rd parties, NO cross-checking another price source, non-training AI account. |

### 5.3 `G1-07` Quantitative Diversity Comparison (`very_complete` Cut & `min_pop`)
Measured directly on the clean `11,681`-issuer operating-company frame (`entity_catalog_unsplit.tsv`):

| Candidate `very_complete` Cut | `n` (`%` of frame) | Delisted `%` | Post-2010 IPO `%` | FPI `%` | `SMD_active` | `SMD_2010+` | Strata (`min_pop=150`) | Strata (`min_pop=200`) |
| :- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| `>= 10/12` @ `>= 90%`, `>= 5` FYs *(old default)* | `784` (`6.7%`) | `18.9%` | `6.8%` | `10.2%` | `+0.43` | `-1.32` | `32` | `29` |
| `>= 9/12` @ `>= 90%`, `>= 5` FYs | `1,207` (`10.3%`) | `20.1%` | `9.4%` | `11.6%` | `+0.39` | `-1.21` | `31` | `28` |
| `>= 8/12` @ `>= 90%`, `>= 5` FYs | `1,752` (`15.0%`) | `22.3%` | `16.5%` | `13.2%` | `+0.34` | `-0.96` | `29` | `27` |
| **`>= 9/12` @ `>= 80%`, `>= 5` FYs *(Recommended diverse cut)*** | **`3,299` (`28.2%`)** | **`24.4%`** | **`31.9%`** | **`13.4%`** | **`+0.29`** | **`-0.55`** | **`26`** (`22` US + `4` TW) | **`23`** |

- **Evidence for keeping `min_pop = 150` under `p = 0.20`:** Exact stratified split guarantees `ceil(30 / min(0.20, 0.80)) = 150` -> every single stratum holds at least `30` locked test companies and `120` training companies (`26` strata total under the diverse `>= 9/12 @ 80%` cut), directly matching Version 4 Section 3.4's `n_min = 30` power floor (`0.454` single-5% / `0.737` BH-1 spreads).

### 5.4 Mathematical Answers Recorded for `G1-19` and `G1-21`
- **`G1-19` (Cheapest-within-50%-bound ladder rule & `[low, high]` gap vs. joint log-likelihood):**
  - *Per-company weighting:* Yes — Score is averaged over months **within each company first**, then averaged across companies with inverse-probability weights $w_i = 1/\text{draw\_probability}_i$ so old companies and oversampled strata cannot dominate frame-wide Score.
  - *Formula & intent:* Let $d_i = \text{Score}(\text{set}_i) - \text{Score}(\text{set}_{\text{best}}) \le 0$ on identical entries with paired standard error $\text{SE}(d_i)$. Sets satisfying $|d_i| \le 0.6745\,\text{SE}(d_i)$ lie inside the 50% paired-difference uncertainty band and are treated as tied with `best`; the cheapest/simplest model inside that tie band wins (implementing `W6` cell 46's parsimony preference). If you prefer pure accuracy with zero parsimony tie-break, pick strictly the highest mean $\log_{10}$ likelihood Score.
  - *Scale-free high-low gap vs. joint envelope:* Raw dollar gap `high - low` is scale-dependent (`$40` on a `$1,000` stock vs. `$0.40` on a `$10` stock for the same 2% move), whereas the **log high-low gap** $w = \log(\text{adj\_high}/\text{adj\_low}) \ge 0$ is 100% scale-, currency-, and split-invariant. Scoring *only* $w$ measures **volatility/amplitude** and drops **direction** (up vs. down from buy price). The exact invertible transform $(m, w) = \big(\tfrac{1}{2}\log(\frac{\text{adj\_high}\cdot \text{adj\_low}}{\text{anchor}^2}),\; \log(\frac{\text{adj\_high}}{\text{adj\_low}})\big)$ has constant Jacobian determinant $|\det J| = 1$, so its **joint $\log_{10}$ likelihood Score is mathematically identical** to scoring $(\log(\text{high}/\text{anchor}), \log(\text{low}/\text{anchor}))$ while cleanly decomposing **directional accuracy ($m$)** from **scale-free high-low amplitude accuracy ($w$)**!
- **`G1-21` (Applying `2025 USD` and the US CPI deflator across non-US countries):**
  - **90%+ of measures never use FX or US CPI at all:** Ratios (profit margins, leverage, P/E, book/market, credit/GDP, debt/GDP), growth rates, interest rates/spreads, local inflation (Taiwan CPI, Euro HICP), and log price targets are already unit-free.
  - **Where `2025 USD` Option 1 applies (monetary levels like `market_cap`):** Step (a) converts a non-US company's local-currency market cap in month $t$ into **nominal USD of month $t$** at the period market exchange rate (BIS `WS_XRU`, covering 192 currencies including TWD); Step (b) deflates that **already-USD** amount to **constant 2025 USD** using US CPI-U (`CPI_2025 / CPI_t`). It does **not** assume foreign citizens consume the US goods basket — it measures *"global real 2025 USD investment value at market FX"* and never breaks when a country lacks comparable local CPI/PPP data. Within-exchange size ranks (100% FX-free) are computed alongside it as a robustness check.

