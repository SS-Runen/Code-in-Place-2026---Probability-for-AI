"""A mended copy of the project's check program `plan_check_2a_precision_of_the_noise_floor.py`, written as functions that receive everything they use. All data in this program is SIMULATED (random numbers); nothing is read from disk and nothing is written to disk.

Written on 2026-12-11 by a helper agent of the AI (helper `program-writer`, model Claude Fable 5.2) at the order of the main conversation. The project's file `Final Project/AI-designed Investment Models/Data collection plan/Checks of the numbers in the plan/plan_check_2a_precision_of_the_noise_floor.py` (called ORIGINAL below; a flat script of 2026-12-07, 126 lines) is unchanged; this program stands beside the AI's reports, outside the project folder.

The one fault of ORIGINAL and its correction. ORIGINAL stops at its line 18 with `ValueError: unsupported format character ':'`, because the text `10%:` stands inside a string that is formatted with the `%` operator. The correction is one character: `10%%:`. Here the line is built by `false_discovery_line`, which writes the percent sign as `%%`. No formula was changed and no draw was added, removed or reordered: with one generator `np.random.default_rng(20261207)` this program draws the same random numbers in the same order as ORIGINAL with that one character corrected.

The default output equals, byte for byte, the saved output of the corrected ORIGINAL, `replays/plan_check_2a with the one-character correction applied in a stream, output of 2026-12-11.txt` in the folder of the AI's reports (29 lines, 5,208 bytes). That was checked with `cmp` on 2026-12-11, and the test file repeats the check when the environment variable PLAN_CHECK_2A_REFERENCE names that file.

What differs from ORIGINAL in form, not in numbers:
- No module-level generator and no module-level arrays. A function that draws random numbers takes the generator as its first argument, uses nothing else from outside itself, and says in its docstring that it advances the generator it is given. All other functions are pure. Only `main` prints.
- The sizes that ORIGINAL hard-codes are parameters whose defaults are ORIGINAL's values. Where ORIGINAL writes the literal 96 for half of its 192 months, this program uses months // 2.
- Part C (`part_c_results`) returns a dict of unformatted numbers so that other programs can run it for other simulated worlds. The dict holds one number that ORIGINAL does not print and that `main` does not print either: the gain by company (straight-line model) of the common part itself, in ORIGINAL's terms `gains_by_company(common).mean()`. It uses no random number and is computed after everything else of part C. The names of the dict's entries are in `PART_C_RESULT_NAMES`.
- Every function that allocates an array refuses (ValueError) a size above MAX_ELEMENTS_OF_ONE_ARRAY elements.

The four parts (all SIMULATED):
A  Precision of a noise floor taken as the 95th percentile of N placebo gains, and one line on the steps of a false-discovery control.
B  Two rules for the verdict 'no gain'.
C  Economy-level placebo series under validation by company and by blocks of time, in ONE simulated world per call: one common series and one pair of company panels.
D  A company-level family against placebo copies made by reassigning whole series between companies.

Gains in parts C and D are differences of the mean log10 normal density per entry (score per entry, model with the series minus model with a constant).

Memory bound at the default sizes. The largest array is `data` in `verdict_shares` (part B) at 620 companies: 20,000 repetitions x 620 companies of 8-byte floats = 12,400,000 elements = 99,200,000 bytes = 99.2 megabytes (94.6 MiB). A few temporaries of the same size exist beside it for a moment (the draw before the gain is added, and the deviations inside the standard deviation). The peak resident memory of the whole default run, measured once on 2026-12-11 with `/usr/bin/time -v`, was about 350 megabytes (maximum resident set size 349,936 kilobytes in that one run; interpreter, numpy and scipy included). Part A's largest array is 2,000 x 2,200 floats (35.2 megabytes); part C's is 2,000 x 192 floats (3.1 megabytes); part D's is 120 x 96 floats.

Usage (Python 3.14 with numpy and scipy; about 21 seconds at the default sizes):
  python -I -B plan_check_2a_mended.py [--seed 20261207]
Tests:
  python -I -B test_plan_check_2a_mended.py
  PLAN_CHECK_2A_REFERENCE="<path of the saved output named above>" python -I -B test_plan_check_2a_mended.py
"""
import argparse
import math
import sys

import numpy as np
from scipy import stats

LOG10E = 1.0 / math.log(10.0)
DEFAULT_SEED = 20261207
MAX_ELEMENTS_OF_ONE_ARRAY = 20_000_000  # 160 megabytes of 8-byte floats; the largest array at the default sizes has 12,400,000 elements.

TRUE_STATES_OF_PART_B = (("no gain at all", 0.0), ("gain = smallest gain worth collecting", 1.0), ("gain = twice that", 2.0))

HEADING_A = "=== A. Precision of a noise floor taken as the 95th percentile of N placebo gains (simulated standard normal gains) ==="
HEADING_B = "=== B. Verdict 'no gain': the rule of the second plan version against the corrected rule (simulated per-company gains, normal, spread between companies 1) ==="
HEADING_C = "=== C. Economy-level placebo series: validation by company against validation by blocks of time (simulated) ==="
HEADING_D = "=== D. Company-level family against placebo copies made by reassigning whole series between companies (simulated) ==="

# The entries of the dict that part_c_results returns, in the order in which ORIGINAL prints them; the last one is not printed by ORIGINAL or by main.
PART_C_RESULT_NAMES = (
    "placebo_gains_by_company_straight_line_model_centre_median",
    "placebo_gains_by_company_straight_line_model_noise_floor_95th_percentile",
    "placebo_gains_by_company_straight_line_model_5th_percentile",
    "placebo_gains_by_company_straight_line_model_share_above_zero",
    "placebo_gains_by_company_binned_model_centre_median",
    "placebo_gains_by_company_binned_model_noise_floor_95th_percentile",
    "placebo_gains_by_company_binned_model_5th_percentile",
    "placebo_gains_by_company_binned_model_share_above_zero",
    "placebo_gains_by_time_blocks_straight_line_model_centre_median",
    "placebo_gains_by_time_blocks_straight_line_model_noise_floor_95th_percentile",
    "placebo_gains_by_time_blocks_straight_line_model_5th_percentile",
    "placebo_gains_by_time_blocks_straight_line_model_share_above_zero",
    "first_placebo_series_gain_by_company_straight_line_model",
    "first_placebo_series_spread_of_its_gain_from_resampling_companies",
    "placebo_gains_by_company_straight_line_model_spread_across_placebo_series",
    "informative_series_gain_by_company_straight_line_model",
    "informative_series_gain_by_company_binned_model",
    "informative_series_share_of_placebo_series_it_beats_straight_line_model",
    "informative_series_share_of_placebo_series_it_beats_binned_model",
    "time_trend_gain_by_company_straight_line_model",
    "time_trend_share_of_placebo_series_it_beats_straight_line_model",
    "common_part_itself_gain_by_company_straight_line_model",
)


def require_bounded(rows, columns):
    """Raises ValueError when an array of rows x columns elements would exceed MAX_ELEMENTS_OF_ONE_ARRAY or a size is below 1. Pure function."""
    if rows < 1 or columns < 1 or rows * columns > MAX_ELEMENTS_OF_ONE_ARRAY:
        raise ValueError("an array of %d x %d elements lies outside the bounds 1 to %d elements" % (rows, columns, MAX_ELEMENTS_OF_ONE_ARRAY))


# ---------------------------------------------------------------- part A


def shares_above_estimated_floor(rng, count, batches=10, rows=2000):
    """SIMULATED. For batches x rows estimated noise floors (each the 95th percentile of `count` standard normal placebo gains): the true share of no-information measures above that floor, as one array of batches x rows shares. Advances the generator it is given (batches draws of rows x count standard normals)."""
    require_bounded(rows, count)
    require_bounded(batches, rows)
    shares = []
    for _ in range(batches):
        draws = rng.standard_normal((rows, count))
        floors = np.quantile(draws, 0.95, axis=1)
        shares.append(1.0 - stats.norm.cdf(floors))
    return np.concatenate(shares)


def part_a_line(count, shares):
    """ORIGINAL's line of part A for one count of placebo copies. Pure function."""
    return " ".join(["placebos", str(count), "| share of no-information measures above the estimated floor: mean %.4f, 2.5th percentile %.4f, 97.5th percentile %.4f" % (shares.mean(), np.quantile(shares, 0.025), np.quantile(shares, 0.975)), "| smallest possible p value 1/(N+1) = %.5f" % (1.0 / (count + 1))])


def false_discovery_numbers(tests=144, rate=0.1, placebos=200):
    """The smallest step rate/tests of a false-discovery control over `tests` tests, and the least number of simultaneous findings that can pass when the smallest possible p value is 1/(placebos + 1). The expressions are ORIGINAL's. Pure function; uses no random number."""
    return rate / tests, math.ceil((1 / (placebos + 1)) * tests / rate)


def false_discovery_line(families=16, strata=9, rate=0.1, placebos=200):
    """ORIGINAL's line 18, the line at which ORIGINAL stops: here the percent sign after the rate is written as %% inside the formatted string. Pure function."""
    tests = families * strata
    smallest_step, least_findings = false_discovery_numbers(tests, rate, placebos)
    return "tests at a gate %d (%d families x %d strata), false discoveries %g%%: smallest step %g/%d = %.5f; least number of simultaneous findings that can pass with %d placebos: %d" % (tests, families, strata, rate * 100, rate, tests, smallest_step, placebos, least_findings)


# ---------------------------------------------------------------- part B


def smallest_gain_worth_collecting(companies, worth_factor=2.4865):
    """worth_factor / sqrt(companies), in spreads between companies. Pure function."""
    return worth_factor / math.sqrt(companies)


def verdict_shares(rng, companies, true_gain, repetitions=20000, placebos=200, worth_factor=2.4865):
    """SIMULATED. Over `repetitions` simulated studies with `companies` per-company gains (normal, spread 1, mean true_gain): the share in which the old rule says 'no gain', the share in which the corrected rule says 'no gain', the share in which the estimate lies above the noise floor, and the smallest gain worth collecting. Advances the generator it is given (repetitions x companies standard normals, then repetitions x placebos standard normals)."""
    require_bounded(repetitions, companies)
    require_bounded(repetitions, placebos)
    data = rng.standard_normal((repetitions, companies)) + true_gain
    estimate = data.mean(axis=1)
    spread_of_estimate = data.std(axis=1, ddof=1) / math.sqrt(companies)
    half = stats.t.ppf(0.95, companies - 1) * spread_of_estimate
    lower, upper = estimate - half, estimate + half
    placebo_gains = rng.standard_normal((repetitions, placebos)) / math.sqrt(companies)
    floor = np.quantile(placebo_gains, 0.95, axis=1)
    centre = np.median(placebo_gains, axis=1)
    old_rule = (lower > -floor) & (upper < floor)
    smallest_worth = worth_factor / math.sqrt(companies)
    new_rule = upper < centre + smallest_worth
    shown = estimate > floor
    return old_rule.mean(), new_rule.mean(), shown.mean(), smallest_worth


def part_b_line(companies, label, old_share, new_share, shown_share, smallest_worth):
    """ORIGINAL's line of part B for one count of companies and one true state. Pure function."""
    return "companies %4d | true state: %-38s | old rule says 'no gain' in %.4f | corrected rule says 'no gain' in %.4f | estimate above the noise floor in %.4f | smallest gain worth collecting set to %.4f spreads between companies" % (companies, label, old_share, new_share, shown_share, smallest_worth)


def part_b_lines(rng, company_counts=(30, 170, 620), repetitions=20000, placebos=200, worth_factor=2.4865):
    """SIMULATED. The lines of part B, one per count of companies and true state, in ORIGINAL's order. Advances the generator it is given (one call of verdict_shares per line)."""
    lines = []
    for companies in company_counts:
        for label, multiple in TRUE_STATES_OF_PART_B:
            smallest_worth = worth_factor / math.sqrt(companies)
            old_share, new_share, shown_share, _ = verdict_shares(rng, companies, multiple * smallest_worth, repetitions, placebos, worth_factor)
            lines.append(part_b_line(companies, label, old_share, new_share, shown_share, smallest_worth))
    return lines


# ---------------------------------------------------------------- shared by parts C and D


def persistent_series(rng, count, length, rho):
    """SIMULATED. `count` AR(1) series of the given length with persistence rho and unit variance, as an array (count, length). Advances the generator it is given (count standard normals, then count x length standard normals; as in ORIGINAL, the first column of the second draw is drawn and not used)."""
    require_bounded(count, length)
    out = np.empty((count, length))
    out[:, 0] = rng.standard_normal(count)
    shocks = rng.standard_normal((count, length)) * math.sqrt(1 - rho * rho)
    for step in range(1, length):
        out[:, step] = rho * out[:, step - 1] + shocks[:, step]
    return out


def score_normal(values, prediction, variance):
    """log10 of the normal density of values around prediction with the given variance. Pure function."""
    return (-0.5 * np.log10(2 * math.pi * variance) - ((values - prediction) ** 2) / (2 * variance) * LOG10E)


# ---------------------------------------------------------------- part C


def gains_by_company(train, held, series, bins=None):
    """Gain per held-out company of a model with one month-level series over a model with a constant; fitted on the training companies (array companies x months), scored on the held-out companies in the same months. bins=None: straight-line model; bins=B: the months are sorted by the series into B groups of equal size and each group gets its mean. Pure function."""
    months = series.shape[0]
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


def gain_by_time_blocks(train, held, series, first_block):
    """Gain of the straight-line model when it is fitted on the first `first_block` months of all companies and scored on the remaining months of all companies (ORIGINAL: months 1 to 96 and 97 to 192). Pure function."""
    everything = np.vstack([train, held])
    first, second = everything[:, :first_block], everything[:, first_block:]
    base = score_normal(second, first.mean(), first.var()).mean()
    month_mean = first.mean(axis=0)
    x1, x2 = series[:first_block], series[first_block:]
    slope = np.cov(x1, month_mean, bias=True)[0, 1] / x1.var()
    intercept = month_mean.mean() - slope * x1.mean()
    variance = ((first - (intercept + slope * x1)[None, :]) ** 2).mean()
    return score_normal(second, (intercept + slope * x2)[None, :], variance).mean() - base


def description_of_gains(gains):
    """Centre (median), noise floor (95th percentile), 5th percentile and share above zero of an array of gains, as four floats. Pure function."""
    return float(np.median(gains)), float(np.quantile(gains, 0.95)), float(np.quantile(gains, 0.05)), float((gains > 0).mean())


def part_c_results(rng, months=192, companies_train=100, companies_held=100, persistence=0.95, noise_sd=2.0, placebo_series=2000, resamples=2000, bins=12, informative_noise_sd=0.5, trend_start=-1.7, trend_end=1.7):
    """SIMULATED. One simulated world of part C and its unformatted numbers, as a dict with the entries PART_C_RESULT_NAMES (floats).

    The world: one common month-level series (AR(1), persistence `persistence`, unit variance, `months` months); every company's value in a month = the common part + noise_sd x standard normal noise; companies_train training companies and companies_held held-out companies in the same months. `placebo_series` month-level series with the same persistence and no tie to the data are each scored three ways: by company with the straight-line model, by company with the `bins`-bin model, and by blocks of time (fitted on the first months // 2 months of all companies, scored on the rest) with the straight-line model.

    Advances the generator it is given, in ORIGINAL's order: the common series; the training panel; the held-out panel; the placebo series; `resamples` resamplings of the held-out companies (for the first placebo series); the noise of the series that truly follows the common part. The last entry, the gain of the common part itself, uses no random number and is computed after everything else.
    """
    require_bounded(companies_train + companies_held, months)
    require_bounded(placebo_series, months)
    require_bounded(resamples, companies_held)
    common = persistent_series(rng, 1, months, persistence)[0]
    train = common[None, :] + noise_sd * rng.standard_normal((companies_train, months))
    held = common[None, :] + noise_sd * rng.standard_normal((companies_held, months))
    placebo = persistent_series(rng, placebo_series, months, persistence)
    linear = np.array([gains_by_company(train, held, row).mean() for row in placebo])
    binned = np.array([gains_by_company(train, held, row, bins=bins).mean() for row in placebo])
    blocks = np.array([gain_by_time_blocks(train, held, row, months // 2) for row in placebo])
    one = gains_by_company(train, held, placebo[0])
    resampled = np.array([one[rng.integers(0, companies_held, companies_held)].mean() for _ in range(resamples)])
    informative = common + informative_noise_sd * rng.standard_normal(months)
    informative_linear = gains_by_company(train, held, informative).mean()
    informative_binned = gains_by_company(train, held, informative, bins=bins).mean()
    unrelated_trend = np.linspace(trend_start, trend_end, months)
    trend_linear = gains_by_company(train, held, unrelated_trend).mean()
    common_linear = gains_by_company(train, held, common).mean()
    values = description_of_gains(linear) + description_of_gains(binned) + description_of_gains(blocks) + (
        float(one.mean()),
        float(resampled.std()),
        float(linear.std()),
        float(informative_linear),
        float(informative_binned),
        float((linear < informative_linear).mean()),
        float((binned < informative_binned).mean()),
        float(trend_linear),
        float((linear < trend_linear).mean()),
        float(common_linear),
    )
    return dict(zip(PART_C_RESULT_NAMES, values, strict=True))


def part_c_lines(results, placebo_series=2000, bins=12):
    """ORIGINAL's six lines of part C from the dict of part_c_results. placebo_series and bins are the sizes that the dict was computed with; they appear in the text only. The gain of the common part itself is not in these lines. Pure function."""
    count = format(placebo_series, ",")
    lines = []
    for name, prefix in (
        ("%s placebo series, by company, straight-line model:" % count, "placebo_gains_by_company_straight_line_model"),
        ("%s placebo series, by company, %d-bin flexible model:" % (count, bins), "placebo_gains_by_company_binned_model"),
        ("%s placebo series, by blocks of time, straight-line:" % count, "placebo_gains_by_time_blocks_straight_line_model"),
    ):
        lines.append("%-58s centre (median) %+.5f | noise floor (95th percentile) %+.5f | 5th percentile %+.5f | share above zero %.3f" % (name, results[prefix + "_centre_median"], results[prefix + "_noise_floor_95th_percentile"], results[prefix + "_5th_percentile"], results[prefix + "_share_above_zero"]))
    lines.append("one placebo series, by company: its gain %+.5f; spread of that estimate from resampling companies %.5f; spread of gains across the %s placebo series %.5f" % (results["first_placebo_series_gain_by_company_straight_line_model"], results["first_placebo_series_spread_of_its_gain_from_resampling_companies"], count, results["placebo_gains_by_company_straight_line_model_spread_across_placebo_series"]))
    lines.append("a series that truly follows the common part (simulated): gain by company, straight-line %+.5f, %d bins %+.5f; share of placebo series it beats: %.4f (straight-line), %.4f (%d bins)" % (results["informative_series_gain_by_company_straight_line_model"], bins, results["informative_series_gain_by_company_binned_model"], results["informative_series_share_of_placebo_series_it_beats_straight_line_model"], results["informative_series_share_of_placebo_series_it_beats_binned_model"], bins))
    lines.append("a straight time trend as the measure (no meaning at all): gain by company %+.5f; share of placebo series it beats %.4f" % (results["time_trend_gain_by_company_straight_line_model"], results["time_trend_share_of_placebo_series_it_beats_straight_line_model"]))
    return lines


# ---------------------------------------------------------------- part D


def gain_of_assigned_measure(assigned, y_train, y_held, base, half):
    """Gain of one pooled straight-line model of the outcome on the measure `assigned` (companies x months; the first `half` rows are the training companies, the rest the held-out companies) over the score `base` of the model with a constant. Pure function."""
    x_train, x_held = assigned[:half], assigned[half:]
    slope = ((x_train - x_train.mean()) * (y_train - y_train.mean())).mean() / x_train.var()
    intercept = y_train.mean() - slope * x_train.mean()
    variance = ((y_train - intercept - slope * x_train) ** 2).mean()
    return score_normal(y_held, intercept + slope * x_held, variance).mean() - base


def one_replication(rng, own_effect, companies=120, length=96, copies=200, persistence=0.9, shared_effect=0.8, noise_sd=1.5):
    """SIMULATED. One replication of part D; returns three numbers: the gain of the real family, the noise floor (95th percentile of the gains of `copies` placebo copies) and the placebo centre (their median). A placebo copy reassigns whole series of the measure between companies by a random permutation of all companies.

    The world: measure = a part shared by all companies in a month + the company's own part (both AR(1) with the given persistence); outcome = shared_effect x shared part + own_effect x own part + noise_sd x standard normal noise; the first companies // 2 companies are the training side.

    Advances the generator it is given, in ORIGINAL's order: the shared series; the own series; the noise of the outcome; `copies` permutations of the companies.
    """
    require_bounded(companies, length)
    require_bounded(copies, 1)
    half = companies // 2
    shared = persistent_series(rng, 1, length, persistence)[0]
    own = persistent_series(rng, companies, length, persistence)
    measure = shared[None, :] + own
    outcome = shared_effect * shared[None, :] + own_effect * own + noise_sd * rng.standard_normal((companies, length))
    y_train, y_held = outcome[:half], outcome[half:]
    base_mean, base_var = y_train.mean(), y_train.var()
    base = score_normal(y_held, base_mean, base_var).mean()
    real = gain_of_assigned_measure(measure, y_train, y_held, base, half)
    placebo_gains = np.array([gain_of_assigned_measure(measure[rng.permutation(companies)], y_train, y_held, base, half) for _ in range(copies)])
    return real, np.quantile(placebo_gains, 0.95), np.median(placebo_gains)


def part_d_numbers(rng, own_effect, replications=300, companies=120, length=96, copies=200, persistence=0.9, shared_effect=0.8, noise_sd=1.5):
    """SIMULATED. Over `replications` replications of part D: the share in which the real family lies above its noise floor, the mean gain of the real family, the mean placebo centre and the mean noise floor. Advances the generator it is given (one call of one_replication per replication)."""
    require_bounded(replications, 3)
    results = np.array([one_replication(rng, own_effect, companies, length, copies, persistence, shared_effect, noise_sd) for _ in range(replications)])
    return (results[:, 0] > results[:, 1]).mean(), results[:, 0].mean(), results[:, 2].mean(), results[:, 1].mean()


def part_d_line(own_effect, replications, share_above_floor, mean_gain, mean_centre, mean_floor):
    """ORIGINAL's line of part D for one effect of the company's own part. Pure function."""
    return "effect of the company's own part %.1f | %d replications | real family above its noise floor in %.3f | mean gain of the real family %+.5f | mean placebo centre %+.5f | mean noise floor %+.5f" % (own_effect, replications, share_above_floor, mean_gain, mean_centre, mean_floor)


# ---------------------------------------------------------------- the whole run


def main(argv=None):
    """Runs parts A, the false-discovery line, B, C and D in ORIGINAL's order with ONE generator and prints what the corrected ORIGINAL prints. The only function of this program that prints."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED, help="seed of the one generator (default %d, the seed of ORIGINAL)" % DEFAULT_SEED)
    args = parser.parse_args(argv)
    rng = np.random.default_rng(args.seed)

    print(HEADING_A)
    for count in (200, 1000, 2200):
        print(part_a_line(count, shares_above_estimated_floor(rng, count, batches=10, rows=2000)))
    print(false_discovery_line())

    print()
    print(HEADING_B)
    for line in part_b_lines(rng):
        print(line)

    print()
    print(HEADING_C)
    for line in part_c_lines(part_c_results(rng)):
        print(line)

    print()
    print(HEADING_D)
    replications = 300
    for own_effect in (0.0, 0.1, 0.3):
        print(part_d_line(own_effect, replications, *part_d_numbers(rng, own_effect, replications)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
