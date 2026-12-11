"""Side calculations that sentences of the report of 2026-12-11 on the accepted data collection plan rest on (written by the AI, Claude Fable 5.2, main conversation).

Each subcommand prints one small table. Nothing is written to disk; an output is kept by redirecting it. Every number that comes from a random generator stands on a line that begins with the word SIMULATED. No subcommand prints a price or any other value of a company: `training-share` prints counts of companies only.

Subcommands
  periods                   months, buy months and back-to-back holding periods of calendar windows, per horizon
  detectable-gain           smallest gain (in spreads between companies) that a one-sided test finds with a given probability, per number of companies
  bh-harmonic-bound         upper bound of the false-discovery rate of the Benjamini-Hochberg step when nothing is assumed about dependence between the tests
  bh-float-ties             how often a comparison in double precision gets the exact tie "p-value equals threshold" of the Benjamini-Hochberg step wrong
  winner-rule-simulation    how often the pipeline's winner rule names a cheaper model that is truly worse (SIMULATED data)
  winner-rule-company-sets  the pipeline's winner rule on candidates that were scored on different sets of companies (made-up numbers, labelled SIMULATED)
  training-share            training-side share per stratum of a split table, and optional counts of one column by side (counts of companies only)
  claims-inventory          counts of the claim tables: rows, distinct claims, by class, by way of checking

The functions that compute are pure: they take values and return values. Reading files, importing the pipeline and printing happen in the `run_...` functions and in `main`.
"""

import argparse
import csv
import json
import math
import random
import sys
from collections import Counter
from fractions import Fraction
from statistics import NormalDist

WAYS_OF_CHECKING = ("program test", "arithmetic", "probability formula", "replay of the named program", "count from files or pages", "count of cases", "new simulation", "cannot be checked")


# ---------- calendar windows ----------

def months_in_window(first_month, last_month):
    """Number of calendar months from first_month to last_month, both included; months are texts like '2019-01'."""
    first_year, first_number = (int(part) for part in first_month.split("-"))
    last_year, last_number = (int(part) for part in last_month.split("-"))
    return (last_year - first_year) * 12 + (last_number - first_number) + 1


def periods_of_window(first_month, last_month, horizon_months):
    """Returns (months, buy months, back-to-back periods) of a window for one horizon.

    A buy month needs the month that lies horizon_months later inside the window, so there are max(0, months - horizon) buy months. Back-to-back periods are holding periods that follow each other without overlap: floor((months - 1) / horizon) when there is a buy month, else 0. This is the definition of check program 4 of the plan.
    """
    months = months_in_window(first_month, last_month)
    buy_months = max(0, months - horizon_months)
    back_to_back = (months - 1) // horizon_months if buy_months > 0 else 0
    return months, buy_months, back_to_back


# ---------- power ----------

def detectable_gain_normal(companies, alpha, power):
    """Smallest true gain, in spreads between companies, that a one-sided z-test at level alpha finds with probability `power` from `companies` independent companies: (z(1 - alpha) + z(power)) / sqrt(companies)."""
    return (NormalDist().inv_cdf(1.0 - alpha) + NormalDist().inv_cdf(power)) / math.sqrt(companies)


def detectable_gain_exact_t(companies, alpha, power):
    """The same quantity for the one-sided one-sample t-test (spread estimated from the same companies), found by root search on the noncentral t distribution."""
    from scipy import optimize, stats
    critical = stats.t.ppf(1.0 - alpha, companies - 1)
    return optimize.brentq(lambda gain: stats.nct.sf(critical, companies - 1, math.sqrt(companies) * gain) - power, 1e-6, 200.0)


# ---------- Benjamini-Hochberg ----------

def harmonic_number(tests):
    """1 + 1/2 + ... + 1/tests as an exact fraction."""
    return sum(Fraction(1, index) for index in range(1, tests + 1))


def bh_bound_under_arbitrary_dependence(level, tests):
    """Upper bound of the false-discovery rate of the Benjamini-Hochberg step run at `level` over `tests` tests when the tests may depend on each other in any way: level * (1 + 1/2 + ... + 1/tests), capped at 1 (Benjamini and Yekutieli, 2001, theorem 1.3, read backwards: their step at level q / sum(1/i) holds the rate at q)."""
    return min(1.0, level * float(harmonic_number(tests)))


def ranks_where_double_precision_breaks_the_tie(level_text, tests):
    """Ranks k for which the comparison k / D <= k * level / tests comes out False in double precision although both sides are the same number exactly.

    D = tests / level is the number of values a placebo p-value can take when the number of copies is tests / level - 1 (the plan's rule N_total >= 10 * m - 1 at level 0.10): the attainable p-values are j / D and the Benjamini-Hochberg threshold of rank k is k * level / tests = k / D. Returns None when tests / level is not a whole number.
    """
    denominator = Fraction(tests) / Fraction(level_text)
    if denominator.denominator != 1:
        return None
    whole = int(denominator)
    level = float(level_text)
    return [rank for rank in range(1, tests + 1) if not (rank / whole <= rank * level / tests)]


# ---------- winner rule ----------

def closed_form_share_cheaper_wins(delta, band=0.67448975):
    """P(the cheaper model is named winner) when it is truly worse by `delta` standard errors of the paired difference and two candidates are compared: it wins when its estimated difference to the dearer model is above -band standard errors, so the probability is Phi(band - delta) (the standard error taken as known)."""
    return NormalDist().cdf(band - delta)


def share_cheaper_wins(select_winner, delta, companies, datasets, seed):
    """SIMULATED. Share of `datasets` made-up datasets in which `select_winner` names the cheaper model.

    In each dataset every one of `companies` companies gets a score of the dearer model drawn from Normal(-1.0, 0.3) and a score of the cheaper model that is the dearer model's score plus Normal(-delta / sqrt(companies), 1): the paired difference then has standard error 1 / sqrt(companies), and the cheaper model is truly worse by `delta` of those standard errors. Every company has draw probability 0.1. One dataset is held in memory at a time.
    """
    generator = random.Random(seed)
    company_ids = ["c%03d" % index for index in range(companies)]
    draw_probability = {company: 0.1 for company in company_ids}
    wins = 0
    for _ in range(datasets):
        dear_scores = {company: generator.gauss(-1.0, 0.3) for company in company_ids}
        cheap_scores = {company: dear_scores[company] + generator.gauss(-delta / math.sqrt(companies), 1.0) for company in company_ids}
        candidates = [{"model_id": "dear", "cost_rank": 2, "company_means": dear_scores}, {"model_id": "cheap", "cost_rank": 1, "company_means": cheap_scores}]
        wins += select_winner(candidates, draw_probability)["winner_model_id"] == "cheap"
    return wins / datasets


def built_in_company_set_cases():
    """Two made-up cases (SIMULATED numbers) in which the two candidates were scored on different sets of companies."""
    return [
        {"label": "one shared company (c); B has three easy companies of its own", "draw_probability": 0.1, "candidates": [
            {"model_id": "A_dear", "cost_rank": 2, "company_means": {"a": -1.0, "b": -1.1, "c": -0.9}},
            {"model_id": "B_cheap", "cost_rank": 1, "company_means": {"c": -3.0, "d": -0.2, "e": -0.3, "f": -0.1}}]},
        {"label": "two shared companies (c, d), on which B is worse; B has four easy companies of its own", "draw_probability": 0.1, "candidates": [
            {"model_id": "A_dear", "cost_rank": 2, "company_means": {"a": -1.0, "b": -1.1, "c": -0.9, "d": -1.0}},
            {"model_id": "B_cheap", "cost_rank": 1, "company_means": {"c": -1.5, "d": -1.7, "e": -0.1, "f": -0.1, "g": -0.1, "h": -0.1}}]},
    ]


def describe_company_set_case(select_winner, case):
    """Lines of text that say what `select_winner` does with one case: the sizes of the company sets, then the winner and the ladder, or the error it raised."""
    candidates = case["candidates"]
    company_sets = [set(candidate["company_means"]) for candidate in candidates]
    shared = sorted(set.intersection(*company_sets))
    union = sorted(set.union(*company_sets))
    draw_probability = {company: case["draw_probability"] for company in union}
    lines = ["SIMULATED case: %s" % case["label"], "  companies per candidate: %s | shared by all: %d" % (", ".join("%s %d" % (candidate["model_id"], len(candidate["company_means"])) for candidate in candidates), len(shared))]
    if shared:
        lines.append("  mean score on the shared companies only: " + " | ".join("%s %.4f" % (candidate["model_id"], sum(candidate["company_means"][company] for company in shared) / len(shared)) for candidate in candidates))
    try:
        result = select_winner(candidates, draw_probability)
    except Exception as error:  # the report needs to know that it raised, and what
        lines.append("  the rule raised %s: %s" % (type(error).__name__, error))
        return lines
    lines.append("  no error raised | winner: %s | strictly highest score: %s" % (result["winner_model_id"], result["diagnostic_strictly_highest_model_id"]))
    for row in result["ladder_table"]:
        lines.append("    %s | score on its own companies %.4f | paired difference to the best on the shared companies %.4f | paired standard error %.4f | inside the band: %s" % (row["model_id"], row["ipw_score"], row["paired_diff_vs_best"], row["paired_se"], row["inside_50pct_tie_band"]))
    return lines


def load_pipeline_winner_rule(pipeline_dir):
    """Imports `core.scoring.select_winner_cheapest_within_50pct_bound` from the pipeline folder. Run Python with -B so that the import writes no cache folder there."""
    sys.path.insert(0, pipeline_dir)
    from core import scoring
    return scoring.select_winner_cheapest_within_50pct_bound


# ---------- split table ----------

def training_share_by_stratum(rows, stratum_column, side_column, training_value):
    """Returns {stratum: (companies, training-side companies)} from an iterable of row dictionaries. Only counts are kept."""
    companies, training = Counter(), Counter()
    for row in rows:
        companies[row[stratum_column]] += 1
        training[row[stratum_column]] += row[side_column] == training_value
    return {stratum: (companies[stratum], training[stratum]) for stratum in companies}


def summary_of_training_shares(counts, test_share_text):
    """Returns a dictionary with the smallest and largest training share over strata, the largest relative difference between the weights N_h/n_h and R_h/n_h that follows from them, and the number of strata in which test_share * N_h is a whole number."""
    shares = sorted((training / companies, stratum, companies, training) for stratum, (companies, training) in counts.items())
    test_share = Fraction(test_share_text)
    return {
        "strata": len(shares),
        "smallest": shares[0],
        "largest": shares[-1],
        "largest_relative_difference_of_the_two_weights_percent": 100.0 * (shares[-1][0] / shares[0][0] - 1.0),
        "strata_where_test_share_times_size_is_whole": sum(1 for companies, _ in counts.values() if (test_share * companies).denominator == 1),
    }


# ---------- claim tables ----------

def way_of_checking(text):
    """The way of checking that a cell of the column `how_to_check` begins with, or 'other: ...'."""
    cleaned = text.strip().lower()
    for way in WAYS_OF_CHECKING:
        if cleaned.startswith(way):
            return way
    return "other: " + text[:40]


def counts_of_claims(rows):
    """Counts over the rows of the claim tables. A row whose cell `repeats_id` is filled repeats an earlier claim and is not a distinct claim."""
    distinct = [row for row in rows if not row["repeats_id"].strip()]
    return {
        "rows": len(rows),
        "repeating_rows": len(rows) - len(distinct),
        "distinct_claims": len(distinct),
        "by_class": Counter(row["class"] for row in distinct),
        "by_way": Counter(way_of_checking(row["how_to_check"]) for row in distinct),
        "by_class_and_way": Counter((row["class"], way_of_checking(row["how_to_check"])) for row in distinct),
    }


def headings_of_document(lines, prefix):
    """Returns [(line number, heading text)] for the lines of a document that begin with `prefix` (for example '## '); line numbers count from 1."""
    return [(number, line[len(prefix):].strip()) for number, line in enumerate(lines, 1) if line.startswith(prefix)]


def section_of_line(headings, line_number):
    """The text of the last heading at or before line_number, or 'before the first heading'."""
    title = "before the first heading"
    for number, text in headings:
        if number > line_number:
            break
        title = text
    return title


def distinct_claims_per_section(rows, headings):
    """Returns {section title: Counter of classes} over the distinct claims; a claim belongs to the section that holds the first line number in its cell `line`."""
    result = {}
    for row in rows:
        if row["repeats_id"].strip():
            continue
        digits = "".join(character if character.isdigit() else " " for character in row["line"]).split()
        title = section_of_line(headings, int(digits[0])) if digits else "no line number"
        result.setdefault(title, Counter())[row["class"]] += 1
    return result


# ---------- reading and printing ----------

def numbers_from_list(text, kind):
    return [kind(part) for part in text.split(",") if part.strip()]


def run_periods(arguments):
    horizons = numbers_from_list(arguments.horizons, int)
    print("window\tfirst_month\tlast_month\tmonths\t" + "\t".join("h=%d: buy_months (back_to_back_periods)" % horizon for horizon in horizons))
    for item in arguments.window:
        label, _, span = item.partition("=")
        first_month, _, last_month = span.partition("..")
        cells = []
        for horizon in horizons:
            months, buy_months, back_to_back = periods_of_window(first_month, last_month, horizon)
            cells.append("%d (%d)" % (buy_months, back_to_back))
        print("\t".join([label, first_month, last_month, str(months)] + cells))


def run_detectable_gain(arguments):
    print("one-sided test at level %s, probability of finding the gain %s; the gain is in spreads between companies (standard deviations of the per-company gains)" % (arguments.alpha, arguments.power))
    print("companies\tnormal_formula\texact_t_test")
    for companies in numbers_from_list(arguments.companies, int):
        print("%d\t%.4f\t%.4f" % (companies, detectable_gain_normal(companies, arguments.alpha, arguments.power), detectable_gain_exact_t(companies, arguments.alpha, arguments.power)))


def run_bh_harmonic_bound(arguments):
    print("tests_m\tsum_of_1_over_i\tupper_bound_of_the_false_discovery_rate_at_level_%s_under_arbitrary_dependence" % arguments.level)
    for tests in numbers_from_list(arguments.tests, int):
        print("%d\t%.4f\t%.4f" % (tests, float(harmonic_number(tests)), bh_bound_under_arbitrary_dependence(float(arguments.level), tests)))


def run_bh_float_ties(arguments):
    level_fraction, level_float = Fraction(arguments.level), float(arguments.level)
    rank_one_failures = [tests for tests in range(1, arguments.max_tests_rank_one + 1) if (Fraction(tests) / level_fraction).denominator == 1 and not (1 / int(Fraction(tests) / level_fraction) <= 1 * level_float / tests)]
    print("level %s | numbers of tests m from 1 to %d for which rank 1 fails in double precision: %d" % (arguments.level, arguments.max_tests_rank_one, len(rank_one_failures)))
    print("tests_m\tranks\tranks_where_the_exact_tie_is_judged_False_in_double_precision\tfirst_such_ranks")
    pairs = failures = 0
    for tests in numbers_from_list(arguments.tests, int):
        ranks = ranks_where_double_precision_breaks_the_tie(arguments.level, tests)
        if ranks is None:
            print("%d\t%d\tnot applicable: tests / level is not a whole number\t" % (tests, tests))
            continue
        pairs += tests
        failures += len(ranks)
        print("%d\t%d\t%d\t%s" % (tests, tests, len(ranks), ", ".join(str(rank) for rank in ranks[:5])))
    print("all listed m together: %d of %d pairs (m, rank) fail" % (failures, pairs))


def run_winner_rule_simulation(arguments):
    select_winner = load_pipeline_winner_rule(arguments.pipeline_dir)
    print("SIMULATED\tdatasets %d\tcompanies per dataset %d\tseed %d\trule: the pipeline's core.scoring.select_winner_cheapest_within_50pct_bound" % (arguments.datasets, arguments.companies, arguments.seed))
    print("SIMULATED columns:\ttrue_disadvantage_of_the_cheaper_model_in_standard_errors_of_the_paired_difference\tshare_of_datasets_in_which_the_cheaper_model_is_named_winner\tclosed_form_Phi(0.6745_minus_disadvantage)")
    for delta in numbers_from_list(arguments.deltas, float):
        print("SIMULATED\t%.1f\t%.4f\t%.4f" % (delta, share_cheaper_wins(select_winner, delta, arguments.companies, arguments.datasets, arguments.seed), closed_form_share_cheaper_wins(delta)))


def run_winner_rule_company_sets(arguments):
    select_winner = load_pipeline_winner_rule(arguments.pipeline_dir)
    if arguments.cases:
        with open(arguments.cases, encoding="utf-8") as handle:
            cases = json.load(handle)
    else:
        cases = built_in_company_set_cases()
    for case in cases:
        print("\n".join(describe_company_set_case(select_winner, case)))


def run_training_share(arguments):
    with open(arguments.entity_master, encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        flag_counts = Counter()
        def rows():
            for row in reader:
                if arguments.count_column:
                    flag_counts[(row[arguments.count_column], row[arguments.side_column])] += 1
                yield row
        counts = training_share_by_stratum(rows(), arguments.stratum_column, arguments.side_column, arguments.training_value)
    summary = summary_of_training_shares(counts, arguments.test_share)
    print("companies %d | training-side companies %d | strata %d" % (sum(companies for companies, _ in counts.values()), sum(training for _, training in counts.values()), summary["strata"]))
    print("smallest training share %.6f (stratum of %d companies, %d on the training side) | largest %.6f (stratum of %d companies, %d on the training side)" % (summary["smallest"][0], summary["smallest"][2], summary["smallest"][3], summary["largest"][0], summary["largest"][2], summary["largest"][3]))
    print("largest relative difference between the weights N_h/n_h and R_h/n_h across strata: %.4f percent" % summary["largest_relative_difference_of_the_two_weights_percent"])
    print("strata in which %s times the stratum size is a whole number: %d of %d" % (arguments.test_share, summary["strata_where_test_share_times_size_is_whole"], summary["strata"]))
    if arguments.count_column:
        print("companies by %s and side:" % arguments.count_column)
        for (value, side), number in sorted(flag_counts.items()):
            print("  %s | %s | %d" % (value, side, number))


def run_claims_inventory(arguments):
    rows = []
    for path in arguments.table:
        with open(path, encoding="utf-8", newline="") as handle:
            rows.extend(csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE))
    counts = counts_of_claims(rows)
    print("rows %d | rows that repeat an earlier claim %d | distinct claims %d" % (counts["rows"], counts["repeating_rows"], counts["distinct_claims"]))
    print("distinct claims by class: " + "; ".join("%s %d" % item for item in counts["by_class"].most_common()))
    print("distinct claims by way of checking: " + "; ".join("%s %d" % item for item in counts["by_way"].most_common()))
    print("class\tway_of_checking\tdistinct_claims")
    for (claim_class, way), number in sorted(counts["by_class_and_way"].items(), key=lambda item: (item[0][0], -item[1])):
        print("%s\t%s\t%d" % (claim_class, way, number))
    if arguments.document:
        with open(arguments.document, encoding="utf-8") as handle:
            headings = headings_of_document(handle.read().split("\n"), arguments.heading_prefix)
        per_section = distinct_claims_per_section(rows, headings)
        classes = [name for name, _ in counts["by_class"].most_common()]
        print("section_of_the_document\tfirst_line\tdistinct_claims\t" + "\t".join(classes))
        first_lines = {text: number for number, text in reversed(headings)}
        for title in sorted(per_section, key=lambda text: first_lines.get(text, 0)):
            print("%s\t%s\t%d\t%s" % (title, first_lines.get(title, ""), sum(per_section[title].values()), "\t".join(str(per_section[title][name]) for name in classes)))


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)

    periods = commands.add_parser("periods")
    periods.add_argument("--window", action="append", required=True, help="LABEL=YYYY-MM..YYYY-MM; may be repeated")
    periods.add_argument("--horizons", default="1,12,36,60")
    periods.set_defaults(run=run_periods)

    gain = commands.add_parser("detectable-gain")
    gain.add_argument("--companies", required=True, help="numbers of companies, separated by commas")
    gain.add_argument("--alpha", type=float, default=0.05)
    gain.add_argument("--power", type=float, default=0.80)
    gain.set_defaults(run=run_detectable_gain)

    harmonic = commands.add_parser("bh-harmonic-bound")
    harmonic.add_argument("--tests", required=True)
    harmonic.add_argument("--level", default="0.10")
    harmonic.set_defaults(run=run_bh_harmonic_bound)

    ties = commands.add_parser("bh-float-ties")
    ties.add_argument("--tests", required=True)
    ties.add_argument("--level", default="0.10")
    ties.add_argument("--max-tests-rank-one", type=int, default=3000)
    ties.set_defaults(run=run_bh_float_ties)

    simulation = commands.add_parser("winner-rule-simulation")
    simulation.add_argument("--pipeline-dir", required=True)
    simulation.add_argument("--companies", type=int, default=200)
    simulation.add_argument("--datasets", type=int, default=4000)
    simulation.add_argument("--seed", type=int, default=20261211)
    simulation.add_argument("--deltas", default="0,0.5,1,2,3")
    simulation.set_defaults(run=run_winner_rule_simulation)

    sets = commands.add_parser("winner-rule-company-sets")
    sets.add_argument("--pipeline-dir", required=True)
    sets.add_argument("--cases", help="JSON file with a list of cases {label, draw_probability, candidates}; without it two built-in made-up cases are used")
    sets.set_defaults(run=run_winner_rule_company_sets)

    share = commands.add_parser("training-share")
    share.add_argument("--entity-master", required=True)
    share.add_argument("--stratum-column", default="sampling_stratum_id")
    share.add_argument("--side-column", default="side")
    share.add_argument("--training-value", default="train_company")
    share.add_argument("--test-share", default="0.2")
    share.add_argument("--count-column", help="a column whose values are counted by side")
    share.set_defaults(run=run_training_share)

    claims = commands.add_parser("claims-inventory")
    claims.add_argument("--table", action="append", required=True)
    claims.add_argument("--document", help="the document the claims were taken from; with it the distinct claims are also counted per section")
    claims.add_argument("--heading-prefix", default="## ")
    claims.set_defaults(run=run_claims_inventory)
    return parser


def main(argv=None):
    arguments = build_parser().parse_args(argv)
    arguments.run(arguments)
    return 0


if __name__ == "__main__":
    sys.exit(main())
