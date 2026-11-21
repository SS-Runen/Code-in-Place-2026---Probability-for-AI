#!/usr/bin/env python3
"""Central script of the analysis method "Comparison of Aggregate Health Metrics" (2026-11-21).

One place from which the parts of this method are run, one at a time or from end to end:

    python -I -B aggregate_comparison.py                      what is on disk (runs nothing)
    python -I -B aggregate_comparison.py status --files --hash
    python -I -B aggregate_comparison.py verify               data integrity: originals and copies against their records
    python -I -B aggregate_comparison.py extract              training and test copies: describe them; build only where none exist
    python -I -B aggregate_comparison.py extract --rebuild-into /tmp/rebuilt-split --only illinois_wellness,oregon_health_insurance
    python -I -B aggregate_comparison.py pipeline-tests --sandbox /tmp/pipeline-test-sandbox
    python -I -B aggregate_comparison.py analysis --list
    python -I -B aggregate_comparison.py analysis             every analysis script, compared with its saved output
    python -I -B aggregate_comparison.py analysis --steps 22,27/thresholds.py
    python -I -B aggregate_comparison.py analysis --from 22 --to 28
    python -I -B aggregate_comparison.py analysis --group adopted
    python -I -B aggregate_comparison.py idempotence          verify, a second build of the data in use, every script twice; no file may change
    python -I -B aggregate_comparison.py fingerprint --compare
    python -I -B aggregate_comparison.py all

This file is a controller. It holds no analysis and no data handling: each segment below passes the request on to
code that exists elsewhere in this folder, and every script is started in its own folder, in a new Python process
with the flags -I and -B, exactly as when it is started by hand. The list of analysis scripts is not repeated here:
it is the table SCRIPTS of "Analysis/22 Replication check/replication_check.py".

To adapt it: a new analysis script is a new line in that table SCRIPTS; a new segment is a new function here and a
new line in the table SEGMENTS at the end of this file; a named chain of steps is a new line in GROUPS.

Separation from other analysis methods: this file uses only paths inside its own folder, and "Data downloads"
beside that folder, which it only reads. It imports nothing from another method's folder and lists no such folder.

The test sets: "open-test-set" and "final-test" exist for the student. Opening a test set is the student's decision;
"open-test-set" refuses unless the flag --student-decision is typed. "final-test" stops by itself while a test set
is locked. No other segment reads a value of a test copy ("verify", "fingerprint" and "idempotence" hash the files).
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOWNLOADS = HERE.parent / "Data downloads"
PIPELINE, SPLITS, ANALYSIS, HELPERS = HERE / "Data pipeline", HERE / "Data splits", HERE / "Analysis", HERE / "Central script"
TOOLS = ANALYSIS / "22 Replication check"
TEST_RULE = ANALYSIS / "28 Program for the test rule"
RECORD = HELPERS / "records" / "data file characteristics.csv"
DATA_ROOTS = {"Data downloads": DOWNLOADS, "Data splits": SPLITS}                 # the data files: originals and everything the build generated
ALL_ROOTS = {"Data downloads": DOWNLOADS, "method folder": HERE}                  # every file the method reads or writes

sys.path[:0] = [str(HELPERS), str(TOOLS)]
import disk_state as ds            # descriptions and fingerprints of what is on disk
import replication_check as rc     # the table of analysis scripts, and the function that runs one and compares

GROUPS = {"adopted": ("22", "27", "28"),   # the chain behind the present results: reference results, lines at 5%, program for the test rule
          "functions": ("30",)}            # the idempotence checks of the functions behind the results
RESULT_CHAIN = "adopted"                   # the datasets that this chain reads are the datasets in use: the scope of the idempotence checks of the data pipeline


def run(arguments: list[str], folder: Path) -> int:
    """Start a script of this method in its own folder, in a new Python process (-I -B). Returns its exit status."""
    sys.stdout.flush()
    return subprocess.run([sys.executable, "-I", "-B", *arguments], cwd=folder).returncode


def emit(lines) -> None:
    for line in lines:
        print(line, flush=True)


def outside_project(folder: Path) -> bool:
    """True if a folder lies outside the project folder (the parent of this method's folder). Pure."""
    project = HERE.parent
    return folder != project and project not in folder.parents and folder not in project.parents


def select(scripts, steps: tuple[str, ...] = (), first: int | None = None, last: int | None = None) -> list:
    """The rows of the script table that a request names. Pure.

    steps: folder numbers ("22") or one script ("27/thresholds.py"); empty means every row.
    first, last: lowest and highest folder number. A step that matches no row is refused.
    """
    number = lambda row: int(row[0].split()[0])
    wanted = {s.strip().lstrip("0") or "0" for s in steps if s.strip()}
    names = lambda row: {str(number(row)), f"{number(row)}/{row[1]}"}
    unknown = sorted(w for w in wanted if not any(w in names(row) for row in scripts))
    if unknown:
        raise ValueError("no such step: " + ", ".join(unknown))
    return [row for row in scripts if (not wanted or wanted & names(row)) and (first is None or number(row) >= first) and (last is None or number(row) <= last)]


def scope(scripts, steps: tuple[str, ...]) -> tuple[str, ...]:
    """The datasets in use: every dataset that a script of the given steps reads, in sorted order. Pure.

    The idempotence checks of the data pipeline cover these datasets and no other. The list is worked out from the
    script table, so a dataset that the chain behind the results starts to read is covered without a further change.
    Datasets that no result uses are not rebuilt ("Central script/Idempotence checks.md").
    """
    return tuple(sorted({dataset for row in select(scripts, steps) for dataset in row[2]}))


def chosen(a) -> list:
    steps = tuple(a.steps.split(",")) if a.steps else ()
    if a.group:
        steps += GROUPS[a.group]
    return select(rc.SCRIPTS, steps, a.first, a.last)


def run_scripts(rows) -> int:
    """Run analysis scripts with replication_check.run_one and print one line per script, in that file's form."""
    counts = {"SAME": 0, "DIFFERENT": 0, "NOT RUN": 0, "FAILED": 0}
    with tempfile.TemporaryDirectory() as scratch:
        for number, (folder, script, needed) in enumerate(rows, start=1):
            result, numbers = rc.run_one(folder, script, needed, Path(scratch), number)
            counts[result] += 1
            print(f"{result} | {folder}/{script} | {numbers}", flush=True)
    print(f"scripts | listed={len(rows)} same={counts['SAME']} different={counts['DIFFERENT']} not run={counts['NOT RUN']} failed={counts['FAILED']}")
    return 1 if counts["DIFFERENT"] or counts["FAILED"] else 0


def status(a) -> int:
    print(ds.software_line())
    print(f"method folder | {HERE}")
    emit(ds.originals_lines(DOWNLOADS, SPLITS, a.hash))
    emit(ds.copies_lines(SPLITS, a.hash, a.files))
    emit(ds.lock_lines(SPLITS))
    emit(ds.outputs_lines(ANALYSIS, rc.SCRIPTS, a.hash, a.files))
    print(f"record of data file characteristics | {'lines=' + str(len(ds.read_fingerprint(RECORD))) + ' changed=' + ds.changed_at(RECORD) if RECORD.is_file() else 'absent'} | {RECORD.relative_to(HERE)}")
    return 0


def verify(a) -> int:
    return run(["split_pipeline.py", "verify"], PIPELINE)


def extract(a) -> int:
    """Training and test copies from the downloaded files. The downloads are only read; existing copies are never rewritten."""
    only = ["--only", a.only] if a.only else []
    emit(ds.originals_lines(DOWNLOADS, SPLITS, a.hash))
    emit(ds.copies_lines(SPLITS, a.hash, a.files, tuple(a.only.split(",")) if a.only else ()))
    if a.rebuild_into:
        target = a.rebuild_into.resolve()
        if target.exists() or not outside_project(target):
            print(f"decision | stop | the folder for a rebuild must not exist yet and must lie outside the project | {target}")
            return 2
        print(f"decision | rebuild into a separate folder and compare with this folder's records | {target}")
        place = ["--splits", str(target)]
        state = [run(["split_pipeline.py", "baseline", *place], PIPELINE), run(["split_pipeline.py", "build", *place, *only], PIPELINE), run(["split_pipeline.py", "verify", *place], PIPELINE),
                 run(["compare_split_records.py", str(SPLITS), str(target)], TOOLS)]
        print(f"rebuild | exit status baseline={state[0]} build={state[1]} verify={state[2]} comparison={state[3]}")
        print(f"note | the rebuilt folder holds copies of the data, test rows included; delete it when you are done | {target}")
        return max(state)
    state = ds.split_state(SPLITS)
    if state == "copies present":
        print("decision | skip | copies exist and the pipeline never overwrites; 'verify' checks them, '--rebuild-into <new folder>' builds them again elsewhere and compares")
        return 0
    if state == "records only":
        print("decision | stop | the split folder holds the project's records and no copies. The pipeline needs an empty place: rename the folder 'Data splits' to "
              "'Data splits (project records)' and run this segment again (Methods and replication guide.md, section 7.2).")
        return 2
    print("decision | build | no copies and no records exist in the split folder")
    state = [run(["split_pipeline.py", "baseline"], PIPELINE), run(["split_pipeline.py", "build", *only], PIPELINE)]
    records = HERE / "Data splits (project records)"
    if records.is_dir():
        state.append(run(["compare_split_records.py", str(records), str(SPLITS)], TOOLS))
    print("build | exit status " + " ".join(str(s) for s in state))
    return max(state)


def pipeline_tests(a) -> int:
    if not a.sandbox:
        print("decision | not run | the tests of the pipeline need --sandbox <a new folder outside the project>; they copy original data there")
        return 2
    sandbox = a.sandbox.resolve()
    if sandbox.exists() or not outside_project(sandbox):
        print(f"decision | stop | the sandbox must not exist yet and must lie outside the project | {sandbox}")
        return 2
    state = [run(["test_split_checks.py", "--sandbox", str(sandbox / "split checks")], PIPELINE), run(["test_pipeline_functions.py", "--sandbox", str(sandbox / "functions")], PIPELINE),
             run(["check_readme_numbers.py"], PIPELINE)]
    print(f"pipeline tests | exit status test_split_checks={state[0]} test_pipeline_functions={state[1]} check_readme_numbers={state[2]}")
    if sandbox.exists():
        print(f"note | the sandbox holds copies of original data, test rows included; delete it when you are done | {sandbox}")
    return max(state)


def analysis(a) -> int:
    rows = chosen(a)
    if a.list:
        emit(ds.outputs_lines(ANALYSIS, rows, a.hash, True))
        print("groups | " + " ; ".join(f"{name}: steps {', '.join(steps)}" for name, steps in GROUPS.items()))
        return 0
    print(ds.software_line())
    print(f"decision | run {len(rows)} of {len(rc.SCRIPTS)} scripts | each script overwrites its own tables with what it calculates; what it prints is compared with the saved output and not saved")
    return run_scripts(rows)


def rebuild_and_compare(datasets: tuple[str, ...]) -> int:
    """Build the given datasets a second time in a temporary folder outside the project, compare every generated file by SHA-256 with this folder's copies, delete the folder."""
    with tempfile.TemporaryDirectory(prefix="second build ") as scratch:
        target = Path(scratch).resolve() / "Data splits"
        if not outside_project(target):
            print(f"decision | stop | the temporary folder lies inside the project | {target}")
            return 2
        place = ["--splits", str(target)]
        state = [run(["split_pipeline.py", "baseline", *place], PIPELINE), run(["split_pipeline.py", "build", *place, "--only", ",".join(datasets)], PIPELINE),
                 run(["compare_split_records.py", str(SPLITS), str(target)], TOOLS)]
    print(f"second build | datasets={','.join(datasets)} | exit status baseline={state[0]} build={state[1]} comparison={state[2]} | temporary folder deleted={not Path(scratch).exists()}")
    return max(state)


def idempotence(a) -> int:
    """Run the parts of the method again; no result may differ and no file of the method and no data file may change.

    Data pipeline: verify, then a second build of the datasets in use, compared with the existing copies.
    Analysis: the chosen scripts (default: all, the function checks of step 30 among them), a.runs times.
    Around every part: a fingerprint (size and SHA-256) of every file of the method folder and of the downloads.
    """
    rows, worst = chosen(a), 0
    datasets = scope(rc.SCRIPTS, GROUPS[RESULT_CHAIN])
    before = ds.fingerprint(ALL_ROOTS)
    print(f"fingerprint before | files={len(before)}")
    print(f"datasets in use (read by the chain '{RESULT_CHAIN}') | {len(datasets)} | {', '.join(datasets)}")

    def unchanged(label: str) -> int:
        after = ds.fingerprint(ALL_ROOTS)
        print(f"{label} | compared with the state before the first part")
        emit(ds.difference_lines(before, after))
        return 0 if after == before else 1

    if ds.split_state(SPLITS) != "copies present":
        print("decision | stop | no copies exist; 'extract' builds them")
        return 2
    worst = max(worst, verify(a), unchanged("after verify"))
    worst = max(worst, rebuild_and_compare(datasets), unchanged("after the second build"))
    for i in range(1, a.runs + 1):
        worst = max(worst, run_scripts(rows), unchanged(f"after run {i} of {a.runs} of the scripts"))
    print("idempotence | " + ("no result differs and no file changed" if worst == 0 else "A RESULT DIFFERS OR A FILE CHANGED"))
    return worst


def fingerprint(a) -> int:
    """Write (--write) or compare (default) the record of the data files: path, bytes, SHA-256, rows and columns."""
    now = ds.fingerprint(DATA_ROOTS)
    if a.write:
        if RECORD.exists() and not a.replace:
            print(f"decision | stop | the record exists; --replace writes it anew | lines={len(ds.read_fingerprint(RECORD))} changed={ds.changed_at(RECORD)}")
            return 2
        print(f"record written | lines={ds.write_fingerprint(RECORD, now, 'Data splits', SPLITS)} | {RECORD.relative_to(HERE)}")
        return 0
    if not RECORD.is_file():
        print("decision | stop | no record to compare with; 'fingerprint --write' makes one")
        return 2
    recorded = ds.read_fingerprint(RECORD)
    emit(ds.difference_lines(recorded, now))
    new, gone, changed = ds.compare_fingerprints(recorded, now)
    return 1 if new or gone or changed else 0


def open_test_set(a) -> int:
    emit(ds.lock_lines(SPLITS))
    if not a.student_decision:
        print("decision | not run | opening a test set is the student's decision; type --student-decision together with --dataset and --reason")
        return 2
    if not a.dataset or not a.reason:
        return run(["open_test_set.py", "--list"], PIPELINE)
    return run(["open_test_set.py", "--dataset", a.dataset, "--reason", a.reason], PIPELINE)


def final_test(a) -> int:
    emit(ds.lock_lines(SPLITS))
    return run(["apply_test_rule.py", "--side", "test"], TEST_RULE)


def everything(a) -> int:
    state = {"status": status(a)}
    if a.sandbox:
        state["pipeline-tests"] = pipeline_tests(a)
    else:
        print("pipeline-tests | not run | no --sandbox was given")
    state["idempotence"] = idempotence(a)
    print("all | exit status " + " ".join(f"{name}={s}" for name, s in state.items()))
    return max(state.values())


# segment name: (function, one line of help). The request of the user is mapped to a function here and nowhere else.
SEGMENTS = {
    "status": (status, "what is on disk; runs nothing"),
    "verify": (verify, "data integrity checks of the split pipeline"),
    "extract": (extract, "training and test copies from the downloads; never rewrites existing copies"),
    "pipeline-tests": (pipeline_tests, "tests of the pipeline code, in a sandbox"),
    "analysis": (analysis, "run analysis scripts and compare with the saved outputs"),
    "idempotence": (idempotence, "verify, a second build of the datasets in use, the scripts several times; no result may differ and no file may change"),
    "fingerprint": (fingerprint, "write or compare the record of data file characteristics"),
    "all": (everything, "status, pipeline-tests (with --sandbox), idempotence (which holds verify, a second build and the analysis)"),
    "open-test-set": (open_test_set, "the student's opening of a locked test set"),
    "final-test": (final_test, "the accepted test rule on the test copies; stops while a test set is locked"),
}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Central script of the method 'Comparison of Aggregate Health Metrics'.",
                                 epilog="segments: " + "; ".join(f"{name} = {text}" for name, (_, text) in SEGMENTS.items()))
    ap.add_argument("segment", nargs="?", default="status", choices=list(SEGMENTS))
    ap.add_argument("--hash", action="store_true", help="hash the files now and compare with the recorded SHA-256")
    ap.add_argument("--files", action="store_true", help="one line per file")
    ap.add_argument("--list", action="store_true", help="analysis: list the steps and their saved outputs, run nothing")
    ap.add_argument("--steps", default="", help="analysis: folder numbers or number/script, comma-separated")
    ap.add_argument("--from", dest="first", type=int, help="analysis: lowest folder number")
    ap.add_argument("--to", dest="last", type=int, help="analysis: highest folder number")
    ap.add_argument("--group", choices=list(GROUPS), help="analysis: a named chain of steps")
    ap.add_argument("--runs", type=int, default=2, choices=range(1, 6), help="idempotence: number of runs")
    ap.add_argument("--only", default="", help="extract: comma-separated dataset names")
    ap.add_argument("--rebuild-into", type=Path, help="extract: a new folder outside the project for a second build")
    ap.add_argument("--sandbox", type=Path, help="pipeline-tests: a new folder outside the project")
    ap.add_argument("--write", action="store_true", help="fingerprint: write the record")
    ap.add_argument("--replace", action="store_true", help="fingerprint --write: replace an existing record")
    ap.add_argument("--dataset", help="open-test-set: name of the dataset")
    ap.add_argument("--reason", help="open-test-set: the reason, in words")
    ap.add_argument("--student-decision", action="store_true", help="open-test-set: typed by the student; without it nothing is opened")
    a = ap.parse_args(argv)
    try:
        return SEGMENTS[a.segment][0](a)
    except ValueError as error:
        print(f"decision | stop | {error}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
