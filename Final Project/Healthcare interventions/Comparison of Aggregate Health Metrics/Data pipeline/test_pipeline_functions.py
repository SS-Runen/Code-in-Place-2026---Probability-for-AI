#!/usr/bin/env python3
"""Tests of the functions of split_pipeline.py and health_data.py.

U  pure functions: same input, same output, input left unchanged
D  determinism: the seed of the split is set in one place and used everywhere; no random number
   generator, clock or built-in hash() can change which rows go to which side
B  bounds on memory: chunk sizes, enforced limits, measured peak memory against a stated budget
L  the loader: the size limit, the chunked reader, the lock on the test copies, analysis seeds

Each line names the claim tested and the numbers found. Exit status 1 if any claim fails.

    python -I test_pipeline_functions.py --sandbox <new empty folder outside the project>

The sandbox is used for builds under different hash seeds (D6). Without --sandbox, D6 and the
memory measurement B4 are skipped and reported as skipped.
"""
from __future__ import annotations

import argparse
import ast
import csv
import hashlib
import importlib.util
import json
import math
import os
import random
import resource
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DOWNLOADS = HERE.parent.parent / "Data downloads"   # the originals lie beside the method folder, shared by all analysis methods
SPLITS = HERE.parent / "Data splits"
MEMORY_BUDGET_MB = 1024   # stated budget for one full run of "verify" on all datasets

RESULTS: list[bool] = []


def check(ok, check_id: str, label: str, data: str = "") -> None:
    RESULTS.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'} | {check_id} | {label} | {data}", flush=True)


def load(name: str):
    """Import a module of this folder by path (works under python -I)."""
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def stops(fn) -> bool:
    """True if fn() stops the pipeline (SystemExit)."""
    try:
        fn()
    except SystemExit:
        return True
    return False


# ---------------------------------------------------------------------------------------------
# U: pure functions
# ---------------------------------------------------------------------------------------------
def unit_tests(sp) -> None:
    cases = {93703.0: "93703", "093703": "93703", 7: "7", np.float32(1865.0): "1865", np.int16(-3): "-3"}
    wrong = [k for k, v in cases.items() if sp.canon_int(k) != v]
    refused = 0
    for bad in (1.5, float("nan"), "abc"):
        try:
            sp.canon_int(bad)
        except ValueError:
            refused += 1
    check(not wrong and refused == 3, "U1", "canon_int: whole numbers in any stored form give the same text; other values are refused",
          f"cases={len(cases)} wrong={len(wrong)} refused={refused} of 3")

    # U2: the whole-number formula against exact fractions, rounding half up
    wrong = 0
    fractions = [(1, 5), (3, 10), (1, 4), (1, 3), (1, 2)]
    for num, den in fractions:
        for n in range(0, 20001):
            exact = math.floor(Fraction(n * num, den) + Fraction(1, 2))
            wrong += sp.n_test_units(n, num, den) != exact
    check(wrong == 0, "U2", "n_test_units equals n x share rounded half up, computed with exact fractions",
          f"shares={len(fractions)} n=0..20000 values that differ={wrong}")

    k = sp.unit_key("s", "d", "u")
    same = k == hashlib.sha256(b"s|d|u").hexdigest()
    others = {sp.unit_key("t", "d", "u"), sp.unit_key("s", "e", "u"), sp.unit_key("s", "d", "v")}
    check(same and k not in others and len(others) == 3, "U3", "unit_key is the SHA-256 of 'salt|dataset|unit' and changes with each of the three",
          f"equal to hashlib={same} distinct keys after one change each={len(others)}")

    bad = [c for c in (1, 5, 89, 647, 5000, 2_000_000) if sp.rows_per_chunk(c) * c > sp.MAX_CHUNK_CELLS and sp.rows_per_chunk(c) != 1]
    check(not bad and sp.rows_per_chunk(10**9) == 1, "U4", "rows_per_chunk keeps rows x columns within MAX_CHUNK_CELLS (one row at least)",
          f"column counts tried=6 above the limit={len(bad)} limit={sp.MAX_CHUNK_CELLS}")

    at_limit = not stops(lambda: sp.check_limits(sp.MAX_ROWS_PER_FILE, sp.MAX_COLUMNS, "x"))
    over_rows = stops(lambda: sp.check_limits(sp.MAX_ROWS_PER_FILE + 1, 1, "x"))
    over_cols = stops(lambda: sp.check_limits(1, sp.MAX_COLUMNS + 1, "x"))
    check(at_limit and over_rows and over_cols, "U5", "check_limits passes at the limits and stops one above them",
          f"at limit passes={at_limit} one row above stops={over_rows} one column above stops={over_cols}")

    a = pd.DataFrame({"i": np.array([1, 2], dtype="int8"), "s": pd.array(["a", "b"], dtype="str")})
    b = pd.DataFrame({"i": np.array([1.0, np.nan], dtype="float32"), "s": pd.array(["c", "d"], dtype="str")})
    c = pd.DataFrame({"i": np.array([1.0, np.nan], dtype="float64"), "s": pd.array(["c", "d"], dtype="str")})
    t1 = sp.promote_types(sp.promote_types({}, a), b)
    t2 = sp.promote_types(sp.promote_types({}, pd.DataFrame({"i": np.array([1], dtype="int32"), "s": pd.array(["a"], dtype="str")})), c)
    cast = sp.cast_chunk(a, t1)
    check(t1 == {"i": "float32", "s": "str"} and t2 == {"i": "float64", "s": "str"} and str(cast.i.dtype) == "float32" and str(a.i.dtype) == "int8",
          "U6", "promote_types gives the common stored type; cast_chunk applies it and leaves its input unchanged",
          f"int8+float32={t1['i']} int32+float64={t2['i']} cast={cast.i.dtype} input still={a.i.dtype}")

    x = pd.DataFrame({"p": [1.0, np.nan, 3.0], "q": ["secretvalue", "b", "c"]})
    y = x.copy()
    y.loc[0, "q"] = "othersecret"
    msgs = [sp.difference_summary(x, y), sp.difference_summary(x, x.rename(columns={"p": "r"})), sp.difference_summary(x, x.iloc[:2]),
            sp.difference_summary(x, x.astype({"p": "float32"}))]
    leak = any("secret" in m for m in msgs)
    check(msgs[0] == "first column that differs=q cells that differ in it=1" and msgs[1] == "column names differ" and msgs[2] == "row counts differ"
          and msgs[3] == "stored type differs in column p" and not leak, "U7", "difference_summary locates a difference and prints no data value",
          f"messages checked={len(msgs)} contain a cell value={leak}")

    tags = {
        "oregon_puf/OHIE_Public_Use_Files/OHIE_Data/oregonhie_inperson_vars.dta": "data: split into training and test copies",
        "Illinois Workplace Wellness Study (GitHub)/reifjulian-illinois-wellness-data-d94e43c/data/csv/claims.csv": "data: rounded text copy of a split file, not split",
        "Seguro Popular Mexico (Harvard Dataverse)/rurBlockData.dta": "data: reference, not split",
        "Seguro Popular Mexico (Harvard Dataverse)/replicatelancet.tar.gz": "archive (not opened by the pipeline)",
        "113767-V1/LICENSE.txt": "documentation",
        "113767-V1/Smoking-Cessation--CARES----edited/AEJ-APP-2009-0213_Code-edited.do": "code (not run)",
        "oregon_puf/__MACOSX/x/._y.dta": "system file",
        "Some new folder/new_data.dta": "data: UNCLASSIFIED",
    }
    wrong = [p for p, t in tags.items() if sp.classify_file(p)[1] != t]
    check(not wrong, "U8", "classify_file gives the expected tag for one path of each kind", f"paths={len(tags)} wrong={len(wrong)}")

    pairs = pd.DataFrame({"unit_id": [f"u{i}" for i in range(50)] * 2, "stratum": (["a"] * 30 + ["b"] * 20) * 2}).astype("object")
    before = pairs.copy()
    r1 = sp.assign_units(pairs, "d", "salt", 1, 5)
    r2 = sp.assign_units(pairs, "d", "salt", 1, 5)
    check(pairs.equals(before) and r1.equals(r2) and len(r1) == 50 and int((r1.split == "test").sum()) == 6 + 4, "U9",
          "assign_units leaves its input unchanged, repeats its output, and takes n/5 test units per stratum",
          f"input unchanged={pairs.equals(before)} outputs equal={r1.equals(r2)} units={len(r1)} test units={int((r1.split == 'test').sum())}")


# ---------------------------------------------------------------------------------------------
# D: determinism and seeds
# ---------------------------------------------------------------------------------------------
PIPELINE_MODULES = ("split_pipeline.py", "health_data.py", "open_test_set.py")
FORBIDDEN_IMPORTS = {"random", "secrets", "uuid", "time"}
CLOCK_ALLOWED_IN = {"cmd_build", "main"}        # the build time stamp and the opening log entry
NUMPY_RANDOM_ALLOWED_IN = {"analysis_rng"}      # the one seeded generator for analysis


def scan_source(source: str) -> list[str]:
    """Uses of uncontrolled randomness, clocks or hash() in Python source text. Pure.

    Returns a list of findings; empty if none. Looked for: imports of random, secrets, uuid, time;
    calls of the built-in hash(); os.urandom; numpy.random outside analysis_rng; a clock read
    (datetime.now, today, utcnow) outside the functions that write a time stamp.
    """
    tree = ast.parse(source)
    found: list[str] = []
    parents: dict[ast.AST, str] = {}   # node -> name of the outermost function that contains it
    for fn in ast.walk(tree):
        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for child in ast.walk(fn):
                parents.setdefault(child, fn.name)
    for node in ast.walk(tree):
        where = parents.get(node, "module level")
        if isinstance(node, ast.Import):
            found += [f"import {a.name}" for a in node.names if a.name.split(".")[0] in FORBIDDEN_IMPORTS]
        elif isinstance(node, ast.ImportFrom):
            if (node.module or "").split(".")[0] in FORBIDDEN_IMPORTS:
                found.append(f"from {node.module} import")
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "hash":
            found.append(f"hash() in {where}")
        elif isinstance(node, ast.Attribute):
            text = ast.unparse(node)
            if text in ("os.urandom",):
                found.append(f"{text} in {where}")
            if text in ("np.random", "numpy.random") and where not in NUMPY_RANDOM_ALLOWED_IN:
                found.append(f"{text} in {where}")
            if node.attr in ("now", "today", "utcnow") and where not in CLOCK_ALLOWED_IN:
                found.append(f"clock read .{node.attr} in {where}")
    return found


def determinism_tests(sp, hd, sandbox: Path | None) -> None:
    findings = {m: scan_source((HERE / m).read_text(encoding="utf-8")) for m in PIPELINE_MODULES}
    total = sum(len(v) for v in findings.values())
    check(total == 0, "D1", "the pipeline and loader code holds no random import, no hash() call, no unseeded generator and no clock read outside the two time stamps",
          f"files scanned={len(findings)} findings={total}" + (f" first={[v[0] for v in findings.values() if v][0]}" if total else ""))
    # the scanner itself must be able to find each kind of thing (made-up source text, used only here)
    planted = {"import random": "import random\n", "hash()": "def f(x):\n    return hash(x)\n", "np.random": "import numpy as np\ndef f():\n    return np.random.rand()\n",
               "clock": "import datetime\ndef f():\n    return datetime.datetime.now()\n", "os.urandom": "import os\ndef f():\n    return os.urandom(4)\n",
               "from secrets": "from secrets import token_hex\n"}
    caught = sum(1 for src in planted.values() if scan_source(src))
    check(caught == len(planted), "D1s", "the scanner of D1 reports each of six planted uses in made-up source text", f"planted={len(planted)} reported={caught}")

    # D2: one definition of the seed; the build record holds the same value
    sources = {p.name: p.read_text(encoding="utf-8") for p in sorted(HERE.glob("*.py"))}
    literal = '"' + sp.SALT + '"'
    places = {n: s.count(literal) for n, s in sources.items() if s.count(literal)}
    info = json.loads((SPLITS / "build_info.json").read_text(encoding="utf-8"))
    check(places == {"split_pipeline.py": 1} and info["salt"] == sp.SALT and info["test_fraction"] == f"{sp.TEST_NUM}/{sp.TEST_DEN}", "D2",
          "the split seed text is written once in the code, and the build record holds the same seed and test share",
          f"files holding the text={places} build record equal={info['salt'] == sp.SALT} test share recorded={info['test_fraction']}")

    # D3: the stored assignment of every dataset is reproduced whatever the order of rows, the number of repeats, or the global random state
    wrong = runs = 0
    for name in info["datasets"]:
        with open(SPLITS / "units" / f"{name}.units.csv", encoding="utf-8", newline="") as fh:
            stored = [tuple(r.values()) for r in csv.DictReader(fh)]
        base = [(u, s) for u, s, _, _ in stored]
        for trial in range(4):
            rows = list(base) + (list(base[: len(base) // 3]) if trial % 2 else [])   # with and without repeated rows
            random.Random(1000 + trial).shuffle(rows)                                  # seeded shuffle of the input order
            random.seed(trial)                                                         # different global random states
            np.random.seed(trial)
            fresh = sp.assign_units(pd.DataFrame(rows, columns=["unit_id", "stratum"]).astype("object"), name, info["salt"], sp.TEST_NUM, sp.TEST_DEN)
            wrong += stored != [tuple(map(str, t)) for t in fresh.itertuples(index=False)]
            runs += 1
    check(wrong == 0, "D3", "assign_units reproduces every stored unit table from shuffled and repeated rows under different global random states",
          f"datasets={len(info['datasets'])} runs={runs} runs that differ={wrong}")

    # D4: the seed is used: another seed text gives another split of the same sizes
    name = "oregon_health_insurance"
    with open(SPLITS / "units" / f"{name}.units.csv", encoding="utf-8", newline="") as fh:
        stored = list(csv.DictReader(fh))
    pairs = pd.DataFrame([(r["unit_id"], r["stratum"]) for r in stored], columns=["unit_id", "stratum"]).astype("object")
    other = sp.assign_units(pairs, name, info["salt"] + "-other", sp.TEST_NUM, sp.TEST_DEN)
    side_a = {r["unit_id"]: r["split"] for r in stored}
    moved = sum(1 for u, s in zip(other.unit_id, other.split) if side_a[u] != s)
    same_sizes = int((other.split == "test").sum()) == sum(1 for r in stored if r["split"] == "test")
    expected = 2 * 0.2 * 0.8 * len(stored)   # units that change side if the two splits are unrelated
    check(same_sizes and 0.9 * expected < moved < 1.1 * expected, "D4", "another seed text gives a different split with the same sizes; the number of units that change side is within 10% of 2 x 0.2 x 0.8 x units",
          f"units={len(stored)} changed side={moved} expected about={expected:.0f} same test size={same_sizes}")

    # D5: analysis seeds
    s1, s2 = hd.analysis_seed("bootstrap A"), hd.analysis_seed("bootstrap B")
    np.random.seed(1)
    d1 = hd.analysis_rng("bootstrap A").random(5)
    np.random.seed(2)
    random.seed(99)
    d2 = hd.analysis_rng("bootstrap A").random(5)
    d3 = hd.analysis_rng("bootstrap B").random(5)
    refused = False
    try:
        hd.analysis_seed("  ")
    except ValueError:
        refused = True
    check(s1 == hd.analysis_seed("bootstrap A") and s1 != s2 and np.array_equal(d1, d2) and not np.array_equal(d1, d3) and refused, "D5",
          "analysis_rng gives the same numbers for the same purpose whatever the global random state, other numbers for another purpose, and refuses an empty purpose",
          f"same purpose equal={np.array_equal(d1, d2)} other purpose equal={np.array_equal(d1, d3)} empty purpose refused={refused}")

    # D6: full builds in separate processes under different hash seeds give the same files
    if sandbox is None:
        print("SKIP | D6 | builds under different Python hash seeds give byte-identical files | no --sandbox given")
        return
    names = {"uganda_hiv_retesting": "Chamie 2021 Uganda (Harvard Dataverse)", "in_it_to_quit": "I2Q - Dataverse Files",
             "nhanes_2017_2018": "NHANES 2017-2018 (CDC NCHS)", "rand_hie_extract": "RAND HIE teaching extract (Rdatasets)"}
    dl = sandbox / "downloads"
    for folder in names.values():
        shutil.copytree(DOWNLOADS / folder, dl / folder)
    seeds = ["0", "1", "2", "4294967295"]
    records = []
    for seed in seeds:
        out = sandbox / f"splits_hashseed_{seed}"
        env = dict(os.environ, PYTHONHASHSEED=seed)
        # -s -P -B without -E: the hash seed variable must reach the child process
        cmd = [sys.executable, "-s", "-P", "-B", str(HERE / "split_pipeline.py")]
        ok = subprocess.run(cmd + ["baseline", "--downloads", str(dl), "--splits", str(out)], env=env, capture_output=True, text=True).returncode == 0
        ok = ok and subprocess.run(cmd + ["build", "--downloads", str(dl), "--splits", str(out), "--only", ",".join(names)], env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL).returncode == 0   # no input since 2026-11-22: a question of the build counts as denied at once
        with open(out / "split_files.csv", encoding="utf-8", newline="") as fh:
            records.append((ok, [(r["path"], r["sha256"]) for r in csv.DictReader(fh)]))
    with open(SPLITS / "split_files.csv", encoding="utf-8", newline="") as fh:
        project = {r["path"]: r["sha256"] for r in csv.DictReader(fh) if r["dataset"] in names}
    all_ok = all(ok for ok, _ in records)
    same = all(rec == records[0][1] for _, rec in records)
    same_as_project = dict(records[0][1]) == project
    check(all_ok and same and same_as_project, "D6", "builds in separate processes under four Python hash seeds give byte-identical files, equal to the files of the project build",
          f"hash seeds={','.join(seeds)} builds without a failed check={sum(ok for ok, _ in records)} files per build={len(records[0][1])} all equal={same} equal to project build={same_as_project}")


# ---------------------------------------------------------------------------------------------
# B: bounds on memory
# ---------------------------------------------------------------------------------------------
def bound_tests(sp, sandbox: Path | None) -> None:
    # B1: every chunk of the two widest and the longest table files stays within the cell limit
    files = [("stata", DOWNLOADS / "Seguro Popular Mexico (Harvard Dataverse)/ALL.dta"),
             ("stata", DOWNLOADS / "oregon_puf/OHIE_Public_Use_Files/OHIE_Data/oregonhie_survey12m_vars.dta"),
             ("xport", DOWNLOADS / "NHANES 2017-2018 (CDC NCHS)/BIOPRO_J.xpt")]
    worst = chunks = 0
    rows_ok = True
    for kind, path in files:
        rows, cols = sp.table_shape(path, kind)
        seen = 0
        for chunk in sp.iter_table(path, kind):
            worst = max(worst, chunk.shape[0] * chunk.shape[1])
            seen += len(chunk)
            chunks += 1
        rows_ok &= seen == rows
    check(worst <= sp.MAX_CHUNK_CELLS and rows_ok and chunks > len(files), "B1", "every chunk read from three large table files holds at most MAX_CHUNK_CELLS cells, and the chunks add up to all rows",
          f"files={len(files)} chunks={chunks} largest chunk cells={worst} limit={sp.MAX_CHUNK_CELLS} all rows seen={rows_ok}")

    # B2: the limits are enforced before data is read (limits lowered for the test, then restored)
    path = DOWNLOADS / "I2Q - Dataverse Files/data/I2Q_Tables_Data.dta"
    text = DOWNLOADS / "RAND HIE teaching extract (Rdatasets)/RandHIE.csv"
    keep = (sp.MAX_ROWS_PER_FILE, sp.MAX_LINE_BYTES, sp.MAX_ROWS_PER_DATASET)
    try:
        sp.MAX_ROWS_PER_FILE = 10
        too_many_rows = stops(lambda: sp.check_limits(*sp.table_shape(path, "stata"), "x", max_rows=sp.MAX_ROWS_PER_FILE))
        sp.MAX_ROWS_PER_FILE = keep[0]
        sp.MAX_LINE_BYTES = 20
        long_line = stops(lambda: next(sp.iter_lines(text)))
        sp.MAX_LINE_BYTES = keep[1]
        sp.MAX_ROWS_PER_DATASET = 100
        big_dataset = stops(lambda: sp.resolve_dataset(DOWNLOADS, sp.BY_NAME["in_it_to_quit"], sp.SALT, sp.TEST_NUM, sp.TEST_DEN))
    finally:
        sp.MAX_ROWS_PER_FILE, sp.MAX_LINE_BYTES, sp.MAX_ROWS_PER_DATASET = keep
    check(too_many_rows and long_line and big_dataset, "B2", "a file above the row limit, a line above the line limit and a dataset above the dataset limit each stop the pipeline",
          f"row limit stops={too_many_rows} line limit stops={long_line} dataset limit stops={big_dataset}")

    # B3: all current files are inside the limits, with the margin printed
    most_rows = most_cols = most_total = 0
    for ds in sp.DATASETS:
        total = 0
        for f in ds.files:
            rows, cols = sp.table_shape(DOWNLOADS / ds.folder / f.rel, f.kind)
            most_rows, most_cols, total = max(most_rows, rows), max(most_cols, cols), total + rows
        most_total = max(most_total, total)
    check(most_rows <= sp.MAX_ROWS_PER_FILE and most_cols <= sp.MAX_COLUMNS and most_total <= sp.MAX_ROWS_PER_DATASET, "B3",
          "the largest current file and dataset are inside the limits",
          f"most rows in a file={most_rows} limit={sp.MAX_ROWS_PER_FILE} | most columns={most_cols} limit={sp.MAX_COLUMNS} | most rows in a dataset={most_total} limit={sp.MAX_ROWS_PER_DATASET}")

    # B4: measured peak memory of a full verify run against the stated budget
    if sandbox is None:
        print("SKIP | B4 | peak memory of a full verify run is within the stated budget | no --sandbox given")
        return
    r = subprocess.run([sys.executable, "-I", "-B", str(HERE / "split_pipeline.py"), "verify"], capture_output=True, text=True)
    peak_mb = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024   # kilobytes on Linux; the largest child so far
    check(r.returncode == 0 and peak_mb <= MEMORY_BUDGET_MB, "B4", "a full verify run passes and its peak memory is within the stated budget",
          f"exit={r.returncode} peak memory={peak_mb:.0f} MB budget={MEMORY_BUDGET_MB} MB")


# ---------------------------------------------------------------------------------------------
# L: the loader
# ---------------------------------------------------------------------------------------------
def loader_tests(hd) -> None:
    ds, name = "kenya_malaria_subsidy", "ACT_PharmLogPos_FINAL_pub.csv"
    rows, cols = hd.shape("training", ds, name)
    refused = False
    try:
        hd.load_training(ds, name, max_cells=rows * cols - 1)
    except MemoryError:
        refused = True
    whole = hd.load_training(ds, name, max_cells=rows * cols)
    check(refused and whole.shape == (rows, cols), "L1", "load_training refuses a table one cell above max_cells and loads it at the limit",
          f"rows={rows} columns={cols} refused one below={refused} loaded shape={whole.shape}")

    parts = list(hd.iter_training(ds, name, chunk_cells=20_000))
    largest = max(p.shape[0] * p.shape[1] for p in parts)
    joined = pd.concat(parts, ignore_index=True)
    same = True
    try:
        pd.testing.assert_frame_equal(whole, joined, check_exact=True)
    except AssertionError:
        same = False
    check(largest <= 20_000 and len(parts) > 1 and same, "L2", "iter_training gives chunks within the asked size that together equal load_training",
          f"chunks={len(parts)} largest chunk cells={largest} asked limit=20000 equal to whole table={same}")

    fw = "NHANES_2017_2018_MORT_2019_PUBLIC.dat"
    a = hd.load_training("nhanes_2017_2018", fw)
    b = pd.concat(list(hd.iter_training("nhanes_2017_2018", fw, chunk_cells=4_000)), ignore_index=True)
    t = hd.load_training("rand_hie_extract", "RandHIE.csv")
    u = pd.concat(list(hd.iter_training("rand_hie_extract", "RandHIE.csv", chunk_cells=50_000)), ignore_index=True)
    check(a.equals(b) and t.equals(u) and a.shape == hd.shape("training", "nhanes_2017_2018", fw) and t.shape == hd.shape("training", "rand_hie_extract", "RandHIE.csv"),
          "L3", "the two text formats (fixed width, comma separated) read the same whole and in chunks, with the recorded shape",
          f"fixed-width shape={a.shape} equal={a.equals(b)} | csv shape={t.shape} equal={t.equals(u)}")

    locked = 0
    f = hd.files()
    datasets = sorted(set(f.dataset))
    for d in datasets:
        n = f[(f.dataset == d) & (f.split == "test")].name.iloc[0]
        try:
            hd.load_test(d, n)
        except PermissionError:
            locked += 1
    opened = len(hd.opening_log())
    check(locked == len(datasets) - len(set(hd.opening_log().dataset)), "L4", "load_test refuses every dataset that has no entry in the opening log",
          f"datasets={len(datasets)} refused={locked} entries in the opening log={opened}")

    too_big = [(r.dataset, r["name"]) for _, r in f[f.split == "training"].iterrows()
               if math.prod(hd.shape("training", r.dataset, r["name"])) > hd.MAX_LOAD_CELLS]
    print(f"INFO | L5 | training copies above the default size limit of load_training (to be read with iter_training) | copies={len(too_big)} names={[n for _, n in too_big]}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sandbox", type=Path)
    a = ap.parse_args()
    sandbox = None
    if a.sandbox:
        sandbox = a.sandbox.resolve()
        project = HERE.parent.resolve()
        if sandbox == project or project in sandbox.parents or sandbox in project.parents:
            raise SystemExit("STOP: the sandbox must be outside the project folder")
        if sandbox.exists() and any(sandbox.iterdir()):
            raise SystemExit("STOP: the sandbox folder must be new or empty")
    sp, hd = load("split_pipeline"), load("health_data")
    unit_tests(sp)
    determinism_tests(sp, hd, sandbox)
    bound_tests(sp, sandbox)
    loader_tests(hd)
    print(f"results | total={len(RESULTS)} passed={sum(RESULTS)} failed={len(RESULTS) - sum(RESULTS)}")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
