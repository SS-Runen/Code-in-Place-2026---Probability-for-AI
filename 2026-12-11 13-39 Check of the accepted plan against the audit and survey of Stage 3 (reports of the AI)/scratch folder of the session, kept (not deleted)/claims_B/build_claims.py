"""Builds the two TSV files for lines 169 to 382 of D from the rows below; validates quotes before writing."""
import csv, sys
from pathlib import Path

D = Path("/tmp/claude-1000/s/201488495666/scratchpad/from_git/accepted_fourth_version_as_read.md")
OUT_DIR = Path("/home/joachim/Documents/GitHub/Code-in-Place-2026---Probability-for-AI/2026-12-11 13-39 Check of the accepted plan against the audit and survey of Stage 3 (reports of the AI)/helper output, not yet checked")
lines = D.read_text(encoding="utf-8").split("\n")

# (key, line, quote, class, what_is_claimed, inputs_stated, backing_named, how_to_check, repeats_key)
R = []
def row(key, line, quote, cls, what, inputs, backing, how, rep=""):
    R.append(dict(key=key, line=line, quote=quote, cls=cls, what=what, inputs=inputs, backing=backing, how=how, rep=rep))

# ---- 0.3 Evidence words ----
row("score", 175, r'''$\log_{10}$ of the probability density a model assigns to what was observed (higher is better; course definition). A model's Score on a set is the mean over its entries''', "rule",
    "A model's Score on a set of entries is the arithmetic mean over the entries of log10 of the probability density the model assigns to the observed value (unit: log10 density per entry; higher is better).",
    "yes (175)", "none", "program test (compute Score on a made-up set with a known density and compare)")
row("gain", 176, r'''the Score of a model with the family minus the Score of the same model without it, evaluated on entries of companies (and/or time blocks) that neither model was fitted on''', "rule",
    "Gain of a measure family in a population = Score (mean log10 density per entry) of a model with the family minus Score of the same model without it, both on entries of companies or time blocks used in neither fit.",
    "yes (175, 176)", "none", "program test (made-up data: with and without a family, held-out entries only)")
row("estgain", 177, r'''first the mean per company, then the inverse-probability weighted mean over companies''', "rule",
    "Estimated gain = inverse-probability weighted mean over sampled companies of each company's mean per-entry Score difference (unit: Score per entry).",
    "partly: weights w_i = 1 / draw_probability_i stand on line 430 (outside this part)", "none", "program test")
row("spreadco", 178, r'''the standard deviation of the per-company gains''', "rule",
    "Spread between companies = standard deviation of the per-company gains (unit: Score per entry); the text does not say whether the divisor is n or n - 1.",
    "partly: divisor (n or n - 1) not stated", "none", "program test")
row("se", 179, r'''With $n$ independent companies, it is approximately $\text{spread between companies} / \sqrt{n}$''', "closed-form",
    "The standard error of an estimated gain from n independent companies is approximately the spread between companies divided by sqrt(n) (unit: Score per entry).",
    "yes (178, 179); standard formula", "none", "probability formula (standard error of a mean)")
row("range_pct", 180, r'''from the 25th to the 75th (or 5th to the 95th) percentile of the estimated gain when companies are resampled''', "rule",
    "The 50% range of a gain runs from the 25th to the 75th percentile and the 90% range from the 5th to the 95th percentile of the estimated gain over company resamples; upper_90_bound is the 95th percentile.",
    "partly: number of resamples and percentile interpolation method not stated", "none", "program test")
row("range_cov", 180, r'''Ranges built this way hold the true gain in about `50%` (`90%`) of repetitions (checked on simulated data in Section 18 before use)''', "simulation",
    "Company-resampling percentile ranges at 50% and 90% contain the true gain in about 50% and 90% of repeated simulated datasets (unit: share of repetitions).",
    "no: data-generating process, n and number of repetitions not stated", "none (refers to Section 18 of D, which names no program for this check)", "new simulation (coverage of percentile-bootstrap ranges on simulated data with known gain)")
row("widest3", 180, r'''the range uses the **widest of three applicable spreads**: from resampling companies, from resampling blocks of months, and of the family's placebo gains''', "rule",
    "For an economy-level family or a multi-month horizon, the range uses the largest of three spreads: company resampling, month-block resampling, and the spread of the family's placebo gains.",
    "partly: block length for month resampling and how a spread becomes a range not stated", "none", "program test")
row("placebo_shape", 182, r'''keeps the family's statistical shape (number of series, marginal distribution, persistence over time, missing-month pattern) and has, by construction, zero tie to the entry it is attached to''', "rule",
    "A placebo copy has the same number of series, marginal distribution, persistence over time and missing-month pattern as the real family and is built independent of the entry it is attached to.",
    "partly: the matching tolerance is left to Gate 1 (line 783 names a placebo persistence-matching tolerance)", "none", "program test (compare placebo and real family statistics within a tolerance)")
row("placebo_refuse", 182, r'''**A placebo is never chosen from real measures believed to be useless** (a belief can be wrong), and **a real series shifted in time is never used for the floor**''', "rule",
    "The placebo builder never uses a real measure (believed useless) or a time-shifted real series as a placebo copy for the noise floor.",
    "yes (182)", "none", "program test (placebo builder accepts only synthetic or reassigned inputs)")
row("reassign", 183, r'''every company receives the whole series of another company in its stratum by a seeded random permutation''', "rule",
    "Company-level placebo: each company gets the whole series of another company of the same stratum, assigned by a seeded random permutation within the stratum.",
    "partly: whether a company may receive its own series (fixed points of the permutation) is not stated", "none", "program test (replay from seed; permutation stays within strata)")
row("simplacebo", 184, r'''seeded synthetic series independent of all real data, matching the real family's persistence, cross-series covariance, and exact missing-month mask''', "rule",
    "Economy-level placebo: seeded synthetic series that match the real family's persistence and cross-series covariance and copy its missing-month mask exactly.",
    "partly: the persistence model (line 19 names AR(1)) and matching tolerance not stated here", "none", "program test")
row("floor", 186, r'''**Placebo centre**: their median. **Noise floor**: their 95th percentile (so `5%` of no-information copies score higher)''', "rule",
    "Placebo centre = median and noise floor = 95th percentile of the N placebo-copy estimated gains of one family in one population, so 5% of copies lie above the floor.",
    "partly: percentile interpolation method not stated", "none", "program test")
row("pworth", 188, r'''the posterior/predictive probability that a family's true excess gain above the placebo centre exceeds `delta_min`, computed from the pooled estimate (Section 7.3) and its spread''', "rule",
    "Probability worth collecting = posterior or predictive probability that the family's true gain minus placebo centre exceeds delta_min (Score per entry), computed from the pooled estimate and its spread.",
    "partly: the distribution used (normal from pooling in line 494?) is not stated", "none", "program test")
row("band_width", 190, r'''the real family's 90% range is about as wide as the band between minus and plus the noise floor, so it almost never fits inside it regardless of sample size''', "closed-form",
    "The width of a real family's 90% range is about equal to the width of the band from minus to plus the noise floor, so a zero-gain family's 90% range almost never fits inside that band, at any sample size.",
    "partly: requires that the placebo-gain spread equals the estimate's SE and a zero placebo centre; not stated", "plan_check_2b", "probability formula (normal: 90% range width 2 x 1.645 SE vs band 2 x 1.645 SE)")
row("old_rule_sim", 190, r'''a family with zero true gain received the `"no gain"` verdict in shares of only **`0.0588`, `0.0401`, and `0.0425`** (`~6%`, `~4%`, `~4%`) with `30`, `170`, and `620` companies''', "simulation",
    "Under the old rule (90% range inside plus/minus noise floor), a zero-gain family got the no-gain verdict in 0.0588, 0.0401 and 0.0425 of simulated datasets with 30, 170 and 620 companies (share of datasets).",
    "partly: number of simulated datasets and data-generating process not stated", "plan_check_2b, saved output lines 5, 8, 11", "replay of the named program")
row("new_rule_null", 190, r'''the corrected rule comparing `upper_90_bound < placebo_centre + delta_min` gives `"no gain"` in **`78.4%`, `79.8%`, and `80.2%`** of null cases when `delta_min = 2.49` SEs''', "simulation",
    "Under the rule upper_90_bound < placebo_centre + delta_min with delta_min = 2.49 SE, zero-gain families got no gain in 78.4%, 79.8% and 80.2% of simulated datasets at 30, 170 and 620 companies.",
    "partly: number of datasets not stated; which saved output lines hold these shares is not said clearly", "plan_check_2b", "replay of the named program")
row("new_rule_at_dmin", 190, r'''gives it wrongly in **`~5%`** (`0.0510, 0.0500, 0.0477`) of cases when the true gain equals `delta_min` (saved output lines 6, 9, 12)''', "simulation",
    "With true gain equal to delta_min, the corrected rule gave no gain in 0.0510, 0.0500 and 0.0477 of simulated datasets at 30, 170 and 620 companies (about 5%).",
    "partly: number of datasets not stated", "plan_check_2b, saved output lines 6, 9, 12", "replay of the named program")
# two-step placebo
row("trigger", 193, r'''Let `X1` be the count of the first `n1 = 200` placebo copies whose estimated gain is greater than or equal to the real family's estimated gain. If `X1 <= k_max`''', "rule",
    "X1 = number of the first 200 placebo copies whose estimated gain is >= the real family's; if X1 <= k_max (5 or 10), draw N_total - 200 more copies, else stop at 200 copies.",
    "yes (193)", "plan_check_4 (named in the heading, line 192)", "program test")
row("pformula", 193, r'''compute `p = (1 + X_total) / (N_total + 1)`; otherwise stop at `200` and compute `p = (1 + X1) / 201`''', "rule",
    "Placebo p-value: p = (1 + X_total) / (N_total + 1) after extension, else p = (1 + X1) / 201 when stopping at 200 copies.",
    "yes (193)", "none", "program test")
row("n2_2000", 193, r'''`2,000` more for `N_total = 2,200`''', "closed-form",
    "n2 = N_total - 200 = 2,200 - 200 = 2,000 additional placebo copies.",
    "yes (193)", "none", "arithmetic")
row("h0_uniform", 194, r'''Under $H_0$ (exchangeability of the real family and all `N_total` copies), `X1` is uniform on `{0..n1}` and `X_total` is uniform on `{0..N_total}`''', "closed-form",
    "Under exchangeability of the real family and all copies (no ties), X1 is uniform on the integers 0..n1 and X_total is uniform on 0..N_total.",
    "partly: absence of ties (continuous gains) is not stated", "plan_check_4", "probability formula")
row("proof_case1", 194, r'''If `alpha < (k_max + 2) / (n1 + 1)`, no stage-1 stop can have `p <= alpha`, so $P(p \le \alpha) \le P((X_{\text{total}} + 1)/(N_{\text{total}} + 1) \le \alpha) \le \alpha$''', "closed-form",
    "If alpha < (k_max + 2)/(n1 + 1), a stage-1 stop never gives p <= alpha, so P(p <= alpha) <= P((X_total + 1)/(N_total + 1) <= alpha) <= alpha under H0.",
    "yes (193, 194)", "plan_check_4", "probability formula (check each step of the proof)")
row("proof_case2", 194, r'''stage-1 stops contribute at most $(j - 1 - k_{\max}) / (n_1 + 1)$ and stage-2 extensions contribute at most $P(X_1 \le k_{\max}) = (k_{\max} + 1) / (n_1 + 1)$, summing to at most $j / (n_1 + 1) \le \alpha$''', "closed-form",
    "With j = floor(alpha (n1 + 1)) >= k_max + 2: stage-1 stops add at most (j - 1 - k_max)/(n1 + 1), stage-2 at most (k_max + 1)/(n1 + 1), total at most j/(n1 + 1) <= alpha.",
    "yes (193, 194)", "plan_check_4", "probability formula (check each step of the proof)")
row("pvals_count", 194, r'''all `2,201` distinct attainable p-values at `N_total = 2,200` (`k_max in {0, 5, 10}`) and all `1,438` distinct attainable p-values at `N_total = 1,439` (`n1 = 200, n2 = 1,239`, where `gcd(201, 1440) = 3`)''', "closed-form",
    "The two-step rule has 2,201 distinct attainable p-values at N_total = 2,200 (for k_max 0, 5, 10) and 1,438 at N_total = 1,439 (n2 = 1,439 - 200 = 1,239; gcd(201, 1440) = 3).",
    "partly: k_max for the N_total = 1,439 count not stated; whether stage-1 values (1 + X1)/201 are counted is not stated", "plan_check_4", "count of cases (enumerate the union of stage-1 and stage-2 p-values)")
row("maxexcess", 194, r'''confirms $\max_\alpha (P_{H_0}(p \le \alpha) - \alpha) = +0.0000000$ — the rule is **valid** with zero false-alarm inflation''', "closed-form",
    "Exact hypergeometric enumeration gives max over alpha of P_H0(p <= alpha) - alpha = +0.0000000 (probability, 7 decimals) at N_total = 2,200 and 1,439.",
    "partly: k_max values for N_total = 1,439 not stated", "plan_check_4", "count of cases (exact enumeration; or replay of plan_check_4)")
row("bh10thr", 195, r'''Under `true_p = 0.003` at BH rank-10 (`p <= 0.00694` for `144` tests)''', "closed-form",
    "The BH threshold at rank 10 among 144 tests at 10% FDR is 10 x 0.10 / 144 = 0.00694 (p-value).",
    "yes (195; 10% FDR on 196)", "plan_check_4", "arithmetic")
row("power_x10", 195, r'''stopping unless `X1 == 0` loses nearly half the power (`0.5476` vs. uniform-2,200 `0.9967`)''', "closed-form",
    "With each placebo copy beating the real family with probability 0.003, the power to reach p <= 0.00694 is 0.5476 with trigger X1 == 0 versus 0.9967 with 2,200 copies always drawn (probability).",
    "partly: N_total = 2,200 is implied by 'uniform-2,200', and the binomial model for X counts is not stated", "plan_check_4", "probability formula (binomial)")
row("power_k5", 195, r'''Using `k_max = 5` (`X1 <= 5`) achieves `0.9966` vs. `0.9967` (`99.99%` recovery), and `k_max = 10` (`X1 <= 10`) achieves `0.9967` vs. `0.9967` (`100.0%` recovery)''', "closed-form",
    "Same setting: power 0.9966 with k_max = 5 and 0.9967 with k_max = 10, against 0.9967 with 2,200 copies always (recovery 99.99% and 100.0%).",
    "partly: as the row above", "plan_check_4", "probability formula (binomial)")
row("copies_rank1", 196, r'''rank 1 requires `p <= 0.10 / m`, which needs at least `10 * m - 1` placebo copies (`1,439` copies for `m = 144`, `7,999` for `m = 800`, `14,399` for `m = 1,440`, `28,799` for `m = 2,880`)''', "closed-form",
    "BH rank 1 at 10% FDR over m tests needs p <= 0.10/m; since min p = 1/(N + 1), at least 10m - 1 copies are needed: 1,439 (m = 144), 7,999 (800), 14,399 (1,440), 28,799 (2,880).",
    "yes (193, 196)", "none", "arithmetic")
row("fixed2200", 196, r'''With `2,200` fixed copies (`min p = 1/2,201 = 0.000454`), rank 1 passes at `m = 144`, but rank 1 cannot pass at all at `m = 800, 1,440, 2,880` (`0.10 / 800 = 0.000125 < 0.000454`)''', "closed-form",
    "With 2,200 copies the smallest p-value is 1/2,201 = 0.000454, which is <= 0.10/144 but > 0.10/m for m = 800, 1,440 and 2,880 (0.10/800 = 0.000125).",
    "yes (196)", "none", "arithmetic")
row("rankfloor", 196, r'''only rank `4`, `7`, or `14` onward can pass''', "closed-form",
    "With min p = 1/2,201, the smallest BH rank k with k x 0.10/m >= 1/2,201 is 4 at m = 800, 7 at m = 1,440 and 14 at m = 2,880.",
    "yes (196)", "none", "arithmetic")
row("scalingrule", 196, r'''`(1)` scale `N_total >= 10 * m - 1` for all `m` gate tests; `(2)` **(Recommended)** pre-register a small set of primary tests `m_primary` at Gate 1''', "rule",
    "Copy-scaling options for the program: N_total >= 10 m - 1 over all m gate tests, or N_total >= 10 m_primary - 1 over pre-registered primary tests, or a fixed 2,200 copies.",
    "yes (196)", "none", "program test (assert N_total against m before the run)")
# verdicts
row("gaindet", 200, r'''`gain_detected = (estimated_gain > noise_floor) and passes_BH_FDR_at_gate`''', "rule",
    "gain_detected is true exactly when the estimated gain is strictly above the noise floor and the cell passes the gate's BH FDR test.",
    "yes (200)", "none", "program test")
row("belowmin", 201, r'''`below_min = (upper_90_bound < placebo_centre + delta_min)`''', "rule",
    "below_min is true exactly when the upper end of the 90% range is strictly below placebo centre plus delta_min (Score per entry).",
    "yes (201)", "none", "program test")
row("overlap_thr", 203, r'''once `delta_min` exceeds `3.2897` SEs (noise-floor alone) or `4.8418` SEs (BH rank-1 at `144` tests), `gain_detected` and `below_min` can hold at the same time''', "closed-form",
    "gain_detected and below_min can both be true once delta_min exceeds 3.2897 SE (noise floor only; 2 x 1.6449) or 4.8418 SE (BH rank 1 among 144 tests at 10%).",
    "partly: the normal model (noise floor at 1.645 SE, upper_90 at estimate + 1.645 SE, zero placebo centre) is not stated", "plan_check_4 (verdict-overlap)", "probability formula (normal quantiles)")
row("overlap_pct", 203, r'''(for `SE = 0.0005`, `true_gain = 0.0025`, `delta_min = 0.0043`, both hold in `97.43%` of noise-floor draws and `93.90%` of BH rank-1 draws)''', "closed-form",
    "With SE 0.0005, true gain 0.0025 and delta_min 0.0043 (Score per entry), both booleans hold with probability 0.9743 (noise-floor criterion) and 0.9390 (BH rank-1 criterion).",
    "partly: placebo centre, noise floor value and BH threshold model not stated", "plan_check_4 (verdict-overlap)", "probability formula (normal)")
row("v1", 207, r'''| True | False | **Gain shown** |''', "rule",
    "Verdict table: gain_detected true and below_min false gives verdict Gain shown (fundable only if probability worth collecting reaches the funding bar).",
    "yes (207)", "none", "program test")
row("v2", 208, r'''| True | True | **Gain shown, below collection threshold** | Statistically real but economically too small to fund; do not fund''', "rule",
    "Verdict table: gain_detected true and below_min true gives Gain shown, below collection threshold, which is never funded.",
    "yes (208)", "none", "program test")
row("v3", 209, r'''| False | True | **No gain worth collecting** | Set aside''', "rule",
    "Verdict table: gain_detected false and below_min true gives No gain worth collecting (set aside).",
    "yes (209)", "none", "program test")
row("v4", 210, r'''| False | False | **Cannot tell** | Placed on the exploration list, ranked by `upper_90_bound`''', "rule",
    "Verdict table: both false gives Cannot tell, and such cells are ranked on the exploration list by upper_90_bound.",
    "partly: ranking direction (descending assumed) not stated", "none", "program test")
row("econ_lin", 213, r'''No-information economy-level series gained in `94%` of `2,000` cases under company-split validation with a linear model (centre `+0.0012`, floor `+0.0078` Score/entry)''', "simulation",
    "In simulated data (192 months, 100 training and 100 held-out companies), no-information economy-level series showed positive gain in 94% of 2,000 cases under company split with a linear model; placebo centre +0.0012, floor +0.0078 Score per entry.",
    "partly: setup on 212; model details and series process not stated", "plan_check_2b (named in the heading, line 212)", "replay of the named program")
row("econ_bin", 213, r'''in `100%` of cases with a 12-bin model (centre `+0.0054`, floor `+0.0123`; month-tag ceiling `0.0390`)''', "simulation",
    "Same simulation with a 12-bin model: gain positive in 100% of 2,000 cases, centre +0.0054, floor +0.0123, month-tag ceiling 0.0390 (Score per entry).",
    "partly: as above", "plan_check_2b (named in the heading, line 212)", "replay of the named program")
row("econ_tb", 213, r'''Under time-block validation the centre was `−0.0016`''', "simulation",
    "Same simulation under time-block validation: placebo centre -0.0016 Score per entry.",
    "partly: block design not stated", "plan_check_2b (named in the heading, line 212)", "replay of the named program")
row("econ_spread", 213, r'''Company resampling alone gave a spread of `0.00017`, about `16` times narrower than the `0.00266` spread across the `2,000` series''', "simulation",
    "Same simulation: company resampling spread 0.00017 versus spread 0.00266 across the 2,000 no-information series (Score per entry).",
    "partly: as above", "plan_check_2b (named in the heading, line 212)", "replay of the named program")
row("econ_ratio", 213, r'''about `16` times narrower than the `0.00266` spread''', "closed-form",
    "0.00266 / 0.00017 is about 16 (ratio of two spreads).",
    "yes (213)", "none", "arithmetic")
row("co_null", 214, r'''No-information company-level families scored `+0.0210` on average (matching their reassigned placebo centre `+0.0210`) and exceeded their floor in `6.0%` of `300` repetitions''', "simulation",
    "In simulated data, no-information company-level families had mean gain +0.0210 Score per entry (equal to their reassigned placebo centre) and exceeded their noise floor in 6.0% of 300 repetitions.",
    "partly: setup on 212; family process not stated", "plan_check_2b (named in the heading, line 212)", "replay of the named program")
row("co_effect", 214, r'''with a small true company-specific effect they exceeded it in all `300`''', "simulation",
    "With a small true company-specific effect, the families exceeded their noise floor in 300 of 300 repetitions.",
    "no: the effect size is not stated", "plan_check_2b (named in the heading, line 212)", "replay of the named program")
row("ex_bool", 216, r'''`gain_detected = False` (`0.0060 <= 0.0078`) and `below_min = False` (`0.0100 >= 0.0011 + 0.0043 = 0.0054`)''', "closed-form",
    "Made-up example: 0.0060 <= 0.0078 so gain_detected is false; 0.0011 + 0.0043 = 0.0054 and 0.0100 >= 0.0054 so below_min is false.",
    "partly: gain_detected also needs the BH test, which the example omits", "none", "arithmetic")
row("ex_verdict", 216, r'''Verdict: **Cannot tell**.''', "rule",
    "Made-up example: gain_detected false and below_min false give the verdict Cannot tell by the four-state table.",
    "yes (207-210, 216)", "none", "program test (apply the verdict function to the example)")
# 0.4 / 0.5
row("asis", 222, r'''the exact number as the source gives it. Never overwritten.''', "rule",
    "The value as published is stored exactly as the source gives it and no program overwrites it.",
    "yes (222)", "none", "program test (hash comparison of stored raw values before and after runs)")
row("unit9", 223, r'''**9-field unit record**: stored alongside every series: `(1)` kind of quantity (amount of money, ratio/share, rate per period, index, count), `(2)` currency, `(3)` scale (units, thousands, millions)''', "rule",
    "Every series carries a unit record of exactly 9 fields (kind, currency, scale, flow/level, period start, period end, price basis, seasonal adjustment, accounting standard) with the allowed values listed on the line.",
    "yes (223)", "none", "program test (schema check of the unit record)")
row("refgroup", 226, r'''always **training-side companies only** (Section 0.2)''', "rule",
    "The reference group for any rank or standard score holds training-side companies only, also when the score is computed for a test-side company.",
    "yes (226; 106)", "none", "program test (loader refuses test-side companies in reference groups)")
row("termsrec", 232, r'''what its terms allow regarding: saving raw data, retention duration, training predictive models, publishing results, sharing with an AI tool, required attribution notice, and rate/request limits — together with the exact terms URL, fetch hash, and date read''', "rule",
    "Every terms record holds these fields: saving raw data, retention duration, training models, publishing results, sharing with an AI tool, attribution notice, rate/request limits, terms URL, fetch hash, date read.",
    "yes (232)", "none", "program test (schema check of the source registry)")
row("keepclass", 233, r'''*keep* (raw files stay on disk and may be committed), *keep-private* (raw files stay on this computer only and are git-ignored / never committed), *no-keep* (nothing from the source may be saved to disk)''', "rule",
    "Keeping class takes exactly one of three values: keep (raw files may be committed), keep-private (git-ignored, never committed), no-keep (nothing saved to disk).",
    "yes (233)", "none", "program test (allowed values; no-keep writes no file; keep-private paths git-ignored)")
row("registry", 235, r'''machine-readable table holding each data/API source's terms record, keeping class, rate-limit/allowance rules, and `read-once` tag''', "rule",
    "Source registry.tsv holds, per source, its terms record, keeping class, rate-limit/allowance rules and read-once tag.",
    "partly: exact column names not stated", "none", "program test (schema check)")
# 1.1 sources
row("av_pages", 250, r'''**Alpha Vantage** (4-page Terms of Service (`ToS`), undated; docs & support pages)''', "measured",
    "The Alpha Vantage Terms of Service document read on 2026-12-07 has 4 pages and no date.",
    "no: the terms file is not in D", "none", "count from files or pages (the attached terms file)")
row("av_hist", 250, r'''Monthly open/high/low/close/volume (`OHLCV`, >25 yrs), monthly adjusted close + dividend''', "measured",
    "Alpha Vantage offers monthly OHLCV with more than 25 years of history, and monthly adjusted close with dividend.",
    "no: provider page not in D", "none", "count from files or pages (provider documentation)")
row("av_splits", 250, r'''`SPLITS` endpoint (1 request per symbol — verified from docs page on 2026-12-10, log entry 123)''', "measured",
    "The Alpha Vantage SPLITS endpoint costs 1 request per symbol (requests per symbol).",
    "no: provider page not in D", "log entry 123", "count from files or pages (provider documentation)")
row("av_delisted", 250, r'''active & delisted listing CSVs (delisted queryable after `2010-01-01`)''', "measured",
    "Alpha Vantage's delisted listing can be queried only for dates after 2010-01-01.",
    "no: provider page not in D", "none", "count from files or pages (provider documentation)")
row("av_daily", 250, r'''**daily prices in full length are for paid keys only**''', "measured",
    "Alpha Vantage gives full-length daily price history to paid keys only.",
    "no: provider page not in D", "none", "count from files or pages (provider documentation)")
row("av_25", 250, r'''Free key: `25` req/day''', "measured",
    "An Alpha Vantage free key allows 25 requests per day.",
    "no: provider page not in D", "none", "count from files or pages (provider documentation)")
row("ti_price", 251, r'''**Power plan (\$30/month or \$300/year):**''', "measured",
    "Tiingo's Power plan costs 30 US dollars per month or 300 US dollars per year (as its pricing page stated on the reading date).",
    "no: provider page not in D", "none", "count from files or pages (Tiingo pricing page)")
row("ti_count", 251, r'''`49,617` US & Chinese stocks, >30 yrs history''', "measured",
    "Tiingo covers 49,617 US and Chinese stocks with more than 30 years of history (count of stocks as the provider's page stated).",
    "no: source page not named", "none", "count from files or pages (Tiingo page)")
row("ti_power", 251, r'''**Power:** `110,707` symbols/mo, `10,000` req/hr, `100,000`/day, `40` GB/mo''', "measured",
    "Tiingo Power plan limits: 110,707 symbols per month, 10,000 requests per hour, 100,000 requests per day, 40 GB per month.",
    "no: provider page not in D", "none", "count from files or pages (Tiingo pricing page)")
row("ti_free", 251, r'''**Free:** `500` symbols/mo, `50` req/hr, `1,000`/day, `1` GB''', "measured",
    "Tiingo free plan limits: 500 symbols per month, 50 requests per hour, 1,000 requests per day, 1 GB (period of the GB limit not stated).",
    "no: provider page not in D; period of the 1 GB limit not stated", "none", "count from files or pages (Tiingo pricing page)")
# 1.2
row("av_active", 264, r'''`8,501` stocks and `6,080` exchange-traded funds (`ETFs`) across six US exchange names; earliest listing date `1962-01-02`''', "measured",
    "The Alpha Vantage active listing file (demo key, 2026-12-07) held 8,501 stock rows and 6,080 ETF rows across 6 distinct exchange names, earliest ipoDate 1962-01-02.",
    "no: the file is not saved (nothing was saved, line 260)", "none", "count from files or pages (re-fetch the listing file; counts may have changed since)")
row("av_delist", 265, r'''`7,599` stocks and `2,052` ETFs; `49` stocks (`0.6%`) delisted before 2010; earliest delisting date `1997-04-01`''', "measured",
    "The Alpha Vantage delisted listing file (2026-11-25) held 7,599 stock rows and 2,052 ETF rows; 49 stock rows had a delisting date before 2010; earliest delisting date 1997-04-01.",
    "no: file not in D", "git f1b663c (earlier project variant)", "count from files or pages (file in git f1b663c if kept there, or re-fetch)")
row("pct06", 265, r'''`49` stocks (`0.6%`) delisted before 2010''', "closed-form",
    "49 / 7,599 delisted stock rows = 0.6% (share of delisted stock rows).",
    "yes (265)", "none", "arithmetic")
row("fred_rate", 266, r'''key in header; `<= 2` req/s''', "measured",
    "The FRED v2 API limit is at most 2 requests per second (as its docs/terms page states).",
    "no: page not in D", "none", "count from files or pages (FRED docs)")
row("sec_rate", 267, r'''declared User-Agent required (`<= 10` req/s per 2026-11-30 check in git `f1b663c`)''', "measured",
    "SEC EDGAR data APIs allow at most 10 requests per second with a declared User-Agent.",
    "no: page not in D", "git f1b663c", "count from files or pages (SEC developer page)")
row("xbrl2009", 267, r'''standardized whole-entity eXtensible Business Reporting Language (`XBRL`) facts starting 2009''', "measured",
    "SEC standardized whole-entity XBRL facts start in 2009 (first year with tagged facts).",
    "no: page not in D", "none (docs page dated 2025-04-08 named in the same row)", "count from files or pages (SEC docs or companyfacts data)")
row("edgar_pdf", 268, r'''Student's attached EDGAR APIs PDF (`22` pages, all read)''', "measured",
    "The EDGAR APIs PDF the student attached has 22 pages.",
    "no: PDF path not named", "none", "count from files or pages (page count of the PDF)")
row("apis10", 270, r'''Plain-script reachable public APIs: DBnomics, World Bank, IMF (`api.imf.org`), OECD, BIS bulk files, Eurostat, ECB, BLS, US Treasury, Global Legal Entity Identifier Foundation (`GLEIF`)''', "measured",
    "Each of the 10 named public APIs answered one request from a plain script on 2026-12-07.",
    "no: endpoints not named", "none", "count from files or pages (one request each; result may differ now)")
row("disk", 271, r'''Local machine (2026-12-07): `27` GB free of `99` GB''', "measured",
    "On 2026-12-07 the computer had 27 GB free of 99 GB disk (unit GB; which file system not stated).",
    "partly: file system and GB vs GiB not stated", "none", "count from files or pages (df; a check today measures a later state)")
row("pyenv", 271, r'''project Python `3.14.10` had `pandas`, `numpy`, `scipy`, `statsmodels`, `scikit-learn`, `matplotlib`, `requests`, `httpx`; absent: `pyarrow`, `duckdb`, `openpyxl`, `xlrd`, `lxml`, `pyreadstat`''', "measured",
    "The project Python was version 3.14.10, had 8 named packages installed and lacked 6 named packages (state of 2026-12-07).",
    "yes (271)", "none", "count from files or pages (pip list of the venv; may have changed since)")
row("sec_rate2", 275, r'''SEC at most `10` requests/s with a declared User-Agent''', "measured",
    "SEC allows at most 10 requests per second with a declared User-Agent.",
    "no: page not in D", "git f1b663c", "count from files or pages (SEC developer page)", "sec_rate")
row("ex27", 275, r'''tagged EX-27 financial data schedules in SEC filings (~`1993`–`2001`)''', "measured",
    "Tagged EX-27 financial data schedules exist in SEC filings from about 1993 to 2001 (from AI memory, unverified).",
    "no: from memory", "none", "count from files or pages (SEC filing indexes, count EX-27 exhibits by year)")
row("pre1993", 275, r'''absence of free machine-readable company fundamentals pre-`1993`''', "measured",
    "No free machine-readable company fundamentals exist before 1993 (from AI memory, unverified).",
    "no: from memory", "none", "cannot be checked (a claim of absence over all sources; only named sources can be searched)")
# 1.4
row("m971", 279, r'''updated for the `971`-month window''', "closed-form",
    "The window 1946-01 to 2026-11 holds 971 calendar months.",
    "yes (279; window bounds on 47)", "none", "arithmetic (81 x 12 - 1)")
row("m323", 281, r'''monthly entries span ~`25+` years (~`323` of the window's `971` months if starting in `2000-01` through `2026-11`)''', "closed-form",
    "2000-01 to 2026-11 inclusive is 323 calendar months (about 26.9 years, consistent with 25+ years) of the 971-month window.",
    "yes (281)", "none", "arithmetic")
row("r16100", 281, r'''~`16,100` US stock rows (`8,501` active + `7,599` delisted) before deduplication''', "closed-form",
    "8,501 active + 7,599 delisted stock rows = 16,100 US stock rows before deduplication.",
    "yes (264, 265, 281)", "none", "arithmetic")
row("surv", 282, r'''only `49` of `7,599` delisted US stocks (`0.6%`) ended before 2010''', "closed-form",
    "49 / 7,599 delisted stock rows = 0.6%.",
    "yes (265, 282)", "none", "arithmetic", "pct06")
row("xbrl2009b", 283, r'''(tagged SEC facts, from 2009 onward)''', "measured",
    "Tagged SEC facts start in 2009.",
    "no: page not in D", "none", "count from files or pages", "xbrl2009")
row("a750", 284, r'''`25` req/day = `750` req/30 days''', "closed-form",
    "25 requests per day x 30 days = 750 requests per 30 days.",
    "yes (284)", "none", "arithmetic")
row("halving", 284, r'''fetching explicit split events adds a second request per symbol, halving 30-day company throughput''', "closed-form",
    "At 2 requests per symbol instead of 1, the number of companies fetched per 30 days (750 requests) halves, from 750 to 375 (1 symbol per company).",
    "partly: 1 symbol per company assumed (stated on 352, not here)", "none", "arithmetic")
# 2
row("nan_flags", 296, r'''missing values remain missing with flags (cell 43)''', "rule",
    "Missing values are never filled in canonical tables; each carries a missingness flag.",
    "yes (296; status columns on 70-73)", "none", "program test (canonical tables: no imputed values; every NaN has a reason code)")
row("validity", 296, r'''measures mapped by validity period covered ignoring publication date (cell 44, storing publication date as metadata only where provided)''', "rule",
    "Measures are attached to months by the period they cover; the publication date is never used for alignment and is kept as metadata only.",
    "yes (296)", "none", "program test")
row("span", 296, r'''prediction span `1` month to `5` years (cell 37)''', "rule",
    "Allowed holding horizons h run from 1 to 60 months.",
    "yes (296; 33)", "none", "program test (refuse h < 1 or h > 60)")
row("pyver", 300, r'''installed **only when a module needs it**, compatible with Python `3.14.X`''', "rule",
    "A further library is installed only when a module needs it, and only in a version compatible with Python 3.14.X.",
    "yes (300)", "none", "program test (check installed versions against Python 3.14)")
row("optB", 304, r'''Option B (`input_period_end <= buy_month t` for Tier 2, ignoring publication dates)''', "rule",
    "Tier 2: an input enters a buy-month-t row only if its validity period ends on or before month t; publication dates are ignored.",
    "yes (304; 64)", "none", "program test (loader refuses inputs with input_period_end > t)")
row("window", 304, r'''window extended to `2026-11` (all 2026 months except December)''', "rule",
    "The data window ends at 2026-11: every month of 2026 except December is inside, and no month from 2026-12 on.",
    "yes (304; 47)", "none", "program test (refuse months after 2026-11)")
row("zeroimp", 304, r'''zero canonical imputation with explicit missingness flags''', "rule",
    "Canonical tables hold no imputed values and flag every missing value.",
    "yes (304)", "none", "program test", "nan_flags")
row("retain", 304, r'''centralized `--segments` CLI with retain-by-default and non-default `--overwrite`''', "rule",
    "Running a segment keeps existing valid outputs unless --overwrite is passed; --overwrite is off by default.",
    "yes (304)", "none", "program test (rerun a segment, outputs unchanged without --overwrite)")
# 3.1
row("ipw", 317, r'''Draw randomly inside strata with recorded inclusion probabilities so frame-wide estimates use inverse-probability weights''', "rule",
    "Each sampled company's inclusion probability is recorded and frame-wide estimates weight it by 1 / inclusion probability.",
    "partly: the weight formula w_i = 1 / draw_probability_i stands on line 430", "none", "program test (weights sum to stratum population)")
row("stops", 318, r'''Only `"No gain worth collecting"` (or `"Gain shown, below collection threshold"`) stops collection''', "rule",
    "Collection of a cell stops only for verdicts No gain worth collecting or Gain shown, below collection threshold; Cannot tell goes to exploration.",
    "yes (318)", "none", "program test")
row("cheapest", 319, r'''among candidate sets equal to the best Score under the student's bound, the cheapest wins''', "rule",
    "Among candidate sets whose Score is equal to the best under the student's bound, the one with the lowest collection cost is chosen.",
    "partly: the bound is set on 355 and Section 7.5", "none", "program test")
row("bhall", 321, r'''full tracking of every tested cell in BH FDR''', "rule",
    "Every tested cell enters the BH FDR count of its gate.",
    "partly: line 196 option (2) counts secondary cells apart", "none", "program test (count of cells in the BH family equals cells tested)")
# 3.2
row("max20", 329, r'''With `20` no-information independent normal families, the maximum averages `1.87` SEs and passes a one-sided `5%` test in `64%` of cases ($1 - 0.95^{20} = 0.64$; `plan_check_1`)''', "closed-form",
    "For 20 independent standard normal estimates, the expected maximum is 1.87 (in SE) and the probability that at least one exceeds the one-sided 5% critical value is 1 - 0.95^20 = 0.64.",
    "yes (329)", "plan_check_1", "probability formula (expected maximum of 20 normals; 1 - 0.95^20)")
row("fundrule", 332, r'''simplified here to funding when `P(worth collecting)` exceeds the student's chosen funding-probability bar''', "rule",
    "A cell is funded when its probability worth collecting exceeds the student's funding-probability bar.",
    "partly: bars on 360", "none", "program test")
# 3.3
row("zero_price", 339, r'''After Stages 0–2 (zero price values analysed)''', "rule",
    "No price value is analysed before Gate 1 (Stages 0 to 2).",
    "yes (339)", "none", "program test (run records of Stages 0-2 show no price value read by an analysis program)")
row("timing", 340, r'''computing spread-dependent thresholds first (Section 3.4 timing rule) before computing verdicts''', "rule",
    "At Gate 2, thresholds that depend on measured spreads are computed and shown before any verdict is computed.",
    "yes (340, 346)", "none", "program test (order of steps in the run record)")
row("autostop", 342, r'''Work halts immediately inside any stage upon: (1) a host refusal or rate-limit/exhaustion wall, (2) a terms-of-use clause forbidding the step, (3) a failed accuracy filter or test, (4) a reached request/byte/disk budget''', "rule",
    "A stage stops at once on a host refusal or rate-limit wall, a forbidding terms clause, a failed accuracy filter or test, or a reached request, byte or disk budget.",
    "yes (342)", "none", "program test (planted refusal, failed check and exhausted budget each stop the run)")
row("timing2", 346, r'''is computed deterministically by that locked rule after Batch 1 and displayed **before** any verdict or allocation is computed at Gate 2''', "rule",
    "Spread-dependent thresholds (relative delta_min, adaptive tau prior scale, S_h) are computed after Batch 1 and shown before any verdict or allocation.",
    "yes (346)", "none", "program test", "timing")
# 3.4 table
row("vc_reason", 350, r'''`10` independent items at `90%` yield `34.9%` complete cases (`97.8%` each needed for `80%`, `plan_check_1`)''', "threshold-with-reason",
    "Reason for the very-complete cut: with 10 independent items each present 90% of the time, 0.9^10 = 34.9% of cases are complete; 80% complete cases need 0.8^(1/10) = 97.8% per item.",
    "yes (350); note the threshold names ~12 items", "plan_check_1", "arithmetic")
row("p454", 351, r'''at `n = 30`, `rho = 0`: single `5%` test detects **`0.454`** spreads''', "closed-form",
    "At 30 independent companies, a single 5% test (one-sided) with 80% normal power detects a gain of (1.645 + 0.842)/sqrt(30) = 0.454 spreads between companies.",
    "partly: one-sidedness stated on 329, not on this line; 80% power stated on 351", "plan_check_4", "probability formula")
row("p465", 351, r'''(`0.465` exact one-sample `t`; exact `t` power at `0.45` is `0.7769`, normal `0.7939`)''', "closed-form",
    "At n = 30: exact one-sample t detects 0.465 spreads at 80% power; at 0.45 spreads exact t power is 0.7769 and normal power 0.7939.",
    "partly: one-sidedness not stated on this line", "plan_check_4", "probability formula (noncentral t)")
row("p737", 351, r'''BH rank-1 (`144` tests) detects **`0.737`** spreads ($\sqrt{(3.197 + 0.842)^2 / 30} = \sqrt{16.31 / 30} = 0.7373$, `2.64x` single-test sample size)''', "closed-form",
    "At n = 30, BH rank 1 among 144 tests at 10% FDR (z = 3.197) with 80% power detects sqrt((3.197 + 0.842)^2/30) = 0.7373 spreads; this needs 2.64 times the single-test sample size.",
    "partly: 10% FDR from 196/357", "plan_check_4", "probability formula")
row("nsize", 351, r'''`0.30` spreads needs `69` normal (`71` exact `t`), `0.20` needs `155` normal (`156` exact `t`), `0.10` needs `619` normal (`620` exact `t`)''', "closed-form",
    "For 80% single-test power at 5%: 0.30 spreads needs 69 companies (normal) or 71 (exact t), 0.20 needs 155 or 156, 0.10 needs 619 or 620 (companies, rounded up).",
    "partly: one-sidedness not stated on this line", "plan_check_4", "probability formula")
row("neff_formula", 351, r'''$n_{\text{eff}} = n / (1 + (n-1)\rho) \le 20$''', "closed-form",
    "With cross-company correlation rho = 0.05, effective sample size n / (1 + (n - 1) rho) never exceeds 1/rho = 20 companies.",
    "yes (351)", "none", "arithmetic (limit as n grows)")
row("neff_vals", 351, r'''giving `n_eff = 12.2` at `n = 30` (`0.711` / `1.154` spreads), `18.4` at `n = 220` (`0.580` / `0.941`), and `20.0` at `n = 12,880` (`0.556` / `0.904`''', "closed-form",
    "At rho = 0.05: n_eff = 12.2, 18.4, 20.0 for n = 30, 220, 12,880; detectable gains (single 5% / BH rank 1 among 144) 0.711/1.154, 0.580/0.941, 0.556/0.904 spreads.",
    "partly: one-sidedness not stated on this line", "none", "probability formula")
row("n12880", 351, r'''`n = 12,880 = 0.80 * 16,100` presupposes a Gate-1 test share `p = 0.20`''', "closed-form",
    "0.80 x 16,100 stock rows = 12,880 training-side rows at test share 0.20.",
    "yes (351)", "none", "arithmetic")
row("months6x", 351, r'''in `2,000` replications of `96` months (`60` training / `60` held-out companies), total estimate spread across resampled months was `6.3x` and `6.1x` wider (`~6x`) than observed-month company SE alone''', "simulation",
    "In 2,000 simulated replications (96 months, 60 training and 60 held-out companies), the spread of the estimate across resampled months was 6.3 and 6.1 times the company-only SE.",
    "partly: data-generating process and the two settings behind 6.3x and 6.1x not stated", "log entry 105", "new simulation (no program named; log entry 105 may name one)")
row("reqformula", 352, r'''Formula: `requests = companies * symbols_per_company * requests_per_symbol`, divided by `requests_per_day`''', "rule",
    "Batch budget: requests = companies x symbols per company x requests per symbol; days = requests / requests per day.",
    "partly: rounding of days (up) not stated", "none", "program test")
row("mix730", 352, r'''Example base company mix (`730` companies): `220` very complete + `12` other strata x `30` (`360`) + `5` probes x `30` (`150`)''', "closed-form",
    "220 + 12 x 30 + 5 x 30 = 220 + 360 + 150 = 730 companies.",
    "yes (352)", "none", "arithmetic")
row("base_days", 352, r'''base `730` companies take `730 / 1,460 / 2,190` req (`30 / 59 / 88` days) at `1 / 2 / 3` req/symbol''', "closed-form",
    "730 companies at 1 symbol each take 730, 1,460, 2,190 requests at 1, 2, 3 requests per symbol, i.e. 30, 59, 88 days at 25 requests per day (rounded up).",
    "partly: 25 req/day and 1 symbol per company stated on 352; rounding up of days not stated", "plan_check_4", "arithmetic")
row("opt1", 352, r'''**Opt 1 (`+20` retry req)** = `750 / 1,480 / 2,210` req (`30 / 60 / 89` days; `30` days covers `730 / 365 / 243` companies)''', "closed-form",
    "With 20 retry requests added: 750, 1,480, 2,210 requests (30, 60, 89 days at 25/day); 30 days (750 requests minus 20 retries) cover 730, 365, 243 companies at 1, 2, 3 requests per symbol.",
    "partly: rounding (days up, companies down) not stated", "plan_check_4", "arithmetic")
row("opt2", 352, r'''**Opt 2 (`750` companies)** = `750 / 1,500 / 2,250` req (`30 / 60 / 90` days, plus second-source requests; `30` days covers `750 / 375 / 250` total companies)''', "closed-form",
    "With 750 companies: 750, 1,500, 2,250 requests (30, 60, 90 days at 25/day); 30 days cover 750, 375, 250 companies at 1, 2, 3 requests per symbol.",
    "yes (352)", "plan_check_4", "arithmetic")
row("n220", 352, r'''At `n = 220`, `rho = 0`: `0.168` spreads single-5% (`0.272` BH-1)''', "closed-form",
    "At 220 independent companies and 80% power: single 5% test detects 0.168 spreads; BH rank 1 among 144 tests detects 0.272 spreads.",
    "partly: power level, sidedness and number of tests come from 351", "plan_check_4", "probability formula")
row("expl_reason", 354, r'''five probes of `30` in a `750`-unit batch (`150 / 750 = 20%`)''', "threshold-with-reason",
    "Origin of the 20% exploration share: 5 probes x 30 companies = 150 of a 750-unit batch = 20%.",
    "yes (354)", "none", "arithmetic")
row("expl_rule", 354, r'''Drops to `10%` only after two consecutive gates without a changed decision, and never below `10%` while any stratum has `< 30` sampled companies''', "rule",
    "Exploration share steps from 20% to 10% only after two consecutive gates with no changed decision and never goes below 10% while any stratum has fewer than 30 sampled companies.",
    "yes (354)", "none", "program test")
row("z50", 355, r'''Inside `50%` paired-difference interval (`0.6745 * SE(d_i)`)''', "closed-form",
    "The half-width of a central 50% normal interval is 0.6745 standard errors (the 75th percentile of the standard normal).",
    "yes (355)", "none", "probability formula")
row("setbest", 355, r'''cheapest exact full-precision `set_best` first at `difference = 0`, `spread = 0`''', "rule",
    "The pre-selected best set is passed to rows_equal_to_best.py with difference 0 and spread 0.",
    "partly: tie-break order on 521", "none", "program test")
row("trigger2", 356, r'''Trigger `X1 <= k_max` (`k_max = 5` or `10`, student choice under `G1-22`) on first `200` copies -> expand to `N_total`''', "rule",
    "Two-step trigger: X1 <= k_max (5 or 10) on the first 200 copies expands to N_total copies.",
    "yes (356)", "none", "program test", "trigger")
row("scaling2", 356, r'''`(1)` `N_total >= 10 * m - 1` for all `m` gate tests''', "rule",
    "Copy-scaling option N_total >= 10 m - 1.",
    "yes (356)", "none", "program test", "scalingrule")
row("floorprec", 356, r'''with `200` copies the true share of null measures above the estimated 95th-percentile floor lay between `2.8%` and `9.0%` in `95%` of cases (`min p = 0.00498`), tightening to `4.2%`–`6.0%` with `2,200` copies''', "simulation",
    "Simulated: with 200 placebo copies, the true share of null measures above the estimated 95th-percentile floor was between 2.8% and 9.0% in 95% of cases; with 2,200 copies between 4.2% and 6.0%.",
    "partly: number of simulated cases not stated", "plan_check_2a, saved output lines 3 and 5", "replay of the named program (or probability formula: beta distribution of an order statistic)")
row("minp", 356, r'''(`min p = 0.00498`), tightening to `4.2%`–`6.0%` with `2,200` copies (`min p = 0.00045`)''', "closed-form",
    "Smallest attainable placebo p-value: 1/201 = 0.00498 with 200 copies and 1/2,201 = 0.00045 with 2,200 copies.",
    "yes (193, 356)", "none", "arithmetic")
row("maxexcess2", 356, r'''exact `max excess = +0.0000000` across all `2,201` attainable p-values''', "closed-form",
    "Max excess of P_H0(p <= alpha) over alpha is +0.0000000.",
    "partly", "plan_check_4", "count of cases", "maxexcess")
row("pvals2", 356, r'''all `2,201` attainable p-values at `N_total = 2,200` (and `1,438` at `1,439`)''', "closed-form",
    "2,201 attainable p-values at N_total = 2,200 and 1,438 at 1,439.",
    "partly", "plan_check_4", "count of cases", "pvals_count")
row("power2", 356, r'''at `true_p = 0.003`, BH-10, `k_max = 5` gives `0.9966` (`k_max = 10`: `0.9967`) vs. uniform `0.9967`''', "closed-form",
    "Power 0.9966 (k_max 5) and 0.9967 (k_max 10) against 0.9967.",
    "partly", "plan_check_4", "probability formula (binomial)", "power_k5")
row("copies2", 356, r'''testing `m = 144, 800, 1,440, 2,880` cells requires at least `1,439; 7,999; 14,399; 28,799` copies to reach rank 1 (`p <= 0.10 / m`)''', "closed-form",
    "Copies needed for BH rank 1: 10 m - 1.",
    "yes (356)", "plan_check_4", "arithmetic", "copies_rank1")
row("bh_spreads", 356, r'''raising BH-1 detectable gain from `0.737` spreads (`m = 144`) to `0.822, 0.849, 0.880` spreads (`m = 800, 1,440, 2,880`)''', "closed-form",
    "At n = 30 independent companies, 80% normal power and 10% BH FDR, the gain detectable at BH rank 1 is 0.737, 0.822, 0.849, 0.880 spreads for m = 144, 800, 1,440, 2,880 tests.",
    "yes (356)", "plan_check_4", "probability formula")
row("rank1fail2", 356, r'''**rank 1 cannot pass at all** at `m = 800, 1,440, 2,880` (`0.10 / 800 = 0.000125 < 1 / 2,201 = 0.000454`)''', "closed-form",
    "With 2,200 copies BH rank 1 cannot pass at m = 800, 1,440, 2,880.",
    "yes (356)", "plan_check_4", "arithmetic", "fixed2200")
row("rankfloor2", 356, r'''only rank `4, 7, 14` onward can pass''', "closed-form",
    "Smallest passable BH ranks 4, 7, 14.",
    "yes (356)", "plan_check_4", "arithmetic", "rankfloor")
row("floor2", 357, r'''Noise floor = `95th` percentile of placebo gains''', "rule",
    "Noise floor is the 95th percentile of placebo gains.",
    "yes (357)", "none", "program test", "floor")
row("one_in_20", 357, r'''`1`-in-`20` per-family false alarm measured empirically''', "threshold-with-reason",
    "Reason for the 95th-percentile floor: a no-information family exceeds it with probability 1 - 0.95 = 1/20 per family.",
    "yes (357)", "none", "arithmetic")
row("dmin0043", 358, r'''`(b)` `0.0043` Score/entry (`1%` higher density per entry)''', "closed-form",
    "A Score gain of 0.0043 (log10 density per entry) equals a 1% higher density: log10(1.01) = 0.0043.",
    "yes (358, 175)", "none", "arithmetic")
row("dmin249", 358, r'''A no-gain family is set aside with `80%` probability only when `delta_min >= 2.49 * SE` (`0.45, 0.19, 0.10` spreads at `n = 30, 170, 620`''', "closed-form",
    "A zero-gain family meets below_min with probability 80% when delta_min = 2.49 SE (1.645 + 0.842); 2.49/sqrt(n) = 0.45, 0.19, 0.10 spreads at n = 30, 170, 620 companies.",
    "yes (358, 201)", "plan_check_3 saved output lines 14-16; plan_check_2b saved output lines 5, 8, 11", "probability formula")
row("adapt_rule", 359, r'''adaptive `HalfNormal` with Gate-2 scale `5 * max(median(s_h), tau_hat_DL)`''', "rule",
    "Adaptive prior scale for tau = 5 x max(median of the sampled strata's SEs s_h, DerSimonian-Laird estimate of tau).",
    "yes (359)", "none", "program test")
row("mcse10k", 359, r'''trapezoid Grid-Bayes, `10,000` draws, MC SE `~0.003`''', "closed-form",
    "Monte Carlo SE of a coverage near 0.9 from 10,000 draws is sqrt(0.9 x 0.1 / 10,000) = 0.003.",
    "partly: the coverage level used is not stated", "plan_check_4", "probability formula")
row("hn005", 359, r'''fixed `HN(0.05)` gives `1.000, 0.991, 0.947, 0.892, 0.884, 0.855, 0.778`''', "simulation",
    "Simulated 90%-interval coverage of the fixed HalfNormal(0.05) prior at tau = 0.001, 0.005, 0.010, 0.030, 0.060, 0.100, 0.200: 1.000, 0.991, 0.947, 0.892, 0.884, 0.855, 0.778 (12 strata: 1 of n = 220, 11 of n = 30; 10,000 draws).",
    "partly: true mu, spread between companies inside strata and grid settings not stated", "plan_check_4", "replay of the named program")
row("hn001", 359, r'''`HN(0.01)` collapses to `0.313` at `0.200`''', "simulation",
    "Same simulation: HalfNormal(0.01) prior coverage is 0.313 at tau = 0.200.",
    "partly: as above", "plan_check_4", "replay of the named program")
row("hn020", 359, r'''`HN(0.20)` gives `1.000..0.900`''', "simulation",
    "Same simulation: HalfNormal(0.20) prior coverage ranges from 1.000 down to 0.900 across the tau grid.",
    "partly: as above", "plan_check_4", "replay of the named program")
row("hnadapt", 359, r'''`HN_adapt(5x)` gives `1.000, 0.992, 0.947, 0.898, 0.911, 0.913, 0.914`''', "simulation",
    "Same simulation: adaptive HalfNormal (5x) coverage 1.000, 0.992, 0.947, 0.898, 0.911, 0.913, 0.914 at the 7 tau values.",
    "partly: as above", "plan_check_4", "replay of the named program")
row("hc005", 359, r'''`HC(0.05)` gives `1.000, 0.991, 0.944, 0.888, 0.892, 0.891, 0.888`''', "simulation",
    "Same simulation: HalfCauchy(0.05) on [0, 1.0] coverage 1.000, 0.991, 0.944, 0.888, 0.892, 0.891, 0.888 at the 7 tau values.",
    "partly: as above", "plan_check_4", "replay of the named program")
row("mcse40k", 359, r'''**High-precision `40,000`-draw check (MC SE `0.0014`–`0.0016`):**''', "closed-form",
    "Monte Carlo SE of coverages between about 0.88 and 0.91 from 40,000 draws is sqrt(c(1 - c)/40,000) = 0.0014 to 0.0016.",
    "partly: coverage values on the same line", "plan_check_4", "probability formula")
row("hp40k", 359, r'''at `tau = 0.030`, `HN_adapt(5x) = 0.8951 ± 0.0015`, `HC(0.05) = 0.8826 ± 0.0016`; at `tau = 0.200`, `HN_adapt(5x) = 0.9125 ± 0.0014`, `HC(0.05) = 0.8848 ± 0.0016`''', "simulation",
    "40,000-draw simulation: coverage at tau 0.030 is 0.8951 (adaptive HN) and 0.8826 (HC); at tau 0.200 is 0.9125 and 0.8848; plus/minus values are Monte Carlo SEs.",
    "partly: as above", "plan_check_4", "replay of the named program")
row("fund075", 360, r'''`0.75` places the entire `50%` range above the bar''', "threshold-with-reason",
    "Reason for the funding bar 0.75: if P(worth) >= 0.75, the 25th percentile of the belief about the excess gain lies above delta_min, so the whole 50% range lies above it.",
    "partly: the bar is read here as placebo centre + delta_min; not stated", "none", "probability formula")
row("onebb", 361, r'''with `1` period, no across-period uncertainty range is reported at all''', "rule",
    "A (horizon, cutoff) cell with only 1 back-to-back period gets no across-period uncertainty range in any output.",
    "yes (361; 152)", "none", "program test")
row("kish", 362, r'''Effective weighted company count $n_{\text{eff}} = (\sum w_i)^2 / \sum w_i^2 \ge 30$''', "rule",
    "A frame-wide statement requires the Kish effective count (sum of weights)^2 / sum of squared weights to be at least 30 companies.",
    "yes (362)", "none", "program test")
row("stratmin", 362, r'''a stratum `"meets its minimum"` when it has `>= 30` sampled companies''', "rule",
    "A stratum meets its minimum when it has at least 30 sampled companies.",
    "yes (362)", "none", "program test")
row("notest", 362, r'''Below `30`: labelled `"not established for the frame"`''', "rule",
    "Below 30 (effective count or sampled companies; the text does not say which), the result is labelled not established for the frame.",
    "partly: which count the label refers to is not stated", "none", "program test")
row("bb2023", 379, r'''`2023-01`–`2026-11` contains only `1` back-to-back 3-year period and `0` 5-year periods''', "closed-form",
    "The 47 months 2023-01 to 2026-11 hold floor(47/36) = 1 non-overlapping 36-month holding period and floor(47/60) = 0 of 60 months.",
    "yes (379)", "none", "count of cases")

# ---- contradictions ----
X = [
 (266, r'''key in header; `<= 2` req/s''', 688, r'''FRED `<= 1` req/s''',
  "Request rate for FRED: line 266 states at most 2 requests per second (the provider's limit as read); line 688 sets pacing at at most 1 request per second. If 688 is the plan's own stricter pacing, they do not conflict; D does not say so."),
 (267, r'''(`<= 10` req/s per 2026-11-30 check in git `f1b663c`)''', 688, r'''SEC `<= 2` req/s''',
  "Request rate for SEC: line 267 states at most 10 requests per second; line 688 sets pacing at at most 2 requests per second. D does not say that 688 is a stricter pacing chosen below the limit."),
 (275, r'''SEC at most `10` requests/s with a declared User-Agent''', 688, r'''SEC `<= 2` req/s''',
  "As the row above: 10 requests per second on line 275 against 2 on line 688 for SEC hosts."),
 (350, r'''~`12` **anchor items**''', 350, r'''`10` independent items at `90%` yield `34.9%` complete cases''',
  "The threshold names about 12 anchor items; its derivation computes with 10 items (0.9^10). With 12 items, 0.9^12 = 28.2% and 0.8^(1/12) = 98.2% would follow."),
 (350, r'''present in `>= 90%` of fiscal years (`G1-07`)''', 766, r'''`very_complete` histogram cut (`>= 90%` anchor items proposed)''',
  "Rule for the very complete stratum: line 350 requires each anchor item to be present in at least 90% of fiscal years; line 766 says at least 90% of anchor items. These are different rules."),
 (321, r'''full tracking of every tested cell in BH FDR''', 196, r'''counting stratum and secondary-horizon tests apart as secondary''',
  "Which cells enter the BH FDR family: line 321 says every tested cell; line 196 (recommended option 2, also 356 and 542) counts only pre-registered primary tests and reports stratum and secondary-horizon tests apart."),
 (351, r'''$n_{\text{eff}} = n / (1 + (n-1)\rho) \le 20$''', 362, r'''$n_{\text{eff}} = (\sum w_i)^2 / \sum w_i^2 \ge 30$''',
  "The same symbol n_eff is defined by two different formulas: design effect of correlation rho (line 351, capped at 20 for rho = 0.05) and Kish effective count of weights (line 362, required >= 30). Under rho = 0.05 the line-351 n_eff can never reach the line-362 bound of 30, if both meant the same quantity."),
 (358, r'''`plan_check_2b` saved output lines 5, 8, 11''', 190, r'''in shares of only **`0.0588`, `0.0401`, and `0.0425`**''',
  "Possible difference in cited backing: line 358 cites plan_check_2b saved output lines 5, 8, 11 for the 80% set-aside claim; line 190 cites lines 5, 8, 11 for the faulty rule's shares 0.0588, 0.0401, 0.0425. Whether those output lines also hold the 78.4%-80.2% shares is not said; the saved output was not opened."),
 (354, r'''five probes of `30` in a `750`-unit batch (`150 / 750 = 20%`)''', 352, r'''`20` requests held back for failed-request retries''',
  "Size of the batch over which the 20% exploration share is taken: line 354 uses 750 units; under the recommended option 1 on line 352 the batch is 730 companies plus 20 retry requests, so the 150 probe companies are 150/730 = 20.5% of companies. Line 534 defines the share over a batch's symbols."),
]

class TabWriter:
    def __init__(self, f): self.f = f
    def writerow(self, fields):
        fields = [str(x) for x in fields]
        for x in fields: assert "\t" not in x and "\n" not in x and "\r" not in x, x
        self.f.write("\t".join(fields) + "\n")

# ---- validate and write ----
errors = []
def check_quote(ln, q, tag):
    if not (1 <= ln <= len(lines)): errors.append(f"{tag}: bad line {ln}"); return 10**9
    pos = lines[ln-1].find(q)
    if pos < 0: errors.append(f"{tag}: quote not on line {ln}: {q[:60]}")
    n = len(q.split())
    if not (3 <= n <= 45): errors.append(f"{tag}: {n} words")
    if "\t" in q or "\n" in q: errors.append(f"{tag}: tab/newline")
    return pos

for r in R:
    r["pos"] = check_quote(r["line"], r["quote"], r["key"])
    if not (169 <= r["line"] <= 382): errors.append(f"{r['key']}: outside part")
keys = [r["key"] for r in R]
if len(set(keys)) != len(keys): errors.append("duplicate keys")
for i, x in enumerate(X):
    check_quote(x[0], x[1], f"X{i}a"); check_quote(x[2], x[3], f"X{i}b")
if errors:
    print("\n".join(errors)); sys.exit(1)

R.sort(key=lambda r: (r["line"], r["pos"]))
idmap = {r["key"]: f"B-{i+1:03d}" for i, r in enumerate(R)}
for r in R:
    if r["rep"] and idmap[r["rep"]] >= idmap[r["key"]]:
        errors.append(f"{r['key']}: repeat points forward")
if errors:
    print("\n".join(errors)); sys.exit(1)

OUT_DIR.mkdir(parents=True, exist_ok=True)
with open(OUT_DIR / "claims lines 169 to 382.tsv", "w", encoding="utf-8", newline="") as f:
    w = TabWriter(f)
    w.writerow(["id","line","quote","class","what_is_claimed","inputs_stated","backing_named","how_to_check","repeats_id"])
    for r in R:
        w.writerow([idmap[r["key"]], r["line"], r["quote"], r["cls"], r["what"], r["inputs"], r["backing"], r["how"], idmap[r["rep"]] if r["rep"] else ""])
with open(OUT_DIR / "contradictions lines 169 to 382.tsv", "w", encoding="utf-8", newline="") as f:
    w = TabWriter(f)
    w.writerow(["id","line_1","quote_1","line_2","quote_2","what_differs"])
    for i, x in enumerate(X):
        w.writerow([f"B-X{i+1:02d}", x[0], x[1], x[2], x[3], x[4]])
print("rows", len(R), "contradictions", len(X))
