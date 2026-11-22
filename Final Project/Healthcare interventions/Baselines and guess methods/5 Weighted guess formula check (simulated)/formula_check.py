"""The formulas of the weighted guess, checked with SIMULATED numbers (2026-11-21). Random numbers, not data.

Ordered by the student (decision record, entry 152). The AI had made this check in a scratch file for entry 151; this
is the same check as a script with a saved output, with one part added (part 2). It reads no data copy and no result
of the project. Not part of the analysis pipeline; it imports health_data.analysis_rng for seeded random numbers and
score_rule for one comparison, and changes nothing.

The world that is simulated, for one made-up outcome and one setting (s, m, tau):
    a true difference is drawn from a normal curve around the start value m with spread tau;
    a training difference d is drawn around the true difference with spread s (its standard error);
    a test difference D is drawn around the same true difference with spread 2 s.
This is repeated DRAWS times. If the formulas of guess_formulas.py are right, then among these pairs (d, D):
    part 1   the line that best predicts D from d has the slope w = tau^2 / (tau^2 + s^2) and the intercept (1 - w) m,
             and D is spread around that line by s sqrt(4 + w);
    part 2   among weighted guesses that use the right start value m and one of the weights 0, 0.25, 0.5, 0.75, 1 or
             the weight w of the setting, the guess with the setting's own weight has the highest average score, and
             each average score equals the formula
                 -log10(g sqrt(2 pi)) - ((1 - v)^2 tau^2 + 4 s^2 + v^2 s^2) / (2 g^2 ln 10),   g = s sqrt(4 + v),
             for a guess with weight v.
What this does not show: that the true differences of the twelve outcomes of the project behave like draws from one
normal curve around a start value. That is an assumption of the weighted guess, and no simulation can check it.

Seeded: a rerun gives the same numbers. Memory: CHUNK draws at a time; only sums are kept.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import pipeline_access as pa   # noqa: F401  (puts the pipeline's folders on the import path; writes nothing)
import numpy as np

import guess_formulas as gf
import health_data as hd
import score_rule as sr

SETTINGS = ((1.0, 0.0, 0.5), (1.0, 0.0, 1.0), (1.0, 0.0, 2.0), (1.0, -3.0, 1.0), (2.5, 4.0, 5.0))   # (s, m, tau), made up
WEIGHTS = (0.0, 0.25, 0.5, 0.75, 1.0)
CHUNKS, CHUNK = 20, 100_000
DRAWS = CHUNKS * CHUNK
PURPOSE = "baselines 2026-11-21, weighted guess formula check"
RESULTS = []


def report(ok: bool, test: str, claim: str, numbers: str) -> None:
    RESULTS.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'} | {test} | {claim} | {numbers}", flush=True)


def score_formula(v: float, s: float, tau: float) -> float:
    """The average score of the weighted guess with weight v and the right start value, in the simulated world. Pure."""
    g2 = s * s * (sr.TEST_FACTOR ** 2 + v)
    return -math.log10(math.sqrt(g2) * math.sqrt(2.0 * math.pi)) - ((1.0 - v) ** 2 * tau * tau + (sr.TEST_FACTOR * s) ** 2 + v * v * s * s) / (2.0 * g2 * sr.LN10)


def simulate(number: int, s: float, m: float, tau: float) -> dict:
    """Sums over DRAWS simulated pairs (d, D) for one setting: for the line of D on d, and for the scores of the guesses."""
    rng = hd.analysis_rng(f"{PURPOSE}, setting {number}")
    w = gf.weight_from_tau(tau, s)
    weights = WEIGHTS + (w,)
    n = sd = sD = sdd = sDD = sdD = 0.0
    score_sum, score_sq = np.zeros(len(weights)), np.zeros(len(weights))
    for _ in range(CHUNKS):
        true = rng.normal(m, tau, CHUNK)
        d = rng.normal(true, s)
        D = rng.normal(true, sr.TEST_FACTOR * s)
        n, sd, sD, sdd, sDD, sdD = n + CHUNK, sd + float(d.sum()), sD + float(D.sum()), sdd + float((d * d).sum()), sDD + float((D * D).sum()), sdD + float((d * D).sum())
        for k, v in enumerate(weights):
            g = s * math.sqrt(sr.TEST_FACTOR ** 2 + v)                       # spread of the guess (guess_formulas.weighted_guess)
            score = -math.log10(g * math.sqrt(2.0 * math.pi)) - ((D - (m + v * (d - m))) / g) ** 2 / (2.0 * sr.LN10)
            score_sum[k] += float(score.sum())
            score_sq[k] += float((score * score).sum())
    slope = (sdD - sd * sD / n) / (sdd - sd * sd / n)
    mean = score_sum / n
    return {"w": w, "weights": weights, "slope": slope, "intercept": sD / n - slope * sd / n, "around the line": math.sqrt((sDD - sD * sD / n - slope * (sdD - sd * sD / n)) / n),
            "score": mean, "score se": np.sqrt((score_sq / n - mean ** 2) / n)}


def main() -> int:
    found = [simulate(k + 1, *setting) for k, setting in enumerate(SETTINGS)]

    print(f"=== 1 SIMULATED: the line of the test difference D on the training difference d, {DRAWS} draws per setting")
    print("setting | s | start value m | tau | weight w = tau^2 / (tau^2 + s^2) | slope found | intercept found | intercept by the formula (1 - w) m | spread of D around the line, found | by the formula s sqrt(4 + w)")
    for k, ((s, m, tau), r) in enumerate(zip(SETTINGS, found)):
        print(k + 1, "|", s, "|", m, "|", tau, "|", f"{r['w']:.4f}", "|", f"{r['slope']:.4f}", "|", f"{r['intercept']:.4f}", "|", f"{(1 - r['w']) * m:.4f}", "|", f"{r['around the line']:.4f}", "|", f"{s * math.sqrt(4 + r['w']):.4f}")

    print("=== 2 SIMULATED: the average score of weighted guesses with the right start value and different weights")
    print("setting | weight of the guess | is it the setting's own weight | average score found | its standard error | average score by the formula | found minus formula, in standard errors")
    for k, ((s, m, tau), r) in enumerate(zip(SETTINGS, found)):
        for j, v in enumerate(r["weights"]):
            formula = score_formula(v, s, tau)
            print(k + 1, "|", f"{v:.4f}", "|", "yes" if j == len(r["weights"]) - 1 else "no", "|", f"{r['score'][j]:.5f}", "|", f"{r['score se'][j]:.5f}", "|", f"{formula:.5f}", "|", f"{(r['score'][j] - formula) / r['score se'][j]:.2f}")

    print("=== 3 checks")
    report(max(abs(r["slope"] - r["w"]) for r in found) < 0.005, "S1", "the slope found is within 0.005 of the weight w", f"settings={len(found)} largest difference={max(abs(r['slope'] - r['w']) for r in found):.4f}")
    worst = max(abs(r["intercept"] - (1 - r["w"]) * m) / s for (s, m, tau), r in zip(SETTINGS, found))
    report(worst < 0.01, "S2", "the intercept found is within 0.01 s of (1 - w) m", f"settings={len(found)} largest difference in units of s={worst:.4f}")
    worst = max(abs(r["around the line"] / (s * math.sqrt(4 + r["w"])) - 1.0) for (s, m, tau), r in zip(SETTINGS, found))
    report(worst < 0.005, "S3", "the spread of D around the line is within 0.5 percent of s sqrt(4 + w)", f"settings={len(found)} largest difference, percent={100 * worst:.3f}")
    best = sum(int(np.argmax(r["score"])) == len(r["weights"]) - 1 or r["weights"][int(np.argmax(r["score"]))] == r["w"] for r in found)
    report(best == len(found), "S4", "among the weights tried, the guess with the setting's own weight has the highest average score", f"settings={best} of {len(found)}")
    worst = max(abs(r["score"][j] - score_formula(v, s, tau)) / r["score se"][j] for (s, m, tau), r in zip(SETTINGS, found) for j, v in enumerate(r["weights"]))
    report(worst < 5.0, "S5", "every average score found lies within 5 of its own standard errors of the formula", f"scores compared={sum(len(r['weights']) for r in found)} largest distance in standard errors={worst:.2f}")
    worst = max(abs(score_formula(v, s, tau) - gf.expected_score(gf.weighted_guess(0.0, v, 0.0, s), (0.0, math.sqrt((1.0 - v) ** 2 * tau * tau + (sr.TEST_FACTOR * s) ** 2 + v * v * s * s))))
                for s, m, tau in SETTINGS for v in WEIGHTS)
    report(worst < 1e-12, "S6", "the formula of part 2 equals guess_formulas.expected_score for a curve of the guess's spread and a distance between D and the guess's centre with squared spread (1 - v)^2 tau^2 + 4 s^2 + v^2 s^2", f"comparisons={len(SETTINGS) * len(WEIGHTS)} largest difference={worst:.1e}")

    print(f"checks | total={len(RESULTS)} passed={sum(RESULTS)} failed={len(RESULTS) - sum(RESULTS)}")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
