"""Oregon: what the calculation gives when it is done the way standard statistics software does it (2026-11-19).

Why: the provider's guide says that every analysis must control for the number of household members on the lottery
list, "using indicator variables or another approach", must treat a household as one unit when standard errors are
calculated, and uses the survey weights. The project's adopted version meets these three points in its own way: it
compares drawn and not-drawn people inside each household size, combines the sizes by their share of the summed
weights, and takes standard errors from 2,000 redraws of households. Someone who repeats the work with standard
software will more likely fit one weighted line with indicator variables. This script calculates that version, so
that the two can be laid side by side. It is a comparison, not a change of the adopted method.

The standard-software version, for each of the six Oregon outcomes, on the same rows:
    outcome = start + change x drawn + a x (two on the list), fitted by least squares
    with the weight weight_total_inp; "change" is reported. Its standard error lets the people of one household be
    alike ("clustered by household"): the usual sandwich formula with the small-sample factor
    G/(G-1) x (N-1)/(N-K), for G households, N persons and K = 3 fitted numbers.
Households with three names on the list are left out, as in the adopted version since 2026-11-20 (student, decision
record, entry 138). Until then both versions included them, and the line had a third indicator.
Training copies only, through health_data; no test copy is read. No random number is used.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np
import pandas as pd

import adopted_jobs as aj
import chance_check as cc

OUTCOMES = ((7, "bp_sar_inp", False), (8, "high_bp", True), (9, "tot_med_spend_other_inp", False), (10, "any_oop_spending_inp", True), (11, "needmet_med_inp", True), (12, "chl_chk_inp", True))


def weighted_line(y: np.ndarray, X: np.ndarray, w: np.ndarray, cluster: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Weighted least squares with a standard error clustered by the given labels. Returns (fitted numbers, their standard errors). Pure."""
    bread = np.linalg.inv(X.T @ (X * w[:, None]))
    coef = bread @ (X.T @ (w * y))
    scores = pd.DataFrame(X * (w * (y - X @ coef))[:, None]).groupby(cluster).sum().to_numpy()   # one line per household
    groups, n, k = len(scores), len(y), X.shape[1]
    cov = bread @ (scores.T @ scores) @ bread * (groups / (groups - 1)) * ((n - 1) / (n - k))
    return coef, np.sqrt(np.diag(cov))


def main() -> None:
    adopted = {job["row"]: (aj.difference(job), float(aj.redraws(job).std(ddof=1))) for job in aj.jobs() if job["row"] >= 7}
    inp = cc.oregon_table()
    print("row | outcome | adopted: difference | standard error | one weighted line with indicator variables: change | standard error clustered by household | persons | households | gap between the two differences, in adopted standard errors | second standard error as percent of the first")
    for row, col, is_yes_no in OUTCOMES:
        v = cc.yes_no(inp[col]) if is_yes_no else inp[col].astype("float64")
        w = inp.weight_total_inp.astype("float64")
        keep = v.notna() & w.notna() & ~inp.numhh_list.isin(aj.EXCLUDED_HOUSEHOLD_SIZES)
        k = inp[keep]
        sizes = sorted(k.numhh_list.unique())   # one indicator for every household size but the smallest
        X = np.column_stack([np.ones(len(k)), k.treatment.to_numpy(dtype="float64")] + [(k.numhh_list == size).to_numpy(dtype="float64") for size in sizes[1:]])
        coef, se = weighted_line(v[keep].to_numpy(), X, w[keep].to_numpy(), k.household_id.to_numpy())
        d, s = adopted[row]
        print(row, "|", col, "|", round(d, 2), "|", round(s, 3), "|", round(float(coef[1]), 2), "|", round(float(se[1]), 3), "|", len(k), "|", int(k.household_id.nunique()), "|",
              round((float(coef[1]) - d) / s, 2), "|", round(100 * float(se[1]) / s))


if __name__ == "__main__":
    main()
