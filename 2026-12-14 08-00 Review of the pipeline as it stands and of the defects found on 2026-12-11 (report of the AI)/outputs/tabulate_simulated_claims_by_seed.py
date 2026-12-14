"""Reads printed outputs of five SIMULATED commands and writes one table with one row per quantity and seed. Every value it tabulates is SIMULATED, except the closed-form column of `winner-rule-simulation`, which the row says.

Written by a helper agent (`data-analyst`, Claude Fable 5.2) on 2026-12-14 from brief 5 (part C) of the review folder this file stands in. It reads text files and writes one table; it computes nothing new: every value is copied as printed.

Use
  python -I -B tabulate_simulated_claims_by_seed.py --run "KIND|PATH[|key=value;key=value]" [--run ...] --output TABLE.tsv [--overwrite]

  KIND is one of
    coverage                the output of `coverage_at_other_designs.py`
    noise-series            a block of `simulated_caveats_of_the_plan.py noise-series`
    new-months              a block of `simulated_caveats_of_the_plan.py new-months`
    winner-rule-simulation  a block of `side_calculations_of_the_report.py winner-rule-simulation`
    worlds-of-part-c        the output of `simulated_caveats_of_the_plan.py worlds-of-part-c`
  PATH is a text file that holds one or more outputs (a saved file may hold several blocks, one per command). Every block of the kind is tabulated; with the optional filters only the blocks whose first line states that value (`draws=3000` keeps blocks whose first line holds the cell `draws 3000`; the keys are `draws`, `replications`, `datasets`, `worlds`, `seed`, `draws_per_cell`).

A block begins at its first line, which begins with the word SIMULATED and states the seed and the number of draws, replications, datasets or worlds; it ends before the first line that is neither a table row of that kind nor its column line.

The table (tab-separated): `claim`, `quantity`, `seed`, `draws_or_replications`, `value`, `standard_error_or_interval_if_printed`, `source_output_file` (the file name without its folder), `line` (1-based line of that file on which the value stands). Rows are sorted by claim, quantity (in the order of the first file that holds it) and then in the order of the --run arguments.

Bounds on memory: a file above 5,000,000 bytes is refused.

The functions that compute are pure. Reading and writing files and printing happen in `main`.
"""

import argparse
import os
import re
import sys

MAX_FILE_BYTES = 5_000_000
COLUMNS = ("claim", "quantity", "seed", "draws_or_replications", "value", "standard_error_or_interval_if_printed", "source_output_file", "line")
CLAIMS = {
    "coverage": "SIMULATED: coverage of the range for a stratum that was not sampled (coverage_at_other_designs.py; report 3, section 5.6)",
    "noise-series": "SIMULATED: series without information under a split by company and under blocks of time (simulated_caveats_of_the_plan.py noise-series; report 3, section 5.7)",
    "new-months": "SIMULATED: spread of an estimated gain when months are drawn anew against one fixed path of months (simulated_caveats_of_the_plan.py new-months; report 3, section 5.8)",
    "winner-rule-simulation": "SIMULATED: how often the pipeline's winner rule names the cheaper model (side_calculations_of_the_report.py winner-rule-simulation; report 3, section 5.9)",
    "worlds-of-part-c": "SIMULATED: numbers of part C of plan_check_2a over simulated worlds (simulated_caveats_of_the_plan.py worlds-of-part-c; report 3, section 5.18)",
}
FILTER_KEYS = ("draws", "replications", "datasets", "worlds", "seed", "draws_per_cell")


def header_values(first_line):
    """The values that the first line of a block states, as a dictionary of texts: `seed`, and whichever of `draws`, `replications`, `datasets`, `worlds`, `draws_per_cell` it holds. Two forms occur: cells `name value` (for example `draws 3000`) and pairs of cells `name<TAB>value` (the coverage program). Pure function."""
    cells = first_line.split("\t")
    values = {}
    for position, cell in enumerate(cells):
        match = re.fullmatch(r"(draws|replications|datasets|worlds|seed) (\d+)", cell)
        if match:
            values[match.group(1)] = match.group(2)
        if cell in ("draws_per_cell", "seed") and position + 1 < len(cells) and re.fullmatch(r"\d+", cells[position + 1]):
            values[cell] = cells[position + 1]
    return values


def is_first_line_of(kind, line):
    """Whether a line is the first line of a block of the kind. Pure function."""
    if kind == "coverage":
        return line.startswith("SIMULATED\tdraws_per_cell\t")
    if kind == "winner-rule-simulation":
        return line.startswith("SIMULATED\tdatasets ")
    return line.startswith("SIMULATED\t" + kind + "\t")


def rows_of_block(kind, lines, start):
    """The table rows of the block of `kind` whose first line is `lines[start]`: a list of (quantity, value, error_or_interval, line number 1-based). Pure function."""
    out = []
    number = start + 1
    while number < len(lines):
        cells = lines[number].split("\t")
        line_number = number + 1
        if kind == "coverage":
            if cells[0] == "design":
                pass
            elif len(cells) == 8 and re.fullmatch(r"[0-9.]+", cells[2]):
                design, strata, tau = cells[0], cells[1], cells[2]
                out.append(("coverage_adaptive_G1_23, design %s (%s strata), tau %s" % (design, strata, tau), cells[3], "monte_carlo_se_of_adaptive %s" % cells[7], line_number))
                out.append(("coverage_dl_z_1.6449, design %s (%s strata), tau %s" % (design, strata, tau), cells[4], "", line_number))
                out.append(("coverage_dl_t (t quantile %s), design %s (%s strata), tau %s" % (cells[6], design, strata, tau), cells[5], "", line_number))
            elif cells[0] == "lowest_adaptive_coverage" and len(cells) == 3:
                out.append(("lowest_adaptive_coverage over the values of tau, design %s" % cells[1], cells[2], "", line_number))
            else:
                break
        elif kind == "noise-series":
            if cells[0] == "K_series_without_information":
                pass
            elif len(cells) == 9 and re.fullmatch(r"\d+", cells[0]):
                out.append(("median_of_gain_over_gain_of_common_part, K = %s series without information" % cells[0], cells[2], "interval_95_of_that_median %s to %s" % (cells[3], cells[4]), line_number))
                out.append(("ratio_of_the_two_medians, K = %s series without information" % cells[0], cells[5], "", line_number))
                out.append(("median_gain_by_company_split_score_per_entry, K = %s series without information" % cells[0], cells[1], "", line_number))
                out.append(("median_gain_by_time_blocks_score_per_entry, K = %s series without information" % cells[0], cells[6], "", line_number))
            else:
                break
        elif kind == "new-months":
            if cells[0] == "effect_of_the_own_part":
                pass
            elif len(cells) == 6 and re.fullmatch(r"[0-9.]+", cells[0]):
                out.append(("spread_ratio_months_drawn_anew, effect of the own part %s" % cells[0], cells[1], "", line_number))
                out.append(("spread_ratio_one_fixed_month_path, effect of the own part %s" % cells[0], cells[3], "", line_number))
                out.append(("effective_companies_months_drawn_anew, effect of the own part %s" % cells[0], cells[2], "", line_number))
                out.append(("effective_companies_fixed_months, effect of the own part %s" % cells[0], cells[4], "", line_number))
            else:
                break
        elif kind == "winner-rule-simulation":
            if cells[0] == "SIMULATED columns:":
                pass
            elif len(cells) == 4 and cells[0] == "SIMULATED" and re.fullmatch(r"[0-9.]+", cells[1]):
                out.append(("share_of_datasets_in_which_the_cheaper_model_is_named_winner, true disadvantage of the cheaper model %s standard errors of the paired difference" % cells[1], cells[2], "", line_number))
                out.append(("closed_form_Phi(0.6745_minus_disadvantage), NOT simulated and the same at every seed, true disadvantage %s standard errors" % cells[1], cells[3], "", line_number))
            else:
                break
        elif kind == "worlds-of-part-c":
            if cells[0] in ("quantity", "reference_quantity"):
                pass
            elif len(cells) == 9 and re.fullmatch(r"\d+", cells[1]):
                for name, position in (("percentile_5_over_worlds", 3), ("median_over_worlds", 5), ("percentile_95_over_worlds", 7)):
                    out.append(("%s of %s" % (name, cells[0]), cells[position], "", line_number))
            elif len(cells) == 4 and re.fullmatch(r"\d+", cells[3]):
                out.append(("share_of_worlds_with_a_value_at_or_below_the_reference_value, %s at or below %s" % (cells[0], cells[1]), cells[2], "", line_number))
            else:
                break
        number += 1
    return out


def rows_of_text(kind, text, filters, file_name):
    """All table rows (as dictionaries with the names of COLUMNS) of the blocks of `kind` in a text whose first line passes the filters. Pure function."""
    lines = text.split("\n")
    out = []
    for start, line in enumerate(lines):
        if not is_first_line_of(kind, line):
            continue
        values = header_values(line)
        if any(values.get(key) != wanted for key, wanted in filters.items()):
            continue
        size = "; ".join("%s %s" % (key, values[key]) for key in ("draws_per_cell", "draws", "replications", "datasets", "worlds") if key in values)
        for quantity, value, error, line_number in rows_of_block(kind, lines, start):
            out.append({"claim": CLAIMS[kind], "quantity": quantity, "seed": values.get("seed", ""), "draws_or_replications": size, "value": value, "standard_error_or_interval_if_printed": error, "source_output_file": file_name, "line": str(line_number)})
    return out


def sorted_rows(rows):
    """Rows sorted by claim and quantity in the order of first appearance; inside one quantity the given order is kept. Pure function."""
    order = {}
    for row in rows:
        order.setdefault((row["claim"], row["quantity"]), len(order))
    first_of_claim = {}
    for (claim, _), position in order.items():
        first_of_claim.setdefault(claim, position)
    return sorted(rows, key=lambda row: (first_of_claim[row["claim"]], order[(row["claim"], row["quantity"])]))


def parse_run(text):
    """`KIND|PATH[|key=value;...]` -> (kind, path, filters). Raises ValueError for an unknown kind or key. Pure function."""
    parts = text.split("|")
    if len(parts) not in (2, 3) or parts[0] not in CLAIMS:
        raise ValueError("a run is KIND|PATH or KIND|PATH|key=value;...; got %r" % text)
    filters = {}
    if len(parts) == 3:
        for item in parts[2].split(";"):
            key, separator, value = item.partition("=")
            if not separator or key not in FILTER_KEYS:
                raise ValueError("unknown filter %r in %r" % (item, text))
            filters[key] = value
    return parts[0], parts[1], filters


def main(argv=None):
    parser = argparse.ArgumentParser(description="Tabulates printed SIMULATED quantities by seed.")
    parser.add_argument("--run", action="append", required=True, metavar="KIND|PATH[|key=value;...]")
    parser.add_argument("--output", required=True)
    parser.add_argument("--overwrite", action="store_true")
    arguments = parser.parse_args(argv)
    try:
        runs = [parse_run(text) for text in arguments.run]
    except ValueError as problem:
        print("refused\t%s" % problem)
        return 2
    if os.path.lexists(arguments.output) and not arguments.overwrite:
        print("refused\toutput exists; pass --overwrite to replace it\t%s" % arguments.output)
        return 3
    rows = []
    for kind, path, filters in runs:
        if os.path.getsize(path) > MAX_FILE_BYTES:
            print("refused\tfile above %d bytes\t%s" % (MAX_FILE_BYTES, path))
            return 2
        with open(path, encoding="utf-8", newline="") as handle:
            found = rows_of_text(kind, handle.read(), filters, os.path.basename(path))
        print("rows_read\t%s\t%s\t%d\tseeds\t%s" % (kind, os.path.basename(path), len(found), ",".join(sorted({row["seed"] for row in found}))))
        rows += found
    rows = sorted_rows(rows)
    with open(arguments.output, "w", encoding="utf-8", newline="") as handle:
        handle.write("\t".join(COLUMNS) + "\n")
        for row in rows:
            handle.write("\t".join(row[name] for name in COLUMNS) + "\n")
    print("rows_written\t%d" % len(rows))
    print("quantities\t%d" % len({(row["claim"], row["quantity"]) for row in rows}))
    print("written\t%s" % arguments.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
