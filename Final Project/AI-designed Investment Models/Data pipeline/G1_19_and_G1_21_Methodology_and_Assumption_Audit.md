# Gate 1 Methodology Reference (`G1-19` & `G1-21`), Non-Material Influence Audit, and Plan Assumption Self-Assessment

Compiled on **2026-12-11** (Gemini 4 Neon in Antigravity) pursuant to Student Decision **Entry 163** and approved Version 4 Sections 0.4, 3.4, 5.2, 7.5, 10, and 17. All empirical statistics below are computed deterministically from real downloaded Stage 1–2 datasets via reusable pure functions in `Data pipeline/core/deflation_stability.py` and `Data pipeline/core/scoring.py` (zero invented data; zero locked test data touched).

---

## 1. Finalized `G1-19` Scoring, Target Representation, Winner Selection, and Diagnostics

Implemented in reusable pure-function module `Data pipeline/core/scoring.py` and frozen in `Data pipeline/gate1_parameters_v1.json`:

### 1.1 Primary Result Tuple
- **View:** View 1 (strict frozen cutoff)
- **Cutoff:** `2018-12` (pre-COVID training `<= 2018-12`, future test months `2019-01`..`2026-11`)
- **Quadrant:** `Q4` (locked test-side companies in future months)
- **Pass & Horizon:** Tier 2 (buy-to-sell, inputs strictly `input_period_end <= buy_month`), `h = 1` month (`h ∈ {1, 12, 36, 60}` evaluated separately with explicit `incalculable_reason` flags for impossible horizons)

### 1.2 "Best of Both Worlds" Scale-Free Target Decomposition `(m, w)`
For any scored monthly `[adj_low, adj_high]` envelope anchored to `adj_anchor` (buy-month adjusted close in Tier 2, or prior-month adjusted close in Tier 1):

$$y_{\text{high}} = \log\!\left(\frac{\text{adj\_high}}{\text{adj\_anchor}}\right), \qquad y_{\text{low}} = \log\!\left(\frac{\text{adj\_low}}{\text{adj\_anchor}}\right)$$

$$m = \frac{1}{2}(y_{\text{high}} + y_{\text{low}}) = \frac{1}{2}\log\!\left(\frac{\text{adj\_high} \cdot \text{adj\_low}}{\text{adj\_anchor}^2}\right), \qquad w = y_{\text{high}} - y_{\text{low}} = \log\!\left(\frac{\text{adj\_high}}{\text{adj\_low}}\right) \ge 0$$

- **Invariance:** Both $m$ (directional return magnitude) and $w$ (high–low amplitude/gap) are 100% invariant to share-price level, listing currency, and stock splits.
- **Exact Joint Score Equivalence (`|det J| = 1`):** Because the linear transformation $\begin{pmatrix} m \\ w \end{pmatrix} = \begin{pmatrix} 1/2 & 1/2 \\ 1 & -1 \end{pmatrix} \begin{pmatrix} y_{\text{high}} \\ y_{\text{low}} \end{pmatrix}$ has constant Jacobian determinant $\det J = -1$ ($|\det J| = 1$), any continuous joint probability model $p(y_{\text{high}}, y_{\text{low}})$ has the **mathematically identical joint $\log_{10}$ likelihood Score** as $p(m, w)$:
  $$\log_{10} p_{M,W}(m, w) = \log_{10} p_{Y_H, Y_L}(y_{\text{high}}, y_{\text{low}}) - \log_{10}|\det J| = \log_{10} p_{Y_H, Y_L}(y_{\text{high}}, y_{\text{low}}).$$
- **Diagnostic Marginal Decomposition:** Alongside the primary joint Score, every evaluation table separately reports the marginal directional Score on $m$ and the marginal scale-free gap Score on $w$.

### 1.3 IPW Per-Company Mean $\log_{10}$ Likelihood Score
1. Average entry $\log_{10}$ likelihoods over all valid scored months **within each company $i$ first**: $s_i = \frac{1}{T_i}\sum_{t=1}^{T_i} \log_{10} p(m_{i,t}, w_{i,t} \mid x_{i,t})$.
2. Weight company means across the scored company set $C$ by inverse sampling probability $w_i = 1 / \text{draw\_probability}_i$:
   $$\text{Score}_{\text{IPW}} = \frac{\sum_{i \in C} w_i s_i}{\sum_{i \in C} w_i}, \qquad n_{\text{eff}} = \frac{\left(\sum_{i \in C} w_i\right)^2}{\sum_{i \in C} w_i^2}.$$
   Averaging within company first prevents long-lived companies from drowning out recent listings; IPW prevents oversampled strata from drowning out undersampled strata.

### 1.4 Winner-Selection Rule vs. Separate Diagnostics (Entry 163)
- **Official Winner-Selection Rule (`cheapest_within_50pct_bound_ladder`):**
  1. Identify the highest-scoring candidate model $b = \arg\max_j \text{Score}_{\text{IPW}}(j)$ across identical company sets $C$.
  2. For every candidate $j$, compute company-level paired differences $d_{j,i} = s_{j,i} - s_{b,i}$ on $i \in C$, the IPW mean paired difference $\hat{d}_j = \frac{\sum_i w_i d_{j,i}}{\sum_i w_i} \le 0$, and the company-clustered IPW paired standard error:
     $$\text{SE}(\hat{d}_j) = \sqrt{\frac{|C|}{|C|-1} \sum_{i \in C} \left(\frac{w_i}{\sum_{k \in C} w_k}\right)^2 (d_{j,i} - \hat{d}_j)^2}.$$
     *(For $b$ itself, $\hat{d}_b = 0$ and $\text{SE}(\hat{d}_b) = 0$, matching Version 4 Section 7.5 so the best row is always inside its own band without injecting self-variance.)*
  3. Treat candidate $j$ as tied with $b$ iff it lies inside the **50% two-sided uncertainty bound**:
     $$|\hat{d}_j| \le z_{0.75} \cdot \text{SE}(\hat{d}_j), \qquad z_{0.75} = \Phi^{-1}(0.75) \approx 0.67448975.$$
  4. **Winner** = candidate inside the 50% tie band with the **lowest complexity/collection cost (`cost_rank`)** (implementing `W6` cell 46's parsimony principle).
- **Mandatory Separate Diagnostics (NOT winner-selection rules):**
  1. **Strictly highest mean $\log_{10}$ likelihood Score (`diagnostic_strictly_highest_model_id` & `diagnostic_strictly_highest_ipw_score`):** Always recorded alongside the winner together with a boolean `winner_differs_from_strictly_highest` flag so results can be directly compared against pure-highest-Score selection.
  2. **Plain MAE and RMSE in log-return percentage points (`100 * |pred - actual|`):** Reported for $m$, $w$, $y_{\text{high}}$, and $y_{\text{low}}$ across all applicable quadrants/horizons, while keeping $\log_{10}$ likelihood as the course `Score` (directly rewarding calibrated uncertainty and penalizing overconfidence).

---

## 2. Empirical `G1-21` Stability Benchmark & Non-Material Influence Audit

### 2.1 Why Real-Data Testing Reversed the Initial Option-1 Deflation Proposal
Over 90% of project measures (ratios, margins, leverage, valuation multiples, growth rates, interest rates/spreads, local inflation, and log price targets $(m, w)$) are **already unit- and currency-free** and never undergo FX or CPI conversion.

For the remaining **monetary-level measures** (principally `market_cap` and any monetary macro/revenue levels), we tested four deflation/conversion methods on **real Stage 2 data (`2000-01`..`2026-10`)** across all **20 reporting currencies** observed in our clean `11,681`-issuer frame (`USD`, `TWD`, `CNY`, `CAD`, `EUR`, `BRL`, `JPY`, `HKD`, `GBP`, `SGD`, `AUD`, `ILS`, `MXN`, `CHF`, `ARS`, `INR`, `KRW`, `CLP`, `MYR`, `ZAR`) by passing a **constant-real-value business** ($0\%$ true real change; nominal local value grows strictly with local inflation) through each method and measuring the **non-material fake volatility and drift** injected:

| Currency (`ISO2/ISO3`) | BIS Mo. CPI? | IMF CPI / PPP? | `FX_2025` | `PPP_2025` | `PLI = PPP/FX` | **Method 1 (`FX -> US CPI`) Fake 12m Std / Peak-to-Trough** | **Method 2c (`Annual IMF PPPEX -> US PCE`) Fake Jan Jump / P2T** | **Tier 2 (`IMF CPI log-lin` vs. BIS CPI) 12m Err / P2T** | **Tier 1 (`BIS Local CPI -> Fixed 2025`) Fake RER Drift** |
| :- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| **`TWD`** (`TW/TWN`) | **NO** | Yes / Yes | `31.18` | `13.66` | `0.438` (`2.28x`) | `5.2%` / **`51.6%`** | **`13.6x`** Jan / `35.6%` (`33.3%` smooth) | *(Tier 2 active for TWD)* | *(Uses Tier 2: ~0.6%–0.8% est.)* |
| **`JPY`** (`JP/JPN`) | Yes | Yes / Yes | `149.65` | `94.76` | `0.633` | `9.7%` / **`160.9%`** | `7.5x` Jan / `17.9%` | `0.46%` / `2.4%` | **`0.0%` / `0.0%`** |
| **`EUR`** (`XM/EMU`) | Yes | **NO / NO** | `0.887` | *(missing)* | *(missing)* | `8.8%` / **`78.3%`** | *(unavailable)* | *(Tier 1 covers 100%)* | **`0.0%` / `0.0%`** |
| **`GBP`** (`GB/GBR`) | Yes | Yes / Yes | `0.760` | `0.666` | `0.877` | `8.5%` / **`72.2%`** | `4.5x` Jan / `21.9%` | `0.55%` / `3.4%` | **`0.0%` / `0.0%`** |
| **`CNY`** (`CN/CHN`) | Yes | Yes / Yes | `7.188` | `3.398` | `0.473` (`2.12x`) | `5.1%` / **`51.9%`** | `4.7x` Jan / `32.5%` | `0.83%` / `6.9%` | **`0.0%` / `0.0%`** |
| **`KRW`** (`KR/KOR`) | Yes | Yes / Yes | `1422.2` | `788.4` | `0.554` | `9.4%` / **`75.6%`** | `7.2x` Jan / `19.2%` | `0.45%` / `2.2%` | **`0.0%` / `0.0%`** |
| **`HKD`** (`HK/HKG`) | Yes | Yes / Yes | `7.796` | `5.515` | `0.707` | `2.7%` / **`30.5%`** | `4.5x` Jan / `33.3%` | `0.81%` / `4.6%` | **`0.0%` / `0.0%`** |
| **`CAD`** (`CA/CAN`) | Yes | Yes / Yes | `1.398` | `1.163` | `0.832` | `7.4%` / **`61.7%`** | `3.8x` Jan / `9.9%` | `0.59%` / `2.9%` | **`0.0%` / `0.0%`** |
| **`AUD`** (`AU/AUS`) | Yes | Yes / Yes | `1.552` | `1.428` | `0.920` | `11.4%` / **`126.1%`** | `3.8x` Jan / `15.7%` | `0.55%` / `3.4%` | **`0.0%` / `0.0%`** |
| **`CHF`** (`CH/CHE`) | Yes | Yes / Yes | `0.832` | `0.951` | `1.144` | `7.5%` / **`91.9%`** | `6.0x` Jan / `12.1%` | `0.38%` / `2.1%` | **`0.0%` / `0.0%`** |
| **`BRL`** (`BR/BRA`) | Yes | Yes / Yes | `5.591` | `2.555` | `0.457` | `16.2%` / **`233.9%`** | `10.8x` Jan / `34.5%` | `0.88%` / `4.6%` | **`0.0%` / `0.0%`** |
| **`ARS`** (`AR/ARG`) | Yes | No / Yes | `1243.8` | `568.6` | `0.457` | `22.1%` / **`433.3%`** | `12.8x` Jan / `366.7%` | *(Tier 1 covers 100%)* | **`0.0%` / `0.0%`** |

### 2.2 US Price Deflator Stability Comparison (`2000-01`..`2025-01`, `301` common months)
| US Deflator | Latest Month on Disk | Cumulative Inflation (`2000-01`→`2025-01`) | Monthly Change Std | Max Rel. Diff vs. BLS NSA | Key Institutional Stability Properties |
| :- | :-: | :-: | :-: | :-: | :- |
| **`BIS US CPI` (`WS_LONG_CPI`)** | **`2026-10`** | `+88.19%` | `0.383%` | **`0.0000%`** | Identical to unrevised BLS `CUUR0000SA0`, live through `2026-10` (zero DBnomics freeze, zero seasonal-factor retroactive revisions), uniform with 18 other frame currencies. |
| **`BLS CPI-U NSA`** (`CUUR0000SA0`) | `2025-01` *(DBnomics)* | `+88.19%` | `0.383%` | `0.0000%` | Never retroactively revised; Laspeyres upper-level substitution bias mitigated by Jan 2023 annual weighting (`~0.031%/yr`). |
| **`BLS CPI-U SA`** (`CUSR0000SA0`) | `2025-01` *(DBnomics)* | `+88.47%` | `0.306%` | `0.9507%` | Retroactively revised every Feb (observed `0.238`-pt 2024 discrepancy between DBnomics `2025-01` and live BLS `2026`). |
| **`BEA PCE Chained`** (`DPCERG-M`) | **`2026-10`** | **`+71.90%`** | **`0.220%`** | `9.1212%` | **Fisher-ideal chain-weighted** (eliminates substitution bias; **43% lower monthly noise** than CPI-U NSA; Fed's preferred gauge); however revised during 5-yr NIPA benchmarks and US-only. |
| **`BEA GDP Deflator`** (`A191RD-Q`) | `2026-09` | `+77.01%` | `0.352%` | `6.9544%` | Quarterly step-only; covers business/export terms of trade rather than consumer basket; subject to NIPA benchmark revisions. |

### 2.3 Final Empirically Proven `G1-21` Architecture (Replaces Original Option 1!)
The student's tiered local-CPI proposal **decisively outperforms both Option 1 (`51.6%`–`433.3%` fake RER swings) and time-varying annual IMF `PPPEX` (`4.5x`–`13.6x` Dec→Jan spikes + ICP benchmark jumps + missing `EUR`)**, with one critical economic refinement proven by Taiwan's `PLI = 0.438` (`FX/PPP = 2.28x`):

1. **Tier 0 (`USD` native monetary levels):** Deflate directly to constant 2025 USD using **BIS/BLS US CPI NSA** (`WS_LONG_CPI` `US`, live through `2026-10`, zero seasonal revision, matching all non-US currencies identically), while storing **BEA Fisher-ideal PCE Chained (`DPCERG-M`)** as a paired US robustness sensitivity check (`+9.12%` cumulative substitution-bias comparison).
2. **Tier 1 (`19/20` frame currencies — Local monthly BIS `WS_LONG_CPI` -> constant 2025 local currency -> SINGLE FIXED 2025 anchor):**
   - Eliminates **`100%`** of fake historical RER swings (`0.0%` drift) and **`100%`** of annual PPP step jumps.
   - **Critical anchor distinction by economic quantity class:**
     - **`tradable_financial_level` (`market_cap`):** Divide constant-2025 local currency by **FIXED 2025 average Market FX (`BIS WS_XRU`)**. *Why:* Cross-listed equities (e.g., TSMC on TWSE vs. `TSM` ADR on NYSE) trade at market FX parity; dividing TWSE `market_cap` by `PPP_2025 = 13.66` instead of `FX_2025 = 31.18` would falsely inflate TWSE companies **`2.28x`** relative to identical NYSE ADRs!
     - **`domestic_economic_level` (domestic GDP per capita, local household income/revenue levels):** Divide constant-2025 local currency by **FIXED 2025 IMF PPP (`PPPEX_2025`)** (falling back to fixed 2025 FX for `EUR` where IMF DataMapper omits `EMU` PPP), correcting Balassa-Samuelson non-tradable price gaps with zero time-series step artifacts.
3. **Tier 2 (`TWD` — Taiwan, where BIS `WS_LONG_CPI` is absent):** Chain **IMF WEO `PCPIPCH`** (`1980`–`2026`) smoothly in log-linear monthly space (`expand_annual_index_to_monthly_log_linear`) to constant 2025 TWD → fixed 2025 anchor. Cross-validated across 17 BIS-covered economies, Tier 2 achieves median **`0.59%`–`0.83%`** 12-month error vs. monthly BIS CPI (**10x–40x more stable** than Method 1's `51.6%` TWD swing and eliminating `PPPEX`'s `13.6x` Jan jumps).
4. **Tier 3 (Fallback only — `0/20` current currencies need it):** Period market FX (`BIS WS_XRU`) → nominal USD → US deflator.
5. **Mandatory Metadata & FX-Free Robustness:** Every converted monetary row carries `deflation_tier`, `deflation_method_flag`, and `anchor_basis`, AND every company size feature is paired with **100% FX- and CPI-free within-exchange market-cap percentile ranks**.

### 2.4 Comprehensive Non-Material Influence & Structural-Break Audit Across All Metrics
| Metric Family | Observed Non-Material Break / Artifact | Direct Empirical Evidence in Our Downloaded Data | Mandatory Pipeline Guardrail |
| :- | :- | :- | :- |
| **US Money Supply (`housing_trade_money_fx`)** | **Fed H.6 May 2020 Regulation D** reclassified savings deposits into M1. | `fed_h6_money.csv`: `M1` SA jumped **`+235.9%`** in 1 month (`$4,856.4B` → `$16,312.5B`), while `M2` SA changed `+5.09%` (`$17,064.0B` → `$17,931.9B`). | **Exclude raw `M1`**; use continuous `M2` exclusively. |
| **BIS Total Credit (`private_household_credit`)** | Reporting-coverage & SNA standard transitions (`TC_ADJUST=U`). | `bis_WS_TC_csv_col.zip` (`XDC`): Unadjusted series contain single-quarter fake jumps of **`66.67%` (GB)**, **`34.94%` (HK)**, **`30.37%` (KR)**, **`9.90%` (JP, 1997)**, **`5.79%` (CN, 2016)**. | **Enforce `TC_ADJUST='A'` (Break-Adjusted)** exclusively. |
| **SEC Balance Sheets (`Assets`, `Debt`)** | **ASC 842 / IFRS 16** capitalized operating leases on **Jan 1, 2019** (1 day after `2018-12` cutoff!). | First `1,001` CIKs in `companyfacts.zip`: `OperatingLeaseRightOfUseAsset` jumped **27x** (`15` → `405` filers in `2019` → `490` in `2020`); `OperatingLeaseLiability` jumped **33x** (`12` → `397`). | Emit `asc842_regime` flag (`pre_asc842` / `post_asc842`) + lease-stripped ratios (`assets_ex_rou`, `debt_ex_op_lease`) alongside raw ratios. |
| **SEC Revenue (`Revenues`)** | **ASC 606** migrated XBRL revenue tags in **2018**. | First `1,001` CIKs in `companyfacts.zip`: `RevenueFromContractWithCustomerExcludingAssessedTax` jumped **45x** (`5` in `2017` → `228` in `2018` → `298` in `2019`) while `Revenues` fell from `366` to `248`. | Deterministic multi-tag canonical revenue coalescing with `xbrl_tag_used` provenance flag. |
| **Taiwan Monthly `[low, high]` (`w_gap`)** | **TWSE Daily Price Limit widened from `±7%` to `±10%` on June 1, 2015** + stock-dividend/bonus-share conventions. | Verified TWSE regulatory regime shift (`2015-06-01`) + full-market `TWT49U` (`1,184` events in `2024` separating stock splits/rights from cash dividends). | Record `twse_price_limit_regime` (`pct_7` vs. `pct_10`) in `calendar_master_v1.tsv` + adjust all TW prices via `TWT49U` split/rights factors. |
| **US CPI Seasonal Revisions** | Annual BLS seasonal factor re-estimation alters past SA values. | `bls_v1_cpiu_2024` vs. DBnomics `BLS/cu/CUSR0000SA0` (`2025-01` freeze): `0/12` exact matches (`0.238`-pt max diff). | Use unrevised `BIS WS_LONG_CPI` (identical to BLS NSA through `2026-10`) for deflation; direct primary BLS API for live US CPI updates. |
| **International PPP Benchmarks** | World Bank ICP benchmark resets (`2011` → `2017` → `2021`) retroactively shift levels 10–25%. | IMF `PPPEX` diverges `16.5%`–`35.6%` peak-to-trough from local CPI and creates `4.5x`–`13.6x` Dec→Jan spikes. | Never use time-varying annual `PPPEX` as a monthly deflator; restrict PPP strictly to the single static `2025` anchor for domestic economic levels. |

---

## 3. Gate 1 Assumption & Plan-Validity Self-Assessment (Candid Report of Necessary Revisions)

Per Entry 163, we explicitly test whether Version 4's planning assumptions still hold given Stage 0–2 findings and the student's **100% free-source, 72-hour collection constraint**:

| Original Version 4 Assumption | Observed Reality (Stages 0–2) | Verdict & Required Plan Action |
| :- | :- | :- |
| **1. Frame & `26`-Stratum Split (`11,681` clean issuers, `p=0.20`, `min_pop=150`)** | Verified cleanly on disk (`10,319` US + `1,362` TW; `3,299` `very_complete` at `>= 9/12 @ 80% >= 5 FYs`; `26` strata guaranteeing `>= 30` locked test & `>= 120` train companies per stratum). | **HOLDS COMPLETELY — ZERO RESTART NEEDED.** `lock-splits` is 100% valid and immutable regardless of free vs. paid collection pace. |
| **2. US Batch-1 Free Budget (`360`–`960` US companies inside 72 hours)** | **CONTRADICTED (Drastic Operational Constraint):** Verified free US price source (`alpha_vantage`) caps at `25 req/day` (`2` req/company = `12` companies/day). In **72 hours**, free AV fetches at most **`35` US companies total** (`~28` train + `~7` locked test), far below `n_min = 30` across `22` US strata (`150` US companies for `30` locked test takes `12` calendar days; `360` takes `30` days). No other verified permissive free US stock API offers unlimited historical pulls. | **DRASTIC STAGE 3 ADAPTATION REQUIRED (No restart needed):** Shift Stage 3 Batch-1 high-N empirical backbone to **100%-free, unlimited TWSE (`4` Taiwan strata, `240` training companies = `60`/stratum in `~2–3` hrs, extensible up to all `~878` active train TW issuers)**, while running **nested-prefix US Batch-1** starting immediately with today's remaining free AV quota (`9`–`12` US companies/day, cleanly resumable day-by-day without changing any lock!). Candidly note that full US multi-stratum power requires running the automated daily script over multiple days or later lifting the paid-tier deferral. |
| **3. Multi-Year Company Fundamentals in Both US & Taiwan** | **PARTIALLY CONTRADICTED:** US has `100%` historical SEC XBRL (`2009`–`2026`, `18,403` CIKs on disk), whereas TWSE OpenAPI (`t187ap05/06/07`) is **latest-snapshot-only (`2026`)**. | **PLAN ADAPTATION:** Treat Stage 3 as an honest **two-pillar empirical design** — Taiwan provides high-N multi-stratum power for all **9 macro families + price-range positive control**, while US provides multi-year SEC XBRL company fundamentals + macro (scaling day-by-day). Flag Taiwan historical MOPS bulk archives for optional Stage 4 terms-verified widening; NEVER back-fill `2026` TWSE snapshots into earlier years (zero look-ahead leak!). |
| **4. Original `G1-21` Option 1 (`Period FX -> US CPI`) Stability** | **CONTRADICTED:** Real BIS/IMF audit showed `51.6%`–`433.3%` fake RER swings under Option 1. | **REVISED IN `gate1_parameters_v1.json`:** Replaced with verified Tier-1/2/3 local-CPI + fixed-2025-anchor method (Section 2.3 above). |
| **5. Continuity Across `2018-12` Cutoff (Macro & Accounting)** | **PARTIALLY CONTRADICTED:** Discovered ASC 842 (`27x`–`33x` lease jump in `2019`), ASC 606 (`45x` tag jump in `2018`), Fed H.6 M1 (`+235.9%` May 2020), BIS `WS_TC` unadjusted breaks, and TWSE `±7%`→`±10%` (`2015-06`). | **MITIGATED VIA EXPLICIT GUARDRAILS:** All regime flags baked directly into `calendar_master_v1.tsv` and canonical ingestion rules (Section 2.4). |

### Mandatory Scheduled Self-Assessment Checkpoints
Per Entry 163, assumption self-assessments will be executed and logged automatically whenever significant new empirical data arrives:
1. **Checkpoint 1 (Gate 1 Lock — Completed, Entry 165):** Documented above; `lock-splits` froze `11,681` issuers across `26` strata (`9,344` train, `2,337` locked test, `min_locked_test_in_any_stratum = 33`, `min_train_in_any_stratum = 130`; SHA-256 hashes logged in `Dataset index.tsv` and `opening_ledger.tsv`).
2. **Checkpoint 2 (Stage 3 Initial Free-Source Pilot Fetch — Completed, Entry 166):**
   - **TWSE `TWT49U` (`2003`–`2026`):** `23/24` years returned `OK` with **`18,654` full-market corporate-action events**; `2003` revealed TWSE's exact archive floor **`2003-05-05` (ROC 92/05/05)** (`stage3_lock_and_fetch.py` updated to query `startDate=20030505` for `2003`).
   - **TWSE `FMSRFK` survivorship check (`8` drawn train companies, `2` per Taiwan stratum):** **`8/8` (`100%`) returned valid monthly `[low, high]` prices (`1,428` rows total)**, including **`2/2` DELISTED Taiwan companies (`S05`, `157` monthly rows)** — proving Taiwan provides genuine survivorship-free active + delisted monthly prices 100% free with no daily cap!
   - **Alpha Vantage free US pilot (`9` drawn train companies using `18` calls; `23/25` used today):** **`9/9` (`100%`) returned valid `TIME_SERIES_MONTHLY_ADJUSTED` + `SPLITS` (`2,140` monthly rows, `6` splits)**, including **`1/1` DELISTED US company** (`0` empty responses!).
   - **Retain-by-default & safety guards:** Zero-request rerun (`requests_sent = 0`) cleanly retained all `24` `TWT49U`, `123` `FMSRFK`, and `9` AV US pairs while `av_stopped_daily_cap = True` prevented exceeding the `24`/day safe margin (`0` locked test companies touched, `0` individual prices printed).
3. **Checkpoint 3 (Pre-Gate 2 — After Stage 3 Full Batch-1 Alignment & `evaluate-value`):** Re-verify TWSE `TWT49U` split-adjustment math against US splits, `G1-07` `very_complete` skew (`SMD`), positive-control power, `M2`/macro signal stability, and free daily AV US accumulation.
4. **Checkpoint 4 (Pre-Gate 3 & Pre-Stage 6 Opening):** Full leakage, survivorship, delisting-share, and regime-break audit prior to student final pre-test guess and one-shot locked-test opening.
