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
- **Exact Joint Score Equivalence ($|\det \mathbf{J}| = 1$):** Because the linear transformation $\begin{pmatrix} m \\ w \end{pmatrix} = \begin{pmatrix} 1/2 & 1/2 \\ 1 & -1 \end{pmatrix} \begin{pmatrix} y_{\text{high}} \\ y_{\text{low}} \end{pmatrix}$ uses the $2 \times 2$ Jacobian matrix $\mathbf{J}$ (bold upper-case to distinguish 2D matrices/arrays from scalar random variables $M, W, Y_H, Y_L$ and arrow-marked 1D vectors such as $\vec{y} = (y_{\text{high}}, y_{\text{low}})^T$) with constant determinant $\det \mathbf{J} = -1$ ($|\det \mathbf{J}| = 1$), any continuous joint probability model $p(y_{\text{high}}, y_{\text{low}})$ has the **mathematically identical joint $\log_{10}$ likelihood Score** as $p(m, w)$:
  $$\log_{10} p_{M,W}(m, w) = \log_{10} p_{Y_H, Y_L}(y_{\text{high}}, y_{\text{low}}) - \log_{10}|\det \mathbf{J}| = \log_{10} p_{Y_H, Y_L}(y_{\text{high}}, y_{\text{low}}).$$
- **Diagnostic Marginal Decomposition:** Alongside the primary joint Score, every evaluation table separately reports the marginal directional Score on $m$ and the marginal scale-free gap Score on $w$.

### 1.3 IPW Per-Company Mean $\log_{10}$ Likelihood Score
1. Average entry $\log_{10}$ likelihoods over all valid scored months **within each company $i$ first**: $s_i = \frac{1}{T_i}\sum_{t=1}^{T_i} \log_{10} p(m_{i,t}, w_{i,t} \mid \vec{x}_{i,t})$ (here $\vec{x}_{i,t}$ is the 1D predictor vector for company $i$, month $t$, and $T_i$ is the scalar count of scored months).
2. Weight company means across the scored company index set $C$ (plain upper-case set, not a matrix) by inverse sampling probability $w_i = 1 / \text{draw\_probability}_i$:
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
| **`TWD`** (`TW/TWN`) | **NO** | Yes / Yes | `31.18` | `13.66` | `0.438` (`2.28x`) | `5.2%` / **`51.6%`** | **`13.6x`** Jan / `35.6%` (`33.3%` smooth) | *(Tier 2 active; unmeasured on TWD)* | *(Uses Tier 2; 16-cur. inferred range `0.38%`–`2.15%`, median `0.74%`)* |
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
   - Eliminates **`100%`** of added historical Real Exchange Rate (RER) swings (`0.0%` added RER drift relative to local BIS CPI — note candidly that this measures zero *added FX/RER distortion relative to local CPI*, NOT zero true local-inflation measurement or basket-substitution error, as illustrated by the `9.12%` US CPI-U vs. BEA PCE cumulative divergence) and **`100%`** of annual PPP step jumps.
   - **Critical anchor distinction by economic quantity class:**
     - **`tradable_financial_level` (`market_cap`):** Divide constant-2025 local currency by **FIXED 2025 average Market FX (`BIS WS_XRU`)**. *Why:* Cross-listed equities (e.g., dual-listed foreign issuers with a primary home-exchange share class and a U.S. ADR) trade at market FX parity; dividing foreign-exchange `market_cap` by `PPP_2025 = 13.66` instead of `FX_2025 = 31.18` would falsely inflate home-market issuers **`2.28x`** relative to identical U.S. ADRs!
     - **`domestic_economic_level` (domestic GDP per capita, local household income/revenue levels):** Divide constant-2025 local currency by **FIXED 2025 IMF PPP (`PPPEX_2025`)** (falling back to fixed 2025 FX for `EUR` where IMF DataMapper omits `EMU` PPP), correcting Balassa-Samuelson non-tradable price gaps with zero time-series step artifacts.
3. **Tier 2 (`TWD` — Taiwan, where BIS `WS_LONG_CPI` is absent):** Chain **IMF WEO `PCPIPCH`** (`1980`–`2026`) smoothly in log-linear monthly space (`expand_annual_index_to_monthly_log_linear`) to constant 2025 TWD → fixed 2025 anchor. Cross-validated across all **`16`** non-USD BIS+IMF economies, Tier 2 achieves **12-month error min `0.38%` (`CHF`), Q1 `0.54%`, median `0.74%`, Q3 `0.88%`, max `2.15%` (`INR`)** against monthly BIS CPI (exact `std_12m_pct_q3 = 0.8822%`; inferred for `TWD`, where BIS lacks monthly CPI; still far more stable than Method 1's `51.6%` TWD swing and eliminating `PPPEX`'s `13.6x` Jan jumps). *(Erratum note: immutable `gate1_parameters_v1.json` line 93 cited `0.59%–0.83%`, which were the `CAD` and `CNY` rows; the exact full 16-currency distribution above governs.)*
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

---

## 4. Independent Audit Errata, Quantitative Caveats, and Pre-Alignment Engineering Contracts (2026-12-11)

Following independent review and replication of Claude Fable 5.2's 2026-12-11 audit reports (Entries 171–174, 177–178), every confirmed numeric caveat, erratum, and mandatory engineering requirement for upcoming Stage 3–6 segments is consolidated here without mutating frozen `v1` lock/parameter files or approved baseline Plan v4:

1. **Governance Errata (`gate1_parameters_v1.json` & Plan v4 baseline):**
   - `gate1_parameters_v1.json` remains unconditionally immutable; its line 93 Tier-2 description (`0.59%–0.83%`) is superseded in narrative precision by the verified 16-currency distribution (`0.38%`–`2.15%`, median `0.74%`, IQR `0.54%`–`0.88%`, unmeasured for `TWD`).
   - Three illustrative slips in untouched baseline Plan v4 (`Data collection plan/Data collection plan, fourth version, proposed 2026-12-10.md`) carry zero computational effect: line 33's `2010-11`→`2015-12` example spans `61` months (vs. `60`-month bound); line 350 computes $0.9^{10} = 34.9\%$ where `12` anchor items are named ($0.9^{12} = 28.2\%$); line 354 calls `150 / 730` `20%` (`20.55%`, superseded by Gate 1 batch design). Additionally, Plan line 213's `SIMULATED` digits come from one middle-of-distribution world (`1,000`-world 5th–95th percentiles: straight-line centre `+0.00045`..`+0.00388`, floor `+0.00330`..`+0.02287`, spread ratio `4.6x`..`133.5x`; qualitative claims hold in `100%` of worlds).
2. **Scoring, Winner Rule, and Multiple-Testing Hardening (`core/scoring.py`):**
   - **Identical company sets & tie-break order:** `select_winner_cheapest_within_50pct_bound` and `compute_paired_score_difference_se` strictly refuse non-identical company sets (`ValueError`) and implement Plan line 521 exact tie-break order (`highest Score -> lowest cost_rank -> fewest n_families -> alphabetical model_id`).
   - **Quantified winner-rule lean (two candidates):** Under `z = 0.67448975`, a cheaper model truly worse by `0, 0.5, 1, 2, 3` paired SEs is selected winner with probability `0.7500, 0.5693, 0.3724, 0.0925, 0.0100` (strictly-highest-Score diagnostic always printed beside it).
   - **Realized partial-batch IPW weights (`S-6` & `5.11`):** Never apply full-batch `stage3_batch1_train_sample.tsv` weights to a partially fetched subset (on the `17`-company pilot, full-batch weights distort TW vs. US `S00` by `8.0x`); always compute realized weights via `compute_realized_stratum_ipw_weights()` and restrict scope statements strictly to strata with observed companies (`weight_basis="train"` $R_h/n_h$ vs. `"frame"` $N_h/n_h$ differ by `<= 0.5239%` across the 26 strata). `n_eff_min = 30` always means **Kish** $n_{\text{eff}} = (\sum w_i)^2 / \sum w_i^2$.
   - **Exact whole-number BH/BY step (`5.3`):** `evaluate_bh_fdr_exact()` uses exact `Fraction` comparison to avoid all `80/5,340` IEEE-754 double-precision tie errors at $N_{\text{total}} = 10 m - 1$, supporting both standard BH (`PRDS`/positive-dependence assumption) and Benjamini-Yekutieli (`BY`, arbitrary dependence, dividing by $H_m$).
   - **Target `(m, w)` conventions (`5.10` & `S-13`):** `compute_midpoint_and_gap_target` uses natural logarithm ($\ln$). Marginal Scores for $m$ and $w$ sum to the joint Score only under independence. Any unconstrained normal density on $w \ge 0$ loses $-\log_{10}(1 - p)$ Score/entry (`0.0044`, `0.0223`, `0.0458` for `1%, 5%, 10%` negative-tail probability). Density support on $w \ge 0$ and handling of any future `high == low` ($w = 0$; currently `0/3,568` fetched rows) remain student probability-model choices.
3. **Horizon & Power Scope Limits (`5.1`, `5.2`, `5.6`, `S-7`):**
   - Under frozen `G1-24` `min_back_to_back_periods = 3`, test windows hold `< 3` non-overlapping periods at `h = 36` (`2` under `2018-12`, `1` under `2022-12`) and `h = 60` (`1` under `2018-12`, `0` under `2022-12`; TW `2004`–`2018` also holds `2` at `h = 60`), so formal statistical test verdicts apply to `h ∈ {1, 12}` while `h ∈ {36, 60}` are reported descriptively.
   - Under drawn free-only Batch 1 (`n = 5` in `21` US exploration strata), `80%` one-sided `5%` detectable gain is `1.112` spreads (normal) / `1.359` (exact `t`) vs. `0.454 / 0.465` at `n = 30` and `0.321 / 0.325` at `n = 60`: `n < 30` strata report coverage/feasibility only until scaled.
   - Before Gate 2, re-run `coverage_at_other_designs.py` (`40,000` draws) with the **actual measured Gate-2 strata counts and real standard errors** (preview on assumed SEs passed `0.88` bar narrowly at `0.8870 ± 0.0016`).
4. **Mandatory `align-entries` & Stage 4 Contracts (`S-9`, `S-10`, `S-12`, `C-X01`, `D-X04`, `D-X05`):**
   - **Split-only price anchor & `<= 2026-11` window filter (`S-12`):** NEVER use Alpha Vantage `5. adjusted close` as price anchor (it removes dividends across `156` observed dividend months, injecting future-dividend look-ahead bias); reconstruct split-only factors strictly from `SPLITS` (US) and `TWT49U` (TW), verify via a planted-dividend test, and drop any partial current-month bars after `2026-11` (Alpha Vantage already returns partial `2026-12`).
   - **Historical cutoff-safe filer status (`S-9` & `C-X01`):** Direct `submissions.zip` audit over `8,068` SEC-matched issuers found `81/5,302` (`1.53%`) pre-2018 and `91/6,970` (`1.31%`) pre-2022 issuers with domestic-vs-foreign form drift vs. 2026. `align-entries` must recompute `domestic_vs_foreign_filer(c)` from SEC filing dates `<= c` rather than consuming 2026 snapshot columns in cutoff models.
   - **Supplemental calendar/accounting event flags (`S-10`):** Without altering frozen `calendar_master_v1.tsv`, `align-entries` emits: (i) `twse_oct2008_down_limit_3_5pct` for `2008-10` (FSC emergency `3.5%` down-limit `2008-10-13`..`2008-10-24`, restored `2008-10-27`), (ii) per-company-fiscal-year `asc842_adopted_fy` (FASB ASU 2016-02 applied to PBE fiscal years beginning after `2018-12-15`, so non-calendar FYs adopted later in `2019`), and notes that Federal Reserve H.6's `2026-07-28` IRA/Keogh netting update was applied retroactively to the start of the series, leaving **aggregate `M2.M` continuous with no step break** (only M2 sub-components were restated).
   - **Gated loader & bookkeeping boundaries (`D-X04`, `D-X05`):** View 2 refits may pass `allow_closed_post_cutoff=True` only after verifying an `opening_ledger.tsv` entry for those months; Stage 4 test-side integrity checks remain strictly value-free bookkeeping reads (never invoking the scoring reader inside `score-locked-test`).

---

## 5. Gate 1 `v2` Addendum: Anchor Option 1 & Option `2A` Screening Story (2026-12-14, Entry `213`)

Following empirical calibration and lookahead benchmarking on Stage 4 open `Q1 (<= 2018-12)` `Tier 2, h = 1` training data (`16,656` rows across `132` companies; `14,076` matched TW rows across `115` companies) in `core/calibration_diagnostics.py` (`Replication snapshots/stage4_anchor_story_and_s05_diagnostics.json`), the student formally approved and locked two methodological updates in immutable **`Data pipeline/gate1_parameters_v2.json`** (`gate1_parameters_v1.json` remains preserved untouched):

1. **Anchor Price Option 1 (`MI_INDEX` Month-End Close):** Prior-month split-adjusted close (`prior_month_split_only_close`) is used uniformly across U.S. (`100%`) and Taiwan (`97.80%` `MI_INDEX` month-end closes, `2.20%` transparent VWAP fallback; raw VWAP columns preserved). Removing the TWSE `FMSRFK` intra-buy-month VWAP wedge (`SD = 6.45%`, `34.06%` of `Var(m_VWAP)`) eliminates `2.01x` buy-month market-return lookahead correlation (`+0.2006 -> +0.0998`), raises Purged Time-Block baseline `m` `Score` from `+0.24626` (`RMSE 11.07%`) to `+0.42395` (`RMSE 8.27%`), and preserves `w_gap` exactly (`max |diff| = 3.89e-16`).
2. **Option `2A` Baseline Screening Story (`Student-t(m)` + `Hurdle-LogNormal(w)`, Independent Marginals):** Because open `m` returns are heavy-tailed (excess kurtosis `17.46`), `m ~ Normal` was `underconfident` in central intervals (`64.9%` at `50%`, `2.36%` extreme `99%` exceedances, KS `p = 2.2e-86`) and lost `-0.09183` `Score` per entry vs. `m ~ Student-t` (`df ≈ 3.26`, `calibrated`, KS `p = 0.169` TB / `0.461` CS). Under locked Option `2A`, data-collection screening models **`m | X ~ Student-t`** (fold-baseline MLE degrees of freedom `df in [2.05, 200.0]` fixed inside each training fold for valid baseline-vs.-candidate & placebo comparisons) alongside **independent `w | X ~ Hurdle-LogNormal`** (`D-05` Option A, confirmed `calibrated` and `2.73x–3.50x` more skew-robust than shifted log-normal), while deferring scale-coupled `(m, w)` densities, `Hurdle-LogStudent-t(w)`, and neural-network models to Stage 5+ predictive modeling.

---

## 6. Gate 1 `v3`/`v4`, Phase-4 `G1-21` Addendum & Completed Checkpoints (`2026-12-18`)

1. **Gate 1 `v3` (`Option 3a`) & `v4` (`5%` FDR + `0.003` Floor):**
   - `gate1_parameters_v3.json` (Entry `217`, `opening_ledger.tsv` row `6`) preserves `v1` and `v2` untouched and locks `Option 3a` (`TW S05_rest = 161` train / `204` frame feasible pool, retaining all `30` fetched post-2004 `S05` companies while keeping `211/264` sensitivity).
   - `gate1_parameters_v4.json` (Entries `257–258`, `opening_ledger.tsv` row `8`) chains immutably onto `v3` and tightens `G1-24` multiple-testing hurdles from `10%` to **`5%` (`bh_fdr = 0.05`, `by_fdr_diagnostic = 0.05`)** with **`delta_min = max(0.003, 10% of positive_control_excess_gain)`** and `N_total >= max(2200, 20 * m_primary - 1)`. Across `Suites 8D`, `N_total = 2,200` remains sufficient for primary `BH` at rank `1` even under `m = 16` (`1/2201 = 0.0004543 < 0.000625`).
2. **Phase-4 `G1-21` Updated Empirical Stability & Hurdle Zero-Width Verification (`reproducible_claims_audit_output.json`):**
   - Fixing `CURRENCY_AREA_MAP["EUR"] = ("XM", "EURO")` and adding `EXTRA_HOME_ECONOMY_META` (`BM`/`KY`) expanded the verified BIS-vs.-IMF `G1-21` benchmark to **`18` currencies (`min = 0.38%`, `Q1 = 0.54%`, `median = 0.74%`, `Q3 = 0.89%`, `max = 8.06%`)**, kept `BM` deflator honestly `"missing"`, and activated genuine BIS `WS_XRU` `KYD/USD` (`tier3_fx_then_us_deflator`) for `KY`.
   - Across the final Stage 4 open dataset (`35,173` fetched monthly rows), **`30` exact zero-width (`high == low`, `w = 0`) `eq_hl` months** occurred cleanly without `-inf`, empirically validating locked `D-05` `Hurdle-LogNormal`.
3. **Checkpoint Progress:**
   - **Checkpoint 3 (Completed):** Gate 2 (`Gate2_Stage3_Value_Evaluation_Report.md`), Stage 4 closure (`f12cd60`, Entry `250`, `213` open + `263` TW / `15` US sealed, `116/116` protected Tier-1 backups), Phases 0–4 clean rebuild, and Stage 5 `analyze-gaps` + `Suites 6–10` readiness sweep (`Stage5_Analyze_Gaps_and_Readiness_Report.md`) are completed and verified (`0`-diff strict replays).
   - **Checkpoint 4 (Gated Ahead of Stage 6):** Full leakage, survivorship, delisting-share, and post-2018 regime-break audit remains gated ahead of `D7` (`G1-25` pre-test prior), `d02_preregistration_v2.json`, and any locked-test opening (`score-locked-test`).
