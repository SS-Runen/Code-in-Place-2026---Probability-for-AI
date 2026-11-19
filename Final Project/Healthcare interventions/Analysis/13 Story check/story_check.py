"""Checks of the student's story of 2026-11-19: "the difference between the groups is normally distributed".

Training copies only, through health_data. Three parts:
    A. For each of the twelve differences (versions adopted by the student): the 2,000 redrawn differences of
       the chance check, compared with a normal curve. Standard error = spread of the redrawn differences.
    B. Which curve describes the individual values? Candidates are fitted on four fifths of the rows and scored
       on the fifth held back, in turn (five parts, seeded). All study groups together; nothing is split by group.
    C. Is there a continuous measure of the lever? Oregon months of Medicaid, by lottery group.
The redraws use the same seeded source and purposes as the chance check, so they are the same redraws.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent.parent / "Data pipeline"))
sys.path.insert(0, str(HERE.parent / "11 Chance check"))
import numpy as np
import pandas as pd
from scipy.stats import expon, kurtosis, lognorm, norm, skew

import chance_check as cc
import health_data as hd

LN10 = math.log(10)
ADOPTED = {"Illinois": ("plain", "weighted by months of coverage"), "Oregon": ("weighted, within household size",)}
PARTS = 5

# ------------------------------------------------------------------ A
print("=== A the twelve differences against a normal curve (training copies, adopted versions)")
print("row | outcome | difference | standard error | difference in standard errors | skew | extra tail weight | redraws within 1.96 standard errors, percent | 95 percent range by counting | by the normal curve")
for row, label, version, cells, _, _ in cc.build_jobs():
    if version not in ADOPTED[label.split()[0]]:
        continue
    point = float(cc.combined(cells, None))
    r = cc.redraw(cells, f"chance check 2026-11-19, row {row}, {version}")
    se = float(r.std(ddof=1))
    lo, hi = np.percentile(r, [2.5, 97.5])
    inside = 100 * float((np.abs(r - r.mean()) <= 1.96 * se).mean())
    print(row, "|", label, "|", round(point, 2), "|", round(se, 3), "|", round(point / se, 2), "|", round(float(skew(r)), 2), "|", round(float(kurtosis(r)), 2), "|", round(inside, 1),
          "|", round(float(lo), 2), "to", round(float(hi), 2), "|", round(point - 1.96 * se, 2), "to", round(point + 1.96 * se, 2))
print("standard error of a test set one quarter the size of the training copy, as a multiple of the training one", round(math.sqrt(4), 2),
      "| spread of (test difference minus training difference), same multiple", round(math.sqrt(1 + 4), 3))
print("standard errors needed so that 12 separate checks together give a false alarm 5 percent of the time", round(float(norm.ppf(1 - 0.05 / 24)), 2), "| for one check alone", round(float(norm.ppf(0.975)), 2))


# ------------------------------------------------------------------ B
def held_back_scores(values: np.ndarray, purpose: str) -> dict[str, float]:
    """Average log10 height of each candidate curve at held-back values; each curve is fitted without them. Pure given the purpose."""
    order = hd.analysis_rng(purpose).permutation(len(values))
    part = np.empty(len(values), dtype=int)
    part[order] = np.arange(len(values)) % PARTS
    total = {"normal": 0.0, "log-normal": 0.0, "exponential": 0.0}
    for k in range(PARTS):
        fit, held = values[part != k], values[part == k]
        total["normal"] += float(norm.logpdf(held, fit.mean(), fit.std()).sum())
        logs = np.log(fit)
        total["log-normal"] += float(lognorm.logpdf(held, s=logs.std(), scale=math.exp(logs.mean())).sum())
        total["exponential"] += float(expon.logpdf(held, scale=fit.mean()).sum())
    return {name: t / len(values) / LN10 for name, t in total.items()}


inp = cc.oregon_table()
resp = inp[inp.sample_resp_inp == 1]
bio = hd.load_training("illinois_wellness", "biometrics.csv")
claims = hd.load_training("illinois_wellness", "claims.csv")
sets = [("Oregon systolic blood pressure, mm Hg", resp.bp_sar_inp.dropna().to_numpy(dtype="float64")),
        ("Illinois systolic blood pressure, mm Hg", bio.systolic_2017.dropna().to_numpy(dtype="float64")),
        ("Oregon out-of-pocket spending among those with any, dollars a year", resp.tot_med_spend_other_inp.dropna().to_numpy(dtype="float64")),
        ("Illinois monthly spending among those with any, dollars", claims.spend_0816_0717.dropna().to_numpy(dtype="float64"))]
print("=== B individual values, all groups together: average score per held-back person (log10 of the height of the curve; higher is better)")
print("outcome | rows used | share of all rows at exactly zero, percent | normal | log-normal | exponential | skew of the values")
for label, v in sets:
    zero = 100 * float((v == 0).mean())
    pos = v[v > 0]
    s = held_back_scores(pos, f"story check 2026-11-19, parts for {label}")
    print(label, "|", len(pos), "|", round(zero, 1), "|", round(s["normal"], 4), "|", round(s["log-normal"], 4), "|", round(s["exponential"], 4), "|", round(float(skew(pos)), 2))

# ------------------------------------------------------------------ C
print("=== C a continuous measure of the lever: Oregon, months on Medicaid until the interview (state records)")
sp = hd.load_training("oregon_health_insurance", "oregonhie_stateprograms_vars.csv")[["person_id", "ohp_all_mo_inperson", "ohp_all_ever_inperson"]]
m = resp.merge(sp, on="person_id", how="left", validate="one_to_one")
print("responders", len(m), "| with a months value", int(m.ohp_all_mo_inperson.notna().sum()), "| smallest and largest months", float(m.ohp_all_mo_inperson.min()), float(m.ohp_all_mo_inperson.max()))
for label, col, scale in (("months on Medicaid", "ohp_all_mo_inperson", 1.0), ("ever on Medicaid, percent", "ohp_all_ever_inperson", 100.0)):
    v, w = m[col].astype("float64") * scale, m.weight_total_inp.astype("float64")
    keep = v.notna() & w.notna()
    k = m[keep]
    cells = [cc.cell(v[keep][k.numhh_list == s], w[keep][k.numhh_list == s], k.treatment[k.numhh_list == s], k.household_id[k.numhh_list == s]) for s in sorted(k.numhh_list.unique())]
    point = float(cc.combined(cells, None))
    r = cc.redraw(cells, f"story check 2026-11-19, {label}")
    d, c = k[k.treatment == 1], k[k.treatment == 0]
    avg = lambda t: float((v[t.index] * w[t.index]).sum() / w[t.index].sum())
    print(label, "| drawn, weighted average", round(avg(d), 2), "| not drawn", round(avg(c), 2), "| difference, weighted within household size", round(point, 2),
          "| 95 percent of redraws", round(float(np.percentile(r, 2.5)), 2), "to", round(float(np.percentile(r, 97.5)), 2))
