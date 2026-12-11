# Data Sources and Stage 0 Terms-of-Use Records

Verified primary-source terms records collected during Stage 0 on 2026-12-11 (all SHA-256 fetch hashes logged in `Data Downloads/Pipeline data/Download index.tsv` and machine-readable statuses maintained in `Data pipeline/Source registry.tsv`). No raw price or listing data has been downloaded yet; all verified permissive sources await student confirmation (`student_confirmed=yes`) before any Stage 0 endpoint test or Stage 1–2 census request.

## Verified Permissive Sources (Awaiting Student Confirmation)

| Source | Primary Terms Record | Keeping Class | Key Verified Clauses (2026-12-11 Layperson Reading) |
| :- | :- | :- | :- |
| Alpha Vantage | [Alpha Vantage Inc., n.d.](https://www.alphavantage.co/terms_of_service/) | `keep-private` | Personal, non-commercial research/investment analysis permitted; silent on private local saving and modeling; user retains IP in developed content (Section 5b). **Do not use Economic Indicators/Commodities APIs** (Section 20 binds to FRED API Terms). Awaits student confirmation on Section 2(a)(iv) non-affiliation with financial firms/brokers/advisors. |
| Bank for International Settlements (BIS) | [Bank for International Settlements, n.d.](https://www.bis.org/terms_conditions.htm) | `keep` | Non-commercial download, display, and redistribution permitted without written permission; cite BIS as source. |
| Board of Governors of the Federal Reserve System (DDP) | [Board of Governors of the Federal Reserve System, 2024](https://www.federalreserve.gov/disclaimer.htm) | `keep` | **Public domain** unless marked third-party; covers H.15 interest rates, Z.1 financial accounts/debt, G.17 industrial production, H.10 FX, H.6 money stock, and yield curves. Primary replacement for FRED API; cite Board as source. |
| DBnomics | [CEPREMAP, 2026](https://db.nomics.world/about) | `keep` | Aggregated datasets under Open Database License (ODbL), **strictly subject to each original source provider's license** (pull only series from verified-permissive original providers; never pull FRED series via DBnomics). |
| European Central Bank (ECB) | [European Central Bank, 2026](https://www.ecb.europa.eu/services/disclaimer/html/index.en.html) | `keep` | Free reuse of statistical data provided accurate reproduction, ECB attribution, and explicit statement of any modifications. |
| Eurostat | [Eurostat, n.d.](https://ec.europa.eu/eurostat/help/copyright-notice) | `keep` | CC BY 4.0 / EC Decision; unrestricted non-commercial reuse (and commercial reuse for EU/EFTA series); cite dataset DOI/datacode and access date, and state modifications. |
| GLEIF Global LEI Index | [Global Legal Entity Identifier Foundation, n.d.](https://www.gleif.org/en/meta/lei-data-terms-of-use/) | `keep` | **CC0 1.0 Universal (Public Domain)** via official Access Service/API/files; do not imply GLEIF endorsement or misuse trademarks. |
| OpenFIGI | [Bloomberg Finance L.P., 2018](https://www.openfigi.com/docs/terms-of-service) | `keep` | **Irrevocable Public Domain Dedication** of FIGI Identifiers in perpetuity for any commercial or non-commercial purpose (Section 1 & Section 5). |
| SEC EDGAR Data APIs & Bulk Archives | [U.S. Securities and Exchange Commission, 2026](https://www.sec.gov/os/accessing-edgar-data) | `keep` (`read_once=yes` on bulk zips) | Free public access to company XBRL facts, submissions, and ticker/exchange lists; max `10 req/s` (`<= 2 req/s` pipeline cap); declared `User-Agent` sent to SEC hosts only. |
| Taiwan Stock Exchange (TWSE OpenAPI) | [Taiwan Stock Exchange Corporation, 2023](https://www.twse.com.tw/zh/terms/use.html); [Ministry of Digital Affairs, 2015](https://data.gov.tw/license) | `keep` | OpenAPI (`143` endpoints including active/suspended listings, monthly/daily trading, revenues, and financial statements) released under Taiwan Open Government Data License v1.0 (**CC BY 4.0 compatible**); mandatory Exhibit attribution. |
| U.S. Bureau of Economic Analysis (BEA) | [U.S. Bureau of Economic Analysis, 2026](https://apps.bea.gov/API/_pdf/bea_web_service_api_user_guide.pdf) | `keep` | Public federal API (`100 req/min`, `100 MB/min`, `30 errors/min`); cite BEA Data API non-endorsement notice. |
| U.S. Bureau of Labor Statistics (BLS) | [U.S. Bureau of Labor Statistics, 2023](https://www.bls.gov/developers/termsOfService.htm) | `keep` | Public API data carry no end-use controls; must cite retrieval date and state that BLS.gov cannot vouch for data or derived analyses after retrieval. |
| U.S. Treasury Fiscal Data | [U.S. Department of the Treasury, Bureau of the Fiscal Service, n.d.](https://fiscaldata.treasury.gov/about-us/#license) | `keep` | Explicitly open data available to copy, adapt, redistribute, or use for non-commercial and commercial purposes. |
| World Bank Datasets | [The World Bank, 2018](https://www.worldbank.org/ext/en/legal/terms-conditions/datasets) | `keep` | **CC BY 4.0** (with mediation/arbitration addendum); explicitly permits downloading, copies, API access, and derived tables; check indicator metadata for third-party exceptions and provide required attribution. |

## Verified Excluded Sources (Do Not Fetch Data)

| Source | Primary Terms Record | Reason Excluded |
| :- | :- | :- |
| Finnhub | [Finnhub, n.d.](https://finnhub.io/terms-of-service) | Prohibits sharing derived results with any third party without written approval and requires deleting all data if subscription ends (price candles are premium). |
| FRED (Federal Reserve Bank of St. Louis) | [Federal Reserve Bank of St. Louis, n.d.](https://fred.stlouisfed.org/legal/) | General Prohibition (p) and API Prohibition (l) forbid storing, caching, or archiving FRED Content; API Prohibition (k) forbids using the FRED API to develop or train ML/AI models without prior written consent. Replaced by direct federal primary sources (`fed_board_ddp`, `bls`, `bea`, `us_treasury`). |
| Hong Kong Exchanges and Clearing (HKEX) | [Hong Kong Exchanges and Clearing Limited, n.d.](https://www.hkex.com.hk/Global/Exchange/Terms-of-Use) | Explicitly forbids automated scraping, text/data mining, and developing, training, or validating AI systems or statistical pattern/correlation models without prior written consent (`info@hkex.com.hk`). |
| Yahoo Finance | [Yahoo Inc., n.d.](https://legal.yahoo.com/us/en/yahoo/terms/otos/index.html) | Explicitly forbids automated access or data collection for any purpose without express prior permission and prohibits creating derivative works or databases without explicit written consent. |

## Reference list

- Alpha Vantage Inc. (n.d.). *Terms of service*. Retrieved December 11, 2026, from https://www.alphavantage.co/terms_of_service/
- Bank for International Settlements. (n.d.). *Terms and conditions*. Retrieved December 11, 2026, from https://www.bis.org/terms_conditions.htm
- Bloomberg Finance L.P. (2018, November 27). *OpenFIGI terms of service*. Retrieved December 11, 2026, from https://www.openfigi.com/docs/terms-of-service
- Board of Governors of the Federal Reserve System. (2024, August 2). *Disclaimer*. Retrieved December 11, 2026, from https://www.federalreserve.gov/disclaimer.htm
- CEPREMAP. (2026). *About DBnomics and legal terms*. Retrieved December 11, 2026, from https://db.nomics.world/about
- European Central Bank. (2026). *Disclaimer & copyright*. Retrieved December 11, 2026, from https://www.ecb.europa.eu/services/disclaimer/html/index.en.html
- Eurostat. (n.d.). *Copyright notice and free re-use of data*. Retrieved December 11, 2026, from https://ec.europa.eu/eurostat/help/copyright-notice
- Federal Reserve Bank of St. Louis. (n.d.). *FRED services terms of use and legal terms*. Retrieved December 11, 2026, from https://fred.stlouisfed.org/legal/
- Finnhub. (n.d.). *Terms of service - Finnhub Stock API*. Retrieved December 11, 2026, from https://finnhub.io/terms-of-service
- Global Legal Entity Identifier Foundation. (n.d.). *LEI data terms of use*. Retrieved December 11, 2026, from https://www.gleif.org/en/meta/lei-data-terms-of-use/
- Hong Kong Exchanges and Clearing Limited. (n.d.). *Terms of use*. Retrieved December 11, 2026, from https://www.hkex.com.hk/Global/Exchange/Terms-of-Use
- Ministry of Digital Affairs. (2015, July 27). *Open government data license, version 1.0*. Retrieved December 11, 2026, from https://data.gov.tw/license
- Taiwan Stock Exchange Corporation. (2023). *Terms of use* [使用條款]. Retrieved December 11, 2026, from https://www.twse.com.tw/zh/terms/use.html
- U.S. Bureau of Economic Analysis. (2026, April 20). *BEA API for data retrieval user guide*. Retrieved December 11, 2026, from https://apps.bea.gov/API/_pdf/bea_web_service_api_user_guide.pdf
- U.S. Bureau of Labor Statistics. (2023, August 30). *Public data API terms of service*. Retrieved December 11, 2026, from https://www.bls.gov/developers/termsOfService.htm
- U.S. Department of the Treasury, Bureau of the Fiscal Service. (n.d.). *About Fiscal Data: Licensing*. Retrieved December 11, 2026, from https://fiscaldata.treasury.gov/about-us/#license
- U.S. Securities and Exchange Commission. (2026, November 20). *Accessing EDGAR data*. Retrieved December 11, 2026, from https://www.sec.gov/os/accessing-edgar-data
- The World Bank. (2018, March 23). *Terms of use for datasets*. Retrieved December 11, 2026, from https://www.worldbank.org/ext/en/legal/terms-conditions/datasets
- Yahoo Inc. (n.d.). *Yahoo terms of service*. Retrieved December 11, 2026, from https://legal.yahoo.com/us/en/yahoo/terms/otos/index.html
