"""Bars for a model that predicts each PERSON's value: the same prediction for everyone, and one prediction per study group (2026-11-21).

Ordered by the student (decision record, entry 152). The AI had named these two bars in entry 151 for the two methods
the student plans (W6 notes, cells 25 and 26): a method that fits one normal curve per study group to the persons'
values, and a neural network whose error is the root mean squared error (RMSE). Neither method exists yet, and how
they will be scored is the student's decision. What "per person" means below (squared error; a normal curve per
person; 5 folds; the weights) was chosen by the AI to fill that gap. Not part of the analysis pipeline: this script
imports the pipeline's functions and changes nothing there.

The bars (in the student's W4 notes, cell 8: "predict the same outcome for the entire dataset"):
    bar "everyone"                 every person gets the average of all persons; the offer is ignored
    bar "own group"                every person gets the average of the person's own study group (lever or control)
    bar "list size"                Oregon only: the average of everyone whose household has the same number of names
                                   on the lottery list; the offer is ignored
    bar "own group and list size"  Oregon only: the average of the person's study group among households with the
                                   same number of names on the lottery list (the adopted comparison is made inside
                                   each such size). What the offer adds is this bar against the bar "list size",
                                   not against the bar "everyone": people from one-name and two-name households
                                   differ in their values whether or not they were drawn.
A model whose only input is the offer can give two predictions at most, one per group; among such models the bar
"own group" has the smallest squared error on the rows it was fitted on.

For each of the twelve outcomes, on the persons the adopted comparison uses and with its weights (the tables of
band_yardsticks):
    RMSE    square root of the weighted average squared distance between the value and the prediction
    score   weighted average, per person, of log10 of the height of a normal curve at the person's value; the curve
            has the bar's prediction as its centre and, as its spread, the spread of the values around that prediction
            among the persons the bar was fitted on (bar "own group": one spread per group, as in the W6 notes, cell 25)
Both are given twice: "fitted and scored on the same persons", and "5 folds". In the 5 folds the units (Illinois:
persons; Oregon: households) are dealt into FOLDS parts by a seeded shuffle; each part is predicted from the other
four, so every person is predicted by averages that were calculated without that person's household. The second is
the fairer bar for a model that is judged on persons it has not seen. Eight outcomes are yes-or-no (0 or 100); the
normal curve is used for them too, because the W6 notes describe it for every metric.

Reads the training copies of the Illinois and Oregon studies only, through the pipeline's functions. No test copy is
read. Prints group summaries only. Seeded: a rerun gives the same numbers. Memory: one table of at most some ten
thousand rows at a time.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import pipeline_access as pa   # puts the pipeline's folders on the import path; writes nothing
import adopted_jobs as aj
import band_yardsticks as by
import numpy as np

import health_data as hd
import score_rule as sr

FOLDS = 5
PURPOSE = "baselines 2026-11-21, per-person bars, folds"
EVERYONE, OWN_GROUP, LIST_SIZE, GROUP_AND_SIZE = "everyone", "own group", "list size", "own group and list size"
RESULTS = []


def f(x: float, digits: int = 3) -> str:
    """A number with a fixed count of decimals. Pure."""
    return f"{x:.{digits}f}"


def report(ok: bool, test: str, claim: str, numbers: str) -> None:
    RESULTS.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'} | {test} | {claim} | {numbers}", flush=True)


def log10_height_many(x: np.ndarray, centre: np.ndarray, spread: np.ndarray) -> np.ndarray:
    """score_rule.log10_height for many values at once. Pure."""
    return -np.log10(spread * math.sqrt(2.0 * math.pi)) - ((x - centre) / spread) ** 2 / (2.0 * sr.LN10)


def fit(y: np.ndarray, w: np.ndarray, key: np.ndarray) -> dict:
    """{key value: (weighted average, spread around it)} of the persons given. Pure."""
    out = {}
    for k in np.unique(key):
        m = key == k
        centre = by.wavg(y[m], w[m])
        out[int(k)] = (centre, math.sqrt(float((w[m] * (y[m] - centre) ** 2).sum() / w[m].sum())))
    return out


def sums(y: np.ndarray, w: np.ndarray, key: np.ndarray, fitted: dict) -> tuple[float, float, float]:
    """(sum of weights, sum of weight x squared error, sum of weight x score) of the persons given, predicted by `fitted`. Pure."""
    centre = np.array([fitted[int(k)][0] for k in key])
    spread = np.array([fitted[int(k)][1] for k in key])
    return float(w.sum()), float((w * (y - centre) ** 2).sum()), float((w * log10_height_many(y, centre, spread)).sum())


def bar(y: np.ndarray, w: np.ndarray, key: np.ndarray, fold: np.ndarray) -> dict:
    """RMSE and score of one bar: fitted and scored on the same persons, and by FOLDS folds. Pure."""
    sw, se, ss = sums(y, w, key, fit(y, w, key))
    out = {"rmse same": math.sqrt(se / sw), "score same": ss / sw}
    tw = te = ts = 0.0
    for k in range(FOLDS):
        held = fold == k
        a, b, c = sums(y[held], w[held], key[held], fit(y[~held], w[~held], key[~held]))
        tw, te, ts = tw + a, te + b, ts + c
    out["rmse folds"], out["score folds"] = math.sqrt(te / tw), ts / tw
    return out


def folds_of(units: np.ndarray, purpose: str) -> np.ndarray:
    """The fold (0 to FOLDS - 1) of each row: the distinct units, sorted, are shuffled by a seeded generator and dealt out in turn."""
    distinct = np.unique(units)
    order = hd.analysis_rng(purpose).permutation(len(distinct))
    fold_of_unit = np.empty(len(distinct), dtype="int64")
    fold_of_unit[order] = np.arange(len(distinct)) % FOLDS
    return fold_of_unit[np.searchsorted(distinct, units)]


def main() -> int:
    labels = {r["row"]: (r["outcome"], r["unit"]) for r in pa.reference_rows()}
    jobs = {job["row"]: job for job in aj.jobs()}
    tables = {**by.illinois_tables(), **by.oregon_tables()}
    same_rows = sum(by.same_rows(tables[row], jobs[row]) for row in jobs)

    print("=== 1 the bars per outcome, on the persons the adopted comparison uses, with its weights")
    print("row | outcome | unit | persons | units dealt into folds | bar | predictions the bar holds | RMSE, fitted and scored on the same persons | RMSE, 5 folds | score per person, fitted and scored on the same persons | score per person, 5 folds")
    found = {}
    for row in sorted(tables):
        t = tables[row]
        y, w, g = t.y.to_numpy(dtype="float64"), t.w.to_numpy(dtype="float64"), t.g.to_numpy(dtype="int64")
        units = t.household.to_numpy() if row >= 7 else np.arange(len(t))
        fold = folds_of(units, f"{PURPOSE}, row {row}")
        keys = {EVERYONE: np.zeros(len(t), dtype="int64"), OWN_GROUP: g}
        if row >= 7:
            keys[LIST_SIZE] = t["size"].to_numpy(dtype="int64")
            keys[GROUP_AND_SIZE] = g * 10 + t["size"].to_numpy(dtype="int64")
        found[row] = {"persons": len(t), "units": len(np.unique(units)), "share": by.wavg(g.astype("float64"), w),
                      "plain difference": by.wavg(y[g == 1], w[g == 1]) - by.wavg(y[g == 0], w[g == 0]), "bars": {name: bar(y, w, key, fold) for name, key in keys.items()},
                      "predictions": {name: len(np.unique(key)) for name, key in keys.items()}, "spread of folder 23": by.wsd(t.y, t.w)}
        for name, b in found[row]["bars"].items():
            print(row, "|", labels[row][0], "|", labels[row][1], "|", len(t), "|", found[row]["units"], "|", name, "|", found[row]["predictions"][name], "|", f(b["rmse same"], 4), "|", f(b["rmse folds"], 4), "|", f(b["score same"], 5), "|", f(b["score folds"], 5))

    print("=== 2 the bar \"own group\" against the bar \"everyone\"; for Oregon also the bar \"own group and list size\" against the bar \"list size\"")
    print("row | outcome | plain difference of the two group averages on these persons (weights as in the comparison; not the adopted difference for rows 3 to 12) | RMSE own group minus RMSE everyone, as percent of RMSE everyone: same persons | 5 folds | score own group minus score everyone, per person: same persons | 5 folds | Oregon, own group and list size against list size, 5 folds: RMSE percent | score per person")
    for row in sorted(found):
        b = found[row]["bars"]
        e, o = b[EVERYONE], b[OWN_GROUP]
        extra = "not applicable | not applicable"
        if GROUP_AND_SIZE in b:
            s_, l_ = b[GROUP_AND_SIZE], b[LIST_SIZE]
            extra = f"{f(100 * (s_['rmse folds'] - l_['rmse folds']) / l_['rmse folds'], 4)} | {f(s_['score folds'] - l_['score folds'], 6)}"
        print(row, "|", labels[row][0], "|", f(found[row]["plain difference"]), "|", f(100 * (o["rmse same"] - e["rmse same"]) / e["rmse same"], 4), "|", f(100 * (o["rmse folds"] - e["rmse folds"]) / e["rmse folds"], 4), "|",
              f(o["score same"] - e["score same"], 6), "|", f(o["score folds"] - e["score folds"], 6), "|", extra)

    print("=== 3 checks")
    report(same_rows == 12, "P1", "each table holds the persons of the adopted comparison: same number of persons, same sum of weights, same sum of weight x value (band_yardsticks.same_rows)", f"outcomes={same_rows} of 12")
    worst = max(abs(found[row]["bars"][EVERYONE]["rmse same"] - found[row]["spread of folder 23"]) for row in found)
    saved = {}
    for text in pa.section(pa.saved_output("23 Band yardsticks", "band_yardsticks output.txt"), "=== 1 "):
        parts = [p.strip() for p in text.split("|")]
        if parts[0].isdigit():
            saved[int(parts[0])] = parts[6]
    printed = sum(saved.get(row) == f(found[row]["bars"][EVERYONE]["rmse same"], 2) for row in found)
    report(worst < 1e-9 and printed == 12, "P2", "the RMSE of the bar everyone, on the same persons, is the spread between people of folder 23 (band_yardsticks.wsd), and equals its saved output to 2 decimals", f"largest difference={worst:.1e} outcomes equal to the saved output={printed} of 12")
    worst = 0.0
    for row in found:
        b, p = found[row]["bars"], found[row]["share"]
        worst = max(worst, abs(b[EVERYONE]["rmse same"] ** 2 - b[OWN_GROUP]["rmse same"] ** 2 - p * (1.0 - p) * found[row]["plain difference"] ** 2) / b[EVERYONE]["rmse same"] ** 2)
    report(worst < 1e-12, "P3", "squared RMSE everyone - squared RMSE own group = share x (1 - share) x (plain difference)^2, with the lever group's share of the summed weights", f"outcomes=12 largest difference as a fraction of the squared RMSE={worst:.1e}")
    never_worse = sum(found[row]["bars"][OWN_GROUP]["rmse same"] <= found[row]["bars"][EVERYONE]["rmse same"] for row in found)
    report(never_worse == 12, "P4", "on the persons it was fitted on, the bar own group never has a larger RMSE than the bar everyone", f"outcomes={never_worse} of 12")
    points = np.linspace(-3.0, 140.0, 40)
    worst = max(abs(float(log10_height_many(np.array([p]), np.array([c]), np.array([sp]))[0]) - sr.log10_height(float(p), c, sp)) for p in points for c, sp in ((0.0, 1.0), (50.0, 48.0), (120.0, 16.0)))
    report(worst < 1e-12, "P5", "the score for many values at once equals score_rule.log10_height", f"points={len(points) * 3} largest difference={worst:.1e}")

    L = ["# Bars for a per-person model: the same prediction for everyone, and one prediction per study group", "",
         "Made by `per_person_bars.py` on 2026-11-21 on the training copies, on the persons each adopted comparison uses and with its weights. No test copy was read. These bars are for the two methods the student plans (W6 notes, cells 25 and 26); neither method exists yet, and the definitions below are the AI's gap-fills. Nothing here is a result of the project.", "",
         "RMSE: square root of the weighted average squared distance between a person's value and the prediction. \"5 folds\": each fifth of the units is predicted from the other four fifths. The last three columns set the bar \"own group\" against the bar \"everyone\": below zero in an RMSE column, or above zero in the score column, means that the group averages predict better.", "",
         "| # | Outcome | Unit | Persons | RMSE, everyone (5 folds) | RMSE, own group (5 folds) | RMSE, own group minus everyone, percent (5 folds) | The same, fitted and scored on the same persons | Score per person, own group minus everyone (5 folds) |", "|---|---|---|---|---|---|---|---|---|"]
    for row in sorted(found):
        e, o = found[row]["bars"][EVERYONE], found[row]["bars"][OWN_GROUP]
        L.append(f"| {row} | {labels[row][0]} | {labels[row][1]} | {found[row]['persons']:,} | {e['rmse folds']:.4f} | {o['rmse folds']:.4f} | {100 * (o['rmse folds'] - e['rmse folds']) / e['rmse folds']:+.4f} | "
                 f"{100 * (o['rmse same'] - e['rmse same']) / e['rmse same']:+.4f} | {o['score folds'] - e['score folds']:+.6f} |")
    L += ["", "Oregon, inside each number of names on the lottery list, as the adopted comparison is made (5 folds). The bar \"list size\" ignores the offer; the bar \"own group and list size\" adds it:", "",
          "| # | Outcome | RMSE, list size | RMSE, own group and list size | Difference, percent | Score per person, difference |", "|---|---|---|---|---|---|"]
    for row in sorted(found):
        if GROUP_AND_SIZE in found[row]["bars"]:
            l_, s_ = found[row]["bars"][LIST_SIZE], found[row]["bars"][GROUP_AND_SIZE]
            L.append(f"| {row} | {labels[row][0]} | {l_['rmse folds']:.4f} | {s_['rmse folds']:.4f} | {100 * (s_['rmse folds'] - l_['rmse folds']) / l_['rmse folds']:+.4f} | {s_['score folds'] - l_['score folds']:+.6f} |")
    (HERE / "Per-person bars.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    print(f"checks | total={len(RESULTS)} passed={sum(RESULTS)} failed={len(RESULTS) - sum(RESULTS)}")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
