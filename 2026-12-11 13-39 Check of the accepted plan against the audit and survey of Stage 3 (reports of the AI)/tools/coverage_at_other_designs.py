"""SIMULATED coverage of the 90% ranges for a stratum that was not sampled, at designs other than the one the plan's check program ran: the number of sampled strata and their standard errors are given on the command line. Every number this program prints comes from simulated data.

Written by the AI (Claude Fable 5.2) on 2026-12-11. It imports the simulation functions of the plan's own check program (`plan_check_4_reconciled_checks.py`, given by --check-program) and calls them unchanged; it re-implements none of them. It writes nothing.

Methods, per design and per true spread between strata (tau):
  adaptive  the rule frozen as G1-23: grid posterior with a half-normal prior on tau whose scale is --scale-mult times max(median standard error, DerSimonian-Laird tau) (function simulate_adaptive_grid_bayes_coverage)
  dl_z      mean plus or minus 1.6449 times sqrt(tau_DL^2 + variance of the mean)
  dl_t      the same with the 0.95 quantile of Student's t with (number of strata - 2) degrees of freedom: the interval of Higgins, Thompson and Spiegelhalter (2009)
The last column is the simulation's own standard error of the adaptive coverage, sqrt(c * (1 - c) / draws).

Usage:
  python -I -B coverage_at_other_designs.py --check-program P --design NAME=se1,se2,... [--design ...] [--taus 0.001,0.01,...] [--draws 10000] [--seed 20261210] [--scale-mult 5.0] [--grid-points 80]
A standard error list may use a repeat count: 0.0141x4,0.02,0.049x21
"""
import argparse
import importlib.util
import math
import sys

MAX_DRAWS = 200_000
MAX_STRATA_PER_DESIGN = 60


def parse_design(text):
    """'NAME=0.0141x4,0.02' -> ('NAME', [0.0141, 0.0141, 0.0141, 0.0141, 0.02]). Pure function."""
    if "=" not in text:
        raise ValueError(f"a design is NAME=se1,se2,...; got {text!r}")
    name, values = text.split("=", 1)
    out = []
    for piece in values.split(","):
        piece = piece.strip()
        if "x" in piece:
            value, count = piece.split("x", 1)
            out += [float(value)] * int(count)
        else:
            out.append(float(piece))
    if not name.strip() or not 3 <= len(out) <= MAX_STRATA_PER_DESIGN or any(value <= 0 for value in out):
        raise ValueError(f"a design needs a name and 3 to {MAX_STRATA_PER_DESIGN} positive standard errors; got {text!r}")
    return name.strip(), out


def load_check_program(path):
    """Imports the plan's check program from its path without running its main()."""
    spec = importlib.util.spec_from_file_location("plan_check_4_reconciled_checks", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def coverage_rows(check, name, standard_errors, taus, draws, seed, scale_mult, grid_points):
    """One row per tau: design, strata, tau, adaptive coverage, DL-z coverage, DL-t coverage, t quantile, Monte Carlo standard error of the adaptive coverage."""
    from scipy import stats
    strata = len(standard_errors)
    t_quantile = float(stats.t.ppf(0.95, strata - 2))
    rows = []
    for tau in taus:
        adaptive = check.simulate_adaptive_grid_bayes_coverage(standard_errors, tau, scale_mult, grid_points, draws, seed)["coverage_90"]
        dl = check.simulate_dl_unsampled_coverage(standard_errors, tau, (1.6449, t_quantile), draws, seed)["coverage"]
        rows.append((name, strata, tau, adaptive, dl[1.6449], dl[t_quantile], t_quantile, math.sqrt(adaptive * (1.0 - adaptive) / draws)))
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--check-program", required=True)
    parser.add_argument("--design", action="append", required=True)
    parser.add_argument("--taus", default="0.001,0.005,0.010,0.030,0.060,0.100,0.200")
    parser.add_argument("--draws", type=int, default=10_000)
    parser.add_argument("--seed", type=int, default=20261210)
    parser.add_argument("--scale-mult", type=float, default=5.0)
    parser.add_argument("--grid-points", type=int, default=80)
    args = parser.parse_args(argv)
    if not 1 <= args.draws <= MAX_DRAWS:
        print(f"refused\tdraws must lie between 1 and {MAX_DRAWS}")
        return 2
    try:
        designs = [parse_design(text) for text in args.design]
        taus = [float(piece) for piece in args.taus.split(",")]
    except ValueError as error:
        print(f"refused\t{error}")
        return 2
    check = load_check_program(args.check_program)
    print("SIMULATED\tdraws_per_cell\t%d\tseed\t%d\tprior_scale_multiplier\t%s" % (args.draws, args.seed, args.scale_mult))
    print("design\tsampled_strata\ttau\tcoverage_adaptive_G1_23\tcoverage_dl_z_1.6449\tcoverage_dl_t\tt_quantile\tmonte_carlo_se_of_adaptive")
    lowest = {}
    for name, standard_errors in designs:
        for row in coverage_rows(check, name, standard_errors, taus, args.draws, args.seed, args.scale_mult, args.grid_points):
            print("%s\t%d\t%.3f\t%.4f\t%.4f\t%.4f\t%.4f\t%.4f" % row)
            lowest[name] = min(lowest.get(name, 1.0), row[3])
    for name, value in lowest.items():
        print("lowest_adaptive_coverage\t%s\t%.4f" % (name, value))
    return 0


if __name__ == "__main__":
    sys.exit(main())
