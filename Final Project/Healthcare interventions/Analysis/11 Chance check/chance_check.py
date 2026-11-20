"""How far could chance alone move each of the twelve differences? (ordered by the student, 2026-11-19)

Method (chosen by the AI to fill a gap; the student ordered the check, not the method): redraw the training rows
with replacement REDRAWS times and recalculate the difference each time. Units are redrawn inside their study
group: Illinois rows; Oregon households (a household was drawn or not as a whole), inside each household size.
The random source is health_data.analysis_rng with a named purpose, so every run gives the same numbers.
Memory: redraws are made in batches of BATCH, so at most BATCH x (largest group) index numbers are held at once.
A second view is printed beside it: twice the textbook standard error of a plain difference, from a formula.
No test copy is read.

Since 2026-11-20 oregon_table and build_jobs take the function that loads a copy as a parameter. Its default is
health_data.load_training, so this script and every script that calls them without a loader read the training copies,
as before. The parameter exists so that `28 Program for the test rule/apply_test_rule.py` can run the same calculation
on other rows: on parts of the training copies in its rehearsal, and on a test copy after the student has opened it.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent.parent / "Data pipeline"))
import numpy as np
import pandas as pd

import health_data as hd

REDRAWS, BATCH = 2000, 100
BAND = {1: 5.0, 2: 5.0, 3: 58.30, 4: 5.0, 5: 5.0, 6: 5.0, 7: 5.0, 8: 5.0, 9: 61.32, 10: 5.0, 11: 5.0, 12: 5.0}   # record entries 68 to 83


def combined(cells: list[tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]], idx: list[tuple[np.ndarray, np.ndarray]] | None) -> np.ndarray:
    """Difference (lever minus comparison) combined over cells by each cell's share of the summed weights.

    A cell is (S1, W1, S0, W0): per unit, the sum of weight x value and the sum of weights, for the two groups.
    idx gives redrawn unit numbers per cell and group, shape (redraws, units); None means the data as they are. Pure.
    """
    num = den = 0.0
    for k, (s1, w1, s0, w0) in enumerate(cells):
        if idx is None:
            a, b, c, d = s1.sum(), w1.sum(), s0.sum(), w0.sum()
        else:
            i1, i0 = idx[k]
            a, b, c, d = s1[i1].sum(axis=1), w1[i1].sum(axis=1), s0[i0].sum(axis=1), w0[i0].sum(axis=1)
        num = num + (a / b - c / d) * (b + d)
        den = den + (b + d)
    return num / den


def redraw(cells, purpose: str) -> np.ndarray:
    """REDRAWS recalculated differences, in batches. The generator is fixed by the purpose text."""
    rng = hd.analysis_rng(purpose)
    out = []
    for _ in range(REDRAWS // BATCH):
        idx = [(rng.integers(0, len(c[0]), size=(BATCH, len(c[0]))), rng.integers(0, len(c[2]), size=(BATCH, len(c[2])))) for c in cells]
        out.append(combined(cells, idx))
    return np.concatenate(out)


def cell(v: pd.Series, w: pd.Series, lever: pd.Series, unit: pd.Series | None) -> tuple:
    """One cell from rows: per unit the sums of w*v and w, for lever 1 and 0. Pure."""
    d = pd.DataFrame({"s": v * w, "w": w, "g": lever, "u": unit if unit is not None else np.arange(len(v))})
    parts = []
    for g in (1, 0):
        t = d[d.g == g].groupby("u")[["s", "w"]].sum()
        parts += [t.s.to_numpy(), t.w.to_numpy()]
    return tuple(parts)


def formula_two_se(v: pd.Series, lever: pd.Series) -> float:
    """Twice the textbook standard error of a plain difference of two averages, rows taken as independent. Pure."""
    a, b = v[lever == 1], v[lever == 0]
    return 2 * math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))


def yes_no(s: pd.Series) -> pd.Series:
    """A yes-or-no column as 0 and 100 (some are stored as 0 and 1, two as 0 and 100). Pure."""
    s = s.astype("float64")
    return s if set(s.dropna().unique()) <= {0.0, 100.0} and s.max() == 100.0 else s * 100.0


def oregon_table(load=hd.load_training) -> pd.DataFrame:
    """The Oregon in-person copy with the lottery columns of the descriptive file and the 130/80 flag. load(dataset, name) gives a copy; default: the training copies."""
    desc = load("oregon_health_insurance", "oregonhie_descriptive_vars.csv")[["person_id", "household_id", "treatment", "numhh_list"]]
    inp = load("oregon_health_insurance", "oregonhie_inperson_vars.csv").merge(desc, on="person_id", how="left", validate="one_to_one")
    both = inp.bp_sar_inp.notna() & inp.bp_dar_inp.notna()
    inp["high_bp"] = ((inp.bp_sar_inp >= 130) | (inp.bp_dar_inp >= 80)).astype("float64").where(both)
    return inp


def build_jobs(load=hd.load_training) -> list:
    """The comparisons to run: (row, label, version, cells, plain values, plain lever). load(dataset, name) gives a copy; default: the training copies."""
    jobs = []
    ill = {f: load("illinois_wellness", f) for f in ("biometrics.csv", "claims.csv", "online_surveys.csv")}
    for row, label, f, col, is_yes_no, wcol in ((1, "Illinois systolic blood pressure, mm Hg", "biometrics.csv", "systolic_2017", False, None), (2, "Illinois high blood pressure, points", "biometrics.csv", "high_bp_2017", True, None),
                                                (3, "Illinois monthly spending, dollars", "claims.csv", "spend_0816_0717", False, "covg_0816_0717"), (4, "Illinois any spending, points", "claims.csv", "nonzero_spend_0816_0717", True, None),
                                                (5, "Illinois any primary-care visit, points", "claims.csv", "pcp_any_visits_0816_0717", True, None), (6, "Illinois current smoker, points", "online_surveys.csv", "cursmk_0717", True, None)):
        d = ill[f]
        v = yes_no(d[col]) if is_yes_no else d[col].astype("float64")
        w = d[wcol].astype("float64") if wcol else pd.Series(1.0, index=d.index)
        keep = v.notna() & w.notna()
        jobs.append((row, label, "weighted by months of coverage" if wcol else "plain", [cell(v[keep], w[keep], d.treat[keep], None)], v[keep], d.treat[keep]))

    inp = oregon_table(load)
    for row, label, col, is_yes_no in ((7, "Oregon systolic blood pressure, mm Hg", "bp_sar_inp", False), (8, "Oregon high blood pressure, points", "high_bp", True), (9, "Oregon out-of-pocket spending, dollars a year", "tot_med_spend_other_inp", False),
                                       (10, "Oregon any out-of-pocket spending, points", "any_oop_spending_inp", True), (11, "Oregon got all needed care, points", "needmet_med_inp", True), (12, "Oregon cholesterol checked, points", "chl_chk_inp", True)):
        v = yes_no(inp[col]) if is_yes_no else inp[col].astype("float64")
        w = inp.weight_total_inp.astype("float64")
        keep = v.notna() & w.notna()
        k = inp[keep]
        one = pd.Series(1.0, index=k.index)
        jobs.append((row, label, "plain", [cell(v[keep], one, k.treatment, k.household_id)], v[keep], k.treatment))
        cells = [cell(v[keep][k.numhh_list == s], w[keep][k.numhh_list == s], k.treatment[k.numhh_list == s], k.household_id[k.numhh_list == s]) for s in sorted(k.numhh_list.unique())]
        jobs.append((row, label, "weighted, within household size", cells, None, None))

    return jobs


def main() -> None:
    jobs = build_jobs()
    L = ["# How far chance alone could move each difference", "",
         f"Made by `chance_check.py` on the training copies: {REDRAWS:,} redraws with replacement, seeded. Difference = lever group minus comparison group. No test copy was read.",
         "\"Range\" holds the middle 95% of the redrawn differences. The last three columns are the shares of redraws that fall in each of the student's categories.", "",
         "| # | Outcome | Version | Difference | Range of 95% of redraws | Band | Lower | Same | Higher |", "|---|---|---|---|---|---|---|---|---|"]
    print("row | outcome | version | difference | low 2.5 | high 97.5 | band | percent lower | same | higher | twice the formula standard error (plain versions)")
    for row, label, version, cells, pv, pl in jobs:
        point = float(combined(cells, None))
        r = redraw(cells, f"chance check 2026-11-19, row {row}, {version}")
        lo, hi = np.percentile(r, [2.5, 97.5])
        band = BAND[row]
        shares = [100 * float((r < -band).mean()), 100 * float((np.abs(r) <= band).mean()), 100 * float((r > band).mean())]
        f2 = round(formula_two_se(pv, pl), 2) if version == "plain" else "not calculated"
        print(row, "|", label, "|", version, "|", round(point, 2), "|", round(float(lo), 2), "|", round(float(hi), 2), "|", band, "|", " | ".join(str(round(s, 1)) for s in shares), "|", f2)
        L.append(f"| {row} | {label} | {version} | {point:+.2f} | {lo:+.2f} to {hi:+.2f} | {band:g} | {shares[0]:.1f}% | {shares[1]:.1f}% | {shares[2]:.1f}% |")
    (HERE / "Chance check.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
