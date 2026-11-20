"""Tests of three_name_households.py: its functions on made-up numbers, each against a second way of calculating (2026-11-20).

No data file and no record file of the project is read. The values in T3 and T5 are simulated (seeded, labelled as
simulated, not saved): random numbers, not measurements. The numbers in the other tests are made up for the tests.
Exit status 1 if a test fails.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import three_name_households as tn   # also puts the pipeline folder and the method folders on the import path
import numpy as np
import pandas as pd

import chance_check as cc
import health_data as hd
import oregon_regression_version as orv

RESULTS = []


def report(ok: bool, test: str, claim: str, numbers: str) -> None:
    RESULTS.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'} | {test} | {claim} | {numbers}")


def refuses(call) -> bool:
    """True if the call raises ValueError."""
    try:
        call()
    except ValueError:
        return True
    return False


# T1
got = tn.stratum_parts("treatment=1|numhh_list=3")
report(got == {"treatment": 1, "numhh_list": 3} and tn.stratum_parts("numhh_list=2|treatment=0") == {"numhh_list": 2, "treatment": 0}, "T1", "a stratum text is read into its two numbers, in either order", f"got={got}")

# T2
units = pd.DataFrame({"unit_id": ["a", "b", "c", "d", "e"], "stratum": ["treatment=1|numhh_list=3"] * 3 + ["treatment=0|numhh_list=3", "treatment=0|numhh_list=1"], "split": ["training", "training", "test", "training", "test"]})
rows = pd.DataFrame({"unit_id": ["a", "a", "a", "b", "c", "c", "d"], "stratum": ["treatment=1|numhh_list=3"] * 6 + ["treatment=0|numhh_list=3"], "split": ["training"] * 4 + ["test"] * 2 + ["training"]})
u, r = tn.design_counts(units), tn.design_counts(rows)
ok = u == {(3, 1, "training"): (2, 2), (3, 1, "test"): (1, 1), (3, 0, "training"): (1, 1), (1, 0, "test"): (1, 1)} and r == {(3, 1, "training"): (4, 2), (3, 1, "test"): (2, 1), (3, 0, "training"): (1, 1)}
report(ok and (3, 0, "test") not in r, "T2", "rows and households are counted per household size, lottery result and side; a combination without a row is absent, which the script prints as 0", f"unit table={u} row map={r}")

# T3  (simulated values)
rng = hd.analysis_rng("test of three-name households 2026-11-20, T3 made-up cells")
cell = lambda n1, n0: (rng.normal(50.0, 10.0, n1) * (w1 := rng.uniform(0.5, 2.0, n1)), w1, rng.normal(48.0, 10.0, n0) * (w0 := rng.uniform(0.5, 2.0, n0)), w0)
cells = [cell(40, 35), cell(20, 15), cell(6, 1)]
donors = (cells[1][2], cells[1][3])
got = tn.substituted_differences(cells, 2, donors)
by_loop = np.array([float(cc.combined([cells[0], cells[1], (cells[2][0], cells[2][1], donors[0][h:h + 1], donors[1][h:h + 1])], None)) for h in range(len(donors[0]))])
itself = tn.substituted_differences(cells, 2, (cells[2][2], cells[2][3]))
report(len(got) == 15 and float(np.abs(got - by_loop).max()) < 1e-12 and abs(float(itself[0]) - float(cc.combined(cells, None))) < 1e-12, "T3",
       "the single control unit of a cell replaced by each donor in turn: every difference equals the project's function applied to the cells with that unit swapped in, and the unit put in its own place gives the difference of the cells as they are",
       f"donors={len(got)} largest difference={float(np.abs(got - by_loop).max()):.2e}")

# T4
r = [refuses(lambda: tn.substituted_differences(cells, 1, donors)), refuses(lambda: tn.substituted_differences(cells, 2, (np.array([1.0, 2.0]), np.array([1.0, 0.0])))),
     refuses(lambda: tn.substituted_differences(cells, 2, (np.array([]), np.array([])))), refuses(lambda: tn.substituted_differences(cells, 2, (np.array([1.0, 2.0]), np.array([1.0]))))]
report(all(r), "T4", "a cell whose control group holds more than one unit, a donor without weight, no donor at all and sums and weights of unequal length are refused", f"refused={sum(r)} of 4")

# T5  (simulated values)
rng = hd.analysis_rng("test of three-name households 2026-11-20, T5 made-up table")
m = 400
size = rng.choice([1, 2, 3], size=m, p=[0.6, 0.3, 0.1])
inp = pd.DataFrame({"numhh_list": size, "treatment": (rng.random(m) < 0.5).astype("int64"), "household_id": np.arange(m) // 2, "weight_total_inp": rng.uniform(0.8, 2.0, m),
                    "value": np.where(rng.random(m) < 0.05, np.nan, rng.normal(100.0, 15.0, m) + 3.0 * size), "flag": (rng.random(m) < 0.4).astype("float64")})
worst = 0.0
for col, is_yes_no in (("value", False), ("flag", True)):
    for excluded in ((), (3,), (2, 3)):
        got = tn.clustered(0, col, is_yes_no, inp, excluded)
        k = inp[inp[col].notna() & ~inp.numhh_list.isin(excluded)]   # the second way: the rows picked by hand, then the project's line function
        y = (100.0 if is_yes_no else 1.0) * k[col].to_numpy()
        present = sorted(k.numhh_list.unique())
        X = np.column_stack([np.ones(len(k)), k.treatment.to_numpy(dtype="float64")] + [(k.numhh_list == s).to_numpy(dtype="float64") for s in present[1:]])
        coef, se = orv.weighted_line(y, X, k.weight_total_inp.to_numpy(), k.household_id.to_numpy())
        worst = max(worst, abs(got[0] - float(coef[1])), abs(got[1] - float(se[1])))
report(worst < 1e-10, "T5", "the formula's change and standard error, with no household size left out, with one and with two left out, equal the project's line function applied to rows picked by hand; 2 made-up outcomes x 3 cases", f"largest difference={worst:.2e}")

print(f"tests | total={len(RESULTS)} passed={sum(RESULTS)} failed={len(RESULTS) - sum(RESULTS)}")
sys.exit(0 if all(RESULTS) else 1)
