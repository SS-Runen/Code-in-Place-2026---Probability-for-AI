"""Checks of the program and of the method on the rows of one side of the split (2026-11-22).

Ordered by the student (decision record, entry 159): "check the research methods and pipeline using the held-out test
data". Written, rehearsed and saved BEFORE a test set was opened: what is checked, and what counts as passed, was set
without knowing a number of the test side.

    python -I -B test_side_checks.py                rehearsal on the training copies only (this is what the replication
                                                    check runs; no test copy is read). The "side" is then the inner
                                                    test part that "28 Program for the test rule" uses in its own
                                                    rehearsal. ITS NUMBERS ARE NOT RESULTS OF THE PROJECT.
    python -I -B test_side_checks.py --side test    the checks on the test copies. It stops, without reading them,
                                                    while a test set of the two studies is locked. The central script
                                                    runs it in its segment "final-test".

Checks with a verdict (PASS or FAIL).
    K0  The comparison "bit for bit" that K4 and K5 use tells apart what it must (made-up numbers).
    K1  A second calculation of the twelve differences, written out in this file with other formulas than the
        program's, gives the saved reference results on the whole training copies. This shows that the second
        calculation is right where the answer is known.
    K2  The same second calculation with the three-name households kept gives other numbers for rows 7 to 12. This
        shows that the comparison of K1 and K3 would notice a household size that was not left out.
    K3  On the side: the second calculation gives the program's twelve differences.
    K4  On the side: the program's function side_results, called a second time, gives the same output bit for bit;
        so does the same calculation with the twelve outcomes taken in reverse order; and no call touches the global
        random state of numpy (which is set to another value between the calls).
    K5  The loader of the side gives the same tables on a second call, and a table that was changed after loading
        does not change what the next call gives.
    K6  (test side only) The test copies that the twelve comparisons ask the loader for have, before and after all
        calls, the SHA-256 recorded when they were built; as many rows as the build recorded; and the columns and
        stored types of the training copy of the same file.
    K7  (test side only) Oregon: no person and no household of the test copy of the descriptive file is in its
        training copy; every person of the test copy of the interview file is in the test copy of the descriptive
        file, and none is in the training copy of the interview file. (Illinois has no identifier column: its units
        are row numbers, and the pipeline's "verify" checks them on the split's row maps.)
    K8  (test side only) Households with three names on the lottery list: the program leaves out household size 3
        and no other size by the student's decision, and it names no more such households than the split's row map
        of the interview file records for the test side.
    K9  Every number the program reports for the side is a finite number, every standard error is above zero, and
        the report of one outcome is the same on a second call.

Numbers without a verdict. No line was set for them; they are printed for the student to read.
    N1  How large the spread of the side's difference is next to the factor 2 of the accepted rule: the units of the
        training side and of this side; the factor that the counts of units alone would give,
        root of (1/n lever + 1/n control on this side) / (1/n lever + 1/n control on the training side); and the
        standard error measured on this side by its 2,000 redraws, divided by the training standard error s.
    N2  The shape of the side's 2,000 redrawn differences: the share within 1.959964 standard errors of the
        difference (a normal curve: 95 percent) and the skew (a normal curve: 0).
    N3  Where the side's difference D lies on each story's curve: D in spreads of "no effect" (D / 2s), D in spreads
        of "effect" from its centre ((D - d) / (root 5 x s)), and whether it lies inside the middle 95 percent of
        each curve. Each outcome by itself; nothing is added up (the student's decision of entry 128).

The second calculation (K1 to K3). It takes the names of the columns from adopted_jobs.COLUMNS, the one table of
this method that says which columns an outcome uses, and shares no formula with the program:
    rows 1 and 2     average of the lever group minus average of the control group, by pandas;
    rows 3 to 6      the coefficient of the lever in a weighted least-squares fit of the later value on a constant,
                     the lever and the earlier value (numpy.linalg.lstsq). By algebra this equals the program's
                     "difference of the averages minus slope x difference of the earlier averages" with the slope
                     fitted inside the groups;
    rows 7 to 12     per household size on the list, the weighted average of the persons of each group; the sizes
                     combined by their share of the summed weights; the lever and the size of a person looked up by
                     person number (no merge); persons, not households, are summed.
    A yes-or-no column counts as 100 where its stored value is above zero and as 0 where it is zero.

Reads the training copies of the Illinois and Oregon studies through health_data; the test copies only with
"--side test" and only after both openings are logged. Prints counts, averages over groups and yes/no; no row and no
value of a single person. Seeded: the redraws are those of the program (same seed texts), so a rerun gives the same
numbers. Memory: a comparison holds a few arrays of at most some ten thousand numbers; 2,000 redrawn differences are
held for one outcome at a time; a table is at most 59,937 rows x 22 columns.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "28 Program for the test rule"))
import apply_test_rule as atr   # also puts the pipeline folder and the method folders on the import path
import numpy as np
import pandas as pd

import adopted_jobs as aj
import description_check as dc
import health_data as hd
import score_rule as sr
import threshold_rule as th

ILL, ORE = atr.ILL, atr.ORE
INTERVIEW, DESCRIPTIVE = "oregonhie_inperson_vars.csv", "oregonhie_descriptive_vars.csv"
TOLERANCE = 1e-6            # two differences count as equal if they lie closer than this (the reference results are saved with six decimals)
OTHER_STATE = 20261122      # the global random state of numpy is set to this, and to this plus 1, between calls; no number of the project is drawn from it
BLOCK = 1 << 20             # bytes read at a time when hashing
RESULTS = []


def report(ok: bool, test: str, claim: str, numbers: str) -> None:
    RESULTS.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'} | {test} | {claim} | {numbers}", flush=True)


def f(x: float, digits: int = 3) -> str:
    """A number with a fixed count of decimals. Pure."""
    return f"{x:.{digits}f}"


def same(a, b) -> bool:
    """True if two outputs are equal bit for bit: numbers by type and bytes, arrays by type, shape and bytes, tables by pandas' equals, containers part by part. Pure."""
    if isinstance(a, np.ndarray) or isinstance(b, np.ndarray):
        return isinstance(a, np.ndarray) and isinstance(b, np.ndarray) and a.dtype == b.dtype and a.shape == b.shape and a.tobytes() == b.tobytes()
    if isinstance(a, (pd.DataFrame, pd.Series)):
        return type(a) is type(b) and a.equals(b) and list(a.index) == list(b.index)
    if isinstance(a, dict):
        return isinstance(b, dict) and list(a) == list(b) and all(same(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return type(a) is type(b) and len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    if isinstance(a, float) and isinstance(b, float):
        return np.float64(a).tobytes() == np.float64(b).tobytes()
    return type(a) is type(b) and a == b


def random_state() -> str:
    """The global random state of numpy as text."""
    kind, keys, pos, has_gauss, cached = np.random.get_state()
    return f"{kind}|{hashlib.sha256(keys.tobytes()).hexdigest()}|{pos}|{has_gauss}|{cached}"


def sha256_file(path: Path) -> str:
    """SHA-256 of a file, read in blocks."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(BLOCK), b""):
            h.update(block)
    return h.hexdigest()


# ---- the second calculation ----

def percent(values: pd.Series) -> pd.Series:
    """A yes-or-no column in percent: 100 where the stored value is above zero, 0 where it is zero, missing where it is missing. Pure."""
    v = values.astype("float64")
    return (v > 0).astype("float64").where(v.notna()) * 100.0


def lever_coefficient(y: pd.Series, x: pd.Series, w: pd.Series, lever: pd.Series) -> float:
    """The coefficient of the lever in a weighted least-squares fit of y on a constant, the lever and x, on the rows that have y, x and w. Pure."""
    keep = (y.notna() & x.notna() & w.notna()).to_numpy()
    yy, xx, ww, gg = (a.to_numpy(dtype="float64")[keep] for a in (y, x, w, lever))
    root = np.sqrt(ww)
    design = np.column_stack([np.ones(len(yy)), gg, xx]) * root[:, None]
    return float(np.linalg.lstsq(design, yy * root, rcond=None)[0][1])


def combined_over_sizes(y: pd.Series, w: pd.Series, lever: pd.Series, size: pd.Series, excluded: tuple) -> float:
    """Weighted average of the lever group minus that of the control group inside each household size, combined by each size's share of the summed weights. Pure.

    Rows without a value or a weight are not used. The sizes named in excluded are left out. A remaining size in which
    one of the two groups has no row or no weight is left out too (the program's fallback).
    """
    keep = y.notna() & w.notna()
    total = weights = 0.0
    for k in sorted(set(size[keep].dropna().tolist())):
        if int(k) in excluded:
            continue
        inside = keep & (size == k)
        a, b = inside & (lever == 1), inside & (lever == 0)
        wa, wb = float(w[a].sum()), float(w[b].sum())
        if int(a.sum()) == 0 or int(b.sum()) == 0 or wa <= 0 or wb <= 0:
            continue
        total += (float((w[a] * y[a]).sum()) / wa - float((w[b] * y[b]).sum()) / wb) * (wa + wb)
        weights += wa + wb
    return total / weights


def second_calculation(load, excluded: tuple = aj.EXCLUDED_HOUSEHOLD_SIZES) -> dict[int, float]:
    """{row: difference, lever group minus control group} for the twelve outcomes, on the tables that load(dataset, name) gives, by the formulas of this file."""
    tables = {}

    def table(dataset: str, name: str) -> pd.DataFrame:
        if (dataset, name) not in tables:
            tables[(dataset, name)] = load(dataset, name)
        return tables[(dataset, name)]

    out = {}
    for row, (study, unit, copy, outcome, lever, earlier, weight) in aj.COLUMNS.items():
        share = unit == "percentage points"
        if study == "Illinois":
            t = table(ILL, copy)
            g = t[lever].astype("float64")
            y = percent(t[outcome]) if share else t[outcome].astype("float64")
            if not earlier:
                out[row] = float(y[g == 1].mean() - y[g == 0].mean())
            else:
                x = percent(t[earlier]) if share else t[earlier].astype("float64")
                w = t[weight].astype("float64") if weight else pd.Series(1.0, index=t.index)
                out[row] = lever_coefficient(y, x, w, g)
        else:
            inp, by_person = table(ORE, INTERVIEW), table(ORE, DESCRIPTIVE).set_index("person_id")
            g = inp.person_id.map(by_person[lever]).astype("float64")
            size = inp.person_id.map(by_person.numhh_list).astype("float64")
            if row == 8:   # 130/80 or higher, on rows that have both readings
                sar, dar = inp.bp_sar_inp.astype("float64"), inp.bp_dar_inp.astype("float64")
                y = (((sar >= 130) | (dar >= 80)).astype("float64") * 100.0).where(sar.notna() & dar.notna())
            else:
                y = percent(inp[outcome]) if share else inp[outcome].astype("float64")
            out[row] = combined_over_sizes(y, inp[weight].astype("float64"), g, size, excluded)
    return out


# ---- the program's calculation, taken in reverse order, with the redraws kept for their shape ----

def reversed_results(load, seed_label: str) -> tuple[dict, dict]:
    """(what atr.side_results gives, calculated with the twelve outcomes in reverse order; {row: (share of the redraws within z standard errors of the difference, skew)})."""
    out, shape = {}, {}
    z = th.z_two_sided()
    for job in reversed(aj.jobs(load)):
        row = job["row"]
        j, left = atr.usable(job, job["sizes"])
        r = aj.redraws(j, f"test rule program 2026-11-20, {seed_label}, row {row}")
        d, se = aj.difference(j), float(r.std(ddof=1))
        out[row] = {"label": job["label"], "difference": d, "se": se, "units": j["units"], "left out": left, "excluded": job["excluded"]}
        shape[row] = (float((np.abs(r - d) <= z * se).mean()), float((((r - r.mean()) / r.std(ddof=0)) ** 3).mean()))
    return {row: out[row] for row in sorted(out)}, shape


def factor_from_counts(side_units: tuple, training_units: tuple) -> float:
    """root of (1/n lever + 1/n control on the side) / (1/n lever + 1/n control on the training side): the spread of the side's difference in training standard errors if only the counts of units differed. Pure."""
    return math.sqrt((1.0 / side_units[0] + 1.0 / side_units[1]) / (1.0 / training_units[0] + 1.0 / training_units[1]))


def recorded_copies(side: str) -> dict[tuple[str, str], tuple[str, int]]:
    """{(dataset, file name): (SHA-256, rows) recorded at the build} of the copies of one side ("training" or "test"), from split_files.csv."""
    with open(hd.SPLITS / "split_files.csv", encoding="utf-8", newline="") as fh:
        return {(r["dataset"], Path(r["path"]).name): (r["sha256"], int(r["rows"])) for r in csv.DictReader(fh) if r["role"] == "data copy" and r["split"] == side}


def three_name_households_recorded(side: str) -> tuple[int, int]:
    """(drawn, not drawn) households with three names on the list that the row map of the interview file records for one side. The row map holds no outcome."""
    units = {1: set(), 0: set()}
    with open(hd.SPLITS / "row_maps" / ORE / (INTERVIEW + ".rows.csv"), encoding="utf-8", newline="") as fh:
        for line in csv.DictReader(fh):
            parts = dict(part.split("=") for part in line["stratum"].split("|"))
            if line["split"] == side and int(parts["numhh_list"]) == 3:
                units[int(parts["treatment"])].add(line["unit_id"])
    return len(units[1]), len(units[0])


def checks(load, seed_label: str, d: dict, s: dict, training_units: dict, side_name: str, test_side: bool) -> None:
    """All checks and numbers for the rows that load(dataset, name) gives. d, s and training_units belong to the training side the stories are built from."""
    # K0
    k0 = [same(1.5, 1.5), same(float("nan"), float("nan")), not same(1.0, 1), not same(1.0, 1.0000000000000002), not same((1, 2), [1, 2]), not same({"a": 1.0}, {"a": 1.0, "b": 2.0}), not same(np.array([1.0]), np.array([1.0], dtype="float32"))]
    report(all(k0), "K0", "the comparison bit for bit calls equal numbers equal and tells apart a number of another type, a number one step away, a list from a tuple, a longer dictionary and an array of another type (made-up numbers)", f"cases right={sum(k0)} of {len(k0)}")

    # K1, K2: the second calculation where the answer is known
    saved = dc.reference()
    on_training = second_calculation(hd.load_training)
    apart = {row: abs(on_training[row] - saved[row][0]) for row in saved}
    report(len(saved) == 12 and all(v < TOLERANCE for v in apart.values()), "K1", "the second calculation on the whole training copies gives the twelve saved reference differences",
           f"rows equal={sum(v < TOLERANCE for v in apart.values())} of {len(saved)} largest distance={max(apart.values()):.2e}")
    kept = second_calculation(hd.load_training, ())
    moved = [row for row in saved if abs(kept[row] - on_training[row]) >= TOLERANCE]
    report(moved == [7, 8, 9, 10, 11, 12], "K2", "with the three-name households kept, the second calculation gives other numbers for rows 7 to 12 and the same for rows 1 to 6, so the comparison would notice a household size that was not left out", f"rows with another number={moved}")

    # the tables the comparisons ask the loader for, recorded while they are built
    asked = []

    def recording_load(dataset: str, name: str) -> pd.DataFrame:
        asked.append((dataset, name))
        return load(dataset, name)

    aj.jobs(recording_load)
    copies = sorted(set(asked))
    folder = hd.SPLITS / "test (locked)"
    hashes_before = {c: sha256_file(folder / c[0] / c[1]) for c in copies} if test_side else {}

    # K4: the program's function twice, and in reverse order
    np.random.seed(OTHER_STATE)
    state = random_state()
    first = atr.side_results(load, seed_label)
    untouched = random_state() == state
    np.random.seed(OTHER_STATE + 1)
    second = atr.side_results(load, seed_label)
    backward, shape = reversed_results(load, seed_label)
    report(len(first) == 12 and same(first, second) and same(first, backward) and untouched, "K4",
           f"side_results on {side_name}: a second call gives the same output bit for bit although the global random state was set to another value in between; the twelve outcomes in reverse order give the same; the global random state is untouched",
           f"outcomes={len(first)} second call equal={same(first, second)} reverse order equal={same(first, backward)} global random state untouched={untouched}")

    # K3: the second calculation on the side
    again = second_calculation(load)
    apart = {row: abs(again[row] - first[row]["difference"]) for row in first}
    report(all(v < TOLERANCE for v in apart.values()), "K3", f"the second calculation on {side_name} gives the program's twelve differences",
           f"rows equal={sum(v < TOLERANCE for v in apart.values())} of {len(first)} largest distance={max(apart.values()):.2e}")

    # K5: the loader
    equal = independent = 0
    for dataset, name in copies:
        one, two = load(dataset, name), load(dataset, name)
        equal += same(one, two)
        one.iloc[:, 0] = one.iloc[::-1, 0].to_numpy()   # the first returned table is changed in place (its first column reversed) ...
        del one[one.columns[-1]]                        # ... and its last column removed ...
        independent += same(load(dataset, name), two)   # ... and a third call must still give the table of the second call
        del one, two
    report(equal == len(copies) and independent == len(copies), "K5", f"the loader of {side_name} gives the same table on a second call, and a table that was changed after loading does not change what the next call gives",
           f"tables asked for by the twelve comparisons={len(copies)} ({', '.join(a + '/' + b for a, b in copies)}) equal on a second call={equal} unaffected by a changed table={independent}")

    if test_side:
        # K6: the files
        recorded = recorded_copies("test")
        rows_right = types_right = 0
        for dataset, name in copies:
            t, training = load(dataset, name), hd.load_training(dataset, name)
            rows_right += len(t) == recorded[(dataset, name)][1]
            types_right += list(t.columns) == list(training.columns) and [str(x) for x in t.dtypes] == [str(x) for x in training.dtypes]
            del t, training
        hashes_after = {c: sha256_file(folder / c[0] / c[1]) for c in copies}
        report(hashes_after == hashes_before and all(hashes_after[c] == recorded[c][0] for c in copies) and rows_right == len(copies) and types_right == len(copies), "K6",
               "the test copies that the twelve comparisons ask for have, before and after all calls, the SHA-256 recorded when they were built, the recorded number of rows, and the columns and stored types of their training copies",
               f"test copies={len(copies)} SHA-256 equal before and after={sum(hashes_after[c] == hashes_before[c] for c in copies)} equal to the record={sum(hashes_after[c] == recorded[c][0] for c in copies)} rows as recorded={rows_right} columns and types as the training copy={types_right}")

        # K7: no unit on both sides (Oregon)
        desc_test, desc_training = load(ORE, DESCRIPTIVE), hd.load_training(ORE, DESCRIPTIVE)
        inp_test, inp_training = load(ORE, INTERVIEW), hd.load_training(ORE, INTERVIEW)
        persons_both = int(desc_test.person_id.isin(set(desc_training.person_id)).sum())
        households_both = len(set(desc_test.household_id) & set(desc_training.household_id))
        not_described = int((~inp_test.person_id.isin(set(desc_test.person_id))).sum())
        interviewed_both = int(inp_test.person_id.isin(set(inp_training.person_id)).sum())
        report(persons_both == 0 and households_both == 0 and not_described == 0 and interviewed_both == 0, "K7",
               "Oregon: no person and no household of the descriptive test copy is in the descriptive training copy; every person of the interview test copy is in the descriptive test copy and none is in the interview training copy",
               f"persons on both sides={persons_both} households on both sides={households_both} interviewed persons missing from the descriptive test copy={not_described} interviewed persons on both sides={interviewed_both}")
        del desc_test, desc_training, inp_test, inp_training

        # K8: the three-name households
        drawn, not_drawn = three_name_households_recorded("test")
        sizes_named = sorted({item["size"] for row in first for item in first[row]["excluded"]})
        most = (max((item["units"][0] for row in first for item in first[row]["excluded"]), default=0), max((item["units"][1] for row in first for item in first[row]["excluded"]), default=0))
        only_oregon = all(not first[row]["excluded"] for row in range(1, 7))
        report(sizes_named in ([], [3]) and most[0] <= drawn and most[1] <= not_drawn and only_oregon, "K8",
               "the program leaves out household size 3 and no other size by the student's decision, in rows 7 to 12 only, and names no more such households than the row map of the interview file records for the test side",
               f"sizes left out by decision={sizes_named} most households named in one row: drawn, not drawn={most[0]} {most[1]} recorded for the test side: drawn, not drawn={drawn} {not_drawn}")

    # K9: the report of each outcome
    reports, twice = {}, 0
    for row in sorted(first):
        lines = atr.lines_for(d[row], s[row])
        a = atr.outcome_report(first[row]["difference"], first[row]["se"], d[row], s[row], 1.0, lines)   # the spread between people is set to 1 here: it only scales one printed column
        twice += same(a, atr.outcome_report(first[row]["difference"], first[row]["se"], d[row], s[row], 1.0, lines))
        reports[row] = a
    numbers = [v for row in reports for v in reports[row].values() if isinstance(v, float)] + [first[row]["difference"] for row in first] + [first[row]["se"] for row in first]
    report(all(math.isfinite(v) for v in numbers) and all(first[row]["se"] > 0 for row in first) and twice == len(first), "K9",
           "every number the program reports is a finite number, every standard error is above zero, and the report of an outcome is the same on a second call", f"numbers checked={len(numbers)} finite={sum(math.isfinite(v) for v in numbers)} standard errors above zero={sum(first[row]['se'] > 0 for row in first)} of {len(first)} reports equal on a second call={twice}")

    # N1 to N3
    z = th.z_two_sided()
    print(f"=== N1 the spread of the difference of {side_name} next to the factor {sr.TEST_FACTOR:g} of the accepted rule (no line set)")
    print("row | outcome | units of the training side: lever group, control group | units of this side: lever group, control group | factor from the counts of units alone | training standard error s | standard error measured on this side | measured, in training standard errors | the rule's factor")
    for row in sorted(first):
        r = first[row]
        print(row, "|", r["label"], "|", training_units[row][0], training_units[row][1], "|", r["units"][0], r["units"][1], "|", f(factor_from_counts(r["units"], training_units[row])), "|", f(s[row]), "|", f(r["se"]), "|", f(r["se"] / s[row]), "|", f(sr.TEST_FACTOR, 1))
    print(f"=== N2 the shape of the 2,000 redrawn differences of {side_name} (a normal curve: 95.0 percent and skew 0; no line set)")
    print("row | outcome | share within", f(z, 6), "standard errors of the difference, percent | skew")
    for row in sorted(first):
        print(row, "|", first[row]["label"], "|", f(100 * shape[row][0], 1), "|", f(shape[row][1], 2))
    print(f"=== N3 where the difference of {side_name} lies on each story's curve (each outcome by itself; nothing is added up; no line set beyond the two lines of the rule)")
    print("row | outcome | training difference d | difference of this side D | D in spreads of no effect, D / (2 s) | inside the middle 95 percent of no effect | D from the centre of effect in its spreads, (D - d) / (root 5 x s) | inside the middle 95 percent of effect")
    for row in sorted(first):
        D = first[row]["difference"]
        a, b = D / (sr.TEST_FACTOR * s[row]), (D - d[row]) / (sr.EFFECT_FACTOR * s[row])
        print(row, "|", first[row]["label"], "|", f(d[row]), "|", f(D), "|", f(a, 2), "|", "yes" if abs(a) <= z else "no", "|", f(b, 2), "|", "yes" if abs(b) <= z else "no")
    excluded = sum(len(first[row]["excluded"]) for row in first)
    left = sum(len(first[row]["left out"]) for row in first)
    print("household sizes left out by the student's decision, lines |", excluded, "| further household sizes left out because one study group holds no unit or no weight there, lines |", left)


def rehearsal() -> int:
    print("=== rehearsal on the training copies only. NOT RESULTS OF THE PROJECT: the side is the inner test part of folder 28; d and s come from the inner training part")
    masks = atr.inner_masks(atr.INNER_PURPOSE)
    train = atr.side_results(atr.part_loader(masks, False), "rehearsal, inner training part")
    d, s = {row: train[row]["difference"] for row in train}, {row: train[row]["se"] for row in train}
    checks(atr.part_loader(masks, True), "rehearsal, inner test part", d, s, {row: train[row]["units"] for row in train}, "the inner test part", False)
    print("K6, K7, K8 | not part of the rehearsal | they are checks of the test copies")
    return finish()


def test_run() -> int:
    opened = set(hd.opening_log().dataset)
    closed = atr.locked(atr.DATASETS, opened)
    for name in atr.DATASETS:
        print("state |", name, "|", "locked" if name in closed else "opened")
    if closed:
        print("not run | no test copy was read | opening a test set is the student's decision, made with \"Data pipeline/open_test_set.py\"")
        return 2
    print("=== checks on the test copies")
    saved = dc.reference()
    with open(atr.REFERENCE, encoding="utf-8", newline="") as fh:
        units = {int(line["row"]): (int(line["units_lever_group"]), int(line["units_control_group"])) for line in csv.DictReader(fh)}
    checks(hd.load_test, "test copies", {row: saved[row][0] for row in saved}, {row: saved[row][1] for row in saved}, units, "the test copies", True)
    return finish()


def finish() -> int:
    print(f"checks | total={len(RESULTS)} passed={sum(RESULTS)} failed={len(RESULTS) - sum(RESULTS)}")
    return 0 if all(RESULTS) else 1


def main(argv: list | None = None) -> int:
    ap = argparse.ArgumentParser(description="Checks of the program and of the method on one side of the split. Without --side test only training copies are read.")
    ap.add_argument("--side", choices=("rehearsal", "test"), default="rehearsal")
    a = ap.parse_args(argv)
    return test_run() if a.side == "test" else rehearsal()


if __name__ == "__main__":
    sys.exit(main())
