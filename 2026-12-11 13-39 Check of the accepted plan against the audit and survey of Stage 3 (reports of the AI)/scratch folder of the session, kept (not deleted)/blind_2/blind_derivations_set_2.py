#!/usr/bin/env python3
"""
Blind derivations, set 2 (helper agent blind-checker, written 2026-12-11).

What this program does. It computes the quantities of questions Q1 to Q8 of the brief with exact
arithmetic (Python integers, fractions and decimals) wherever that is possible, repeats each group by
a second route that does not reuse the first (enumeration of all cases, a different formula, numerical
integration, a library routine, or a simulation with a fixed seed), prints both, and writes the table
of results as a tab-separated file.

Usage:
  ulimit -v 4000000
  timeout 3000 ~/Downloads/python_venv/.venv-3.14/bin/python -I -B blind_derivations_set_2.py --out "<path of the .tsv>" [--skip-simulations]

Memory. The largest object is one chunk of the direct simulation of Q1: SIM_CHUNK x 2201 float64
(10,000 x 2201 x 8 bytes = 176 MB). Every loop is bounded by the constants set below.

Every simulated number is printed with the word "simulated", its seed and its number of draws.
No simulated number is written into the table of results.
"""

import argparse
import itertools
import math
import random
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction as F
from math import comb

# ----------------------------------------------------------------------------------------------
# constants
# ----------------------------------------------------------------------------------------------
SEED = 20261211                 # base seed; each simulation adds its own offset, printed with its result
SIM_DIRECT_DRAWS = 400_000      # Q1 null, direct simulation of 2201 continuous values per draw
SIM_CHUNK = 10_000              # rows per chunk of the direct simulation
SIM_MIXTURE_DRAWS = 10_000_000  # Q1 null, simulation through U ~ Uniform(0,1) and binomial counts
SIM_POWER_DRAWS = 10_000_000    # Q1 power, binomial counts
SIM_BLOCK = 1_000_000           # block size of the two binomial simulations
Q2_SCAN_EXTRA = 150             # how far beyond the first n with P >= 0.95 the scan goes on (monotonicity check)


def make_recorders():
    """Returns two new lists (rows of the output table; checks that were run) and the two functions that fill them.
    main() makes one pair and hands the two functions to every question function, so that no question function
    writes to an object that it was not given."""
    rows = []
    checks = []

    def row(problem, quantity, value, note=""):
        for field in (problem, quantity, value, note):
            if any(ch in field for ch in "\t\n\r"):
                raise ValueError("tab or line break inside a field: " + repr(field))
        rows.append((problem, quantity, value, note))

    def check(name, passed, detail=""):
        checks.append((name, bool(passed)))
        print(("PASS  " if passed else "FAIL  ") + name + ((" | " + detail) if detail else ""))

    return rows, checks, row, check


def fmt(x, decimals):
    """Decimal string of the exact fraction x with `decimals` places, rounded half away from zero, with integers only."""
    x = F(x)
    negative = x < 0
    scaled = abs(x) * 10 ** decimals
    q = (2 * scaled.numerator + scaled.denominator) // (2 * scaled.denominator)
    digits = str(q).rjust(decimals + 1, "0")
    text = (digits[:-decimals] + "." + digits[-decimals:]) if decimals > 0 else digits
    return ("-" + text) if (negative and q != 0) else text


def fmt_float(x, decimals):
    """Decimal string of a float, rounded half up at `decimals` places (from the float's shortest repr)."""
    return str(Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_UP))


# ----------------------------------------------------------------------------------------------
# Q1  two-stage Monte Carlo test
# ----------------------------------------------------------------------------------------------
Q1_N1 = 200
Q1_SETTINGS = [(2000, 0), (2000, 5), (2000, 10), (1239, 5)]


def q1_null_pmf_rank_route(n1, n2, k):
    """Exact null distribution of the reported p, as {value of p: probability}.

    Rank argument: with exchangeability and no ties, X (the number of all n = n1 + n2 copies that are >= the
    observed value) is uniform on 0..n; given X = x, the x copies that are >= the observed value are a
    uniformly random subset of the n copies, so X1 (how many of them are among the first n1) is
    hypergeometric: P(X1 = x1 | X = x) = C(x, x1) C(n - x, n1 - x1) / C(n, n1). X1 itself is uniform on 0..n1.
    """
    n = n1 + n2
    c_n = comb(n, n1)
    pmf = {}
    for x1 in range(k + 1, n1 + 1):                       # the test stops after stage 1
        a = F(x1 + 1, n1 + 1)
        pmf[a] = pmf.get(a, F(0)) + F(1, n1 + 1)
    for x in range(0, k + n2 + 1):                        # stage 2 is reached: X1 <= k, X = X1 + X2
        s = 0
        for x1 in range(0, min(k, x) + 1):
            if x - x1 <= n2:
                s += comb(x, x1) * comb(n - x, n1 - x1)
        if s > 0:
            a = F(x + 1, n + 1)
            pmf[a] = pmf.get(a, F(0)) + F(s, c_n * (n + 1))
    return pmf


def q1_null_pmf_mixture_route(n1, n2, k):
    """Second exact route. For independent continuous values, U = P(a copy >= the observed value | observed value)
    is uniform on (0, 1), and given U the counts X1 ~ Bin(n1, U) and X2 ~ Bin(n2, U) are independent.
    Integrating U out (Beta integral): P(X1 = x1, X2 = x2) = C(n1, x1) C(n2, x2) (x1 + x2)! (n - x1 - x2)! / (n + 1)!,
    and P(X1 = x1) = C(n1, x1) x1! (n1 - x1)! / (n1 + 1)!.
    """
    n = n1 + n2
    fact = [1] * (n + 2)
    for i in range(1, n + 2):
        fact[i] = fact[i - 1] * i
    pmf = {}
    for x1 in range(k + 1, n1 + 1):
        a = F(x1 + 1, n1 + 1)
        pmf[a] = pmf.get(a, F(0)) + F(comb(n1, x1) * fact[x1] * fact[n1 - x1], fact[n1 + 1])
    numer = {}
    for x1 in range(0, min(k, n1) + 1):
        for x2 in range(0, n2 + 1):
            x = x1 + x2
            numer[x] = numer.get(x, 0) + comb(n1, x1) * comb(n2, x2) * fact[x] * fact[n - x]
    for x, s in numer.items():
        a = F(x + 1, n + 1)
        pmf[a] = pmf.get(a, F(0)) + F(s, fact[n + 1])
    return pmf


def q1_brute_force_pmf(n1, n2, k):
    """Distribution of p by listing every one of the (n1 + n2 + 1)! equally likely orderings (small cases only)."""
    n = n1 + n2
    counts = {}
    for perm in itertools.permutations(range(n + 1)):
        observed = perm[0]
        x1 = sum(1 for v in perm[1:n1 + 1] if v >= observed)
        if x1 > k:
            p = F(x1 + 1, n1 + 1)
        else:
            x = x1 + sum(1 for v in perm[n1 + 1:] if v >= observed)
            p = F(x + 1, n + 1)
        counts[p] = counts.get(p, 0) + 1
    total = math.factorial(n + 1)
    return {a: F(c, total) for a, c in counts.items()}


def q1_cdf_minus_a(pmf):
    """List of (P(p <= a) - a, a) over the values a that p can take, in increasing order of a."""
    out = []
    cum = F(0)
    for a in sorted(pmf):
        cum += pmf[a]
        out.append((cum - a, a))
    return out


def q1_cdf(pmf, t):
    return sum((pr for a, pr in pmf.items() if a <= t), F(0))


def binom_pmf_exact(n, pi, x):
    return comb(n, x) * pi ** x * (1 - pi) ** (n - x)


def q1_power_two_stage(n1, n2, k, pi, threshold):
    """P(p <= threshold) when every copy is >= the observed value independently with probability pi (exact)."""
    n = n1 + n2
    cut_all = math.floor(threshold * (n + 1)) - 1        # stage-2 p <= threshold  <=>  X <= cut_all
    total = F(0)
    for x1 in range(0, n1 + 1):
        p1 = binom_pmf_exact(n1, pi, x1)
        if x1 > k:
            if F(x1 + 1, n1 + 1) <= threshold:
                total += p1
        else:
            c = min(cut_all - x1, n2)
            if c >= 0:
                total += p1 * sum((binom_pmf_exact(n2, pi, x2) for x2 in range(0, c + 1)), F(0))
    return total


def q1_power_one_stage(n, pi, threshold):
    c = min(math.floor(threshold * (n + 1)) - 1, n)
    if c < 0:
        return F(0)
    return sum((binom_pmf_exact(n, pi, x) for x in range(0, c + 1)), F(0))


def q1_sim_direct(seed, draws, chunk, n1, n2_list):
    """Direct simulation of the null: per draw 1 + n1 + max(n2) independent Uniform(0,1) values; column 0 is the observed value."""
    import numpy as np
    rng = np.random.default_rng(seed)
    n2_max = max(n2_list)
    x1_all = np.empty(draws, dtype=np.int64)
    x2_all = {n2: np.empty(draws, dtype=np.int64) for n2 in n2_list}
    ties = 0
    done = 0
    while done < draws:
        m = min(chunk, draws - done)
        values = rng.random((m, 1 + n1 + n2_max))
        ge = values[:, 1:] >= values[:, :1]
        ties += int((values[:, 1:] == values[:, :1]).sum())
        x1_all[done:done + m] = ge[:, :n1].sum(axis=1)
        for n2 in n2_list:
            x2_all[n2][done:done + m] = ge[:, n1:n1 + n2].sum(axis=1)
        done += m
    return x1_all, x2_all, ties


def q1_sim_prob_p_le(x1, x2, n1, n2, k, t_num, t_den):
    """Share of draws with p <= t_num / t_den, compared with integers (no rounding of p)."""
    import numpy as np
    n = n1 + n2
    stop = x1 > k
    le_stage1 = (x1 + 1) * t_den <= t_num * (n1 + 1)
    le_stage2 = (x1 + x2 + 1) * t_den <= t_num * (n + 1)
    return float(np.mean(np.where(stop, le_stage1, le_stage2)))


def do_q1(skip_simulations, row, check):
    print("\n==================== Q1 ====================")
    n1 = Q1_N1
    pmfs = {}
    for (n2, k) in Q1_SETTINGS:
        pmf = q1_null_pmf_rank_route(n1, n2, k)
        pmfs[(n2, k)] = pmf
        total = sum(pmf.values(), F(0))
        check(f"Q1 null pmf sums to 1 exactly, N2={n2}, k={k}", total == 1)
        pmf2 = q1_null_pmf_mixture_route(n1, n2, k)
        check(f"Q1 null pmf: rank route == mixture route (exact fractions), N2={n2}, k={k}", pmf == pmf2)

    # brute force over all orderings for small analogues of the design
    for (b1, b2, bk) in [(3, 4, 0), (3, 4, 1), (2, 5, 1), (4, 3, 2), (1, 1, 0), (3, 5, 2)]:
        brute = q1_brute_force_pmf(b1, b2, bk)
        formula = q1_null_pmf_rank_route(b1, b2, bk)
        worst = max(d for d, _ in q1_cdf_minus_a(brute))
        check(f"Q1 brute force over all {math.factorial(b1 + b2 + 1)} orderings == formula, N1={b1}, N2={b2}, k={bk}", brute == formula,
              f"max over support of P(p<=a)-a = {worst}; distinct values = {len(brute)}")

    # exhaustive validity scan over small designs with the formula (all N1 <= 12, N2 <= 12, k < N1)
    worst_small = None
    n_designs = 0
    for b1 in range(1, 13):
        for b2 in range(1, 13):
            for bk in range(0, b1):
                d = max(dd for dd, _ in q1_cdf_minus_a(q1_null_pmf_rank_route(b1, b2, bk)))
                n_designs += 1
                worst_small = d if worst_small is None else max(worst_small, d)
    check(f"Q1 validity: max of P(p<=a)-a is exactly 0 in every one of {n_designs} small designs (N1, N2 in 1..12, k in 0..N1-1)", worst_small == 0)

    # (a) and (b)
    for (n2, k) in Q1_SETTINGS:
        pmf = pmfs[(n2, k)]
        n = n1 + n2
        diffs = q1_cdf_minus_a(pmf)
        d_max, a_max = max(diffs)
        d_min, a_min = min(diffs)
        zeros = [a for d, a in diffs if d == 0]
        positive = [a for d, a in diffs if d > 0]
        d_max_below_one = max(d for d, a in diffs if a < 1)
        zeros_text = ", ".join(str(a) for a in zeros)
        print(f"N2={n2}, k={k}: values of p: {len(pmf)}; max diff = {d_max} at a = {a_max}; max diff over a<1 = {d_max_below_one}; "
              f"number of values with diff > 0: {len(positive)}; values with diff = 0: {zeros_text}; "
              f"min diff = {fmt(d_min, 10)} at a = {a_min} = {fmt(a_min, 10)}")
        check(f"Q1a P(p<=a)-a is <= 0 at every one of the {len(pmf)} values that p can take, and its maximum is exactly 0, N2={n2}, k={k}", len(positive) == 0 and d_max == 0)
        # Where the difference is exactly 0. (My first guess, "a=j/(N1+N2+1) for j=1..k+1 and a=1 only", was incomplete: the exact
        # computation showed further zeros, and the reason is simple. For a stage-1 value a=j/(N1+1) that is not smaller than the
        # largest stage-2 value (k+N2+1)/(N1+N2+1), every stage-2 outcome has p<=a, so {p<=a} = {X1+1<=j} and P(p<=a) = j/(N1+1) = a.)
        largest_stage2 = F(k + n2 + 1, n + 1)
        j_first = math.ceil(largest_stage2 * (n1 + 1))
        expected_zeros = sorted(set([F(j, n + 1) for j in range(1, k + 2)] + [F(j, n1 + 1) for j in range(j_first, n1 + 2)]))
        check(f"Q1a the difference is exactly 0 at a=j/(N1+N2+1) for j=1..k+1 and at a=j/(N1+1) for j={j_first}..{n1 + 1}, and nowhere else, N2={n2}, k={k}", zeros == expected_zeros,
              f"{len(zeros)} values with P(p<=a)=a")
        row("Q1a", f"Is P(p<=a) <= a for every a in (0,1)? N2={n2}, k={k}",
            "yes",
            "proved for every N1, N2 and k (proof in the report); exact check: P(p<=a)-a is <= 0 at every value that p can take")
        row("Q1a", f"maximum of P(p<=a)-a over all values a that p can take, N2={n2}, k={k}",
            fmt(d_max, 7),
            f"exactly 0 (a fraction, not a rounding); P(p<=a)=a at {len(zeros)} of the {len(pmf)} values: a=j/{n + 1} for j=1..{k + 1} and a=j/{n1 + 1} for j={j_first}..{n1 + 1} (a=1 included); at every other value the difference is negative; the maximum over the values a<1 alone is also exactly 0")
        row("Q1a", f"EXTRA, not asked: minimum of P(p<=a)-a over all values a that p can take, N2={n2}, k={k}",
            fmt(d_min, 7),
            f"reached at a={a_min}={fmt(a_min, 7)}; 10 decimals: {fmt(d_min, 10)}")
        # (b)
        stage1_values = {F(x1 + 1, n1 + 1) for x1 in range(k + 1, n1 + 1)}
        stage2_values = {F(x + 1, n + 1) for x in range(0, k + n2 + 1)}
        common = sorted(stage1_values & stage2_values)
        check(f"Q1b count from the pmf == |stage-1 values| + |stage-2 values| - |common|, N2={n2}, k={k}",
              len(pmf) == len(stage1_values) + len(stage2_values) - len(common) and all(pr > 0 for pr in pmf.values()),
              f"{len(stage1_values)} + {len(stage2_values)} - {len(common)} = {len(pmf)}; common values: {[str(c) for c in common]}; gcd({n1 + 1},{n + 1}) = {math.gcd(n1 + 1, n + 1)}; every value has a positive probability")
        row("Q1b", f"number of distinct values that p can take, N2={n2}, k={k}",
            str(len(pmf)),
            f"{len(stage1_values)} stage-1 values (X1+1)/{n1 + 1} with X1={k + 1}..{n1}, plus {len(stage2_values)} stage-2 values (X+1)/{n + 1} with X=0..{k + n2}, minus {len(common)} common"
            + (f" ({', '.join(str(c) for c in common)})" if common else "") + f"; the value p=1 (X1={n1}) is counted, {len(pmf) - 1} values lie strictly between 0 and 1")

    # (c)
    thresholds_c = [("0.10/144", F(1, 1440)), ("0.05", F(1, 20)), ("0.10", F(1, 10))]
    exact_c = {}
    for k in (0, 5, 10):
        pmf = pmfs[(2000, k)]
        for name, t in thresholds_c:
            val = q1_cdf(pmf, t)
            exact_c[(k, name)] = val
            row("Q1c", f"P(p<={name}), N2=2000, k={k}", fmt(val, 5), f"null hypothesis; 10 decimals: {fmt(val, 10)}")
            print(f"Q1c exact: k={k}, P(p<={name}) = {fmt(val, 10)}")
    check("Q1c P(p<=0.10/144) equals 1/2201 for k=0, 5, 10", all(exact_c[(k, "0.10/144")] == F(1, 2201) for k in (0, 5, 10)))
    # the same three thresholds compared as floats, as a program would (p as a float, threshold as a float)
    for k in (0, 5, 10):
        pmf = pmfs[(2000, k)]
        for name, t in thresholds_c:
            thr_float = {"0.10/144": 0.10 / 144, "0.05": 0.05, "0.10": 0.10}[name]
            val_float_rule = sum((pr for a, pr in pmf.items() if a.numerator / a.denominator <= thr_float), F(0))
            check(f"Q1c the comparison in floats selects the same values of p as the exact comparison, k={k}, P(p<={name})", val_float_rule == exact_c[(k, name)])

    # (c) third route: numerical integration over U with library binomial routines (floats)
    try:
        from scipy import integrate, stats
        for k in (0, 5, 10):
            for name, t in thresholds_c:
                s1 = math.floor(t * 201) - 1          # stage 1: X1 <= s1
                c = math.floor(t * 2201) - 1          # stage 2: X <= c

                def integrand(u, k=k, s1=s1, c=c):
                    val = 0.0
                    if s1 >= k + 1:
                        val += stats.binom.cdf(s1, 200, u) - stats.binom.cdf(k, 200, u)
                    for x1 in range(0, k + 1):
                        if c - x1 >= 0:
                            val += stats.binom.pmf(x1, 200, u) * stats.binom.cdf(c - x1, 2000, u)
                    return val
                pieces = [0.0, 0.001, 0.003, 0.01, 0.03, 0.06, 0.1, 0.15, 0.2, 0.3, 0.5, 1.0]
                num = sum(integrate.quad(integrand, lo, hi, epsabs=1e-13, epsrel=1e-11, limit=400)[0] for lo, hi in zip(pieces[:-1], pieces[1:]))
                check(f"Q1c numerical integration over U agrees with the exact value to 1e-8, k={k}, P(p<={name})",
                      abs(num - float(exact_c[(k, name)])) < 1e-8, f"integral {num:.10f}, exact {float(exact_c[(k, name)]):.10f}")
    except ImportError as err:
        print("scipy not available, integration check not run:", err)

    # (d)
    pis = [("0.001", F(1, 1000)), ("0.003", F(3, 1000))]
    exact_d = {}
    for pi_name, pi in pis:
        for r in (1, 5, 10):
            t = F(r, 1440)
            for k in (0, 5, 10):
                val = q1_power_two_stage(200, 2000, k, pi, t)
                exact_d[(pi_name, r, k)] = val
                row("Q1d", f"P(p<={r}*0.10/144), two-stage, N2=2000, k={k}, pi={pi_name}", fmt(val, 4),
                    f"threshold {r}/1440; equals P(X1<={k} and X<={math.floor(t * 2201) - 1}); 8 decimals: {fmt(val, 8)}")
                print(f"Q1d exact: pi={pi_name}, r={r}, k={k}: {fmt(val, 10)}")
            val = q1_power_one_stage(2200, pi, t)
            exact_d[(pi_name, r, "one")] = val
            row("Q1d", f"P(p<={r}*0.10/144), one-stage with 2200 copies, pi={pi_name}", fmt(val, 4),
                f"threshold {r}/1440; equals P(X<={math.floor(t * 2201) - 1}) for X binomial(2200, pi); 8 decimals: {fmt(val, 8)}")
            print(f"Q1d exact: pi={pi_name}, r={r}, one-stage: {fmt(val, 10)}")

    # (d) second route: library binomial routines in floats, written from the definition of the test
    try:
        from scipy import stats
        for pi_name, pi in pis:
            pif = float(pi)
            for r in (1, 5, 10):
                thr = r * 0.10 / 144
                for k in (0, 5, 10):
                    total = 0.0
                    for x1 in range(0, 201):
                        px1 = stats.binom.pmf(x1, 200, pif)
                        if x1 > k:
                            if (x1 + 1) / 201 <= thr:
                                total += px1
                        else:
                            for x2 in range(0, 2001):
                                if (x1 + x2 + 1) / 2201 <= thr:
                                    total += px1 * stats.binom.pmf(x2, 2000, pif)
                                else:
                                    break
                    check(f"Q1d library floats agree with exact to 1e-10, pi={pi_name}, r={r}, k={k}", abs(total - float(exact_d[(pi_name, r, k)])) < 1e-10,
                          f"{total:.10f}")
                total = sum(stats.binom.pmf(x, 2200, pif) for x in range(0, 2201) if (x + 1) / 2201 <= thr)
                check(f"Q1d library floats agree with exact to 1e-10, pi={pi_name}, r={r}, one-stage", abs(total - float(exact_d[(pi_name, r, 'one')])) < 1e-10,
                      f"{total:.10f}")
    except ImportError as err:
        print("scipy not available, library check of Q1d not run:", err)

    if skip_simulations:
        print("simulations of Q1 skipped by option")
        return

    import numpy as np
    # simulation 1: direct, from 2201 continuous values per draw (no step of the derivation is used)
    seed1 = SEED + 1
    x1, x2, ties = q1_sim_direct(seed1, SIM_DIRECT_DRAWS, SIM_CHUNK, 200, [2000, 1239])
    print(f"simulated (direct): seed {seed1}, draws {SIM_DIRECT_DRAWS}, ties between the observed value and a copy: {ties}")
    for (n2, k) in Q1_SETTINGS:
        for name, t in thresholds_c:
            sim = q1_sim_prob_p_le(x1, x2[n2], 200, n2, k, t.numerator, t.denominator)
            exact = float(q1_cdf(pmfs[(n2, k)], t))
            se = math.sqrt(max(exact * (1 - exact), 1e-12) / SIM_DIRECT_DRAWS)
            check(f"Q1 null, simulated (direct, seed {seed1}, {SIM_DIRECT_DRAWS} draws) within 4 standard errors of exact: N2={n2}, k={k}, P(p<={name})",
                  abs(sim - exact) <= 4 * se, f"simulated {sim:.6f}, exact {exact:.6f}, tolerance {4 * se:.6f}")
    # simulated validity over a grid of levels a
    grid = [F(i, 1000) for i in range(1, 1000)]
    for (n2, k) in Q1_SETTINGS:
        worst = max(q1_sim_prob_p_le(x1, x2[n2], 200, n2, k, a.numerator, a.denominator) - float(a) for a in grid)
        print(f"simulated (direct, seed {seed1}, {SIM_DIRECT_DRAWS} draws): N2={n2}, k={k}: largest simulated P(p<=a)-a over a=0.001..0.999 is {worst:+.6f} (noise allowance about {4 * math.sqrt(0.25 / SIM_DIRECT_DRAWS):.6f})")
    del x1, x2

    # simulation 2: U ~ Uniform(0,1), counts binomial given U (finer, uses the mixture representation)
    seed2 = SEED + 2
    rng = np.random.default_rng(seed2)
    hits = {}
    for start in range(0, SIM_MIXTURE_DRAWS, SIM_BLOCK):
        m = min(SIM_BLOCK, SIM_MIXTURE_DRAWS - start)
        u = rng.random(m)
        bx1 = rng.binomial(200, u).astype(np.int64)
        bx2 = {2000: rng.binomial(2000, u).astype(np.int64), 1239: rng.binomial(1239, u).astype(np.int64)}
        for (n2, k) in Q1_SETTINGS:
            for name, t in thresholds_c:
                key = (n2, k, name)
                hits[key] = hits.get(key, 0.0) + m * q1_sim_prob_p_le(bx1, bx2[n2], 200, n2, k, t.numerator, t.denominator)
    for (n2, k) in Q1_SETTINGS:
        for name, t in thresholds_c:
            sim = hits[(n2, k, name)] / SIM_MIXTURE_DRAWS
            exact = float(q1_cdf(pmfs[(n2, k)], t))
            se = math.sqrt(max(exact * (1 - exact), 1e-12) / SIM_MIXTURE_DRAWS)
            check(f"Q1 null, simulated (mixture, seed {seed2}, {SIM_MIXTURE_DRAWS} draws) within 4 standard errors of exact: N2={n2}, k={k}, P(p<={name})",
                  abs(sim - exact) <= 4 * se, f"simulated {sim:.6f}, exact {exact:.6f}, tolerance {4 * se:.6f}")

    # simulation 3: power
    seed3 = SEED + 3
    rng = np.random.default_rng(seed3)
    for pi_name, pi in pis:
        hits = {}
        for start in range(0, SIM_POWER_DRAWS, SIM_BLOCK):
            m = min(SIM_BLOCK, SIM_POWER_DRAWS - start)
            bx1 = rng.binomial(200, float(pi), m).astype(np.int64)
            bx2 = rng.binomial(2000, float(pi), m).astype(np.int64)
            for r in (1, 5, 10):
                for k in (0, 5, 10):
                    hits[(r, k)] = hits.get((r, k), 0.0) + m * q1_sim_prob_p_le(bx1, bx2, 200, 2000, k, r, 1440)
                hits[(r, "one")] = hits.get((r, "one"), 0.0) + float(np.sum((bx1 + bx2 + 1) * 1440 <= r * 2201))
        for r in (1, 5, 10):
            for k in (0, 5, 10, "one"):
                sim = hits[(r, k)] / SIM_POWER_DRAWS
                exact = float(exact_d[(pi_name, r, k)])
                se = math.sqrt(max(exact * (1 - exact), 1e-12) / SIM_POWER_DRAWS)
                check(f"Q1d simulated (seed {seed3}, {SIM_POWER_DRAWS} draws) within 4 standard errors of exact: pi={pi_name}, r={r}, k={k}",
                      abs(sim - exact) <= 4 * se, f"simulated {sim:.7f}, exact {exact:.7f}, tolerance {4 * se:.7f}")


# ----------------------------------------------------------------------------------------------
# Q2  binomial
# ----------------------------------------------------------------------------------------------
def binom_pmf_numerators(n, a, b, pow_a, pow_c):
    """P(X = i) = result[i] / b**n for X ~ Binomial(n, a/b); integers only. pow_a[i] = a**i, pow_c[i] = (b-a)**i."""
    return [comb(n, i) * pow_a[i] * pow_c[n - i] for i in range(n + 1)]


def do_q2(row, check):
    print("\n==================== Q2 ====================")
    # (a)
    n, a, b = 60, 1, 5
    pow_a = [a ** i for i in range(n + 1)]
    pow_c = [(b - a) ** i for i in range(n + 1)]
    nums = binom_pmf_numerators(n, a, b, pow_a, pow_c)
    den = b ** n
    cdf = []
    cum = 0
    for v in nums:
        cum += v
        cdf.append(F(cum, den))
    check("Q2a pmf sums to 1", cdf[-1] == 1)
    mean = sum(i * v for i, v in enumerate(nums)) / F(den)
    q05 = next(x for x in range(n + 1) if cdf[x] >= F(5, 100))
    q95 = next(x for x in range(n + 1) if cdf[x] >= F(95, 100))
    row("Q2a", "mean of X, n=60, p=0.20", str(mean), "n*p; also obtained as the sum of x*P(X=x)")
    row("Q2a", "smallest x with P(X<=x)>=0.05, n=60, p=0.20", str(q05),
        f"P(X<={q05 - 1})={fmt(cdf[q05 - 1], 6)}, P(X<={q05})={fmt(cdf[q05], 6)}")
    row("Q2a", "smallest x with P(X<=x)>=0.95, n=60, p=0.20", str(q95),
        f"P(X<={q95 - 1})={fmt(cdf[q95 - 1], 6)}, P(X<={q95})={fmt(cdf[q95], 6)}")
    row("Q2a", "P(X<=6), n=60, p=0.20", fmt(cdf[6], 4), f"8 decimals: {fmt(cdf[6], 8)}")
    print(f"Q2a: mean {mean}; q05 {q05}; q95 {q95}; P(X<=6) {fmt(cdf[6], 10)}; P(X<=5) {fmt(cdf[5], 10)}; P(X<=7) {fmt(cdf[7], 10)}; P(X<=16) {fmt(cdf[16], 10)}; P(X<=17) {fmt(cdf[17], 10)}")
    try:
        from scipy import stats
        check("Q2a library: ppf(0.05), ppf(0.95), cdf(6) agree", int(stats.binom.ppf(0.05, 60, 0.2)) == q05 and int(stats.binom.ppf(0.95, 60, 0.2)) == q95
              and abs(stats.binom.cdf(6, 60, 0.2) - float(cdf[6])) < 1e-12 and abs(stats.binom.mean(60, 0.2) - float(mean)) < 1e-12,
              f"library: {stats.binom.ppf(0.05, 60, 0.2)}, {stats.binom.ppf(0.95, 60, 0.2)}, {stats.binom.cdf(6, 60, 0.2):.10f}")
    except ImportError as err:
        print("scipy not available:", err)

    # (b)
    for p_name, p in [("0.10", F(1, 10)), ("0.20", F(1, 5)), ("0.25", F(1, 4)), ("0.30", F(3, 10)), ("0.50", F(1, 2))]:
        a, b = p.numerator, p.denominator
        q = min(p, 1 - p)
        n_star = math.ceil(F(30) / q)
        assert n_star * q >= 30 and (n_star - 1) * q < 30
        n_star_float = next(nn for nn in range(1, 10000) if nn * min(float(p_name), 1 - float(p_name)) >= 30)
        check(f"Q2b n* is the same with float arithmetic, p={p_name}", n_star_float == n_star, f"exact {n_star}, float {n_star_float}")
        n_max = 1200
        pow_a = [a ** i for i in range(n_max + 1)]
        pow_c = [(b - a) ** i for i in range(n_max + 1)]

        def probs(nn, a=a, b=b, pow_a=pow_a, pow_c=pow_c):
            nums = binom_pmf_numerators(nn, a, b, pow_a, pow_c)
            den = b ** nn
            below = F(sum(nums[:30]), den)                                   # P(X < 30) = P(X <= 29)
            both = F(sum(nums[30:nn - 30 + 1]), den) if nn >= 60 else F(0)   # P(30 <= X <= n - 30)
            return below, both
        below, both = probs(n_star)
        row("Q2b", f"n* = smallest n with n*min(p,1-p)>=30, p={p_name}", str(n_star), "")
        row("Q2b", f"P(X<30) at n=n*={n_star}, p={p_name}", fmt(below, 4), f"P(X<=29); 8 decimals: {fmt(below, 8)}")
        row("Q2b", f"P(X>=30 and n-X>=30) at n=n*={n_star}, p={p_name}", fmt(both, 4), f"P(30<=X<=n-30); 8 decimals: {fmt(both, 8)}")
        # smallest n with P(30 <= X <= n-30) >= 0.95: scan every n from 1 upward
        first = None
        nn = 1
        values = {}
        while nn <= n_max:
            _, v = probs(nn)
            values[nn] = v
            if first is None and v >= F(95, 100):
                first = nn
            if first is not None and nn >= first + Q2_SCAN_EXTRA:
                break
            nn += 1
        assert first is not None
        monotone = all(values[i + 1] >= values[i] for i in range(1, max(values)))
        stays = all(values[i] >= F(95, 100) for i in range(first, max(values) + 1))
        check(f"Q2b P(30<=X<=n-30) is nondecreasing in n for n=1..{max(values)} and stays >=0.95 from the first n on, p={p_name}", monotone and stays)
        row("Q2b", f"smallest n with P(X>=30 and n-X>=30)>=0.95, p={p_name}", str(first),
            f"at n={first - 1}: {fmt(values[first - 1], 6)}; at n={first}: {fmt(values[first], 6)}; every n from 1 to {max(values)} was scanned, the probability never falls as n grows, so a search that starts at n* gives the same n")
        print(f"Q2b p={p_name}: n*={n_star}; P(X<30)={fmt(below, 8)}; P(both)={fmt(both, 8)}; first n={first} ({fmt(values[first - 1], 8)} -> {fmt(values[first], 8)})")
        try:
            from scipy import stats
            pf = float(p)
            lib_below = stats.binom.cdf(29, n_star, pf)
            lib_both = stats.binom.cdf(n_star - 30, n_star, pf) - stats.binom.cdf(29, n_star, pf)
            lib_first = next(m for m in range(60, n_max) if stats.binom.cdf(m - 30, m, pf) - stats.binom.cdf(29, m, pf) >= 0.95)
            check(f"Q2b library values agree, p={p_name}", abs(lib_below - float(below)) < 1e-10 and abs(lib_both - float(both)) < 1e-10 and lib_first == first,
                  f"library: {lib_below:.8f}, {lib_both:.8f}, first n {lib_first}")
        except ImportError as err:
            print("scipy not available:", err)


# ----------------------------------------------------------------------------------------------
# Q3  rounding
# ----------------------------------------------------------------------------------------------
def do_q3(row, check):
    print("\n==================== Q3 ====================")
    differing = []
    for p_text, n in [("0.35", 90), ("0.29", 50), ("0.50", 5)]:
        exact_product = Decimal(p_text) * n
        half_up_exact = int(exact_product.quantize(Decimal(1), rounding=ROUND_HALF_UP))
        p_float = float(p_text)
        product_float = p_float * n
        floor_float = math.floor(product_float + 0.5)
        builtin_round = round(product_float)
        print(f"p={p_text}, n={n}: exact product {exact_product}; half up {half_up_exact}; the double nearest to p is {Decimal(p_float)}; "
              f"float product repr {product_float!r} = {Decimal(product_float)}; plus 0.5 = {Decimal(product_float + 0.5)}; floor = {floor_float}; built-in round(float product) = {builtin_round}")
        # the same float result through exact rational arithmetic on the doubles (second route)
        exact_of_doubles = F(p_float) * n
        check(f"Q3 the double product is the correctly rounded product of the doubles, p={p_text}, n={n}", F(product_float) == F(float(exact_of_doubles)),
              f"exact product of the double p with n: {Decimal(exact_of_doubles.numerator) / Decimal(exact_of_doubles.denominator)}")
        p_double_text = str(Decimal(p_float))
        row("Q3", f"p*n rounded half up, exact decimal arithmetic, p={p_text}, n={n}", str(half_up_exact), f"exact product {exact_product}")
        row("Q3", f"floor(p*n+0.5) with IEEE-754 doubles, p={p_text}, n={n}", str(floor_float),
            f"the double product is {product_float!r}; the double nearest to p is {p_double_text[:24] + ('...' if len(p_double_text) > 24 else ' exactly')}; Python's round() of the double product gives {builtin_round}")
        if floor_float != half_up_exact:
            differing.append(f"({p_text}, {n})")
    row("Q3", "Python's built-in round(2.5)", str(round(2.5)), "round() rounds a half to the nearest even integer; half up would give 3")
    row("Q3", "pairs for which the float result differs from the exact one", "; ".join(differing) if differing else "none",
        "0.35 and 0.29 have no finite binary expansion; the nearest doubles lie below them, the double products are 31.499999999999996 and 14.499999999999998 (one step below the half), so floor(x+0.5) gives 31 and 14 where exact arithmetic gives 32 and 15; 0.50*5=2.5 is exact in binary and gives 3 both ways")
    print("round(2.5) =", round(2.5), "; round(3.5) =", round(3.5), "; round(0.5) =", round(0.5))
    check("Q3 round(2.5) is 2 and round(3.5) is 4 (half to even)", round(2.5) == 2 and round(3.5) == 4)


# ----------------------------------------------------------------------------------------------
# Q4  requests
# ----------------------------------------------------------------------------------------------
def do_q4(row, check):
    print("\n==================== Q4 ====================")
    per_day = 25
    for requests in (730, 1460, 2190, 750, 1500, 2250, 1480, 2210):
        days = -(-requests // per_day)
        check(f"Q4a {days} days are enough for {requests} requests and {days - 1} days are not", days * per_day >= requests > (days - 1) * per_day)
        row("Q4a", f"days needed for {requests} requests at 25 per day", str(days), f"ceiling of {requests}/25 = {float(F(requests, per_day))}")
        print(f"Q4a: {requests} requests -> {days} days")
    total = 30 * per_day
    for per_company in (1, 2, 3):
        row("Q4b", f"companies covered by 30 days at {per_company} request(s) per company", str(total // per_company), f"floor of {total}/{per_company}; {total % per_company} request(s) left over")
    readings = [
        ("reading A (the one taken): 20 requests of the 750 requests of the 30 days are held back", total - 20),
        ("reading B: the requests of 20 of the 30 days are held back (10 days are left)", 10 * per_day),
        ("reading C: 20 of the 25 requests of every day are held back (5 per day are left)", 30 * (per_day - 20)),
    ]
    for label, usable in readings:
        for per_company in (1, 2, 3):
            row("Q4b", f"companies covered by 30 days at {per_company} request(s) per company, 20 held back, {label.split(':')[0]}", str(usable // per_company),
                f"{label}; usable requests {usable}; floor of {usable}/{per_company}; {usable % per_company} request(s) left over")
            print(f"Q4b: {label}: {per_company} per company -> {usable // per_company} (left over {usable % per_company})")


# ----------------------------------------------------------------------------------------------
# Q5  allocation
# ----------------------------------------------------------------------------------------------
def do_q5(row, check):
    print("\n==================== Q5 ====================")
    s1, s2, n = F(1), F(4), 500

    def var_mean(n1, n2):
        return (s1 ** 2 / n1 + s2 ** 2 / n2) / 4

    # (a) proportional to S_h
    a1, a2 = n * s1 / (s1 + s2), n * s2 / (s1 + s2)
    se_a1, se_a2 = math.sqrt(s1 ** 2 / a1), math.sqrt(s2 ** 2 / a2)
    check("Q5a the squared standard errors are exactly 1/100 and 4/100", s1 ** 2 / a1 == F(1, 100) and s2 ** 2 / a2 == F(4, 100))
    row("Q5a", "n_1, allocation proportional to S_h", str(a1), "500*1/5")
    row("Q5a", "n_2, allocation proportional to S_h", str(a2), "500*4/5")
    row("Q5a", "standard error of the mean of stratum 1, allocation proportional to S_h", "0.1", f"1/sqrt(100), exact; as a float {se_a1!r}")
    row("Q5a", "standard error of the mean of stratum 2, allocation proportional to S_h", "0.2", f"4/sqrt(400), exact; as a float {se_a2!r}")
    # (b) proportional to S_h squared
    b1, b2 = n * s1 ** 2 / (s1 ** 2 + s2 ** 2), n * s2 ** 2 / (s1 ** 2 + s2 ** 2)
    se_b1, se_b2 = math.sqrt(s1 ** 2 / b1), math.sqrt(s2 ** 2 / b2)
    row("Q5b", "n_1, allocation proportional to S_h squared", fmt(b1, 2), f"500/17 = {fmt(b1, 6)}; not rounded to an integer")
    row("Q5b", "n_2, allocation proportional to S_h squared", fmt(b2, 2), f"8000/17 = {fmt(b2, 6)}; not rounded to an integer")
    row("Q5b", "standard error of the mean of stratum 1, allocation proportional to S_h squared", fmt_float(se_b1, 4),
        f"sqrt(17/500) = {se_b1:.8f}; with n_1 rounded to the integer 29: {1 / math.sqrt(29):.4f}")
    row("Q5b", "standard error of the mean of stratum 2, allocation proportional to S_h squared", fmt_float(se_b2, 4),
        f"sqrt(17/500) = {se_b2:.8f}; with n_2 rounded to the integer 471: {4 / math.sqrt(471):.4f}")
    # (c)
    va, vb = var_mean(a1, a2), var_mean(b1, b2)
    vb_int = var_mean(F(29), F(471))
    row("Q5c", "allocation that minimises the variance of the equally weighted mean of the two stratum means", "proportional to S_h (n_1=100, n_2=400)",
        "Neyman allocation; minimum of (1/4)(S1^2/n_1+S2^2/n_2) subject to n_1+n_2=500")
    row("Q5c", "allocation that makes the two standard errors equal", "proportional to S_h squared (n_1=500/17, n_2=8000/17)", "S_h^2/n_h is then the same in both strata: 17/500")
    row("Q5c", "variance of the equally weighted mean, allocation proportional to S_h", fmt(va, 6), f"(1/4)(1/100+16/400) = {va}")
    row("Q5c", "variance of the equally weighted mean, allocation proportional to S_h squared", fmt(vb, 6),
        f"(1/4)(17/500+17/500) = {vb}; with integer sizes 29 and 471: {fmt(vb_int, 6)}")
    print(f"Q5: (a) n = {a1}, {a2}; SE = {se_a1}, {se_a2}; (b) n = {fmt(b1, 6)}, {fmt(b2, 6)}; SE = {se_b1}, {se_b2}; (c) var a = {va} = {float(va)}, var b = {vb} = {float(vb)}; integer b: {float(vb_int):.8f}")
    # check by brute force over every integer split
    best_n1 = min(range(1, n), key=lambda k: var_mean(F(k), F(n - k)))
    check("Q5c brute force over all integer splits n_1=1..499: the variance is smallest at n_1=100", best_n1 == 100 and var_mean(F(100), F(400)) == va, f"best n_1 = {best_n1}, variance {var_mean(F(best_n1), F(n - best_n1))}")
    closest = min(range(1, n), key=lambda k: abs(s1 ** 2 / k - s2 ** 2 / (n - k)))
    check("Q5c brute force: the integer split with the closest standard errors is n_1=29 (500/17 = 29.41)", closest == 29, f"closest n_1 = {closest}")
    check("Q5b the two standard errors are equal exactly (S_h^2/n_h equal)", s1 ** 2 / b1 == s2 ** 2 / b2 == F(17, 500))
    # (d)
    row("Q5d", "allocation that minimises the variance of the estimated population mean for a fixed total cost",
        "n_h = C * (N_h*S_h/sqrt(c_h)) / sum_k(N_k*S_k*sqrt(c_k)), i.e. n_h proportional to N_h*S_h/sqrt(c_h)",
        "C = the budget for observations (total cost minus any fixed cost), sum_h c_h*n_h = C; resulting variance without finite-population correction: (sum_h W_h*S_h*sqrt(c_h))^2/C with W_h=N_h/N; with the correction subtract sum_h W_h*S_h^2/N; if the formula gives n_h>N_h, set n_h=N_h and allocate the rest again")
    # numeric check of (d): random feasible perturbations never beat the formula, and a constrained optimiser lands on it
    big_n = [1000.0, 3000.0, 500.0]
    s = [2.0, 1.0, 5.0]
    c = [1.0, 4.0, 9.0]
    budget = 3000.0
    w = [x / sum(big_n) for x in big_n]
    denom = sum(big_n[h] * s[h] * math.sqrt(c[h]) for h in range(3))
    n_opt = [budget * big_n[h] * s[h] / math.sqrt(c[h]) / denom for h in range(3)]

    def var_strat(nh):
        return sum(w[h] ** 2 * s[h] ** 2 / nh[h] for h in range(3))
    v_opt = var_strat(n_opt)
    v_formula = sum(w[h] * s[h] * math.sqrt(c[h]) for h in range(3)) ** 2 / budget
    rnd = random.Random(SEED + 5)
    beaten = 0
    for _ in range(20000):
        trial = [max(1e-6, n_opt[h] * math.exp(rnd.gauss(0, 0.3))) for h in range(3)]
        scale = budget / sum(c[h] * trial[h] for h in range(3))
        trial = [t * scale for t in trial]
        if var_strat(trial) < v_opt - 1e-15:
            beaten += 1
    check(f"Q5d numeric: cost of the formula allocation equals the budget; its variance equals (sum W_h S_h sqrt(c_h))^2/C; none of 20000 random allocations of the same cost (seed {SEED + 5}) has a smaller variance",
          abs(sum(c[h] * n_opt[h] for h in range(3)) - budget) < 1e-9 and abs(v_opt - v_formula) < 1e-15 and beaten == 0,
          f"n_h = {[round(x, 4) for x in n_opt]}, variance {v_opt:.10f}, formula {v_formula:.10f}, random allocations that beat it: {beaten}")
    try:
        from scipy import optimize
        res = optimize.minimize(var_strat, x0=[300.0, 300.0, 100.0], method="SLSQP", bounds=[(1.0, None)] * 3,
                                constraints=[{"type": "eq", "fun": lambda nh: sum(c[h] * nh[h] for h in range(3)) - budget}], options={"ftol": 1e-15, "maxiter": 1000})
        check("Q5d numeric: a constrained optimiser (SLSQP) lands on the formula allocation", all(abs(res.x[h] - n_opt[h]) < 0.05 for h in range(3)), f"optimiser: {[round(float(x), 3) for x in res.x]}")
    except ImportError as err:
        print("scipy not available:", err)


# ----------------------------------------------------------------------------------------------
# Q6  change of variables
# ----------------------------------------------------------------------------------------------
def do_q6(row, check):
    print("\n==================== Q6 ====================")
    # exact determinant with fractions
    j = [[F(1, 2), F(1, 2)], [F(1), F(-1)]]          # rows: m, w; columns: y_H, y_L
    det = j[0][0] * j[1][1] - j[0][1] * j[1][0]
    j_inv = [[F(1), F(1, 2)], [F(1), F(-1, 2)]]      # rows: y_H, y_L; columns: m, w
    det_inv = j_inv[0][0] * j_inv[1][1] - j_inv[0][1] * j_inv[1][0]
    prod = [[sum(j[r][t] * j_inv[t][cc] for t in range(2)) for cc in range(2)] for r in range(2)]
    check("Q6a the determinant of d(m,w)/d(y_H,y_L) is -1, of the inverse map -1, and the two matrices are inverse to each other", det == -1 and det_inv == -1 and prod == [[1, 0], [0, 1]])
    row("Q6a", "Jacobian determinant of (y_H, y_L) -> (m, w)", "-1", "matrix [[1/2, 1/2], [1, -1]]; absolute value 1; the inverse map y_H=m+w/2, y_L=m-w/2 has determinant -1 too")
    row("Q6a", "relation between the joint densities at corresponding points", "f_(m,w)(m, w) = f_(yH,yL)(m + w/2, m - w/2) * |det| with |det| = 1, so the two densities are equal",
        "for w >= 0; the region y_H >= y_L corresponds to w >= 0")
    row("Q6b", "Is the log10 joint density score the same in both coordinate systems?", "yes, exactly",
        "log10|det| = log10(1) = 0; holds for every forecaster and every observation, provided the density scored in the second system is the transformed density of the same forecast")
    row("Q6c", "Is the sum of the two marginal log10 densities equal to the joint log10 density in general?", "no",
        "log10 f(m,w) = log10 f_m(m) + log10 f_w(w) + log10[f(m,w)/(f_m(m)*f_w(w))]; equal at the observed point exactly when f(m,w) = f_m(m)*f_w(w) there; equal at every point exactly when m and w are independent under the forecaster's distribution; for a bivariate normal exactly when the correlation rho = 0 (for rho not 0 equality holds only on the curve rho^2*z_m^2 - 2*rho*z_m*z_w + rho^2*z_w^2 = -(1-rho^2)*ln(1-rho^2), z = standardised values)")
    row("Q6d", "share of a bivariate normal's probability on w < 0", "Phi(-mu_w/sigma_w)",
        "mu_w, sigma_w = mean and standard deviation of the marginal of w, Phi = standard normal distribution function; strictly positive for every bivariate normal, any value in (0,1); below 1/2 exactly when mu_w > 0, equal to 1/2 at mu_w = 0")
    row("Q6d", "score of the density renormalised to w >= 0 minus score of the plain bivariate normal", "-log10(1 - Phi(-mu_w/sigma_w)) = -log10(Phi(mu_w/sigma_w)) > 0",
        "the plain normal scores lower by this amount at every observation with w >= 0; examples: share 0.01 -> 0.0044, share 0.05 -> 0.0223, share 0.10 -> 0.0458, share 0.50 -> 0.3010")
    row("Q6e", "change of every forecaster's joint score under m'=c*m, w'=c*w", "-2*log10(c)",
        "f'(m', w') = f(m'/c, w'/c)/c^2; the same constant for every forecaster, so differences between forecasters do not change; a score of one marginal alone changes by -log10(c), the sum of the two marginal scores by -2*log10(c)")
    try:
        import numpy as np
        from scipy import integrate, stats
    except ImportError as err:
        print("numpy or scipy not available, numeric checks of Q6 not run:", err)
        return
    a_mat = np.array([[0.5, 0.5], [1.0, -1.0]])
    b_mat = np.linalg.inv(a_mat)
    mu_mw = np.array([10.0, 1.0])
    sd_m, sd_w, rho = 2.0, 0.8, 0.6
    cov_mw = np.array([[sd_m ** 2, rho * sd_m * sd_w], [rho * sd_m * sd_w, sd_w ** 2]])
    dist_mw = stats.multivariate_normal(mu_mw, cov_mw)
    dist_y = stats.multivariate_normal(b_mat @ mu_mw, b_mat @ cov_mw @ b_mat.T)
    pts = [np.array([11.0, 1.5]), np.array([8.3, 0.2]), np.array([12.5, 2.9])]
    ok = all(abs(dist_mw.pdf(pt) - dist_y.pdf(b_mat @ pt)) < 1e-14 for pt in pts)
    check("Q6a/b numeric: a normal density for (m,w) and the transformed normal for (y_H,y_L) are equal at corresponding points; numpy determinant -1",
          ok and abs(np.linalg.det(a_mat) + 1) < 1e-12, f"e.g. {dist_mw.pdf(pts[0]):.12f} and {dist_y.pdf(b_mat @ pts[0]):.12f}")
    # (a) once more without any normal formula: probability of a small box in (y_H, y_L) against the probability of its image in (m, w), by simulation of a non-normal forecast
    rng = np.random.default_rng(SEED + 4)
    sim_draws = 4_000_000
    y_low = rng.gamma(shape=3.0, scale=1.0, size=sim_draws)
    y_high = y_low + rng.gamma(shape=2.0, scale=0.5, size=sim_draws)
    m_sim, w_sim = (y_high + y_low) / 2, y_high - y_low
    half = 0.25
    centre_m, centre_w = 3.0, 1.0
    in_box_mw = (np.abs(m_sim - centre_m) < half) & (np.abs(w_sim - centre_w) < half)
    centre_yh, centre_yl = centre_m + centre_w / 2, centre_m - centre_w / 2
    in_box_y = (np.abs(y_high - centre_yh) < half) & (np.abs(y_low - centre_yl) < half)
    dens_mw = in_box_mw.mean() / (2 * half) ** 2
    dens_y = in_box_y.mean() / (2 * half) ** 2
    true_dens = stats.gamma.pdf(centre_yl, a=3.0) * stats.gamma.pdf(centre_w, a=2.0, scale=0.5)     # density of (y_L, w); both maps to (y_H, y_L) and (m, w) have |det| = 1
    print(f"Q6a simulated (seed {SEED + 4}, {sim_draws} draws of a non-normal forecast): box-average density around the point in (m,w): {dens_mw:.5f}; around the corresponding point in (y_H,y_L): {dens_y:.5f}; density at the point: {true_dens:.5f}")
    check("Q6a simulated: the box-average densities in the two coordinate systems are within 3 percent of each other and of the density at the point (boxes of side 0.5, so only approximate)",
          abs(dens_mw / dens_y - 1) < 0.03 and abs(dens_mw / true_dens - 1) < 0.03 and abs(dens_y / true_dens - 1) < 0.03)
    # (c)
    pt = pts[0]
    joint = math.log10(dist_mw.pdf(pt))
    marg = math.log10(stats.norm.pdf(pt[0], mu_mw[0], sd_m)) + math.log10(stats.norm.pdf(pt[1], mu_mw[1], sd_w))
    zm, zw = (pt[0] - mu_mw[0]) / sd_m, (pt[1] - mu_mw[1]) / sd_w
    predicted_gap = (-0.5 * math.log(1 - rho ** 2) - (rho ** 2 * zm ** 2 - 2 * rho * zm * zw + rho ** 2 * zw ** 2) / (2 * (1 - rho ** 2))) / math.log(10)
    dist0 = stats.multivariate_normal(mu_mw, np.array([[sd_m ** 2, 0.0], [0.0, sd_w ** 2]]))
    joint0 = math.log10(dist0.pdf(pt))
    check("Q6c numeric: with rho=0.6 joint and sum of marginals differ by the stated term; with rho=0 they are equal",
          abs((joint - marg) - predicted_gap) < 1e-12 and abs(joint - marg) > 1e-3 and abs(joint0 - marg) < 1e-12,
          f"rho=0.6: joint {joint:.6f}, sum of marginals {marg:.6f}, gap {joint - marg:.6f}; rho=0: joint {joint0:.6f}")
    # (d)
    share_formula = stats.norm.cdf(-mu_mw[1] / sd_w)
    share_integral = integrate.dblquad(lambda m, w: dist_mw.pdf([m, w]), -12.0, 0.0, lambda w: -30.0, lambda w: 50.0, epsabs=1e-12, epsrel=1e-10)[0]
    mass_right = integrate.dblquad(lambda m, w: dist_mw.pdf([m, w]) / (1 - share_formula), 0.0, 14.0, lambda w: -30.0, lambda w: 50.0, epsabs=1e-12, epsrel=1e-10)[0]
    rng = np.random.default_rng(SEED + 6)
    sim_draws = 2_000_000
    sample_w = rng.multivariate_normal(mu_mw, cov_mw, size=sim_draws)[:, 1]
    share_sim = float(np.mean(sample_w < 0))
    se = math.sqrt(share_formula * (1 - share_formula) / sim_draws)
    check("Q6d numeric: share on w<0 by integration of the joint density equals Phi(-mu_w/sigma_w); the renormalised density integrates to 1 over w>=0",
          abs(share_integral - share_formula) < 1e-8 and abs(mass_right - 1) < 1e-8, f"formula {share_formula:.8f}, integral {share_integral:.8f}, mass of the renormalised density {mass_right:.8f}")
    check(f"Q6d simulated (seed {SEED + 6}, {sim_draws} draws): share on w<0 within 4 standard errors", abs(share_sim - share_formula) <= 4 * se, f"simulated {share_sim:.6f}, formula {share_formula:.6f}, tolerance {4 * se:.6f}")
    gap = math.log10(dist_mw.pdf(pt) / (1 - share_formula)) - math.log10(dist_mw.pdf(pt))
    check("Q6d numeric: score gain of the renormalised density equals -log10(1-share)", abs(gap + math.log10(1 - share_formula)) < 1e-12, f"gain {gap:.6f} at share {share_formula:.6f}")
    print("Q6d examples of -log10(1-share):", {sh: round(-math.log10(1 - sh), 4) for sh in (0.01, 0.05, 0.10, 0.50)})
    # (e)
    for cc in (100.0, 0.001, 7.5):
        dist_scaled = stats.multivariate_normal(cc * mu_mw, cc ** 2 * cov_mw)
        change = math.log10(dist_scaled.pdf(cc * pt)) - math.log10(dist_mw.pdf(pt))
        change_m = math.log10(stats.norm.pdf(cc * pt[0], cc * mu_mw[0], cc * sd_m)) - math.log10(stats.norm.pdf(pt[0], mu_mw[0], sd_m))
        check(f"Q6e numeric: with c={cc} the joint score changes by -2*log10(c) and a marginal score by -log10(c)", abs(change + 2 * math.log10(cc)) < 1e-9 and abs(change_m + math.log10(cc)) < 1e-9,
              f"joint change {change:.6f}, marginal change {change_m:.6f}")


# ----------------------------------------------------------------------------------------------
# Q7  weighted mean
# ----------------------------------------------------------------------------------------------
def do_q7(skip_simulations, row, check):
    print("\n==================== Q7 ====================")
    row("Q7a", "linearisation estimator of the variance of D, without the factor n/(n-1)", "v(D) = sum_i w_i^2 * (d_i - D)^2 / (sum_i w_i)^2",
        "D - D_true is approximated by sum_i w_i*(d_i - D_true)/sum_i w_i; the linearised values z_i = w_i*(d_i - D)/sum_k w_k sum to 0")
    row("Q7a", "linearisation estimator of the variance of D, with the factor n/(n-1)", "v(D) = (n/(n-1)) * sum_i w_i^2 * (d_i - D)^2 / (sum_i w_i)^2",
        "equals n/(n-1) * sum_i (z_i - mean(z))^2 because mean(z) = 0; with equal weights it is s^2/n")
    weights = [100] * 30 + [600] * 100
    kish = F(sum(weights) ** 2, sum(w * w for w in weights))
    row("Q7b", "Kish's effective number of units, formula", "n_eff = (sum_i w_i)^2 / sum_i w_i^2", "")
    row("Q7b", "Kish's effective number for 30 units of weight 100 and 100 units of weight 600", fmt(kish, 1), f"63000^2/36300000 = {kish} = {fmt(kish, 6)}; the number of units is 130")
    print(f"Q7b: Kish = {kish} = {fmt(kish, 8)}; sum w = {sum(weights)}; sum w^2 = {sum(w * w for w in weights)}")
    check("Q7b second route: 1/sum of squared normalised weights", abs(1 / sum((w / sum(weights)) ** 2 for w in weights) - float(kish)) < 1e-9)
    check("Q7b third route: n/(1+cv^2) with cv the coefficient of variation of the weights (population form)",
          abs(len(weights) / (1 + (sum(w * w for w in weights) / len(weights) - (sum(weights) / len(weights)) ** 2) / (sum(weights) / len(weights)) ** 2) - float(kish)) < 1e-9)
    if skip_simulations:
        print("simulation of Q7 skipped by option")
        return
    import numpy as np
    seed = SEED + 7
    rng = np.random.default_rng(seed)
    n, reps = 150, 40_000
    logw = rng.normal(0.0, 0.7, size=(reps, n))
    w = np.exp(logw)
    d = 0.5 + 0.3 * logw + rng.normal(0.0, 1.0, size=(reps, n))
    big_d = (w * d).sum(axis=1) / w.sum(axis=1)
    v0 = (w ** 2 * (d - big_d[:, None]) ** 2).sum(axis=1) / w.sum(axis=1) ** 2
    v1 = v0 * n / (n - 1)
    mc_var = float(big_d.var(ddof=1))
    print(f"Q7a simulated (seed {seed}, {reps} samples of n={n} independent units): variance of D over the samples {mc_var:.6f}; mean of v(D) without factor {v0.mean():.6f}; with factor n/(n-1) {v1.mean():.6f}")
    check("Q7a simulated: the mean of v(D) (with factor) is within 3 percent of the variance of D over the samples", abs(v1.mean() / mc_var - 1) < 0.03, f"ratio {v1.mean() / mc_var:.4f}; without factor {v0.mean() / mc_var:.4f}")
    # equal weights: with the factor the estimator is s^2/n exactly
    dd = rng.normal(size=50)
    ww = np.ones(50)
    dbar = dd.mean()
    v_eq = 50 / 49 * (ww ** 2 * (dd - dbar) ** 2).sum() / ww.sum() ** 2
    check("Q7a with equal weights the estimator with the factor equals s^2/n", abs(v_eq - dd.var(ddof=1) / 50) < 1e-15)


# ----------------------------------------------------------------------------------------------
# Q8  two-phase sampling inside strata
# ----------------------------------------------------------------------------------------------
def q8_enumerate_stratum(values, t, n, j):
    """All equally likely outcomes of one stratum: t companies are set aside (simple random sampling without
    replacement), the rest is put into a random order, the sample is the first n of the order, the companies
    observed so far are the first j. Returns exact inclusion probabilities and exact expectations."""
    big_n = len(values)
    idx = list(range(big_n))
    count = 0
    in_sample = [0] * big_n
    in_observed = [0] * big_n
    sum_of_sample_sums = 0
    sum_of_observed_sums = 0
    for aside in itertools.combinations(idx, t):
        aside_set = set(aside)
        rest = [i for i in idx if i not in aside_set]
        for order in itertools.permutations(rest):
            count += 1
            for i in order[:n]:
                in_sample[i] += 1
            for i in order[:j]:
                in_observed[i] += 1
            sum_of_sample_sums += sum(values[i] for i in order[:n])
            sum_of_observed_sums += sum(values[i] for i in order[:j])
    return {
        "outcomes": count,
        "p_in_sample": [F(c, count) for c in in_sample],
        "p_in_observed": [F(c, count) for c in in_observed],
        "expected_sample_mean": F(sum_of_sample_sums, count * n),
        "expected_observed_mean": F(sum_of_observed_sums, count * j) if j > 0 else None,
    }


def half_up_fifth(nh):
    """Half-up rounding of 0.20 * nh, with exact decimals."""
    return int((Decimal(nh) * Decimal("0.20")).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def do_q8(skip_simulations, row, check):
    print("\n==================== Q8 ====================")
    strata_values = [
        [1, 2, 3, 4, 5, 6, 7],
        [10, 12, 11, 15, 20, 9, 14, 13],
        [30, 28, 35, 40, 22, 31, 29, 33, 37],
    ]
    big_n = [len(v) for v in strata_values]
    t = [half_up_fifth(nh) for nh in big_n]
    r = [big_n[h] - t[h] for h in range(3)]
    n = [4, 3, 5]
    j = [2, 1, 3]
    stratum_mean = [F(sum(v), len(v)) for v in strata_values]
    frame_mean = F(sum(sum(v) for v in strata_values), sum(big_n))
    print(f"Q8 small frame: N_h = {big_n}, T_h = {t}, R_h = {r}, n_h = {n}, j_h = {j}; stratum means {[str(x) for x in stratum_mean]}; frame mean {frame_mean} = {float(frame_mean):.6f}")
    for h in range(3):
        res = q8_enumerate_stratum(strata_values[h], t[h], n[h], j[h])
        check(f"Q8a enumeration of all {res['outcomes']} outcomes, stratum {h + 1}: P(in the observed sample) = n_h/N_h for every company", all(p == F(n[h], big_n[h]) for p in res["p_in_sample"]),
              f"n_h/N_h = {F(n[h], big_n[h])}; n_h/R_h = {F(n[h], r[h])}")
        check(f"Q8c enumeration, stratum {h + 1}: P(among the first j_h) = j_h/N_h for every company", all(p == F(j[h], big_n[h]) for p in res["p_in_observed"]), f"j_h/N_h = {F(j[h], big_n[h])}")
        check(f"Q8 enumeration, stratum {h + 1}: the expected mean of the n_h sampled and of the first j_h observed both equal the mean of all N_h companies",
              res["expected_sample_mean"] == stratum_mean[h] and res["expected_observed_mean"] == stratum_mean[h])

    def expected_weighted_mean(weight_per_stratum, units_per_stratum):
        """Expectation of sum(w*d)/sum(w) when every observed company of stratum h has weight weight_per_stratum[h]; it is linear in the stratum sample means because sum(w) is fixed."""
        tot = sum(weight_per_stratum[h] * units_per_stratum[h] for h in range(3))
        return sum(weight_per_stratum[h] * units_per_stratum[h] * stratum_mean[h] for h in range(3)) / tot

    e_full_n = expected_weighted_mean([F(big_n[h], n[h]) for h in range(3)], n)
    e_full_r = expected_weighted_mean([F(r[h], n[h]) for h in range(3)], n)
    e_part_nj = expected_weighted_mean([F(big_n[h], j[h]) for h in range(3)], j)
    e_part_rj = expected_weighted_mean([F(r[h], j[h]) for h in range(3)], j)
    e_part_rn = expected_weighted_mean([F(r[h], n[h]) for h in range(3)], j)
    e_part_nn = expected_weighted_mean([F(big_n[h], n[h]) for h in range(3)], j)
    print(f"Q8 exact expectations in the small frame (frame mean {float(frame_mean):.6f}): complete sample, weights N_h/n_h: {float(e_full_n):.6f}; weights R_h/n_h: {float(e_full_r):.6f}; "
          f"first j_h only, weights N_h/j_h: {float(e_part_nj):.6f}; R_h/j_h: {float(e_part_rj):.6f}; R_h/n_h: {float(e_part_rn):.6f}; N_h/n_h: {float(e_part_nn):.6f}")
    check("Q8b small frame: with weights N_h/n_h the expectation is the frame mean; with R_h/n_h it is not (T_h/N_h differs between the strata)", e_full_n == frame_mean and e_full_r != frame_mean,
          f"T_h/N_h = {[str(F(t[h], big_n[h])) for h in range(3)]}")
    check("Q8c small frame: with weights N_h/j_h the expectation is the frame mean; with R_h/j_h, R_h/n_h and N_h/n_h it is not", e_part_nj == frame_mean and e_part_rj != frame_mean and e_part_rn != frame_mean and e_part_nn != frame_mean)
    # a frame in which every N_h is a multiple of 5: R_h/n_h and N_h/n_h must then give the same estimate for any data
    rnd = random.Random(SEED + 9)
    sizes5 = [5, 10, 20]
    t5 = [half_up_fifth(nh) for nh in sizes5]
    same = True
    for _ in range(200):
        nh5 = [rnd.randint(1, sizes5[h] - t5[h]) for h in range(3)]
        data = [[rnd.uniform(-10, 10) for _ in range(nh5[h])] for h in range(3)]
        est = []
        for wts in ([sizes5[h] / nh5[h] for h in range(3)], [(sizes5[h] - t5[h]) / nh5[h] for h in range(3)]):
            num = sum(wts[h] * x for h in range(3) for x in data[h])
            den = sum(wts[h] * len(data[h]) for h in range(3))
            est.append(num / den)
        same = same and abs(est[0] - est[1]) < 1e-12
    check(f"Q8b with N_h = 5, 10, 20 (all multiples of 5, T_h/N_h = 0.2 in every stratum): weights R_h/n_h and N_h/n_h give the same weighted mean for 200 random data sets (seed {SEED + 9})", same)
    # a stratum with j_h = 0
    j0 = [2, 0, 3]
    covered = [h for h in range(3) if j0[h] > 0]
    e_j0 = sum(big_n[h] * stratum_mean[h] for h in covered) / sum(big_n[h] for h in covered)
    mean_covered = F(sum(sum(strata_values[h]) for h in covered), sum(big_n[h] for h in covered))
    check("Q8c small frame with j_2=0: the weighted mean with N_h/j_h has the mean of the covered strata as expectation, not the frame mean", e_j0 == mean_covered and e_j0 != frame_mean,
          f"expectation {float(e_j0):.6f}, frame mean {float(frame_mean):.6f}")
    # T_h / N_h for the half-up rounding of 0.20 * N_h
    exact_02 = [nh for nh in range(1, 201) if F(half_up_fifth(nh), nh) == F(1, 5)]
    check("Q8b for N_h=1..200: round-half-up(0.20*N_h)/N_h equals 0.20 exactly if and only if N_h is a multiple of 5", exact_02 == [nh for nh in range(1, 201) if nh % 5 == 0])
    float_same = all(math.floor(0.20 * nh + 0.5) == half_up_fifth(nh) for nh in range(1, 100001))
    check("Q8b for N_h=1..100000: floor(0.20*N_h+0.5) in doubles equals the exact half-up rounding (0.20*N_h is never a half)", float_same)
    worst_dev = max(abs(F(half_up_fifth(nh), nh) - F(1, 5)) * nh for nh in range(1, 201))
    print("Q8b: T_h/N_h for N_h = 1..12:", [(nh, str(F(half_up_fifth(nh), nh))) for nh in range(1, 13)], "; largest |T_h - 0.2 N_h| for N_h <= 200:", worst_dev)
    check("Q8b for N_h=1..200: |T_h/N_h - 0.20| <= 0.4/N_h", worst_dev == F(2, 5))

    row("Q8a", "P(a given company of stratum h is in the observed sample)", "n_h/N_h", "(R_h/N_h)*(n_h/R_h); given that the company was not set aside it is n_h/R_h, given that it was set aside 0; the observed sample is a simple random sample of n_h from all N_h")
    row("Q8b", "Are the weights R_h/n_h and N_h/n_h equivalent for the weighted mean?", "not in general",
        "the weighted mean does not change when all weights are multiplied by one constant; R_h/n_h = (N_h/n_h)*(1 - T_h/N_h); N_h/n_h is the inverse of the inclusion probability and gives sum_h N_h*mean_h/sum_h N_h, R_h/n_h gives sum_h R_h*mean_h/sum_h R_h; the variance estimator of Q7(a) is unchanged by a common factor too, so the same condition holds for it")
    row("Q8b", "condition under which the two sets of weights give the same estimate", "T_h/N_h (equivalently R_h/N_h) is the same number in every stratum that has observed companies",
        "then and only then the estimates agree for every data set; for one given data set they agree exactly when sum_h (R_h/sum_k R_k - N_h/sum_k N_k)*mean_h = 0, for example when all stratum sample means are equal")
    row("Q8b", "Can the condition hold exactly when T_h is the half-up rounding of 0.20*N_h?", "only for special stratum sizes; not for arbitrary N_h",
        "T_h/N_h = 0.20 exactly if and only if N_h is a multiple of 5; so the condition holds if every N_h is a multiple of 5, or if all strata happen to share another ratio (all N_h equal; N_h = 4 and 8 both give 1/4); otherwise it fails, with |T_h/N_h - 0.20| <= 0.4/N_h")
    row("Q8c", "weights that make the weighted mean of the observed companies an estimator for the frame mean", "N_h/j_h for the companies of stratum h (j_h >= 1)",
        "the first j_h of a random order are a simple random sample of j_h from R_h, and so from N_h, with inclusion probability j_h/N_h; needs j_h fixed without regard to the observed values; R_h/j_h is equivalent only if R_h/N_h is the same in every stratum with j_h >= 1")
    row("Q8c", "what happens with strata where j_h = 0", "they drop out of numerator and denominator; the weighted mean then estimates the mean of the strata with j_h >= 1 only",
        "its expectation is sum over strata with j_h>=1 of N_h*mean_h divided by the sum of their N_h; no weight on observed companies can stand in for a stratum without observations; unbiased for the frame mean only if the uncovered strata have the same N_h-weighted mean as the covered ones; options (the student's choice): state the covered part of the frame, wait until every j_h >= 1, merge an empty stratum with a similar one, or model the empty strata")
    row("Q8c", "Is a weight computed as R_h/n_h still right for the observed companies?", "no",
        "it is the weight for the complete sample of n_h; with j_h observed, stratum h gets total weight R_h*j_h/n_h instead of N_h, so strata with a larger completed share j_h/n_h count too much; it gives the same estimate only if (R_h/N_h)*(j_h/n_h) is the same in every stratum with j_h >= 1")

    if skip_simulations:
        print("simulation of Q8 skipped by option")
        return
    seed = SEED + 8
    rnd = random.Random(seed)
    reps = 200_000
    sums = {"complete N/n": 0.0, "complete R/n": 0.0, "partial N/j": 0.0, "partial R/j": 0.0, "partial R/n": 0.0}
    sq = {key: 0.0 for key in sums}
    for _ in range(reps):
        num = {key: 0.0 for key in sums}
        den = {key: 0.0 for key in sums}
        for h in range(3):
            order = list(range(big_n[h]))
            rnd.shuffle(order)                 # the first T_h of this shuffle are set aside
            rest = order[t[h]:]
            rnd.shuffle(rest)                  # random order of the remaining R_h
            sample = rest[:n[h]]
            observed = rest[:j[h]]
            for key, units, wgt in (("complete N/n", sample, big_n[h] / n[h]), ("complete R/n", sample, r[h] / n[h]),
                                    ("partial N/j", observed, big_n[h] / j[h]), ("partial R/j", observed, r[h] / j[h]), ("partial R/n", observed, r[h] / n[h])):
                for i in units:
                    num[key] += wgt * strata_values[h][i]
                    den[key] += wgt
        for key in sums:
            est = num[key] / den[key]
            sums[key] += est
            sq[key] += est * est
    targets = {"complete N/n": e_full_n, "complete R/n": e_full_r, "partial N/j": e_part_nj, "partial R/j": e_part_rj, "partial R/n": e_part_rn}
    for key in sums:
        mean = sums[key] / reps
        se = math.sqrt(max(sq[key] / reps - mean * mean, 0.0) / reps)
        check(f"Q8 simulated (seed {seed}, {reps} replications of the whole design, weights applied unit by unit): mean of the weighted mean, {key}, within 4 standard errors of the exact expectation",
              abs(mean - float(targets[key])) <= 4 * se, f"simulated {mean:.5f}, exact expectation {float(targets[key]):.5f}, frame mean {float(frame_mean):.5f}, tolerance {4 * se:.5f}")


# ----------------------------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="Blind derivations set 2: exact values and independent checks.")
    parser.add_argument("--out", required=True, help="path of the tab-separated file to write")
    parser.add_argument("--skip-simulations", action="store_true", help="run the exact parts only")
    args = parser.parse_args()

    # self-test of the rounding helpers
    assert fmt(F(1, 2201), 5) == "0.00045" and fmt(F(5, 1000), 2) == "0.01" and fmt(F(-1, 8), 2) == "-0.13" and fmt(F(0), 7) == "0.0000000" and fmt(F(12345, 100), 1) == "123.5"
    assert fmt_float(0.18439088914585774, 4) == "0.1844" and fmt_float(0.1, 4) == "0.1000"
    assert [half_up_fifth(nh) for nh in (1, 2, 3, 4, 5, 7, 8, 13)] == [0, 0, 1, 1, 1, 1, 2, 3]

    rows, checks, row, check = make_recorders()
    do_q1(args.skip_simulations, row, check)
    do_q2(row, check)
    do_q3(row, check)
    do_q4(row, check)
    do_q5(row, check)
    do_q6(row, check)
    do_q7(args.skip_simulations, row, check)
    do_q8(args.skip_simulations, row, check)

    rows_in_order = sorted(rows, key=lambda fields: fields[0])     # stable: Q1a, Q1b, ..., Q8c; the order inside a problem is kept
    with open(args.out, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("problem\tquantity\tvalue\tnote\n")
        for fields in rows_in_order:
            handle.write("\t".join(fields) + "\n")
    failed = [name for name, passed in checks if not passed]
    print(f"\nrows written: {len(rows_in_order)} (plus the header) to {args.out}")
    print(f"simulations: {'skipped by option' if args.skip_simulations else 'run'}")
    print(f"checks run: {len(checks)}; passed: {len(checks) - len(failed)}; failed: {len(failed)}")
    for name in failed:
        print("FAILED:", name)


if __name__ == "__main__":
    main()
