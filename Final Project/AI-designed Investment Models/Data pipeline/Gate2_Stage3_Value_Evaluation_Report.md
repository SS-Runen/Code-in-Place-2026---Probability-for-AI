# Gate 2 Report — Stage 3 Open-Training Value Evaluation (`Q1(2018-12)`, `Tier 2, h = 1` Only)

**Generated:** 2026-12-14 (Gemini 4 Neon in Antigravity)
**Authority & Frozen Locks:** `gate1_parameters_v1.json` (`SHA-256 = ca1e28e779d1a9c1...`), `d02_preregistration_v1.json` (`SHA-256 = e3566efc17b1c8fb...`, logged in `opening_ledger.tsv`, Log Entry `195`), `master_seed = 20261211`.
**Strict Lock & Privacy Boundaries Verified:** `0` `locked_test_company` rows touched; `2019-01`–`2026-11` strictly closed (`G1-17`); `Tier 1` and `Tier 2 h in {12, 36, 60}` strictly unscored/unseen for future versioned `v2` extension; zero individual stock prices emitted.

---

## 1. Evaluated Open-Training Scope & Realized Partial-Batch IPW Weights

- **Target cell:** `View 1` pre-COVID cutoff `2018-12` (`Q1(2018-12)`), **`Tier 2, h = 1` month** (`buy_month` in `1999-12..2018-11`, `sell_month <= 2018-12`; `228` non-overlapping back-to-back periods `>= 3` -> formal verdicts enabled per `G1-24`).
- **Probability model story (`G1-10` + locked `D-05` Option A):** Joint density over invertible natural-log `(m, w)` ($|\det \mathbf{J}| = 1$, where bold $\mathbf{J}$ is the $2 \times 2$ Jacobian matrix, distinct from arrow-marked 1D predictor vector $\vec{x}$ and scalar variables): $m \mid \vec{x} \sim \mathcal{N}(\hat{\mu}_m(\vec{x}), \hat{\sigma}_m^2)$ and $w \mid \vec{x} \sim \text{Hurdle-LogNormal}(\hat{p}_0, \hat{\mu}_{\ln w}(\vec{x}), \hat{\sigma}_{\ln w}^2)$ with Jeffreys-smoothed $\hat{p}_0$.
- **Multiple-testing rule (locked `D-03`):** Exact rational `Fraction` **`BH` at `10%` FDR (primary)** + **`BY` at `10%` FDR (diagnostic)** across `m_primary = 12`, two-step placebo schedule (`n1 = 200`, `k_max = 10`, `N_total = 2,200`).
- **Row accounting & G1-12 delisting share (`15,612` in-cutoff `Tier 2, h = 1` pairs across `122` active pre-2019 training companies):**
  - `observed_full_month`: **`15,350` (`98.32%`)** — scored.
  - `target_intra_month_split_unadjusted_hl`: `227` (`1.45%`) — excluded cleanly by split-contamination guard.
  - `target_delisted_during_hold`: **`25` (`0.160%`)** — excluded and reported per `G1-12` Option 1 (zero imputation).
  - `target_price_source_unavailable`: `7` (`0.045%`); `target_partial_month_excluded`: `3` (`0.019%`).
- **Partial-frame coverage notice (`core/scoring.py` realized IPW weights, `weight_basis = "train"`):**
  - Covers **`6 / 26` strata** (`3,910 / 9,344` training-side entities; `4,889 / 11,681` frame entities; `20` US strata unobserved and excluded from numerator/denominator):
    - `S02` (TW active `2000_2009`): `n = 30 / 289` (`w = 9.63x`) — **meets `n_min = 30`**
    - `S04` (TW active `pre_2000`): `n = 30 / 268` (`w = 8.93x`) — **meets `n_min = 30`**
    - `S05` (TW delisted): `n = 27 / 211` (`w = 7.81x`) — `3` of `30` fetched companies had post-2018 or single-month rows
    - `S03` (TW active `2010_on`): `n = 18 / 338` (`w = 18.78x`) — `12` of `30` fetched companies IPO'd in `2019–2025`
    - `S00_very_complete` (US SEC XBRL): `n = 16 / 2,639` (`w = 164.94x`) — **below `n_min = 30`; carries `~67%` of covered IPW weight!**
    - `S09` (US FPI delisted): `n = 1 / 182` (`w = 182.00x`) — probe only.
  - **Consequence for Kish $n_{\text{eff}}$:** On the `4` cross-market TW+US families (`115–120` companies), `n_eff_kish = 29.1` (just under `n_eff_min = 30` because `S00` is only `n = 15–16` with `165x` weight). Adding `14–15` more free `S00` companies (2 days of free Alpha Vantage pulls) will lift `S00` to `n = 30` and `n_eff_kish` above `50`.

---

## 2. Built-in Controls & `G1-23` Real-SE Calibration Verification

| Check | Scope | Deciding Mode | Gain (IPW) | Placebo Centre | 95% Noise Floor | Excess Gain | Exact $p$ (`N`) | Status |
| :- | :- | :- | -: | -: | -: | -: | :- | :- |
| **Positive Control (`lag1_w_gap`)** | `120` cos (`14,873` rows) | `time_block` | `+0.03202` (`m: -0.00026`, `w: +0.03228`) | `+0.00066` | `+0.01160` | **`+0.03136`** | **`0.000454` (`0/2,200`)** | **PASSED** -> sets **`delta_min = 0.003136`** (`10%` of `+0.03136`; ref `0.0043`) |
| **Negative Control (`output_labour`, TW+US)** | `120` cos (`15,117` rows) | `time_block` | `-0.00647` (`co_split: +0.00045`) | `-0.00226` | `+0.00566` | `-0.00421` | `0.7214` (`144/200`) | **CLEAN** (`0` warnings; `AR(1)` `max \|Δρ\| = 0.027`) |
| **Negative Control (`output_labour_us_monthly`)** | `14` cos (`2,160` rows) | `time_block` | `-0.00373` (`co_split: +0.00814`) | `-0.00468` | `+0.03609` | `+0.00095` | `0.4726` (`94/200`) | **CLEAN** (`0` warnings; Time-Block removed `+0.00814` month-tag artifact) |
| **`G1-23` Real-SE Coverage (`40,000` SIMULATED draws)** | `5` observed strata SEs | Adaptive `HN(5x)` | Min 90% coverage across $\tau \in [0.001, 0.200]$: **`0.92545`** (at $\tau = 0.060$) | — | Pass floor: `0.88 - 3*0.00162 = 0.8751` | — | — | **PASSED** (`0.9255 >= 0.8751`) |

- Positive-control diagnostic error (log-return percentage points): `m` MAE = `7.16` pct pts (`RMSE = 10.83`), `w` MAE = `8.28` pct pts (`RMSE = 32.84`).
- All economy-level `AR(1)` placebo series matched empirical lag-1 persistence within **`max |rho_sim - rho_obs| <= 0.0437`** and had near-zero correlation with real series (**`|mean_corr| <= 0.0272`**).

---

## 3. Pre-Registered Primary Results (`m_primary = 12`, Raw Comparable Form) vs. Alternate Comparable Forms

**Headline primary verdict:** **`0 / 12` passed `BH` at `10%`** and **`0 / 12` passed `BY` at `10%`** (`0` `BH`/`BY` disagreements). **All `12 / 12` landed in `Cannot tell`** — none was set aside as `No gain worth collecting` because uncertainty ranges remain wide (`upper_90_bound > delta_min = 0.00314` for all 12 families) given small US sample size (`n = 13–17`) and raw-ratio outliers in linear regression.

| Rank (`BH`) | Family ID | Level | Cos (`Rows`) | Primary Gain (`TB`) | Primary Excess | Primary `SE_eff` | Primary `Upper 90%` | Primary $p$ (`N`) | `BH` / `BY` Verdict | **Alternate Form** (`rank` / `12m Δ`) Excess & $p$ (`N`) | Form-Dep? | Sec 7.4 Class |
| -: | :- | :- | -: | -: | -: | -: | -: | :- | :- | :- | :-: | :- |
| 1 | `gov_debt_gdp` | econ | `120` (`14,910`) | `-0.00485` | **`+0.00685`** | `0.00943` | `+0.01066` | `0.1194` (`23/200`) | `Cannot tell` / `Cannot tell` | `+0.01071`, `p = 0.1343` (`200`) | No | `Unknown` |
| 2 | `long_rates_yield_curve` | econ | `14` (`2,160`) | `+0.01023` | **`+0.01647`** | `0.03376` | `+0.06576` | `0.2239` (`44/200`) | `Cannot tell` / `Cannot tell` | **`+0.03688`**, **`p = 0.0118`** (`2,200`, `w: +0.0292`) | No | `Unknown` |
| 3 | `inflation` | econ | `120` (`15,117`) | `+0.00026` | `+0.00358` | `0.00910` | `+0.01523` | `0.2587` (`51/200`) | `Cannot tell` / `Cannot tell` | `+0.00144`, `p = 0.4030` (`200`) | No | `Unknown` |
| 4 | `private_household_credit` | econ | `17` (`2,324`) | `+0.00292` | `+0.00818` | `0.06051` | `+0.10245` | `0.4080` (`81/200`) | `Cannot tell` / `Cannot tell` | `+0.01310`, `p = 0.3532` (`200`) | No | `Unknown` |
| 5 | `policy_short_rates` | econ | `17` (`2,434`) | `-0.00371` | `+0.00010` | `0.02041` | `+0.02986` | `0.4975` (`99/200`) | `Cannot tell` / `Cannot tell` | **`+0.02584`**, **`p = 0.0345`** (`2,200`, `w: +0.0211`) | No | `Unknown` |
| 6 | `housing_trade_money_fx` | econ | `120` (`15,117`) | `-0.02657` | `-0.00292` | `0.03267` | `+0.02717` | `0.5622` (`112/200`) | `Cannot tell` / `Cannot tell` | `+0.01025`, `p = 0.1343` (`200`) | No | `Unknown` |
| 7 | `income_consumption_profits` | econ | `14` (`2,160`) | `-0.00992` | `-0.00294` | `0.01516` | `+0.01501` | `0.6269` (`125/200`) | `Cannot tell` / `Cannot tell` | `+0.00338`, `p = 0.3184` (`200`) | No | `Unknown` |
| 8 | `debt_leverage` | comp | `13` (`293`) | `-0.00464` | `-0.00152` | `0.01033` | `+0.01234` | `0.6517` (`130/200`) | `Cannot tell` / `Cannot tell` | `-0.00185`, `p = 0.6766` (`200`) | No | `Unknown` |
| 9 | `investment` | comp | `14` (`382`) | `-0.00625` | `-0.00303` | `0.02222` | `+0.03030` | `0.6915` (`138/200`) | `Cannot tell` / `Cannot tell` | `-0.00626`, `p = 0.8060` (`200`) | No | `Unknown` |
| 10 | `size_valuation` | comp | `15` (`491`) | `-0.76680` | `-0.72782` | `4.91777` | `+7.32222` | `0.9005` (`180/200`) | `Cannot tell` / `Cannot tell` | **`+0.01785`**, `p = 0.0945` (`200`, `w: +0.0163`) | No | `Unknown` |
| 11 | `profitability` | comp | `15` (`373`) | `-16.16706` | `-16.16076` | `16.12389` | `+10.35438` | `0.9950` (`199/200`) | `Cannot tell` / `Cannot tell` | **`+0.02200`**, `p = 0.0697` (`200`, `w: +0.0145`) | No | `Unknown` |
| 12 | `shares_payouts` | comp | `115` (`14,068`) | `-0.23282` | `-0.22288` | `0.22175` | `+0.13192` | `1.0000` (`200/200`) | `Cannot tell` / `Cannot tell` | **`+0.01178`**, **`p = 0.000454`** (**`0/2,200`**, `Gain shown`, `w: +0.0120`) | **YES** | **`Local`** |

*(Uncollected Stage 2 family transparently noted: `credit_spreads` had `0` raw series downloaded in Stage 2.)*

---

## 4. Key Empirical & Assumption Self-Assessment Findings (Entry `163` Milestone Check)

1. **Major Finding 1 — Extreme Raw-Ratio Outliers Destroy Unclipped Linear Gaussian/LogNormal Likelihoods (Confirmed Directly on Disk):**
   - Observable quantiles in open `Q1(2018-12)` `Tier 2, h = 1` explain the three negative raw primary Scores completely:
     - `operating_margin` (`n = 541`): median `+0.056`, 95th pct `+0.620`, **min = `-50.7657`** (`-5,077%` from near-zero revenue) -> blew up raw linear `profitability` to **`-16.17`**, whereas within-month **rank** flipped it to **`+0.02200` excess (`p = 0.0697`)**.
     - `book_to_market` (`n = 491`): median `+0.483`, 95th pct `+2.000`, **max = `402.0946`** -> blew up raw linear `size_valuation` to **`-0.767`** (`-48.53` company-split), whereas within-month **rank** flipped it to **`+0.01785` excess (`p = 0.0945`)**.
     - `trailing_12m_div_yield` (`n = 14,068`): median `0.0229`, 99th pct `0.1682`, **max = `4.4004`** (`440%` spike in US `S00`) -> blew up raw linear `shares_payouts` to **`-0.233`** (`S00` alone `-0.470`), whereas:
       - **Within-month rank (`alternate`)** achieved **`+0.01178` excess gain (`3.76x` `delta_min`), `0/2,200` exceedances (`p = 0.000454`, `Gain shown`)**, driven cleanly by tighter volatility `w` (`+0.01196`)!
       - Even in **raw form**, ALL THREE mature Taiwan strata already achieved **`Gain shown`** individually: `S02` (`n = 30`, `ex = +0.00483`), `S04` (`n = 30`, `ex = +0.00947`, `se = 0.00377`), and `S05` (`n = 24`, `ex = +0.01909`, `se = 0.01034`).
   - **Actionable takeaway for models (`model_preprocessed/`):** Keep canonical `aligned_base/` untouched (zero winsorization/imputation), and make **within-month rank or training-fold winsorized ratios** the default preprocessing for company-level accounting/payout families in future `v2` / modeling stages!
2. **Major Finding 2 — 12-Month Rate Changes Outperform Raw Rate Levels for Volatility `w`:**
   - For US interest-rate families, 12-month changes (`alternate`) beat raw levels sharply (`long_rates_yield_curve`: `+0.03688` excess, `p = 0.0118` over `2,200` copies; `policy_short_rates`: `+0.02584` excess, `p = 0.0345` over `2,200` copies), almost entirely through monthly range amplitude `w` (`+0.0292` and `+0.0211`) rather than direction `m`.
3. **Major Finding 3 — All Positive Signals So Far Live Primarily in Volatility Amplitude `w`, Not 1-Month Direction `m`:**
   - Across `positive_control_past_range` (`w: +0.0323` vs `m: -0.0003`), `shares_payouts` rank (`w: +0.0120` vs `m: -0.0001`), `long_rates_yield_curve` 12m change (`w: +0.0292` vs `m: +0.0008`), `policy_short_rates` 12m change (`w: +0.0211` vs `m: +0.0011`), `size_valuation` rank (`w: +0.0163` vs `m: -0.0018`), and `profitability` rank (`w: +0.0145` vs `m: +0.0004`), 1-month ahead predictability is heavily concentrated in the **high-low envelope width `w`**, confirming the value of your `G1-19` `(m, w)` decomposition and `D-05` `Hurdle-LogNormal` choice!

---

## 5. Hierarchical Pooling (Adaptive Grid-Bayes) & Section 7.5 Set Selection

### 5.1 Adaptive Grid-Bayes Pooling Across Strata (Cross-Market Families)
| Family | Strata Pooled | Pooled Mean $\hat{\mu}$ | Between-Stratum $\hat{\tau}$ | Unsampled-Stratum 90% Range | $P(\theta_{\text{new}} > \delta_{\min})$ | Meets `0.75` Funding Bar? |
| :- | :- | -: | -: | :- | -: | :-: |
| `gov_debt_gdp` | All `5` observed (`H = 5`; `2` at `>= 30`) | `+0.01353` (`>=30`: `+0.01342`) | `0.01501` (`>=30`: `0.04960`) | `[-0.02206, +0.04976]` | **`0.737`** (`>=30`: `0.611`) | Close (below `0.75`) |
| `shares_payouts` (raw) | All `5` observed (`H = 5`; `2` at `>= 30`) | `+0.00594` (`>=30`: `+0.00752`) | `0.01039` (`>=30`: `0.01153`) | `[-0.01595, +0.02916]` | **`0.619`** (`>=30`: `0.696`) | Close (below `0.75` raw; strong in rank!) |
| `inflation` | All `5` observed (`H = 5`; `2` at `>= 30`) | `+0.00024` (`>=30`: `-0.00220`) | `0.00751` (`>=30`: `0.02439`) | `[-0.01764, +0.01846]` | `0.353` (`>=30`: `0.381`) | No |
| `housing_trade_money_fx` | All `5` observed (`H = 5`; `2` at `>= 30`) | `-0.00706` (`>=30`: `-0.01693`) | `0.02430` (`>=30`: `0.06944`) | `[-0.06410, +0.04934]` | `0.335` (`>=30`: `0.347`) | No |

### 5.2 Section 7.5 Candidate-Set Selection (`cheapest-within-50%-bound` vs. `strictly highest` Diagnostic)
- **Global TW+US Scope (`114` common companies, `13,743` rows, `11` sets evaluated, Time-Block CV):**
  - **Winner (`cheapest-within-50%-bound`, `z = 0.6745`):** **`inflation`** (`Score = +0.76748`, `cost_rank = 1.0`).
  - **Strictly highest `Score` diagnostic:** **`inflation`** (`+0.76748`, agrees with winner). `BASELINE_ONLY` (`+0.75855`, `d = -0.00893`, `SE = 0.00411`) fell **outside** the `50%` tie band (`0.00277`).
  - **`rows_equal_to_best.py` cross-verification:** **`tool_verified = True`**, **`matches_core_scoring = True`** (`tool_winner = inflation`).
- **US / SEC-Covered Scope (`8` common companies with all 12 families simultaneously observed, `128` rows, `69` sets evaluated, Time-Block CV — thin probe only!):**
  - **Winner & strictly highest diagnostic:** **`housing_trade_money_fx`** (`+0.80000`, `cost_rank = 1.0`, vs. `BASELINE_ONLY +0.78820`, `d = -0.01180`, `SE = 0.01290`).
  - **`rows_equal_to_best.py` cross-verification:** **`tool_verified = True`**, **`matches_core_scoring = True`** (`tool_winner = housing_trade_money_fx`).

---

## 6. Stage 4 Data-Collection Targeting & Exploration Queue (Plan Sections 7.5 & 8)

Because `0/12` primary raw-form families crossed the `0.75` funding bar yet (while `shares_payouts` rank cleared `Gain shown` at `p = 0.000454` and `gov_debt_gdp` pooled reached `0.737`), **Plan Section 8's exploration & minimum-stratum queue governs Stage 4 directly:**

1. **Priority 1 — Lift `S00_very_complete` (US) from `n = 16` to `n_min = 30` (`+14` free US companies; `2` days at `<= 24` free Alpha Vantage calls/day starting `2026-12-15`, `$0` cost):**
   - Immediately solves BOTH the `n_eff_kish = 29.1 < 30` bottleneck AND the `n = 13–17` under-powered probe limit across all `8` US-only macro and SEC fundamental families (`long_rates_yield_curve`, `policy_short_rates`, `private_household_credit`, `size_valuation`, `profitability`, `investment`, `debt_leverage`, `income_consumption_profits`).
2. **Priority 2 — Dedicated `>= 20%` Exploration Share Across Unobserved US Strata (`20` strata at `n = 0`):**
   - Continue drawing along the frozen deterministic nested prefix across US non-VC exploration strata (`S06–S26`) so anti-skew coverage expands beyond `6/26` strata.
3. **Priority 3 — Free Uncapped Taiwan Depth (`S03` & `S05` pre-2019 `Q1` counts currently `18` and `27`, `< 30`):**
   - Because `12` of the `30` fetched `S03` (`2010_on`) companies IPO'd in `2019–2025`, fetching the next `~20` pre-2019 `S03` and `3` pre-2019 `S05` Taiwan companies along their frozen nested prefixes (free uncapped TWSE `FMSRFK`) brings **all `4` Taiwan strata (`S02–S05`) to `>= 30` inside `Q1(2018-12)`** in minutes!
4. **Priority 4 — Pre-Register Rank/Change Forms & Missing Sources (`v2`):**
   - Lock rank-based / training-winsorized forms for company accounting/payout families (`shares_payouts`, `profitability`, `size_valuation`) and 12-month change forms for rate families (`long_rates_yield_curve`, `policy_short_rates`) in `d02_preregistration_v2.json` alongside any new tiers/horizons (`Tier 1`, `h = 12`) before Stage 5's second `evaluate-value` run, and optionally evaluate adding a public-domain Fed credit-spread series to fill uncollected `credit_spreads`.

---

## 7. Errata & Historical Context Addendum (2026-12-14, `DEF-17`)

Subsequent code/data audits at commit `098ce9c` (`Audit_098ce9c_Revalidation_and_Mitigation_Plan.md`) identified six clarifications documented here without altering the preserved historical Gate 2 Stage 3 numbers above:

1. **`S04` master pool vs. sampled count (`§2` above):** At the Gate 2 Stage 3 snapshot (`141` usable training companies), the true `S04` training-pool size in `entity_master_v1.tsv` was `251` (not `268`, which is an adjacent stratum's pool).
2. **TW `S05` 3-company (`189`-row) shortfall cause (`§2` & `§3` above):** Re-inspection of raw TWSE `FMSRFK` files proved those `3` entities / `189` rows (and `378` total across the `148`-company Stage 4 set) carried the exact sentinel `-8000.0` in VWAP while raw `A/B` (`High`/`Low`) remained valid (`100%` inside `[Low, High]`), rather than single-month IPO/post-2018 truncation alone. Stage 4 `stage3_align.py` repairs all `378` `-8000.0` rows (and Entry `213` locks Anchor Option 1, uniformly preferring `MI_INDEX` closing price over VWAP).
3. **`n_eff_kish < 30` mandatory partial-frame caveat (`DEF-10`):** Across all `12` pre-registered Stage 3 tests above, Kish effective company counts were `12.97 <= n_eff_kish <= 29.13 < 30` (`n_eff_min = 30`), so **none of those partial-batch Gate 2 estimates are established for the full 11,681-company operating frame** (`"not established for the frame"`, now emitted automatically in `evaluate_value_report.json` and `evaluate_value_verdicts.tsv`).
4. **Historical Section 7.5 discrepancy (`§5` above, `DEF-11`):** In the pre-fix Stage 3 code, `run_section75_candidate_ladder` dropped non-common `US`-only families down to `8` common companies and used company-only `paired_se = 0.00411` instead of `max(paired_se_company, paired_se_time_block)` on economy-containing sets. Fixed code now enforces `min_common_companies = 15`, recomputes realized IPW weights on the common subset, and enforces the paired time-block SE floor.
5. **Unadjusted secondary diagnostics (`DEF-12`):** Secondary per-stratum and alternate-form labels reported above reflected unadjusted single-test placebo checks rather than multiplicity-adjusted formal confirmations; fixed code uses exact rational `Fraction` inequalities (`exact_placebo_p_le`) and labels passing secondary checks **`Exploratory signal (unadjusted)`**.
6. **Reporting & `G1-23` standards (`DEF-13`, `DEF-18`):** Single-row extreme fundamental ratios belong to empirical `p01`/`p99` quantiles rather than unvalidated single-row `min`/`max`, and `G1-23` coverage verification enforces the strict `0.88` bar without `3 * SE_MC` downward slack (`Option 2A` `Student-t(m)` + `Hurdle-LogNormal(w)` screening is locked in `gate1_parameters_v2.json`).
7. **Stage 5 Supersession Note (`2026-12-18`, `Entries 250–273`):** Subsequent Stage 5 readiness evaluation (`Stage5_Analyze_Gaps_and_Readiness_Report.md`) permanently rejected §6 Priority 4's `within_month_rank` proposal in favor of closed-form **`robust_softsign`** (`D4a-ratio` & `NL-H3`), split `oecd_ecb_stress_stage4` into `24` candidate families (`H6-Split` + `D1 Option A`), locked `within-economy W5_2004` z-scoring without `is_TW` (`D3`, `D3-Window`) alongside `het` residual scale (`D4c`) and `Option H2-H`/`NL-H2` (`D4b`), and tightened both `BH` and `BY` FDR hurdles to **`5%`** with `delta_min >= max(0.003, 10% pos_ctrl)` (`gate1_parameters_v4.json`).
