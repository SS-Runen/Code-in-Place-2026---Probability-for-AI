"""Checks of formulas that the data collection plan cites: sample sizes (item 1), the range that holds 50% (2), the largest of several estimates (3), complete cases (4), allocation over strata (5), pooling across strata (6), the range for a stratum that is not sampled (7), the effective number of companies (8), the funding rule (9). All data is SIMULATED or MADE UP; nothing is read from or written to disk.

Written by the AI (Claude Fable 5.2). It ran in the session on 2026-12-07 at 19:09:56 +0800 as an inline program. It was saved to this file on 2026-12-07 with three changes: in items 5 and 8 the stratum sizes, which in the session were counts taken from Tiingo's public ticker list, are replaced by made-up sizes; and item 10, which only restated counts from that list, is left out. Reason: Tiingo's terms of use, as the AI read them on 2026-12-07, do not let a user of its free plan keep its data or numbers derived from it. Items 5 and 8 draw no random numbers, so the lines that the other items print are the same as in the session.
"""
import math
import numpy as np
from scipy import stats
from statsmodels.stats.power import TTestPower
rng = np.random.default_rng(20261207)

print("1. sample size for a one-sided test at level 0.05 with power 0.80")
z_a, z_b = stats.norm.ppf(0.95), stats.norm.ppf(0.80)
k = (z_a + z_b) ** 2
print(f"   z values {z_a:.4f} and {z_b:.4f}; (sum) squared = {k:.4f}")
for d in (0.5, 0.454, 0.3, 0.2, 0.1):
    n_normal = k / d ** 2
    n_t = TTestPower().solve_power(effect_size=d, alpha=0.05, power=0.80, alternative="larger")
    print(f"   gain of {d} spreads of the per-company difference: n = {n_normal:.1f} companies by the normal formula, {n_t:.1f} by the t test")
d30 = math.sqrt(k / 30)
print(f"   with 30 companies the normal formula detects {d30:.3f} spreads; exact power of the t test there = {TTestPower().power(effect_size=d30, nobs=30, alpha=0.05, alternative='larger'):.3f}")
samples = rng.normal(d30, 1.0, size=(40000, 30))
t_values = samples.mean(axis=1) / (samples.std(axis=1, ddof=1) / math.sqrt(30))
print(f"   simulated power, 40,000 simulated samples of 30: {(t_values > stats.t.ppf(0.95, 29)).mean():.3f}")

print("2. half-width of the range that holds 50% of a normal distribution, in spreads:", round(stats.norm.ppf(0.75), 4), "; one-sided probability at its edge: 0.75")

print("3. largest of K estimates when every true gain is zero (in spreads), 200,000 simulated draws each")
for K in (5, 10, 20, 50, 100):
    largest = rng.standard_normal((200000, K)).max(axis=1)
    print(f"   K = {K:3d}: mean of the largest = {largest.mean():.3f}; share of draws whose largest exceeds 1.645 = {(largest > 1.645).mean():.3f}")

print("4. complete cases: share of entries that hold all of p measures when each is present with share c, missing values independent")
for c, p in ((0.90, 5), (0.90, 10), (0.95, 10), (0.98, 10), (0.90, 20)):
    print(f"   c = {c}, p = {p}: {c ** p:.3f}")
print(f"   c needed for a joint share of 0.80 with p = 10: {0.8 ** (1 / 10):.4f}; with p = 5: {0.8 ** (1 / 5):.4f}")

print("5. allocation of 200 companies over three strata (the stratum sizes 3,000, 5,000 and 1,000 companies are MADE UP; the spreads 1.0, 1.5, 1.2 are ASSUMED for illustration)")
N = np.array([3000.0, 5000.0, 1000.0]); S = np.array([1.0, 1.5, 1.2]); total = 200
weights = N / N.sum()
def variance(n):
    return float(((weights ** 2) * (S ** 2) / n).sum())
proportional = total * weights
neyman = total * N * S / (N * S).sum()
best = None
for a in range(1, total - 1):
    for b in range(1, total - a):
        c = total - a - b
        v = variance(np.array([a, b, c], dtype=float))
        if best is None or v < best[0]:
            best = (v, (a, b, c))
print("   proportional allocation", np.round(proportional, 1), "variance", round(variance(proportional), 6))
print("   allocation by size times spread", np.round(neyman, 1), "variance", round(variance(neyman), 6))
print("   best whole-number allocation found by trying all:", best[1], "variance", round(best[0], 6))

print("6. pooling: true gains ~ Normal(0.02, 0.03), estimates = true + Normal(0, 0.05); 400,000 simulated pairs")
m, tau, s = 0.02, 0.03, 0.05
true = rng.normal(m, tau, 400000); estimate = true + rng.normal(0, s, 400000)
shrink = tau ** 2 / (tau ** 2 + s ** 2)
pooled = m + shrink * (estimate - m)
print(f"   weight on the estimate by the formula = {shrink:.4f}; slope of true on estimate in the simulation = {np.polyfit(estimate, true, 1)[0]:.4f}")
print(f"   mean squared error: raw estimate {np.mean((estimate - true) ** 2):.6f}, pooled {np.mean((pooled - true) ** 2):.6f}")
top = estimate > np.quantile(estimate, 0.95)
print(f"   among the top 5% of estimates: mean estimate {estimate[top].mean():.4f}, mean true gain {true[top].mean():.4f}, mean pooled value {pooled[top].mean():.4f}")

print("7. range for a stratum not yet sampled: 8 sampled strata, between-strata spread 0.03, each estimated with spread 0.02; 100,000 simulated repetitions")
reps, H = 100000, 8
stratum_true = rng.normal(0.02, 0.03, (reps, H)); stratum_estimate = stratum_true + rng.normal(0, 0.02, (reps, H))
mean_estimate = stratum_estimate.mean(axis=1); spread_of_mean = math.sqrt((0.03 ** 2 + 0.02 ** 2) / H)
new_stratum = rng.normal(0.02, 0.03, reps)
half_ci = 1.645 * spread_of_mean; half_pi = 1.645 * math.sqrt(0.03 ** 2 + spread_of_mean ** 2)
print(f"   90% range of the mean covers the new stratum in {(np.abs(new_stratum - mean_estimate) <= half_ci).mean():.3f} of repetitions; the wider range with the between-strata spread covers it in {(np.abs(new_stratum - mean_estimate) <= half_pi).mean():.3f}")

print("8. effective number of companies under unequal weights, (sum w)^2 / sum w^2")
w = np.concatenate([np.full(140, 3000 / 140), np.full(30, 5000 / 30), np.full(30, 1000 / 30)])
print(f"   200 companies sampled as 140, 30, 30 from strata of 3,000, 5,000, 1,000 companies (sizes MADE UP): effective number = {w.sum() ** 2 / (w ** 2).sum():.1f}")
w2 = np.concatenate([np.full(70, 3000 / 70), np.full(100, 5000 / 100), np.full(30, 1000 / 30)])
print(f"   sampled as 70, 100, 30: effective number = {w2.sum() ** 2 / (w2 ** 2).sum():.1f}")

print("9. fund a cell when the probability that it is valuable exceeds cost divided by value: simulated check with cost 1, value 4")
for p in (0.15, 0.25, 0.35):
    valuable = rng.random(400000) < p
    print(f"   probability {p}: mean net result of funding = {(np.where(valuable, 4.0, 0.0) - 1.0).mean():+.3f} (threshold cost/value = 0.25)")
