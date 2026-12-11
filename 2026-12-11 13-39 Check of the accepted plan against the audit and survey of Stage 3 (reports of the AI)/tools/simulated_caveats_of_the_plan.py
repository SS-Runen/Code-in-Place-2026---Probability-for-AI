"""SIMULATED checks behind two caveats of the data collection plan, and of how far the numbers of part C of plan_check_2a move between simulated worlds, as a saved program with its world on the command line. Every number it prints comes from random numbers; nothing is written to disk, and nothing is read from disk except the check program that the subcommand worlds-of-part-c loads.

Written by the AI (Claude Fable 5.2) on 2026-12-11. The two figures it recomputes ("68.4%" and "6.3x and 6.1x") came from code typed on the command line on 2026-12-10 (log entries 104 and 105) that was not saved, so they could not be produced again. This program states the same two simulated worlds; its random streams differ from the lost code, so its numbers agree with the old ones only within the Monte Carlo ranges that it prints.

noise-series  The world of part C of plan_check_2b: a common month-level part with persistence RHO (an AR(1) series with unit variance), every company's value in a month = the common part + NOISE_SD x standard normal noise, TRAIN training-side and HELD held-out companies in the same MONTHS months. K month-level series with the same persistence and NO tie to the data enter one least-squares model of the training-side monthly means. The gain is the mean log10 normal density per held-out entry of that model minus that of a model with a constant, both fitted on the training side. It is compared with the gain of the common part itself (the most that any month-level series can give in this world). Every draw has a new dataset. Printed per K: median gain by company split; median over draws of gain / gain of the common part, with the order-statistic 95% interval of that median; ratio of the two medians; median gain under validation by blocks of time (fitted on the first half of the months of all companies, scored on the second half).

new-months    The world of part D of plan_check_2b: a company-level measure = a part shared by all companies in a month + the company's own part (both AR(1) with persistence RHO); outcome = SHARED_EFFECT x shared part + EFFECT x own part + NOISE_SD x noise; COMPANIES training-side and COMPANIES held-out companies, MONTHS months; one pooled straight-line model fitted on the training side. Per replication: the estimated gain (mean over held-out companies of the per-company gain) and the spread that the held-out companies alone indicate (standard deviation of the per-company gains / sqrt(COMPANIES)). Printed per EFFECT: how far the estimate really moved over the replications (its standard deviation) divided by the mean indicated spread, when the months are drawn anew in every replication and when one month path is held fixed; the effective number of companies COMPANIES / ratio^2.

worlds-of-part-c  Added on 2026-12-11 by a helper agent of the AI (helper `program-writer`, model Claude Fable 5.2). The question: how much do the numbers of part C of plan_check_2a move from one simulated world to another? The project's check program computes part C in ONE simulated world (one common month-level series, one pair of company panels). This subcommand loads the mended copy of that program by its path (--check-program; the file `mended plan_check_2a/plan_check_2a_mended.py` beside the folder of this tool), and for world i = 0 .. WORLDS-1 calls its function `part_c_results` with a generator of its own, stream(SEED, 6, i), and K placebo series; all other sizes of part C stay at the defaults of the check program (192 months, 100 + 100 companies, persistence 0.95, noise 2.0, 2,000 resamples, 12 bins). The first number of the stream key, 6, stands for this subcommand: the keys of `stream` are whole numbers, and 1 to 5 are taken by the other two subcommands. Only the dict of numbers of each world is kept; the arrays of one world are released before the next world is drawn. Printed per quantity: the number of worlds, minimum, 5th, 25th, 50th (median), 75th and 95th percentile and maximum over the worlds. The quantities are every entry of the dict (22 in the mended copy; gains are differences of the mean log10 normal density per entry) and five ratios computed per world: centre of the placebo gains / gain of the common part itself and noise floor / gain of the common part itself, each for the straight-line and for the binned model by company (the gain of the common part itself is the one of the straight-line model in all four), and spread of the gains across the placebo series / spread of the first placebo series' gain from resampling companies. Each --reference NAME=VALUE adds a line with the share of worlds whose value of NAME is at or below VALUE; an unknown NAME is refused with exit code 2 and the list of valid names, before any world is drawn.

Usage:
  python -I -B simulated_caveats_of_the_plan.py worlds-of-part-c --check-program PATH [--worlds 100] [--seed 20261211] [--placebo-series 2000] [--reference NAME=VALUE ...]
  python -I -B simulated_caveats_of_the_plan.py noise-series [--k-values 1,5,10,20] [--draws 300] [--months 192] [--train 100] [--held 100] [--rho 0.95] [--noise-sd 2.0] [--seed 20261211]
  python -I -B simulated_caveats_of_the_plan.py new-months [--effects 0.0,0.1] [--replications 2000] [--months 96] [--companies 60] [--rho 0.9] [--shared-effect 0.8] [--noise-sd 1.5] [--seed 20261211]
"""
import argparse
import importlib.util
import math
import os
import sys

import numpy as np

LOG10E = 1.0 / math.log(10.0)
MAX_DRAWS, MAX_MONTHS, MAX_COMPANIES, MAX_K = 20_000, 2_000, 2_000, 60
MAX_WORLDS, MAX_PLACEBO_SERIES = 5_000, 20_000  # worlds-of-part-c: at most 5,000 dicts of about 27 numbers are kept; one world's largest array is placebo series x 192 months of 8-byte floats (30.7 megabytes at 20,000 series)
WORLDS_OF_PART_C_STREAM = 6  # first number of the stream key of worlds-of-part-c; 1 to 5 are used by noise-series and new-months
SUMMARY_PERCENTILES = (5, 25, 50, 75, 95)
COMMON_GAIN_OF_PART_C = "common_part_itself_gain_by_company_straight_line_model"
# The five ratios of worlds-of-part-c: (name of the ratio, entry of the check program's dict in the numerator, entry in the denominator).
RATIOS_OF_PART_C = (
    ("ratio_of_placebo_centre_by_company_straight_line_model_to_gain_of_the_common_part_itself", "placebo_gains_by_company_straight_line_model_centre_median", COMMON_GAIN_OF_PART_C),
    ("ratio_of_placebo_noise_floor_by_company_straight_line_model_to_gain_of_the_common_part_itself", "placebo_gains_by_company_straight_line_model_noise_floor_95th_percentile", COMMON_GAIN_OF_PART_C),
    ("ratio_of_placebo_centre_by_company_binned_model_to_gain_of_the_common_part_itself", "placebo_gains_by_company_binned_model_centre_median", COMMON_GAIN_OF_PART_C),
    ("ratio_of_placebo_noise_floor_by_company_binned_model_to_gain_of_the_common_part_itself", "placebo_gains_by_company_binned_model_noise_floor_95th_percentile", COMMON_GAIN_OF_PART_C),
    ("ratio_of_spread_of_gains_across_placebo_series_to_spread_from_resampling_companies", "placebo_gains_by_company_straight_line_model_spread_across_placebo_series", "first_placebo_series_spread_of_its_gain_from_resampling_companies"),
)


def stream(seed, *key):
    """A random generator of its own for (seed, key): adding a stream never shifts another. Pure function of its arguments."""
    return np.random.default_rng(np.random.SeedSequence(entropy=seed, spawn_key=tuple(int(part) for part in key)))


def persistent_series(rng, count, length, rho):
    """count AR(1) series of the given length with persistence rho and unit variance, as an array (count, length)."""
    out = np.empty((count, length))
    out[:, 0] = rng.standard_normal(count)
    shocks = rng.standard_normal((count, length)) * math.sqrt(1.0 - rho * rho)
    for step in range(1, length):
        out[:, step] = rho * out[:, step - 1] + shocks[:, step]
    return out


def score_normal(values, prediction, variance):
    """log10 of the normal density of values around prediction with the given variance. Pure function."""
    return -0.5 * np.log10(2.0 * math.pi * variance) - ((values - prediction) ** 2) / (2.0 * variance) * LOG10E


def monthly_prediction(month_mean_fit, design_fit, design_score):
    """Least-squares fit of monthly means on a constant and the columns of design_fit; returns the fitted values for design_fit and for design_score. Pure function."""
    x_fit = np.column_stack([np.ones(design_fit.shape[0]), design_fit])
    coefficients, *_ = np.linalg.lstsq(x_fit, month_mean_fit, rcond=None)
    x_score = np.column_stack([np.ones(design_score.shape[0]), design_score])
    return x_fit @ coefficients, x_score @ coefficients


def gain_by_company(train, held, design):
    """Gain per held-out entry of a model with the month-level series in design (months, K) over a constant; both fitted on the training-side companies, scored on the held-out companies in the same months. Pure function."""
    base = score_normal(held, train.mean(), train.var()).mean()
    fitted, _ = monthly_prediction(train.mean(axis=0), design, design)
    variance = ((train - fitted[None, :]) ** 2).mean()
    return float(score_normal(held, fitted[None, :], variance).mean() - base)


def gain_by_time_blocks(train, held, design):
    """Gain when the model is fitted on the first half of the months of all companies and scored on the second half. Pure function."""
    everything = np.vstack([train, held])
    half = everything.shape[1] // 2
    first, second = everything[:, :half], everything[:, half:]
    base = score_normal(second, first.mean(), first.var()).mean()
    fitted, predicted = monthly_prediction(first.mean(axis=0), design[:half], design[half:])
    variance = ((first - fitted[None, :]) ** 2).mean()
    return float(score_normal(second, predicted[None, :], variance).mean() - base)


def median_interval(values):
    """Median and the order-statistic 95% interval of the median (ranks n/2 -+ 0.98 sqrt(n)). Pure function."""
    ordered = np.sort(np.asarray(values, dtype=float))
    n = len(ordered)
    low = max(0, int(math.floor(n / 2.0 - 0.98 * math.sqrt(n))))
    high = min(n - 1, int(math.ceil(n / 2.0 + 0.98 * math.sqrt(n))))
    return float(np.median(ordered)), float(ordered[low]), float(ordered[high])


def simulate_noise_series(k_values, draws, months, n_train, n_held, rho, noise_sd, seed):
    """Rows (K, median gain by company, median ratio to the common part with its interval, ratio of medians, median gain by time blocks, share of draws with a gain above zero). Pure function of its arguments."""
    rows = []
    for k in k_values:
        gains, ratios, commons, blocks = [], [], [], []
        for draw in range(draws):
            data_rng = stream(seed, 1, draw)
            common = persistent_series(data_rng, 1, months, rho)[0]
            train = common[None, :] + noise_sd * data_rng.standard_normal((n_train, months))
            held = common[None, :] + noise_sd * data_rng.standard_normal((n_held, months))
            noise = persistent_series(stream(seed, 2, k, draw), k, months, rho).T
            gain = gain_by_company(train, held, noise)
            gain_common = gain_by_company(train, held, common[:, None])
            gains.append(gain)
            commons.append(gain_common)
            ratios.append(gain / gain_common)
            blocks.append(gain_by_time_blocks(train, held, noise))
        median_ratio, ratio_low, ratio_high = median_interval(ratios)
        rows.append((k, float(np.median(gains)), median_ratio, ratio_low, ratio_high, float(np.median(gains) / np.median(commons)), float(np.median(blocks)), float(np.mean(np.asarray(gains) > 0.0)), float(np.median(commons))))
    return rows


def one_new_months_replication(rng, shared, companies, rho, shared_effect, effect, noise_sd):
    """Estimated gain and the spread that the held-out companies alone indicate, for one replication with the given shared month path. Pure function of its arguments and the generator's state."""
    months = shared.shape[0]
    own = persistent_series(rng, 2 * companies, months, rho)
    measure = shared[None, :] + own
    outcome = shared_effect * shared[None, :] + effect * own + noise_sd * rng.standard_normal((2 * companies, months))
    x_train, x_held = measure[:companies], measure[companies:]
    y_train, y_held = outcome[:companies], outcome[companies:]
    base = score_normal(y_held, y_train.mean(), y_train.var()).mean(axis=1)
    slope = ((x_train - x_train.mean()) * (y_train - y_train.mean())).mean() / x_train.var()
    intercept = y_train.mean() - slope * x_train.mean()
    variance = ((y_train - intercept - slope * x_train) ** 2).mean()
    per_company = score_normal(y_held, intercept + slope * x_held, variance).mean(axis=1) - base
    return float(per_company.mean()), float(per_company.std(ddof=1) / math.sqrt(companies))


def simulate_new_months(effects, replications, months, companies, rho, shared_effect, noise_sd, seed):
    """Rows (effect, ratio with new months, ratio with one fixed month path, mean estimated gain with new months). Pure function of its arguments."""
    rows = []
    for index, effect in enumerate(effects):
        result = {}
        for mode, fixed in (("new", False), ("fixed", True)):
            fixed_path = persistent_series(stream(seed, 3, index), 1, months, rho)[0]
            estimates, indicated = [], []
            for replication in range(replications):
                rng = stream(seed, 4 if fixed else 5, index, replication)
                shared = fixed_path if fixed else persistent_series(rng, 1, months, rho)[0]
                estimate, spread = one_new_months_replication(rng, shared, companies, rho, shared_effect, effect, noise_sd)
                estimates.append(estimate)
                indicated.append(spread)
            result[mode] = (float(np.std(estimates, ddof=1) / np.mean(indicated)), float(np.mean(estimates)))
        rows.append((effect, result["new"][0], result["fixed"][0], result["new"][1]))
    return rows


def load_check_program(path):
    """The check program at `path` as a module, loaded by its path and never by a module name on the search path. Not a pure function: it reads and runs that file. No bytecode file is written beside it (the interpreter's setting is put back afterwards). Raises ValueError when the path is no Python file that can be loaded."""
    if not os.path.isfile(path):
        raise ValueError("the check program was not found: %s" % path)
    spec = importlib.util.spec_from_file_location("check_program_loaded_by_path", path)
    if spec is None or spec.loader is None:
        raise ValueError("the check program cannot be loaded as a Python file: %s" % path)
    module = importlib.util.module_from_spec(spec)
    setting_before = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = setting_before
    return module


def quantity_names_of_part_c(result_names):
    """The names of the quantities that worlds-of-part-c prints: the entries of the check program's dict in their order, then the five ratios. Raises ValueError when an entry that a ratio needs is missing. Pure function."""
    names = tuple(result_names)
    for ratio_name, numerator, denominator in RATIOS_OF_PART_C:
        for needed in (numerator, denominator):
            if needed not in names:
                raise ValueError("the check program's part C has no entry %s, which %s needs" % (needed, ratio_name))
    return names + tuple(ratio_name for ratio_name, _, _ in RATIOS_OF_PART_C)


def quantities_of_one_world(numbers):
    """The dict of one world's numbers of part C with the five ratios added (a new dict; the given one is not changed). A ratio whose denominator is zero is nan. Pure function."""
    quantities = {name: float(value) for name, value in numbers.items()}
    for ratio_name, numerator, denominator in RATIOS_OF_PART_C:
        quantities[ratio_name] = quantities[numerator] / quantities[denominator] if quantities[denominator] != 0.0 else float("nan")
    return quantities


def simulate_worlds_of_part_c(part_c_function, worlds, placebo_series, seed):
    """SIMULATED. A list with one dict of quantities per world: world i is part_c_function(stream(seed, WORLDS_OF_PART_C_STREAM, i), placebo_series=placebo_series) with the five ratios added. Only the dicts are kept, so memory holds one world's arrays at a time. A pure function of its arguments when part_c_function is a pure function of the generator's state and its sizes."""
    return [quantities_of_one_world(part_c_function(stream(seed, WORLDS_OF_PART_C_STREAM, world), placebo_series=placebo_series)) for world in range(worlds)]


def summary_rows_of_worlds(worlds_quantities):
    """Rows (name, number of worlds, minimum, 5th, 25th, 50th, 75th, 95th percentile, maximum), one per quantity, in the order of the first world's dict. Percentiles by linear interpolation between the sorted values. Pure function."""
    rows = []
    for name in worlds_quantities[0]:
        values = np.array([quantities[name] for quantities in worlds_quantities], dtype=float)
        rows.append((name, len(values), float(values.min())) + tuple(float(value) for value in np.percentile(values, SUMMARY_PERCENTILES)) + (float(values.max()),))
    return rows


def parse_references(texts, valid_names):
    """A list of (name, value) from texts of the form NAME=VALUE. Raises ValueError for a text without '=', a value that is no finite number, or a name that is not in valid_names (the message lists the valid names, tab-separated). Pure function."""
    references = []
    for text in texts:
        name, separator, value_text = text.partition("=")
        if not separator:
            raise ValueError("a reference must have the form NAME=VALUE: %s" % text)
        if name not in valid_names:
            raise ValueError("unknown reference name: %s\tvalid names:\t%s" % (name, "\t".join(valid_names)))
        try:
            value = float(value_text)
        except ValueError:
            raise ValueError("the value of a reference must be a number: %s" % text) from None
        if not math.isfinite(value):
            raise ValueError("the value of a reference must be a finite number: %s" % text)
        references.append((name, value))
    return references


def reference_rows_of_worlds(worlds_quantities, references):
    """Rows (name, reference value, share of worlds whose value of that quantity is at or below the reference value, number of worlds), one per reference (name, value). Raises ValueError for a name that the worlds do not hold. Pure function."""
    rows = []
    for name, value in references:
        if name not in worlds_quantities[0]:
            raise ValueError("unknown reference name: %s\tvalid names:\t%s" % (name, "\t".join(worlds_quantities[0])))
        values = np.array([quantities[name] for quantities in worlds_quantities], dtype=float)
        rows.append((name, float(value), float(np.mean(values <= value)), len(values)))
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    first = sub.add_parser("noise-series")
    first.add_argument("--k-values", default="1,5,10,20")
    first.add_argument("--draws", type=int, default=300)
    first.add_argument("--months", type=int, default=192)
    first.add_argument("--train", type=int, default=100)
    first.add_argument("--held", type=int, default=100)
    first.add_argument("--rho", type=float, default=0.95)
    first.add_argument("--noise-sd", type=float, default=2.0)
    first.add_argument("--seed", type=int, default=20261211)
    second = sub.add_parser("new-months")
    second.add_argument("--effects", default="0.0,0.1")
    second.add_argument("--replications", type=int, default=2000)
    second.add_argument("--months", type=int, default=96)
    second.add_argument("--companies", type=int, default=60)
    second.add_argument("--rho", type=float, default=0.9)
    second.add_argument("--shared-effect", type=float, default=0.8)
    second.add_argument("--noise-sd", type=float, default=1.5)
    second.add_argument("--seed", type=int, default=20261211)
    third = sub.add_parser("worlds-of-part-c")
    third.add_argument("--check-program", required=True, help="path of the mended copy of plan_check_2a (plan_check_2a_mended.py); loaded by path")
    third.add_argument("--worlds", type=int, default=100)
    third.add_argument("--seed", type=int, default=20261211)
    third.add_argument("--placebo-series", type=int, default=2000)
    third.add_argument("--reference", action="append", default=[], metavar="NAME=VALUE", help="may be given several times; adds the share of worlds whose value of NAME is at or below VALUE")
    args = parser.parse_args(argv)
    if args.command == "worlds-of-part-c":
        if not (1 <= args.worlds <= MAX_WORLDS and 2 <= args.placebo_series <= MAX_PLACEBO_SERIES and args.seed >= 0):
            print("refused\tan argument lies outside its bounds")
            return 2
        try:
            check_program = load_check_program(args.check_program)
            if not (callable(getattr(check_program, "part_c_results", None)) and hasattr(check_program, "PART_C_RESULT_NAMES")):
                raise ValueError("the check program has no function part_c_results or no list PART_C_RESULT_NAMES: %s" % args.check_program)
            names = quantity_names_of_part_c(check_program.PART_C_RESULT_NAMES)
            references = parse_references(args.reference, names)
        except ValueError as problem:
            print("refused\t%s" % problem)
            return 2
        print("SIMULATED\tworlds-of-part-c\tworlds %d\tplacebo series per world %d\tseed %d\tother sizes of part C at the defaults of the check program\tcheck program %s\treferences %s" % (args.worlds, args.placebo_series, args.seed, args.check_program, "; ".join(args.reference) if args.reference else "none"))
        worlds_quantities = simulate_worlds_of_part_c(check_program.part_c_results, args.worlds, args.placebo_series, args.seed)
        print("quantity\tnumber_of_worlds\tminimum_over_worlds\tpercentile_5_over_worlds\tpercentile_25_over_worlds\tmedian_over_worlds\tpercentile_75_over_worlds\tpercentile_95_over_worlds\tmaximum_over_worlds")
        for row in summary_rows_of_worlds(worlds_quantities):
            print("%s\t%d\t%+.8f\t%+.8f\t%+.8f\t%+.8f\t%+.8f\t%+.8f\t%+.8f" % row)  # eight decimals: a value near 0.00017 keeps five significant digits, one near 0.00001 keeps three
        if references:
            print("reference_quantity\treference_value\tshare_of_worlds_with_a_value_at_or_below_the_reference_value\tnumber_of_worlds")
            for row in reference_rows_of_worlds(worlds_quantities, references):
                print("%s\t%.10g\t%.4f\t%d" % row)
        return 0
    if args.command == "noise-series":
        k_values = [int(piece) for piece in args.k_values.split(",")]
        if not (1 <= args.draws <= MAX_DRAWS and 4 <= args.months <= MAX_MONTHS and 2 <= args.train <= MAX_COMPANIES and 2 <= args.held <= MAX_COMPANIES and all(1 <= k <= MAX_K for k in k_values) and 0.0 <= args.rho < 1.0):
            print("refused\tan argument lies outside its bounds")
            return 2
        print("SIMULATED\tnoise-series\tdraws %d\tmonths %d\ttraining-side companies %d\theld-out companies %d\tpersistence %s\tnoise sd %s\tseed %d" % (args.draws, args.months, args.train, args.held, args.rho, args.noise_sd, args.seed))
        print("K_series_without_information\tmedian_gain_by_company_split_score_per_entry\tmedian_of_gain_over_gain_of_common_part\tinterval_95_of_that_median_low\tinterval_95_of_that_median_high\tratio_of_the_two_medians\tmedian_gain_by_time_blocks_score_per_entry\tshare_of_draws_with_gain_above_zero\tmedian_gain_of_the_common_part_itself")
        for row in simulate_noise_series(k_values, args.draws, args.months, args.train, args.held, args.rho, args.noise_sd, args.seed):
            print("%d\t%+.5f\t%.3f\t%.3f\t%.3f\t%.3f\t%+.5f\t%.3f\t%+.5f" % row)
        return 0
    effects = [float(piece) for piece in args.effects.split(",")]
    if not (2 <= args.replications <= MAX_DRAWS and 4 <= args.months <= MAX_MONTHS and 2 <= args.companies <= MAX_COMPANIES // 2 and 0.0 <= args.rho < 1.0 and len(effects) <= 10):
        print("refused\tan argument lies outside its bounds")
        return 2
    print("SIMULATED\tnew-months\treplications %d\tmonths %d\tcompanies per side %d\tpersistence %s\tshared effect %s\tnoise sd %s\tseed %d" % (args.replications, args.months, args.companies, args.rho, args.shared_effect, args.noise_sd, args.seed))
    print("effect_of_the_own_part\tspread_ratio_months_drawn_anew\teffective_companies_months_drawn_anew\tspread_ratio_one_fixed_month_path\teffective_companies_fixed_months\tmean_estimated_gain_months_drawn_anew")
    for effect, ratio_new, ratio_fixed, mean_gain in simulate_new_months(effects, args.replications, args.months, args.companies, args.rho, args.shared_effect, args.noise_sd, args.seed):
        print("%.2f\t%.2f\t%.1f\t%.2f\t%.1f\t%+.5f" % (effect, ratio_new, args.companies / ratio_new ** 2, ratio_fixed, args.companies / ratio_fixed ** 2, mean_gain))
    return 0


if __name__ == "__main__":
    sys.exit(main())
