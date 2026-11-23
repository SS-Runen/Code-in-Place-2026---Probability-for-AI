"""Tests of the central script aggregate_comparison.py and of disk_state.py (2026-11-21).

No data file is read. The folders and files in T6 to T10 and in T17 are made up for the tests, in a temporary folder
outside the project that is deleted at the end. T11 hashes one record file of the project (the opening log, which
holds no data) to show that it is not written to. T12 only looks whether files exist. T16 and T17 (added 2026-11-22)
test the saving and comparing of the test-side outputs on made-up text and on a made-up program that reads nothing.
T18 and T19 (added 2026-11-22, after a repeat from a fresh clone) test, on made-up folders and made-up parts, that the
tests of the pipeline are not started where a dataset they need is absent, and how "all" forms its exit status; T18
also loads the pipeline's table of datasets from "Data pipeline/split_pipeline.py", which opens no data file.
T20 (added 2026-11-22, with the segment "clone-test") tests that the segment decides and passes the request on, with
a made-up function in the place of the one that starts a tool, and the pure parts of "test_repeat_from_clone.py" on
made-up lists. No clone is made, git is not started and no folder is created. The test of a repeat from a clone
itself is that tool; it is started through the central script and takes minutes.
T21 (added 2026-11-22, at the student's order that a hash mismatch warns and stops nothing) tests, on a made-up folder
of made-up files, the list of hashes in force: writing, comparing, the warning before a segment, and that the segment
still runs and gives its own exit status; the build's decision after the checks of the originals, as a pure function;
and that the central script starts the build without any option that would answer the build's question ahead, with a
made-up function in the place of the one that starts a script. No script of the pipeline is started and no data file is read.
T22 (added 2026-11-22, at the student's order that a confirmation is a typed answer and that earlier output is
overwritten only after one) tests, on made-up answers and made-up files, the question, the guarded write, the guard
around a run, the central script's run of scripts with a made-up function in the place of the one that runs a script,
the record of data file characteristics, and the build's question on one made-up original file. Where a test needs an
answer, it puts a made-up input in the place of the standard input; no test waits for a person.
T23 (added 2026-11-22) puts the question to a pseudo-terminal that the test makes (the module pty of Python; not on Windows): a small
program that asks is started in a new process whose terminal is that pseudo-terminal, the test types the answer into it,
and looks at what appeared on the terminal. Once with the program's printed text going to the terminal, once with it sent
to a file. It is run through a helper process, so that the process of these tests is not forked.
T24 (added 2026-11-22, at the student's order that the checks include the summaries of the files) tests, on made-up files, the
lines that describe the files before each question: bytes, lines, columns, date and SHA-256 of a file as it was and as it
would be or is now, and the first line in which the two differ; one of its made-up files is a small Stata file with made-up
numbers, written with pandas, so that the rows and columns of an original file can be read.
T25 (added 2026-11-22, at the student's order that the file checks apply only to analysis steps, not to metadata or commentary) reads the
programs of the method as text and looks for the lines that write a document. It tests that the documents named as commentary are exactly
the documents under the monitored folders which no program writes, and that they are not among the monitored files, while every document
that a script writes is. On a made-up folder it tests, through the central script's own function, that the list does not hold a file named
as left out, that a change of that file gives no difference and no warning, that the comparison names it in one line, and that a change of
its neighbour, a document that counts as a result, is reported. It also tests the moment at which a file leaves the checks: a list that still
names the file is reported as out of date, the file is said to exist and to be no longer among the checked files (it is not called absent),
and the list is written anew only after the typed answer yes.
T26 (added 2026-11-22, after the points of a second reader of the code) tests, with a made-up function in the place of the one that starts a script,
what the central script does after a build that wrote nothing: 'extract' compares nothing and leaves the split folder as it was, and a rebuild
elsewhere and the second build start no verify and no comparison. It also tests the limit on the printed text of a program that the central script
starts, on a made-up program. For the same points T17 now tests that the text of a program which ended with a status other than 0 is not saved,
T21 that a list of hashes which cannot be read stops nothing, and T22 that a line of 200 characters or more is never an answer and that its rest is thrown away.
Exit status 1 if a test fails.
"""
from __future__ import annotations

import contextlib
import csv
import io
import json
import os
import shutil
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
targets = [ac.PIPELINE / n for n in ("split_pipeline.py", "open_test_set.py", "test_split_checks.py", "test_pipeline_functions.py", "check_readme_numbers.py")] + [ac.TOOLS / "compare_split_records.py", ac.HELPERS / "test_repeat_from_clone.py", ac.PIPELINE / "confirmation.py"] + [folder / script for folder, script, _ in ac.TEST_SIDE]   # the last: every program of the test side (since 2026-11-23; until then only the program of the rule was looked for)
absent = [p.name for p in targets if not p.is_file()]
report(not missing and group_ok and not absent and all(callable(f) for f, _ in ac.SEGMENTS.values()), "T12",
       "every script of the table and every script a segment starts exists at the place the central script uses; every named group names existing steps", f"scripts in the table={len(rc.SCRIPTS)} missing={len(missing)} segment targets={len(targets)} of them programs of the test side={len(ac.TEST_SIDE)} absent={len(absent)} segments={len(ac.SEGMENTS)}")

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
    saved_table, saved_here, saved_input = ac.TEST_SIDE, ac.HERE, sys.stdin
    try:
        ac.TEST_SIDE, ac.HERE = ((tmp / "first", "made_up.py", "saved first.txt"), (tmp / "second", "made_up.py", "saved second.txt")), tmp
        sys.stdin = io.StringIO("")                                                         # a made-up input in the place of the standard input: no answer can be read
        files = lambda: sorted(p.name for p in tmp.rglob("saved *.txt"))
        s1, text1 = printed(lambda: ac.test_side(False, True))                              # nothing saved yet: runs, compares nothing
        none_yet = files() == []
        s2, text2 = printed(lambda: ac.test_side(True, False))                              # saves
        saved_text = (tmp / "first" / "saved first.txt").read_text(encoding="utf-8")
        s3, text3 = printed(lambda: ac.test_side(False, False))                             # compares: the same
        s3b, text3b = printed(lambda: ac.test_side(True, False))                            # a second save of the same text: nothing is written and no question is put
        for name in ("first", "second"):
            (tmp / name / "opening.txt").write_text("another time | another reason", encoding="utf-8")
        s4, text4 = printed(lambda: ac.test_side(False, False))                             # another opening: still the same
        s5, text5 = printed(lambda: ac.test_side(True, False))                              # a save of another text (the line of the opening differs): a question per saved output; no answer can be read ...
        kept = (tmp / "first" / "saved first.txt").read_text(encoding="utf-8") == saved_text   # ... and the saved output is as it was
        sys.stdin = io.StringIO("no\nno\n")
        s5b, text5b = printed(lambda: ac.test_side(True, False))                            # the same with the typed answer no, twice
        kept = kept and (tmp / "first" / "saved first.txt").read_text(encoding="utf-8") == saved_text
        (tmp / "second" / "saved second.txt").write_text((tmp / "second" / "saved second.txt").read_text(encoding="utf-8").replace("2.500", "2.501"), encoding="utf-8")
        s6, text6 = printed(lambda: ac.test_side(False, False))                             # one digit of the second saved output changed
        (tmp / "second" / "status.txt").write_text("1", encoding="utf-8")
        sys.stdin = io.StringIO("yes\nyes\n")
        s7, text7 = printed(lambda: ac.test_side(True, False))                              # the typed answer yes: the text of the first program is saved anew; the second program ends with status 1, so its text is not saved and nothing is asked about it
        replaced = "another time" in (tmp / "first" / "saved first.txt").read_text(encoding="utf-8") and "2.501" in (tmp / "second" / "saved second.txt").read_text(encoding="utf-8")   # the second saved output is as it was, with its changed digit
        second_saved = (tmp / "second" / "saved second.txt").read_text(encoding="utf-8")
        (tmp / "second" / "saved second.txt").unlink()
        s7b, text7b = printed(lambda: ac.test_side(True, False))                            # no saved output of the second program, which ends with status 1: its text is saved, because nothing is overwritten by it (changed 2026-11-23, the student's decision of entry 186)
        made_7b = (tmp / "second" / "saved second.txt").read_text(encoding="utf-8") == "opening logged | another time | another reason\nrow | 1 | made-up number | 2.500\n"
        (tmp / "second" / "saved second.txt").write_text(second_saved, encoding="utf-8")
        (tmp / "first" / "status.txt").write_text("2", encoding="utf-8")
        before = ds.fingerprint({"t": tmp})
        sys.stdin = io.StringIO("yes\nyes\n")
        s8, text8 = printed(lambda: ac.test_side(True, False))                              # the first program says "locked": nothing is run further, saved or replaced, and no question is put
        untouched = ds.fingerprint({"t": tmp}) == before
    finally:
        ac.TEST_SIDE, ac.HERE, sys.stdin = saved_table, saved_here, saved_input
    ok = (s1 == 0 and none_yet and text1.count("no saved output to compare with |") == 2 and "row | 1 | made-up number | 2.500" in text1
          and s2 == 0 and text2.count("saved |") == 2 and "made-up number" not in text2 and saved_text == "opening logged | one time | one reason\nrow | 1 | made-up number | 2.500\n"
          and s3 == 0 and text3.count("SAME |") == 2 and s4 == 0 and text4.count("SAME |") == 2
          and s3b == 0 and text3b.count("saved output unchanged") == 2 and "confirmation" not in text3b
          and s5 == 2 and text5.count("confirmation needed |") == 2 and text5.count("NOT saved") == 2 and text5.count("no input could be read") == 2 and kept
          and s5b == 2 and text5b.count("answer read=no | denied") == 2 and text5b.count("NOT saved") == 2
          and s6 == 1 and text6.count("SAME |") == 1 and text6.count("DIFFERENT |") == 1 and "second/made_up.py" in [ln for ln in text6.splitlines() if ln.startswith("DIFFERENT |")][0]
          and s7 == 1 and replaced and text7.count("saved anew after the person's yes") == 1 and text7.count("NOT saved (the program ended with exit status 1") == 1 and text7.count("confirmation needed |") == 1
          and s7b == 1 and made_7b and "NOT saved" not in text7b and sum(line.startswith("saved | second/made_up.py --side test | exit status=1 ") for line in text7b.splitlines()) == 1 and "confirmation" not in text7b
          and s8 == 2 and "state | made up | locked" in text8 and "saved" not in text8 and "confirmation" not in text8 and untouched)
    report(ok, "T17", "the test side on a made-up program: without a saved output it runs and compares nothing; --write saves the printed text; a later run is SAME, also after another opening; a second --write of the same text writes nothing and asks nothing; a --write of another text asks once per saved output, and without an answer and after the answer no the saved outputs are as they were, with status 2; one changed digit is reported for that program alone; after the answer yes the text of a program that ended with status 0 is saved anew, while the text of a program that ended with status 1 does not replace a saved output that has other text, and nothing is asked about it; where no saved output exists, that text is saved, with the status in the line, because nothing is overwritten; "
           "a program that says a test set is locked stops everything with status 2 and no file is written", f"exit status={(s1, s2, s3, s3b, s4, s5, s5b, s6, s7, s7b, s8)} saved outputs={len(files())}")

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

# T20  the repeat from a clone (added 2026-11-22): the segment decides and passes the request on; the pure parts of the tool. No clone is made and nothing is started
import test_repeat_from_clone as trc

calls = []
request = lambda **given: ac.argparse.Namespace(**{"sandbox": None, "uncommitted": False, "training_side_only": False, "add": [], "then": [], **given})
saved = ac.run
try:
    ac.run = lambda arguments, folder: calls.append((arguments, folder)) or 0
    s1, text1 = printed(lambda: ac.clone_test(request()))                                             # no sandbox named
    s2, text2 = printed(lambda: ac.clone_test(request(sandbox=ac.HERE / "a folder inside the project")))
    s3, text3 = printed(lambda: ac.clone_test(request(sandbox=Path(tempfile.gettempdir()))))          # exists already
    none_started = calls == []
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp).resolve() / "a new folder"
        s4, text4 = printed(lambda: ac.clone_test(request(sandbox=target, uncommitted=True, training_side_only=True, add=[Path("made up.py")], then=[Path("one.py"), Path("/made up/two.py")])))
        s5, text5 = printed(lambda: ac.clone_test(request(sandbox=target)))
        nothing_made = not target.exists()
finally:
    ac.run = saved
passed_on = calls == [(["test_repeat_from_clone.py", "--sandbox", str(target), "--uncommitted", "--training-side-only", "--add", str(Path("made up.py").resolve()), "--then", str(Path("one.py").resolve()), "--then", "/made up/two.py"], ac.HELPERS),
                      (["test_repeat_from_clone.py", "--sandbox", str(target)], ac.HELPERS)]
listing = " M one.py\0R  new name.py\0old name.py\0 D gone.py\0A  added.py\0"
records = [{"dataset": "a", "source_file": "f/2.dta"}, {"dataset": "a", "source_file": ""}, {"dataset": "b", "source_file": "f/1.dta"}, {"dataset": "a", "source_file": "f/2.dta"}, {"dataset": "c", "source_file": "g/3.dta"}]
status_cases = [((True, True), 0, 0), ((True, False), 0, 1), ((True, False), 1, 1), ((True,), 1, 2), ((), 0, 2), ((), 3, 2)]
pure = [trc.status_paths(listing) == ["one.py", "new name.py", "old name.py", "gone.py", "added.py"], trc.status_paths("") == [],
        trc.data_files(records, ("a", "b")) == ("f/1.dta", "f/2.dta"), trc.data_files(records, ()) == (),
        trc.without_data(TABLE, ("x",)) == ("11 eleventh/d.py",), trc.without_data(TABLE, ("x", "y")) == (), trc.without_data(TABLE, ()) == ("02 second/a.py", "11 eleventh/d.py"),
        all(trc.exit_status(results, parts) == wanted for results, parts, wanted in status_cases),
        trc.inside(Path("/a/b"), Path("/a")) and trc.inside(Path("/a"), Path("/a")) and not trc.inside(Path("/a"), Path("/a/b")) and not trc.inside(Path("/ab"), Path("/a")),
        "rehearsal" in trc.REASON and "no decision to open" in trc.REASON and "entry 173" in trc.REASON,
        [trc.test_side_plan(("a", "b"), {"a", "b", "c"}, False), trc.test_side_plan(("a", "b"), {"a"}, False), trc.test_side_plan(("a", "b"), set(), False), trc.test_side_plan(("a", "b"), {"a", "b"}, True), trc.test_side_plan(("a", "b"), {"b"}, True), trc.test_side_plan((), set(), False)]
        == [("run", ()), ("not run", ("b",)), ("not run", ("a", "b")), ("left out", ()), ("left out", ("a",)), ("run", ())],
        [trc.own_openings("copies present", ["a", "b", "a"]), trc.own_openings("records only", ["a", "b"]), trc.own_openings("empty", ["a"]), trc.own_openings("copies present", [])] == [{"a", "b"}, set(), set(), set()]]
ok = ((s1, s2, s3, s4, s5) == (2, 2, 2, 0, 0) and text5 == "" and text1.startswith("decision | not run | the test of a repeat from a clone needs --sandbox") and text2.startswith("decision | stop | the sandbox must not exist yet")
      and text3.startswith("decision | stop | the sandbox must not exist yet") and none_started and passed_on and text4 == "" and nothing_made and all(pure) and "clone-test" in ac.SEGMENTS)
report(ok, "T20", "the repeat from a clone: without a sandbox, with a sandbox inside the project and with one that exists the segment starts nothing; otherwise it passes the request on to its tool, with the paths of --add and --then made absolute, and creates no folder itself; "
       "the pure parts of the tool, on made-up lists: the paths that git names (both paths of a renamed file), the original files of the datasets in use, the scripts that need other data, the exit status, whether a path lies in a folder, a reason for the clone's log that says it is a rehearsal, "
       "and what happens to the opening: it is run only when every dataset in use is opened in the folder the test is started from, not run when one is locked there, and left out when the training side alone is asked for; "
       "a log of openings counts only where the folder holds its own built copies, so the student's log in a fresh clone opens nothing",
       f"exit status={(s1, s2, s3, s4, s5)} tools started without a valid sandbox={0 if none_started else 'SOME'} requests passed on={len(calls)} as expected={passed_on} pure cases right={sum(pure)} of {len(pure)}")

# T21  a hash mismatch warns and stops nothing (added 2026-11-22): made-up files in a temporary folder; nothing of the pipeline is started
cases = [ds.hash_incidents({"a": "1", "b": "2", "c": "3"}, {"a": "1", "b": "9", "d": "4"}) == (["b"], ["c"], ["d"]), ds.hash_incidents({}, {}) == ([], [], []), ds.hash_incidents({"a": "1"}, {"a": "1"}) == ([], [], [])]
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp).resolve()
    for rel, content in (("Code/one.py", b"abc"), ("Code/sub/two.txt", b""), ("Code/__pycache__/x.pyc", b"cache"), ("Code/records/kept out.txt", b"record"), ("main.py", b"main"), ("Not named/three.txt", b"3")):
        (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp / rel).write_bytes(content)
    now = ds.hashes_of(tmp, ("Code", "No such folder"), ("main.py", "no such file.py"), ("Code/records",))
    cases.append(now == {"Code/one.py": "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad", "Code/sub/two.txt": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", "main.py": ds.sha256_file(tmp / "main.py")})
    text = ds.hash_list_text(("a heading line", "another"), now)
    (tmp / "a list.sha256").write_text(text, encoding="utf-8")
    cases.append(text.startswith("# a heading line\n# another\n") and ds.read_hash_list(tmp / "a list.sha256") == now and ds.read_hash_list(tmp / "no such list") == {})
    saved = (ac.HERE, ac.HASHES, ac.MONITORED_FOLDERS, ac.MONITORED_FILES, ac.NOT_MONITORED, ac.SEGMENTS, ac.run, ac.SPLITS, ac.DOWNLOADS)
    saved_input, saved_warnings = sys.stdin, ac.hash_warnings
    request = lambda **given: ac.argparse.Namespace(**{"write": False, **given})
    calls, started = [], []
    try:
        ac.HERE, ac.HASHES, ac.MONITORED_FOLDERS, ac.MONITORED_FILES, ac.NOT_MONITORED = tmp, tmp / "Code" / "records" / "hashes in force.sha256", ("Code",), ("main.py",), ("Code/records",)
        s1, text1 = printed(lambda: ac.hashes(request()))                             # no list yet
        n0, quiet0 = printed(ac.hash_warnings)                                         # no list: no warning
        s2, text2 = printed(lambda: ac.hashes(request(write=True)))                   # the list is written
        first = ac.HASHES.read_bytes()
        sys.stdin = io.StringIO("")                                                   # a made-up input in the place of the standard input: no answer can be read
        s3, text3 = printed(lambda: ac.hashes(request(write=True)))                   # a second writing from unchanged files: the list holds this content already; nothing is written, no question is put
        same_bytes = ac.HASHES.read_bytes() == first
        s5, text5 = printed(lambda: ac.hashes(request()))                             # nothing differs
        n1, quiet1 = printed(ac.hash_warnings)
        (tmp / "Code" / "one.py").write_bytes(b"abd")                                  # one file changed,
        (tmp / "Code" / "sub" / "two.txt").unlink()                                    # one gone,
        (tmp / "Code" / "new.py").write_bytes(b"new")                                  # one new
        s6, text6 = printed(lambda: ac.hashes(request()))
        n2, warned = printed(ac.hash_warnings)
        ac.SEGMENTS = {**ac.SEGMENTS, "verify": (lambda a: started.append("verify") or 7, "made up"), "status": (lambda a: started.append("status") or 0, "made up")}
        s7, text7 = printed(lambda: ac.main(["verify"]))                              # a segment that runs a part of the pipeline: warned, started, its own status returned
        s8, text8 = printed(lambda: ac.main(["status"]))                              # a segment that runs nothing: no warning
        s9, text9 = printed(lambda: ac.hashes(request(write=True)))                   # the files differ from the list now: writing would overwrite it. No answer can be read: the list is as it was
        sys.stdin = io.StringIO("no\n")
        s10, text10 = printed(lambda: ac.hashes(request(write=True)))                 # the typed answer no
        kept = ac.HASHES.read_bytes() == first
        sys.stdin = io.StringIO("what\nyes\n")
        s11, text11 = printed(lambda: ac.hashes(request(write=True)))                 # a line that is no answer, then the typed answer yes: the list is written anew
        s12, text12 = printed(lambda: ac.hashes(request()))
        anew = ac.HASHES.read_bytes() != first
        ac.HASHES.write_bytes(b"\xff\xfe\x00 not a list of hashes\n")                    # a list that cannot be read as text: the comparison cannot be made; one warning says so, and the segment is started all the same
        s13, text13 = printed(lambda: ac.main(["verify"]))
        s13b, text13b = printed(lambda: ac.main(["hashes"]))                          # the comparison, asked for by name, says what is wrong and decides not to run
        ac.hash_warnings = lambda: sys.exit("STOP: made up")                           # a comparison that stops the program: the same
        s14, text14 = printed(lambda: ac.main(["verify"]))
        ac.hash_warnings = saved_warnings
        ac.SEGMENTS, ac.HERE = saved[5], saved[0]                                       # the real folder again: the second build makes its temporary folder outside the project
        ac.run = lambda arguments, folder: calls.append(arguments) or 0                # a made-up function in the place of the one that starts a script: nothing is started
        ac.SPLITS, ac.DOWNLOADS = tmp / "no split folder", tmp / "no downloads"
        printed(lambda: ac.extract(ac.argparse.Namespace(only="x", rebuild_into=None, hash=False, files=False)))
        printed(lambda: ac.rebuild_and_compare(("x",)))
    finally:
        ac.HERE, ac.HASHES, ac.MONITORED_FOLDERS, ac.MONITORED_FILES, ac.NOT_MONITORED, ac.SEGMENTS, ac.run, ac.SPLITS, ac.DOWNLOADS = saved
        sys.stdin, ac.hash_warnings = saved_input, saved_warnings
    builds = [arguments for arguments in calls if arguments[:2] == ["split_pipeline.py", "build"]]
    passed_on = len(builds) == 2 and all(argument in ("--only", "x", "--splits") or Path(argument).is_absolute() for arguments in builds for argument in arguments[2:])   # the builds get the datasets and the place, and no option that answers their question ahead
    warning_lines = [ln for ln in warned.splitlines() if ln.startswith("warning | hash mismatch |")]
    listing = (s1 == 2 and text1.startswith("decision | stop | no list of hashes in force") and (n0, quiet0) == (0, "") and s2 == 0 and text2.startswith("list written | files=3 |") and s3 == 0 and "list unchanged" in text3 and "confirmation" not in text3
               and same_bytes and s5 == 0 and "other content=0 absent=0" in text5 and (n1, quiet1) == (0, "")
               and s9 == 2 and "confirmation needed | the list of hashes in force exists with other content" in text9 and "no input could be read" in text9 and "list NOT written" in text9
               and s10 == 2 and "answer read=no | denied" in text10 and kept and s11 == 0 and "not an answer" in text11 and "| approved" in text11 and "list written anew after the person's yes" in text11 and anew
               and s12 == 0 and "other content=0 absent=0" in text12 and "files not in the list=0" in text12
               and s6 == 1 and "other content=1 absent=1" in text6 and "files not in the list=1" in text6 and "    other content | Code/one.py" in text6 and "    absent | Code/sub/two.txt" in text6 and "    not in the list | Code/new.py" in text6)
    warning = (n2 == 2 and len(warning_lines) == 3 and warning_lines[0].startswith("warning | hash mismatch | Code/one.py |") and warning_lines[1].startswith("warning | hash mismatch | Code/sub/two.txt |") and "the run goes on" in warning_lines[2]
               and s7 == 7 and text7 == warned and s8 == 0 and text8 == "" and started == ["verify", "status", "verify", "verify"])
    unreadable = (s13 == 7 and len(text13.splitlines()) == 1 and text13.startswith("warning | hash mismatch | the files could not be compared with the list of hashes in force (UnicodeDecodeError") and "the run goes on" in text13
                  and s13b == 2 and text13b.startswith("decision | stop |")
                  and s14 == 7 and len(text14.splitlines()) == 1 and "(SystemExit: STOP: made up)" in text14 and "the run goes on" in text14)
module = ac.pipeline_module()
decisions = [(module.originals_decision((), False), module.originals_decision((), True), module.originals_decision(("O1",), False), module.originals_decision(("O2",), False), module.originals_decision(("O1", "O2"), True),
              module.originals_decision(("O3",), True), module.originals_decision(("O1", "O3"), True), module.originals_decision(("O3",), False))
             == ("build", "build", "confirm", "confirm", "build", "stop", "stop", "stop"), module.HASH_CHECKS == ("O1", "O2")]
report(all(cases) and listing and warning and unreadable and passed_on and all(decisions), "T21",
       "a hash mismatch warns and stops nothing: the list of hashes in force is written from the files (cache folders and the folder of records left out), read back, and left as it is by a second writing from unchanged files, without a question; "
       "once files differ from it, writing it anew asks first: without an answer and after the answer no the list is as it was, with status 2, and after the answer yes it is written anew and no file differs from it; "
       "a changed, a removed and a new file are told apart; before a segment that runs a part of the pipeline one warning line per changed or removed file is printed, and the segment is started all the same and its own exit status is returned; a segment that runs nothing prints no warning; "
       "where the list cannot be read at all, or the comparison stops the program, one warning line says so and the segment is started all the same, while the comparison asked for by name says what is wrong and decides not to run; "
       "the build's decision after the checks of the originals: it builds when nothing failed or when only hash checks failed and the person confirmed, waits for confirmation when only hash checks failed, and stops for a failed check that is not about a hash; "
       "and the central script starts the first build and the second build without any option that would answer the build's question ahead",
       f"cases of comparing and listing right={sum(cases)} of {len(cases)} listing={listing} warning lines={len(warning_lines)} segment started after the warning={started[:1] == ['verify']} its exit status={s7} builds asked for={len(builds)} started without an answer given ahead={passed_on} decisions right={all(decisions)} a list that cannot be read stops nothing={unreadable}")

# T22  a confirmation is a typed answer, and earlier output is overwritten only after a yes (added 2026-11-22; decision record, entry 176): made-up answers and made-up files
conf = ac.confirmation
reads = [(conf.reading(given), wanted) for given, wanted in (("yes", "approve"), (" YES \n", "approve"), ("y", "approve"), ("Y\n", "approve"), ("no", "deny"), ("N", "deny"), (" no\n", "deny"),
                                                             ("", "unclear"), ("\n", "unclear"), ("maybe", "unclear"), ("yes please", "unclear"), ("ja", "unclear"), ("--yes", "unclear"), (None, "no input"))]


def asking(typed) -> tuple[bool, list[str], str]:
    """(answer, lines printed, what is left of the made-up input) of one question put to a made-up input."""
    stream, lines = (typed if not isinstance(typed, str) else io.StringIO(typed)), []
    got = conf.ask("a made-up action", "it is done", "it is not done", stream=stream, out=lines.append)
    return got, lines, (stream.read() if isinstance(typed, str) else "")


closed = io.StringIO("yes\n")
closed.close()
asked = [asking("yes\n"), asking("no\n"), asking(""), asking("perhaps\ny\n"), asking("a\nb\nc\nyes\n"), asking("y" * 300), asking(closed), asking("\n\nNO\nyes\n")]
asks = [[got for got, _, _ in asked] == [True, False, False, True, False, False, False, False],
        all(line.startswith("confirmation") for _, lines, _ in asked for line in lines) and all(lines[0] == "confirmation needed | a made-up action | yes = it is done | no = it is not done" for _, lines, _ in asked),
        asked[0][1][-1].endswith("| approved") and asked[1][1][-1].endswith("| denied") and "no input could be read" in asked[2][1][-1] and sum("not an answer" in line for line in asked[3][1]) == 1,
        "no answer in 3 attempts" in asked[4][1][-1] and asked[4][2] == "yes\n",                      # the fourth line, a yes, is not read: three lines that are not answers end the question
        "characters or more and is not an answer" in asked[5][1][-1], "no input could be read" in asked[6][1][-1], asked[7][2] == "yes\n" and asked[7][1][-1].endswith("answer read=no | denied")]
long = [asking("x" * 200 + "yes\n"), asking("x" * 450 + "yes\nno\n"), asking("yes" + " " * 197 + "more\n"), asking("yes" + " " * 100 + "\n"), asking("x" * 200)]     # lines of 200 characters or more (added after a second reader's point): never an answer, and what is left of them is thrown away
asks += [[got for got, _, _ in long] == [False, False, False, True, False], [left for _, _, left in long] == ["", "no\n", "", "", ""],
         all("characters or more and is not an answer" in lines[-1] for _, lines, _ in (long[0], long[1], long[2], long[4]))]

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp).resolve()
    questions = []
    answer = lambda reply: (lambda what, yes, no: questions.append((what, yes, no)) or reply)

    # a guarded write
    target = tmp / "new folder" / "a list.txt"
    notes = []                                                                                       # the lines that describe the files before a question go here; T24 tests them
    plain = lambda lines: [line for line in lines if not line.startswith("confirmation context |")]
    w = [conf.write_text(target, "one\n", "a made-up list", answer(False), notes.append), target.read_bytes() == b"one\n", conf.write_text(target, "one\n", "a made-up list", answer(False), notes.append), len(questions) == 0,
         conf.write_text(target, "two\n", "a made-up list", answer(False), notes.append), target.read_bytes() == b"one\n", len(questions) == 1,
         conf.write_text(target, "two\n", "a made-up list", answer(True), notes.append), target.read_bytes() == b"two\n", len(questions) == 2]
    writes = [w == ["created", True, "unchanged", True, "denied", True, True, "replaced", True, True], "a made-up list exists with other content and would be overwritten" in questions[0][0] and "file=a list.txt" in questions[0][0],
              [conf.write_decision(False, False), conf.write_decision(True, True), conf.write_decision(True, False)] == ["create", "unchanged", "ask"],
              conf.same_content(target, b"two\n") and not conf.same_content(target, b"two\n ") and not conf.same_content(target, b"tWo\n") and not conf.same_content(tmp / "no such file", b"")]

    # the guard around an action that writes into a folder
    def fresh() -> Path:
        folder = tmp / f"folder {len(list(tmp.iterdir()))}"
        for rel, content in (("a.txt", b"earlier a"), ("sub/b.txt", b"earlier b"), ("c.txt", b"earlier c"), ("__pycache__/x.pyc", b"cache")):
            (folder / rel).parent.mkdir(parents=True, exist_ok=True)
            (folder / rel).write_bytes(content)
        return folder

    def change(folder: Path, error=None):
        def action():
            (folder / "a.txt").write_bytes(b"NEW a")
            (folder / "sub" / "b.txt").unlink()
            (folder / "new.txt").write_bytes(b"new")
            (folder / "c.txt").write_bytes(b"earlier c")               # the same content again
            if error:
                raise error
            return "done"
        return action

    def raises(call, kind) -> bool:
        try:
            call()
        except kind:
            return True
        return False

    def refuses_option(option: str) -> bool:
        """True if the central script ends at once, with status 2 and before any segment is started, when the option is given."""
        with contextlib.redirect_stderr(io.StringIO()):
            try:
                ac.main(["status", option])
            except SystemExit as stop:
                return stop.code == 2
        return False

    content = lambda folder: {p.relative_to(folder).as_posix(): p.read_bytes() for p in sorted(folder.rglob("*")) if p.is_file()}
    earlier = {"a.txt": b"earlier a", "sub/b.txt": b"earlier b", "c.txt": b"earlier c", "__pycache__/x.pyc": b"cache"}
    said, questions[:] = [], []
    f1 = fresh()
    r1 = conf.guarded(f1, tmp / "copy 1", "made-up script", lambda: (f1 / "c.txt").write_bytes(b"earlier c") and (f1 / "new.txt").write_bytes(b"new") and "done", answer(False), said.append)
    quiet = r1 == ("done", "nothing replaced", []) and questions == [] and said == [] and content(f1) == {**earlier, "new.txt": b"new"} and not (tmp / "copy 1").exists()
    f2 = fresh()
    r2 = conf.guarded(f2, tmp / "copy 2", "made-up script", change(f2), answer(False), said.append)
    denied = (r2 == ("done", "denied", ["a.txt", "sub/b.txt"]) and content(f2) == {**earlier, "new.txt": b"new"} and len(questions) == 1 and "files=2: a.txt; sub/b.txt" in questions[0][0]
              and plain(said) == ["earlier output put back | made-up script | files=2 | each with its content of before the run=yes"] and not (tmp / "copy 2").exists())
    f3 = fresh()
    r3 = conf.guarded(f3, tmp / "copy 3", "made-up script", change(f3), answer(True), said.append)
    approved = r3 == ("done", "approved", ["a.txt", "sub/b.txt"]) and content(f3) == {"a.txt": b"NEW a", "c.txt": b"earlier c", "new.txt": b"new", "__pycache__/x.pyc": b"cache"} and len(plain(said)) == 1
    f4, f5 = fresh(), fresh()

    def interrupting(what, yes, no):
        raise KeyboardInterrupt

    interrupted = [raises(lambda: conf.guarded(f4, tmp / "copy 4", "made-up script", change(f4, KeyboardInterrupt()), answer(True), said.append), KeyboardInterrupt), content(f4) == {**earlier, "new.txt": b"new"},
                   raises(lambda: conf.guarded(f5, tmp / "copy 5", "made-up script", change(f5), interrupting, said.append), KeyboardInterrupt), content(f5) == {**earlier, "new.txt": b"new"}, len(plain(said)) == 3]
    f6, ran = fresh(), []
    (tmp / "copy 6").mkdir()
    limits = (conf.MAX_COPY_FILES, conf.MAX_COPY_BYTES)
    try:
        refused = [raises(lambda: conf.guarded(f6, tmp / "copy 6", "made-up script", lambda: ran.append(1), answer(True), said.append), FileExistsError)]
        conf.MAX_COPY_FILES = 2                                                                       # the made-up folder holds three files besides the cache
        refused.append(raises(lambda: conf.guarded(f6, tmp / "copy 7", "made-up script", lambda: ran.append(1), answer(True), said.append), SystemExit))
        refused.append(raises(lambda: conf.state_of(f6), SystemExit) and raises(lambda: conf.keep_copy(f6, tmp / "copy 7"), SystemExit))   # each of the two places that count the files has the limit
        conf.MAX_COPY_FILES, conf.MAX_COPY_BYTES = limits[0], 20                                      # and 27 bytes in them
        refused.append(raises(lambda: conf.guarded(f6, tmp / "copy 8", "made-up script", lambda: ran.append(1), answer(True), said.append), SystemExit))
        refused.append(not (tmp / "copy 7").exists() and not (tmp / "copy 8").exists())
    finally:
        conf.MAX_COPY_FILES, conf.MAX_COPY_BYTES = limits
    refused += [ran == [], content(f6) == earlier]
    f7, f8, counted = fresh(), fresh(), []
    real_state, real_put_back = conf.state_of, conf.put_back

    def state_that_fails_once(folder, left_out=()):
        counted.append(1)
        if len(counted) == 2:                                                                       # the second look at the folder is the comparison after the run
            raise OSError("made up: the folder cannot be read after the run")
        return real_state(folder, left_out)

    def put_back_that_fails(copy, folder, names):
        raise OSError("made up: nothing can be written")

    try:
        conf.state_of = state_that_fails_once
        asked_before = len(questions)
        after_error = [raises(lambda: conf.guarded(f7, tmp / "copy 9", "made-up script", change(f7), answer(True), said.append), OSError), content(f7) == {**earlier, "new.txt": b"new"}, len(questions) == asked_before,
                       said[-1].startswith("earlier output put back | made-up script | files=3 |")]             # every earlier file of the folder is put back (three besides the cache), because what the run changed could not be found out
        conf.state_of, conf.put_back = real_state, put_back_that_fails
        after_error.append(raises(lambda: conf.guarded(f8, tmp / "copy 10", "made-up script", change(f8), answer(False), said.append), OSError))
    finally:
        conf.state_of, conf.put_back = real_state, real_put_back
    kept = Path(said[-1].rsplit(" | ", 1)[1])
    after_error += [said[-1].startswith("earlier output could NOT be put back | made-up script | files=2 |"), kept.is_dir() and (kept / "a.txt").read_bytes() == b"earlier a" and (kept / "sub" / "b.txt").read_bytes() == b"earlier b",
                    not (tmp / "copy 9").exists() and not (tmp / "copy 10").exists()]
    if kept.is_dir() and kept.name == "copy" and kept.parent.name.startswith("earlier output kept "):
        shutil.rmtree(kept.parent)                                                                    # the folder that this test's made-up failure had the guard make
    refused.append(all(after_error))
    guards = [quiet, denied, approved, all(interrupted), all(refused), conf.replaced({"a": 1, "b": 2, "c": 3}, {"a": 1, "b": 9, "d": 4}) == ["b", "c"] and conf.replaced({}, {"x": 1}) == []]

    # the central script's run of scripts, with a made-up function in the place of the one that runs a script: the table of step "02 second" is given other content by the run
    analysis = tmp / "Analysis"
    for folder in ("01 first", "02 second"):
        (analysis / folder).mkdir(parents=True)
        (analysis / folder / "table.md").write_text("the earlier table\n", encoding="utf-8")

    def made_up_run(folder, script, needed, scratch, number):
        if folder == "02 second":
            (analysis / folder / "table.md").write_text(f"another table, written by {script}\n", encoding="utf-8")
            return "DIFFERENT", "made up"
        (analysis / folder / "table.md").write_text("the earlier table\n", encoding="utf-8")
        return "SAME", "made up"

    rows = (("01 first", "a.py", ()), ("02 second", "a.py", ()), ("02 second", "b.py", ()))
    saved = (ac.ANALYSIS, rc.run_one, sys.stdin)
    try:
        ac.ANALYSIS, rc.run_one = analysis, made_up_run
        sys.stdin = io.StringIO("")                                                                    # no answer can be read: both questions are denied
        s1, text1 = printed(lambda: ac.run_scripts(rows))
        after_1 = (analysis / "02 second" / "table.md").read_text(encoding="utf-8")
        sys.stdin = io.StringIO("no\nyes\n")                                                           # the first question is denied, the second approved
        s2, text2 = printed(lambda: ac.run_scripts(rows))
        after_2 = (analysis / "02 second" / "table.md").read_text(encoding="utf-8")
    finally:
        ac.ANALYSIS, rc.run_one, sys.stdin = saved
    order = [line.split(" | ")[0] for line in text2.splitlines() if not line.startswith(("confirmation | ", "confirmation context | "))]
    runner = [s1 == 1 and s2 == 1, after_1 == "the earlier table\n" and text1.count("confirmation needed |") == 2 and text1.count("| counted as no | denied") == 2 and text1.count("earlier output put back |") == 2,
              after_2 == "another table, written by b.py\n" and text2.count("earlier output put back |") == 1 and text2.count("| approved") == 1,
              order == ["SAME", "DIFFERENT", "confirmation needed", "earlier output put back", "DIFFERENT", "confirmation needed", "scripts"] and "02 second/a.py has given earlier output other content" in text2
              and text2.splitlines()[-1] == "scripts | listed=3 same=1 different=2 not run=0 failed=0"]

    # the record of data file characteristics: written, unchanged, denied, replaced
    data = tmp / "data"
    (data / "one.csv").parent.mkdir(parents=True)
    (data / "one.csv").write_bytes(b"1")
    saved = (ac.RECORD, ac.DATA_ROOTS, ac.SPLITS, ac.HERE, sys.stdin)
    try:
        ac.RECORD, ac.DATA_ROOTS, ac.SPLITS, ac.HERE = tmp / "records" / "record.csv", {"Data splits": data}, data, tmp
        write = ac.argparse.Namespace(write=True)
        sys.stdin = io.StringIO("")
        f = [printed(lambda: ac.fingerprint(write))]
        first = ac.RECORD.read_bytes()
        f.append(printed(lambda: ac.fingerprint(write)))
        (data / "one.csv").write_bytes(b"2")
        f.append(printed(lambda: ac.fingerprint(write)))                                               # other content, no answer: denied
        kept = ac.RECORD.read_bytes() == first
        sys.stdin = io.StringIO("yes\n")
        f.append(printed(lambda: ac.fingerprint(write)))
        f.append(printed(lambda: ac.fingerprint(ac.argparse.Namespace(write=False))))
        by_the_writer = tmp / "by the writer.csv"
        ds.write_fingerprint(by_the_writer, ds.fingerprint({"Data splits": data}), "Data splits", data)
    finally:
        ac.RECORD, ac.DATA_ROOTS, ac.SPLITS, ac.HERE, sys.stdin = saved
    record = [[s for s, _ in f] == [0, 0, 2, 0, 0], f[0][1].startswith("record written |"), "record unchanged" in f[1][1] and "confirmation" not in f[1][1], "confirmation needed | the record of data file characteristics exists with other content" in f[2][1] and "record NOT written" in f[2][1] and kept,
              "| approved" in f[3][1] and "record written anew after the person's yes" in f[3][1], by_the_writer.read_bytes() == (tmp / "records" / "record.csv").read_bytes() != first]

    # the build's question, on a made-up original file whose recorded SHA-256 is another: without a yes nothing is written
    downloads, splits = tmp / "downloads", tmp / "splits"
    downloads.mkdir()
    splits.mkdir()
    (downloads / "notes.txt").write_bytes(b"a made-up original file")
    (splits / "originals.sha256").write_text("0" * 64 + "  notes.txt\n", encoding="utf-8")
    module, questions[:] = ac.pipeline_module(), []
    before = ds.fingerprint({"t": splits})
    b = [printed(lambda: module.cmd_build(downloads, splits, None)), printed(lambda: module.cmd_build(downloads, splits, None, answer(False)))]
    build = [[s for s, _ in b] == [2, 2], ds.fingerprint({"t": splits}) == before, len(questions) == 1 and "do not have their recorded SHA-256" in questions[0][0] and questions[0][2] == "nothing is built",
             all(text.count("warning | hash mismatch |") == 1 and "the build goes on only with the person's confirmation" in text and text.splitlines()[-1].startswith("decision | not built |") for _, text in b),
             all(refuses_option(option) for option in ("--replace", "--continue-on-hash-mismatch", "--yes"))]   # no option exists that would answer a question ahead
right = [all(got == wanted for got, wanted in reads), all(asks), all(writes), all(guards), all(runner), all(record), all(build)]
report(all(right), "T22",
       "a confirmation is a typed answer: yes or y approves and no or n denies, whatever the capitals and the spaces around; any other line is not an answer and the question is put again, three times at most; where no line can be read the answer counts as no; a fourth line is not read; a line of 200 characters or more is not an answer, whatever it begins with, and what is left of it is thrown away, so that it cannot answer a later question; "
       "a guarded write creates a file, writes nothing where the file holds the content already, and replaces other content only after a yes; "
       "the guard around a run keeps a copy, asks nothing when every earlier file has its earlier content (a new file and the same content written again do not count), and after a no puts back a changed and a removed file while a new file stays; after a yes the new content stays; "
       "an interrupted run and an interrupted question put the earlier content back; a copy folder that exists, a folder above the limit of files and a folder above the limit of bytes are refused before the run, and nothing is copied; "
       "where the folder cannot be read after the run, every earlier file is put back and no question is put; where putting back fails, a copy of the earlier files is kept in a folder that is named and not removed; "
       "the central script's run of scripts asks after the result line of the script, once per script, and the count of results is not changed by the answer; the record of data file characteristics is written, left when unchanged, kept after no answer and replaced after a yes; "
       "the build, on a made-up original file with another recorded SHA-256, asks, and without a yes writes nothing; and the central script knows no option that would answer a question ahead",
       f"readings right={sum(got == wanted for got, wanted in reads)} of {len(reads)} questions right={sum(asks)} of {len(asks)} guarded writes right={sum(writes)} of {len(writes)} guards right={sum(guards)} of {len(guards)} "
       f"run of scripts right={sum(runner)} of {len(runner)} record right={sum(record)} of {len(record)} build right={sum(build)} of {len(build)}")

# T23  a question at a terminal (added 2026-11-22; decision record, entry 178): a pseudo-terminal is made for the test, and the answers are typed into it
HELPER = r"""
import json, os, signal, select, sys, time
try:
    import pty
except ImportError as reason:
    print(json.dumps({"not run": str(reason)}))
    sys.exit(0)

CONFIRMATION, FOLDER = sys.argv[1], sys.argv[2]
PROGRAM = ("import importlib.util, sys\n"
           "spec = importlib.util.spec_from_file_location('confirmation', " + repr(CONFIRMATION) + ")\n"
           "module = importlib.util.module_from_spec(spec)\n"
           "spec.loader.exec_module(module)\n"
           "sys.exit(0 if module.ask('a made-up action', 'it is done', 'it is not done') else 3)\n")


def at_a_terminal(typed, redirect):
    # one run of the small program above in a new process whose terminal is a pseudo-terminal; each line of typed is typed when a prompt has appeared on that terminal
    pid, master = pty.fork()
    if pid == 0:
        try:
            if redirect:
                os.dup2(os.open(redirect, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), 1)      # what the program prints goes to a file, as with > in a shell
            os.execv(sys.executable, [sys.executable, "-I", "-B", "-c", PROGRAM])
        finally:
            os._exit(127)
    seen, sent, lines, deadline = b"", 0, typed.splitlines(keepends=True), time.monotonic() + 20
    while time.monotonic() < deadline:
        ready, _, _ = select.select([master], [], [], 0.5)
        if not ready:
            continue
        try:
            chunk = os.read(master, 4096)
        except OSError:
            break
        if not chunk:
            break
        seen += chunk
        while sent < len(lines) and seen.count(b"type yes or no") > sent:
            os.write(master, lines[sent])
            sent += 1
    done, status = os.waitpid(pid, os.WNOHANG)
    if done == 0:                                    # the program still waits: nothing reached the terminal, or nothing typed reached the program
        os.kill(pid, signal.SIGKILL)
        _, status = os.waitpid(pid, 0)
    os.close(master)
    printed = open(redirect, encoding="utf-8").read() if redirect else ""
    return {"status": os.waitstatus_to_exitcode(status), "terminal": seen.decode("utf-8", "replace").replace("\r\n", "\n"), "printed": printed, "typed lines": sent}


cases = [at_a_terminal(b"yes\n", None), at_a_terminal(b"no\n", None), at_a_terminal(b"yes\n", os.path.join(FOLDER, "printed 1.txt")), at_a_terminal(b"perhaps\nno\n", os.path.join(FOLDER, "printed 2.txt"))]
print(json.dumps({"cases": cases}))
"""
import subprocess

pure = [conf.shown_on_the_terminal_too(True, False), not conf.shown_on_the_terminal_too(True, True), not conf.shown_on_the_terminal_too(False, False), not conf.shown_on_the_terminal_too(False, True),
        not conf.is_terminal(io.StringIO("")), not conf.is_terminal(None), not conf.is_terminal(closed), not conf.is_terminal(object())]
with tempfile.TemporaryDirectory() as tmp:
    (Path(tmp) / "helper.py").write_text(HELPER, encoding="utf-8")                # the program at the pseudo-terminal loads the file from which the central script loaded its question (conf.__file__)
    done = subprocess.run([sys.executable, "-I", "-B", str(Path(tmp) / "helper.py"), str(conf.__file__), tmp], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", timeout=300)
    got = json.loads(done.stdout) if done.returncode == 0 and done.stdout.strip() else {"cases": []}
if "not run" in got:
    report(all(pure), "T23", "when a question is also written to the terminal itself, as a pure rule; the runs at a pseudo-terminal were NOT made, because this system has none", f"rule cases right={sum(pure)} of {len(pure)} | {got['not run']}")
else:
    c = got["cases"] + [{"status": None, "terminal": "", "printed": "", "typed lines": 0}] * (4 - len(got["cases"]))
    question = "confirmation needed | a made-up action | yes = it is done | no = it is not done"
    at = [c[0]["status"] == 0 and question in c[0]["terminal"] and "confirmation | answer read=yes | approved" in c[0]["terminal"],
          c[1]["status"] == 3 and question in c[1]["terminal"] and "confirmation | answer read=no | denied" in c[1]["terminal"],
          c[2]["status"] == 0 and question in c[2]["terminal"] and "confirmation | type yes or no" in c[2]["terminal"] and question in c[2]["printed"] and "confirmation | answer read=yes | approved" in c[2]["printed"],
          c[3]["status"] == 3 and c[3]["terminal"].count("confirmation | type yes or no") == 2 and "not an answer" in c[3]["terminal"] and "confirmation | answer read=no | denied" in c[3]["printed"] and c[3]["typed lines"] == 2]
    report(all(pure) and all(at), "T23",
           "a question at a terminal, with a pseudo-terminal made for the test: the question appears on the terminal, the typed yes makes the program go on (status 0) and the typed no does not (status 3); "
           "with the program's printed text sent to a file, as with > in a shell, the question still appears on the terminal and the typed answer still reaches the program, and the file holds the lines too; "
           "a line that is no answer leads to a second prompt on the terminal; as a pure rule, the lines are written to the terminal itself exactly when the answer comes from a terminal and the printed text does not go to one",
           f"rule cases right={sum(pure)} of {len(pure)} runs at the pseudo-terminal right={sum(at)} of {len(at)} exit status={[case['status'] for case in c]} lines typed={[case['typed lines'] for case in c]}")

# T24  with every question the files it is about are described by what the code compares (added 2026-11-22; decision record, entries 177 and 178): made-up files
import hashlib

sha = lambda data: hashlib.sha256(data).hexdigest()
context = lambda lines: [line for line in lines if line.startswith("confirmation context |")]
table_1, table_2 = b"a,b,c\n1,2,3\n4,5,6", b"a,b,c,d\n1,2,3,4\n"
shapes = [conf.shape(io.BytesIO(table_1), "t.csv") == (17, 3, "3", sha(table_1)), conf.shape(io.BytesIO(table_1), "t.md") == (17, 3, "-", sha(table_1)), conf.shape(io.BytesIO(b""), "t.csv") == (0, 0, "0", sha(b"")),
          conf.shape(io.BytesIO(b"one line\n"), "T.CSV") == (9, 1, "1", sha(b"one line\n")), conf.shape(io.BytesIO(b"\xff\xfe,x\n"), "t.csv")[2] == "?",
          conf.summary_of_content(table_2, "t.csv") == f"bytes=16 lines=2 columns=4 sha256={sha(table_2)}",
          [conf.first_different_line(io.BytesIO(a), io.BytesIO(b)) for a, b in ((b"a\nb\nc\n", b"a\nB\nc\n"), (b"a\n", b"a\n"), (b"a\n", b"a\nb\n"), (b"", b""), (b"x", b"y"))] == [2, 0, 2, 0, 1]]
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp).resolve()
    answer, notes = (lambda reply: (lambda what, yes, no: reply)), []

    # a file that would be replaced: the file as it is, the content that would be written, the first line that differs
    target = tmp / "a table.csv"
    target.write_bytes(table_1)
    date = conf.changed_at(target)
    shapes.append(conf.summary(target) == f"bytes=17 lines=3 columns=3 changed={date} sha256={sha(table_1)}" and conf.summary(target, "another date") == f"bytes=17 lines=3 columns=3 changed=another date sha256={sha(table_1)}" and conf.summary(tmp / "no such file") == "absent")
    same = conf.write_text(target, table_1.decode(), "a made-up table", answer(False), notes.append)
    nothing_said = notes == []
    outcome = conf.write_text(target, table_2.decode(), "a made-up table", answer(False), notes.append)
    written = [same == "unchanged" and nothing_said and outcome == "denied",
               notes == [f"confirmation context | a made-up table | the file as it is | a table.csv | bytes=17 lines=3 columns=3 changed={date} sha256={sha(table_1)}",
                         f"confirmation context | a made-up table | the content that would be written | a table.csv | bytes=16 lines=2 columns=4 sha256={sha(table_2)}",
                         "confirmation context | a made-up table | first line in which the two differ=1"]]

    # a script's tables: each file before the run and now
    folder = tmp / "a folder"
    for rel, content in (("one.csv", table_1), ("sub/two.md", b"earlier\nlines\n"), ("three.txt", b"gone after the run"), ("kept.txt", b"the same")):
        (folder / rel).parent.mkdir(parents=True, exist_ok=True)
        (folder / rel).write_bytes(content)
        os.utime(folder / rel, (981173100, 981173100))                 # a made-up date of last change in the year 2001, so that the earlier date can be told from the date of the copy
    dates = {rel: conf.changed_at(folder / rel) for rel in ("one.csv", "sub/two.md", "three.txt")}

    def run():
        (folder / "one.csv").write_bytes(table_2)
        (folder / "sub" / "two.md").write_bytes(b"earlier\nLINES\nand one more\n")
        (folder / "three.txt").unlink()
        (folder / "kept.txt").write_bytes(b"the same")
        (folder / "new.txt").write_bytes(b"new")

    said = []
    conf.guarded(folder, tmp / "copy 1", "made-up script", run, answer(True), said.append)
    now_date = conf.changed_at(folder / "one.csv")
    described = [len(set(dates.values())) == 1 and dates["one.csv"].startswith("2001-02-0") and now_date != dates["one.csv"], context(said) == [
        f"confirmation context | made-up script | one.csv | before the run: bytes=17 lines=3 columns=3 changed={dates['one.csv']} sha256={sha(table_1)} | now: bytes=16 lines=2 columns=4 changed={now_date} sha256={sha(table_2)} | first line in which the two differ=1",
        f"confirmation context | made-up script | sub/two.md | before the run: bytes=14 lines=2 columns=- changed={dates['sub/two.md']} sha256={sha(b'earlier' + chr(10).encode() + b'lines' + chr(10).encode())} | now: bytes=27 lines=3 columns=- changed={conf.changed_at(folder / 'sub' / 'two.md')} sha256={sha(b'earlier' + chr(10).encode() + b'LINES' + chr(10).encode() + b'and one more' + chr(10).encode())} | first line in which the two differ=2",
        f"confirmation context | made-up script | three.txt | before the run: bytes=18 lines=1 columns=- changed={dates['three.txt']} sha256={sha(b'gone after the run')} | now: absent"]]
    limit, more = conf.MAX_NAMED, []
    try:
        conf.MAX_NAMED = 1
        (folder / "one.csv").write_bytes(table_1)
        (folder / "sub" / "two.md").write_bytes(b"earlier\nlines\n")
        conf.guarded(folder, tmp / "copy 2", "made-up script", lambda: ((folder / "one.csv").write_bytes(table_2), (folder / "sub" / "two.md").write_bytes(b"x")), answer(False), more.append)
    finally:
        conf.MAX_NAMED = limit
    described.append(len(context(more)) == 2 and context(more)[0].startswith("confirmation context | made-up script | one.csv | before the run: ") and context(more)[1] == "confirmation context | made-up script | 1 more files were given other content or removed and are not described here")

    # the list of hashes in force and the record of data files, through the central script: which files differ, with the SHA-256 that are compared
    for rel, content in (("Code/one.py", b"abc"), ("Code/two.py", b"two"), ("main.py", b"main"), ("data/one.csv", b"1"), ("data/two.csv", b"22")):
        (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp / rel).write_bytes(content)
    saved = (ac.HERE, ac.HASHES, ac.MONITORED_FOLDERS, ac.MONITORED_FILES, ac.NOT_MONITORED, ac.RECORD, ac.DATA_ROOTS, ac.SPLITS, sys.stdin)
    try:
        ac.HERE, ac.HASHES, ac.MONITORED_FOLDERS, ac.MONITORED_FILES, ac.NOT_MONITORED = tmp, tmp / "Code" / "records" / "hashes in force.sha256", ("Code",), ("main.py",), ("Code/records",)
        ac.RECORD, ac.DATA_ROOTS, ac.SPLITS = tmp / "Code" / "records" / "record.csv", {"Data splits": tmp / "data"}, tmp / "data"
        write = ac.argparse.Namespace(write=True)
        sys.stdin = io.StringIO("")
        printed(lambda: ac.hashes(write))
        printed(lambda: ac.fingerprint(write))
        (tmp / "Code" / "one.py").write_bytes(b"abd")
        (tmp / "Code" / "two.py").unlink()
        (tmp / "Code" / "new.py").write_bytes(b"new")
        (tmp / "data" / "one.csv").write_bytes(b"2")
        (tmp / "data" / "two.csv").unlink()
        (tmp / "data" / "new.csv").write_bytes(b"333")
        s1, text1 = printed(lambda: ac.hashes(write))
        s2, text2 = printed(lambda: ac.fingerprint(write))
    finally:
        ac.HERE, ac.HASHES, ac.MONITORED_FOLDERS, ac.MONITORED_FILES, ac.NOT_MONITORED, ac.RECORD, ac.DATA_ROOTS, ac.SPLITS, sys.stdin = saved
    c1, c2 = context(text1.splitlines()), context(text2.splitlines())
    lists = [s1 == 2 and s2 == 2,
             c1[:4] == ["confirmation context | the list of hashes in force | files listed=3 with the listed SHA-256=1 other content=1 absent=1 | files not in the list=1",
                        f"confirmation context | the list of hashes in force | other content | Code/one.py | SHA-256 listed {sha(b'abc')} | SHA-256 now {sha(b'abd')}",
                        f"confirmation context | the list of hashes in force | listed and absent now | Code/two.py | SHA-256 listed {sha(b'two')}",
                        f"confirmation context | the list of hashes in force | not in the list | Code/new.py | SHA-256 now {sha(b'new')}"],
             len(c1) == 7 and c1[4].startswith("confirmation context | the list of hashes in force | the file as it is | hashes in force.sha256 | bytes=") and "| the content that would be written |" in c1[5] and c1[6].startswith("confirmation context | the list of hashes in force | first line in which the two differ="),
             c2[:4] == ["confirmation context | the record of data file characteristics | files recorded=2 now=2 new=1 gone=1 other content=1",
                        f"confirmation context | the record of data file characteristics | other content | Data splits | one.csv | recorded bytes=1 sha256={sha(b'1')} | now bytes=1 sha256={sha(b'2')}",
                        f"confirmation context | the record of data file characteristics | recorded and gone now | Data splits | two.csv | recorded bytes=2 sha256={sha(b'22')}",
                        f"confirmation context | the record of data file characteristics | not in the record | Data splits | new.csv | now bytes=3 sha256={sha(b'333')}"],
             len(c2) == 7 and "| the file as it is | record.csv | bytes=" in c2[4] and "columns=6" in c2[4] and "columns=6" in c2[5],
             all(text.index("confirmation context |") < text.index("confirmation needed |") for text in (text1, text2))]
    lines_1, lines_2 = list(ds.hash_incident_lines({"a": "1", "b": "2"}, {"a": "1", "b": "2"})), list(ds.fingerprint_incident_lines({("r", "a"): (1, "h")}, {("r", "a"): (1, "h")}))
    lists.append(lines_1 == ["files listed=2 with the listed SHA-256=2 other content=0 absent=0 | files not in the list=0"] and lines_2 == ["files recorded=1 now=1 new=0 gone=0 other content=0"]
                 and len(list(ds.hash_incident_lines({str(i): "1" for i in range(9)}, {str(i): "2" for i in range(9)}, limit=4))) == 5)

    # the build: each original file that differs, by its recorded SHA-256, its SHA-256 now, its size and date, and its rows and columns now
    module = ac.pipeline_module()
    study = module.BY_NAME["illinois_wellness"]
    readable, unreadable = (f"{study.folder}/{f.rel}" for f in study.files[:2])
    kinds = [f.kind for f in study.files[:2]]
    downloads, splits = tmp / "downloads", tmp / "splits"
    splits.mkdir()
    (downloads / readable).parent.mkdir(parents=True)
    module.pd.DataFrame({"a": [1, 2], "b": [3.5, 4.5], "c": [5, 6]}).to_stata(downloads / readable, write_index=False)
    (downloads / unreadable).write_bytes(b"not a table")
    (downloads / "notes.txt").write_bytes(b"a made-up original file")
    (splits / "originals.sha256").write_text("".join(f"{digest}  {rel}\n" for rel, digest in ((readable, "1" * 64), (unreadable, "2" * 64), ("gone.txt", "3" * 64), ("notes.txt", "0" * 64))), encoding="utf-8")
    told, before = [], ds.fingerprint({"t": splits})
    status, text = printed(lambda: module.cmd_build(downloads, splits, None, answer(False), told.append))
    by_file = {line.split(" | ")[2]: line for line in told}
    note_date = conf.changed_at(downloads / "notes.txt")
    build = [kinds == ["stata", "stata"] and status == 2 and ds.fingerprint({"t": splits}) == before and len(told) == 4 and all(line.startswith("confirmation context | original file | ") for line in told),
             by_file["notes.txt"] == f"confirmation context | original file | notes.txt | SHA-256 recorded {'0' * 64} | SHA-256 now {sha(b'a made-up original file')} | bytes now=23 changed={note_date}",
             by_file["gone.txt"] == f"confirmation context | original file | gone.txt | SHA-256 recorded {'3' * 64} | absent now",
             by_file[readable].endswith(" rows now=2 columns now=3") and f"SHA-256 recorded {'1' * 64} | SHA-256 now {ds.sha256_file(downloads / readable)} | bytes now=" in by_file[readable],
             " rows and columns now=not readable as a table (" in by_file[unreadable] and "bytes now=11 " in by_file[unreadable],
             module.original_incidents({"a": "1", "b": "2", "c": "3"}, {"a": "1", "b": "9", "d": "44"}, {"d": "55", "a": "1", "e": "6"}) == [("b", "SHA-256 recorded 2", "SHA-256 now 9"), ("c", "SHA-256 recorded 3", "absent now"), ("d", "SHA-256 recorded at the download begins 55", "SHA-256 now 44")],
             module.original_incidents({}, {}, {}) == []]
    limit, few = module.MAX_DESCRIBED, []
    try:
        module.MAX_DESCRIBED = 1
        printed(lambda: module.cmd_build(downloads, splits, None, None, few.append))
    finally:
        module.MAX_DESCRIBED = limit
    build.append(len(few) == 2 and few[1] == "confirmation context | original files | 3 more differ and are not described here; 'verify' gives the numbers")
report(all(shapes) and all(written) and all(described) and all(lists) and all(build), "T24",
       "with every question the files it is about are described by what the code compares: a content is described by its bytes, its lines, its columns (the fields of the first line of a .csv file), and its SHA-256, a file also by the date of its last change, and two contents by the first line in which they differ; "
       "before a file is replaced, three lines give the file as it is, the content that would be written and that first line, and nothing is printed where the content is the same; "
       "before the question about a script's tables, each file is described as it was before the run, from the kept copy and with its earlier date, and as it is now, a removed file as absent, and files beyond the limit are counted; "
       "before the list of hashes or the record of data files is written anew, the files that differ are named with the SHA-256 and bytes that are compared, and these lines stand before the question; "
       "before the build's question, each original file that differs is described by its recorded SHA-256 and its SHA-256 now, a missing file as absent, a data file of a dataset with its rows and columns as they are now or, where it cannot be read as a table, with that fact",
       f"descriptions of contents right={sum(shapes)} of {len(shapes)} before a replacement right={sum(written)} of {len(written)} a script's tables right={sum(described)} of {len(described)} "
       f"list and record right={sum(lists)} of {len(lists)} build right={sum(build)} of {len(build)}")

# T25  commentary is not monitored (added 2026-11-22; decision record, entries 181 to 183)
def writers(file_name: str, sources: list[str]) -> int:
    """The number of sources that write a file of this name. A source counts where the text ("name").write_text( stands in it, or where a line gives a path of that name to a variable (X = ... / "name") and a line begins with X.write_text( . Pure."""
    count = 0
    for source in sources:
        variables = [line.split("=")[0].strip() for line in source.splitlines() if "=" in line and line.rstrip().endswith(f'/ "{file_name}"')]
        count += f'"{file_name}").write_text(' in source or any(f"\n{variable}.write_text(" in source for variable in variables)
    return count


now = ac.hashes_now()
sources = [p.read_text(encoding="utf-8") for p in sorted(ac.HERE.rglob("*.py")) if "__pycache__" not in p.parts and "Data splits" not in p.parts and p.name != "test_aggregate_comparison.py"]   # the programs of the method, a few thousand lines in all; this file is left out because it names documents itself
documents = sorted(p.relative_to(ac.HERE).as_posix() for folder in ac.MONITORED_FOLDERS for p in (ac.HERE / folder).rglob("*.md") if not p.relative_to(ac.HERE).as_posix().startswith("Central script/records/"))
by_program = [name for name in documents if writers(Path(name).name, sources)]
by_no_program = [name for name in documents if not writers(Path(name).name, sources)]
result_document = "Analysis/27 Lines at 5 percent/Lines at 5 percent.md"
detector = writers("a.md", ['(HERE / "a.md").write_text(text)', 'OUT = HERE / "a.md"\nOUT.write_text(text)', 'OUT = HERE / "a.md"\nprint(OUT)', 'see "a.md"', 'OUT = HERE / "b.md"\nOUT.write_text(text)']) == 2   # made-up sources: the two ways of writing count, naming alone does not
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    (tmp / "Code" / "records").mkdir(parents=True)
    for name in ("note.md", "table.md", "step.py"):
        (tmp / "Code" / name).write_text(name + "\n", encoding="utf-8")
    made_up = sorted(ds.hashes_of(tmp, ("Code",), (), ("Code/note.md",)))
    single = ds.left_out_files(tmp, ("Code/records", "Code/note.md", "Code/no such file.md", "Code"))
    saved = (ac.HERE, ac.HASHES, ac.MONITORED_FOLDERS, ac.MONITORED_FILES, ac.NOT_MONITORED)
    saved_input = sys.stdin
    request = lambda **given: ac.argparse.Namespace(**{"write": False, **given})
    try:
        ac.HERE, ac.HASHES, ac.MONITORED_FOLDERS, ac.MONITORED_FILES, ac.NOT_MONITORED = tmp, tmp / "Code" / "records" / "hashes in force.sha256", ("Code",), (), ("Code/records",)
        e0, earlier0 = printed(lambda: ac.hashes(request(write=True)))                       # at first every file is checked: no list yet, so it is written, and no question is put
        earlier_names = sorted(ds.read_hash_list(ac.HASHES))
        earlier_bytes = ac.HASHES.read_bytes()
        ac.NOT_MONITORED = ("Code/records", "Code/note.md")                                  # from here on the note is left out of the checks; the list still names it
        t1, moved1 = printed(lambda: ac.hashes(request()))
        tn, moved_warned = printed(ac.hash_warnings)
        told, told_plain = list(ac.hash_list_lines(True)), list(ac.hash_list_lines(False))   # what 'status' says about the list at this moment, with and without hashing the files
        sys.stdin = io.StringIO("")                                                          # a made-up input in the place of the standard input: no answer can be read
        t2, moved2 = printed(lambda: ac.hashes(request(write=True)))                        # writing the list anew would replace it: asked, not answered, not written
        kept_list = ac.HASHES.read_bytes() == earlier_bytes
        sys.stdin = io.StringIO("yes\n")
        w0, written0 = printed(lambda: ac.hashes(request(write=True)))                       # the typed answer yes: the list is written anew, without the note
        listed_names = sorted(ds.read_hash_list(ac.HASHES))
        (tmp / "Code" / "note.md").write_text("the note, changed\n", encoding="utf-8")       # the file named as left out is changed
        c1, compared1 = printed(lambda: ac.hashes(request()))
        n1, warned1 = printed(ac.hash_warnings)
        (tmp / "Code" / "table.md").write_text("the table, changed\n", encoding="utf-8")     # its neighbour, a document that counts as a result, is changed
        c2, compared2 = printed(lambda: ac.hashes(request()))
        n2, warned2 = printed(ac.hash_warnings)
    finally:
        ac.HERE, ac.HASHES, ac.MONITORED_FOLDERS, ac.MONITORED_FILES, ac.NOT_MONITORED = saved
        sys.stdin = saved_input
with tempfile.TemporaryDirectory() as tmp:      # names that only begin like a left-out name are not left out (added after a mutation check found that no test looked at this)
    tmp = Path(tmp)
    (tmp / "Code" / "records").mkdir(parents=True)
    (tmp / "Code" / "records 2").mkdir()
    for name in ("note.md", "note.md.txt", "records/a.txt", "records 2/b.txt"):
        (tmp / "Code" / name).write_text(name + "\n", encoding="utf-8")
    exact_names = sorted(ds.hashes_of(tmp, ("Code",), (), ("Code/records", "Code/note.md"))) == ["Code/note.md.txt", "Code/records 2/b.txt"]
named_line = "not in the file checks | documents that no program writes: the file checks apply to analysis steps, not to commentary | files=1 | Code/note.md"
still_there = "no longer among the checked files (the file exists)"
leaving = (e0 == 0 and earlier0.startswith("list written | files=3 |") and earlier_names == ["Code/note.md", "Code/step.py", "Code/table.md"]
           and t1 == 1 and "other content=0 absent=0 listed and no longer checked=1 | files not in the list=0" in moved1 and f"    listed, and {still_there} | Code/note.md" in moved1.splitlines() and "    absent | Code/note.md" not in moved1
           and tn == 1 and moved_warned.splitlines()[0] == f"warning | hash mismatch | Code/note.md | named in the list of hashes in force, and {still_there}" and "listed and absent=0 listed and no longer checked=1 |" in moved_warned and "absent now" not in moved_warned
           and len(told) == 2 and told[0].startswith("list of hashes in force | files listed=3 changed=") and told[1] == "list of hashes in force | hashed now | files listed=3 with the listed SHA-256=2 other content=0 absent=0 listed and no longer checked=1 | files not in the list=0" and told_plain == told[:1]
           and t2 == 2 and "confirmation needed | the list of hashes in force exists with other content" in moved2 and "list NOT written" in moved2 and kept_list
           and any(line.startswith(f"confirmation context | the list of hashes in force | listed, and {still_there} | Code/note.md | SHA-256 listed ") for line in moved2.splitlines()) and "listed and absent now" not in moved2)
behaviour = (leaving and w0 == 0 and "list written anew after the person's yes | files=2 |" in written0 and named_line in written0.splitlines() and listed_names == ["Code/step.py", "Code/table.md"]
             and c1 == 0 and "other content=0 absent=0" in compared1 and "files not in the list=0" in compared1 and named_line in compared1.splitlines() and (n1, warned1) == (0, "")
             and c2 == 1 and "    other content | Code/table.md" in compared2 and n2 == 1 and warned2.startswith("warning | hash mismatch | Code/table.md |"))
real_line = ds.left_out_files(ac.HERE, ac.NOT_MONITORED) == list(ac.COMMENTARY)
report(len(ac.COMMENTARY) == 4 and detector and by_no_program == sorted(ac.COMMENTARY) and not any(name in now for name in by_no_program) and len(by_program) >= 1 and all(name in now for name in by_program) and result_document in by_program
       and "Data pipeline/split_pipeline.py" in now and made_up == ["Code/step.py", "Code/table.md"] and exact_names and single == ["Code/note.md"] and behaviour and real_line, "T25",
       "the file checks apply to analysis steps and not to commentary: the documents named as commentary are exactly the documents under the monitored folders that no program of the method writes, and none of them is among the monitored files; "
       "every document that a script writes is among them, and so is a program of the data pipeline; on a made-up folder the list does not hold the file named as left out, while a file or folder whose name only begins like a left-out name is held, a change of the left-out file gives no difference and no warning, "
       "the comparison names it in one line, and a change of its neighbour is reported as a difference and with a warning; at the moment a file leaves the checks, the list that still names it is reported as out of date, "
       "the file is said to exist and to be no longer among the checked files and is not called absent, by the comparison, by the warning, by the lines before the question and by what 'status' says, and the list is written anew only after the typed answer yes",
       f"commentary named={len(ac.COMMENTARY)} documents under the monitored folders={len(documents)} written by no program={len(by_no_program)} written by a program={len(by_program)} of them monitored={sum(name in now for name in by_program)} "
       f"detector right on made-up sources={detector} monitored files={len(now)} made-up files kept={len(made_up)} of 3 names that only begin like a left-out name are kept={exact_names} a file that leaves the checks is reported right={leaving} behaviour on the made-up folder right={behaviour} commentary named by the comparison={real_line}")

# T26  after a build that wrote nothing, and the limit on a program's printed text (added 2026-11-22, after the points of a second reader of the code)
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp).resolve()
    saved = (ac.HERE, ac.SPLITS, ac.DOWNLOADS, ac.run, ac.MAX_PRINTED)
    calls = []

    def made_up_run(build_status: int, builds_copies: bool):
        """A function in the place of the one that starts a script: 'baseline' writes the record of the original files, 'build' ends with the given status and, if wanted, makes a folder of copies; every call is noted."""
        def start(arguments, folder):
            calls.append(arguments[:2])
            place = Path(arguments[arguments.index("--splits") + 1]) if "--splits" in arguments else ac.SPLITS
            if arguments[1] == "baseline":
                place.mkdir(parents=True, exist_ok=True)
                (place / "originals.sha256").write_text("0" * 64 + "  made up\n", encoding="utf-8")
            if arguments[1] == "build":
                if builds_copies:
                    (place / "training").mkdir()
                return build_status
            return 0
        return start

    try:
        ac.HERE, ac.DOWNLOADS = tmp / "project" / "method", tmp / "no downloads"
        ac.SPLITS, records, target = ac.HERE / "Data splits", ac.HERE / "Data splits (project records)", tmp / "elsewhere" / "rebuilt"
        records.mkdir(parents=True)
        request = lambda **given: ac.argparse.Namespace(**{"only": "x", "rebuild_into": None, "hash": False, "files": False, **given})
        steps = lambda: [calls.pop(0) for _ in range(len(calls))]
        ac.run = made_up_run(2, False)                                                          # a build that is not confirmed: status 2, nothing written
        s1, text1 = printed(lambda: ac.extract(request()))
        calls_1, there_1 = steps(), sorted(p.name for p in ac.SPLITS.iterdir())               # nothing is deleted (changed 2026-11-23, the student's decision of entry 186): the record that the request wrote stays
        s1b, text1b = printed(lambda: ac.extract(request()))                                    # asked for again: a folder that holds nothing but that record is not taken for the project's records; the build goes on from it
        calls_1b, there_1b = steps(), sorted(p.name for p in ac.SPLITS.iterdir())
        (ac.SPLITS / "build_info.json").write_text('{"built_at": "made up"}', encoding="utf-8")                      # with one more record file it is a folder of records: the advice to rename it, and nothing is started
        s1c, text1c = printed(lambda: ac.extract(request()))
        calls_1c = steps()
        shutil.rmtree(ac.SPLITS)                                                                # removed by this test, in its own temporary folder
        ac.run = made_up_run(0, True)                                                           # a build that writes copies
        s2, text2 = printed(lambda: ac.extract(request()))
        calls_2, record_2 = steps(), (ac.SPLITS / "originals.sha256").is_file()
        shutil.rmtree(ac.SPLITS)
        ac.run = made_up_run(1, False)                                                          # a build that stops at a check of the original files: status 1, nothing written
        s3, text3 = printed(lambda: ac.extract(request()))
        calls_3, there_3 = steps(), sorted(p.name for p in ac.SPLITS.iterdir())
        ac.run = made_up_run(2, False)
        s4, text4 = printed(lambda: ac.extract(request(rebuild_into=target)))                   # a rebuild elsewhere that is not confirmed: no verify, no comparison
        calls_4, left_4 = steps(), sorted(p.name for p in target.iterdir())
        s5, text5 = printed(lambda: ac.rebuild_and_compare(("x",)))                             # the second build of 'idempotence', not confirmed
        calls_5 = steps()
        ac.run = made_up_run(0, True)
        s6, text6 = printed(lambda: ac.rebuild_and_compare(("x",)))                             # and with copies written: compared
        calls_6 = steps()
        (tmp / "loud.py").write_text("print('a' * 30)\nprint('b' * 30)\n", encoding="utf-8")
        whole = ac.run_captured(["loud.py"], tmp)
        ac.MAX_PRINTED = 40
        cut = ac.run_captured(["loud.py"], tmp)
    finally:
        ac.HERE, ac.SPLITS, ac.DOWNLOADS, ac.run, ac.MAX_PRINTED = saved
baseline_and_build = [["split_pipeline.py", "baseline"], ["split_pipeline.py", "build"]]
decision = "decision | build | no copies and no records exist in the split folder"
stays = lambda text: sum(line.startswith("split folder | the build wrote nothing | ") and "nothing is deleted" in line for line in text.splitlines()) == 1
nothing_written = (s1 == 2 and calls_1 == baseline_and_build and there_1 == ["originals.sha256"] and decision in text1.splitlines() and stays(text1) and "build | exit status 0 2" in text1.splitlines()
                   and s1b == 2 and calls_1b == baseline_and_build and there_1b == ["originals.sha256"] and decision not in text1b and "rename" not in text1b and stays(text1b)
                   and sum(line.startswith("decision | build | the split folder holds nothing but the record of the original files' hashes") for line in text1b.splitlines()) == 1
                   and s1c == 2 and calls_1c == [] and sum(line.startswith("decision | stop | the split folder holds the project's records") and "rename" in line for line in text1c.splitlines()) == 1
                   and s3 == 1 and calls_3 == baseline_and_build and there_3 == ["originals.sha256"] and stays(text3)
                   and not hasattr(ac, "undo_baseline") and "unlink(" not in Path(ac.__file__).read_text(encoding="utf-8") and "rmdir(" not in Path(ac.__file__).read_text(encoding="utf-8"))
copies_written = s2 == 0 and calls_2 == baseline_and_build + [["compare_split_records.py", str(records)]] and record_2 and "the build wrote nothing" not in text2
elsewhere = (s4 == 2 and calls_4 == baseline_and_build and left_4 == ["originals.sha256"] and "rebuild | exit status baseline=0 build=2 verify=not run comparison=not run" in text4.splitlines() and "holds copies of the data" not in text4
             and s5 == 2 and calls_5 == baseline_and_build and "comparison=not run" in text5 and sum(line.startswith("comparison | not run |") for line in text5.splitlines()) == 1
             and s6 == 0 and len(calls_6) == 3 and calls_6[2][0] == "compare_split_records.py" and "comparison=0" in text6)
limit = whole == (0, "a" * 30 + "\n" + "b" * 30 + "\n") and cut[0] == 1 and cut[1].startswith("a" * 30 + "\n" + "b" * 9 + "\n[the printed text was cut here") and len(cut[1]) < 200
report(nothing_written and copies_written and elsewhere and limit, "T26",
       "after a build that wrote nothing (not confirmed, or stopped at a check of the original files), 'extract' compares nothing and deletes nothing: the record of the original files that it had written stays, and a line says so; "
       "a second request finds a folder that holds nothing but that record, does not take it for the project's records, and lets the build go on from it; a folder with a further record file still leads to the advice to rename it; the central script holds no call that deletes a file or a folder; "
       "after a build that wrote copies the comparison is started; "
       "a rebuild elsewhere and the second build start no verify and no comparison after a build that wrote nothing, and say so; "
       "of a program's printed text at most a set number of characters is read into memory, and a program that prints more is cut and counts as failed",
       f"exit status={(s1, s1b, s1c, s2, s3, s4, s5, s6)} after a build that wrote nothing right={nothing_written} after a build that wrote copies right={copies_written} rebuild elsewhere and second build right={elsewhere} "
       f"limit on the printed text right={limit} characters returned with a limit of 40={len(cut[1])}")

# T27  the comparisons of SHA-256 values leave the commentary out, and the question says which inputs count (added 2026-11-23; decision record, entry 186)
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp).resolve()
    root = tmp / "made up"
    (root / "sub").mkdir(parents=True)
    for name, data in (("table.md", b"earlier table"), ("note.md", b"earlier note"), ("sub/note.md", b"earlier sub note")):
        (root / name).write_bytes(data)
    whole, part = ds.fingerprint({"r": root}), ds.fingerprint({"r": root, "s": root / "sub"}, (("r", "note.md"), ("s", "note.md")))
    prints = sorted(whole) == [("r", "note.md"), ("r", "sub/note.md"), ("r", "table.md")] and sorted(part) == [("r", "sub/note.md"), ("r", "table.md")]      # left out by root and path: the same file under another root name is left out only where it is named
    under = ds.left_out_under("Analysis/23 x", ("Analysis/23 x/a.md", "Analysis/23 xy/b.md", "Central script/c.md", "Analysis/23 x/sub/d.md")) == ("a.md", "sub/d.md")
    asked, said = [], []
    def change():
        (root / "note.md").write_bytes(b"new note")
        (root / "table.md").write_bytes(b"new table")
    def no(what, yes, no):
        asked.append(what)
        return False
    r1 = conf.guarded(root, tmp / "copy 1", "made-up script", change, no, said.append, left_out=("note.md",))
    after_no = ((root / "note.md").read_bytes(), (root / "table.md").read_bytes())
    r2 = conf.guarded(root, tmp / "copy 2", "made-up script", lambda: (root / "note.md").write_bytes(b"newer note") and None, no, said.append, left_out=("note.md",))
    guard = (r1[1:] == ("denied", ["table.md"]) and len(asked) == 1 and "files=1: table.md" in asked[0] and after_no == (b"new note", b"earlier table") and not any("note.md |" in line and "sub/" not in line for line in said if line.startswith("confirmation context"))
             and r2[1:] == ("nothing replaced", []) and len(asked) == 1 and (root / "note.md").read_bytes() == b"newer note")
    lines = []
    conf.ask("made up", "y", "n", io.StringIO("Y\n"), lines.append)
    prompt = lines[1] == "confirmation | type yes or no, then the Enter key | y and n count as well, in small or capital letters; after any other line the question is put again, three times at most" and lines[2] == "confirmation | answer read=yes | approved"
    record_only = [ds.only_record_of_originals(tmp / "nothing")]
    (tmp / "s").mkdir()
    record_only.append(ds.only_record_of_originals(tmp / "s"))
    (tmp / "s" / "originals.sha256").write_text("x", encoding="utf-8")
    record_only.append(ds.only_record_of_originals(tmp / "s"))
    (tmp / "s" / "training").mkdir()
    (tmp / "s" / "training" / "t.csv").write_text("x", encoding="utf-8")
    record_only.append(ds.only_record_of_originals(tmp / "s"))
    saved_27 = (ac.ANALYSIS, ac.COMMENTARY, ac.rc.run_one, sys.stdin)                           # the central script's run of scripts, with a made-up function in the place of the one that runs a script: it changes the document of the folder that is named as commentary
    try:
        (tmp / "Analysis" / "made").mkdir(parents=True)
        (tmp / "Analysis" / "made" / "note.md").write_bytes(b"earlier note")
        ac.ANALYSIS, ac.COMMENTARY, sys.stdin = tmp / "Analysis", ("Analysis/made/note.md",), io.StringIO("")
        ac.rc.run_one = lambda folder, script, needed, scratch, number: ((tmp / "Analysis" / folder / "note.md").write_bytes(b"new note"), ("SAME", "made up"))[1]
        s_run, text_run = printed(lambda: ac.run_scripts([("made", "s.py", ())]))
        quiet_run = s_run == 0 and "confirmation" not in text_run and (tmp / "Analysis" / "made" / "note.md").read_bytes() == b"new note"
        ac.COMMENTARY = ()
        s_asked, text_asked = printed(lambda: ac.run_scripts([("made", "s.py", ())]))               # and without that name the same change is asked about and, with no answer, put back: so the case above shows the leaving out
        quiet_run = quiet_run and text_asked.count("confirmation needed |") == 0                     # the second run writes the content the file holds already, so nothing is asked
        (tmp / "Analysis" / "made" / "note.md").write_bytes(b"earlier note")
        s_asked, text_asked = printed(lambda: ac.run_scripts([("made", "s.py", ())]))
        quiet_run = quiet_run and text_asked.count("confirmation needed |") == 1 and (tmp / "Analysis" / "made" / "note.md").read_bytes() == b"earlier note"
    finally:
        ac.ANALYSIS, ac.COMMENTARY, ac.rc.run_one, sys.stdin = saved_27
real = (quiet_run and ac.COMMENTARY is ds.COMMENTARY and ac.NOT_FINGERPRINTED == tuple(("method folder", name) for name in ac.COMMENTARY) and len(ac.NOT_FINGERPRINTED) == 4
        and ds.left_out_under("Analysis/23 Band yardsticks", ac.COMMENTARY) == ("Published yardsticks and study documents.md",) and ds.left_out_under("Analysis/27 Lines at 5 percent", ac.COMMENTARY) == ())
report(prints and under and guard and prompt and record_only == [False, False, True, False] and real, "T27",
       "the comparisons of SHA-256 values leave the documents that no program writes out: a fingerprint does not hold a file that is named as left out; the guard around a run neither asks about such a file nor puts it back, while a table changed in the same run is asked about and put back after a no; "
       "the central script leaves its four documents out of the comparison of all files and names for each script's folder the documents of that folder; the question's own line says which inputs count; a split folder counts as holding only the record of the original files where that is its one file",
       f"fingerprint right={prints} paths under a folder right={under} guard right={guard} questions put={len(asked)} prompt right={prompt} folder with only the record={record_only} tables of the central script right={real}")

# T14
s, text = printed(lambda: ac.main(["analysis", "--steps", "999"]))
own = [line for line in text.splitlines() if not line.startswith("warning | hash mismatch")]   # a warning of a hash mismatch may stand before the decision; it stops nothing and is not what this test is about (changed 2026-11-22: the test had failed whenever a file differed from the list of hashes in force)
report(s == 2 and len(own) == 1 and own[0].startswith("decision | stop | no such step: 999"), "T14", "a request for a step that does not exist stops with status 2 before any script is started; the decision is the one line printed besides warnings of a hash mismatch", f"exit status={s} lines besides warnings={len(own)}")

print(f"tests | total={len(RESULTS)} passed={sum(RESULTS)} failed={len(RESULTS) - sum(RESULTS)}")
sys.exit(0 if all(RESULTS) else 1)
