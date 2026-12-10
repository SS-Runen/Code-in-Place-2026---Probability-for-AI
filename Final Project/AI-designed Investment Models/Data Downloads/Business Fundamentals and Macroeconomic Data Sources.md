Locking the window to **1947–2025** (including 2025 full-year reports released in 2026\) gives you 79 years—or **948 monthly observations**—of modern post-war economic history. That removes the need for pre-1947 historical reconstructions while keeping strict rules against modern-only features that truncate the sample, missing-data bias, and macro revision look-ahead.

## **1\. Finalized Data List for 1947–2025**

| Layer | Finalized 1947–2025 Data & Free Machine-Readable Sources | Role in Monthly/Annual Min-Max & 1-Month Trading Models |
| :---- | :---- | :---- |
| **Macro & Regional Indicators** | **FRED & ALFRED** (St. Louis Fed), **BEA** NIPA/regional income, **BLS** CPI/PPI/employment, **BIS** long credit-to-GDP & debt-service series, **IMF** / **World Bank** / **Eurostat** / **OECD** | GDP, debt-to-GDP, private debt, real personal/disposable income, rates, spreads, FX, and trade weighted by geographic revenue share; use **ALFRED** vintage dates so models see only real-time releases. |
| **Market Prices & Factors** | **Tiingo**, **Alpha Vantage**, **Finnhub**, **OpenFIGI**, **GLEIF**, **Ken French Data Library** (monthly factors/industries from 1926), **SEC EDGAR** Form 15/25 & submission.zip delisting records | Daily OHLCV (with unified split+dividend adjustments on High/Low as well as Close), monthly/annual realized \[Min, Max\] targets \+ timestamps, tradable month-start/month-end execution anchors, and delisted/bankrupt tickers. |
| **Profitability & Footnotes** | **SEC EDGAR** APIs & bulk archives (10-K, 10-Q, 8-K, 20-F, 6-K, Form 4, 13F), **XBRL International** (filings.xbrl.org), **Japan FSA EDINET v2** | Revenue, margins, cash flows, debt, geographic segments, and footnote/MD\&A items (uncommenced leases, purchase commitments, guarantees, unconsolidated affiliates/VIEs, contingencies, supply-chain finance) aligned to **filing date**. |

## **2\. Truncating the Timeline vs. Dropping a Feature (1947–2025)**

Every candidate feature sits in a trade-off between **sample length ($T$)** and **feature breadth ($P$)**. Over a fixed 1947–2025 window, adding a feature that starts in 1995 or 2010 cuts your usable sample by 50–80%, while deleting entire rows to get complete cases can discard roughly 90% of observations.

### **When to Accept a Truncated Timeline (Keep the Feature, Shorten the Sub-Sample)**

Accept a shorter sub-sample (e.g., 1994–2025 or 2009–2025) for a feature only when **all three** hold:

> 1. **Structural relevance to profitability or range:** The indicator directly captures a transmission channel absent from 1947–1993 data—such as firm-level geographic revenue exposure, granular off-balance-sheet obligations, or modern credit/market-stress regimes.  
> 2. **Non-redundant signal:** Adding it improves out-of-sample forecast accuracy or portfolio risk-adjusted performance beyond core macro, valuation, momentum, and volatility features.  
> 3. **Sufficient post-cutoff regimes:** The truncated window still spans multiple business cycles, rate regimes, and drawdowns rather than a single calm expansion.

### **When to Remove a Feature to Preserve the 1947–2025 Window**

Drop or exclude a feature from the full 1947–2025 panel when **any** of the following apply:

* **High missingness or short history with weak marginal gain:** Most proposed predictors add little independent value once established factors and macro series are accounted for, and features with severe missingness should be pruned rather than forcing sample truncation.  
* **Heavy parameter instability across decades:** Predictors whose relationship with returns flips or decays across historical regimes hurt out-of-sample stability when forced across 79 years.  
* **Redundancy with broader 1947-capable proxies:** A narrow post-2000 indicator that closely tracks a broader series already available from 1947 (such as broad GDP, CPI, interest rates, spreads, or factor returns) rarely justifies losing decades of history.

**Practical architecture rule:** Run **two parallel tracks** rather than one compromised dataset—a **Full-Span Track (1947–2025)** using variables available across the full window (with vintage macro data where available), and a **Deep-Disclosure Track (1994/2009–2025)** adding granular firm filings, geographic revenue splits, and footnote obligations.

## **3\. Data Needed for Preliminary Numeric Analysis & Window Constraint Tests**

Before locking your final feature list and sub-sample boundaries, assemble a **preliminary diagnostic dataset** covering 1947–2025 with five components:

> 1. **Target Envelope & Execution Table (stock\_id, year\_month, year):** Monthly and annual realized Min(Low), Max(High), timestamps of those extremes, month-start/month-end tradable prices (Open/Close), rolling volatility/range features, and delisting flags/returns so range accuracy and 1-month execution feasibility can be tested side by side.  
> 2. **Candidate Feature Matrix with Exact Start/End Dates:** Every macro, debt, income, factor, and fundamental/off-balance-sheet variable tagged with its **first valid observation date**, **latest valid 2025/2026 release date**, and **missing-rate profile** by decade and ticker.  
> 3. **Point-in-Time vs. Revised Macro Pairs:** Parallel vintage and latest-revised series (e.g., via ALFRED) for GDP, disposable income, and inflation so you can test whether revision gaps alter feature ranking or forecast error.  
> 4. **Sub-Sample & Regime Labels:** Indicators for historical sub-periods (e.g., pre- vs. post-1994 filing availability, pre- vs. post-2009 XBRL, expansion vs. recession/credit-stress regimes) to test parameter stability over time.  
> 5. **Baseline Benchmark Series:** Simple rolling historical-range/mean baselines and standard factor/macro benchmarks so every candidate feature is judged on **incremental out-of-sample gain** rather than raw in-sample fit.

### **Four Preliminary Numeric Tests to Run First**

* **Coverage vs. Sample-Size Curve:** Plot usable observations and regime counts as you vary the start year (1947, 1960, 1971, 1994, 2009\) across candidate feature subsets.  
* **Missingness & Imputation Sensitivity Test:** Measure how feature rankings and model errors shift under complete-case filtering, feature pruning, and point-in-time imputation.  
* **Incremental Out-of-Sample & Feature-Importance Test:** Use walk-forward/rolling validation with penalized linear models, tree ensembles, or neural baselines to test whether adding a late-starting feature improves monthly/annual min-max error and 1-month trading metrics over the shared window.  
* **Sub-Period Stability Check:** Compare feature importance and error across early vs. late decades to spot indicators that help only in recent years versus those that generalize across 1947–2025.