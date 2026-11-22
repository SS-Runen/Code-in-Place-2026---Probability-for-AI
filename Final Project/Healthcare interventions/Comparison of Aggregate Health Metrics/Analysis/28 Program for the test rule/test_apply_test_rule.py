"""Tests of apply_test_rule.py on made-up tables, each against a second way of calculating (2026-11-20).

No data file of the project is read: neither a training copy nor a test copy. The tables in tests T2, T3, T8 and T9
are simulated (seeded, labelled as simulated, not saved): random numbers in the column layout of the real files, not
measurements. The numbers in the other tests are made up for the tests. T8 and T9 replace, for the length of the
test, the functions that read the opening log, the test copies, the spread between people and the guesses file by
stand-ins, and put the real ones back. T11 and T12 were added on 2026-11-22 (decision record, entry 160): T11 puts a
made-up, half-filled guesses file in the place of the real one for the length of the test.
Exit status 1 if a test fails.
"""
from __future__ import annotations

import contextlib
import io
import math
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import apply_test_rule as atr   # also puts the pipeline folder and the method folders on the import path
import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.stats import norm

import adopted_jobs as aj
import health_data as hd
import score_rule as sr
import threshold_rule as th

ILL, ORE = atr.ILL, atr.ORE
RESULTS = []


def report(ok: bool, test: str, claim: str, numbers: str) -> None:
    RESULTS.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'} | {test} | {claim} | {numbers}")


def refuses(call, kind=ValueError) -> bool:
    """True if the call raises the named kind of error."""
    try:
        call()
    except kind:
        return True
    return False


def made_up_tables(purpose: str, control_in_size_3: bool, control_in_size_2: bool) -> dict:
    """Simulated tables in the column layout of the five files the comparisons read. Seeded by the purpose text. Random numbers, not data."""
    rng = hd.analysis_rng(purpose)
    n = 400
    holes = lambda v, share: np.where(rng.random(len(v)) < share, np.nan, v)
    treat = (rng.random(n) < 0.68).astype("int64")
    sys_bp = rng.normal(124.0, 14.0, n) - 1.5 * treat
    bio = pd.DataFrame({"treat": treat, "systolic_2017": holes(sys_bp, 0.1), "high_bp_2017": holes((sys_bp > 126).astype("float64"), 0.1)})
    treat = (rng.random(n) < 0.68).astype("int64")
    before = rng.gamma(0.7, 600.0, n) * (rng.random(n) < 0.9)
    after = 0.6 * before + rng.gamma(0.7, 400.0, n) + 20.0 * treat
    visit_before, visit_after = (rng.random(n) < 0.33).astype("float64"), (rng.random(n) < 0.37).astype("float64")
    claims = pd.DataFrame({"treat": treat, "spend_0816_0717": holes(after, 0.05), "spend_0715_0716": holes(before, 0.03), "covg_0816_0717": rng.uniform(0.2, 1.0, n),
                           "nonzero_spend_0816_0717": (after > 300).astype("float64"), "nonzero_spend_0715_0716": (before > 0).astype("float64"),
                           "pcp_any_visits_0816_0717": visit_after, "pcp_any_visits_1015_0716": visit_before})
    treat = (rng.random(n) < 0.68).astype("int64")
    smoke_before = (rng.random(n) < 0.07).astype("float64")
    smoke_after = np.where(rng.random(n) < 0.85, smoke_before, 1.0 - smoke_before)
    surveys = pd.DataFrame({"treat": treat, "cursmk_0717": holes(smoke_after, 0.05), "cursmk_0716": smoke_before})
    # Oregon: 200 households with 1 name on the list, 90 with 2, 10 with 3; one or two persons per household
    size = np.repeat([1, 2, 3], [200, 90, 10])
    drawn = (rng.random(300) < np.array([0.35, 0.57, 0.7])[size - 1]).astype("int64")
    drawn[size == 3] = 1
    if control_in_size_3:
        drawn[np.flatnonzero(size == 3)[:3]] = 0
    if not control_in_size_2:
        drawn[size == 2] = 1
    persons = 1 + (rng.random(300) < 0.3) * (size > 1)
    hh = np.repeat(np.arange(1000, 1300), persons)
    m = len(hh)
    desc = pd.DataFrame({"person_id": np.arange(1, m + 1), "household_id": hh, "treatment": np.repeat(drawn, persons), "numhh_list": np.repeat(size, persons)})
    sar, dar = rng.normal(119.0, 16.0, m), rng.normal(76.0, 11.0, m)
    spend = rng.gamma(0.5, 1200.0, m) * (rng.random(m) < 0.58)
    inp = pd.DataFrame({"person_id": np.arange(1, m + 1), "bp_sar_inp": holes(sar, 0.03), "bp_dar_inp": holes(dar, 0.03), "tot_med_spend_other_inp": holes(spend, 0.04),
                        "any_oop_spending_inp": (spend > 0).astype("float64"), "needmet_med_inp": holes((rng.random(m) < 0.62).astype("float64"), 0.02),
                        "chl_chk_inp": (rng.random(m) < 0.3).astype("float64"), "weight_total_inp": rng.uniform(0.8, 2.5, m)})
    return {(ILL, "biometrics.csv"): bio, (ILL, "claims.csv"): claims, (ILL, "online_surveys.csv"): surveys, (ORE, "oregonhie_descriptive_vars.csv"): desc, (ORE, "oregonhie_inperson_vars.csv"): inp}


def loader(tables: dict):
    """A loader over made-up tables, with the signature of health_data.load_training."""
    return lambda dataset, name: tables[(dataset, name)].copy()


def by_hand(tables: dict) -> tuple[dict, dict]:
    """The twelve differences from the made-up tables by a second way, and the household sizes without one of the two groups. Pure.

    Rows 7 to 12 leave out the household sizes of adopted_jobs.EXCLUDED_HOUSEHOLD_SIZES (the student's decision), then any size without one of the two groups.
    """
    out, lacking = {}, {}
    bio, claims, surveys = tables[(ILL, "biometrics.csv")], tables[(ILL, "claims.csv")], tables[(ILL, "online_surveys.csv")]
    for row, col, scale in ((1, "systolic_2017", 1.0), (2, "high_bp_2017", 100.0)):
        t = bio[bio[col].notna()]
        out[row] = scale * (float(t.loc[t.treat == 1, col].mean()) - float(t.loc[t.treat == 0, col].mean()))
    for row, table, ycol, xcol, wcol, scale in ((3, claims, "spend_0816_0717", "spend_0715_0716", "covg_0816_0717", 1.0), (4, claims, "nonzero_spend_0816_0717", "nonzero_spend_0715_0716", None, 100.0),
                                                (5, claims, "pcp_any_visits_0816_0717", "pcp_any_visits_1015_0716", None, 100.0), (6, surveys, "cursmk_0717", "cursmk_0716", None, 100.0)):
        t = table[table[ycol].notna() & table[xcol].notna()]
        w = t[wcol].to_numpy() if wcol else np.ones(len(t))
        design = np.column_stack([np.ones(len(t)), t.treat.to_numpy(), scale * t[xcol].to_numpy()]) * np.sqrt(w)[:, None]
        out[row] = float(np.linalg.lstsq(design, scale * t[ycol].to_numpy() * np.sqrt(w), rcond=None)[0][1])   # the lever's coefficient of a weighted least-squares line
    p = tables[(ORE, "oregonhie_inperson_vars.csv")].merge(tables[(ORE, "oregonhie_descriptive_vars.csv")], on="person_id")
    high = ((p.bp_sar_inp >= 130) | (p.bp_dar_inp >= 80)).astype("float64").where(p.bp_sar_inp.notna() & p.bp_dar_inp.notna())
    for row, values, scale in ((7, p.bp_sar_inp, 1.0), (8, high, 100.0), (9, p.tot_med_spend_other_inp, 1.0), (10, p.any_oop_spending_inp, 100.0), (11, p.needmet_med_inp, 100.0), (12, p.chl_chk_inp, 100.0)):
        keep = values.notna() & ~p.numhh_list.isin(aj.EXCLUDED_HOUSEHOLD_SIZES)
        y, w, g, size = scale * values[keep], p.weight_total_inp[keep], p.treatment[keep], p.numhh_list[keep]
        top = bottom = 0.0
        lacking[row] = []
        for c in sorted(size.unique()):
            a, b = (size == c) & (g == 1), (size == c) & (g == 0)
            if not a.any() or not b.any():
                lacking[row].append(int(c))
                continue
            share = float(w[a].sum() + w[b].sum())
            top += (float((w[a] * y[a]).sum() / w[a].sum()) - float((w[b] * y[b]).sum() / w[b].sum())) * share
            bottom += share
        out[row] = top / bottom
    return out, lacking


def by_hand_with_all_sizes(tables: dict) -> dict:
    """Rows 7 to 12 by the second way, with no household size left out by decision (what the comparison gave before entry 138). Pure."""
    kept, aj.EXCLUDED_HOUSEHOLD_SIZES = aj.EXCLUDED_HOUSEHOLD_SIZES, ()
    try:
        return {row: value for row, value in by_hand(tables)[0].items() if row >= 7}
    finally:
        aj.EXCLUDED_HOUSEHOLD_SIZES = kept


# T1
one = lambda *v: np.array(v, dtype="float64")
cells = [(one(1, 2), one(1, 1), one(3), one(2)), (one(4, 5, 6), one(1, 1, 1), one(), one()), (one(7), one(0), one(8, 9), one(1, 1))]
job = {"row": 7, "kind": "cells", "data": cells, "units": (6, 3)}
kept, left = atr.usable(job, [1, 2, 3])
ok = len(kept["data"]) == 1 and kept["units"] == (2, 1) and left == [{"size": 2, "units": (3, 0)}, {"size": 3, "units": (1, 2)}] and job["units"] == (6, 3) and len(job["data"]) == 3
whole_job = {"row": 1, "kind": "cells", "data": cells[:1], "units": (2, 1)}
ok = ok and atr.usable(whole_job)[1] == [] and atr.usable(whole_job)[0]["units"] == (2, 1)
r = [refuses(lambda: atr.usable({"kind": "cells", "data": cells[1:], "units": (4, 2)}, [2, 3])), refuses(lambda: atr.usable(job, [1, 2])),
     refuses(lambda: atr.usable({"kind": "groups", "data": {1: (one(1), one(1), one(1)), 0: (one(), one(), one())}}))]
report(ok and all(r), "T1", "a household size without units, or without weight, in one group is left out and named; the job handed in is not changed; no usable size, a wrong count of sizes and an empty group of an adjusted comparison are refused",
       f"kept cells={len(kept['data'])} units={kept['units']} left out={left} refused={sum(r)} of 3")

# T2  (simulated tables)
tables = made_up_tables("test of the test rule program 2026-11-20, T2 made-up tables", control_in_size_3=False, control_in_size_2=False)
got = atr.side_results(loader(tables), "test of the program, T2")
want, lacking = by_hand(tables)
worst = max(abs(got[row]["difference"] - want[row]) for row in want)
left_ok = all([item["size"] for item in got[row]["left out"]] == lacking[row] == [2] for row in range(7, 13)) and all(got[row]["left out"] == [] for row in range(1, 7))
excluded_ok = all([item["size"] for item in got[row]["excluded"]] == [3] and got[row]["excluded"][0]["units"][1] == 0 for row in range(7, 13)) and all(got[row]["excluded"] == [] for row in range(1, 7))
se_ok = all(math.isfinite(got[row]["se"]) and got[row]["se"] > 0 for row in got)
report(sorted(got) == list(range(1, 13)) and worst < 1e-8 and left_ok and excluded_ok and se_ok, "T2",
       "made-up tables in which household size 2 holds no not-drawn household: the twelve differences equal a second calculation; size 3 is left out of rows 7 to 12 by the student's decision and size 2 by the fallback, and both are named; every standard error is a number above zero",
       f"largest difference={worst:.2e} left out by decision={[[item['size'] for item in got[row]['excluded']] for row in range(7, 13)]} by the fallback={[[item['size'] for item in got[row]['left out']] for row in range(7, 13)]}")

# T3  (simulated tables)
tables3 = made_up_tables("test of the test rule program 2026-11-20, T3 made-up tables", control_in_size_3=True, control_in_size_2=True)
got3 = atr.side_results(loader(tables3), "test of the program, T3")
want3, lacking3 = by_hand(tables3)
worst3 = max(abs(got3[row]["difference"] - want3[row]) for row in want3)
with_three = by_hand_with_all_sizes(tables3)
report(worst3 < 1e-8 and all(got3[row]["left out"] == [] for row in got3) and all(lacking3[row] == [] for row in lacking3) and all([item["size"] for item in got3[row]["excluded"]] == [3] for row in range(7, 13))
       and all(abs(with_three[row] - want3[row]) > 1e-6 for row in range(7, 13)), "T3",
       "made-up tables in which every household size holds both groups: size 3 is still left out of rows 7 to 12 by the student's decision, nothing else is left out, the twelve differences equal the second calculation, and that calculation with size 3 kept gives other numbers for rows 7 to 12",
       f"largest difference={worst3:.2e} smallest change from keeping size 3={min(abs(with_three[row] - want3[row]) for row in range(7, 13)):.4f}")

# T4
worst, flags, clear_count = 0.0, True, 0
for D, se_side, d, s, spread in ((2.4, 1.1, 1.9, 0.6, 14.0), (-0.3, 2.0, 4.0, 1.05, 48.0), (-9.0, 3.5, -3.8, 1.09, 49.0), (150.0, 90.0, -68.4, 43.7, 2100.0)):
    lines = atr.lines_for(d, s)
    o = atr.outcome_report(D, se_side, d, s, spread, lines)
    score0, score1 = float(norm.logpdf(D, 0.0, 2.0 * s)) / math.log(10.0), float(norm.logpdf(D, d, math.sqrt(5.0) * s)) / math.log(10.0)
    gap_of = lambda x: (float(norm.logpdf(x, d, math.sqrt(5.0) * s)) - float(norm.logpdf(x, 0.0, 2.0 * s))) / math.log(10.0)
    vertex = -4.0 * d
    if o["gap"] > gap_of(vertex) + 1e-12:   # the two test differences with the same gap, found by a root search on the gap itself
        lo = brentq(lambda x: gap_of(x) - o["gap"], vertex - 200.0 * s, vertex)
        hi = brentq(lambda x: gap_of(x) - o["gap"], vertex, vertex + 200.0 * s)
        chance_gap = float(norm.cdf(lo, 0.0, 2.0 * s)) + float(norm.sf(hi, 0.0, 2.0 * s))
    else:
        chance_gap = 1.0
    z = float(norm.ppf(0.975))
    worst = max(worst, abs(o["score no effect"] - score0), abs(o["score effect"] - score1), abs(o["gap"] - (score1 - score0)), abs(o["chance difference"] - 2.0 * float(norm.sf(abs(D), 0.0, 2.0 * s))),
                abs(o["chance gap"] - chance_gap), abs(o["low"] - (D - z * se_side)), abs(o["high"] - (D + z * se_side)), abs(o["in standard errors"] - D / se_side), abs(o["in spreads"] - D / spread))
    flags = flags and o["beyond difference line"] == (o["chance difference"] < 0.05) and o["gap at or above line"] == (o["chance gap"] <= 0.05)
    edge_low, edge_high = th.clear_region(d, s)
    clear_count += int(o["clear"])
    flags = flags and o["clear"] == (o["beyond difference line"] and o["gap at or above line"]) == (D <= edge_low or D >= edge_high)
report(worst < 1e-8 and flags, "T4", "the numbers reported for one outcome equal the library's normal curve and a root search on the gap, 4 made-up cases; a line counts as crossed exactly when the chance is below 5 percent, and a result is clear exactly when both lines are crossed",
       f"largest difference={worst:.2e} clear results among the 4 cases={clear_count}")

# T5
got5 = [atr.fifth(n) for n in (0, 2, 3, 5, 7, 8, 12, 13, 38)]
report(got5 == [0, 0, 1, 1, 1, 2, 2, 3, 8], "T5", "a fifth, rounded half up, of 0, 2, 3, 5, 7, 8, 12, 13 and 38 units", f"got={got5} by hand=[0, 0, 1, 1, 1, 2, 2, 3, 8]")

# T6
with tempfile.TemporaryDirectory() as tmp:
    def guesses_file(cells: list, rows=range(1, 13)) -> Path:
        path = Path(tmp) / "guesses.csv"
        path.write_text("row,outcome,unit,centre,spread\n" + "".join(f"{row},o,u,{c},{sp}\n" for row, (c, sp) in zip(rows, cells)), encoding="utf-8")
        return path
    empty = atr.read_guesses(guesses_file([("", "")] * 12))
    full = atr.read_guesses(guesses_file([(str(-1.5 + k), str(0.5 + k)) for k in range(12)]))
    r = [refuses(lambda: atr.read_guesses(guesses_file([("1", "2")] * 11 + [("", "")]))), refuses(lambda: atr.read_guesses(guesses_file([("1", "")] + [("1", "2")] * 11))),
         refuses(lambda: atr.read_guesses(guesses_file([("1", "0")] * 12))), refuses(lambda: atr.read_guesses(guesses_file([("1", "2")] * 11, rows=range(1, 12)))),
         refuses(lambda: atr.read_guesses(guesses_file([("nan", "2")] * 12)))]
    template = atr.read_guesses(atr.GUESSES) if not any(line.split(",")[-1].strip() or line.split(",")[-2].strip() for line in atr.GUESSES.read_text(encoding="utf-8").strip().split("\n")[1:]) else "filled in by the student"
report(empty is None and full is not None and full[1] == (-1.5, 0.5) and full[12] == (9.5, 11.5) and all(r) and template in (None, "filled in by the student"), "T6",
       "guesses file: all cells empty means not given; all filled gives twelve pairs; half filled, a spread of zero, a missing row and a value that is not a number are refused", f"empty={empty} first={full[1]} last={full[12]} refused={sum(r)} of 5")

# T7
got7 = (atr.locked(("a", "b"), set()), atr.locked(("a", "b"), {"a"}), atr.locked(("a", "b"), {"b", "a", "c"}))
report(got7 == (["a", "b"], ["b"], []), "T7", "the datasets without a line in the opening log are named", f"got={got7}")

# T8  (stand-ins for the opening log and the test loader; simulated tables)
real_log, real_load_test = hd.opening_log, hd.load_test
calls = []
try:
    hd.opening_log = lambda: pd.DataFrame({"opened_at": ["2000-01-01 00:00"], "dataset": [ILL], "reason": ["stand-in for a test"]})
    hd.load_test = lambda dataset, name: calls.append((dataset, name)) or tables[(dataset, name)].copy()
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        status = atr.test_run()
finally:
    hd.opening_log, hd.load_test = real_log, real_load_test
text = out.getvalue()
report(status == 2 and calls == [] and f"state | {ORE} | locked" in text and f"state | {ILL} | opened" in text and "no test copy was read" in text and hd.opening_log is real_log and hd.load_test is real_load_test, "T8",
       "with one of the two datasets not in the opening log the test run stops with status 2, names the locked dataset and asks the test loader for nothing", f"status={status} calls of the test loader={len(calls)}")

# T9  (stand-ins for the opening log, the test loader and the spread between people; simulated tables)
real_spreads, real_guesses = atr.spreads_between_people, atr.read_guesses
calls = []
try:
    hd.opening_log = lambda: pd.DataFrame({"opened_at": ["2000-01-01 00:00", "2000-01-01 00:01"], "dataset": [ILL, ORE], "reason": ["stand-in for a test", "stand-in for a test"]})
    hd.load_test = lambda dataset, name: calls.append((dataset, name)) or tables[(dataset, name)].copy()
    atr.spreads_between_people = lambda: {row: 10.0 for row in range(1, 13)}
    atr.read_guesses = lambda path: None
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        status = atr.test_run()
finally:
    hd.opening_log, hd.load_test, atr.spreads_between_people, atr.read_guesses = real_log, real_load_test, real_spreads, real_guesses
lines9 = out.getvalue().strip().split("\n")
table_rows = [ln for ln in lines9 if ln.split(" | ")[0].isdigit()]
ok = status == 0 and len(table_rows) == 24 and sum(ln.startswith("left out | row") for ln in lines9) == 6 and sum(ln.startswith("left out by decision | row") for ln in lines9) == 6 and any(ln.startswith("record files | reference_results.csv sha256") for ln in lines9)
ok = ok and any(ln.startswith("second round of guesses | not given") for ln in lines9) and set(calls) == set(tables) and hd.load_test is real_load_test and atr.read_guesses is real_guesses
first = [ln for ln in table_rows if ln.startswith("1 | ")][0].split(" | ")
ok = ok and all(ln.split(" | ")[-1] in ("yes", "no") and len(ln.split(" | ")) == 12 for ln in table_rows[12:])   # the second table ends with the joint verdict
report(ok and abs(float(first[6]) - round(want[1], 3)) < 1e-9, "T9",
       "with both datasets in a stand-in opening log and made-up tables behind a stand-in test loader, the test run goes through: two tables of twelve rows, six lines for the size left out by decision and six for the size left out by the fallback, the hashes of the two record files, and the difference of row 1 equals the second calculation",
       f"status={status} table rows={len(table_rows)} files asked from the stand-in loader={len(set(calls))} row 1 difference={first[6]} second calculation={want[1]:.3f}")

# T10
def no_access(dataset: str, name: str):
    raise PermissionError("stand-in: locked")
report(refuses(lambda: atr.side_results(no_access, "test of the program, T10"), PermissionError), "T10", "a loader that refuses access stops the calculation with that refusal; nothing is replaced by a default", "refused=True")

# T11  (stand-ins for the opening log and the test loader; a made-up guesses file that is half filled)
real_path = atr.GUESSES
calls = []
with tempfile.TemporaryDirectory() as tmp:
    faulty = Path(tmp) / "guesses.csv"
    faulty.write_text("row,outcome,unit,centre,spread\n" + "".join(f"{row},o,u,{'1' if row < 12 else ''},{'2' if row < 12 else ''}\n" for row in range(1, 13)), encoding="utf-8")
    try:
        hd.opening_log = lambda: pd.DataFrame({"opened_at": ["2000-01-01 00:00", "2000-01-01 00:01"], "dataset": [ILL, ORE], "reason": ["stand-in for a test", "stand-in for a test"]})
        hd.load_test = lambda dataset, name: calls.append((dataset, name)) or tables[(dataset, name)].copy()
        atr.GUESSES = faulty
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            status = atr.test_run()
    finally:
        hd.opening_log, hd.load_test, atr.GUESSES = real_log, real_load_test, real_path
text11 = out.getvalue()
report(status == 1 and calls == [] and "stopped | the guesses file cannot be used:" in text11 and "no test copy was read" in text11 and "=== the accepted rule" not in text11 and atr.GUESSES == real_path and hd.load_test is real_load_test, "T11",
       "with both datasets in a stand-in opening log and a half-filled guesses file, the test run stops with status 1 and says why before it asks the test loader for anything", f"status={status} calls of the test loader={len(calls)}")

# T12
lines12 = atr.lines_for(1.9, 0.6)
o12 = atr.outcome_report(0.0, 0.0, 1.9, 0.6, 14.0, lines12)
usual = atr.outcome_report(2.4, 1.1, 1.9, 0.6, 14.0, lines12)
others = [v for k, v in o12.items() if isinstance(v, float) and k != "in standard errors"]
report(math.isnan(o12["in standard errors"]) and o12["low"] == o12["high"] == 0.0 and all(math.isfinite(v) for v in others) and o12["clear"] is False and abs(usual["in standard errors"] - 2.4 / 1.1) < 1e-12, "T12",
       "an outcome whose standard error on the side is zero is reported without stopping: its difference in standard errors is not a number, every other reported number is finite, and no line counts as crossed for a difference of zero; with a standard error above zero the division is as before",
       f"in standard errors={o12['in standard errors']} other numbers finite={sum(math.isfinite(v) for v in others)} of {len(others)}")

print(f"tests | total={len(RESULTS)} passed={sum(RESULTS)} failed={len(RESULTS) - sum(RESULTS)}")
sys.exit(0 if all(RESULTS) else 1)
