"""Audit of the AI's own method, asked for by the student before confirming it (2026-11-19).

Each part tests one assumption the AI made, on the training copies (through health_data; no test copy is read).
    1. Illinois: do the strata used for the random assignment change the differences or their standard errors?
    2. Illinois yes-or-no outcomes: does "one straight line" give the same answer as comparing people who had
       the same earlier answer?
    3. Illinois spending: how much do a separate slope per group, and a cap on extreme values, change the result?
    4. Illinois blood pressure: only people who came to the 2017 screening have a value, and the eligible came more
       often. How far could that alone move the difference? (bounds by trimming)
    5. Illinois smoking: did answering the 2017 survey depend on the group and on smoking before?
    6. Oregon: does the tiny three-person household cell matter?
    7. How large a difference could these data show at all?
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent.parent / "Data pipeline"))
sys.path.insert(0, str(HERE.parent / "11 Chance check"))
sys.path.insert(0, str(HERE.parent / "18 Illinois revisions from the paper"))
import numpy as np
import pandas as pd

import chance_check as cc
import health_data as hd
import illinois_revisions as ir

REDRAWS, BATCH = 2000, 100
SHARE_TOOK_PART, SHARE_GAINED_COVERAGE = 0.562, 0.238   # training copies: first-year questionnaire completed; ever on Medicaid, drawn minus not drawn


def fixed_effects_fit(y, t, strata, x=None, w=None) -> tuple[float, float, int, int]:
    """Change for the eligible with one constant per stratum (and optionally the earlier value), by weighted least
    squares, with a standard error that lets each person have their own noise. Returns (change, standard error,
    strata, smallest stratum). Pure."""
    d = pd.DataFrame({"y": y, "t": t, "s": strata, "w": 1.0 if w is None else w})
    cols = ["y", "t"]
    if x is not None:
        d["x"] = x
        cols.append("x")
    d = d.dropna()
    for c in cols:   # subtract each stratum's weighted average
        d[c] = d[c] - (d[c] * d.w).groupby(d.s).transform("sum") / d.w.groupby(d.s).transform("sum")
    X = d[cols[1:]].to_numpy()
    wv, yv = d.w.to_numpy(), d.y.to_numpy()
    bread = np.linalg.inv(X.T @ (X * wv[:, None]))
    coef = bread @ (X.T @ (wv * yv))
    e = yv - X @ coef
    meat = (X * (wv * e)[:, None]).T @ (X * (wv * e)[:, None])
    k = d.s.nunique() + X.shape[1]
    cov = bread @ meat @ bread * len(d) / (len(d) - k)
    return float(coef[0]), float(math.sqrt(cov[0, 0])), int(d.s.nunique()), int(d.s.value_counts().min())


def boot(groups: dict, estimator, purpose: str) -> np.ndarray:
    """REDRAWS redrawn values of estimator(groups, idx); rows redrawn inside each group. Fixed by the purpose text."""
    rng = hd.analysis_rng(purpose)
    out = []
    for _ in range(REDRAWS // BATCH):
        idx = {g: rng.integers(0, len(groups[g][0]), size=(BATCH, len(groups[g][0]))) for g in (1, 0)}
        out.append(estimator(groups, idx))
    return np.concatenate(out)


def same_earlier_answer(groups: dict, idx: dict | None):
    """Difference among people with the same earlier yes-or-no answer, combined by how common each answer is. Pure."""
    parts = {}
    for g in (1, 0):
        y, x, _ = groups[g]
        if idx is not None:
            y, x = y[idx[g]], x[idx[g]]
        yes = (x > 50).astype("float64")
        ax = None if idx is None else 1
        parts[g] = (yes.sum(axis=ax), (y * yes).sum(axis=ax), (1 - yes).sum(axis=ax), (y * (1 - yes)).sum(axis=ax))
    share_yes = (parts[1][0] + parts[0][0]) / (parts[1][0] + parts[0][0] + parts[1][2] + parts[0][2])
    d_yes = parts[1][1] / parts[1][0] - parts[0][1] / parts[0][0]
    d_no = parts[1][3] / parts[1][2] - parts[0][3] / parts[0][2]
    return share_yes * d_yes + (1 - share_yes) * d_no


def separate_slopes(groups: dict, idx: dict | None):
    """Each group's later average moved to the overall earlier average with that group's own slope; then the difference. Pure."""
    s = {g: ir.sums(*groups[g], None if idx is None else idx[g]) for g in (1, 0)}
    xbar = (s[1][1] + s[0][1]) / (s[1][0] + s[0][0])
    m = {}
    for g in (1, 0):
        sw, swx, swy, swxx, swxy = s[g]
        slope = (swxy - swx * swy / sw) / (swxx - swx ** 2 / sw)
        m[g] = swy / sw - slope * (swx / sw - xbar)
    return m[1] - m[0]


def one_slope(groups: dict, idx: dict | None):
    return ir.differences(groups, idx)[1]


jobs = {row: (label, groups) for row, label, groups in ir.adjusted_jobs()}
bio = hd.load_training("illinois_wellness", "biometrics.csv")
claims = hd.load_training("illinois_wellness", "claims.csv")
surv = hd.load_training("illinois_wellness", "online_surveys.csv")

# ------------------------------------------------------------------ 1
print("=== 1 Illinois: with one constant per assignment stratum, against the adopted version")
print("row | outcome | adopted difference | adopted standard error | with strata: difference | standard error | strata | smallest stratum, rows")
adopted = {}
for row, label, version, cells, _, _ in cc.build_jobs():
    if row in (1, 2) and version == "plain":
        adopted[row] = (float(cc.combined(cells, None)), float(cc.redraw(cells, f"chance check 2026-11-19, row {row}, plain").std(ddof=1)))
for row, (label, groups) in jobs.items():
    adopted[row] = (float(one_slope(groups, None)), float(ir.redraw_both(groups, row)[1].std(ddof=1)))
spec = [(1, "Systolic blood pressure, mm Hg", bio, "systolic_2017", None, None, "Strata_biometrics", False),
        (2, "High blood pressure, points", bio, "high_bp_2017", None, None, "Strata_biometrics", True),
        (3, "Monthly spending, dollars", claims, "spend_0816_0717", "spend_0715_0716", "covg_0816_0717", "Strata_claims", False),
        (4, "Any spending, points", claims, "nonzero_spend_0816_0717", "nonzero_spend_0715_0716", None, "Strata_claims", True),
        (5, "Any primary-care visit, points", claims, "pcp_any_visits_0816_0717", "pcp_any_visits_1015_0716", None, "Strata_claims", True)]
for row, label, table, ycol, xcol, wcol, scol, yn in spec:
    y = cc.yes_no(table[ycol]) if yn else table[ycol].astype("float64")
    x = None if xcol is None else (cc.yes_no(table[xcol]) if yn else table[xcol].astype("float64"))
    w = None if wcol is None else table[wcol].astype("float64")
    est, se, n_strata, smallest = fixed_effects_fit(y, table.treat.astype("float64"), table[scol], x, w)
    print(row, "|", label, "|", round(adopted[row][0], 2), "|", round(adopted[row][1], 3), "|", round(est, 2), "|", round(se, 3), "|", n_strata, "|", smallest)
print("the survey file has no stratum number, so row 6 cannot be checked this way")

# ------------------------------------------------------------------ 2
print("=== 2 Illinois yes-or-no outcomes: one straight line against comparing people with the same earlier answer")
print("row | outcome | one line: difference, standard error | same earlier answer: difference, standard error")
for row in (4, 5, 6):
    label, groups = jobs[row]
    r = boot(groups, same_earlier_answer, f"method audit 2026-11-19, same earlier answer, row {row}")
    print(row, "|", label, "|", round(adopted[row][0], 2), round(adopted[row][1], 3), "|", round(float(same_earlier_answer(groups, None)), 2), round(float(r.std(ddof=1)), 3))

# ------------------------------------------------------------------ 3
print("=== 3 Illinois monthly spending: other ways of adjusting")
label, groups = jobs[3]
print("one slope (adopted) | difference", round(adopted[3][0], 2), "| standard error", round(adopted[3][1], 2))
r = boot(groups, separate_slopes, "method audit 2026-11-19, separate slopes, row 3")
print("a slope for each group | difference", round(float(separate_slopes(groups, None)), 2), "| standard error", round(float(r.std(ddof=1)), 2))
later = np.concatenate([groups[1][0], groups[0][0]]); earlier = np.concatenate([groups[1][1], groups[0][1]]); wall = np.concatenate([groups[1][2], groups[0][2]])
cap_later, cap_earlier = float(np.percentile(later, 99)), float(np.percentile(earlier, 99))
capped = {g: (np.minimum(groups[g][0], cap_later), np.minimum(groups[g][1], cap_earlier), groups[g][2]) for g in (1, 0)}
r = boot(capped, one_slope, "method audit 2026-11-19, capped, row 3")
print("one slope, values capped at the 99th percentile | caps: later", round(cap_later), "earlier", round(cap_earlier), "| difference", round(float(one_slope(capped, None)), 2), "| standard error", round(float(r.std(ddof=1)), 2))
top = later >= cap_later
print("people at or above the later cap", int(top.sum()), "of", len(later), "| their share of all later dollars, percent", round(100 * float((wall * later)[top].sum() / (wall * later).sum()), 1),
      "| eligible among them", int((groups[1][0] >= cap_later).sum()), "| control among them", int((groups[0][0] >= cap_later).sum()))

# ------------------------------------------------------------------ 4
print("=== 4 Illinois blood pressure: bounds if the extra attendance of the eligible were selective")
att = {g: (int(bio.loc[bio.treat == g, "systolic_2017"].notna().sum()), int((bio.treat == g).sum())) for g in (1, 0)}
p1, p0 = att[1][0] / att[1][1], att[0][0] / att[0][1]
q = (p1 - p0) / p1
print("came to the 2017 screening | eligible", att[1], round(100 * p1, 1), "percent | control", att[0], round(100 * p0, 1), "percent | share of eligible attendees to trim, percent", round(100 * q, 1))
for row, col, yn in ((1, "systolic_2017", False), (2, "high_bp_2017", True)):
    v = cc.yes_no(bio[col]) if yn else bio[col].astype("float64")
    e = np.sort(v[(bio.treat == 1) & v.notna()].to_numpy()); c = v[(bio.treat == 0) & v.notna()].to_numpy()
    k = int(round(q * len(e)))
    print("row", row, "| plain difference", round(float(e.mean() - c.mean()), 2), "| if the extra attendees had the highest values", round(float(e[:len(e) - k].mean() - c.mean()), 2),
          "| if they had the lowest values", round(float(e[k:].mean() - c.mean()), 2), "| rows trimmed", k)

# ------------------------------------------------------------------ 5
print("=== 5 Illinois smoking: who answered the 2017 survey")
s = surv[surv.cursmk_0716.notna()]
print("group | smoked before | rows | answered in 2017, percent")
for g, name in ((1, "eligible"), (0, "control")):
    for b, bname in ((1, "yes"), (0, "no")):
        k = s[(s.treat == g) & (s.cursmk_0716 == b)]
        print(name, "|", bname, "|", len(k), "|", round(100 * float(k.cursmk_0717.notna().mean()), 1))
for g, name in ((1, "eligible"), (0, "control")):
    k = s[s.treat == g]
    print(name, "| smoked before, all rows, percent", round(100 * float(k.cursmk_0716.mean()), 2), "| among those who answered in 2017", round(100 * float(k.loc[k.cursmk_0717.notna(), "cursmk_0716"].mean()), 2))

# ------------------------------------------------------------------ 6
print("=== 6 Oregon: three-person households joined with two-person households")
inp = cc.oregon_table()
size = inp.numhh_list.where(inp.numhh_list < 3, 2)
print("row | outcome | adopted (three cells) | joined (two cells) | standard error joined")
for row, label, col, yn in ((7, "Systolic blood pressure, mm Hg", "bp_sar_inp", False), (8, "High blood pressure, points", "high_bp", True), (9, "Out-of-pocket spending, dollars a year", "tot_med_spend_other_inp", False),
                            (10, "Any out-of-pocket spending, points", "any_oop_spending_inp", True), (11, "Got all needed care, points", "needmet_med_inp", True), (12, "Cholesterol checked, points", "chl_chk_inp", True)):
    v = cc.yes_no(inp[col]) if yn else inp[col].astype("float64")
    w = inp.weight_total_inp.astype("float64")
    keep = v.notna() & w.notna()
    k = inp[keep]
    three = [cc.cell(v[keep][k.numhh_list == z], w[keep][k.numhh_list == z], k.treatment[k.numhh_list == z], k.household_id[k.numhh_list == z]) for z in sorted(k.numhh_list.unique())]
    two = [cc.cell(v[keep][size[keep] == z], w[keep][size[keep] == z], k.treatment[size[keep] == z], k.household_id[size[keep] == z]) for z in (1, 2)]
    r = cc.redraw(two, f"method audit 2026-11-19, joined sizes, row {row}")
    print(row, "|", label, "|", round(float(cc.combined(three, None)), 2), "|", round(float(cc.combined(two, None)), 2), "|", round(float(r.std(ddof=1)), 3))

# ------------------------------------------------------------------ 7
print("=== 7 smallest true difference these data would usually show (2.8 standard errors: found 4 times in 5 at the 1.96 level)")
print("row | in the training copy | in a test set a quarter of the size | per person who took part or gained coverage, training copy")
ses = dict(adopted)
for row, label, version, cells, _, _ in cc.build_jobs():
    if row >= 7 and version == "weighted, within household size":
        ses[row] = (float(cc.combined(cells, None)), float(cc.redraw(cells, f"chance check 2026-11-19, row {row}, {version}").std(ddof=1)))
for row in range(1, 13):
    se = ses[row][1]
    divisor = SHARE_TOOK_PART if row <= 6 else SHARE_GAINED_COVERAGE
    print(row, "|", round(2.8 * se, 2), "|", round(2.8 * 2 * se, 2), "|", round(2.8 * se / divisor, 2))
