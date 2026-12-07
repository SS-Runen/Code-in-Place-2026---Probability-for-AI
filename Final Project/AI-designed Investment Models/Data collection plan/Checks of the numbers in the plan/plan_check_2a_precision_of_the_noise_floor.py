# All data in this script is SIMULATED (random numbers); nothing is read from or written to disk.
import math
import numpy as np
from scipy import stats

rng = np.random.default_rng(20261207)
LOG10E = 1.0 / math.log(10.0)

print("=== A. Precision of a noise floor taken as the 95th percentile of N placebo gains (simulated standard normal gains) ===")
for count in (200, 1000, 2200):
    shares = []
    for _ in range(10):
        draws = rng.standard_normal((2000, count))
        floors = np.quantile(draws, 0.95, axis=1)
        shares.append(1.0 - stats.norm.cdf(floors))
    shares = np.concatenate(shares)
    print("placebos", count, "| share of no-information measures above the estimated floor: mean %.4f, 2.5th percentile %.4f, 97.5th percentile %.4f" % (shares.mean(), np.quantile(shares, 0.025), np.quantile(shares, 0.975)), "| smallest possible p value 1/(N+1) = %.5f" % (1.0 / (count + 1)))
print("tests at a gate 144 (16 families x 9 strata), false discoveries 10%: smallest step 0.1/144 = %.5f; least number of simultaneous findings that can pass with 200 placebos: %d" % (0.1 / 144, math.ceil((1 / 201) * 144 / 0.1)))

print()
print("=== B. Verdict 'no gain': the rule of the second plan version against the corrected rule (simulated per-company gains, normal, spread between companies 1) ===")
def verdict_shares(companies, true_gain, repetitions=20000, placebos=200):
    data = rng.standard_normal((repetitions, companies)) + true_gain
    estimate = data.mean(axis=1)
    spread_of_estimate = data.std(axis=1, ddof=1) / math.sqrt(companies)
    half = stats.t.ppf(0.95, companies - 1) * spread_of_estimate
    lower, upper = estimate - half, estimate + half
    placebo_gains = rng.standard_normal((repetitions, placebos)) / math.sqrt(companies)
    floor = np.quantile(placebo_gains, 0.95, axis=1)
    centre = np.median(placebo_gains, axis=1)
    old_rule = (lower > -floor) & (upper < floor)
    smallest_worth = 2.4865 / math.sqrt(companies)
    new_rule = upper < centre + smallest_worth
    shown = estimate > floor
    return old_rule.mean(), new_rule.mean(), shown.mean(), smallest_worth
for companies in (30, 170, 620):
    for label, multiple in (("no gain at all", 0.0), ("gain = smallest gain worth collecting", 1.0), ("gain = twice that", 2.0)):
        smallest_worth = 2.4865 / math.sqrt(companies)
        old_share, new_share, shown_share, _ = verdict_shares(companies, multiple * smallest_worth)
        print("companies %4d | true state: %-38s | old rule says 'no gain' in %.4f | corrected rule says 'no gain' in %.4f | estimate above the noise floor in %.4f | smallest gain worth collecting set to %.4f spreads between companies" % (companies, label, old_share, new_share, shown_share, smallest_worth))

print()
print("=== C. Economy-level placebo series: validation by company against validation by blocks of time (simulated) ===")
months, companies_train, companies_held = 192, 100, 100
persistence = 0.95
def persistent_series(count, length, rho):
    out = np.empty((count, length))
    out[:, 0] = rng.standard_normal(count)
    shocks = rng.standard_normal((count, length)) * math.sqrt(1 - rho * rho)
    for step in range(1, length):
        out[:, step] = rho * out[:, step - 1] + shocks[:, step]
    return out
common = persistent_series(1, months, persistence)[0]
noise_sd = 2.0
train = common[None, :] + noise_sd * rng.standard_normal((companies_train, months))
held = common[None, :] + noise_sd * rng.standard_normal((companies_held, months))
def score_normal(values, prediction, variance):
    return (-0.5 * np.log10(2 * math.pi * variance) - ((values - prediction) ** 2) / (2 * variance) * LOG10E)
def gains_by_company(series, bins=None):
    """Gain per held-out company of a model with one month-level series over a model with a constant; fitted on training companies, same months."""
    base_mean, base_var = train.mean(), train.var()
    base = score_normal(held, base_mean, base_var).mean(axis=1)
    if bins is None:
        month_mean = train.mean(axis=0)
        slope = np.cov(series, month_mean, bias=True)[0, 1] / series.var()
        prediction = month_mean.mean() + slope * (series - series.mean())
    else:
        ranks = np.argsort(np.argsort(series))
        group = (ranks * bins) // months
        month_mean = train.mean(axis=0)
        prediction = np.array([month_mean[group == g].mean() for g in range(bins)])[group]
    variance = ((train - prediction[None, :]) ** 2).mean()
    with_series = score_normal(held, prediction[None, :], variance).mean(axis=1)
    return with_series - base
def gain_by_time_blocks(series):
    """Fitted on months 1 to 96 of all companies, scored on months 97 to 192 of all companies."""
    everything = np.vstack([train, held])
    first, second = everything[:, :96], everything[:, 96:]
    base = score_normal(second, first.mean(), first.var()).mean()
    month_mean = first.mean(axis=0)
    x1, x2 = series[:96], series[96:]
    slope = np.cov(x1, month_mean, bias=True)[0, 1] / x1.var()
    intercept = month_mean.mean() - slope * x1.mean()
    variance = ((first - (intercept + slope * x1)[None, :]) ** 2).mean()
    return score_normal(second, (intercept + slope * x2)[None, :], variance).mean() - base
placebo = persistent_series(2000, months, persistence)
linear = np.array([gains_by_company(row).mean() for row in placebo])
binned = np.array([gains_by_company(row, bins=12).mean() for row in placebo])
blocks = np.array([gain_by_time_blocks(row) for row in placebo])
def describe(name, gains):
    print("%-58s centre (median) %+.5f | noise floor (95th percentile) %+.5f | 5th percentile %+.5f | share above zero %.3f" % (name, np.median(gains), np.quantile(gains, 0.95), np.quantile(gains, 0.05), (gains > 0).mean()))
describe("2,000 placebo series, by company, straight-line model:", linear)
describe("2,000 placebo series, by company, 12-bin flexible model:", binned)
describe("2,000 placebo series, by blocks of time, straight-line:", blocks)
one = gains_by_company(placebo[0])
resampled = np.array([one[rng.integers(0, companies_held, companies_held)].mean() for _ in range(2000)])
print("one placebo series, by company: its gain %+.5f; spread of that estimate from resampling companies %.5f; spread of gains across the 2,000 placebo series %.5f" % (one.mean(), resampled.std(), linear.std()))
informative = common + 0.5 * rng.standard_normal(months)
print("a series that truly follows the common part (simulated): gain by company, straight-line %+.5f, 12 bins %+.5f; share of placebo series it beats: %.4f (straight-line), %.4f (12 bins)" % (gains_by_company(informative).mean(), gains_by_company(informative, bins=12).mean(), (linear < gains_by_company(informative).mean()).mean(), (binned < gains_by_company(informative, bins=12).mean()).mean()))
unrelated_trend = np.linspace(-1.7, 1.7, months)
print("a straight time trend as the measure (no meaning at all): gain by company %+.5f; share of placebo series it beats %.4f" % (gains_by_company(unrelated_trend).mean(), (linear < gains_by_company(unrelated_trend).mean()).mean()))

print()
print("=== D. Company-level family against placebo copies made by reassigning whole series between companies (simulated) ===")
def one_replication(own_effect, companies=120, length=96, copies=200):
    half = companies // 2
    shared = persistent_series(1, length, 0.9)[0]
    own = persistent_series(companies, length, 0.9)
    measure = shared[None, :] + own
    outcome = 0.8 * shared[None, :] + own_effect * own + 1.5 * rng.standard_normal((companies, length))
    y_train, y_held = outcome[:half], outcome[half:]
    base_mean, base_var = y_train.mean(), y_train.var()
    base = score_normal(y_held, base_mean, base_var).mean()
    def gain(assigned):
        x_train, x_held = assigned[:half], assigned[half:]
        slope = ((x_train - x_train.mean()) * (y_train - y_train.mean())).mean() / x_train.var()
        intercept = y_train.mean() - slope * x_train.mean()
        variance = ((y_train - intercept - slope * x_train) ** 2).mean()
        return score_normal(y_held, intercept + slope * x_held, variance).mean() - base
    real = gain(measure)
    placebo_gains = np.array([gain(measure[rng.permutation(companies)]) for _ in range(copies)])
    return real, np.quantile(placebo_gains, 0.95), np.median(placebo_gains)
for own_effect in (0.0, 0.1, 0.3):
    results = np.array([one_replication(own_effect) for _ in range(300)])
    print("effect of the company's own part %.1f | 300 replications | real family above its noise floor in %.3f | mean gain of the real family %+.5f | mean placebo centre %+.5f | mean noise floor %+.5f" % (own_effect, (results[:, 0] > results[:, 1]).mean(), results[:, 0].mean(), results[:, 2].mean(), results[:, 1].mean()))
