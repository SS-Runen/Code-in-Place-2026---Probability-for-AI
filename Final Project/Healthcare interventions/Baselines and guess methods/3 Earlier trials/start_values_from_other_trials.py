"""Baseline 3: start values from other trials of a similar lever, and what they give as a curve for the test difference (2026-11-21).

Ordered by the student (decision record, entry 152), from the list the AI had offered in entry 151. Not part of the
analysis pipeline: this script imports the pipeline's formulas and reads three of its saved outputs; it changes
nothing there. It reads NO data copy.

Input: "earlier_trials.csv" beside this file. Each line is one number published by another randomised trial (or a
pooled analysis) for an outcome of the same kind as one of the twelve, typed in by the AI from a source it read on
2026-11-21; "Earlier trials.md" says how each source was read and what was searched. The two studies of this project
are not among the sources, because their published results cover the people of the locked test sets. Lines exist for
the Illinois outcomes 1, 2, 3, 5 and 6 and, since the student downloaded the report of the Accelerated Benefits
Demonstration (entry 154), for the Oregon outcomes 11 and 12. For outcomes 4 and 7 to 10 no usable number was found.

What is calculated, per line (formulas: guess_formulas.py in the folder above):
    start value m      the published effect, turned into the unit and the direction of the row
                       (dollars a year / 12 = dollars a month; a share with an unmet need turned into a share without)
    its standard error from the published 95 percent range, (upper end - lower end) / (2 x 1.96); or, where the source
                       prints no range but the two groups' shares and sizes, sqrt(p1 (1 - p1) / n1 + p0 (1 - p0) / n0).
                       The second is the AI's arithmetic: it treats every person as a separate draw and ignores that
                       the source's estimates are adjusted by regression.
    conversion "per person covered"   only for the Accelerated Benefits lines. That trial did not offer insurance by
                       lottery: it gave a health plan to one group, while about 40 percent of its control group had
                       coverage at some time in the year. The two groups so differ in coverage by about 60 points
                       (other_coverage_gain; taken as 100 - 40, which assumes that everyone given the plan was
                       covered). In this project, being drawn raised the share ever on Medicaid by about 24 points
                       (folder 23, part 3). The start value is the published effect x (this project's gain) / 60.
                       It assumes that the trial changed the outcome only through coverage and that a person who
                       gains coverage is changed as much here as there. A gap-fill by the AI.
    variant "scaled"   where the level of the outcome in the other trial's control group is far from this project's:
                       m and its standard error multiplied by (this project's control-group level) / (the other
                       trial's). It assumes that an effect is proportional to the level. A gap-fill by the AI.
    tau                how unsure the start value is as a statement about THIS study's true difference. Two values
                       are shown: the standard error above, and twice that. The first is a lower bound: it leaves out
                       that the other trial had another programme, other people and another time span. The factor 2
                       is arbitrary; it shows how the numbers move. The choice is the student's.
    curve "start value alone"   centre m, spread sqrt(tau^2 + (2 s)^2): baseline 3; the training difference is not used
    curve "weighted guess"      weight w = tau^2 / (tau^2 + s^2), centre m + w (d - m), spread s sqrt(4 + w)
    average gap        of each curve against baseline 1 (no effect) and baseline 2 (the training difference carried
                       over), in three cases of what is true: the story "no effect", the story "effect", and the
                       curve itself.
    distance           (d - m) / sqrt(se^2 + s^2): how many spreads the training difference lies from the start value,
                       if both measured the same true difference.

Writes "start_values.csv" and "Start values from other trials.md" beside this file (replacing earlier ones).
No random numbers.
"""
from __future__ import annotations

import csv
import math
import sys
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import pipeline_access as pa   # puts the pipeline's folders on the import path; writes nothing
import numpy as np

import guess_formulas as gf
import score_rule as sr

SOURCE_FILE = HERE / "earlier_trials.csv"
TAU_FACTORS = (1.0, 2.0)                               # tau = factor x the standard error of the start value
CASES = ("no effect", "effect", "the curve itself")    # what is true
BASELINES = ((1, "no effect"), (2, "effect"))
ALONE, WEIGHTED = "start value alone", "weighted guess"
AS_PUBLISHED, PER_COVERED = "as published", "per person covered, times this project's gain in coverage"
SCALED = "scaled to this project's control-group level"
FROM_RANGE, FROM_SHARES, NO_SE = "from the published range", "from the published shares and group sizes", "none"
COMPLEMENT = "100 minus control level"
NODES = 40
RESULTS = []


def f(x: float, digits: int = 3) -> str:
    """A number with a fixed count of decimals. Pure."""
    return f"{x:.{digits}f}"


def report(ok: bool, test: str, claim: str, numbers: str) -> None:
    RESULTS.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'} | {test} | {claim} | {numbers}", flush=True)


def number(text: str) -> float | None:
    """A cell of the source file as a number; an empty cell is None. Pure."""
    return float(text) if text.strip() != "" else None


def read_sources(path: Path) -> list[dict]:
    """The lines of earlier_trials.csv with numbers as numbers; empty cells stay None."""
    out = []
    with open(path, encoding="utf-8", newline="") as fh:
        for line in csv.DictReader(fh):
            out.append({**line, "row": int(line["row"]), "effect": float(line["published_effect"]), "low": number(line["low_95"]), "high": number(line["high_95"]),
                        "factor": float(Fraction(line["factor_to_row_unit"])), "sign": int(line["sign_to_row"]), "level": number(line["published_control_level"]),
                        "p1": number(line["share_lever"]), "n1": number(line["n_lever"]), "p0": number(line["share_control"]), "n0": number(line["n_control"]), "other gain": number(line["other_coverage_gain"])})
    return out


def control_levels() -> dict[int, float]:
    """{row: level of this project's control group on the training copy}, from the saved output of folder 26, part 1 (3 decimals). Rows 3 to 6: the later average."""
    out = {}
    for text in pa.section(pa.saved_output("26 Which group gives which number", "which_group output.txt"), "=== 1 "):
        parts = [p.strip() for p in text.split("|")]
        if parts[0].isdigit():
            row, numbers = int(parts[0]), parts[3].split()
            out[row] = float(numbers[2] if row >= 7 else numbers[1])   # rows 7 to 12: households, persons, level; rows 1 to 6: persons, (later) average
    return out


def coverage_gains() -> dict[int, float]:
    """{row: points by which the lever raised the share reached, among the rows used}, from the saved output of folder 23, part 3 (2 decimals)."""
    out = {}
    for text in pa.section(pa.saved_output("23 Band yardsticks", "band_yardsticks output.txt"), "=== 3 "):
        parts = [p.strip() for p in text.split("|")]
        if parts[0].isdigit():
            out[int(parts[0])] = float(parts[5])
    return out


def se_from_shares(p1: float, n1: float, p0: float, n0: float) -> float:
    """Standard error, in percentage points, of the difference of two shares given in percent, each person a separate draw. Pure."""
    a, b = p1 / 100.0, p0 / 100.0
    return 100.0 * math.sqrt(a * (1.0 - a) / n1 + b * (1.0 - b) / n0)


def variants(entry: dict, own_level: float | None, own_gain: float | None) -> list[dict]:
    """The start values that one source line gives, in the unit and direction of the row. Pure.

    First the published effect itself (variant "as published") or, for a line with other_coverage_gain, the effect
    per person covered times this project's gain in coverage. Then, if the line asks for it, the same scaled by level.
    """
    k = entry["factor"] * entry["sign"]
    m = entry["effect"] * k
    ends = None if entry["low"] is None or entry["high"] is None else sorted((entry["low"] * k, entry["high"] * k))
    if ends is not None:
        se, how = gf.se_from_interval(*ends), FROM_RANGE
    elif None not in (entry["p1"], entry["n1"], entry["p0"], entry["n0"]):
        se, how = se_from_shares(entry["p1"], entry["n1"], entry["p0"], entry["n0"]) * entry["factor"], FROM_SHARES
    else:
        se, how = None, NO_SE
    name, conv = AS_PUBLISHED, 1.0
    if entry["other gain"] is not None:
        if own_gain is None:
            raise ValueError(f"row {entry['row']}: no gain in coverage is known for this row")
        name, conv = PER_COVERED, own_gain / entry["other gain"]
    out = [{"variant": name, "m": m * conv, "se": None if se is None else se * conv, "ends": None if ends is None else [e * conv for e in ends], "how se": how, "conversion": conv, "ratio": 1.0}]
    if entry["scale_by_level"] == "yes" and entry["level"] is not None and own_level is not None and se is not None:
        own = 100.0 - own_level if entry["own_level_rule"] == COMPLEMENT else own_level
        ratio = own / (entry["level"] * entry["factor"])
        out.append({"variant": SCALED if name == AS_PUBLISHED else name + ", and " + SCALED, "m": m * conv * ratio, "se": se * conv * ratio, "ends": None if ends is None else [e * conv * ratio for e in ends],
                    "how se": how, "conversion": conv, "ratio": ratio})
    return out


def curves(m: float, se: float, tau_factor: float, d: float, s: float) -> dict:
    """tau, the weight and the two curves for one start value. Pure."""
    tau = tau_factor * se
    w = gf.weight_from_tau(tau, s)
    return {"tau": tau, "w": w, ALONE: gf.start_value_alone(m, tau, s), WEIGHTED: gf.weighted_guess(m, w, d, s)}


def gaps(curve: tuple[float, float], d: float, s: float) -> dict:
    """The six average gaps of a curve: against each baseline, in each case of what is true. Pure."""
    stories = sr.stories(d, s)
    truth = {"no effect": stories["no effect"], "effect": stories["effect"], "the curve itself": curve}
    return {(number_, case): gf.expected_gap(curve, stories[baseline], truth[case]) for number_, baseline in BASELINES for case in CASES}


def integrated_gap(curve: tuple[float, float], truth: tuple[float, float], d: float, s: float, against: str) -> float:
    """The average of score_rule.guess_score_gap over the true curve, by Gauss-Hermite integration with NODES points. Pure."""
    x, wt = np.polynomial.hermite.hermgauss(NODES)
    total = sum(float(a) * sr.guess_score_gap(truth[0] + truth[1] * math.sqrt(2.0) * float(v), curve[0], curve[1], d, s, against) for v, a in zip(x, wt))
    return total / math.sqrt(math.pi)


def main() -> int:
    ref = {r["row"]: r for r in pa.reference_rows()}
    levels, gains = control_levels(), coverage_gains()
    entries = read_sources(SOURCE_FILE)

    print("=== 1 start values from other trials, in the unit and direction of each outcome")
    print("row | outcome | unit | source | time span | match | how read | where in the source | published effect | published 95 percent range | published unit | variant | start value m | its 95 percent range | its standard error | how the standard error was obtained | training difference d | training standard error s | distance between d and m, in spreads")
    table = []
    for e in entries:
        r = ref[e["row"]]
        for v in variants(e, levels.get(e["row"]), gains.get(e["row"])):
            distance = None if v["se"] is None else (r["d"] - v["m"]) / math.sqrt(v["se"] ** 2 + r["s"] ** 2)
            table.append({"entry": e, "ref": r, **v, "distance": distance})
            print(e["row"], "|", r["outcome"], "|", r["unit"], "|", e["source"], "|", e["time_span"], "|", e["match"], "|", e["how_read"], "|", e["where_in_the_source"], "|", e["published_effect"], "|",
                  "none published" if e["low"] is None else f"{e['low_95']} to {e['high_95']}", "|", e["published_unit"], "|", v["variant"], "|", f(v["m"]), "|",
                  "none" if v["ends"] is None else f"{f(v['ends'][0])} to {f(v['ends'][1])}", "|", "none" if v["se"] is None else f(v["se"]), "|", v["how se"], "|", f(r["d"]), "|", f(r["s"]), "|", "not calculated" if distance is None else f(distance, 2))
    print("conversions and levels used (this project's numbers are from the saved outputs of folders 23 and 26)")
    print("row | source | where in the source | the other trial's difference in coverage between its groups, points | this project's gain in coverage, points | start value = published effect x | the other trial's control-group level | this project's level of the same kind | scaled variant = that x")
    for t in table:
        e = t["entry"]
        if e["other gain"] is not None or t["ratio"] != 1.0:
            own = None if e["level"] is None else (100.0 - levels[e["row"]] if e["own_level_rule"] == COMPLEMENT else levels[e["row"]])
            if t["variant"] in (AS_PUBLISHED, PER_COVERED):
                continue   # one line per scaled variant is enough: it holds both factors
            print(e["row"], "|", e["source"], "|", e["where_in_the_source"], "|", "not applicable" if e["other gain"] is None else f(e["other gain"], 1), "|", "not applicable" if e["other gain"] is None else f(gains[e["row"]], 2), "|",
                  f(t["conversion"] * e["factor"] * e["sign"], 4), "|", f(e["level"] * e["factor"], 3), "|", f(own, 3), "|", f(t["ratio"], 4))

    print("=== 2 the curves each start value gives for the test difference")
    print("row | source | where in the source | variant | tau = this many standard errors of the start value | tau | weight w of the training difference | start value alone (baseline 3): centre | spread | weighted guess: centre | spread | for comparison, baseline 1: spread | baseline 2: centre | spread")
    lines = []
    for t in table:
        e, r = t["entry"], t["ref"]
        st = sr.stories(r["d"], r["s"])
        if t["se"] is None:
            print(e["row"], "|", e["source"], "|", e["where_in_the_source"], "|", t["variant"], "| no range was published, so no tau follows from the source | not calculated | not calculated |", f(t["m"]), "| not calculated | not calculated | not calculated |",
                  f(st["no effect"][1]), "|", f(r["d"]), "|", f(st["effect"][1]))
            continue
        for factor in TAU_FACTORS:
            c = curves(t["m"], t["se"], factor, r["d"], r["s"])
            lines.append({"t": t, "factor": factor, **c})
            print(e["row"], "|", e["source"], "|", e["where_in_the_source"], "|", t["variant"], "|", f"{factor:g}", "|", f(c["tau"]), "|", f(c["w"], 4), "|", f(c[ALONE][0]), "|", f(c[ALONE][1]), "|", f(c[WEIGHTED][0]), "|", f(c[WEIGHTED][1]), "|",
                  f(st["no effect"][1]), "|", f(st["effect"][0]), "|", f(st["effect"][1]))

    print("=== 3 average gap of each curve against the two baselines (score of the curve minus score of the baseline)")
    print("row | source | where in the source | variant | tau in standard errors of the start value | curve | against baseline 1 (no effect): if no effect is true | if effect is true | if the curve itself is true | against baseline 2 (training difference carried over): if no effect is true | if effect is true | if the curve itself is true")
    for line in lines:
        e = line["t"]["entry"]
        for name in (ALONE, WEIGHTED):
            line[f"gaps {name}"] = gaps(line[name], line["t"]["ref"]["d"], line["t"]["ref"]["s"])
            print(e["row"], "|", e["source"], "|", e["where_in_the_source"], "|", line["t"]["variant"], "|", f"{line['factor']:g}", "|", name, "|", " | ".join(f(line[f"gaps {name}"][(number_, case)], 4) for number_, _ in BASELINES for case in CASES))

    print("=== 4 checks")
    ranged = [e for e in entries if e["low"] is not None]
    inside = sum(e["low"] < e["effect"] < e["high"] and abs(e["effect"] - (e["low"] + e["high"]) / 2.0) <= 0.03 * (e["high"] - e["low"]) for e in ranged)
    report(inside == len(ranged), "E1", "each published effect that has a range lies in the middle of it (within 3 percent of the range's width), as it does when the range is the effect plus and minus 1.96 standard errors; a slip in typing would show here", f"source lines with a range={inside} of {len(ranged)}")
    worst = 0.0
    for r in ref.values():
        st = sr.stories(r["d"], r["s"])
        zero = curves(0.0, 1.0, 0.0, r["d"], r["s"])
        wide = curves(0.0, r["s"], 1e7, r["d"], r["s"])
        worst = max(worst, abs(zero[ALONE][1] - st["no effect"][1]) / r["s"], abs(zero[WEIGHTED][0]) / r["s"], abs(zero[WEIGHTED][1] - st["no effect"][1]) / r["s"],
                    abs(wide[WEIGHTED][0] - st["effect"][0]) / r["s"], abs(wide[WEIGHTED][1] - st["effect"][1]) / r["s"])
    report(worst < 1e-9, "E2", "with start value 0 and tau = 0 both curves are baseline 1; with a tau of ten million standard errors the weighted guess is baseline 2", f"outcomes=12 largest difference in standard errors={worst:.1e}")
    worst, cells = 0.0, 0
    for line in lines:
        d, s = line["t"]["ref"]["d"], line["t"]["ref"]["s"]
        st = sr.stories(d, s)
        for name in (ALONE, WEIGHTED):
            truth = {"no effect": st["no effect"], "effect": st["effect"], "the curve itself": line[name]}
            for number_, against in BASELINES:
                for case in CASES:
                    worst = max(worst, abs(integrated_gap(line[name], truth[case], d, s, against) - line[f"gaps {name}"][(number_, case)]))
                    cells += 1
    report(worst < 1e-9, "E3", f"every average gap of part 3 equals the average of score_rule.guess_score_gap, integrated numerically with {NODES} points", f"gaps compared={cells} largest difference={worst:.1e}")
    own = sum(line[f"gaps {name}"][(number_, "the curve itself")] >= -1e-15 for line in lines for name in (ALONE, WEIGHTED) for number_, _ in BASELINES)
    report(own == 4 * len(lines), "E4", "if a curve itself is true, its average gap against either baseline is never below zero", f"gaps={own} of {4 * len(lines)}")
    units = sum((e["factor"] == 1.0) == (e["published_unit"] in ("mm Hg", "percentage points", "dollars a month")) and (e["factor"] == 1.0 or (e["published_unit"] == "dollars per person per year" and abs(e["factor"] - 1.0 / 12.0) < 1e-15)) for e in entries)
    report(units == len(entries), "E5", "a published number is multiplied by 1 if it is in the unit of the row, and by 1/12 if it is in dollars per person per year for the row in dollars a month", f"source lines={units} of {len(entries)}")
    shared = [e for e in entries if e["p1"] is not None]
    agree = sum(abs(e["effect"] - (e["p1"] - e["p0"])) <= 0.1001 for e in shared)
    report(agree == len(shared), "E6", "where the two groups' shares were typed in, the published effect equals their difference within 0.1 points (the source rounds each number to one decimal)", f"source lines with shares={agree} of {len(shared)}")
    converted = [t for t in table if t["entry"]["other gain"] is not None and t["variant"] == PER_COVERED]
    right = sum(abs(t["m"] - t["entry"]["sign"] * t["entry"]["effect"] * gains[t["entry"]["row"]] / t["entry"]["other gain"]) < 1e-12 and t["entry"]["row"] >= 7 for t in converted)
    report(right == len(converted), "E7", "a start value per person covered equals the published effect, in the direction of the row, x this project's gain in coverage / the other trial's difference in coverage; only Oregon rows are converted", f"start values={right} of {len(converted)}")

    with open(HERE / "start_values.csv", "w", encoding="utf-8", newline="") as fh:
        out = csv.writer(fh, lineterminator="\n")
        out.writerow(["row", "outcome", "unit", "source", "where_in_the_source", "time_span", "match", "variant", "start_value", "standard_error_of_the_start_value", "how_the_standard_error_was_obtained", "tau_in_those_standard_errors", "tau", "weight", "curve", "centre", "spread"]
                     + [f"average_gap_against_baseline_{number_}_if_{case.replace(' ', '_')}_is_true" for number_, _ in BASELINES for case in CASES])
        for line in lines:
            t = line["t"]
            for name in (ALONE, WEIGHTED):
                out.writerow([t["entry"]["row"], t["ref"]["outcome"], t["ref"]["unit"], t["entry"]["source"], t["entry"]["where_in_the_source"], t["entry"]["time_span"], t["entry"]["match"], t["variant"], f(t["m"], 6), f(t["se"], 6), t["how se"], f"{line['factor']:g}", f(line["tau"], 6),
                              f(line["w"], 6), name, f(line[name][0], 6), f(line[name][1], 6)] + [f(line[f"gaps {name}"][(number_, case)], 6) for number_, _ in BASELINES for case in CASES])

    short = {row: r["outcome"].split(",")[0] for row, r in ref.items()}

    def what(e: dict) -> str:
        """Source and the row of its table, for a table cell. Pure."""
        return e["source"] + ": " + e["where_in_the_source"].split(", ")[1].removeprefix("row ") if e["source_key"] == "michalopoulos2011" else e["source"]

    L = ["# Start values from other trials, and the curves they give (baseline 3)", "",
         "Made by `start_values_from_other_trials.py` on 2026-11-21 from `earlier_trials.csv` (numbers the AI typed in from sources it read; see `Earlier trials.md`) and from the training differences d and standard errors s of the pipeline. No data copy was read. Nothing here is a result of the project, and no start value is chosen: that is the student's decision.", "",
         "The Illinois outcomes 1, 2, 3, 5 and 6 and the Oregon outcomes 11 and 12 have lines. For outcomes 4 and 7 to 10 no usable number was found.", "",
         "## 1. The start values", "",
         "\"Match\": direct = same unit and an offer compared with no offer; near = another definition of the outcome; pooled = pooled over the participants of many studies; derived = the AI's arithmetic from a published ratio. \"Distance\" = (d − m) / √(se² + s²).", "",
         "The lines of Michalopoulos et al. (2011) come from a trial that gave a health plan to one group, while about 40% of its control group had coverage at some time in the year. They are turned into the effect of an offer by lottery: published effect × (this project's gain in coverage, about 24 points) / 60. Their standard errors are the AI's arithmetic from the published shares and group sizes, because the report prints none. Both steps are gap-fills by the AI, explained at the top of the script.", "",
         "| # | Outcome | Source | Time span | Match | Variant | Start value m | 95% range | Standard error | Training difference d | Distance |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for t in table:
        L.append(f"| {t['entry']['row']} | {short[t['entry']['row']]} | {what(t['entry'])} | {t['entry']['time_span']} | {t['entry']['match']} | {t['variant']} | {t['m']:+.3f} | "
                 + ("none" if t["ends"] is None else f"{t['ends'][0]:+.3f} to {t['ends'][1]:+.3f}") + " | " + ("none" if t["se"] is None else f"{t['se']:.3f}") + f" | {t['ref']['d']:+.3f} | " + ("not calculated" if t["distance"] is None else f"{t['distance']:+.2f}") + " |")
    L += ["", "## 2. The curves", "",
          "tau = how unsure the start value is. \"1\" = the standard error of the table above (a lower bound: it leaves out that the other trial had another programme, other people and another time span); \"2\" = twice that (arbitrary, to show how the numbers move). Each curve: centre, spread.", "",
          "| # | Source | Variant | tau, in standard errors | Weight w | Start value alone (baseline 3) | Weighted guess | Baseline 1 | Baseline 2 |", "|---|---|---|---|---|---|---|---|---|"]
    for line in lines:
        t = line["t"]
        st = sr.stories(t["ref"]["d"], t["ref"]["s"])
        L.append(f"| {t['entry']['row']} | {what(t['entry'])} | {t['variant']} | {line['factor']:g} | {line['w']:.4f} | {line[ALONE][0]:+.3f}, {line[ALONE][1]:.3f} | {line[WEIGHTED][0]:+.3f}, {line[WEIGHTED][1]:.3f} | 0, {st['no effect'][1]:.3f} | {st['effect'][0]:+.3f}, {st['effect'][1]:.3f} |")
    L += ["", "## 3. Average gaps", "",
          "Gap = score of the curve minus score of the baseline. Each cell holds three cases of what is true: \"no effect\" / \"effect\" / the curve itself. Exact formulas.", "",
          "| # | Source | Variant | tau | Curve | Against baseline 1 | Against baseline 2 |", "|---|---|---|---|---|---|---|"]
    for line in lines:
        t = line["t"]
        for name in (ALONE, WEIGHTED):
            L.append(f"| {t['entry']['row']} | {what(t['entry'])} | {t['variant']} | {line['factor']:g} | {name} | " + " | ".join(" / ".join(f"{line[f'gaps {name}'][(number_, case)]:+.4f}" for case in CASES) for number_, _ in BASELINES) + " |")
    L += ["", "All numbers with six decimals: `start_values.csv`. Checks: `start_values_from_other_trials output.txt`, part 4."]
    (HERE / "Start values from other trials.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    print(f"checks | total={len(RESULTS)} passed={sum(RESULTS)} failed={len(RESULTS) - sum(RESULTS)}")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
