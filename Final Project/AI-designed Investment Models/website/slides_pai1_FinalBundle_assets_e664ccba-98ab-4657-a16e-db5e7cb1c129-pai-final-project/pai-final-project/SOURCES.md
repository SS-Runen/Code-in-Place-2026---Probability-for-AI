# Sources

Datasets and legal terms actually used in BOTH the aligned training set and the aligned locked test set (17 active data providers + 1 mandatory Taiwan open-data license = 18 entries). Unused, blocked, or non-extracted candidate sources (OpenFIGI, GLEIF LEI, BEA Data API, Eurostat, World Bank, and duplicate SEC documentation) are excluded from this website and recorded separately in the main repository.

The uploaded `app/` folder contains exactly 8 files: `App.tsx`, `App.css`, `GlossaryLink.tsx`, `MathDisplay.tsx`, `mathUtils.ts`, `projectData.json`, `fig1_gain_over_reference.png`, and `fig2_monthly_gain.png`. The example `app/flips.json` file was deleted and replaced by `app/projectData.json` (extracted strictly from saved Stage 4 and Stage 6 JSON snapshots — `stage4_anchor_story_and_s05_diagnostics.json`, `stage6_guess_scoring_and_confidence_summary.json`, `stage6_sequenced_S2_OPEN_Q4_18_summary.json`, `stage6_sequenced_S3_OPEN_Q3_18_summary.json`, plus open pre-2019 next-month training target summary counts computed from `aligned_tier2_train.tsv`, `n = 20,349`, zero locked-test rows read — in the main repository) and two saved Stage 6 figures (`app/fig1_gain_over_reference.png`, `app/fig2_monthly_gain.png`). Additional open pre-2019 probability mass, patch area (`Δm × Δw` vs. `m × w`), normalization, and tilted-parallelogram double-integral verification counts shown on the website come from the pure-Python check in `Final Project/Stage5_Data_and_Preprocessing_Presentation.ipynb` Cell `8` (`n = 20,349`, zero locked-test rows read).

| Data / Provider | Where it came from | License / Terms |
| --- | --- | --- |
| Alpha Vantage (U.S. monthly equity prices, listings, splits) | https://www.alphavantage.co/terms_of_service/ | Personal, non-commercial use under Alpha Vantage Terms of Service |
| Baker, Bloom & Davis — Economic Policy Uncertainty Index | https://www.policyuncertainty.com/index.html | CC BY 4.0 |
| Bank for International Settlements (BIS bulk CSV archives) | https://www.bis.org/terms_conditions.htm | BIS Terms and Conditions (free reuse with attribution) |
| Board of Governors of the Federal Reserve System (DDP) | https://www.federalreserve.gov/disclaimer.htm | Public domain / Federal Reserve Disclaimer |
| Caldara & Iacoviello — Geopolitical Risk (GPR) Index | https://www.matteoiacoviello.com/gpr.htm | CC BY |
| Central Bank of the Republic of China (Taiwan) Statistical Database | https://cpx.cbc.gov.tw/ | Open Government Data License, v1.0 (`https://data.gov.tw/license`) |
| CEPREMAP — DBnomics API (also redistributes BEA RDPI and profits series) | https://db.nomics.world/about | Open Database License (restricted to verified permissive primary providers) |
| European Central Bank Data Portal SDMX API | https://www.ecb.europa.eu/services/disclaimer/html/index.en.html | ECB Disclaimer & Copyright (free reuse with attribution) |
| Kenneth R. French Data Library (Tuck School, Dartmouth) | https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html | Academic / research use |
| International Monetary Fund (SDMX 3.0, WEO, Global Debt Database) | https://www.imf.org/en/about/copyright-and-terms | IMF Copyright and Usage (non-commercial with attribution) |
| Ministry of Digital Affairs (Taiwan OGDL v1.0 license text) | https://data.gov.tw/license | Open Government Data License, v1.0 |
| Organisation for Economic Co-operation and Development (SDMX API) | https://www.oecd.org/en/about/terms-conditions.html | OECD Terms & Conditions (accessed December 15, 2026) |
| Robert J. Shiller Online Data (Yale University) | http://www.econ.yale.edu/~shiller/data.htm | Public academic archive |
| Taiwan Stock Exchange Corporation (OpenAPI & historical reports) | https://www.twse.com.tw/zh/terms/use.html | Open Government Data License, v1.0 (`https://data.gov.tw/license`) |
| U.S. Bureau of Labor Statistics Public Data API | https://www.bls.gov/developers/termsOfService.htm | Public Data API Terms of Service (retrieved 15 December 2026) |
| U.S. Department of the Treasury — Fiscal Data API | https://fiscaldata.treasury.gov/about-us/#license | Public domain (U.S. Government) |
| U.S. Securities and Exchange Commission — EDGAR APIs | https://www.sec.gov/search-filings/edgar-application-programming-interfaces | Public domain / SEC fair-access policy |
| Welch & Goyal Equity Premium Prediction Data (through 2025) | https://www.ivo-welch.org/professional/goyal-welch/ | Public academic archive (post-2022 FRED/Bloomberg series excluded) |

## Mandatory Provider Notices (verbatim)

- Taiwan Stock Exchange Corporation, 2023–2026, FMSRFK/MI_INDEX/BWIBBU_d/TWT49U/TWTAUU/TWTB8U/TWT49UDetail — https://data.gov.tw/license
- Central Bank of the Republic of China (Taiwan), 2026, Statistical Database — https://data.gov.tw/license
- U.S. Bureau of Labor Statistics data retrieved 15 December 2026 (BLS.gov cannot vouch for the data or analyses derived from these data after the data have been retrieved from BLS.gov).
