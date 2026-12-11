#!/usr/bin/env python3
"""Calculator script of the helper agent `blind-checker` for the brief "blind derivations set 1" (problems P1 to P7).

Run as:
    ulimit -v 4000000; timeout 900 ~/Downloads/python_venv/.venv-3.14/bin/python -I -B blind_derivations_set_1.py "<output file>.tsv"

What it does. It computes every quantity of the brief from the brief's statements alone, checks every group a second way
(an enumeration of all cases, exact fractions, a second and a third numerical method, or a simulation with a fixed seed),
prints labelled values with more digits than the output file holds, prints one line per check, and writes the one
tab-separated output file whose path is given on the command line (columns: problem, quantity, value, note).

Files. It reads no file. It writes only the output file named on the command line. It refuses to replace an existing
file unless the option --replace-own-earlier-output is given (meant for a second run of this same script).

Memory. No array holds more than MAX_ELEMENTS_PER_CHUNK doubles (24 MB); the simulations and the sums over the
covariance matrix run in chunks of that size at most, and a step holds at most a few such arrays at the same time
(the sample and one or two intermediate arrays of the same shape). The lists of months hold at most 971 items; the
lists of p-values hold at most 2880 exact fractions; every scan over n, N or k has an upper end given as an argument.

Purity. Every function except `main` is pure: it returns values computed from its arguments and changes nothing outside
itself. A function that simulates builds its own random generator from its seed argument, so the same arguments give the
same result. The functions that use mpmath raise the working precision only inside a `with` block that restores it.
`main` prints and writes the output file.
"""

import argparse
import math
import os
import sys
from fractions import Fraction
from statistics import NormalDist

import mpmath
import numpy as np
from scipy import integrate, optimize, special, stats

MAX_ELEMENTS_PER_CHUNK = 3_000_000  # doubles per array at most: 24 MB


# ------------------------------------------------------------------------------------------------ P1: calendar

def months_inclusive_by_formula(first, last):
    """Number of calendar months from `first` to `last`, both (year, month), both end months counted."""
    return (last[0] - first[0]) * 12 + (last[1] - first[1]) + 1


def next_month(year_month):
    """The calendar month after `year_month`, as (year, month)."""
    year, month = year_month
    return (year + 1, 1) if month == 12 else (year, month + 1)


def list_of_months_by_stepping(first, last):
    """All months from `first` to `last` inclusive, found by stepping one month at a time (no index arithmetic)."""
    months = []
    current = first
    while current <= last:
        months.append(current)
        current = next_month(current)
    return months


def month_after_steps(year_month, steps):
    """The month `steps` months after `year_month`, found by stepping one month at a time."""
    current = year_month
    for _ in range(steps):
        current = next_month(current)
    return current


def months_inclusive_by_numpy_calendar(first, last):
    """Number of months from `first` to `last` inclusive with numpy's month arithmetic (a third way)."""
    first_month = np.datetime64(f"{first[0]:04d}-{first[1]:02d}", "M")
    last_month = np.datetime64(f"{last[0]:04d}-{last[1]:02d}", "M")
    return int((last_month - first_month) / np.timedelta64(1, "M")) + 1


def buy_months_by_formula(number_of_months, horizon):
    """B: months t of a window of `number_of_months` months whose month t + horizon is also in the window."""
    return max(0, number_of_months - horizon)


def back_to_back_periods_by_formula(number_of_months, horizon):
    """K: periods of exactly `horizon` months placed back to back from the window's first month (sell month = next buy month)."""
    return (number_of_months - 1) // horizon


def buy_months_by_enumeration(months, horizon):
    """B by looking at every month of the window."""
    month_set = set(months)
    return sum(1 for buy in months if month_after_steps(buy, horizon) in month_set)


def back_to_back_periods_by_enumeration(months, horizon):
    """K by placing the periods one after another until a sell month falls outside the window."""
    month_set = set(months)
    buy = months[0]
    count = 0
    while True:
        sell = month_after_steps(buy, horizon)
        if sell not in month_set:
            return count
        count += 1
        buy = sell


# ------------------------------------------------------------------------------------------------ P2: counting cells

def p2_scored_combinations():
    """Counts the scored (cutoff, pass, quadrant) combinations of P2 by listing all of them.

    Assumptions written into this function: a same-month pass can be scored in every quadrant; the months up to the
    cutoff (Q2) can hold every horizon (the statement says to assume this); Q3 and Q4 hold the months after the cutoff
    up to 2026-11.
    """
    last_month = (2026, 11)
    cutoffs = [(2018, 12), (2022, 12)]
    horizons = [1, 12, 36, 60]
    passes = [("same-month", None)] + [("buy-sell", horizon) for horizon in horizons]
    quadrants = ["Q2", "Q3", "Q4"]

    def can_be_scored(cutoff, pass_kind, horizon, quadrant):
        if pass_kind == "same-month":
            return True
        if quadrant == "Q2":
            return True
        months_after_cutoff = list_of_months_by_stepping(next_month(cutoff), last_month)
        return buy_months_by_enumeration(months_after_cutoff, horizon) > 0

    result = {"case_i": 0, "case_ii": 0, "case_iii": 0, "all_with_two_quadrants": 0, "all_with_three_quadrants": 0, "not_scorable": []}
    for cutoff in cutoffs:
        for pass_kind, horizon in passes:
            for quadrant in quadrants:
                scorable = can_be_scored(cutoff, pass_kind, horizon, quadrant)
                result["all_with_three_quadrants"] += 1
                if not scorable:
                    result["not_scorable"].append((cutoff, pass_kind, horizon, quadrant))
                if quadrant in ("Q3", "Q4"):
                    result["all_with_two_quadrants"] += 1
                    if scorable:
                        result["case_i"] += 1
                left_out_everywhere_in_case_ii = cutoff == (2022, 12) and pass_kind == "buy-sell" and horizon == 60
                if scorable and not left_out_everywhere_in_case_ii:
                    result["case_ii"] += 1
                if scorable:
                    result["case_iii"] += 1
    return result


# ------------------------------------------------------------------------------------------------ P3: Benjamini-Hochberg with Monte Carlo p-values

def bh_threshold(rank, number_of_tests, q):
    """Benjamini-Hochberg step-up threshold of the p-value of rank `rank` (1 = smallest): rank * q / m, exact."""
    return Fraction(rank) * q / number_of_tests


def bh_number_of_rejections(p_values, q):
    """The step-up procedure itself: the largest rank k with p_(k) <= k q / m; hypotheses of rank 1..k are rejected."""
    ordered = sorted(p_values)
    number_of_tests = len(ordered)
    largest_rank = 0
    for rank, p_value in enumerate(ordered, start=1):
        if p_value <= bh_threshold(rank, number_of_tests, q):
            largest_rank = rank
    return largest_rank


def smallest_attainable_p(number_of_copies):
    """p = (1 + 0) / (N + 1): no placebo copy is at or above the observed value."""
    return Fraction(1, number_of_copies + 1)


def smallest_number_of_copies_by_scan(number_of_tests, q, largest_number_tried):
    """Smallest N with 1/(N+1) <= q/m, by trying N = 1, 2, 3, ... in exact arithmetic."""
    for number_of_copies in range(1, largest_number_tried + 1):
        if smallest_attainable_p(number_of_copies) <= bh_threshold(1, number_of_tests, q):
            return number_of_copies
    return None


def smallest_rank_by_scan(number_of_tests, q, number_of_copies):
    """Smallest BH rank k with 1/(N+1) <= k q / m, by trying k = 1, 2, 3, ... in exact arithmetic."""
    for rank in range(1, number_of_tests + 1):
        if smallest_attainable_p(number_of_copies) <= bh_threshold(rank, number_of_tests, q):
            return rank
    return None


def fraction_to_significant_digits(value, digits):
    """Exact fraction to a plain decimal string with `digits` significant digits (round half up, exact arithmetic). For values below 1."""
    if not 0 < value < 1:
        raise ValueError("written for values strictly between 0 and 1")
    exponent = 0
    while value < Fraction(10) ** exponent:
        exponent -= 1
    scaled = value * Fraction(10) ** (digits - 1 - exponent)
    rounded = (2 * scaled.numerator + scaled.denominator) // (2 * scaled.denominator)
    decimals = digits - 1 - exponent
    if rounded == 10 ** digits:
        raise ValueError("rounding carried into a new leading digit; not handled")
    text = str(rounded).rjust(decimals + 1, "0")
    return text[:-decimals] + "." + text[-decimals:]


def fraction_to_decimals(value, decimals):
    """Exact fraction to a plain decimal string with `decimals` decimals (round half up, exact arithmetic). For values in [0, 1)."""
    scaled = value * Fraction(10) ** decimals
    rounded = (2 * scaled.numerator + scaled.denominator) // (2 * scaled.denominator)
    text = str(rounded).rjust(decimals + 1, "0")
    return text[:-decimals] + "." + text[-decimals:]


# ------------------------------------------------------------------------------------------------ normal quantiles, four ways

def z_upper_scipy(alpha):
    """z with P(Z > z) = alpha, from scipy's inverse of the normal distribution function."""
    return float(-special.ndtri(alpha))


def z_upper_statistics_module(alpha):
    """The same quantile from Python's statistics module (a different algorithm)."""
    return -NormalDist().inv_cdf(alpha)


def z_upper_bisection_on_erfc(alpha):
    """The same quantile by bisection on P(Z > z) = erfc(z / sqrt 2) / 2 with math.erfc (no inverse function used)."""
    low, high = -40.0, 40.0
    for _ in range(300):
        middle = 0.5 * (low + high)
        if 0.5 * math.erfc(middle / math.sqrt(2.0)) > alpha:
            low = middle
        else:
            high = middle
    return 0.5 * (low + high)


def z_upper_mpmath_text(alpha_fraction, digits):
    """The same quantile with mpmath at `digits` decimal digits, from an exact alpha; returned as text with 20 digits."""
    with mpmath.workdps(digits):
        alpha = mpmath.mpf(alpha_fraction.numerator) / alpha_fraction.denominator
        z_value = mpmath.sqrt(2) * mpmath.erfinv(1 - 2 * alpha)
        return mpmath.nstr(z_value, 20)


# ------------------------------------------------------------------------------------------------ z-test

def z_test_power(number_of_observations, shift, alpha):
    """Power of the one-sided z-test on a mean of n independent observations with standard deviation 1 at a true mean `shift`."""
    return float(special.ndtr(shift * math.sqrt(number_of_observations) - z_upper_scipy(alpha)))


def z_test_shift_by_root_finding(number_of_observations, alpha, power):
    """The shift with the given power, found by solving power(shift) = power numerically (no closed formula for the shift)."""
    return float(optimize.brentq(lambda shift: z_test_power(number_of_observations, shift, alpha) - power, 0.0, 20.0, xtol=1e-15, rtol=1e-14))


def simulate_z_test_rejection_share(shift, number_of_observations, critical_z, number_of_draws, seed):
    """Simulated share of rejections of the one-sided z-test: each draw is a full sample of n normal observations."""
    generator = np.random.default_rng(seed)
    rows_per_chunk = max(1, MAX_ELEMENTS_PER_CHUNK // number_of_observations)
    rejected = 0
    done = 0
    while done < number_of_draws:
        rows = min(rows_per_chunk, number_of_draws - done)
        sample = generator.standard_normal((rows, number_of_observations)) + shift
        z_statistic = sample.mean(axis=1) * math.sqrt(number_of_observations)
        rejected += int(np.count_nonzero(z_statistic > critical_z))
        done += rows
    return rejected / number_of_draws


# ------------------------------------------------------------------------------------------------ t-test

def t_upper_quantile_scipy(alpha, degrees_of_freedom):
    """t with P(T > t) = alpha for Student's t, from scipy."""
    return float(stats.t.isf(alpha, degrees_of_freedom))


def t_upper_quantile_bisection_on_beta(alpha, degrees_of_freedom):
    """The same quantile by bisection on P(T > t) = I_{df/(df+t^2)}(df/2, 1/2) / 2 (regularized incomplete beta function), t > 0."""
    low, high = 0.0, 1000.0
    for _ in range(300):
        middle = 0.5 * (low + high)
        tail = 0.5 * float(special.betainc(0.5 * degrees_of_freedom, 0.5, degrees_of_freedom / (degrees_of_freedom + middle * middle)))
        if tail > alpha:
            low = middle
        else:
            high = middle
    return 0.5 * (low + high)


def t_test_power_noncentral_t(number_of_observations, shift, alpha):
    """Exact power of the one-sided one-sample t-test: P(T' > t_(1-alpha, n-1)), T' noncentral t with n-1 degrees of freedom and noncentrality sqrt(n) * shift."""
    degrees_of_freedom = number_of_observations - 1
    critical = t_upper_quantile_scipy(alpha, degrees_of_freedom)
    return float(stats.nct.sf(critical, degrees_of_freedom, math.sqrt(number_of_observations) * shift))


def chi_square_density(value, degrees_of_freedom):
    """Density of the chi-square distribution, written out with math.lgamma."""
    if value <= 0.0:
        return 0.0
    half = 0.5 * degrees_of_freedom
    return math.exp((half - 1.0) * math.log(value) - 0.5 * value - half * math.log(2.0) - math.lgamma(half))


def t_test_power_own_integration(number_of_observations, shift, alpha):
    """The same power a second way: T = (Z + noncentrality) / sqrt(V / df) with Z standard normal and V chi-square(df),
    independent, so P(T > c) = integral over v of Phi(noncentrality - c sqrt(v / df)) * density_V(v) dv.
    The critical value comes from the bisection on the beta function. Returns (power, error estimate of the quadrature)."""
    degrees_of_freedom = number_of_observations - 1
    critical = t_upper_quantile_bisection_on_beta(alpha, degrees_of_freedom)
    noncentrality = math.sqrt(number_of_observations) * shift

    def integrand(value):
        return float(special.ndtr(noncentrality - critical * math.sqrt(value / degrees_of_freedom))) * chi_square_density(value, degrees_of_freedom)

    spread = math.sqrt(2.0 * degrees_of_freedom)
    low = max(0.0, degrees_of_freedom - 20.0 * spread)
    high = degrees_of_freedom + 20.0 * spread + 100.0
    candidate_points = [degrees_of_freedom - 3.0 * spread, float(degrees_of_freedom), degrees_of_freedom + 3.0 * spread]
    points = [point for point in candidate_points if low < point < high]
    power, error_estimate = integrate.quad(integrand, low, high, points=points, epsabs=1e-13, epsrel=1e-13, limit=2000)
    return power, error_estimate


def t_test_power_mpmath_text(number_of_observations, shift_fraction, alpha_fraction, digits, critical_value_start):
    """The same power a third way, with mpmath at `digits` decimal digits: critical value from the beta function by root
    finding, then the integral of the second way by mpmath's quadrature. Returns (critical value, power) as texts."""
    with mpmath.workdps(digits):
        degrees_of_freedom = mpmath.mpf(number_of_observations - 1)
        alpha = mpmath.mpf(alpha_fraction.numerator) / alpha_fraction.denominator
        shift = mpmath.mpf(shift_fraction.numerator) / shift_fraction.denominator
        half = degrees_of_freedom / 2

        def upper_tail_of_t(value):
            return mpmath.betainc(half, mpmath.mpf(1) / 2, 0, degrees_of_freedom / (degrees_of_freedom + value * value), regularized=True) / 2

        critical = mpmath.findroot(lambda value: upper_tail_of_t(value) - alpha, mpmath.mpf(critical_value_start))
        noncentrality = mpmath.sqrt(number_of_observations) * shift
        log_constant = -half * mpmath.log(2) - mpmath.loggamma(half)

        def integrand(value):
            if value <= 0:
                return mpmath.mpf(0)
            density = mpmath.exp((half - 1) * mpmath.log(value) - value / 2 + log_constant)
            return mpmath.ncdf(noncentrality - critical * mpmath.sqrt(value / degrees_of_freedom)) * density

        spread = mpmath.sqrt(2 * degrees_of_freedom)
        multiples = (-12, -8, -5, -3, -2, -1, 0, 1, 2, 3, 5, 8, 12, 20, 40)
        break_points = sorted({max(mpmath.mpf(0), degrees_of_freedom + multiple * spread) for multiple in multiples} | {mpmath.mpf(0)})
        power = mpmath.quad(integrand, break_points)
        return mpmath.nstr(critical, 18), mpmath.nstr(power, 18)


def normal_power_with_t_critical_value(number_of_observations, shift, alpha):
    """Other reading of "normal approximation": the statistic is taken as normal with variance 1 around sqrt(n) * shift, the critical value stays that of the t-test."""
    return float(special.ndtr(shift * math.sqrt(number_of_observations) - t_upper_quantile_scipy(alpha, number_of_observations - 1)))


def normal_approximation_to_noncentral_t_power(number_of_observations, shift, alpha):
    """Third reading of "normal approximation": the noncentral t distribution itself is approximated by a normal one,
    P(T' <= t) ~ Phi((t * (1 - 1/(4 df)) - noncentrality) / sqrt(1 + t^2 / (2 df))), with the exact critical value t of the t-test."""
    degrees_of_freedom = number_of_observations - 1
    critical = t_upper_quantile_scipy(alpha, degrees_of_freedom)
    noncentrality = math.sqrt(number_of_observations) * shift
    return float(special.ndtr((noncentrality - critical * (1.0 - 1.0 / (4.0 * degrees_of_freedom))) / math.sqrt(1.0 + critical * critical / (2.0 * degrees_of_freedom))))


def smallest_n_reaching_power(power_of_n, target_power, first_n, last_n):
    """Smallest n in first_n..last_n with power_of_n(n) >= target_power, by trying every n in turn; None if there is none."""
    for number_of_observations in range(first_n, last_n + 1):
        if power_of_n(number_of_observations) >= target_power:
            return number_of_observations
    return None


def simulate_t_test_rejection_share(shift, number_of_observations, critical_t, number_of_draws, seed):
    """Simulated share of rejections of the one-sided one-sample t-test: each draw is a full sample of n normal observations."""
    generator = np.random.default_rng(seed)
    rows_per_chunk = max(1, MAX_ELEMENTS_PER_CHUNK // number_of_observations)
    rejected = 0
    done = 0
    while done < number_of_draws:
        rows = min(rows_per_chunk, number_of_draws - done)
        sample = generator.standard_normal((rows, number_of_observations)) + shift
        t_statistic = sample.mean(axis=1) * math.sqrt(number_of_observations) / sample.std(axis=1, ddof=1)
        rejected += int(np.count_nonzero(t_statistic > critical_t))
        done += rows
    return rejected / number_of_draws


# ------------------------------------------------------------------------------------------------ P5: equal correlation

def effective_number(number_of_observations, rho):
    """n / (1 + (n - 1) rho), exact when rho is a Fraction."""
    return Fraction(number_of_observations) / (1 + (number_of_observations - 1) * rho)


def variance_of_mean_from_covariance_matrix(number_of_observations, rho):
    """Variance of the mean of n observations with variance 1 and pairwise correlation rho, as (sum of all n*n entries of the
    covariance matrix) / n^2. The matrix is built and summed in row blocks of bounded size; the formula of the derivation is not used."""
    rows_per_block = max(1, MAX_ELEMENTS_PER_CHUNK // number_of_observations)
    block_sums = []
    for start in range(0, number_of_observations, rows_per_block):
        stop = min(number_of_observations, start + rows_per_block)
        block = np.full((stop - start, number_of_observations), float(rho))
        block[np.arange(stop - start), np.arange(start, stop)] = 1.0
        block_sums.append(float(block.sum()))
    return math.fsum(block_sums) / (number_of_observations * number_of_observations)


def simulate_equicorrelated_mean(number_of_observations, rho, shift, critical_value_for_mean, number_of_draws, seed):
    """Simulated: draws samples of n normal observations with variance 1, mean `shift` and pairwise correlation rho
    (observation = shift + sqrt(rho) * common factor + sqrt(1 - rho) * own noise), and returns the variance of the sample mean
    over the draws and the share of draws whose sample mean exceeds `critical_value_for_mean`."""
    generator = np.random.default_rng(seed)
    rows_per_chunk = max(1, MAX_ELEMENTS_PER_CHUNK // number_of_observations)
    sum_of_means = 0.0
    sum_of_squared_means = 0.0
    above = 0
    done = 0
    while done < number_of_draws:
        rows = min(rows_per_chunk, number_of_draws - done)
        common = generator.standard_normal((rows, 1))
        own = generator.standard_normal((rows, number_of_observations))
        sample = shift + math.sqrt(rho) * common + math.sqrt(1.0 - rho) * own
        means = sample.mean(axis=1)
        sum_of_means += float(means.sum())
        sum_of_squared_means += float((means * means).sum())
        above += int(np.count_nonzero(means > critical_value_for_mean))
        done += rows
    mean_of_means = sum_of_means / number_of_draws
    variance_of_means = (sum_of_squared_means - number_of_draws * mean_of_means * mean_of_means) / (number_of_draws - 1)
    return variance_of_means, above / number_of_draws


# ------------------------------------------------------------------------------------------------ P6: two verdict rules

def probability_of_both_rules(g, s, delta, alpha):
    """P(z_(1-alpha) s < G < delta - z_0.95 s) for G normal with mean g and standard deviation s."""
    lower = z_upper_scipy(alpha) * s
    upper = delta - z_upper_scipy(0.05) * s
    if upper <= lower:
        return 0.0
    return float(special.ndtr((upper - g) / s) - special.ndtr((lower - g) / s))


def probability_of_both_rules_by_quadrature(g, s, delta, alpha):
    """The same probability as the integral of the normal density of G between the two bounds, in the units of G."""
    lower = z_upper_statistics_module(alpha) * s
    upper = delta - z_upper_statistics_module(0.05) * s
    if upper <= lower:
        return 0.0, 0.0

    def density(value):
        return math.exp(-0.5 * ((value - g) / s) ** 2) / (s * math.sqrt(2.0 * math.pi))

    return integrate.quad(density, lower, upper, epsabs=1e-13, epsrel=1e-13, limit=500)


def probability_of_both_rules_mpmath_text(g_over_s, delta_over_s, alpha_fraction, digits):
    """The same probability with mpmath, from exact g/s, delta/s and alpha; returned as text."""
    with mpmath.workdps(digits):
        alpha = mpmath.mpf(alpha_fraction.numerator) / alpha_fraction.denominator
        z_rule_a = mpmath.sqrt(2) * mpmath.erfinv(1 - 2 * alpha)
        z_rule_b = mpmath.sqrt(2) * mpmath.erfinv(1 - 2 * mpmath.mpf(1) / 20)
        g_standard = mpmath.mpf(g_over_s.numerator) / g_over_s.denominator
        delta_standard = mpmath.mpf(delta_over_s.numerator) / delta_over_s.denominator
        lower = z_rule_a - g_standard
        upper = delta_standard - z_rule_b - g_standard
        probability = mpmath.ncdf(upper) - mpmath.ncdf(lower) if upper > lower else mpmath.mpf(0)
        return mpmath.nstr(probability, 18)


def simulate_both_rules_share(g, s, delta, alpha, number_of_draws, seed):
    """Simulated share of draws of G that satisfy rule A and rule B, each rule applied as the statement writes it."""
    generator = np.random.default_rng(seed)
    z_rule_a = z_upper_scipy(alpha)
    z_rule_b = z_upper_scipy(0.05)
    both = 0
    done = 0
    while done < number_of_draws:
        rows = min(MAX_ELEMENTS_PER_CHUNK, number_of_draws - done)
        estimate = g + s * generator.standard_normal(rows)
        both += int(np.count_nonzero((estimate > z_rule_a * s) & (estimate + z_rule_b * s < delta)))
        done += rows
    return both / number_of_draws


# ------------------------------------------------------------------------------------------------ P7

def half_probability_point_by_bisection_on_erf():
    """z with P(|Z| <= z) = erf(z / sqrt 2) = 0.5, by bisection with math.erf."""
    low, high = 0.0, 5.0
    for _ in range(200):
        middle = 0.5 * (low + high)
        if math.erf(middle / math.sqrt(2.0)) < 0.5:
            low = middle
        else:
            high = middle
    return 0.5 * (low + high)


# ------------------------------------------------------------------------------------------------ main

def main(argv):
    parser = argparse.ArgumentParser(description="Blind derivations set 1 (P1 to P7): computes, checks, writes one tab-separated file.")
    parser.add_argument("output_path", help="path of the tab-separated output file to write")
    parser.add_argument("--replace-own-earlier-output", action="store_true", help="replace the output file if it exists (for a second run of this same script)")
    arguments = parser.parse_args(argv)
    if os.path.exists(arguments.output_path) and not arguments.replace_own_earlier_output:
        print("REFUSED: the output file exists already; nothing computed, nothing written")
        return 2

    rows = []
    checks = []

    def add_row(problem, quantity, value_text, note="", more_digits=""):
        for field in (problem, quantity, value_text, note):
            if "\t" in field or "\n" in field or "\r" in field:
                raise ValueError("a field holds a tab or a line break")
        rows.append((problem, quantity, value_text, note))
        print(f"VALUE | {problem} | {quantity} | {value_text}" + (f" | more digits: {more_digits}" if more_digits else ""))

    def record_check(label, passed, detail):
        checks.append((label, bool(passed), detail))
        print(f"CHECK {'PASS' if passed else 'FAIL'} | {label} | {detail}")

    def near_rounding_boundary(value, decimals):
        scaled = abs(value) * 10 ** decimals
        return abs((scaled - math.floor(scaled)) - 0.5) < 0.02

    def add_float_row(problem, quantity, value, decimals, note=""):
        flag = "  NEAR A ROUNDING BOUNDARY" if near_rounding_boundary(value, decimals) else ""
        add_row(problem, quantity, f"{value:.{decimals}f}", note, f"{value:.12g}{flag}")

    horizons = [1, 12, 36, 60]

    # ---------------------------------------------------------------- P1
    print("== P1")
    for label, first, last in [("1946-01..2026-11", (1946, 1), (2026, 11)), ("2000-01..2026-11", (2000, 1), (2026, 11))]:
        by_formula = months_inclusive_by_formula(first, last)
        by_stepping = len(list_of_months_by_stepping(first, last))
        by_numpy = months_inclusive_by_numpy_calendar(first, last)
        record_check(f"P1a months({label}): formula = stepping = numpy calendar", by_formula == by_stepping == by_numpy, f"{by_formula}, {by_stepping}, {by_numpy}")
        add_row("P1a", f"months({label})", str(by_formula), "both end months counted")

    windows = [
        ("W1", (2019, 1), (2026, 11)), ("W2", (2019, 1), (2025, 12)), ("W3", (2023, 1), (2026, 11)), ("W4", (2023, 1), (2025, 12)),
        ("W5", (2000, 1), (2018, 12)), ("W6", (2000, 1), (2022, 12)), ("W7", (2009, 1), (2018, 12)), ("W8", (2009, 1), (2022, 12)),
    ]
    for name, first, last in windows:
        months = list_of_months_by_stepping(first, last)
        number_of_months = months_inclusive_by_formula(first, last)
        by_numpy = months_inclusive_by_numpy_calendar(first, last)
        record_check(f"P1b months({name}): formula = stepping = numpy calendar", number_of_months == len(months) == by_numpy, f"{number_of_months}, {len(months)}, {by_numpy}")
        add_row("P1b", f"months({name})", str(number_of_months), f"{name} = {first[0]:04d}-{first[1]:02d}..{last[0]:04d}-{last[1]:02d}, both end months counted")
        for horizon in horizons:
            b_formula = buy_months_by_formula(number_of_months, horizon)
            b_enumerated = buy_months_by_enumeration(months, horizon)
            record_check(f"P1b B({name},h={horizon}): formula = enumeration", b_formula == b_enumerated, f"{b_formula}, {b_enumerated}")
            add_row("P1b", f"B({name},h={horizon})", str(b_formula))
        for horizon in horizons:
            k_formula = back_to_back_periods_by_formula(number_of_months, horizon)
            k_enumerated = back_to_back_periods_by_enumeration(months, horizon)
            record_check(f"P1b K({name},h={horizon}): formula = enumeration", k_formula == k_enumerated, f"{k_formula}, {k_enumerated}")
            add_row("P1b", f"K({name},h={horizon})", str(k_formula))

    # ---------------------------------------------------------------- P2
    print("== P2")
    p2 = p2_scored_combinations()
    print("P2 combinations that cannot be scored:", p2["not_scorable"])
    print("P2 all combinations with Q3 and Q4:", p2["all_with_two_quadrants"], "| with Q2, Q3 and Q4:", p2["all_with_three_quadrants"])
    record_check("P2 case (i): listing = 2*5*2 - 2", p2["case_i"] == 2 * 5 * 2 - 2, str(p2["case_i"]))
    record_check("P2 case (ii): listing = 2*5*3 - 3", p2["case_ii"] == 2 * 5 * 3 - 3, str(p2["case_ii"]))
    record_check("P2 case (iii): listing = 2*5*3 - 2", p2["case_iii"] == 2 * 5 * 3 - 2, str(p2["case_iii"]))
    record_check("P2 the only combinations that cannot be scored are (2022-12, buy-sell 60, Q3) and (2022-12, buy-sell 60, Q4)", p2["not_scorable"] == [((2022, 12), "buy-sell", 60, "Q3"), ((2022, 12), "buy-sell", 60, "Q4")], str(len(p2["not_scorable"])))
    add_row("P2", "scored combinations, case (i)", str(p2["case_i"]), "Q3 and Q4 only; of the 2 x 5 x 2 = 20 combinations, horizon 60 at cutoff 2022-12 cannot be scored in Q3 or Q4 (2023-01..2026-11 is 47 months); the same-month pass is taken as scorable everywhere")
    add_row("P2", "scored combinations, case (ii)", str(p2["case_ii"]), "Q2, Q3, Q4; of the 2 x 5 x 3 = 30 combinations, horizon 60 at cutoff 2022-12 is left out in Q2, Q3 and Q4")
    add_row("P2", "scored combinations, case (iii)", str(p2["case_iii"]), "Q2, Q3, Q4; of the 30 combinations, horizon 60 at cutoff 2022-12 is left out in Q3 and Q4 only")
    add_row("P2", "combinations of case (i) before the condition on horizons is applied (other reading)", str(p2["all_with_two_quadrants"]), "other reading of (i): every pass counted in Q3 and Q4, also the horizon that cannot be scored")

    # ---------------------------------------------------------------- P3
    print("== P3")
    q = Fraction(1, 10)
    m_values = [144, 800, 1440, 2880]
    add_row("P3a", "BH rank-1 threshold, formula", "q/m = 0.10/m", "step-up rule: reject ranks 1..k for the largest k with p_(k) <= k*q/m; only rank 1 rejected means p_(1) <= q/m")
    for m in m_values:
        threshold = bh_threshold(1, m, q)
        at_threshold = bh_number_of_rejections([threshold] + [Fraction(1)] * (m - 1), q)
        just_above = bh_number_of_rejections([threshold + Fraction(1, 10 ** 30)] + [Fraction(1)] * (m - 1), q)
        record_check(f"P3a m={m}: the procedure rejects exactly 1 at p_(1) = q/m and 0 just above", at_threshold == 1 and just_above == 0, f"{at_threshold}, {just_above}")
        add_row("P3a", f"BH rank-1 threshold (m={m})", fraction_to_significant_digits(threshold, 6), "", f"exactly {threshold.numerator}/{threshold.denominator} = {float(threshold):.12g}")
    for m in m_values:
        by_formula = math.ceil(Fraction(m) / q) - 1
        by_scan = smallest_number_of_copies_by_scan(m, q, 100_000)
        with_procedure_at = bh_number_of_rejections([smallest_attainable_p(by_formula)] + [Fraction(1)] * (m - 1), q)
        with_procedure_below = bh_number_of_rejections([smallest_attainable_p(by_formula - 1)] + [Fraction(1)] * (m - 1), q)
        record_check(f"P3b m={m}: formula ceil(m/q)-1 = scan over N; the procedure rejects at this N and not at N-1", by_formula == by_scan and with_procedure_at == 1 and with_procedure_below == 0, f"{by_formula}, {by_scan}, {with_procedure_at}, {with_procedure_below}")
        equality = smallest_attainable_p(by_formula) == bh_threshold(1, m, q)
        add_row("P3b", f"smallest N (m={m})", str(by_formula), "1/(N+1) <= 0.10/m in exact arithmetic; at this N the two are exactly equal, so a strict 'below' would give N+1" if equality else "1/(N+1) <= 0.10/m in exact arithmetic")
    number_of_copies = 2200
    for m in m_values:
        by_formula = math.ceil(Fraction(m) / (q * (number_of_copies + 1)))
        by_scan = smallest_rank_by_scan(m, q, number_of_copies)
        p_min = smallest_attainable_p(number_of_copies)
        with_procedure_at = bh_number_of_rejections([p_min] * by_formula + [Fraction(1)] * (m - by_formula), q)
        with_procedure_below = bh_number_of_rejections([p_min] * (by_formula - 1) + [Fraction(1)] * (m - by_formula + 1), q) if by_formula > 1 else 0
        record_check(f"P3c m={m}: formula ceil(m/(q(N+1))) = scan over k; with k p-values at 1/2201 the procedure rejects k of them, with k-1 it rejects none", by_formula == by_scan and with_procedure_at == by_formula and with_procedure_below == 0, f"{by_formula}, {by_scan}, {with_procedure_at}, {with_procedure_below}")
        add_row("P3c", f"smallest BH rank k (m={m},N=2200)", str(by_formula), "smallest k with 1/2201 <= k*0.10/m", f"m/(q(N+1)) = {float(Fraction(m) / (q * (number_of_copies + 1))):.6f}")

    # P3d
    number_of_observations = 30
    z_power = float(special.ndtri(0.80))
    z_power_checks = [NormalDist().inv_cdf(0.80), z_upper_bisection_on_erfc(0.20), float(z_upper_mpmath_text(Fraction(1, 5), 40))]
    record_check("z_0.80: scipy = statistics module = bisection on erfc = mpmath (within 1e-12)", all(abs(z_power - other) < 1e-12 for other in z_power_checks), f"{z_power:.15f}; {z_upper_mpmath_text(Fraction(1, 5), 40)}")
    alphas = [("0.05", Fraction(1, 20))] + [(f"0.10/{m}", q / m) for m in m_values]
    z_of_alpha = {}
    shift_of_alpha = {}
    simulation_seed = 2026121100
    for label, alpha_fraction in alphas:
        alpha = float(alpha_fraction)
        z_alpha = z_upper_scipy(alpha)
        z_alpha_mpmath_text = z_upper_mpmath_text(alpha_fraction, 40)
        others = [z_upper_statistics_module(alpha), z_upper_bisection_on_erfc(alpha), float(z_alpha_mpmath_text)]
        record_check(f"z_(1-alpha), alpha={label}: scipy = statistics module = bisection on erfc = mpmath (within 1e-11)", all(abs(z_alpha - other) < 1e-11 for other in others), f"{z_alpha:.15f}; mpmath {z_alpha_mpmath_text}")
        record_check(f"z_(1-alpha), alpha={label}: its upper tail probability by math.erfc equals alpha (relative 1e-11)", abs(0.5 * math.erfc(z_alpha / math.sqrt(2.0)) / alpha - 1.0) < 1e-11, f"{0.5 * math.erfc(z_alpha / math.sqrt(2.0)):.15g} against {alpha:.15g}")
        shift = (z_alpha + z_power) / math.sqrt(number_of_observations)
        shift_root = z_test_shift_by_root_finding(number_of_observations, alpha, 0.80)
        record_check(f"P3d shift, alpha={label}: closed formula = numerical solution of power(shift) = 0.80 (within 1e-10)", abs(shift - shift_root) < 1e-10, f"{shift:.12f}, {shift_root:.12f}")
        simulation_seed += 1
        draws = 2_000_000
        simulated = simulate_z_test_rejection_share(shift, number_of_observations, z_alpha, draws, simulation_seed)
        tolerance = 4.0 * math.sqrt(0.8 * 0.2 / draws)
        record_check(f"P3d shift, alpha={label}: simulated power at this shift is 0.80 (seed {simulation_seed}, {draws} draws of 30 observations, tolerance {tolerance:.5f} = 4 standard errors)", abs(simulated - 0.80) <= tolerance, f"simulated {simulated:.6f}")
        z_of_alpha[label] = z_alpha
        shift_of_alpha[label] = shift
        add_float_row("P3d", f"mean shift at power 0.80 (alpha={label},n=30)", shift, 4, "one-sided z-test, shift = (z_(1-alpha) + z_0.80)/sqrt(30), in standard deviations of one observation")
    simulation_seed += 1
    draws = 2_000_000
    simulated_level = simulate_z_test_rejection_share(0.0, number_of_observations, z_of_alpha["0.05"], draws, simulation_seed)
    tolerance = 4.0 * math.sqrt(0.05 * 0.95 / draws)
    record_check(f"P3d z-test: simulated rejection share without a shift is 0.05 (seed {simulation_seed}, {draws} draws, tolerance {tolerance:.5f} = 4 standard errors)", abs(simulated_level - 0.05) <= tolerance, f"simulated {simulated_level:.6f}")
    z_144 = z_of_alpha["0.10/144"]
    squared_sum_144 = (z_144 + z_power) ** 2
    squared_sum_005 = (z_of_alpha["0.05"] + z_power) ** 2
    ratio = squared_sum_144 / squared_sum_005
    add_float_row("P3d", "(z_(1-alpha)+z_0.80)^2 (alpha=0.10/144)", squared_sum_144, 2)
    add_float_row("P3d", "z_(1-alpha) (alpha=0.10/144)", z_144, 3)
    add_float_row("P3d", "sample-size ratio n(alpha=0.10/144)/n(alpha=0.05), same shift, power 0.80", ratio, 2, "ratio of the sample sizes ((z_(1-alpha)+z_0.80)/shift)^2 before rounding up to whole observations; the shift cancels; with whole observations the ratio depends on the shift")
    print(f"P3d aside: (z_0.95+z_0.80)^2 = {squared_sum_005:.12f}; z_0.95 = {z_of_alpha['0.05']:.12f}; z_0.80 = {z_power:.12f}")
    shift_example = shift_of_alpha["0.05"]
    n_example = math.ceil(squared_sum_144 / shift_example ** 2 - 1e-9)
    print(f"P3d aside: at the shift {shift_example:.6f} (power 0.80 for n=30 at alpha=0.05) the whole-number sample size at alpha=0.10/144 is {n_example}, ratio to 30 = {n_example / 30:.4f}")
    n_ratio_check = smallest_n_reaching_power(lambda n: z_test_power(n, shift_example, float(q / 144)), 0.80, 2, 10_000)
    record_check("P3d aside: whole-number sample size at alpha=0.10/144 for that shift, formula = scan over n", n_example == n_ratio_check, f"{n_example}, {n_ratio_check}")

    # P3e
    threshold_rank_10 = bh_threshold(10, 144, q)
    record_check("P3e: with 10 p-values at the rank-10 threshold the procedure rejects 10, just above it rejects 0", bh_number_of_rejections([threshold_rank_10] * 10 + [Fraction(1)] * 134, q) == 10 and bh_number_of_rejections([threshold_rank_10 + Fraction(1, 10 ** 30)] * 10 + [Fraction(1)] * 134, q) == 0, f"{threshold_rank_10}")
    add_row("P3e", "BH rank-10 threshold (m=144)", fraction_to_decimals(threshold_rank_10, 5), "10*0.10/144", f"exactly {threshold_rank_10.numerator}/{threshold_rank_10.denominator} = {float(threshold_rank_10):.12g}")

    # ---------------------------------------------------------------- P4
    print("== P4")
    level = 0.05
    level_fraction = Fraction(1, 20)
    z_level = z_of_alpha["0.05"]
    t_critical_29 = t_upper_quantile_scipy(level, 29)
    t_critical_29_bisection = t_upper_quantile_bisection_on_beta(level, 29)
    record_check("t_(0.95,29): scipy = bisection on the beta function (within 1e-11)", abs(t_critical_29 - t_critical_29_bisection) < 1e-11, f"{t_critical_29:.14f}, {t_critical_29_bisection:.14f}")

    # P4a
    power_exact = t_test_power_noncentral_t(30, 0.45, level)
    power_integration, integration_error = t_test_power_own_integration(30, 0.45, level)
    critical_mpmath_text, power_mpmath_text = t_test_power_mpmath_text(30, Fraction(45, 100), level_fraction, 30, t_critical_29)
    record_check("P4a exact power (n=30, shift 0.45): noncentral t = own integration = mpmath integration (within 1e-9)", abs(power_exact - power_integration) < 1e-9 and abs(power_exact - float(power_mpmath_text)) < 1e-9, f"{power_exact:.12f}, {power_integration:.12f} (quadrature error estimate {integration_error:.1e}), mpmath {power_mpmath_text}")
    record_check("t_(0.95,29): scipy = mpmath root of the beta function (within 1e-11)", abs(t_critical_29 - float(critical_mpmath_text)) < 1e-11, f"{t_critical_29:.14f}, mpmath {critical_mpmath_text}")
    simulation_seed += 1
    draws = 4_000_000
    simulated = simulate_t_test_rejection_share(0.45, 30, t_critical_29, draws, simulation_seed)
    tolerance = 4.0 * math.sqrt(power_exact * (1.0 - power_exact) / draws)
    record_check(f"P4a exact power (n=30, shift 0.45): simulated power agrees (seed {simulation_seed}, {draws} draws of 30 observations, tolerance {tolerance:.5f} = 4 standard errors)", abs(simulated - power_exact) <= tolerance, f"simulated {simulated:.6f} against {power_exact:.6f}")
    simulation_seed += 1
    simulated_level = simulate_t_test_rejection_share(0.0, 30, t_critical_29, draws, simulation_seed)
    tolerance = 4.0 * math.sqrt(0.05 * 0.95 / draws)
    record_check(f"P4 t-test: simulated rejection share without a shift is 0.05 (seed {simulation_seed}, {draws} draws, tolerance {tolerance:.5f} = 4 standard errors)", abs(simulated_level - 0.05) <= tolerance, f"simulated {simulated_level:.6f}")
    power_normal = z_test_power(30, 0.45, level)
    power_normal_other = normal_power_with_t_critical_value(30, 0.45, level)
    record_check("P4a normal approximation (reading 1): scipy = statistics module (within 1e-12)", abs(power_normal - NormalDist().cdf(0.45 * math.sqrt(30) - z_upper_statistics_module(level))) < 1e-12, f"{power_normal:.12f}")
    add_float_row("P4a", "exact power (n=30,shift=0.45)", power_exact, 4, "P(T' > t_(0.95,29)), T' noncentral t with 29 degrees of freedom and noncentrality sqrt(30)*0.45")
    add_float_row("P4a", "normal-approximation power (n=30,shift=0.45)", power_normal, 4, "reading 1: Phi(sqrt(30)*0.45 - z_0.95), the power of the z-test with known standard deviation")
    add_float_row("P4a", "normal-approximation power (n=30,shift=0.45), other reading 2", power_normal_other, 4, "reading 2: Phi(sqrt(30)*0.45 - t_(0.95,29)), normal statistic with the critical value of the t-test")
    power_normal_third = normal_approximation_to_noncentral_t_power(30, 0.45, level)
    add_float_row("P4a", "normal-approximation power (n=30,shift=0.45), other reading 3", power_normal_third, 4, "reading 3: the noncentral t distribution approximated by a normal one, Phi((sqrt(30)*0.45 - t*(1 - 1/(4*29)))/sqrt(1 + t^2/(2*29))) with t = t_(0.95,29)")

    # P4b
    for shift_text, shift_fraction in [("0.30", Fraction(3, 10)), ("0.20", Fraction(1, 5)), ("0.10", Fraction(1, 10))]:
        shift = float(shift_fraction)
        continuous_n = ((z_level + z_power) / shift) ** 2
        n_normal_formula = math.ceil(continuous_n)
        n_normal_scan = smallest_n_reaching_power(lambda n: z_test_power(n, shift, level), 0.80, 2, 5000)
        record_check(f"P4b shift {shift_text}, normal approximation (reading 1): ceil(((z_0.95+z_0.80)/shift)^2) = scan over n", n_normal_formula == n_normal_scan, f"{n_normal_formula}, {n_normal_scan}; before rounding up {continuous_n:.6f}")
        n_normal_other = smallest_n_reaching_power(lambda n: normal_power_with_t_critical_value(n, shift, level), 0.80, 2, 5000)
        n_exact = smallest_n_reaching_power(lambda n: t_test_power_noncentral_t(n, shift, level), 0.80, 2, 5000)
        power_at = t_test_power_noncentral_t(n_exact, shift, level)
        power_before = t_test_power_noncentral_t(n_exact - 1, shift, level)
        integration_at, _ = t_test_power_own_integration(n_exact, shift, level)
        integration_before, _ = t_test_power_own_integration(n_exact - 1, shift, level)
        _, mpmath_at = t_test_power_mpmath_text(n_exact, shift_fraction, level_fraction, 30, t_upper_quantile_scipy(level, n_exact - 1))
        _, mpmath_before = t_test_power_mpmath_text(n_exact - 1, shift_fraction, level_fraction, 30, t_upper_quantile_scipy(level, n_exact - 2))
        agree = abs(power_at - integration_at) < 1e-9 and abs(power_before - integration_before) < 1e-9 and abs(power_at - float(mpmath_at)) < 1e-9 and abs(power_before - float(mpmath_before)) < 1e-9
        crossing = power_before < 0.80 <= power_at and integration_before < 0.80 <= integration_at and float(mpmath_before) < 0.80 <= float(mpmath_at)
        record_check(f"P4b shift {shift_text}, exact: power at n-1 is below 0.80 and at n is at least 0.80 by all three methods, and the three agree within 1e-9", agree and crossing, f"n = {n_exact}: power(n-1) = {power_before:.10f} / {integration_before:.10f} / {mpmath_before}; power(n) = {power_at:.10f} / {integration_at:.10f} / {mpmath_at}")
        add_row("P4b", f"smallest n, normal approximation (shift={shift_text})", str(n_normal_formula), "reading 1: smallest n with Phi(sqrt(n)*shift - z_0.95) >= 0.80, n = ceil(((z_0.95+z_0.80)/shift)^2)", f"before rounding up {continuous_n:.6f}")
        add_row("P4b", f"smallest n, exact noncentral t (shift={shift_text})", str(n_exact), "smallest n with P(T' > t_(0.95,n-1)) >= 0.80, T' noncentral t with n-1 degrees of freedom and noncentrality sqrt(n)*shift", f"power(n-1) = {power_before:.8f}, power(n) = {power_at:.8f}")
        add_row("P4b", f"smallest n, normal approximation (shift={shift_text}), other reading 2", str(n_normal_other), "reading 2: smallest n with Phi(sqrt(n)*shift - t_(0.95,n-1)) >= 0.80", f"power(n-1) = {normal_power_with_t_critical_value(n_normal_other - 1, shift, level):.8f}, power(n) = {normal_power_with_t_critical_value(n_normal_other, shift, level):.8f}")
        n_normal_third = smallest_n_reaching_power(lambda n: normal_approximation_to_noncentral_t_power(n, shift, level), 0.80, 2, 5000)
        add_row("P4b", f"smallest n, normal approximation (shift={shift_text}), other reading 3", str(n_normal_third), "reading 3: smallest n with Phi((sqrt(n)*shift - t*(1 - 1/(4*(n-1))))/sqrt(1 + t^2/(2*(n-1)))) >= 0.80, t = t_(0.95,n-1)", f"power(n-1) = {normal_approximation_to_noncentral_t_power(n_normal_third - 1, shift, level):.8f}, power(n) = {normal_approximation_to_noncentral_t_power(n_normal_third, shift, level):.8f}")

    # P4c
    shift_normal = (z_level + z_power) / math.sqrt(30)
    shift_normal_other = (t_critical_29 + z_power) / math.sqrt(30)
    shift_exact = float(optimize.brentq(lambda shift: t_test_power_noncentral_t(30, shift, level) - 0.80, 0.01, 3.0, xtol=1e-15, rtol=1e-14))
    integration_at_shift, _ = t_test_power_own_integration(30, shift_exact, level)
    _, mpmath_at_shift = t_test_power_mpmath_text(30, Fraction(shift_exact), level_fraction, 30, t_critical_29)
    record_check("P4c exact shift (n=30): the power at the solved shift is 0.80 by own integration and by mpmath integration (within 1e-9)", abs(integration_at_shift - 0.80) < 1e-9 and abs(float(mpmath_at_shift) - 0.80) < 1e-9, f"shift {shift_exact:.12f}: {integration_at_shift:.12f}, mpmath {mpmath_at_shift}")
    simulation_seed += 1
    draws = 4_000_000
    simulated = simulate_t_test_rejection_share(shift_exact, 30, t_critical_29, draws, simulation_seed)
    tolerance = 4.0 * math.sqrt(0.8 * 0.2 / draws)
    record_check(f"P4c exact shift (n=30): simulated power at the solved shift is 0.80 (seed {simulation_seed}, {draws} draws of 30 observations, tolerance {tolerance:.5f} = 4 standard errors)", abs(simulated - 0.80) <= tolerance, f"simulated {simulated:.6f}")
    add_float_row("P4c", "shift at power 0.80, normal approximation (n=30)", shift_normal, 3, "reading 1: (z_0.95 + z_0.80)/sqrt(30)")
    add_float_row("P4c", "shift at power 0.80, exact noncentral t (n=30)", shift_exact, 3, "solution of P(T' > t_(0.95,29)) = 0.80, T' noncentral t with 29 degrees of freedom and noncentrality sqrt(30)*shift")
    add_float_row("P4c", "shift at power 0.80, normal approximation (n=30), other reading 2", shift_normal_other, 3, "reading 2: (t_(0.95,29) + z_0.80)/sqrt(30)")
    shift_normal_third = float(optimize.brentq(lambda shift: normal_approximation_to_noncentral_t_power(30, shift, level) - 0.80, 0.01, 3.0, xtol=1e-15, rtol=1e-14))
    shift_normal_third_closed = (t_critical_29 * (1.0 - 1.0 / 116.0) + z_power * math.sqrt(1.0 + t_critical_29 ** 2 / 58.0)) / math.sqrt(30)
    record_check("P4c reading 3: numerical solution = closed formula (t*(1 - 1/116) + z_0.80*sqrt(1 + t^2/58))/sqrt(30) (within 1e-10)", abs(shift_normal_third - shift_normal_third_closed) < 1e-10, f"{shift_normal_third:.12f}, {shift_normal_third_closed:.12f}")
    add_float_row("P4c", "shift at power 0.80, normal approximation (n=30), other reading 3", shift_normal_third, 3, "reading 3: (t*(1 - 1/116) + z_0.80*sqrt(1 + t^2/58))/sqrt(30) with t = t_(0.95,29)")

    # ---------------------------------------------------------------- P5
    print("== P5")
    rho = Fraction(1, 20)
    add_row("P5", "effective number, formula", "n/(1+(n-1)*rho)", "Var(mean) = sigma^2*(1+(n-1)*rho)/n, set equal to sigma^2/n_eff")
    n_values = [30, 200, 220, 12880]
    effective = {}
    for n in n_values:
        effective[n] = effective_number(n, rho)
        variance_by_matrix = variance_of_mean_from_covariance_matrix(n, rho)
        record_check(f"P5 effective number (rho=0.05, n={n}): formula = 1 / (sum of the covariance matrix / n^2) (relative 1e-9)", abs(float(effective[n]) * variance_by_matrix - 1.0) < 1e-9, f"{float(effective[n]):.10f}, {1.0 / variance_by_matrix:.10f}")
        add_row("P5", f"effective number (rho=0.05,n={n})", f"{float(effective[n]):.1f}", "", f"exactly {effective[n].numerator}/{effective[n].denominator} = {float(effective[n]):.10f}")
    for n, draws in [(30, 400_000), (200, 100_000), (220, 100_000), (12880, 20_000)]:
        simulation_seed += 1
        simulated_variance, _ = simulate_equicorrelated_mean(n, float(rho), 0.0, 0.0, draws, simulation_seed)
        relative_tolerance = 4.0 * math.sqrt(2.0 / draws)
        record_check(f"P5 effective number (rho=0.05, n={n}): simulated 1/variance of the mean agrees (seed {simulation_seed}, {draws} draws of {n} observations, relative tolerance {relative_tolerance:.4f} = 4 standard errors)", abs(simulated_variance * float(effective[n]) - 1.0) <= relative_tolerance, f"simulated effective number {1.0 / simulated_variance:.4f} against {float(effective[n]):.4f}")
    shift_independent = {}
    shift_correlated = {}
    for n in n_values:
        shift_independent[n] = (z_level + z_power) / math.sqrt(n)
        add_float_row("P5", f"mean shift at power 0.80 (rho=0,n={n})", shift_independent[n], 3, "one-sided z-test at level 0.05, (z_0.95+z_0.80)/sqrt(n), in standard deviations of one observation")
    for n in n_values:
        shift_correlated[n] = (z_level + z_power) / math.sqrt(float(effective[n]))
        add_float_row("P5", f"mean shift at power 0.80 (rho=0.05,n={n})", shift_correlated[n], 3, "one-sided z-test at level 0.05, (z_0.95+z_0.80)/sqrt(effective number), in standard deviations of one observation")
    for n, draws in [(30, 1_000_000), (220, 300_000)]:
        simulation_seed += 1
        standard_deviation_of_mean = math.sqrt(variance_of_mean_from_covariance_matrix(n, rho))
        _, simulated = simulate_equicorrelated_mean(n, float(rho), shift_correlated[n], z_level * standard_deviation_of_mean, draws, simulation_seed)
        tolerance = 4.0 * math.sqrt(0.8 * 0.2 / draws)
        record_check(f"P5 shift (rho=0.05, n={n}): simulated power of the z-test on the mean of correlated observations is 0.80 (seed {simulation_seed}, {draws} draws of {n} observations, tolerance {tolerance:.5f} = 4 standard errors)", abs(simulated - 0.80) <= tolerance, f"simulated {simulated:.6f}")
    limit = 1 / rho
    record_check("P5 limit: the effective number at n = 10^12 is within 1e-9 of 1/rho and below it", 0 < float(limit - effective_number(10 ** 12, rho)) < 1e-9, f"{float(effective_number(10 ** 12, rho)):.12f} against {float(limit)}")
    add_row("P5", "limit of the effective number for n to infinity (rho=0.05)", str(limit), "1/rho, approached from below")

    # ---------------------------------------------------------------- P6
    print("== P6")
    s_value, g_value, delta_value = 0.0005, 0.0025, 0.0043
    for label, alpha_fraction in [("0.05", Fraction(1, 20)), ("0.10/144", q / 144)]:
        bound = z_of_alpha[label] + z_level
        bound_mpmath = float(z_upper_mpmath_text(alpha_fraction, 40)) + float(z_upper_mpmath_text(Fraction(1, 20), 40))
        record_check(f"P6a alpha={label}: scipy = mpmath (within 1e-11)", abs(bound - bound_mpmath) < 1e-11, f"{bound:.12f}, {bound_mpmath:.12f}")
        just_above = probability_of_both_rules(0.0, 1.0, bound + 1e-6, float(alpha_fraction))
        at_bound = probability_of_both_rules(0.0, 1.0, bound, float(alpha_fraction))
        just_below = probability_of_both_rules(0.0, 1.0, bound - 1e-6, float(alpha_fraction))
        record_check(f"P6a alpha={label}: with s = 1 an interval of G that satisfies both rules exists just above the bound and not at or below it", just_above > 0.0 and at_bound == 0.0 and just_below == 0.0, f"{just_above:.3e}, {at_bound}, {just_below}")
        add_float_row("P6a", f"smallest delta/s (alpha={label})", bound, 4, "z_(1-alpha) + z_0.95; both rules are strict inequalities, so a value of G exists only for delta/s strictly above this number: it is the greatest lower bound and is not itself attained")
        smallest_with_four_decimals = (math.floor(bound * 10_000) + 1) / 10_000
        works_there = probability_of_both_rules(0.0, 1.0, smallest_with_four_decimals, float(alpha_fraction)) > 0.0
        works_one_step_below = probability_of_both_rules(0.0, 1.0, smallest_with_four_decimals - 0.0001, float(alpha_fraction)) > 0.0
        record_check(f"P6a alpha={label}, other reading: with s = 1 some G satisfies both rules at delta = {smallest_with_four_decimals:.4f} and none at {smallest_with_four_decimals - 0.0001:.4f}", works_there and not works_one_step_below, f"{works_there}, {works_one_step_below}")
        add_row("P6a", f"smallest delta/s with 4 decimals for which some G satisfies both rules (alpha={label}), other reading", f"{smallest_with_four_decimals:.4f}", "other reading: the smallest number with 4 decimals that lies strictly above the bound z_(1-alpha) + z_0.95" + ("; the bound rounded to 4 decimals lies below the bound, and at that rounded value no G satisfies both rules" if float(f"{bound:.4f}") < bound else ""), f"bound {bound:.10f}")
    for label, alpha_fraction in [("0.05", Fraction(1, 20)), ("0.10/144", q / 144)]:
        alpha = float(alpha_fraction)
        probability = probability_of_both_rules(g_value, s_value, delta_value, alpha)
        by_quadrature, quadrature_error = probability_of_both_rules_by_quadrature(g_value, s_value, delta_value, alpha)
        by_mpmath_text = probability_of_both_rules_mpmath_text(Fraction(5), Fraction(43, 5), alpha_fraction, 40)
        record_check(f"P6b alpha={label}: closed formula = quadrature of the density of G = mpmath with exact g/s = 5 and delta/s = 8.6 (within 1e-9)", abs(probability - by_quadrature) < 1e-9 and abs(probability - float(by_mpmath_text)) < 1e-9, f"{probability:.12f}, {by_quadrature:.12f} (quadrature error estimate {quadrature_error:.1e}), mpmath {by_mpmath_text}")
        simulation_seed += 1
        draws = 10_000_000
        simulated = simulate_both_rules_share(g_value, s_value, delta_value, alpha, draws, simulation_seed)
        tolerance = 4.0 * math.sqrt(probability * (1.0 - probability) / draws)
        record_check(f"P6b alpha={label}: simulated share of G satisfying both rules agrees (seed {simulation_seed}, {draws} draws, tolerance {tolerance:.5f} = 4 standard errors)", abs(simulated - probability) <= tolerance, f"simulated {simulated:.6f} against {probability:.6f}")
        add_float_row("P6b", f"P(both rules) (alpha={label}; s=0.0005,g=0.0025,delta=0.0043)", probability, 4, "Phi(delta/s - z_0.95 - g/s) - Phi(z_(1-alpha) - g/s)")

    # ---------------------------------------------------------------- P7
    print("== P7")
    half_point = float(special.ndtri(0.75))
    half_point_checks = [NormalDist().inv_cdf(0.75), half_probability_point_by_bisection_on_erf(), float(z_upper_mpmath_text(Fraction(1, 4), 40))]
    record_check("P7: scipy = statistics module = bisection on erf = mpmath (within 1e-13)", all(abs(half_point - other) < 1e-13 for other in half_point_checks), f"{half_point:.15f}; mpmath {z_upper_mpmath_text(Fraction(1, 4), 40)}")
    record_check("P7: erf(z / sqrt 2) = 0.5 (within 1e-14)", abs(math.erf(half_point / math.sqrt(2.0)) - 0.5) < 1e-14, f"{math.erf(half_point / math.sqrt(2.0)):.16f}")
    add_float_row("P7", "z with P(|Z|<=z)=0.50", half_point, 8, "z = the 0.75 quantile of the standard normal distribution")

    # ---------------------------------------------------------------- output
    failed = [check for check in checks if not check[1]]
    print(f"== CHECKS: {len(checks) - len(failed)} passed, {len(failed)} failed, {len(checks)} in all")
    for label, _, detail in failed:
        print(f"FAILED CHECK | {label} | {detail}")
    mode = "w" if arguments.replace_own_earlier_output else "x"
    with open(arguments.output_path, mode, encoding="utf-8", newline="") as output_file:
        output_file.write("problem\tquantity\tvalue\tnote\n")
        for row in rows:
            output_file.write("\t".join(row) + "\n")
    print(f"== WROTE {len(rows)} rows (plus the header row) to {arguments.output_path}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
