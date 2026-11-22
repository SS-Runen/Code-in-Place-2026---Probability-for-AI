"""Baselines and weighted guesses for the second round of guesses: centre, spread and average score (2026-11-21).

Ordered by the student (decision record, entry 152), from the list the AI had offered in entry 151. Not part of the
analysis pipeline: this script imports the pipeline's formulas (score_rule) and reads its saved training results; it
changes nothing there. It reads NO data copy: every number follows from the twelve training differences d and their
standard errors s in "22 Replication check/reference_results.csv".

A guess of the second round is a normal curve for the test difference D of one outcome: a centre and a spread
(decision record, section "Second round: the form"). It is scored like a story: log10 of the height of the curve at D.

Baselines (each is such a curve; score_rule.stories):
    baseline 1  no effect                               centre 0, spread 2 s
    baseline 2  the training difference carried over    centre d, spread sqrt(5) s      (the story "effect")
The weighted guess (offered by the AI in entry 151; the student has not adopted it), with a start value m and a
weight w from 0 to 1 (guess_formulas.py in the folder above explains where the formulas come from):
    centre = m + w (d - m)          spread = s sqrt(4 + w)          w = tau^2 / (tau^2 + s^2)
tau says how unsure the start value is. In this script the start value is 0, so w = 0 is baseline 1 and w = 1 is
baseline 2. Start values from other trials are in "3 Earlier trials".
Two rules of thumb for a weight from the training numbers alone (named by the AI in entry 151; neither is a derived optimum):
    one outcome    w = 1 - (s / d)^2, not below 0
    whole study    w = 1 - 1 / (mean of (d / s)^2 over the study's six outcomes), not below 0

Average gap. For a guess and a baseline, the gap is the score of the guess minus the score of the baseline. Its
average is calculated by an exact formula (guess_formulas.expected_gap) for three cases of what is true:
    "no effect"     the test difference follows the curve of the story "no effect"
    "effect"        the test difference follows the curve of the story "effect"
    "the guess"     the test difference follows the guess's own curve (added by the AI on 2026-11-21: in the first two
                    cases one of the two baselines is the truth itself, and no other curve can have a higher average
                    score than the true one; this third case shows what a middle weight gains if the middle is true)
A gap of +1 would mean that the test difference is 10 times as likely under the guess as under the baseline.

Parts:
    1. the two baselines per outcome
    2. the weighted guess with start value 0, for the weights WEIGHTS: centre, spread, and the six average gaps
    3. the two rules of thumb for a weight, with the same columns
    4. checks: the formulas against the pipeline's own functions and saved output, by numerical integration through
       the function that the test-rule program uses for the student's guesses (score_rule.guess_score_gap), and by
       SIM_DRAWS simulated test differences per outcome, guess and case (random numbers, not data)
Writes "weighted_guesses.csv" and "Baselines and weights.md" beside this file (replacing earlier ones).
Seeded: the random numbers of check 5 come from health_data.analysis_rng. Memory: SIM_DRAWS numbers at a time.
"""
from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import pipeline_access as pa   # puts the pipeline's folders on the import path; writes nothing
import numpy as np

import guess_formulas as gf
import health_data as hd
import score_rule as sr

WEIGHTS = (0.0, 0.25, 0.5, 0.75, 1.0)
START_VALUE = 0.0
CASES = ("no effect", "effect", "the guess")          # what is true
BASELINES = ((1, "no effect"), (2, "effect"))          # number of the baseline, and the story whose curve it is
NODES = 40                 # points of the numerical integration (Gauss-Hermite)
SIM_DRAWS = 200_000        # simulated test differences per outcome, guess and case in check 5
SIM_PURPOSE = "baselines 2026-11-21, weights table, simulated test differences"
BY_HAND, ONE_OUTCOME, WHOLE_STUDY = "weight set by hand", "rule of thumb, one outcome", "rule of thumb, whole study"
RESULTS = []


def f(x: float, digits: int = 3) -> str:
    """A number with a fixed count of decimals. Pure."""
    return f"{x:.{digits}f}"


def report(ok: bool, test: str, claim: str, numbers: str) -> None:
    RESULTS.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'} | {test} | {claim} | {numbers}", flush=True)


def log10_height_many(x: np.ndarray, centre: float, spread: float) -> np.ndarray:
    """score_rule.log10_height for many values at once. Pure."""
    return -math.log10(spread * math.sqrt(2.0 * math.pi)) - ((x - centre) / spread) ** 2 / (2.0 * sr.LN10)


def true_curve(line: dict, case: str) -> tuple[float, float]:
    """(centre, spread) of the curve that the test difference follows in the named case. Pure."""
    return (line["centre"], line["spread"]) if case == "the guess" else sr.stories(line["d"], line["s"])[case]


def guess_line(ref: dict, kind: str, w: float) -> dict:
    """One line of the table: the weighted guess with start value 0 and weight w for one outcome, and its six average gaps. Pure."""
    d, s = ref["d"], ref["s"]
    centre, spread = gf.weighted_guess(START_VALUE, w, d, s)
    stories = sr.stories(d, s)
    out = {"row": ref["row"], "outcome": ref["outcome"], "unit": ref["unit"], "d": d, "s": s, "kind": kind, "start value": START_VALUE, "weight": w,
           "centre": centre, "spread": spread, "tau": gf.tau_in_standard_errors(w)}
    for number, baseline in BASELINES:
        for case in CASES:
            out[f"gap {number} if {case}"] = gf.expected_gap((centre, spread), stories[baseline], true_curve(out, case))
    return out


def integrated_gap(line: dict, against: str, case: str) -> float:
    """The average of score_rule.guess_score_gap over the case's true curve, by Gauss-Hermite integration with NODES points. Pure."""
    x, wt = np.polynomial.hermite.hermgauss(NODES)
    mu, sigma = true_curve(line, case)
    total = sum(float(a) * sr.guess_score_gap(mu + sigma * math.sqrt(2.0) * float(v), line["centre"], line["spread"], line["d"], line["s"], against) for v, a in zip(x, wt))
    return total / math.sqrt(math.pi)


def table_lines(lines: list[dict]) -> None:
    print("row | outcome | unit | how the weight was set | weight w | start value so unsure, in training standard errors | centre | spread | average gap against baseline 1 (no effect): if no effect is true | if effect is true | if the guess is true"
          " | average gap against baseline 2 (training difference carried over): if no effect is true | if effect is true | if the guess is true")
    for r in lines:
        print(r["row"], "|", r["outcome"], "|", r["unit"], "|", r["kind"], "|", f(r["weight"], 4), "|", "no limit" if math.isinf(r["tau"]) else f(r["tau"]), "|", f(r["centre"]), "|", f(r["spread"]), "|",
              " | ".join(f(r[f"gap {number} if {case}"], 4) for number, _ in BASELINES for case in CASES))


def main() -> int:
    ref = pa.reference_rows()

    print("=== 1 the two baselines per outcome (curves for the test difference; from score_rule.stories)")
    print("row | outcome | unit | training difference d | training standard error s | d in standard errors | baseline 1, no effect: centre | spread | baseline 2, training difference carried over: centre | spread")
    for r in ref:
        st = sr.stories(r["d"], r["s"])
        print(r["row"], "|", r["outcome"], "|", r["unit"], "|", f(r["d"]), "|", f(r["s"]), "|", f(r["d"] / r["s"], 2), "|", f(st["no effect"][0]), "|", f(st["no effect"][1]), "|", f(st["effect"][0]), "|", f(st["effect"][1]))

    print(f"=== 2 the weighted guess with start value {START_VALUE:g}: centre = w x d, spread = s x sqrt(4 + w)")
    by_hand = [guess_line(r, BY_HAND, w) for r in ref for w in WEIGHTS]
    table_lines(by_hand)

    print("=== 3 two rules of thumb for the weight, from the training numbers alone (neither is a derived optimum)")
    study_weight = {study: gf.rule_weight_study([r["d"] / r["s"] for r in ref if r["study"] == study]) for study in sorted({r["study"] for r in ref})}
    for study, w in study_weight.items():
        z = [r["d"] / r["s"] for r in ref if r["study"] == study]
        print("whole study |", study, "| outcomes", len(z), "| mean of (d / s)^2", f(sum(v * v for v in z) / len(z)), "| weight w = 1 - 1 / that mean, not below 0 |", f(w, 4))
    rules = []
    for r in ref:
        rules.append(guess_line(r, ONE_OUTCOME, gf.rule_weight_one_outcome(r["d"], r["s"])))
        rules.append(guess_line(r, WHOLE_STUDY, study_weight[r["study"]]))
    table_lines(rules)

    print("=== 4 checks")
    everything = by_hand + rules
    points = np.linspace(-7.0, 9.0, 33)
    worst = max(abs(float(log10_height_many(np.array([p]), c, g)[0]) - sr.log10_height(float(p), c, g)) for p in points for c, g in ((0.0, 1.0), (-2.5, 0.3), (40.0, 95.0)))
    report(worst < 1e-12, "C0", "the score for many values at once equals score_rule.log10_height", f"points={len(points) * 3} largest difference={worst:.1e}")

    ends = 0
    for r in ref:
        st = sr.stories(r["d"], r["s"])
        ends += gf.weighted_guess(0.0, 0.0, r["d"], r["s"]) == st["no effect"] and all(math.isclose(a, b, rel_tol=1e-15, abs_tol=0.0) for a, b in zip(gf.weighted_guess(0.0, 1.0, r["d"], r["s"]), st["effect"]))
    report(ends == 12, "C1", "with start value 0, weight 0 gives the curve of the story no effect and weight 1 the curve of the story effect (score_rule.stories)", f"outcomes equal={ends} of 12")

    worst = max(abs(line[f"gap 1 if {case}"] - sr.expected_gap(line["d"], line["s"], case)) for line in by_hand if line["weight"] == 1.0 for case in sr.STORIES)
    report(worst < 1e-12, "C2", "at weight 1 the average gap against baseline 1 equals score_rule.expected_gap, if no effect is true and if effect is true", f"comparisons=24 largest difference={worst:.1e}")

    saved = {}
    for text in pa.section(pa.saved_output("24 Test rule without categories", "test_rule_without_categories output.txt"), "=== 4 "):
        parts = [p.strip() for p in text.split("|")]
        if parts[0].isdigit():
            saved[int(parts[0])] = (parts[3], parts[4])
    ours = {line["row"]: (f(line["gap 1 if no effect"]), f(line["gap 1 if effect"])) for line in by_hand if line["weight"] == 1.0}
    report(saved == ours and len(saved) == 12, "C3", "the same numbers, written with 3 decimals, equal the expected gaps printed in the saved output of folder 24, part 4", f"outcomes equal={sum(saved.get(k) == v for k, v in ours.items())} of 12")

    worst, cells = 0.0, 0
    for line in everything:
        for number, against in BASELINES:
            for case in CASES:
                worst = max(worst, abs(integrated_gap(line, against, case) - line[f"gap {number} if {case}"]))
                cells += 1
    report(worst < 1e-9, "C4", f"every average gap of parts 2 and 3 equals the average of score_rule.guess_score_gap (the function the test-rule program uses for the student's guesses), integrated numerically with {NODES} points", f"gaps compared={cells} largest difference={worst:.1e}")

    never_below = sum(line[f"gap {number} if the guess"] >= -1e-15 for line in everything for number, _ in BASELINES)
    report(never_below == 2 * len(everything), "C5", "if the guess's own curve is true, its average gap against either baseline is never below zero (no curve has a higher average score than the true one)", f"gaps={never_below} of {2 * len(everything)}")

    worst, cells = 0.0, 0
    for k, line in enumerate(everything):
        st = sr.stories(line["d"], line["s"])
        for case in CASES:
            mu, sigma = true_curve(line, case)
            D = hd.analysis_rng(f"{SIM_PURPOSE}, row {line['row']}, guess {k}, {case}").normal(mu, sigma, SIM_DRAWS)
            for number, baseline in BASELINES:
                g = log10_height_many(D, line["centre"], line["spread"]) - log10_height_many(D, *st[baseline])
                se = float(g.std(ddof=1)) / math.sqrt(SIM_DRAWS)
                if se > 0:   # a guess that equals the baseline has a gap of exactly zero in every draw
                    worst = max(worst, abs(float(g.mean()) - line[f"gap {number} if {case}"]) / se)
                    cells += 1
    report(worst < 5.0, "C6", f"SIMULATED (random numbers, not data): the average gap among {SIM_DRAWS} simulated test differences per outcome, guess and case lies within 5 of its own standard errors of the formula", f"gaps compared={cells} largest distance in standard errors={worst:.2f}")

    with open(HERE / "weighted_guesses.csv", "w", encoding="utf-8", newline="") as fh:
        out = csv.writer(fh, lineterminator="\n")
        out.writerow(["row", "outcome", "unit", "training_difference", "standard_error", "how_the_weight_was_set", "start_value", "weight", "centre", "spread"]
                     + [f"average_gap_against_baseline_{number}_if_{case.replace(' ', '_')}_is_true" for number, _ in BASELINES for case in CASES])
        for line in everything:
            out.writerow([line["row"], line["outcome"], line["unit"], f(line["d"], 6), f(line["s"], 6), line["kind"], f(line["start value"], 6), f(line["weight"], 6), f(line["centre"], 6), f(line["spread"], 6)]
                         + [f(line[f"gap {number} if {case}"], 6) for number, _ in BASELINES for case in CASES])

    def pick(row: int, w: float) -> dict:
        return next(x for x in by_hand if x["row"] == row and x["weight"] == w)

    short = {r["row"]: r["outcome"].split(",")[0] for r in ref}
    head = "| # | Outcome | " + " | ".join(f"w = {w:g}" for w in WEIGHTS) + " |"
    rule = "|---|---|" + "---|" * len(WEIGHTS)
    L = ["# Baselines and weighted guesses: centre, spread and average gap", "",
         "Made by `baselines_and_weights.py` on 2026-11-21 from the twelve training differences d and their standard errors s (`reference_results.csv` of the pipeline). No data copy was read. The weighted guess is an offer of the AI (decision record, entry 151); the student has not adopted it. Nothing here is a result of the project.", "",
         "A guess is a normal curve for the test difference: a centre and a spread. Weighted guess with start value 0: centre = w × d, spread = s × √(4 + w). The weight w says how much of the training difference is carried over to the test copy. w = 0 is baseline 1 (no effect); w = 1 is baseline 2 (the training difference carried over).", "",
         "## 1. The two baselines", "", "| # | Outcome | Unit | Training difference d | Standard error s | d in standard errors | Baseline 1: centre, spread | Baseline 2: centre, spread |", "|---|---|---|---|---|---|---|---|"]
    for r in ref:
        st = sr.stories(r["d"], r["s"])
        L.append(f"| {r['row']} | {short[r['row']]} | {r['unit']} | {r['d']:+.3f} | {r['s']:.3f} | {r['d'] / r['s']:+.2f} | 0, {st['no effect'][1]:.3f} | {st['effect'][0]:+.3f}, {st['effect'][1]:.3f} |")
    L += ["", "## 2. Weighted guess with start value 0: centre and spread for five weights", "", "Each cell: centre, spread.", "", head, rule]
    for r in ref:
        L.append(f"| {r['row']} | {short[r['row']]} | " + " | ".join(f"{pick(r['row'], w)['centre']:+.3f}, {pick(r['row'], w)['spread']:.3f}" for w in WEIGHTS) + " |")
    for number, name in ((1, "baseline 1 (no effect)"), (2, "baseline 2 (the training difference carried over)")):
        L += ["", f"## {number + 2}. Average gap against {name}", "",
              "Gap = score of the weighted guess minus score of the baseline; above zero means the guess scores higher on average. Each cell holds three cases of what is true: \"no effect\" / \"effect\" / the guess's own curve. Exact formulas.", "", head, rule]
        for r in ref:
            L.append(f"| {r['row']} | {short[r['row']]} | " + " | ".join(" / ".join(f"{pick(r['row'], w)[f'gap {number} if {case}']:+.4f}" for case in CASES) for w in WEIGHTS) + " |")
    L += ["", "## 5. Two rules of thumb for the weight", "",
          "Named by the AI in entry 151; neither is a derived optimum. One outcome: w = 1 − (s / d)², not below 0. Whole study: w = 1 − 1 / (mean of (d / s)² over the study's six outcomes), not below 0; this assumes that the six outcomes are separate pieces of evidence, although they are measured on the same people. The three numbers of a gap cell are the three cases as above.", "",
          "| # | Outcome | Rule | Weight w | Centre | Spread | Gap against baseline 1 | Gap against baseline 2 |", "|---|---|---|---|---|---|---|---|"]
    for line in rules:
        L.append(f"| {line['row']} | {short[line['row']]} | {'one outcome' if line['kind'] == ONE_OUTCOME else 'whole study'} | {line['weight']:.4f} | {line['centre']:+.3f} | {line['spread']:.3f} | "
                 + " | ".join(" / ".join(f"{line[f'gap {number} if {case}']:+.4f}" for case in CASES) for number, _ in BASELINES) + " |")
    L += ["", "All numbers with six decimals: `weighted_guesses.csv`. Checks of the formulas: `baselines_and_weights output.txt`, part 4."]
    (HERE / "Baselines and weights.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    print(f"checks | total={len(RESULTS)} passed={sum(RESULTS)} failed={len(RESULTS) - sum(RESULTS)}")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
