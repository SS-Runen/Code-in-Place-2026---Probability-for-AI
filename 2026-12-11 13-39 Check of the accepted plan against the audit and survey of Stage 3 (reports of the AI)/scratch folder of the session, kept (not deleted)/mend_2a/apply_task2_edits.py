"""Scratch: applies the edits of task 2 to simulated_caveats_of_the_plan.py by exact, unique text replacement; refuses when an anchor is missing or not unique. Usage: apply_task2_edits.py TOOL_PATH"""
import sys

path = sys.argv[1]
with open(path, encoding="utf-8") as handle:
    text = handle.read(2_000_000)

edits = []

edits.append((
    '''"""SIMULATED checks behind two caveats of the data collection plan, as a saved program with its world on the command line. Every number it prints comes from random numbers; nothing is read from disk and nothing is written.
''',
    '''"""SIMULATED checks behind two caveats of the data collection plan, and of how far the numbers of part C of plan_check_2a move between simulated worlds, as a saved program with its world on the command line. Every number it prints comes from random numbers; nothing is written to disk, and nothing is read from disk except the check program that the subcommand worlds-of-part-c loads.
'''))

edits.append((
    '''Usage:
  python -I -B simulated_caveats_of_the_plan.py noise-series''',
    '''worlds-of-part-c  Added on 2026-12-11 by a helper agent of the AI (helper `program-writer`, model Claude Fable 5.2). The question: how much do the numbers of part C of plan_check_2a move from one simulated world to another? The project's check program computes part C in ONE simulated world (one common month-level series, one pair of company panels). This subcommand loads the mended copy of that program by its path (--check-program; the file `mended plan_check_2a/plan_check_2a_mended.py` beside the folder of this tool), and for world i = 0 .. WORLDS-1 calls its function `part_c_results` with a generator of its own, stream(SEED, 6, i), and K placebo series; all other sizes of part C stay at the defaults of the check program (192 months, 100 + 100 companies, persistence 0.95, noise 2.0, 2,000 resamples, 12 bins). The first number of the stream key, 6, stands for this subcommand: the keys of `stream` are whole numbers, and 1 to 5 are taken by the other two subcommands. Only the dict of numbers of each world is kept; the arrays of one world are released before the next world is drawn. Printed per quantity: the number of worlds, minimum, 5th, 25th, 50th (median), 75th and 95th percentile and maximum over the worlds. The quantities are every entry of the dict (22 in the mended copy; gains are differences of the mean log10 normal density per entry) and five ratios computed per world: centre of the placebo gains / gain of the common part itself and noise floor / gain of the common part itself, each for the straight-line and for the binned model by company (the gain of the common part itself is the one of the straight-line model in all four), and spread of the gains across the placebo series / spread of the first placebo series' gain from resampling companies. Each --reference NAME=VALUE adds a line with the share of worlds whose value of NAME is at or below VALUE; an unknown NAME is refused with exit code 2 and the list of valid names, before any world is drawn.

Usage:
  python -I -B simulated_caveats_of_the_plan.py worlds-of-part-c --check-program PATH [--worlds 100] [--seed 20261211] [--placebo-series 2000] [--reference NAME=VALUE ...]
  python -I -B simulated_caveats_of_the_plan.py noise-series'''))

edits.append((
    '''import argparse
import math
import sys
''',
    '''import argparse
import importlib.util
import math
import os
import sys
'''))

edits.append((
    '''MAX_DRAWS, MAX_MONTHS, MAX_COMPANIES, MAX_K = 20_000, 2_000, 2_000, 60
''',
    '''MAX_DRAWS, MAX_MONTHS, MAX_COMPANIES, MAX_K = 20_000, 2_000, 2_000, 60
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
'''))

edits.append((
    '''def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\\n")[0])
''',
    '''def load_check_program(path):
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
            raise ValueError("unknown reference name: %s\\tvalid names:\\t%s" % (name, "\\t".join(valid_names)))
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
            raise ValueError("unknown reference name: %s\\tvalid names:\\t%s" % (name, "\\t".join(worlds_quantities[0])))
        values = np.array([quantities[name] for quantities in worlds_quantities], dtype=float)
        rows.append((name, float(value), float(np.mean(values <= value)), len(values)))
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\\n")[0])
'''))

edits.append((
    '''    second.add_argument("--seed", type=int, default=20261211)
    args = parser.parse_args(argv)
''',
    '''    second.add_argument("--seed", type=int, default=20261211)
    third = sub.add_parser("worlds-of-part-c")
    third.add_argument("--check-program", required=True, help="path of the mended copy of plan_check_2a (plan_check_2a_mended.py); loaded by path")
    third.add_argument("--worlds", type=int, default=100)
    third.add_argument("--seed", type=int, default=20261211)
    third.add_argument("--placebo-series", type=int, default=2000)
    third.add_argument("--reference", action="append", default=[], metavar="NAME=VALUE", help="may be given several times; adds the share of worlds whose value of NAME is at or below VALUE")
    args = parser.parse_args(argv)
    if args.command == "worlds-of-part-c":
        if not (1 <= args.worlds <= MAX_WORLDS and 2 <= args.placebo_series <= MAX_PLACEBO_SERIES and args.seed >= 0):
            print("refused\\tan argument lies outside its bounds")
            return 2
        try:
            check_program = load_check_program(args.check_program)
            if not (callable(getattr(check_program, "part_c_results", None)) and hasattr(check_program, "PART_C_RESULT_NAMES")):
                raise ValueError("the check program has no function part_c_results or no list PART_C_RESULT_NAMES: %s" % args.check_program)
            names = quantity_names_of_part_c(check_program.PART_C_RESULT_NAMES)
            references = parse_references(args.reference, names)
        except ValueError as problem:
            print("refused\\t%s" % problem)
            return 2
        print("SIMULATED\\tworlds-of-part-c\\tworlds %d\\tplacebo series per world %d\\tseed %d\\tother sizes of part C at the defaults of the check program\\tcheck program %s\\treferences %s" % (args.worlds, args.placebo_series, args.seed, args.check_program, "; ".join(args.reference) if args.reference else "none"))
        worlds_quantities = simulate_worlds_of_part_c(check_program.part_c_results, args.worlds, args.placebo_series, args.seed)
        print("quantity\\tnumber_of_worlds\\tminimum_over_worlds\\tpercentile_5_over_worlds\\tpercentile_25_over_worlds\\tmedian_over_worlds\\tpercentile_75_over_worlds\\tpercentile_95_over_worlds\\tmaximum_over_worlds")
        for row in summary_rows_of_worlds(worlds_quantities):
            print("%s\\t%d\\t%+.7f\\t%+.7f\\t%+.7f\\t%+.7f\\t%+.7f\\t%+.7f\\t%+.7f" % row)
        if references:
            print("reference_quantity\\treference_value\\tshare_of_worlds_with_a_value_at_or_below_the_reference_value\\tnumber_of_worlds")
            for row in reference_rows_of_worlds(worlds_quantities, references):
                print("%s\\t%.10g\\t%.4f\\t%d" % row)
        return 0
'''))

for old, new in edits:
    if text.count(old) != 1:
        print("anchor_not_unique_or_missing\t%d\t%r" % (text.count(old), old[:80]))
        sys.exit(1)
for old, new in edits:
    text = text.replace(old, new)
with open(path, "w", encoding="utf-8") as handle:
    handle.write(text)
print("edits_applied\t%d" % len(edits))
