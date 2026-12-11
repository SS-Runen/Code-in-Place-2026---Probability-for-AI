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
  paired-numbers            the numbers of chosen lines of two text outputs, pair by pair: difference, ratio and, for shares of independent trials, the difference in standard errors
  floor-precision-brackets  the true share of no-information measures above a noise floor estimated from N placebo copies, without simulation: closed-form brackets (Beta distributions of sorted values) and the value for normal gains by numerical integration; optionally compared with the printed lines of part A of plan_check_2a

The functions that compute are pure: they take values and return values. Reading files, importing the pipeline and printing happen in the `run_...` functions and in `main`.
"""

import argparse
import csv
import json
import math
import os
import random
import re
import sys
from collections import Counter
from decimal import Decimal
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


# ---------- numbers of two text outputs, pair by pair ----------

NUMBER_IN_TEXT = re.compile(r"(?<![\w.])[+\-−]?\d+(?:,\d{3})*(?:\.\d+)?(?!\w)(?!\.\d)(?!,\d{3}(?!\d))")


def numbers_of_line(text):
    """The numbers that one line of text prints, in order, each as (the number as printed, its value as a Decimal).

    A number is digits with an optional sign directly before them, optional groups of three digits after commas and optional decimals. It touches no letter, digit, underscore or dot on its left and no letter, digit or underscore on its right, and it is never a piece of a longer run of digits, dots and commas that fails this rule: '95th', '2.5th', 'h12' and the version number '1.2.3' hold no number, '12-bin' holds 12, '2,000' is two thousand, and '0,0.5,1' holds 0, 0.5 and 1."""
    found = []
    for match in NUMBER_IN_TEXT.finditer(text):
        printed = match.group(0)
        found.append((printed, Decimal(printed.replace(",", "").replace("−", "-"))))
    return found


def skeleton_of_line(text):
    """The line with every number replaced by '#'. Two lines with the same skeleton print the same words around their numbers."""
    return NUMBER_IN_TEXT.sub("#", text)


def ranges_from_text(ranges_text):
    """The 1-based inclusive line ranges of a text like '5-10' or '5-7,11-13' as a list of (first, last), ascending and without overlap; a single number is a range of one line."""
    ranges = []
    for part in ranges_text.split(","):
        first_text, _, last_text = part.strip().partition("-")
        first, last = int(first_text), int(last_text or first_text)
        if first < 1 or last < first or (ranges and first <= ranges[-1][1]):
            raise ValueError("line ranges %r must be of the form FIRST-LAST with 1 <= FIRST <= LAST, ascending and without overlap" % ranges_text)
        ranges.append((first, last))
    return ranges


def standard_error_of_the_difference_of_two_shares(first_share, first_trials, second_share, second_trials):
    """Standard error of the difference of two independent shares, each a count of successes divided by its number of independent trials."""
    for share in (first_share, second_share):
        if not 0.0 <= share <= 1.0:
            raise ValueError("%r is not a share between 0 and 1" % share)
    return math.sqrt(first_share * (1.0 - first_share) / first_trials + second_share * (1.0 - second_share) / second_trials)


def paired_number_rows(first_lines, second_lines, share_positions=(), first_trials=None, second_trials=None):
    """One row per pair of numbers that stand at the same position in corresponding lines of two texts.

    first_lines and second_lines are lists of (line number, text) of equal length. A row is a dict with: the two line numbers; the position of the number in its line, counted from 1; the two numbers as printed; the difference second minus first, exact, as a Decimal; the ratio second / first (None when the first is 0); whether the two lines have the same skeleton; and, for the positions named in share_positions, the standard error of the difference of two shares with first_trials and second_trials independent trials, and the difference divided by it (None when that standard error is 0). A pair of lines with different counts of numbers gives one row with position 0 that holds the two counts in place of the numbers."""
    if len(first_lines) != len(second_lines):
        raise ValueError("the two texts give %d and %d lines; they must give the same number" % (len(first_lines), len(second_lines)))
    rows = []
    for (first_number, first_text), (second_number, second_text) in zip(first_lines, second_lines):
        first_numbers, second_numbers = numbers_of_line(first_text), numbers_of_line(second_text)
        same_words = skeleton_of_line(first_text) == skeleton_of_line(second_text)
        if len(first_numbers) != len(second_numbers):
            rows.append({"first_line": first_number, "second_line": second_number, "position": 0, "first": "%d numbers" % len(first_numbers), "second": "%d numbers" % len(second_numbers), "difference": None, "ratio": None, "same_words": same_words, "standard_error": None, "difference_in_standard_errors": None})
            continue
        for position, ((first_printed, first_value), (second_printed, second_value)) in enumerate(zip(first_numbers, second_numbers), 1):
            row = {"first_line": first_number, "second_line": second_number, "position": position, "first": first_printed, "second": second_printed, "difference": second_value - first_value, "ratio": (float(second_value) / float(first_value)) if first_value != 0 else None, "same_words": same_words, "standard_error": None, "difference_in_standard_errors": None}
            if position in share_positions:
                error = standard_error_of_the_difference_of_two_shares(float(first_value), first_trials, float(second_value), second_trials)
                row["standard_error"] = error
                row["difference_in_standard_errors"] = (float(second_value - first_value) / error) if error > 0 else None
            rows.append(row)
    return rows


# ---------- a noise floor taken from N placebo copies: closed-form brackets ----------

def floor_exceedance_brackets(copies, quantile_text, lower_probability, upper_probability, simulated_floors=None):
    """Closed-form brackets for the true share of no-information measures that lie above an ESTIMATED noise floor, when the floor is the `quantile_text` quantile (a text like '0.95') of `copies` independent placebo gains with a continuous distribution, taken as numpy takes it by default: linear interpolation between two neighbouring sorted values.

    The derivation. Sort the N = copies gains. The position (N - 1) x quantile, counted from 0, lies between the sorted values of rank k and k + 1, counted from 1, where k = floor((N - 1) x quantile) + 1; the floor is (1 - g) x value of rank k + g x value of rank k + 1 with g = the fractional part of the position. The floor therefore lies between those two values, so the share above the floor lies between the share above the value of rank k + 1 and the share above the value of rank k. The share above the value of rank r of N independent draws has the distribution Beta(N - r + 1, r), whatever the continuous distribution of the gains. Hence, pointwise and so for every mean and every percentile: Beta(N - k, k + 1) <= share above the floor <= Beta(N - k + 1, k). With g = 0 the floor is the value of rank k itself and both ends are Beta(N - k + 1, k).

    Returns a dict: rank_below (k), weight_on_rank_above (g, a Fraction), mean_low and mean_high (the means (N - k) / (N + 1) and (N - k + 1) / (N + 1)), mean_first_order ((1 - g) x mean_high + g x mean_low: an approximation, not a bound), and for the two probabilities the pairs (low end, high end) of the percentile of the share: lower_percentile and upper_percentile. The position is computed with exact fractions, so a position that is a whole number is never missed through rounding. A quantile that has no sorted value to stand on (fewer than 1 copy, a quantile below 0 or above 1) raises ValueError.

    With simulated_floors = n the dict also holds three standard errors: those of the mean and of the two percentiles when they are estimated from n independent simulated floors, as a simulation like part A of plan_check_2a does. For the mean: the standard deviation of the share divided by sqrt(n). For a percentile at probability q: sqrt(q x (1 - q) / n) divided by the density of the share at that percentile (the large-sample formula for a sample quantile). Each is computed for both Beta distributions and the larger value is kept; this is an approximation, because the exact distribution of the share lies between the two and is not computed here."""
    from scipy import stats
    position = Fraction(quantile_text) * (copies - 1)
    whole = position.numerator // position.denominator
    weight = position - whole
    rank = whole + 1
    if not 1 <= rank <= copies or (weight > 0 and rank + 1 > copies):
        raise ValueError("the quantile %s of %d copies has no sorted value to stand on" % (quantile_text, copies))
    high = stats.beta(copies - rank + 1, rank)
    low = stats.beta(copies - rank, rank + 1) if weight > 0 else high
    mean_high = (copies - rank + 1) / (copies + 1)
    mean_low = (copies - rank) / (copies + 1) if weight > 0 else mean_high
    result = {
        "rank_below": rank,
        "weight_on_rank_above": weight,
        "mean_low": mean_low,
        "mean_high": mean_high,
        "mean_first_order": (1 - float(weight)) * mean_high + float(weight) * mean_low,
        "lower_percentile": (float(low.ppf(lower_probability)), float(high.ppf(lower_probability))),
        "upper_percentile": (float(low.ppf(upper_probability)), float(high.ppf(upper_probability))),
    }
    if simulated_floors is not None:
        if simulated_floors < 2:
            raise ValueError("the number of simulated floors must be at least 2")
        ends = (low, high)
        result["simulation_standard_error_of_the_mean"] = max(float(end.std()) for end in ends) / math.sqrt(simulated_floors)
        for name, probability in (("lower", lower_probability), ("upper", upper_probability)):
            result["simulation_standard_error_of_the_%s_percentile" % name] = max(math.sqrt(probability * (1 - probability) / simulated_floors) / float(end.pdf(end.ppf(probability))) for end in ends)
    return result


def probability_share_above_floor_at_most(copies, rank, weight, share):
    """For NORMAL placebo gains: the probability that the share of no-information measures above the estimated floor is at most `share`, when the floor is (1 - weight) x the sorted value of rank `rank` + weight x the sorted value of rank `rank` + 1 of `copies` independent gains (ranks counted from 1; 0 <= weight < 1). By one numerical integral; the answer is the same for normal gains of any mean and spread, because shifting and scaling all gains shifts and scales the floor with them.

    The derivation. Let c be the value above which a standard normal gain lies with probability `share`; the share above the floor is at most `share` exactly when the floor is at least c. Condition on the sorted value of rank k + 1 being y, and write p for the share above y; p has the density of Beta(N - k, k + 1). If y < c the floor is below c. If y >= c, the floor is at least c exactly when the sorted value of rank k is at least v = (c - weight x y) / (1 - weight); given y, that value is the largest of k independent gains that lie below y, so this has the probability 1 - (Phi(v) / Phi(y))^k with Phi the standard normal distribution function. Hence P = integral over p from 0 to `share` of density(p) x (1 - (Phi(v) / (1 - p))^k). For weight 0 the integral equals the distribution function of Beta(N - k + 1, k) at `share` (the tests compare the two).

    Not a closed form: scipy's adaptive integration is asked for an absolute error of 1e-13. With rank = copies (the floor is the largest value; weight must be 0) the closed form Beta(1, N) is returned."""
    from scipy import integrate, special, stats
    if not 1 <= rank <= copies or not 0.0 <= weight < 1.0 or (rank == copies and weight != 0.0):
        raise ValueError("rank %s with weight %s of %s copies is no floor between two sorted values" % (rank, weight, copies))
    if share <= 0.0:
        return 0.0
    if share >= 1.0:
        return 1.0
    if rank == copies:
        return float(stats.beta(1, copies).cdf(share))
    first, second = copies - rank, rank + 1
    threshold = -float(special.ndtri(share))
    log_normalisation = float(special.betaln(first, second))

    def integrand(p):
        p = max(p, 1e-300)
        value_of_rank_above = -float(special.ndtri(p))
        value_needed_below = (threshold - weight * value_of_rank_above) / (1.0 - weight)
        density = math.exp((first - 1) * math.log(p) + (second - 1) * math.log1p(-p) - log_normalisation)
        return density * -math.expm1(rank * (float(special.log_ndtr(value_needed_below)) - math.log1p(-p)))

    mode = (first - 1) / (first + second - 2)
    value, _ = integrate.quad(integrand, 0.0, share, limit=200, points=[mode] if 0.0 < mode < share else None, epsabs=1e-13, epsrel=1e-11)
    return min(1.0, max(0.0, float(value)))


def floor_exceedance_for_normal_gains(copies, quantile_text, lower_probability, upper_probability):
    """For NORMAL placebo gains: the mean and the two percentiles of the share of no-information measures above the estimated floor, by numerical integration of probability_share_above_floor_at_most (not a simulation and not a closed form). A percentile is the root of 'probability = q', searched between the two ends that floor_exceedance_brackets gives (the root lies there because the share lies between the two Beta-distributed shares); the mean is the integral of the probability that the share exceeds s over s from 0 to the point beyond which that probability is below 1e-13. Returns a dict with mean, lower_percentile and upper_percentile."""
    from scipy import integrate, optimize, stats
    brackets = floor_exceedance_brackets(copies, quantile_text, lower_probability, upper_probability)
    rank, weight = brackets["rank_below"], float(brackets["weight_on_rank_above"])

    def probability_at_most(share):
        return probability_share_above_floor_at_most(copies, rank, weight, share)

    result = {}
    for name, probability in (("lower_percentile", lower_probability), ("upper_percentile", upper_probability)):
        low, high = brackets[name]
        result[name] = low if high - low < 1e-15 else float(optimize.brentq(lambda share: probability_at_most(share) - probability, low, high, xtol=1e-13, rtol=1e-12))
    upper_limit = float(stats.beta(copies - rank + 1, rank).ppf(1.0 - 1e-13))
    mean, _ = integrate.quad(lambda share: 1.0 - probability_at_most(share), 0.0, upper_limit, limit=200, points=[brackets["mean_first_order"]], epsabs=1e-11, epsrel=1e-10)
    result["mean"] = float(mean)
    return result


def least_distance_outside(printed, low, high):
    """The least distance by which the value behind a printed number (a text with decimals, like '0.0544') lies outside the interval from low to high, given that the printed number is a rounding at its last printed decimal: 0.0 when a value inside the interval can round to the printed number. Pure function."""
    half_unit = 0.5 * 10.0 ** (-len(printed.partition(".")[2]))
    value = float(printed.replace("−", "-").replace(",", ""))
    return max(0.0, (low - half_unit) - value, value - (high + half_unit))


def printed_value_inside(printed, low, high):
    """Whether a number as printed can be the rounding of a value between low and high (least_distance_outside is 0). Pure function."""
    return least_distance_outside(printed, low, high) == 0.0


def floor_precision_rows(cases, quantile_text, lower_probability, upper_probability, simulated_floors=None):
    """Rows (dicts) that set, beside printed values, the closed-form bracket (any continuous distribution of the gains) and the value for normal gains by numerical integration; three rows per case: the mean of the share above the estimated floor and its percentiles at the two probabilities. A case is a tuple (copies, printed mean, printed lower percentile, printed upper percentile); a printed value is a text or None. Each row: copies, rank_below, weight_on_rank_above, quantity, low, high (the bracket), normal (the value for normal gains), printed, distance_outside (least_distance_outside of the bracket; None without a printed value), distance_from_normal (the least distance between the value behind the printed number and the value for normal gains, given the rounding of the printed number; None without a printed value), standard_error (None without simulated_floors) and distance_from_normal_in_standard_errors (None when either is missing). Pure function (floor_exceedance_brackets and floor_exceedance_for_normal_gains do the calculation)."""
    rows = []
    for copies, printed_mean, printed_lower, printed_upper in cases:
        brackets = floor_exceedance_brackets(copies, quantile_text, lower_probability, upper_probability, simulated_floors)
        normal = floor_exceedance_for_normal_gains(copies, quantile_text, lower_probability, upper_probability)
        for quantity, (low, high), normal_value, printed, error_name in (
            ("mean", (brackets["mean_low"], brackets["mean_high"]), normal["mean"], printed_mean, "simulation_standard_error_of_the_mean"),
            ("percentile at %s" % lower_probability, brackets["lower_percentile"], normal["lower_percentile"], printed_lower, "simulation_standard_error_of_the_lower_percentile"),
            ("percentile at %s" % upper_probability, brackets["upper_percentile"], normal["upper_percentile"], printed_upper, "simulation_standard_error_of_the_upper_percentile"),
        ):
            distance = None if printed is None else least_distance_outside(printed, low, high)
            distance_from_normal = None if printed is None else least_distance_outside(printed, normal_value, normal_value)
            standard_error = brackets.get(error_name)
            rows.append({
                "copies": copies, "rank_below": brackets["rank_below"], "weight_on_rank_above": brackets["weight_on_rank_above"], "quantity": quantity, "low": low, "high": high,
                "normal": normal_value, "printed": printed, "distance_outside": distance, "distance_from_normal": distance_from_normal, "standard_error": standard_error,
                "distance_from_normal_in_standard_errors": None if distance_from_normal is None or standard_error is None else distance_from_normal / standard_error,
            })
    return rows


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


def read_chosen_lines(path, ranges, max_line_characters):
    """The (line number, text) pairs of the given 1-based inclusive ranges of a text file. The file is read line by line and reading stops after the last line that is needed; a line longer than max_line_characters stops the program, so the memory used is bounded by the number of chosen lines times that length."""
    last_needed = max(last for _, last in ranges)
    kept = {}
    number = 0
    with open(path, encoding="utf-8") as handle:
        while number < last_needed:
            line = handle.readline(max_line_characters + 1)
            if not line:
                break
            if len(line) > max_line_characters and not line.endswith("\n"):
                raise SystemExit("paired-numbers: line %d of %s is longer than %d characters" % (number + 1, path, max_line_characters))
            number += 1
            if any(first <= number <= last for first, last in ranges):
                kept[number] = line.rstrip("\n")
    wanted = [line_number for first, last in ranges for line_number in range(first, last + 1)]
    missing = [line_number for line_number in wanted if line_number not in kept]
    if missing:
        raise SystemExit("paired-numbers: %s has no line %d (it ends at line %d)" % (path, missing[0], number))
    return [(line_number, kept[line_number]) for line_number in wanted]


def run_paired_numbers(arguments):
    share_positions = tuple(numbers_from_list(arguments.share_positions, int)) if arguments.share_positions else ()
    if share_positions and (arguments.trials_first is None or arguments.trials_second is None):
        raise SystemExit("paired-numbers: --share-positions needs --trials-first and --trials-second")
    first_lines = read_chosen_lines(arguments.first, ranges_from_text(arguments.first_lines), arguments.max_line_characters)
    second_lines = read_chosen_lines(arguments.second, ranges_from_text(arguments.second_lines), arguments.max_line_characters)
    rows = paired_number_rows(first_lines, second_lines, share_positions, arguments.trials_first, arguments.trials_second)
    print("paired numbers\tfirst: %s, lines %s\tsecond: %s, lines %s\tpositions in a line that are shares of independent trials: %s\ttrials behind such a share: first %s, second %s" % (os.path.basename(arguments.first), arguments.first_lines, os.path.basename(arguments.second), arguments.second_lines, arguments.share_positions or "none", arguments.trials_first, arguments.trials_second))
    print("first_line\tsecond_line\tposition_in_the_line\tfirst\tsecond\tsecond_minus_first\tsecond_divided_by_first\tsame_words_around_the_numbers\tstandard_error_of_the_difference_of_two_shares\tdifference_in_standard_errors")
    for row in rows:
        print("\t".join([
            str(row["first_line"]), str(row["second_line"]), str(row["position"]), row["first"], row["second"],
            "" if row["difference"] is None else format(row["difference"], "+f"),
            "" if row["ratio"] is None else "%.3f" % row["ratio"],
            "yes" if row["same_words"] else "no",
            "" if row["standard_error"] is None else "%.5f" % row["standard_error"],
            "" if row["difference_in_standard_errors"] is None else "%+.2f" % row["difference_in_standard_errors"],
        ]))
    pairs = [row for row in rows if row["position"] > 0]
    in_errors = [abs(row["difference_in_standard_errors"]) for row in pairs if row["difference_in_standard_errors"] is not None]
    print("pairs of numbers %d\tprinted identically %d\tpairs of lines whose counts of numbers differ %d\tpairs of lines whose words differ %d\tlargest absolute difference in standard errors among the shares %s" % (
        len(pairs), sum(1 for row in pairs if row["difference"] == 0), sum(1 for row in rows if row["position"] == 0),
        len({(row["first_line"], row["second_line"]) for row in rows if not row["same_words"]}),
        ("%.2f" % max(in_errors)) if in_errors else "none"))


def run_floor_precision_brackets(arguments):
    if bool(arguments.copies) == bool(arguments.part_a_output):
        raise SystemExit("floor-precision-brackets: give either --copies or --part-a-output with --lines")
    cases = []
    if arguments.part_a_output:
        if not arguments.lines:
            raise SystemExit("floor-precision-brackets: --part-a-output needs --lines")
        for line_number, text in read_chosen_lines(arguments.part_a_output, ranges_from_text(arguments.lines), arguments.max_line_characters):
            numbers = numbers_of_line(text)
            if len(numbers) < 4:
                raise SystemExit("floor-precision-brackets: line %d of %s holds %d numbers; a line of part A holds the number of copies, the mean and the two percentiles first" % (line_number, arguments.part_a_output, len(numbers)))
            cases.append((int(numbers[0][1]), numbers[1][0], numbers[2][0], numbers[3][0]))
    else:
        cases = [(copies, None, None, None) for copies in numbers_from_list(arguments.copies, int)]
    try:
        rows = floor_precision_rows(cases, arguments.quantile, arguments.lower, arguments.upper, arguments.simulated_floors)
    except ValueError as problem:
        raise SystemExit("floor-precision-brackets: %s" % problem)
    print("the true share of no-information measures above an ESTIMATED noise floor: its mean and two percentiles, not simulated\tthe floor is the %s quantile of N placebo gains by linear interpolation\tpercentiles of the share at %s and %s\tbracket: closed form (Beta distributions of sorted values), holds for every continuous distribution of the gains\tvalue for normal gains: by numerical integration\tprinted values: %s\tsimulated floors behind a printed value: %s" % (
        arguments.quantile, arguments.lower, arguments.upper,
        ("%s, lines %s (SIMULATED values of that program)" % (os.path.basename(arguments.part_a_output), arguments.lines)) if arguments.part_a_output else "none",
        arguments.simulated_floors if arguments.simulated_floors is not None else "not given"))
    print("copies_N\trank_below_k\tweight_on_rank_k_plus_1\tquantity_of_the_share_above_the_estimated_floor\tbracket_low_end\tbracket_high_end\tvalue_for_normal_gains\tvalue_for_normal_gains_in_percent_to_one_decimal\tprinted_value\tprinted_value_can_be_a_rounding_of_a_value_inside_the_bracket\tleast_distance_between_printed_value_and_value_for_normal_gains\tstandard_error_of_a_simulated_estimate\tthat_least_distance_in_standard_errors")
    for row in rows:
        print("\t".join([
            str(row["copies"]), str(row["rank_below"]), str(row["weight_on_rank_above"]), row["quantity"], "%.6f" % row["low"], "%.6f" % row["high"], "%.6f" % row["normal"], "%.1f" % (100.0 * row["normal"]),
            "" if row["printed"] is None else row["printed"],
            "" if row["distance_outside"] is None else ("yes" if row["distance_outside"] == 0.0 else "no"),
            "" if row["distance_from_normal"] is None else "%.6f" % row["distance_from_normal"],
            "" if row["standard_error"] is None else "%.6f" % row["standard_error"],
            "" if row["distance_from_normal_in_standard_errors"] is None else "%.2f" % row["distance_from_normal_in_standard_errors"],
        ]))
    compared = [row for row in rows if row["distance_outside"] is not None]
    if compared:
        in_errors = [row["distance_from_normal_in_standard_errors"] for row in compared if row["distance_from_normal_in_standard_errors"] is not None]
        print("printed values compared %d\tcan be a rounding of a value inside the bracket %d\tcan be a rounding of the value for normal gains %d\tlargest least distance from the value for normal gains in standard errors %s" % (len(compared), sum(1 for row in compared if row["distance_outside"] == 0.0), sum(1 for row in compared if row["distance_from_normal"] == 0.0), ("%.2f" % max(in_errors)) if in_errors else "not computed (no --simulated-floors)"))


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

    paired = commands.add_parser("paired-numbers")
    paired.add_argument("--first", required=True, help="a text file")
    paired.add_argument("--first-lines", required=True, help="1-based inclusive line ranges of the first file, for example 5-10 or 5-7,11-13")
    paired.add_argument("--second", required=True, help="a text file")
    paired.add_argument("--second-lines", required=True, help="line ranges of the second file; they must give as many lines as those of the first")
    paired.add_argument("--share-positions", help="positions (from 1) of the numbers in a line that are shares of independent trials, separated by commas")
    paired.add_argument("--trials-first", type=int, help="number of independent trials behind each share of the first file")
    paired.add_argument("--trials-second", type=int, help="number of independent trials behind each share of the second file")
    paired.add_argument("--max-line-characters", type=int, default=100000)
    paired.set_defaults(run=run_paired_numbers)

    brackets = commands.add_parser("floor-precision-brackets")
    brackets.add_argument("--copies", help="numbers of placebo copies, separated by commas")
    brackets.add_argument("--part-a-output", help="instead of --copies: a saved output whose chosen lines are lines of part A of plan_check_2a (number of copies, mean, lower percentile, upper percentile); the printed values are then compared with the brackets")
    brackets.add_argument("--lines", help="line ranges of --part-a-output, for example 2-4")
    brackets.add_argument("--quantile", default="0.95", help="the quantile that defines the floor, as a decimal text")
    brackets.add_argument("--lower", type=float, default=0.025)
    brackets.add_argument("--upper", type=float, default=0.975)
    brackets.add_argument("--simulated-floors", type=int, help="the number of independent simulated floors behind each printed value (part A of plan_check_2a: 10 batches x 2,000 rows = 20000); adds the standard error of such a simulated estimate and the distance of a printed value from the bracket in standard errors")
    brackets.add_argument("--max-line-characters", type=int, default=100000)
    brackets.set_defaults(run=run_floor_precision_brackets)
    return parser


def main(argv=None):
    arguments = build_parser().parse_args(argv)
    arguments.run(arguments)
    return 0


if __name__ == "__main__":
    sys.exit(main())
