"""Tests of the central script aggregate_comparison.py and of disk_state.py (2026-11-21).

No data file is read. The folders and files in T6 to T10 are made up for the tests, in a temporary folder outside the
project that is deleted at the end. T11 hashes one record file of the project (the opening log, which holds no data)
to show that it is not written to. T12 only looks whether files exist. Exit status 1 if a test fails.
"""
from __future__ import annotations

import contextlib
import csv
import io
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import aggregate_comparison as ac   # also puts this folder and the replication tools on the import path
import disk_state as ds
import replication_check as rc

RESULTS = []


def report(ok: bool, test: str, claim: str, numbers: str) -> None:
    RESULTS.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'} | {test} | {claim} | {numbers}")


def printed(call) -> tuple[int, str]:
    """(exit status, printed text) of a call; the text of these calls is a few lines."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        status = call()
    return status, out.getvalue()


def refuses(call) -> bool:
    try:
        call()
    except ValueError:
        return True
    return False


TABLE = (("01 first", "a.py", ()), ("01 first", "b.py", ()), ("02 second", "a.py", ("x",)), ("10 tenth", "c.py", ()), ("11 eleventh", "test_d.py", ()), ("11 eleventh", "d.py", ("x", "y")))

# T1
report(ac.select(TABLE) == list(TABLE), "T1", "a request without steps and limits names every row, in the table's order", f"rows={len(ac.select(TABLE))} of {len(TABLE)}")

# T2
got = ac.select(TABLE, ("1", "11/d.py"))
report(got == [TABLE[0], TABLE[1], TABLE[5]] and ac.select(TABLE, ("01",)) == [TABLE[0], TABLE[1]] and ac.select(TABLE, ("10",)) == [TABLE[3]], "T2",
       "a folder number names all scripts of that folder and no folder whose number only begins with it; number/script names one script; a leading zero is allowed", f"rows={[r[0][:2] + '/' + r[1] for r in got]}")

# T3
got = ac.select(TABLE, (), 2, 10)
report(got == [TABLE[2], TABLE[3]] and ac.select(TABLE, ("1", "2", "11"), 2, None) == [TABLE[2], TABLE[4], TABLE[5]], "T3", "lowest and highest folder number bound the rows, alone and together with steps", f"rows={len(got)}")

# T4
r = [refuses(lambda: ac.select(TABLE, ("3",))), refuses(lambda: ac.select(TABLE, ("11/zz.py",))), refuses(lambda: ac.select(TABLE, ("1", "99")))]
report(all(r), "T4", "a step that matches no row is refused, also when another step of the request matches", f"refused={sum(r)} of 3")

# T5
before = {("a", "x"): (1, "h1"), ("a", "y"): (2, "h2"), ("b", "x"): (3, "h3")}
after = {("a", "x"): (1, "h1"), ("a", "y"): (2, "OTHER"), ("b", "z"): (3, "h3")}
got = ds.compare_fingerprints(before, after)
report(got == ([("b", "z")], [("b", "x")], [("a", "y")]) and ds.compare_fingerprints(before, dict(before)) == ([], [], []), "T5", "two fingerprints: new, gone and changed files are named; equal fingerprints give nothing", f"new={got[0]} gone={got[1]} changed={got[2]}")

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)

    # T6
    root = tmp / "tree"
    (root / "sub" / "__pycache__").mkdir(parents=True)
    (root / "one.txt").write_bytes(b"abc")
    (root / "sub" / "two.txt").write_bytes(b"")
    (root / "sub" / "__pycache__" / "x.pyc").write_bytes(b"cache")
    fp = ds.fingerprint({"made up": root, "absent": tmp / "nothing"})
    expected = {("made up", "one.txt"): (3, "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"), ("made up", "sub/two.txt"): (0, "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")}
    report(fp == expected, "T6", "a fingerprint holds size and SHA-256 of each file (the two published SHA-256 of 'abc' and of nothing), leaves cache folders out and ignores an absent folder", f"files={len(fp)}")

    # made-up split folder: two data copies, one row map, a schema, a build record, an opening log
    splits = tmp / "method" / "Data splits"
    for rel, content in (("training/demo/t.csv", b"a,b\n1,2\n3,4\n"), ("test (locked)/demo/t.csv", b"a,b\n5,6\n"), ("row_maps/demo/t.csv.rows.csv", b"orig_row\n0\n1\n2\n")):
        (splits / rel).parent.mkdir(parents=True, exist_ok=True)
        (splits / rel).write_bytes(content)
    (splits / "schemas" / "demo").mkdir(parents=True)
    (splits / "schemas" / "demo" / "t.csv.schema.json").write_text(json.dumps({"columns": [{"name": "a"}, {"name": "b"}]}), encoding="utf-8")
    (splits / "build_info.json").write_text(json.dumps({"built_at": "made up", "datasets": ["demo", "other"]}), encoding="utf-8")
    (splits / "test_set_opening_log.csv").write_text("opened_at,dataset,reason\nmade up,other,made up\n", encoding="utf-8")
    with open(splits / "split_files.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["dataset", "source_file", "split", "role", "path", "rows", "bytes", "sha256"])
        for side, rel, role, rows in (("training", "training/demo/t.csv", "data copy", 2), ("test", "test (locked)/demo/t.csv", "data copy", 1), ("", "row_maps/demo/t.csv.rows.csv", "row map", 3)):
            w.writerow(["demo", "src.dta", side, role, rel, rows, (splits / rel).stat().st_size, ds.sha256_file(splits / rel)])

    # T7
    record = tmp / "record.csv"
    fp = ds.fingerprint({"Data splits": splits})
    n = ds.write_fingerprint(record, fp, "Data splits", splits)
    with open(record, encoding="utf-8", newline="") as fh:
        table = {row["path"]: row for row in csv.DictReader(fh)}
    ok = ds.read_fingerprint(record) == fp and n == len(fp) and (table["training/demo/t.csv"]["rows"], table["training/demo/t.csv"]["columns"]) == ("2", "2") and (table["row_maps/demo/t.csv.rows.csv"]["rows"], table["row_maps/demo/t.csv.rows.csv"]["columns"]) == ("3", "") and table["build_info.json"]["rows"] == ""
    report(ok, "T7", "a written record reads back as the same fingerprint; a data copy carries its rows and columns, a row map its rows, another file neither", f"lines={n}")

    # T8
    lines = list(ds.copies_lines(splits, True, True))
    (splits / "training" / "demo" / "t.csv").write_bytes(b"a,b\n1,2\n3,5\n")   # one made-up value changed, same size
    damaged = list(ds.copies_lines(splits, True, True))
    ok = ("data copies | demo | training | files recorded=1 present=1 rows=2 bytes recorded=12 bytes on disk=12" in lines and lines[-1].endswith("with another SHA-256 than recorded=0")
          and damaged[-1].endswith("with another SHA-256 than recorded=1") and sum("equal=NO" in ln for ln in damaged) == 1 and sum("equal=NO" in ln for ln in lines) == 0)
    report(ok, "T8", "the description of the copies gives files, rows and bytes per side; a copy with one changed value and the same size is found by its hash, and only it", f"lines={len(lines)}")
    (splits / "training" / "demo" / "t.csv").write_bytes(b"a,b\n1,2\n3,4\n")

    # T9
    states = [ds.split_state(splits), ds.split_state(tmp / "nothing")]
    only_records = tmp / "records only"
    only_records.mkdir()
    (only_records / "build_info.json").write_text(json.dumps({"built_at": "made up", "datasets": []}), encoding="utf-8")
    states.append(ds.split_state(only_records))
    locks = list(ds.lock_lines(splits))
    report(states == ["copies present", "empty", "records only"] and locks == ["test set | demo | locked", "test set | other | opened, log entries=1"], "T9",
           "the three states of a split folder are told apart, and a dataset is opened exactly when the opening log names it", f"states={states}")

    # T10  the extraction segment on the made-up folders: it decides, and it starts nothing and writes nothing
    saved = (ac.SPLITS, ac.DOWNLOADS)
    try:
        ac.SPLITS, ac.DOWNLOADS = splits, tmp / "no downloads"
        a = ac.argparse.Namespace(only="", rebuild_into=None, hash=False, files=False)
        state_before = ds.fingerprint({"t": tmp})
        s1, text1 = printed(lambda: ac.extract(a))
        ac.SPLITS = only_records
        s2, text2 = printed(lambda: ac.extract(a))
        ac.SPLITS = splits
        a.rebuild_into = tmp / "method"       # exists already
        s3, text3 = printed(lambda: ac.extract(a))
        a.rebuild_into = ac.HERE / "new folder inside the project"
        s4, text4 = printed(lambda: ac.extract(a))
        untouched = ds.fingerprint({"t": tmp}) == state_before and not a.rebuild_into.exists()
    finally:
        ac.SPLITS, ac.DOWNLOADS = saved
    ok = (s1, s2, s3, s4) == (0, 2, 2, 2) and "decision | skip" in text1 and "decision | stop" in text2 and "decision | stop" in text3 and "decision | stop" in text4 and untouched
    report(ok, "T10", "extraction: existing copies are described and skipped; records without copies, an existing rebuild folder and a rebuild folder inside the project stop it; no file is written in any of the four cases",
           f"exit status={(s1, s2, s3, s4)} files unchanged={untouched}")

# T11
log = ac.SPLITS / "test_set_opening_log.csv"
before = ds.sha256_file(log) if log.is_file() else ""
s1, text1 = printed(lambda: ac.main(["open-test-set", "--dataset", "illinois_wellness", "--reason", "made up for a test"]))
s2, text2 = printed(lambda: ac.main(["open-test-set"]))
after = ds.sha256_file(log) if log.is_file() else ""
report((s1, s2) == (2, 2) and "decision | not run" in text1 and "decision | not run" in text2 and before == after, "T11",
       "without the typed flag --student-decision nothing is opened, with or without a dataset and a reason, and the opening log keeps its SHA-256", f"exit status={(s1, s2)} log unchanged={before == after}")

# T12
missing = [f"{folder}/{script}" for folder, script, _ in rc.SCRIPTS if not (ac.ANALYSIS / folder / script).is_file()]
group_ok = all(ac.select(rc.SCRIPTS, steps) for steps in ac.GROUPS.values())
targets = [ac.PIPELINE / n for n in ("split_pipeline.py", "open_test_set.py", "test_split_checks.py", "test_pipeline_functions.py", "check_readme_numbers.py")] + [ac.TOOLS / "compare_split_records.py", ac.TEST_RULE / "apply_test_rule.py"]
absent = [p.name for p in targets if not p.is_file()]
report(not missing and group_ok and not absent and all(callable(f) for f, _ in ac.SEGMENTS.values()), "T12",
       "every script of the table and every script a segment starts exists at the place the central script uses; every named group names existing steps", f"scripts in the table={len(rc.SCRIPTS)} missing={len(missing)} segment targets={len(targets)} absent={len(absent)} segments={len(ac.SEGMENTS)}")

# T13
r = [ac.outside_project(Path("/tmp/somewhere")), not ac.outside_project(ac.HERE), not ac.outside_project(ac.HERE.parent), not ac.outside_project(ac.HERE.parent.parent), not ac.outside_project(ac.HERE / "x" / "y"), not ac.outside_project(ac.DOWNLOADS / "x")]
report(all(r), "T13", "a folder counts as outside the project unless it is the project folder, lies in it (the downloads folder included) or contains it", f"cases right={sum(r)} of 6")

# T15
wider = TABLE + (("12 twelfth", "e.py", ("z", "x")),)
got = [ac.scope(TABLE, ("2",)), ac.scope(TABLE, ("2", "11")), ac.scope(TABLE, ("1", "10")), ac.scope(wider, ("11", "12"))]
real = ac.scope(rc.SCRIPTS, ac.GROUPS[ac.RESULT_CHAIN])
report(got == [("x",), ("x", "y"), (), ("x", "y", "z")] and real == ("illinois_wellness", "oregon_health_insurance"), "T15",
       "the datasets in use are worked out from the script table: those the named steps read and no other; a step added to the table that reads a further dataset widens them; for the chain behind the present results they are the two studies of the question",
       f"made-up cases right={sum(g == e for g, e in zip(got, [('x',), ('x', 'y'), (), ('x', 'y', 'z')]))} of 4 datasets in use={real}")

# T14
s, text = printed(lambda: ac.main(["analysis", "--steps", "999"]))
report(s == 2 and text.startswith("decision | stop | no such step: 999"), "T14", "a request for a step that does not exist stops with status 2 before any script is started", f"exit status={s}")

print(f"tests | total={len(RESULTS)} passed={sum(RESULTS)} failed={len(RESULTS) - sum(RESULTS)}")
sys.exit(0 if all(RESULTS) else 1)
