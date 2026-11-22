"""Tests of the central script aggregate_comparison.py and of disk_state.py (2026-11-21).

No data file is read. The folders and files in T6 to T10 and in T17 are made up for the tests, in a temporary folder
outside the project that is deleted at the end. T11 hashes one record file of the project (the opening log, which
holds no data) to show that it is not written to. T12 only looks whether files exist. T16 and T17 (added 2026-11-22)
test the saving and comparing of the test-side outputs on made-up text and on a made-up program that reads nothing.
T18 and T19 (added 2026-11-22, after a repeat from a fresh clone) test, on made-up folders and made-up parts, that the
tests of the pipeline are not started where a dataset they need is absent, and how "all" forms its exit status; T18
also loads the pipeline's table of datasets from "Data pipeline/split_pipeline.py", which opens no data file.
Exit status 1 if a test fails.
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

# T16  which lines of a test-side output are compared
made_up = "state | a | opened\nopening logged | 2000-01-01 00:00 | a | one reason\nrow | 1.5\n opening logged | not at the start of the line\n"
other_opening = made_up.replace("2000-01-01 00:00 | a | one reason", "2001-02-03 04:05 | a | another reason")
report(ac.comparable(made_up) == ["state | a | opened", "row | 1.5", " opening logged | not at the start of the line"] and ac.comparable(made_up) == ac.comparable(other_opening)
       and ac.comparable(made_up) != ac.comparable(made_up.replace("1.5", "1.6")) and ac.comparable("") == [], "T16",
       "two test-side outputs count as equal when only the time and the reason of an opening differ, and as different when a number differs; a line is left out only if it begins with the words of the opening log",
       f"lines compared={len(ac.comparable(made_up))} of {len(made_up.splitlines())}")

# T17  the test side: saving, comparing, refusing, on a made-up program that reads nothing
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    program = "import sys\nfrom pathlib import Path\nstatus = int(Path('status.txt').read_text())\nif status == 2:\n    print('state | made up | locked')\n    sys.exit(2)\nprint('opening logged | ' + Path('opening.txt').read_text())\nprint('row | 1 | made-up number | 2.500')\nsys.exit(status)\n"
    for name in ("first", "second"):
        (tmp / name).mkdir()
        (tmp / name / "made_up.py").write_text(program, encoding="utf-8")
        (tmp / name / "status.txt").write_text("0", encoding="utf-8")
        (tmp / name / "opening.txt").write_text("one time | one reason", encoding="utf-8")
    saved_table, saved_here = ac.TEST_SIDE, ac.HERE
    try:
        ac.TEST_SIDE, ac.HERE = ((tmp / "first", "made_up.py", "saved first.txt"), (tmp / "second", "made_up.py", "saved second.txt")), tmp
        files = lambda: sorted(p.name for p in tmp.rglob("saved *.txt"))
        s1, text1 = printed(lambda: ac.test_side(False, False, True))                       # nothing saved yet: runs, compares nothing
        none_yet = files() == []
        s2, text2 = printed(lambda: ac.test_side(True, False, False))                       # saves
        saved_text = (tmp / "first" / "saved first.txt").read_text(encoding="utf-8")
        s3, text3 = printed(lambda: ac.test_side(False, False, False))                      # compares: the same
        for name in ("first", "second"):
            (tmp / name / "opening.txt").write_text("another time | another reason", encoding="utf-8")
        s4, text4 = printed(lambda: ac.test_side(False, False, False))                      # another opening: still the same
        s5, text5 = printed(lambda: ac.test_side(True, False, False))                       # a second save without --replace is refused ...
        kept = (tmp / "first" / "saved first.txt").read_text(encoding="utf-8") == saved_text   # ... and the saved output is as it was
        (tmp / "second" / "saved second.txt").write_text((tmp / "second" / "saved second.txt").read_text(encoding="utf-8").replace("2.500", "2.501"), encoding="utf-8")
        s6, text6 = printed(lambda: ac.test_side(False, False, False))                      # one digit of the second saved output changed
        (tmp / "second" / "status.txt").write_text("1", encoding="utf-8")
        s7, text7 = printed(lambda: ac.test_side(True, True, False))                        # --replace saves anew; the second program ends with status 1
        replaced = "another time" in (tmp / "first" / "saved first.txt").read_text(encoding="utf-8") and "2.500" in (tmp / "second" / "saved second.txt").read_text(encoding="utf-8")
        (tmp / "first" / "status.txt").write_text("2", encoding="utf-8")
        before = ds.fingerprint({"t": tmp})
        s8, text8 = printed(lambda: ac.test_side(True, True, False))                        # the first program says "locked": nothing is run further, saved or replaced
        untouched = ds.fingerprint({"t": tmp}) == before
    finally:
        ac.TEST_SIDE, ac.HERE = saved_table, saved_here
    ok = (s1 == 0 and none_yet and text1.count("no saved output to compare with |") == 2 and "row | 1 | made-up number | 2.500" in text1
          and s2 == 0 and text2.count("saved |") == 2 and "made-up number" not in text2 and saved_text == "opening logged | one time | one reason\nrow | 1 | made-up number | 2.500\n"
          and s3 == 0 and text3.count("SAME |") == 2 and s4 == 0 and text4.count("SAME |") == 2
          and s5 == 2 and text5.startswith("decision | stop |") and kept
          and s6 == 1 and text6.count("SAME |") == 1 and text6.count("DIFFERENT |") == 1 and "second/made_up.py" in [ln for ln in text6.splitlines() if ln.startswith("DIFFERENT |")][0]
          and s7 == 1 and replaced and s8 == 2 and "state | made up | locked" in text8 and "saved |" not in text8 and untouched)
    report(ok, "T17", "the test side on a made-up program: without a saved output it runs and compares nothing; --write saves the printed text; a later run is SAME, also after another opening; a second --write without --replace is refused and changes nothing; one changed digit is reported for that program alone; --replace saves anew; "
           "a program that says a test set is locked stops everything with status 2 and no file is written", f"exit status={(s1, s2, s3, s4, s5, s6, s7, s8)} saved outputs={len(files())}")

# T18  the tests of the pipeline are not started where a dataset they need is absent (added 2026-11-22); made-up folders, no tool is started
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    made_up = (("one", "Folder One"), ("two", "Folder Two"), ("three", "Folder Three"))
    (tmp / "downloads" / "Folder One").mkdir(parents=True)
    (tmp / "downloads" / "Folder Three").mkdir()
    (tmp / "downloads" / "Folder Two").write_text("a file of that name is not a folder of downloads", encoding="utf-8")
    cases = [ac.lacking(made_up, tmp / "downloads", {"one", "three"}), ac.lacking(made_up, tmp / "downloads", {"one", "two", "three", "four"}), ac.lacking(made_up, tmp / "nothing", set()), ac.lacking((), tmp / "nothing", {"one"})]
    expected = [(("two",), ("two",)), (("two",), ()), (("one", "two", "three"), ("one", "two", "three")), ((), ())]
    splits = tmp / "splits"
    splits.mkdir()
    with open(splits / "split_files.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["dataset", "source_file", "split", "role", "path", "rows", "bytes", "sha256"])
        w.writerow(["one", "src.dta", "training", "data copy", "training/one/t.csv", 1, 1, "made up"])
    (tmp / "exists already").mkdir()
    saved = (ac.SPLITS, ac.DOWNLOADS, ac.pipeline_datasets)
    try:
        ac.SPLITS, ac.DOWNLOADS, ac.pipeline_datasets = splits, tmp / "downloads", lambda: made_up
        before = ds.fingerprint({"t": tmp})
        s1, text1 = printed(lambda: ac.pipeline_tests(ac.argparse.Namespace(sandbox=tmp / "sandbox")))     # datasets absent, a sandbox named
        s2, text2 = printed(lambda: ac.pipeline_tests(ac.argparse.Namespace(sandbox=None)))                # datasets absent, no sandbox named: the absent datasets are named first
        ac.pipeline_datasets = lambda: made_up[:1]                                                           # a table whose one dataset is present and built
        s3, text3 = printed(lambda: ac.pipeline_tests(ac.argparse.Namespace(sandbox=None)))                # nothing absent: now the sandbox is asked for
        s4, text4 = printed(lambda: ac.pipeline_tests(ac.argparse.Namespace(sandbox=tmp / "exists already")))
        untouched = ds.fingerprint({"t": tmp}) == before and not (tmp / "sandbox").exists()
    finally:
        ac.SPLITS, ac.DOWNLOADS, ac.pipeline_datasets = saved
    loaded_before = "split_pipeline" in sys.modules
    real = ac.pipeline_datasets()
    names = [name for name, _ in real]
    ok = (cases == expected and (s1, s2, s3, s4) == (2, 2, 2, 2) and untouched
          and text1.startswith("decision | not run | the tests of the pipeline need every dataset") and "datasets in the table=3" in text1 and "downloads absent=1: two" in text1 and "without copies=2: two, three" in text1
          and text2 == text1 and text3.startswith("decision | not run | the tests of the pipeline need --sandbox") and text4.startswith("decision | stop | the sandbox must not exist yet")
          and len(set(names)) == len(names) and {"illinois_wellness", "oregon_health_insurance"} <= set(names) and all(folder and "/" not in folder for _, folder in real)
          and ("split_pipeline" in sys.modules) == loaded_before)
    report(ok, "T18", "the tests of the pipeline: a dataset of the pipeline's table without a folder of downloads or without copies is named, in the table's order, and then nothing is started and nothing is written, with or without a sandbox; "
           "with every dataset present the sandbox is asked for, and an existing sandbox is refused; the pipeline's real table is read without leaving a loaded module behind",
           f"made-up cases right={sum(c == e for c, e in zip(cases, expected))} of {len(expected)} exit status={(s1, s2, s3, s4)} files unchanged={untouched} datasets in the pipeline's table={len(real)}")

# T19  one exit status for the parts of "all" (added 2026-11-22): a part that differed or failed goes before a part that was not run
cases = [((0, 0, 0), 0), ((0, 2, 0), 2), ((0, 0, 2), 2), ((0, 1, 0), 1), ((0, 2, 1), 1), ((0, 1, 2), 1), ((2,), 2), ((), 0), ((0, 3), 1), ((2, -9), 1)]
right = [ac.combined(given) == wanted for given, wanted in cases]
saved = (ac.status, ac.pipeline_tests, ac.idempotence)
try:
    ac.status, ac.pipeline_tests, ac.idempotence = (lambda a: 0), (lambda a: 2), (lambda a: 1)
    s1, text1 = printed(lambda: ac.everything(ac.argparse.Namespace(sandbox=Path("made up"))))
    ac.idempotence = lambda a: 0
    s2, text2 = printed(lambda: ac.everything(ac.argparse.Namespace(sandbox=Path("made up"))))
    s3, text3 = printed(lambda: ac.everything(ac.argparse.Namespace(sandbox=None)))
finally:
    ac.status, ac.pipeline_tests, ac.idempotence = saved
report(all(right) and (s1, s2, s3) == (1, 2, 0) and text1 == "all | exit status status=0 pipeline-tests=2 idempotence=1\n" and text2 == "all | exit status status=0 pipeline-tests=2 idempotence=0\n"
       and text3 == "pipeline-tests | not run | no --sandbox was given\nall | exit status status=0 idempotence=0\n", "T19",
       "the exit status of several parts is 1 if a part differed or failed, otherwise 2 if a part decided not to run, otherwise 0; 'all' with made-up parts gives 1 when one part was not run and another failed, 2 when one part was not run and nothing failed, and 0 when the tests of the pipeline were not asked for",
       f"cases right={sum(right)} of {len(cases)} exit status of 'all'={(s1, s2, s3)}")

# T14
s, text = printed(lambda: ac.main(["analysis", "--steps", "999"]))
report(s == 2 and text.startswith("decision | stop | no such step: 999"), "T14", "a request for a step that does not exist stops with status 2 before any script is started", f"exit status={s}")

print(f"tests | total={len(RESULTS)} passed={sum(RESULTS)} failed={len(RESULTS) - sum(RESULTS)}")
sys.exit(0 if all(RESULTS) else 1)
