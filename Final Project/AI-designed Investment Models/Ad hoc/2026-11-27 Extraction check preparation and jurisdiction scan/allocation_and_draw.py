#!/usr/bin/env python3
"""Allocation and draw for a sampled correctness check of the extracted company values. A dry run unless told to write.

Written by a helper agent (Claude Fable 5.2, effort max) on 2026-11-27; revised the same day after the addendum to
the fact sheet (version boundaries inside the spot-check run, processing order, use of a value for the research
goal). It belongs to the proposal "sampling design for the correctness check (by a helper agent, Fable 5.2).md" in
the same folder. Nothing in it is decided: the student decides the sample sizes, the seed text, the side of the
master split and every option below.

WHAT IT READS (every file is opened for reading only)
  --frame            "sampling frame - units.tsv" (default: beside this program): one row per extracted value with
                     the columns unit_id, product, company, item, item_group, version_or_method, status,
                     currency_group, report_form, size_bucket, country_group, industry_division, side, period_bucket.
  --features         "company features.tsv" (beside this program): one row per company; columns used: in_text_path,
                     in_run, spot_check_line, producing_launch_time, text_date_filed, moved_aside_for_form,
                     country_in_company_list, country_on_cover_page, last_quarter.
  --prompt-versions  "spot-check prompt versions by line.tsv" (beside this program): the lines of the order file
                     that each prompt version of the agent spot checks was launched for.
  --economy          "economic data on disk by country.tsv" (beside this program): the tier of economic data on disk
                     per address country.
  --ticker-key       "Processed data/Ticker to company key/key.tsv" of the variant (two folders up): a company has a
                     price symbol when its number stands in the column company_number.
  --strata-counts    optional, "sampling frame - strata counts.tsv": compared with the counts made here.
  --texts-written    optional, the table "texts written.tsv" of the run on the remaining reports (columns cik, rows,
                     characters): only for the lines on the length of the texts to read.

WHAT IT PRINTS (labels and data only; the explanations are in the design document)
  Counts of values and companies per product and feature; the prompt versions and rule epochs of the spot checks; the
  lines that were made before a ruling now in force; what can serve the research goal (price symbol, economy tier,
  last report, measure fed); the strata of the text path (companies) and of the tagged path (values) with the cells
  that were merged; the allocation for the chosen option, side and set-up; the planning figures (expected lines,
  design effect, effective size, half-width of a 95% Clopper-Pearson interval at error rates of 1%, 2%, 5% and 10%,
  the upper bound if no error is found, the smallest difference between versions that can be detected); the length
  of the texts to read; a summary of the run (--summary-only prints the settings and the summary alone). With
  --simulate-coverage a coverage test of the proposed interval on SIMULATED errors (every such line says
  "simulated"). With --known-counts the exact intervals of counts given on the command line. With --icc-companies
  the intra-cluster correlation of a list of error counts. With --usd-per-read or --seconds-per-read the reads of
  the text path times a figure given on the command line. With --self-test it tests its own pure functions
  (--plant-error makes one test fail on purpose).

WHAT IT WRITES
  Nothing, unless BOTH --seed-text and --write-sample PATH are given and PATH does not exist. Then it writes one
  table: provenance lines that begin with "# ", a header line, and one row per sampled value (text path: every value
  of the three text products of each sampled company; tagged path: each sampled value). The file is created with
  exclusive creation: an existing file is never replaced, and no other file is touched. --verify-sample PATH writes
  nothing: it builds the same table again and compares it with PATH.

WHAT IT DOES NOT DO
  It fetches nothing and starts no agent. It reads no report, no answer of any reader and no outcome of any check, so
  no result can influence the draw. It uses no random generator and no clock for the draw: the order inside a stratum
  is the ascending SHA-256 of "<seed text>|<draw name>|<stratum>|<unit>", as in General tools/split_tool.py of the
  variant, so the same inputs give the same file byte for byte. A dry run never uses the seed text and never shows
  which units a seed would draw. It does not estimate error rates from check results (the functions estimate_rate
  and rate_interval are here for the coverage test and can be imported by a later program). It changes no file.

CHOICES THAT ARE THE STUDENT'S (each is an option of the command line; the consequences are in the design document)
  --side                training, test or pooled (no default).
  --option A|B|C        or --text-reads and --tagged-reads: how many report texts are drawn at random and how many
                        tagged filings are fetched and read. Strata that are read whole come on top of the text reads.
  --agent-strata        how the spot-check run is cut: versions (4), epochs (6 rule epochs) or prompts (15 prompt versions).
  --order-breaks        lines of the order file after which a new stratum of an agent group begins.
  --goal                ignore (use for the research goal only reported), strata (the price symbol cuts the strata of
                        both paths), whole (as strata, and the text-path companies with a price symbol are read whole),
                        eligible (only companies with a price symbol are in the frame).
  --symbol-weight, --read-whole-up-to, --pattern-only-reads, --min-stratum-companies, --power, --rho.
  The settings that apply when a flag is left out (epochs, whole, 8, 12, 0.5, 0.1) are the set-up that the design
  document uses for its tables. They are no decision.

Memory: the frame is read as a stream, twice at most; per company a few counters and a few labels are kept (17,583
companies in the frame of 2026-11-27, 21,317 in the features); the draw keeps at most the sample itself (bounded
heaps). MAX_ROWS bounds every table read.

Run (dry run):  python -I -B allocation_and_draw.py --side training --option B
Draw:           python -I -B allocation_and_draw.py --side training --option B --seed-text "<the student's text>" --write-sample "<new path>"
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import heapq
import math
import os
import random
import statistics
import sys

csv.field_size_limit(10_000_000)

MAX_ROWS = 2_000_000  # bound on the rows read from any table (the frame of 2026-11-27 has 160,163 rows)
MAX_SIMULATION_REPETITIONS = 20_000
MAX_CONTINUED_FRACTION_STEPS = 20_000
TEXT_PRODUCTS = ("agent_spot_check", "program_accepted", "pattern_reader")
TAGGED_PRODUCT = "tagged_profit"
SIDES = ("training", "test")
ERROR_RATES = (0.01, 0.02, 0.05, 0.10)
BASE_RATES_FOR_DIFFERENCES = (0.02, 0.05, 0.10)
ALPHA = 0.05
POWER = 0.80
RHO_VALUES_SHOWN = (0.0, 0.1, 0.3)
LONG_TEXT_ROWS = 9000  # the model-selection test of the project left out reports above this many text rows
OPTIONS = {"A": (60, 60), "B": (160, 150), "C": (400, 300)}  # on the TRAINING side: (report texts drawn at random, tagged filings); other sides are scaled; strata read whole come on top
TAGGED_FLOOR = 4  # least number of values per tagged stratum (or the whole stratum if it is smaller); halved when a stratum is cut in two by the price symbol
TEXT_FLOOR = 2  # least number of companies per text stratum (needed to estimate a variance)
FRAME_COLUMNS = ("unit_id", "product", "company", "item", "item_group", "version_or_method", "status", "currency_group", "report_form", "size_bucket", "country_group", "industry_division", "side", "period_bucket")
# The first eleven definitions are those of sampling_frame.py (STRATA), so that the counts can be compared with its file.
COUNT_DEFINITIONS = {
    "product x version_or_method": ("product", "version_or_method"),
    "product x item": ("product", "item"),
    "product x status": ("product", "status"),
    "product x currency_group": ("product", "currency_group"),
    "product x report_form": ("product", "report_form"),
    "product x size_bucket": ("product", "size_bucket"),
    "product x country_group": ("product", "country_group"),
    "product x side": ("product", "side"),
    "product x period_bucket": ("product", "period_bucket"),
    "agent: version x item x status": ("product", "version_or_method", "item", "status"),
    "proposed: product x version_or_method x item_group x country_group": ("product", "version_or_method", "item_group", "country_group"),
    "product x item_group": ("product", "item_group"),
    "product x industry_division": ("product", "industry_division"),
    "product x currency class": ("product", "currency class"),
    "product x measure fed": ("product", "measure fed"),
}
DEFINITIONS_OF_THE_COUNTS_FILE = 11
KINDS = ("agent", "accepted only", "pattern only, in run", "pattern only, sample report")
MAIN_PRODUCT = {"agent": "agent_spot_check", "accepted only": "program_accepted", "pattern only, in run": "pattern_reader", "pattern only, sample report": "pattern_reader"}
FORM_LABELS = ("10-K", "10-Q", "10-K or 10-Q", "20-F or 40-F", "all forms")
UNIT_DOMAINS = {"agent_spot_check": ("status", "item_group", "measure fed", "currency_group", "period_bucket"),
                "program_accepted": ("version_or_method", "item_group", "measure fed", "period_bucket"),
                "pattern_reader": ("version_or_method", "item_group", "measure fed", "currency class")}
RECORD_DOMAINS = ("report_form", "size_bucket", "country_group")
INFO_DOMAINS = ("price symbol", "economy tier", "last periodic report")
AGENT_DOMAINS = ("version", "rule epoch", "prompt version", "stretch of the run", "values accepted by programs for the same report")
ORDER_DOMAIN = "third of the companies by company number"
# Measures of the register that an item feeds (Measures register, readable view, of 2026-11-26).
MEASURE_OF_ITEM = {"profit": "C01", "net_income": "C01", "total_assets": "C02", "equity": "C03", "cash_from_operations": "C04", "capital_expenditure": "C07", "shares": "C10",
                   "revenue": "C11", "physical_assets": "C12", "total_liabilities_and_equity": "H01", "interest_or_investment_income": "H02"}
MEASURE_CLASS = {"C01": "measure in use (C01 to C04, C07, C10)", "C02": "measure in use (C01 to C04, C07, C10)", "C03": "measure in use (C01 to C04, C07, C10)", "C04": "measure in use (C01 to C04, C07, C10)",
                 "C07": "measure in use (C01 to C04, C07, C10)", "C10": "measure in use (C01 to C04, C07, C10)", "C11": "used by a rule (C11, C12)", "C12": "used by a rule (C11, C12)",
                 "H01": "helper, no measure (H01, H02)", "H02": "helper, no measure (H01, H02)"}
# Boundaries of the spot-check run where a rule of substance changed (addendum to the fact sheet, part B; lines of the order file).
LAST_LINE_BEFORE_THE_PROPORTION_RULE = 191  # line 192 brought the meaning of "proportionate" (decision record, entry 324)
LAST_LINE_WITH_THE_INTERIM_BANK_RULE = 246  # lines 239 to 246: first writing of the search hits, interim rule for bank revenue (entry 336); from 247 the ruling of entry 344
LAST_LINE_BEFORE_THE_COMPANY_NUMBER_WORDING = 878  # from line 879 the prompt gives the company number for N
LAST_LINE_BEFORE_ANY_BANK_RULE = 238
INTERRUPTIONS_OF_THE_RUN = (238, 510)  # pause for the review after line 238; stop at the usage limit after line 510
EPOCHS = ("e1 first task file", "e2 second task file", "e3 second task file, proportion rule", "e4 third task file, interim bank rule",
          "e5 third task file, bank ruling", "e6 third task file, company number for N")
TAGGED_STRATA = (
    "method 1 / 10-K / fiscal year end to 2011",
    "method 1 / 10-K / fiscal year end 2012 to 2020",
    "method 1 / 10-K / fiscal year end 2021 to 2026",
    "method 1 / 20-F or 40-F / all periods",
    "method 2 / 10-K / all periods",
    "method 2 / 20-F or 40-F / all periods",
    "method 3 / 10-K, 20-F or 40-F / all periods",
    "method 4 / 10-K, 20-F or 40-F / all periods",
    "methods 5 to 9 / all forms / all periods",
    "methods 1 to 4 / amendment, transition report or other form / all periods",
)
TAGGED_UNIT_DOMAINS = ("method group", "form group", "period_bucket", "fiscal year end and the window", "currency_group", "country_group", "industry class")
SYMBOL_YES, SYMBOL_NO = "a symbol in the ticker key", "no symbol in the ticker key"
SAMPLE_COLUMNS = ("path", "stratum", "population_of_the_stratum", "population_counted_in", "sampled_from_the_stratum", "weight_population_over_sample",
                  "rank_in_the_stratum_by_key", "key_sha256_hex", "sampled_unit") + FRAME_COLUMNS + (
                      "spot_check_line", "prompt_version", "rule_epoch", "text_date_filed", "price_symbol", "economy_tier_of_the_address_country", "last_periodic_report", "measure_fed")


# ---------------------------------------------------------------------------------------------------------------------
# Pure functions: statistics
# ---------------------------------------------------------------------------------------------------------------------

def normal_quantile(probability: float) -> float:
    """The point of the standard normal distribution below which the given probability lies."""
    return statistics.NormalDist().inv_cdf(probability)


def _beta_continued_fraction(a: float, b: float, x: float) -> float:
    """The continued fraction of the incomplete beta function (modified Lentz method), with a bounded number of steps."""
    tiny = 1e-300
    c = 1.0
    d = 1.0 - (a + b) * x / (a + 1.0)
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for step in range(1, MAX_CONTINUED_FRACTION_STEPS + 1):
        two = 2 * step
        term = step * (b - step) * x / ((a - 1.0 + two) * (a + two))
        d = 1.0 + term * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + term / c
        c = c if abs(c) > tiny else tiny
        h *= d * c
        term = -(a + step) * (a + b + step) * x / ((a + two) * (a + 1.0 + two))
        d = 1.0 + term * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + term / c
        c = c if abs(c) > tiny else tiny
        change = d * c
        h *= change
        if abs(change - 1.0) < 1e-15:
            return h
    raise ArithmeticError("the continued fraction of the incomplete beta function did not settle")


def regularized_incomplete_beta(a: float, b: float, x: float) -> float:
    """I_x(a, b): the probability that a Beta(a, b) variable is at most x."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    log_front = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x)
    if x < (a + 1.0) / (a + b + 2.0):
        return math.exp(log_front) * _beta_continued_fraction(a, b, x) / a
    return 1.0 - math.exp(log_front) * _beta_continued_fraction(b, a, 1.0 - x) / b


def beta_quantile(probability: float, a: float, b: float) -> float:
    """The x with I_x(a, b) = probability, by bisection (at most 200 halvings)."""
    low, high = 0.0, 1.0
    for _ in range(200):
        middle = (low + high) / 2.0
        if regularized_incomplete_beta(a, b, middle) < probability:
            low = middle
        else:
            high = middle
        if high - low < 1e-13:
            break
    return (low + high) / 2.0


def clopper_pearson(errors: float, size: float, alpha: float = ALPHA) -> tuple[float, float]:
    """The Clopper-Pearson ("exact") interval for a share, for `errors` in `size` trials. Both may be fractional
    (an effective size after a design effect, as Korn and Graubard proposed for survey data)."""
    if size <= 0:
        return 0.0, 1.0
    errors = min(max(errors, 0.0), size)
    lower = 0.0 if errors <= 0 else beta_quantile(alpha / 2.0, errors, size - errors + 1.0)
    upper = 1.0 if errors >= size else beta_quantile(1.0 - alpha / 2.0, errors + 1.0, size - errors)
    return lower, upper


def clopper_pearson_covers(rate: float, errors: float, size: float, alpha: float = ALPHA) -> bool:
    """Whether the Clopper-Pearson interval for `errors` in `size` holds `rate`; decided without finding the bounds."""
    if size <= 0:
        return True
    errors = min(max(errors, 0.0), size)
    above_lower = errors <= 0 or regularized_incomplete_beta(errors, size - errors + 1.0, rate) >= alpha / 2.0
    below_upper = errors >= size or regularized_incomplete_beta(errors + 1.0, size - errors, rate) <= 1.0 - alpha / 2.0
    return above_lower and below_upper


def half_width_at_expectation(rate: float, effective_size: float, alpha: float = ALPHA) -> float:
    """Half the width of the Clopper-Pearson interval when the count of errors equals its expectation rate * size."""
    if math.isinf(effective_size):
        return 0.0
    if effective_size <= 0:
        return 0.5
    lower, upper = clopper_pearson(rate * effective_size, effective_size, alpha)
    return (upper - lower) / 2.0


def upper_bound_if_no_error(effective_size: float, alpha: float = ALPHA) -> float:
    """The upper end of the two-sided Clopper-Pearson interval when no error is seen in `effective_size` trials."""
    if math.isinf(effective_size):
        return 0.0
    if effective_size <= 0:
        return 1.0
    return 1.0 - (alpha / 2.0) ** (1.0 / effective_size)


def wilson_interval(rate: float, size: float, alpha: float = ALPHA) -> tuple[float, float]:
    """The Wilson score interval for an observed share `rate` in `size` trials (kept for comparison in the self-test)."""
    if size <= 0:
        return 0.0, 1.0
    z = normal_quantile(1.0 - alpha / 2.0)
    centre = (rate + z * z / (2.0 * size)) / (1.0 + z * z / size)
    spread = z * math.sqrt(rate * (1.0 - rate) / size + z * z / (4.0 * size * size)) / (1.0 + z * z / size)
    return max(0.0, centre - spread), min(1.0, centre + spread)


def student_t_cdf(value: float, degrees: float) -> float:
    """P(T <= value) for Student's t with `degrees` degrees of freedom, through the incomplete beta function."""
    tail = 0.5 * regularized_incomplete_beta(degrees / 2.0, 0.5, degrees / (degrees + value * value))
    return 1.0 - tail if value >= 0 else tail


def student_t_quantile(probability: float, degrees: float) -> float:
    """The point of Student's t (probability above 0.5) below which the given probability lies, by bisection."""
    if degrees > 1e7:
        return normal_quantile(probability)
    low, high = 0.0, 2.0
    for _ in range(60):
        if student_t_cdf(high, degrees) >= probability:
            break
        high *= 2.0
    for _ in range(200):
        middle = (low + high) / 2.0
        if student_t_cdf(middle, degrees) < probability:
            low = middle
        else:
            high = middle
        if high - low < 1e-12:
            break
    return (low + high) / 2.0


def detectable_higher_rate(base_rate: float, size_at_base: float, size_other: float, alpha: float = ALPHA, power: float = POWER) -> float | None:
    """The smallest error rate above `base_rate` in the other group that a two-sided test of two shares at level
    alpha finds with the stated power (normal approximation; rough when few errors are expected). None if no rate
    below 1 can be found."""
    if size_at_base <= 0 or size_other <= 0 or math.isinf(size_at_base) or math.isinf(size_other):
        return None
    z_alpha, z_power = normal_quantile(1.0 - alpha / 2.0), normal_quantile(power)

    def shortfall(rate: float) -> float:
        pooled = (size_at_base * base_rate + size_other * rate) / (size_at_base + size_other)
        need = z_alpha * math.sqrt(pooled * (1.0 - pooled) * (1.0 / size_at_base + 1.0 / size_other)) + z_power * math.sqrt(base_rate * (1.0 - base_rate) / size_at_base + rate * (1.0 - rate) / size_other)
        return (rate - base_rate) - need

    low, high = base_rate, 1.0 - 1e-9
    if shortfall(high) < 0:
        return None
    for _ in range(200):
        middle = (low + high) / 2.0
        if shortfall(middle) < 0:
            low = middle
        else:
            high = middle
        if high - low < 1e-10:
            break
    return high


def anova_icc(clusters: list[tuple[int, int]]) -> float | None:
    """The one-way analysis-of-variance estimate of the intra-cluster correlation of a wrong/right outcome.
    clusters: (lines, wrong lines) per company. None when it cannot be worked out."""
    clusters = [(lines, wrong) for lines, wrong in clusters if lines > 0]
    count, lines_total = len(clusters), sum(lines for lines, _ in clusters)
    if count < 2 or lines_total <= count:
        return None
    share = sum(wrong for _, wrong in clusters) / lines_total
    between = sum(lines * (wrong / lines - share) ** 2 for lines, wrong in clusters) / (count - 1)
    within = sum(wrong * (1.0 - wrong / lines) for lines, wrong in clusters) / (lines_total - count)
    typical = (lines_total - sum(lines * lines for lines, _ in clusters) / lines_total) / (count - 1)
    bottom = between + (typical - 1.0) * within
    return None if bottom <= 0 else (between - within) / bottom


def effective_size(parts: list[tuple[float, float, float, float]], rho: float, with_population_correction: bool) -> tuple[float, float, float, float]:
    """Planning figures for an error rate estimated from whole companies sampled within strata.

    parts: per stratum (values of the domain in the stratum M, sum over its companies of the squared number of such
    values, companies in the stratum N, companies sampled n). Model: every value is wrong with the same probability
    and two values of one company are correlated with `rho`. Returns (effective number of independent lines,
    expected lines read, values in the strata that get a sample, all values). The effective number is infinite when
    every stratum with values is read whole and the population correction is on."""
    all_values = sum(part[0] for part in parts)
    covered = [part for part in parts if part[0] > 0 and part[3] > 0]
    covered_values = sum(part[0] for part in covered)
    if not covered:
        return 0.0, 0.0, 0.0, all_values
    variance_factor, lines = 0.0, 0.0
    for values, squares, companies, sampled in covered:
        expected = sampled * values / companies
        lines += expected
        design_effect = 1.0 + rho * (squares / values - 1.0)
        correction = (1.0 - sampled / companies) if with_population_correction else 1.0
        variance_factor += (values / covered_values) ** 2 * design_effect * correction / expected
    return (math.inf if variance_factor <= 0 else 1.0 / variance_factor), lines, covered_values, all_values


def simple_effective_size(parts: list[tuple[float, float, float]]) -> tuple[float, float, float, float]:
    """Planning figures for values sampled one by one within strata. parts: (values of the domain in the stratum,
    all values of the stratum, values sampled from the stratum). Returns (effective size, expected sampled values of
    the domain, values of the domain in strata with a sample, all values of the domain)."""
    all_values = sum(part[0] for part in parts)
    covered = [part for part in parts if part[0] > 0 and part[2] > 0]
    covered_values = sum(part[0] for part in covered)
    if not covered:
        return 0.0, 0.0, 0.0, all_values
    factor, expected_total = 0.0, 0.0
    for domain_values, stratum_values, sampled in covered:
        expected = sampled * domain_values / stratum_values
        expected_total += expected
        factor += (domain_values / covered_values) ** 2 * (1.0 - sampled / stratum_values) / expected
    return (math.inf if factor <= 0 else 1.0 / factor), expected_total, covered_values, all_values


def estimate_rate(strata_samples: list[tuple[int, list[tuple[int, int]]]]) -> dict:
    """The weighted error rate of a stratified sample of whole companies, with its variance by linearisation.

    strata_samples: per stratum (companies in the stratum N, [(lines of the company in the domain, wrong lines)] for
    the n sampled companies; a company without a line of the domain is listed with (0, 0)). The rate is
    sum(N/n * wrong) / sum(N/n * lines). The variance uses the spread between companies within each stratum and the
    correction (1 - n/N); a stratum with fewer than two sampled companies adds nothing to it (so two per stratum are
    the least). Returns the rate, the variance and the counts needed for an interval, among them per stratum
    (weighted lines, sampled lines, sum of squared lines, n, N)."""
    weighted_lines = sum(size / len(sample) * sum(lines for lines, _ in sample) for size, sample in strata_samples if sample)
    weighted_wrong = sum(size / len(sample) * sum(wrong for _, wrong in sample) for size, sample in strata_samples if sample)
    rate = weighted_wrong / weighted_lines if weighted_lines > 0 else 0.0
    variance, degrees, structure = 0.0, 0, []
    for size, sample in strata_samples:
        count = len(sample)
        if not count:
            continue
        lines = sum(line for line, _ in sample)
        structure.append((size / count * lines, lines, sum(line * line for line, _ in sample), count, size))
        if count >= 2 and count < size:
            residuals = [wrong - rate * line for line, wrong in sample]
            mean = sum(residuals) / count
            variance += size * size * (1.0 - count / size) * sum((value - mean) ** 2 for value in residuals) / (count - 1) / count
        if count >= 2:
            degrees += count - 1
    return {"rate": rate, "variance": variance / (weighted_lines * weighted_lines) if weighted_lines > 0 else 0.0,
            "lines": sum(part[1] for part in structure), "wrong": sum(wrong for _, sample in strata_samples for _, wrong in sample),
            "companies": sum(1 for _, sample in strata_samples for line, _ in sample if line > 0),
            "companies_with_a_wrong_line": sum(1 for _, sample in strata_samples for _, wrong in sample if wrong > 0),
            "degrees": degrees, "structure": structure}


def floor_effective_size(structure: list[tuple[float, float, float, int, int]], rho: float) -> float:
    """The effective number of independent lines that the SAMPLE's structure gives under an assumed correlation rho
    (0: lines count one by one; 1: a company counts as one line), with the population correction."""
    weighted_total = sum(part[0] for part in structure)
    factor = 0.0
    for weighted, lines, squares, count, size in structure:
        if lines <= 0:
            continue
        factor += (weighted / weighted_total) ** 2 * (1.0 + rho * (squares / lines - 1.0)) * (1.0 - count / size) / lines
    return math.inf if factor <= 0 else 1.0 / factor


def interval_size_and_count(estimate: dict, floor_rho: float, alpha: float = ALPHA) -> tuple[float, float]:
    """The effective size and the effective count of wrong lines that go into the Clopper-Pearson formula.

    Rule: the effective size is rate*(1-rate)/variance (Korn and Graubard), but never more than the sample's
    structure gives under the correlation `floor_rho`; it is then reduced by the factor (t of the lines / t of the
    companies' degrees of freedom) squared. With no wrong line the variance is zero, and the size under `floor_rho`
    alone is used."""
    floor = floor_effective_size(estimate["structure"], floor_rho)
    rate, variance = estimate["rate"], estimate["variance"]
    size = floor if rate <= 0 or rate >= 1 or variance <= 0 else min(floor, rate * (1.0 - rate) / variance)
    if math.isinf(size):
        return size, size
    if 0 < rate < 1 and estimate["degrees"] >= 1 and estimate["lines"] >= 2:
        ratio = student_t_quantile(1.0 - alpha / 2.0, estimate["lines"] - 1) / student_t_quantile(1.0 - alpha / 2.0, estimate["degrees"])
        size *= ratio * ratio
    return size, rate * size


def rate_interval(estimate: dict, floor_rho: float, alpha: float = ALPHA) -> tuple[float, float]:
    """The proposed interval for a weighted error rate: Clopper-Pearson on the effective size and count."""
    size, count = interval_size_and_count(estimate, floor_rho, alpha)
    if math.isinf(size):
        return estimate["rate"], estimate["rate"]
    return clopper_pearson(count, size, alpha)


# ---------------------------------------------------------------------------------------------------------------------
# Pure functions: versions, use for the goal, strata, allocation, keys
# ---------------------------------------------------------------------------------------------------------------------

def company_order(company: str) -> tuple[int, str]:
    """Sort key that puts company numbers (digit strings) in numeric order."""
    return len(company), company


def sides_of(selection: str) -> tuple[str, ...]:
    """The sides of the master split that a selection covers."""
    return SIDES if selection == "pooled" else (selection,)


def currency_class(product: str, currency_group: str) -> str:
    """The frame's currency_group, with the pattern reader's raw notes put into one class."""
    if product == "pattern_reader":
        return "no currency note" if currency_group == "USD" else "a currency note kept"
    return currency_group


def measure_fed(item: str) -> str:
    """The class of the register's measure that an item feeds."""
    return MEASURE_CLASS.get(MEASURE_OF_ITEM.get(item, ""), "not in the measures register")


def parse_lines(text: str) -> set[int]:
    """The line numbers of a text like '3, 11, 38-39, 51-113'."""
    lines: set[int] = set()
    for part in text.split(","):
        part = part.strip()
        if part:
            first, _, last = part.partition("-")
            lines.update(range(int(first), int(last or first) + 1))
    return lines


def rule_epoch(task_file: str, highest_line: int) -> str:
    """The rule epoch of a prompt version, from its task file and the highest line it was launched for. The six
    epochs group the prompt versions by the boundaries where a rule of substance changed (see the constants)."""
    if task_file.startswith("v1"):
        return EPOCHS[0]
    if task_file.startswith("v2"):
        return EPOCHS[1] if highest_line <= LAST_LINE_BEFORE_THE_PROPORTION_RULE else EPOCHS[2]
    if highest_line <= LAST_LINE_WITH_THE_INTERIM_BANK_RULE:
        return EPOCHS[3]
    return EPOCHS[4] if highest_line <= LAST_LINE_BEFORE_THE_COMPANY_NUMBER_WORDING else EPOCHS[5]


def prompt_version_of(line: int, launch_time: str, versions: list[dict]) -> tuple[dict | None, bool]:
    """The prompt version that wrote the answer on disk for a line: the one that lists the line and whose launches
    span the launch time; if that does not settle it, the latest one that lists the line. Returns (version, settled
    by the launch time)."""
    listed = [version for version in versions if line in version["lines"]]
    if not listed:
        return None, False
    in_time = [version for version in listed if version["first"] <= launch_time <= version["last"]]
    if len(in_time) == 1:
        return in_time[0], True
    return max(listed, key=lambda version: version["first"]), False


def stretch_of_the_run(line: int) -> str:
    """The stretch of the spot-check run between its two interruptions that a line belongs to."""
    first, second = INTERRUPTIONS_OF_THE_RUN
    if line <= first:
        return f"lines 1 to {first}"
    return f"lines {first + 1} to {second}" if line <= second else f"lines {second + 1} and later"


def stretch_label(index: int, breaks: tuple[int, ...]) -> str:
    """The name of a stretch of the order file cut at the given lines (a new stretch begins after each of them)."""
    if index <= 0:
        return f"lines to {breaks[0]}"
    if index >= len(breaks):
        return f"lines from {breaks[-1] + 1}"
    return f"lines {breaks[index - 1] + 1} to {breaks[index]}"


def bank_rule_period(line: int) -> str:
    """Which rule on the revenue of banks and similar businesses an agent had when it answered a line."""
    if line <= LAST_LINE_BEFORE_ANY_BANK_RULE:
        return f"lines 1 to {LAST_LINE_BEFORE_ANY_BANK_RULE}: no rule yet"
    if line <= LAST_LINE_WITH_THE_INTERIM_BANK_RULE:
        return f"lines {LAST_LINE_BEFORE_ANY_BANK_RULE + 1} to {LAST_LINE_WITH_THE_INTERIM_BANK_RULE}: interim rule"
    return f"lines {LAST_LINE_WITH_THE_INTERIM_BANK_RULE + 1} and later: ruling in force"


def last_report_group(last_quarter: str) -> str:
    """Whether a company's last periodic report falls in 2010 or 2011 (from the features' last_quarter, like '2010Q4')."""
    year = last_quarter[:4]
    if not year.isdigit():
        return "not on file"
    return "2010 or 2011" if int(year) <= 2011 else "2012 or later"


def fiscal_year_window(unit_id: str) -> str:
    """Where the fiscal year end of a tagged value lies against the window January 2010 to December 2025."""
    parts = unit_id.split("|")
    year = parts[2][:4] if len(parts) > 2 else ""
    if not year.isdigit():
        return "fiscal year end not read"
    if int(year) < 2010:
        return "fiscal year end before 2010"
    return "fiscal year end 2010 to 2025" if int(year) <= 2025 else "fiscal year end after 2025"


def third_of_the_order(position: int, count: int) -> str:
    """The third of a list of `count` companies in ascending company number that position (from 0) falls in."""
    return ("first third", "middle third", "last third")[min(2, 3 * position // max(1, count))]


def merge_forms(counts: dict[str, int], minimum: int) -> dict[str, str]:
    """Which form stratum each report form of one group goes to. Rule: 20-F and 40-F are always one stratum; a 10-Q
    cell (or a 10-K cell) below the minimum makes '10-K or 10-Q'; if the foreign cell or the domestic cell is still
    below the minimum, the whole group is one stratum 'all forms'. A form that is none of the four counts as 10-K."""
    foreign = counts.get("20-F", 0) + counts.get("40-F", 0)
    quarterly = counts.get("10-Q", 0)
    annual = sum(count for form, count in counts.items() if form not in ("10-Q", "20-F", "40-F"))
    domestic = annual + quarterly
    if (0 < foreign < minimum) or (0 < domestic < minimum):
        return {form: "all forms" for form in counts}
    split_domestic = quarterly >= minimum and annual >= minimum
    labels = {}
    for form in counts:
        if form in ("20-F", "40-F"):
            labels[form] = "20-F or 40-F"
        elif not split_domestic:
            labels[form] = "10-K or 10-Q" if quarterly and annual else ("10-Q" if quarterly else "10-K")
        else:
            labels[form] = "10-Q" if form == "10-Q" else "10-K"
    return labels


def tagged_cell(method_text: str, form: str, period_bucket: str) -> tuple[str, str, str]:
    """The (method group, form group, period group) of a tagged profit value."""
    method = method_text.split(" ", 1)[0]
    method_group = method if method in ("1", "2", "3", "4") else "5 to 9"
    if form == "10-K":
        form_group = "10-K"
    elif form in ("20-F", "40-F"):
        form_group = "20-F or 40-F"
    else:
        form_group = "amendment, transition report or other form"
    if period_bucket in ("before 2010", "2010-2011"):
        period_group = "to 2011"
    elif period_bucket in ("2012-2015", "2016-2020"):
        period_group = "2012 to 2020"
    elif period_bucket == "2021-2026":
        period_group = "2021 to 2026"
    else:
        period_group = "unknown"
    return method_group, form_group, period_group


def tagged_stratum(cell: tuple[str, str, str]) -> str:
    """The stratum of a tagged cell; the merges are fixed here (see TAGGED_STRATA)."""
    method_group, form_group, period_group = cell
    if method_group == "5 to 9":
        return TAGGED_STRATA[8]
    if form_group.startswith("amendment"):
        return TAGGED_STRATA[9]
    if method_group == "4":
        return TAGGED_STRATA[7]
    if method_group == "3":
        return TAGGED_STRATA[6]
    if method_group == "2":
        return TAGGED_STRATA[4] if form_group == "10-K" else TAGGED_STRATA[5]
    if form_group == "20-F or 40-F":
        return TAGGED_STRATA[3]
    return {"to 2011": TAGGED_STRATA[0], "2021 to 2026": TAGGED_STRATA[2]}.get(period_group, TAGGED_STRATA[1])


def tagged_label(base: str, has_symbol: bool, goal: str) -> str | None:
    """The stratum of a tagged value under a goal setting; None when the value is not eligible."""
    if goal == "eligible":
        return base if has_symbol else None
    if goal in ("strata", "whole"):
        return f"{base} / {'with a price symbol' if has_symbol else 'no price symbol'}"
    return base


def allocate(weights: dict[str, float], caps: dict[str, int], floors: dict[str, int], total: int) -> dict[str, int]:
    """Whole numbers per key that add up to min(total, sum of caps): in proportion to the weights, but not below
    the floor and not above the cap of a key; rounded by largest remainders (ties by key). If the floors alone
    exceed the total, the floors are dropped."""
    keys = sorted(weights)
    total = max(0, min(total, sum(caps[key] for key in keys)))
    floors = {key: min(floors[key], caps[key]) for key in keys}
    if sum(floors.values()) > total:
        floors = {key: 0 for key in keys}
    fixed: dict[str, float] = {key: float(floors[key]) for key in keys if weights[key] <= 0}
    free = [key for key in keys if weights[key] > 0]
    while free:
        remaining = total - sum(fixed.values())
        weight_sum = sum(weights[key] for key in free)
        shares = {key: remaining * weights[key] / weight_sum for key in free}
        above = [key for key in free if shares[key] > caps[key]]
        below = [key for key in free if shares[key] < floors[key]]
        if above:
            for key in above:
                fixed[key] = float(caps[key])
        elif below:
            for key in below:
                fixed[key] = float(floors[key])
        else:
            fixed.update(shares)
            break
        free = [key for key in free if key not in fixed]
    whole_numbers = {key: min(caps[key], math.floor(fixed[key] + 1e-9)) for key in keys}
    left = total - sum(whole_numbers.values())
    order = sorted(keys, key=lambda key: (-(fixed[key] - whole_numbers[key]), key))
    while left > 0:
        moved = False
        for key in order:
            if left > 0 and whole_numbers[key] < caps[key]:
                whole_numbers[key] += 1
                left -= 1
                moved = True
        if not moved:
            break
    return whole_numbers


def order_key(seed_text: str, draw_name: str, stratum: str, unit: str) -> str:
    """The key that orders the units of a stratum; the construction of General tools/split_tool.py (order_key)."""
    return hashlib.sha256(f"{seed_text}|{draw_name}|{stratum}|{unit}".encode("utf-8")).hexdigest()


def first_by_key(units: list[str], count: int, seed_text: str, draw_name: str, stratum: str) -> list[tuple[str, str]]:
    """The first `count` units of a stratum in the ascending order of their keys, as (key, unit)."""
    return sorted((order_key(seed_text, draw_name, stratum, unit), unit) for unit in units)[:max(0, count)]


def scaled_budget(base: int, size_here: int, size_training: int) -> int:
    """A budget stated for the training side, scaled to another selection in proportion to its size (a half rounds up)."""
    if size_training <= 0:
        return 0
    return (2 * base * size_here + size_training) // (2 * size_training)


# ---------------------------------------------------------------------------------------------------------------------
# Reading (no file is changed)
# ---------------------------------------------------------------------------------------------------------------------

def sha256_of(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def read_table(path: str, columns: tuple[str, ...]) -> list[dict[str, str]]:
    """The named columns of a tab-separated table with a header; at most MAX_ROWS rows."""
    rows = []
    with open(path, encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        missing = [column for column in columns if column not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"{os.path.basename(path)} lacks the columns {missing}")
        for number, row in enumerate(reader):
            if number >= MAX_ROWS:
                raise ValueError(f"{os.path.basename(path)} has more rows than MAX_ROWS")
            rows.append({column: row[column] for column in columns})
    return rows


def read_features(path: str) -> dict[str, dict[str, str]]:
    columns = ("company", "in_text_path", "in_run", "spot_check_line", "producing_launch_time", "text_date_filed", "moved_aside_for_form", "country_in_company_list", "country_on_cover_page", "last_quarter")
    return {row["company"]: row for row in read_table(path, columns)}


def read_prompt_versions(path: str) -> list[dict]:
    rows = sorted(read_table(path, ("template_id", "task_file", "effort", "launches", "first_launch", "last_launch", "lines")), key=lambda row: (row["first_launch"], row["template_id"]))
    versions = []
    for number, row in enumerate(rows, start=1):
        lines = parse_lines(row["lines"])
        versions.append({"id": row["template_id"], "task_file": row["task_file"], "effort": row["effort"], "launches": int(row["launches"]), "first": row["first_launch"], "last": row["last_launch"],
                         "lines_text": row["lines"], "lines": lines, "label": f"p{number:02d} lines {row['lines']}", "epoch": rule_epoch(row["task_file"], max(lines))})
    return versions


def company_information(features: dict, symbols: set[str], tiers: dict[str, str], versions: list[dict]) -> tuple[dict[str, dict], int]:
    """Per company of the features: price symbol, economy tier, last report, and for the spot checks the line, the
    prompt version, the rule epoch and the stretch of the run. Also returns how many answers the launch time did not settle."""
    information, unsettled = {}, 0
    for company, row in features.items():
        country = row["country_in_company_list"] or row["country_on_cover_page"]
        entry = {"price symbol": SYMBOL_YES if company in symbols else SYMBOL_NO,
                 "economy tier": "no country known" if not country else tiers.get(country, "country not in the economy table"),
                 "last periodic report": last_report_group(row["last_quarter"]), "in_run": row["in_run"], "line": None, "prompt version": "", "rule epoch": "", "stretch of the run": "",
                 "text_date_filed": row["text_date_filed"], "moved_aside_for_form": row["moved_aside_for_form"]}
        if row["spot_check_line"].isdigit() and row["producing_launch_time"]:
            line = int(row["spot_check_line"])
            version, settled = prompt_version_of(line, row["producing_launch_time"], versions)
            entry["line"] = line
            entry["stretch of the run"] = stretch_of_the_run(line)
            if version is not None:
                entry["prompt version"], entry["rule epoch"] = version["label"], version["epoch"]
                unsettled += not settled
        information[company] = entry
    return information, unsettled


def scan_frame(path: str, symbols: set[str]) -> dict:
    """One pass over the frame; keeps counters, no row."""
    counts: dict[str, dict[str, list]] = {name: {} for name in COUNT_DEFINITIONS}
    text: dict[str, dict] = {}
    tagged = {"values": {}, "by_company": {}, "domains": {}, "cells": {}}
    products: dict[str, list] = {}
    conflicts = 0
    rows = 0
    with open(path, encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        missing = [column for column in FRAME_COLUMNS if column not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"the frame lacks the columns {missing}")
        for row in reader:
            rows += 1
            if rows > MAX_ROWS:
                raise ValueError("the frame has more rows than MAX_ROWS")
            product, company, side = row["product"], row["company"], row["side"]
            row["currency class"] = currency_class(product, row["currency_group"])
            row["measure fed"] = measure_fed(row["item"])
            entry = products.setdefault(product, [0, set()])
            entry[0] += 1
            entry[1].add(company)
            for name, fields in COUNT_DEFINITIONS.items():
                cell = counts[name].setdefault(" | ".join(row[field] for field in fields), [0, set()])
                cell[0] += 1
                cell[1].add(company)
            if product == TAGGED_PRODUCT:
                cell_key = tagged_cell(row["version_or_method"], row["report_form"], row["period_bucket"])
                key = (side, company in symbols, tagged_stratum(cell_key))
                tagged["values"][key] = tagged["values"].get(key, 0) + 1
                tagged["by_company"][key + (company,)] = tagged["by_company"].get(key + (company,), 0) + 1
                cell = tagged["cells"].setdefault((side, cell_key), [0, set()])
                cell[0] += 1
                cell[1].add(company)
                domain_values = {"method group": cell_key[0], "form group": cell_key[1], "period_bucket": row["period_bucket"], "fiscal year end and the window": fiscal_year_window(row["unit_id"]),
                                 "currency_group": row["currency_group"], "country_group": row["country_group"],
                                 "industry class": "finance, insurance, real estate" if row["industry_division"].startswith("finance") else "every other division"}
                for variable in TAGGED_UNIT_DOMAINS:
                    domain_key = key + (variable, domain_values[variable])
                    tagged["domains"][domain_key] = tagged["domains"].get(domain_key, 0) + 1
            elif product in TEXT_PRODUCTS:
                record = text.get(company)
                if record is None:
                    record = text[company] = {"side": side, "report_form": row["report_form"], "size_bucket": row["size_bucket"], "country_group": row["country_group"],
                                              "version": "", "values": {name: 0 for name in TEXT_PRODUCTS}, "domains": {}}
                elif (record["side"], record["report_form"], record["size_bucket"], record["country_group"]) != (side, row["report_form"], row["size_bucket"], row["country_group"]):
                    conflicts += 1
                record["values"][product] += 1
                if product == "agent_spot_check":
                    version = row["version_or_method"].split(" ", 1)[0]
                    if record["version"] and record["version"] != version:
                        conflicts += 1
                    record["version"] = version
                    if row["item"] == "revenue":
                        record["domains"][(product, "status of the revenue line", row["status"])] = 1
                for variable in UNIT_DOMAINS[product]:
                    key = (product, variable, row[variable])
                    record["domains"][key] = record["domains"].get(key, 0) + 1
            else:
                raise ValueError(f"unknown product {product!r} in the frame")
    return {"rows": rows, "counts": counts, "text": text, "tagged": tagged, "products": products, "conflicts": conflicts}


# ---------------------------------------------------------------------------------------------------------------------
# Building the strata and the plan from the counters (pure)
# ---------------------------------------------------------------------------------------------------------------------

def kind_of(record: dict, information: dict) -> str:
    """Which products hold values of a company of the text path."""
    if record["values"]["agent_spot_check"]:
        return "agent"
    if record["values"]["program_accepted"]:
        return "accepted only"
    return "pattern only, in run" if information.get("in_run") == "yes" else "pattern only, sample report"


def agent_base(record: dict, information: dict, scheme: str) -> str:
    """The label of the agent group of a company under one of the three ways to cut the spot-check run."""
    if scheme == "versions":
        return "agent " + record["version"]
    label = information.get("rule epoch" if scheme == "epochs" else "prompt version", "")
    return "agent " + (label or "prompt version not known")


def build_text_strata(text: dict, information: dict, selection: str, minimum: int, scheme: str, breaks: tuple[int, ...], goal: str, whole_up_to: int) -> tuple[list[dict], list[tuple]]:
    """The strata of the text path for a side selection and a set-up, and the form cells with the stratum each went to.

    A group is a path group (agent group under the scheme, 'accepted only', or one of the two 'pattern only' groups),
    cut further by the stretches of the order file (agent groups, when breaks are given) and by the price symbol
    (agent groups and 'accepted only', when the goal setting is 'strata' or 'whole'). A group is read whole when it is
    an agent group of at most `whole_up_to` companies, or when it holds the companies with a price symbol and the
    goal setting is 'whole'. Every other group is cut by report form under merge_forms."""
    empty = {}
    members: dict[tuple, dict[str, list[str]]] = {}
    stretches_of: dict[str, set[int]] = {}
    for company, record in text.items():
        if record["side"] not in sides_of(selection):
            continue
        facts = information.get(company, empty)
        symbol = facts.get("price symbol", SYMBOL_NO) == SYMBOL_YES
        if goal == "eligible" and not symbol:
            continue
        kind = kind_of(record, facts)
        base = agent_base(record, facts, scheme) if kind == "agent" else kind
        stretch = sum(1 for line in breaks if facts.get("line") is not None and facts["line"] > line) if kind == "agent" and breaks else 0
        symbol_part = ("yes" if symbol else "no") if goal in ("strata", "whole") and kind in ("agent", "accepted only") else ""
        key = (KINDS.index(kind), base, stretch, symbol_part)
        members.setdefault(key, {}).setdefault(record["report_form"], []).append(company)
        stretches_of.setdefault(base, set()).add(stretch)
    strata, cells = [], []
    for key in sorted(members):
        kind_index, base, stretch, symbol_part = key
        kind, forms = KINDS[kind_index], members[key]
        group = base
        if len(stretches_of[base]) > 1:
            group += ", " + stretch_label(stretch, breaks)
        if symbol_part:
            group += ", with a price symbol" if symbol_part == "yes" else ", no price symbol"
        size = sum(len(companies) for companies in forms.values())
        read_whole = (kind == "agent" and size <= whole_up_to) or (goal == "whole" and symbol_part == "yes")
        labels = {form: "all forms" for form in forms} if read_whole else merge_forms({form: len(companies) for form, companies in forms.items()}, minimum)
        merged: dict[str, list[str]] = {}
        for form in sorted(forms):
            merged.setdefault(labels[form], []).extend(forms[form])
            cells.append((group, form, len(forms[form]), f"{group} / {labels[form]}", "read whole" if read_whole else ("sampled" if kind in ("agent", "accepted only") else "read only if extra reads are asked for")))
        for form_label in FORM_LABELS:
            if form_label in merged:
                strata.append({"label": f"{group} / {form_label}", "group": group, "base": base, "kind": kind, "symbol": symbol_part, "whole": read_whole,
                               "companies": sorted(merged[form_label], key=company_order)})
    return strata, cells


def domain_count(record: dict, facts: dict, product: str, variable: str, value: str) -> int:
    """How many values of a product a company holds in a domain (a value of a feature)."""
    if variable == "all":
        return record["values"][product]
    if variable in RECORD_DOMAINS or variable == "version":
        return record["values"][product] if record[variable] == value else 0
    if variable == "values accepted by programs for the same report":
        return record["values"][product] if ("yes" if record["values"]["program_accepted"] else "no") == value else 0
    if variable in INFO_DOMAINS or variable in ("rule epoch", "prompt version", "stretch of the run", ORDER_DOMAIN):
        return record["values"][product] if facts.get(variable, "") == value else 0
    return record["domains"].get((product, variable, value), 0)


def stratum_part(stratum: dict, text: dict, information: dict, sampled: int, product: str, variable: str = "all", value: str = "") -> tuple[float, float, float, float]:
    """(values of the domain, sum of their squares per company, companies, companies sampled) of one stratum."""
    numbers = [domain_count(text[company], information.get(company, {}), product, variable, value) for company in stratum["companies"]]
    return float(sum(numbers)), float(sum(number * number for number in numbers)), float(len(numbers)), float(sampled)


def parts_of(strata: list[dict], text: dict, information: dict, allocation: dict[str, int], product: str, chooser, variable: str = "all", value: str = "") -> list[tuple]:
    return [stratum_part(stratum, text, information, allocation[stratum["label"]], product, variable, value) for stratum in strata if chooser(stratum)]


def allocate_text(strata: list[dict], text: dict, budget: int, power: float, pattern_only_reads: int, symbol_weight: float) -> dict[str, int]:
    """Companies to read per stratum of the text path. Strata read whole get all their companies. The budget is
    shared among the other strata of the agent groups and of 'accepted only': each group (by its base label) gets a
    weight of (values of its own product in these strata) to the given power, shared among its strata by their
    numbers of companies; a stratum of companies with a price symbol gets its weight times `symbol_weight`."""
    allocation = {stratum["label"]: (len(stratum["companies"]) if stratum["whole"] else 0) for stratum in strata}
    pool = [stratum for stratum in strata if not stratum["whole"] and stratum["kind"] in ("agent", "accepted only")]
    base_values: dict[str, int] = {}
    base_companies: dict[str, int] = {}
    for stratum in pool:
        base_values[stratum["base"]] = base_values.get(stratum["base"], 0) + sum(text[company]["values"][MAIN_PRODUCT[stratum["kind"]]] for company in stratum["companies"])
        base_companies[stratum["base"]] = base_companies.get(stratum["base"], 0) + len(stratum["companies"])
    weights = {stratum["label"]: (base_values[stratum["base"]] ** power) * len(stratum["companies"]) / base_companies[stratum["base"]] * (symbol_weight if stratum["symbol"] == "yes" else 1.0) for stratum in pool}
    sizes = {stratum["label"]: len(stratum["companies"]) for stratum in strata}
    allocation.update(allocate(weights, {label: sizes[label] for label in weights}, {label: TEXT_FLOOR for label in weights}, budget))
    pattern = {stratum["label"]: float(len(stratum["companies"])) for stratum in strata if stratum["kind"] == "pattern only, in run"}
    if pattern and pattern_only_reads > 0:
        allocation.update(allocate(pattern, {label: sizes[label] for label in pattern}, {label: TEXT_FLOOR for label in pattern}, pattern_only_reads))
    return allocation


def build_tagged_strata(tagged: dict, selection: str, goal: str) -> list[dict]:
    """The strata of the tagged path under a goal setting: label, values, the keys (side, has a price symbol, base
    stratum) that make it up, and whether it holds the companies with a price symbol."""
    found: dict[str, dict] = {}
    for (side, has_symbol, base), count in tagged["values"].items():
        if side not in sides_of(selection):
            continue
        label = tagged_label(base, has_symbol, goal)
        if label is None:
            continue
        entry = found.setdefault(label, {"label": label, "base": base, "symbol": ("yes" if has_symbol else "no") if goal in ("strata", "whole") else "", "values": 0, "keys": []})
        entry["values"] += count
        entry["keys"].append((side, has_symbol, base))
    return sorted(found.values(), key=lambda entry: (TAGGED_STRATA.index(entry["base"]), entry["symbol"] != "yes"))


def allocate_tagged(strata: list[dict], budget: int, power: float, symbol_weight: float) -> dict[str, int]:
    """Values to draw per stratum of the tagged path. First the budget is shared among the base strata (method, form,
    period): each gets a weight of its values to the given power and at least TAGGED_FLOOR values. Where a base
    stratum is cut in two by the price symbol, its number is then shared between the two parts in proportion to their
    values, the part with a price symbol counted `symbol_weight` times, each part getting at least half the floor."""
    parts: dict[str, list[dict]] = {}
    for stratum in strata:
        parts.setdefault(stratum["base"], []).append(stratum)
    base_values = {base: sum(stratum["values"] for stratum in members) for base, members in parts.items()}
    base_allocation = allocate({base: float(values) ** power for base, values in base_values.items()}, base_values, {base: TAGGED_FLOOR for base in base_values}, budget)
    allocation: dict[str, int] = {}
    for base, members in parts.items():
        if len(members) == 1:
            allocation[members[0]["label"]] = base_allocation[base]
        else:
            allocation.update(allocate({stratum["label"]: stratum["values"] * (symbol_weight if stratum["symbol"] == "yes" else 1.0) for stratum in members},
                                       {stratum["label"]: stratum["values"] for stratum in members}, {stratum["label"]: TAGGED_FLOOR // 2 for stratum in members}, base_allocation[base]))
    return allocation


# ---------------------------------------------------------------------------------------------------------------------
# Printing
# ---------------------------------------------------------------------------------------------------------------------

def show(value) -> str:
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, int):
        return f"{value:,}"
    return str(value)


def print_table(title: str, header: list[str], rows: list[list]) -> None:
    print()
    print(f"[{title}]")
    print("| " + " | ".join(header) + " |")
    print("|" + "---|" * len(header))
    for row in rows:
        print("| " + " | ".join(show(cell) for cell in row) + " |")


def points(share: float | None) -> str:
    """A share as percent with one decimal."""
    return "none below 100" if share is None else f"{100.0 * share:.1f}"


def whole(number: float, everything_covered: bool = True) -> str:
    if math.isinf(number):
        return "all read" if everything_covered else "all read in the strata with a sample"
    return f"{number:,.0f}"


def precision_cells(size: float, everything_covered: bool = True, any_sample: bool = True) -> list[str]:
    """The effective lines, the half-widths at the planning rates and the upper bound if no error is found."""
    if not any_sample:
        return ["not read"] + [""] * (len(ERROR_RATES) + 1)
    return [whole(size, everything_covered)] + [points(half_width_at_expectation(rate, size)) for rate in ERROR_RATES] + [points(upper_bound_if_no_error(size))]


PRECISION_HEADER = ["effective lines"] + [f"half-width at {rate:.0%} (points)" for rate in ERROR_RATES] + ["upper bound if no error is found (percent)"]


def print_frame_counts(scan: dict, strata_counts_path: str | None) -> None:
    print_table("frame: values and companies by product", ["product", "values", "companies"],
                [[product, entry[0], len(entry[1])] for product, entry in sorted(scan["products"].items())]
                + [["all four products", scan["rows"], len(set().union(*(entry[1] for entry in scan["products"].values())))],
                   ["the three text products together", sum(scan["products"][name][0] for name in TEXT_PRODUCTS if name in scan["products"]), len(scan["text"])]])
    shown = ("product x version_or_method", "product x item_group", "product x item", "product x measure fed", "product x status", "product x currency class", "product x report_form",
             "product x size_bucket", "product x country_group", "product x period_bucket", "product x side", "product x industry_division")
    rows = []
    for name in shown:
        for key in sorted(scan["counts"][name]):
            if name == "product x industry_division" and not key.startswith(TAGGED_PRODUCT):
                continue
            product, _, value = key.partition(" | ")
            rows.append([name.partition(" x ")[2], product, value, scan["counts"][name][key][0], len(scan["counts"][name][key][1])])
    print_table("frame: values and companies by product and feature", ["feature", "product", "value of the feature", "values", "companies"], rows)
    if strata_counts_path:
        stored = {(row["strata"], row["stratum"]): (int(row["units"]), int(row["companies"])) for row in read_table(strata_counts_path, ("strata", "stratum", "units", "companies"))}
        mine = {(name, key): (cell[0], len(cell[1])) for name in list(COUNT_DEFINITIONS)[:DEFINITIONS_OF_THE_COUNTS_FILE] for key, cell in scan["counts"][name].items()}
        same = sum(1 for key in stored if mine.get(key) == stored[key])
        print_table("frame: comparison with the strata counts file", ["lines in the file", "lines counted here", "lines with the same two counts", "lines that differ or are in one only"],
                    [[len(stored), len(mine), same, len(set(stored) | set(mine)) - same]])


def print_versions(scan: dict, information: dict, versions: list[dict], unsettled: int) -> None:
    text = scan["text"]
    answered = {company: record for company, record in text.items() if record["values"]["agent_spot_check"]}
    rows = []
    for version in versions:
        mine = [company for company in answered if information.get(company, {}).get("prompt version") == version["label"]]
        coarse = sorted({answered[company]["version"] for company in mine})
        rows.append([version["label"], version["id"], version["task_file"], version["effort"], version["launches"], version["first"], version["last"], len(mine),
                     sum(1 for company in mine if answered[company]["side"] == "training"), sum(1 for company in mine if answered[company]["side"] == "test"),
                     sum(answered[company]["values"]["agent_spot_check"] for company in mine), sum(1 for company in mine if information[company]["price symbol"] == SYMBOL_YES),
                     version["epoch"], ", ".join(coarse)])
    known = sum(row[7] for row in rows)
    rows.append(["all prompt versions", "", "", "", sum(version["launches"] for version in versions), "", "", known, sum(row[8] for row in rows), sum(row[9] for row in rows), sum(row[10] for row in rows), sum(row[11] for row in rows), "", ""])
    print_table("spot checks: prompt versions in the order of their first launch, and the answers on disk that each wrote",
                ["prompt version", "template", "task file", "effort passed", "launches", "first launch", "last launch", "companies whose answer on disk it wrote", "of them training side", "test side",
                 "agent lines", "companies with a price symbol", "rule epoch", "version of the frame"], rows)
    print_table("spot checks: how the prompt version of an answer was settled", ["companies with an agent answer", "tied to a prompt version", "of them not settled by the launch time (the latest version that lists the line was taken)"],
                [[len(answered), known, unsettled]])
    for variable, title in (("rule epoch", "spot checks: rule epochs"), ("stretch of the run", "spot checks: stretches of the run between its interruptions")):
        rows = []
        for value in sorted({information.get(company, {}).get(variable, "") for company in answered}):
            mine = [company for company in answered if information.get(company, {}).get(variable, "") == value]
            lines = [information[company]["line"] for company in mine if information.get(company, {}).get("line") is not None]
            rows.append([value or "not known", min(lines) if lines else "", max(lines) if lines else "", len(mine), sum(1 for company in mine if answered[company]["side"] == "training"),
                         sum(1 for company in mine if answered[company]["side"] == "test"), sum(answered[company]["values"]["agent_spot_check"] for company in mine),
                         sum(1 for company in mine if information[company]["price symbol"] == SYMBOL_YES)])
        print_table(title, [variable, "lowest line", "highest line", "companies", "training side", "test side", "agent lines", "companies with a price symbol"], rows)
    rows = []
    for period in sorted({bank_rule_period(information[company]["line"]) for company in answered if information.get(company, {}).get("line") is not None}, key=lambda label: int(label.split(" ")[1])):
        mine = [company for company in answered if information.get(company, {}).get("line") is not None and bank_rule_period(information[company]["line"]) == period]
        row = [period, len(mine)]
        for status in ("found", "not disclosed", "unclear"):
            row.append(sum(answered[company]["domains"].get(("agent_spot_check", "status of the revenue line", status), 0) for company in mine))
        rows.append(row + [sum(row[2:5])])
    print_table("spot checks: revenue lines by the rule on bank revenue that the agent had", ["lines of the order file", "companies", "revenue lines with the status found", "not disclosed", "unclear", "all revenue lines"], rows)
    counts = scan["counts"]["product x item"]
    print_table("values of cash from operations by product", ["product", "values"], [[product, counts.get(f"{product} | cash_from_operations", [0])[0]] for product in TEXT_PRODUCTS + (TAGGED_PRODUCT,)])
    rewritten = sum(1 for company in answered if information.get(company, {}).get("moved_aside_for_form", "0") not in ("", "0"))
    print_table("spot checks: answer files written again after a faulty form", ["companies with an agent answer", "of them with an answer file written again"], [[len(answered), rewritten]])


def print_goal_use(scan: dict, information: dict) -> None:
    text, tagged = scan["text"], scan["tagged"]
    groups: dict[tuple, dict[str, int]] = {}

    def add(key: tuple, facts: dict, values: int, measures: int) -> None:
        cell = groups.setdefault(key, {})
        for label, amount in (("companies", 1), ("values", values), ("values of a measure in use", measures)):
            cell[label] = cell.get(label, 0) + amount
        for variable in INFO_DOMAINS:
            cell[facts.get(variable, "")] = cell.get(facts.get(variable, ""), 0) + 1
        both = "symbol and economy data" if facts.get("price symbol") == SYMBOL_YES and facts.get("economy tier") in ("monthly", "quarterly", "yearly") else "other"
        cell[both] = cell.get(both, 0) + 1
        if facts.get("price symbol") == SYMBOL_YES:
            cell["values of companies with a symbol"] = cell.get("values of companies with a symbol", 0) + values
            cell["values of a measure in use of companies with a symbol"] = cell.get("values of a measure in use of companies with a symbol", 0) + measures

    in_use = MEASURE_CLASS["C01"]
    for company, record in text.items():
        facts = information.get(company, {})
        kind = kind_of(record, facts)
        product = MAIN_PRODUCT[kind]
        for side in (record["side"], "both sides"):
            add((kind, product, side), facts, record["values"][product], record["domains"].get((product, "measure fed", in_use), 0))
    per_company: dict[tuple, int] = {}
    for (side, _, _, company), count in tagged["by_company"].items():
        per_company[(side, company)] = per_company.get((side, company), 0) + count
    for (side, company), count in per_company.items():
        for label in (side, "both sides"):
            add(("tagged profit", TAGGED_PRODUCT, label), information.get(company, {}), count, count)
    header = ["group of companies", "product counted", "side", "companies", "with a price symbol", "economy tier monthly", "quarterly", "yearly", "none", "no country known",
              "last periodic report in 2010 or 2011", "with a price symbol and economy data on disk", "values", "values of companies with a price symbol", "values of a measure in use",
              "values of a measure in use of companies with a price symbol"]
    rows = []
    for key in sorted(groups, key=lambda key: ((KINDS + ("tagged profit",)).index(key[0]), ("training", "test", "both sides").index(key[2]))):
        cell = groups[key]
        rows.append([key[0], key[1], key[2], cell["companies"], cell.get(SYMBOL_YES, 0), cell.get("monthly", 0), cell.get("quarterly", 0), cell.get("yearly", 0), cell.get("none", 0), cell.get("no country known", 0),
                     cell.get("2010 or 2011", 0), cell.get("symbol and economy data", 0), cell["values"], cell.get("values of companies with a symbol", 0), cell["values of a measure in use"],
                     cell.get("values of a measure in use of companies with a symbol", 0)])
    print_table("use for the research goal: companies and values by price symbol, economy tier and last report", header, rows)


def how_read(stratum: dict, allocation: dict[str, int]) -> str:
    if stratum["whole"]:
        return "read whole"
    return "sampled" if allocation[stratum["label"]] > 0 else "not read"


def print_text_plan(strata: list[dict], cells: list[tuple], text: dict, information: dict, allocation: dict[str, int], rho: float, lengths: dict | None, scheme: str) -> dict:
    """Prints the plan of the text path; returns a few figures for the summary."""
    print_table("text path: form cells and the stratum each goes to", ["group", "report form", "companies", "stratum", "how the stratum is read"], [list(cell) for cell in cells])
    rows = []
    for stratum in strata:
        members = [stratum_company for stratum_company in stratum["companies"]]
        records = [text[company] for company in members]
        row = [stratum["label"], how_read(stratum, allocation), len(members)] + [sum(record["values"][product] for record in records) for product in TEXT_PRODUCTS]
        row += [sum(1 for record in records if record["size_bucket"] == size) for size in ("small", "medium", "large")]
        row += [sum(1 for record in records if record["country_group"] == country) for country in ("United States", "other country", "unknown")]
        row.append(sum(1 for company in members if information.get(company, {}).get("price symbol") == SYMBOL_YES))
        rows.append(row)
    print_table("text path: strata", ["stratum", "how it is read", "companies", "agent_spot_check values", "program_accepted values", "pattern_reader values", "companies with a small report", "medium", "large",
                                      "companies in the United States", "in another country", "country unknown", "companies with a price symbol"], rows)

    def expected_lines(product: str, chooser=lambda stratum: True) -> float:
        return sum(allocation[stratum["label"]] * sum(text[company]["values"][product] for company in stratum["companies"]) / len(stratum["companies"]) for stratum in strata if chooser(stratum))

    allocation_rows, precision_rows = [], []
    for stratum in strata:
        label, sampled, companies = stratum["label"], allocation[stratum["label"]], len(stratum["companies"])
        allocation_rows.append([label, how_read(stratum, allocation), companies, sampled, f"{100.0 * sampled / companies:.1f}"] + [f"{expected_lines(product, lambda other, label=label: other['label'] == label):,.0f}" for product in TEXT_PRODUCTS])
        product = MAIN_PRODUCT[stratum["kind"]]
        part = stratum_part(stratum, text, information, sampled, product)
        size, lines, _, _ = effective_size([part], rho, True)
        design_effect = 1.0 + rho * (part[1] / part[0] - 1.0) if part[0] else 1.0
        precision_rows.append([label, product, int(part[0]), sampled, f"{lines:,.0f}", f"{design_effect:.2f}"] + precision_cells(size, True, sampled > 0))
    total_companies, total_reads = sum(len(stratum["companies"]) for stratum in strata), sum(allocation.values())
    reads_whole = sum(allocation[stratum["label"]] for stratum in strata if stratum["whole"])
    allocation_rows.append(["all strata", "", total_companies, total_reads, f"{100.0 * total_reads / total_companies:.1f}"] + [f"{expected_lines(product):,.0f}" for product in TEXT_PRODUCTS])
    print_table("text path: allocation", ["stratum", "how it is read", "companies", "reports to read", "percent of the stratum", "expected agent_spot_check lines", "expected program_accepted lines", "expected pattern_reader lines"], allocation_rows)
    print_table(f"text path: precision by stratum, own product of the group, correlation within a company {rho}",
                ["stratum", "product", "values in the stratum", "reports to read", "expected lines", "design effect"] + PRECISION_HEADER, precision_rows)

    bases = sorted({stratum["base"] for stratum in strata if stratum["kind"] == "agent"})
    scopes = [("agent_spot_check", (lambda stratum, base=base: stratum["base"] == base), base) for base in bases]
    scopes += [("agent_spot_check", lambda stratum: stratum["kind"] == "agent", "all companies with an agent answer"), ("program_accepted", lambda stratum: stratum["kind"] == "accepted only", "accepted only"),
               ("program_accepted", lambda stratum: stratum["kind"] == "agent", "companies with an agent answer"), ("program_accepted", lambda stratum: stratum["kind"] in ("agent", "accepted only"), "whole product"),
               ("pattern_reader", lambda stratum: True, "whole product")]
    rows = []
    for product, chooser, name in scopes:
        for value in RHO_VALUES_SHOWN:
            parts = parts_of(strata, text, information, allocation, product, chooser)
            size, lines, covered, everything = effective_size(parts, value, True)
            without, _, _, _ = effective_size(parts, value, False)
            worst, _, _, _ = effective_size(parts, 1.0, True)
            reads = sum(part[3] for part in parts if part[0] > 0)
            rows.append([product, name, f"{value}", f"{reads:,.0f}", f"{lines:,.0f}", f"{100.0 * covered / everything:.1f}" if everything else "", whole(without)] + precision_cells(size, covered >= everything, covered > 0) + [points(upper_bound_if_no_error(worst)) if covered > 0 else ""])
    print_table("text path: precision by product and group of companies",
                ["product", "group of companies", "correlation within a company", "reports read in the strata with such values", "expected lines", "percent of the values in strata with a sample",
                 "effective lines without the population correction"] + PRECISION_HEADER + ["upper bound if no error is found, a company counted as one line (percent)"], rows)

    def pair_table(title: str, variable: str, values: list[str], against_largest_only: bool) -> None:
        sizes = {value: effective_size(parts_of(strata, text, information, allocation, "agent_spot_check", lambda stratum: stratum["kind"] == "agent", variable, value), rho, False)[0] for value in values}
        values = [value for value in values if sizes[value] > 0]
        pairs = [(values[first], values[second]) for first in range(len(values)) for second in range(first + 1, len(values))]
        if against_largest_only and values:
            largest = max(values, key=lambda value: (sizes[value], value))
            pairs = [(largest, value) for value in values if value != largest]
        rows = []
        for one, two in pairs:
            larger, smaller = (one, two) if sizes[one] >= sizes[two] else (two, one)
            row = [f"{one} against {two}", larger, whole(sizes[larger]), smaller, whole(sizes[smaller])]
            for alpha in (ALPHA, ALPHA / max(1, len(pairs))):
                row += [points(detectable_higher_rate(rate, sizes[larger], sizes[smaller], alpha)) for rate in BASE_RATES_FOR_DIFFERENCES]
            rows.append(row)
        print_table(f"{title}, power {POWER:.0%}, correlation within a company {rho}, {len(pairs)} pairs",
                    ["pair", "the one with more effective lines (held at the base rate)", "its effective lines", "the other", "its effective lines"]
                    + [f"detectable rate of the other if the base is {rate:.0%} (percent)" for rate in BASE_RATES_FOR_DIFFERENCES]
                    + [f"the same with the level divided by the number of pairs: base {rate:.0%}" for rate in BASE_RATES_FOR_DIFFERENCES], rows)

    agent_companies = [company for stratum in strata if stratum["kind"] == "agent" for company in stratum["companies"]]
    pair_table("text path: smallest error rate of one version that can be told from another", "version", sorted({text[company]["version"] for company in agent_companies}), False)
    if scheme == "epochs":
        pair_table("text path: smallest error rate of one rule epoch that can be told from another", "rule epoch", sorted({information.get(company, {}).get("rule epoch", "") for company in agent_companies}), False)
    if scheme == "prompts":
        pair_table("text path: smallest error rate of a prompt version that can be told from the largest one", "prompt version", sorted({information.get(company, {}).get("prompt version", "") for company in agent_companies}), True)
    pair_table("text path: smallest error rate of one stretch of the run that can be told from another", "stretch of the run", sorted({information.get(company, {}).get("stretch of the run", "") for company in agent_companies}), False)

    domain_rows = []
    summary_domains = {}
    for product in TEXT_PRODUCTS:
        holders = [company for stratum in strata for company in stratum["companies"] if text[company]["values"][product]]
        variables = [(variable, sorted({key[2] for company in holders for key in text[company]["domains"] if key[0] == product and key[1] == variable})) for variable in UNIT_DOMAINS[product]]
        variables += [(variable, sorted({text[company][variable] for company in holders})) for variable in RECORD_DOMAINS]
        variables += [(variable, sorted({information.get(company, {}).get(variable, "") for company in holders})) for variable in INFO_DOMAINS]
        if product == "agent_spot_check":
            variables += [("version", sorted({text[company]["version"] for company in holders}))]
            variables += [(variable, sorted({information.get(company, {}).get(variable, "") for company in holders})) for variable in AGENT_DOMAINS[1:4]]
            variables.append((AGENT_DOMAINS[4], ["no", "yes"]))
        else:
            variables.append((ORDER_DOMAIN, ["first third", "middle third", "last third"]))
        for variable, values in variables:
            for value in values:
                parts = parts_of(strata, text, information, allocation, product, lambda stratum: True, variable, value)
                size, lines, covered, everything = effective_size(parts, rho, True)
                if everything <= 0:
                    continue
                with_values = sum(1 for company in holders if domain_count(text[company], information.get(company, {}), product, variable, value))
                sampled_companies = sum(allocation[stratum["label"]] * sum(1 for company in stratum["companies"] if domain_count(text[company], information.get(company, {}), product, variable, value)) / len(stratum["companies"]) for stratum in strata)
                domain_rows.append([product, variable, value, int(everything), with_values, f"{sampled_companies:.1f}", f"{lines:,.0f}", f"{100.0 * covered / everything:.1f}"] + precision_cells(size, covered >= everything, covered > 0))
                summary_domains[(product, variable, value)] = (size, lines, sampled_companies, covered >= everything)
    print_table(f"text path: precision by domain, correlation within a company {rho}",
                ["product", "feature", "value of the feature", "values in the frame of this run", "companies with such values", "expected companies with such values among those read", "expected lines",
                 "percent of the values in strata with a sample"] + PRECISION_HEADER, domain_rows)
    rows = []
    make_up = [("size_bucket", ("small", "medium", "large"), "record"), ("country_group", ("United States", "other country", "unknown"), "record"), ("report_form", ("10-K", "10-Q", "20-F", "40-F"), "record"),
               ("side", SIDES, "record"), ("price symbol", (SYMBOL_YES, SYMBOL_NO), "facts"), ("economy tier", ("monthly", "quarterly", "yearly", "none", "no country known"), "facts"),
               ("last periodic report", ("2010 or 2011", "2012 or later"), "facts")]
    for variable, values, source in make_up:
        for value in values:
            def has(company: str) -> bool:
                return (text[company][variable] if source == "record" else information.get(company, {}).get(variable, "")) == value
            population = sum(1 for stratum in strata for company in stratum["companies"] if has(company))
            expected = sum(allocation[stratum["label"]] * sum(1 for company in stratum["companies"] if has(company)) / len(stratum["companies"]) for stratum in strata)
            rows.append([variable, value, population, f"{expected:.1f}"])
    print_table("text path: expected make-up of the companies read", ["feature", "value", "companies in the strata", "expected among the companies read"], rows)
    lines_by_product = [expected_lines(product) for product in TEXT_PRODUCTS]
    print_table("text path: lines expected to differ from the second read, if that share of the lines is wrong", ["product", "expected lines"] + [f"if {rate:.0%} are wrong" for rate in ERROR_RATES],
                [[product, f"{lines:,.0f}"] + [f"{rate * lines:,.0f}" for rate in ERROR_RATES] for product, lines in zip(TEXT_PRODUCTS, lines_by_product)])
    characters_total = None
    if lengths is not None:
        rows = []
        totals = [0, 0, 0.0, 0.0, 0.0, 0]
        for stratum in strata:
            known = [lengths[company] for company in stratum["companies"] if company in lengths]
            sampled = allocation[stratum["label"]]
            if not known:
                rows.append([stratum["label"], len(stratum["companies"]), 0, "", "", sampled, "", "", ""])
                continue
            mean_rows, mean_characters = sum(length[0] for length in known) / len(known), sum(length[1] for length in known) / len(known)
            long_texts = sum(1 for length in known if length[0] > LONG_TEXT_ROWS)
            rows.append([stratum["label"], len(stratum["companies"]), len(known), f"{mean_rows:,.0f}", f"{mean_characters:,.0f}", sampled, f"{sampled * mean_characters / 1e6:.1f}", long_texts, f"{sampled * long_texts / len(known):.1f}"])
            totals = [totals[0] + len(stratum["companies"]), totals[1] + len(known), totals[2] + sampled, totals[3] + sampled * mean_characters / 1e6, totals[4] + sampled * long_texts / len(known), totals[5] + long_texts]
        rows.append(["all strata with a text length", totals[0], totals[1], "", "", f"{totals[2]:,.0f}", f"{totals[3]:.1f}", totals[5], f"{totals[4]:.1f}"])
        characters_total = totals[3]
        print_table("text path: length of the texts to read", ["stratum", "companies", "companies with a text length on file", "mean rows of a text", "mean characters of a text", "reports to read",
                                                              "expected characters to read (millions)", f"texts above {LONG_TEXT_ROWS:,} rows in the stratum", "expected such texts among the reports to read"], rows)
    agent_all = effective_size(parts_of(strata, text, information, allocation, "agent_spot_check", lambda stratum: stratum["kind"] == "agent"), rho, True)
    accepted_all = effective_size(parts_of(strata, text, information, allocation, "program_accepted", lambda stratum: stratum["kind"] in ("agent", "accepted only")), rho, True)
    return {"strata": len(strata), "strata sampled": sum(1 for stratum in strata if not stratum["whole"] and allocation[stratum["label"]] > 0), "reads": total_reads, "reads whole": reads_whole, "lines": lines_by_product,
            "agent all": agent_all, "accepted all": accepted_all, "domains": summary_domains, "characters": characters_total}


def print_tagged_plan(tagged: dict, information: dict, selection: str, goal: str, strata: list[dict], allocation: dict[str, int]) -> dict:
    """Prints the plan of the tagged path; returns a few figures for the summary."""
    rows = []
    for cell_key in sorted({key[1] for key in tagged["cells"]}):
        entries = [tagged["cells"][(side, cell_key)] for side in sides_of(selection) if (side, cell_key) in tagged["cells"]]
        every = [tagged["cells"][(side, cell_key)] for side in SIDES if (side, cell_key) in tagged["cells"]]
        rows.append(list(cell_key) + [sum(entry[0] for entry in every), len(set().union(*(entry[1] for entry in every))), sum(entry[0] for entry in entries),
                                      len(set().union(*(entry[1] for entry in entries))) if entries else 0, tagged_stratum(cell_key)])
    print_table("tagged path: cells and the stratum each goes to (before any cut or rule by the price symbol)",
                ["method group", "form group", "period group", "values on both sides", "companies on both sides", "values on the chosen side", "companies on the chosen side", "stratum"], rows)
    total = sum(stratum["values"] for stratum in strata)
    companies_of: dict[str, dict[str, int]] = {stratum["label"]: {} for stratum in strata}
    label_of_key = {key: stratum["label"] for stratum in strata for key in stratum["keys"]}
    for key, count in tagged["by_company"].items():
        label = label_of_key.get(key[:3])
        if label is not None:
            companies_of[label][key[3]] = companies_of[label].get(key[3], 0) + count
    all_companies = sorted({company for members in companies_of.values() for company in members}, key=company_order)
    third = {company: third_of_the_order(position, len(all_companies)) for position, company in enumerate(all_companies)}
    rows, parts = [], []
    pairs_total = 0.0
    for stratum in strata:
        count, sampled, members = stratum["values"], allocation[stratum["label"]], companies_of[stratum["label"]]
        pairs = sum(number * (number - 1) / 2 for number in members.values()) * sampled * (sampled - 1) / (count * (count - 1)) if count > 1 else 0.0
        pairs_total += pairs
        size = math.inf if sampled >= count else (sampled / (1.0 - sampled / count) if sampled else 0.0)
        parts.append((float(count), float(count), float(sampled)))
        rows.append([stratum["label"], count, len(members), f"{100.0 * count / total:.2f}", sampled, f"{pairs:.2f}"] + precision_cells(size, True, sampled > 0))
    whole_size = simple_effective_size(parts)[0]
    rows.append(["all strata, weighted by their values", total, len(all_companies), "100.00", sum(allocation.values()), f"{pairs_total:.2f}"] + precision_cells(whole_size))
    proportional = [(float(stratum["values"]), float(stratum["values"]), sum(allocation.values()) * stratum["values"] / total) for stratum in strata]
    rows.append(["for comparison: the same number of filings shared in proportion to the values", total, "", "100.00", sum(allocation.values()), ""] + precision_cells(simple_effective_size(proportional)[0]))
    print_table("tagged path: strata, allocation and precision", ["stratum", "values", "companies", "percent of the values", "filings to fetch and read", "expected pairs of sampled values of one company"] + PRECISION_HEADER, rows)
    if any(stratum["symbol"] for stratum in strata):
        rows = []
        for base in TAGGED_STRATA:
            members = [stratum for stratum in strata if stratum["base"] == base]
            if not members:
                continue
            with_symbol = sum(allocation[stratum["label"]] for stratum in members if stratum["symbol"] == "yes")
            without_symbol = sum(allocation[stratum["label"]] for stratum in members if stratum["symbol"] != "yes")
            size = simple_effective_size([(float(stratum["values"]), float(stratum["values"]), float(allocation[stratum["label"]])) for stratum in members])[0]
            rows.append([base, sum(stratum["values"] for stratum in members), sum(stratum["values"] for stratum in members if stratum["symbol"] == "yes"), with_symbol + without_symbol, with_symbol, without_symbol]
                        + precision_cells(size, True, with_symbol + without_symbol > 0))
        print_table("tagged path: the strata of method, form and period, their two parts by the price symbol taken together",
                    ["stratum of method, form and period", "values", "of them of companies with a price symbol", "filings to fetch and read", "of them for companies with a price symbol", "for companies without one"] + PRECISION_HEADER, rows)
    rows = []
    summary = {}
    domain_lists = [(variable, sorted({key[4] for key in tagged["domains"] if key[3] == variable})) for variable in TAGGED_UNIT_DOMAINS]
    domain_lists += [(variable, sorted({information.get(company, {}).get(variable, "") for company in all_companies})) for variable in INFO_DOMAINS]
    domain_lists.append((ORDER_DOMAIN, ["first third", "middle third", "last third"]))
    for variable, values in domain_lists:
        for value in values:
            parts = []
            for stratum in strata:
                if variable in TAGGED_UNIT_DOMAINS:
                    in_domain = sum(tagged["domains"].get(key + (variable, value), 0) for key in stratum["keys"])
                elif variable == ORDER_DOMAIN:
                    in_domain = sum(count for company, count in companies_of[stratum["label"]].items() if third[company] == value)
                else:
                    in_domain = sum(count for company, count in companies_of[stratum["label"]].items() if information.get(company, {}).get(variable, "") == value)
                parts.append((float(in_domain), float(stratum["values"]), float(allocation[stratum["label"]])))
            size, expected, covered, everything = simple_effective_size(parts)
            if everything > 0:
                rows.append([variable, value, int(everything), f"{expected:.1f}", f"{100.0 * covered / everything:.1f}"] + precision_cells(size, covered >= everything, covered > 0))
                summary[(variable, value)] = (size, expected)
    print_table("tagged path: precision by domain", ["feature", "value of the feature", "values in the frame of this run", "expected sampled values", "percent of the values in strata with a sample"] + PRECISION_HEADER, rows)
    return {"strata": len(strata), "reads": sum(allocation.values()), "whole": whole_size, "values": total, "domains": summary}


# ---------------------------------------------------------------------------------------------------------------------
# The draw (second pass over the frame) and the sample file
# ---------------------------------------------------------------------------------------------------------------------

def draw_rows(frame_path: str, selection: str, goal: str, strata: list[dict], text_allocation: dict[str, int], tagged_strata: list[dict], tagged_allocation: dict[str, int],
              seed_text: str, draw_name: str, information: dict, symbols: set[str]) -> list[list[str]]:
    """The rows of the sample table. Text path: the first n companies of each stratum by key, with every value of the
    three text products of those companies. Tagged path: the first n values of each stratum by key (bounded heaps)."""
    chosen: dict[str, tuple] = {}
    for position, stratum in enumerate(strata):
        sampled, size = text_allocation[stratum["label"]], len(stratum["companies"])
        for rank, (key, company) in enumerate(first_by_key(stratum["companies"], sampled, seed_text, draw_name, stratum["label"]), start=1):
            chosen[company] = (position, stratum["label"], size, sampled, rank, key)
    sizes = {stratum["label"]: stratum["values"] for stratum in tagged_strata}
    heaps: dict[str, list] = {stratum["label"]: [] for stratum in tagged_strata}

    def extras(row: dict[str, str]) -> list[str]:
        facts = information.get(row["company"], {})
        return ["" if facts.get("line") is None else str(facts["line"]), facts.get("prompt version", ""), facts.get("rule epoch", ""), facts.get("text_date_filed", ""),
                facts.get("price symbol", ""), facts.get("economy tier", ""), facts.get("last periodic report", ""), measure_fed(row["item"])]

    text_rows: list[tuple] = []
    with open(frame_path, encoding="utf-8", newline="") as handle:
        for number, row in enumerate(csv.DictReader(handle, delimiter="\t")):
            if number >= MAX_ROWS:
                raise ValueError("the frame has more rows than MAX_ROWS")
            if row["product"] == TAGGED_PRODUCT:
                if row["side"] not in sides_of(selection):
                    continue
                label = tagged_label(tagged_stratum(tagged_cell(row["version_or_method"], row["report_form"], row["period_bucket"])), row["company"] in symbols, goal)
                wanted = tagged_allocation.get(label, 0) if label is not None else 0
                if wanted <= 0:
                    continue
                key = order_key(seed_text, draw_name, label, row["unit_id"])
                entry = (-int(key, 16), row["unit_id"], key, [row[column] for column in FRAME_COLUMNS] + extras(row))
                if len(heaps[label]) < wanted:
                    heapq.heappush(heaps[label], entry)
                elif entry[0] > heaps[label][0][0]:
                    heapq.heapreplace(heaps[label], entry)
            elif row["company"] in chosen:
                position, label, size, sampled, rank, key = chosen[row["company"]]
                text_rows.append((position, rank, TEXT_PRODUCTS.index(row["product"]), row["unit_id"],
                                  ["text", label, str(size), "companies", str(sampled), f"{size / sampled:.6f}", str(rank), key, row["company"]] + [row[column] for column in FRAME_COLUMNS] + extras(row)))
    rows = [entry[4] for entry in sorted(text_rows, key=lambda entry: entry[:4])]
    for stratum in tagged_strata:
        label = stratum["label"]
        size, sampled = sizes[label], len(heaps[label])
        for rank, entry in enumerate(sorted(heaps[label], key=lambda entry: (entry[2], entry[1])), start=1):
            rows.append(["tagged", label, str(size), "values", str(sampled), f"{size / sampled:.6f}", str(rank), entry[2], entry[1]] + entry[3])
    return rows


def sample_lines(provenance: list[tuple[str, str]], rows: list[list[str]]) -> list[str]:
    lines = ["# sampled values for a correctness check of extracted company values; written by allocation_and_draw.py; lines that begin with '# ' are provenance, then a header line, then one row per sampled value"]
    lines += [f"# {label}\t{value}" for label, value in provenance]
    lines.append("\t".join(SAMPLE_COLUMNS))
    lines += ["\t".join(row) for row in rows]
    return lines


def print_sample_make_up(rows: list[list[str]]) -> None:
    position = {column: index for index, column in enumerate(SAMPLE_COLUMNS)}
    table: dict[tuple, list] = {}
    for row in rows:
        for feature in ("stratum", "product", "report_form", "size_bucket", "country_group", "side", "status", "period_bucket", "rule_epoch", "price_symbol", "economy_tier_of_the_address_country", "measure_fed"):
            cell = table.setdefault((row[position["path"]], feature, row[position[feature]]), [0, set()])
            cell[0] += 1
            cell[1].add(row[position["company"]])
    print_table("sample: make-up of the written sample (no outcome is involved)", ["path", "feature", "value", "sampled values", "companies"],
                [[key[0], key[1], key[2], cell[0], len(cell[1])] for key, cell in sorted(table.items())])


# ---------------------------------------------------------------------------------------------------------------------
# Coverage test on simulated errors, intervals of given counts, the correlation of a list of counts, self-test
# ---------------------------------------------------------------------------------------------------------------------

def pooled_floor(samples: list[tuple[int, list[tuple[int, int]]]], least: float) -> float:
    """The correlation used as the floor of an interval when it is taken from the check itself: the analysis-of-variance
    estimate over all companies read (all strata together), but never below `least`."""
    estimate = anova_icc([(lines, wrong) for _, sample in samples for lines, wrong in sample])
    return max(least, min(1.0, estimate)) if estimate is not None else least


def simulate_coverage(strata: list[dict], text: dict, information: dict, allocation: dict[str, int], repetitions: int, rates: list[float], rhos: list[float], floor_rhos: list[str], seed: int, widths_from: int) -> None:
    """SIMULATED errors on the real numbers of agent lines per company: does the proposed interval hold the true rate
    of the simulated population as often as it says? Errors: each company gets its own error probability from a beta
    distribution with the given mean (error rate) and intra-company correlation; its lines are then wrong
    independently with that probability. Companies are drawn at random within the strata, as many as allocated.
    A floor given as 'pooled' is the larger of 0.1 and the correlation estimated from all companies read in that
    repetition (pooled_floor)."""
    agent = [stratum for stratum in strata if stratum["kind"] == "agent" and allocation[stratum["label"]] > 0]
    versions = sorted({text[company]["version"] for stratum in agent for company in stratum["companies"]})
    scopes = [("all companies with an agent answer", None)] + [("version " + version, version) for version in versions]
    generator = random.Random(seed)
    rows = []
    for rate in rates:
        for rho in rhos:
            shape_one, shape_two = (rate * (1.0 - rho) / rho, (1.0 - rate) * (1.0 - rho) / rho) if rho > 0 else (0.0, 0.0)
            tallies = {(scope, floor): [0, 0.0, 0] for scope, _ in scopes for floor in floor_rhos}
            other = {scope: [0, 0.0, 0.0, 0, 0] for scope, _ in scopes}  # plain interval covers, sum of estimates, sum of truths, repetitions without a wrong line, repetitions counted
            for repetition in range(repetitions):
                drawn = []
                population = {scope: [0, 0] for scope, _ in scopes}
                for stratum in agent:
                    members = stratum["companies"]
                    lines = [text[company]["values"]["agent_spot_check"] for company in members]
                    wrong = []
                    for count in lines:
                        chance = generator.betavariate(shape_one, shape_two) if rho > 0 else rate
                        wrong.append(sum(1 for _ in range(count) if generator.random() < chance))
                    for index, company in enumerate(members):
                        for scope, version in scopes:
                            if version is None or text[company]["version"] == version:
                                population[scope][0] += lines[index]
                                population[scope][1] += wrong[index]
                    picked = generator.sample(range(len(members)), allocation[stratum["label"]])
                    drawn.append((len(members), [(members[index], lines[index], wrong[index]) for index in picked]))
                from_the_sample = pooled_floor([(size, [(lines, wrong) for _, lines, wrong in sample]) for size, sample in drawn], 0.1)
                for scope, version in scopes:
                    if population[scope][0] <= 0:
                        continue
                    samples = [(size, [(lines, wrong) if version is None or text[company]["version"] == version else (0, 0) for company, lines, wrong in sample]) for size, sample in drawn]
                    if not any(lines for _, sample in samples for lines, _ in sample):
                        continue
                    truth = population[scope][1] / population[scope][0]
                    estimate = estimate_rate(samples)
                    extra = other[scope]
                    extra[4] += 1
                    extra[1] += estimate["rate"]
                    extra[2] += truth
                    extra[3] += estimate["wrong"] == 0
                    spread = normal_quantile(1.0 - ALPHA / 2.0) * math.sqrt(estimate["variance"])
                    extra[0] += estimate["rate"] - spread <= truth <= estimate["rate"] + spread
                    for floor in floor_rhos:
                        size, count = interval_size_and_count(estimate, from_the_sample if floor == "pooled" else float(floor))
                        tally = tallies[(scope, floor)]
                        tally[0] += abs(truth - estimate["rate"]) < 1e-12 if math.isinf(size) else clopper_pearson_covers(truth, count, size)
                        if repetition < widths_from:
                            lower, upper = (estimate["rate"], estimate["rate"]) if math.isinf(size) else clopper_pearson(count, size)
                            tally[1] += (upper - lower) / 2.0
                            tally[2] += 1
            for scope, version in scopes:
                extra = other[scope]
                if not extra[4]:
                    continue
                chooser = lambda stratum: stratum["kind"] == "agent"
                parts = parts_of(strata, text, information, allocation, "agent_spot_check", chooser) if version is None else parts_of(strata, text, information, allocation, "agent_spot_check", chooser, "version", version)
                planned = effective_size(parts, rho, True)[0]
                for floor in floor_rhos:
                    tally = tallies[(scope, floor)]
                    rows.append(["simulated", scope, f"{rate:.0%}", f"{rho}", "0.1 or the estimate from all companies read, whichever is larger" if floor == "pooled" else floor, extra[4], f"{100.0 * tally[0] / extra[4]:.1f}", f"{100.0 * tally[1] / tally[2]:.2f}" if tally[2] else "", tally[2],
                                 points(half_width_at_expectation(rate, planned)), f"{100.0 * extra[0] / extra[4]:.1f}", f"{100.0 * extra[3] / extra[4]:.1f}", f"{100.0 * (extra[1] - extra[2]) / extra[4]:+.3f}"])
    print_table(f"SIMULATED errors: coverage of the 95% interval for the agent_spot_check error rate (random generator seed {seed})",
                ["kind of data", "group of companies", "error rate put in", "correlation within a company put in", "correlation used as the floor of the interval", "repetitions",
                 "intervals that hold the true rate (percent)", "mean half-width (points)", "repetitions behind the mean half-width", "planned half-width at that rate and correlation (points)",
                 "for comparison: estimate plus or minus 1.96 standard errors holds the true rate (percent)", "repetitions with no wrong line in the sample (percent)", "mean of estimate minus truth (points)"], rows)


def print_known_counts(text_of_counts: str) -> None:
    rows = []
    for part in text_of_counts.split(";"):
        if part.strip():
            label, wrong, size = part.rsplit(":", 2)
            lower, upper = clopper_pearson(int(wrong), int(size))
            rows.append([label.strip(), int(wrong), int(size), f"{100.0 * int(wrong) / int(size):.1f}", f"{100.0 * lower:.1f}", f"{100.0 * upper:.1f}"])
    print_table("counts given on the command line, with their 95% Clopper-Pearson intervals (the counts are not made by this program)", ["what was counted", "differing or wrong", "of", "percent", "lower end (percent)", "upper end (percent)"], rows)


def print_icc(text: dict, product: str, companies_text: str, errors_text: str) -> None:
    companies = [name.strip() for name in companies_text.split(",") if name.strip()]
    errors = {}
    for part in errors_text.split(","):
        if part.strip():
            name, _, count = part.partition(":")
            errors[name.strip()] = int(count)
    clusters = [(text[company]["values"][product] if company in text else 0, errors.get(company, 0)) for company in companies]
    value = anova_icc(clusters)
    print_table("intra-cluster correlation of a list of counts (lines per company from the frame, wrong lines as given on the command line)",
                ["product", "companies named", "companies found in the frame", "lines", "wrong lines as given", "companies with a wrong line", "share wrong (percent)", "correlation within a company (analysis of variance)"],
                [[product, len(companies), sum(1 for company in companies if company in text), sum(lines for lines, _ in clusters), sum(wrong for _, wrong in clusters), sum(1 for _, wrong in clusters if wrong),
                  f"{100.0 * sum(wrong for _, wrong in clusters) / max(1, sum(lines for lines, _ in clusters)):.1f}", "cannot be worked out" if value is None else f"{value:.3f}"]])


def self_test(plant_error: bool) -> int:
    """Tests of the pure functions against values worked out another way. Prints one line per test; returns the number of failures."""
    results = []

    def check(name: str, passed: bool) -> None:
        results.append((name, bool(passed)))

    def binomial_cdf(count: int, size: int, rate: float) -> float:
        return sum(math.comb(size, k) * rate ** k * (1.0 - rate) ** (size - k) for k in range(count + 1))

    check("incomplete beta: I_x(1,1) = x", abs(regularized_incomplete_beta(1, 1, 0.37) - 0.37) < 1e-12)
    check("incomplete beta: I_x(a,1) = x^a", abs(regularized_incomplete_beta(3.5, 1, 0.6) - 0.6 ** 3.5) < 1e-12)
    check("incomplete beta: I_x(1,b) = 1-(1-x)^b", abs(regularized_incomplete_beta(1, 7.25, 0.2) - (1 - 0.8 ** 7.25)) < 1e-12)
    check("incomplete beta: symmetric case is one half", abs(regularized_incomplete_beta(40, 40, 0.5) - 0.5) < 1e-12)
    lower, upper = clopper_pearson(3, 50)
    check("Clopper-Pearson upper end against the binomial sum", abs(binomial_cdf(3, 50, upper) - ALPHA / 2) < 1e-9)
    check("Clopper-Pearson lower end against the binomial sum", abs((1 - binomial_cdf(2, 50, lower)) - ALPHA / 2) < 1e-9)
    check("Clopper-Pearson with no error: closed form", abs(clopper_pearson(0, 80)[1] - (1 - 0.025 ** (1 / 80))) < 1e-10 and clopper_pearson(0, 80)[0] == 0.0)
    check("Clopper-Pearson with only errors: closed form", abs(clopper_pearson(30, 30)[0] - 0.025 ** (1 / 30)) < 1e-10 and clopper_pearson(30, 30)[1] == 1.0)
    check("upper bound if no error equals the Clopper-Pearson upper end", abs(upper_bound_if_no_error(123.0) - clopper_pearson(0, 123)[1]) < 1e-10)
    check("covers() agrees with the bounds", all(clopper_pearson_covers(rate, 4, 61.5) == (clopper_pearson(4, 61.5)[0] <= rate <= clopper_pearson(4, 61.5)[1]) for rate in (0.001, 0.02, 0.07, 0.15, 0.2, 0.4)))
    z = normal_quantile(0.975)
    check("Wilson interval against its formula solved as an equation", all(abs(abs(0.1 - end) - z * math.sqrt(end * (1 - end) / 200)) < 1e-9 for end in wilson_interval(0.1, 200)))
    check("Student t: one degree of freedom is the Cauchy distribution", abs(student_t_quantile(0.975, 1) - math.tan(math.pi * 0.475)) < 1e-7)
    check("Student t: two degrees of freedom, closed form", abs(student_t_quantile(0.975, 2) - 0.95 / math.sqrt(0.5 * (1 - 0.95 ** 2))) < 1e-7)
    check("Student t: many degrees of freedom is the normal", abs(student_t_quantile(0.975, 5e6) - z) < 1e-5)
    rate = detectable_higher_rate(0.05, 400, 300)
    need = z * math.sqrt((400 * 0.05 + 300 * rate) / 700 * (1 - (400 * 0.05 + 300 * rate) / 700) * (1 / 400 + 1 / 300)) + normal_quantile(POWER) * math.sqrt(0.05 * 0.95 / 400 + rate * (1 - rate) / 300)
    check("detectable rate solves its equation", abs((rate - 0.05) - need) < 1e-7)
    check("detectable rate: none for tiny groups", detectable_higher_rate(0.05, 1.5, 1.5) is None)
    check("correlation: all lines of a company alike gives 1", abs(anova_icc([(4, 4), (4, 0), (4, 4), (4, 0)]) - 1.0) < 1e-12)
    check("correlation: a hand-worked example", abs(anova_icc([(8, 2)] * 3 + [(8, 1)] * 4 + [(8, 0)] * 8) - ((7 / 6) / 14 - 8 / 105) / ((7 / 6) / 14 + 7 * 8 / 105)) < 1e-12)
    size, lines, covered, everything = effective_size([(600.0, 3600.0, 100.0, 20.0)], 0.0, False)
    check("effective size: no correlation, no correction, equals the expected lines", abs(size - 120.0) < 1e-9 and abs(lines - 120.0) < 1e-9 and covered == everything == 600.0)
    check("effective size: correlation 1 with equal companies counts companies", abs(effective_size([(600.0, 3600.0, 100.0, 20.0)], 1.0, False)[0] - 20.0) < 1e-9)
    check("effective size: a stratum read whole has no sampling error", math.isinf(effective_size([(600.0, 3600.0, 100.0, 100.0)], 0.3, True)[0]))
    check("effective size: two strata, by hand", abs(effective_size([(100.0, 100.0, 100.0, 10.0), (300.0, 900.0, 100.0, 30.0)], 0.0, False)[0] - 1.0 / (0.25 ** 2 / 10 + 0.75 ** 2 / 90)) < 1e-9)
    check("simple effective size: one stratum with the population correction", abs(simple_effective_size([(1000.0, 1000.0, 100.0)])[0] - 100 / 0.9) < 1e-9)
    check("simple effective size: a domain inside two strata, by hand", abs(simple_effective_size([(50.0, 100.0, 10.0), (0.0, 400.0, 20.0), (150.0, 300.0, 30.0)])[0] - 1.0 / (0.25 ** 2 * 0.9 / 5 + 0.75 ** 2 * 0.9 / 15)) < 1e-9)
    estimate = estimate_rate([(10, [(2, 1), (4, 0), (2, 1), (4, 2)]), (6, [(3, 0), (3, 0), (3, 3)])])
    by_hand_rate = (10 / 4 * 4 + 6 / 3 * 3) / (10 / 4 * 12 + 6 / 3 * 9)
    residual_one = [1 - by_hand_rate * 2, -by_hand_rate * 4, 1 - by_hand_rate * 2, 2 - by_hand_rate * 4]
    residual_two = [-by_hand_rate * 3, -by_hand_rate * 3, 3 - by_hand_rate * 3]
    by_hand_variance = (100 * (1 - 4 / 10) * statistics.variance(residual_one) / 4 + 36 * (1 - 3 / 6) * statistics.variance(residual_two) / 3) / (10 / 4 * 12 + 6 / 3 * 9) ** 2
    check("estimate: rate by hand", abs(estimate["rate"] - by_hand_rate) < 1e-12 and estimate["lines"] == 21 and estimate["wrong"] == 7 and estimate["degrees"] == 5)
    check("estimate: variance by hand", abs(estimate["variance"] - by_hand_variance) < 1e-12)
    none_wrong = estimate_rate([(50, [(5, 0)] * 10)])
    check("interval with no wrong line: floor 0 counts lines, floor 1 counts companies", abs(rate_interval(none_wrong, 0.0)[1] - upper_bound_if_no_error(50 / 0.8)) < 1e-9 and abs(rate_interval(none_wrong, 1.0)[1] - upper_bound_if_no_error(10 / 0.8)) < 1e-9)
    check("interval of a sample read whole is the rate itself", rate_interval(estimate_rate([(3, [(2, 1), (2, 0), (2, 0)])]), 0.1) == (1 / 6, 1 / 6))
    allocation = allocate({"a": 9.0, "b": 1.0, "c": 4.0}, {"a": 50, "b": 3, "c": 5}, {"a": 2, "b": 2, "c": 2}, 30)
    check("allocation: adds up, keeps floors and caps", sum(allocation.values()) == 30 and allocation == {"a": 23, "b": 2, "c": 5})
    check("allocation: never more than there is", allocate({"a": 1.0, "b": 1.0}, {"a": 3, "b": 4}, {"a": 2, "b": 2}, 100) == {"a": 3, "b": 4})
    check("allocation: proportional when nothing binds", allocate({"a": 1.0, "b": 3.0}, {"a": 100, "b": 100}, {"a": 0, "b": 0}, 40) == {"a": 10, "b": 30})
    check("allocation: largest remainders", allocate({"a": 1.0, "b": 1.0, "c": 1.0}, {"a": 9, "b": 9, "c": 9}, {"a": 0, "b": 0, "c": 0}, 10) == {"a": 4, "b": 3, "c": 3})
    check("forms: three strata when every cell is large enough", merge_forms({"10-K": 108, "10-Q": 17, "20-F": 19, "40-F": 5}, 12) == {"10-K": "10-K", "10-Q": "10-Q", "20-F": "20-F or 40-F", "40-F": "20-F or 40-F"})
    check("forms: a small 10-Q cell joins 10-K", merge_forms({"10-K": 67, "10-Q": 3, "20-F": 46, "40-F": 16}, 12) == {"10-K": "10-K or 10-Q", "10-Q": "10-K or 10-Q", "20-F": "20-F or 40-F", "40-F": "20-F or 40-F"})
    check("forms: a small foreign cell makes one stratum", set(merge_forms({"10-K": 24, "10-Q": 6, "20-F": 5}, 12).values()) == {"all forms"})
    check("forms: no foreign report, 10-K alone", merge_forms({"10-K": 30}, 12) == {"10-K": "10-K"})
    check("tagged strata: every cell goes to a listed stratum", all(tagged_stratum((method, form, period)) in TAGGED_STRATA for method in ("1", "2", "3", "4", "5 to 9") for form in ("10-K", "20-F or 40-F", "amendment, transition report or other form") for period in ("to 2011", "2012 to 2020", "2021 to 2026", "unknown")))
    check("tagged cell: an amended 10-K of method 7", tagged_cell("7 calculated: income before tax minus income tax", "10-K/A", "2010-2011") == ("5 to 9", "amendment, transition report or other form", "to 2011"))
    check("tagged stratum: method 1, 10-K, 2016-2020", tagged_stratum(tagged_cell("1 read: net income", "10-K", "2016-2020")) == TAGGED_STRATA[1])
    check("tagged label under the goal settings", tagged_label("s", False, "eligible") is None and tagged_label("s", True, "eligible") == "s" and tagged_label("s", True, "ignore") == "s" and tagged_label("s", False, "strata") == "s / no price symbol")
    check("lines of a prompt version", parse_lines("3, 11, 38-39, 51-53") == {3, 11, 38, 39, 51, 52, 53})
    check("rule epochs at their boundaries", [rule_epoch("v1 first task file", 50), rule_epoch("v2 x", 191), rule_epoch("v2 x", 192), rule_epoch("v3 x", 246), rule_epoch("v3 x", 878), rule_epoch("v3 x", 1013)] == list(EPOCHS))
    two_versions = [{"lines": {1, 2, 3}, "first": "2026-11-26T13:09:58", "last": "2026-11-26T13:14:15", "label": "old"}, {"lines": {2}, "first": "2026-11-26T13:18:17", "last": "2026-11-26T13:18:56", "label": "new"}]
    check("prompt version of an answer: by the launch time, else the latest", prompt_version_of(2, "2026-11-26T13:18:30", two_versions) == (two_versions[1], True) and prompt_version_of(2, "2026-11-26T14:00:00", two_versions) == (two_versions[1], False)
          and prompt_version_of(1, "2026-11-26T13:10:00", two_versions) == (two_versions[0], True) and prompt_version_of(9, "2026-11-26T13:10:00", two_versions) == (None, False))
    check("stretch of the run and rule on bank revenue", stretch_of_the_run(238) == "lines 1 to 238" and stretch_of_the_run(239) == "lines 239 to 510" and stretch_of_the_run(511) == "lines 511 and later"
          and bank_rule_period(238).endswith("no rule yet") and bank_rule_period(246).endswith("interim rule") and bank_rule_period(247).endswith("ruling in force"))
    check("measure fed by an item", measure_fed("net_income") == measure_fed("profit") == MEASURE_CLASS["C01"] and measure_fed("revenue") == MEASURE_CLASS["C11"] and measure_fed("interest_or_investment_income") == MEASURE_CLASS["H02"] and measure_fed("x") == "not in the measures register")
    check("fiscal year end against the window", [fiscal_year_window(f"tagged_profit|1|{year}-05-31|10-K|2011-07-13") for year in (2009, 2010, 2025, 2026)] == ["fiscal year end before 2010", "fiscal year end 2010 to 2025", "fiscal year end 2010 to 2025", "fiscal year end after 2025"])
    check("last report and third of the order", last_report_group("2011Q4") == "2010 or 2011" and last_report_group("2012Q1") == "2012 or later" and last_report_group("") == "not on file"
          and [third_of_the_order(position, 9) for position in (0, 2, 3, 5, 6, 8)] == ["first third", "first third", "middle third", "middle third", "last third", "last third"])
    check("key: the construction of the split tool", order_key("seed", "name", "stratum", "unit") == hashlib.sha256(b"seed|name|stratum|unit").hexdigest())
    units = [str(number) for number in range(1, 200)]
    by_sort = first_by_key(units, 7, "a seed for the self-test only", "draw", "stratum")
    heap: list = []
    for unit in units:
        key = order_key("a seed for the self-test only", "draw", "stratum", unit)
        entry = (-int(key, 16), unit, key)
        if len(heap) < 7:
            heapq.heappush(heap, entry)
        elif entry[0] > heap[0][0]:
            heapq.heapreplace(heap, entry)
    check("draw: the bounded heap gives the same units as sorting all keys", sorted((entry[2], entry[1]) for entry in heap) == by_sort)
    check("draw: another seed text gives another order", first_by_key(units, 7, "another seed", "draw", "stratum") != by_sort)
    check("budget scaling: a half rounds up", scaled_budget(100, 1, 8) == 13 and scaled_budget(240, 0, 5) == 0)
    toy_text = {str(number): {"side": "training", "report_form": "10-K" if number % 4 else "20-F", "size_bucket": "large", "country_group": "unknown", "version": "v2",
                              "values": {"agent_spot_check": 3 if number <= 30 else 0, "program_accepted": 2, "pattern_reader": 5}, "domains": {}} for number in range(1, 61)}
    toy_information = {str(number): {"price symbol": SYMBOL_YES if number % 10 == 0 else SYMBOL_NO, "in_run": "yes", "line": number, "rule epoch": EPOCHS[1], "prompt version": "p05"} for number in range(1, 61)}
    toy_strata, _ = build_text_strata(toy_text, toy_information, "training", 12, "epochs", (), "whole", 8)
    check("text strata: every company in one stratum; companies with a price symbol read whole", sorted(company for stratum in toy_strata for company in stratum["companies"]) == sorted(toy_text)
          and all(stratum["whole"] == (stratum["symbol"] == "yes") for stratum in toy_strata) and sum(len(stratum["companies"]) for stratum in toy_strata if stratum["whole"]) == 6)
    toy_allocation = allocate_text(toy_strata, toy_text, 20, 0.5, 0, 1.0)
    check("text allocation: strata read whole on top of the budget", sum(toy_allocation.values()) == 26 and all(toy_allocation[stratum["label"]] == len(stratum["companies"]) for stratum in toy_strata if stratum["whole"]))
    eligible_strata, _ = build_text_strata(toy_text, toy_information, "training", 12, "versions", (15,), "eligible", 0)
    check("text strata: only companies with a price symbol when that is the rule; cut at a line of the order", sum(len(stratum["companies"]) for stratum in eligible_strata) == 6
          and {stratum["group"] for stratum in eligible_strata if stratum["kind"] == "agent"} == {"agent v2, lines to 15", "agent v2, lines from 16"})
    check("names of the stretches of the order file", [stretch_label(index, (238, 510)) for index in range(3)] == ["lines to 238", "lines 239 to 510", "lines from 511"])
    if plant_error:
        check("PLANTED ERROR (this line must fail): Clopper-Pearson with no error in 80", abs(clopper_pearson(0, 80)[1] - (1 - 0.05 ** (1 / 80))) < 1e-10)
    for name, passed in results:
        print(f"self-test | {name} | {'pass' if passed else 'FAIL'}")
    failures = sum(1 for _, passed in results if not passed)
    print(f"self-test | tests | {len(results)} | failures | {failures}")
    return failures


# ---------------------------------------------------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------------------------------------------------

def parse_arguments(argv: list[str]) -> argparse.Namespace:
    here = os.path.dirname(os.path.abspath(__file__))
    variant = os.path.dirname(os.path.dirname(here))
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--frame", default=os.path.join(here, "sampling frame - units.tsv"))
    parser.add_argument("--features", default=os.path.join(here, "company features.tsv"))
    parser.add_argument("--prompt-versions", default=os.path.join(here, "spot-check prompt versions by line.tsv"))
    parser.add_argument("--economy", default=os.path.join(here, "economic data on disk by country.tsv"))
    parser.add_argument("--ticker-key", default=os.path.join(variant, "Processed data", "Ticker to company key", "key.tsv"))
    parser.add_argument("--strata-counts", default=None, help="optional: compare the counts made here with this file")
    parser.add_argument("--texts-written", default=None, help="optional: the table 'texts written.tsv' of the run, for the length of the texts")
    parser.add_argument("--side", choices=("training", "test", "pooled"), help="which side of the master split is sampled; 'pooled' ignores the side. The student decides; there is no default")
    parser.add_argument("--option", choices=sorted(OPTIONS), help="A, B or C: on the training side " + ", ".join(f"{name} {text}+{tagged}" for name, (text, tagged) in sorted(OPTIONS.items())) + " (report texts drawn at random + tagged filings); scaled to the chosen side; strata read whole come on top")
    parser.add_argument("--text-reads", type=int, default=None, help="instead of --option: report texts to draw at random on the chosen side (strata read whole come on top)")
    parser.add_argument("--tagged-reads", type=int, default=None, help="instead of --option: tagged filings to fetch and read on the chosen side")
    parser.add_argument("--agent-strata", choices=("versions", "epochs", "prompts"), default="epochs", help="how the spot-check run is cut: the 4 versions of the frame, the 6 rule epochs (default), or the 15 prompt versions")
    parser.add_argument("--order-breaks", default="", help="lines of the order file after which a new stratum of an agent group begins, separated by commas (default: none), for example 510")
    parser.add_argument("--goal", choices=("ignore", "strata", "whole", "eligible"), default="whole",
                        help="use for the research goal: 'ignore' (only reported), 'strata' (the price symbol cuts the strata of both paths), 'whole' (as strata, and the text-path companies with a price symbol are read whole; default), 'eligible' (only companies with a price symbol are in the frame)")
    parser.add_argument("--symbol-weight", type=float, default=1.0, help="with --goal strata or whole: the allocation weight of a sampled stratum of companies with a price symbol is multiplied by this (default 1)")
    parser.add_argument("--read-whole-up-to", type=int, default=8, help="an agent group with at most this many companies is read whole (default 8)")
    parser.add_argument("--pattern-only-reads", type=int, default=0, help="extra reads for the companies of the run whose only product is the pattern reader (default 0)")
    parser.add_argument("--min-stratum-companies", type=int, default=12, help="a form cell with fewer companies is merged (default 12)")
    parser.add_argument("--power", type=float, default=0.5, help="0: equal shares for the groups, 1: in proportion to their values, 0.5: square roots (default)")
    parser.add_argument("--rho", type=float, default=0.1, help="correlation between two values of one company assumed for planning (default 0.1)")
    parser.add_argument("--seed-text", default=None, help="the student's seed text; used only together with --write-sample or --verify-sample")
    parser.add_argument("--draw-name", default="extraction check", help="second part of the key, like the split name of the split tool")
    parser.add_argument("--write-sample", default=None, metavar="PATH", help="write the sample table to this new path; refused if the path exists")
    parser.add_argument("--verify-sample", default=None, metavar="PATH", help="build the sample table again and compare it with this file; writes nothing")
    parser.add_argument("--simulate-coverage", type=int, default=0, metavar="REPETITIONS", help="coverage test of the interval on SIMULATED errors")
    parser.add_argument("--simulate-rates", default="0.02,0.05,0.10")
    parser.add_argument("--simulate-rhos", default="0.1,0.3")
    parser.add_argument("--simulate-floors", default="0,0.1,pooled,1", help="correlations used as the floor of the interval; 'pooled' is the larger of 0.1 and the estimate from all companies read")
    parser.add_argument("--simulation-seed", type=int, default=20261127, help="seed of the random generator of the simulation only; the draw uses no random generator")
    parser.add_argument("--simulation-widths-from", type=int, default=200, help="how many of the repetitions also give the width of the interval")
    parser.add_argument("--known-counts", default="", help="'what:wrong:of' entries separated by semicolons; prints their exact intervals")
    parser.add_argument("--icc-product", default="pattern_reader")
    parser.add_argument("--icc-companies", default="", help="company numbers separated by commas")
    parser.add_argument("--icc-errors", default="", help="company:wrong lines, separated by commas; companies not named have none")
    parser.add_argument("--usd-per-read", type=float, default=None, help="optional: a cost per report read in USD; the summary then shows the reads of the text path times this figure")
    parser.add_argument("--seconds-per-read", type=float, default=None, help="optional: seconds per report read; the summary then shows the hours for the reads of the text path, one after the other")
    parser.add_argument("--summary-only", action="store_true", help="print only the settings and the summary of the run")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--plant-error", action="store_true", help="with --self-test: add one test that must fail")
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    arguments = parse_arguments(argv)
    if arguments.self_test:
        return 1 if self_test(arguments.plant_error) else 0
    if arguments.side is None:
        print("refused | --side is needed (training, test or pooled); the student decides it")
        return 2
    custom = arguments.text_reads is not None or arguments.tagged_reads is not None
    if custom == (arguments.option is not None):
        print("refused | give either --option or both of --text-reads and --tagged-reads")
        return 2
    if custom and (arguments.text_reads is None or arguments.tagged_reads is None or arguments.text_reads < 0 or arguments.tagged_reads < 0):
        print("refused | --text-reads and --tagged-reads are both needed and may not be negative")
        return 2
    try:
        breaks = tuple(sorted({int(part) for part in arguments.order_breaks.split(",") if part.strip()}))
    except ValueError:
        print("refused | --order-breaks must be whole numbers separated by commas")
        return 2
    if not 0.0 <= arguments.rho <= 1.0 or arguments.power < 0 or arguments.min_stratum_companies < 1 or arguments.pattern_only_reads < 0 or arguments.symbol_weight <= 0 or arguments.read_whole_up_to < 0:
        print("refused | --rho must lie between 0 and 1; --power, --pattern-only-reads and --read-whole-up-to may not be negative; --min-stratum-companies must be at least 1; --symbol-weight must be above 0")
        return 2
    if not 0 <= arguments.simulate_coverage <= MAX_SIMULATION_REPETITIONS:
        print(f"refused | --simulate-coverage must lie between 0 and {MAX_SIMULATION_REPETITIONS}")
        return 2
    for path in (arguments.frame, arguments.features, arguments.prompt_versions, arguments.economy, arguments.ticker_key):
        if not os.path.isfile(path):
            print(f"refused | a file to read is missing | {path}")
            return 2
    drawing = arguments.write_sample is not None or arguments.verify_sample is not None
    if drawing:
        if arguments.write_sample is not None and arguments.verify_sample is not None:
            print("refused | give --write-sample or --verify-sample, not both")
            return 2
        if arguments.seed_text is None or not arguments.seed_text.strip() or any(mark in arguments.seed_text + arguments.draw_name for mark in "\t\n\r"):
            print("refused | a seed text is needed (not empty, no tab or line break); the student chooses it")
            return 2
        if arguments.write_sample is not None:
            if os.path.lexists(arguments.write_sample):
                print(f"refused | the path exists; this program replaces nothing | {arguments.write_sample}")
                return 2
            if not os.path.isdir(os.path.dirname(os.path.abspath(arguments.write_sample))):
                print(f"refused | the folder of the path does not exist; this program makes no folder | {arguments.write_sample}")
                return 2

    features = read_features(arguments.features)
    versions = read_prompt_versions(arguments.prompt_versions)
    tiers = {row["country"]: row["tier"] for row in read_table(arguments.economy, ("country", "tier"))}
    key_rows = read_table(arguments.ticker_key, ("company_number",))
    symbols = {row["company_number"] for row in key_rows}
    information, unsettled = company_information(features, symbols, tiers, versions)
    scan = scan_frame(arguments.frame, symbols)
    text, tagged = scan["text"], scan["tagged"]
    ordered_text = sorted(text, key=company_order)
    for position, company in enumerate(ordered_text):
        information.setdefault(company, {"price symbol": SYMBOL_YES if company in symbols else SYMBOL_NO, "economy tier": "no country known", "last periodic report": "not on file", "line": None})[ORDER_DOMAIN] = third_of_the_order(position, len(ordered_text))
    hashes = {name: sha256_of(path) for name, path in (("frame", arguments.frame), ("features", arguments.features), ("prompt versions", arguments.prompt_versions), ("economy", arguments.economy), ("ticker key", arguments.ticker_key))}

    def text_strata_for(selection: str, goal: str) -> tuple[list[dict], list[tuple]]:
        return build_text_strata(text, information, selection, arguments.min_stratum_companies, arguments.agent_strata, breaks, goal, arguments.read_whole_up_to)

    strata, cells = text_strata_for(arguments.side, arguments.goal)

    def in_scope(selection: str) -> int:
        return sum(len(stratum["companies"]) for stratum in text_strata_for(selection, "ignore")[0] if stratum["kind"] in ("agent", "accepted only"))

    def tagged_total(selection: str) -> int:
        return sum(stratum["values"] for stratum in build_tagged_strata(tagged, selection, "ignore"))

    tagged_strata = build_tagged_strata(tagged, arguments.side, arguments.goal)
    if custom:
        text_budget, tagged_budget, option_text = arguments.text_reads, arguments.tagged_reads, "own numbers"
    else:
        base_text, base_tagged = OPTIONS[arguments.option]
        text_budget = scaled_budget(base_text, in_scope(arguments.side), in_scope("training"))
        tagged_budget = scaled_budget(base_tagged, tagged_total(arguments.side), tagged_total("training"))
        option_text = f"{arguments.option} (training side: {base_text} report texts drawn at random and {base_tagged} tagged filings)"
    text_allocation = allocate_text(strata, text, text_budget, arguments.power, arguments.pattern_only_reads, arguments.symbol_weight)
    tagged_allocation = allocate_tagged(tagged_strata, tagged_budget, arguments.power, arguments.symbol_weight)
    pool_strata = sum(1 for stratum in strata if not stratum["whole"] and stratum["kind"] in ("agent", "accepted only"))

    print_table("inputs and settings", ["label", "value"], [
        ["frame", os.path.basename(arguments.frame)], ["frame, SHA-256 (first 16 of 64)", hashes["frame"][:16]], ["frame, rows read", scan["rows"]],
        ["company features", os.path.basename(arguments.features)], ["company features, SHA-256 (first 16 of 64)", hashes["features"][:16]], ["companies in the features", len(features)],
        ["prompt versions", os.path.basename(arguments.prompt_versions)], ["prompt versions, SHA-256 (first 16 of 64)", hashes["prompt versions"][:16]], ["prompt versions in the table", len(versions)],
        ["economy table", os.path.basename(arguments.economy)], ["economy table, SHA-256 (first 16 of 64)", hashes["economy"][:16]], ["countries in the economy table", len(tiers)],
        ["ticker key", os.path.basename(arguments.ticker_key)], ["ticker key, SHA-256 (first 16 of 64)", hashes["ticker key"][:16]], ["rows of the ticker key", len(key_rows)], ["companies with a symbol in the ticker key", len(symbols)],
        ["companies of the text path in the frame", len(text)], ["rows of the frame that contradict an earlier row of the same company (side, form, size, country or version)", scan["conflicts"]],
        ["side", arguments.side], ["option", option_text], ["cut of the spot-check run", arguments.agent_strata], ["breaks along the order file", ", ".join(str(line) for line in breaks) or "none"],
        ["use for the research goal", arguments.goal], ["weight of a sampled stratum of companies with a price symbol", arguments.symbol_weight], ["an agent group is read whole up to this many companies", arguments.read_whole_up_to],
        ["companies in the scope of the text budget on this side (agent groups and accepted only, before any rule by the price symbol)", in_scope(arguments.side)], ["the same on the training side", in_scope("training")],
        ["report texts to draw at random on this side", text_budget], ["report texts in strata read whole, on top", sum(len(stratum["companies"]) for stratum in strata if stratum["whole"])],
        ["report texts to read in all", sum(text_allocation.values())], ["extra reads for pattern only, in run", arguments.pattern_only_reads],
        ["tagged values on this side (before any rule by the price symbol)", tagged_total(arguments.side)], ["tagged values on the training side", tagged_total("training")], ["tagged filings to fetch and read on this side", tagged_budget],
        ["least companies in a form cell before it is merged", arguments.min_stratum_companies], ["power of the allocation", arguments.power], ["correlation within a company assumed for planning", arguments.rho],
        ["least companies per sampled text stratum", TEXT_FLOOR], ["sampled text strata that share the budget", pool_strata], ["budget below the least per stratum", text_budget < TEXT_FLOOR * pool_strata],
        ["least values per tagged stratum of method, form and period", TAGGED_FLOOR], ["least values per part when such a stratum is cut in two by the price symbol", TAGGED_FLOOR // 2],
        ["confidence level of every interval (percent)", f"{100 * (1 - ALPHA):.0f}"]])
    lengths = None
    if arguments.texts_written:
        lengths = {row["cik"]: (int(row["rows"]), int(row["characters"])) for row in read_table(arguments.texts_written, ("cik", "rows", "characters"))}
    if not arguments.summary_only:
        print_frame_counts(scan, arguments.strata_counts)
        print_versions(scan, information, versions, unsettled)
        print_goal_use(scan, information)
        if lengths is not None:
            rows_sorted = sorted(length[0] for length in lengths.values())
            characters_sorted = sorted(length[1] for length in lengths.values())
            print_table("texts of the run: length", ["texts", "median rows", "highest rows", f"texts above {LONG_TEXT_ROWS:,} rows", "median characters", "mean characters", "highest characters", "all characters (millions)"],
                        [[len(lengths), rows_sorted[len(rows_sorted) // 2], rows_sorted[-1], sum(1 for value in rows_sorted if value > LONG_TEXT_ROWS), characters_sorted[len(characters_sorted) // 2],
                          f"{sum(characters_sorted) / len(characters_sorted):,.0f}", characters_sorted[-1], f"{sum(characters_sorted) / 1e6:.1f}"]])
    if arguments.summary_only:
        saved = sys.stdout
        sys.stdout = open(os.devnull, "w", encoding="utf-8")
        try:
            text_summary = print_text_plan(strata, cells, text, information, text_allocation, arguments.rho, lengths, arguments.agent_strata)
            tagged_summary = print_tagged_plan(tagged, information, arguments.side, arguments.goal, tagged_strata, tagged_allocation)
        finally:
            sys.stdout.close()
            sys.stdout = saved
    else:
        text_summary = print_text_plan(strata, cells, text, information, text_allocation, arguments.rho, lengths, arguments.agent_strata)
        tagged_summary = print_tagged_plan(tagged, information, arguments.side, arguments.goal, tagged_strata, tagged_allocation)

    def text_domain(product: str, variable: str, value: str) -> list[str]:
        size, lines, companies, everything_covered = text_summary["domains"].get((product, variable, value), (0.0, 0.0, 0.0, True))
        if lines <= 0:
            return [f"{companies:.1f}", "0", "not read", "", ""]
        return [f"{companies:.1f}", f"{lines:,.0f}", whole(size, everything_covered), points(half_width_at_expectation(0.05, size)), points(upper_bound_if_no_error(size))]

    def tagged_domain(variable: str, value: str) -> list[str]:
        size, expected = tagged_summary["domains"].get((variable, value), (0.0, 0.0))
        if expected <= 0:
            return ["", "0", "not read", "", ""]
        return ["", f"{expected:,.0f}", whole(size), points(half_width_at_expectation(0.05, size)), points(upper_bound_if_no_error(size))]

    summary_rows = [
        ["text path: strata (of them sampled, not read whole)", f"{text_summary['strata']} ({text_summary['strata sampled']})", "", "", "", ""],
        ["text path: reports to read in all (of them in strata read whole)", f"{text_summary['reads']:,} ({text_summary['reads whole']:,})", "", "", "", ""],
        ["text path: expected characters to read (millions)", "not worked out" if text_summary["characters"] is None else f"{text_summary['characters']:.1f}", "", "", "", ""],
        ["agent_spot_check, all companies with an agent answer", "", f"{text_summary['lines'][0]:,.0f}", whole(text_summary["agent all"][0]), points(half_width_at_expectation(0.05, text_summary["agent all"][0])), points(upper_bound_if_no_error(text_summary["agent all"][0]))],
        ["program_accepted, whole product", "", f"{text_summary['lines'][1]:,.0f}", whole(text_summary["accepted all"][0]), points(half_width_at_expectation(0.05, text_summary["accepted all"][0])), points(upper_bound_if_no_error(text_summary["accepted all"][0]))]]
    if arguments.usd_per_read is not None:
        summary_rows.insert(3, [f"text path: reports to read times {arguments.usd_per_read} USD per read (figure given on the command line)", f"{text_summary['reads'] * arguments.usd_per_read:,.0f}", "", "", "", ""])
    if arguments.seconds_per_read is not None:
        summary_rows.insert(3, [f"text path: hours for the reads at {arguments.seconds_per_read:.0f} seconds each, one after the other (figure given on the command line)", f"{text_summary['reads'] * arguments.seconds_per_read / 3600.0:.1f}", "", "", "", ""])
    for version in sorted({key[2] for key in text_summary["domains"] if key[0] == "agent_spot_check" and key[1] == "version"}):
        summary_rows.append([f"agent_spot_check, version {version}"] + text_domain("agent_spot_check", "version", version))
    for epoch in sorted({key[2] for key in text_summary["domains"] if key[0] == "agent_spot_check" and key[1] == "rule epoch"}):
        summary_rows.append([f"agent_spot_check, rule epoch {epoch}"] + text_domain("agent_spot_check", "rule epoch", epoch))
    for product in ("agent_spot_check", "program_accepted"):
        for value in (SYMBOL_YES, SYMBOL_NO):
            summary_rows.append([f"{product}, companies with {value}"] + text_domain(product, "price symbol", value))
        summary_rows.append([f"{product}, values of a {MEASURE_CLASS['C01']}"] + text_domain(product, "measure fed", MEASURE_CLASS["C01"]))
    summary_rows.append(["tagged path: strata", f"{tagged_summary['strata']}", "", "", "", ""])
    summary_rows.append(["tagged_profit, all strata weighted by their values", "", f"{tagged_summary['reads']:,}", whole(tagged_summary["whole"]), points(half_width_at_expectation(0.05, tagged_summary["whole"])), points(upper_bound_if_no_error(tagged_summary["whole"]))])
    for value in (SYMBOL_YES, SYMBOL_NO):
        summary_rows.append([f"tagged_profit, companies with {value}"] + tagged_domain("price symbol", value))
    summary_rows.append(["tagged_profit, methods 5 to 9"] + tagged_domain("method group", "5 to 9"))
    summary_rows.append(["tagged_profit, fiscal year end 2010 to 2025"] + tagged_domain("fiscal year end and the window", "fiscal year end 2010 to 2025"))
    print_table("summary of this run", ["quantity", "number or expected companies read", "expected lines or values", "effective lines", "half-width at 5% (points)", "upper bound if no error is found (percent)"], summary_rows)
    if arguments.known_counts:
        print_known_counts(arguments.known_counts)
    if arguments.icc_companies:
        print_icc(text, arguments.icc_product, arguments.icc_companies, arguments.icc_errors)
    if arguments.simulate_coverage:
        simulate_coverage(strata, text, information, text_allocation, arguments.simulate_coverage, [float(value) for value in arguments.simulate_rates.split(",")], [float(value) for value in arguments.simulate_rhos.split(",")],
                          [value.strip() for value in arguments.simulate_floors.split(",") if value.strip()], arguments.simulation_seed, arguments.simulation_widths_from)

    if not drawing:
        print()
        print("[draw]")
        print("dry run | no sample drawn | no file written" + (" | the seed text was not used" if arguments.seed_text is not None else ""))
        return 0

    rows = draw_rows(arguments.frame, arguments.side, arguments.goal, strata, text_allocation, tagged_strata, tagged_allocation, arguments.seed_text, arguments.draw_name, information, symbols)
    provenance = [("program", os.path.basename(__file__)), ("program_sha256", sha256_of(os.path.abspath(__file__))), ("frame_file", os.path.basename(arguments.frame)), ("frame_sha256", hashes["frame"]),
                  ("features_file", os.path.basename(arguments.features)), ("features_sha256", hashes["features"]), ("prompt_versions_file", os.path.basename(arguments.prompt_versions)), ("prompt_versions_sha256", hashes["prompt versions"]),
                  ("economy_file", os.path.basename(arguments.economy)), ("economy_sha256", hashes["economy"]), ("ticker_key_file", os.path.basename(arguments.ticker_key)), ("ticker_key_sha256", hashes["ticker key"]),
                  ("seed_text", arguments.seed_text), ("draw_name", arguments.draw_name),
                  ("key", "sha256 of '<seed_text>|<draw_name>|<stratum>|<sampled_unit>' as UTF-8; ascending; the first of each stratum are taken"), ("side", arguments.side), ("option", option_text),
                  ("cut_of_the_spot_check_run", arguments.agent_strata), ("breaks_along_the_order_file", ", ".join(str(line) for line in breaks) or "none"), ("use_for_the_research_goal", arguments.goal),
                  ("weight_of_a_sampled_stratum_with_a_price_symbol", str(arguments.symbol_weight)), ("agent_group_read_whole_up_to", str(arguments.read_whole_up_to)),
                  ("report_texts_drawn_at_random", str(text_budget)), ("extra_reads_for_pattern_only_in_run", str(arguments.pattern_only_reads)), ("tagged_filings_to_fetch_and_read", str(tagged_budget)),
                  ("least_companies_in_a_form_cell", str(arguments.min_stratum_companies)), ("power_of_the_allocation", str(arguments.power)),
                  ("sampled_companies_of_the_text_path", str(sum(text_allocation.values()))), ("sampled_values_of_the_tagged_path", str(sum(tagged_allocation.values()))), ("rows_below_the_header", str(len(rows)))]
    lines = sample_lines(provenance, rows)
    if arguments.verify_sample is not None:
        with open(arguments.verify_sample, encoding="utf-8", newline="") as handle:
            stored = handle.read().split("\n")
        if stored and stored[-1] == "":
            stored.pop()
        if len(stored) > MAX_ROWS:
            raise ValueError("the sample file has more lines than MAX_ROWS")
        first = next((number + 1 for number, (one, two) in enumerate(zip(lines, stored)) if one != two), None)
        same = first is None and len(lines) == len(stored)
        print()
        print("[verification of a sample file]")
        print(f"lines built again | {len(lines):,} | lines in the file | {len(stored):,} | identical | {'yes' if same else 'no'}" + ("" if same else f" | first line that differs | {first if first is not None else min(len(lines), len(stored)) + 1}"))
        return 0 if same else 1
    try:
        with open(arguments.write_sample, "x", encoding="utf-8", newline="") as handle:
            handle.write("\n".join(lines) + "\n")
    except FileExistsError:
        print(f"refused | the path exists; this program replaces nothing | {arguments.write_sample}")
        return 2
    print_sample_make_up(rows)
    print()
    print("[draw]")
    print(f"written | {arguments.write_sample} | rows below the header | {len(rows):,} | sampled companies of the text path | {sum(text_allocation.values()):,} | sampled values of the tagged path | {sum(tagged_allocation.values()):,} | SHA-256 of the file | {sha256_of(arguments.write_sample)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
