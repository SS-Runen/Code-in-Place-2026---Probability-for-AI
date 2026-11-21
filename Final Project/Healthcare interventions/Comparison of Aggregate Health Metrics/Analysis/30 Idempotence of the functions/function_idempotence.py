"""Idempotence of the functions behind the twelve results: called again, each gives the same output and changes nothing (2026-11-21).

Why: a result must depend only on the training copies, the code and the written decisions. If a function gave another
output on a second call, changed the table it was given, changed a file, or depended on what ran before it, then a
person who repeats the work could not tell a real difference from an accident of the run. The purpose, the scope and
the rules for extending these checks are in "Central script/Idempotence checks.md".

Scope: the functions through which every one of the twelve results passes, on the training copies they read.
    loader          health_data.load_training, for each training copy that the twelve comparisons ask for (the list is
                    recorded while adopted_jobs.jobs runs; it is not written by hand)
    comparisons     adopted_jobs.jobs (which calls chance_check.oregon_table, chance_check.build_jobs and
                    illinois_revisions.adjusted_jobs)
    numbers         adopted_jobs.difference, adopted_jobs.redraws, adopted_jobs.slope
Not in scope: the functions of the split pipeline (tested in "Data pipeline/test_pipeline_functions.py", groups U and D),
and the formulas of the lines at 5% (functions of numbers only, tested in "27 Lines at 5 percent/test_threshold_rule.py").

What is checked for a function (the function repeat_check):
    same output       two calls with the same input give the same output, bit for bit;
    input unchanged   the arrays given to the function have the same bytes after the calls as before;
    no hidden input   between the two calls the global random state of numpy is set to another value, so a function
                      that drew from it would give another output; the global state after a call is compared with before.
F0 shows on made-up functions that repeat_check reports a function that breaks each of these rules.

Reads the training copies of the Illinois and Oregon studies only, through health_data. The training copies are also
hashed (their bytes, not their values) before and after. No test copy is read. Prints counts and yes/no only, no data value.
Memory: a job holds a few arrays of at most some ten thousand numbers; 2,000 redrawn differences per job are held three
times at most (two calls and the reverse order), for one job at a time.
"""
from __future__ import annotations

import csv
import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "22 Replication check"))
import adopted_jobs as aj   # also puts the pipeline folder and the method folders on the import path
import numpy as np
import pandas as pd

import health_data as hd

RESULTS = []
BLOCK = 1 << 20
OTHER_STATE = 20261121   # the global random state of numpy is set to this between two calls; no number of the project is drawn from it


def report(ok: bool, test: str, claim: str, numbers: str) -> None:
    RESULTS.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'} | {test} | {claim} | {numbers}", flush=True)


def same(a, b) -> bool:
    """True if two outputs are equal bit for bit: arrays by type, shape and bytes (so a missing value equals a missing value), tables by pandas' equals, containers part by part. Pure."""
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


def arrays_of(data) -> list[np.ndarray]:
    """Every array inside a job's data (lists, tuples and dictionaries of arrays), in a fixed order. Pure."""
    if isinstance(data, np.ndarray):
        return [data]
    if isinstance(data, dict):
        return [x for k in sorted(data) for x in arrays_of(data[k])]
    if isinstance(data, (list, tuple)):
        return [x for part in data for x in arrays_of(part)]
    return []


def digest(arrays: list[np.ndarray]) -> str:
    """SHA-256 over type, shape and bytes of the arrays. Pure."""
    h = hashlib.sha256()
    for a in arrays:
        h.update(f"{a.dtype}|{a.shape}|".encode("utf-8"))
        h.update(np.ascontiguousarray(a).tobytes())
    return h.hexdigest()


def random_state() -> str:
    """The global random state of numpy as text."""
    kind, keys, pos, has_gauss, cached = np.random.get_state()
    return f"{kind}|{hashlib.sha256(keys.tobytes()).hexdigest()}|{pos}|{has_gauss}|{cached}"


def repeat_check(call, inputs: list[np.ndarray]) -> dict:
    """Call a function twice. {"same output", "input unchanged", "global random state untouched"}: each True or False."""
    before = digest(inputs)
    np.random.seed(OTHER_STATE)
    state = random_state()
    first = call()
    untouched = random_state() == state
    np.random.seed(OTHER_STATE + 1)   # another global state for the second call
    second = call()
    return {"same output": same(first, second), "input unchanged": digest(inputs) == before, "global random state untouched": untouched}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(BLOCK), b""):
            h.update(block)
    return h.hexdigest()


def recorded_hashes() -> dict[tuple[str, str], str]:
    """{(dataset, file name): SHA-256 recorded at the build} of the training copies, from split_files.csv."""
    with open(hd.SPLITS / "split_files.csv", encoding="utf-8", newline="") as fh:
        return {(r["dataset"], Path(r["path"]).name): r["sha256"] for r in csv.DictReader(fh) if r["role"] == "data copy" and r["split"] == "training"}


def all_three(checks: list[dict]) -> str:
    return " ".join(f"{name}={sum(c[name] for c in checks)} of {len(checks)}" for name in ("same output", "input unchanged", "global random state untouched"))


# F0  the check itself, on made-up functions and made-up numbers
made_up = np.arange(6, dtype="float64")
counter = []
def pure(): return made_up * 2.0
def remembers(): counter.append(1); return made_up * len(counter)             # the output depends on how often it was called
def changes_input(): made_up[0] += 1.0; return 1.0                            # the input is changed in place
def draws_globally(): return np.random.random(3)                              # draws from the global random state
def restores_input(): made_up[0] -= 2.0; return 1.0                           # (puts the made-up array back after changes_input ran twice)
r = [repeat_check(pure, [made_up]), repeat_check(remembers, [made_up]), repeat_check(changes_input, [made_up]), repeat_check(draws_globally, [made_up])]
restores_input()
ok = (all(r[0].values()) and not r[1]["same output"] and r[1]["input unchanged"] and not r[2]["input unchanged"] and not r[3]["same output"] and not r[3]["global random state untouched"]
      and same(float("nan"), float("nan")) and not same(1.0, 1) and not same(np.array([1.0]), np.array([1.0], dtype="float32")) and not same([1.0, 2.0], [1.0, 2.0000000000000004]))
report(ok, "F0", "the check passes a made-up pure function and reports three made-up functions that break a rule: one that remembers its calls, one that changes its input, one that draws from the global random state; outputs are compared bit for bit and by type",
       f"made-up functions={len(r)} reported={sum(not all(x.values()) for x in r)}")

# the training copies that the twelve comparisons ask for, recorded while the comparisons are built
asked = []
def recording_load(dataset: str, name: str) -> pd.DataFrame:
    asked.append((dataset, name))
    return hd.load_training(dataset, name)
jobs = aj.jobs(recording_load)
copies = sorted(set(asked))
recorded = recorded_hashes()
hashes_before = {c: sha256_file(hd.SPLITS / "training" / c[0] / c[1]) for c in copies}

# F1  the loader
equal = independent = 0
for dataset, name in copies:
    first, second = hd.load_training(dataset, name), hd.load_training(dataset, name)
    equal += same(first, second)
    first.iloc[:, 0] = first.iloc[::-1, 0].to_numpy()   # the first returned table is changed in place (its first column reversed) ...
    del first[first.columns[-1]]                        # ... and its last column removed ...
    independent += same(hd.load_training(dataset, name), second)   # ... and a third call must still give the table of the second call
    del first, second
report(equal == len(copies) and independent == len(copies), "F1", "the loader gives the same table on a second call, and a table that was changed after loading does not change what the next call gives",
       f"training copies asked for by the twelve comparisons={len(copies)} ({', '.join(d + '/' + n for d, n in copies)}) equal on a second call={equal} unaffected by a changed table={independent}")

# F2  the twelve comparisons, built twice
again = aj.jobs()
report(len(jobs) == 12 and same(jobs, again), "F2", "the twelve comparisons built a second time hold the same arrays, bit for bit, and the same descriptions (version, seed purpose, units, persons, household sizes used and left out)",
       f"comparisons={len(jobs)} arrays in them={sum(len(arrays_of(j['data'])) for j in jobs)} numbers in the arrays={sum(a.size for j in jobs for a in arrays_of(j['data']))}")

# F3  the difference;  F4  the redraws;  F5  the slope
d = [repeat_check(lambda j=j: aj.difference(j), arrays_of(j["data"])) for j in jobs]
report(all(all(x.values()) for x in d), "F3", "the difference of each comparison: same output on a second call, input unchanged, global random state untouched", all_three(d))
forward, r = {}, []
for j in jobs:
    r.append(repeat_check(lambda j=j: aj.redraws(j), arrays_of(j["data"])))
    forward[j["row"]] = (aj.difference(j), float(aj.redraws(j).std(ddof=1)))
report(all(all(x.values()) for x in r), "F4", "the 2,000 redrawn differences of each comparison: bit for bit the same on a second call although the global random state was set to another value in between, input unchanged, global random state untouched",
       all_three(r) + " redraws per call=2000")
s = [repeat_check(lambda j=j: aj.slope(j), arrays_of(j["data"])) for j in jobs]
report(all(all(x.values()) for x in s) and sum(aj.slope(j) is not None for j in jobs) == 4, "F5", "the slope on the earlier value (four comparisons have one): same output on a second call, input unchanged", all_three(s))

# F6  order of the calls
backward = {j["row"]: (aj.difference(j), float(aj.redraws(j).std(ddof=1))) for j in reversed(aj.jobs())}
report(all(same(forward[row], backward[row]) for row in forward), "F6", "difference and standard error of each comparison are bit for bit the same when the twelve are calculated in reverse order on comparisons built anew",
       f"comparisons equal={sum(same(forward[row], backward[row]) for row in forward)} of {len(forward)}")

# F7  these are the functions behind the saved results
with open(HERE.parent / "22 Replication check" / "reference_results.csv", encoding="utf-8", newline="") as fh:
    saved = {int(row["row"]): (row["difference"], row["standard_error"]) for row in csv.DictReader(fh)}
match = sum(saved.get(row) == (f"{diff:.6f}", f"{se:.6f}") for row, (diff, se) in forward.items())
report(match == 12 and len(saved) == 12, "F7", "difference and standard error from these calls, written with six decimals, equal the saved reference results", f"rows equal={match} of {len(saved)}")

# F8  no file changed
hashes_after = {c: sha256_file(hd.SPLITS / "training" / c[0] / c[1]) for c in copies}
report(hashes_after == hashes_before and all(hashes_after[c] == recorded.get(c) for c in copies), "F8", "the training copies have, before and after all calls, the SHA-256 recorded when they were built",
       f"training copies hashed={len(copies)} equal before and after={sum(hashes_after[c] == hashes_before[c] for c in copies)} equal to the record={sum(hashes_after[c] == recorded.get(c) for c in copies)}")

print(f"tests | total={len(RESULTS)} passed={sum(RESULTS)} failed={len(RESULTS) - sum(RESULTS)}")
sys.exit(0 if all(RESULTS) else 1)
